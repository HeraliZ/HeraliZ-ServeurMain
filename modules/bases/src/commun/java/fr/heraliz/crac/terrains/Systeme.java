package fr.heraliz.crac.terrains;

import fr.heraliz.crac.bases.BasesReglages;

/**
 * Quel système de bases tourne (01/01) : {@code RUST} (pièces de construction, armoire à outils, C4) ou {@code TERRAINS}
 * (terrains fixes, la même base pour tous, améliorée avec des hérals). Réglage {@code [bases] systeme} de
 * {@code crac-bases.toml}, lu une seule fois au démarrage du serveur : le changer demande un redémarrage.
 */
public enum Systeme {
    RUST, TERRAINS;

    private static volatile Systeme actuel = RUST;

    /** Lu aussi par réflexion par HeraliZ Noyau (SystemeBases : clé « si » des marchands, du loot et des recettes) : ne jamais renommer. Le système des terrains tourne (toujours faux chez un joueur relié à un serveur : il n'en décide rien). */
    public static boolean terrains() {
        return actuel == TERRAINS;
    }

    /** Démarrage du serveur : le réglage est lu, il ne bouge plus jusqu'à l'arrêt. */
    public static void lire() {
        actuel = BasesReglages.SPEC.isLoaded() ? BasesReglages.SYSTEME.get() : RUST;
    }

    /** Arrêt du serveur (retour à RUST), et essais automatiques. */
    public static void fixer(Systeme s) {
        actuel = s;
    }
}
