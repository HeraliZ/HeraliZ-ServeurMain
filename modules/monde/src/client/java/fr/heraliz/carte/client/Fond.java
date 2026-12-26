package fr.heraliz.carte.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.platform.TextureUtil;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import fr.heraliz.carte.HeralizCarte;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.server.packs.resources.ResourceManager;
import org.joml.Matrix4f;

import javax.annotation.Nullable;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.CompletableFuture;

/**
 * Le fond de la carte : l'île vue du ciel, un point par bloc, refaite par outils/carte_monde.py et rangée dans le jar joueur
 * (assets/heraliz_carte/carte/ : carte.json, tuiles de 512 points et apercu.png, la même vue réduite). Absent tant que l'outil n'a pas été lancé : l'écran
 * montre alors un fond neutre et un message.
 * <ul>
 *   <li>Carte fermée, rien en mémoire (24/12) : tout est lu à l'ouverture et libéré à la fermeture.</li>
 *   <li>De loin, l'aperçu seul ; de près, les tuiles qu'on voit par-dessus ({@value #TUILES_MAX} au plus, environ 1 Mo chacune), l'aperçu en attendant.</li>
 *   <li>Images lues sur un fil à part, {@value #ENVOIS} au plus envoyées à la carte graphique par image affichée : pas d'à-coup en se déplaçant.</li>
 * </ul>
 */
final class Fond {
    private Fond() {
    }

    /** Ce que dit carte.json : monde, emprise en blocs, blocs par point, découpage en tuiles, blocs par point de l'aperçu (0 : pas d'aperçu). */
    record Info(ResourceLocation dimension, int x0, int z0, int largeur, int hauteur, int blocsParPixel, int pixelsL, int pixelsH,
                int tuile, int colonnes, int lignes, int apercu, @Nullable int[] bordure) {
    }

    /** Points de l'écran par bloc à partir desquels les tuiles servent, si elles tiennent dans {@link #TUILES_MAX}. */
    private static final double SEUIL = 0.6;
    private static final int TUILES_MAX = 48, LECTURES = 6, ENVOIS = 2, CLE_APERCU = -1;
    private static final ResourceLocation JSON = HeralizCarte.id("carte/carte.json"), APERCU = HeralizCarte.id("carte/apercu.png");

    /** Une image du fond : en lecture, puis dans la carte graphique (id), ou absente du jar (id 0, sans lecture). */
    private static final class Image {
        @Nullable
        CompletableFuture<NativeImage> lecture;
        int id;
        long vue;
    }

    @Nullable
    private static Info info;
    private static boolean lu;
    private static final Map<Integer, Image> IMAGES = new HashMap<>();
    private static long numero;
    private static int envois;

    @Nullable
    static Info info() {
        if (!lu) {
            lu = true;
            info = lire();
        }
        return info;
    }

    /**
     * Rectangle (x1, z1, x2, z2) de la clé « bordure » de carte.json (écrite par outils/carte_monde.py : bordure du
     * monde, ou rectangle donné) ; null si absente ou fausse.
     */
    @Nullable
    private static int[] bordure(JsonObject o) {
        if (!o.has("bordure") || !o.get("bordure").isJsonArray()) return null;
        JsonArray a = o.getAsJsonArray("bordure");
        if (a.size() != 4) return null;
        int x1 = a.get(0).getAsInt(), z1 = a.get(1).getAsInt(), x2 = a.get(2).getAsInt(), z2 = a.get(3).getAsInt();
        if (x2 <= x1 || z2 <= z1) return null;
        return new int[]{x1, z1, x2, z2};
    }

