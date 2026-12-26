package fr.heralisz.utils.train;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.platform.TextureUtil;
import com.mojang.blaze3d.systems.RenderSystem;
import fr.heralisz.utils.HeraliszUtils;
import java.io.IOException;
import java.io.InputStream;
import java.util.ArrayDeque;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;
import org.lwjgl.opengl.GL13;

/**
 * Ce que sont les groupes d'un modèle HZT1 (outils/train, outils/cine_decor), et leurs images. Format du fichier : « HZT1 », nombre de groupes, puis par
 * groupe : nom, texture, nature, glissement (3 flottants), numéro de porte (-1 : aucune), nombre de sommets, sommets de 28 octets (position, uv,
 * couleur, normale), petit-boutiste. Il est lu par {@link RameMaille}.
 * <p>
 * Images (26/12 : la première fois qu'un train entrait dans le champ, le jeu se figeait 86 ms) : lues, décodées et réduites (cinq tailles) hors du fil
 * d'affichage, puis envoyées à la carte par morceaux d'un demi-mégaoctet, quelques-uns par image du jeu ({@link #avancer}).
 */
@OnlyIn(Dist.CLIENT)
public final class ModeleTrain {
    public static final int OPAQUE = 0, VERRE = 1, INTERIEUR = 2, LUMIERE = 3, FAISCEAU = 4;
    /** Tailles réduites de chaque image ; morceau envoyé d'un coup (octets). */
    private static final int REDUITES = 5, MORCEAU = 1 << 19;
    private static final Map<ResourceLocation, Image> IMAGES = new HashMap<>();
    /** Images lues ou en cours de lecture, pas encore entières sur la carte. */
    private static final ArrayDeque<Image> A_ENVOYER = new ArrayDeque<>();

    private ModeleTrain() {}

    private static final class Image extends AbstractTexture {
        private final ResourceLocation lieu;
        private CompletableFuture<NativeImage[]> lecture;
        private NativeImage[] tailles;
        private int taille, ligne;
        private boolean prete;

        Image(ResourceLocation lieu) {
            this.lieu = lieu;
        }

        /** Première demande, ou ressources rechargées : l'image est relue en arrière-plan. */
        @Override
        public void load(ResourceManager r) {
            abandonner();
            prete = false;
            lecture = CompletableFuture.supplyAsync(() -> lire(r, lieu), Util.backgroundExecutor());
            A_ENVOYER.add(this);
            RameRendu.imagesARevoir();
        }

        /** Un morceau de plus sur la carte graphique ; vrai quand l'image est entière. Attend la lecture si elle n'est pas finie. */
        private boolean morceau() {
            RenderSystem.activeTexture(GL13.GL_TEXTURE0);
            if (tailles == null) {
                tailles = lecture.join();
                TextureUtil.prepareImage(getId(), tailles.length - 1, tailles[0].getWidth(), tailles[0].getHeight());
                return false;
            }
            NativeImage n = tailles[taille];
            int l = Math.min(n.getHeight() - ligne, Math.max(1, MORCEAU / (n.getWidth() * 4)));
            GlStateManager._bindTexture(getId());
            n.upload(taille, 0, ligne, 0, ligne, n.getWidth(), l, true, false, tailles.length > 1, false);
            ligne += l;
            if (ligne < n.getHeight()) return false;
            n.close();
            ligne = 0;
            if (++taille < tailles.length) return false;
            tailles = null;
            lecture = null;
            taille = 0;
            return prete = true;
        }

        private void abandonner() {
            A_ENVOYER.remove(this);
            if (lecture != null) lecture.thenAccept(l -> {
                for (NativeImage n : l) n.close();
            });
            lecture = null;
            tailles = null;
            taille = ligne = 0;
        }
    }

