package fr.heraliz.evenements.cargo;

import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.evenements.serveur.Outils;
import fr.heraliz.noyau.api.Notifs;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.network.PacketDistributor;

import javax.annotation.Nullable;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/**
 * Le voyage du cargo : annonce, entrée par le bord de la carte, trajet le long de la côte, escale au mouillage ({@link NavireMonde} : son corps ; {@link Escale} : ce qui s'y passe), départ.
 * Tout suit {@link Trajet}, calculé d'après l'heure du jeu, le même chez les joueurs. Une fois par seconde ; un peu de travail par tick seulement pour poser et retirer le corps et écarter
 * les nageurs de l'étrave. Hors événement : une comparaison par tick.
 */
public final class EtapesCargo {
    private static final Random ALEA = new Random();
    /** Secondes au plus pour que les tronçons du mouillage soient prêts après l'arrivée ; au-delà, le cargo repart sans escale. */
    private static final int ATTENTE_MAX_S = 60;

    private ReglagesCargo reglages = new ReglagesCargo();
    @Nullable
    private String voulu;
    // événement en cours
    @Nullable
    private Trajet trajet;
    @Nullable
    private ReglagesCargo.Mouillage mouillage;
    @Nullable
    private NavireMonde navire;
    @Nullable
    private Escale escale;
    @Nullable
    private ServerLevel niveau;
    private String id = "";
    private boolean points;
    private int etape, attente, repos, prevenu;
    /** Corps du navire : 0 pas demandé, 1 demandé, 2 en pose, 3 posé, 4 en retrait, 5 repos (la lumière se refait), 6 rendu. */
    private int corps;
    private final Trajet.Place place = new Trajet.Place();

    public void recharger() {
        reglages = ReglagesCargo.lire();
    }

    public List<String> noms() {
        return reglages.mouillages.stream().map(ReglagesCargo.Mouillage::nom).toList();
    }

    /** Mouillage demandé par le staff pour le prochain départ (null : au hasard). */
    public void choisir(@Nullable String nom) {
        voulu = nom;
    }

    public boolean actif() {
        return trajet != null;
    }

    @Nullable
    public Escale escale() {
        return escale;
    }

    // ------------------------------------------------------------------ départ
    @Nullable
    public String refus(MinecraftServer server) {
        if (Coque.get() == null) return "coque du navire illisible";
        if (reglages.mouillages.isEmpty()) return "aucun mouillage (cargo_mouillages.json)";
        if (!TronconsReserves.enPlace(server.overworld())) return "garde des enregistrements absente";
        if (voulu != null && reglages.mouillages.stream().noneMatch(m -> m.nom().equals(voulu))) return "mouillage inconnu : " + voulu;
        return candidats(server.overworld()).isEmpty() ? "une base de clan pres de chaque mouillage" : null;
    }

    private List<ReglagesCargo.Mouillage> candidats(ServerLevel l) {
        List<ReglagesCargo.Mouillage> r = new ArrayList<>();
        for (ReglagesCargo.Mouillage m : reglages.mouillages) {
            if (voulu != null ? m.nom().equals(voulu) : !baseProche(l, m)) r.add(m);
        }
        return r;
    }

    public boolean demarrer(MinecraftServer server, int numero, boolean avecPoints, String par, @Nullable Integer annonceS) {
        ServerLevel l = server.overworld();
        List<ReglagesCargo.Mouillage> c = candidats(l);
        Coque coque = Coque.get();
        if (c.isEmpty() || coque == null) return false;
        mouillage = c.get(ALEA.nextInt(c.size()));
        niveau = l;
        id = "cargo#" + numero;
        points = avecPoints;
        long debut = l.getGameTime() + (annonceS != null ? annonceS * 20L : reglages.annonceMin * 1200L);
        trajet = new Trajet(numero, mouillage.x(), mouillage.z(), mouillage.cap(), debut, reglages.escaleMin * 1200, (float) (reglages.vitesse / 20), mouillage.entree(), mouillage.sortie());
        navire = new NavireMonde(l, CargoAncre.de(trajet), coque);
        CheminsCargo.preparer(coque);
        escale = null;
        etape = Trajet.AVANT;
        corps = attente = repos = prevenu = 0;
        envoyer();
        int min = (int) Math.max(1, Math.round((trajet.arrivee() - l.getGameTime()) / 1200.0));
        Outils.annoncer(server, Outils.t("heraliz_evenements.cargo.annonce", "Un cargo approche : il jettera l'ancre dans le secteur %s, dans %s min", secteur(), String.valueOf(min)), true);
        Outils.journal(id + " : lance (" + par + ", " + (avecPoints ? "avec" : "sans") + " points), mouillage " + mouillage.nom() + " en " + mouillage.x() + " " + mouillage.z() + ", secteur "
                + secteur() + ", arrivee dans " + min + " min, escale " + reglages.escaleMin + " min");
        return true;
    }

