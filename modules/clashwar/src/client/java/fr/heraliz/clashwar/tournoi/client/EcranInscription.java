package fr.heraliz.clashwar.tournoi.client;

import fr.heraliz.clashwar.tournoi.net.CwPaquets;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.Echelle;
import fr.heraliz.noyau.client.kit.Hold;
import fr.heraliz.noyau.client.kit.HzButton;
import fr.heraliz.noyau.client.kit.Icons;
import fr.heraliz.noyau.client.kit.SonsUi;
import fr.heraliz.noyau.client.kit.Ui;
import fr.heraliz.clashwar.reseau.MatchsNet;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.PlayerFaceRenderer;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.multiplayer.PlayerInfo;
import net.minecraft.client.resources.DefaultPlayerSkin;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;

/**
 * Ecran INSCRIPTION du ClashWar (MATCHS_SPEC §2.2) : a gauche les membres connectes du clan (tete, nom, grade), a droite
 * les colonnes Equipe 1..N ; on glisse-depose un membre dans une equipe (ou hors d'une equipe pour l'en retirer), un
 * clic sur un membre libre le place dans la premiere equipe qui a de la place. Chaque equipe a 1 joueur au moins et
 * au plus la taille du format ; un joueur n'est que dans une equipe ; N &lt;= membres connectes. ENREGISTRER envoie la
 * repartition (le serveur revalide tout) ; RETIRER LE CLAN (maintenir) desinscrit. Sans la permission
 * CLASHWAR_INSCRIRE : lecture seule et « ME RETIRER » si l'on est inscrit.
 * <p>Brouillon garde a l'arrivee d'une mise a jour du serveur ; textes prepares aux changements (aucune allocation par
 * image hors survols).
 * <p>23/12 : titre et croix de la charte, panneau a la hauteur des equipes possibles, bouton dore, equipes completes en vert (tout prenait la
 * couleur du clan), survols en douceur, textes en retrait plus lisibles.
 */
public class EcranInscription extends Screen {
    private CwPaquets.InscriptionS2C donnees;
    private final List<List<UUID>> brouillon = new ArrayList<>();
    private List<List<UUID>> serveur = List.of();
    private final Map<UUID, Component> noms = new HashMap<>();
    private final Map<UUID, Component> grades = new HashMap<>();
    private final List<Component> titresEquipes = new ArrayList<>();
    private long finMs;
    private String message = "";
    private boolean messageErreur;
    private long messageMs;
    private long secondeAffichee = -1;
    private String compte = "";
    private String sousTitre = "";
    /** Textes prepares (changements seulement). */
    private String titreMembres = "", titreEquipes = "", piedLecture = "", piedAide = "", texteAucun = "", titreEcran = "";
    /** « Glisser un membre ici », coupe a la largeur d'une carte (refait a la mise en page). */
    private Component deposer = Component.empty();
    private final String nouvelle = PeintreTableau.tr("clashwar.inscription.nouvelle");
    private final List<Component> compteurs = new ArrayList<>();
    /** Etiquettes « É1 », « É2 »... de la liste des membres. */
    private final List<String> puces = new ArrayList<>();
    private Component pied = Component.empty();
    /** Texte et couleur du pied tels que demandes, et place libre avant les boutons du pied. */
    private String piedSource = "";
    private int piedCouleur = Ui.MUTED, piedMax = 200;
    /** Noms coupes a la largeur des cartes d'equipe (la croix de retrait reste libre). */
    private final Map<UUID, Component> nomsCartes = new HashMap<>();

    // geometrie
    private int px, py, pw, ph, lx, ly, lw, lh, ex, ey, ew, eh, carteL, carteH;
    private int defilement;
    // glisser-deposer
    @Nullable
    private UUID glisse;
    private int origine;
    private double appuiX, appuiY, sourisX, sourisY;
    private boolean glisserActif;

    private HzButton enregistrer;
    private Hold retirerClan, meRetirer;
    /** Survol de chaque membre et de chaque equipe, de 0 a 1, en temps reel. */
    private final Anim.Horloge horloge = new Anim.Horloge();
    private final float[] chaudMembres = new float[64], chaudCartes = new float[33];
    private float dt;

