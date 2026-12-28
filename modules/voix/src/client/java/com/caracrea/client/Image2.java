package com.caracrea.client;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.platform.TextureUtil;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.server.packs.resources.ResourceManager;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL30;

/**
 * L'image d'un personnage version 2, gardée seulement par la carte graphique : envoyée une fois quand le personnage est fabriqué, lissée
 * (elle est fine : sans réductions toutes prêtes, ses détails scintilleraient de loin). Ensuite, seules les deux petites bandes du visage
 * (yeux, bouche) sont remplacées quand le personnage cligne ou parle.
 */
final class Image2 extends AbstractTexture {
    /** Réductions de moitié gardées avec l'image (0 : aucune). */
    static final int NIVEAUX = 3;
    private int taille;

    @Override
    public void load(ResourceManager manager) {
    }

    int taille() {
        return taille;
    }

    /**
     * Toujours lissée, avec ses réductions : les types de rendu de Minecraft redemandent à chaque image une texture en gros points
     * (TextureStateShard), ce qui ferait scintiller une image aussi fine dès qu'on s'éloigne.
     */
    @Override
    public void setFilter(boolean blur, boolean mipmap) {
        super.setFilter(true, taille != 0);
    }

    /** Envoie l'image entière et la libère. Fil du rendu seulement. */
    void envoyer(NativeImage image) {
        RenderSystem.assertOnRenderThreadOrInit();
        int cote = image.getWidth();
        if (cote != taille) {
            TextureUtil.prepareImage(getId(), NIVEAUX, cote, cote);
            taille = cote;
        }
        bind();
        // lissée, et bornée à son bord (les pièces ont leur marge : rien ne bave de l'une sur l'autre)
        image.upload(0, 0, 0, 0, 0, cote, cote, true, true, true, true);
        GL30.glGenerateMipmap(GL11.GL_TEXTURE_2D);
    }

    /** Remplace un rectangle, à un niveau de réduction (l'image reste ouverte : elle ressert). Fil du rendu seulement. */
    void envoyerBande(NativeImage image, int niveau, int x, int y) {
        if (taille == 0) {
            return;
        }
        bind();
        image.upload(niveau, x, y, 0, 0, image.getWidth(), image.getHeight(), true, true, true, false);
    }
}
