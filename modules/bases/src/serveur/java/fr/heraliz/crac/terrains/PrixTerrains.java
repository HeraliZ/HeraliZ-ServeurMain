package fr.heraliz.crac.terrains;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import fr.heraliz.crac.Crac;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.Map;

/**
 * Montants et règles des terrains de clan : {@code config/crac/terrains_prix.json}, écrit s'il manque, relu par
 * {@code /recharger terrains}. Une ligne absente ou illisible garde sa valeur par défaut ({@link Article}).
 */
public final class PrixTerrains {
    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().disableHtmlEscaping().create();

    /** {@code montant} -1 : pas en vente ; {@code maison} : niveau de maison qu'il faut. */
    public record Prix(long montant, int maison) {
        public boolean enVente() {
            return this.montant >= 0;
        }
    }

    /** Défense de départ d'un bâtiment et nombre de fusibles que tient son boîtier. */
    public record Defense(int base, int cases) {
    }

    private static final Map<String, Defense> DEFENSES_DEFAUT = Map.of("maison_1", new Defense(5, 9), "maison_2", new Defense(15, 27),
        "maison_3", new Defense(30, 42), "contour_grillage", new Defense(2, 3), "contour_tole", new Defense(5, 6),
        "contour_beton", new Defense(10, 9), "garage", new Defense(4, 6), "entrepot", new Defense(10, 15), "atelier", new Defense(5, 9),
        "fonderie", new Defense(3, 6));
    /** Réparer un fusible grillé (banque du clan). */
    private static final Map<Article, Long> REPARATIONS_DEFAUT = Map.of(Article.FUSIBLE_PETIT, 100L, Article.FUSIBLE_MOYEN, 500L,
        Article.FUSIBLE_GROS, 1_250L, Article.FUSIBLE_RARE, 5_000L);
    /** Règles du raid au décodeur ({@link RaidsTerrain}), durées en ms. {@code absenceFois} : défense × si le clan est absent depuis {@code absenceMs}. */
    public record Raid(long decodeurMs, double distance, long abandonMs, long ouvertMs, long reposMs, long absenceMs, int absenceFois, long serrureMs) {
    }

    /** Un lingot : {@code minerai} minerais, {@code secondes} de four. */
    public record Fusion(int minerai, int secondes) {
    }

    private static final Map<Fonte, Fusion> FUSIONS_DEFAUT = Map.of(Fonte.METAL, new Fusion(6, 60), Fonte.TITANE, new Fusion(3, 120));
    private static final Defense AUCUNE = new Defense(0, 0);

    private static volatile PrixTerrains actuel = new PrixTerrains(new JsonObject());

    private final Map<Article, Prix> prix = new EnumMap<>(Article.class);
    private final Map<String, Defense> defenses = new HashMap<>();
    private final Map<Article, Long> reparations = new EnumMap<>(Article.class);
    private final Map<Fonte, Fusion> fusions = new EnumMap<>(Fonte.class);
    public final Raid raid;
    /** Lingots au plus dans une file de la fonderie. */
    public final int lingotsParFile;
    /** Part du prix rendue à la revente d'un meuble. */
    public final int reventePourcent;
    /** Hérals pour passer sur un autre terrain avec tout son contenu. */
    public final long demenagement;
    public final int dependancesMax;
    /** Loyer pris dans la banque du clan (0 : éteint), toutes les {@code loyerHeures} heures ; terrain rendu après {@code loyerRetards} refus. */
    public final long loyer;
    public final int loyerHeures, loyerRetards;
    /** Vrai : les armes, sacs et armures ne vont que dans les étagères et armoires. */
    public final boolean grosEnEtagereSeulement;

