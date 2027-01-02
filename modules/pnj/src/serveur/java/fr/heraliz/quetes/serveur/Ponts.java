package fr.heraliz.quetes.serveur;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.logging.LogUtils;
import fr.heraliz.quetes.Texte;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.fml.loading.FMLPaths;
import org.slf4j.Logger;

import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;

/**
 * Liens avec nos autres mods, tous FACULTATIFS (réflexion : le mod de quêtes démarre sans eux) :
 * <ul>
 *    <li>hérals : {@code fr.heralisz.economie.api.EconomieApi} (clansetbases) ;</li>
 *    <li>rareté d'un objet : {@code fr.heraliz.loot.RaretesObjets.de(ItemStack)} (HeraliZ Loot) ;</li>
 *    <li>famille d'une arme TaCZ (« pompe », « fusil_556 »...) : {@code config/heraliz_tactique/armes.json} (écrit par
 *    outils/equilibrage_armes.py) ;</li>
 *    <li>usure d'une arme : étiquette {@code HzUsureEtat} de HeraliZ Utils (millièmes, absente = neuve) ;</li>
 *    <li>rareté des composants et objets de valeur : la rareté Minecraft {@code HERALIZ_*} de HeraliZ Composants ;</li>
 *    <li>frappes aériennes en cours d'un joueur : {@code fr.heraliz.airstrike.strike.StrikeManager.countActive(UUID)} ;</li>
 *    <li>joueur à terre : {@code fr.heraliz.reanimation.core.Downed.isDowned(Entity)} (Réanimation) ;</li>
 *    <li>tutoriel des bases : {@code fr.heraliz.crac.bases.TutorielApi} (CRac : état, étape de la cabane, lancement) ;</li>
 *    <li>cinématique d'arrivée finie : donnée persistante {@code heraliz_cinematique_finie} de HeraliZ Utils ;</li>
 *    <li>joueur connecté sur AuthMe : {@code fr.heraliz.grades.serveur.GradesApi.authentifie} (HeraliZ Grades) ;</li>
 *    <li>repère d'un recycleur de la carte sur la carte du monde : {@code fr.heraliz.carte.api.RecycleursApi.signaler}
 *    (HeraliZ Carte, 19/11).</li>
 * </ul>
 */
final class Ponts {
    private static final Logger LOG = LogUtils.getLogger();
    private static Method sauverJoueur, exemplaireBon;
    private static boolean exemplaireAbsent;

    /**
     * 25/10 (audit) : un objet que le marchand remet (achat, échange) est un exemplaire neuf s'il s'agit d'un bon de
     * HeraliZ Grades ({@code fr.heraliz.grades.bon.Bon.exemplaire}) : sinon tous les bons vendus porteraient le même
     * identifiant et seul le premier acheteur pourrait s'en servir. Sans HeraliZ Grades : rien.
     */
    static void exemplaire(ItemStack s, String source) {
        if (exemplaireAbsent || s.isEmpty()) return;
        try {
            if (exemplaireBon == null) {
                exemplaireBon = Class.forName("fr.heraliz.grades.bon.Bon").getMethod("exemplaire", ItemStack.class, String.class);
            }
            exemplaireBon.invoke(null, s, source);
        } catch (ClassNotFoundException | NoSuchMethodException e) {
            exemplaireAbsent = true;
        } catch (Exception e) {
            LOG.error("[heraliz_quetes] bon : exemplaire impossible", e);
        }
    }

    private static Method betaFacteur;
    private static boolean betaAbsent;

    /**
     * Économie de la bêta (03/11, réglage [beta] de HeraliZ Loot, {@code fr.heraliz.loot.EconomieBeta.facteur}) : facteur
     * « achat », « rachat », « recyclage » ou « quetes » en cours ; 1 sans HeraliZ Loot ou bêta coupée. Relu au plus une
     * fois par seconde et par clé (le recycleur de la carte le demande à chaque tick quand il travaille).
     */
    static double beta(String cle) {
        long t = System.currentTimeMillis();
        double[] c = BETA.get(cle);
        if (c != null && t >= (long) c[1] && t - (long) c[1] < 1000) return c[0];
        double v = lireBeta(cle);
        BETA.put(cle, new double[]{v, t});
        return v;
    }

    private static final Map<String, double[]> BETA = new java.util.concurrent.ConcurrentHashMap<>();

    private static double lireBeta(String cle) {
        if (betaAbsent) return 1.0;
        try {
            if (betaFacteur == null) betaFacteur = Class.forName("fr.heraliz.loot.EconomieBeta").getMethod("facteur", String.class);
            Object v = betaFacteur.invoke(null, cle);
            return v instanceof Double d && d > 0 ? d : 1.0;
        } catch (ClassNotFoundException | NoSuchMethodException | LinkageError e) {
            betaAbsent = true;
            LOG.info("[heraliz_quetes] économie de la bêta absente (HeraliZ Loot) : prix et recycleur normaux");
            return 1.0;
        } catch (Exception e) {
            return 1.0;
        }
    }

