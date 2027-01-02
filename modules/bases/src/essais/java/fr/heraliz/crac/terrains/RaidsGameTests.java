package fr.heraliz.crac.terrains;

import static fr.heraliz.crac.terrains.Essai.egal;
import static fr.heraliz.crac.terrains.Essai.vrai;

import fr.heraliz.crac.heraliz.ClanAccess;
import fr.heraliz.crac.raid.RaidBlockManager;
import fr.heraliz.noyau.api.Matchs;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.AfterBatch;
import net.minecraft.gametest.framework.BeforeBatch;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.projectile.Arrow;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.event.server.ServerStoppingEvent;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/**
 * Raid au décodeur, pillage, alarmes, fenêtres et fonderie. Le temps avance par {@link RaidsTerrain#decalage} : chaque essai fait
 * tout son raid dans un seul tick, pour ne pas vieillir celui des autres.
 */
@GameTestHolder("crac_terrains")
@PrefixGameTestTemplate(false)
public final class RaidsGameTests {
    private static final String VIDE = "vide", LOT = "terrains_raids", MAISON = BaseClan.MAISON, CONTOUR = BaseClan.CONTOUR;
    private static final int TEMPS = 1200;

    private RaidsGameTests() {
    }

    @BeforeBatch(batch = LOT)
    public static void avant(ServerLevel l) {
        TerrainsGameTests.avant(l);
    }

    @AfterBatch(batch = LOT)
    public static void apres(ServerLevel l) {
        TerrainsGameTests.apres(l);
    }

    // ---------------------------------------------------------------------------------------------- outils

    /** Devant le boîtier de ce bâtiment. */
    private static void devant(Essai e, ServerPlayer p, String ou) {
        PlanTerrain.Mural m = PlanTerrain.get(e.server, e.base()).boitiers.get(ou);
        aller(e, p, new BlockPos(m.pos().relative(m.face()).getX(), 1, m.pos().relative(m.face()).getZ()));
    }

    private static void aller(Essai e, ServerPlayer p, BlockPos local) {
        Vec3 v = Vec3.atBottomCenterOf(e.t(0).monde(local));
        p.teleportTo(v.x, v.y, v.z);
    }

