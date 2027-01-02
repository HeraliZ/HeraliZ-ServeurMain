package fr.heraliz.crac.terrains;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import fr.heraliz.crac.Crac;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderGetter;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.registries.ForgeRegistries;
import org.jetbrains.annotations.Nullable;

/**
 * Un bâtiment dessiné : la structure {@code data/crac/structures/terrains/<nom>.nbt} et sa fiche
 * {@code data/crac/terrains/<nom>.json}, écrites par {@code modules/bases/outils/terrains/exporter.py} ; en modèle 3D, la
 * fiche seule, avec ses « cases » ({@code modeles3d.py}). Positions dans le repère du bâtiment ; {@link Lieu} dit où il va dans le terrain. Immuable, lu une fois puis gardé.
 */
public final class Modele {
    record Bloc(int x, int y, int z, BlockState etat) {
    }

    /** Une place pour un meuble : sa case de devant à gauche (celle qui porte le modèle), vue par celui qui s'en sert. */
    record Place(String id, TypePlace type, BlockPos pos, Direction face, int largeur, int profondeur) {
    }

    record Mural(BlockPos pos, Direction face) {
    }

    /**
     * Une porte : case en bas à gauche, vue de face. {@code portail} n'est rempli que pour une porte posée par le mod, et
     * {@code de} à {@code a} (« rangs ») : où elle se range derrière elle une fois ouverte (0 : nulle part).
     */
    record Porte(BlockPos pos, Direction face, int largeur, int hauteur, int de, int a, @Nullable PortailBlock portail) {
    }

    /** Une fenêtre : case en bas à gauche, vue du dehors ({@code face} : vers le dehors). */
    record Fenetre(String id, BlockPos pos, Direction face, int largeur, int hauteur, FenetreBlock bloc) {
    }

    /** Où poser le bâtiment : coin nord-ouest dans le terrain, et quart de tour. */
    record Lieu(BlockPos origine, Rotation tour) {
    }

    final String nom;
    final int l, h, p;
    /** Dessiné par un modèle 3D chez le joueur ({@code bases3d.json}) : ses blocs ne font que les collisions et la lumière. */
    final boolean modele3d;
    final List<Bloc> blocs = new ArrayList<>();
    final List<Place> places = new ArrayList<>();
    final List<Porte> portes = new ArrayList<>();
    final List<Mural> alarmes = new ArrayList<>();
    final List<Fenetre> fenetres = new ArrayList<>();
    /** « » pour un bâtiment à place unique, « gauche » et « droite » pour une dépendance. */
    final Map<String, Lieu> lieux = new HashMap<>();
    @Nullable
    final Mural boitier, plan, planInterieur;
    @Nullable
    final BlockPos reapparition;

    // ---------------------------------------------------------------------------------------------- lecture

    private static final Map<String, Modele> LUS = new HashMap<>();
    /** Dossier des dessins ; les essais automatiques ont les leurs. */
    private static String dossier = "terrains";

    /** Ce que devient un bloc que le serveur n'a pas : rien. Les essais, sans tous nos mods, y mettent un bloc plein. */
    static BlockState inconnu = Blocks.AIR.defaultBlockState();

    static void oublier() {
        LUS.clear();
    }

    static void dossier(String d) {
        dossier = d;
        LUS.clear();
    }

    /** Le dessin, ou null s'il manque ou ne se lit pas (dit dans la console, une fois). */
    @Nullable
    static Modele get(MinecraftServer server, String nom) {
        if (!LUS.containsKey(nom)) {
            Modele m = null;
            try {
                m = new Modele(server, nom);
            } catch (Exception e) {
                Crac.LOGGER.error("[CRac terrains] bâtiment « {} » absent ou illisible ({}) : rien ne se bâtit avec", nom, dossier, e);
            }
            LUS.put(nom, m);
        }
        return LUS.get(nom);
    }

    private static InputStream ouvrir(MinecraftServer server, String chemin) throws java.io.IOException {
        return server.getResourceManager().open(new ResourceLocation(Crac.MODID, chemin));
    }

