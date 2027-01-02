package fr.heraliz.crac.terrains;

import fr.heraliz.crac.network.NetworkHandler;
import java.util.function.Supplier;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.loading.FMLEnvironment;
import net.minecraftforge.network.NetworkEvent.Context;

/** L'état d'un terrain, pour ouvrir ses écrans ou les remettre à jour après une action. */
public record S2CTerrain(VueTerrain vue) {
    public static void encode(S2CTerrain msg, FriendlyByteBuf buf) {
        VueTerrain.encode(msg.vue, buf);
    }

    public static S2CTerrain decode(FriendlyByteBuf buf) {
        return new S2CTerrain(VueTerrain.decode(buf));
    }

    public static void handle(S2CTerrain msg, Supplier<Context> ctx) {
        ctx.get().enqueueWork(() -> {
            if (FMLEnvironment.dist == Dist.CLIENT) {
                NetworkHandler.RECEPTION_CLIENT.accept(msg);
            }
        });
        ctx.get().setPacketHandled(true);
    }
}
