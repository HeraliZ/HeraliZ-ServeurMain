package fr.heraliz.crac.terrains;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.crac.client.kit.Textes;
import fr.heraliz.noyau.client.kit.FondVerre;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Palette;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;
import org.jetbrains.annotations.Nullable;
import org.joml.Matrix4f;

/**
 * Dessin des écrans de terrain (maquettes {@code maquettes/bases_1jan/v3_ecran_*.png}) : panneau, cartes, boutons, fusibles,
 * rien d'autre. Ce que dit et fait chaque écran est dans {@link EcranTerrain}. Une passe dessine ({@code g}), ou cherche ce qui
 * est cliqué ({@code g} null) : {@link #bouton} et {@link #zone} rendent vrai pour l'endroit cliqué.
 */
final class DessinTerrain {
    static final int BLANC = 0xFFFFFF, OR = 0xE8C36A, ROUGE = 0xE3201B, OK = 0x5FD08A, AMBRE = 0xE8B34A, NOIR = 0x1B1608;
    static final float MARGE = 17, CARTE_L = 100, CARTE_H = 133, ECART = 7;

    /** PLEIN : le choix ; VIDE : le reste ; ROUGE : sans retour ; ETEINT : pas possible. */
    enum Style { PLEIN, VIDE, ROUGE, ETEINT }

    private static final int[] FUSIBLES = {0, 0x5FD08A, 0xE8C36A, 0xFF6B6B, 0x6FA8FF};
    private static final java.util.Map<String, ResourceLocation> IMAGES = new java.util.HashMap<>();

    @Nullable
    private GuiGraphics g;
    private float mx, my;
    private boolean pris;

    /** Nouvelle passe ; {@code g} null : un clic en ({@code mx}, {@code my}). */
    void passe(@Nullable GuiGraphics g, float mx, float my) {
        this.g = g;
        this.mx = mx;
        this.my = my;
        this.pris = false;
    }

    static String nombre(long n) {
        String s = Long.toString(n);
        StringBuilder b = new StringBuilder(s);
        for (int i = s.length() - 3; i > 0; i -= 3) {
            b.insert(i, '\u202F');
        }
        return b.toString();
    }

    private boolean sous(float x, float y, float w, float h) {
        return this.mx >= x && this.mx < x + w && this.my >= y && this.my < y + h;
    }

    /** Vrai si c'est ici qu'on a cliqué. */
    boolean zone(float x, float y, float w, float h) {
        if (this.g == null && !this.pris && this.sous(x, y, w, h)) {
            this.pris = true;
            return true;
        }
        return false;
    }

    // ---------------------------------------------------------------------------------------------- formes

    void fond(int l, int h) {
        if (this.g != null) {
            FondVerre.dessiner(this.g, l, h);
        }
    }

    void panneau(float x, float y, float w, float h) {
        if (this.g != null) {
            VertexConsumer vc = Formes.tampon(this.g);
            Matrix4f m = this.g.pose().last().pose();
            Formes.rect(vc, m, x, y, x + w, y + h, Palette.argb(Palette.VERRE, 226));
            Formes.bord(vc, m, x, y, w, h, Formes.pixel(), Palette.argb(BLANC, 26));
            Formes.rect(vc, m, x, y, x + w, y + 1, Palette.argb(ROUGE, 255));
            this.g.flush();
        }
    }

    void cadre(float x, float y, float w, float h, int fond, int bord) {
        if (this.g != null) {
            VertexConsumer vc = Formes.tampon(this.g);
            Matrix4f m = this.g.pose().last().pose();
            Formes.rect(vc, m, x, y, x + w, y + h, fond);
            Formes.bord(vc, m, x, y, w, h, Formes.pixel(), bord);
            this.g.flush();
        }
    }

    void texte(Textes.Police p, String s, float x, float cy, int rgb, int align) {
        if (this.g != null) {
            Textes.ecrire(this.g, p, s, x, cy, Palette.argb(rgb, 255), align);
            this.g.flush();
        }
    }

    /** Image de {@code textures/gui/terrains}, centrée, {@code t} de côté. */
    void image(String nom, float cx, float cy, float t, float opacite) {
        if (this.g == null) {
            return;
        }
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        this.g.setColor(1F, 1F, 1F, opacite);
        this.g.pose().pushPose();
        this.g.pose().translate(cx - t / 2F, cy - t / 2F, 0);
        this.g.pose().scale(t / 64F, t / 64F, 1F);
        this.g.blit(IMAGES.computeIfAbsent(nom, n -> new ResourceLocation("crac", "textures/gui/terrains/" + n + ".png")), 0, 0, 0F, 0F, 64, 64, 64, 64);
        this.g.pose().popPose();
        this.g.setColor(1F, 1F, 1F, 1F);
        RenderSystem.disableBlend();
    }

