package fr.heraliz.casino.client.screen;

import fr.heraliz.casino.block.entity.AtmBlockEntity;
import fr.heraliz.casino.economy.Chips;
import fr.heraliz.casino.item.ChipItem;
import fr.heraliz.casino.net.ActionPacket;
import fr.heraliz.casino.net.CasinoNet;
import fr.heraliz.casino.net.ComptePacket;
import fr.heraliz.grades.client.boutique.Boutons;
import fr.heraliz.grades.client.boutique.Trace;
import fr.heraliz.grades.client.boutique.Trace.P;
import fr.heraliz.grades.client.kit.Echelle;
import fr.heraliz.grades.client.kit.SonsUi;
import fr.heraliz.grades.client.kit.Ui;
import fr.heraliz.noyau.client.kit.Noms;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.nbt.TagParser;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import static fr.heraliz.grades.client.boutique.Trace.a;

/**
 * Écran du distributeur de capsules (« ATM », 27/10) : canevas de 640 x 360 unités (échelle forcée par {@link Echelle}),
 * polices à leur vraie taille.
 * <p>23/12 (« plus propres, belles, smooth, compréhensibles ») : un panneau au lieu de quatre cartes sur tout l'écran. À
 * gauche ce qu'on a sur soi et « Déposer », à droite le compte et « Retirer » : chaque bouton est sous le nombre qu'il fait
 * baisser, et les deux nombres glissent vers leur nouvelle valeur. Dessous, une ligne (le résultat de l'opération, sinon à
 * quoi servent le compte et les capsules sur soi) et les derniers mouvements. Croix de la charte, plus de touches en pied.
 * <p>Il n'affiche que ce que le serveur envoie (ComptePacket) : chaque opération part au serveur, qui décide de tout et
 * renvoie le résultat, écrit ici (jamais dans le chat). Mesures recopiées dans outils/maquette_atm.py, qui contrôle les
 * trois langues : changer l'un, c'est changer l'autre.
 */
public final class AtmScreen extends Screen {
    // ------------------------------------------------------------------ mesures
    /** Canevas, panneau, puis colonnes (deux cartes de même largeur) et hauteurs des trois bandes. */
    private static final int GW = 640, GH = 360, PX = 40, PY = 24, PW = 560, PH = 312, X0 = PX + 16, X1 = PX + PW - 16, LC = 258;
    private static final float YC = PY + 52, HC = 122, YL = PY + 182, YM = PY + 207, RANG = 14.6F;
    private static final int VISIBLES = 5;
    private static final int TEXTE = 0xECEEF2, GRIS = 0xA3A9B5, PALE = 0x7E8591, LIGNE = 0x2C313B, BORD = 0x3E4450, OR = 0xE7C15A, VERT = 0x5FD08A,
            ROUGE = 0xFF6B6B;
    private static final P SOUS = Trace.p("bq_petit", 6.5F, 1F), LABEL = Trace.p("hv_onglet", 6, 0.9F), TXT = Trace.p("bq_texte", 7.5F, 0),
            GRAS = Trace.p("bq_texte_gras", 7.5F, 0), PETIT = Trace.p("bq_petit", 6.5F, 0), GRAND = Trace.p("bq_bouton", 9, 0),
            CHIFFRE = Trace.p("bq_titre", 13, 0);
    private static final long[] DEPOTS = {100, 500, 1000}, RETRAITS = {100, 1000, 5000};
    private static final ResourceLocation[] CAPSULES = {image(1), image(5), image(10)};
    /** Chiffres tapes, au plus. */
    private static final int MAX_CHIFFRES = 10;
    /** Durée d'affichage du résultat d'une opération (ms). */
    private static final long MESSAGE_MS = 7000;

