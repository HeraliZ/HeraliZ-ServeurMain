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
    /** En modèle 3D : leurs cases sont dans la fiche, pas dans une structure. */
    private static final Set<String> EN_3D = Set.of("maison_1", "maison_2", "garage", "contour_bois", "contour_grillage", "contour_tole", "contour_beton");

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
        for (String nom : EN_3D) {
            Modele m = Modele.get(s, nom);
            vrai(m != null && m.modele3d && !m.blocs.isEmpty(), nom + " : pas de cases");
            vrai(m.portes.stream().allMatch(p -> p.portail() instanceof PorteModele && p.largeur() == p.portail().largeur && p.hauteur() == p.portail().hauteur),
                nom + " : porte d'une autre taille, ou pas en 3D");
            egal(m.portes.size(), nom.equals("garage") ? 2 : 1, nom + ", portes");
        }
        for (String nom : NOMS) {
            if (EN_3D.contains(nom)) {
                continue;
            }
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
        Set<BlockPos> prises = new HashSet<>(), murs = new HashSet<>();
        for (PlanTerrain.Place x : p.places.values()) {
            for (int i = 0; i < x.largeur(); i++) {
                if (x.type() == TypePlace.VEHICULE && libre(p, GrandBloc.cellule(x.pos(), x.face(), i, 0))) {
                    continue;   // rien ne s'y pose : une voiture y roule
                }
                vide(p, GrandBloc.cellule(x.pos(), x.face(), i, 0), x.cle() + " (" + x.type() + ")", prises, fautes);
            }
        }
        for (PlanTerrain.Portail x : p.portails) {
            x.bloc().cases(x.pos(), x.face(), (c, b) -> {
                vide(p, c, "portail " + x.ou(), prises, fautes);
                murs.add(c.immutable());
            });
        }
        p.boitiers.values().forEach(x -> accroche(p, x, "boîtier " + x.ou(), murs, prises, fautes));
        p.alarmes.forEach(x -> accroche(p, x, "alarme", murs, prises, fautes));
        for (PlanTerrain.Plan x : p.plans) {
            vide(p, x.pos(), "plan " + x.genre(), prises, fautes);
        }
        for (int j = 0; j < 2; j++) {
            if (!libre(p, p.reapparition.above(j))) {
                fautes.add("réapparition dans " + p.blocs.get(p.reapparition.above(j).asLong()));
            }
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
            if (d == null || !libre(p, d) || !libre(p, d.above())) {
                fautes.add("pas de sortie libre pour " + x.ou() + " : " + d);
            }
        }
    }

    private static void accroche(PlanTerrain p, PlanTerrain.Mural x, String quoi, Set<BlockPos> murs, Set<BlockPos> prises, Set<String> fautes) {
        vide(p, x.pos(), quoi, prises, fautes);
        BlockPos mur = x.pos().relative(x.face().getOpposite());
        if (estVide(p, mur) && !murs.contains(mur)) {
            fautes.add(quoi + " sans mur derrière en " + x.pos().toShortString());
        }
    }

    private static boolean estVide(PlanTerrain p, BlockPos c) {
        BlockState b = p.blocs.get(c.asLong());
        return b == null || b.isAir();
    }

    /** On y tient : rien, ou une case de bâtiment 3D qui n'arrête pas. */
    private static boolean libre(PlanTerrain p, BlockPos c) {
        BlockState b = p.blocs.get(c.asLong());
        return estVide(p, c) || b.getBlock() instanceof CaseBlock
            && b.getCollisionShape(net.minecraft.world.level.EmptyBlockGetter.INSTANCE, BlockPos.ZERO).isEmpty();
    }

    private static void vide(PlanTerrain p, BlockPos c, String quoi, Set<BlockPos> prises, Set<String> fautes) {
        if (!estVide(p, c)) {
            fautes.add(quoi + " dans " + p.blocs.get(c.asLong()).getBlock() + " en " + c.toShortString());
        }
        if (!prises.add(c.immutable())) {
            fautes.add(quoi + " sur une case déjà prise en " + c.toShortString());
        }
    }

    /**
     * La caravane et le grillage en vrai : porte close et fenêtres ouvertes, même en rampant on ne sort pas ; une balle, si.
     * Le portail laisse passer entre ses poteaux, ses vantaux rangés arrêtent.
     */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = 1200)
    public static void caravaneEtPortail(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.WEST);
        Terrain t = e.t(0);
        for (BlockPos p : BlockPos.betweenClosed(t.monde(0, -1, 0), t.monde(30, -1, 30))) {   // un sol sous le gravier de l'allée
            e.level.setBlock(p, net.minecraft.world.level.block.Blocks.STONE.defaultBlockState(), 2 | 16);
        }
        e.installe();
        e.achete(Article.CONTOUR_GRILLAGE, "");
        h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(t)).thenExecute(() -> {
            PlanTerrain p = PlanTerrain.get(e.server, e.base());
            egal(p.poses.stream().map(PlanTerrain.Pose::nom).sorted().toList(), List.of("contour_grillage", "maison_1"), "bâtiments en 3D");
            egal(p.fenetres.size(), 4, "fenêtres");
            BlockPos dedans = t.monde(p.reapparition);
            vrai(!sortie(e, dedans), "on sort de la caravane fermée");
            for (PlanTerrain.Fenetre f : p.fenetres.values()) {
                f.bloc().cases(f.pos(), f.face(), (c, b) -> {
                    BlockPos w = t.monde(c);
                    e.level.setBlock(w, e.level.getBlockState(w).setValue(FenetreBlock.ETAT, FenetreBlock.Etat.OUVERTE), 2 | 16);
                });
            }
            vrai(!sortie(e, dedans), "on sort par une fenêtre ouverte");
            for (PlanTerrain.Fenetre f : p.fenetres.values()) {
                net.minecraft.world.phys.Vec3 m = net.minecraft.world.phys.Vec3.atCenterOf(t.monde(f.pos())), d = net.minecraft.world.phys.Vec3.atLowerCornerOf(t.monde(f.face()).getNormal());
                var balle = new net.minecraft.world.entity.projectile.Arrow(e.level, m.x, m.y, m.z);
                vrai(e.level.clip(new net.minecraft.world.level.ClipContext(m.subtract(d.scale(0.9)), m.add(d.scale(0.9)), net.minecraft.world.level.ClipContext.Block.COLLIDER,
                    net.minecraft.world.level.ClipContext.Fluid.NONE, balle)).getType() == net.minecraft.world.phys.HitResult.Type.MISS, "une balle ne passe pas par " + f);
            }
            PlanTerrain.Portail g = p.portails.stream().filter(x -> x.bloc().largeur == 5).findFirst().orElseThrow();
            PlanTerrain.Portail porte = p.portails.stream().filter(x -> x.bloc().largeur == 1).findFirst().orElseThrow();
            BlockPos milieu = GrandBloc.cellule(g.pos(), g.face(), 2, 0);
            vrai(!tient(e, t.monde(milieu)), "portail fermé : on passe");
            ouvrir(e, t, g);
            ouvrir(e, t, porte);
            for (int i = 1; i <= 3; i++) {
                vrai(tient(e, t.monde(GrandBloc.cellule(g.pos(), g.face(), i, 0))), "portail ouvert : case " + i + " fermée");
            }
            vrai(!tient(e, t.monde(GrandBloc.cellule(g.pos(), g.face(), 0, 0).relative(g.face().getOpposite()))), "on traverse un vantail rangé");
            vrai(sortie(e, dedans), "porte ouverte : on ne sort pas");
        }).thenSucceed();
    }

    /**
     * La maison 2, un garage de chaque côté et chaque clôture, en vrai : tout clos on ne sort de nulle part, même en rampant ; la porte
     * ouverte, si ; et une voiture de 2,5 blocs de large et 5 de long sort du garage tout droit.
     */
    @GameTest(template = VIDE, batch = LOT, timeoutTicks = 4000)
    public static void maisonGaragesEtClotures(GameTestHelper h) {
        Essai e = new Essai(h, 1_000_000, Direction.NORTH);
        Terrain t = e.t(0);
        for (BlockPos p : BlockPos.betweenClosed(t.monde(0, -1, 0), t.monde(30, -1, 30))) {
            e.level.setBlock(p, net.minecraft.world.level.block.Blocks.STONE.defaultBlockState(), 2 | 16);
        }
        e.installe();
        var suite = h.startSequence().thenWaitUntil(() -> e.commeLaSauvegarde(t));
        for (int k = 1; k <= 4; k++) {
            int contour = k;
            suite = suite.thenExecute(() -> {
                BaseClan b = e.base();
                b.maison = 2;
                b.contour = contour;
                b.dependances[0] = b.dependances[1] = Article.GARAGE;
                Travaux.demander(e.level, t);
            }).thenWaitUntil(() -> e.commeLaSauvegarde(t)).thenExecute(() -> {
                PlanTerrain p = PlanTerrain.get(e.server, e.base());
                egal(p.poses.size(), 4, "bâtiments en 3D");
                int haut = contour < 3 ? 3 : 4;
                vrai(!sort(e, t, p, BaseClan.CONTOUR, new BlockPos(15, 1, 23), haut), "clôture " + contour + " : un trou");
                ouvrir(e, t, portail(p, BaseClan.CONTOUR, 5));
                vrai(sort(e, t, p, BaseClan.CONTOUR, new BlockPos(15, 1, 23), haut), "clôture " + contour + " : portail ouvert, on ne sort pas");
                bouger(e, t, portail(p, BaseClan.CONTOUR, 5), false);       // des travaux laissent une porte comme elle est
                if (contour > 1) {
                    return;
                }
                BlockPos lit = p.reapparition;
                vrai(!sort(e, t, p, BaseClan.MAISON, lit, 9), "on sort de la maison 2 fermée");
                for (PlanTerrain.Fenetre f : p.fenetres.values()) {
                    f.bloc().cases(f.pos(), f.face(), (c, s) -> e.level.setBlock(t.monde(c),
                        e.level.getBlockState(t.monde(c)).setValue(FenetreBlock.ETAT, FenetreBlock.Etat.OUVERTE), 2 | 16));
                }
                vrai(!sort(e, t, p, BaseClan.MAISON, lit, 9), "on sort de la maison 2 par une fenêtre ouverte");
                ouvrir(e, t, portail(p, BaseClan.MAISON, 1));
                vrai(sort(e, t, p, BaseClan.MAISON, lit, 9), "maison 2 : porte ouverte, on ne sort pas");
                for (String cote : BaseClan.COTES) {
                    PlanTerrain.Place v = p.places.get(cote + ":v1");
                    BlockPos dedans = GrandBloc.cellule(v.pos(), v.face(), 1, 0);
                    vrai(!sort(e, t, p, cote, dedans, 9), "garage, " + cote + " : on sort tout fermé");
                    PlanTerrain.Portail service = portail(p, cote, 1);
                    ouvrir(e, t, service);
                    vrai(sort(e, t, p, cote, dedans, 9), "garage, " + cote + " : porte de service ouverte, on ne sort pas");
                    vrai(!roule(e, t, v), "garage, " + cote + " : la voiture traverse la grande porte");
                    ouvrir(e, t, portail(p, cote, 5));
                    vrai(roule(e, t, v), "garage, " + cote + " : la voiture ne sort pas");
                }
            });
        }
        suite.thenSucceed();
    }

    private static PlanTerrain.Portail portail(PlanTerrain p, String ou, int largeur) {
        return p.portails.stream().filter(x -> x.ou().equals(ou) && x.bloc().largeur == largeur).findFirst().orElseThrow();
    }

    /** La voiture garée là sort tout droit, huit blocs devant. */
    private static boolean roule(Essai e, Terrain t, PlanTerrain.Place v) {
        Direction f = t.monde(v.face());
        net.minecraft.world.phys.Vec3 a = net.minecraft.world.phys.Vec3.atBottomCenterOf(t.monde(GrandBloc.cellule(v.pos(), v.face(), 1, 0)));
        for (double d = -2; d <= 8; d += 0.25) {
            double x = a.x + f.getStepX() * d, z = a.z + f.getStepZ() * d, lx = f.getAxis() == Direction.Axis.X ? 2.5 : 1.25, lz = 3.75 - lx;
            if (!e.level.noCollision(e.chef, new net.minecraft.world.phys.AABB(x - lx, a.y + 0.05, z - lz, x + lx, a.y + 2, z + lz))) {
                return false;
            }
        }
        return true;
    }

    /** Un joueur qui rampe, à la demi-case près, sans monter plus haut que {@code haut} cases : quitte-t-il ce bâtiment (ou la cour) ? */
    private static boolean sort(Essai e, Terrain t, PlanTerrain p, String ou, BlockPos depart, int haut) {
        Set<BlockPos> vus = new HashSet<>();
        java.util.ArrayDeque<BlockPos> file = new java.util.ArrayDeque<>();
        BlockPos w = t.monde(depart);
        file.add(BlockPos.ZERO);
        vus.add(BlockPos.ZERO);
        while (!file.isEmpty()) {
            BlockPos c = file.poll();
            BlockPos la = t.local(BlockPos.containing(w.getX() + 0.5 + c.getX() / 2.0, w.getY() + 0.1 + c.getY() / 2.0, w.getZ() + 0.5 + c.getZ() / 2.0));
            if (ou.equals(BaseClan.CONTOUR) ? la.getX() < 0 || la.getZ() < 0 || la.getX() > 30 || la.getZ() > 29 : !ou.equals(p.batimentDe(la))) {
                return true;
            }
            for (Direction d : Direction.values()) {
                BlockPos n = c.relative(d);
                double x = w.getX() + 0.5 + n.getX() / 2.0, y = w.getY() + 0.01 + n.getY() / 2.0, z = w.getZ() + 0.5 + n.getZ() / 2.0;
                if (n.getY() >= 0 && n.getY() / 2.0 + 0.6 <= haut && vus.add(n)
                    && e.level.noCollision(e.chef, new net.minecraft.world.phys.AABB(x - 0.3, y, z - 0.3, x + 0.3, y + 0.6, z + 0.3))) {
                    file.add(n);
                }
            }
        }
        return false;
    }

    private static void ouvrir(Essai e, Terrain t, PlanTerrain.Portail g) {
        bouger(e, t, g, true);
    }

    private static void bouger(Essai e, Terrain t, PlanTerrain.Portail g, boolean ouvert) {
        g.bloc().cases(g.pos(), g.face(), (c, b) -> {
            BlockPos w = t.monde(c);
            e.level.setBlock(w, e.level.getBlockState(w).setValue(PortailBlock.OUVERT, ouvert), 2 | 16);
        });
    }

    /** Un joueur debout au milieu de cette case. */
    private static boolean tient(Essai e, BlockPos w) {
        return e.level.noCollision(e.chef, new net.minecraft.world.phys.AABB(w.getX() + 0.2, w.getY() + 0.01, w.getZ() + 0.2, w.getX() + 0.8, w.getY() + 1.8, w.getZ() + 0.8));
    }

    /** Un joueur qui rampe, au quart de case près, dans toutes les directions : arrive-t-il à 9 cases de là ? */
    private static boolean sortie(Essai e, BlockPos depart) {
        Set<BlockPos> vus = new HashSet<>();
        java.util.ArrayDeque<BlockPos> file = new java.util.ArrayDeque<>();
        file.add(BlockPos.ZERO);
        vus.add(BlockPos.ZERO);
        while (!file.isEmpty()) {
            BlockPos c = file.poll();
            if (Math.abs(c.getX()) > 36 || Math.abs(c.getZ()) > 36 || c.getY() > 20) {
                return true;
            }
            for (Direction d : Direction.values()) {
                BlockPos n = c.relative(d);
                double x = depart.getX() + 0.5 + n.getX() / 4.0, y = depart.getY() + 0.01 + n.getY() / 4.0, z = depart.getZ() + 0.5 + n.getZ() / 4.0;
                if (vus.add(n) && e.level.noCollision(e.chef, new net.minecraft.world.phys.AABB(x - 0.3, y, z - 0.3, x + 0.3, y + 0.6, z + 0.3))) {
                    file.add(n);
                }
            }
        }
        return false;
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
