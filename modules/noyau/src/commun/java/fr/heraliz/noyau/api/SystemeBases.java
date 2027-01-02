package fr.heraliz.noyau.api;

/**
 * Quel système de bases tourne (02/01), pour ce qui ne vaut que dans l'un des deux : clé « si » des marchands, du loot et des
 * recettes de la Table d'armurier. « terrains » : terrains de clan ; « rust » : pièces de construction et C4. Réglage
 * {@code [bases] systeme} de {@code crac-bases.toml}, lu par CRac au tout début de {@code ServerAboutToStartEvent} : avant, et
 * sans CRac, c'est « rust ». Côté serveur seulement.
 */
public final class SystemeBases {
    private SystemeBases() {
    }

    public static boolean terrains() {
        try {
            return (boolean) Class.forName("fr.heraliz.crac.terrains.Systeme").getMethod("terrains").invoke(null);
        } catch (ReflectiveOperationException | LinkageError e) {
            return false;
        }
    }

    /** Ce qui porte cette clé « si » existe-t-il ? Vide ou absente : toujours ; mot inconnu : jamais. */
    public static boolean permis(String si) {
        return si == null || si.isEmpty() || si.equals(terrains() ? "terrains" : "rust");
    }

    /** Comme {@link #terrains()}, mais juste aussi chez un joueur relié à un serveur ({@link EtatClient#terrains()}). */
    public static boolean estTerrains() {
        return EtatClient.terrains() || terrains();
    }

    /**
     * Clé d'un texte qui change avec le système de bases, des deux côtés : {@code <clé>_terrains} avec des terrains de clan
     * ({@link #estTerrains()}), sinon la clé telle quelle.
     */
    public static String cle(String cle) {
        return estTerrains() ? cle + "_terrains" : cle;
    }
}
