package fr.heraliz.evenements.client;

import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.VertexBuffer;
import fr.heraliz.evenements.HeralizEvenements;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;

import java.nio.ByteBuffer;

/**
 * Modèle d'un soldat : {@code soldats/<tenue>.bin} (« HZS1 », deux finesses, six morceaux : tête, buste, bras droit et gauche,
 * jambe droite et gauche ; quatre points de huit nombres par face), écrit par {@code modules/evenements/outils/soldats}. Repère
 * des modèles de Minecraft : y vers le bas, devant vers -z, chaque morceau autour de son articulation.
 */
final class ModeleSoldat {
    static final String[] TENUES = {"soldat", "soldat2", "chef", "lourd"};
    static final int TETE = 0, BUSTE = 1, BRAS_D = 2, BRAS_G = 3, JAMBE_D = 4, JAMBE_G = 5;
    /** Articulations, en seizièmes de bloc. */
    private static final float[][] PIVOTS = {{0, 0, 0}, {0, 0, 0}, {-5, 2, 0}, {5, 2, 0}, {-1.9f, 12, 0}, {1.9f, 12, 0}};
    private static final ModeleSoldat[] TOUS = new ModeleSoldat[TENUES.length];

    final ResourceLocation image;
    private final VertexBuffer[][] morceaux = new VertexBuffer[2][6];

    /** Attitude : angles (degrés) des six morceaux, et de combien le haut du corps descend (seizièmes). Réutilisée. */
    static final class Pose {
        final float[] a = new float[18];
        float descente, avance;

        void vider() {
            java.util.Arrays.fill(a, 0);
            descente = avance = 0;
        }

        void mettre(int m, float x, float y, float z) {
            a[3 * m] = x;
            a[3 * m + 1] = y;
            a[3 * m + 2] = z;
        }

        /** Va vers ces angles, de la part k (0 : rien, 1 : tout). */
        void vers(int m, float x, float y, float z, float k) {
            a[3 * m] = Mth.lerp(k, a[3 * m], x);
            a[3 * m + 1] = Mth.lerp(k, a[3 * m + 1], y);
            a[3 * m + 2] = Mth.lerp(k, a[3 * m + 2], z);
        }
    }

    private ModeleSoldat(String nom) {
        image = Tampons.de("textures/entity/soldat/" + nom + ".png");
        ByteBuffer b = Tampons.lire(Tampons.de("soldats/" + nom + ".bin"));
        if (b == null) {
            HeralizEvenements.LOG.error("[evenements] modele de soldat absent : {}", nom);
            return;
        }
        if (b.getInt() != 0x31535A48) throw new IllegalStateException("pas un modele HZS1 : " + nom);
        BufferBuilder t = new BufferBuilder(1 << 16);
        for (int f = 0; f < 2; f++) {
            for (int m = 0; m < 6; m++) {
                int n = b.getInt();
                if (n == 0) continue;
                Tampons.commencer(t);
                for (int k = 0; k < 4 * n; k++) {
                    t.vertex(b.getFloat(), b.getFloat(), b.getFloat()).uv(b.getFloat(), b.getFloat()).normal(b.getFloat(), b.getFloat(), b.getFloat()).endVertex();
                }
                morceaux[f][m] = Tampons.finir(t);
            }
        }
    }

    static ModeleSoldat de(int tenue) {
        int i = Mth.clamp(tenue, 0, TENUES.length - 1);
        ModeleSoldat m = TOUS[i];
        if (m == null) m = TOUS[i] = new ModeleSoldat(TENUES[i]);
        return m;
    }

    static void vider() {
        for (int i = 0; i < TOUS.length; i++) {
            if (TOUS[i] == null) continue;
            for (VertexBuffer[] l : TOUS[i].morceaux) for (VertexBuffer v : l) if (v != null) v.close();
            TOUS[i] = null;
        }
    }

    private static final float RAD = (float) Math.PI / 180f;

    /** Matrice du morceau {@code m} dans cette attitude, à partir de celle du corps. */
    static Matrix4f placer(Matrix4f corps, Pose p, int m, Matrix4f o) {
        o.set(corps);
        boolean haut = m < JAMBE_D;
        o.translate(PIVOTS[m][0] / 16f, (PIVOTS[m][1] + (haut ? p.descente : 0)) / 16f, (PIVOTS[m][2] + (haut ? p.avance : 0)) / 16f);
        if (p.a[3 * m + 2] != 0) o.rotateZ(p.a[3 * m + 2] * RAD);
        if (p.a[3 * m + 1] != 0) o.rotateY(p.a[3 * m + 1] * RAD);
        if (p.a[3 * m] != 0) o.rotateX(p.a[3 * m] * RAD);
        return o;
    }

    private static final Matrix4f M = new Matrix4f();

    /** Dessine le soldat ; {@code corps} : repère du modèle déjà retourné et mis à l'échelle. Programme déjà ouvert. */
    void dessiner(Matrix4f corps, Matrix4f projection, Pose p, boolean loin) {
        Tampons.lier(image, false);
        VertexBuffer[] l = morceaux[loin ? 1 : 0];
        for (int m = 0; m < 6; m++) if (l[m] != null) Tampons.dessiner(l[m], placer(corps, p, m, M), projection);
    }
}
