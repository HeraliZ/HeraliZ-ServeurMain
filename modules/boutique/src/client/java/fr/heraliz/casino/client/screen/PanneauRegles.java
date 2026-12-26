package fr.heraliz.casino.client.screen;

import fr.heraliz.casino.client.screen.kit.Ui;
import fr.heraliz.casino.client.screen.ui.Pinceau;
import fr.heraliz.casino.client.screen.ui.Police;
import fr.heraliz.noyau.client.kit.Anim;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;

/**
 * « Comment jouer » (24/12) : un panneau de verre, les regles a gauche (les mots en capitales, noms des boutons et des bonus,
 * ressortent), les gains en tableau a droite. Tout est mis en page une fois a l'ouverture ; trop long, il defile a la
 * molette. Une image ne fait que dessiner des textes deja prepares.
 */
final class PanneauRegles {
    /** Tableau des gains : tetes des colonnes, lignes (nom puis valeurs), notes dessous. */
    static final class Gains {
        private final List<String> tete = new ArrayList<>(), notes = new ArrayList<>();
        private final List<String[]> lignes = new ArrayList<>();

        Gains tete(String... t) {
            for (String s : t) tete.add(s);
            return this;
        }

        Gains ligne(String... nomPuisValeurs) {
            lignes.add(nomPuisValeurs);
            return this;
        }

        /** Repere de la derniere ligne (tableaux dont les lignes sautent des nombres). */
        private int dernier = -1;

        int dernier() {
            return dernier;
        }

        void dernier(int n) {
            dernier = n;
        }

        Gains note(Component c) {
            notes.add(c.getString());
            return this;
        }

        /** Lignes « nom : valeur » en deux colonnes ; les phrases restent des notes. */
        static Gains de(List<Component> l) {
            Gains g = new Gains();
            for (Component c : l) {
                String s = c.getString();
                int i = s.indexOf(": ");
                String nom = i < 0 ? "" : s.substring(0, i).trim(), val = i < 0 ? "" : s.substring(i + 2).trim();
                if (i > 0 && Police.TEXTE.largeur(nom) < 118 && Police.GRAS.largeur(val) < 112) g.lignes.add(new String[]{nom, val});
                else g.notes.add(s);
            }
            return g;
        }

        private boolean vide() {
            return lignes.isEmpty() && notes.isEmpty();
        }
    }

    private record Bout(String s, float x, float y, Police p, int argb, int align) {
    }

    private record Fond(float x0, float y0, float x1, float y1, int argb) {
    }

    /** En-tete, marge des bords, interlignes ; marges du contenu qui defile (dessus et dessous). */
    private static final int TETE = 44, MARGE = 16, PAS = 10, RANG = 13, BORDS = 17;

    private final String titre, sous;
    private final int x, y, w, h;
    /** Zone du contenu (sous l'en-tete), hauteur du contenu ; defilement voulu et montre. */
    private final int cy0, cy1;
    private final float contenu;
    private float defile, vu;
    private final Anim.Horloge horloge = new Anim.Horloge();
    private final List<Bout> bouts = new ArrayList<>();
    private final List<Fond> fonds = new ArrayList<>();

    PanneauRegles(MachineScreen<?> e) {
        titre = e.getTitle().getString();
        sous = I18n.get(e.machine().type.game() ? "screen.heralizcasino.info_tip" : "screen.heralizcasino.cashier.regles").replace(" ?", "").replace("?", "");
        Gains gains = e.gains();
        String[] paras = MachineScreen.fois(I18n.get("info.heralizcasino." + e.machine().type.id)).split("\\n");
        int dispo = e.dockY - MachineScreen.ETAT_H - 2 * MachineScreen.ECART - 14;
        boolean table = !gains.vide();
        w = Math.min(e.width - 16, table ? 572 : 360);
        x = (e.width - w) / 2;
        int gauche = table ? Math.round((w - 3 * MARGE) * 0.52f) : w - 2 * MARGE;
        // mise en page a partir de 0, decalee une fois la hauteur connue
        float bas = 0;
        for (String p : paras) bas = paragraphe(p, MARGE, bas, gauche) + 5;
        if (table) bas = Math.max(bas, tableau(gains, MARGE * 2 + gauche, w - 3 * MARGE - gauche));
        contenu = bas;
        h = Math.min(dispo, Math.round(TETE + 10 + contenu + 10));
        y = 10 + (dispo - h) / 2;
        cy0 = y + TETE + 1;
        cy1 = y + h - 2;
    }

