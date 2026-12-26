package fr.heraliz.evenements.convoi;

import fr.heraliz.evenements.Entites;
import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.evenements.Sons;
import fr.heraliz.evenements.reseau.Reseau;
import fr.heraliz.evenements.serveur.Outils;
import fr.heraliz.evenements.soldats.Engagement;
import fr.heraliz.evenements.soldats.Escouade;
import fr.heraliz.evenements.soldats.EscouadeServeur;
import fr.heraliz.evenements.soldats.Escouades;
import fr.heraliz.evenements.soldats.Ordres;
import fr.heraliz.evenements.soldats.Poste;
import fr.heraliz.evenements.soldats.Role;
import fr.heraliz.evenements.soldats.SolSoldats;
import fr.heraliz.evenements.soldats.Suivi;
import fr.heraliz.evenements.soldats.SupportsMobiles;
import fr.heraliz.noyau.api.Troncons;
import fr.heralisz.utils.train.Horaire;
import fr.heralisz.utils.train.TrainServeur;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import javax.annotation.Nullable;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Deque;
import java.util.List;

/**
 * Un convoi en marche, côté serveur (26/12) : il suit son trajet d'après l'heure, s'arrête aux étapes prévues, attend le train aux
 * passages à niveau. Attaqué, il accélère jusqu'au premier endroit où l'on peut s'arrêter (jamais sur un pont, une voie ou une
 * entrée de ville), ses tireurs de toit ripostent, puis les soldats descendent et se battent ({@link EscouadeServeur}). Oublié,
 * il repart. Sans joueur autour, aucune entité : un calcul par quart de seconde. Ce qui se gagne est décidé par l'événement
 * ({@link Rapport}).
 */
public final class ConvoiServeur {
    /** Ce que le convoi raconte à son événement. */
    public interface Rapport {
        default void attaque(ConvoiServeur c, ServerPlayer par) {
        }

        /** À l'arrêt, soldats en train de descendre : la cargaison peut être posée derrière le camion. */
        default void arrete(ConvoiServeur c) {
        }

        /** Il va repartir : ce qui n'a pas été gagné est repris. */
        default void repart(ConvoiServeur c) {
        }

        default void vaincu(ConvoiServeur c) {
        }

        /** Fin du trajet, ou retiré : plus rien dans le monde. */
        default void fini(ConvoiServeur c, String pourquoi) {
        }
    }

    private enum Phase {ROULE, FREINE, ARRET, REMONTE, VAINCU, FINI}

    /** Freinage doux et fort, accélération (blocs par tick, par tick). */
    private static final double FREIN = 0.0035, FREIN_FORT = 0.011, ACCELERE = 0.0028;
    /** Entités et repères des véhicules : présents si un joueur est à moins de tant de blocs. */
    private static final double PRES = 104, LOIN = 136;
    private static final double ECART = 4.2;

    final EtatConvoi etat;
    public final String id;
    public final ReglagesConvoi.Taille taille;
    final ServerLevel niveau;
    private final Rapport rapport;
    private final RandomSource alea = RandomSource.create();
    private final EscouadeServeur escouade;
    private final List<EscouadeServeur.Fiche>[] equipages;
    private final EscouadeServeur.Fiche[] tireurs;
    private final VehiculeConvoiServeur[] entites;
    private final SupportVehicule[] supports;
    private final double[] vie;
    private final Trajets.Place[] places;
    private final double[] travail = new double[3];
    /** Étapes prévues (mètres du premier véhicule), dans l'ordre. */
    private final Deque<Double> etapes = new ArrayDeque<>();
    /** Passages à niveau : abscisse sur la route, abscisse sur la voie. */
    private final double[][] passages;
    private int passage;
    private Phase phase = Phase.ROULE;
    private boolean attaque, aEnvoyer, attendTrain;
    private long depuis, repartA, finA, dernierExplosif = -1;
    private int horloge, prochainFreins;
    /** Descentes et remontées à venir : homme, véhicule, heure. */
    private record Mouvement(EscouadeServeur.Fiche f, int rang, long t) {
    }

    private final Deque<Mouvement> mouvements = new ArrayDeque<>();

