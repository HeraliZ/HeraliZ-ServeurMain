package fr.heraliz.loot;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Pattern;
import javax.annotation.Nullable;

/**
 * Contenu logique des meubles (24/12, demande du propriétaire) : un frigo donne surtout de la nourriture, une armoire à
 * fusils des armes, une étagère de garage des composants et de l'essence… Le niveau ne change pas (t2 reste t2) : seules les parts des
 * sortes d'objets (« _cat » des tables t1 à t6) sont multipliées selon le nom du conteneur.
 * <ul>
 * <li>Règles : {@code config/heraliz_loot/themes.json}, écrites par {@code outils/loot_themes.py}, relues avec les tables
 * ({@code /recharger loot}). Sans ce fichier, le loot est celui d'avant.</li>
 * <li>« themes » : le premier dont « noms » (expression régulière, nom sans son niveau) convient ; « parts » : sorte ->
 * multiplicateur (« * » : les sortes non citées, 1 par défaut).</li>
 * <li>« reste » : multiplicateurs par niveau des conteneurs sans thème, calculés pour que l'île entière donne autant de
 * chaque sorte d'objet qu'avant : l'économie ne bouge pas.</li>
 * </ul>
 * Une table par thème et par niveau, faite au premier conteneur qui en a besoin puis gardée (une soixantaine en tout) :
 * un tirage coûte autant qu'avant. Fil du serveur seulement, comme les tables.
 */
final class ThemesLoot {
    private ThemesLoot() {
    }

    private record Theme(String id, Pattern noms, Map<String, Double> parts) {
    }

    private static final List<Theme> THEMES = new ArrayList<>();
    /** Table de base (t1 à t6) -> multiplicateurs des conteneurs sans thème. */
    private static final Map<String, Map<String, Double>> RESTE = new HashMap<>();
    /** « table/thème » -> table aux parts changées. */
    private static final Map<String, TablesCoffres.Table> DERIVEES = new HashMap<>();
    /** Nom du conteneur -> clé de sa table dans DERIVEES. */
    private static final Map<String, String> CLES = new HashMap<>();

    /** Relit les règles (appelé après les tables). Un fichier absent ou illisible : aucun thème. */
    static void charger() {
        THEMES.clear();
        RESTE.clear();
        DERIVEES.clear();
        CLES.clear();
        Path f = TablesCoffres.dossierConfig().getParent().resolve("themes.json");
        if (!Files.isRegularFile(f)) return;
        try {
            JsonObject o = JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject();
            List<Theme> l = new ArrayList<>();
            for (JsonElement x : o.getAsJsonArray("themes")) {
                JsonObject t = x.getAsJsonObject();
                l.add(new Theme(t.get("id").getAsString(), Pattern.compile(t.get("noms").getAsString()), parts(t.getAsJsonObject("parts"))));
            }
            Map<String, Map<String, Double>> reste = new HashMap<>();
            if (o.has("reste")) {
                for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("reste").entrySet()) {
                    reste.put(e.getKey(), parts(e.getValue().getAsJsonObject()));
                }
            }
            THEMES.addAll(l);
            RESTE.putAll(reste);
            HeralizLoot.LOG.info("{} thème(s) de contenu des meubles", THEMES.size());
        } catch (Exception ex) {
            HeralizLoot.LOG.error("{} illisible : meubles sans thème (loot d'avant)", f, ex);
        }
    }

    private static Map<String, Double> parts(JsonObject o) {
        Map<String, Double> m = new HashMap<>();
        for (Map.Entry<String, JsonElement> e : o.entrySet()) m.put(e.getKey(), Math.max(0, Math.min(100, e.getValue().getAsDouble())));
        return m;
    }

    /**
     * Table d'un conteneur : {@code base} (celle de son niveau, {@code id} = t1 à t6) avec les parts de son thème, ou base
     * elle-même s'il n'y a rien à changer. {@code nom} : nom complet du conteneur (t2_refrigerateur).
     */
    static TablesCoffres.Table de(String nom, String id, TablesCoffres.Table base) {
        if (THEMES.isEmpty() || nom.equals(id)) return base;   // nom sans meuble (« t3 » : bagages du train) : table d'origine
        String cle = CLES.get(nom);
        if (cle == null) {
            Theme t = theme(nom.substring(Math.min(nom.length(), id.length() + 1)));
            cle = id + "/" + (t == null ? "" : t.id());
            CLES.put(nom, cle);
        }
        TablesCoffres.Table d = DERIVEES.get(cle);
        if (d == null) {
            String th = cle.substring(id.length() + 1);
            Map<String, Double> parts = th.isEmpty() ? RESTE.get(id) : null;
            for (Theme t : THEMES) if (t.id().equals(th)) parts = t.parts();
            d = parts == null || parts.isEmpty() ? base : deriver(base, parts);
            DERIVEES.put(cle, d);
        }
        return d;
    }

    @Nullable
    private static Theme theme(String nom) {
        for (Theme t : THEMES) if (t.noms().matcher(nom).matches()) return t;
        return null;
    }

    /** Mêmes objets, mêmes quantités, même poids total (la case vide garde sa chance) : seules les parts des sortes changent. */
    private static TablesCoffres.Table deriver(TablesCoffres.Table base, Map<String, Double> parts) {
        double autre = parts.getOrDefault("*", 1.0), avant = 0, apres = 0;
        int n = base.objets().size();
        double[] w = new double[n];
        for (int i = 0; i < n; i++) {
            TablesCoffres.Entree e = base.objets().get(i);
            if (e.cat() == null || e.cat().equals("vide")) {
                w[i] = -1;
                continue;
            }
            w[i] = e.poids() * parts.getOrDefault(e.cat(), autre);
            avant += e.poids();
            apres += w[i];
        }
        if (apres <= 0) return base;
        double k = avant / apres;
        List<TablesCoffres.Entree> l = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            TablesCoffres.Entree e = base.objets().get(i);
            l.add(w[i] < 0 ? e : e.poids((int) Math.min(Integer.MAX_VALUE, Math.round(w[i] * k))));
        }
        return new TablesCoffres.Table(base.min(), base.max(), base.niveaux(), l, base.poidsCases(), new LootBeta.Cache());
    }
}
