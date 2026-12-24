package fr.heraliz.vehicules.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.noyau.AffichageConfig;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.ImageGardee;
import fr.heraliz.noyau.client.kit.Jauge;
import fr.heraliz.noyau.client.kit.Palette;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import fr.heraliz.noyau.client.kit.PoliceHud;
import fr.heraliz.noyau.client.kit.TexteHud;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.locale.Language;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.RegisterGuiOverlaysEvent;
import net.minecraftforge.client.event.RenderGuiOverlayEvent;
import net.minecraftforge.client.gui.overlay.ForgeGui;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.IEventBus;
import org.joml.Matrix4f;
import org.ywzj.vehicle.entity.vehicle.WheeledVehicle;
import org.ywzj.vehicle.vehicle.LocalVehiclePlayer;

/**
 * Tableau de bord des véhicules (24/12, demande du propriétaire : des interfaces propres, belles, fluides et simples), à la place de l'affichage de Limitless
 * Vehicle (boussole et noms en vert, barre fluo, « FUEL / POWER » en anglais). Une bande du même verre penché que les munitions, à la place exacte de la barre
 * d'objets, qui se cache à bord, donc sous les jauges de vie et de faim ({@link JaugesABord}) : essence à gauche, vitesse au milieu, état du véhicule à droite ;
 * dessous, son nom et ses places, une pastille chacune, la sienne cerclée. Un passager voit la même chose en plus petit et plus léger, sans les barres.
 * <ul>
 *   <li>Tout est blanc quand tout va bien. Essence : ambre sous 25 %, rouge sous 10 %. État : ambre sous 50 %, rouge sous 25 %, comme
 *   {@link BarreVieVehicules}. « Moteur coupé » ou « Réservoir vide » prend la place du nom.</li>
 *   <li>À pied : rien. À bord : une petite image posée à l'écran ({@link ImageGardee}), redessinée seulement quand un chiffre, une jauge ou une place change.</li>
 *   <li>Tout vient de ce que le serveur envoie déjà à ceux qui voient le véhicule : aucun message de plus.</li>
 *   <li>Seulement les véhicules à roues (les quatre du serveur). Les calques d'arme du moteur (viseur, munitions, lunette, radar) ne sont pas touchés : ils ne
 *   montrent rien, aucun de ces véhicules n'a d'arme. Retour à l'affichage d'origine : {@code tableau_vehicules} de heraliz_affichage-server.toml.</li>
 * </ul>
 */
final class TableauDeBord {
    /** Calque d'origine : boussole, équipage, nom, vie, essence et force du moteur. */
    private static final ResourceLocation ORIGINE = new ResourceLocation("ywzj_vehicle", "vehicle");
    /** Bande du conducteur (la place exacte de la barre d'objets), puis du passager : largeur, hauteur, marge ; jauges ; opacité pour un passager. */
    private static final float L = 196f, H = 21f, MARGE = 8f, L_PASSAGER = 130f, H_PASSAGER = 19f, MARGE_PASSAGER = 6f;
    private static final float JAUGE = 55f, JAUGE_H = 2f, OPACITE_PASSAGER = 0.86f;
    /** Inclinaison des cases de la barre d'objets, des munitions et de l'usure ; ce que le verre penché dépasse de chaque côté. */
    private static final float PENTE = Formes.pente(12f), DEBORD = 3f;
    /** Écart avec le bas de l'écran (sous les jauges de vie et de faim), ou avec la barre d'objets quand elle est là ; place gardée à droite aux munitions
     *  (HudMunitions) sur un petit écran. */
    private static final float BAS = 2.5f, BAS_BARRE = 26f, MUNITIONS = 105f;
    /** Place d'un chiffre de la vitesse, en part de sa police : la même pour tous, le nombre ne tremble pas quand il change. */
    private static final float CASE = 0.64f;
    /** Pastilles des places : rayon, écart d'une à l'autre. */
    private static final float PASTILLE = 1.55f, PAS = 5.2f;
    private static final int PLACES_MAX = 8;
    /** Blocs par tick -> km/h, comme le moteur et {@code SortieVitesse}. */
    private static final float KMH = 72f;
    /** Ticks moteur éteint avant de le dire : il ne se rallume qu'un instant après la montée du conducteur. */
    private static final int COUPE_TICKS = 6;
    private static final int RIEN = 0, MOTEUR_COUPE = 1, RESERVOIR_VIDE = 2;

