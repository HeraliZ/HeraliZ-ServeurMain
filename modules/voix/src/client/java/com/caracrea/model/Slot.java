package com.caracrea.model;

/**
 * Où chaque morceau du corps 3D se trouve dans son atlas ({@link #TEXTURE} carreaux de côté, 4 points par carreau, soit
 * 512 x 512 points comme avant). Tout est peint à 8 points par unité du modèle (échelle de texture 0,5), comme la tête :
 * la moitié de l'atlas était vide, le corps y tient maintenant en haute définition sans un octet de plus.
 *
 * <p>Le torse et les jambes sont dépliés comme sur un skin de Minecraft ; les boîtes d'un même membre se partagent les
 * lignes de ce dépliage. Les morceaux jamais vus ensemble partagent une place (capuche et cols, coiffures).
 */
public enum Slot {
    /** La tête, toujours au coin haut gauche (visages animés). */
    HEAD(0, 0, 64, 32, 0.5F),
    LEG_RIGHT(64, 0, 32, 32, 0.5F),
    LEG_LEFT(96, 0, 32, 32, 0.5F),
    /** Bras : le haut (avec la manche), puis l'avant-bras et la main dessous. */
    ARM_RIGHT(0, 32, 32, 42, 0.5F),
    ARM_LEFT(32, 32, 32, 42, 0.5F),
    TORSO(64, 32, 48, 32, 0.5F),
    SOLE_RIGHT(112, 32, 16, 5, 1),
    SOLE_LEFT(112, 37, 16, 5, 1),
    /** Capuche, ou les deux pans d'un col. */
    HOOD(64, 64, 34, 10, 0.5F),
    POCKET(98, 64, 24, 8, 0.5F),
    BELT(0, 74, 50, 12, 0.5F),
    FOOT_RIGHT(50, 74, 36, 12, 0.5F),
    FOOT_LEFT(86, 74, 36, 12, 0.5F),
    /** Les cheveux : chaque coiffure y range ses propres boîtes. */
    HAIR(0, 86, 128, 42, 0.5F);

    /** Largeur de l'atlas en carreaux. */
    public static final int TEXTURE = 128;

    /** Coin haut gauche et taille, en carreaux de l'atlas. */
    public final int u;
    public final int v;
    public final int width;
    public final int height;
    /** Échelle de texture de Minecraft : 0,5 donne 8 points par unité. */
    public final float texScale;

    Slot(int u, int v, int width, int height, float texScale) {
        this.u = u;
        this.v = v;
        this.width = width;
        this.height = height;
        this.texScale = texScale;
    }

    /** Points de l'atlas par unité du modèle pour une échelle de texture. */
    public static int density(float texScale) {
        return Math.round(4 / texScale);
    }
}
