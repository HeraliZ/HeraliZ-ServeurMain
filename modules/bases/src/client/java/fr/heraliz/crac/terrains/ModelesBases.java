package fr.heraliz.crac.terrains;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import fr.heraliz.crac.Crac;
import fr.heraliz.noyau.client.leger.Legers;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.BlockModelShaper;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.block.model.ItemOverrides;
import net.minecraft.client.renderer.block.model.ItemTransforms;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.ChunkRenderTypeSet;
import net.minecraftforge.client.event.ModelEvent;
import net.minecraftforge.client.model.IDynamicBakedModel;
import net.minecraftforge.client.model.data.ModelData;
import net.minecraftforge.client.model.data.ModelProperty;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber;
import org.jetbrains.annotations.Nullable;

/**
 * Dessin des bâtiments en modèle 3D des terrains de clan, comme les arbres de l'île ({@code ModelesArbres}) : découpé case par
 * case et rangé avec le morceau de carte, aucune entité, rien à chaque image. Ce que montre une case vient de sa place
 * ({@link BatimentsClient}) et de l'état de sa porte ou de sa fenêtre ; quelle version (près, loin, horizon), de {@link Legers} ;
 * et si le dedans se dessine, avec les meubles posés, de {@link Interieurs}.
 * <p>
 * {@code bases3d.bin} et {@code bases3d.json} sont lus une fois, au premier bâtiment annoncé par le serveur : jamais quand le
 * système de bases est « RUST ». Une face naît la première fois qu'un morceau de carte s'en sert. Écrits par
 * {@code modules/bases/outils/terrains/modeles3d.py}.
 */
