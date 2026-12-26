package fr.heraliz.capture.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.BlockModelShaper;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.client.ChunkRenderTypeSet;
import net.minecraftforge.client.event.ModelEvent;
import net.minecraftforge.client.model.BakedModelWrapper;
import net.minecraftforge.client.model.data.ModelData;
import net.minecraftforge.eventbus.api.IEventBus;
import org.embeddedt.embeddium.model.UnwrappableBakedModel;

/**
 * Étape « cacher » (24/12) : {@code {"cacher": ["feuilles", "meubles"]}} ne dessine plus ces choses ; liste vide : tout revient. Avec « mesurer », dit ce que
 * chacune coûte au même endroit, dans la même partie. « meubles » (conteneurs compris), « arbres » et « plantes » : familles des versions légères du
 * noyau ; « pentes » : le terrain lointain retrouve ses vraies marches ; « feuilles » : feuilles en blocs ; « couches » : sols en pente douce ;
 * « blocs » : tout le reste (hors eau) ; « zones » : effets des zones froides, irradiées ou gazées chez le joueur (brouillard, voile, particules),
 * jusqu'au prochain envoi du serveur ; « ordre » : ciel dessiné avant le terrain et routes lisses après, comme avant le 24/12 (même image, plus de points
 * peints pour rien) ; « interface » : la vignette toujours dessinée et la page vide d'ApricityUI ouverte, comme avant le 24/12 (même image là aussi) ;
 * « contours » : l'image des contours d'entités recopiée à chaque image, même vide (même image) ; « foule » : tenues, corps, noms et ombres envoyés joueur
 * par joueur à la carte graphique, comme avant le 24/12 (même image) ; « tri » : entités dessinées dans le désordre, comme avant (même image) ; « ecriture » :
 * armures placées cube par cube, comme avant (même image) ; « dos » : leurs faces cachées envoyées quand même (même image) ; « loin » : toutes les
 * « tous_entiers » : dans une foule, tenues entières jusqu'à 24 blocs, comme avant ; « un_palier »,
 * « deux_paliers » : les tenues des joueurs les plus proches partent d'abord ; « tableau » : à bord d'un véhicule, l'affichage d'origine de son mod
 * au lieu de notre tableau de bord ; « jauges » : vie et faim cachées à bord, comme avant ; « pleines » : faces sans trou des arbres et des meubles laissées avec
 * les images trouées, comme avant le 26/12 (même image ; seulement avec « cacher », qui refait la carte) ;
 * « tri_corps » : faces de chaque corps triées à chaque image, comme avant le 26/12 ; « caches » : morceaux de carte cachés derrière
 * des murs envoyés quand même, comme avant le 26/12 (même image ; seulement après l'étape « caches_allumes »).
 * « train » : la rame n'est plus dessinée (la voie reste) ; « epave », « feux » : l'épave du refuge, ses trois feux.
 * « convoi », « soldats », « armes_soldats », « vitres_convoi » (vitres pleines, sans habitacle) : morceaux d'un convoi militaire plus dessinés ; « ordre_convoi » : ses
 * véhicules dessinés après les entités au lieu d'avant le terrain (même image).
 */
final class Cacher {
    private Cacher() {}

    private static final Set<String> FAMILLES = Set.of("meubles", "arbres", "plantes", "pentes");
    private static volatile Set<String> cachees = Set.of();

    static void brancher(IEventBus bus) {
        bus.addListener(Cacher::remplacer);
    }

    /** Commandes à envoyer au noyau pour ses familles ; le reste est caché ici. */
    static void appliquer(Minecraft mc, JsonArray l) {
        List<String> ici = new ArrayList<>(), noyau = new ArrayList<>();
        for (JsonElement e : l) (FAMILLES.contains(e.getAsString()) ? noyau : ici).add(e.getAsString());
        cachees = Set.copyOf(ici);
        zones(ici.contains("zones"));
        bascules(ici);
        try {
            Class.forName("fr.heraliz.noyau.client.leger.Legers").getMethod("cacher", List.class).invoke(null, noyau);
        } catch (ReflectiveOperationException | LinkageError ex) {
            if (!noyau.isEmpty()) throw new IllegalStateException("noyau sans versions légères", ex);
        }
        mc.levelRenderer.allChanged();
    }

