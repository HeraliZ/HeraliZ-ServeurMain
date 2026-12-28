package com.dayzhotbar.client;

import com.dayzhotbar.DayzHotbar;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;
import org.joml.Matrix4f;

/**
 * Vie et nourriture en deux capsules (28/12, choix du propriétaire : « style 2 », maquettes/hud_28dec/jauges_propositions.png) : verre arrondi, croix et
 * couverts blancs, petit nombre en DM Sans. Bords lisses à toutes les échelles : les formes sont peintes une fois par échelle d'interface, à la finesse exacte
 * de l'écran, dans une petite image ; ensuite, un seul envoi par image du jeu. La jauge glisse vers sa valeur au lieu de sauter ; ce que la vie vient de
 * perdre reste en pâle un instant. Armure et air : un filet au-dessus. Vie en plus : « +20 » en doré.
 */
final class Capsules {
    /** Unités d'interface : hauteur, bas au-dessus du bord de l'écran, bord du verre, demi-largeur de la barre d'objets, demi-écart entre les deux, filet. */
    private static final float HAUT = 6.5f, BAS = 26f, BORD = 0.7f, DEMI = 98f, ECART = 3f, FILET = 1.5f, HAUT_FILET = 34f, OMBRE = 2f, SIGNE = 3.5f;
    private static final int VERRE = 0x0E0F12, FAIM = 0xDEA44E, FAIM_BASSE = 0xEC7C34, FAIM_MALADE = 0x8E9A3E, VIE_BASSE = 0xF0463E, PERTE = 0xF3D6C6, ARMURE = 0xA9BED4, AIR = 0x62CDEE, OR = 0xF0C95A;
    /** Vie : normale, poison, flétri, gelé, saignement (numéros de {@link Coeurs}). */
    private static final int[] VIE = {0xCE4842, 0x7E9630, 0x6A6468, 0x86C4E0, 0xA32420};
    private static final int FINESSE = 4;
    private static final Style POLICE = Style.EMPTY.withFont(new ResourceLocation("heraliz_interface", "capsules"));
    private static final FormattedCharSequence[] TEXTES = new FormattedCharSequence[201], PLUS = new FormattedCharSequence[201];

    // l'image de l'échelle en cours : un disque (verre), un disque (contenu), un disque flou (ombre), un petit disque (filet), la croix, les couverts
    private static float echelle = -1f;
    private static ResourceLocation image;
    private static int largeur, hauteur;
    private static final int[] X = new int[6], TAILLE = new int[6];
    private static final int DISQUE = 0, PLEIN = 1, FLOU = 2, FIL = 3, CROIX = 4, COUVERTS = 5;
    private static BufferBuilder tampon;
    private static Matrix4f pose;

    /** Valeurs affichées, qui glissent vers les vraies. */
    private static float vieVue = -1f, faimVue = -1f, perteVue;
    private static long derniere;

    private Capsules() {
    }

    /** Parts de 0 à 1, -1 : pas montré ; {@code avant} : vie d'avant le coup, 0 sinon ; {@code plus} : vie en plus, en points. */
    static void dessiner(GuiGraphics g, Font font, int ecranL, int ecranH, float vie, float avant, int plus, float faim, float armure, float air, int etat, boolean malade) {
        float s = (float) Minecraft.getInstance().getWindow().getGuiScale();
        if (s != echelle) peindre(s);
        long ms = net.minecraft.Util.getMillis();
        float dt = Math.min(0.1f, (ms - derniere) / 1000f), k = 1f - (float) Math.exp(-dt * 14f);
        boolean neuf = ms - derniere > 1000 || derniere == 0;
        derniere = ms;
        vieVue = neuf || vieVue < 0f ? vie : vieVue + (vie - vieVue) * k;
        faimVue = neuf || faimVue < 0f ? faim : faimVue + (faim - faimVue) * k;
        perteVue = avant > 0f ? Math.max(avant, vieVue) : perteVue + (vieVue - perteVue) * (1f - (float) Math.exp(-dt * 8f));

        float m = ecranL / 2f, y1 = ecranH - BAS, y0 = y1 - HAUT, gauche = m - DEMI, droite = m + DEMI;
        g.flush();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.setShader(GameRenderer::getPositionTexColorShader);
        RenderSystem.setShaderTexture(0, image);
        tampon = Tesselator.getInstance().getBuilder();
        tampon.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX_COLOR);
        pose = g.pose().last().pose();
        boolean vieBasse = vie >= 0f && vie < 0.25f, faimBasse = faim >= 0f && faim < 0.25f;
        if (vie >= 0f) {
            verre(gauche, y0, m - ECART);
            float l = m - ECART - gauche - 2 * BORD;
            if (perteVue > vieVue + 0.004f) contenu(gauche + BORD, y0 + BORD, l * Math.min(1f, perteVue), false, argb(PERTE, 0.55f));
            if (vie > 0f) contenu(gauche + BORD, y0 + BORD, l * vieVue, false, argb(vieBasse && etat == 0 ? VIE_BASSE : VIE[etat], 0.95f));
            signe(CROIX, gauche + 5f, y0 + HAUT / 2);
        }
        if (faim >= 0f) {
            verre(m + ECART, y0, droite);
            float l = droite - m - ECART - 2 * BORD;
            if (faim > 0f) contenu(droite - BORD, y0 + BORD, l * faimVue, true, argb(malade ? FAIM_MALADE : faimBasse ? FAIM_BASSE : FAIM, 0.95f));
            signe(COUVERTS, droite - 5f, y0 + HAUT / 2);
        }
        float yf = ecranH - HAUT_FILET - FILET;
        if (armure > 0f) filet(gauche, yf, m - ECART, armure, false, ARMURE);
        if (air >= 0f) filet(m + ECART, yf, droite, air, true, AIR);
        BufferUploader.drawWithShader(tampon.end());

