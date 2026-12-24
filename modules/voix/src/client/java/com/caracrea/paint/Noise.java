package com.caracrea.paint;

/** Deterministic hash and value noise, so every client paints identical skins. */
public final class Noise {
    private Noise() {
    }

    /** White noise in [0, 1) for an integer cell. */
    public static float hash(int x, int y, long seed) {
        long h = seed ^ (x * 0x9E3779B97F4A7C15L) ^ (y * 0xC2B2AE3D27D4EB4FL);
        h = (h ^ (h >>> 30)) * 0xBF58476D1CE4E5B9L;
        h = (h ^ (h >>> 27)) * 0x94D049BB133111EBL;
        h ^= h >>> 31;
        return (h >>> 40) / (float) (1L << 24);
    }

    /** White noise in [-1, 1). */
    public static float signed(int x, int y, long seed) {
        return hash(x, y, seed) * 2 - 1;
    }

    /** Côté de la table du bruit lissé, et nombre de ses cases par cellule de bruit. */
    private static final int TABLE = 256;
    private static final int CASES = 16;
    private static final float[] LISSE = new float[TABLE * TABLE];

    static {
        int cellules = TABLE / CASES;
        for (int y = 0; y < TABLE; y++) {
            int y0 = y / CASES;
            float ty = fade((y % CASES + 0.5F) / CASES);
            for (int x = 0; x < TABLE; x++) {
                int x0 = x / CASES;
                float tx = fade((x % CASES + 0.5F) / CASES);
                float a = hash(x0, y0, 71);
                float b = hash((x0 + 1) % cellules, y0, 71);
                float c = hash(x0, (y0 + 1) % cellules, 71);
                float d = hash((x0 + 1) % cellules, (y0 + 1) % cellules, 71);
                float top = a + (b - a) * tx;
                LISSE[y * TABLE + x] = top + (c + (d - c) * tx - top) * ty;
            }
        }
    }

    /**
     * Smooth value noise in [0, 1]; {@code scale} is the size of a cell. Lu dans une table calculée une fois (décalée selon
     * la graine) : le bruit est partout dans la peinture, c'est lui qui en faisait le temps.
     */
    public static float smooth(float x, float y, float scale, long seed) {
        float k = CASES / scale;
        long h = (seed ^ (seed >>> 29)) * 0x9E3779B97F4A7C15L;
        int ix = (int) (x * k + 65536) + (int) (h >>> 40) & TABLE - 1;
        int iy = (int) (y * k + 65536) + (int) (h >>> 52) & TABLE - 1;
        return LISSE[iy * TABLE + ix];
    }

    /** Two octaves of smooth noise, in [0, 1]. */
    public static float fbm(float x, float y, float scale, long seed) {
        return (smooth(x, y, scale, seed) * 2 + smooth(x, y, scale / 2, seed + 77)) / 3;
    }

    private static float fade(float t) {
        return t * t * (3 - 2 * t);
    }
}
