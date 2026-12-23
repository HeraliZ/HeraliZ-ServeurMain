package fr.heralisz.clans.client.gui.tabs;

import fr.heralisz.clans.client.ClientClans;
import fr.heralisz.clans.client.gui.kit.HzScroll;
import fr.heralisz.clans.client.gui.kit.Ui;
import fr.heralisz.clans.client.gui.perms.PermsUi;
import fr.heralisz.clans.model.Arbre;
import fr.heralisz.clans.model.ClanSnapshot;
import fr.heralisz.clans.model.Grade;
import fr.heralisz.clans.model.Perm;
import fr.heralisz.clans.network.Packets;
import fr.heralisz.clans.registry.Sons;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import net.minecraft.Util;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * Membres (refait le 23/12) : tableau (NOM · GRADE · KILLS · MORTS · K/D · TEMPS · HERALS · VU), lignes de 20 avec la tete du
 * joueur (point vert dessus quand il est en ligne), grade colore, couronne du chef, defilement. A droite, toujours visibles,
 * les actions que le joueur a le droit de faire sur ce membre (promouvoir, retrograder, exclure en maintenant 0,8 s la souris
 * appuyee sur la croix ; sortir de la croix ou relacher annule). Derniere ligne : les places libres, ou le niveau qui en donne
 * une de plus.
 */
public final class MembresTab extends Tab {
    private static final int LIGNE = 20, HOLD_MS = 800, ACTION = 15;
    // colonnes (x relatif) : bord gauche ou bord droit pour les nombres
    private static final int X_TETE = 4, TETE = 14, X_NOM = 26, X_GRADE = 118, R_KILLS = 214, R_MORTS = 258, R_KD = 292, R_TEMPS = 342,
            R_JETONS = 404, X_VU = 414, X_ACTIONS = 480;
    /** Actions d'une ligne, de gauche a droite : pictogramme, couleur, infobulle. */
    private static final int[] PICTOS = {Pictogrammes.HAUT, Pictogrammes.BAS, Pictogrammes.RETIRER};
    private static final int[] TEINTES = {Ui.OK, Ui.AMBRE, Ui.DANGER};
    private static final String[] CLES = {"gui.action.promouvoir", "gui.action.retrograder", "gui.action.exclure_maintenir"};

    private Liste liste;
    private final List<ClanSnapshot.MembreVue> tries = new ArrayList<>();

    @Override
    protected void construire() {
        tries.clear();
        tries.addAll(s.membres());
        // chef d'abord, puis par grade, puis en ligne, puis nom
        tries.sort((a, b) -> {
            int c = Integer.compare(a.grade().ordinal(), b.grade().ordinal());
            if (c != 0) return c;
            c = Boolean.compare(b.enLigne(), a.enLigne());
            if (c != 0) return c;
            return a.nom().compareToIgnoreCase(b.nom());
        });
        liste = new Liste(x, y + 14, w, h - 14);
        liste.accent(accent);
        // sous le dernier membre : les places libres, ou le niveau qui donne la suivante
        liste.setContentHeight(tries.size() * LIGNE + (piedUtile() ? LIGNE + 4 : 0));
        ecran.ajouter(liste);
    }

    private int placesLibres() {
        return Math.max(0, s.membresMax() - tries.size());
    }

    private boolean piedUtile() {
        return placesLibres() > 0 || Arbre.prochainNiveauMembres(s.niveau()) > 0;
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        float cy = y + 3.5f, sp = 0.8f;
        Ui.caps(g, font, tr("gui.colonne.nom"), x + X_NOM, cy, Ui.MUTED, sp, -1);
        Ui.caps(g, font, tr("gui.colonne.grade"), x + X_GRADE, cy, Ui.MUTED, sp, -1);
        Ui.caps(g, font, tr("gui.colonne.kills"), x + R_KILLS, cy, Ui.MUTED, sp, 1);
        Ui.caps(g, font, tr("gui.colonne.morts"), x + R_MORTS, cy, Ui.MUTED, sp, 1);
        Ui.caps(g, font, tr("gui.colonne.kd"), x + R_KD, cy, Ui.MUTED, sp, 1);
        Ui.caps(g, font, tr("gui.colonne.temps"), x + R_TEMPS, cy, Ui.MUTED, sp, 1);
        Ui.caps(g, font, tr("gui.colonne.jetons"), x + R_JETONS, cy, Ui.MUTED, sp, 1);
        Ui.caps(g, font, tr("gui.colonne.vu"), x + X_VU, cy, Ui.MUTED, sp, -1);
        Ui.hairline(g, x, x + w, y + 10, 0xFFFFFF, 40, false, true);
    }

    // ------------------------------------------------------------------ droits
    private boolean peutPromouvoir(ClanSnapshot.MembreVue m) {
        Grade sup = m.grade().superieur();
        // 25/10 : meme regle que le serveur (ClanService.promouvoir : le nouveau grade reste strictement sous le sien) ;
        // avant, un haut grade voyait la fleche sur un membre et recevait « hierarchie » a chaque clic
        return s.jePeux(Perm.PROMOUVOIR) && !m.uuid().equals(s.moi()) && sup != null && s.monGrade().domine(sup);
    }

