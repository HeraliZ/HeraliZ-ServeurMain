package fr.heraliz.crac.terrains;

import fr.heraliz.crac.block.CoeurClanBlock;
import fr.heraliz.crac.heraliz.CoeursClans;
import fr.heraliz.crac.placable.TableArmurier;
import fr.heraliz.crac.registry.ModBlocks;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.GlobalPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BedPart;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraftforge.registries.ForgeRegistries;
import org.jetbrains.annotations.Nullable;

/**
 * Les blocs que doit montrer un terrain, calculés de la sauvegarde seule : bâtiments, meubles, boîtiers, alarmes, plans,
 * portails, cœur, limite invisible. Jamais l'inverse : aucun bloc du monde ne dit ce que possède un clan.
 */
final class Composition {
    /** Hauteur de la limite invisible et de ce qui est remis en place, au-dessus du sol. */
    static final int HAUT = 24;
    private static final ResourceLocation TABLE = new ResourceLocation("tacz", "gun_smith_table");

    final Terrain terrain;
    /** Case du terrain -> bloc, déjà tourné comme le terrain. */
    final Long2ObjectOpenHashMap<BlockState> blocs;
    @Nullable
    final UUID groupe;
    @Nullable
    final BlockPos coeur;

    private final Rotation tour;

    /** Ce que doit montrer le terrain maintenant ; null si un dessin manque. */
    @Nullable
    static Composition faire(ServerLevel level, Terrain t) {
        UUID clan = TerrainsDonnees.get(level.getServer()).clan(t.id());
        BaseClan base = clan == null ? null : BaseClan.get(level.getServer(), clan);
        PlanTerrain plan = PlanTerrain.get(level.getServer(), base);
        return plan == null ? null : new Composition(level, t, clan, base, plan);
    }

    private Composition(ServerLevel level, Terrain t, @Nullable UUID clan, @Nullable BaseClan base, PlanTerrain plan) {
        this.terrain = t;
        this.tour = t.rotation();
        this.blocs = new Long2ObjectOpenHashMap<>(plan.blocs.size() + 2048);
        plan.blocs.forEach((k, s) -> this.blocs.put(k.longValue(), s.rotate(this.tour)));
        for (PlanTerrain.Plan p : plan.plans) {
            grand(switch (p.genre()) {
                case TABLE_PLAN -> ContenuTerrains.TABLE_PLAN.get();
                case PLAN_MURAL -> ContenuTerrains.PLAN_MURAL.get();
                case PANNEAU -> ContenuTerrains.PANNEAU.get();
            }, p.pos(), p.face());
        }
        for (PlanTerrain.Portail p : plan.portails) {
            grand(p.bloc(), p.pos(), p.face());
        }
        UUID g = null;
        BlockPos c = null;
        if (base != null) {
            for (PlanTerrain.Place p : plan.places.values()) {
                if (p.type() == TypePlace.FOUR) {
                    grand(ContenuTerrains.FOUR.get(), p.pos(), p.face());
                }
                Meuble m = base.meubles.get(p.cle());
                if (m != null) {
                    meuble(m.article, p);
                }
            }
            for (PlanTerrain.Fenetre f : plan.fenetres.values()) {
                fenetre(f, base.fenetre(f));
            }
            for (PlanTerrain.Mural b : plan.boitiers.values()) {
                this.mettre(b.pos(), ContenuTerrains.BOITIER.get().etat(b.face(), true).setValue(BoitierBlock.ETAT, etat(base, b.ou())).rotate(this.tour));
            }
            for (String ou : base.alarmes.keySet()) {
                for (PlanTerrain.Mural a : plan.alarmes) {
                    if (a.ou().equals(ou)) {   // une par bâtiment : la première place prévue au dessin
                        grand(ContenuTerrains.ALARME.get(), a.pos(), a.face());
                        break;
                    }
                }
            }
            var claim = ClaimsTerrains.claim(level, t);
            g = claim == null ? null : claim.groupId();
            GlobalPos gp = g == null ? null : CoeursClans.place(level.getServer(), g);
            for (PlanTerrain.Place p : plan.places.values()) {
                if (p.type() == TypePlace.COEUR && gp != null && gp.dimension() == level.dimension() && gp.pos().equals(t.monde(p.pos()))) {
                    c = gp.pos();
                    this.mettre(p.pos(), ModBlocks.COEUR_CLAN.get().defaultBlockState().setValue(CoeurClanBlock.FACING, p.face()).rotate(this.tour));
                }
            }
            if (PrixTerrains.get().defense(base.contour == 0 ? "" : base.batiment(BaseClan.CONTOUR).id).base() > 0 && !base.forces.contains(BaseClan.CONTOUR)) {
                this.limite();
            }
            for (PlanTerrain.Porte p : plan.portes) {
                if (base.forces.contains(p.ou())) {
                    this.ouvrir(p);
                }
            }
        }
        this.groupe = g;
        this.coeur = c;
    }