    private static void clic(Essai e, ServerPlayer p, BlockPos local, Direction face) {
        BlockPos pos = e.t(0).monde(local);
        Direction f = e.t(0).monde(face);
        p.gameMode.useItemOn(p, e.level, p.getMainHandItem(), InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(pos), f, pos, false));
    }

    private static void donner(ServerPlayer p, Item o, int n) {
        p.getInventory().add(new ItemStack(o, n));
    }

    private static int compte(ServerPlayer p, Item o) {
        return p.getInventory().countItem(o) + (p.containerMenu.getCarried().is(o) ? p.containerMenu.getCarried().getCount() : 0);
    }

    private static void passer(Essai e, long ms) {
        RaidsTerrain.decalage += ms;
        RaidsTerrain.avancer(e.server, List.of(e.clan));
    }

    private static Reponse poser(Essai e, ServerPlayer p, String ou) {
        devant(e, p, ou);
        return RaidsTerrain.poser(p, e.t(0), ou);
    }

    /** Force ce bâtiment avec des gros décodeurs. */
    private static void forcer(Essai e, ServerPlayer p, String ou) {
        for (int i = 0; i < 50 && !e.base().forces.contains(ou); i++) {
            donner(p, ContenuTerrains.DECODEUR_GROS.get(), 1);
            e.ok(poser(e, p, ou));
            passer(e, 12_000);
        }
        vrai(RaidsTerrain.force(e.base(), ou), ou + " tient toujours");
        p.getInventory().clearContent();
    }

    private static boolean ouverte(Essai e, String ou) {
        boolean vu = false;
        for (PlanTerrain.Porte x : PlanTerrain.get(e.server, e.base()).portes) {
            if (x.ou().equals(ou)) {
                BlockState s = e.level.getBlockState(e.t(0).monde(x.pos()));
                vrai(!vu || s.getValue(BlockStateProperties.OPEN) == vu, "portes pas toutes pareilles");
                vu |= s.getValue(BlockStateProperties.OPEN);
            }
        }
        return vu;
    }

    private static BoitierBlock.Etat boitier(Essai e, String ou) {
        return e.level.getBlockState(e.t(0).monde(PlanTerrain.get(e.server, e.base()).boitiers.get(ou).pos())).getValue(BoitierBlock.ETAT);
    }

    /** Un raideur d'un autre clan. */
    private static ServerPlayer raideur(Essai e) {
        return e.joueur(UUID.randomUUID(), ClanAccess.Action.values());
    }

    private static List<String> journal(Essai e) {
        return Essai.CLANS.journaux.getOrDefault(e.clan, List.of());
    }

    private static BlockPos place(Essai e, String cle) {
        return PlanTerrain.get(e.server, e.base()).places.get(cle).pos();
    }

    // ---------------------------------------------------------------------------------------------- raids

    /** Clôture puis maison : points, fusibles grillés, portes ouvertes, rien à acheter pendant, fermeture, repos de deux heures. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void raidComplet(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.EAST);
        e.installe();
        e.achete(Article.CONTOUR_GRILLAGE, "");
        e.achete(Article.ALARME_3, MAISON);
        ServerPlayer r = raideur(e);
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            BaseClan b = e.base();
            b.boitier(MAISON).cases[0] = b.boitier(MAISON).cases[1] = b.boitier(MAISON).cases[4] = 1;
            egal(b.defense(MAISON), 8, "défense de la maison");
            donner(r, ContenuTerrains.DECODEUR_MOYEN.get(), 2);
            donner(r, ContenuTerrains.DECODEUR_GROS.get(), 1);
            // en match : rien
            UUID qui = r.getUUID();
            Matchs.brancher(new Matchs.Fournisseur() {
                public boolean enMatch(UUID j) {
                    return qui.equals(j);
                }

                public String partie(UUID j) {
                    return null;
                }

                public String equipe(UUID j) {
                    return null;
                }

                public int couleurEquipe(UUID j) {
                    return -1;
                }

                public boolean spectateur(UUID j) {
                    return false;
                }
            });
            Reponse enMatch = poser(e, r, CONTOUR);
            Matchs.brancher(null);
            e.non(enMatch);
            // du dehors, la maison attend la clôture
            aller(e, r, new BlockPos(15, 1, 30));
            e.non(RaidsTerrain.poser(r, e.t(0), MAISON));
            e.non(poser(e, e.chef, CONTOUR));
            vrai(!RaidBlockManager.isRaidBlocked(e.level, Essai.CLANS.groupes.get(e.clan)), "bloqué sans raid");
            e.ok(poser(e, r, CONTOUR));
            egal(b.raids.get(CONTOUR).total, 2, "défense de la clôture");
            egal(compte(r, ContenuTerrains.DECODEUR_MOYEN.get()), 1, "le plus petit est parti");
            vrai(RaidBlockManager.isRaidBlocked(e.level, Essai.CLANS.groupes.get(e.clan)), "pas de blocage de raid");
            vrai(fr.heraliz.noyau.api.CombatTag.estTague(r), "pas de tag de combat");
            e.non(poser(e, r, CONTOUR));   // un seul à la fois
            e.non(TerrainsService.acheter(e.chef, Article.MAISON_2, MAISON));
            passer(e, 6_000);
            vrai(!b.forces.contains(CONTOUR), "trop tôt");
            passer(e, 6_000);
            vrai(RaidsTerrain.force(b, CONTOUR) && ouverte(e, CONTOUR) && !ouverte(e, MAISON), "clôture pas ouverte");
            // dans la cour
            e.ok(poser(e, r, MAISON));
            egal(compte(r, ContenuTerrains.DECODEUR_GROS.get()), 0, "le gros d'abord");
            egal(boitier(e, MAISON), BoitierBlock.Etat.ATTAQUE, "boîtier");
            BlockPos al = PlanTerrain.get(e.server, b).alarmes.stream().filter(x -> x.ou().equals(MAISON)).findFirst().orElseThrow().pos();
            vrai(e.level.getBlockState(e.t(0).monde(al)).getValue(AlarmeBlock.ALLUMEE), "alarme éteinte");
            VueTerrain v = RaidsTerrain.vue(r, e.t(0), e.clan, b, MAISON, true);
            egal(new int[] {v.raid.reste(), v.raid.total(), v.raid.encore(), v.raid.surSoi()}[2], 1, "encore un après");
            vrai(!v.raid.absent() && v.raid.msRestants() > 11_000 && v.maj, "écran du raideur");
            passer(e, 12_000);
            egal(b.raids.get(MAISON).reste(), 3, "reste");
            e.ok(poser(e, r, MAISON));
            passer(e, 12_000);
            vrai(RaidsTerrain.force(b, MAISON) && ouverte(e, MAISON), "maison pas ouverte");
            egal(b.boitier(MAISON).grilles(), 3, "fusibles grillés");
            egal(b.boitier(MAISON).bons(), 0, "fusibles bons");
            egal(boitier(e, MAISON), BoitierBlock.Etat.FORCE, "boîtier forcé");
            vrai(RaidsTerrain.coeurOuvert(e.level, e.t(0).monde(new BlockPos(18, 1, 12))), "cœur encore à l'abri");
            vrai(TerrainsDonnees.get(e.server).raids.contains(e.clan), "raid pas suivi");
            vrai(journal(e).contains("crac.journal.terrain.raid.maison") && journal(e).contains("crac.journal.terrain.force.contour"), "journal : " + journal(e));
            // personne ne referme, même le clan
            RaidBlockManager.clear(e.level, Essai.CLANS.groupes.get(e.clan));
            e.non(TerrainsService.reparer(e.chef, MAISON, -1));
            PlanTerrain.Porte po = PlanTerrain.get(e.server, b).portes.stream().filter(x -> x.ou().equals(MAISON)).findFirst().orElseThrow();
            clic(e, e.chef, po.pos(), po.face());
            vrai(ouverte(e, MAISON), "porte refermée pendant le raid");
            passer(e, 7 * 60_000);
            vrai(b.forces.isEmpty() && !ouverte(e, MAISON) && !ouverte(e, CONTOUR), "pas refermé");
            vrai(!e.level.getBlockState(e.t(0).monde(al)).getValue(AlarmeBlock.ALLUMEE), "alarme restée allumée");
            vrai(!TerrainsDonnees.get(e.server).raids.contains(e.clan), "raid encore suivi");
            vrai(!RaidsTerrain.coeurOuvert(e.level, e.t(0).monde(new BlockPos(18, 1, 12))), "cœur resté ouvert");
            donner(r, ContenuTerrains.DECODEUR_GROS.get(), 3);
            e.non(poser(e, r, MAISON));
            e.ok(TerrainsService.reparer(e.chef, MAISON, -1));
            passer(e, 119 * 60_000);
            e.non(poser(e, r, MAISON));
            passer(e, 2 * 60_000);
            e.ok(poser(e, r, CONTOUR));
            egal(compte(r, ContenuTerrains.DECODEUR_GROS.get()), 2, "décodeurs");
            RaidsTerrain.oublier(e.server, e.clan, b);
            egal(compte(r, ContenuTerrains.DECODEUR_GROS.get()), 3, "décodeur en cours rendu quand la base s'en va");
        }).thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenSucceed();
    }

    /** Cinq minutes sans décodeur : la défense remonte entière, aucun fusible ne grille. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void raidAbandonne(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.SOUTH);
        e.installe();
        ServerPlayer r = raideur(e);
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            BaseClan b = e.base();
            b.boitier(MAISON).cases[0] = 4;
            donner(r, ContenuTerrains.DECODEUR_GROS.get(), 4);
            e.ok(poser(e, r, MAISON));
            passer(e, 12_000);
            egal(b.raids.get(MAISON).reste(), 20, "reste");
            passer(e, 4 * 60_000);
            egal(b.raids.get(MAISON).reste(), 20, "abandonné trop tôt");
            e.ok(poser(e, r, MAISON));   // le compte repart de la fin du dernier
            passer(e, 12_000);
            passer(e, 4 * 60_000);
            egal(b.raids.get(MAISON).reste(), 15, "reste");
            passer(e, 60_000);
            vrai(!b.raids.containsKey(MAISON) && b.boitier(MAISON).bons() == 1 && b.defense(MAISON) == 25, "la défense n'est pas remontée");
            vrai(boitier(e, MAISON) != BoitierBlock.Etat.ATTAQUE && journal(e).contains("crac.journal.terrain.tenu.maison"), "boîtier ou journal");
            e.ok(poser(e, r, MAISON));   // pas de repos après un raid raté
            RaidsTerrain.oublier(e.server, e.clan, b);
        }).thenSucceed();
    }

    /** Clan absent depuis quinze minutes : défense doublée, et gardée si un membre revient en plein raid. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void clanAbsent(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.WEST);
        e.installe();
        e.achete(Article.CONTOUR_BOIS, "");   // n'arrête personne : la maison se force tout de suite
        ServerPlayer r = raideur(e);
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            BaseClan b = e.base();
            vrai(!RaidsTerrain.absent(e.server, e.clan, b), "le chef est là");
            e.server.getPlayerList().remove(e.chef);
            vrai(b.vuLe > 0 && !RaidsTerrain.absent(e.server, e.clan, b), "absent tout de suite");
            passer(e, 14 * 60_000);
            vrai(!RaidsTerrain.absent(e.server, e.clan, b), "absent trop tôt");
            passer(e, 2 * 60_000);
            donner(r, ContenuTerrains.DECODEUR_PETIT.get(), 2);
            devant(e, r, MAISON);
            VueTerrain.Raid v = RaidsTerrain.vue(r, e.t(0), e.clan, b, MAISON, false).raid;
            vrai(v.absent() && v.total() == 10 && v.encore() == 10, "l'écran ne dit pas ×2 : " + v);
            e.ok(poser(e, r, MAISON));
            e.joueur(e.clan, ClanAccess.Action.CHESTS);
            passer(e, 12_000);
            egal(b.raids.get(MAISON).reste(), 9, "défense doublée");
            vrai(RaidsTerrain.vue(r, e.t(0), e.clan, b, MAISON, false).raid.absent(), "fixé au début du raid");
            RaidsTerrain.oublier(e.server, e.clan, b);
        }).thenSucceed();
    }

    /** Deux raideurs se relaient : l'avancée est au boîtier ; mort, trop loin ou à peine parti : le décodeur en cours est perdu, pas les autres. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void relaisEtMort(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.NORTH);
        e.installe();
        ServerPlayer r1 = raideur(e), r2 = raideur(e);
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            BaseClan b = e.base();
            b.boitier(MAISON).cases[0] = 3;   // 5 + 5
            Item moyen = ContenuTerrains.DECODEUR_MOYEN.get();
            donner(r1, moyen, 3);
            donner(r2, moyen, 3);
            // par les vrais chemins : clic sur le boîtier, puis bouton de l'écran ; de loin ou depuis son propre clan, rien
            devant(e, r1, MAISON);
            clic(e, r1, PlanTerrain.get(e.server, b).boitiers.get(MAISON).pos(), Direction.SOUTH);
            C2STerrain demande = new C2STerrain(C2STerrain.Action.DECODEUR, e.t(0).id(), null, MAISON, 0);
            vrai(EcransTerrain.recu(e.chef, demande) == null, "son propre clan");
            aller(e, r1, new BlockPos(1, 1, 1));
            e.non(EcransTerrain.recu(r1, demande));
            devant(e, r1, MAISON);
            e.ok(EcransTerrain.recu(r1, demande));
            e.non(poser(e, r2, MAISON));
            egal(compte(r2, moyen), 3, "décodeur refusé mais pris");
            passer(e, 12_000);
            e.ok(poser(e, r2, MAISON));
            passer(e, 12_000);
            egal(b.raids.get(MAISON).reste(), 4, "relais");
            e.ok(poser(e, r1, MAISON));
            aller(e, r1, new BlockPos(1, 1, 1));
            passer(e, 1_000);
            devant(e, r1, MAISON);
            passer(e, 12_000);
            egal(b.raids.get(MAISON).reste(), 4, "parti trop loin");
            e.ok(poser(e, r2, MAISON));
            r2.setHealth(0);
            passer(e, 12_000);
            egal(b.raids.get(MAISON).reste(), 4, "mort : décodeur compté");
            e.non(poser(e, r2, MAISON));
            egal(compte(r1, moyen) + compte(r2, moyen), 2, "décodeurs restants");
            r2.setHealth(20);
            r1.getInventory().clearContent();
            donner(r1, ContenuTerrains.DECODEUR_PETIT.get(), 1);
            donner(r1, moyen, 1);
            e.ok(poser(e, r1, MAISON));
            passer(e, 12_000);
            e.ok(poser(e, r1, MAISON));
            passer(e, 12_000);
            vrai(RaidsTerrain.force(b, MAISON), "pas forcé");
            RaidsTerrain.oublier(e.server, e.clan, b);
        }).thenSucceed();
    }

    /** Arrêt du serveur en plein raid : décodeur rendu, avancée gardée, le temps de l'arrêt ne compte pas ; même chose bâtiment ouvert. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void arretEnPleinRaid(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.EAST);
        e.installe();
        ServerPlayer r = raideur(e);
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            BaseClan b = e.base();
            b.boitier(MAISON).cases[0] = 3;
            donner(r, ContenuTerrains.DECODEUR_GROS.get(), 3);
            e.ok(poser(e, r, MAISON));
            passer(e, 12_000);
            e.ok(poser(e, r, MAISON));
            RaidsTerrain.arreter(new ServerStoppingEvent(e.server));
            egal(compte(r, ContenuTerrains.DECODEUR_GROS.get()), 2, "décodeur pas rendu");
            e.non(poser(e, r, MAISON));
            long t = RaidsTerrain.decalage;
            RaidsTerrain.arrete(new ServerStoppedEvent(e.server));
            RaidsTerrain.decalage = t + 8 * 3_600_000L;
            TerrainsDonnees.get(e.server).raids.clear();   // la liste se refait d'après les bases
            RaidsTerrain.reprendre(e.server);
            BaseClan relue = BaseClan.load(b.save(new CompoundTag()));
            egal(relue.raids.get(MAISON).reste(), 5, "avancée relue");
            passer(e, 60_000);
            egal(b.raids.get(MAISON).reste(), 5, "raid perdu pendant l'arrêt");
            e.ok(poser(e, r, MAISON));
            passer(e, 12_000);
            vrai(RaidsTerrain.force(b, MAISON), "pas forcé");
            passer(e, 60_000);
            RaidsTerrain.suspendre(e.server);
            RaidsTerrain.decalage += 8 * 3_600_000L;
            RaidsTerrain.reprendre(e.server);
            passer(e, 5 * 60_000);
            vrai(RaidsTerrain.force(b, MAISON) && ouverte(e, MAISON), "refermé pendant l'arrêt");
            passer(e, 60_000);
            vrai(!b.forces.contains(MAISON) && !ouverte(e, MAISON), "jamais refermé");
        }).thenSucceed();
    }

    // ---------------------------------------------------------------------------------------------- pillage

    /** Caisse pillée à deux, avec un membre du clan : rien ne se copie ; l'écran se ferme avec la maison. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void pillageADeux(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.SOUTH);
        e.installe();
        e.achete(Article.RANGEMENT_PETIT, "maison:r1");
        ServerPlayer r1 = raideur(e), r2 = raideur(e);
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            BaseClan b = e.base();
            Meuble m = b.meubles.get("maison:r1");
            m.cases[0] = new ItemStack(Items.DIAMOND, 40);
            m.cases[1] = new ItemStack(Items.EMERALD, 10);
            BlockPos ici = place(e, "maison:r1"), pres = ici.relative(PlanTerrain.get(e.server, b).places.get("maison:r1").face());
            aller(e, r1, pres);
            clic(e, r1, ici, Direction.UP);
            vrai(!(r1.containerMenu instanceof MeubleMenu), "pillé sans raid");
            forcer(e, r1, MAISON);
            for (ServerPlayer p : new ServerPlayer[] {r1, r2, e.chef}) {
                aller(e, p, pres);
                clic(e, p, ici, Direction.UP);
                vrai(p.containerMenu instanceof MeubleMenu, "caisse fermée");
            }
            r1.containerMenu.clicked(0, 0, ClickType.PICKUP, r1);
            r2.containerMenu.clicked(0, 0, ClickType.QUICK_MOVE, r2);
            e.chef.containerMenu.clicked(0, 0, ClickType.PICKUP, e.chef);
            r2.containerMenu.clicked(1, 0, ClickType.QUICK_MOVE, r2);
            r1.containerMenu.clicked(1, 0, ClickType.QUICK_MOVE, r1);
            egal(new int[] {compte(r1, Items.DIAMOND), compte(r2, Items.DIAMOND), compte(e.chef, Items.DIAMOND)}[0], 40, "diamants");
            egal(compte(r2, Items.DIAMOND) + compte(e.chef, Items.DIAMOND) + compte(r1, Items.EMERALD), 0, "copie");
            egal(compte(r2, Items.EMERALD), 10, "émeraudes");
            passer(e, 7 * 60_000);
            vrai(!(r1.containerMenu instanceof MeubleMenu) && !(r2.containerMenu instanceof MeubleMenu), "écran resté ouvert");
            vrai(e.chef.containerMenu instanceof MeubleMenu, "fermé aussi au clan");
            e.chef.closeContainer();
            egal(compte(r1, Items.DIAMOND), 40, "diamants du curseur perdus");
            vrai(m.vide(), "reste dans la caisse");
            clic(e, r1, ici, Direction.UP);
            vrai(!(r1.containerMenu instanceof MeubleMenu), "pillé maison refermée");
        }).thenSucceed();
    }

    /** Coffre-fort : dix secondes et un passe-partout, pour ce meuble seulement, jusqu'à la fermeture. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void passePartout(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.WEST);
        e.installe();
        e.achete(Article.COFFRE_FORT_PETIT, "maison:r1");
        e.achete(Article.ARMOIRE_SECURISEE_PETITE, "maison:e1");
        ServerPlayer r1 = raideur(e), r2 = raideur(e);
        Item cle = ContenuTerrains.PASSE_PARTOUT.get();
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            BaseClan b = e.base();
            PlanTerrain plan = PlanTerrain.get(e.server, b);
            BlockPos coffre = place(e, "maison:r1"), armoire = place(e, "maison:e1");
            BlockPos pres = coffre.relative(plan.places.get("maison:r1").face()), pres2 = armoire.relative(plan.places.get("maison:e1").face());
            forcer(e, r1, MAISON);
            aller(e, r1, pres);
            clic(e, r1, coffre, Direction.UP);
            vrai(!(r1.containerMenu instanceof MeubleMenu), "coffre ouvert sans passe-partout");
            donner(r1, cle, 2);
            clic(e, r1, coffre, Direction.UP);
            passer(e, 5_000);
            vrai(!(r1.containerMenu instanceof MeubleMenu), "trop vite");
            aller(e, r1, new BlockPos(1, 1, 1));
            passer(e, 1_000);
            aller(e, r1, pres);
            passer(e, 10_000);
            vrai(!(r1.containerMenu instanceof MeubleMenu) && compte(r1, cle) == 2, "serrure ouverte de loin");
            clic(e, r1, coffre, Direction.UP);
            passer(e, 10_000);
            vrai(r1.containerMenu instanceof MeubleMenu, "coffre resté fermé");
            egal(compte(r1, cle), 1, "passe-partout");
            aller(e, r2, pres);
            clic(e, r2, coffre, Direction.UP);
            vrai(r2.containerMenu instanceof MeubleMenu, "ouvert pour un seul");
            r2.closeContainer();
            aller(e, r2, pres2);
            clic(e, r2, armoire, Direction.UP);
            vrai(!(r2.containerMenu instanceof MeubleMenu), "l'armoire s'est ouverte aussi");
            egal(BaseClan.load(b.save(new CompoundTag())).raids.get(MAISON).crochetes, java.util.Set.of("maison:r1"), "serrure relue");
            passer(e, 7 * 60_000);
            vrai(!(r1.containerMenu instanceof MeubleMenu) && b.raids.get(MAISON).crochetes.isEmpty(), "coffre resté ouvert");
        }).thenSucceed();
    }

    /** Fermeture avec un joueur sur le seuil, un autre dedans : le premier est dehors, le second ressort seul ; reconnecté, il est renvoyé. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void fermetureSurLeSeuil(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.NORTH);
        e.installe();
        ServerPlayer r1 = raideur(e), r2 = raideur(e);
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            BaseClan b = e.base();
            PlanTerrain plan = PlanTerrain.get(e.server, b);
            PlanTerrain.Porte po = plan.portes.stream().filter(x -> x.ou().equals(MAISON)).findFirst().orElseThrow();
            BlockPos dedans = new BlockPos(15, 1, 15);
            egal(plan.batimentDe(dedans), MAISON, "dedans");
            forcer(e, r1, MAISON);
            aller(e, r1, po.pos());
            aller(e, r2, dedans);
            vrai(!ProtectionTerrains.renvoyer(r2), "renvoyé d'une maison ouverte");
            passer(e, 7 * 60_000);
            vrai(!ouverte(e, MAISON), "pas refermée");
            vrai(!MAISON.equals(plan.batimentDe(e.t(0).local(r1.blockPosition()))) && e.level.noCollision(r1), "coincé dans la porte");
            egal(e.t(0).local(r2.blockPosition()), dedans, "bougé alors qu'il était dedans");
            clic(e, r1, po.pos(), po.face());
            vrai(!MAISON.equals(plan.batimentDe(e.t(0).local(r1.blockPosition()))), "on entre maison fermée");
            aller(e, r2, new BlockPos(15, 1, 17));
            clic(e, r2, po.pos(), po.face().getOpposite());
            vrai(!ouverte(e, MAISON) && !MAISON.equals(plan.batimentDe(e.t(0).local(r2.blockPosition()))) && e.level.noCollision(r2), "enfermé");
            aller(e, r2, dedans);
            vrai(ProtectionTerrains.renvoyer(r2) && !e.t(0).contient(r2.blockPosition()), "caché dedans");
        }).thenSucceed();
    }

    /** Une vraie balle (rayon de collision, comme TaCZ) : arrêtée par la vitre fermée, elle passe battant ouvert ou maison forcée. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void ballesEtFenetre(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.EAST);
        e.installe();
        e.achete(Article.ENTREPOT, "droite");
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            PlanTerrain.Fenetre f = PlanTerrain.get(e.server, e.base()).fenetres.values().iterator().next();
            BlockPos pos = e.t(0).monde(f.pos());
            for (FenetreBlock.Etat etat : FenetreBlock.Etat.values()) {
                e.level.setBlock(pos, e.level.getBlockState(pos).setValue(FenetreBlock.ETAT, etat), 2 | 16);
                Direction d = e.t(0).monde(f.face());
                Vec3 c = Vec3.atCenterOf(pos), n = Vec3.atLowerCornerOf(d.getNormal()).scale(0.9);
                Arrow balle = new Arrow(EntityType.ARROW, e.level);
                for (Vec3 de : new Vec3[] {c.add(n), c.subtract(n)}) {
                    HitResult r = e.level.clip(new ClipContext(de, c.scale(2).subtract(de), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, balle));
                    egal(r.getType() == HitResult.Type.MISS, etat == FenetreBlock.Etat.OUVERTE || etat == FenetreBlock.Etat.FORCEE, "balle, fenêtre " + etat);
                }
            }
        }).thenSucceed();
    }

    // ---------------------------------------------------------------------------------------------- fonderie

    /** Quatre files au plus, avancée d'après l'heure, arrêt du serveur compris ; rien ne se prend deux fois ; pillée avec le bâtiment. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void fonderie(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.SOUTH);
        e.installe();
        e.achete(Article.FONDERIE, "gauche");
        ServerPlayer r = raideur(e);
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            BaseClan b = e.base();
            BlockPos four = place(e, "gauche:f1");
            vrai(e.level.getBlockState(e.t(0).monde(four)).is(ContenuTerrains.FOUR.get()), "pas de four");
            Item lingot = ContenuTerrains.LINGOTS.get(Fonte.METAL).get();
            long d = RaidsTerrain.maintenant();
            b.fonte[0] = new Fonderie.File(Fonte.METAL, d, 60_000, 10, 6);
            b.fonte[1] = new Fonderie.File(Fonte.METAL, d, 60_000, 4, 6);
            BaseClan relue = BaseClan.load(b.save(new CompoundTag()));
            egal(relue.fonte[1].lingots, 4, "file relue");
            vrai(relue.fonte[2] == null, "file vide relue");
            e.non(Fonderie.prendre(e.chef, e.clan));
            RaidsTerrain.decalage += 150_000;
            e.ok(Fonderie.prendre(e.chef, e.clan));
            egal(compte(e.chef, lingot), 4, "deux par file");
            e.non(Fonderie.prendre(e.chef, e.clan));
            vrai(EcransTerrain.recu(r, new C2STerrain(C2STerrain.Action.LINGOTS, e.t(0).id(), null, "", 0)) == null, "étranger écouté");
            e.non(TerrainsService.demolir(e.chef, "gauche"));
            RaidsTerrain.suspendre(e.server);   // long arrêt : le four continue
            RaidsTerrain.decalage += 48 * 3_600_000L;
            RaidsTerrain.reprendre(e.server);
            VueTerrain v = EcransTerrain.vue(e.chef, e.t(0), VueTerrain.Page.FONDERIE, "");
            egal(v.files.get(0), new VueTerrain.File(Fonte.METAL, 8, 8, 0), "file finie");
            vrai(v.files.get(2).sorte() == null && v.recettes.size() == 2, "écran");
            e.chef.getInventory().items.replaceAll(s -> s.isEmpty() ? new ItemStack(Items.STICK) : s);
            e.chef.getInventory().items.set(0, new ItemStack(Items.STICK));
            e.non(Fonderie.prendre(e.chef, e.clan));   // plus de place
            vrai(b.fonte[0] != null && b.fonte[1] != null, "lingots perdus");
            e.chef.getInventory().clearContent();
            e.ok(Fonderie.prendre(e.chef, e.clan));
            egal(compte(e.chef, lingot), 10, "le reste");
            vrai(!Fonderie.occupee(b), "files pas rendues");
            // remplir une file : sans HeraliZ Récolte, pas de minerai
            e.non(Fonderie.fondre(e.chef, e.clan, 0));
            e.non(Fonderie.fondre(e.chef, e.clan, 7));
            // pillée
            b.fonte[0] = new Fonderie.File(Fonte.TITANE, RaidsTerrain.maintenant() - 1_000_000, 60_000, 3, 3);
            BlockPos pres = four.relative(PlanTerrain.get(e.server, b).places.get("gauche:f1").face());
            aller(e, r, pres);
            clic(e, r, four, Direction.UP);
            egal(compte(r, ContenuTerrains.LINGOTS.get(Fonte.TITANE).get()), 0, "pillée bâtiment fermé");
            forcer(e, r, "gauche");
            aller(e, r, pres);
            clic(e, r, four, Direction.UP);
            egal(compte(r, ContenuTerrains.LINGOTS.get(Fonte.TITANE).get()), 3, "lingots pillés");
            vrai(!Fonderie.occupee(b), "pillable deux fois");
            RaidsTerrain.oublier(e.server, e.clan, b);
        }).thenSucceed();
    }
}
