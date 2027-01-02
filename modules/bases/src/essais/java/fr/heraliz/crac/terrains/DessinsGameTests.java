package fr.heraliz.crac.terrains;

import static fr.heraliz.crac.terrains.Essai.egal;
import static fr.heraliz.crac.terrains.Essai.vrai;

import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.AfterBatch;
import net.minecraft.gametest.framework.BeforeBatch;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Les vrais bâtiments livrés ({@code data/crac/terrains} et {@code structures/terrains}) : ils se lisent et tiennent ensemble. */
@GameTestHolder("crac_terrains")
@PrefixGameTestTemplate(false)
public final class DessinsGameTests {
    private static final String VIDE = "vide", LOT = "terrains_dessins";
    private static final List<String> NOMS = List.of("terrain_vide", "maison_1", "maison_2", "maison_3", "contour_bois", "contour_grillage",
        "contour_tole", "contour_beton", "garage", "entrepot", "atelier", "fonderie");

    private DessinsGameTests() {
    }

    @BeforeBatch(batch = LOT)
    public static void avant(ServerLevel l) {
        Systeme.fixer(Systeme.TERRAINS);
        PlanTerrain.oublier();
        Modele.dossier("terrains");
        Modele.inconnu = net.minecraft.world.level.block.Blocks.BEDROCK.defaultBlockState();
    }

    @AfterBatch(batch = LOT)
    public static void apres(ServerLevel l) {
        Modele.inconnu = net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();
        PlanTerrain.oublier();
        TerrainsGameTests.apres(l);
    }

    /** Lus par Minecraft ({@link StructureTemplate}) et par nous, sans bloc inconnu (hors mods absents des essais). */
    @GameTest(template = VIDE, batch = LOT)
    public static void lesDouzeFichiers(GameTestHelper h) throws java.io.IOException {
        MinecraftServer s = h.getLevel().getServer();
        for (String nom : NOMS) {
            CompoundTag t;
            try (InputStream in = s.getResourceManager().open(new ResourceLocation("crac", "structures/terrains/" + nom + ".nbt"))) {
                t = NbtIo.readCompressed(in);
            }
            StructureTemplate st = new StructureTemplate();
            st.load(s.registryAccess().lookupOrThrow(Registries.BLOCK), t);
            Modele m = Modele.get(s, nom);
            vrai(m != null, nom + " ne se lit pas");
            egal(st.getSize(), new net.minecraft.core.Vec3i(m.l, m.h, m.p), nom + ", taille");
            egal(m.blocs.size(), t.getList("blocks", Tag.TAG_COMPOUND).size(), nom + ", blocs");
            vrai(StructureTemplate.class.cast(s.getStructureManager().get(new ResourceLocation("crac", "terrains/" + nom)).orElse(null)) != null,
                nom + " absent du gestionnaire de structures");
            ListTag palette = t.getList("palette", Tag.TAG_COMPOUND);
            for (int i = 0; i < palette.size(); i++) {
                CompoundTag p = palette.getCompound(i);
                ResourceLocation id = new ResourceLocation(p.getString("Name"));
                if (ModList.get().isLoaded(id.getNamespace())) {
                    BlockState b = net.minecraft.nbt.NbtUtils.readBlockState(s.registryAccess().lookupOrThrow(Registries.BLOCK), p);
                    vrai(net.minecraftforge.registries.ForgeRegistries.BLOCKS.containsKey(id), nom + " : bloc inconnu " + id);
                    egal(net.minecraft.nbt.NbtUtils.writeBlockState(b).getCompound("Properties"), p.getCompound("Properties"), nom + ", état de " + id);
                }
            }
            for (Modele.Porte p : m.portes) {
                vrai(p.portail() == null || p.largeur() == p.portail().largeur && p.hauteur() == p.portail().hauteur, nom + " : portail d'une autre taille");
            }
        }
        h.succeed();
    }

    private static BaseClan base(int maison, int contour, Article g, Article d) {
        BaseClan b = new BaseClan();
        b.maison = maison;
        b.contour = contour;
        b.dependances[0] = g;
        b.dependances[1] = d;
        return b;
    }

