package fr.heraliz.grades.client;

import fr.heraliz.grades.client.kit.Echelle;
import fr.heraliz.grades.client.kit.HzButton;
import fr.heraliz.grades.client.kit.HzField;
import fr.heraliz.grades.client.kit.SonsUi;
import fr.heraliz.grades.client.kit.Ui;
import fr.heraliz.grades.reseau.ReseauBoutique;
import fr.heraliz.grades.reseau.ReseauBoutique.ActionEchange;
import fr.heraliz.noyau.client.kit.Anim;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;

import java.util.Locale;

/**
 * Échange entre deux joueurs (/trade, maquette validée, style des écrans de clan ; canevas 640 x 360). À gauche ce que
 * je donne (cases choisies dans mon inventaire, dessous, et PB), à droite ce que l'autre donne. L'écran ne fait que
 * DEMANDER (proposer une case, retirer, PB, prêt, annuler) : le serveur garde l'échange et le revérifie à chaque tick.
 * Fermer l'écran annule l'échange (sauf pendant l'exécution). Grands textes dans des polices à leur vraie taille, posés
 * sur un point de l'écran (règle du 23/10 : jamais de texte agrandi, il deviendrait flou).
 * <p>
 * 18/11 (retour du propriétaire : « pas besoin d'avoir autant de texte, c'est très intuitif ») : plus de sous-titre ni
 * d'aide à droite de l'inventaire (clic, reclic, « Prêt »…) ; l'inventaire est centré sous les deux côtés. La taxe de 10 %
 * reste dite sous les PB, avec ce qu'elle retire.
 * <p>
 * 23/12 : titre et croix de la charte (la croix annule l'échange, comme Échap et « Annuler »), cases plus grandes et panneau
 * à la hauteur de son contenu (il restait un grand vide sous l'inventaire), survols en douceur.
 */
public final class EcranEchange extends Screen {
    private static final int PB = 0xFFC23A, CASE = 24, ECART = 4, INV = 22;
    /** Hauteurs depuis le haut du panneau : les deux côtés, leurs cases et leurs PB, l'inventaire, le message, les boutons. */
    private static final int COTES = 40, COTE_H = 98, OFFRE = COTES + 23, LIGNE_PB = COTES + 62, NOTE = COTES + 84, INVENTAIRE = COTES + 124,
            MESSAGE = INVENTAIRE + 4 * INV + 16, BOUTONS = MESSAGE + 8, HAUTEUR = BOUTONS + 20 + 14;
    /** Polices grasses à leur vraie taille : PB reçus 13, compte à rebours 33. */
    private static final ResourceLocation MONTANT = new ResourceLocation("heraliz_grades", "ui_montant"),
            COMPTE = new ResourceLocation("heraliz_grades", "ui_compte");

    private ReseauBoutique.EtatEchange etat;
    private boolean fermeParServeur;
    private int px, py, pw, ph, cw;
    private HzButton pret, annuler, validerPb;
    private HzField champPb;
    private String message = "";
    private long messageA;
    /** Survol de chaque case de l'inventaire (0 à 35), en temps réel. */
    private final Anim.Horloge horloge = new Anim.Horloge();
    private final float[] chaud = new float[36];

    private EcranEchange(ReseauBoutique.EtatEchange e) {
        super(Component.translatable("gui.heraliz_grades.trade.titre"));
        etat = e;
    }

    public static void recevoir(ReseauBoutique.EtatEchange e) {
        Minecraft mc = Minecraft.getInstance();
        if (e.phase() >= 3) {
            if (mc.screen instanceof EcranEchange x) {
                x.fermeParServeur = true;
                mc.setScreen(null);
            }
            if (mc.player != null && !e.message().isEmpty() && e.phase() == 4) mc.player.displayClientMessage(texte(e.message()).copy().withStyle(net.minecraft.ChatFormatting.RED), false);
            if (e.phase() == 3) SonsUi.ouvrir(0.9F);
            return;
        }
        if (mc.screen instanceof EcranEchange x) {
            x.recevoirEtat(e);
        } else {
            SonsUi.ouvrir(0.6F);
            mc.setScreen(new EcranEchange(e));
        }
    }

    private void recevoirEtat(ReseauBoutique.EtatEchange e) {
        etat = e;
        if (!e.message().isEmpty()) {
            message = e.message();
            messageA = System.currentTimeMillis();
        }
        if (champPb != null && !champPb.isFocused()) champPb.setValue(e.mesPb() > 0 ? String.valueOf(e.mesPb()) : "");
        majBoutons();
    }

