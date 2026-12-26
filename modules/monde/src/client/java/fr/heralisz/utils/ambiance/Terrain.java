package fr.heralisz.utils.ambiance;

import fr.heralisz.utils.HeraliszUtils;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import net.minecraft.client.Minecraft;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL20;

/**
 * Programme du terrain ({@code shaders/terrain/terrain.vsh} et {@code .fsh}) mis à la place de celui d'Embeddium 0.3.31 par
 * {@link fr.heralisz.utils.ambiance.mixin.ProgrammesTerrainMixin}, seulement quand un effet de {@link Rendu} est demandé. Il est essayé une fois avant de servir :
 * si la carte graphique le refuse, ou si une autre version d'Embeddium ne se laisse pas brancher, le terrain garde son dessin d'origine et le journal le dit.
 * <p>
 * Embeddium garde ses deux jeux de programmes : passer de l'un à l'autre ne compile rien et ne refait aucun morceau de carte.
 */
public final class Terrain {
    private Terrain() {}

    private static final String DOSSIER = "/assets/" + HeraliszUtils.MODID + "/shaders/terrain/";
    private static String sommets, points;
    private static boolean essaye, panne;
    /** Vrai pendant qu'Embeddium fabrique NOS programmes ; passe transparente (eau, vitres) ou non. */
    private static boolean fabrique, transparent;

    /** Notre programme sert à cette image. Fil d'affichage. */
    public static boolean actif() {
        if (panne || !Rendu.demande() || FiltreImage.irisActif()) return false;
        if (!essaye) essayer();
        return !panne;
    }

    /** Le programme a été essayé et accepté (pour le message de /lumiere). */
    static boolean pret() {
        return essaye && !panne;
    }

    /** Début et fin de la fabrication d'un programme par Embeddium. */
    public static void fabrication(boolean nous, boolean passeTransparente) {
        fabrique = nous;
        transparent = passeTransparente;
    }

    /** Texte à donner à Embeddium à la place du sien ; null : le sien. */
    public static String texte(String chemin) {
        if (!fabrique) return null;
        String t = switch (chemin) {
            case "blocks/block_layer_opaque.vsh" -> sommets;
            case "blocks/block_layer_opaque.fsh" -> points;
            default -> null;
        };
        return t == null || !transparent ? t : definir(t, "PASSE_TRANSPARENTE");
    }

    private static String definir(String t, String... noms) {
        StringBuilder b = new StringBuilder();
        for (String n : noms) b.append("#define ").append(n).append('\n');
        int l = t.indexOf('\n') + 1;                                     // après la première ligne (#version)
        return t.substring(0, l) + b + t.substring(l);
    }

    /** Lit les deux textes et les fait accepter par la carte graphique, dans les trois passes, avant qu'Embeddium ne s'en serve. */
    private static void essayer() {
        essaye = true;
        try {
            sommets = lire("terrain.vsh");
            points = lire("terrain.fsh");
            String[] base = {"USE_FOG", "USE_FOG_SMOOTH", "USE_VERTEX_COMPRESSION", "VERT_POS_SCALE 4.8828125E-4", "VERT_POS_OFFSET -8.0", "VERT_TEX_SCALE 3.0517578E-5"};
            for (String passe : new String[]{"PASSE_PLEINE", "USE_FRAGMENT_DISCARD", "PASSE_TRANSPARENTE"}) {
                essai(definir(definir(sommets, base), passe), definir(definir(points, base), passe));
            }
        } catch (IOException | RuntimeException ex) {
            panne = true;
            HeraliszUtils.LOG.error("Lumière du terrain refusée par cette carte graphique : le terrain garde son dessin d'origine", ex);
        }
    }

    private static String lire(String nom) throws IOException {
        try (InputStream f = Terrain.class.getResourceAsStream(DOSSIER + nom)) {
            if (f == null) throw new IOException(DOSSIER + nom + " introuvable");
            return new String(f.readAllBytes(), StandardCharsets.UTF_8).replace("\r\n", "\n");
        }
    }

