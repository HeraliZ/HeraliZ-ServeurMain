package fr.heraliz.carte;

import fr.heralisz.utils.pont.Crochet;
import io.netty.handler.codec.DecoderException;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.util.ArrayList;
import java.util.List;
import java.util.zip.CRC32;
import java.util.zip.Deflater;
import java.util.zip.DeflaterOutputStream;
import java.util.zip.InflaterInputStream;

/**
 * Canal {@code heraliz_carte:main} (version 4, facultatif des deux côtés). La liste des lieux nommés de la carte
 * ({@link LieuxS2C}), envoyée à la connexion et à chaque changement fait par le staff, avec un repère par recycleur de la
 * carte (19/11 : type {@link Lieu.Type#RECYCLEUR}, ajouté et retiré tout seul) ; la base de son clan
 * ({@link BaseC2S} à l'ouverture de la carte, réponse {@link BaseS2C}) ; où l'on ne construit pas et les zones d'extraction possibles
 * ({@link CalquesC2S}, réponse {@link CalquesS2C} une seule fois tant que rien ne change). Les territoires des clans
 * passent par le mod des clans ({@code fr.heralisz.clans.api.CarteApi}), les extractions par le leur
 * ({@code com.heraliz.extraction.api.ExtractionApi}), les pings par heraliz_ping.
 */
public final class CarteNet {
    private CarteNet() {
    }

    /** 2 (04/11) : repère de la base de son clan ({@link BaseC2S}, {@link BaseS2C}). 3 (24/12) : calques ({@link CalquesC2S}, {@link CalquesS2C}). 4 (02/01) : terrains de clan. */
    public static final String VERSION = "4";
    public static final SimpleChannel CANAL = NetworkRegistry.ChannelBuilder.named(HeralizCarte.id("main"))
            .networkProtocolVersion(() -> VERSION)
            .clientAcceptedVersions(NetworkRegistry.acceptMissingOr(VERSION))
            .serverAcceptedVersions(NetworkRegistry.acceptMissingOr(VERSION))
            .simpleChannel();

    /** Paquets reçus par le client : traités par la partie client (client.PartieClient), neutre ailleurs. */
    public static final Crochet<Object> RECEPTION_CLIENT = new Crochet<>();
    /** Demandes de la base reçues par le serveur : traitées par la partie serveur (serveur.PartieServeur), neutre ailleurs. */
    public static final Crochet<ServerPlayer> DEMANDE_BASE = new Crochet<>();
    /** Demandes des calques reçues par le serveur : traitées par la partie serveur, neutre ailleurs. */
    public static final Crochet<DemandeCalques> DEMANDE_CALQUES = new Crochet<>();

    public record DemandeCalques(ServerPlayer joueur, long version) {
    }

    /** Demande du joueur à l'ouverture de la carte (24/12), avec la version des calques qu'il a déjà (0 : rien). */
    public record CalquesC2S(long version) {
        public void ecrire(FriendlyByteBuf b) {
            b.writeLong(version);
        }

        public static CalquesC2S lire(FriendlyByteBuf b) {
            return new CalquesC2S(b.readLong());
        }
    }

    /** Un nom à un endroit de la carte. */
    public record Point(String nom, int x, int z) {
        void ecrire(FriendlyByteBuf b) {
            b.writeUtf(Lieu.nettoyer(nom), Lieu.NOM_MAX);
            b.writeInt(x);
            b.writeInt(z);
        }

        static Point lire(FriendlyByteBuf b) {
            return new Point(b.readUtf(Lieu.NOM_MAX), b.readInt(), b.readInt());
        }
    }

