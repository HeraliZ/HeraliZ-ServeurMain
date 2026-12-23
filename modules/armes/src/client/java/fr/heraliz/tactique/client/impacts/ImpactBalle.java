package fr.heraliz.tactique.client.impacts;

import com.mojang.blaze3d.vertex.VertexConsumer;
import com.tacz.guns.config.client.RenderConfig;
import com.tacz.guns.particles.BulletHoleOption;
import fr.heraliz.noyau.api.Surfaces;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.ParticleRenderType;
import net.minecraft.client.particle.TextureSheetParticle;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.texture.MissingTextureAtlasSprite;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jetbrains.annotations.Nullable;

/**
 * Impact de balle sur un bloc (24/12 ; demande du propriétaire du 04/11 : « des impacts de balles sur les murs, assez légers,
 * mais qu'on voit »). TaCZ posait un carré noir, un morceau de la texture du bloc assombri. Ici, un vrai trou : pierre éclatée,
 * bois arraché, tôle percée, verre fendu ou terre creusée, selon le bruit du bloc touché ; chaud un instant, puis de la
 * couleur du mur et de sa lumière. Posé à plat, aussi sur un mur de base en biais ({@link Surfaces}).
 * <p>Même durée que TaCZ (réglage {@code BulletHoleParticleLife}) et même coût : quatre points par impact. Images écrites par
 * {@code modules/armes/outils/impacts.py}.
 */
public final class ImpactBalle extends TextureSheetParticle {
   private static final int VARIANTES = 3;
   /** Ticks pendant lesquels l'impact est encore chaud. */
   private static final float CHAUD = 7.0F;

   private final BlockPos bloc;
   private final float nx, ny, nz;
   /** Deux directions du plan, déjà tournées et à la taille de l'impact. */
   private final float ax, ay, az, bx, by, bz;
   private final float ombre;
   private final BlockPos devant;

   private ImpactBalle(ClientLevel level, double x, double y, double z, BlockPos bloc, float nx, float ny, float nz, boolean fil,
                       TextureAtlasSprite image) {
      super(level, x, y, z);
      this.setSprite(image);
      this.bloc = bloc;
      this.nx = nx;
      this.ny = ny;
      this.nz = nz;
      this.gravity = 0.0F;
      this.hasPhysics = false;
      int vie = RenderConfig.BULLET_HOLE_PARTICLE_LIFE.get();
      this.lifetime = vie <= 1 ? vie : vie + this.random.nextInt(Math.max(1, vie / 2));
      // la lumière est celle de devant le mur, et l'ombre celle que Minecraft donne à cette face
      this.devant = BlockPos.containing(x + nx * 0.3, y + ny * 0.3, z + nz * 0.3);
      this.ombre = nx * nx * 0.6F + nz * nz * 0.8F + ny * ny * (ny > 0 ? 1.0F : 0.5F);
      // repère du plan, tourné au hasard (le bois : dans le fil, couché ou debout)
      float ux, uy, uz;
      if (Math.abs(ny) > 0.9F) {
         ux = 1;
         uy = uz = 0;
      } else {
         float l = Mth.sqrt(nx * nx + nz * nz);
         ux = -nz / l;
         uy = 0;
         uz = nx / l;
      }
      float vx = uy * nz - uz * ny, vy = uz * nx - ux * nz, vz = ux * ny - uy * nx;
      float a = fil ? Mth.HALF_PI + (this.random.nextFloat() - 0.5F) * 0.35F + (this.random.nextBoolean() ? Mth.PI : 0) : this.random.nextFloat() * Mth.TWO_PI;
      float t = 0.088F + this.random.nextFloat() * 0.022F, c = Mth.cos(a) * t, s = Mth.sin(a) * t;
      this.ax = ux * c + vx * s;
      this.ay = uy * c + vy * s;
      this.az = uz * c + vz * s;
      this.bx = vx * c - ux * s;
      this.by = vy * c - uy * s;
      this.bz = vz * c - uz * s;
   }

   /** L'impact demandé par TaCZ, ou null (autre particule, images absentes, bloc qui n'en montre pas) : TaCZ fait alors le sien. */
   @Nullable
   public static ImpactBalle creer(Minecraft mc, ParticleOptions options, double x, double y, double z) {
      ClientLevel level = mc.level;
      if (level == null || !(options instanceof BulletHoleOption o)) return null;
      Direction face = o.getDirection();
      BlockPos pos = o.getPos();
      BlockState etat = level.getBlockState(pos);
      if (etat.isAir() || etat.getShape(level, pos).isEmpty()) return null;
      String matiere = matiere(etat.getSoundType(level, pos, null));
      if (!(mc.getTextureManager().getTexture(TextureAtlas.LOCATION_PARTICLES) instanceof TextureAtlas atlas)) return null;
      TextureAtlasSprite image = atlas.getSprite(new ResourceLocation("heraliz_tactique", "impact_" + matiere + "_" + level.random.nextInt(VARIANTES)));
      if (image.contents().name().equals(MissingTextureAtlasSprite.getLocation())) return null;
      float nx = face.getStepX(), ny = face.getStepY(), nz = face.getStepZ();
      double[] vraie = Surfaces.vraie(level, new BlockHitResult(new Vec3(x, y, z), face, pos, false));
      if (vraie != null) {
         nx = (float) vraie[0];
         ny = (float) vraie[1];
         nz = (float) vraie[2];
         x = vraie[3];
         y = vraie[4];
         z = vraie[5];
      }
      // un peu devant le mur, chacun à sa distance : deux impacts qui se touchent ne clignotent pas
      double d = 0.004 + level.random.nextFloat() * 0.004;
      return new ImpactBalle(level, x + nx * d, y + ny * d, z + nz * d, pos, nx, ny, nz, matiere.equals("bois"), image);
   }

