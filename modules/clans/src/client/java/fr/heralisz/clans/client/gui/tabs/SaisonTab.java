package fr.heralisz.clans.client.gui.tabs;

import fr.heralisz.clans.client.ClientClans;
import fr.heralisz.clans.client.gui.kit.BannerArt;
import fr.heralisz.clans.client.gui.kit.HzScroll;
import fr.heralisz.clans.client.gui.kit.Ui;
import fr.heralisz.clans.model.LigneBareme;
import fr.heralisz.clans.model.SaisonLigne;
import fr.heralisz.clans.network.Packets;
import fr.heralisz.clans.registry.Sons;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Onglet Saison (25/10, maquette validee : maquettes/saison/, modules/clans/outils/apercu_saison.py) : a gauche le
 * classement de la saison (place au general, points PVE / PVP / events, place au general en toutes lettres) et l'etat
 * du clan du joueur (place, points, coeur, saison) ; a droite « Gagner des points » : le bareme reel envoye par le
 * serveur, par categorie (puces PVE / PVP / EVENEMENTS). Les donnees sont demandees a l'ouverture de l'onglet
 * (SimpleC2S CLASSEMENT) et arrivent par {@link Packets.SaisonS2C}.
 * <p>11/11 (retour du proprietaire : « a cote de mes points, un autre chiffre de la couleur de la categorie : qu'est-ce
 * que c'est ? ») : chaque case de categorie ne montre plus que les points ; la place dans la categorie (le petit chiffre
 * colore d'avant) et les points exacts (0,01 par zombie) sont dans l'infobulle de la case ; la colonne « Gen. » montre la
 * place au classement general (1er, 2e...) au lieu de la somme des places, expliquee dans son infobulle.
 * <p>23/12 : podium dore, argent, bronze ; colonnes ecartees (les titres russes se touchaient) ; en bas, la carte du clan passe
 * en ambre et dit ce qui manque quand le coeur n'est pas pose (la phrase etait en petit, a l'autre bout de l'ecran).
 */
public final class SaisonTab extends Tab {
    private static final int GAUCHE = 316, LIGNE = 18, ENTREE = 25, BOITE = 38, LISTE_Y = 32;
    /** Colonnes (bord droit, depuis le bord gauche de l'onglet) : PVE, PVP, EVENTS ; la place au general finit a GAUCHE. */
    private static final int R_PVE = 192, R_PVP = 232, R_EV = 282;
    private static final int[] R_CATEGORIES = {R_PVE, R_PVP, R_EV};
    /** Case d'une categorie au survol : les CASE unites qui finissent au bord droit de sa colonne (« 99 999 » y tient). */
    private static final int CASE = 40;
    private static final int C_PVE = 0x5FD08A, C_PVP = 0xFF6B6B, C_EV = 0xB57BFF;
    /** Couleurs et noms des categories (repris par l'onglet Historique). */
    static final int[] COULEURS = {C_PVE, C_PVP, C_EV};
    static final String[] CATEGORIES = {"gui.saison.cat.pve", "gui.saison.cat.pvp", "gui.saison.cat.events"};
    /** Memes categories, noms courts des colonnes. */
    static final String[] CATEGORIES_COURTES = {"gui.saison.col.pve", "gui.saison.col.pvp", "gui.saison.col.events"};
    /** Podium : or, argent, bronze. */
    private static final int[] PODIUM = {Ui.OR, 0xC9D1DE, 0xD08F5C};
    /** Categorie affichee a droite (gardee entre deux reconstructions de l'ecran). */
    private static int categorie;
    private static long derniereDemande;

    private int rx, rw;

    @Override
    protected void construire() {
        if (!ClientClans.estFaux() && Minecraft.getInstance().getConnection() != null && System.currentTimeMillis() - derniereDemande > 2000) {
            derniereDemande = System.currentTimeMillis();
            envoyer(new Packets.SimpleC2S(Packets.SimpleC2S.Genre.CLASSEMENT));
        }
        rx = x + GAUCHE + 14;
        rw = w - GAUCHE - 14;
        Packets.SaisonS2C sa = ClientClans.saison();
        Classement cl = new Classement(x, y + LISTE_Y, GAUCHE, h - LISTE_Y - BOITE - 6);
        cl.accent(accent);
        cl.setContentHeight(sa == null ? 0 : sa.top().size() * LIGNE);
        ecran.ajouter(cl);
        Bareme ba = new Bareme(rx + 9, y + 42, rw - 16, h - 42 - 6);
        ba.setContentHeight(lignes(sa).size() * ENTREE);
        ecran.ajouter(ba);
    }

    /** Pendant une saison, le clan qui n'a pas posé son cœur ne marque aucun point : la carte du bas le dit en ambre. */
    private static boolean sansCoeur(Packets.SaisonS2C sa) {
        return sa != null && sa.active() && !sa.coeur();
    }

    private static List<LigneBareme> lignes(Packets.SaisonS2C sa) {
        List<LigneBareme> l = new ArrayList<>();
        if (sa != null) for (LigneBareme b : sa.bareme()) if (b.categorie() == categorie) l.add(b);
        return l;
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        Packets.SaisonS2C sa = ClientClans.saison();
        // ---- titre, et a droite le temps qui reste
        String titre = sa == null || sa.numero() <= 0 ? tr("gui.saison.titre_seul") : tr("gui.saison.titre", sa.numero());
        float tw = Ui.texte(g, font, titre, Ui.TITRE, x, y + 6, Ui.TEXT);
        long reste = sa == null || !sa.active() || sa.finMs() <= 0 ? -1 : Math.max(0, sa.finMs() - ClientClans.maintenantServeur());
        String sous = sa == null ? tr("gui.saison.chargement") : !sa.active() ? tr("gui.saison.arretee")
                : reste >= 0 ? tr("gui.saison.sous_titre", Ui.duree(reste)) : tr("gui.saison.sous_titre_sans_fin");
        int c = reste >= 0 && reste < 2L * 86400_000L ? Ui.AMBRE : reste >= 0 ? Ui.TEXT : Ui.MUTED;
        float sw = Ui.texte(g, font, Ui.lit(Ui.ellipsis(font, sous, Ui.SMALL, GAUCHE - (int) tw - 30), Ui.SMALL), Ui.SMALL, x + GAUCHE, y + 6.5f, Ui.argb(c, 255), 1);
        if (reste >= 0) Pictogrammes.dessiner(g, Pictogrammes.HORLOGE, x + GAUCHE - sw - 14, y + 1.5f, 10, Ui.argb(c, 255));
        // ---- en-tetes du classement
        float hy = y + 23;
        Ui.caps(g, font, tr("gui.saison.col.clan"), x + 34, hy, Ui.MUTED, 0.8f, -1);
        for (int i = 0; i < 3; i++) Ui.caps(g, font, tr(CATEGORIES_COURTES[i]), x + R_CATEGORIES[i], hy, COULEURS[i], 0.8f, 1);
        Ui.caps(g, font, tr("gui.saison.col.general"), x + GAUCHE - 2, hy, Ui.MUTED, 0.8f, 1);
        Ui.hairline(g, x, x + GAUCHE, y + LISTE_Y - 2, 0xFFFFFF, 40, false, true);
        if (sa != null && sa.top().isEmpty()) {
            Ui.vide(g, font, Pictogrammes.COUPE, tr("gui.saison.vide"), null, x + GAUCHE / 2f, y + LISTE_Y + (h - LISTE_Y - BOITE - 6) / 2f, GAUCHE - 20);
        }
        boite(g, sa);
        droite(g, sa, mouseX, mouseY);
    }

    /** Bas gauche : place et points du clan ; sans coeur pose, la carte entiere passe en ambre. */
    private void boite(GuiGraphics g, Packets.SaisonS2C sa) {
        int by = y + h - BOITE;
        boolean manque = sansCoeur(sa), classe = sa != null && sa.active() && !manque && sa.mesRangs()[3] > 0;
        int teinte = manque ? Ui.AMBRE : sa != null && sa.active() ? Ui.OR : Ui.FAINT, cx = x + 42, max = GAUCHE - 50;
        Ui.carte(g, x, by, GAUCHE, BOITE, false);
        if (manque || classe) {
            Ui.soft(g, x, by, GAUCHE, BOITE, Ui.argb(teinte, 14));
            Ui.softOutline(g, x + 1, by + 1, GAUCHE - 2, BOITE - 2, Ui.argb(teinte, 80));
        }
        Ui.ecusson(g, manque ? Pictogrammes.COEUR : Pictogrammes.COUPE, x + 8, by + 7, 24, teinte);
        if (manque) {
            Ui.texte(g, font, Ui.ellipsis(font, tr("gui.saison.coeur_non"), Ui.BOLD, max), Ui.BOLD, cx, by + 13, Ui.AMBRE);
            Ui.texte(g, font, Ui.ellipsis(font, tr("gui.saison.note"), Ui.SMALL, max), Ui.SMALL, cx, by + 26, Ui.TEXT);
            return;
        }
        String etat = sa == null ? tr("gui.saison.chargement") : !sa.active() ? tr("gui.saison.arretee") : !classe ? tr("gui.saison.non_classe")
                : tr("gui.saison.etat", rang(sa.mesRangs()[3]), Ui.nombre(SaisonLigne.entiers(sa.mesPoints()[0] + sa.mesPoints()[1] + sa.mesPoints()[2])));
        Ui.caps(g, font, tr("gui.saison.votre_clan"), cx, by + 12, Ui.MUTED, 0.8f, -1);
        Ui.texte(g, font, Ui.ellipsis(font, etat, Ui.BOLD, max), Ui.BOLD, cx, by + 25, Ui.TEXT);
        if (sa == null || !sa.active()) return;
        float w = Ui.texte(g, font, Ui.tr(Ui.SMALL, "gui.saison.coeur_ok"), Ui.SMALL, x + GAUCHE - 10, by + 12, Ui.argb(Ui.OK, 255), 1);
        Pictogrammes.dessiner(g, Pictogrammes.COEUR, x + GAUCHE - 10 - w - 13, by + 7, 10, Ui.argb(Ui.OK, 255));
    }

    /** A droite : « Gagner des points » et ses trois categories. */
    private void droite(GuiGraphics g, Packets.SaisonS2C sa, int mouseX, int mouseY) {
        Ui.carte(g, rx, y - 2, rw, h + 2, false);
        Ui.texte(g, font, Ui.ellipsis(font, tr("gui.saison.gagner"), Ui.BOLD, rw - 20), Ui.BOLD, rx + 10, y + 10, Ui.TEXT);
        int px = rx + 10;
        for (int i = 0; i < 3; i++) {
            String nom = tr(CATEGORIES[i]);
            int pw = puce(nom);
            boolean actif = i == categorie, survol = !actif && dans(mouseX, mouseY, px, y + PUCES_Y, pw, PUCE_H);
            puce(g, nom, px, y + PUCES_Y, pw, COULEURS[i], actif, survol);
            px += pw + 5;
        }
        Ui.hairline(g, rx + 8, rx + rw - 8, y + 38, 0xFFFFFF, 26, false, false);
        if (lignes(sa).isEmpty()) {
            Ui.texte(g, font, Ui.tr(Ui.SMALL, "gui.saison.chargement"), Ui.SMALL, rx + rw / 2f, y + 64, Ui.argb(Ui.MUTED, 255), 0);
        }
    }

    /** Puces des categories (hauteur ; decalage dans l'onglet). */
    static final int PUCE_H = 14;
    private static final int PUCES_Y = 20;

    /** Puce de filtre, la meme dans les onglets Saison et Historique : pleine quand elle est choisie, eclairee au survol. */
    static void puce(GuiGraphics g, String nom, int px, int py, int pw, int rgb, boolean actif, boolean survol) {
        Ui.soft(g, px, py, pw, PUCE_H, Ui.argb(rgb, actif ? 84 : survol ? 40 : 14));
        Ui.softOutline(g, px + 1, py + 1, pw - 2, PUCE_H - 2, Ui.argb(rgb, actif ? 230 : survol ? 150 : 70));
        Ui.caps(g, Minecraft.getInstance().font, nom, px + pw / 2f, py + PUCE_H / 2f, actif ? 0xFFFFFF : survol ? Ui.TEXT : Ui.MUTED, 0.8f, 0);
    }

    private int puce(String nom) {
        return (int) Math.ceil(Ui.spacedWidth(font, nom.toUpperCase(Locale.ROOT), Ui.SMALL, 0.8f)) + 12;
    }

    @Override
    public boolean mouseClicked(double mx, double my, int button) {
        int px = rx + 10;
        for (int i = 0; i < 3; i++) {
            int pw = puce(tr(CATEGORIES[i]));
            if (i != categorie && dans(mx, my, px, y + PUCES_Y, pw, PUCE_H)) {
                categorie = i;
                Ui.son(Sons.UI_CLIC, 0.5f);
                ecran.reconstruireOnglet();
                return true;
            }
            px += pw + 5;
        }
        return false;
    }

    /** Nombre mis en forme : entier avec separateur de milliers, sinon deux decimales au plus (virgule hors anglais). */
    static String nombre(double v) {
        if (Math.abs(v - Math.rint(v)) < 1e-6) return Ui.nombre(Math.round(v));
        String s = String.format(Locale.ROOT, "%.2f", v).replaceAll("0+$", "").replaceAll("\\.$", "");
        String code = Minecraft.getInstance().getLanguageManager().getSelected();
        return code != null && code.startsWith("en") ? s : s.replace('.', ',');
    }

    /**
     * Place en toutes lettres courtes (11/11) : 1er, 2e (francais) ; 1st, 2nd, 3rd, 11th, 21st (anglais) ; 1-е (russe). Le
     * suffixe vient des fichiers de langue (gui.saison.rang.*), le choix de la forme suit la regle anglaise (la seule qui
     * distingue 1, 2, 3 et 11 a 13) ; le francais n'a que « premier » et « autre ».
     */
    public static String rang(int n) {
        int unite = n % 10, centaine = n % 100;
        String forme = n == 1 ? "premier" : centaine >= 11 && centaine <= 13 ? "autre"
                : unite == 1 ? "un" : unite == 2 ? "deux" : unite == 3 ? "trois" : "autre";
        return tr("gui.saison.rang." + forme, n);
    }

    /** « Place : 2e sur 7 clans » (ou « seul clan classe »). */
    private static String place(Packets.SaisonS2C sa, int place) {
        int n = Math.max(sa.clans(), place);
        return n <= 1 ? tr("gui.saison.infobulle.place_seul", rang(place)) : tr("gui.saison.infobulle.place", rang(place), n);
    }

    /** Infobulle d'une case de categorie : nom de la categorie, points exacts, place dans la categorie. */
    private static List<Component> infobulleCategorie(Packets.SaisonS2C sa, SaisonLigne c, int categorie) {
        int couleur = COULEURS[categorie];
        List<Component> l = new ArrayList<>(3);
        l.add(Ui.lit(tr(CATEGORIES[categorie]), Ui.BOLD).withStyle(st -> st.withColor(couleur)));
        l.add(Ui.lit(tr("gui.saison.infobulle.points", nombre(c.centiemes(categorie) / (double) SaisonLigne.CENTIEMES)), Ui.FONT));
        l.add(Ui.lit(place(sa, c.place(categorie)), Ui.FONT));
        return l;
    }

    /** Infobulle de la colonne « Gen. » : place au general, puis comment elle se calcule (somme des 3 places). */
    private static List<Component> infobulleGeneral(Packets.SaisonS2C sa, SaisonLigne c) {
        int n = Math.max(sa.clans(), c.rang());
        String titre = n <= 1 ? tr("gui.saison.infobulle.general_seul", rang(c.rang()))
                : tr("gui.saison.infobulle.general", rang(c.rang()), n);
        List<Component> l = new ArrayList<>(3);
        l.add(Ui.lit(titre, Ui.BOLD));
        l.add(Ui.lit(tr("gui.saison.infobulle.general_regle"), Ui.FONT));
        l.add(Ui.lit(tr("gui.saison.infobulle.general_calcul", c.rPve(), c.rPvp(), c.rEvents(), c.sommePlaces()), Ui.FONT)
                .withStyle(st -> st.withColor(Ui.MUTED)));
        return l;
    }

    // ------------------------------------------------------------------ listes
    private final class Classement extends HzScroll {
        Classement(int x, int y, int w, int h) {
            super(x, y, w, h);
        }

        @Override
        protected void renderContent(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
            Packets.SaisonS2C sa = ClientClans.saison();
            if (sa == null) return;
            List<SaisonLigne> l = sa.top();
            int premiere = Math.max(0, getScroll() / LIGNE), derniere = Math.min(l.size(), (getScroll() + getHeight()) / LIGNE + 1);
            int wl = getWidth() - 4;
            List<Component> info = null;
            for (int i = premiere; i < derniere; i++) {
                SaisonLigne c = l.get(i);
                int ly = getY() + i * LIGNE;
                float cy = ly + LIGNE / 2f;
                boolean moi = c.id().equals(s.id());
                if (moi) {
                    Ui.soft(g, getX(), ly, wl, LIGNE, Ui.argb(accent, 40));
                    g.fill(getX(), ly + 1, getX() + 2, ly + LIGNE - 1, Ui.argb(accent, 255));
                } else if (dans(mouseX, mouseY, getX(), ly, wl, LIGNE)) {
                    Ui.soft(g, getX(), ly, wl, LIGNE, Ui.argb(0xFFFFFF, 14));
                }
                String rangC = String.valueOf(c.rang());
                if (c.rang() >= 1 && c.rang() <= 3) {
                    Formes.disque(Formes.tampon(g), g.pose().last().pose(), getX() + 11, cy, 6.2f, Ui.argb(PODIUM[c.rang() - 1], 255), Formes.pixel());
                    g.flush();
                    Ui.texte(g, font, Ui.lit(rangC, Ui.SMALL_GRAS), Ui.SMALL_GRAS, getX() + 11, cy, Ui.argb(0x14161C, 255), 0);
                } else {
                    Ui.texte(g, font, Ui.lit(rangC, Ui.SMALL_GRAS), Ui.SMALL_GRAS, getX() + 11, cy, Ui.argb(Ui.MUTED, 255), 0);
                }
                BannerArt.draw(g, c.banniere(), getX() + 21, ly + 3, 8, 12);
                // le nom et le tag s'arretent avant la case des points PVE (« 99 999 » au plus, environ 36 de large)
                Component tag = Ui.lit("[" + c.tag() + "]", Ui.SMALL);
                int place = R_PVE - 36 - 6 - 34;
                float nw = Ui.texte(g, font, Ui.ellipsis(font, c.nom(), Ui.BOLD, place - font.width(tag) - 4), Ui.BOLD, getX() + 34, cy, Ui.TEXT);
                Ui.texte(g, font, tag, Ui.SMALL, getX() + 34 + nw + 4, cy, Ui.argb(Ui.MUTED, 255), -1);
                boolean survolLigne = mouseY >= ly && mouseY < ly + LIGNE;
                for (int k = 0; k < 3; k++) {
                    int xr = getX() + R_CATEGORIES[k];
                    // case survolee : leger fond de la couleur de la categorie, infobulle (points exacts, place)
                    if (survolLigne && mouseX >= xr - CASE + 2 && mouseX < xr + 2) {
                        Ui.soft(g, xr - CASE + 2, ly + 1, CASE, LIGNE - 2, Ui.argb(COULEURS[k], 22));
                        info = infobulleCategorie(sa, c, k);
                    }
                    Ui.texte(g, font, Ui.lit(Ui.nombre(SaisonLigne.entiers(c.centiemes(k))), Ui.FONT), Ui.FONT, xr, cy, Ui.argb(Ui.TEXT, 255), 1);
                }
                int gx = getX() + R_EV + 2;
                if (survolLigne && mouseX >= gx && mouseX < getX() + wl + 2) {
                    Ui.soft(g, gx, ly + 1, getX() + wl + 2 - gx, LIGNE - 2, Ui.argb(0xFFFFFF, 14));
                    info = infobulleGeneral(sa, c);
                }
                Ui.texte(g, font, Ui.lit(rang(c.rang()), Ui.BOLD), Ui.BOLD, getX() + wl, cy, Ui.argb(c.rang() >= 1 && c.rang() <= 3 ? PODIUM[c.rang() - 1] : Ui.TEXT, 255), 1);
                if (i < l.size() - 1) Ui.hairline(g, getX(), getX() + wl, ly + LIGNE - 1, 0xFFFFFF, 14, false, true);
            }
            if (info != null) ecran.infobulle(info);
        }
    }

    /** Texte entier d'une condition coupee, sur plusieurs lignes. */
    private List<Component> bulle(String texte) {
        List<Component> l = new ArrayList<>(3);
        for (net.minecraft.network.chat.FormattedText t : font.getSplitter().splitLines(Ui.lit(texte, Ui.FONT), 190, net.minecraft.network.chat.Style.EMPTY)) {
            l.add(Ui.lit(t.getString(), Ui.FONT));
        }
        return l;
    }

    private final class Bareme extends HzScroll {
        Bareme(int x, int y, int w, int h) {
            super(x, y, w, h);
        }

        @Override
        protected void renderContent(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
            List<LigneBareme> l = lignes(ClientClans.saison());
            int premiere = Math.max(0, getScroll() / ENTREE), derniere = Math.min(l.size(), (getScroll() + getHeight()) / ENTREE + 1);
            int wl = getWidth() - 5;
            for (int i = premiere; i < derniere; i++) {
                LigneBareme b = l.get(i);
                int ly = getY() + i * ENTREE;
                Object[] v = new Object[b.valeurs().length];
                for (int k = 0; k < v.length; k++) v[k] = nombre(b.valeurs()[k]);
                Component pts = Ui.tr(Ui.BOLD, "gui.saison.pts." + b.forme(), v);
                boolean deux = !b.condition().isEmpty();
                float c1 = ly + (deux ? 7.5f : ENTREE / 2f);
                float pw = Ui.texte(g, font, pts, Ui.BOLD, getX() + wl, c1, Ui.argb(COULEURS[Math.max(0, Math.min(2, b.categorie()))], 255), 1);
                Ui.texte(g, font, Ui.ellipsis(font, tr("gui.saison.l." + b.cle()), Ui.FONT, wl - (int) Math.ceil(pw) - 6), Ui.FONT, getX(), c1, Ui.TEXT);
                if (deux) {
                    String entiere = tr("gui.saison.c." + b.condition(), (Object[]) b.args()), cond = Ui.ellipsis(font, entiere, Ui.SMALL, wl);
                    if (!cond.equals(entiere) && dans(mouseX, mouseY, getX(), ly, wl, ENTREE)) ecran.infobulle(bulle(entiere));
                    Ui.texte(g, font, cond, Ui.SMALL, getX(), ly + 18, Ui.MUTED);
                }
                if (i < l.size() - 1) Ui.hairline(g, getX(), getX() + wl, ly + ENTREE - 1, 0xFFFFFF, 14, false, false);
            }
        }
    }
}
