package fr.heralisz.utils.ambiance;

/**
 * Couleurs du ciel en dégradé (24/12) : haut profond, bas clair et un peu chaud, côté du soleil doré le matin et le soir, nuages
 * doux, gris bleuté sous la pluie. Le bas du ciel et la brume du terrain ont la même couleur ({@link Brouillard}) : aucune
 * ligne entre les deux. La nuit et dans les zones à brume colorée (radiation, gaz), le ciel d'avant revient tel quel.
 * Dessin : {@link Ciel} et shaders/core/ciel_degrade. Aucune classe de Minecraft ici : le même calcul est refait hors du jeu pour
 * les images de contrôle (maquettes/visuel_24dec/outils/paysage/ambiance24.py, mêmes noms de réglages).
 */
final class PaletteCiel {
    // ------------------------------------------------------------------------------------------------------- RÉGLAGES
    /** Hauteurs du soleil des tables ci-dessous (0 : à l'horizon, 1 : à midi). Couleurs : rouge, vert, bleu, 0 à 255. */
    static final float[] HEURES = {-0.10f, 0.03f, 0.14f, 0.30f, 0.55f, 1.00f};
    static final float[][] C_HAUT = {{38, 50, 98}, {52, 72, 134}, {62, 98, 170}, {58, 108, 196}, {52, 110, 208}, {50, 110, 212}};
    static final float[][] C_MILIEU = {{88, 84, 128}, {128, 122, 168}, {140, 160, 206}, {130, 172, 226}, {118, 170, 234}, {116, 170, 236}};
    /** Bas du ciel (et brume du terrain), dos au soleil puis du côté du soleil. */
    static final float[][] C_BAS = {{150, 120, 140}, {198, 162, 166}, {212, 192, 188}, {206, 210, 214}, {198, 215, 232}, {194, 214, 236}};
    static final float[][] C_BAS_SOLEIL = {{236, 118, 66}, {255, 150, 76}, {255, 190, 116}, {244, 216, 180}, {218, 220, 216}, {200, 216, 234}};
    /** Nuages : partie au soleil, ventre à l'ombre. */
    static final float[][] C_NUAGE_CLAIR = {{190, 104, 92}, {255, 168, 118}, {255, 206, 160}, {255, 236, 212}, {255, 250, 242}, {255, 252, 247}};
    static final float[][] C_NUAGE_OMBRE = {{70, 62, 98}, {136, 110, 142}, {168, 150, 176}, {178, 186, 208}, {184, 200, 222}, {188, 204, 226}};
    /** Lueur autour du soleil et couleur du disque, selon sa hauteur. */
    static final float[] HALO_HEURES = {0.00f, 0.20f, 0.50f, 1.00f};
    static final float[][] C_HALO = {{255, 138, 84}, {255, 176, 124}, {255, 230, 196}, {255, 247, 230}};
    static final float[][] C_DISQUE = {{255, 40, 90}, {255, 190, 140}, {255, 245, 219}, {255, 255, 255}};
    /**
     * Lever et coucher (26/12), selon la hauteur du soleil : couleurs franches au lieu d'une lueur presque blanche. Lueur et disque du soleil, voile rose au-dessus
     * de l'or, anneau rose à l'opposé, nuages éclairés de près (orange) ou de loin (rose), ventre des nuages (violet). Le bas du ciel ne change pas : c'est la
     * couleur de la brume. SOIR_DEBUT, SOIR_FIN : hauteurs où ces couleurs sont absentes, puis entières.
     */
    static final float SOIR_DEBUT = 0.52f, SOIR_FIN = 0.18f;
    static final float[] SOIR_HEURES = {0.00f, 0.10f, 0.26f, 0.50f};
    static final float[][] S_LUEUR = {{255, 116, 72}, {255, 138, 78}, {255, 172, 100}, {255, 230, 196}};
    static final float[][] S_DISQUE = {{255, 90, 72}, {255, 128, 96}, {255, 235, 205}, {255, 247, 226}};
    static final float[][] S_ROSE = {{206, 98, 118}, {232, 128, 128}, {240, 160, 150}, {206, 196, 212}};
    static final float[][] S_ANNEAU = {{196, 128, 150}, {214, 150, 164}, {214, 176, 190}, {190, 196, 216}};
    static final float[][] S_NUAGE_PRES = {{255, 124, 78}, {255, 160, 96}, {255, 196, 132}, {255, 244, 226}};
    static final float[][] S_NUAGE_LOIN = {{206, 112, 130}, {244, 160, 160}, {255, 194, 180}, {255, 248, 242}};
    static final float[][] S_NUAGE_VENTRE = {{92, 66, 104}, {128, 96, 134}, {158, 138, 170}, {182, 192, 214}};
    /** Ciel couvert (haut, bas), nuages gris (clair, ombre). */
    static final float[] GRIS_HAUT = {104, 130, 168}, GRIS_BAS = {190, 202, 210}, GRIS_CLAIR = {214, 220, 226}, GRIS_OMBRE = {156, 169, 188};
    /** Sous la pluie, tout le ciel est multiplié par cette couleur ; un orage l'assombrit encore un peu. */
    static final float[] PLUIE_FORCE = {0.70f, 0.735f, 0.775f};
    static final float ORAGE_FORCE = 0.80f;
    /** Matin et soir dans la neige : part de rose et d'or dans la brume blanche (0 : aucune). */
    static final float FROID_DORE = 0.45f;
    /** Brume du matin : du côté du soleil (dorée), dos au soleil (blanc cassé). */
    static final float[] MATIN_SOLEIL = {252, 226, 184}, MATIN_DOS = {222, 218, 212};
    /** Épaisseur de la brume claire au-dessus de l'horizon (plus grand : monte plus haut) et sa forme. */
    static final float BRUME_HAUT = 0.27f, BRUME_FORME = 2.0f;
    /** Moitié de brume du terrain par temps clair, en part de la distance de vue : sert d'étalon à l'épaisseur. */
    static final float BRUME_ETALON = 0.8125f;
    /** Part du ciel couverte de nuages : seuil par ciel dégagé, puis par ciel couvert (plus petit : plus de nuages). */
    static final float NUAGES_CLAIR = 0.70f, NUAGES_COUVERT = 0.06f;
    /** Douceur du bord des nuages : ciel dégagé (assez nets), ciel couvert (fondus les uns dans les autres). */
    static final float BORD_CLAIR = 0.22f, BORD_COUVERT = 0.55f;
    /** Vitesse des nuages (tours de l'image par seconde). */
    static final double NUAGES_VENT = 0.00045;
    // ----------------------------------------------------------------------------------------------------------------

