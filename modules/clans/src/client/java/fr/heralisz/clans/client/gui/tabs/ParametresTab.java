package fr.heralisz.clans.client.gui.tabs;

import fr.heralisz.clans.client.ClansClient;
import fr.heralisz.clans.client.ClientClans;
import fr.heralisz.clans.client.gui.kit.BannerArt;
import fr.heralisz.clans.client.gui.kit.Hold;
import fr.heralisz.clans.client.gui.kit.HzArea;
import fr.heralisz.clans.client.gui.kit.HzButton;
import fr.heralisz.clans.client.gui.kit.HzField;
import fr.heralisz.clans.client.gui.kit.HzScroll;
import fr.heralisz.clans.client.gui.kit.Ui;
import fr.heralisz.clans.client.gui.perms.PermsUi;
import fr.heralisz.clans.model.Clan;
import fr.heralisz.clans.model.ClanSnapshot;
import fr.heralisz.clans.model.Perm;
import fr.heralisz.clans.network.Packets;
import fr.heralisz.clans.registry.Sons;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.UUID;

/**
 * Parametres : IDENTITE (nom, tag, description : champ + bouton MODIFIER, qui s'allume en dore des que la valeur a change, ou
 * « prochain changement dans 2 j 3 h »), BANNIERE (apercu + MODIFIER -> atelier de banniere), DIRECTION (chef : transferer a un membre choisi dans une liste, maintenir
 * 1 s), DANGER (QUITTER LE CLAN maintenir 1 s ; DISSOUDRE chef, maintenir 1,5 s). Les champs sans permission sont grises.
 */
public final class ParametresTab extends Tab {
    private static final int GAUCHE = 252, DROITE_X = 276, CHAMP = 170, BOUTON = 74;
    /** Decalages des champs (nom, tag, description) et lignes de la liste du transfert. */
    private static final int Y_NOM = 23, Y_TAG = 58, Y_DESC = 93, LIGNE = 15;
    private HzField nom, tag;
    private HzArea desc;
    private HzButton modifNom, modifTag, modifDesc;
    @Nullable
    private UUID cibleTransfert;
    private Hold transferer;
    private final List<ClanSnapshot.MembreVue> autres = new ArrayList<>();

