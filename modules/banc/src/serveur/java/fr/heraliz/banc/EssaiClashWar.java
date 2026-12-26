package fr.heraliz.banc;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import com.google.gson.reflect.TypeToken;
import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.entity.ShootResult;
import fr.heralisz.clans.api.ClansApi;
import fr.heralisz.clans.model.Banniere;
import fr.heralisz.clans.saison.SaisonApi;
import fr.heralisz.clans.server.ClanService;
import fr.heralisz.clans.server.Economie;
import fr.heraliz.clashwar.moteur.api.Arenes;
import fr.heraliz.clashwar.moteur.api.Coffre;
import fr.heraliz.clashwar.moteur.api.Equipe;
import fr.heraliz.clashwar.moteur.api.Instance;
import fr.heraliz.clashwar.moteur.api.MatchApi;
import fr.heraliz.clashwar.moteur.api.Partie;
import fr.heraliz.clashwar.moteur.api.Pose;
import fr.heraliz.clashwar.moteur.arenes.ArenesService;
import fr.heraliz.clashwar.moteur.arenes.Structure;
import fr.heraliz.clashwar.moteur.kits.ChoixService;
import fr.heraliz.clashwar.tournoi.CwConfig;
import fr.heraliz.clashwar.tournoi.Tournoi;
import fr.heraliz.clashwar.tournoi.Tournois;
import fr.heraliz.noyau.api.ATerre;
import fr.heraliz.noyau.api.CombatTag;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.registries.ForgeRegistries;
import top.theillusivec4.curios.api.CuriosApi;

import javax.annotation.Nullable;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;
import java.util.function.BooleanSupplier;

/**
 * Un vrai tournoi ClashWar joué par des bots, de l'inscription au retour (24/12, demande du propriétaire : « vérifier si Clash War fonctionne bien »).
 * {@code /bots tournoi jouer <format> [clans] [joueur]} : les bots sont de vrais joueurs pour le serveur, immobiles, et le metteur en scène fait ce que
 * feraient les joueurs : clans, inscriptions, choix de classe, coups, tirs TaCZ, déconnexions, commandes. {@code joueur} : le premier joueur du premier
 * clan est ce vrai joueur (il voit les écrans). Rien n'est changé dans le ClashWar : tout passe par les mêmes portes que les paquets et les commandes.
 * <p>Cas joués : refus à l'inscription (sans clan, membre sur la carte), inscrit qui part ou se déconnecte, retiré au départ (en combat, parti sur la carte), entrée refusée à terre, salle,
 * dépôt de l'inventaire, sol des arènes après la pose, classes limitées, barrière de départ, coéquipier intouchable, balles arrêtées par les murs, objets
 * qu'on ne peut pas jeter, déconnexion et retour en plein match, équipe incomplète, zone de mort subite, égalité, départ volontaire et forfait, spectateur,
 * podium, primes, points de saison, clés, retour au même endroit avec exactement le même inventaire.
 * <p>{@code /bots tournoi panne <format>} : mène tout le monde en plein combat, garde les inventaires d'avant dans un fichier et attend l'arrêt brutal ;
 * {@code /bots tournoi reprise} après le redémarrage : chacun revient et doit retrouver exactement ce qu'il avait.
 * <p>Journal : « [tournoi] RÉUSSI : … », « [tournoi] RATÉ : … », et à la fin « [tournoi] BILAN … » (lus par outils/jeu_essai.py).
 */
public final class EssaiClashWar {
    private EssaiClashWar() {
    }

    private static final Gson GSON = new Gson();
    private static final RandomSource R = RandomSource.create(24);
    private static final ResourceLocation SPAWN = new ResourceLocation("heralisz", "spawn");

    private record Etape(String nom, int ticks, BooleanSupplier quand, Runnable faire) {
    }

    /** Un clan du tournoi ; le plus petit rang gagne toujours. */
    private static final class Camp4 {
        final int rang;
        final List<UUID> joueurs = new ArrayList<>();
        UUID clan;
        long banque;
        long points;

        Camp4(int rang) {
            this.rang = rang;
        }
    }

    private static final ArrayDeque<Etape> SUITE = new ArrayDeque<>();
    private static int attente, reussis, rates, taille, nbClans;
    private static boolean actif, panne;
    private static String format = "";
    private static MinecraftServer srv;
    @Nullable
    private static UUID vraiJoueur;
    private static final List<Camp4> CAMPS = new ArrayList<>();
    private static UUID combat, aTerre, sansClan, curieux;
    private static final Map<UUID, Map<String, String>> AVANT = new HashMap<>();
    private static final Set<UUID> PARTIS = new HashSet<>();
    private static final Map<String, Arbitre> ARBITRES = new HashMap<>();
    private static final Set<String> VUES = new HashSet<>();

    static boolean actif() {
        return actif;
    }

    // ------------------------------------------------------------------ journal
    private static void verif(String quoi, boolean ok, String detail) {
        if (ok) reussis++;
        else rates++;
        String l = "[tournoi] " + (ok ? "RÉUSSI" : "RATÉ") + " : " + quoi + (detail.isEmpty() ? "" : " (" + detail + ")");
        if (ok) HeralizBanc.LOG.info(l);
        else HeralizBanc.LOG.warn(l);
    }

    private static void note(String t) {
        HeralizBanc.LOG.info("[tournoi] {}", t);
    }

    private static void puis(String nom, int secondes, BooleanSupplier quand, Runnable faire) {
        SUITE.add(new Etape(nom, secondes * 20, quand, faire));
    }

    private static void attendre(int ticks) {
        int[] n = {ticks};
        SUITE.add(new Etape("attente", ticks + 200, () -> --n[0] <= 0, () -> {
        }));
    }

    // ------------------------------------------------------------------ entrées
    /** {@code /bots tournoi jouer <format> [clans] [joueur]} ; faux si un essai tourne déjà ou si le format est inconnu. */
    static boolean lancer(MinecraftServer s, String fmt, int clans, @Nullable String joueur, boolean avecPanne) {
        if (actif || !fmt.matches("[1-4]v[1-4]") || fmt.charAt(0) != fmt.charAt(2)) return false;
        zero(s, fmt);
        panne = avecPanne;
        nbClans = avecPanne ? 2 : Mth.clamp(clans, 2, 8);
        ServerPlayer vrai = joueur == null ? null : s.getPlayerList().getPlayerByName(joueur);
        vraiJoueur = vrai == null ? null : vrai.getUUID();
        note("DÉBUT : " + fmt + ", " + nbClans + " clans" + (vrai == null ? "" : ", avec le vrai joueur " + joueur) + (panne ? ", jusqu'à la panne" : ""));
        note("camp : " + Camp.preparer(s));
        int bots = nbClans * taille - (vrai == null ? 0 : 1) + (panne ? 0 : 4);
        List<Pilote> l = Bots.figurants(s, bots, false);
        if (l.size() < bots) {
            verif("bots créés", false, l.size() + " sur " + bots);
            fin();
            return true;
        }
        int k = 0;
        for (int i = 0; i < nbClans; i++) {
            Camp4 c = new Camp4(i);
            CAMPS.add(c);
            for (int j = 0; j < taille; j++) c.joueurs.add(i == 0 && j == 0 && vrai != null ? vraiJoueur : l.get(k++).id);
        }
        if (!panne) {
            combat = l.get(k++).id;
            aTerre = l.get(k++).id;
            sansClan = l.get(k++).id;
            curieux = l.get(k).id;
        }
        ecrireScene();
        return true;
    }

