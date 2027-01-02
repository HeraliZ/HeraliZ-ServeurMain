package fr.heraliz.crac.event;

import fr.heraliz.crac.heraliz.Heraliz;
import fr.heraliz.crac.heraliz.Txt;
import fr.heraliz.crac.heraliz.ClanAccess;
import java.util.List;
import fr.heraliz.crac.Config;
import fr.heraliz.crac.build.model.Piece;
import fr.heraliz.crac.build.world.StructureBlock;
import fr.heraliz.crac.build.world.StructureService;
import fr.heraliz.crac.claim.Claim;
import fr.heraliz.crac.claim.ClaimManager;
import fr.heraliz.crac.group.Group;
import fr.heraliz.crac.group.GroupData;
import fr.heraliz.crac.placable.PlacableHpManager;
import fr.heraliz.crac.placable.PlacableSet;
import fr.heraliz.crac.placable.PlacableSupport;
import fr.heraliz.crac.raid.RaidBlockManager;
import fr.heraliz.crac.raid.RaidBlocks;
import fr.heraliz.crac.registry.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ArmorStandItem;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.BoatItem;
import net.minecraft.world.item.BucketItem;
import net.minecraft.world.item.EndCrystalItem;
import net.minecraft.world.item.FireChargeItem;
import net.minecraft.world.item.FlintAndSteelItem;
import net.minecraft.world.item.HangingEntityItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.MinecartItem;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.event.entity.player.PlayerInteractEvent.RightClickBlock;
import net.minecraftforge.event.level.BlockEvent.BreakEvent;
import net.minecraftforge.event.level.BlockEvent.EntityPlaceEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.eventbus.api.Event.Result;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber;
import org.jetbrains.annotations.Nullable;

@EventBusSubscriber
public class BuildEventHandler {
    private static final TagKey<Block> PLACABLE = BlockTags.create(new ResourceLocation("crac", "placable"));

    @SubscribeEvent
    public static void onBlockBreak(BreakEvent event) {
        Level level = (Level)event.getLevel();
        BlockPos pos = event.getPos();
        Player player = event.getPlayer();
        boolean isBuildBlock = level.getBlockState(pos).getBlock() instanceof StructureBlock;
        if (player != null && player.getAbilities().instabuild) {
            if (isBuildBlock && level instanceof ServerLevel sl) {
                // creative: remove only the piece aimed at, not every piece sharing the block
                Piece piece = StructureService.pieceAt(sl, pos, player.pick(8.0, 1.0F, false).getLocation());
                if (piece != null) {
                    StructureService.remove(sl, piece, StructureService.Cause.ADMIN);
                }
                event.setCanceled(true);
                // 27/11 : au tick suivant (après l'accusé de la prédiction du joueur), la case et ses voisines renvoyées
                // telles quelles, pièces restantes comprises (sinon un trou peut rester chez lui)
                if (player instanceof ServerPlayer sp) {
                    BlockPos centre = pos.immutable();
                    sl.getServer().tell(new net.minecraft.server.TickTask(sl.getServer().getTickCount() + 1, () -> {
                        for (BlockPos q : BlockPos.betweenClosed(centre.offset(-1, -1, -1), centre.offset(1, 1, 1))) {
                            sp.connection.send(new net.minecraft.network.protocol.game.ClientboundBlockUpdatePacket(sl, q));
                            BlockEntity be2 = sl.getBlockEntity(q);
                            if (be2 != null) {
                                Packet<ClientGamePacketListener> pkt2 = be2.getUpdatePacket();
                                if (pkt2 != null) {
                                    sp.connection.send(pkt2);
                                }
                            }
                        }
                    }));
                }
            }
        } else if (isBuildBlock) {
            event.setCanceled(true);
            if (level instanceof ServerLevel sl && player instanceof ServerPlayer sp) {
                BlockEntity be = sl.getBlockEntity(pos);
                if (be != null) {
                    Packet<ClientGamePacketListener> pkt = be.getUpdatePacket();
                    if (pkt != null) {
                        sp.connection.send(pkt);
                    }
                }
            }
        } else if (level instanceof ServerLevel slx && player instanceof ServerPlayer spx) {
            Claim claim = ClaimManager.getAt(slx, pos);
            if (claim != null) {
                if (slx.getBlockState(pos).getBlock() != ModBlocks.CLAIM_BLOCK.get()) {
                    // members may always clear the ladders and trapdoors raiders left in their base (RaidBlocks.ACCESS)
                    boolean mayMine = isMember(slx, spx, claim, ClanAccess.Action.BREAK) && (Config.allowBreakInClaim.get() || event.getState().is(RaidBlocks.ACCESS));
                    if (!mayMine) {
                        event.setCanceled(true);
                        spx.displayClientMessage(Txt.red(Config.allowBreakInClaim.get() ? "crac.claim.not_yours" : "crac.claim.no_mining"), true);
                    } else if (Config.raidBlockBuilding.get()
                        && RaidBlockManager.isRaidBlocked(slx, claim.groupId())
                        && PlacableHpManager.isTracked(event.getState())) {
                        // mined and placed again, a damaged placable would come back at full HP mid-raid
                        event.setCanceled(true);
                        spx.displayClientMessage(Txt.red("crac.build.raid_blocked"), true);
                    }
                }
            }
            if (!event.isCanceled() && PlacableSet.contains(slx, event.getState().getBlock()) && PlacableHpManager.isDamaged(slx, event.getState(), pos)) {
                // its loot is a fresh item that would go back down at full HP; a pickup keeps the HP in the item
                event.setCanceled(true);
                spx.displayClientMessage(Txt.red("crac.placable.damaged_pickup"), true);
            }
        }
    }