    /** Ceux qui changent tout de suite, sans refaire de morceau de carte (étape « basculer » et {@link Comparer}). */
    static void bascules(List<String> noms) {
        ordre("fr.heralisz.utils.ambiance.Ciel", "apresTerrain", !noms.contains("ordre"));
        ordre("fr.heralisz.utils.routes.RoutesRendu", "avantTerrain", !noms.contains("ordre"));
        ordre("fr.heralisz.utils.train.RameRendu", "avantTerrain", !noms.contains("ordre"));
        ordre("fr.heralisz.utils.train.RameRendu", "visible", !noms.contains("train"));
        ordre("fr.heralisz.utils.train.PlateauRendu", "epaveVisible", !noms.contains("epave"));
        ordre("fr.heralisz.utils.cine.Cinematique", "feuxVisibles", !noms.contains("feux"));
        ordre("fr.heraliz.evenements.client.ConvoiRendu", "visible", !noms.contains("convoi"));
        ordre("fr.heraliz.evenements.client.ConvoiRendu", "transparentes", !noms.contains("vitres_convoi"));
        ordre("fr.heraliz.evenements.client.RenduSoldat", "visible", !noms.contains("soldats"));
        ordre("fr.heraliz.evenements.client.RenduSoldat", "armes", !noms.contains("armes_soldats"));
        ordre("fr.heraliz.evenements.client.ConvoiRendu", "avantTerrain", !noms.contains("ordre") && !noms.contains("ordre_convoi"));
        ordre("fr.heraliz.interfaces.client.VignetteUtile", "active", !noms.contains("interface"));
        ordre("fr.heralisz.utils.ambiance.FacesPleines", "actif", !noms.contains("pleines"));
        if (caches != null) ordre("fr.heralisz.utils.ambiance.Caches", "actif", caches && !noms.contains("caches"));
        ordre("com.caracrea.client.DetailLayer", "sansTri", !noms.contains("tri_corps"));
        ordre("fr.heraliz.noyau.client.ContoursUtiles", "actifs", !noms.contains("contours"));
        ordre("fr.heraliz.noyau.client.EnvoisGroupes", "actifs", !noms.contains("foule"));
        ordre("fr.heraliz.armory.client.SetArmorLayer", "seule", !noms.contains("foule"));
        ordre("fr.heraliz.noyau.client.EntitesTriees", "actives", !noms.contains("tri"));
        ordre("fr.heraliz.armory.client.MeshArmorModel", "directe", !noms.contains("ecriture"));
        ordre("fr.heraliz.armory.client.MeshArmorModel", "triees", !noms.contains("dos"));
        ordre("fr.heraliz.armory.client.Lod", "selonFoule", !noms.contains("tous_entiers"));
        tenuesDeLoin(noms.contains("loin"));
        ordre("fr.heraliz.vehicules.client.TableauDeBord", "actif", !noms.contains("tableau"));
        ordre("fr.heraliz.vehicules.client.JaugesABord", "actives", !noms.contains("jauges"));
        paliers(noms.contains("un_palier") ? new int[]{7} : noms.contains("deux_paliers") ? new int[]{6, 20} : new int[0]);
        pageVide(noms.contains("interface"));
    }

    /** Murs qui cachent, allumés par l'étape « caches_allumes » quel que soit le réglage du serveur ; null : ce réglage n'est pas touché. */
    static Boolean caches;

    /** Départs avant la fin des entités ({@code EnvoisGroupes.paliers}). */
    private static void paliers(int[] p) {
        try {
            Class.forName("fr.heraliz.noyau.client.EnvoisGroupes").getField("paliers").set(null, p);
        } catch (ReflectiveOperationException | LinkageError ex) {
            if (p.length > 0) throw new IllegalStateException("paliers", ex);
        }
    }

    private static boolean deLoin;

    /** Toutes les tenues dans leur version lointaine, même de près (elle ne sert d'habitude qu'au-delà de 24 blocs). */
    private static void tenuesDeLoin(boolean oui) {
        if (oui == deLoin) return;
        deLoin = oui;
        try {
            Field f = Class.forName("fr.heraliz.armory.client.Lod").getDeclaredField("tenueSqr");
            f.setAccessible(true);
            f.setDouble(null, oui ? 0 : 24 * 24);
        } catch (ReflectiveOperationException | LinkageError ex) {
            throw new IllegalStateException("distance des tenues", ex);
        }
    }

