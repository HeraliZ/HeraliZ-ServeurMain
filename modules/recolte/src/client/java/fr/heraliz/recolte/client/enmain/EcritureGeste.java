package fr.heraliz.recolte.client.enmain;

import org.joml.Matrix3f;
import org.joml.Quaternionf;

/**
 * Écrit un {@link Geste} à partir de quelques clés posées à la main : courbes douces (la vitesse ne saute jamais, sauf à un
 * choc voulu), rotations comprises. Ne sert qu'au chargement.
 * <p>Clé d'outil : {@code temps (s), main du bout du manche (x, y, z), sens du manche (3), côté qui frappe (3), sa prise,
 * prise de l'autre main, élan[, élan après]}. L'élan est la part de la vitesse naturelle gardée au passage de la clé : 1, on passe sans
 * s'arrêter ; 0, la pose est tenue. « Élan après » différent : un choc (la vitesse change d'un coup). Clé de coudes :
 * {@code temps, coude droit (x, y, z), coude gauche (x, y, z), élan[, élan après]} ; de caméra : {@code temps, trois angles
 * (degrés), élan[, élan après]}.</p>
 */
final class EcritureGeste {
    private EcritureGeste() {
    }

    static Geste ecrire(String nom, float duree, float[][] outil, float[][] coudes, float[][] vue, boolean pic) {
        int nb = Math.round(duree * Geste.PAR_SECONDE) + 1;
        float[] l = new float[nb * Geste.N];
        Piste place = new Piste(outil, 1, 3, 12), prises = new Piste(outil, 10, 2, 12);
        PisteRot sens = new PisteRot(outil, pic);
        Piste c = new Piste(coudes, 1, 6, 7), v = new Piste(vue, 1, 3, 4);
        float[] r = new float[6];
        Quaternionf avant = null;
        for (int i = 0; i < nb; i++) {
            float s = (float) i / Geste.PAR_SECONDE;
            int o = i * Geste.N;
            place.lire(s, r);
            l[o] = r[0];
            l[o + 1] = r[1];
            l[o + 2] = r[2];
            Quaternionf q = sens.lire(s);
            if (avant != null && avant.dot(q) < 0.0F) {
                q.set(-q.x, -q.y, -q.z, -q.w);
            }
            avant = q;
            l[o + Geste.QX] = q.x;
            l[o + Geste.QY] = q.y;
            l[o + Geste.QZ] = q.z;
            l[o + Geste.QW] = q.w;
            prises.lire(s, r);
            l[o + Geste.BAS] = r[0];
            l[o + Geste.HAUT] = r[1];
            c.lire(s, r);
            System.arraycopy(r, 0, l, o + Geste.COUDE_D, 6);
            v.lire(s, r);
            System.arraycopy(r, 0, l, o + Geste.VUE_T, 3);
        }
        return new Geste(nom, duree, l);
    }

    private static float elan(float[] cle, int col, boolean apres, boolean bout) {
        if (cle.length <= col) {
            return bout ? 0.0F : 1.0F;
        }
        return apres && cle.length > col + 1 ? cle[col + 1] : cle[col];
    }

    /** Nombres dans le temps (Hermite). */
    private static final class Piste {
        private final float[] t;
        private final float[][] v, entree, sortie;

        Piste(float[][] cles, int debut, int largeur, int elan) {
            int n = cles.length;
            t = new float[n];
            v = new float[n][largeur];
            entree = new float[n][largeur];
            sortie = new float[n][largeur];
            for (int i = 0; i < n; i++) {
                t[i] = cles[i][0];
                System.arraycopy(cles[i], debut, v[i], 0, largeur);
            }
            for (int i = 0; i < n && n > 1; i++) {
                boolean bout = i == 0 || i == n - 1;
                float e = elan(cles[i], elan, false, bout), s = elan(cles[i], elan, true, bout);
                for (int k = 0; k < largeur; k++) {
                    float m;
                    if (bout) {
                        int j = i == 0 ? 0 : n - 2;
                        m = (v[j + 1][k] - v[j][k]) / (t[j + 1] - t[j]);
                    } else {
                        float h0 = t[i] - t[i - 1], h1 = t[i + 1] - t[i];
                        m = ((v[i][k] - v[i - 1][k]) / h0 * h1 + (v[i + 1][k] - v[i][k]) / h1 * h0) / (h0 + h1);
                        if (e != s) {
                            // choc : la vitesse d'arrivée ne dépend que du chemin qui y mène, celle de départ que de la suite
                            entree[i][k] = (v[i][k] - v[i - 1][k]) / h0 * e;
                            sortie[i][k] = (v[i + 1][k] - v[i][k]) / h1 * s;
                            continue;
                        }
                    }
                    entree[i][k] = m * e;
                    sortie[i][k] = m * s;
                }
            }
        }

