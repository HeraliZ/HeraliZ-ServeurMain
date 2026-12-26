package fr.heraliz.crates.client.render.mesh;

/**
 * Reflets cuits dans la couleur des sommets, une fois, a la construction du modele : une vitrine eclairee d'en haut a gauche,
 * un ciel clair et un sol sombre, vus par la normale de chaque sommet. Rien n'est calcule pendant le jeu, aucune face de plus.
 */
public final class Lustre {
    private Lustre() {
    }

    private static final float[] H1 = norm(-0.30f, 0.55f, 0.78f), H2 = norm(0.80f, 0.20f, 0.56f);

    /** Metal poli (laiton, or, argent, acier) : ciel clair, horizon sombre, deux eclats. */
    public static void metal(MeshBuilder b, Mat... tuiles) {
        appliquer(b, 0, tuiles);
    }

    /** Laque, email, plastique : couleur gardee, eclat fin sur les aretes et les rondeurs. */
    public static void laque(MeshBuilder b, Mat... tuiles) {
        appliquer(b, 1, tuiles);
    }

    /** Pierre taillee : chaque facette a sa lumiere, tres contrastee (les gemmes ont des facettes planes). */
    public static void gemme(MeshBuilder b, Mat... tuiles) {
        appliquer(b, 2, tuiles);
    }

    private static void appliquer(MeshBuilder b, int genre, Mat[] tuiles) {
        float[] d = b.rawData();
        int n = b.rawSize();
        for (int i = 0; i < n; i += 4 * Mesh.STRIDE) {
            // la tuile se lit au centre de la face : un coin peut toucher la tuile voisine
            float u = 0, v = 0;
            for (int k = 0; k < 4; k++) {
                u += d[i + k * Mesh.STRIDE + 3] / 4;
                v += d[i + k * Mesh.STRIDE + 4] / 4;
            }
            boolean oui = false;
            for (Mat m : tuiles) oui |= m.contains(u, v);
            if (!oui) continue;
            for (int k = 0; k < 4; k++) {
                int o = i + k * Mesh.STRIDE;
                float x = d[o + 5], y = d[o + 6], z = d[o + 7];
                float r = genre == 0 ? metal(x, y, z) : genre == 1 ? laque(x, y, z) : gemme(x, y, z);
                d[o + 8] *= r;
                d[o + 9] *= r;
                d[o + 10] *= r;
            }
        }
    }

    private static float metal(float x, float y, float z) {
        float ciel = doux((y + 0.25f) / 0.85f), sol = doux((-y - 0.25f) / 0.65f);
        // deux bandes de lumiere verticales (lampes de studio) et la piece sombre entre elles : ce qui fait lire « poli » sur un rond
        double az = Math.atan2(x, z);
        float h = x * x + z * z;
        float bandes = 0.62f * bande(az, -0.62, 0.25) + 0.38f * bande(az, 0.82, 0.16) - 0.16f * bande(az, 0.18, 0.24);
        return 0.68f + 0.24f * ciel + 0.14f * sol + h * bandes + 0.80f * puiss(x, y, z, H1, 10) + 0.30f * puiss(x, y, z, H2, 14);
    }

    private static float bande(double az, double centre, double largeur) {
        double d = (az - centre) / largeur;
        return (float) Math.exp(-d * d);
    }

    private static float laque(float x, float y, float z) {
        return 0.94f + 0.50f * puiss(x, y, z, H1, 22) + 0.20f * puiss(x, y, z, H2, 22);
    }

    private static float gemme(float x, float y, float z) {
        return 0.48f + 0.30f * (float) Math.abs(Math.sin(9 * x + 5 * y + 7 * z)) + 0.95f * puiss(x, y, z, H1, 4) + 0.45f * puiss(x, y, z, H2, 5);
    }

    private static float puiss(float x, float y, float z, float[] h, int p) {
        float d = Math.max(0, x * h[0] + y * h[1] + z * h[2]);
        return (float) Math.pow(d, p);
    }

    private static float doux(float t) {
        t = Math.max(0, Math.min(1, t));
        return t * t * (3 - 2 * t);
    }

    private static float[] norm(float x, float y, float z) {
        float l = (float) Math.sqrt(x * x + y * y + z * z);
        return new float[]{x / l, y / l, z / l};
    }
}
