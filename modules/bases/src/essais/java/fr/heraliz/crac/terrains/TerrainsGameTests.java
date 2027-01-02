package fr.heraliz.crac.terrains;

import static fr.heraliz.crac.terrains.Essai.egal;
import static fr.heraliz.crac.terrains.Essai.vrai;

import fr.heraliz.crac.claim.Claim;
import fr.heraliz.crac.heraliz.ClanAccess;
import fr.heraliz.crac.heraliz.CoeursClans;
import fr.heraliz.crac.registry.ModBlocks;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.GlobalPos;
import net.minecraft.gametest.framework.AfterBatch;
import net.minecraft.gametest.framework.BeforeBatch;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Terrains de clan : achats, améliorations, déménagement, droits, fusibles, arrêt en pleine pose. */
@GameTestHolder("crac_terrains")
@PrefixGameTestTemplate(false)
public final class TerrainsGameTests {
    private static final String VIDE = "vide", LOT = "terrains", ARRET = "terrains_arret";
    private static final int TEMPS = 1200;

    private TerrainsGameTests() {
    }

    @BeforeBatch(batch = LOT)
    public static void avant(ServerLevel l) {
        Systeme.fixer(Systeme.TERRAINS);
        Modele.dossier("terrains_essai");
        PlanTerrain.oublier();
        Modele.dossier("terrains_essai");
    }

    @AfterBatch(batch = LOT)
    public static void apres(ServerLevel l) {
        Systeme.fixer(Systeme.RUST);
        PontClans.fixer(null);
    }

    @BeforeBatch(batch = ARRET)
    public static void avantArret(ServerLevel l) {
        avant(l);
    }

    @AfterBatch(batch = ARRET)
    public static void apresArret(ServerLevel l) {
        apres(l);
    }

