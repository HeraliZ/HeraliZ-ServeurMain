package fr.heraliz.airstrike.client;

import fr.heraliz.airstrike.client.fx.Deafen;
import fr.heraliz.airstrike.client.fx.FxQuality;
import fr.heraliz.airstrike.client.fx.NueeRendu;
import fr.heraliz.airstrike.client.fx.Recettes;
import fr.heraliz.airstrike.client.fx.Traces;
import fr.heraliz.airstrike.network.ImpactPacket;
import fr.heraliz.airstrike.registry.ModSounds;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.phys.Vec3;

/**
 * Client side of every impact: picture ({@link Recettes}, drawn by {@link NueeRendu}), scorched earth ({@link Traces}), sounds that arrive after the
 * light, camera shake that arrives with the sound. 26/12 : tout est refait ; une bombe donnait 150 particules de Minecraft, elle en donne
 * maintenant 60 à 90 dans la nuée, dessinées en une fois.
 */
public final class ImpactFx {
    private static final RandomSource R = RandomSource.create();
    /** Vitesse du son (blocs par tick) : le bruit et le souffle arrivent après l'éclair. */
    private static final double SON = 17.0;

    /** Derniers impacts dessinés : place et tick du monde. */
    private static final double[] LIEUX = new double[16 * 3];
    private static final long[] QUAND = new long[16];
    private static int suivant;

    private ImpactFx() {
    }

    private static void retenir(ClientLevel level, Vec3 p) {
        int i = suivant++ & 15;
        LIEUX[i * 3] = p.x;
        LIEUX[i * 3 + 1] = p.y;
        LIEUX[i * 3 + 2] = p.z;
        QUAND[i] = level.getGameTime() + 1;
    }

    /** Une de nos frappes vient-elle d'exploser ici ? Son image et son bruit sont déjà lancés : ceux de Minecraft ne s'y ajoutent pas. */
    public static boolean dessinee(net.minecraft.world.level.Level level, double x, double y, double z) {
        long t = level.getGameTime() + 1;
        for (int i = 0; i < 16; i++) {
            if (QUAND[i] == 0 || Math.abs(t - QUAND[i]) > 10) continue;
            double dx = LIEUX[i * 3] - x, dy = LIEUX[i * 3 + 1] - y, dz = LIEUX[i * 3 + 2] - z;
            if (dx * dx + dy * dy + dz * dz < 1.0) return true;
        }
        return false;
    }

    private static void sound(SoundEvent e, Vec3 p, float volume, float pitch, int delay) {
        SimpleSoundInstance s = new SimpleSoundInstance(e.getLocation(), SoundSource.BLOCKS, volume, pitch, R, false, 0,
                SoundInstance.Attenuation.LINEAR, p.x, p.y, p.z, false);
        if (delay > 0) Minecraft.getInstance().getSoundManager().playDelayed(s, delay);
        else Minecraft.getInstance().getSoundManager().play(s);
    }

    public static void play(ImpactPacket pkt) {
        Minecraft mc = Minecraft.getInstance();
        ClientLevel level = mc.level;
        if (level == null) return;
        Vec3 p = new Vec3(pkt.x, pkt.y, pkt.z);
        double dist = mc.gameRenderer.getMainCamera().getPosition().distanceTo(p);
        int delai = (int) Math.min(80, dist / SON);
        float q = FxQuality.at(dist);
        boolean pres = dist < 150;
        if (!NueeRendu.pret()) {
            secours(level, p, pkt.kind);
        } else {
            int avant = NueeRendu.NUEE.nombre(), terre = NueeRendu.terre(level, p.x, p.y, p.z);
            image(level, p, pkt.kind, pkt.power, dist, q, pres, terre);
            retenir(level, p);
            FxQuality.depense(NueeRendu.NUEE.nombre() - avant);
        }
        switch (pkt.kind) {
            case ImpactPacket.BOMB -> bruit(p, 1.0f, dist, delai, 0);
            case ImpactPacket.HEAVY -> bruit(p, 2.1f, dist, delai, 0);
            case ImpactPacket.SMALL -> bruit(p, 0.5f, dist, delai, 0);
            case ImpactPacket.CRASH -> {
                // les cinq temps de Recettes.ecrasement
                bruit(p, 1.4f, dist, delai, 0);
                bruit(p, 2.4f, dist, delai, 4);
                bruit(p, 0.9f, dist, delai, 13);
                for (int i = 0; i < 4; i++) bruit(p, 0.45f, dist, delai, 21 + i * 8);
                bruit(p, 1.5f, dist, delai, 38);
            }
            case ImpactPacket.NAPALM -> {
                if (dist < 90) sound(ModSounds.EXPLOSION_NEAR.get(), p, 2.5f, 1.2f, delai);
                if (dist > 25) sound(ModSounds.EXPLOSION_FAR.get(), p, 4.0f, 1.1f, delai);
                CameraShake.add((float) Math.max(0.0, 1.0 - dist / 60.0) * 0.5f, delai);
                Deafen.hit((float) (0.7 * (1.0 - dist / 16.0)));
            }
            case ImpactPacket.CANISTER -> sound(ModSounds.CANISTER_POP.get(), p, 2.0f, 0.7f, delai);
            case ImpactPacket.BULLET -> {
                if (R.nextInt(2) == 0) sound(ModSounds.BULLET_IMPACT.get(), p, 1.5f, 0.8f + R.nextFloat() * 0.4f, 0);
                if (dist < 40) CameraShake.add(0.05f);
            }
            case ImpactPacket.CRATE_LAND -> {
                if (dist < 50) CameraShake.add(0.22f);
            }
            default -> {
            }
        }
    }