    /** Faux : l'affichage d'origine (HeraliZ Capture compare les deux). */
    static boolean actif = true;

    private static final ImageGardee IMAGE = new ImageGardee(L + 2f * DEBORD, H, TableauDeBord::dessiner);
    private static final Anim.Fondu FONDU = new Anim.Fondu();
    private static final Anim.Horloge HORLOGE = new Anim.Horloge();
    private static final TexteHud NOM = new TexteHud(PoliceHud.BANDEAU_TEXTE), UNITE = new TexteHud(PoliceHud.BANDEAU_TEXTE), ALERTE = new TexteHud(PoliceHud.BANDEAU_TITRE);
    private static final TexteHud ESSENCE = new TexteHud(PoliceHud.MINI_GRAS), ETAT = new TexteHud(PoliceHud.MINI_GRAS);
    private static final TexteHud[] GRANDS = new TexteHud[10], PETITS = new TexteHud[10];

    /** Dernière lecture du véhicule, une par tick : km/h, parts de 0 à 1. */
    private static int vehicule = -1, tick, eteint;
    private static Language langue;
    private static float vitesseLue, essenceLue, etatLu;
    /** Les mêmes, qui rejoignent en douceur la dernière lecture. */
    private static float vitesseVue, essenceVue, etatVu;
    /** Ce que montre l'image : essence et état en pour cent, jauges en points de l'écran, places (une pastille par bit). */
    private static int vitesse, essence, etat, jaugeEssence, jaugeEtat, places, prises, moi, alerte;

    private TableauDeBord() {
    }

