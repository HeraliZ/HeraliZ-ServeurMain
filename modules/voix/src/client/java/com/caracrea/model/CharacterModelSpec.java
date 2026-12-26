package com.caracrea.model;

import com.caracrea.character.Appearance;
import com.caracrea.character.BodyType;
import com.caracrea.character.Catalog;
import com.caracrea.character.HairStyle;
import com.caracrea.character.Trait;
import com.caracrea.model.BoxSpec.Group;

import java.util.ArrayList;
import java.util.Collections;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Predicate;

/**
 * Le corps en 3D : torse, manches et mains séparées, jambes, chaussures,
 * accessoires des vêtements (col, capuche, poche, ceinture), et des coiffures faites d'une coque aux pointes découpées
 * et de quelques mèches en volume. La tête reste le cube de Minecraft, avec son visage peint.
 *
 * <p>Les bras ne sont plus ceux de Minecraft : à la troisième personne, ils viennent du même atlas que le reste (deux
 * fois plus fins), avec moins de faces que le bras et la manche de Minecraft. La vue à la première personne garde les
 * bras de Minecraft et la peau peinte.
 *
 * <p>The list holds every cube of every preset; {@link BoxSpec#isVisible} picks the ones a given character shows.
 * Coordinates are vanilla model units in bone space: +Y down, -Z forward, +X the player's left. The body, arms and
 * legs stay inside the volume of a vanilla skin (see {@link Envelope}) so armour covers them; hair may go beyond the hat
 * layer for volume, since it is hidden under helmets.
 */
public final class CharacterModelSpec {
    private static final Map<BodyType, List<BoxSpec>> CACHE = new EnumMap<>(BodyType.class);

    private CharacterModelSpec() {
    }

    public static synchronized List<BoxSpec> boxes(BodyType type) {
        return CACHE.computeIfAbsent(type, CharacterModelSpec::build);
    }

    public static List<BoxSpec> visible(Appearance appearance) {
        List<BoxSpec> list = new ArrayList<>();
        for (BoxSpec box : boxes(appearance.bodyType())) {
            if (box.isVisible(appearance)) {
                list.add(box);
            }
        }
        return list;
    }

    // ------------------------------------------------------------ predicates

    private static final Predicate<Appearance> ALWAYS = a -> true;

    private static Predicate<Appearance> hair(String... ids) {
        Set<String> set = Set.of(ids);
        return a -> set.contains(Catalog.hair(a).id());
    }

    private static Predicate<Appearance> option(Trait trait, String... ids) {
        Set<String> set = Set.of(ids);
        return a -> set.contains(Catalog.optionId(a, trait));
    }

    // --------------------------------------------------------- manches et chaussures

    /** Hauts épais : la coupe tombe droit, sans marquer la taille. */
    private static final Set<String> AMPLES = Set.of("hoodie", "sweater", "jacket");

    /** Jusqu'où descend la manche, en unités depuis le haut du bras (12 : le bout des doigts) ; 0 : pas de manche. */
    public static float sleeve(String shirt) {
        return switch (shirt) {
            case "tank_top" -> 0;
            case "tshirt", "vneck", "striped", "polo", "camo", "crop_top" -> 4.5F;
            case "flannel" -> 8;                                  // retroussée
            default -> 9.5F;
        };
    }

    /** Où le bras se partage en deux boîtes : au bord de la manche ; un bras nu n'en fait qu'une ({@link #WHOLE_ARM}). */
    public static float armSplit(String shirt) {
        float sleeve = sleeve(shirt);
        return sleeve == 0 ? WHOLE_ARM : sleeve;
    }

    public static final float WHOLE_ARM = 12;

    /**
     * De combien l'avant-bras remonte, caché, dans la manche (unités). Deux boîtes de largeurs différentes posées bout à bout
     * laissent un jour au bord : on y voyait le fond ou l'intérieur, en pointillé. C'est pour cela aussi qu'un membre d'une
     * seule matière (bras nu, jambe d'un pantalon, torse) est une seule boîte, sans marche au coude, au genou ni à la taille.
     */
    public static final float ARM_OVERLAP = 0.5F;

    /** Ligne de la texture du bras où commence la seconde boîte (son dessus et son dessous), en unités. */
    public static int armLowerRow(float split) {
        return 4 + (int) Math.ceil(split);
    }

