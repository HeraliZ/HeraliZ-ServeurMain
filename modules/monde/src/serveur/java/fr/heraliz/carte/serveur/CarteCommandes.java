package fr.heraliz.carte.serveur;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import fr.heraliz.carte.Lieu;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;

import java.time.Instant;
import java.time.ZoneId;
import java.time.format.DateTimeFormatter;
import java.util.Arrays;
import java.util.List;
import java.util.stream.Collectors;

/**
 * Lieux nommés de la carte du monde, posés EN JEU par le staff (niveau 2) à l'endroit où il se tient :
 * <ul>
 *     <li>{@code /carte lieu ajouter <type> <nom>} (types : ville, village, aerodrome, militaire, centrale, usine, port,
 *     hopital, gare, point) ; ailleurs : {@code /execute positioned X Y Z run carte lieu ajouter ...} ;</li>
 *     <li>{@code /carte lieu retirer <nom>}, {@code /carte lieu liste} ;</li>
 *     <li>{@code /carte nom <nom>} : nom de la carte (sous-titre « Monde · ... » de l'écran) ;</li>
 *     <li>19/11 : {@code /carte recycleurs [liste]} : recycleurs de la carte connus (un repère chacun, posé tout seul :
 *     {@link RecycleursCarte}), cliquer une ligne propose la téléportation ; {@code /carte recycleurs chercher} relance la
 *     recherche dans tous les tronçons enregistrés ({@link RechercheRecycleurs}). Le type « recycleur » n'est jamais posé
 *     à la main.</li>
 *     <li>24/12 : {@code /carte corrections [poser|annuler <nom|tout>]} (op 4) : corrections de la carte préparées à l'avance, posées
 *     par le serveur et annulables ({@link CorrectionsCarte}).</li>
 * </ul>
 * Réponses en message direct (le monde a {@code sendCommandFeedback=false}), traduites chez le joueur (français en secours,
 * et à la console).
 */
public final class CarteCommandes {
    private CarteCommandes() {
    }

    private static final SuggestionProvider<CommandSourceStack> TYPES = (ctx, b) ->
            SharedSuggestionProvider.suggest(Arrays.stream(Lieu.Type.values()).filter(t -> !t.automatique()).map(t -> t.id), b);
    /** Recycleurs listés au plus par {@code /carte recycleurs}. */
    private static final int RECYCLEURS_LISTES = 40;
    /** Heure des propriétaires (date de la dernière recherche). */
    private static final ZoneId PARIS = ZoneId.of("Europe/Paris");
    private static final SuggestionProvider<CommandSourceStack> NOMS = (ctx, b) ->
            SharedSuggestionProvider.suggest(LieuxData.de(ctx.getSource().getServer()).lieux().stream().map(Lieu::nom), b);

    public static void enregistrer(CommandDispatcher<CommandSourceStack> d) {
        d.register(Commands.literal("carte").requires(s -> s.hasPermission(2))
                .executes(CarteCommandes::aide)
                .then(Commands.literal("lieu")
                        .then(Commands.literal("ajouter")
                                .then(Commands.argument("type", StringArgumentType.word()).suggests(TYPES)
                                        .then(Commands.argument("nom", StringArgumentType.greedyString()).executes(CarteCommandes::ajouter))))
                        .then(Commands.literal("retirer")
                                .then(Commands.argument("nom", StringArgumentType.greedyString()).suggests(NOMS).executes(CarteCommandes::retirer)))
                        .then(Commands.literal("liste").executes(CarteCommandes::liste)))
                .then(Commands.literal("nom")
                        .then(Commands.argument("nom", StringArgumentType.greedyString()).executes(CarteCommandes::nommer)))
                .then(Commands.literal("recycleurs").executes(CarteCommandes::recycleurs)
                        .then(Commands.literal("liste").executes(CarteCommandes::recycleurs))
                        .then(Commands.literal("chercher").executes(CarteCommandes::chercher)))
                // 24/12 : corrections de la carte préparées à l'avance (CorrectionsCarte), op 4
                .then(Commands.literal("corrections").requires(s -> s.hasPermission(4)).executes(CarteCommandes::corrections)
                        .then(Commands.literal("poser").then(Commands.argument("correction", StringArgumentType.word()).suggests(CORRECTIONS)
                                .executes(c -> corriger(c, false))))
                        .then(Commands.literal("annuler").then(Commands.argument("correction", StringArgumentType.word()).suggests(CORRECTIONS)
                                .executes(c -> corriger(c, true))))));
    }

