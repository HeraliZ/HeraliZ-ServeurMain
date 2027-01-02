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
}