    private final AtmBlockEntity be;
    private final long ouvertA = System.currentTimeMillis();
    private int ox, oy, sx, sy;
    private final List<Zone> zones = new ArrayList<>();
    /** Champ actif : 0 aucun, 1 deposer, 2 retirer. */
    private int champ;
    private final StringBuilder saisieDepot = new StringBuilder(), saisieRetrait = new StringBuilder();
    /** Operation envoyee, en attente de la reponse du serveur (ms ; 0 : rien). */
    private long envoiA;
    /** Champ dont le nombre a ete envoye (0 : un bouton) : efface si l'operation reussit. */
    private int envoiChamp;
    private final Map<String, String> noms = new HashMap<>();
    private final Boutons boutons = new Boutons();
    /** Nombres affichés : ils rejoignent la vraie valeur en douceur (-1 : pas encore vus). */
    private final double[] glisse = {-1, -1};
    /** Premier mouvement affiché (molette). */
    private int defile;

    private record Zone(float x, float y, float w, float h, Runnable action) {
        boolean dedans(double mx, double my) {
            return mx >= x && mx < x + w && my >= y && my < y + h;
        }
    }

    public AtmScreen(AtmBlockEntity be) {
        super(Component.translatable("screen.heralizcasino.atm.titre"));
        this.be = be;
    }

    private static String t(String cle, Object... args) {
        return Component.translatable("screen.heralizcasino.atm." + cle, args).getString();
    }

    private static String nombre(long v) {
        return Chips.format(v);
    }

    private static ResourceLocation image(int valeur) {
        return new ResourceLocation("heralizcasino", "textures/item/jeton_" + valeur + ".png");
    }

