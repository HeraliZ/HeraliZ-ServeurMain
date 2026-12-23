package fr.heraliz.grades.client.boutique;

import fr.heraliz.grades.client.boutique.Trace.P;
import fr.heraliz.noyau.client.kit.Anim;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;

import java.util.HashMap;
import java.util.Map;

import static fr.heraliz.grades.client.boutique.Trace.a;

/**
 * Boutons des écrans dessinés à la main (hôtel des ventes, distributeur de capsules) : rempli pour l'action principale,
 * en contour pour les autres, éteint mais lisible quand il ne peut rien. Le survol s'allume en temps réel : même rythme à
 * 30 et à 240 images par seconde. Un objet par écran ; {@link #avancer} une fois par image.
 */
public final class Boutons {
    private static final int TEXTE = 0xECEEF2, GRIS = 0xA3A9B5, BORD = 0x3E4450;
    /** Libellé : le plus espacé qui tient. */
    private static final P[] LIBELLE = {Trace.p("bq_mini", 6.5F, 1.4F), Trace.p("bq_mini", 6.5F, 0.8F), Trace.p("bq_mini", 6.5F, 0.3F),
            Trace.p("hv_onglet", 6, 0.2F)};

    private final Anim.Horloge horloge = new Anim.Horloge();
    private final Map<String, float[]> survols = new HashMap<>();
    private float dt;

    /** Au début de chaque image ; rend les secondes passées depuis la précédente. */
    public float avancer() {
        dt = horloge.dt();
        return dt;
    }

    /** Éclairage de ce qui porte ce nom, de 0 à 1 : il suit la souris en douceur. */
    public float chaud(String nom, boolean dessus) {
        float[] v = survols.computeIfAbsent(nom, k -> new float[1]);
        v[0] = Anim.lisser(v[0], dessus ? 1F : 0F, dt, 16F);
        return v[0];
    }

    /** Dessine le bouton ({@code couleur} : or pour acheter ou valider, vert pour confirmer, rouge pour retirer). */
    public void dessiner(GuiGraphics g, Font f, String nom, float x, float y, float w, float h, String texte, boolean actif, boolean plein,
                         int couleur, boolean dessus) {
        float k = chaud(nom, actif && dessus);
        if (actif) {
            Trace.rect(g, x, y, x + w, y + h, plein ? a(couleur, 50 + 50 * k) : a(k > 0.01F ? couleur : 0xFFFFFF, 9 + 26 * k));
            Trace.bord(g, x, y, w, h, 2 / 3F, a(plein ? Trace.mix(couleur, 0xFFFFFF, 0.3F * k) : Trace.mix(BORD, couleur, 0.55F + 0.45F * k), 200 + 55 * k));
        } else {
            Trace.rect(g, x, y, x + w, y + h, a(0xFFFFFF, 6));
            Trace.bord(g, x, y, w, h, 1 / 3F, a(BORD, 255));
        }
        // un nombre se lit d'un bloc : pas de lettres espacées
        int rang = !texte.isEmpty() && Character.isDigit(texte.charAt(0)) ? 2 : 0;
        while (rang < LIBELLE.length - 1 && Trace.largeur(f, texte, LIBELLE[rang]) > w - 8) rang++;
        P p = LIBELLE[rang];
        Trace.c(g, f, texte, x + w / 2, y + h / 2, p, a(!actif ? GRIS : plein ? 0xFFFFFF : Trace.mix(TEXTE, 0xFFFFFF, k), 255), w - 6);
    }
}
