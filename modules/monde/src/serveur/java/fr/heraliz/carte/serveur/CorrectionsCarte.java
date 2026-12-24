package fr.heraliz.carte.serveur;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import fr.heraliz.carte.HeralizCarte;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.storage.LevelResource;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.fml.loading.FMLPaths;

import javax.annotation.Nullable;
import java.io.IOException;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.DirectoryStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.BitSet;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.regex.Pattern;

/**
 * Corrections de la carte (24/12, demande du propriétaire : « corriger si y'a des défauts visibles sur la map ») : petites listes de
 * blocs préparées à l'avance (route trouée, arbre tranché, bloc qui flotte…), posées par le serveur lui-même. Aucun fichier du
 * monde n'est jamais modifié à la main.
 * <ul>
 *     <li>Une correction = {@code config/heraliz_carte/corrections/<id>.json} : {@code {"id", "titre", "pourquoi", "monde",
 *     "changements": [[x, y, z, "état attendu", "état voulu"], …]}} ; contrôlée par {@code outils/corrections_carte.py}.</li>
 *     <li>{@code /carte corrections [poser|annuler <id|tout>]} (op 4, {@link CarteCommandes}).</li>
 *     <li><b>Rien n'est écrasé</b> : un bloc change seulement s'il porte encore l'état attendu, et jamais un bloc à contenu (coffre,
 *     conteneur, machine). Ce que le staff ou un joueur a construit depuis reste.</li>
 *     <li><b>Tout s'annule</b> : la liste des blocs changés est gardée dans {@code <monde>/heraliz_carte/corrections/<id>.nbt},
 *     écrite avant le premier bloc ; « annuler » remet chaque bloc qui porte encore l'état posé.</li>
 *     <li>Posé sans réveiller les voisins (rien ne tombe, ne coule ni ne lâche d'objet), {@value #BUDGET_MS} ms par tick ; sans
 *     travail, le tick sort tout de suite.</li>
 * </ul>
 */
final class CorrectionsCarte {
    /** Temps par tick (ms) ; un tronçon entier au moins (il faut parfois le charger). */
    static final int BUDGET_MS = 10;
    /** Blocs au plus dans une correction. */
    static final int MAX = 400_000;
    private static final int DRAPEAUX = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS;
    private static final Pattern ID = Pattern.compile("[a-z0-9_]{1,48}");
    private static final ArrayDeque<Travail> FILE = new ArrayDeque<>();

    private CorrectionsCarte() {
    }

    /** Une correction : ses places, l'état attendu et l'état voulu de chacune. */
    record Correction(String id, String titre, ServerLevel monde, long[] places, BlockState[] avant, BlockState[] apres) {
    }

    /** Ce qui a été posé (fichier du monde). fini : faux si le serveur s'est arrêté au milieu. */
    record Posee(Correction c, BitSet changes, boolean fini, long le) {
    }

    /** Fin d'un travail : pour la réponse à celui qui l'a demandé. */
    interface Fin {
        void fini(String id, boolean annuler, int changes, int deja, int autres, int contenus);
    }

    private static final class Travail {
        final Correction c;
        final BlockState[] cherche, pose;
        final boolean annuler, reprise;
        final BitSet changes;
        final List<int[]> troncons;
        final Fin fin;
        int suivant, faits, deja, autres, contenus;

        Travail(Correction c, boolean annuler, boolean reprise, BitSet changes, Fin fin) {
            this.c = c;
            this.annuler = annuler;
            this.reprise = reprise;
            this.changes = changes;
            this.fin = fin;
            cherche = annuler ? c.apres : c.avant;
            pose = annuler ? c.avant : c.apres;
            troncons = parTroncon(c.places, annuler ? changes : null);
        }
    }

    // ------------------------------------------------------------------ fichiers
    private static Path dossier() {
        return FMLPaths.CONFIGDIR.get().resolve("heraliz_carte").resolve("corrections");
    }

    private static Path posee(MinecraftServer srv, String id) {
        return srv.getWorldPath(LevelResource.ROOT).resolve("heraliz_carte").resolve("corrections").resolve(id + ".nbt");
    }

    /** Corrections livrées avec le serveur, par ordre alphabétique. */
    static List<String> ids() {
        List<String> l = new ArrayList<>();
        try (DirectoryStream<Path> d = Files.newDirectoryStream(dossier(), "*.json")) {
            for (Path p : d) {
                String id = p.getFileName().toString().replaceFirst("\\.json$", "");
                if (ID.matcher(id).matches()) l.add(id);
            }
        } catch (IOException aucune) {
            // dossier absent : aucune correction livrée
        }
        l.sort(null);
        return l;
    }

