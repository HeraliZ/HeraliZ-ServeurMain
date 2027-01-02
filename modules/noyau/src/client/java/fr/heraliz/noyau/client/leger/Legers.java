package fr.heraliz.noyau.client.leger;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.math.Transformation;
import fr.heraliz.noyau.HeralizNoyau;
import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Queue;
import java.util.TreeMap;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Supplier;
import java.util.stream.Collectors;
import net.minecraft.client.Minecraft;
import net.minecraft.client.color.block.BlockColors;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.BlockModelShaper;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.block.model.MultiVariant;
import net.minecraft.client.renderer.block.model.Variant;
import net.minecraft.client.renderer.texture.MissingTextureAtlasSprite;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelBakery;
import net.minecraft.client.resources.model.WeightedBakedModel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.PackType;
import net.minecraft.util.RandomSource;
import net.minecraft.util.random.WeightedEntry;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.client.event.ModelEvent;
import net.minecraftforge.client.event.TextureStitchEvent;
import net.minecraftforge.client.model.data.ModelData;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.fml.event.config.ModConfigEvent;
import org.joml.Matrix4f;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL12;

/**
 * Versions légères des objets et des arbres vus de loin (24/12, « que ça lag absolument pas »). Deux sortes :
 * <ul>
 * <li>livrée par l'atelier : à côté d'un modèle {@code nom.json}, {@code nom_loin.json} et, si on veut, {@code nom_horizon.json}. Rien à déclarer : les
 * rotations et les tirages au hasard de l'état de bloc s'appliquent aussi à elles ;</li>
 * <li>calculée ici ({@link Cartes}) pour les meubles ({@link #MEUBLES}), les autres décors à beaucoup de faces ({@link #LOURD}) et ce que donne un
 * autre module ({@link #envelopper}, {@link #calculee}) : conteneurs de loot. Calcul en fond, juste après le chargement ; ses photos vont dans une place
 * réservée de la grande texture ({@link #PLACE}).</li>
 * </ul>
 * Qui est dessiné de près, de loin ou pas du tout : {@link Morceaux}. Un modèle qui pose problème garde sa version entière, sans rien arrêter.
 */
public final class Legers {
    private Legers() {}

    /** Mods dont les modèles peuvent avoir une version « _loin ». */
    private static final List<String> MODS = List.of("heraliz_decors", "heralisz_utils", "heraliz_loot");
    /** Blocs dont la version légère se calcule toute seule (noms de classe : le noyau ne dépend d'aucun autre module). */
    private static final List<String> MEUBLES = List.of("fr.heraliz.decors.bloc.Meuble", "fr.heraliz.decors.bloc.MeubleRue");
    /** Décors, hors conteneurs (module loot) : les autres blocs reçoivent la leur à partir de ce nombre de faces (wagonnets, lampes, balustrades). */
    private static final List<String> DECORS = List.of("heraliz_decors", "heralisz_utils");
    private static final int LOURD = 40;
    /**
     * Arbres modelés, en plusieurs cases : {@code Arbre.pied(état, position)} dit où est le pied. Sous ce dossier, une version absente veut dire « rien
     * à dessiner à cette distance ».
     */
    private static final String ARBRE = "fr.heraliz.decors.bloc.Arbre", DOSSIER_ARBRES = "block/arbre/";
    private static volatile MethodHandle pied;

    /** Image vide réservée aux photos dans la grande texture des blocs. */
    private static final ResourceLocation PLACE = HeralizNoyau.id("block/photos");
    /** Photos envoyées à la carte graphique au plus par tick. */
    private static final int PAR_TICK = 160;

    /**
     * Pourquoi un modèle à beaucoup de faces reste entier à toute distance. Compté et écrit dans le journal après chaque chargement : le 24/12, tous les
     * meubles OBJ l'étaient sans un mot.
     */
    private enum Refus {
        TEINTE("colorés par le lieu"), VARIANTES("à variantes au hasard"), PARTIES("en plusieurs parties"), SIMPLE("sans rien à y gagner"), TROUE("on verrait à travers"), ERREUR("en erreur"), PLACE("faute de place");

        final String dit;

        Refus(String dit) {
            this.dit = dit;
        }
    }

