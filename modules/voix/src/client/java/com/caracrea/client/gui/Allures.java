package com.caracrea.client.gui;

import com.caracrea.character.Appearance;
import com.caracrea.character.Catalog;
import com.caracrea.character.Trait;

import java.util.Random;

/**
 * « Au hasard » dans le créateur : toujours un personnage crédible et bien habillé. Les tenues sont composées à la main (un
 * haut, un bas et des chaussures qui vont ensemble), les cheveux et les yeux vont avec le teint, les réglages du visage
 * restent près du milieu.
 *
 * <p>Rien à voir avec {@link com.caracrea.character.AppearanceRandomizer}, qui donne son apparence à un joueur qui n'a pas
 * encore choisi : le serveur et tous les joueurs doivent y trouver la même, il ne change jamais.
 */
final class Allures {
    private Allures() {
    }

    /** Haut (modèle, couleur, couleur secondaire), bas (modèle, couleur), chaussures (modèle, couleur). */
    private static final String[][] TENUES = {
            {"hoodie", "olive", "black", "jeans", "charcoal", "sneakers", "white"},
            {"hoodie", "charcoal", "black", "joggers", "grey", "sneakers", "white"},
            {"hoodie", "black", "grey", "jeans", "denim", "sneakers", "red"},
            {"hoodie", "burgundy", "black", "jeans", "charcoal", "sneakers", "black"},
            {"flannel", "red", "black", "jeans", "denim", "boots", "brown"},
            {"flannel", "forest", "black", "cargo", "brown", "hiking_boots", "brown"},
            {"flannel", "navy", "light_grey", "jeans", "charcoal", "boots", "brown"},
            {"flannel", "mustard", "charcoal", "jeans", "navy", "boots", "brown"},
            {"henley", "olive", "black", "jeans", "denim", "boots", "brown"},
            {"henley", "cream", "brown", "jeans", "navy", "boots", "brown"},
            {"henley", "charcoal", "black", "cargo", "khaki", "hiking_boots", "brown"},
            {"jacket", "brown", "light_grey", "ripped_jeans", "charcoal", "boots", "black"},
            {"jacket", "navy", "white", "jeans", "denim", "sneakers", "white"},
            {"jacket", "olive", "black", "cargo", "black", "combat_boots", "black"},
            {"jacket", "charcoal", "red", "jeans", "black", "combat_boots", "black"},
            {"jacket", "khaki", "white", "jeans", "navy", "hiking_boots", "brown"},
            {"camo", "olive", "brown", "camo", "olive", "combat_boots", "black"},
            {"camo", "khaki", "brown", "cargo", "khaki", "combat_boots", "brown"},
            {"camo", "forest", "black", "cargo", "olive", "combat_boots", "black"},
            {"sweater", "burgundy", "black", "trousers", "charcoal", "dress_shoes", "brown"},
            {"sweater", "cream", "brown", "jeans", "navy", "boots", "brown"},
            {"sweater", "forest", "black", "cargo", "brown", "hiking_boots", "brown"},
            {"long_sleeve", "forest", "black", "cargo", "khaki", "hiking_boots", "brown"},
            {"long_sleeve", "charcoal", "black", "cargo", "olive", "combat_boots", "black"},
            {"long_sleeve", "burgundy", "black", "jeans", "charcoal", "boots", "black"},
            {"tshirt", "white", "black", "jeans", "denim", "sneakers", "white"},
            {"tshirt", "black", "white", "cargo", "olive", "combat_boots", "black"},
            {"tshirt", "olive", "black", "jeans", "charcoal", "boots", "brown"},
            {"tshirt", "grey", "black", "camo", "olive", "combat_boots", "black"},
            {"vneck", "white", "black", "jeans", "navy", "sneakers", "black"},
            {"vneck", "navy", "white", "cargo", "khaki", "sneakers", "white"},
            {"striped", "navy", "white", "jeans", "light_blue", "sneakers", "navy"},
            {"striped", "charcoal", "light_grey", "jeans", "black", "sneakers", "white"},
            {"polo", "cream", "brown", "shorts", "khaki", "sandals", "brown"},
            {"polo", "forest", "white", "jeans", "navy", "sneakers", "white"},
            {"dress_shirt", "light_blue", "white", "trousers", "navy", "dress_shoes", "black"},
            {"dress_shirt", "white", "black", "trousers", "charcoal", "dress_shoes", "brown"},
            {"tank_top", "grey", "black", "cargo", "olive", "combat_boots", "black"},
            {"tank_top", "white", "black", "track", "black", "sneakers", "white"},
    };

    /** Couleurs de cheveux naturelles, des plus sombres aux plus claires, puis les gris. */
    private static final String[] CHEVEUX = {"black", "soft_black", "dark_brown", "brown", "chestnut", "light_brown", "dark_blonde", "blonde", "auburn", "ginger",
            "strawberry", "grey"};
    /** Leur poids pour une peau claire, mate, foncée. */
    private static final int[][] CHEVEUX_POIDS = {
            {3, 4, 6, 7, 7, 6, 5, 4, 3, 3, 2, 2},
            {6, 7, 8, 6, 4, 2, 1, 0, 1, 0, 0, 2},
            {10, 8, 6, 2, 0, 0, 0, 0, 0, 0, 0, 2}};
    private static final String[] YEUX = {"dark_brown", "brown", "amber", "hazel", "green", "blue_grey", "blue", "light_blue", "grey", "black"};
    private static final int[][] YEUX_POIDS = {
            {3, 5, 1, 4, 5, 4, 6, 4, 3, 0},
            {6, 7, 3, 4, 2, 1, 1, 0, 1, 2},
            {8, 6, 2, 1, 0, 0, 0, 0, 0, 4}};

