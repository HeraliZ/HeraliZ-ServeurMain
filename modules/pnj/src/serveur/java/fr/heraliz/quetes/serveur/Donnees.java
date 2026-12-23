package fr.heraliz.quetes.serveur;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.mojang.logging.LogUtils;
import org.slf4j.Logger;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * Progression des joueurs, gardée HORS du monde ({@code heraliz_quetes/joueurs/<uuid>.json} à la racine du serveur) :
 * elle survit aux changements de carte, comme les clans et les hérals. Écrite à la déconnexion, toutes les 30 s si elle a
 * changé, et à l'arrêt du serveur. Un fichier illisible n'est jamais écrasé (il est mis de côté en .illisible).
 * <p>01/11 (perf) : le texte est fait sur le fil du serveur, l'écriture sur le fil des quêtes ({@link EcrituresFond}) ;
 * une quête payée attend que son fichier soit écrit, une relecture attend la dernière écriture du fichier.
 */
final class Donnees {
    private static final Logger LOG = LogUtils.getLogger();
    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().disableHtmlEscaping().create();

    /** Ce qu'un joueur a fait avec un PNJ. */
    public static final class DPnj {
        public boolean rencontre;
        public int rep;
        /** Index de la prochaine quête de la suite. */
        public int suite;
        /** Tableau des contrats proposés (quêtes tirées, en JSON). */
        public List<String> tableau = new ArrayList<>();
        public long changerApres;
        public int contrats;
    }

    /** Une quête en cours. */
    public static final class DActive {
        public String cle;
        public String pnj;
        /** Quête de la suite (identifiant) ; vide pour un contrat. */
        public String suite = "";
        /** Contrat : la quête tirée, en JSON. */
        public String json = "";
        public int etape;
        public int progres;
        public List<String> cibles = new ArrayList<>();
        public Set<String> faits = new LinkedHashSet<>();
        public long debut, debutEtape;
        public int tenu;
        public boolean aRendre;
        /** Objet de quête ramassé : repère -> point, et quand. */
        public Map<String, String> refPoint = new HashMap<>();
        public Map<String, Long> refQuand = new HashMap<>();
        /** Objets déjà comptés (étapes « differents »). */
        public Set<String> vus = new LinkedHashSet<>();
        /**
         * 18/11 : conteneurs ouverts sans rien trouver depuis le dernier objet trouvé (étapes trouvées dans les caisses,
         * {@code "source": "caisses"} : la garantie) ; 0 au début de chaque étape.
         */
        public int sansTrouver;
    }

    public static final class DJoueur {
        public String nom = "";
        public Map<String, DPnj> pnj = new LinkedHashMap<>();
        public Map<String, DActive> actives = new LinkedHashMap<>();
        public Set<String> finies = new LinkedHashSet<>();
        public List<String> titres = new ArrayList<>();
        public String suivie = "";
        public int contratsFinis;

        DPnj pnj(String id) {
            return pnj.computeIfAbsent(id, k -> new DPnj());
        }
    }

    private static Path dossier;
    private static final Map<UUID, DJoueur> CACHE = new HashMap<>();
    private static final Set<UUID> SALES = new LinkedHashSet<>();
    /**
     * 21/11 (audit) : écritures ratées sur le fil d'écriture (disque plein...) : ces joueurs redeviennent « à écrire » à la
     * sauvegarde suivante (toutes les 30 s, et à l'arrêt), tant que leur progression est en mémoire.
     */
    private static final Set<UUID> ECHECS = java.util.concurrent.ConcurrentHashMap.newKeySet();
    /**
     * 23/12 (audit avant l'ouverture) : sauvegarde des 30 s étalée sur {@value #TICKS_DU_TOUR} ticks. Avant, tous les joueurs
     * changés (150 : tous) passaient en texte dans le même tick, et leurs 150 fichiers se suivaient sur le fil d'écriture
     * (9 ms chacun sur le serveur en ligne) : qui rendait une quête juste après faisait attendre tout le serveur jusqu'à la
     * fin de cette file, plus d'une seconde ({@link #ecrireMaintenant}).
     */
    private static final int TICKS_DU_TOUR = 200;
    private static final ArrayDeque<UUID> TOUR = new ArrayDeque<>();
    private static int parTick;

    private Donnees() {
    }

    static void demarrer(Path racineServeur) {
        dossier = racineServeur.resolve("heraliz_quetes").resolve("joueurs");
        try {
            Files.createDirectories(dossier);
        } catch (IOException ex) {
            LOG.error("[heraliz_quetes] dossier {} : {}", dossier, ex.getMessage());
        }
        CACHE.clear();
        SALES.clear();
        ECHECS.clear();
        TOUR.clear();
    }

    static void arreter() {
        toutEcrire();
        CACHE.clear();
        SALES.clear();
        ECHECS.clear();
        TOUR.clear();
        dossier = null;
    }

    static DJoueur de(UUID u) {
        DJoueur j = CACHE.get(u);
        if (j != null) return j;
        j = lire(u);
        CACHE.put(u, j);
        return j;
    }

    /**
     * Progression d'un joueur, pour la lire seulement (19/11, profil des joueurs de HeraliZ Clans : {@link QuetesApi}) : celle
     * en mémoire s'il est connu ici, sinon son fichier relu sans être gardé (un joueur hors ligne n'entre pas dans le cache).
     */
    static DJoueur lecture(UUID u) {
        DJoueur j = CACHE.get(u);
        return j != null ? j : lire(u);
    }