    /** Haut de la tige des bottes, en unités depuis la hanche (12 : le sol) ; 12 pour des chaussures basses. */
    public static int bootTop(String shoes) {
        return switch (shoes) {
            case "boots", "hiking_boots" -> 8;
            case "combat_boots" -> 6;
            case "rain_boots" -> 5;
            default -> 12;
        };
    }

    // ------------------------------------------------------------- building

    private static List<BoxSpec> build(BodyType type) {
        List<BoxSpec> list = new ArrayList<>();
        // La tête : le cube de Minecraft, entier (un casque ouvert laisse voir le crâne).
        list.add(BoxSpec.of("head", Bone.HEAD, Slot.HEAD, 0, 0, Material.HEAD, Group.BODY,
                -4, -8, -4, 8, 8, 8, BoxSpec.ALL, ALWAYS));
        for (HairStyle style : Catalog.HAIR_STYLES) {
            coiffure(list, style.id());
        }
        torso(list);
        arms(list, type);
        legs(list);
        return Collections.unmodifiableList(list);
    }

    // ----------------------------------------------------------------- torse

    private static void torso(List<BoxSpec> list) {
        // Le torse déplié d'un skin (8 x 12 x 4), près du corps ou ample.
        Predicate<Appearance> ample = a -> AMPLES.contains(Catalog.optionId(a, Trait.SHIRT_STYLE));
        torsoBox(list, "chest", 7.9F, 2.10F, ample.negate());
        torsoBox(list, "chest_wide", 8.1F, 2.20F, ample);
        // Clothing accents.
        Predicate<Appearance> collar = option(Trait.SHIRT_STYLE, "polo", "dress_shirt", "jacket", "flannel");
        int pan = BoxSpec.ALL & ~BoxSpec.BACK;
        list.add(BoxSpec.of("collar_right", Bone.BODY, Slot.HOOD, 0, 0, Material.SHIRT_TRIM, Group.CLOTH_TORSO,
                -3.3F, -0.2F, -2.25F, 3.0F, 1.3F, 0.25F, pan, collar));
        list.add(BoxSpec.of("collar_left", Bone.BODY, Slot.HOOD, 7, 0, Material.SHIRT_TRIM, Group.CLOTH_TORSO,
                0.3F, -0.2F, -2.25F, 3.0F, 1.3F, 0.25F, pan, collar));
        list.add(BoxSpec.of("hood", Bone.BODY, Slot.HOOD, 0, 0, Material.SHIRT_TRIM, Group.CLOTH_TORSO,
                -3.8F, -0.25F, 1.75F, 7.6F, 3.6F, 0.5F, BoxSpec.ALL & ~BoxSpec.FRONT, option(Trait.SHIRT_STYLE, "hoodie")));
        list.add(BoxSpec.of("pocket", Bone.BODY, Slot.POCKET, 0, 0, Material.SHIRT_TRIM, Group.CLOTH_TORSO,
                -2.8F, 7.0F, -2.25F, 5.6F, 3.0F, 0.2F, pan, option(Trait.SHIRT_STYLE, "hoodie")));
        list.add(BoxSpec.of("belt", Bone.BODY, Slot.BELT, 0, 0, Material.BELT, Group.CLOTH_LEGS,
                -3.98F, 10.5F, -2.25F, 7.96F, 1.15F, 4.5F, BoxSpec.ALL,
                option(Trait.PANTS_STYLE, "jeans", "cargo", "trousers", "ripped_jeans", "shorts")));
    }

    private static void torsoBox(List<BoxSpec> list, String name, float width, float half, Predicate<Appearance> visible) {
        list.add(BoxSpec.of(name, Bone.BODY, Slot.TORSO, 0, 0, Material.LIMB, Group.BODY,
                -width / 2, 0, -half, width, 12, 2 * half, BoxSpec.ALL, visible).textured(8, 12, 4));
    }

    // ------------------------------------------------------------------ bras

