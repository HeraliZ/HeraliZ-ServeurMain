package com.Spartan.check.movement;

import com.Spartan.check.MovementCheck;
import com.Spartan.check.movement.model.LatenceSuivi;
import com.Spartan.config.SpartanConfig;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.server.level.ServerPlayer;

/**
 * Latence trafiquée (« faux lag », audit du 02/11, point 14) : la latence keepalive de Minecraft, dont TaCZ se sert pour
 * remonter le temps des hitbox et Spartan pour ses marges, comparée aux réponses aux transactions (voir LatenceSuivi).
 * Alerte seulement (catégorie « reseau » : aucun renvoi). Nécessite les transactions.
 *
 * <p>Quel que soit le réglage de l'alerte, les marges de Spartan ne suivent plus une latence keepalive plus grande que la
 * latence mesurée ({@link #effective}) : un faux lag n'élargit plus les exemptions.
 */
public class LatenceCheck extends MovementCheck {
    private static final Map<UUID, LatenceSuivi> SUIVIS = new ConcurrentHashMap<>();

    public LatenceCheck() {
        super("Latence", "reseau");
    }

    /** Latence à utiliser pour les marges (ms). */
    public static int effective(ServerPlayer p) {
        int l = Math.max(0, p.latency);
        LatenceSuivi s = SUIVIS.get(p.getUUID());
        return s == null || !SpartanConfig.TRANSACTIONS.get() ? l : s.effective(l);
    }

    /** Écart toléré (ms) entre le ping mesuré et la latence de Minecraft, voir {@link #pourRecul}. */
    private static final int MARGE_RECUL_MS = 150;

    /**
     * Ping de ce joueur (ms) pour juger ses balles, explosions et coups là où il voyait sa cible : lu par TaCZ (19/11, mixin
     * TaczReculMixin sur HitboxHelper.getFixedBoundingBox) et par Tactique (HistoriqueCorpsServeur, par réflexion : ne jamais
     * renommer cette méthode ni sa classe). Fil du serveur.
     * <p>
     * 23/12 : c'est la mesure des transactions ({@link LatenceSuivi#recente}), plus la latence de Minecraft. Celle-ci n'est
     * mesurée que toutes les 15 à 25 s et ne garde qu'un quart de chaque mesure : 0 au début d'une connexion, puis fausse pendant
     * une minute après un seul gel au mauvais moment. Vrai jeu : 196 ms comptés pour un tireur à 60, une balle bien visée sur
     * deux perdue sur une cible qui zigzague.
     * <p>
     * Jamais plus que la latence de Minecraft + {@value #MARGE_RECUL_MS} ms : retenir ses réponses aux transactions ne suffit pas
     * pour toucher un joueur déjà à couvert. Retenir les réponses keepalive (« faux lag ») ne sert plus à rien. Pas encore de
     * réponse, ou réglage coupé : la latence de Minecraft.
     */
    public static int pourRecul(ServerPlayer tireur) {
        appelsRecul++;
        int l = Math.max(0, tireur.latency);
        if (!SpartanConfig.TIRS_RECUL_MESURE.get() || !SpartanConfig.TRANSACTIONS.get()) {
            return l;
        }
        LatenceSuivi s = SUIVIS.get(tireur.getUUID());
        int mesure = s == null ? 0 : s.recente();
        if (mesure == 0 || l == 0) {
            return Math.max(mesure, l);
        }
        return Math.min(mesure, l + MARGE_RECUL_MS);
    }

    /** Appels de TaCZ à {@link #pourRecul} depuis le démarrage (0 : le Mixin n'est pas branché, voir TirsTacz). */
    private static long appelsRecul;

    public static long appelsRecul() {
        return appelsRecul;
    }

    @Override
    public void onPong(ServerPlayer player, long sentNanos, long nanos) {
        SUIVIS.computeIfAbsent(player.getUUID(), u -> new LatenceSuivi()).pong(nanos - sentNanos, nanos);
    }

    /** Une fois par seconde (appelé à chaque tick du joueur hors grâce). */
    @Override
    public void check(ServerPlayer player) {
        if (player.tickCount % 20 != 0) {
            return;
        }
        LatenceSuivi s = SUIVIS.get(player.getUUID());
        if (s == null) {
            return;
        }
        int n = s.seconde(Math.max(0, player.latency), SpartanConfig.FAKE_LAG_MARGIN_MS.get(), SpartanConfig.FAKE_LAG_MIN_MS.get());
        if (SpartanConfig.CHECK_FAKE_LAG.get() && n >= SpartanConfig.FAKE_LAG_SAMPLES.get()) {
            s.remettre();
            flag(player, String.format("latence annoncée à Minecraft %d ms (dernière mesure keepalive) alors que le jeu répond "
                            + "aux transactions en %d ms au plus depuis 30 s, %d mesures de suite : réponses keepalive retenues"
                            + " (faux lag, « backtrack » avec TaCZ) ?", s.derniereMesure(), s.reference(), n));
        }
    }

    /** Une grâce (téléportation, réapparition) ne change rien à la latence : l'historique est gardé. */
    @Override
    public void onGrace(UUID uuid) {
    }

    @Override
    public void clear(UUID uuid) {
        SUIVIS.remove(uuid);
    }
}
