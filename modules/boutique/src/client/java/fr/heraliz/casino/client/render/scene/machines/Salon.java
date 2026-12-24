package fr.heraliz.casino.client.render.scene.machines;

import fr.heraliz.casino.client.render.mesh.Mat;
import fr.heraliz.casino.client.render.mesh.MeshBuilder;

import static fr.heraliz.casino.client.render.mesh.MeshBuilder.p;
import static fr.heraliz.casino.client.render.mesh.MeshBuilder.v;

/**
 * Pieces communes des tables du casino (24/12) : accoudoir de cuir capitonne, moulures et panneaux d'ebenisterie tires le
 * long d'un chemin, tubes de laiton, lampe d'atelier articulee. Les matieres viennent de l'atlas de chaque table (peintes par
 * outils/tables) ; les reflets sont dans l'image, le jeu n'en calcule aucun.
 */
final class Salon {
    private Salon() {
    }

    /** Chemin horizontal (x, z) redecoupe en n parts d'egale longueur (n + 1 points ; les bouts ne bougent pas). */
    static float[][] reparti(float[][] path, int n) {
        float[] s = longueurs(path);
        float[][] out = new float[n + 1][];
        int k = 1;
        for (int i = 0; i <= n; i++) {
            float t = s[s.length - 1] * i / n;
            while (k < path.length - 1 && s[k] < t) k++;
            float f = s[k] - s[k - 1] > 1e-6f ? Math.max(0, Math.min(1, (t - s[k - 1]) / (s[k] - s[k - 1]))) : 0;
            out[i] = new float[]{path[k - 1][0] + (path[k][0] - path[k - 1][0]) * f, path[k - 1][1] + (path[k][1] - path[k - 1][1]) * f};
        }
        return out;
    }

