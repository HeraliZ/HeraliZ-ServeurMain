package fr.heralisz.utils.zombies;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import fr.heralisz.utils.HeraliszUtils;
import fr.heralisz.utils.zombies.ZombiesSurvie.Tenue;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;

/**
 * Le corps de chaque tenue du 28/12, lu une fois dans {@code data/heralisz_utils/zombies_28dec/corps.json} (écrit par
 * modules/monde/outils/zombies_28dec/fabriquer.py, jamais à la main) : les 12 os et leur pose de repos, la boîte de chacun des 31
 * morceaux, l'état de départ (un bras déjà arraché, un tibia déjà à l'os), les protections. Lu des deux côtés : le jeu du joueur
 * s'en sert pour dessiner, le serveur pour savoir quel morceau une balle touche.
 * <p>Repère : celui des modèles de Minecraft (16 unités = un bloc, y vers le bas, pieds à y = 24, le visage vers -z).
 */
public final class Corps {
    /** Os animés : bassin, torse, tête, bras et avant-bras droits puis gauches, cuisse et tibia droits puis gauches, mâchoire. */
    public static final int OS = 12;
    public static final int BASSIN = 0, TORSE = 1, TETE = 2, BRAS_D = 3, AVANT_BRAS_D = 4, BRAS_G = 5, AVANT_BRAS_G = 6, CUISSE_D = 7, TIBIA_D = 8,
            CUISSE_G = 9, TIBIA_G = 10, MACHOIRE = 11;
    private static final int[] PARENTS = {-1, 0, 1, 1, 3, 1, 5, 0, 7, 0, 9, 2};

    /** Taille de la grande image, et les parts pleines (en points : x0, y0, x1, y1) où le dessin prend ses éclats de chair. */
    public static int imageL = 4096, imageH = 1536;
    public static float[] eclats = new float[0];

    private static final Corps[] PAR_TENUE = new Corps[Tenue.values().length];
    private static boolean lu;

    /** Pose de repos : 6 nombres par os (rotation x, y, z en radians ; décalage x, y, z). */
    public final float[] pose = new float[OS * 6];
    /** Pivot de chaque os dans son parent. */
    public final float[] pivots = new float[OS * 3];
    /** Boîtes des morceaux : 6 nombres chacune (coin bas, coin haut) dans le repère de son os. */
    public final float[] boites;
    public final int[] boiteMorceau, boiteOs;
    /** État de départ de la tenue (morceaux déjà abîmés sur la maquette). */
    public final long etat0;
    public final boolean casque, gilet, coiffe;
    /** Du genou à la semelle, jambe droite puis gauche. */
    public final float semelleD, semelleG;
    /** Lieu de la tenue : cote, desert, radioactif, police, militaire, prison, gardiens, foret, ville, hopital, chantier. */
    public final String lieu;
    /** Passage du modèle au repos vers le repère de chaque os (pour retrouver le morceau touché) ; le même, à plat ventre. */
    private Matrix4f[] versOs, versOsRampe;

    /**
     * La pose à plat ventre (une jambe partie) : les mêmes nombres que le dessin (RenduZombies28.poser, sans les gestes) et que son
     * jumeau apercu.py : les trois se changent ensemble. Lue par le serveur pour savoir où est la tête d'un zombie qui rampe.
     */
    public static void poseRampe(float[] pose) {
        int x = 0, y = 1, z = 2, ty = 4;
        pose[BASSIN * 6 + x] = 1.2f;
        pose[BASSIN * 6 + y] = 0f;
        pose[BASSIN * 6 + z] = 0f;
        pose[BASSIN * 6 + ty] = 9.6f;
        pose[TORSE * 6 + x] = -0.12f;
        pose[TORSE * 6 + y] = 0f;
        pose[TORSE * 6 + z] = 0f;
        pose[TETE * 6 + x] = -0.8f;
        pose[TETE * 6 + y] = 0f;
        pose[BRAS_D * 6 + x] = -2.8f;
        pose[BRAS_G * 6 + x] = -2.8f;
        pose[AVANT_BRAS_D * 6 + x] = -0.2f;
        pose[AVANT_BRAS_G * 6 + x] = -0.2f;
        pose[CUISSE_D * 6 + x] = 0.22f;
        pose[CUISSE_G * 6 + x] = 0.3f;
        pose[TIBIA_D * 6 + x] = 0.08f;
        pose[TIBIA_G * 6 + x] = 0.05f;
    }

