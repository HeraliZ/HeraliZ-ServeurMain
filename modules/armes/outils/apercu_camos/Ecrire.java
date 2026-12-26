import fr.heralisz.camo.client.CalculTextures;

import java.io.BufferedOutputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Écrit les textures partagées des skins, calculées par le code même du jeu (CalculTextures), pour l'aperçu hors du jeu
 * (rendre.py) : nombres sur 32 bits, petit-boutistes, trois couleurs par point.
 */
public final class Ecrire {
   public static void main(String[] args) throws IOException {
      Path d = Path.of(args[0]);
      Files.createDirectories(d);
      ecrire(d.resolve("nuages.f32"), CalculTextures.nuages());
      ecrire(d.resolve("cellules.f32"), CalculTextures.cellules());
      float[][] n = CalculTextures.decor();
      for (int l = 0; l < n.length; l++) ecrire(d.resolve("decor_" + l + ".f32"), n[l]);
   }

   private static void ecrire(Path f, float[] v) throws IOException {
      ByteBuffer b = ByteBuffer.allocate(v.length * 4).order(ByteOrder.LITTLE_ENDIAN);
      for (float x : v) b.putFloat(x);
      try (DataOutputStream o = new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(f)))) {
         o.write(b.array());
      }
   }

   private Ecrire() {}
}