    private static boolean pageOuverte;

    /** La page vide qu'ApricityUI gardait ouverte : rouverte pour mesurer, le module monde ne la retire plus. */
    private static void pageVide(boolean ouvrir) {
        if (ouvrir == pageOuverte) return;
        pageOuverte = ouvrir;
        try {
            Class<?> page = Class.forName("com.sighs.apricityui.init.Document");
            Field garde = Class.forName("fr.heraliz.vehicules.client.PageVide").getDeclaredField("enPanne");
            garde.setAccessible(true);
            garde.setBoolean(null, ouvrir);
            if (ouvrir) page.getMethod("create", String.class).invoke(null, "devtools/toast.html");
            else page.getMethod("remove", String.class).invoke(null, "devtools/toast.html");
        } catch (ReflectiveOperationException | LinkageError ex) {
            throw new IllegalStateException("page d'ApricityUI", ex);
        }
    }

    /** Interrupteur d'un dessin de nos mods. */
    private static void ordre(String classe, String champ, boolean valeur) {
        try {
            Field f = Class.forName(classe).getDeclaredField(champ);
            f.setAccessible(true);
            f.setBoolean(null, valeur);
        } catch (ReflectiveOperationException | LinkageError ex) {
            if (!valeur) throw new IllegalStateException("interrupteur introuvable : " + classe + "." + champ, ex);
        }
    }

    private static Object zonesDuServeur;

    /** Zones à effets connues du joueur (module monde) : vidées, puis rendues. */
    private static void zones(boolean cacher) {
        try {
            Field f = Class.forName("fr.heraliz.decors.client.AmbianceClient").getDeclaredField("zones");
            f.setAccessible(true);
            if (cacher && zonesDuServeur == null) {
                zonesDuServeur = f.get(null);
                f.set(null, new ArrayList<>());
            } else if (!cacher && zonesDuServeur != null) {
                f.set(null, zonesDuServeur);
                zonesDuServeur = null;
            }
        } catch (ReflectiveOperationException | LinkageError ex) {
            if (cacher) throw new IllegalStateException("zones introuvables", ex);
        }
    }

    private static String genre(Block b, ResourceLocation id) {
        if (b instanceof LeavesBlock) return "feuilles";
        if (id.getPath().startsWith("couche_")) return "couches";
        return b.defaultBlockState().canOcclude() ? "blocs" : null;
    }

    private static void remplacer(ModelEvent.ModifyBakingResult e) {
        Map<ResourceLocation, BakedModel> m = e.getModels();
        for (Block b : BuiltInRegistries.BLOCK) {
            String g = genre(b, BuiltInRegistries.BLOCK.getKey(b));
            if (g == null) continue;
            for (BlockState s : b.getStateDefinition().getPossibleStates()) m.computeIfPresent(BlockModelShaper.stateToModelLocation(s), (k, a) -> new Modele(a, g));
        }
    }

    /**
     * Enveloppe d'un modèle, pour pouvoir le cacher. Tant qu'il ne l'est pas, Embeddium reçoit l'original (26/12) : sans cela, tout ce que nos mods décident d'après la sorte
     * du modèle se passait autrement ici que chez un vrai joueur (les murs qui cachent n'y voyaient aucun cube plein, et l'essai ne prouvait rien).
     */
    private static final class Modele extends BakedModelWrapper<BakedModel> implements UnwrappableBakedModel {
        private final String genre;

        private Modele(BakedModel a, String genre) {
            super(a);
            this.genre = genre;
        }

        @Override
        public BakedModel embeddium$getInnerModel(RandomSource r) {
            return cachees.contains(genre) ? null : UnwrappableBakedModel.unwrapIfPossible(originalModel, r);
        }

        @Override
        public List<BakedQuad> getQuads(BlockState s, Direction cote, RandomSource r, ModelData d, RenderType passe) {
            return s != null && cachees.contains(genre) ? List.of() : originalModel.getQuads(s, cote, r, d, passe);
        }

        @Override
        public ChunkRenderTypeSet getRenderTypes(BlockState s, RandomSource r, ModelData d) {
            return cachees.contains(genre) ? ChunkRenderTypeSet.none() : originalModel.getRenderTypes(s, r, d);
        }
    }
}