    /** Mots en capitales : noms de boutons, de bonus, de symboles. */
    private static boolean fort(String mot) {
        int lettres = 0;
        for (int i = 0; i < mot.length(); i++) {
            char c = mot.charAt(i);
            if (!Character.isLetter(c)) continue;
            if (!Character.isUpperCase(c)) return false;
            lettres++;
        }
        return lettres >= 2;
    }

    /** Ecrit un paragraphe avec sa puce ; rend le bas. */
    private float paragraphe(String p, float gx, float haut, float large) {
        fonds.add(new Fond(gx, haut + 2.2f, gx + 2, haut + 5.2f, Pinceau.a(Pinceau.OR, 255)));
        float x0 = gx + 8, max = large - 8, cx = 0, cy = haut + 4, espace = Police.TEXTE.largeur(" ");
        StringBuilder suite = new StringBuilder();
        boolean suiteForte = false;
        float suiteX = 0;
        for (String mot : p.trim().split(" ")) {
            boolean f = fort(mot);
            float lm = (f ? Police.GRAS : Police.TEXTE).largeur(mot);
            boolean ligne = cx > 0 && cx + lm > max;
            if (ligne || f != suiteForte && suite.length() > 0) {
                ecrire(suite, x0 + suiteX, cy, suiteForte);
                if (ligne) {
                    cx = 0;
                    cy += PAS;
                }
                suiteX = cx;
            }
            if (suite.length() == 0) {
                suiteX = cx;
                suiteForte = f;
            } else {
                suite.append(' ');
            }
            suite.append(mot);
            cx = suiteX + (suiteForte ? Police.GRAS : Police.TEXTE).largeur(suite.toString()) + espace;
        }
        ecrire(suite, x0 + suiteX, cy, suiteForte);
        return cy + 6;
    }

    private void ecrire(StringBuilder s, float bx, float by, boolean fort) {
        if (s.length() > 0) bouts.add(new Bout(s.toString(), bx, by, fort ? Police.GRAS : Police.TEXTE, Pinceau.a(fort ? 0xFFFFFF : Pinceau.DOUX, 255), Pinceau.GAUCHE));
        s.setLength(0);
    }

    /** Tableau des gains ; rend son bas. */
    private float tableau(Gains g, float tx, float tw) {
        int cadre = fonds.size();
        fonds.add(new Fond(0, 0, 0, 0, 0));
        float ly = 0;
        // colonnes de valeurs, alignees a droite
        int n = 0;
        for (String[] l : g.lignes) n = Math.max(n, l.length - 1);
        float[] col = new float[n];
        for (int i = 0; i < n; i++) {
            col[i] = i < g.tete.size() ? Police.PETIT_GRAS.largeur(g.tete.get(i)) : 0;
            for (String[] l : g.lignes) if (i + 1 < l.length) col[i] = Math.max(col[i], Police.GRAS.largeur(l[i + 1]));
        }
        float somme = 0;
        for (float c : col) somme += c;
        float trou = n > 1 ? Math.max(5, Math.min(15, (tw * 0.62f - somme) / n)) : 8;
        if (!g.lignes.isEmpty()) {
            bouts.add(new Bout(I18n.get("screen.heralizcasino.regles.gains"), tx + 9, ly + 9, Police.LABEL, Pinceau.a(Pinceau.GRIS, 255), Pinceau.GAUCHE));
            float xd = tx + tw - 9;
            for (int i = n - 1; i >= 0; i--) {
                if (i < g.tete.size()) bouts.add(new Bout(g.tete.get(i), xd, ly + 9, Police.PETIT_GRAS, Pinceau.a(Pinceau.OR, 255), Pinceau.DROITE));
                xd -= col[i] + trou;
            }
            ly += 17;
            for (int k = 0; k < g.lignes.size(); k++) {
                String[] l = g.lignes.get(k);
                if (k % 2 == 0) fonds.add(new Fond(tx + 1, ly, tx + tw - 1, ly + RANG, Pinceau.a(0xFFFFFF, 10)));
                xd = tx + tw - 9;
                float place = tw - 18;
                for (int i = n - 1; i >= 0; i--) {
                    boolean der = i == n - 1;
                    if (i + 1 < l.length) {
                        bouts.add(new Bout(l[i + 1], xd, ly + RANG / 2f, der ? Police.GRAS : Police.TEXTE, Pinceau.a(der ? 0xFFFFFF : Pinceau.DOUX, 255), Pinceau.DROITE));
                    }
                    xd -= col[i] + trou;
                    place -= col[i] + trou;
                }
                bouts.add(new Bout(Police.TEXTE.tenir(l[0], place), tx + 9, ly + RANG / 2f, Police.TEXTE, Pinceau.a(Pinceau.TEXTE, 255), Pinceau.GAUCHE));
                ly += RANG;
            }
            ly += 6;
        } else {
            ly += 8;
        }
        for (String s : g.notes) {
            StringBuilder b = new StringBuilder();
            for (String mot : MachineScreen.fois(s).split(" ")) {
                if (b.length() > 0 && Police.PETIT.largeur(b + " " + mot) > tw - 18) {
                    note(b, tx + 9, ly);
                    ly += 9;
                }
                if (b.length() > 0) b.append(' ');
                b.append(mot);
            }
            note(b, tx + 9, ly);
            ly += 13;
        }
        fonds.set(cadre, new Fond(tx, -4, tx + tw, ly, -1));
        return ly;
    }