    /** {@code /bots tournoi reprise} : après l'arrêt brutal. */
    static boolean reprendre(MinecraftServer s) {
        if (actif) return false;
        Map<String, Map<String, String>> gardes;
        Path f = fichier(s);
        try {
            gardes = GSON.fromJson(Files.readString(f, StandardCharsets.UTF_8), new TypeToken<Map<String, Map<String, String>>>() {
            }.getType());
        } catch (Exception ex) {
            HeralizBanc.LOG.warn("[tournoi] RATÉ : {} illisible ({})", f, ex.toString());
            return false;
        }
        zero(s, "1v1");
        note("REPRISE après la panne : " + gardes.size() + " joueurs");
        note("camp : " + Camp.preparer(s));
        verif("plus aucun tournoi en cours après la panne", !Tournois.enCours(), "");
        Bots.figurants(s, gardes.size(), true);
        for (Map.Entry<String, Map<String, String>> e : gardes.entrySet()) AVANT.put(UUID.fromString(e.getKey()), e.getValue());
        puis("retour des bots après la panne", 60, () -> prets(AVANT.keySet()), () -> {
        });
        attendre(120);
        puis("contrôle après la panne", 5, () -> true, () -> {
            for (UUID u : AVANT.keySet()) comparer(u, "après la panne");
            fin();
        });
        actif = true;
        return true;
    }

    private static void zero(MinecraftServer s, String fmt) {
        srv = s;
        format = fmt;
        taille = fmt.charAt(0) - '0';
        reussis = rates = attente = 0;
        SUITE.clear();
        CAMPS.clear();
        AVANT.clear();
        PARTIS.clear();
        ARBITRES.clear();
        VUES.clear();
        RETOURS.clear();
        PLUS_TARD.clear();
        combat = aTerre = sansClan = curieux = null;
    }

    private static void fin() {
        note("BILAN " + format + " : " + reussis + " réussis, " + rates + " ratés");
        actif = false;
        SUITE.clear();
        ARBITRES.clear();
    }

    /** Fin du serveur ou {@code /bots retirer}. */
    static void oublier() {
        actif = false;
        SUITE.clear();
        ARBITRES.clear();
    }

    static void tick() {
        if (!actif) return;
        try {
            surveiller();
            Etape e = SUITE.peek();
            if (e == null) return;
            if (e.quand.getAsBoolean()) {
                SUITE.poll();
                attente = 0;
                e.faire.run();
            } else if (++attente > e.ticks) {
                verif("délai : " + e.nom, false, "rien au bout de " + e.ticks / 20 + " s ; état du tournoi " + etat());
                Tournoi t = Tournois.courant();
                if (t != null && t.actif()) srv.getCommands().performPrefixedCommand(srv.createCommandSourceStack(), "clashwar annuler");
                fin();
            }
        } catch (RuntimeException ex) {
            HeralizBanc.LOG.error("[tournoi] RATÉ : erreur du metteur en scène", ex);
            rates++;
            fin();
        }
    }

    // ------------------------------------------------------------------ scène
    private static void ecrireScene() {
        actif = true;
        List<UUID> tous = new ArrayList<>();
        for (Camp4 c : CAMPS) tous.addAll(c.joueurs);
        for (UUID u : new UUID[]{combat, aTerre, sansClan, curieux}) if (u != null) tous.add(u);

        puis("bots prêts", 60, () -> prets(tous), () -> {
            for (UUID u : tous) auSpawn(u);
        });
        attendre(60);
        puis("clans fondés", 5, () -> true, () -> {
            for (Camp4 c : CAMPS) c.clan = fonder(c.joueurs, "CW" + (char) ('A' + c.rang));
            if (combat != null) {
                fonder(List.of(combat), "CWY");
                fonder(List.of(aTerre), "CWZ");
            }
        });
        // fonder un clan lance le tutoriel des bases du chef : il le quitte, comme un joueur pressé
        attendre(140);
        puis("tutoriel des bases quitté", 5, () -> true, () -> {
            for (Camp4 c : CAMPS) commande(null, "tuto finir " + j(c.joueurs.get(0)).getGameProfile().getName());
            if (combat != null) {
                commande(null, "tuto finir " + j(combat).getGameProfile().getName());
                commande(null, "tuto finir " + j(aTerre).getGameProfile().getName());
            }
        });
        attendre(100);
        if (!panne) {
            puis("à terre", 5, () -> true, () -> {
                ServerLevel l = srv.overworld();
                BlockPos s = l.getHeightmapPos(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, l.getSharedSpawnPos());
                for (UUID u : new UUID[]{combat, aTerre}) j(u).teleportTo(l, s.getX() + 0.5, s.getY() + 0.1, s.getZ() + 0.5, 0, 0);
            });
            attendre(40);
            puis("à terre (2)", 5, () -> true, () -> frapper(j(combat), j(aTerre), 1000));
            attendre(10);
            puis("à terre (3)", 5, () -> true, () -> {
                ServerPlayer p = j(aTerre);
                verif("refus : un joueur à terre ne peut pas entrer", ATerre.aTerre(p) && Coffre.refus(p) == Coffre.Refus.A_TERRE,
                        "à terre " + ATerre.aTerre(p) + ", refus " + Coffre.refus(p) + ", vie " + p.getHealth());
                verif("refus : un joueur en combat ne peut pas entrer", Coffre.refus(j(combat)) == Coffre.Refus.COMBAT, String.valueOf(Coffre.refus(j(combat))));
                ATerre.relever(p);
                CombatTag.effacer(p.getUUID());
                CombatTag.effacer(combat);
            });
            attendre(20);
        }
        puis("inventaires d'essai", 5, () -> true, () -> {
            for (UUID u : tous) {
                auSpawn(u);
                equiper(j(u));
            }
        });
        attendre(40);
        puis("saison d'essai", 5, () -> true, EssaiClashWar::saison);
        attendre(20);
        puis("ouverture", 5, () -> true, () -> {
            for (UUID u : tous) AVANT.put(u, empreinte(j(u)));
            for (Camp4 c : CAMPS) {
                c.banque = ClansApi.soldeBanque(c.clan);
                c.points = SaisonApi.points(c.clan);
            }
            commande(null, "clashwar lancer " + format + " 10");
            verif("inscriptions ouvertes par un admin", "INSCRIPTION".equals(etat()), etat());
        });
        if (!panne) refus();
        for (Camp4 c : CAMPS) {
            puis("inscription", 5, () -> true, () -> {
                Tournois.inscrire(j(c.joueurs.get(0)), List.of(partants(c)));
                verif("clan " + nom(c) + " inscrit", inscrit(c.clan), partants(c).size() + " joueur(s) sur " + taille);
            });
            attendre(8);
        }
        puis("premières arènes posées", 5, () -> true, () -> {
        });
        if (!panne) {
            puis("inscrits retirés au départ", 5, () -> true, () -> {
                Tournois.inscrire(j(combat), List.of(List.of(combat)));
                Tournois.inscrire(j(aTerre), List.of(List.of(aTerre)));
                verif("deux équipes de plus inscrites", (int) appeler(Tournois.courant(), "equipesInscrites") == nbClans + 2, "");
            });
            attendre(20);
        }
        if (vraiJoueur != null) {
            puis("écran d'inscription du vrai joueur", 5, () -> true, () -> commande(j(vraiJoueur), "clashwar"));
            attendre(130);
        }
        puis("départ", 5, () -> true, () -> {
            if (combat != null) {
                CombatTag.marquer(j(combat));
                ServerLevel l = srv.overworld();
                j(aTerre).teleportTo(l, 0.5, l.getMaxBuildHeight() - 40, 0.5, 0, 0);
            }
            commande(null, "clashwar cloturer");
        });
        attendre(4);
        puis("retour de celui qui est parti", 5, () -> true, () -> {
            if (aTerre != null) auSpawn(aTerre);
        });
        puis("salle d'attente", 90, () -> "PAUSE".equals(etat()), () -> {
        });
        attendre(60);   // les arrivées en salle attendent que la place soit chargée
        puis("tous en salle", 5, () -> true, EssaiClashWar::enSalle);
        if (panne) {
            puis("plein combat", 120, () -> ARBITRES.values().stream().anyMatch(a -> a.phase == Partie.Phase.COMBAT && a.ticks > 60), () -> {
                try {
                    Map<String, Map<String, String>> m = new TreeMap<>();
                    AVANT.forEach((u, e) -> {
                        if (!u.equals(vraiJoueur)) m.put(u.toString(), e);
                    });
                    Path f = fichier(srv);
                    Files.createDirectories(f.getParent());
                    Files.writeString(f, GSON.toJson(m), StandardCharsets.UTF_8);
                    note("EN PLEIN COMBAT, prêt pour la panne");
                } catch (Exception ex) {
                    verif("inventaires gardés avant la panne", false, ex.toString());
                }
            });
            puis("panne", 900, () -> false, () -> {
            });
            return;
        }
        puis("spectateur", 60, () -> "TOUR".equals(etat()) && matchEnJeu(), () -> commande(j(curieux), "clashwar regarder"));
        attendre(80);
        puis("spectateur en place", 10, () -> true, () -> {
            ServerPlayer p = j(curieux);
            Partie m = MatchApi.partieDe(p);
            verif("un joueur pas inscrit regarde le match", m != null && m.id().contains("-t") && p.isSpectator() && p.getInventory().isEmpty(),
                    (m == null ? "aucune partie" : m.id()) + ", " + p.gameMode.getGameModeForPlayer());
        });
        puis("dernier tour", 400, () -> "PAUSE".equals(etat()) && dernierTour(), () -> {
            // troisième place : une équipe s'en va avant de jouer, l'autre gagne par forfait
            Camp4 c = troisiemeQuiPart();
            if (c == null) return;
            for (UUID u : c.joueurs) {
                if (j(u) == null || !Tournois.courant().participant(u)) continue;
                commande(j(u), "clashwar quitter");
                PARTIS.add(u);
            }
            note("le clan " + nom(c) + " quitte le tournoi avant le match pour la 3e place");
        });
        puis("cérémonie", 600, () -> "FIN".equals(etat()), EssaiClashWar::podium);
        puis("fin du tournoi", 60, () -> "TERMINE".equals(etat()), () -> {
        });
        attendre(200);
        puis("retour de tout le monde", 5, () -> true, () -> {
            for (UUID u : tous) comparer(u, "après le tournoi");
            verif("plus aucune partie ouverte", MatchApi.parties().isEmpty(), MatchApi.parties().toString());
            verif("arènes rendues", Arenes.instances().stream().allMatch(Instance::libre), "");
            for (Instance i : Arenes.instances()) pose(i, "après le tournoi");
            primes();
            fin();
        });
    }

