package fr.heraliz.tactique.hitbox;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.item.IGun;
import fr.heraliz.tactique.onglets.Couteaux;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * Hitbox « en morceaux » d'un joueur : tête, torse, deux bras, deux jambes, posés comme le modèle du joueur de Minecraft
 * (mêmes cubes, mêmes pivots, même échelle 0,9375, mêmes rotations du rendu : corps tourné selon {@code yBodyRot},
 * accroupi, allongé / nage / à terre par {@code swimAmount}, assis en véhicule, arme TaCZ tenue à deux mains devant).
 * Un demi-pixel de plus autour de la tête (calque du chapeau) et un quart autour du reste (calque de la veste).
 * <p>
 * Calcul commun : le serveur s'en sert pour les balles de TaCZ (mixin TaczHitboxCorpsMixin), le jeu du joueur pour
 * l'afficher avec F3+B (client/hitbox/HitboxCorpsRendu). Les gestes animés (pas, balancement des bras, animations des
 * gunpacks) ne sont pas connus du serveur : bras et jambes restent dans leur pose de base.
 * <p>
 * 23/12 (« les balles touchent bien ») : avec une arme TaCZ en main, le corps affiché n'est pas la pose « arc » de
 * Minecraft mais celle de TaCZ et Player Animator (torse de trois quarts, jambes écartées, accroupi plus haut, corps
 * tourné vers le REGARD et non selon {@code yBodyRot}). Mesuré avec les vraies classes de Player Animator et les vrais
 * fichiers du gunpack, un point du corps affiché pris au hasard ne comptait que 8 fois sur 10 debout, 7 sur 10 accroupi,
 * 5 à 9 sur 10 allongé. Le corps est maintenant posé comme l'image ({@link #arme}, {@link #allonge}) : 95 à 98 sur 100.
 */
public final class HitboxCorps {
   /** Coupe tout (balles comme avant, avec la boîte de Minecraft). */
   public static volatile boolean actif = true;

   private static final float ECHELLE = 0.9375F;

   /** Un morceau : cube en pixels du modèle (x0, y0, z0, x1, y1, z1) et sa matrice vers le monde. */
   public record Morceau(String nom, boolean tete, Matrix4f versMonde, float[] cube) {
   }

   private HitboxCorps() {
   }

   /** Morceaux du joueur, posé à {@code pos} (ses pieds), au moment {@code partiel} (1 côté serveur). */
   public static List<Morceau> morceaux(Player p, Vec3 pos, float partiel) {
      // en marche : comme TaCZ chez le joueur (vitesse des jambes) ; au serveur, la distance faite depuis le tick d'avant
      boolean marche = p.level().isClientSide ? p.walkAnimation.speed(partiel) > 0.05F : p.walkDist - p.walkDistO > 0.01F;
      return morceaux(p, pos, partiel, p.getPose(), p.getSwimAmount(partiel), marche);
   }

