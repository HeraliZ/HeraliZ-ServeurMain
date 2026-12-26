package fr.heraliz.airstrike.client.fx;

import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraftforge.client.event.RegisterClientCommandsEvent;

/**
 * Interrupteurs des appareils et de leurs effets, chez un joueur ({@code /appareils}, 26/12) : revenir à l'ancien dessin par le processeur sans nouvelle
 * version, et mesurer « avec » et « sans » au même endroit de la même partie (scripts {@code ci_helico_2.json}, {@code ci_frappes_1.json}).
 * <p>Cacher la fumée ou les modèles ne marche qu'en créatif ou en spectateur : un écran de fumée et une épave cachent des joueurs, personne ne doit
 * pouvoir les effacer en jeu.</p>
 */
public final class Reglage {
    /** Appareils dessinés par la carte graphique (sinon : par le processeur, comme avant). */
    public static boolean carte = true;
    private static boolean fumee = true, modeles = true, leurres = true, demi = true, anciennes, compte, fige, anneau;

    private Reglage() {
    }

    /** Fumées, feux, explosions et traces au sol dessinés (toujours vrai pour qui joue). */
    public static boolean fumee() {
        return fumee || !essai();
    }

    /** Leurres que l'avion lâche en partant (toujours vrai pour qui joue). */
    public static boolean leurres() {
        return leurres || !essai();
    }

    /**
     * Fumées et feux d'avant le 26/12 (particules de Minecraft) à la place de la nuée : pour comparer leur coût dans la même partie. Vaut pour ce qui naît
     * ensuite. Jamais pour qui joue.
     */
    public static boolean anciennes() {
        return anciennes && essai();
    }

    /** Écran de fumée et gaz peints en demi-taille quand ils couvrent beaucoup d'écran ({@code DemiEcran}) ; même image, moins de travail. */
    public static boolean demi() {
        return demi || !essai();
    }

    /** Fumées arrêtées net (ni mouvement, ni naissance, ni brouillard qui change) : deux dessins de la même image se comparent. Jamais pour qui joue. */
    public static boolean fige() {
        return fige && essai();
    }

    /** Brouillard de l'écran de fumée d'avant sa correction, qui laissait voir loin à cinq blocs du centre : pour comparer. Jamais pour qui joue. */
    public static boolean anneau() {
        return anneau && essai();
    }

    /** Écrire au journal du jeu ce que la nuée envoie à la carte graphique, toutes les deux secondes. */
    public static boolean compte() {
        return compte && essai();
    }

    /** Appareils et épaves dessinés (toujours vrai pour qui joue). */
    public static boolean modeles() {
        return modeles || !essai();
    }

    private static boolean essai() {
        LocalPlayer p = Minecraft.getInstance().player;
        return p != null && (p.isCreative() || p.isSpectator());
    }

    public static void commandes(RegisterClientCommandsEvent e) {
        LiteralArgumentBuilder<CommandSourceStack> c = Commands.literal("appareils").executes(x -> dire(x.getSource()));
        for (String quoi : new String[]{"carte", "fumee", "modeles", "leurres", "demi", "anciennes", "compte", "figer", "anneau"}) {
            LiteralArgumentBuilder<CommandSourceStack> q = Commands.literal(quoi).requires(x -> quoi.equals("carte") || essai());
            for (boolean oui : new boolean[]{true, false}) {
                q.then(Commands.literal(oui ? "oui" : "non").executes(x -> {
                    if (quoi.equals("carte")) carte = oui;
                    else if (quoi.equals("fumee")) fumee = oui;
                    else if (quoi.equals("modeles")) modeles = oui;
                    else if (quoi.equals("leurres")) leurres = oui;
                    else if (quoi.equals("demi")) demi = oui;
                    else if (quoi.equals("anciennes")) anciennes = oui;
                    else if (quoi.equals("figer")) fige = oui;
                    else if (quoi.equals("anneau")) anneau = oui;
                    else compte = oui;
                    return dire(x.getSource());
                }));
            }
            c.then(q);
        }
        e.getDispatcher().register(c);
    }

    private static int dire(CommandSourceStack s) {
        s.sendSuccess(() -> Component.translatableWithFallback("airstrike.appareils.etat", "Appareils : carte graphique %s, fumées et feux %s, modèles %s, leurres %s.", etat(carte), etat(fumee()), etat(modeles()), etat(leurres())), false);
        return 1;
    }

    private static Component etat(boolean oui) {
        return oui ? Component.translatableWithFallback("airstrike.appareils.oui", "oui") : Component.translatableWithFallback("airstrike.appareils.non", "non");
    }
}
