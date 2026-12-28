package fr.heralisz.utils.zombies.animaux;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import fr.heralisz.utils.HeraliszUtils;
import net.minecraft.world.entity.EntityDimensions;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;

/**
 * Le corps de chaque animal zombie, lu une fois dans {@code data/heralisz_utils/zombies_28dec/animaux.json} (écrit par
 * modules/monde/outils/zombies_28dec/fabriquer_animaux.py) : 13 os, pose de repos, boîtes des morceaux, taille. Lu par le dessin (chez le
 * joueur) et par le serveur, qui y cherche le morceau qu'une balle touche. Repère du modèle : 16 unités par bloc, y vers le bas, sabots à
 * 24, le museau vers -z.
 */
public final class CorpsAnimal {
    public static final int OS = 13;
    public static final int CORPS = 0, COU = 1, TETE = 2, MACHOIRE = 3, QUEUE = 4;
    /** Le haut de chaque patte (avant droite, avant gauche, arrière droite, arrière gauche) ; le bas : l'os suivant. */
    public static final int HAUT_PATTE = 5;
    private static final int[] PARENTS = {-1, 0, 1, 2, 0, 0, 5, 0, 7, 0, 9, 0, 11};

    private static final CorpsAnimal[] PAR_ESPECE = new CorpsAnimal[Espece.nombre()];
    private static boolean lu;

    /** Pose de repos : 6 nombres par os (rotation x, y, z en radians ; décalage x, y, z). */
    public final float[] pose = new float[OS * 6];
    /** Pivot de chaque os dans son parent. */
    public final float[] pivots = new float[OS * 3];
    /** Boîtes des morceaux : 6 nombres chacune (coin bas, coin haut) dans le repère de son os. */
    public final float[] boites;
    public final int[] boiteMorceau, boiteOs;
    /** État de départ (la patte déjà à l'os sur la planche). */
    public final int etat0;
    /** Boîte du jeu (largeur, hauteur) et hauteur des yeux, en blocs. */
    public final EntityDimensions taille;
    public final float yeux;
    /** Faces dessinées au repos, de près et de loin. */
    public final int facesPres, facesLoin;
    /** Bas de chaque patte : le sabot dans le repère de l'os du bas, le bout du moignon dans celui de l'os du haut. */
    public final float[] sabots = new float[4], moignons = new float[4];
    private Matrix4f[] versOs;

    private CorpsAnimal(JsonObject o) {
        lire(o.getAsJsonArray("pose"), pose, 6);
        lire(o.getAsJsonArray("pivots"), pivots, 3);
        JsonArray b = o.getAsJsonArray("boites");
        boites = new float[b.size() * 6];
        boiteMorceau = new int[b.size()];
        boiteOs = new int[b.size()];
        for (int i = 0; i < b.size(); i++) {
            JsonArray l = b.get(i).getAsJsonArray();
            boiteOs[i] = l.get(0).getAsInt();
            boiteMorceau[i] = l.get(1).getAsInt();
            for (int k = 0; k < 6; k++) boites[i * 6 + k] = l.get(2 + k).getAsFloat();
        }
        etat0 = o.get("etat0").getAsInt();
        JsonArray t = o.getAsJsonArray("taille");
        taille = EntityDimensions.scalable(t.get(0).getAsFloat(), t.get(1).getAsFloat());
        yeux = o.get("yeux").getAsFloat();
        facesPres = o.getAsJsonArray("faces").get(0).getAsInt();
        facesLoin = o.getAsJsonArray("faces").get(1).getAsInt();
        for (int i = 0; i < 4; i++) {
            sabots[i] = o.getAsJsonArray("sabots").get(i).getAsFloat();
            moignons[i] = o.getAsJsonArray("moignons").get(i).getAsFloat();
        }
    }

    /** Secours : sans fichier lisible, une boîte de mouton et aucun morceau. */
    private CorpsAnimal() {
        boites = new float[0];
        boiteMorceau = new int[0];
        boiteOs = new int[0];
        etat0 = 0;
        taille = EntityDimensions.scalable(0.6f, 1.0f);
        yeux = 0.8f;
        facesPres = facesLoin = 0;
    }

    private static void lire(JsonArray lignes, float[] dans, int largeur) {
        for (int i = 0; i < lignes.size(); i++) {
            JsonArray l = lignes.get(i).getAsJsonArray();
            for (int k = 0; k < largeur; k++) dans[i * largeur + k] = l.get(k).getAsFloat();
        }
    }

    public static int parent(int os) {
        return PARENTS[os];
    }

    /** Le corps d'une espèce. Jamais null. */
    public static CorpsAnimal de(Espece e) {
        if (!lu) charger();
        return PAR_ESPECE[e.ordinal()];
    }