    /** Un personnage entier ; ses cicatrices restent où le joueur les a posées. */
    static Appearance tout(Random r, Appearance a) {
        a = corps(r, a);
        a = visage(r, a);
        a = yeux(r, a);
        a = cheveux(r, a);
        String[] t = TENUES[r.nextInt(TENUES.length)];
        a = chaussures(bas(haut(a, t), t), t);
        return a.with(Trait.MARKS, marques(r, a)).with(Trait.WEAR, 0);
    }

    static Appearance corps(Random r, Appearance a) {
        return a.with(Trait.SKIN_TONE, r.nextInt(Catalog.count(Trait.SKIN_TONE)));
    }

    static Appearance visage(Random r, Appearance a) {
        a = choix(a, Trait.NOSE_STYLE, tirer(r, 3, 4, 2, 3), "small", "medium", "wide", "pointed");
        a = choix(a, Trait.MOUTH_STYLE, tirer(r, 6, 2, 2, 3), "neutral", "full", "thin", "smile");
        a = choix(a, Trait.BROW_STYLE, tirer(r, 7, 5, 1, 2, 3, 2), "natural", "thick", "thin", "arched", "straight", "angled");
        a = choix(a, Trait.FACIAL_HAIR, tirer(r, 7, 6, 1, 1, 1, 4, 2), "none", "stubble", "mustache", "goatee", "chinstrap", "short_beard", "full_beard");
        return a.with(Trait.MOUTH_WIDTH, milieu(r)).with(Trait.LIP_COLOR, 0);
    }

    static Appearance yeux(Random r, Appearance a) {
        a = choix(a, Trait.EYE_SHAPE, tirer(r, 3, 5, 2, 3, 2, 2), "round", "almond", "narrow", "hooded", "upturned", "downturned");
        a = choix(a, Trait.EYE_COLOR, tirer(r, YEUX_POIDS[peau(a)]), YEUX);
        return a.with(Trait.EYE_SIZE, milieu(r)).with(Trait.EYE_SPACING, milieu(r)).with(Trait.EYE_HEIGHT, milieu(r)).with(Trait.IRIS_SIZE, milieu(r));
    }

    static Appearance cheveux(Random r, Appearance a) {
        boolean fonce = peau(a) == 2;
        a = choix(a, Trait.HAIR_STYLE, fonce ? tirer(r, 1, 5, 2, 1, 1, 0, 0, 1, 4, 4, 4, 4, 0) : tirer(r, 1, 3, 4, 6, 5, 4, 3, 4, 4, 3, 0, 1, 2),
                "bald", "buzz", "crew", "short_messy", "side_part", "quiff", "slicked_back", "undercut", "fade", "curly_short", "afro", "dreads", "shoulder_length");
        return choix(a, Trait.HAIR_COLOR, tirer(r, CHEVEUX_POIDS[peau(a)]), CHEVEUX);
    }

    static Appearance haut(Random r, Appearance a) {
        return haut(a, TENUES[r.nextInt(TENUES.length)]);
    }

    static Appearance bas(Random r, Appearance a) {
        return bas(a, TENUES[r.nextInt(TENUES.length)]);
    }

    static Appearance chaussures(Random r, Appearance a) {
        return chaussures(a, TENUES[r.nextInt(TENUES.length)]);
    }

    /** Taches de rousseur, grain de beauté, vêtements plus ou moins usés : jamais de sang. */
    static Appearance details(Random r, Appearance a) {
        return a.with(Trait.MARKS, marques(r, a)).with(Trait.WEAR, tirer(r, 4, 3, 2));
    }

    private static int marques(Random r, Appearance a) {
        String cheveux = Catalog.optionId(a, Trait.HAIR_COLOR);
        boolean roux = cheveux.equals("ginger") || cheveux.equals("strawberry") || cheveux.equals("auburn");
        int m = peau(a) == 0 && r.nextInt(roux ? 2 : 10) == 0 ? Catalog.MARK_FRECKLES : 0;
        return r.nextInt(9) == 0 ? m | Catalog.MARK_MOLE : m;
    }

    private static Appearance haut(Appearance a, String[] t) {
        return choix(choix(choix(a, Trait.SHIRT_STYLE, 0, t[0]), Trait.SHIRT_COLOR, 0, t[1]), Trait.SHIRT_COLOR2, 0, t[2]);
    }

    private static Appearance bas(Appearance a, String[] t) {
        return choix(choix(a, Trait.PANTS_STYLE, 0, t[3]), Trait.PANTS_COLOR, 0, t[4]);
    }

    private static Appearance chaussures(Appearance a, String[] t) {
        return choix(choix(a, Trait.SHOES_STYLE, 0, t[5]), Trait.SHOES_COLOR, 0, t[6]);
    }

    /** 0 : peau claire, 1 : mate, 2 : foncée. */
    private static int peau(Appearance a) {
        int teint = a.get(Trait.SKIN_TONE);
        return teint < 5 ? 0 : teint < 8 ? 1 : 2;
    }

    /** Un réglage du visage : le milieu le plus souvent, jamais un bout. */
    private static int milieu(Random r) {
        return 1 + tirer(r, 1, 3, 1);
    }

    /** Le {@code n}-ième des choix nommés. */
    private static Appearance choix(Appearance a, Trait trait, int n, String... ids) {
        for (int i = 0; i < Catalog.count(trait); i++) {
            if (Catalog.id(trait, i).equals(ids[n])) {
                return a.with(trait, i);
            }
        }
        return a;
    }

    private static int tirer(Random r, int... poids) {
        int total = 0;
        for (int p : poids) {
            total += p;
        }
        int n = r.nextInt(total);
        for (int i = 0; i < poids.length; i++) {
            n -= poids[i];
            if (n < 0) {
                return i;
            }
        }
        return poids.length - 1;
    }
}
