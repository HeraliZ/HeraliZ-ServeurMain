package fr.heralisz.utils.cine;

import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.lwjgl.opengl.GL20;
import org.lwjgl.system.MemoryUtil;

/**
 * Un mort de la cinématique (rien que chez le client, ce n'est pas une entité) : un zombie de l'île ({@link MortModele}), son image, sa
 * place dans le repère du plateau (PlateauRendu : x le long de la voie, y au-dessus du rail, z vers la droite), l'orientation du corps,
 * et les angles de ses pièces, dans les mêmes sens que les personnages de Minecraft (un bras levé devant : x négatif). Tout est retenu
 * au tick précédent et interpolé à l'image.
 */
@OnlyIn(Dist.CLIENT)
final class Goule {
    final String variante;
    double x, y, z, xo, yo, zo;
    /** Lacet (degrés, comme les entités : 0 = vers +z), tangage du corps autour des pieds (-90 = couché sur le dos), roulis. */
    float lacet, tangage, roulis, lacetO, tangageO, roulisO;
    private final float[] ang = new float[MortModele.OS * 3], angO = new float[MortModele.OS * 3];
    private final float[] dec = new float[MortModele.OS * 3], decO = new float[MortModele.OS * 3];
    float machoire, machoireO, echelle = 1f;
    boolean visible = true;
    /** Compteur libre pour la mise en scène (ex. : ticks depuis qu'un mort de la horde a lâché le train). */
    int compteur;
    /** Pièces retirées (un bit par os) : la tête seule, ou le corps sans elle ; alors le cou tranché se voit. */
    int cache;
    static final int SANS_TETE = 1 << MortModele.TETE | 1 << MortModele.MACHOIRE, TETE_SEULE = 0xFF & ~SANS_TETE;
    /** Yeux rouges qui luisent de loin (la horde dans la brume). */
    boolean rouges;
    /** Position des yeux (repère du plateau) à l'image courante : gauche x, y, z, droit x, y, z ; valide si yeuxOk. */
    final double[] yeuxPos = new double[6];
    boolean yeuxOk;

    private static final Matrix4f[] G = new Matrix4f[MortModele.OS];
    private static final Matrix4f RACINE = new Matrix4f();
    private static final java.nio.FloatBuffer ENVOI = MemoryUtil.memAllocFloat(MortModele.OS * 16);
    private static final Vector3f V = new Vector3f();
    static final net.minecraft.resources.ResourceLocation CHAIR = CineActeurs.tex("chair");

    static {
        for (int i = 0; i < G.length; i++) {
            G[i] = new Matrix4f();
        }
    }

    /** variante : la tenue, nom de son image (ville_0 à ville_4, militaire, police, prisonnier, arctique, hazmat). */
    Goule(String variante) {
        this.variante = variante;
    }

    void yeuxRouges() {
        rouges = true;
    }

    /** Fin de tick : l'état courant devient l'état « d'avant » de l'interpolation. */
    void tick() {
        xo = x;
        yo = y;
        zo = z;
        lacetO = lacet;
        tangageO = tangage;
        roulisO = roulis;
        machoireO = machoire;
        System.arraycopy(ang, 0, angO, 0, ang.length);
        System.arraycopy(dec, 0, decO, 0, dec.length);
    }

    /** Pose immédiate (coupe de plan) : pas d'interpolation depuis l'état précédent. */
    void figer() {
        tick();
    }

    void place(double nx, double ny, double nz, float nlacet) {
        x = nx;
        y = ny;
        z = nz;
        lacet = nlacet;
    }

    private int os(String nom) {
        return MortModele.NUMEROS.getOrDefault(nom, -1);
    }

    /** Angles (radians) d'une articulation. */
    void a(String nom, float rx, float ry, float rz) {
        int i = os(nom);
        if (i >= 0) {
            ang[i * 3] = rx;
            ang[i * 3 + 1] = ry;
            ang[i * 3 + 2] = rz;
        }
    }

    /** Décalage (blocs : vers sa gauche, vers le haut, devant lui) d'une articulation. */
    void d(String nom, float dx, float dy, float dz) {
        int i = os(nom);
        if (i >= 0) {
            dec[i * 3] = dx;
            dec[i * 3 + 1] = dy;
            dec[i * 3 + 2] = dz;
        }
    }

    void raz() {
        java.util.Arrays.fill(ang, 0f);
        java.util.Arrays.fill(dec, 0f);
    }

    private static float l(float a, float b, float p) {
        return a + (b - a) * p;
    }

    /** Place de chaque pièce (dans G) pour cette image, le corps posé en (dx, dy, dz). */
    private void os(float p, double dx, double dy, double dz) {
        RACINE.identity().translate((float) (Mth.lerp(p, xo, x) + dx), (float) (Mth.lerp(p, yo, y) + dy), (float) (Mth.lerp(p, zo, z) + dz))
                .rotateY((float) Math.toRadians(-Mth.rotLerp(p, lacetO, lacet))).rotateX((float) Math.toRadians(l(tangageO, tangage, p)))
                .rotateZ((float) Math.toRadians(-l(roulisO, roulis, p))).scale(echelle);
        for (int i = 0; i < MortModele.OS; i++) {
            float rx = l(angO[i * 3], ang[i * 3], p), ry = l(angO[i * 3 + 1], ang[i * 3 + 1], p), rz = l(angO[i * 3 + 2], ang[i * 3 + 2], p);
            if (i == MortModele.MACHOIRE) {
                rx += l(machoireO, machoire, p) * 0.60f;
            }
            float[] v = MortModele.PIVOT[i];
            float px = v[0] * MortModele.U, py = v[1] * MortModele.U, pz = v[2] * MortModele.U;
            Matrix4f g = G[i].set(MortModele.PARENT[i] < 0 ? RACINE : G[MortModele.PARENT[i]]);
            g.translate(px + l(decO[i * 3], dec[i * 3], p), py + l(decO[i * 3 + 1], dec[i * 3 + 1], p), pz + l(decO[i * 3 + 2], dec[i * 3 + 2], p));
            if (rz != 0) {
                g.rotateZ(-rz);
            }
            if (ry != 0) {
                g.rotateY(-ry);
            }
            if (rx != 0) {
                g.rotateX(rx);
            }
            g.translate(-px, -py, -pz);
        }
    }

