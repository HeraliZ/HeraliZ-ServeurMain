package fr.heraliz.carte.client;

import fr.heraliz.airstrike.client.HelicoCarte;
import fr.heraliz.carte.CarteConfig;
import fr.heraliz.carte.CarteNet;
import fr.heraliz.carte.Lieu;
import fr.heraliz.noyau.client.kit.Echelle;
import fr.heraliz.ping.PingType;
import fr.heraliz.ping.client.PingsClient;
import fr.heraliz.ping.net.Paquets;
import fr.heraliz.ping.net.PingNet;
import fr.heralisz.utils.client.kit.SonsUi;
import fr.heralisz.utils.client.kit.Ui;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.border.WorldBorder;
import net.minecraftforge.common.ForgeConfigSpec;
import org.lwjgl.glfw.GLFW;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/**
 * La carte du monde (touche M), dans le style de Minecraft (24/12, choix du propriétaire : « rester dans un truc MC ») : l'île vue du ciel, signes en pixels
 * ({@link Pixels}), police de Minecraft ({@link Mots}), panneau de pierre qui se replie en une rangée de cases. Échelle entière : tous les pixels ont la même
 * taille.
 * <ul>
 *     <li>Fond : vue du ciel ({@link Fond}), coupée à la <b>bordure</b> : bordure du monde envoyée par le serveur, bordure écrite dans carte.json et emprise des
 *     images (la plus petite des trois). Dehors : la mer, rien d'autre ; le déplacement et le zoom ne sortent pas de la bordure.</li>
 *     <li>Calques (panneau de gauche, chacun se coupe d'un clic, retenus d'une partie à l'autre) : où l'on ne construit pas ({@link Interdits} : villes et grands
 *     lieux de loin, maisons isolées et routes de près ; 02/01, bases en terrains de clan : les terrains à la place, libres, au clan ou pris), territoires des clans, extractions (vert vif : ouvertes ; éteint : fermées), recycleurs, gares, lieux,
 *     mon clan (membres et pings), grille de 500 m.</li>
 *     <li>Un nom ne passe jamais sous un signe ni sur un autre nom ; les villes sont toujours nommées, les autres noms viennent en s'approchant.</li>
 *     <li>Le joueur : flèche dans sa direction. Jamais d'autres joueurs que ceux de son clan, jamais la base d'un autre clan, jamais les bunkers (ni nommés ni
 *     entourés, sauf si le serveur les montre : {@link CalquesClient#bunkers}).</li>
 *     <li>Souris : glisser = déplacer, molette ou boutons + / − = zoom, clic = choisir un territoire (fiche à droite), clic droit = marquer un point pour son
 *     clan (ping) ou retirer son propre ping. Espace = revenir sur soi ; la touche de la carte ou Échap = fermer.</li>
 * </ul>
 */
public final class EcranCarte extends Screen {
    private static final int BLANC = 0xFFFFFFFF, GRIS = 0xFFA8A6A0, ETEINT = 0xFF807E7A, BORD = 0xFF0E0C0C, FILET = 0xFF545250, MER = 0xFF122C52, VERT = 0xFF7FE58E, VERT_ETEINT = 0xFFB8C4BA,
            ROUGE = 0xFFFF6B5E, AMBRE = 0xFFF2BE4E, BLEU = 0xFF8FC2FF, HELICO = 0xFFFF6A46, NEUTRE = 0x6FA8FF;
    /** Géométrie, en pixels d'interface. */
    private static final int MARGE = 6, PANNEAU_L = 122, CASES_L = 26, FICHE_L = 190, LIGNE = 13, CASE = 21, ENTETE = 20, CLAN_H = 32, BAS_H = 18;
    private static final int GRILLE = 500;
    private static final float K_MAX = 3f;
    /** Pixels d'interface par bloc : en dessous, petits signes et villes seulement ; au-dessus de NOMS, tous les noms ; maisons isolées entre les deux dernières. */
    private static final float LOIN = 0.18f, NOMS = 0.35f, FINS_0 = 0.22f, FINS_1 = 0.45f;
    /** Un lieu à plus de tant de blocs de tout le reste, dans une zone interdite (plateforme, labo) : nommé même de loin, son contour se voit. */
    private static final double ISOLE = 345;
    private static final float[] ECHELLES = {5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000, 5000};
    /** Bordure « par défaut » de Minecraft (immense) : au-delà, on l'ignore. */
    private static final double BORDURE_MAX = 1.0E6;

    /** Calques, dans l'ordre du panneau : clé de langue, signe, réglage retenu. */
    private enum Calque {
        CONSTRUCTION(Pixels.MUR, CarteConfig.CONSTRUCTION), TERRITOIRES(Pixels.DRAPEAU, CarteConfig.TERRITOIRES), EXTRACTIONS(Pixels.SORTIE, CarteConfig.EXTRACTIONS),
        RECYCLEURS(Pixels.RECYCLEUR, CarteConfig.RECYCLEURS), GARES(Pixels.GARE, CarteConfig.GARES), LIEUX(Pixels.POINT, CarteConfig.LIEUX), CLAN(Pixels.MEMBRE, CarteConfig.CLAN),
        GRILLE(Pixels.GRILLE, CarteConfig.GRILLE);

        final int signe;
        final ForgeConfigSpec.BooleanValue reglage;
        final String cle = "heraliz_carte.calque." + name().toLowerCase(Locale.ROOT);

        Calque(int signe, ForgeConfigSpec.BooleanValue reglage) {
            this.signe = signe;
            this.reglage = reglage;
        }

        /** 02/01 : avec des terrains de clan, on ne construit plus : le calque montre les terrains. */
        private boolean terrains() {
            return this == CONSTRUCTION && fr.heraliz.noyau.api.EtatClient.terrains();
        }

        String cle() {
            return terrains() ? "heraliz_carte.calque.terrains" : cle;
        }

        int signe() {
            return terrains() ? Pixels.MAISON : signe;
        }
    }

    private static final Calque[] CALQUES = Calque.values();

    /** Panneau de gauche : rangée de cases (replié), calques, ou liste des territoires. */
    private enum Volet { CASES, CALQUES, TERRITOIRES }

    /** Zoom retenu d'une ouverture à l'autre pendant la partie (-1 : première ouverture). */
    private static float zoomMemo = -1f;

    private final boolean[] actifs = new boolean[CALQUES.length];
    private Volet volet = Volet.CALQUES;
    private double cx, cz, cxCible, czCible;
    private float k, kCible;
    private long derniereImage, derniereDemande;
    private boolean glisse, aBouge;
    private double glisseX, glisseY;
    @Nullable
    private String selection;
    private boolean menu;
    private int menuX, menuY, menuMondeX, menuMondeZ;
    private int defilement, listeY0, listeY1, panneauY1, ficheY1;
    /** Première cible du menu « marquer ici » dans la liste de l'image. */
    private int menuDebut;
    private float ox, oy, unPixel = 1f / 3f;

    // ---- ce que montre la carte cette image
    private List<Sources.Zone> zones = List.of();
    private int zonesHors;
    private List<Sources.Allie> allies = List.of();
    private List<Sources.Extraction> ouvertes = List.of();
    private List<CarteNet.Point> fermees = List.of(), bunkers = List.of();
    /** Terrains de clan (02/01) : x, z, état (0 libre, 1 au clan, 2 pris) à la suite, puis leur côté en blocs. */
    private int[] terrains = {};
    /** Base du clan dans le monde affiché (04/11), ou null. */
    @Nullable
    private CarteNet.BaseS2C baseIci;
    /** Hélicoptère en vol et épaves (événement de la carte, sur la carte seulement), toujours montrés. */
    private List<HelicoCarte.Marque> helicos = List.of();
    /** Marques des autres événements (convoi, navire, plateforme) sur l'île. */
    private List<MarquesEvenement.Marque> evenements = List.of();
    private List<Lieu> lieuxIci = List.of();
    private int recycleurs, gares;
    @Nullable
    private Sources.MonClan monClan;
    @Nullable
    private CalquesClient.Construction construction;
    @Nullable
    private Fond.Info fond;
    private boolean fondIci;
    /** Rectangle de la carte en blocs (x0, z0, x1, z1) : bordure ∩ emprise du fond ; null si rien ne la limite. */
    @Nullable
    private double[] lim;
    private double px, pz;
    private float cap;
    private long heureDeJeu;

    /** Zone cliquable de l'image (reconstruite à chaque image ; la dernière ajoutée est au-dessus). */
    private record Cible(int x0, int y0, int x1, int y1, Runnable action) {
        boolean dans(double x, double y) {
            return x >= x0 && x < x1 && y >= y0 && y < y1;
        }
    }

    /** Texte à écrire après les formes : bord 0 = ombre d'un pixel, sinon contour de cette couleur. */
    private record Ecrit(String texte, int x, int y, int couleur, int bord) {
    }

    private final List<Cible> cibles = new ArrayList<>();
    /** Rectangles déjà pris par un signe ou un nom (x0, y0, x1, y1). */
    private final List<int[]> places = new ArrayList<>();
    private final List<Ecrit> ecrits = new ArrayList<>();
    private final Set<String> nommes = new HashSet<>();

    public EcranCarte() {
        super(Component.translatable("heraliz_carte.titre"));
    }

    // =================================================================== le monde, derrière
    /**
     * Entre deux dessins du monde caché derrière la carte ; temps à plein après le dernier morceau de carte reçu ou en construction ; au plus tant de temps après
     * la dernière arrivée : un feu, de l'eau ou une porte qui change près du joueur refait un morceau sans arrêt, sans jamais en faire arriver.
     */
    private static final long MONDE_MS = 200, PLEIN_MS = 1500, ARRIVEE_MS = 15_000;
    private static long mondeDessine, pleinJusqua, arrivee = -ARRIVEE_MS;

