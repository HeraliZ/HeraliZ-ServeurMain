package fr.heraliz.evenements.client;

import fr.heraliz.evenements.Sons;
import fr.heraliz.evenements.convoi.EtatConvoi;
import fr.heraliz.evenements.convoi.EtatsConvoi;
import fr.heraliz.evenements.convoi.Trajets;
import fr.heraliz.evenements.convoi.Vehicule;
import fr.heraliz.evenements.reseau.Reseau;
import fr.heraliz.evenements.soldats.Heure;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;

/**
 * Bruits, poussière et fumées du convoi (26/12) : le grondement s'entend avant de voir les véhicules, le moteur de près, la
 * poussière derrière les roues, la fumée d'un véhicule touché ou brûlé, les explosions, les fumigènes. Quelques particules par
 * tick au plus, seulement près du joueur.
 */
final class ConvoiAmbiance {
    private ConvoiAmbiance() {
    }

    private static final RandomSource ALEA = RandomSource.create();
    private static final Trajets.Place P = new Trajets.Place();
    private static final double[] T = new double[3], O = new double[3];
    /** Moteurs qui tournent : clé convoi × 16 + véhicule, + 8 pour le grondement lointain du premier. */
    private static final Map<Integer, Moteur> MOTEURS = new HashMap<>();

    private record Fumigene(double x, double y, double z, long fin) {
    }

    private static final List<Fumigene> FUMIGENES = new ArrayList<>();

    static void vider() {
        for (Moteur m : MOTEURS.values()) m.couper();
        MOTEURS.clear();
        FUMIGENES.clear();
    }

    static void tick(Minecraft mc, ClientLevel l) {
        if (mc.player == null) return;
        for (EtatConvoi e : EtatsConvoi.tous(true)) {
            for (int i = 0; i < e.membres.length; i++) {
                cle(mc, e, i, false);
                if (i == 0) cle(mc, e, i, true);
                vehicule(mc, l, e, i);
            }
        }
        for (Iterator<Fumigene> it = FUMIGENES.iterator(); it.hasNext(); ) {
            Fumigene f = it.next();
            if (l.getGameTime() > f.fin) {
                it.remove();
                continue;
            }
            for (int k = 0; k < 2; k++) {
                double a = ALEA.nextDouble() * Math.PI * 2, r = ALEA.nextDouble() * 1.6;
                l.addAlwaysVisibleParticle(ParticleTypes.CAMPFIRE_COSY_SMOKE, true, f.x + Math.cos(a) * r, f.y + 0.2 + ALEA.nextDouble() * 1.6, f.z + Math.sin(a) * r, Math.cos(a) * 0.02, 0.012, Math.sin(a) * 0.02);
            }
        }
    }

    private static void cle(Minecraft mc, EtatConvoi e, int i, boolean loin) {
        int k = e.id * 16 + i + (loin ? 8 : 0);
        Moteur m = MOTEURS.get(k);
        if (m != null && !m.isStopped()) return;
        if (e.membres[i].etat == EtatConvoi.DETRUIT) return;
        e.placer(i, Heure.de(mc.level), P, T);
        double portee = loin ? 190 : 64;
        if (mc.player.distanceToSqr(P.x, P.y, P.z) > portee * portee) return;
        m = new Moteur(e.id, i, loin);
        MOTEURS.put(k, m);
        mc.getSoundManager().play(m);
    }

