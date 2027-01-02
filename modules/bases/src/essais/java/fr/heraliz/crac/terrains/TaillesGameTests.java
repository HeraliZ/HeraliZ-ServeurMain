package fr.heraliz.crac.terrains;

import static fr.heraliz.crac.terrains.Essai.egal;
import static fr.heraliz.crac.terrains.Essai.vrai;

import fr.heraliz.crac.api.BaseCracApi;
import fr.heraliz.crac.claim.ClaimManager;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Set;
import java.util.TreeSet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.AfterBatch;
import net.minecraft.gametest.framework.BeforeBatch;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/**
 * Des terrains de 41 blocs de côté et un bâtiment aux tailles que nos maquettes n'ont pas ({@code petits_batiments.py},
 * {@code grands()}) : le côté vient d'un seul réglage, le reste des fiches.
 */
@GameTestHolder("crac_terrains")
@PrefixGameTestTemplate(false)
public final class TaillesGameTests {
    private static final String VIDE = "vide", LOT = "terrains_grands";

    private TaillesGameTests() {
    }

    @BeforeBatch(batch = LOT)
    public static void avant(ServerLevel l) {
        Systeme.fixer(Systeme.TERRAINS);
        vrai(Terrain.cote(41), "41 blocs de côté refusés");
        PlanTerrain.oublier();
        Modele.dossier("terrains_grands");
    }

    @AfterBatch(batch = LOT)
    public static void apres(ServerLevel l) {
        Terrain.cote(Terrain.COTE_DEFAUT);
        PlanTerrain.oublier();
        Modele.dossier("terrains_essai");
        TerrainsGameTests.apres(l);
    }

    /** Le côté se lit dans {@code terrains.json} ; un côté pair ou démesuré est refusé ; deux terrains qui se touchent, non. */
    @GameTest(template = VIDE, batch = LOT)
    public static void unSeulReglage(GameTestHelper h) throws java.io.IOException {
        Path f = Files.createTempFile("terrains", ".json");
        try {
            Files.writeString(f, "{\"cote\": 41, \"terrains\": [{\"id\": \"a\", \"x\": 90000, \"y\": 64, \"z\": 0}, {\"id\": \"b\", \"x\": 90041, \"y\": 64, \"z\": 0},"
                + " {\"id\": \"c\", \"x\": 90000, \"y\": 64, \"z\": 40}]}");
            var lus = ListeTerrains.lire(f);
            egal(ListeTerrains.coteLue, 41, "côté lu");
            ListeTerrains.composer(lus, java.util.List.of());
            egal(ListeTerrains.get().tous().stream().map(Terrain::id).toList(), java.util.List.of("a", "b"), "terrains gardés (c mord sur a d'un bloc)");
            vrai(ListeTerrains.get().a(90020, 64, 20) == lus.get("a") && ListeTerrains.get().a(90021, 64, 0) == lus.get("b"), "bords");
            vrai(!Terrain.cote(40) && !Terrain.cote(5) && !Terrain.cote(201) && Terrain.cote() == 41, "côté impossible accepté");
        } finally {
            Files.delete(f);
            TerrainsVie.composer(h.getLevel().getServer());
        }
        h.succeed();
    }

