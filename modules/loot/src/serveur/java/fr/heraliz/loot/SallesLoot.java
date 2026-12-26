package fr.heraliz.loot;

import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;

/**
 * API des salles à carte d'accès, appelée par HeraliZ Bunker (côté serveur, par réflexion : ne jamais renommer cette
 * classe ni changer ces signatures, CLAUDE.md §5). Les conteneurs de loot posés dans la boîte d'une salle forment sa
 * zone « salles_carte/&lt;id&gt; » ({@link RotationLoot}) : elle ne se remplit jamais d'elle-même, seulement par
 * {@link #recharger}, que Bunker appelle quand la salle est vide depuis le délai de sa couleur. Tout est gardé avec le
 * monde (heraliz_loot_rotation.dat de la dimension).
 */
public final class SallesLoot {
    private SallesLoot() {}

    /**
     * Déclare (ou redessine) la salle id : boîte de min à max, blocs compris. Ses conteneurs quittent leur zone et restent
     * vides jusqu'à la prochaine recharge. Même boîte qu'avant : rien ne change. -> nombre de conteneurs de la salle.
     */
    public static int declarer(ServerLevel l, String id, String nom, BlockPos min, BlockPos max) {
        // Bunker d'avant le 02/11 : la couleur est lue dans le nom affiché, comme avant
        return RotationLoot.get(l).declarerSalle(l, id, nom, SaisonLoot.couleurDuLibelle(nom), min, max);
    }

    /**
     * Comme {@link #declarer(ServerLevel, String, String, BlockPos, BlockPos)}, avec la couleur de la salle donnée à part
     * (« verte », « bleue », « rouge » ; 02/11, audit mods-2 §18) : points de saison des salles et quêtes du jour « salle »
     * ne dépendent plus du texte du nom affiché.
     */
    public static int declarer(ServerLevel l, String id, String nom, String couleur, BlockPos min, BlockPos max) {
        return RotationLoot.get(l).declarerSalle(l, id, nom, SaisonLoot.couleur(couleur), min, max);
    }

    /** Retire la salle id : ses conteneurs retournent dans la rotation habituelle. -> faux si elle était inconnue. */
    public static boolean retirer(ServerLevel l, String id) {
        return RotationLoot.get(l).retirerSalle(l, id);
    }

    /** Remplit à neuf tous les conteneurs de la salle id. -> nombre de conteneurs remplis, -1 si la salle est inconnue. */
    public static int recharger(ServerLevel l, String id) {
        return RotationLoot.get(l).rechargerSalle(l, id);
    }

    /**
     * Remplit une fois, en entier, le lieu dont les zones commencent par {@code prefixe} (« bunker_ ») le plus près de
     * {@code pres} : appelé par Bunker quand la porte d'un bunker s'ouvre avec une carte (26/12). {@code delaiMinutes} :
     * temps minimal entre deux remplissages ; {@code gelMinutes} : rien n'y réapparaît pendant ce temps (porte ouverte).
     * -> conteneurs remplis en plus, 0 : déjà rempli il y a peu, -1 : aucun lieu à moins de {@code rayon} blocs.
     */
    public static int remplirLieu(ServerLevel l, String prefixe, BlockPos pres, int rayon, int delaiMinutes, int gelMinutes) {
        return RotationLoot.get(l).remplirLieu(l, prefixe, pres, rayon, 60_000L * delaiMinutes, 60_000L * gelMinutes);
    }

    /**
     * Lieu que {@link #remplirLieu} remplirait : {conteneurs, pleins, secondes depuis son dernier remplissage (-1 : jamais),
     * minX, minY, minZ, maxX, maxY, maxZ, milieuX, milieuZ} ; null : aucun à moins de {@code rayon} blocs.
     */
    @Nullable
    public static int[] etatLieu(ServerLevel l, String prefixe, BlockPos pres, int rayon) {
        return RotationLoot.get(l).etatLieu(l, prefixe, pres, rayon);
    }

    /** {conteneurs, conteneurs remplis, remplis déjà ouverts} de la salle id ; null si Loot ne la connaît pas. */
    @Nullable
    public static int[] etat(ServerLevel l, String id) {
        return RotationLoot.get(l).etatSalle(l, id);
    }
}
