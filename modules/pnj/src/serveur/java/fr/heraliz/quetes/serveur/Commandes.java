package fr.heraliz.quetes.serveur;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import fr.heraliz.quetes.HeralizQuetes;
import fr.heraliz.quetes.Texte;
import fr.heraliz.quetes.entite.Pnj;
import fr.heraliz.quetes.objet.Baguette;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.core.registries.Registries;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.Locale;

/**
 * Commandes : {@code /quetes} (tous les joueurs : le journal) ; {@code /pnj} et {@code /quete} (staff, permission 2) pour
 * poser les PNJ, les points de quête, relire les fichiers et aider un joueur. Réponses en message direct.
 */
final class Commandes {
    private Commandes() {
    }

    private static final SuggestionProvider<CommandSourceStack> PNJ_IDS = (c, b) ->
            SharedSuggestionProvider.suggest(Catalogue.tous().stream().map(p -> p.id), b);
    private static final SuggestionProvider<CommandSourceStack> POINTS = (c, b) ->
            SharedSuggestionProvider.suggest(Moteur.points().tous().stream().map(Points.Point::id), b);
    private static final SuggestionProvider<CommandSourceStack> POINTS_GUIDE = (c, b) ->
            SharedSuggestionProvider.suggest(PointsGuide.IDS, b);
    private static final SuggestionProvider<CommandSourceStack> GROUPES = (c, b) ->
            SharedSuggestionProvider.suggest(Moteur.points().tous().stream().map(Points.Point::groupe).distinct(), b);