    /** Refus normaux : chacun est tenté, et rien ne doit être inscrit. */
    private static void refus() {
        Camp4 c = CAMPS.get(0);
        UUID chef = c.joueurs.get(0), dernier = c.joueurs.get(c.joueurs.size() - 1);
        puis("sans clan", 5, () -> true, () -> {
            Tournois.inscrire(j(sansClan), List.of(List.of(sansClan)));
            verif("refus : joueur sans clan", inscrits() == 0, inscrits() + " inscription(s)");
        });
        puis("membre sur la carte", 5, () -> true, () -> {
            ServerPlayer p = j(dernier);
            ServerLevel l = srv.overworld();
            p.teleportTo(l, 0.5, l.getMaxBuildHeight() - 40, 0.5, 0, 0);
        });
        attendre(6);
        puis("membre sur la carte (2)", 5, () -> true, () -> {
            Tournois.inscrire(j(chef), List.of(List.copyOf(c.joueurs)));
            verif("refus : un membre est sur la carte", inscrits() == 0, j(dernier).level().dimension().location().toString());
            auSpawn(dernier);
        });
        attendre(10);
        puis("équipe trop grande", 5, () -> true, () -> {
            List<UUID> trop = new ArrayList<>(c.joueurs);
            trop.add(sansClan);
            Tournois.inscrire(j(chef), List.of(trop));
            verif("refus : équipe trop grande ou joueur d'ailleurs", inscrits() == 0, "");
        });
        attendre(10);
        puis("inscrit qui part", 5, () -> true, () -> {
            Tournois.inscrire(j(chef), List.of(List.copyOf(c.joueurs)));
            verif("clan inscrit au spawn", inscrits() == 1, "");
            ServerLevel l = srv.overworld();
            j(dernier).teleportTo(l, 0.5, l.getMaxBuildHeight() - 40, 0.5, 0, 0);
        });
        attendre(45);
        puis("inscrit parti", 5, () -> true, () -> {
            verif("un inscrit quitte le spawn : son équipe est retirée", inscrits() == 0, "");
            auSpawn(dernier);
        });
        Camp4 d = CAMPS.get(1);
        UUID bot = d.joueurs.get(d.joueurs.size() - 1);
        attendre(10);
        puis("inscrit qui se déconnecte", 5, () -> true, () -> {
            Tournois.inscrire(j(d.joueurs.get(0)), List.of(List.copyOf(d.joueurs)));
            verif("second clan inscrit", inscrits() == 1, "");
        });
        attendre(6);
        puis("inscrit déconnecté", 5, () -> true, () -> {
            Bots.partir(bot);
            verif("un inscrit se déconnecte : son équipe est retirée tout de suite", inscrits() == 0, "");
        });
        attendre(20);
        puis("inscrit qui revient", 5, () -> true, () -> Bots.revenir(srv, bot));
        puis("inscrit revenu", 20, () -> prets(List.of(bot)), () -> auSpawn(bot));
        attendre(20);
    }

    /**
     * Points de saison : une saison ouverte, et les clans d'essai comptés comme ayant leur cœur dans leur base (une vraie base par clan n'apporterait rien ici).
     * Seulement dans la mémoire de ce serveur d'essai.
     */
    private static void saison() {
        if (!SaisonApi.active()) {
            commande(null, "saison reset");
            commande(null, "saison reset confirmer");
        }
        try {
            Class<?> ponts = Class.forName("fr.heralisz.clans.saison.Ponts");
            Field f = ponts.getDeclaredField("coeur"), c = ponts.getDeclaredField("coeurCherche");
            f.setAccessible(true);
            c.setAccessible(true);
            f.set(null, EssaiClashWar.class.getMethod("coeurEssai", UUID.class));
            c.set(null, true);
        } catch (ReflectiveOperationException ex) {
            note("cœurs d'essai impossibles : " + ex);
        }
        note("saison en cours : " + SaisonApi.active());
    }

    /** Lu à la place du cœur des bases pendant l'essai ({@link #saison}). */
    public static boolean coeurEssai(UUID clan) {
        return campDe(clan) != null;
    }