    static void sale(UUID u) {
        SALES.add(u);
    }

    /** Écrit tout de suite la progression (après une quête payée : jamais payée deux fois après un arrêt brutal). */
    static void ecrireMaintenant(UUID u) {
        ecrire(u);
        EcrituresFond.attendre();   // sur le disque avant de continuer, comme avant
    }

    /** Écrit et oublie (déconnexion). */
    static void liberer(UUID u) {
        ecrire(u);
        CACHE.remove(u);
    }

    static void toutEcrire() {
        reprendreEchecs();
        for (UUID u : new ArrayList<>(SALES)) ecrire(u);
    }

    private static void reprendreEchecs() {
        for (UUID u : ECHECS) {
            ECHECS.remove(u);
            if (CACHE.containsKey(u)) SALES.add(u);
        }
    }

    /** Toutes les 30 s : les joueurs « à écrire » de maintenant passent aux ticks suivants ({@link #tick}). */
    static void commencerTour() {
        reprendreEchecs();
        TOUR.clear();   // un tour dure bien moins de 30 s ; un joueur encore dedans est toujours dans SALES
        TOUR.addAll(SALES);
        parTick = (TOUR.size() + TICKS_DU_TOUR - 1) / TICKS_DU_TOUR;
    }

    /** Chaque tick : la suite du tour en cours (rien quand il est fini). */
    static void tick() {
        for (int n = parTick; n > 0 && !TOUR.isEmpty(); ) {
            UUID u = TOUR.poll();
            if (!SALES.contains(u)) continue;   // écrit entre-temps (quête payée, départ)
            ecrire(u);
            n--;
        }
    }

    private static Path fichier(UUID u) {
        return dossier.resolve(u + ".json");
    }

    private static DJoueur lire(UUID u) {
        if (dossier == null) return new DJoueur();
        Path f = fichier(u);
        if (EcrituresFond.occupe(f)) EcrituresFond.attendre();   // reconnexion juste après la déconnexion : la dernière version
        if (!Files.exists(f)) return new DJoueur();
        try {
            DJoueur j = GSON.fromJson(Files.readString(f, StandardCharsets.UTF_8), DJoueur.class);
            if (j == null) j = new DJoueur();
            if (j.pnj == null) j.pnj = new LinkedHashMap<>();
            if (j.actives == null) j.actives = new LinkedHashMap<>();
            if (j.finies == null) j.finies = new LinkedHashSet<>();
            if (j.titres == null) j.titres = new ArrayList<>();
            if (j.suivie == null) j.suivie = "";
            for (DPnj p : j.pnj.values()) if (p.tableau == null) p.tableau = new ArrayList<>();
            for (DActive a : j.actives.values()) {
                if (a.cibles == null) a.cibles = new ArrayList<>();
                if (a.faits == null) a.faits = new LinkedHashSet<>();
                if (a.refPoint == null) a.refPoint = new HashMap<>();
                if (a.refQuand == null) a.refQuand = new HashMap<>();
                if (a.vus == null) a.vus = new LinkedHashSet<>();
                if (a.suite == null) a.suite = "";
                if (a.json == null) a.json = "";
            }
            return j;
        } catch (Exception ex) {
            LOG.error("[heraliz_quetes] progression illisible {} ({}) : mise de côté", f, ex.getMessage());
            try {
                Files.move(f, f.resolveSibling(u + ".json.illisible"), StandardCopyOption.REPLACE_EXISTING);
            } catch (IOException ignore) {
                // on garde le fichier tel quel
            }
            return new DJoueur();
        }
    }

    /**
     * Texte relevé ici (fil du serveur), écrit sur le fil des quêtes (01/11) : même fichier, même contenu qu'avant.
     * 21/11 (audit) : le fichier à côté n'est mis à la place que s'il a été écrit en entier. Avant, une écriture ratée
     * (disque plein) le mettait quand même à la place de la bonne progression, à moitié écrit : illisible à la connexion
     * suivante, il était mis de côté et le joueur repartait de zéro (quêtes de Varga à refaire, donc à payer de nouveau).
     * Écriture ratée : la progression d'avant reste sur le disque, l'erreur est dans le journal du serveur (écrivain en
     * fond du noyau) et le joueur est de nouveau « à écrire » ({@link #ECHECS}).
     */
    private static void ecrire(UUID u) {
        SALES.remove(u);
        DJoueur j = CACHE.get(u);
        if (j == null || dossier == null) return;
        Path f = fichier(u), tmp = dossier.resolve(u + ".json.tmp");
        String texte = GSON.toJson(j);
        EcrituresFond.ecrire(f, () -> {
            try {
                Files.writeString(tmp, texte, StandardCharsets.UTF_8);
            } catch (IOException ex) {
                // à moitié écrit : jamais mis à la place de la progression d'avant
                ECHECS.add(u);
                try {
                    Files.deleteIfExists(tmp);
                } catch (IOException ignore) {
                    // il sera écrasé par la prochaine écriture
                }
                throw ex;
            }
            try {
                Files.move(tmp, f, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
            } catch (IOException ex) {
                // renommage atomique impossible ici : le fichier, écrit en entier, est mis à la place autrement
                try {
                    Files.move(tmp, f, StandardCopyOption.REPLACE_EXISTING);
                } catch (IOException ex2) {
                    ECHECS.add(u);
                    throw ex2;
                }
            }
        });
    }
}