    // ------------------------------------------------------------------ corrections de la carte (24/12)
    private static final String TOUT = "tout";
    private static final SuggestionProvider<CommandSourceStack> CORRECTIONS = (ctx, b) -> {
        List<String> l = CorrectionsCarte.ids();
        l.add(TOUT);
        return SharedSuggestionProvider.suggest(l, b);
    };

    private static int corrections(CommandContext<CommandSourceStack> ctx) {
        CommandSourceStack s = ctx.getSource();
        List<String> ids = CorrectionsCarte.ids();
        if (ids.isEmpty()) {
            repondre(s, tr("heraliz_carte.cmd.corrections.vide", "Aucune correction de la carte livrée avec le serveur.").withStyle(ChatFormatting.GRAY));
            return 0;
        }
        repondre(s, tr("heraliz_carte.cmd.corrections.titre", "Corrections de la carte (%s) : /carte corrections poser|annuler <nom ou tout>",
                String.valueOf(ids.size())).withStyle(ChatFormatting.WHITE, ChatFormatting.BOLD));
        for (String id : ids) {
            try {
                CorrectionsCarte.Correction c = CorrectionsCarte.lire(s.getServer(), id);
                CorrectionsCarte.Posee p = CorrectionsCarte.lirePosee(s.getServer(), id);
                MutableComponent etat = CorrectionsCarte.attend(id) ? tr("heraliz_carte.cmd.corrections.attend", "en cours").withStyle(ChatFormatting.YELLOW)
                        : p == null ? tr("heraliz_carte.cmd.corrections.pas_posee", "pas posée").withStyle(ChatFormatting.GRAY)
                        : !p.fini() ? tr("heraliz_carte.cmd.corrections.interrompue", "interrompue : la reposer ou l'annuler").withStyle(ChatFormatting.RED)
                        : tr("heraliz_carte.cmd.corrections.posee", "posée (%s blocs)", String.valueOf(p.changes().cardinality())).withStyle(ChatFormatting.GREEN);
                MutableComponent ligne = Component.literal(" · " + id + " ").withStyle(ChatFormatting.GRAY)
                        .append(Component.literal(c.titre() + " (" + c.places().length + ") ").withStyle(ChatFormatting.WHITE)).append(etat);
                if (c.places().length > 0) {
                    net.minecraft.core.BlockPos o = net.minecraft.core.BlockPos.of(c.places()[0]);
                    String tp = "/execute in " + c.monde().dimension().location() + " run tp @s " + o.getX() + " " + (o.getY() + 3) + " " + o.getZ();
                    ligne.withStyle(st -> st.withClickEvent(new ClickEvent(ClickEvent.Action.SUGGEST_COMMAND, tp)));
                }
                repondre(s, ligne);
            } catch (java.io.IOException | IllegalArgumentException e) {
                repondre(s, refus(id, e));
            }
        }
        return ids.size();
    }

    private static Component refus(String id, Exception e) {
        return tr("heraliz_carte.cmd.corrections.refus", "Correction « %s » refusée : %s.", id, String.valueOf(e.getMessage())).withStyle(ChatFormatting.RED);
    }

