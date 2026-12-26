package fr.heraliz.recolte.client.arbres;

import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import fr.heraliz.decors.bloc.Arbre;
import fr.heraliz.decors.bloc.Souche;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;

/**
 * Un arbre de la carte prêt à tomber (24/12) : les modèles de près de toutes ses cases ({@code heraliz_decors}, ceux du terrain)
 * assemblés, coupés à un demi-bloc du sol (la souche reste dans le terrain) ; dessous, le bout taillé en pointe par la hache. Fait une fois
 * par forme et par sens, au premier arbre de cette forme qui tombe ; mêmes images, mêmes couleurs que l'arbre debout, aucune texture en
 * plus.
 */
final class MaillageTronc {
    /** Entiers par sommet dans un modèle cuit de Minecraft (x y z couleur u v lumière normale), et sommets par face. */
    private static final int PAS = 8, SOMMETS = 4;
    /** Flottants gardés par sommet : x y z u v. */
    private static final int F = 5;

    /** x y z u v par sommet, dans le repère du monde, depuis le coin du bloc du pied ; quatre sommets par face. */
    private final float[] f;
    /** Couleur de chaque sommet (rvb), déjà éclairée comme dans le modèle. */
    private final int[] couleurs;
    /** Faces dont la couleur dépend de l'arbre (feuillage : un ton par arbre). */
    private final boolean[] teintees;
    /** Centre de la coupe et demi-largeur du tronc à cet endroit : la charnière de la chute. Un tronc penché a une coupe en pente. */
    final float cx, cz, rayon;
    private final float cy, penteX, penteZ;
    /** Décalage de la cime par bloc de hauteur. */
    private final float ecartX, ecartZ;
    /** Hauteur de la coupe d'un tronc droit (blocs), et du plus haut sommet. */
    static final float COUPE = Souche.COUPE / 16.0F;
    final float haut;
    /** Longueur de la pointe taillée par la hache, en rayons du tronc. */
    private static final float POINTE = 0.55F;
    /** Départ de l'arbre couché : le feuillage s'émiette d'abord, puis le tronc raccourcit de la cime au pied. */
    private static final float FEUILLES = 0.62F, SEUIL = 0.1F;

    private MaillageTronc(float[] f, int[] couleurs, boolean[] teintees, Assemblage coupe, float haut, float ecartX, float ecartZ) {
        this.f = f;
        this.couleurs = couleurs;
        this.teintees = teintees;
        this.cx = coupe.cx;
        this.cy = coupe.cy;
        this.cz = coupe.cz;
        this.rayon = coupe.rayon;
        this.penteX = coupe.penteX;
        this.penteZ = coupe.penteZ;
        this.haut = haut;
        this.ecartX = ecartX;
        this.ecartZ = ecartZ;
    }

    static MaillageTronc de(Arbre a, Direction sens) {
        Assemblage t = new Assemblage();
        Block s = a.souche();   // type Block et non Souche : le jar est renommé sans les classes des autres modules
        if (s != null) {
            t.bout(s.defaultBlockState().setValue(Souche.FACING, sens));
        }
        for (int k = 0; k < a.nombre(); k++) {
            BlockPos p = a.place(BlockPos.ZERO, sens, k);
            t.ajouter(a.etat(sens, k), p.getX(), p.getY(), p.getZ());
        }
        float haut = 1.0F;
        for (int i = 0; i < t.n; i++) {
            haut = Math.max(haut, t.f[i * F + 1]);
        }
        // de combien la cime est décalée du pied, par bloc de hauteur
        float ex = 0.0F, ez = 0.0F;
        int nb = 0;
        for (int i = 0; i < t.n; i++) {
            if (t.f[i * F + 1] > haut * 0.8F) {
                ex += t.f[i * F] - t.cx;
                ez += t.f[i * F + 2] - t.cz;
                nb++;
            }
        }
        float monte = Math.max(1, nb) * Math.max(1.0F, haut * 0.9F - t.cy);
        return new MaillageTronc(Arrays.copyOf(t.f, t.n * F), Arrays.copyOf(t.c, t.n), Arrays.copyOf(t.teintees, t.n / SOMMETS), t, haut, ex / monte, ez / monte);
    }

    /** Angle (radians) dont l'arbre penche déjà vers (dx, dz) quand il est debout : autant de moins à basculer pour être couché. */
    float penche(float dx, float dz) {
        return (float) Math.atan(ecartX * dx + ecartZ * dz);
    }