    private static void enSalle() {
        Object salle = champ(Tournois.courant(), "salle");
        int n = 0, attendus = 0;
        StringBuilder faux = new StringBuilder();
        for (Camp4 c : CAMPS) {
            for (UUID u : partants(c)) {
                attendus++;
                ServerPlayer p = j(u);
                boolean ok = MatchApi.partieDe(p) == salle && p.getInventory().isEmpty() && p.gameMode.getGameModeForPlayer() == GameType.ADVENTURE
                        && Coffre.aUnDepot(u) && "heraliz_clashwar".equals(p.level().dimension().location().getNamespace());
                if (ok) n++;
                else faux.append(' ').append(p.getGameProfile().getName()).append(" : ").append(p.level().dimension().location()).append(", ")
                        .append(p.gameMode.getGameModeForPlayer()).append(", dépôt ").append(Coffre.aUnDepot(u)).append(';');
            }
        }
        verif("tous en salle, inventaire déposé, mode aventure", n == attendus, n + " sur " + attendus + faux);
        if (combat != null) {
            verif("refus : inscrit en combat au départ", MatchApi.partieDe(j(combat)) == null && !Coffre.aUnDepot(combat), "");
            verif("refus : inscrit parti sur la carte au moment du départ", MatchApi.partieDe(j(aTerre)) == null && !Coffre.aUnDepot(aTerre), "");
        }
        verif("tableau tiré avec les bonnes équipes", Tournois.courant().tableau().equipes().size() == nbClans, "");
        for (Instance i : Arenes.instances()) if (i.prete()) pose(i, "à la pose");
    }

    /** Blocs du monde comparés à la carte : trous du sol, sable tombé, meuble absent. */
    private static void pose(Instance i, String quand) {
        if (!VUES.add(i.id() + quand)) return;
        Structure st = ArenesService.structure(srv, i.carte().id());
        if (st == null) {
            verif("arène " + i.id() + " lisible", false, "");
            return;
        }
        int vides = 0, autres = 0;
        StringBuilder ex = new StringBuilder();
        Set<Long> pleines = new HashSet<>(), colonnes = new HashSet<>();
        for (Structure.Bloc b : st.blocs) {
            BlockPos p = i.origine().offset(b.x(), b.y(), b.z());
            BlockState vu = i.niveau().getBlockState(p);
            boolean dedans = b.x() >= 0 && b.z() >= 0 && b.x() < i.carte().taille().getX() && b.z() < i.carte().taille().getZ();
            long col = BlockPos.asLong(b.x(), 0, b.z());
            if (dedans) colonnes.add(col);
            if (dedans && b.y() <= 5 && !vu.getCollisionShape(i.niveau(), p).isEmpty()) pleines.add(col);
            // l'herbe sous un mur devient de la terre toute seule (Minecraft) : rien à redire
            if (vu.getBlock() == b.etat().getBlock() || b.etat().is(Blocks.GRASS_BLOCK) && vu.is(Blocks.DIRT)) continue;
            if (vu.isAir()) vides++;
            else autres++;
            if (ex.length() < 300) ex.append(' ').append(b.x()).append(',').append(b.y()).append(',').append(b.z()).append(' ')
                    .append(ForgeRegistries.BLOCKS.getKey(b.etat().getBlock())).append(" -> ").append(ForgeRegistries.BLOCKS.getKey(vu.getBlock())).append(';');
        }
        int surface = i.carte().taille().getX() * i.carte().taille().getZ();
        verif("arène " + i.id() + " complète " + quand, vides == 0 && autres == 0,
                st.blocs.size() + " blocs, " + vides + " manquants, " + autres + " différents" + ex);
        verif("sol de " + i.id() + " sans trou " + quand, pleines.size() == surface, pleines.size() + " colonnes pleines sur " + surface);
    }

    // ------------------------------------------------------------------ matchs
    private static void surveiller() {
        for (Partie p : List.copyOf(MatchApi.parties())) {
            if (!p.id().matches("clashwar-\\d+-t\\d+-m\\d+")) continue;
            Arbitre a = ARBITRES.computeIfAbsent(p.id(), k -> new Arbitre(p));
            a.tick();
        }
    }

    /** Joue un match : ce que feraient les joueurs des deux équipes, phase par phase. */
    private static final class Arbitre {
        final Partie partie;
        final int tour, index;
        Partie.Phase phase;
        int ticks, manche;
        boolean finale;
        @Nullable
        UUID deconnecte;
        float vie;
        Vec3 depart;
        // essai des balles
        Vec3[] derriere, clair;
        BlockPos vitre;
        int balles;
        boolean touche, balisticFini;

        Arbitre(Partie p) {
            partie = p;
            String[] m = p.id().split("-[tm]");
            tour = Integer.parseInt(m[1]);
            index = Integer.parseInt(m[2]);
        }

        Equipe gagnants() {
            Equipe a = partie.equipes().get(0), b = partie.equipes().get(1);
            return rang(a) < rang(b) ? a : b;
        }

        Equipe perdants() {
            Equipe a = partie.equipes().get(0), b = partie.equipes().get(1);
            return rang(a) < rang(b) ? b : a;
        }

        void tick() {
            if (partie.phase() != phase) {
                if (phase == Partie.Phase.PROLONGATION && finale) finZone();
                if (partie.phase() == Partie.Phase.CHOIX) manche++;
                phase = partie.phase();
                ticks = 0;
                finale = dernierTour() && index == 0;
                if (phase == Partie.Phase.FIN) {
                    Equipe g = partie.gagnante();
                    verif(partie.id() + " fini", g == gagnants(), partie.equipes().get(0).score() + " à " + partie.equipes().get(1).score() + " en " + manche + " manches");
                    List<ItemEntity> sol = partie.instance().niveau().getEntitiesOfClass(ItemEntity.class, partie.instance().bornes().inflate(8));
                    verif(partie.id() + " : aucun objet au sol", sol.isEmpty(), sol.size() + " objet(s)");
                }
            }
            ticks++;
            if (partie.instance() == null) return;
            switch (phase) {
                case CHOIX -> choix();
                case PREPARATION -> preparation();
                case COMBAT -> combat();
                case PROLONGATION -> prolongation();
                default -> {
                }
            }
        }

        private void choix() {
            // le vrai joueur choisit en dernier : son écran reste ouvert le temps d'une photo
            if (ticks == 90 && vraiJoueur != null && partie.contient(vraiJoueur)) ChoixService.choisir(j(vraiJoueur), "clashwar_assaut");
            if (ticks != 10 && ticks != 20) return;
            String[] kits = {"clashwar_sniper", "clashwar_sniper", "clashwar_pompe", "clashwar_assaut"};
            for (Equipe e : partie.equipes()) {
                int k = 0;
                for (UUID u : List.copyOf(e.vivants())) {
                    // le tireur de l'essai des balles prend un fusil d'assaut
                    boolean tireur = e == gagnants() && k == 0;
                    String kit = tireur ? "clashwar_assaut" : kits[Math.min(k, kits.length - 1)];
                    if (u.equals(vraiJoueur)) {
                        k++;
                        continue;
                    }
                    if (ticks == 10) ChoixService.choisir(j(u), kit);
                    else if (ChoixService.choixDe(u) == null) ChoixService.choisir(j(u), "clashwar_smg");
                    k++;
                }
            }
        }

