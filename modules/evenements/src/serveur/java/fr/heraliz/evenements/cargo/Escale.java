package fr.heraliz.evenements.cargo;

import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.evenements.serveur.EtatApi;
import fr.heraliz.evenements.serveur.Outils;
import fr.heraliz.noyau.api.ATerre;
import fr.heraliz.noyau.api.Notifs;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.network.PacketDistributor;

import javax.annotation.Nullable;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.UUID;
import java.util.function.Predicate;

/**
 * L'escale du cargo : les caisses verrouillées qu'il faut tenir, le butin libre, les gardes, les points.
 * <ul>
 * <li><b>Tenir une caisse</b> : rester à côté, debout, sur le même pont. Une seconde comptée par seconde tant qu'un seul camp (un clan, ou un joueur sans clan) est là ; deux camps : le
 * compte s'arrête (contestée) ; personne : il recule doucement après quelques secondes. À zéro, elle s'ouvre pour de bon : une minute pour le camp qui l'a tenue, puis pour tous. Tous ceux
 * qui sont à bord voient le compte à rebours de chaque caisse.</li>
 * <li><b>Points de saison</b> : par caisse, partagés entre les clans selon leurs secondes de tenue ({@code cargo_caisse}, {@code cargo_t7}) ; par garde tué ({@code cargo_garde}, compté à la
 * fin de l'escale, nombre plafonné). Notés « récompensé » sur le disque avant d'être donnés.</li>
 * <li>Conteneurs posés par HeraliZ Loot (réflexion) ; ils partent avec le navire.</li>
 * </ul>
 */
public final class Escale {
    private static final Random ALEA = new Random();
    /** Une minute pour le camp qui a tenu la caisse, puis ouverte à tous. */
    private static final long RESERVE = 1200;

    private static final class Etat {
        final ReglagesCargo.Caisse c;
        final String evenement;
        final Vec3 centre;
        final BlockPos pos;
        double tenu;
        int seul, etat = CargoMod.Caisses.FERMEE;
        boolean ouverte, posee, fouillee;
        long reserve;
        @Nullable
        UUID camp;
        /** Secondes de tenue par camp, et un joueur de ce camp (pour ses points). */
        final Map<UUID, Integer> tenues = new HashMap<>();
        final Map<UUID, UUID> temoins = new HashMap<>();

        Etat(ReglagesCargo.Caisse c, String evenement, Vec3 centre, BlockPos pos) {
            this.c = c;
            this.evenement = evenement;
            this.centre = centre;
            this.pos = pos;
        }
    }

    private final ServerLevel niveau;
    private final CargoAncre ancre;
    private final String id;
    private final boolean points;
    private final ReglagesCargo r;
    private Trajet trajet;
    private final List<Etat> caisses = new ArrayList<>();
    private final Set<UUID> participants = new HashSet<>();
    @Nullable
    private GardesCargo gardes;
    private final List<ServerPlayer> aBord = new ArrayList<>();

    Escale(ServerLevel niveau, CargoAncre ancre, String id, boolean points, ReglagesCargo r, Trajet trajet) {
        this.niveau = niveau;
        this.ancre = ancre;
        this.id = id;
        this.points = points;
        this.r = r;
        this.trajet = trajet;
    }

    /** Départ avancé (staff) : les comptes à rebours suivent. */
    void trajet(Trajet t) {
        trajet = t;
    }

    // ------------------------------------------------------------------ mise en place
    void ouvrir(String secteur) {
        int presence = (int) Math.max(1200, trajet.depart() - niveau.getGameTime() + 1200), poses = 0;
        for (ReglagesCargo.Caisse c : r.caisses) {
            String ev = id + "/" + (caisses.size() + 1);
            BlockPos p = Coque.versMonde(ancre, c.x(), c.y(), c.z(), new BlockPos.MutableBlockPos()).immutable();
            Etat e = new Etat(c, ev, Vec3.atCenterOf(p), p);
            EtatApi.ouvrir(ev, points, secteur);                      // l'objet d'événement du coffre : essai ou non
            e.posee = poser(p, face(c.face()), c.conteneur(), presence, ev);
            if (!e.posee) Outils.journal(ev + " : caisse " + c.nom() + " (" + c.conteneur() + ") impossible en " + p.toShortString());
            else poses++;
            caisses.add(e);
        }
        int libres = 0;
        for (ReglagesCargo.Loot l : r.loots) {
            BlockPos p = Coque.versMonde(ancre, l.x(), l.y(), l.z(), new BlockPos.MutableBlockPos()).immutable();
            if (poser(p, face(l.face()), l.conteneur(), presence, "")) libres++;
        }
        Coque c = Coque.get();
        if (c != null && !r.groupes.isEmpty()) {
            try {
                gardes = new GardesCargo(niveau, id, ancre, c, r);
            } catch (RuntimeException | LinkageError ex) {
                HeralizEvenements.LOG.error("[cargo] gardes impossibles : escale sans gardes", ex);
            }
        }
        Outils.journal(id + " : a l'ancre, " + poses + " caisse(s) a tenir, " + libres + " conteneur(s), " + (gardes == null ? 0 : gardes.total()) + " garde(s)");
    }

