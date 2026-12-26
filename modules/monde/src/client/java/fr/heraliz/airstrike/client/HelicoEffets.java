package fr.heraliz.airstrike.client;

import fr.heraliz.airstrike.client.fx.FxQuality;
import fr.heraliz.airstrike.client.fx.Morceaux;
import fr.heraliz.airstrike.client.fx.Nuee;
import fr.heraliz.airstrike.client.fx.NueeRendu;
import fr.heraliz.airstrike.client.fx.Recettes;
import fr.heraliz.airstrike.client.fx.Traces;
import fr.heraliz.airstrike.client.model.GeoModel;
import fr.heraliz.airstrike.client.model.ModModels;
import fr.heraliz.airstrike.entity.Helicopter;
import fr.heraliz.airstrike.entity.HelicopterWreck;
import fr.heraliz.airstrike.registry.ModSounds;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.phys.Vec3;

/**
 * La fin de l'hélicoptère, chez le joueur (26/12) : fumée qui s'épaissit à mesure qu'il perd ses points de vie, feu des moteurs, puis la chute :
 * rotor de queue arraché, vrille, morceaux qui se détachent, sillon labouré à l'arrivée, et l'épave qui brûle. L'explosion elle-même :
 * {@code Recettes.ecrasement}, lancée par le paquet du serveur. Règles du jeu inchangées : seulement des images et des sons.
 */
final class HelicoEffets {
    private static final RandomSource R = RandomSource.create();
    /** Au-delà : rien (le modèle est déjà petit). La fumée d'une chute se voit de plus loin. */
    private static final double MAX = 200, MAX_CHUTE = 320;
    private static final double[] OU = new double[3];
    /** Morceaux perdus pendant la chute, dans l'ordre. */
    private static final int[] PERTES = {Morceaux.PORTE, Morceaux.MISSILES, Morceaux.PANNEAU, Morceaux.ROUE, Morceaux.PANIER};

    private HelicoEffets() {
    }

    private static void ou(HelicoClient.Suivi s, double x, double y, double z) {
        Helicopter.versMonde(x, y, z, s.lacet, s.tangage, s.roulis, Helicopter.CENTRE, OU);
        OU[0] += s.x;
        OU[1] += s.y;
        OU[2] += s.z;
    }

    private static void son(SoundEvent e, double x, double y, double z, float volume, float hauteur, int delai) {
        SimpleSoundInstance s = new SimpleSoundInstance(e.getLocation(), SoundSource.HOSTILE, volume, hauteur, R, false, 0, SoundInstance.Attenuation.LINEAR, x, y, z, false);
        if (delai > 0) Minecraft.getInstance().getSoundManager().playDelayed(s, delai);
        else Minecraft.getInstance().getSoundManager().play(s);
    }

    /** Chaque tick, pour chaque hélicoptère connu (entité proche ou position reçue de loin). */
    static void enVol(HelicoClient.Suivi s) {
        boolean chute = s.phase == Helicopter.CHUTE;
        if (!chute && s.sante >= 0.75f || !NueeRendu.pret()) return;
        ClientLevel l = Minecraft.getInstance().level;
        if (l == null) return;
        double d = Math.sqrt(Minecraft.getInstance().gameRenderer.getMainCamera().getPosition().distanceToSqr(s.x, s.y, s.z));
        if (d > (chute ? MAX_CHUTE : MAX)) return;
        Nuee n = NueeRendu.NUEE;
        float q = FxQuality.at(d), gros = FxQuality.grow(q);
        if (chute) {
            tomber(s, l, n, d, q, gros);
            return;
        }
        // 0 à 75 % de vie, 1 presque abattu
        float mal = 1f - s.sante / 0.75f;
        int gris = (int) Mth.lerp(Math.min(1f, mal * 1.4f), 0x86, 0x1E), couleur = gris << 16 | gris << 8 | gris;
        for (int c = 0; c < 2; c++) {
            if (c == 0 && mal < 0.33f || R.nextFloat() > (0.28f + 0.72f * mal) * q) continue;   // d'abord un seul moteur
            double[] m = c == 0 ? Helicopter.MOTEUR_G : Helicopter.MOTEUR_D;
            ou(s, m[0], m[1], m[2]);
            int i = n.naitre(Nuee.BOUFFEE, Nuee.I_BOUFFEE + R.nextInt(8), Nuee.FUMEE, OU[0], OU[1], OU[2], s.vx * 0.55 + n.g() * 0.015, s.vy * 0.4 + 0.02, s.vz * 0.55 + n.g() * 0.015,
                    50 + R.nextInt(40) + (int) (40 * mal), true);
            n.taille(i, 0.5f * gros, (1.6f + 1.8f * mal) * gros, 0.05f).vol(i, 0.93f, -0.0012f, 1.5f).couleur(i, couleur, 0.38f + 0.45f * mal).fondu(i, 2f, 0.2f)
                    .tourne(i, n.r() * 6.28f, n.g() * 0.015f);
            if (s.sante < 0.25f) {
                n.chaleur(i, 1.1f, 6f);
                flammeMoteur(s, n, q);
            }
        }
        if (d < 110 && R.nextFloat() < mal * 0.22f) {
            ou(s, n.g() * 0.7, 2.4, n.g() * 1.6);
            Recettes.etincelles(n, OU[0], OU[1], OU[2], 0.35f, 2, 0.2f, 0);
        }
    }