    public EcranInscription(CwPaquets.InscriptionS2C p) {
        // titre lu par le narrateur : avec son numero d'edition (sans lui, le texte brut "ClashWar #%s")
        super(Component.translatable("clashwar.inscription.titre", p.edition()));
        this.donnees = p;
        appliquer(p, true);
    }

    /** Mise a jour du serveur (brouillon garde s'il a ete modifie). */
    void recevoir(CwPaquets.InscriptionS2C p) {
        boolean modifie = !normaliser(brouillon).equals(serveur);
        this.donnees = p;
        appliquer(p, !modifie);
        if (minecraft != null) rebuildWidgets();
    }

    private void appliquer(CwPaquets.InscriptionS2C p, boolean prendreServeur) {
        finMs = Util.getMillis() + p.finDansMs();
        serveur = normaliser(p.equipes());
        noms.clear();
        grades.clear();
        for (CwPaquets.Membre m : p.membres()) {
            noms.put(m.uuid(), Ui.lit(m.nom(), Ui.FONT));
            grades.put(m.uuid(), Ui.tr(Ui.SMALL, m.grade()));
        }
        if (prendreServeur) {
            brouillon.clear();
            for (List<UUID> e : p.equipes()) brouillon.add(new ArrayList<>(e));
        } else {
            // membres partis : retires du brouillon
            for (List<UUID> e : brouillon) e.removeIf(u -> !noms.containsKey(u));
        }
        titresEquipes.clear();
        puces.clear();
        for (int i = 0; i < 32; i++) puces.add(PeintreTableau.tr("clashwar.inscription.puce", i + 1));
        for (int i = 0; i < 32; i++) titresEquipes.add(Ui.lit(PeintreTableau.tr("clashwar.inscription.equipe", i + 1).toUpperCase(Locale.ROOT), Ui.BOLD));
        sousTitre = PeintreTableau.tr("clashwar.inscription.sous_titre", "[" + p.tag() + "] " + p.nomClan(), p.format().toUpperCase(Locale.ROOT),
                p.clansInscrits(), p.equipesTotal());
        titreMembres = PeintreTableau.tr("clashwar.inscription.membres", p.membres().size());
        piedLecture = PeintreTableau.tr("clashwar.inscription.lecture_seule");
        piedAide = PeintreTableau.tr("clashwar.inscription.aide");
        texteAucun = PeintreTableau.tr("clashwar.inscription.aucun");
        titreEcran = PeintreTableau.tr("clashwar.inscription.titre", p.edition());
        compteurs.clear();
        for (int i = 0; i <= p.taille(); i++) compteurs.add(Ui.lit(i + "/" + p.taille(), Ui.SMALL));
        if (!p.message().isEmpty()) {
            message = traduire(p.message());
            messageErreur = p.erreur();
            messageMs = Util.getMillis();
        }
    }

    /**
     * Message du serveur : une cle, ou « cle␟argument␟… » (15/11 : noms des membres qui ne sont pas au spawn), traduit
     * avec ses arguments.
     */
    private static String traduire(String m) {
        int i = m.indexOf('\u001F');
        if (i < 0) return PeintreTableau.tr(m);
        return PeintreTableau.tr(m.substring(0, i), (Object[]) m.substring(i + 1).split("\u001F", -1));
    }

    private static List<List<UUID>> normaliser(List<List<UUID>> l) {
        List<List<UUID>> r = new ArrayList<>();
        for (List<UUID> e : l) if (!e.isEmpty()) r.add(List.copyOf(e));
        return r;
    }

