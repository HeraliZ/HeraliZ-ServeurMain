package fr.heraliz.evenements.client.cargo;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.platform.TextureUtil;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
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
import org.lwjgl.system.MemoryUtil;

import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.util.ArrayDeque;
import java.util.Queue;
import java.util.concurrent.CompletableFuture;

/**
 * Le dessin du cargo ({@code assets/heraliz_evenements/cargo/}, écrit par {@code outils/cargo/fabriquer.py}) : tous ses sommets dans un seul tampon du GPU, des images déjà compressées pour la
 * carte graphique (rien à décoder), et l'image d'éclairage. Lu en arrière-plan à l'annonce d'un cargo, envoyé à la carte graphique petit à petit, oublié quand il est parti : rien en mémoire
 * hors événement.
 * <p>
 * Ce qui coûte est la peinture, pas le nombre de faces (26/12 : 240 ms par image en cabine, chaque point peint trois fois). Alors {@link #choisir} ne garde que les paquets de faces qui se voient
 * d'où l'on est (table de {@link VuesCargo}, calculée d'avance), jette les faces tournées de l'autre côté, et range le reste du plus proche au plus loin : chaque point n'est peint qu'une fois.
 * La liste n'est refaite que quand l'oeil a bougé d'un demi-bloc.
 */
final class ModeleCargo {
    /** Ce qui se dessine à part : plein, images trouées, inscriptions, vitres (dans cet ordre dans la liste des faces). */
    static final int PLEIN = 0, TROUE = 1, INSCRIPTION = 2, VITRE = 3;
    /** Genres du fichier, dans l'ordre ci-dessus. */
    private static final int[] GENRES = {0, 4, 1, 2};

    /** Un sommet du fichier est rangé comme ceux des blocs de Minecraft (place, couleur, image, éclairage, normale) : envoyé tel quel. */
    private static final int OCTETS = 32;
    /** La liste des faces est refaite quand l'oeil a bougé d'autant (blocs) ; une face n'est jetée que si elle tourne le dos à toute cette marge. */
    private static final double PAS = 0.5;
    /** Rangement du plus proche au plus loin : tranches d'un cinquième de bloc (d'un bloc pour la version simple). */
    private static final int TRANCHES = 1200;
    /** Le navire entier, dans son repère. */
    static final float[] NAVIRE = {-55, -7, -9, 55, 24, 9};

    // parties : quand l'oeil est entre ces deux distances de leur boîte, là où la table des vues ne dit rien
    private float[] partieDe, partieA;
    private float[][] partieBoite;
    private int details = -1, loin = -1;
    // paquets de faces voisines
    private int nPaquets, nFaces;
    private byte[] paquetPartie, paquetSorte;
    private int[] paquetPremier, paquetNombre;
    private float[][] paquetBoite;
    /** Par face : milieu, puis plan (normale, distance). */
    private float[] faces;
    private VuesCargo vues;
    // liste des faces à dessiner
    private int[] gardees, tranche;
    private final int[] debuts = new int[4 * TRANCHES + 1];
    private boolean[] partieVue;
    private ByteBuffer indices;
    private final int[] debut = new int[4], nombre = new int[4];
    private double cx = 1e9, cy, cz;
    private int liste = Integer.MIN_VALUE;
    private int vao, vbo, ibo;

    /** Images : matière du bord, transparences (verre, inscriptions, coulures), éclairage. */
    int couleur, voile, eclairage, largeurE = 1, hauteurE = 1;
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
                vues = VuesCargo.lire(nPaquets);
                lireImage("couleur.bin", 0);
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