   /**
    * Même corps, avec la pose d'un autre instant ({@link HistoriqueCorps} : celle que le tireur voyait) : debout, accroupi
    * ou couché ({@code pose}), à quel point il est couché ({@code nage}, 0 à 1), en marche ou non.
    */
   public static List<Morceau> morceaux(Player p, Vec3 pos, float partiel, Pose pose, float nage, boolean marche) {
      float corpsYaw = Mth.rotLerp(partiel, p.yBodyRotO, p.yBodyRot);
      float teteYaw = Mth.rotLerp(partiel, p.yHeadRotO, p.yHeadRot);
      float tangage = Mth.lerp(partiel, p.xRotO, p.getXRot());
      boolean accroupi = pose == Pose.CROUCHING;
      boolean nageVisible = pose == Pose.SWIMMING;
      boolean assis = p.isPassenger() && p.getVehicle() != null && p.getVehicle().shouldRiderSit();
      ItemStack main = p.getMainHandItem();
      // pose de TaCZ : partout sauf là où TaCZ l'arrête (InnerThirdPersonManager : échelle, vraie nage)
      boolean tenue = armeTacz(main) && !p.isSwimming() && !p.onClimbable();

      Matrix4f m = new Matrix4f().translate((float) pos.x, (float) pos.y, (float) pos.z);
      if (accroupi) m.translate(0.0F, -0.125F, 0.0F);
      m.rotateY((float) Math.toRadians(180.0F - corpsYaw));
      if (nage > 0.0F) {
         float cible = p.isInWater() ? -90.0F - tangage : -90.0F;
         m.rotateX((float) Math.toRadians(Mth.lerp(nage, 0.0F, cible)));
         if (nageVisible) m.translate(0.0F, -1.0F, 0.3F);
      }
      if (tenue && !assis) {
         // TaCZ (AdjustmentYRotModifier) tourne tout le corps vers le regard, autour d'un point à 0,7 bloc des pieds
         float ecart = (float) Math.toRadians(-Mth.clamp(Mth.wrapDegrees(teteYaw - corpsYaw), -85.0F, 85.0F));
         m.translate(0.0F, 0.7F, 0.0F);
         if (nageVisible) m.rotateZ(ecart); else m.rotateY(ecart);
         m.translate(0.0F, accroupi ? -0.825F : -0.7F, 0.0F);   // accroupi : TaCZ baisse encore le corps de 2 pixels
      }
      m.scale(-1.0F, -1.0F, 1.0F).scale(ECHELLE).translate(0.0F, -1.501F, 0.0F);
      boolean aTerre = nage > 0.0F && aTerre(p);
      if (nageVisible && nage > 0.5F && !p.isInWater() && !aTerre) {
         return allonge(m, tenue ? tangage : 0.0F);
      }
      if (tenue && !aTerre) {
         return arme(m, accroupi, assis, marche, p.isSprinting() && !accroupi, armeCourte(main), tangage);
      }

      // tête (comme HumanoidModel.setupAnim)
      float teteX = (float) Math.toRadians(tangage);
      float teteY = (float) Math.toRadians(Mth.wrapDegrees(teteYaw - corpsYaw));
      if (nage > 0.0F) teteX = Mth.lerp(nage, teteX, nageVisible ? (float) (-Math.PI / 4) : teteX);

      List<Morceau> liste = new ArrayList<>(6);
      float yTete = accroupi ? 4.2F : 0.0F;
      liste.add(new Morceau("tete", true, part(m, 0, yTete, 0, teteX, teteY), cube(-4, -8, -4, 8, 8, 8, 0.5F)));
      liste.add(new Morceau("torse", false, part(m, 0, accroupi ? 3.2F : 0, 0, accroupi ? 0.5F : 0, 0), cube(-4, 0, -2, 8, 12, 4, 0.25F)));

      float brasY = accroupi ? 5.2F : 2.0F;
      float brasDX = accroupi ? 0.4F : 0.0F, brasGX = brasDX;
      if (assis) {
         brasDX += (float) (-Math.PI / 5);
         brasGX += (float) (-Math.PI / 5);
      }
      liste.add(new Morceau("bras_droit", false, part(m, -5, brasY, 0, brasDX, 0), cube(-3, -2, -2, 4, 12, 4, 0.25F)));
      liste.add(new Morceau("bras_gauche", false, part(m, 5, brasY, 0, brasGX, 0), cube(-1, -2, -2, 4, 12, 4, 0.25F)));

      float jambeY = accroupi ? 12.2F : 12.0F, jambeZ = accroupi ? 4.0F : 0.0F;
      float jambeX = 0.0F, jambeDY = 0.0F, jambeGY = 0.0F;
      if (assis) {
         jambeX = -1.4137167F;
         jambeDY = (float) (Math.PI / 10);
         jambeGY = (float) (-Math.PI / 10);
      }
      liste.add(new Morceau("jambe_droite", false, part(m, -1.9F, jambeY, jambeZ, jambeX, jambeDY), cube(-2, 0, -2, 4, 12, 4, 0.25F)));
      liste.add(new Morceau("jambe_gauche", false, part(m, 1.9F, jambeY, jambeZ, jambeX, jambeGY), cube(-2, 0, -2, 4, 12, 4, 0.25F)));
      return liste;
   }