    /** Un montant et sa pièce, le tout aligné sur {@code x}. */
    void montant(Textes.Police p, String s, float x, float cy, int rgb, int align, float opacite) {
        if (this.g == null) {
            return;
        }
        float w = Textes.largeur(p, s), t = p == Textes.GRAS_7 ? 6.5F : 8F, tout = w + 3 + t;
        float x0 = align < 0 ? x : align == 0 ? x - tout / 2F : x - tout;
        this.texte(p, s, x0, cy, rgb, Textes.GAUCHE);
        this.image("heral", x0 + w + 3 + t / 2F, cy, t, opacite);
    }

    // ---------------------------------------------------------------------------------------------- pièces d'écran

    /** Bouton ; {@code prix} null : sans montant. Vrai s'il est cliqué. */
    boolean bouton(float x, float y, float w, float h, String texte, @Nullable String prix, Style style) {
        if (this.g != null) {
            boolean vif = style != Style.ETEINT && this.sous(x, y, w, h);
            int fond = switch (style) {
                case PLEIN -> Palette.argb(vif ? Palette.clair(OR, 0.25F) : OR, 255);
                case ROUGE -> Palette.argb(vif ? Palette.clair(ROUGE, 0.15F) : ROUGE, 255);
                default -> Palette.argb(BLANC, vif ? 22 : 0);
            };
            int bord = style == Style.VIDE ? Palette.argb(vif ? BLANC : 0x4A4F59, 255) : style == Style.ETEINT ? Palette.argb(0x262A33, 255) : 0;
            int encre = switch (style) {
                case PLEIN -> NOIR;
                case ROUGE -> BLANC;
                case VIDE -> 0xD4D7DD;
                case ETEINT -> Palette.TRES_ATTENUE;
            };
            this.cadre(x, y, w, h, fond, bord);
            float cx = x + w / 2F, cy = y + h / 2F;
            Textes.Police p = h > 21.5F ? Textes.GRAS_9 : Textes.GRAS_7;
            if (prix == null) {
                this.texte(p, Textes.couper(p, texte, w - 6), cx, cy, encre, Textes.CENTRE);
            } else if (texte.isEmpty()) {
                this.montant(p, prix, cx, cy, encre, Textes.CENTRE, style == Style.ETEINT ? 0.45F : 1F);
            } else {
                float a = Textes.largeur(p, texte) + 6, tout = a + Textes.largeur(p, prix) + 11;
                this.texte(p, texte, cx - tout / 2F, cy, encre, Textes.GAUCHE);
                this.montant(p, prix, cx - tout / 2F + a, cy, encre, Textes.GAUCHE, style == Style.ETEINT ? 0.45F : 1F);
            }
        }
        return style != Style.ETEINT && this.zone(x, y, w, h);
    }

    /** Une carte : image, titre, ligne grise ou points, et son seul bouton. */
    record Carte(String image, String titre, String sous, int points, int surPoints, String bouton, @Nullable String prix, Style style, boolean enPlace) {
        Carte(String image, String titre, String sous, String bouton, @Nullable String prix, Style style) {
            this(image, titre, sous, 0, 0, bouton, prix, style, false);
        }
    }

    /** Vrai si le bouton de la carte est cliqué. */
    boolean carte(Carte c, float x, float y) {
        this.cadre(x, y, CARTE_L, CARTE_H, c.enPlace ? Palette.argb(OR, 18) : Palette.argb(BLANC, 8), c.enPlace ? Palette.argb(OR, 255) : Palette.argb(0x262A33, 255));
        float cx = x + CARTE_L / 2F;
        this.image(c.image, cx, y + 38, 55, c.style == Style.ETEINT && !c.enPlace ? 0.45F : 1F);
        if (this.g != null) {
            Textes.Police p = Textes.largeur(Textes.GRAS_9, c.titre) <= CARTE_L - 6 ? Textes.GRAS_9 : Textes.GRAS_7;
            this.texte(p, Textes.couper(p, c.titre, CARTE_L - 6), cx, y + 77, Palette.TEXTE, Textes.CENTRE);
            if (c.surPoints > 0) {
                VertexConsumer vc = Formes.tampon(this.g);
                for (int i = 0; i < c.surPoints; i++) {
                    Formes.disque(vc, this.g.pose().last().pose(), cx + (i - (c.surPoints - 1) / 2F) * 7, y + 90, 2, Palette.argb(i < c.points ? OR : 0x3B404B, 255), Formes.pixel());
                }
                this.g.flush();
            } else {
                this.texte(Textes.TEXTE_7, Textes.couper(Textes.TEXTE_7, c.sous, CARTE_L - 6), cx, y + 90, Palette.ATTENUE, Textes.CENTRE);
            }
        }
        return this.bouton(x + 8, y + CARTE_H - 29, CARTE_L - 16, 21, c.bouton, c.prix, c.style);
    }

