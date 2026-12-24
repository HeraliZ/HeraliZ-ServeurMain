import com.caracrea.character.*; import com.caracrea.paint.*; import java.awt.image.BufferedImage; import java.io.File; import java.nio.file.*; import java.util.*;
public class Sortir {
  static Appearance ap(String s) throws Exception { return Planches.ap(s); }
  static void png(Canvas c, int n, String f) throws Exception { BufferedImage b = new BufferedImage(n, n, 2); int[] p = c.pixels(); for (int i = 0; i < n * n; i++) { b.setRGB(i % n, i / n, p[i]); } javax.imageio.ImageIO.write(b, "png", new File(f)); }
  public static void main(String[] a) throws Exception { int i = 0; for (String l : Files.readAllLines(Path.of(a[0]))) { Appearance x = Planches.ap(l); png(SkinPainter.paintSkin(x, FaceState.NEUTRAL), Canvas.SKIN_SIZE, a[1] + "/peau" + i + ".png"); png(SkinPainter.paintDetail(x, FaceState.NEUTRAL), Canvas.DETAIL_SIZE, a[1] + "/detail" + i + ".png"); i++; } }
}
