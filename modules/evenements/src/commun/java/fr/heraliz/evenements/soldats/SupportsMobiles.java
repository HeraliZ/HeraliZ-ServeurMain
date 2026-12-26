package fr.heraliz.evenements.soldats;

import javax.annotation.Nullable;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** Les objets mobiles qui portent des soldats en ce moment, d'un côté et de l'autre (jeu en solo : deux listes à part). */
public final class SupportsMobiles {
    private SupportsMobiles() {
    }

    private static final Map<String, SupportMobile> SERVEUR = new ConcurrentHashMap<>(), CLIENT = new ConcurrentHashMap<>();

    public static void inscrire(boolean client, SupportMobile s) {
        (client ? CLIENT : SERVEUR).put(s.id(), s);
    }

    public static void retirer(boolean client, String id) {
        (client ? CLIENT : SERVEUR).remove(id);
    }

    @Nullable
    public static SupportMobile de(boolean client, String id) {
        return id == null || id.isEmpty() ? null : (client ? CLIENT : SERVEUR).get(id);
    }

    public static boolean aucun(boolean client) {
        return (client ? CLIENT : SERVEUR).isEmpty();
    }

    /** Déconnexion du joueur, arrêt du serveur. */
    public static void vider(boolean client) {
        (client ? CLIENT : SERVEUR).clear();
    }
}
