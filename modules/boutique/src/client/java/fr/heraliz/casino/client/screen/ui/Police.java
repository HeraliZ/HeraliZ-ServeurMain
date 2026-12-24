package fr.heraliz.casino.client.screen.ui;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;

import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

/**
 * Polices de l'interface des machines (24/12) : DM Sans, une par taille, toujours dessinees a leur vraie taille (jamais de
 * {@code pose().scale} sur un texte). Celles de la boutique ({@code heraliz_grades:bq_*}, deja chargees) quand la taille
 * existe, sinon les notres ({@code heralizcasino:jeu_*}). Chaque texte est prepare une fois puis garde : une image n'alloue
 * rien pour un texte deja vu.
 */
public final class Police {
    /** Etiquettes en petites capitales espacees (« MISE »), notes, texte courant, texte gras. */
    public static final Police LABEL = grades("hv_onglet", 6, 0.9f), SOUS = grades("bq_petit", 6.5f, 1f), PETIT = grades("bq_petit", 6.5f, 0),
            PETIT_GRAS = grades("bq_mini", 6.5f, 0), TEXTE = grades("bq_texte", 7.5f, 0), GRAS = grades("bq_texte_gras", 7.5f, 0);
    /** Boutons en contour et cotes ; mise ; bouton d'action (capitales a peine espacees) ; titres. */
    public static final Police MOYEN = casino("jeu_moyen", 8.5f, 0), MISE = grades("bq_bouton", 9, 0), ACTION = casino("jeu_action", 10.5f, 0.4f),
            GRAND = casino("jeu_action", 10.5f, 0), TITRE = grades("bq_titre", 13, 0);
    /** Annonce du resultat : son nom, le montant perdu ou rendu, le montant gagne. */
    public static final Police ANNONCE = casino("jeu_moyen", 8.5f, 2.4f), PERTE = casino("jeu_perte", 19, 0), GAIN = casino("jeu_gain", 25, 0);
    /** Du plus grand au plus petit : ce qui ne tient pas passe a la taille suivante. */
    static final Police[] BOUTON = {MOYEN, GRAS, PETIT_GRAS, grades("hv_onglet", 6, 0)}, ACTIONS = {ACTION, casino("jeu_moyen", 8.5f, 0.3f), GRAS, PETIT_GRAS},
            LIGNE = {GRAS, PETIT_GRAS, grades("hv_onglet", 6, 0)};

    /** Textes gardes par police ; au-dela, tout est refait (montants qui defilent). */
    private static final int GARDES = 320;

    private final ResourceLocation id;
    private final float em, espace;
    /** Hauteur des capitales ; leur milieu sous le point de dessin (police TTF de Minecraft : ligne de base a 0,992 em - 3). */
    public final float cap, milieu;
    private final Map<String, Mot> mots = new HashMap<>();

    private Police(ResourceLocation id, float em, float espace) {
        this.id = id;
        this.em = em;
        this.espace = espace;
        this.cap = em * 0.7f;
        this.milieu = em * 0.992f - 3f - cap / 2f;
    }

    private static Police grades(String nom, float em, float espace) {
        return new Police(new ResourceLocation("heraliz_grades", nom), em, espace);
    }

    private static Police casino(String nom, float em, float espace) {
        return new Police(new ResourceLocation("heralizcasino", nom), em, espace);
    }

    /** Texte prepare : d'un bloc, ou lettre par lettre quand la police est espacee (alors en capitales). */
    static final class Mot {
        FormattedCharSequence bloc;
        FormattedCharSequence[] lettres;
        float[] avances;
        float largeur;
    }

    Mot mot(String s) {
        Mot m = mots.get(s);
        if (m != null) return m;
        if (mots.size() >= GARDES) mots.clear();
        m = new Mot();
        Font f = Minecraft.getInstance().font;
        Style st = Style.EMPTY.withFont(id);
        if (espace <= 0) {
            m.bloc = Component.literal(s).withStyle(st).getVisualOrderText();
            m.largeur = f.getSplitter().stringWidth(m.bloc);
        } else {
            String t = s.toUpperCase(Locale.ROOT);
            int n = t.codePointCount(0, t.length()), k = 0;
            m.lettres = new FormattedCharSequence[n];
            m.avances = new float[n];
            for (int i = 0; i < t.length(); i = t.offsetByCodePoints(i, 1), k++) {
                m.lettres[k] = Component.literal(new String(Character.toChars(t.codePointAt(i)))).withStyle(st).getVisualOrderText();
                m.avances[k] = f.getSplitter().stringWidth(m.lettres[k]) + espace;
                m.largeur += m.avances[k];
            }
            if (n > 0) m.largeur -= espace;
        }
        mots.put(s, m);
        return m;
    }

    /** Largeur exacte du texte, en unites d'interface. */
    public float largeur(String s) {
        return s == null || s.isEmpty() ? 0 : mot(s).largeur;
    }

    /** Le texte, coupe avec « … » s'il depasse {@code max}. */
    public String tenir(String s, float max) {
        if (s == null) return "";
        if (largeur(s) <= max + 0.05f) return s;
        String r = s;
        while (r.length() > 1 && largeur(r.trim() + "…") > max) r = r.substring(0, r.offsetByCodePoints(r.length(), -1));
        return r.trim() + "…";
    }

    /** Premiere police de la liste ou le texte tient, sinon la derniere. */
    static Police choisir(Police[] liste, String s, float max) {
        for (Police p : liste) if (p.largeur(s) <= max) return p;
        return liste[liste.length - 1];
    }
}