    private static void arms(List<BoxSpec> list, BodyType type) {
        float slim = type.slim() ? 0.5F : 0;
        for (Bone bone : new Bone[]{Bone.RIGHT_ARM, Bone.LEFT_ARM}) {
            boolean left = bone.isLeft();
            String side = left ? "left" : "right";
            Slot slot = left ? Slot.ARM_LEFT : Slot.ARM_RIGHT;
            float axis = left ? 1 - slim : -1 + slim;
            armPair(list, "sleeve_short_" + side, bone, slot, axis, 4.5F, 4.15F, 3.50F, option(Trait.SHIRT_STYLE, "tshirt", "vneck", "striped", "polo", "camo"));
            armPair(list, "sleeve_rolled_" + side, bone, slot, axis, 8.0F, 4.05F, 3.50F, option(Trait.SHIRT_STYLE, "flannel"));
            armPair(list, "sleeve_long_" + side, bone, slot, axis, 9.5F, 4.00F, 3.30F, option(Trait.SHIRT_STYLE, "long_sleeve", "henley", "dress_shirt"));
            armPair(list, "sleeve_wide_" + side, bone, slot, axis, 9.5F, 4.25F, 3.30F, option(Trait.SHIRT_STYLE, "hoodie", "sweater", "jacket"));
            list.add(BoxSpec.of("arm_bare_" + side, bone, slot, 0, 0, Material.LIMB, Group.BODY,
                    axis - 1.8F, -2, -1.85F, 3.6F, WHOLE_ARM, 3.7F, BoxSpec.ALL, option(Trait.SHIRT_STYLE, "tank_top")).textured(4, WHOLE_ARM, 4));
        }
    }

    /**
     * La manche, puis l'avant-bras et la main, posés sur les lignes d'un bras de Minecraft déplié (4 x 12 x 4). Le dessous de la
     * manche est son intérieur, sombre.
     */
    private static void armPair(List<BoxSpec> list, String name, Bone bone, Slot slot, float axis, float split, float upper, float lower,
                                Predicate<Appearance> visible) {
        list.add(BoxSpec.of(name, bone, slot, 0, 0, Material.LIMB, Group.BODY,
                axis - upper / 2, -2, -upper / 2, upper, split, upper, BoxSpec.ALL, visible).textured(4, split, 4));
        float depth = lower + 0.15F;
        float top = split - ARM_OVERLAP;
        list.add(BoxSpec.of(name + "_hand", bone, slot, 0, armLowerRow(split), Material.LIMB, Group.BODY,
                axis - lower / 2, -2 + top, -depth / 2, lower, 12 - top, depth, BoxSpec.SIDES | BoxSpec.BOTTOM, visible).textured(4, 12 - top, 4));
    }

    // ------------------------------------------------------------------ legs

    private static void legs(List<BoxSpec> list) {
        // Everything stays inside the pants layer of a vanilla skin: within 2.25 of the leg's centre.
        Predicate<Appearance> shorts = option(Trait.PANTS_STYLE, "shorts");
        Predicate<Appearance> tight = option(Trait.PANTS_STYLE, "leggings");
        Predicate<Appearance> usual = shorts.or(tight).negate();
        Predicate<Appearance> high = option(Trait.SHOES_STYLE, "combat_boots", "rain_boots");
        for (Bone bone : new Bone[]{Bone.RIGHT_LEG, Bone.LEFT_LEG}) {
            boolean left = bone.isLeft();
            String side = left ? "left" : "right";
            Slot leg = left ? Slot.LEG_LEFT : Slot.LEG_RIGHT;
            // La jambe d'un pantalon, d'une traite jusqu'à la cheville ; coupée juste sous le haut de bottes montantes.
            int upper = BoxSpec.SIDES | BoxSpec.TOP;
            legBox(list, "leg_" + side, bone, leg, 0, 11.2F, 3.9F, 3.9F, -1.97F, upper, usual.and(high.negate()));
            legBox(list, "leg_booted_" + side, bone, leg, 0, 6.25F, 3.9F, 3.9F, -1.97F, upper, usual.and(high));
            legBox(list, "leg_tight_" + side, bone, leg, 0, 11.2F, 3.7F, 3.7F, -1.88F, upper, tight.and(high.negate()));
            legBox(list, "leg_tight_booted_" + side, bone, leg, 0, 6.25F, 3.7F, 3.7F, -1.88F, upper, tight.and(high));
            // Un short : son dessous est son intérieur, sombre, et la jambe nue commence une ligne plus haut, cachée dedans.
            legBox(list, "leg_shorts_" + side, bone, leg, 0, 6, 4.2F, 4.2F, -2.1F, BoxSpec.ALL, shorts);
            legBox(list, "leg_bare_" + side, bone, leg, 5, 6.2F, 3.5F, 3.5F, -1.80F, BoxSpec.SIDES, shorts.and(high.negate()));
            // Tiges des bottes : les lignes du bas de la jambe, où la peinture met la botte.
            int shaft = BoxSpec.SIDES | BoxSpec.TOP;
            legBox(list, "boot_" + side, bone, leg, 8, 2.75F, 4.05F, 4.05F, -2.05F, shaft, option(Trait.SHOES_STYLE, "boots", "hiking_boots"));
            legBox(list, "boot_combat_" + side, bone, leg, 6, 4.75F, 4.05F, 4.05F, -2.05F, shaft, option(Trait.SHOES_STYLE, "combat_boots"));
            legBox(list, "boot_rain_" + side, bone, leg, 5, 5.75F, 4.35F, 4.35F, -2.18F, shaft, option(Trait.SHOES_STYLE, "rain_boots"));
            // Feet: one shape per kind of shoe, standing on the sole.
            Slot foot = left ? Slot.FOOT_LEFT : Slot.FOOT_RIGHT;
            foot(list, "foot_" + side, bone, foot, 10.55F, 4.1F, 1.15F, 4.35F, false, "boots", "combat_boots", "hiking_boots");
            foot(list, "foot_rain_" + side, bone, foot, 10.55F, 4.35F, 1.15F, 4.45F, false, "rain_boots");
            foot(list, "foot_sneaker_" + side, bone, foot, 10.35F, 4.2F, 1.30F, 4.4F, false, "sneakers");
            foot(list, "foot_dress_" + side, bone, foot, 10.75F, 3.95F, 0.90F, 4.25F, false, "dress_shoes");
            foot(list, "foot_sandal_" + side, bone, foot, 10.75F, 3.7F, 0.90F, 4.2F, false, "sandals");
            foot(list, "foot_bare_" + side, bone, foot, 10.8F, 3.7F, 1.20F, 4.15F, true, "barefoot");
            list.add(BoxSpec.of("sole_" + side, bone, left ? Slot.SOLE_LEFT : Slot.SOLE_RIGHT, 0, 0, Material.SOLE, Group.SHOES,
                    -2.2F, 11.6F, -2.25F, 4.4F, 0.4F, 4.5F, BoxSpec.ALL, a -> !Catalog.optionId(a, Trait.SHOES_STYLE).equals("barefoot"))
                    .textured(4, 0.5F, 4));
        }
    }

