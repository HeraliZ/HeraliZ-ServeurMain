package fr.heraliz.airstrike.client;

import fr.heraliz.airstrike.client.fx.FxQuality;
import fr.heraliz.airstrike.client.fx.NueeRendu;
import fr.heraliz.airstrike.client.fx.Recettes;
import fr.heraliz.airstrike.client.fx.Reglage;
import fr.heraliz.airstrike.client.fx.Traces;
import fr.heraliz.airstrike.entity.EffectCloudEntity;
import fr.heraliz.airstrike.particle.SmokeBudget;
import fr.heraliz.airstrike.particle.SmokeParticleOptions;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;

/**
 * Ce qu'on voit des zones qui durent ({@link EffectCloudEntity} : écran de fumée, gaz, napalm, fumée de signal), à chaque tick. 26/12 : sorti du
 * code commun. Écran de fumée et gaz : mêmes bouffées en nombre, en taille et en opacité qu'avant, quel que soit le réglage des particules (ils
 * cachent autant pour tous) ; feu et fumées de l'épave : langues de feu, colonne noire, terre brûlée.
 */
final class Nuages {
    private static final RandomSource R = RandomSource.create();
    /** Fumée noire de l'épave ({@code HelicopterWreckServeur.FUMEE}). */
    private static final int NOIRE = 0x1E1B19;
    /** Fumée de signal d'une frappe de gaz ({@code StrikeType.GAS}). */
    private static final int VERT_GAZ = 0x9ACD32;

    private Nuages() {
    }

    static void emettre(EffectCloudEntity e) {
        float k = e.intensity();
        if (k <= 0.01f || !(e.level() instanceof ClientLevel l) || Reglage.fige()) return;
        int genre = e.getKind(), age = e.getAge();
        double x = e.getX(), y = e.getY(), z = e.getZ();
        boolean ecran = genre == EffectCloudEntity.SMOKE || genre == EffectCloudEntity.GAS;
        float q = ecran ? FxQuality.gameplay(x, y, z) : FxQuality.at(x, y, z);
        float gros = FxQuality.grow(q), budget = SmokeBudget.factor() * q, r = e.effectiveRadius();
        switch (genre) {
            case EffectCloudEntity.SMOKE -> {
                // few big puffs: the cloud stays opaque while costing a fraction of the fill rate
                if (R.nextFloat() < 0.42f * budget) {
                    int gris = 0xC4 + R.nextInt(0x24), c = gris << 16 | gris << 8 | Math.min(255, gris + 6);
                    bouffee(l, e, r * 0.9f, 0.6 + R.nextFloat() * 3.6, c, (4.2f + R.nextFloat() * 2.6f) * gros, 200 + R.nextInt(80), 0.01f, 0.95f * k, 0.03f);
                }
                if (age < 300 && age % 3 == 0) {
                    // dense jet from the canister itself
                    l.addParticle(SmokeParticleOptions.of(0xF0F0F0, 1.5f, 45, 0.12f, 0.95f), x, y + 0.3, z, (R.nextFloat() - 0.5f) * 0.12f, 0.18f, (R.nextFloat() - 0.5f) * 0.12f);
                }
            }
            case EffectCloudEntity.GAS -> {
                if (R.nextFloat() < 0.36f * budget) {
                    int c = melange(e.getColor(), 0x5C6140, 0.62f + R.nextFloat() * 0.38f);
                    bouffee(l, e, r, 0.3 + R.nextFloat() * 1.2, c, (3.6f + R.nextFloat() * 3.0f) * gros, 150 + R.nextInt(70), 0.003f, 0.78f * k, 0.02f);
                }
                if (age < 240 && age % 4 == 0) {
                    l.addParticle(SmokeParticleOptions.of(0x8E9364, 1.2f, 40, 0.08f, 0.8f), x, y + 0.3, z, (R.nextFloat() - 0.5f) * 0.1f, 0.12f, (R.nextFloat() - 0.5f) * 0.1f);
                }
            }
            case EffectCloudEntity.NAPALM -> feu(l, e, k, q, budget, r, x, y, z);
            case EffectCloudEntity.MARKER -> {
                if (age % 2 != 0) return;
                if (e.getColor() == NOIRE && NueeRendu.pret()) {
                    // la grande colonne : une bouffée épaisse tous les six ticks (au lieu de deux plus légères), la même épaisseur pour trois fois moins de couches
                    if (age % 6 == 0 && R.nextFloat() < Math.max(0.6f, q)) Recettes.fumeeDeFeu(NueeRendu.NUEE, x + R.nextGaussian() * 0.35, y + 1.1, z + R.nextGaussian() * 0.35, 2.8f * gros, 0.35f, 150 + R.nextInt(40));
                    return;
                }
                // le vert du gaz sortait fluo en plein soleil
                int teinte = e.getColor() == VERT_GAZ ? 0x3F5F22 : e.getColor();
                l.addParticle(SmokeParticleOptions.of(teinte, 1.2f + R.nextFloat() * 0.8f, 90 + R.nextInt(40), 0.11f, 0.95f * k), x + (R.nextFloat() - 0.5f) * 0.3, y + 0.2,
                        z + (R.nextFloat() - 0.5f) * 0.3, 0.012f + (R.nextFloat() - 0.5f) * 0.02f, 0.1f, 0.006f + (R.nextFloat() - 0.5f) * 0.02f);
                if (age % 5 == 0) l.addParticle(ParticleTypes.FLAME, x, y + 0.1, z, 0, 0.02, 0);
            }
            default -> {
            }
        }
    }

