package fr.heraliz.evenements.serveur;

import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import fr.heraliz.evenements.cargo.Escale;
import fr.heraliz.evenements.cargo.EtapesCargo;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import javax.annotation.Nullable;

/**
 * Le cargo en mer (docs/EVENEMENTS.md §4.6) vu du Directeur : planning, départ, une fois par seconde, coffres, arrêt. Le voyage, l'escale, les caisses à tenir et les gardes sont dans
 * {@code fr.heraliz.evenements.cargo} ({@link EtapesCargo}). Hors événement : rien ne tourne.
 */
public final class Cargo implements Evenement {
    static final String ID = "cargo";
    public static final EtapesCargo ETAPES = new EtapesCargo();

    @Override
    public String id() {
        return ID;
    }

    @Override
    @Nullable
    public String refus(MinecraftServer server) {
        return ETAPES.refus(server);
    }

    @Override
    public boolean demarrer(MinecraftServer server, int numero, boolean points, String par) {
        return ETAPES.demarrer(server, numero, points, par, null);
    }

    @Override
    public boolean actif() {
        return ETAPES.actif();
    }

    @Override
    public void seconde(MinecraftServer server) {
        ETAPES.seconde(server);
    }

    @Override
    public void annuler(MinecraftServer server, String motif) {
        ETAPES.annuler(server, motif);
    }

    @Override
    public void arret(MinecraftServer server) {
        ETAPES.arret(server);
    }

    @Override
    public void recharger() {
        ETAPES.recharger();
    }

    @Override
    public void coffreOuvert(ServerPlayer p, String id) {
        Escale e = ETAPES.escale();
        if (e != null) e.coffreOuvert(p, id);
    }

    @Override
    @Nullable
    public Component refusOuverture(ServerPlayer p, String id) {
        Escale e = ETAPES.escale();
        return e == null ? null : e.refusOuverture(p, id);
    }

    /** {@code /event cargo info|lancer [mouillage] [avec_points]|mouiller|partir|verifier} (staff). */
    public static LiteralArgumentBuilder<CommandSourceStack> commande() {
        return Commands.literal("cargo").requires(s -> s.hasPermission(4))
                .then(Commands.literal("info").executes(c -> dire(c.getSource(), ETAPES.info(c.getSource().getServer()))))
                .then(Commands.literal("lancer").executes(c -> lancer(c.getSource(), null, false))
                        .then(Commands.argument("mouillage", StringArgumentType.word()).suggests((c, b) -> SharedSuggestionProvider.suggest(ETAPES.noms(), b))
                                .executes(c -> lancer(c.getSource(), StringArgumentType.getString(c, "mouillage"), false))
                                .then(Commands.literal("avec_points").executes(c -> lancer(c.getSource(), StringArgumentType.getString(c, "mouillage"), true)))))
                .then(Commands.literal("mouiller").executes(c -> dire(c.getSource(), ETAPES.mouiller(c.getSource().getServer()))))
                .then(Commands.literal("partir").executes(c -> dire(c.getSource(), ETAPES.partir(c.getSource().getServer()))))
                .then(Commands.literal("verifier").executes(c -> dire(c.getSource(), ETAPES.verifier(c.getSource().getServer()))));
    }

    private static int lancer(CommandSourceStack s, @Nullable String mouillage, boolean points) {
        ETAPES.choisir(mouillage);
        String refus = Directeur.lancer(s.getServer(), ID, points, s.getTextName(), 0);
        ETAPES.choisir(null);
        return dire(s, refus != null ? "Pas lancé : " + refus + "." : "Cargo lancé" + (points ? " (avec points de saison)." : " (sans points de saison)."));
    }

    private static int dire(CommandSourceStack s, String texte) {
        Component c = Component.literal(texte);
        if (s.getEntity() instanceof ServerPlayer p) p.sendSystemMessage(c);
        else s.sendSuccess(() -> c, false);
        return 1;
    }
}