    // 18/11 (quêtes de Varga trouvées dans les caisses) : salles à carte de HeraliZ Bunker, zones dangereuses de HeraliZ
    // Décors ; cherchées une fois ; mod absent : aucune salle, aucune zone (journal du serveur)
    private static java.lang.reflect.Method salleIci, zoneNiveau;
    private static boolean salleCherchee, zoneCherchee;

    /** Couleur de la salle à carte où se tient le joueur (« verte », « bleue », « rouge ») ; "" : aucune. */
    static String salleIci(ServerPlayer p) {
        if (!salleCherchee) {
            salleCherchee = true;
            try {
                salleIci = Class.forName("fr.heralisz.bunker.serveur.salle.SallesMonde").getMethod("couleurIci", ServerPlayer.class);
            } catch (ReflectiveOperationException | LinkageError ex) {
                LOG.warn("[heraliz_quetes] salles à carte de HeraliZ Bunker introuvables : « entrer dans une salle » ne se valide pas ({})", ex.toString());
            }
        }
        if (salleIci == null) return "";
        try {
            return salleIci.invoke(null, p) instanceof String s ? s : "";
        } catch (ReflectiveOperationException | RuntimeException ex) {
            return "";
        }
    }

    /**
     * Au moins une salle à carte de cette couleur (« verte », « bleue », « rouge ») existe (HeraliZ Bunker, {@code /salle
     * creer}) ; lu dans ce que la liste des salles de chaque monde sauvegarde ({@code SallesMonde.get(monde).save}), seulement
     * quand un joueur demande une quête et au démarrage. Faux sans HeraliZ Bunker (« entrer dans une salle » ne se valide
     * alors jamais) ; vrai si on ne peut pas le savoir : la quête reste proposée.
     */
    static boolean salleExiste(String couleur) {
        if (Moteur.serveur == null) return true;
        try {
            Method liste = Class.forName("fr.heralisz.bunker.serveur.salle.SallesMonde").getMethod("get", net.minecraft.server.level.ServerLevel.class);
            for (net.minecraft.server.level.ServerLevel l : Moteur.serveur.getAllLevels()) {
                if (!(liste.invoke(null, l) instanceof net.minecraft.world.level.saveddata.SavedData salles)) return true;
                for (Tag x : salles.save(new CompoundTag()).getList("Salles", Tag.TAG_COMPOUND)) {
                    String niveau = x instanceof CompoundTag c ? c.getString("Niveau") : "";
                    // mêmes couleurs que SallesMonde.couleurIci
                    if (couleur.equals(niveau.equals("GREEN") ? "verte" : niveau.equals("BLUE") ? "bleue" : "rouge")) return true;
                }
            }
            return false;
        } catch (ClassNotFoundException ex) {
            return false;
        } catch (ReflectiveOperationException | LinkageError | RuntimeException ex) {
            LOG.warn("[heraliz_quetes] liste des salles à carte illisible ({})", ex.toString());
            return true;
        }
    }

    /** Niveau (0 : dehors) de la zone dangereuse de ce genre (« gaz », « radiation », « froid ») en ce point de la carte. */
    static float zoneDanger(String genre, net.minecraft.core.BlockPos pos) {
        if (!zoneCherchee) {
            zoneCherchee = true;
            try {
                zoneNiveau = Class.forName("fr.heraliz.decors.serveur.ZonesServeur").getMethod("niveauZone", String.class, double.class,
                        double.class, double.class);
            } catch (ReflectiveOperationException | LinkageError ex) {
                LOG.warn("[heraliz_quetes] zones dangereuses de HeraliZ Décors introuvables : rien ne se trouve « dans une zone » ({})", ex.toString());
            }
        }
        if (zoneNiveau == null) return 0f;
        try {
            return zoneNiveau.invoke(null, genre, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5) instanceof Float f ? f : 0f;
        } catch (ReflectiveOperationException | RuntimeException ex) {
            return 0f;
        }
    }

    /**
     * Nombre de zones dangereuses de ce genre sur la carte (HeraliZ Décors, {@code ZonesServeur.nombreZones}, 19/11) ; -1 si
     * on ne peut pas le savoir (mod absent ou trop ancien). Contrôle du démarrage seulement ({@link Moteur#verifierZonesDanger}).
     */
    static int nombreZones(String genre) {
        try {
            return Class.forName("fr.heraliz.decors.serveur.ZonesServeur").getMethod("nombreZones", String.class)
                    .invoke(null, genre) instanceof Integer n ? n : -1;
        } catch (ReflectiveOperationException | LinkageError | RuntimeException ex) {
            return -1;
        }
    }

    /** Prix d'achat chez un marchand avec l'économie de la bêta : prix x facteur « achat », arrondi, 1 héral au moins. */
    static long prixAchat(long prix) {
        if (prix <= 0) return prix;
        double f = beta("achat");
        return f == 1.0 ? prix : Math.max(1, Math.round(prix * f));
    }

