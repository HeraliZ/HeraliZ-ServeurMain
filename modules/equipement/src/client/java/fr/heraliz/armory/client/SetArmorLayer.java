package fr.heraliz.armory.client;

import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.armory.armor.PieceDef;
import fr.heraliz.armory.item.SetArmorItem;
import fr.heraliz.noyau.client.EnvoisGroupes;
import fr.heraliz.noyau.client.TexturesDouces;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.Model;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import org.jetbrains.annotations.Nullable;

import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.Set;

/**
 * Pieces du mod portees dans les slots d'armure vanilla (tete, torse, jambes, pieds), rendues en translucide.
 * La couche d'armure vanilla (HumanoidArmorLayer) dessine toujours en armorCutoutNoCull, qui ignore l'alpha partiel
 * (visieres en verre) : sur les rendus qui portent cette couche, elle recoit un modele vide (ClientArmor) et c'est ici
 * que la piece est dessinee, une seule fois, avec la meme pose (copiee du modele parent), les memes parties visibles
 * par slot, les bras fins, le niveau de detail et l'animation des lunettes de vision nocturne (et leur lueur en service).
 * Ajoutee a tous les rendus d'entites a modele humanoide (joueurs, mannequin, porte-armure, mobs) par ClientSetup.
 * 0.9.0 : combinaisons (portees au torse, toutes les parties visibles) ; superposition avec les ghillies (GearLayering).
 */
public class SetArmorLayer<T extends LivingEntity, M extends HumanoidModel<T>> extends RenderLayer<T, M> {
    /** Meme ordre que la couche vanilla. */
    private static final EquipmentSlot[] SLOTS = {EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET, EquipmentSlot.HEAD};
    /** Rendus qui portent cette couche (recrees a chaque rechargement des ressources). */
    private static final Set<EntityRenderer<?>> HANDLED = Collections.newSetFromMap(new IdentityHashMap<>());

    /** Modele rendu par la couche vanilla a la place de nos pieces : rien. */
    public static final Model NOTHING = new Model(RenderType::entityTranslucent) {
        @Override
        public void renderToBuffer(PoseStack pose, VertexConsumer consumer, int light, int overlay, float r, float g, float b, float a) {
        }
    };

    public SetArmorLayer(RenderLayerParent<T, M> parent) {
        super(parent);
    }

    /** Ajoute la couche a un rendu d'entite a modele humanoide (une seule fois). */
    @SuppressWarnings({"unchecked", "rawtypes"})
    public static void attach(@Nullable EntityRenderer<?> renderer) {
        if (renderer instanceof LivingEntityRenderer living && living.getModel() instanceof HumanoidModel && HANDLED.add(renderer)) {
            living.addLayer(new SetArmorLayer(living));
        }
    }

    /** Nouveaux rendus (rechargement des ressources) : on oublie les anciens. */
    public static void reset() {
        HANDLED.clear();
    }

    /** Faux : la couche vanilla passe sur nos pieces pour ne rien dessiner, comme avant le 24/12 (HeraliZ Capture mesure la difference). */
    public static boolean seule = false;   // eteint jusqu'a la lecture de ci_foule_groupes

    /** Le rendu de cette entite dessine nos pieces lui-meme : la couche vanilla doit les ignorer. */
    public static boolean handles(LivingEntity entity) {
        return HANDLED.contains(Minecraft.getInstance().getEntityRenderDispatcher().getRenderer(entity));
    }

