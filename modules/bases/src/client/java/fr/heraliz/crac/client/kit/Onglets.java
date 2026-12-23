package fr.heraliz.crac.client.kit;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Palette;
import net.minecraft.Util;
import net.minecraft.client.gui.GuiGraphics;
import org.joml.Matrix4f;

/**
 * Rangée d'onglets des écrans des bases (23/12), comme dans l'écran du clan : les noms en capitales, l'actif en blanc et
 * souligné à la couleur du clan ; le trait glisse d'un onglet à l'autre (temps réel).
 */
public final class Onglets {
    private static final float ESPACE = 0.9F, ECART = 16F;
    private String[] noms = {};
    /** Trait affiché : début et largeur depuis le premier onglet (-1 : à poser tout de suite), dernière image. */
    private float traitX = -1, traitW;
    private long vu;

    /** Noms dans la langue du joueur ; après une longue absence, le trait se pose tout de suite à sa place. */
    public void noms(String... n) {
        this.noms = n;
        if (Util.getMillis() - this.vu > 1500L) {
            this.traitX = -1;
        }
    }

    private float debut(int i) {
        float x = 0;
        for (int k = 0; k < i; k++) {
            x += Textes.largeurCaps(Textes.GRAS_7, this.noms[k], ESPACE) + ECART;
        }
        return x;
    }

    /**
     * Dessine les onglets : bord gauche en {@code x}, milieu des lettres en {@code cy}, trait posé sur le filet {@code filet}
     * qui va jusqu'à {@code droite}.
     */
    public void dessiner(GuiGraphics g, float x, float cy, float filet, float droite, int actif, int survol) {
        float cible = this.debut(actif), large = Textes.largeurCaps(Textes.GRAS_7, this.noms[actif], ESPACE);
        long m = Util.getMillis();
        if (this.traitX < 0) {
            this.traitX = cible;
            this.traitW = large;
        } else {
            float dt = (m - this.vu) / 1000F;
            this.traitX = Anim.lisser(this.traitX, cible, dt, 22F);
            this.traitW = Anim.lisser(this.traitW, large, dt, 22F);
        }
        this.vu = m;
        VertexConsumer vc = Formes.tampon(g);
        Matrix4f mat = g.pose().last().pose();
        float px = Formes.pixel();
        Formes.rect(vc, mat, x, filet, droite, filet + px, Palette.argb(0xFFFFFF, 26));
        Formes.rect(vc, mat, x + this.traitX, filet - 1F, x + this.traitX + this.traitW, filet + px, Palette.argb(Ui.accent(), 255));
        g.flush();
        for (int i = 0; i < this.noms.length; i++) {
            int c = i == actif ? 0xFFFFFF : i == survol ? Palette.TEXTE : Palette.ATTENUE;
            Textes.caps(g, Textes.GRAS_7, this.noms[i], ESPACE, x + this.debut(i), cy, Palette.argb(c, 255), Textes.GAUCHE);
        }
        g.flush();
    }

    /** Onglet à {@code rx} unités du bord gauche de la rangée, -1 sinon. */
    public int sous(double rx) {
        for (int i = 0; i < this.noms.length; i++) {
            float d = this.debut(i);
            if (rx >= d - ECART / 2F && rx < d + Textes.largeurCaps(Textes.GRAS_7, this.noms[i], ESPACE) + ECART / 2F) {
                return i;
            }
        }
        return -1;
    }
}
