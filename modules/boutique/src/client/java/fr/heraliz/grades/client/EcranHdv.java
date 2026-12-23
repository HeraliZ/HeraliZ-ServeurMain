package fr.heraliz.grades.client;

import fr.heraliz.grades.client.boutique.Trace;
import fr.heraliz.grades.client.boutique.Trace.P;
import fr.heraliz.grades.client.kit.Echelle;
import fr.heraliz.grades.client.kit.SonsUi;
import fr.heraliz.grades.client.kit.Ui;
import fr.heraliz.grades.hdv.RegleHdv;
import fr.heraliz.grades.reseau.ReseauHdv;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.registries.ForgeRegistries;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

import static fr.heraliz.grades.client.boutique.Trace.a;

/**
 * Hôtel des ventes (Grades 2.9.0), d'après les maquettes validées le 28/10 ({@code maquettes/hotel_ventes/}, 1920 x 1080 :
 * toutes les mesures divisées par 3 sur le canevas 640 x 360 forcé par {@link Echelle}). Onglets Acheter (filtres, liste
 * paginée par le serveur, détail de l'offre, achat en deux clics dans la monnaie choisie), Vendre (case de l'inventaire,
 * prix en hérals toujours et prix en PB en plus si on veut, durée, taxe de mise en vente montrée puis confirmée par un
 * second clic),
 * Mes ventes (en cours, vendues, expirées, à récupérer). Textes DM Sans à leur vraie taille ({@link Trace}, une police par
 * taille), posés sur un point de l'écran. L'écran ne décide rien : il envoie des identifiants et un prix, le serveur relit.
 * <p>
 * 18/11 (retour du propriétaire : « pas besoin d'avoir autant de texte, c'est très intuitif ») : plus de pied (touches et
 * notes) ni de phrases d'aide (étapes 1 et 2, objets grisés, « clique un objet », « deuxième clic »…) ; le message de la
 * dernière action s'affiche à droite des onglets ; le panneau perd sa bande du bas (560 x 310, recentré) ; la taxe de mise
 * en vente se dit « non remboursable » sur sa ligne (c'était la note du pied).
 * <p>
 * 23/12 (« plus propres, belles, smooth, compréhensibles ») : tous les textes ont grandi d'un cran (les plus petits faisaient
 * 3,7 et 5 unités), titre et croix de la charte, trait d'onglet qui glisse, flèches de page (il fallait deviner la molette),
 * cases de l'inventaire plus grandes, liste vide avec un bouton « Vendre » au lieu de deux cadres vides, formulaire de vente
 * visible (éteint) avant même d'avoir choisi l'objet.
 */
public final class EcranHdv extends Screen {
    private static final int GW = 640, GH = 360;
    private static final int OR = 0xE7C15A, OR_SOMBRE = 0x3A321A, TEXTE = 0xECEEF2, GRIS = 0xA3A9B5, LIGNE = 0x2C313B, CLAIR = 0xD5D8DE,
            BORD = 0x3E4450, PB_C = 0xA970FF, ROUGE = 0xFF6B6B, VERT = 0x5FD08A, BLEU = 0x6FA8FF, FOND = 0x0E1014, NUIT = 0x07080B, PALE = 0x7E8591;
    private static final int[] RARETE = {0xB9BEC6, 0x5FD08A, 0x5AA9FF, 0xB57BFF, 0xF2B83A, 0xFF5A4E};
    private static final int SANS_RARETE = 0xB9BEC6;

    /** Polices à leur vraie taille (em) : rien sous 6 (sauf « PB » dans son badge). */
    private static final P SOUS = Trace.p("bq_petit", 6.5F, 1F), TXT = Trace.p("bq_texte", 7.5F, 0), GRAS = Trace.p("bq_texte_gras", 7.5F, 0),
            ONGLET = Trace.p("bq_mini", 6.5F, 1.33F), LABEL = Trace.p("hv_onglet", 6, 0.9F), PETIT = Trace.p("bq_petit", 6.5F, 0),
            GRAND = Trace.p("bq_bouton", 9, 0), RARE = Trace.p("hv_onglet", 6, 1), BADGE = Trace.p("hv_label", 5, 0), PASTILLE = Trace.p("hv_onglet", 6, 0),
            COMPTE = Trace.p("bq_mini", 6.5F, 0);
    /** Libellé d'un bouton : le plus espacé qui tient. */
    private static final P[] BOUTON = {Trace.p("bq_mini", 6.5F, 1.4F), Trace.p("bq_mini", 6.5F, 0.8F), Trace.p("bq_mini", 6.5F, 0.3F), Trace.p("hv_onglet", 6, 0.2F)};
    /** Haut et bas du contenu sous les onglets. */
    private static final float Y0 = 92, Y1 = 316;

    private static final ResourceLocation TEX_PIECE = new ResourceLocation("heraliz_grades", "textures/gui/boutique/piece.png");

    private ReseauHdv.Etat etat;
    private ReseauHdv.Page page;
    private List<ReseauHdv.LigneMv> mes = new ArrayList<>();
    private int onglet;
    // filtres de la liste
    private String recherche = "";
    private List<String> idsRecherche = new ArrayList<>();
    private int categorie, devise, tri, numPage;
    private long rechercheChangeeA = -1, dernierePage, derniereMes;
    private String choisie;
    private String armee;
    private long armeeA;
    private boolean attente;
    // vendre
    /** deviseVente : hérals seuls ({@link RegleHdv#HERALS}) ou hérals + PB ({@link RegleHdv#PB}). */
    private int slot = -1, deviseVente = RegleHdv.HERALS, duree = -1;
    private String prix = "", prixPb = "";
    private int focus;   // 0 rien, 1 recherche, 2 prix en hérals, 3 prix en PB
    /** Mise en vente armée par un premier clic (taxe montrée sur le bouton) : case, prix, durée ; second clic dans les 5 s. */
    private String venteArmee;
    private long venteArmeeA;
    /** Monnaie choisie pour payer l'offre choisie (si elle a les deux prix). */
    private int devisePaie = RegleHdv.HERALS;
    private int defile;
    // message de la dernière action
    private String message = "";
    private boolean messageOk;
    private long messageA;
    private int ox, oy, sx, sy;
    private final List<Zone> zones = new ArrayList<>();
    /** Temps réel : trait de l'onglet actif, survol des boutons (un par nom). */
    private final Anim.Horloge horloge = new Anim.Horloge();
    private final Map<String, float[]> survols = new HashMap<>();
    private float dt, traitX, traitW = -1;

    private record Zone(float x, float y, float w, float h, Runnable action) {
        boolean dedans(double mx, double my) {
            return mx >= x && mx < x + w && my >= y && my < y + h;
        }
    }

    private EcranHdv(ReseauHdv.Etat e) {
        super(Component.translatable("gui.heraliz_grades.hdv.titre"));
        etat = e;
    }

