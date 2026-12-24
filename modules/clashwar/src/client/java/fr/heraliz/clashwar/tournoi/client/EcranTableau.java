package fr.heraliz.clashwar.tournoi.client;

import fr.heraliz.clashwar.client.kit.TexteNet;
import fr.heraliz.clashwar.tournoi.net.VueTableau;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.Echelle;
import fr.heraliz.noyau.client.kit.HzButton;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import fr.heraliz.noyau.client.kit.SonsUi;
import fr.heraliz.noyau.client.kit.Ui;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;

/**
 * Écran {@code /clashwar tableau}, mis à jour en direct. Pendant un tournoi : les rencontres à leur vraie taille
 * ({@link PlanTableau}) ; survol d'une équipe = son parcours et une infobulle (clan, joueurs), clic sur un match en direct =
 * le regarder ({@code /clashwar regarder <tour> <match>}, revalidé par le serveur). Entre deux tournois : un petit panneau
 * avec la prochaine date ou les inscriptions (bouton « Inscrire le clan » = taper {@code /clashwar}) et le dernier champion.
 * <p>23/12 : avant, l'image du mur réduite dans deux cadres (textes de 5 unités, grand vide entre deux tournois).
 */
public class EcranTableau extends Screen {
    private static final int LARGEUR_ACCUEIL = 340, ENTETE = 44;

    private int px, py, pw, ph;
    private boolean ouvert, rencontres;
    private int version = Integer.MIN_VALUE;
    // tournoi
    private PlanTableau plan;
    private PeintreTableau.Etat etat;
    private final List<List<Component>> infos = new ArrayList<>();
    private final Anim.Horloge horloge = new Anim.Horloge();
    private PlanTableau.Zone survolee;
    private float eclat;
    // accueil
    private int yGrand, yBouton, yChampion;
    private String sousTitre = "", etiquette = "";
    private TexteNet grand, ligne, clan, tag, joueurs;
    private String champion = "";

    public EcranTableau() {
        super(Component.translatable("clashwar.ecran.tableau"));
    }

    // ================================================================== mise en page
    @Override
    protected void init() {
        VueTableau v = CwClient.vue();
        rencontres = PeintreTableau.rencontres(v);
        if (rencontres) {
            Echelle.forcer(this);
            pw = Math.min(620, width - 16);
            ph = hauteurTournoi(v);
        } else {
            int h = poserAccueil(v);
            Echelle.forcer(this, LARGEUR_ACCUEIL, h);
            pw = LARGEUR_ACCUEIL;
            ph = h;
        }
        px = (width - pw) / 2;
        py = (height - ph) / 2;
        preparer(v);
        if (!rencontres && v.etat() == VueTableau.Etat.INSCRIPTION) {
            addRenderableWidget(new HzButton(px + pw / 2 - 80, py + yBouton, 160, 20, Component.translatable("clashwar.inscription.inscrire"), Ui.OR, () -> {
                if (minecraft != null && minecraft.player != null) minecraft.player.connection.sendCommand("clashwar");
            }).look(HzButton.Look.PRIMARY));
        }
        if (!ouvert) {
            ouvert = true;
            SonsUi.ouvrir(0.6f);
        }
    }

    private int hauteurTournoi(VueTableau v) {
        return ENTETE + 8 + PlanTableau.hauteur(v, Math.min(340, height - 10) - ENTETE - 8 - 14) + 14;
    }

    /** Hauteurs du panneau d'accueil (depuis le haut du panneau) ; rend la hauteur totale. */
    private int poserAccueil(VueTableau v) {
        yGrand = ENTETE + 74;
        int y = yGrand + (PeintreTableau.accueil(v).ligne().isEmpty() ? 14 : 31);
        if (v.etat() == VueTableau.Etat.INSCRIPTION) {
            yBouton = y;
            y += 32;
        }
        yChampion = y;
        return y + (v.champion() != null ? 64 + 16 : 6);
    }

    /** Textes et rencontres de la vue (à chaque changement seulement). */
    private void preparer(VueTableau v) {
        version = CwClient.version();
        sousTitre = PeintreTableau.sousTitre(v, "ClashWar");
        infos.clear();
        for (VueTableau.Equipe e : v.equipes()) {
            List<Component> l = new ArrayList<>();
            l.add(Ui.lit(e.libelle() + "  " + e.nomClan(), Ui.BOLD).withStyle(s -> s.withColor(e.couleur())));
            for (String j : e.joueurs()) l.add(Ui.lit(j, Ui.FONT));
            if (e.eliminee()) l.add(Ui.lit(PeintreTableau.tr("clashwar.ecran.eliminee"), Ui.SMALL).withStyle(s -> s.withColor(Ui.DANGER)));
            infos.add(l);
        }
        survolee = null;
        if (rencontres) {
            etat = PeintreTableau.etat(v);
            plan = new PlanTableau(v, minecraft != null && minecraft.player != null ? minecraft.player.getUUID() : null, px + 16, py + ENTETE + 8, pw - 32,
                    ph - ENTETE - 8 - 14);
            return;
        }
        plan = null;
        PeintreTableau.Accueil a = PeintreTableau.accueil(v);
        etiquette = a.titre();
        grand = PeintreTableau.gras(19, a.grand());
        ligne = TexteNet.ui(Ui.FONT, 11).texte(a.ligne());
        VueTableau.Equipe c = v.champion();
        if (c == null) return;
        champion = PeintreTableau.tr("clashwar.mur.dernier_champion", v.championEdition());
        clan = TexteNet.ui(PeintreTableau.police(14), 14).texte(c.nomClan(), pw - 150);
        tag = TexteNet.ui(Ui.FONT, 11).texte(c.libelle());
        joueurs = TexteNet.ui(Ui.SMALL, 9).texte(String.join(" · ", c.joueurs()), pw - 32 - 66);
    }