    private static void vehicule(Minecraft mc, ClientLevel l, EtatConvoi e, int i) {
        EtatConvoi.Membre m = e.membres[i];
        double t = Heure.de(l);
        e.placer(i, t, P, T);
        double d2 = mc.player.distanceToSqr(P.x, P.y, P.z);
        if (d2 > 110 * 110) return;
        Vehicule v = m.type;
        if (m.etat == EtatConvoi.DETRUIT) {
            if ((l.getGameTime() + i) % 3 == 0) point(l, ParticleTypes.CAMPFIRE_SIGNAL_SMOKE, v.avant * 0.45, 1.2, 0, 0.5, 0.05);
            if (ALEA.nextInt(4) == 0) point(l, ParticleTypes.FLAME, (ALEA.nextDouble() - 0.4) * v.avant, 1.1, 0, 0.9, 0.02);
            return;
        }
        if (m.etat == EtatConvoi.FUME && ALEA.nextInt(3) == 0) point(l, ParticleTypes.LARGE_SMOKE, v.avant * 0.6, 1.3, 0, 0.35, 0.05);
        if (d2 > 48 * 48) return;
        double vit = e.allure.vitesse(t);
        if (vit > 0.06 && ALEA.nextInt(3) == 0) {
            // poussière derrière les roues arrière, de la couleur du sol
            int c = ALEA.nextBoolean() ? 1 : -1;
            P.versMonde(-v.arriere + 0.3, 0.1, c * 0.95, O);
            l.addParticle(ParticleTypes.POOF, O[0], O[1], O[2], (ALEA.nextDouble() - 0.5) * 0.04, 0.03, (ALEA.nextDouble() - 0.5) * 0.04);
        }
        if (ALEA.nextInt(vit > 0.06 ? 3 : 9) == 0) point(l, ParticleTypes.SMOKE, -v.arriere, 0.55, 0.6, 0.05, 0.02);
    }

    private static void point(ClientLevel l, ParticleOptions p, double x, double y, double z, double ecart, double monte) {
        P.versMonde(x + (ALEA.nextDouble() - 0.5) * ecart, y, z + (ALEA.nextDouble() - 0.5) * ecart * 1.6, O);
        l.addAlwaysVisibleParticle(p, true, O[0], O[1], O[2], 0, monte, 0);
    }

    /** Bouche de l'arme de tourelle (devant le pivot, au-dessus) : 4×4, blindé. */
    private static final double[][] BOUCHES = {{1.45, 0.28}, {0, 0}, {2.55, 0.22}};

    /** Un tireur de toit vient de tirer : TaCZ ne dessine de flamme que sur une arme tenue en main, pas sur celle du véhicule. */
    static void tir(com.tacz.guns.api.event.common.GunFireEvent e) {
        if (e.getLogicalSide().isServer() || !(e.getShooter() instanceof fr.heraliz.evenements.soldats.Soldat s) || !(s.support() instanceof fr.heraliz.evenements.convoi.SupportVehicule v)) return;
        Vehicule q = v.vehicule();
        if (q.tourelle == null || !(s.level() instanceof ClientLevel l)) return;
        double[] b = BOUCHES[q.ordinal()];
        net.minecraft.world.phys.Vec3 p = v.versMonde(q.tourelle[0], q.tourelle[1] + b[1], 0, Heure.de(l));
        double a = Math.toRadians(s.yHeadRot), dx = -Math.sin(a), dz = Math.cos(a), x = p.x + dx * b[0], z = p.z + dz * b[0];
        l.addAlwaysVisibleParticle(ParticleTypes.FLAME, true, x, p.y, z, dx * 0.12, 0.01, dz * 0.12);
        l.addAlwaysVisibleParticle(ParticleTypes.CRIT, true, x + dx * 0.2, p.y, z + dz * 0.2, dx * 0.5, 0, dz * 0.5);
        if (ALEA.nextInt(3) == 0) l.addParticle(ParticleTypes.SMOKE, x, p.y, z, dx * 0.05, 0.03, dz * 0.05);
    }

