package fr.heralisz.camo.client.maillage;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import com.mojang.logging.LogUtils;
import net.minecraft.client.renderer.RenderType;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.lwjgl.BufferUtils;
import org.lwjgl.opengl.GL;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL14;
import org.lwjgl.opengl.GL15;
import org.lwjgl.opengl.GL20;
import org.lwjgl.opengl.GL30;
import org.lwjgl.opengl.GL31;
import org.lwjgl.opengl.GL32;
import org.lwjgl.system.MemoryUtil;
import org.slf4j.Logger;

import javax.annotation.Nullable;
import java.nio.ByteBuffer;
import java.nio.IntBuffer;
import java.util.Random;

/**
 * Dessin d'une arme dont les sommets sont déjà dans la carte graphique ({@link Maillage}), en deux temps :
 * <ol>
 *    <li>la carte place les sommets : un petit programme sans image les multiplie par la pose de leur pièce et les range dans
 *    un tampon, au format exact des entités de Minecraft (« transform feedback », OpenGL 3.0, la méthode d'Unity pour ses
 *    personnages) ; seules les poses des pièces lui sont envoyées, 96 octets chacune ;</li>
 *    <li>ce tampon est dessiné par le programme habituel (arme nue, skin, lumière, brouillard, pochoir) : rien d'autre ne
 *    change, l'image est la même.</li>
 * </ol>
 * Avant : 36 octets par sommet calculés par le processeur puis envoyés, soit 470 Ko par arme et par image. Un essai chiffré
 * ({@link #preparer}) compare une fois le résultat de la carte au calcul du processeur ; au moindre écart, rien de tout ça
 * ne sert et TaCZ dessine comme avant. Fil de rendu seulement.
 */
final class EnvoiCarte {
   private static final Logger LOG = LogUtils.getLogger();
   /** Pièces par bloc d'uniformes : 160 x 96 octets, sous les 16 Ko garantis partout, et multiple de 256 (alignement). */
   static final int PIECES_PAR_LOT = 160;
   static final int OCTETS_PIECE = 96;
   private static final int OCTETS_LOT = PIECES_PAR_LOT * OCTETS_PIECE;
   private static final int OCTETS_SOMMET = 36;
   /** Point de liaison du bloc d'uniformes : loin des premiers, que d'autres mods peuvent prendre. */
   private static final int LIAISON = 13;
   private static final String PROGRAMME = """
      #version 150
      // mêmes opérations que le processeur, dans le même ordre et sans les fondre : mêmes arrondis, donc mêmes pixels
      #ifdef GL_ARB_gpu_shader5
      #extension GL_ARB_gpu_shader5 : enable
      #define EXACT precise
      #else
      #define EXACT
      #endif
      in vec3 Position;
      in vec2 Texture;
      in vec3 Normale;
      in uint Piece;
      in uvec2 Repos;
      // trois lignes de la pose, trois lignes de la normale (w : lumière des blocs, du ciel)
      layout(std140) uniform Pieces { vec4 lignes[960]; };
      uniform uint Couleur;
      uniform uint Surcouche;
      uniform int Peau;
      out vec3 sPosition;
      flat out uint sCouleur;
      out vec2 sTexture;
      flat out uint sSurcouche;
      flat out uint sLumiere;
      flat out uint sNormale;
      float cote(vec4 l) {
         EXACT float r = l.x * Position.x + l.y * Position.y + l.z * Position.z + l.w;
         return r;
      }
      void main() {
         int o = int(Piece) * 6;
         vec4 a = lignes[o + 3], b = lignes[o + 4], c = lignes[o + 5];
         EXACT vec3 p = vec3(cote(lignes[o]), cote(lignes[o + 1]), cote(lignes[o + 2]));
         sPosition = p;
         EXACT vec3 d = vec3(a.x * Normale.x + a.y * Normale.y + a.z * Normale.z, b.x * Normale.x + b.y * Normale.y + b.z * Normale.z,
            c.x * Normale.x + c.y * Normale.y + c.z * Normale.z);
         ivec3 n = ivec3(clamp(d, -1.0, 1.0) * 127.0) & 255;
         sNormale = uint(n.x | (n.y << 8) | (n.z << 16));
         sLumiere = uint(a.w) | (uint(b.w) << 16u);
         sTexture = Texture;
         sCouleur = Peau == 1 ? Repos.x : Couleur;
         sSurcouche = Peau == 1 ? Repos.y : Surcouche;
         gl_Position = vec4(0.0, 0.0, 0.0, 1.0);
      }
      """;
   private static final String[] SORTIES = {"sPosition", "sCouleur", "sTexture", "sSurcouche", "sLumiere", "sNormale"};
   private static final int A_POSITION = 0, A_TEXTURE = 1, A_NORMALE = 2, A_PIECE = 3, A_REPOS = 4;