    /** Lit une correction livrée ; IllegalArgumentException avec la raison si elle ne va pas. */
    static Correction lire(MinecraftServer srv, String id) {
        if (!ID.matcher(id).matches()) throw new IllegalArgumentException("nom inconnu");
        JsonObject o;
        try (Reader r = Files.newBufferedReader(dossier().resolve(id + ".json"), StandardCharsets.UTF_8)) {
            o = JsonParser.parseReader(r).getAsJsonObject();
        } catch (IOException | RuntimeException e) {
            throw new IllegalArgumentException("fichier absent ou illisible (" + e.getClass().getSimpleName() + ")");
        }
        try {
            ServerLevel monde = monde(srv, o.get("monde").getAsString());
            JsonArray l = o.getAsJsonArray("changements");
            if (l.size() > MAX) throw new IllegalArgumentException(l.size() + " blocs, " + MAX + " au plus");
            long[] places = new long[l.size()];
            BlockState[] avant = new BlockState[places.length], apres = new BlockState[places.length];
            Map<String, BlockState> lus = new HashMap<>();
            for (int i = 0; i < places.length; i++) {
                JsonArray c = l.get(i).getAsJsonArray();
                int y = c.get(1).getAsInt();
                if (monde.isOutsideBuildHeight(y)) throw new IllegalArgumentException("hauteur " + y + " hors du monde");
                places[i] = BlockPos.asLong(c.get(0).getAsInt(), y, c.get(2).getAsInt());
                avant[i] = etat(monde, lus, c.get(3).getAsString());
                apres[i] = etat(monde, lus, c.get(4).getAsString());
            }
            JsonElement titre = o.get("titre");
            return new Correction(id, titre == null ? id : titre.getAsString(), monde, places, avant, apres);
        } catch (IllegalArgumentException e) {
            throw e;
        } catch (RuntimeException e) {
            throw new IllegalArgumentException("contenu illisible (" + e.getClass().getSimpleName() + ")");
        }
    }

    private static ServerLevel monde(MinecraftServer srv, String nom) {
        ServerLevel m = srv.getLevel(ResourceKey.create(Registries.DIMENSION, new ResourceLocation(nom)));
        if (m == null) throw new IllegalArgumentException("monde absent : " + nom);
        return m;
    }

    private static BlockState etat(ServerLevel monde, Map<String, BlockState> lus, String texte) {
        BlockState e = lus.get(texte);
        if (e == null) {
            HolderLookup<Block> blocs = monde.holderLookup(Registries.BLOCK);
            try {
                e = BlockStateParser.parseForBlock(blocs, texte, false).blockState();
            } catch (CommandSyntaxException x) {
                throw new IllegalArgumentException("bloc inconnu : " + texte);
            }
            lus.put(texte, e);
        }
        return e;
    }

    /** Ce qui a été posé d'une correction, ou null si elle ne l'est pas. */
    @Nullable
    static Posee lirePosee(MinecraftServer srv, String id) throws IOException {
        Path f = posee(srv, id);
        if (!Files.exists(f)) return null;
        CompoundTag t = NbtIo.readCompressed(f.toFile());
        ServerLevel monde = monde(srv, t.getString("Monde"));
        ListTag noms = t.getList("Etats", Tag.TAG_STRING);
        BlockState[] etats = new BlockState[noms.size()];
        Map<String, BlockState> lus = new HashMap<>();
        for (int i = 0; i < etats.length; i++) etats[i] = etat(monde, lus, noms.getString(i));
        long[] places = t.getLongArray("Places");
        int[] a = t.getIntArray("Avant"), b = t.getIntArray("Apres");
        BlockState[] avant = new BlockState[places.length], apres = new BlockState[places.length];
        for (int i = 0; i < places.length; i++) {
            avant[i] = etats[a[i]];
            apres[i] = etats[b[i]];
        }
        return new Posee(new Correction(id, t.getString("Titre"), monde, places, avant, apres), BitSet.valueOf(t.getLongArray("Changes")),
                t.getBoolean("Fini"), t.getLong("Le"));
    }

    private static void ecrirePosee(MinecraftServer srv, Correction c, BitSet changes, boolean fini) throws IOException {
        Path f = posee(srv, c.id);
        if (fini && changes.isEmpty()) {
            Files.deleteIfExists(f);
            return;
        }
        Map<BlockState, Integer> index = new LinkedHashMap<>();
        CompoundTag t = new CompoundTag();
        t.putString("Titre", c.titre);
        t.putString("Monde", c.monde.dimension().location().toString());
        t.putLongArray("Places", c.places);
        t.putIntArray("Avant", indices(c.avant, index));
        t.putIntArray("Apres", indices(c.apres, index));
        ListTag noms = new ListTag();
        for (BlockState e : index.keySet()) noms.add(StringTag.valueOf(BlockStateParser.serialize(e)));
        t.put("Etats", noms);
        t.putLongArray("Changes", changes.toLongArray());
        t.putBoolean("Fini", fini);
        t.putLong("Le", System.currentTimeMillis());
        Files.createDirectories(f.getParent());
        Path tmp = f.resolveSibling(f.getFileName() + ".tmp");
        NbtIo.writeCompressed(t, tmp.toFile());
        Files.move(tmp, f, StandardCopyOption.REPLACE_EXISTING);
    }

