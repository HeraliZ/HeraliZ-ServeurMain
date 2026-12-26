package fr.heraliz.evenements.soldats;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/** Un groupe de soldats d'événement (créé par {@link Escouades#creer}). Fil du serveur. */
public interface Escouade {
    String evenement();

    /** Encore debout, ceux dont le tronçon n'est pas chargé et ceux assis dans un véhicule compris. */
    int vivants();

    /** Tous ceux créés, renforts compris. */
    int total();

    boolean enCombat();

    /** Vague suivante, mêmes ordres. */
    void renfort(List<Poste> postes);

    /** Ce joueur devient une cible, comme s'il avait tiré sur l'un d'eux. */
    void alerter(ServerPlayer joueur);

    /** Retour au calme tout de suite : chacun revient à son poste. */
    void oublier();

    /** Places à l'abri connues, en plus de celles qu'ils trouvent seuls. */
    void couverts(List<Vec3> points);

    Set<UUID> cibles();

    /** Dégâts faits aux soldats par chaque joueur (partage des points). */
    Map<UUID, Double> degats();

    /** Fin sans récompense ; faux : les corps restent fouillables jusqu'à leur heure. */
    void retirer(boolean corpsAussi);
}
