package fr.heraliz.airstrike.client.fx;

import fr.heraliz.airstrike.client.gpu.Aeronef;
import fr.heraliz.airstrike.client.gpu.Maille;
import fr.heraliz.airstrike.client.model.ModModels;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix4f;

/**
 * Vrais morceaux de l'hélicoptère qui volent (26/12) : rotor de queue arraché, porte, roue, missiles, pales brisées. Ils partent en tournant,
 * laissent une traînée, rebondissent, restent un moment au sol puis s'enfoncent. Seulement une image : rien ne touche les joueurs. Places
 * gardées d'avance, pièces déjà dans la carte graphique ({@code helicopter_debris}) ; sans morceau : une comparaison.
 */
public final class Morceaux {
    public static final int PALE = 0, PANNEAU = 1, PORTE = 2, MISSILES = 3, ROUE = 4, PANIER = 5, ROTOR_QUEUE = 6;
    private static final String[] NOMS = {"pale", "panneau", "porte", "missiles", "roue", "panier", "tail_rotor"};
    private static final int MAX = 20, REPOS = 160;
    private static final ResourceLocation TEXTURE = ModModels.texture("helicopter");

    private static final class M {
        int genre, age, vie, feu;
        double x, y, z, xo, yo, zo;
        float vx, vy, vz, rx, ry, rz, wx, wy, wz, sol, haut;
        boolean pose;
    }

    private static final M[] TOUS = new M[MAX];
    private static int n;
    private static final Matrix4f A = new Matrix4f();
    private static final BlockPos.MutableBlockPos P = new BlockPos.MutableBlockPos();

    private Morceaux() {
    }

    /** {@code feu} : ticks où il fume et brûle encore. */
    public static void lancer(int genre, double x, double y, double z, double vx, double vy, double vz, float tour, int feu) {
        if (n >= MAX || !Aeronef.pret()) return;
        if (TOUS[n] == null) TOUS[n] = new M();
        M m = TOUS[n++];
        Nuee u = NueeRendu.NUEE;
        m.genre = genre;
        m.age = 0;
        m.vie = REPOS + 60 + (int) (u.r() * 60);
        m.feu = feu;
        m.x = m.xo = x;
        m.y = m.yo = y;
        m.z = m.zo = z;
        m.vx = (float) vx;
        m.vy = (float) vy;
        m.vz = (float) vz;
        m.rx = u.r() * 6f;
        m.ry = u.r() * 6f;
        m.rz = u.r() * 6f;
        m.wx = u.g() * tour;
        m.wy = u.g() * tour;
        m.wz = u.g() * tour;
        m.sol = -1e9f;
        m.haut = genre == ROUE ? 0.12f : 0.10f;
        m.pose = false;
    }

    public static void tick() {
        if (n == 0) return;
        ClientLevel l = Minecraft.getInstance().level;
        if (l == null) {
            n = 0;
            return;
        }
        for (int i = n - 1; i >= 0; i--) {
            M m = TOUS[i];
            m.xo = m.x;
            m.yo = m.y;
            m.zo = m.z;
            if (++m.age > m.vie) {
                TOUS[i] = TOUS[--n];
                TOUS[n] = m;
                continue;
            }
            if (m.pose) {
                if (m.age > m.vie - 40) m.y -= 0.02;     // s'enfonce avant de disparaître
                continue;
            }
            m.vy -= 0.045f;
            m.vx *= 0.99f;
            m.vz *= 0.99f;
            m.x += m.vx;
            m.y += m.vy;
            m.z += m.vz;
            m.rx += m.wx;
            m.ry += m.wy;
            m.rz += m.wz;
            if ((m.age & 1) == 0 || m.y < m.sol + 1.5f) m.sol = NueeRendu.sol(l, m.x, m.z);
            if (m.y < m.sol + m.haut && m.vy < 0f) {
                m.y = m.sol + m.haut;
                if (m.vy > -0.22f) {
                    m.pose = true;                        // couché à plat
                    m.rx = m.genre == ROUE ? Mth.HALF_PI * 0 : Math.round(m.rx / Mth.PI) * Mth.PI;
                    m.rz = m.genre == ROUE ? Mth.HALF_PI : m.genre == PANNEAU || m.genre == PORTE ? Mth.HALF_PI : Math.round(m.rz / Mth.PI) * Mth.PI;
                    m.vie = m.age + REPOS;
                } else {
                    m.vy *= -0.32f;
                    m.vx *= 0.6f;
                    m.vz *= 0.6f;
                    m.wx = -m.wx * 0.6f;
                    m.wz *= 0.6f;
                    Recettes.etincelles(NueeRendu.NUEE, m.x, m.y + 0.1, m.z, 0.35f, 3, 0.8f, 0);
                }
            }
            if (m.age < m.feu) {
                Recettes.trainee(NueeRendu.NUEE, m.xo, m.yo, m.zo, m.x, m.y, m.z, 1f - m.age / (float) m.feu);
            }
        }
    }

    public static void vider() {
        n = 0;
    }

    public static void dessiner(RenderLevelStageEvent e) {
        if (n == 0 || !Aeronef.pret()) return;
        ClientLevel l = Minecraft.getInstance().level;
        if (l == null) return;
        Vec3 o = e.getCamera().getPosition();
        Matrix4f vue = e.getPoseStack().last().pose();
        float pt = e.getPartialTick();
        P.set(TOUS[0].x, TOUS[0].y + 1, TOUS[0].z);
        Aeronef.commencer(vue, TEXTURE, l.getBrightness(LightLayer.BLOCK, P), l.getBrightness(LightLayer.SKY, P), pt);
        for (int i = 0; i < n; i++) {
            M m = TOUS[i];
            double x = Mth.lerp(pt, m.xo, m.x) - o.x, y = Mth.lerp(pt, m.yo, m.y) - o.y, z = Mth.lerp(pt, m.zo, m.z) - o.z;
            if (x * x + y * y + z * z > 200 * 200) continue;
            float t = m.pose ? 0f : pt - 1f;
            A.set(vue).translate((float) x, (float) y, (float) z).rotateY(m.ry + m.wy * t).rotateX(m.rx + m.wx * t).rotateZ(m.rz + m.wz * t).scale(-1f, -1f, 1f);
            if (m.genre == ROTOR_QUEUE) {
                Maille h = ModModels.maille(ModModels.HELICO);
                Aeronef.dessiner(h.piece("tail_rotor"), A);
                Aeronef.dessiner(h.piece("tail_rotor/pales"), A);
            } else {
                Aeronef.dessiner(ModModels.maille(ModModels.DEBRIS).piece(NOMS[m.genre]), A);
            }
        }
        Aeronef.finir();
    }
}