    /** Hauteur de la charnière quand l'arbre bascule vers (dx, dz) : le bord de la coupe, penchée comme le tronc. */
    float charniere(float dx, float dz) {
        return cy + (dx * penteX + dz * penteZ) * rayon;
    }

    /**
     * L'arbre envoyé une fois pour toutes à la carte graphique, au début de sa chute : ensuite, une seule commande de dessin par image,
     * quel que soit son nombre de faces (même procédé que les rails du train). {@code ton} : couleur du feuillage de cet arbre (rvb) ;
     * {@code lumiere} : celle de sa place. Null si le tampon commun de Minecraft est déjà pris (à refaire à l'image suivante).
     */
    @Nullable
    VertexBuffer envoyer(int ton, int lumiere) {
        BufferBuilder bb = Tesselator.getInstance().getBuilder();
        if (bb.building()) {
            return null;
        }
        bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.BLOCK);
        for (int i = 0, o = 0; i < couleurs.length; i++, o += F) {
            int c = teinte(couleurs[i], teintees[i >> 2] ? ton : -1);
            bb.vertex(f[o], f[o + 1], f[o + 2]).color(c & 255, c >> 8 & 255, c >> 16 & 255, 255).uv(f[o + 3], f[o + 4]).uv2(lumiere)
                    .normal(0.0F, 1.0F, 0.0F).endVertex();
        }
        return fermer(bb);
    }

    /**
     * Le même, prêt à s'émietter ({@link #opacite}) : chaque face est coupée en petits morceaux, et l'opacité de chaque point dit quand il
     * part. Rien n'est jamais à moitié transparent (un fondu donnait un feuillage gris) : un point est dessiné, ou ne l'est plus. De loin
     * ({@code pres} faux), les faces ne sont pas coupées : elles se vident d'un bord à l'autre, sans un triangle de plus que l'arbre entier.
     */
    @Nullable
    VertexBuffer envoyerEnMiettes(int ton, int lumiere, boolean pres) {
        BufferBuilder bb = Tesselator.getInstance().getBuilder();
        if (bb.building()) {
            return null;
        }
        bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.BLOCK);
        float[] g = new float[16 * (F + 1)];
        int[] cg = new int[16];
        for (int q = 0; q < teintees.length; q++) {
            boolean feuille = teintees[q];
            int m = !pres ? 1 : feuille ? 3 : 2, t = feuille ? ton : -1;
            for (int j = 0; j <= m; j++) {
                for (int i = 0; i <= m; i++) {
                    point(q, (float) i / m, (float) j / m, feuille, t, g, cg, j * (m + 1) + i);
                }
            }
            for (int j = 0; j < m; j++) {
                for (int i = 0; i < m; i++) {
                    int k = j * (m + 1) + i;
                    sommet(bb, g, cg, k, lumiere);
                    sommet(bb, g, cg, k + 1, lumiere);
                    sommet(bb, g, cg, k + m + 2, lumiere);
                    sommet(bb, g, cg, k + m + 1, lumiere);
                }
            }
        }
        return fermer(bb);
    }

    /** Opacité à donner au dessin ({@code setShaderColor}) quand l'arbre en miettes en est à {@code part} (0 : entier, 1 : parti). */
    static float opacite(float part) {
        return SEUIL / (SEUIL + (1.0F - SEUIL) * part);
    }

    /** Le point (u, v) de la face q, entre ses quatre sommets, avec l'heure de son départ. */
    private void point(int q, float u, float v, boolean feuille, int ton, float[] g, int[] cg, int k) {
        float[] poids = {(1.0F - u) * (1.0F - v), u * (1.0F - v), u * v, (1.0F - u) * v};
        int o = k * (F + 1);
        float ro = 0.0F, ve = 0.0F, bl = 0.0F;
        Arrays.fill(g, o, o + F, 0.0F);
        for (int s = 0; s < SOMMETS; s++) {
            int a = (q * SOMMETS + s) * F, c = couleurs[q * SOMMETS + s];
            for (int d = 0; d < F; d++) {
                g[o + d] += f[a + d] * poids[s];
            }
            ro += (c & 255) * poids[s];
            ve += (c >> 8 & 255) * poids[s];
            bl += (c >> 16 & 255) * poids[s];
        }
        cg[k] = teinte(Math.round(ro) | Math.round(ve) << 8 | Math.round(bl) << 16, ton);
        float h = Mth.clamp((bruit(g[o] * 1.3F, g[o + 1] * 1.3F, g[o + 2] * 1.3F) - 0.15F) / 0.7F, 0.0F, 1.0F);
        float cime = Mth.clamp((g[o + 1] - COUPE) / Math.max(1.0F, haut - COUPE), 0.0F, 1.0F);
        float depart = feuille ? h * FEUILLES : Mth.clamp(1.04F - FEUILLES * cime - 0.08F * h, 0.0F, 1.0F);
        g[o + F] = Math.max(SEUIL + 0.004F, SEUIL + (1.0F - SEUIL) * depart);
    }

    private static void sommet(BufferBuilder bb, float[] g, int[] cg, int k, int lumiere) {
        int o = k * (F + 1), c = cg[k];
        bb.vertex(g[o], g[o + 1], g[o + 2]).color(c & 255, c >> 8 & 255, c >> 16 & 255, Math.round(g[o + F] * 255.0F)).uv(g[o + 3], g[o + 4]).uv2(lumiere)
                .normal(0.0F, 1.0F, 0.0F).endVertex();
    }

    private static VertexBuffer fermer(BufferBuilder bb) {
        VertexBuffer t = new VertexBuffer(VertexBuffer.Usage.STATIC);
        t.bind();
        t.upload(bb.end());
        VertexBuffer.unbind();
        return t;
    }

    /** Couleur d'un sommet (rouge dans l'octet bas) multipliée par le ton du feuillage (rvb) ; -1 : telle quelle. */
    private static int teinte(int c, int ton) {
        return ton == -1 ? c : (c & 255) * (ton >> 16 & 255) / 255 | (c >> 8 & 255) * (ton >> 8 & 255) / 255 << 8 | (c >> 16 & 255) * (ton & 255) / 255 << 16;
    }

    /** Hasard lisse entre 0 et 1, toujours le même au même endroit de l'arbre. */
    private static float bruit(float x, float y, float z) {
        int i = Mth.floor(x), j = Mth.floor(y), k = Mth.floor(z);
        float a = lisse(x - i), b = lisse(y - j), c = lisse(z - k), r = 0.0F;
        for (int q = 0; q < 8; q++) {
            int di = q & 1, dj = q >> 1 & 1, dk = q >> 2;
            r += hasard(i + di, j + dj, k + dk) * (di == 1 ? a : 1.0F - a) * (dj == 1 ? b : 1.0F - b) * (dk == 1 ? c : 1.0F - c);
        }
        return r;
    }

    private static float lisse(float t) {
        return t * t * (3.0F - 2.0F * t);
    }

    private static float hasard(int i, int j, int k) {
        int h = i * 374761393 + j * 668265263 + k * 1274126177;
        h = (h ^ h >>> 13) * 1103515245;
        return ((h ^ h >>> 16) & 0xFFFF) / 65535.0F;
    }

    /** Les faces de tous les modèles, coupées là où la souche s'arrête. */
    private static final class Assemblage {
        private static final RandomSource ALEA = RandomSource.create();
        float[] f = new float[2048 * F];
        int[] c = new int[2048];
        boolean[] teintees = new boolean[512];
        int n;
        /** La coupe : son centre, sa demi-largeur, sa pente ; au milieu du bloc et à plat si la souche n'en dit rien. */
        float cx = 0.5F, cy = COUPE, cz = 0.5F, rayon = 0.25F, penteX, penteZ;
        // une face en cours de coupe : cinq sommets au plus
        private final float[] pf = new float[5 * F];
        private final int[] pc = new int[5];

        void ajouter(BlockState s, float dx, float dy, float dz) {
            for (BakedQuad q : faces(s)) {
                face(q, dx, dy, dz);
            }
        }

        private static List<BakedQuad> faces(BlockState s) {
            BakedModel modele = Minecraft.getInstance().getBlockRenderer().getBlockModel(s);
            ALEA.setSeed(42L);
            List<BakedQuad> l = new ArrayList<>(modele.getQuads(s, null, ALEA));
            for (Direction d : Direction.values()) {
                ALEA.setSeed(42L);
                l.addAll(modele.getQuads(s, d, ALEA));
            }
            l.removeIf(q -> q.getVertices().length < PAS * SOMMETS);
            return l;
        }

        /**
         * Le bout du tronc, taillé à la hache : une pointe à facettes sous la coupe, dans le bois du dessus de la souche (mêmes cernes), chaque
         * facette avec sa clarté. Un disque plat, copie de la souche, se voyait trop quand le tronc couché le montre de face. Le dessus de
         * la souche dit aussi où passe la coupe : à plat à un demi-bloc du sol, en pente pour un tronc penché.
         */
        void bout(BlockState souche) {
            // contour du dessus de la souche : x, y, z, u, v de chaque coin, une fois chacun
            List<float[]> coins = new ArrayList<>();
            List<Integer> bois = new ArrayList<>();
            for (BakedQuad q : faces(souche)) {
                int[] v = q.getVertices();
                if (!dessus(v)) {
                    continue;   // l'écorce
                }
                for (int i = 0; i < SOMMETS; i++) {
                    int o = i * PAS;
                    float x = Float.intBitsToFloat(v[o]), z = Float.intBitsToFloat(v[o + 2]);
                    if (coins.stream().noneMatch(p -> Math.abs(p[0] - x) + Math.abs(p[2] - z) < 0.01F)) {
                        coins.add(new float[]{x, Float.intBitsToFloat(v[o + 1]), z, Float.intBitsToFloat(v[o + 4]), Float.intBitsToFloat(v[o + 5]), coins.size()});
                        bois.add(v[o + 3]);
                    }
                }
            }
            int nb = coins.size();
            if (nb < 3) {
                return;   // coupe à plat, au milieu du bloc
            }
            float x0 = 9.0F, x1 = -9.0F, z0 = 9.0F, z1 = -9.0F, u = 0.0F, w = 0.0F;
            cy = 0.0F;
            for (float[] p : coins) {
                x0 = Math.min(x0, p[0]);
                x1 = Math.max(x1, p[0]);
                z0 = Math.min(z0, p[2]);
                z1 = Math.max(z1, p[2]);
                cy += p[1] / nb;
                u += p[3] / nb;
                w += p[4] / nb;
            }
            cx = (x0 + x1) / 2.0F;
            cz = (z0 + z1) / 2.0F;
            rayon = Math.max(0.05F, Math.max(x1 - x0, z1 - z0) / 2.0F);
            // pente du dessus : la droite qui passe au mieux par ses coins, dans chaque sens
            float xx = 0.0F, zz = 0.0F, xy = 0.0F, zy = 0.0F;
            for (float[] p : coins) {
                xx += (p[0] - cx) * (p[0] - cx);
                zz += (p[2] - cz) * (p[2] - cz);
                xy += (p[0] - cx) * (p[1] - cy);
                zy += (p[2] - cz) * (p[1] - cy);
            }
            penteX = xx < 1.0E-4F ? 0.0F : xy / xx;
            penteZ = zz < 1.0E-4F ? 0.0F : zy / zz;
            coins.sort(Comparator.comparingDouble(p -> Math.atan2(p[2] - cz, p[0] - cx)));
            float pointe = rayon * POINTE / (float) Math.sqrt(1.0F + penteX * penteX + penteZ * penteZ);
            for (int i = 0; i < nb; i++) {
                float[] a = coins.get(i), b = coins.get((i + 1) % nb);
                double angle = Math.atan2((a[2] + b[2]) / 2.0F - cz, (a[0] + b[0]) / 2.0F - cx);
                float clarte = 0.7F + 0.2F * (float) Math.cos(angle - 0.9) + (i % 2 == 0 ? -0.05F : 0.05F);
                coin(0, cx + penteX * pointe, cy - pointe, cz + penteZ * pointe, u, w, assombrir(bois.get((int) a[5]), clarte * 0.82F));
                coin(1, a[0], a[1], a[2], a[3], a[4], assombrir(bois.get((int) a[5]), clarte));
                coin(2, b[0], b[1], b[2], b[3], b[4], assombrir(bois.get((int) b[5]), clarte));
                poser(0, 1, 2, 2, false);
            }
        }

        /** Face du dessus de la souche : tournée vers le ciel, vers un demi-bloc du sol. */
        private static boolean dessus(int[] v) {
            float[] p = new float[9];
            float y = 0.0F;
            for (int i = 0; i < SOMMETS; i++) {
                y += Float.intBitsToFloat(v[i * PAS + 1]) / SOMMETS;
                for (int d = 0; d < 3 && i < 3; d++) {
                    p[i * 3 + d] = Float.intBitsToFloat(v[i * PAS + d]);
                }
            }
            float ax = p[3] - p[0], ay = p[4] - p[1], az = p[5] - p[2], bx = p[6] - p[0], by = p[7] - p[1], bz = p[8] - p[2];
            float nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx;
            return y > 0.3F && y < 0.9F && ny > 0.6F * (float) Math.sqrt(nx * nx + ny * ny + nz * nz);
        }

        /** Hauteur au-dessus de la coupe (en dessous : négatif). */
        private float surLaCoupe(float x, float y, float z) {
            return y - cy - (x - cx) * penteX - (z - cz) * penteZ;
        }

        private void coin(int k, float x, float y, float z, float u, float v, int couleur) {
            int o = k * F;
            pf[o] = x;
            pf[o + 1] = y;
            pf[o + 2] = z;
            pf[o + 3] = u;
            pf[o + 4] = v;
            pc[k] = couleur;
        }

        private static int assombrir(int c, float f) {
            return c & 0xFF000000 | (int) ((c >> 16 & 255) * f) << 16 | (int) ((c >> 8 & 255) * f) << 8 | (int) ((c & 255) * f);
        }

        /**
         * Une face : le bois sous la coupe est enlevé (il reste dans la souche). Le feuillage des branches basses, et le bois loin du pied
         * (tête d'un tronc mort déjà par terre), sont gardés entiers.
         */
        private void face(BakedQuad q, float dx, float dy, float dz) {
            int[] v = q.getVertices();
            float[] h = new float[SOMMETS];
            float x = 0.0F, z = 0.0F;
            for (int i = 0; i < SOMMETS; i++) {
                float px = Float.intBitsToFloat(v[i * PAS]) + dx, pz = Float.intBitsToFloat(v[i * PAS + 2]) + dz;
                h[i] = surLaCoupe(px, Float.intBitsToFloat(v[i * PAS + 1]) + dy, pz);
                x += px / SOMMETS;
                z += pz / SOMMETS;
            }
            float loin = 1.2F * rayon + 0.9F;
            if (q.isTinted() || (x - cx) * (x - cx) + (z - cz) * (z - cz) > loin * loin) {
                for (int i = 0; i < SOMMETS; i++) {
                    lire(v, i, i, dx, dy, dz);
                }
                poser(0, 1, 2, 3, q.isTinted());
                return;
            }
            int k = 0;
            for (int i = 0; i < SOMMETS && k < 5; i++) {
                int avant = (i + SOMMETS - 1) % SOMMETS;
                if (h[i] >= 0.0F != h[avant] >= 0.0F && Math.abs(h[i] - h[avant]) > 1.0E-5F) {
                    couper(v, avant, i, h[avant] / (h[avant] - h[i]), k++, dx, dy, dz);
                }
                if (h[i] >= 0.0F && k < 5) {
                    lire(v, i, k++, dx, dy, dz);
                }
            }
            if (k < 3) {
                return;
            }
            poser(0, 1, 2, k > 3 ? 3 : 2, false);
            if (k > 4) {
                poser(0, 3, 4, 4, false);
            }
        }

        private void lire(int[] v, int i, int k, float dx, float dy, float dz) {
            int a = i * PAS, o = k * F;
            pf[o] = Float.intBitsToFloat(v[a]) + dx;
            pf[o + 1] = Float.intBitsToFloat(v[a + 1]) + dy;
            pf[o + 2] = Float.intBitsToFloat(v[a + 2]) + dz;
            pf[o + 3] = Float.intBitsToFloat(v[a + 4]);
            pf[o + 4] = Float.intBitsToFloat(v[a + 5]);
            pc[k] = v[a + 3];
        }

        private void couper(int[] v, int i, int j, float t, int k, float dx, float dy, float dz) {
            int a = i * PAS, b = j * PAS, o = k * F;
            pf[o] = entre(v[a], v[b], t) + dx;
            pf[o + 1] = entre(v[a + 1], v[b + 1], t) + dy;
            pf[o + 2] = entre(v[a + 2], v[b + 2], t) + dz;
            pf[o + 3] = entre(v[a + 4], v[b + 4], t);
            pf[o + 4] = entre(v[a + 5], v[b + 5], t);
            int ca = v[a + 3], cb = v[b + 3], c = 0;
            for (int d = 0; d < 32; d += 8) {
                int x = ca >>> d & 255, y = cb >>> d & 255;
                c |= Math.round(x + (y - x) * t) << d;
            }
            pc[k] = c;
        }

        private static float entre(int a, int b, float t) {
            float x = Float.intBitsToFloat(a), y = Float.intBitsToFloat(b);
            return x + (y - x) * t;
        }

        private void poser(int a, int b, int d, int e, boolean feuille) {
            if ((n + SOMMETS) * F > f.length) {
                f = Arrays.copyOf(f, f.length * 2);
                c = Arrays.copyOf(c, c.length * 2);
                teintees = Arrays.copyOf(teintees, teintees.length * 2);
            }
            teintees[n / SOMMETS] = feuille;
            sommet(a);
            sommet(b);
            sommet(d);
            sommet(e);
        }

        private void sommet(int k) {
            System.arraycopy(pf, k * F, f, n * F, F);
            c[n++] = pc[k];
        }
    }
}
