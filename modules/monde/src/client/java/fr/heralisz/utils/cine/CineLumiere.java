package fr.heralisz.utils.cine;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import fr.heralisz.utils.HeraliszUtils;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;
import net.minecraftforge.client.event.RegisterShadersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.lwjgl.opengl.GL20;

/**
 * Lumière de la cinématique (shaders « cine » et « cine_mort ») : huit lampes au plus (places dans le repère du plateau),
 * ambiance du ciel et du sol, contre-jour, brume (épaisse vers le bas), exposition. La mise en scène règle ces valeurs à
 * chaque tick ; elles sont interpolées à l'image, puis envoyées une fois par programme. Rien n'est alloué à l'image.
 */
@OnlyIn(Dist.CLIENT)
public final class CineLumiere {
    static final int MAX = 8;
    static ShaderInstance decor, mort;
    /** Lampes du tick : x, y, z, portée, r, v, b, douceur ; ambiance : 7 quadruplets (voir include/cine.glsl). */
    private static final float[] L = new float[MAX * 8], LO = new float[MAX * 8], A = new float[28], AO = new float[28];
    private static final float[] ENVOI_L = new float[MAX * 8], ENVOI_A = new float[28];
    private static int nb, nbO;
    /** Lampes qui éclairent aussi le décor (données avant {@link #cuites}) ; les suivantes y sont déjà cuites. */
    private static int mobiles;
    /** Numéro de l'image, et celui du dernier envoi à chaque programme : une fois par image suffit. */
    private static int image, imageDecor = -1, imageMort = -1;
    private static boolean coupe = true;

    private CineLumiere() {}

    /** Bus MOD : les deux programmes. */
    @Mod.EventBusSubscriber(modid = HeraliszUtils.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
    public static final class Programmes {
        private Programmes() {}

        @SubscribeEvent
        public static void shaders(RegisterShadersEvent e) {
            decor = mort = null;
            try {
                e.registerShader(new ShaderInstance(e.getResourceProvider(), new ResourceLocation(HeraliszUtils.MODID, "cine"),
                        DefaultVertexFormat.POSITION_TEX_COLOR_NORMAL), s -> decor = s);
                e.registerShader(new ShaderInstance(e.getResourceProvider(), new ResourceLocation(HeraliszUtils.MODID, "cine_mort"),
                        DefaultVertexFormat.NEW_ENTITY), s -> mort = s);
            } catch (Exception ex) {
                HeraliszUtils.LOG.error("Shaders de la cinématique illisibles", ex);
            }
        }
    }

    public static boolean pret() {
        return decor != null && mort != null;
    }

    // ---------------------------------------------------------------------------------------------- réglage (une fois par tick)
    /** Début du tick : les valeurs d'avant deviennent le départ de l'interpolation, les lampes sont à redonner. */
    static void tick() {
        System.arraycopy(L, 0, LO, 0, L.length);
        System.arraycopy(A, 0, AO, 0, A.length);
        nbO = nb;
        nb = 0;
        mobiles = MAX;
        coupe = false;
    }

    /** Changement de plan : pas d'interpolation depuis le plan d'avant. */
    static void coupe() {
        coupe = true;
    }

    /** Les lampes données ensuite sont des lampes du décor : elles n'éclairent que les acteurs et le train. */
    static void cuites() {
        mobiles = nb;
    }

    public static int mobiles() {
        return Math.min(mobiles, nb);
    }

    static void lampe(double x, double y, double z, float portee, float r, float v, float b, float force, float douceur) {
        if (nb >= MAX || force <= 0.001f) {
            return;
        }
        int i = nb++ * 8;
        L[i] = (float) x;
        L[i + 1] = (float) y;
        L[i + 2] = (float) z;
        L[i + 3] = portee;
        L[i + 4] = r * force;
        L[i + 5] = v * force;
        L[i + 6] = b * force;
        L[i + 7] = douceur;
    }

    private static void quatre(int i, float a, float b, float c, float d) {
        A[i * 4] = a;
        A[i * 4 + 1] = b;
        A[i * 4 + 2] = c;
        A[i * 4 + 3] = d;
    }

    static void ciel(float r, float v, float b) {
        quatre(0, r, v, b, 0);
    }

    static void sol(float r, float v, float b) {
        quatre(1, r, v, b, 0);
    }

    static void contreJour(float x, float y, float z, float force, float r, float v, float b) {
        float n = Mth.sqrt(x * x + y * y + z * z) + 1e-6f;
        quatre(2, x / n, y / n, z / n, force);
        quatre(3, r, v, b, 0);
    }

    static void brume(float r, float v, float b, float densite) {
        quatre(4, r, v, b, densite);
    }

    /** Brume basse : hauteur où elle commence à se défaire, épaisseur, force ; debut : rien avant cette distance. */
    static void brumeBasse(float hauteur, float epaisseur, float force, float debut) {
        quatre(5, hauteur, epaisseur, force, debut);
    }

    static void image(float exposition, float saturation) {
        quatre(6, exposition, 0, saturation, 0);
    }

    // ---------------------------------------------------------------------------------------------- envoi (à l'image)
    /** Prépare les valeurs de cette image : places comptées depuis la caméra. */
    public static void preparer(Vec3 cam, double ox, double oy, double oz, float p) {
        float dx = (float) (ox - cam.x), dy = (float) (oy - cam.y), dz = (float) (oz - cam.z);
        for (int i = 0; i < nb * 8; i++) {
            boolean suite = !coupe && i < nbO * 8;
            ENVOI_L[i] = suite ? LO[i] + (L[i] - LO[i]) * p : L[i];
        }
        for (int i = 0; i < nb; i++) {
            ENVOI_L[i * 8] += dx;
            ENVOI_L[i * 8 + 1] += dy;
            ENVOI_L[i * 8 + 2] += dz;
        }
        for (int i = 0; i < 28; i++) {
            ENVOI_A[i] = coupe ? A[i] : AO[i] + (A[i] - AO[i]) * p;
        }
        ENVOI_A[20] += dy;
        ENVOI_A[25] = nb;
        image++;
    }

    /** Donne ses tableaux au programme (une fois par image ; les valeurs restent dans le programme). */
    static void envoyer(ShaderInstance s) {
        boolean d = s == decor;
        if ((d ? imageDecor : imageMort) == image) {
            return;
        }
        if (d) {
            imageDecor = image;
        } else {
            imageMort = image;
        }
        RenderSystem.assertOnRenderThread();
        int id = s.getId();
        s.apply();
        int l = GL20.glGetUniformLocation(id, "Lampes"), a = GL20.glGetUniformLocation(id, "Ambiance");
        if (l >= 0) {
            GL20.glUniform4fv(l, ENVOI_L);
        }
        if (a >= 0) {
            GL20.glUniform4fv(a, ENVOI_A);
        }
        s.clear();
    }

    /** Programme du décor et du train, ses lumières données ; null s'il manque. */
    public static ShaderInstance decorPret() {
        if (decor != null) {
            envoyer(decor);
        }
        return decor;
    }
}
