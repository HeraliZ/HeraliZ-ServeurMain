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
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

import javax.annotation.Nullable;
import java.util.Arrays;

/**
 * Un arbre de la carte prêt à tomber (24/12) : les modèles de près de toutes ses cases ({@code heraliz_decors}, ceux du terrain)
 * assemblés, coupés à un demi-bloc du sol (la souche reste dans le terrain), avec le bois coupé dessous. Fait une fois par forme et par
 * sens, au premier arbre de cette forme qui tombe ; mêmes images, mêmes couleurs que l'arbre debout, aucune texture en plus.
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
    /** Centre de la coupe et demi-largeur du tronc à cette hauteur : la charnière de la chute. */
    final float cx, cz, rayon;
    /** Hauteur de la coupe (blocs), et du plus haut sommet. */
    static final float COUPE = Souche.COUPE / 16.0F;
    final float haut;

    private MaillageTronc(float[] f, int[] couleurs, boolean[] teintees, float cx, float cz, float rayon, float haut) {
        this.f = f;
        this.couleurs = couleurs;
        this.teintees = teintees;
        this.cx = cx;
        this.cz = cz;
        this.rayon = rayon;
        this.haut = haut;
    }

    static MaillageTronc de(Arbre a, Direction sens) {
        Assemblage t = new Assemblage();
        for (int k = 0; k < a.nombre(); k++) {
            BlockPos p = a.place(BlockPos.ZERO, sens, k);
            t.ajouter(a.etat(sens, k), p.getX(), p.getY(), p.getZ(), false);
        }
        Block s = a.souche();   // type Block et non Souche : le jar est renommé sans les classes des autres modules
        if (s != null) {
            t.ajouter(s.defaultBlockState().setValue(Souche.FACING, sens), 0, 0, 0, true);
        }
        float x0 = 1.0F, x1 = 0.0F, z0 = 1.0F, z1 = 0.0F, haut = 1.0F;
        for (int i = 0; i < t.n; i++) {
            float y = t.f[i * F + 1];
            haut = Math.max(haut, y);
            if (y < COUPE + 0.02F && !t.teintees[i / SOMMETS]) {   // le bas du bois : la coupe elle-même
                x0 = Math.min(x0, t.f[i * F]);
                x1 = Math.max(x1, t.f[i * F]);
                z0 = Math.min(z0, t.f[i * F + 2]);
                z1 = Math.max(z1, t.f[i * F + 2]);
            }
        }
        if (x1 <= x0 || z1 <= z0) {
            x0 = z0 = 0.3F;
            x1 = z1 = 0.7F;
        }
        return new MaillageTronc(Arrays.copyOf(t.f, t.n * F), Arrays.copyOf(t.c, t.n), Arrays.copyOf(t.teintees, t.n / SOMMETS),
                (x0 + x1) / 2.0F, (z0 + z1) / 2.0F, Math.max(0.05F, Math.max(x1 - x0, z1 - z0) / 2.0F), haut);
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
        int tr = ton >> 16 & 255, tv = ton >> 8 & 255, tb = ton & 255;
        bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.BLOCK);
        for (int i = 0, o = 0; i < couleurs.length; i++, o += F) {
            int c = couleurs[i], r = c & 255, v = c >> 8 & 255, b = c >> 16 & 255;
            if (teintees[i >> 2]) {
                r = r * tr / 255;
                v = v * tv / 255;
                b = b * tb / 255;
            }
            bb.vertex(f[o], f[o + 1], f[o + 2]).color(r, v, b, 255).uv(f[o + 3], f[o + 4]).uv2(lumiere).normal(0.0F, 1.0F, 0.0F).endVertex();
        }
        VertexBuffer t = new VertexBuffer(VertexBuffer.Usage.STATIC);
        t.bind();
        t.upload(bb.end());
        VertexBuffer.unbind();
        return t;
    }

    /** Les faces de tous les modèles, coupées à {@link #COUPE}. */
    private static final class Assemblage {
        private static final RandomSource ALEA = RandomSource.create();
        float[] f = new float[2048 * F];
        int[] c = new int[2048];
        boolean[] teintees = new boolean[512];
        int n;
        // une face en cours de coupe : cinq sommets au plus
        private final float[] pf = new float[5 * F];
        private final int[] pc = new int[5];

        void ajouter(BlockState s, float dx, float dy, float dz, boolean coupe) {
            BakedModel modele = Minecraft.getInstance().getBlockRenderer().getBlockModel(s);
            ALEA.setSeed(42L);
            for (BakedQuad q : modele.getQuads(s, null, ALEA)) {
                face(q, dx, dy, dz, coupe);
            }
            for (Direction d : Direction.values()) {
                ALEA.setSeed(42L);
                for (BakedQuad q : modele.getQuads(s, d, ALEA)) {
                    face(q, dx, dy, dz, coupe);
                }
            }
        }

        /**
         * Une face : le bois sous la coupe est enlevé (il reste dans la souche), le feuillage des branches basses est gardé entier ; de la
         * souche, seul le disque de bois est pris, retourné vers le bas.
         */
        private void face(BakedQuad q, float dx, float dy, float dz, boolean disque) {
            int[] v = q.getVertices();
            if (v.length < PAS * SOMMETS) {
                return;
            }
            if (disque) {
                for (int i = 0; i < SOMMETS; i++) {
                    if (Float.intBitsToFloat(v[i * PAS + 1]) < COUPE - 0.09F) {
                        return;   // l'écorce de la souche
                    }
                }
                for (int i = 0; i < SOMMETS; i++) {
                    lire(v, SOMMETS - 1 - i, i, dx, dy, dz);
                    pf[i * F + 1] = COUPE;
                }
                poser(0, 1, 2, 3, false);
                return;
            }
            if (q.isTinted()) {
                for (int i = 0; i < SOMMETS; i++) {
                    lire(v, i, i, dx, dy, dz);
                }
                poser(0, 1, 2, 3, true);
                return;
            }
            int k = 0;
            float yp = Float.intBitsToFloat(v[(SOMMETS - 1) * PAS + 1]) + dy;
            for (int i = 0; i < SOMMETS && k < 5; i++) {
                float y = Float.intBitsToFloat(v[i * PAS + 1]) + dy;
                if (y >= COUPE != yp >= COUPE && Math.abs(y - yp) > 1.0E-5F) {
                    couper(v, (i + SOMMETS - 1) % SOMMETS, i, (COUPE - yp) / (y - yp), k++, dx, dy, dz);
                }
                if (y >= COUPE && k < 5) {
                    lire(v, i, k++, dx, dy, dz);
                }
                yp = y;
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
            pf[o + 1] = COUPE;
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
