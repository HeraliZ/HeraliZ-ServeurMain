package fr.heralisz.utils.ambiance;

import fr.heraliz.decors.BlocsCouches;
import fr.heraliz.decors.bloc.Arbre;
import me.jellysquid.mods.sodium.client.model.quad.BakedQuadView;
import me.jellysquid.mods.sodium.client.model.quad.properties.ModelQuadFacing;
import me.jellysquid.mods.sodium.client.render.chunk.terrain.DefaultTerrainRenderPasses;
import me.jellysquid.mods.sodium.client.render.chunk.terrain.material.DefaultMaterials;
import me.jellysquid.mods.sodium.client.render.chunk.terrain.material.Material;
import me.jellysquid.mods.sodium.client.render.chunk.vertex.format.ChunkVertexEncoder;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.BushBlock;
import net.minecraft.world.level.block.DoublePlantBlock;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.WaterlilyBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;

/**
 * Ce que {@link Terrain} doit savoir de chaque face du terrain, écrit une fois quand Embeddium construit un morceau de carte, dans deux places qu'il n'utilise pas :
 * <ul>
 * <li>de quel côté la face regarde ({@link TableFaces}) : les cinq bits libres de la « matière » ;</li>
 * <li>à quel point chaque sommet plie au vent : l'opacité du sommet, sans usage dans les passes pleines et trouées (255 : ne bouge pas).</li>
 * </ul>
 * Rien ne grossit en mémoire, et le programme d'origine d'Embeddium ne lit ni l'un ni l'autre : revenir à lui redonne l'image d'avant. Plusieurs fils à la fois :
 * aucune variable de calcul ne change après le chargement.
 */
public final class FacesTerrain {
    private FacesTerrain() {}

    /** Souplesse des feuilles d'un arbre, d'un bloc de feuilles, et d'un fourré (moins : un joueur immobile s'y cache). */
    private static final float ARBRE = 1f, FEUILLES = 0.8f, FOURRE = 0.55f;

    /** Une matière d'Embeddium et le côté de la face, dans les bits 3 à 7. */
    private static final class Marquee extends Material {
        private final int bits;

        Marquee(Material m, int sorte) {
            super(m.pass, m.alphaCutoff, m.mipped);
            this.bits = m.bits() & 7 | sorte << 3;
        }

        @Override
        public int bits() {
            return bits;
        }
    }

    /** [matière d'origine, 0 à 7][sorte] */
    private static final Material[][] MARQUEES = new Material[8][];

    static {
        for (Material m : new Material[]{DefaultMaterials.SOLID,
                DefaultMaterials.CUTOUT,
                DefaultMaterials.CUTOUT_MIPPED}) {
            Material[] l = new Material[TableFaces.SORTES];
            for (int i = 0; i < l.length; i++) l[i] = i == 0 ? m : new Marquee(m, i);
            MARQUEES[m.bits() & 7] = l;
        }
    }

    /** Vrai dès qu'une face a été marquée : le mixin d'Embeddium est en place (journal). */
    static volatile boolean branche;

    /** Marque une face avant qu'elle soit écrite. sommets : ses quatre coins, y mesuré depuis le bas du morceau ; bas : hauteur du bloc. */
    public static Material marquer(Material m, BlockState etat, BakedQuadView q, ChunkVertexEncoder.Vertex[] sommets, float bas) {
        if (!branche) branche = true;
        if (m.pass == DefaultTerrainRenderPasses.TRANSLUCENT) return m;
        Material[] l = MARQUEES[m.bits() & 7];
        if (l == null) return m;
        Block b = etat.getBlock();
        if (m.pass == DefaultTerrainRenderPasses.CUTOUT) plier(b, etat, q, sommets, bas);
        return l[sorte(b, q)];
    }

    private static int sorte(Block b, BakedQuadView q) {
        if (q.getLight(0) != 0) return TableFaces.SANS;                  // face qui éclaire d'elle-même
        if (q.hasShade()) {
            ModelQuadFacing f = q.getNormalFace();
            return switch (f) {
                case POS_X -> 22;
                case NEG_X -> 5;
                case POS_Y -> 16;
                case NEG_Y -> 11;
                case POS_Z -> 14;
                case NEG_Z -> 13;
                default -> {
                    int n = q.getComputedFaceNormal();
                    yield TableFaces.sorte((byte) n, (byte) (n >> 8), (byte) (n >> 16));
                }
            };
        }
        if (b instanceof Arbre) {
            int n = q.getModFaceNormal();
            return TableFaces.arbre((byte) n, (byte) (n >> 8), (byte) (n >> 16));
        }
        return TableFaces.SANS;                                          // pentes en couches, herbes : éclairées comme un sol
    }

    private static void plier(Block b, BlockState etat, BakedQuadView q, ChunkVertexEncoder.Vertex[] sommets, float bas) {
        if (b instanceof Arbre a) {
            souplesse(sommets, bas, 0f, !q.hasColor() ? 0f : a.forme().taille() == Arbre.Taille.BUISSON ? FOURRE : ARBRE);     // sans teinte : tronc, branche, rocher
        } else if (b instanceof LeavesBlock) {
            souplesse(sommets, bas, 0f, FEUILLES);
        } else if (b instanceof DoublePlantBlock) {
            souplesse(sommets, bas, 0.55f, etat.getValue(DoublePlantBlock.HALF) == DoubleBlockHalf.UPPER ? 0.55f : 0f);
        } else if (b instanceof BushBlock && !(b instanceof WaterlilyBlock) || b == BlocsCouches.TOUFFE.get()) {
            souplesse(sommets, bas, 0.9f, 0f);
        } else {
            for (ChunkVertexEncoder.Vertex v : sommets) v.color |= 0xFF000000;   // tout le reste ne bouge pas, même un modèle aux couleurs à demi transparentes
        }
    }

    /** Souplesse = pied + hauteur dans le bloc x pente, écrite dans l'opacité de la couleur du sommet. */
    private static void souplesse(ChunkVertexEncoder.Vertex[] sommets, float bas, float pente, float pied) {
        for (ChunkVertexEncoder.Vertex v : sommets) {
            float s = pied + pente * Math.max(0f, Math.min(1f, v.y - bas));
            v.color = v.color & 0xFFFFFF | 255 - Math.round(255f * Math.min(1f, s)) << 24;
        }
    }
}
