package fr.heraliz.evenements.serveur;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import net.minecraft.server.MinecraftServer;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.Map;
import fr.heraliz.evenements.HeralizEvenements;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

import javax.annotation.Nullable;
import java.lang.reflect.Method;
import java.util.List;
import java.util.function.Predicate;

/**
 * Caisses de butin d'un événement (26/12), posées par HeraliZ Loot (par réflexion) : coffre T7 et conteneurs T6 qui disparaissent
 * seuls après {@code presence} ticks, portent le numéro de l'événement et demandent à celui-ci s'ils s'ouvrent
 * ({@link Evenement#refusOuverture}). Seul chemin pour poser une caisse sur la carte (convoi, plateforme, épave de l'hélicoptère ; celle du largage est
 * une entité, elle ne remplace aucun bloc) : ce qui poussait dessous revient après elle, et rien ne reste après une panne.
 */
final class Caisses {
    private Caisses() {
    }

    @Nullable
    private static Method apparaitre, poser, retirer, noms;
    private static boolean cherche;

    private static void chercher() {
        if (cherche) return;
        cherche = true;
        try {
            apparaitre = Class.forName("fr.heraliz.loot.PointsT7").getMethod("apparaitre", ServerLevel.class, BlockPos.class, Direction.class, String.class, int.class,
                    String.class, String.class);
            Class<?> c = Class.forName("fr.heraliz.loot.ConteneursEvenement");
            poser = c.getMethod("poser", ServerLevel.class, BlockPos.class, Direction.class, String.class, int.class, String.class, Predicate.class);
            retirer = c.getMethod("retirer", ServerLevel.class, String.class);
            noms = c.getMethod("noms", String.class);
        } catch (ReflectiveOperationException | LinkageError e) {
            HeralizEvenements.LOG.warn("[evenements] HeraliZ Loot sans caisses d'evenement ({})", e.toString());
        }
    }

    /** HeraliZ Loot est là et sait poser les caisses d'un événement. */
    static boolean pret() {
        chercher();
        return apparaitre != null && poser != null;
    }

    /** Tous les conteneurs de loot d'un palier (« t6 »). */
    static List<String> noms(String palier) {
        chercher();
        List<String> l = new ArrayList<>();
        try {
            if (noms != null && noms.invoke(null, palier) instanceof List<?> x) for (Object o : x) if (o instanceof String s) l.add(s);
        } catch (ReflectiveOperationException | RuntimeException e) {
            HeralizEvenements.LOG.warn("[evenements] liste des conteneurs {} illisible ({})", palier, e.toString());
        }
        return l;
    }

    static boolean t7(ServerLevel l, BlockPos p, Direction face, String type, int presence, String evenement) {
        chercher();
        try {
            if (apparaitre == null) return false;
            regarder(l, p);
            if (!(boolean) apparaitre.invoke(null, l, p, face, type, presence, "", evenement)) return false;
            retenir(l, p, presence);
            return true;
        } catch (ReflectiveOperationException | RuntimeException e) {
            HeralizEvenements.LOG.warn("[evenements] {} : coffre T7 impossible ({})", evenement, e.toString());
            return false;
        }
    }

    static boolean t6(ServerLevel l, BlockPos p, Direction face, String nom, int presence, String evenement, Predicate<AABB> libre) {
        chercher();
        try {
            if (poser == null) return false;
            regarder(l, p);
            if (!(boolean) poser.invoke(null, l, p, face, nom, presence, evenement, libre)) return false;
            retenir(l, p, presence);
            return true;
        } catch (ReflectiveOperationException | RuntimeException e) {
            HeralizEvenements.LOG.warn("[evenements] {} : conteneur {} impossible ({})", evenement, nom, e.toString());
            return false;
        }
    }