    @SuppressWarnings("unchecked")
    public ConvoiServeur(ServerLevel niveau, int numero, String id, ReglagesConvoi.Taille taille, Trajets.Trajet trajet, double depart, int soldats, boolean minigun, Rapport rapport) {
        this.niveau = niveau;
        this.id = id;
        this.taille = taille;
        this.rapport = rapport;
        int n = taille.vehicules().size();
        EtatConvoi.Membre[] m = new EtatConvoi.Membre[n];
        double recul = 0;
        for (int i = 0; i < n; i++) {
            Vehicule v = taille.vehicules().get(i);
            if (i > 0) recul += taille.vehicules().get(i - 1).arriere + ECART + v.avant;
            m[i] = new EtatConvoi.Membre(v, (float) recul);
        }
        long t = niveau.getGameTime();
        etat = new EtatConvoi(numero, trajet, m, new Allure(t, trajet.allure(depart), 0, ReglagesConvoi.vitesse, ACCELERE).arrondie());
        equipages = new List[n];
        tireurs = new EscouadeServeur.Fiche[n];
        entites = new VehiculeConvoiServeur[n];
        supports = new SupportVehicule[n];
        vie = new double[n];
        places = new Trajets.Place[n];
        for (int i = 0; i < n; i++) {
            equipages[i] = new ArrayList<>();
            supports[i] = new SupportVehicule(etat, i);
            places[i] = new Trajets.Place();
            vie[i] = ReglagesConvoi.pv(m[i].type);
        }
        EtatsConvoi.poser(false, etat);
        for (SupportVehicule s : supports) SupportsMobiles.inscrire(false, s);
        passages = passages(trajet);
        prevoir(depart);
        escouade = (EscouadeServeur) Escouades.creer(niveau, id, Ordres.de(taille.difficulte()).engagement(Engagement.SI_ATTAQUE).obstacles(this::coupe), List.of(), suivi());
        embarquer(soldats, minigun);
        Reseau.aTous(niveau, new Reseau.Convoi(etat.id, etat));
    }

    // ------------------------------------------------------------------ équipage
    private void embarquer(int soldats, boolean minigun) {
        int reste = soldats;
        for (int i = 0; i < etat.membres.length; i++) {
            Vehicule v = etat.membres[i].type;
            if (v.tourelle == null) continue;
            if (v == Vehicule.BLINDE) {
                tireurs[i] = escouade.tireur(supports[i], new Vec3(v.tourelle[0] + 0.9, v.tourelle[1] - 1.05, 0), Role.TOURELLE);
            } else if (reste > 1) {
                // debout dans la trappe : la taille au ras du toit
                tireurs[i] = escouade.tireur(supports[i], new Vec3(v.tourelle[0] - 0.12, v.tourelle[1] - 0.98, 0), Role.APPUI);
                reste--;
            }
        }
        List<Role> roles = new ArrayList<>();
        roles.add(Role.CHEF);
        if (minigun) roles.add(Role.MINIGUN);
        if (reste > 4) roles.add(Role.PRECISION);
        if (reste > 6) roles.add(Role.APPUI);
        while (roles.size() < reste) roles.add(Role.FUSILIER);
        int rang = 0;
        for (Role r : roles) {
            // chacun son tour dans chaque véhicule, tant qu'il y a une place assise ; le lourd ne tient que dans le camion
            int k = rang++ % etat.membres.length;
            if (r == Role.MINIGUN) for (int i = 0; i < etat.membres.length; i++) if (etat.membres[i].type == Vehicule.CAMION) k = i;
            for (int e = 0; e < etat.membres.length && equipages[k].size() >= etat.membres[k].type.places; e++) k = (k + 1) % etat.membres.length;
            equipages[k].add(escouade.embarquer(r));
        }
        compter();
    }

    private void compter() {
        for (int i = 0; i < etat.membres.length; i++) {
            byte n = 0;
            for (EscouadeServeur.Fiche f : equipages[i]) if (f.aBord() && !f.mort()) n++;
            int t = tireurs[i] == null || tireurs[i].mort() ? 0 : tireurs[i].entite();
            if (n != etat.membres[i].aBord || t != etat.membres[i].tireur) {
                etat.membres[i].aBord = n;
                etat.membres[i].tireur = t;
                aEnvoyer = true;
            }
        }
    }

    // ------------------------------------------------------------------ trajet
    private double tete(long t) {
        return etat.trajet.metres(etat.allure.en(t));
    }

    private double queue() {
        return etat.membres[etat.membres.length - 1].retrait;
    }

    private void prevoir(double depart) {
        int n = ReglagesConvoi.etapesMin + alea.nextInt(ReglagesConvoi.etapesMax - ReglagesConvoi.etapesMin + 1);
        double utile = etat.trajet.longueur - depart;
        for (int i = 0; i < n; i++) {
            double s = depart + utile * (i + 0.65 + alea.nextDouble() * 0.5) / (n + 0.6), a = etat.trajet.arretApres(s);
            if (a >= 0 && a < etat.trajet.longueur - 60 && (etapes.isEmpty() || a - etapes.peekLast() > 90)) etapes.add(a);
        }
    }

