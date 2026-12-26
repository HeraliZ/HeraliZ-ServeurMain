package fr.heraliz.evenements.serveur;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.minecraft.server.MinecraftServer;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.Map;
import fr.heraliz.evenements.HeralizEvenements;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.phys.AABB;

import javax.annotation.Nullable;
import java.lang.reflect.Method;
import java.util.List;
import java.util.function.Predicate;

/**
 * Caisses de butin d'un événement (26/12), posées par HeraliZ Loot (par réflexion) : coffre T7 et conteneurs T6 qui disparaissent
 * seuls après {@code presence} ticks, portent le numéro de l'événement et demandent à celui-ci s'ils s'ouvrent
 * ({@link Evenement#refusOuverture}). Même chemin que l'épave de l'hélicoptère.
 */
final class Caisses {
    private Caisses() {
    }

    @Nullable
    private static Method apparaitre, poser, retirer;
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
        } catch (ReflectiveOperationException | LinkageError e) {
            HeralizEvenements.LOG.warn("[evenements] HeraliZ Loot sans caisses d'evenement ({})", e.toString());
        }
    }

    static boolean t7(ServerLevel l, BlockPos p, Direction face, String type, int presence, String evenement) {
        chercher();
        try {
            return apparaitre != null && (boolean) apparaitre.invoke(null, l, p, face, type, presence, "", evenement);
        } catch (ReflectiveOperationException | RuntimeException e) {
            HeralizEvenements.LOG.warn("[evenements] {} : coffre T7 impossible ({})", evenement, e.toString());
            return false;
        }
    }

    static boolean t6(ServerLevel l, BlockPos p, Direction face, String nom, int presence, String evenement, Predicate<AABB> libre) {
        chercher();
        try {
            return poser != null && (boolean) poser.invoke(null, l, p, face, nom, presence, evenement, libre);
        } catch (ReflectiveOperationException | RuntimeException e) {
            HeralizEvenements.LOG.warn("[evenements] {} : conteneur {} impossible ({})", evenement, nom, e.toString());
            return false;
        }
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
            if (!fr.heraliz.noyau.api.Troncons.charge(l, p)) continue;
            i.remove();
            change = true;
            // une caisse à cette place, et rien d'autre : la place vient de notre fichier
            if ("heraliz_loot".equals(net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(l.getBlockState(p).getBlock()).getNamespace())) {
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

    /** Reprend les caisses de cet événement encore jamais ouvertes ; {@code t7} : places des coffres T7 posés. */
    static void retirer(ServerLevel l, String evenement, List<BlockPos> t7) {
        chercher();
        if (retirer != null) {
            try {
                retirer.invoke(null, l, evenement);
            } catch (ReflectiveOperationException | RuntimeException e) {
                HeralizEvenements.LOG.warn("[evenements] {} : conteneurs pas retires ({})", evenement, e.toString());
            }
        }
        for (BlockPos p : t7) {
            if (l.getChunkSource().getChunkNow(p.getX() >> 4, p.getZ() >> 4) == null) continue;
            BlockEntity be = l.getBlockEntity(p);
            if (be != null && evenement.equals(be.saveWithoutMetadata().getString("Evenement"))) l.removeBlock(p, false);
        }
    }
}
