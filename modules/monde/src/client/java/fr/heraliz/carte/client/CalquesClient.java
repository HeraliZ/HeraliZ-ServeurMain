package fr.heraliz.carte.client;

import fr.heraliz.carte.CarteNet;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientPacketListener;

import javax.annotation.Nullable;
import java.util.List;
import java.util.concurrent.CompletableFuture;

/**
 * Calques de la carte reçus du serveur (24/12) : zones où l'on ne construit pas et zones d'extraction possibles. Demandés à l'ouverture de la carte avec la
 * version déjà reçue : le serveur ne répond que si quelque chose a changé. Carte fermée, seul le message compressé reste (une vingtaine de ko) ; le masque
 * est déplié à l'ouverture, sur un fil à part, et jeté à la fermeture.
 */
final class CalquesClient {
    /** Cases du masque (0 libre, 1 trait fin, 2 grand lieu), rangées par lignes depuis le coin nord-ouest, et leur tracé. */
    record Construction(int x0, int z0, int pas, int largeur, int hauteur, byte[] cases, Interdits.Trace trace) {
        /** Le bloc (x, z) est dans une ville ou un grand lieu interdit. */
        boolean grandLieu(int x, int z) {
            int i = Math.floorDiv(x - x0, pas), j = Math.floorDiv(z - z0, pas);
            return i >= 0 && j >= 0 && i < largeur && j < hauteur && cases[j * largeur + i] == 2;
        }
    }

    @Nullable
    private static CarteNet.CalquesS2C recu;
    @Nullable
    private static Construction construction;
    private static boolean ouverte;

    private CalquesClient() {
    }

    /** La carte s'ouvre : ce qu'on a déjà est déplié, et le serveur dit s'il y a du neuf. */
    static void ouvrir() {
        ouverte = true;
        deplier();
        ClientPacketListener c = Minecraft.getInstance().getConnection();
        if (c != null && CarteNet.CANAL.isRemotePresent(c.getConnection())) CarteNet.CANAL.sendToServer(new CarteNet.CalquesC2S(recu == null ? 0L : recu.version()));
    }

    static void fermer() {
        ouverte = false;
        construction = null;
        Interdits.fermer();
    }

    static void recevoir(CarteNet.CalquesS2C m) {
        recu = m;
        construction = null;
        if (ouverte) deplier();
    }

    private static void deplier() {
        CarteNet.CalquesS2C m = recu;
        if (m == null || m.donnees().length == 0 || construction != null) return;
        CompletableFuture.supplyAsync(() -> {
            byte[] c = m.cases();
            return c.length == 0 ? null : new Construction(m.x0(), m.z0(), m.pas(), m.largeur(), m.hauteur(), c, Interdits.tracer(c, m.largeur(), m.hauteur()));
        }, Util.backgroundExecutor()).thenAcceptAsync(c -> {
            if (ouverte && recu == m) construction = c;
        }, Minecraft.getInstance());
    }

    /** Null : pas encore dépliées, ou le serveur n'en a pas. */
    @Nullable
    static Construction construction() {
        return construction;
    }

    /** Toutes les zones d'extraction possibles, ouvertes ou non. */
    static List<CarteNet.Point> extractions() {
        return recu == null ? List.of() : recu.extractions();
    }

    /** Terrains de clan (02/01) : x, z, état (0 libre, 1 à son clan, 2 pris) à la suite, puis leur côté ; vide sans eux. */
    static int[] terrains() {
        return recu == null ? RIEN : recu.terrains();
    }

    private static final int[] RIEN = {};

    /** Vide tant que le serveur cache les bunkers. */
    static List<CarteNet.Point> bunkers() {
        return recu == null ? List.of() : recu.bunkers();
    }

    static void vider() {
        fermer();
        recu = null;
    }
}
