package fr.heraliz.crac.terrains;

import fr.heraliz.crac.network.NetworkHandler;
import java.util.List;
import java.util.function.Supplier;
import net.minecraft.core.BlockPos;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.loading.FMLEnvironment;
import net.minecraftforge.network.NetworkEvent.Context;

/**
 * Les bâtiments en modèle 3D de chaque terrain : le joueur les dessine d'après leur place, pas d'après leurs blocs. Tous les
 * terrains en entrant sur le serveur ({@code tout}), puis un seul à la fois, quand ses bâtiments changent.
 */
public record S2CBatiments(boolean tout, List<Lot> terrains) {
    /** {@code centre} : le milieu du terrain, qui le désigne ; liste vide : plus rien à y dessiner. */
    public record Lot(BlockPos centre, List<Pose> poses) {
    }

    /** {@code origine} : la case (0, 0, 0) du bâtiment dans le monde ; {@code quarts} de tour dans le sens des aiguilles. */
    public record Pose(String nom, BlockPos origine, int quarts) {
    }

    public static void encode(S2CBatiments m, FriendlyByteBuf b) {
        b.writeBoolean(m.tout);
        b.writeCollection(m.terrains, (x, l) -> {
            x.writeBlockPos(l.centre);
            x.writeCollection(l.poses, (y, p) -> {
                y.writeUtf(p.nom, 32);
                y.writeBlockPos(p.origine);
                y.writeByte(p.quarts);
            });
        });
    }

    public static S2CBatiments decode(FriendlyByteBuf b) {
        return new S2CBatiments(b.readBoolean(), b.readList(x -> new Lot(x.readBlockPos(),
            x.readList(y -> new Pose(y.readUtf(32), y.readBlockPos(), y.readByte() & 3)))));
    }

    public static void handle(S2CBatiments msg, Supplier<Context> ctx) {
        ctx.get().enqueueWork(() -> {
            if (FMLEnvironment.dist == Dist.CLIENT) {
                NetworkHandler.RECEPTION_CLIENT.accept(msg);
            }
        });
        ctx.get().setPacketHandled(true);
    }
}