    // ------------------------------------------------------------------ ce qui poussait à leur place
    /** Autour de la dernière place essayée : ce qui s'y trouvait avant la caisse (air exclu). */
    private static final Map<BlockPos, BlockState> AVANT = new HashMap<>();
    @Nullable
    private static BlockPos avantOu;
    /**
     * Fougères, herbes et fleurs remplacées par une caisse : place de la caisse -> place et bloc d'avant. La caisse partie (vidée, reprise, expirée,
     * enlevée après une coupure), elles reviennent : la carte ne change jamais. Gardé dans {@code caisses.json}, clé {@link #DESSOUS_CLE}.
     */
    private static final Map<BlockPos, Map<BlockPos, BlockState>> DESSOUS = new LinkedHashMap<>();
    private static final String DESSOUS_CLE = "_dessous";
    /**
     * Toutes les caisses posées -> heure du jeu où elles doivent être parties, avec une marge. HeraliZ Loot les enlève lui-même à leur heure ; mais une panne
     * tombée entre l'enregistrement de la carte et celui de ses données laisserait un bloc qu'il ne connaît plus, donc un T6 à demeure : enlevé ici. Clé
     * {@link #FINS_CLE} du même fichier.
     */
    private static final Map<BlockPos, Long> FINS = new LinkedHashMap<>();
    private static final String FINS_CLE = "_fins";
    /** Après son heure : fouille en cours (1 min), coffre vidé (30 s), apparition. */
    private static final int MARGE = 2400;
    /** Caisses parties : depuis combien de relevés. Le noyau remet d'abord la couche de sol dessous (toutes les 5 s, Socles). */
    private static final Map<BlockPos, Integer> PARTIES = new HashMap<>();

    private static boolean loot(BlockState s) {
        return "heraliz_loot".equals(BuiltInRegistries.BLOCK.getKey(s.getBlock()).getNamespace());
    }

    /** Tous les tronçons que la caisse posée ici peut toucher (3 blocs de chaque côté au plus) sont là : l'enlever n'en attend aucun. */
    private static boolean entiere(ServerLevel l, BlockPos p) {
        return fr.heraliz.noyau.api.Troncons.zone(l, p.getX() - 3, p.getZ() - 3, p.getX() + 3, p.getZ() + 3);
    }

    /** Une seule lecture par place, même si plusieurs caisses y sont essayées. */
    private static void regarder(ServerLevel l, BlockPos p) {
        if (p.equals(avantOu)) return;
        avantOu = p.immutable();
        AVANT.clear();
        for (BlockPos q : BlockPos.betweenClosed(p.offset(-3, -1, -3), p.offset(3, 4, 3))) {
            if (!fr.heraliz.noyau.api.Troncons.charge(l, q)) continue;
            BlockState s = l.getBlockState(q);
            if (!s.isAir() && !s.hasBlockEntity() && !loot(s)) AVANT.put(q.immutable(), s);
        }
    }

    /** La caisse vient d'être posée : ce qu'elle a remplacé, et ce qui tenait dessus (haut d'une grande fougère). */
    private static void retenir(ServerLevel l, BlockPos p, int presence) {
        FINS.put(p.immutable(), l.getGameTime() + Math.max(20, presence) + MARGE);
        Map<BlockPos, BlockState> m = new LinkedHashMap<>();
        for (Map.Entry<BlockPos, BlockState> e : AVANT.entrySet()) {
            BlockState s = l.getBlockState(e.getKey());
            if (s != e.getValue() && (s.isAir() || loot(s))) m.put(e.getKey(), e.getValue());      // une couche de sol remplie : le noyau la remet
        }
        avantOu = null;
        AVANT.clear();
        if (m.isEmpty()) {
            ecrire();
            return;
        }
        HeralizEvenements.LOG.info("[evenements] caisse en {} : {} plante(s) gardee(s) pour apres elle", p.toShortString(), m.size());
        Map<BlockPos, BlockState> deja = DESSOUS.computeIfAbsent(p.immutable(), k -> new LinkedHashMap<>());
        m.forEach(deja::putIfAbsent);
        ecrire();
    }

