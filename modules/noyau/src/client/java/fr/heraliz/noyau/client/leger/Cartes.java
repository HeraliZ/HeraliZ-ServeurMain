package fr.heraliz.noyau.client.leger;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.BitSet;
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
 * On ne voit jamais à travers ({@link #boucher}) : vu de biais, il resterait des trous entre les photos, et un joueur caché derrière se verrait. Quelques
 * vraies faces du modèle les bouchent ; si elles n'y suffisent pas, l'objet reste entier.
 * <p>
 * Java pur, sans Minecraft : le même calcul sert au jeu (au chargement des ressources, {@link Legers}) et à l'aperçu hors du jeu.
 */
public final class Cartes {
    private Cartes() {}

    /** Côtés des photos : multiples de 8 (les réductions d'image 1 à 3 ne mélangent pas deux photos voisines), 128 au plus. */
    static final int PAS = 8, COTE_MAX = 128;
    /** Points de photo au plus par face que la version légère fait gagner. */
    private static final int CHER = 350;
    /** Essais par point d'image et par axe. */
    private static final int N = 3;
    /** Écart (blocs) au-delà duquel une pièce est « loin derrière » la photo. */
    private static final float ECART = 0.3f;
    /** Deux photos pour un même côté si elles rapprochent ce qu'on voit de sa vraie place d'au moins ça, en moyenne (blocs). */
    private static final float GAIN = 0.05f;
    /**
     * Voit-on à travers ? Petit dessin de l'objet ({@code DESSIN} points au plus) sous {@code TOURS} angles tout autour et à ces hauteurs (degrés). Trou permis :
     * {@code TROU} blocs carrés, à plus de {@code BORD} blocs du contour. Vraies faces ajoutées au plus pour les boucher : {@code BOUCHONS}.
     */
    private static final int DESSIN = 72, TOURS = 12, BOUCHONS = 20;
    private static final float[] HAUTEURS = {-10, 2, 18, 40};
    private static final float TROU = 0.02f, BORD = 0.12f;
    /** Surface visible (blocs carrés) à partir de laquelle un objet peut cacher un joueur, même couché : il ne disparaît jamais. */
    private static final float CACHETTE = 0.3f;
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
        /** Son image est-elle pleine (1), trouée (0), toute transparente (-1, une vitre) ? */
        private int plein = 1;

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

    /** Gabarit : grand (un joueur peut s'y cacher, même couché : toujours dessiné), petit, ou à plat (papiers, plaque, câbles : une épaisseur de rien). */
    public enum Gabarit { GRAND, PETIT, PLAT }

    /**
     * Ce qui remplace le modèle de loin : ses photos, ses faces lumineuses et celles qui bouchent les trous ({@link #boucher}), gardées telles quelles. Sans
     * photo, le modèle entier reste : il a déjà trop peu de faces pour y gagner, ou on verrait à travers ({@code troue}). {@code taille} : sa plus
     * grande longueur (blocs).
     */
    public record Version(List<Carte> cartes, List<Face> lumieres, List<Face> bouchons, Gabarit gabarit, float taille, boolean troue) {
        public int faces() {
            return cartes.size() + lumieres.size() + bouchons.size();
        }
    }

    /**
     * Version légère de ce modèle ; {@code finesse} : points d'image par bloc (à 24 blocs, un bloc fait 32 points à l'écran en 1080p). Un grand objet se
     * regarde de plus loin : jusqu'à un tiers de points en moins. Une photo qui prendrait trop de place pour ce qu'elle fait gagner n'est pas faite.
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
        Gabarit gabarit = h <= 0.2f && bas < 0.1f ? Gabarit.PLAT : Math.max(Math.max(l, p) * h, l * p * 0.5f) >= CACHETTE ? Gabarit.GRAND : Gabarit.PETIT;
        float taille = Math.max(h, Math.max(l, p));
        Version entier = new Version(List.of(), List.of(), List.of(), gabarit, taille, false);
        if (faces.size() <= 8) return entier;
        int fin = Math.round(finesse * Math.max(0.667f, Math.min(1, (float) Math.sqrt(2 / taille))));
        boolean ombre = ombrees * 2 >= faces.size();
        int pieces = pieces(faces);
        Vue[] vues = new Vue[6];
        for (int cote = 0; cote < 6; cote++) {
            if (cote == 0 && bas < 0.3f) continue;            // posé par terre : personne ne voit le dessous
            vues[cote] = Vue.prendre(faces, pieces, cote, ombre, null, fin);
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
            if (sans != null) vues[cote] = Vue.prendre(faces, pieces, cote, ombre, sans, fin);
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
            if (vue < CACHETTE) gabarit = Gabarit.PETIT;
        }
        List<Face> lumieres = new ArrayList<>();
        for (Face f : faces) if (f.lumineuse && f.aire() > 0.02f) lumieres.add(f);
        lumieres.sort((a, b) -> Float.compare(b.aire(), a.aire()));
        while (lumieres.size() > 2) lumieres.remove(lumieres.size() - 1);
        int points = 0, simples = cartes.size() + lumieres.size();
        for (Carte c : cartes) points += c.largeur * c.hauteur;
        if (simples * 2 > faces.size() || points > CHER * (faces.size() - simples)) return entier;
        List<Face> bouchons = boucher(faces, cartes, lumieres, min, max);
        if (bouchons == null) return new Version(List.of(), List.of(), List.of(), Gabarit.GRAND, taille, true);
        Version v = new Version(cartes, lumieres, bouchons, gabarit, taille, false);
        return v.faces() * 2 <= faces.size() ? v : entier;
    }

    /**
     * Vraies faces du modèle à garder pour qu'on ne voie jamais à travers sa version légère : à chaque tour, celle qui bouche le plus de ce qui reste ouvert,
     * tous angles réunis. Null : il en faudrait trop.
     */
    private static List<Face> boucher(List<Face> faces, List<Carte> cartes, List<Face> lumieres, float[] min, float[] max) {
        float[] centre = {(min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2};
        float a = max[0] - min[0], b = max[1] - min[1], c = max[2] - min[2], points = Math.min(28, DESSIN / (float) Math.sqrt(a * a + b * b + c * c));
        int t = DESSIN + 4, bord = (int) Math.ceil(BORD * points), permis = Math.round(TROU * points * points), ouverts = 0;
        // par face : numéros des points ouverts qu'elle boucherait ; par angle : premier numéro
        for (Face f : faces) f.plein = plein(f);
        int[][] listes = new int[faces.size()][];
        int[] tailles = new int[faces.size()], debuts = new int[TOURS * HAUTEURS.length + 1];
        float[] x = new float[4], y = new float[4];
        for (int k = 0; k < TOURS * HAUTEURS.length; k++) {
            debuts[k] = ouverts;
            int rang = k / TOURS;
            double tour = Math.PI * 2 * (k % TOURS + (rang & 1) * 0.5 + 0.02) / TOURS, haut = Math.toRadians(HAUTEURS[rang]);
            float[] d = {(float) (Math.cos(tour) * Math.cos(haut)), (float) Math.sin(haut), (float) (Math.sin(tour) * Math.cos(haut))};
            float[] u = {(float) -Math.sin(tour), 0, (float) Math.cos(tour)}, w = {d[1] * u[2], d[2] * u[0] - d[0] * u[2], -d[1] * u[0]};
            boolean[] entier = new boolean[t * t], leger = new boolean[t * t];
            for (Face f : faces) if (f.plein >= 0 && f.vers(d) > 0) remplir(f.p, null, f, u, w, centre, points, t, entier, x, y);
            for (Carte f : cartes) if (produit(NORMALE[f.cote], d, 0) > 0) remplir(f.p, f, null, u, w, centre, points, t, leger, x, y);
            for (Face f : lumieres) if (f.plein >= 0 && f.vers(d) > 0) remplir(f.p, null, f, u, w, centre, points, t, leger, x, y);
            // ouvert : dans l'objet, loin de son contour, et sans photo à un point près
            boolean[] dedans = entier;
            for (int i = 0; i < bord; i++) dedans = reduit(dedans, t);
            int[] numero = new int[t * t];
            int ici = 0;
            for (int q = t; q < t * t - t; q++) {
                if (!dedans[q] || leger[q] || leger[q - 1] || leger[q + 1] || leger[q - t] || leger[q + t]) continue;
                numero[q] = ouverts + ++ici;
            }
            if (ici <= permis) continue;
            ouverts += ici;
            for (int i = 0; i < listes.length; i++) {
                Face f = faces.get(i);
                if (f.plein < 0 || f.vers(d) <= 0) continue;
                boolean[] seule = new boolean[t * t];
                remplir(f.p, null, f, u, w, centre, points, t, seule, x, y);
                for (int q = t; q < t * t - t; q++) {
                    if (numero[q] == 0 || !(seule[q] || seule[q - 1] || seule[q + 1] || seule[q - t] || seule[q + t])) continue;
                    if (listes[i] == null) listes[i] = new int[64];
                    else if (tailles[i] == listes[i].length) listes[i] = Arrays.copyOf(listes[i], tailles[i] * 2);
                    listes[i][tailles[i]++] = numero[q] - 1;
                }
            }
        }
        debuts[debuts.length - 1] = ouverts;
        List<Face> out = new ArrayList<>();
        BitSet bouches = new BitSet(ouverts);
        while (true) {
            boolean reste = false;
            for (int k = 0; k + 1 < debuts.length && !reste; k++) {
                int n = debuts[k + 1] - debuts[k];
                reste = n > permis && n - bouches.get(debuts[k], debuts[k + 1]).cardinality() > permis;
            }
            if (!reste) return out;
            if (out.size() == BOUCHONS) return null;
            int mieux = -1, gain = 0;
            for (int i = 0; i < listes.length; i++) {
                if (tailles[i] <= gain) continue;
                int g = 0;
                for (int j = 0; j < tailles[i]; j++) if (!bouches.get(listes[i][j])) g++;
                if (g > gain) {
                    gain = g;
                    mieux = i;
                }
            }
            if (mieux < 0) return null;
            for (int j = 0; j < tailles[mieux]; j++) bouches.set(listes[mieux][j]);
            tailles[mieux] = 0;
            out.add(faces.get(mieux));
        }
    }

    private static int plein(Face f) {
        int trous = 0;
        for (int j = 0; j < 6; j++) {
            for (int i = 0; i < 6; i++) {
                float a = (i + 0.5f) / 6, b = (j + 0.5f) / 6;
                if (!opaque(f, (1 - a) * (1 - b), (1 - a) * b, a * b, a * (1 - b))) trous++;
            }
        }
        return trous == 0 ? 1 : trous == 36 ? -1 : 0;
    }

    /** Point de son image à ces parts de ses quatre coins : opaque ? */
    private static boolean opaque(Face f, float a, float b, float c, float d) {
        int u = (int) Math.floor(a * f.uv[0] + b * f.uv[2] + c * f.uv[4] + d * f.uv[6]), v = (int) Math.floor(a * f.uv[1] + b * f.uv[3] + c * f.uv[5] + d * f.uv[7]);
        return f.image.point(Math.max(0, Math.min(f.image.largeur() - 1, u)), Math.max(0, Math.min(f.image.hauteur() - 1, v))) >>> 24 >= 128;
    }

    /** Dessine un quadrilatère de la photo ou de la face, vu dans le plan de u (droite) et w (haut) ; les points transparents de son image laissent passer. */
    private static void remplir(float[] p, Carte photo, Face face, float[] u, float[] w, float[] centre, float points, int t, boolean[] out, float[] x, float[] y) {
        for (int k = 0; k < 4; k++) {
            float a = p[k * 3] - centre[0], b = p[k * 3 + 1] - centre[1], c = p[k * 3 + 2] - centre[2];
            x[k] = (a * u[0] + b * u[1] + c * u[2]) * points + t / 2f;
            y[k] = t / 2f - (a * w[0] + b * w[1] + c * w[2]) * points;
        }
        for (int m = 1; m < 3; m++) {
            float ex = x[m] - x[0], ey = y[m] - y[0], gx = x[m + 1] - x[0], gy = y[m + 1] - y[0], det = ex * gy - gx * ey;
            if (Math.abs(det) < 1e-6f) continue;
            int i0 = Math.max(0, (int) Math.floor(Math.min(x[0], Math.min(x[m], x[m + 1])))), i1 = Math.min(t - 1, (int) Math.ceil(Math.max(x[0], Math.max(x[m], x[m + 1]))));
            int j0 = Math.max(0, (int) Math.floor(Math.min(y[0], Math.min(y[m], y[m + 1])))), j1 = Math.min(t - 1, (int) Math.ceil(Math.max(y[0], Math.max(y[m], y[m + 1]))));
            for (int j = j0; j <= j1; j++) {
                for (int i = i0; i <= i1; i++) {
                    float px = i + 0.5f - x[0], py = j + 0.5f - y[0], tb = (px * gy - gx * py) / det, tc = (ex * py - px * ey) / det;
                    if (tb < -1e-4f || tc < -1e-4f || tb + tc > 1.0001f) continue;
                    if (photo != null) {
                        // coins : haut gauche, bas gauche, bas droit, haut droit
                        float droite = m == 1 ? tc : tb + tc, bas = m == 1 ? tb + tc : tb;
                        int l = Math.min(photo.largeur - 1, (int) (droite * photo.largeur)), h = Math.min(photo.hauteur - 1, (int) (bas * photo.hauteur));
                        if (photo.image[Math.max(0, h) * photo.largeur + Math.max(0, l)] == 0) continue;
                    } else if (face.plein == 0 && !opaque(face, 1 - tb - tc, m == 1 ? tb : 0, m == 1 ? tc : tb, m == 1 ? 0 : tc)) {
                        continue;
                    }
                    out[j * t + i] = true;
                }
            }
        }
    }

    /** Sans le tour d'un point. */
    private static boolean[] reduit(boolean[] m, int t) {
        boolean[] o = new boolean[m.length];
        for (int q = t; q < m.length - t; q++) o[q] = m[q] && m[q - 1] && m[q + 1] && m[q - t] && m[q + t];
        return o;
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
        /** Profondeur de la photo ; de celle du fond, et limite entre les deux (NaN : une seule photo). */
        float plan, fondPlan, coupe = Float.NaN;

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
            if (vus > 0) poser();
        }

        /**
         * Où poser la photo : à la profondeur médiane, celle qui décale le moins ce qu'on voit. Deux photos ({@link #coupe}) quand l'objet a deux
         * profondeurs franches (dossier et assise, façade et fond de niche) et que l'écart gagné le vaut.
         */
        private void poser() {
            float zmin = Float.MAX_VALUE, zmax = -Float.MAX_VALUE;
            for (float v : prof) {
                if (Float.isNaN(v)) continue;
                zmin = Math.min(zmin, v);
                zmax = Math.max(zmax, v);
            }
            float etendue = Math.max(1e-4f, zmax - zmin);
            int cases = Math.min(96, Math.max(1, (int) Math.ceil(etendue * 32)));
            int[] nombre = new int[cases];
            double[] somme = new double[cases];
            for (float v : prof) {
                if (Float.isNaN(v)) continue;
                int k = Math.min(cases - 1, (int) ((v - zmin) / etendue * cases));
                nombre[k]++;
                somme[k] += v;
            }
            double[] un = mediane(nombre, somme, 0, cases);
            plan = (float) un[0];
            double mieux = un[1] - GAIN * vus;
            for (int c = 1; c < cases; c++) {
                double[] derriere = mediane(nombre, somme, 0, c), devant = mediane(nombre, somme, c, cases);
                if (derriere[1] + devant[1] >= mieux || Math.min(derriere[2], devant[2]) * 12 < vus) continue;
                mieux = derriere[1] + devant[1];
                plan = (float) devant[0];
                fondPlan = (float) derriere[0];
                coupe = zmin + etendue * c / cases;
            }
        }

        /** Profondeur médiane des points rangés dans les cases [de, a[, somme de leurs écarts à elle, nombre de points. */
        private static double[] mediane(int[] nombre, double[] somme, int de, int a) {
            int total = 0;
            for (int k = de; k < a; k++) total += nombre[k];
            if (total == 0) return new double[]{0, 0, 0};
            int reste = total / 2, m = de;
            while (reste >= nombre[m]) reste -= nombre[m++];
            double z = somme[m] / nombre[m], e = 0;
            for (int k = de; k < a; k++) if (nombre[k] > 0) e += Math.abs(somme[k] - z * nombre[k]);
            return new double[]{z, e, total};
        }

        /** Une photo, ou deux ({@link #poser}). */
        void cartes(List<Carte> out) {
            if (!Float.isNaN(coupe)) ajouter(out, -Float.MAX_VALUE, coupe, fondPlan, plan - fondPlan);
            else oublier(plan - ECART);
            ajouter(out, Float.isNaN(coupe) ? -Float.MAX_VALUE : coupe, Float.MAX_VALUE, plan, 0);
        }

        /**
         * Petits morceaux loin derrière la photo : gardés s'ils bouchent un trou de l'objet (fond d'une niche), retirés s'ils dépassent à côté (débris au
         * pied d'un meuble vu d'en haut) : la photo les ferait flotter.
         */
        private void oublier(float limite) {
            int[] file = new int[l * h];
            boolean[] vu = new boolean[l * h];
            for (int q0 = 0; q0 < vu.length; q0++) {
                if (vu[q0] || !(prof[q0] < limite)) continue;
                int n = 0, bord = 0, tour = 0;
                file[n++] = q0;
                vu[q0] = true;
                for (int k = 0; k < n; k++) {
                    int q = file[k], i = q % l, j = q / l;
                    for (int c = 0; c < 4; c++) {
                        int u = i + (c == 0 ? 1 : c == 1 ? -1 : 0), w = j + (c == 2 ? 1 : c == 3 ? -1 : 0), v = w * l + u;
                        boolean dehors = u < 0 || w < 0 || u >= l || w >= h || Float.isNaN(prof[v]);
                        if (dehors || prof[v] >= limite) {
                            tour++;
                            if (dehors) bord++;
                        } else if (!vu[v]) {
                            vu[v] = true;
                            file[n++] = v;
                        }
                    }
                }
                if (bord * 3 <= tour) continue;
                for (int k = 0; k < n; k++) {
                    prof[file[k]] = Float.NaN;
                    image[file[k]] = 0;
                }
                vus -= n;
            }
        }

        /**
         * Les points de profondeur [de, a[, recadrés, sur une face posée à {@code d}. Photo de fond, à {@code derriere} blocs de la première : prolongée
         * d'autant sous celle-ci, sinon on verrait au travers de l'objet dès qu'on le regarde un peu de côté.
         */
        private void ajouter(List<Carte> out, float de, float a, float d, float derriere) {
            int[] couleur = new int[l * h], file = new int[l * h];
            int n0 = 0;
            for (int q = 0; q < couleur.length; q++) {
                if (!(prof[q] >= de && prof[q] < a)) continue;
                couleur[q] = image[q];
                file[n0++] = q;
            }
            int vrais = n0, debut = 0;
            for (int m = (int) Math.ceil(derriere / Math.min(pasX, pasY)); m > 0 && debut < n0; m--) {
                int fin = n0;
                for (int k = debut; k < fin; k++) {
                    int q = file[k];
                    for (int c = 0; c < 4; c++) {
                        int v = c == 0 ? q + 1 : c == 1 ? q - 1 : c == 2 ? q + l : q - l;
                        if (v < 0 || v >= couleur.length || c < 2 && v / l != q / l || couleur[v] != 0 || !(prof[v] >= a)) continue;
                        couleur[v] = couleur[q];
                        file[n0++] = v;
                    }
                }
                debut = fin;
            }
            int i0 = l, i1 = -1, j0 = h, j1 = -1;
            for (int j = 0; j < h; j++) {
                for (int i = 0; i < l; i++) {
                    if (couleur[j * l + i] == 0) continue;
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
            for (int j = 0; j < c.hauteur; j++) {
                for (int i = 0; i < c.largeur; i++) {
                    int e = couleur[(j0 + j) * l + i0 + i];
                    c.image[j * c.largeur + i] = e;
                    c.pleine &= e != 0;
                }
            }
            c.aire = vrais * pasX * pasY;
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
     * Place réservée aux photos : chacune se pose le plus bas possible sur ce qui est déjà rangé (ligne d'horizon, par colonnes de {@link #PAS} points).
     * Elles arrivent au fil du calcul, par petits lots : les étagères d'avant perdaient un tiers de la place.
     */
    public static final class Place {
        private final int hauteur;
        private final int[] horizon;
        /** Points occupés, photos rangées, photos refusées faute de place. */
        public long points;
        public int rangees, refusees;

        public Place(int largeur, int hauteur) {
            this.hauteur = hauteur;
            horizon = new int[largeur / PAS];
        }

        /** Un lot de photos : les plus hautes d'abord. Une photo refusée a x = -1. */
        public void ranger(List<Carte> cartes) {
            List<Carte> l = new ArrayList<>(cartes);
            l.sort((a, b) -> a.hauteur != b.hauteur ? b.hauteur - a.hauteur : b.largeur - a.largeur);
            for (Carte c : l) poser(c);
        }

        private void poser(Carte c) {
            int w = (c.largeur + PAS - 1) / PAS, bas = hauteur - c.hauteur + 1, ou = -1;
            for (int x = 0; x + w <= horizon.length; x++) {
                int h = 0;
                for (int k = x; k < x + w && h < bas; k++) h = Math.max(h, horizon[k]);
                if (h < bas) {
                    bas = h;
                    ou = x;
                }
            }
            c.x = ou < 0 ? -1 : ou * PAS;
            if (ou < 0) {
                refusees++;
                return;
            }
            c.y = bas;
            Arrays.fill(horizon, ou, ou + w, bas + c.hauteur);
            points += (long) c.largeur * c.hauteur;
            rangees++;
        }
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