    private static double[][] passages(Trajets.Trajet t) {
        Horaire h = Horaire.get();
        if (h == null || t.rails.length == 0) return new double[0][];
        double[][] r = new double[t.rails.length][2];
        double[] o = new double[3];
        for (int i = 0; i < r.length; i++) {
            t.point(t.rails[i], o);
            int mieux = 0;
            double d = Double.MAX_VALUE;
            for (int k = 0; k < h.reseau.n; k++) {
                double e = Mth.square(h.reseau.x[k] - o[0]) + Mth.square(h.reseau.z[k] - o[2]);
                if (e < d) {
                    d = e;
                    mieux = k;
                }
            }
            r[i][0] = t.rails[i];
            r[i][1] = h.reseau.s[mieux];
        }
        return r;
    }

    /** Aucune étape : il va droit au bout. */
    public void sansEtape() {
        etapes.clear();
    }

    /**
     * D'où partir sur ce trajet pour arriver à son premier passage à niveau en même temps que le prochain train (essai du staff) ; -1 : pas de passage, ou
     * pas de train dans le temps qu'il faut pour y venir.
     */
    public static double departTrain(ServerLevel l, Trajets.Trajet t) {
        Horaire h = Horaire.get();
        if (h == null || !TrainServeur.actif(l.getServer())) return -1;
        double maintenant = TrainServeur.temps(l.getServer()), v = ReglagesConvoi.vitesse * 20;
        for (double[] p : passages(t)) {
            for (double x = 16; v * x < p[0] - 40; x += 0.5) {
                for (int r = 0; r < Horaire.RAMES; r++) {
                    if (Math.abs(h.reseau.ecart(h.etatRame(maintenant + x, r).s(), p[1])) < 12) return p[0] - 14 - v * (x - 2);
                }
            }
        }
        return -1;
    }

    /** Une rame est-elle sur ce passage en ce moment (sa longueur, à deux blocs près) ? */
    private boolean rame(double abscisse) {
        Horaire h = Horaire.get();
        if (h == null || !TrainServeur.actif(niveau.getServer())) return false;
        double t = TrainServeur.temps(niveau.getServer());
        for (int r = 0; r < Horaire.RAMES; r++) if (Math.abs(h.reseau.ecart(h.etatRame(t, r).s(), abscisse)) < Horaire.LONGUEUR / 2 + 2) return true;
        return false;
    }

    /** Déjà dit au journal : un train est passé sur le convoi (ne doit jamais arriver). */
    private boolean heurte;

    /** Un train sera-t-il sur ce passage entre ces deux moments (secondes à partir de maintenant) ? */
    private boolean train(double abscisse, double de, double a) {
        Horaire h = Horaire.get();
        if (h == null || !TrainServeur.actif(niveau.getServer())) return false;
        double t = TrainServeur.temps(niveau.getServer());
        for (double x = de; x <= a; x += 0.8) {
            for (int r = 0; r < Horaire.RAMES; r++) {
                if (Math.abs(h.reseau.ecart(h.etatRame(t + x, r).s(), abscisse)) < Horaire.LONGUEUR / 2 + 14) return true;
            }
        }
        return false;
    }

    // ------------------------------------------------------------------ chaque tick
    /** Appelé par l'événement à chaque tick du serveur tant qu'il est là. */
    public void tick() {
        if (phase == Phase.FINI) return;
        long t = niveau.getGameTime();
        horloge++;
        if (!mouvements.isEmpty()) mouvements(t);
        if (horloge % 5 == 0) conduire(t);
        if (phase == Phase.FINI) return;
        if (horloge % 20 == 0) {
            presence(t);
            compter();
        }
        if (aEnvoyer) {
            aEnvoyer = false;
            etat.allure = etat.allure.arrondie();
            Reseau.aTous(niveau, new Reseau.Convoi(etat.id, etat));
        }
    }

    private void changer(Allure a) {
        etat.allure = a.arrondie();
        aEnvoyer = true;
    }

