package fr.heraliz.armory.curios;

import fr.heraliz.armory.HeralizArmory;
import fr.heraliz.armory.armor.ArmorConfig;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import net.minecraft.core.NonNullList;
import net.minecraft.network.protocol.Packet;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;
import top.theillusivec4.curios.api.type.capability.ICuriosItemHandler;
import top.theillusivec4.curios.api.type.inventory.ICurioStacksHandler;
import top.theillusivec4.curios.api.type.inventory.IDynamicStackHandler;

import java.util.concurrent.atomic.AtomicBoolean;

/**
 * Équipement Curios d'un joueur, mis en forme une seule fois par tick pour tous ceux qui commencent à le voir (26/12).
 * Quand un joueur en voit arriver un autre, Curios (jar d'un autre auteur, intact) recopie tous les emplacements de cet autre
 * en NBT puis les écrit en octets, pour ce seul spectateur : cinquante joueurs qui reviennent au camp ensemble le faisaient
 * faire environ trois mille fois dans le même tick (un quart du blocage de 200 à 330 ms mesuré au banc), pour une
 * soixantaine de porteurs différents. Le premier envoi est maintenant gardé et le même paquet, octet pour octet, part aux
 * suivants (Minecraft partage déjà ainsi un paquet entre joueurs : {@code TRACKING_ENTITY}, {@code ChunkMap.broadcast}).
 * <p>Un paquet gardé ne sert que s'il dit encore la vérité :
 * <ul>
 * <li>il ne vit que le temps d'un tick ;</li>
 * <li>l'empreinte de l'équipement doit être la même : objets de chaque case, leur nombre et leurs données, cases,
 * affichage de chaque case, bonus de cases ({@link #empreinte}) ;</li>
 * <li>il est jeté dès que Curios signale un changement d'objet de ce porteur ({@link #oublier}, appelé par
 * {@code syncCurios}) : le seul changement que l'empreinte ne voit pas est une donnée changée à l'intérieur du même objet
 * (usure), et Curios l'envoie lui-même à tous ceux qui voient le porteur à son tick suivant, spectateurs servis par un
 * paquet gardé compris.</li>
 * </ul>
 * Branché par {@code CuriosContenuPorteurMixin} ; réglage {@code [reseau] arrivees_partagees} de heraliz_armory-common.toml
 * (false = un paquet refait par spectateur, comme avant). Fil serveur seulement ; rien ne tourne sans arrivée.
 */
public final class ArriveesPartagees {
    private ArriveesPartagees() {
    }

    private record Garde(long empreinte, Packet<?> paquet) {
    }

    /** Paquets de ce tick, par numéro d'entité du porteur ; vidé au premier envoi d'un autre tick. */
    private static final Int2ObjectOpenHashMap<Garde> GARDES = new Int2ObjectOpenHashMap<>();
    private static int tick = Integer.MIN_VALUE;
    private static final AtomicBoolean ANNONCE = new AtomicBoolean();
    /** Paquets mis en forme et paquets redonnés depuis le démarrage (fil serveur). */
    public static long faits, redonnes;

    private static boolean actif() {
        try {
            return ArmorConfig.ARRIVEES_PARTAGEES.get();
        } catch (IllegalStateException pasEncoreLue) {
            return false;
        }
    }

    /** Le serveur, si l'envoi peut passer par ici : un vrai joueur connecté, sur le fil serveur, réglage allumé. */
    private static MinecraftServer serveur(Player spectateur) {
        return spectateur instanceof ServerPlayer sp && sp.connection != null && sp.server.isSameThread() && actif() ? sp.server : null;
    }

    /** Un joueur commence à voir {@code porteur} : lui redonne le paquet déjà fait. Faux : rien d'utilisable, Curios le fait. */
    public static boolean redonner(Player spectateur, Entity porteur, ICuriosItemHandler equipement) {
        MinecraftServer srv = serveur(spectateur);
        if (srv == null || GARDES.isEmpty() || tick != srv.getTickCount()) return false;
        Garde g = GARDES.get(porteur.getId());
        if (g == null || g.empreinte() != empreinte(equipement)) return false;
        PacketDistributor.PLAYER.with(() -> (ServerPlayer) spectateur).send(g.paquet());
        redonnes++;
        if (ANNONCE.compareAndSet(false, true)) {
            HeralizArmory.LOGGER.info("[armurerie] équipement des arrivants : premier paquet partagé entre plusieurs joueurs");
        }
        return true;
    }

    /** Envoi de Curios, inchangé ; le paquet mis en forme est gardé pour les autres spectateurs de ce tick. */
    public static void envoyer(SimpleChannel canal, PacketDistributor.PacketTarget cible, Object paquet, Player spectateur,
                               Entity porteur, ICuriosItemHandler equipement) {
        MinecraftServer srv = serveur(spectateur);
        if (srv == null) {
            canal.send(cible, paquet);
            return;
        }
        // les deux gestes de SimpleChannel.send, séparés pour garder le résultat du premier
        Packet<?> forme = canal.toVanillaPacket(paquet, cible.getDirection());
        if (tick != srv.getTickCount()) {
            GARDES.clear();
            tick = srv.getTickCount();
        }
        GARDES.put(porteur.getId(), new Garde(empreinte(equipement), forme));
        faits++;
        cible.send(forme);
    }

    /** Curios vient de voir un objet changer chez ce porteur : son paquet gardé ne vaut plus rien. */
    public static void oublier(Entity porteur) {
        if (!GARDES.isEmpty()) GARDES.remove(porteur.getId());
    }

    /**
     * Tout ce que contient le paquet ({@code CurioStacksHandler.getSyncTag}), reconnu sans rien recopier : identité des
     * objets et de leurs données, nombres, affichage des cases, bonus de cases. Sans allocation notable (~0,2 µs).
     */
    private static long empreinte(ICuriosItemHandler equipement) {
        long h = 1;
        for (ICurioStacksHandler type : equipement.getCurios().values()) {
            h = mele(h, System.identityHashCode(type));
            h = piles(h, type.getStacks());
            h = piles(h, type.getCosmeticStacks());
            NonNullList<Boolean> affichage = type.getRenders();
            h = mele(h, affichage.size());
            for (int i = 0; i < affichage.size(); i++) h = mele(h, affichage.get(i) ? 1 : 2);
            h = mele(h, (type.isVisible() ? 1 : 0) | (type.hasCosmetic() ? 2 : 0) | (type.canToggleRendering() ? 4 : 0));
            if (!type.getModifiers().isEmpty()) {
                for (AttributeModifier m : type.getModifiers().values()) h = mele(h, System.identityHashCode(m));
            }
        }
        return h;
    }

    private static long piles(long h, IDynamicStackHandler cases) {
        int n = cases.getSlots();
        h = mele(h, n);
        for (int i = 0; i < n; i++) {
            ItemStack pile = cases.getStackInSlot(i);
            h = mele(h, System.identityHashCode(pile));
            if (!pile.isEmpty()) {
                h = mele(h, pile.getCount());
                h = mele(h, System.identityHashCode(pile.getTag()));
            }
        }
        return h;
    }

    private static long mele(long h, int v) {
        h = (h ^ v) * 0x9E3779B97F4A7C15L;
        return h ^ (h >>> 32);
    }
}
