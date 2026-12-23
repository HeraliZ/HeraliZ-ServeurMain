package fr.heraliz.carte.client;

import fr.heralisz.utils.client.kit.Ui;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;
import org.joml.Matrix4f;

import java.util.Locale;

/**
 * Textes de la carte. Sur le terrain : étiquettes à n'importe quelle taille (polices DM Sans du kit, mises à l'échelle avec le
 * zoom), avec un liseré sombre (lisibles sur le satellite comme sur le relief). Dans les panneaux (23/12) : polices à leur
 * vraie taille, jamais agrandies ni réduites, posées sur un point de l'écran par le milieu de leurs capitales ({@link #net},
 * {@link #caps}) ; avant, elles étaient mises à l'échelle (un peu floues) et un point trop haut dans leurs lignes.
 */
final class Texte {
    private Texte() {
    }

    /** Liseré des étiquettes de la carte. */
    static final int LISERE = 0xD8080A0E;
    private static final float[][] HUIT = {{-1, -1}, {0, -1}, {1, -1}, {-1, 0}, {1, 0}, {-1, 1}, {0, 1}, {1, 1}};

    static MutableComponent lit(String s, ResourceLocation police) {
        return Ui.lit(s, police);
    }

    static float largeur(Font font, String s, ResourceLocation police, float echelle) {
        return font.width(lit(s, police)) * echelle;
    }

    // ------------------------------------------------------------------ panneaux : lettres à leur vraie taille
    /** Polices des panneaux : capitales 7,5 gras, textes 9 et 9 gras, titres 14 gras. */
    static final ResourceLocation CAPS = new ResourceLocation("heralisz_utils", "ui_moyen_bold"), PETIT = Ui.SMALL,
            GRAS = new ResourceLocation("heralisz_utils", "ui_small_bold"), TITRE = Ui.TITRE;
    /** Bord gauche, milieu ou bord droit du texte en x. */
    static final int GAUCHE = -1, CENTRE = 0, DROITE = 1;

    /** Milieu des capitales sous le point de dessin (Minecraft 1.20.1, DM Sans : taille x 0,49309 - 1). */
    private static float milieu(ResourceLocation police) {
        return (police.equals(TITRE) ? 14f : police.equals(CAPS) ? 7.5f : em(police)) * 0.49309f - 1f;
    }

    private static void poser(GuiGraphics g, float x, float y) {
        Matrix4f m = g.pose().last().pose();
        double s = Minecraft.getInstance().getWindow().getGuiScale();
        float dx = (float) (Math.round((x + m.m30()) * s) / s) - m.m30(), dy = (float) (Math.round((y + m.m31()) * s) / s) - m.m31();
        g.pose().translate(dx, dy, 0);
    }

    static float largeur(Font font, String s, ResourceLocation police) {
        return font.getSplitter().stringWidth(lit(s, police));
    }

    /** Texte d'un panneau : {@code cote} de x, milieu des capitales sur cy ; rend sa largeur. */
    static float net(GuiGraphics g, Font font, String s, ResourceLocation police, float x, float cy, int argb, int cote) {
        MutableComponent c = lit(s, police);
        float w = font.getSplitter().stringWidth(c);
        g.pose().pushPose();
        poser(g, cote == GAUCHE ? x : cote == CENTRE ? x - w / 2f : x - w, cy - milieu(police));
        g.drawString(font, c, 0, 0, argb, false);
        g.pose().popPose();
        return w;
    }

    static float largeurCaps(Font font, String s, float espacement) {
        String up = s.toUpperCase(Locale.ROOT);
        float w = 0;
        for (int i = 0; i < up.length(); i = up.offsetByCodePoints(i, 1)) {
            w += largeur(font, new String(Character.toChars(up.codePointAt(i))), CAPS) + espacement;
        }
        return Math.max(0, w - espacement);
    }

    /** Petites capitales espacées d'un panneau ({@link #CAPS}), posées comme {@link #net} ; rend leur largeur. */
    static float caps(GuiGraphics g, Font font, String s, float x, float cy, int argb, float espacement, int cote) {
        String up = s.toUpperCase(Locale.ROOT);
        float w = largeurCaps(font, s, espacement), cx = cote == GAUCHE ? x : cote == CENTRE ? x - w / 2f : x - w;
        for (int i = 0; i < up.length(); i = up.offsetByCodePoints(i, 1)) {
            cx += net(g, font, new String(Character.toChars(up.codePointAt(i))), CAPS, cx, cy, argb, GAUCHE) + espacement;
        }
        return w;
    }

