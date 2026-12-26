package fr.heraliz.airstrike.client.gpu;

import com.mojang.blaze3d.pipeline.RenderTarget;
import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import fr.heraliz.airstrike.AirstrikeMod;
import fr.heraliz.noyau.AffichageConfig;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.ShaderInstance;
import org.joml.Matrix4f;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL14;
import org.lwjgl.opengl.GL30;

import java.nio.ByteBuffer;

/**
 * Peindre quelque chose de flou et d'épais (fumée, explosion) dans une image deux fois plus petite, puis la reposer sur l'écran : quatre fois moins de
 * points par couche (26/12). Le reste du jeu garde sa finesse.
 * <pre>
 *   if (DemiEcran.commencer(gauche, bas, droite, haut)) {   // rectangle touché, de -1 à 1 ; faux : dessiner normalement
 *       ... dessiner comme d'habitude, couleur déjà multipliée par l'opacité, mélange ONE et ONE_MINUS_SRC_ALPHA ...
 *       DemiEcran.poser();
 *   }
 * </pre>
 * <p>La profondeur de l'écran est relue en petit, un point sur deux gardant le plus proche et l'autre le plus lointain : au moment de reposer, chaque
 * point de l'écran ne prend que les points voisins qui sont à sa distance. Pas d'escalier autour d'un joueur, pas de fumée sur un grillage qui est
 * devant elle, et un joueur dans la fumée n'est pas plus visible que dans le dessin normal.</p>
 * <p>Rien n'existe tant que {@link #commencer} n'est pas appelé, et tout est rendu à la carte graphique trois secondes après le dernier usage. Si la
 * carte refuse, une ligne au journal et {@link #commencer} rend toujours faux : le dessin normal reprend. Sert à l'écran de fumée et au gaz ; prévu
 * aussi pour l'explosion de la cinématique et la fumée de l'épave, sans y être branché.</p>
 */
public final class DemiEcran {
    private static final long GARDE = 3000;
    private static ShaderInstance profondeur, pose;
    private static boolean refuse;
    private static int cadre, fumee, loin, tampon, plein;
    private static int largeur, hauteur, petiteL, petiteH, couleurEcran;
    private static float x0, y0, x1, y1;
    private static long dernier;
    private static BufferBuilder sommets;
    private static VertexBuffer carre;
    private static final Matrix4f NEUTRE = new Matrix4f();

    private DemiEcran() {
    }

    public static void programmes(ShaderInstance profondeurs, ShaderInstance poses) {
        if (profondeurs != null) profondeur = profondeurs;
        if (poses != null) pose = poses;
        refuse = false;
    }

    /** Programmes lus, carte d'accord, et le serveur le permet ({@code fumee_demi} de {@code heraliz_affichage-server.toml}). */
    public static boolean possible() {
        return !refuse && profondeur != null && pose != null && AffichageConfig.fumeeDemi() && Aeronef.sansPack();
    }

