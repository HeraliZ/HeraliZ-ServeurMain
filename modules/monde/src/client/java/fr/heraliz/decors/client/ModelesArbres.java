package fr.heraliz.decors.client;

import fr.heraliz.decors.HeralizDecors;
import fr.heraliz.decors.bloc.Arbre;
import fr.heraliz.decors.bloc.Souche;
import fr.heraliz.noyau.client.leger.Legers;
import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import javax.annotation.Nullable;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.BlockModelShaper;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.block.model.ItemOverrides;
import net.minecraft.client.renderer.block.model.ItemTransforms;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.ChunkRenderTypeSet;
import net.minecraftforge.client.event.ModelEvent;
import net.minecraftforge.client.model.IDynamicBakedModel;
import net.minecraftforge.client.model.data.ModelData;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Dessin des arbres modelés et de leurs souches (24/12). Toutes les formes, dans leurs trois versions, tiennent dans un seul fichier, {@code arbres.bin}, écrit par
 * modules/monde/outils/rue/fabriquer.py et lu d'un coup : un modèle par case faisait plus de 7 000 petits fichiers, plusieurs secondes au démarrage. Une face
 * n'est fabriquée que la première fois qu'un morceau de carte s'en sert, puis elle est gardée : les formes que le joueur ne croise pas ne coûtent rien.
 * <p>
 * Qui est dessiné de près, de loin ou à l'horizon : {@link Legers}, d'après la distance du pied de l'arbre.
 */