    /** A block of CRac itself (sleeping bag, Metal Crate, Claim Block...). */
    private static boolean isCracBlock(BlockState state) {
        ResourceLocation id = net.minecraftforge.registries.ForgeRegistries.BLOCKS.getKey(state.getBlock());
        return id != null && "crac".equals(id.getNamespace());
    }

    private static boolean isSystemBlock(BlockState state) {
        Block b = state.getBlock();
        return b instanceof StructureBlock || b == ModBlocks.CLAIM_BLOCK.get() || b == ModBlocks.CLAIM_BLOCK_HAUT.get();
    }

    @SubscribeEvent
    public static void onBlockPlace(EntityPlaceEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            if (event.getLevel() instanceof ServerLevel sl) {
                if (!player.getAbilities().instabuild) {
                    // HeraliZ: no sleeping bag, crate or Claim Block in the match maps and the clan bunkers
                    if (Heraliz.blocked(sl) && isCracBlock(event.getPlacedBlock())) {
                        event.setCanceled(true);
                        player.displayClientMessage(Heraliz.blockedMessage().withStyle(net.minecraft.ChatFormatting.RED), true);
                        for (BlockPos cell : PlacableHpManager.cells(event)) {
                            PlacementSync.revert(player, sl, cell);
                        }
                        return;
                    }
                    if (!isSystemBlock(event.getPlacedBlock())) {
                        // a bed or a door writes two blocks: every one of them is checked, not just the first
                        List<BlockPos> cells = PlacableHpManager.cells(event);
                        String deny = placeProblem(sl, player, event.getPlacedBlock(), cells);
                        if (deny != null) {
                            event.setCanceled(true);
                            player.displayClientMessage(Txt.red(deny), true);
                            for (BlockPos cell : cells) {
                                PlacementSync.revert(player, sl, cell);
                            }
                        }
                    }
                }
            }
        }
    }

    /**
     * Ce qui se pose dans une base : les objets posés (placables, avec leurs PV) et, HeraliZ (03/11, retour du propriétaire :
     * « ici seuls les blocs placables se placent » en posant le cœur de clan), le cœur de clan. Lui n'a pas de PV (il ne
     * s'abîme pas, il se prend pendant la Purge) : il n'est pas un placable, et la règle des placables le refusait dans toute
     * base, donc partout où il doit aller. Ses propres règles (base de son clan, droit « Gérer la base », un par clan) sont
     * dans {@code CoeursClans.poser} ; il suit en plus celles d'un objet posé (sol sous sa forme, aucune pièce touchée).
     */
    private static boolean posableEnBase(ServerLevel sl, Block block) {
        return PlacableSet.contains(sl, block) || block instanceof fr.heraliz.crac.block.CoeurClanBlock;
    }

    /**
     * Échelle de raid (03/11, demande du propriétaire) : elle se pose dans n'importe quelle base, la sienne ou celle d'un
     * autre clan (c'est son but), à sa place décidée par EchelleBlock.pose (contre une pièce de base : jamais sur le terrain).
     * Refusée seulement dans une base encore protégée d'un autre clan (pas raidable) et, dans sa propre base, sous raid
     * block (comme toute construction). Ni la Purge ni l'entretien n'entrent en compte : ce n'est pas une pièce.
     */
    @Nullable
    private static String problemeEchelle(ServerLevel sl, ServerPlayer player, BlockState state, BlockPos pos) {
        Claim claim = ClaimManager.getAt(sl, pos);
        if (claim == null && state.hasProperty(fr.heraliz.crac.block.EchelleBlock.FACING)) {
            // HeraliZ (11/11) : contre un mur ou une fondation posés sur le bord d'une zone, l'échelle est juste derrière la
            // ligne : la base de la pièce qui la tient compte (mêmes règles qu'à l'intérieur)
            claim = ClaimManager.getAt(sl, pos.relative(state.getValue(fr.heraliz.crac.block.EchelleBlock.FACING).getOpposite()));
        }
        if (claim == null) {
            return null;
        }
        if (isMember(sl, player, claim, ClanAccess.Action.BUILD)) {
            return Config.raidBlockBuilding.get() && RaidBlockManager.isRaidBlocked(sl, claim.groupId()) ? "crac.build.raid_blocked" : null;
        }
        return fr.heraliz.crac.bases.Protections.groupeProtege(sl.getServer(), claim.groupId()) ? "crac.protection.base_protegee" : null;
    }

    /** Why the player may not place {@code state} over these cells, or null. */
    @Nullable
    private static String placeProblem(ServerLevel sl, ServerPlayer player, BlockState state, List<BlockPos> cells) {
        if (state.getBlock() instanceof fr.heraliz.crac.block.EchelleBlock) {
            return problemeEchelle(sl, player, state, cells.get(0));
        }
        // HeraliZ (11/11, demande du propriétaire) : les coffres et rangements de Minecraft ne se posent plus, nulle part
        if (PlacableSet.poseInterdite(state)) {
            return PlacableSet.POSE_INTERDITE;
        }
        // HeraliZ (11/11, demande du propriétaire) : un objet de base (placable) ne se pose que dans la base de son clan, sur
        // une fondation ou un plancher : jamais dans la nature, ni dans la base d'un autre clan
        boolean objetDeBase = PlacableSet.contains(sl, state.getBlock());
        Claim claim = ClaimManager.getAt(sl, cells.get(0));
        for (BlockPos cell : cells) {
            Claim c = ClaimManager.getAt(sl, cell);
            if (c != null && !isMember(sl, player, c, ClanAccess.Action.BUILD) && !RaidBlocks.isRaidAccess(sl, c, state)) {
                // un membre du clan sans le droit de construire garde le message d'avant
                return objetDeBase && !duGroupe(sl, player, c) ? PlacableSupport.BASE_SEULEMENT : "crac.claim.not_yours";
            }
            if (c != claim) {
                return "crac.claim.must_fit";
            }
        }
        if (claim == null) {
            if (objetDeBase) {
                return PlacableSupport.BASE_SEULEMENT;
            }
            return Config.protectOutsideClaims.get() ? "crac.claim.only_inside" : null;
        }
        if (!isMember(sl, player, claim, ClanAccess.Action.BUILD)) {
            // base d'un nouveau joueur encore protégée (1.5.0) : ni échelle ni trappe de pillard
            if (fr.heraliz.crac.bases.Protections.groupeProtege(sl.getServer(), claim.groupId())) {
                return "crac.protection.base_protegee";
            }
            // a raider's ladder, scaffolding, vine or trapdoor in a base under raid block
            return null;
        }
        boolean placable = posableEnBase(sl, state.getBlock());
        if (!placable && !Config.allowBreakInClaim.get()) {
            return "crac.claim.only_placables";
        }
        if (Config.raidBlockBuilding.get() && RaidBlockManager.isRaidBlocked(sl, claim.groupId())) {
            return "crac.build.raid_blocked";
        }
        if (placable) {
            // HeraliZ (11/11) : sur une fondation ou un plancher de la base (au besoin sur d'autres objets posés dessus),
            // jamais sur le terrain de la zone ; le cœur de clan aussi
            String sol = PlacableSupport.solDeBaseProblem(sl, cells);
            if (sol != null) {
                return sol;
            }
        }
        if (placable && PlacableSupport.enabled()) {
            return PlacableSupport.supportProblem(sl, cells, state);
        }
        return null;
    }

    /**
     * Claim rule for an item used on a block (buckets, fire, spawn eggs...): why the player may not put something
     * at {@code placePos} / {@code clicked}, or null. Shared with the bucket handler, whose fluid is placed by a
     * second packet that the RightClickBlock denial does not cover.
     */
    @Nullable
    public static String useProblem(ServerLevel sl, ServerPlayer player, BlockPos clicked, BlockPos placePos, boolean placable) {
        Claim atPlace = ClaimManager.getAt(sl, placePos);
        Claim atClicked = ClaimManager.getAt(sl, clicked);
        // a foreign claim at either end wins, even when the other end is in the player's own claim
        if (atPlace != null && !isMember(sl, player, atPlace, ClanAccess.Action.BUILD) || atClicked != null && !isMember(sl, player, atClicked, ClanAccess.Action.BUILD)) {
            return "crac.claim.not_yours";
        }
        if (atPlace != null || atClicked != null) {
            return placable || Config.allowBreakInClaim.get() ? null : "crac.claim.only_placables";
        }
        return Config.protectOutsideClaims.get() ? "crac.claim.only_inside" : null;
    }

    /**
     * HeraliZ (11/11) : refus d'un objet connu dès le clic droit (la pose, {@link #placeProblem}, refait la règle) : un
     * coffre ou rangement de Minecraft, que plus personne ne pose ({@link PlacableSet#poseInterdite}), ou un objet de base
     * (placable) visé hors de toute base : il ne se pose que dans la base de son clan. Dans une base, la pose décide (l'objet
     * peut se mettre dans la case d'un mur voisin).
     */
    @Nullable
    private static String refusAuClic(ServerLevel sl, Block block, BlockPos clicked, BlockPos placePos) {
        if (PlacableSet.poseInterdite(block.defaultBlockState())) {
            return PlacableSet.POSE_INTERDITE;
        }
        if (PlacableSet.contains(sl, block) && ClaimManager.getAt(sl, clicked) == null && ClaimManager.getAt(sl, placePos) == null) {
            return PlacableSupport.BASE_SEULEMENT;
        }
        return null;
    }

    /** HeraliZ (11/11) : le joueur est membre du groupe (clan) de ce claim, avec ou sans le droit de construire. */
    private static boolean duGroupe(ServerLevel sl, ServerPlayer player, Claim claim) {
        Group g = GroupData.get(sl.getServer()).getById(claim.groupId());
        return g != null && (g.isMember(player.getUUID())
            || fr.heraliz.crac.heraliz.BasesClans.duClanSansDroit(sl.getServer(), g, player.getUUID(), ClanAccess.Action.BUILD));
    }

    private static boolean placesSomething(Item item) {
        return item instanceof BlockItem
            || item instanceof BucketItem
            || item instanceof FireChargeItem
            || item instanceof FlintAndSteelItem
            || item instanceof HangingEntityItem
            || item instanceof ArmorStandItem
            || item instanceof BoatItem
            || item instanceof MinecartItem
            || item instanceof EndCrystalItem
            || item instanceof SpawnEggItem;
    }

    @SubscribeEvent
    public static void onRightClickBlock(RightClickBlock event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            if (event.getLevel() instanceof ServerLevel sl) {
                if (!player.getAbilities().instabuild) {
                    BlockState clickedState = sl.getBlockState(event.getPos());
                    Block clicked = clickedState.getBlock();
                    boolean openable = clicked instanceof DoorBlock || clicked instanceof TrapDoorBlock || clicked instanceof FenceGateBlock;
                    if (openable) {
                        Claim doorClaim = ClaimManager.getAt(sl, event.getPos());
                        if (doorClaim != null) {
                            Group dg = GroupData.get(sl.getServer()).getById(doorClaim.groupId());
                            // under raid block a wooden trapdoor is a crawling aid anyone may use (RaidBlocks.ACCESS)
                            if (!ClanAccess.allows(dg, player.getUUID(), ClanAccess.Action.DOORS) && !RaidBlocks.isRaidAccess(sl, doorClaim, clickedState)) {
                                event.setUseBlock(Result.DENY);
                                player.displayClientMessage(Txt.red("crac.claim.not_yours"), true);
                                sl.playSound(null, event.getPos(), SoundEvents.CHEST_LOCKED, SoundSource.BLOCKS, 1.0F, 1.0F);
                                return;
                            }
                        }
                    }

                    Item item = event.getItemStack().getItem();
                    if (placesSomething(item) && item instanceof BlockItem hb && event.getFace() == Direction.UP
                        && !fr.heraliz.crac.block.Adosse.peutDescendre(hb.getBlock())
                        && StructureBlock.standIssue(sl, event.getPos()) == StructureBlock.StandIssue.HALF_LEVEL) {
                        // HeraliZ (28/10) : un plancher posé sur des demi-murs a son dessus à mi-bloc ; avec un plancher
                        // au-dessus, il n'y a même aucune case libre entre les deux : rien ne s'y pose. Sauf les coffres
                        // et la caisse en métal, qui y descendent d'un demi-bloc (Adosse.BAS) ; leur appui est vérifié
                        // à la pose (PlacableSupport)
                        event.setUseItem(Result.DENY);
                        player.displayClientMessage(Txt.red(item instanceof fr.heraliz.crac.item.ClaimBlockItem
                            ? "crac.claim.half_level" : "crac.placable.half_level"), true);
                        PlacementSync.revert(player, sl, event.getPos(), event.getFace());
                        return;
                    }
                    if (placesSomething(item) && item instanceof BlockItem hb2 && event.getFace() == Direction.UP
                        && fr.heraliz.crac.block.Adosse.peutDescendre(hb2.getBlock())
                        && StructureBlock.standIssue(sl, event.getPos()) == StructureBlock.StandIssue.HALF_LEVEL
                        && sl.getBlockState(event.getPos().above()).getBlock() instanceof StructureBlock) {
                        // 27/11 (retour du propriétaire : « si un sol est au-dessus, je ne peux rien poser ») : plancher à
                        // mi-bloc avec un plancher juste au-dessus (posé sur un 2e demi-mur) : la case du coffre est déjà
                        // celle du plancher du haut (une case ne tient qu'un bloc) ; avant, rien ne se passait, sans message
                        event.setUseItem(Result.DENY);
                        player.displayClientMessage(Txt.red("crac.placable.sous_plancher"), true);
                        PlacementSync.revert(player, sl, event.getPos(), event.getFace());
                        return;
                    }
                    if (placesSomething(item) && !(item instanceof fr.heraliz.crac.item.EchelleItem)) {   // échelle : à la pose
                        if (!(item instanceof BlockItem bi && isSystemBlock(bi.getBlock().defaultBlockState()))) {
                            BlockPos placePos = event.getPos().relative(event.getFace() == null ? Direction.UP : event.getFace());
                            boolean placable = item instanceof BlockItem bi2 && posableEnBase(sl, bi2.getBlock());
                            String deny = useProblem(sl, player, event.getPos(), placePos, placable);
                            if (deny != null && item instanceof BlockItem aid && raidAccessClick(sl, player, aid.getBlock().defaultBlockState(), event.getPos(), placePos)) {
                                // a raider's climbing or crawling aid: the place event checks the block it really sets
                                deny = null;
                            }
                            if (deny == null && item instanceof BlockItem objet) {
                                // HeraliZ (11/11) : refusé dès le clic, avec son message, comme les autres refus de ce clic
                                deny = refusAuClic(sl, objet.getBlock(), event.getPos(), placePos);
                            }
                            if (deny != null) {
                                event.setUseItem(Result.DENY);
                                player.displayClientMessage(Txt.red(deny), true);
                                PlacementSync.revert(player, sl, event.getPos(), event.getFace());
                            }
                        }
                    } else if (!player.isSpectator() && objetEtranger(item)) {
                        // HeraliZ (27/10) : un objet qui agit sur le bloc visé (barricade de Bunker, mannequin, laisse...)
                        // ne pose rien dans une base ; le bloc visé, lui, reste utilisable (portes, caisses, armoire)
                        BlockPos placePos = event.getPos().relative(event.getFace() == null ? Direction.UP : event.getFace());
                        if (ClaimManager.getAt(sl, event.getPos()) != null || ClaimManager.getAt(sl, placePos) != null) {
                            event.setUseItem(Result.DENY);
                            player.displayClientMessage(Txt.red("crac.claim.objet_etranger"), true);
                        }
                    }
                }
            }
        }
    }

    /**
     * Objets qui agissent sur le bloc visé ({@code useOn} ou {@code onItemUseFirst} redéfinis), hors blocs (règle des
     * placables), hors CRac et hors {@code allowedItemsInClaims} : ceux qui ne posent rien (nourriture, soins, armes de
     * TaCZ) ne sont pas touchés. Gardé par classe (le registre ne change pas en jeu).
     */
    private static final java.util.Map<Class<?>, Boolean> AGIT_SUR_BLOC = new java.util.concurrent.ConcurrentHashMap<>();

    /** Terrains de clan (01/01) : cet objet pose, change ou fait apparaître quelque chose sur le bloc visé. */
    public static boolean agitSurLeMonde(Item item) {
        return placesSomething(item) || objetEtranger(item);
    }

    private static boolean objetEtranger(Item item) {
        if (item instanceof BlockItem || item == net.minecraft.world.item.Items.AIR) {
            return false;
        }
        ResourceLocation id = net.minecraftforge.registries.ForgeRegistries.ITEMS.getKey(item);
        if (id == null || "crac".equals(id.getNamespace()) || Config.allowedItemsInClaims.get().contains(id.toString())) {
            return false;
        }
        return AGIT_SUR_BLOC.computeIfAbsent(item.getClass(), BuildEventHandler::agitSurBloc);
    }

    /** La classe (ou une classe mère, avant {@code Item}) redéfinit-elle l'usage sur un bloc ? */
    private static boolean agitSurBloc(Class<?> c) {
        // Item.useOn : nom SRG en jeu, nom lisible dans l'environnement de développement
        Class<?> ctx = net.minecraft.world.item.context.UseOnContext.class;
        String useOn = net.minecraftforge.fml.util.ObfuscationReflectionHelper.findMethod(Item.class, "m_6225_", ctx).getName();
        for (Class<?> k = c; k != null && k != Item.class; k = k.getSuperclass()) {
            for (java.lang.reflect.Method m : k.getDeclaredMethods()) {
                Class<?>[] p = m.getParameterTypes();
                if (p.length == 1 && p[0] == ctx && m.getName().equals(useOn)
                    || p.length == 2 && p[1] == ctx && m.getName().equals("onItemUseFirst")) {
                    return true;
                }
            }
        }
        return false;
    }

    /**
     * Whether a click with a climbing or crawling aid only touches claims of other groups under raid block (and no claim
     * of the player's own, where only placables go), see {@link RaidBlocks#isRaidAccess}.
     */
    private static boolean raidAccessClick(ServerLevel sl, ServerPlayer player, BlockState aid, BlockPos clicked, BlockPos placePos) {
        boolean any = false;
        for (BlockPos p : List.of(clicked, placePos)) {
            Claim c = ClaimManager.getAt(sl, p);
            if (c == null) {
                continue;
            }
            if (isMember(sl, player, c, ClanAccess.Action.BUILD) || !RaidBlocks.isRaidAccess(sl, c, aid)) {
                return false;
            }
            any = true;
        }
        return any;
    }

    private static boolean isMember(ServerLevel sl, ServerPlayer player, Claim claim, ClanAccess.Action action) {
        Group g = GroupData.get(sl.getServer()).getById(claim.groupId());
        return ClanAccess.allows(g, player.getUUID(), action);
    }
}
