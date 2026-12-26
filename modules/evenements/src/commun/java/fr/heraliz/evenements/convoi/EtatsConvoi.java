package fr.heraliz.evenements.convoi;

import javax.annotation.Nullable;
import java.util.Collection;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** Convois en cours, d'un côté et de l'autre (jeu en solo : deux listes à part). Presque toujours vide. */
public final class EtatsConvoi {
    private EtatsConvoi() {
    }

    private static final Map<Integer, EtatConvoi> SERVEUR = new ConcurrentHashMap<>(), CLIENT = new ConcurrentHashMap<>();

    @Nullable
    public static EtatConvoi de(boolean client, int id) {
        return (client ? CLIENT : SERVEUR).get(id);
    }

    public static void poser(boolean client, EtatConvoi e) {
        (client ? CLIENT : SERVEUR).put(e.id, e);
    }

    public static void retirer(boolean client, int id) {
        (client ? CLIENT : SERVEUR).remove(id);
    }

    public static Collection<EtatConvoi> tous(boolean client) {
        return (client ? CLIENT : SERVEUR).values();
    }

    public static void vider(boolean client) {
        (client ? CLIENT : SERVEUR).clear();
    }
}
