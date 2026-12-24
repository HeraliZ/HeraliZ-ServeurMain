package fr.heraliz.recolte.client.arbres;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.VertexBuffer;
import fr.heraliz.decors.bloc.Arbre;
import fr.heraliz.recolte.arbres.Troncs;
import fr.heraliz.recolte.client.rendu.ChuteArbre;
import fr.heraliz.recolte.reseau.ReseauRecolte;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.ResourceManagerReloadListener;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.EventPriority;
import org.joml.Matrix4f;
import org.joml.Quaternionf;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Un vrai arbre de la carte qui tombe (24/12), dessiné par le jeu du joueur : ses blocs viennent de partir du terrain, le même arbre
 * ({@link MaillageTronc}) bascule à leur place à l'opposé du bûcheron, avec la chute des arbres à abattre d'avant ({@link ChuteArbre} :
 * lente puis de plus en plus vite, rebond). Il s'arrête sur le terrain qu'il trouve : en pente, il se couche plus ou moins ; contre un
 * toit, il s'y pose. Puis il s'émiette : le feuillage d'abord, et le tronc raccourcit de la cime au pied, comme débité en bûches.
 * <p>Aucune entité, rien au serveur. L'arbre est envoyé une fois à la carte graphique : pendant la chute, une matrice et une commande de
 * dessin par image, avec le même rendu que le terrain (aucun saut de couleur). Sans arbre qui tombe, une comparaison par image.</p>
 */
public final class ChutesTroncs {
    /** Angle final de la courbe de {@link ChuteArbre} (radians). */
    private static final float SOL = (float) Math.toRadians(84.0);
    /** Angle du tronc couché, au plus et au moins (radians) ; ce que sa couronne garde au-dessus du sol. */
    private static final float ANGLE_MAX = (float) Math.toRadians(100.0), ANGLE_MIN = (float) Math.toRadians(52.0), COURONNE = (float) Math.toRadians(6.0);
    /** Ticks où l'arbre couché reste entier, après l'impact (le temps du rebond), avant de s'émietter. */
    private static final float ENTIER = 8.0F;
    /** Blocs autour de l'arbre couché d'où l'on voit ses miettes de près : au-delà, il s'émiette plus grossièrement. */
    private static final float PRES = 14.0F;

    private static final class Chute {
        MaillageTronc maillage;
        BlockPos pied;
        /** Sens de la chute (unitaire, x et z), angle du tronc une fois couché (0 : il s'efface debout). */
        float dx, dz, couche;
        int ton, impact;
        long debut;
        AABB boite;
        /** Ses faces dans la carte graphique, envoyées à la première image ; puis les mêmes en miettes, quand il commence à partir. */
        @Nullable
        VertexBuffer tampon;
        boolean miettes;

        void fermer() {
            if (tampon != null) {
                tampon.close();
                tampon = null;
            }
        }
    }

    private static final List<Chute> CHUTES = new ArrayList<>();
    /** Formes assemblées, les dernières tombées seulement (par première case : forme et sens). */
    private static final int MAILLAGES_MAX = 24;
    private static final Map<BlockState, MaillageTronc> MAILLAGES = new LinkedHashMap<>(32, 0.75F, true) {
        @Override
        protected boolean removeEldestEntry(Map.Entry<BlockState, MaillageTronc> e) {
            return size() > MAILLAGES_MAX;
        }
    };
    private static final Matrix4f M = new Matrix4f();
    private static final Quaternionf Q = new Quaternionf();

    private ChutesTroncs() {
    }

    public static void brancher() {
        ReseauRecolte.CHUTE_CLIENT.brancher(ChutesTroncs::recevoir);
        MinecraftForge.EVENT_BUS.addListener(EventPriority.NORMAL, false, RenderLevelStageEvent.class, ChutesTroncs::dessiner);
        MinecraftForge.EVENT_BUS.addListener(EventPriority.NORMAL, false, ClientPlayerNetworkEvent.LoggingOut.class, e -> vider());
        MinecraftForge.EVENT_BUS.addListener(EventPriority.NORMAL, false, ClientPlayerNetworkEvent.Clone.class, e -> vider());
    }

    private static void vider() {
        CHUTES.forEach(Chute::fermer);
        CHUTES.clear();
    }

    /** Modèles rechargés (F3 + T, pack de ressources) : les formes assemblées sont refaites. */
    public static final class Oubli implements ResourceManagerReloadListener {
        @Override
        public void onResourceManagerReload(ResourceManager r) {
            MAILLAGES.clear();
            vider();
        }
    }

    private static void recevoir(ReseauRecolte.Chute c) {
        ClientLevel l = Minecraft.getInstance().level;
        if (l == null || !(c.etat().getBlock() instanceof Arbre a)) {
            return;
        }
        Direction sens = c.etat().getValue(Arbre.FACING);
        Chute t = new Chute();
        t.maillage = MAILLAGES.computeIfAbsent(c.etat(), e -> MaillageTronc.de(a, sens));
        t.pied = c.pied();
        float lacet = c.direction() * Mth.DEG_TO_RAD;
        t.dx = -Mth.sin(lacet);
        t.dz = Mth.cos(lacet);
        t.couche = Troncs.bascule(a) ? couche(l, t) : 0.0F;
        t.ton = Arbre.ton(c.etat(), c.pied());
        t.impact = Troncs.impact(a);
        t.debut = l.getGameTime();
        double x = t.pied.getX() + 0.5, y = t.pied.getY(), z = t.pied.getZ() + 0.5, h = t.maillage.haut + 2.0;
        t.boite = new AABB(x - h, y - 6.0, z - h, x + h, y + h, z + h);
        CHUTES.add(t);
    }