    static void enregistrer(CommandDispatcher<CommandSourceStack> d) {
        // 02/11 (audit point 36) : plus de « /quete recharger » ; /recharger (noyau) relit les PNJ, les quêtes, les quêtes du
        // jour, les marchands et le recycleur (/recharger quetes pour eux seuls)
        inscrireRechargement("quetes", Commandes::recharger);
        // 20/10 : remise à zéro complète d'un joueur (op seulement), « confirmer » pour éviter un accident
        d.register(Commands.literal("wipe").requires(src -> src.hasPermission(4))
                .then(WipeServeur.commande())
                .then(WipeServeur.commandeReouverture())
                .then(Commands.argument("joueur", EntityArgument.player())
                        .then(Commands.literal("confirmer").executes(c -> wipe(c, EntityArgument.getPlayer(c, "joueur"))))));
        d.register(Commands.literal("quetes").executes(c -> {
            Moteur.envoyerJournal(c.getSource().getPlayerOrException(), true);
            return 1;
        }));
        // bourses de hérals (18/11) : le staff voit le registre et peut en donner une (essais, dédommagement). 21/11 (audit) :
        // « donner » crée de l'argent, donc mêmes règles que /eco donner (28/10) : op 4 connecté sur AuthMe, ou la console
        // (avant : op 2, une bourse de 1 000 000 hérals à chaque commande)
        d.register(Commands.literal("bourse").requires(s -> s.hasPermission(2))
                .then(Commands.literal("info").executes(c -> {
                    long[] i = Bourses.info();
                    c.getSource().sendSuccess(() -> i[2] != 0
                            ? Component.translatableWithFallback("heraliz_quetes.bourse.cmd.bloquees",
                                    "Bourses BLOQUÉES (registre illisible ou écriture ratée) : voir le journal du serveur.")
                            : Component.translatableWithFallback("heraliz_quetes.bourse.cmd.info", "Bourses valables : %s, pour %s hérals en tout.",
                                    i[0], Ponts.nombre(i[1])), false);
                    return 1;
                }))
                .then(Commands.literal("donner").requires(s -> s.hasPermission(4)).then(Commands.argument("joueur", EntityArgument.player())
                        .then(Commands.argument("herals", com.mojang.brigadier.arguments.LongArgumentType.longArg(1, 1_000_000)).executes(c -> {
                            if (c.getSource().getEntity() instanceof ServerPlayer staff && !Ponts.authentifie(staff)) {
                                c.getSource().sendFailure(Component.translatableWithFallback("heraliz_quetes.bourse.cmd.login",
                                        "Connecte-toi d'abord avec /login."));
                                return 0;
                            }
                            ServerPlayer p = EntityArgument.getPlayer(c, "joueur");
                            long n = com.mojang.brigadier.arguments.LongArgumentType.getLong(c, "herals");
                            if (Bourses.donner(p, n, c.getSource().getTextName()) == null) {
                                c.getSource().sendFailure(Component.translatableWithFallback("heraliz_quetes.bourse.cmd.bloquees",
                                        "Bourses BLOQUÉES (registre illisible ou écriture ratée) : voir le journal du serveur."));
                                return 0;
                            }
                            c.getSource().sendSuccess(() -> Component.translatableWithFallback("heraliz_quetes.bourse.cmd.donnee",
                                    "Bourse de %s hérals donnée à %s.", Ponts.nombre(n), p.getGameProfile().getName()), true);
                            return 1;
                        })))));
        // quêtes du jour (26/10) : /journalieres ouvre le menu ; le staff (op 2) voit l'état d'un joueur ou relance sa remise
        d.register(Commands.literal("journalieres").executes(c -> {
            Journalieres.envoyer(c.getSource().getPlayerOrException(), true);
            return 1;
        }).then(Commands.literal("voir").requires(s -> s.hasPermission(2)).then(Commands.argument("joueur", EntityArgument.player())
                .executes(c -> {
                    ServerPlayer p = EntityArgument.getPlayer(c, "joueur");
                    c.getSource().sendSuccess(() -> Component.literal(p.getGameProfile().getName() + " : " + Journalieres.resume(p)), false);
                    return 1;
                }))).then(Commands.literal("remettre").requires(s -> s.hasPermission(2)).then(Commands.argument("joueur", EntityArgument.player())
                .executes(c -> {
                    ServerPlayer p = EntityArgument.getPlayer(c, "joueur");
                    Journalieres.remettre(p, Journalieres.etat(p));
                    c.getSource().sendSuccess(() -> Component.literal(p.getGameProfile().getName() + " : " + Journalieres.resume(p)), false);
                    return 1;
                }))));
        // 02/11 (audit point 36) : outil d'essai des quêtes du jour (quête forcée, progression ajoutée, minuit simulé), seulement
        // sur un serveur d'essai qui a le banc (heraliz_banc, jamais livré avec le serveur normal ; scripts de capture)
        if (essais()) d.register(Commands.literal("journalieres").then(Commands.literal("essai").requires(s -> s.hasPermission(4)).then(Commands.argument("joueur", EntityArgument.player())
                .then(Commands.literal("forcer").then(Commands.argument("difficulte", StringArgumentType.word())
                        .then(Commands.argument("quete", StringArgumentType.word()).executes(c -> essaiJour(c, "forcer",
                                StringArgumentType.getString(c, "difficulte"), StringArgumentType.getString(c, "quete"), 0)))))
                .then(Commands.literal("avancer").then(Commands.argument("n", com.mojang.brigadier.arguments.IntegerArgumentType.integer(1, 100000))
                        .executes(c -> essaiJour(c, "avancer", "", "", com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(c, "n")))))
                .then(Commands.literal("minuit").executes(c -> essaiJour(c, "minuit", "", "", 0))))));

        d.register(Commands.literal("pnj").requires(s -> s.hasPermission(2))
                .then(Commands.literal("creer").then(Commands.argument("id", StringArgumentType.word()).suggests(PNJ_IDS)
                        .executes(c -> creer(c, StringArgumentType.getString(c, "id")))))
                .then(Commands.literal("deplacer").then(Commands.argument("id", StringArgumentType.word()).suggests(PNJ_IDS)
                        .executes(c -> deplacer(c, StringArgumentType.getString(c, "id")))))
                .then(Commands.literal("retirer").then(Commands.argument("id", StringArgumentType.word()).suggests(PNJ_IDS)
                        .executes(c -> retirer(c, StringArgumentType.getString(c, "id")))))
                .then(Commands.literal("skin").then(Commands.argument("id", StringArgumentType.word()).suggests(PNJ_IDS)
                        .then(Commands.argument("skin", StringArgumentType.word())
                                .executes(c -> skin(c, StringArgumentType.getString(c, "id"), StringArgumentType.getString(c, "skin"))))))
                .then(Commands.literal("bras").then(Commands.argument("id", StringArgumentType.word()).suggests(PNJ_IDS)
                        .then(Commands.literal("fins").executes(c -> bras(c, StringArgumentType.getString(c, "id"), true)))
                        .then(Commands.literal("larges").executes(c -> bras(c, StringArgumentType.getString(c, "id"), false)))))
                .then(Commands.literal("apparence").then(Commands.argument("id", StringArgumentType.word()).suggests(PNJ_IDS)
                        .then(Commands.literal("moi").executes(c -> apparenceMoi(c, StringArgumentType.getString(c, "id"))))
                        .then(Commands.literal("fichier").executes(c -> apparenceFichier(c, StringArgumentType.getString(c, "id"))))
                        .then(Commands.literal("aucune").executes(c -> apparenceAucune(c, StringArgumentType.getString(c, "id"))))))
                .then(Commands.literal("liste").executes(Commandes::listePnj)));

        EditionMarchands.commandes(d);

        // 28/10 : points d'intérêt de la visite du Guide (casino, armurier, coffre, caisses, borne, recycleur)
        d.register(Commands.literal("guide").requires(s -> s.hasPermission(2))
                .then(Commands.literal("point").then(Commands.argument("id", StringArgumentType.word()).suggests(POINTS_GUIDE)
                        .executes(c -> poserPointGuide(c, StringArgumentType.getString(c, "id")))))
                .then(Commands.literal("retirer").then(Commands.argument("id", StringArgumentType.word()).suggests(POINTS_GUIDE)
                        .executes(c -> retirerPointGuide(c, StringArgumentType.getString(c, "id")))))
                .then(Commands.literal("points").executes(Commandes::listePointsGuide))
                .then(Commands.literal("visite").executes(c -> {
                    Accueil.visite(c.getSource().getPlayerOrException());
                    return 1;
                })));

        d.register(Commands.literal("quete").requires(s -> s.hasPermission(2))
                .then(Commands.literal("baguette").then(Commands.argument("groupe", StringArgumentType.word()).suggests(GROUPES)
                        .executes(c -> baguette(c, StringArgumentType.getString(c, "groupe")))))
                .then(Commands.literal("point")
                        .then(Commands.literal("ajouter").then(Commands.argument("groupe", StringArgumentType.word()).suggests(GROUPES)
                                .executes(c -> ajouterPoint(c, StringArgumentType.getString(c, "groupe"), ""))
                                .then(Commands.argument("nom", StringArgumentType.greedyString())
                                        .executes(c -> ajouterPoint(c, StringArgumentType.getString(c, "groupe"), StringArgumentType.getString(c, "nom"))))))
                        .then(Commands.literal("retirer").then(Commands.argument("id", StringArgumentType.word()).suggests(POINTS)
                                .executes(c -> retirerPoint(c, StringArgumentType.getString(c, "id")))))
                        .then(Commands.literal("nom").then(Commands.argument("id", StringArgumentType.word()).suggests(POINTS)
                                .then(Commands.argument("nom", StringArgumentType.greedyString())
                                        .executes(c -> nommerPoint(c, StringArgumentType.getString(c, "id"), StringArgumentType.getString(c, "nom"))))))
                        .then(Commands.literal("tp").then(Commands.argument("id", StringArgumentType.word()).suggests(POINTS)
                                .executes(c -> tpPoint(c, StringArgumentType.getString(c, "id"))))))
                .then(Commands.literal("points").executes(c -> listePoints(c, ""))
                        // 17/11 : changement de carte : effacer les points restés sur l'ancienne (op 4, console comprise)
                        .then(Commands.literal("vider_carte").requires(s -> s.hasPermission(4))
                                .then(Commands.literal("confirmer").executes(Commandes::viderCarte)))
                        .then(Commands.argument("groupe", StringArgumentType.word()).suggests(GROUPES)
                                .executes(c -> listePoints(c, StringArgumentType.getString(c, "groupe")))))
                .then(Commands.literal("joueur").then(Commands.argument("joueur", EntityArgument.player())
                        .executes(c -> voirJoueur(c, EntityArgument.getPlayer(c, "joueur")))))
                // 02/11 (audit point 36) : finir (dépannage, donne la récompense) réservé aux op 4
                .then(Commands.literal("finir").requires(s -> s.hasPermission(4)).then(Commands.argument("joueur", EntityArgument.player())
                        .then(Commands.argument("cle", StringArgumentType.greedyString())
                                .executes(c -> finir(c, EntityArgument.getPlayer(c, "joueur"), StringArgumentType.getString(c, "cle"))))))
                // 21/11 (audit de validation, choix du propriétaire) : remettre à zéro laisse refaire les quêtes de Varga et
                // toucher de nouveau leurs hérals et points de saison : op 4 connecté sur AuthMe (comme /bourse donner)
                .then(Commands.literal("reset").requires(s -> s.hasPermission(4)).then(Commands.argument("joueur", EntityArgument.player())
                        .executes(c -> reset(c, EntityArgument.getPlayer(c, "joueur"))))));
        // 02/11 (audit point 36) : donner une quête (que /quete finir termine aussitôt avec sa récompense) est un outil d'essai :
        // seulement avec le banc (heraliz_banc, serveur d'essai ; scripts de capture). Ajouté au /quete existant.
        if (essais()) d.register(Commands.literal("quete").then(Commands.literal("donner").then(Commands.argument("joueur", EntityArgument.player())
                .then(Commands.argument("pnj", StringArgumentType.word()).suggests(PNJ_IDS)
                        .then(Commands.argument("quete", StringArgumentType.word())
                                .executes(c -> donnerQuete(c, EntityArgument.getPlayer(c, "joueur"),
                                        StringArgumentType.getString(c, "pnj"), StringArgumentType.getString(c, "quete"))))))));
    }

