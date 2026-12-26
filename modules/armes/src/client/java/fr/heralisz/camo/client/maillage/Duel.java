package fr.heralisz.camo.client.maillage;

import com.mojang.logging.LogUtils;
import fr.heralisz.tactical.config.ServerConfig.DessinArmes;
import org.lwjgl.opengl.GL11;
import org.slf4j.Logger;

import java.util.Arrays;
import java.util.Locale;

/**
 * Qui place les sommets des armes gardées ({@link Maillages}) : le processeur, la carte graphique, ou le plus rapide des deux
 * sur cette machine. Dans ce dernier cas (AUTO), au premier modèle d'au moins 3 000 sommets, les deux (même image) le font à
 * tour de rôle et sont chronométrés ; après 120 mesures de chacun, la médiane choisit pour le reste de la partie. Fil de
 * rendu seulement.
 */
final class Duel {
   private static final Logger LOG = LogUtils.getLogger();
   private static final int CHAUFFE = 60, MESURES = 120, SOMMETS_MIN = 3000;

   private static DessinArmes choix = DessinArmes.MAILLAGE;
   /** Vainqueur du chronométrage : 0 pas encore, 1 la carte, -1 le processeur. */
   private static int vainqueur;
   private static final float[] CARTE = new float[MESURES], PROCESSEUR = new float[MESURES];
   private static int nbCarte, nbProcesseur, tours;
   /** Mesure en cours : 0 aucune, 1 la carte, -1 le processeur. */
   private static int mesure;
   private static long depart;
   private static int sommets;
   private static float medianeCarte, medianeProcesseur;

   private Duel() {
   }

   static void imposer(DessinArmes c) {
      if (c == choix) return;
      choix = c;
      mesure = 0;
   }

   static DessinArmes choix() {
      return choix;
   }

   /** Vrai si la carte graphique place les sommets en ce moment (chronométrage fini). */
   static boolean parLaCarte() {
      return choix == DessinArmes.CARTE || choix == DessinArmes.AUTO && vainqueur > 0;
   }

   /** Vrai si la carte graphique peut servir : le modèle doit y être rangé. */
   static boolean carteUtile() {
      return choix == DessinArmes.CARTE || choix == DessinArmes.AUTO && vainqueur >= 0;
   }

   /** Vrai si la carte graphique place les sommets de ce modèle cette fois-ci (rangé dans la carte ; à tour de rôle pendant le chronométrage). */
   static boolean carte(Maillage m) {
      if (choix == DessinArmes.CARTE || vainqueur != 0 || m.nbSommets < SOMMETS_MIN) return parLaCarte();
      mesure = (++tours & 1) == 0 ? 1 : -1;
      sommets = m.nbSommets;
      depart = System.nanoTime();
      return mesure > 0;
   }

   /** Dessin terminé. */
   static void fin() {
      if (mesure == 0) return;
      boolean carte = mesure > 0;
      float us = (System.nanoTime() - depart) / (float) sommets;   // µs pour 1 000 sommets
      mesure = 0;
      int n = carte ? nbCarte : nbProcesseur;
      if (tours <= CHAUFFE || n >= MESURES) return;
      (carte ? CARTE : PROCESSEUR)[n] = us;
      if (carte) nbCarte++;
      else nbProcesseur++;
      if (nbCarte < MESURES || nbProcesseur < MESURES) return;
      medianeCarte = mediane(CARTE);
      medianeProcesseur = mediane(PROCESSEUR);
      vainqueur = medianeCarte <= medianeProcesseur ? 1 : -1;
      LOG.info("[Armes] {} : pour 1 000 sommets d'arme, {} µs par la carte graphique, {} µs par le processeur ; {} les place", GL11.glGetString(GL11.GL_RENDERER),
         ecrire(medianeCarte), ecrire(medianeProcesseur), vainqueur > 0 ? "la carte graphique" : "le processeur");
   }

   private static float mediane(float[] t) {
      float[] c = t.clone();
      Arrays.sort(c);
      return c[c.length / 2];
   }

   static String ecrire(float us) {
      return String.format(Locale.ROOT, "%.1f", us);
   }

   /** Médianes du chronométrage : carte graphique, processeur (µs pour 1 000 sommets ; 0 : pas mesuré). */
   static float[] medianes() {
      return new float[] {medianeCarte, medianeProcesseur};
   }
}
