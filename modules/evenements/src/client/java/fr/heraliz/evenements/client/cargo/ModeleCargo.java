package fr.heraliz.evenements.client.cargo;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.platform.TextureUtil;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexFormat;
import fr.heraliz.evenements.HeralizEvenements;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;
import org.lwjgl.opengl.EXTTextureCompressionS3TC;
import org.lwjgl.opengl.GL;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL12;
import org.lwjgl.opengl.GL13;
import org.lwjgl.opengl.GL15;
import org.lwjgl.opengl.GL30;
import org.lwjgl.opengl.GL46;
import org.lwjgl.system.MemoryUtil;

import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;
import java.util.Queue;
import java.util.concurrent.CompletableFuture;

/**
 * Le dessin du cargo ({@code assets/heraliz_evenements/cargo/}, écrit par {@code outils/cargo/fabriquer.py}) : sommets dans des tampons du GPU, des images déjà
 * compressées pour la carte graphique (rien à décoder), et l'image d'éclairage. Lu en arrière-plan à l'annonce d'un cargo, envoyé à la carte graphique un morceau par image, oublié quand il
 * est parti : rien en mémoire hors événement.
 */
final class ModeleCargo {
    static final int MATIERE = 0, DECALQUE = 1, VERRE = 2, LUMIERE = 3;

    /** Un sommet du fichier est rangé comme ceux des blocs de Minecraft (place, couleur, image, éclairage, normale) : envoyé tel quel. */
    private static final int OCTETS = 32;

    /** Un morceau du navire : sa partie (« dehors », « details », « cale1 »…), son genre, sa boîte (repère du navire), et ses sommets à la carte graphique. */
    static final class Morceau {
        final String partie;
        final int genre;
        /** Dessiné quand l'oeil est entre ces deux distances de sa boîte (blocs). */
        final float portee, loin;
        /** Partie de la version simple, vue de loin. */
        final boolean lointain;
        final float[] boite;
        private final int sommets;
        private int vao, vbo;

        Morceau(String partie, int genre, float portee, float loin, float[] boite, int sommets) {
            this.partie = partie;
            this.genre = genre;
            this.portee = portee;
            this.loin = loin;
            this.lointain = partie.equals("loin");
            this.boite = boite;
            this.sommets = sommets;
        }

        void envoyer(ByteBuffer b) {
            BufferUploader.invalidate();
            vao = GlStateManager._glGenVertexArrays();
            vbo = GlStateManager._glGenBuffers();
            GlStateManager._glBindVertexArray(vao);
            GlStateManager._glBindBuffer(GL15.GL_ARRAY_BUFFER, vbo);
            GL15.glBufferData(GL15.GL_ARRAY_BUFFER, b, GL15.GL_STATIC_DRAW);
            DefaultVertexFormat.BLOCK.setupBufferState();
            RenderSystem.getSequentialBuffer(VertexFormat.Mode.QUADS).bind(sommets / 4 * 6);
            GlStateManager._glBindVertexArray(0);
            GlStateManager._glBindBuffer(GL15.GL_ARRAY_BUFFER, 0);
        }

        /** Dessine (le programme de dessin est déjà en place). */
        void dessiner() {
            if (vao == 0) return;
            GlStateManager._glBindVertexArray(vao);
            RenderSystem.AutoStorageIndexBuffer ix = RenderSystem.getSequentialBuffer(VertexFormat.Mode.QUADS);
            ix.bind(sommets / 4 * 6);                                 // la suite commune a pu grandir ou changer de sorte
            GlStateManager._drawElements(GL11.GL_TRIANGLES, sommets / 4 * 6, ix.type().asGLType, 0L);
        }

        int faces() {
            return sommets / 4;
        }

        void fermer() {
            if (vao != 0) GlStateManager._glDeleteVertexArrays(vao);
            if (vbo != 0) GlStateManager._glDeleteBuffers(vbo);
            vao = vbo = 0;
        }
    }

    final List<Morceau> morceaux = new ArrayList<>();
    /** À partir de cette distance du navire, seule sa version simple se dessine (blocs). */
    float lointain = 1e9f;
    /** Images : matière du bord, transparences (verre, inscriptions, coulures), relief et brillance, éclairage. */
    int couleur, voile, matiere, eclairage, largeurE = 1, hauteurE = 1;
    private final Queue<Runnable> envois = new ArrayDeque<>();
    private CompletableFuture<?> lecture;
    private volatile boolean lu;
    private boolean pret, vide;

    /** Prêt à dessiner. */
    boolean pret() {
        return pret;
    }

    /** Lance la lecture en arrière-plan. */
    void charger() {
        if (lecture != null) return;
        lecture = CompletableFuture.runAsync(() -> {
            try {
                lireNavire();
                lireImage("couleur.bin", 0);
                lireImage("matiere.bin", 1);
                lireImage("eclairage.bin", 2);
                lireImage("voile.bin", 3);
                lu = true;
            } catch (IOException | RuntimeException e) {
                HeralizEvenements.LOG.error("[cargo] navire illisible : il ne sera pas dessine", e);
            }
        }, Util.backgroundExecutor());
    }