        private void preparation() {
            if (ticks == 5) {
                for (Equipe e : partie.equipes()) {
                    int snipers = 0, sansKit = 0, dehors = 0;
                    for (UUID u : e.vivants()) {
                        ServerPlayer p = j(u);
                        if (p.getInventory().isEmpty()) sansKit++;
                        for (ItemStack st : p.getInventory().items) if (st.hasTag() && st.getTag().getString("GunId").equals(arme("clashwar_sniper"))) snipers++;
                        if (!derriereBarriere(p)) dehors++;
                    }
                    if (manche == 1) verif(partie.id() + " : classes de " + e.nom(), sansKit == 0 && snipers <= 1, sansKit + " sans arme, " + snipers + " sniper(s)");
                    if (manche == 1) verif(partie.id() + " : " + e.nom() + " derrière sa barrière", dehors == 0, "");
                }
                ServerPlayer p = j(premier(gagnants()));
                depart = p.position();
                vie = p.getHealth();
                Vec3 c = partie.instance().bornes().getCenter();
                p.teleportTo(partie.instance().niveau(), depart.x, depart.y + 6, c.z, 0, 0);
                frapper(j(premier(perdants())), p, 1000);
            }
            if (ticks == 9 && manche == 1) {
                ServerPlayer p = j(premier(gagnants()));
                verif(partie.id() + " : personne ne sort avant le début", derriereBarriere(p), String.format(Locale.ROOT, "%.0f %.0f %.0f", p.getX(), p.getY(), p.getZ()));
                verif(partie.id() + " : aucun dégât avant le début", p.getHealth() >= vie, p.getHealth() + " sur " + vie);
            }
        }

        private void combat() {
            if (panne) return;   // tout le monde reste en plein combat jusqu'à l'arrêt brutal
            Equipe g = gagnants(), p = perdants();
            if (ticks == 5 && manche == 1) {
                ServerPlayer x = j(premier(g));
                ItemStack main = x.getMainHandItem().copy();
                x.drop(true);
                List<ItemEntity> sol = partie.instance().niveau().getEntitiesOfClass(ItemEntity.class, x.getBoundingBox().inflate(6));
                verif(partie.id() + " : l'arme du match ne se jette pas", sol.isEmpty() && ItemStack.matches(main, x.getMainHandItem()),
                        sol.size() + " objet(s) au sol, en main " + x.getMainHandItem());
                List<UUID> l = List.copyOf(g.vivants());
                if (l.size() > 1) {
                    ServerPlayer y = j(l.get(1));
                    float v = y.getHealth();
                    frapper(x, y, 8);
                    verif(partie.id() + " : coéquipier intouchable", y.getHealth() == v, v + " -> " + y.getHealth());
                }
            }
            if (finale) {
                if (manche == 1) balles();
                // manches 1 et 2 de la finale : personne ne se bat, la zone puis la limite de temps décident
                if (manche <= 2) return;
            }
            boolean coupure = !finale && tour == 0 && rang(g) != 0 && manche == 1;
            if (coupure && ticks == 30) {
                List<UUID> l = List.copyOf(p.vivants());
                deconnecte = l.get(l.size() - 1);
                boolean seul = l.size() == 1;
                String id = partie.id();
                Bots.partir(deconnecte);
                if (seul) verif(id + " : déconnexion du seul joueur, match perdu par forfait", partie.phase() == Partie.Phase.FIN || partie.phase() == Partie.Phase.TERMINEE,
                        String.valueOf(partie.phase()));
                else verif(id + " : déconnexion en plein combat, éliminé, le match continue", !p.estVivant(deconnecte) && partie.phase() == Partie.Phase.COMBAT, "");
                UUID u = deconnecte;
                RETOURS.put(u, srv.getTickCount() + 60);
                return;
            }
            boolean photo = vraiJoueur != null && partie.contient(vraiJoueur);
            if (photo && ticks == 20) faceAFace(j(premier(g)), j(premier(p)));
            if (ticks >= (photo ? 150 : 60) && ticks % 15 == 0 && !p.vivants().isEmpty()) {
                UUID u = premier(p);
                ServerPlayer v = j(u), t = j(premier(g));
                int avant = p.nbVivants();
                frapper(t, v, 1000);
                if (manche == 1) verif(partie.id() + " : élimination sans vraie mort", v.isAlive() && !p.estVivant(u) && p.nbVivants() == avant - 1 && v.deathTime == 0,
                        "vie " + v.getHealth() + ", " + v.gameMode.getGameModeForPlayer());
            }
        }

        /** Le vrai joueur et son adversaire l'un devant l'autre, à dix blocs, dans la cour : la photo de l'essai montre un combat. */
        private void faceAFace(ServerPlayer a, ServerPlayer b) {
            Instance i = partie.instance();
            ServerLevel l = i.niveau();
            int sx = i.carte().taille().getX();
            for (int z = 10; z < 34; z++) {
                for (int x = sx * 3 / 5; x < sx - 6; x++) {
                    boolean libre = true;
                    for (int k = 0; k <= 10 && libre; k++) {
                        for (int dx = -1; dx <= 1; dx++) {
                            BlockPos q = i.origine().offset(x + dx, 5, z + k);
                            libre &= l.getBlockState(q).isAir() && l.getBlockState(q.above()).isAir() && l.getBlockState(q.below()).isCollisionShapeFullBlock(l, q.below());
                        }
                    }
                    if (!libre) continue;
                    Vec3 u = Vec3.atBottomCenterOf(i.origine().offset(x, 5, z)), v = Vec3.atBottomCenterOf(i.origine().offset(x, 5, z + 10));
                    a.teleportTo(l, u.x, u.y, u.z, 0, 0);
                    b.teleportTo(l, v.x, v.y, v.z, 180, 0);
                    return;
                }
            }
        }

        /** Balles TaCZ : un mur plein les arrête, une vitre ne casse pas, à découvert elles touchent. */
        private void balles() {
            ServerPlayer tireur = j(premier(gagnants())), cible = j(premier(perdants()));
            if (tireur == null || cible == null || balisticFini) return;
            if (tireur.getUUID().equals(vraiJoueur)) {   // un vrai joueur tire avec son jeu : ici, on ne le fait pas à sa place
                balisticFini = true;
                return;
            }
            if (ticks == 10) {
                chercherPlaces();
                if (derriere == null || clair == null) {
                    verif(partie.id() + " : places pour l'essai des balles", false, "introuvables");
                    balisticFini = true;
                    return;
                }
                placer(tireur, derriere[0]);
                placer(cible, derriere[1]);
                for (int k = 0; k < 9; k++) {
                    ItemStack st = tireur.getInventory().getItem(k);
                    if (st.hasTag() && st.getTag().getString("GunId").equals(arme("clashwar_assaut"))) tireur.getInventory().selected = k;
                }
                IGunOperator.fromLivingEntity(tireur).draw(tireur::getMainHandItem);
                vie = cible.getHealth();
                balles = 0;
            }
            if (ticks > 50 && ticks < 170) tirer(tireur, cible);
            if (ticks == 190) {
                verif(partie.id() + " : les balles sont arrêtées par le mur", balles >= 5 && cible.getHealth() == vie, balles + " balles, vie " + vie + " -> " + cible.getHealth());
                placer(tireur, clair[0]);
                placer(cible, clair[1]);
                vie = cible.getHealth();
                balles = 0;
            }
            if (ticks > 215 && ticks < 335 && !touche) {
                if (cible.getHealth() < vie || !perdants().estVivant(cible.getUUID())) touche = true;
                else tirer(tireur, cible);
            }
            if (ticks == 335 || (touche && ticks < 335 && !balisticFini && ticks > 215)) {
                verif(partie.id() + " : à découvert, les balles touchent", touche, balles + " balle(s), vie " + vie + " -> " + cible.getHealth());
                balisticFini = true;
                placer(cible, derriere[1]);   // à l'abri pendant l'essai de la vitre
                essaiVitre(tireur);
            }
        }

