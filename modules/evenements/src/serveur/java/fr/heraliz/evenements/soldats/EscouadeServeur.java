package fr.heraliz.evenements.soldats;

import fr.heraliz.evenements.Entites;
import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.evenements.serveur.Outils;
import fr.heraliz.noyau.api.ATerre;
import fr.heraliz.noyau.api.Matchs;
import fr.heraliz.noyau.api.Troncons;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * Une escouade (26/12) : la liste de ses hommes ({@link Fiche}, gardée même quand leur tronçon n'est pas chargé), ses cibles et
 * ses garde-fous. Chaque soldat décide pour lui ({@link SoldatServeur}) ; ici, une fois par seconde : apparitions, cibles
 * oubliées, allié proche du tireur, soldat coincé ramené ou compté mort, corps à enlever. Aucune recherche d'entités à chaque
 * tick. Public pour le convoi, qui fait monter et descendre ses hommes ; les autres événements passent par {@link Escouade}.
 */
public final class EscouadeServeur implements Escouade {
    final ServerLevel niveau;
    private final String evenement;
    final Ordres ordres;
    private final Suivi suivi;
    final ReglagesSoldats.Difficulte difficulte;
    final RandomSource alea = RandomSource.create();
    private final List<Fiche> hommes = new ArrayList<>();
    private final List<SoldatMortServeur> corps = new ArrayList<>();
    private final Map<UUID, Cible> cibles = new LinkedHashMap<>();
    private final Map<UUID, Double> degats = new HashMap<>();
    final List<Vec3> couverts = new ArrayList<>();
    private boolean combat, fini, retiree;
    private int horloge;
    /** Harcelés : heure du premier coup reçu sans riposte possible, 0 : non. */
    private long harceleDepuis;
    private boolean harceleDit;
    private long prochaineGrenade, dernierFumigene;
    /** Zombie proche à repousser quand aucun joueur ne les occupe. */
    @Nullable
    LivingEntity menace;

    /** Un joueur pourchassé : dernier coup reçu ou dernière fois qu'il a été vu (heure du jeu), et où. */
    static final class Cible {
        final UUID id;
        long contact, vu;
        @Nullable
        Vec3 ou;
        /** Rafales tirées vers lui depuis qu'il se tient là, et la dernière (heure du jeu). */
        int rafales;
        long derniere;
        @Nullable
        Vec3 camp;

        Cible(UUID id) {
            this.id = id;
        }
    }

    /** Un homme de l'escouade, présent dans le monde ou non. */
    public final class Fiche {
        final ReglagesSoldats.Homme r;
        public final Role role;
        Poste poste;
        @Nullable
        SupportMobile support;
        final float pvMax;
        float pv;
        final byte tenue;
        final String arme;
        /** Place actuelle (repère de l'objet mobile s'il en a un, sinon du monde). */
        Vec3 place;
        @Nullable
        SoldatServeur entite;
        boolean mort;
        /** Assis dans un véhicule : vivant, mais pas dans le monde. */
        boolean aBord;
        /** Mal en point (coincé, à l'eau, hors de sa zone) depuis cette heure ; 0 : tout va bien. */
        long mal;
        /** Il ne bouge pas de sa place (tireur de tourelle). */
        boolean fixe;

        Fiche(Poste p, @Nullable SupportMobile s) {
            this.role = p.role();
            this.r = ReglagesSoldats.homme(role);
            this.poste = p;
            this.support = s;
            this.place = p.point();
            this.pvMax = (float) (r.pv() * difficulte.vie());
            this.pv = pvMax;
            this.tenue = role == Role.MINIGUN ? Soldat.LOURD : role == Role.CHEF ? Soldat.CHEF : alea.nextBoolean() ? Soldat.CASQUE : Soldat.CASQUE_2;
            this.arme = r.armes().isEmpty() ? "" : r.armes().get(alea.nextInt(r.armes().size()));
        }

        public boolean mort() {
            return mort;
        }

        public boolean aBord() {
            return aBord;
        }

        /** Numéro de l'entité présente dans le monde, 0 : aucune. */
        public int entite() {
            return entite == null || entite.isRemoved() ? 0 : entite.getId();
        }

        /** Place dans le monde (pas pour un homme assis dans un véhicule). */
        public Vec3 dansLeMonde() {
            return support == null ? place : support.versMonde(place.x, place.y, place.z, niveau.getGameTime());
        }

        /** Descend d'un véhicule : apparaît ici, et tient ce poste. */
        public void descendre(Vec3 ou, Poste p) {
            aBord = false;
            poste = p;
            place = ou;
            mal = 0;
            apparaitre(this);
        }

        /** Porté par un objet mobile : remis à sa place s'il a pris du retard (tronçon chargé mais arrêté, loin des joueurs). */
        public void recaler() {
            if (support == null || entite == null || entite.isRemoved()) return;
            Vec3 p = dansLeMonde();
            if (entite.distanceToSqr(p) > 9) entite.setPos(p.x, p.y, p.z);
        }

        /** Nouvelle place à tenir : il y va dès que tout est calme. */
        public void poster(Poste p) {
            poste = p;
        }

        /** Meurt tout de suite (son véhicule explose) ; un tireur caché se tait seulement. */
        public void tuer(@Nullable ServerPlayer par) {
            if (mort) return;
            if (role == Role.TOURELLE || entite == null || entite.isRemoved()) {
                mort = true;
                if (entite != null) entite.discard();
                entite = null;
                if (role != Role.TOURELLE) {
                    suivi.mort(EscouadeServeur.this, role, dansLeMonde(), par);
                    verifierFin();
                }
                return;
            }
            entite.hurt(niveau.damageSources().explosion(null, par), 100_000f);
        }

        /** Remonte dans un véhicule : il n'est plus dans le monde, sa vie est gardée. */
        public void remonter() {
            if (entite != null) {
                pv = entite.getHealth();
                entite.discard();
                entite = null;
            }
            aBord = true;
            mal = 0;
        }
    }

    EscouadeServeur(ServerLevel niveau, String evenement, Ordres ordres, Suivi suivi) {
        this.niveau = niveau;
        this.evenement = evenement;
        this.ordres = ordres;
        this.suivi = suivi;
        this.difficulte = ReglagesSoldats.difficulte(ordres.difficulte);
    }

    // ------------------------------------------------------------------ hommes
    @Override
    public void renfort(List<Poste> postes) {
        for (Poste p : postes) ajouter(p, ordres.support);
    }

    public Fiche ajouter(Poste p, @Nullable SupportMobile s) {
        Fiche f = new Fiche(p, s);
        hommes.add(f);
        fini = false;
        apparaitre(f);
        return f;
    }

    /** Un homme assis dans un véhicule : compté vivant, il apparaîtra en descendant ({@link Fiche#descendre}). */
    public Fiche embarquer(Role role) {
        Fiche f = new Fiche(Poste.garde(Vec3.ZERO, 0, role), null);
        f.aBord = true;
        hommes.add(f);
        fini = false;
        return f;
    }

    /** Tireur porté par un véhicule, à une place fixe de son repère. */
    public Fiche tireur(SupportMobile s, Vec3 local, Role role) {
        Fiche f = new Fiche(Poste.garde(local, 0, role), s);
        f.fixe = true;
        hommes.add(f);
        fini = false;
        apparaitre(f);
        return f;
    }

    private void apparaitre(Fiche f) {
        if (f.mort || f.aBord || f.entite != null && !f.entite.isRemoved()) return;
        Vec3 p = f.dansLeMonde();
        if (!Troncons.charge(niveau, BlockPos.containing(p))) return;
        SoldatServeur s = Entites.SOLDAT.get().create(niveau) instanceof SoldatServeur x ? x : null;
        if (s == null) return;
        float cap = f.support == null ? f.poste.cap() : f.poste.cap() + f.support.cap(niveau.getGameTime());
        s.moveTo(p.x, p.y, p.z, cap, 0);
        s.incarner(this, f);
        niveau.addFreshEntity(s);
        f.entite = s;
        SuiviDeLoin.etendre(s, 112);
    }

    /** Un des siens est mort. */
    void mort(SoldatServeur s, @Nullable ServerPlayer par) {
        if (perteLoin == 0 && par != null && par.distanceToSqr(s) > aPortee() * aPortee()) perteLoin = niveau.getGameTime();
        Fiche f = s.fiche();
        if (f == null || f.mort) return;
        f.mort = true;
        f.entite = null;
        Vec3 ou = s.position();
        if (f.role != Role.TOURELLE && !retiree) {
            SoldatMortServeur c = Entites.SOLDAT_MORT.get().create(niveau) instanceof SoldatMortServeur x ? x : null;
            if (c != null) {
                SupportMobile porte = f.fixe ? null : f.support;
                Vec3 pose = f.fixe ? auSol(ou) : ou;
                Vector3f local = new Vector3f();
                if (porte != null) {
                    Vec3 l = porte.versLocal(ou.x, ou.y, ou.z, niveau.getGameTime());
                    local.set((float) l.x, (float) l.y, (float) l.z);
                }
                c.preparer(f.tenue, porte, local, ReglagesSoldats.butin(ordres.butin.isEmpty() ? f.r.butin() : ordres.butin), alea);
                c.moveTo(pose.x, pose.y, pose.z, s.yBodyRot, 0);
                c.gardiens = this;
                niveau.addFreshEntity(c);
                corps.add(c);
            }
        }
        suivi.mort(this, f.role, ou, par);
        verifierFin();
    }

    /** Tué dans une tourelle : son corps tombe au pied du véhicule. */
    private Vec3 auSol(Vec3 p) {
        for (int i = 0; i < 8; i++) {
            double a = i * Math.PI / 4, x = p.x + Math.cos(a) * 2.2, z = p.z + Math.sin(a) * 2.2, y = SolSoldats.sol(niveau, x, p.y - 1.5, z, 3);
            if (!Double.isNaN(y)) return new Vec3(x, y, z);
        }
        return new Vec3(p.x, p.y - 2, p.z);
    }

    private void verifierFin() {
        if (fini || retiree || vivants() > 0) return;
        fini = true;
        combat = false;
        for (Fiche f : hommes) {
            if (f.role == Role.TOURELLE && !f.mort) {
                f.mort = true;
                if (f.entite != null) f.entite.discard();
                f.entite = null;
            }
        }
        suivi.fini(this);
    }

    @Override
    public String evenement() {
        return evenement;
    }

    /** Les tireurs cachés d'une tourelle ne comptent pas : on ne peut pas les tuer. */
    @Override
    public int vivants() {
        int n = 0;
        for (Fiche f : hommes) if (!f.mort && f.role != Role.TOURELLE) n++;
        return n;
    }

    @Override
    public int total() {
        int n = 0;
        for (Fiche f : hommes) if (f.role != Role.TOURELLE) n++;
        return n;
    }

    public List<Fiche> hommes() {
        return Collections.unmodifiableList(hommes);
    }

    @Override
    public boolean enCombat() {
        return combat;
    }

    @Override
    public void couverts(List<Vec3> points) {
        couverts.clear();
        couverts.addAll(points);
    }

    @Override
    public Set<UUID> cibles() {
        return new HashSet<>(cibles.keySet());
    }

    @Override
    public Map<UUID, Double> degats() {
        return Collections.unmodifiableMap(degats);
    }

    double portee() {
        return ordres.portee > 0 ? ordres.portee : difficulte.portee();
    }

    /** Jusqu'où ils ripostent : qui les touche de plus loin que leur portée se fait tirer dessus quand même. Au-delà, l'événement s'en va (harcele). */
    private double riposte() {
        return Math.max(portee(), ReglagesSoldats.porteeRiposte);
    }

    /** Jusqu'où tirer sur ce joueur : plus loin s'il les a touchés dans les 15 dernières secondes. */
    double porteeContre(ServerPlayer p) {
        Cible c = cibles.get(p.getUUID());
        return c != null && niveau.getGameTime() - c.contact < 300 ? riposte() : portee();
    }

    // ------------------------------------------------------------------ réglage du tir
    /** Une rafale vient de partir vers ce joueur : s'il n'a pas bougé, la suivante sera plus juste. Quatre blocs de côté, ou dix secondes de calme : tout est à refaire. */
    void rafale(ServerPlayer p) {
        Cible c = cibles.get(p.getUUID());
        if (c == null || difficulte.reglage() >= 1) return;
        long t = niveau.getGameTime();
        if (c.camp == null || t - c.derniere > 200 || p.position().distanceToSqr(c.camp) > 16) {
            c.camp = p.position();
            c.rafales = 0;
        }
        c.derniere = t;
        c.rafales++;
    }

    /** Part de l'écart des tirs qui reste contre ce joueur (1 : tout). */
    double reglage(ServerPlayer p) {
        double r = difficulte.reglage();
        Cible c = r >= 1 || tireurLoin != null ? null : cibles.get(p.getUUID());      // jamais de loin : ils n'y sont pas des tireurs d'élite
        if (c == null || c.camp == null || niveau.getGameTime() - c.derniere > 200 || p.position().distanceToSqr(c.camp) > 16) return 1;
        return Math.max(r, Math.pow(0.95, c.rafales));       // une part de l'écart, la même à toute distance : plus loin reste plus facile
    }

    // ------------------------------------------------------------------ attaqués de loin
    /** Celui qui les attaque de plus loin que leur portée ; null : combat normal. Revu une fois par seconde. */
    @Nullable
    private ServerPlayer tireurLoin;
    /** Ceux qui se rapprochent de lui, d'abri en abri (deux au plus) ; les autres restent à couvert. */
    private final List<Fiche> eclaireurs = new ArrayList<>(2);
    /** Heure où l'un d'eux est tombé sous un tir de trop loin, 0 : non. Ils décrochent peu après : sans ça, un tireur d'élite les abattait un par un. */
    private long perteLoin;
    /** Ils décrochent : plus personne ne se bat, chacun court à son poste. */
    private boolean repli;

    /** Au-delà, on les attaque « de loin ». */
    private double aPortee() {
        return Math.min(portee() * 1.1, ReglagesSoldats.loinDes);
    }

    @Nullable
    ServerPlayer tireurLoin() {
        return tireurLoin;
    }

    boolean eclaireur(@Nullable Fiche f) {
        return tireurLoin != null && eclaireurs.contains(f);
    }

    boolean enRepli() {
        return repli;
    }

    /** Vrai : ils lâchent le combat et courent à leurs postes ; faux : ils se battent de nouveau. */
    public void replier(boolean oui) {
        repli = oui;
        if (oui) {
            tireurLoin = null;
            eclaireurs.clear();
        }
    }

    /** Une de leurs balles a touché un joueur : attaqués de loin, le temps avant de décrocher repart de là (remis à zéro, il ne repartait qu'au tir suivant du joueur). */
    void blesse() {
        if (harceleDepuis > 0) harceleDepuis = niveau.getGameTime();
    }

    private void aDistance(long t) {
        ServerPlayer pres = null;
        double mieux = Double.MAX_VALUE;
        if (combat && !repli) {
            for (Cible c : cibles.values()) {
                if (t - c.contact > 600) continue;
                ServerPlayer p = niveau.getServer().getPlayerList().getPlayer(c.id);
                if (p == null || p.level() != niveau || !visable(p)) continue;
                double d = auPlusPres(p);
                if (d < mieux) {
                    mieux = d;
                    pres = p;
                }
            }
        }
        if (pres == null || mieux <= aPortee() * aPortee()) {
            tireurLoin = null;
            eclaireurs.clear();
            return;
        }
        tireurLoin = pres;
        eclaireurs.removeIf(f -> !mobile(f));
        int n = 0;
        for (Fiche f : hommes) if (mobile(f)) n++;
        int veut = n >= 4 ? 2 : n >= 2 ? 1 : 0;
        while (eclaireurs.size() < veut) {
            Fiche choisi = null;
            double d = Double.MAX_VALUE;
            for (Fiche f : hommes) {
                if (!mobile(f) || f.role == Role.PRECISION || f.role == Role.CHEF || eclaireurs.contains(f)) continue;
                double x = f.entite.distanceToSqr(pres);
                if (x < d) {
                    d = x;
                    choisi = f;
                }
            }
            if (choisi == null) break;
            eclaireurs.add(choisi);
        }
    }

    /** À pied, libre de ses mouvements sur la terre ferme. */
    private static boolean mobile(Fiche f) {
        return !f.mort && !f.aBord && !f.fixe && f.support == null && f.role != Role.MINIGUN && f.entite != null && !f.entite.isRemoved();
    }

    // ------------------------------------------------------------------ vol sous leur nez
    /** Blocs : un soldat debout plus près que ça voit qu'on touche à la cargaison ou à un mort. */
    private static final double SURVEILLE = 32;
    /** Joueurs avertis : heure de leur dernier essai. */
    private final Map<UUID, Long> avertis = new HashMap<>();

    /**
     * Ce joueur touche à une caisse ou au corps d'un des leurs. Vrai : il peut (personne debout près de lui, ou déjà en combat avec eux). Sinon il est
     * averti la première fois ; s'il recommence dans les 30 s (un clic resté appuyé ne compte pas), c'est une attaque comme un tir, et il est visé.
     * {@code dire} : l'avertissement s'affiche ici (barre d'action) ; faux : l'appelant s'en charge.
     */
    public boolean toucher(ServerPlayer p, boolean dire) {
        if (retiree || fini || p.isCreative() || estCible(p) || ordres.engagement == Engagement.A_VUE || !surveille(p)) return true;
        long t = niveau.getGameTime(), avant = avertis.getOrDefault(p.getUUID(), Long.MIN_VALUE / 2);
        avertis.put(p.getUUID(), t);
        if (t - avant < 10) return false;                 // le même clic, resté appuyé : chaque répétition repousse l'attente
        if (t - avant > 600) {
            if (dire) p.displayClientMessage(Outils.t("heraliz_evenements.soldat.averti", "Les soldats te surveillent · insiste et ils tirent").withStyle(net.minecraft.ChatFormatting.RED), true);
            return false;
        }
        avertis.remove(p.getUUID());
        HeralizEvenements.LOG.info("[evenements] {} : {} touche a la cargaison ou a un corps malgre l'avertissement, il devient une cible", evenement, p.getGameProfile().getName());
        alerter(p);
        return true;
    }

    private boolean surveille(ServerPlayer p) {
        for (Fiche f : hommes) {
            if (!f.mort && !f.aBord && f.entite != null && !f.entite.isRemoved() && f.entite.distanceToSqr(p) < SURVEILLE * SURVEILLE) return true;
        }
        return false;
    }

    // ------------------------------------------------------------------ cibles
    /** Peut être visé : en survie, debout, visible des autres joueurs, pas en match. */
    static boolean visable(ServerPlayer p) {
        return p.isAlive() && !p.isCreative() && !p.isSpectator() && !p.isInvisible() && !p.isInvulnerable() && !ATerre.aTerre(p) && !Matchs.enMatch(p);
    }

    boolean estCible(ServerPlayer p) {
        return cibles.containsKey(p.getUUID());
    }

    Map<UUID, Cible> lesCibles() {
        return cibles;
    }

    @Override
    public void alerter(ServerPlayer p) {
        if (retiree || fini || p.isCreative() || p.isSpectator()) return;
        long t = niveau.getGameTime();
        Cible c = cibles.get(p.getUUID());
        if (c == null) cibles.put(p.getUUID(), c = new Cible(p.getUUID()));
        c.contact = t;
        c.ou = p.position();
        // attaqués de loin, même sur un véhicule seulement : le temps compte à partir de là
        if (harceleDepuis == 0 && auPlusPres(p) > aPortee() * aPortee()) {
            harceleDepuis = t;
            harceleDit = false;
        }
        if (!combat) {
            combat = true;
            if (debutCombat == 0) debutCombat = t;
            suivi.alerte(this, p);
        }
    }

    /** Un soldat a été touché par ce joueur. */
    void touche(SoldatServeur s, ServerPlayer p, float montant) {
        degats.merge(p.getUUID(), (double) montant, Double::sum);
        alerter(p);
        long t = niveau.getGameTime();
        boolean loin = p.distanceToSqr(s) > aPortee() * aPortee();
        Cible c = cibles.get(p.getUUID());
        if (loin || c != null && t - c.vu > 100) {
            if (harceleDepuis == 0) {
                harceleDepuis = t;
                harceleDit = false;
            }
            fumigene(s);
        }
    }

    /** Ce joueur est vu par l'un d'eux : le combat continue tant qu'on le voit. */
    void vu(ServerPlayer p) {
        Cible c = cibles.get(p.getUUID());
        if (c == null) return;
        c.vu = niveau.getGameTime();
        c.ou = p.position();
        if (auPlusPres(p) < aPortee() * aPortee()) harceleDepuis = 0;
    }

    /** Distance au carré de ce joueur à l'homme présent le plus proche (un convoi fait 25 blocs de long : le premier de la liste pouvait être tout au bout). */
    private double auPlusPres(ServerPlayer p) {
        double d = Double.MAX_VALUE;
        for (Fiche f : hommes) if (!f.mort && !f.aBord) d = Math.min(d, p.distanceToSqr(f.dansLeMonde()));
        return d;
    }

    // ------------------------------------------------------------------ mesures d'un combat (journal)
    private int tirs, touches, regards, caches;
    /** Au bout de combien de secondes un joueur est tombé à terre pour la première fois ; -1 : jamais. */
    private int tombe = -1;
    private double distances, pris;
    private long debutCombat;

    /** Une balle est partie. */
    void tir() {
        tirs++;
    }

    /** Une balle a touché sa cible, pour tant de dégâts avant l'armure. */
    void touche(double degats) {
        touches++;
        pris += degats;
    }

    /** Un homme à pied en combat, quatre fois par seconde : à combien de sa cible, et à l'abri sans la voir ? */
    void regard(double distance, boolean cache) {
        regards++;
        distances += distance;
        if (cache) caches++;
    }

    /** Ce que ce combat a donné jusqu'ici ; vide : pas de combat. */
    public String bilan() {
        if (debutCombat == 0) return "";
        return "combat de " + (niveau.getGameTime() - debutCombat) / 20 + " s, " + tirs + " balles tirees, " + touches + " au but (" + Math.round(pris) + " degats avant armure), "
                + (regards == 0 ? "aucun homme a pied en combat" : "cible a " + Math.round(distances / regards) + " blocs en moyenne, " + 100 * caches / regards + " % du temps a l'abri sans la voir")
                + (tombe >= 0 ? ", premier joueur a terre au bout de " + tombe + " s" : "") + (tireurLoin != null ? ", ATTAQUES DE LOIN" : "");
    }

    private void direBilan() {
        if (debutCombat == 0) return;
        HeralizEvenements.LOG.info("[evenements] {} : {}", evenement, bilan());
        debutCombat = 0;
        tirs = touches = regards = caches = 0;
        distances = pris = 0;
        tombe = -1;
    }

    /** Un fumigène devant celui qui est touché sans voir d'où ça vient, au plus toutes les 25 s. */
    private void fumigene(SoldatServeur s) {
        long t = niveau.getGameTime();
        if (t - dernierFumigene < 500) return;
        dernierFumigene = t;
        fr.heraliz.evenements.reseau.Reseau.pres(niveau, s.getX(), s.getY(), s.getZ(), 160,
                new fr.heraliz.evenements.reseau.Reseau.Effet(fr.heraliz.evenements.reseau.Reseau.Effet.FUMIGENE, s.getX(), s.getY(), s.getZ()));
        fumeeJusqua = t + 240;
        fumeeOu = s.position();
    }

    private long fumeeJusqua;
    private Vec3 fumeeOu = Vec3.ZERO;

    /** Le regard passe-t-il dans le nuage du fumigène (les soldats ne voient pas mieux que les joueurs au travers) ? */
    boolean dansLaFumee(Vec3 a, Vec3 b) {
        if (niveau.getGameTime() > fumeeJusqua) return false;
        Vec3 d = b.subtract(a);
        double l = d.lengthSqr(), k = l < 1e-6 ? 0 : Math.max(0, Math.min(1, fumeeOu.subtract(a).dot(d) / l));
        return a.add(d.scale(k)).distanceToSqr(fumeeOu.add(0, 1.2, 0)) < 9;
    }

    boolean grenadePermise() {
        long t = niveau.getGameTime();
        if (t < prochaineGrenade) return false;
        prochaineGrenade = t + ReglagesSoldats.grenadeS * 20L;
        return true;
    }

    @Override
    public void oublier() {
        cibles.clear();
        harceleDepuis = 0;
        if (combat) {
            direBilan();
            combat = false;
            suivi.calme(this);
        }
    }

    // ------------------------------------------------------------------ chaque tick, chaque seconde
    void tick() {
        horloge++;
        if (horloge % 20 != 0) return;
        if (!corps.isEmpty()) corps();
        if (retiree || fini) {
            if (corps.isEmpty()) Escouades.oublier(this);
            return;
        }
        long t = niveau.getGameTime();
        lesHommes(t);
        if (retiree || fini) return;
        lesCibles(t);
        aDistance(t);
        if (horloge % 40 == 0) menace = combat ? null : chercherMenace();
        if (tireurLoin == null) perteLoin = 0;                                       // il s'est rapproché : on se bat
        boolean perte = perteLoin > 0 && t - perteLoin >= ReglagesSoldats.perteS * 20L;
        if (perte || harceleDepuis > 0 && !harceleDit && t - harceleDepuis >= ReglagesSoldats.harceleS * 20L) {
            perteLoin = 0;
            harceleDit = true;
            suivi.harcele(this);
        }
    }

    private void corps() {
        long t = niveau.getGameTime();
        for (Iterator<SoldatMortServeur> it = corps.iterator(); it.hasNext(); ) {
            SoldatMortServeur c = it.next();
            if (c.isRemoved()) {
                it.remove();
            } else if (t >= c.expire || c.vide() && c.expire - t > 600) {
                if (c.vide() && t < c.expire) {
                    c.expire = t + 600;      // fouillé jusqu'au bout : encore 30 s
                    continue;
                }
                c.discard();
                it.remove();
            }
        }
    }

    private void lesHommes(long t) {
        for (int i = 0; i < hommes.size(); i++) {
            Fiche f = hommes.get(i);
            if (f.mort || f.aBord) continue;
            SoldatServeur s = f.entite;
            if (s == null || s.isRemoved()) {
                f.entite = null;
                apparaitre(f);
                continue;
            }
            f.pv = s.getHealth();
            f.place = s.place();
            if (f.fixe) continue;
            boolean dehors = !ordres.zone.contient(f.place.x, f.place.y, f.place.z);
            if (!s.isInWater() && !dehors && !s.coince()) {
                f.mal = 0;
                continue;
            }
            if (f.mal == 0) f.mal = t;
            long depuis = t - f.mal;
            if (depuis >= ReglagesSoldats.perduS * 20L) {
                HeralizEvenements.LOG.info("[evenements] {} : un soldat coince en {} compte mort", evenement, s.blockPosition().toShortString());
                s.discard();
                f.mort = true;
                f.entite = null;
                suivi.mort(this, f.role, s.position(), null);
                verifierFin();
                if (fini) return;
            } else if (depuis >= ReglagesSoldats.coinceS * 20L && !regarde(s)) {
                Vec3 p = f.poste.point(), m = f.support == null ? p : f.support.versMonde(p.x, p.y, p.z, t);
                if (Troncons.charge(niveau, BlockPos.containing(m))) {
                    s.replacer(p, m);
                    f.mal = 0;
                }
            }
        }
    }

    /** Quelqu'un est assez près pour le voir disparaître ? */
    private boolean regarde(SoldatServeur s) {
        for (ServerPlayer p : niveau.players()) if (!p.isSpectator() && p.distanceToSqr(s) < 24 * 24) return true;
        return false;
    }

    private void lesCibles(long t) {
        if (cibles.isEmpty()) return;
        long oubli = ReglagesSoldats.oubliS * 20L;
        List<ServerPlayer> proches = null;
        for (Iterator<Cible> it = cibles.values().iterator(); it.hasNext(); ) {
            Cible c = it.next();
            ServerPlayer p = niveau.getServer().getPlayerList().getPlayer(c.id);
            if (tombe < 0 && debutCombat > 0 && p != null && (ATerre.aTerre(p) || !p.isAlive())) tombe = (int) (t - debutCombat) / 20;
            if (t - Math.max(c.contact, c.vu) > oubli || p != null && (!p.isAlive() || p.level() != niveau || p.isCreative() || p.isSpectator())) {
                it.remove();
                continue;
            }
            // allié du même clan à côté de celui qui a tiré : cible lui aussi (contact récent seulement)
            if (p != null && t - c.contact < 100 && ReglagesSoldats.groupe > 0) {
                UUID clan = Outils.clanDe(c.id);
                if (clan == null) continue;
                for (ServerPlayer q : niveau.players()) {
                    if (q == p || cibles.containsKey(q.getUUID()) || !visable(q) || q.distanceToSqr(p) > ReglagesSoldats.groupe * ReglagesSoldats.groupe) continue;
                    if (clan.equals(Outils.clanDe(q.getUUID()))) {
                        if (proches == null) proches = new ArrayList<>();
                        proches.add(q);
                    }
                }
            }
        }
        if (proches != null) {
            for (ServerPlayer q : proches) {
                Cible c = new Cible(q.getUUID());
                c.vu = t;       // jamais « contact » : ses propres alliés ne deviennent pas des cibles à la chaîne
                c.ou = q.position();
                cibles.putIfAbsent(q.getUUID(), c);
            }
        }
        if (cibles.isEmpty() && combat) {
            direBilan();
            combat = false;
            harceleDepuis = 0;
            suivi.calme(this);
        }
    }

    /** Une recherche toutes les 2 s, autour d'un homme tiré au hasard, seulement si des joueurs sont près (sinon personne ne tourne). */
    @Nullable
    private LivingEntity chercherMenace() {
        if (hommes.isEmpty()) return null;
        Fiche f = hommes.get(alea.nextInt(hommes.size()));
        if (f.mort || f.aBord || f.entite == null || f.entite.isRemoved()) return null;
        AABB b = f.entite.getBoundingBox().inflate(11, 3, 11);
        for (Monster m : niveau.getEntitiesOfClass(Monster.class, b, m -> m.isAlive() && m instanceof Enemy)) return m;
        return null;
    }

    /** Met cet objet dans le corps du chef, sinon du dernier tombé (cargaison sans coffre) ; faux : plus aucun corps. */
    public boolean glisser(net.minecraft.world.item.ItemStack s) {
        SoldatMortServeur ou = null;
        for (SoldatMortServeur c : corps) if (!c.isRemoved() && (ou == null || c.tenue() == Soldat.CHEF || ou.tenue() != Soldat.CHEF)) ou = c;
        return ou != null && ou.glisser(s);
    }

    @Override
    public void retirer(boolean corpsAussi) {
        direBilan();
        retiree = true;
        combat = false;
        cibles.clear();
        for (Fiche f : hommes) {
            if (f.entite != null) f.entite.discard();
            f.entite = null;
        }
        if (corpsAussi) {
            for (SoldatMortServeur c : corps) c.discard();
            corps.clear();
        }
        if (corps.isEmpty()) Escouades.oublier(this);
    }

    boolean retiree() {
        return retiree;
    }
}
