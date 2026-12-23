package fr.heraliz.tactique.hitbox;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.ToIntFunction;
import javax.annotation.Nullable;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.level.Level;

/**
 * Où et comment le TIREUR voyait un joueur quand il a tiré (23/12, « les balles touchent bien »).
 * <p>
 * <b>Pourquoi.</b> TaCZ (HitboxHelper) garde la place d'un joueur APRÈS le mouvement que le serveur lui invente
 * ({@code travel()}), puis avance ou recule cette place d'un nombre fixe de ticks de sa vitesse d'UN tick
 * ({@code ServerHitboxOffset}). Avec 3,0, le corps jugé était 1,5 à 2 ticks devant l'image du tireur (0,3 à 0,7 bloc pour un
 * coureur, 0,5 à 1 bloc pour un coureur qui saute), et faux dès que la cible change de sens, saute ou retombe.
 * <p>
 * <b>Ici.</b> Au début de chaque tick du serveur, la vraie place de chaque joueur est notée avec l'heure : c'est exactement
 * celle que Minecraft envoie aux autres pendant ce tick, à pied comme en véhicule. Une balle est jugée sur la place d'il y a
 * « ping du tireur + {@link #retardMs} » : envoi un tick sur deux, puis 3 ticks pour rejoindre la place chez le tireur,
 * puis attente du tick suivant du serveur. La pose (debout, accroupi, couché), que le jeu montre tout de suite, est celle
 * d'il y a « ping + {@value #RETARD_POSE_MS} ms ». Le vol de la balle est suivi à l'intérieur du tick ({@code fraction}).
 * <p>
 * Ping : celui que Spartan mesure à chaque tick, pas la moyenne lente de Minecraft ({@code LatenceCheck.pourRecul}, branchée par
 * HistoriqueCorpsServeur), jamais plus que {@code ServerHitboxLatencyMaxSaveMs}. Passagers du train : TaCZ et BallesTrain, comme
 * avant.
 * <p>
 * Coût : par joueur et par tick, une recherche et sept nombres écrits dans des tableaux (aucun objet créé), ~5 à 10 µs par
 * tick à 150 joueurs. Fil du serveur seulement.
 */
public final class HistoriqueCorps {
   /** Réglage par défaut du retard de l'image (ms), en plus du ping : mesuré par simulation (190 à 210 : même résultat à 1 % près). */
   public static final int RETARD_DEFAUT_MS = 200;
   /** La pose est montrée dès l'arrivée du paquet : seulement l'attente des ticks. */
   private static final int RETARD_POSE_MS = 40;
   /** Marge avant et après l'instant visé (ms) : écarts du réseau et des ticks. */
   private static final int MARGE_MS = 30;
   /** Cases par joueur (puissance de 2) : plus de 3 s à 20 ticks par seconde ; une balle ne remonte jamais plus de 0,6 s. */
   private static final int TAILLE = 64, MASQUE = TAILLE - 1;
   /** Plus loin que cela d'un tick à l'autre (blocs) : téléporté, l'historique repart de zéro. */
   private static final double SAUT_MAX = 32.0D;
   private static final long MS = 1_000_000L;

   private static final class Trace {
      final long[] temps = new long[TAILLE];
      final double[] x = new double[TAILLE], y = new double[TAILLE], z = new double[TAILLE];
      final Pose[] poses = new Pose[TAILLE];
      final float[] nages = new float[TAILLE];
      int tete = -1, nb;
      Level monde;
   }

   /** Place de la cible un peu avant ({@code x0…}) et un peu après ({@code x1…}) l'instant vu, et sa pose. Réutilisée. */
   public static final class Vue {
      public double x0, y0, z0, x1, y1, z1;
      public Pose pose = Pose.STANDING;
      /** À quel point il est couché (0 à 1). */
      public float nage;
      public boolean marche;
   }

   private static final Map<UUID, Trace> TRACES = new HashMap<>();
   private static final Vue VUE = new Vue();
   /** Début du tick en cours (System.nanoTime). */
   private static long debutTick;
   private static boolean actif;
   private static int retardMs = RETARD_DEFAUT_MS, pingMaxMs = 350;
   private static ToIntFunction<ServerPlayer> ping = p -> p.latency;
   @Nullable
   private static EntityType<?> train;

   private HistoriqueCorps() {
   }

   /** Mesure du ping du tireur (celle de Spartan si elle est là), et entité qui porte les passagers du train. */
   public static void brancher(ToIntFunction<ServerPlayer> mesure, @Nullable EntityType<?> voyageur) {
      ping = mesure;
      train = voyageur;
   }

   /** Réglages relus par le serveur (HistoriqueCorpsServeur). */
   public static void regler(boolean enMarche, int retard, int pingMax) {
      if (!enMarche && actif) TRACES.clear();
      actif = enMarche;
      retardMs = retard;
      pingMaxMs = pingMax;
   }

   public static int taille() {
      return TRACES.size();
   }

   public static void oublier(UUID joueur) {
      TRACES.remove(joueur);
   }