    private static void image(ClientLevel level, Vec3 p, byte kind, float power, double dist, float q, boolean pres, int terre) {
        var n = NueeRendu.NUEE;
        // au sol (pas une explosion en l'air) : terre brûlée, un moment
        boolean auSol = dist < 170 && Math.abs(NueeRendu.sol(level, p.x, p.z) - p.y) < 2.5;
        switch (kind) {
            case ImpactPacket.BOMB -> {
                Recettes.explosion(n, p.x, p.y, p.z, 1.0f, q, terre, pres);
                if (auSol) Traces.brulure(level, p.x, p.y, p.z, 4.2f, 0.85f, 1400, -1);
                NueeRendu.foyer(p.x, p.y + 1.5, p.z, 5f, 1.3f);
            }
            case ImpactPacket.HEAVY -> {
                Recettes.explosion(n, p.x, p.y, p.z, 2.1f, q, terre, pres);
                if (auSol) Traces.brulure(level, p.x, p.y, p.z, 7.5f, 0.9f, 1800, -1);
                NueeRendu.foyer(p.x, p.y + 2.5, p.z, 9f, 1.8f);
            }
            case ImpactPacket.SMALL -> {
                Recettes.explosion(n, p.x, p.y, p.z, 0.5f, q, terre, pres);
                if (auSol) Traces.brulure(level, p.x, p.y, p.z, 2.2f, 0.7f, 900, -1);
                NueeRendu.foyer(p.x, p.y + 1, p.z, 3f, 0.9f);
            }
            case ImpactPacket.CRASH -> {
                // le sens du nez est dans « power » (degrés, comme un lacet) : la terre part devant
                float a = power * Mth.DEG_TO_RAD;
                Recettes.ecrasement(n, p.x, p.y, p.z, -Mth.sin(a), Mth.cos(a), q, terre, pres);
                NueeRendu.foyer(p.x, p.y + 3, p.z, 11f, 2.2f);
                HelicoEffets.eclatement(p, power, dist);
            }
            case ImpactPacket.NAPALM -> {
                Recettes.napalm(n, p.x, p.y, p.z, q, pres);
                NueeRendu.foyer(p.x, p.y + 1.5, p.z, 7f, 1.6f);
            }
            case ImpactPacket.POP -> Recettes.ouverture(n, p.x, p.y, p.z, q);
            case ImpactPacket.CANISTER -> Recettes.conteneur(n, p.x, p.y, p.z, q, terre);
            case ImpactPacket.BULLET -> Recettes.obus(n, p.x, p.y, p.z, q, terre, dist < 100);
            case ImpactPacket.CRATE_LAND -> Recettes.caisse(n, p.x, p.y, p.z, q, terre);
            default -> {
            }
        }
    }

    /** Craquement tout près, grondement au loin, souffle : ensemble, à la vitesse du son ; {@code plus} : ticks après le premier éclair. */
    private static void bruit(Vec3 p, float s, double dist, int delai, int plus) {
        int d = delai + plus;
        if (dist < 90) sound(ModSounds.EXPLOSION_NEAR.get(), p, 3.0f * s + 1.0f, 0.9f + R.nextFloat() * 0.2f, d);
        if (dist > 25 && (plus == 0 || s > 0.8f)) sound(ModSounds.EXPLOSION_FAR.get(), p, 6.0f, 0.85f + R.nextFloat() * 0.3f - (s > 1.2f ? 0.15f : 0f), d);
        CameraShake.add((float) Math.max(0.0, 1.0 - dist / (70.0 * s + 20.0)) * 0.9f * s, d);
        if (plus == 0 || s > 1.2f) Deafen.hit((float) (1.0 - dist / (10.0 + 14.0 * s)));
    }

    /** Programme de dessin absent : les explosions de Minecraft, sans plus. */
    private static void secours(ClientLevel level, Vec3 p, byte kind) {
        if (kind == ImpactPacket.BULLET || kind == ImpactPacket.CANISTER || kind == ImpactPacket.CRATE_LAND) {
            level.addParticle(ParticleTypes.POOF, p.x, p.y + 0.2, p.z, 0, 0.05, 0);
        } else {
            level.addParticle(ParticleTypes.EXPLOSION_EMITTER, p.x, p.y + 1, p.z, 0, 0, 0);
        }
    }
}