    /** Toutes les bases possibles : rien ne sort du terrain, et chaque meuble, portail, boîtier, plan et alarme a sa case vide. */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = 400)
    public static void chaqueBaseSeMonte(GameTestHelper h) {
        MinecraftServer s = h.getLevel().getServer();
        Article[] deps = {null, Article.GARAGE, Article.ENTREPOT, Article.ATELIER, Article.FONDERIE};
        Set<String> fautes = new java.util.TreeSet<>();
        for (int maison = 1; maison <= 3; maison++) {
            for (int contour = 0; contour <= 4; contour++) {
                for (Article g : deps) {
                    for (Article d : deps) {
                        if (g != null && g == d) {
                            continue;
                        }
                        PlanTerrain p = PlanTerrain.get(s, base(maison, contour, g, d));
                        vrai(p != null, "base " + maison + " " + contour + " " + g + " " + d + " impossible");
                        controler(p, fautes);
                    }
                }
            }
        }
        PlanTerrain libre = PlanTerrain.get(s, (BaseClan) null);
        vrai(libre != null && libre.plans.size() == 1, "terrain libre sans pancarte");
        controler(libre, fautes);
        vrai(fautes.isEmpty(), fautes.size() + " faute(s) : " + String.join(" ; ", fautes));
        h.succeed();
    }

    private static void controler(PlanTerrain p, Set<String> fautes) {
        p.blocs.keySet().forEach((long k) -> {
            BlockPos c = BlockPos.of(k);
            if (c.getX() < 0 || c.getZ() < 0 || c.getX() >= Terrain.COTE || c.getZ() >= Terrain.COTE || c.getY() < 0 || c.getY() > Composition.HAUT) {
                fautes.add("hors du terrain : " + c.toShortString());
            }
        });
        Set<BlockPos> prises = new HashSet<>();
        for (PlanTerrain.Place x : p.places.values()) {
            for (int i = 0; i < x.largeur(); i++) {
                vide(p, GrandBloc.cellule(x.pos(), x.face(), i, 0), x.cle() + " (" + x.type() + ")", prises, fautes);
            }
        }
        for (PlanTerrain.Portail x : p.portails) {
            for (int i = 0; i < x.bloc().largeur; i++) {
                for (int j = 0; j < x.bloc().hauteur; j++) {
                    vide(p, GrandBloc.cellule(x.pos(), x.face(), i, j), "portail " + x.ou(), prises, fautes);
                }
            }
        }
        p.boitiers.values().forEach(x -> accroche(p, x, "boîtier " + x.ou(), prises, fautes));
        p.alarmes.forEach(x -> accroche(p, x, "alarme", prises, fautes));
        for (PlanTerrain.Plan x : p.plans) {
            vide(p, x.pos(), "plan " + x.genre(), prises, fautes);
        }
        for (int j = 0; j < 2; j++) {
            vide(p, p.reapparition.above(j), "réapparition", prises, fautes);
        }
        // dedans et dehors : chaque meuble est dans son bâtiment, chaque boîtier dehors, et on ressort sur deux cases libres
        for (PlanTerrain.Place x : p.places.values()) {
            if (!x.ou().equals(p.batimentDe(x.pos()))) {
                fautes.add(x.cle() + " pas dans son bâtiment : " + p.batimentDe(x.pos()));
            }
        }
        for (PlanTerrain.Mural x : p.boitiers.values()) {
            if (x.ou().equals(p.batimentDe(x.pos().relative(x.face())))) {
                fautes.add("boîtier " + x.ou() + " à l'intérieur");
            }
            BlockPos d = p.devant(x.ou());
            if (d == null || !estVide(p, d) || !estVide(p, d.above())) {
                fautes.add("pas de sortie libre pour " + x.ou() + " : " + d);
            }
        }
    }

    private static void accroche(PlanTerrain p, PlanTerrain.Mural x, String quoi, Set<BlockPos> prises, Set<String> fautes) {
        vide(p, x.pos(), quoi, prises, fautes);
        if (estVide(p, x.pos().relative(x.face().getOpposite()))) {
            fautes.add(quoi + " sans mur derrière en " + x.pos().toShortString());
        }
    }

    private static boolean estVide(PlanTerrain p, BlockPos c) {
        BlockState b = p.blocs.get(c.asLong());
        return b == null || b.isAir();
    }

    private static void vide(PlanTerrain p, BlockPos c, String quoi, Set<BlockPos> prises, Set<String> fautes) {
        if (!estVide(p, c)) {
            fautes.add(quoi + " dans " + p.blocs.get(c.asLong()).getBlock() + " en " + c.toShortString());
        }
        if (!prises.add(c.immutable())) {
            fautes.add(quoi + " sur une case déjà prise en " + c.toShortString());
        }
    }

    /** Une dépendance de droite est tournée de 180° : sa porte donne sur l'allée. */
    @GameTest(template = VIDE, batch = LOT)
    public static void dependanceDeDroiteTournee(GameTestHelper h) {
        PlanTerrain p = PlanTerrain.get(h.getLevel().getServer(), base(1, 0, Article.GARAGE, Article.ATELIER));
        PlanTerrain.Portail g = p.portails.get(0);
        egal(g.face(), Direction.EAST, "garage de gauche, tourné vers l'allée");
        PlanTerrain.Porte a = p.portes.stream().filter(x -> x.ou().equals("droite")).findFirst().orElseThrow();
        egal(a.face(), Direction.WEST, "atelier de droite, tourné vers l'allée");
        vrai(a.pos().getX() == 20 && g.pos().getX() == 10, "portes au bord de l'allée : " + a.pos() + " " + g.pos());
        h.succeed();
    }

    /** Le fichier de prix livré dit la même chose que les montants par défaut du code. */
    @GameTest(template = VIDE, batch = LOT)
    public static void prixLivres(GameTestHelper h) throws java.io.IOException {
        java.nio.file.Path f = java.nio.file.Path.of("").toAbsolutePath();
        while (f != null && !Files.exists(f.resolve("serveur/config/crac/terrains_prix.json"))) {
            f = f.getParent();
        }
        vrai(f != null, "fichier de prix introuvable");
        com.google.gson.JsonObject livre = com.google.gson.JsonParser.parseString(
            Files.readString(f.resolve("serveur/config/crac/terrains_prix.json"), StandardCharsets.UTF_8)).getAsJsonObject();
        PrixTerrains avant = PrixTerrains.get();
        PrixTerrains.fixer(new com.google.gson.JsonObject());
        com.google.gson.JsonObject defaut = PrixTerrains.get().ecrire();
        PrixTerrains.fixer(avant.ecrire());
        List<String> ecarts = new ArrayList<>();
        for (String k : defaut.keySet()) {
            if (!k.startsWith("_") && !defaut.get(k).equals(livre.get(k))) {
                ecarts.add(k + " : " + livre.get(k) + " au lieu de " + defaut.get(k));
            }
        }
        vrai(ecarts.isEmpty(), String.join("\n", ecarts));
        h.succeed();
    }
}