    /**
     * Sauvegarde tout de suite le joueur ({@code PlayerList.save}, protégée : par réflexion, nom SRG {@code m_6765_}),
     * après un échange d'objets contre des hérals (vente, quête payée) : un arrêt brutal du serveur ne peut plus rendre
     * les objets ET garder l'argent (les joueurs ne sont sinon écrits que toutes les 5 min). Sert aussi au recycleur de la
     * carte (31/10) : un objet déposé quitte la sauvegarde du joueur AVANT d'entrer dans celle de la machine. Si la
     * réflexion échoue, tous les joueurs sont sauvegardés.
     */
    static void sauverJoueur(ServerPlayer p) {
        if (p.getServer() == null) return;
        try {
            if (sauverJoueur == null) {
                sauverJoueur = net.minecraftforge.fml.util.ObfuscationReflectionHelper.findMethod(
                        net.minecraft.server.players.PlayerList.class, "m_6765_", ServerPlayer.class);
            }
            sauverJoueur.invoke(p.getServer().getPlayerList(), p);
        } catch (Exception e) {
            LOG.error("[heraliz_quetes] sauvegarde de {} impossible, sauvegarde de tous les joueurs", p.getGameProfile().getName(), e);
            p.getServer().getPlayerList().saveAll();
        }
    }
    static final List<String> RARETES = List.of("commun", "peu_commun", "rare", "epique", "legendaire", "unique");
    /** Raretés de HeraliZ Composants, dans le même ordre (Mythique = le 6e rang, comme Unique). */
    private static final List<String> RARETES_COMPOSANTS = List.of("HERALIZ_COMMON", "HERALIZ_UNCOMMON", "HERALIZ_RARE",
            "HERALIZ_EPIC", "HERALIZ_LEGENDARY", "HERALIZ_MYTHIC");

    private Ponts() {
    }

    // ------------------------------------------------------------------ hérals
    private static Class<?> eco;
    private static boolean ecoAbsente;

    private static Class<?> eco() {
        if (eco == null && !ecoAbsente) {
            try {
                eco = Class.forName("fr.heralisz.economie.api.EconomieApi");
            } catch (Throwable t) {
                ecoAbsente = true;
                LOG.warn("[heraliz_quetes] HeraliZ Économie absente : les récompenses en hérals ne seront pas versées");
            }
        }
        return eco;
    }

    /**
     * Méthodes de l'économie, cherchées une seule fois (02/11, audit mods-3 §13 : avant, recherchées à chaque appel).
     * Null tant qu'elles ne sont pas trouvées (économie absente).
     */
    private static java.lang.reflect.Method mDisponible, mDeposer, mSolde, mRetirer;

    private static boolean methodes() {
        if (mRetirer != null) return true;
        Class<?> c = eco();
        if (c == null) return false;
        try {
            mDisponible = c.getMethod("disponible");
            mDeposer = c.getMethod("deposer", UUID.class, long.class, String.class);
            mSolde = c.getMethod("solde", UUID.class);
            mRetirer = c.getMethod("retirer", UUID.class, long.class, String.class);
            return true;
        } catch (Throwable t) {
            LOG.warn("[heraliz_quetes] HeraliZ Économie : méthodes introuvables ({})", t.toString());
            mRetirer = null;
            return false;
        }
    }

    static boolean economie() {
        if (!methodes()) return false;
        try {
            return (boolean) mDisponible.invoke(null);
        } catch (Throwable t) {
            return false;
        }
    }

    static boolean deposer(UUID joueur, long montant, String motif) {
        if (montant <= 0 || !methodes()) return false;
        try {
            if (!(boolean) mDisponible.invoke(null)) return false;
            mDeposer.invoke(null, joueur, montant, motif);
            return true;
        } catch (Throwable t) {
            LOG.error("[heraliz_quetes] versement de {} hérals à {} : {}", montant, joueur, t.toString());
            return false;
        }
    }

    private static java.lang.reflect.Method sauvegarde;

    /**
     * Met tout de suite les comptes changés sur le disque (02/11, audit mods-3 §12 b : vente à Mila, quête de Varga
     * payée). À appeler APRÈS avoir enregistré le joueur (sans les objets vendus, quête finie) : un plantage entre les
     * deux perd les hérals, il ne copie jamais. Économie absente ou en échec : rien (l'autosave de 60 s suit).
     */
    static void sauvegarderEconomie() {
        Class<?> c = eco();
        if (c == null) return;
        try {
            if (sauvegarde == null) sauvegarde = c.getMethod("sauvegarderMaintenant");
            sauvegarde.invoke(null);
        } catch (Throwable t) {
            LOG.warn("[heraliz_quetes] sauvegarde des hérals impossible : {}", t.toString());
        }
    }

    static long solde(UUID joueur) {
        if (!methodes()) return 0;
        try {
            return (long) mSolde.invoke(null, joueur);
        } catch (Throwable t) {
            return 0;
        }
    }

    static boolean retirer(UUID joueur, long montant, String motif) {
        if (montant <= 0 || !methodes()) return false;
        try {
            if (!(boolean) mDisponible.invoke(null)) return false;
            return (boolean) mRetirer.invoke(null, joueur, montant, motif);
        } catch (Throwable t) {
            return false;
        }
    }

    private static java.lang.reflect.Method mMax;
    private static boolean mMaxCherche;