@Mod.EventBusSubscriber(modid = HeralizDecors.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ModelesArbres {
    private ModelesArbres() {}

    private static final ResourceLocation FICHIER = new ResourceLocation(HeralizDecors.MODID, "arbres.bin");

    @SubscribeEvent
    public static void remplacer(ModelEvent.ModifyBakingResult e) {
        try (InputStream f = Minecraft.getInstance().getResourceManager().open(FICHIER)) {
            Donnees d = new Donnees(ByteBuffer.wrap(f.readAllBytes()));
            Map<ResourceLocation, BakedModel> m = e.getModels();
            for (Arbre a : Arbre.tous()) {
                poser(m, d, a.forme().nom(), a.getStateDefinition().getPossibleStates());
                Souche s = a.souche();
                if (s != null) poser(m, d, "souche_" + a.forme().nom(), s.getStateDefinition().getPossibleStates());
            }
        } catch (IOException | RuntimeException ex) {
            HeralizDecors.LOG.error("Arbres modelés invisibles : {} illisible", FICHIER, ex);
        }
    }

    private static void poser(Map<ResourceLocation, BakedModel> m, Donnees d, String nom, List<BlockState> etats) {
        int[][] piece = d.pieces.get(nom);
        if (piece == null) {
            HeralizDecors.LOG.error("Arbre {} absent de {}", nom, FICHIER);
            return;
        }
        for (BlockState s : etats) {
            int k = s.getBlock() instanceof Arbre a ? a.numero(s) : 0;
            if (s.getRenderShape() != RenderShape.MODEL || k >= piece.length) continue;
            int[] c = piece[k];                                                      // [début, faces de près, de loin, d'horizon]
            int quarts = s.getValue(Arbre.FACING).get2DDataValue() + 2 & 3;          // nord : 0, puis dans le sens des aiguilles
            ResourceLocation cle = BlockModelShaper.stateToModelLocation(s);
            BakedModel vide = m.get(cle);
            if (vide == null) continue;
            Morceau pres = new Morceau(d, vide, c[0], c[1], quarts);
            // une souche (19 faces) n'a pas de version de loin : la même jusqu'à l'horizon, au lieu de disparaître d'un coup à 32 blocs
            m.put(cle, Legers.versions(pres, c[2] > 0 ? new Morceau(d, vide, c[0] + c[1], c[2], quarts) : s.getBlock() instanceof Souche ? pres : null,
                    c[3] == 0 ? null : new Morceau(d, vide, c[0] + c[1] + c[2], c[3], quarts)));
        }
    }

    /** Contenu de arbres.bin (format : geo.binaire, dans les outils) ; jamais modifié après lecture, donc lisible par tous les fils de construction. */
    static final class Donnees {
        private static final int FACE = 56;
        final Map<String, int[][]> pieces = new HashMap<>();
        private final ByteBuffer b;
        private final int debut;
        private final ResourceLocation[] planches;
        private final TextureAtlasSprite[] images;

        Donnees(ByteBuffer b) {
            this.b = b;
            if (b.getInt() != 0x41524231) throw new IllegalArgumentException("format inconnu");
            planches = new ResourceLocation[b.getShort()];
            images = new TextureAtlasSprite[planches.length];
            for (int i = 0; i < planches.length; i++) planches[i] = new ResourceLocation(texte(b));
            int n = 0;
            for (int i = b.getShort(); i > 0; i--) {
                String nom = texte(b);
                int[][] cases = new int[b.getShort()][];
                for (int k = 0; k < cases.length; k++) {
                    int[] c = cases[k] = new int[] {n, b.getShort(), b.getShort(), b.getShort()};
                    n += c[1] + c[2] + c[3];
                }
                pieces.put(nom, cases);
            }
            debut = b.position() + 4;
            if (b.getInt() != n || b.capacity() != debut + n * FACE) throw new IllegalArgumentException("fichier incomplet");
        }

        private static String texte(ByteBuffer b) {
            byte[] t = new byte[b.getShort()];
            b.get(t);
            return new String(t, StandardCharsets.UTF_8);
        }

        /** Image d'une planche dans la grande texture des blocs : cherchée à la première face, quand la texture est prête. */
        private TextureAtlasSprite image(int i) {
            TextureAtlasSprite s = images[i];
            if (s == null) images[i] = s = Minecraft.getInstance().getModelManager().getAtlas(TextureAtlas.LOCATION_BLOCKS).getSprite(planches[i]);
            return s;
        }

        /** Faces n° de à de + nombre - 1, tournées de quarts quarts de tour autour du milieu de la case. */
        List<BakedQuad> faces(int de, int nombre, int quarts) {
            BakedQuad[] l = new BakedQuad[nombre];
            for (int i = 0; i < nombre; i++) {
                int o = debut + (de + i) * FACE, genre = b.get(o);
                l[i] = face(o, image(genre & 15), (genre & 16) != 0 ? 0 : -1, quarts);
            }
            return List.of(l);
        }

        BakedQuad face(int o, TextureAtlasSprite image, int teinte, int quarts) {
            int nx = b.get(o + 1), ny = b.get(o + 2), nz = b.get(o + 3);
            for (int q = 0; q < quarts; q++) {
                int x = nx;
                nx = -nz;
                nz = x;
            }
            int normale = nx & 255 | (ny & 255) << 8 | (nz & 255) << 16;
            float u0 = image.getU0(), u1 = image.getU1() - u0, v0 = image.getV0(), v1 = image.getV1() - v0;
            int[] v = new int[32];                                                   // place, couleur, image, lumière (0 : celle du lieu), normale
            for (int k = 0; k < 4; k++) {
                int p = o + 4 + k * 13, s = k * 8;
                float x = b.getShort(p) / 2048f, y = b.getShort(p + 2) / 2048f, z = b.getShort(p + 4) / 2048f;
                for (int q = 0; q < quarts; q++) {
                    float t = x;
                    x = 1 - z;
                    z = t;
                }
                v[s] = Float.floatToRawIntBits(x);
                v[s + 1] = Float.floatToRawIntBits(y);
                v[s + 2] = Float.floatToRawIntBits(z);
                v[s + 3] = 0xFF000000 | (b.get(p + 12) & 255) << 16 | (b.get(p + 11) & 255) << 8 | b.get(p + 10) & 255;
                v[s + 4] = Float.floatToRawIntBits(u0 + u1 * ((b.getShort(p + 6) & 0xFFFF) / 65535f));
                v[s + 5] = Float.floatToRawIntBits(v0 + v1 * ((b.getShort(p + 8) & 0xFFFF) / 65535f));
                v[s + 7] = normale;
            }
            return new BakedQuad(v, teinte, Direction.getNearest(nx, ny, nz), image, false);
        }
    }

    /** Une case d'arbre, dans une version et un sens : ses faces naissent au premier usage. L'ombre est déjà dans leurs couleurs. */
    private static final class Morceau implements IDynamicBakedModel {
        private static final ChunkRenderTypeSet PASSE = ChunkRenderTypeSet.of(RenderType.cutoutMipped());
        private final Donnees donnees;
        private final BakedModel vide;
        private final int debut, nombre, quarts;
        private volatile List<BakedQuad> faces;

        Morceau(Donnees donnees, BakedModel vide, int debut, int nombre, int quarts) {
            this.donnees = donnees;
            this.vide = vide;
            this.debut = debut;
            this.nombre = nombre;
            this.quarts = quarts;
        }

        @Override
        public List<BakedQuad> getQuads(@Nullable BlockState s, @Nullable Direction cote, RandomSource r, ModelData d, @Nullable RenderType passe) {
            if (cote != null || nombre == 0 || passe != null && passe != RenderType.cutoutMipped()) return List.of();
            List<BakedQuad> l = faces;
            if (l == null) faces = l = donnees.faces(debut, nombre, quarts);         // deux fils en même temps : deux fois le même résultat, sans conséquence
            return l;
        }

        @Override
        public ChunkRenderTypeSet getRenderTypes(BlockState s, RandomSource r, ModelData d) {
            return nombre == 0 ? ChunkRenderTypeSet.none() : PASSE;
        }

        @Override
        public boolean useAmbientOcclusion() {
            return false;
        }

        @Override
        public boolean isGui3d() {
            return true;
        }

        @Override
        public boolean usesBlockLight() {
            return true;
        }

        @Override
        public boolean isCustomRenderer() {
            return false;
        }

        @Override
        public TextureAtlasSprite getParticleIcon() {
            return vide.getParticleIcon(ModelData.EMPTY);
        }

        @Override
        public ItemTransforms getTransforms() {
            return ItemTransforms.NO_TRANSFORMS;
        }

        @Override
        public ItemOverrides getOverrides() {
            return ItemOverrides.EMPTY;
        }
    }
}