   /** 0 : pas encore essayé, 1 : bon, -1 : cette machine ne sait pas faire (ou se trompe). */
   private static int etat;
   private static int programme, uCouleur, uSurcouche, uPeau;
   private static int couleurPosee, surcouchePosee, peauPosee;
   private static int blocPieces;
   private static Sortie sortie;

   /** Poses des pièces de l'arme en cours (hors du tas Java), agrandi au besoin. */
   private static ByteBuffer poses = MemoryUtil.memAlloc(OCTETS_LOT);
   private static long adressePoses = MemoryUtil.memAddress(poses);
   /** Suites de sommets visibles, par lot de pièces. */
   private static IntBuffer premiers = MemoryUtil.memAllocInt(256), nombres = MemoryUtil.memAllocInt(256);

   private EnvoiCarte() {
   }

   /** Modèle rangé dans la carte graphique : ses sommets et la façon de les lire. */
   static final class Modele {
      int tampon, lecture;
      /** Position au repos et partie de l'arme par sommet (skins : PosMap.repos), ou 0 ; et le tableau d'où elle vient. */
      int repos;
      @Nullable
      private int[] peau;

      /** Libère la carte graphique (fil de rendu ; une seule fois). */
      void liberer() {
         if (this.tampon != 0) GlStateManager._glDeleteBuffers(this.tampon);
         if (this.repos != 0) GlStateManager._glDeleteBuffers(this.repos);
         if (this.lecture != 0) GlStateManager._glDeleteVertexArrays(this.lecture);
         this.tampon = this.repos = this.lecture = 0;
      }
   }

   /** Tampon des sommets placés : un anneau de quelques Mo, chaque arme écrit à la suite de la précédente. */
   private static final class Sortie extends VertexBuffer {
      private static final int TAILLE = 8 << 20;
      /** Quatre sommets : les faces commencent toujours à un multiple de 4 (les skins comptent les coins ainsi). */
      private static final int PAS = 4 * OCTETS_SOMMET;
      private final int anneau;
      private int capacite, suivant;
      private int indices, base;

      Sortie() {
         super(Usage.DYNAMIC);
         this.anneau = GlStateManager._glGenBuffers();
         this.capacite = TAILLE / PAS * PAS;
         this.bind();
         GlStateManager._glBindBuffer(GL15.GL_ARRAY_BUFFER, this.anneau);
         GlStateManager._glBufferData(GL15.GL_ARRAY_BUFFER, this.capacite, GL15.GL_STREAM_COPY);
         DefaultVertexFormat.NEW_ENTITY.setupBufferState();
         RenderSystem.getSequentialBuffer(VertexFormat.Mode.QUADS).bind(6);
         VertexBuffer.unbind();
      }

      /** Place pour ces octets ; au bout de l'anneau, la carte garde l'ancien contenu le temps de finir de le dessiner. */
      int reserver(int octets) {
         if (this.suivant + octets > this.capacite) {
            while (this.capacite < octets) this.capacite *= 2;
            GlStateManager._glBindBuffer(GL15.GL_ARRAY_BUFFER, this.anneau);
            GlStateManager._glBufferData(GL15.GL_ARRAY_BUFFER, this.capacite, GL15.GL_STREAM_COPY);
            this.suivant = 0;
         }
         int ici = this.suivant;
         this.suivant += (octets + PAS - 1) / PAS * PAS;
         return ici;
      }

      @Override
      public void draw() {
         RenderSystem.AutoStorageIndexBuffer s = RenderSystem.getSequentialBuffer(VertexFormat.Mode.QUADS);
         if (!s.hasStorage(this.indices)) s.bind(this.indices);
         GL32.glDrawElementsBaseVertex(GL11.GL_TRIANGLES, this.indices, s.type().asGLType, 0L, this.base);
      }
   }

   // ------------------------------------------------------------------ mise en place

