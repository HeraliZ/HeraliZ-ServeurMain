package com.caracrea.client;

import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexFormat;
import java.util.function.Function;
import net.minecraft.Util;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;

/**
 * Types de rendu du corps d'un joueur (26/12, images par seconde). Minecraft trie les faces d'un corps à chaque image, de la plus lointaine à la plus proche, parce qu'elles
 * peuvent être à demi transparentes. Sur nos personnages, seule la coque des cheveux l'est (HairPainter) : sans elle (casque, crâne rasé), rien à trier ni à mélanger ;
 * avec elle, il suffit de la dessiner après le reste ({@link DetailModel}). Même programme, mêmes points.
 */
final class CorpsRendu extends RenderType {
    private static final Function<ResourceLocation, RenderType> SANS_TRI = Util.memoize(texture -> create(
            // même nom que celui de Minecraft : les envois groupés du noyau reconnaissent un corps à ce nom
            "entity_translucent", DefaultVertexFormat.NEW_ENTITY, VertexFormat.Mode.QUADS, 256, true, false,
            CompositeState.builder()
                    .setShaderState(RENDERTYPE_ENTITY_TRANSLUCENT_SHADER)
                    .setTextureState(new TextureStateShard(texture, false, false))
                    .setTransparencyState(TRANSLUCENT_TRANSPARENCY)
                    .setCullState(NO_CULL)
                    .setLightmapState(LIGHTMAP)
                    .setOverlayState(OVERLAY)
                    .createCompositeState(true)));

    private CorpsRendu(String name, VertexFormat format, VertexFormat.Mode mode, int size, boolean crumbling, boolean sort, Runnable setup, Runnable clear) {
        super(name, format, mode, size, crumbling, sort, setup, clear);
    }

    /** cheveux : la coque à demi transparente est dessinée, après tout le reste du corps. */
    static RenderType corps(ResourceLocation texture, boolean cheveux) {
        return cheveux ? SANS_TRI.apply(texture) : RenderType.entityCutoutNoCull(texture);
    }
}