    /**
     * Vrai si la carte couvre l'écran et que le monde derrière elle n'a pas besoin d'être redessiné à cette image ({@code MondeSousLaCarteMixin}). Tant que des
     * morceaux de carte arrivent ou se construisent, il est dessiné à chaque image comme carte fermée : le jeu ne les construit qu'en dessinant (26/12 : après une
     * téléportation carte ouverte, le monde était presque vide à la fermeture).
     */
    public static boolean cacheLeMonde() {
        if (!(Minecraft.getInstance().screen instanceof EcranCarte)) return false;
        long t = Util.getMillis();
        if (t < pleinJusqua || t - mondeDessine >= MONDE_MS) {
            mondeDessine = t;
            return false;
        }
        return true;
    }

    /** Le monde vient d'être dessiné : reste-t-il des morceaux arrivés il y a peu à construire ? */
    public static void mondeDessine() {
        Minecraft mc = Minecraft.getInstance();
        if (!(mc.screen instanceof EcranCarte) || mc.levelRenderer.hasRenderedAllChunks()) return;
        long t = Util.getMillis();
        if (t - arrivee < ARRIVEE_MS) pleinJusqua = t + PLEIN_MS;
    }

    /** Un morceau de carte vient d'arriver du serveur. */
    static void morceauArrive() {
        arrivee = Util.getMillis();
        pleinJusqua = arrivee + PLEIN_MS;
    }

    // =================================================================== ouverture, fermeture
    @Override
    protected void init() {
        Echelle.forcerEntiere(this);
        unPixel = 1f / (float) minecraft.getWindow().getGuiScale();
        if (derniereImage == 0) {
            for (Calque c : CALQUES) actifs[c.ordinal()] = c.reglage.get();
            volet = CarteConfig.PANNEAU.get() ? Volet.CALQUES : Volet.CASES;
        }
        ox = milieu();
        oy = (height - BAS_H) / 2f;
        if (derniereImage == 0) {
            fond = Fond.info();
            fondIci = fond != null && minecraft.level != null && fond.dimension().equals(minecraft.level.dimension().location());
            limites();
            Player p = minecraft.player;
            if (p != null) {
                cx = cxCible = p.getX();
                cz = czCible = p.getZ();
            }
            k = kCible = Mth.clamp(zoomMemo > 0 ? zoomMemo : 0.25f, kMin(), K_MAX);
            borner();
            cx = cxCible;
            cz = czCible;
            derniereImage = Util.getMillis();
            Sources.demanderClans();
            BaseClient.demander();   // 04/11 : repère de la base du clan
            CalquesClient.ouvrir();   // 24/12 : construction et extractions possibles
            derniereDemande = derniereImage;
            // aucun son à l'ouverture ni à la fermeture (2.22.0, demande du propriétaire)
        }
    }

    @Override
    public void removed() {
        zoomMemo = kCible;
        CalquesClient.fermer();
        Fond.fermer();
        Mots.vider();
        for (Calque c : CALQUES) c.reglage.set(actifs[c.ordinal()]);
        CarteConfig.PANNEAU.set(volet != Volet.CASES);
        CarteConfig.CLIENT_SPEC.save();
        Echelle.restaurer();
        super.removed();
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void renderBackground(GuiGraphics g) {
        // le fond est dessiné par render (la carte couvre tout l'écran)
    }

    private boolean montre(Calque c) {
        return actifs[c.ordinal()];
    }

    // =================================================================== projection, bordure
    private float sx(double x) {
        return (float) (ox + (x - cx) * k);
    }

    private float sy(double z) {
        return (float) (oy + (z - cz) * k);
    }

    private double mondeX(double x) {
        return cx + (x - ox) / k;
    }

    private double mondeZ(double y) {
        return cz + (y - oy) / k;
    }

    /**
     * Rectangle de la carte : la bordure du monde du joueur (envoyée par le serveur ; ignorée si c'est celle, immense, de
     * Minecraft par défaut), la bordure de carte.json et l'emprise des images, la plus petite des trois.
     */
    private void limites() {
        double x0 = -Double.MAX_VALUE, z0 = -Double.MAX_VALUE, x1 = Double.MAX_VALUE, z1 = Double.MAX_VALUE;
        boolean borne = false;
        if (minecraft != null && minecraft.level != null) {
            WorldBorder wb = minecraft.level.getWorldBorder();
            if (wb.getSize() < BORDURE_MAX) {
                x0 = wb.getMinX();
                z0 = wb.getMinZ();
                x1 = wb.getMaxX();
                z1 = wb.getMaxZ();
                borne = true;
            }
        }
        Fond.Info f = fond;
        if (f != null && fondIci) {
            x0 = Math.max(x0, f.x0());
            z0 = Math.max(z0, f.z0());
            x1 = Math.min(x1, f.x0() + f.largeur());
            z1 = Math.min(z1, f.z0() + f.hauteur());
            int[] b = f.bordure();
            if (b != null) {
                x0 = Math.max(x0, b[0]);
                z0 = Math.max(z0, b[1]);
                x1 = Math.min(x1, b[2]);
                z1 = Math.min(z1, b[3]);
            }
            borne = true;
        }
        lim = borne && x1 > x0 && z1 > z0 ? new double[]{x0, z0, x1, z1} : null;
    }

    /** Le point (x, z) du monde est dans la carte (toujours vrai sans limite). */
    private boolean dansCarte(double x, double z) {
        double[] l = lim;
        return l == null || (x >= l[0] && x <= l[2] && z >= l[1] && z <= l[3]);
    }

    /** Bord droit du panneau de gauche. */
    private int gauche() {
        return MARGE + (volet == Volet.CASES ? CASES_L : PANNEAU_L);
    }

    private float milieu() {
        return Math.round((gauche() + width) / 2f);
    }

    private float aireL() {
        return width - gauche() - 2 * MARGE;
    }

    private float aireH() {
        return height - BAS_H - MARGE;
    }

    /** Le panneau s'ouvre ou se replie : le milieu de la carte change, le terrain ne bouge pas. */
    private void changerVolet(Volet v) {
        float avant = ox;
        volet = v;
        ox = milieu();
        cx += (ox - avant) / k;
        cxCible += (ox - avant) / kCible;
        borner();
    }

    /** Zoom minimal : toute la carte tient à l'écran (sans limite : environ 8 km de large). */
    private float kMin() {
        double[] l = lim;
        if (l == null) return 0.05f;
        return Math.max(0.005f, Math.min(K_MAX, (float) Math.min(aireL() / (l[2] - l[0]), aireH() / (l[3] - l[1]))));
    }

    /** Fondu de 0 (z ≤ a) à 1 (z ≥ b), adouci. */
    private static float fondu(float z, float a, float b) {
        float t = Mth.clamp((z - a) / (b - a), 0f, 1f);
        return t * t * (3 - 2 * t);
    }

    private void animer(long maintenant) {
        float dt = Math.min(100f, maintenant - derniereImage);
        derniereImage = maintenant;
        float t = 1f - (float) Math.exp(-dt / 70f);
        if (Math.abs(kCible - k) < kCible * 0.002f) k = kCible;
        else k = (float) Math.exp(Mth.lerp(t, Math.log(k), Math.log(kCible)));
        if (Math.abs(cxCible - cx) * k < 0.05 && Math.abs(czCible - cz) * k < 0.05) {
            cx = cxCible;
            cz = czCible;
        } else {
            cx += (cxCible - cx) * t;
            cz += (czCible - cz) * t;
        }
    }

    /**
     * Garde la vue dans la carte : si la carte entière tient à l'écran sur un axe, elle y est centrée ; sinon le centre
     * reste assez loin du bord pour ne jamais montrer au-delà de la bordure.
     */
    private void borner() {
        double[] l = lim;
        if (l == null) return;
        double demiL = aireL() / 2.0 / kCible, demiH = aireH() / 2.0 / kCible;
        cxCible = l[2] - l[0] <= demiL * 2 ? (l[0] + l[2]) / 2 : Mth.clamp(cxCible, l[0] + demiL, l[2] - demiL);
        czCible = l[3] - l[1] <= demiH * 2 ? (l[1] + l[3]) / 2 : Mth.clamp(czCible, l[1] + demiH, l[3] - demiH);
    }

    private void centrer(double x, double z) {
        cxCible = x;
        czCible = z;
        borner();
    }

    // =================================================================== image
    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        Player p = minecraft.player;
        if (p == null || minecraft.level == null) {
            onClose();
            return;
        }
        long maintenant = Util.getMillis();
        animer(maintenant);
        if (maintenant - derniereDemande >= 1000) {
            derniereDemande = maintenant;
            Sources.demanderClans();
        }
        ResourceLocation dim = minecraft.level.dimension().location();
        fond = Fond.info();
        fondIci = fond != null && fond.dimension().equals(dim);
        limites();
        zones = new ArrayList<>();
        zonesHors = 0;
        for (Sources.Zone z : Sources.zones()) {
            if (dansCarte(z.x() + 0.5, z.z() + 0.5)) zones.add(z);
            else zonesHors++;
        }
        allies = Sources.allies();
        monClan = Sources.monClan();
        ouvertes = new ArrayList<>();
        for (Sources.Extraction x : Sources.extractions()) if (x.dimension().equals(dim) && dansCarte(x.x(), x.z())) ouvertes.add(x);
        helicos = List.of();
        boolean ile = dim.equals(Level.OVERWORLD.location());
        if (ile) {
            for (HelicoCarte.Marque h : HelicoCarte.marques()) {
                if (!dansCarte(h.x(maintenant), h.z(maintenant))) continue;
                if (helicos.isEmpty()) helicos = new ArrayList<>(2);
                helicos.add(h);
            }
        }
        evenements = List.of();
        if (ile) {
            for (MarquesEvenement.Marque m : MarquesEvenement.toutes()) {
                if (!dansCarte(m.x(), m.z())) continue;
                if (evenements.isEmpty()) evenements = new ArrayList<>(2);
                evenements.add(m);
            }
        }
        construction = ile ? CalquesClient.construction() : null;
        bunkers = ile ? CalquesClient.bunkers() : List.of();
        terrains = ile ? CalquesClient.terrains() : new int[0];
        fermees = new ArrayList<>();
        if (ile) {
            for (CarteNet.Point q : CalquesClient.extractions()) {
                boolean ouverte = !dansCarte(q.x(), q.z());
                for (Sources.Extraction x : ouvertes) ouverte |= Math.abs(x.x() - q.x()) < 4 && Math.abs(x.z() - q.z()) < 4;
                if (!ouverte) fermees.add(q);
            }
        }
        lieuxIci = new ArrayList<>();
        recycleurs = gares = 0;
        for (Lieu l : LieuxClient.lieux()) {
            if (!l.dimension().equals(dim) || !dansCarte(l.x() + 0.5, l.z() + 0.5)) continue;
            lieuxIci.add(l);
            if (l.type() == Lieu.Type.RECYCLEUR) recycleurs++;
            else if (l.type() == Lieu.Type.GARE) gares++;
        }
        CarteNet.BaseS2C b = BaseClient.base();
        baseIci = b.a() && b.monde().equals(dim.toString()) && dansCarte(b.x() + 0.5, b.z() + 0.5) ? b : null;
        px = Mth.lerp(pt, p.xo, p.getX());
        pz = Mth.lerp(pt, p.zo, p.getZ());
        cap = (float) Math.toRadians(p.getViewYRot(pt) + 180f);
        heureDeJeu = minecraft.level.getGameTime();
        dessiner(g, mx, my, maintenant);
    }