    private static int corriger(CommandContext<CommandSourceStack> ctx, boolean annuler) {
        CommandSourceStack s = ctx.getSource();
        MinecraftServer srv = s.getServer();
        String nom = StringArgumentType.getString(ctx, "correction");
        List<String> ids = nom.equals(TOUT) ? CorrectionsCarte.ids() : List.of(nom);
        java.util.UUID qui = CorrectionsCarte.demandeur(s);
        CorrectionsCarte.Fin fin = (id, annulee, changes, deja, autres, contenus) -> {
            Component c = tr(annulee ? "heraliz_carte.cmd.corrections.fin_annulee" : "heraliz_carte.cmd.corrections.fin_posee",
                    annulee ? "Correction « %s » annulée : %s blocs remis, %s laissés (changés depuis)."
                            : "Correction « %s » posée : %s blocs changés, %s laissés (pas l'état attendu).",
                    id, String.valueOf(changes), String.valueOf(autres + contenus)).withStyle(ChatFormatting.GREEN);
            ServerPlayer p = qui == null ? null : srv.getPlayerList().getPlayer(qui);
            if (p != null) p.sendSystemMessage(c);
            else srv.sendSystemMessage(c);
        };
        int n = 0;
        for (String id : ids) {
            try {
                if (CorrectionsCarte.attend(id)) continue;
                if (!annuler) CorrectionsCarte.poser(srv, id, fin);
                else if (!CorrectionsCarte.annuler(srv, id, fin)) {
                    if (ids.size() == 1) repondre(s, tr("heraliz_carte.cmd.corrections.rien", "« %s » n'est pas posée.", id).withStyle(ChatFormatting.RED));
                    continue;
                }
                n++;
            } catch (java.io.IOException | IllegalArgumentException e) {
                repondre(s, refus(id, e));
            }
        }
        if (n > 0) repondre(s, tr("heraliz_carte.cmd.corrections.lancee", "%s correction(s) lancée(s), quelques secondes.", String.valueOf(n)).withStyle(ChatFormatting.GRAY));
        return n;
    }

    private static int aide(CommandContext<CommandSourceStack> ctx) {
        repondre(ctx.getSource(), tr("heraliz_carte.cmd.aide",
                "/carte lieu ajouter <type> <nom> · /carte lieu retirer <nom> · /carte lieu liste · /carte nom <nom> · /carte recycleurs [chercher]")
                .withStyle(ChatFormatting.GRAY));
        return 1;
    }

    private static int ajouter(CommandContext<CommandSourceStack> ctx) {
        CommandSourceStack s = ctx.getSource();
        String typeId = StringArgumentType.getString(ctx, "type");
        Lieu.Type type = Lieu.Type.parId(typeId);
        if (type == null) {
            String types = Arrays.stream(Lieu.Type.values()).filter(t -> !t.automatique()).map(t -> t.id).collect(Collectors.joining(", "));
            repondre(s, tr("heraliz_carte.cmd.type_inconnu", "Type inconnu : %s (types : %s).", typeId, types).withStyle(ChatFormatting.RED));
            return 0;
        }
        if (type.automatique()) {
            // 19/11 : un repère par recycleur de la carte, posé et retiré par le serveur ; jamais à la main
            repondre(s, tr("heraliz_carte.cmd.type_auto", "Les repères « %s » se posent tout seuls, un par recycleur de la carte : /carte recycleurs.",
                    Component.translatable(type.cle())).withStyle(ChatFormatting.RED));
            return 0;
        }
        String nom = Lieu.nettoyer(StringArgumentType.getString(ctx, "nom"));
        if (nom.isEmpty()) {
            repondre(s, tr("heraliz_carte.cmd.nom_vide", "Nom vide ou trop long (%s caractères au plus).", String.valueOf(Lieu.NOM_MAX))
                    .withStyle(ChatFormatting.RED));
            return 0;
        }
        LieuxData data = LieuxData.de(s.getServer());
        if (data.trouver(nom) != null) {
            repondre(s, tr("heraliz_carte.cmd.existe", "Un lieu porte déjà ce nom : %s.", nom).withStyle(ChatFormatting.RED));
            return 0;
        }
        Vec3 pos = s.getPosition();
        Lieu l = new Lieu(nom, type, s.getLevel().dimension().location(), (int) Math.floor(pos.x), (int) Math.floor(pos.z));
        if (!data.ajouter(l)) {
            repondre(s, tr("heraliz_carte.cmd.plein", "Trop de lieux (%s au plus).", String.valueOf(LieuxData.MAX)).withStyle(ChatFormatting.RED));
            return 0;
        }
        data.diffuser(s.getServer());
        repondre(s, tr("heraliz_carte.cmd.ajoute", "Lieu « %s » (%s) ajouté en %s, %s.", nom, Component.translatable(type.cle()),
                String.valueOf(l.x()), String.valueOf(l.z())).withStyle(ChatFormatting.GREEN));
        return 1;
    }