    private static void legBox(List<BoxSpec> list, String name, Bone bone, Slot slot, int row, float rows, float w, float d, float front,
                               int faces, Predicate<Appearance> visible) {
        list.add(BoxSpec.of(name, bone, slot, 0, row, Material.LIMB, name.startsWith("boot") ? Group.SHOES : Group.BODY,
                -w / 2, row, front, w, rows, d, faces, visible).textured(4, BoxSpec.texel(rows, slot.texScale), 4));
    }

    private static void foot(List<BoxSpec> list, String name, Bone bone, Slot slot, float y, float w, float h, float d, boolean bare, String... shoes) {
        list.add(BoxSpec.of(name, bone, slot, 0, 0, Material.SHOE, Group.SHOES, -w / 2, y, -2.25F, w, h, d,
                bare ? BoxSpec.ALL : BoxSpec.SIDES | BoxSpec.TOP, option(Trait.SHOES_STYLE, shoes)));
    }

    // ------------------------------------------------------------------ cheveux

    /**
     * Jusqu'où descend la coque de cheveux, en unités depuis le haut du crâne (y = -8) : frange, tempes, derrière les
     * oreilles, nuque. Les mèches peintes en découpent le bord. Mêmes longueurs que les anciennes coiffures.
     */
    public record HairShape(String id, float front, float temple, float side, float back) {
        float longest() {
            return Math.max(Math.max(front, temple), Math.max(side, back));
        }
    }

    public static final List<HairShape> HAIR = List.of(
            new HairShape("crew", 1.0F, 2.2F, 2.6F, 3.0F),
            new HairShape("short_messy", 2.4F, 2.7F, 3.2F, 3.5F),
            new HairShape("side_part", 2.3F, 2.5F, 3.0F, 3.3F),
            new HairShape("quiff", 0.8F, 2.3F, 2.8F, 3.1F),
            new HairShape("slicked_back", 0.6F, 2.5F, 3.2F, 4.0F),
            new HairShape("undercut", 2.6F, 0.30F, 0.30F, 1.4F),
            new HairShape("fade", 1.1F, 0.30F, 0.30F, 0.30F),
            new HairShape("curly_short", 2.2F, 2.8F, 3.4F, 3.6F),
            new HairShape("afro", 0.9F, 3.6F, 4.6F, 5.4F),
            new HairShape("dreads", 1.6F, 5.2F, 7.2F, 8.0F),
            new HairShape("shoulder_length", 2.0F, 6.2F, 7.8F, 8.0F));