    static ByteBuffer fichier(String nom) throws IOException {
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
    /** « HZN2 » : parties, paquets, puis quatre sommets par face. */
    private void lireNavire() throws IOException {
        ByteBuffer b = fichier("navire.bin");
        try {
            if (b.getInt() != 0x324E5A48) throw new IOException("pas un navire HZN2");
            int np = b.getInt();
            nPaquets = b.getInt();
            nFaces = b.getInt();
            partieDe = new float[np];
            partieA = new float[np];
            partieBoite = new float[np][6];
            partieVue = new boolean[np];
            for (int k = 0; k < np; k++) {
                byte[] nom = new byte[b.get() & 255];
                b.get(nom);
                String s = new String(nom, StandardCharsets.UTF_8);
                if (s.equals("details")) details = k;
                if (s.equals("loin")) loin = k;
                partieDe[k] = b.getFloat();
                partieA[k] = b.getFloat();
                for (int i = 0; i < 6; i++) partieBoite[k][i] = b.getFloat();
            }
            paquetPartie = new byte[nPaquets];
            paquetSorte = new byte[nPaquets];
            paquetPremier = new int[nPaquets];
            paquetNombre = new int[nPaquets];
            paquetBoite = new float[nPaquets][6];
            for (int k = 0; k < nPaquets; k++) {
                paquetPartie[k] = b.get();
                int genre = b.get();
                for (int i = 0; i < 4; i++) if (GENRES[i] == genre) paquetSorte[k] = (byte) i;
                paquetNombre[k] = b.getShort() & 0xFFFF;
                paquetPremier[k] = b.getInt();
                for (int i = 0; i < 6; i++) paquetBoite[k][i] = b.getFloat();
            }
            int o = b.position();
            if (b.remaining() != nFaces * 4 * OCTETS) throw new IOException("navire coupé");
            faces = new float[nFaces * 7];
            float[] p = new float[12];
            for (int f = 0; f < nFaces; f++) {
                for (int i = 0; i < 12; i++) p[i] = b.getFloat(o + (f * 4 + i / 3) * OCTETS + i % 3 * 4);
                float ax = p[6] - p[0], ay = p[7] - p[1], az = p[8] - p[2], bx = p[9] - p[3], by = p[10] - p[4], bz = p[11] - p[5];
                float nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx, l = Math.max(1e-9f, (float) Math.sqrt(nx * nx + ny * ny + nz * nz));
                for (int i = 0; i < 3; i++) faces[f * 7 + i] = (p[i] + p[3 + i] + p[6 + i] + p[9 + i]) / 4;
                faces[f * 7 + 3] = nx / l;
                faces[f * 7 + 4] = ny / l;
                faces[f * 7 + 5] = nz / l;
                faces[f * 7 + 6] = (nx * p[0] + ny * p[1] + nz * p[2]) / l;
            }
            gardees = new int[nFaces];
            tranche = new int[nFaces];
            indices = MemoryUtil.memAlloc(nFaces * 24).order(ByteOrder.nativeOrder());
            envoyer(() -> {
                if (!vide) poserSommets(b.duplicate().order(ByteOrder.LITTLE_ENDIAN).position(o));
                MemoryUtil.memFree(b);
            });
        } catch (IOException | RuntimeException e) {
            MemoryUtil.memFree(b);
            throw e;
        }
    }

    private void poserSommets(ByteBuffer b) {
        BufferUploader.invalidate();
        vao = GlStateManager._glGenVertexArrays();
        vbo = GlStateManager._glGenBuffers();
        ibo = GlStateManager._glGenBuffers();
        GlStateManager._glBindVertexArray(vao);
        GlStateManager._glBindBuffer(GL15.GL_ARRAY_BUFFER, vbo);
        GL15.glBufferData(GL15.GL_ARRAY_BUFFER, b, GL15.GL_STATIC_DRAW);
        DefaultVertexFormat.BLOCK.setupBufferState();
        GlStateManager._glBindBuffer(GL15.GL_ELEMENT_ARRAY_BUFFER, ibo);
        GlStateManager._glBindVertexArray(0);
        GlStateManager._glBindBuffer(GL15.GL_ARRAY_BUFFER, 0);
        GlStateManager._glBindBuffer(GL15.GL_ELEMENT_ARRAY_BUFFER, 0);
    }

    /**
     * Les faces à dessiner pour un oeil à cette place (repère du navire). De loin : la version simple. À bord : ce que la table donne pour cette case. Ailleurs (à l'eau, en l'air) : d'après les
     * distances. Rien n'est refait tant que l'oeil n'a pas bougé d'un demi-bloc.
     */
    void choisir(double x, double y, double z) {
        boolean simple = loin >= 0 && ecart(NAVIRE, x, y, z) >= partieDe[loin];
        int l = simple ? -2 : vues == null ? -1 : vues.liste(x, y, z);
        double dx = x - cx, dy = y - cy, dz = z - cz;
        if (l == liste && dx * dx + dy * dy + dz * dz < PAS * PAS) return;
        liste = l;
        cx = x;
        cy = y;
        cz = z;
        if (l < 0) for (int p = 0; p < partieVue.length; p++) {
            double e = p == loin ? 0 : ecart(partieBoite[p], x, y, z);
            partieVue[p] = simple ? p == loin : p != loin && e >= partieDe[p] && e < partieA[p];
        }
        int n = 0, finesse = simple ? 1 : 5;
        java.util.Arrays.fill(debuts, 0);
        float fx = (float) x, fy = (float) y, fz = (float) z, marge = (float) -PAS - 0.1f;
        for (int k = 0; k < nPaquets; k++) {
            int p = paquetPartie[k];
            if (l >= 0 ? !vues.vu(l, k) : !partieVue[p] || p == details && ecart(paquetBoite[k], x, y, z) >= partieA[p]) continue;
            int sorte = paquetSorte[k];
            for (int f = paquetPremier[k], fin = f + paquetNombre[k]; f < fin; f++) {
                int i = f * 7;
                if (sorte != VITRE && faces[i + 3] * fx + faces[i + 4] * fy + faces[i + 5] * fz - faces[i + 6] < marge) continue;
                float ex = faces[i] - fx, ey = faces[i + 1] - fy, ez = faces[i + 2] - fz;
                int t = Math.min(TRANCHES - 1, (int) (Math.sqrt(ex * ex + ey * ey + ez * ez) * finesse));
                if (sorte == VITRE) t = TRANCHES - 1 - t;             // les vitres : du plus loin au plus proche
                t += sorte * TRANCHES;
                gardees[n] = f;
                tranche[n++] = t;
                debuts[t + 1]++;
            }
        }
        for (int t = 0; t < 4 * TRANCHES; t++) debuts[t + 1] += debuts[t];
        for (int s = 0; s < 4; s++) {
            debut[s] = debuts[s * TRANCHES];
            nombre[s] = debuts[(s + 1) * TRANCHES] - debut[s];
        }
        for (int i = 0; i < n; i++) {
            int o = debuts[tranche[i]]++ * 24, v = gardees[i] * 4;
            indices.putInt(o, v).putInt(o + 4, v + 1).putInt(o + 8, v + 2).putInt(o + 12, v + 2).putInt(o + 16, v + 3).putInt(o + 20, v);
        }
        GlStateManager._glBindVertexArray(vao);
        GlStateManager._glBindBuffer(GL15.GL_ELEMENT_ARRAY_BUFFER, ibo);
        GL15.glBufferData(GL15.GL_ELEMENT_ARRAY_BUFFER, indices.slice(0, n * 24), GL15.GL_DYNAMIC_DRAW);
        GlStateManager._glBindVertexArray(0);
    }

    /** Dessine les faces choisies de cette sorte (le programme de dessin est déjà en place) ; rend leur nombre. */
    int dessiner(int sorte) {
        if (vao == 0 || nombre[sorte] == 0) return 0;
        GlStateManager._glBindVertexArray(vao);
        GlStateManager._drawElements(GL11.GL_TRIANGLES, nombre[sorte] * 6, GL11.GL_UNSIGNED_INT, debut[sorte] * 24L);
        return nombre[sorte];
    }

    /** Distance de l'oeil à une boîte (repère du navire). */
    static double ecart(float[] b, double x, double y, double z) {
        double dx = Math.max(0, Math.max(b[0] - x, x - b[3])), dy = Math.max(0, Math.max(b[1] - y, y - b[4])), dz = Math.max(0, Math.max(b[2] - z, z - b[5]));
        return Math.sqrt(dx * dx + dy * dy + dz * dz);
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
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MIN_FILTER, n > 1 ? GL11.GL_LINEAR_MIPMAP_NEAREST : GL11.GL_LINEAR);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MAG_FILTER, GL11.GL_LINEAR);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_WRAP_S, GL12.GL_CLAMP_TO_EDGE);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_WRAP_T, GL12.GL_CLAMP_TO_EDGE);
        GlStateManager._bindTexture(0);
        if (laquelle == 0) couleur = id;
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
        if (vao != 0) GlStateManager._glDeleteVertexArrays(vao);
        if (vbo != 0) GlStateManager._glDeleteBuffers(vbo);
        if (ibo != 0) GlStateManager._glDeleteBuffers(ibo);
        vao = vbo = ibo = 0;
        if (indices != null) MemoryUtil.memFree(indices);
        indices = null;
        for (int id : new int[]{couleur, voile, eclairage}) if (id != 0) TextureUtil.releaseTextureId(id);
        couleur = voile = eclairage = 0;
    }

    /** Encore en lecture : à rappeler plus tard pour finir de vider. */
    boolean enLecture() {
        return lecture != null && !lecture.isDone();
    }
}