    private boolean peutRetrograder(ClanSnapshot.MembreVue m) {
        return s.jePeux(Perm.RETROGRADER) && !m.uuid().equals(s.moi()) && m.grade().inferieur() != null && s.monGrade().domine(m.grade());
    }

    private boolean peutExclure(ClanSnapshot.MembreVue m) {
        return s.jePeux(Perm.EXCLURE) && !m.uuid().equals(s.moi()) && s.monGrade().domine(m.grade());
    }

    // ------------------------------------------------------------------ liste
    private final class Liste extends HzScroll {
        @Nullable
        private UUID holdCible;
        private long holdDepuis;
        private boolean holdFait;

        Liste(int x, int y, int w, int h) {
            super(x, y, w, h);
        }

        /** Rectangles des trois actions d'une ligne (x absolu, y en coordonnees de contenu). */
        private int actionX(int i) {
            return getX() + X_ACTIONS + i * ACTION;
        }

        @Override
        protected void renderContent(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
            long now = ClientClans.maintenantServeur();
            int premiere = Math.max(0, getScroll() / LIGNE), derniere = Math.min(tries.size(), (getScroll() + getHeight()) / LIGNE + 1);
            List<Component> info = null;
            // le maintien d'exclusion ne survit qu'au survol continu de SA croix (souris sortie, ligne hors champ,
            // relachement hors liste : annule), comme le widget Hold
            boolean croixTenue = false;
            for (int i = premiere; i < derniere; i++) {
                ClanSnapshot.MembreVue m = tries.get(i);
                int ly = getY() + i * LIGNE;
                float cy = ly + LIGNE / 2f;
                boolean hover = dans(mouseX, mouseY, getX(), ly, getWidth() - 4, LIGNE);
                boolean moi = m.uuid().equals(s.moi());
                if (moi) Ui.soft(g, getX(), ly, getWidth() - 4, LIGNE - 1, Ui.argb(accent, hover ? 44 : 30));
                else if (hover) Ui.soft(g, getX(), ly, getWidth() - 4, LIGNE - 1, Ui.argb(0xFFFFFF, 14));
                // tete, et point vert dessus quand il est en ligne
                PermsUi.tete(g, m.uuid(), getX() + X_TETE, ly + 3, TETE);
                if (!m.enLigne()) g.fill(getX() + X_TETE, ly + 3, getX() + X_TETE + TETE, ly + 3 + TETE, Ui.argb(Ui.VERRE, 130));
                else {
                    Formes.disque(Formes.tampon(g), g.pose().last().pose(), getX() + X_TETE + TETE, ly + TETE + 2.5f, 3.1f, Ui.argb(Ui.VERRE, 255), Formes.pixel());
                    Ui.point(g, getX() + X_TETE + TETE - 2, ly + TETE, Ui.OK, 255);
                }
                Ui.texte(g, font, Ui.ellipsis(font, m.nom(), Ui.BOLD, X_GRADE - X_NOM - 6), Ui.BOLD, getX() + X_NOM, cy, m.enLigne() || moi ? Ui.TEXT : Ui.MUTED);
                int gx = getX() + X_GRADE, cg = Ui.argb(couleurGrade(m.grade()), 255);
                if (m.grade() == Grade.CHEF) {
                    Pictogrammes.dessiner(g, Pictogrammes.COURONNE, gx, cy - 5.5f, 10, cg);
                    gx += 13;
                }
                Ui.texte(g, font, Ui.tr(Ui.FONT, m.grade().libelle()), Ui.FONT, gx, cy, cg, -1);
                int num = Ui.argb(Ui.TEXT, 255);
                Ui.texte(g, font, Ui.lit(Ui.nombre(m.stats().kills), Ui.FONT), Ui.FONT, getX() + R_KILLS, cy, num, 1);
                Ui.texte(g, font, Ui.lit(Ui.nombre(m.stats().morts), Ui.FONT), Ui.FONT, getX() + R_MORTS, cy, num, 1);
                Ui.texte(g, font, Ui.lit(Ui.ratio(m.stats().kd()), Ui.FONT), Ui.FONT, getX() + R_KD, cy, num, 1);
                Ui.texte(g, font, Ui.lit(Ui.tempsJeu(m.stats().tempsJeuTicks), Ui.FONT), Ui.FONT, getX() + R_TEMPS, cy, Ui.argb(Ui.MUTED, 255), 1);
                Ui.texte(g, font, Ui.jetons(m.solde(), Ui.FONT), Ui.FONT, getX() + R_JETONS, cy, num, 1);
                String vu = m.enLigne() ? tr("gui.en_ligne_court") : Ui.ilYA(Math.max(0, now - m.vuLe()));
                Ui.texte(g, font, Ui.ellipsis(font, vu, Ui.SMALL, X_ACTIONS - X_VU - 4), Ui.SMALL, getX() + X_VU, cy, m.enLigne() ? Ui.OK : Ui.MUTED);
                // actions : visibles au repos (23/12, avant : seulement au survol de la ligne), vives sous la souris
                for (int a = 0; a < 3; a++) {
                    if (!(a == 0 ? peutPromouvoir(m) : a == 1 ? peutRetrograder(m) : peutExclure(m))) continue;
                    int ax = actionX(a), c = ACTION - 2;
                    boolean hi = dans(mouseX, mouseY, ax - 1, ly, ACTION, LIGNE);
                    Ui.soft(g, ax, ly + 3, c, c, Ui.argb(hi ? TEINTES[a] : 0xFFFFFF, hi ? 60 : hover ? 20 : 10));
                    Pictogrammes.dessiner(g, PICTOS[a], ax + 2, ly + 5, c - 4, Ui.argb(hi || hover ? TEINTES[a] : Ui.MUTED, hi ? 255 : hover ? 220 : 170));
                    if (hi) info = List.of(Ui.tr(Ui.FONT, CLES[a]));
                    // progression du maintien pour l'exclusion
                    if (a == 2 && hi && holdCible != null && holdCible.equals(m.uuid())) {
                        croixTenue = true;
                        float p = Math.min(1, (Util.getMillis() - holdDepuis) / (float) HOLD_MS);
                        g.fill(ax, ly + 3 + c, ax + Math.round(c * p), ly + 5 + c, Ui.argb(Ui.DANGER, 255));
                        if (p >= 1 && !holdFait) {
                            holdFait = true;
                            Ui.son(Sons.UI_CLIC, 0.8f);
                            envoyer(new Packets.ActionMembreC2S(Packets.ActionMembreC2S.Genre.EXCLURE, m.uuid()));
                            holdCible = null;
                        }
                    }
                }
                if (i < tries.size() - 1) Ui.hairline(g, getX(), getX() + getWidth() - 4, ly + LIGNE - 1, 0xFFFFFF, 16, false, true);
            }
            if (piedUtile()) pied(g, getY() + tries.size() * LIGNE + 4);
            if (!croixTenue) {
                holdCible = null;
                holdFait = false;
            }
            if (info != null) ecran.infobulle(info);
        }