    /** Prépare la petite image, sur ce rectangle seulement. Faux : rien n'a changé, dessiner normalement. */
    public static boolean commencer(float gauche, float bas, float droite, float haut) {
        if (!possible()) return false;
        RenderTarget e = Minecraft.getInstance().getMainRenderTarget();
        // une autre image est en service (capture, pack, qualité « fabuleuse ») : on n'y touche pas
        if (!e.useDepth || GL11.glGetInteger(GL30.GL_DRAW_FRAMEBUFFER_BINDING) != e.frameBufferId || e.width != e.viewWidth || e.height != e.viewHeight) return false;
        if (cadre == 0 || largeur != e.width || hauteur != e.height || couleurEcran != e.getColorTextureId()) {
            liberer();
            if (!creer(e)) {
                liberer();
                e.bindWrite(true);
                return false;
            }
        }
        dernier = System.currentTimeMillis();
        float mx = 4f / petiteL, my = 4f / petiteH;                      // deux points de marge : le lissage lit les voisins
        x0 = Math.max(-1f, gauche - mx);
        y0 = Math.max(-1f, bas - my);
        x1 = Math.min(1f, droite + mx);
        y1 = Math.min(1f, haut + my);
        GlStateManager._glBindFramebuffer(GL30.GL_FRAMEBUFFER, cadre);
        RenderSystem.viewport(0, 0, petiteL, petiteH);
        GL11.glDrawBuffer(GL30.GL_COLOR_ATTACHMENT0);
        RenderSystem.colorMask(true, true, true, true);
        RenderSystem.clearColor(0f, 0f, 0f, 0f);
        RenderSystem.clear(GL11.GL_COLOR_BUFFER_BIT, Minecraft.ON_OSX);
        // la profondeur de l'écran, en petit : dans le tampon de profondeur, et dans une image pour la reposée
        GL11.glDrawBuffer(GL30.GL_COLOR_ATTACHMENT1);
        RenderSystem.enableDepthTest();
        RenderSystem.depthFunc(GL11.GL_ALWAYS);
        RenderSystem.depthMask(true);
        RenderSystem.disableBlend();
        RenderSystem.disableCull();
        profondeur.setSampler("Profondeur", e.getDepthTextureId());
        profondeur.safeGetUniform("Taille").set((float) largeur, (float) hauteur);
        profondeur.safeGetUniform("Petite").set((float) petiteL, (float) petiteH);
        profondeur.safeGetUniform("Vue").set(0.05f, Minecraft.getInstance().gameRenderer.getDepthFar());
        rectangle(profondeur);
        GL11.glDrawBuffer(GL30.GL_COLOR_ATTACHMENT0);
        RenderSystem.depthFunc(GL11.GL_LEQUAL);
        return true;
    }

    /** Repose la petite image sur l'écran, et remet l'écran en service. */
    public static void poser() {
        RenderTarget e = Minecraft.getInstance().getMainRenderTarget();
        // l'image de l'écran sans sa profondeur : on la lit, elle ne peut pas être en service en même temps
        GlStateManager._glBindFramebuffer(GL30.GL_FRAMEBUFFER, plein);
        RenderSystem.viewport(0, 0, largeur, hauteur);
        RenderSystem.disableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.disableCull();
        RenderSystem.enableBlend();
        RenderSystem.blendFunc(GlStateManager.SourceFactor.ONE, GlStateManager.DestFactor.ONE_MINUS_SRC_ALPHA);
        pose.setSampler("Fumee", fumee);
        pose.setSampler("Loin", loin);
        pose.setSampler("Profondeur", e.getDepthTextureId());
        pose.safeGetUniform("Taille").set((float) largeur, (float) hauteur);
        pose.safeGetUniform("Petite").set((float) petiteL, (float) petiteH);
        pose.safeGetUniform("Vue").set(0.05f, Minecraft.getInstance().gameRenderer.getDepthFar());
        rectangle(pose);
        e.bindWrite(true);
        RenderSystem.enableDepthTest();
    }

