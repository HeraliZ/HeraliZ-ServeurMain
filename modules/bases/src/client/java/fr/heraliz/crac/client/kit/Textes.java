package fr.heraliz.crac.client.kit;

import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;
import org.joml.Matrix4f;

/**
 * Textes des écrans des bases (23/12, charte des interfaces) : une police à sa vraie taille (jamais agrandie), posée sur un
 * point entier de l'écran, {@code cy} = milieu des capitales (un libellé est vraiment au milieu de son bouton). Chaque texte
 * est préparé une fois puis gardé : une image n'alloue rien de plus que le rendu des lettres du jeu, tant que les chaînes
 * données restent les mêmes. Les lettres sont envoyées au tampon : {@code g.flush()} après les textes d'un écran.
 */
public final class Textes {
    private Textes() {
    }

    /** Alignements. */
    public static final int GAUCHE = -1, CENTRE = 0, DROITE = 1;

    /** Police DM Sans du mod et sa taille (« size » du fichier .json, décalage de 1). */
    public static final class Police {
        final ResourceLocation id;
        /** Milieu et haut des capitales sous le point de dessin (Minecraft 1.20.1 : ascendante - 3 + 2 fois le décalage). */
        final float milieu;
        final Map<String, Mot> mots = new HashMap<>();
        final Map<String, Mot> capitales = new HashMap<>();

        Police(ResourceLocation id, float taille) {
            this.id = id;
            this.milieu = taille * 0.49309F - 1.0F;
        }
    }

    public static final Police TITRE = new Police(Ui.TITRE, 14), GRAS_11 = new Police(Ui.BOLD, 11), TEXTE_11 = new Police(Ui.FONT, 11),
        GRAS_9 = new Police(Dessin.GRAS_9, 9), TEXTE_9 = new Police(Ui.SMALL, 9), GRAS_7 = new Police(Dessin.MOYEN_GRAS, 7.5F),
        TEXTE_7 = new Police(Dessin.MOYEN, 7.5F), GRAS_6 = new Police(Dessin.MINI_GRAS, 6.5F), TEXTE_6 = new Police(Dessin.MINI, 6.5F),
        CHIFFRE_17 = new Police(new ResourceLocation("crac", "ui_chiffre_17"), 17), CHIFFRE_40 = new Police(new ResourceLocation("crac", "ui_chiffre_40"), 40);

    /** Au-delà, les textes gardés d'une police sont oubliés (pseudos tapés, comptes à rebours...). */
    private static final int MAX = 400;
    private static final int LUMIERE = 15728880;

    /** Un texte prêt à dessiner : entier, ou lettre par lettre (capitales espacées). */
    static final class Mot {
        FormattedCharSequence entier;
        FormattedCharSequence[] lettres;
        float[] avances;
        /** Largeur sans espacement, nombre de lettres. */
        float largeur;
    }

    private static Mot mot(Police p, String s) {
        Mot m = p.mots.get(s);
        if (m == null) {
            if (p.mots.size() >= MAX) {
                p.mots.clear();
            }
            m = new Mot();
            m.entier = Ui.lit(s, p.id).getVisualOrderText();
            m.largeur = Minecraft.getInstance().font.getSplitter().stringWidth(m.entier);
            p.mots.put(s, m);
        }
        return m;
    }

    private static Mot capitales(Police p, String s) {
        Mot m = p.capitales.get(s);
        if (m == null) {
            if (p.capitales.size() >= MAX) {
                p.capitales.clear();
            }
            m = new Mot();
            String t = s.toUpperCase(Locale.ROOT);
            int n = t.codePointCount(0, t.length());
            m.lettres = new FormattedCharSequence[n];
            m.avances = new float[n];
            Font f = Minecraft.getInstance().font;
            for (int i = 0, k = 0; i < t.length(); i = t.offsetByCodePoints(i, 1), k++) {
                m.lettres[k] = Ui.lit(new String(Character.toChars(t.codePointAt(i))), p.id).getVisualOrderText();
                m.avances[k] = f.getSplitter().stringWidth(m.lettres[k]);
                m.largeur += m.avances[k];
            }
            p.capitales.put(s, m);
        }
        return m;
    }