    private static int retirer(CommandContext<CommandSourceStack> ctx) {
        CommandSourceStack s = ctx.getSource();
        String nom = StringArgumentType.getString(ctx, "nom");
        LieuxData data = LieuxData.de(s.getServer());
        Lieu l = data.trouver(nom);
        if (l == null || !data.retirer(l)) {
            repondre(s, tr("heraliz_carte.cmd.inconnu", "Aucun lieu ne s'appelle « %s ».", nom).withStyle(ChatFormatting.RED));
            return 0;
        }
        data.diffuser(s.getServer());
        repondre(s, tr("heraliz_carte.cmd.retire", "Lieu « %s » retiré.", l.nom()).withStyle(ChatFormatting.GREEN));
        return 1;
    }

    private static int liste(CommandContext<CommandSourceStack> ctx) {
        CommandSourceStack s = ctx.getSource();
        LieuxData data = LieuxData.de(s.getServer());
        if (data.lieux().isEmpty()) {
            repondre(s, tr("heraliz_carte.cmd.liste.vide", "Aucun lieu : /carte lieu ajouter <type> <nom> à l'endroit voulu.")
                    .withStyle(ChatFormatting.GRAY));
            return 1;
        }
        repondre(s, tr("heraliz_carte.cmd.liste.titre", "Lieux de la carte « %s » (%s) :", data.nom(), String.valueOf(data.lieux().size()))
                .withStyle(ChatFormatting.WHITE, ChatFormatting.BOLD));
        for (Lieu l : data.lieux()) {
            repondre(s, Component.literal(" · ").withStyle(ChatFormatting.DARK_GRAY).append(tr("heraliz_carte.cmd.liste.ligne", "%s · %s · %s, %s · %s",
                    l.nom(), Component.translatable(l.type().cle()), String.valueOf(l.x()), String.valueOf(l.z()), l.dimension().toString())
                    .withStyle(ChatFormatting.GRAY)));
        }
        repondre(s, tr("heraliz_carte.cmd.liste.recycleurs", "Et %s recycleur(s) de la carte, repérés tout seuls : /carte recycleurs.",
                String.valueOf(RecycleursCarte.tous(s.getServer()).size())).withStyle(ChatFormatting.GRAY));
        return 1;
    }

    private static int nommer(CommandContext<CommandSourceStack> ctx) {
        CommandSourceStack s = ctx.getSource();
        String nom = Lieu.nettoyer(StringArgumentType.getString(ctx, "nom"));
        if (nom.isEmpty()) {
            repondre(s, tr("heraliz_carte.cmd.nom_vide", "Nom vide ou trop long (%s caractères au plus).", String.valueOf(Lieu.NOM_MAX))
                    .withStyle(ChatFormatting.RED));
            return 0;
        }
        LieuxData data = LieuxData.de(s.getServer());
        data.nommer(nom);
        data.diffuser(s.getServer());
        repondre(s, tr("heraliz_carte.cmd.nom", "Nom de la carte : %s.", nom).withStyle(ChatFormatting.GREEN));
        return 1;
    }

