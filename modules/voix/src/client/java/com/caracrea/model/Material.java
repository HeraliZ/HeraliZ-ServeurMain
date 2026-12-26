package com.caracrea.model;

/** What a detail box is made of; decides how its faces are painted. */
public enum Material {
    /** The head cube: painted with the high-definition face, not by the detail painter. */
    HEAD,
    HAIR,
    /** Torse, bras et jambes : peints comme un skin de Minecraft déplié (peau et vêtements), en haute définition. */
    LIMB,
    SHOE,
    SOLE,
    BELT,
    /** Collar, hood, pocket: the shirt's main colour. */
    SHIRT_TRIM
}
