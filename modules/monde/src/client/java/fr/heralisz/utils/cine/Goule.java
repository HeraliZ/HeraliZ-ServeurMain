package fr.heralisz.utils.cine;

import com.mojang.blaze3d.systems.RenderSystem;
import fr.heralisz.utils.train.ModeleTrain;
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
 * Un mort de la cinématique (rien que chez le client, ce n'est pas une entité) : son modèle ({@link MortModele}), sa place dans le
 * repère du plateau (PlateauRendu : x le long de la voie, y au-dessus du rail, z vers la droite), l'orientation du corps, et les
 * angles de chaque articulation. Mêmes sens d'angles que les personnages de Minecraft (un bras levé devant : x négatif ; un coude
 * plié : x négatif ; un genou plié : x positif), pour que les gestes puissent servir aux deux. Tout est retenu au tick précédent et
 * interpolé à l'image.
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
    /** Yeux rouges qui luisent de loin (la horde dans la brume). */
    boolean rouges;
    /** Position des yeux (repère du plateau) à l'image courante : gauche x, y, z, droit x, y, z ; valide si yeuxOk. */
    final double[] yeuxPos = new double[6];
    boolean yeuxOk;
    /** Éclat des chairs mouillées (0 : sec). */
    float mouille = 1f;

    private static final Matrix4f[] G = new Matrix4f[MortModele.OS];
    private static final Matrix4f RACINE = new Matrix4f();
    private static final java.nio.FloatBuffer ENVOI = MemoryUtil.memAllocFloat(MortModele.OS * 16);
    private static final Vector3f V = new Vector3f();

    static {
        for (int i = 0; i < G.length; i++) {
            G[i] = new Matrix4f();
        }
    }

    Goule(String variante) {
        this.variante = variante;
    }

    MortModele modele() {
        return MortModele.get(variante);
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
        Integer i = modele().numeros.get("tronc".equals(nom) ? "torse" : nom);
        return i == null ? -1 : i;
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

    /** Place de chaque os (dans G) pour cette image, le corps posé en (dx, dy, dz). */
    private void os(MortModele m, float p, double dx, double dy, double dz) {
        RACINE.identity().translate((float) (Mth.lerp(p, xo, x) + dx), (float) (Mth.lerp(p, yo, y) + dy), (float) (Mth.lerp(p, zo, z) + dz))
                .rotateY((float) Math.toRadians(-Mth.rotLerp(p, lacetO, lacet))).rotateX((float) Math.toRadians(-l(tangageO, tangage, p)))
                .rotateZ((float) Math.toRadians(-l(roulisO, roulis, p))).scale(echelle);
        int mac = m.numeros.getOrDefault("machoire", -1);
        for (int i = 0; i < MortModele.OS; i++) {
            float rx = l(angO[i * 3], ang[i * 3], p), ry = l(angO[i * 3 + 1], ang[i * 3 + 1], p), rz = l(angO[i * 3 + 2], ang[i * 3 + 2], p);
            if (i == mac) {
                rx += l(machoireO, machoire, p) * 0.62f;
            }
            Matrix4f g = G[i].set(m.parent[i] < 0 ? RACINE : G[m.parent[i]]);
            g.translate(m.px[i] + l(decO[i * 3], dec[i * 3], p), m.py[i] + l(decO[i * 3 + 1], dec[i * 3 + 1], p), m.pz[i] + l(decO[i * 3 + 2], dec[i * 3 + 2], p));
            if (rz != 0) {
                g.rotateZ(-rz);
            }
            if (ry != 0) {
                g.rotateY(-ry);
            }
            if (rx != 0) {
                g.rotateX(rx);
            }
            g.translate(-m.px[i], -m.py[i], -m.pz[i]);
        }
    }

    /** Position (repère du plateau) du pivot d'une articulation avec la pose actuelle, décalée de (ax, ay, az) dans le repos. */
    Vec3 point(String nom, float ax, float ay, float az) {
        MortModele m = modele();
        int i = os(nom);
        if (i < 0) {
            return new Vec3(x, y, z);
        }
        os(m, 1f, 0, 0, 0);
        G[i].transformPosition(V.set(m.px[i] + ax, m.py[i] + ay, m.pz[i] + az));
        return new Vec3(V.x, V.y, V.z);
    }

    Vec3 point(String nom) {
        return point(nom, 0, 0, 0);
    }

    /** Milieu du visage (entre les yeux). */
    Vec3 visage() {
        return point("tete", 0f, 0.085f, 0.105f);
    }

    /** Cinématique inverse d'un bras : cherche les angles de l'épaule (x, z) et du coude (x) qui posent le poignet sur la cible
     *  (descente par coordonnées, pas qui rétrécit) ; part des angles actuels. */
    void bras(String cote, Vec3 cible) {
        int e = os("bras_" + cote) * 3, c = os("avantbras_" + cote) * 3;
        if (e < 0 || c < 0) {
            return;
        }
        String po = "main_" + cote;
        int[] idx = {e, e + 2, c};
        double best = point(po).distanceToSqr(cible);
        float pas = 0.4f;
        for (int it = 0; it < 40 && pas > 0.006f; it++) {
            boolean mieux = false;
            for (int i = 0; i < 3; i++) {
                for (int s = 1; s >= -1; s -= 2) {
                    float old = ang[idx[i]];
                    ang[idx[i]] = i == 2 ? Mth.clamp(old + s * pas, -2.4f, 0f) : old + s * pas;
                    double d = point(po).distanceToSqr(cible);
                    if (d < best) {
                        best = d;
                        mieux = true;
                    } else {
                        ang[idx[i]] = old;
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
        MortModele m = modele();
        if (m.tampon == null) {
            return;
        }
        os(m, p, ox - cam.x, oy - cam.y, oz - cam.z);
        if (rouges) {
            Matrix4f t = G[m.numeros.get("tete")];
            for (int i = 0; i < 2; i++) {
                t.transformPosition(V.set(i == 0 ? 0.035f : -0.035f, 1.708f, 0.097f));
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
            G[i].get(i * 16, ENVOI);
        }
        CineLumiere.envoyer(sh);
        ModeleTrain.lier(m.normales);
        int n = RenderSystem.getShaderTexture(0);
        ModeleTrain.lier(m.image);
        sh.setSampler("Sampler0", RenderSystem.getShaderTexture(0));
        sh.setSampler("Sampler1", n);
        sh.safeGetUniform("ModelViewMat").set(vue);
        sh.safeGetUniform("ProjMat").set(proj);
        sh.safeGetUniform("ColorModulator").set(1f, 1f, 1f, 1f);
        sh.safeGetUniform("Mouille").set(mouille);
        sh.apply();
        int l = GL20.glGetUniformLocation(sh.getId(), "Os");
        if (l >= 0) {
            GL20.glUniformMatrix4fv(l, false, ENVOI);
        }
        m.tampon.bind();
        m.tampon.draw();
        sh.clear();
    }
}