    @Override
    protected void construire() {
        // --- identite
        boolean pNom = s.jePeux(Perm.MODIFIER_NOM) && s.cdNomMs() <= 0;
        nom = new HzField(x, y + Y_NOM, CHAMP, 18, Clan.NOM_MAX, HzField.TOUT).accent(accent).remplacerAuFocus(false);
        nom.setValue(ecran.brouillon("param.nom", s.nom()));
        nom.active = pNom;
        nom.setResponder(v -> {
            ecran.garderBrouillon("param.nom", v);
            nom.setErreur(v.equals(s.nom()) ? "" : cle(Clan.validerNom(v)));
            majBoutons();
        });
        ecran.ajouter(nom);
        modifNom = new HzButton(x + CHAMP + 6, y + Y_NOM, BOUTON, 18, Component.translatable("gui.action.modifier"), Ui.OR,
                () -> envoyerChamp(Packets.ParametreC2S.Champ.NOM, Clan.nettoyer(nom.getValue())));
        modifNom.visible = pNom;                                     // sinon le bouton chevauche le texte de delai
        ecran.ajouter(modifNom);

        boolean pTag = s.jePeux(Perm.MODIFIER_TAG) && s.cdTagMs() <= 0;
        tag = new HzField(x, y + Y_TAG, CHAMP, 18, Clan.TAG_MAX, HzField.TAG).accent(accent).remplacerAuFocus(false);
        tag.transform(v -> v.toUpperCase(Locale.ROOT));
        tag.setValue(ecran.brouillon("param.tag", s.tag()));
        tag.active = pTag;
        tag.setResponder(v -> {
            ecran.garderBrouillon("param.tag", v);
            tag.setErreur(v.equals(s.tag()) ? "" : cle(Clan.validerTag(v)));
            majBoutons();
        });
        ecran.ajouter(tag);
        modifTag = new HzButton(x + CHAMP + 6, y + Y_TAG, BOUTON, 18, Component.translatable("gui.action.modifier"), Ui.OR,
                () -> envoyerChamp(Packets.ParametreC2S.Champ.TAG, tag.getValue().toUpperCase(Locale.ROOT)));
        modifTag.visible = pTag;
        ecran.ajouter(modifTag);

        boolean pDesc = s.jePeux(Perm.MODIFIER_DESCRIPTION) && s.cdDescMs() <= 0;
        desc = new HzArea(x, y + Y_DESC, CHAMP, 36, Clan.DESC_MAX, Clan.DESC_LIGNES).accent(accent)
                .placeholder(tr("gui.creation.desc_invite"));
        desc.setValue(ecran.brouillon("param.desc", s.description()));
        desc.active = pDesc;
        desc.setResponder(v -> {
            ecran.garderBrouillon("param.desc", v);
            desc.setErreur(cle(Clan.validerDescription(v)));
            majBoutons();
        });
        ecran.ajouter(desc);
        modifDesc = new HzButton(x + CHAMP + 6, y + Y_DESC, BOUTON, 18, Component.translatable("gui.action.modifier"), Ui.OR,
                () -> envoyerChamp(Packets.ParametreC2S.Champ.DESCRIPTION, Clan.nettoyerDescription(desc.getValue())));
        modifDesc.visible = pDesc;
        ecran.ajouter(modifDesc);
        majBoutons();

        // --- danger
        int dy = y + h - 20;
        if (!s.jeSuisChef()) {
            Hold quitter = new Hold(x, dy, 120, 18, Component.translatable("gui.action.quitter"), 1000,
                    () -> envoyer(new Packets.SimpleC2S(Packets.SimpleC2S.Genre.QUITTER)));
            ecran.ajouter(quitter);
        } else {
            Hold dissoudre = new Hold(x, dy, 120, 18, Component.translatable("gui.action.dissoudre"), 1500,
                    () -> envoyer(new Packets.SimpleC2S(Packets.SimpleC2S.Genre.DISSOUDRE)));
            ecran.ajouter(dissoudre);
        }

        // --- banniere : MODIFIER ouvre l'atelier (meme pendant le delai : il l'affiche et grise ENREGISTRER)
        boolean pBan = s.jePeux(Perm.MODIFIER_BANNIERE);
        HzButton modifBan = new HzButton(x + DROITE_X + 52, y + 24, 96, 18, Component.translatable("gui.action.modifier"), accent,
                () -> ClansClient.ouvrir("banniere"));
        modifBan.visible = pBan;
        ecran.ajouter(modifBan);

        // --- direction (chef) ; la cible choisie survit a une reconstruction (brouillon) tant qu'elle est encore membre
        if (s.jeSuisChef()) {
            autres.clear();
            for (ClanSnapshot.MembreVue m : s.membres()) if (!m.uuid().equals(s.moi())) autres.add(m);
            String cible = ecran.brouillon("param.cible", "");
            cibleTransfert = null;
            for (ClanSnapshot.MembreVue m : autres) if (m.uuid().toString().equals(cible)) cibleTransfert = m.uuid();
            autres.sort((a, b) -> {
                int c = Integer.compare(a.grade().ordinal(), b.grade().ordinal());
                return c != 0 ? c : a.nom().compareToIgnoreCase(b.nom());
            });
            // 18/11 : plus de phrase « choisissez un membre, puis maintenez » : la liste et le bouton montent sous le titre
            int yb = y + h - 20;
            ListeMembres liste = new ListeMembres(x + DROITE_X, y + 100, w - DROITE_X, yb - 6 - (y + 100));
            liste.accent(accent);
            liste.setContentHeight(autres.size() * LIGNE);
            ecran.ajouter(liste);
            // assez large pour « Transferer a <pseudo> » ; un libelle trop long est resserre puis coupe par Hold
            transferer = new Hold(x + DROITE_X, yb, Math.min(200, w - DROITE_X), 18, Component.translatable("gui.action.transferer"), 1000, () -> {
                if (cibleTransfert != null) envoyer(new Packets.ActionMembreC2S(Packets.ActionMembreC2S.Genre.TRANSFERER, cibleTransfert));
                ecran.garderBrouillon("param.cible", null);
            }).couleur(accent);
            transferer.active = cibleTransfert != null;
            ecran.ajouter(transferer);
        }
    }