    private Modele(MinecraftServer server, String nom) throws java.io.IOException {
        this.nom = nom;
        JsonObject f;
        try (InputStreamReader r = new InputStreamReader(ouvrir(server, dossier + "/" + nom + ".json"), StandardCharsets.UTF_8)) {
            f = JsonParser.parseReader(r).getAsJsonObject();
        }
        BlockPos taille = pos(f.get("taille"));
        this.l = taille.getX();
        this.h = taille.getY();
        this.p = taille.getZ();
        this.modele3d = f.has("cases");
        if (this.modele3d) {
            this.lireCases(f);
        } else {
            try (InputStream in = ouvrir(server, "structures/" + dossier + "/" + nom + ".nbt")) {
                this.lireBlocs(server, NbtIo.readCompressed(in));
            }
        }
        this.lireLieux(f);
        for (JsonElement e : liste(f, "places")) {
            JsonObject o = e.getAsJsonObject();
            TypePlace type = TypePlace.de(o.get("type").getAsString());
            if (type == null) {
                Crac.LOGGER.warn("[CRac terrains] {} : place d'un type inconnu, ignorée : {}", nom, o);
                continue;
            }
            Direction face = face(o);
            JsonArray d = o.getAsJsonArray("taille");
            int lg = d.get(0).getAsInt(), pr = d.get(1).getAsInt();
            this.places.add(new Place(o.get("id").getAsString(), type, devantGauche(pos(o.get("pos")), face, lg, pr), face, lg, pr));
        }
        for (JsonElement e : liste(f, "portes")) {
            JsonObject o = e.getAsJsonObject();
            Direction face = o.has("face") ? face(o) : Direction.SOUTH;
            JsonArray d = o.has("taille") ? o.getAsJsonArray("taille") : null;
            int lg = d == null ? 1 : d.get(0).getAsInt(), ht = d == null ? 2 : d.get(1).getAsInt();
            JsonArray r = o.has("rangs") ? o.getAsJsonArray("rangs") : null;
            ResourceLocation id = new ResourceLocation(o.get("bloc").getAsString());
            Block b = id.getNamespace().equals(Crac.MODID) ? ForgeRegistries.BLOCKS.getValue(id) : null;
            this.portes.add(new Porte(devantGauche(pos(o.get("pos")), face, lg, 1), face, lg, ht,
                r == null ? 0 : r.get(0).getAsInt(), r == null ? 0 : r.get(1).getAsInt(), b instanceof PortailBlock pb ? pb : null));
        }
        for (JsonElement e : liste(f, "fenetres")) {
            JsonObject o = e.getAsJsonObject();
            Direction face = face(o);
            JsonArray d = o.getAsJsonArray("taille");
            int lg = d.get(0).getAsInt(), ht = d.get(1).getAsInt();
            var bloc = this.modele3d ? ContenuTerrains.FENETRE_MODELE : ContenuTerrains.FENETRES.get("fenetre_" + lg + "x" + ht);
            if (bloc == null) {
                Crac.LOGGER.warn("[CRac terrains] {} : aucune fenêtre de cette taille, ignorée : {}", nom, o);
                continue;
            }
            this.fenetres.add(new Fenetre(o.get("id").getAsString(), devantGauche(pos(o.get("pos")), face, lg, 1), face, lg, ht, bloc.get()));
        }
        for (JsonElement e : liste(f, "alarmes")) {
            this.alarmes.add(mural(e));
        }
        this.boitier = mural(f.get("boitier"));
        this.plan = mural(f.get("plan"));
        this.planInterieur = mural(f.get("plan_interieur"));
        this.reapparition = f.has("reapparition") && !f.get("reapparition").isJsonNull() ? pos(f.get("reapparition")) : null;
    }

    private void lireBlocs(MinecraftServer server, CompoundTag t) {
        HolderGetter<Block> registre = server.registryAccess().lookupOrThrow(Registries.BLOCK);
        ListTag palette = t.getList("palette", Tag.TAG_COMPOUND);
        BlockState[] etats = new BlockState[palette.size()];
        StringBuilder absents = new StringBuilder();
        for (int i = 0; i < etats.length; i++) {
            etats[i] = NbtUtils.readBlockState(registre, palette.getCompound(i));
            String n = palette.getCompound(i).getString("Name");
            if (etats[i].isAir() && !n.endsWith("air")) {
                absents.append(' ').append(n);
                etats[i] = inconnu;
            }
        }
        if (absents.length() > 0) {
            Crac.LOGGER.warn("[CRac terrains] {} : bloc(s) inconnu(s), laissés vides :{}", this.nom, absents);
        }
        ListTag lb = t.getList("blocks", Tag.TAG_COMPOUND);
        for (int i = 0; i < lb.size(); i++) {
            CompoundTag b = lb.getCompound(i);
            ListTag pos = b.getList("pos", Tag.TAG_INT);
            BlockState e = etats[b.getInt("state")];
            if (!e.is(Blocks.STRUCTURE_VOID)) {
                this.blocs.add(new Bloc(pos.getInt(0), pos.getInt(1), pos.getInt(2), e));
            }
        }
    }