    /** « +x » (vers l'avant), « -x », « +z » (tribord), « -z » : face avant d'un conteneur, dans le monde. */
    private Direction face(String s) {
        Vec3 d = switch (s) {
            case "-x" -> new Vec3(-1, 0, 0);
            case "+z" -> new Vec3(0, 0, 1);
            case "-z" -> new Vec3(0, 0, -1);
            default -> new Vec3(1, 0, 0);
        };
        Vec3 o = ancre.versMonde(0, 0, 0), w = ancre.versMonde(d.x, 0, d.z).subtract(o);
        return Direction.getNearest(w.x, 0, w.z);
    }

    @Nullable
    private static Method coffreT7, conteneur, noms;
    private static boolean cherche;

    private static void chercher() {
        if (cherche) return;
        cherche = true;
        try {
            coffreT7 = Class.forName("fr.heraliz.loot.PointsT7").getMethod("apparaitre", ServerLevel.class, BlockPos.class, Direction.class, String.class, int.class, String.class, String.class);
            Class<?> c = Class.forName("fr.heraliz.loot.ConteneursEvenement");
            conteneur = c.getMethod("poser", ServerLevel.class, BlockPos.class, Direction.class, String.class, int.class, String.class, Predicate.class);
            noms = c.getMethod("noms", String.class);
        } catch (ReflectiveOperationException | LinkageError e) {
            HeralizEvenements.LOG.warn("[cargo] HeraliZ Loot absent ou trop ancien : cargo sans butin ({})", e.toString());
        }
    }

    /** Pose un coffre T7 (« t7_… »), un conteneur nommé, ou un conteneur au hasard d'un palier (« t5 »). */
    private boolean poser(BlockPos p, Direction face, String nom, int presence, String evenement) {
        chercher();
        try {
            if (nom.startsWith("t7_")) return coffreT7 != null && (boolean) coffreT7.invoke(null, niveau, p, face, nom, presence, "", evenement);
            if (conteneur == null || noms == null) return false;
            if (nom.length() > 2) return (boolean) conteneur.invoke(null, niveau, p, face, nom, presence, evenement, (Predicate<AABB>) null);
            List<String> l = new ArrayList<>();
            if (noms.invoke(null, nom) instanceof List<?> x) for (Object o : x) l.add(String.valueOf(o));
            Collections.shuffle(l, ALEA);
            for (int i = 0; i < Math.min(12, l.size()); i++) {        // trop grand pour la place : le suivant
                if ((boolean) conteneur.invoke(null, niveau, p, face, l.get(i), presence, evenement, (Predicate<AABB>) null)) return true;
            }
        } catch (ReflectiveOperationException | RuntimeException e) {
            HeralizEvenements.LOG.warn("[cargo] conteneur {} impossible : {}", nom, e.toString());
        }
        return false;
    }

    // ------------------------------------------------------------------ une fois par seconde
    /** Camp d'un joueur : son clan, sinon lui-même. */
    private static UUID camp(ServerPlayer p) {
        UUID c = Outils.clanDe(p.getUUID());
        return c == null ? p.getUUID() : c;
    }