    /** Un modèle qui attend sa version légère : toutes ses orientations partagent les mêmes photos. */
    private static final class Demande {
        final Object cle;
        final Supplier<List<BakedQuad>> faces;
        final Famille famille;
        final Matrix4f inverse;
        final List<ModeleLeger> modeles = new ArrayList<>();
        final List<Matrix4f> tours = new ArrayList<>();
        final List<BakedModel> entiers = new ArrayList<>();
        /** Nombre de faces du modèle entier. */
        int nombre;
        Cartes.Version version;
        Map<Cartes.Face, BakedQuad> origines;
        /** Pourquoi il n'en aura pas (null : il en a une). */
        Refus refus;
        /** Teintes que son bloc reçoit vraiment (un bit chacune, {@link #couleurs}), pour lui retirer les fausses ; en avait-il une ? */
        final int couleurs;
        boolean fausseTeinte;

        Demande(Object cle, Supplier<List<BakedQuad>> faces, Famille famille, Matrix4f premier, int couleurs) {
            this.cle = cle;
            this.faces = faces;
            this.famille = famille;
            this.couleurs = couleurs;
            inverse = new Matrix4f(premier).invert();
        }
    }

    /** Travail du dernier chargement des ressources. */
    private static final class Lot {
        final Map<Object, Demande> demandes = new HashMap<>();
        final Queue<Demande> finies = new ConcurrentLinkedQueue<>();
        final AtomicInteger reste = new AtomicInteger();
        final long debut = System.nanoTime();
        volatile TextureAtlasSprite place;
        Cartes.Place rangement;
        int mips, faits, entieres, legeres, photos;
        boolean dit;
        /** Modèles gardés entiers, par raison : leur nom et leur nombre de faces. */
        final Map<Refus, Map<String, Integer>> refus = new EnumMap<>(Refus.class);

        void refuser(Refus r, String nom, int faces) {
            synchronized (refus) {
                refus.computeIfAbsent(r, k -> new TreeMap<>()).put(nom, faces);
            }
        }

        /** « 12 colorés par le lieu (lierre 96, mousse 72…) », les plus lourds d'abord ; vide si tout a sa version légère. */
        String refus(Refus... voulus) {
            StringBuilder t = new StringBuilder();
            synchronized (refus) {
                for (Refus r : voulus) {
                    Map<String, Integer> m = refus.get(r);
                    if (m == null) continue;
                    t.append(t.isEmpty() ? "" : " ; ").append(m.size()).append(' ').append(r.dit).append(m.entrySet().stream()
                            .sorted((a, b) -> b.getValue() - a.getValue()).limit(5).map(e -> e.getKey() + ' ' + e.getValue())
                            .collect(Collectors.joining(", ", " (", m.size() > 5 ? "…)" : ")")));
                }
            }
            return t.toString();
        }
    }

    private static volatile Lot lot = new Lot();

    /** Branchements (constructeur du mod, côté joueur). */
    public static void brancher(IEventBus bus) {
        bus.addListener(Legers::modeles);
        bus.addListener(Legers::remplacer);
        bus.addListener(Legers::texture);
        // « actif = false » du fichier de réglages : tout en entier, dès l'entrée en jeu ou à chaud
        bus.addListener((ModConfigEvent e) -> {
            if (e.getConfig().getSpec() == ReglagesLegers.SPEC && Morceaux.entiers == ReglagesLegers.actif()) Morceaux.imposer(!ReglagesLegers.actif(), false, List.of());
        });
        MinecraftForge.EVENT_BUS.addListener((TickEvent.ClientTickEvent e) -> {
            if (e.phase != TickEvent.Phase.END) return;
            recevoir();
            Morceaux.tick();
        });
        if (Temoin.ACTIF) {
            MinecraftForge.EVENT_BUS.addListener((TickEvent.RenderTickEvent e) -> {
                if (e.phase == TickEvent.Phase.END && Minecraft.getInstance().level != null) Temoin.image();
            });
        }
        MinecraftForge.EVENT_BUS.addListener(CommandeLegers::enregistrer);
    }

    // ------------------------------------------------------------------------------------------ versions livrées
    private static void modeles(ModelEvent.RegisterAdditional e) {
        lot = new Lot();
        for (String mod : MODS) {
            Minecraft.getInstance().getResourceManager().listPacks().forEach(p -> p.listResources(PackType.CLIENT_RESOURCES, mod, "models/block", (rl, flux) -> {
                String c = rl.getPath();
                if (c.endsWith("_loin.json") || c.endsWith("_horizon.json")) {
                    e.register(new ResourceLocation(mod, c.substring("models/".length(), c.length() - ".json".length())));
                }
            }));
        }
    }

