package com.caracrea.model;

/**
 * La lumière du créateur de personnage : le soleil du matin, chaud, devant à gauche ; le ciel, froid, qui souligne le côté
 * droit par derrière ; la brume dorée dans le dos ; l'herbe qui renvoie un peu de vert par dessous. Le visage est le
 * plus éclairé, les pieds un peu moins. Même calcul pour le personnage (couleur des sommets) et pour les vignettes.
 *
 * <p>Repère : x vers la droite de l'écran, y vers le bas, z vers le fond (les normales que Minecraft donne au rendu d'une
 * créature dans une interface).
 */
public final class StudioLight {
    /** Ce que vaut une couleur de sommet au maximum : les parties au soleil dépassent la couleur peinte. */
    public static final float MAX = 1.30F;

    private static final float[] SOLEIL = unite(-0.34F, -0.56F, -1.00F);
    private static final float[] CIEL = unite(0.94F, -0.26F, 0.42F);
    private static final float[] BRUME = unite(-0.70F, -0.35F, 0.70F);

    private StudioLight() {
    }

    private static float[] unite(float x, float y, float z) {
        float l = (float) Math.sqrt(x * x + y * y + z * z);
        return new float[]{x / l, y / l, z / l};
    }

    private static float face(float[] vers, float x, float y, float z) {
        return Math.max(0, vers[0] * x + vers[1] * y + vers[2] * z);
    }

    /**
     * Multiplicateurs rouge, vert, bleu (0 à {@link #MAX}) d'une face de normale ({@code x}, {@code y}, {@code z}), à
     * {@code hauteur} blocs au-dessus des pieds.
     */
    public static void eclairer(float x, float y, float z, float hauteur, float[] rgb) {
        float soleil = face(SOLEIL, x, y, z);
        float ciel = face(CIEL, x, y, z);
        float brume = face(BRUME, x, y, z);
        float haut = 0.5F - 0.5F * y;
        float h = Math.max(0, Math.min(1, hauteur / 1.5F));
        float force = 0.80F + 0.20F * h * h * (3 - 2 * h);
        rgb[0] = Math.min(MAX, force * (0.36F + 0.12F * haut + 0.83F * soleil + 0.26F * ciel + 0.24F * brume));
        rgb[1] = Math.min(MAX, force * (0.38F + 0.15F * haut + 0.76F * soleil + 0.37F * ciel + 0.15F * brume));
        rgb[2] = Math.min(MAX, force * (0.36F + 0.22F * haut + 0.64F * soleil + 0.54F * ciel + 0.05F * brume));
    }
}
