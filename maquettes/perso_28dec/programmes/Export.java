// Personnage du créateur tel qu'il est aujourd'hui dans le jeu : mêmes classes que modules/voix (aucune copie), boîtes et atlas écrits sur le disque.
// java -cp <classes> Export <dossier> nom "trait=choix+trait=choix" [nom "…"]…
import com.caracrea.character.*;
import com.caracrea.model.*;
import com.caracrea.paint.*;
import java.awt.image.BufferedImage;
import java.io.*;
import java.util.*;
import javax.imageio.ImageIO;

public class Export {
    public static void main(String[] q) throws Exception {
        for (int i = 1; i + 1 < q.length; i += 2) un(new File(q[0]), q[i], q[i + 1]);
    }

    static void un(File d, String nom, String choix) throws Exception {
        Map<String, String> m = new HashMap<>();
        for (String s : choix.split("\\+")) if (s.contains("=")) m.put(s.split("=")[0], s.split("=")[1]);
        int[] v = new int[Trait.VALUES.length];
        for (Trait t : Trait.VALUES) {
            v[t.ordinal()] = t.kind() == Trait.Kind.SLIDER ? 2 : 0;
            String s = m.remove(t.key());
            if (s == null) continue;
            if (s.matches("\\d+")) { v[t.ordinal()] = Integer.parseInt(s); continue; }
            boolean ok = false;
            if (t == Trait.MARKS) { for (int k = 0; k < Catalog.MARKS.size(); k++) if (Catalog.MARKS.get(k).id().equals(s)) { v[t.ordinal()] = 1 << k; ok = true; } }
            else for (int k = 0; k < Catalog.count(t); k++) if (Catalog.id(t, k).equals(s)) { v[t.ordinal()] = k; ok = true; }
            if (!ok) throw new IllegalArgumentException(t.key() + "=" + s);
        }
        if (!m.isEmpty()) throw new IllegalArgumentException("inconnu : " + m);
        Appearance a = Appearance.of(v);
        ecrire(SkinPainter.paintDetail(a, FaceState.NEUTRAL), Canvas.DETAIL_SIZE, new File(d, nom + "_atlas.png"));
        ecrire(SkinPainter.paintSkin(a, FaceState.NEUTRAL), Canvas.SKIN_SIZE, new File(d, nom + "_peau.png"));
        try (PrintWriter p = new PrintWriter(new File(d, nom + ".json"), "UTF-8")) {
            StringJoiner j = new StringJoiner(",\n", "[", "]");
            for (BoxSpec b : CharacterModelSpec.visible(a)) {
                float k = b.density();
                j.add(String.format(Locale.ROOT, "{\"nom\":\"%s\",\"os\":\"%s\",\"b\":[%f,%f,%f,%f,%f,%f],\"uv\":[%f,%f,%f,%f,%f],\"faces\":%d,\"piv\":[%f,%f,%f],\"rot\":[%f,%f,%f]}",
                        b.name(), b.bone().partName, b.x(), b.y(), b.z(), b.w(), b.h(), b.d(), b.texU() * k, b.texV() * k, b.texW() * k, b.texH() * k, b.texD() * k,
                        b.faces(), b.pivotX(), b.pivotY(), b.pivotZ(), b.rotX(), b.rotY(), b.rotZ()));
            }
            p.print(j);
        }
    }

    static void ecrire(Canvas c, int t, File f) throws IOException {
        BufferedImage im = new BufferedImage(t, t, BufferedImage.TYPE_INT_ARGB);
        im.setRGB(0, 0, t, t, c.pixels(), 0, t);
        ImageIO.write(im, "png", f);
    }
}