    /** Texte coupé avec « … » s'il dépasse la largeur. */
    static String couper(Font font, String s, ResourceLocation police, float max) {
        return largeur(font, s, police) <= max ? s : couper(font, s, police, 1f, max);
    }

    /** Petites capitales coupées avec « … » si elles dépassent la largeur (mesurées comme {@link #caps} les dessine). */
    static String couperCaps(Font font, String s, float espacement, float max) {
        if (largeurCaps(font, s, espacement) <= max) return s;
        int n = s.length();
        while (n > 1 && largeurCaps(font, s.substring(0, n).stripTrailing() + "…", espacement) > max) n--;
        return s.substring(0, n).stripTrailing() + "…";
    }

    // ------------------------------------------------------------------ étiquettes posées sur le terrain
    /** Largeur de capitales espacées. */
    static float largeurEspacee(Font font, String s, ResourceLocation police, float echelle, float espacement) {
        String up = s.toUpperCase(Locale.ROOT);
        float w = 0;
        int n = 0;
        for (int i = 0; i < up.length(); i = up.offsetByCodePoints(i, 1)) {
            w += font.width(lit(new String(Character.toChars(up.codePointAt(i))), police)) * echelle;
            n++;
        }
        return w + Math.max(0, n - 1) * espacement;
    }

    /** Hauteur de ligne de la police (taille des fichiers de police du kit : 9 pour la petite, 11 pour les autres). */
    static float em(ResourceLocation police) {
        return police.equals(Ui.SMALL) || police.equals(GRAS) ? 9f : 11f;
    }

    /** Largeur d'une étiquette (capitales espacées ou texte simple). */
    static float largeurEtiquette(Font font, String s, ResourceLocation police, float echelle, float espacement, boolean capitales) {
        return capitales ? largeurEspacee(font, s, police, echelle, espacement) : largeur(font, s, police, echelle);
    }

    /**
     * Étiquette de la carte centrée en (cx, cy), entourée d'un halo sombre d'environ {@code halo} unités d'interface
     * (lisible sur la neige comme sur la mer). Capitales espacées si {@code capitales}, sinon texte tel quel.
     */
    static void etiquette(GuiGraphics g, Font font, String s, ResourceLocation police, float cx, float cy, int argb, float echelle,
                          float espacement, boolean capitales, float halo) {
        float w = largeurEtiquette(font, s, police, echelle, espacement, capitales);
        float x = cx - w / 2f, y = cy - em(police) * echelle * 0.5f;
        int a = Math.min(LISERE >>> 24, argb >>> 24);
        int l = (a << 24) | (LISERE & 0xFFFFFF);
        float o = halo / echelle;
        if (!capitales) {
            MutableComponent c = lit(s, police);
            g.pose().pushPose();
            g.pose().translate(x, y, 0);
            g.pose().scale(echelle, echelle, 1);
            if (halo > 0) {
                for (float[] d : HUIT) {
                    g.pose().pushPose();
                    g.pose().translate(d[0] * o, d[1] * o, 0);
                    g.drawString(font, c, 0, 0, l, false);
                    g.pose().popPose();
                }
            }
            g.drawString(font, c, 0, 0, argb, false);
            g.pose().popPose();
            return;
        }
        String up = s.toUpperCase(Locale.ROOT);
        float px = x;
        for (int i = 0; i < up.length(); i = up.offsetByCodePoints(i, 1)) {
            MutableComponent c = lit(new String(Character.toChars(up.codePointAt(i))), police);
            g.pose().pushPose();
            g.pose().translate(px, y, 0);
            g.pose().scale(echelle, echelle, 1);
            if (halo > 0) {
                for (float[] d : HUIT) {
                    g.pose().pushPose();
                    g.pose().translate(d[0] * o, d[1] * o, 0);
                    g.drawString(font, c, 0, 0, l, false);
                    g.pose().popPose();
                }
            }
            g.drawString(font, c, 0, 0, argb, false);
            g.pose().popPose();
            px += font.width(c) * echelle + espacement;
        }
    }

    /** Texte coupé avec « … » s'il dépasse la largeur (à l'échelle donnée). */
    static String couper(Font font, String s, ResourceLocation police, float echelle, float max) {
        if (largeur(font, s, police, echelle) <= max) return s;
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < s.length(); i = s.offsetByCodePoints(i, 1)) {
            String ch = new String(Character.toChars(s.codePointAt(i)));
            if (largeur(font, sb + ch + "…", police, echelle) > max) break;
            sb.append(ch);
        }
        return sb.toString().trim() + "…";
    }
}