    public static HairShape hairShape(String id) {
        for (HairShape shape : HAIR) {
            if (shape.id().equals(id)) {
                return shape;
            }
        }
        return null;
    }

    /** Épaisseur des cheveux autour du crâne : dans la couche « chapeau » d'un skin (0,5). */
    private static final float GAP = 0.45F;
    /** Dessus de la coque ; la calotte dépasse un peu, plus étroite : le haut du crâne s'arrondit en deux marches. */
    private static final float TOP = -8.42F;

    /** Une coiffure : la coque (une seule boîte aux pointes découpées) et ses volumes, rangés dans la place des cheveux. */
    private static void coiffure(List<BoxSpec> list, String id) {
        HairShape shape = hairShape(id);
        if (shape == null) {
            return;
        }
        Predicate<Appearance> is = hair(id);
        List<BoxSpec> boxes = new ArrayList<>();
        if (id.equals("afro")) {
            // une grosse masse arrondie qui laisse le visage libre : un dôme en trois marches, puis les côtés et l'arrière
            int cotes = BoxSpec.SIDES | BoxSpec.TOP;
            cheveu(boxes, "hair_afro_crown", id, is, cotes, -3.6F, -10.9F, -3.4F, 7.2F, 0.5F, 8.0F);
            boxes.set(0, boxes.get(0).textured(7.2F, 0.5F, 7.5F));
            cheveu(boxes, "hair_afro_dome", id, is, cotes, -4.6F, -10.4F, -4.3F, 9.2F, 0.5F, 9.3F);
            cheveu(boxes, "hair_afro_top", id, is, BoxSpec.ALL, -5.2F, -9.9F, -4.6F, 10.4F, 2.5F, 9.9F);
            int pan = BoxSpec.FRONT | BoxSpec.BACK | BoxSpec.BOTTOM;
            cheveu(boxes, "hair_afro_right", id, is, pan | BoxSpec.RIGHT, -5.0F, -7.4F, -3.6F, 1.0F, 3.4F, 8.9F);
            cheveu(boxes, "hair_afro_left", id, is, pan | BoxSpec.LEFT, 4.0F, -7.4F, -3.6F, 1.0F, 3.4F, 8.9F);
            cheveu(boxes, "hair_afro_back", id, is, BoxSpec.SIDES | BoxSpec.BOTTOM, -4.0F, -7.4F, 4.0F, 8.0F, 4.4F, 1.3F);
            list.addAll(ranger(boxes, 2 / 3F));
            return;
        }
        int volume = BoxSpec.SIDES | BoxSpec.TOP;
        float bas = Math.min(8.4F, (float) Math.ceil((shape.longest() + 0.95F) * 8) / 8);   // les pointes dépassent la longueur
        float cote = 4 + GAP;
        cheveu(boxes, "hair_shell", id, is, volume, -cote, TOP, -cote, 2 * cote, bas - 8 - TOP, 2 * cote);
        BoxSpec coque = boxes.get(0);
        boxes.set(0, coque.textured(8.5F, coque.texH(), 8.5F));     // à peine étirée : la calotte tient à côté dans l'atlas
        switch (id) {
            case "undercut", "curly_short" -> cheveu(boxes, "hair_cap", id, is, volume, -3.75F, -8.88F, -3.8F, 7.5F, 0.5F, 7.5F);
            case "side_part" -> {
                // la raie : un côté couché, l'autre un peu plus haut
                cheveu(boxes, "hair_cap", id, is, volume, -3.85F, -8.80F, -3.95F, 5.45F, 0.4F, 7.8F);
                cheveu(boxes, "hair_cap_flat", id, is, volume, 1.6F, -8.62F, -3.9F, 2.2F, 0.22F, 7.7F);
            }
            case "short_messy" -> {
                cheveu(boxes, "hair_cap", id, is, volume, -3.75F, -8.68F, -3.75F, 7.5F, 0.28F, 7.5F);
                tourne(boxes, "hair_tuft_a", id, is, -3.7F, -8.95F, -4.35F, 3.5F, 0.65F, 3.0F, -2, -8.5F, -3, -0.07F, 0.12F, -0.05F);
                tourne(boxes, "hair_tuft_b", id, is, 0.3F, -9.0F, -4.2F, 3.4F, 0.70F, 3.2F, 2, -8.5F, -3, -0.05F, -0.14F, 0.05F);
                tourne(boxes, "hair_tuft_c", id, is, -2.6F, -8.95F, -0.8F, 4.8F, 0.60F, 3.4F, 0, -8.5F, 1, 0.05F, 0.10F, 0.02F);
            }
            case "quiff" -> {
                // le toupet, relevé devant puis couché vers l'arrière : plein, il ne flotte plus au-dessus du front
                cheveu(boxes, "hair_cap", id, is, volume, -3.75F, -8.66F, -3.6F, 7.5F, 0.26F, 7.4F);
                tourne(boxes, "hair_quiff_a", id, is, -3.45F, -9.55F, -4.55F, 6.9F, 1.35F, 2.1F, 0, -8.4F, -3.5F, -0.14F, 0, 0);
                tourne(boxes, "hair_quiff_b", id, is, -3.3F, -9.25F, -2.6F, 6.6F, 0.95F, 2.6F, 0, -8.4F, -1.5F, -0.12F, 0, 0);
            }
            default -> cheveu(boxes, "hair_cap", id, is, volume, -3.75F, -8.68F, -3.75F, 7.5F, 0.28F, 7.5F);
        }
        list.addAll(ranger(boxes, Slot.HAIR.texScale));
    }