    private void conduire(long t) {
        double s = tete(t), v = etat.allure.vitesse(t);
        switch (phase) {
            case ROULE -> {
                if (s - queue() > etat.trajet.longueur + 6) {
                    finir("fin du trajet");
                    return;
                }
                while (passage < passages.length && s - queue() - 6 > passages[passage][0]) {
                    HeralizEvenements.LOG.info("[evenements] {} : passage a niveau franchi", id);
                    passage++;
                }
                if (!heurte && passage < passages.length && s + 4 > passages[passage][0] && rame(passages[passage][1])) {
                    heurte = true;
                    HeralizEvenements.LOG.error("[evenements] {} : TRAIN ET CONVOI ensemble sur le passage a niveau", id);
                }
                while (!etapes.isEmpty() && s > etapes.peekFirst() + 4) etapes.pollFirst();
                double frein = attaque ? FREIN_FORT : FREIN, h = etat.allure.en(t), arret = Double.NaN;
                boolean voie = false;
                if (attaque) {
                    // premier endroit permis qu'il peut encore atteindre en freinant fort
                    double a = etat.trajet.arretApres(etat.trajet.metres(h + v * v / (2 * frein) + v * 2));
                    if (a >= 0) arret = a;
                } else if (!etapes.isEmpty()) {
                    arret = etapes.peekFirst();
                }
                if (passage < passages.length) {
                    double avant = etat.membres[0].type.avant, p = passages[passage][0] - avant - 9;
                    double dh = etat.trajet.allure(p) - h;
                    if (dh > -1 && (Double.isNaN(arret) || p < arret) && dh < v * v / (2 * FREIN) + 14) {
                        double vit = Math.max(0.2, v) * 20, de = Math.max(0, (passages[passage][0] - s - avant) / vit - 3), a = (passages[passage][0] - s + queue() + 8) / vit + 4;
                        if (train(passages[passage][1], de, a)) {
                            arret = p;
                            voie = true;
                        }
                    }
                }
                if (Double.isNaN(arret)) return;
                double d = etat.trajet.allure(arret) - h;
                if (d <= v * v / (2 * frein) + v * 6) {
                    changer(etat.allure.jusqua(t, etat.trajet.allure(arret), FREIN_FORT));
                    phase = Phase.FREINE;
                    attendTrain = voie;
                    if (voie) HeralizEvenements.LOG.info("[evenements] {} : train annonce, il attend avant le passage a niveau", id);
                    if (!voie && !etapes.isEmpty() && !attaque) etapes.pollFirst();
                }
            }
            case FREINE -> {
                if (!etat.allure.arrete(t)) return;
                depuis = t;
                if (attendTrain) {
                    phase = Phase.ARRET;
                    return;
                }
                bruit(Sons.FREINS.get(), 0, 2.2f);
                phase = Phase.ARRET;
                repartA = t + (ReglagesConvoi.etapeMinS + alea.nextInt(ReglagesConvoi.etapeMaxS - ReglagesConvoi.etapeMinS + 1)) * 20L;
                finA = t + ReglagesConvoi.combatMaxMin * 1200L;
                descendre(t);
                rapport.arrete(this);
            }
            case ARRET -> {
                if (attendTrain) {
                    double vit = 5, ici = passage < passages.length ? passages[passage][0] - s : 0;
                    if (passage < passages.length && t - depuis < 20 * 90 && train(passages[passage][1], 0, (ici + queue() + 8) / vit + 4)) return;
                    attendTrain = false;
                    phase = Phase.ROULE;
                    HeralizEvenements.LOG.info("[evenements] {} : train passe, il repart", id);
                    changer(etat.allure.vers(t, attaque ? ReglagesConvoi.vitesseAlerte : ReglagesConvoi.vitesse, ACCELERE));
                    return;
                }
                if (escouade.enCombat() && t >= fuite) {
                    if (t < finA) return;
                    HeralizEvenements.LOG.info("[evenements] {} : combat trop long, le convoi se retire", id);
                    escouade.oublier();
                }
                if (t >= repartA) {
                    mouvements.clear();          // ceux que personne n'a vus descendre sont encore à bord
                    remonter(t);
                }
            }
            case REMONTE -> {
                if (!mouvements.isEmpty()) return;
                rapport.repart(this);
                attaque = false;
                etat.alerte = false;
                phase = Phase.ROULE;
                changer(etat.allure.vers(t, t < fuite ? ReglagesConvoi.vitesseAlerte : ReglagesConvoi.vitesse, ACCELERE));
            }
            case VAINCU -> {
                if (t >= finA) finir("epaves retirees");
            }
            default -> {
            }
        }
    }

    // ------------------------------------------------------------------ descendre, remonter
    /** Place d'un véhicule maintenant. */
    Trajets.Place place(int i) {
        etat.placer(i, niveau.getGameTime(), places[i], travail);
        return places[i];
    }

    /** Point du sol près d'un véhicule, donné dans son repère ; null : rien pour tenir debout. */
    @Nullable
    private Vec3 sol(int i, double lx, double lz) {
        Trajets.Place p = place(i);
        p.versMonde(lx, 0.3, lz, travail);
        double x = travail[0], y = travail[1], z = travail[2], h = SolSoldats.sol(niveau, x, y, z, 2);
        return Double.isNaN(h) ? null : new Vec3(x, h, z);
    }

    private static double demi(Vehicule v) {
        return v == Vehicule.CAMION ? 1.28 : 1.22;
    }

    private void descendre(long t) {
        escouade.replier(false);
        long quand = t + (attaque ? 6 : 20);
        int k = 0;
        for (int i = 0; i < etat.membres.length; i++) {
            for (EscouadeServeur.Fiche f : equipages[i]) if (!f.mort() && f.aBord()) mouvements.add(new Mouvement(f, i, quand + k++ * 7L));
        }
        couverts();
    }