    private static void essai(String vs, String fs) {
        int p = GL20.glCreateProgram(), v = 0, f = 0;
        try {
            GL20.glAttachShader(p, v = compiler(GL20.GL_VERTEX_SHADER, vs));
            GL20.glAttachShader(p, f = compiler(GL20.GL_FRAGMENT_SHADER, fs));
            GL20.glLinkProgram(p);
            if (GL20.glGetProgrami(p, GL20.GL_LINK_STATUS) != GL11.GL_TRUE) throw new IllegalStateException(GL20.glGetProgramInfoLog(p));
        } finally {
            if (v != 0) GL20.glDeleteShader(v);
            if (f != 0) GL20.glDeleteShader(f);
            GL20.glDeleteProgram(p);
        }
    }

    static int compiler(int genre, String t) {
        int s = GL20.glCreateShader(genre);
        GL20.glShaderSource(s, t);
        GL20.glCompileShader(s);
        if (GL20.glGetShaderi(s, GL20.GL_COMPILE_STATUS) != GL11.GL_TRUE) {
            String j = GL20.glGetShaderInfoLog(s);
            GL20.glDeleteShader(s);
            throw new IllegalStateException(j);
        }
        return s;
    }

    /** Une autre version d'Embeddium : plus jamais notre programme. */
    public static void abandonner(Throwable t) {
        panne = true;
        HeraliszUtils.LOG.error("Lumière du terrain coupée jusqu'au prochain lancement : le terrain garde son dessin d'origine", t);
    }

    /** Réglages d'un de nos programmes : places de ses variables, et ce qu'il a déjà reçu. */
    public static final class Reglages {
        private final int faces, couleur, camera, vent, eau, vagues, milieu, bas, basSoleil, soleil, disque;
        private static final float[] REFLET = new float[3];
        private int version;

        /** p : numéro du programme, en service. */
        public Reglages(int p) {
            faces = GL20.glGetUniformLocation(p, "u_Faces");
            couleur = GL20.glGetUniformLocation(p, "u_Couleur");
            camera = GL20.glGetUniformLocation(p, "u_Camera");
            vent = GL20.glGetUniformLocation(p, "u_Vent");
            eau = GL20.glGetUniformLocation(p, "u_Eau");
            vagues = GL20.glGetUniformLocation(p, "u_Vagues");
            milieu = GL20.glGetUniformLocation(p, "u_CielMilieu");
            bas = GL20.glGetUniformLocation(p, "u_CielBas");
            basSoleil = GL20.glGetUniformLocation(p, "u_CielBasSoleil");
            soleil = GL20.glGetUniformLocation(p, "u_Soleil");
            disque = GL20.glGetUniformLocation(p, "u_SoleilCouleur");
        }

        /** Au début de chaque passe, le programme étant en service. */
        public void poser() {
            if (version != Rendu.version) {
                version = Rendu.version;
                if (faces >= 0) GL20.glUniform4fv(faces, Rendu.FACES.faces);
                if (couleur >= 0) GL20.glUniform1f(couleur, Rendu.couleur);
            }
            if (camera >= 0) {
                Vec3 c = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition();
                GL20.glUniform3f(camera, (float) (c.x - Math.floor(c.x / 256) * 256), (float) (c.y - Math.floor(c.y / 256) * 256), (float) (c.z - Math.floor(c.z / 256) * 256));
            }
            if (vent >= 0) GL20.glUniform4f(vent, Rendu.VENT[0], Rendu.VENT[1], Rendu.VENT[2], Rendu.VENT[3]);
            if (eau >= 0) {                                              // passe transparente seulement ; le ciel de cette image est déjà dessiné, ses couleurs sont prêtes
                float vive = Rendu.eauVivante();
                GL20.glUniform1f(eau, vive);
                if (vive <= 0f) return;
                GL20.glUniform3fv(vagues, Rendu.VAGUES);
                Vector3f regard = Minecraft.getInstance().gameRenderer.getMainCamera().getLookVector();
                PaletteCiel.refletVers(regard.x(), regard.z(), REFLET);
                GL20.glUniform3fv(milieu, REFLET);
                GL20.glUniform3fv(bas, PaletteCiel.bas);
                GL20.glUniform3fv(basSoleil, PaletteCiel.basSoleil);
                GL20.glUniform4f(soleil, PaletteCiel.soleilX, PaletteCiel.soleilY, 0f, PaletteCiel.haloForce);
                GL20.glUniform3fv(disque, PaletteCiel.disque);
            }
        }
    }
}