   /** Vrai si la carte graphique sait faire et ne se trompe pas (essayé une fois). */
   static boolean preparer() {
      if (etat == 0) {
         etat = -1;
         if (Filet.tombe()) return false;
         try {
            if (!GL.getCapabilities().OpenGL32) throw new IllegalStateException("OpenGL 3.2 absent");
            installer();
            String defaut = essai();
            if (defaut != null) throw new IllegalStateException(defaut);
            etat = 1;
         } catch (RuntimeException | LinkageError e) {
            LOG.warn("[Armes] dessin par la carte graphique impossible ici ({} ; {}) : TaCZ dessine les armes comme avant",
               GL11.glGetString(GL11.GL_RENDERER), e.getMessage());
            fermer();
         } finally {
            VertexBuffer.unbind();
         }
      }
      return etat == 1;
   }

   /** Vrai si le dernier essai d'un lancement précédent a arrêté le jeu net : TaCZ dessine. */
   static boolean interrompu() {
      return etat < 0 && Filet.tombe();
   }

   static boolean impossible() {
      return etat < 0;
   }

   /** Demandé par le joueur ({@code /dessinarmes carte}) : nouvel essai, même après un arrêt net. */
   static void reessayer() {
      if (etat < 0) {
         Filet.oublier();
         etat = 0;
      }
   }

   private static void installer() {
      while (GL11.glGetError() != GL11.GL_NO_ERROR) {
         // erreurs d'avant : pas les nôtres
      }
      int s = GL20.glCreateShader(GL20.GL_VERTEX_SHADER);
      GL20.glShaderSource(s, PROGRAMME);
      GL20.glCompileShader(s);
      if (GL20.glGetShaderi(s, GL20.GL_COMPILE_STATUS) == 0) {
         String e = GL20.glGetShaderInfoLog(s, 1024);
         GL20.glDeleteShader(s);
         throw new IllegalStateException("programme refusé : " + e);
      }
      int p = GL20.glCreateProgram();
      GL20.glAttachShader(p, s);
      GL20.glBindAttribLocation(p, A_POSITION, "Position");
      GL20.glBindAttribLocation(p, A_TEXTURE, "Texture");
      GL20.glBindAttribLocation(p, A_NORMALE, "Normale");
      GL20.glBindAttribLocation(p, A_PIECE, "Piece");
      GL20.glBindAttribLocation(p, A_REPOS, "Repos");
      GL30.glTransformFeedbackVaryings(p, SORTIES, GL30.GL_INTERLEAVED_ATTRIBS);
      GL20.glLinkProgram(p);
      GL20.glDetachShader(p, s);
      GL20.glDeleteShader(s);
      if (GL20.glGetProgrami(p, GL20.GL_LINK_STATUS) == 0) {
         String e = GL20.glGetProgramInfoLog(p, 1024);
         GL20.glDeleteProgram(p);
         throw new IllegalStateException("programme pas lié : " + e);
      }
      programme = p;
      uCouleur = GL20.glGetUniformLocation(p, "Couleur");
      uSurcouche = GL20.glGetUniformLocation(p, "Surcouche");
      uPeau = GL20.glGetUniformLocation(p, "Peau");
      couleurPosee = surcouchePosee = peauPosee = 0;
      // skins coupés : la position au repos n'est pas lue dans un tampon, sa valeur par défaut doit être entière
      GL30.glVertexAttribI2ui(A_REPOS, 0, 0);
      GL31.glUniformBlockBinding(p, GL31.glGetUniformBlockIndex(p, "Pieces"), LIAISON);
      blocPieces = GL15.glGenBuffers();
      sortie = new Sortie();
   }

   /** Tout est rendu à la carte (échec de l'essai). */
   private static void fermer() {
      if (programme != 0) GL20.glDeleteProgram(programme);
      if (blocPieces != 0) GL15.glDeleteBuffers(blocPieces);
      if (sortie != null) {
         GlStateManager._glDeleteBuffers(sortie.anneau);
         sortie.close();
      }
      programme = blocPieces = 0;
      sortie = null;
   }

   /** Range les sommets d'un modèle dans la carte graphique. */
   static Modele ranger(ByteBuffer sommets) {
      Modele m = new Modele();
      m.tampon = GlStateManager._glGenBuffers();
      m.lecture = GlStateManager._glGenVertexArrays();
      GlStateManager._glBindVertexArray(m.lecture);
      GlStateManager._glBindBuffer(GL15.GL_ARRAY_BUFFER, m.tampon);
      GlStateManager._glBufferData(GL15.GL_ARRAY_BUFFER, sommets, GL15.GL_STATIC_DRAW);
      GL20.glEnableVertexAttribArray(A_POSITION);
      GL20.glVertexAttribPointer(A_POSITION, 3, GL11.GL_FLOAT, false, Maillage.OCTETS, 0L);
      GL20.glEnableVertexAttribArray(A_TEXTURE);
      GL20.glVertexAttribPointer(A_TEXTURE, 2, GL11.GL_FLOAT, false, Maillage.OCTETS, 12L);
      GL20.glEnableVertexAttribArray(A_NORMALE);
      GL20.glVertexAttribPointer(A_NORMALE, 3, GL11.GL_FLOAT, false, Maillage.OCTETS, 20L);
      GL20.glEnableVertexAttribArray(A_PIECE);
      GL30.glVertexAttribIPointer(A_PIECE, 1, GL11.GL_UNSIGNED_INT, Maillage.OCTETS, 32L);
      VertexBuffer.unbind();
      return m;
   }

