package fr.heraliz.evenements.serveur;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.evenements.convoi.ReglagesConvoi;
import fr.heraliz.evenements.convoi.Trajets;
import fr.heraliz.evenements.reseau.Reseau;
import fr.heraliz.evenements.soldats.Engagement;
import fr.heraliz.evenements.soldats.Escouade;
import fr.heraliz.evenements.soldats.Escouades;
import fr.heraliz.evenements.soldats.Ordres;
import fr.heraliz.evenements.soldats.Poste;
import fr.heraliz.evenements.soldats.Role;
import fr.heraliz.evenements.soldats.SolSoldats;
import fr.heraliz.evenements.soldats.Suivi;
import fr.heraliz.evenements.soldats.Zone;
import fr.heraliz.noyau.api.Troncons;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.fml.loading.FMLPaths;

import javax.annotation.Nullable;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Random;
import java.util.UUID;

/**
 * Plateforme pétrolière gardée (26/12, docs/EVENEMENTS.md §4.8) : des soldats tiennent les trois ponts et tirent sur tout joueur
 * qu'ils voient à bord. Une garde, puis des renforts (une à trois vagues selon le nombre de joueurs venus) ; la dernière est la plus
 * dure et peut avoir un tireur au minigun. Un coffre T7 et une caisse T6 attendent sur l'hélisurface, tout en haut, fermés jusqu'au
 * dernier soldat. Personne ne vient, ou trop long : ils s'en vont, rien n'est donné. Places calculées sur la carte
 * ({@code modules/evenements/outils/convoi/postes.py}) et réglages : {@code config/heraliz_evenements/plateforme.json}. Le combat :
 * {@link Escouades}. Sans événement : rien ne tourne.
 */
final class Plateforme implements Evenement {
    static final String ID = "plateforme";
    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().disableHtmlEscaping().create();
    private static final Random ALEA = new Random();

    /** Une place : où, vers où, quel rôle, ou une ronde. */
    private record Place(Vec3 ou, float cap, Role role, List<Vec3> ronde) {
        Poste poste(Role r) {
            return ronde.isEmpty() ? Poste.garde(ou, cap, r) : Poste.ronde(ronde, r);
        }
    }

    // ------------------------------------------------------------------ réglages
    private static final List<Place> GARDES = new ArrayList<>(), RENFORTS = new ArrayList<>();
    private static AABB zone = new AABB(-1926, 60, 306, -1854, 114, 364);
    private static BlockPos sommet = new BlockPos(-1910, 105, 334);
    private static int gardesMin = 10, gardesMax = 14, dureeMin = 45, butinMin = 12, renfortMin = 5, renfortMax = 8, resteAvant = 2, t6 = 1;
    private static int[] vagues = {1, 1, 4, 2, 8, 3};
    private static double minigun = 0.4, points_ = 1, portee = 42;
    private static String difficulte = "normal", difficulteFin = "dur", coffre = "t7_mallette";

    // ------------------------------------------------------------------ état
    @Nullable
    private MinecraftServer serveur;
    private String id = "";
    private boolean points, combat, vaincu;
    private long finMs;
    /** Renforts appelés, renforts prévus (décidé au premier contact : le nombre de joueurs venus). */
    private int vague, prevues;
    private final List<Escouade> escouades = new ArrayList<>();
    private final List<BlockPos> coffres = new ArrayList<>();
    private boolean caisses;