    static void init(IEventBus busMod) {
        busMod.addListener((RegisterGuiOverlaysEvent e) -> e.registerBelow(VanillaGuiOverlay.CHAT_PANEL.id(), "tableau_de_bord", TableauDeBord::rendre));
        MinecraftForge.EVENT_BUS.addListener(TableauDeBord::masquerOrigine);
        MinecraftForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingOut e) -> {
            FONDU.couper();
            vehicule = -1;
        });
    }

    private static boolean permis() {
        return actif && AffichageConfig.tableauVehicules;
    }

    private static void masquerOrigine(RenderGuiOverlayEvent.Pre e) {
        if (LocalVehiclePlayer.instance.vehicle instanceof WheeledVehicle && permis() && ORIGINE.equals(e.getOverlay().id())) e.setCanceled(true);
    }

    private static void rendre(ForgeGui gui, GuiGraphics g, float partiel, int largeur, int hauteur) {
        Minecraft mc = gui.getMinecraft();
        LocalPlayer p = mc.player;
        WheeledVehicle v = p != null && permis() && p.getVehicle() instanceof WheeledVehicle w ? w : null;
        if (v == null && !FONDU.visible()) return;
        if (v != null) {
            if (p.tickCount != tick || v.getId() != vehicule) lire(p, v);
            suivre(HORLOGE.dt(), mc.getWindow().getGuiScale());
        }
        float a = FONDU.maj(v != null);
        if (mc.options.hideGui || mc.options.renderDebug) return;
        boolean conducteur = moi == 0;
        float l = conducteur ? L : L_PASSAGER, h = conducteur ? H : H_PASSAGER;
        // la barre d'objets n'est là qu'en vue extérieure de Minecraft (créatif) : le moteur la cache à bord
        float bas = mc.options.getCameraType().isFirstPerson() ? BAS : BAS_BARRE;
        IMAGE.poser(g, Formes.caler(Math.min((largeur - l) / 2f, largeur - MUNITIONS - l) - DEBORD), Formes.caler(hauteur - bas - h + 3f * (1f - a)), conducteur ? a : a * OPACITE_PASSAGER);
    }

    private static void lire(LocalPlayer p, WheeledVehicle v) {
        tick = p.tickCount;
        float vie = v.getMaxHealth(), reservoir = v.energyInfo.energyCapacity;
        vitesseLue = Math.abs(v.getForwardSpeed()) * KMH;
        essenceLue = reservoir > 0f ? Anim.borner(v.getEnergy() / reservoir) : 0f;
        etatLu = vie > 0f ? Anim.borner(v.getHealth() / vie) : 1f;
        eteint = v.isEngineOn() ? 0 : eteint + 1;
        int n = Math.min(v.seats.size(), PLACES_MAX), occupees = 0, mienne = -1;
        for (int i = 0; i < n; i++) {
            int qui = v.seats.get(i).passengerId;
            if (qui == -1) continue;
            occupees |= 1 << i;
            if (qui == p.getId()) mienne = i;
        }
        int dire = essenceLue <= 0f ? RESERVOIR_VIDE : eteint > COUPE_TICKS ? MOTEUR_COUPE : RIEN;
        if (n != places || occupees != prises || mienne != moi || dire != alerte) {
            if ((mienne == 0) != (moi == 0)) FONDU.couper();   // du volant à une place de passager, ou l'inverse : l'autre bande arrive en fondu
            places = n;
            prises = occupees;
            moi = mienne;
            alerte = dire;
            IMAGE.refaire();
        }
        Language l = Language.getInstance();   // une autre à chaque rechargement des ressources, donc aussi quand le joueur change de langue
        if (v.getId() == vehicule && l == langue) return;
        vehicule = v.getId();
        langue = l;
        NOM.texte(v.getDisplayName().getString());
        vitesseVue = vitesseLue;
        essenceVue = essenceLue;
        etatVu = etatLu;
        IMAGE.refaire();
    }

    /** Une image : les valeurs avancent en douceur ; le dessin n'est refait que si l'une d'elles change à l'écran. */
    private static void suivre(float dt, double echelle) {
        vitesseVue = vers(vitesseVue, vitesseLue, dt, 14f, 0.05f);
        essenceVue = vers(essenceVue, essenceLue, dt, 6f, 0.001f);
        etatVu = vers(etatVu, etatLu, dt, 8f, 0.001f);
        // pas d'aller-retour entre deux nombres quand la vitesse est juste entre les deux
        int v = Math.abs(vitesseVue - vitesse) < 0.6f ? vitesse : Math.round(vitesseVue);
        int e = pourCent(essenceVue), t = pourCent(etatVu);
        int je = (int) Math.round(essenceVue * JAUGE * echelle), jt = (int) Math.round(etatVu * JAUGE * echelle);
        if (v == vitesse && e == essence && t == etat && je == jaugeEssence && jt == jaugeEtat) return;
        vitesse = v;
        essence = e;
        etat = t;
        jaugeEssence = je;
        jaugeEtat = jt;
        IMAGE.refaire();
    }

    private static float vers(float vue, float lue, float dt, float rapidite, float pres) {
        float r = Anim.lisser(vue, lue, dt, rapidite);
        return Math.abs(r - lue) < pres ? lue : r;
    }

    /** « 0 % » seulement quand il ne reste rien. */
    private static int pourCent(float part) {
        return part <= 0f ? 0 : Math.max(1, Math.round(part * 100f));
    }

    // ------------------------------------------------------------------ dessin, depuis le coin de la bande
    private static void dessiner(GuiGraphics g) {
        boolean conducteur = moi == 0;
        float l = conducteur ? L : L_PASSAGER, h = conducteur ? H : H_PASSAGER, marge = conducteur ? MARGE : MARGE_PASSAGER;
        float haut = conducteur ? 5.6f : 6f, bas = conducteur ? 16.1f : 13.4f, milieu = l / 2f;
        int ce = couleur(essence, 10, 25), ct = couleur(etat, 25, 50);

        g.pose().translate(DEBORD, 0f, 0f);
        Matrix4f m = g.pose().last().pose();
        VertexConsumer vc = Formes.tampon(g);
        Formes.verrePenche(vc, m, 0f, 0f, l, h, PENTE, Palette.VERRE_ALPHA, 1f);
        Pictogrammes.centrer(vc, m, Pictogrammes.ESSENCE, marge + 2.8f, haut, 7f, ce == Palette.TEXTE ? opaque(Palette.ATTENUE) : lettres(ce));
        Pictogrammes.centrer(vc, m, Pictogrammes.CLE_PLATE, l - marge - 3.15f, haut, 7f, ct == Palette.TEXTE ? opaque(Palette.ATTENUE) : lettres(ct));
        places(vc, m, l - marge, bas);
        g.flush();
        if (conducteur) {
            float points = JAUGE / Formes.pixel();
            Jauge.tracer(g, marge, 9.8f, JAUGE, JAUGE_H, jaugeEssence / points, ce);
            Jauge.tracer(g, l - marge - JAUGE, 9.8f, JAUGE, JAUGE_H, jaugeEtat / points, ct);
        }

        ESSENCE.texte(essence + " %");
        ETAT.texte(etat + " %");
        UNITE.texte(langue.getOrDefault("heraliz_vehicules.bord.kmh"));
        int gris = opaque(Palette.ATTENUE), chiffres = alerte != RIEN && vitesse == 0 ? gris : opaque(Palette.TEXTE);
        // sous l'essence : le nom, ou ce qui empêche de rouler
        if (alerte == RIEN) {
            NOM.ajouter(g, marge, bas, gris, TexteHud.GAUCHE, true);
        } else {
            ALERTE.texte(langue.getOrDefault(alerte == RESERVOIR_VIDE ? "heraliz_vehicules.bord.reservoir_vide" : "heraliz_vehicules.bord.moteur_coupe"));
            ALERTE.ajouter(g, marge, bas, lettres(alerte == RESERVOIR_VIDE ? Palette.DANGER : Palette.ALERTE), TexteHud.GAUCHE, true);
        }
        if (conducteur) {
            ESSENCE.ajouter(g, marge + JAUGE, haut, lettres(ce), TexteHud.DROITE, true);
            ETAT.ajouter(g, l - marge - JAUGE, haut, lettres(ct), TexteHud.GAUCHE, true);
            compteur(g, GRANDS, PoliceHud.VITESSE, 2, 2.6f, milieu, h / 2f, chiffres, gris);
        } else {
            ESSENCE.ajouter(g, marge + 8.2f, haut, lettres(ce), TexteHud.GAUCHE, true);
            ETAT.ajouter(g, l - marge - 8.2f, haut, lettres(ct), TexteHud.DROITE, true);
            compteur(g, PETITS, PoliceHud.TEXTE_GRAS, 1, 2f, milieu, haut, chiffres, gris);
        }
        g.flush();
    }

    /**
     * La vitesse et « km/h », centrées ensemble en (milieu, y) : chaque chiffre au milieu de sa case, la place d'au moins {@code cases} chiffres gardée
     * (rien ne bouge de 9 à 10 km/h).
     */
    private static void compteur(GuiGraphics g, TexteHud[] chiffres, PoliceHud police, int cases, float ecart, float milieu, float y, int argb, int gris) {
        String s = Integer.toString(vitesse);
        float c = CASE * police.em, ligne = y + police.cap / 2f, fin = milieu + (Math.max(cases, s.length()) * c - ecart - UNITE.largeur()) / 2f;
        for (int i = 0; i < s.length(); i++) {
            int n = s.charAt(i) - '0';
            if (chiffres[n] == null) chiffres[n] = new TexteHud(police).texte(Integer.toString(n));
            chiffres[n].ajouterSurBase(g, fin - (s.length() - i - 0.5f) * c, ligne, argb, TexteHud.CENTRE, true);
        }
        UNITE.ajouterSurBase(g, fin + ecart, ligne, gris, TexteHud.GAUCHE, true);
    }

    /** Une pastille par place, la dernière contre {@code droite} : cercle vide, pleine si elle est prise, cerclée si c'est la mienne. Rien pour une seule place. */
    private static void places(VertexConsumer vc, Matrix4f m, float droite, float y) {
        if (places < 2) return;
        float px = Formes.pixel();
        for (int i = 0; i < places; i++) {
            float x = droite - 2.6f - (places - 1 - i) * PAS;
            if (i == moi) {
                Formes.disque(vc, m, x, y, PASTILLE, 0xFFFFFFFF, px);
                Formes.arc(vc, m, x, y, PASTILLE + 0.85f, PASTILLE + 1.3f, 0f, 1f, 0xE6FFFFFF, px);
            } else if ((prises >> i & 1) != 0) {
                Formes.disque(vc, m, x, y, PASTILLE, opaque(Palette.ATTENUE), px);
            } else {
                Formes.arc(vc, m, x, y, PASTILLE - 0.45f, PASTILLE, 0f, 1f, 0x5CFFFFFF, px);
            }
        }
    }

    private static int couleur(int pourCent, int rouge, int ambre) {
        return pourCent < rouge ? Palette.DANGER : pourCent < ambre ? Palette.ALERTE : Palette.TEXTE;
    }

    /** Le rouge du logo, éclairci : sombre, il se lit mal en petit. */
    private static int lettres(int rgb) {
        return opaque(rgb == Palette.DANGER ? Palette.clair(rgb, 0.28f) : rgb);
    }

    private static int opaque(int rgb) {
        return Palette.argb(rgb, 255);
    }
}
