package fr.heraliz.tactique.serveur;

import fr.heraliz.tactique.pont.Partie;
import net.minecraftforge.eventbus.api.IEventBus;

/**
 * Partie serveur du mod porteur : les règles de « s'allonger » (AllongeServeur), les vitres cassées par les balles,
 * qui repoussent (VitresServeur, diagnostic du staff {@code /vitres pourquoi} : CommandeVitres), les tirs silencieux
 * entendus de loin (SonLointainServeur), les coups des couteaux TaCZ (CouteauxServeur) et les dégâts des armes TaCZ
 * contre les joueurs (DegatsArmes, config heraliz_tactique/armes.json), le tir automatique par défaut (TirAutoServeur), plus de deuxième main
 * (SansMainGauche), la jambe cassée sans perte des coups (JambeCasseeServeur), les balles de TaCZ qui volent jusqu'au
 * bout sans jamais rester figées (BallesEnVol), les brûlures qui ont un auteur (Brulures).
 */
public final class ServeurTactique implements Partie {
   @Override
   public void init(IEventBus busMod) {
      AllongeServeur.brancher();
      VitresServeur.brancher();
      SonLointainServeur.brancher();
      CouteauxServeur.brancher();
      DegatsArmes.brancher();
      ObjetsAVieServeur.brancher();
      fr.heraliz.tactique.armurier.ArmurierServeur.brancher();
      TirAutoServeur.brancher();
      DechargerServeur.brancher();
      SansMainGauche.brancher();
      // anciens soins d'ArkaniaZ (pansement de terrain, bandages, chiffons) : remplacés par le Bandage (25/10)
      AnciensSoins.brancher();
      // jambe cassée de geckolib222 : plus de Faiblesse II cachée qui empêchait de frapper (28/10)
      JambeCasseeServeur.brancher();
      // balles de TaCZ : toujours actives pour Spigot, retirées dès qu'elles ne tournent plus (01/11)
      BallesEnVol.brancher();
      HistoriqueCorpsServeur.brancher();
      // horloge des tirs refaite après le /login : le premier tir de chaque connexion était refusé (23/12)
      fr.heraliz.tactique.tir.HorlogeTirs.brancher();
      // portée des armes de corps à corps vérifiée à chaque coup porté, couteaux et batte à 2 blocs (04/11)
      PorteeMeleeServeur.brancher();
      // feu du molotov au nom de son lanceur, balles incendiaires (3 s de feu, un tic par balle) : audit du 15/11
      Brulures.brancher();
   }
}