    // ------------------------------------------------------------------ réception
    public static void recevoir(ReseauHdv.Etat e) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.screen instanceof EcranHdv h) {
            h.etat = e;
            h.attente = false;
            if (!e.message().isEmpty()) {
                h.message = e.message();
                h.messageOk = e.ok();
                h.messageA = System.currentTimeMillis();
                h.armee = null;
                if (e.ok()) SonsUi.ouvrir(0.7F);
                if (h.onglet == 0) h.demanderPage();
                h.venteArmee = null;
                if (e.ok() && (e.message().startsWith("en_vente"))) {
                    h.slot = -1;
                    h.prix = "";
                    h.prixPb = "";
                }
            }
        } else if (e.ouvrir()) {
            SonsUi.ouvrir(0.6F);
            EcranHdv h = new EcranHdv(e);
            mc.setScreen(h);
            h.demanderPage();
        }
    }

    public static void recevoirPage(ReseauHdv.Page p) {
        if (Minecraft.getInstance().screen instanceof EcranHdv h) {
            h.page = p;
            h.numPage = p.page();
            if (h.choisie != null && p.lignes().stream().noneMatch(l -> l.id().equals(h.choisie))) h.choisie = null;
            if (h.choisie == null && !p.lignes().isEmpty()) h.choisie = p.lignes().get(0).id();
        }
    }

    public static void recevoirMes(ReseauHdv.MesVentes m) {
        if (Minecraft.getInstance().screen instanceof EcranHdv h) {
            h.mes = m.lignes();
            h.attente = false;
        }
    }

    // ------------------------------------------------------------------ demandes
    private void demanderPage() {
        dernierePage = System.currentTimeMillis();
        ReseauHdv.CANAL.sendToServer(new ReseauHdv.Liste(recherche, idsRecherche, categorie, devise, tri, numPage));
    }

    private void demanderMes() {
        derniereMes = System.currentTimeMillis();
        action(ReseauHdv.MES_VENTES, "");
    }

    /** Action sans prix (mes ventes, fermer, retirer, récupérer). */
    private static void action(int type, String id) {
        ReseauHdv.CANAL.sendToServer(new ReseauHdv.Action(type, id, 0, 0, 0, 0, 0, 0, 0));
    }

    /** Objets dont le nom, dans la langue du joueur, contient la recherche (le serveur ne connaît pas les traductions). */
    private static List<String> objetsQuiCorrespondent(String q) {
        List<String> r = new ArrayList<>();
        if (q.length() < 2) return r;
        for (Item it : ForgeRegistries.ITEMS) {
            String n = RegleHdv.normaliser(new ItemStack(it).getHoverName().getString());
            if (n.contains(q)) {
                ResourceLocation id = ForgeRegistries.ITEMS.getKey(it);
                if (id != null) r.add(id.toString());
                if (r.size() >= 64) break;
            }
        }
        return r;
    }

    // ------------------------------------------------------------------ outils
    private static String t(String cle, Object... args) {
        return Component.translatable("gui.heraliz_grades.hdv." + cle, args).getString();
    }

    private static String nombre(long v) {
        // les polices de la boutique n'ont pas l'espace fine de Ui.nombre
        return Ui.nombre(v).replace('\u202f', '\u00a0');
    }

    private static int couleur(int rarete) {
        return rarete < 0 || rarete >= RARETE.length ? SANS_RARETE : RARETE[rarete];
    }

    private static String nom(ItemStack st) {
        String n = ChatFormatting.stripFormatting(st.getHoverName().getString());
        return n == null ? "" : n;
    }

    private static String duree(long ms) {
        long min = Math.max(1, ms / 60_000);
        if (min >= 60) return t("heures", min / 60);
        return t("minutes", min);
    }

    private static String devise(int d) {
        return d == RegleHdv.PB ? "PB" : t("herals");
    }

    private void zone(float x, float y, float w, float h, Runnable r) {
        zones.add(new Zone(x, y, w, h, r));
    }

    private boolean survol(float x, float y, float w, float h) {
        double mx = sx - ox, my = sy - oy;
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }

    // ------------------------------------------------------------------ écran
    @Override
    protected void init() {
        // 18/11 : la vraie taille du panneau (560 x 310) : il peut grandir d'un quart ou deux dans une grande fenêtre
        Echelle.forcer(this, 560, 310);
        ox = (width - GW) / 2;
        // 18/11 : panneau de 20 à 330 sur le canevas (plus de pied) : décalé de 5 pour rester au milieu de l'écran
        oy = (height - GH) / 2 + 5;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void removed() {
        Echelle.restaurer();
        action(ReseauHdv.FERMER, "");
        super.removed();
    }

    @Override
    public void tick() {
        long now = System.currentTimeMillis();
        if (rechercheChangeeA > 0 && now - rechercheChangeeA > 300) {
            rechercheChangeeA = -1;
            idsRecherche = objetsQuiCorrespondent(RegleHdv.normaliser(recherche).trim());
            numPage = 0;
            demanderPage();
        }
        if (onglet == 0 && now - dernierePage > 10_000) demanderPage();
        if (onglet == 2 && now - derniereMes > 10_000) demanderMes();
        if (slot >= 0 && Minecraft.getInstance().player != null && Minecraft.getInstance().player.getInventory().getItem(slot).isEmpty()) slot = -1;
        if (slot < 0 && focus >= 2) focus = 0;   // plus d'objet : le formulaire est éteint, rien ne s'y écrit
    }

    private void changerOnglet(int o) {
        if (onglet == o) return;
        onglet = o;
        focus = o == 1 && slot >= 0 ? 2 : 0;
        armee = null;
        defile = 0;
        SonsUi.clic(0.6F);
        if (o == 0) demanderPage();
        if (o == 2) demanderMes();
    }

    @Override
    public boolean mouseClicked(double mx, double my, int b) {
        if (b == 0) {
            double x = mx - ox, y = my - oy;
            int avant = focus;
            for (int i = zones.size() - 1; i >= 0; i--) {
                if (zones.get(i).dedans(x, y)) {
                    zones.get(i).action().run();
                    return true;
                }
            }
            if (avant == focus) focus = 0;
        }
        return super.mouseClicked(mx, my, b);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        if (delta == 0) return false;
        if (onglet == 0 && page != null) {
            int p = Math.max(0, Math.min(page.pages() - 1, numPage + (delta < 0 ? 1 : -1)));
            if (p != numPage) {
                numPage = p;
                SonsUi.clic(0.5F);
                demanderPage();
            }
            return true;
        }
        if (onglet == 2) {
            defile = Math.max(0, Math.min(Math.max(0, mes.size() - 6), defile + (delta < 0 ? 1 : -1)));
            return true;
        }
        return super.mouseScrolled(mx, my, delta);
    }

    @Override
    public boolean charTyped(char c, int mods) {
        if (focus == 1 && recherche.length() < 32 && c >= ' ' && c != 127 && c != '§') {
            recherche += c;
            rechercheChangeeA = System.currentTimeMillis();
            return true;
        }
        if (focus == 2 && c >= '0' && c <= '9' && prix.length() < 9) {
            prix = prix.equals("0") ? String.valueOf(c) : prix + c;
            return true;
        }
        if (focus == 3 && c >= '0' && c <= '9' && prixPb.length() < 9) {
            prixPb = prixPb.equals("0") ? String.valueOf(c) : prixPb + c;
            return true;
        }
        return super.charTyped(c, mods);
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (key == GLFW.GLFW_KEY_BACKSPACE && focus == 1) {
            if (!recherche.isEmpty()) {
                recherche = recherche.substring(0, recherche.length() - 1);
                rechercheChangeeA = System.currentTimeMillis();
            }
            return true;
        }
        if (key == GLFW.GLFW_KEY_BACKSPACE && focus == 2) {
            if (!prix.isEmpty()) prix = prix.substring(0, prix.length() - 1);
            return true;
        }
        if (key == GLFW.GLFW_KEY_BACKSPACE && focus == 3) {
            if (!prixPb.isEmpty()) prixPb = prixPb.substring(0, prixPb.length() - 1);
            return true;
        }
        if (key == GLFW.GLFW_KEY_TAB && onglet == 1 && deviseVente == RegleHdv.PB && (focus == 2 || focus == 3)) {
            focus = focus == 2 ? 3 : 2;
            return true;
        }
        if (key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER) {
            if (onglet == 1) mettreEnVente();
            else if (onglet == 0) acheter();
            return true;
        }
        if (focus != 0 && key != GLFW.GLFW_KEY_ESCAPE) return true;   // la touche de l'inventaire ne ferme pas pendant la saisie
        return super.keyPressed(key, scan, mods);
    }

    // ------------------------------------------------------------------ actions
    private ReseauHdv.LigneOffre offreChoisie() {
        if (page == null || choisie == null) return null;
        for (ReseauHdv.LigneOffre l : page.lignes()) if (l.id().equals(choisie)) return l;
        return null;
    }

    /** Monnaie de l'achat : celle choisie si l'offre a un prix dans cette monnaie, sinon la seule qu'elle a. */
    private int devisePaie(ReseauHdv.LigneOffre o) {
        if (o.prix(devisePaie) > 0) return devisePaie;
        return o.prixHerals() > 0 ? RegleHdv.HERALS : RegleHdv.PB;
    }

    private boolean peutPayer(ReseauHdv.LigneOffre o) {
        int d = devisePaie(o);
        if (d == RegleHdv.PB) return etat.pbActif() && (etat.pb() < 0 || etat.pb() >= o.total(d));
        return etat.herals() >= o.total(d);
    }

    private boolean armee(ReseauHdv.LigneOffre o) {
        return o != null && o.id().equals(armee) && System.currentTimeMillis() - armeeA < 5000;
    }

    /** Premier clic : arme l'achat ; second (dans les 5 s) : la demande part au serveur. */
    private void acheter() {
        ReseauHdv.LigneOffre o = offreChoisie();
        if (o == null || attente || o.mienne() || !peutPayer(o)) return;
        if (armee(o)) {
            attente = true;
            armee = null;
            SonsUi.clic(0.8F);
            int d = devisePaie(o);
            // le total montré sur le bouton (taxe PB comprise) : le serveur refuse d'en débiter un autre
            ReseauHdv.CANAL.sendToServer(new ReseauHdv.Action(ReseauHdv.ACHETER, o.id(), 0, d, o.prix(d), 0, o.total(d), 0, 0));
        } else {
            armee = o.id();
            armeeA = System.currentTimeMillis();
            SonsUi.clic(0.6F);
        }
    }

    private ItemStack objetVente() {
        if (slot < 0 || Minecraft.getInstance().player == null) return ItemStack.EMPTY;
        return Minecraft.getInstance().player.getInventory().getItem(slot);
    }

    /** Prix maximal en PB : plafond technique du site, frais compris (15/11 : plus aucun plafond selon la rareté). */
    private long plafondPb() {
        List<Long> pl = etat.plafondsPb();
        return pl.isEmpty() ? RegleHdv.prixPbMax(etat.fraisPct()) : pl.get(0);
    }

    private static long nombreTape(String s) {
        try {
            return s.isEmpty() ? 0 : Long.parseLong(s);
        } catch (NumberFormatException e) {
            return 0;
        }
    }

    /** Prix en hérals (toujours demandé). */
    private long prixVente() {
        return nombreTape(prix);
    }

    /** Prix en PB (0 si « Hérals seuls »). */
    private long prixPbVente() {
        return deviseVente == RegleHdv.PB ? nombreTape(prixPb) : 0;
    }

    /** Taxe de mise en vente de l'annonce en cours de saisie (même calcul que le serveur). */
    private long taxeVente() {
        return RegleHdv.taxe(prixVente(), prixPbVente(), etat.taxePourDixMille());
    }

    /** Taux de la taxe, « 12,5 » (« 12.5 » en anglais). */
    private String taux() {
        int pdm = etat.taxePourDixMille();
        String s = pdm % 100 == 0 ? String.valueOf(pdm / 100) : pdm % 10 == 0 ? String.format(Locale.ROOT, "%.1f", pdm / 100.0)
                : String.format(Locale.ROOT, "%.2f", pdm / 100.0);
        return Ui.anglais() ? s : s.replace('.', ',');
    }

    private String cleVente() {
        return slot + ":" + prix + ":" + (deviseVente == RegleHdv.PB ? prixPb : "-") + ":" + dureeChoisie();
    }

    private boolean venteArmee() {
        return cleVente().equals(venteArmee) && System.currentTimeMillis() - venteArmeeA < 5000;
    }

    private int dureeChoisie() {
        return duree >= 0 && duree < etat.durees().size() ? duree : Math.max(0, etat.durees().size() - 1);
    }

    private boolean venteValide() {
        ItemStack st = objetVente();
        long p = prixVente();
        // toujours un prix en hérals ; le prix en PB n'est qu'en plus
        if (st.isEmpty() || RegleHdv.refus(st) != RegleHdv.OK || p < 1 || p > etat.prixHeralsMax() || attente) return false;
        if (etat.mesEnVente() >= etat.ventesMax()) return false;
        if (etat.herals() < taxeVente()) return false;
        if (deviseVente != RegleHdv.PB) return true;
        long pb = prixPbVente();
        return etat.pbActif() && pb >= 1 && pb <= plafondPb();
    }

    private void mettreEnVente() {
        if (!venteValide()) return;
        ItemStack st = objetVente();
        ResourceLocation id = ForgeRegistries.ITEMS.getKey(st.getItem());
        if (id == null) return;
        long taxe = taxeVente();
        // premier clic : le bouton montre la taxe à payer ; second clic (5 s) : la demande part (sans taxe : un seul clic)
        if (taxe > 0 && !venteArmee()) {
            venteArmee = cleVente();
            venteArmeeA = System.currentTimeMillis();
            SonsUi.clic(0.6F);
            return;
        }
        venteArmee = null;
        attente = true;
        SonsUi.clic(0.8F);
        ReseauHdv.CANAL.sendToServer(new ReseauHdv.Action(ReseauHdv.VENDRE, id.toString(), slot, deviseVente, prixVente(), prixPbVente(), taxe,
                dureeChoisie(), st.getCount()));
    }

    // ------------------------------------------------------------------ dessin
    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        sx = mx;
        sy = my;
        dt = horloge.dt();
        zones.clear();
        voile(g);
        g.pose().pushPose();
        g.pose().translate(ox, oy, 0);
        Font f = font;
        Ui.glass(g, 40, 20, 560, 310, 222);
        entete(g, f);
        switch (onglet) {
            case 1 -> vendre(g, f);
            case 2 -> mesVentes(g, f);
            default -> acheterOnglet(g, f);
        }
        g.pose().popPose();
    }

    private void voile(GuiGraphics g) {
        Trace.rect(g, 0, 0, width, height, a(NUIT, 170));
        Trace.gradV(g, 0, 0, width, height * 0.35F, a(0, 80), a(0, 0));
        Trace.gradV(g, 0, height * 0.65F, width, height, a(0, 0), a(0, 110));
    }

    /** Survol d'un bouton, de 0 à 1, en temps réel (même rythme à 30 et à 240 images par seconde). */
    private float chaud(String cle, boolean dessus) {
        float[] v = survols.computeIfAbsent(cle, k -> new float[1]);
        v[0] = Anim.lisser(v[0], dessus ? 1F : 0F, dt, 16F);
        return v[0];
    }

    private void entete(GuiGraphics g, Font f) {
        // logo : marteau de commissaire-priseur dans un carré or
        Trace.rect(g, 56, 31, 78, 53, a(OR_SOMBRE, 255));
        Trace.bord(g, 56, 31, 22, 22, 2 / 3F, a(OR, 255));
        Trace.trait(g, 60.67F, 47, 69.33F, 41, 2, a(OR, 255));
        Trace.trait(g, 66.33F, 38.33F, 73, 33.67F, 4.67F, a(OR, 255));
        Ui.titre(g, f, t("titre"), 88, 29);
        Trace.m(g, f, t("sous", nombre(etat.offres())), 88, 51, SOUS, a(GRIS, 255), 300);
        // croix de la charte, soldes à sa gauche
        Ui.croix(g, f, 578, 28, Ui.surCroix(sx - ox, sy - oy, 578, 28));
        zone(577, 27, 16, 16, this::onClose);
        float x = 569;
        String pb = etat.pb() < 0 || !etat.pbActif() ? "—" : nombre(etat.pb());
        x -= solde(g, f, x, pb, "PB", true) + 5;
        solde(g, f, x, nombre(etat.herals()), t("herals"), false);
        Trace.rect(g, 48, 64, 592, 64 + 1 / 3F, a(LIGNE, 255));
        // onglets
        float ox2 = 56, cibleX = 0, cibleW = 0;
        for (int i = 0; i < 3; i++) {
            String lab = t("onglet." + i);
            float tw = Trace.largeur(f, lab, ONGLET);
            int n = i == 2 ? etat.aRecuperer() : 0;
            String pastille = n > 0 ? String.valueOf(n) : "";
            float pw = pastille.isEmpty() ? 0 : Math.max(9, Trace.largeur(f, pastille, PASTILLE) + 5) + 5;
            float w = tw + pw + 20;
            boolean sel = onglet == i;
            float k = chaud("onglet" + i, sel || survol(ox2, 64, w, 20));
            Trace.m(g, f, lab, ox2 + 10, 74, ONGLET, a(Trace.mix(GRIS, TEXTE, k), 255), 0);
            if (!pastille.isEmpty()) {
                float px = ox2 + 10 + tw + 5, pwi = pw - 5;
                Trace.rect(g, px + 4.5F, 69.5F, px + pwi - 4.5F, 78.5F, a(OR, 255));
                Trace.disque(g, px + 4.5F, 74, 4.5F, a(OR, 255));
                Trace.disque(g, px + pwi - 4.5F, 74, 4.5F, a(OR, 255));
                Trace.c(g, f, pastille, px + pwi / 2, 74, PASTILLE, a(0x1B1608, 255), 0);
            }
            if (sel) {
                cibleX = ox2 + 8;
                cibleW = tw + pw + 4;
            }
            int o = i;
            zone(ox2, 64, w, 20, () -> changerOnglet(o));
            ox2 += w;
        }
        // le trait glisse d'un onglet à l'autre
        if (traitW < 0) {
            traitX = cibleX;
            traitW = cibleW;
        }
        traitX = Anim.lisser(traitX, cibleX, dt, 22F);
        traitW = Anim.lisser(traitW, cibleW, dt, 22F);
        Trace.rect(g, 56, 84, 584, 84 + 1 / 3F, a(LIGNE, 255));
        Trace.rect(g, traitX, 82.67F, traitX + traitW, 84.33F, a(OR, 255));
        // message de la dernière action (vert : fait, rouge : refusé), 7 s, à droite des onglets (18/11 : avant, dans le pied)
        long age = System.currentTimeMillis() - messageA;
        if (!message.isEmpty() && age < 7000) {
            float al = 255 * Math.min(1, (7000 - age) / 600F);
            Trace.d(g, f, t("msg." + message), 584, 74, GRAS, a(messageOk ? VERT : ROUGE, Math.max(20, al)), 584 - ox2 - 10);
        }
    }

    /** Une case de solde, alignée à droite sur xd ; rend sa largeur. */
    private float solde(GuiGraphics g, Font f, float xd, String valeur, String unite, boolean pb) {
        float iw = largeurIcone(pb ? RegleHdv.PB : RegleHdv.HERALS);
        float w = 6 + iw + 4 + Trace.largeur(f, valeur, GRAS) + 3 + Trace.largeur(f, unite, TXT) + 6;
        float x = xd - w, y = 27, h = 16;
        Trace.rect(g, x, y, xd, y + h, a(0xFFFFFF, 10));
        Trace.bord(g, x, y, w, h, 1 / 3F, a(BORD, 255));
        float cx = x + 6;
        icone(g, f, pb ? RegleHdv.PB : RegleHdv.HERALS, cx, y + h / 2);
        cx += iw + 4;
        cx += Trace.m(g, f, valeur, cx, y + h / 2, GRAS, a(TEXTE, 255), 0) + 3;
        Trace.m(g, f, unite, cx, y + h / 2, TXT, a(CLAIR, 255), 0);
        return w;
    }

    private static float largeurIcone(int devise) {
        return devise == RegleHdv.PB ? 11 : 8;
    }

    /** Icône de la monnaie (pièce, ou badge « PB ») posée à gauche en x. */
    private static void icone(GuiGraphics g, Font f, int devise, float x, float cy) {
        if (devise == RegleHdv.PB) {
            Trace.rect(g, x + 0.67F, cy - 4.33F, x + 10.33F, cy + 4.33F, a(PB_C, 255));
            Trace.rect(g, x, cy - 3.67F, x + 11, cy + 3.67F, a(PB_C, 255));
            Trace.c(g, f, "PB", x + 5.5F, cy, BADGE, a(0xFFFFFF, 255), 0);
        } else {
            Trace.image(g, TEX_PIECE, x, cy - 4, 8, 8, 1);
        }
    }

    /** Prix aligné à droite sur xd : nombre puis icône de la monnaie ; rend la largeur. */
    private static float prix(GuiGraphics g, Font f, long v, int devise, float xd, float cy, int couleur, P p) {
        float iw = largeurIcone(devise);
        icone(g, f, devise, xd - iw, cy);
        float w = Trace.d(g, f, nombre(v), xd - iw - 3.5F, cy, p, a(couleur, 255), 0);
        return w + iw + 3.5F;
    }

    /** Case d'objet : fond teinté de la rareté, trait en bas, objet (agrandi par tiers : ses points restent nets). */
    private void caseObjet(GuiGraphics g, ItemStack st, float x, float y, float s, boolean grise) {
        int c = st.isEmpty() ? 0x3A3F4A : couleur(RegleHdv.rarete(st));
        Trace.gradV(g, x, y, x + s, y + s, a(0xFFFFFF, 6), a(c, st.isEmpty() ? 14 : 46));
        Trace.rect(g, x, y + s - 1, x + s, y + s, a(c, 255));
        if (st.isEmpty()) return;
        float k = Math.max(1 / 3F, (float) Math.floor((s - 1.9F) / 16F * 3F) / 3F);
        g.pose().pushPose();
        g.pose().translate(x + s / 2 - 8 * k, y + s / 2 - 8 * k, 0);
        g.pose().scale(k, k, 1);
        g.renderItem(st, 0, 0);
        g.pose().popPose();
        if (grise) {
            // au-dessus de l'objet, que le jeu dessine plus près de l'écran
            g.pose().pushPose();
            g.pose().translate(0, 0, 250);
            Trace.rect(g, x, y, x + s, y + s, a(FOND, 165));
            g.pose().popPose();
        }
    }

    private void label(GuiGraphics g, Font f, String s, float x, float cy, int c, float maxw) {
        Trace.m(g, f, s, x, cy, LABEL, a(c, 255), maxw);
    }

    /** Cadre d'une colonne : fond à peine plus clair, bord fin. */
    private static void cadre(GuiGraphics g, float x0, float y0, float x1, float y1) {
        Trace.rect(g, x0, y0, x1, y1, a(0xFFFFFF, 7));
        Trace.bord(g, x0, y0, x1 - x0, y1 - y0, 1 / 3F, a(LIGNE, 255));
    }

    /** Rangée de choix (une seule case allumée) ; rend l'index cliqué par l'action. */
    private void choix(GuiGraphics g, Font f, float x, float y, float w, float h, String[] libelles, int actif, java.util.function.IntConsumer clic) {
        float cw = w / libelles.length;
        for (int i = 0; i < libelles.length; i++) {
            float cx = x + i * cw;
            boolean on = i == actif, hv = !on && survol(cx, y, cw, h);
            Trace.rect(g, cx, y, cx + cw, y + h, on ? a(OR, 46) : a(0xFFFFFF, hv ? 16 : 5));
            if (i > 0) Trace.rect(g, cx, y, cx + 1 / 3F, y + h, a(BORD, 255));
            Trace.c(g, f, libelles[i], cx + cw / 2, y + h / 2, PETIT, a(on ? 0xFFFFFF : hv ? TEXTE : GRIS, 255), cw - 4);
            int k = i;
            zone(cx, y, cw, h, () -> {
                SonsUi.clic(0.5F);
                clic.accept(k);
            });
        }
        Trace.bord(g, x, y, w, h, 1 / 3F, a(BORD, 255));
        if (actif >= 0 && actif < libelles.length) Trace.bord(g, x + actif * cw, y, cw, h, 1 / 3F, a(OR, 210));
    }

    /** Bouton de la charte : doré et rempli (action principale de l'écran) ou contour ; éteint mais lisible quand il ne peut rien. */
    private void bouton(GuiGraphics g, Font f, String cle, float x, float y, float w, float h, String s, boolean actif, boolean plein, int c, Runnable r) {
        float k = chaud(cle, actif && survol(x, y, w, h));
        if (actif) {
            Trace.rect(g, x, y, x + w, y + h, plein ? a(c, 50 + 50 * k) : a(k > 0.01F ? c : 0xFFFFFF, 9 + 26 * k));
            Trace.bord(g, x, y, w, h, 2 / 3F, a(plein ? Trace.mix(c, 0xFFFFFF, 0.3F * k) : Trace.mix(BORD, c, plein ? 1 : 0.55F + 0.45F * k), 200 + 55 * k));
            zone(x, y, w, h, r);
        } else {
            Trace.rect(g, x, y, x + w, y + h, a(0xFFFFFF, 6));
            Trace.bord(g, x, y, w, h, 1 / 3F, a(BORD, 255));
        }
        P p = BOUTON[BOUTON.length - 1];
        for (P essai : BOUTON) {
            if (Trace.largeur(f, s, essai) <= w - 8) {
                p = essai;
                break;
            }
        }
        Trace.c(g, f, s, x + w / 2, y + h / 2, p, a(actif ? plein ? 0xFFFFFF : Trace.mix(TEXTE, 0xFFFFFF, k) : GRIS, 255), w - 6);
    }

    /** Rien à montrer : pictogramme, phrase courte, et le bouton qui mène à l'onglet Vendre. */
    private void vide(GuiGraphics g, Font f, String phrase, float cx, float cy) {
        Pictogrammes.dessiner(g, Pictogrammes.SAC, cx - 14, cy - 44, 28, a(PALE, 255));
        Trace.c(g, f, phrase, cx, cy, GRAND, a(TEXTE, 255), 300);
        bouton(g, f, "vide", cx - 65, cy + 14, 130, 22, t("onglet.1"), true, true, OR, () -> changerOnglet(1));
    }

    // ------------------------------------------------------------------ 1. Acheter
    private void acheterOnglet(GuiGraphics g, Font f) {
        // recherche
        boolean fr = focus == 1;
        Trace.rect(g, 56, Y0, 162, Y0 + 18, a(0, 90));
        Trace.bord(g, 56, Y0, 106, 18, 1 / 3F, a(fr ? OR : BORD, 255));
        Pictogrammes.dessiner(g, Pictogrammes.LOUPE, 60, Y0 + 4, 10, a(fr ? OR : GRIS, 255));
        if (recherche.isEmpty() && !fr) {
            Trace.m(g, f, t("rechercher"), 73, Y0 + 9, TXT, a(PALE, 255), 86);
        } else {
            String s = recherche;
            while (s.length() > 1 && Trace.largeur(f, s, TXT) > 82) s = s.substring(1);
            float w = Trace.m(g, f, s, 73, Y0 + 9, TXT, a(TEXTE, 255), 0);
            if (fr && (System.currentTimeMillis() / 500) % 2 == 0) Trace.rect(g, 73 + w + 0.67F, Y0 + 4, 73 + w + 1.33F, Y0 + 14, a(OR, 255));
        }
        zone(56, Y0, 106, 18, () -> focus = 1);
        // catégories
        label(g, f, t("categories"), 56, 120, GRIS, 106);
        for (int i = 0; i < RegleHdv.CATEGORIES; i++) {
            float y = 127 + i * 18;
            boolean on = i == categorie;
            float kc = chaud("cat" + i, !on && survol(56, y, 106, 18));
            if (on) {
                Trace.rect(g, 56, y, 162, y + 18, a(OR, 28));
                Trace.rect(g, 56, y, 57.33F, y + 18, a(OR, 255));
            } else if (kc > 0.02F) Trace.rect(g, 56, y, 162, y + 18, a(0xFFFFFF, 14 * kc));
            int n = page == null || i >= page.parCategorie().size() ? 0 : page.parCategorie().get(i);
            float nw = Trace.d(g, f, nombre(n), 157, y + 9, PETIT, a(n > 0 ? on ? OR : CLAIR : PALE, 255), 0);
            Trace.m(g, f, t("cat." + i), 62, y + 9, on ? GRAS : TXT, a(on ? TEXTE : CLAIR, 255), 157 - 62 - nw - 4);
            int k = i;
            zone(56, y, 106, 18, () -> {
                if (categorie != k) {
                    categorie = k;
                    numPage = 0;
                    SonsUi.clic(0.5F);
                    demanderPage();
                }
            });
        }
        label(g, f, t("payer_en"), 56, 262, GRIS, 106);
        choix(g, f, 56, 268, 106, 16, new String[]{t("tout"), t("herals_maj"), "PB"}, devise, k -> {
            devise = k;
            if (k > 0) devisePaie = k == 2 ? RegleHdv.PB : RegleHdv.HERALS;
            armee = null;
            numPage = 0;
            demanderPage();
        });
        label(g, f, t("trier_par"), 56, 293, GRIS, 106);
        choix(g, f, 56, Y1 - 16, 106, 16, new String[]{t("tri.0"), t("tri.1"), t("tri.2")}, tri, k -> {
            tri = k;
            numPage = 0;
            demanderPage();
        });
        if (page != null && page.lignes().isEmpty()) {
            // aucune offre : un seul cadre, la phrase et ce qu'on peut faire
            cadre(g, 170, Y0, 584, Y1);
            vide(g, f, t("aucune"), 377, 204);
            return;
        }
        liste(g, f);
        detail(g, f);
    }

    private void liste(GuiGraphics g, Font f) {
        float x0 = 170, x1 = 436, xp = 429;
        cadre(g, x0, Y0, x1, Y1);
        label(g, f, t("col.objet"), 200, 101.5F, GRIS, 86);
        label(g, f, t("col.vendeur"), 290, 101.5F, GRIS, 52);
        label(g, f, t("col.reste"), 344, 101.5F, GRIS, 46);
        Trace.d(g, f, t("col.prix"), xp, 101.5F, LABEL, a(GRIS, 255), 40);
        Trace.rect(g, x0, 110, x1, 110 + 1 / 3F, a(LIGNE, 255));
        if (page == null) {
            Trace.c(g, f, t("chargement"), (x0 + x1) / 2, 200, TXT, a(GRIS, 255), x1 - x0 - 20);
            return;
        }
        for (int i = 0; i < page.lignes().size(); i++) {
            ReseauHdv.LigneOffre o = page.lignes().get(i);
            float y = 110.33F + i * 23;
            int c = couleur(RegleHdv.rarete(o.objet()));
            boolean sel = o.id().equals(choisie);
            float ks = chaud("offre" + i, sel || survol(x0, y, x1 - x0, 23));
            if (sel) {
                Trace.rect(g, x0 + 1 / 3F, y, x1 - 1 / 3F, y + 23, a(c, 36));
                Trace.rect(g, x0, y, x0 + 1.67F, y + 23, a(c, 255));
            } else if (ks > 0.02F) Trace.rect(g, x0 + 1 / 3F, y, x1 - 1 / 3F, y + 23, a(0xFFFFFF, 14 * ks));
            Trace.rect(g, x0, y + 23 - 1 / 3F, x1, y + 23, a(0xFFFFFF, 12));
            caseObjet(g, o.objet(), 176, y + 2.33F, 18, false);
            // prix dans la monnaie regardée (PB si le filtre est « PB »), l'autre prix en petit dessous
            int d = devise == 2 ? RegleHdv.PB : o.prixHerals() > 0 ? RegleHdv.HERALS : RegleHdv.PB;
            boolean deux = o.prixHerals() > 0 && o.prixPb() > 0;
            float pw = prix(g, f, o.prix(d), d, xp, deux ? y + 7 : y + 11.5F, TEXTE, GRAS);
            if (deux) pw = Math.max(pw, prix(g, f, o.prix(1 - d), 1 - d, xp, y + 16.5F, GRIS, PETIT));
            String q = o.objet().getCount() > 1 ? "×" + o.objet().getCount() : "";
            float qw = q.isEmpty() ? 0 : Trace.largeur(f, q, TXT) + 3;
            float nw = Trace.m(g, f, nom(o.objet()), 200, y + 11.5F, GRAS, a(c, 255), 290 - 200 - 5 - qw);
            if (!q.isEmpty()) Trace.m(g, f, q, 200 + nw + 3, y + 11.5F, TXT, a(GRIS, 255), 0);
            Trace.m(g, f, o.mienne() ? t("toi") : o.vendeur(), 290, y + 11.5F, TXT, a(o.mienne() ? OR : GRIS, 255), 50);
            Trace.m(g, f, duree(o.resteMs()), 344, y + 11.5F, TXT, a(o.resteMs() < 3_600_000L ? OR : GRIS, 255), xp - 344 - pw - 4);
            String id = o.id();
            zone(x0, y, x1 - x0, 23, () -> {
                if (!id.equals(choisie)) {
                    choisie = id;
                    armee = null;
                    SonsUi.clic(0.5F);
                }
            });
        }
        // pages : flèches (et toujours la molette)
        Trace.rect(g, x0, 295, x1, 295 + 1 / 3F, a(LIGNE, 255));
        int p = page.page() + 1, n = Math.max(1, page.pages());
        String txt = t("page", p, n);
        float cx = (x0 + x1) / 2, demi = Trace.c(g, f, txt, cx, 305.67F, TXT, a(n > 1 ? TEXTE : GRIS, 255), 120) / 2 + 8;
        if (n > 1) {
            fleche(g, f, "←", cx - demi - 18, p > 1, -1);
            fleche(g, f, "→", cx + demi, p < n, 1);
        }
    }

    private void fleche(GuiGraphics g, Font f, String s, float x, boolean actif, int pas) {
        bouton(g, f, "page" + pas, x, 298.67F, 18, 14, s, actif, false, OR, () -> {
            numPage = Math.max(0, numPage + pas);
            SonsUi.clic(0.5F);
            demanderPage();
        });
    }

    private void detail(GuiGraphics g, Font f) {
        float x0 = 444, x1 = 584, ix = 452, xd = 576;
        cadre(g, x0, Y0, x1, Y1);
        label(g, f, t("offre_choisie"), ix, 102.5F, OR, xd - ix);
        ReseauHdv.LigneOffre o = offreChoisie();
        if (o == null) return;   // liste en cours de chargement
        ItemStack st = o.objet();
        int r = RegleHdv.rarete(st), c = couleur(r);
        caseObjet(g, st, ix, 111, 36, false);
        String q = st.getCount() > 1 ? " ×" + st.getCount() : "";
        // nom entier : deux lignes s'il le faut
        List<String> ls = Trace.lignes(f, nom(st) + q, GRAND, xd - 494);
        boolean long2 = ls.size() > 1;
        Trace.m(g, f, ls.get(0), 494, long2 ? 114.5F : 118, GRAND, a(c, 255), xd - 494);
        if (long2) Trace.m(g, f, ls.size() > 2 ? ls.get(1) + " " + ls.get(2) : ls.get(1), 494, 124.5F, GRAND, a(c, 255), xd - 494);
        float yr = long2 ? 135 : 131;
        if (r >= 0) Trace.m(g, f, t("rarete." + r).toUpperCase(Locale.ROOT), 494, yr, RARE, a(c, 255), xd - 494);
        Trace.m(g, f, o.mienne() ? t("ta_vente") : t("vendu_par", o.vendeur()), 494, yr + 10.5F, PETIT, a(GRIS, 255), xd - 494);
        // caractéristiques (deux lignes seulement quand il faut choisir la monnaie)
        boolean deux = o.prixHerals() > 0 && o.prixPb() > 0;
        float y = 164;
        int restantes = deux ? 2 : 3;
        for (String[] kv : caracteristiques(st)) {
            if (restantes-- <= 0) break;
            float lw = Trace.m(g, f, kv[0], ix, y, TXT, a(GRIS, 255), 58);
            Trace.d(g, f, kv[1], xd, y, TXT, a(TEXTE, 255), xd - ix - lw - 6);
            y += 13.5F;
        }
        if (deux) {
            choix(g, f, ix, 196, xd - ix, 16, new String[]{t("payer_herals"), t("payer_pb")}, devisePaie(o), k -> {
                devisePaie = k;
                armee = null;
            });
        }
        Trace.rect(g, ix, 218.67F, xd, 219, a(LIGNE, 255));
        int d = devisePaie(o);
        long apres, prixO = o.prix(d), total = o.total(d);
        boolean pb = d == RegleHdv.PB;
        String u = devise(d);
        if (pb) {
            kv(g, f, t("prix_vendeur"), nombre(prixO) + " PB", ix, xd, 228, TXT, TEXTE);
            kv(g, f, t("frais", etat.fraisPct()), "+ " + nombre(total - prixO) + " PB", ix, xd, 241, TXT, TEXTE);
        } else {
            kv(g, f, t("prix_vendeur"), nombre(prixO) + " " + u, ix, xd, 228, TXT, TEXTE);
            kv(g, f, t("sans_frais"), "0", ix, xd, 241, TXT, GRIS);
        }
        kv(g, f, t("tu_paies"), nombre(total) + " " + u, ix, xd, 257, GRAND, pb ? PB_C : OR);
        long solde = pb ? etat.pb() : etat.herals();
        apres = solde - total;
        kv(g, f, t("solde_apres"), solde < 0 ? "—" : nombre(apres) + " " + u, ix, xd, 272, TXT, apres < 0 && solde >= 0 ? ROUGE : TEXTE);
        boolean peut = !o.mienne() && peutPayer(o) && !attente;
        String lib = attente ? t("attente") : o.mienne() ? t("ta_vente_bouton") : !peutPayer(o) ? t("solde_bas")
                : t(armee(o) ? "confirmer" : "acheter", nombre(total) + " " + (pb ? "PB" : u));
        // en bas du panneau (18/11 : plus de « deuxième clic pour confirmer » dessous, le bouton le dit) ; vert au second clic
        bouton(g, f, "acheter", ix, 284, xd - ix, 24, lib, peut, true, armee(o) ? VERT : OR, this::acheter);
    }

    private void kv(GuiGraphics g, Font f, String k, String v, float x, float xd, float cy, P p, int c) {
        float vw = Trace.largeur(f, v, p);
        Trace.m(g, f, k, x, cy, p == GRAND ? GRAS : p, a(p == GRAND ? TEXTE : GRIS, 255), Math.max(30, xd - x - vw - 6));
        Trace.d(g, f, v, xd, cy, p, a(c, 255), xd - x - 30);
    }

    /** Usure, accessoires et munitions d'une arme ; usure d'un objet abîmable ; sinon la catégorie. */
    private static List<String[]> caracteristiques(ItemStack st) {
        List<String[]> l = new ArrayList<>();
        CompoundTag t = st.getTag();
        boolean arme = t != null && t.contains("GunId", Tag.TAG_STRING);
        if (arme) {
            int u = t.contains("HzUsureEtat", Tag.TAG_ANY_NUMERIC) ? Math.max(0, Math.min(1000, t.getInt("HzUsureEtat"))) : 1000;
            l.add(new String[]{t("usure"), (u / 10) + " %"});
            List<String> acc = new ArrayList<>();
            for (String k : t.getAllKeys()) {
                if (!k.startsWith("Attachment") || k.equals("AttachmentId") || !t.contains(k, Tag.TAG_COMPOUND)) continue;
                ItemStack a = ItemStack.of(t.getCompound(k));
                if (!a.isEmpty()) acc.add(nom(a));
            }
            l.add(new String[]{t("accessoires"), acc.isEmpty() ? t("aucun") : String.join(", ", acc)});
            int balles = t.getInt("GunCurrentAmmoCount") + (t.getBoolean("HasBulletInBarrel") ? 1 : 0);
            l.add(new String[]{t("munitions"), balles <= 0 ? t("dechargee") : t("balles", balles)});
        } else {
            if (st.isDamageableItem() && st.getMaxDamage() > 0) {
                l.add(new String[]{t("usure"), (100 * (st.getMaxDamage() - st.getDamageValue()) / st.getMaxDamage()) + " %"});
            }
            l.add(new String[]{t("quantite"), "×" + st.getCount()});
            l.add(new String[]{t("categorie"), t("cat." + RegleHdv.categorie(st))});
        }
        return l;
    }

    // ------------------------------------------------------------------ 2. Vendre
    /** Case de l'inventaire à vendre, et l'intervalle entre deux cases. */
    private static final float CASE = 30, PAS = 33;

    private void vendre(GuiGraphics g, Font f) {
        var joueur = Minecraft.getInstance().player;
        float x0 = 56, x1 = 376, ix = 69;
        cadre(g, x0, Y0, x1, Y1);
        label(g, f, t("ton_inventaire"), ix, 103, OR, x1 - ix - 13);
        ItemStack survole = ItemStack.EMPTY;
        int refusSurvole = 0;
        if (joueur != null) {
            for (int k = 0; k < 36; k++) {
                int ligne = k < 27 ? k / 9 : 3, col = k % 9;
                int s = k < 27 ? k + 9 : k - 27;   // inventaire (9 à 35) puis barre d'objets (0 à 8)
                float x = ix + col * PAS, y = 112 + ligne * PAS + (ligne == 3 ? 5 : 0);
                ItemStack st = joueur.getInventory().getItem(s);
                int refus = RegleHdv.refus(st);
                boolean bloque = !st.isEmpty() && refus != RegleHdv.OK, dessus = !st.isEmpty() && survol(x, y, CASE, CASE);
                caseObjet(g, st, x, y, CASE, bloque);
                if (!st.isEmpty() && st.getCount() > 1) {
                    g.pose().pushPose();
                    g.pose().translate(0, 0, 260);
                    String n = String.valueOf(st.getCount());
                    Trace.d(g, f, n, x + CASE - 1.33F, y + CASE - 5, COMPTE, a(0, 200), 0);
                    Trace.d(g, f, n, x + CASE - 2, y + CASE - 5.67F, COMPTE, a(0xFFFFFF, bloque ? 130 : 255), 0);
                    g.pose().popPose();
                }
                if (s == slot) Trace.bord(g, x - 1, y - 1, CASE + 2, CASE + 2, 1, a(OR, 255));
                else if (dessus && !bloque) Trace.bord(g, x, y, CASE, CASE, 2 / 3F, a(0xFFFFFF, 150));
                if (dessus) {
                    survole = st;
                    refusSurvole = refus;
                }
                if (!st.isEmpty() && !bloque) {
                    int sl = s;
                    zone(x, y, CASE, CASE, () -> {
                        if (slot != sl) {
                            slot = sl;
                            prix = "";
                            prixPb = "";
                            venteArmee = null;
                            focus = 2;
                            SonsUi.clic(0.5F);
                        }
                    });
                }
            }
        }
        // objet survolé : son nom ; grisé, pourquoi il ne se vend pas
        if (!survole.isEmpty()) {
            boolean bloque = refusSurvole != RegleHdv.OK;
            caseObjet(g, survole, ix, 262, 24, false);
            Trace.m(g, f, nom(survole), ix + 32, bloque ? 268 : 274, GRAND, a(couleur(RegleHdv.rarete(survole)), 255), x1 - ix - 45);
            if (bloque) {
                List<String> ls = Trace.lignes(f, t("refus." + refusSurvole), TXT, x1 - ix - 45);
                for (int i = 0; i < Math.min(2, ls.size()); i++) Trace.m(g, f, ls.get(i), ix + 32, 280 + i * 10, TXT, a(ROUGE, 255), x1 - ix - 45);
            }
        }
        // sans objet choisi : le même formulaire, éteint et sans clic (on voit ce qu'il faudra remplir)
        int avant = zones.size();
        prixVente(g, f);
        if (objetVente().isEmpty()) {
            while (zones.size() > avant) zones.remove(zones.size() - 1);
            Trace.rect(g, 385, 144, 583, Y1 - 1, a(FOND, 165));
        }
    }

    private void prixVente(GuiGraphics g, Font f) {
        float x0 = 384, x1 = 584, ix = 393, xd = 575;
        cadre(g, x0, Y0, x1, Y1);
        String compte = t("ventes", etat.mesEnVente(), etat.ventesMax());
        float cw = Trace.d(g, f, compte, xd, 103, LABEL, a(etat.mesEnVente() >= etat.ventesMax() ? ROUGE : GRIS, 255), 0);
        label(g, f, t("nouvelle_vente"), ix, 103, OR, xd - ix - cw - 6);
        ItemStack st = objetVente();
        caseObjet(g, st, ix, 111, 28, false);
        if (st.isEmpty()) {
            Pictogrammes.dessiner(g, Pictogrammes.PLUS, ix + 8, 119, 12, a(GRIS, 255));
        } else {
            int c = couleur(RegleHdv.rarete(st));
            String q = st.getCount() > 1 ? " ×" + st.getCount() : "";
            Trace.m(g, f, nom(st) + q, 428, 119, GRAND, a(c, 255), xd - 428);
            List<String> car = new ArrayList<>();
            for (String[] kv : caracteristiques(st)) car.add(kv[0] + " " + kv[1]);
            Trace.m(g, f, String.join(" · ", car.subList(0, Math.min(2, car.size()))), 428, 132, PETIT, a(GRIS, 255), xd - 428);
        }
        // monnaie : toujours un prix en hérals ; « Hérals + PB » ajoute un prix en PB (l'acheteur choisit)
        label(g, f, t("monnaie"), ix, 149, GRIS, 100);
        choix(g, f, ix, 155, xd - ix, 16, new String[]{t("herals_seuls"), t("herals_et_pb")}, deviseVente, k -> {
            deviseVente = k;
            venteArmee = null;
            if (k == RegleHdv.PB) focus = prix.isEmpty() ? 2 : 3;
            else if (focus == 3) focus = 2;
        });
        boolean avecPb = deviseVente == RegleHdv.PB;
        long hmax = etat.prixHeralsMax(), plafondPb = plafondPb(), p = prixVente(), pb = prixPbVente();
        boolean tropH = p > hmax, tropPb = avecPb && pb > plafondPb;
        float mid = (ix + xd) / 2;
        if (avecPb) {
            label(g, f, t("prix_herals"), ix, 180, GRIS, mid - 5 - ix);
            label(g, f, t("prix_pb"), mid + 3, 180, GRIS, xd - mid - 3);
            champPrix(g, f, ix, mid - 3, prix, 2, RegleHdv.HERALS, tropH);
            champPrix(g, f, mid + 3, xd, prixPb, 3, RegleHdv.PB, tropPb);
        } else {
            label(g, f, t("prix_herals"), ix, 180, GRIS, xd - ix);
            champPrix(g, f, ix, xd, prix, 2, RegleHdv.HERALS, tropH);
        }
        label(g, f, t("duree"), ix, 213, GRIS, 100);
        String[] ds = new String[etat.durees().size()];
        for (int i = 0; i < ds.length; i++) ds[i] = t("heures", etat.durees().get(i));
        choix(g, f, ix, 219, xd - ix, 16, ds, dureeChoisie(), k -> {
            duree = k;
            venteArmee = null;
        });
        boolean rouge = tropH || tropPb || avecPb && (!etat.pbActif() || p < 1 && pb >= 1);
        String max = !avecPb ? t("plafond_herals", nombre(hmax)) : !etat.pbActif() ? t("msg.pb_ferme")
                : p < 1 && pb >= 1 ? t("herals_requis") : tropPb ? t("plafond_pb", nombre(plafondPb)) : t("plafond_herals", nombre(hmax));
        Trace.m(g, f, max, ix, 243.5F, PETIT, a(rouge ? ROUGE : GRIS, 255), xd - ix);
        Trace.rect(g, ix, 250, xd, 250 + 1 / 3F, a(LIGNE, 255));
        // taxe de mise en vente : payée maintenant, jamais rendue
        long taxe = taxeVente();
        boolean taxeTrop = etat.herals() < taxe;
        kv(g, f, t("taxe", taux()), nombre(taxe) + " " + t("herals"), ix, xd, 258, TXT, taxeTrop ? ROUGE : TEXTE);
        String paie = nombre(Math.max(0, p)) + " " + t("herals") + (avecPb ? " · " + nombre(RegleHdv.total(RegleHdv.PB, Math.max(0, pb), etat.fraisPct())) + " PB" : "");
        kv(g, f, t("acheteur_paie"), paie, ix, xd, 269.5F, TXT, TEXTE);
        String recois = nombre(Math.max(0, p)) + " " + t("herals") + (avecPb ? " " + t("ou") + " " + nombre(Math.max(0, pb)) + " PB" : "");
        kv(g, f, t("tu_recois"), recois, ix, xd, 282, GRAND, OR);
        boolean ok = venteValide();
        String lib = attente ? t("attente") : venteArmee() ? t("confirmer_vente", nombre(taxe)) : taxeTrop && p >= 1 ? t("taxe_solde_bas") : t("mettre");
        bouton(g, f, "mettre", ix, 290.33F, xd - ix, 20, lib, ok, true, venteArmee() ? VERT : OR, this::mettreEnVente);
    }

    /** Champ de saisie d'un prix (focus = son numéro), icône de la monnaie à droite, bord rouge au-dessus du plafond. */
    private void champPrix(GuiGraphics g, Font f, float x0, float x1, String valeur, int numero, int devise, boolean trop) {
        boolean fp = focus == numero, hv = survol(x0, 186, x1 - x0, 18);
        Trace.rect(g, x0, 186, x1, 204, a(0, 100));
        Trace.bord(g, x0, 186, x1 - x0, 18, fp ? 2 / 3F : 1 / 3F, a(trop ? ROUGE : fp ? OR : hv ? GRIS : BORD, 255));
        float iw = largeurIcone(devise);
        float w = valeur.isEmpty() ? 0 : Trace.m(g, f, valeur, x0 + 6, 195, GRAND, a(trop ? ROUGE : TEXTE, 255), x1 - x0 - 12 - iw - 3);
        if (valeur.isEmpty() && !fp) Trace.m(g, f, "0", x0 + 6, 195, GRAND, a(PALE, 255), 0);
        if (fp && (System.currentTimeMillis() / 500) % 2 == 0) Trace.rect(g, x0 + 6 + w + 1.33F, 190, x0 + 6 + w + 2, 200, a(OR, 255));
        icone(g, f, devise, x1 - 6 - iw, 195);
        zone(x0, 186, x1 - x0, 18, () -> focus = numero);
    }

    // ------------------------------------------------------------------ 3. Mes ventes
    private void mesVentes(GuiGraphics g, Font f) {
        if (mes.isEmpty()) {
            cadre(g, 56, Y0, 584, Y1);
            vide(g, f, t("aucune_vente"), 320, 204);
            return;
        }
        long recup = mes.stream().filter(l -> l.action() && l.genre() != ReseauHdv.EN_VENTE).count();
        label(g, f, t("resume", etat.mesEnVente(), etat.ventesMax(), recup), 56, 101.5F, recup > 0 ? OR : GRIS, 390);
        bouton(g, f, "tout", 458, Y0, 126, 19, t("tout_recuperer"), recup > 0 && !attente, true, OR, () -> {
            attente = true;
            SonsUi.clic(0.8F);
            action(ReseauHdv.RECUPERER, "");
        });
        // le cadre s'arrête sous la dernière vente
        float x0 = 56, x1 = 584, y0 = 117, lignes = Math.min(6, mes.size());
        cadre(g, x0, y0, x1, y0 + 18 + lignes * 30);
        label(g, f, t("col.objet"), 90, y0 + 9, GRIS, 200);
        label(g, f, t("col.etat"), 336, y0 + 9, GRIS, 80);
        Trace.d(g, f, t("col.prix"), 490, y0 + 9, LABEL, a(GRIS, 255), 60);
        Trace.rect(g, x0, y0 + 17.67F, x1, y0 + 18, a(LIGNE, 255));
        defile = Math.max(0, Math.min(Math.max(0, mes.size() - 6), defile));
        for (int i = defile; i < Math.min(mes.size(), defile + 6); i++) {
            ReseauHdv.LigneMv l = mes.get(i);
            float y = y0 + 18 + (i - defile) * 30;
            if (i > defile) Trace.rect(g, x0, y, x1, y + 1 / 3F, a(0xFFFFFF, 14));
            if (survol(x0, y, x1 - x0, 30)) Trace.rect(g, x0 + 1 / 3F, y, x1 - 1 / 3F, y + 30, a(0xFFFFFF, 8));
            int c = couleur(RegleHdv.rarete(l.objet()));
            caseObjet(g, l.objet(), 63, y + 5, 20, false);
            String q = l.objet().getCount() > 1 ? "×" + l.objet().getCount() : "";
            float qw = q.isEmpty() ? 0 : Trace.largeur(f, q, TXT) + 3;
            float nw = Trace.m(g, f, nom(l.objet()), 90, y + 15, GRAND, a(c, 255), 330 - 90 - qw);
            if (!q.isEmpty()) Trace.m(g, f, q, 90 + nw + 3, y + 15, TXT, a(GRIS, 255), 0);
            int ce = switch (l.genre()) {
                case ReseauHdv.EN_VENTE, ReseauHdv.RESERVEE -> OR;
                case ReseauHdv.EXPIRE -> ROUGE;
                case ReseauHdv.RETIRE, ReseauHdv.ACHETE -> BLEU;
                default -> VERT;
            };
            label(g, f, t("etat." + l.genre()), 336, y + 10, ce, 100);
            String sous = switch (l.genre()) {
                case ReseauHdv.EN_VENTE -> t("reste", duree(l.tempsMs()));
                case ReseauHdv.RESERVEE -> t("en_achat");
                case ReseauHdv.VENDU_HERALS -> t("a_qui", l.autre(), duree(l.tempsMs()));
                case ReseauHdv.VENDU_PB_VERSE -> t("pb_verses");
                case ReseauHdv.VENDU_PB_ATTENTE -> t("pb_en_route");
                case ReseauHdv.EXPIRE -> t("personne");
                case ReseauHdv.ACHETE -> t("achete_a", l.autre());
                case ReseauHdv.TAXE_RENDUE -> t("taxe_rendue");
                default -> t("retiree");
            };
            boolean grisPrix = l.genre() == ReseauHdv.EXPIRE || l.genre() == ReseauHdv.RETIRE;
            float pw;
            if (l.prixPb() > 0) {
                // vente en hérals avec un prix en PB en plus : les deux prix
                pw = Math.max(prix(g, f, l.prix(), l.devise(), 490, y + 10, TEXTE, GRAS), prix(g, f, l.prixPb(), RegleHdv.PB, 490, y + 20.5F, GRIS, PETIT));
            } else {
                pw = prix(g, f, l.prix(), l.devise(), 490, y + 15, grisPrix ? GRIS : TEXTE, GRAS);
            }
            Trace.m(g, f, sous, 336, y + 20.5F, PETIT, a(GRIS, 255), 490 - 336 - pw - 6);
            float bx = 500, bw = 76, by = y + 6.5F, bh = 17;
            String id = l.id();
            switch (l.genre()) {
                case ReseauHdv.EN_VENTE -> bouton(g, f, "mv" + id, bx, by, bw, bh, t("retirer"), !attente, false, ROUGE, () -> {
                    attente = true;
                    SonsUi.clic(0.7F);
                    action(ReseauHdv.RETIRER, id);
                });
                case ReseauHdv.VENDU_PB_VERSE -> Trace.c(g, f, t("deja_verse"), bx + bw / 2, y + 15, PETIT, a(VERT, 255), bw);
                case ReseauHdv.VENDU_PB_ATTENTE, ReseauHdv.RESERVEE -> Trace.c(g, f, t("patiente"), bx + bw / 2, y + 15, PETIT, a(GRIS, 255), bw);
                default -> bouton(g, f, "mv" + id, bx, by, bw, bh, t("recuperer"), l.action() && !attente, false, OR, () -> {
                    attente = true;
                    SonsUi.clic(0.7F);
                    action(ReseauHdv.RECUPERER, id);
                });
            }
        }
        if (mes.size() > 6) {
            float h = 180, th = h * 6 / mes.size(), ty = y0 + 18 + (h - th) * defile / Math.max(1, mes.size() - 6);
            Trace.rect(g, 581.67F, ty, 583.33F, ty + th, a(0xFFFFFF, 90));
        }
    }
}