    /** Un envoi à la carte graphique par image, au plus. Fil d'affichage. */
    void avancer() {
        if (pret || vide || !lu) return;
        Runnable r;
        synchronized (envois) {
            r = envois.poll();
        }
        if (r != null) r.run();
        else pret = true;
    }

    private static ByteBuffer fichier(String nom) throws IOException {
        ResourceLocation rl = new ResourceLocation(HeralizEvenements.MODID, "cargo/" + nom);
        try (InputStream in = Minecraft.getInstance().getResourceManager().open(rl); InputStream z = new java.util.zip.GZIPInputStream(in, 1 << 16)) {
            byte[] b = z.readAllBytes();
            ByteBuffer d = MemoryUtil.memAlloc(b.length).order(ByteOrder.LITTLE_ENDIAN);
            d.put(b).flip();
            return d;
        }
    }

    private void envoyer(Runnable r) {
        synchronized (envois) {
            envois.add(r);
        }
    }

    // ------------------------------------------------------------------ sommets
    private void lireNavire() throws IOException {
        ByteBuffer b = fichier("navire.bin");
        try {
            morceaux.clear();
            if (b.getInt() != 0x314E5A48) throw new IOException("pas un navire HZN1");
            int n = b.getInt();
            for (int k = 0; k < n; k++) {
                byte[] nom = new byte[b.get() & 255];
                b.get(nom);
                int genre = b.get();
                float portee = b.getFloat(), loin = b.getFloat();
                float[] boite = new float[6];
                for (int i = 0; i < 6; i++) boite[i] = b.getFloat();
                int nv = b.getInt(), debut = b.position();
                Morceau m = new Morceau(new String(nom, StandardCharsets.UTF_8), genre, portee, loin, boite, nv);
                b.position(debut + nv * OCTETS);
                morceaux.add(m);
                if (m.lointain) lointain = m.portee;
                envoyer(() -> {
                    if (!vide) m.envoyer(b.duplicate().order(ByteOrder.LITTLE_ENDIAN).position(debut).limit(debut + nv * OCTETS));
                });
            }
        } catch (IOException | RuntimeException e) {
            MemoryUtil.memFree(b);
            throw e;
        }
        envoyer(() -> MemoryUtil.memFree(b));
    }

    // ------------------------------------------------------------------ images
    /** Format : « HZI1 », sorte (0 : points de 4 octets, 1 : DXT1, 2 : DXT5), largeur, hauteur, nombre de réductions, puis chaque réduction. */
    private void lireImage(String nom, int laquelle) throws IOException {
        ByteBuffer b = fichier(nom);
        if (b.getInt() != 0x31495A48) {
            MemoryUtil.memFree(b);
            throw new IOException("pas une image HZI1 : " + nom);
        }
        int sorte = b.getInt(), l = b.getInt(), h = b.getInt(), n = b.getInt();
        envoyer(() -> {
            try {
                if (!vide) poser(b, sorte, l, h, n, laquelle);
            } finally {
                MemoryUtil.memFree(b);
            }
        });
    }

