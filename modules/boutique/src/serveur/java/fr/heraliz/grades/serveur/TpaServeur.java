package fr.heraliz.grades.serveur;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.HoverEvent;
import net.minecraft.network.chat.Style;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.minecraft.world.level.Level;
import net.minecraftforge.fml.loading.FMLPaths;

import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * Téléportation vers un autre joueur (Grades 1.4.0, demande du propriétaire du 21/10) : {@code /tpa <joueur>} envoie une
 * demande ; le joueur visé l'accepte ({@code /tpa accepter}, ou le bouton cliquable du chat) ou la refuse ({@code /tpa refuser}) ;
 * sans réponse en 60 s, elle tombe. Une fois acceptée : 15 s sans bouger ni être touché, puis vraie téléportation chez lui
 * (même monde que lui).
 * <p>Recharge entre deux téléportations réussies (26/10, demande du propriétaire) : permission « Recharge du /tpa » du
 * grade, 8 min sans grade, Rescapé 7 min 30, Traqueur 7 min, Roi de la Zone 6 min 30 (le meilleur grade compte, jamais
 * cumulé) ; indépendante de la téléportation vers la base (CRac). Seul celui qui se téléporte la paie. Durée fixée au
 * départ : un changement de grade compte à la téléportation suivante. Gardée sur le disque
 * ({@code heraliz_grades/recharges_tp.json}, écrite tout de suite) : ni une déconnexion ni un redémarrage ne l'effacent. Le
 * staff (op connecté sur AuthMe) n'en a pas et ne patiente
 * pas. Refusé en match, en combat (celui qui part comme celui qui reçoit) et vers un joueur en match. Depuis la 2.4.0
 * (règle du propriétaire du 23/10) : seulement d'un joueur sur la carte (overworld) vers un joueur sur la carte, revérifié
 * à l'acceptation et au moment de partir ; refusé aussi à terre. Le tutoriel des
 * bases de CRac refuse ces commandes. 15/11 (audit C1, demande du propriétaire) : refusé aussi quand celui qui accueille
 * est dans la zone de la base de son clan sans le droit de clan « Accepter un /tpa dans la base » (CRac), revérifié au
 * moment de partir ; les deux joueurs sont prévenus et la demande reste en attente (sorti de la base, il peut encore
 * l'accepter dans ses 60 s). Fil serveur seulement.
 * <p>18/11 (demande du propriétaire : « interdire /tpa et /tpaccept dans les grosses zones de loot, sinon les grosses équipes
 * se téléportent en boucle ») : les zones sans téléportation sont les 14 zones à drapeau (villes, aérodrome, prison,
 * radio… : {@code config/heralisz_clans/zones.json}, déjà refusées depuis le 21/10) ET les grosses zones de loot sans
 * drapeau ({@code config/heraliz_grades/zones_sans_tp.json} : plateforme pétrolière, labo sous-marin…, posées par le staff
 * avec {@code /tpa zone}). Dedans, on n'envoie pas de demande, on n'en accepte pas (elle reste en attente : sorti, on
 * l'accepte encore dans ses 60 s) et personne n'y arrive ; revérifié au moment de partir. Le staff passe outre.
 */
final class TpaServeur {
    private static final long EXPIRATION_MS = 60_000L;
    /** Temps entre deux demandes d'un même joueur vers des joueurs différents (23/12). */
    private static final long ECART_DEMANDES_MS = 5_000L;
    private static final String CLE_COMBAT = "heralisz:combat_jusqua", DRAPEAU_MATCH = "heralisz:en_match";

    /** Demande en cours : qui veut venir (clé : le joueur visé, une demande à la fois par demandeur). */
    private record Demande(UUID demandeur, UUID cible, long fin) {
    }

    private record Attente(UUID cible, Vec3 depart, float vie, int fin) {
    }

    /** Demandes reçues par joueur visé : demandeur -> demande. */
    private static final Map<UUID, Map<UUID, Demande>> RECUES = new HashMap<>();
    private static final Map<UUID, Attente> ATTENTES = new HashMap<>();
    /** Recharge par joueur : {fin (heure en ms), durée (ms)} ; copie en mémoire de {@link #disque}. */
    private static final Map<UUID, long[]> RECHARGES = new HashMap<>();
    /** Recharges sur le disque (26/10) ; null hors serveur démarré. */
    private static Recharges disque;
    private static int ticks;

    private TpaServeur() {
    }

    static void brancher() {
        MinecraftForge.EVENT_BUS.addListener(TpaServeur::commandes);
        MinecraftForge.EVENT_BUS.addListener(TpaServeur::tick);
        MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> {
            UUID u = e.getEntity().getUUID();
            ATTENTES.remove(u);
            RECUES.remove(u);
            RECUES.values().forEach(m -> m.remove(u));
            // 15/11 (audit perf n° 6) : une recharge finie, ou gardée sur le disque (relue à son prochain /tpa), quitte la
            // mémoire (avant : gardée jusqu'à l'arrêt, une entrée par joueur venu) ; fichier illisible : gardée comme avant
            long[] r = RECHARGES.get(u);
            if (r != null && (r[0] <= System.currentTimeMillis() || disque != null && disque.dernier(u + ":tpa") == r[0])) {
                RECHARGES.remove(u);
            }
        });
    }

    static void demarrer(Path dossier) {
        RECHARGES.clear();
        disque = new Recharges(dossier, "recharges_tp.json");
        zonesParDefaut();
    }

    static void arreter() {
        RECHARGES.clear();
        disque = null;
    }

    /** Temps avant le prochain /tpa (ms, 0 : possible) ; jamais plus que la durée posée au départ (horloge reculée). */
    static long reste(UUID joueur) {
        long[] r = RECHARGES.get(joueur);
        if (r == null && disque != null) {
            long fin = disque.dernier(joueur + ":tpa");
            if (fin > 0) r = new long[]{fin, disque.dernier(joueur + ":tpa_duree")};
        }
        long reste = r == null ? 0 : Math.max(0, Math.min(r[0] - System.currentTimeMillis(), r[1]));
        // 15/11 (audit perf n° 6) : une recharge finie n'est plus gardée en mémoire
        if (reste > 0) RECHARGES.put(joueur, r);
        else RECHARGES.remove(joueur);
        return reste;
    }

    private static void noterRecharge(UUID joueur, long duree) {
        long fin = System.currentTimeMillis() + duree;
        RECHARGES.put(joueur, new long[]{fin, duree});
        // fichier illisible : la recharge reste en mémoire (perdue au redémarrage), le journal le dit déjà
        if (disque != null && disque.noter(joueur + ":tpa_duree", duree)) disque.noter(joueur + ":tpa", fin);
    }

    // ------------------------------------------------------------------ règles
    private static boolean staff(ServerPlayer p) {
        return p.hasPermissions(2) && PontBukkit.authentifie(p);
    }

    private static boolean enMatch(ServerPlayer p) {
        return p.getPersistentData().getBoolean(DRAPEAU_MATCH) || p.level().dimension().location().getNamespace().equals("heraliz_clashwar");
    }

    private static boolean enCombat(ServerPlayer p) {
        return p.getPersistentData().getLong(CLE_COMBAT) > System.currentTimeMillis();
    }

    /** Recharge du joueur : permission « Recharge du /tpa » de ses grades (2.0.0, éditeur des grades). */
    static long recharge(UUID joueur) {
        return PermsServeur.valeur(joueur, fr.heraliz.grades.PermsGrades.TPA_RECHARGE) * 1000L;
    }

    /** Attente avant la téléportation (ticks) : permission « Délai avant /tpa ». */
    private static int delaiTicks(UUID joueur) {
        return PermsServeur.valeur(joueur, fr.heraliz.grades.PermsGrades.TPA_DELAI) * 20;
    }

    private static Component duree(long ms) {
        long s = (ms + 999) / 1000;
        return s >= 60 ? Component.translatableWithFallback("heraliz_grades.duree.min_s", "%s min %s s", String.valueOf(s / 60),
                String.format("%02d", s % 60)) : Component.translatableWithFallback("gui.heraliz_grades.duree.s", "%s s", String.valueOf(s));
    }

    /** Raison qui empêche ce joueur de partir maintenant, ou null. */
    private static Component empechement(ServerPlayer p) {
        if (enMatch(p)) return Component.translatableWithFallback("heraliz_grades.tpa.match", "Impossible pendant un match.");
        if (enCombat(p)) return Component.translatableWithFallback("heraliz_grades.tpa.combat", "Impossible en combat.");
        if (!staff(p) && Restrictions.aTerre(p)) return Component.translatableWithFallback("heraliz_grades.regle.a_terre", "Impossible à terre.");
        if (!staff(p) && p.level().dimension() != Level.OVERWORLD) {
            return Component.translatableWithFallback("heraliz_grades.tpa.carte", "Le /tpa ne marche que sur la carte, vers un joueur sur la carte.");
        }
        String zone = staff(p) ? null : zoneSansTp(p);
        if (zone != null) return Component.translatableWithFallback("heraliz_grades.tpa.zone", "Pas de téléportation dans la zone « %s » : sors-en d'abord.", zone);
        return null;
    }

    /**
     * Recharge du /tpa pas finie (null : il peut partir). 21/11 (validation de l'audit) : revue aussi à l'acceptation et au
     * départ, plus seulement à la demande. Avant, une demande envoyée pendant l'attente d'une autre téléportation (recharge
     * pas encore posée), puis acceptée après l'arrivée, faisait repartir le joueur sans attendre sa recharge.
     */
    private static Component rechargeEnCours(ServerPlayer p) {
        long reste = reste(p.getUUID());
        return reste > 0 ? Component.translatableWithFallback("heraliz_grades.tpa.recharge", "Prochaine téléportation dans %s.", duree(reste)) : null;
    }

    /** Raison qui empêche d'arriver chez ce joueur, ou null. */
    private static Component empechementCible(ServerPlayer cible) {
        if (enMatch(cible)) return Component.translatableWithFallback("heraliz_grades.tpa.cible_match", "%s est en match.", cible.getDisplayName());
        // règle d'en-tête : refusé aussi quand celui qui reçoit est en combat (pas de renfort en pleine bataille)
        if (enCombat(cible)) return Component.translatableWithFallback("heraliz_grades.tpa.cible_combat", "%s est en combat.", cible.getDisplayName());
        if (cible.level().dimension() != Level.OVERWORLD) {
            return Component.translatableWithFallback("heraliz_grades.tpa.cible_carte", "%s n'est pas sur la carte.", cible.getDisplayName());
        }
        String zone = zoneSansTp(cible);
        if (zone != null) {
            return Component.translatableWithFallback("heraliz_grades.tpa.cible_zone", "%1$s est dans la zone « %2$s » : pas de téléportation là-bas.",
                    cible.getDisplayName(), zone);
        }
        return null;
    }

    // ------------------------------------------------------------------ zones sans téléportation
    /** Cercle « x z rayon » (nom affiché dans les messages). */
    private record Cercle(String nom, double x, double z, double rayon) {
        boolean contient(double px, double pz) {
            double dx = px - x, dz = pz - z;
            return dx * dx + dz * dz <= rayon * rayon;
        }
    }

    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
    /** Villes : les 14 zones à drapeau ({@code config/heralisz_clans/zones.json}). */
    private static List<Cercle> villes = List.of();
    /** Grosses zones de loot sans drapeau ({@code config/heraliz_grades/zones_sans_tp.json}, 18/11). */
    private static List<Cercle> zonesLoot = List.of();
    private static long dateVilles = -1, dateZones = -1;
    /**
     * Zones de loot au premier démarrage (18/11) : centres pris des coordonnées données par le propriétaire (lecteur de la
     * salle rouge de la plateforme, eaux du labo de heraliz_armory-common.toml), rayons larges ; à régler en jeu
     * ({@code /tpa zone ajouter <rayon> <nom>} au centre, même nom : remplacée).
     */
    private static final List<Cercle> ZONES_DEFAUT = List.of(new Cercle("Plateforme pétrolière", -2146, 259, 150),
            new Cercle("Labo sous-marin", 1980, 2025, 150));

    private static Path fichierVilles() {
        return FMLPaths.CONFIGDIR.get().resolve("heralisz_clans").resolve("zones.json");
    }

    private static Path fichierZones() {
        return FMLPaths.CONFIGDIR.get().resolve("heraliz_grades").resolve("zones_sans_tp.json");
    }

    /**
     * Nom de la zone sans téléportation où est ce joueur (ville à drapeau ou grosse zone de loot), ou null ; seulement sur
     * la carte (overworld). Fichiers relus quand ils changent (date relevée sur un fil à part, 1.3.4 : un /tpa ne touche le
     * disque que si un fichier a changé).
     */
    private static String zoneSansTp(ServerPlayer p) {
        if (p.level().dimension() != Level.OVERWORLD) return null;
        relire();
        for (Cercle c : villes) if (c.contient(p.getX(), p.getZ())) return c.nom();
        for (Cercle c : zonesLoot) if (c.contient(p.getX(), p.getZ())) return c.nom();
        return null;
    }

    /** Cercles d'un fichier (tableau d'objets « nom », « x », « z », « rayon ») ; illisible : aucun. */
    private static List<Cercle> lire(Path f) {
        List<Cercle> l = new ArrayList<>();
        try (Reader in = Files.newBufferedReader(f, StandardCharsets.UTF_8)) {
            for (JsonElement el : JsonParser.parseReader(in).getAsJsonArray()) {
                JsonObject v = el.getAsJsonObject();
                String nom = v.has("nom") ? v.get("nom").getAsString() : "?";
                l.add(new Cercle(nom, v.get("x").getAsDouble(), v.get("z").getAsDouble(), v.get("rayon").getAsDouble()));
            }
        } catch (Exception e) {
            return List.of();
        }
        return l;
    }

    /** Au démarrage : le fichier des zones de loot, s'il n'existe pas encore, est créé avec {@link #ZONES_DEFAUT}. */
    private static void zonesParDefaut() {
        Path f = fichierZones();
        if (Files.exists(f)) return;
        ecrireZones(ZONES_DEFAUT);
    }

    private static boolean ecrireZones(List<Cercle> l) {
        JsonArray a = new JsonArray();
        for (Cercle c : l) {
            JsonObject o = new JsonObject();
            o.addProperty("nom", c.nom());
            o.addProperty("x", Math.round(c.x()));
            o.addProperty("z", Math.round(c.z()));
            o.addProperty("rayon", Math.round(c.rayon()));
            a.add(o);
        }
        Path f = fichierZones();
        try {
            Files.createDirectories(f.getParent());
            Path tmp = f.resolveSibling(f.getFileName() + ".tmp");
            Files.writeString(tmp, GSON.toJson(a), StandardCharsets.UTF_8);
            Files.move(tmp, f, java.nio.file.StandardCopyOption.REPLACE_EXISTING, java.nio.file.StandardCopyOption.ATOMIC_MOVE);
        } catch (Exception e) {
            return false;
        }
        zonesLoot = List.copyOf(l);
        dateZones = DatesFichiers.date(f);   // relu (même contenu) quand le fil des dates verra la nouvelle date
        return true;
    }

    /** {@code /tpa zone ajouter <rayon> <nom>} : grosse zone de loot centrée sur le staff (même nom : remplacée). */
    private static int zoneAjouter(CommandSourceStack s, int rayon, String nom) {
        Vec3 pos = s.getPosition();
        relire();
        List<Cercle> l = new ArrayList<>();
        for (Cercle c : zonesLoot) if (!c.nom().equalsIgnoreCase(nom)) l.add(c);
        l.add(new Cercle(nom, Math.round(pos.x), Math.round(pos.z), rayon));
        if (!ecrireZones(l)) {
            s.sendFailure(Component.translatableWithFallback("heraliz_grades.tpa.zones_erreur", "Impossible d'écrire %s.", fichierZones().toString()));
            return 0;
        }
        s.sendSuccess(() -> Component.translatableWithFallback("heraliz_grades.tpa.zone_ajoutee",
                "Zone sans téléportation « %1$s » : %2$s %3$s, rayon %4$s.", nom, Math.round(pos.x), Math.round(pos.z), rayon), true);
        return 1;
    }

    /** {@code /tpa zone retirer <nom>}. */
    private static int zoneRetirer(CommandSourceStack s, String nom) {
        relire();
        List<Cercle> l = new ArrayList<>();
        for (Cercle c : zonesLoot) if (!c.nom().equalsIgnoreCase(nom)) l.add(c);
        if (l.size() == zonesLoot.size()) {
            s.sendFailure(Component.translatableWithFallback("heraliz_grades.tpa.zone_inconnue", "Aucune zone de loot « %s » (les villes se règlent dans zones.json).", nom));
            return 0;
        }
        if (!ecrireZones(l)) {
            s.sendFailure(Component.translatableWithFallback("heraliz_grades.tpa.zones_erreur", "Impossible d'écrire %s.", fichierZones().toString()));
            return 0;
        }
        s.sendSuccess(() -> Component.translatableWithFallback("heraliz_grades.tpa.zone_retiree", "Zone sans téléportation « %s » retirée.", nom), true);
        return 1;
    }

    /** {@code /tpa zone liste} : villes à drapeau, puis zones de loot. */
    private static int zoneListe(CommandSourceStack s) {
        relire();
        s.sendSuccess(() -> Component.translatableWithFallback("heraliz_grades.tpa.zones_titre",
                "Zones sans téléportation : %1$s ville(s) à drapeau, %2$s zone(s) de loot.", villes.size(), zonesLoot.size()), false);
        for (Cercle c : villes) {
            s.sendSuccess(() -> Component.literal(" · " + c.nom() + " : " + Math.round(c.x()) + " " + Math.round(c.z()) + ", r " + Math.round(c.rayon()))
                    .withStyle(ChatFormatting.GRAY), false);
        }
        for (Cercle c : zonesLoot) {
            s.sendSuccess(() -> Component.literal(" · " + c.nom() + " : " + Math.round(c.x()) + " " + Math.round(c.z()) + ", r " + Math.round(c.rayon()))
                    .withStyle(ChatFormatting.GOLD), false);
        }
        return 1;
    }

    /** Relit les deux fichiers s'ils ont changé. */
    private static void relire() {
        Path fv = fichierVilles();
        long dv = DatesFichiers.date(fv);
        if (dv != dateVilles) {
            dateVilles = dv;
            villes = dv == 0 ? List.of() : lire(fv);
        }
        Path fz = fichierZones();
        long dz = DatesFichiers.date(fz);
        if (dz != dateZones) {
            dateZones = dz;
            zonesLoot = dz == 0 ? List.of() : lire(fz);
        }
    }

    private static int refus(ServerPlayer p, Component c) {
        p.sendSystemMessage(c.copy().withStyle(ChatFormatting.RED));
        return 0;
    }

    // ------------------------------------------------------------------ demande, réponse
    private static int demander(ServerPlayer p, ServerPlayer cible) {
        if (cible == p) return refus(p, Component.translatableWithFallback("heraliz_grades.tpa.soi", "Tu ne peux pas te téléporter vers toi-même."));
        // joueur caché par vanish du staff : introuvable pour qui n'est pas du staff
        if (!VanishServeur.visible(p, cible)) return refus(p, Component.translatable("argument.entity.notfound.player"));
        Component non = empechement(p);
        if (non != null) return refus(p, non);
        Component nonCible = empechementCible(cible);
        if (nonCible != null && !staff(p)) return refus(p, nonCible);
        long reste = reste(p.getUUID());
        if (reste > 0 && !staff(p)) {
            return refus(p, Component.translatableWithFallback("heraliz_grades.tpa.recharge", "Prochaine téléportation dans %s.", duree(reste)));
        }
        // 23/12 : une demande encore en attente n'est pas renvoyée (avant : chaque /tpa répété écrivait deux lignes de plus
        // dans le chat de l'autre, sans limite), et pas plus d'une demande toutes les 5 s en changeant de joueur
        long maintenant = System.currentTimeMillis();
        for (Map<UUID, Demande> m : RECUES.values()) {
            Demande d = m.get(p.getUUID());
            if (d == null || d.fin() <= maintenant) continue;
            if (d.cible().equals(cible.getUUID())) {
                return refus(p, Component.translatableWithFallback("heraliz_grades.tpa.deja",
                        "Ta demande à %s attend encore sa réponse (60 s au plus).", cible.getDisplayName()));
            }
            if (d.fin() - maintenant > EXPIRATION_MS - ECART_DEMANDES_MS) {
                return refus(p, Component.translatableWithFallback("message.heraliz_grades.lien.attends", "Attends un peu avant de recommencer."));
            }
        }
        // une seule demande à la fois par demandeur : l'ancienne tombe
        RECUES.values().forEach(m -> m.remove(p.getUUID()));
        RECUES.computeIfAbsent(cible.getUUID(), k -> new HashMap<>())
                .put(p.getUUID(), new Demande(p.getUUID(), cible.getUUID(), System.currentTimeMillis() + EXPIRATION_MS));
        String nom = p.getGameProfile().getName();
        Component oui = Component.translatableWithFallback("heraliz_grades.tpa.bouton_oui", "[Accepter]").withStyle(Style.EMPTY
                .withColor(ChatFormatting.GREEN).withBold(true)
                .withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND, "/tpa accepter " + nom))
                .withHoverEvent(new HoverEvent(HoverEvent.Action.SHOW_TEXT, Component.literal("/tpa accepter " + nom))));
        Component nonB = Component.translatableWithFallback("heraliz_grades.tpa.bouton_non", "[Refuser]").withStyle(Style.EMPTY
                .withColor(ChatFormatting.RED).withBold(true)
                .withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND, "/tpa refuser " + nom))
                .withHoverEvent(new HoverEvent(HoverEvent.Action.SHOW_TEXT, Component.literal("/tpa refuser " + nom))));
        cible.sendSystemMessage(Component.translatableWithFallback("heraliz_grades.tpa.recue", "%s veut se téléporter vers toi (60 s pour répondre).",
                p.getDisplayName()).withStyle(ChatFormatting.GOLD));
        cible.sendSystemMessage(Component.empty().append(oui).append(Component.literal("  ")).append(nonB));
        p.sendSystemMessage(Component.translatableWithFallback("heraliz_grades.tpa.envoyee", "Demande envoyée à %s.", cible.getDisplayName())
                .withStyle(ChatFormatting.GOLD));
        return 1;
    }

    /** Demande à laquelle répond le joueur : celle du demandeur nommé, sinon la plus récente encore valable. */
    private static Demande prendre(ServerPlayer cible, ServerPlayer demandeur) {
        Map<UUID, Demande> m = RECUES.get(cible.getUUID());
        if (m == null) return null;
        long now = System.currentTimeMillis();
        m.values().removeIf(d -> d.fin() < now);
        Demande d = null;
        if (demandeur != null) d = m.remove(demandeur.getUUID());
        else {
            for (Demande x : m.values()) if (d == null || x.fin() > d.fin()) d = x;
            if (d != null) m.remove(d.demandeur());
        }
        if (m.isEmpty()) RECUES.remove(cible.getUUID());
        return d;
    }

    private static int accepter(ServerPlayer cible, ServerPlayer nomme) {
        Demande d = prendre(cible, nomme);
        if (d == null) return refus(cible, Component.translatableWithFallback("heraliz_grades.tpa.aucune", "Aucune demande de téléportation en attente."));
        ServerPlayer p = cible.server.getPlayerList().getPlayer(d.demandeur());
        if (p == null) return refus(cible, Component.translatableWithFallback("heraliz_grades.tpa.parti", "Ce joueur n'est plus connecté."));
        if (enMatch(cible)) return refus(cible, Component.translatableWithFallback("heraliz_grades.tpa.match", "Impossible pendant un match."));
        // 18/11 : dans une zone sans téléportation (ville ou grosse zone de loot), on n'accepte pas ; la demande reste en
        // attente (jusqu'à ses 60 s) : sorti de la zone, il l'accepte encore ; celui qui demandait le sait
        String zone = staff(p) ? null : zoneSansTp(cible);
        if (zone != null) {
            RECUES.computeIfAbsent(cible.getUUID(), k -> new HashMap<>()).put(d.demandeur(), d);
            refus(p, Component.translatableWithFallback("heraliz_grades.tpa.zone_demandeur",
                    "%1$s est dans la zone « %2$s » : il doit en sortir pour accepter.", cible.getDisplayName(), zone));
            return refus(cible, Component.translatableWithFallback("heraliz_grades.tpa.zone_accepter",
                    "Pas de téléportation dans la zone « %s » : sors-en pour accepter (la demande attend encore).", zone));
        }
        if (!staff(p) && cible.level().dimension() != Level.OVERWORLD) {
            return refus(cible, Component.translatableWithFallback("heraliz_grades.tpa.carte", "Le /tpa ne marche que sur la carte, vers un joueur sur la carte."));
        }
        // 15/11 (audit C1, demande du propriétaire) : dans la zone de la base de son clan, il faut le droit de clan « Accepter
        // un /tpa dans la base » pour y faire venir quelqu'un (CRac) ; celui qui demandait le sait aussi
        if (!staff(p) && tpaRefuseeDansBase(cible)) {
            // la demande reste en attente (jusqu'à ses 60 s) : sorti de la base, il l'accepte encore, comme le dit son message
            RECUES.computeIfAbsent(cible.getUUID(), k -> new HashMap<>()).put(d.demandeur(), d);
            refus(p, baseRefusDemandeur(cible));
            return refus(cible, Component.translatableWithFallback("heraliz_grades.tpa.base",
                    "Tu es dans la base de ton clan sans le droit « Accepter un /tpa dans la base » : personne ne peut t'y rejoindre. Sors de la base pour accepter."));
        }
        Component non = empechement(p);
        if (non == null && !staff(p)) non = rechargeEnCours(p);
        if (non != null) {
            refus(p, non);
            return refus(cible, Component.translatableWithFallback("heraliz_grades.tpa.impossible", "%s ne peut pas venir pour le moment.", p.getDisplayName()));
        }
        int delai = delaiTicks(p.getUUID());
        cible.sendSystemMessage(Component.translatableWithFallback("heraliz_grades.tpa.acceptee_cible_s", "Tu as accepté : %1$s arrive dans %2$s s.",
                p.getDisplayName(), String.valueOf(staff(p) ? 0 : delai / 20)).withStyle(ChatFormatting.GOLD));
        if (staff(p) || delai <= 0) {
            teleporter(p, cible);
            return 1;
        }
        ATTENTES.put(p.getUUID(), new Attente(cible.getUUID(), p.position(), p.getHealth(), ticks + delai));
        p.sendSystemMessage(Component.translatableWithFallback("heraliz_grades.tpa.acceptee_s", "%1$s a accepté : téléportation dans %2$s s, ne bouge pas.",
                cible.getDisplayName(), String.valueOf(delai / 20)).withStyle(ChatFormatting.GOLD));
        return 1;
    }

    private static int refuser(ServerPlayer cible, ServerPlayer nomme) {
        Demande d = prendre(cible, nomme);
        if (d == null) return refus(cible, Component.translatableWithFallback("heraliz_grades.tpa.aucune", "Aucune demande de téléportation en attente."));
        ServerPlayer p = cible.server.getPlayerList().getPlayer(d.demandeur());
        if (p != null) refus(p, Component.translatableWithFallback("heraliz_grades.tpa.refusee", "%s a refusé ta demande.", cible.getDisplayName()));
        cible.sendSystemMessage(Component.translatableWithFallback("heraliz_grades.tpa.refusee_cible", "Demande refusée.").withStyle(ChatFormatting.GRAY));
        return 1;
    }

    /**
     * 19/11 (audit des lenteurs, C1) : par le noyau (api.Arrivees) : l'arrivée, autour d'un joueur, est presque toujours
     * déjà chargée (départ tout de suite) ; sinon départ dès qu'elle l'est, 3 s au plus, à la place où est alors la cible.
     */
    private static void teleporter(ServerPlayer p, ServerPlayer cible) {
        fr.heraliz.noyau.api.Arrivees.puis(p, cible.serverLevel(), cible.getX(), cible.getZ(), () -> {
            if (cible.hasDisconnected()) return;   // partie entre-temps : rien ne part
            if (p.isPassenger()) p.stopRiding();
            p.teleportTo(cible.serverLevel(), cible.getX(), cible.getY(), cible.getZ(), cible.getYRot(), cible.getXRot());
            p.setDeltaMovement(Vec3.ZERO);
            p.hurtMarked = true;
            if (!staff(p)) noterRecharge(p.getUUID(), recharge(p.getUUID()));
            p.sendSystemMessage(Component.translatableWithFallback("heraliz_grades.tpa.arrive", "Téléporté vers %s.", cible.getDisplayName())
                    .withStyle(ChatFormatting.GOLD));
        });
    }

    private static void tick(TickEvent.ServerTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        ticks++;
        if (ATTENTES.isEmpty()) return;
        MinecraftServer srv = e.getServer();
        ATTENTES.entrySet().removeIf(en -> {
            ServerPlayer p = srv.getPlayerList().getPlayer(en.getKey());
            Attente a = en.getValue();
            if (p == null || p.isDeadOrDying()) return true;
            ServerPlayer cible = srv.getPlayerList().getPlayer(a.cible());
            if (cible == null || cible.isDeadOrDying()) {
                refus(p, Component.translatableWithFallback("heraliz_grades.tpa.parti", "Ce joueur n'est plus connecté."));
                return true;
            }
            Vec3 nd = Immobile.suivre(p, a.depart());
            if (nd != a.depart() && nd != null) {
                a = new Attente(a.cible(), nd, a.vie(), a.fin());
                en.setValue(a);
            }
            if (nd == null || p.getHealth() < a.vie()) {
                refus(p, Component.translatableWithFallback("heraliz_grades.tpa.annule", "Téléportation annulée : tu as bougé."));
                return true;
            }
            if (ticks < a.fin()) return false;
            Component non = empechement(p);
            if (non == null && !staff(p)) non = empechementCible(cible);
            if (non == null && !staff(p)) non = rechargeEnCours(p);
            // 15/11 (audit C1) : celui qui accueille est entré entre-temps dans la base de son clan sans le droit d'y faire
            // venir quelqu'un : rien ne part, les deux le savent
            if (non == null && !staff(p) && tpaRefuseeDansBase(cible)) {
                non = baseRefusDemandeur(cible);
                refus(cible, Component.translatableWithFallback("heraliz_grades.tpa.base_depart",
                        "Téléportation de %s annulée : tu es dans la base de ton clan sans le droit « Accepter un /tpa dans la base ».",
                        p.getDisplayName()));
            }
            if (non != null) refus(p, non);
            else teleporter(p, cible);
            return true;
        });
    }

    private static Component baseRefusDemandeur(ServerPlayer cible) {
        return Component.translatableWithFallback("heraliz_grades.tpa.base_demandeur",
                "%s est dans la base de son clan et n'a pas le droit d'y faire venir quelqu'un.", cible.getDisplayName());
    }

    /** {@code fr.heraliz.crac.api.BaseCracApi.tpaRefuseeDansBase} (CRac, par réflexion ; absent : jamais refusé). */
    private static java.lang.reflect.Method baseRefus;
    private static boolean baseCherche;

    /**
     * 15/11 (audit C1, demande du propriétaire) : le joueur est dans la zone de la base de son clan et n'a pas le droit de
     * clan « Accepter un /tpa dans la base » : personne ne peut l'y rejoindre par /tpa. CRac absent ou en erreur : faux.
     */
    private static boolean tpaRefuseeDansBase(ServerPlayer cible) {
        if (!baseCherche) {
            baseCherche = true;
            try {
                baseRefus = Class.forName("fr.heraliz.crac.api.BaseCracApi").getMethod("tpaRefuseeDansBase", ServerPlayer.class);
            } catch (ReflectiveOperationException | LinkageError e) {
                baseRefus = null;
            }
        }
        if (baseRefus == null) return false;
        try {
            return Boolean.TRUE.equals(baseRefus.invoke(null, cible));
        } catch (ReflectiveOperationException | RuntimeException e) {
            return false;
        }
    }

    // ------------------------------------------------------------------ commandes
    private static void commandes(RegisterCommandsEvent e) {
        CommandDispatcher<CommandSourceStack> d = e.getDispatcher();
        // 25/10 (tri des commandes) : une seule commande /tpa ; /tpa accepter et /tpa refuser deviennent /tpa accepter et /tpa refuser
        d.register(Commands.literal("tpa")
                // 18/11 : grosses zones de loot sans téléportation (staff)
                .then(Commands.literal("zone").requires(s -> s.hasPermission(2))
                        .then(Commands.literal("liste").executes(c -> zoneListe(c.getSource())))
                        .then(Commands.literal("ajouter")
                                .then(Commands.argument("rayon", IntegerArgumentType.integer(10, 2000))
                                        .then(Commands.argument("nom", StringArgumentType.greedyString())
                                                .executes(c -> zoneAjouter(c.getSource(), IntegerArgumentType.getInteger(c, "rayon"),
                                                        StringArgumentType.getString(c, "nom").trim())))))
                        .then(Commands.literal("retirer")
                                .then(Commands.argument("nom", StringArgumentType.greedyString())
                                        .executes(c -> zoneRetirer(c.getSource(), StringArgumentType.getString(c, "nom").trim())))))
                .then(Commands.literal("accepter")
                        .executes(c -> accepter(c.getSource().getPlayerOrException(), null))
                        .then(Commands.argument("joueur", EntityArgument.player())
                                .executes(c -> accepter(c.getSource().getPlayerOrException(), joueur(c)))))
                .then(Commands.literal("refuser")
                        .executes(c -> refuser(c.getSource().getPlayerOrException(), null))
                        .then(Commands.argument("joueur", EntityArgument.player())
                                .executes(c -> refuser(c.getSource().getPlayerOrException(), joueur(c)))))
                .then(Commands.argument("joueur", EntityArgument.player())
                        .executes(c -> demander(c.getSource().getPlayerOrException(), EntityArgument.getPlayer(c, "joueur")))));
    }

    private static ServerPlayer joueur(com.mojang.brigadier.context.CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
        return EntityArgument.getPlayer(c, "joueur");
    }
}
