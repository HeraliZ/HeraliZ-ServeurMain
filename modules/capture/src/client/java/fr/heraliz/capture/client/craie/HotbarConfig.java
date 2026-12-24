package fr.heraliz.capture.client.craie;

/** Réglages d'origine de l'ancienne barre à la craie (essai seulement). */
final class HotbarConfig {
    record Valeur<T>(T v) {
        T get() {
            return v;
        }
    }

    static final Valeur<Boolean> ENABLED = new Valeur<>(true), BLOOD = new Valeur<>(true), NUMBERS = new Valeur<>(true), DIM_WHEN_IDLE = new Valeur<>(true);
    static final Valeur<Integer> SKEW = new Valeur<>(12), SPACING = new Valeur<>(2);

    private HotbarConfig() {
    }

    static int frameColor() {
        return 0x4A4844;
    }

    static int bloodColor() {
        return 0x8E1111;
    }
}