    /** Une fois par seconde : remet ce qui poussait là, quelques secondes après le départ de la caisse. Rien à remettre : sort tout de suite. */
    static void seconde(MinecraftServer server) {
        if (DESSOUS.isEmpty() && FINS.isEmpty()) return;
        ServerLevel l = server.overworld();
        boolean change = false;
        long t = l.getGameTime();
        for (Iterator<Map.Entry<BlockPos, Long>> i = FINS.entrySet().iterator(); i.hasNext(); ) {
            Map.Entry<BlockPos, Long> e = i.next();
            BlockPos p = e.getKey();
            if (!entiere(l, p)) continue;
            boolean la = loot(l.getBlockState(p));
            if (la && t < e.getValue()) continue;
            if (la) {
                l.removeBlock(p, false);
                HeralizEvenements.LOG.warn("[evenements] caisse en {} encore la apres son heure (panne ?) : enlevee", p.toShortString());
            }
            i.remove();
            change = true;
        }
        for (Iterator<Map.Entry<BlockPos, Map<BlockPos, BlockState>>> i = DESSOUS.entrySet().iterator(); i.hasNext(); ) {
            Map.Entry<BlockPos, Map<BlockPos, BlockState>> e = i.next();
            BlockPos p = e.getKey();
            if (!fr.heraliz.noyau.api.Troncons.charge(l, p)) continue;
            if (loot(l.getBlockState(p))) {
                PARTIES.remove(p);
                continue;
            }
            if (PARTIES.merge(p, 1, Integer::sum) < 8) continue;
            for (Iterator<Map.Entry<BlockPos, BlockState>> k = e.getValue().entrySet().iterator(); k.hasNext(); ) {
                Map.Entry<BlockPos, BlockState> x = k.next();
                if (!fr.heraliz.noyau.api.Troncons.charge(l, x.getKey())) continue;
                BlockState s = l.getBlockState(x.getKey());
                if (loot(s)) continue;                                              // une autre caisse a pris la place
                if (s.isAir()) l.setBlock(x.getKey(), x.getValue(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
                k.remove();                                                         // autre chose y est : on n'y touche pas
                change = true;
            }
            if (e.getValue().isEmpty()) {
                i.remove();
                PARTIES.remove(p);
                HeralizEvenements.LOG.info("[evenements] caisse partie de {} : plantes remises", p.toShortString());
            }
        }
        if (change) ecrire();
    }

    // ------------------------------------------------------------------ coupure du serveur
    /**
     * Caisses posées et pas encore gagnées, par événement ({@code heraliz_evenements/caisses.json}). Serveur coupé net en plein événement : les soldats et
     * les véhicules ne sont jamais enregistrés, mais les caisses le sont avec la carte. Au retour, elles sont enlevées ({@link #minute}).
     */
    private static final Map<String, List<BlockPos>> POSEES = new LinkedHashMap<>();
    /** Restes d'une coupure, en attente que leur morceau de carte soit chargé. */
    private static final Map<BlockPos, String> RESTES = new LinkedHashMap<>();
    private static boolean lu;

    /** À relire (démarrage du serveur). */
    static void oublierLecture() {
        lu = false;
        POSEES.clear();
        RESTES.clear();
        DESSOUS.clear();
        FINS.clear();
        PARTIES.clear();
        AVANT.clear();
        avantOu = null;
    }

    static void noter(String evenement, List<BlockPos> places) {
        if (places.isEmpty()) return;
        POSEES.put(evenement, List.copyOf(places));
        ecrire();
    }

    /** Gagnées ou reprises : plus rien à enlever après une coupure. */
    static void oublier(String evenement) {
        if (POSEES.remove(evenement) != null) ecrire();
    }

    private static Path fichier() {
        return Outils.dossier.resolve("caisses.json");
    }

    /** Ce qui reste à surveiller : caisses en cours, et restes d'une coupure pas encore enlevés. */
    private static void ecrire() {
        Map<String, List<BlockPos>> tout = new LinkedHashMap<>(POSEES);
        RESTES.forEach((p, e) -> tout.computeIfAbsent(e, k -> new ArrayList<>()).add(p));
        JsonObject o = new JsonObject();
        tout.forEach((e, l) -> {
            JsonArray a = new JsonArray();
            for (BlockPos p : l) a.add(p.asLong());
            o.add(e, a);
        });
        if (!DESSOUS.isEmpty()) {
            JsonObject d = new JsonObject();
            DESSOUS.forEach((p, m) -> {
                JsonObject x = new JsonObject();
                m.forEach((q, s) -> x.addProperty(Long.toString(q.asLong()), BlockStateParser.serialize(s)));
                d.add(Long.toString(p.asLong()), x);
            });
            o.add(DESSOUS_CLE, d);
        }
        if (!FINS.isEmpty()) {
            JsonObject d = new JsonObject();
            FINS.forEach((p, t) -> d.addProperty(Long.toString(p.asLong()), t));
            o.add(FINS_CLE, d);
        }
        Path f = fichier();
        String texte = o.toString();
        EcrituresFond.ecrire(f, () -> {
            try {
                Files.createDirectories(f.getParent());
                Path tmp = f.resolveSibling("caisses.json.tmp");
                Files.writeString(tmp, texte, StandardCharsets.UTF_8);
                Files.move(tmp, f, StandardCopyOption.REPLACE_EXISTING);
            } catch (IOException ex) {
                HeralizEvenements.LOG.error("[evenements] ecriture de {} impossible", f, ex);
            }
        }, null);
    }

    /** Une fois par minute (la première au démarrage) : enlève ce qu'une coupure a laissé. Rien à faire : sort tout de suite. */
    static void minute(MinecraftServer server) {
        ServerLevel l = server.overworld();
        if (!lu) {
            lu = true;
            relire(l);
        }
        if (RESTES.isEmpty()) return;
        boolean change = false;
        for (Iterator<Map.Entry<BlockPos, String>> i = RESTES.entrySet().iterator(); i.hasNext(); ) {
            Map.Entry<BlockPos, String> e = i.next();
            BlockPos p = e.getKey();
            if (!entiere(l, p)) continue;
            i.remove();
            change = true;
            // une caisse à cette place, et rien d'autre : la place vient de notre fichier
            if (loot(l.getBlockState(p))) {
                l.removeBlock(p, false);
                HeralizEvenements.LOG.info("[evenements] {} : caisse laissee par une coupure enlevee en {}", e.getValue(), p.toShortString());
            }
        }
        if (change) ecrire();
    }

    private static void relire(ServerLevel l) {
        Path f = fichier();
        if (!Files.exists(f)) return;
        try {
            for (Map.Entry<String, JsonElement> e : JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject().entrySet()) {
                if (e.getKey().equals(DESSOUS_CLE)) {
                    relireDessous(e.getValue().getAsJsonObject());
                    continue;
                }
                if (e.getKey().equals(FINS_CLE)) {
                    for (Map.Entry<String, JsonElement> x : e.getValue().getAsJsonObject().entrySet()) FINS.putIfAbsent(BlockPos.of(Long.parseLong(x.getKey())), x.getValue().getAsLong());
                    continue;
                }
                String quoi = e.getKey(), base = quoi.endsWith(ObjetsServeur.SUFFIXE_ESSAI) ? quoi.substring(0, quoi.length() - ObjetsServeur.SUFFIXE_ESSAI.length()) : quoi;
                if (POSEES.containsKey(quoi) || Etat.recompense(base)) continue;      // en cours, ou gagnées avant la coupure : elles restent à ouvrir
                List<BlockPos> places = new ArrayList<>();
                for (JsonElement x : e.getValue().getAsJsonArray()) places.add(BlockPos.of(x.getAsLong()));
                HeralizEvenements.LOG.info("[evenements] {} : interrompu par une coupure, {} caisse(s) a enlever", quoi, places.size());
                retirer(l, quoi, List.of());
                for (BlockPos p : places) RESTES.put(p, quoi);
            }
        } catch (IOException | RuntimeException ex) {
            HeralizEvenements.LOG.error("[evenements] {} illisible", f, ex);
        }
        ecrire();
    }

    private static void relireDessous(JsonObject o) {
        for (Map.Entry<String, JsonElement> e : o.entrySet()) {
            Map<BlockPos, BlockState> m = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> x : e.getValue().getAsJsonObject().entrySet()) {
                try {
                    m.put(BlockPos.of(Long.parseLong(x.getKey())), BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK.asLookup(), x.getValue().getAsString(), false).blockState());
                } catch (CommandSyntaxException | NumberFormatException ex) {
                    HeralizEvenements.LOG.warn("[evenements] caisses.json : bloc {} inconnu, pas remis", x.getValue());
                }
            }
            if (!m.isEmpty()) DESSOUS.computeIfAbsent(BlockPos.of(Long.parseLong(e.getKey())), k -> new LinkedHashMap<>()).putAll(m);
        }
    }

    /** Reprend les caisses de cet événement encore jamais ouvertes ; {@code t7} : places des coffres T7 posés. -> combien de T6. */
    static int retirer(ServerLevel l, String evenement, List<BlockPos> t7) {
        chercher();
        int n = 0;
        if (retirer != null) {
            try {
                if (retirer.invoke(null, l, evenement) instanceof Integer x) n = x;
            } catch (ReflectiveOperationException | RuntimeException e) {
                HeralizEvenements.LOG.warn("[evenements] {} : conteneurs pas retires ({})", evenement, e.toString());
            }
        }
        for (BlockPos p : t7) retirerT7(l, evenement, p);
        return n;
    }

    /** Reprend un coffre T7 encore jamais ouvert (il porte toujours le numéro de l'événement), si son morceau de carte est là. */
    static boolean retirerT7(ServerLevel l, String evenement, BlockPos p) {
        if (l.getChunkSource().getChunkNow(p.getX() >> 4, p.getZ() >> 4) == null) return false;
        BlockEntity be = l.getBlockEntity(p);
        if (be == null || !evenement.equals(be.saveWithoutMetadata().getString("Evenement"))) return false;
        l.removeBlock(p, false);
        return true;
    }
}
