package fr.heraliz.crac.terrains;

import static fr.heraliz.crac.terrains.Essai.egal;
import static fr.heraliz.crac.terrains.Essai.vrai;

import fr.heraliz.crac.heraliz.ClanAccess;
import fr.heraliz.crac.heraliz.CoeursClans;
import fr.heraliz.crac.registry.ModBlocks;
import fr.heraliz.crac.registry.ModItems;
import io.netty.buffer.Unpooled;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.AfterBatch;
import net.minecraft.gametest.framework.BeforeBatch;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraftforge.common.ForgeHooks;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Terrains de clan : ce que personne ne casse ni ne pose, portes et meubles du clan, demandes des écrans, intrus. */
@GameTestHolder("crac_terrains")
@PrefixGameTestTemplate(false)
public final class TerrainsProtectionGameTests {
    private static final String VIDE = "vide", LOT = "terrains_protection";
    private static final int TEMPS = 1200;

    private TerrainsProtectionGameTests() {
    }

    @BeforeBatch(batch = LOT)
    public static void avant(ServerLevel l) {
        TerrainsGameTests.avant(l);
    }

    @AfterBatch(batch = LOT)
    public static void apres(ServerLevel l) {
        TerrainsGameTests.apres(l);
    }

    /** Clic droit du joueur sur cette case du terrain, debout juste à côté. */
    private static void clic(Essai e, ServerPlayer p, BlockPos local, Direction face) {
        BlockPos pos = e.t(0).monde(local);
        Direction f = e.t(0).monde(face);
        Vec3 o = Vec3.atBottomCenterOf(pos.relative(f));
        p.teleportTo(o.x, o.y, o.z);
        p.gameMode.useItemOn(p, e.level, p.getMainHandItem(), InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(pos), f, pos, false));
    }

    /** Ni casse, ni pose, ni explosion, ni seau ; membre compris, terrain libre compris. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void rienNeCasse(GameTestHelper h) {
        Essai e = new Essai(h, 20_000, Direction.SOUTH, Direction.SOUTH);
        e.installe();
        ServerPlayer dehors = e.joueur(null);
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            BlockPos mur = e.t(0).monde(11, 1, 11);
            for (ServerPlayer p : new ServerPlayer[] {e.chef, dehors}) {
                egal(ForgeHooks.onBlockBreakEvent(e.level, GameType.SURVIVAL, p, mur), -1, "casse d'un mur");
                egal(ForgeHooks.onBlockBreakEvent(e.level, GameType.SURVIVAL, p, e.t(1).monde(5, 0, 5)), -1, "casse d'un terrain libre");
                p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.STONE, 3));
                clic(e, p, new BlockPos(5, 0, 5), Direction.UP);
                vrai(e.bloc(e.t(0), 5, 1, 5).isAir(), "bloc posé dans le terrain");
                p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.LAVA_BUCKET));
                BlockPos sol = e.t(0).monde(5, 0, 5);
                p.teleportTo(sol.getX() + 0.5, sol.getY() + 1, sol.getZ() + 0.5);
                p.setXRot(90);
                p.gameMode.useItem(p, e.level, p.getMainHandItem(), InteractionHand.MAIN_HAND);
                vrai(e.bloc(e.t(0), 5, 1, 5).getFluidState().isEmpty(), "lave posée");
                p.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
            }
            Vec3 o = Vec3.atCenterOf(mur.above());
            e.level.explode(null, o.x, o.y, o.z, 8, true, Level.ExplosionInteraction.TNT);
            vrai(!fr.heraliz.crac.event.ClaimProtectionHandler.fluidMayEnter(e.level, e.t(1).monde(-1, 1, 5), e.t(1).monde(0, 1, 5)), "l'eau entre dans un terrain libre");
            e.commeLaSauvegarde(e.t(0));
        }).thenSucceed();
    }

    /** Portes et portail : le clan (avec le droit), personne d'autre. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void portes(GameTestHelper h) {
        Essai e = new Essai(h, 100_000, Direction.EAST);
        e.installe();
        e.achete(Article.CONTOUR_GRILLAGE, "");
        ServerPlayer dehors = e.joueur(null), sansDroit = e.joueur(e.clan, ClanAccess.Action.CHESTS);
        BlockPos porte = new BlockPos(15, 1, 19), portail = new BlockPos(15, 2, 29);
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            for (ServerPlayer p : new ServerPlayer[] {dehors, sansDroit}) {
                clic(e, p, porte, Direction.SOUTH);
                vrai(!e.bloc(e.t(0), 15, 1, 19).getValue(DoorBlock.OPEN), "porte ouverte par un autre");
                clic(e, p, portail, Direction.SOUTH);
                vrai(!e.bloc(e.t(0), 15, 2, 29).getValue(PortailBlock.OUVERT), "portail ouvert par un autre");
            }
            clic(e, e.chef, porte, Direction.SOUTH);
            vrai(e.bloc(e.t(0), 15, 1, 19).getValue(DoorBlock.OPEN) && e.bloc(e.t(0), 15, 2, 19).getValue(DoorBlock.OPEN), "porte fermée au clan");
            clic(e, e.chef, portail, Direction.SOUTH);
            for (int x = 14; x < 17; x++) {
                for (int y = 1; y < 4; y++) {
                    BlockState s = e.bloc(e.t(0), x, y, 29);
                    vrai(s.getValue(PortailBlock.OUVERT) && s.getCollisionShape(e.level, e.t(0).monde(x, y, 29)).isEmpty(), "portail pas ouvert en entier");
                }
            }
            e.commeLaSauvegarde(e.t(0));   // une porte ouverte n'est pas un dégât
        }).thenSucceed();
    }

    /** Bâtiment en modèle 3D coupé en cases, tourné deux fois : collision, lumière et fenêtre suivent ; la fenêtre au clan, de l'intérieur. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void batimentEnMorceauxEtFenetre(GameTestHelper h) {
        Essai e = new Essai(h, 100_000, Direction.EAST);
        e.installe();
        e.achete(Article.ENTREPOT, "droite");
        ServerPlayer dehors = e.joueur(null);
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            // dessin (x, y, z) -> côté droit, tourné de 180° : (22 + 7 - x, y, 20 + 7 - z)
            BlockState plein = e.bloc(e.t(0), 29, 1, 27), moitie = e.bloc(e.t(0), 27, 3, 27), lampe = e.bloc(e.t(0), 26, 3, 24);
            vrai(plein.getBlock() instanceof MorceauBlock && plein.isCollisionShapeFullBlock(e.level, e.t(0).monde(29, 1, 27)), "mur : " + plein);
            egal(plein.getLightBlock(e.level, e.t(0).monde(29, 1, 27)), 15, "mur opaque");
            egal(lampe.getLightEmission(), 12, "lampe");
            // la moitié pleine, au nord du dessin, est au sud du terrain (demi-tour), donc au sud-est du monde selon le sens
            var b = moitie.getCollisionShape(e.level, e.t(0).monde(27, 3, 27)).bounds();
            Direction cote = e.t(0).monde(Direction.SOUTH);
            egal(Direction.getNearest(b.getCenter().x - 0.5, 0, b.getCenter().z - 0.5), cote, "côté du demi-mur");
            BlockPos f = new BlockPos(28, 2, 20);   // face au nord du terrain
            vrai(e.bloc(e.t(0), f.getX(), 2, 20).getBlock() instanceof FenetreBlock && e.bloc(e.t(0), 27, 2, 20).getBlock() instanceof FenetreBlock, "pas de fenêtre");
            Object[] rien = {FenetreBlock.Etat.FERMEE, FenetreBlock.Etat.STORE_LEVE, FenetreBlock.Etat.OUVERTE};
            clic(e, e.chef, f, Direction.NORTH);
            clic(e, dehors, f, Direction.SOUTH);
            egal(etat(e, f), rien[0], "fenêtre ouverte du dehors ou par un autre");
            vrai(!passe(e, f, e.chef), "on passe par une fenêtre fermée");
            clic(e, e.chef, f, Direction.SOUTH);
            egal(etat(e, f), rien[1], "store");
            vrai(!passe(e, f, null), "les balles passent le battant fermé");
            clic(e, e.chef, f, Direction.SOUTH);
            egal(etat(e, f), rien[2], "battant");
            egal(etat(e, f.west()), rien[2], "l'autre moitié du battant");
            vrai(passe(e, f, null) && !passe(e, f, e.chef), "battant ouvert : les balles passent, pas les joueurs");
            e.commeLaSauvegarde(e.t(0));
            egal(BaseClan.load(e.base().save(new net.minecraft.nbt.CompoundTag())).fenetres, e.base().fenetres, "fenêtres relues");
            e.chef.setShiftKeyDown(true);
            clic(e, e.chef, f, Direction.SOUTH);
            e.chef.setShiftKeyDown(false);
            egal(etat(e, f), rien[1], "battant refermé");
            e.base().forces.add("droite");
            e.base().raids.put("droite", new BaseClan.Raid());
            e.base().raids.get("droite").fin = Long.MAX_VALUE;
            Travaux.demander(e.level, e.t(0));
        }).thenWaitUntil(() -> {
            e.commeLaSauvegarde(e.t(0));
            BlockPos f = new BlockPos(28, 2, 20);
            vrai(etat(e, f) == FenetreBlock.Etat.FORCEE && passe(e, f, e.chef), "bâtiment forcé : la fenêtre ne laisse pas passer");
        }).thenSucceed();
    }

    private static FenetreBlock.Etat etat(Essai e, BlockPos f) {
        return e.bloc(e.t(0), f.getX(), f.getY(), f.getZ()).getValue(FenetreBlock.ETAT);
    }

    private static boolean passe(Essai e, BlockPos f, ServerPlayer p) {
        BlockPos pos = e.t(0).monde(f);
        return e.level.getBlockState(pos).getCollisionShape(e.level, pos, p == null ? CollisionContext.empty() : CollisionContext.of(p)).isEmpty();
    }

    /** La limite au-dessus du contour arrête qui vient du dehors, pas qui sort. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void limite(GameTestHelper h) {
        Essai e = new Essai(h, 100_000, Direction.WEST);
        e.installe();
        e.achete(Article.CONTOUR_GRILLAGE, "");
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            BlockPos haut = e.t(0).monde(0, 8, 12), dehors = e.t(0).monde(-1, 8, 12), dedans = e.t(0).monde(1, 8, 12);
            BlockState s = e.level.getBlockState(haut);
            vrai(s.getBlock() instanceof LimiteBlock, "pas de limite : " + s);
            e.chef.teleportTo(dehors.getX() + 0.5, dehors.getY(), dehors.getZ() + 0.5);
            vrai(!s.getCollisionShape(e.level, haut, CollisionContext.of(e.chef)).isEmpty(), "on entre par-dessus le contour");
            e.chef.teleportTo(dedans.getX() + 0.5, dedans.getY(), dedans.getZ() + 0.5);
            vrai(s.getCollisionShape(e.level, haut, CollisionContext.of(e.chef)).isEmpty(), "on ne peut plus sortir");
            vrai(s.getCollisionShape(e.level, haut).isEmpty(), "les balles sont arrêtées");
        }).thenSucceed();
    }

    /** Un intrus qui revient en jeu dans la base est remis dehors ; un membre y reste. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void intrus(GameTestHelper h) {
        Essai e = new Essai(h, 20_000, Direction.NORTH);
        e.installe();
        ServerPlayer dehors = e.joueur(null);
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            BlockPos m = e.t(0).monde(15, 1, 15);
            for (ServerPlayer p : new ServerPlayer[] {dehors, e.chef}) {
                p.teleportTo(m.getX() + 0.5, m.getY(), m.getZ() + 0.5);
                egal(ProtectionTerrains.renvoyer(p), p == dehors, "remis dehors");
                egal(e.t(0).contient(p.blockPosition()), p != dehors, "encore dans le terrain");
            }
        }).thenSucceed();
    }

    /** Meuble à pages : chaque case au bon endroit, rien que du gros sur une étagère, deux joueurs ensemble. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void meubleAPages(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.SOUTH);
        e.installe();
        e.achete(Article.RANGEMENT_MOYEN, "maison:r1");
        e.achete(Article.ETAGERE_PETITE, "maison:e1");
        ServerPlayer membre = e.joueur(e.clan, ClanAccess.Action.CHESTS);
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            Meuble m = e.base().meubles.get("maison:r1");
            BlockPos ici = new BlockPos(12, 1, 12);
            e.chef.getInventory().setItem(9, new ItemStack(Items.DIAMOND, 30));
            clic(e, e.chef, ici, Direction.SOUTH);
            clic(e, membre, ici, Direction.SOUTH);
            vrai(e.chef.containerMenu instanceof MeubleMenu && membre.containerMenu instanceof MeubleMenu, "meuble pas ouvert");
            MeubleMenu a = (MeubleMenu) e.chef.containerMenu, b = (MeubleMenu) membre.containerMenu;
            egal(a.pages(), 2, "pages");
            vrai(!a.clickMenuButton(e.chef, MeubleMenu.AVANT) && a.clickMenuButton(e.chef, MeubleMenu.APRES) && !a.clickMenuButton(e.chef, MeubleMenu.APRES), "pages");
            a.clicked(54, 0, ClickType.QUICK_MOVE, e.chef);
            egal(m.cases[54].getCount(), 30, "diamants en deuxième page");
            b.clickMenuButton(membre, MeubleMenu.APRES);
            b.clicked(0, 0, ClickType.PICKUP, membre);
            vrai(a.getSlot(0).getItem().isEmpty(), "l'autre joueur voit encore l'objet pris");
            a.clicked(0, 0, ClickType.PICKUP, e.chef);
            vrai(a.getCarried().isEmpty(), "objet copié");
            egal(b.getCarried().getCount(), 30, "diamants au curseur");
            membre.closeContainer();
            e.chef.closeContainer();
            egal(membre.getInventory().countItem(Items.DIAMOND) + e.partout(Items.DIAMOND), 30, "diamants");
            // étagère : gros objets seulement
            clic(e, e.chef, new BlockPos(15, 1, 12), Direction.SOUTH);
            MeubleMenu et = (MeubleMenu) e.chef.containerMenu;
            e.chef.getInventory().setItem(10, new ItemStack(Items.IRON_CHESTPLATE));
            e.chef.getInventory().setItem(11, new ItemStack(Items.DIRT));
            et.clicked(6 + 1, 0, ClickType.QUICK_MOVE, e.chef);
            et.clicked(6 + 2, 0, ClickType.QUICK_MOVE, e.chef);
            vrai(e.base().meubles.get("maison:e1").cases[0].is(Items.IRON_CHESTPLATE), "armure pas rangée");
            egal(e.base().meubles.get("maison:e1").occupees(), 1, "objets sur l'étagère");
            // meuble repris pendant qu'il est ouvert : impossible tant qu'il est plein, et l'écran se ferme
            e.non(TerrainsService.retirer(e.chef, "maison:e1"));
            vrai(!(e.chef.containerMenu instanceof MeubleMenu), "écran resté ouvert");
        }).thenSucceed();
    }

    /** Le cœur tenu en main va à sa place dans la maison, et nulle part ailleurs. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void poserLeCoeur(GameTestHelper h) {
        Essai e = new Essai(h, 20_000, Direction.EAST);
        e.installe();
        var groupe = Essai.CLANS.groupes.get(e.clan);
        BlockPos place = new BlockPos(18, 1, 12);
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            e.chef.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(ModItems.COEUR_CLAN.get()));
            clic(e, e.chef, new BlockPos(15, 0, 16), Direction.UP);
            vrai(CoeursClans.place(e.server, groupe) == null && !e.chef.getMainHandItem().isEmpty(), "cœur posé au milieu de la pièce");
            clic(e, e.chef, place.below(), Direction.UP);
            vrai(e.chef.getMainHandItem().isEmpty(), "cœur resté en main");
            e.chef.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(ModItems.COEUR_CLAN.get()));
            clic(e, e.chef, place.below(), Direction.UP);
            vrai(!e.chef.getMainHandItem().isEmpty(), "deuxième cœur accepté");
            e.chef.getInventory().clearContent();
        }).thenWaitUntil(() -> {
            e.commeLaSauvegarde(e.t(0));
            e.bloc(e.t(0), place, ModBlocks.COEUR_CLAN.get());
            egal(CoeursClans.coeur(e.server, groupe).pos(), e.t(0).monde(place), "cœur");
        }).thenSucceed();
    }

    /** Demandes des écrans : de loin ou d'un étranger, rien ; l'état envoyé se relit pareil. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void demandesDesEcrans(GameTestHelper h) {
        Essai e = new Essai(h, 20_000, Direction.SOUTH);
        C2STerrain prendre = new C2STerrain(C2STerrain.Action.PRENDRE, e.t(0).id(), null, "", 0);
        e.chef.teleportTo(0, 100, 0);
        vrai(EcransTerrain.recu(e.chef, prendre) == null, "terrain pris de loin");
        BlockPos c = e.t(0).monde(15, 1, 28);
        ServerPlayer dehors = e.joueur(null);
        e.chef.teleportTo(c.getX(), c.getY(), c.getZ());
        dehors.teleportTo(c.getX(), c.getY(), c.getZ());
        e.non(EcransTerrain.recu(dehors, prendre));
        e.ok(EcransTerrain.recu(e.chef, prendre));
        C2STerrain trousse = new C2STerrain(C2STerrain.Action.MEUBLER, e.t(0).id(), Article.TROUSSE, "maison:s1", 0);
        vrai(EcransTerrain.recu(dehors, trousse) == null, "étranger écouté");
        vrai(EcransTerrain.recu(e.chef, new C2STerrain(C2STerrain.Action.MEUBLER, e.t(0).id(), null, "maison:s1", 0)) == null, "demande sans article");
        vrai(!TerrainsAcces.trousse(e.server, ClaimsTerrains.claim(e.level, e.t(0))), "trousse déjà là");
        e.ok(EcransTerrain.recu(e.chef, trousse));
        vrai(TerrainsAcces.trousse(e.server, ClaimsTerrains.claim(e.level, e.t(0))), "pas de réapparition à la base");
        e.base().boitier("maison").cases[0] = -3;
        VueTerrain v = EcransTerrain.vue(e.chef, e.t(0), VueTerrain.Page.MEUBLE, "maison:s1");
        FriendlyByteBuf b = new FriendlyByteBuf(Unpooled.buffer());
        VueTerrain.encode(v, b);
        int taille = b.readableBytes();
        VueTerrain lu = VueTerrain.decode(b);
        egal(b.readableBytes(), 0, "octets restants");
        vrai(taille < 4096, "paquet trop gros : " + taille);
        egal(lu.place, new VueTerrain.Place("maison:s1", TypePlace.TROUSSE, Article.TROUSSE, 0), "place visée");
        egal(lu.maisons[1], v.maisons[1], "maison 2");
        egal(lu.boitiers.get(0).cases()[0], (byte) -3, "fusible grillé");
        egal(lu.prix(Article.FUSIBLE_RARE).montant(), -1L, "prix du fusible rare");
        h.succeed();
    }
}