   /** Matière d'après le nom du bruit de casse : il suit le bloc vu (pièces de base et meubles compris), sans liste à tenir. */
   private static String matiere(SoundType bruit) {
      String s = bruit.getBreakSound().getLocation().getPath();
      if (contient(s, "glass", "amethyst")) return "verre";
      if (contient(s, "metal", "copper", "anvil", "netherite_block", "chain", "lantern", "iron")) return "metal";
      if (contient(s, "wood", "ladder", "scaffolding", "bamboo", "stem")) return "bois";
      if (contient(s, "grass", "gravel", "sand", "snow", "wool", "dirt", "mud", "crop", "vine", "leaves", "roots", "moss", "azalea", "soul_soil", "slime", "honey"))
         return "terre";
      return "pierre";
   }

   private static boolean contient(String s, String... mots) {
      for (String m : mots) {
         if (s.contains(m)) return true;
      }
      return false;
   }

   @Override
   public void tick() {
      this.xo = this.x;
      this.yo = this.y;
      this.zo = this.z;
      if (this.age++ >= this.lifetime || this.age % 5 == 0 && this.dansLeVide()) this.remove();
   }

   /** Le bloc touché n'est plus là (cassé, porte ouverte) : pas de trou qui flotte. */
   private boolean dansLeVide() {
      VoxelShape forme = this.level.getBlockState(this.bloc).getShape(this.level, this.bloc);
      if (forme.isEmpty()) return true;
      double lx = this.x - this.bloc.getX(), ly = this.y - this.bloc.getY(), lz = this.z - this.bloc.getZ();
      for (AABB b : forme.toAabbs()) {
         if (lx > b.minX - 0.12 && lx < b.maxX + 0.12 && ly > b.minY - 0.12 && ly < b.maxY + 0.12 && lz > b.minZ - 0.12 && lz < b.maxZ + 0.12) return false;
      }
      return true;
   }

   @Override
   protected int getLightColor(float pt) {
      return this.level.hasChunkAt(this.devant) ? LevelRenderer.getLightColor(this.level, this.devant) : 0;
   }

   @Override
   public void render(VertexConsumer buffer, Camera camera, float pt) {
      Vec3 oeil = camera.getPosition();
      float px = (float) (this.x - oeil.x), py = (float) (this.y - oeil.y), pz = (float) (this.z - oeil.z);
      if (px * this.nx + py * this.ny + pz * this.nz > 0) return;   // vu de derrière
      float age = this.age + pt, chaud = Math.max(0.0F, 1.0F - age / CHAUD), fin = this.lifetime * 0.85F;
      float alpha = age <= fin ? 1.0F : Math.max(0.0F, 1.0F - (age - fin) / (this.lifetime - fin));
      float r = Mth.lerp(chaud * 0.8F, this.ombre, 1.0F), g = Mth.lerp(chaud * 0.8F, this.ombre, 0.62F), b = Mth.lerp(chaud * 0.8F, this.ombre, 0.26F);
      int lumiere = this.getLightColor(pt);
      if (chaud > 0) lumiere = Math.max(lumiere & 0xFFFF, (int) (chaud * 240.0F)) | lumiere & 0xFFFF0000;
      float u0 = this.getU0(), u1 = this.getU1(), v0 = this.getV0(), v1 = this.getV1();
      this.point(buffer, px, py, pz, -1, -1, u0, v0, r, g, b, alpha, lumiere);
      this.point(buffer, px, py, pz, -1, 1, u0, v1, r, g, b, alpha, lumiere);
      this.point(buffer, px, py, pz, 1, 1, u1, v1, r, g, b, alpha, lumiere);
      this.point(buffer, px, py, pz, 1, -1, u1, v0, r, g, b, alpha, lumiere);
   }

   private void point(VertexConsumer buffer, float px, float py, float pz, int a, int b, float u, float v, float r, float g, float bl, float alpha, int lumiere) {
      buffer.vertex(px + a * this.ax + b * this.bx, py + a * this.ay + b * this.by, pz + a * this.az + b * this.bz)
         .uv(u, v).color(r, g, bl, alpha).uv2(lumiere).endVertex();
   }

   @Override
   public ParticleRenderType getRenderType() {
      return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
   }
}
