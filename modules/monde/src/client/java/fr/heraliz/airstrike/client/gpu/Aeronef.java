package fr.heraliz.airstrike.client.gpu;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.VertexBuffer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL14;
import org.lwjgl.opengl.GL30;

import java.util.HashSet;
import java.util.Set;

/**
 * Dessin des appareils volants, des épaves et des munitions ({@link Maille}) avec le programme {@code airstrike:aeronef} : lumière du ciel et du
 * soleil, reflets, verre. Une suite d'appels par appareil : {@link #commencer}, {@link #mode}, {@link #dessiner} pour chaque pièce,
 * {@link #finir}. Rien d'alloué. Programme illisible ou pack de shaders en service : {@link #pret} rend faux et l'ancien dessin reprend.
 */
public final class Aeronef {
    public static final int PLEIN = 0, VERRE = 1, FLOU = 2, FEUX = 3;

    private static ShaderInstance programme;
    private static final Set<ResourceLocation> LISSEES = new HashSet<>();
    private static final Vector3f V = new Vector3f();
    private static Matrix4f projection;
    private static boolean iris, irisLu;
    /** L'image de l'appareil en cours n'est pas encore dans la carte graphique : il attend (une fraction de seconde). */
    private static boolean absente;

    private Aeronef() {
    }

    public static void programme(ShaderInstance s) {
        programme = s;
        LISSEES.clear();          // images relues avec les ressources : un seul niveau, à refaire
    }

    public static boolean pret() {
        return programme != null && fr.heraliz.airstrike.client.fx.Reglage.carte && !packDeShaders();
    }

    /** Le programme de la nuée peut servir même si les appareils sont dessinés par le processeur ({@code /appareils carte non}). */
    public static boolean sansPack() {
        return programme != null && !packDeShaders();
    }

    /** Un pack de shaders (Oculus) remplace les programmes de Minecraft : le nôtre n'écrirait pas au bon endroit. */
    private static boolean packDeShaders() {
        if (!irisLu) {
            irisLu = true;
            iris = net.minecraftforge.fml.ModList.get().isLoaded("oculus");
        }
        return iris;
    }

    /**
     * Prépare le dessin d'un appareil. {@code vue} : matrice de la caméra (rotation seule ou avec déplacement : seul son sens compte), {@code bloc} et
     * {@code ciel} : lumière à sa place (0 à 15), {@code pt} : fraction de tick.
     */
    public static void commencer(Matrix4f vue, ResourceLocation image, float bloc, float ciel, float pt) {
        Minecraft mc = Minecraft.getInstance();
        ShaderInstance s = programme;
        RenderSystem.setShader(Aeronef::lire);
        projection = RenderSystem.getProjectionMatrix();
        mc.gameRenderer.lightTexture().turnOnLightLayer();
        RenderSystem.enableDepthTest();
        RenderSystem.depthFunc(GL11.GL_LEQUAL);
        RenderSystem.setShaderColor(1f, 1f, 1f, 1f);
        lier(image);
        s.safeGetUniform("Lumiere").set(bloc, ciel);
        s.safeGetUniform("Chaleur").set(0f, 0f, 0f, 0f);
        vue.transformDirection(V.set(0f, 1f, 0f)).normalize();
        s.safeGetUniform("Haut").set(V.x, V.y, V.z);
        soleil(vue, pt, V);
        s.safeGetUniform("Soleil").set(V.x, V.y, V.z, force);
        mode(PLEIN);
    }

    private static float force = 1f;

    /** Sens du soleil (la nuit, de la lune) vu de la caméra, pour ce dessin ; sa force est dans {@link #force}. */
    public static void soleil(Matrix4f vue, float pt, Vector3f sortie) {
        ClientLevel l = Minecraft.getInstance().level;
        float jour = 1f, x = 0.35f, y = 0.9f;
        if (l != null) {
            float a = l.getSunAngle(pt);
            y = Mth.cos(a);
            x = -Mth.sin(a);
            jour = Mth.clamp(y * 4f + 0.25f, 0f, 1f);
            if (y < -0.06f) {      // la nuit : la lune, en face, bien plus faible
                x = -x;
                y = -y;
                jour = 0.35f * Mth.clamp(y * 4f, 0f, 1f);
            }
            jour *= 1f - 0.75f * l.getRainLevel(pt);
        }
        force = jour;
        vue.transformDirection(sortie.set(x, Math.max(y, 0.12f), 0.34f)).normalize();
    }