    /** Nappe de feu : langues de feu posées sur le vrai sol, plus hautes au milieu, fumée grasse, terre brûlée dessous. */
    private static void feu(ClientLevel l, EffectCloudEntity e, float k, float q, float budget, float r, double x, double y, double z) {
        if (!NueeRendu.pret()) {
            for (int i = 0; i < 2; i++) l.addParticle(ParticleTypes.FLAME, x + R.nextGaussian() * r * 0.5, y + 0.2, z + R.nextGaussian() * r * 0.5, 0, 0.06, 0);
            return;
        }
        double d2 = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition().distanceToSqr(x, y, z);
        if (!Traces.liee(e.getId()) && d2 < 128 * 128 && !Traces.couverte(x, z, r)) Traces.brulure(l, x, y, z, r * 1.15f, 0.9f, 0, e.getId());
        float n = 1.2f * q * k;
        for (int i = 0, m = (int) n + (R.nextFloat() < n - (int) n ? 1 : 0); i < m; i++) {
            double a = R.nextFloat() * Math.PI * 2, d = r * 0.95 * Math.sqrt(R.nextFloat()), fx = x + Math.cos(a) * d, fz = z + Math.sin(a) * d;
            float s = NueeRendu.sol(l, fx, fz);
            if (Math.abs(s - y) > 2.5) s = (float) y;
            Recettes.flamme(NueeRendu.NUEE, fx, s - 0.05, fz, (1.3f + 1.4f * R.nextFloat()) * (1.3f - 0.6f * (float) (d / r)) * (0.5f + 0.5f * k), true);
        }
        if (R.nextFloat() < 0.18f * k * budget) {
            double a = R.nextFloat() * Math.PI * 2, d = r * 0.6 * Math.sqrt(R.nextFloat());
            Recettes.fumeeDeFeu(NueeRendu.NUEE, x + Math.cos(a) * d, y + 1.2, z + Math.sin(a) * d, 1.15f * FxQuality.grow(q), 0.9f, 50 + R.nextInt(30));
        }
        if (d2 < 48 * 48 && R.nextFloat() < 0.25f) Recettes.etincelles(NueeRendu.NUEE, x + R.nextGaussian() * r * 0.4, y + 0.4, z + R.nextGaussian() * r * 0.4, 0.35f, 1, 0.9f, 0);
        NueeRendu.foyer(x, y + 0.8, z, r * 0.8f, 0.55f * k * (0.85f + 0.15f * Mth.sin(e.getAge() * 0.8f)));
    }

    private static void bouffee(ClientLevel l, EffectCloudEntity e, float r, double haut, int couleur, float taille, int vie, float monte, float opaque, float ecart) {
        double a = R.nextDouble() * Math.PI * 2, d = r * Math.sqrt(R.nextDouble());
        l.addParticle(SmokeParticleOptions.of(couleur, taille, vie, monte, opaque), e.getX() + Math.cos(a) * d, e.getY() + haut, e.getZ() + Math.sin(a) * d, (R.nextFloat() - 0.5f) * ecart, 0,
                (R.nextFloat() - 0.5f) * ecart);
    }

    private static int melange(int a, int b, float t) {
        int r = (int) Mth.lerp(t, a >> 16 & 255, b >> 16 & 255), g = (int) Mth.lerp(t, a >> 8 & 255, b >> 8 & 255);
        return r << 16 | g << 8 | (int) Mth.lerp(t, a & 255, b & 255);
    }
}