   public static void vider() {
      TRACES.clear();
   }

   /** Début d'un tick du serveur, avant le tick des mondes : note la place de chaque joueur. */
   public static void noter(List<ServerPlayer> joueurs) {
      if (!actif) return;
      long t = debutTick = System.nanoTime();
      for (int i = 0, n = joueurs.size(); i < n; i++) {
         noter(joueurs.get(i), t);
      }
   }

   private static void noter(ServerPlayer p, long t) {
      Trace r = TRACES.get(p.getUUID());
      if (r == null) TRACES.put(p.getUUID(), r = new Trace());
      double x = p.getX(), y = p.getY(), z = p.getZ();
      Level monde = p.level();
      if (r.nb > 0) {
         double dx = x - r.x[r.tete], dy = y - r.y[r.tete], dz = z - r.z[r.tete];
         if (r.monde != monde || dx * dx + dy * dy + dz * dz > SAUT_MAX * SAUT_MAX) r.nb = 0;
      }
      r.monde = monde;
      int i = r.tete = (r.tete + 1) & MASQUE;
      r.temps[i] = t;
      r.x[i] = x;
      r.y[i] = y;
      r.z[i] = z;
      r.poses[i] = p.getPose();
      r.nages[i] = p.getSwimAmount(1.0F);
      if (r.nb < TAILLE) r.nb++;
   }

   /** Retour en arrière (ms, ping compris) pour ce tireur ; -1 : pas d'historique, calcul de TaCZ. */
   public static int recul(@Nullable Entity tireur) {
      return actif && tireur instanceof ServerPlayer t ? pingDe(t) + retardMs + MARGE_MS + 25 : -1;
   }

   /** Ping de ce joueur en ce moment (ms) : la mesure de Spartan, sinon celle de Minecraft. */
   public static int ping(ServerPlayer joueur) {
      return Math.max(0, ping.applyAsInt(joueur));
   }

   private static int pingDe(ServerPlayer tireur) {
      return Math.min(ping(tireur), pingMaxMs);
   }

   /**
    * Place et pose de {@code cible} telles que {@code tireur} les voyait ; null : calcul de TaCZ (réglage coupé, train, tireur
    * qui n'est pas un joueur, joueur tout juste arrivé). {@code fraction} : part du trajet de ce tick (0 à 1) que la balle a
    * faite en passant près de la cible. Le résultat est réutilisé à l'appel suivant.
    */
   @Nullable
   public static Vue vue(Entity cible, @Nullable Entity tireur, double fraction) {
      if (!actif || !(cible instanceof ServerPlayer c) || !(tireur instanceof ServerPlayer t)) return null;
      Entity vehicule = c.getVehicle();
      if (vehicule != null && vehicule.getType() == train) return null;
      Trace r = TRACES.get(c.getUUID());
      if (r == null || r.nb == 0 || r.monde != c.level()) return null;
      long vu = debutTick - pingDe(t) * MS;
      // le milieu du trajet correspond au retard réglé : 25 ms de plus au début du tick, 25 de moins à la fin
      long place = vu - (retardMs + 25) * MS + (long) (Mth.clamp(fraction, 0.0D, 1.0D) * 50.0D * MS);
      Vue v = VUE;
      int i = avant(r, place - MARGE_MS * MS), j = suivante(r, i);
      double k = part(r, i, j, place - MARGE_MS * MS);
      v.x0 = Mth.lerp(k, r.x[i], r.x[j]);
      v.y0 = Mth.lerp(k, r.y[i], r.y[j]);
      v.z0 = Mth.lerp(k, r.z[i], r.z[j]);
      i = avant(r, place + MARGE_MS * MS);
      j = suivante(r, i);
      k = part(r, i, j, place + MARGE_MS * MS);
      v.x1 = Mth.lerp(k, r.x[i], r.x[j]);
      v.y1 = Mth.lerp(k, r.y[i], r.y[j]);
      v.z1 = Mth.lerp(k, r.z[i], r.z[j]);
      i = avant(r, vu - RETARD_POSE_MS * MS);
      v.pose = r.poses[i];
      v.nage = r.nages[i];
      double dx = v.x1 - v.x0, dz = v.z1 - v.z0;
      v.marche = dx * dx + dz * dz > 0.03D * 0.03D;
      return v;
   }

   /** Dernière case notée au plus tard à {@code t}, sinon la plus ancienne. */
   private static int avant(Trace r, long t) {
      int i = r.tete;
      for (int n = r.nb; n > 1 && r.temps[i] - t > 0L; n--) i = (i - 1) & MASQUE;
      return i;
   }

   /** Case notée juste après {@code i} ; {@code i} elle-même si c'est la dernière. */
   private static int suivante(Trace r, int i) {
      return i == r.tete ? i : (i + 1) & MASQUE;
   }

   private static double part(Trace r, int i, int j, long t) {
      long d = r.temps[j] - r.temps[i];
      return d <= 0L ? 0.0D : Mth.clamp((double) (t - r.temps[i]) / d, 0.0D, 1.0D);
   }
}
