package com.Spartan;

import com.Spartan.check.Check;
import com.Spartan.check.CheckManager;
import com.Spartan.check.Mitigation;
import com.Spartan.check.movement.MovementEngine;
import com.Spartan.config.SpartanConfig;
import com.Spartan.esp.VisibilityEngine;
import com.Spartan.integrity.ChallengeManager;
import com.Spartan.integrity.LauncherGate;
import com.Spartan.scan.ScanManager;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.util.List;
import java.util.Map;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

/**
 * Commandes d'administration (op niveau 2+) :
 *   /spartan checks          liste des détections actives
 *   /spartan vl <joueur>     niveaux de violation actuels d'un joueur
 *   /spartan status <joueur> intégrité (build, défis, jeton du launcher) et suivi du mouvement
 *   /spartan setback <joueur> renvoie le joueur à sa dernière position sûre au sol
 *   /spartan scan <joueur>   contrôle d'intégrité immédiat (invisible pour le joueur)
 *   /spartan capture <joueur> capture de l'écran du joueur (s'il l'a autorisée dans le launcher)
 *   /spartan report <joueur> indices du dernier contrôle d'intégrité
 *   /spartan suspects        joueurs en ligne dont le dernier contrôle est suspect
 *   /spartan reference learn|add <joueur> | info | clear   client de référence (op 3)
 *   /recharger anticheat     relit config/spartan-common.toml (les réglages) et config/spartan/officiel.json (op 4)
 *   /spartan esp [joueur]    anti-ESP : coût et activité, ou ce que ce joueur reçoit des autres
 * Outils d'essai retirés du serveur en jeu (audit du 02/11, point 36) : esp bench, selfscan, discordtest. L'état des
 * webhooks Discord est écrit au démarrage (journal, alerts.log et fil « Informations du staff »).
 */
public class SpartanCommand {
    private SpartanCommand() {
    }