    private static synchronized void charger() {
        if (lu) return;
        try (Reader r = new InputStreamReader(CorpsAnimal.class.getResourceAsStream("/data/heralisz_utils/zombies_28dec/animaux.json"), StandardCharsets.UTF_8)) {
            JsonObject tout = JsonParser.parseReader(r).getAsJsonObject();
            JsonArray parents = tout.getAsJsonArray("parents");
            if (parents.size() != OS) throw new IllegalStateException("os");
            for (int i = 0; i < OS; i++) if (parents.get(i).getAsInt() != PARENTS[i]) throw new IllegalStateException("parents");
            for (var e : tout.getAsJsonObject("especes").entrySet()) {
                Espece esp = Espece.parNom(e.getKey());
                if (esp != null) PAR_ESPECE[esp.ordinal()] = new CorpsAnimal(e.getValue().getAsJsonObject());
            }
        } catch (Exception ex) {
            HeraliszUtils.LOG.error("[zombies] animaux.json illisible : les animaux zombies ne peuvent pas se dessiner", ex);
        }
        CorpsAnimal secours = null;
        for (int i = 0; i < PAR_ESPECE.length; i++) {
            if (PAR_ESPECE[i] != null) continue;
            if (secours == null) secours = new CorpsAnimal();
            PAR_ESPECE[i] = secours;
        }
        lu = true;
    }

    /** Passage du modèle au repos vers le repère de chaque os : calculé une fois par espèce. */
    private Matrix4f[] versOs() {
        Matrix4f[] v = versOs;
        if (v == null) {
            Matrix4f[] m = new Matrix4f[OS];
            v = new Matrix4f[OS];
            for (int i = 0; i < OS; i++) {
                m[i] = PARENTS[i] < 0 ? new Matrix4f() : new Matrix4f(m[PARENTS[i]]);
                m[i].translate(pivots[i * 3] + pose[i * 6 + 3], pivots[i * 3 + 1] + pose[i * 6 + 4], pivots[i * 3 + 2] + pose[i * 6 + 5])
                        .rotateZ(pose[i * 6 + 2]).rotateY(pose[i * 6 + 1]).rotateX(pose[i * 6]);
                v[i] = new Matrix4f(m[i]).invert();
            }
            versOs = v;
        }
        return v;
    }

    /** Vrai si cette boîte n'est plus là dans cet état : la tête partie, le bas d'une patte partie (le haut reste). */
    private boolean partie(int boite, int etat) {
        int m = boiteMorceau[boite];
        if (m >= MorceauxAnimal.NOMBRE || MorceauxAnimal.etat(etat, m) != MorceauxAnimal.PARTI) return false;
        return m == MorceauxAnimal.TETE || PARENTS[boiteOs[boite]] != CORPS;
    }

    /** Résultat de {@link #touche} : où la balle entre, en part de son trajet (0 au départ, 1 à l'arrivée). Fil du serveur seulement. */
    public static float entree;

    /**
     * Le morceau que touche une balle : départ et trajet dans le repère du modèle au repos. Le premier morceau encore là sur son trajet
     * ({@link #entree} dit où). Si elle passe à côté de tout : -1, ou, avec {@code auPlusPres}, le morceau encore là le plus proche de sa
     * ligne (le corps bouge, la boîte du jeu est plus large que lui).
     */
    public int touche(float ox, float oy, float oz, float dx, float dy, float dz, int etat, boolean auPlusPres) {
        Matrix4f[] v = versOs();
        Vector3f o = new Vector3f(), d = new Vector3f();
        int mieux = -1, proche = -1;
        float tMieux = Float.MAX_VALUE, ecart = Float.MAX_VALUE;
        for (int i = 0; i < boiteMorceau.length; i++) {
            if (partie(i, etat)) continue;
            Matrix4f inv = v[boiteOs[i]];
            inv.transformPosition(ox, oy, oz, o);
            inv.transformDirection(dx, dy, dz, d);
            int k = i * 6;
            float t0 = -Float.MAX_VALUE, t1 = Float.MAX_VALUE;
            boolean touche = true;
            for (int a = 0; a < 3 && touche; a++) {
                float po = o.get(a), pd = d.get(a), lo = boites[k + a], hi = boites[k + 3 + a];
                if (Math.abs(pd) < 1.0e-6f) {
                    touche = po >= lo && po <= hi;
                } else {
                    float ta = (lo - po) / pd, tb = (hi - po) / pd;
                    if (ta > tb) {
                        float x = ta;
                        ta = tb;
                        tb = x;
                    }
                    t0 = Math.max(t0, ta);
                    t1 = Math.min(t1, tb);
                    touche = t0 <= t1;
                }
            }
            if (touche && t1 >= 0f && (auPlusPres || t0 <= 1f)) {
                float t = Math.max(t0, 0f);
                if (t < tMieux) {
                    tMieux = t;
                    mieux = boiteMorceau[i];
                }
            } else if (auPlusPres && mieux < 0) {
                float cx = (boites[k] + boites[k + 3]) * 0.5f - o.x, cy = (boites[k + 1] + boites[k + 4]) * 0.5f - o.y, cz = (boites[k + 2] + boites[k + 5]) * 0.5f - o.z;
                float l2 = d.lengthSquared();
                float s = l2 < 1.0e-9f ? 0f : Math.max(0f, (cx * d.x + cy * d.y + cz * d.z) / l2);
                float ex = cx - s * d.x, ey = cy - s * d.y, ez = cz - s * d.z;
                float e2 = ex * ex + ey * ey + ez * ez;
                if (e2 < ecart) {
                    ecart = e2;
                    proche = boiteMorceau[i];
                }
            }
        }
        entree = mieux >= 0 ? tMieux : 0f;
        return mieux >= 0 ? mieux : proche;
    }
}
