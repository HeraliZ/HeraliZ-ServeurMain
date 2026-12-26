package fr.heraliz.evenements.soldats;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import fr.heraliz.evenements.HeralizEvenements;
import net.minecraftforge.fml.loading.FMLPaths;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Réglages des soldats d'événement (26/12) : {@code config/heraliz_evenements/soldats.json}, relu par {@code /recharger
 * evenements}. Difficultés (adresse, réflexes, portée), rôles (armes, vie, dégâts), butin des corps, garde-fous. Les soldats
 * déjà là gardent leurs réglages ; les suivants prennent les nouveaux.
 */
public final class ReglagesSoldats {
    private ReglagesSoldats() {
    }

    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().disableHtmlEscaping().create();

    /** Adresse et réflexes ; {@code imprecision} : écart type des tirs en degrés, avant le rôle. Durées en ticks. {@code reglage} (0,1 à 1 ; 1 : non) : contre qui reste
     * au même endroit, l'écart des tirs descend peu à peu jusqu'à cette part ; {@code couvert} : ils courent d'abord à l'abri. */
    record Difficulte(String nom, double vie, double degats, double imprecision, int reactionMin, int reactionMax, int pauseMin, int pauseMax,
                      double portee, double grenades, double reglage, boolean couvert) {
    }

    /** Un rôle : armes (tirée au hasard), vie, dégâts d'une balle, coups par minute, rafale, chargeur, adresse, allure, butin. */
    record Homme(Role role, List<String> armes, double pv, double degats, int cadence, int rafaleMin, int rafaleMax, int chargeur, double imprecision,
                 double vitesse, int chauffe, String butin) {
    }

    /** Une ligne de butin : table de HeraliZ Loot, sortes gardées, combien, chance, part d'usure (armures : 0,65 = 65 % usée). */
    record Ligne(String table, String[] sortes, int min, int max, double chance, double usure) {
    }

    record Butin(List<Ligne> lignes, int heralsMin, int heralsMax) {
    }

    private static final Map<String, Difficulte> DIFFICULTES = new LinkedHashMap<>();
    private static final Map<Role, Homme> HOMMES = new LinkedHashMap<>();
    private static final Map<String, Butin> BUTINS = new LinkedHashMap<>();

    /** Garde-fous. Durées en secondes, distances en blocs. */
    static int coinceS = 20, perduS = 90, harceleS = 20, perteS = 8, oubliS = 60, corpsMinutes = 8, grenadeS = 20;
    static double porteeRiposte = 75, porteeMax = 75, partLoin = 0.25, groupe = 0, laisse = 18, bond = 45, loinDes = 45, degatsZombies = 9, chuteDegats = 0.5, grenadeDegats = 9, grenadeRayon = 4.5;
    static boolean teteCompte;

    static Difficulte difficulte(String nom) {
        Difficulte d = DIFFICULTES.get(nom);
        return d != null ? d : DIFFICULTES.getOrDefault("normal", new Difficulte("normal", 1, 1, 1.7, 12, 22, 24, 48, 46, 0.05, 1, false));
    }

    static Homme homme(Role r) {
        return HOMMES.get(r);
    }

    static Butin butin(String nom) {
        return BUTINS.get(nom);
    }