    public static void register(CommandDispatcher<CommandSourceStack> dispatcher) {
        // 02/11 (audit point 36) : plus de « /spartan officiel » ; /recharger (noyau) relit config/spartan/officiel.json
        // (/recharger anticheat). Par réflexion : Spartan ne dépend pas du noyau. 23/12 : et les réglages, seul moyen de
        // couper une règle sans redémarrer (voir SpartanConfig.relire).
        try {
            Class.forName("fr.heraliz.noyau.api.Rechargements").getMethod("ajouter", String.class, java.util.function.ToIntFunction.class)
                    .invoke(null, "anticheat", (java.util.function.ToIntFunction<CommandSourceStack>) src -> {
                        String resume = ScanManager.reloadOfficial();
                        src.sendSuccess(() -> Component.literal("Modpack officiel relu : " + resume).withStyle(ChatFormatting.AQUA), true);
                        return relireReglages(src);
                    });
        } catch (ReflectiveOperationException | LinkageError e) {
            // sans le noyau : les réglages et officiel.json ne se relisent qu'au redémarrage
        }
        dispatcher.register(Commands.literal("spartan")
                .requires(src -> src.hasPermission(2))
                .then(Commands.literal("checks").executes(ctx -> {
                    StringBuilder sb = new StringBuilder("Détections : ");
                    for (Check c : CheckManager.getChecks()) {
                        sb.append(c.getName()).append(" (").append(c.getCategory()).append(") ");
                    }
                    ctx.getSource().sendSuccess(() -> Component.literal(sb.toString().trim()), false);
                    return 1;
                }))
                .then(Commands.literal("status")
                        .then(Commands.argument("player", EntityArgument.player())
                                .executes(ctx -> {
                                    ServerPlayer t = EntityArgument.getPlayer(ctx, "player");
                                    String text = t.getName().getString() + "\n" + ChallengeManager.describe(t.getUUID())
                                            + "\n" + LauncherGate.describe(t.getUUID())
                                            + "\n" + com.Spartan.integrity.ValidationJeu.describe(t.getUUID())
                                            + "\n" + MovementEngine.describe(t.getUUID())
                                            + "\n" + com.Spartan.check.combat.TirsTacz.describe(t.getUUID())
                                            + "\n" + com.Spartan.check.interaction.InteractionCheck.describe(t.getUUID())
                                            + (com.Spartan.integrity.Injection.reglesSuspendues().isEmpty() ? ""
                                            : "\n" + com.Spartan.integrity.Injection.decrireSuspendues());
                                    ctx.getSource().sendSuccess(() -> Component.literal(text).withStyle(ChatFormatting.AQUA), false);
                                    return 1;
                                })))
                .then(Commands.literal("setback")
                        .then(Commands.argument("player", EntityArgument.player())
                                .executes(ctx -> {
                                    ServerPlayer t = EntityArgument.getPlayer(ctx, "player");
                                    boolean done = Mitigation.setback(t);
                                    String name = t.getName().getString();
                                    if (done) {
                                        ctx.getSource().sendSuccess(() -> Component.literal(
                                                name + " renvoyé à sa dernière position sûre."), true);
                                    } else {
                                        ctx.getSource().sendFailure(Component.literal(
                                                "Aucune position sûre pour " + name + " (ou téléportation déjà en cours)."));
                                    }
                                    return done ? 1 : 0;
                                })))
                .then(Commands.literal("vl")
                        .then(Commands.argument("player", EntityArgument.player())
                                .executes(ctx -> showViolations(ctx.getSource(), EntityArgument.getPlayer(ctx, "player")))))
                // Contrôle d'intégrité du client (jars, injection) : silencieux pour le joueur.
                .then(Commands.literal("scan")
                        .then(Commands.argument("player", EntityArgument.player())
                                .executes(ctx -> {
                                    ServerPlayer t = EntityArgument.getPlayer(ctx, "player");
                                    CommandSourceStack src = ctx.getSource();
                                    ScanManager.request(t, src::sendSystemMessage, false, false);
                                    src.sendSuccess(() -> Component.literal("Contrôle d'intégrité envoyé à " + t.getName().getString()
                                            + " (invisible pour lui) : résultat dans quelques secondes.").withStyle(ChatFormatting.AQUA), false);
                                    return 1;
                                })))
                // Capture d'écran : seulement si le joueur l'a autorisée dans le launcher.
                .then(Commands.literal("capture")
                        .then(Commands.argument("player", EntityArgument.player())
                                .executes(ctx -> {
                                    ServerPlayer t = EntityArgument.getPlayer(ctx, "player");
                                    CommandSourceStack src = ctx.getSource();
                                    String refus = com.Spartan.capture.CaptureManager.demander(t,
                                            "demandée par " + src.getTextName());
                                    if (refus != null) {
                                        src.sendFailure(Component.literal("Capture impossible : " + refus + "."));
                                        return 0;
                                    }
                                    src.sendSuccess(() -> Component.literal("Capture demandée à " + t.getName().getString()
                                            + " : elle arrive dans screenshots/ et sur Discord.").withStyle(ChatFormatting.AQUA), false);
                                    return 1;
                                })))
                .then(Commands.literal("report")
                        .then(Commands.argument("player", EntityArgument.player())
                                .executes(ctx -> {
                                    ServerPlayer t = EntityArgument.getPlayer(ctx, "player");
                                    for (Component line : ScanManager.describe(t.getUUID(), t.getName().getString())) {
                                        ctx.getSource().sendSuccess(() -> line, false);
                                    }
                                    return 1;
                                })))
                .then(Commands.literal("suspects").executes(ctx -> {
                    List<String> list = ScanManager.suspects(ctx.getSource().getServer());
                    String text = list.isEmpty() ? "Aucun joueur suspect en ligne." : "Suspects en ligne : " + String.join(", ", list);
                    ctx.getSource().sendSuccess(() -> Component.literal(text)
                            .withStyle(list.isEmpty() ? ChatFormatting.GREEN : ChatFormatting.GOLD), false);
                    return list.size();
                }))
                .then(Commands.literal("reference")
                        .then(Commands.literal("info").executes(ctx -> {
                            ctx.getSource().sendSuccess(() -> Component.literal("Références : "
                                    + ScanManager.referenceSummary()).withStyle(ChatFormatting.AQUA), false);
                            return 1;
                        }))
                        .then(Commands.literal("learn").requires(src -> src.hasPermission(3))
                                .then(Commands.argument("player", EntityArgument.player())
                                        .executes(ctx -> learn(ctx.getSource(), EntityArgument.getPlayer(ctx, "player"), false))))
                        .then(Commands.literal("add").requires(src -> src.hasPermission(3))
                                .then(Commands.argument("player", EntityArgument.player())
                                        .executes(ctx -> learn(ctx.getSource(), EntityArgument.getPlayer(ctx, "player"), true))))
                        .then(Commands.literal("clear").requires(src -> src.hasPermission(3)).executes(ctx -> {
                            ScanManager.clearReference();
                            ctx.getSource().sendSuccess(() -> Component.literal("Client de référence effacé.")
                                    .withStyle(ChatFormatting.YELLOW), true);
                            return 1;
                        })))
                .then(Commands.literal("esp")
                        .executes(ctx -> {
                            ctx.getSource().sendSuccess(() -> Component.literal(VisibilityEngine.describe())
                                    .withStyle(ChatFormatting.AQUA), false);
                            return 1;
                        })
                        .then(Commands.argument("player", EntityArgument.player())
                                .executes(ctx -> {
                                    ServerPlayer t = EntityArgument.getPlayer(ctx, "player");
                                    for (String line : VisibilityEngine.describeObserver(t)) {
                                        ctx.getSource().sendSuccess(() -> Component.literal(line)
                                                .withStyle(ChatFormatting.AQUA), false);
                                    }
                                    return 1;
                                }))));
    }