    private static void remplacer(ModelEvent.ModifyBakingResult e) {
        Map<ResourceLocation, BakedModel> m = e.getModels();
        BakedModel manquant = m.get(ModelBakery.MISSING_MODEL_LOCATION);
        Map<BakedModel, BakedModel> faits = new IdentityHashMap<>();
        int livres = 0, calcules = 0;
        Class<?> arbre = arbre();
        for (Block b : BuiltInRegistries.BLOCK) {
            String mod = BuiltInRegistries.BLOCK.getKey(b).getNamespace();
            if (!MODS.contains(mod)) continue;
            boolean meuble = MEUBLES.contains(b.getClass().getName()), enArbre = arbre != null && arbre.isInstance(b);
            for (BlockState s : b.getStateDefinition().getPossibleStates()) {
                if (s.getRenderShape() != RenderShape.MODEL) continue;
                ResourceLocation cle = BlockModelShaper.stateToModelLocation(s);
                BakedModel entier = m.get(cle);
                if (entier == null || entier == manquant || entier instanceof ModeleLeger) continue;
                try {
                    BakedModel neuf = faits.get(entier);
                    if (neuf == null) {
                        List<Variant> v = e.getModelBakery().getModel(cle) instanceof MultiVariant mv ? mv.getVariants() : List.of();
                        BakedModel loin = livree(m, manquant, v, s, "_loin"), horizon = livree(m, manquant, v, s, "_horizon");
                        if (!v.isEmpty() && v.stream().allMatch(x -> x.getModelLocation().getPath().startsWith(DOSSIER_ARBRES))) {
                            if (loin == null) loin = ModeleFige.vide(entier);
                            if (horizon == null) horizon = ModeleFige.vide(entier);
                        }
                        if (loin != null || horizon != null) {
                            neuf = new ModeleLeger(entier, Famille.ARBRES, enArbre, loin, horizon, false);
                            livres++;
                        } else {
                            // en plusieurs parties : compté une fois par bloc, dans son état de base
                            int faces = !DECORS.contains(mod) || v.isEmpty() && s != b.defaultBlockState() ? 0 : toutes(entier, s).size();
                            neuf = v.size() == 1 && (meuble || faces >= LOURD) ? calculee(e, cle, entier) : entier;
                            if (neuf != entier) calcules++;
                            else if (faces >= LOURD) lot.refuser(v.isEmpty() ? Refus.PARTIES : Refus.VARIANTES, BuiltInRegistries.BLOCK.getKey(b).getPath(), faces);
                        }
                        faits.put(entier, neuf);
                    }
                    if (neuf != entier) m.put(cle, neuf);
                } catch (RuntimeException ex) {
                    HeralizNoyau.LOG.warn("Version légère impossible pour {} : modèle entier à toute distance", cle, ex);
                    faits.put(entier, entier);
                }
            }
        }
        Plantes.remplacer(m);
        SolLointain.remplacer(m);
        HeralizNoyau.LOG.info("Versions légères : {} modèles livrés avec la leur, {} à calculer", livres, calcules);
    }

    /** Classe des arbres modelés (module monde), ou null ; retient sa méthode « pied ». */
    private static Class<?> arbre() {
        try {
            Class<?> c = Class.forName(ARBRE);
            pied = MethodHandles.publicLookup().findStatic(c, "pied", MethodType.methodType(BlockPos.class, BlockState.class, BlockPos.class));
            return c;
        } catch (ClassNotFoundException ex) {
            return null;
        } catch (ReflectiveOperationException | LinkageError ex) {
            HeralizNoyau.LOG.warn("Arbres : {}.pied introuvable, chaque morceau d'arbre changera de version de son côté", ARBRE, ex);
            return null;
        }
    }

    /** Place du pied de l'arbre dont pos est une case (fils de construction du terrain). */
    static BlockPos pied(BlockState s, BlockPos pos) {
        try {
            return (BlockPos) pied.invokeExact(s, pos);
        } catch (Throwable ex) {
            return pos;
        }
    }

