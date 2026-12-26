package fr.heraliz.carte.client;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import fr.heraliz.carte.HeralizCarte;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;

/**
 * Signes, cadres et cases de la carte en vrais pixels de Minecraft (24/12) : un point de l'image = un pixel de l'interface. Dessins à nous, écrits par
 * {@code modules/monde/outils/carte_pixels.py} ; tout ce qui est posé entre {@link #debut} et {@link #fin} part d'un seul envoi.
 */
final class Pixels {
    private Pixels() {
    }

    /** Signes de l'image, dans l'ordre de carte_pixels.py. Petites versions : vues de loin. */
    static final int SORTIE = 0, SORTIE_FERMEE = 1, RECYCLEUR = 2, GARE = 3, DRAPEAU = 4, MAISON = 5, POINT = 6, MEMBRE = 7, GRILLE = 8, MUR = 9, FLECHE = 10, AVION = 11,
            MILITAIRE = 12, ECLAIR = 13, USINE = 14, ANCRE = 15, CROIX = 16, PING = 17, HELICO = 18, EPAVE = 19, SORTIE_P = 20, SORTIE_FERMEE_P = 21, RECYCLEUR_P = 22, GARE_P = 23,
            ALLIE = 24, PLUS = 25, MOINS = 26, PLEIN = 27, CONVOI = 28, NAVIRE = 29, PLATEFORME = 30;
    private static final ResourceLocation IMAGE = HeralizCarte.id("textures/gui/carte.png");
    private static final float LARGEUR = 128f, HAUTEUR = 48f;
    private static final int CASE = 12, PAR_LIGNE = 10;
    /** Pierre des cadres : bord noir, arête claire, arête sombre, fond. */
    private static final int NOIR = 0xFF0A0808, CLAIR = 0xFF706E6A, OMBRE = 0xFF141212, PIERRE = 0xFF262423;

    private static BufferBuilder tampon;
    private static Matrix4f pose;

    static void debut(GuiGraphics g) {
        g.flush();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.setShader(GameRenderer::getPositionTexColorShader);
        RenderSystem.setShaderTexture(0, IMAGE);
        tampon = Tesselator.getInstance().getBuilder();
        tampon.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX_COLOR);
        pose = g.pose().last().pose();
    }

    static void fin() {
        BufferUploader.drawWithShader(tampon.end());
    }

    private static void sommet(float x, float y, float u, float v, int c) {
        tampon.vertex(pose, x, y, 0).uv(u / LARGEUR, v / HAUTEUR).color(c >> 16 & 0xFF, c >> 8 & 0xFF, c & 0xFF, c >>> 24).endVertex();
    }

    /** Le signe n, son dessin centré sur le pixel (x, y). */
    static void signe(int n, int x, int y, int argb) {
        float u = n % PAR_LIGNE * CASE, v = n / PAR_LIGNE * CASE;
        int x0 = x - 5, y0 = y - 5;
        sommet(x0, y0 + CASE, u, v + CASE, argb);
        sommet(x0 + CASE, y0 + CASE, u + CASE, v + CASE, argb);
        sommet(x0 + CASE, y0, u + CASE, v, argb);
        sommet(x0, y0, u, v, argb);
    }

    /** Le signe n tourné autour du milieu de son dessin (radians, sens des aiguilles d'une montre), par seizièmes de tour comme sur la carte de Minecraft. */
    static void tourne(int n, float x, float y, float angle, int argb) {
        float a = Math.round(angle / Mth.TWO_PI * 16) * Mth.TWO_PI / 16, c = Mth.cos(a), s = Mth.sin(a), r = 4.5f, u = n % PAR_LIGNE * CASE + 1, v = n / PAR_LIGNE * CASE + 1, d = 9;
        sommet(x - r * c - r * s, y - r * s + r * c, u, v + d, argb);
        sommet(x + r * c - r * s, y + r * s + r * c, u + d, v + d, argb);
        sommet(x + r * c + r * s, y + r * s - r * c, u + d, v, argb);
        sommet(x - r * c + r * s, y - r * s - r * c, u, v, argb);
    }

    static void rect(float x0, float y0, float x1, float y1, int argb) {
        if (x1 <= x0 || y1 <= y0) return;
        float u = PLEIN % PAR_LIGNE * CASE + 5.5f, v = PLEIN / PAR_LIGNE * CASE + 5.5f;
        sommet(x0, y1, u, v, argb);
        sommet(x1, y1, u, v, argb);
        sommet(x1, y0, u, v, argb);
        sommet(x0, y0, u, v, argb);
    }

    /** Panneau de pierre, coins d'un pixel retirés comme les fenêtres de Minecraft. */
    static void cadre(int x0, int y0, int x1, int y1) {
        rect(x0 + 1, y0, x1 - 1, y1, NOIR);
        rect(x0, y0 + 1, x0 + 1, y1 - 1, NOIR);
        rect(x1 - 1, y0 + 1, x1, y1 - 1, NOIR);
        rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, CLAIR);
        rect(x0 + 2, y0 + 2, x1 - 1, y1 - 1, OMBRE);
        rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, PIERRE);
    }

    /** Case de 20 comme celles de la barre d'objets. */
    static void caseObjet(int x, int y, boolean actif, boolean survol) {
        rect(x, y, x + 20, y + 20, 0xFF120F0F);
        rect(x + 1, y + 1, x + 19, y + 19, actif ? 0xFF8B8985 : 0xFF4A4846);
        rect(x + 2, y + 2, x + 19, y + 19, 0xFF363433);
        rect(x + 2, y + 2, x + 18, y + 18, survol ? 0xFF5C5957 : actif ? 0xFF484644 : 0xFF282626);
    }

    /** Bouton de pierre large, clair sous la souris. */
    static void bouton(int x0, int y0, int x1, int y1, boolean survol, int teinte) {
        rect(x0, y0, x1, y1, survol ? 0xFFF4F1EA : 0xFF120F0F);
        rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, teinte);
        rect(x0 + 1, y0 + 1, x1 - 1, y0 + 2, 0x3CFFFFFF);
        rect(x0 + 1, y1 - 3, x1 - 1, y1 - 1, 0x50000000);
    }
}