    private void mouvements(long t) {
        while (!mouvements.isEmpty() && mouvements.peekFirst().t <= t) {
            Mouvement m = mouvements.pollFirst();
            if (m.f.mort()) continue;
            if (phase == Phase.REMONTE) {
                m.f.remonter();
                compter();
                continue;
            }
            Trajets.Place p = place(m.rang);
            if (!Troncons.charge(niveau, BlockPos.containing(p.x, p.y, p.z))) {
                // personne autour : il reste à bord, et descendra si quelqu'un vient
                mouvements.addLast(new Mouvement(m.f, m.rang, t + 100));
                return;
            }
            sortir(m.f, m.rang);
        }
    }

    private int cote;

    private void sortir(EscouadeServeur.Fiche f, int rang) {
        Vehicule v = etat.membres[rang].type;
        double cap = place(rang).lacet();
        for (int essai = 0; essai < 10; essai++) {
            int c = (cote++ & 1) == 0 ? 1 : -1;
            // par la portière, ou par l'arrière du camion ; puis il prend sa garde à quelques pas, tourné vers dehors
            boolean arriere = v == Vehicule.CAMION && essai < 6;
            Vec3 porte = arriere ? sol(rang, -v.arriere - 0.7 - alea.nextDouble() * 0.6, c * 0.6) : sol(rang, alea.nextDouble() * 2.4 - 1.0, c * (demi(v) + 0.65));
            if (porte == null) continue;
            Vec3 garde = null;
            for (int j = 0; j < 6 && garde == null; j++) garde = sol(rang, (alea.nextDouble() * 2 - 1) * (v.avant + 1.5), c * (demi(v) + 1.6 + alea.nextDouble() * 3.6));
            if (garde == null) garde = porte;
            f.descendre(porte, Poste.garde(garde, (float) (cap + c * 90 + alea.nextInt(50) - 25), f.role));
            compter();
            return;
        }
        // nulle part où poser le pied (contre un mur des deux côtés) : devant le capot, à défaut sur la route
        Vec3 p = sol(rang, v.avant + 0.9, 0);
        Trajets.Place q = place(rang);
        if (p == null) p = new Vec3(q.x, q.y + 2.4, q.z);
        f.descendre(p, Poste.garde(p, (float) cap, f.role));
        compter();
    }

    /** Places à l'abri derrière les véhicules : contre leurs flancs et à leurs coins. */
    private void couverts() {
        List<Vec3> l = new ArrayList<>();
        for (int i = 0; i < etat.membres.length; i++) {
            Vehicule v = etat.membres[i].type;
            for (int c = -1; c <= 1; c += 2) {
                for (double x : new double[]{v.avant - 0.5, v.avant * 0.4, -v.arriere * 0.35, -v.arriere + 0.4}) {
                    Vec3 p = sol(i, x, c * (demi(v) + 0.62));
                    if (p != null) l.add(p);
                }
                Vec3 p = sol(i, -v.arriere - 0.8, c * 0.7);
                if (p != null) l.add(p);
            }
        }
        escouade.couverts(l);
    }

    /** Fin de l'arrêt : chacun revient à son véhicule, puis monte. Un véhicule détruit : le convoi ne repart pas. */
    private void remonter(long t) {
        for (EtatConvoi.Membre m : etat.membres) {
            if (m.etat == EtatConvoi.DETRUIT) {
                if (t >= finA) finir("convoi immobilise");
                return;
            }
        }
        if (escouade.vivants() == 0) return;
        phase = Phase.REMONTE;
        escouade.replier(t < fuite);
        List<Mouvement> l = new ArrayList<>();
        long quand = t + 70;
        int k = 0;
        for (int i = 0; i < equipages.length; i++) {
            for (EscouadeServeur.Fiche f : equipages[i]) {
                if (f.mort() || f.aBord()) continue;
                Vec3 p = sol(i, 0.2, ((k & 1) == 0 ? 1 : -1) * (demi(etat.membres[i].type) + 0.6));
                if (p != null) f.poster(Poste.garde(p, place(i).lacet(), f.role));
                // un éclaireur revient de loin : le temps de courir
                long course = p == null ? 0 : (long) (f.dansLeMonde().distanceTo(p) / 4.5 * 20) - 60;
                l.add(new Mouvement(f, i, quand + k++ * 6L + Math.max(0, course)));
            }
        }
        l.sort(java.util.Comparator.comparingLong(Mouvement::t));                    // lus dans l'ordre
        mouvements.addAll(l);
    }

