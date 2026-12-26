package fr.heraliz.noyau.client.kit;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.gui.GuiGraphics;
import org.joml.Matrix4f;

/**
 * Jauge de nos écrans (23/12 : niveau du clan, quêtes, réputation…) : piste arrondie discrète, remplissage arrondi qui
 * s'éclaircit vers la droite. Une instance se remplit en douceur (temps réel, environ un quart de seconde, même rythme à 30
 * et à 240 images par seconde) et part de zéro à sa première image ; {@link #tracer} dessine sans animation. Bords adoucis
 * d'un pixel d'écran, rien d'alloué.
 */
public final class Jauge {
    private static final float VITESSE = 11f;
    private float vue;
    private final Anim.Horloge horloge = new Anim.Horloge();

    /** Dessine la jauge ; {@code ratio} de 0 à 1. Vide le tampon des formes. */
    public void dessiner(GuiGraphics g, float x, float y, float w, float h, float ratio, int rgb) {
        float cible = Anim.borner(ratio);
        vue = Anim.lisser(vue, cible, horloge.dt(), VITESSE);
        if (Math.abs(vue - cible) < 0.002f) vue = cible;
        tracer(g, x, y, w, h, vue, rgb);
    }

    /** La même jauge, sans animation. */
    public static void tracer(GuiGraphics g, float x, float y, float w, float h, float ratio, int rgb) {
        VertexConsumer vc = Formes.tampon(g);
        Matrix4f m = g.pose().last().pose();
        gelule(vc, m, x, y, w, h, Palette.argb(0xFFFFFF, 30), Palette.argb(0xFFFFFF, 30));
        float r = Anim.borner(ratio);
        // au moins un rond plein dès que quelque chose est fait : « 1 % » se voit
        if (r > 0f) gelule(vc, m, x, y, Math.max(h, w * r), h, Palette.argb(Palette.mix(rgb, 0x0D0F14, 0.18f), 255), Palette.argb(Palette.mix(rgb, 0xFFFFFF, 0.16f), 255));
        g.flush();
    }

    /** Rectangle aux bouts ronds, dégradé de gauche à droite. */
    private static void gelule(VertexConsumer vc, Matrix4f m, float x, float y, float w, float h, int gauche, int droite) {
        float r = h / 2f, px = Formes.pixel();
        Formes.arc(vc, m, x + r, y + r, 0f, r, 0.5f, 1f, gauche, px);
        Formes.arc(vc, m, x + w - r, y + r, 0f, r, 0f, 0.5f, droite, px);
        Formes.degradeH(vc, m, x + r, y, x + w - r, y + h, gauche, droite);
    }
}