    private void poser(ByteBuffer b, int sorte, int l, int h, int n, int laquelle) {
        int id = TextureUtil.generateTextureId();
        GlStateManager._bindTexture(id);
        GL11.glPixelStorei(GL11.GL_UNPACK_ALIGNMENT, 1);
        GL11.glPixelStorei(GL11.GL_UNPACK_ROW_LENGTH, 0);
        GL11.glPixelStorei(GL11.GL_UNPACK_SKIP_PIXELS, 0);
        GL11.glPixelStorei(GL11.GL_UNPACK_SKIP_ROWS, 0);
        boolean compresse = sorte != 0 && GL.getCapabilities().GL_EXT_texture_compression_s3tc;
        int w = l, t = h, p = b.position();
        for (int k = 0; k < n; k++) {
            int taille = sorte == 0 ? w * t * 4 : (w + 3) / 4 * ((t + 3) / 4) * (sorte == 1 ? 8 : 16);
            ByteBuffer q = b.duplicate().order(ByteOrder.LITTLE_ENDIAN);
            q.position(p).limit(p + taille);
            if (compresse) {
                GL13.glCompressedTexImage2D(GL11.GL_TEXTURE_2D, k, sorte == 1 ? EXTTextureCompressionS3TC.GL_COMPRESSED_RGBA_S3TC_DXT1_EXT : EXTTextureCompressionS3TC.GL_COMPRESSED_RGBA_S3TC_DXT5_EXT,
                        w, t, 0, q);
            } else if (sorte == 0) {
                GL11.glTexImage2D(GL11.GL_TEXTURE_2D, k, GL11.GL_RGBA8, w, t, 0, GL11.GL_RGBA, GL11.GL_UNSIGNED_BYTE, q);
            } else {                                                  // carte graphique sans ce format : décodé ici
                ByteBuffer d = decoder(q, w, t, sorte == 2);
                GL11.glTexImage2D(GL11.GL_TEXTURE_2D, k, GL11.GL_RGBA8, w, t, 0, GL11.GL_RGBA, GL11.GL_UNSIGNED_BYTE, d);
                MemoryUtil.memFree(d);
            }
            p += taille;
            w = Math.max(1, w / 2);
            t = Math.max(1, t / 2);
        }
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL12.GL_TEXTURE_MAX_LEVEL, n - 1);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MIN_FILTER, n > 1 ? GL11.GL_LINEAR_MIPMAP_LINEAR : GL11.GL_LINEAR);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MAG_FILTER, GL11.GL_LINEAR);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_WRAP_S, GL12.GL_CLAMP_TO_EDGE);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_WRAP_T, GL12.GL_CLAMP_TO_EDGE);
        if (n > 1 && GL.getCapabilities().GL_EXT_texture_filter_anisotropic) {
            GL30.glTexParameterf(GL11.GL_TEXTURE_2D, GL46.GL_TEXTURE_MAX_ANISOTROPY, Math.min(4f, GL11.glGetFloat(GL46.GL_MAX_TEXTURE_MAX_ANISOTROPY)));
        }
        GlStateManager._bindTexture(0);
        if (laquelle == 0) couleur = id;
        else if (laquelle == 1) matiere = id;
        else if (laquelle == 3) voile = id;
        else {
            eclairage = id;
            largeurE = l;
            hauteurE = h;
        }
    }

    private static ByteBuffer decoder(ByteBuffer q, int w, int h, boolean dxt5) {
        ByteBuffer d = MemoryUtil.memAlloc(w * h * 4);
        int[] c = new int[4], a = new int[8];
        int p = q.position();
        for (int y = 0; y < h; y += 4) {
            for (int x = 0; x < w; x += 4) {
                long bits = 0;
                if (dxt5) {
                    int a0 = q.get(p) & 255, a1 = q.get(p + 1) & 255;
                    a[0] = a0;
                    a[1] = a1;
                    for (int i = 2; i < 8; i++) a[i] = a0 > a1 ? ((8 - i) * a0 + (i - 1) * a1) / 7 : i < 6 ? ((6 - i) * a0 + (i - 1) * a1) / 5 : i == 6 ? 0 : 255;
                    for (int i = 0; i < 6; i++) bits |= (long) (q.get(p + 2 + i) & 255) << 8 * i;
                    p += 8;
                }
                int c0 = q.getShort(p) & 0xFFFF, c1 = q.getShort(p + 2) & 0xFFFF, ix = q.getInt(p + 4);
                p += 8;
                c[0] = rvb(c0);
                c[1] = rvb(c1);
                boolean quatre = dxt5 || c0 > c1;
                c[2] = quatre ? melange(c[0], c[1], 2, 1) : melange(c[0], c[1], 1, 1);
                c[3] = quatre ? melange(c[0], c[1], 1, 2) : 0;
                for (int j = 0; j < 4; j++) {
                    for (int i = 0; i < 4; i++) {
                        int n = j * 4 + i, k = ix >>> 2 * n & 3;
                        if (x + i >= w || y + j >= h) continue;
                        int o = ((y + j) * w + x + i) * 4;
                        d.put(o, (byte) (c[k] >> 16)).put(o + 1, (byte) (c[k] >> 8)).put(o + 2, (byte) c[k])
                                .put(o + 3, (byte) (dxt5 ? a[(int) (bits >>> 3 * n & 7)] : !quatre && k == 3 ? 0 : 255));
                    }
                }
            }
        }
        return d;
    }

    private static int rvb(int c) {
        return (c >> 11 & 31) * 255 / 31 << 16 | (c >> 5 & 63) * 255 / 63 << 8 | (c & 31) * 255 / 31;
    }

    private static int melange(int a, int b, int x, int y) {
        int s = x + y;
        return ((a >> 16 & 255) * x + (b >> 16 & 255) * y) / s << 16 | ((a >> 8 & 255) * x + (b >> 8 & 255) * y) / s << 8 | ((a & 255) * x + (b & 255) * y) / s;
    }

    /** Le cargo est parti : tout est rendu. Fil d'affichage. */
    void vider() {
        vide = true;
        pret = false;
        Runnable r;
        while (true) {
            synchronized (envois) {
                r = envois.poll();
            }
            if (r == null) break;
            r.run();
        }
        for (Morceau m : morceaux) m.fermer();
        morceaux.clear();
        for (int id : new int[]{couleur, voile, matiere, eclairage}) if (id != 0) TextureUtil.releaseTextureId(id);
        couleur = voile = matiere = eclairage = 0;
    }

    /** Encore en lecture : à rappeler plus tard pour finir de vider. */
    boolean enLecture() {
        return lecture != null && !lecture.isDone();
    }
}