    // ------------------------------------------------------------------ présence près des joueurs
    /** Une fois par seconde : volumes des véhicules créés près des joueurs, retirés loin d'eux. */
    private void presence(long t) {
        for (int i = 0; i < entites.length; i++) {
            Trajets.Place p = place(i);
            double d = Double.MAX_VALUE;
            for (ServerPlayer q : niveau.players()) if (!q.isSpectator()) d = Math.min(d, q.distanceToSqr(p.x, p.y, p.z));
            VehiculeConvoiServeur e = entites[i];
            if (e != null && e.isRemoved()) e = entites[i] = null;
            if (e == null && d < PRES * PRES && Troncons.charge(niveau, BlockPos.containing(p.x, p.y, p.z))) {
                if (Entites.VEHICULE.get().create(niveau) instanceof VehiculeConvoiServeur x) {
                    x.lier(this, i);
                    niveau.addFreshEntity(x);
                    entites[i] = x;
                    fr.heraliz.evenements.soldats.SuiviDeLoin.etendre(x, 112);
                }
            } else if (e != null && d > LOIN * LOIN) {
                e.discard();
                entites[i] = null;
            } else if (e != null && e.distanceToSqr(p.x, p.y, p.z) > 9) {
                e.placer(t);                         // là où plus rien ne tourne (loin des joueurs), il prenait du retard sur le trajet
            }
            if (tireurs[i] != null) tireurs[i].recaler();
        }
    }

    // ------------------------------------------------------------------ coups
    /** Ce rayon passe-t-il dans un véhicule (regard des soldats) ? Seulement à l'arrêt : en marche, les tireurs de toit sont au-dessus. */
    private boolean coupe(Vec3 a, Vec3 b) {
        if (phase != Phase.ARRET && phase != Phase.REMONTE) return false;
        for (int i = 0; i < etat.membres.length; i++) {
            Trajets.Place p = place(i);
            p.versLocal(a.x, a.y, a.z, travail);
            double ax = travail[0], ay = travail[1], az = travail[2];
            p.versLocal(b.x, b.y, b.z, travail);
            double bx = travail[0], by = travail[1], bz = travail[2];
            for (float[] q : etat.membres[i].type.boites) {
                double c = q[2] / 2, d = Math.min(c, 1.12);
                if (traverse(ax, ay, az, bx, by, bz, q[0] - c, q[1] + 0.35, -d, q[0] + c, q[3] - 0.12, d)) return true;
            }
        }
        return false;
    }

    private static boolean traverse(double ax, double ay, double az, double bx, double by, double bz, double x0, double y0, double z0, double x1, double y1, double z1) {
        double t0 = 0, t1 = 1;
        double[] a = {ax, ay, az}, d = {bx - ax, by - ay, bz - az}, m = {x0, y0, z0}, n = {x1, y1, z1};
        for (int i = 0; i < 3; i++) {
            if (Math.abs(d[i]) < 1e-9) {
                if (a[i] < m[i] || a[i] > n[i]) return false;
                continue;
            }
            double u = (m[i] - a[i]) / d[i], v = (n[i] - a[i]) / d[i];
            t0 = Math.max(t0, Math.min(u, v));
            t1 = Math.min(t1, Math.max(u, v));
            if (t0 > t1) return false;
        }
        return true;
    }

    /** Place libre de tout véhicule ({@code marge} blocs autour) : pour poser la cargaison. */
    public boolean libre(AABB b, double marge) {
        double cx = (b.minX + b.maxX) / 2, cz = (b.minZ + b.maxZ) / 2, r = Math.max(b.getXsize(), b.getZsize()) / 2 + marge;
        for (int i = 0; i < etat.membres.length; i++) {
            Vehicule v = etat.membres[i].type;
            Trajets.Place p = place(i);
            p.versLocal(cx, p.y, cz, travail);
            if (travail[0] < v.avant + r && travail[0] > -v.arriere - r && Math.abs(travail[2]) < demi(v) + r) return false;
        }
        return true;
    }

    /** Point au sol derrière la cargaison (camion, sinon dernier véhicule) : {@code recul} derrière lui, {@code cote} à sa droite. */
    @Nullable
    public Vec3 derriere(double recul, double cote) {
        int k = etat.membres.length - 1;
        for (int i = 0; i < etat.membres.length; i++) if (etat.membres[i].type == Vehicule.CAMION) k = i;
        return sol(k, -etat.membres[k].type.arriere - recul, cote);
    }

    /** Étape demandée par le staff : au premier endroit permis devant lui. Null : c'est fait ; sinon, pourquoi pas. */
    @Nullable
    public String etape() {
        if (phase == Phase.VAINCU) return "Convoi déjà vaincu : il ne repart plus.";
        if (phase != Phase.ROULE) return "Le convoi est déjà à l'arrêt, ou en train de freiner.";
        long t = niveau.getGameTime();
        double v = etat.allure.vitesse(t), a = etat.trajet.arretApres(etat.trajet.metres(etat.allure.en(t) + v * v / (2 * FREIN) + v * 6));
        if (a < 0) return "Plus aucun endroit où s'arrêter avant la fin du trajet.";
        etapes.addFirst(a);
        return null;
    }

