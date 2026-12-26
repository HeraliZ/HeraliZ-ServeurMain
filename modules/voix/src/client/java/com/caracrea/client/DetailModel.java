package com.caracrea.client;

import com.caracrea.CaraCreaConfig;
import com.caracrea.character.Appearance;
import com.caracrea.character.BodyType;
import com.caracrea.model.Bone;
import com.caracrea.model.BoxSpec;
import com.caracrea.model.CharacterModelSpec;
import com.caracrea.model.Slot;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.EquipmentSlot;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Predicate;

/**
 * The 3D body: the six vanilla bones (same pivots, so it follows every
 * vanilla or modded animation copied from the player model) carrying the
 * cubes of {@link CharacterModelSpec}, the head and the arms included.
 *
 * <p>Les boîtes d'une apparence sont réunies une fois pour toutes, par os et par famille (corps, cheveux, vêtements,
 * chaussures) : à chaque image, une seule pose par os et une seule pièce par famille, au lieu d'une par boîte.
 */
public class DetailModel extends HumanoidModel<AbstractClientPlayer> {
    private static final int BONES = Bone.values().length;
    private static final int GROUPS = BoxSpec.Group.VALUES.length;
    /** Place à part, la dernière : la coque des cheveux, seule partie du corps à demi transparente (HairPainter), sur la tête. */
    private static final int COQUE = BONES * GROUPS;
    /** Les boîtes déjà construites : elles ne changent jamais et servent à toutes les apparences. */
    private static final Map<BoxSpec, ModelPart.Cube> CUBES = new IdentityHashMap<>();

    /** Vrai pour un joueur dont une capuche cache les cheveux sans rien porter dans la case du casque (ghillies de l'Armurerie, qui le branche au démarrage). */
    public static Predicate<AbstractClientPlayer> capuche = joueur -> false;

    /** Le corps de chaque apparence : ses pièces, par os puis par famille (null : rien). */
    private final Map<Appearance, ModelPart[]> bodies = new HashMap<>();
    private ModelPart[] shown;
    /** Familles cachées pour le joueur en cours (un bit par famille). */
    private int hidden;

    public DetailModel() {
        super(skeleton());
        CharacterModelSpec.boxes(BodyType.MALE);   // préparé au chargement du jeu, pas à la première rencontre d'un joueur
    }

    private static ModelPart skeleton() {
        Map<String, ModelPart> bones = new HashMap<>();
        bones.put("hat", new ModelPart(List.of(), Map.of()));
        for (Bone bone : Bone.values()) {
            bones.put(bone.partName, new ModelPart(List.of(), Map.of()));
        }
        return new ModelPart(List.of(), bones);
    }

    private ModelPart bone(int bone) {
        return switch (bone) {
            case 0 -> head;
            case 1 -> body;
            case 2 -> rightArm;
            case 3 -> leftArm;
            case 4 -> rightLeg;
            default -> leftLeg;
        };
    }

    // ----------------------------------------------------------- construction

    private static ModelPart[] build(Appearance appearance) {
        List<List<ModelPart.Cube>> cubes = new ArrayList<>();
        List<Map<String, ModelPart>> turned = new ArrayList<>();
        for (int i = 0; i <= COQUE; i++) {
            cubes.add(new ArrayList<>());
            turned.add(new HashMap<>());
        }
        for (BoxSpec box : CharacterModelSpec.visible(appearance)) {
            int at = box.name().startsWith("hair_shell") ? COQUE : box.bone().ordinal() * GROUPS + box.group().ordinal();
            ModelPart.Cube cube = CUBES.computeIfAbsent(box, DetailModel::cube);
            if (box.isRotated()) {
                ModelPart part = new ModelPart(List.of(cube), Map.of());
                PartPose pose = PartPose.offsetAndRotation(box.pivotX(), box.pivotY(), box.pivotZ(), box.rotX(), box.rotY(), box.rotZ());
                part.setInitialPose(pose);
                part.loadPose(pose);
                turned.get(at).put(box.name(), part);
            } else {
                cubes.get(at).add(cube);
            }
        }
        ModelPart[] parts = new ModelPart[COQUE + 1];
        for (int i = 0; i < parts.length; i++) {
            if (!cubes.get(i).isEmpty() || !turned.get(i).isEmpty()) {
                parts[i] = new ModelPart(cubes.get(i), turned.get(i));
            }
        }
        return parts;
    }