    /**
     * Calques de la carte (24/12) : cases où l'on ne construit pas (0 libre, 1 trait fin, 2 grand lieu), compressées ({@link #compresser}, une vingtaine de
     * ko pour toute l'île ; vide : le serveur n'en a pas), bunkers à nommer (vide tant que le serveur les cache) et toutes les zones d'extraction (nom : leur numéro).
     * version : empreinte du contenu. terrains (02/01, bases en terrains de clan) : x, z, état de chacun à la suite (0 libre, 1 au clan du joueur, 2 pris), puis leur côté en blocs.
     */
    public record CalquesS2C(long version, int x0, int z0, int pas, int largeur, int hauteur, byte[] donnees, List<Point> bunkers, List<Point> extractions, int[] terrains) {
        private static final int COTE_MAX = 4096, OCTETS_MAX = 512 * 1024, POINTS_MAX = 512, TERRAINS_MAX = 3 * 1024;

        public static CalquesS2C de(int x0, int z0, int pas, int largeur, int hauteur, byte[] donnees, List<Point> bunkers, List<Point> extractions, int[] terrains) {
            CRC32 c = new CRC32();
            c.update(donnees);
            long suite = 31L * (31L * (31L * x0 + z0) + pas) + bunkers.hashCode() * 17L + extractions.hashCode() + (terrains.length == 0 ? 0 : java.util.Arrays.hashCode(terrains));
            return new CalquesS2C(c.getValue() << 32 | suite & 0xFFFFFFFEL | 1L, x0, z0, pas, largeur, hauteur, donnees, List.copyOf(bunkers), List.copyOf(extractions), terrains.length > TERRAINS_MAX ? java.util.Arrays.copyOf(terrains, TERRAINS_MAX) : terrains);
        }

        public static byte[] compresser(byte[] cases) {
            ByteArrayOutputStream o = new ByteArrayOutputStream();
            Deflater d = new Deflater(Deflater.BEST_COMPRESSION);
            try (DeflaterOutputStream z = new DeflaterOutputStream(o, d)) {
                z.write(cases);
            } catch (IOException e) {
                throw new UncheckedIOException(e);
            } finally {
                d.end();
            }
            return o.toByteArray();
        }

        /** Les cases dépliées ; tableau vide si le message est abîmé. */
        public byte[] cases() {
            try (InflaterInputStream in = new InflaterInputStream(new ByteArrayInputStream(donnees))) {
                byte[] cases = in.readNBytes(largeur * hauteur);
                return cases.length == largeur * hauteur ? cases : new byte[0];
            } catch (IOException e) {
                return new byte[0];
            }
        }

        public void ecrire(FriendlyByteBuf b) {
            b.writeLong(version);
            b.writeInt(x0);
            b.writeInt(z0);
            b.writeVarInt(pas);
            b.writeVarInt(largeur);
            b.writeVarInt(hauteur);
            b.writeByteArray(donnees);
            points(b, bunkers);
            points(b, extractions);
            b.writeVarIntArray(terrains);
        }

        public static CalquesS2C lire(FriendlyByteBuf b) {
            long v = b.readLong();
            int x0 = b.readInt(), z0 = b.readInt(), pas = Math.max(1, b.readVarInt()), l = b.readVarInt(), h = b.readVarInt();
            if (l < 0 || h < 0 || l > COTE_MAX || h > COTE_MAX) throw new DecoderException("calques de la carte trop grands : " + l + " x " + h);
            return new CalquesS2C(v, x0, z0, pas, l, h, b.readByteArray(OCTETS_MAX), points(b), points(b), b.readVarIntArray(TERRAINS_MAX));
        }

        private static void points(FriendlyByteBuf b, List<Point> l) {
            int n = Math.min(POINTS_MAX, l.size());
            b.writeVarInt(n);
            for (int i = 0; i < n; i++) l.get(i).ecrire(b);
        }

        private static List<Point> points(FriendlyByteBuf b) {
            int n = Math.min(POINTS_MAX, b.readVarInt());
            List<Point> l = new ArrayList<>(n);
            for (int i = 0; i < n; i++) l.add(Point.lire(b));
            return l;
        }
    }

    /**
     * Demande du joueur à l'ouverture de la carte (04/11, demande du propriétaire : « un petit logo du claim block sur la
     * carte, pour y retourner à pied si on n'a pas de home ») : où est la base de son clan ? Sans contenu.
     */
    public record BaseC2S() {
        public void ecrire(FriendlyByteBuf b) {
        }

