package fr.heraliz.recolte.reseau;

import fr.heraliz.recolte.HeralizRecolte;
import fr.heraliz.recolte.pont.Crochet;
import net.minecraft.core.BlockPos;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkEvent;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.simple.SimpleChannel;

import java.util.Optional;
import java.util.function.Supplier;

/**
 * Paquets des vrais arbres de la carte (24/12). Ils ne passent pas par la casse de blocs de Minecraft : elle est refusée partout
 * aux joueurs (CRac, régions WorldGuard), et un arbre n'est jamais « cassé ».
 * <ul>
 *    <li>{@link Coup} (joueur → serveur) : « ma hache touche ce bloc de tronc » ; le serveur juge tout lui-même (outil, portée,
 *    cadence, joueur à terre), comme pour un gisement ;</li>
 *    <li>{@link Chute} (serveur → joueurs autour) : cet arbre tombe, vers là ; ses blocs partent au même instant, et le jeu du
 *    joueur dessine l'arbre qui bascule. Aucune entité.</li>
 * </ul>
 */
public final class ReseauRecolte {
    private static final String VERSION = "1";
    public static final SimpleChannel CANAL = NetworkRegistry.newSimpleChannel(new ResourceLocation(HeralizRecolte.MODID, "arbres"),
            () -> VERSION, VERSION::equals, VERSION::equals);

    /** Un coup reçu, avec celui qui l'a donné (fil du serveur) : branché par la partie serveur. */
    public record Recu(ServerPlayer joueur, BlockPos bloc) {
    }

    public static final Crochet<Recu> COUP_SERVEUR = new Crochet<>();
    /** Un arbre qui tombe (fil du jeu) : branché par la partie client. */
    public static final Crochet<Chute> CHUTE_CLIENT = new Crochet<>();

    private ReseauRecolte() {
    }

    public static void enregistrer() {
        CANAL.registerMessage(0, Coup.class, Coup::ecrire, Coup::lire, Coup::recevoir, Optional.of(NetworkDirection.PLAY_TO_SERVER));
        CANAL.registerMessage(1, Chute.class, Chute::ecrire, Chute::lire, Chute::recevoir, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
    }

    /** Joueur → serveur : le bloc de tronc touché à l'impact du geste. */
    public record Coup(BlockPos bloc) {
        void ecrire(FriendlyByteBuf b) {
            b.writeBlockPos(bloc);
        }

        static Coup lire(FriendlyByteBuf b) {
            return new Coup(b.readBlockPos());
        }

        void recevoir(Supplier<NetworkEvent.Context> c) {
            NetworkEvent.Context ctx = c.get();
            ctx.enqueueWork(() -> {
                ServerPlayer j = ctx.getSender();
                if (j != null) {
                    COUP_SERVEUR.accept(new Recu(j, bloc));
                }
            });
            ctx.setPacketHandled(true);
        }
    }

    /**
     * Serveur → joueurs qui voient ce coin de carte : l'arbre dont le pied est en {@code pied} tombe vers {@code direction} (lacet,
     * comme {@code getYRot}). {@code etat} : sa première case (forme et sens).
     */
    public record Chute(BlockPos pied, BlockState etat, float direction) {
        void ecrire(FriendlyByteBuf b) {
            b.writeBlockPos(pied);
            b.writeVarInt(Block.getId(etat));
            b.writeFloat(direction);
        }

        static Chute lire(FriendlyByteBuf b) {
            return new Chute(b.readBlockPos(), Block.stateById(b.readVarInt()), b.readFloat());
        }

        void recevoir(Supplier<NetworkEvent.Context> c) {
            NetworkEvent.Context ctx = c.get();
            ctx.enqueueWork(() -> CHUTE_CLIENT.accept(this));
            ctx.setPacketHandled(true);
        }
    }
}