    @Override
    public void tick() {
        if (version == CwClient.version()) return;
        VueTableau v = CwClient.vue();
        // d'un mode à l'autre, accueil dont les phrases ont changé, finale jouée : le panneau change de taille
        if (!rencontres || !PeintreTableau.rencontres(v) || hauteurTournoi(v) != ph) rebuildWidgets();
        else preparer(v);
    }

    // ================================================================== dessin
    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        Ui.fond(g, width, height);
        Ui.glass(g, px, py, pw, ph);
        Ui.titre(g, font, title.getString(), px + 16, py + 9);
        Ui.spaced(g, font, sousTitre, Ui.SMALL, px + 16, py + 28, Ui.argb(Ui.MUTED, 255), 0.8f);
        int cx = px + pw - 22, cy = py + 8;
        Ui.croix(g, font, cx, cy, Ui.surCroix(mx, my, cx, cy));
        Ui.hairline(g, px + 16, px + pw - 16, py + ENTETE - 1, 0xFFFFFF, 40, false, true);
        if (plan != null) tableau(g, mx, my);
        else accueil(g);
        super.render(g, mx, my, pt);
    }

    private void tableau(GuiGraphics g, int mx, int my) {
        PeintreTableau.etiquette(g, font, etat, px + pw - 30, py + 8, 14);
        plan.dessiner(g, (float) minecraft.getWindow().getGuiScale());
        // survol : tout le parcours de l'équipe s'éclaire en douceur
        PlanTableau.Zone z = plan.zone(mx, my);
        float dt = horloge.dt();
        if (z != null && (survolee == null || survolee.equipe() != z.equipe())) eclat = 0;
        if (z != null) survolee = z;
        eclat = Anim.lisser(eclat, z != null ? 1 : 0, dt, 18f);
        if (survolee != null && eclat > 0.02f) plan.eclairer(g, survolee, eclat);
        // vue reçue depuis le dernier tick (tournoi annulé : plus d'équipes) : le plan est encore celui d'avant, pas d'infobulle
        List<VueTableau.Equipe> equipes = CwClient.vue().equipes();
        if (z == null || z.equipe() >= infos.size() || z.equipe() >= equipes.size()) return;
        List<Component> l = infos.get(z.equipe());
        if (z.direct()) {
            l = new ArrayList<>(l);
            l.add(Ui.lit(PeintreTableau.tr("clashwar.ecran.regarder"), Ui.SMALL).withStyle(s -> s.withColor(Ui.DANGER)));
        }
        Ui.tooltip(g, font, l, mx, my, equipes.get(z.equipe()).couleur());
    }

    private void accueil(GuiGraphics g) {
        float cx = px + pw / 2f;
        Pictogrammes.dessiner(g, Pictogrammes.COUPE, cx - 17, py + ENTETE + 11, 34, Ui.argb(Ui.OR, 255));
        Ui.spacedCentered(g, font, etiquette, Ui.SMALL, cx, py + yGrand - 21, Ui.argb(Ui.MUTED, 255), 0.8f);
        grand.ajouter(g, cx, py + yGrand, 0xFFFFFFFF, TexteNet.CENTRE, false);
        ligne.ajouter(g, cx, py + yGrand + 17, Ui.argb(Ui.MUTED, 255), TexteNet.CENTRE, false);
        g.flush();
        VueTableau.Equipe c = CwClient.vue().champion();
        if (c == null || clan == null) return;
        int x = px + 16, y = py + yChampion, w = pw - 32;
        Ui.soft(g, x, y, w, 64, Ui.argb(c.couleur(), 20));
        Ui.softOutline(g, x + 1, y + 1, w - 2, 62, Ui.argb(Ui.OR, 100));
        PeintreTableau.banniere(g, c.banniere(), x + 12, y + 8, 32, 48, (float) minecraft.getWindow().getGuiScale());
        Ui.spaced(g, font, champion, Ui.SMALL, x + 56, y + 11, Ui.argb(Ui.OR, 255), 0.6f);
        clan.ajouter(g, x + 56, y + 32, Ui.argb(c.couleur(), 255), TexteNet.GAUCHE, false);
        tag.ajouter(g, x + 56 + clan.largeur() + 6, y + 32, Ui.argb(Ui.TEXT, 255), TexteNet.GAUCHE, false);
        joueurs.ajouter(g, x + 56, y + 48, Ui.argb(Ui.MUTED, 255), TexteNet.GAUCHE, false);
        g.flush();
    }

    // ================================================================== souris
    @Override
    public boolean mouseClicked(double mx, double my, int bouton) {
        if (bouton == 0 && Ui.surCroix(mx, my, px + pw - 22, py + 8)) {
            SonsUi.clic(0.5f);
            onClose();
            return true;
        }
        PlanTableau.Zone z = bouton == 0 && plan != null ? plan.zone(mx, my) : null;
        if (z != null && z.direct() && minecraft != null && minecraft.player != null) {
            SonsUi.clic(0.6f);
            minecraft.player.connection.sendCommand("clashwar regarder " + z.tour() + " " + z.index());
            onClose();
            return true;
        }
        return super.mouseClicked(mx, my, bouton);
    }

    @Override
    public void renderBackground(GuiGraphics g) {
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void removed() {
        Echelle.restaurer();
        SonsUi.fermer(0.5f);
        super.removed();
    }
}
