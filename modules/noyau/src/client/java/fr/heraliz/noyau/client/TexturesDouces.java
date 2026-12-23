package fr.heraliz.noyau.client;

import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;

import java.util.HashMap;
import java.util.Map;

/**
 * Grandes textures lues sans figer l'image (23/12). Au premier dessin, Minecraft ouvre et décode l'image SUR le fil
 * d'affichage : 9 à 31 ms pour une tenue de 1024 points, plus sur un petit PC, souvent au premier contact avec un autre
 * joueur. Ici, la lecture et le décodage partent en arrière-plan ({@code TextureManager.preload}, comme le fond du menu) ;
 * il ne reste sur le fil d'affichage que l'envoi à la carte graphique.
 */
public final class TexturesDouces {
    /** Par texture demandée : vrai quand elle est à la carte graphique (ne revient jamais à faux : au rechargement des ressources, l'ancienne reste jusqu'à la nouvelle). */
    private static final Map<ResourceLocation, Boolean> ETATS = new HashMap<>();

    private TexturesDouces() {
    }

    /**
     * Vrai si on peut dessiner avec cette texture. La première fois, sa lecture part en arrière-plan : l'appelant ne dessine
     * rien les quelques images qu'elle dure. Fil d'affichage seulement.
     */
    public static boolean prete(ResourceLocation texture) {
        Boolean etat = ETATS.get(texture);
        if (etat == null) {
            ETATS.put(texture, Boolean.FALSE);
            // fini sur le fil d'affichage, après l'envoi à la carte graphique ; tout de suite si la texture y est déjà
            Minecraft.getInstance().getTextureManager().preload(texture, Util.backgroundExecutor())
                    .whenComplete((rien, erreur) -> ETATS.put(texture, Boolean.TRUE));
            etat = ETATS.get(texture);
        }
        return etat;
    }
}
