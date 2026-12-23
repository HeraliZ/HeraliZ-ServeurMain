package fr.heraliz.noyau.serveur.allege;

import fr.heraliz.noyau.NoyauConfig;
import fr.heraliz.noyau.serveur.perf.Allege;
import net.minecraft.network.protocol.game.ServerboundMovePlayerPacket;
import net.minecraft.server.level.ServerChunkCache;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Mouvements vers un tronçon pas prêt refusés (19/11, audit des lenteurs, point C4 ; comme le réglage
 * {@code prevent-moving-into-unloaded-chunks} de Paper) : un joueur qui avance plus vite que la lecture des tronçons (vol
 * rapide du staff en créatif ou spectateur, effets de vitesse) entrait dans un tronçon encore en lecture ; son déplacement
 * (collisions, puis Forge qui charge le tronçon de la nouvelle position) le faisait attendre par tout le serveur (gels sans
 * commande de 0,6 à 2,5 s du 18/11, cause probable). Ici, au début de {@code handleMovePlayer} sur le fil du serveur : si
 * la boîte du joueur étirée jusqu'à sa nouvelle position (et un bloc autour, la portée des collisions de Minecraft) touche
 * un tronçon pas encore complet ({@code getChunkNow}), le paquet est refusé et le joueur renvoyé à sa place (comme pour
 * « moved too quickly » : il réessaie dès que le tronçon est prêt, une fraction de seconde plus tard). Paquet sans
 * position, joueur monté, téléportation en attente, premier tick, changement de monde : Minecraft. Réglage :
 * {@code [perf] mouvements_troncons_prets}. Aucun objet créé.
 * <p>
 * Aussi (23/12) : rafale de positions après un gel du serveur ou une coupure du réseau, voir {@link #heraliz$rafale}.
 */
@Mixin(ServerGamePacketListenerImpl.class)
public abstract class MouvementsPretsMixin {
   @Shadow
   public ServerPlayer player;
   @Shadow
   private int tickCount;
   @Shadow
   private Vec3 awaitingPositionFromClient;
   @Shadow
   private int receivedMovePacketCount;
   @Shadow
   private int knownMovePacketCount;

   @Shadow
   public abstract void teleport(double x, double y, double z, float lacet, float tangage);

   @Shadow
   public abstract void resetPosition();

   /** Positions jugées ensemble au plus (0,5 s de jeu : 3,6 blocs en course avec sauts ; la limite de Mohist est de 10). */
   @Unique
   private static final int RAFALE = 10;

   /**
    * Rafale de positions : après un gel du serveur (ou une coupure du réseau) de plus de 1,4 s, toutes les positions
    * envoyées pendant ce temps sont traitées d'un coup, et Minecraft mesure chacune depuis la place du joueur au début du
    * tick. Passé la moitié de la rafale, Mohist ne permet plus que 10 blocs en tout : un joueur honnête qui court en sautant
    * les dépasse au 29e paquet (« moved too quickly » : renvoyé jusqu'à 7 blocs en arrière, puis figé un aller-retour). Le
    * point de départ de la mesure est donc repris toutes les {@link #RAFALE} positions reçues dans le même tick, comme s'il
    * y avait eu un tick entre elles. Rien ne change en temps normal (1 ou 2 positions par tick), ni pour la limite d'un
    * paquet seul, ni pour les murs (« moved wrongly »).
    */
   @Inject(method = "handleMovePlayer", at = @At("HEAD"))
   private void heraliz$rafale(ServerboundMovePlayerPacket paquet, CallbackInfo ci) {
      int recues = this.receivedMovePacketCount - this.knownMovePacketCount;
      if (recues >= RAFALE && recues % RAFALE == 0 && this.awaitingPositionFromClient == null && this.player != null
            && this.player.server.isSameThread() && !this.player.isPassenger()) {
         this.resetPosition();
      }
   }

   @Inject(method = "handleMovePlayer", at = @At("HEAD"), cancellable = true)
   private void heraliz$versTronconPret(ServerboundMovePlayerPacket paquet, CallbackInfo ci) {
      ServerPlayer p = this.player;
      if (!NoyauConfig.mouvementsTronconsPrets || p == null || !paquet.hasPosition() || !p.server.isSameThread()) {
         return;   // hors du fil du serveur : Minecraft renvoie d'abord le paquet sur ce fil (et on repasse ici)
      }
      if (this.tickCount == 0 || this.awaitingPositionFromClient != null || p.isPassenger() || p.wonGame || p.isChangingDimension()) {
         return;
      }
      double x0 = p.getX(), z0 = p.getZ();
      double x = paquet.getX(x0), z = paquet.getZ(z0);
      if (!(Math.abs(x) < 3.0E7) || !(Math.abs(z) < 3.0E7) || x == x0 && z == z0) {
         return;   // valeurs folles (Minecraft déconnecte), ou rien d'horizontal
      }
      AABB b = p.getBoundingBox();
      double dx = x - x0, dz = z - z0;
      int cx0 = Mth.floor(Math.min(b.minX, b.minX + dx) - 1.0) >> 4, cx1 = Mth.floor(Math.max(b.maxX, b.maxX + dx) + 1.0) >> 4;
      int cz0 = Mth.floor(Math.min(b.minZ, b.minZ + dz) - 1.0) >> 4, cz1 = Mth.floor(Math.max(b.maxZ, b.maxZ + dz) + 1.0) >> 4;
      if ((cx1 - cx0 + 1) * (cz1 - cz0 + 1) > 64) {
         return;   // saut énorme (téléportation par le jeu du joueur) : Minecraft juge (« moved too quickly »)
      }
      ServerChunkCache c = p.serverLevel().getChunkSource();
      for (int cx = cx0; cx <= cx1; cx++) {
         for (int cz = cz0; cz <= cz1; cz++) {
            if (c.getChunkNow(cx, cz) == null) {
               Allege.mouvementsRefuses++;
               this.teleport(x0, p.getY(), z0, p.getYRot(), p.getXRot());
               ci.cancel();
               return;
            }
         }
      }
   }
}
