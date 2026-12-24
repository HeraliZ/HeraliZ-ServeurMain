package com.caracrea.model;

import com.caracrea.character.Appearance;

import java.util.function.Predicate;

/**
 * One cube of the detailed player model, in the local space of its bone
 * (vanilla units, +Y down, -Z forward). {@code visible} decides, for a
 * given character, whether the cube is drawn.
 *
 * @param name     unique part name
 * @param texU     origine de la boîte dépliée, en unités de texture de Minecraft (carreaux de l'atlas x échelle)
 * @param texW     taille de la boîte sur la texture (des points entiers) : la vraie taille n'en diffère que de quelques
 *                 pour cent, la boîte est alors étirée (déformation de Minecraft)
 * @param faces    faces dessinées ({@link #TOP}...) : celles que rien ne peut montrer ne le sont pas
 * @param rotX     rotation of the cube around its own pivot, in radians (pivot = bone origin unless given)
 */
public record BoxSpec(String name, Bone bone, Slot slot, Material material, Group group,
                      float x, float y, float z, float w, float h, float d,
                      int texU, int texV, float texScale, float texW, float texH, float texD, int faces,
                      float pivotX, float pivotY, float pivotZ, float rotX, float rotY, float rotZ,
                      Predicate<Appearance> visible) {

    /** Families of cubes, for the per-entity visibility rules (helmets hide hair, etc.). */
    public enum Group {
        BODY, HAIR_HEAD, CLOTH_TORSO, CLOTH_LEGS, SHOES;

        public static final Group[] VALUES = values();
    }

    /** Faces d'une boîte : dessus, dessous, côté droit du joueur, devant, côté gauche, derrière. */
    public static final int TOP = 1;
    public static final int BOTTOM = 2;
    public static final int RIGHT = 4;
    public static final int FRONT = 8;
    public static final int LEFT = 16;
    public static final int BACK = 32;
    public static final int SIDES = RIGHT | FRONT | LEFT | BACK;
    public static final int ALL = SIDES | TOP | BOTTOM;

    /** Une boîte dont la texture commence à ({@code du}, {@code dv}) unités du coin de sa place. */
    public static BoxSpec of(String name, Bone bone, Slot slot, int du, int dv, Material material, Group group,
                             float x, float y, float z, float w, float h, float d, int faces, Predicate<Appearance> visible) {
        float s = slot.texScale;
        return new BoxSpec(name, bone, slot, material, group, x, y, z, w, h, d,
                Math.round(slot.u * s) + du, Math.round(slot.v * s) + dv, s, texel(w, s), texel(h, s), texel(d, s), faces,
                0, 0, 0, 0, 0, 0, visible);
    }

    /** La taille arrondie à des points entiers de l'atlas. */
    static float texel(float size, float texScale) {
        int k = Slot.density(texScale);
        return Math.max(1, Math.round(size * k)) / (float) k;
    }

    /** La même boîte avec une taille de texture imposée (membres qui partagent un dépliage de Minecraft). */
    public BoxSpec textured(float texW, float texH, float texD) {
        return new BoxSpec(name, bone, slot, material, group, x, y, z, w, h, d, texU, texV, texScale, texW, texH, texD, faces,
                pivotX, pivotY, pivotZ, rotX, rotY, rotZ, visible);
    }

    public BoxSpec rotated(float pivotX, float pivotY, float pivotZ, float rotX, float rotY, float rotZ) {
        return new BoxSpec(name, bone, slot, material, group, x, y, z, w, h, d, texU, texV, texScale, texW, texH, texD, faces,
                pivotX, pivotY, pivotZ, rotX, rotY, rotZ, visible);
    }

    /** La même boîte à une autre place de l'atlas, à une autre finesse. */
    BoxSpec placed(int texU, int texV, float texScale) {
        return new BoxSpec(name, bone, slot, material, group, x, y, z, w, h, d, texU, texV, texScale,
                texel(texW, texScale), texel(texH, texScale), texel(texD, texScale), faces, pivotX, pivotY, pivotZ, rotX, rotY, rotZ, visible);
    }

    public boolean isVisible(Appearance appearance) {
        return visible.test(appearance);
    }

    public boolean isRotated() {
        return rotX != 0 || rotY != 0 || rotZ != 0;
    }

    /** Points de l'atlas par unité du modèle. */
    public int density() {
        return Slot.density(texScale);
    }

    /** Taille de la boîte dépliée, en unités de texture (entières) : deux largeurs et deux profondeurs, une hauteur et une profondeur. */
    int unfoldedW() {
        return (int) Math.ceil(2 * (texW + texD) - 1e-3F);
    }

    int unfoldedH() {
        return (int) Math.ceil(texH + texD - 1e-3F);
    }
}
