package fr.heraliz.evenements.convoi;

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
import java.util.Locale;
import java.util.Map;

/** Réglages du convoi ({@code config/heraliz_evenements/convoi.json}, relu par {@code /recharger evenements}) ; écrit avec ses valeurs par défaut s'il manque. */
public final class ReglagesConvoi {
    private ReglagesConvoi() {
    }

    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().disableHtmlEscaping().create();

    /** Une taille de convoi : véhicules de l'avant à l'arrière, soldats (tireurs du toit compris), butin, chance d'un lourd, points. */
    public record Taille(String id, int poids, int joueursMin, List<Vehicule> vehicules, int soldatsMin, int soldatsMax, int t6, int t7, double minigun,
                         String difficulte, double points) {
    }

    private static final Map<String, Taille> TAILLES = new LinkedHashMap<>();
    /** Blocs par tick. */
    static double vitesse = 0.36, vitesseAlerte = 0.50;
    static int etapesMin = 2, etapesMax = 3, etapeMinS = 60, etapeMaxS = 110;
    /** Présence des caisses et des épaves une fois les soldats tués ; durée d'un combat au plus. */
    static int butinMin = 12, combatMaxMin = 15;
    /** Part d'une balle comptée sur le blindé, et dégâts multipliés des explosifs sur tous les véhicules. */
    static double balleBlinde = 0.25, explosif = 3.0;
    /** Part des dégâts d'un clan pour avoir des points (la moitié si ce n'est pas le premier). */
    static double partMin = 0.25;
    static String coffreT7 = "t7_coffre_armes";
    static List<String> caissesT6 = List.of();
    private static final Map<Vehicule, Integer> PV = new java.util.EnumMap<>(Vehicule.class);

    static final List<String> T6_DEFAUT = List.of("t6_caisse_missiles", "t6_caisse_scellee", "t6_coffre_munitions_blinde", "t6_valise_drone",
            "t6_caisse_prototype", "t6_conteneur_securise", "t6_loot_militaire_7", "t6_loot_militaire_12", "t6_loot_militaire_22", "t6_loot_militaire_23");

    public static Map<String, Taille> tailles() {
        return TAILLES;
    }

    /** Minutes de présence des caisses, comptées dès l'arrêt du convoi. */
    public static int presence() {
        return combatMaxMin + butinMin;
    }

    public static String coffreT7() {
        return coffreT7;
    }

    public static List<String> caissesT6() {
        return caissesT6;
    }

    public static double partMin() {
        return partMin;
    }

    static int pv(Vehicule v) {
        return PV.getOrDefault(v, v.pv);
    }