   /** Range la position au repos des sommets du modèle dans la carte graphique (premier dessin avec un skin, ou carte refaite). */
   private static void habiller(Modele m, Maillage maillage, int[] peau) {
      IntBuffer b = MemoryUtil.memAllocInt(maillage.nbSommets * 2);
      try {
         for (int q = 0; q < maillage.faces.length; q++) {
            for (int k = 0; k < 8; k++) b.put(q * 8 + k, peau[maillage.faces[q] * 8 + k]);
         }
         if (m.repos == 0) m.repos = GlStateManager._glGenBuffers();
         GlStateManager._glBindVertexArray(m.lecture);
         GlStateManager._glBindBuffer(GL15.GL_ARRAY_BUFFER, m.repos);
         GL15.glBufferData(GL15.GL_ARRAY_BUFFER, b, GL15.GL_STATIC_DRAW);
         GL20.glEnableVertexAttribArray(A_REPOS);
         GL30.glVertexAttribIPointer(A_REPOS, 2, GL11.GL_UNSIGNED_INT, 8, 0L);
         m.peau = peau;
      } finally {
         MemoryUtil.memFree(b);
         VertexBuffer.unbind();
      }
   }

   // ------------------------------------------------------------------ une arme

   /** Pose et lumière de la pièce de ce rang. */
   static void poser(int rang, Matrix4f m, Matrix3f n, int lumiere) {
      int o = rang * OCTETS_PIECE;
      if (o + OCTETS_PIECE > poses.capacity()) {
         poses = MemoryUtil.memRealloc(poses, (rang / PIECES_PAR_LOT + 1) * OCTETS_LOT);
         adressePoses = MemoryUtil.memAddress(poses);
      }
      long a = adressePoses + o;
      ligne(a, m.m00(), m.m10(), m.m20(), m.m30());
      ligne(a + 16, m.m01(), m.m11(), m.m21(), m.m31());
      ligne(a + 32, m.m02(), m.m12(), m.m22(), m.m32());
      ligne(a + 48, n.m00(), n.m10(), n.m20(), lumiere & 0xFFFF);
      ligne(a + 64, n.m01(), n.m11(), n.m21(), lumiere >>> 16);
      ligne(a + 80, n.m02(), n.m12(), n.m22(), 0.0F);
   }

   /** Où est rangée la pose de ce rang : 3 lignes de la pose, 3 lignes de la normale (w : lumière des blocs, du ciel). */
   static long pose(int rang) {
      return adressePoses + (long) rang * OCTETS_PIECE;
   }

   private static void ligne(long a, float x, float y, float z, float w) {
      MemoryUtil.memPutFloat(a, x);
      MemoryUtil.memPutFloat(a + 4, y);
      MemoryUtil.memPutFloat(a + 8, z);
      MemoryUtil.memPutFloat(a + 12, w);
   }

