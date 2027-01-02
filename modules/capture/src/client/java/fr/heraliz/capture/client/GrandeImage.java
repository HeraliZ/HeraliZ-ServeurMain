package fr.heraliz.capture.client;

import com.google.gson.JsonObject;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.SpriteContents;
import net.minecraft.client.renderer.texture.Stitcher;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.resources.ResourceLocation;

/**
 * Étape « grande_image » (02/01/2027) : {@code {"grande_image": "essai"}}. La place prise dans la grande image des blocs, et ce qu'elle
 * deviendrait avec des images carrées de plus (rangées par le vrai {@link Stitcher} du jeu) : c'est quand elle double de taille que la
 * mémoire de la carte graphique double. La liste complète va dans {@code capture/grande_image_<nom>.csv}.
 */
final class GrandeImage {
    private record Image(ResourceLocation name, int width, int height) implements Stitcher.Entry {
    }

    private GrandeImage() {
    }

    static void relever(Minecraft mc, JsonObject o, Consumer<String> journal) {
        String nom = o.get("grande_image").getAsString();
        TextureAtlas a = mc.getModelManager().getAtlas(TextureAtlas.LOCATION_BLOCKS);
        List<Image> l = new ArrayList<>();
        Map<String, long[]> par = new HashMap<>();
        StringBuilder csv = new StringBuilder("image;largeur;hauteur;x;y\n");
        long points = 0;
        for (ResourceLocation r : a.getTextureLocations()) {
            TextureAtlasSprite s = a.getSprite(r);
            SpriteContents c = s.contents();
            l.add(new Image(c.name(), c.width(), c.height()));
            csv.append(r).append(';').append(c.width()).append(';').append(c.height()).append(';').append(s.getX()).append(';').append(s.getY()).append('\n');
            long p = (long) c.width() * c.height();
            points += p;
            String[] d = r.getPath().split("/");
            long[] t = par.computeIfAbsent(r.getNamespace() + ":" + (d.length > 2 ? d[0] + "/" + d[1] : d[0]), k -> new long[2]);
            t[0]++;
            t[1] += p;
        }
        try {
            Files.writeString(Path.of("capture", "grande_image_" + nom.replaceAll("[^a-zA-Z0-9_-]", "_") + ".csv"), csv);
        } catch (IOException ex) {
            journal.accept("grande_image : " + ex);
        }
        int mip = mc.options.mipmapLevels().get();
        int[] t0 = ranger(l, 0, 0, mip);
        journal.accept("grande_image " + nom + " : " + l.size() + " images, " + points / 1_000 + " milliers de points, rangees en " + t0[0] + " x " + t0[1]
            + " (" + 100 * points / Math.max(1, (long) t0[0] * t0[1]) + " % pleine), mipmaps " + mip);
        for (int cote : new int[]{1024, 2048, 4096}) {
            StringBuilder b = new StringBuilder();
            int[] avant = t0;
            for (int n = 1; n <= 24; n++) {
                int[] t = ranger(l, cote, n, mip);
                if (t[0] != avant[0] || t[1] != avant[1]) {
                    b.append(" ; ").append(n).append(" de plus : ").append(t[0]).append(" x ").append(t[1]);
                    avant = t;
                    if (t[0] > 2 * t0[0] || t[1] > 2 * t0[1]) {
                        break;
                    }
                }
            }
            journal.accept("grande_image " + nom + " images de " + cote + " x " + cote + (b.isEmpty() ? " ; 24 de plus : rien ne change" : b.toString()));
        }
        par.entrySet().stream().sorted((x, y) -> Long.compare(y.getValue()[1], x.getValue()[1])).limit(25)
            .forEach(e -> journal.accept("grande_image " + nom + " dossier " + e.getKey() + " : " + e.getValue()[0] + " images, " + e.getValue()[1] / 1_000 + " milliers de points"));
    }

    private static int[] ranger(List<Image> l, int cote, int n, int mip) {
        Stitcher<Image> s = new Stitcher<>(65536, 65536, mip);
        l.forEach(s::registerSprite);
        for (int i = 0; i < n; i++) {
            s.registerSprite(new Image(new ResourceLocation("heraliz_essai", "image_" + i), cote, cote));
        }
        s.stitch();
        return new int[]{s.getWidth(), s.getHeight()};
    }
}
