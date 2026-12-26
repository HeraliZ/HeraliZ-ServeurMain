package fr.heralisz.camo.client.maillage;

import com.mojang.logging.LogUtils;
import net.minecraftforge.fml.loading.FMLPaths;
import org.slf4j.Logger;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Filet pour un pilote graphique qui planterait avec les armes gardées dans la carte ({@link EnvoiCarte}) : une marque est posée
 * dans le dossier config avant le premier dessin, et retirée après {@value #DESSINS} dessins réussis ou à la fermeture normale
 * du jeu. Si elle est encore là au lancement suivant, c'est que le jeu s'est arrêté net pendant l'essai : TaCZ dessine les armes,
 * jusqu'à ce que le joueur redemande ({@code /dessinarmes carte}). Fil de rendu seulement.
 */
final class Filet {
   private static final Logger LOG = LogUtils.getLogger();
   private static final int DESSINS = 3000;
   private static final Path MARQUE = FMLPaths.CONFIGDIR.get().resolve("heraliz_dessin_armes.essai");
   /** 0 : pas encore regardé, 1 : marque posée, 2 : essai réussi, -1 : le jeu s'est arrêté net pendant un essai. */
   private static int etat;
   private static int dessins;

   private Filet() {
   }

   /** Vrai si un essai précédent a arrêté le jeu net ; sinon pose la marque de celui-ci. */
   static boolean tombe() {
      if (etat == 0) {
         if (Files.exists(MARQUE)) {
            etat = -1;
            LOG.warn("[Armes] le jeu s'est arrêté net au dernier essai du dessin par la carte graphique : TaCZ dessine les armes (/dessinarmes carte pour réessayer)");
         } else {
            etat = 1;
            try {
               Files.createFile(MARQUE);
               Runtime.getRuntime().addShutdownHook(new Thread(Filet::retirer, "HeraliZ-armes-filet"));
            } catch (IOException | IllegalStateException e) {
               LOG.debug("[Armes] marque d'essai pas posée : {}", e.toString());
            }
         }
      }
      return etat < 0;
   }

   /** Un dessin de plus sans plantage. */
   static void dessin() {
      if (etat == 1 && ++dessins >= DESSINS) {
         etat = 2;
         retirer();
      }
   }

   static void oublier() {
      retirer();
      etat = 0;
      dessins = 0;
   }

   private static void retirer() {
      try {
         Files.deleteIfExists(MARQUE);
      } catch (IOException e) {
         LOG.debug("[Armes] marque d'essai pas retirée : {}", e.toString());
      }
   }
}