    /** Le dessin seul : tout ce qu'il montre est déjà dans les champs. */
    private void dessiner(GuiGraphics g, int mx, int my, long maintenant) {
        if (selection != null && zone(selection) == null) selection = null;
        cibles.clear();
        places.clear();
        ecrits.clear();
        nommes.clear();
        g.fill(0, 0, width, height, MER);
        if (fondIci) Fond.dessiner(g, fond, ox, oy, cx, cz, k, width, height);
        CalquesClient.Construction c = montre(Calque.CONSTRUCTION) ? construction : null;
        if (c != null) Interdits.dessiner(g, c.trace(), sx(c.x0()), sy(c.z0()), c.pas() * k, unPixel, fondu(k, FINS_0, FINS_1));
        // ---- le terrain : signes, puis noms
        Pixels.debut(g);
        if (montre(Calque.GRILLE)) grille();
        signes(maintenant);
        Pixels.fin();
        noms();
        ecrire(g);
        if (montre(Calque.TERRITOIRES)) bannieres(g);
        // ---- panneaux, devant les noms du terrain : formes, puis textes
        g.pose().pushPose();
        g.pose().translate(0f, 0f, 100f);
        Pixels.debut(g);
        panneau(mx, my);
        legende();
        fiche(mx, my);
        zoomEtEchelle(mx, my);
        coordonnees(mx, my);
        Pixels.fin();
        if (!fondIci) {
            String t = I18n.get(fond == null ? "heraliz_carte.fond.absent.titre" : "heraliz_carte.fond.autre_monde.titre");
            mot(t, (int) ox, 30, BLANC, 0, BORD);
        }
        ecrire(g);
        Sources.Zone z = selection == null ? null : zone(selection);
        if (z != null) Sources.banniere(g, banniereDe(z), width - MARGE - FICHE_L + 8, ficheY() + 8, 12, 19);
        if (volet == Volet.TERRITOIRES && monClan != null) Sources.banniere(g, monClan.banniere(), MARGE + 8, panneauY1 - CLAN_H + 5, 12, 19);
        // ---- par-dessus tout
        g.pose().translate(0f, 0f, 200f);
        if (menu) menuMarquer(g, mx, my);
        else infobulle(g, mx, my, maintenant);
        g.pose().popPose();
    }

    /** al : -1 à gauche, 0 au milieu, 1 à droite de x ; bord 0 : ombre. */
    private void mot(String s, int x, int y, int couleur, int al, int bord) {
        int l = al < 0 ? 0 : Mots.largeur(font, s);
        ecrits.add(new Ecrit(s, al < 0 ? x : al == 0 ? x - l / 2 : x - l, y, couleur, bord));
    }

    private void ecrire(GuiGraphics g) {
        if (ecrits.isEmpty()) return;
        g.drawManaged(() -> {
            for (Ecrit e : ecrits) {
                if (e.bord() == 0) Mots.ombre(g, font, e.texte(), e.x(), e.y(), e.couleur());
                else Mots.contour(g, font, e.texte(), e.x(), e.y(), e.couleur(), e.bord());
            }
        });
        ecrits.clear();
    }

    // =================================================================== le terrain : signes
    private boolean ecran(int x, int y, int r) {
        return x + r >= 0 && y + r >= 0 && x - r <= width && y - r <= height;
    }

    /** Pose un signe et réserve sa place (aucun nom ne passera dessous). */
    private void signe(int n, double x, double z, int argb, int r) {
        int X = Math.round(sx(x)), Y = Math.round(sy(z));
        if (!ecran(X, Y, 120)) return;
        places.add(new int[]{X - r - 1, Y - r - 1, X + r + 2, Y + r + 2});
        if (ecran(X, Y, 8)) Pixels.signe(n, X, Y, argb);
    }

    private void signes(long maintenant) {
        boolean loin = k < LOIN;
        int r = loin ? 3 : 4;
        if (montre(Calque.CONSTRUCTION)) for (int i = 0; i + 2 < terrains.length; i += 3) terrain(terrains[i] + 0.5, terrains[i + 1] + 0.5, terrains[i + 2]);
        if (montre(Calque.LIEUX) && !loin) {
            for (Lieu l : lieuxIci) if (signeDe(l.type()) >= 0) signe(signeDe(l.type()), l.x() + 0.5, l.z() + 0.5, BLANC, l.type() == Lieu.Type.POINT ? 3 : 4);
        }
        if (montre(Calque.GARES)) for (Lieu l : lieuxIci) if (l.type() == Lieu.Type.GARE) signe(loin ? Pixels.GARE_P : Pixels.GARE, l.x() + 0.5, l.z() + 0.5, BLANC, r);
        if (montre(Calque.EXTRACTIONS)) for (CarteNet.Point q : fermees) signe(loin ? Pixels.SORTIE_FERMEE_P : Pixels.SORTIE_FERMEE, q.x() + 0.5, q.z() + 0.5, BLANC, r);
        if (montre(Calque.RECYCLEURS)) for (Lieu l : lieuxIci) if (l.type() == Lieu.Type.RECYCLEUR) signe(loin ? Pixels.RECYCLEUR_P : Pixels.RECYCLEUR, l.x() + 0.5, l.z() + 0.5, BLANC, r);
        if (montre(Calque.EXTRACTIONS)) {
            for (Sources.Extraction x : ouvertes) {
                if (!loin) rond(x);
                signe(loin ? Pixels.SORTIE_P : Pixels.SORTIE, x.x(), x.z(), BLANC, r);
            }
        }
        if (montre(Calque.TERRITOIRES) && !loin) {
            for (Sources.Zone z : zones) if (z.drapeau()) signe(Pixels.DRAPEAU, z.drapeauX() + 0.5, z.drapeauZ() + 0.5, clair(couleurZone(z)), 4);
        }
        for (CarteNet.Point q : bunkers) signe(Pixels.MILITAIRE, q.x() + 0.5, q.z() + 0.5, BLANC, 4);
        for (MarquesEvenement.Marque m : evenements) signe(m.signe().n, m.x(), m.z(), m.clignote() && maintenant % 900 >= 450 ? BLANC : m.couleur(), 4);
        for (HelicoCarte.Marque h : helicos) {
            double hx = h.x(maintenant), hz = h.z(maintenant);
            if (h.epave) {
                signe(Pixels.EPAVE, hx, hz, BLANC, 4);
                continue;
            }
            int X = Math.round(sx(hx)), Y = Math.round(sy(hz));
            places.add(new int[]{X - 6, Y - 6, X + 7, Y + 7});
            // rouge et blanc à tour de rôle : il se voit sans grossir
            if (ecran(X, Y, 8)) Pixels.tourne(Pixels.HELICO, X + 0.5f, Y + 0.5f, (float) Math.toRadians(h.lacet() + 180f), maintenant % 900 < 450 ? HELICO : BLANC);
        }
        if (baseIci != null) signe(Pixels.MAISON, baseIci.x() + 0.5, baseIci.z() + 0.5, BLANC, 4);
        if (montre(Calque.CLAN)) {
            for (int i = 0; i < PingsClient.n; i++) signe(Pixels.PING, PingsClient.PINGS[i].x, PingsClient.PINGS[i].z, 0xFF000000 | PingsClient.PINGS[i].type.couleur, 4);
            for (Sources.Allie a : allies) signe(Pixels.ALLIE, a.x(), a.z(), clair(couleurClan()), 3);
        }
        int X = Math.round(sx(px)), Y = Math.round(sy(pz));
        places.add(new int[]{X - 6, Y - 6, X + 7, Y + 7});
        if (ecran(X, Y, 8)) Pixels.tourne(Pixels.FLECHE, X + 0.5f, Y + 0.5f, cap, BLANC);
    }

    /** Couleurs d'un terrain : libre, à son clan, pris ; bord, puis dedans. */
    private static final int[][] TERRAIN = {{0xFF7FE58E, 0xB0285A34}, {0xFF8FC2FF, 0xFF2C4A78}, {0xFFA8705E, 0xFF4A2C26}};

    /** Un demi-côté de terrain, en pixels. */
    private float demiTerrain() {
        return (terrains.length % 3 == 1 ? terrains[terrains.length - 1] : 31) * k / 2;
    }