   /**
    * La carte place les sommets visibles du modèle dans l'anneau.
    * @param visibles rangs des pièces visibles, dans l'ordre du dessin ; toutes ont reçu leur pose ({@link #poser})
    */
   private static void placer(Modele modele, int[] debuts, int[] tailles, int[] visibles, int nbVisibles, int nbSommets, int couleur, int surcouche,
                              boolean peau) {
      int octets = nbSommets * OCTETS_SOMMET;
      int ici = sortie.reserver(octets);
      int rangMax = visibles[nbVisibles - 1];
      GL15.glBindBuffer(GL31.GL_UNIFORM_BUFFER, blocPieces);
      // tampon neuf à chaque arme : la carte peut encore lire celui de la précédente (des lots entiers, comme « poses »)
      GL15.nglBufferData(GL31.GL_UNIFORM_BUFFER, (long) (rangMax / PIECES_PAR_LOT + 1) * OCTETS_LOT, adressePoses, GL15.GL_STREAM_DRAW);
      GlStateManager._glUseProgram(programme);
      if (couleur != couleurPosee) GL30.glUniform1ui(uCouleur, couleurPosee = couleur);
      if (surcouche != surcouchePosee) GL30.glUniform1ui(uSurcouche, surcouchePosee = surcouche);
      int p = peau ? 1 : 0;
      if (p != peauPosee) GL20.glUniform1i(uPeau, peauPosee = p);
      GlStateManager._glBindVertexArray(modele.lecture);
      GL30.glBindBufferRange(GL30.GL_TRANSFORM_FEEDBACK_BUFFER, 0, sortie.anneau, ici, octets);
      GL11.glEnable(GL30.GL_RASTERIZER_DISCARD);
      GL30.glBindBufferRange(GL31.GL_UNIFORM_BUFFER, LIAISON, blocPieces, 0L, OCTETS_LOT);
      GL30.glBeginTransformFeedback(GL11.GL_POINTS);
      try {
         envoyerSuites(debuts, tailles, visibles, nbVisibles);
      } finally {
         GL30.glEndTransformFeedback();
         GL11.glDisable(GL30.GL_RASTERIZER_DISCARD);
         GL30.glBindBufferBase(GL30.GL_TRANSFORM_FEEDBACK_BUFFER, 0, 0);
         GlStateManager._glUseProgram(0);
      }
      sortie.indices = nbSommets / 4 * 6;
      sortie.base = ici / OCTETS_SOMMET;
   }

   /** Suites de sommets visibles, regroupées, lot de pièces par lot de pièces. */
   private static void envoyerSuites(int[] debuts, int[] tailles, int[] visibles, int nbVisibles) {
      int lot = 0, suite = 0, debut = -1, fin = -1;
      for (int k = 0; k <= nbVisibles; k++) {
         int r = k < nbVisibles ? visibles[k] : -1;
         if (r >= 0 && r / PIECES_PAR_LOT == lot && debuts[r] == fin) {
            fin += tailles[r];
            continue;
         }
         if (debut >= 0) {
            if (suite == premiers.capacity()) {
               premiers = MemoryUtil.memRealloc(premiers, suite * 2);
               nombres = MemoryUtil.memRealloc(nombres, suite * 2);
            }
            premiers.put(suite, debut);
            nombres.put(suite++, fin - debut);
         }
         if (r < 0 || r / PIECES_PAR_LOT != lot) {
            dessinerSuites(suite);
            suite = 0;
            if (r >= 0) {
               lot = r / PIECES_PAR_LOT;
               GL30.glBindBufferRange(GL31.GL_UNIFORM_BUFFER, LIAISON, blocPieces, (long) lot * OCTETS_LOT, OCTETS_LOT);
            }
         }
         if (r >= 0) {
            debut = debuts[r];
            fin = debut + tailles[r];
         }
      }
   }

   private static void dessinerSuites(int n) {
      if (n == 1) {
         GL11.glDrawArrays(GL11.GL_POINTS, premiers.get(0), nombres.get(0));
      } else if (n > 1) {
         premiers.limit(n);
         nombres.limit(n);
         GL14.glMultiDrawArrays(GL11.GL_POINTS, premiers, nombres);
         premiers.clear();
         nombres.clear();
      }
   }

   /**
    * Place puis dessine, avec l'état et le programme de ce rendu ; à la place exacte de « endBatch(type) » de TaCZ.
    * @param peau voir {@link EnvoiProcesseur#dessiner}
    */
   static void dessiner(RenderType type, Modele modele, Maillage maillage, int[] visibles, int nbVisibles, int nbSommets, int couleur, int surcouche,
                        @Nullable int[] peau) {
      try {
         if (peau != null && modele.peau != peau) habiller(modele, maillage, peau);
         placer(modele, maillage.debuts, maillage.nombres, visibles, nbVisibles, nbSommets, couleur, surcouche, peau != null);
         type.setupRenderState();
         sortie.bind();
         if (peau != null) Maillages.repos(true);
         sortie.drawWithShader(RenderSystem.getModelViewMatrix(), RenderSystem.getProjectionMatrix(), RenderSystem.getShader());
      } finally {
         if (peau != null) Maillages.repos(false);
         VertexBuffer.unbind();
         type.clearRenderState();
      }
      Filet.dessin();
   }

   // ------------------------------------------------------------------ essai chiffré

