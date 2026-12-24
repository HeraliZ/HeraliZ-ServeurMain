package fr.heraliz.recolte.serveur;

import fr.heraliz.noyau.api.Troncons;
import fr.heraliz.recolte.entites.Arbre;
import fr.heraliz.recolte.entites.Gisement;
import fr.heraliz.recolte.objets.ObjetsRecolte;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

import javax.annotation.Nullable;
import java.util.HashMap;
import java.util.Map;

/**
 * Ce que les joueurs autour voient et entendent quand on récolte : particules et sons de Minecraft, envoyés par le serveur
 * (A_FAIRE §6 ; de vrais sons viendront plus tard). Rien ici ne décide quoi que ce soit.
 */
public final class Effets {
    private Effets() {
    }

    /**
     * Un coup de pioche sur un gisement : éclats de la matière (pierre grise, écailles de rouille et étincelles du métal,
     * éclats et étincelles bleutées du titane), son de pierre ; à chaque étape un morceau s'arrache ; à la fin, il éclate.
     */
    public static void coupGisement(ServerLevel l, Gisement g, Vec3 point, boolean nouvelleEtape, boolean fini) {
        int type = g.type();
        RandomSource r = l.getRandom();
        ItemParticleOption eclats = new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Coups.matiere(Reglages.PIERRE + type)));
        BlockParticleOption roche = new BlockParticleOption(ParticleTypes.BLOCK, rocheDe(type).defaultBlockState());
        l.sendParticles(eclats, point.x, point.y, point.z, 8, 0.12, 0.12, 0.12, 0.08);
        l.sendParticles(roche, point.x, point.y, point.z, 4, 0.1, 0.1, 0.1, 0.05);
        if (type != Gisement.PIERRE) {
            l.sendParticles(ParticleTypes.CRIT, point.x, point.y, point.z, 5, 0.08, 0.08, 0.08, 0.3);
        }
        if (type == Gisement.RARE) {
            l.sendParticles(ParticleTypes.ELECTRIC_SPARK, point.x, point.y, point.z, 3, 0.1, 0.1, 0.1, 0.2);
        }
        l.playSound(null, point.x, point.y, point.z, SoundEvents.STONE_BREAK, SoundSource.BLOCKS, 0.9F, 0.85F + r.nextFloat() * 0.2F);
        if (type == Gisement.METAL) {
            l.playSound(null, point.x, point.y, point.z, SoundEvents.ANVIL_LAND, SoundSource.BLOCKS, 0.15F, 1.7F + r.nextFloat() * 0.2F);
        } else if (type == Gisement.RARE) {
            l.playSound(null, point.x, point.y, point.z, SoundEvents.AMETHYST_BLOCK_HIT, SoundSource.BLOCKS, 1.0F, 0.8F + r.nextFloat() * 0.4F);
        }
        if (nouvelleEtape || fini) {
            double x = g.getX(), y = g.getY() + g.getBbHeight() * 0.5, z = g.getZ(), w = g.getBbWidth() * 0.35;
            l.sendParticles(eclats, x, y, z, fini ? 30 : 16, w, 0.25, w, 0.12);
            l.sendParticles(roche, x, g.getY() + 0.2, z, fini ? 40 : 20, w, 0.15, w, 0.1);
            if (fini) {
                l.sendParticles(ParticleTypes.POOF, x, y, z, 6, w, 0.2, w, 0.02);
            }
            l.playSound(null, x, y, z, SoundEvents.STONE_BREAK, SoundSource.BLOCKS, 1.2F, fini ? 0.6F : 0.75F);
        }
    }

    /** Bois et feuilles de Minecraft dont viennent les éclats d'un arbre ; pas de feuilles pour un arbre mort. */
    public record Essence(Block bois, @Nullable Block feuilles) {
    }

    private static final Essence BOULEAU = new Essence(Blocks.BIRCH_LOG, Blocks.BIRCH_LEAVES), EPICEA = new Essence(Blocks.SPRUCE_LOG, Blocks.SPRUCE_LEAVES);
    private static final Map<String, Essence> ESSENCES = new HashMap<>();

    /** L'essence d'une espèce d'arbre de la carte ({@code fr.heraliz.decors.bloc.Arbre.Forme.espece} : « epicea », « chene »...). */
    public static Essence essence(String espece) {
        return ESSENCES.computeIfAbsent(espece, e -> e.contains("bouleau") ? BOULEAU
                : e.contains("epicea") || e.contains("pin") || e.contains("meleze") || e.contains("cypres") ? EPICEA
                : e.contains("mort") || e.contains("brule") ? new Essence(Blocks.DARK_OAK_LOG, null)
                : e.contains("palmier") ? new Essence(Blocks.JUNGLE_LOG, Blocks.JUNGLE_LEAVES) : new Essence(Blocks.OAK_LOG, Blocks.OAK_LEAVES));
    }

    /** Un coup de hache sur un arbre debout : copeaux et écorce au point touché, quelques feuilles tombent, son de bois. */
    public static void coupArbre(ServerLevel l, Arbre a, Vec3 point) {
        coup(l, essence(a), point, a.getX(), a.getY() + 6.0, a.getZ());
    }

    /** Le même, sur un vrai arbre de la carte (24/12) : ses feuilles tombent du bas de sa couronne. */
    public static void coupTronc(ServerLevel l, Essence e, Vec3 point, BlockPos pied, int hauteur) {
        coup(l, e, point, pied.getX() + 0.5, pied.getY() + Mth.clamp(hauteur * 0.45, 2.5, 8.0), pied.getZ() + 0.5);
    }

    private static void coup(ServerLevel l, Essence e, Vec3 point, double x, double y, double z) {
        RandomSource r = l.getRandom();
        l.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(ObjetsRecolte.BUCHE.get())), point.x, point.y, point.z,
                8, 0.08, 0.08, 0.08, 0.1);
        l.sendParticles(eclats(e.bois()), point.x, point.y, point.z, 4, 0.06, 0.06, 0.06, 0.05);
        if (e.feuilles() != null) {
            l.sendParticles(eclats(e.feuilles()), x, y, z, 5, 1.6, 1.2, 1.6, 0.02);
        }
        l.playSound(null, point.x, point.y, point.z, SoundEvents.WOOD_HIT, SoundSource.BLOCKS, 1.0F, 0.8F + r.nextFloat() * 0.2F);
        l.playSound(null, point.x, point.y, point.z, SoundEvents.ZOMBIE_ATTACK_WOODEN_DOOR, SoundSource.BLOCKS, 0.25F, 1.5F + r.nextFloat() * 0.2F);
    }

    private static BlockParticleOption eclats(Block b) {
        return new BlockParticleOption(ParticleTypes.BLOCK, b.defaultBlockState());
    }

    /** Dernier coup : l'arbre craque et commence à tomber. */
    public static void craque(ServerLevel l, Arbre a) {
        craque(l, essence(a), a.getX(), a.getY() + 0.8, a.getZ());
    }

    public static void craqueTronc(ServerLevel l, Essence e, BlockPos pied) {
        craque(l, e, pied.getX() + 0.5, pied.getY() + 0.8, pied.getZ() + 0.5);
    }

    private static void craque(ServerLevel l, Essence e, double x, double y, double z) {
        l.sendParticles(eclats(e.bois()), x, y, z, 14, 0.2, 0.15, 0.2, 0.1);
        l.playSound(null, x, y, z, SoundEvents.WOOD_BREAK, SoundSource.BLOCKS, 1.2F, 0.5F);
        l.playSound(null, x, y, z, SoundEvents.ZOMBIE_BREAK_WOODEN_DOOR, SoundSource.BLOCKS, 0.5F, 0.6F);
    }

    /**
     * L'arbre touche le sol (≈ 2,4 s après le dernier coup) : poussière du sol et feuilles le long du tronc couché, dans la
     * direction de la chute, et le bruit de l'impact.
     */
    public static void impact(ServerLevel l, Arbre a, double longueur) {
        impact(l, essence(a), a.getX(), a.getY(), a.getZ(), a.direction(), longueur, false);
    }

    /** Le même pour un vrai arbre de la carte : la poussière suit le terrain, en pente aussi. */
    public static void impactTronc(ServerLevel l, Essence e, BlockPos pied, float direction, int hauteur) {
        impact(l, e, pied.getX() + 0.5, pied.getY(), pied.getZ() + 0.5, direction, hauteur, true);
    }

    private static void impact(ServerLevel l, Essence e, double ax, double ay, double az, float direction, double longueur, boolean terrain) {
        double ang = Math.toRadians(direction), dx = -Math.sin(ang), dz = Math.cos(ang);
        Block sol = l.getBlockState(BlockPos.containing(ax, ay - 1.0, az)).getBlock();
        BlockParticleOption poussiere = eclats(sol == Blocks.AIR ? Blocks.DIRT : sol);
        BlockParticleOption feuillage = e.feuilles() == null ? null : eclats(e.feuilles());
        for (double d = 1.5; d <= longueur; d += 1.5) {
            double x = ax + dx * d, z = az + dz * d, y = (terrain ? dessus(l, x, ay, z) : ay) + 0.3;
            l.sendParticles(poussiere, x, y, z, 4, 0.35, 0.1, 0.35, 0.15);
            l.sendParticles(ParticleTypes.POOF, x, y, z, 1, 0.3, 0.05, 0.3, 0.02);
            if (feuillage != null && d >= longueur * 0.35) {
                l.sendParticles(feuillage, x, y + 0.5, z, 6, 1.2, 0.4, 1.2, 0.1);
            }
        }
        double x = ax + dx * longueur * 0.6, z = az + dz * longueur * 0.6, y = ay + 0.3;
        l.playSound(null, x, y, z, SoundEvents.ZOMBIE_BREAK_WOODEN_DOOR, SoundSource.BLOCKS, 1.4F, 0.45F);
        l.playSound(null, x, y, z, SoundEvents.GRASS_BREAK, SoundSource.BLOCKS, 1.2F, 0.6F);
        l.playSound(null, x, y, z, SoundEvents.WOOD_BREAK, SoundSource.BLOCKS, 1.0F, 0.5F);
    }

    /** Le tronc couché s'efface (dernières bûches données) : un peu de poussière le long du tronc. */
    public static void tronc(ServerLevel l, Arbre a, double longueur) {
        tronc(l, essence(a), a.getX(), a.getY(), a.getZ(), a.direction(), longueur, false);
    }

    public static void departTronc(ServerLevel l, Essence e, BlockPos pied, float direction, int hauteur) {
        tronc(l, e, pied.getX() + 0.5, pied.getY(), pied.getZ() + 0.5, direction, hauteur, true);
    }

    private static void tronc(ServerLevel l, Essence e, double ax, double ay, double az, float direction, double longueur, boolean terrain) {
        double ang = Math.toRadians(direction), dx = -Math.sin(ang), dz = Math.cos(ang);
        BlockParticleOption ecorce = eclats(e.bois());
        for (double d = 1.0; d <= longueur; d += 2.0) {
            double x = ax + dx * d, z = az + dz * d, y = (terrain ? dessus(l, x, ay, z) : ay) + 0.4;
            l.sendParticles(ParticleTypes.POOF, x, y, z, 2, 0.3, 0.1, 0.3, 0.01);
            l.sendParticles(ecorce, x, y, z, 3, 0.3, 0.1, 0.3, 0.05);
        }
        l.playSound(null, ax + dx * longueur * 0.5, ay + 0.4, az + dz * longueur * 0.5, SoundEvents.WOOD_BREAK, SoundSource.BLOCKS, 0.8F, 0.8F);
    }

    /** Dessus du sol en (x, z), à quelques blocs près de {@code y} (tronçon pas chargé, toit, autre tronc : à la même hauteur). */
    private static double dessus(ServerLevel l, double x, double y, double z) {
        BlockPos p = BlockPos.containing(x, y, z);
        if (!Troncons.charge(l, p)) {
            return y;
        }
        int h = l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, p.getX(), p.getZ());
        return h < y - 8.0 || h > y + 5.0 ? y : h;
    }

    private static Essence essence(Arbre a) {
        return a.espece() == Arbre.EPICEA ? EPICEA : BOULEAU;
    }

    private static Block rocheDe(int type) {
        return type == Gisement.METAL ? Blocks.IRON_ORE : type == Gisement.RARE ? Blocks.DEEPSLATE : Blocks.STONE;
    }
}