    /** Un terrain, à sa taille, 7 pixels au moins ; celui du clan porte sa maison. */
    private void terrain(double x, double z, int etat) {
        int X = Math.round(sx(x)), Y = Math.round(sy(z)), r = Math.max(3, Math.round(demiTerrain()));
        if (!ecran(X, Y, r + 2)) return;
        places.add(new int[]{X - r - 1, Y - r - 1, X + r + 2, Y + r + 2});
        int[] c = TERRAIN[Mth.clamp(etat, 0, 2)];
        Pixels.rect(X - r - 1, Y - r - 1, X + r + 2, Y + r + 2, BORD);
        Pixels.rect(X - r, Y - r, X + r + 1, Y + r + 1, c[0]);
        Pixels.rect(X - r + 1, Y - r + 1, X + r, Y + r, 0xFF000000 | c[1]);
    }

    /** Signe d'un lieu du calque « Lieux » ; -1 : son nom seul, ou un autre calque. */
    private static int signeDe(Lieu.Type t) {
        return switch (t) {
            case AERODROME -> Pixels.AVION;
            case MILITAIRE -> Pixels.MILITAIRE;
            case CENTRALE -> Pixels.ECLAIR;
            case USINE -> Pixels.USINE;
            case PORT -> Pixels.ANCRE;
            case HOPITAL -> Pixels.CROIX;
            case POINT -> Pixels.POINT;
            default -> -1;
        };
    }

    /** Étendue d'une extraction ouverte, en pointillés d'un pixel. */
    private void rond(Sources.Extraction x) {
        float r = x.rayon() * k, X = sx(x.x()), Y = sy(x.z());
        if (r < 9 || X + r < 0 || Y + r < 0 || X - r > width || Y - r > height) return;
        int n = Math.min(160, Math.max(12, Math.round(r * Mth.TWO_PI / 4)));
        for (int i = 0; i < n; i++) {
            float a = i * Mth.TWO_PI / n;
            int u = Math.round(X + r * Mth.cos(a)), v = Math.round(Y + r * Mth.sin(a));
            Pixels.rect(u, v, u + 2, v + 2, 0xFF0E2A18);
            Pixels.rect(u, v, u + 1, v + 1, VERT);
        }
    }

    /** Origine de la grille (colonne A, ligne 1) : coin nord-ouest de la carte, arrondi à 500 m. */
    private int grilleX0() {
        return lim != null ? (int) Math.floor(lim[0] / GRILLE) * GRILLE : 0;
    }

    private int grilleZ0() {
        return lim != null ? (int) Math.floor(lim[1] / GRILLE) * GRILLE : 0;
    }

    private void grille() {
        double xa = mondeX(0), xb = mondeX(width), za = mondeZ(0), zb = mondeZ(height);
        float haut = 0, bas = height, gauche = 0, droite = width;
        if (lim != null) {
            haut = Math.max(0, sy(lim[1]));
            bas = Math.min(height, sy(lim[3]));
            gauche = Math.max(0, sx(lim[0]));
            droite = Math.min(width, sx(lim[2]));
        }
        for (long x = (long) Math.floor(xa / GRILLE) * GRILLE; x <= xb; x += GRILLE) {
            int X = Math.round(sx(x));
            if (X >= gauche - 1 && X <= droite + 1) Pixels.rect(X, haut, X + 1, bas, 0x40FFFFFF);
        }
        for (long z = (long) Math.floor(za / GRILLE) * GRILLE; z <= zb; z += GRILLE) {
            int Y = Math.round(sy(z));
            if (Y >= haut - 1 && Y <= bas + 1) Pixels.rect(gauche, Y, droite, Y + 1, 0x40FFFFFF);
        }
        if (lim == null) return;
        // lettres en haut, chiffres à gauche de la carte visible
        int gx0 = grilleX0(), gz0 = grilleZ0(), xl = (int) Math.max(gauche() + 6, gauche + 4), yl = (int) Math.max(5, haut + 4);
        for (long x = (long) Math.floor(xa / GRILLE) * GRILLE; x <= xb; x += GRILLE) {
            int X = Math.round(sx(x + GRILLE / 2.0));
            if (x >= gx0 && x < lim[2] && X > xl + 8 && X < width - 6) etiquette(colonne((int) ((x - gx0) / GRILLE)), X, yl, 0xFFE4E0D6);
        }
        for (long z = (long) Math.floor(za / GRILLE) * GRILLE; z <= zb; z += GRILLE) {
            int Y = Math.round(sy(z + GRILLE / 2.0));
            if (z >= gz0 && z < lim[3] && Y > yl + 12 && Y < height - BAS_H - 8) etiquette(String.valueOf((z - gz0) / GRILLE + 1), xl + 3, Y - 4, 0xFFE4E0D6);
        }
    }

    static String colonne(int i) {
        if (i < 0) return "";
        StringBuilder sb = new StringBuilder();
        int n = i;
        do {
            sb.insert(0, (char) ('A' + n % 26));
            n = n / 26 - 1;
        } while (n >= 0);
        return sb.toString();
    }

    // =================================================================== le terrain : noms
    private boolean libre(int x0, int y0, int x1, int y1) {
        for (int[] p : places) if (x0 < p[2] && x1 > p[0] && y0 < p[3] && y1 > p[1]) return false;
        return true;
    }

    /** Écrit le nom, centré en x, haut des lettres en y, si la place est libre. */
    private boolean etiquette(String s, int x, int y, int couleur) {
        int l = Mots.largeur(font, s), x0 = x - l / 2;
        if (!libre(x0 - 2, y - 2, x0 + l + 2, y + 9)) return false;
        places.add(new int[]{x0 - 2, y - 2, x0 + l + 2, y + 9});
        if (x0 + l >= 0 && x0 <= width && y + 9 >= 0 && y <= height) ecrits.add(new Ecrit(s, x0, y, couleur, BORD));
        return true;
    }

    /** Décalages essayés pour un nom à montrer absolument, du plus proche au plus lointain. */
    private static final int[][] ECARTS = ecarts();

    private static int[][] ecarts() {
        List<int[]> l = new ArrayList<>();
        for (int dy = -36; dy <= 36; dy += 6) for (int dx = -48; dx <= 48; dx += 8) l.add(new int[]{dx, dy});
        l.sort(Comparator.comparingInt(e -> e[0] * e[0] + e[1] * e[1] * 2));
        return l.toArray(new int[0][]);
    }

    /** Une ville est toujours nommée, au plus près de sa place ; rend la place de son nom (milieu, haut). */
    private int[] ville(String s, int x, int y) {
        nommes.add(s.toLowerCase(Locale.ROOT));
        for (int[] e : ECARTS) if (etiquette(s, x + e[0], y + e[1] - 4, BLANC)) return new int[]{x + e[0], y + e[1] - 4};
        mot(s, x, y - 4, BLANC, 0, BORD);
        return new int[]{x, y - 4};
    }

    private void noms() {
        boolean loin = k < LOIN, tous = k >= NOMS;
        if (montre(Calque.LIEUX) || montre(Calque.TERRITOIRES)) {
            for (Sources.Zone z : zones) {
                int X = Math.round(sx(z.x() + 0.5)), Y = Math.round(sy(z.z() + 0.5));
                if (!ecran(X, Y, 120)) continue;
                int[] v = ville(z.nom(), X, Y);
                boolean urgent = "CAPTURE".equals(z.etat()) || "CONTESTE".equals(z.etat());
                // sous le nom, sinon au-dessus : une capture se voit de partout, le reste en s'approchant
                if (montre(Calque.TERRITOIRES) && (urgent || !loin && !z.libre())) {
                    String e = ligneEtat(z);
                    int c = clair(couleurLigne(z));
                    if (!etiquette(e, v[0], v[1] + 11, c) && !etiquette(e, v[0], v[1] - 11, c) && urgent) mot(e, v[0], v[1] + 11, c, 0, BORD);
                }
            }
        }
        if (baseIci != null) {
            // sous la maison, sinon au-dessus (un ping ou le joueur tout près)
            String s = I18n.get("heraliz_carte.base");
            int X = Math.round(sx(baseIci.x() + 0.5)), Y = Math.round(sy(baseIci.z() + 0.5));
            if (!etiquette(s, X, Y + 8, BLANC) && !etiquette(s, X, Y - 15, BLANC)) etiquette(s, X, Y + 14, BLANC);
        }
        if (montre(Calque.LIEUX)) {
            for (Lieu l : lieuxIci) {
                if (l.type() == Lieu.Type.VILLE && !nommes.contains(l.nom().toLowerCase(Locale.ROOT))) ville(l.nom(), Math.round(sx(l.x() + 0.5)), Math.round(sy(l.z() + 0.5)));
            }
        }
        for (CarteNet.Point q : bunkers) etiquette(q.nom(), Math.round(sx(q.x() + 0.5)), Math.round(sy(q.z() + 0.5)) + 8, BLANC);
        if (montre(Calque.CLAN)) {
            for (int i = 0; i < PingsClient.n; i++) {
                PingsClient.Visuel v = PingsClient.PINGS[i];
                etiquette(I18n.get(v.type.cle()), Math.round(sx(v.x)), Math.round(sy(v.z)) - 15, clair(v.type.couleur));
            }
            for (Sources.Allie a : allies) etiquette(a.nom(), Math.round(sx(a.x())), Math.round(sy(a.z())) + 7, BLANC);
        }
        if (montre(Calque.EXTRACTIONS) && tous) {
            for (Sources.Extraction x : ouvertes) {
                int s = x.secondesRestantes(heureDeJeu);
                String n = I18n.get("heraliz_carte.extraction", x.nom());
                etiquette(s < 0 ? n : n + " · " + duree(s * 1000L), Math.round(sx(x.x())), Math.round(sy(x.z())) + 8, VERT);
            }
        }
        if (montre(Calque.LIEUX)) {
            for (Lieu l : lieuxIci) {
                if (l.type() == Lieu.Type.VILLE || l.type() == Lieu.Type.RECYCLEUR || l.type() == Lieu.Type.GARE) continue;
                int X = Math.round(sx(l.x() + 0.5)), Y = Math.round(sy(l.z() + 0.5));
                boolean grand = l.type() == Lieu.Type.AERODROME || l.type() == Lieu.Type.MILITAIRE || l.type() == Lieu.Type.PORT || l.type() == Lieu.Type.CENTRALE;
                if (nommes.contains(l.nom().toLowerCase(Locale.ROOT))) continue;
                if (loin) {
                    if (grand) etiquette(l.nom(), X, Y - 4, BLANC);
                    else if (isole(l)) ville(l.nom(), X, Y + 11);
                } else if (l.type() == Lieu.Type.VILLAGE) etiquette(l.nom(), X, Y - 4, BLANC);
                else if (tous || grand) etiquette(l.nom(), X, Y + 8, BLANC);
            }
        }
        if (!tous) return;
        if (montre(Calque.GARES)) for (Lieu l : lieuxIci) if (l.type() == Lieu.Type.GARE) etiquette(nom(l), Math.round(sx(l.x() + 0.5)), Math.round(sy(l.z() + 0.5)) + 8, BLANC);
        if (montre(Calque.EXTRACTIONS)) for (CarteNet.Point q : fermees) etiquette(I18n.get("heraliz_carte.extraction", q.nom()), Math.round(sx(q.x() + 0.5)), Math.round(sy(q.z() + 0.5)) + 8, VERT_ETEINT);
    }

