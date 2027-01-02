package fr.heraliz.crac.terrains;

import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.crac.network.NetworkHandler;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource.BufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber;
import org.jetbrains.annotations.Nullable;
import org.lwjgl.glfw.GLFW;

/**
 * Les places vides de sa base ({@link S2CPlaces}) : un contour et un « + » à moins de six blocs, et le clic droit qui ouvre le
 * choix du meuble, même une arme en main. Hors de sa base, la liste est vide : rien n'est fait.
 */
@EventBusSubscriber(modid = "crac", value = Dist.CLIENT)
public final class PlacesClient {
    private static final double VUE = 6, PORTEE = 4, COEUR = 0.45;

    /** {@code coeur} : autour du « + », seul endroit qui prend le clic (viser une arme à travers la place reste possible). */
    private record Montree(S2CPlaces.Libre place, AABB boite, AABB coeur) {
    }

    private static String terrain = "";
    private static Montree[] places = {};

    private PlacesClient() {
    }

    public static void recevoir(S2CPlaces m) {
        terrain = m.terrain();
        places = m.places().stream().map(p -> {
            AABB b = boite(p);
            return new Montree(p, b, AABB.ofSize(b.getCenter(), 2 * COEUR, 2 * COEUR, 2 * COEUR));
        }).toArray(Montree[]::new);
    }

    /** Le volume de la place, un peu rentré dans ses cases. */
    private static AABB boite(S2CPlaces.Libre p) {
        Direction droite = p.face().getCounterClockWise(), fond = p.face().getOpposite();
        BlockPos coin = p.pos().relative(droite, p.largeur() - 1).relative(fond, p.profondeur() - 1);
        return new AABB(p.pos()).minmax(new AABB(coin)).deflate(0.06, 0, 0.06).setMaxY(p.pos().getY() + 0.94).setMinY(p.pos().getY() + 0.02);
    }

    @SubscribeEvent
    public static void partir(ClientPlayerNetworkEvent.LoggingOut e) {
        terrain = "";
        places = new Montree[0];
    }

    // ---------------------------------------------------------------------------------------------- viser

    /** La place vide sous le viseur, devant tout bloc ; null sinon. */
    @Nullable
    private static Montree visee(Minecraft mc) {
        LocalPlayer p = mc.player;
        if (places.length == 0 || p == null || p.isSpectator() || mc.getCameraEntity() != p) {
            return null;
        }
        Vec3 o = p.getEyePosition(), f = o.add(p.getViewVector(1F).scale(PORTEE));
        double max = mc.hitResult == null || mc.hitResult.getType() == HitResult.Type.MISS ? PORTEE * PORTEE : mc.hitResult.getLocation().distanceToSqr(o) + 0.05;
        Montree r = null;
        for (Montree m : places) {
            Vec3 la = m.coeur.contains(o) ? null : m.coeur.clip(o, f).orElse(null);
            double d = la == null ? Double.MAX_VALUE : la.distanceToSqr(o);
            if (d < max) {
                max = d;
                r = m;
            }
        }
        return r;
    }

    /** Clic droit pris par une place vide, ou par un meuble visé accroupi. */
    private static boolean clic(Minecraft mc) {
        if (terrain.isEmpty() || mc.player == null || mc.gameMode == null || mc.screen != null || mc.getOverlay() != null) {
            return false;
        }
        Montree m = visee(mc);
        if (m != null) {
            NetworkHandler.CHANNEL.sendToServer(new C2STerrain(C2STerrain.Action.VISER, terrain, null, m.place.cle(), 0));
            mc.player.swing(InteractionHand.MAIN_HAND);
            return true;
        }
        if (mc.player.isSecondaryUseActive() && mc.hitResult instanceof BlockHitResult h && h.getType() == HitResult.Type.BLOCK
            && ContenuTerrains.meuble(mc.level.getBlockState(h.getBlockPos()).getBlock())) {
            mc.gameMode.useItemOn(mc.player, InteractionHand.MAIN_HAND, h);
            return true;
        }
        return false;
    }

    /** Avant les armes, qui gardent le clic droit pour viser. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void souris(InputEvent.MouseButton.Pre e) {
        if (!terrain.isEmpty() && e.getAction() == GLFW.GLFW_PRESS) {
            Minecraft mc = Minecraft.getInstance();
            if (mc.options.keyUse.isActiveAndMatches(InputConstants.Type.MOUSE.getOrCreate(e.getButton())) && clic(mc)) {
                e.setCanceled(true);
            }
        }
    }

    /** « Utiliser » sur une touche du clavier. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void touche(InputEvent.InteractionKeyMappingTriggered e) {
        if (!terrain.isEmpty() && e.isUseItem() && e.getHand() == InteractionHand.MAIN_HAND && Minecraft.getInstance().options.keyUse.getKey().getType() == InputConstants.Type.KEYSYM
            && clic(Minecraft.getInstance())) {
            e.setCanceled(true);
            e.setSwingHand(false);
        }
    }

    // ---------------------------------------------------------------------------------------------- dessin

    @SubscribeEvent
    public static void dessiner(RenderLevelStageEvent e) {
        if (places.length == 0 || e.getStage() != RenderLevelStageEvent.Stage.AFTER_BLOCK_ENTITIES) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.options.hideGui) {
            return;
        }
        Vec3 o = mc.player.getEyePosition(e.getPartialTick()), cam = e.getCamera().getPosition();
        Montree v = null;
        boolean cherche = false, dessine = false;
        BufferSource b = mc.renderBuffers().bufferSource();
        PoseStack pose = e.getPoseStack();
        for (Montree m : places) {
            double d = m.boite.distanceToSqr(o);
            if (d > VUE * VUE || !e.getFrustum().isVisible(m.boite)) {
                continue;
            }
            if (!cherche) {
                cherche = true;
                v = visee(mc);
            }
            dessine = true;
            boolean vif = m == v;
            float a = (float) Math.min(1, (VUE - Math.sqrt(d)) / 1.5) * (vif ? 1F : 0.55F), gr = vif ? 0.76F : 0.9F, bl = vif ? 0.42F : 0.95F;
            AABB x = m.boite.move(-cam.x, -cam.y, -cam.z);
            LevelRenderer.renderLineBox(pose, b.getBuffer(RenderType.lines()), x, 0.91F, gr, bl, a);
            plus(pose, b.getBuffer(RenderType.debugFilledBox()), x, m.place.face(), 0.91F, gr, bl, a);
        }
        if (dessine) {
            b.endBatch(RenderType.lines());
            b.endBatch(RenderType.debugFilledBox());
        }
    }

    /** Un « + » au milieu, tourné vers l'avant de la place. */
    private static void plus(PoseStack pose, VertexConsumer vc, AABB x, Direction face, float r, float v, float b, float a) {
        Vec3 c = x.getCenter();
        boolean ns = face.getAxis() == Direction.Axis.Z;
        double e = 0.02, t = 0.16;
        barre(pose, vc, c, ns ? t : e, e, ns ? e : t, r, v, b, a);
        barre(pose, vc, c, e, t, e, r, v, b, a);
    }

    private static void barre(PoseStack pose, VertexConsumer vc, Vec3 c, double x, double y, double z, float r, float v, float b, float a) {
        LevelRenderer.addChainedFilledBoxVertices(pose, vc, c.x - x, c.y - y, c.z - z, c.x + x, c.y + y, c.z + z, r, v, b, a);
    }
}