    /** Hors du fil d'affichage : l'image et ses tailles réduites, chacune moyenne de la précédente (comme le ferait la carte graphique). */
    private static NativeImage[] lire(ResourceManager r, ResourceLocation lieu) {
        NativeImage a;
        try (InputStream in = r.open(lieu)) {
            a = NativeImage.read(in);
        } catch (IOException | RuntimeException ex) {
            HeraliszUtils.LOG.error("Image du train illisible : {}", lieu, ex);
            a = new NativeImage(1, 1, true);
        }
        int n = Math.min(REDUITES, 31 - Integer.numberOfLeadingZeros(Math.min(a.getWidth(), a.getHeight())));
        NativeImage[] l = new NativeImage[n + 1];
        l[0] = a;
        for (int i = 1; i <= n; i++) l[i] = moitie(l[i - 1]);
        return l;
    }

    private static NativeImage moitie(NativeImage a) {
        int w = Math.max(1, a.getWidth() / 2), h = Math.max(1, a.getHeight() / 2);
        NativeImage b = new NativeImage(w, h, false);
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int p = a.getPixelRGBA(2 * x, 2 * y), q = a.getPixelRGBA(2 * x + 1, 2 * y), r = a.getPixelRGBA(2 * x, 2 * y + 1), s = a.getPixelRGBA(2 * x + 1, 2 * y + 1);
                int bas = (p & 0xFF00FF) + (q & 0xFF00FF) + (r & 0xFF00FF) + (s & 0xFF00FF) + 0x20002;
                int haut = (p >>> 8 & 0xFF00FF) + (q >>> 8 & 0xFF00FF) + (r >>> 8 & 0xFF00FF) + (s >>> 8 & 0xFF00FF) + 0x20002;
                b.setPixelRGBA(x, y, bas >>> 2 & 0xFF00FF | (haut >>> 2 & 0xFF00FF) << 8);
            }
        }
        return b;
    }

    private static Image image(ResourceLocation tex) {
        Image i = IMAGES.get(tex);
        if (i == null) {
            IMAGES.put(tex, i = new Image(tex));
            Minecraft.getInstance().getTextureManager().register(tex, i);
        }
        return i;
    }

    /** Fait lire cette image en arrière-plan, si ce n'est pas déjà fait. */
    public static void demander(ResourceLocation tex) {
        image(tex);
    }

    /** L'image est-elle entière sur la carte graphique ? */
    public static boolean prete(ResourceLocation tex) {
        Image i = IMAGES.get(tex);
        return i != null && i.prete;
    }

    static boolean enCours() {
        return !A_ENVOYER.isEmpty();
    }

    /** Un peu des images lues part à la carte graphique, jusqu'à cette heure (System.nanoTime) ; un morceau dure moins d'un dixième de milliseconde. */
    static void avancer(long fin) {
        for (int k = A_ENVOYER.size(); k > 0 && System.nanoTime() < fin; k--) {
            Image i = A_ENVOYER.peek();
            if (i.lecture.isDone()) {
                while (!i.prete && System.nanoTime() < fin) i.morceau();
                if (!i.prete) return;
                A_ENVOYER.poll();
            } else {
                A_ENVOYER.add(A_ENVOYER.poll());                            // encore en lecture : la suivante est peut-être prête
            }
        }
    }

    /** Texture du groupe pour le dessin qui suit ; pas encore entière (joueur arrivé tout contre un train), elle l'est tout de suite. */
    public static void lier(ResourceLocation tex) {
        Image i = image(tex);
        if (!i.prete) {
            while (!i.morceau()) {
                // jusqu'au bout
            }
            A_ENVOYER.remove(i);
        }
        RenderSystem.setShaderTexture(0, i.getId());
    }

    /** Rend une image à la carte graphique ; elle sera relue si on la redemande. */
    public static void oublierImage(ResourceLocation tex) {
        Image i = IMAGES.remove(tex);
        if (i == null) return;
        i.abandonner();
        Minecraft.getInstance().getTextureManager().release(tex);
    }
}
