package fr.heraliz.quetes.client;

import fr.heraliz.quetes.entite.Pnj;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;

/**
 * Les gestes des PNJ (28/12, planche pnj_v2 : « façon MMO-RPG ») : Varga les mains dans le dos, qui surveille, parle à sa radio, montre la
 * carte ou désigne du doigt ; Mila qui fait sauter une pièce, regarde un bijou, invite ; le Guide appuyé sur son bâton, qui salue, lit sa
 * boussole, montre le chemin. Un PNJ qu'on écoute hoche la tête.
 *
 * <p>Tout se passe pendant le dessin du PNJ, donc seulement s'il est à l'écran ; au-delà de {@link #PRES} blocs il garde sa pose de
 * repos sans rien calculer. Aucun objet créé par image : un état par PNJ rencontré, des tableaux fixes.
 */
final class Gestes {
    /** Au-delà (en blocs), le PNJ ne bouge plus. */
    private static final double PRES = 16;
    /** Un geste dure ce temps (en ticks), puis le PNJ en change ou revient à son repos. */
    private static final int DUREE = 130;
    /** Objets montrés (bits de {@link Etat#objets}) et poses de main ({@code com.caracrea.client.Pnj2}). */
    static final int OBJET_A = 1, OBJET_B = 2;
    private static final int REPOS = 0, PRISE = 1, INDEX = 2;

    /** Un geste : rotations (tête, buste, bras droit, bras gauche, jambe droite, jambe gauche ; x, y, z chacune), objet montré, mains. */
    private record Geste(float[] angles, int objets, int mainDroite, int mainGauche, boolean agite) {
    }

    /** Les gestes d'un PNJ : son repos, son salut quand on lui parle, sa pose d'écoute, ses attentes quand on est près. */
    private record Jeu(Geste repos, Geste accueil, Geste parle, Geste[] attentes) {
    }

    private static Geste g(int objets, int droite, int gauche, boolean agite, float... a) {
        float[] angles = new float[18];
        System.arraycopy(a, 0, angles, 0, Math.min(a.length, 18));
        return new Geste(angles, objets, droite, gauche, agite);
    }

    //                                   tête            buste          bras droit        bras gauche       jambe d.    jambe g.
    private static final Jeu VARGA;
    private static final Jeu MILA;
    private static final Jeu GUIDE;

    static {
        Geste dos = g(0, REPOS, REPOS, false, .02F, 0, 0, 0, 0, 0, .50F, 0, -.32F, .50F, 0, .32F);
        VARGA = new Jeu(dos,
                g(0, INDEX, REPOS, false, 0, .45F, 0, 0, .10F, 0, -1.45F, .62F, 0, .45F, 0, .30F),                          // désigne
                g(OBJET_B, REPOS, PRISE, false, .48F, .06F, 0, .07F, 0, 0, -1.05F, -.42F, 0, -1.0F, .30F, 0),              // la carte
                new Geste[]{g(0, REPOS, REPOS, false, -.06F, -.75F, 0, 0, -.12F, 0, .50F, 0, -.32F, .50F, 0, .32F),        // surveille
                        g(OBJET_A, PRISE, REPOS, false, .10F, .18F, .06F, 0, 0, 0, -1.62F, -.34F, 0, .10F, 0, -.06F)});     // la radio
        Geste calme = g(0, REPOS, REPOS, false, 0, 0, 0, 0, 0, 0, .08F, 0, .06F, .10F, 0, -.06F);
        MILA = new Jeu(calme,
                g(0, REPOS, REPOS, false, -.03F, .10F, -.09F, 0, 0, 0, .08F, 0, .06F, -1.05F, -.15F, -.06F, -.12F, 0, .03F), // invite
                g(OBJET_B, PRISE, REPOS, false, .24F, .12F, .12F, 0, 0, 0, -1.42F, -.40F, 0, -.15F, .1F, .02F),              // le bijou
                new Geste[]{g(OBJET_A, PRISE, REPOS, false, .22F, .42F, .04F, 0, .06F, .03F, -1.02F, .06F, .05F, .12F, 0, -.10F, 0, 0, 0, -.10F, 0, -.04F),   // la pièce
                        g(OBJET_A, PRISE, REPOS, true, -.28F, .50F, .04F, 0, .06F, .03F, -1.16F, .06F, .05F, .12F, 0, -.10F),                                    // la fait sauter
                        g(0, REPOS, REPOS, false, .42F, .50F, 0, 0, 0, 0, -.38F, .10F, .02F, .10F, 0, -.06F)});                                                   // range
        Geste appuye = g(0, PRISE, REPOS, false, .03F, -.12F, .06F, .05F, 0, .04F, -.62F, 0, .10F, .10F, 0, -.06F, 0, 0, 0, -.14F, 0, 0);
        GUIDE = new Jeu(appuye,
                g(0, PRISE, REPOS, true, -.05F, .18F, -.06F, .05F, 0, .04F, -.62F, 0, .10F, -.25F, 0, -2.60F, 0, 0, 0, -.14F, 0, 0),     // salue
                appuye,
                new Geste[]{g(OBJET_A, PRISE, PRISE, false, .48F, .10F, 0, .05F, 0, .04F, -.62F, 0, .10F, -1.02F, .36F, 0, 0, 0, 0, -.14F, 0, 0),   // la boussole
                        g(0, PRISE, INDEX, false, -.02F, -.40F, 0, .05F, 0, .04F, -.62F, 0, .10F, -1.40F, -.72F, 0, 0, 0, 0, -.14F, 0, 0)});         // montre le chemin
    }

