package fr.heraliz.clashwar.tournoi.client;

import com.mojang.blaze3d.pipeline.TextureTarget;
import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexSorting;
import fr.heraliz.clashwar.HeralizClashWar;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import org.joml.Matrix4f;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL30;

import java.util.UUID;

/**
 * Textures des murs-ecrans du ClashWar ({@value #TL} x {@value #TH} px, a l'echelle du canevas de chaque peintre) : le tableau du
 * tournoi ({@link PeintreTableau}) et, depuis le 21/10, le classement des clans ({@link PeintreClassement}, panneau du
 * spawn). Chacune est peinte hors ecran (cible de rendu) <b>seulement</b> quand ses donnees changent et que quelqu'un la
 * regarde (mur visible dans les 3 dernieres secondes), au debut de l'image. Le mur n'affiche ensuite qu'un quadrilatere
 * texture : rendu net (mipmaps), aucune allocation par image. L'ecran {@code /clashwar tableau} dessine lui-meme les
 * rencontres a leur vraie taille depuis le 23/12 ({@link EcranTableau}). Fil de rendu.
 */
public final class TextureTableau {
    private TextureTableau() {
    }

    public static final int TL = 2048, TH = 1024;
    public static final ResourceLocation ID = HeralizClashWar.id("dynamic/cw_tableau");

    /** Peintre d'une surface : son canevas (deux fois plus large que haut) deja mis a l'echelle, pixels physiques par unite, joueur local. */
    interface Peintre {
        void peindre(GuiGraphics g, float pxParUnite, @javax.annotation.Nullable UUID moi);
    }

    /** Une texture de mur : cible de rendu, version des donnees peintes, derniere demande. */
    static final class Surface {
        private final ResourceLocation id;
        private final java.util.function.IntSupplier version;
        private final Peintre peintre;
        /** Largeur du canevas du peintre (unites). */
        private final int canevas;
        private TextureTarget cible;
        private int versionDessinee = Integer.MIN_VALUE;
        private long demandeMs;
        private UUID moiDessine;
        private boolean prete;

        Surface(ResourceLocation id, java.util.function.IntSupplier version, int canevas, Peintre peintre) {
            this.id = id;
            this.version = version;
            this.canevas = canevas;
            this.peintre = peintre;
        }

        /** Signale qu'on va afficher la texture (a appeler a chaque image d'affichage) ; rend son identifiant. */
        ResourceLocation demander() {
            demandeMs = Util.getMillis();
            return id;
        }

        boolean prete() {
            return prete;
        }

        void invalider() {
            versionDessinee = Integer.MIN_VALUE;
        }

        void vider() {
            invalider();
            prete = false;
        }

        void avantImage(Minecraft mc) {
            if (mc.level == null || Util.getMillis() - demandeMs > 3000) return;
            UUID moi = mc.player != null ? mc.player.getUUID() : null;
            int v = version.getAsInt();
            if (versionDessinee == v && java.util.Objects.equals(moi, moiDessine)) return;
            try {
                dessiner(mc, moi);
            } catch (RuntimeException ex) {
                HeralizClashWar.LOG.error("[clashwar] dessin du mur {} en erreur", id, ex);
                mc.getMainRenderTarget().bindWrite(true);
            }
            versionDessinee = v;
            moiDessine = moi;
        }

        private void dessiner(Minecraft mc, UUID moi) {
            if (cible == null) {
                cible = new TextureTarget(TL, TH, true, Minecraft.ON_OSX);
                cible.setFilterMode(GL11.GL_LINEAR);
                mc.getTextureManager().register(id, new Cible(cible.getColorTextureId()));
            }
            cible.setClearColor(0f, 0f, 0f, 0f);
            cible.clear(Minecraft.ON_OSX);
            cible.bindWrite(true);
            Matrix4f projection = RenderSystem.getProjectionMatrix();
            VertexSorting tri = RenderSystem.getVertexSorting();
            RenderSystem.setProjectionMatrix(new Matrix4f().setOrtho(0f, TL, TH, 0f, 1000f, 21000f), VertexSorting.ORTHOGRAPHIC_Z);
            PoseStack vue = RenderSystem.getModelViewStack();
            vue.pushPose();
            vue.setIdentity();
            vue.translate(0f, 0f, -11000f);
            RenderSystem.applyModelViewMatrix();
            GuiGraphics g = new GuiGraphics(mc, mc.renderBuffers().bufferSource());
            float echelle = TL / (float) canevas;
            g.pose().pushPose();
            g.pose().scale(echelle, echelle, 1f);
            peintre.peindre(g, echelle, moi);
            g.pose().popPose();
            g.flush();
            // alpha opaque partout (les bannieres et les textes ecrivent un alpha partiel) ; profondeur videe pour que
            // le voile passe aussi sur les textes (dessines un peu en avant)
            RenderSystem.clear(GL11.GL_DEPTH_BUFFER_BIT, Minecraft.ON_OSX);
            RenderSystem.colorMask(false, false, false, true);
            g.fill(0, 0, TL, TH, 0xFF000000);
            g.flush();
            RenderSystem.colorMask(true, true, true, true);
            vue.popPose();
            RenderSystem.applyModelViewMatrix();
            RenderSystem.setProjectionMatrix(projection, tri);
            // mipmaps : texte lisible et sans scintillement de loin
            GlStateManager._bindTexture(cible.getColorTextureId());
            GL30.glGenerateMipmap(GL11.GL_TEXTURE_2D);
            GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MIN_FILTER, GL11.GL_LINEAR_MIPMAP_LINEAR);
            GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MAG_FILTER, GL11.GL_LINEAR);
            GlStateManager._bindTexture(0);
            mc.getMainRenderTarget().bindWrite(true);
            prete = true;
        }
    }

    /** Tableau du tournoi. */
    static final Surface TABLEAU = new Surface(ID, CwClient::version, PeintreTableau.L,
            (g, px, moi) -> PeintreTableau.peindre(g, CwClient.vue(), px, moi));
    /** Classement des clans (panneau du spawn). */
    static final Surface CLASSEMENT = new Surface(HeralizClashWar.id("dynamic/cw_classement"), CwClient::versionClassement, PeintreClassement.L,
            (g, px, moi) -> PeintreClassement.peindre(g, CwClient.classement()));

    /** Texture enregistree dont le numero GL est celui de la cible (jamais liberee par le gestionnaire). */
    private static final class Cible extends AbstractTexture {
        Cible(int id) {
            this.id = id;
        }

        @Override
        public void load(ResourceManager rm) {
        }

        @Override
        public void releaseId() {
            // la cible de rendu garde sa texture
        }
    }

    /** Force un nouveau dessin (rechargement des ressources, changement de langue). */
    static void invalider() {
        TABLEAU.invalider();
        CLASSEMENT.invalider();
    }

    /** Debut d'image : repeint ce qui a change et qui est regarde. */
    static void avantImage() {
        Minecraft mc = Minecraft.getInstance();
        TABLEAU.avantImage(mc);
        CLASSEMENT.avantImage(mc);
    }

    /** Deconnexion : les cibles sont gardees (meme taille), le contenu sera repeint. */
    static void vider() {
        TABLEAU.vider();
        CLASSEMENT.vider();
    }
}
