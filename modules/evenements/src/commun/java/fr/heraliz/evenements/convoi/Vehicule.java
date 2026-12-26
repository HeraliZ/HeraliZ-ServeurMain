package fr.heraliz.evenements.convoi;

/**
 * Les véhicules du convoi (26/12), sans marque : mesures relevées sur les modèles écrits par
 * {@code modules/evenements/outils/convoi/vehicules3d.py}. Repère d'un véhicule, en blocs : x vers l'avant, y en haut (0 : la
 * route), z vers sa droite.
 */
public enum Vehicule {
    /** 4×4 tactique à tourelle. */
    QUATRE("quatre", 0.0f, 3.32f, 2.75f, 2.75f, 0.572f, new float[][]{{1.55f, 0f, 2.3f, 1.55f}, {-0.50f, 0f, 2.3f, 2.30f}, {-1.70f, 0f, 2.3f, 2.10f}},
            new float[][]{{1.672f, 1.023f}, {-1.65f, 1.023f}}, new float[]{-0.462f, 2.288f, 0f}, 3, 700),
    /** Camion bâché à six roues : la cargaison. */
    CAMION("camion", 0.35f, 4.80f, 4.15f, 4.00f, 0.60f, new float[][]{{2.95f, 0f, 2.4f, 2.70f}, {0.35f, 0.45f, 2.4f, 2.80f}, {-1.60f, 0.45f, 2.4f, 2.80f}, {-2.85f, 0.45f, 2.4f, 2.80f}},
            new float[][]{{2.75f, 1.02f}, {-1.35f, 1.02f}, {-2.75f, 1.02f}}, null, 8, 900),
    /** Blindé à huit roues et sa tourelle. */
    BLINDE("blinde", 0.37f, 2.85f, 3.45f, 3.05f, 0.56f, new float[][]{{2.20f, 0f, 2.3f, 1.75f}, {0.30f, 0f, 2.6f, 2.35f}, {-1.75f, 0f, 2.6f, 1.98f}},
            new float[][]{{2.45f, 1.04f}, {1.15f, 1.04f}, {-0.35f, 1.04f}, {-1.75f, 1.04f}}, new float[]{0.25f, 2.02f, 0f}, 4, 2200);

    /** Nom des fichiers (modèle, image). */
    public final String nom;
    /** Milieu entre les essieux porteurs, dans le repère du modèle, et distance entre eux. */
    public final float milieu, empattement;
    /** Du milieu du modèle à l'avant et à l'arrière. */
    public final float avant, arriere;
    public final float rayonRoue;
    /** Boîtes pleines (balles, joueurs) : {x du centre, y du bas, côté vu de dessus, hauteur du dessus}. */
    public final float[][] boites;
    /** Essieux : {x, écart au milieu}. */
    public final float[][] roues;
    /** Pivot de la tourelle, null sans tourelle. */
    public final float[] tourelle;
    /** Soldats qu'il porte, tireur de tourelle non compris. */
    public final int places;
    /** Points de vie par défaut (convoi.json). */
    public final int pv;

    Vehicule(String nom, float milieu, float empattement, float avant, float arriere, float rayonRoue, float[][] boites, float[][] roues, float[] tourelle, int places, int pv) {
        this.nom = nom;
        this.milieu = milieu;
        this.empattement = empattement;
        this.avant = avant;
        this.arriere = arriere;
        this.rayonRoue = rayonRoue;
        this.boites = boites;
        this.roues = roues;
        this.tourelle = tourelle;
        this.places = places;
        this.pv = pv;
    }

    private static final Vehicule[] TOUS = values();

    public static Vehicule de(int i) {
        return TOUS[Math.max(0, Math.min(TOUS.length - 1, i))];
    }
}
