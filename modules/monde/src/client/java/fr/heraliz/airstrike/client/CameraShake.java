package fr.heraliz.airstrike.client;

import net.minecraft.util.Mth;
import net.minecraftforge.client.event.ViewportEvent;

/**
 * Trauma based camera shake (explosions, low pass of the jet). 26/12 : une secousse peut attendre son heure ({@link #add(float, int)}) : le souffle
 * d'une explosion lointaine arrive avec son bruit, pas avec son éclair.
 */
public final class CameraShake {
    private static final int ATTENTE = 16;
    private static float trauma;
    private static float time;
    /** Secousses en route : force et ticks restants (0 : case libre). */
    private static final float[] FORCES = new float[ATTENTE];
    private static final int[] DELAIS = new int[ATTENTE];
    private static int enRoute;

    private CameraShake() {
    }

    public static void add(float amount) {
        trauma = Math.min(1.2f, trauma + amount);
    }

    public static void add(float amount, int delai) {
        if (amount <= 0.01f) return;
        if (delai <= 0) {
            add(amount);
            return;
        }
        for (int i = 0; i < ATTENTE; i++) {
            if (DELAIS[i] > 0) continue;
            DELAIS[i] = delai;
            FORCES[i] = amount;
            enRoute++;
            return;
        }
    }

    public static void tick() {
        if (enRoute > 0) {
            for (int i = 0; i < ATTENTE; i++) {
                if (DELAIS[i] > 0 && --DELAIS[i] == 0) {
                    enRoute--;
                    add(FORCES[i]);
                }
            }
        }
        trauma = Math.max(0f, trauma * 0.9f - 0.005f);
        time += 1f;
    }

    public static void apply(ViewportEvent.ComputeCameraAngles event) {
        if (trauma <= 0.001f) return;
        float s = trauma * trauma;
        float t = (float) (time + event.getPartialTick());
        float yaw = (Mth.sin(t * 1.9f) + Mth.sin(t * 3.7f + 1.3f) * 0.5f) * 2.2f * s;
        float pitch = (Mth.sin(t * 2.3f + 0.7f) + Mth.sin(t * 4.1f + 2.1f) * 0.5f) * 2.2f * s;
        float roll = (Mth.sin(t * 1.6f + 2.9f)) * 3.0f * s;
        event.setYaw(event.getYaw() + yaw);
        event.setPitch(event.getPitch() + pitch);
        event.setRoll(event.getRoll() + roll);
    }
}
