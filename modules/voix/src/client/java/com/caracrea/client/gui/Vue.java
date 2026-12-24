package com.caracrea.client.gui;

import com.caracrea.character.Trait;
import com.caracrea.paint.Portrait.Cadre;
import com.caracrea.paint.SkinPainter.Zone;

/**
 * Les choix montrés en images dans le créateur : quelle partie du personnage, sous quel angle, combien de cases par ligne
 * et leur hauteur (en points du canevas). La vignette est le personnage du joueur avec ce choix-là : elle montre aussi son
 * teint, sa couleur de cheveux ou de tissu ({@link #comptent} dit lesquels, pour ne refaire que les vignettes qui changent).
 */
enum Vue {
    NEZ(Trait.NOSE_STYLE, Zone.TETE, 4, 30, new Cadre(-14, 2, 0.95F, -2.75F, 2.8F)),
    BOUCHE(Trait.MOUTH_STYLE, Zone.TETE, 5, 24, new Cadre(-6, 0, 0.4F, -1.75F, 3.2F)),
    SOURCILS(Trait.BROW_STYLE, Zone.TETE, 6, 22, new Cadre(-4, 0, -1.7F, -4.7F, 3.0F)),
    BARBE(Trait.FACIAL_HAIR, Zone.TETE, 4, 38, new Cadre(-20, 2, 0.7F, -2.6F, 7.4F)),
    YEUX(Trait.EYE_SHAPE, Zone.TETE, 3, 28, new Cadre(-6, 0, 0.4F, -4.2F, 3.0F)),
    COIFFURE(Trait.HAIR_STYLE, Zone.TETE, 5, 46, new Cadre(-30, 9, 0.0F, -4.2F, 14.6F)),
    HAUT(Trait.SHIRT_STYLE, Zone.HAUT, 5, 44, new Cadre(-22, 5, 0.0F, 5.6F, 19.6F)),
    BAS(Trait.PANTS_STYLE, Zone.BAS, 5, 46, new Cadre(-28, 5, 0.0F, 16.9F, 15.2F)),
    CHAUSSURES(Trait.SHOES_STYLE, Zone.BAS, 4, 32, new Cadre(-38, 16, 0.0F, 21.3F, 8.2F)),
    USURE(Trait.WEAR, null, 4, 44, new Cadre(-26, 6, 0.0F, 9.4F, 17.0F));

    static final Vue[] TOUTES = values();

    /** Traits du visage ; avec la coiffure ; du haut, du bas et des chaussures. */
    private static final Trait[] VISAGE = {Trait.SKIN_TONE, Trait.EYE_SHAPE, Trait.EYE_COLOR, Trait.EYE_SIZE, Trait.EYE_SPACING, Trait.EYE_HEIGHT,
            Trait.IRIS_SIZE, Trait.BROW_STYLE, Trait.NOSE_STYLE, Trait.MOUTH_STYLE, Trait.MOUTH_WIDTH, Trait.LIP_COLOR, Trait.HAIR_COLOR,
            Trait.FACIAL_HAIR, Trait.MARKS};
    private static final Trait[] TETE = {Trait.HAIR_STYLE, Trait.SKIN_TONE, Trait.EYE_SHAPE, Trait.EYE_COLOR, Trait.EYE_SIZE, Trait.EYE_SPACING,
            Trait.EYE_HEIGHT, Trait.IRIS_SIZE, Trait.BROW_STYLE, Trait.NOSE_STYLE, Trait.MOUTH_STYLE, Trait.MOUTH_WIDTH, Trait.LIP_COLOR,
            Trait.HAIR_COLOR, Trait.FACIAL_HAIR, Trait.MARKS};
    private static final Trait[] CORPS = {Trait.SKIN_TONE, Trait.SHIRT_STYLE, Trait.SHIRT_COLOR, Trait.SHIRT_COLOR2, Trait.PANTS_STYLE,
            Trait.PANTS_COLOR, Trait.SHOES_STYLE, Trait.SHOES_COLOR, Trait.MARKS, Trait.WEAR};

    final Trait trait;
    /** Zone de l'atlas que le choix repeint ; null : tout le corps. */
    final Zone zone;
    final int colonnes;
    /** Hauteur d'une case, en points du canevas. */
    final int hauteur;
    final Cadre cadre;

    Vue(Trait trait, Zone zone, int colonnes, int hauteur, Cadre cadre) {
        this.trait = trait;
        this.zone = zone;
        this.colonnes = colonnes;
        this.hauteur = hauteur;
        this.cadre = cadre;
    }

    /** La vue d'un choix, ou null quand il se choisit par couleurs ou par mots. */
    static Vue de(Trait trait) {
        for (Vue v : TOUTES) {
            if (v.trait == trait) {
                return v;
            }
        }
        return null;
    }

    /** Le visage se montre sans la frange, qui cacherait les sourcils qu'on veut comparer. */
    boolean sansFrange() {
        return this == NEZ || this == BOUCHE || this == SOURCILS || this == YEUX;
    }

    /** Le nez et la bouche se montrent sans la barbe. */
    boolean sansBarbe() {
        return this == NEZ || this == BOUCHE;
    }

    /** Ce qui change l'image, en plus du choix lui-même. */
    Trait[] comptent() {
        return zone != Zone.TETE ? CORPS : sansFrange() ? VISAGE : TETE;
    }
}
