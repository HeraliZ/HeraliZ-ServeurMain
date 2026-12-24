package com.caracrea.client.gui;

import com.caracrea.CaraCrea;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.vertex.BufferBuilder;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.resources.ResourceLocation;
import org.joml.Matrix4f;

/** Une seule texture pour toutes les petites images d'un écran : elle se remplit morceau par morceau et se dessine d'un coup. */
final class PlancheGui {
    private final int largeur;
    private final int hauteur;
    private final ResourceLocation lieu;
    private final DynamicTexture texture;
    private BufferBuilder tampon;
    private Matrix4f matrice;

    PlancheGui(String nom, int largeur, int hauteur) {
        this.largeur = largeur;
        this.hauteur = hauteur;
        texture = new DynamicTexture(largeur, hauteur, true);
        lieu = new ResourceLocation(CaraCrea.MOD_ID, nom);
        Minecraft.getInstance().getTextureManager().register(lieu, texture);
        texture.upload();                              // vide et transparente avant ses premières images
    }

    /** Pose une image ARGB en ({@code x}, {@code y}) et envoie ce seul morceau à la carte graphique. */
    void poser(int x, int y, int w, int h, int[] argb) {
        NativeImage image = texture.getPixels();
        if (image == null) {
            return;
        }
        for (int j = 0, i = 0; j < h; j++) {
            for (int k = 0; k < w; k++, i++) {
                int c = argb[i];
                // Minecraft range ses pixels en alpha, bleu, vert, rouge
                image.setPixelRGBA(x + k, y + j, c & 0xFF00FF00 | (c & 0xFF) << 16 | c >> 16 & 0xFF);
            }
        }
        texture.bind();
        image.upload(0, x, y, x, y, w, h, true, true, false, false);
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