    public static void charger() {
        Path f = FMLPaths.CONFIGDIR.get().resolve("heraliz_evenements").resolve("convoi.json");
        try {
            if (!Files.exists(f)) {
                Files.createDirectories(f.getParent());
                Files.writeString(f, GSON.toJson(defaut()), StandardCharsets.UTF_8);
            }
            lire(JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (IOException | RuntimeException ex) {
            HeralizEvenements.LOG.error("[evenements] convoi.json illisible : valeurs par defaut", ex);
            lire(defaut());
        }
    }

    private static double nb(JsonObject o, String c, double d, double a, double b) {
        return Math.max(a, Math.min(b, o.has(c) ? o.get(c).getAsDouble() : d));
    }

    private static void lire(JsonObject o) {
        vitesse = nb(o, "vitesse_blocs_s", 7.2, 2, 14) / 20;
        vitesseAlerte = nb(o, "vitesse_attaque_blocs_s", 10, 2, 16) / 20;
        etapesMin = (int) nb(o, "etapes_min", 2, 0, 8);
        etapesMax = (int) nb(o, "etapes_max", 3, etapesMin, 8);
        etapeMinS = (int) nb(o, "etape_min_s", 60, 10, 600);
        etapeMaxS = (int) nb(o, "etape_max_s", 110, etapeMinS, 900);
        butinMin = (int) nb(o, "butin_minutes", 12, 1, 60);
        combatMaxMin = (int) nb(o, "combat_max_minutes", 15, 3, 60);
        balleBlinde = nb(o, "part_balle_blinde", 0.25, 0, 1);
        explosif = nb(o, "explosif_multiplie", 3, 0.1, 50);
        partMin = nb(o, "part_degats_min", 0.25, 0, 1);
        coffreT7 = o.has("coffre_t7") ? o.get("coffre_t7").getAsString() : "t7_coffre_armes";
        List<String> l = new ArrayList<>();
        if (o.has("caisses_t6")) for (JsonElement e : o.getAsJsonArray("caisses_t6")) l.add(e.getAsString());
        caissesT6 = l.isEmpty() ? T6_DEFAUT : List.copyOf(l);
        PV.clear();
        if (o.has("vie_vehicules")) {
            JsonObject p = o.getAsJsonObject("vie_vehicules");
            for (Vehicule v : Vehicule.values()) if (p.has(v.nom)) PV.put(v, (int) nb(p, v.nom, v.pv, 50, 100_000));
        }
        Map<String, Taille> t = new LinkedHashMap<>();
        JsonObject ts = o.getAsJsonObject("tailles");
        for (String id : ts.keySet()) {
            try {
                JsonObject x = ts.getAsJsonObject(id);
                List<Vehicule> v = new ArrayList<>();
                for (JsonElement e : x.getAsJsonArray("vehicules")) v.add(Vehicule.valueOf(e.getAsString().toUpperCase(Locale.ROOT)));
                if (v.isEmpty() || v.size() > 5) throw new IllegalArgumentException("vehicules : 1 a 5");
                int smin = (int) nb(x, "soldats_min", 4, 1, 24);
                t.put(id, new Taille(id, (int) nb(x, "chance", 10, 0, 1000), (int) nb(x, "joueurs_min", 0, 0, 200), List.copyOf(v), smin, (int) nb(x, "soldats_max", smin, smin, 24),
                        (int) nb(x, "caisses_t6", 1, 0, 4), (int) nb(x, "caisses_t7", 0, 0, 1), nb(x, "chance_minigun", 0, 0, 1),
                        x.has("difficulte") ? x.get("difficulte").getAsString() : "normal", nb(x, "points", 1, 0, 20)));
            } catch (RuntimeException ex) {
                HeralizEvenements.LOG.warn("[evenements] convoi.json : taille « {} » ignoree : {}", id, ex.toString());
            }
        }
        if (t.isEmpty()) throw new IllegalArgumentException("aucune taille");
        TAILLES.clear();
        TAILLES.putAll(t);
    }

    private static JsonObject taille(int chance, int joueurs, String[] v, int s0, int s1, int t6, int t7, double minigun, String difficulte, double points) {
        JsonObject o = new JsonObject();
        o.addProperty("chance", chance);
        o.addProperty("joueurs_min", joueurs);
        JsonArray a = new JsonArray();
        for (String x : v) a.add(x);
        o.add("vehicules", a);
        o.addProperty("soldats_min", s0);
        o.addProperty("soldats_max", s1);
        o.addProperty("caisses_t6", t6);
        o.addProperty("caisses_t7", t7);
        o.addProperty("chance_minigun", minigun);
        o.addProperty("difficulte", difficulte);
        o.addProperty("points", points);
        return o;
    }

    private static JsonObject defaut() {
        JsonObject o = new JsonObject();
        o.addProperty("_aide", "Convoi militaire. tailles : chance (poids du tirage), joueurs_min (joueurs sur la carte pour que cette taille sorte), vehicules de l'avant a l'arriere"
                + " (quatre, camion, blinde), soldats (tireurs du toit compris), caisses posees au pied du camion a l'arret et fermees tant qu'un soldat est debout,"
                + " chance_minigun, difficulte (soldats.json), points (multiplie events.points.convoi de saison.json). etapes : arrets prevus en route."
                + " vie_vehicules : points de vie ; part_balle_blinde : part d'une balle comptee sur le blinde. Relu par /recharger evenements (convoi suivant).");
        o.addProperty("vitesse_blocs_s", 7.2);
        o.addProperty("vitesse_attaque_blocs_s", 10);
        o.addProperty("etapes_min", 2);
        o.addProperty("etapes_max", 3);
        o.addProperty("etape_min_s", 60);
        o.addProperty("etape_max_s", 110);
        o.addProperty("butin_minutes", 12);
        o.addProperty("combat_max_minutes", 15);
        o.addProperty("part_balle_blinde", 0.25);
        o.addProperty("explosif_multiplie", 3);
        o.addProperty("part_degats_min", 0.25);
        o.addProperty("coffre_t7", "t7_coffre_armes");
        JsonArray a = new JsonArray();
        T6_DEFAUT.forEach(a::add);
        o.add("caisses_t6", a);
        JsonObject p = new JsonObject();
        for (Vehicule v : Vehicule.values()) p.addProperty(v.nom, v.pv);
        o.add("vie_vehicules", p);
        JsonObject t = new JsonObject();
        t.add("patrouille", taille(50, 0, new String[]{"quatre", "camion"}, 4, 5, 1, 0, 0, "facile", 1));
        t.add("convoi", taille(35, 6, new String[]{"quatre", "camion", "quatre"}, 7, 8, 2, 0, 0.08, "aguerri", 2));
        t.add("blinde", taille(15, 10, new String[]{"quatre", "camion", "blinde"}, 10, 12, 1, 1, 0.25, "dur", 3));
        o.add("tailles", t);
        return o;
    }
}