        void lire(float s, float[] out) {
            int n = t.length;
            if (s <= t[0] || n == 1) {
                System.arraycopy(v[0], 0, out, 0, v[0].length);
                return;
            }
            if (s >= t[n - 1]) {
                System.arraycopy(v[n - 1], 0, out, 0, v[0].length);
                return;
            }
            int i = 0;
            while (s >= t[i + 1]) {
                i++;
            }
            float h = t[i + 1] - t[i], u = (s - t[i]) / h, u2 = u * u, u3 = u2 * u;
            for (int k = 0; k < v[0].length; k++) {
                out[k] = (2 * u3 - 3 * u2 + 1) * v[i][k] + (u3 - 2 * u2 + u) * h * sortie[i][k]
                        + (-2 * u3 + 3 * u2) * v[i + 1][k] + (u3 - u2) * h * entree[i + 1][k];
            }
        }
    }

    /** Orientation de l'outil dans le temps. */
    private static final class PisteRot {
        private final float[] t;
        private final Quaternionf[] q;
        private final float[][] entree, sortie;

        PisteRot(float[][] cles, boolean pic) {
            int n = cles.length;
            t = new float[n];
            q = new Quaternionf[n];
            entree = new float[n][3];
            sortie = new float[n][3];
            float s = pic ? -1.0F : 1.0F;
            for (int i = 0; i < n; i++) {
                float[] c = cles[i];
                t[i] = c[0];
                Matrix3f r = Repere.outil(c[4], c[5], c[6], c[7] * s, c[8] * s, c[9] * s);
                q[i] = new Quaternionf().setFromNormalized(r);
                if (i > 0 && q[i].dot(q[i - 1]) < 0.0F) {
                    q[i].set(-q[i].x, -q[i].y, -q[i].z, -q[i].w);
                }
            }
            float[][] d = new float[Math.max(0, n - 1)][];
            for (int i = 0; i < n - 1; i++) {
                d[i] = log(new Quaternionf(q[i]).conjugate().mul(q[i + 1]));
                for (int k = 0; k < 3; k++) {
                    d[i][k] /= t[i + 1] - t[i];
                }
            }
            for (int i = 0; i < n && n > 1; i++) {
                boolean bout = i == 0 || i == n - 1;
                float e = elan(cles[i], 12, false, bout), a = elan(cles[i], 12, true, bout);
                for (int k = 0; k < 3; k++) {
                    if (bout) {
                        entree[i][k] = sortie[i][k] = d[i == 0 ? 0 : n - 2][k] * e;
                    } else if (e != a) {
                        entree[i][k] = d[i - 1][k] * e;
                        sortie[i][k] = d[i][k] * a;
                    } else {
                        float h0 = t[i] - t[i - 1], h1 = t[i + 1] - t[i];
                        entree[i][k] = sortie[i][k] = (d[i - 1][k] * h1 + d[i][k] * h0) / (h0 + h1) * e;
                    }
                }
            }
        }

        Quaternionf lire(float s) {
            int n = t.length;
            if (s <= t[0] || n == 1) {
                return new Quaternionf(q[0]);
            }
            if (s >= t[n - 1]) {
                return new Quaternionf(q[n - 1]);
            }
            int i = 0;
            while (s >= t[i + 1]) {
                i++;
            }
            float h = t[i + 1] - t[i], u = (s - t[i]) / h, w = 1 - u;
            Quaternionf a = exp(sortie[i], h / 3), c = exp(entree[i + 1], h / 3);
            Quaternionf milieu = new Quaternionf(a).conjugate().mul(new Quaternionf(q[i]).conjugate().mul(q[i + 1])).mul(new Quaternionf(c).conjugate());
            float[] m = log(milieu);
            return new Quaternionf(q[i]).mul(exp(sortie[i], h / 3 * (1 - w * w * w))).mul(exp(m, 3 * u * u - 2 * u * u * u)).mul(exp(entree[i + 1], h / 3 * u * u * u)).normalize();
        }

        private static float[] log(Quaternionf q) {
            float s = q.w < 0 ? -1.0F : 1.0F, x = q.x * s, y = q.y * s, z = q.z * s, w = q.w * s;
            float l = (float) Math.sqrt(x * x + y * y + z * z);
            float k = l < 1.0E-7F ? 2.0F : 2.0F * (float) Math.atan2(l, w) / l;
            return new float[]{x * k, y * k, z * k};
        }

        private static Quaternionf exp(float[] v, float f) {
            float x = v[0] * f, y = v[1] * f, z = v[2] * f, a = (float) Math.sqrt(x * x + y * y + z * z);
            float k = a < 1.0E-7F ? 0.5F : (float) Math.sin(a / 2) / a;
            return new Quaternionf(x * k, y * k, z * k, (float) Math.cos(a / 2));
        }
    }
}