    /** Place (repère du plateau) d'un point du corps au repos (unités du modèle), porté par une pièce, avec la pose actuelle. */
    private Vec3 porte(int i, float ux, float uy, float uz) {
        os(1f, 0, 0, 0);
        G[i].transformPosition(V.set(ux * MortModele.U, uy * MortModele.U, uz * MortModele.U));
        return new Vec3(V.x, V.y, V.z);
    }

    /** L'articulation d'une pièce ; « main_g », « main_d » : le bout du bras ; « pied_g », « pied_d » : la semelle. */
    Vec3 point(String nom) {
        return switch (nom) {
            case "main_g" -> porte(MortModele.BRAS_G, 6, 13, 0);
            case "main_d" -> porte(MortModele.BRAS_D, -6, 13, 0);
            case "pied_g" -> porte(MortModele.JAMBE_G, 2, 0, 0);
            case "pied_d" -> porte(MortModele.JAMBE_D, -2, 0, 0);
            default -> {
                int i = os(nom);
                yield i < 0 ? new Vec3(x, y, z) : porte(i, MortModele.PIVOT[i][0], MortModele.PIVOT[i][1], MortModele.PIVOT[i][2]);
            }
        };
    }

    /** Milieu du visage (entre les yeux, sur la face). */
    Vec3 visage() {
        return porte(MortModele.TETE, 0, 28, 4);
    }

    /** Tourne un bras (il reste droit) pour que sa main aille au plus près de la cible : descente par coordonnées, pas qui rétrécit. */
    void bras(String cote, Vec3 cible) {
        int e = os("bras_" + cote) * 3;
        if (e < 0) {
            return;
        }
        String po = "main_" + cote;
        double best = point(po).distanceToSqr(cible);
        float pas = 0.4f;
        for (int it = 0; it < 30 && pas > 0.01f; it++) {
            boolean mieux = false;
            for (int i = e; i <= e + 2; i += 2) {
                for (int s = 1; s >= -1; s -= 2) {
                    float old = ang[i];
                    ang[i] = old + s * pas;
                    double d = point(po).distanceToSqr(cible);
                    if (d < best) {
                        best = d;
                        mieux = true;
                    } else {
                        ang[i] = old;
                    }
                }
            }
            if (!mieux) {
                pas *= 0.5f;
            }
        }
    }

    /** Déplace tout le corps pour que le point donné tombe sur la cible. */
    void amener(Vec3 point, Vec3 cible) {
        Vec3 d = cible.subtract(point);
        x += d.x;
        y += d.y;
        z += d.z;
    }

    /** Dessine le mort ; (ox, oy, oz) : origine du plateau, cam : position de la caméra. dessin = false : hors de vue, seule la place
     *  des yeux est calculée (les lueurs rouges percent la brume). */
    void dessiner(Matrix4f vue, Matrix4f proj, double ox, double oy, double oz, Vec3 cam, float p, boolean dessin) {
        if (!visible || !dessin && !rouges) {
            return;
        }
        os(p, ox - cam.x, oy - cam.y, oz - cam.z);
        if (rouges) {
            Matrix4f t = G[MortModele.TETE];
            for (int i = 0; i < 2; i++) {
                t.transformPosition(V.set((i == 0 ? 2f : -2f) * MortModele.U, 28f * MortModele.U, 4.2f * MortModele.U));
                yeuxPos[i * 3] = V.x + cam.x - ox;
                yeuxPos[i * 3 + 1] = V.y + cam.y - oy;
                yeuxPos[i * 3 + 2] = V.z + cam.z - oz;
            }
            yeuxOk = true;
        }
        ShaderInstance sh = CineLumiere.mort;
        if (!dessin || sh == null) {
            return;
        }
        for (int i = 0; i < MortModele.OS; i++) {
            if ((cache >> i & 1) != 0) {
                G[i].scaling(0f);                                             // réduite à rien : aucun point peint
            }
            G[i].get(i * 16, ENVOI);
        }
        CineLumiere.envoyer(sh);
        piece(sh, vue, proj, MortModele.image(variante), MortModele.corps());
        piece(sh, vue, proj, MortModele.image("machoire_" + variante), MortModele.machoire());
        if (cache != 0) {
            piece(sh, vue, proj, CHAIR, MortModele.cou());
        }
    }

    private static void piece(ShaderInstance sh, Matrix4f vue, Matrix4f proj, net.minecraft.resources.ResourceLocation image, com.mojang.blaze3d.vertex.VertexBuffer v) {
        RenderSystem.setShaderTexture(0, image);                              // les réglages de l'image (nette, réduites au loin) sont ceux du jeu
        sh.setSampler("Sampler0", RenderSystem.getShaderTexture(0));
        sh.safeGetUniform("ModelViewMat").set(vue);
        sh.safeGetUniform("ProjMat").set(proj);
        sh.safeGetUniform("ColorModulator").set(1f, 1f, 1f, 1f);
        sh.apply();
        int l = GL20.glGetUniformLocation(sh.getId(), "Os");
        if (l >= 0) {
            GL20.glUniformMatrix4fv(l, false, ENVOI);
        }
        v.bind();
        v.draw();
        sh.clear();
    }
}