    /**
     * Inscrit un rechargement dans /recharger du noyau (fr.heraliz.noyau.api.Rechargements), par réflexion : aucune
     * dépendance de compilation. Sans le noyau, ces fichiers ne se relisent qu'au redémarrage (dit dans le journal).
     */
    static void inscrireRechargement(String nom, java.util.function.ToIntFunction<CommandSourceStack> action) {
        try {
            Class.forName("fr.heraliz.noyau.api.Rechargements").getMethod("ajouter", String.class, java.util.function.ToIntFunction.class)
                    .invoke(null, nom, action);
        } catch (ReflectiveOperationException | LinkageError e) {
            com.mojang.logging.LogUtils.getLogger().warn("[Quêtes] /recharger du noyau introuvable : « {} » ne se relit qu'au redémarrage ({})", nom, e.toString());
        }
    }

    /** Outils d'essai (quête donnée, quêtes du jour forcées) : seulement sur un serveur d'essai qui a le banc (heraliz_banc). */
    private static boolean essais() {
        net.minecraftforge.fml.ModList l = net.minecraftforge.fml.ModList.get();
        return l != null && l.isLoaded("heraliz_banc");
    }

    private static void dire(CommandContext<CommandSourceStack> c, String cle, String fr, Object... args) {
        c.getSource().sendSuccess(() -> Component.translatableWithFallback(cle, fr, args), false);
    }

    private static int erreur(CommandContext<CommandSourceStack> c, String cle, String fr, Object... args) {
        c.getSource().sendFailure(Component.translatableWithFallback(cle, fr, args));
        return 0;
    }

    // ------------------------------------------------------------------ PNJ
    static List<Pnj> trouver(String id) {
        List<Pnj> l = new ArrayList<>();
        for (ServerLevel lvl : Moteur.serveur.getAllLevels()) {
            for (Entity e : lvl.getAllEntities()) if (e instanceof Pnj p && p.pnjId().equals(id)) l.add(p);
        }
        return l;
    }

    /** Pose le PNJ {@code id} là où se tient ce joueur, tourné comme lui (null si impossible). */
    static Pnj poser(ServerPlayer moi, String id) {
        Defs.Pnj def = Catalogue.pnj(id);
        Pnj pnj = HeralizQuetes.PNJ.get().create(moi.serverLevel());
        if (pnj == null) return null;
        pnj.moveTo(moi.getX(), moi.getY(), moi.getZ(), moi.getYRot(), 0);
        pnj.setYHeadRot(moi.getYRot());
        pnj.setYBodyRot(moi.getYRot());
        pnj.definirId(id);
        pnj.definirNom(def == null || def.nom.vide() ? Texte.fr(id) : def.nom);
        if (def != null) {
            pnj.definirSkin(def.skin);
            pnj.definirBrasFins(def.brasFins);
            if (def.apparence != null) pnj.definirApparence(def.apparence, false);
        }
        moi.serverLevel().addFreshEntity(pnj);
        return pnj;
    }

    private static int creer(CommandContext<CommandSourceStack> c, String id) throws CommandSyntaxException {
        ServerPlayer moi = c.getSource().getPlayerOrException();
        id = id.toLowerCase(Locale.ROOT);
        Defs.Pnj def = Catalogue.pnj(id);
        if (poser(moi, id) == null) return 0;
        int deja = trouver(id).size() - 1;
        dire(c, "heraliz_quetes.cmd.pnj_cree", "PNJ « %s » posé ici.", id);
        if (def == null) erreur(c, "heraliz_quetes.cmd.pnj_sans_fichier", "Ce PNJ (%s) n'a pas de fichier dans config/heraliz_quetes/pnj/.", id);
        if (deja > 0) erreur(c, "heraliz_quetes.cmd.pnj_double", "Attention : %s autre(s) PNJ « %s » existe(nt) déjà (/pnj retirer pour les enlever).", deja, id);
        return 1;
    }