        public static BaseC2S lire(FriendlyByteBuf b) {
            return new BaseC2S();
        }
    }

    /** Réponse : armoire (Claim Block) de la base de son clan, son monde et son bloc ; {@link #AUCUNE} sans base. */
    public record BaseS2C(boolean a, String monde, int x, int y, int z) {
        public static final BaseS2C AUCUNE = new BaseS2C(false, "", 0, 0, 0);

        public void ecrire(FriendlyByteBuf b) {
            b.writeBoolean(a);
            if (!a) return;
            b.writeUtf(monde, 128);
            b.writeInt(x);
            b.writeInt(y);
            b.writeInt(z);
        }

        public static BaseS2C lire(FriendlyByteBuf b) {
            if (!b.readBoolean()) return AUCUNE;
            return new BaseS2C(true, b.readUtf(128), b.readInt(), b.readInt(), b.readInt());
        }
    }

    /** Les lieux de tous les mondes (ceux du staff, puis les repères des recycleurs) et le nom de la carte (sous-titre de l'écran). */
    public record LieuxS2C(String nomCarte, List<Lieu> lieux) {
        public static final int MAX = 512;

        public void ecrire(FriendlyByteBuf b) {
            b.writeUtf(Lieu.nettoyer(nomCarte), Lieu.NOM_MAX);
            int n = Math.min(MAX, lieux.size());
            b.writeVarInt(n);
            for (int i = 0; i < n; i++) lieux.get(i).ecrire(b);
        }

        public static LieuxS2C lire(FriendlyByteBuf b) {
            String nom = b.readUtf(Lieu.NOM_MAX);
            int n = Math.min(MAX, b.readVarInt());
            List<Lieu> l = new ArrayList<>(n);
            for (int i = 0; i < n; i++) l.add(Lieu.lire(b));
            return new LieuxS2C(nom, l);
        }
    }

    public static void enregistrer() {
        CANAL.messageBuilder(LieuxS2C.class, 0, NetworkDirection.PLAY_TO_CLIENT)
                .encoder(LieuxS2C::ecrire).decoder(LieuxS2C::lire)
                .consumerMainThread((m, ctx) -> RECEPTION_CLIENT.accept(m))
                .add();
        CANAL.messageBuilder(BaseC2S.class, 1, NetworkDirection.PLAY_TO_SERVER)
                .encoder(BaseC2S::ecrire).decoder(BaseC2S::lire)
                .consumerMainThread((m, ctx) -> {
                    ServerPlayer p = ctx.get().getSender();
                    if (p != null) DEMANDE_BASE.accept(p);
                })
                .add();
        CANAL.messageBuilder(BaseS2C.class, 2, NetworkDirection.PLAY_TO_CLIENT)
                .encoder(BaseS2C::ecrire).decoder(BaseS2C::lire)
                .consumerMainThread((m, ctx) -> RECEPTION_CLIENT.accept(m))
                .add();
        CANAL.messageBuilder(CalquesC2S.class, 3, NetworkDirection.PLAY_TO_SERVER)
                .encoder(CalquesC2S::ecrire).decoder(CalquesC2S::lire)
                .consumerMainThread((m, ctx) -> {
                    ServerPlayer p = ctx.get().getSender();
                    if (p != null) DEMANDE_CALQUES.accept(new DemandeCalques(p, m.version()));
                })
                .add();
        CANAL.messageBuilder(CalquesS2C.class, 4, NetworkDirection.PLAY_TO_CLIENT)
                .encoder(CalquesS2C::ecrire).decoder(CalquesS2C::lire)
                .consumerMainThread((m, ctx) -> RECEPTION_CLIENT.accept(m))
                .add();
    }

    /** Vrai si le client du joueur a le mod (sinon on ne lui envoie rien). */
    public static boolean present(ServerPlayer p) {
        return CANAL.isRemotePresent(p.connection.connection);
    }

    public static void versJoueur(ServerPlayer p, Object msg) {
        if (present(p)) CANAL.send(PacketDistributor.PLAYER.with(() -> p), msg);
    }
}