    Plateforme() {
        MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent e) -> montrer(e.getEntity()));
        MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerChangedDimensionEvent e) -> montrer(e.getEntity()));
        MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerRespawnEvent e) -> montrer(e.getEntity()));
    }

    @Override
    public String id() {
        return ID;
    }

    @Nullable
    @Override
    public String refus(MinecraftServer server) {
        String reseau = fr.heralisz.utils.train.TrainServeur.donnees(server).reseau;
        if (!Trajets.reseau().equals(reseau)) return "plateforme introuvable sur cette carte (places de « " + Trajets.reseau() + " », ici « " + reseau + " »)";
        if (GARDES.isEmpty()) return "plateforme.json sans gardes";
        for (ServerPlayer p : server.overworld().players()) if (!p.isSpectator() && zone.inflate(30).contains(p.position())) return "un joueur est deja sur la plateforme";
        return null;
    }

    @Override
    public boolean demarrer(MinecraftServer server, int numero, boolean points, String par) {
        id = ID + "#" + numero;
        serveur = server;
        this.points = points;
        combat = vaincu = caisses = false;
        vague = 0;
        prevues = 1;
        finMs = System.currentTimeMillis() + dureeMin * 60_000L;
        escouades.clear();
        coffres.clear();
        List<Poste> l = new ArrayList<>();
        // les gardes : le chef toujours, les autres tirés parmi les places, plus nombreux quand il y a du monde sur la carte
        List<Place> places = new ArrayList<>(GARDES);
        Collections.shuffle(places, ALEA);
        places.sort((a, b) -> Boolean.compare(b.role == Role.CHEF, a.role == Role.CHEF));
        int voulu = gardesMin + (int) Math.round((gardesMax - gardesMin) * Math.max(0, Math.min(1, (Outils.joueursCarte(server) - 8) / 16.0)));
        for (Place p : places) if (l.size() < voulu) l.add(p.poste(p.role));
        escouades.add(creer(server.overworld(), id, difficulte, l));
        String sec = secteur(server);
        Outils.journal(id + " lance par " + par + " : " + l.size() + " gardes (secteur " + sec + ")" + (points ? "" : ", sans points"));
        Outils.annoncer(server, Outils.t("heraliz_evenements.plateforme.depart", "Des soldats tiennent la plateforme pétrolière, secteur %s. Une caisse T7 les attend tout en haut.", sec)
                .withStyle(ChatFormatting.GOLD), true);
        for (ServerPlayer p : server.overworld().players()) montrer(p);
        return true;
    }

    private static String secteur(MinecraftServer server) {
        return Outils.secteur(server.overworld(), sommet.getX(), sommet.getZ());
    }

    private Escouade creer(ServerLevel l, String nom, String niveau, List<Poste> postes) {
        return Escouades.creer(l, nom, Ordres.de(niveau).engagement(Engagement.A_VUE).zone(Zone.boite(zone)).portee(portee), postes, new Suivi() {
            @Override
            public void alerte(Escouade e, ServerPlayer par) {
                contact(par);
            }
        });
    }

    /** Premier joueur vu ou qui tire : le combat commence, le nombre de vagues se décide. */
    private void contact(ServerPlayer par) {
        if (combat || serveur == null) return;
        combat = true;
        int n = presents().size();
        for (int i = 0; i + 1 < vagues.length; i += 2) if (n >= vagues[i]) prevues = vagues[i + 1];
        Outils.journal(id + " : premier contact avec " + par.getGameProfile().getName() + ", " + n + " joueur(s) venu(s), " + prevues + " vague(s) de renfort");
        for (ServerPlayer p : serveur.overworld().players()) montrer(p);
    }

    private List<ServerPlayer> presents() {
        List<ServerPlayer> l = new ArrayList<>();
        if (serveur != null) for (ServerPlayer p : serveur.overworld().players()) if (!p.isSpectator() && !p.isCreative() && p.isAlive() && zone.inflate(24, 20, 24).contains(p.position())) l.add(p);
        return l;
    }

    private int debout() {
        int n = 0;
        for (Escouade e : escouades) n += e.vivants();
        return n;
    }

    @Override
    public boolean actif() {
        return serveur != null;
    }

    @Override
    public void seconde(MinecraftServer server) {
        ServerLevel l = server.overworld();
        if (vaincu) {
            if (System.currentTimeMillis() >= finMs) finir("butin laisse");
            return;
        }
        if (!caisses && Troncons.charge(l, sommet)) poser(l);
        int n = debout();
        if (combat && n <= resteAvant && vague < prevues) {
            renforts(l);
            return;
        }
        if (n == 0) {
            gagner(server);
            return;
        }
        if (System.currentTimeMillis() < finMs) return;
        // l'heure est passée : ils ne partent pas au milieu d'un combat, sauf dix minutes plus tard
        for (Escouade e : escouades) if (e.enCombat() && System.currentTimeMillis() < finMs + 600_000L) return;
        Outils.annoncer(server, Outils.t("heraliz_evenements.plateforme.partis", "Les soldats ont quitté la plateforme pétrolière avec leur butin.").withStyle(ChatFormatting.GRAY), false);
        finir("temps ecoule");
    }

    private void renforts(ServerLevel l) {
        vague++;
        boolean derniere = vague >= prevues;
        List<ServerPlayer> la = presents();
        int voulu = Math.min(renfortMax, renfortMin + la.size() / 3 + (derniere ? 1 : 0));
        // jamais sous les yeux d'un joueur : les places les plus loin de tous d'abord, et hors de leur vue
        List<Place> places = new ArrayList<>(RENFORTS);
        Collections.shuffle(places, ALEA);
        places.sort((a, b) -> Double.compare(loin(b, la), loin(a, la)));
        List<Poste> l2 = new ArrayList<>();
        for (int tour = 0; tour < 2 && l2.size() < voulu; tour++) {
            for (Place p : places) {
                if (l2.size() >= voulu) break;
                boolean vu = false;
                for (ServerPlayer j : la) vu |= j.distanceToSqr(p.ou) < 100 || tour == 0 && j.distanceToSqr(p.ou) < 48 * 48 && SolSoldats.degage(l, j.getEyePosition(), p.ou.add(0, 1.4, 0));
                if (vu) continue;
                Role r = l2.isEmpty() ? Role.CHEF : l2.size() == 1 && derniere && ALEA.nextDouble() < minigun ? Role.MINIGUN : l2.size() % 4 == 2 ? Role.APPUI : l2.size() % 5 == 4 ? Role.PRECISION : Role.FUSILIER;
                l2.add(p.poste(r));
            }
        }
        if (l2.isEmpty()) return;
        Escouade e = creer(l, id + "/vague" + vague, derniere ? difficulteFin : difficulte, l2);
        escouades.add(e);
        for (ServerPlayer j : la) {
            e.alerter(j);
            j.displayClientMessage(Outils.t(derniere ? "heraliz_evenements.plateforme.derniere_vague" : "heraliz_evenements.plateforme.renforts",
                    derniere ? "Derniers renforts · %s soldats" : "Renforts · %s soldats", String.valueOf(l2.size())).withStyle(ChatFormatting.GOLD), true);
        }
        Outils.journal(id + " : vague " + vague + "/" + prevues + ", " + l2.size() + " soldats, " + la.size() + " joueur(s) sur place");
    }

    private static double loin(Place p, List<ServerPlayer> l) {
        double d = Double.MAX_VALUE;
        for (ServerPlayer j : l) d = Math.min(d, j.distanceToSqr(p.ou));
        return d;
    }

    // ------------------------------------------------------------------ cargaison
    private void poser(ServerLevel l) {
        caisses = true;
        int presence = (dureeMin + 10 + butinMin) * 1200;
        if (Caisses.t7(l, sommet, Direction.EAST, coffre, presence, objet())) coffres.add(sommet);
        else Outils.journal(id + " : AUCUN coffre T7 pose en " + sommet.toShortString() + " (place prise)");
        List<String> noms = new ArrayList<>(ReglagesConvoi.caissesT6());
        Collections.shuffle(noms, ALEA);
        int poses = 0;
        List<BlockPos> notees = new ArrayList<>(coffres);
        for (int i = 0; i < 24 && poses < t6; i++) {
            double a = i * Math.PI / 4;
            int r = 3 + i / 8;
            BlockPos p = sommet.offset((int) Math.round(Math.cos(a) * r), 0, (int) Math.round(Math.sin(a) * r));
            if (Caisses.t6(l, p, Direction.EAST, noms.get(i % noms.size()), presence, objet(), b -> true)) {
                poses++;
                notees.add(p);
            }
        }
        if (!vaincu) Caisses.noter(objet(), notees);
        Outils.journal(id + " : coffre T7 " + (coffres.isEmpty() ? "absent" : "pose") + ", " + poses + " caisse(s) T6 sur l'helisurface");
    }

    private String objet() {
        return points ? id : id + ObjetsServeur.SUFFIXE_ESSAI;
    }

    @Nullable
    @Override
    public Component refusOuverture(ServerPlayer p, String quoi) {
        String base = quoi.endsWith(ObjetsServeur.SUFFIXE_ESSAI) ? quoi.substring(0, quoi.length() - ObjetsServeur.SUFFIXE_ESSAI.length()) : quoi;
        if (Etat.recompense(base)) return null;
        if (actif() && base.equals(id)) {
            int n = debout();
            return (n > 1 ? Outils.t("heraliz_evenements.convoi.caisse_soldats", "Caisse verrouillée · %s soldats encore debout", String.valueOf(n))
                    : Outils.t("heraliz_evenements.convoi.caisse_soldat", "Caisse verrouillée · 1 soldat encore debout")).withStyle(ChatFormatting.GOLD);
        }
        return Outils.t("heraliz_evenements.plateforme.caisse_perdue", "Caisse scellée · les soldats sont repartis").withStyle(ChatFormatting.GRAY);
    }

    // ------------------------------------------------------------------ fin
    private void gagner(MinecraftServer server) {
        if (!Etat.recompenser(id)) return;                                         // noté sur le disque AVANT de donner quoi que ce soit
        Caisses.oublier(objet());
        vaincu = true;
        finMs = System.currentTimeMillis() + butinMin * 60_000L;
        ServerLevel l = server.overworld();
        if (!caisses && Troncons.charge(l, sommet)) poser(l);
        if (coffres.isEmpty()) {
            ItemStack s = ObjetsServeur.creer(objet());
            if (!s.isEmpty()) l.addFreshEntity(new net.minecraft.world.entity.item.ItemEntity(l, sommet.getX() + 0.5, sommet.getY() + 0.5, sommet.getZ() + 0.5, s));
        }
        Outils.annoncer(server, Outils.t("heraliz_evenements.plateforme.prise", "La plateforme pétrolière est tombée : le coffre du sommet s'ouvre.").withStyle(ChatFormatting.GOLD), true);
        Map<UUID, Double> degats = new HashMap<>();
        for (Escouade e : escouades) e.degats().forEach((k, v) -> degats.merge(k, v, Double::sum));
        Partage.donner(server, id, ID, degats, points_, ReglagesConvoi.partMin(), points);
        for (ServerPlayer p : l.players()) montrer(p);
    }

    private void finir(String pourquoi) {
        MinecraftServer server = serveur;
        if (server == null) return;
        serveur = null;
        for (Escouade e : escouades) e.retirer(!vaincu);
        escouades.clear();
        if (!vaincu) Caisses.retirer(server.overworld(), objet(), coffres);
        Caisses.oublier(objet());
        coffres.clear();
        Outils.journal(id + " : fin (" + pourquoi + ")");
        for (ServerPlayer p : server.getPlayerList().getPlayers()) Reseau.envoyer(p, new Reseau.Repere(ID, Reseau.Repere.PLATEFORME, 0, 0, Reseau.Repere.PARTI));
    }

    @Override
    public void annuler(MinecraftServer server, String motif) {
        finir(motif);
    }

    private void montrer(net.minecraft.world.entity.player.Player p) {
        if (serveur == null || !(p instanceof ServerPlayer s) || s.level().dimension() != Level.OVERWORLD) return;
        Vec3 c = zone.getCenter();
        Reseau.envoyer(s, new Reseau.Repere(ID, Reseau.Repere.PLATEFORME, c.x, c.z, combat && !vaincu ? Reseau.Repere.COMBAT : Reseau.Repere.CALME));
    }

    // ------------------------------------------------------------------ plateforme.json
    @Override
    public void recharger() {
        Path f = FMLPaths.CONFIGDIR.get().resolve("heraliz_evenements").resolve("plateforme.json");
        try {
            if (!Files.exists(f)) {
                Files.createDirectories(f.getParent());
                Files.writeString(f, GSON.toJson(defaut()), StandardCharsets.UTF_8);
            }
            lire(JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (IOException | RuntimeException ex) {
            HeralizEvenements.LOG.error("[evenements] plateforme.json illisible : reglages {}", GARDES.isEmpty() ? "du mod" : "precedents gardes", ex);
            if (GARDES.isEmpty()) lire(defaut());
        }
    }

    /** Le fichier de départ est dans le jar (places relevées sur la carte). */
    private static JsonObject defaut() {
        try (InputStream in = Plateforme.class.getResourceAsStream("/heraliz_evenements/plateforme.json")) {
            if (in == null) throw new IllegalStateException("plateforme.json absent du jar");
            return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (IOException e) {
            throw new IllegalStateException(e);
        }
    }

    private static int entier(JsonObject o, String c, int d, int a, int b) {
        return Math.max(a, Math.min(b, o.has(c) ? o.get(c).getAsInt() : d));
    }

    private static double reel(JsonObject o, String c, double d, double a, double b) {
        return Math.max(a, Math.min(b, o.has(c) ? o.get(c).getAsDouble() : d));
    }

    private static Vec3 point(JsonArray a) {
        return new Vec3(a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble());
    }

    private static List<Place> places(JsonArray l) {
        List<Place> r = new ArrayList<>();
        for (JsonElement e : l) {
            JsonObject o = e.getAsJsonObject();
            Role role = o.has("role") ? Role.valueOf(o.get("role").getAsString().toUpperCase(Locale.ROOT)) : Role.FUSILIER;
            List<Vec3> ronde = new ArrayList<>();
            if (o.has("ronde")) for (JsonElement q : o.getAsJsonArray("ronde")) ronde.add(point(q.getAsJsonArray()));
            Vec3 ou = ronde.isEmpty() ? new Vec3(o.get("x").getAsDouble(), o.get("y").getAsDouble(), o.get("z").getAsDouble()) : ronde.get(0);
            r.add(new Place(ou, o.has("cap") ? o.get("cap").getAsFloat() : 0, role, ronde));
        }
        return r;
    }

    private static void lire(JsonObject o) {
        List<Place> g = places(o.getAsJsonArray("postes")), r = places(o.getAsJsonArray("renforts"));
        JsonArray z = o.getAsJsonArray("zone"), s = o.getAsJsonArray("coffre_ou"), v = o.getAsJsonArray("vagues");
        zone = new AABB(z.get(0).getAsDouble(), z.get(1).getAsDouble(), z.get(2).getAsDouble(), z.get(3).getAsDouble(), z.get(4).getAsDouble(), z.get(5).getAsDouble());
        sommet = new BlockPos(s.get(0).getAsInt(), s.get(1).getAsInt(), s.get(2).getAsInt());
        int[] q = new int[v.size() * 2];
        for (int i = 0; i < v.size(); i++) {
            q[2 * i] = entier(v.get(i).getAsJsonObject(), "joueurs", 1, 0, 200);
            q[2 * i + 1] = entier(v.get(i).getAsJsonObject(), "vagues", 1, 0, 10);
        }
        vagues = q;
        dureeMin = entier(o, "duree_minutes", 45, 5, 180);
        butinMin = entier(o, "butin_minutes", 12, 1, 60);
        gardesMin = entier(o, "gardes_min", 10, 1, 40);
        gardesMax = entier(o, "gardes_max", 14, gardesMin, 40);
        renfortMin = entier(o, "renfort_min", 5, 1, 20);
        renfortMax = entier(o, "renfort_max", 8, renfortMin, 20);
        resteAvant = entier(o, "reste_avant_renfort", 2, 0, 20);
        t6 = entier(o, "caisses_t6", 1, 0, 4);
        minigun = reel(o, "chance_minigun", 0.4, 0, 1);
        points_ = reel(o, "points", 1, 0, 20);
        portee = reel(o, "portee", 42, 10, 96);
        if (o.has("difficulte")) difficulte = o.get("difficulte").getAsString();
        if (o.has("difficulte_derniere_vague")) difficulteFin = o.get("difficulte_derniere_vague").getAsString();
        if (o.has("coffre_t7")) coffre = o.get("coffre_t7").getAsString();
        GARDES.clear();
        GARDES.addAll(g);
        RENFORTS.clear();
        RENFORTS.addAll(r);
    }
}