    void seconde(MinecraftServer server, long now) {
        aBord.clear();
        List<ServerPlayer> proches = null;
        for (ServerPlayer p : niveau.players()) {
            if (Math.abs(p.getX() - ancre.x()) > 110 || Math.abs(p.getZ() - ancre.z()) > 110) continue;
            if (proches == null) proches = new ArrayList<>();
            proches.add(p);
            if (!p.isSpectator() && !p.isCreative() && p.isAlive() && ancre.aBord(p.getX(), p.getY(), p.getZ())) {
                aBord.add(p);
                participants.add(p.getUUID());
            }
        }
        for (Etat e : caisses) if (e.posee && !e.ouverte) tenir(e, now);
        if (proches == null) return;
        int depart = (int) Math.max(0, (trajet.depart() - now) / 20);
        for (ServerPlayer p : proches) {
            UUID mien = camp(p);
            List<CargoMod.Caisses.Caisse> t = new ArrayList<>(caisses.size());
            for (Etat e : caisses) {
                if (!e.posee) continue;
                t.add(new CargoMod.Caisses.Caisse(e.c.nom(), (float) e.centre.x, (float) e.centre.y, (float) e.centre.z, (int) Math.ceil(Math.max(0, e.c.secondes() - e.tenu)), e.c.secondes(),
                        e.ouverte ? CargoMod.Caisses.OUVERTE : e.etat, "", mien.equals(e.camp)));
            }
            CargoMod.CANAL.send(PacketDistributor.PLAYER.with(() -> p), new CargoMod.Caisses(depart, t.toArray(new CargoMod.Caisses.Caisse[0])));
        }
    }

    private void tenir(Etat e, long now) {
        UUID seul = null;
        boolean conteste = false;
        ServerPlayer premier = null;
        double r2 = e.c.rayon() * e.c.rayon();
        for (ServerPlayer p : aBord) {
            double dy = p.getY() - e.pos.getY();
            if (dy < -1.6 || dy > 2.6 || p.distanceToSqr(e.centre.x, p.getY(), e.centre.z) > r2 || ATerre.aTerre(p)) continue;
            UUID c = camp(p);
            if (seul == null) {
                seul = c;
                premier = p;
            } else if (!seul.equals(c)) {
                conteste = true;
                break;
            }
        }
        if (conteste) {
            e.etat = CargoMod.Caisses.CONTESTEE;
            e.seul = 0;
            return;
        }
        if (seul == null) {
            e.etat = CargoMod.Caisses.FERMEE;
            e.camp = null;
            if (++e.seul > r.graceS && e.tenu > 0) e.tenu = Math.max(0, e.tenu - r.recul);
            return;
        }
        if (gardes != null && (e.camp == null || !e.camp.equals(seul))) gardes.alerter(premier, ancre, r);
        e.seul = 0;
        e.camp = seul;
        e.etat = CargoMod.Caisses.TENUE;
        e.tenu++;
        e.tenues.merge(seul, 1, Integer::sum);
        e.temoins.put(seul, premier.getUUID());
        if (e.tenu < e.c.secondes()) return;
        e.ouverte = true;
        e.reserve = r.reserveAuCamp ? now + RESERVE : now;
        niveau.playSound(null, e.centre.x, e.centre.y, e.centre.z, CargoMod.SERRURE.get(), SoundSource.BLOCKS, 1.4f, 1f);
        MutableComponent nom = nom(e);
        for (ServerPlayer p : aBord) {
            boolean lui = seul.equals(camp(p));
            Notifs.envoyer(p, Outils.t("heraliz_evenements.cargo.caisse.ouverte", "%s : déverrouillée", nom),
                    lui ? Outils.t("heraliz_evenements.cargo.caisse.a_toi", "À toi pendant 1 min, puis ouverte à tous") : Outils.t("heraliz_evenements.cargo.caisse.a_tous", "Ouverte à tous dans 1 min"),
                    lui ? Notifs.OK : Notifs.ALERTE, 7);
        }
        Outils.journal(e.evenement + " : caisse " + e.c.nom() + " ouverte, tenue par " + e.tenues);
        partager(e);
    }

    private static MutableComponent nom(Etat e) {
        return Outils.t("heraliz_evenements.cargo.lieu." + e.c.nom(), e.c.nom());
    }

    /** Points de la caisse, partagés entre les clans selon leurs secondes de tenue. */
    private void partager(Etat e) {
        if (!points || e.c.points().isEmpty() || !EtatApi.recompenser(e.evenement + "/tenue")) return;
        int total = e.tenues.values().stream().mapToInt(Integer::intValue).sum();
        for (Map.Entry<UUID, Integer> t : e.tenues.entrySet()) {
            ServerPlayer p = niveau.getServer().getPlayerList().getPlayer(e.temoins.get(t.getKey()));
            double part = (double) t.getValue() / Math.max(1, total);
            if (p == null || part < .05) continue;
            double pts = Outils.pointsSaison(p, e.c.points(), part);
            Outils.journal(e.evenement + " : " + Math.round(part * 100) + " % de tenue pour le camp de " + p.getGameProfile().getName() + ", " + pts + " point(s) de saison");
            if (pts > 0) Notifs.envoyer(p, Outils.t("heraliz_evenements.cargo.points", "+%s points de saison", String.format(java.util.Locale.ROOT, "%.0f", Math.max(1, pts))), nom(e), Notifs.OR);
            else if (Outils.raisonSansPoints(p) != 0) p.sendSystemMessage(Outils.sansPoints(p));
        }
    }