    /** Version « _loin » ou « _horizon » d'un état de bloc, tournée et tirée au hasard comme lui ; null s'il n'en a pas. */
    private static BakedModel livree(Map<ResourceLocation, BakedModel> m, BakedModel manquant, List<Variant> variantes, BlockState s, String suffixe) {
        BakedModel une = null;
        for (Variant v : variantes) {
            BakedModel b = m.get(v.getModelLocation().withSuffix(suffixe));
            if (b != null && b != manquant) une = b;
        }
        if (une == null) return null;
        List<WeightedEntry.Wrapper<BakedModel>> l = new ArrayList<>();
        for (Variant v : variantes) {
            BakedModel b = m.get(v.getModelLocation().withSuffix(suffixe));
            // une variante sans la sienne prend celle d'une autre
            l.add(WeightedEntry.wrap(ModeleFige.copie(b == null || b == manquant ? une : b, s, matrice(v.getRotation())), v.getWeight()));
        }
        return l.size() == 1 ? l.get(0).getData() : new WeightedBakedModel(l);
    }

    /** Rotation d'un état de bloc, ou null s'il n'est pas tourné. */
    private static Matrix4f matrice(Transformation t) {
        return t.isIdentity() ? null : new Matrix4f(t.getMatrix());
    }

    /**
     * Pour un autre module qui fabrique lui-même les modèles de ses arbres (décors : tout dans un seul fichier) : une case d'arbre avec ses versions de loin et
     * d'horizon (null : rien à dessiner à cette distance). À appeler pendant {@link ModelEvent.ModifyBakingResult}, avant ou après {@link #remplacer}.
     */
    public static BakedModel versions(BakedModel entier, BakedModel loin, BakedModel horizon) {
        if (pied == null) arbre();
        return new ModeleLeger(entier, Famille.ARBRES, pied != null, loin == null ? ModeleFige.vide(entier) : loin, horizon == null ? ModeleFige.vide(entier) : horizon, false);
    }

    /**
     * Pour un modèle dont les faces dépendent de sa place dans la carte (bâtiments des clans : un seul bloc pour tous) : versions à dessiner en {@code pos}, un bit
     * chacune (1 entière, 2 de loin, 4 d'horizon ; deux pendant un changement). Tout ce qui partage le même {@code pied} change ensemble, comme un arbre, aux
     * distances des arbres. {@code contenu} : les versions où cette case a des faces. À demander dans {@code getModelData} (fils de construction), jamais ailleurs.
     */
    public static int versionsEn(BlockPos pos, BlockPos pied, int contenu) {
        return contenu == 0 ? 0 : Morceaux.versions(pos, pied, contenu) & contenu;
    }

    // ------------------------------------------------------------------------------------------ versions calculées
    /**
     * Le modèle {@code entier} avec une version légère, calculée en fond une fois la grande texture prête. À appeler pendant
     * {@link ModelEvent.ModifyBakingResult}, dans un mod chargé après le noyau. {@code cle} : la même pour toutes les orientations d'un modèle, qui
     * partagent leurs photos ; {@code tour} : son orientation ; {@code faces} : ses faces, telles que dessinées (lues une seule fois, sur un fil de fond).
     */
    public static BakedModel envelopper(Object cle, BakedModel entier, Transformation tour, Supplier<List<BakedQuad>> faces, Famille famille) {
        return envelopper(cle, entier, tour, faces, famille, -1);
    }

    private static BakedModel envelopper(Object cle, BakedModel entier, Transformation tour, Supplier<List<BakedQuad>> faces, Famille famille, int couleurs) {
        ModeleLeger m = new ModeleLeger(entier, famille, false, null, null, true);
        Matrix4f t = new Matrix4f(tour.getMatrix());
        Lot l = lot;
        synchronized (l) {
            Demande d = l.demandes.computeIfAbsent(cle, k -> new Demande(k, faces, famille, t, couleurs));
            d.modeles.add(m);
            d.entiers.add(entier);
            d.tours.add(t.mul(d.inverse, new Matrix4f()));
        }
        return m;
    }

    /** Pour un autre module : ce modèle d'état de bloc avec sa version légère calculée ; tel quel s'il en a déjà une ou s'il est tiré au hasard. */
    public static BakedModel calculee(ModelEvent.ModifyBakingResult e, ResourceLocation cle, BakedModel entier) {
        if (entier instanceof ModeleLeger || !(e.getModelBakery().getModel(cle) instanceof MultiVariant m) || m.getVariants().size() != 1) return entier;
        Variant v = m.getVariants().get(0);
        return envelopper(v.getModelLocation(), entier, v.getRotation(), () -> toutes(entier), Famille.DECOR, couleurs(cle));
    }