    /** Premier terrain : payé une fois, maison 1 bâtie, zone du clan, retour à la base. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void prendre(GameTestHelper h) {
        Essai e = new Essai(h, 7_499, Direction.SOUTH);
        e.non(TerrainsService.prendre(e.chef, e.t(0).id()));
        egal(e.solde(), 7_499L, "banque après un refus");
        vrai(TerrainsDonnees.get(e.server).clan(e.t(0).id()) == null, "terrain donné sans argent");
        Essai.CLANS.banque.put(e.clan, 10_000L);
        e.installe();
        egal(e.solde(), 2_500L, "banque");
        egal(e.base().maison, 1, "maison");
        Claim c = ClaimsTerrains.claim(e.level, e.t(0));
        vrai(c != null && c.estTerrain() && c.home() != null, "zone du clan absente");
        e.non(TerrainsService.prendre(e.chef, e.t(0).id()));
        egal(e.solde(), 2_500L, "banque après un second clic");
        h.succeedWhen(() -> {
            e.commeLaSauvegarde(e.t(0));
            e.bloc(e.t(0), new net.minecraft.core.BlockPos(11, 1, 11), Blocks.OAK_PLANKS);
        });
    }

    /** /rtp et la carte : un terrain libre est proposé et montré libre, plus jamais une fois pris ; la carte ne dit pas par qui. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void terrainsLibres(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.SOUTH, Direction.EAST);
        int tous = ListeTerrains.get().tous().size();
        vrai(TerrainsService.libres(e.server, tous).containsAll(e.terrains), "terrain libre pas proposé");
        vrai(TerrainsService.libres(e.server, 1).size() == 1, "un seul demandé");
        egal(etat(e, e.chef, 0), 0, "carte avant");
        ServerPlayer autre = e.joueur(null);
        e.installe();
        vrai(!TerrainsService.libres(e.server, tous).contains(e.t(0)), "terrain pris encore proposé");
        egal(etat(e, e.chef, 0), 1, "carte du clan");
        egal(etat(e, autre, 0), 2, "carte d'un autre");
        egal(etat(e, e.chef, 1), 0, "carte, second terrain");
        Systeme.fixer(Systeme.RUST);
        vrai(fr.heraliz.crac.api.BaseCracApi.terrains(e.server, e.chef.getUUID()) == null, "RUST : aucun terrain sur la carte");
        Systeme.fixer(Systeme.TERRAINS);
        h.succeed();
    }

    /** La vitrine du staff : une base entière meublée, ouvrants ouverts puis refermés ; refusée ailleurs que sur une vitrine. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void vitrine(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.EAST, Direction.SOUTH);
        Terrain t = e.t(0);
        net.minecraft.commands.CommandSourceStack s = e.server.createCommandSourceStack().withLevel(e.level);
        egal(e.server.getCommands().performPrefixedCommand(s, "terrain vitrine " + t.id() + " 2 2 garage garage meuble"), 1, "/terrain vitrine");
        egal(e.server.getCommands().performPrefixedCommand(s, "terrain ouvrants " + e.t(1).id() + " 2"), 0, "ouvrants hors d'une vitrine");
        PlanTerrain plan = PlanTerrain.get(e.server, TerrainsDonnees.get(e.server).clan(t.id()));
        vrai(plan.boitiers.keySet().containsAll(java.util.List.of("maison", "contour", "gauche", "droite")), "bâtiments : " + plan.boitiers.keySet());
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(t)).thenExecute(() -> {
            for (int etat : new int[]{2, 0}) {
                egal(e.server.getCommands().performPrefixedCommand(s, "terrain ouvrants " + t.id() + " " + etat), 1, "/terrain ouvrants");
                for (PlanTerrain.Porte p : plan.portes) {
                    vrai(e.level.getBlockState(t.monde(p.pos())).getValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.OPEN) == (etat == 2), p.ou() + " : porte à " + etat);
                }
                for (PlanTerrain.Fenetre f : plan.fenetres.values()) {
                    egal(e.level.getBlockState(t.monde(f.pos())).getValue(FenetreBlock.ETAT).ordinal(), etat, f.cle());
                }
            }
            egal(e.server.getCommands().performPrefixedCommand(s, "terrain vitrine " + t.id() + " 0 0"), 1, "vitrine retirée");
            vrai(TerrainsDonnees.get(e.server).clan(t.id()) == null, "vitrine encore prise");
        }).thenSucceed();
    }

    /** La vraie liste de l'île : chaque ligne du fichier devient un terrain, aucune refusée ni de trop près d'une autre. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void listeDeLIle(GameTestHelper h) throws java.io.IOException {
        java.nio.file.Path d = java.nio.file.Path.of("").toAbsolutePath();
        while (d != null && !java.nio.file.Files.isDirectory(d.resolve("serveur/config/crac"))) {
            d = d.getParent();
        }
        vrai(d != null, "dépôt introuvable");
        java.nio.file.Path f = d.resolve("serveur/config/crac/terrains.json");
        int lignes = com.google.gson.JsonParser.parseString(java.nio.file.Files.readString(f)).getAsJsonObject().getAsJsonArray("terrains").size();
        vrai(lignes > 0, "liste vide");
        java.util.Map<String, Terrain> lus = ListeTerrains.lire(f);
        egal(lus.size(), lignes, "terrains lus");
        try {
            ListeTerrains.composer(lus, java.util.List.of());
            egal(ListeTerrains.get().tous().size(), lignes, "terrains gardés");
            for (Terrain t : lus.values()) {
                vrai(ListeTerrains.get().a(t.centre().getX(), t.centre().getY(), t.centre().getZ()) == t, t.id() + " introuvable par son centre");
            }
        } finally {
            TerrainsVie.composer(h.getLevel().getServer());
        }
        h.succeed();
    }

    /** Rien ne se pose sur un terrain, même vide ; ce qui traîne dessus quand un clan le prend est posé dehors. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void rienSurUnTerrain(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.WEST);
        BlockPos c = e.t(0).centre();
        for (int s = -1; s <= 1; s += 2) {
            vrai(fr.heraliz.crac.api.BaseCracApi.terrainPres(e.level, c.getX() + 15 * s, c.getZ() - 15 * s, 0), "coin du terrain libre");
            vrai(!fr.heraliz.crac.api.BaseCracApi.terrainPres(e.level, c.getX() + 16 * s, c.getZ(), 0), "juste dehors");
            vrai(fr.heraliz.crac.api.BaseCracApi.terrainPres(e.level, c.getX(), c.getZ() + 20 * s, 5), "couronne qui dépasse dedans");
            vrai(!fr.heraliz.crac.api.BaseCracApi.terrainPres(e.level, c.getX(), c.getZ() + 21 * s, 5), "couronne dehors");
            vrai(fr.heraliz.crac.claim.ClaimManager.basePres(e.level, c.getX() + 23 * s, c.getZ(), 48), "largage contre un terrain libre");
            vrai(!fr.heraliz.crac.claim.ClaimManager.basePres(e.level, c.getX(), c.getZ() + 24 * s, 48), "terrain libre : 8 blocs suffisent");
        }
        Systeme.fixer(Systeme.RUST);
        vrai(!fr.heraliz.crac.api.BaseCracApi.terrainPres(e.level, c.getX(), c.getZ(), 5), "RUST : aucun terrain");
        vrai(!fr.heraliz.crac.claim.ClaimManager.basePres(e.level, c.getX(), c.getZ(), 48), "RUST : aucune base");
        Systeme.fixer(Systeme.TERRAINS);
        h.startSequence().thenIdle(20).thenExecute(() -> deblaye(e, c)).thenSucceed();   // le temps que ses tronçons reçoivent leurs entités
    }

    private static void deblaye(Essai e, BlockPos c) {
        java.util.List<net.minecraft.world.entity.Entity> restes = new java.util.ArrayList<>();
        for (int i = 0; i < 9; i++) {
            net.minecraft.world.entity.Entity x = (i % 2 == 0 ? net.minecraft.world.entity.EntityType.ARMOR_STAND : net.minecraft.world.entity.EntityType.MINECART).create(e.level);
            x.setNoGravity(true);
            x.moveTo(c.getX() - 12 + i * 3, c.getY() + 1, c.getZ() + 0.5);
            e.level.addFreshEntity(x);
            restes.add(x);
        }
        e.installe();
        for (net.minecraft.world.entity.Entity x : restes) {
            vrai(x.isAlive() && !e.t(0).contient(x.blockPosition()), "resté sur le terrain en " + x.blockPosition().toShortString());
            x.discard();
        }
        vrai(fr.heraliz.crac.claim.ClaimManager.basePres(e.level, c.getX() + 60, c.getZ(), 48), "base d'un clan : toute la distance");
    }

    private static int etat(Essai e, ServerPlayer p, int i) {
        int[] l = fr.heraliz.crac.api.BaseCracApi.terrains(e.server, p.getUUID());
        for (int n = 0; n + 2 < l.length; n += 3) {
            if (l[n] == e.t(i).centre().getX() && l[n + 1] == e.t(i).centre().getZ()) {
                return l[n + 2];
            }
        }
        return -1;
    }

    /** Droits : sans le droit de gérer, rien ne s'achète ; un étranger ne fait rien ; la maison qu'il faut se respecte. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void droits(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.SOUTH);
        ServerPlayer membre = e.joueur(e.clan, ClanAccess.Action.BUILD, ClanAccess.Action.CHESTS), dehors = e.joueur(null);
        e.non(TerrainsService.prendre(membre, e.t(0).id()));
        e.non(TerrainsService.prendre(dehors, e.t(0).id()));
        e.installe();
        long avant = e.solde();
        e.non(TerrainsService.acheter(membre, Article.MAISON_2, ""));
        e.non(TerrainsService.acheter(dehors, Article.MAISON_2, ""));
        e.non(TerrainsService.acheter(e.chef, Article.MAISON_3, ""));           // maison 2 d'abord
        e.non(TerrainsService.acheter(e.chef, Article.CONTOUR_TOLE, ""));       // maison 2
        e.non(TerrainsService.meubler(membre, Article.RANGEMENT_GRAND, "maison:r1"));
        e.non(TerrainsService.meubler(e.chef, Article.RANGEMENT_GRAND, "maison:e1"));   // mauvaise place
        e.non(TerrainsService.meubler(e.chef, Article.RANGEMENT_GRAND, "maison:zz"));
        egal(e.solde(), avant, "banque");
        e.ok(TerrainsService.meubler(e.chef, Article.RANGEMENT_PETIT, "maison:r1"));
        e.non(TerrainsService.meubler(e.chef, Article.RANGEMENT_PETIT, "maison:r1"));   // déjà prise
        egal(e.solde(), avant - 300, "banque");
        // toutes les tailles dès la maison 1 ; un plus grand se paie plein prix
        e.ok(TerrainsService.meubler(e.chef, Article.RANGEMENT_GRAND, "maison:r1"));
        egal(e.solde(), avant - 3_100, "banque après l'agrandissement");
        e.non(TerrainsService.meubler(e.chef, Article.RANGEMENT_MOYEN, "maison:r1"));   // plus petit
        // une alarme par bâtiment, trois niveaux
        e.non(TerrainsService.acheter(e.chef, Article.ALARME_1, "contour"));            // pas de boîtier là
        e.ok(TerrainsService.acheter(e.chef, Article.ALARME_2, "maison"));
        e.non(TerrainsService.acheter(e.chef, Article.ALARME_1, "maison"));
        egal(e.solde(), avant - 7_350, "banque après l'alarme");
        egal(BaseClan.load(e.base().save(new CompoundTag())).alarmes, java.util.Map.of("maison", 2), "alarmes relues");
        Meuble m = e.base().meubles.get("maison:r1");
        vrai(new Stockages.Ouvert(e.server, e.clan, e.base(), "maison:r1", m, membre.blockPosition()).stillValid(membre), "le membre ne peut pas ouvrir");
        vrai(!new Stockages.Ouvert(e.server, e.clan, e.base(), "maison:r1", m, dehors.blockPosition()).stillValid(dehors), "un étranger peut ouvrir");
        h.succeed();
    }

    /** Maison améliorée avec des meubles pleins : chacun garde tout, au même nom, ailleurs, ou en réserve. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void ameliorerAvecContenu(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.EAST);
        e.installe();
        e.achete(Article.RANGEMENT_PETIT, "maison:r1");
        e.achete(Article.RANGEMENT_PETIT, "maison:r2");
        e.achete(Article.ETAGERE_PETITE, "maison:e1");
        e.achete(Article.TROUSSE, "maison:s1");
        Meuble r1 = e.base().meubles.get("maison:r1"), r2 = e.base().meubles.get("maison:r2");
        r1.cases[0] = new ItemStack(Items.DIAMOND, 7);
        r1.cases[53] = new ItemStack(Items.DIAMOND, 64);
        r2.cases[20] = new ItemStack(Items.DIAMOND, 5);
        e.base().meubles.get("maison:e1").cases[2] = new ItemStack(Items.NETHERITE_SWORD);
        egal(e.partout(Items.DIAMOND), 76, "diamants au départ");
        // un écran ouvert pendant l'amélioration : fermé, l'objet au curseur revient au joueur
        e.chef.teleportTo(e.t(0).centre().getX() + 0.5, e.t(0).centre().getY() + 1, e.t(0).centre().getZ() + 0.5);
        Stockages.ouvrir(e.chef, e.clan, e.base(), "maison:r1", r1, e.chef.blockPosition());
        vrai(e.chef.containerMenu instanceof MeubleMenu, "écran pas ouvert");
        e.chef.containerMenu.clicked(0, 0, net.minecraft.world.inventory.ClickType.PICKUP, e.chef);
        egal(e.chef.containerMenu.getCarried().getCount(), 7, "objets au curseur");
        e.achete(Article.MAISON_2, "");
        vrai(!(e.chef.containerMenu instanceof MeubleMenu), "écran resté ouvert");
        egal(e.partout(Items.DIAMOND), 76, "diamants");
        egal(e.partout(Items.NETHERITE_SWORD), 1, "épée");
        vrai(e.base().meubles.get("maison:r1") == r1 && e.base().meubles.get("maison:r5") == r2, "meubles pas à leur place");
        egal(e.base().reserve.size(), 1, "réserve");
        egal(e.base().reserve.get(0).article, Article.TROUSSE, "en réserve");
        // un plus grand meuble au même endroit garde le contenu
        e.achete(Article.RANGEMENT_MOYEN, "maison:r1");
        egal(r1.cases.length, 108, "cases");
        egal(e.partout(Items.DIAMOND), 76, "diamants après agrandissement");
        e.non(TerrainsService.retirer(e.chef, "maison:r1"));   // plein
        // relu du disque : pareil
        BaseClan lu = BaseClan.load(e.base().save(new CompoundTag()));
        egal(lu.meubles.get("maison:r1").cases[53].getCount(), 64, "relu");
        egal(lu.meubles.get("maison:r5").cases[20].getCount(), 5, "relu");
        egal(lu.reserve.size(), 1, "réserve relue");
        h.succeedWhen(() -> {
            e.commeLaSauvegarde(e.t(0));
            egal(e.partout(Items.DIAMOND), 76, "diamants à la fin");
        });
    }

    /** Retirer un meuble vide : 40 % une seule fois ; un meuble resté sans place revient dès qu'une place se libère. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void retirerUnMeuble(GameTestHelper h) {
        Essai e = new Essai(h, 200_000, Direction.SOUTH);
        ServerPlayer membre = e.joueur(e.clan, ClanAccess.Action.BUILD);
        e.installe();
        e.achete(Article.RANGEMENT_MOYEN, "maison:r1");
        long avant = e.solde();
        e.non(TerrainsService.retirer(membre, "maison:r1"));
        e.ok(TerrainsService.retirer(e.chef, "maison:r1"));
        e.non(TerrainsService.retirer(e.chef, "maison:r1"));
        egal(e.solde(), avant + 720, "banque après la revente");
        Meuble perdu = new Meuble(Article.ETAGERE_PETITE);
        perdu.cases[0] = new ItemStack(Items.NETHERITE_SWORD);
        e.base().reserve.add(perdu);
        egal(PlacesLibres.libres(e.server, e.t(0)).size(), 5, "places libres montrées");
        PlanTerrain.Place pl = PlanTerrain.get(e.server, e.base()).places.get("maison:e1");
        vrai(!TerrainsService.reposer(e.server, e.clan, e.t(0), PlanTerrain.get(e.server, e.base()).places.get("maison:r1")), "meuble posé à une mauvaise place");
        vrai(TerrainsService.reposer(e.server, e.clan, e.t(0), pl), "meuble sans place pas reposé");
        vrai(e.base().meubles.get("maison:e1") == perdu && e.base().reserve.isEmpty(), "meuble perdu");
        egal(PlacesLibres.libres(e.server, e.t(0)).size(), 4, "places libres montrées");
        h.succeed();
    }

    /** Déménager : tout suit (meubles, contenu, fusibles, cœur), l'ancien terrain se vide, rien ne tombe. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void demenager(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.SOUTH, Direction.WEST);
        e.installe();
        e.achete(Article.RANGEMENT_PETIT, "maison:r1");
        e.achete(Article.CONTOUR_GRILLAGE, "");
        e.achete(Article.GARAGE, "droite");
        e.achete(Article.ETAGERE_PETITE, "droite:e1");
        Meuble r1 = e.base().meubles.get("maison:r1");
        r1.cases[3] = new ItemStack(Items.EMERALD, 40);
        e.base().boitier("contour").cases[0] = 4;
        e.base().boitier("contour").cases[1] = -2;
        // le cœur est posé à sa place dans la maison
        var groupe = Essai.CLANS.groupes.get(e.clan);
        var place = PlanTerrain.get(e.server, e.base()).places.get("maison:c1");
        CoeursClans.deplacerAvecLaBase(e.server, groupe, GlobalPos.of(e.level.dimension(), e.t(0).monde(place.pos())));
        Travaux.demander(e.level, e.t(0));
        long avant = e.solde();
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(e.t(0))).thenExecute(() -> {
            e.bloc(e.t(0), place.pos(), ModBlocks.COEUR_CLAN.get());
            e.ok(TerrainsService.prendre(e.chef, e.t(1).id()));
            egal(e.solde(), avant - 5_000, "prix du déménagement");
            vrai(TerrainsDonnees.get(e.server).clan(e.t(0).id()) == null, "ancien terrain encore pris");
            vrai(ClaimsTerrains.claim(e.level, e.t(0)) == null, "ancienne zone encore là");
            vrai(ClaimsTerrains.claim(e.level, e.t(1)) != null, "pas de zone au nouveau terrain");
            egal(e.base().boitier("contour").bons(), 1, "fusibles bons");
            egal(e.base().boitier("contour").grilles(), 1, "fusibles grillés");
            vrai(e.base().meubles.get("maison:r1") == r1, "meuble perdu");
        }).thenWaitUntil(() -> {
            e.commeLaSauvegarde(e.t(0));
            e.commeLaSauvegarde(e.t(1));
            e.bloc(e.t(1), place.pos(), ModBlocks.COEUR_CLAN.get());
            vrai(!e.bloc(e.t(0), 11, 1, 11).is(Blocks.OAK_PLANKS), "l'ancienne maison est encore là");
            egal(e.partout(Items.EMERALD), 40, "émeraudes");
            egal(CoeursClans.place(e.server, groupe).pos(), e.t(1).monde(place.pos()), "cœur");
        }).thenSucceed();
    }

    /** Quitter puis reprendre un terrain : la base attend, cœur compris ; clan dissous : terrain libre, base vide. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void quitterEtDissoudre(GameTestHelper h) {
        Essai e = new Essai(h, 100_000, Direction.NORTH);
        e.installe();
        e.achete(Article.RANGEMENT_PETIT, "maison:r1");
        e.base().meubles.get("maison:r1").cases[9] = new ItemStack(Items.EMERALD, 12);
        var groupe = Essai.CLANS.groupes.get(e.clan);
        var place = PlanTerrain.get(e.server, e.base()).places.get("maison:c1");
        CoeursClans.deplacerAvecLaBase(e.server, groupe, GlobalPos.of(e.level.dimension(), e.t(0).monde(place.pos())));
        e.ok(TerrainsService.quitter(e.chef));
        vrai(CoeursClans.place(e.server, groupe) == null && e.base().coeurGarde, "le cœur n'attend pas avec la base");
        egal(e.partout(Items.EMERALD), 12, "émeraudes en attente");
        e.non(TerrainsService.meubler(e.chef, Article.RANGEMENT_PETIT, "maison:r2"));
        long avant = e.solde();
        e.ok(TerrainsService.prendre(e.chef, e.t(0).id()));
        egal(e.solde(), avant - 5_000, "prix pour revenir");
        vrai(CoeursClans.place(e.server, groupe) != null, "cœur pas revenu");
        egal(e.partout(Items.EMERALD), 12, "émeraudes");
        TerrainsService.dissoudre(e.server, e.clan);
        vrai(TerrainsDonnees.get(e.server).clan(e.t(0).id()) == null, "terrain encore pris");
        egal(e.base().meubles.size(), 0, "meubles après la dissolution");
        h.succeedWhen(() -> {
            e.commeLaSauvegarde(e.t(0));
            e.bloc(e.t(0), new net.minecraft.core.BlockPos(14, 1, 29), ContenuTerrains.PANNEAU.get());
        });
    }

    /** Le serveur « s'arrête » en pleine pose, après l'achat : tout se termine au chargement suivant. */
    @GameTest(template = VIDE, batch = ARRET, timeoutTicks = TEMPS)
    public static void arretEnPleinePose(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.WEST);
        e.installe();
        e.achete(Article.RANGEMENT_PETIT, "maison:r1");
        e.base().meubles.get("maison:r1").cases[1] = new ItemStack(Items.DIAMOND, 33);
        h.runAfterDelay(150, () -> {
            e.commeLaSauvegarde(e.t(0));
            Travaux.arretApres = 60;
            e.achete(Article.MAISON_2, "");
        });
        h.runAfterDelay(180, () -> {
            vrai(Travaux.enCours(e.t(0).id()), "la pose n'a pas été arrêtée en route");
            boolean fini = true;
            for (int y = 1; y < 5; y++) {
                fini &= e.bloc(e.t(0), 11, y, 11).is(Blocks.BRICKS);
            }
            vrai(!fini, "la maison est déjà finie");
            // arrêt brutal : la mémoire est perdue, la sauvegarde est celle du disque
            CompoundTag disque;
            try {
                disque = net.minecraft.nbt.NbtIo.readCompressed(fr.heraliz.crac.data.SafeSavedData.dataFile(e.server.overworld(), BaseClan.id(e.clan)).toFile())
                    .getCompound("data");
            } catch (java.io.IOException x) {
                throw new IllegalStateException(x);
            }
            BaseClan lu = BaseClan.load(disque);
            egal(lu.maison, 2, "maison écrite sur le disque");
            egal(lu.meubles.get("maison:r1").cases[1].getCount(), 33, "contenu écrit sur le disque");
            e.server.overworld().getDataStorage().set(BaseClan.id(e.clan), lu);
            Travaux.toutOublier();
            Modele.dossier("terrains_essai");
            Travaux.demarrer(e.level);
            h.succeedWhen(() -> {
                e.commeLaSauvegarde(e.t(0));
                e.bloc(e.t(0), new net.minecraft.core.BlockPos(11, 1, 11), Blocks.BRICKS);
                egal(e.partout(Items.DIAMOND), 33, "diamants");
            });
        });
    }

    /** Fusibles : posés et retirés sans copie, n'importe lequel dans n'importe quel boîtier, dès la maison 1. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void fusiblesSansCopie(GameTestHelper h) {
        Essai e = new Essai(h, 20_000, Direction.SOUTH);
        e.installe();
        var rare = ContenuTerrains.FUSIBLES.get(Article.FUSIBLE_RARE).get();
        e.chef.getInventory().add(new ItemStack(rare, 2));
        int base = e.base().defense("maison");
        e.ok(TerrainsService.poserFusible(e.chef, "maison", 0, Article.FUSIBLE_RARE));
        egal(e.partout(rare), 1, "fusibles sur le joueur");
        egal(e.base().defense("maison"), base + 20, "défense");
        e.non(TerrainsService.poserFusible(e.chef, "maison", 0, Article.FUSIBLE_RARE));   // case prise
        e.non(TerrainsService.poserFusible(e.chef, "maison", 99, Article.FUSIBLE_RARE));
        e.non(TerrainsService.poserFusible(e.chef, "contour", -1, Article.FUSIBLE_RARE));   // pas de contour
        e.non(TerrainsService.poserFusible(e.chef, "maison", -1, Article.FUSIBLE_GROS));   // il n'en a pas
        egal(e.partout(rare), 1, "fusibles sur le joueur");
        e.ok(TerrainsService.retirerFusible(e.chef, "maison", 0));
        e.non(TerrainsService.retirerFusible(e.chef, "maison", 0));
        egal(e.partout(rare), 2, "fusibles repris");
        egal(e.base().defense("maison"), base, "défense");
        // inventaire plein : rien ne bouge
        e.ok(TerrainsService.poserFusible(e.chef, "maison", -1, Article.FUSIBLE_RARE));
        e.ok(TerrainsService.poserFusible(e.chef, "maison", -1, Article.FUSIBLE_RARE));
        for (int i = 0; i < 36; i++) {
            e.chef.getInventory().setItem(i, new ItemStack(Items.STONE, 64));
        }
        e.non(TerrainsService.retirerFusible(e.chef, "maison", 0));
        egal(e.base().boitier("maison").bons(), 2, "fusibles dans le boîtier");
        // seul le petit est en vente, posé aussitôt ; tout poser d'un coup, les plus forts d'abord
        e.chef.getInventory().clearContent();
        long avant = e.solde();
        e.non(TerrainsService.acheterFusible(e.chef, "maison", Article.FUSIBLE_GROS));
        e.non(TerrainsService.acheterFusible(e.chef, "contour", Article.FUSIBLE_PETIT));
        egal(e.solde(), avant, "banque");
        e.ok(TerrainsService.acheterFusible(e.chef, "maison", Article.FUSIBLE_PETIT));
        egal(e.solde(), avant - 1_000, "prix du petit fusible");
        egal(e.base().defense("maison"), base + 41, "défense");
        e.achete(Article.CONTOUR_GRILLAGE, "");
        e.chef.getInventory().setItem(5, new ItemStack(ContenuTerrains.FUSIBLES.get(Article.FUSIBLE_PETIT).get(), 3));
        e.chef.getInventory().setItem(20, new ItemStack(ContenuTerrains.FUSIBLES.get(Article.FUSIBLE_GROS).get(), 2));
        e.ok(TerrainsService.toutPoserFusibles(e.chef, "contour"));          // trois cases
        egal(e.base().boitier("contour").force(), 11, "défense du contour");
        egal(e.chef.getInventory().getItem(5).getCount(), 2, "petits fusibles gardés");
        e.non(TerrainsService.toutPoserFusibles(e.chef, "contour"));
        h.succeed();
    }

    /** Amélioration avec des fusibles bons et grillés, démolition, réparation sans assez d'argent. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void fusiblesGrilles(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.SOUTH);
        e.installe();
        e.achete(Article.GARAGE, "gauche");
        Boitier m = e.base().boitier("maison");
        m.cases[0] = 1;
        m.cases[1] = 3;
        m.griller();
        m.cases[2] = 2;
        e.achete(Article.MAISON_2, "");
        m = e.base().boitier("maison");
        egal(m.bons(), 1, "bons après l'amélioration");
        egal(m.grilles(), 2, "grillés après l'amélioration");
        egal(m.force(), 3, "défense des fusibles");
        e.non(TerrainsService.retirerFusible(e.chef, "maison", 0));          // grillé : il reste
        Boitier lu = BaseClan.load(e.base().save(new CompoundTag())).boitiers.get("maison");
        egal(lu.grilles() * 10 + lu.bons(), 21, "fusibles relus");
        // réparation : tout ou rien
        Essai.CLANS.banque.put(e.clan, 1_349L);   // petit 100 + gros 1 250
        e.non(TerrainsService.reparer(e.chef, "maison", -1));
        egal(e.solde(), 1_349L, "banque après un refus");
        egal(m.grilles(), 2, "grillés après un refus");
        e.ok(TerrainsService.reparer(e.chef, "maison", 0));
        egal(e.solde(), 1_249L, "banque");
        e.non(TerrainsService.reparer(e.chef, "maison", 1));
        Essai.CLANS.banque.put(e.clan, 1_250L);
        e.ok(TerrainsService.reparer(e.chef, "maison", -1));
        egal(e.solde(), 0L, "banque");
        egal(m.force(), 9, "défense des fusibles réparés");
        e.non(TerrainsService.reparer(e.chef, "maison", -1));
        Essai.CLANS.banque.put(e.clan, 10_000L);
        // bâtiment à démolir : ni fusible ni objet dedans ; ses meubles sont revendus
        e.achete(Article.RANGEMENT_PETIT, "gauche:r1");
        Boitier g = e.base().boitier("gauche");
        g.cases[0] = -4;
        e.non(TerrainsService.demolir(e.chef, "gauche"));
        g.cases[0] = 0;
        e.base().meubles.get("gauche:r1").cases[4] = new ItemStack(Items.DIAMOND);
        e.non(TerrainsService.demolir(e.chef, "gauche"));
        e.base().meubles.get("gauche:r1").cases[4] = ItemStack.EMPTY;
        long la = e.solde();
        e.ok(TerrainsService.demolir(e.chef, "gauche"));
        egal(e.solde(), la + 120, "meuble revendu");
        vrai(e.base().batiment("gauche") == null && !e.base().meubles.containsKey("gauche:r1"), "garage encore là");
        e.ok(TerrainsService.acheter(e.chef, Article.GARAGE, ""));           // le premier côté libre
        vrai(e.base().batiment("gauche") == Article.GARAGE, "garage pas à gauche");
        h.succeed();
    }

    /** L'argent revient si le dessin du bâtiment manque (la maison 3 n'est pas dans les petits dessins). */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void argentRendu(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.SOUTH);
        e.installe();
        e.achete(Article.MAISON_2, "");
        long avant = e.solde();
        e.non(TerrainsService.acheter(e.chef, Article.MAISON_3, ""));
        egal(e.solde(), avant, "banque");
        egal(e.base().maison, 2, "maison");
        h.succeed();
    }

    /** Le loyer, quand il est allumé : payé à l'heure, terrain rendu après trop de refus, base gardée. */
    @GameTest(template = VIDE, batch = ARRET, timeoutTicks = TEMPS)
    public static void loyer(GameTestHelper h) {
        Essai e = new Essai(h, 20_000, Direction.SOUTH);
        e.installe();
        PrixTerrains p = PrixTerrains.get();
        long t = 1_000_000_000_000L, duree = p.loyerHeures * 3_600_000L;
        TerrainsService.loyers(e.server, t);
        egal(e.base().loyerLe, 0L, "loyer éteint");
        com.google.gson.JsonObject avant = PrixTerrains.get().ecrire(), o = avant.deepCopy();
        o.getAsJsonObject("loyer").addProperty("montant", 100);
        try {
            PrixTerrains.fixer(o);
            Essai.CLANS.banque.put(e.clan, 150L);
            TerrainsService.loyers(e.server, t);
            egal(e.solde(), 150L, "rien à payer le premier jour");
            TerrainsService.loyers(e.server, t += duree);
            egal(e.solde(), 50L, "premier loyer");
            for (int i = 0; i < PrixTerrains.get().loyerRetards; i++) {
                vrai(TerrainsDonnees.get(e.server).terrain(e.clan) != null, "terrain rendu trop tôt");
                TerrainsService.loyers(e.server, t += duree);
            }
            vrai(TerrainsDonnees.get(e.server).terrain(e.clan) == null, "terrain pas rendu");
            egal(e.solde(), 50L, "banque");
            egal(e.base().maison, 1, "base gardée");
        } finally {
            PrixTerrains.fixer(avant);
        }
        h.succeed();
    }

    /** Les commandes du staff : créer, donner, état, réparer, supprimer ; rien d'un clan ne se perd. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = TEMPS)
    public static void commandesDuStaff(GameTestHelper h) {
        Essai e = new Essai(h, 0, Direction.SOUTH);
        Terrain t = e.t(0);
        net.minecraft.commands.CommandSourceStack s = e.server.createCommandSourceStack().withLevel(e.level)
            .withPosition(net.minecraft.world.phys.Vec3.atBottomCenterOf(t.centre().above()));
        e.non(TerrainCommande.creer(s, t.id()));                 // ce nom existe
        e.non(TerrainCommande.creer(s, "Mauvais nom"));
        e.non(TerrainCommande.creer(s, "autre"));                // touche le premier
        e.ok(TerrainCommande.supprimer(s, t.id()));
        e.non(TerrainCommande.supprimer(s, t.id()));
        e.ok(TerrainCommande.creer(s, t.id()));
        Terrain n = ListeTerrains.get().terrain(t.id());
        vrai(n != null && n.centre().equals(t.centre()), "terrain pas créé aux pieds");
        e.non(TerrainsService.donner(e.server, UUID.randomUUID(), n));   // sans clan
        e.ok(TerrainsService.donner(e.server, e.chef.getUUID(), n));
        e.non(TerrainsService.donner(e.server, e.chef.getUUID(), n));
        egal(e.base().maison, 1, "maison");
        egal(e.server.getCommands().performPrefixedCommand(s, "terrain etat " + n.id()), 1, "/terrain etat");
        egal(e.server.getCommands().performPrefixedCommand(s.withPermission(0), "terrain etat " + n.id()), 0, "/terrain etat sans être du staff");
        BlockPos mur = new BlockPos(Terrain.rayon(), 3, Terrain.rayon());
        h.startSequence().thenWaitUntil(() -> vrai(!Travaux.enCours(n.id()), "travaux pas finis")).thenExecute(() -> {
            e.level.setBlock(n.monde(mur), Blocks.DIAMOND_BLOCK.defaultBlockState(), 2);
            e.ok(TerrainCommande.reparer(s, n));
        }).thenIdle(2).thenWaitUntil(() -> e.commeLaSauvegarde(n)).thenExecute(() -> {
            e.base().meubles.put("maison:r1", new Meuble(Article.RANGEMENT_PETIT));
            egal(e.server.getCommands().performPrefixedCommand(s, "terrain supprimer " + n.id()), 1, "avertissement");
            vrai(ListeTerrains.get().terrain(n.id()) != null, "supprimé sans confirmer");
            e.ok(TerrainCommande.supprimer(s, n.id()));
            vrai(TerrainsDonnees.get(e.server).terrain(e.clan) == null && e.base().maison == 1 && e.base().meubles.containsKey("maison:r1"), "base du clan perdue");
            for (BlockPos p : BlockPos.betweenClosed(n.monde(0, 1, 0), n.monde(30, Composition.HAUT, 30))) {
                vrai(e.level.getBlockState(p).isAir(), "reste un bloc en " + p.toShortString());
            }
        }).thenSucceed();
    }
}