    private Corps(JsonObject o) {
        lire(o.getAsJsonArray("pose"), pose, 6);
        lire(o.getAsJsonArray("pivots"), pivots, 3);
        JsonArray b = o.getAsJsonArray("boites");
        boites = new float[b.size() * 6];
        boiteMorceau = new int[b.size()];
        boiteOs = new int[b.size()];
        for (int i = 0; i < b.size(); i++) {
            JsonArray l = b.get(i).getAsJsonArray();
            boiteMorceau[i] = l.get(0).getAsInt();
            boiteOs[i] = l.get(1).getAsInt();
            for (int k = 0; k < 6; k++) boites[i * 6 + k] = l.get(2 + k).getAsFloat();
        }
        etat0 = Long.parseLong(o.get("etat0").getAsString());
        casque = o.get("casque").getAsBoolean();
        gilet = o.get("gilet").getAsBoolean();
        coiffe = o.get("coiffe").getAsBoolean();
        JsonArray s = o.getAsJsonArray("semelles");
        semelleD = s.get(0).getAsFloat();
        semelleG = s.get(1).getAsFloat();
        lieu = o.get("lieu").getAsString();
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

    /** Le corps d'une tenue (celui de son allure du 28/12). Jamais null : sans fichier lisible, tout le monde a le premier corps lu. */
    public static Corps de(Tenue t) {
        if (!lu) charger();
        return PAR_TENUE[t.visuel().ordinal()];
    }

    private static synchronized void charger() {
        if (lu) return;
        Corps premier = null;
        try (Reader r = new InputStreamReader(Corps.class.getResourceAsStream("/data/heralisz_utils/zombies_28dec/corps.json"), StandardCharsets.UTF_8)) {
            JsonObject tout = JsonParser.parseReader(r).getAsJsonObject();
            JsonObject tenues = tout.getAsJsonObject("tenues");
            if (tout.has("image") && tout.has("eclats")) {
                imageL = tout.getAsJsonArray("image").get(0).getAsInt();
                imageH = tout.getAsJsonArray("image").get(1).getAsInt();
                JsonArray ec = tout.getAsJsonArray("eclats");
                float[] lus = new float[ec.size() * 4];
                lire(ec, lus, 4);
                eclats = lus;
            }
            for (var e : tenues.entrySet()) {
                Tenue t;
                try {
                    t = Tenue.valueOf(e.getKey());
                } catch (IllegalArgumentException ex) {
                    continue;
                }
                Corps c = new Corps(e.getValue().getAsJsonObject());
                PAR_TENUE[t.ordinal()] = c;
                if (premier == null) premier = c;
            }
        } catch (Exception ex) {
            HeraliszUtils.LOG.error("[zombies] corps.json illisible : les zombies du 28/12 ne peuvent pas se dessiner", ex);
        }
        if (premier == null) premier = new Corps(vide());
        for (int i = 0; i < PAR_TENUE.length; i++) if (PAR_TENUE[i] == null) PAR_TENUE[i] = premier;
        lu = true;
    }

    private static JsonObject vide() {
        JsonObject o = new JsonObject();
        JsonArray pose = new JsonArray(), pivots = new JsonArray();
        for (int i = 0; i < OS; i++) {
            JsonArray a = new JsonArray(), b = new JsonArray();
            for (int k = 0; k < 6; k++) a.add(0);
            for (int k = 0; k < 3; k++) b.add(0);
            pose.add(a);
            pivots.add(b);
        }
        o.add("pose", pose);
        o.add("pivots", pivots);
        o.add("boites", new JsonArray());
        o.addProperty("etat0", "0");
        o.addProperty("casque", false);
        o.addProperty("gilet", false);
        o.addProperty("coiffe", false);
        JsonArray s = new JsonArray();
        s.add(7);
        s.add(7);
        o.add("semelles", s);
        o.addProperty("lieu", "ville");
        return o;
    }

    /** Repère de chaque os au repos (ou à plat ventre), dans le modèle : calculé une fois par tenue. */
    private Matrix4f[] versOs(boolean rampe) {
        Matrix4f[] v = rampe ? versOsRampe : versOs;
        if (v == null) {
            float[] p = pose.clone();
            if (rampe) poseRampe(p);
            Matrix4f[] m = new Matrix4f[OS];
            v = new Matrix4f[OS];
            for (int i = 0; i < OS; i++) {
                m[i] = PARENTS[i] < 0 ? new Matrix4f() : new Matrix4f(m[PARENTS[i]]);
                m[i].translate(pivots[i * 3] + p[i * 6 + 3], pivots[i * 3 + 1] + p[i * 6 + 4], pivots[i * 3 + 2] + p[i * 6 + 5])
                        .rotateZ(p[i * 6 + 2]).rotateY(p[i * 6 + 1]).rotateX(p[i * 6]);
                v[i] = new Matrix4f(m[i]).invert();
            }
            if (rampe) versOsRampe = v;
            else versOs = v;
        }
        return v;
    }

    /** Vrai si la tenue a une boîte pour ce morceau (un morceau sans boîte n'existe pas sur cette tenue). */
    public boolean existe(int morceau) {
        for (int m : boiteMorceau) if (m == morceau) return true;
        return false;
    }

    /** Centre de la première boîte d'un morceau, dans le repère de son os : (x, y, z, os) ; null si la tenue n'en a pas. */
    public float[] centre(int morceau) {
        for (int i = 0; i < boiteMorceau.length; i++) {
            if (boiteMorceau[i] != morceau) continue;
            int k = i * 6;
            return new float[]{(boites[k] + boites[k + 3]) * 0.5f, (boites[k + 1] + boites[k + 4]) * 0.5f, (boites[k + 2] + boites[k + 5]) * 0.5f, boiteOs[i]};
        }
        return null;
    }

    /**
     * Le morceau que touche une balle : départ et direction dans le repère du modèle au repos (16 unités par bloc). Le premier
     * morceau encore là sur son trajet ; si elle passe à côté de tout (le corps bouge, la boîte du jeu est plus large), le morceau
     * encore là le plus proche de sa ligne. -1 seulement si plus rien n'est là.
     *
     * @param partis un bit par morceau qu'une balle traverse sans rien toucher ({@link Morceaux#partis} de l'état effectif)
     * @param rampe  vrai si le zombie est à plat ventre
     */
    public int morceauTouche(float ox, float oy, float oz, float dx, float dy, float dz, long partis, boolean rampe) {
        Matrix4f[] v = versOs(rampe);
        Vector3f o = new Vector3f(), d = new Vector3f();
        int mieux = -1, proche = -1;
        float tMieux = Float.MAX_VALUE, ecart = Float.MAX_VALUE;
        for (int i = 0; i < boiteMorceau.length; i++) {
            int m = boiteMorceau[i];
            if ((partis >>> (2 * m) & 1L) != 0) continue;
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
            if (touche && t1 >= 0f) {
                float t = Math.max(t0, 0f);
                if (t < tMieux) {
                    tMieux = t;
                    mieux = m;
                }
            } else if (mieux < 0) {
                // distance de la ligne au centre de la boîte
                float cx = (boites[k] + boites[k + 3]) * 0.5f - o.x, cy = (boites[k + 1] + boites[k + 4]) * 0.5f - o.y, cz = (boites[k + 2] + boites[k + 5]) * 0.5f - o.z;
                float l2 = d.lengthSquared();
                float s = l2 < 1.0e-9f ? 0f : Math.max(0f, (cx * d.x + cy * d.y + cz * d.z) / l2);
                float ex = cx - s * d.x, ey = cy - s * d.y, ez = cz - s * d.z;
                float e2 = ex * ex + ey * ey + ez * ez;
                if (e2 < ecart) {
                    ecart = e2;
                    proche = m;
                }
            }
        }
        return mieux >= 0 ? mieux : proche;
    }
}