    /** Lieu loin de tout et entouré d'un contour (plateforme, labo) : son nom dit pourquoi, même de loin. */
    private boolean isole(Lieu l) {
        if (construction == null || !construction.grandLieu(l.x(), l.z())) return false;
        for (Sources.Zone z : zones) if (pres(l, z.x(), z.z())) return false;
        for (Lieu q : lieuxIci) if (q != l && pres(l, q.x(), q.z())) return false;
        for (Sources.Extraction x : ouvertes) if (pres(l, x.x(), x.z())) return false;
        for (CarteNet.Point q : fermees) if (pres(l, q.x(), q.z())) return false;
        return true;
    }

    private static boolean pres(Lieu l, double x, double z) {
        return Math.hypot(x - l.x(), z - l.z()) < ISOLE;
    }

    /** Nom écrit d'un lieu : le sien, ou celui de son type pour un repère sans nom (19/11 : « Recycleur »). */
    private static String nom(Lieu l) {
        return l.nom().isEmpty() ? I18n.get(l.type().cle()) : l.nom();
    }

    private void bannieres(GuiGraphics g) {
        if (k < LOIN) return;
        for (Sources.Zone z : zones) {
            if (z.libre() || z.proprioBanniere() == null) continue;
            int X = Math.round(sx(z.x() + 0.5)), Y = Math.round(sy(z.z() + 0.5));
            if (ecran(X, Y, 30) && X > gauche() + 6) Sources.banniere(g, z.proprioBanniere(), X - 5, Y - 24, 10, 16);
        }
    }

    // =================================================================== territoires : couleurs et états
    private int couleurZone(Sources.Zone z) {
        return z.libre() ? NEUTRE : z.proprioCouleur();
    }

    private int couleurClan() {
        return monClan != null ? monClan.couleur() : 0x5686CE;
    }

    /** Couleur d'un clan, éclaircie si elle est trop sombre pour un texte. */
    private static int clair(int rgb) {
        int clarte = ((rgb >> 16 & 0xFF) * 30 + (rgb >> 8 & 0xFF) * 59 + (rgb & 0xFF) * 11) / 100;
        // juste assez de blanc pour atteindre CLARTE : un clan noir ou bleu nuit reste lisible sur la forêt, un clan vif garde sa couleur
        return 0xFF000000 | (clarte < CLARTE ? Ui.mix(rgb & 0xFFFFFF, 0xFFFFFF, (CLARTE - clarte) / (float) (255 - clarte)) : rgb) & 0xFFFFFF;
    }

    /** Clarté la plus basse d'une couleur de clan sur la carte (0 à 255). */
    private static final int CLARTE = 165;

    private String ligneEtat(Sources.Zone z) {
        return switch (z.etat()) {
            case "CAPTURE" -> "[" + z.capteurTag() + "] " + Math.round(z.progression() * 100) + " %";
            case "CONTESTE" -> I18n.get("heraliz_carte.etat.contestee");
            default -> "[" + z.proprioTag() + "]";
        };
    }

    private int couleurLigne(Sources.Zone z) {
        return "CAPTURE".equals(z.etat()) ? z.capteurCouleur() : "CONTESTE".equals(z.etat()) ? ROUGE : couleurZone(z);
    }

    private int couleurEtat(Sources.Zone z) {
        return switch (z.etat()) {
            case "CAPTURE" -> AMBRE;
            case "CONTESTE" -> ROUGE;
            case "PROTEGEE" -> BLEU;
            default -> GRIS;
        };
    }

    private String libelleEtat(Sources.Zone z) {
        return I18n.get(switch (z.etat()) {
            case "CAPTURE" -> "heraliz_carte.etat.capture";
            case "CONTESTE" -> "heraliz_carte.etat.contestee";
            case "PROTEGEE" -> "heraliz_carte.etat.protegee";
            case "TENUE" -> "heraliz_carte.etat.tenue";
            default -> "heraliz_carte.etat.libre";
        });
    }

    @Nullable
    private static Object banniereDe(Sources.Zone z) {
        return !z.libre() ? z.proprioBanniere() : "CAPTURE".equals(z.etat()) ? z.capteurBanniere() : null;
    }

    @Nullable
    private Sources.Zone zone(String id) {
        for (Sources.Zone z : zones) if (z.id().equals(id)) return z;
        return null;
    }

    // =================================================================== panneau de gauche
    private void cible(int x0, int y0, int x1, int y1, Runnable action) {
        cibles.add(new Cible(x0, y0, x1, y1, () -> {
            action.run();
            SonsUi.clic(0.4f);
        }));
    }

    private void basculer(Calque c) {
        actifs[c.ordinal()] = !actifs[c.ordinal()];
    }

    private String compte(Calque c) {
        return switch (c) {
            case TERRITOIRES -> Sources.clansPresents() ? String.valueOf(zones.size()) : "-";
            case EXTRACTIONS -> fermees.isEmpty() ? String.valueOf(ouvertes.size()) : ouvertes.size() + "/" + (ouvertes.size() + fermees.size());
            case RECYCLEURS -> String.valueOf(recycleurs);
            case GARES -> String.valueOf(gares);
            case LIEUX -> String.valueOf(lieuxIci.size() - recycleurs - gares);
            case CLAN -> monClan == null ? "-" : String.valueOf(allies.size() + 1);
            case CONSTRUCTION -> terrains.length == 0 ? "" : terrainsLibres() + "/" + terrains.length / 3;
            default -> "";
        };
    }

    private int terrainsLibres() {
        int n = 0;
        for (int i = 2; i < terrains.length; i += 3) if (terrains[i] == 0) n++;
        return n;
    }

    private int teinte(Calque c) {
        int t = c == Calque.TERRITOIRES ? 0xFF6F96DC : BLANC;
        return montre(c) ? t : 0xFF000000 | Ui.mix(t & 0xFFFFFF, 0x262423, 0.62f);
    }

    private void panneau(int mx, int my) {
        int x = MARGE, y = MARGE;
        if (volet == Volet.CASES) {
            panneauY1 = y + 14 + CALQUES.length * CASE + 4;
            Pixels.cadre(x, y, x + CASES_L, panneauY1);
            boolean surTitre = mx >= x && mx < x + CASES_L && my >= y && my < y + 14;
            mot(">", x + CASES_L / 2 + 1, y + 4, surTitre ? BLANC : GRIS, 0, 0);
            cible(x, y, x + CASES_L, y + 14, () -> changerVolet(Volet.CALQUES));
            for (Calque c : CALQUES) {
                int cy = y + 14 + c.ordinal() * CASE;
                boolean survol = mx >= x + 3 && mx < x + 23 && my >= cy && my < cy + 20;
                Pixels.caseObjet(x + 3, cy, montre(c), survol);
                Pixels.signe(c.signe(), x + 12, cy + 9, teinte(c));
                cible(x + 3, cy, x + 23, cy + 20, () -> basculer(c));
            }
            return;
        }
        int xi = x + 7, xd = x + PANNEAU_L - 8;
        if (volet == Volet.TERRITOIRES) {
            listeTerritoires(mx, my, x, y, xi, xd);
            return;
        }
        panneauY1 = y + ENTETE + 2 + CALQUES.length * LIGNE + 20;
        Pixels.cadre(x, y, x + PANNEAU_L, panneauY1);
        boolean surTitre = mx >= x && mx < x + PANNEAU_L && my >= y && my < y + ENTETE - 3;
        String nom = LieuxClient.nomCarte();
        mot(Mots.couper(font, nom.isEmpty() || nom.equals(NOM_PAR_DEFAUT) ? I18n.get("heraliz_carte.titre") : nom, xd - xi - 12), xi, y + 6, BLANC, -1, 0);
        mot("<", xd, y + 6, surTitre ? BLANC : GRIS, 1, 0);
        cible(x, y, x + PANNEAU_L, y + ENTETE - 3, () -> changerVolet(Volet.CASES));
        Pixels.rect(xi - 1, y + 17, xd + 1, y + 18, FILET);
        for (Calque c : CALQUES) {
            int ly = y + ENTETE + 1 + c.ordinal() * LIGNE;
            boolean survol = mx >= x + 3 && mx < x + PANNEAU_L - 3 && my >= ly && my < ly + LIGNE;
            if (survol) Pixels.rect(x + 3, ly, x + PANNEAU_L - 3, ly + LIGNE, 0x1EFFFFFF);
            Pixels.signe(c.signe(), xi + 4, ly + 6, teinte(c));
            String n = compte(c);
            mot(n, xd, ly + 3, montre(c) ? GRIS : ETEINT, 1, 0);
            mot(Mots.couper(font, I18n.get(c.cle()), xd - xi - 16 - Mots.largeur(font, n)), xi + 14, ly + 3, montre(c) ? BLANC : ETEINT, -1, 0);
            cible(x + 3, ly, x + PANNEAU_L - 3, ly + LIGNE, () -> basculer(c));
        }
        int yb = y + ENTETE + 3 + CALQUES.length * LIGNE;
        Pixels.rect(xi - 1, yb, xd + 1, yb + 1, FILET);
        boolean surListe = mx >= x && mx < x + PANNEAU_L && my >= yb + 1 && my < panneauY1;
        mot(I18n.get("heraliz_carte.territoires"), xi, yb + 6, BLANC, -1, 0);
        mot(">", xd, yb + 6, surListe ? BLANC : GRIS, 1, 0);
        cible(x, yb + 1, x + PANNEAU_L, panneauY1, () -> volet = Volet.TERRITOIRES);
    }