        private void essaiVitre(ServerPlayer tireur) {
            ServerLevel l = partie.instance().niveau();
            Vec3 d = clair[1].subtract(clair[0]).normalize();
            vitre = BlockPos.containing(clair[0].add(d.scale(3)).add(0, 1.6, 0));
            l.setBlock(vitre, Blocks.GLASS.defaultBlockState(), 2);
            Vec3 but = Vec3.atCenterOf(vitre);
            int[] n = {0};
            for (int i = 1; i <= 40; i++) {
                PLUS_TARD.add(new Object[]{srv.getTickCount() + i, (Runnable) () -> {
                    viser(tireur, but);
                    if (IGunOperator.fromLivingEntity(tireur).shoot(tireur::getXRot, tireur::getYRot) == ShootResult.SUCCESS) n[0]++;
                }});
            }
            PLUS_TARD.add(new Object[]{srv.getTickCount() + 60, (Runnable) () -> {
                verif(partie.id() + " : une vitre tirée ne casse pas", l.getBlockState(vitre).is(Blocks.GLASS), n[0] + " balles");
                l.setBlock(vitre, Blocks.AIR.defaultBlockState(), 2);
            }});
        }

        private void tirer(ServerPlayer t, ServerPlayer c) {
            viser(t, c.getEyePosition().subtract(0, 0.4, 0));
            IGunOperator op = IGunOperator.fromLivingEntity(t);
            ShootResult r = op.shoot(t::getXRot, t::getYRot);
            if (r == ShootResult.SUCCESS) balles++;
            else if (r == ShootResult.NOT_DRAW) op.draw(t::getMainHandItem);
            else if (r == ShootResult.NO_AMMO) op.reload();
        }

        private void placer(ServerPlayer p, Vec3 v) {
            p.teleportTo(partie.instance().niveau(), v.x, v.y, v.z, 0, 0);
            p.setDeltaMovement(Vec3.ZERO);
        }

        /** Deux places à 8 blocs : l'une avec un mur plein au milieu, l'autre à découvert. */
        private void chercherPlaces() {
            Instance i = partie.instance();
            BlockPos o = i.origine();
            int sx = i.carte().taille().getX(), sz = i.carte().taille().getZ(), y = 5;
            ServerLevel l = i.niveau();
            for (int z = 12; z < sz - 20; z++) {
                for (int x = 6; x < sx - 6; x++) {
                    boolean murOk = true, clairOk = true;
                    for (int k = 0; k <= 8 && (murOk || clairOk); k++) {
                        for (int dx = -1; dx <= 1; dx++) {
                            BlockPos p = o.offset(x + dx, y, z + k);
                            boolean plein = l.getBlockState(p).isCollisionShapeFullBlock(l, p) && l.getBlockState(p.above()).isCollisionShapeFullBlock(l, p.above());
                            boolean air = l.getBlockState(p).isAir() && l.getBlockState(p.above()).isAir() && l.getBlockState(p.below()).isCollisionShapeFullBlock(l, p.below());
                            if (!air) clairOk = false;
                            if (k == 4 ? !plein : !air) murOk = false;
                        }
                    }
                    Vec3 a = Vec3.atBottomCenterOf(o.offset(x, y, z)), b = Vec3.atBottomCenterOf(o.offset(x, y, z + 8));
                    if (murOk && derriere == null) derriere = new Vec3[]{a, b};
                    if (clairOk && clair == null) clair = new Vec3[]{a, b};
                    if (derriere != null && clair != null) return;
                }
            }
        }

        private void prolongation() {
            Equipe g = gagnants(), p = perdants();
            if (!finale || manche > 2) {
                // un match ordinaire ne va pas jusque-là ; on le finit
                if (ticks % 15 == 0 && !p.vivants().isEmpty()) frapper(j(premier(g)), j(premier(p)), 1000);
                return;
            }
            if (ticks == 2) {
                // manche 1 : les gagnants au centre, les perdants au bord : la zone les tue ; manche 2 : tout le monde au centre, égalité parfaite
                Vec3 centre = placeAuCentre();
                for (UUID u : g.vivants()) placer(j(u), centre);
                if (manche == 2) for (UUID u : p.vivants()) placer(j(u), centre);
                for (UUID u : g.vivants()) vie = j(u).getHealth();
            }
        }

        /** Fin de la mort subite en finale : manche 1, la zone a tué l'équipe restée au bord ; manche 2, égalité parfaite, une seule équipe marque quand même. */
        private void finZone() {
            Equipe g = gagnants(), p = perdants();
            if (manche == 1) verif(partie.id() + " : la zone tue ceux qui restent dehors, l'autre équipe marque", p.nbVivants() == 0 && g.score() == 1,
                    p.nbVivants() + " survivant(s), score " + g.score() + " à " + p.score());
            else if (manche == 2 && g.nbVivants() == p.nbVivants()) verif(partie.id() + " : égalité parfaite, la manche est tranchée", g.score() + p.score() == 2,
                    g.nbVivants() + " contre " + p.nbVivants() + " en vie, score " + g.score() + " à " + p.score());
            else if (manche == 2) verif(partie.id() + " : temps écoulé, la manche va à l'équipe qui a le plus de joueurs en vie", g.score() + p.score() == 2
                    && (g.nbVivants() > p.nbVivants()) == (g.score() == 2), g.nbVivants() + " contre " + p.nbVivants() + " en vie, score " + g.score() + " à " + p.score());
        }

        /** Une case libre au sol, près du centre de la zone. */
        private Vec3 placeAuCentre() {
            Instance i = partie.instance();
            Pose c = i.point("zone_centre");
            ServerLevel l = i.niveau();
            for (int r = 0; r < 12; r++) {
                for (int dx = -r; dx <= r; dx++) {
                    for (int dz = -r; dz <= r; dz++) {
                        if (Math.max(Math.abs(dx), Math.abs(dz)) != r) continue;
                        BlockPos p = BlockPos.containing(c.x() + dx, c.y(), c.z() + dz);
                        if (l.getBlockState(p).isAir() && l.getBlockState(p.above()).isAir() && l.getBlockState(p.below()).isCollisionShapeFullBlock(l, p.below()))
                            return Vec3.atBottomCenterOf(p);
                    }
                }
            }
            return c.position();
        }

        private boolean derriereBarriere(ServerPlayer p) {
            for (String n : new String[]{"barriere_a", "barriere_b"}) {
                List<Pose> l = partie.instance().points(n);
                if (l.size() < 2) return true;
                AABB b = new AABB(l.get(0).position(), l.get(1).position()).inflate(1.5);
                if (b.contains(p.position())) return true;
            }
            return false;
        }
    }

    private static final Map<UUID, Integer> RETOURS = new HashMap<>();
    private static final List<Object[]> PLUS_TARD = new ArrayList<>();

    /** Retours de joueurs déconnectés et gestes à faire plus tard (chaque tick, pendant un essai). */
    static void plusTard() {
        if (!actif) return;
        int t = srv.getTickCount();
        for (Map.Entry<UUID, Integer> e : List.copyOf(RETOURS.entrySet())) {
            if (t == e.getValue()) Bots.revenir(srv, e.getKey());
            if (t == e.getValue() + 120) {
                UUID u = e.getKey();
                RETOURS.remove(u);
                ServerPlayer p = j(u);
                Object salle = champ(Tournois.courant(), "salle");
                verif("revenu en plein tournoi : il attend en salle, sans arme", p != null && MatchApi.partieDe(p) == salle && p.getInventory().isEmpty(),
                        p == null ? "absent" : MatchApi.partieDe(p) + ", " + p.level().dimension().location());
            }
        }
        for (Object[] x : List.copyOf(PLUS_TARD)) {
            if (t < (int) x[0]) continue;
            PLUS_TARD.remove(x);
            ((Runnable) x[1]).run();
        }
    }

