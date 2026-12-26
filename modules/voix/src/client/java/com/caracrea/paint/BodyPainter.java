package com.caracrea.paint;

import com.caracrea.character.Appearance;
import com.caracrea.character.Catalog;
import com.caracrea.character.Trait;

/** La couleur de peau du personnage (le corps lui-même est peint par {@link LimbPainter}, la tête par {@link FacePainter}). */
final class BodyPainter {
    private BodyPainter() {
    }

    static int skinColor(Appearance appearance) {
        return Catalog.swatch(appearance, Trait.SKIN_TONE).argb();
    }
}