    /** Oublie tout (à l'ouverture d'un écran : langue ou polices changées). */
    public static void oublier() {
        for (Police p : new Police[]{TITRE, GRAS_11, TEXTE_11, GRAS_9, TEXTE_9, GRAS_7, TEXTE_7, GRAS_6, TEXTE_6, CHIFFRE_17, CHIFFRE_40}) {
            p.mots.clear();
            p.capitales.clear();
        }
    }

    public static float largeur(Police p, String s) {
        return mot(p, s).largeur;
    }

    public static float largeurCaps(Police p, String s, float espace) {
        Mot m = capitales(p, s);
        return m.lettres.length == 0 ? 0 : m.largeur + espace * (m.lettres.length - 1);
    }

    /** Texte tel quel, aligné sur {@code x} ({@link #GAUCHE}, {@link #CENTRE}, {@link #DROITE}) ; rend sa largeur. */
    public static float ecrire(GuiGraphics g, Police p, String s, float x, float cy, int argb, int align) {
        Mot m = mot(p, s);
        if (argb >>> 24 >= 4) {
            poser(g, p, m.entier, align < 0 ? x : align == 0 ? x - m.largeur / 2F : x - m.largeur, cy, argb);
        }
        return m.largeur;
    }

    /** Capitales espacées de {@code espace} unités ; rend leur largeur. */
    public static float caps(GuiGraphics g, Police p, String s, float espace, float x, float cy, int argb, int align) {
        Mot m = capitales(p, s);
        float w = m.lettres.length == 0 ? 0 : m.largeur + espace * (m.lettres.length - 1);
        if (argb >>> 24 >= 4) {
            float lx = align < 0 ? x : align == 0 ? x - w / 2F : x - w;
            for (int i = 0; i < m.lettres.length; i++) {
                poser(g, p, m.lettres[i], lx, cy, argb);
                lx += m.avances[i] + espace;
            }
        }
        return w;
    }

    /** Le texte coupé avec « … » s'il dépasse {@code max}. */
    public static String couper(Police p, String s, float max) {
        if (largeur(p, s) <= max) {
            return s;
        }
        float points = largeur(p, "…");
        int fin = s.length();
        Font f = Minecraft.getInstance().font;
        while (fin > 0 && f.getSplitter().stringWidth(Ui.lit(s.substring(0, fin), p.id)) + points > max) {
            fin = s.offsetByCodePoints(fin, -1);
        }
        return s.substring(0, fin).trim() + "…";
    }

    /** Le texte coupé en lignes de {@code max} unités au plus (à préparer une fois, à l'ouverture). */
    public static List<FormattedCharSequence> lignes(Police p, String s, float max) {
        return Minecraft.getInstance().font.split(Ui.lit(s, p.id), Math.max(8, (int) max));
    }

    /** Une ligne préparée par {@link #lignes}. */
    public static void ligne(GuiGraphics g, Police p, FormattedCharSequence l, float x, float cy, int argb, int align) {
        float w = align < 0 ? 0 : Minecraft.getInstance().font.getSplitter().stringWidth(l);
        poser(g, p, l, align < 0 ? x : align == 0 ? x - w / 2F : x - w, cy, argb);
    }

    private static void poser(GuiGraphics g, Police p, FormattedCharSequence s, float x, float cy, int argb) {
        if (argb >>> 24 < 4) {
            return;   // Minecraft dessinerait opaque
        }
        Matrix4f m = g.pose().last().pose();
        Minecraft.getInstance().font.drawInBatch(s, caler(x, m.m00(), m.m30()), caler(cy - p.milieu, m.m11(), m.m31()), argb, false, m,
            g.bufferSource(), Font.DisplayMode.NORMAL, 0, LUMIERE);
    }

    /** Position ramenée sur un point entier de l'écran, matrice courante comprise. */
    private static float caler(float v, float k, float d) {
        if (k == 0F) {
            return v;
        }
        double s = Math.max(1.0, Minecraft.getInstance().getWindow().getGuiScale());
        float e = k * v + d;
        return v + ((float) (Math.round(e * s) / s) - e) / k;
    }
}
