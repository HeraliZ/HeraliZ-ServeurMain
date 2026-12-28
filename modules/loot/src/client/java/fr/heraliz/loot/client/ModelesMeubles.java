package fr.heraliz.loot.client;

import fr.heraliz.loot.HeralizLoot;
import fr.heraliz.loot.MeubleFouillable;
import java.util.Map;
import net.minecraft.client.renderer.block.BlockModelShaper;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelBakery;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.Property;
import net.minecraftforge.registries.RegistryObject;

/**
 * Modèles des meubles que l'on fouille (24/12) : ceux des meubles de décor {@code heraliz_decors:<meuble>}, les mêmes objets en mémoire, versions
 * légères comprises. Aucun modèle ni image recopié ; un meuble pas encore livré garde la caisse de secours, et le jeu démarre quand même.
 */
final class ModelesMeubles {
    private ModelesMeubles() {}

    private static final String DECORS = "heraliz_decors";

    static void poser(Map<ResourceLocation, BakedModel> modeles) {
        BakedModel manquant = modeles.get(ModelBakery.MISSING_MODEL_LOCATION);
        int poses = 0, attendus = 0;
        for (RegistryObject<MeubleFouillable> o : HeralizLoot.meubles()) {
            MeubleFouillable m = o.get();
            Block meuble = BuiltInRegistries.BLOCK.getOptional(new ResourceLocation(DECORS, m.meuble)).orElse(null);
            DirectionProperty sens = meuble == null ? null : sens(meuble);
            boolean tout = sens != null;
            for (Direction d : Direction.Plane.HORIZONTAL) {
                if (sens == null) break;
                // état d'origine du meuble : sa case 0, celle qui porte le modèle
                BlockState s = meuble.defaultBlockState().setValue(sens, d);
                BakedModel b = modeles.get(BlockModelShaper.stateToModelLocation(s));
                if (b == null || b == manquant) tout = false;
                else {
                    BlockState pose = m.defaultBlockState().setValue(MeubleFouillable.FACING, d);
                    modeles.put(BlockModelShaper.stateToModelLocation(pose), b);
                    // fouillé : le même meuble, ouvert ; sinon le même qu'avant
                    BakedModel o2 = modeleDecor(modeles, m.ouvert(), d);
                    modeles.put(BlockModelShaper.stateToModelLocation(pose.setValue(MeubleFouillable.FOUILLE, true)), o2 == null || o2 == manquant ? b : o2);
                }
            }
            BakedModel objet = modeles.get(new ModelResourceLocation(DECORS, m.meuble, "inventory"));
            if (tout && objet != null && objet != manquant) modeles.put(new ModelResourceLocation(HeralizLoot.MODID, m.nom, "inventory"), objet);
            if (tout) poses++;
            else attendus++;
        }
        HeralizLoot.LOG.info("Meubles à fouiller : {} au modèle de leur meuble, {} en caisse de secours", poses, attendus);
    }

    /** Modèle d'un meuble de décor dans ce sens, ou null. */
    private static BakedModel modeleDecor(Map<ResourceLocation, BakedModel> modeles, String nom, Direction d) {
        Block b = nom == null ? null : BuiltInRegistries.BLOCK.getOptional(new ResourceLocation(DECORS, nom)).orElse(null);
        DirectionProperty sens = b == null ? null : sens(b);
        return sens == null ? null : modeles.get(BlockModelShaper.stateToModelLocation(b.defaultBlockState().setValue(sens, d)));
    }

    private static DirectionProperty sens(Block b) {
        for (Property<?> p : b.getStateDefinition().getProperties()) {
            if (p instanceof DirectionProperty d && p.getName().equals("facing") && d.getPossibleValues().containsAll(Direction.Plane.HORIZONTAL.stream().toList())) return d;
        }
        return null;
    }
}