    public static float force() {
        return force;
    }

    private static ShaderInstance lire() {
        return programme;
    }

    /** Lueur d'un feu tout proche sur les pièces pleines (couleur et force), jusqu'au prochain {@link #commencer}. */
    public static void chaleur(float r, float g, float b, float force) {
        programme.safeGetUniform("Chaleur").set(r, g, b, force);
    }

    public static void mode(int m) {
        programme.safeGetUniform("Mode").set((float) m);
        if (m == PLEIN) {
            RenderSystem.disableBlend();
            RenderSystem.depthMask(true);
            RenderSystem.enableCull();
            return;
        }
        RenderSystem.enableBlend();
        RenderSystem.depthMask(false);
        if (m == FEUX) RenderSystem.blendFunc(GlStateManager.SourceFactor.ONE, GlStateManager.DestFactor.ONE);
        else RenderSystem.defaultBlendFunc();
    }

    public static void teinte(float r, float g, float b, float a) {
        RenderSystem.setShaderColor(r, g, b, a);
    }

    public static void dessiner(Maille.Piece p) {
        if (p != null && p.tampon != null) dessiner(p.tampon, p.matrice);
    }

    /** Une pièce posée ailleurs que sur son appareil (morceau qui vole). */
    public static void dessiner(Maille.Piece p, Matrix4f m) {
        if (p != null && p.tampon != null) dessiner(p.tampon, m);
    }

    private static void dessiner(VertexBuffer t, Matrix4f m) {
        if (absente) return;
        t.bind();
        t.drawWithShader(m, projection, programme);
    }

    public static void finir() {
        VertexBuffer.unbind();
        RenderSystem.setShaderColor(1f, 1f, 1f, 1f);
        RenderSystem.defaultBlendFunc();
        RenderSystem.disableBlend();
        RenderSystem.depthMask(true);
        RenderSystem.enableCull();
        Minecraft.getInstance().gameRenderer.lightTexture().turnOffLightLayer();
        RenderSystem.setShader(GameRenderer::getPositionColorShader);
    }

    /** Matrice d'un appareil : place par rapport à la caméra, lacet, tangage et roulis (degrés) autour du pivot (blocs), repère du modèle. */
    public static Matrix4f poser(Matrix4f sortie, Matrix4f vue, double x, double y, double z, float lacet, float tangage, float roulis,
                                 float px, float py, float pz, float echelle) {
        sortie.set(vue).translate((float) x, (float) y, (float) z).rotateY((180f - lacet) * Mth.DEG_TO_RAD);
        if (px != 0f || py != 0f || pz != 0f) sortie.translate(px * echelle, py * echelle, pz * echelle);
        sortie.rotateX(-tangage * Mth.DEG_TO_RAD).rotateZ(-roulis * Mth.DEG_TO_RAD);
        if (px != 0f || py != 0f || pz != 0f) sortie.translate(-px * echelle, -py * echelle, -pz * echelle);
        return sortie.scale(-echelle, -echelle, echelle);
    }

    /** Image de l'appareil, en trois tailles de plus en plus petites la première fois : nette de près, jamais de points qui dansent au loin. */
    private static void lier(ResourceLocation image) {
        AbstractTexture t = Minecraft.getInstance().getTextureManager().getTexture(image);
        RenderSystem.setShaderTexture(0, t.getId());
        absente = false;
        if (LISSEES.contains(image)) return;
        GlStateManager._bindTexture(t.getId());
        // image encore en lecture en arrière-plan : rien à réduire et rien à dessiner, on repassera à l'image suivante
        absente = GL11.glGetTexLevelParameteri(GL11.GL_TEXTURE_2D, 0, GL11.GL_TEXTURE_WIDTH) <= 0;
        if (absente) return;
        LISSEES.add(image);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL30.GL_TEXTURE_MAX_LEVEL, 3);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL30.GL_TEXTURE_MAX_LOD, 3f);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL14.GL_TEXTURE_LOD_BIAS, -0.35f);
        GL30.glGenerateMipmap(GL11.GL_TEXTURE_2D);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MIN_FILTER, GL11.GL_LINEAR_MIPMAP_LINEAR);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MAG_FILTER, GL11.GL_LINEAR);
    }

    /** Images relues ou arrivées en arrière-plan : leurs petites tailles sont à refaire. */
    public static void oublier(ResourceLocation image) {
        LISSEES.remove(image);
    }
}