    /**
     * Teintes que le bloc de cet état reçoit vraiment (herbe, feuillage, arbres), un bit chacune ; au moindre doute, il la reçoit. Demandé pendant le chargement,
     * jamais sur un fil de fond : à la connexion au serveur, Forge vide puis remplit les registres, et un bloc y est introuvable un instant.
     */
    private static int couleurs(ResourceLocation etat) {
        BlockState s = BuiltInRegistries.BLOCK.get(new ResourceLocation(etat.getNamespace(), etat.getPath())).defaultBlockState();
        BlockColors c = Minecraft.getInstance().getBlockColors();
        int r = -1 << 8;                                       // au-delà de huit teintes : dans le doute, vraies
        for (int t = 0; t < 8; t++) {
            try {
                if (c.getColor(s, null, null, t) != -1 || c.getColor(s, null, BlockPos.ZERO, t) != -1) r |= 1 << t;
            } catch (RuntimeException ex) {
                r |= 1 << t;
            }
        }
        return r;
    }

    /**
     * Retire à ces faces leur marque de teinte si leur bloc ne reçoit pas cette couleur ; vrai s'il y en avait. Le chargeur OBJ de Forge met la teinte 0 à toute
     * matière qui ne dit rien : sans ce tri, aucun meuble OBJ n'aurait de version légère.
     */
    private static boolean sansTeinte(List<BakedQuad> l, int couleurs) {
        boolean une = false;
        for (int i = 0; i < l.size(); i++) {
            BakedQuad q = l.get(i);
            if (!q.isTinted() || (couleurs >> Math.min(31, q.getTintIndex()) & 1) != 0) continue;
            l.set(i, new BakedQuad(q.getVertices(), -1, q.getDirection(), q.getSprite(), q.isShade(), q.hasAmbientOcclusion()));
            une = true;
        }
        return une;
    }

    /** Toutes les faces d'un modèle, passes et côtés réunis. */
    public static List<BakedQuad> toutes(BakedModel m) {
        return toutes(m, null);
    }

    /** Pareil dans cet état de bloc (un modèle en plusieurs parties est vide sans lui). */
    private static List<BakedQuad> toutes(BakedModel m, BlockState s) {
        RandomSource r = RandomSource.create(42);
        List<BakedQuad> l = new ArrayList<>(m.getQuads(s, null, r, ModelData.EMPTY, null));
        for (Direction d : Direction.values()) l.addAll(m.getQuads(s, d, r, ModelData.EMPTY, null));
        return l;
    }

    private static void calculer(Lot l, Demande d) {
        try {
            List<BakedQuad> faces = d.faces.get();
            d.fausseTeinte = sansTeinte(faces, d.couleurs);
            calculer(d, faces);
        } catch (RuntimeException | LinkageError ex) {
            d.version = null;
            d.refus = Refus.ERREUR;
            HeralizNoyau.LOG.warn("Version légère impossible pour {} : modèle entier à toute distance", d.cle, ex);
        }
        l.finies.add(d);
    }

    private static void calculer(Demande d, List<BakedQuad> quads) {
        Map<TextureAtlasSprite, Cartes.Image> images = new IdentityHashMap<>();
        Map<Cartes.Face, BakedQuad> origines = new IdentityHashMap<>();
        List<Cartes.Face> faces = new ArrayList<>(quads.size());
        d.nombre = quads.size();
        for (BakedQuad q : quads) {
            if (q.isTinted()) {                                // couleur donnée par le lieu (herbe, feuillage) : une photo ne la suivrait pas
                d.refus = Refus.TEINTE;
                return;
            }
            Cartes.Face f = face(q, images);
            faces.add(f);
            origines.put(f, q);
        }
        d.version = Cartes.calculer(faces, d.famille.finesse);
        if (d.version.cartes().isEmpty()) d.refus = d.version.troue() ? Refus.TROUE : Refus.SIMPLE;
        d.origines = origines;
    }