    @Nullable
    private static Info lire() {
        try {
            Optional<Resource> r = Minecraft.getInstance().getResourceManager().getResource(JSON);
            if (r.isEmpty()) return null;
            JsonObject o;
            try (Reader in = new InputStreamReader(r.get().open(), StandardCharsets.UTF_8)) {
                o = JsonParser.parseReader(in).getAsJsonObject();
            }
            ResourceLocation dim = ResourceLocation.tryParse(o.has("dimension") ? o.get("dimension").getAsString() : "minecraft:overworld");
            Info i = new Info(dim == null ? new ResourceLocation("minecraft", "overworld") : dim, o.get("x0").getAsInt(), o.get("z0").getAsInt(),
                    o.get("largeur").getAsInt(), o.get("hauteur").getAsInt(), Math.max(1, o.get("blocsParPixel").getAsInt()),
                    o.get("pixelsLargeur").getAsInt(), o.get("pixelsHauteur").getAsInt(), Math.max(16, o.get("tuile").getAsInt()),
                    o.get("colonnes").getAsInt(), o.get("lignes").getAsInt(), o.has("apercu") ? o.get("apercu").getAsInt() : 0, bordure(o));
            if (i.largeur() <= 0 || i.hauteur() <= 0 || i.colonnes() <= 0 || i.lignes() <= 0) return null;
            return i;
        } catch (Exception ex) {
            HeralizCarte.LOG.warn("[carte] carte.json illisible : fond de carte coupé ({})", ex.toString());
            return null;
        }
    }

    /** L'image de cette clé si elle est prête à dessiner ; sinon sa lecture est demandée (une image à la fois par clé). */
    @Nullable
    private static Image image(int cle, ResourceLocation rl) {
        Image i = IMAGES.get(cle);
        if (i == null) {
            int enCours = 0;
            for (Image q : IMAGES.values()) if (q.lecture != null) enCours++;
            if (enCours >= LECTURES) return null;
            i = new Image();
            ResourceManager rm = Minecraft.getInstance().getResourceManager();
            i.lecture = CompletableFuture.supplyAsync(() -> {
                try (InputStream in = rm.open(rl)) {
                    return NativeImage.read(in);
                } catch (Exception e) {
                    HeralizCarte.LOG.warn("[carte] image {} illisible ({})", rl, e.toString());
                    return null;
                }
            }, Util.backgroundExecutor());
            IMAGES.put(cle, i);
        }
        i.vue = numero;
        if (i.lecture != null && i.lecture.isDone() && envois < ENVOIS) {
            NativeImage n = i.lecture.getNow(null);
            i.lecture = null;
            if (n != null) {
                envois++;
                i.id = TextureUtil.generateTextureId();
                TextureUtil.prepareImage(i.id, n.getWidth(), n.getHeight());
                n.upload(0, 0, 0, 0, 0, n.getWidth(), n.getHeight(), false, true, false, true);
            }
        }
        return i.id != 0 ? i : null;
    }