    /** Nom d'une carte que le staff n'a pas nommée (LieuxData). */
    private static final String NOM_PAR_DEFAUT = "HeraliZ";

    private void listeTerritoires(int mx, int my, int x, int y, int xi, int xd) {
        int pied = (monClan != null ? CLAN_H : 4) + (zonesHors > 0 ? 12 : 0), place = Math.max(1, (height - BAS_H - 2 * MARGE - ENTETE - pied) / LIGNE);
        int visibles = Math.min(place, Math.max(1, zones.size()));
        listeY0 = y + ENTETE + 1;
        listeY1 = listeY0 + visibles * LIGNE;
        panneauY1 = listeY1 + pied;
        Pixels.cadre(x, y, x + PANNEAU_L, panneauY1);
        boolean surTitre = mx >= x && mx < x + PANNEAU_L && my >= y && my < y + ENTETE - 3;
        mot("<", xi, y + 6, surTitre ? BLANC : GRIS, -1, 0);
        mot(I18n.get("heraliz_carte.territoires"), xi + 11, y + 6, BLANC, -1, 0);
        cible(x, y, x + PANNEAU_L, y + ENTETE - 3, () -> volet = Volet.CALQUES);
        Pixels.rect(xi - 1, y + 17, xd + 1, y + 18, FILET);
        if (zones.isEmpty()) mot(Mots.couper(font, I18n.get("heraliz_carte.aucun_territoire"), xd - xi), xi, listeY0 + 3, GRIS, -1, 0);
        defilement = Mth.clamp(defilement, 0, Math.max(0, zones.size() - visibles));
        for (int i = 0; i < visibles && defilement + i < zones.size(); i++) {
            Sources.Zone z = zones.get(defilement + i);
            int ly = listeY0 + i * LIGNE;
            boolean survol = mx >= x + 3 && mx < x + PANNEAU_L - 3 && my >= ly && my < ly + LIGNE;
            if (survol || z.id().equals(selection)) Pixels.rect(x + 3, ly, x + PANNEAU_L - 3, ly + LIGNE, z.id().equals(selection) ? 0x34FFFFFF : 0x1EFFFFFF);
            Pixels.rect(xi, ly + 3, xi + 5, ly + 10, 0xFF120F0F);
            Pixels.rect(xi + 1, ly + 4, xi + 4, ly + 9, 0xFF000000 | couleurZone(z));
            // à droite, le plus court : l'avancée d'une capture, une alerte, ou le clan qui tient
            String d = "CAPTURE".equals(z.etat()) ? Math.round(z.progression() * 100) + " %" : "CONTESTE".equals(z.etat()) ? "!" : z.proprioTag();
            mot(d, xd, ly + 3, "CAPTURE".equals(z.etat()) || "CONTESTE".equals(z.etat()) ? couleurEtat(z) : clair(couleurZone(z)), 1, 0);
            mot(Mots.couper(font, z.nom(), xd - xi - 14 - Mots.largeur(font, d)), xi + 10, ly + 3, BLANC, -1, 0);
            cible(x + 3, ly, x + PANNEAU_L - 3, ly + LIGNE, () -> {
                selection = z.id();
                centrer(z.x() + 0.5, z.z() + 0.5);
            });
        }
        if (zones.size() > visibles) {
            int h = listeY1 - listeY0, t = Math.max(8, h * visibles / zones.size()), yb = listeY0 + (h - t) * defilement / Math.max(1, zones.size() - visibles);
            Pixels.rect(x + PANNEAU_L - 5, listeY0, x + PANNEAU_L - 3, listeY1, 0xFF120F0F);
            Pixels.rect(x + PANNEAU_L - 5, yb, x + PANNEAU_L - 3, yb + t, 0xFF8B8985);
        }
        // territoires de l'ancienne carte (centre hors de la bordure) : cachés, à reposer en jeu
        if (zonesHors > 0) mot(Mots.couper(font, I18n.get("heraliz_carte.territoires_hors", String.valueOf(zonesHors)), xd - xi), xi, listeY1 + 3, AMBRE, -1, 0);
        if (monClan == null) return;
        int yc = panneauY1 - CLAN_H;
        Pixels.rect(xi - 1, yc + 1, xd + 1, yc + 2, FILET);
        int xt = monClan.banniere() == null ? xi : xi + 18;
        mot(Mots.couper(font, monClan.nom(), xd - xt), xt, yc + 6, clair(couleurClan()), -1, 0);
        Pixels.signe(Pixels.DRAPEAU, xt + 4, yc + 21, clair(couleurClan()));
        mot(String.valueOf(monClan.territoires()), xt + 12, yc + 18, GRIS, -1, 0);
        Pixels.signe(Pixels.MEMBRE, xt + 34, yc + 21, BLANC);
        mot(String.valueOf(monClan.enLigne()), xt + 42, yc + 18, GRIS, -1, 0);
    }

    // =================================================================== bas de l'écran, coordonnées, zoom
    private void legende() {
        if (terrains.length > 0 && montre(Calque.CONSTRUCTION)) {
            legendeTerrains();
            return;
        }
        if (construction == null || !montre(Calque.CONSTRUCTION)) return;
        String non = I18n.get("heraliz_carte.legende.interdite"), oui = I18n.get("heraliz_carte.legende.libre");
        int ln = Mots.largeur(font, non), lo = Mots.largeur(font, oui), l = 7 + 12 + ln + 12 + 12 + lo + 7;
        int x = Math.max(gauche() + 4, Math.min(width - 104 - l, Math.round(ox) - l / 2)), y = height - 22;
        Pixels.cadre(x, y, x + l, y + 17);
        Pixels.rect(x + 7, y + 5, x + 15, y + 12, 0xFFE84A34);
        Pixels.rect(x + 8, y + 6, x + 14, y + 11, 0xFF4A2C26);
        mot(non, x + 19, y + 5, BLANC, -1, 0);
        int xo = x + 19 + ln + 12;
        Pixels.rect(xo, y + 5, xo + 8, y + 12, 0xFF120F0F);
        Pixels.rect(xo + 1, y + 6, xo + 7, y + 11, 0xFF7A9E42);
        mot(oui, xo + 12, y + 5, BLANC, -1, 0);
    }

    /** « Libre », « Ton clan », « Pris » (02/01). */
    private void legendeTerrains() {
        int l = 2;
        for (String s : TERRAIN_CLES) l += 24 + Mots.largeur(font, I18n.get(s));
        int x = Math.max(gauche() + 4, Math.min(width - 104 - l, Math.round(ox) - l / 2)), y = height - 22;
        Pixels.cadre(x, y, x + l, y + 17);
        for (int i = 0; i < TERRAIN_CLES.length; i++) {
            String s = I18n.get(TERRAIN_CLES[i]);
            Pixels.rect(x + 7, y + 5, x + 15, y + 12, TERRAIN[i][0]);
            Pixels.rect(x + 8, y + 6, x + 14, y + 11, 0xFF000000 | TERRAIN[i][1]);
            mot(s, x + 19, y + 5, BLANC, -1, 0);
            x += 24 + Mots.largeur(font, s);
        }
    }

    private static final String[] TERRAIN_CLES = {"heraliz_carte.terrain.libre", "heraliz_carte.terrain.clan", "heraliz_carte.terrain.pris"};

    /** Position sous la souris, et son carré de la grille quand elle est montrée. */
    private void coordonnees(int mx, int my) {
        double wx = mondeX(mx), wz = mondeZ(my);
        String t = "X " + (long) Math.floor(wx) + "  Z " + (long) Math.floor(wz);
        if (montre(Calque.GRILLE) && lim != null && dansCarte(wx, wz)) {
            t = colonne((int) Math.floor((wx - grilleX0()) / GRILLE)) + (int) (Math.floor((wz - grilleZ0()) / GRILLE) + 1) + "   " + t;
        }
        Pixels.cadre(width - MARGE - Mots.largeur(font, t) - 14, MARGE, width - MARGE, MARGE + 17);
        mot(t, width - MARGE - 7, MARGE + 5, BLANC, 1, 0);
    }

    /** Boutons + et −, puis l'échelle : la plus grande longueur ronde qui tient dans 48 pixels. */
    private void zoomEtEchelle(int mx, int my) {
        int x = width - 26, y = height - BAS_H - 6 - 2 * CASE;
        float[] facteurs = {1.5f, 1f / 1.5f};
        for (int i = 0; i < 2; i++) {
            int cy = y + i * CASE;
            Pixels.caseObjet(x, cy, true, mx >= x && mx < x + 20 && my >= cy && my < cy + 20);
            Pixels.signe(i == 0 ? Pixels.PLUS : Pixels.MOINS, x + 9, cy + 9, BLANC);
            float f = facteurs[i];
            cible(x, cy, x + 20, cy + 20, () -> {
                kCible = Mth.clamp(kCible * f, kMin(), K_MAX);
                borner();
            });
        }
        float m = ECHELLES[0];
        for (float q : ECHELLES) if (q * k <= 48) m = q;
        String t = m >= 1000 ? I18n.get("heraliz_carte.kilometres", Ui.nombre((long) (m / 1000))) : metres(m);
        int xt = width - MARGE - 7 - Mots.largeur(font, t), x1 = xt - 5, x0 = x1 - Math.round(m * k), yb = height - 12;
        Pixels.cadre(x0 - 7, height - 22, width - MARGE, height - 5);
        Pixels.rect(x0, yb, x1, yb + 1, BLANC);
        Pixels.rect(x0, yb - 3, x0 + 1, yb, BLANC);
        Pixels.rect(x1 - 1, yb - 3, x1, yb, BLANC);
        mot(t, xt, height - 17, BLANC, -1, 0);
    }