    // ================================================================== mise en page
    @Override
    protected void init() {
        Echelle.forcer(this);
        pw = Math.min(600, width - 16);
        carteH = 24 + donnees.taille() * 17 + 4;
        // de quoi voir tous les membres et toutes les equipes completes, plus la carte « Nouvelle equipe »
        int membres = donnees.membres().size(), completes = (membres + donnees.taille() - 1) / Math.max(1, donnees.taille());
        int rangs = (Math.max(completes, brouillon.size()) + 1 + 2) / 3;
        ph = Math.min(Math.min(332, height - 10), 56 + 40 + Math.max(124, Math.max(14 + membres * 17, 14 + rangs * (carteH + 8))));
        px = (width - pw) / 2;
        py = (height - ph) / 2;
        lx = px + 16;
        ly = py + 56;
        lw = 168;
        lh = ph - 56 - 40;
        ex = px + 200;
        ey = py + 70;
        ew = pw - 216;
        eh = ph - 70 - 40;
        carteL = (ew - 16) / 3;
        int fy = py + ph - 30;
        if (donnees.peutModifier()) {
            enregistrer = addRenderableWidget(new HzButton(px + pw - 16 - 140, fy, 140, 18,
                    Component.translatable(serveur.isEmpty() ? "clashwar.inscription.inscrire" : "clashwar.inscription.enregistrer"), Ui.OR,
                    this::envoyer).look(HzButton.Look.PRIMARY));
            if (!serveur.isEmpty()) {
                retirerClan = addRenderableWidget(new Hold(px + pw - 16 - 140 - 8 - 130, fy, 130, 18,
                        Component.translatable("clashwar.inscription.retirer_clan"), 1200, () -> MatchsNet.versServeur(new CwPaquets.InscriptionC2S(List.of()))));
            } else {
                retirerClan = null;
            }
            meRetirer = null;
        } else {
            enregistrer = null;
            retirerClan = null;
            meRetirer = moiInscrit() ? addRenderableWidget(new Hold(px + pw - 16 - 130, fy, 130, 18,
                    Component.translatable("clashwar.inscription.me_retirer"), 1000, () -> MatchsNet.versServeur(new CwPaquets.RetraitC2S()))) : null;
        }
        // textes bornes : pied avant le premier bouton, « deposer » et noms dans la largeur d'une carte
        int bouton = px + pw - 16;
        if (enregistrer != null) bouton = Math.min(bouton, enregistrer.getX());
        if (retirerClan != null) bouton = Math.min(bouton, retirerClan.getX());
        if (meRetirer != null) bouton = Math.min(bouton, meRetirer.getX());
        piedMax = bouton - 8 - (px + 16);
        majPied();
        deposer = Ui.lit(Ui.ellipsis(font, PeintreTableau.tr("clashwar.inscription.deposer"), Ui.SMALL, carteL - 18), Ui.SMALL);
        nomsCartes.clear();
        for (CwPaquets.Membre m : donnees.membres()) nomsCartes.put(m.uuid(), Ui.lit(Ui.ellipsis(font, m.nom(), Ui.FONT, carteL - 45), Ui.FONT));
        majBoutons();
    }

    /** Pied coupe avec « … » avant les boutons (refait quand son texte change, pas a chaque image). */
    private void majPied() {
        int c = piedCouleur;
        pied = Ui.lit(Ui.ellipsis(font, piedSource, Ui.SMALL, Math.max(20, piedMax)), Ui.SMALL).withStyle(st -> st.withColor(c));
    }