    /** 19/11 : recycleurs de la carte connus (un repère chacun sur la carte), et où en est la recherche automatique. */
    private static int recycleurs(CommandContext<CommandSourceStack> ctx) {
        CommandSourceStack s = ctx.getSource();
        MinecraftServer srv = s.getServer();
        if (RecycleursCarte.bloc() == null) {
            repondre(s, tr("heraliz_carte.cmd.recycleurs.absent", "HeraliZ Quêtes absent : aucun recycleur de la carte à repérer.")
                    .withStyle(ChatFormatting.RED));
            return 0;
        }
        List<RecycleursData.Recycleur> tous = RecycleursCarte.tous(srv);
        if (tous.isEmpty()) {
            repondre(s, tr("heraliz_carte.cmd.recycleurs.vide", "Aucun recycleur de la carte connu.").withStyle(ChatFormatting.GRAY));
        } else {
            repondre(s, tr("heraliz_carte.cmd.recycleurs.titre", "Recycleurs de la carte (%s), un repère chacun sur la carte :",
                    String.valueOf(tous.size())).withStyle(ChatFormatting.WHITE, ChatFormatting.BOLD));
            for (int i = 0; i < Math.min(RECYCLEURS_LISTES, tous.size()); i++) {
                RecycleursData.Recycleur r = tous.get(i);
                String monde = r.monde().location().toString();
                // sur la machine (1,25 bloc de haut), au milieu du bloc
                String tp = "/execute in " + monde + " run tp @s " + (r.pos().getX() + 0.5) + " " + (r.pos().getY() + 2) + " " + (r.pos().getZ() + 0.5);
                repondre(s, Component.literal(" · ").withStyle(ChatFormatting.DARK_GRAY).append(tr("heraliz_carte.cmd.recycleurs.ligne", "%s %s %s · %s",
                        String.valueOf(r.pos().getX()), String.valueOf(r.pos().getY()), String.valueOf(r.pos().getZ()), monde)
                        .withStyle(st -> st.withColor(ChatFormatting.GRAY).withClickEvent(new ClickEvent(ClickEvent.Action.SUGGEST_COMMAND, tp)))));
            }
            if (tous.size() > RECYCLEURS_LISTES) {
                repondre(s, tr("heraliz_carte.cmd.recycleurs.plus", "… et %s autres.", String.valueOf(tous.size() - RECYCLEURS_LISTES))
                        .withStyle(ChatFormatting.GRAY));
            }
        }
        int[] a = RechercheRecycleurs.avancement();
        long le = RecycleursCarte.donnees(srv).rechercheLe();
        if (a != null) {
            repondre(s, tr("heraliz_carte.cmd.recycleurs.en_cours", "Recherche en cours : %s %% (%s tronçons lus sur %s), %s trouvé(s) pour l'instant.",
                    String.valueOf(a[0]), String.valueOf(a[1]), String.valueOf(a[2]), String.valueOf(a[3])).withStyle(ChatFormatting.YELLOW));
        } else if (le > 0) {
            String date = DateTimeFormatter.ofPattern("dd/MM/yyyy HH:mm").withZone(PARIS).format(Instant.ofEpochMilli(le));
            repondre(s, tr("heraliz_carte.cmd.recycleurs.faite", "Recherche dans tous les tronçons enregistrés faite le %s ; la relancer : /carte recycleurs chercher.",
                    date).withStyle(ChatFormatting.GRAY));
        } else {
            repondre(s, tr("heraliz_carte.cmd.recycleurs.jamais", "Recherche dans tous les tronçons enregistrés pas encore faite : /carte recycleurs chercher.")
                    .withStyle(ChatFormatting.GRAY));
        }
        return 1;
    }

    /** 19/11 : relance la recherche des recycleurs dans tous les tronçons enregistrés (quelques minutes, sans ralentir). */
    private static int chercher(CommandContext<CommandSourceStack> ctx) {
        CommandSourceStack s = ctx.getSource();
        if (RecycleursCarte.bloc() == null) {
            repondre(s, tr("heraliz_carte.cmd.recycleurs.absent", "HeraliZ Quêtes absent : aucun recycleur de la carte à repérer.")
                    .withStyle(ChatFormatting.RED));
            return 0;
        }
        int[] a = RechercheRecycleurs.avancement();
        if (a != null) {
            repondre(s, tr("heraliz_carte.cmd.recycleurs.deja", "Une recherche est déjà en cours : %s %%.", String.valueOf(a[0]))
                    .withStyle(ChatFormatting.YELLOW));
            return 0;
        }
        ServerPlayer p = s.getPlayer();
        RechercheRecycleurs.lancer(s.getServer(), p == null ? null : p.getUUID(), false);
        repondre(s, tr("heraliz_carte.cmd.recycleurs.lancee",
                "Recherche des recycleurs lancée : tous les tronçons enregistrés sont relus sans charger le monde (quelques minutes). Résultat ici et dans le journal du serveur.")
                .withStyle(ChatFormatting.GREEN));
        return 1;
    }

    private static MutableComponent tr(String cle, String francais, Object... args) {
        return Component.translatableWithFallback(cle, francais, args);
    }

    /** Réponse directe : au joueur s'il y en a un, sinon à la console. */
    private static void repondre(CommandSourceStack s, Component c) {
        ServerPlayer p = s.getPlayer();
        if (p != null) p.sendSystemMessage(c);
        else s.getServer().sendSystemMessage(c);
    }
}