    static final float[] haut = new float[3], milieu = new float[3], bas = new float[3], basSoleil = new float[3];
    static final float[] nuageClair = new float[3], nuageOmbre = new float[3], halo = new float[3], disque = new float[3];
    /** Lever et coucher : voile rose, anneau rose à l'opposé, nuages loin du soleil (nuageClair : près de lui). */
    static final float[] rose = new float[3], anneau = new float[3], nuageLoin = new float[3];
    private static final float[] TABLE = new float[3];
    /** Force de ces couleurs (0 : le ciel d'avant) ; soirPermis : interrupteur, {@link Rendu}. */
    static float soir;
    static boolean soirPermis = true;
    /** Direction du soleil (est-ouest, hauteur) : il tourne dans le plan est-ouest. */
    static float soleilX, soleilY;
    static float haloForce, nuagesForce, nuagesSeuil, nuagesBord;

    private PaletteCiel() {}

    /**
     * Toutes les couleurs de l'image en cours. heure : 0 à 1 (Level.getTimeOfDay) ; nuances : écart de couleur du biome (1 : aucun) ;
     * eclair : 0 à 1.
     */
    static void calculer(float heure, float nuages, float pluie, float orage, float eclair, float nuit, float[] nuances) {
        double a = heure * 2 * Math.PI;
        float s = (float) Math.cos(a);
        soleilX = (float) -Math.sin(a);
        soleilY = s;
        float jour = Math.max(0f, Math.min(1f, s * 2f + 0.5f));
        table(s, C_HAUT, haut);
        table(s, C_MILIEU, milieu);
        table(s, C_BAS, bas);
        table(s, C_BAS_SOLEIL, basSoleil);
        table(s, C_NUAGE_CLAIR, nuageClair);
        table(s, C_NUAGE_OMBRE, nuageOmbre);
        Lumiere.parHauteur(Math.max(0f, s), HALO_HEURES, C_HALO, halo);
        Lumiere.parHauteur(Math.max(0f, s), HALO_HEURES, C_DISQUE, disque);
        float f = 0.25f + 0.75f * jour;
        for (int k = 0; k < 3; k++) {
            float gh = GRIS_HAUT[k] / 255f * f, gb = GRIS_BAS[k] / 255f * f;
            float p = (1f + (PLUIE_FORCE[k] - 1f) * pluie) * (1f + (ORAGE_FORCE - 1f) * orage);
            haut[k] = eclaire(mix(haut[k] * nuances[k], gh, 0.80f * nuages) * p, eclair, k);
            milieu[k] = eclaire(mix(milieu[k] * nuances[k], mix(gh, gb, 0.55f), 0.80f * nuages) * p, eclair, k);
            bas[k] = eclaire(mix(bas[k], gb, 0.75f * nuages) * p, eclair, k);
            basSoleil[k] = eclaire(mix(basSoleil[k], gb, 0.85f * nuages) * p, eclair, k);
            nuageClair[k] = eclaire(mix(nuageClair[k], GRIS_CLAIR[k] / 255f * f, 0.85f * nuages) * p, eclair, k);
            nuageOmbre[k] = eclaire(mix(nuageOmbre[k], GRIS_OMBRE[k] / 255f * f, 0.85f * nuages) * p, eclair, k);
            halo[k] /= 255f;
            disque[k] /= 255f;
        }
        haloForce = (1f - nuit) * (1f - 0.85f * nuages) * (1f - pluie);
        soir = soirPermis ? haloForce * (1f - Lumiere.lisse(SOIR_FIN, SOIR_DEBUT, s)) : 0f;
        System.arraycopy(nuageClair, 0, nuageLoin, 0, 3);
        if (soir > 0f) {
            float h = Math.max(0f, s);
            vers(halo, h, S_LUEUR, soir);
            vers(disque, h, S_DISQUE, soir);
            vers(rose, h, S_ROSE, 1f);
            vers(anneau, h, S_ANNEAU, 1f);
            vers(nuageClair, h, S_NUAGE_PRES, soir);
            vers(nuageLoin, h, S_NUAGE_LOIN, soir);
            vers(nuageOmbre, h, S_NUAGE_VENTRE, 0.9f * soir);
        }
        nuagesForce = mix(0.86f, 0.94f, nuages) * (1f - nuit);
        nuagesSeuil = mix(NUAGES_CLAIR, NUAGES_COUVERT, nuages);
        nuagesBord = mix(BORD_CLAIR, BORD_COUVERT, nuages);
    }