    private String secteur() {
        return mouillage == null || niveau == null ? "?" : Outils.secteur(niveau, mouillage.x(), mouillage.z());
    }

    private void envoyer() {
        CargoMod.CANAL.send(PacketDistributor.ALL.noArg(), new CargoMod.Navire(trajet));
    }

    /** À la connexion d'un joueur : le cargo en cours, s'il y en a un. */
    void envoyer(ServerPlayer p) {
        if (trajet != null) CargoMod.CANAL.send(PacketDistributor.PLAYER.with(() -> p), new CargoMod.Navire(trajet));
    }

    /** Le navire est-il là, solide, à cet endroit ? (joueurs qui reviennent, corps lus sur le disque) */
    boolean solide(int x, int z) {
        return navire != null && navire.pose() && navire.contient(x, z);
    }

    /** Le mouillage dont le navire couvrirait ce point, ou null. */
    @Nullable
    ReglagesCargo.Mouillage a(double x, double y, double z) {
        for (ReglagesCargo.Mouillage m : reglages.mouillages) {
            if (Math.abs(x - m.x()) > 60 || Math.abs(z - m.z()) > 60) continue;
            if (new CargoAncre(m.x(), m.z(), m.cap() / 90 & 3).aBord(x, y, z)) return m;
        }
        return null;
    }

    // ------------------------------------------------------------------ une fois par seconde
    public void seconde(MinecraftServer server) {
        Trajet t = trajet;
        ServerLevel l = niveau;
        if (t == null || l == null || navire == null) return;
        long now = l.getGameTime();
        int e = t.etape(now);
        if (e != etape) {
            etape = e;
            changer(server, l, e);
            if (trajet == null) return;
        }
        if (e == Trajet.ENTREE && corps == 0 && t.arrivee() - now < 900) {                // 45 s avant : ses tronçons, sans attendre
            navire.demander();
            corps = 1;
        }
        if (e == Trajet.ANCRE) ancre(server, l, t, now);
        if (e >= Trajet.SORTIE && corps == 5 && ++repos >= 4) {
            if (navire.liberer() == 0) corps = 6;
            else repos = 0;
        }
        if (e == Trajet.FINI && (corps == 6 || corps == 0)) finir("parti");
    }

    private void changer(MinecraftServer server, ServerLevel l, int e) {
        if (e == Trajet.ENTREE) {
            son(CargoMod.SIRENE.get(), 1f);
            Outils.journal(id + " : entre sur la carte");
        } else if (e == Trajet.ANCRE) {
            son(CargoMod.SIRENE.get(), .9f);
            son(CargoMod.CHAINE.get(), 1f);
            Outils.annoncer(server, Outils.t("heraliz_evenements.cargo.ancre", "Le cargo a jeté l'ancre dans le secteur %s : il repart dans %s min", secteur(),
                    String.valueOf(reglages.escaleMin)), true);
        } else if (e == Trajet.SORTIE) {
            lever(server, l, "leve l'ancre");
            Outils.annoncer(server, Outils.t("heraliz_evenements.cargo.depart", "Le cargo lève l'ancre et repart vers le large"), false);
        }
    }

