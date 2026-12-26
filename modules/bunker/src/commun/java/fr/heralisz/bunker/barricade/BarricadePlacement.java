package fr.heralisz.bunker.barricade;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Où et si une barricade peut être posée. Même calcul pour la pose (serveur, qui décide) et pour l'aperçu vert / rouge
 * affiché quand on la tient en main (client).
 * <p>Refusée si un rondin ou un pied entre dans un bloc, un prop, une entité ou une autre barricade. Jamais au spawn (23/12).
 * <p>Sol (24/12, demande du propriétaire : « qu'elle s'aligne bien sur la pente, et qu'elle se mette pas sur un bloc avec en
 * dessous, au niveau des pieds, un trou ») : le sol est relevé sous chaque segment et sous les deux jambes de force ; les
 * rondins suivent sa pente ({@link Result#pente}, {@link Result#travers}), les poteaux restent droits, et tout touche le sol.
 * Un trou ou une marche sous un pied : elle glisse d'elle-même jusqu'à un sol qui la porte (0,9 bloc au plus), sinon elle est
 * refusée. Sur un sol plat ou une dalle, rien ne change : pente nulle, même place.
 */
public final class BarricadePlacement {
   /**
    * Position au sol (centre de la barricade), orientation et validité.
    *
    * @param pente   montée du sol le long de la barricade (blocs par bloc, vers {@link #along}), 0 sur du plat
    * @param travers montée du sol vers l'arrière ({@link #back}), qui règle le pied des jambes de force
    * @param trou    refusée parce que le sol manque ou fait une marche sous elle
    */
   public record Result(Vec3 pos, float yaw, boolean valid, float pente, float travers, boolean trou) {
      Result(Vec3 pos, float yaw, boolean valid) {
         this(pos, yaw, valid, 0.0F, 0.0F, false);
      }
   }

   /** Pente la plus forte qu'elle suit (blocs par bloc : 29 degrés) ; au-delà, ses pieds ne toucheraient plus tous le sol. */
   private static final double PENTE_MAX = 0.55;
   /** Sol cherché à tant de blocs au-dessus et au-dessous du point visé. */
   private static final double PORTEE = 1.15;
   /**
    * Ce que le sol peut dépasser du pied des rondins (blocs) : une colline est un escalier de marches de 1/8 à 4/8 de bloc, la
    * barricade, elle, est droite. Un peu plus sur une forte pente. Jamais l'inverse : aucun pied en l'air.
    */
   private static final double ENFONCE = 0.45, ENFONCE_PENTE = 0.6;
   /** Pied des jambes de force, derrière le mur (blocs ; modèle : 7,5 px). */
   private static final double JAMBE = 7.5 / 16.0;
   /** Un pied dans le vide : de combien elle peut glisser pour trouver un sol qui la porte. */
   private static final double[] GLISSES = {0.15, -0.15, 0.3, -0.3, 0.45, -0.45, 0.6, -0.6, 0.75, -0.75, 0.9, -0.9};

   /** Le monde du spawn de HeraliZ Utils : protégé (ni dégâts, ni créatures), mais sans région WorldGuard. */
   private static final ResourceLocation SPAWN = new ResourceLocation("heralisz", "spawn");

   private BarricadePlacement() {
   }

   public static Result compute(Level level, Player player, BlockHitResult hit) {
      Result r = calculer(level, player, hit);
      // 23/12 (audit avant ouverture) : jamais au spawn, sauf en créatif (staff). Rien n'y empêchait un joueur de murer un
      // PNJ ou une porte avec des barricades (150 points de vie, sans limite de nombre, jamais retirées)
      if (r.valid() && !player.getAbilities().instabuild && level.dimension().location().equals(SPAWN)) {
         return new Result(r.pos(), r.yaw(), false, r.pente(), r.travers(), false);
      }
      return r;
   }

   private static Result calculer(Level level, Player player, BlockHitResult hit) {
      float yaw = player.getYRot() + 180.0F;
      BlockPos pos = hit.getBlockPos();
      double y;
      // posée à fleur du dessus de ce qu'il y a dessous (forme de collision) : sur un bloc plein à y + 1, sur une demi-dalle
      // (routes) à y + 0,5, sans vide entre la dalle et la barricade (14/10)
      double ici = dessus(level, pos);
      if (level.getBlockState(pos).canBeReplaced() && ici < 0.0) {
         // herbe, fleur... : on pose au sol, sur le bloc en dessous
         BlockPos sous = pos.below();
         double haut = dessus(level, sous);
         if (haut < 0.0) {
            return new Result(new Vec3(hit.getLocation().x, pos.getY(), hit.getLocation().z), yaw, false);
         }
         y = sous.getY() + haut;
      } else if (ici >= 0.0 && (hit.getDirection() == Direction.UP
            // le bord d'une couche de sol (1/8 de bloc) : sur une colline, on en vise un sans le vouloir une fois sur deux
            || hit.getDirection() != Direction.DOWN && pos.getY() + ici - hit.getLocation().y <= 0.3)) {
         y = pos.getY() + ici;
      } else {
         return new Result(hit.getLocation(), yaw, false);
      }
      double x = hit.getLocation().x, z = hit.getLocation().z;
      Result r = asseoir(level, x, y, z, yaw);
      if (r.trou()) {
         Vec3 along = along(yaw), back = back(yaw);
         for (Vec3 vers : new Vec3[] {along, back}) {
            for (double g : GLISSES) {
               Result s = asseoir(level, x + vers.x * g, y, z + vers.z * g, yaw);
               if (s.valid()) {
                  return s;
               }
            }
         }
      }
      return r;
   }

   /** La barricade centrée en (x, z), assise sur le sol qui est vers la hauteur {@code y}. */
   private static Result asseoir(Level level, double x, double y, double z, float yaw) {
      Vec3 along = along(yaw), back = back(yaw);
      int n = BarricadeEntity.LOGS;
      // un point par segment du mur, puis les deux jambes : décalage le long, décalage vers l'arrière, sol
      double[] a = new double[n + 2], b = new double[n + 2], sol = new double[n + 2];
      double min = Double.MAX_VALUE, max = -Double.MAX_VALUE;
      for (int i = 0; i < n + 2; i++) {
         a[i] = i < n ? BarricadeEntity.logOffset(i) : (i == n ? -1 : 1) * BarricadeEntity.LEG_X / 16.0;
         b[i] = i < n ? 0.0 : JAMBE;
         sol[i] = sol(level, x + along.x * a[i] + back.x * b[i], y, z + along.z * a[i] + back.z * b[i]);
         if (Double.isNaN(sol[i])) {
            return new Result(new Vec3(x, y, z), yaw, false, 0.0F, 0.0F, true);
         }
         min = Math.min(min, sol[i]);
         max = Math.max(max, sol[i]);
      }
      double pente = 0.0, travers = 0.0;
      if (max - min > 0.01) {
         double haut = 0.0, carre = 0.0, moyen = 0.0;
         for (int i = 0; i < n; i++) {   // droite la plus proche des neuf hauteurs (décalages symétriques : somme nulle)
            haut += a[i] * sol[i];
            carre += a[i] * a[i];
            moyen += sol[i] / n;
         }
         pente = borner(haut / carre);
         travers = borner(((sol[n] + sol[n + 1]) / 2.0 - moyen) / JAMBE);
      }
      // le plus haut possible sans qu'un seul pied quitte le sol
      double pied = Double.MAX_VALUE;
      for (int i = 0; i < n + 2; i++) {
         pied = Math.min(pied, sol[i] - pente * a[i] - travers * b[i]);
      }
      double permis = ENFONCE + (ENFONCE_PENTE - ENFONCE) * Math.min(1.0, Math.max(Math.abs(pente), Math.abs(travers)) / 0.4);
      boolean marche = false;
      for (int i = 0; i < n + 2; i++) {
         marche |= sol[i] - (pied + pente * a[i] + travers * b[i]) > permis;
      }
      Vec3 at = new Vec3(x, pied, z);
      return new Result(at, yaw, !marche && fits(level, at, yaw, pente, travers), (float) pente, (float) travers, marche);
   }

   private static double borner(double pente) {
      return Math.max(-PENTE_MAX, Math.min(PENTE_MAX, pente));
   }

   /** Dessus du sol de la colonne, à {@link #PORTEE} près de {@code y}, avec la place d'un rondin au-dessus ; NaN s'il n'y en a pas. */
   private static double sol(Level level, double x, double y, double z) {
      BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
      for (int b = Mth.floor(y + PORTEE); b >= Mth.floor(y - PORTEE) - 1; b--) {
         double h = dessus(level, m.set(Mth.floor(x), b, Mth.floor(z)));
         if (h > 0.0 && b + h <= y + PORTEE) {
            return b + h >= y - PORTEE ? b + h : Double.NaN;
         }
      }
      return Double.NaN;
   }

   /** Hauteur (0..1,5) du dessus de la forme de collision du bloc, -1 s'il n'en a pas (air, herbe...). */
   private static double dessus(Level level, BlockPos pos) {
      VoxelShape forme = level.getBlockState(pos).getCollisionShape(level, pos);
      return forme.isEmpty() ? -1.0 : forme.max(Direction.Axis.Y);
   }

   /** Axe de la barricade (le long des rondins) pour une orientation donnée ; même repère que le rendu. */
   public static Vec3 along(float yawDeg) {
      float yaw = yawDeg * Mth.DEG_TO_RAD;
      return new Vec3(Mth.cos(yaw), 0, Mth.sin(yaw));
   }

   /** Vers l'arrière (côté des jambes de force). */
   public static Vec3 back(float yawDeg) {
      float yaw = yawDeg * Mth.DEG_TO_RAD;
      return new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
   }

   /** Rien dans les rondins ni dans les jambes de force, au-dessus du sol qui les porte. */
   private static boolean fits(Level level, Vec3 at, float yaw, double pente, double travers) {
      Vec3 along = along(yaw), back = back(yaw);
      double r = BarricadeEntity.LOG_D / 2.0 / 16.0 - 0.02;
      for (int i = 0; i < BarricadeEntity.LOGS; i++) {
         double a = BarricadeEntity.logOffset(i), bas = at.y + pente * a;
         Vec3 c = at.add(along.scale(a));
         if (blocked(level, new AABB(c.x - r, terrain(level, c.x, c.z, r, bas) + 0.05, c.z - r, c.x + r, bas + BarricadeEntity.hauteur(i) / 16.0, c.z + r))) {
            return false;
         }
      }
      // pieds de force à l'arrière, près des deux bouts
      for (int k = -1; k <= 1; k += 2) {
         double a = k * BarricadeEntity.LEG_X / 16.0, bas = at.y + pente * a + travers * 0.45;
         Vec3 c = at.add(along.scale(a)).add(back.scale(0.45));
         if (blocked(level, new AABB(c.x - 0.12, terrain(level, c.x, c.z, 0.12, bas) + 0.08, c.z - 0.12, c.x + 0.12, bas + 1.1, c.z + 0.12))) {
            return false;
         }
      }
      return true;
   }

   /** Le plus haut du sol sous un pied de demi-côté {@code r} (il peut toucher la marche d'à côté), jamais plus bas que {@code bas}. */
   private static double terrain(Level level, double x, double z, double r, double bas) {
      double haut = bas;
      for (int i = 0; i < 4; i++) {
         double s = sol(level, x + ((i & 1) == 0 ? -r : r), bas, z + ((i & 2) == 0 ? -r : r));
         if (!Double.isNaN(s) && s - bas <= ENFONCE_PENTE + 0.13) {
            haut = Math.max(haut, s);
         }
      }
      return haut;
   }

   private static boolean blocked(Level level, AABB box) {
      if (!level.noCollision(box)) {
         return true;
      }
      return !level.getEntities((Entity) null, box, e -> e.isPickable() && !(e instanceof ItemEntity) && !e.isSpectator()).isEmpty();
   }
}