    /** Angle où le tronc touche le terrain, du côté où il tombe : le premier point du sol (ou d'un toit) qu'il rencontre. */
    private static float couche(ClientLevel l, Chute t) {
        float angle = ANGLE_MAX + COURONNE;
        double x0 = t.pied.getX() + t.maillage.cx, y0 = t.pied.getY() + MaillageTronc.COUPE, z0 = t.pied.getZ() + t.maillage.cz;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (double d = 2.5; d < t.maillage.haut; d += 1.5) {
            int x = Mth.floor(x0 + t.dx * d), z = Mth.floor(z0 + t.dz * d);
            if (!l.hasChunk(x >> 4, z >> 4)) {
                continue;
            }
            int y = l.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
            if (l.getBlockState(p.set(x, y - 1, z)).getBlock() instanceof Arbre) {
                continue;   // le haut d'un autre tronc : il passe à côté
            }
            double g = y - y0;
            if (g * g + d * d > (t.maillage.haut + 1.0) * (t.maillage.haut + 1.0)) {
                continue;   // plus loin que la cime
            }
            angle = Math.min(angle, (float) Mth.atan2(d, g));
        }
        // la limite vaut pour le tronc que l'on voit ; un arbre qui penchait déjà tourne d'autant de moins, ou de plus
        return Mth.clamp(angle - COURONNE, ANGLE_MIN, ANGLE_MAX) - t.maillage.penche(t.dx, t.dz);
    }

    private static void dessiner(RenderLevelStageEvent e) {
        if (CHUTES.isEmpty() || e.getStage() != RenderLevelStageEvent.Stage.AFTER_CUTOUT_BLOCKS) {
            return;
        }
        ClientLevel l = Minecraft.getInstance().level;
        if (l == null) {
            vider();
            return;
        }
        Vec3 oeil = e.getCamera().getPosition();
        long temps = l.getGameTime();
        for (int i = CHUTES.size() - 1; i >= 0; i--) {
            Chute t = CHUTES.get(i);
            // même courbe que l'arbre à abattre, étirée à la durée de cette chute ; le départ garde la sienne (2 s)
            float age = Math.max(0.0F, temps - t.debut + e.getPartialTick());
            float u = age < t.impact ? age * ChuteArbre.IMPACT / t.impact : ChuteArbre.IMPACT + age - t.impact;
            if (u >= ChuteArbre.FIN || temps < t.debut - 20L) {
                CHUTES.remove(i).fermer();
                continue;
            }
            if (!e.getFrustum().isVisible(t.boite)) {
                continue;
            }
            MaillageTronc m = t.maillage;
            float part = Mth.clamp((u - ChuteArbre.IMPACT - ENTIER) / (ChuteArbre.FIN - ChuteArbre.IMPACT - ENTIER), 0.0F, 1.0F);
            if (t.tampon == null || !t.miettes && part > 0.0F) {
                int lumiere = LevelRenderer.getLightColor(l, t.pied.above(2));
                boolean pres = oeil.distanceToSqr(Vec3.atBottomCenterOf(t.pied)) < Mth.square(m.haut + PRES);
                VertexBuffer neuf = part > 0.0F ? m.envoyerEnMiettes(t.ton, lumiere, pres) : m.envoyer(t.ton, lumiere);
                if (neuf != null) {
                    t.fermer();
                    t.tampon = neuf;
                    t.miettes = part > 0.0F;
                } else if (t.tampon == null) {
                    continue;   // tampon commun occupé : à l'image suivante
                }
            }
            float hx = m.cx + t.dx * m.rayon, hy = m.charniere(t.dx, t.dz), hz = m.cz + t.dz * m.rayon;
            // sans son feuillage, le tronc couché achève de se poser
            float angle = ChuteArbre.angle(u) * t.couche / SOL + (t.couche > 0.0F ? COURONNE * Math.min(1.0F, part * 1.6F) : 0.0F);
            M.set(e.getPoseStack().last().pose())
                    .translate((float) (t.pied.getX() - oeil.x), (float) (t.pied.getY() - oeil.y - ChuteArbre.enfoncement(u)), (float) (t.pied.getZ() - oeil.z))
                    .translate(hx, hy, hz)
                    .rotate(Q.rotationAxis(angle, t.dz, 0.0F, -t.dx))
                    .translate(-hx, -hy, -hz);
            dessiner(t.tampon, e.getProjectionMatrix(), t.miettes, t.miettes ? MaillageTronc.opacite(part) : 1.0F);
        }
    }

    /**
     * Même état de rendu que les arbres du terrain. En miettes : l'opacité générale baisse, et chaque point disparaît d'un coup quand la
     * sienne passe sous le seuil des découpes du jeu (0,1) ; rien n'est mélangé à ce qui est derrière.
     */
    private static void dessiner(VertexBuffer tampon, Matrix4f projection, boolean miettes, float opacite) {
        RenderType rt = miettes ? RenderType.cutout() : RenderType.cutoutMipped();
        rt.setupRenderState();
        ShaderInstance s = RenderSystem.getShader();
        if (s != null) {
            RenderSystem.setShaderColor(1.0F, 1.0F, 1.0F, opacite);
            if (s.CHUNK_OFFSET != null) {
                s.CHUNK_OFFSET.set(0.0F, 0.0F, 0.0F);
            }
            tampon.bind();
            tampon.drawWithShader(M, projection, s);
            VertexBuffer.unbind();
            RenderSystem.setShaderColor(1.0F, 1.0F, 1.0F, 1.0F);
        }
        rt.clearRenderState();
    }
}
