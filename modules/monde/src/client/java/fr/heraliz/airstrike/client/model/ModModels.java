package fr.heraliz.airstrike.client.model;

import fr.heraliz.airstrike.AirstrikeMod;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.TextureManager;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimplePreparableReloadListener;
import net.minecraft.util.profiling.ProfilerFiller;

/**
 * Generated models, read with the resource packs. 23/12 : lus en arrière-plan pendant l'écran de chargement
 * ({@link Chargement}) ; ils l'étaient au premier dessin, sur le fil d'affichage : l'image se figeait une demi-seconde à une
 * seconde et demie à l'arrivée de l'hélicoptère, puis encore à sa chute (épave). La lecture au premier dessin reste en
 * secours.
 */
public final class ModModels {
    private static GeoModel jet, cargo, ordnance, crate, designator, helicopter, helicopterWreck;

    private ModModels() {
    }

    public static ResourceLocation geo(String name) {
        return new ResourceLocation(AirstrikeMod.MODID, "geo/" + name + ".geo");
    }

    public static ResourceLocation texture(String name) {
        return new ResourceLocation(AirstrikeMod.MODID, "textures/entity/" + name + ".png");
    }

    public static GeoModel jet() {
        if (jet == null) jet = GeoLoader.load(geo("attack_jet"));
        return jet;
    }

    public static GeoModel cargo() {
        if (cargo == null) cargo = GeoLoader.load(geo("cargo_plane"));
        return cargo;
    }

    public static GeoModel ordnance() {
        if (ordnance == null) ordnance = GeoLoader.load(geo("ordnance"));
        return ordnance;
    }

    public static GeoModel designator() {
        if (designator == null) designator = GeoLoader.load(geo("designator"));
        return designator;
    }

    public static GeoModel crate() {
        if (crate == null) crate = GeoLoader.load(geo("supply_crate"));
        return crate;
    }

    /**
     * Hélicoptère de l'événement (25/10). Tant que le fichier n'est pas livré, le chargeur rend un modèle vide (une seule
     * ligne au journal par rechargement des ressources) : le rendu ne dessine rien.
     */
    public static GeoModel helicopter() {
        if (helicopter == null) helicopter = GeoLoader.load(geo("helicopter"));
        return helicopter;
    }

    /** Épave de l'hélicoptère (même origine que l'hélicoptère). */
    public static GeoModel helicopterWreck() {
        if (helicopterWreck == null) helicopterWreck = GeoLoader.load(geo("helicopter_wreck"));
        return helicopterWreck;
    }

    /**
     * Images de l'hélicoptère et de son épave (36 à 41 ms chacune à décoder) lues en arrière-plan dès qu'un hélicoptère est
     * connu : on l'entend avant de le voir. Fil du jeu ; rien si elles sont déjà là.
     */
    public static void prechaufferHelicoptere() {
        TextureManager textures = Minecraft.getInstance().getTextureManager();
        textures.preload(texture("helicopter"), Util.backgroundExecutor());
        textures.preload(texture("helicopter_wreck"), Util.backgroundExecutor());
    }

    /** Lit les modèles à chaque chargement des ressources : lecture en arrière-plan, mise en service sur le fil du jeu. */
    public static final class Chargement extends SimplePreparableReloadListener<GeoModel[]> {
        private static final String[] NOMS = {"attack_jet", "cargo_plane", "ordnance", "supply_crate", "designator", "helicopter",
                "helicopter_wreck"};

        @Override
        protected GeoModel[] prepare(ResourceManager ressources, ProfilerFiller profil) {
            GeoModel[] lus = new GeoModel[NOMS.length];
            for (int i = 0; i < NOMS.length; i++) {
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
            jet = lus[0];
            cargo = lus[1];
            ordnance = lus[2];
            crate = lus[3];
            designator = lus[4];
            helicopter = lus[5];
            helicopterWreck = lus[6];
        }
    }
}