    private static int deplacer(CommandContext<CommandSourceStack> c, String id) throws CommandSyntaxException {
        ServerPlayer moi = c.getSource().getPlayerOrException();
        List<Pnj> l = trouver(id);
        if (l.isEmpty()) return erreur(c, "heraliz_quetes.cmd.pnj_introuvable", "Aucun PNJ « %s » chargé (il faut être près de lui, ou le recréer).", id);
        Pnj p = l.get(0);
        if (p.level() != moi.level()) {
            p.discard();
            return creer(c, id);
        }
        p.moveTo(moi.getX(), moi.getY(), moi.getZ(), moi.getYRot(), 0);
        p.setYHeadRot(moi.getYRot());
        p.setYBodyRot(moi.getYRot());
        dire(c, "heraliz_quetes.cmd.pnj_deplace", "PNJ « %s » déplacé ici.", id);
        return 1;
    }

    private static int retirer(CommandContext<CommandSourceStack> c, String id) {
        List<Pnj> l = trouver(id);
        for (Pnj p : l) p.discard();
        dire(c, "heraliz_quetes.cmd.pnj_retire", "%s PNJ « %s » retiré(s).", l.size(), id);
        return l.size();
    }

    private static int skin(CommandContext<CommandSourceStack> c, String id, String skin) {
        List<Pnj> l = trouver(id);
        for (Pnj p : l) p.definirSkin(skin.equals("defaut") ? "" : skin);
        dire(c, "heraliz_quetes.cmd.pnj_skin", "Skin « %s » pour %s PNJ (fichier textures/pnj/%s.png du jar joueur).", skin, l.size(), skin);
        return l.size();
    }

    /** Le PNJ prend le personnage CaraCrea du staff qui tape la commande (fait dans /perso). */
    private static int apparenceMoi(CommandContext<CommandSourceStack> c, String id) throws CommandSyntaxException {
        CompoundTag a = Apparences.deJoueur(c.getSource().getPlayerOrException());
        if (a == null) return erreur(c, "heraliz_quetes.cmd.apparence_sans", "Tu n'as pas encore de personnage CaraCrea (/perso).");
        List<Pnj> l = trouver(id);
        if (l.isEmpty()) return erreur(c, "heraliz_quetes.cmd.pnj_introuvable", "Aucun PNJ « %s » chargé (il faut être près de lui, ou le recréer).", id);
        for (Pnj p : l) p.definirApparence(a, true);
        dire(c, "heraliz_quetes.cmd.apparence_moi", "%s PNJ « %s » prend ton personnage CaraCrea. Pour la garder dans son fichier : %s", l.size(), id, Apparences.decrire(a));
        return l.size();
    }

    /** Retour à l'apparence écrite dans le fichier du PNJ (sinon son skin). */
    private static int apparenceFichier(CommandContext<CommandSourceStack> c, String id) {
        Defs.Pnj def = Catalogue.pnj(id);
        CompoundTag a = def == null ? null : def.apparence;
        List<Pnj> l = trouver(id);
        for (Pnj p : l) p.definirApparence(a, false);
        dire(c, "heraliz_quetes.cmd.apparence_fichier", "%s PNJ « %s » : apparence de son fichier.", l.size(), id);
        return l.size();
    }

    /** Plus d'apparence CaraCrea : le skin du PNJ (ou Steve / Alex), jusqu'à /pnj apparence fichier. */
    private static int apparenceAucune(CommandContext<CommandSourceStack> c, String id) {
        List<Pnj> l = trouver(id);
        for (Pnj p : l) p.definirApparence(new CompoundTag(), true);
        dire(c, "heraliz_quetes.cmd.apparence_aucune", "%s PNJ « %s » : plus d'apparence CaraCrea (skin du PNJ).", l.size(), id);
        return l.size();
    }

    private static int bras(CommandContext<CommandSourceStack> c, String id, boolean fins) {
        List<Pnj> l = trouver(id);
        for (Pnj p : l) p.definirBrasFins(fins);
        dire(c, "heraliz_quetes.cmd.pnj_bras", "Bras changés pour %s PNJ.", l.size());
        return l.size();
    }

    private static int listePnj(CommandContext<CommandSourceStack> c) {
        for (Defs.Pnj p : Catalogue.tous()) {
            dire(c, "heraliz_quetes.cmd.pnj_ligne", "%s (%s) : %s quêtes de suite, %s modèles de contrats, %s posé(s) et chargé(s)",
                    p.id, p.nom.francais(), p.suite.size(), p.contrats.size(), trouver(p.id).size());
        }
        return 1;
    }

    // ------------------------------------------------------------------ points
    private static int baguette(CommandContext<CommandSourceStack> c, String groupe) throws CommandSyntaxException {
        ServerPlayer moi = c.getSource().getPlayerOrException();
        ItemStack s = new ItemStack(HeralizQuetes.BAGUETTE.get());
        s.getOrCreateTag().putString(Baguette.GROUPE, groupe.toLowerCase(Locale.ROOT));
        s.setHoverName(Component.translatableWithFallback("item.heraliz_quetes.baguette.nom", "Baguette de quête : %s", groupe.toLowerCase(Locale.ROOT)));
        ObjetsARendre.donner(moi, s); // 02/11 : jamais au sol
        dire(c, "heraliz_quetes.cmd.baguette", "Baguette du groupe « %s » : clic droit sur un bloc = un point ; accroupi + clic droit = retirer.", groupe);
        return 1;
    }

    private static int ajouterPoint(CommandContext<CommandSourceStack> c, String groupe, String nom) throws CommandSyntaxException {
        ServerPlayer moi = c.getSource().getPlayerOrException();
        Points.Point p = Moteur.points().ajouter(groupe, moi.level().dimension().location(), moi.blockPosition(), nom);
        dire(c, "heraliz_quetes.cmd.point_ajoute", "Point %s posé en %s %s %s.", p.id(), p.pos().getX(), p.pos().getY(), p.pos().getZ());
        return 1;
    }

