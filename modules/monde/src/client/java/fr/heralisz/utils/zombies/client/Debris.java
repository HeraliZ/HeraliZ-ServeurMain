package fr.heralisz.utils.zombies.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heralisz.utils.HeraliszUtils;
import fr.heralisz.utils.zombies.Corps;
import fr.heralisz.utils.zombies.Morceaux;
import fr.heralisz.utils.zombies.ZombieSurvie;
import net.minecraft.client.Minecraft;
import net.minecraft.client.ParticleStatus;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * Ce qui tombe d'un zombie du 28/12 quand une balle l'abîme : le membre, la tête ou le casque qui part (les faces qu'il vient de
 * perdre, figées comme elles étaient, qui tombent en tournant) et quelques éclats de chair. Tout se passe chez le joueur : le
 * serveur n'envoie que le nouvel état du corps, c'est en le comparant à l'ancien qu'on sait ce qui est parti. Un zombie déjà abîmé
 * qui arrive en vue ne perd rien.
 * <p>
 * Léger par construction : {@value #PIECES} morceaux tombés et {@value #ECLATS} éclats au plus à l'écran, {@value #VIE} ticks de vie
 * (2 secondes), rien au-delà de {@value #LOIN} blocs, aucun éclat en réglage de particules minimal ; tableaux créés une fois ; rien
 * par tick ni par image quand rien ne tombe ; dessinés avec la grande image des zombies, dans le même envoi.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID, value = Dist.CLIENT)
public final class Debris {
    private Debris() {
    }

    static final int PIECES = 20, ECLATS = 60, VIE = 40, FACES = 96;
    static final float LOIN = 24f;

    private static final class Piece {
        boolean la;
        int age, n, lum;
        double x, y, z, xo, yo, zo;
        float vx, vy, vz, ax, ay, az, angle, angleO, tourne, sol, bas;
        final float[] coins = new float[FACES * 12], uv = new float[FACES * 4], normales = new float[FACES * 3];
    }

    private static final Piece[] P = new Piece[PIECES];
    private static int pieces, eclats;
    // éclats de chair : un petit carré chacun
    private static final boolean[] eLa = new boolean[ECLATS];
    private static final int[] eAge = new int[ECLATS], eLum = new int[ECLATS];
    private static final double[] ex = new double[ECLATS], ey = new double[ECLATS], ez = new double[ECLATS], exo = new double[ECLATS], eyo = new double[ECLATS],
            ezo = new double[ECLATS];
    private static final float[] evx = new float[ECLATS], evy = new float[ECLATS], evz = new float[ECLATS], eSol = new float[ECLATS], eAxes = new float[ECLATS * 6],
            eUv = new float[ECLATS * 4];

    private static final Matrix4f L = new Matrix4f(), TMP = new Matrix4f(), FIN = new Matrix4f();
    private static final Matrix3f NOR = new Matrix3f();
    private static final Vector3f V = new Vector3f(), W = new Vector3f();
    private static final RandomSource HASARD = RandomSource.create();

    /**
     * Le corps de ce zombie vient de changer (appelé par le dessin, avant qu'il n'oublie l'ancien état) : fait tomber ce qui est parti
     * et voler quelques éclats là où il a été touché.
     */
    static void changement(ZombieSurvie z, RenduZombies28.Dessin d, FacesZombies.Faces f, long etat, int protections, float partiel) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.isPaused() || d.loin >= 2 || mc.level == null) return;
        Vec3 cam = mc.gameRenderer.getMainCamera().getPosition();
        if (cam.distanceToSqr(z.position()) > LOIN * LOIN) return;
        long avant = Morceaux.effectif(d.etat), apres = Morceaux.effectif(etat);
        long partis = Morceaux.partis(apres) & ~Morceaux.partis(avant);
        int plusP = protections & ~d.protections;
        boolean pire = false;
        for (int m = 0; m < Morceaux.NOMBRE && !pire; m++) pire = Morceaux.etat(apres, m) > Morceaux.etat(avant, m);
        if (!pire && plusP == 0) return;

        // le corps tel qu'il était dessiné, dans le monde, autour des pieds du zombie
        RenduZombies28.poser(z, d, partiel);
        L.rotationY((180f - Mth.rotLerp(partiel, z.yBodyRotO, z.yBodyRot)) * Mth.DEG_TO_RAD).scale(-1f, -1f, 1f).translate(0f, -1.501f, 0f)
                .scale(0.0625f).translate(0f, RenduZombies28.sol, 0f);
        double bx = Mth.lerp(partiel, z.xo, z.getX()), by = Mth.lerp(partiel, z.yo, z.getY()), bz = Mth.lerp(partiel, z.zo, z.getZ());
        int lum = LevelRenderer.getLightColor(mc.level, BlockPos.containing(bx, by + 1.0, bz));
        boolean tombe = partis != 0 || (plusP & (2 | Morceaux.SANS_TETE)) != 0;
        if (tombe) tomber(z, d, f, etat, protections, partis, plusP, bx, by, bz, lum);

        ParticleStatus reglage = mc.options.particles().get();
        int nombre = reglage == ParticleStatus.MINIMAL ? 0 : (d.loin == 0 ? 6 : 3) / (reglage == ParticleStatus.DECREASED ? 2 : 1);
        Corps c = d.corps;
        int endroits = 0;
        for (int m = 0; m < Morceaux.NOMBRE && endroits < 3 && nombre > 0; m++) {
            if (Morceaux.etat(apres, m) <= Morceaux.etat(avant, m)) continue;
            for (int i = 0; i < c.boiteMorceau.length; i++) {
                if (c.boiteMorceau[i] != m) continue;
                int k = i * 6;
                TMP.set(L).mul(RenduZombies28.M[c.boiteOs[i]]);
                TMP.transformPosition(V.set((c.boites[k] + c.boites[k + 3]) * 0.5f, (c.boites[k + 1] + c.boites[k + 4]) * 0.5f, (c.boites[k + 2] + c.boites[k + 5]) * 0.5f));
                for (int n = 0; n < nombre; n++) eclat(bx + V.x, by + V.y, bz + V.z, V.x, V.z, (float) by, lum);
                endroits++;
                break;
            }
        }

        // sons de Minecraft, joués chez ce joueur seulement : casque qui saute ou qui sonne, os qui casse, chair touchée
        SoundEvent son = (plusP & 3) != 0 && c.casque ? ((plusP & 2) != 0 ? SoundEvents.SHIELD_BREAK : SoundEvents.SHIELD_BLOCK)
                : partis != 0 || (plusP & Morceaux.SANS_TETE) != 0 ? SoundEvents.BONE_BLOCK_BREAK : pire ? SoundEvents.SLIME_BLOCK_HIT : null;
        if (son != null) {
            mc.level.playLocalSound(bx, by + 1.0, bz, son, SoundSource.HOSTILE, son == SoundEvents.SLIME_BLOCK_HIT ? 0.35f : 0.6f,
                    0.75f + HASARD.nextFloat() * 0.3f, false);
        }
    }

    /** Les faces que le zombie vient de perdre avec un morceau parti, sa coiffe ou sa tête : elles tombent d'un bloc. */
    private static void tomber(ZombieSurvie z, RenduZombies28.Dessin d, FacesZombies.Faces f, long etat, int protections, long partis, int plusP,
                               double bx, double by, double bz, int lum) {
        Piece p = null;
        for (int i = 0; i < PIECES && p == null; i++) {
            if (P[i] == null) P[i] = new Piece();
            if (!P[i].la) p = P[i];
        }
        if (p == null) return;
        int[] vieilles = d.faces, neuves = FacesZombies.visibles(z.apparence(), f, etat, protections, z.style(), d.loin);
        long masque = partis | (partis << 1);
        int finesse = d.loin * 4, n = 0, j = 0;
        float cx = 0f, cy = 0f, cz = 0f;
        for (int i = 0; i < vieilles.length && n < FACES; i++) {
            int q = vieilles[i];
            while (j < neuves.length && neuves[j] < q) j++;
            if (j < neuves.length && neuves[j] == q) continue;                           // toujours dessinée
            if (((f.sauf[q] | f.zero[q] | f.un[q] | f.abime[q]) & masque) == 0 && (f.zeroP[q] & plusP) == 0) continue;
            if ((f.drapeaux[q] & FacesZombies.LUEUR) != 0) continue;
            TMP.set(L).mul(RenduZombies28.M[f.os[q]]);
            for (int c = 0; c < 4; c++) {
                TMP.transformPosition(V.set(f.coins[q * 12 + c * 3], f.coins[q * 12 + c * 3 + 1], f.coins[q * 12 + c * 3 + 2]));
                p.coins[n * 12 + c * 3] = V.x;
                p.coins[n * 12 + c * 3 + 1] = V.y;
                p.coins[n * 12 + c * 3 + 2] = V.z;
                cx += V.x;
                cy += V.y;
                cz += V.z;
            }
            TMP.transformDirection(V.set(f.normales[q * 3], f.normales[q * 3 + 1], f.normales[q * 3 + 2]));
            if (V.lengthSquared() > 1.0e-12f) V.normalize();
            p.normales[n * 3] = V.x;
            p.normales[n * 3 + 1] = V.y;
            p.normales[n * 3 + 2] = V.z;
            System.arraycopy(f.uv, q * 12 + finesse, p.uv, n * 4, 4);
            n++;
        }
        if (n == 0) return;
        cx /= n * 4;
        cy /= n * 4;
        cz /= n * 4;
        float bas = 0f;
        for (int i = 0; i < n * 12; i += 3) {
            p.coins[i] -= cx;
            p.coins[i + 1] -= cy;
            p.coins[i + 2] -= cz;
            bas = Math.min(bas, p.coins[i + 1]);
        }
        p.n = n;
        p.lum = lum;
        p.age = 0;
        p.x = p.xo = bx + cx;
        p.y = p.yo = by + cy;
        p.z = p.zo = bz + cz;
        float l = Mth.sqrt(cx * cx + cz * cz);
        float sx = l > 0.02f ? cx / l : HASARD.nextFloat() - 0.5f, sz = l > 0.02f ? cz / l : HASARD.nextFloat() - 0.5f;
        p.vx = sx * 0.06f + (HASARD.nextFloat() - 0.5f) * 0.05f;
        p.vz = sz * 0.06f + (HASARD.nextFloat() - 0.5f) * 0.05f;
        p.vy = 0.12f + HASARD.nextFloat() * 0.1f;
        // il tourne autour d'un axe couché, comme un membre qui bascule
        float a = HASARD.nextFloat() * Mth.TWO_PI;
        p.ax = Mth.cos(a);
        p.ay = 0f;
        p.az = Mth.sin(a);
        p.angle = p.angleO = 0f;
        p.tourne = (HASARD.nextBoolean() ? 1f : -1f) * (0.12f + HASARD.nextFloat() * 0.15f);
        p.sol = (float) by + 0.02f;
        p.bas = bas * 0.6f;
        p.la = true;
        pieces++;
    }

    private static void eclat(double x, double y, double z, float dehorsX, float dehorsZ, float sol, int lum) {
        if (eclats >= ECLATS || Corps.eclats.length < 4) return;
        int i = 0;
        while (eLa[i]) i++;
        ex[i] = exo[i] = x;
        ey[i] = eyo[i] = y;
        ez[i] = ezo[i] = z;
        float l = Mth.sqrt(dehorsX * dehorsX + dehorsZ * dehorsZ);
        float sx = l > 0.02f ? dehorsX / l : 0f, sz = l > 0.02f ? dehorsZ / l : 0f;
        evx[i] = sx * 0.05f + (HASARD.nextFloat() - 0.5f) * 0.16f;
        evz[i] = sz * 0.05f + (HASARD.nextFloat() - 0.5f) * 0.16f;
        evy[i] = 0.04f + HASARD.nextFloat() * 0.2f;
        eSol[i] = sol + 0.015f;
        eLum[i] = lum;
        eAge[i] = HASARD.nextInt(8);
        // un petit carré dans un plan au hasard
        float taille = 0.022f + HASARD.nextFloat() * 0.035f;
        V.set(HASARD.nextFloat() - 0.5f, HASARD.nextFloat() - 0.5f, HASARD.nextFloat() - 0.5f);
        if (V.lengthSquared() < 1.0e-4f) V.set(1f, 0f, 0f);
        V.normalize();
        W.set(HASARD.nextFloat() - 0.5f, HASARD.nextFloat() - 0.5f, HASARD.nextFloat() - 0.5f).cross(V);
        if (W.lengthSquared() < 1.0e-6f) W.set(V.y, -V.x, 0f);
        if (W.lengthSquared() < 1.0e-6f) W.set(0f, V.z, -V.y);
        W.normalize();
        eAxes[i * 6] = V.x * taille;
        eAxes[i * 6 + 1] = V.y * taille;
        eAxes[i * 6 + 2] = V.z * taille;
        eAxes[i * 6 + 3] = W.x * taille;
        eAxes[i * 6 + 4] = W.y * taille;
        eAxes[i * 6 + 5] = W.z * taille;
        // un bout de 4 points d'une image de chair pleine
        int k = HASARD.nextInt(Corps.eclats.length / 4) * 4;
        float x0 = Corps.eclats[k], y0 = Corps.eclats[k + 1], x1 = Corps.eclats[k + 2], y1 = Corps.eclats[k + 3];
        float u = x0 + HASARD.nextFloat() * Math.max(0f, x1 - x0 - 4f), v = y0 + HASARD.nextFloat() * Math.max(0f, y1 - y0 - 4f);
        eUv[i * 4] = (u + 0.05f) / Corps.imageL;
        eUv[i * 4 + 1] = (v + 0.05f) / Corps.imageH;
        eUv[i * 4 + 2] = (u + 3.95f) / Corps.imageL;
        eUv[i * 4 + 3] = (v + 3.95f) / Corps.imageH;
        eLa[i] = true;
        eclats++;
    }

    private static void vider() {
        for (Piece p : P) if (p != null) p.la = false;
        java.util.Arrays.fill(eLa, false);
        pieces = eclats = 0;
    }

    @SubscribeEvent
    public static void tick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END || (pieces == 0 && eclats == 0)) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            vider();
            return;
        }
        if (mc.isPaused()) return;
        for (int i = 0; i < PIECES && pieces > 0; i++) {
            Piece p = P[i];
            if (p == null || !p.la) continue;
            if (++p.age >= VIE) {
                p.la = false;
                pieces--;
                continue;
            }
            p.xo = p.x;
            p.yo = p.y;
            p.zo = p.z;
            p.angleO = p.angle;
            p.vy -= 0.045f;
            p.x += p.vx;
            p.y += p.vy;
            p.z += p.vz;
            p.angle += p.tourne;
            if (p.y + p.bas <= p.sol) {                               // posé par terre : il ne bouge presque plus
                p.y = p.sol - p.bas;
                p.vy = 0f;
                p.vx *= 0.5f;
                p.vz *= 0.5f;
                p.tourne *= 0.3f;
            } else {
                p.vx *= 0.98f;
                p.vz *= 0.98f;
            }
        }
        for (int i = 0; i < ECLATS && eclats > 0; i++) {
            if (!eLa[i]) continue;
            if (++eAge[i] >= VIE) {
                eLa[i] = false;
                eclats--;
                continue;
            }
            exo[i] = ex[i];
            eyo[i] = ey[i];
            ezo[i] = ez[i];
            if (ey[i] <= eSol[i]) continue;                           // collé au sol
            evy[i] -= 0.05f;
            ex[i] += evx[i];
            ey[i] += evy[i];
            ez[i] += evz[i];
            evx[i] *= 0.96f;
            evz[i] *= 0.96f;
            if (ey[i] < eSol[i]) ey[i] = eSol[i];
        }
    }

    @SubscribeEvent
    public static void rendu(RenderLevelStageEvent e) {
        if ((pieces == 0 && eclats == 0) || e.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES) return;
        RenderType type = RenduZombies28.plein();
        if (type == null) return;
        MultiBufferSource.BufferSource tampons = Minecraft.getInstance().renderBuffers().bufferSource();
        VertexConsumer vc = tampons.getBuffer(type);
        Vec3 cam = e.getCamera().getPosition();
        float pt = e.getPartialTick();
        Matrix4f vue = e.getPoseStack().last().pose();
        Matrix3f normales = e.getPoseStack().last().normal();
        int teinte = OverlayTexture.NO_OVERLAY;
        for (int i = 0; i < PIECES; i++) {
            Piece p = P[i];
            if (p == null || !p.la) continue;
            float reste = VIE - p.age - pt, taille = reste < 8f ? Math.max(0.01f, reste / 8f) : 1f, angle = Mth.lerp(pt, p.angleO, p.angle);
            FIN.set(vue).translate((float) (Mth.lerp(pt, p.xo, p.x) - cam.x), (float) (Mth.lerp(pt, p.yo, p.y) - cam.y), (float) (Mth.lerp(pt, p.zo, p.z) - cam.z))
                    .rotate(angle, p.ax, p.ay, p.az).scale(taille);
            NOR.set(normales).rotate(angle, p.ax, p.ay, p.az);
            float[] c = p.coins, uv = p.uv;
            for (int n = 0; n < p.n; n++) {
                int k = n * 12, u = n * 4;
                NOR.transform(V.set(p.normales[n * 3], p.normales[n * 3 + 1], p.normales[n * 3 + 2]));
                float nx = V.x, ny = V.y, nz = V.z;
                RenduZombies28.sommet(vc, FIN, c[k], c[k + 1], c[k + 2], 1f, uv[u], uv[u + 1], teinte, p.lum, nx, ny, nz);
                RenduZombies28.sommet(vc, FIN, c[k + 3], c[k + 4], c[k + 5], 1f, uv[u + 2], uv[u + 1], teinte, p.lum, nx, ny, nz);
                RenduZombies28.sommet(vc, FIN, c[k + 6], c[k + 7], c[k + 8], 1f, uv[u + 2], uv[u + 3], teinte, p.lum, nx, ny, nz);
                RenduZombies28.sommet(vc, FIN, c[k + 9], c[k + 10], c[k + 11], 1f, uv[u], uv[u + 3], teinte, p.lum, nx, ny, nz);
            }
        }
        if (eclats > 0) {
            normales.transform(V.set(0f, 1f, 0f));
            float nx = V.x, ny = V.y, nz = V.z;
            for (int i = 0; i < ECLATS; i++) {
                if (!eLa[i]) continue;
                float reste = VIE - eAge[i] - pt, t = reste < 6f ? Math.max(0.05f, reste / 6f) : 1f;
                float x = (float) (Mth.lerp(pt, exo[i], ex[i]) - cam.x), y = (float) (Mth.lerp(pt, eyo[i], ey[i]) - cam.y), z = (float) (Mth.lerp(pt, ezo[i], ez[i]) - cam.z);
                int k = i * 6, u = i * 4;
                float ax = eAxes[k] * t, ay = eAxes[k + 1] * t, az = eAxes[k + 2] * t, bx = eAxes[k + 3] * t, by = eAxes[k + 4] * t, bz = eAxes[k + 5] * t;
                RenduZombies28.sommet(vc, vue, x - ax - bx, y - ay - by, z - az - bz, 1f, eUv[u], eUv[u + 1], teinte, eLum[i], nx, ny, nz);
                RenduZombies28.sommet(vc, vue, x + ax - bx, y + ay - by, z + az - bz, 1f, eUv[u + 2], eUv[u + 1], teinte, eLum[i], nx, ny, nz);
                RenduZombies28.sommet(vc, vue, x + ax + bx, y + ay + by, z + az + bz, 1f, eUv[u + 2], eUv[u + 3], teinte, eLum[i], nx, ny, nz);
                RenduZombies28.sommet(vc, vue, x - ax + bx, y - ay + by, z - az + bz, 1f, eUv[u], eUv[u + 3], teinte, eLum[i], nx, ny, nz);
            }
        }
        tampons.endBatch(type);
    }
}