    /** Texture sur des points entiers, boîte à sa vraie taille : la différence est une déformation. */
    private static ModelPart.Cube cube(BoxSpec box) {
        float growX = (box.w() - box.texW()) / 2;
        float growY = (box.h() - box.texH()) / 2;
        float growZ = (box.d() - box.texD()) / 2;
        float texture = Slot.TEXTURE * box.texScale();
        return new ModelPart.Cube(box.texU(), box.texV(),
                box.x() - box.pivotX() + growX, box.y() - box.pivotY() + growY, box.z() - box.pivotZ() + growZ,
                box.texW(), box.texH(), box.texD(), growX, growY, growZ, false, texture, texture, faces(box.faces()));
    }

    /** Les faces à dessiner, dans les directions de Minecraft (Y vers le bas : le dessus d'une boîte est « DOWN »). */
    private static Set<Direction> faces(int faces) {
        Set<Direction> set = EnumSet.noneOf(Direction.class);
        if ((faces & BoxSpec.TOP) != 0) {
            set.add(Direction.DOWN);
        }
        if ((faces & BoxSpec.BOTTOM) != 0) {
            set.add(Direction.UP);
        }
        if ((faces & BoxSpec.RIGHT) != 0) {
            set.add(Direction.WEST);
        }
        if ((faces & BoxSpec.FRONT) != 0) {
            set.add(Direction.NORTH);
        }
        if ((faces & BoxSpec.LEFT) != 0) {
            set.add(Direction.EAST);
        }
        if ((faces & BoxSpec.BACK) != 0) {
            set.add(Direction.SOUTH);
        }
        return set;
    }

    // ---------------------------------------------------------------- dessin

    /** Shows the cubes of this character; hair and clothing accents hide under armour that would cover them. */
    public void showFor(Appearance appearance, AbstractClientPlayer player) {
        hidden = 0;
        if (!player.getItemBySlot(EquipmentSlot.HEAD).isEmpty() && CaraCreaConfig.CLIENT.hideHairUnderHelmet.get()) {
            hidden |= 1 << BoxSpec.Group.HAIR_HEAD.ordinal();
        } else if (capuche.test(player)) {
            hidden |= 1 << BoxSpec.Group.HAIR_HEAD.ordinal();
        }
        if (!player.getItemBySlot(EquipmentSlot.CHEST).isEmpty()) {
            hidden |= 1 << BoxSpec.Group.CLOTH_TORSO.ordinal();
        }
        if (!player.getItemBySlot(EquipmentSlot.LEGS).isEmpty()) {
            hidden |= 1 << BoxSpec.Group.CLOTH_LEGS.ordinal();
        }
        shown = bodies.get(appearance);
        if (shown == null) {
            if (bodies.size() > 256) {
                bodies.clear();
            }
            shown = build(appearance);
            bodies.put(appearance, shown);
        }
    }

    /** La coque des cheveux de ce personnage sera dessinée (après {@link #showFor}). */
    boolean coque() {
        return shown != null && shown[COQUE] != null && (hidden & 1 << BoxSpec.Group.HAIR_HEAD.ordinal()) == 0 && head.visible;
    }

    @Override
    public void renderToBuffer(PoseStack pose, VertexConsumer buffer, int light, int overlay, float r, float g, float b, float a) {
        if (shown == null) {
            return;
        }
        for (int i = 0; i < BONES; i++) {
            ModelPart bone = bone(i);
            if (!bone.visible) {
                continue;
            }
            pose.pushPose();
            bone.translateAndRotate(pose);
            for (int group = 0; group < GROUPS; group++) {
                ModelPart part = shown[i * GROUPS + group];
                if (part != null && (hidden & 1 << group) == 0) {
                    part.render(pose, buffer, light, overlay, r, g, b, a);
                }
            }
            pose.popPose();
        }
        if (coque()) {
            pose.pushPose();
            head.translateAndRotate(pose);
            shown[COQUE].render(pose, buffer, light, overlay, r, g, b, a);
            pose.popPose();
        }
    }
}