    /** Longueur parcourue a chaque point d'un chemin (x, z). */
    static float[] longueurs(float[][] path) {
        float[] s = new float[path.length];
        for (int i = 1; i < path.length; i++) s[i] = s[i - 1] + (float) Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]);
        return s;
    }

    /** Chemin dessine a la hauteur y. */
    static float[][] auNiveau(float[][] path, float y) {
        float[][] out = new float[path.length][];
        for (int i = 0; i < path.length; i++) out[i] = p(path[i][0], y, path[i][1]);
        return out;
    }

    private static float[] rempli(int n, float r) {
        float[] o = new float[n];
        java.util.Arrays.fill(o, r);
        return o;
    }

    /**
     * Moulure : profil {debord, y} (de bas en haut du cote visible, puis vers l'interieur) tire le long d'un chemin
     * horizontal (x, z). cote = +1 si l'exterieur est a gauche du sens de marche, -1 a droite. La tuile se repete tous les
     * "tour" px le long du chemin et va de v0 (bas du profil) a v1 (haut). lisse : aretes du profil adoucies.
     * tour negatif : tuile couchee, pour les joncs en laiton de tube (son reflet file d'un trait le long de la moulure).
     */
    static void moulure(MeshBuilder b, float[][] path, float[][] prof, Mat m, float tour, float v0, float v1, int cote, boolean lisse) {
        int n = path.length;
        boolean ferme = Math.hypot(path[0][0] - path[n - 1][0], path[0][1] - path[n - 1][1]) < 1e-3;
        float[] s = longueurs(path);
        float[][] nor = new float[n][];
        for (int i = 0; i < n; i++) {
            float[] a = path[i > 0 ? i - 1 : ferme ? n - 2 : 0], c = path[i < n - 1 ? i + 1 : ferme ? 1 : n - 1];
            float dx = c[0] - a[0], dz = c[1] - a[1], l = (float) Math.max(1e-6, Math.hypot(dx, dz));
            nor[i] = new float[]{dz / l * cote, -dx / l * cote};
        }
        float total = 0;
        float[] t = new float[prof.length];
        for (int k = 1; k < prof.length; k++) t[k] = total += (float) Math.hypot(prof[k][0] - prof[k - 1][0], prof[k][1] - prof[k - 1][1]);
        float[][] pn = new float[prof.length - 1][];
        for (int k = 0; k + 1 < prof.length; k++) {
            float dO = prof[k + 1][0] - prof[k][0], dy = prof[k + 1][1] - prof[k][1], l = (float) Math.max(1e-6, Math.hypot(dO, dy));
            pn[k] = new float[]{dy / l, -dO / l};
        }
        for (int k = 0; k + 1 < prof.length; k++) {
            float[][][] pos = new float[2][n][], norm = new float[2][n][];
            float[][] su = new float[2][n], tv = new float[2][n];
            for (int e = 0; e < 2; e++) {
                int q = k + e;
                float no = pn[k][0], ny = pn[k][1];
                if (lisse) {
                    int o = e == 0 ? Math.max(0, k - 1) : Math.min(pn.length - 1, k + 1);
                    no += pn[o][0];
                    ny += pn[o][1];
                    float l = (float) Math.max(1e-6, Math.hypot(no, ny));
                    no /= l;
                    ny /= l;
                }
                for (int i = 0; i < n; i++) {
                    pos[e][i] = p(path[i][0] + nor[i][0] * prof[q][0], prof[q][1], path[i][1] + nor[i][1] * prof[q][0]);
                    norm[e][i] = v(nor[i][0] * no, ny, nor[i][1] * no);
                    float le = s[i] / Math.abs(tour), tr = v0 + (v1 - v0) * t[q] / total;
                    su[e][i] = tour > 0 ? le : tr;
                    tv[e][i] = tour > 0 ? tr : le;
                }
            }
            b.grid(pos, norm, su, tv, false, m, MeshBuilder.Orient.KEEP, true);
        }
    }

    /**
     * Accoudoir de cuir capitonne le long d'un chemin (x, z), centre a la hauteur y : boudin aplati (rayon r, hauteur r x ecrase),
     * resserre a chaque couture. La tuile de cuir couvre un coussin (v) et le tour du boudin (u, 0 = dessus).
     */
    static void accoudoir(MeshBuilder b, float[][] path, float y, float r, float ecrase, int coussins, int parts, int radial, Mat cuir, boolean bouts) {
        int n = coussins * parts;
        float[][] q = reparti(path, n);
        float[] rr = new float[n + 1];
        for (int i = 0; i <= n; i++) rr[i] = i % parts == 0 ? r * 0.93f : r;
        float[] s = longueurs(q);
        b.push().translate(0, y, 0).scale(1, ecrase, 1);
        b.tube(auNiveau(q, 0), rr, radial, cuir.withWorld(s[n] / coussins), bouts, bouts, 0, true);
        b.pop();
    }

    /** Ajoute des points tous les "pas" px le long d'un chemin (x, z), sans toucher aux siens (la tuile s'y replie sans se deformer). */
    static float[][] decoupe(float[][] path, float pas) {
        java.util.List<float[]> out = new java.util.ArrayList<>();
        float s = 0;
        int k = 1;
        out.add(path[0]);
        for (int i = 1; i < path.length; i++) {
            float dx = path[i][0] - path[i - 1][0], dz = path[i][1] - path[i - 1][1], l = (float) Math.hypot(dx, dz);
            while (k * pas < s + l - 0.02f) {
                float t = (k * pas - s) / l;
                if (t * l > 0.02f) out.add(new float[]{path[i - 1][0] + dx * t, path[i - 1][1] + dz * t});
                k++;
            }
            if (Math.abs(k * pas - s - l) <= 0.02f) k++;
            s += l;
            out.add(path[i]);
        }
        return out.toArray(new float[0][]);
    }

    /** Rectangle aux coins ronds, ferme, parcouru de la droite vers l'avant puis la gauche ; il commence au milieu du cote droit. */
    static float[][] boucle(float x0, float z0, float x1, float z1, float r, int parts) {
        java.util.List<float[]> pts = new java.util.ArrayList<>();
        pts.add(new float[]{x1, (z0 + z1) / 2});
        for (float[] c : new float[][]{{x1 - r, z1 - r, 0}, {x0 + r, z1 - r, 90}, {x0 + r, z0 + r, 180}, {x1 - r, z0 + r, 270}}) {
            for (int i = 0; i <= parts; i++) {
                double a = Math.toRadians(c[2] + 90.0 * i / parts);
                pts.add(new float[]{c[0] + r * (float) Math.cos(a), c[1] + r * (float) Math.sin(a)});
            }
        }
        pts.add(new float[]{x1, (z0 + z1) / 2});
        return pts.toArray(new float[0][]);
    }

    /** Accoudoir de cuir qui fait le tour d'une table (boucle fermee) : une couture a chaque coussin, le boudin gonfle entre deux. */
    static void accoudoirBoucle(MeshBuilder b, float[][] boucle, float y, float r, float ecrase, int coussins, int radial, Mat cuir) {
        float[] s0 = longueurs(boucle);
        float pas = s0[s0.length - 1] / coussins;
        float[][] q = decoupe(boucle, pas / 2);
        float[] s = longueurs(q), rr = new float[q.length];
        for (int i = 0; i < q.length; i++) {
            float t = s[i] / pas;
            rr[i] = Math.abs(t - Math.round(t)) < 0.02f ? r * 0.93f : r;
        }
        b.push().translate(0, y, 0).scale(1, ecrase, 1);
        b.tube(auNiveau(q, 0), rr, radial, cuir.withWorld(pas), false, false, 0, true);
        b.pop();
    }

    /**
     * Piece tournee autour d'un axe vertical en (cx, cz) : profil (rayon, y) de bas en haut a l'exterieur, ou du bord vers le
     * centre a l'interieur d'une cuvette. La tuile fait "repet" fois le tour (repliee en miroir) et va de v0 a v1 le long du profil.
     * repet negatif : tuile couchee (voir moulure).
     */
    static void tournee(MeshBuilder b, float cx, float cz, float[][] prof, int segs, Mat m, int repet, float v0, float v1, boolean lisse) {
        float r0 = 0;
        for (float[] q : prof) r0 = Math.max(r0, q[0]);
        float[][] cercle = new float[segs + 1][], off = new float[prof.length][];
        for (int i = 0; i <= segs; i++) {
            double a = 2 * Math.PI * (i % segs) / segs;
            cercle[i] = new float[]{cx + r0 * (float) Math.cos(a), cz + r0 * (float) Math.sin(a)};
        }
        for (int i = 0; i < prof.length; i++) off[i] = new float[]{prof[i][0] - r0, prof[i][1]};
        float[] s = longueurs(cercle);
        moulure(b, cercle, off, m, s[segs] / repet, v0, v1, 1, lisse);
    }

    /** Tube de laiton : la tuile fait le tour du tube (reflets au meme endroit sur toute la longueur). */
    static void tube(MeshBuilder b, float[][] path, float r, int radial, Mat tube, boolean bouts) {
        b.tube(path, rempli(path.length, r), radial, tube, bouts, bouts, 0, true);
    }

    /**
     * Lampe d'atelier articulee : socle rond, mat, bras, rotules, reflecteur emaille penche vers la table. L'ampoule et
     * l'interieur du reflecteur (lampeAllumee) sont dessines a part : ils brillent. ampoule = centre de l'ampoule.
     */
    static void lampe(MeshBuilder b, float x, float y, float z, float haut, float[] ampoule, float versX, float versZ, float penche, int segs, Mat socle, Mat tube, Mat email,
                      Mat laiton) {
        tournee(b, x, z, new float[][]{{1.5f, y}, {1.5f, y + 0.28f}, {1.32f, y + 0.46f}, {0.55f, y + 0.62f}, {0.34f, y + 0.95f}}, segs, socle, 2, 1, 0, true);
        float[] coude = p(x, y + haut, z), tete = p(ampoule[0] - versX * 0.55f, ampoule[1] + 1.15f, ampoule[2] - versZ * 0.55f);
        tube(b, new float[][]{p(x, y + 0.5f, z), coude}, 0.21f, 8, tube, false);
        tube(b, new float[][]{coude, tete}, 0.18f, 8, tube, false);
        for (float[] c : new float[][]{coude, tete}) {
            b.push().translate(c[0], c[1], c[2]).rotateY((float) Math.toDegrees(Math.atan2(versX, versZ))).rotateZ(90);
            b.cylinder(0.42f, -0.3f, 0.3f, 10, laiton, laiton, laiton);
            b.pop();
        }
        reflecteur(b, ampoule, versX, versZ, penche, segs, email);
    }

    /** Reflecteur emaille seul (l'interieur, lui, brille : lampeAllumee). */
    static void reflecteur(MeshBuilder b, float[] ampoule, float versX, float versZ, float penche, int segs, Mat email) {
        b.push().translate(ampoule[0], ampoule[1], ampoule[2]).rotateY((float) Math.toDegrees(Math.atan2(versX, versZ))).rotateX(-penche);
        tournee(b, 0, 0, REFLECTEUR, segs, email, 2, 1, 0, true);
        b.pop();
    }

    /** Profil du reflecteur (rayon, y), ampoule a l'origine, ouverture vers le bas. */
    private static final float[][] REFLECTEUR = {{1.72f, -0.62f}, {1.70f, -0.48f}, {1.22f, 0.30f}, {0.62f, 0.86f}, {0.40f, 1.18f}, {0, 1.24f}};

    /** Partie qui brille : ampoule et interieur du reflecteur (meme place et meme inclinaison que lampe). */
    static void lampeAllumee(MeshBuilder b, float[] ampoule, float versX, float versZ, float penche, int segs, Mat lumiere) {
        b.push().translate(ampoule[0], ampoule[1], ampoule[2]).rotateY((float) Math.toDegrees(Math.atan2(versX, versZ))).rotateX(-penche);
        tournee(b, 0, 0, new float[][]{{1.66f, -0.58f}, {1.12f, 0.28f}, {0, 0.62f}}, segs, lumiere.sub(0.02f, 0.02f, 0.22f, 0.22f), 1, 0, 1, true);
        b.sphere(0.5f, 8, 5, lumiere.sub(0.3f, 0.3f, 0.7f, 0.7f));
        b.pop();
    }

    /** Coupes d'un segment : les deux bouts et tous les "pas" px, alignes sur les tuiles (origine -8, comme Mat.project). */
    static float[] coupes(float a, float b, float pas) {
        java.util.List<Float> out = new java.util.ArrayList<>();
        out.add(a);
        for (float x = (float) Math.floor((a + 8) / pas) * pas - 8 + pas; x < b - 0.01f; x += pas) if (x > a + 0.01f) out.add(x);
        out.add(b);
        float[] o = new float[out.size()];
        for (int i = 0; i < o.length; i++) o[i] = out.get(i);
        return o;
    }

    /** Dessus plat en carreaux de "pas" px (un diviseur de la tuile) : la matiere ne s'etire pas, les ombres ont ou tomber. */
    static void dessus(MeshBuilder b, float x0, float z0, float x1, float z1, float y, float pas, Mat m) {
        float[] xs = coupes(x0, x1, pas), zs = coupes(z0, z1, pas), up = v(0, 1, 0);
        for (int i = 0; i + 1 < xs.length; i++) {
            for (int j = 0; j + 1 < zs.length; j++) {
                b.face(m, up, p(xs[i], y, zs[j + 1]), p(xs[i + 1], y, zs[j + 1]), p(xs[i + 1], y, zs[j]), p(xs[i], y, zs[j]));
            }
        }
    }

    /**
     * Meuble droit a panneaux (un panneau par tuile entiere) : nx devant et derriere, nz sur chaque flanc, socle peint, corniche
     * sous le plateau. Le corps va de (x0, z0) a (x1, z1), le plateau commence en y1.
     */
    static void meuble(MeshBuilder b, float x0, float z0, float x1, float z1, float y1, int nx, int nz, Mat panneau, Mat socle, Mat corniche) {
        int d0 = b.mark();
        float py0 = 1.45f, py1 = y1 - 0.4f;
        b.bevelBox(x0 - 0.6f, 0, z0 - 0.6f, x1 + 0.6f, 1.5f, z1 + 0.6f, 0.2f, socle, null, MeshBuilder.SKIP_NY);
        for (int k = 0; k < nx; k++) {
            float a = x0 + (x1 - x0) * k / nx, c = x0 + (x1 - x0) * (k + 1) / nx;
            b.face(panneau, v(0, 0, 1), p(a, py0, z1), p(c, py0, z1), p(c, py1, z1), p(a, py1, z1));
            b.face(panneau, v(0, 0, -1), p(c, py0, z0), p(a, py0, z0), p(a, py1, z0), p(c, py1, z0));
        }
        for (int k = 0; k < nz; k++) {
            float a = z0 + (z1 - z0) * k / nz, c = z0 + (z1 - z0) * (k + 1) / nz;
            b.face(panneau, v(1, 0, 0), p(x1, py0, c), p(x1, py0, a), p(x1, py1, a), p(x1, py1, c));
            b.face(panneau, v(-1, 0, 0), p(x0, py0, a), p(x0, py0, c), p(x0, py1, c), p(x0, py1, a));
        }
        b.bevelBox(x0 - 0.7f, py1 - 0.05f, z0 - 0.7f, x1 + 0.7f, y1, z1 + 0.7f, 0.18f, corniche);
        degrade(b, d0, 0, 0.62f, y1);
    }

    /** Repose-pieds de laiton devant un meuble droit (face avant en z1), replie vers lui a chaque bout ; n supports. */
    static void reposePieds(MeshBuilder b, float x0, float x1, float z1, float avance, int n, int radial, Mat tube) {
        int k = Math.max(2, Math.round((x1 - x0 - 4) / 7));
        float[][] c = new float[k + 7][];
        float z = z1 + avance, y = 2.7f;
        c[0] = p(x0, y, z1);
        c[1] = p(x0, y, z - 1);
        c[2] = p(x0 + 0.8f, y, z - 0.1f);
        for (int i = 0; i <= k; i++) c[3 + i] = p(x0 + 2 + (x1 - x0 - 4) * i / k, y, z);
        c[k + 4] = p(x1 - 0.8f, y, z - 0.1f);
        c[k + 5] = p(x1, y, z - 1);
        c[k + 6] = p(x1, y, z1);
        tube(b, c, 0.42f, radial, tube.withWorld((x1 - x0 - 4) / k), false);
        for (int i = 1; i <= n; i++) {
            float x = x0 + (x1 - x0) * i / (n + 1);
            tube(b, new float[][]{p(x, y, z), p(x, y, z1)}, 0.24f, 6, tube, false);
        }
    }

    /** Assombrit doucement vers le sol tout ce qui a ete construit depuis "from" (la lumiere vient d'en haut). */
    static void degrade(MeshBuilder b, int from, float y0, float k0, float y1) {
        b.shade(from, (x, y, z, nx, ny, nz, rgb) -> {
            float t = Math.max(0, Math.min(1, (y - y0) / (y1 - y0)));
            float k = k0 + (1 - k0) * t;
            rgb[0] *= k;
            rgb[1] *= k;
            rgb[2] *= k;
        });
    }
}