    // =================================================================== fiche d'un territoire
    private int ficheY() {
        return MARGE + 20;
    }

    private void fiche(int mx, int my) {
        Sources.Zone z = selection == null ? null : zone(selection);
        if (z == null) {
            ficheY1 = 0;
            return;
        }
        List<Object[]> l = new ArrayList<>();
        l.add(new Object[]{"heraliz_carte.panneau.proprietaire", z.libre() ? I18n.get("heraliz_carte.panneau.aucun") : z.proprioNom(), z.libre() ? BLANC : clair(z.proprioCouleur())});
        if (!z.libre()) l.add(new Object[]{"heraliz_carte.panneau.tenue_depuis", duree(z.tenueDepuisMs()), BLANC});
        if (z.protegeeMs() > 0) l.add(new Object[]{"heraliz_carte.panneau.protection", duree(z.protegeeMs()), BLEU});
        l.add(new Object[]{"heraliz_carte.panneau.bonus", I18n.get(z.libre() ? "heraliz_carte.panneau.bonus_capture" : "heraliz_carte.panneau.bonus_valeur", String.valueOf(z.bonusLoot())),
                z.libre() ? BLANC : VERT});
        l.add(new Object[]{"heraliz_carte.panneau.niveau", "T" + Math.max(1, z.valeur()), BLANC});
        if (z.monClan()) {
            boolean pret = z.ravitaillementMs() == 0;
            l.add(new Object[]{"heraliz_carte.panneau.ravitaillement", pret ? I18n.get("heraliz_carte.panneau.pret") : I18n.get("heraliz_carte.panneau.dans", duree(z.ravitaillementMs())),
                    pret ? VERT : BLANC});
        }
        l.add(new Object[]{"heraliz_carte.panneau.distance", metres(Math.hypot(z.x() + 0.5 - px, z.z() + 0.5 - pz)), BLANC});
        boolean capture = "CAPTURE".equals(z.etat()) && !z.capteurTag().isEmpty();
        int x = width - MARGE - FICHE_L, y = ficheY(), x1 = x + FICHE_L, xi = x + 8, xd = x1 - 9, h = 34 + (capture ? 24 : 0) + l.size() * 12 + 27;
        ficheY1 = y + h;
        Pixels.cadre(x, y, x1, ficheY1);
        // un clic dans la fiche ne traverse pas vers la carte
        cibles.add(new Cible(x, y, x1, ficheY1, () -> {
        }));
        int xt = banniereDe(z) != null ? xi + 18 : xi;
        mot(Mots.couper(font, z.nom(), xd - xt), xt, y + 8, BLANC, -1, 0);
        mot(libelleEtat(z), xt, y + 19, couleurEtat(z), -1, 0);
        int yy = y + 34;
        if (capture) {
            String pct = Math.round(z.progression() * 100) + " %";
            mot(pct, xd, yy, BLANC, 1, 0);
            mot(Mots.couper(font, I18n.get("heraliz_carte.panneau.prennent", z.capteurNom()), xd - xi - Mots.largeur(font, pct) - 6), xi, yy, clair(z.capteurCouleur()), -1, 0);
            // avancée : barre d'expérience de Minecraft, à la couleur du clan
            Pixels.rect(xi, yy + 11, xd, yy + 17, 0xFF120F0F);
            Pixels.rect(xi + 1, yy + 12, xi + 1 + Math.round((xd - xi - 2) * Mth.clamp(z.progression(), 0f, 1f)), yy + 16, 0xFF000000 | z.capteurCouleur());
            for (int q = xi + 8; q < xd - 2; q += 8) Pixels.rect(q, yy + 12, q + 1, yy + 16, 0x70000000);
            yy += 24;
        }
        for (Object[] o : l) {
            String v = (String) o[1];
            int lv = Math.min(Mots.largeur(font, v), (xd - xi) * 3 / 5);
            mot(Mots.couper(font, v, lv), xd, yy, (Integer) o[2], 1, 0);
            mot(Mots.couper(font, I18n.get((String) o[0]), xd - xi - lv - 6), xi, yy, GRIS, -1, 0);
            yy += 12;
        }
        // lancer le ravitaillement (territoire de son clan, prêt, permission) ou marquer pour son clan
        boolean ravitailler = z.monClan() && z.ravitaillementMs() == 0 && z.peutRavitailler();
        int by = yy + 2;
        boolean survol = mx >= xi - 1 && mx < xd + 1 && my >= by && my < by + 17;
        Pixels.bouton(xi - 1, by, xd + 1, by + 17, survol, ravitailler ? 0xFF9A7420 : 0xFF5C5957);
        mot(Mots.couper(font, I18n.get(ravitailler ? "heraliz_carte.panneau.lancer" : "heraliz_carte.panneau.marquer"), xd - xi - 6), (xi + xd) / 2, by + 5, BLANC, 0, 0);
        cible(xi - 1, by, xd + 1, by + 17, () -> {
            if (ravitailler) Sources.ravitailler(z.id());
            else marquer(PingType.ALLER, z.drapeau() ? z.drapeauX() : z.x(), z.drapeau() ? z.drapeauZ() : z.z());
        });
    }

    // =================================================================== menu « marquer ici »
    private void menuMarquer(GuiGraphics g, int mx, int my) {
        PingType[] types = PingType.values();
        String titre = I18n.get("heraliz_carte.menu.titre");
        int l = Mots.largeur(font, titre);
        for (PingType t : types) l = Math.max(l, Mots.largeur(font, I18n.get(t.cle())) + 14);
        int w = l + 15, h = 20 + types.length * LIGNE + 4, x = Mth.clamp(menuX, 4, Math.max(4, width - w - 4)), y = Mth.clamp(menuY, 4, Math.max(4, height - h - 4));
        Pixels.debut(g);
        Pixels.cadre(x, y, x + w, y + h);
        mot(titre, x + 7, y + 6, GRIS, -1, 0);
        // un clic dans le menu ne traverse pas ; seules ses cibles comptent tant qu'il est ouvert
        menuDebut = cibles.size();
        cibles.add(new Cible(x, y, x + w, y + h, () -> {
        }));
        for (int i = 0; i < types.length; i++) {
            PingType t = types[i];
            int ly = y + 18 + i * LIGNE;
            boolean survol = mx >= x + 3 && mx < x + w - 3 && my >= ly && my < ly + LIGNE;
            if (survol) Pixels.rect(x + 3, ly, x + w - 3, ly + LIGNE, 0x2AFFFFFF);
            Pixels.signe(Pixels.PING, x + 11, ly + 6, 0xFF000000 | t.couleur);
            mot(I18n.get(t.cle()), x + 21, ly + 3, BLANC, -1, 0);
            cible(x + 3, ly, x + w - 3, ly + LIGNE, () -> {
                marquer(t, menuMondeX, menuMondeZ);
                menu = false;
            });
        }
        Pixels.fin();
        ecrire(g);
    }

    /** Ping du clan sur un point de la carte (le serveur vérifie tout et choisit la hauteur). */
    private void marquer(PingType type, int x, int z) {
        if (minecraft.getConnection() != null) PingNet.versServeur(new Paquets.CarteC2S(type.id(), x, z));
    }

    // =================================================================== infobulle
    private final List<String> bulle = new ArrayList<>();
    private int bulleCouleur;

    private boolean vise(double x, double z, int mx, int my) {
        return Math.abs(sx(x) - mx) <= 6 && Math.abs(sy(z) - my) <= 6;
    }

    /** Première ligne (le nom, dans sa couleur), les autres en gris, puis la distance. */
    private void bulle(int couleur, double x, double z, String... lignes) {
        bulleCouleur = couleur;
        bulle.addAll(List.of(lignes));
        bulle.add(metres(Math.hypot(x - px, z - pz)));
    }

    private void infobulle(GuiGraphics g, int mx, int my, long maintenant) {
        bulle.clear();
        if (surPanneau(mx, my)) {
            // rangée de cases : le nom du calque sous la souris
            if (volet != Volet.CASES || mx < MARGE + 3 || mx >= MARGE + 23) return;
            int i = Math.floorDiv(my - MARGE - 14, CASE);
            if (i < 0 || i >= CALQUES.length) return;
            String n = compte(CALQUES[i]);
            bulleCouleur = montre(CALQUES[i]) ? BLANC : ETEINT;
            bulle.add(n.isEmpty() ? I18n.get(CALQUES[i].cle()) : I18n.get(CALQUES[i].cle()) + "  " + n);
        } else chercher(mx, my, maintenant);
        if (bulle.isEmpty()) return;
        int l = 0;
        for (String s : bulle) l = Math.max(l, Mots.largeur(font, s));
        int w = l + 14, h = bulle.size() * 11 + 9, x = mx + 10 + w > width - 2 ? mx - 8 - w : mx + 10, y = Mth.clamp(my - 6, 2, Math.max(2, height - h - 2));
        Pixels.debut(g);
        Pixels.cadre(x, y, x + w, y + h);
        Pixels.fin();
        for (int i = 0; i < bulle.size(); i++) mot(bulle.get(i), x + 7, y + 6 + i * 11, i == 0 ? bulleCouleur : GRIS, -1, 0);
        ecrire(g);
    }