    // ------------------------------------------------------------------ fin
    private static void podium() {
        int[] p = Tournois.courant().tableau().podium();
        Camp4 champion = campDe(Tournois.courant().tableau().equipe(p[0]).clan);
        verif("le bon champion", champion != null && champion.rang == 0, champion == null ? "?" : nom(champion));
        ServerPlayer j = j(CAMPS.get(0).joueurs.get(0));
        verif("champion en salle pour la cérémonie", MatchApi.partieDe(j) == champ(Tournois.courant(), "salle"),
                String.format(Locale.ROOT, "%.1f %.1f %.1f", j.getX(), j.getY(), j.getZ()));
        verif("podium posé dans la salle", champ(Tournois.courant(), "podium") != null, "");
        for (UUID u : PARTIS) comparer(u, "après un départ volontaire");
    }

    private static void primes() {
        CwConfig c = CwConfig.get();
        int[] p = Tournois.courant().tableau().podium();
        long[] du = {c.recompenseVainqueur, c.recompenseFinaliste, c.recompenseTroisieme, c.recompenseDemi};
        for (int i = 0; i < p.length && i < du.length; i++) {
            if (p[i] < 0) continue;
            Camp4 x = campDe(Tournois.courant().tableau().equipe(p[i]).clan);
            long gagne = ClansApi.soldeBanque(x.clan) - x.banque, voulu = nbClans >= c.recompensesClansMin ? du[i] : 0;
            verif("prime de la place " + (i + 1) + " (" + nom(x) + ")", gagne == voulu, gagne + " hérals, " + voulu + " attendus");
            long points = SaisonApi.points(x.clan) - x.points;
            boolean compte = nbClans >= c.saisonClansMin && SaisonApi.active();
            verif("points de saison de la place " + (i + 1), compte ? points > 0 : points == 0, points + " point(s), saison en cours : " + SaisonApi.active());
        }
        Map<?, ?> cles = (Map<?, ?>) statique("fr.heraliz.clashwar.tournoi.CwEtat", "CLES");
        boolean reste = false;
        for (UUID u : CAMPS.get(0).joueurs) reste |= cles.containsKey(u);
        verif("clés du champion données", !reste, "");
    }

    /** Même endroit, même mode, même inventaire qu'avant, plus rien du match. */
    private static void comparer(UUID u, String quand) {
        ServerPlayer p = j(u);
        Map<String, String> a = AVANT.get(u);
        if (p == null || a == null) {
            verif("joueur retrouvé " + quand, false, String.valueOf(u));
            return;
        }
        Map<String, String> b = empreinte(p);
        StringBuilder d = new StringBuilder();
        Set<String> cles = new HashSet<>(a.keySet());
        cles.addAll(b.keySet());
        for (String k : new TreeMap<>(vers(cles)).keySet()) {
            String x = a.getOrDefault(k, "rien"), y = b.getOrDefault(k, "rien");
            if (x.equals(y) || k.equals("x") || k.equals("z")) continue;
            if (k.equals("case en main") && u.equals(vraiJoueur)) continue;   // choisie par son jeu, pas par le serveur
            d.append(' ').append(k).append(" : ").append(court(x)).append(" -> ").append(court(y)).append(';');
        }
        double dx = Double.parseDouble(a.get("x")) - p.getX(), dz = Double.parseDouble(a.get("z")) - p.getZ();
        if (dx * dx + dz * dz > 100) d.append(String.format(Locale.ROOT, " place : à %.0f blocs d'avant;", Math.sqrt(dx * dx + dz * dz)));
        if (MatchApi.partieDe(p) != null) d.append(" encore dans une partie;");
        if (Coffre.aUnDepot(u)) d.append(" dépôt pas rendu;");
        verif(p.getGameProfile().getName() + " a tout retrouvé " + quand, d.length() == 0, d.length() == 0 ? a.size() + " choses comparées" : d.toString());
    }

    private static Map<String, String> vers(Collection<String> c) {
        Map<String, String> m = new HashMap<>();
        for (String s : c) m.put(s, "");
        return m;
    }

    private static String court(String s) {
        return s.length() > 160 ? s.substring(0, 160) + "…" : s;
    }

    /** Ce qu'un joueur possède : cases, accessoires, expérience, mode, monde, place. */
    private static Map<String, String> empreinte(ServerPlayer p) {
        Map<String, String> m = new TreeMap<>();
        for (int i = 0; i < p.getInventory().getContainerSize(); i++) {
            ItemStack s = p.getInventory().getItem(i);
            if (!s.isEmpty()) m.put("case " + i, objet(s));
        }
        CuriosApi.getCuriosInventory(p).ifPresent(h -> h.getCurios().forEach((id, sh) -> {
            for (int i = 0; i < sh.getStacks().getSlots(); i++) {
                ItemStack s = sh.getStacks().getStackInSlot(i);
                if (!s.isEmpty()) m.put("accessoire " + id + " " + i, objet(s));
            }
        }));
        m.put("niveau", p.experienceLevel + " et " + Math.round(p.experienceProgress * 100) + " %");
        m.put("mode", String.valueOf(p.gameMode.getGameModeForPlayer()));
        m.put("monde", p.level().dimension().location().toString());
        m.put("case en main", String.valueOf(p.getInventory().selected));
        m.put("x", String.format(Locale.ROOT, "%.2f", p.getX()));
        m.put("z", String.format(Locale.ROOT, "%.2f", p.getZ()));
        return m;
    }

    /** L'objet et ses données, sans le numéro que l'anticheat pose sur les objets d'un vrai joueur (il peut venir après la photo d'avant). */
    private static String objet(ItemStack s) {
        CompoundTag t = s.save(new CompoundTag());
        CompoundTag tag = t.getCompound("tag");
        for (String k : List.copyOf(tag.getAllKeys())) if (k.startsWith("spart")) tag.remove(k);
        if (tag.isEmpty()) t.remove("tag");
        return t.toString();
    }

    private static List<Object[]> accessoires;

    /** Un inventaire de joueur : arme TaCZ, pile entamée, objet nommé, armure usée, main gauche, accessoires, expérience. */
    private static void equiper(ServerPlayer p) {
        p.getInventory().clearContent();
        p.getInventory().setItem(0, Kit.arme(R));
        p.getInventory().setItem(3, new ItemStack(Items.IRON_INGOT, 7 + R.nextInt(40)));
        ItemStack nomme = new ItemStack(Items.PAPER, 2);
        nomme.setHoverName(net.minecraft.network.chat.Component.literal("Souvenir de " + p.getGameProfile().getName()));
        nomme.getOrCreateTag().putInt("essai", R.nextInt(100000));
        p.getInventory().setItem(17, nomme);
        p.getInventory().setItem(35, new ItemStack(Items.BREAD, 5));
        ItemStack casque = new ItemStack(Items.IRON_HELMET);
        casque.setDamageValue(31);
        p.getInventory().armor.set(3, casque);
        p.getInventory().offhand.set(0, new ItemStack(Items.SHIELD));
        p.getInventory().selected = 2;
        if (accessoires == null) {
            accessoires = new ArrayList<>();
            Set<String> pris = new HashSet<>();
            for (Item it : ForgeRegistries.ITEMS) {
                String esp = ForgeRegistries.ITEMS.getKey(it).getNamespace();
                if (!esp.equals("heraliz_armory") && !esp.equals("backpacked")) continue;
                ItemStack s = new ItemStack(it);
                CuriosApi.getItemStackSlots(s, false).keySet().forEach(id -> {
                    if (pris.add(id)) accessoires.add(new Object[]{id, s});
                });
            }
            note("accessoires d'essai : " + pris);
        }
        CuriosApi.getCuriosInventory(p).ifPresent(h -> {
            for (Object[] a : accessoires) h.setEquippedCurio((String) a[0], 0, ((ItemStack) a[1]).copy());
        });
        p.setExperienceLevels(12);
        p.addEffect(new MobEffectInstance(MobEffects.LUCK, 20 * 3600, 0, false, false));
    }