    /**
     * Dessine la vue. (ox, oy) : point de l'écran où tombe le monde (cx, cz) ; k : unités d'interface par bloc. Filtrage lisse quand l'image est réduite,
     * net (blocs bien carrés) quand on zoome.
     */
    static void dessiner(GuiGraphics g, Info f, float ox, float oy, double cx, double cz, float k, int largeur, int hauteur) {
        g.flush();
        numero++;
        envois = 0;
        double ecran = Minecraft.getInstance().getWindow().getGuiScale();
        float t = f.tuile() * f.blocsParPixel() * k;
        float gauche = (float) (ox + (f.x0() - cx) * k), haut = (float) (oy + (f.z0() - cz) * k);
        int i0 = Math.max(0, (int) Math.floor(-gauche / t)), i1 = Math.min(f.colonnes() - 1, (int) Math.floor((largeur - gauche) / t));
        int j0 = Math.max(0, (int) Math.floor(-haut / t)), j1 = Math.min(f.lignes() - 1, (int) Math.floor((hauteur - haut) / t));
        boolean pres = f.apercu() == 0 || k * ecran >= SEUIL && (i1 - i0 + 1) * (j1 - j0 + 1) <= TUILES_MAX;
        boolean manque = !pres;
        if (pres) {
            for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) manque |= image(j * f.colonnes() + i, tuile(i, j)) == null;
        }
        RenderSystem.disableBlend();
        RenderSystem.setShader(GameRenderer::getPositionTexShader);
        Matrix4f m = g.pose().last().pose();
        if (f.apercu() > 0) {
            // gardé pendant toute l'ouverture : il montre l'île dès qu'une tuile manque
            Image a = image(CLE_APERCU, APERCU);
            if (a != null && manque) {
                float lx = -Math.floorDiv(-f.largeur(), f.apercu()) * f.apercu() * k, lz = -Math.floorDiv(-f.hauteur(), f.apercu()) * f.apercu() * k;
                quad(m, a.id, f.apercu() * k * ecran < 2.0, gauche, haut, gauche + lx, haut + lz);
            }
        }
        if (pres) {
            boolean lisse = f.blocsParPixel() * k * ecran < 2.0;
            for (int j = j0; j <= j1; j++) {
                for (int i = i0; i <= i1; i++) {
                    Image q = IMAGES.get(j * f.colonnes() + i);
                    if (q == null || q.id == 0) continue;
                    float x = gauche + i * t, y = haut + j * t;
                    quad(m, q.id, lisse, x, y, Math.min(x + t, gauche + f.pixelsL() * f.blocsParPixel() * k), Math.min(y + t, haut + f.pixelsH() * f.blocsParPixel() * k));
                }
            }
        }
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        alleger();
    }

    private static ResourceLocation tuile(int i, int j) {
        return HeralizCarte.id("carte/satellite_" + i + "_" + j + ".png");
    }

    private static void quad(Matrix4f m, int id, boolean lisse, float x0, float y0, float x1, float y1) {
        RenderSystem.bindTexture(id);
        int filtre = lisse ? org.lwjgl.opengl.GL11.GL_LINEAR : org.lwjgl.opengl.GL11.GL_NEAREST;
        RenderSystem.texParameter(org.lwjgl.opengl.GL11.GL_TEXTURE_2D, org.lwjgl.opengl.GL11.GL_TEXTURE_MIN_FILTER, filtre);
        RenderSystem.texParameter(org.lwjgl.opengl.GL11.GL_TEXTURE_2D, org.lwjgl.opengl.GL11.GL_TEXTURE_MAG_FILTER, filtre);
        RenderSystem.setShaderTexture(0, id);
        BufferBuilder b = Tesselator.getInstance().getBuilder();
        b.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX);
        b.vertex(m, x0, y1, 0).uv(0, 1).endVertex();
        b.vertex(m, x1, y1, 0).uv(1, 1).endVertex();
        b.vertex(m, x1, y0, 0).uv(1, 0).endVertex();
        b.vertex(m, x0, y0, 0).uv(0, 0).endVertex();
        BufferUploader.drawWithShader(b.end());
    }

    /** Trop de tuiles gardées : la plus anciennement vue s'en va (une par image affichée suffit). */
    private static void alleger() {
        if (IMAGES.size() <= TUILES_MAX + 1) return;
        Integer vieille = null;
        long vue = numero;
        for (Map.Entry<Integer, Image> e : IMAGES.entrySet()) {
            if (e.getKey() != CLE_APERCU && e.getValue().vue < vue) {
                vue = e.getValue().vue;
                vieille = e.getKey();
            }
        }
        if (vieille != null) liberer(IMAGES.remove(vieille));
    }

    private static void liberer(Image i) {
        if (i.lecture != null) i.lecture.thenAccept(n -> {
            if (n != null) n.close();
        });
        if (i.id != 0) TextureUtil.releaseTextureId(i.id);
    }

    /** Fermeture de la carte : tout est rendu à la carte graphique. */
    static void fermer() {
        for (Iterator<Image> it = IMAGES.values().iterator(); it.hasNext(); it.remove()) liberer(it.next());
    }

    /** Déconnexion ou rechargement des ressources : images libérées, carte.json relu à la prochaine ouverture. */
    static void oublier() {
        fermer();
        lu = false;
        info = null;
    }

    /** Images du fond en mémoire graphique, en octets (essais dans le vrai jeu : HeraliZ Capture). */
    static long octets() {
        Info f = info;
        if (f == null) return 0;
        long n = 0;
        for (Map.Entry<Integer, Image> e : IMAGES.entrySet()) {
            if (e.getValue().id == 0) continue;
            int c = e.getKey();
            n += c == CLE_APERCU ? 4L * -Math.floorDiv(-f.largeur(), f.apercu()) * -Math.floorDiv(-f.hauteur(), f.apercu())
                    : 4L * Math.min(f.tuile(), f.pixelsL() - c % f.colonnes() * f.tuile()) * Math.min(f.tuile(), f.pixelsH() - c / f.colonnes() * f.tuile());
        }
        return n;
    }
}