    /** Case d'un fusible ; {@code n} de la même sorte. Vrai si elle est cliquée. */
    boolean fusible(int rang, boolean grille, int n, String sous, float x, float y) {
        if (this.g != null) {
            int c = grille ? 0xFF6B6B : FUSIBLES[rang];
            boolean vif = !grille && this.sous(x, y, 45, 57);
            this.cadre(x, y, 45, 57, Palette.argb(grille ? 0x781E19 : c, grille ? 56 : vif ? 60 : 34), Palette.argb(grille ? 0x6B2A27 : c, vif ? 255 : 170));
            this.image(Article.tous()[Article.FUSIBLE_PETIT.ordinal() + rang - 1].id + (grille ? "_grille" : ""), x + 22.5F, y + 23, 34, 1F);
            this.texte(Textes.GRAS_9, sous, x + 22.5F, y + 48.5F, grille ? c : Palette.TEXTE, Textes.CENTRE);
            if (n > 1) {
                this.texte(Textes.GRAS_7, "×" + n, x + 42, y + 6, Palette.TEXTE, Textes.DROITE);
            }
        }
        return !grille && this.zone(x, y, 45, 57);
    }

    /** La case vide « + », en pointillés. */
    boolean plus(float x, float y) {
        if (this.g != null) {
            boolean vif = this.sous(x, y, 45, 57);
            int c = Palette.argb(vif ? BLANC : 0x59606C, 255);
            VertexConsumer vc = Formes.tampon(this.g);
            Matrix4f m = this.g.pose().last().pose();
            for (float a = 0; a < 45; a += 4) {
                float f = Math.min(45, a + 2.4F);
                Formes.rect(vc, m, x + a, y, x + f, y + 0.67F, c);
                Formes.rect(vc, m, x + a, y + 56.33F, x + f, y + 57, c);
            }
            for (float a = 0; a < 57; a += 4) {
                float f = Math.min(57, a + 2.4F);
                Formes.rect(vc, m, x, y + a, x + 0.67F, y + f, c);
                Formes.rect(vc, m, x + 44.33F, y + a, x + 45, y + f, c);
            }
            int b = Palette.argb(vif ? BLANC : 0x8B93A1, 255);
            Formes.rect(vc, m, x + 17, y + 27.8F, x + 28, y + 29.2F, b);
            Formes.rect(vc, m, x + 21.8F, y + 23, x + 23.2F, y + 34, b);
            this.g.flush();
        }
        return this.zone(x, y, 45, 57);
    }

    /** Rangée de petits choix (« Caisse », « Coffre-fort ») centrée sur {@code cx} ; rend celui qui est cliqué, ou -1. */
    int choix(java.util.List<String> noms, int la, float cx, float y) {
        float tout = -5;
        for (String s : noms) {
            tout += Textes.largeur(Textes.GRAS_7, s) + 27;
        }
        float x = cx - tout / 2F;
        int r = -1;
        for (int i = 0; i < noms.size(); i++) {
            float w = Textes.largeur(Textes.GRAS_7, noms.get(i)) + 22;
            if (this.g != null) {
                this.cadre(x, y, w, 19, Palette.argb(BLANC, i != la && this.sous(x, y, w, 19) ? 20 : 6), Palette.argb(i == la ? OR : 0x262A33, 255));
                this.texte(i == la ? Textes.GRAS_7 : Textes.TEXTE_7, noms.get(i), x + w / 2F, y + 9.5F, i == la ? OR : Palette.ATTENUE, Textes.CENTRE);
            }
            if (i != la && this.zone(x, y, w, 19)) {
                r = i;
            }
            x += w + 5;
        }
        return r;
    }

    /** Anneau du raid : ce qui reste de défense (0 à 1). */
    void anneau(float cx, float cy, float r, float part) {
        if (this.g != null) {
            VertexConsumer vc = Formes.tampon(this.g);
            Matrix4f m = this.g.pose().last().pose();
            Formes.arc(vc, m, cx, cy, r - 3.7F, r + 3.7F, 0, 1, Palette.argb(0x262A33, 255), Formes.pixel());
            Formes.arc(vc, m, cx, cy, r - 3.7F, r + 3.7F, 0, part, Palette.argb(ROUGE, 255), Formes.pixel());
            this.g.flush();
        }
    }

    void barre(float x, float y, float w, float part) {
        if (this.g != null) {
            VertexConsumer vc = Formes.tampon(this.g);
            Matrix4f m = this.g.pose().last().pose();
            Formes.rect(vc, m, x, y, x + w, y + 4, Palette.argb(0x262A33, 255));
            Formes.rect(vc, m, x, y, x + w * part, y + 4, Palette.argb(AMBRE, 255));
            this.g.flush();
        }
    }
}