    /** Cap du camion (degrés de Minecraft). */
    public float cap() {
        return place(0).lacet();
    }

    boolean touche(int rang, DamageSource source, float amount) {
        if (!(source.getEntity() instanceof ServerPlayer p) || p.isSpectator() || phase == Phase.FINI || amount <= 0) return false;
        EtatConvoi.Membre m = etat.membres[rang];
        boolean explosif = source.is(DamageTypeTags.IS_EXPLOSION);
        long t = niveau.getGameTime();
        if (explosif) {
            // une explosion touche plusieurs morceaux à la fois : comptée une fois par véhicule et par tick
            if (dernierExplosif == t * 8 + rang) return false;
            dernierExplosif = t * 8 + rang;
        }
        if (phase != Phase.VAINCU) attaquer(p);
        if (m.etat == EtatConvoi.DETRUIT) return true;
        double d = amount * (explosif ? ReglagesConvoi.explosif : m.type == Vehicule.BLINDE ? ReglagesConvoi.balleBlinde : 1);
        vie[rang] -= d;                                    // TaCZ compte chaque balle en deux coups : rien n'est arrondi
        // détruit seulement à l'arrêt : une carcasse au milieu d'un pont ou d'une voie bloquerait tout
        if (vie[rang] <= 0 && !etat.allure.arrete(t)) vie[rang] = 1;
        if (vie[rang] <= 0) {
            detruire(rang, p);
        } else if (m.etat == EtatConvoi.INTACT && vie[rang] < ReglagesConvoi.pv(m.type) * 0.4) {
            m.etat = EtatConvoi.FUME;
            aEnvoyer = true;
        }
        if (!explosif && t >= prochainFreins) {
            prochainFreins = (int) Math.min(Integer.MAX_VALUE, t + 2);
            bruit(Sons.TOLE.get(), rang, 0.8f);
        }
        return true;
    }

    private void bruit(net.minecraft.sounds.SoundEvent s, int rang, float force) {
        Trajets.Place p = place(rang);
        niveau.playSound(null, p.x, p.y + 1, p.z, s, SoundSource.HOSTILE, force, 0.92f + alea.nextFloat() * 0.16f);
    }

    private void detruire(int rang, ServerPlayer par) {
        EtatConvoi.Membre m = etat.membres[rang];
        m.etat = EtatConvoi.DETRUIT;
        aEnvoyer = true;
        Trajets.Place p = place(rang);
        Vec3 c = new Vec3(p.x, p.y + 1, p.z);
        Reseau.pres(niveau, c.x, c.y, c.z, 224, new Reseau.Effet(Reseau.Effet.EXPLOSION, c.x, c.y, c.z));
        if (tireurs[rang] != null) tireurs[rang].tuer(par);
        for (EscouadeServeur.Fiche f : equipages[rang]) if (!f.mort() && f.aBord()) sortir(f, rang);
        for (ServerPlayer q : niveau.players()) {
            double d = Math.sqrt(q.distanceToSqr(c));
            if (d < 6 && !q.isSpectator() && !q.isCreative()) q.hurt(niveau.damageSources().explosion(null, null), (float) (16 * (1 - d / 6)));
        }
        HeralizEvenements.LOG.info("[evenements] {} : {} detruit par {}", id, m.type.nom, par.getGameProfile().getName());
    }

    /** Premier coup : alerte, et le convoi cherche où s'arrêter. */
    private void attaquer(ServerPlayer p) {
        if (p.isCreative()) {
            // le staff en créatif : le convoi s'arrête (pour voir), personne ne lui tire dessus
            if (!attaque) alerte(p);
            return;
        }
        escouade.alerter(p);
        if (!attaque) alerte(p);
    }

    /** Harcelé de loin : heure jusqu'à laquelle il s'en va sans plus s'arrêter pour des tirs lointains (il redescendait à chaque balle et ne partait jamais). */
    private long fuite;

    private boolean fuit(ServerPlayer p) {
        if (niveau.getGameTime() >= fuite) return false;
        for (int i = 0; i < etat.membres.length; i++) {
            Trajets.Place q = place(i);
            if (p.distanceToSqr(q.x, q.y, q.z) < 30 * 30) return false;          // quelqu'un l'attaque de près : il se bat
        }
        return true;
    }