   /** Sommets placés par la carte pour ce modèle, relus (essais et contrôles seulement : fait attendre la carte). */
   static ByteBuffer relire(Modele modele, int[] debuts, int[] tailles, int[] visibles, int nbVisibles, int nbSommets, int couleur, int surcouche,
                            boolean peau) {
      placer(modele, debuts, tailles, visibles, nbVisibles, nbSommets, couleur, surcouche, peau);
      ByteBuffer b = BufferUtils.createByteBuffer(nbSommets * OCTETS_SOMMET);
      GlStateManager._glBindBuffer(GL15.GL_ARRAY_BUFFER, sortie.anneau);
      GL15.glGetBufferSubData(GL15.GL_ARRAY_BUFFER, (long) sortie.base * OCTETS_SOMMET, b);
      VertexBuffer.unbind();
      return b;
   }

   /**
    * Une pièce de théâtre au hasard (3 pièces, 64 sommets, une pièce cachée au milieu) placée par la carte et par le
    * processeur : rend ce qui cloche, ou null. Quelques millisecondes, une fois par lancement du jeu.
    */
   private static String essai() {
      Random h = new Random(24);
      int[] nombre = {24, 16, 24};
      ByteBuffer s = MemoryUtil.memAlloc(64 * Maillage.OCTETS);
      Modele m = null;
      try {
         float[][] v = new float[64][8];
         for (int i = 0; i < 64; i++) {
            for (int k = 0; k < 8; k++) v[i][k] = h.nextFloat() * 2 - 1;
            for (int k = 0; k < 8; k++) s.putFloat(i * Maillage.OCTETS + k * 4, v[i][k]);
            s.putInt(i * Maillage.OCTETS + 32, i < 24 ? 0 : i < 40 ? 1 : 2);
         }
         m = ranger(s);
         Matrix4f[] poses = new Matrix4f[3];
         Matrix3f[] normales = new Matrix3f[3];
         int[] lumieres = {15728880, 0x00500020, 0};
         for (int r = 0; r < 3; r++) {
            poses[r] = new Matrix4f().translation(h.nextFloat() * 4 - 2, h.nextFloat() - 0.5F, -h.nextFloat() * 6).rotateXYZ(h.nextFloat() * 6, h.nextFloat() * 6, h.nextFloat() * 6);
            normales[r] = new Matrix3f(poses[r]);
            poser(r, poses[r], normales[r], lumieres[r]);
         }
         ByteBuffer lu = relire(m, new int[] {0, 24, 40}, nombre, new int[] {0, 2}, 2, 48, 0xFF804020, 0x000A0003, false);
         int erreur = GL11.glGetError();
         if (erreur != GL11.GL_NO_ERROR) return "erreur " + erreur;
         int o = 0;
         for (int i = 0; i < 64; i++) {
            int r = i < 24 ? 0 : i < 40 ? 1 : 2;
            if (r == 1) continue;
            Matrix4f p = poses[r];
            Matrix3f n = normales[r];
            float[] a = v[i];
            float ecart = Math.abs(lu.getFloat(o) - (p.m00() * a[0] + p.m10() * a[1] + p.m20() * a[2] + p.m30()))
               + Math.abs(lu.getFloat(o + 4) - (p.m01() * a[0] + p.m11() * a[1] + p.m21() * a[2] + p.m31()))
               + Math.abs(lu.getFloat(o + 8) - (p.m02() * a[0] + p.m12() * a[1] + p.m22() * a[2] + p.m32()));
            if (!(ecart < 1.0E-4F)) return "position fausse de " + ecart;
            if (lu.getInt(o + 12) != 0xFF804020 || lu.getInt(o + 24) != 0x000A0003 || lu.getInt(o + 28) != lumieres[r]) return "couleur, surcouche ou lumière fausse";
            if (lu.getFloat(o + 16) != a[3] || lu.getFloat(o + 20) != a[4]) return "texture fausse";
            for (int k = 0; k < 3; k++) {
               float w = k == 0 ? n.m00() * a[5] + n.m10() * a[6] + n.m20() * a[7] : k == 1 ? n.m01() * a[5] + n.m11() * a[6] + n.m21() * a[7]
                  : n.m02() * a[5] + n.m12() * a[6] + n.m22() * a[7];
               if (Math.abs(lu.get(o + 32 + k) - (int) (Math.max(-1.0F, Math.min(1.0F, w)) * 127.0F)) > 1) return "normale fausse";
            }
            o += OCTETS_SOMMET;
         }
         return null;
      } finally {
         if (m != null) m.liberer();
         MemoryUtil.memFree(s);
      }
   }
}
