package fr.heralisz.utils.ambiance;

import com.mojang.blaze3d.shaders.ProgramManager;
import fr.heralisz.utils.HeraliszUtils;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.ShaderInstance;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL20;

/**
 * Joueurs, zombies, objets et particules dans la même lumière que le terrain ({@link Rendu}) : une part des mêmes facteurs selon le côté
 * ({@link TableFaces#ENTITES}), mêmes couleurs franches. Sans cela, un joueur ressortirait devant un mur doré ou un décor aux couleurs plus franches.
 * <p>
 * Aucun fichier de Minecraft n'est remplacé : quand le jeu donne le texte d'un de ses programmes à la carte graphique, deux lignes y sont ajoutées
 * ({@link fr.heralisz.utils.ambiance.mixin.TextesProgrammesMixin}), essayées d'abord à part ; refusées, le texte d'origine passe. Les deux réglages valent 0
 * au départ : rien ne change. Ils sont posés d'ici, seulement quand ils changent, et n'ont aucun effet dans les menus et les inventaires (icônes, aperçus).
 */
public final class ProgrammesEntites {
    private ProgrammesEntites() {}

    private static final String APPEL = "minecraft_mix_light(Light0_Direction, Light1_Direction, Normal, Color)", BRUME = "linear_fog(color, vertexDistance";

    /** Directions des deux lumières de Minecraft : (0,2 ; 1 ; -0,7) et (-0,2 ; 1 ; 0,7). Elles suffisent à retrouver l'est et le sud dans le repère de la caméra. */
    private static final String COTES = """
            uniform vec3 HzCotes[4];
            vec4 hz_cotes(vec4 c) {
                if (HzCotes[0].g <= 0.0 || ProjMat[3][3] != 0.0) {
                    return c;
                }
                vec3 haut = normalize(Light0_Direction + Light1_Direction), k = normalize(Light0_Direction - Light1_Direction);
                float a = dot(Normal, k), b = dot(Normal, cross(haut, k)), x = 0.274721 * a - 0.961524 * b, z = -0.961524 * a - 0.274721 * b;
                vec3 f = x * x * (HzCotes[x > 0.0 ? 0 : 1] - 1.0) + z * z * (HzCotes[z > 0.0 ? 2 : 3] - 1.0);
                c.rgb += c.rgb * f * clamp(float(UV2.y) * (1.0 / 32.0) - 6.0, 0.0, 1.0);
                return c;
            }
            """;
    /** Les mêmes couleurs franches que terrain.fsh. */
    private static final String COULEUR = """
            uniform float HzCouleur;
            vec4 hz_couleur(vec4 c) {
                if (HzCouleur <= 0.0 || gl_FragCoord.w == 1.0) {
                    return c;
                }
                c.rgb += (c.rgb - dot(c.rgb, vec3(0.2126, 0.7152, 0.0722))) * HzCouleur;
                return c;
            }
            """;

    /** Programmes de Minecraft qui suivent la lumière du terrain ; les autres (texte, contours, interface) gardent 0. */
    private static final String[] NOMS = {"rendertype_entity_solid", "rendertype_entity_cutout", "rendertype_entity_cutout_no_cull", "rendertype_entity_cutout_no_cull_z_offset",
            "rendertype_entity_smooth_cutout", "rendertype_entity_no_outline", "rendertype_entity_decal", "rendertype_entity_translucent", "rendertype_entity_translucent_cull",
            "rendertype_item_entity_translucent_cull", "rendertype_armor_cutout_no_cull", "rendertype_solid", "rendertype_cutout", "rendertype_cutout_mipped",
            "rendertype_translucent", "particle", "heralisz_utils:train",
            // soldats et véhicules d'événement : leurs programmes déclarent eux-mêmes les deux réglages (module evenements)
            "heraliz_evenements:vehicule", "heraliz_evenements:vehicule_opaque"};
    private static final int[] PROGRAMMES = new int[NOMS.length], PLACE_COTES = new int[NOMS.length], PLACE_COULEUR = new int[NOMS.length];
    private static ShaderInstance temoin;
    private static int version, ajoutes;

    /** Texte d'un programme, au moment où le jeu le donne à la carte graphique : le nôtre s'il est accepté, sinon le même. */
    public static List<String> texte(List<String> lignes) {
        String t = String.join("", lignes);
        int main = t.indexOf("void main()");
        if (main < 0) return lignes;
        String neuf;
        int genre;
        if (t.contains(APPEL) && t.contains("uniform mat4 ProjMat;") && t.contains("in ivec2 UV2;")) {
            neuf = t.substring(0, main) + COTES + t.substring(main).replace(APPEL, "hz_cotes(" + APPEL + ")");
            genre = GL20.GL_VERTEX_SHADER;
        } else if (t.indexOf(BRUME, main) > 0 && !t.contains("gl_Position")) {
            neuf = t.substring(0, main) + COULEUR + t.substring(main).replace(BRUME, "linear_fog(hz_couleur(color), vertexDistance");
            genre = GL20.GL_FRAGMENT_SHADER;
        } else {
            return lignes;
        }
        try {
            GL20.glDeleteShader(Terrain.compiler(genre, neuf));
            ajoutes++;
            return List.of(neuf);
        } catch (RuntimeException ex) {
            HeraliszUtils.LOG.warn("Lumière des entités : un programme garde son texte d'origine ({})", ex.toString());
            return lignes;
        }
    }

    /** Textes changés depuis le lancement (journal). */
    static int ajoutes() {
        return ajoutes;
    }

    /** Vingt fois par seconde : rien à faire tant que la lumière n'a pas changé (toutes les deux secondes environ) et que les programmes sont les mêmes. */
    static void tick(Minecraft mc) {
        ShaderInstance s = mc.gameRenderer.getShader(NOMS[0]);
        if (s == null || s == temoin && version == Rendu.version) return;
        if (s != temoin) {                                               // programmes refaits (chargement, changement de pack) : tout est à retrouver
            for (int i = 0; i < NOMS.length; i++) {
                ShaderInstance p = mc.gameRenderer.getShader(NOMS[i]);
                PROGRAMMES[i] = p == null ? 0 : p.getId();
                PLACE_COTES[i] = p == null ? -1 : GL20.glGetUniformLocation(p.getId(), "HzCotes");
                PLACE_COULEUR[i] = p == null ? -1 : GL20.glGetUniformLocation(p.getId(), "HzCouleur");
            }
            temoin = s;
        }
        version = Rendu.version;
        int avant = GL11.glGetInteger(GL20.GL_CURRENT_PROGRAM);
        for (int i = 0; i < NOMS.length; i++) {
            if (PLACE_COTES[i] < 0 && PLACE_COULEUR[i] < 0) continue;
            ProgramManager.glUseProgram(PROGRAMMES[i]);
            if (PLACE_COTES[i] >= 0) GL20.glUniform3fv(PLACE_COTES[i], Rendu.FACES.entites);
            if (PLACE_COULEUR[i] >= 0) GL20.glUniform1f(PLACE_COULEUR[i], Rendu.couleur);
        }
        ProgramManager.glUseProgram(avant);
    }
}