    /** Ce que la souris désigne, du plus important au moins important. */
    private void chercher(int mx, int my, long maintenant) {
        if (montre(Calque.CLAN)) {
            for (int i = 0; i < PingsClient.n; i++) {
                PingsClient.Visuel v = PingsClient.PINGS[i];
                if (!vise(v.x, v.z, mx, my)) continue;
                bulle(clair(v.type.couleur), v.x, v.z, I18n.get(v.type.cle()), I18n.get("heraliz_carte.ping.de", v.nom));
                if (v.moi) bulle.add(I18n.get("heraliz_carte.ping.retirer"));
                return;
            }
        }
        if (baseIci != null && vise(baseIci.x() + 0.5, baseIci.z() + 0.5, mx, my)) {
            bulle(clair(couleurClan()), baseIci.x() + 0.5, baseIci.z() + 0.5, I18n.get("heraliz_carte.base"));
            return;
        }
        for (MarquesEvenement.Marque m : evenements) {
            if (!vise(m.x(), m.z(), mx, my)) continue;
            bulle(m.couleur(), m.x(), m.z(), I18n.get(m.titre()), I18n.get(m.aide()));
            return;
        }
        for (HelicoCarte.Marque h : helicos) {
            double hx = h.x(maintenant), hz = h.z(maintenant);
            if (!vise(hx, hz, mx, my)) continue;
            bulle(h.epave ? AMBRE : HELICO, hx, hz, I18n.get(h.epave ? "heraliz_carte.epave" : "heraliz_carte.helico"), I18n.get(h.epave ? "heraliz_carte.epave.aide" : "heraliz_carte.helico.aide"));
            return;
        }
        if (montre(Calque.CLAN)) {
            for (Sources.Allie a : allies) {
                if (!vise(a.x(), a.z(), mx, my)) continue;
                bulle(clair(couleurClan()), a.x(), a.z(), a.nom());
                return;
            }
        }
        if (montre(Calque.EXTRACTIONS)) {
            for (Sources.Extraction x : ouvertes) {
                if (!vise(x.x(), x.z(), mx, my)) continue;
                int s = x.secondesRestantes(heureDeJeu);
                bulle(VERT, x.x(), x.z(), I18n.get("heraliz_carte.extraction", x.nom()), s < 0 ? I18n.get("heraliz_carte.extraction.permanente") : I18n.get("heraliz_carte.extraction.ferme", duree(s * 1000L)),
                        I18n.get("heraliz_carte.extraction.tenir", String.valueOf(x.secondesATenir())));
                return;
            }
            for (CarteNet.Point q : fermees) {
                if (!vise(q.x() + 0.5, q.z() + 0.5, mx, my)) continue;
                bulle(VERT_ETEINT, q.x() + 0.5, q.z() + 0.5, I18n.get("heraliz_carte.extraction", q.nom()), I18n.get("heraliz_carte.extraction.fermee"));
                return;
            }
        }
        for (Lieu l : lieuxIci) {
            boolean vu = l.type() == Lieu.Type.RECYCLEUR ? montre(Calque.RECYCLEURS) : l.type() == Lieu.Type.GARE ? montre(Calque.GARES) : montre(Calque.LIEUX) && k >= LOIN && signeDe(l.type()) >= 0;
            if (!vu || !vise(l.x() + 0.5, l.z() + 0.5, mx, my)) continue;
            // repère posé tout seul (recycleur de la carte, 19/11) : ce qu'on y fait, sous son nom
            bulle(BLANC, l.x() + 0.5, l.z() + 0.5, nom(l), I18n.get(l.type().automatique() ? l.type().cle() + ".aide" : l.type().cle()));
            return;
        }
        if (montre(Calque.TERRITOIRES) && k >= LOIN) {
            for (Sources.Zone z : zones) {
                if (!z.drapeau() || !vise(z.drapeauX() + 0.5, z.drapeauZ() + 0.5, mx, my)) continue;
                bulle(clair(couleurZone(z)), z.drapeauX() + 0.5, z.drapeauZ() + 0.5, I18n.get("heraliz_carte.drapeau", z.nom()), z.libre() ? libelleEtat(z) : z.proprioNom());
                return;
            }
        }
        if (montre(Calque.CONSTRUCTION)) {
            float r = Math.max(4, demiTerrain());
            for (int i = 0; i + 2 < terrains.length; i += 3) {
                double x = terrains[i] + 0.5, z = terrains[i + 1] + 0.5;
                if (Math.abs(sx(x) - mx) > r || Math.abs(sy(z) - my) > r) continue;
                int e = Mth.clamp(terrains[i + 2], 0, 2);
                bulle(TERRAIN[e][0], x, z, I18n.get(TERRAIN_CLES[e] + ".nom"));
                if (e == 0) bulle.add(I18n.get("heraliz_carte.terrain.libre.aide"));
                return;
            }
        }
    }

    // =================================================================== souris, clavier
    private boolean surPanneau(double x, double y) {
        for (Cible c : cibles) if (c.dans(x, y)) return true;
        return x < gauche() && y >= MARGE && y < panneauY1;
    }

    @Override
    public boolean mouseClicked(double x, double y, int bouton) {
        if (menu) {
            for (int i = cibles.size() - 1; i >= Math.min(menuDebut, cibles.size()); i--) {
                if (cibles.get(i).dans(x, y)) {
                    cibles.get(i).action().run();
                    return true;
                }
            }
            menu = false;
            return true;
        }
        if (bouton == 0) {
            for (int i = cibles.size() - 1; i >= 0; i--) {
                if (cibles.get(i).dans(x, y)) {
                    cibles.get(i).action().run();
                    return true;
                }
            }
            if (surPanneau(x, y)) return true;
            glisse = true;
            aBouge = false;
            glisseX = x;
            glisseY = y;
            return true;
        }
        if (bouton == 1 && !surPanneau(x, y)) {
            // clic droit sur son propre ping : le retirer ; ailleurs (dans la carte) : menu « marquer ici »
            for (int i = 0; i < PingsClient.n && montre(Calque.CLAN); i++) {
                PingsClient.Visuel v = PingsClient.PINGS[i];
                if (v.moi && vise(v.x, v.z, (int) x, (int) y)) {
                    if (minecraft.getConnection() != null) PingNet.versServeur(new Paquets.AnnulerC2S(v.id));
                    SonsUi.clic(0.4f);
                    return true;
                }
            }
            if (!dansCarte(mondeX(x), mondeZ(y))) return true;
            menu = true;
            menuDebut = Integer.MAX_VALUE; // ses cibles arrivent à la prochaine image
            menuX = (int) x;
            menuY = (int) y;
            menuMondeX = (int) Math.floor(mondeX(x));
            menuMondeZ = (int) Math.floor(mondeZ(y));
            SonsUi.clic(0.35f);
            return true;
        }
        return super.mouseClicked(x, y, bouton);
    }

    @Override
    public boolean mouseDragged(double x, double y, int bouton, double dx, double dy) {
        if (glisse && bouton == 0) {
            if (Math.abs(x - glisseX) + Math.abs(y - glisseY) > 2) aBouge = true;
            cx -= dx / k;
            cz -= dy / k;
            cxCible = cx;
            czCible = cz;
            borner();
            cx = cxCible;
            cz = czCible;
            return true;
        }
        return super.mouseDragged(x, y, bouton, dx, dy);
    }

    @Override
    public boolean mouseReleased(double x, double y, int bouton) {
        if (glisse && bouton == 0) {
            glisse = false;
            if (!aBouge) choisirZone(x, y);
            return true;
        }
        return super.mouseReleased(x, y, bouton);
    }

    /** Clic sur la carte : la plus petite zone sous le curseur devient la sélection (rien dessous : plus de sélection). */
    private void choisirZone(double x, double y) {
        if (!montre(Calque.TERRITOIRES)) {
            selection = null;
            return;
        }
        double wx = mondeX(x), wz = mondeZ(y);
        Sources.Zone choix = null;
        for (Sources.Zone z : zones) {
            double d = Math.hypot(wx - (z.x() + 0.5), wz - (z.z() + 0.5));
            if (d <= z.rayon() && (choix == null || z.rayon() < choix.rayon())) choix = z;
        }
        selection = choix == null ? null : choix.id();
        if (choix != null) SonsUi.clic(0.4f);
    }

    @Override
    public boolean mouseScrolled(double x, double y, double delta) {
        if (volet == Volet.TERRITOIRES && x >= MARGE && x < gauche() && y >= listeY0 && y < listeY1) {
            defilement -= (int) Math.signum(delta);
            return true;
        }
        if (surPanneau(x, y)) return true;
        float nk = Mth.clamp(kCible * (float) Math.pow(1.25, delta), kMin(), K_MAX);
        // le point du monde sous le curseur reste sous le curseur (puis la vue est gardée dans la carte)
        double wx = cxCible + (x - ox) / kCible, wz = czCible + (y - oy) / kCible;
        kCible = nk;
        cxCible = wx - (x - ox) / nk;
        czCible = wz - (y - oy) / nk;
        borner();
        return true;
    }

    @Override
    public boolean keyPressed(int touche, int scancode, int modificateurs) {
        if (PartieClient.TOUCHE.matches(touche, scancode)) {
            onClose();
            return true;
        }
        if (touche == GLFW.GLFW_KEY_ESCAPE && menu) {
            menu = false;
            return true;
        }
        if (touche == GLFW.GLFW_KEY_SPACE) {
            centrer(px, pz);
            return true;
        }
        return super.keyPressed(touche, scancode, modificateurs);
    }

    // =================================================================== formats
    /** « 1 860 m » (espace de milliers en français). */
    private static String metres(double d) {
        return I18n.get("heraliz_carte.metres", Ui.nombre(Math.round(d)));
    }

    /** Durée courte : « 2 j 3 h », « 3 h 12 », « 7 min », « 45 s ». */
    static String duree(long ms) {
        long s = Math.max(0, ms / 1000), min = s / 60, h = min / 60, j = h / 24;
        if (j >= 1) return I18n.get("heraliz_carte.duree.j", String.valueOf(j), String.valueOf(h % 24));
        if (h >= 1) return I18n.get("heraliz_carte.duree.h", String.valueOf(h), String.format(Locale.ROOT, "%02d", min % 60));
        if (min >= 1) return I18n.get("heraliz_carte.duree.min", String.valueOf(min));
        return I18n.get("heraliz_carte.duree.s", String.valueOf(s));
    }
}
