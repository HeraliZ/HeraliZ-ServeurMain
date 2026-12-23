package fr.heraliz.grades.serveur;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonElement;
import com.google.gson.JsonParser;
import com.mojang.logging.LogUtils;
import fr.heraliz.grades.reseau.ReseauBoutique;
import fr.heraliz.grades.reseau.ReseauBoutique.ActionEchange;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.network.PacketDistributor;
import org.slf4j.Logger;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * Échanges entre joueurs (/trade), au spawn seulement : objets et Points Boutique (PB).
 * <p>
 * Pour qu'aucun objet ne puisse être copié ni perdu, rien ne quitte l'inventaire avant la fin : chaque joueur propose
 * des CASES de son inventaire, le serveur note une copie de ce qu'elles contiennent et la recompare à chaque tick (case
 * changée, objet jeté, mort, coffre ouvert… : l'objet sort de l'échange et les deux « Prêt » sautent). Quand les deux
 * sont prêts : 3 s de compte à rebours (tout changement l'arrête), puis exécution en une seule fois, dans un seul tick,
 * suivie d'une sauvegarde de tous les joueurs (sinon une déconnexion puis un plantage pourrait laisser l'objet des deux
 * côtés). Déconnexion, mort, téléportation hors du spawn, plantage avant la fin : rien n'a bougé.
 * <p>
 * PB : un seul des deux en donne (des PB contre des PB n'a pas de sens). Avant l'appel au site, les objets proposés des
 * deux côtés sont mis en dépôt par le serveur (retirés des inventaires, notés sur le disque dans
 * {@code heraliz_grades/echanges_en_cours.json}, joueurs sauvegardés) : plus rien ne peut changer pendant que le site
 * fait passer les PB (taxe de 10 % brûlée). PB passés : chacun reçoit les objets de l'autre ; PB refusés : chacun
 * récupère les siens ; site muet : le dépôt attend la réponse (revérifiée toutes les 30 s, aussi après un redémarrage).
 * On ne reprend donc jamais de PB à celui qui les a reçus (il aurait pu les dépenser entre-temps). Un joueur
 * déconnecté reçoit ses objets à sa prochaine connexion.
 */
public final class EchangeServeur {
    private static final Logger LOG = LogUtils.getLogger();
    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
    private static final long DEMANDE_MS = 60_000, MAX_PB = 100_000_000L;
    private static final int COMPTE_TICKS = 60, CASES_INVENTAIRE = 36;

    private static final class Cote {
        final UUID uuid;
        final String nom;
        final List<Integer> cases = new ArrayList<>();
        final List<ItemStack> copies = new ArrayList<>();
        long pb, solde = -1;
        boolean pret;

        Cote(ServerPlayer p) {
            uuid = p.getUUID();
            nom = p.getGameProfile().getName();
        }
    }

    private static final class Session {
        final Cote a, b;
        int phase, reste;
        String message = "";

        Session(Cote a, Cote b) {
            this.a = a;
            this.b = b;
        }

        Cote de(UUID u) {
            return a.uuid.equals(u) ? a : b;
        }

        Cote autre(UUID u) {
            return a.uuid.equals(u) ? b : a;
        }
    }

    /** Transfert de PB envoyé au site, pas encore conclu, avec les objets mis en dépôt des deux côtés. */
    private static final class Envoi {
        String ref, de, vers;
        long montant, recu;
        // « prepare » (dépôt noté, site pas encore appelé), « envoye », « verifier » (site muet), « passe » / « refuse »
        // (décision connue, livraisons pas encore écrites) ;
        // « annuler » : anciens envois sans dépôt (avant Grades 2.3.1), PB à rendre
        String etat;
        // joueurs A et B de l'échange et leurs objets en dépôt (SNBT) ; null : ancien envoi sans dépôt
        String ua, ub;
        List<String> objetsA, objetsB;
        // heure de l'appel au site (ms) : un « pas fait » n'est cru qu'après 2 min (une requête en retard ne passe plus)
        long envoyeA;
        // joueurs remis à zéro (/wipe) pendant que ce dépôt attendait le site : ils ne reçoivent que leurs objets à vie
        List<String> effaces;
    }

    /** Objets à remettre à un joueur déconnecté, à sa prochaine connexion. */
    private static final class Livraison {
        String uuid, motif;
        List<String> objets = new ArrayList<>();
    }

    private static final class Fichier {
        List<Envoi> envois = new ArrayList<>();
        List<Livraison> livraisons = new ArrayList<>();
    }

    private record Demande(UUID de, long expire) {
    }

    private static final Map<UUID, Session> SESSIONS = new HashMap<>();
    /** Demandes reçues : cible -> (demandeur -> demande). */
    private static final Map<UUID, Map<UUID, Demande>> DEMANDES = new HashMap<>();
    private static final Map<String, Envoi> ENVOIS = new LinkedHashMap<>();
    private static final List<Livraison> LIVRAISONS = new ArrayList<>();
    private static final java.util.Set<String> EN_REPRISE = new java.util.HashSet<>();
    private static MinecraftServer serveur;
    private static Path fichier;
    private static int ticks;

    private EchangeServeur() {
    }

    static void brancher() {
        ReseauBoutique.RECEPTION_ACTION.brancher(r -> action(r.joueur(), r.action()));
    }

    static void demarrer(MinecraftServer srv, Path dossier) {
        serveur = srv;
        SESSIONS.clear();
        DEMANDES.clear();
        ENVOIS.clear();
        LIVRAISONS.clear();
        EN_REPRISE.clear();
        fichier = dossier.resolve("echanges_en_cours.json");
        try {
            if (Files.exists(fichier)) {
                JsonElement racine = JsonParser.parseString(Files.readString(fichier, StandardCharsets.UTF_8));
                // ancien format (avant Grades 2.3.1) : la liste des envois seule
                Fichier f = racine.isJsonArray() ? new Fichier() : GSON.fromJson(racine, Fichier.class);
                if (racine.isJsonArray()) for (JsonElement e : racine.getAsJsonArray()) f.envois.add(GSON.fromJson(e, Envoi.class));
                for (Envoi v : f.envois) {
                    if (v == null || v.ref == null) continue;
                    if ("prepare".equals(v.etat)) {
                        // arrêt entre la note du dépôt et la sauvegarde des joueurs : le site n'a jamais été appelé et
                        // on ne sait pas si les objets étaient encore dans les sauvegardes : rien n'est rendu (pas de
                        // copie possible), contenu gardé dans le journal pour le staff
                        BoutiqueServeur.journal("trade " + v.ref + " interrompu avant l'envoi : dépôt NON rendu, à vérifier à la main : "
                                + v.ua + " " + v.objetsA + " ; " + v.ub + " " + v.objetsB);
                        LOG.error("[grades] trade {} interrompu avant l'envoi au site : objets à vérifier à la main (journal.log)", v.ref);
                        continue;
                    }
                    // serveur arrêté pendant un échange : le site dira si les PB sont passés
                    if ("envoye".equals(v.etat)) v.etat = "verifier";
                    ENVOIS.put(v.ref, v);
                }
                if (f.livraisons != null) for (Livraison l : f.livraisons) if (l != null && l.uuid != null && l.objets != null) LIVRAISONS.add(l);
            }
        } catch (Exception ex) {
            LOG.error("[grades] {} illisible ({}) : échanges en cours NON repris", fichier, ex.toString());
            try {
                Files.copy(fichier, fichier.resolveSibling("echanges_en_cours.illisible." + System.currentTimeMillis()), StandardCopyOption.REPLACE_EXISTING);
            } catch (Exception ignore) {
            }
        }
        if (!ENVOIS.isEmpty()) LOG.warn("[grades] trade : {} transfert(s) de PB à vérifier", ENVOIS.size());
        if (!LIVRAISONS.isEmpty()) LOG.warn("[grades] trade : {} livraison(s) d'objets en attente", LIVRAISONS.size());
    }

    static void arreter() {
        SESSIONS.clear();
        DEMANDES.clear();
        serveur = null;
    }

    private static MutableComponent msg(String cle, String fr, Object... args) {
        return Component.translatableWithFallback("message.heraliz_grades.trade." + cle, fr, args);
    }

    private static java.lang.reflect.Method sauverJoueur;

    /**
     * Sauvegarde tout de suite les joueurs de l'échange seulement ({@code PlayerList.save}, protégée : par réflexion SRG
     * m_6765_, comme les coffres de match). Avant : tous les joueurs connectés (50 fichiers écrits d'un coup à chaque
     * échange : à-coup du serveur). En cas d'échec : tous, comme avant.
     */
    private static void sauverJoueurs(ServerPlayer... joueurs) {
        try {
            if (sauverJoueur == null) {
                sauverJoueur = net.minecraftforge.fml.util.ObfuscationReflectionHelper.findMethod(net.minecraft.server.players.PlayerList.class,
                        "m_6765_", ServerPlayer.class);
            }
            for (ServerPlayer j : joueurs) if (j != null) sauverJoueur.invoke(serveur.getPlayerList(), j);
        } catch (Exception e) {
            LOG.warn("[grades] sauvegarde ciblée impossible, sauvegarde de tous les joueurs : {}", e.toString());
            serveur.getPlayerList().saveAll();
        }
    }

    private static ServerPlayer joueur(UUID u) {
        return serveur == null ? null : serveur.getPlayerList().getPlayer(u);
    }

    private static boolean dansEchange(UUID u) {
        return SESSIONS.containsKey(u);
    }

    // ------------------------------------------------------------------ demandes
    /** Raison du refus (null : peut échanger) : connecté sur AuthMe, au spawn, vivant, en survie ou aventure. */
    private static Component refus(ServerPlayer p) {
        if (!PontBukkit.authentifie(p)) return Component.translatableWithFallback("message.heraliz_grades.kit.connexion", "Connecte-toi d'abord avec /login.");
        if (!WarpsServeur.auSpawn(p)) return msg("spawn", "Les échanges ne se font qu'au spawn.");
        if (!p.isAlive() || p.isSpectator()) return msg("impossible", "Impossible pour le moment.");
        return Restrictions.empechement(p);
    }

    static int demander(ServerPlayer p, ServerPlayer cible) {
        if (serveur == null) return 0;
        if (cible == p) return refuse(p, msg("soi", "Tu ne peux pas échanger avec toi-même."));
        if (!VanishServeur.visible(p, cible)) return refuse(p, Component.translatable("argument.entity.notfound.player"));
        Component r = refus(p);
        if (r != null) return refuse(p, r);
        if (dansEchange(p.getUUID())) return refuse(p, msg("deja", "Tu es déjà dans un échange."));
        Component rc = refus(cible);
        if (rc != null || dansEchange(cible.getUUID())) return refuse(p, msg("cible_indispo", "%s ne peut pas échanger pour le moment (au spawn, connecté, libre).", cible.getDisplayName()));
        // il m'avait déjà demandé : on accepte directement
        Map<UUID, Demande> miennes = DEMANDES.get(p.getUUID());
        Demande sa = miennes == null ? null : miennes.get(cible.getUUID());
        if (sa != null && sa.expire() > System.currentTimeMillis()) return accepter(p, cible);
        // 23/12 : une demande encore en attente n'est pas renvoyée (avant : une ligne de plus dans le chat de l'autre à chaque
        // /trade répété, sans limite)
        Map<UUID, Demande> recues = DEMANDES.get(cible.getUUID());
        Demande mienne = recues == null ? null : recues.get(p.getUUID());
        if (mienne != null && mienne.expire() > System.currentTimeMillis()) {
            return refuse(p, msg("attend", "Ta demande à %s attend encore sa réponse (60 s au plus).", cible.getDisplayName()));
        }
        DEMANDES.computeIfAbsent(cible.getUUID(), k -> new HashMap<>()).put(p.getUUID(), new Demande(p.getUUID(), System.currentTimeMillis() + DEMANDE_MS));
        String nom = p.getGameProfile().getName();
        MutableComponent oui = Component.literal("[").append(msg("accepter", "Accepter")).append("]").withStyle(s -> s.withColor(ChatFormatting.GREEN).withBold(true)
                .withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND, "/trade accepter " + nom)));
        MutableComponent non = Component.literal("[").append(msg("refuser", "Refuser")).append("]").withStyle(s -> s.withColor(ChatFormatting.RED).withBold(true)
                .withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND, "/trade refuser " + nom)));
        cible.sendSystemMessage(msg("recue", "%s te propose un échange (60 s).", p.getDisplayName()).withStyle(ChatFormatting.GOLD)
                .append(" ").append(oui).append(" ").append(non));
        p.sendSystemMessage(msg("envoyee", "Demande d'échange envoyée à %s.", cible.getDisplayName()).withStyle(ChatFormatting.GRAY));
        return 1;
    }

    static int accepter(ServerPlayer p, ServerPlayer demandeur) {
        Map<UUID, Demande> miennes = DEMANDES.get(p.getUUID());
        Demande d = miennes == null ? null : miennes.remove(demandeur.getUUID());
        if (d == null || d.expire() < System.currentTimeMillis()) return refuse(p, msg("aucune", "Aucune demande d'échange de ce joueur."));
        Component r = refus(p), rd = refus(demandeur);
        if (r != null) return refuse(p, r);
        if (rd != null || dansEchange(demandeur.getUUID()) || dansEchange(p.getUUID())) return refuse(p, msg("cible_indispo", "%s ne peut pas échanger pour le moment (au spawn, connecté, libre).", demandeur.getDisplayName()));
        DEMANDES.remove(p.getUUID());
        DEMANDES.remove(demandeur.getUUID());
        Session s = new Session(new Cote(demandeur), new Cote(p));
        SESSIONS.put(demandeur.getUUID(), s);
        SESSIONS.put(p.getUUID(), s);
        for (Cote c : new Cote[]{s.a, s.b}) {
            Pb.solde(c.nom, rep -> {
                if (rep != null && rep.code() == 200) c.solde = rep.nombre("solde");
                if (SESSIONS.get(c.uuid) == s) envoyer(s);
            });
        }
        envoyer(s);
        return 1;
    }

    static int refuser(ServerPlayer p, ServerPlayer demandeur) {
        Map<UUID, Demande> miennes = DEMANDES.get(p.getUUID());
        if (miennes == null || miennes.remove(demandeur.getUUID()) == null) return refuse(p, msg("aucune", "Aucune demande d'échange de ce joueur."));
        demandeur.sendSystemMessage(msg("refusee", "%s a refusé l'échange.", p.getDisplayName()).withStyle(ChatFormatting.GRAY));
        p.sendSystemMessage(msg("tu_refuses", "Échange refusé.").withStyle(ChatFormatting.GRAY));
        return 1;
    }

    static int annulerCommande(ServerPlayer p) {
        Session s = SESSIONS.get(p.getUUID());
        if (s == null) return refuse(p, msg("aucun", "Tu n'es dans aucun échange."));
        annuler(s, "annule_par:" + s.de(p.getUUID()).nom, p.getUUID());
        return 1;
    }

    private static int refuse(ServerPlayer p, Component c) {
        p.sendSystemMessage(c.copy().withStyle(ChatFormatting.RED));
        return 0;
    }

    // ------------------------------------------------------------------ actions de l'écran
    private static void action(ServerPlayer p, ActionEchange a) {
        Session s = SESSIONS.get(p.getUUID());
        if (s == null) return;
        if (a.genre() == ActionEchange.Genre.ANNULER) {
            if (s.phase < 2) annuler(s, "annule_par:" + s.de(p.getUUID()).nom, p.getUUID());
            return;
        }
        if (s.phase >= 2) return;
        Cote moi = s.de(p.getUUID()), lui = s.autre(p.getUUID());
        switch (a.genre()) {
            case PROPOSER -> {
                int c = (int) a.valeur();
                if (c < 0 || c >= CASES_INVENTAIRE || moi.cases.contains(c) || moi.cases.size() >= ReseauBoutique.CASES_ECHANGE) return;
                ItemStack st = p.getInventory().getItem(c);
                if (st.isEmpty()) return;
                if (st.hasTag() && st.getTag().contains("HeraliszCamoProprio")) {
                    s.message = "camo";
                    envoyer(s);
                    return;
                }
                if (st.hasTag() && st.getTag().contains("HeraliszMatch")) {
                    refuse(p, msg("objet_match", "Un objet prêté par un match ne s'échange pas."));
                    return;
                }
                // 25/10 : une clé de caisse ne s'échange jamais (achetée ou gagnée, elle est liée au compte du joueur) ;
                // une vieille clé physique encore là passe sur son compte, elle n'entre pas dans l'échange
                if (st.getItem() instanceof fr.heraliz.crates.item.CrateKeyItem) {
                    fr.heraliz.crates.cles.MigrationCles.convertir(p);
                    refuse(p, msg("cle", "Les clés de caisse ne s'échangent pas : elles sont rangées sur ton compte (/boutique, onglet « Mes clés »)."));
                    return;
                }
                moi.cases.add(c);
                moi.copies.add(st.copy());
                change(s);
            }
            case RETIRER -> {
                int i = (int) a.valeur();
                if (i < 0 || i >= moi.cases.size()) return;
                moi.cases.remove(i);
                moi.copies.remove(i);
                change(s);
            }
            case PB -> {
                long v = a.valeur();
                if (v < 0 || v > MAX_PB || v == moi.pb) return;
                if (v > 0 && lui.pb > 0) {
                    s.message = "pb_un_seul";
                    envoyer(s);
                    return;
                }
                if (v > 0 && moi.solde >= 0 && v > moi.solde) {
                    s.message = "pb_solde";
                    envoyer(s);
                    return;
                }
                moi.pb = v;
                change(s);
            }
            case PRET -> {
                if (!moi.pret && moi.cases.isEmpty() && lui.cases.isEmpty() && moi.pb == 0 && lui.pb == 0) return;
                if (!moi.pret && !place(s, moi, lui, p)) {
                    s.message = "plein";
                    envoyer(s);
                    return;
                }
                moi.pret = !moi.pret;
                s.message = "";
                if (moi.pret && lui.pret) {
                    s.phase = 1;
                    s.reste = COMPTE_TICKS;
                } else {
                    s.phase = 0;
                }
                envoyer(s);
            }
            default -> {
            }
        }
    }

    /** Quelque chose a changé : les deux « Prêt » sautent, le compte à rebours s'arrête. */
    private static void change(Session s) {
        s.a.pret = false;
        s.b.pret = false;
        s.phase = 0;
        s.message = "";
        envoyer(s);
    }

    /** Le joueur aura-t-il la place pour ce qu'il reçoit (cases vides + cases qu'il donne) ? */
    private static boolean place(Session s, Cote moi, Cote lui, ServerPlayer p) {
        int libres = moi.cases.size();
        Inventory inv = p.getInventory();
        for (int i = 0; i < CASES_INVENTAIRE; i++) if (inv.getItem(i).isEmpty()) libres++;
        return libres >= lui.cases.size();
    }

    // ------------------------------------------------------------------ chaque tick
    static void tick() {
        if (serveur == null) return;
        ticks++;
        if (ticks % 200 == 0) {
            long now = System.currentTimeMillis();
            DEMANDES.values().forEach(m -> m.values().removeIf(d -> d.expire() < now));
            DEMANDES.values().removeIf(Map::isEmpty);
        }
        if (ticks % 600 == 0) reprendre();
        if (ticks % 100 == 0 && !LIVRAISONS.isEmpty()) {
            java.util.Set<String> attendent = new java.util.HashSet<>();
            for (Livraison l : LIVRAISONS) attendent.add(l.uuid);
            for (ServerPlayer p : serveur.getPlayerList().getPlayers()) if (attendent.contains(p.getUUID().toString())) distribuer(p);
        }
        for (Session s : new java.util.HashSet<>(SESSIONS.values())) {
            // phase 2 : objets en dépôt, seule la réponse du site compte
            if (SESSIONS.get(s.a.uuid) != s || s.phase >= 2) continue;
            ServerPlayer pa = joueur(s.a.uuid), pb = joueur(s.b.uuid);
            if (pa == null || pb == null || refus(pa) != null || refus(pb) != null) {
                annuler(s, "annule", null);
                continue;
            }
            if (verifier(s.a, pa) | verifier(s.b, pb)) {
                change(s);
                continue;
            }
            if (s.phase == 1) {
                if (--s.reste <= 0) executer(s, pa, pb);
                else if (s.reste % 20 == 0) envoyer(s);
            }
        }
    }

    /** Les cases proposées contiennent-elles toujours la même chose ? Une case changée sort de l'échange. */
    private static boolean verifier(Cote c, ServerPlayer p) {
        boolean change = false;
        for (int i = c.cases.size() - 1; i >= 0; i--) {
            if (!ItemStack.matches(p.getInventory().getItem(c.cases.get(i)), c.copies.get(i))) {
                c.cases.remove(i);
                c.copies.remove(i);
                change = true;
            }
        }
        return change;
    }

    // ------------------------------------------------------------------ exécution
    private static void executer(Session s, ServerPlayer pa, ServerPlayer pb) {
        Cote donneur = s.a.pb > 0 ? s.a : s.b.pb > 0 ? s.b : null;
        if (donneur == null) {
            // la place a été comptée au « Prêt » : un objet ramassé entre-temps peut l'avoir prise ; sans place, rien ne
            // part par terre (au spawn, n'importe qui le ramasserait) : les « Prêt » sautent
            if (!place(s, s.a, s.b, pa) || !place(s, s.b, s.a, pb)) {
                s.a.pret = false;
                s.b.pret = false;
                s.phase = 0;
                s.message = "plein";
                envoyer(s);
                return;
            }
            s.phase = 2;
            envoyer(s);
            finir(s, null);
            return;
        }
        if (!Pb.actif()) {
            annuler(s, "refuse_site", null);
            return;
        }
        Cote receveur = donneur == s.a ? s.b : s.a;
        // dépôt : les objets quittent les inventaires AVANT l'appel au site, plus rien ne peut changer ensuite
        List<ItemStack> depotA = retirer(s.a, pa), depotB = retirer(s.b, pb);
        Envoi v = new Envoi();
        v.ref = Pb.ref("trade");
        v.de = donneur.nom;
        v.vers = receveur.nom;
        v.montant = donneur.pb;
        v.ua = s.a.uuid.toString();
        v.ub = s.b.uuid.toString();
        v.objetsA = versTexte(depotA);
        v.objetsB = versTexte(depotB);
        v.etat = "prepare";
        ENVOIS.put(v.ref, v);
        if (!sauver()) {
            ENVOIS.remove(v.ref);
            donner(pa, depotA);
            donner(pb, depotB);
            annuler(s, "erreur", null);
            return;
        }
        // les sauvegardes des joueurs sans les objets, puis le dépôt devient la seule trace (pas de copie après un plantage)
        sauverJoueurs(pa, pb);
        v.etat = "envoye";
        v.envoyeA = System.currentTimeMillis();
        sauver();
        s.phase = 2;
        envoyer(s);
        Pb.transfert(v.ref, v.de, v.vers, v.montant, r -> {
            // 21/11 (validation de l'audit) : le site refuse par 404, 409 ou 422 (Pb.Reponse#refusClair), jamais par 200 ;
            // avant, un solde insuffisant passait pour un site muet : objets gardés en dépôt au moins 2 min, « injoignable »
            if (r == null || (r.code() != 200 && !r.refusClair())) {
                // site muet ou en erreur (500, 503…) : on ne sait pas si les PB sont partis ; le dépôt attend, revérifié
                // toutes les 30 s (reprendre) ; seul un refus clair du site (« ok » faux : 404, 409, 422) rend les objets
                v.etat = "verifier";
                sauver();
                fermer(s, 4, "injoignable");
                return;
            }
            if (!r.ok()) {
                conclure(v, false);
                fermer(s, 4, "solde_insuffisant".equals(r.raison()) ? "solde:" + v.de : "refuse_site");
                return;
            }
            v.recu = r.nombre("recu");
            conclure(v, true);
            fermer(s, 3, "fini");
        });
    }

    /**
     * Fin d'un échange en dépôt : objets croisés (PB passés) ou rendus à chacun (PB pas passés). Le dépôt devient, en une
     * seule écriture sur le disque, des livraisons aux deux joueurs (jamais les deux à la fois : ni copie ni perte après un
     * plantage) ; les livraisons sont ensuite remises au spawn, quand le joueur y est vivant (distribuer).
     */
    private static void conclure(Envoi v, boolean passes) {
        if (!ENVOIS.containsKey(v.ref)) return;
        UUID a = UUID.fromString(v.ua), b = UUID.fromString(v.ub);
        List<String> pourA = passes ? v.objetsB : v.objetsA, pourB = passes ? v.objetsA : v.objetsB;
        String motif = passes ? "trade " + v.ref : "trade annulé " + v.ref;
        if (v.effaces != null) {
            if (v.effaces.contains(v.ua)) pourA = seulementAVie(pourA, v.ref);
            if (v.effaces.contains(v.ub)) pourB = seulementAVie(pourB, v.ref);
        }
        Livraison la = livraison(a, pourA, motif), lb = livraison(b, pourB, motif);
        String etatAvant = v.etat;
        ENVOIS.remove(v.ref);
        if (la != null) LIVRAISONS.add(la);
        if (lb != null) LIVRAISONS.add(lb);
        if (!sauver()) {
            // rien n'a changé sur le disque : on garde le dépôt et la décision, repris par reprendre()
            if (la != null) LIVRAISONS.remove(la);
            if (lb != null) LIVRAISONS.remove(lb);
            v.etat = passes ? "passe" : "refuse";
            ENVOIS.put(v.ref, v);
            LOG.error("[grades] trade {} : fichier des échanges impossible à écrire, conclusion reprise plus tard (avant : {})", v.ref, etatAvant);
            return;
        }
        BoutiqueServeur.journal((passes ? "trade " : "trade annulé, objets rendus ") + v.ref + " : " + v.objetsA + " <-> " + v.objetsB
                + (passes ? " ; " + v.de + " -> " + v.vers + " " + v.montant + " PB (reçu " + v.recu + ")" : ""));
        for (UUID u : new UUID[]{a, b}) {
            ServerPlayer p = joueur(u);
            if (p == null) continue;
            if (passes) p.sendSystemMessage(msg("reussi", "Échange réussi !").withStyle(ChatFormatting.GREEN));
            distribuer(p);
        }
    }

    // ------------------------------------------------------------------ remise à zéro (/wipe de HeraliZ Quêtes)
    /**
     * Remise à zéro d'un joueur (2.4.0, appelée PAR RÉFLEXION par HeraliZ Quêtes, à ne jamais renommer) : son échange en
     * cours est annulé, et tous les objets qui l'attendaient (livraisons) sont retirés du fichier et renvoyés (l'appelant
     * garde les objets à vie et jette le reste). Un dépôt qui attend encore le site est marqué : à sa conclusion, ce joueur
     * ne recevra que ses objets à vie. Fil serveur.
     */
    public static List<ItemStack> wipe(UUID id) {
        List<ItemStack> r = new ArrayList<>();
        if (fichier == null) return r;
        Session s = SESSIONS.get(id);
        if (s != null && s.phase < 2) annuler(s, "annule", null);
        DEMANDES.remove(id);
        DEMANDES.values().forEach(m -> m.remove(id));
        String u = id.toString();
        List<Livraison> avant = new ArrayList<>(LIVRAISONS);
        List<String> pris = new ArrayList<>();
        LIVRAISONS.removeIf(l -> {
            if (!u.equals(l.uuid)) return false;
            pris.addAll(l.objets);
            return true;
        });
        boolean marque = false;
        for (Envoi v : ENVOIS.values()) {
            if (u.equals(v.ua) || u.equals(v.ub)) {
                if (v.effaces == null) v.effaces = new ArrayList<>();
                if (!v.effaces.contains(u)) v.effaces.add(u);
                marque = true;
            }
        }
        if (pris.isEmpty() && !marque) return r;
        if (!sauver()) {
            LIVRAISONS.clear();
            LIVRAISONS.addAll(avant);
            LOG.error("[grades] wipe : fichier des échanges impossible à écrire, objets en attente de {} gardés", u);
            return r;
        }
        r.addAll(depuisTexte(pris));
        BoutiqueServeur.journal("wipe " + u + " : objets d'échange en attente retirés : " + pris + (marque ? " ; dépôts en cours marqués" : ""));
        return r;
    }

    /** Ne garde que les objets à vie (couteaux, skins à vie : mod tactique, par réflexion) d'une liste en SNBT. */
    private static List<String> seulementAVie(List<String> objets, String ref) {
        if (objets == null || objets.isEmpty()) return objets;
        List<String> garde = new ArrayList<>(), jete = new ArrayList<>();
        for (String t : objets) {
            boolean aVie = false;
            try {
                ItemStack st = ItemStack.of(net.minecraft.nbt.TagParser.parseTag(t));
                aVie = (Boolean) Class.forName("fr.heraliz.tactique.avie.ObjetsAVie").getMethod("estAVie", ItemStack.class).invoke(null, st);
            } catch (Throwable ignore) {
                // mod tactique absent ou objet illisible : pas un objet à vie
            }
            (aVie ? garde : jete).add(t);
        }
        if (!jete.isEmpty()) BoutiqueServeur.journal("trade " + ref + " : joueur remis à zéro, objets non remis : " + jete);
        return garde;
    }

    @javax.annotation.Nullable
    private static Livraison livraison(UUID u, List<String> objets, String motif) {
        if (objets == null || objets.isEmpty()) return null;
        Livraison l = new Livraison();
        l.uuid = u.toString();
        l.motif = motif;
        l.objets = new ArrayList<>(objets);
        return l;
    }

    /** Ferme l'écran des deux joueurs (s'ils sont là) après un échange en dépôt. */
    private static void fermer(Session s, int phase, String message) {
        if (SESSIONS.get(s.a.uuid) == s) SESSIONS.remove(s.a.uuid);
        if (SESSIONS.get(s.b.uuid) == s) SESSIONS.remove(s.b.uuid);
        s.phase = phase;
        s.message = message;
        envoyer(s);
    }

    /**
     * Remet au joueur ses objets en attente, seulement vivant, au spawn (jamais en match : la fin d'un match remet
     * l'inventaire d'avant), et seulement dans des cases vides (rien jeté par terre) ; le reste attend qu'il fasse de la
     * place (revérifié toutes les 5 s). Le disque est mis à jour AVANT de donner : jamais deux fois.
     */
    private static void distribuer(ServerPlayer p) {
        if (serveur == null || LIVRAISONS.isEmpty() || !WarpsServeur.auSpawn(p) || !fr.heraliz.crates.loot.PendingRewards.livrable(p)) return;
        String u = p.getUUID().toString();
        int libres = 0;
        for (ItemStack st : p.getInventory().items) if (st.isEmpty()) libres++;
        List<Livraison> avant = new ArrayList<>();
        List<String> aDonner = new ArrayList<>();
        boolean reste = false;
        for (Livraison l : LIVRAISONS) {
            if (!u.equals(l.uuid)) continue;
            Livraison copie = new Livraison();
            copie.uuid = l.uuid;
            copie.motif = l.motif;
            copie.objets = new ArrayList<>(l.objets);
            avant.add(copie);
            while (!l.objets.isEmpty() && aDonner.size() < libres) aDonner.add(l.objets.remove(0));
            if (!l.objets.isEmpty()) reste = true;
        }
        if (avant.isEmpty()) return;
        if (aDonner.isEmpty()) {
            p.displayClientMessage(msg("place", "Des objets d'un échange t'attendent : libère des cases dans ton inventaire."), true);
            return;
        }
        LIVRAISONS.removeIf(l -> l.objets.isEmpty());
        if (!sauver()) {
            // disque non mis à jour : rien n'est donné, tout reste en attente
            LIVRAISONS.removeIf(l -> u.equals(l.uuid));
            LIVRAISONS.addAll(avant);
            return;
        }
        for (ItemStack st : depuisTexte(aDonner)) {
            if (!p.getInventory().add(st) && !st.isEmpty()) {
                // ne devrait pas arriver (cases vides comptées) : remis en attente plutôt que jeté
                LIVRAISONS.add(livraison(p.getUUID(), versTexte(List.of(st)), "reste"));
                sauver();
                reste = true;
            }
        }
        p.inventoryMenu.broadcastChanges();
        sauverJoueurs(p);
        BoutiqueServeur.journal("trade : objets remis à " + p.getGameProfile().getName() + " : " + aDonner);
        p.sendSystemMessage(msg("livre", "Les objets d'un échange t'ont été remis.").withStyle(ChatFormatting.GREEN));
        if (reste) p.sendSystemMessage(msg("place", "Des objets d'un échange t'attendent : libère des cases dans ton inventaire.").withStyle(ChatFormatting.YELLOW));
    }

    /** À la connexion : objets d'un échange conclu pendant son absence (remis au spawn). */
    static void connexion(ServerPlayer p) {
        if (serveur == null || LIVRAISONS.isEmpty()) return;
        String u = p.getUUID().toString();
        boolean attend = false;
        for (Livraison l : LIVRAISONS) if (u.equals(l.uuid)) attend = true;
        if (!attend) return;
        if (WarpsServeur.auSpawn(p)) distribuer(p);
        else p.sendSystemMessage(msg("attente", "Des objets d'un échange t'attendent : ils te seront remis au spawn.").withStyle(ChatFormatting.YELLOW));
    }

    private static List<String> versTexte(List<ItemStack> l) {
        List<String> r = new ArrayList<>();
        for (ItemStack st : l) if (!st.isEmpty()) r.add(st.save(new net.minecraft.nbt.CompoundTag()).toString());
        return r;
    }

    private static List<ItemStack> depuisTexte(List<String> l) {
        List<ItemStack> r = new ArrayList<>();
        for (String t : l) {
            try {
                r.add(ItemStack.of(net.minecraft.nbt.TagParser.parseTag(t)));
            } catch (Exception ex) {
                LOG.error("[grades] trade : objet illisible, NON remis : {} ({})", t, ex.toString());
                BoutiqueServeur.journal("trade : objet illisible NON remis : " + t);
            }
        }
        return r;
    }

    /** Fait passer les objets dans les deux sens, en une fois, puis sauvegarde les joueurs. */
    private static void finir(Session s, Envoi v) {
        ServerPlayer pa = joueur(s.a.uuid), pb = joueur(s.b.uuid);
        if (pa == null || pb == null || verifier(s.a, pa) || verifier(s.b, pb)) {
            annuler(s, "annule", null);
            return;
        }
        List<ItemStack> versB = retirer(s.a, pa), versA = retirer(s.b, pb);
        donner(pa, versA);
        donner(pb, versB);
        sauverJoueurs(pa, pb);
        String recu = v == null ? "" : " ; " + v.de + " -> " + v.vers + " " + v.montant + " PB (reçu " + v.recu + ")";
        BoutiqueServeur.journal("trade " + s.a.nom + " <-> " + s.b.nom + " : " + resume(versB) + " <-> " + resume(versA) + recu);
        s.phase = 3;
        s.message = "fini";
        envoyer(s);
        SESSIONS.remove(s.a.uuid);
        SESSIONS.remove(s.b.uuid);
        for (ServerPlayer p : new ServerPlayer[]{pa, pb}) p.sendSystemMessage(msg("reussi", "Échange réussi !").withStyle(ChatFormatting.GREEN));
    }

    private static List<ItemStack> retirer(Cote c, ServerPlayer p) {
        List<ItemStack> l = new ArrayList<>();
        for (int slot : c.cases) {
            l.add(p.getInventory().getItem(slot));
            p.getInventory().setItem(slot, ItemStack.EMPTY);
        }
        c.cases.clear();
        c.copies.clear();
        p.getInventory().setChanged();
        return l;
    }

    private static void donner(ServerPlayer p, List<ItemStack> l) {
        for (ItemStack st : l) {
            fr.heraliz.crates.loot.PendingRewards.donner(p, st); // 02/11 : ce qui ne tient pas attend de la place, jamais au sol
        }
        p.inventoryMenu.broadcastChanges();
    }

    private static String resume(List<ItemStack> l) {
        if (l.isEmpty()) return "rien";
        StringBuilder b = new StringBuilder();
        for (ItemStack st : l) b.append(b.length() == 0 ? "" : ", ").append(st.getCount()).append("x ").append(net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(st.getItem()));
        return b.toString();
    }

    private static void annuler(Session s, String message, UUID auteur) {
        SESSIONS.remove(s.a.uuid);
        SESSIONS.remove(s.b.uuid);
        s.phase = 4;
        s.message = message;
        envoyer(s);
    }

    // ------------------------------------------------------------------ PB à rendre
    /**
     * Ancien envoi sans dépôt (fichier d'avant Grades 2.3.1) : PB rendus à celui qui les a donnés SEULEMENT s'ils ont pu
     * être repris à celui qui les a reçus (sinon il aurait pu les dépenser et les PB seraient créés deux fois). Références
     * fixes : jamais rendus deux fois.
     */
    private static void annulerEnvoi(Envoi v) {
        if (!EN_REPRISE.add(v.ref)) return;
        long reprendre = v.recu > 0 ? v.recu : v.montant - v.montant / 10;
        Pb.debiter(v.ref + "-rb", v.vers, reprendre, "trade annulé", r1 -> {
            if (r1 == null) {
                EN_REPRISE.remove(v.ref);
                return;
            }
            if (!r1.ok()) {
                EN_REPRISE.remove(v.ref);
                ENVOIS.remove(v.ref);
                sauver();
                LOG.error("[grades] trade {} : {} PB impossibles à reprendre à {} ({}) : rien rendu à {}, à régler à la main", v.ref, reprendre, v.vers, r1.raison(), v.de);
                BoutiqueServeur.journal("trade annulé " + v.ref + " : " + reprendre + " PB NON repris à " + v.vers + ", rien rendu à " + v.de + " (à régler à la main)");
                LienDiscord.evenement("⚠️ Trade annulé " + v.ref + " : " + reprendre + " PB n'ont pas pu être repris à " + v.vers + ", rien n'a été rendu à " + v.de + " (à régler à la main).");
                return;
            }
            Pb.crediter(v.ref + "-ra", v.de, v.montant, "trade annulé", r2 -> {
                EN_REPRISE.remove(v.ref);
                if (r2 != null && r2.ok()) {
                    ENVOIS.remove(v.ref);
                    sauver();
                    BoutiqueServeur.journal("trade annulé " + v.ref + " : " + v.montant + " PB rendus à " + v.de + ", " + reprendre + " repris à " + v.vers);
                }
            });
        });
    }

    private static void reprendre() {
        for (Envoi v : new ArrayList<>(ENVOIS.values())) {
            if (EN_REPRISE.contains(v.ref)) continue;
            if ("passe".equals(v.etat) || "refuse".equals(v.etat)) {
                conclure(v, "passe".equals(v.etat));
            } else if ("annuler".equals(v.etat)) {
                annulerEnvoi(v);
            } else if ("verifier".equals(v.etat)) {
                EN_REPRISE.add(v.ref);
                Pb.statut(v.ref, r -> {
                    EN_REPRISE.remove(v.ref);
                    if (r == null || r.code() != 200) return;
                    boolean fait = r.corps().has("fait") && r.corps().get("fait").getAsBoolean();
                    // « pas fait » trop tôt : la requête du transfert pourrait encore arriver au site ; on attend
                    if (!fait && v.ua != null && System.currentTimeMillis() - v.envoyeA < 120_000L) return;
                    if (v.ua != null) {
                        // échange en dépôt : PB passés = objets croisés, sinon rendus
                        conclure(v, fait);
                    } else if (fait) {
                        v.etat = "annuler";
                        sauver();
                        annulerEnvoi(v);
                    } else {
                        ENVOIS.remove(v.ref);
                        sauver();
                    }
                });
            }
        }
    }

    private static boolean sauver() {
        try {
            Files.createDirectories(fichier.getParent());
            Path tmp = fichier.resolveSibling("echanges_en_cours.json.tmp");
            Fichier f = new Fichier();
            f.envois = new ArrayList<>(ENVOIS.values());
            f.livraisons = new ArrayList<>(LIVRAISONS);
            Files.writeString(tmp, GSON.toJson(f), StandardCharsets.UTF_8);
            Files.move(tmp, fichier, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
            return true;
        } catch (Exception ex) {
            LOG.error("[grades] {} impossible à écrire ({})", fichier, ex.toString());
            return false;
        }
    }

    // ------------------------------------------------------------------ envoi de l'état
    private static void envoyer(Session s) {
        envoyer(s, s.a, s.b);
        envoyer(s, s.b, s.a);
        s.message = s.phase >= 3 ? s.message : "";
    }

    private static void envoyer(Session s, Cote moi, Cote lui) {
        ServerPlayer p = joueur(moi.uuid);
        if (p == null) return;
        List<ItemStack> mes = new ArrayList<>();
        for (ItemStack st : moi.copies) mes.add(st.copy());
        List<ItemStack> ses = new ArrayList<>();
        for (ItemStack st : lui.copies) ses.add(st.copy());
        ReseauBoutique.CANAL.send(PacketDistributor.PLAYER.with(() -> p), new ReseauBoutique.EtatEchange(lui.nom, s.phase, s.reste, mes,
                new ArrayList<>(moi.cases), moi.pb, moi.pret, ses, lui.pb, lui.pret, moi.solde, s.message == null ? "" : s.message));
    }

    static void deconnexion(UUID u) {
        DEMANDES.remove(u);
        Session s = SESSIONS.get(u);
        if (s == null || s.phase >= 2) return; // en dépôt : conclu par la réponse du site, objets remis à la connexion
        annuler(s, "annule", null);
    }
}