        float yt = y0 + HAUT / 2 + 0.05f;
        if (vie >= 0f) {
            FormattedCharSequence t = texte(vie > 0f ? Math.max(1, Math.round(vie * 100f)) : 0);
            ecrire(g, font, t, gauche + 9f, yt, 0xF2FFFFFF);
            if (plus > 0) ecrire(g, font, plusTexte(plus), gauche + 11.5f + font.width(t), yt, 0xFF000000 | OR);
        }
        if (faim >= 0f) {
            FormattedCharSequence t = texte(Math.round(faim * 100f));
            ecrire(g, font, t, droite - 9f - font.getSplitter().stringWidth(t), yt, 0xF2FFFFFF);
        }
        g.flush();
    }

    private static void ecrire(GuiGraphics g, Font font, FormattedCharSequence t, float x, float y, int c) {
        // sur un point entier de l'écran : lettres nettes
        font.drawInBatch(t, Math.round(x * echelle) / echelle, Math.round(y * echelle) / echelle, c, false, g.pose().last().pose(), g.bufferSource(), Font.DisplayMode.NORMAL, 0, LightTexture.FULL_BRIGHT);
    }

    private static FormattedCharSequence texte(int n) {
        int i = Math.max(0, Math.min(200, n));
        return TEXTES[i] != null ? TEXTES[i] : (TEXTES[i] = Component.literal(Integer.toString(i)).withStyle(POLICE).getVisualOrderText());
    }

    private static FormattedCharSequence plusTexte(int n) {
        int i = Math.max(0, Math.min(200, n));
        return PLUS[i] != null ? PLUS[i] : (PLUS[i] = Component.literal("+" + i).withStyle(POLICE).getVisualOrderText());
    }

    // ---------------------------------------------------------------------------------------------------------------- formes

    private static void verre(float x0, float y0, float x1) {
        pilule(FLOU, x0 - OMBRE, y0 - OMBRE + 0.4f, x1 + OMBRE, argb(0, 0.34f));
        pilule(DISQUE, x0, y0, x1, argb(VERRE, 0.70f));
    }

    /** Contenu arrondi aux deux bouts ; jamais plus court qu'un rond, pour rester lisible à 1 %. */
    private static void contenu(float x, float y, float l, boolean versLaGauche, int c) {
        float d = TAILLE[PLEIN] / echelle, long_ = Math.max(l, d);
        if (versLaGauche) pilule(PLEIN, x - long_, y, x, c);
        else pilule(PLEIN, x, y, x + long_, c);
    }

    private static void filet(float x0, float y, float x1, float part, boolean versLaGauche, int c) {
        pilule(FIL, x0, y, x1, argb(VERRE, 0.60f));
        float d = TAILLE[FIL] / echelle, l = Math.max(d, (x1 - x0) * Math.min(1f, part));
        if (part > 0f) pilule(FIL, versLaGauche ? x1 - l : x0, y, versLaGauche ? x1 : x0 + l, argb(c, 0.95f));
    }

    /** Moitié gauche du disque, sa colonne du milieu étirée, moitié droite. */
    private static void pilule(int forme, float x0, float y0, float x1, int c) {
        float a = arrondi(x0), b = arrondi(x1), y = arrondi(y0), d = TAILLE[forme] / echelle, r = d / 2f;
        float u0 = X[forme] / (float) largeur, um = (X[forme] + TAILLE[forme] / 2f) / largeur, u1 = (X[forme] + TAILLE[forme]) / (float) largeur, v1 = TAILLE[forme] / (float) hauteur;
        quad(a, y, a + r, y + d, u0, um, v1, c);
        if (b - a > d) quad(a + r, y, b - r, y + d, um, um, v1, c);
        quad(b - r, y, b, y + d, um, u1, v1, c);
    }

    private static void signe(int forme, float cx, float cy) {
        float d = TAILLE[forme] / echelle, x = arrondi(cx - d / 2), y = arrondi(cy - d / 2);
        quad(x, y, x + d, y + d, X[forme] / (float) largeur, (X[forme] + TAILLE[forme]) / (float) largeur, TAILLE[forme] / (float) hauteur, 0xF0FFFFFF);
    }

    private static void quad(float x0, float y0, float x1, float y1, float u0, float u1, float v1, int c) {
        int a = c >>> 24, r = c >> 16 & 255, g = c >> 8 & 255, b = c & 255;
        tampon.vertex(pose, x0, y1, 0).uv(u0, v1).color(r, g, b, a).endVertex();
        tampon.vertex(pose, x1, y1, 0).uv(u1, v1).color(r, g, b, a).endVertex();
        tampon.vertex(pose, x1, y0, 0).uv(u1, 0f).color(r, g, b, a).endVertex();
        tampon.vertex(pose, x0, y0, 0).uv(u0, 0f).color(r, g, b, a).endVertex();
    }

    private static float arrondi(float v) {
        return Math.round(v * echelle) / echelle;
    }

    private static int argb(int rgb, float a) {
        return Math.round(a * 255f) << 24 | rgb & 0xFFFFFF;
    }

    // ------------------------------------------------------------------------------------------------ peinture, une fois par échelle

    /** Quelques milliers de points : moins d'une milliseconde, seulement quand l'échelle d'interface change. */
    private static void peindre(float s) {
        echelle = s;
        TAILLE[DISQUE] = pair(HAUT * s);
        TAILLE[PLEIN] = Math.max(2, TAILLE[DISQUE] - 2 * Math.max(1, Math.round(BORD * s)));
        TAILLE[FLOU] = pair((HAUT + 2 * OMBRE) * s);
        TAILLE[FIL] = pair(FILET * s);
        TAILLE[CROIX] = TAILLE[COUVERTS] = pair(SIGNE * s);
        int x = 1;
        hauteur = 1;
        for (int i = 0; i < 6; i++) {
            X[i] = x;
            x += TAILLE[i] + 2;
            hauteur = Math.max(hauteur, TAILLE[i]);
        }
        largeur = x;
        NativeImage im = new NativeImage(largeur, hauteur, true);
        for (int f = 0; f < 6; f++) {
            int t = TAILLE[f];
            for (int j = 0; j < t; j++) {
                for (int i = 0; i < t; i++) {
                    float somme = 0f;
                    for (int b = 0; b < FINESSE; b++) {
                        for (int a = 0; a < FINESSE; a++) somme += plein(f, 2f * (i + (a + 0.5f) / FINESSE) / t - 1f, 2f * (j + (b + 0.5f) / FINESSE) / t - 1f);
                    }
                    im.setPixelRGBA(X[f] + i, j, Math.round(255f * somme / (FINESSE * FINESSE)) << 24 | 0xFFFFFF);
                }
            }
        }
        if (image != null) Minecraft.getInstance().getTextureManager().release(image);
        image = new ResourceLocation(DayzHotbar.MOD_ID, "capsules_peintes");
        Minecraft.getInstance().getTextureManager().register(image, new DynamicTexture(im));
    }

    private static int pair(float v) {
        return Math.max(2, 2 * Math.round(v / 2f));
    }

    /** 0 à 1 : la forme couvre-t-elle ce point (repère -1 à 1, y vers le bas) ? */
    private static float plein(int forme, float x, float y) {
        float r = (float) Math.sqrt(x * x + y * y);
        if (forme == FLOU) {
            float t = Math.max(0f, 1f - r);
            return t * t * (3f - 2f * t);
        }
        if (forme == CROIX) return barre(x, y, 0f, -1f, 1f, 0.36f) || barre(y, x, 0f, -1f, 1f, 0.36f) ? 1f : 0f;
        if (forme == COUVERTS) {
            boolean fourchette = barre(x, y, -0.55f, -0.30f, 1f, 0.12f) || barre(x, y, -0.83f, -1f, -0.2f, 0.09f) || barre(x, y, -0.55f, -1f, -0.2f, 0.09f)
                    || barre(x, y, -0.27f, -1f, -0.2f, 0.09f) || barre(y, x, -0.27f, -0.92f, -0.18f, 0.14f);
            float ex = (x - 0.62f) / 0.42f, ey = (y + 0.25f) / 0.78f;
            boolean couteau = x <= 0.62f && ex * ex + ey * ey <= 1f || barre(x, y, 0.60f, -0.98f, 1f, 0.12f);
            return fourchette || couteau ? 1f : 0f;
        }
        return r <= 1f ? 1f : 0f;
    }

    /** Barre verticale aux bouts ronds : centre en x, de y0 à y1, demi-largeur l. */
    private static boolean barre(float x, float y, float cx, float y0, float y1, float l) {
        float q = Math.max(y0 + l, Math.min(y1 - l, y)), dx = x - cx, dy = y - q;
        return dx * dx + dy * dy <= l * l;
    }
}