    /** Flamme couchée par la vitesse, à la sortie du moteur dont la place vient d'être calculée. */
    private static void flammeMoteur(HelicoClient.Suivi s, Nuee n, float q) {
        for (int k = 0, m = Math.max(1, Math.round(2 * q)); k < m; k++) {
            int i = n.naitre(Nuee.BOUFFEE, Nuee.I_BOUFFEE + R.nextInt(8), Nuee.FUMEE, OU[0] + n.g() * 0.08, OU[1] + 0.05, OU[2] + n.g() * 0.08, s.vx * 0.82 + n.g() * 0.02, s.vy * 0.8 + 0.035, s.vz * 0.82 + n.g() * 0.02,
                    9 + R.nextInt(7), true);
            n.taille(i, 0.45f, 1.05f, 0.16f).vol(i, 0.95f, -0.003f, 0f).couleur(i, 0x2A1A10, 0.9f).chaleur(i, 1.28f, 8f).fondu(i, 1f, 0.35f).tourne(i, n.r() * 6.28f, n.g() * 0.05f);
        }
    }

    private static void tomber(HelicoClient.Suivi s, ClientLevel l, Nuee n, double d, float q, float gros) {
        if (!s.sansQueue) {
            // le coup de grâce : le rotor de queue saute, l'appareil part en vrille
            s.sansQueue = true;
            ou(s, 0.36, 3.72, 8.62);
            Recettes.detache(n, OU[0], OU[1], OU[2], 0.75f, q);
            double a = Math.toRadians(s.lacet), px = -Math.cos(a), pz = -Math.sin(a);
            Morceaux.lancer(Morceaux.ROTOR_QUEUE, OU[0], OU[1], OU[2], s.vx * 0.6 + px * 0.32, 0.42, s.vz * 0.6 + pz * 0.32, 0.5f, 46);
            Morceaux.lancer(Morceaux.PANNEAU, OU[0], OU[1] - 0.6, OU[2], s.vx * 0.5 - px * 0.2, 0.25, s.vz * 0.5 - pz * 0.2, 0.35f, 24);
            int delai = (int) Math.min(80, d / 17.0);
            if (d < 200) son(ModSounds.EXPLOSION_NEAR.get(), OU[0], OU[1], OU[2], 4f, 1.25f, delai);
            CameraShake.add((float) Math.max(0, 1 - d / 90) * 0.35f, delai);
            // les moteurs aussi
            ou(s, 0.9, 3.2, 1.2);
            Recettes.detache(n, OU[0], OU[1], OU[2], 0.9f, q);
        }
        // moteurs en feu : longue traînée noire le long du chemin fait ce tick
        for (int c = 0; c < 2; c++) {
            double[] m = c == 0 ? Helicopter.MOTEUR_G : Helicopter.MOTEUR_D;
            ou(s, m[0], m[1], m[2]);
            for (int k = 0, nb = Math.max(1, Math.round(2 * q)); k < nb; k++) {
                float f = (k + n.r()) / nb;
                int i = n.naitre(Nuee.BOUFFEE, Nuee.I_BOUFFEE + R.nextInt(8), Nuee.FUMEE, OU[0] - s.vx * f, OU[1] - s.vy * f, OU[2] - s.vz * f, s.vx * 0.25 + n.g() * 0.02, 0.03 + n.g() * 0.01,
                        s.vz * 0.25 + n.g() * 0.02, 95 + R.nextInt(60), false);
                n.taille(i, 0.9f * gros, (3.2f + 1.4f * n.r()) * gros, 0.05f).vol(i, 0.94f, -0.0014f, 1.6f).couleur(i, 0x1F1B18, 0.9f).chaleur(i, 1.15f, 6f + 4f * n.r()).fondu(i, 1f, 0.28f)
                        .tourne(i, n.r() * 6.28f, n.g() * 0.015f);
            }
            flammeMoteur(s, n, q);
        }
        NueeRendu.foyer(OU[0], OU[1], OU[2], 4f, 0.8f);
        if (d < 160) {
            // la queue sans rotor crache des étincelles
            ou(s, 0.2, 3.4, 8.4);
            Recettes.etincelles(n, OU[0], OU[1], OU[2], 0.55f, Math.max(1, Math.round(3 * q)), 0.3f, 0);
            Recettes.trainee(n, OU[0] - s.vx, OU[1] - s.vy, OU[2] - s.vz, OU[0], OU[1], OU[2], 0.8f);
        }
        // des morceaux partent, l'un après l'autre
        if (s.pertes < PERTES.length && s.chute > 0.14f + 0.16f * s.pertes) {
            int g = PERTES[s.pertes++], cote = (s.pertes & 1) == 0 ? 1 : -1;
            ou(s, 1.6 * cote, 1.8, 0.2);
            double a = Math.toRadians(s.lacet);
            Morceaux.lancer(g, OU[0], OU[1], OU[2], s.vx * 0.8 - Math.cos(a) * 0.24 * cote, 0.18 + 0.15 * n.r(), s.vz * 0.8 - Math.sin(a) * 0.24 * cote, 0.35f, 30);
            if (d < 130) Recettes.etincelles(n, OU[0], OU[1], OU[2], 0.6f, 6, 0.5f, 0);
        }
        // tout en bas : le nez touche et laboure
        float sol = NueeRendu.sol(l, s.x, s.z);
        if (s.chute > 0.75f && s.y - sol < 0.9 && Math.abs(s.vx) + Math.abs(s.vz) > 0.05 && d < 180) {
            double a = Math.toRadians(s.lacet), fx = -Math.sin(a), fz = Math.cos(a);
            int terre = NueeRendu.terre(l, s.x + fx * 3.5, sol, s.z + fz * 3.5);
            Recettes.labour(n, s.x + fx * 3.4, sol, s.z + fz * 3.4, fx, fz, q, terre);
            if (!s.touche) {
                s.touche = true;
                Recettes.caisse(n, s.x, sol, s.z, q, terre);
                int delai = (int) Math.min(60, d / 17.0);
                son(ModSounds.CRATE_LAND.get(), s.x, s.y, s.z, 6f, 0.55f, delai);
                CameraShake.add((float) Math.max(0, 1 - d / 80) * 0.7f, delai);
            } else {
                CameraShake.add((float) Math.max(0, 1 - d / 60) * 0.12f);
            }
        }
    }