    private boolean moiInscrit() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) return false;
        for (List<UUID> e : serveur) if (e.contains(mc.player.getUUID())) return true;
        return false;
    }

    private void majBoutons() {
        if (enregistrer != null) {
            List<List<UUID>> n = normaliser(brouillon);
            enregistrer.active = !n.isEmpty() && !n.equals(serveur) && Util.getMillis() < finMs;
        }
    }

    @Override
    public void tick() {
        majBoutons();
        long reste = Math.max(0, finMs - Util.getMillis()) / 1000;
        if (reste != secondeAffichee) {
            secondeAffichee = reste;
            compte = PeintreTableau.tr("clashwar.inscription.cloture", String.format(Locale.ROOT, "%d:%02d", reste / 60, reste % 60)).toUpperCase(Locale.ROOT);
        }
        titreEquipes = PeintreTableau.tr("clashwar.inscription.equipes", normaliser(brouillon).size(), donnees.taille());
        String texte;
        int couleur;
        if (!message.isEmpty() && Util.getMillis() - messageMs < 6000) {
            texte = message;
            couleur = messageErreur ? Ui.DANGER : Ui.OK;
        } else {
            texte = donnees.peutModifier() ? piedAide : piedLecture;
            couleur = Ui.MUTED;
        }
        if (!texte.equals(piedSource) || couleur != piedCouleur) {
            piedSource = texte;
            piedCouleur = couleur;
            majPied();
        }
    }

    private void envoyer() {
        MatchsNet.versServeur(new CwPaquets.InscriptionC2S(normaliser(brouillon)));
    }

    // ================================================================== dessin
    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        Ui.fond(g, width, height);
        Ui.glass(g, px, py, pw, ph);
        dt = horloge.dt();
        int accent = Ui.ACCENT_NEUTRE;   // bleu : information et selection (la couleur du clan reste a sa banniere)
        // en-tete
        PeintreTableau.banniere(g, donnees.banniere(), px + 16, py + 9, 18, 27, (float) Minecraft.getInstance().getWindow().getGuiScale());
        Ui.titre(g, font, titreEcran, px + 42, py + 9);
        Ui.spaced(g, font, sousTitre, Ui.SMALL, px + 42, py + 28, Ui.argb(Ui.MUTED, 255), 0.8f);
        Ui.croix(g, font, px + pw - 22, py + 8, Ui.surCroix(mx, my, px + pw - 22, py + 8));
        long reste = finMs - Util.getMillis();
        int cc = reste < 60_000 ? Ui.AMBRE : Ui.OK;
        float cw = Ui.spacedWidth(font, compte, Ui.SMALL, 0.8f);
        int chipX = (int) (px + pw - 30 - cw - 14);
        Ui.soft(g, chipX, py + 8, (int) cw + 14, 14, Ui.argb(cc, 30));
        Ui.softOutline(g, chipX + 1, py + 9, (int) cw + 12, 12, Ui.argb(cc, 110));
        Ui.spaced(g, font, compte, Ui.SMALL, chipX + 7, py + 11.5f, Ui.argb(Ui.mix(cc, 0xFFFFFF, 0.4f), 255), 0.8f);
        Ui.hairline(g, px + 16, px + pw - 16, py + 46, 0xFFFFFF, 40, false, true);
        // membres
        Ui.section(g, font, titreMembres, lx, ly, lw);
        int y = ly + 14, rang = 0;
        for (CwPaquets.Membre m : donnees.membres()) {
            if (y + 16 > ly + lh) break;
            int eq = equipeDe(m.uuid());
            boolean survol = donnees.peutModifier() && mx >= lx && mx < lx + lw && my >= y && my < y + 16 && glisse == null;
            boolean enCours = m.uuid().equals(glisse) && glisserActif;
            float k = chaud(chaudMembres, rang++, survol);
            if (k > 0.03f) Ui.soft(g, lx, y, lw, 16, Ui.argb(0xFFFFFF, Math.round(18 * k)));
            int alpha = eq >= 0 || enCours ? 165 : 255;
            tete(g, m.uuid(), lx + 3, y + 2, 12, alpha);
            g.drawString(font, noms.get(m.uuid()), lx + 20, y + 4, Ui.argb(Ui.TEXT, alpha), false);
            if (eq >= 0) {
                Ui.chip(g, font, puces.get(Math.min(eq, puces.size() - 1)), lx + lw - 26, y + 2, accent);
            } else {
                Ui.right(g, font, grades.get(m.uuid()), lx + lw - 4, y + 5, Ui.argb(Ui.MUTED, 255));
            }
            y += 17;
        }
        if (donnees.membres().isEmpty()) Ui.spaced(g, font, texteAucun, Ui.SMALL, lx, ly + 18, Ui.argb(Ui.FAINT, 255), 0.8f);
        // equipes
        Ui.section(g, font, titreEquipes, ex, ly, ew);
        g.enableScissor(ex - 2, ey - 2, ex + ew + 2, ey + eh);
        int n = brouillon.size() + (peutAjouter() ? 1 : 0);
        for (int i = 0; i < n; i++) {
            int cx = ex + (i % 3) * (carteL + 8), cy = ey + (i / 3) * (carteH + 8) - defilement;
            if (cy > ey + eh || cy + carteH < ey) continue;
            if (i == brouillon.size()) carteAjout(g, cx, cy, mx, my);
            else carteEquipe(g, i, cx, cy, mx, my, accent);
        }
        g.disableScissor();
        // pied
        int fy = py + ph - 30;
        Ui.hairline(g, px + 16, px + pw - 16, fy - 8, 0xFFFFFF, 30, false, true);
        g.drawString(font, pied, px + 16, fy + 6, 0xFFFFFFFF, false);
        super.render(g, mx, my, pt);
        // fantome du joueur glisse
        if (glisse != null && glisserActif) {
            Component nom = noms.get(glisse);
            int w = 22 + (nom == null ? 30 : font.width(nom));
            int gx = (int) sourisX - 8, gy = (int) sourisY - 8;
            g.pose().pushPose();
            g.pose().translate(0, 0, 400);
            Ui.soft(g, gx, gy, w, 16, Ui.argb(Ui.VERRE, 235));
            Ui.softOutline(g, gx + 1, gy + 1, w - 2, 14, Ui.argb(accent, 220));
            tete(g, glisse, gx + 3, gy + 2, 12, 255);
            if (nom != null) g.drawString(font, nom, gx + 19, gy + 4, 0xFFFFFFFF, false);
            g.pose().popPose();
        }
    }

    private void carteEquipe(GuiGraphics g, int i, int cx, int cy, int mx, int my, int accent) {
        List<UUID> e = brouillon.get(i);
        boolean cible = glisse != null && glisserActif && dans(mx, my, cx, cy, carteL, carteH) && (e.size() < donnees.taille() || origine == i);
        float t = chaud(chaudCartes, Math.min(i, 31), cible);
        Ui.soft(g, cx, cy, carteL, carteH, Ui.argb(Ui.mix(0xFFFFFF, accent, t), Math.round(8 + 26 * t)));
        Ui.softOutline(g, cx + 1, cy + 1, carteL - 2, carteH - 2, Ui.argb(Ui.mix(0xFFFFFF, accent, t), Math.round((e.isEmpty() ? 26 : 38) + 180 * t)));
        g.drawString(font, titresEquipes.get(Math.min(i, 31)), cx + 8, cy + 7, Ui.argb(e.isEmpty() ? Ui.FAINT : Ui.TEXT, 255), false);
        Ui.right(g, font, compteurs.get(Math.min(e.size(), compteurs.size() - 1)), cx + carteL - 8, cy + 8, Ui.argb(e.size() == donnees.taille() ? Ui.OK : Ui.MUTED, 255));
        for (int s = 0; s < donnees.taille(); s++) {
            int sy = cy + 22 + s * 17;
            if (s < e.size()) {
                UUID u = e.get(s);
                boolean enCours = u.equals(glisse) && glisserActif;
                boolean survol = donnees.peutModifier() && glisse == null && dans(mx, my, cx + 4, sy, carteL - 8, 16);
                if (survol) Ui.soft(g, cx + 4, sy, carteL - 8, 16, Ui.argb(0xFFFFFF, 12));
                tete(g, u, cx + 8, sy + 2, 12, enCours ? 90 : 255);
                Component nom = nomsCartes.get(u);
                if (nom != null) g.drawString(font, nom, cx + 25, sy + 4, Ui.argb(Ui.TEXT, enCours ? 90 : 255), false);
                if (survol) Icons.draw(g, Icons.CROIX, cx + carteL - 18, sy + 3, 10, Ui.DANGER, 220);
            } else {
                // emplacement vide
                for (int k = cx + 8; k < cx + carteL - 8; k += 6) g.fill(k, sy + 14, k + 3, sy + 15, Ui.argb(0xFFFFFF, 26));
                if (s == e.size() && donnees.peutModifier()) {
                    g.drawString(font, deposer, cx + 10, sy + 5, Ui.argb(Ui.MUTED, 255), false);
                }
            }
        }
    }

    private void carteAjout(GuiGraphics g, int cx, int cy, int mx, int my) {
        boolean survol = glisse == null && dans(mx, my, cx, cy, carteL, carteH);
        boolean cible = glisse != null && glisserActif && dans(mx, my, cx, cy, carteL, carteH);
        float t = chaud(chaudCartes, 32, survol || cible);
        int c = Ui.mix(Ui.MUTED, 0xFFFFFF, t);
        if (t > 0.03f) Ui.soft(g, cx, cy, carteL, carteH, Ui.argb(0xFFFFFF, Math.round(12 * t)));
        for (int k = cx + 2; k < cx + carteL - 2; k += 6) {
            g.fill(k, cy, k + 3, cy + 1, Ui.argb(0xFFFFFF, 40));
            g.fill(k, cy + carteH - 1, k + 3, cy + carteH, Ui.argb(0xFFFFFF, 40));
        }
        for (int k = cy + 2; k < cy + carteH - 2; k += 6) {
            g.fill(cx, k, cx + 1, k + 3, Ui.argb(0xFFFFFF, 40));
            g.fill(cx + carteL - 1, k, cx + carteL, k + 3, Ui.argb(0xFFFFFF, 40));
        }
        Icons.draw(g, Icons.PLUS, cx + carteL / 2 - 6, cy + carteH / 2 - 14, 12, c, 255);
        Ui.spacedCentered(g, font, nouvelle, Ui.SMALL, cx + carteL / 2f, cy + carteH / 2f + 2, Ui.argb(c, 255), 0.8f);
    }

    private float chaud(float[] t, int i, boolean dessus) {
        if (i >= t.length) return dessus ? 1 : 0;
        t[i] = Anim.lisser(t[i], dessus ? 1 : 0, dt, 18f);
        return t[i];
    }

    /** Tete du joueur (peau connue du client, sinon peau par defaut). */
    private void tete(GuiGraphics g, UUID u, int x, int y, int taille, int alpha) {
        ResourceLocation peau;
        PlayerInfo info = minecraft != null && minecraft.getConnection() != null ? minecraft.getConnection().getPlayerInfo(u) : null;
        peau = info != null ? info.getSkinLocation() : DefaultPlayerSkin.getDefaultSkin(u);
        g.setColor(1f, 1f, 1f, alpha / 255f);
        PlayerFaceRenderer.draw(g, peau, x, y, taille);
        g.setColor(1f, 1f, 1f, 1f);
    }

    // ================================================================== souris
    private boolean peutAjouter() {
        return donnees.peutModifier() && brouillon.size() < Math.max(1, donnees.membres().size()) && brouillon.size() < 32;
    }

    private int equipeDe(UUID u) {
        for (int i = 0; i < brouillon.size(); i++) if (brouillon.get(i).contains(u)) return i;
        return -1;
    }

    private static boolean dans(double mx, double my, int x, int y, int w, int h) {
        return mx >= x && my >= y && mx < x + w && my < y + h;
    }

    /** Index de la carte sous la souris (brouillon.size() = carte d'ajout), ou -1. */
    private int carteSous(double mx, double my) {
        if (!dans(mx, my, ex, ey, ew, eh)) return -1;
        int n = brouillon.size() + (peutAjouter() ? 1 : 0);
        for (int i = 0; i < n; i++) {
            int cx = ex + (i % 3) * (carteL + 8), cy = ey + (i / 3) * (carteH + 8) - defilement;
            if (dans(mx, my, cx, cy, carteL, carteH)) return i;
        }
        return -1;
    }

    @Override
    public boolean mouseClicked(double mx, double my, int bouton) {
        if (bouton == 0 && Ui.surCroix(mx, my, px + pw - 22, py + 8)) {
            SonsUi.clic(0.5f);
            onClose();
            return true;
        }
        if (super.mouseClicked(mx, my, bouton)) return true;
        if (bouton != 0 || !donnees.peutModifier()) return false;
        // membre de la liste
        int y = ly + 14;
        for (CwPaquets.Membre m : donnees.membres()) {
            if (y + 16 > ly + lh) break;
            if (dans(mx, my, lx, y, lw, 16)) {
                commencer(m.uuid(), equipeDe(m.uuid()), mx, my);
                return true;
            }
            y += 17;
        }
        // carte d'equipe
        int c = carteSous(mx, my);
        if (c >= 0 && c == brouillon.size()) {
            brouillon.add(new ArrayList<>());
            SonsUi.clic(0.6f);
            return true;
        }
        if (c >= 0) {
            int cx = ex + (c % 3) * (carteL + 8), cy = ey + (c / 3) * (carteH + 8) - defilement;
            List<UUID> e = brouillon.get(c);
            for (int s = 0; s < e.size(); s++) {
                int sy = cy + 22 + s * 17;
                if (!dans(mx, my, cx + 4, sy, carteL - 8, 16)) continue;
                if (mx >= cx + carteL - 20) {
                    e.remove(s);
                    SonsUi.clic(0.5f);
                } else {
                    commencer(e.get(s), c, mx, my);
                }
                return true;
            }
        }
        return false;
    }

    private void commencer(UUID u, int depuis, double mx, double my) {
        glisse = u;
        origine = depuis;
        appuiX = sourisX = mx;
        appuiY = sourisY = my;
        glisserActif = false;
    }

    @Override
    public boolean mouseDragged(double mx, double my, int bouton, double dx, double dy) {
        if (glisse != null) {
            sourisX = mx;
            sourisY = my;
            if (!glisserActif && (Math.abs(mx - appuiX) > 3 || Math.abs(my - appuiY) > 3)) glisserActif = true;
            return true;
        }
        return super.mouseDragged(mx, my, bouton, dx, dy);
    }

    @Override
    public boolean mouseReleased(double mx, double my, int bouton) {
        for (var c : children()) c.mouseReleased(mx, my, bouton);
        if (glisse == null) return false;
        UUID u = glisse;
        glisse = null;
        if (glisserActif) {
            glisserActif = false;
            int c = carteSous(mx, my);
            if (c == brouillon.size() && peutAjouter()) {
                retirer(u);
                List<UUID> l = new ArrayList<>();
                l.add(u);
                brouillon.add(l);
                SonsUi.clic(0.6f);
            } else if (c >= 0 && c < brouillon.size()) {
                if (c != origine && brouillon.get(c).size() < donnees.taille()) {
                    retirer(u);
                    brouillon.get(c).add(u);
                    SonsUi.clic(0.6f);
                }
            } else if (dans(mx, my, lx, ly, lw, lh)) {
                retirer(u);
                SonsUi.clic(0.5f);
            }
        } else if (origine < 0) {
            // simple clic sur un membre libre : premiere equipe qui a de la place (ou nouvelle equipe)
            for (List<UUID> e : brouillon) {
                if (e.size() < donnees.taille()) {
                    e.add(u);
                    SonsUi.clic(0.6f);
                    return true;
                }
            }
            if (peutAjouter()) {
                List<UUID> l = new ArrayList<>();
                l.add(u);
                brouillon.add(l);
                SonsUi.clic(0.6f);
            }
        }
        majBoutons();
        return true;
    }

    private void retirer(UUID u) {
        for (List<UUID> e : brouillon) e.remove(u);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        if (dans(mx, my, ex, ey, ew, eh)) {
            int n = brouillon.size() + (peutAjouter() ? 1 : 0);
            int rangs = (n + 2) / 3, total = rangs * (carteH + 8);
            defilement = (int) Math.max(0, Math.min(Math.max(0, total - eh), defilement - delta * 18));
            return true;
        }
        return super.mouseScrolled(mx, my, delta);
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

    // ================================================================== banc d'essai
    /** Banc : simule un glisser du membre {@code membre} vers l'equipe {@code equipe} (-1 = liste). */
    void glisserBanc(int membre, int equipe) {
        if (membre < 0 || membre >= donnees.membres().size()) return;
        UUID u = donnees.membres().get(membre).uuid();
        retirer(u);
        if (equipe >= 0) {
            while (brouillon.size() <= equipe) brouillon.add(new ArrayList<>());
            if (brouillon.get(equipe).size() < donnees.taille()) brouillon.get(equipe).add(u);
        }
        majBoutons();
    }

    /** Banc : centre (interface) du bouton « Inscrire / Enregistrer », ou null s'il n'existe pas. */
    @javax.annotation.Nullable
    int[] boutonEnregistrerBanc() {
        return enregistrer == null ? null : new int[]{enregistrer.getX() + enregistrer.getWidth() / 2, enregistrer.getY() + enregistrer.getHeight() / 2};
    }

    /** Banc : position (interface) du centre de la ligne du membre {@code i} et de la carte d'equipe {@code e}. */
    int[] positions(int i, int e) {
        return new int[]{lx + lw / 2, ly + 14 + i * 17 + 8, ex + (e % 3) * (carteL + 8) + carteL / 2, ey + (e / 3) * (carteH + 8) + carteH / 2};
    }
}