    /** Protection, carte, place devant et cases : tout suit le côté, dans les quatre sens. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = 2400)
    public static void toutEnGrand(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.WEST);
        Terrain t = e.t(0);
        for (BlockPos p : BlockPos.betweenClosed(t.monde(0, -1, 0), t.monde(40, -1, 40))) {
            e.level.setBlock(p, Blocks.STONE.defaultBlockState(), 2 | 16);
        }
        for (Direction d : Direction.Plane.HORIZONTAL) {
            Terrain x = new Terrain("x", t.centre(), d);
            vrai(x.contient(x.monde(0, 1, 0)) && x.contient(x.monde(40, 1, 40)) && !x.contient(x.monde(41, 1, 20)) && !x.contient(x.monde(20, 1, -1)), d + " : bords");
            egal(x.local(x.monde(3, 2, 38)), new BlockPos(3, 2, 38), d + ", aller et retour");
        }
        e.installe();
        BlockPos c = t.centre();
        vrai(BaseCracApi.terrainPres(e.level, c.getX() + 20, c.getZ() - 20, 0) && !BaseCracApi.terrainPres(e.level, c.getX() + 21, c.getZ(), 0), "arbres et largages : bord");
        int[] carte = BaseCracApi.terrains(e.server, e.chef.getUUID());
        egal(carte[carte.length - 1], 41, "côté envoyé à la carte");
        egal(carte.length % 3, 1, "carte");
        for (int s = -1; s <= 1; s += 2) {
            vrai(ClaimManager.getAt(e.level, c.offset(20 * s, 1, 20 * s)) != null, "coin du terrain pas protégé");
            vrai(ClaimManager.getAt(e.level, c.offset(21 * s, 1, 0)) == null, "protégé au-delà du bord");
        }
        e.achete(Article.CONTOUR_BOIS, "");
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(t)).thenExecute(() -> {
            PlanTerrain p = PlanTerrain.get(e.server, e.base());
            Set<String> fautes = new TreeSet<>();
            DessinsGameTests.controler(p, fautes);
            vrai(fautes.isEmpty(), String.join(" ; ", fautes));
            // dedans : les deux niveaux et le garage attenant ; dehors : le perron, sous l'auvent
            for (BlockPos x : new BlockPos[] {new BlockPos(14, 2, 15), new BlockPos(14, 6, 15), new BlockPos(24, 1, 15)}) {
                egal(p.batimentDe(x), BaseClan.MAISON, "dedans en " + x.toShortString());
            }
            egal(p.batimentDe(new BlockPos(16, 2, 21)), BaseClan.CONTOUR, "sur le perron");
            egal(p.devant(BaseClan.MAISON), new BlockPos(17, 2, 21), "devant la porte");

            BlockPos cour = new BlockPos(36, 1, 36), etage = new BlockPos(14, 6, 12), garage = new BlockPos(24, 1, 15);
            PlanTerrain.Porte portail = DessinsGameTests.portail(p, BaseClan.CONTOUR, 7), entree = DessinsGameTests.portail(p, BaseClan.MAISON, 2),
                grande = DessinsGameTests.portail(p, BaseClan.MAISON, 4), service = DessinsGameTests.portail(p, BaseClan.MAISON, 1);
            int[] n = new int[1];
            portail.cases(x -> n[0]++);
            egal(n[0], 7 * 4 + 2 * 3 * 4, "cases du portail et de ses vantaux");
            grande.cases(x -> n[0]++);
            egal(n[0], 52 + 4 * 3 + 4 * 5, "cases de la porte du garage et de son rangement");
            vrai(!DessinsGameTests.sort(e, t, p, BaseClan.CONTOUR, cour, 4), "clôture : un trou");
            DessinsGameTests.ouvrir(e, t, portail);
            vrai(DessinsGameTests.sort(e, t, p, BaseClan.CONTOUR, cour, 4), "portail de 7 ouvert : on ne sort pas");
            vrai(!DessinsGameTests.sort(e, t, p, BaseClan.MAISON, etage, 3), "on sort de l'étage fermé");
            p.fenetres.values().forEach(f -> f.etats((x, s) -> e.level.setBlock(t.monde(x),
                e.level.getBlockState(t.monde(x)).setValue(FenetreBlock.ETAT, FenetreBlock.Etat.OUVERTE), 2 | 16)));
            vrai(!DessinsGameTests.sort(e, t, p, BaseClan.MAISON, garage, 8), "on sort du garage fermé, ou par une fenêtre");
            vrai(!DessinsGameTests.sort(e, t, p, BaseClan.MAISON, etage, 3), "on sort de l'étage par la baie ouverte");
            DessinsGameTests.ouvrir(e, t, service);
            vrai(!DessinsGameTests.sort(e, t, p, BaseClan.MAISON, garage, 8), "du garage dans la maison fermée : on sort");
            DessinsGameTests.ouvrir(e, t, entree);
            vrai(DessinsGameTests.sort(e, t, p, BaseClan.MAISON, garage, 8), "du garage par l'entrée de la maison : on ne sort pas");
            PlanTerrain.Place v = p.places.get("maison:v1");
            vrai(!DessinsGameTests.roule(e, t, v), "la voiture traverse la porte du garage attenant");
            DessinsGameTests.ouvrir(e, t, grande);
            vrai(DessinsGameTests.roule(e, t, v), "la voiture ne sort pas du garage attenant");
            // le raid ouvre toutes les portes du bâtiment, celles d'une autre taille aussi
            DessinsGameTests.bouger(e, t, entree, false);
            DessinsGameTests.bouger(e, t, grande, false);
            RaidsTerrain.portes(e.level, t, p, BaseClan.MAISON, true);
            vrai(DessinsGameTests.roule(e, t, v) && DessinsGameTests.sort(e, t, p, BaseClan.MAISON, garage, 8), "boîtier forcé : une porte reste close");
        }).thenSucceed();
    }
}
