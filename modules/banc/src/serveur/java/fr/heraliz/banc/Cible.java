package fr.heraliz.banc;

import net.minecraft.network.protocol.game.ServerboundMovePlayerPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;

import javax.annotation.Nullable;
import java.lang.reflect.Field;
import java.util.List;
import java.util.Map;

/**
 * Cible d'essai des tirs (23/12, demande du propriétaire : « les balles touchent bien ») : un bot qui va et vient en ligne
 * droite pendant qu'un vrai jeu lui tire dessus (HeraliZ Capture, étape « tir_cible » ; outils/jeu_essai.py --tirs).
 * <p>
 * Pour que la mesure vaille pour un vrai joueur, le bot bouge exactement comme lui, vu du serveur : sa nouvelle place arrive
 * dans un vrai paquet de position ({@code handleMovePlayer}) AVANT le tick des mondes, puis le tick de sa connexion est fait
 * comme par {@code ServerGamePacketListenerImpl.tick} (le joueur est remis à la place du paquet après son tick). Les autres
 * bots du banc, eux, marchent pendant leur tick : d'un tick en avance dans l'historique des places de TaCZ.
 * <p>
 * {@code /bots cible <longueur> <allure> [face] [gigue]} (d'où la commande est tapée, vers l'est) ; {@code /bots cible stop}.
 * Vie remise à fond à chaque tick : jamais tué.
 */
final class Cible {
    private Cible() {
    }

    /** Vitesses d'un joueur, en blocs par tick. */
    private static final Map<String, Double> ALLURES = Map.of("immobile", 0.0, "marche", 0.2158, "course", 0.2806,
            "saut", 0.3550, "accroupi", 0.0648);
    static final List<String> NOMS = List.of("immobile", "marche", "course", "saut", "accroupi");
    private static final double VIE = 1024.0;
    private static final RandomSource R = RandomSource.create();

    @Nullable
    private static Pilote pilote;
    @Nullable
    private static ServerLevel niveau;
    private static double x0, y0, z0, longueur, vitesse, avance, hauteur, vy;
    private static int sens, gigue;
    /** Regarde le tireur (vers le nord) et se déplace de côté, sinon il regarde là où il va. */
    private static boolean face, saut, accroupi, retard;

    /** Le bot {@code p} devient (ou reste) la cible, avec cette allure ; faux si l'allure est inconnue. */
    static boolean regler(@Nullable Pilote p, ServerLevel lv, Vec3 depart, int longueurBlocs, String allure, boolean regardeNord, int gigueP) {
        Double v = ALLURES.get(allure);
        if (v == null || p == null) return false;
        pilote = p;
        niveau = lv;
        x0 = depart.x;
        y0 = depart.y;
        z0 = depart.z;
        longueur = Math.max(1, longueurBlocs);
        vitesse = v;
        saut = allure.equals("saut");
        accroupi = allure.equals("accroupi");
        face = regardeNord;
        gigue = gigueP;
        avance = longueur / 2;
        hauteur = vy = 0;
        sens = 1;
        retard = false;
        if (p.etat != Pilote.Etat.PREPARATION && p.enLigne()) installer(p, p.joueur);
        return true;
    }

    static boolean est(Pilote p) {
        return p == pilote;
    }

    @Nullable
    static Pilote pilote() {
        return pilote;
    }

    static void oublier() {
        pilote = null;
        niveau = null;
    }

    /** À sa place, en survie, une arme en main comme en combat, vie énorme. */
    static void installer(Pilote p, ServerPlayer j) {
        p.etat = Pilote.Etat.CIBLE;
        j.setGameMode(GameType.SURVIVAL);
        AttributeInstance vie = j.getAttribute(Attributes.MAX_HEALTH);
        if (vie != null) vie.setBaseValue(VIE);
        j.setHealth(j.getMaxHealth());
        j.getFoodData().setFoodLevel(20);
        j.stopRiding();
        j.teleportTo(niveau, x0 + avance, y0, z0, lacet(), 0f);
        confirmer(j);
        niveau.getChunkSource().move(j);
        HeralizBanc.LOG.info("[banc] CIBLE {} : {} blocs/tick sur {} blocs depuis {} {} {}, {}, retards {} %", p.nom, vitesse, longueur, x0, y0, z0,
                face ? "de face" : "de profil", gigue);
    }

    private static float lacet() {
        return face ? 180f : sens > 0 ? -90f : 90f;
    }

    /**
     * Le jeu d'un joueur confirme chaque téléportation ({@code ServerboundAcceptTeleportationPacket}) ; sans ça, ses paquets de
     * position sont ignorés. Le numéro à renvoyer est privé : la place attendue (seul champ Vec3 de la connexion) est effacée.
     */
    private static void confirmer(ServerPlayer j) {
        try {
            for (Field f : ServerGamePacketListenerImpl.class.getDeclaredFields()) {
                if (f.getType() == Vec3.class) {
                    f.setAccessible(true);
                    f.set(j.connection, null);
                }
            }
        } catch (ReflectiveOperationException | RuntimeException ex) {
            HeralizBanc.LOG.warn("[banc] CIBLE : téléportation pas confirmée", ex);
        }
        j.connection.resetPosition();
    }

    /** Début du tick du serveur : le paquet de position de la cible arrive (parfois un tick plus tard, puis deux d'un coup). */
    static void avant(TickEvent.ServerTickEvent e) {
        if (e.phase != TickEvent.Phase.START || pilote == null || pilote.etat != Pilote.Etat.CIBLE) return;
        ServerPlayer j = pilote.joueur;
        if (j == null || !j.isAlive() || j.hasDisconnected() || j.serverLevel() != niveau) return;
        j.setHealth(j.getMaxHealth());
        j.setSprinting(vitesse > 0.25);
        j.setShiftKeyDown(accroupi);
        if (retard) {
            retard = false;
            paquet(j);
        } else if (gigue > 0 && R.nextInt(100) < gigue) {
            retard = true;
            return;
        }
        paquet(j);
    }

    private static void paquet(ServerPlayer j) {
        avance += sens * vitesse;
        if (avance >= longueur || avance <= 0) {
            avance = Math.max(0, Math.min(longueur, avance));
            sens = -sens;
        }
        if (saut) {
            // saut d'un joueur : 0,42 bloc par tick au départ, puis la gravité de Minecraft
            if (hauteur <= 0) vy = 0.42;
            hauteur = Math.max(0, hauteur + vy);
            vy = (vy - 0.08) * 0.98;
        }
        j.connection.handleMovePlayer(new ServerboundMovePlayerPacket.PosRot(x0 + avance, y0 + hauteur, z0, lacet(), 0f, hauteur <= 0));
    }

    /** Tick de sa connexion, comme {@code ServerGamePacketListenerImpl.tick} : son tick, puis retour à la place du paquet. */
    static void tick(ServerPlayer j) {
        j.connection.resetPosition();
        double x = j.getX(), y = j.getY(), z = j.getZ();
        j.doTick();
        if (j.isAlive() && !j.hasDisconnected()) j.absMoveTo(x, y, z, j.getYRot(), j.getXRot());
    }
}