    /** Cases d'un bâtiment en modèle 3D : [sorte, quarts de tour, [x, y, z, x, y, z…]] ({@code modeles3d.py}). */
    private void lireCases(JsonObject f) {
        for (JsonElement e : liste(f, "cases")) {
            JsonArray a = e.getAsJsonArray(), l = a.get(2).getAsJsonArray();
            BlockState s = ContenuTerrains.CASE.get().etat(a.get(0).getAsInt(), a.get(1).getAsInt());
            for (int i = 0; i < l.size(); i += 3) {
                this.blocs.add(new Bloc(l.get(i).getAsInt(), l.get(i + 1).getAsInt(), l.get(i + 2).getAsInt(), s));
            }
        }
    }

    /** {@code origine} : une position, ou une par côté (objet « gauche », « droite », ou liste de deux positions). */
    private void lireLieux(JsonObject f) {
        JsonElement o = f.get("origine");
        if (o.isJsonObject()) {
            JsonObject tours = f.has("rotation") ? f.getAsJsonObject("rotation") : new JsonObject();
            for (Map.Entry<String, JsonElement> e : o.getAsJsonObject().entrySet()) {
                int deg = tours.has(e.getKey()) ? tours.get(e.getKey()).getAsInt() : 0;
                this.lieux.put(e.getKey(), new Lieu(pos(e.getValue()), Rotation.values()[Math.floorMod(deg / 90, 4)]));
            }
        } else {
            this.lieux.put("", new Lieu(pos(o), Rotation.NONE));
        }
    }

    private static Iterable<JsonElement> liste(JsonObject f, String cle) {
        JsonElement e = f.get(cle);
        return e != null && e.isJsonArray() ? e.getAsJsonArray() : List.of();
    }

    private static BlockPos pos(JsonElement e) {
        JsonArray a = e.getAsJsonArray();
        return new BlockPos(a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt());
    }

    private static Direction face(JsonObject o) {
        Direction d = Direction.byName(o.get("face").getAsString());
        if (d == null || d.getAxis().isVertical()) {
            throw new IllegalArgumentException("face inconnue : " + o);
        }
        return d;
    }

    @Nullable
    private static Mural mural(@Nullable JsonElement e) {
        return e == null || e.isJsonNull() ? null : new Mural(pos(e.getAsJsonObject().get("pos")), face(e.getAsJsonObject()));
    }

    /** D'un coin nord-ouest d'emprise à la case de devant à gauche, pour qui regarde la face. */
    private static BlockPos devantGauche(BlockPos coin, Direction face, int largeur, int profondeur) {
        Direction droite = face.getCounterClockWise(), fond = face.getOpposite();
        if (droite.getAxisDirection() == Direction.AxisDirection.NEGATIVE) {
            coin = coin.relative(droite.getOpposite(), largeur - 1);
        }
        return fond.getAxisDirection() == Direction.AxisDirection.NEGATIVE ? coin.relative(face, profondeur - 1) : coin;
    }

    /** Une case du bâtiment dans le repère du terrain, posé à ce lieu. */
    BlockPos local(Lieu lieu, int x, int y, int z) {
        BlockPos o = lieu.origine();
        return switch (lieu.tour()) {
            case CLOCKWISE_90 -> o.offset(this.p - 1 - z, y, x);
            case CLOCKWISE_180 -> o.offset(this.l - 1 - x, y, this.p - 1 - z);
            case COUNTERCLOCKWISE_90 -> o.offset(z, y, this.l - 1 - x);
            default -> o.offset(x, y, z);
        };
    }
}