    private void ancre(MinecraftServer server, ServerLevel l, Trajet t, long now) {
        if (corps <= 1) {
            navire.demander();
            corps = 1;
            if (navire.prets()) {
                String o = navire.obstacle();
                if (o != null) {
                    Outils.journal(id + " : mouillage encombre (" + o + "), il repart");
                    raccourcir(now);
                    return;
                }
                ecarter(l, true);
                corps = 2;                                            // posé par les ticks suivants
            } else if (++attente > ATTENTE_MAX_S) {
                Outils.journal(id + " : troncons du mouillage pas prets en " + ATTENTE_MAX_S + " s, il repart");
                raccourcir(now);
            }
            return;
        }
        if (corps == 3 && escale == null) {
            escale = new Escale(l, navire.ancre, id, points, reglages, t);
            escale.ouvrir(secteur());
        }
        if (escale == null) return;
        escale.seconde(server, now);
        int reste = (int) ((t.depart() - now) / 20);
        int palier = reste <= 20 ? 3 : reste <= 60 ? 2 : reste <= 180 ? 1 : 0;
        if (palier > prevenu) {
            prevenu = palier;
            son(CargoMod.SIRENE.get(), 1f + .06f * palier);
            MutableComponent titre = Outils.t("heraliz_evenements.cargo.part", "Le cargo repart dans %s", Outils.duree(Math.max(1, reste) * 20L));
            MutableComponent texte = palier < 3 ? Outils.t("heraliz_evenements.cargo.part.texte", "Prends ce que tu peux et quitte le bord")
                    : Outils.t("heraliz_evenements.cargo.part.eau", "Ceux qui restent seront débarqués à l'eau");
            for (ServerPlayer p : l.players()) {
                if (navire.ancre.aBord(p.getX(), p.getY(), p.getZ())) Notifs.envoyer(p, titre, texte, palier < 2 ? Notifs.ALERTE : Notifs.DANGER, 6);
            }
        }
    }

    /** L'escale n'aura pas lieu : l'heure du départ devient maintenant. */
    private void raccourcir(long now) {
        Trajet t = trajet;
        if (t == null || mouillage == null) return;
        trajet = new Trajet(t.numero, t.x, t.z, t.cap, t.debut, (int) Math.max(20, now - t.arrivee()), t.vitesse, mouillage.entree(), mouillage.sortie());
        envoyer();
    }

    /** Fin de l'escale : gardes et caisses fermés, points donnés, tout le monde débarqué, corps des morts et objets déposés sur la plage, puis la mer revient (ticks). */
    private void lever(MinecraftServer server, ServerLevel l, String pourquoi) {
        if (escale != null) {
            escale.fermer(server, true);
            escale = null;
        }
        if (navire == null) return;
        if (corps >= 2 && corps <= 3) {
            int n = Rescapes.debarquer(l, navire.ancre, mouillage);
            Outils.journal(id + " : " + pourquoi + ", " + n + " joueur(s) debarque(s)");
            son(CargoMod.SIRENE.get(), .85f);
            corps = 4;
        } else if (corps == 1) {
            corps = 5;                                                // jamais posé : seulement ses tickets à rendre
            repos = 0;
        }
    }

    private void son(SoundEvent s, float ton) {
        Trajet t = trajet;
        if (t == null || niveau == null) return;
        t.place(niveau.getGameTime(), place);
        niveau.playSound(null, place.x, Coque.NIVEAU + 20, place.z, s, SoundSource.AMBIENT, 1f, ton);
    }

    // ------------------------------------------------------------------ par tick
    /** Hors événement : une comparaison. */
    void tick() {
        NavireMonde n = navire;
        Trajet t = trajet;
        ServerLevel l = niveau;
        if (n == null || t == null || l == null) return;
        try {
            if (corps == 2 && n.poser()) {
                corps = 3;
                HeralizEvenements.LOG.info("[cargo] {} : corps pose ({})", id, n);
            } else if (corps == 4 && n.retirer()) {
                corps = 5;
                repos = 0;
            }
            if ((etape == Trajet.ENTREE || etape == Trajet.SORTIE) && l.getGameTime() % 4 == 0) ecarter(l, false);
        } catch (RuntimeException ex) {
            HeralizEvenements.LOG.error("[cargo] {} : erreur, le navire est retire", id, ex);
            annuler(l.getServer(), "erreur");
        }
    }

