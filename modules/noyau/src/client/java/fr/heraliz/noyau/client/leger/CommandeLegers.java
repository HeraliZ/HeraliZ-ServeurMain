package fr.heraliz.noyau.client.leger;

import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.block.BlockModelShaper;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.client.event.RegisterClientCommandsEvent;
import net.minecraftforge.fml.ModList;

/**
 * {@code /legers} : où en sont les versions légères (morceaux de carte, faces dessinées). {@code /legers oui|non} : les couper chez soi, gardé d'une
 * partie à l'autre ; aucun avantage à les couper, le dessin est le même de près. {@code /legers sans} (ni meuble ni conteneur) n'existe que dans le jeu
 * des mesures automatiques, avec HeraliZ Capture, jamais livré : un joueur verrait à travers les meubles.
 */
final class CommandeLegers {
    private CommandeLegers() {}

    static void enregistrer(RegisterClientCommandsEvent e) {
        LiteralArgumentBuilder<CommandSourceStack> c = Commands.literal("legers").executes(x -> dire(x.getSource()));
        c.then(Commands.literal("oui").executes(x -> regler(x.getSource(), true)));
        c.then(Commands.literal("non").executes(x -> regler(x.getSource(), false)));
        if (ModList.get().isLoaded("heraliz_capture")) c.then(Commands.literal("sans").executes(x -> regler(x.getSource(), true, Famille.DECOR)));
        e.getDispatcher().register(c);
    }

    private static int regler(CommandSourceStack s, boolean actif, Famille... cachees) {
        ReglagesLegers.actif(actif);
        Morceaux.imposer(!actif, false, List.of(cachees));
        return dire(s);
    }

    private static int dire(CommandSourceStack s) {
        int[] n = Morceaux.compte(), f = faces();
        String etat = Morceaux.CACHEES[Famille.DECOR.rang] ? "sans" : Morceaux.entiers ? "non" : "oui";
        s.sendSuccess(() -> Component.translatableWithFallback("heraliz_noyau.legers.etat",
                "Versions légères : %1$s. Autour de toi : %2$s morceaux de carte en entier, %3$s légers, %4$s à l'horizon ; %5$s objets, %6$s faces au lieu de %7$s.",
                Component.translatableWithFallback("heraliz_noyau.legers." + etat, etat), n[0], n[1], n[2], f[0], f[1], f[2]), false);
        return 1;
    }

    /** Objets autour du joueur, leurs faces dessinées et celles de leurs modèles entiers (seulement à la demande). */
    static int[] faces() {
        int[] r = new int[3];
        ClientLevel l = Minecraft.getInstance().level;
        if (l == null) return r;
        BlockModelShaper modeles = Minecraft.getInstance().getModelManager().getBlockModelShaper();
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        Morceaux.parcourir(coin -> {
            for (int i = 0; i < 4096; i++) {
                p.set(coin.getX() + (i & 15), coin.getY() + (i >> 8), coin.getZ() + (i >> 4 & 15));
                BlockState s = l.getBlockState(p);
                if (s.isAir() || !(modeles.getBlockModel(s) instanceof ModeleLeger m)) continue;
                r[0]++;
                r[1] += m.compte(Morceaux.dessine(p, m.pied(s, p), m.famille));
                r[2] += m.compte(Morceaux.ENTIER);
            }
        });
        return r;
    }
}
