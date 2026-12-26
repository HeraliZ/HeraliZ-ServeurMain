package fr.heralisz.bunker.serveur.salle;

import com.mojang.logging.LogUtils;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import org.slf4j.Logger;

import javax.annotation.Nullable;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;

/**
 * Pont vers HeraliZ Loot (dépendance facultative, appel par réflexion : CLAUDE.md §5) : API
 * {@code fr.heraliz.loot.SallesLoot} de la partie serveur de Loot. Sans Loot (ou sans sa partie serveur), les salles
 * gardent la porte tenue ouverte, mais leur loot n'est pas géré (résultat -1 / null).
 */
final class LootSalles {
   private static final Logger LOG = LogUtils.getLogger();
   private static final String API = "fr.heraliz.loot.SallesLoot";
   private static boolean charge;
   @Nullable
   private static Method declarer, retirer, recharger, etat;
   /** Déclaration avec la couleur à part (Loot du 02/11) ; null avec un Loot plus ancien (couleur lue dans le libellé). */
   @Nullable
   private static Method declarerCouleur;
   /** Remplissage d'un bunker (Loot du 26/12) ; null avec un Loot plus ancien : butin ordinaire. */
   @Nullable
   private static Method remplirLieu, etatLieu;

   private LootSalles() {}

   private static synchronized void charger() {
      if (charge) return;
      charge = true;
      try {
         Class<?> c = Class.forName(API);
         declarer = c.getMethod("declarer", ServerLevel.class, String.class, String.class, BlockPos.class, BlockPos.class);
         try {
            declarerCouleur = c.getMethod("declarer", ServerLevel.class, String.class, String.class, String.class, BlockPos.class, BlockPos.class);
         } catch (NoSuchMethodException ancien) {
            declarerCouleur = null;
         }
         try {
            remplirLieu = c.getMethod("remplirLieu", ServerLevel.class, String.class, BlockPos.class, int.class, int.class, int.class);
            etatLieu = c.getMethod("etatLieu", ServerLevel.class, String.class, BlockPos.class, int.class);
         } catch (NoSuchMethodException ancien) {
            remplirLieu = etatLieu = null;
         }
         retirer = c.getMethod("retirer", ServerLevel.class, String.class);
         recharger = c.getMethod("recharger", ServerLevel.class, String.class);
         etat = c.getMethod("etat", ServerLevel.class, String.class);
         LOG.info("[salles] HeraliZ Loot trouvé : loot des salles à carte géré");
      } catch (ClassNotFoundException ex) {
         LOG.info("[salles] HeraliZ Loot absent : le loot des salles à carte n'est pas géré");
      } catch (ReflectiveOperationException | LinkageError ex) {
         LOG.warn("[salles] API des salles de HeraliZ Loot illisible ({}) : loot des salles non géré", API, ex);
         declarer = retirer = recharger = etat = declarerCouleur = remplirLieu = etatLieu = null;
      }
   }

   static boolean present() {
      charger();
      return declarer != null;
   }

   @Nullable
   private static Object appeler(@Nullable Method m, Object... args) {
      if (!present() || m == null) return null;
      try {
         return m.invoke(null, args);
      } catch (InvocationTargetException ex) {
         LOG.error("[salles] HeraliZ Loot : {} a échoué", m.getName(), ex.getCause());
      } catch (ReflectiveOperationException | RuntimeException ex) {
         LOG.error("[salles] HeraliZ Loot : {} impossible", m.getName(), ex);
      }
      return null;
   }

   /** Couleur de la salle pour Loot (points de saison, quêtes du jour) : « verte », « bleue » ou « rouge ». */
   private static String couleur(SallesMonde.Salle s) {
      return switch (s.niveau) {
         case GREEN -> "verte";
         case BLUE -> "bleue";
         case RED, BUNKER_BOIS, BUNKER_PIC -> "rouge";   // cartes des bunkers : jamais de salle à carte
      };
   }

   /** Nom de la zone de loot de la salle, vu par le staff dans /heralizloot zones (texte libre : la couleur part à part). */
   private static String libelle(SallesMonde.Salle s) {
      return "Salle à carte « " + s.nom + " » (" + couleur(s) + ")";
   }

   /**
    * Déclare la salle à Loot (ses conteneurs quittent la rotation habituelle). -> conteneurs, -1 sans Loot. 02/11 (audit
    * mods-2 §18) : la couleur est donnée à part, Loot ne la devine plus dans le libellé.
    */
   static int declarer(ServerLevel l, SallesMonde.Salle s) {
      if (!present()) return -1;                                   // 24/12 : lit l'API d'abord ; sinon la première salle créée après un démarrage reste sans loot géré
      Object r = declarerCouleur != null ? appeler(declarerCouleur, l, s.nom, libelle(s), couleur(s), s.min, s.max)
            : appeler(declarer, l, s.nom, libelle(s), s.min, s.max);
      return r instanceof Integer n ? n : -1;
   }

   static boolean retirer(ServerLevel l, String nom) {
      return appeler(retirer, l, nom) instanceof Boolean b && b;
   }

   /** Remplit à neuf les conteneurs de la salle. -> conteneurs remplis, -1 sans Loot (ou salle inconnue de Loot). */
   static int recharger(ServerLevel l, String nom) {
      return appeler(recharger, l, nom) instanceof Integer n ? n : -1;
   }

   /**
    * Remplit une fois le bunker dont la porte vient de s'ouvrir : zones « bunker_… » de l'île les plus proches, à 120 blocs
    * au plus de la porte. -> conteneurs remplis en plus, 0 : déjà fait il y a peu, -1 : pas de bunker ici ou pas de Loot.
    */
   static int remplirBunker(ServerLevel l, BlockPos porte, int delaiMinutes, int ouverteMinutes) {
      return appeler(remplirLieu, l, "bunker_", porte, 120, delaiMinutes, ouverteMinutes) instanceof Integer n ? n : -1;
   }

   /** État du bunker de cette porte ({@code SallesLoot.etatLieu}) ; null : pas de bunker ici, ou Loot absent ou plus ancien. */
   @Nullable
   static int[] etatBunker(ServerLevel l, BlockPos porte) {
      return appeler(etatLieu, l, "bunker_", porte, 120) instanceof int[] e && e.length >= 11 ? e : null;
   }

   /** {conteneurs, remplis, remplis déjà ouverts}, null sans Loot ou salle inconnue de Loot. */
   @Nullable
   static int[] etat(ServerLevel l, String nom) {
      return appeler(etat, l, nom) instanceof int[] e ? e : null;
   }

   /** Premier passage après le démarrage : Loot connaît-il la salle (et sa boîte) ? Sinon elle lui est déclarée et
    *  remplie (Loot ajouté après coup, données de Loot remises à zéro). */
   static void verifier(ServerLevel l, SallesMonde.Salle s) {
      if (!present()) return;
      boolean connue = etat(l, s.nom) != null;
      declarer(l, s);                                              // même boîte : rien ne change
      if (!connue) recharger(l, s.nom);
   }
}
