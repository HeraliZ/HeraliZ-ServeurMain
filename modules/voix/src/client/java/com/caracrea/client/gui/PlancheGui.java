package com.caracrea.client.gui;

import com.caracrea.CaraCrea;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.platform.TextureUtil;
import com.mojang.blaze3d.vertex.BufferBuilder;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import org.joml.Matrix4f;

/**
 * Une seule texture pour toutes les petites images d'un écran : elle se remplit morceau par morceau et se dessine d'un coup.
 * Elle n'existe que sur la carte graphique (4 octets par pixel, aucune copie en mémoire vive), et {@link #fermer} la rend.
 */
final class PlancheGui extends AbstractTexture {
    /** Bord transparent posé autour de chaque morceau : au plus un pixel de lissage ne prend rien à son voisin. */
    static final int BORD = 1;

    private final int largeur;
    private final int hauteur;
    private final ResourceLocation lieu;
    private BufferBuilder tampon;
    private Matrix4f matrice;

    PlancheGui(String nom, int largeur, int hauteur) {
        this.largeur = largeur;
        this.hauteur = hauteur;
        lieu = new ResourceLocation(CaraCrea.MOD_ID, nom);
        TextureUtil.prepareImage(getId(), largeur, hauteur);
        Minecraft.getInstance().getTextureManager().register(lieu, this);
    }

    /** Rien à lire dans les ressources du jeu. */
    @Override
    public void load(ResourceManager ressources) {
    }

    /** Pose une image ARGB en ({@code x}, {@code y}), à {@link #BORD} pixel au moins du bord de la planche, et envoie ce seul morceau. */
    void poser(int x, int y, int w, int h, int[] argb) {
        try (NativeImage image = new NativeImage(w + 2 * BORD, h + 2 * BORD, true)) {
            for (int j = 0, i = 0; j < h; j++) {
                for (int k = 0; k < w; k++, i++) {
                    int c = argb[i];
                    // Minecraft range ses pixels en alpha, bleu, vert, rouge
                    image.setPixelRGBA(BORD + k, BORD + j, c & 0xFF00FF00 | (c & 0xFF) << 16 | c >> 16 & 0xFF);
                }
            }
            bind();
            image.upload(0, x - BORD, y - BORD, 0, 0, w + 2 * BORD, h + 2 * BORD, true, true, false, false);
        }
    }

    /** À appeler avant une suite de {@link #dessiner}, puis {@link #finir}. */
    void commencer(GuiGraphics g) {
        tampon = CreatorUi.images(g, lieu);
        matrice = g.pose().last().pose();
    }

    /** Le morceau ({@code x}, {@code y}, {@code w}, {@code h}) de la texture, sur le rectangle donné de l'écran. */
    void dessiner(float x0, float y0, float x1, float y1, int x, int y, int w, int h, int argb) {
        CreatorUi.image(tampon, matrice, x0, y0, x1, y1, (float) x / largeur, (float) y / hauteur, (float) (x + w) / largeur, (float) (y + h) / hauteur, argb);
    }

    void finir() {
        CreatorUi.finImages();
        tampon = null;
    }

    void fermer() {
        Minecraft.getInstance().getTextureManager().release(lieu);
    }
}