    private PrixTerrains(JsonObject o) {
        JsonObject articles = objet(o, "articles");
        boolean fusiblesRegles = o.has("fusibles") && o.get("fusibles").isJsonObject();
        JsonObject fusibles = objet(o, "fusibles");
        for (Article a : Article.tous()) {
            if (a.genre == Article.Genre.FUSIBLE) {
                // prix facultatif : absent du fichier, ce fusible n'est pas en vente
                JsonObject l = objet(fusibles, a.id);
                long prix = !fusiblesRegles ? a.prix : l.has("prix") ? nombre(l, "prix", -1) : -1;
                this.prix.put(a, new Prix(prix, 0));
                this.reparations.put(a, nombre(l, "reparation", REPARATIONS_DEFAUT.get(a)));
                continue;
            }
            JsonObject l = objet(articles, a.id);
            this.prix.put(a, new Prix(nombre(l, "prix", a.prix), (int) Math.min(3, nombre(l, "maison", a.maison))));
        }
        JsonObject def = objet(o, "defense");
        DEFENSES_DEFAUT.forEach((nom, d) -> {
            JsonObject l = objet(def, nom);
            this.defenses.put(nom, new Defense((int) Math.min(1_000, nombre(l, "base", d.base())), (int) Math.min(64, nombre(l, "fusibles", d.cases()))));
        });
        this.reventePourcent = (int) Math.min(100, nombre(o, "revente_pourcent", 40));
        this.demenagement = nombre(o, "demenagement", 5_000);
        this.dependancesMax = (int) Math.min(2, nombre(o, "dependances_max", 2));
        JsonObject l = objet(o, "loyer");
        this.loyer = nombre(l, "montant", 0);
        this.loyerHeures = (int) Math.max(1, nombre(l, "heures", 24));
        this.loyerRetards = (int) Math.max(1, nombre(l, "retards", 3));
        JsonObject r = objet(o, "raid");
        this.raid = new Raid(1_000 * Math.max(1, nombre(r, "decodeur_secondes", 12)), Math.max(2, nombre(r, "distance", 6)), 60_000 * Math.max(1, nombre(r, "abandon_minutes", 5)),
            60_000 * Math.max(1, nombre(r, "ouvert_minutes", 7)), 60_000 * nombre(r, "repos_minutes", 120), 60_000 * nombre(r, "absence_minutes", 15),
            (int) Math.max(1, Math.min(10, nombre(r, "absence_fois", 2))), 1_000 * nombre(r, "passe_partout_secondes", 10));
        JsonObject f = objet(o, "fonderie");
        this.lingotsParFile = (int) Math.max(1, Math.min(64, nombre(f, "lingots_par_file", 10)));
        FUSIONS_DEFAUT.forEach((k, d) -> {
            JsonObject x = objet(f, k.lingot);
            this.fusions.put(k, new Fusion((int) Math.max(1, Math.min(64, nombre(x, "minerai", d.minerai()))), (int) Math.max(1, Math.min(86_400, nombre(x, "secondes", d.secondes())))));
        });
        this.grosEnEtagereSeulement = o.has("gros_objets_en_etagere_seulement") && o.get("gros_objets_en_etagere_seulement").isJsonPrimitive()
            && o.get("gros_objets_en_etagere_seulement").getAsBoolean();
    }

    private static JsonObject objet(JsonObject o, String cle) {
        JsonElement e = o.get(cle);
        return e != null && e.isJsonObject() ? e.getAsJsonObject() : new JsonObject();
    }

    /** Nombre positif, {@code defaut} s'il manque, n'est pas un nombre ou est négatif (un prix négatif donnerait des hérals). */
    private static long nombre(JsonObject o, String cle, long defaut) {
        try {
            JsonElement e = o.get(cle);
            long v = e == null ? defaut : e.getAsLong();
            return v < 0 ? defaut : v;
        } catch (RuntimeException ex) {
            Crac.LOGGER.warn("[CRac terrains] terrains_prix.json : « {} » illisible, valeur par défaut {}", cle, defaut);
            return defaut;
        }
    }

    public static PrixTerrains get() {
        return actuel;
    }

    public Prix prix(Article a) {
        return this.prix.get(a);
    }

    public Defense defense(String batiment) {
        return this.defenses.getOrDefault(batiment, AUCUNE);
    }

    public Fusion fusion(Fonte f) {
        return this.fusions.get(f);
    }

    public long reparation(Article fusible) {
        return this.reparations.getOrDefault(fusible, 0L);
    }

    /** Ce que rend la revente d'un meuble. */
    public long revente(Article a) {
        return Math.max(0, this.prix(a).montant()) * this.reventePourcent / 100;
    }