    private static Cartes.Face face(BakedQuad q, Map<TextureAtlasSprite, Cartes.Image> images) {
        TextureAtlasSprite s = q.getSprite();
        Cartes.Face f = new Cartes.Face();
        f.image = images.computeIfAbsent(s, Sprite::new);
        f.cote = q.getDirection().get3DDataValue();
        f.ombre = q.isShade();
        int[] v = q.getVertices();
        int pas = v.length / 4, l = f.image.largeur(), h = f.image.hauteur();
        for (int k = 0; k < 4; k++) {
            int o = k * pas;
            for (int a = 0; a < 3; a++) {
                f.p[k * 3 + a] = Float.intBitsToFloat(v[o + a]);
                f.rvb[k * 3 + a] = (v[o + 3] >> a * 8 & 255) / 255f;
            }
            f.uv[k * 2] = (Float.intBitsToFloat(v[o + 4]) - s.getU0()) / (s.getU1() - s.getU0()) * l;
            f.uv[k * 2 + 1] = (Float.intBitsToFloat(v[o + 5]) - s.getV0()) / (s.getV1() - s.getV0()) * h;
            f.lumineuse |= (v[o + 6] & 0xFFFF) != 0;
        }
        return f;
    }

    /** Image d'un modèle, lue dans la mémoire du jeu (première image si elle est animée). */
    private record Sprite(TextureAtlasSprite s) implements Cartes.Image {
        @Override
        public int largeur() {
            return s.contents().width();
        }

        @Override
        public int hauteur() {
            return s.contents().height();
        }

        @Override
        public int point(int x, int y) {
            int c = s.getPixelRGBA(0, x, y);
            return c & 0xFF00FF00 | (c & 255) << 16 | c >> 16 & 255;
        }
    }

    // ------------------------------------------------------------------------------------------ photos dans la grande texture
    private static void texture(TextureStitchEvent.Post e) {
        if (!e.getAtlas().location().equals(TextureAtlas.LOCATION_BLOCKS)) return;
        TextureAtlasSprite p = e.getAtlas().getSprite(PLACE);
        if (p.contents().name().equals(MissingTextureAtlasSprite.getLocation())) {
            HeralizNoyau.LOG.warn("Versions légères : image {} absente, meubles dessinés en entier à toute distance", PLACE);
            return;
        }
        Lot l = lot;
        l.mips = Math.min(4, GL11.glGetTexParameteri(GL11.GL_TEXTURE_2D, GL12.GL_TEXTURE_MAX_LEVEL));
        l.rangement = new Cartes.Place(p.contents().width(), p.contents().height());
        l.place = p;
        // des fils à part, peu nombreux et peu prioritaires : ceux du jeu restent libres pour son chargement et pour la carte
        AtomicInteger numero = new AtomicInteger();
        ExecutorService fils = Executors.newFixedThreadPool(Math.max(1, Math.min(4, Runtime.getRuntime().availableProcessors() / 2)), r -> {
            Thread t = new Thread(r, "HeraliZ-photos-" + numero.incrementAndGet());
            t.setDaemon(true);
            t.setPriority(Thread.MIN_PRIORITY);
            return t;
        });
        synchronized (l) {
            l.reste.set(l.demandes.size());
            for (Demande d : l.demandes.values()) fils.execute(() -> calculer(l, d));
        }
        fils.shutdown();
    }

    /** Qui fait les faces autour du joueur, et quels modèles n'ont pas de version légère (HeraliZ Capture, jamais livré). */
    public static String detail() {
        String r = lot.refus(Refus.values());
        return CommandeLegers.detail() + (r.isEmpty() ? "" : "gardes entiers : " + r);
    }

    /** Où en est-on autour du joueur, en une ligne (mesures automatiques, lu par HeraliZ Capture). */
    public static String etat() {
        int[] n = Morceaux.compte(), f = CommandeLegers.faces();
        Cartes.Place r = lot.rangement;
        String suspects = lot.refus(Refus.TEINTE, Refus.ERREUR, Refus.PLACE);
        return String.format(java.util.Locale.ROOT, "morceaux entiers %d, legers %d, horizon %d ; %d objets, %d faces au lieu de %d%s%s%s", n[0], n[1], n[2], f[0], f[1], f[2],
                r == null || r.refusees == 0 ? "" : " ; " + r.refusees + " PHOTOS REFUSEES faute de place", Temoin.ACTIF ? Temoin.bilan() : "", suspects.isEmpty() ? "" : " ; ENTIERS A TOUTE DISTANCE, A REGARDER : " + suspects);
    }

    /** Morceaux de carte refaits par ce système depuis le début de la partie (mesures en mouvement, lu par HeraliZ Capture). */
    public static int refaits() {
        return Morceaux.refaits;
    }

