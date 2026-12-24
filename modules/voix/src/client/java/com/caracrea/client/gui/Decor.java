package com.caracrea.client.gui;

import com.caracrea.CaraCrea;
import com.mojang.blaze3d.vertex.BufferBuilder;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.texture.TextureManager;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;

import static com.caracrea.client.gui.CreatorUi.a;

/**
 * Le décor du créateur : une clairière de la carte au petit matin (une photo du jeu : sol net sous les pieds, forêt floue,
 * brume dorée derrière le personnage), avec des rayons qui respirent et quelques poussières dans la lumière. Quand la vue
 * s'approche du visage, la forêt devient plus floue et bouge moins vite que lui : l'écran a de la profondeur pour le prix
 * de deux images à plat.
 */
final class Decor {
    private static final ResourceLocation CLAIRIERE = new ResourceLocation(CaraCrea.MOD_ID, "textures/gui/createur/clairiere.png");
    private static final ResourceLocation FLOUE = new ResourceLocation(CaraCrea.MOD_ID, "textures/gui/createur/clairiere_floue.png");
    private static final float FORMAT = 16 / 9F;
    /** Où se tient le personnage dans la photo, et ce qu'on voit au milieu quand il est en pied. */
    private static final float PIEDS_U = 0.4375F;
    private static final float MILIEU_V = 0.475F;
    private static final int OR = 0xFFD9A0;

    /** Rayons : départ en haut, arrivée en bas (parts de la largeur), largeurs, force, rythme. */
    private static final float[][] RAYONS = {
            {0.24F, 0.40F, 11, 30, 20, 0.31F}, {0.31F, 0.50F, 16, 42, 26, 0.23F}, {0.39F, 0.585F, 9, 26, 18, 0.41F}, {0.45F, 0.68F, 18, 48, 16, 0.19F}};
    private static final int POUSSIERES = 44;

    /** Fil d'affichage seulement : les images y arrivent, et l'écran s'y ferme. */
    private boolean pret;
    private boolean ferme;
    private float apparition;
    private float temps;

    Decor() {
        TextureManager textures = Minecraft.getInstance().getTextureManager();
        // Lues sur un fil à elles : l'écran s'ouvre sans à-coup, sur un voile sombre où le décor apparaît en fondu. Les fils
        // d'arrière-plan du jeu, eux, peuvent être occupés plusieurs secondes par le monde qui charge (première arrivée).
        Executor fil = tache -> {
            Thread t = new Thread(tache, "CaraCrea backdrop");
            t.setDaemon(true);
            t.start();
        };
        CompletableFuture.allOf(textures.preload(CLAIRIERE, fil), textures.preload(FLOUE, fil)).thenRun(() -> {
            pret = true;
            if (ferme) {
                liberer();                             // l'écran s'est fermé avant : rien ne doit rester en mémoire
            }
        });
    }

    /** {@code pas} : durée de l'image, en soixantièmes de seconde. */
    void avancer(float pas) {
        temps += pas / 60;
        if (pret) {
            apparition = Math.min(1, apparition + 0.05F * pas);
        }
    }

