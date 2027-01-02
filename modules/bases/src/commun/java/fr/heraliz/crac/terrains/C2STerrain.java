package fr.heraliz.crac.terrains;

import fr.heraliz.crac.network.NetworkHandler;
import java.util.function.Supplier;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraftforge.network.NetworkEvent.Context;
import org.jetbrains.annotations.Nullable;

/**
 * Une demande faite dans un écran de terrain. Rien n'y est cru : le serveur revérifie la distance, les droits, l'argent et la
 * place ({@code EcransTerrain}, {@code TerrainsService}).
 *
 * @param terrain terrain montré par l'écran
 * @param ou      bâtiment (« maison », « contour », « gauche », « droite ») ou place (« maison:r1 »)
 * @param i       case d'un boîtier (-1 : toutes, ou la première libre)
 */
public record C2STerrain(Action action, String terrain, @Nullable Article article, String ou, int i) {
    /** L'ordre ne sert qu'au réseau : ajouter à la fin. */
    public enum Action {
        PRENDRE, ACHETER, DEMOLIR, VISER, MEUBLER, RETIRER, FUSIBLE_ACHETER, FUSIBLE_POSER, FUSIBLES_POSER, FUSIBLE_RETIRER, REPARER,
        /** Poser un décodeur ({@code ou} : bâtiment d'un autre clan) ; remplir une file de la fonderie ({@code i} : {@link Fonte}) ; prendre les lingots prêts. */
        DECODEUR, FONDRE, LINGOTS
    }

    public static void encode(C2STerrain m, FriendlyByteBuf b) {
        b.writeEnum(m.action);
        b.writeUtf(m.terrain, 32);
        VueTerrain.article(b, m.article);
        b.writeUtf(m.ou, 64);
        b.writeVarInt(m.i + 1);
    }

    public static C2STerrain decode(FriendlyByteBuf b) {
        return new C2STerrain(b.readEnum(Action.class), b.readUtf(32), VueTerrain.article(b), b.readUtf(64), b.readVarInt() - 1);
    }

    public static void handle(C2STerrain msg, Supplier<Context> ctx) {
        NetworkHandler.recevoirServeur(msg, ctx);
    }
}