    // ------------------------------------------------------------------ points de la visite du Guide (28/10)
    private static int poserPointGuide(CommandContext<CommandSourceStack> c, String id) throws CommandSyntaxException {
        ServerPlayer moi = c.getSource().getPlayerOrException();
        if (!PointsGuide.IDS.contains(id)) {
            return erreur(c, "heraliz_quetes.cmd.guide_inconnu", "Point de la visite inconnu : %s (%s)", id, String.join(", ", PointsGuide.IDS));
        }
        PointsGuide.Point pt = PointsGuide.poser(moi, id);
        if (pt == null) return erreur(c, "heraliz_quetes.cmd.guide_erreur", "Enregistrement impossible (voir le journal du serveur).");
        dire(c, "heraliz_quetes.cmd.guide_pose", "Point « %s » de la visite posé : la caméra regardera %s %s %s, d'ici (%s blocs).",
                id, (int) Math.floor(pt.x()), (int) Math.floor(pt.y()), (int) Math.floor(pt.z()), Math.round(pt.rayon()));
        return 1;
    }

    private static int retirerPointGuide(CommandContext<CommandSourceStack> c, String id) {
        if (!PointsGuide.retirer(id)) return erreur(c, "heraliz_quetes.cmd.point_inconnu", "Point inconnu : %s", id);
        dire(c, "heraliz_quetes.cmd.point_retire", "Point %s retiré.", id);
        return 1;
    }

    private static int listePointsGuide(CommandContext<CommandSourceStack> c) {
        for (String id : PointsGuide.IDS) {
            PointsGuide.Point pt = PointsGuide.point(id);
            if (pt == null) dire(c, "heraliz_quetes.cmd.guide_absent", "%s : pas posé (le Guide dit sa phrase sans caméra)", id);
            else dire(c, "heraliz_quetes.cmd.guide_ligne", "%s : %s %s %s (%s)", id, (int) Math.floor(pt.x()), (int) Math.floor(pt.y()),
                    (int) Math.floor(pt.z()), pt.monde());
        }
        return 1;
    }

    private static int retirerPoint(CommandContext<CommandSourceStack> c, String id) {
        if (!Moteur.points().retirer(id)) return erreur(c, "heraliz_quetes.cmd.point_inconnu", "Point inconnu : %s", id);
        dire(c, "heraliz_quetes.cmd.point_retire", "Point %s retiré.", id);
        return 1;
    }

    /**
     * /quete points vider_carte confirmer (17/11) : efface tous les points de quête de la carte principale, restés sur les
     * coordonnées de l'ancienne carte après un changement de carte ; ceux des autres mondes (spawn...) sont gardés.
     */
    private static int viderCarte(CommandContext<CommandSourceStack> c) {
        net.minecraft.server.MinecraftServer s = c.getSource().getServer();
        int n = Moteur.points().viderMonde(s.overworld().dimension().location().toString());
        dire(c, "heraliz_quetes.cmd.points_carte_vides", "%s point(s) de quête de la carte effacé(s) ; ceux des autres mondes sont gardés.", n);
        return Math.max(1, n);
    }

    private static int nommerPoint(CommandContext<CommandSourceStack> c, String id, String nom) {
        if (!Moteur.points().nommer(id, nom)) return erreur(c, "heraliz_quetes.cmd.point_inconnu", "Point inconnu : %s", id);
        dire(c, "heraliz_quetes.cmd.point_nomme", "Point %s : « %s ».", id, nom);
        return 1;
    }

    private static int tpPoint(CommandContext<CommandSourceStack> c, String id) throws CommandSyntaxException {
        ServerPlayer moi = c.getSource().getPlayerOrException();
        Points.Point p = Moteur.points().point(id);
        if (p == null) return erreur(c, "heraliz_quetes.cmd.point_inconnu", "Point inconnu : %s", id);
        ResourceLocation rl = ResourceLocation.tryParse(p.monde());
        ServerLevel lvl = rl == null ? null : Moteur.serveur.getLevel(ResourceKey.create(Registries.DIMENSION, rl));
        if (lvl == null) return erreur(c, "heraliz_quetes.cmd.monde_inconnu", "Monde introuvable : %s", p.monde());
        BlockPos b = p.pos();
        fr.heraliz.noyau.api.Arrivees.teleporter(moi, lvl, b.getX() + 0.5, b.getY() + 1, b.getZ() + 0.5, moi.getYRot(), moi.getXRot());   // 19/11 : arrivée chargée d'abord
        return 1;
    }

    private static int listePoints(CommandContext<CommandSourceStack> c, String groupe) {
        int n = 0;
        for (Points.Point p : Moteur.points().tous()) {
            if (!groupe.isEmpty() && !p.groupe().equals(groupe)) continue;
            n++;
            dire(c, "heraliz_quetes.cmd.point_ligne", "%s · %s %s %s %s %s", p.id(), p.monde(), p.pos().getX(), p.pos().getY(), p.pos().getZ(),
                    p.nom().isEmpty() ? "" : "« " + p.nom() + " »");
        }
        dire(c, "heraliz_quetes.cmd.points_total", "%s point(s).", n);
        return n;
    }

    /** /journalieres essai (op 4) : quête du jour forcée, avancée ou minuit simulé, pour les essais (noté au journal). */
    private static int essaiJour(CommandContext<CommandSourceStack> c, String quoi, String diff, String quete, int n) throws CommandSyntaxException {
        ServerPlayer p = EntityArgument.getPlayer(c, "joueur");
        boolean ok = Journalieres.essai(p, quoi, diff, quete, n);
        if (ok) c.getSource().sendSuccess(() -> Component.literal(p.getGameProfile().getName() + " : " + Journalieres.resume(p)), true);
        else c.getSource().sendFailure(Component.translatableWithFallback("heraliz_quetes.cmd.jour_essai", "Impossible (quête inconnue ou pas en cours)."));
        return ok ? 1 : 0;
    }