    private void ouvrir(PlanTerrain.Porte p) {
        for (int i = 0; i < p.largeur(); i++) {
            for (int j = 0; j < p.hauteur(); j++) {
                long k = GrandBloc.cellule(p.pos(), p.face(), i, j).asLong();
                BlockState s = this.blocs.get(k);
                if (s != null && s.hasProperty(BlockStateProperties.OPEN)) {
                    this.blocs.put(k, s.setValue(BlockStateProperties.OPEN, true));
                }
            }
        }
    }

    static BoitierBlock.Etat etat(BaseClan base, String ou) {
        if (base.forces.contains(ou)) {
            return BoitierBlock.Etat.FORCE;
        }
        BaseClan.Raid r = base.raids.get(ou);
        if (r != null && r.total > 0) {
            return BoitierBlock.Etat.ATTAQUE;
        }
        Boitier b = base.boitier(ou);
        return b == null || b.bons() == 0 ? BoitierBlock.Etat.VIDE : b.bons() * 3 >= b.taille() * 2 ? BoitierBlock.Etat.PLEIN : BoitierBlock.Etat.PEU;
    }

    private void mettre(BlockPos local, BlockState s) {
        this.blocs.put(local.asLong(), s);
    }

    private void grand(GrandBloc b, BlockPos pos, Direction face) {
        for (int i = 0; i < b.largeur; i++) {
            for (int j = 0; j < b.hauteur; j++) {
                this.mettre(GrandBloc.cellule(pos, face, i, j), b.etat(face, i == 0 && j == 0).rotate(this.tour));
            }
        }
    }

    private void fenetre(PlanTerrain.Fenetre f, FenetreBlock.Etat e) {
        for (int i = 0; i < f.bloc().largeur; i++) {
            for (int j = 0; j < f.bloc().hauteur; j++) {
                this.mettre(GrandBloc.cellule(f.pos(), f.face(), i, j),
                    f.bloc().etat(f.face(), i == 0 && j == 0).setValue(FenetreBlock.ETAT, e).rotate(this.tour));
            }
        }
    }

    private void meuble(Article a, PlanTerrain.Place p) {
        if (a == Article.ETABLI) {
            Block table = ForgeRegistries.BLOCKS.getValue(TABLE);
            if (table == null || table == Blocks.AIR) {
                this.mettre(p.pos(), Blocks.CRAFTING_TABLE.defaultBlockState());   // sans TaCZ (essais)
                return;
            }
            // deux cases, comme un lit couché de côté : le pied à gauche, la tête à droite (TableArmurier)
            Direction droite = p.face().getCounterClockWise();
            BlockState pied = TableArmurier.etat(table, droite);
            this.mettre(p.pos(), pied.rotate(this.tour));
            this.mettre(p.pos().relative(droite), (pied.hasProperty(BlockStateProperties.BED_PART)
                ? pied.setValue(BlockStateProperties.BED_PART, BedPart.HEAD) : pied).rotate(this.tour));
            return;
        }
        if (ContenuTerrains.bloc(a) instanceof GrandBloc b) {
            grand(b, p.pos(), p.face());
        }
    }

    /** Cases libres de la ceinture du contour, du sol à {@value #HAUT}, et un couvercle : rien n'entre par-dessus. */
    private void limite() {
        int est = Terrain.COTE - 1, sud = Terrain.COTE - 2;   // le mur du sud recule d'une case : son boîtier est devant
        LimiteBlock l = ContenuTerrains.LIMITE.get();
        for (int x = 0; x <= est; x++) {
            for (int z = 0; z <= sud; z++) {
                int dx = x == 0 ? -1 : x == est ? 1 : 0, dz = z == 0 ? -1 : z == sud ? 1 : 0;
                BlockState s = l.defaultBlockState().setValue(LimiteBlock.DEHORS, LimiteBlock.Dehors.de(dx, dz)).rotate(this.tour);
                for (int y = dx == 0 && dz == 0 ? HAUT : 1; y <= HAUT; y++) {
                    long k = BlockPos.asLong(x, y, z);
                    BlockState la = this.blocs.get(k);
                    if (la == null || la.isAir()) {
                        this.blocs.put(k, s);
                    }
                }
            }
        }
    }

    /**
     * Ce qui doit être à cette case du terrain. Au-dessus du sol, rien de prévu veut dire vide ; au sol, la terre ou le sable
     * de l'île restent, et un plancher enlevé redevient de l'herbe.
     */
    BlockState voulu(int x, int y, int z, BlockState la) {
        BlockState s = this.blocs.get(BlockPos.asLong(x, y, z));
        if (s != null) {
            return y == 0 && s.isAir() ? Blocks.GRASS_BLOCK.defaultBlockState() : s;
        }
        if (y > 0) {
            return Blocks.AIR.defaultBlockState();
        }
        return sol(la) ? la : Blocks.GRASS_BLOCK.defaultBlockState();
    }

    private static boolean sol(BlockState s) {
        return s.is(net.minecraft.tags.BlockTags.DIRT) || s.is(net.minecraft.tags.BlockTags.SAND) || s.is(Blocks.GRAVEL) || s.is(Blocks.DIRT_PATH);
    }
}