    @Override
    public void render(PoseStack pose, MultiBufferSource buffers, int light, T entity, float limbSwing, float limbSwingAmount,
                       float partialTicks, float ageInTicks, float netHeadYaw, float headPitch) {
        for (EquipmentSlot slot : SLOTS) {
            ItemStack stack = entity.getItemBySlot(slot);
            if (stack.getItem() instanceof SetArmorItem item && item.getEquipmentSlot() == slot) {
                renderPiece(item.def(), stack, slot, entity, pose, buffers, light);
            }
        }
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private void renderPiece(PieceDef def, ItemStack stack, EquipmentSlot slot, T entity, PoseStack pose, MultiBufferSource buffers,
                             int light) {
        ArmorModels.Variants v = ArmorModels.INSTANCE.get(def);
        if (v == null || !TexturesDouces.prete(v.texture())) return;
        HumanoidModel<LivingEntity> model = ArmorModels.INSTANCE.modelFor(def, entity);
        if (!def.nvg() && !stack.hasFoil() && ecrire(v, model, entity, pose, getParentModel(), def.isSuit() ? TOUT : parties(slot), buffers, light)) return;
        getParentModel().copyPropertiesTo((HumanoidModel) model);
        setPartVisibility(model, def.isSuit() ? null : slot);
        // 0.9.0 : superposition avec une ghillie (haut resserre ou cache, casque agrandi...)
        if (!GearLayering.fitPiece(entity, def, model)) return;
        try {
            renderFitted(def, stack, entity, pose, buffers, light, v, model);
        } finally {
            if (model instanceof MeshArmorModel mesh) mesh.clearFit();
        }
    }

    /** Toutes les parties du corps (combinaison, piece Curios) : un bit chacune, dans l'ordre de {@link MeshArmorModel#PARTS}. */
    static final int TOUT = 63;

    /** Memes parties que {@link #setPartVisibility}. */
    private static int parties(EquipmentSlot slot) {
        return switch (slot) {
            case HEAD -> 1;
            case CHEST -> 1 << 1 | 1 << 2 | 1 << 3;
            case LEGS -> 1 << 1 | 1 << 4 | 1 << 5;
            case FEET -> 1 << 4 | 1 << 5;
            default -> 0;
        };
    }

    /**
     * Dans une foule (24/12) : la piece est ecrite d'un coup a la suite des memes tenues, avec la pose du joueur. Faux : elle passe par l'ancien chemin
     * (inventaire, contour lumineux, ghillie, lunettes mobiles, bebe).
     */
    static boolean ecrire(ArmorModels.Variants v, HumanoidModel<LivingEntity> model, LivingEntity entity, PoseStack pose, HumanoidModel<?> parent, int parties,
                          MultiBufferSource buffers, int light) {
        if (!MeshArmorModel.directe || parent.young || !(model instanceof MeshArmorModel mesh) || !mesh.aPlat() || GearLayering.of(entity).ghillie() != null) return false;
        BufferBuilder tampon = EnvoisGroupes.brut(buffers, v.renderType(), v.translucent() ? EnvoisGroupes.VERRE : EnvoisGroupes.PLEIN);
        if (tampon == null) return false;
        mesh.ecrire(tampon, Os.de(pose, parent), parties, light, v.texture(), !entity.isInvisible());
        return true;
    }

    private void renderFitted(PieceDef def, ItemStack stack, T entity, PoseStack pose, MultiBufferSource buffers, int light,
                              ArmorModels.Variants v, HumanoidModel<LivingEntity> model) {
        float down = !def.nvg() ? 0.0F : NvgClient.progress(entity, stack);
        if (def.nvg()) ArmorModels.applyGroups(model, "nvg", down);
        // foule (24/12) : les memes tenues de tous les joueurs partent en un seul envoi
        VertexConsumer vc = stack.hasFoil() ? ItemRenderer.getArmorFoilBuffer(buffers, v.renderType(), false, true)
                : EnvoisGroupes.tampon(buffers, v.renderType(), v.translucent() ? EnvoisGroupes.VERRE : EnvoisGroupes.PLEIN);
        model.renderToBuffer(pose, vc, light, OverlayTexture.NO_OVERLAY, 1.0F, 1.0F, 1.0F, 1.0F);
        // jumelles en service : objectifs qui luisent en vert (pleine lumiere, additif), estompes avec la distance
        if (down > 0.95F && model instanceof MeshArmorModel mesh && mesh.hasGlow()) {
            float k = glowFade(entity) * (down - 0.95F) / 0.05F;
            if (k > 0.01F) {
                mesh.renderGlow(pose, EnvoisGroupes.tampon(buffers, RenderType.eyes(v.texture()), EnvoisGroupes.LUEUR), k);
            }
        }
    }

    /** Lueur pleine jusqu'a 12 blocs de la camera, eteinte a 32 : on la voit en face de soi la nuit, pas de tres loin. */
    private static float glowFade(LivingEntity entity) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.gameRenderer == null || !mc.gameRenderer.getMainCamera().isInitialized()) return 1.0F;
        double d = Math.sqrt(mc.gameRenderer.getMainCamera().getPosition().distanceToSqr(entity.getEyePosition()));
        return (float) Math.max(0.0, Math.min(1.0, (32.0 - d) / 20.0));
    }

    /** Parties affichees selon le slot, comme HumanoidArmorLayer.setPartVisibility ; null = tout (combinaison, 0.9.0). */
    private static void setPartVisibility(HumanoidModel<?> model, @Nullable EquipmentSlot slot) {
        if (slot == null) {
            model.setAllVisible(true);
            return;
        }
        model.setAllVisible(false);
        switch (slot) {
            case HEAD -> {
                model.head.visible = true;
                model.hat.visible = true;
            }
            case CHEST -> {
                model.body.visible = true;
                model.rightArm.visible = true;
                model.leftArm.visible = true;
            }
            case LEGS -> {
                model.body.visible = true;
                model.rightLeg.visible = true;
                model.leftLeg.visible = true;
            }
            case FEET -> {
                model.rightLeg.visible = true;
                model.leftLeg.visible = true;
            }
            default -> {
            }
        }
    }
}