    /** Rechargement des quêtes, joué par /recharger du noyau. */
    private static int recharger(CommandSourceStack s) {
        List<String> erreurs = new java.util.ArrayList<>(Catalogue.charger());
        if (!Journalieres.charger()) erreurs.add("config/heraliz_quetes/journalieres.json illisible : quêtes du jour inchangées");
        Moteur.oublierContrats();
        Ponts.relireArmes();
        int n = Catalogue.tous().size();
        s.sendSuccess(() -> Component.translatableWithFallback("heraliz_quetes.cmd.recharge", "%s PNJ relus.", n), false);
        for (String e : erreurs) s.sendFailure(Component.literal(e));
        if (Moteur.serveur != null) for (ServerPlayer p : Moteur.serveur.getPlayerList().getPlayers()) Moteur.envoyerSuivi(p);
        return 1;
    }

    // ------------------------------------------------------------------ aider un joueur
    private static int voirJoueur(CommandContext<CommandSourceStack> c, ServerPlayer p) {
        Donnees.DJoueur j = Donnees.de(p.getUUID());
        dire(c, "heraliz_quetes.cmd.joueur", "%s : %s quête(s) en cours, %s finie(s), %s contrat(s) fini(s).", p.getGameProfile().getName(),
                j.actives.size(), j.finies.size(), j.contratsFinis);
        for (Donnees.DActive a : j.actives.values()) {
            Defs.Quete q = Moteur.def(a);
            dire(c, "heraliz_quetes.cmd.joueur_quete", "· %s « %s » étape %s/%s%s", a.cle, q == null ? "?" : q.titre.francais(), a.etape + 1,
                    q == null ? "?" : q.etapes.size(), a.aRendre ? " (à rendre)" : "");
        }
        for (var e : j.pnj.entrySet()) {
            dire(c, "heraliz_quetes.cmd.joueur_pnj", "· %s : réputation %s, suite %s", e.getKey(), e.getValue().rep, e.getValue().suite);
        }
        return 1;
    }

    private static int donnerQuete(CommandContext<CommandSourceStack> c, ServerPlayer p, String pnj, String quete) {
        Defs.Pnj def = Catalogue.pnj(pnj);
        Defs.Quete q = def == null ? null : def.quete(quete);
        if (q == null) return erreur(c, "heraliz_quetes.cmd.quete_inconnue", "Quête inconnue : %s / %s", pnj, quete);
        if (Donnees.de(p.getUUID()).actives.containsKey("s:" + pnj + ":" + quete))
            return erreur(c, "heraliz_quetes.cmd.deja", "Il a déjà cette quête.");
        Moteur.accepter(p, def, q, null);
        dire(c, "heraliz_quetes.cmd.donnee", "Quête « %s » donnée à %s.", q.titre.francais(), p.getGameProfile().getName());
        return 1;
    }

    private static int finir(CommandContext<CommandSourceStack> c, ServerPlayer p, String cle) {
        // 21/11 (validation de l'audit, choix du propriétaire) : finir donne la récompense (hérals) : op 4 connecté sur AuthMe,
        // ou la console, comme /bourse donner et /quete reset
        if (c.getSource().getEntity() instanceof ServerPlayer staff && !Ponts.authentifie(staff)) {
            c.getSource().sendFailure(Component.translatableWithFallback("heraliz_quetes.bourse.cmd.login",
                    "Connecte-toi d'abord avec /login."));
            return 0;
        }
        Donnees.DActive a = Donnees.de(p.getUUID()).actives.get(cle);
        Defs.Quete q = a == null ? null : Moteur.def(a);
        if (q == null) return erreur(c, "heraliz_quetes.cmd.pas_en_cours", "Pas de quête en cours « %s » (voir /quete joueur).", cle);
        Moteur.terminer(p, a, q);
        dire(c, "heraliz_quetes.cmd.finie", "Quête finie pour %s.", p.getGameProfile().getName());
        return 1;
    }

    /** Données du joueur gardées à la mort et qui disent « déjà fait » (cinématique, guide, Bâtisseur). */
    private static final String[] MARQUES = {"heraliz_cinematique_vue", "heraliz_cinematique_finie", "heraliz_guide_visite",
            "heraliz_batisseur_presente", "heraliz_kit_depart", "heraliz_varga_parle"};
    /** En plus pour le wipe de la réouverture (05/11) : quête du jour en cours et gains, bonus de loot (clan, objet, bons). */
    private static final String[] MARQUES_REOUVERTURE = {Journalieres.CLE, "HeralizBonusLoot", "reanimation_executions"};

    /**
     * Remise à zéro complète : cabane d'essai du tutoriel (jamais la base du clan), coffre de match, inventaire mis de côté
     * pendant le tutoriel des bases, échanges /trade en attente, tutoriel, personnage CaraCrea, quêtes, inventaire, coffre de l'Ender, Curios,
     * coffres personnels (planque, VIP), clan (retiré ; chef : direction passée au membre suivant, ou clan dissous s'il
     * était seul), hérals et compte de capsules remis à 0, marques de la cinématique et du guide ; puis le joueur est expulsé : à sa
     * reconnexion il refait toute l'arrivée (créateur de personnage, cinématique, guide). Gardés : objets à vie
     * (couteaux, skins à vie, rendus dans l'inventaire), collection de camos à vie, grades et compte AuthMe. Chaque mod
     * absent est simplement sauté (commandes passées au serveur, appels par réflexion).
     */
    private static int wipe(CommandContext<CommandSourceStack> c, ServerPlayer p) {
        String nom = p.getGameProfile().getName();
        com.mojang.logging.LogUtils.getLogger().info("[Quêtes] /wipe de {} par {}", nom, c.getSource().getTextName());
        dire(c, "heraliz_quetes.cmd.wipe", "%s a été remis à zéro : il refera toute l'arrivée à sa reconnexion.", nom);
        remettreAZero(p, List.of(), Component.translatableWithFallback("heraliz_quetes.cmd.wipe_kick",
                "Ton personnage a été remis à zéro. Reconnecte-toi pour recommencer."));
        return 1;
    }