   /**
    * Debout, accroupi ou assis avec une arme TaCZ en main (23/12) : la pose que TaCZ joue chez tous ceux qui le voient
    * (AnimationManager : « hold », « aim », « walk », « run », « crouch », « ride » de {@code tacz:rifle_default} et de
    * {@code tacz:pistol_default}), telle que Player Animator la pose sur le modèle, avec les jambes recollées au bassin
    * ({@code client/corps/Hanches}). Entre l'arme tenue et l'arme en visée, le milieu des deux. En marche ou en course, le
    * serveur ne sait pas où en est le pas : chaque jambe est mise à trois places (derrière, au milieu, devant). Le regard
    * vertical penche la tête et les bras.
    */
   private static List<Morceau> arme(Matrix4f m, boolean accroupi, boolean assis, boolean marche, boolean course, boolean courte, float regard) {
      List<Morceau> liste = new ArrayList<>(10);
      boolean pas = (marche || course) && !assis;
      liste.add(new Morceau("tete", true, lie(m, 0, 0.2F, accroupi && pas ? -2.0F : -1.1F, regard, 0, -4), cube(-4, -8, -4, 8, 8, 8, 0.5F)));
      if (course && !assis) {
         liste.add(new Morceau("torse", false, lie(m, -0.1F, -0.1F, -1, 9.5F, 6.5F, 1.7F), cube(-4, 0, -2, 8, 12, 4, 0.25F)));
         liste.add(new Morceau("bras_droit", false, courte ? lie(m, -3.45F, 4, -1.7F, -38 + regard, -13, -15)
            : lie(m, -5.8F, 4.25F, -2.1F, -92 + regard, -52, 10), cube(-3, -2, -2, 4, 12, 4, 0.25F)));
         liste.add(new Morceau("bras_gauche", false, courte ? lie(m, 2.7F, 4.4F, -1.8F, -34 + regard, 17, 17)
            : lie(m, 4.7F, 4, -1.5F, -85 + regard, -3, -15.5F), cube(-1, -2, -2, 4, 12, 4, 0.25F)));
      } else {
         liste.add(new Morceau("torse", false, lie(m, 0, 0.35F, accroupi && pas ? -1.7F : -1.2F, 11.5F, courte ? 24 : 42, courte ? 1.5F : 5.5F),
            cube(-4, 0, -2, 8, 12, 4, 0.25F)));
         liste.add(new Morceau("bras_droit", false, lie(m, courte ? -3 : -2.75F, 3.4F, courte ? -0.7F : 1.2F, -89 + regard, 0, 2.5F),
            cube(-3, -2, -2, 4, 12, 4, 0.25F)));
         liste.add(new Morceau("bras_gauche", false, courte ? lie(m, 2.1F, 3.3F, -2.5F, -89 + regard, 41, 0)
            : lie(m, 2.55F, 3.1F, -5.7F, -103 + regard, 35, -28), cube(-1, -2, -2, 4, 12, 4, 0.25F)));
      }
      if (assis) {
         jambes(liste, m, -2.03F, 12, 2.1F, -71.7F, 31.5F, 4.8F, 2.22F, 12, -2.7F, -75, -30.2F, -2.5F);
      } else if (accroupi && !pas) {
         jambes(liste, m, -2, 11.95F, -0.1F, 34.3F, 4.1F, 2.2F, 2.2F, 10, -3.7F, -0.7F, 0, -2.5F);
      } else if (accroupi) {
         for (int i = -1; i <= 1; i++) jambes(liste, m, -2, 10.4F, 0.4F, 14 + 20 * i, 4, 1, 2.2F, 10.5F, -2.4F, 16 + 20 * i, 0.5F, -2.3F);
      } else if (course) {
         for (int i = -1; i <= 1; i++) jambes(liste, m, -2, 11.7F, 1.25F, 12.5F + 39.5F * i, 3.5F, 0, 1.75F, 11.7F, 0.85F, 12.5F + 39.5F * i, 0.7F, -1.8F);
      } else if (pas) {
         for (int i = -1; i <= 1; i++) jambes(liste, m, -1.3F, 12.1F, 2, 10 + 32 * i, 3.5F, 0, 1.75F, 12.1F, -0.2F, 10 + 32 * i, 0.7F, -1.8F);
      } else {
         jambes(liste, m, -0.9F, 12.1F, 1.9F, 17.4F, 4.1F, 2.2F, 1.9F, 12.35F, -0.6F, -5, 0, -2.5F);
      }
      return liste;
   }

