package fr.heraliz.crac.terrains;

import fr.heraliz.crac.network.NetworkHandler;
import java.util.List;
import java.util.function.Supplier;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.loading.FMLEnvironment;
import net.minecraftforge.network.NetworkEvent.Context;

/**
 * Les places encore vides de la base où se trouve ce joueur (les meubles à poser), dans le monde ; liste vide : rien à montrer.
 * Envoyé en entrant dans son terrain, en en sortant, et quand la base change.
 */
public record S2CPlaces(String terrain, List<Libre> places) {
    /** {@code pos} : case en bas à gauche de qui regarde la face ; la place va vers la droite et vers le fond. */
    public record Libre(String cle, TypePlace type, BlockPos pos, Direction face, int largeur, int profondeur) {
    }

    public static void encode(S2CPlaces m, FriendlyByteBuf b) {
        b.writeUtf(m.terrain, 32);
        b.writeCollection(m.places, (x, p) -> {
            x.writeUtf(p.cle, 64);
            x.writeEnum(p.type);
            x.writeBlockPos(p.pos);
            x.writeEnum(p.face);
            x.writeByte(p.largeur);
            x.writeByte(p.profondeur);
        });
    }

    public static S2CPlaces decode(FriendlyByteBuf b) {
        return new S2CPlaces(b.readUtf(32), b.readList(x -> new Libre(x.readUtf(64), x.readEnum(TypePlace.class), x.readBlockPos(),
            x.readEnum(Direction.class), x.readByte(), x.readByte())));
    }

    public static void handle(S2CPlaces msg, Supplier<Context> ctx) {
        ctx.get().enqueueWork(() -> {
            if (FMLEnvironment.dist == Dist.CLIENT) {
                NetworkHandler.RECEPTION_CLIENT.accept(msg);
            }
        });
        ctx.get().setPacketHandled(true);
    }
}