    // ------------------------------------------------------------------ coffres
    @Nullable
    private Etat de(String ev) {
        for (Etat e : caisses) if (e.evenement.equals(ev)) return e;
        return null;
    }

    @Nullable
    public Component refusOuverture(ServerPlayer p, String ev) {
        Etat e = de(ev);
        if (e == null) return null;
        long now = niveau.getGameTime();
        if (!e.ouverte) {
            int reste = (int) Math.ceil(e.c.secondes() - e.tenu);
            return e.etat == CargoMod.Caisses.CONTESTEE ? Outils.t("heraliz_evenements.cargo.caisse.contestee", "Caisse contestée · un autre camp est là")
                    : Outils.t("heraliz_evenements.cargo.caisse.verrouillee", "Caisse verrouillée · reste à côté %s", Outils.duree(reste * 20L));
        }
        if (now < e.reserve && !camp(p).equals(e.camp)) {
            return Outils.t("heraliz_evenements.cargo.caisse.reservee", "Réservée à ceux qui l'ont tenue · %s", Outils.duree(e.reserve - now));
        }
        return null;
    }

    public void coffreOuvert(ServerPlayer p, String ev) {
        Etat e = de(ev);
        if (e == null || e.fouillee) return;
        e.fouillee = true;
        Outils.journal(ev + " : " + e.c.nom() + " fouillee par " + p.getGameProfile().getName());
    }

    // ------------------------------------------------------------------ fin
    void fermer(MinecraftServer server, boolean normale) {
        if (gardes != null) {
            if (normale && points && !gardes.tues.isEmpty() && EtatApi.recompenser(id + "/gardes")) gardesTues(server);
            Outils.journal(id + " : gardes tues " + gardes.tues.values().stream().mapToInt(Integer::intValue).sum() + " sur " + gardes.total());
            gardes.retirer();
            gardes = null;
        }
        for (Etat e : caisses) EtatApi.fermer(e.evenement);
        CargoMod.CANAL.send(PacketDistributor.ALL.noArg(), new CargoMod.Caisses(0, new CargoMod.Caisses.Caisse[0]));
        Outils.journal(id + " : " + participants.size() + " joueur(s) monte(s) a bord, " + caisses.stream().filter(e -> e.ouverte).count() + " caisse(s) ouverte(s) sur " + caisses.size());
    }

    private void gardesTues(MinecraftServer server) {
        Map<UUID, Integer> parCamp = new HashMap<>();
        Map<UUID, ServerPlayer> temoin = new HashMap<>();
        for (Map.Entry<UUID, Integer> t : gardes.tues.entrySet()) {
            ServerPlayer p = server.getPlayerList().getPlayer(t.getKey());
            UUID clan = Outils.clanDe(t.getKey());
            if (clan == null) continue;
            parCamp.merge(clan, t.getValue(), Integer::sum);
            if (p != null) temoin.put(clan, p);
        }
        for (Map.Entry<UUID, Integer> t : parCamp.entrySet()) {
            ServerPlayer p = temoin.get(t.getKey());
            if (p == null) continue;
            int n = Math.min(r.pointsGardesMax, t.getValue());
            double pts = Outils.pointsSaison(p, "cargo_garde", n);
            Outils.journal(id + " : " + n + " garde(s) pour le clan de " + p.getGameProfile().getName() + ", " + pts + " point(s) de saison");
        }
    }

    String resume() {
        StringBuilder b = new StringBuilder();
        for (Etat e : caisses) {
            b.append(b.length() > 0 ? ", " : "").append(e.c.nom()).append(" ").append(!e.posee ? "absente" : e.ouverte ? "ouverte" : Math.round(e.tenu) + "/" + e.c.secondes() + " s");
        }
        return aBord.size() + " joueur(s) à bord, " + (gardes == null ? 0 : gardes.vivants()) + " garde(s) debout ; " + b;
    }
}
