package fr.heralisz.utils.inspecter;

import fr.heralisz.utils.HeraliszUtils;
import java.lang.reflect.Method;
import java.util.UUID;
import net.minecraft.server.MinecraftServer;

/**
 * Base CRac d'un joueur (CRac, par réflexion : {@code fr.heraliz.crac.api.BaseCracApi.base}). Publique depuis le 04/11 :
 * aussi lue par la carte du monde (repère de la base du clan, {@code fr.heraliz.carte.serveur.BaseCarte}).
 */
public final class BaseCrac {
    private static Method base, terrains;
    private static boolean cherche;

    private BaseCrac() {
    }

    /** Terrains de clan de la carte (02/01) : x, z, état (0 libre, 1 à son clan, 2 pris) à la suite, puis leur côté en blocs ; vide sans eux. */
    public static int[] terrains(MinecraftServer srv, UUID joueur) {
        chercher();
        try {
            return terrains != null && terrains.invoke(null, srv, joueur) instanceof int[] l ? l : new int[0];
        } catch (Throwable t) {
            HeraliszUtils.LOG.warn("[carte] terrains de clan illisibles : {}", t.toString());
            return new int[0];
        }
    }

    private static void chercher() {
        if (!cherche) {
            cherche = true;
            try {
                base = Class.forName("fr.heraliz.crac.api.BaseCracApi").getMethod("base", MinecraftServer.class, UUID.class);
                terrains = Class.forName("fr.heraliz.crac.api.BaseCracApi").getMethod("terrains", MinecraftServer.class, UUID.class);
            } catch (Throwable t) {
                HeraliszUtils.LOG.warn("[inspecter] CRac 1.8.1 ou plus récent absent : pas de vue des bases ({})", t.toString());
            }
        }
    }

    /** {monde, bloc de revendication, rayon, rayon en hauteur, nom du groupe}, ou null (sans base, ou sans CRac). */
    public static Object[] base(MinecraftServer srv, UUID joueur) {
        chercher();
        if (base == null) {
            return null;
        }
        try {
            return base.invoke(null, srv, joueur) instanceof Object[] o && o.length >= 4 ? o : null;
        } catch (Throwable t) {
            HeraliszUtils.LOG.warn("[inspecter] base illisible : {}", t.toString());
            return null;
        }
    }
}