    private void alerte(ServerPlayer p) {
        if (fuit(p)) return;
        fuite = 0;
        attaque = true;
        etat.alerte = true;
        aEnvoyer = true;
        long t = niveau.getGameTime();
        if (phase == Phase.ROULE) {
            changer(etat.allure.vers(t, ReglagesConvoi.vitesseAlerte, ACCELERE * 1.6));
        } else if (phase == Phase.ARRET && !attendTrain) {
            finA = t + ReglagesConvoi.combatMaxMin * 1200L;
        } else if (phase == Phase.REMONTE) {
            // attaqué en remontant : tout le monde redescend
            mouvements.clear();
            phase = Phase.ARRET;
            finA = t + ReglagesConvoi.combatMaxMin * 1200L;
            descendre(t);
        }
        rapport.attaque(this, p);
    }

    private Suivi suivi() {
        return new Suivi() {
            @Override
            public void alerte(Escouade e, ServerPlayer par) {
                if (!attaque && phase != Phase.VAINCU) ConvoiServeur.this.alerte(par);
            }

            @Override
            public void harcele(Escouade e) {
                // on leur tire dessus de trop loin : ils remontent et s'en vont, au lieu de se faire tirer comme des lapins
                if (phase == Phase.ARRET && !attendTrain && !detruit()) {
                    HeralizEvenements.LOG.info("[evenements] {} : harcele de loin, le convoi repart", id);
                    e.oublier();
                    repartA = niveau.getGameTime();
                    fuite = repartA + 1800;
                }
            }

            @Override
            public void calme(Escouade e) {
                attaque = false;
                if (etat.alerte) {
                    etat.alerte = false;
                    aEnvoyer = true;
                }
                repartA = niveau.getGameTime() + 100;
            }

            @Override
            public void fini(Escouade e) {
                if (phase == Phase.FINI || phase == Phase.VAINCU) return;
                long t = niveau.getGameTime();
                mouvements.clear();
                phase = Phase.VAINCU;
                finA = t + ReglagesConvoi.butinMin * 1200L;
                if (!etat.allure.arrete(t)) changer(etat.allure.jusqua(t, etat.allure.en(t) + 4, FREIN_FORT * 2));
                etat.alerte = false;
                aEnvoyer = true;
                rapport.vaincu(ConvoiServeur.this);
            }
        };
    }

    private boolean detruit() {
        for (EtatConvoi.Membre m : etat.membres) if (m.etat == EtatConvoi.DETRUIT) return true;
        return false;
    }

    // ------------------------------------------------------------------ lecture, fin
    public EscouadeServeur escouade() {
        return escouade;
    }

    public Vec3 ou() {
        Trajets.Place p = place(0);
        return new Vec3(p.x, p.y, p.z);
    }

    public boolean attaque() {
        return attaque;
    }

    public boolean termine() {
        return phase == Phase.FINI;
    }

    public String trajet() {
        return etat.trajet.nom;
    }

    /** L'état du convoi pour un joueur qui arrive. */
    public void montrer(ServerPlayer p) {
        Reseau.envoyer(p, new Reseau.Convoi(etat.id, etat));
    }

    /** Tout enlever du monde ; rien n'est donné. Les corps des soldats restent jusqu'à leur heure, sauf si le staff annule. */
    public void retirer(String pourquoi, boolean corps) {
        if (phase == Phase.FINI) return;
        phase = Phase.FINI;
        mouvements.clear();
        escouade.retirer(corps);
        for (VehiculeConvoiServeur e : entites) if (e != null) e.discard();
        for (SupportVehicule s : supports) SupportsMobiles.retirer(false, s.id());
        EtatsConvoi.retirer(false, etat.id);
        // à tout le serveur : ceux qui étaient ailleurs (spawn, arènes) ne doivent pas le retrouver en revenant
        for (ServerPlayer p : niveau.getServer().getPlayerList().getPlayers()) Reseau.envoyer(p, new Reseau.Convoi(etat.id, null));
        rapport.fini(this, pourquoi);
    }

    private void finir(String pourquoi) {
        retirer(pourquoi, false);
    }

    /** Trajets possibles, dans un ordre au hasard : départ loin de tout joueur (on ne le voit pas apparaître). */
    public static List<Trajets.Trajet> candidats(ServerLevel l, double loin) {
        List<Trajets.Trajet> tous = new ArrayList<>(Trajets.tous()), bons = new ArrayList<>();
        Collections.shuffle(tous);
        double[] o = new double[3];
        for (Trajets.Trajet t : tous) {
            t.point(0, o);
            boolean vu = false;
            for (ServerPlayer p : l.players()) if (!p.isSpectator() && Mth.square(p.getX() - o[0]) + Mth.square(p.getZ() - o[2]) < loin * loin) vu = true;
            if (!vu) bons.add(t);
        }
        return bons;
    }
}