    /**
     * Le cœur de {@code /wipe <joueur>}, repris par {@code /wipe tout} ({@link WipeServeur}) à la connexion de chaque
     * joueur : tout est remis à zéro, ses objets à vie (et {@code enPlus}, ceux trouvés dans sa base ou le coffre de son
     * clan) lui sont rendus, puis il est expulsé avec {@code message}.
     */
    static void remettreAZero(ServerPlayer p, List<ItemStack> enPlus, Component message) {
        remettreAZero(p, enPlus, message, false);
    }

    /**
     * {@code complet} (05/11, wipe de la réouverture, {@link WipeServeur}) : rien n'est rendu, pas même les objets à vie
     * (ni {@code enPlus}) ; ce qui est gardé pour lui par HeraliZ Tactique (objets à vie mis de côté, boîte aux lettres) part
     * aussi, comme ses quêtes du jour et ses bonus de loot ; ses clés de vote restent (avec les clés achetées). Ses camos et
     * emotes à vie sont effacés par {@link WipeServeur} au lancement, pour tous les joueurs d'un coup.
     */
    static void remettreAZero(ServerPlayer p, List<ItemStack> enPlus, Component message, boolean complet) {
        String nom = p.getGameProfile().getName();
        var srv = p.server;
        // 05/11 (réouverture) : écran ouvert fermé d'abord (établi, recycleur, écran de Curios...) : ses cases de fabrication
        // reviennent dans l'inventaire, vidé plus bas, au lieu de tomber au sol à l'expulsion
        if (complet && p.containerMenu != p.inventoryMenu) p.closeContainer();
        // 25/10 : clés de caisse sur le compte (HeraliZ Caisses) : celles des caisses de jeu partent, comme quand elles
        // étaient dans l'inventaire ; les clés cosmétiques achetées (Gemme, Camo, emotes) restent. Avant de vider l'inventaire.
        // 05/11 (réouverture) : les clés de vote restent aussi.
        appel("fr.heraliz.crates.api.ClesApi", complet ? "wipeReouverture" : "wipe", new Class<?>[]{UUID.class}, p.getUUID());
        // 27/10 : compte de capsules du casino (HeraliZ Casino) remis à 0, comme les hérals et les capsules de l'inventaire
        appel("fr.heraliz.casino.api.CapsulesApi", "wipe", new Class<?>[]{UUID.class}, p.getUUID());
        List<ItemStack> aVie = new ArrayList<>();
        garderAVie(aVie, p.getInventory());
        garderAVie(aVie, p.getEnderChestInventory());
        ItemStack souris = p.containerMenu.getCarried();
        if (estAVie(souris)) aVie.add(souris.copy());
        viderCoffresPerso(srv, p.getUUID(), aVie);
        for (ItemStack s : enPlus) if (!s.isEmpty()) aVie.add(s.copy());
        // 23/10 : son coffre de match (vrai inventaire d'un joueur en duel, ClashWar, Zombies) et ses échanges /trade en
        // attente partent aussi (sinon rendus après la remise à zéro) ; seuls leurs objets à vie sont gardés
        garderAVie(aVie, appelObjets("fr.heraliz.clashwar.serveur.WipeClashWar", "vider",
                new Class<?>[]{net.minecraft.server.MinecraftServer.class, UUID.class}, srv, p.getUUID()));
        garderAVie(aVie, appelObjets("fr.heraliz.grades.serveur.EchangeServeur", "wipe", new Class<?>[]{UUID.class}, p.getUUID()));
        // 28/10 : ses ventes à l'hôtel des ventes et ce qui l'y attendait
        garderAVie(aVie, appelObjets("fr.heraliz.grades.serveur.HdvApi", "wipe", new Class<?>[]{UUID.class}, p.getUUID()));
        // 03/11 : son inventaire mis de côté pendant le tutoriel des bases (CRac), comme le coffre de match : objets à vie gardés
        garderAVie(aVie, appelObjets("fr.heraliz.crac.api.WipeApi", "inventaireTutoriel",
                new Class<?>[]{net.minecraft.server.MinecraftServer.class, UUID.class}, srv, p.getUUID()));
        // 23/10 : seulement sa cabane d'essai du tutoriel, AVANT de le retirer de son clan ; plus jamais « base effacer »
        // (le groupe CRac du clan ne suit le clan que toutes les 5 s : c'était la base de tout le clan qui partait)
        appel("fr.heraliz.crac.api.WipeApi", "cabaneEssai", new Class<?>[]{net.minecraft.server.MinecraftServer.class, UUID.class},
                srv, p.getUUID());
        appel("fr.heralisz.clans.server.ClanService", "adminRetirer", new Class<?>[]{UUID.class, String.class}, p.getUUID(), nom);
        appel("fr.heralisz.economie.api.EconomieApi", "definir", new Class<?>[]{UUID.class, long.class, String.class},
                p.getUUID(), 0L, "wipe");
        CommandSourceStack console = srv.createCommandSourceStack().withSuppressedOutput();
        for (String cmd : new String[]{"tuto rejouer " + nom, "perso reset " + nom, "curios clear " + nom}) {
            try {
                srv.getCommands().performPrefixedCommand(console, cmd);
            } catch (Exception ignore) {
                // mod absent ou commande refusée : on continue
            }
        }
        resetQuetes(p);
        p.getInventory().clearContent();
        p.getEnderChestInventory().clearContent();
        p.containerMenu.setCarried(ItemStack.EMPTY);
        if (complet) {
            // 05/11 : la grille 2x2 aussi (son contenu tomberait au sol à l'expulsion), et rien n'est rendu
            p.inventoryMenu.getCraftSlots().clearContent();
            appel("fr.heraliz.tactique.serveur.ObjetsAVieServeur", "oublier", new Class<?>[]{UUID.class}, p.getUUID());
        } else {
            for (ItemStack s : aVie) if (!p.getInventory().add(s)) p.getEnderChestInventory().addItem(s);
        }
        CompoundTag pers = p.getPersistentData().getCompound(net.minecraft.world.entity.player.Player.PERSISTED_NBT_TAG);
        for (String m : MARQUES) pers.remove(m);
        if (complet) for (String m : MARQUES_REOUVERTURE) pers.remove(m);
        Accueil.oublier(p.getUUID());
        p.connection.disconnect(message);
    }

