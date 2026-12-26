package fr.heraliz.evenements.soldats;

import net.minecraft.world.phys.Vec3;

/**
 * Objet mobile qui n'est pas fait de blocs et qui porte des soldats (navire, plate-forme roulante ; 26/12). La même classe
 * vit des deux côtés : sa place se calcule d'après l'heure du jeu, un soldat garde la sienne dans le repère de l'objet et
 * chacun la remet dans le monde avec la même heure. Il ne glisse donc pas et ne tremble pas, quel que soit le ping.
 * Inscrit de chaque côté dans {@link SupportsMobiles} à l'arrivée de l'objet, retiré à son départ.
 */
public interface SupportMobile {
    /** Court et unique (« cargo ») : envoyé aux joueurs avec chaque soldat. */
    String id();

    /** Repère de l'objet vers le monde ; {@code temps} : heure du jeu en ticks (chez le joueur : avec la fraction de l'image). */
    Vec3 versMonde(double x, double y, double z, double temps);

    Vec3 versLocal(double x, double y, double z, double temps);

    /** Cap de l'objet en degrés, comme {@code yRot} : 0 = le +z de son repère vers le sud. */
    float cap(double temps);

    /**
     * Hauteur du pont sous ce point (repère de l'objet) ; {@code y} : hauteur des pieds, le pont de CET étage est cherché de
     * 1,1 au-dessus à 1,1 au-dessous. NaN : le vide (un soldat n'y va jamais, recul compris).
     */
    double sol(double x, double y, double z);

    /** Un homme peut-il marcher tout droit de l'un à l'autre (repère de l'objet) ? */
    boolean passe(double x0, double y0, double z0, double x1, double y1, double z1);

    /** Regard ou balle (repère de l'objet) : fraction 0 à 1 du trajet où l'objet l'arrête, -1 si rien ne l'arrête. */
    double arret(double x0, double y0, double z0, double x1, double y1, double z1);
}
