package fr.heraliz.evenements.cargo;

import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.evenements.pont.Parties;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.level.block.Block;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.simple.SimpleChannel;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

import java.util.Optional;
import java.util.function.BiConsumer;
import java.util.function.Consumer;
import java.util.function.Function;

/** Ce que le cargo enregistre des deux côtés : son bloc (sans objet), ses sons, ses paquets (serveur vers joueurs seulement). */
public final class CargoMod {
    private CargoMod() {
    }

    private static final DeferredRegister<Block> BLOCS = DeferredRegister.create(ForgeRegistries.BLOCKS, HeralizEvenements.MODID);
    private static final DeferredRegister<SoundEvent> SONS = DeferredRegister.create(ForgeRegistries.SOUND_EVENTS, HeralizEvenements.MODID);

    /** Corps du navire à l'ancre : jamais enregistré dans le monde, sans objet. Identifiant figé. */
    public static final RegistryObject<CargoBlock> COQUE = BLOCS.register("cargo_coque", CargoBlock::new);
    /** Corne de brume, machines, chaîne d'ancre, serrure d'une caisse qui s'ouvre. */
    public static final RegistryObject<SoundEvent> SIRENE = son("cargo_sirene", 420), MACHINES = son("cargo_machines", 110), CHAINE = son("cargo_chaine", 90), SERRURE = son("cargo_serrure", 24);

    private static RegistryObject<SoundEvent> son(String nom, float portee) {
        ResourceLocation id = new ResourceLocation(HeralizEvenements.MODID, nom);
        return SONS.register(nom, () -> SoundEvent.createFixedRangeEvent(id, portee));
    }

    // ------------------------------------------------------------------ paquets
    private static final String VERSION = "1";
    public static final SimpleChannel CANAL = NetworkRegistry.newSimpleChannel(new ResourceLocation(HeralizEvenements.MODID, "cargo"), () -> VERSION, VERSION::equals, VERSION::equals);
    /** Paquets reçus par le jeu d'un joueur, sur son fil principal (branché par la partie client). */
    public static volatile Consumer<Object> reception = p -> {
    };

    /** Le navire : son trajet, ou plus de navire (null). Envoyé au départ, à la connexion et à la fin. */
    public record Navire(Trajet trajet) {
        void ecrire(FriendlyByteBuf b) {
            b.writeBoolean(trajet != null);
            if (trajet != null) trajet.ecrire(b);
        }

        static Navire lire(FriendlyByteBuf b) {
            return new Navire(b.readBoolean() ? Trajet.lire(b) : null);
        }
    }

    /**
     * Caisses verrouillées, une fois par seconde, à ceux qui sont à bord ou tout près. Par caisse : son nom (clé), sa place (monde), secondes restantes, secondes à tenir, état, et le nom
     * du camp qui la tient (vide : personne).
     */
    public record Caisses(int depart, Caisse[] caisses) {
        public static final int FERMEE = 0, TENUE = 1, CONTESTEE = 2, OUVERTE = 3;

        public record Caisse(String nom, float x, float y, float z, int reste, int total, int etat, String camp, boolean mienne) {
        }

        void ecrire(FriendlyByteBuf b) {
            b.writeVarInt(depart);
            b.writeVarInt(caisses.length);
            for (Caisse c : caisses) {
                b.writeUtf(c.nom, 48);
                b.writeFloat(c.x);
                b.writeFloat(c.y);
                b.writeFloat(c.z);
                b.writeVarInt(c.reste);
                b.writeVarInt(c.total);
                b.writeByte(c.etat);
                b.writeUtf(c.camp, 32);
                b.writeBoolean(c.mienne);
            }
        }

        static Caisses lire(FriendlyByteBuf b) {
            int d = b.readVarInt();
            Caisse[] t = new Caisse[Math.max(0, Math.min(16, b.readVarInt()))];
            for (int i = 0; i < t.length; i++) {
                t[i] = new Caisse(b.readUtf(48), b.readFloat(), b.readFloat(), b.readFloat(), b.readVarInt(), b.readVarInt(), b.readByte(), b.readUtf(32), b.readBoolean());
            }
            return new Caisses(d, t);
        }
    }

    private static <T> void paquet(int id, Class<T> c, BiConsumer<T, FriendlyByteBuf> ecrire, Function<FriendlyByteBuf, T> lire) {
        CANAL.registerMessage(id, c, ecrire, lire, (m, ctx) -> {
            ctx.get().enqueueWork(() -> reception.accept(m));
            ctx.get().setPacketHandled(true);
        }, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
    }

    public static void enregistrer(IEventBus bus) {
        BLOCS.register(bus);
        SONS.register(bus);
        paquet(0, Navire.class, Navire::ecrire, Navire::lire);
        paquet(1, Caisses.class, Caisses::ecrire, Caisses::lire);
        Parties.serveur(HeralizEvenements.MODID, "fr.heraliz.evenements.serveur.PartieCargoServeur", bus);
        Parties.client(HeralizEvenements.MODID, "fr.heraliz.evenements.client.cargo.PartieCargo", bus);
    }
}
