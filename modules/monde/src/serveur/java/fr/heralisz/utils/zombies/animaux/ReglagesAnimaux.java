package fr.heralisz.utils.zombies.animaux;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import fr.heralisz.utils.HeraliszUtils;
import net.minecraft.util.RandomSource;
import net.minecraftforge.fml.loading.FMLPaths;

import javax.annotation.Nullable;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Réglages des animaux zombies (28/12) : {@code config/heraliz_zombies/animaux.json}, relu quand il change, sans redémarrer. Vie, vitesse,
 * dégâts et caractère de chaque espèce, part d'animaux et espèces de chaque lieu, plafonds, seuils du démembrement. Sans fichier : les
 * valeurs ci-dessous (les mêmes que celles du fichier livré). {@code "actif": false} : plus aucun animal n'apparaît et ceux du peuplement
 * sont retirés (retour en arrière sans nouvelle version).
 */
public final class ReglagesAnimaux {
    private ReglagesAnimaux() {
    }

    /** Meute : attaque à vue ; charge : seulement si on l'approche ou le blesse ; paisible : erre, fuit mal, mord au contact. */
    public enum Caractere {
        MEUTE, CHARGE, PAISIBLE
    }

    public record Fiche(Caractere caractere, double vie, double vitesse, double degats, double vue, int meute) {
    }

    public record Lieu(double part, Espece[] especes) {
    }

    public record Reglages(boolean actif, int maxCarte, int maxAutour, double autourRayon, double approche, double reveil, double teteOs, double patteOs,
                           double pattePartie, Map<Espece, Fiche> especes, Map<String, Lieu> lieux) {
    }

    private static volatile Reglages reglages = defaut();
    private static long date = -1;

    private static Path fichier() {
        return FMLPaths.CONFIGDIR.get().resolve("heraliz_zombies").resolve("animaux.json");
    }

    private static Reglages defaut() {
        Map<Espece, Fiche> e = new EnumMap<>(Espece.class);
        e.put(Espece.CHIEN, new Fiche(Caractere.MEUTE, 14, 0.36, 3, 24, 3));
        e.put(Espece.LOUP, new Fiche(Caractere.MEUTE, 18, 0.38, 4, 28, 3));
        e.put(Espece.SANGLIER, new Fiche(Caractere.MEUTE, 24, 0.34, 5, 20, 1));
        e.put(Espece.CERF, new Fiche(Caractere.CHARGE, 28, 0.32, 6, 20, 1));
        e.put(Espece.BOUC, new Fiche(Caractere.CHARGE, 20, 0.30, 4, 20, 1));
        e.put(Espece.VACHE, new Fiche(Caractere.CHARGE, 40, 0.24, 6, 20, 1));
        e.put(Espece.CHEVRE, new Fiche(Caractere.PAISIBLE, 12, 0.22, 2, 16, 1));
        e.put(Espece.MOUTON, new Fiche(Caractere.PAISIBLE, 14, 0.20, 2, 16, 2));
        e.put(Espece.GAZELLE, new Fiche(Caractere.PAISIBLE, 12, 0.28, 2, 16, 2));
        Map<String, Lieu> l = new HashMap<>();
        l.put("foret", new Lieu(0.22, new Espece[]{Espece.CERF, Espece.SANGLIER, Espece.LOUP, Espece.LOUP, Espece.CHEVRE, Espece.MOUTON}));
        l.put("campagne", new Lieu(0.18, new Espece[]{Espece.CERF, Espece.SANGLIER, Espece.LOUP, Espece.CHEVRE, Espece.MOUTON, Espece.MOUTON, Espece.VACHE, Espece.BOUC}));
        l.put("desert", new Lieu(0.20, new Espece[]{Espece.GAZELLE}));
        l.put("village", new Lieu(0.20, new Espece[]{Espece.VACHE, Espece.BOUC, Espece.MOUTON}));
        l.put("ville", new Lieu(0.06, new Espece[]{Espece.CHIEN}));
        l.put("cote", new Lieu(0.05, new Espece[]{Espece.CHIEN, Espece.CHEVRE}));
        return new Reglages(true, 40, 5, 48, 6, 48, 1, 1, 3, e, Map.copyOf(l));
    }