    /**
     * Mesures automatiques (HeraliZ Capture, jamais livré) : ces familles ne sont plus dessinées du tout ; « pentes » : le terrain lointain retrouve ses
     * vraies marches ; liste vide : tout revient.
     */
    public static void cacher(List<String> familles) {
        if (!ModList.get().isLoaded("heraliz_capture")) return;
        Map<String, Famille> f = Map.of("meubles", Famille.DECOR, "arbres", Famille.ARBRES, "plantes", Famille.PLANTES);
        Morceaux.imposer(!ReglagesLegers.actif(), familles.contains("pentes"), familles.stream().filter(f::containsKey).map(f::get).toList());
    }

    /** Tout ce qui était demandé est-il arrivé ? */
    static boolean toutArrive() {
        Lot l = lot;
        return l.place != null && l.reste.get() == 0;
    }

    /** Fil d'affichage, à chaque tick : range et envoie les photos prêtes, quelques-unes à la fois. */
    private static void recevoir() {
        Lot l = lot;
        if (l.place == null || l.finies.isEmpty()) {
            if (!l.dit && l.place != null && l.reste.get() == 0 && l.faits > 0) {
                l.dit = true;
                Cartes.Place r = l.rangement;
                long place = (long) l.place.contents().width() * l.place.contents().height();
                HeralizNoyau.LOG.info("Versions légères prêtes : {} modèles, {} faces au lieu de {}, {} photos dans {} % de leur place, {} ms après le chargement",
                        l.faits, l.legeres, l.entieres, l.photos, r.points * 100 / place, (System.nanoTime() - l.debut) / 1_000_000);
                if (r.refusees > 0) {
                    HeralizNoyau.LOG.warn("Place des photos pleine : {} refusées, leurs objets restent dessinés en entier à toute distance (moins d'images par seconde)", r.refusees);
                }
                String normaux = l.refus(Refus.VARIANTES, Refus.PARTIES, Refus.SIMPLE, Refus.TROUE), suspects = l.refus(Refus.TEINTE, Refus.ERREUR, Refus.PLACE);
                if (!normaux.isEmpty()) HeralizNoyau.LOG.info("Modèles dessinés en entier à toute distance (faces) : {}", normaux);
                if (!suspects.isEmpty()) HeralizNoyau.LOG.warn("Modèles dessinés en entier à toute distance (faces), à regarder : {}", suspects);
            }
            return;
        }
        List<Demande> prises = new ArrayList<>();
        List<Cartes.Carte> cartes = new ArrayList<>();
        while (cartes.size() < PAR_TICK) {
            Demande d = l.finies.poll();
            if (d == null) break;
            prises.add(d);
            if (d.version != null) cartes.addAll(d.version.cartes());
        }
        l.rangement.ranger(cartes);
        RenderSystem.bindTexture(Minecraft.getInstance().getModelManager().getAtlas(TextureAtlas.LOCATION_BLOCKS).getId());
        for (Cartes.Carte c : cartes) if (c.x >= 0) envoyer(l, c);
        for (Demande d : prises) {
            livrer(l, d);
            l.reste.decrementAndGet();
        }
    }

    /** La photo et ses réductions, à leur place dans la grande texture. */
    private static void envoyer(Lot l, Cartes.Carte c) {
        int[] image = c.image;
        int w = c.largeur, h = c.hauteur;
        for (int n = 0; n <= l.mips; n++) {
            if (n > 0) {
                image = Cartes.reduire(image, w, h);
                w = Math.max(1, w / 2);
                h = Math.max(1, h / 2);
            }
            try (NativeImage i = new NativeImage(w, h, false)) {
                for (int y = 0; y < h; y++) {
                    for (int x = 0; x < w; x++) {
                        int e = image[y * w + x];
                        i.setPixelRGBA(x, y, e & 0xFF00FF00 | (e & 255) << 16 | e >> 16 & 255);
                    }
                }
                i.upload(n, l.place.getX() + c.x >> n, l.place.getY() + c.y >> n, 0, 0, w, h, l.mips > 0, false);
            }
        }
        c.image = null;
        l.photos++;
    }

    private static void livrer(Lot l, Demande d) {
        Cartes.Version v = d.version;
        boolean photos = v != null && !v.cartes().isEmpty();
        if (photos) for (Cartes.Carte c : v.cartes()) photos &= c.x >= 0;           // plus de place : modèle entier
        for (int i = 0; i < d.modeles.size(); i++) {
            d.modeles.get(i).prete(photos ? assembler(l, d, v, d.tours.get(i), d.entiers.get(i)) : null, v == null ? Cartes.Gabarit.GRAND : v.gabarit(),
                    v == null ? 0 : v.taille(), d.fausseTeinte);
        }
        if (photos) {
            l.faits++;
            l.legeres += v.faces();
            l.entieres += d.nombre;
        } else if (d.refus != Refus.SIMPLE || d.nombre >= LOURD) {
            String nom = String.valueOf(d.cle);
            l.refuser(d.refus == null ? Refus.PLACE : d.refus, nom.substring(nom.lastIndexOf('/') + 1), d.nombre);
        }
        d.version = null;
        d.origines = null;
    }