   /** Jambe droite puis gauche : pivot (pixels) et rotations X, Y, Z (degrés) de chacune. */
   private static void jambes(List<Morceau> liste, Matrix4f m, float dx, float dy, float dz, float drx, float dry, float drz,
                              float gx, float gy, float gz, float grx, float gry, float grz) {
      liste.add(new Morceau("jambe_droite", false, lie(m, dx, dy, dz, drx, dry, drz), cube(-2, 0, -2, 4, 12, 4, 0.25F)));
      liste.add(new Morceau("jambe_gauche", false, lie(m, gx, gy, gz, grx, gry, grz), cube(-2, 0, -2, 4, 12, 4, 0.25F)));
   }

   /**
    * Allongé (« ramper » de TaCZ, avec ou sans arme) : le corps couché de Minecraft, puis la pose « lie » de TaCZ
    * ({@code tacz:rifle_default.player_animation}, image de repos) telle que Player Animator la pose sur le modèle :
    * position = pivot de Minecraft + (x, -y, z) du fichier, rotations X, Y, Z du fichier, corps entier avancé de 2 px.
    * Tête relevée, bras tendus devant ; torse et jambes droits (24/10, client/allonge/CorpsAllonge chez le joueur).
    * {@code regard} (arme en main seulement) : TaCZ penche la tête (de -35 à +30 degrés, client TaczTeteAllongeMixin) et
    * les bras selon le regard vertical ; 0 sans arme (client RamperSansArme : gestes seuls).
    */
   private static List<Morceau> allonge(Matrix4f m, float regard) {
      Matrix4f corps = new Matrix4f(m).translate(0.0F, 0.0F, -2.0F / 16.0F);
      List<Morceau> liste = new ArrayList<>(6);
      liste.add(new Morceau("tete", true, lie(corps, 0, 0, 0, -77.5F + Mth.clamp(regard, -35.0F, 30.0F), 0, 0), cube(-4, -8, -4, 8, 8, 8, 0.5F)));
      liste.add(new Morceau("torse", false, lie(corps, 0, 0, 0, 0, 0, 0), cube(-4, 0, -2, 8, 12, 4, 0.25F)));
      liste.add(new Morceau("bras_droit", false, lie(corps, -5 + 2.0325F, 2 - 0.6F, -0.9F, 179.9F + regard, 0, 0), cube(-3, -2, -2, 4, 12, 4, 0.25F)));
      liste.add(new Morceau("bras_gauche", false, lie(corps, 5 - 2.9675F, 2 - 7.6F, -1.9F, 167.48F + regard, -3.32F, -41.12F), cube(-1, -2, -2, 4, 12, 4, 0.25F)));
      liste.add(new Morceau("jambe_droite", false, lie(corps, -1.9F, 12, 0, 0, 0, 0), cube(-2, 0, -2, 4, 12, 4, 0.25F)));
      liste.add(new Morceau("jambe_gauche", false, lie(corps, 1.9F, 12, 0, 0, 0, 0), cube(-2, 0, -2, 4, 12, 4, 0.25F)));
      return liste;
   }

