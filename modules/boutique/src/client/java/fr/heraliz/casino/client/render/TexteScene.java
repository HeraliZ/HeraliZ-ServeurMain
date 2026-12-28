package fr.heraliz.casino.client.render;

import fr.heraliz.casino.HeralizCasino;
import fr.heraliz.casino.client.render.scene.MachineDesign;
import fr.heraliz.casino.client.screen.kit.Ui;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;
import org.joml.Matrix4f;

import java.util.HashMap;
import java.util.Map;
import java.util.regex.Pattern;

/**
 * Textes ecrits dans la scene 3D (tapis, ecrans des bornes, numeros), 24/12 : Oswald grasse, la lettre condensee des
 * enseignes peintes des machines, au lieu de la police pixel de Minecraft.
 * <ul>
 * <li>Les modeles reservent la place avec les largeurs exactes de ces lettres ({@link MachineDesign#textUnits},
 * {@code outils/largeurs_scene.py}) : un texte ajuste a sa zone n'en deborde pas, dans les trois langues.</li>
 * <li>Quatre finesses ({@code heralizcasino:scene_1} a {@code scene_4}, le meme dessin) : celle qui correspond a la taille
 * a l'ecran, un titre plein ecran comme une cote au fond de la salle restent nets.</li>
 * <li>Chaque texte est mesure une fois puis garde. Contour et lettres partent dans le meme type de rendu : un appel de
 * dessin par planche de lettres (avant : deux).</li>
 * </ul>
 */
final class TexteScene {
    private TexteScene() {
    }

    /** Tailles des quatre polices (« size » des fichiers) et proportions d'Oswald : hauteur totale, montante, capitales. */
    private static final float[] TAILLES = {4.5f, 9, 18, 27};
    private static final float TOTAL = 1.482f, MONTANTE = 1.193f, CAPITALES = 0.81f;
    private static final ResourceLocation[] POLICES = {HeralizCasino.id("scene_1"), HeralizCasino.id("scene_2"), HeralizCasino.id("scene_3"), HeralizCasino.id("scene_4")};
    /** Points par unite des planches de lettres (« oversample »). */
    private static final float FINESSE = 8;
    /** Contour, en part de la hauteur des capitales, dans huit directions ; il passe juste derriere les lettres. */
    private static final float CONTOUR = 0.095f, RECUL = 0.02f;
    private static final float[] DX = {1, 0.7071f, 0, -0.7071f, -1, -0.7071f, 0, 0.7071f}, DY = {0, 0.7071f, 1, 0.7071f, 0, -0.7071f, -1, -0.7071f};
    private static final int GARDES = 700;

    private static final Pattern FOIS_AVANT = Pattern.compile("(?<![\\p{L}\\d])x(?=\\d)"), FOIS_APRES = Pattern.compile("(?<=\\d)x(?![\\p{L}\\d])"),
            VIRGULE = Pattern.compile("(?<=\\d)\\.(?=\\d)");

    /** Texte garde : ses quatre finesses, sa largeur pour des capitales de 1, son resserrement (cyrillique). */
    private static final class Mot {
        String ecrit;
        final FormattedCharSequence[] suites = new FormattedCharSequence[4];
        float largeur, etroit;
    }

    private static final Map<String, Mot> MOTS = new HashMap<>();
    private static String langue = "";

    private static Mot mot(Font font, String s) {
        Mot t = MOTS.get(s);
        if (t != null) return t;
        if (MOTS.size() >= GARDES) MOTS.clear();
        t = new Mot();
        // « x5.1 » -> « ×5,1 » (virgule en francais et en russe)
        t.ecrit = FOIS_APRES.matcher(FOIS_AVANT.matcher(s).replaceAll("×")).replaceAll("×");
        if (!Ui.anglais()) t.ecrit = VIRGULE.matcher(t.ecrit).replaceAll(",");
        t.largeur = font.getSplitter().stringWidth(suite(t, 1)) / capitales(1);
        t.etroit = MachineDesign.cyrillique(s) ? MachineDesign.CONDENSE : 1;
        MOTS.put(s, t);
        return t;
    }

    private static FormattedCharSequence suite(Mot t, int n) {
        FormattedCharSequence q = t.suites[n];
        if (q == null) q = t.suites[n] = Component.literal(t.ecrit).withStyle(Style.EMPTY.withFont(POLICES[n])).getVisualOrderText();
        return q;
    }

    /** Hauteur des capitales de la police n, en unites de police. */
    private static float capitales(int n) {
        return TAILLES[n] / TOTAL * CAPITALES;
    }

    /** Une fois par liste de textes : un changement de langue refait tout. */
    static void preparer() {
        String l = Minecraft.getInstance().getLanguageManager().getSelected();
        if (l == null || l.equals(langue)) return;
        langue = l;
        MOTS.clear();
    }

    /**
     * Dessine un texte dans le plan XY de la pose, face a +Z (ou face a la camera : {@code face}).
     * @param pose     pose posee sur le point d'ancrage (milieu des capitales), en unites du modele fois {@code unite}
     * @param taille   hauteur des capitales demandee par le modele
     * @param align    -1 gauche, 0 centre, 1 droite
     * @param contour  couleur ARGB du contour, 0 = sans
     * @param parUnite pixels d'ecran par unite du modele, au point d'ancrage
     */
    static void dessiner(Font font, com.mojang.blaze3d.vertex.PoseStack pose, MultiBufferSource buf, String s, float taille, float unite, boolean face, int align, int argb,
                         int contour, float parUnite) {
        Mot t = mot(font, s);
        float cap = taille * MachineDesign.GRAND, ecran = cap * parUnite;
        int n = 0;
        while (n < TAILLES.length - 1 && capitales(n) * FINESSE < ecran * 0.86f) n++;
        float haut = capitales(n), k = cap / haut * unite, kx = k * t.etroit;
        float largeur = t.largeur * haut, x = align == 0 ? -largeur / 2f : align > 0 ? -largeur : 0;
        // Minecraft pose la ligne de base a « montante - 3 » sous le point de dessin
        float y = -(TAILLES[n] / TOTAL * MONTANTE - 3 - haut / 2f);
        FormattedCharSequence q = suite(t, n);
        // contour plus fin que 0,6 point d'ecran : il ne se voit pas, on ne le dessine pas ; sous 1,6 point, quatre passes (les diagonales) le
        // couvrent autant que huit (28/12 : dans une salle, les textes des machines coutaient neuf dessins chacun, a chaque image)
        float trait = ecran * CONTOUR;
        if ((contour >>> 24) != 0 && trait >= 0.6f) {
            int pas = trait < 1.6f ? 2 : 1;
            pose.pushPose();
            pose.translate(0, 0, (face ? RECUL : -RECUL) * unite);
            pose.scale(face ? -kx : kx, -k, k);
            Matrix4f m = pose.last().pose();
            float e = haut * CONTOUR;
            for (int i = pas - 1; i < DX.length; i += pas) {
                font.drawInBatch(q, x + DX[i] * e, y + DY[i] * e, contour, false, m, buf, Font.DisplayMode.POLYGON_OFFSET, 0, LightTexture.FULL_BRIGHT);
            }
            pose.popPose();
        }
        pose.scale(face ? -kx : kx, -k, k);
        font.drawInBatch(q, x, y, argb, false, pose.last().pose(), buf, Font.DisplayMode.POLYGON_OFFSET, 0, LightTexture.FULL_BRIGHT);
    }
}