    /** L'appareil éclate : pales brisées et tôles projetées. Appelé avec l'explosion ({@link ImpactFx}). */
    static void eclatement(Vec3 p, float lacet, double dist) {
        if (dist > 200) return;
        Nuee n = NueeRendu.NUEE;
        for (int i = 0; i < 9; i++) {
            int g = i < 4 ? Morceaux.PALE : i < 6 ? Morceaux.PANNEAU : i == 6 ? Morceaux.ROUE : i == 7 ? Morceaux.PORTE : Morceaux.MISSILES;
            double a = n.r() * Math.PI * 2, v = (g == Morceaux.PALE ? 0.42 : 0.34) * (0.6 + 0.7 * n.r());
            Morceaux.lancer(g, p.x + Math.cos(a), p.y + 1.6 + n.r() * 1.5, p.z + Math.sin(a), Math.cos(a) * v, 0.55 + 0.55 * n.r(), Math.sin(a) * v, g == Morceaux.PALE ? 0.22f : 0.35f, 22 + (int) (n.r() * 30));
        }
    }

    // ------------------------------------------------------------------ épave
    /** Foyers de l'épave (points {@code fire_0} à {@code fire_3}) si le modèle ne les donne pas, en blocs. */
    private static final double[][] FOYERS = {{-0.845, 2.724, 2.093}, {1.478, 2.438, 2.093}, {0.145, 1.180, 4.406}, {3.526, 1.428, 7.229}};