    /**
     * La clairière. {@code cx}, {@code milieu} : le centre de la scène ; {@code zoom} : grossissement du personnage par rapport à
     * la vue en pied ; {@code vise} : hauteur regardée, en blocs ; {@code pitch} : la vue, en degrés au-dessus.
     */
    void fond(GuiGraphics g, float l, float h, float cx, float milieu, float zoom, float vise, float pitch) {
        if (apparition < 1) {
            CreatorUi.rect(g, 0, 0, l, h, a(CreatorUi.NIGHT, 215));
        }
        if (apparition <= 0) {
            return;
        }
        float k = 1.05F * (1 + 0.30F * (float) (Math.log(Math.max(1, zoom)) / Math.log(2)));
        float large = Math.max(l, h * FORMAT) * k;
        float haut = large / FORMAT;
        float v = MILIEU_V + (0.95F - vise) * (vise > 0.95F ? 0.10F : 0.27F) - pitch * 0.0016F;
        float x = Mth.clamp(cx - PIEDS_U * large + 1.6F * Mth.sin(temps * 0.21F), l - large, 0);
        float y = Mth.clamp(milieu - v * haut + 1.0F * Mth.sin(temps * 0.17F + 1), h - haut, 0);
        float flou = Mth.clamp((zoom - 1.15F) / 0.75F, 0, 1) * Mth.clamp((vise - 0.35F) / 0.4F, 0, 1);
        Matrix4f m = g.pose().last().pose();
        if (flou < 1) {
            BufferBuilder b = CreatorUi.images(g, CLAIRIERE);
            CreatorUi.image(b, m, x, y, x + large, y + haut, 0, 0, 1, 1, a(0xFFFFFF, 255 * apparition));
            CreatorUi.finImages();
        }
        if (flou > 0) {
            BufferBuilder b = CreatorUi.images(g, FLOUE);
            CreatorUi.image(b, m, x, y, x + large, y + haut, 0, 0, 1, 1, a(0xFFFFFF, 255 * apparition * flou));
            CreatorUi.finImages();
        }
        for (float[] r : RAYONS) {
            float force = r[4] * (0.70F + 0.30F * Mth.sin(temps * r[5] * 2 + r[0] * 40)) * apparition;
            CreatorUi.rayon(g, l * r[0], -6, l * r[1], h * 0.80F, r[2] * h / 360, r[3] * h / 360, a(OR, force));
        }
        poussieres(g, l, h, cx, false);
    }

    /** L'ombre du personnage dans l'herbe : large du côté opposé au soleil, noire sous les semelles. */
    void ombre(GuiGraphics g, float cx, float pieds, float echelle) {
        CreatorUi.glow(g, cx + 0.16F * echelle, pieds + 0.01F * echelle, 0.74F * echelle, 0.15F * echelle, a(0x0A1004, 150));
        CreatorUi.glow(g, cx, pieds, 0.40F * echelle, 0.075F * echelle, a(0x050802, 215));
    }

    /** Les poussières qui volent dans la lumière : derrière le personnage, puis quelques-unes devant. */
    void poussieres(GuiGraphics g, float l, float h, float cx, boolean devant) {
        if (apparition <= 0) {
            return;
        }
        for (int i = devant ? 0 : 14; i < (devant ? 14 : POUSSIERES); i++) {
            float s = hasard(i);
            float t = hasard(i + 100);
            float q = hasard(i + 200);
            float x = part(s + temps * (0.0035F + 0.006F * q)) * l + 6 * Mth.sin(temps * (0.3F + 0.4F * t) + s * 40);
            float y = part(t - temps * (0.004F + 0.010F * s)) * h * 0.92F + 4 * Mth.sin(temps * (0.4F + 0.3F * s) + q * 40);
            float d = (x - cx) / (l * 0.27F);
            float lueur = (0.45F + 0.55F * Mth.sin(temps * (0.5F + q) + i)) * (float) Math.exp(-d * d) * Mth.clamp(Math.min(y, h * 0.92F - y) / (h * 0.12F), 0, 1);
            if (lueur > 0.03F) {
                CreatorUi.grain(g, x, y, (devant ? 1.5F : 0.8F) + (devant ? 1.6F : 0.9F) * q, a(OR, (devant ? 80 : 150) * lueur * apparition));
            }
        }
    }

    /** Rend la mémoire de la carte graphique : le créateur ne sert qu'une fois ou presque. */
    void fermer() {
        ferme = true;
        if (pret) {
            liberer();
        }
    }

    private static void liberer() {
        TextureManager textures = Minecraft.getInstance().getTextureManager();
        textures.release(CLAIRIERE);
        textures.release(FLOUE);
    }

    private static float part(float x) {
        return x - (float) Math.floor(x);
    }

    /** Un nombre de 0 à 1 toujours le même pour {@code i}. */
    private static float hasard(int i) {
        int n = i * 0x27D4EB2D;
        n = (n ^ n >>> 15) * 0x2C1B3C6D;
        return ((n ^ n >>> 12) & 0xFFFF) / 65536F;
    }
}