        /** Sous le dernier membre : « 1 place libre » et la commande pour inviter, ou « Clan complet » et ce qui ouvre la suivante. */
        private void pied(GuiGraphics g, int ly) {
            int libres = placesLibres(), wl = getWidth() - 4, prochain = Arbre.prochainNiveauMembres(s.niveau());
            float cy = ly + LIGNE / 2f;
            Ui.softOutline(g, getX() + 1, ly + 1, wl - 2, LIGNE - 2, Ui.argb(0xFFFFFF, 26));
            Pictogrammes.dessiner(g, libres > 0 ? Pictogrammes.PLUS : Pictogrammes.CADENAS, getX() + X_TETE + 2, cy - 5, 10, Ui.argb(libres > 0 ? Ui.OK : Ui.MUTED, 255));
            Ui.texte(g, font, libres > 0 ? pluriel("gui.apercu.place", libres) : tr("gui.membres.complet"), Ui.FONT, getX() + X_NOM, cy, libres > 0 ? Ui.TEXT : Ui.MUTED);
            String droite = libres > 0 ? s.jePeux(Perm.INVITER) ? "/clan inviter" : "" : prochain > 0 ? tr("gui.membres.prochaine", prochain) : "";
            if (!droite.isEmpty()) Ui.texte(g, font, Ui.lit(droite, Ui.SMALL), Ui.SMALL, getX() + wl - 8, cy, Ui.argb(libres > 0 ? Ui.MUTED : Ui.AMBRE, 255), 1);
        }

        @Override
        public boolean mouseClicked(double mx, double my, int button) {
            if (button != 0 || !dansZone(mx, my)) return false;
            int i = (int) ((my + getScroll() - getY()) / LIGNE);
            if (i < 0 || i >= tries.size()) return false;
            ClanSnapshot.MembreVue m = tries.get(i);
            for (int a = 0; a < 3; a++) {
                if (!dans(mx, my + getScroll(), actionX(a) - 1, getY() + i * LIGNE, ACTION, LIGNE)) continue;
                switch (a) {
                    case 0 -> {
                        if (!peutPromouvoir(m)) return false;
                        Ui.son(Sons.UI_CLIC, 0.6f);
                        envoyer(new Packets.ActionMembreC2S(Packets.ActionMembreC2S.Genre.PROMOUVOIR, m.uuid()));
                    }
                    case 1 -> {
                        if (!peutRetrograder(m)) return false;
                        Ui.son(Sons.UI_CLIC, 0.6f);
                        envoyer(new Packets.ActionMembreC2S(Packets.ActionMembreC2S.Genre.RETROGRADER, m.uuid()));
                    }
                    default -> {
                        if (!peutExclure(m)) return false;
                        holdCible = m.uuid();
                        holdDepuis = Util.getMillis();
                        holdFait = false;
                    }
                }
                return true;
            }
            return false;
        }

        @Override
        public boolean mouseReleased(double mx, double my, int button) {
            holdCible = null;
            holdFait = false;
            return super.mouseReleased(mx, my, button);
        }
    }
}