    private static String t(String cle, Object... args) {
        return Component.translatable("gui.heraliz_grades.trade." + cle, args).getString();
    }

    /** Message du serveur : code (« plein ») ou code et nom (« solde:Pseudo »). */
    private static Component texte(String m) {
        int i = m.indexOf(':');
        return i < 0 ? Component.translatable("gui.heraliz_grades.trade.msg." + m)
                : Component.translatable("gui.heraliz_grades.trade.msg." + m.substring(0, i), m.substring(i + 1));
    }

    private static void action(ActionEchange.Genre g, long v) {
        ReseauBoutique.CANAL.sendToServer(new ActionEchange(g, v));
    }

    // ------------------------------------------------------------------ mise en page
    @Override
    protected void init() {
        Echelle.forcer(this);
        pw = Math.min(600, width - 16);
        ph = HAUTEUR;
        px = (width - pw) / 2;
        py = Math.max(0, (height - ph) / 2);
        cw = (pw - 2 * Ui.MARGE - 12) / 2;
        int bas = py + BOUTONS;
        pret = addRenderableWidget(new HzButton(px + pw / 2 - 134, bas, 130, 20, Component.empty(), Ui.OK, () -> action(ActionEchange.Genre.PRET, 0))
                .look(HzButton.Look.PRIMARY));
        annuler = addRenderableWidget(new HzButton(px + pw / 2 + 4, bas, 130, 20, Component.literal(t("annuler")), Ui.DANGER, () -> {
            action(ActionEchange.Genre.ANNULER, 0);
        }).danger());
        int fy = py + LIGNE_PB - 8, fin = px + Ui.MARGE + cw - 12;
        champPb = addRenderableWidget(new HzField(fin - 60 - 6 - 84, fy, 84, 16, 9, HzField.NOMBRE).suffix("PB").placeholder("0").accent(PB));
        champPb.setValue(etat.mesPb() > 0 ? String.valueOf(etat.mesPb()) : "");
        validerPb = addRenderableWidget(new HzButton(fin - 60, fy, 60, 16, Component.literal(t("valider")), PB, this::envoyerPb).look(HzButton.Look.OUTLINE));
        majBoutons();
    }

    private void envoyerPb() {
        String v = champPb.getValue().trim();
        long n = v.isEmpty() ? 0 : Long.parseLong(v);
        action(ActionEchange.Genre.PB, n);
        champPb.setFocused(false);
    }