    /** L'état d'un PNJ rencontré. */
    static final class Etat {
        final float[] angles = new float[18];
        /** Objets montrés ({@link #OBJET_A}, {@link #OBJET_B}) ; main droite (bits 4 à 7) et gauche (bits 0 à 3). */
        int objets, mains;
        private float age = Float.NaN;
        private Geste geste;
        private boolean parlait, fige;
        private float debutParole;
    }

    private static final Int2ObjectOpenHashMap<Etat> ETATS = new Int2ObjectOpenHashMap<>();

    private Gestes() {
    }

    static void vider() {
        ETATS.clear();
    }

    private static Jeu jeu(String id) {
        return switch (id) {
            case "varga" -> VARGA;
            case "mila" -> MILA;
            case "guide" -> GUIDE;
            default -> null;
        };
    }

    /** Ce PNJ a des gestes (Varga, Mila, le Guide). */
    static boolean connu(String id) {
        return jeu(id) != null;
    }

    /** L'état du PNJ à cet instant ({@code age} : ticks, avec la fraction de l'image), ou null s'il n'a pas de gestes. */
    static Etat etat(Pnj e, float age) {
        Jeu jeu = jeu(e.pnjId());
        if (jeu == null) {
            return null;
        }
        Etat etat = ETATS.get(e.getId());
        if (etat == null) {
            etat = new Etat();
            ETATS.put(e.getId(), etat);
        }
        if (age == etat.age) {
            return etat;        // déjà fait pour cette image (le modèle puis la couche du corps)
        }
        float dt = Float.isNaN(etat.age) ? 100 : Mth.clamp(age - etat.age, 0, 100);
        etat.age = age;
        Minecraft mc = Minecraft.getInstance();
        boolean parle = EcranDialogue.entiteEnCours() == e.getId();
        boolean pres = parle || mc.player != null && mc.player.distanceToSqr(e) < PRES * PRES;
        Geste cible = jeu.repos;
        if (parle) {
            if (!etat.parlait) {
                etat.debutParole = age;
            }
            cible = age - etat.debutParole < 50 ? jeu.accueil : jeu.parle;
        } else if (pres) {
            // un tirage par tranche de temps et par PNJ, le même pour tout le monde : deux fois sur cinq un geste, sinon le repos
            int tranche = (int) ((e.tickCount + e.getId() * 37L) / DUREE);
            int tirage = (tranche * 0x9E3779B1 ^ e.getId() * 0x85EBCA77) >>> 8;
            if (tirage % 5 < 2) {
                cible = jeu.attentes[tirage / 5 % jeu.attentes.length];
            }
        }
        etat.parlait = parle;
        if (!pres && etat.fige) {
            return etat;        // loin, déjà figé au repos : rien à calculer
        }
        etat.fige = !pres;
        etat.geste = pres ? cible : jeu.repos;
        float k = pres ? 1 - (float) Math.exp(-dt * 0.30F) : 1;
        float[] a = etat.angles, c = etat.geste.angles;
        for (int i = 0; i < 18; i++) {
            a[i] += (c[i] - a[i]) * k;
        }
        // l'objet et la pose de la main changent quand le bras est presque arrivé
        float ecart = Math.abs(a[6] - c[6]) + Math.abs(a[9] - c[9]) + Math.abs(a[11] - c[11]);
        if (ecart < 0.35F || !pres) {
            etat.objets = etat.geste.objets;
            etat.mains = etat.geste.mainDroite << 4 | etat.geste.mainGauche;
        }
        return etat;
    }

    /** Pose le geste sur les os du modèle (après l'animation de Minecraft) et y ajoute la vie : souffle, hochements, main qui s'agite. */
    static void poser(PlayerModel<Pnj> m, Pnj e, float age) {
        Etat etat = etat(e, age);
        if (etat == null) {
            return;
        }
        float[] a = etat.angles;
        boolean pres = etat.geste != null && (etat.parlait || Minecraft.getInstance().player != null && Minecraft.getInstance().player.distanceToSqr(e) < PRES * PRES);
        float souffle = pres ? Mth.sin(age * 0.09F + e.getId()) : 0;
        float hoche = etat.parlait ? 0.07F * Mth.sin(age * 0.38F) * Math.max(0, Mth.sin(age * 0.045F)) : 0;
        float agite = pres && etat.geste.agite ? Mth.sin(age * 0.55F) : 0;
        m.head.xRot += a[0] + hoche;
        m.head.yRot += a[1] + 0.025F * souffle;
        m.head.zRot = a[2];
        tourner(m.body, a[3], a[4], a[5]);
        boolean salue = a[11] < -1;      // bras gauche levé : c'est lui qui s'agite (le salut du Guide), sinon le droit (la pièce de Mila)
        tourner(m.rightArm, a[6] - (salue ? 0 : 0.14F * agite), a[7], a[8] + 0.02F * souffle);
        tourner(m.leftArm, a[9], a[10], a[11] - 0.02F * souffle + (salue ? 0.22F * agite : 0));
        tourner(m.rightLeg, a[12], a[13], a[14]);
        tourner(m.leftLeg, a[15], a[16], a[17]);
        m.hat.copyFrom(m.head);
        m.jacket.copyFrom(m.body);
        m.rightSleeve.copyFrom(m.rightArm);
        m.leftSleeve.copyFrom(m.leftArm);
        m.rightPants.copyFrom(m.rightLeg);
        m.leftPants.copyFrom(m.leftLeg);
    }

    private static void tourner(ModelPart os, float x, float y, float z) {
        os.xRot = x;
        os.yRot = y;
        os.zRot = z;
    }
}