    /** Chaque tick, pour chaque épave proche : flammes et fumée des foyers pendant le feu, puis une fumée légère ; ses traces au sol. */
    static void epave(HelicopterWreck w) {
        if (!(w.level() instanceof ClientLevel l) || !NueeRendu.pret()) return;
        double d = Math.sqrt(Minecraft.getInstance().gameRenderer.getMainCamera().getPosition().distanceToSqr(w.getX(), w.getY(), w.getZ()));
        if (d > MAX) return;
        if (d < 128 && !Traces.liee(w.getId())) {
            float a = w.getYRot() * Mth.DEG_TO_RAD, fx = -Mth.sin(a), fz = Mth.cos(a);
            Traces.sillon(l, w.getX() - fx * 1.9, w.getY(), w.getZ() - fz * 1.9, 1.9f, 5.6f, a, NueeRendu.terre(l, w.getX(), w.getY(), w.getZ()), w.getId());
            Traces.brulure(l, w.getX(), w.getY(), w.getZ(), 8.5f, 0.95f, 0, w.getId());
        }
        Nuee n = NueeRendu.NUEE;
        float q = FxQuality.at(d);
        boolean feu = w.enFeu();
        if (!feu && R.nextFloat() > 0.16f * q) return;
        GeoModel m = ModModels.helicopterWreck();
        for (int f = 0; f < 4; f++) {
            if (!feu && f != w.tickCount % 4) continue;
            Vec3 p = m.meta.points.get("fire_" + f);
            double x = p != null ? p.x / 16 : FOYERS[f][0], y = p != null ? p.y / 16 : FOYERS[f][1], z = p != null ? p.z / 16 : FOYERS[f][2];
            Helicopter.versMonde(x, y, z, w.getYRot(), 0, 0, Helicopter.CENTRE, OU);
            double px = w.getX() + OU[0], py = w.getY() + OU[1], pz = w.getZ() + OU[2];
            if (!feu) {
                Recettes.fumeeDeFeu(n, px, py + 0.2, pz, 0.8f, 0f, 90);
                return;
            }
            // chaque foyer a sa taille ; le moteur droit et la soute brûlent le plus fort
            float s = f == 1 ? 1.35f : f == 0 ? 1.1f : f == 2 ? 1.0f : 0.6f;
            if (R.nextFloat() < 0.85f * q) Recettes.flamme(n, px + n.g() * 0.35, py - 0.35, pz + n.g() * 0.45, (1.3f + 0.9f * n.r()) * s, true);
            if ((w.tickCount + f * 3) % 7 == 0 && R.nextFloat() < Math.max(0.3f, q)) Recettes.fumeeDeFeu(n, px, py + 0.9, pz, 1.5f * s, 0.9f, 120 + R.nextInt(40));
            if (f == 1) NueeRendu.foyer(px, py, pz, 5f, 0.65f + 0.12f * Mth.sin(w.tickCount * 0.9f));
        }
        if (d < 60 && R.nextFloat() < 0.12f) Recettes.etincelles(n, w.getX() + n.g(), w.getY() + 1.8, w.getZ() + n.g(), 0.4f, 2, 1f, 0);
    }
}