    /** Relit le fichier ; un fichier illisible garde les montants d'avant. Rend faux dans ce cas. */
    public static boolean charger(Path fichier) {
        try {
            if (!Files.exists(fichier)) {
                actuel = new PrixTerrains(new JsonObject());
                Files.createDirectories(fichier.getParent());
                Files.writeString(fichier, GSON.toJson(actuel.ecrire()), StandardCharsets.UTF_8);
                return true;
            }
            actuel = new PrixTerrains(JsonParser.parseString(Files.readString(fichier, StandardCharsets.UTF_8)).getAsJsonObject());
            return true;
        } catch (IOException | RuntimeException e) {
            Crac.LOGGER.error("[CRac terrains] {} illisible, montants d'avant gardés", fichier, e);
            return false;
        }
    }

    JsonObject ecrire() {
        JsonObject o = new JsonObject();
        o.addProperty("_aide", "Terrains de clan, montants en hérals. prix : payé en une fois ; maison : niveau de maison (1 à 3) qu'il faut. "
            + "maison_1 : le prix du premier terrain, maison comprise. defense : défense de départ du bâtiment et fusibles que tient son boîtier. "
            + "fusibles : prix absent = pas en vente (trouvé sur la carte) ; reparation : remettre en état un fusible grillé. "
            + "loyer.montant 0 : pas de loyer. "
            + "raid : un décodeur retire ses points en decodeur_secondes, à distance blocs du boîtier au plus ; sans décodeur pendant abandon_minutes, la défense remonte ; "
            + "forcé, un bâtiment reste ouvert ouvert_minutes, puis ne se force plus pendant repos_minutes ; défense multipliée par absence_fois quand aucun membre "
            + "du clan n'est connecté depuis absence_minutes. fonderie : minerai et secondes de four pour un lingot. Relu en jeu par /recharger terrains.");
        JsonObject articles = new JsonObject();
        JsonObject fusibles = new JsonObject();
        for (Article a : Article.tous()) {
            Prix p = this.prix(a);
            JsonObject l = new JsonObject();
            if (a.genre == Article.Genre.FUSIBLE) {
                if (p.enVente()) {
                    l.addProperty("prix", p.montant());
                }
                l.addProperty("reparation", this.reparation(a));
                fusibles.add(a.id, l);
                continue;
            }
            l.addProperty("prix", p.montant());
            l.addProperty("maison", p.maison());
            articles.add(a.id, l);
        }
        o.add("articles", articles);
        o.add("fusibles", fusibles);
        JsonObject def = new JsonObject();
        for (Article a : Article.tous()) {
            if (this.defenses.containsKey(a.id)) {
                JsonObject l = new JsonObject();
                l.addProperty("base", this.defense(a.id).base());
                l.addProperty("fusibles", this.defense(a.id).cases());
                def.add(a.id, l);
            }
        }
        o.add("defense", def);
        o.addProperty("revente_pourcent", this.reventePourcent);
        o.addProperty("demenagement", this.demenagement);
        o.addProperty("dependances_max", this.dependancesMax);
        o.addProperty("gros_objets_en_etagere_seulement", this.grosEnEtagereSeulement);
        JsonObject l = new JsonObject();
        l.addProperty("montant", this.loyer);
        l.addProperty("heures", this.loyerHeures);
        l.addProperty("retards", this.loyerRetards);
        o.add("loyer", l);
        JsonObject r = new JsonObject();
        r.addProperty("decodeur_secondes", this.raid.decodeurMs() / 1_000);
        r.addProperty("distance", (long) this.raid.distance());
        r.addProperty("abandon_minutes", this.raid.abandonMs() / 60_000);
        r.addProperty("ouvert_minutes", this.raid.ouvertMs() / 60_000);
        r.addProperty("repos_minutes", this.raid.reposMs() / 60_000);
        r.addProperty("absence_minutes", this.raid.absenceMs() / 60_000);
        r.addProperty("absence_fois", this.raid.absenceFois());
        r.addProperty("passe_partout_secondes", this.raid.serrureMs() / 1_000);
        o.add("raid", r);
        JsonObject f = new JsonObject();
        f.addProperty("lingots_par_file", this.lingotsParFile);
        for (Fonte k : Fonte.toutes()) {
            JsonObject x = new JsonObject();
            x.addProperty("minerai", this.fusion(k).minerai());
            x.addProperty("secondes", this.fusion(k).secondes());
            f.add(k.lingot, x);
        }
        o.add("fonderie", f);
        return o;
    }

    /** Essais automatiques : montants lus d'un objet JSON. */
    public static void fixer(JsonObject o) {
        actuel = new PrixTerrains(o);
    }
}