    /**
     * Wipe de la réouverture (05/11), au lancement, pour chaque joueur à remettre à zéro, connecté ou non : tout ce qui est
     * gardé hors de ses données de joueur part tout de suite, sans rien rendre (ses ventes à l'hôtel des ventes ne
     * peuvent plus être achetées d'ici sa connexion) : clés de caisse (sauf vote et clés achetées), capsules du casino,
     * planque et coffre VIP, coffre de match, échanges en attente, hôtel des ventes, objets à vie gardés par HeraliZ
     * Tactique. Le reste (inventaire, Curios, quêtes, personnage...) part à sa connexion ({@link #remettreAZero}).
     */
    static void viderHorsLigne(net.minecraft.server.MinecraftServer srv, UUID u) {
        appel("fr.heraliz.crates.api.ClesApi", "wipeReouverture", new Class<?>[]{UUID.class}, u);
        appel("fr.heraliz.casino.api.CapsulesApi", "wipe", new Class<?>[]{UUID.class}, u);
        viderCoffresPerso(srv, u, new ArrayList<>());
        appelObjets("fr.heraliz.clashwar.serveur.WipeClashWar", "vider", new Class<?>[]{net.minecraft.server.MinecraftServer.class, UUID.class}, srv, u);
        appelObjets("fr.heraliz.grades.serveur.EchangeServeur", "wipe", new Class<?>[]{UUID.class}, u);
        appelObjets("fr.heraliz.grades.serveur.HdvApi", "wipe", new Class<?>[]{UUID.class}, u);
        appel("fr.heraliz.tactique.serveur.ObjetsAVieServeur", "oublier", new Class<?>[]{UUID.class}, u);
    }

    private static java.lang.reflect.Method estAVie;

    /** Objet à vie (couteau, skin à vie) d'après HeraliZ Tactique, par réflexion ; sans le mod : rien n'est gardé. */
    static boolean estAVie(ItemStack s) {
        if (s == null || s.isEmpty()) return false;
        try {
            if (estAVie == null) estAVie = Class.forName("fr.heraliz.tactique.avie.ObjetsAVie").getMethod("estAVie", ItemStack.class);
            return (Boolean) estAVie.invoke(null, s);
        } catch (ReflectiveOperationException | LinkageError e) {
            return false;
        }
    }

    private static void garderAVie(List<ItemStack> garde, net.minecraft.world.Container inv) {
        for (int i = 0; i < inv.getContainerSize(); i++) {
            ItemStack s = inv.getItem(i);
            if (estAVie(s)) garde.add(s.copy());
        }
    }

    /** Vide la planque et le coffre VIP (HeraliZ Utils) ; leurs objets à vie vont dans {@code garde}. */
    private static void viderCoffresPerso(net.minecraft.server.MinecraftServer srv, UUID joueur, List<ItemStack> garde) {
        try {
            Class<?> cp = Class.forName("fr.heralisz.utils.coffres.CoffresPersonnels");
            Class<?> sorte = Class.forName("fr.heralisz.utils.coffres.CoffresPersonnels$Sorte");
            var m = cp.getMethod("coffre", net.minecraft.server.MinecraftServer.class, UUID.class, sorte);
            for (Object so : sorte.getEnumConstants()) {
                net.minecraft.world.Container coffre = (net.minecraft.world.Container) m.invoke(null, srv, joueur, so);
                garderAVie(garde, coffre);
                coffre.clearContent();
            }
        } catch (ReflectiveOperationException | LinkageError | ClassCastException e) {
            com.mojang.logging.LogUtils.getLogger().warn("[Quêtes] /wipe : coffres personnels non vidés ({})", e.toString());
        }
    }

    private static void garderAVie(List<ItemStack> garde, List<ItemStack> objets) {
        for (ItemStack s : objets) if (estAVie(s)) garde.add(s.copy());
    }

    /** Appel par réflexion qui rend des objets (liste vide si le mod est absent ou si l'appel échoue). */
    @SuppressWarnings("unchecked")
    private static List<ItemStack> appelObjets(String classe, String methode, Class<?>[] types, Object... args) {
        try {
            Object r = Class.forName(classe).getMethod(methode, types).invoke(null, args);
            return r instanceof List<?> l ? (List<ItemStack>) l : List.of();
        } catch (ReflectiveOperationException | LinkageError | ClassCastException e) {
            com.mojang.logging.LogUtils.getLogger().warn("[Quêtes] /wipe : {}.{} impossible ({})", classe, methode, e.toString());
            return List.of();
        }
    }

    private static void appel(String classe, String methode, Class<?>[] types, Object... args) {
        try {
            Class.forName(classe).getMethod(methode, types).invoke(null, args);
        } catch (ReflectiveOperationException | LinkageError e) {
            com.mojang.logging.LogUtils.getLogger().warn("[Quêtes] /wipe : {}.{} impossible ({})", classe, methode, e.toString());
        }
    }

    private static int reset(CommandContext<CommandSourceStack> c, ServerPlayer p) {
        if (c.getSource().getEntity() instanceof ServerPlayer staff && !Ponts.authentifie(staff)) {
            c.getSource().sendFailure(Component.translatableWithFallback("heraliz_quetes.bourse.cmd.login",
                    "Connecte-toi d'abord avec /login."));
            return 0;
        }
        resetQuetes(p);
        dire(c, "heraliz_quetes.cmd.reset", "Progression des quêtes de %s remise à zéro.", p.getGameProfile().getName());
        return 1;
    }

    private static void resetQuetes(ServerPlayer p) {
        Donnees.DJoueur j = Donnees.de(p.getUUID());
        for (String cle : new ArrayList<>(j.actives.keySet())) Moteur.retirerObjets(p, cle);
        j.actives.clear();
        j.pnj.clear();
        j.finies.clear();
        j.titres.clear();
        j.suivie = "";
        j.contratsFinis = 0;
        Donnees.sale(p.getUUID());
        Moteur.envoyerSuivi(p);
    }
}