    private static String cle(@Nullable String k) {
        return k == null ? "" : Component.translatable(k).getString();
    }

    private void majBoutons() {
        modifNom.active = nom.active && !nom.getValue().equals(s.nom()) && Clan.validerNom(nom.getValue()) == null;
        modifTag.active = tag.active && !tag.getValue().equalsIgnoreCase(s.tag()) && Clan.validerTag(tag.getValue()) == null;
        modifDesc.active = desc.active && !desc.getValue().equals(s.description()) && Clan.validerDescription(desc.getValue()) == null;
        // valeur changee et valide : le bouton s'allume
        for (HzButton b : new HzButton[]{modifNom, modifTag, modifDesc}) b.look(b.active ? HzButton.Look.PRIMARY : HzButton.Look.OUTLINE);
    }

    private void envoyerChamp(Packets.ParametreC2S.Champ champ, String valeur) {
        envoyer(new Packets.ParametreC2S(champ, valeur));
        ecran.garderBrouillon("param.nom", null);
        ecran.garderBrouillon("param.tag", null);
        ecran.garderBrouillon("param.desc", null);
    }

    @Override
    public void tick() {
        nom.tick();
        tag.tick();
        desc.tick();
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        Ui.section(g, font, tr("gui.parametres.identite"), x, y, GAUCHE - 12);
        libelle(g, tr("gui.creation.nom"), y + Y_NOM, s.cdNomMs(), s.jePeux(Perm.MODIFIER_NOM));
        libelle(g, tr("gui.creation.tag"), y + Y_TAG, s.cdTagMs(), s.jePeux(Perm.MODIFIER_TAG));
        libelle(g, tr("gui.creation.description"), y + Y_DESC, s.cdDescMs(), s.jePeux(Perm.MODIFIER_DESCRIPTION));
        petit(g, tr("gui.parametres.cooldown_info"), x, y + Y_DESC + 48, GAUCHE - 8, Ui.MUTED);
        // danger : a droite du bouton, seulement la regle du chef (il transfere la direction avant de partir) ; 18/11 : plus
        // de « maintenez pour confirmer » (deux lignes au plus, centrees sur le bouton)
        Ui.section(g, font, tr("gui.parametres.danger"), x, y + h - 36, GAUCHE - 12);
        if (s.jeSuisChef()) {
            List<FormattedCharSequence> lignes = font.split(Ui.lit(tr("gui.parametres.chef_quitter"), Ui.SMALL), GAUCHE - 4 - 128);
            int n = Math.min(2, lignes.size());
            for (int i = 0; i < n; i++) {
                g.drawString(font, lignes.get(i), x + 128, y + h - 15 - (n - 1) * 5 + i * 10, Ui.argb(Ui.MUTED, 255), false);
            }
        }
        // separateur
        g.fill(x + GAUCHE + 7, y, x + GAUCHE + 8, y + h, Ui.argb(0xFFFFFF, 18));
        // banniere
        int bx = x + DROITE_X;
        Ui.section(g, font, tr("gui.parametres.banniere"), bx, y, w - DROITE_X);
        BannerArt.draw(g, s.banniere(), bx, y + 14, 42, 62);
        long resteBanniere = ClientClans.reste(s.cdBanniereMs());
        int bw = w - DROITE_X - 52;
        // 18/11 : le delai ou le manque de droit seulement (plus de « Formes, emblemes et calques » sous MODIFIER)
        if (resteBanniere > 0) {
            delai(g, tr("gui.parametres.prochain", Ui.duree(resteBanniere)), bx + 52, y + 54, bw);
        } else if (!s.jePeux(Perm.MODIFIER_BANNIERE)) {
            reserve(g, bx + 52, y + 33, bw);
        }
        // direction
        if (s.jeSuisChef()) {
            Ui.section(g, font, tr("gui.parametres.direction"), bx, y + 86, w - DROITE_X);
            if (autres.isEmpty()) petit(g, tr("gui.parametres.seul"), bx, y + 108, w - DROITE_X, Ui.MUTED);
            ClanSnapshot.MembreVue c = cibleTransfert == null ? null : s.membre(cibleTransfert);
            if (transferer != null) transferer.setMessage(c == null ? Component.translatable("gui.action.transferer")
                    : Component.translatable("gui.action.transferer_a", c.nom()));
        }
    }

