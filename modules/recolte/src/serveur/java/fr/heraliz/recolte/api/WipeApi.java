package fr.heraliz.recolte.api;

import fr.heraliz.recolte.serveur.Apparition;
import fr.heraliz.recolte.serveur.arbres.ArbresServeur;
import net.minecraft.server.MinecraftServer;

/**
 * Pour HeraliZ Quêtes ({@code /wipe tout} et {@code /wipe reouverture}), appelée PAR RÉFLEXION : ne jamais renommer cette classe ni
 * changer cette signature. Côté serveur seulement. À appeler APRÈS l'effacement des bases (un arbre ne revient pas sous une base).
 */
public final class WipeApi {
    private WipeApi() {
    }

    /**
     * Tous les arbres abattus de la carte reviennent, à leur place exacte : ceux des coins de carte chargés dans les secondes qui
     * suivent, les autres au chargement de leur coin de carte. Rend leur nombre.
     */
    public static int toutRetablir(MinecraftServer serveur) {
        return ArbresServeur.toutRetablir(Apparition.monde(serveur));
    }
}
