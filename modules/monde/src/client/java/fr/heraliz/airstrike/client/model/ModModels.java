package fr.heraliz.airstrike.client.model;

import fr.heraliz.airstrike.AirstrikeMod;
import fr.heraliz.airstrike.client.gpu.Aeronef;
import fr.heraliz.airstrike.client.gpu.Maille;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.TextureManager;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimplePreparableReloadListener;
import net.minecraft.util.profiling.ProfilerFiller;

import java.util.Set;

/**
 * Generated models, read with the resource packs. 23/12 : lus en arrière-plan pendant l'écran de chargement
 * ({@link Chargement}) ; ils l'étaient au premier dessin, sur le fil d'affichage : l'image se figeait une demi-seconde à une
 * seconde et demie à l'arrivée de l'hélicoptère, puis encore à sa chute (épave). La lecture au premier dessin reste en
 * secours.
 * <p>26/12 : chaque modèle a aussi sa {@link Maille} (tampons de la carte graphique), faite au premier besoin, et les appareils une version
 * lointaine de quatre à cinq fois moins de faces. Modèles écrits par {@code modules/monde/outils/aeronefs/} (l'ancienne caisse et les
 * jumelles : {@code modules/monde/outils/modele/}).</p>
 */
public final class ModModels {
    public static final int JET = 0, CARGO = 1, MUNITIONS = 2, CAISSE = 3, JUMELLES = 4, HELICO = 5, EPAVE = 6, JET_LOIN = 7, CARGO_LOIN = 8, HELICO_LOIN = 9, EPAVE_LOIN = 10, DEBRIS = 11;
    private static final String[] NOMS = {"attack_jet", "cargo_plane", "ordnance", "supply_crate", "designator", "helicopter", "helicopter_wreck",
            "attack_jet_loin", "cargo_plane_loin", "helicopter_loin", "helicopter_wreck_loin", "helicopter_debris"};
    /** Pièces qui bougent dans un modèle (les autres sont réunies en un seul tampon par partie). */
    private static final Set<String> MOBILES = Set.of("rotor/pales", "tail_rotor/pales", "gun_l/barrels", "gun_r/barrels",
            "body/fan_r", "body/fan_l", "body/aileron_r", "body/aileron_l", "body/elevator", "body/rudder_r", "body/rudder_l", "body/ramp");

    /** Modèle de près de chaque version lointaine. */
    private static final int[] PRES = {JET, CARGO, HELICO, EPAVE};

    private static final GeoModel[] MODELES = new GeoModel[NOMS.length];
    private static final Maille[] MAILLES = new Maille[NOMS.length];

    private ModModels() {
    }

    public static ResourceLocation geo(String name) {
        return new ResourceLocation(AirstrikeMod.MODID, "geo/" + name + ".geo");
    }

    public static ResourceLocation texture(String name) {
        return new ResourceLocation(AirstrikeMod.MODID, "textures/entity/" + name + ".png");
    }

    public static GeoModel modele(int i) {
        GeoModel m = MODELES[i];
        if (m == null) MODELES[i] = m = GeoLoader.load(geo(NOMS[i]));
        return m;
    }

    /** Le modèle dans la carte graphique (fil d'affichage) ; fait au premier appel. Pas de version lointaine : celle de près. */
    public static Maille maille(int i) {
        if (i >= JET_LOIN && i <= EPAVE_LOIN && MODELES[i] == null) i = PRES[i - JET_LOIN];
        Maille m = MAILLES[i];
        if (m == null) MAILLES[i] = m = Maille.de(modele(i), MOBILES);
        return m;
    }

    public static GeoModel jet() {
        return modele(JET);
    }

    public static GeoModel cargo() {
        return modele(CARGO);
    }

    public static GeoModel ordnance() {
        return modele(MUNITIONS);
    }

    public static GeoModel designator() {
        return modele(JUMELLES);
    }

    public static GeoModel crate() {
        return modele(CAISSE);
    }

    /** Hélicoptère de l'événement (25/10 ; hélicoptère de combat depuis le 26/12). */
    public static GeoModel helicopter() {
        return modele(HELICO);
    }

    /** Épave de l'hélicoptère (même appareil, brûlé). */
    public static GeoModel helicopterWreck() {
        return modele(EPAVE);
    }

    /**
     * Images de l'hélicoptère et de son épave (une trentaine de millisecondes chacune à décoder) lues en arrière-plan dès qu'un
     * hélicoptère est connu : on l'entend avant de le voir. Fil du jeu ; rien si elles sont déjà là.
     */
    public static void prechaufferHelicoptere() {
        prechauffer("helicopter");
        prechauffer("helicopter_wreck");
        prechauffer("ordnance");
    }

    /** Image de l'avion d'une frappe, lue en arrière-plan : la frappe est annoncée bien avant son passage. */
    public static void prechaufferAvion(boolean cargo) {
        prechauffer(cargo ? "cargo_plane" : "attack_jet");
        prechauffer("ordnance");
    }

    private static void prechauffer(String nom) {
        TextureManager textures = Minecraft.getInstance().getTextureManager();
        ResourceLocation t = texture(nom);
        textures.preload(t, Util.backgroundExecutor()).thenRun(() -> Minecraft.getInstance().execute(() -> Aeronef.oublier(t)));
    }

    /** Lit les modèles à chaque chargement des ressources : lecture en arrière-plan, mise en service sur le fil du jeu. */
    public static final class Chargement extends SimplePreparableReloadListener<GeoModel[]> {
        @Override
        protected GeoModel[] prepare(ResourceManager ressources, ProfilerFiller profil) {
            GeoModel[] lus = new GeoModel[NOMS.length];
            for (int i = 0; i < NOMS.length; i++) {
                if (i >= JET_LOIN && ressources.getResource(geo(NOMS[i])).isEmpty()) continue;
                try {
                    lus[i] = GeoLoader.load(ressources, geo(NOMS[i]));
                } catch (RuntimeException e) {
                    AirstrikeMod.LOGGER.warn("Modèle {} illisible, relu au premier dessin", NOMS[i], e);
                }
            }
            return lus;
        }

        @Override
        protected void apply(GeoModel[] lus, ResourceManager ressources, ProfilerFiller profil) {
            System.arraycopy(lus, 0, MODELES, 0, lus.length);
            for (int i = 0; i < MAILLES.length; i++) {
                if (MAILLES[i] != null) MAILLES[i].fermer();
                MAILLES[i] = null;
            }
        }
    }
}
