package fr.heralisz.utils.zombies.client;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.platform.TextureUtil;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.renderer.texture.SimpleTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;

import java.io.IOException;
import java.io.InputStream;

/**
 * Peau de zombie envoyee a la carte graphique avec ses images reduites (128, 64, 32 et 16 points) : de pres, les pixels
 * restent nets ; de loin, la peau ne scintille pas et se lit plus vite. Tout est calcule une fois, au chargement.
 * Le decoupage d'une peau est aligne sur 4 unites : aucune image reduite ne melange deux pieces du corps.
 */
final class PeauZombie extends SimpleTexture {
    private static final int NIVEAUX = 4;

    PeauZombie(ResourceLocation lieu) {
        super(lieu);
    }

    @Override
    public void load(ResourceManager rm) throws IOException {
        NativeImage base;
        try (InputStream in = rm.open(location)) {
            base = NativeImage.read(in);
        }
        NativeImage[] n = niveaux(base);
        if (RenderSystem.isOnRenderThreadOrInit()) envoyer(n);
        else RenderSystem.recordRenderCall(() -> envoyer(n));
    }

    private void envoyer(NativeImage[] n) {
        TextureUtil.prepareImage(getId(), n.length - 1, n[0].getWidth(), n[0].getHeight());
        for (int i = 0; i < n.length; i++) {
            n[i].upload(i, 0, 0, 0, 0, n[i].getWidth(), n[i].getHeight(), false, false, true, true);
        }
    }

    /** Minecraft redemande a chaque dessin « sans flou, sans images reduites » : ici, toujours nettes et reduites. */
    @Override
    public void setFilter(boolean flou, boolean reduites) {
        super.setFilter(false, true);
    }

    private static NativeImage[] niveaux(NativeImage base) {
        int k = 0;
        while (k < NIVEAUX && Math.min(base.getWidth(), base.getHeight()) >> (k + 1) >= 8) k++;
        NativeImage[] n = new NativeImage[k + 1];
        n[0] = base;
        for (int i = 1; i <= k; i++) n[i] = moitie(n[i - 1]);
        return n;
    }

    private static NativeImage moitie(NativeImage a) {
        int w = a.getWidth() / 2, h = a.getHeight() / 2;
        NativeImage r = new NativeImage(w, h, false);
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                r.setPixelRGBA(x, y, moyenne(a.getPixelRGBA(2 * x, 2 * y), a.getPixelRGBA(2 * x + 1, 2 * y),
                        a.getPixelRGBA(2 * x, 2 * y + 1), a.getPixelRGBA(2 * x + 1, 2 * y + 1)));
            }
        }
        return r;
    }

    /** Couleurs moyennes selon l'opacite (un point vide ne noircit rien) ; quatre points pleins ou vides : le bord reste franc. */
    private static int moyenne(int a, int b, int c, int d) {
        int oa = a >>> 24, ob = b >>> 24, oc = c >>> 24, od = d >>> 24, o = oa + ob + oc + od;
        if (o == 0) return 0;
        int r = 0;
        for (int s = 0; s < 24; s += 8) {
            int t = ((a >> s) & 255) * oa + ((b >> s) & 255) * ob + ((c >> s) & 255) * oc + ((d >> s) & 255) * od;
            r |= ((t + o / 2) / o) << s;
        }
        boolean franc = oa % 255 == 0 && ob % 255 == 0 && oc % 255 == 0 && od % 255 == 0;
        int al = franc ? (o >= 510 ? 255 : 0) : (o + 2) / 4;
        return r | al << 24;
    }
}