    private void majBoutons() {
        if (pret == null) return;
        boolean libre = etat.phase() < 2;
        pret.setMessage(Component.literal(t(etat.monPret() ? "plus_pret" : "pret")));
        pret.active = libre;
        annuler.active = libre;
        champPb.active = libre && etat.sesPb() == 0;
        validerPb.active = champPb.active;
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if ((key == 257 || key == 335) && champPb.isFocused()) {
            envoyerPb();
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    /** Case n de l'inventaire dessiné : rangées 9 à 35 puis la barre (0 à 8), comme Minecraft. */
    private int caseInventaire(int n) {
        return n < 27 ? n + 9 : n - 27;
    }

    /** Bord gauche de l'inventaire : centré dans le panneau (18/11 : plus d'aide à sa droite). */
    private int inventaireX() {
        return px + (pw - 9 * INV) / 2;
    }

    private int[] posInventaire(int n) {
        int x0 = inventaireX(), y0 = py + INVENTAIRE;
        return new int[]{x0 + (n % 9) * INV, y0 + (n / 9) * INV + (n >= 27 ? 4 : 0)};
    }

    private int[] posOffre(int cote, int i) {
        int x0 = px + Ui.MARGE + cote * (cw + 12) + (cw - 9 * (CASE + ECART) + ECART) / 2;
        return new int[]{x0 + i * (CASE + ECART), py + OFFRE};
    }

    @Override
    public boolean mouseClicked(double mx, double my, int b) {
        if (b == 0 && Ui.surCroix(mx, my, px + pw - 22, py + 8)) {
            SonsUi.clic(0.6F);
            onClose();
            return true;
        }
        if (etat.phase() < 2 && !champPb.isMouseOver(mx, my)) {
            for (int n = 0; n < 36; n++) {
                int[] p = posInventaire(n);
                if (mx >= p[0] && mx < p[0] + INV - 1 && my >= p[1] && my < p[1] + INV - 1) {
                    int c = caseInventaire(n);
                    int deja = etat.mesCases().indexOf(c);
                    if (deja >= 0) action(ActionEchange.Genre.RETIRER, deja);
                    else if (!Minecraft.getInstance().player.getInventory().getItem(c).isEmpty()) action(ActionEchange.Genre.PROPOSER, c);
                    SonsUi.clic(0.6F);
                    return true;
                }
            }
            for (int i = 0; i < etat.mesObjets().size(); i++) {
                int[] p = posOffre(0, i);
                if (mx >= p[0] && mx < p[0] + CASE && my >= p[1] && my < p[1] + CASE) {
                    action(ActionEchange.Genre.RETIRER, i);
                    SonsUi.clic(0.6F);
                    return true;
                }
            }
        }
        return super.mouseClicked(mx, my, b);
    }

    @Override
    public void tick() {
        super.tick();
        majBoutons();
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void removed() {
        // fermé par le joueur (Échap) : l'échange est annulé ; le serveur refuse pendant l'exécution
        if (!fermeParServeur) action(ActionEchange.Genre.ANNULER, 0);
        Echelle.restaurer();
        super.removed();
    }

    // ------------------------------------------------------------------ dessin
    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        Font f = font;
        Ui.fond(g, width, height);
        Ui.glass(g, px, py, pw, ph);

        float dt = horloge.dt();
        Ui.titre(g, f, title.getString(), px + Ui.MARGE, py + 9);
        // mon solde et la croix
        Ui.croix(g, f, px + pw - 22, py + 8, Ui.surCroix(mx, my, px + pw - 22, py + 8));
        Component cs = Ui.lit(etat.monSolde() < 0 ? "— PB" : Ui.nombre(etat.monSolde()) + " PB", Ui.BOLD);
        int sw = f.width(cs) + 16, sx = px + pw - 30 - sw;
        Ui.soft(g, sx, py + 8, sw, 14, Ui.argb(PB, 30));
        Ui.softOutline(g, sx + 1, py + 9, sw - 2, 12, Ui.argb(PB, 110));
        g.drawString(f, cs, sx + 8, py + 11, Ui.argb(PB, 255), false);
        Ui.hairline(g, px + Ui.MARGE, px + pw - Ui.MARGE, py + 31, 0xFFFFFF, 40, false, true);

        ItemStack survole = ItemStack.EMPTY;
        // deux côtés
        for (int cote = 0; cote < 2; cote++) {
            boolean moi = cote == 0;
            int x = px + Ui.MARGE + cote * (cw + 12), y = py + COTES;
            Ui.soft(g, x, y, cw, COTE_H, Ui.argb(0xFFFFFF, 7));
            Ui.softOutline(g, x + 1, y + 1, cw - 2, COTE_H - 2, Ui.argb(0xFFFFFF, 26));
            String nom = moi ? t("toi") : etat.autre();
            boolean p = moi ? etat.monPret() : etat.sonPret();
            String chip = t(p ? "etat_pret" : "etat_attend");
            int chw = (int) Ui.spacedWidth(f, chip.toUpperCase(Locale.ROOT), Ui.SMALL, 0.6f) + 10;
            // nom coupe avant la pastille d'etat
            g.drawString(f, Ui.in(Component.literal(Ui.ellipsis(f, nom, Ui.BOLD, cw - 30 - chw)), Ui.BOLD), x + 12, y + 8, Ui.argb(Ui.TEXT, 255), false);
            Ui.chip(g, f, chip, x + cw - 12 - chw, y + 6, p ? Ui.OK : Ui.MUTED);
            java.util.List<ItemStack> objets = moi ? etat.mesObjets() : etat.sesObjets();
            for (int i = 0; i < ReseauBoutique.CASES_ECHANGE; i++) {
                int[] q = posOffre(cote, i);
                boolean sur = mx >= q[0] && mx < q[0] + CASE && my >= q[1] && my < q[1] + CASE;
                Ui.soft(g, q[0], q[1], CASE, CASE, Ui.argb(0xFFFFFF, sur && i < objets.size() ? 18 : 8));
                Ui.softOutline(g, q[0] + 1, q[1] + 1, CASE - 2, CASE - 2, Ui.argb(p ? Ui.OK : 0xFFFFFF, p ? 70 : 22));
                if (i < objets.size()) {
                    g.renderItem(objets.get(i), q[0] + 4, q[1] + 4);
                    g.renderItemDecorations(f, objets.get(i), q[0] + 4, q[1] + 4);
                    if (sur) survole = objets.get(i);
                }
            }
            // PB : le champ (et son bouton) de mon côté, le nombre de l'autre ; dessous, ce que la taxe laisse
            long donnes = moi ? etat.mesPb() : etat.sesPb();
            g.drawString(f, Ui.lit(t("pb_donnes"), Ui.FONT), x + 12, y + LIGNE_PB - COTES - 4, Ui.argb(Ui.MUTED, 255), false);
            if (!moi) {
                Component n = Ui.lit(Ui.nombre(donnes) + " PB", MONTANT);
                net(g, f, n, x + cw - 12 - f.width(n), y + LIGNE_PB - COTES - milieu(13), Ui.argb(donnes > 0 ? PB : Ui.MUTED, 255));
            }
            String note = !moi ? t("tu_recevras", Ui.nombre(donnes - donnes / 10)) : etat.sesPb() > 0 ? t("un_seul")
                    : donnes > 0 ? t("taxe_toi", etat.autre(), Ui.nombre(donnes - donnes / 10), Ui.nombre(donnes / 10)) : t("taxe_info");
            Component cn = Ui.lit(Ui.ellipsis(f, note, Ui.SMALL, cw - 24), Ui.SMALL);
            g.drawString(f, cn, moi ? x + 12 : x + cw - 12 - f.width(cn), y + NOTE - COTES - 3, Ui.argb(donnes > 0 ? PB : Ui.MUTED, 255), false);
        }

        // mon inventaire, centré
        Ui.section(g, f, t("inventaire"), inventaireX(), py + INVENTAIRE - 15, 9 * INV - 1);
        java.util.List<Integer> cases = etat.mesCases();
        net.minecraft.world.entity.player.Inventory inv = Minecraft.getInstance().player.getInventory();
        for (int n = 0; n < 36; n++) {
            int[] q = posInventaire(n);
            int c = caseInventaire(n);
            boolean propose = cases.contains(c), sur = mx >= q[0] && mx < q[0] + INV - 1 && my >= q[1] && my < q[1] + INV - 1;
            chaud[n] = Anim.lisser(chaud[n], sur ? 1 : 0, dt, 18f);
            Ui.soft(g, q[0], q[1], INV - 1, INV - 1, Ui.argb(propose ? PB : 0xFFFFFF, Math.round((propose ? 40 : 9) + 14 * chaud[n])));
            if (propose) Ui.softOutline(g, q[0] + 1, q[1] + 1, INV - 3, INV - 3, Ui.argb(PB, 140));
            ItemStack st = inv.getItem(c);
            if (!st.isEmpty()) {
                g.renderItem(st, q[0] + 2, q[1] + 2);
                g.renderItemDecorations(f, st, q[0] + 2, q[1] + 2);
                if (sur) survole = st;
            }
        }
        // message, compte à rebours
        long age = System.currentTimeMillis() - messageA;
        if (!message.isEmpty() && age < 5000) {
            Ui.centered(g, f, Ui.lit(Ui.ellipsis(f, texte(message).getString(), Ui.FONT, pw - 32), Ui.FONT), px + pw / 2f, py + MESSAGE - 7, Ui.argb(Ui.DANGER, 255));
        }
        super.render(g, mx, my, pt);
        if (etat.phase() == 1 || etat.phase() == 2) {
            // voile au-dessus des objets, que le jeu dessine plus près de l'écran
            g.pose().pushPose();
            g.pose().translate(0, 0, 300);
            g.fill(px + 1, py + COTES - 4, px + pw - 1, py + BOUTONS - 6, Ui.argb(Ui.VERRE, 200));
            String gros = etat.phase() == 1 ? String.valueOf(Math.max(1, (etat.reste() + 19) / 20)) : "…";
            Component compte = Ui.lit(gros, COMPTE);
            float milieu = py + (COTES + BOUTONS - 10) / 2f;
            Ui.centered(g, f, Ui.lit(t(etat.phase() == 1 ? "compte" : "execution"), Ui.BOLD), px + pw / 2f, milieu - 26, Ui.argb(Ui.TEXT, 255));
            net(g, f, compte, px + pw / 2f - f.width(compte) / 2f, milieu + 8 - milieu(33), Ui.argb(PB, 255));
            g.pose().popPose();
        }
        if (!survole.isEmpty()) g.renderTooltip(f, survole, mx, my);
    }

    // ------------------------------------------------------------------ texte à sa vraie taille, posé net
    /** Milieu des capitales sous le point de dessin, polices DM Sans du mod (décalage 1) : taille x 0,49309 - 1. */
    private static float milieu(float taille) {
        return taille * 0.49309f - 1f;
    }

    /** Texte dessiné à sa vraie taille, posé sur un point entier de l'écran ; (x, y) = point de dessin. */
    private static void net(GuiGraphics g, Font f, Component c, float x, float y, int argb) {
        g.pose().pushPose();
        Ui.placer(g, x, y);
        g.drawString(f, c, 0, 0, argb, false);
        g.pose().popPose();
    }
}