    // ------------------------------------------------------------------ fichier
    public static void charger() {
        Path f = FMLPaths.CONFIGDIR.get().resolve("heraliz_evenements").resolve("soldats.json");
        try {
            if (!Files.exists(f)) {
                Files.createDirectories(f.getParent());
                Files.writeString(f, GSON.toJson(defaut()), StandardCharsets.UTF_8);
            }
            lire(JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (IOException | RuntimeException e) {
            HeralizEvenements.LOG.error("[evenements] soldats.json illisible : reglages {}", HOMMES.isEmpty() ? "par defaut" : "precedents gardes", e);
            if (HOMMES.isEmpty()) lire(defaut());
        }
    }

    private static void lire(JsonObject o) {
        JsonObject base = defaut();
        Map<String, Difficulte> d = new LinkedHashMap<>();
        JsonObject dif = o.has("difficultes") ? o.getAsJsonObject("difficultes") : base.getAsJsonObject("difficultes");
        for (var e : dif.entrySet()) {
            JsonObject x = e.getValue().getAsJsonObject();
            int[] r = paire(x, "reaction_s", 0.6, 1.1), p = paire(x, "pause_s", 1.2, 2.4);
            d.put(e.getKey(), new Difficulte(e.getKey(), reel(x, "vie", 1, 0.1, 20), reel(x, "degats", 1, 0, 20), reel(x, "imprecision", 1.7, 0, 20), r[0], r[1],
                    p[0], p[1], reel(x, "portee", 46, 8, 96), reel(x, "grenades", 0.05, 0, 1), reel(x, "reglage", 1, 0.1, 1), x.has("couvert") && x.get("couvert").getAsBoolean()));
        }
        Map<Role, Homme> h = new LinkedHashMap<>();
        JsonObject roles = o.has("roles") ? o.getAsJsonObject("roles") : base.getAsJsonObject("roles"), rd = base.getAsJsonObject("roles");
        for (Role r : Role.values()) {
            JsonObject x = roles.has(r.id) ? roles.getAsJsonObject(r.id) : rd.getAsJsonObject(r.id);
            List<String> armes = new ArrayList<>();
            for (JsonElement a : x.getAsJsonArray("armes")) armes.add(a.getAsString());
            JsonArray raf = x.getAsJsonArray("rafale");
            int a = Math.max(1, raf.get(0).getAsInt()), b = Math.max(a, raf.get(1).getAsInt());
            h.put(r, new Homme(r, List.copyOf(armes), reel(x, "pv", 30, 1, 5000), reel(x, "degats", 2.3, 0, 100), (int) reel(x, "cadence", 600, 10, 1200), a, b,
                    (int) reel(x, "chargeur", 30, 1, 2000), reel(x, "imprecision", 1, 0, 10), reel(x, "vitesse", 1, 0.1, 2), (int) (reel(x, "chauffe_s", 0, 0, 10) * 20),
                    x.has("butin") ? x.get("butin").getAsString() : ""));
        }
        Map<String, Butin> bu = new LinkedHashMap<>();
        JsonObject butins = o.has("butins") ? o.getAsJsonObject("butins") : base.getAsJsonObject("butins");
        for (var e : butins.entrySet()) {
            JsonObject x = e.getValue().getAsJsonObject();
            List<Ligne> l = new ArrayList<>();
            for (JsonElement q : x.getAsJsonArray("tirages")) {
                JsonObject y = q.getAsJsonObject();
                List<String> s = new ArrayList<>();
                if (y.has("sortes")) for (JsonElement z : y.getAsJsonArray("sortes")) s.add(z.getAsString());
                JsonArray n = y.has("nombre") ? y.getAsJsonArray("nombre") : null;
                int a = n == null ? 1 : Math.max(0, n.get(0).getAsInt()), b = n == null ? 1 : Math.max(a, n.get(1).getAsInt());
                l.add(new Ligne(y.get("table").getAsString(), s.toArray(new String[0]), a, b, reel(y, "chance", 1, 0, 1), reel(y, "usure", 0, 0, 0.98)));
            }
            JsonArray n = x.has("herals") ? x.getAsJsonArray("herals") : null;
            bu.put(e.getKey(), new Butin(List.copyOf(l), n == null ? 0 : n.get(0).getAsInt(), n == null ? 0 : n.get(1).getAsInt()));
        }
        JsonObject g = o.has("garde_fous") ? o.getAsJsonObject("garde_fous") : new JsonObject();
        coinceS = (int) reel(g, "coince_s", 20, 2, 600);
        perduS = (int) reel(g, "perdu_s", 90, 5, 3600);
        harceleS = (int) reel(g, "harcele_s", 20, 2, 600);
        perteS = (int) reel(g, "perte_s", 8, 0, 600);
        oubliS = (int) reel(g, "oubli_s", 60, 5, 3600);
        corpsMinutes = (int) reel(g, "corps_minutes", 8, 1, 120);
        grenadeS = (int) reel(g, "grenade_s", 20, 1, 600);
        porteeRiposte = reel(g, "portee_riposte", 75, 0, 85);
        porteeMax = reel(g, "portee_max", 75, 8, 512);
        partLoin = reel(g, "part_loin", 0.25, 0, 1);
        groupe = reel(g, "groupe", 0, 0, 200);
        bond = reel(g, "bond", 45, 8, 120);
        loinDes = reel(g, "loin_des", 45, 10, 200);
        laisse = reel(g, "laisse", 18, 2, 128);
        degatsZombies = reel(g, "degats_zombies", 9, 0, 1000);
        chuteDegats = reel(g, "degats_de_loin", 0.5, 0, 1);
        grenadeDegats = reel(g, "grenade_degats", 9, 0, 100);
        grenadeRayon = reel(g, "grenade_rayon", 4.5, 0.5, 16);
        teteCompte = g.has("tete_compte") && g.get("tete_compte").getAsBoolean();
        DIFFICULTES.clear();
        DIFFICULTES.putAll(d);
        HOMMES.clear();
        HOMMES.putAll(h);
        BUTINS.clear();
        BUTINS.putAll(bu);
        HeralizEvenements.LOG.info("[evenements] soldats : {} difficultes, {} roles, {} butins", d.size(), h.size(), bu.size());
    }

    private static int[] paire(JsonObject o, String cle, double a, double b) {
        JsonArray l = o.has(cle) ? o.getAsJsonArray(cle) : null;
        double x = l == null ? a : l.get(0).getAsDouble(), y = l == null ? b : l.get(1).getAsDouble();
        int m = Math.max(0, (int) Math.round(x * 20));
        return new int[]{m, Math.max(m, (int) Math.round(y * 20))};
    }

    private static double reel(JsonObject o, String cle, double d, double min, double max) {
        return o.has(cle) ? Math.max(min, Math.min(max, o.get(cle).getAsDouble())) : d;
    }

    private static JsonObject difficulte(double vie, double degats, double imprecision, double r0, double r1, double p0, double p1, double portee, double grenades) {
        JsonObject o = new JsonObject();
        o.addProperty("vie", vie);
        o.addProperty("degats", degats);
        o.addProperty("imprecision", imprecision);
        o.add("reaction_s", liste(r0, r1));
        o.add("pause_s", liste(p0, p1));
        o.addProperty("portee", portee);
        o.addProperty("grenades", grenades);
        return o;
    }

    private static JsonArray liste(double... v) {
        JsonArray a = new JsonArray();
        for (double x : v) {
            if (x == Math.rint(x)) a.add((int) x);
            else a.add(x);
        }
        return a;
    }

    private static JsonObject homme(double pv, double degats, int cadence, int r0, int r1, int chargeur, double imprecision, double vitesse, double chauffe, String butin,
                                    String... armes) {
        JsonObject o = new JsonObject();
        JsonArray a = new JsonArray();
        for (String s : armes) a.add(s);
        o.add("armes", a);
        o.addProperty("pv", pv);
        o.addProperty("degats", degats);
        o.addProperty("cadence", cadence);
        o.add("rafale", liste(r0, r1));
        o.addProperty("chargeur", chargeur);
        o.addProperty("imprecision", imprecision);
        o.addProperty("vitesse", vitesse);
        if (chauffe > 0) o.addProperty("chauffe_s", chauffe);
        o.addProperty("butin", butin);
        return o;
    }

    private static JsonObject ligne(String table, int a, int b, double chance, double usure, String... sortes) {
        JsonObject o = new JsonObject();
        o.addProperty("table", table);
        if (sortes.length > 0) {
            JsonArray s = new JsonArray();
            for (String x : sortes) s.add(x);
            o.add("sortes", s);
        }
        o.add("nombre", liste(a, b));
        o.addProperty("chance", chance);
        if (usure > 0) o.addProperty("usure", usure);
        return o;
    }

    private static JsonObject butin(int h0, int h1, JsonObject... lignes) {
        JsonObject o = new JsonObject();
        o.add("herals", liste(h0, h1));
        JsonArray a = new JsonArray();
        for (JsonObject l : lignes) a.add(l);
        o.add("tirages", a);
        return o;
    }

    static JsonObject defaut() {
        JsonObject o = new JsonObject();
        o.addProperty("_aide", "Soldats des evenements (convoi, plateforme, cargo). difficultes : vie et degats multiplient ceux du role ; imprecision :"
                + " ecart des tirs en degres (plus petit = plus adroit) ; reaction_s : temps avant le premier tir ; pause_s : entre deux rafales ; portee :"
                + " jusqu'ou ils voient et tirent ; grenades : chance par seconde contre un joueur cache ; reglage (1 : non) : contre qui reste au meme endroit, l'ecart des tirs descend peu a peu jusqu'a cette part ; couvert : ils courent d'abord a l'abri. roles : armes TaCZ (au hasard dans la liste, elles ne"
                + " tombent jamais et ne sont pas sur le corps), pv, degats d'une balle avant l'armure du joueur, cadence en coups par minute (1200 au plus),"
                + " rafale, chargeur, imprecision (x celle de la difficulte), vitesse, chauffe_s (minigun : montee en regime avant de tirer), butin. butins :"
                + " tirages dans les tables de HeraliZ Loot (sortes = _cat de ces tables ; armes, accessoires et explosifs toujours refuses), usure des armures"
                + " (0.65 = usee a 65 %), herals verses au premier qui fouille. garde_fous : coince_s (ramene a son poste s'il est coince, a l'eau ou hors de sa"
                + " zone), perdu_s (compte mort au-dela), portee_riposte (qui les touche se fait tirer dessus jusque-la, meme hors de leur portee), portee_max et part_loin (au-dela, les balles ne font que cette part des degats), harcele_s (attaques de loin"
                + " sans toucher personne en retour : le convoi repart), perte_s (un des leurs abattu de loin : il repart au bout de ce temps), oubli_s (une cible oubliee sans nouveau coup ni regard), groupe (allies du meme clan a moins de tant"
                + " de blocs du tireur : cibles aussi), laisse (distance a leur poste), bond (la meme pour ceux qui avancent vers un tireur lointain), loin_des (au-dela, ils se mettent a couvert et finissent par decrocher), degats_de_loin (part des degats a la portee maximale), tete_compte (tir a la"
                + " tete compte plus : non par defaut), corps_minutes. Relu par /recharger evenements.");
        JsonObject d = new JsonObject();
        d.add("facile", difficulte(0.85, 0.8, 2.3, 0.9, 1.6, 1.6, 3.0, 40, 0));
        d.add("normal", difficulte(1.0, 1.0, 1.8, 0.65, 1.2, 1.3, 2.5, 46, 0.04));
        JsonObject aguerri = difficulte(1.0, 1.0, 1.8, 0.4, 0.8, 2.4, 4.0, 46, 0.04);      // convoi moyen
        aguerri.addProperty("reglage", 0.78);
        aguerri.addProperty("couvert", true);
        d.add("aguerri", aguerri);
        d.add("dur", difficulte(1.2, 1.1, 1.4, 0.45, 0.9, 1.0, 2.0, 52, 0.07));
        o.add("difficultes", d);
        JsonObject r = new JsonObject();
        r.add("fusilier", homme(30, 2.3, 600, 3, 5, 30, 1.0, 1.0, 0, "soldat", "tacz:m16a1", "tacz:scar_l", "maxstuff:ak74"));
        r.add("appui", homme(34, 2.0, 700, 7, 12, 100, 1.35, 0.85, 0, "soldat", "tacz:m249"));
        r.add("precision", homme(26, 5.0, 80, 1, 1, 10, 0.55, 0.9, 0, "soldat", "maxstuff:mk11"));
        r.add("chef", homme(42, 2.6, 600, 3, 6, 30, 0.9, 1.0, 0, "chef", "tacz:hk416d"));
        r.add("minigun", homme(150, 1.15, 1200, 50, 90, 400, 1.9, 0.55, 1.2, "lourd", "tacz:minigun"));
        r.add("tourelle", homme(1000, 2.2, 500, 5, 8, 200, 1.5, 0, 0, "", "tacz:m249"));
        o.add("roles", r);
        JsonObject b = new JsonObject();
        b.add("soldat", butin(4, 12, ligne("munitions", 1, 1, 0.55, 0), ligne("soins4", 1, 1, 0.40, 0), ligne("nourriture", 1, 1, 0.35, 0),
                ligne("t4", 1, 2, 0.55, 0, "composants"), ligne("t4", 1, 1, 0.03, 0.7, "armures")));
        b.add("chef", butin(20, 40, ligne("munitions", 1, 2, 0.8, 0), ligne("soins5", 1, 1, 0.7, 0), ligne("nourriture", 1, 1, 0.4, 0),
                ligne("t5", 1, 2, 0.9, 0, "composants"), ligne("t5", 1, 1, 0.08, 0.65, "armures")));
        b.add("lourd", butin(60, 100, ligne("munitions", 2, 3, 1, 0), ligne("soins6", 1, 2, 1, 0), ligne("t6", 2, 3, 1, 0, "composants"),
                ligne("t5", 1, 1, 0.25, 0.6, "armures")));
        o.add("butins", b);
        JsonObject g = new JsonObject();
        g.addProperty("coince_s", 20);
        g.addProperty("perdu_s", 90);
        g.addProperty("portee_riposte", 75);
        g.addProperty("portee_max", 75);
        g.addProperty("part_loin", 0.25);
        g.addProperty("harcele_s", 20);
        g.addProperty("perte_s", 8);
        g.addProperty("oubli_s", 60);
        g.addProperty("groupe", 0);
        g.addProperty("laisse", 18);
        g.addProperty("bond", 45);
        g.addProperty("loin_des", 45);
        g.addProperty("degats_zombies", 9);
        g.addProperty("degats_de_loin", 0.5);
        g.addProperty("tete_compte", false);
        g.addProperty("grenade_s", 20);
        g.addProperty("grenade_degats", 9);
        g.addProperty("grenade_rayon", 4.5);
        g.addProperty("corps_minutes", 8);
        o.add("garde_fous", g);
        return o;
    }
}