    /** Libelle au-dessus d'un champ (haut du champ en fy) ; delai a la place du bouton, « reserve aux grades autorises » apres le libelle. */
    private void libelle(GuiGraphics g, String texte, int fy, long cd, boolean perm) {
        float tw = Ui.caps(g, font, texte, x, fy - 7, Ui.MUTED, 1.0f, -1);
        if (cd > 0) delai(g, tr("gui.parametres.prochain_court", Ui.duree(cd)), x + CHAMP + 8, fy + 9, GAUCHE - CHAMP - 8);
        else if (!perm) reserve(g, x + (int) tw + 10, fy - 7, GAUCHE - (int) tw - 14);
    }

    /** « dans 2 j 3 h », en ambre avec une horloge ; cy = milieu du texte. */
    private void delai(GuiGraphics g, String texte, int tx, float cy, int largeur) {
        Pictogrammes.dessiner(g, Pictogrammes.HORLOGE, tx, cy - 5, 10, Ui.argb(Ui.AMBRE, 255));
        petit(g, texte, tx + 13, cy, largeur - 13, Ui.AMBRE);
    }

    /** « reserve aux grades autorises », avec un cadenas. */
    private void reserve(GuiGraphics g, int tx, float cy, int largeur) {
        Pictogrammes.dessiner(g, Pictogrammes.CADENAS, tx, cy - 5, 9, Ui.argb(Ui.MUTED, 255));
        petit(g, tr("gui.parametres.sans_permission"), tx + 12, cy, largeur - 12, Ui.MUTED);
    }

    /** Petit texte coupe avec « … » a la largeur donnee (il ne traverse ni le separateur ni le bord du panneau). */
    private void petit(GuiGraphics g, String texte, int tx, float cy, int largeur, int rgb) {
        Ui.texte(g, font, Ui.ellipsis(font, texte, Ui.SMALL, largeur), Ui.SMALL, tx, cy, rgb);
    }

    /** Liste des membres pour le transfert : la cible choisie est surlignee et cochee. */
    private final class ListeMembres extends HzScroll {
        ListeMembres(int x, int y, int w, int h) {
            super(x, y, w, h);
        }

        @Override
        protected void renderContent(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
            int wl = getWidth() - 4;
            for (int i = 0; i < autres.size(); i++) {
                ClanSnapshot.MembreVue m = autres.get(i);
                int ly = getY() + i * LIGNE;
                float cy = ly + LIGNE / 2f;
                boolean sel = m.uuid().equals(cibleTransfert), hover = dans(mouseX, mouseY, getX(), ly, wl, LIGNE);
                if (sel) Ui.soft(g, getX(), ly, wl, LIGNE, Ui.argb(accent, 50));
                else if (hover) Ui.soft(g, getX(), ly, wl, LIGNE, Ui.argb(0xFFFFFF, 14));
                PermsUi.tete(g, m.uuid(), getX() + 3, ly + 2, 11);
                Ui.texte(g, font, Ui.ellipsis(font, m.nom(), Ui.FONT, 104), Ui.FONT, getX() + 19, cy, Ui.TEXT);
                Ui.texte(g, font, tr(m.grade().libelle()), Ui.SMALL, getX() + 130, cy, couleurGrade(m.grade()));
                if (sel) Pictogrammes.dessiner(g, Pictogrammes.COCHE, getX() + wl - 14, cy - 5, 10, Ui.argb(accent, 255));
                if (i < autres.size() - 1) Ui.hairline(g, getX(), getX() + wl, ly + LIGNE - 1, 0xFFFFFF, 14, false, true);
            }
        }

        @Override
        public boolean mouseClicked(double mx, double my, int button) {
            if (button != 0 || !dansZone(mx, my)) return false;
            int i = (int) ((my + getScroll() - getY()) / LIGNE);
            if (i < 0 || i >= autres.size()) return false;
            Ui.son(Sons.UI_CLIC, 0.5f);
            UUID u = autres.get(i).uuid();
            cibleTransfert = u.equals(cibleTransfert) ? null : u;
            ecran.garderBrouillon("param.cible", cibleTransfert == null ? null : cibleTransfert.toString());
            if (transferer != null) transferer.active = cibleTransfert != null;
            return true;
        }
    }
}