    /**
     * Personne sous l'étrave : un nageur ou une barque dans la coque est écarté sur le côté, sans blessure. {@code pose} : au moment de poser le corps, tout ce qui est dans la boîte sort.
     */
    private void ecarter(ServerLevel l, boolean pose) {
        Trajet t = trajet;
        if (t == null) return;
        t.place(l.getGameTime(), place);
        double c = Math.cos(Math.toRadians(place.cap)), s = Math.sin(Math.toRadians(place.cap));
        for (ServerPlayer p : l.players()) {
            double dx = p.getX() - place.x, dz = p.getZ() - place.z;
            if (dx * dx + dz * dz > 75 * 75 || p.isSpectator() || p.getY() > Coque.NIVEAU + 24 || p.getY() < Coque.NIVEAU - 9) continue;
            double lx = dx * c + dz * s, lz = -dx * s + dz * c, w = demi(lx) + 1.3;
            if (Math.abs(lz) > w || w <= 1.3) continue;
            Entity e = p.getRootVehicle();
            double cote = lz >= 0 ? 1 : -1;
            if (pose || w - Math.abs(lz) > 3) {
                double nz = cote * (demi(lx) + 2.6);
                Vec3 q = new Vec3(place.x + lx * c - nz * s, Math.min(p.getY(), Coque.NIVEAU - .9), place.z + lx * s + nz * c);
                if (e instanceof ServerPlayer) p.connection.teleport(q.x, q.y, q.z, p.getYRot(), p.getXRot());
                else e.teleportTo(q.x, Coque.NIVEAU - .4, q.z);
            } else {
                e.setDeltaMovement(-s * cote * .45, e.getDeltaMovement().y, c * cote * .45);
                e.hurtMarked = true;
            }
        }
    }

    /** Demi-largeur de la coque à la flottaison (à peu près : elle s'affine aux deux bouts). */
    private static double demi(double lx) {
        if (lx > 49 || lx < -53) return 0;
        double k = lx > 25 ? (lx - 25) / 24 : lx < -30 ? (-30 - lx) / 26 : 0;
        return 8.7 * (1 - Math.pow(Math.min(1, k), 2.2) * (lx > 0 ? 1 : .6));
    }

    // ------------------------------------------------------------------ fin
    private void finir(String comment) {
        Outils.journal(id + " : " + comment);
        trajet = null;
        envoyer();
        navire = null;
        escale = null;
        mouillage = null;
        niveau = null;
    }

    /** Arrêt par le staff ou après une erreur : rien n'est donné, tout le monde est débarqué, la mer revient tout de suite. */
    public void annuler(MinecraftServer server, String motif) {
        if (trajet == null) return;
        ServerLevel l = niveau;
        if (escale != null) {
            escale.fermer(server, false);
            escale = null;
        }
        if (navire != null && l != null) {
            if (corps >= 2 && corps <= 4) {
                if (corps < 4) Rescapes.debarquer(l, navire.ancre, mouillage);
                navire.retirerTout();
            }
            navire.liberer();
            for (int i = 0; i < 3 && navire.liberer() != 0; i++) {
                // contrôle refait jusqu'à zéro différence
            }
        }
        Outils.annoncer(server, Outils.t("heraliz_evenements.cargo.annule", "Le cargo a fait demi-tour"), false);
        finir("annule (" + motif + "), rien n'est donne");
    }

    /** Arrêt du serveur : comme une annulation, mais les tronçons restent réservés jusqu'au bout (aucun enregistrement du mouillage). */
    public void arret(MinecraftServer server) {
        if (trajet == null) return;
        if (escale != null) {
            escale.fermer(server, false);
            escale = null;
        }
        if (navire != null && niveau != null && corps >= 2 && corps <= 4) {
            if (corps < 4) Rescapes.debarquer(niveau, navire.ancre, mouillage);
            navire.arret();
        }
        finir("annule (arret du serveur), rien n'est donne");
    }