    private static void rectangle(ShaderInstance s) {
        if (sommets == null) sommets = new BufferBuilder(256);
        sommets.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION);
        sommets.vertex(x0, y0, 0).endVertex();
        sommets.vertex(x1, y0, 0).endVertex();
        sommets.vertex(x1, y1, 0).endVertex();
        sommets.vertex(x0, y1, 0).endVertex();
        BufferBuilder.RenderedBuffer r = sommets.end();
        if (carre == null) carre = new VertexBuffer(VertexBuffer.Usage.DYNAMIC);
        carre.bind();
        carre.upload(r);
        carre.drawWithShader(NEUTRE, NEUTRE, s);
        VertexBuffer.unbind();
    }

    private static boolean creer(RenderTarget e) {
        try {
            for (int i = 0; i < 16 && GL11.glGetError() != 0; i++) ;      // erreurs d'avant : pas les nôtres
            largeur = e.width;
            hauteur = e.height;
            petiteL = Math.max(1, (largeur + 1) / 2);
            petiteH = Math.max(1, (hauteur + 1) / 2);
            couleurEcran = e.getColorTextureId();
            fumee = image(GL11.GL_RGBA8, GL11.GL_RGBA, GL11.GL_UNSIGNED_BYTE, GL11.GL_LINEAR);
            loin = image(GL30.GL_RG32F, GL30.GL_RG, GL11.GL_FLOAT, GL11.GL_LINEAR);
            tampon = GL30.glGenRenderbuffers();
            GL30.glBindRenderbuffer(GL30.GL_RENDERBUFFER, tampon);
            GL30.glRenderbufferStorage(GL30.GL_RENDERBUFFER, GL14.GL_DEPTH_COMPONENT24, petiteL, petiteH);
            GL30.glBindRenderbuffer(GL30.GL_RENDERBUFFER, 0);
            cadre = GlStateManager.glGenFramebuffers();
            GlStateManager._glBindFramebuffer(GL30.GL_FRAMEBUFFER, cadre);
            GlStateManager._glFramebufferTexture2D(GL30.GL_FRAMEBUFFER, GL30.GL_COLOR_ATTACHMENT0, GL11.GL_TEXTURE_2D, fumee, 0);
            GlStateManager._glFramebufferTexture2D(GL30.GL_FRAMEBUFFER, GL30.GL_COLOR_ATTACHMENT1, GL11.GL_TEXTURE_2D, loin, 0);
            GL30.glFramebufferRenderbuffer(GL30.GL_FRAMEBUFFER, GL30.GL_DEPTH_ATTACHMENT, GL30.GL_RENDERBUFFER, tampon);
            int a = GlStateManager.glCheckFramebufferStatus(GL30.GL_FRAMEBUFFER);
            plein = GlStateManager.glGenFramebuffers();
            GlStateManager._glBindFramebuffer(GL30.GL_FRAMEBUFFER, plein);
            GlStateManager._glFramebufferTexture2D(GL30.GL_FRAMEBUFFER, GL30.GL_COLOR_ATTACHMENT0, GL11.GL_TEXTURE_2D, couleurEcran, 0);
            int b = GlStateManager.glCheckFramebufferStatus(GL30.GL_FRAMEBUFFER), erreur = GL11.glGetError();
            if (a == GL30.GL_FRAMEBUFFER_COMPLETE && b == GL30.GL_FRAMEBUFFER_COMPLETE && erreur == 0) return true;
            AirstrikeMod.LOGGER.warn("Fumée en demi-taille refusée par la carte graphique (états {} et {}, erreur {}) : dessin normal", a, b, erreur);
        } catch (RuntimeException x) {
            AirstrikeMod.LOGGER.warn("Fumée en demi-taille impossible : dessin normal", x);
        }
        refuse = true;
        return false;
    }

    private static int image(int interne, int format, int type, int lissage) {
        int t = GlStateManager._genTexture();
        GlStateManager._bindTexture(t);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MIN_FILTER, lissage);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MAG_FILTER, lissage);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_WRAP_S, GL14.GL_CLAMP_TO_EDGE);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_WRAP_T, GL14.GL_CLAMP_TO_EDGE);
        GL11.glTexImage2D(GL11.GL_TEXTURE_2D, 0, interne, petiteL, petiteH, 0, format, type, (ByteBuffer) null);
        GlStateManager._bindTexture(0);
        return t;
    }

    /** À chaque tick : le nuage est parti depuis trois secondes, tout est rendu. Rien à faire sinon. */
    public static void entretien() {
        if (cadre != 0 && System.currentTimeMillis() - dernier > GARDE) liberer();
    }

    /** Une petite image est-elle en mémoire graphique ? (essais) */
    public static boolean enMemoire() {
        return cadre != 0;
    }

    public static void liberer() {
        if (cadre != 0) GlStateManager._glDeleteFramebuffers(cadre);
        if (plein != 0) GlStateManager._glDeleteFramebuffers(plein);
        if (fumee != 0) GlStateManager._deleteTexture(fumee);
        if (loin != 0) GlStateManager._deleteTexture(loin);
        if (tampon != 0) GL30.glDeleteRenderbuffers(tampon);
        if (carre != null) carre.close();
        carre = null;
        cadre = plein = fumee = loin = tampon = 0;
    }
}
