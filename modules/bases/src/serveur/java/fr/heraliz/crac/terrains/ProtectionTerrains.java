package fr.heraliz.crac.terrains;

import fr.heraliz.crac.block.CoeurClanBlock;
import fr.heraliz.crac.event.BuildEventHandler;
import fr.heraliz.crac.registry.ModItems;
import fr.heraliz.noyau.api.Troncons;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.server.TickTask;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Container;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.decoration.HangingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraftforge.event.entity.living.LivingDestroyBlockEvent;
import net.minecraftforge.event.entity.player.AttackEntityEvent;
import net.minecraftforge.event.entity.player.BonemealEvent;
import net.minecraftforge.event.entity.player.FillBucketEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.event.level.ExplosionEvent;
import net.minecraftforge.eventbus.api.Event.Result;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber;
import org.jetbrains.annotations.Nullable;

/**
 * Dans un terrain, pris ou libre, personne ne casse, ne pose ni ne fait sauter rien : seul {@link Travaux} change les blocs.
 * Portes, portails et meubles n'obéissent qu'au clan. Pistons, liquides, feu et perles : {@code ClaimProtectionHandler}.
 * Libre : le staff en créatif. Sous le système Rust, tout sort tout de suite.
 */
@EventBusSubscriber(modid = "crac")
public final class ProtectionTerrains {
    private ProtectionTerrains() {
    }

    /** Ce joueur ne touche à rien ici. */
    private static boolean interdit(@Nullable Player p, @Nullable Object level, BlockPos pos) {
        return Systeme.terrains() && level instanceof ServerLevel l && !TerrainsAcces.staff(p) && TerrainsAcces.terrain(l, pos) != null;
    }