    private static void cheveu(List<BoxSpec> boxes, String name, String id, Predicate<Appearance> is, int faces,
                               float x, float y, float z, float w, float h, float d) {
        boxes.add(BoxSpec.of(name + "_" + id, Bone.HEAD, Slot.HAIR, 0, 0, Material.HAIR, Group.HAIR_HEAD, x, y, z, w, h, d, faces, is));
    }

    /** Une mèche tournée autour d'un point (radians). */
    private static void tourne(List<BoxSpec> boxes, String name, String id, Predicate<Appearance> is,
                               float x, float y, float z, float w, float h, float d, float px, float py, float pz, float rx, float ry, float rz) {
        boxes.add(BoxSpec.of(name + "_" + id, Bone.HEAD, Slot.HAIR, 0, 0, Material.HAIR, Group.HAIR_HEAD, x, y, z, w, h, d,
                BoxSpec.SIDES | BoxSpec.TOP, is).rotated(px, py, pz, rx, ry, rz));
    }

    /**
     * Range les boîtes dépliées d'une coiffure dans la place des cheveux, la plus haute d'abord, chacune au plus haut où
     * elle tient (ligne d'horizon). Toujours le même résultat.
     */
    private static List<BoxSpec> ranger(List<BoxSpec> boxes, float texScale) {
        int u0 = (int) Math.ceil(Slot.HAIR.u * texScale - 1e-3F);
        int v0 = (int) Math.ceil(Slot.HAIR.v * texScale - 1e-3F);
        int largeur = (int) Math.floor((Slot.HAIR.u + Slot.HAIR.width) * texScale + 1e-3F) - u0;
        int hauteur = (int) Math.floor((Slot.HAIR.v + Slot.HAIR.height) * texScale + 1e-3F) - v0;
        int[] horizon = new int[largeur];
        BoxSpec[] out = new BoxSpec[boxes.size()];
        List<Integer> ordre = new ArrayList<>();
        for (int i = 0; i < out.length; i++) {
            out[i] = boxes.get(i).placed(0, 0, texScale);
            ordre.add(i);
        }
        ordre.sort((a, b) -> out[b].unfoldedH() != out[a].unfoldedH() ? out[b].unfoldedH() - out[a].unfoldedH() : a - b);
        for (int i : ordre) {
            int w = out[i].unfoldedW();
            int h = out[i].unfoldedH();
            int mx = -1;
            int my = Integer.MAX_VALUE;
            for (int x = 0; x + w <= largeur; x++) {
                int y = 0;
                for (int k = x; k < x + w; k++) {
                    y = Math.max(y, horizon[k]);
                }
                if (y < my) {
                    my = y;
                    mx = x;
                }
            }
            if (mx < 0 || my + h > hauteur) {
                throw new IllegalStateException("Coiffure trop grande pour l'atlas : " + out[i].name());
            }
            for (int k = mx; k < mx + w; k++) {
                horizon[k] = my + h;
            }
            out[i] = out[i].placed(u0 + mx, v0 + my, texScale);
        }
        return List.of(out);
    }
}
