package fr.heraliz.recolte.arbres;

import fr.heraliz.decors.bloc.Arbre;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.state.BlockState;

import java.util.Set;

/**
 * Les vrais arbres de la carte (24/12, nouvelle île ; demande du propriétaire : « qu'on puisse vraiment tous les miner ») : les
 * blocs {@code heraliz_decors:arbre_*} de HeraliZ Décors ({@link Arbre}). Ici, ce que le joueur et le serveur doivent voir de la
 * même façon : ce qui se coupe, la portée d'un coup, le rythme de la chute. Aucune entité, aucune donnée de bloc : le serveur ne
 * garde que les arbres touchés ({@code fr.heraliz.recolte.serveur.arbres.Foret}).
 */
public final class Troncs {
    /** Portée d'un coup chez le joueur (blocs), celle de Minecraft pour une entité ; le serveur juge avec la sienne. */
    public static final double PORTEE = 3.0;
    /** Ticks entre l'impact au sol et le départ du tronc couché (les dernières bûches). */
    public static final int EFFACEMENT = 40;

    private Troncs() {
    }

    /**
     * Espèces en bois qui ne s'abattent jamais : les pièces du figuier géant de Vertigny, empilées (couper le pied laisserait la couronne en
     * l'air), et les troncs couchés.
     */
    private static final Set<String> BOIS_DE_DECOR = Set.of("geant", "tronc_couche");

    /**
     * Une case de tronc que la hache frappe : celle d'un arbre qui s'abat, ou du bois de décor (le serveur répond qu'il ne se coupe pas).
     * Le reste de ce qui est dessiné comme un arbre (buissons, roseaux, rochers...) n'est pas du bois : la hache n'y fait rien.
     */
    public static boolean coupable(BlockState s) {
        return s.getBlock() instanceof Arbre a && a.numero(s) < a.forme().troncs() && (abattable(a) || BOIS_DE_DECOR.contains(a.forme().espece()));
    }

    /** Seule une forme qui laisse une souche s'abat ; tout le reste est du décor. */
    public static boolean abattable(Arbre a) {
        return a.souche() != null;
    }

    /**
     * Cet arbre bascule quand on l'abat. Sinon, il s'enfonce et s'efface sur place : une souche haute (4 blocs au plus), ou un tronc mort
     * dont la tête est déjà par terre, devant son pied.
     */
    public static boolean bascule(Arbre a) {
        if (a.forme().hauteur() <= 4) {
            return false;
        }
        for (int k = 0; k < a.nombre(); k++) {
            BlockPos p = a.place(BlockPos.ZERO, Direction.NORTH, k);
            if (p.getY() <= 0 && Math.max(Math.abs(p.getX()), Math.abs(p.getZ())) >= 3) {
                return false;
            }
        }
        return true;
    }

    /**
     * Ticks entre le dernier coup et l'impact au sol de cet arbre : 2,4 s pour 12 blocs, comme les arbres à abattre d'avant ; un petit
     * tombe plus vite, un géant plus lentement (racine de la hauteur, comme une vraie chute).
     */
    public static int impact(Arbre a) {
        return bascule(a) ? Mth.clamp((int) Math.round(48.0 * Math.sqrt(a.forme().hauteur() / 12.0)), 30, 66) : 8;
    }

    /** Ticks entre le dernier coup et la fin : tronc effacé, dernières bûches données. */
    public static int fin(Arbre a) {
        return impact(a) + EFFACEMENT;
    }
}