    static void effet(ClientLevel l, Reseau.Effet e) {
        double x = e.x(), y = e.y(), z = e.z();
        if (e.genre() == Reseau.Effet.FUMIGENE) {
            FUMIGENES.add(new Fumigene(x, y, z, l.getGameTime() + 240));
            l.playLocalSound(x, y, z, SoundEvents.FIRE_EXTINGUISH, SoundSource.HOSTILE, 1.4f, 0.7f, false);
            return;
        }
        boolean gros = e.genre() == Reseau.Effet.EXPLOSION;
        l.playLocalSound(x, y, z, SoundEvents.GENERIC_EXPLODE, SoundSource.HOSTILE, gros ? 9f : 4f, gros ? 0.62f : 1.05f, true);
        l.addAlwaysVisibleParticle(gros ? ParticleTypes.EXPLOSION_EMITTER : ParticleTypes.EXPLOSION, true, x, y, z, 0, 0, 0);
        int n = gros ? 46 : 14;
        for (int i = 0; i < n; i++) {
            double a = ALEA.nextDouble() * Math.PI * 2, h = ALEA.nextDouble(), r = (gros ? 0.34 : 0.2) * (0.4 + ALEA.nextDouble() * 0.6), vx = Math.cos(a) * r * (1 - h * 0.6), vz = Math.sin(a) * r * (1 - h * 0.6);
            l.addAlwaysVisibleParticle(i % 3 == 0 ? ParticleTypes.FLAME : ParticleTypes.LARGE_SMOKE, true, x, y, z, vx, h * r * 1.5, vz);
            if (gros && i % 5 == 0) l.addAlwaysVisibleParticle(ParticleTypes.LAVA, true, x, y + 0.4, z, 0, 0, 0);
            if (gros && i % 6 == 0) l.addAlwaysVisibleParticle(ParticleTypes.CAMPFIRE_SIGNAL_SMOKE, true, x + vx * 4, y + h, z + vz * 4, vx * 0.12, 0.06 + h * 0.05, vz * 0.12);
        }
    }

    /** Bruit de moteur accroché à un véhicule. */
    private static final class Moteur extends AbstractTickableSoundInstance {
        private final int convoi, rang;
        private final boolean loin;
        private final Trajets.Place place = new Trajets.Place();
        private final double[] travail = new double[3];
        private int age;

        Moteur(int convoi, int rang, boolean loin) {
            super(loin ? Sons.MOTEUR_LOIN.get() : Sons.MOTEUR.get(), SoundSource.NEUTRAL, SoundInstance.createUnseededRandom());
            this.convoi = convoi;
            this.rang = rang;
            this.loin = loin;
            this.looping = true;
            this.delay = 0;
            this.volume = 0.01f;
            this.attenuation = Attenuation.NONE;       // le volume est calculé ici : portée plus longue que les bruits du jeu
            tick();
        }

        void couper() {
            stop();
        }

        @Override
        public boolean canStartSilent() {
            return true;
        }

        @Override
        public void tick() {
            Minecraft mc = Minecraft.getInstance();
            EtatConvoi e = EtatsConvoi.de(true, convoi);
            if (e == null || mc.level == null || mc.player == null || e.membres[rang].etat == EtatConvoi.DETRUIT) {
                stop();
                return;
            }
            double t = Heure.de(mc.level);
            e.placer(rang, t, place, travail);
            x = place.x;
            y = place.y + 1;
            z = place.z;
            double d = Math.sqrt(mc.gameRenderer.getMainCamera().getPosition().distanceToSqr(x, y, z)), v = e.allure.vitesse(t), portee = loin ? 185 : 58;
            if (d > portee + 12) {
                stop();
                return;
            }
            float k = (float) Mth.clamp(1 - d / portee, 0, 1), monte = Math.min(1f, ++age / 20f), regime = (float) Mth.clamp(v / 0.36, 0, 1.5);
            volume = monte * (loin ? k * k * (0.25f + 0.45f * regime) * (float) Mth.clamp((d - 20) / 30, 0.15, 1) : k * k * (0.45f + 0.4f * regime));
            pitch = (e.membres[rang].type == Vehicule.QUATRE ? 1.12f : e.membres[rang].type == Vehicule.BLINDE ? 0.82f : 0.92f) * (0.72f + 0.36f * regime);
        }
    }
}