    // ------------------------------------------------------------------ cycle
    @Override
    protected void init() {
        Echelle.forcer(this, PW, PH);
        ox = (width - GW) / 2;
        oy = (height - GH) / 2;
        if (envoiA == 0 && minecraft != null && minecraft.player != null) {
            // le serveur renvoie le compte a jour (derniers mouvements compris)
            CasinoNet.CHANNEL.sendToServer(new ActionPacket(be.getBlockPos(), AtmBlockEntity.ACTION_OUVRIR, new long[0]));
        }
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

    @Override
    public void tick() {
        Minecraft mc = minecraft;
        if (mc == null || mc.player == null || mc.level == null || be.isRemoved() || mc.level.getBlockEntity(be.getBlockPos()) != be
                || !be.isNear(mc.player)) {
            onClose();
            return;
        }
        // reponse recue : l'operation est finie ; reussie, le nombre tape est efface
        if (envoiA != 0 && ComptePacket.clientMessageA >= envoiA) {
            if (ComptePacket.clientMessageOk && envoiChamp != 0) saisie(envoiChamp).setLength(0);
            envoiA = 0;
        } else if (envoiA != 0 && System.currentTimeMillis() - envoiA > 4000) {
            envoiA = 0;
        }
    }

    private boolean enAttente() {
        return envoiA != 0;
    }

    private StringBuilder saisie(int c) {
        return c == 2 ? saisieRetrait : saisieDepot;
    }

    private static long valeur(StringBuilder s) {
        if (s.length() == 0) return 0;
        try {
            return Long.parseLong(s.toString());
        } catch (NumberFormatException e) {
            return 0;
        }
    }

    // ------------------------------------------------------------------ operations
    private void envoyer(int action, long n, int depuisChamp) {
        if (enAttente() || !ComptePacket.clientActif) return;
        if (action == AtmBlockEntity.ACTION_RETIRER && n <= 0) return;
        envoiA = System.currentTimeMillis();
        envoiChamp = depuisChamp;
        SonsUi.clic(0.8F);
        CasinoNet.CHANNEL.sendToServer(new ActionPacket(be.getBlockPos(), action, new long[]{Math.max(0, n)}));
    }

    private void valider(int c) {
        long n = valeur(saisie(c));
        if (n <= 0) return;
        envoyer(c == 2 ? AtmBlockEntity.ACTION_RETIRER : AtmBlockEntity.ACTION_DEPOSER, n, c);
    }

    @Override
    public boolean mouseClicked(double mx, double my, int b) {
        if (b == 0) {
            double x = mx - ox, y = my - oy;
            for (int i = zones.size() - 1; i >= 0; i--) {
                if (zones.get(i).dedans(x, y)) {
                    zones.get(i).action().run();
                    return true;
                }
            }
            champ = 0;
        }
        return super.mouseClicked(mx, my, b);
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if ((key == 257 || key == 335) && champ != 0) {
            valider(champ);
            return true;
        }
        if (key == 259 && champ != 0) {
            StringBuilder s = saisie(champ);
            if (s.length() > 0) s.setLength(s.length() - 1);
            return true;
        }
        if (key == 258) {
            champ = champ == 1 ? 2 : 1;
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    @Override
    public boolean charTyped(char c, int mods) {
        if (champ != 0 && c >= '0' && c <= '9') {
            StringBuilder s = saisie(champ);
            if (s.length() == 0 && c == '0') return true;
            if (s.length() < MAX_CHIFFRES) s.append(c);
            return true;
        }
        return super.charTyped(c, mods);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        defile = Math.max(0, Math.min(Math.max(0, ComptePacket.clientMouvements.size() - VISIBLES), defile + (delta < 0 ? 1 : -1)));
        return true;
    }

    private void zone(float x, float y, float w, float h, Runnable r) {
        zones.add(new Zone(x, y, w, h, r));
    }

    private boolean survol(float x, float y, float w, float h) {
        double mx = sx - ox, my = sy - oy;
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }

    // ------------------------------------------------------------------ dessin
    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        sx = mx;
        sy = my;
        zones.clear();
        float dt = boutons.avancer();
        Trace.voile(g, width, height);
        g.pose().pushPose();
        g.pose().translate(ox, oy, 0);
        Font f = font;
        Ui.glass(g, PX, PY, PW, PH, 222);
        entete(g, f);
        long[] surToi = surToi();
        surToi(g, f, X0, surToi, glisser(0, surToi[3], dt));
        compte(g, f, X1 - LC, glisser(1, ComptePacket.clientSolde, dt));
        ligne(g, f);
        mouvements(g, f);
        g.pose().popPose();
    }

    /** Le nombre affiché se rapproche de {@code cible} (à peu près un quart de seconde). */
    private long glisser(int i, long cible, float dt) {
        double v = glisse[i];
        v = v < 0 ? cible : v + (cible - v) * (1 - Math.exp(-14 * dt));
        if (Math.abs(cible - v) < 0.5) v = cible;
        glisse[i] = v;
        return Math.round(v);
    }

    /** Capsules portées : nombre de capsules de 1, de 5, de 10, puis leur valeur totale. */
    private long[] surToi() {
        long[] n = new long[4];
        if (minecraft == null || minecraft.player == null) return n;
        Inventory inv = minecraft.player.getInventory();
        for (int i = 0; i < inv.getContainerSize(); i++) {
            ItemStack s = inv.getItem(i);
            if (s.getItem() instanceof ChipItem c) {
                int k = Chips.indexOf(c.value);
                if (k < 0) continue;
                n[k] += s.getCount();
                n[3] += (long) c.value * s.getCount();
            }
        }
        return n;
    }

    private static void cadre(GuiGraphics g, float x, float y, float w, float h) {
        Trace.rect(g, x, y, x + w, y + h, a(0xFFFFFF, 7));
        Trace.bord(g, x, y, w, h, 1 / 3F, a(LIGNE, 255));
    }

    private static void filet(GuiGraphics g, float x0, float x1, float y) {
        Trace.rect(g, x0, y, x1, y + 1 / 3F, a(LIGNE, 255));
    }

    private void bouton(GuiGraphics g, Font f, String nom, float x, float y, float w, float h, String s, boolean actif, boolean plein, Runnable r) {
        boutons.dessiner(g, f, nom, x, y, w, h, s, actif, plein, OR, survol(x, y, w, h));
        if (actif) zone(x, y, w, h, r);
    }

    private void entete(GuiGraphics g, Font f) {
        Ui.titre(g, f, t("titre"), X0, PY + 9);
        Trace.m(g, f, t("sous_titre"), X0, PY + 31, SOUS, a(GRIS, 255), 400);
        int cx = PX + PW - 22, cy = PY + 8;
        Ui.croix(g, f, cx, cy, Ui.surCroix(sx - ox, sy - oy, cx, cy));
        zone(cx - 1, cy - 1, 16, 16, this::onClose);
        filet(g, PX + 8, PX + PW - 8, PY + 44);
    }

    /** Haut d'une carte : son nom, le grand nombre et « capsules » (l'icône, à gauche, est posée par l'appelant). */
    private void montant(GuiGraphics g, Font f, float x, String nom, String valeur) {
        cadre(g, x, YC, LC, HC);
        Trace.m(g, f, nom, x + 12, YC + 11, LABEL, a(GRIS, 255), LC - 24);
        String unite = t("capsules");
        float wu = Trace.largeur(f, unite, GRAND) + 4;
        float w = Trace.m(g, f, valeur, x + 44, YC + 27, CHIFFRE, a(0xFFFFFF, 255), LC - 56 - wu);
        Trace.texte(g, f, unite, x + 48 + w, YC + 27 + CHIFFRE.cap() / 2 - GRAND.cap(), GRAND, a(OR, 255));
        filet(g, x + 12, x + LC - 12, YC + 52);
    }

    /** Ce qu'on porte : total, nombre de capsules de chaque sorte, et déposer. */
    private void surToi(GuiGraphics g, Font f, float x, long[] n, long affiche) {
        montant(g, f, x, t("sur_toi"), nombre(affiche));
        Trace.image(g, CAPSULES[2], x + 14, YC + 20, 21, 21, 1);
        float cx = x + 44;
        for (int k = 2; k >= 0; k--) {
            Trace.image(g, CAPSULES[k], cx, YC + 37, 8, 8, n[k] > 0 ? 1 : 0.45F);
            cx += 10.5F;
            cx += Trace.m(g, f, "× " + nombre(n[k]), cx, YC + 41, PETIT, a(n[k] > 0 ? TEXTE : PALE, 255), 0) + 9;
        }
        boolean ouvert = ouvert();
        long porte = n[3];
        Trace.m(g, f, t("deposer"), x + 12, YC + 62, LABEL, a(GRIS, 255), LC - 24);
        float bw = 45, bx = x + 12, by = YC + 70;
        for (long v : DEPOTS) {
            bouton(g, f, "d" + v, bx, by, bw, 18, nombre(v), ouvert && porte >= v, false, () -> envoyer(AtmBlockEntity.ACTION_DEPOSER, v, 0));
            bx += bw + 4;
        }
        bouton(g, f, "tout", bx, by, x + LC - 12 - bx, 18, t("tout_deposer"), ouvert && porte > 0, true, () -> envoyer(AtmBlockEntity.ACTION_DEPOSER, 0, 0));
        saisie(g, f, x, 1, ouvert);
    }

    /** Le compte : solde, gardé même en cas de mort, et retirer. */
    private void compte(GuiGraphics g, Font f, float x, long affiche) {
        montant(g, f, x, t("sur_ton_compte"), ComptePacket.clientActif ? nombre(affiche) : "—");
        Pictogrammes.dessiner(g, Pictogrammes.COFFRE, x + 13, YC + 19, 23, a(OR, 255));
        Pictogrammes.dessiner(g, Pictogrammes.BOUCLIER, x + 44, YC + 36.5F, 9, a(VERT, 255));
        Trace.m(g, f, t("garde"), x + 56, YC + 41, PETIT, a(GRIS, 255), LC - 68);
        boolean ouvert = ouvert();
        long solde = ComptePacket.clientSolde;
        Trace.m(g, f, t("retirer"), x + 12, YC + 62, LABEL, a(GRIS, 255), LC - 24);
        float bw = (LC - 24 - 2 * 4) / 3F, bx = x + 12;
        for (long v : RETRAITS) {
            bouton(g, f, "r" + v, bx, YC + 70, bw, 18, nombre(v), ouvert && solde >= v, false, () -> envoyer(AtmBlockEntity.ACTION_RETIRER, v, 0));
            bx += bw + 4;
        }
        saisie(g, f, x, 2, ouvert);
    }

    /** Boutons allumés : pendant l'aller-retour habituel avec le serveur ils ne s'éteignent pas (un clic ne fait rien clignoter). */
    private boolean ouvert() {
        return ComptePacket.clientActif && (!enAttente() || System.currentTimeMillis() - envoiA < 600);
    }

    /** Champ du nombre tapé (un clic : il prend le clavier) et son « OK ». */
    private void saisie(GuiGraphics g, Font f, float carte, int quel, boolean actif) {
        float x = carte + 12, y = YC + 92, w = LC - 24 - 38, h = 18;
        StringBuilder s = saisie(quel);
        boolean prend = champ == quel && actif, dessus = actif && survol(x, y, w, h);
        Trace.rect(g, x, y, x + w, y + h, a(0, 100));
        Trace.bord(g, x, y, w, h, prend ? 2 / 3F : 1 / 3F, a(prend ? OR : dessus ? GRIS : BORD, 255));
        float tw = 0;
        if (s.length() > 0) tw = Trace.m(g, f, nombre(valeur(s)), x + 7, y + h / 2, GRAS, a(TEXTE, 255), w - 26);
        else if (!prend) Trace.m(g, f, t("autre_nombre"), x + 7, y + h / 2, TXT, a(PALE, 255), w - 26);
        if (prend && (System.currentTimeMillis() / 500) % 2 == 0) Trace.rect(g, x + 8 + tw, y + 4, x + 8.67F + tw, y + h - 4, a(OR, 255));
        Trace.image(g, CAPSULES[2], x + w - 16, y + 4, 10, 10, actif ? 1 : 0.45F);
        if (actif) zone(x, y, w, h, () -> champ = quel);
        bouton(g, f, "ok" + quel, x + w + 4, y, 34, h, t("ok"), actif && valeur(s) > 0, false, () -> valider(quel));
    }

    /** Une ligne sous les cartes : le résultat de l'opération pendant 7 s, sinon à quoi servent les deux nombres du haut. */
    private void ligne(GuiGraphics g, Font f) {
        long age = System.currentTimeMillis() - ComptePacket.clientMessageA;
        Component msg = ComptePacket.clientMessage;
        float al = msg != null && ComptePacket.clientMessageA >= ouvertA && age < MESSAGE_MS ? Math.min(1, Math.min(age / 120F, (MESSAGE_MS - age) / 400F)) : 0;
        float cy = YL + 8.5F;
        if (al < 1) {
            boolean paie = ComptePacket.clientActif && ComptePacket.clientPaiement;
            String s = enAttente() ? t("attente") : t(!ComptePacket.clientActif ? "compte_ferme" : paie ? "usage" : "caisse_non");
            int c = paie || enAttente() ? GRIS : ROUGE;
            Trace.m(g, f, s, X0 + 12, cy, PETIT, a(c, 255 * (1 - al)), X1 - X0 - 24);
        }
        if (al > 0) {
            int c = ComptePacket.clientMessageOk ? VERT : ROUGE;
            Trace.rect(g, X0, YL, X1, YL + 17, a(c, 34 * al));
            Trace.bord(g, X0, YL, X1 - X0, 17, 1 / 3F, a(c, 150 * al));
            Pictogrammes.dessiner(g, ComptePacket.clientMessageOk ? Pictogrammes.COCHE : Pictogrammes.ALERTE, X0 + 11, cy - 5, 10, a(c, 255 * al));
            Trace.m(g, f, msg.getString(), X0 + 26, cy, GRAS, a(TEXTE, Math.max(20, 255 * al)), X1 - X0 - 38);
        }
    }

    private void mouvements(GuiGraphics g, Font f) {
        float h = 93;
        cadre(g, X0, YM, X1 - X0, h);
        Trace.m(g, f, t("mouvements"), X0 + 12, YM + 10.5F, LABEL, a(GRIS, 255), X1 - X0 - 24);
        List<ComptePacket.Mouvement> l = ComptePacket.clientMouvements;
        float cx = (X0 + X1) / 2F;
        if (!ComptePacket.clientActif) {
            // la ligne du dessus dit déjà que le compte est fermé
            Pictogrammes.dessiner(g, Pictogrammes.CADENAS, cx - 12, YM + 36, 24, a(PALE, 255));
            return;
        }
        if (l.isEmpty()) {
            Pictogrammes.dessiner(g, Pictogrammes.HORLOGE, cx - 9, YM + 30, 18, a(PALE, 255));
            Trace.c(g, f, t("aucun_mouvement"), cx, YM + 60, TXT, a(GRIS, 255), X1 - X0 - 24);
            return;
        }
        long passe = Math.max(0, (System.currentTimeMillis() - ComptePacket.clientRecu) / 1000);
        defile = Math.max(0, Math.min(Math.max(0, l.size() - VISIBLES), defile));
        for (int i = 0; i < VISIBLES && defile + i < l.size(); i++) {
            ComptePacket.Mouvement m = l.get(defile + i);
            int c = m.n() > 0 ? VERT : m.genre().equals("retrait") ? OR : ROUGE;
            float y = YM + 18 + i * RANG, cy = y + RANG / 2;
            filet(g, X0 + 12, X1 - 12, y);
            Trace.m(g, f, (m.n() > 0 ? "+" : "−") + nombre(Math.abs(m.n())), X0 + 12, cy, GRAS, a(c, 255), 66);
            Trace.m(g, f, libelle(m), X0 + 84, cy, TXT, a(TEXTE, 255), X1 - X0 - 84 - 100);
            Trace.d(g, f, quand(m.age() + passe), X1 - 12, cy, PETIT, a(GRIS, 255), 84);
        }
        if (l.size() > VISIBLES) {
            float ht = VISIBLES * RANG, p = ht * VISIBLES / l.size(), y = YM + 18 + (ht - p) * defile / (l.size() - VISIBLES);
            Trace.rect(g, X1 - 4, y, X1 - 2.33F, y + p, a(0xFFFFFF, 90));
        }
    }

    /** Ce qu'est un mouvement, dans la langue du joueur ; l'objet de la caisse par son vrai nom. */
    private String libelle(ComptePacket.Mouvement m) {
        String d = m.detail();
        return switch (m.genre()) {
            case "depot", "retrait", "entree", "staff", "wipe", "gain", "mise", "plein" -> t("genre." + m.genre());
            case "caisse" -> d.isEmpty() ? t("genre.caisse_seul") : t("genre.caisse", nomObjet(d));
            case "rendu" -> d.isEmpty() ? t("genre.rendu_seul") : t("genre.rendu", nomObjet(d));
            default -> t("genre.autre");
        };
    }

    /** « identifiant [NBT] » d'un objet de la caisse -> son nom ; sinon (nom d'un encaissement) le texte tel quel. */
    private String nomObjet(String d) {
        return noms.computeIfAbsent(d, k -> {
            int sp = k.indexOf(' ');
            String id = sp < 0 ? k : k.substring(0, sp);
            ResourceLocation rl = id.indexOf(':') > 0 ? ResourceLocation.tryParse(id) : null;
            Item it = rl == null ? null : ForgeRegistries.ITEMS.getValue(rl);
            if (it == null || it == Items.AIR) return k;
            ItemStack s = new ItemStack(it);
            if (sp > 0) {
                try {
                    s.setTag(TagParser.parseTag(k.substring(sp + 1)));
                } catch (Exception ignore) {
                }
            }
            return Noms.de(s);
        });
    }

    private static String quand(long s) {
        if (s < 60) return t("quand.instant");
        if (s < 3600) return t("quand.minutes", s / 60);
        if (s < 86400) return t("quand.heures", s / 3600);
        if (s < 2 * 86400) return t("quand.hier");
        return t("quand.jours", s / 86400);
    }
}
