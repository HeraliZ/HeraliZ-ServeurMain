package fr.heraliz.evenements.serveur;

/** Mémoire des événements ({@link Etat}) pour les événements rangés dans leur propre paquet (cargo). */
public final class EtatApi {
    private EtatApi() {
    }

    /** Le coffre {@code id} existe : rapporte-t-il des points, et où. */
    public static void ouvrir(String id, boolean points, String secteur) {
        Etat.ouvrir(id, points, secteur);
    }

    public static void fermer(String id) {
        Etat.fermer(id);
    }

    /** Note « récompensé » sur le disque AVANT de donner quoi que ce soit ; faux s'il l'était déjà. */
    public static boolean recompenser(String id) {
        return Etat.recompenser(id);
    }
}