    // ------------------------------------------------------------------ aides
    @Nullable
    private static ServerPlayer j(UUID u) {
        return srv.getPlayerList().getPlayer(u);
    }

    private static boolean prets(Collection<UUID> l) {
        for (UUID u : l) {
            if (u.equals(vraiJoueur)) continue;
            if (j(u) == null || !Bots.figurantPret(u)) return false;
        }
        return true;
    }

    private static void auSpawn(UUID u) {
        ServerPlayer p = j(u);
        if (p.isSpectator() || u.equals(vraiJoueur)) p.setGameMode(GameType.SURVIVAL);
        if (SPAWN.equals(p.level().dimension().location()) && p.onGround()) return;
        p.resetFallDistance();
        p.setHealth(p.getMaxHealth());
        Camp.versSpawn(p);
        p.resetFallDistance();
        if (!SPAWN.equals(p.level().dimension().location())) note(p.getGameProfile().getName() + " n'est pas au spawn : " + p.level().dimension().location());
    }

    /** Fonde un clan comme un joueur, puis y fait entrer les autres par une invitation acceptée. */
    private static UUID fonder(List<UUID> membres, String tag) {
        ServerPlayer chef = j(membres.get(0));
        // clan d'un essai précédent sur le même monde
        ClansApi.clanDe(chef.getUUID()).ifPresent(c -> ClanService.adminRetirer(chef.getUUID(), chef.getGameProfile().getName()));
        Economie.active().deposer(chef.getUUID(), 5000, "essai");
        boolean ok = ClanService.creer(chef, tag, "Essai " + tag, "", Banniere.DEFAUT);
        UUID clan = ClansApi.clanDe(chef.getUUID()).orElse(null);
        int dedans = 1;
        for (UUID u : membres.subList(1, membres.size())) {
            ServerPlayer p = j(u);
            ClanService.inviter(chef, p.getGameProfile().getName());
            if (clan != null && ClanService.repondre(p, clan, true)) dedans++;
        }
        verif("clan " + tag + " fondé", ok && clan != null && dedans == membres.size(), dedans + " membre(s)");
        return clan;
    }

    /** Équipe inscrite : le dernier clan vient avec un joueur de moins (équipe incomplète), sauf en 1v1. */
    private static List<UUID> partants(Camp4 c) {
        return !panne && taille > 1 && c.rang == nbClans - 1 ? List.copyOf(c.joueurs.subList(0, taille - 1)) : List.copyOf(c.joueurs);
    }

    private static void frapper(ServerPlayer attaquant, ServerPlayer victime, float degats) {
        victime.invulnerableTime = 0;
        victime.hurt(victime.damageSources().playerAttack(attaquant), degats);
    }

    private static void viser(ServerPlayer p, Vec3 but) {
        Vec3 d = but.subtract(p.getEyePosition());
        p.setYRot((float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90f);
        p.setXRot((float) -(Mth.atan2(d.y, Math.sqrt(d.x * d.x + d.z * d.z)) * Mth.RAD_TO_DEG));
        p.setYHeadRot(p.getYRot());
    }

    private static UUID premier(Equipe e) {
        return e.vivants().isEmpty() ? e.joueurs().get(0) : e.vivants().iterator().next();
    }

    private static int rang(Equipe e) {
        Camp4 c = campDe(e.clan());
        return c == null ? 99 : c.rang;
    }

    @Nullable
    private static Camp4 campDe(UUID clan) {
        for (Camp4 c : CAMPS) if (clan != null && clan.equals(c.clan)) return c;
        return null;
    }

    private static String nom(Camp4 c) {
        return "CW" + (char) ('A' + c.rang);
    }

    private static String arme(String kit) {
        try {
            JsonObject o = GSON.fromJson(new String(srv.getResourceManager().open(new ResourceLocation("heraliz_clashwar", "kits/" + kit + ".json")).readAllBytes(),
                    StandardCharsets.UTF_8), JsonObject.class);
            return o.getAsJsonObject("principale").get("gun").getAsString();
        } catch (Exception ex) {
            return "?";
        }
    }

    private static void commande(@Nullable ServerPlayer p, String c) {
        srv.getCommands().performPrefixedCommand(p == null ? srv.createCommandSourceStack() : p.createCommandSourceStack(), c);
    }

    private static String etat() {
        Tournoi t = Tournois.courant();
        return t == null ? "aucun" : String.valueOf(champ(t, "etat"));
    }

    private static int inscrits() {
        return ((Map<?, ?>) champ(Tournois.courant(), "inscriptions")).size();
    }

    private static boolean inscrit(UUID clan) {
        return ((Map<?, ?>) champ(Tournois.courant(), "inscriptions")).containsKey(clan);
    }

    private static boolean matchEnJeu() {
        return ARBITRES.values().stream().anyMatch(a -> a.phase == Partie.Phase.CHOIX || a.phase == Partie.Phase.COMBAT);
    }

    private static boolean dernierTour() {
        Tournoi t = Tournois.courant();
        return t != null && t.tableau() != null && t.tableau().tourCourant() == t.tableau().nbTours() - 1;
    }

    /** Équipe du match pour la 3e place qui a le plus grand rang ; null s'il n'y a pas ce match. */
    @Nullable
    private static Camp4 troisiemeQuiPart() {
        Object r = appeler(Tournois.courant().tableau(), "troisieme");
        if (r == null || Boolean.TRUE.equals(appeler(r, "finie"))) return null;
        int a = (int) champ(r, "a"), b = (int) champ(r, "b");
        if (a < 0 || b < 0) return null;
        Camp4 x = campDe(Tournois.courant().tableau().equipe(a).clan), y = campDe(Tournois.courant().tableau().equipe(b).clan);
        return x.rang > y.rang ? x : y;
    }

    private static Path fichier(MinecraftServer s) {
        return s.getServerDirectory().toPath().resolve("config").resolve("heraliz_banc").resolve("tournoi_avant_panne.json");
    }

    // le ClashWar garde son état pour lui : lu ici sans rien changer à ses classes
    private static Object champ(Object o, String nom) {
        for (Class<?> c = o.getClass(); c != null; c = c.getSuperclass()) {
            try {
                Field f = c.getDeclaredField(nom);
                f.setAccessible(true);
                return f.get(o);
            } catch (NoSuchFieldException ex) {
                // classe parente
            } catch (IllegalAccessException ex) {
                throw new IllegalStateException(ex);
            }
        }
        throw new IllegalStateException("champ " + nom + " absent de " + o.getClass());
    }

    private static Object appeler(Object o, String nom) {
        try {
            Method m = o.getClass().getDeclaredMethod(nom);
            m.setAccessible(true);
            return m.invoke(o);
        } catch (ReflectiveOperationException ex) {
            throw new IllegalStateException(ex);
        }
    }

    private static Object statique(String classe, String nom) {
        try {
            Field f = Class.forName(classe).getDeclaredField(nom);
            f.setAccessible(true);
            return f.get(null);
        } catch (ReflectiveOperationException ex) {
            throw new IllegalStateException(ex);
        }
    }
}
