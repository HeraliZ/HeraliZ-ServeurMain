package fr.heraliz.noyau.client.leger;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Version légère d'un objet de décor (24/12, condition du propriétaire : « que ça lag absolument pas ») : l'objet est photographié de face, de
 * dos, des deux côtés, de dessus (et de dessous s'il est accroché en l'air), et chaque photo est posée sur UNE face, à la profondeur où se
 * trouve l'essentiel de ce qu'on y voit. Un bureau de 70 faces, une étagère de 93 ou un ancien conteneur de 900 deviennent 3 à 7 faces, dont
 * deux ou trois seulement sont tournées vers le joueur : même silhouette, mêmes couleurs, contenu des étagères compris.
 * <p>
 * Une pièce loin derrière la photo (l'écran posé au fond du bureau, vu de côté) n'est gardée que là où elle se voit le mieux, sinon elle
 * paraîtrait en double ; ce qui reste loin derrière mais compte (papiers au sol autour d'une étagère tombée) a sa propre photo, à sa place.
 * <p>
 * Java pur, sans Minecraft : le même calcul sert au jeu (au chargement des ressources, {@link Legers}) et à l'aperçu hors du jeu.
 */
public final class Cartes {
    private Cartes() {}

    /** Côtés des photos : multiples de 8 (les réductions d'image 1 à 3 ne mélangent pas deux photos voisines), 128 au plus. */
    static final int PAS = 8, COTE_MAX = 128;
    /** Essais par point d'image et par axe. */
    private static final int N = 3;
    /** Écart (blocs) au-delà duquel une pièce est « loin derrière » la photo. */
    private static final float ECART = 0.3f;
    /** Côtés, dans l'ordre de Minecraft : bas, haut, nord, sud, ouest, est. Pour chacun : sa normale, sa droite et son bas, vus de dehors. */
    private static final float[][] NORMALE = {{0, -1, 0}, {0, 1, 0}, {0, 0, -1}, {0, 0, 1}, {-1, 0, 0}, {1, 0, 0}};
    private static final float[][] DROITE = {{1, 0, 0}, {1, 0, 0}, {-1, 0, 0}, {1, 0, 0}, {0, 0, 1}, {0, 0, -1}};
    private static final float[][] BAS = {{0, 0, -1}, {0, 0, 1}, {0, -1, 0}, {0, -1, 0}, {0, -1, 0}, {0, -1, 0}};
    /** Ombrage de Minecraft selon le côté ; les quatre côtés se valent (l'objet peut être tourné d'un quart de tour). */
    private static final float[] OMBRAGE = {0.5f, 1f, 0.7f, 0.7f, 0.7f, 0.7f};

    /** Image d'où viennent les couleurs. */
    public interface Image {
        int largeur();

        int hauteur();

        /** Couleur ARGB. */
        int point(int x, int y);
    }

    /** Une face du modèle entier : quatre coins (blocs), leur place dans l'image (points) et leur couleur (0 à 1). */
    public static final class Face {
        public final float[] p = new float[12], uv = new float[8], rvb = new float[12];
        public Image image;
        /** Côté vers lequel elle est tournée (0 à 5), ombrée par le jeu ?, lumineuse ? */
        public int cote;
        public boolean ombre, lumineuse;
        /** Numéro de sa pièce (faces reliées par un coin). */
        private int piece;

        float aire() {
            return triangle(0, 1, 2) + triangle(0, 2, 3);
        }

        private float triangle(int a, int b, int c) {
            float ux = p[b * 3] - p[a * 3], uy = p[b * 3 + 1] - p[a * 3 + 1], uz = p[b * 3 + 2] - p[a * 3 + 2];
            float vx = p[c * 3] - p[a * 3], vy = p[c * 3 + 1] - p[a * 3 + 1], vz = p[c * 3 + 2] - p[a * 3 + 2];
            float x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx;
            return 0.5f * (float) Math.sqrt(x * x + y * y + z * z);
        }

        /** Tournée vers d ? 1 : bien en face, 0 : par la tranche, négatif : de dos (coins dans le sens inverse des aiguilles, vus de dehors). */
        float vers(float[] d) {
            float ux = p[6] - p[0], uy = p[7] - p[1], uz = p[8] - p[2], vx = p[9] - p[3], vy = p[10] - p[4], vz = p[11] - p[5];
            float x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx;
            float n = (float) Math.sqrt(x * x + y * y + z * z);
            return n < 1e-9f ? 0 : (x * d[0] + y * d[1] + z * d[2]) / n;
        }
    }

    /** Une photo posée sur une face : quatre coins (haut gauche, bas gauche, bas droit, haut droit vus de dehors) et son image ARGB. */
    public static final class Carte {
        public final float[] p = new float[12];
        public int cote, largeur, hauteur;
        public int[] image;
        /** Sans aucun trou : passe pleine, la moins chère. */
        public boolean pleine;
        public boolean ombre;
        /** Surface visible (blocs carrés). */
        public float aire;
        /** Place dans la grande image des photos ({@link #ranger}). */
        public int x, y;
    }

    /** Gabarit : grand (visible de très loin), petit, ou à plat (papiers, plaque, câbles : une épaisseur de rien). */
    public enum Gabarit { GRAND, PETIT, PLAT }

    /**
     * Ce qui remplace le modèle de loin : ses photos et ses faces lumineuses, gardées telles quelles. Sans photo : il a déjà trop peu de faces pour y
     * gagner, le modèle entier reste.
     */
    public record Version(List<Carte> cartes, List<Face> lumieres, Gabarit gabarit) {
        public int faces() {
            return cartes.size() + lumieres.size();
        }
    }

    /**
     * Version légère de ce modèle ; {@code finesse} : points d'image par bloc (à 24 blocs, un bloc fait 32 points à l'écran en 1080p).
     */
    public static Version calculer(List<Face> faces, int finesse) {
        float[] min = {9e9f, 9e9f, 9e9f}, max = {-9e9f, -9e9f, -9e9f};
        int ombrees = 0;
        for (Face f : faces) {
            for (int k = 0; k < 12; k++) {
                min[k % 3] = Math.min(min[k % 3], f.p[k]);
                max[k % 3] = Math.max(max[k % 3], f.p[k]);
            }
            if (f.ombre) ombrees++;
        }
        float bas = min[1], l = max[0] - min[0], h = max[1] - min[1], p = max[2] - min[2];
        Gabarit gabarit = h <= 0.2f && bas < 0.1f ? Gabarit.PLAT : Math.max(Math.max(l, p) * h, l * p * 0.5f) >= 1f ? Gabarit.GRAND : Gabarit.PETIT;
        Version entier = new Version(List.of(), List.of(), gabarit);
        if (faces.size() <= 8) return entier;
        boolean ombre = ombrees * 2 >= faces.size();
        int pieces = pieces(faces);
        Vue[] vues = new Vue[6];
        for (int cote = 0; cote < 6; cote++) {
            if (cote == 0 && bas < 0.3f) continue;            // posé par terre : personne ne voit le dessous
            vues[cote] = Vue.prendre(faces, pieces, cote, ombre, null, finesse);
        }
        // une pièce loin derrière la photo n'est gardée que là où elle se voit le mieux
        for (int cote = 0; cote < 6; cote++) {
            Vue v = vues[cote];
            if (v == null) continue;
            boolean[] sans = null;
            for (int q = 0; q < pieces; q++) {
                if (v.aire[q] <= 0 || v.plan - v.fond[q] / v.aire[q] < ECART) continue;
                float ailleurs = 0;
                for (int autre = 0; autre < 6; autre++) if (autre >> 1 != cote >> 1 && vues[autre] != null) ailleurs = Math.max(ailleurs, vues[autre].aire[q]);
                if (v.aire[q] >= 0.6f * ailleurs) continue;
                if (sans == null) sans = new boolean[pieces];
                sans[q] = true;
            }
            if (sans != null) vues[cote] = Vue.prendre(faces, pieces, cote, ombre, sans, finesse);
        }
        List<Carte> cartes = new ArrayList<>();
        float plus = 0;
        for (int cote = 5; cote >= 0; cote--) if (vues[cote] != null) vues[cote].cartes(cartes);
        for (Carte c : cartes) plus = Math.max(plus, c.aire);
        float seuil = Math.min(0.03f, plus * 0.06f);
        cartes.removeIf(c -> c.aire < seuil);
        if (cartes.isEmpty()) return entier;
        if (gabarit == Gabarit.GRAND) {
            // grande boîte presque vide (mât, cadre) : ce qu'on en voit vraiment
            float vue = 0;
            for (Carte c : cartes) vue = Math.max(vue, c.cote <= 1 ? c.aire * 0.5f : c.aire);
            if (vue < 0.6f) gabarit = Gabarit.PETIT;
        }
        List<Face> lumieres = new ArrayList<>();
        for (Face f : faces) if (f.lumineuse && f.aire() > 0.02f) lumieres.add(f);
        lumieres.sort((a, b) -> Float.compare(b.aire(), a.aire()));
        while (lumieres.size() > 2) lumieres.remove(lumieres.size() - 1);
        Version v = new Version(cartes, lumieres, gabarit);
        return v.faces() * 2 <= faces.size() ? v : entier;
    }

    /** Numérote les pièces : deux faces qui ont un coin commun vont ensemble. Rend leur nombre. */
    private static int pieces(List<Face> faces) {
        int[] chef = new int[faces.size()];
        Map<Long, Integer> coins = new HashMap<>();
        for (int i = 0; i < chef.length; i++) {
            chef[i] = i;
            for (int k = 0; k < 4; k++) {
                float[] p = faces.get(i).p;
                long c = 0;
                for (int a = 0; a < 3; a++) c = c << 21 | (Math.round(p[k * 3 + a] * 2048) + (1 << 20)) & 0x1FFFFF;
                Integer autre = coins.putIfAbsent(c, i);
                if (autre != null) chef[chef(chef, i)] = chef(chef, autre);
            }
        }
        int n = 0;
        int[] numero = new int[chef.length];
        Arrays.fill(numero, -1);
        for (int i = 0; i < chef.length; i++) {
            int r = chef(chef, i);
            if (numero[r] < 0) numero[r] = n++;
            faces.get(i).piece = numero[r];
        }
        return n;
    }

    private static int chef(int[] c, int i) {
        while (c[i] != i) {
            c[i] = c[c[i]];
            i = c[i];
        }
        return i;
    }

    private static float produit(float[] a, float[] p, int k) {
        return a[0] * p[k * 3] + a[1] * p[k * 3 + 1] + a[2] * p[k * 3 + 2];
    }

    private static int octet(float v) {
        return Math.max(0, Math.min(255, Math.round(v)));
    }

    /** L'objet vu bien droit depuis un côté. */
    private static final class Vue {
        final int cote, l, h;
        final boolean ombre;
        final float a0, b0, pasX, pasY;
        /** Par point : couleur (0 : trou) et profondeur. */
        final int[] image;
        final float[] prof;
        /** Par pièce : surface visible (blocs carrés), et somme de ses profondeurs pondérée par elle. */
        final float[] aire, fond;
        int vus;
        float plan;

        private Vue(int cote, boolean ombre, int l, int h, float a0, float b0, float pasX, float pasY, int pieces) {
            this.cote = cote;
            this.ombre = ombre;
            this.l = l;
            this.h = h;
            this.a0 = a0;
            this.b0 = b0;
            this.pasX = pasX;
            this.pasY = pasY;
            image = new int[l * h];
            prof = new float[l * h];
            aire = new float[pieces];
            fond = new float[pieces];
        }

        /** Photo de l'objet, sans les pièces {@code sans} ; null s'il n'y montre rien. */
        static Vue prendre(List<Face> faces, int pieces, int cote, boolean ombre, boolean[] sans, int finesse) {
            float[] n = NORMALE[cote], r = DROITE[cote], b = BAS[cote];
            List<Face> vues = new ArrayList<>();
            float a0 = Float.MAX_VALUE, a1 = -Float.MAX_VALUE, b0 = Float.MAX_VALUE, b1 = -Float.MAX_VALUE;
            for (Face f : faces) {
                if (sans != null && sans[f.piece] || f.vers(n) < 0.05f) continue;
                vues.add(f);
                for (int k = 0; k < 4; k++) {
                    float x = produit(r, f.p, k), y = produit(b, f.p, k);
                    a0 = Math.min(a0, x);
                    a1 = Math.max(a1, x);
                    b0 = Math.min(b0, y);
                    b1 = Math.max(b1, y);
                }
            }
            if (vues.isEmpty() || a1 - a0 < 0.02f || b1 - b0 < 0.02f) return null;
            int l = points(a1 - a0, finesse), h = points(b1 - b0, finesse), sl = l * N, sh = h * N;
            Vue o = new Vue(cote, ombre, l, h, a0, b0, (a1 - a0) / l, (b1 - b0) / h, pieces);
            Toile t = new Toile(sl, sh);
            float[] x = new float[4], y = new float[4], w = new float[4];
            for (Face f : vues) {
                for (int k = 0; k < 4; k++) {
                    x[k] = (produit(r, f.p, k) - a0) / o.pasX * N;
                    y[k] = (produit(b, f.p, k) - b0) / o.pasY * N;
                    w[k] = produit(n, f.p, k);
                }
                float force = (f.ombre ? OMBRAGE[f.cote] : 1f) / (ombre ? OMBRAGE[cote] : 1f);
                t.triangle(f, x, y, w, 0, 1, 2, force);
                t.triangle(f, x, y, w, 0, 2, 3, force);
            }
            o.lire(t);
            return o.vus == 0 ? null : o;
        }

        private static int points(float taille, int finesse) {
            return Math.max(PAS, Math.min(COTE_MAX, Math.round(taille * finesse / PAS) * PAS));
        }

        private void lire(Toile t) {
            float un = pasX * pasY / (N * N);
            for (int j = 0; j < h; j++) {
                for (int i = 0; i < l; i++) {
                    float sr = 0, sv = 0, sb = 0, sz = 0;
                    int m = 0;
                    for (int v = 0; v < N; v++) {
                        for (int u = 0; u < N; u++) {
                            int q = (j * N + v) * t.l + i * N + u;
                            if (t.piece[q] < 0) continue;
                            m++;
                            sr += t.r[q];
                            sv += t.v[q];
                            sb += t.b[q];
                            sz += t.z[q];
                            aire[t.piece[q]] += un;
                            fond[t.piece[q]] += un * t.z[q];
                        }
                    }
                    int q = j * l + i;
                    if (m * 100 < 45 * N * N) {
                        prof[q] = Float.NaN;
                        continue;
                    }
                    image[q] = 0xFF000000 | octet(sr / m) << 16 | octet(sv / m) << 8 | octet(sb / m);
                    prof[q] = sz / m;
                    vus++;
                }
            }
            if (vus > 0) plan = plan(-Float.MAX_VALUE, Float.MAX_VALUE);
        }

        /** Où poser la photo : le plan qui porte le plus de ce qu'on voit (façade d'un meuble, dossier d'une chaise), sinon le milieu. */
        private float plan(float de, float a) {
            float zmin = Float.MAX_VALUE, zmax = -Float.MAX_VALUE;
            int total = 0;
            for (float v : prof) {
                if (!(v >= de && v < a)) continue;
                zmin = Math.min(zmin, v);
                zmax = Math.max(zmax, v);
                total++;
            }
            float etendue = zmax - zmin;
            if (etendue < 1f / 64) return (zmin + zmax) / 2;
            int cases = Math.min(128, Math.max(2, (int) Math.ceil(etendue * 32)));
            int[] nombre = new int[cases];
            double[] somme = new double[cases];
            for (float v : prof) {
                if (!(v >= de && v < a)) continue;
                int k = Math.min(cases - 1, (int) ((v - zmin) / etendue * cases));
                nombre[k]++;
                somme[k] += v;
            }
            int mieux = 0;
            for (int k = 1; k < cases; k++) if (nombre[k] >= nombre[mieux]) mieux = k;
            if (nombre[mieux] * 100 >= 35 * total) return (float) (somme[mieux] / nombre[mieux]);
            int reste = total / 2;
            for (int k = 0; k < cases; k++) {
                reste -= nombre[k];
                if (reste < 0) return (float) (somme[k] / nombre[k]);
            }
            return (zmin + zmax) / 2;
        }

        /** Une photo, ou deux si une bonne part de ce qu'on voit est loin derrière la première. */
        void cartes(List<Carte> out) {
            float limite = plan - ECART;
            int loin = 0;
            for (float v : prof) if (v < limite) loin++;
            float a = loin * pasX * pasY;
            if (a < 0.12f || loin * 5 < vus) limite = -Float.MAX_VALUE;
            else ajouter(out, -Float.MAX_VALUE, limite, plan(-Float.MAX_VALUE, limite));
            ajouter(out, limite, Float.MAX_VALUE, plan);
        }

        /** Les points de profondeur [de, a[, recadrés, sur une face posée à {@code d}. */
        private void ajouter(List<Carte> out, float de, float a, float d) {
            int i0 = l, i1 = -1, j0 = h, j1 = -1;
            for (int j = 0; j < h; j++) {
                for (int i = 0; i < l; i++) {
                    float v = prof[j * l + i];
                    if (!(v >= de && v < a)) continue;
                    i0 = Math.min(i0, i);
                    i1 = Math.max(i1, i);
                    j0 = Math.min(j0, j);
                    j1 = Math.max(j1, j);
                }
            }
            if (i1 < 0) return;
            i0 = i0 / PAS * PAS;
            j0 = j0 / PAS * PAS;
            Carte c = new Carte();
            c.cote = cote;
            c.ombre = ombre;
            c.largeur = (i1 - i0) / PAS * PAS + PAS;
            c.hauteur = (j1 - j0) / PAS * PAS + PAS;
            c.image = new int[c.largeur * c.hauteur];
            c.pleine = true;
            int n = 0;
            for (int j = 0; j < c.hauteur; j++) {
                for (int i = 0; i < c.largeur; i++) {
                    int q = (j0 + j) * l + i0 + i;
                    if (prof[q] >= de && prof[q] < a) {
                        c.image[j * c.largeur + i] = image[q];
                        n++;
                    } else c.pleine = false;
                }
            }
            c.aire = n * pasX * pasY;
            float[] x = {a0 + i0 * pasX, a0 + (i0 + c.largeur) * pasX}, y = {b0 + j0 * pasY, b0 + (j0 + c.hauteur) * pasY};
            float[] r = DROITE[cote], b = BAS[cote], m = NORMALE[cote];
            for (int k = 0; k < 4; k++) {
                float u = x[k >> 1], v = y[k == 1 || k == 2 ? 1 : 0];
                for (int e = 0; e < 3; e++) c.p[k * 3 + e] = r[e] * u + b[e] * v + m[e] * d;
            }
            out.add(c);
        }
    }

    /** Points essayés d'une photo : couleur, profondeur et pièce de ce qu'on y voit. */
    private static final class Toile {
        final int l, h;
        final float[] z, r, v, b;
        final int[] piece;

        Toile(int l, int h) {
            this.l = l;
            this.h = h;
            z = new float[l * h];
            r = new float[l * h];
            v = new float[l * h];
            b = new float[l * h];
            piece = new int[l * h];
            Arrays.fill(piece, -1);
        }

        /** Un triangle de la face, le plus proche devant ; les points troués de son image laissent voir derrière. */
        void triangle(Face f, float[] x, float[] y, float[] w, int a, int b2, int c, float force) {
            float ex = x[b2] - x[a], ey = y[b2] - y[a], gx = x[c] - x[a], gy = y[c] - y[a], det = ex * gy - gx * ey;
            if (Math.abs(det) < 1e-6f) return;
            int i0 = Math.max(0, (int) Math.floor(Math.min(x[a], Math.min(x[b2], x[c])) - 0.5f));
            int i1 = Math.min(l - 1, (int) Math.ceil(Math.max(x[a], Math.max(x[b2], x[c])) - 0.5f));
            int j0 = Math.max(0, (int) Math.floor(Math.min(y[a], Math.min(y[b2], y[c])) - 0.5f));
            int j1 = Math.min(h - 1, (int) Math.ceil(Math.max(y[a], Math.max(y[b2], y[c])) - 0.5f));
            int il = f.image.largeur(), ih = f.image.hauteur();
            for (int j = j0; j <= j1; j++) {
                for (int i = i0; i <= i1; i++) {
                    float px = i + 0.5f - x[a], py = j + 0.5f - y[a];
                    float tb = (px * gy - gx * py) / det, tc = (ex * py - px * ey) / det, ta = 1 - tb - tc;
                    if (ta < -1e-4f || tb < -1e-4f || tc < -1e-4f) continue;
                    float pz = ta * w[a] + tb * w[b2] + tc * w[c];
                    int q = j * l + i;
                    if (piece[q] >= 0 && pz <= z[q] + 1e-5f) continue;
                    int u = Math.max(0, Math.min(il - 1, (int) Math.floor(ta * f.uv[a * 2] + tb * f.uv[b2 * 2] + tc * f.uv[c * 2])));
                    int s = Math.max(0, Math.min(ih - 1, (int) Math.floor(ta * f.uv[a * 2 + 1] + tb * f.uv[b2 * 2 + 1] + tc * f.uv[c * 2 + 1])));
                    int e = f.image.point(u, s);
                    if (e >>> 24 < 128) continue;
                    z[q] = pz;
                    piece[q] = f.piece;
                    r[q] = (e >> 16 & 255) * force * (ta * f.rvb[a * 3] + tb * f.rvb[b2 * 3] + tc * f.rvb[c * 3]);
                    v[q] = (e >> 8 & 255) * force * (ta * f.rvb[a * 3 + 1] + tb * f.rvb[b2 * 3 + 1] + tc * f.rvb[c * 3 + 1]);
                    b[q] = (e & 255) * force * (ta * f.rvb[a * 3 + 2] + tb * f.rvb[b2 * 3 + 2] + tc * f.rvb[c * 3 + 2]);
                }
            }
        }
    }

    /**
     * Range les photos dans une image de {@code largeur} points, par bandes, les plus hautes d'abord. Rend la hauteur utilisée ; une photo qui ne
     * tient pas (x = -1) laisse son modèle entier.
     */
    public static int ranger(List<Carte> cartes, int largeur, int hauteur) {
        List<Carte> l = new ArrayList<>(cartes);
        l.sort((a, b) -> a.hauteur != b.hauteur ? b.hauteur - a.hauteur : b.largeur - a.largeur);
        int x = 0, y = 0, bande = 0;
        for (Carte c : l) {
            if (x + c.largeur > largeur) {
                x = 0;
                y += bande;
                bande = 0;
            }
            if (y + c.hauteur > hauteur) {
                c.x = -1;
                continue;
            }
            c.x = x;
            c.y = y;
            x += c.largeur;
            bande = Math.max(bande, c.hauteur);
        }
        return y + bande;
    }

    /**
     * Image réduite de moitié, sans perdre les pièces fines (pieds, montants) : un point reste plein si deux des quatre le sont ; sa couleur est
     * la moyenne des points pleins.
     */
    public static int[] reduire(int[] image, int l, int h) {
        int nl = Math.max(1, l / 2), nh = Math.max(1, h / 2);
        int[] o = new int[nl * nh];
        for (int j = 0; j < nh; j++) {
            for (int i = 0; i < nl; i++) {
                int r = 0, v = 0, b = 0, n = 0;
                for (int k = 0; k < 4; k++) {
                    int e = image[Math.min(h - 1, j * 2 + (k >> 1)) * l + Math.min(l - 1, i * 2 + (k & 1))];
                    if (e >>> 24 == 0) continue;
                    r += e >> 16 & 255;
                    v += e >> 8 & 255;
                    b += e & 255;
                    n++;
                }
                if (n >= 2) o[j * nl + i] = 0xFF000000 | r / n << 16 | v / n << 8 | b / n;
            }
        }
        return o;
    }
}
