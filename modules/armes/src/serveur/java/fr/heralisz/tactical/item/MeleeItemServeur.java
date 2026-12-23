package fr.heralisz.tactical.item;

import java.util.List;
import fr.heralisz.tactical.api.collision.ITargetFilter;
import fr.heralisz.tactical.api.item.IMeleeWeapon;
import fr.heralisz.tactical.api.melee.AttackResult;
import fr.heralisz.tactical.api.melee.MeleeAction;
import fr.heralisz.tactical.config.CommonConfig;
import fr.heralisz.tactical.item.melee.CombatData;
import fr.heraliz.tactique.avie.ObjetsAVie;
import fr.heraliz.tactique.melee.PorteeMelee;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

/**
 * Partie SERVEUR de {@link MeleeItem} (docs/METHODE_CLIENT_SERVEUR.md §5) : logique de jeu absente du jar client.
 * Créée par l'usine du code commun (ModItems) dès que la partie serveur est dans le jar (objet unique, partagé par les
 * deux côtés avec -complet : le code d'origine garde ses tests isClientSide). Ne jamais faire « new MeleeItem(...) ».
 */
public class MeleeItemServeur extends MeleeItem {
   public MeleeItemServeur() {
      super();
   }

   @Override
   public void attack(Player attacker, ItemStack stack, MeleeAction action, List<Entity> targets, int combo) {
      float base = (float)attacker.getAttributeValue(Attributes.ATTACK_DAMAGE);
      this.getMeleeIndex(stack).ifPresent(index -> {
         CombatData combatData = index.getData().getAttackInfo();
         if (combatData != null) {
            CombatData.MeleeAttackInfo attackInfo = combatData.getAttackInfo(action, combo);
            if (attackInfo != null) {
               ITargetFilter filter = attackInfo.getHitbox();
               IMeleeWeapon.playMeleeSound(attacker, index.getId(), action.getId(), 2.0F, 1.0F, true);
               float damage = base * attackInfo.getFactor();
               float knockback = attackInfo.getKnockback();
               if (!(damage <= 0.0F)) {
                  boolean hit = false;
                  boolean crit = false;
                  boolean kill = false;
                  java.util.Set<Integer> dejaTouches = new java.util.HashSet<>();

                  for (Entity livingentity : targets) {
                     // HeraliZ : les cibles sont choisies par le jeu du joueur ; le serveur les revérifie : une seule fois
                     // chacune, même monde, devant lui (pas dans son dos) et vue dégagée (pas à travers un mur)
                     if (!dejaTouches.add(livingentity.getId()) || livingentity.level() != attacker.level() || livingentity.isRemoved()
                        || !devant(attacker, livingentity, filter.getMaxRange()) || !ITargetFilter.hasLineOfSight(attacker, livingentity)) {
                        continue;
                     }
                     boolean flag = !(livingentity instanceof ArmorStand armorStand && armorStand.isMarker());
                     // HeraliZ : même mesure que la zone du coup chez le joueur et que Spartan (des yeux au point le plus
                     // proche de la cible, portée plafonnée par [melee] portee_max, petite marge pour le décalage du réseau) ;
                     // avant : distance des pieds aux pieds, jusqu'à la portée de la fiche (4 blocs)
                     boolean inRange = PorteeMelee.aPortee(attacker, livingentity, filter.getMaxRange());
                     if (livingentity != attacker && flag && inRange) {
                        AttackResult result = this.performAttack(attacker, livingentity, stack, damage, knockback);
                        hit |= result.hit();
                        crit |= result.crit();
                        kill |= result.kill();
                     }
                  }

                  if (hit) {
                     // HeraliZ (audit du 02/11, point 7) : une arme à vie (toutes les armes de mêlée, ObjetsAVie) ne s'use
                     // pas, donc ne casse jamais et ne disparaît jamais
                     if ((Boolean)CommonConfig.MELEE_ITEM_CONSUME_DURABILITY.get() && !ObjetsAVie.estAVie(stack)) {
                        stack.hurtAndBreak(attackInfo.getDurabilityDamage(), attacker, player -> player.broadcastBreakEvent(EquipmentSlot.MAINHAND));
                     }

                     String soundKey;
                     if (kill) {
                        soundKey = "kill";
                     } else if (crit) {
                        soundKey = "crit";
                     } else {
                        soundKey = action.getId() + "_hit";
                     }

                     IMeleeWeapon.playMeleeSound(attacker, index.getId(), soundKey, 2.0F, 1.0F, true);
                     IMeleeWeapon.playMeleeSoundToAttacker(attacker, index.getId(), soundKey + "_feedback", 2.0F, 1.0F);
                  }
               }
            }
         }
      });
   }

   /**
    * Demi-angle permis autour du regard du serveur : le cône du coup plus la marge du regard en retard (réseau) ; réglage
    * [melee] demi_angle_serveur de heralisz_tactical-server.toml (100 si le réglage n'est pas encore lu).
    */
   private static double demiAngleServeur() {
      try {
         return fr.heralisz.tactical.config.ServerConfig.MELEE_DEMI_ANGLE != null
            ? fr.heralisz.tactical.config.ServerConfig.MELEE_DEMI_ANGLE.get() : 100.0;
      } catch (IllegalStateException pasEncoreLu) {
         return 100.0;
      }
   }

   /** Devant l'attaquant et pas loin : à sa place du moment, ou à celle où l'attaquant le voyait (23/12, PorteeMelee.boiteVue). */
   private static boolean devant(Player attacker, Entity cible, double portee) {
      net.minecraft.world.phys.Vec3 oeil = attacker.getEyePosition(), regard = attacker.getLookAngle();
      double demiAngle = demiAngleServeur();
      return fr.heralisz.tactical.util.VectorUtil.isInAngle(oeil, regard, cible, demiAngle, portee + 1.0)
         || fr.heralisz.tactical.util.VectorUtil.isInAngle(oeil, regard, PorteeMelee.boiteVue(attacker, cible), demiAngle, portee + 1.0);
   }
}