   /** Morceau posé par Player Animator : pivot (pixels), rotations en degrés appliquées Z, Y puis X. */
   private static Matrix4f lie(Matrix4f base, float x, float y, float z, float rx, float ry, float rz) {
      return new Matrix4f(base).translate(x / 16.0F, y / 16.0F, z / 16.0F)
         .rotateZ((float) Math.toRadians(rz)).rotateY((float) Math.toRadians(ry)).rotateX((float) Math.toRadians(rx))
         .scale(1.0F / 16.0F);
   }

   /**
    * À terre (Réanimation, par réflexion) : pose couchée de Minecraft, pas celle de TaCZ. HeraliZ (opti) : par le lien
    * mis en cache de CompatReanimation (avant : Class.forName et getMethod à chaque balle près d'un joueur allongé, et à
    * chaque image avec F3+B).
    */
   private static boolean aTerre(Player p) {
      return fr.heraliz.tactique.allonge.CompatReanimation.aTerre(p);
   }

   /** Premier morceau traversé par le segment {@code de} → {@code a} : fraction du trajet (0 à 1) et morceau, ou null. */
   public static Touche toucher(List<Morceau> morceaux, Vec3 de, Vec3 a) {
      Touche meilleure = null;
      for (Morceau mo : morceaux) {
         Matrix4f inv = new Matrix4f(mo.versMonde()).invert();
         Vector3f d = inv.transformPosition(new Vector3f((float) de.x, (float) de.y, (float) de.z));
         Vector3f f = inv.transformPosition(new Vector3f((float) a.x, (float) a.y, (float) a.z));
         double t = rayonBoite(d, f, mo.cube());
         if (t >= 0.0 && (meilleure == null || t < meilleure.t())) meilleure = new Touche(mo, t);
      }
      return meilleure;
   }

   public record Touche(Morceau morceau, double t) {
   }

   /** Arme de TaCZ (couteaux compris) : la seule chose que TaCZ montre tenue à deux mains. */
   static boolean armeTacz(ItemStack objet) {
      return objet.getItem() instanceof IGun;
   }

   /** Pistolets et couteaux : pose « pistolet » de TaCZ ({@code player_animator_3rd} de leur fiche d'affichage), sinon « fusil ». */
   private static boolean armeCourte(ItemStack objet) {
      IGun arme = IGun.getIGunOrNull(objet);
      ResourceLocation id = arme == null ? null : arme.getGunId(objet);
      return id != null && TimelessAPI.getCommonGunIndex(id)
         .map(i -> "pistol".equals(i.getType()) || Couteaux.KNIFE_DATA.equals(i.getPojo().getData())).orElse(false);
   }

   /** Pivot du morceau (pixels) puis rotations Z, Y, X comme ModelPart.translateAndRotate, sur le pixel → bloc. */
   private static Matrix4f part(Matrix4f base, float x, float y, float z, float rx, float ry) {
      return new Matrix4f(base).translate(x / 16.0F, y / 16.0F, z / 16.0F).rotateY(ry).rotateX(rx).scale(1.0F / 16.0F);
   }

   private static float[] cube(float x, float y, float z, float l, float h, float p, float marge) {
      return new float[]{x - marge, y - marge, z - marge, x + l + marge, y + h + marge, z + p + marge};
   }

   /** Méthode des dalles dans le repère du cube : fraction d'entrée, 0 si le départ est dedans, -1 si manqué. */
   private static double rayonBoite(Vector3f d, Vector3f f, float[] c) {
      double tMin = 0.0, tMax = 1.0;
      float[] o = {d.x, d.y, d.z};
      float[] v = {f.x - d.x, f.y - d.y, f.z - d.z};
      for (int i = 0; i < 3; i++) {
         if (Math.abs(v[i]) < 1.0E-7F) {
            if (o[i] < c[i] || o[i] > c[i + 3]) return -1.0;
         } else {
            double t1 = (c[i] - o[i]) / v[i], t2 = (c[i + 3] - o[i]) / v[i];
            if (t1 > t2) { double s = t1; t1 = t2; t2 = s; }
            tMin = Math.max(tMin, t1);
            tMax = Math.min(tMax, t2);
            if (tMin > tMax) return -1.0;
         }
      }
      return tMin;
   }
}