    private static void refus(@Nullable Entity e) {
        if (e instanceof ServerPlayer p) {
            UtiliserServeur.dire(p, "crac.terrain.protege", "Rien ne se pose ni ne se casse dans un terrain de clan.");
        }
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void casser(BlockEvent.BreakEvent e) {
        if (interdit(e.getPlayer(), e.getLevel(), e.getPos())) {
            e.setCanceled(true);
            refus(e.getPlayer());
        }
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void poser(BlockEvent.EntityPlaceEvent e) {
        if (!Systeme.terrains()) {
            return;
        }
        Player p = e.getEntity() instanceof Player x ? x : null;
        boolean non = interdit(p, e.getLevel(), e.getPos());
        if (!non && e instanceof BlockEvent.EntityMultiPlaceEvent m) {
            for (var s : m.getReplacedBlockSnapshots()) {
                non |= interdit(p, e.getLevel(), s.getPos());
            }
        }
        if (non) {
            e.setCanceled(true);
            refus(p);
        }
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void seau(FillBucketEvent e) {
        if (Systeme.terrains() && e.getTarget() instanceof BlockHitResult h && h.getType() == HitResult.Type.BLOCK
            && (interdit(e.getEntity(), e.getLevel(), h.getBlockPos()) || interdit(e.getEntity(), e.getLevel(), h.getBlockPos().relative(h.getDirection())))) {
            e.setCanceled(true);
            refus(e.getEntity());
        }
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void outil(BlockEvent.BlockToolModificationEvent e) {
        if (interdit(e.getPlayer(), e.getLevel(), e.getPos())) {
            e.setCanceled(true);
        }
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void engrais(BonemealEvent e) {
        if (interdit(e.getEntity(), e.getLevel(), e.getPos())) {
            e.setCanceled(true);
        }
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void pietiner(BlockEvent.FarmlandTrampleEvent e) {
        if (interdit(null, e.getLevel(), e.getPos())) {
            e.setCanceled(true);
        }
    }

    /** Un zombie, une créature ou un véhicule qui défonce un bloc. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void defoncer(LivingDestroyBlockEvent e) {
        if (interdit(null, e.getEntity().level(), e.getPos())) {
            e.setCanceled(true);
        }
    }

    /** LOWEST : après les mods qui refont la liste des blocs d'une explosion. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void exploser(ExplosionEvent.Detonate e) {
        if (Systeme.terrains() && e.getLevel() instanceof ServerLevel l && l.dimension() == Level.OVERWORLD) {
            ListeTerrains liste = ListeTerrains.get();
            e.getAffectedBlocks().removeIf(p -> liste.a(p.getX(), p.getY(), p.getZ()) != null);
        }
    }

    /** Cadres, tableaux et présentoirs d'un bâtiment. */
    private static boolean decor(Entity e) {
        return e instanceof HangingEntity || e instanceof ArmorStand;
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void frapper(AttackEntityEvent e) {
        if (Systeme.terrains() && decor(e.getTarget()) && interdit(e.getEntity(), e.getEntity().level(), e.getTarget().blockPosition())) {
            e.setCanceled(true);
        }
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void toucher(PlayerInteractEvent.EntityInteractSpecific e) {
        if (Systeme.terrains() && decor(e.getTarget()) && interdit(e.getEntity(), e.getLevel(), e.getPos())) {
            e.setCanceled(true);
        }
    }

    // ---------------------------------------------------------------------------------------------- clic droit

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void clic(PlayerInteractEvent.RightClickBlock e) {
        if (!Systeme.terrains() || !(e.getEntity() instanceof ServerPlayer p) || !(e.getLevel() instanceof ServerLevel l) || p.isSpectator()) {
            return;
        }
        BlockPos pos = e.getPos();
        Terrain t = TerrainsAcces.terrain(l, pos);
        ItemStack tenu = e.getItemStack();
        if (t == null) {
            // bloc du dehors, mais l'objet irait dans le terrain
            BlockPos a = e.getFace() == null ? pos : pos.relative(e.getFace());
            if (BuildEventHandler.agitSurLeMonde(tenu.getItem()) && interdit(p, l, a)) {
                e.setUseItem(Result.DENY);
                refus(p);
            }
            return;
        }
        if (TerrainsAcces.staff(p)) {
            return;
        }
        BlockState s = l.getBlockState(pos);
        UUID clan = TerrainsAcces.clan(l, t);
        boolean main = e.getHand() == InteractionHand.MAIN_HAND, membre = TerrainsAcces.membre(p, clan);
        if (s.getBlock() instanceof GrandBloc) {
            fait(e);
            if (main) {
                UtiliserServeur.utiliser(p, pos);
            }
            return;
        }
        if (s.getBlock() instanceof CoeurClanBlock) {
            return;   // écran du clan, ou refus : PriseCoeur
        }
        if (clan != null && s.getBlock() instanceof DoorBlock d) {
            fait(e);
            if (main) {
                UtiliserServeur.porte(p, l, t, clan, pos, s, d);
            }
            return;
        }
        Object o = UtiliserServeur.la(l, t, clan, pos);
        if (o instanceof PlanTerrain.Place pl) {
            Meuble m = BaseClan.get(l.getServer(), clan).meuble(pl.cle());
            if (m != null && m.article == Article.ETABLI && t.local(pos).getY() > 0) {
                e.setUseItem(Result.DENY);
                if (membre && p.isShiftKeyDown()) {
                    fait(e);
                    if (main) {
                        UtiliserServeur.place(p, l, t, clan, pl, pos);
                    }
                    return;
                }
                if (!membre) {
                    e.setUseBlock(Result.DENY);
                    UtiliserServeur.ferme(p, pos);
                }
                return;   // la table d'armurier s'ouvre toute seule
            }
            if (membre && main && pl.type() == TypePlace.COEUR && tenu.is(ModItems.COEUR_CLAN.get())) {
                fait(e);
                UtiliserServeur.coeur(p, l, t, clan, pl, tenu);
                return;
            }
            if (membre && main && m == null && tenu.isEmpty()) {
                fait(e);
                UtiliserServeur.place(p, l, t, clan, pl, pos);
                return;
            }
        }
        // rien d'autre ne s'ouvre : un coffre de décor perdrait son contenu aux prochains travaux
        if (!membre || l.getBlockEntity(pos) instanceof Container) {
            e.setUseBlock(Result.DENY);
        }
        if (BuildEventHandler.agitSurLeMonde(tenu.getItem())) {
            e.setUseItem(Result.DENY);
            refus(p);
        }
    }

    private static void fait(PlayerInteractEvent.RightClickBlock e) {
        e.setCanceled(true);
        e.setCancellationResult(InteractionResult.SUCCESS);
    }

    // ---------------------------------------------------------------------------------------------- intrus

    /**
     * Un joueur qui revient en jeu dans un bâtiment fermé d'un autre clan, ou dans sa cour close, est remis dehors (déconnecté
     * au milieu d'un raid, ou caché là). Bâtiment encore ouvert à tous : il reprend où il était.
     */
    @SubscribeEvent
    public static void connexion(PlayerEvent.PlayerLoggedInEvent e) {
        if (Systeme.terrains() && e.getEntity() instanceof ServerPlayer p) {
            p.server.tell(new TickTask(p.server.getTickCount() + 1, () -> renvoyer(p)));
        }
    }

    /** Vrai si le joueur a été remis dehors. */
    static boolean renvoyer(ServerPlayer p) {
        Terrain t = TerrainsAcces.terrain(p.level(), p.blockPosition());
        if (t == null || p.isSpectator() || p.hasDisconnected() || TerrainsAcces.staff(p) || !Troncons.charge(p.serverLevel(), p.blockPosition())) {
            return false;
        }
        UUID clan = TerrainsAcces.clan(p.serverLevel(), t);
        if (clan == null || TerrainsAcces.membre(p, clan)) {
            return false;
        }
        BaseClan b = BaseClan.get(p.server, clan);
        PlanTerrain plan = PlanTerrain.get(p.server, b);
        String ou = plan == null ? null : plan.batimentDe(t.local(p.blockPosition()));
        if (ou == null || RaidsTerrain.force(b, ou) || ou.equals(BaseClan.CONTOUR) && b.defense(ou) <= 0) {
            return false;
        }
        Travaux.sortir(p.serverLevel(), t, p);
        UtiliserServeur.dire(p, "crac.terrain.renvoye", "Tu étais dans le terrain d'un autre clan : te voilà dehors.");
        return true;
    }
}