    private static int[] indices(BlockState[] etats, Map<BlockState, Integer> index) {
        int[] r = new int[etats.length];
        for (int i = 0; i < r.length; i++) {
            Integer k = index.get(etats[i]);
            if (k == null) index.put(etats[i], k = index.size());
            r[i] = k;
        }
        return r;
    }

    // ------------------------------------------------------------------ travail
    static boolean enCours() {
        return !FILE.isEmpty();
    }

    /** Pose une correction (ou la termine si le serveur s'était arrêté au milieu). IllegalArgumentException si elle ne va pas. */
    static void poser(MinecraftServer srv, String id, Fin fin) throws IOException {
        Correction c = lire(srv, id);
        Posee p = lirePosee(srv, id);
        if (p != null && !Arrays.equals(p.c.places, c.places)) {
            throw new IllegalArgumentException("le fichier a changé depuis la pose : annuler d'abord");
        }
        BitSet changes = p == null ? new BitSet() : p.changes;
        ecrirePosee(srv, c, changes, false);
        FILE.add(new Travail(c, false, p != null && !p.fini, changes, fin));
    }

    /** Remet les blocs d'avant ; faux si cette correction n'est pas posée. */
    static boolean annuler(MinecraftServer srv, String id, Fin fin) throws IOException {
        Posee p = ID.matcher(id).matches() ? lirePosee(srv, id) : null;
        if (p == null) return false;
        // arrêt au milieu d'une pose : la liste des blocs changés manque, tous ceux qui portent l'état posé sont remis
        if (!p.fini) p.changes.set(0, p.c.places.length);
        FILE.add(new Travail(p.c, true, false, p.changes, fin));
        return true;
    }

    private static List<int[]> parTroncon(long[] places, @Nullable BitSet seulement) {
        Map<Long, List<Integer>> m = new LinkedHashMap<>();
        for (int i = 0; i < places.length; i++) {
            if (seulement != null && !seulement.get(i)) continue;
            long c = ChunkPos.asLong(BlockPos.getX(places[i]) >> 4, BlockPos.getZ(places[i]) >> 4);
            m.computeIfAbsent(c, k -> new ArrayList<>()).add(i);
        }
        List<int[]> r = new ArrayList<>(m.size());
        for (List<Integer> l : m.values()) r.add(l.stream().mapToInt(Integer::intValue).toArray());
        return r;
    }

    static void tick(TickEvent.ServerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || FILE.isEmpty()) return;
        Travail t = FILE.peek();
        long fin = System.nanoTime() + BUDGET_MS * 1_000_000L;
        do {
            if (t.suivant >= t.troncons.size()) {
                FILE.poll();
                finir(e.getServer(), t);
                return;
            }
            troncon(t, t.troncons.get(t.suivant++));
        } while (System.nanoTime() < fin);
    }

    private static void troncon(Travail t, int[] indices) {
        ServerLevel monde = t.c.monde;
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        LevelChunk c = null;
        for (int i : indices) {
            pos.set(t.c.places[i]);
            if (c == null) c = monde.getChunk(pos.getX() >> 4, pos.getZ() >> 4);
            BlockState ici = c.getBlockState(pos), voulu = t.pose[i];
            if (ici == voulu) {
                t.deja++;
                if (t.annuler) t.changes.clear(i);
                else if (t.reprise) t.changes.set(i);
            } else if (ici != t.cherche[i]) {
                t.autres++;
            } else if (ici.hasBlockEntity() || voulu.hasBlockEntity()) {
                t.contenus++;
            } else if (monde.setBlock(pos.immutable(), voulu, DRAPEAUX)) {
                t.faits++;
                t.changes.set(i, !t.annuler);
            }
        }
    }

    private static void finir(MinecraftServer srv, Travail t) {
        try {
            ecrirePosee(srv, t.c, t.changes, true);
        } catch (IOException x) {
            HeralizCarte.LOG.error("[Carte] correction {} : liste des blocs changés pas enregistrée", t.c.id, x);
        }
        HeralizCarte.LOG.info("[Carte] correction {} {} : {} blocs changés, {} déjà bons, {} différents de l'attendu (laissés), {} à contenu (laissés)",
                t.c.id, t.annuler ? "annulée" : "posée", t.faits, t.deja, t.autres, t.contenus);
        t.fin.fini(t.c.id, t.annuler, t.faits, t.deja, t.autres, t.contenus);
    }

    /** Arrêt du serveur : ce qui reste n'est pas fait ; le fichier dit « pas fini », la pose se relance ou s'annule. */
    static void arret() {
        FILE.clear();
    }

    /** Travail en attente ou en cours pour cette correction. */
    static boolean attend(String id) {
        for (Travail t : FILE) if (t.c.id.equals(id)) return true;
        return false;
    }

    /** Celui qui a demandé, pour la réponse (null : console). */
    @Nullable
    static UUID demandeur(net.minecraft.commands.CommandSourceStack s) {
        return s.getPlayer() == null ? null : s.getPlayer().getUUID();
    }
}