    /** Plafond d'un compte de l'économie ({@code EconomieApi.maxSolde}, 10 000 000 hérals à l'origine) ; -1 s'il ne se lit pas. */
    static long plafond() {
        if (!mMaxCherche) {
            mMaxCherche = true;
            Class<?> c = eco();
            try {
                mMax = c == null ? null : c.getMethod("maxSolde");
            } catch (Throwable t) {
                mMax = null;
            }
        }
        if (mMax == null) return -1;
        try {
            return (long) mMax.invoke(null);
        } catch (Throwable t) {
            return -1;
        }
    }

    /**
     * Ce que le compte de ce joueur peut encore recevoir avant le plafond (21/11, validation de l'audit : l'économie coupe
     * sans rien dire un dépôt qui le dépasserait ; Mila, les quêtes et les recycleurs regardent donc la place AVANT de
     * prendre quoi que ce soit). Long.MAX_VALUE si l'économie ne le dit pas (absente : rien n'est versé de toute façon).
     */
    static long place(UUID joueur) {
        long max = plafond();
        if (max < 0 || !methodes()) return Long.MAX_VALUE;
        try {
            return Math.max(0L, max - (long) mSolde.invoke(null, joueur));
        } catch (Throwable t) {
            return Long.MAX_VALUE;
        }
    }