    /** Relit le fichier s'il a changé (appelé toutes les 10 s par le peuplement des animaux). Vrai si les réglages ont changé. */
    public static boolean relire() {
        Path f = fichier();
        long d = fr.heralisz.utils.serveur.DatesFichiers.date(f);
        if (d == date) return false;
        date = d;
        Reglages base = defaut();
        if (d == 0) {
            reglages = base;
            return true;
        }
        try (Reader in = Files.newBufferedReader(f, StandardCharsets.UTF_8)) {
            JsonObject o = JsonParser.parseReader(in).getAsJsonObject();
            Map<Espece, Fiche> especes = new EnumMap<>(base.especes);
            if (o.has("especes")) {
                for (var e : o.getAsJsonObject("especes").entrySet()) {
                    Espece esp = Espece.parNom(e.getKey());
                    if (esp == null) {
                        HeraliszUtils.LOG.warn("[zombies] animaux.json : espèce inconnue « {} »", e.getKey());
                        continue;
                    }
                    JsonObject v = e.getValue().getAsJsonObject();
                    Fiche b = base.especes.get(esp);
                    Caractere c = b.caractere;
                    if (v.has("caractere")) {
                        try {
                            c = Caractere.valueOf(v.get("caractere").getAsString().toUpperCase(Locale.ROOT));
                        } catch (IllegalArgumentException ex) {
                            HeraliszUtils.LOG.warn("[zombies] animaux.json : caractère inconnu « {} » ({}) : meute, charge ou paisible", v.get("caractere").getAsString(), e.getKey());
                        }
                    }
                    especes.put(esp, new Fiche(c, borne(v, "vie", b.vie, 1, 500), borne(v, "vitesse", b.vitesse, 0.05, 0.6), borne(v, "degats", b.degats, 0, 40),
                            borne(v, "vue", b.vue, 4, 48), (int) borne(v, "meute", b.meute, 1, 6)));
                }
            }
            Map<String, Lieu> lieux = new HashMap<>(base.lieux);
            if (o.has("lieux")) {
                lieux.clear();
                for (var e : o.getAsJsonObject("lieux").entrySet()) {
                    JsonObject v = e.getValue().getAsJsonObject();
                    List<Espece> l = new ArrayList<>();
                    if (v.has("especes")) {
                        for (JsonElement el : v.getAsJsonArray("especes")) {
                            Espece esp = Espece.parNom(el.getAsString());
                            if (esp != null) l.add(esp);
                            else HeraliszUtils.LOG.warn("[zombies] animaux.json : espèce inconnue « {} » (lieu {})", el.getAsString(), e.getKey());
                        }
                    }
                    if (!l.isEmpty()) lieux.put(e.getKey().toLowerCase(Locale.ROOT), new Lieu(borne(v, "part", 0, 0, 1), l.toArray(new Espece[0])));
                }
            }
            JsonObject dm = o.has("demembrement") ? o.getAsJsonObject("demembrement") : new JsonObject();
            reglages = new Reglages(!o.has("actif") || o.get("actif").getAsBoolean(), (int) borne(o, "max_carte", base.maxCarte, 0, 400),
                    (int) borne(o, "max_autour", base.maxAutour, 0, 50), borne(o, "autour_rayon", base.autourRayon, 8, 128), borne(o, "approche", base.approche, 1, 32),
                    borne(o, "reveil", base.reveil, 16, 128), borne(dm, "tete_os", base.teteOs, 0.1, 100), borne(dm, "patte_os", base.patteOs, 0.1, 100),
                    borne(dm, "patte_partie", base.pattePartie, 0.1, 100), especes, Map.copyOf(lieux));
            HeraliszUtils.LOG.info("[zombies] animaux.json : {} lieux, animaux {}", lieux.size(), reglages.actif ? "actifs" : "coupes");
        } catch (Exception ex) {
            HeraliszUtils.LOG.error("[zombies] {} illisible : réglages d'avant gardés", f, ex);
        }
        return true;
    }

    private static double borne(JsonObject o, String cle, double defaut, double min, double max) {
        return o.has(cle) ? Math.max(min, Math.min(max, o.get(cle).getAsDouble())) : defaut;
    }

    public static Reglages lus() {
        return reglages;
    }

    public static Fiche fiche(Espece e) {
        return reglages.especes.get(e);
    }

    /** Une espèce de ce lieu si le tirage tombe dans sa part d'animaux, sinon null (un zombie apparaît). */
    @Nullable
    public static Espece tirer(String lieu, RandomSource rnd) {
        Reglages r = reglages;
        Lieu l = r.lieux.get(lieu);
        if (!r.actif || l == null || l.especes.length == 0 || rnd.nextDouble() >= l.part) return null;
        return l.especes[rnd.nextInt(l.especes.length)];
    }
}