    /** Couleur du bas du ciel dans une direction horizontale (x, z) : c'est aussi celle de la brume quand on regarde par là. */
    static void basVers(float x, float z, float[] sortie) {
        float k = coteSoleil(x, z);
        for (int i = 0; i < 3; i++) {
            sortie[i] = mix(bas[i], basSoleil[i], k);
        }
    }

    /** Brume du matin dans une direction : dorée face au soleil. clarte : 1 le jour, plus bas avant l'aube. */
    static void matinVers(float x, float z, float clarte, float[] sortie) {
        float k = coteSoleil(x, z);
        for (int i = 0; i < 3; i++) {
            sortie[i] = mix(MATIN_DOS[i], MATIN_SOLEIL[i], k) / 255f * clarte;
        }
    }

    /** Ce que l'eau reflète du ciel au-dessus de l'horizon quand on regarde dans une direction : rosi au lever et au coucher. */
    static void refletVers(float x, float z, float[] sortie) {
        float k = coteSoleil(x, z);
        for (int i = 0; i < 3; i++) {
            sortie[i] = mix(milieu[i], mix(anneau[i], rose[i], k), soir * (0.30f + 0.45f * k));
        }
    }

    /** 0 : dos au soleil .. 1 : face au soleil, dans une direction horizontale (x, z). */
    private static float coteSoleil(float x, float z) {
        float n = (float) Math.sqrt(x * x + z * z);
        float a = n > 1e-6f ? x * Math.signum(soleilX) / n : 0f;
        return (float) Math.pow(Lumiere.lisse(-0.35f, 1f, a), 1.5);
    }

    /**
     * Retour vers le ciel d'avant (k : 0 à 1) : la nuit, et quand une zone (radiation, gaz...) a donné sa couleur à la brume.
     * avant : couleur du ciel d'avant ; brume : couleur finale de la brume.
     */
    static void versAvant(float k, float ecart, float[] avant, float[] brume) {
        for (int i = 0; i < 3; i++) {
            haut[i] = mix(haut[i], avant[i], k);
            milieu[i] = mix(milieu[i], avant[i], k);
            bas[i] = mix(bas[i], brume[i], k);
            basSoleil[i] = mix(basSoleil[i], brume[i], k);
        }
        haloForce *= 1f - ecart;
        soir *= 1f - ecart;
        nuagesForce *= 1f - ecart;
    }

    /** Épaisseur de la brume du ciel : plus celle du terrain est proche, plus elle monte (sinon les arbres noyés s'y découpent). */
    static float epaisseur(float debut, float fin, float vue) {
        float moitie = Math.max(0.5f * (debut + fin), 8f);
        return BRUME_HAUT * (float) Math.pow(Math.max(1f, BRUME_ETALON * vue / moitie), 1.2);
    }

    private static void table(float s, float[][] t, float[] sortie) {
        Lumiere.parHauteur(s, HEURES, t, sortie);
        for (int k = 0; k < 3; k++) sortie[k] /= 255f;
    }

    /** c se rapproche (part : 0 à 1) de la couleur du lever ou du coucher à cette hauteur du soleil. */
    private static void vers(float[] c, float h, float[][] t, float part) {
        Lumiere.parHauteur(h, SOIR_HEURES, t, TABLE);
        for (int k = 0; k < 3; k++) c[k] = mix(c[k], TABLE[k] / 255f, part);
    }

    private static float eclaire(float c, float eclair, int k) {
        return c + ((k == 2 ? 1f : 0.85f) - c) * 0.45f * eclair;
    }

    private static float mix(float a, float b, float t) {
        return a + (b - a) * t;
    }
}