    // ------------------------------------------------------------------ staff
    public String info(MinecraftServer server) {
        Trajet t = trajet;
        if (t == null || niveau == null) return "Aucun cargo en cours. Mouillages : " + String.join(", ", noms()) + ".";
        long now = niveau.getGameTime();
        t.place(now, place);
        String[] noms = {"annoncé", "en route vers le mouillage", "à l'ancre", "repart", "parti"};
        long[] fins = {t.debut, t.arrivee(), t.depart(), t.fin(), now};
        return id + " : " + noms[t.etape(now)] + " (" + mouillage.nom() + ", " + mouillage.x() + " " + mouillage.z() + "), navire en " + Math.round(place.x) + " " + Math.round(place.z)
                + ", étape suivante dans " + Math.max(0, (fins[t.etape(now)] - now) / 20) + " s" + (escale == null ? "" : ", " + escale.resume());
    }

    /** Le navire arrive tout de suite à son mouillage (essais). */
    public String mouiller(MinecraftServer server) {
        Trajet t = trajet;
        if (t == null || mouillage == null || niveau == null) return "Aucun cargo en cours.";
        long now = niveau.getGameTime();
        if (t.etape(now) >= Trajet.ANCRE) return "Déjà à l'ancre ou reparti.";
        trajet = new Trajet(t.numero, t.x, t.z, t.cap, now - t.dureeEntree + 40, t.escale, t.vitesse, mouillage.entree(), mouillage.sortie());
        envoyer();
        return "Il jette l'ancre dans 2 s (" + mouillage.x() + " " + mouillage.z() + ").";
    }

    /** Le navire repart dans 15 s (essais) ; en route : l'escale est annulée. */
    public String partir(MinecraftServer server) {
        Trajet t = trajet;
        if (t == null || mouillage == null || niveau == null) return "Aucun cargo en cours.";
        long now = niveau.getGameTime();
        if (t.etape(now) != Trajet.ANCRE) return "Il n'est pas à l'ancre.";
        trajet = new Trajet(t.numero, t.x, t.z, t.cap, t.debut, (int) (now + 300 - t.arrivee()), t.vitesse, mouillage.entree(), mouillage.sortie());
        if (escale != null) escale.trajet(trajet);
        envoyer();
        return "Il repart dans 15 s.";
    }

    /** Contrôle du staff et des essais : le mouillage de chaque place est-il bien de la mer nue (0 attendu hors escale) ? Ne lit que les tronçons déjà chargés. */
    public String verifier(MinecraftServer server) {
        ServerLevel l = server.overworld();
        Coque coque = Coque.get();
        if (coque == null) return "coque illisible";
        StringBuilder b = new StringBuilder();
        for (ReglagesCargo.Mouillage m : reglages.mouillages) {
            NavireMonde n = new NavireMonde(l, new CargoAncre(m.x(), m.z(), m.cap() / 90 & 3), coque);
            String o = n.obstacle();
            b.append(b.length() > 0 ? " ; " : "").append(m.nom()).append(" : ").append(o == null ? "0 difference" : o);
        }
        HeralizEvenements.LOG.info("[cargo] verifier : {}", b);
        return b.toString();
    }

    // ------------------------------------------------------------------ bases (CRac, par réflexion)
    @Nullable
    private static Method claimAt;
    private static boolean claimCherche;

    private boolean baseProche(ServerLevel l, ReglagesCargo.Mouillage m) {
        if (!claimCherche) {
            claimCherche = true;
            try {
                claimAt = Class.forName("fr.heraliz.crac.claim.ClaimManager").getMethod("getAt", ServerLevel.class, BlockPos.class);
            } catch (ReflectiveOperationException | LinkageError e) {
                claimAt = null;
            }
        }
        int r = reglages.loinDesBases;
        if (claimAt == null || r <= 0) return false;
        CargoAncre a = new CargoAncre(m.x(), m.z(), m.cap() / 90 & 3);
        try {
            for (int i = -56 - r; i <= 56 + r; i += 16) {
                for (int k = -10 - r; k <= 10 + r; k += 16) {
                    if (claimAt.invoke(null, l, BlockPos.containing(a.versMonde(i, 2, k))) != null) return true;
                }
            }
        } catch (ReflectiveOperationException | RuntimeException e) {
            return false;
        }
        return false;
    }
}
