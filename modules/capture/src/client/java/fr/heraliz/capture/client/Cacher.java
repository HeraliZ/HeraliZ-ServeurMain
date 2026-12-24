package fr.heraliz.capture.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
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

/**
 * Étape « cacher » (24/12) : {@code {"cacher": ["feuilles", "meubles"]}} ne dessine plus ces choses ; liste vide : tout revient. Avec « mesurer », dit ce que
 * chacune coûte au même endroit, dans la même partie. « meubles » (conteneurs compris), « arbres » et « plantes » : familles des versions légères du
 * noyau ; « feuilles » : feuilles en blocs ; « couches » : sols en pente douce ; « blocs » : tout le reste (hors eau).
 */
final class Cacher {
    private Cacher() {}

    private static final Set<String> FAMILLES = Set.of("meubles", "arbres", "plantes");
    private static volatile Set<String> cachees = Set.of();

    static void brancher(IEventBus bus) {
        bus.addListener(Cacher::remplacer);
    }

    /** Commandes à envoyer au noyau pour ses familles ; le reste est caché ici. */
    static void appliquer(Minecraft mc, JsonArray l) {
        List<String> ici = new ArrayList<>(), noyau = new ArrayList<>();
        for (JsonElement e : l) (FAMILLES.contains(e.getAsString()) ? noyau : ici).add(e.getAsString());
        cachees = Set.copyOf(ici);
        try {
            Class.forName("fr.heraliz.noyau.client.leger.Legers").getMethod("cacher", List.class).invoke(null, noyau);
        } catch (ReflectiveOperationException | LinkageError ex) {
            if (!noyau.isEmpty()) throw new IllegalStateException("noyau sans versions légères", ex);
        }
        mc.levelRenderer.allChanged();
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

    private static final class Modele extends BakedModelWrapper<BakedModel> {
        private final String genre;

        private Modele(BakedModel a, String genre) {
            super(a);
            this.genre = genre;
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