    /** Relit les réglages (config/spartan-common.toml) et dit ce qui a changé ; 0 si le fichier est refusé. */
    private static int relireReglages(CommandSourceStack src) {
        List<String> changes;
        try {
            changes = SpartanConfig.relire();
        } catch (IllegalStateException e) {
            src.sendFailure(Component.literal("Réglages de l'anticheat inchangés : " + e.getMessage()));
            return 0;
        }
        String texte = changes.isEmpty() ? "aucun changement" : String.join(", ", changes);
        src.sendSuccess(() -> Component.literal("Réglages de l'anticheat relus : " + texte).withStyle(ChatFormatting.AQUA), true);
        return 1;
    }

    /** Apprend (ou complète) le client de référence depuis le jeu d'un joueur DE CONFIANCE. */
    private static int learn(CommandSourceStack src, ServerPlayer t, boolean merge) {
        ScanManager.request(t, src::sendSystemMessage, true, merge);
        src.sendSuccess(() -> Component.literal("Contrôle envoyé à " + t.getName().getString() + " : son jeu "
                + (merge ? "complétera" : "deviendra") + " la référence (à faire uniquement avec un client propre !).")
                .withStyle(ChatFormatting.AQUA), true);
        return 1;
    }

    private static int showViolations(CommandSourceStack src, ServerPlayer target) throws CommandSyntaxException {
        Map<String, Integer> vls = CheckManager.getViolations(target.getUUID());
        String name = target.getName().getString();
        if (vls.isEmpty()) {
            src.sendSuccess(() -> Component.literal(name + " : aucune violation.").withStyle(ChatFormatting.GREEN), false);
            return 0;
        }
        StringBuilder sb = new StringBuilder(name + " : ");
        vls.forEach((check, vl) -> sb.append(check).append("=").append(vl).append("  "));
        src.sendSuccess(() -> Component.literal(sb.toString().trim()).withStyle(ChatFormatting.YELLOW), false);
        return vls.size();
    }
}
