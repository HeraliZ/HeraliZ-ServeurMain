package fr.heraliz.evenements.reseau;

import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.evenements.convoi.EtatConvoi;
import fr.heraliz.evenements.pont.Crochet;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;

import javax.annotation.Nullable;

/**
 * Canal {@code heraliz_evenements:main} (26/12), du serveur vers les joueurs seulement : l'état d'un convoi (à son arrivée et à
 * chaque changement) et les effets vus par ceux qui sont près (explosion d'un véhicule, fumigène, grenade). Jars des joueurs et
 * du serveur de la même fabrication.
 */
public final class Reseau {
    private Reseau() {
    }

    private static final String VERSION = "1";
    public static final SimpleChannel CANAL = NetworkRegistry.newSimpleChannel(new ResourceLocation(HeralizEvenements.MODID, "main"),
            () -> VERSION, VERSION::equals, VERSION::equals);
    /** Reçu chez le joueur ({@link Convoi}, {@link Effet}) : branché par la partie client. */
    public static final Crochet<Object> RECEPTION = new Crochet<>();

    /** L'état d'un convoi ; {@code etat} null : il n'existe plus. */
    public record Convoi(int id, @Nullable EtatConvoi etat) {
        void ecrire(FriendlyByteBuf b) {
            b.writeVarInt(id);
            b.writeBoolean(etat != null);
            if (etat != null) etat.ecrire(b);
        }

        static Convoi lire(FriendlyByteBuf b) {
            int id = b.readVarInt();
            return new Convoi(id, b.readBoolean() ? EtatConvoi.lire(b) : null);
        }
    }

    /** Effet à un endroit : {@link #EXPLOSION} d'un véhicule, {@link #FUMIGENE} (12 s), {@link #GRENADE}. */
    public record Effet(byte genre, double x, double y, double z) {
        public static final byte EXPLOSION = 0, FUMIGENE = 1, GRENADE = 2;

        void ecrire(FriendlyByteBuf b) {
            b.writeByte(genre);
            b.writeDouble(x);
            b.writeDouble(y);
            b.writeDouble(z);
        }

        static Effet lire(FriendlyByteBuf b) {
            return new Effet(b.readByte(), b.readDouble(), b.readDouble(), b.readDouble());
        }
    }

    /** Repère d'un événement immobile sur la carte M ({@link #PLATEFORME}) ; {@code etat} : {@link #PARTI}, {@link #CALME}, {@link #COMBAT}. */
    public record Repere(String id, byte signe, double x, double z, byte etat) {
        public static final byte PLATEFORME = 0, PARTI = 0, CALME = 1, COMBAT = 2;

        void ecrire(FriendlyByteBuf b) {
            b.writeUtf(id, 64);
            b.writeByte(signe);
            b.writeDouble(x);
            b.writeDouble(z);
            b.writeByte(etat);
        }

        static Repere lire(FriendlyByteBuf b) {
            return new Repere(b.readUtf(64), b.readByte(), b.readDouble(), b.readDouble(), b.readByte());
        }
    }

    public static void enregistrer() {
        CANAL.messageBuilder(Convoi.class, 0, NetworkDirection.PLAY_TO_CLIENT).encoder(Convoi::ecrire).decoder(Convoi::lire)
                .consumerMainThread((m, c) -> RECEPTION.accept(m)).add();
        CANAL.messageBuilder(Repere.class, 2, NetworkDirection.PLAY_TO_CLIENT).encoder(Repere::ecrire).decoder(Repere::lire)
                .consumerMainThread((m, c) -> RECEPTION.accept(m)).add();
        CANAL.messageBuilder(Effet.class, 1, NetworkDirection.PLAY_TO_CLIENT).encoder(Effet::ecrire).decoder(Effet::lire)
                .consumerMainThread((m, c) -> RECEPTION.accept(m)).add();
    }

    public static void envoyer(ServerPlayer p, Object message) {
        CANAL.send(PacketDistributor.PLAYER.with(() -> p), message);
    }

    public static void aTous(ServerLevel l, Object message) {
        for (ServerPlayer p : l.players()) envoyer(p, message);
    }

    public static void pres(ServerLevel l, double x, double y, double z, double portee, Object message) {
        for (ServerPlayer p : l.players()) if (p.distanceToSqr(x, y, z) < portee * portee) envoyer(p, message);
    }
}
