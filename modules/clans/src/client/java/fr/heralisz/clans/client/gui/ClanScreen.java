package fr.heralisz.clans.client.gui;

import fr.heralisz.clans.client.ClansClient;
import fr.heralisz.clans.client.ClansKeys;
import fr.heralisz.clans.client.ClientClans;
import fr.heralisz.clans.client.gui.kit.BannerArt;
import fr.heralisz.clans.client.gui.kit.Echelle;
import fr.heralisz.clans.client.gui.kit.HzArea;
import fr.heralisz.clans.client.gui.kit.HzButton;
import fr.heralisz.clans.client.gui.kit.HzField;
import fr.heralisz.clans.client.gui.kit.Hote;
import fr.heralisz.clans.client.gui.kit.HzScroll;
import fr.heralisz.clans.client.gui.kit.Ui;
import fr.heralisz.clans.client.gui.tabs.ApercuTab;
import fr.heralisz.clans.client.gui.tabs.BanqueTab;
import fr.heralisz.clans.client.gui.tabs.HistoriqueTab;
import fr.heralisz.clans.client.gui.tabs.SaisonTab;
import fr.heralisz.clans.client.gui.tabs.MembresTab;
import fr.heralisz.clans.client.gui.tabs.ParametresTab;
import fr.heralisz.clans.client.gui.tabs.PermissionsTab;
import fr.heralisz.clans.client.gui.tabs.NiveauTab;
import fr.heralisz.clans.client.gui.tabs.QuetesTab;
import fr.heralisz.clans.client.gui.tabs.Tab;
import fr.heralisz.clans.model.ClanSnapshot;
import fr.heralisz.clans.model.InvitationVue;
import fr.heralisz.clans.network.ClansNet;
import fr.heralisz.clans.network.Packets;
import fr.heralisz.clans.registry.Sons;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Jauge;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import net.minecraft.Util;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import org.lwjgl.glfw.GLFW;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Ecran principal du clan (echelle forcee, canevas 640 x 360, panneau min(560, l-32) x min(320, h-24)) : en-tete
 * (banniere, nom, tag, niveau, barre d'XP, en ligne, place de la saison, croix), barre d'onglets APERCU · MEMBRES · BANQUE ·
 * QUETES · NIVEAU · SAISON · HISTORIQUE (11/11) · PERMISSIONS (chef) · PARAMETRES, contenu avec marge 16. Sans clan :
 * invitations en attente (cartes dans une liste defilante, 4 visibles, ACCEPTER / REFUSER) ou « Vous n'avez pas de clan » +
 * FONDER UN CLAN.
 * <p>23/12 (« plus propres, belles, smooth, comprehensibles ») : trait de l'onglet qui glisse, contenu qui apparait en fondu,
 * barre d'XP qui se remplit, point dore sur NIVEAU quand une amelioration peut etre achetee tout de suite, point ambre sur
 * SAISON quand le coeur du clan n'est pas pose (aucun point de saison sans lui).
 * <p>Se reconstruit seulement quand l'etat qu'il affiche change ({@link ClientClans#versionSnapshot()}, invitations
 * sans clan, classement sur cet onglet) ; les tags et la barre de zone ne le touchent pas. Une reconstruction garde le
 * champ focalise, le defilement des listes et les brouillons.
 */
public class ClanScreen extends Screen implements Hote {
    /** Onglets de l'ecran (ordre de la barre). */
    public enum Onglet {
        APERCU, MEMBRES, BANQUE, QUETES, NIVEAU, SAISON, HISTORIQUE, PERMISSIONS, PARAMETRES;

        public String libelle() {
            return "gui.onglet." + name().toLowerCase(Locale.ROOT);
        }
    }

    private static final int ENTETE = 44, ONGLETS = 18;
    /** Ecran sans clan : en-tete (titre + section), hauteur d'une carte d'invitation, pied (FONDER + cout). */
    private static final int SANS_CLAN_ENTETE = 58, INVITATION_H = 46, SANS_CLAN_PIED = 46, INVITATIONS_VISIBLES = 4;
    /** Fondu du contenu quand on change d'onglet (ms) ; il n'attend jamais : les clics passent tout de suite. */
    private static final int FONDU_MS = 120;
    private Onglet onglet;
    private int px, py, pw, ph;
    private int vSnapshot = -1, vInvitations = -1, vClassement = -1;
    @Nullable
    private Tab tab;
    private final List<AbstractWidget> tickables = new ArrayList<>();
    private final int[] ongletX = new int[Onglet.values().length], ongletW = new int[Onglet.values().length];
    private final Map<String, String> brouillons = new HashMap<>();
    @Nullable
    private List<Component> infobulle;
    private long ouvertLe = System.currentTimeMillis();
    /** Dernier changement d'onglet (0 : aucun), trait de l'onglet actif (x, largeur) et survol de chaque onglet, en temps reel. */
    private long changeLe;
    private float traitX, traitW = -1;
    private final float[] survols = new float[Onglet.values().length];
    private final Anim.Horloge horloge = new Anim.Horloge();
    /** Jauges animees, gardees quand un nouvel etat reconstruit l'onglet (sinon elles repartiraient de zero). */
    private final Map<String, Jauge> jauges = new HashMap<>();
    private final Jauge jaugeXp = new Jauge();
    /** Zone cliquable de la ligne de saison dans l'en-tete (menent a l'onglet Saison). */
    private int saisonX, saisonW;

    public ClanScreen() {
        this(Onglet.APERCU);
    }

    public ClanScreen(Onglet onglet) {
        super(Component.translatable("gui.titre"));
        this.onglet = onglet;
    }

    /** Change d'onglet (barre d'onglets, banc d'essai) : brouillons et defilements oublies. */
    public void onglet(Onglet o) {
        if (o == Onglet.PERMISSIONS) {
            ClanSnapshot s = ClientClans.snapshot();
            if (s != null && !voitPermissions(s)) return;
        }
        if (o != onglet) changeLe = Util.getMillis();
        this.onglet = o;
        brouillons.clear();
        jauges.clear();
        super.rebuildWidgets();
    }

    /** Jauge animee de l'onglet affiche, une par cle : elle survit aux nouveaux etats envoyes par le serveur. */
    public Jauge jauge(String cle) {
        return jauges.computeIfAbsent(cle, k -> new Jauge());
    }

    public Onglet onglet() {
        return onglet;
    }

    /** L'onglet affiche (null sans clan). */
    @Nullable
    public Tab tab() {
        return tab;
    }

    /** L'onglet Permissions est pour le chef et pour ceux qui peuvent GERER_PERMISSIONS (reglages par joueur). */
    public static boolean voitPermissions(ClanSnapshot s) {
        return s.jeSuisChef() || s.jePeux(fr.heralisz.clans.model.Perm.GERER_PERMISSIONS);
    }

    /** Reconstruit l'onglet courant de zero (changement de mode d'un onglet : defilements oublies). */
    public void reconstruireOnglet() {
        super.rebuildWidgets();
    }

    /** Ajoute un widget d'onglet (les champs sont tickes pour le curseur). */
    @Override
    public <T extends AbstractWidget> T ajouter(T w) {
        addRenderableWidget(w);
        if (w instanceof HzField || w instanceof HzArea) tickables.add(w);
        return w;
    }

    /** Brouillon conserve entre deux reconstructions (le snapshot arrive pendant la saisie). */
    public String brouillon(String cle, String defaut) {
        String v = brouillons.get(cle);
        return v == null ? defaut : v;
    }

    public void garderBrouillon(String cle, @Nullable String valeur) {
        if (valeur == null) brouillons.remove(cle);
        else brouillons.put(cle, valeur);
    }

    /** Infobulle a dessiner a la fin de l'image (posee par un onglet pendant son rendu). */
    @Override
    public void infobulle(List<Component> lignes) {
        infobulle = lignes;
    }

    // ------------------------------------------------------------------ construction
    @Override
    protected void init() {
        Echelle.forcer(this);
        tickables.clear();
        ClanSnapshot s = ClientClans.snapshot();
        List<InvitationVue> inv = ClientClans.invitations();
        if (s != null) {
            pw = Math.min(560, width - 32);
            ph = Math.min(320, height - 24);
        } else if (inv.isEmpty()) {                                    // « vous n'avez pas de clan » (18/11 : sans sous-titre)
            pw = Math.min(320, width - 32);
            ph = Math.min(156, height - 24);
        } else {                                                       // invitations : hauteur selon leur nombre (4 au plus)
            pw = Math.min(560, width - 32);
            ph = Math.min(SANS_CLAN_ENTETE + Math.min(inv.size(), INVITATIONS_VISIBLES) * INVITATION_H + SANS_CLAN_PIED, height - 24);
        }
        px = (width - pw) / 2;
        py = (height - ph) / 2;
        vSnapshot = ClientClans.versionSnapshot();
        vInvitations = ClientClans.versionInvitations();
        vClassement = ClientClans.versionSaison();
        tab = null;
        if (s != null) {
            if (onglet == Onglet.PERMISSIONS && !voitPermissions(s)) onglet = Onglet.APERCU;
            // positions des onglets : repartis sur la largeur du contenu (12 a 26 entre deux)
            int somme = 0, nb = 0;
            for (Onglet o : Onglet.values()) {
                boolean cache = o == Onglet.PERMISSIONS && !voitPermissions(s);
                ongletW[o.ordinal()] = cache ? 0 : (int) Math.ceil(Ui.spacedWidth(font,
                        Component.translatable(o.libelle()).getString().toUpperCase(Locale.ROOT), Ui.SMALL, 1.0f));
                somme += ongletW[o.ordinal()];
                if (!cache) nb++;
            }
            int ecart = Math.max(12, Math.min(26, (pw - 2 * Ui.MARGE - somme) / Math.max(1, nb - 1))), ox = px + Ui.MARGE;
            for (Onglet o : Onglet.values()) {
                ongletX[o.ordinal()] = ox;
                if (ongletW[o.ordinal()] > 0) ox += ongletW[o.ordinal()] + ecart;
            }
            tab = switch (onglet) {
                case APERCU -> new ApercuTab();
                case MEMBRES -> new MembresTab();
                case BANQUE -> new BanqueTab();
                case QUETES -> new QuetesTab();
                case NIVEAU -> new NiveauTab();
                case SAISON -> new SaisonTab();
                case HISTORIQUE -> new HistoriqueTab();
                case PERMISSIONS -> new PermissionsTab();
                case PARAMETRES -> new ParametresTab();
            };
            int cy = py + ENTETE + ONGLETS + 10;
            tab.init(this, s, px + Ui.MARGE, cy, pw - 2 * Ui.MARGE, py + ph - 14 - cy);
        } else {
            construireSansClan(inv);
        }
    }

    private void construireSansClan(List<InvitationVue> inv) {
        int accent = Ui.accent();
        if (inv.isEmpty()) {
            addRenderableWidget(new HzButton(px + pw / 2 - 80, py + 102, 160, 22, Component.translatable("gui.fonder"), Ui.OR,
                    () -> ClansClient.ouvrir("creation")).look(HzButton.Look.PRIMARY));
        } else {
            ListeInvitations liste = new ListeInvitations(px + Ui.MARGE, py + SANS_CLAN_ENTETE, pw - 2 * Ui.MARGE,
                    ph - SANS_CLAN_ENTETE - SANS_CLAN_PIED, inv);
            liste.accent(accent);
            addRenderableWidget(liste);
            addRenderableWidget(new HzButton(px + Ui.MARGE, py + ph - 32, 130, 18, Component.translatable("gui.fonder"), Ui.OR,
                    () -> ClansClient.ouvrir("creation")));
        }
    }

    private void repondre(InvitationVue i, boolean accepte) {
        if (minecraft != null && minecraft.getConnection() != null) ClansNet.toServer(new Packets.ReponseInvitationC2S(i.clanId(), accepte));
        else fr.heralisz.clans.HeraliszClans.LOG.info("[clans] (hors ligne) reponse invitation {} : {}", i.tag(), accepte);
    }

    /**
     * Reconstruction sur un nouvel etat : le champ focalise, le defilement des listes (dans l'ordre des enfants) et les
     * brouillons survivent ; le focus restaure ne rearme pas « la premiere frappe remplace ».
     */
    @Override
    protected void rebuildWidgets() {
        int focus = tickables.indexOf(getFocused());
        List<Integer> defilements = new ArrayList<>();
        for (GuiEventListener c : children()) if (c instanceof HzScroll sc) defilements.add(sc.getScroll());
        super.rebuildWidgets();
        if (focus >= 0 && focus < tickables.size()) {
            AbstractWidget w = tickables.get(focus);
            setFocused(w);
            if (w instanceof HzField f) f.annulerRemplacement();
        }
        int k = 0;
        for (GuiEventListener c : children()) {
            if (c instanceof HzScroll sc && k < defilements.size()) sc.setScroll(defilements.get(k++));
        }
    }

    @Override
    public void tick() {
        boolean sansClan = ClientClans.snapshot() == null;
        if (ClientClans.versionSnapshot() != vSnapshot
                || (sansClan && ClientClans.versionInvitations() != vInvitations)
                || (!sansClan && onglet == Onglet.SAISON && ClientClans.versionSaison() != vClassement)) {
            rebuildWidgets();
        }
        for (AbstractWidget w : tickables) {
            if (w instanceof HzField f) f.tick();
            else if (w instanceof HzArea a) a.tick();
        }
        if (tab != null) tab.tick();
    }

    // ------------------------------------------------------------------ rendu
    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        infobulle = null;
        Ui.fond(g, width, height);
        Ui.glass(g, px, py, pw, ph);
        ClanSnapshot s = ClientClans.snapshot();
        if (s != null) {
            entete(g, s, mouseX, mouseY);
            barreOnglets(g, s, mouseX, mouseY);
            float fondu = Ui.fonduDebut(g, changeLe == 0 ? 1f : Anim.sortie(Anim.progression(changeLe, FONDU_MS)));
            if (tab != null) tab.render(g, mouseX, mouseY, partialTick);
            super.render(g, mouseX, mouseY, partialTick);
            Ui.fonduFin(g, fondu);
        } else {
            sansClan(g);
            super.render(g, mouseX, mouseY, partialTick);
        }
        Ui.croix(g, font, px + pw - 22, py + 8, Ui.surCroix(mouseX, mouseY, px + pw - 22, py + 8));
        if (infobulle != null) Ui.tooltip(g, font, infobulle, mouseX, mouseY, Ui.accent(), px + pw);
    }

    /**
     * En-tete : teinte legere de l'accent, banniere, nom et tag, niveau, jauge d'XP ; a droite, membres en ligne et place de la
     * saison (ou « Pas de coeur pose » en ambre), qui mene a l'onglet Saison.
     */
    private void entete(GuiGraphics g, ClanSnapshot s, int mouseX, int mouseY) {
        int accent = Ui.accent();
        var vc = Formes.tampon(g);
        var m = g.pose().last().pose();
        int fin = px + pw * 6 / 10;
        Formes.degradeH(vc, m, px, py + 1, fin, py + ENTETE, Ui.argb(accent, 40), Ui.argb(accent, 0));
        Formes.degradeH(vc, m, px, py, fin, py + 1, Ui.argb(accent, 230), Ui.argb(accent, 0));
        g.flush();
        BannerArt.draw(g, s.banniere(), px + Ui.MARGE, py + 6, 24, 32);
        // a droite, d'abord : le nom s'arrete avant
        int xd = px + pw - 32, enLigne = s.enLigne();
        float lw = Ui.texte(g, font, Ui.tr(Ui.SMALL, "gui.en_ligne", enLigne, s.membres().size()), Ui.SMALL, xd, py + 15, Ui.argb(Ui.TEXT, 255), 1);
        Ui.point(g, xd - (int) Math.ceil(lw) - 9, py + 12, enLigne > 0 ? Ui.OK : Ui.FAINT, 255);
        ligneSaison(g, xd, py + 31, mouseX, mouseY);
        int tx = px + Ui.MARGE + 34, max = xd - (int) Math.ceil(lw) - 20 - tx;
        String niv = Component.translatable("gui.niveau", s.niveau()).getString();
        int nivW = (int) Ui.spacedWidth(font, niv.toUpperCase(Locale.ROOT), Ui.SMALL, 0.6f) + 10;
        Component tag = Ui.lit("[" + s.tag() + "]", Ui.FONT);
        String nom = Ui.ellipsis(font, s.nom(), Ui.TITRE, max - nivW - font.width(tag) - 14);
        float nw = Ui.texte(g, font, nom, Ui.TITRE, tx, py + 15, Ui.TEXT);
        float tw = Ui.texte(g, font, tag, Ui.FONT, tx + nw + 6, py + 15.5f, Ui.argb(Ui.MUTED, 255), -1);
        Ui.chip(g, font, niv, Math.round(tx + nw + 6 + tw + 8), py + 10, accent);
        // jauge d'XP et chiffres sur la meme ligne
        float ratio = s.xpSuivant() <= 0 ? 1 : s.xp() / (float) s.xpSuivant();
        jaugeXp.dessiner(g, tx, py + 29, 170, 4, ratio, accent);
        String xp = s.xpSuivant() <= 0 ? Component.translatable("gui.niveau_max").getString()
                : Component.translatable("gui.entete.xp", Ui.nombre(s.xp()), Ui.nombre(s.xpSuivant())).getString();
        Ui.texte(g, font, xp, Ui.SMALL, tx + 178, py + 31, Ui.mix(Ui.MUTED, Ui.TEXT, 0.5f));
        Ui.hairline(g, px + 8, px + pw - 8, py + ENTETE, 0xFFFFFF, 40, true, true);
    }

    /** Place au classement de la saison, ou ce qui manque pour marquer des points ; rien hors saison. */
    private void ligneSaison(GuiGraphics g, int xd, int cy, int mouseX, int mouseY) {
        Packets.ArbreSaisonS2C a = ClientClans.arbre();
        saisonW = 0;
        // l'Apercu et la Saison la montrent deja en grand, juste dessous (28/12)
        if (a == null || !a.saison() || onglet == Onglet.APERCU || onglet == Onglet.SAISON) return;
        int place = a.rangs().length > 3 ? a.rangs()[3] : 0;
        String texte;
        int picto, rgb;
        if (!a.coeur()) {
            texte = Component.translatable("gui.saison.coeur_non").getString();
            picto = Pictogrammes.ALERTE;
            rgb = Ui.AMBRE;
        } else if (place <= 0) {
            texte = Component.translatable("gui.saison.non_classe").getString();
            picto = Pictogrammes.COUPE;
            rgb = Ui.MUTED;
        } else {
            texte = Component.translatable("gui.entete.saison", SaisonTab.rang(place)).getString();
            picto = Pictogrammes.COUPE;
            rgb = place <= 3 ? Ui.OR : Ui.TEXT;
        }
        boolean survol = onglet != Onglet.SAISON && surSaison(mouseX, mouseY);
        if (survol) rgb = Ui.mix(rgb, 0xFFFFFF, 0.5f);
        float w = Ui.texte(g, font, Ui.lit(texte, Ui.SMALL_GRAS), Ui.SMALL_GRAS, xd, cy, Ui.argb(rgb, 255), 1);
        Pictogrammes.dessiner(g, picto, xd - w - 14, cy - 5, 10, Ui.argb(rgb, 255));
        saisonX = (int) (xd - w - 16);
        saisonW = (int) Math.ceil(w) + 18;
    }

    private boolean surSaison(double mx, double my) {
        return saisonW > 0 && mx >= saisonX && mx < saisonX + saisonW && my >= py + 24 && my < py + 38;
    }

    private void barreOnglets(GuiGraphics g, ClanSnapshot s, int mouseX, int mouseY) {
        int accent = Ui.accent(), haut = py + ENTETE, cy = haut + 10, bas = haut + ONGLETS + 2;
        float dt = horloge.dt();
        Packets.ArbreSaisonS2C a = ClientClans.arbre();
        Ui.hairline(g, px + 8, px + pw - 8, bas, 0xFFFFFF, 30, true, true);
        for (Onglet o : Onglet.values()) {
            int i = o.ordinal();
            if (ongletW[i] == 0) continue;
            boolean actif = o == onglet;
            survols[i] = Anim.lisser(survols[i], actif || surOnglet(i, mouseX, mouseY) ? 1f : 0f, dt, 18f);
            Ui.caps(g, font, Component.translatable(o.libelle()).getString(), ongletX[i], cy, Ui.mix(Ui.MUTED, Ui.TEXT, survols[i]), 1.0f, -1);
            int point = o == Onglet.NIVEAU && NiveauTab.achatPossible(s, a) ? Ui.OR
                    : o == Onglet.SAISON && a != null && a.saison() && !a.coeur() ? Ui.AMBRE : 0;
            if (point != 0) {
                Formes.disque(Formes.tampon(g), g.pose().last().pose(), ongletX[i] + ongletW[i] + 4f, cy - 3f, 1.9f, Ui.argb(point, 255), Formes.pixel());
                g.flush();
            }
        }
        // trait de l'onglet actif : il glisse de l'ancien au nouveau (environ 150 ms)
        int i = onglet.ordinal();
        if (traitW < 0) {
            traitX = ongletX[i];
            traitW = ongletW[i];
        }
        traitX = Anim.lisser(traitX, ongletX[i], dt, 22f);
        traitW = Anim.lisser(traitW, ongletW[i], dt, 22f);
        Formes.rect(Formes.tampon(g), g.pose().last().pose(), Formes.caler(traitX - 2), bas - 1, Formes.caler(traitX + traitW + 2), bas + 1, Ui.argb(accent, 255));
        g.flush();
    }

    /** Souris sur l'onglet i (toute la hauteur de la barre). */
    private boolean surOnglet(int i, double mx, double my) {
        return ongletW[i] > 0 && mx >= ongletX[i] - 6 && mx < ongletX[i] + ongletW[i] + 6 && my >= py + ENTETE + 1 && my < py + ENTETE + ONGLETS + 4;
    }

    /** Cadre de l'ecran sans clan (les cartes d'invitation sont dessinees par {@link ListeInvitations}). */
    private void sansClan(GuiGraphics g) {
        Ui.titre(g, font, Component.translatable("gui.titre").getString(), px + Ui.MARGE, py + 9);
        Ui.hairline(g, px + 8, px + pw - 8, py + 28, 0xFFFFFF, 40, true, true);
        List<InvitationVue> inv = ClientClans.invitations();
        // cout, et ce que le joueur a quand on le sait : rouge s'il lui en manque
        long cout = coutCreation(), solde = ClanCreateScreen.soldePerso();
        Component prix = solde < 0 ? Component.translatable("gui.cout", Ui.jetons(cout, Ui.SMALL))
                : Component.translatable("gui.cout_vous_avez", Ui.jetons(cout, Ui.SMALL), Ui.jetons(solde, Ui.SMALL));
        int c = Ui.argb(solde >= 0 && solde < cout ? Ui.DANGER : Ui.MUTED, 255);
        if (inv.isEmpty()) {
            // 18/11 : « Vous n'avez pas de clan », FONDER UN CLAN et son coût, centrés sous l'en-tête (plus de phrase d'aide)
            Ui.ecusson(g, Pictogrammes.DRAPEAU, px + pw / 2 - 16, py + 40, 32, Ui.OR);
            Ui.texte(g, font, Ui.tr(Ui.BOLD, "gui.sans_clan"), Ui.BOLD, px + pw / 2f, py + 86, Ui.argb(Ui.TEXT, 255), 0);
            Ui.texte(g, font, Ui.in(prix, Ui.SMALL), Ui.SMALL, px + pw / 2f, py + 137, c, 0);
            return;
        }
        Ui.section(g, font, Component.translatable("gui.invitations", inv.size()).getString(), px + Ui.MARGE, py + 40, pw - 2 * Ui.MARGE);
        Ui.hairline(g, px + 8, px + pw - 8, py + ph - 42, 0xFFFFFF, 30, true, true);
        Ui.texte(g, font, Ui.in(prix, Ui.SMALL), Ui.SMALL, px + Ui.MARGE + 142, py + ph - 23, c, -1);
    }

    /** Prix de creation d'un clan regle par le serveur (recu avec l'etat du clan ; 1 750 tant que rien n'est recu). */
    private static long coutCreation() {
        return fr.heralisz.clans.ReglagesClans.coutCreation();
    }

    /**
     * Liste defilante des invitations : cartes (banniere, nom + tag colore, « invite par X · expire dans 3 min »,
     * n/max membres) et boutons ACCEPTER / REFUSER dessines ensemble en coordonnees de contenu, donc toujours alignes.
     */
    private final class ListeInvitations extends HzScroll {
        private final List<InvitationVue> inv;

        ListeInvitations(int x, int y, int w, int h, List<InvitationVue> inv) {
            super(x, y, w, h);
            this.inv = inv;
            int cy = y;
            for (InvitationVue i : inv) {
                int bx = x + w - 2 - 8 - 184;
                // accepter en vert, en grand ; refuser a cote, plus discret
                add(new HzButton(bx, cy + 11, 108, 20, Component.translatable("gui.action.accepter"), Ui.OK,
                        () -> repondre(i, true)).look(HzButton.Look.PRIMARY));
                add(new HzButton(bx + 114, cy + 11, 70, 20, Component.translatable("gui.action.refuser"), Ui.MUTED,
                        () -> repondre(i, false)).look(HzButton.Look.PILL));
                cy += INVITATION_H;
            }
            setContentHeight(inv.size() * INVITATION_H - 4);
        }

        @Override
        protected void renderContent(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
            long age = System.currentTimeMillis() - ClientClans.invitationsRecuesLe();
            int cw = getWidth() - 2, haut = getY() + getScroll(), bas = haut + getHeight();
            for (int k = 0; k < inv.size(); k++) {
                int y = getY() + k * INVITATION_H;
                if (y + 42 < haut || y > bas) continue;
                InvitationVue i = inv.get(k);
                Ui.carte(g, getX(), y, cw, 42, false);
                BannerArt.draw(g, i.banniere(), getX() + 8, y + 5, 24, 32);
                int tx = getX() + 42, max = cw - 42 - 200;
                Component tag = Ui.lit("[" + i.tag() + "]", Ui.FONT);
                float nw = Ui.texte(g, font, Ui.ellipsis(font, i.nom(), Ui.BOLD, max - font.width(tag) - 6), Ui.BOLD, tx, y + 10, Ui.TEXT);
                Ui.texte(g, font, tag, Ui.FONT, tx + nw + 6, y + 10, Ui.argb(Ui.vif(i.banniere()), 255), -1);
                long reste = Math.max(0, i.resteMs() - age);
                Ui.texte(g, font, Ui.ellipsis(font, Component.translatable("gui.invite_par", i.auteurNom(), Ui.duree(reste)).getString(), Ui.SMALL, max),
                        Ui.SMALL, tx, y + 22, Ui.MUTED);
                Ui.texte(g, font, Component.translatable("gui.invitation_membres", i.membres(), i.membresMax()).getString(), Ui.SMALL, tx, y + 33, Ui.MUTED);
            }
            super.renderContent(g, mouseX, mouseY, partialTick);
        }
    }

    // ------------------------------------------------------------------ evenements
    @Override
    public boolean mouseClicked(double mx, double my, int button) {
        ClanSnapshot s = ClientClans.snapshot();
        if (button == 0 && Ui.surCroix(mx, my, px + pw - 22, py + 8)) {
            onClose();
            return true;
        }
        if (s != null && button == 0) {
            for (Onglet o : Onglet.values()) {
                if (o == onglet || !surOnglet(o.ordinal(), mx, my)) continue;
                aller(o);
                return true;
            }
            if (onglet != Onglet.SAISON && surSaison(mx, my)) {
                aller(Onglet.SAISON);
                return true;
            }
            if (tab != null && tab.mouseClicked(mx, my, button)) {
                setFocused(null);
                return true;
            }
        }
        return super.mouseClicked(mx, my, button);
    }

    /** Change d'onglet avec le son du clic (barre d'onglets, raccourcis de l'apercu et de l'en-tete). */
    public void aller(Onglet o) {
        Ui.son(Sons.UI_CLIC, 0.5f);
        onglet(o);
    }

    /** Le relachement va a tous les enfants (pas seulement a celui sous la souris) : un maintien lache hors de sa liste s'annule. */
    @Override
    public boolean mouseReleased(double mx, double my, int button) {
        setDragging(false);
        boolean pris = false;
        for (GuiEventListener c : children()) pris |= c.mouseReleased(mx, my, button);
        return pris;
    }

    private boolean saisieEnCours() {
        GuiEventListener f = getFocused();
        if (f instanceof HzScroll sc) f = sc.getFocused();
        return (f instanceof HzField || f instanceof HzArea) && ((AbstractWidget) f).isFocused();
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        boolean saisie = saisieEnCours();
        if (key == GLFW.GLFW_KEY_ESCAPE) {
            if (saisie) {
                setFocused(null);
                return true;
            }
            onClose();
            return true;
        }
        if (!saisie && ClansKeys.OUVRIR.matches(key, scan) && System.currentTimeMillis() - ouvertLe > 300) {
            onClose();
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    @Override
    public void onClose() {
        Ui.son(Sons.UI_FERMER, 0.6f);
        super.onClose();
    }

    @Override
    public void removed() {
        Echelle.restaurer();
        super.removed();
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
