package fr.heraliz.casino.client.screen.ui;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Palette;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import org.joml.Matrix4f;

/**
 * Dessin de l'interface des machines (24/12) : verre, boutons et textes nets, dans le style des autres ecrans. Formes et
 * lettres sont envoyees au tampon commun, qui ne se vide que quand on passe des unes aux autres : quelques appels de dessin
 * pour toute la barre (l'ancien atlas en faisait neuf par bouton). Appeler {@code g.flush()} avant une image.
 */
public final class Pinceau {
    private Pinceau() {
    }

    /** Couleurs de la charte : or = action, vert = reussi, rouge = perdu ou refuse, bleu = information. */
    public static final int OR = 0xE7C15A, OR_HAUT = 0xF6D877, OR_BAS = 0xDDA93B, ENCRE = 0x1B1406, TEXTE = 0xECEEF2, DOUX = 0xC9CED7, GRIS = 0xA3A9B5,
            PALE = 0x7E8591, LIGNE = 0x2C313B, BORD = 0x3E4450, VERT = 0x5FD08A, ROUGE = 0xFF6B6B, BLEU = 0x6FA8FF;
    public static final int GAUCHE = -1, CENTRE = 0, DROITE = 1;
    /** Opacite du verre : barre posee sur la scene ; panneau qu'on lit (regles, guichet). */
    public static final int VERRE = 226, VERRE_PLEIN = 244;
    private static final int LUMIERE = 15728880;

    public static int a(int rgb, float alpha) {
        return Palette.argb(rgb, Math.round(alpha));
    }

    public static int mix(int a, int b, float t) {
        return Palette.mix(a, b, Math.max(0, Math.min(1, t)));
    }

    // =================================================================== formes
    static VertexConsumer tampon(GuiGraphics g) {
        return Formes.tampon(g);
    }

    static Matrix4f pose(GuiGraphics g) {
        return g.pose().last().pose();
    }

    public static void rect(GuiGraphics g, float x0, float y0, float x1, float y1, int argb) {
        Formes.rect(tampon(g), pose(g), x0, y0, x1, y1, argb);
    }

    public static void bord(GuiGraphics g, float x, float y, float w, float h, float e, int argb) {
        Formes.bord(tampon(g), pose(g), x, y, w, h, e, argb);
    }

    public static void degradeV(GuiGraphics g, float x0, float y0, float x1, float y1, int haut, int bas) {
        Formes.degradeV(tampon(g), pose(g), x0, y0, x1, y1, haut, bas);
    }

    public static void degradeH(GuiGraphics g, float x0, float y0, float x1, float y1, int gauche, int droite) {
        Formes.degradeH(tampon(g), pose(g), x0, y0, x1, y1, gauche, droite);
    }

    /** Fond doux aux bords fondus (derriere la barre et l'annonce). */
    public static void voile(GuiGraphics g, float x0, float y0, float x1, float y1, float fondu, int rgb, int alpha) {
        Formes.voile(tampon(g), pose(g), x0, y0, x1, y1, fondu, fondu, rgb, alpha);
    }

    /** Lueur ovale qui s'efface vers le bord (derriere un panneau) : demi-largeur rx, demi-hauteur ry. */
    public static void lueur(GuiGraphics g, float cx, float cy, float rx, float ry, int rgb, int alpha) {
        g.pose().pushPose();
        g.pose().translate(cx, cy, 0);
        g.pose().scale(rx, ry, 1);
        Formes.halo(tampon(g), pose(g), 0, 0, 1, a(rgb, alpha));
        g.pose().popPose();
    }

    /** Panneau de verre aux coins adoucis : lisere clair en haut, bord fin. */
    public static void verre(GuiGraphics g, float x, float y, float w, float h, int alpha) {
        VertexConsumer vc = tampon(g);
        Matrix4f m = pose(g);
        float px = Formes.pixel();
        int fond = a(Palette.VERRE, alpha), b = a(0xFFFFFF, 34);
        Formes.rect(vc, m, x + 1, y, x + w - 1, y + h, fond);
        Formes.rect(vc, m, x, y + 1, x + 1, y + h - 1, fond);
        Formes.rect(vc, m, x + w - 1, y + 1, x + w, y + h - 1, fond);
        Formes.rect(vc, m, x + 1, y, x + w - 1, y + 2 * px, a(0xFFFFFF, 62));
        Formes.rect(vc, m, x + 1, y + h - px, x + w - 1, y + h, b);
        Formes.rect(vc, m, x, y + 1, x + px, y + h - 1, b);
        Formes.rect(vc, m, x + w - px, y + 1, x + w, y + h - 1, b);
    }

    /** Cadre interieur d'un panneau (tableau, liste). */
    public static void cadre(GuiGraphics g, float x, float y, float w, float h) {
        rect(g, x, y, x + w, y + h, a(0xFFFFFF, 8));
        bord(g, x, y, w, h, Formes.pixel(), a(LIGNE, 255));
    }

    // =================================================================== textes
    /** Texte dont le milieu des capitales est sur {@code cy}, pose sur un pixel entier de l'ecran ; rend sa largeur. */
    public static float texte(GuiGraphics g, String s, float x, float cy, Police p, int argb, int align) {
        if (s == null || s.isEmpty() || (argb >>> 24) < 4) return 0;
        Police.Mot m = p.mot(s);
        float x0 = align < 0 ? x : align == 0 ? x - m.largeur / 2f : x - m.largeur;
        Font f = Minecraft.getInstance().font;
        Matrix4f mat = pose(g);
        double k = Math.max(1.0, Minecraft.getInstance().getWindow().getGuiScale());
        float y = caler(cy - p.milieu, mat.m11(), mat.m31(), k);
        if (m.bloc != null) {
            f.drawInBatch(m.bloc, caler(x0, mat.m00(), mat.m30(), k), y, argb, false, mat, g.bufferSource(), Font.DisplayMode.NORMAL, 0, LUMIERE);
        } else {
            for (int i = 0; i < m.lettres.length; i++) {
                f.drawInBatch(m.lettres[i], caler(x0, mat.m00(), mat.m30(), k), y, argb, false, mat, g.bufferSource(), Font.DisplayMode.NORMAL, 0, LUMIERE);
                x0 += m.avances[i];
            }
        }
        return m.largeur;
    }

    private static float caler(float v, float echelle, float decalage, double k) {
        if (echelle == 0) return v;
        float e = echelle * v + decalage;
        return v + ((float) (Math.round(e * k) / k) - e) / echelle;
    }
}
