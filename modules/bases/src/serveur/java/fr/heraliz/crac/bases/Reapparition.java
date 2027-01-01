package fr.heraliz.crac.bases;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.function.Supplier;
import fr.heraliz.crac.network.C2SReapparition;
import fr.heraliz.crac.network.NetworkHandler;
import fr.heraliz.crac.network.S2CReapparition;
import net.minecraft.ChatFormatting;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber;
import net.minecraftforge.network.NetworkEvent.Context;
import net.minecraftforge.network.PacketDistributor;

/**
 * Réapparition au camp ou à la base (25/10, demande du propriétaire). À la mort, le joueur reçoit ce que permet sa
 * situation ({@link TeleportBase#raison}) ; son écran de mort propose « Au camp » (toujours) et « À la base » (s'il a une
 * base et le droit, une fois le délai partagé avec /home fini). Son choix n'est gardé que s'il est mort ; à la
 * réapparition, le serveur revérifie tout ({@link TeleportBase#teleporter}) : délai encore en cours, droit retiré, base
 * détruite = réapparition au camp, avec un message. Le camp, c'est la réapparition habituelle (point de réveil du
 * spawn, HeraliZ Utils), qui passe avant. Depuis le 15/11 (audit perf n° 2), « À la base » choisi alors que la base est
 * possible : HeraliZ Utils fait réapparaître le joueur sur la carte (SpawnApi.reapparitionALaBase), d'où la base est
 * dans le même monde ; refusée au dernier moment, il est envoyé au camp.
 */
@EventBusSubscriber(modid = "crac")
public final class Reapparition {
    private static final Map<UUID, Boolean> CHOIX = new HashMap<>();

    private Reapparition() {
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void mort(LivingDeathEvent e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || p.getTags().contains("heraliz_bot")) {
            return;
        }
        CHOIX.remove(p.getUUID());
        int raison = TeleportBase.raisonMort(p);
        if (raison == TeleportBase.OK) {
            // 01/11 : « À la base » proposé : les tronçons de l'armoire chargés en tâche de fond pendant l'écran de mort
            // (avant : à la réapparition, sur le fil du serveur)
            TeleportBase.precharger(p, 1);
        }
        NetworkHandler.CHANNEL.send(PacketDistributor.PLAYER.with(() -> p), new S2CReapparition(raison, TeleportBase.resteMs(p)));
    }

    public static void traiter(C2SReapparition m, Supplier<Context> ctx) {
        ServerPlayer p = ctx.get().getSender();
        ctx.get().enqueueWork(() -> {
            // le choix ne compte que pour un joueur mort, juste avant sa demande de réapparition. 21/11 (choix du propriétaire
            // « sécurités en plus ») : deux d'un coup au plus, puis un par demi-seconde ; l'écran de mort n'en envoie qu'un
            // (boutons actifs après 1 s, une seule fois par écran) : un joueur normal n'est jamais arrêté
            if (p != null && !p.isAlive()
                && fr.heraliz.crac.network.PacketThrottle.allowBurst(p, fr.heraliz.crac.network.PacketThrottle.Kind.REAPPARITION, 500L, 2)) {
                CHOIX.put(p.getUUID(), m.base());
                if (m.base()) {
                    TeleportBase.precharger(p, 1);   // ticket de 30 s rafraîchi (long arrêt sur l'écran de mort)
                    // 15/11 (audit perf n° 2) : base possible maintenant : réapparition sur la carte, d'où la base est
                    // dans le même monde (avant : carte, puis camp, puis base, trois changements de monde)
                    if (TeleportBase.raisonMort(p) == TeleportBase.OK) {
                        Deplacements.reapparitionALaBase(p);
                    }
                }
            }
        });
        ctx.get().setPacketHandled(true);
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void reapparition(PlayerEvent.PlayerRespawnEvent e) {
        if (e.isEndConquered() || !(e.getEntity() instanceof ServerPlayer p)) {
            return;
        }
        Boolean base = CHOIX.remove(p.getUUID());
        if (base == null || !base) {
            return;
        }
        fr.heraliz.crac.claim.Claim c = TeleportBase.base(p);
        int r = TeleportBase.teleporter(p);
        if (r != TeleportBase.OK && !p.level().dimension().location().equals(MondeBases.SPAWN)) {
            // 15/11 : réapparu sur la carte pour aller à sa base (sans passer par le camp) : la base refuse, direction le camp
            Deplacements.allerAuSpawn(p);
        }
        if (r == TeleportBase.OK) {
            Deplacements.apres(p, T.t("crac.reapparition.base", "Te voici à ta base. Prochaine téléportation vers ta base (/home compris) dans %s.",
                T.duree(TeleportBase.resteMs(p) + 999)).withStyle(ChatFormatting.GREEN));
        } else if (r < 0 && c != null && c.home() != null) {
            // HeraliZ (03/11) : home posé de la base bouché ou plus sûr
            Deplacements.apres(p, T.t("crac.reapparition.obstrue_home",
                "Réapparition à la base impossible : le home « %s » est bouché ou n'est plus sûr. Te voici au camp.", c.homeNom())
                .withStyle(ChatFormatting.RED));
        } else if (r < 0) {
            Deplacements.apres(p, T.t("crac.reapparition.obstrue",
                "Réapparition à la base impossible : la place devant l'armoire est bouchée. Te voici au camp.").withStyle(ChatFormatting.RED));
        } else {
            Deplacements.apres(p, T.t("crac.reapparition.refus", "Réapparition à la base impossible : %s Te voici au camp.",
                TeleportBase.texte(p, r)).withStyle(ChatFormatting.RED));
        }
    }

    /**
     * Connexion d'un joueur encore mort (déconnecté sur l'écran de mort, ou tué en se déconnectant en combat) : son écran
     * de mort se rouvre sans nouvelle mort, il lui faut l'état de maintenant (avant : « Vérification… » sans fin et
     * « À la base » jamais proposé).
     */
    @SubscribeEvent
    public static void connexion(PlayerEvent.PlayerLoggedInEvent e) {
        if (e.getEntity() instanceof ServerPlayer p && !p.isAlive() && !p.getTags().contains("heraliz_bot")) {
            CHOIX.remove(p.getUUID());
            NetworkHandler.CHANNEL.send(PacketDistributor.PLAYER.with(() -> p), new S2CReapparition(TeleportBase.raisonMort(p), TeleportBase.resteMs(p)));
        }
    }

    @SubscribeEvent
    public static void deconnexion(PlayerEvent.PlayerLoggedOutEvent e) {
        CHOIX.remove(e.getEntity().getUUID());
    }
}