    private void note(StringBuilder b, float bx, float haut) {
        bouts.add(new Bout(b.toString(), bx, haut + 4, Police.PETIT, Pinceau.a(Pinceau.GRIS, 255), Pinceau.GAUCHE));
        b.setLength(0);
    }

    boolean dedans(double mx, double my) {
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }

    boolean croix(double mx, double my) {
        return Ui.surCroix(mx, my, x + w - 22, y + 9);
    }

    void defiler(double delta) {
        defile = Math.max(0, Math.min(Math.max(0, contenu + BORDS - (cy1 - cy0)), defile - (float) delta * 26));
    }

    void dessiner(GuiGraphics g, Font f, int mx, int my) {
        vu = Anim.lisser(vu, defile, horloge.dt(), 18f);
        g.flush();
        g.pose().pushPose();
        g.pose().translate(0, 0, 200);
        Pinceau.verre(g, x, y, w, h, Pinceau.VERRE_PLEIN);
        Pinceau.texte(g, Police.TITRE.tenir(titre, w - 60), x + MARGE, y + 16, Police.TITRE, Pinceau.a(0xFFFFFF, 255), Pinceau.GAUCHE);
        Pinceau.texte(g, sous, x + MARGE, y + 31.5f, Police.SOUS, Pinceau.a(Pinceau.GRIS, 255), Pinceau.GAUCHE);
        Pinceau.rect(g, x + 8, y + TETE - 2, x + w - 8, y + TETE - 2 + 1 / 3f, Pinceau.a(Pinceau.LIGNE, 255));
        Ui.croix(g, f, x + w - 22, y + 9, croix(mx, my));
        g.flush();
        g.enableScissor(x, cy0, x + w, cy1);
        float dy = cy0 + 9 - vu;
        for (Fond b : fonds) {
            if (b.argb() == -1) Pinceau.cadre(g, x + b.x0(), dy + b.y0(), b.x1() - b.x0(), b.y1() - b.y0());
            else Pinceau.rect(g, x + b.x0(), dy + b.y0(), x + b.x1(), dy + b.y1(), b.argb());
        }
        for (Bout b : bouts) {
            float by = dy + b.y();
            if (by > cy0 - 8 && by < cy1 + 8) Pinceau.texte(g, b.s(), x + b.x(), by, b.p(), b.argb(), b.align());
        }
        g.flush();
        g.disableScissor();
        float vue = cy1 - cy0, tout = contenu + BORDS;
        if (tout > vue + 1) {
            float pouce = vue * vue / tout, py = cy0 + (vue - pouce) * vu / (tout - vue);
            Pinceau.rect(g, x + w - 5, cy0, x + w - 3.33f, cy1, Pinceau.a(0xFFFFFF, 16));
            Pinceau.rect(g, x + w - 5, py, x + w - 3.33f, py + pouce, Pinceau.a(0xFFFFFF, 110));
        }
        g.flush();
        g.pose().popPose();
    }
}
