package fr.heralisz.utils.ambiance;

import net.minecraftforge.common.ForgeConfigSpec;

/**
 * Réglages client de l'ambiance (config/heralisz_utils-ambiance.toml). Les nuits sombres, le ciel et le brouillard ne
 * se désactivent pas (même nuit pour tous les joueurs) ; seul le filtre d'image, purement esthétique, peut être coupé
 * sur un PC très faible.
 */
public final class AmbianceConfig {
    public static final ForgeConfigSpec SPEC;
    private static final ForgeConfigSpec.BooleanValue FILTRE;
    private static final ForgeConfigSpec.BooleanValue FILANTES;
    private static final ForgeConfigSpec.BooleanValue ARBRES;
    private static final ForgeConfigSpec.BooleanValue FACES, COULEURS, VENT, EAU, CIEL, PLEINES, CACHES;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.comment("Ambiance de la map HeraliZ (côté client)").push("ambiance");
        FILTRE = b.comment("Filtre d'image : étalonnage des couleurs, vignette et grain de pellicule (coût très faible).",
                        "Le désactiver ne rend pas les nuits plus claires : seul l'aspect « film » disparaît.")
                .define("filtre_image", true);
        FILANTES = b.comment("Étoiles filantes les nuits dégagées.").define("etoiles_filantes", true);
        ARBRES = b.comment("Nouveaux arbres : vraies branches et feuilles ajourées (false : cubes de feuilles d'avant). En jeu : /arbres nouveaux ou /arbres anciens.")
                .define("nouveaux_arbres", true);
        FACES = b.comment("Murs éclairés selon l'heure : dorés du côté du soleil, un peu plus froids de l'autre. En jeu : /lumiere faces oui ou non.")
                .define("faces_selon_heure", true);
        COULEURS = b.comment("Couleurs un peu plus franches le jour (terrain, joueurs, zombies). En jeu : /lumiere couleurs oui ou non.").define("couleurs_franches", true);
        VENT = b.comment("Vent dans les feuillages et les herbes. En jeu : /lumiere vent oui ou non.").define("vent_feuillages", true);
        EAU = b.comment("Eau vivante : reflet du ciel, profondeur, écume au bord. En jeu : /lumiere eau oui ou non.").define("eau_vivante", true);
        CIEL = b.comment("Lever et coucher du soleil aux couleurs franches. En jeu : /lumiere ciel oui ou non.").define("ciel_du_soir", true);
        PLEINES = b.comment("Faces sans trou des arbres et des meubles dessinées avec le terrain plein : même image, moins de travail. En jeu : /lumiere pleines oui ou non.").define("faces_pleines", true);
        CACHES = b.comment("Morceaux de carte entièrement cachés derrière des murs pleins laissés de côté : même image, moins de travail en ville. En jeu : /lumiere caches oui ou non.").define("morceaux_caches", true);
        b.pop();
        SPEC = b.build();
    }

    private AmbianceConfig() {}

    public static boolean filtre() {
        try {
            return FILTRE.get();
        } catch (IllegalStateException e) {                         // configuration pas encore chargée
            return true;
        }
    }

    public static boolean filantes() {
        try {
            return FILANTES.get();
        } catch (IllegalStateException e) {
            return true;
        }
    }

    public static boolean arbresNouveaux() {
        try {
            return ARBRES.get();
        } catch (IllegalStateException e) {
            return true;
        }
    }

    /** Choix du joueur (/arbres), gardé d'une partie à l'autre. */
    public static void arbresNouveaux(boolean oui) {
        ARBRES.set(oui);
        ARBRES.save();
    }

    private static boolean lire(ForgeConfigSpec.BooleanValue v) {
        try {
            return v.get();
        } catch (IllegalStateException e) {
            return true;
        }
    }

    public static boolean faces() {
        return lire(FACES);
    }

    public static boolean couleurs() {
        return lire(COULEURS);
    }

    public static boolean vent() {
        return lire(VENT);
    }

    public static boolean eau() {
        return lire(EAU);
    }

    public static boolean ciel() {
        return lire(CIEL);
    }

    public static boolean pleines() {
        return lire(PLEINES);
    }

    public static boolean caches() {
        return lire(CACHES);
    }

    /** Choix du joueur (/lumiere), gardé d'une partie à l'autre ; quoi : faces, couleurs, vent, eau, ciel, pleines, caches ou tout. */
    public static void lumiere(String quoi, boolean oui) {
        if (quoi.equals("faces") || quoi.equals("tout")) FACES.set(oui);
        if (quoi.equals("couleurs") || quoi.equals("tout")) COULEURS.set(oui);
        if (quoi.equals("vent") || quoi.equals("tout")) VENT.set(oui);
        if (quoi.equals("eau") || quoi.equals("tout")) EAU.set(oui);
        if (quoi.equals("ciel") || quoi.equals("tout")) CIEL.set(oui);
        if (quoi.equals("pleines") || quoi.equals("tout")) PLEINES.set(oui);
        if (quoi.equals("caches") || quoi.equals("tout")) CACHES.set(oui);
        SPEC.save();
    }
}