    @SuppressWarnings("unchecked")
    private static ModeleFige assembler(Lot l, Demande d, Cartes.Version v, Matrix4f tour, BakedModel entier) {
        List<BakedQuad>[] pleines = new List[7], trouees = new List[7];
        pleines[6] = new ArrayList<>();
        trouees[6] = new ArrayList<>();
        boolean droit = tour.equals(new Matrix4f(), 1e-3f);
        for (Cartes.Carte c : v.cartes()) (c.pleine ? pleines : trouees)[6].add(droit ? quad(l, c) : ModeleFige.tourner(quad(l, c), tour));
        for (Cartes.Face f : v.lumieres()) {
            BakedQuad q = decaler(d.origines.get(f), 0.02f);
            trouees[6].add(droit ? q : ModeleFige.tourner(q, tour));
        }
        // vraies faces qui bouchent les trous : un rien en retrait, la photo posée au même endroit passe devant
        for (Cartes.Face f : v.bouchons()) {
            BakedQuad q = decaler(d.origines.get(f), -0.01f);
            trouees[6].add(droit ? q : ModeleFige.tourner(q, tour));
        }
        List<RenderType> passes = new ArrayList<>();
        List<List<BakedQuad>[]> faces = new ArrayList<>();
        if (!pleines[6].isEmpty()) {
            passes.add(RenderType.solid());
            faces.add(pleines);
        }
        if (!trouees[6].isEmpty()) {
            passes.add(RenderType.cutoutMipped());
            faces.add(trouees);
        }
        return new ModeleFige(entier, passes, faces);
    }

    /** Une photo posée sur sa face. */
    private static BakedQuad quad(Lot l, Cartes.Carte c) {
        TextureAtlasSprite p = l.place;
        // un huitième de point de retrait : jamais la photo d'à côté
        float ku = (p.getU1() - p.getU0()) / p.contents().width(), kv = (p.getV1() - p.getV0()) / p.contents().height(), r = 0.13f;
        float u0 = p.getU0() + (c.x + r) * ku, u1 = p.getU0() + (c.x + c.largeur - r) * ku, v0 = p.getV0() + (c.y + r) * kv, v1 = p.getV0() + (c.y + c.hauteur - r) * kv;
        Direction d = Direction.from3DDataValue(c.cote);
        int normale = ModeleFige.normale(d.getStepX(), d.getStepY(), d.getStepZ());
        int[] v = new int[32];
        for (int k = 0; k < 4; k++) {
            int o = k * 8;
            for (int a = 0; a < 3; a++) v[o + a] = Float.floatToRawIntBits(c.p[k * 3 + a]);
            v[o + 3] = -1;
            v[o + 4] = Float.floatToRawIntBits(k < 2 ? u0 : u1);
            v[o + 5] = Float.floatToRawIntBits(k == 1 || k == 2 ? v1 : v0);
            v[o + 7] = normale;
        }
        return new BakedQuad(v, -1, d, p, c.ombre, false);
    }

    /** Face avancée d'un rien (lumineuse : elle passe devant la photo posée au même endroit) ou reculée. */
    private static BakedQuad decaler(BakedQuad q, float r) {
        int[] v = q.getVertices().clone();
        int pas = v.length / 4;
        Direction d = q.getDirection();
        for (int k = 0; k < 4; k++) {
            v[k * pas] = Float.floatToRawIntBits(Float.intBitsToFloat(v[k * pas]) + d.getStepX() * r);
            v[k * pas + 1] = Float.floatToRawIntBits(Float.intBitsToFloat(v[k * pas + 1]) + d.getStepY() * r);
            v[k * pas + 2] = Float.floatToRawIntBits(Float.intBitsToFloat(v[k * pas + 2]) + d.getStepZ() * r);
        }
        return new BakedQuad(v, q.getTintIndex(), d, q.getSprite(), q.isShade(), q.hasAmbientOcclusion());
    }
}