@EventBusSubscriber(modid = "crac", bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ModelesBases {
    private static final ResourceLocation FACES = new ResourceLocation(Crac.MODID, "bases3d.bin"), PLANS = new ResourceLocation(Crac.MODID, "bases3d.json");
    private static final int VERSIONS = 3, FACE = 64, PLEIN_JOUR = 64;
    private static final RenderType[] PASSES = {RenderType.solid(), RenderType.cutoutMipped(), RenderType.translucent(), RenderType.cutout()};
    private static final ModelProperty<Choix> CHOIX = new ModelProperty<>();

    private static Map<String, Dessin> dessins;

    private ModelesBases() {
    }

    // ------------------------------------------------------------------------------------------ branchement

    @SubscribeEvent
    public static void remplacer(ModelEvent.ModifyBakingResult e) {
        List<Block> l = new ArrayList<>(List.of(ContenuTerrains.CASE.get(), ContenuTerrains.PORTAIL_MODELE.get(), ContenuTerrains.FENETRE_MODELE.get(),
            ContenuTerrains.PORTE_MODELE.get(), ContenuTerrains.PORTE_GARAGE_MODELE.get()));
        Modele m = null;
        for (Block b : l) {
            for (BlockState s : b.getStateDefinition().getPossibleStates()) {
                ResourceLocation cle = BlockModelShaper.stateToModelLocation(s);
                if (m == null) {
                    m = new Modele(e.getModels().get(cle));
                }
                e.getModels().put(cle, m);
            }
        }
        List<Block> meubles = new ArrayList<>(List.of(ContenuTerrains.PLAN_MURAL.get()));
        ContenuTerrains.MEUBLES.values().forEach(b -> meubles.add(b.get()));
        for (Block b : meubles) {
            for (BlockState s : b.getStateDefinition().getPossibleStates()) {
                e.getModels().computeIfPresent(BlockModelShaper.stateToModelLocation(s), (k, entier) -> new Meuble(entier));
            }
        }
    }

    /** Images rechargées (pack, F3 + T) : les faces gardent leur place dans la grande texture, elles sont refaites. */
    @SubscribeEvent
    public static void recharge(ModelEvent.BakingCompleted e) {
        dessins = null;
        BatimentsClient.relire();
    }

    /** Le dessin de ce bâtiment, ou null s'il n'y en a pas. Fil principal. */
    @Nullable
    static Dessin dessin(String nom) {
        if (dessins == null) {
            dessins = lire();
        }
        return dessins.get(nom);
    }

    private static Map<String, Dessin> lire() {
        Map<String, Dessin> m = new HashMap<>();
        var fichiers = Minecraft.getInstance().getResourceManager();
        try (InputStream f = fichiers.open(FACES); InputStreamReader p = new InputStreamReader(fichiers.open(PLANS), StandardCharsets.UTF_8)) {
            Donnees d = new Donnees(ByteBuffer.wrap(f.readAllBytes()));
            for (Map.Entry<String, JsonElement> e : JsonParser.parseReader(p).getAsJsonObject().entrySet()) {
                m.put(e.getKey(), new Dessin(d, e.getValue().getAsJsonObject()));
            }
        } catch (IOException | RuntimeException e) {
            Crac.LOGGER.error("[CRac terrains] bâtiments en 3D invisibles : {} ou {} illisible", FACES, PLANS, e);
        }
        return m;
    }

    /** Un quart de tour dans le sens des aiguilles, vu du ciel. */
    static BlockPos tourner(BlockPos c, int quarts) {
        int x = c.getX(), z = c.getZ();
        for (int q = 0; q < (quarts & 3); q++) {
            int t = x;
            x = -z;
            z = t;
        }
        return new BlockPos(x, c.getY(), z);
    }

    // ------------------------------------------------------------------------------------------ faces

    /** Contenu de bases3d.bin, jamais modifié : lisible par tous les fils de construction. */
    private static final class Donnees {
        final Map<String, List<Morceau>> pieces = new HashMap<>();
        private final ByteBuffer b;
        private final ResourceLocation planche;
        private final int debut;

        Donnees(ByteBuffer b) {
            this.b = b;
            if (b.getInt() != 0x42415331) {
                throw new IllegalArgumentException("format inconnu");
            }
            this.planche = new ResourceLocation(texte(b));
            int n = 0;
            for (int i = b.getShort(); i > 0; i--) {
                List<Morceau> l = new ArrayList<>();
                this.pieces.put(texte(b), l);
                for (int k = b.getShort(); k > 0; k--) {
                    BlockPos c = new BlockPos(b.get(), b.get(), b.get());
                    Morceau m = new Morceau(this, c, n, b.getShort(), b.getShort(), b.getShort());
                    l.add(m);
                    n += m.nombres[0] + m.nombres[1] + m.nombres[2];
                }
            }
            this.debut = b.position() + 4;
            if (b.getInt() != n || b.capacity() != this.debut + n * FACE) {
                throw new IllegalArgumentException("fichier incomplet");
            }
        }

        private static String texte(ByteBuffer b) {
            byte[] t = new byte[b.getShort()];
            b.get(t);
            return new String(t, StandardCharsets.UTF_8);
        }

        /** Faces n° {@code de} et suivantes, par genre (l'ordre de {@link #PASSES}), tournées autour du milieu de la case. */
        List<BakedQuad>[] faces(int de, int nombre, int quarts) {
            TextureAtlasSprite image = Minecraft.getInstance().getModelManager().getAtlas(TextureAtlas.LOCATION_BLOCKS).getSprite(this.planche);
            List<List<BakedQuad>> l = List.of(new ArrayList<>(), new ArrayList<>(), new ArrayList<>(), new ArrayList<>());
            for (int o = this.debut + de * FACE, fin = o + nombre * FACE; o < fin; o += FACE) {
                l.get(this.b.get(o) & 3).add(this.face(o, image, quarts));
            }
            return l.stream().map(List::copyOf).<List<BakedQuad>>toArray(List[]::new);
        }

        private BakedQuad face(int o, TextureAtlasSprite image, int quarts) {
            boolean plein = (this.b.get(o) & PLEIN_JOUR) != 0;
            int nx = this.b.get(o + 1), ny = this.b.get(o + 2), nz = this.b.get(o + 3);
            for (int q = 0; q < quarts; q++) {
                int t = nx;
                nx = -nz;
                nz = t;
            }
            float u0 = image.getU0(), u1 = image.getU1() - u0, v0 = image.getV0(), v1 = image.getV1() - v0;
            int[] v = new int[32];   // par sommet : place, couleur, image, lumière écrite, normale
            for (int k = 0; k < 4; k++) {
                int p = o + 4 + k * 15, s = k * 8;
                float x = this.b.getShort(p) / 2048F, y = this.b.getShort(p + 2) / 2048F, z = this.b.getShort(p + 4) / 2048F;
                for (int q = 0; q < quarts; q++) {
                    float t = x;
                    x = 1 - z;
                    z = t;
                }
                v[s] = Float.floatToRawIntBits(x);
                v[s + 1] = Float.floatToRawIntBits(y);
                v[s + 2] = Float.floatToRawIntBits(z);
                v[s + 3] = 0xFF000000 | (this.b.get(p + 12) & 255) << 16 | (this.b.get(p + 11) & 255) << 8 | this.b.get(p + 10) & 255;
                v[s + 4] = Float.floatToRawIntBits(u0 + u1 * ((this.b.getShort(p + 6) & 0xFFFF) / 65535F));
                v[s + 5] = Float.floatToRawIntBits(v0 + v1 * ((this.b.getShort(p + 8) & 0xFFFF) / 65535F));
                // lampes en bas, ciel en haut, au 1/16 de niveau ; le jeu garde la plus forte avec celle du lieu
                v[s + 6] = plein ? 0xF000F0 : this.b.get(p + 14) & 255 | (this.b.get(p + 13) & 255) << 16;
                v[s + 7] = nx & 255 | (ny & 255) << 8 | (nz & 255) << 16;
            }
            return new BakedQuad(v, -1, Direction.getNearest(nx, ny, nz), image, false, false);
        }
    }

    /** Une case d'une pièce : ses faces naissent au premier usage, et servent à toutes ses copies (les pans de grillage). */
    private static final class Morceau {
        final BlockPos dans;
        final int[] nombres;
        final int contenu;
        private final Donnees donnees;
        private final int debut;
        /** [quarts x 3 + version] -> par genre. */
        private final List<BakedQuad>[][] faites;

        @SuppressWarnings("unchecked")
        Morceau(Donnees d, BlockPos dans, int debut, int pres, int loin, int horizon) {
            this.donnees = d;
            this.dans = dans;
            this.debut = debut;
            this.nombres = new int[] {pres, loin, horizon};
            this.contenu = (pres > 0 ? 1 : 0) | (loin > 0 ? 2 : 0) | (horizon > 0 ? 4 : 0);
            this.faites = new List[4 * VERSIONS][];
        }

        List<BakedQuad>[] faces(int version, int quarts) {
            int k = quarts * VERSIONS + version;
            List<BakedQuad>[] l = this.faites[k];
            if (l == null) {   // deux fils en même temps : deux fois le même résultat, sans conséquence
                this.faites[k] = l = this.donnees.faces(this.debut + (version > 0 ? this.nombres[0] : 0) + (version > 1 ? this.nombres[1] : 0),
                    this.nombres[version], quarts);
            }
            return l;
        }
    }

    // ------------------------------------------------------------------------------------------ bâtiments

    private record Part(Morceau morceau, int quarts) {
    }

    /** Ce qui change de version d'un coup dans une case : même {@code pied} ; {@code dedans} : seulement quand l'intérieur se dessine. */
    private record Groupe(BlockPos pied, boolean dedans, List<Part> parts) {
        int contenu() {
            int c = 0;
            for (Part p : this.parts) {
                c |= p.morceau.contenu;
            }
            return c;
        }
    }

    /** Faces toutes prêtes d'une case, par passe. */
    private record Choix(ChunkRenderTypeSet passes, List<BakedQuad>[] faces) {
    }

    /** Une case d'un bâtiment : ce qui ne bouge pas, et ce que montre chaque état de sa porte ou de sa fenêtre. */
    private static final class Cellule {
        private final List<Groupe> fixes = new ArrayList<>();
        private final List<List<Groupe>> etats = new ArrayList<>();
        /** Quarts de tour, état, versions de chaque groupe -> faces. Quelques entrées au plus. */
        private final Map<Integer, ModelData> faits = new ConcurrentHashMap<>();

        private static void ajouter(List<Groupe> l, BlockPos pied, boolean dedans, Part p) {
            for (Groupe g : l) {
                if (g.pied.equals(pied) && g.dedans == dedans) {
                    g.parts.add(p);
                    return;
                }
            }
            l.add(new Groupe(pied, dedans, new ArrayList<>(List.of(p))));
        }

        ModelData donnees(BlockPos pos, BatimentsClient.Pose pose, int etat) {
            if (etat > 0 && !pose.vue().pret) {
                etat = 0;   // le dedans n'est pas encore à l'écran : la porte ou le store paraît clos un instant de plus
            }
            boolean interieur = pose.vue().dessine;
            List<Groupe> bouge = etat >= 0 && etat < this.etats.size() ? this.etats.get(etat) : List.of();
            int cle = pose.quarts() | (etat + 1) << 2, decale = 5, n = this.fixes.size();
            for (int i = 0; i < n + bouge.size(); i++, decale += VERSIONS) {
                Groupe g = i < n ? this.fixes.get(i) : bouge.get(i - n);
                if (!g.dedans || interieur) {
                    cle |= Legers.versionsEn(pos, pose.monde(g.pied), g.contenu()) << decale;
                }
            }
            ModelData d = this.faits.get(cle);
            if (d == null) {
                this.faits.put(cle, d = this.faire(cle >> 5, pose.quarts(), bouge));
            }
            return d;
        }

        @SuppressWarnings("unchecked")
        private ModelData faire(int versions, int quarts, List<Groupe> bouge) {
            List<BakedQuad>[] l = new List[PASSES.length];
            for (int i = 0; i < l.length; i++) {
                l[i] = new ArrayList<>();
            }
            List<Groupe> tous = new ArrayList<>(this.fixes);
            tous.addAll(bouge);
            for (Groupe g : tous) {
                for (int v = 0; v < VERSIONS; v++) {
                    for (int k = 0; (versions >> v & 1) != 0 && k < g.parts.size(); k++) {
                        Part p = g.parts.get(k);
                        List<BakedQuad>[] f = p.morceau.faces(v, p.quarts + quarts & 3);
                        for (int i = 0; i < l.length; i++) {
                            l[i].addAll(f[i]);
                        }
                    }
                }
                versions >>= VERSIONS;
            }
            List<RenderType> passes = new ArrayList<>();
            for (int i = 0; i < l.length; i++) {
                if (!l[i].isEmpty()) {
                    passes.add(PASSES[i]);
                }
                l[i] = List.copyOf(l[i]);
            }
            return passes.isEmpty() ? ModelData.EMPTY : ModelData.builder().with(CHOIX, new Choix(ChunkRenderTypeSet.of(passes), l)).build();
        }
    }

    /** Une porte ou une fenêtre : une de ses cases, et les coins de ce qu'elle occupe, ouverte ou fermée. */
    record Ouvrant(BlockPos une, BlockPos min, BlockPos max) {
    }

    /** Un bâtiment entier, dans son repère. Jamais modifié après sa lecture. */
    static final class Dessin {
        private final Long2ObjectOpenHashMap<Cellule> cases = new Long2ObjectOpenHashMap<>();
        /** Coins de ce qu'il occupe ; coins de son intérieur (null : aucun, une clôture) ; ce qui commande ses versions. */
        final BlockPos min, max;
        @Nullable
        final BlockPos coin, fond, pied;
        /** Chaque pièce de l'intérieur, deux coins à la suite : le garage attenant, sous le même toit ou pas, en est une. */
        private final List<BlockPos> pieces = new ArrayList<>();
        /** Ce qui peut laisser voir l'intérieur. */
        final List<Ouvrant> ouvrants = new ArrayList<>();

        private Dessin(Donnees d, JsonObject o) {
            BlockPos commun = this.pied = o.get("pied").isJsonNull() ? null : pos(o.getAsJsonArray("pied"), 0);
            boolean clos = !o.get("interieur").isJsonNull();
            JsonArray coins = clos ? o.getAsJsonArray("interieur") : new JsonArray();
            BlockPos u = null, v = null;
            for (int i = 0; i < coins.size(); i += 6) {
                BlockPos c = pos(coins, i), f = pos(coins, i + 3);
                this.pieces.add(c);
                this.pieces.add(f);
                u = u == null ? c : min(u, c);
                v = v == null ? f : max(v, f);
            }
            this.coin = u;
            this.fond = v;
            for (JsonElement p : o.getAsJsonArray("poses")) {
                this.poser(d, p.getAsJsonArray(), commun, false, -1);
            }
            for (JsonElement p : o.getAsJsonArray("dedans")) {
                this.poser(d, p.getAsJsonArray(), commun, true, -1);
            }
            for (JsonElement x : o.getAsJsonArray("ouvrants")) {
                JsonArray etats = x.getAsJsonArray();
                Ouvrant tout = null;
                for (int e = 0; e < etats.size(); e++) {
                    for (JsonElement p : etats.get(e).getAsJsonArray()) {
                        Ouvrant c = this.poser(d, p.getAsJsonArray(), commun, false, e);
                        tout = tout == null ? c : new Ouvrant(tout.une, min(tout.min, c.min), max(tout.max, c.max));
                    }
                }
                if (clos && tout != null) {
                    this.ouvrants.add(tout);
                }
            }
            BlockPos a = null, b = null;
            for (long k : this.cases.keySet()) {
                BlockPos c = BlockPos.of(k);
                a = a == null ? c : min(a, c);
                b = b == null ? c : max(b, c);
            }
            this.min = a;
            this.max = b;
        }

        private static BlockPos min(BlockPos a, BlockPos b) {
            return new BlockPos(Math.min(a.getX(), b.getX()), Math.min(a.getY(), b.getY()), Math.min(a.getZ(), b.getZ()));
        }

        private static BlockPos max(BlockPos a, BlockPos b) {
            return new BlockPos(Math.max(a.getX(), b.getX()), Math.max(a.getY(), b.getY()), Math.max(a.getZ(), b.getZ()));
        }

        private static BlockPos pos(JsonArray a, int i) {
            return new BlockPos(a.get(i).getAsInt(), a.get(i + 1).getAsInt(), a.get(i + 2).getAsInt());
        }

        /** Une pièce [nom, x, y, z, quarts], toujours là ou dans un seul état ; sans {@code pied} commun, elle suit sa première case. Rend la place qu'elle prend. */
        private Ouvrant poser(Donnees d, JsonArray p, @Nullable BlockPos pied, boolean dedans, int etat) {
            BlockPos ou = pos(p, 1);
            int quarts = p.get(4).getAsInt();
            List<Morceau> piece = d.pieces.get(p.get(0).getAsString());
            if (piece == null) {
                throw new IllegalArgumentException("pièce inconnue : " + p.get(0));
            }
            BlockPos a = null, b = null;
            for (Morceau m : piece) {
                BlockPos une = ou.offset(tourner(m.dans, quarts));
                Cellule c = this.cases.computeIfAbsent(une.asLong(), k -> new Cellule());
                while (c.etats.size() <= etat) {
                    c.etats.add(new ArrayList<>());
                }
                Cellule.ajouter(etat < 0 ? c.fixes : c.etats.get(etat), pied == null ? ou : pied, dedans, new Part(m, quarts));
                a = a == null ? une : min(a, une);
                b = b == null ? une : max(b, une);
            }
            BlockPos c = piece.isEmpty() ? ou : ou.offset(tourner(piece.get(0).dans, quarts));
            return new Ouvrant(c, a == null ? ou : a, b == null ? ou : b);
        }

        boolean dedans(BlockPos c) {
            for (int i = 0; i < this.pieces.size(); i += 2) {
                BlockPos a = this.pieces.get(i), b = this.pieces.get(i + 1);
                if (c.getX() >= a.getX() && c.getY() >= a.getY() && c.getZ() >= a.getZ() && c.getX() <= b.getX() && c.getY() <= b.getY() && c.getZ() <= b.getZ()) {
                    return true;
                }
            }
            return false;
        }

        boolean contient(BlockPos local) {
            return this.cases.containsKey(local.asLong());
        }

        @Nullable
        private Cellule en(BlockPos local) {
            return this.cases.get(local.asLong());
        }
    }

    // ------------------------------------------------------------------------------------------ modèle

    /** Meuble posé : pas dessiné tant que l'intérieur de son bâtiment ne peut pas se voir, ni de loin. */
    private static final class Meuble extends net.minecraftforge.client.model.BakedModelWrapper<BakedModel> {
        private static final ModelProperty<Boolean> CACHE = new ModelProperty<>();
        private static final ModelData CACHEE = ModelData.builder().with(CACHE, true).build();

        Meuble(BakedModel entier) {
            super(entier);
        }

        @Override
        public ModelData getModelData(BlockAndTintGetter l, BlockPos pos, BlockState s, ModelData d) {
            BatimentsClient.Pose p = BatimentsClient.autour(pos);
            if (p != null && (!p.vue().dessine || (Legers.versionsEn(pos, p.monde(p.dessin().pied), 1) & 1) == 0)) {
                return CACHEE;
            }
            return super.getModelData(l, pos, s, d);
        }

        @Override
        public List<BakedQuad> getQuads(@Nullable BlockState s, @Nullable Direction cote, RandomSource r, ModelData d, @Nullable RenderType passe) {
            return d.has(CACHE) ? List.of() : super.getQuads(s, cote, r, d, passe);
        }

        @Override
        public ChunkRenderTypeSet getRenderTypes(BlockState s, RandomSource r, ModelData d) {
            return d.has(CACHE) ? ChunkRenderTypeSet.none() : super.getRenderTypes(s, r, d);
        }
    }

    /** Le même pour tous les blocs des bâtiments en 3D. L'ombre est dans les couleurs : pas d'ombre de coin en plus. */
    private record Modele(BakedModel vide) implements IDynamicBakedModel {
        private static int etat(BlockState s) {
            return s.getBlock() instanceof FenetreBlock ? s.getValue(FenetreBlock.ETAT).ordinal()
                : s.getBlock() instanceof PortailBlock ? s.getValue(PortailBlock.OUVERT) ? 1 : 0 : -1;
        }

        @Override
        public ModelData getModelData(BlockAndTintGetter l, BlockPos pos, BlockState s, ModelData d) {
            BatimentsClient.Pose p = BatimentsClient.en(pos);
            Cellule c = p == null ? null : p.dessin().en(p.local(pos));
            return c == null ? ModelData.EMPTY : c.donnees(pos, p, etat(s));
        }

        @Override
        public List<BakedQuad> getQuads(@Nullable BlockState s, @Nullable Direction cote, RandomSource r, ModelData d, @Nullable RenderType passe) {
            Choix c = cote == null ? d.get(CHOIX) : null;
            if (c == null) {
                return List.of();
            }
            for (int i = 0; i < PASSES.length; i++) {
                if (PASSES[i] == passe) {
                    return c.faces[i];
                }
            }
            return List.of();
        }

        @Override
        public ChunkRenderTypeSet getRenderTypes(BlockState s, RandomSource r, ModelData d) {
            Choix c = d.get(CHOIX);
            return c == null ? ChunkRenderTypeSet.none() : c.passes;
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
            return this.vide.getParticleIcon(ModelData.EMPTY);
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
