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
 * @param ou      bâtiment (« maison », « contour », « gauche », « droite », « reserve ») ou place (« maison:r1 »)
 * @param i       rang dans la réserve, ou case d'un boîtier (-1 : toutes, ou la première libre)
 * @param vers    boîtier d'arrivée d'un fusible
 */
public record C2STerrain(Action action, String terrain, @Nullable Article article, String ou, int i, String vers) {
    /** L'ordre ne sert qu'au réseau : ajouter à la fin. */
    public enum Action {
        PRENDRE, QUITTER, DEBLOQUER, ACHETER, DEMOLIR, MEUBLER, REPRENDRE, REPOSER, VENDRE, FUSIBLE_ACHETER, FUSIBLE_POSER, FUSIBLE_RETIRER,
        FUSIBLE_PASSER, FUSIBLE_REPARER, FUSIBLES_POSER, TOUT_REPOSER
    }

    public static void encode(C2STerrain m, FriendlyByteBuf b) {
        b.writeEnum(m.action);
        b.writeUtf(m.terrain, 32);
        VueTerrain.article(b, m.article);
        b.writeUtf(m.ou, 64);
        b.writeVarInt(m.i + 1);
        b.writeUtf(m.vers, 32);
    }

    public static C2STerrain decode(FriendlyByteBuf b) {
        return new C2STerrain(b.readEnum(Action.class), b.readUtf(32), VueTerrain.article(b), b.readUtf(64), b.readVarInt() - 1, b.readUtf(32));
    }

    public static void handle(C2STerrain msg, Supplier<Context> ctx) {
        NetworkHandler.recevoirServeur(msg, ctx);
    }
}