    /** « 1 500 » (séparateur des milliers du serveur). */
    static String nombre(long v) {
        String s = Long.toString(Math.abs(v));
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            if (i > 0 && (s.length() - i) % 3 == 0) b.append(' ');
            b.append(s.charAt(i));
        }
        return (v < 0 ? "-" : "") + b;
    }

    // ------------------------------------------------------------------ raretés
    private static Method rarete;
    private static boolean rareteAbsente;

    /** Rang de rareté de l'objet (0 Commun ... 5 Unique), -1 si aucune ou si HeraliZ Loot est absent. */
    static int rarete(ItemStack s) {
        int c = RARETES_COMPOSANTS.indexOf(s.getRarity().name());
        if (c >= 0) return c;
        if (rareteAbsente) return -1;
        try {
            if (rarete == null) rarete = Class.forName("fr.heraliz.loot.RaretesObjets").getMethod("de", ItemStack.class);
            Object r = rarete.invoke(null, s);
            return r instanceof Enum<?> e ? e.ordinal() : -1;
        } catch (Throwable t) {
            rareteAbsente = true;
            return -1;
        }
    }

    static int rangRarete(String id) {
        if (id == null) return -1;
        String r = id.toLowerCase(Locale.ROOT);
        return r.equals("mythique") ? 5 : RARETES.indexOf(r);
    }

    /**
     * « tete » (casque), « corps » (gilet, veste, combinaison), « tete_ou_corps ». Armure Minecraft, ou pièce de
     * l'Armurerie (interface {@code fr.heraliz.armory.item.PieceItem} : les gilets se portent dans un emplacement Curios).
     */
    static boolean armure(ItemStack s, String voulu) {
        String piece = piece(s);
        boolean tete = piece != null ? piece.equals("head")
                : s.getItem() instanceof ArmorItem a && a.getType() == ArmorItem.Type.HELMET;
        boolean corps = piece != null ? piece.equals("vest") || piece.equals("chest") || piece.equals("suit")
                : s.getItem() instanceof ArmorItem a && a.getType() == ArmorItem.Type.CHESTPLATE;
        return switch (voulu.toLowerCase(Locale.ROOT)) {
            case "tete" -> tete;
            case "corps" -> corps;
            case "tete_ou_corps" -> tete || corps;
            default -> piece != null || s.getItem() instanceof ArmorItem;
        };
    }

    private static Class<?> pieceItem;
    private static Method pieceDef, pieceNom;
    private static boolean armurerieAbsente;

    /** Genre d'une pièce de l'Armurerie (« head », « vest », « chest »...), null pour un autre objet. */
    static String piece(ItemStack s) {
        if (armurerieAbsente || s.isEmpty()) return null;
        try {
            if (pieceItem == null) {
                pieceItem = Class.forName("fr.heraliz.armory.item.PieceItem");
                pieceDef = pieceItem.getMethod("def");
                pieceNom = Class.forName("fr.heraliz.armory.armor.PieceDef").getMethod("piece");
            }
            if (!pieceItem.isInstance(s.getItem())) return null;
            return (String) pieceNom.invoke(pieceDef.invoke(s.getItem()));
        } catch (Throwable t) {
            armurerieAbsente = true;
            return null;
        }
    }

    private static Method curiosInventaire, curiosPortes;
    private static boolean curiosAbsent;

    /** Objets portés dans les emplacements Curios (gilet, masque, sac...) ; vide sans Curios. */
    static List<ItemStack> curios(Player p) {
        List<ItemStack> l = new java.util.ArrayList<>();
        if (curiosAbsent) return l;
        try {
            if (curiosInventaire == null) {
                curiosInventaire = Class.forName("top.theillusivec4.curios.api.CuriosApi")
                        .getMethod("getCuriosInventory", net.minecraft.world.entity.LivingEntity.class);
            }
            var lo = (net.minecraftforge.common.util.LazyOptional<?>) curiosInventaire.invoke(null, p);
            Object h = lo.resolve().orElse(null);
            if (h == null) return l;
            if (curiosPortes == null) curiosPortes = Class.forName("top.theillusivec4.curios.api.type.capability.ICuriosItemHandler")
                    .getMethod("getEquippedCurios");
            var portes = (net.minecraftforge.items.IItemHandler) curiosPortes.invoke(h);
            for (int i = 0; i < portes.getSlots(); i++) l.add(portes.getStackInSlot(i));
        } catch (Throwable t) {
            curiosAbsent = true;
            LOG.warn("[heraliz_quetes] Curios absent ou différent ({}) : « montrer » ne regarde pas ses emplacements", t.toString());
        }
        return l;
    }

    // ------------------------------------------------------------------ frappes aériennes, joueurs à terre
    private static Method frappes;
    private static boolean frappesAbsentes;

    /** Frappes aériennes en cours appelées par ce joueur ; -1 si Airstrike est absent. */
    static int frappes(UUID joueur) {
        if (frappesAbsentes) return -1;
        try {
            if (frappes == null) frappes = Class.forName("fr.heraliz.airstrike.strike.StrikeManager").getMethod("countActive", UUID.class);
            return (int) frappes.invoke(null, joueur);
        } catch (Throwable t) {
            frappesAbsentes = true;
            LOG.warn("[heraliz_quetes] Airstrike absent ou différent ({}) : les étapes « frappe » n'avanceront pas", t.toString());
            return -1;
        }
    }

    private static Method aTerre;
    private static boolean aTerreAbsent;
    /** Après une erreur de lecture : pas de nouvel essai avant cette heure (ms) ; délai doublé à chaque erreur d'affilée. */
    private static long aTerreReprise, aTerreDelai;
    private static final long A_TERRE_DELAI_MIN = 1_000L, A_TERRE_DELAI_MAX = 300_000L;

    /**
     * Joueur à terre (Réanimation) : marchands, recycleurs, étapes « executer ». Réanimation absente (classe ou méthode
     * introuvable) : jamais à terre, pour de bon. 19/11 (audit) : une erreur pendant la lecture ne coupe plus la détection
     * jusqu'au redémarrage : nouvel essai après 1 s, puis 2, 4… (5 min au plus), délai remis à zéro dès qu'une lecture marche.
     */
    static boolean aTerre(Entity e) {
        if (aTerreAbsent || e == null) return false;
        if (aTerreReprise != 0 && System.currentTimeMillis() < aTerreReprise) return false;
        Method m = aTerre;
        if (m == null) {
            try {
                m = aTerre = Class.forName("fr.heraliz.reanimation.core.Downed").getMethod("isDowned", Entity.class);
            } catch (ReflectiveOperationException | LinkageError | RuntimeException t) {
                aTerreAbsent = true;
                LOG.warn("[heraliz_quetes] Réanimation absente ou différente ({}) : personne n'est vu à terre (marchands, recycleurs, "
                        + "étapes « executer »)", t.toString());
                return false;
            }
        }
        try {
            boolean r = (boolean) m.invoke(null, e);
            if (aTerreDelai != 0) {
                aTerreDelai = aTerreReprise = 0;
                LOG.info("[heraliz_quetes] lecture « à terre » de Réanimation de nouveau en marche");
            }
            return r;
        } catch (Throwable t) {
            aTerreDelai = aTerreDelai == 0 ? A_TERRE_DELAI_MIN : Math.min(A_TERRE_DELAI_MAX, aTerreDelai * 2);
            aTerreReprise = System.currentTimeMillis() + aTerreDelai;
            Throwable cause = t instanceof java.lang.reflect.InvocationTargetException && t.getCause() != null ? t.getCause() : t;
            LOG.warn("[heraliz_quetes] lecture « à terre » de Réanimation en erreur ({}) : nouvel essai dans {} s", cause.toString(),
                    aTerreDelai / 1000);
            return false;
        }
    }

    /** Le joueur a-t-il ouvert la table de fabrication de TaCZ (Table d'armurier) ? */
    static boolean tableArmes(Player p) {
        return p.containerMenu != null && p.containerMenu.getClass().getName().equals("com.tacz.guns.inventory.GunSmithTableMenu");
    }

    /** Nombre d'armes TaCZ (couteaux exclus) dans l'inventaire. */
    static int armes(Player p) {
        int n = 0;
        for (ItemStack s : p.getInventory().items) {
            String g = gunId(s);
            if (g != null && !couteau(s)) n += s.getCount();
        }
        return n;
    }

    // ------------------------------------------------------------------ armes TaCZ
    private static Map<String, String> familles;

    static void relireArmes() {
        Map<String, String> m = new HashMap<>();
        Path f = FMLPaths.CONFIGDIR.get().resolve("heraliz_tactique").resolve("armes.json");
        try {
            if (Files.exists(f)) {
                JsonObject o = JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject();
                if (o.has("armes") && o.get("armes").isJsonObject()) {
                    for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("armes").entrySet()) {
                        if (e.getValue().isJsonObject()) m.put(e.getKey(), Defs.chaine(e.getValue().getAsJsonObject(), "famille", ""));
                    }
                }
            }
        } catch (Exception ex) {
            LOG.warn("[heraliz_quetes] lecture de {} : {}", f, ex.getMessage());
        }
        familles = m;
    }

    /** Identifiant d'arme TaCZ (« tacz:ak47 ») ou null. */
    static String gunId(ItemStack s) {
        CompoundTag t = s.getTag();
        return t != null && t.contains("GunId", Tag.TAG_STRING) ? t.getString("GunId") : null;
    }

    /** Étiquettes où le mod tactique range le vrai nom de ses objets (soins, grenades, armes de mêlée). */
    private static final String[] IDS_TACTIQUE = {"ConsumableId", "ThrowableId", "MeleeWeaponId"};

    /**
     * Nom « logique » d'un objet du mod tactique : tous ses soins sont le même objet Minecraft
     * ({@code heralisz_tactical:consumable}), leur vrai nom ({@code heralisz_heal:carfak}...) est dans leurs données. Null
     * pour un autre objet.
     */
    static String idTactique(ItemStack s) {
        CompoundTag t = s.getTag();
        if (t == null) return null;
        for (String k : IDS_TACTIQUE) if (t.contains(k, Tag.TAG_STRING)) return t.getString(k);
        return null;
    }

    private static Method estCouteau;
    private static boolean estCouteauAbsent;

    /**
     * Couteau TaCZ : arme dont la fiche technique est arkaniaz:knife_data, comme le mod tactique la reconnaît pour ses coups
     * de mêlée ({@code fr.heraliz.tactique.onglets.Couteaux.estCouteau}, par réflexion) ; à défaut, d'après le nom.
     */
    static boolean couteau(ItemStack s) {
        String g = gunId(s);
        if (g == null) return false;
        if (!estCouteauAbsent) {
            try {
                if (estCouteau == null) {
                    estCouteau = Class.forName("fr.heraliz.tactique.onglets.Couteaux").getMethod("estCouteau", ItemStack.class);
                }
                if ((boolean) estCouteau.invoke(null, s)) return true;
            } catch (Throwable t) {
                estCouteauAbsent = true;
            }
        }
        String p = g.toLowerCase(Locale.ROOT);
        String nom = p.substring(p.indexOf(':') + 1);
        return p.contains("knife") || p.contains("karambit") || p.contains("butterfly") || p.contains("bayonet")
                || nom.equals("m9") || nom.startsWith("m9_");
    }

    static String famille(String gunId) {
        if (gunId == null) return "";
        if (familles == null) relireArmes();
        return familles.getOrDefault(gunId, "");
    }

    static boolean silencieux(ItemStack s) {
        CompoundTag t = s.getTag();
        if (t == null || !t.contains("AttachmentMUZZLE")) return false;
        String m = t.get("AttachmentMUZZLE").toString().toLowerCase(Locale.ROOT);
        // 24/10 : aussi les silencieux aux noms sans « silence » (liste PORTEES de outils/silencieux.py)
        return m.contains("silencer") || m.contains("suppressor") || m.contains("silence") || m.contains("muzzle_s_")
                || m.contains("supressed") || m.contains("sr25s") || m.contains("deagle_golden_long_barrel");
    }

    /** Un vêtement, une armure, un sac ou une arme (arme à feu, ou tout ce qui frappe plus fort que la main) : « Tout vendre » demande avant (26/12). */
    static boolean tenueOuArme(ItemStack s) {
        if (s.isEmpty()) return false;
        if (s.getItem() instanceof net.minecraft.world.item.ArmorItem || gunId(s) != null) return true;
        net.minecraft.resources.ResourceLocation id = net.minecraftforge.registries.ForgeRegistries.ITEMS.getKey(s.getItem());
        if (id != null && (id.getNamespace().equals("heraliz_armory") || id.getNamespace().equals("backpacked") || id.getPath().equals("melee"))) return true;
        return s.getAttributeModifiers(net.minecraft.world.entity.EquipmentSlot.MAINHAND)
                .containsKey(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE);
    }

    /**
     * L'arme correspond-elle ? « feu » (toute arme TaCZ sauf couteaux), « melee » (mains nues, arme de mêlée, couteau),
     * « couteau », ou le début d'une famille (« pompe », « fusil », « precision », « pistolet », « smg »...).
     */
    static boolean arme(ItemStack main, String voulu) {
        if (voulu == null || voulu.isEmpty()) return true;
        String g = gunId(main);
        return switch (voulu.toLowerCase(Locale.ROOT)) {
            case "feu" -> g != null && !couteau(main);
            case "melee" -> g == null || couteau(main);
            case "couteau" -> couteau(main);
            default -> g != null && famille(g).startsWith(voulu.toLowerCase(Locale.ROOT));
        };
    }

    /** Usure de l'arme en pour cent (100 = neuve) ; 100 si ce n'est pas une arme. */
    static int usure(ItemStack s) {
        CompoundTag t = s.getTag();
        if (t == null || gunId(s) == null || !t.contains("HzUsureEtat", Tag.TAG_ANY_NUMERIC)) return 100;
        return Math.max(0, Math.min(100, t.getInt("HzUsureEtat") / 10));
    }

    // ------------------------------------------------------------------ tutoriel des bases (CRac)
    private static Method tutoEtat, tutoProgression, tutoLancer, tutoEtapes, tutoJours, tutoSas, tutoFiche, tutoQuitter;
    private static boolean tutoAbsent;

    private static boolean tuto() {
        if (tutoAbsent) return false;
        if (tutoEtat != null) return true;
        try {
            Class<?> c = Class.forName("fr.heraliz.crac.bases.TutorielApi");
            tutoEtat = c.getMethod("etat", ServerPlayer.class);
            tutoProgression = c.getMethod("progression", ServerPlayer.class);
            tutoLancer = c.getMethod("lancer", ServerPlayer.class);
            try {
                tutoEtapes = c.getMethod("etapes");
                tutoJours = c.getMethod("joursProtection");
            } catch (NoSuchMethodException ancien) {
                tutoEtapes = tutoJours = null;   // CRac 1.7 : 6 étapes, 4 jours
            }
            try {
                tutoFiche = c.getMethod("ficheBase", ServerPlayer.class);
            } catch (NoSuchMethodException ancien) {
                tutoFiche = null;   // avant CRac 1.13 : pas de fiche technique des bases
            }
            try {
                tutoSas = c.getMethod("sas", ServerPlayer.class);
            } catch (NoSuchMethodException ancien) {
                tutoSas = null;   // avant CRac 1.8.4 : pas de sas posé par Varga
            }
            try {
                tutoQuitter = c.getMethod("quitter", ServerPlayer.class);
            } catch (NoSuchMethodException ancien) {
                tutoQuitter = null;   // avant CRac 1.38.4 : le joueur ne peut pas quitter le tutoriel
            }
            return true;
        } catch (Throwable t) {
            tutoAbsent = true;
            LOG.warn("[heraliz_quetes] CRac absent ou différent ({}) : pas de tutoriel des bases par le Commandant Varga", t.toString());
            return false;
        }
    }

    /** -1 : pas de tutoriel (CRac absent, monde des bases absent) ; 0 : à faire ; 1 : kit reçu ; 2 : en cours ; 3 : fini. */
    static int tutoEtat(ServerPlayer p) {
        if (!tuto()) return -1;
        try {
            return (int) tutoEtat.invoke(null, p);
        } catch (Throwable t) {
            return -1;
        }
    }

    /** Nombre d'étapes de la cabane du tutoriel (CRac 1.8 : 9). */
    static int tutoEtapes() {
        if (!tuto() || tutoEtapes == null) return 6;
        try {
            return (int) tutoEtapes.invoke(null);
        } catch (Throwable t) {
            return 6;
        }
    }

    /** Varga vient de poser le sas (2e porte) devant la cabane de ce joueur. */
    static boolean tutoSas(ServerPlayer p) {
        if (!tuto() || tutoSas == null) return false;
        try {
            return (boolean) tutoSas.invoke(null, p);
        } catch (Throwable t) {
            return false;
        }
    }

    private static Method hdvOuvrir;

    /** Hôtel des ventes de HeraliZ Grades ({@code HdvApi.ouvrir}, par réflexion) ; sans le mod : rien. */
    static void hdv(ServerPlayer p) {
        try {
            if (hdvOuvrir == null) hdvOuvrir = Class.forName("fr.heraliz.grades.serveur.HdvApi").getMethod("ouvrir", ServerPlayer.class);
            hdvOuvrir.invoke(null, p);
        } catch (ReflectiveOperationException | LinkageError e) {
            LOG.warn("[heraliz_quetes] hôtel des ventes indisponible ({})", e.toString());
        }
    }

    /** Le joueur quitte le tutoriel des bases de CRac (18/11) ; false si impossible ou déjà fini. */
    static boolean tutoQuitter(ServerPlayer p) {
        if (!tuto() || tutoQuitter == null) return false;
        try {
            return (boolean) tutoQuitter.invoke(null, p);
        } catch (Throwable t) {
            LOG.warn("[heraliz_quetes] tutoriel des bases : sortie impossible ({})", t.toString());
            return false;
        }
    }

    private static Method terrains;
    private static boolean terrainsCherches;

    /** Terrains de clan libres sur la carte ; 0 sans eux. */
    static int terrainsLibres(ServerPlayer p) {
        return terrains(p, 0);
    }

    /** Le clan du joueur a son terrain ; toujours faux avec les bases façon Rust. */
    static boolean aUnTerrain(ServerPlayer p) {
        return fr.heraliz.noyau.api.SystemeBases.terrains() && terrains(p, 1) > 0;
    }

    /** Nombre de terrains dans cet état (CRac, {@code BaseCracApi.terrains} : 0 libre, 1 à son clan, 2 pris). */
    private static int terrains(ServerPlayer p, int etat) {
        try {
            if (!terrainsCherches) {
                terrainsCherches = true;
                terrains = Class.forName("fr.heraliz.crac.api.BaseCracApi").getMethod("terrains", net.minecraft.server.MinecraftServer.class, java.util.UUID.class);
            }
            int[] l = terrains == null ? null : (int[]) terrains.invoke(null, p.server, p.getUUID());
            int n = 0;
            for (int i = 2; l != null && i < l.length; i += 3) if (l[i] == etat) n++;
            return n;
        } catch (ReflectiveOperationException | LinkageError e) {
            return 0;
        }
    }

    /** Ouvre la fiche technique des bases de CRac (/base info) chez le joueur ; false si impossible. */
    static boolean tutoFiche(ServerPlayer p) {
        if (!tuto() || tutoFiche == null) return false;
        try {
            tutoFiche.invoke(null, p);
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    /** Jours de protection de la base à la fin du tutoriel (réglage de CRac). */
    static int tutoJours() {
        if (!tuto() || tutoJours == null) return 4;
        try {
            return (int) tutoJours.invoke(null);
        } catch (Throwable t) {
            return 4;
        }
    }

    /** {étape 1 à N (N + 1 = tout est fait), fait, total} de la cabane du tutoriel ; {0, 0, 0} hors du monde des bases. */
    static int[] tutoProgression(ServerPlayer p) {
        if (!tuto()) return new int[]{0, 0, 0};
        try {
            return (int[]) tutoProgression.invoke(null, p);
        } catch (Throwable t) {
            return new int[]{0, 0, 0};
        }
    }

    static boolean tutoLancer(ServerPlayer p) {
        if (!tuto()) return false;
        try {
            return (boolean) tutoLancer.invoke(null, p);
        } catch (Throwable t) {
            LOG.error("[heraliz_quetes] lancement du tutoriel des bases impossible", t);
            return false;
        }
    }

    /** La cinématique d'arrivée de HeraliZ Utils est finie (vue ou passée) ; vrai sans HeraliZ Utils. */
    static boolean cinematiqueFinie(Player p) {
        if (!net.minecraftforge.fml.ModList.get().isLoaded("heralisz_utils")) return true;
        CompoundTag root = p.getPersistentData();
        return root.getCompound(Player.PERSISTED_NBT_TAG).getBoolean("heraliz_cinematique_finie");
    }

    /**
     * Nom d'un objet pour un message au joueur (03/11, retour du propriétaire : « item.tacz.modern_kinetic_gun » écrit
     * dans le chat) : l'aide unique du noyau ({@link fr.heraliz.noyau.api.NomsObjets} : vrai nom d'une arme, d'une munition
     * ou d'un accessoire de TaCZ, nom donné, sinon le nom habituel), changée en {@link Texte} traduit chez le joueur.
     */
    static Texte texteObjet(ItemStack s) {
        if (s == null || s.isEmpty()) return Texte.VIDE;
        return Texte.de(fr.heraliz.noyau.api.NomsObjets.nom(s));
    }

    private static Method authentifie;
    private static boolean authentifieCherche;

    /**
     * Joueur connecté sur AuthMe (/login fait), d'après HeraliZ Grades
     * ({@code fr.heraliz.grades.serveur.GradesApi.authentifie}). Faux si Grades manque ou ne répond pas : le chat n'est
     * caché (03/11) qu'à un joueur qui n'a plus à taper /login.
     */
    static boolean authentifie(ServerPlayer p) {
        if (!authentifieCherche) {
            authentifieCherche = true;
            try {
                authentifie = Class.forName("fr.heraliz.grades.serveur.GradesApi").getMethod("authentifie", ServerPlayer.class);
            } catch (ReflectiveOperationException | LinkageError e) {
                authentifie = null;
                LOG.warn("[heraliz_quetes] HeraliZ Grades absent ({}) : le chat n'est jamais caché pendant le tutoriel", e.toString());
            }
        }
        if (authentifie == null) return false;
        try {
            return Boolean.TRUE.equals(authentifie.invoke(null, p));
        } catch (ReflectiveOperationException | RuntimeException e) {
            return false;
        }
    }

    private static Method repereCarte;
    private static boolean repereCarteCherche;

    /**
     * Repère d'un recycleur de la carte sur la carte du monde (19/11, demande du propriétaire : « un petit point sur la
     * carte pour chaque recycleur, posé tout seul dès qu'il est posé »). La machine le dit elle-même à HeraliZ Carte
     * ({@code fr.heraliz.carte.api.RecycleursApi.signaler}) : present = posée ou son tronçon vient de se charger, faux =
     * retirée. La carte n'envoie quelque chose aux joueurs que si ça change. Sans HeraliZ Carte : rien.
     */
    static void repereCarte(net.minecraft.server.level.ServerLevel level, net.minecraft.core.BlockPos pos, boolean present) {
        if (!repereCarteCherche) {
            repereCarteCherche = true;
            try {
                repereCarte = Class.forName("fr.heraliz.carte.api.RecycleursApi").getMethod("signaler",
                        net.minecraft.server.level.ServerLevel.class, net.minecraft.core.BlockPos.class, boolean.class);
            } catch (ReflectiveOperationException | LinkageError e) {
                repereCarte = null;
                LOG.warn("[heraliz_quetes] HeraliZ Carte absente ({}) : pas de repère des recycleurs sur la carte du monde", e.toString());
            }
        }
        if (repereCarte == null) return;
        try {
            repereCarte.invoke(null, level, pos, present);
        } catch (ReflectiveOperationException | RuntimeException e) {
            LOG.error("[heraliz_quetes] repère du recycleur de la carte {} : {}", pos, e.toString());
        }
    }
}
