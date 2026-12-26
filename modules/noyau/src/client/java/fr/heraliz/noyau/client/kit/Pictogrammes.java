package fr.heraliz.noyau.client.kit;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.gui.GuiGraphics;
import org.joml.Matrix4f;

/**
 * Pictogrammes de nos écrans (23/12, demande du propriétaire : des interfaces propres et qui se comprennent d'un coup
 * d'œil) : dessinés en formes sur une grille de 16 x 16, bords adoucis d'un pixel d'écran, donc nets à toutes les tailles
 * et à toutes les échelles (la planche d'icônes en images de 16 points sortait pixelisée). Rien n'est chargé ni alloué.
 * <p>
 * {@link #dessiner} vide le tampon des formes une fois à la fin ({@link #centrer} non). Couleur opaque conseillée : les parties d'un dessin se
 * recouvrent. Les trous (yeux du crâne, serrure…) prennent la couleur du verre.
 */
public final class Pictogrammes {
    private Pictogrammes() {
    }

    public static final int MEMBRES = 0, CRANE = 1, VISEUR = 2, DRAPEAU = 3, PIECE = 4, HORLOGE = 5, COEUR = 6, ETOILE = 7, COUPE = 8,
            CADENAS = 9, COCHE = 10, SUITE = 11, PLUS = 12, LISTE = 13, ECLAIR = 14, LOUPE = 15, COFFRE = 16, BOUCLIER = 17, REPERE = 18,
            RECYCLER = 19, SAC = 20, CADEAU = 21, HAUT = 22, BAS = 23, RETIRER = 24, ALERTE = 25, COURONNE = 26, CLE = 27, PORTE = 28, MARTEAU = 29,
            BOUCLIER_FENDU = 30, CORPS = 31, VISAGE = 32, OEIL = 33, CHEVEUX = 34, TSHIRT = 35, PANTALON = 36, CHAUSSURE = 37, CICATRICE = 38,
            DE = 39, ESSENCE = 40, CLE_PLATE = 41, NOMBRE = 42;

    private static final int TROU = Palette.argb(Palette.VERRE, 255);
    /** Pentagone étoilé (rayon 6,6 et 2,9, centre 8 ; 8,6), calculé une fois. */
    private static final float[] BRANCHES = new float[20];

    static {
        for (int i = 0; i < 10; i++) {
            double t = Math.PI * i / 5.0;
            float r = i % 2 == 0 ? 6.6f : 2.9f;
            BRANCHES[2 * i] = 8f + r * (float) Math.sin(t);
            BRANCHES[2 * i + 1] = 8.6f - r * (float) Math.cos(t);
        }
    }

    /** Dessin en cours (fil de rendu seulement) : origine, taille d'une case de la grille, pixel d'écran, couleur. */
    private static VertexConsumer vc;
    private static Matrix4f m;
    private static float ox, oy, k, px;
    private static int c;

    /** Dessine le pictogramme dans le carré de côté {@code taille} dont le coin haut gauche est (x, y). */
    public static void dessiner(GuiGraphics g, int picto, float x, float y, float taille, int argb) {
        tracer(Formes.tampon(g), g.pose().last().pose(), picto, x, y, taille, argb);
        g.flush();
    }

    /** Pareil, centré en (cx, cy) et sans vider le tampon : pour les listes, avec les autres formes de l'écran. */
    public static void centrer(VertexConsumer tampon, Matrix4f pose, int picto, float cx, float cy, float taille, int argb) {
        tracer(tampon, pose, picto, cx - taille / 2f, cy - taille / 2f, taille, argb);
    }

    private static void tracer(VertexConsumer tampon, Matrix4f pose, int picto, float x, float y, float taille, int argb) {
        if ((argb >>> 24) == 0 || taille <= 0f) return;
        vc = tampon;
        m = pose;
        ox = x;
        oy = y;
        k = taille / 16f;
        px = Formes.pixel();
        c = argb;
        switch (picto) {
            case MEMBRES -> {
                int devant = c;
                c = Palette.argb(argb & 0xFFFFFF, Math.round((argb >>> 24) * 0.55f));
                disque(11.4f, 5.6f, 2.2f);
                buste(11.4f, 13.6f, 3.8f);
                c = devant;
                disque(6f, 5f, 2.8f);
                buste(6f, 13.8f, 4.9f);
            }
            case CRANE -> {
                disque(8f, 7.1f, 5.6f);
                rect(5.2f, 9.6f, 10.8f, 14f);
                c = TROU;
                disque(5.8f, 7.4f, 1.55f);
                disque(10.2f, 7.4f, 1.55f);
                rect(6.7f, 11.8f, 7.3f, 14f);
                rect(8.7f, 11.8f, 9.3f, 14f);
            }
            case VISEUR -> {
                anneau(8f, 8f, 4.9f, 1.3f, 0f, 1f);
                trait(8f, 1.2f, 8f, 4f, 1.3f);
                trait(8f, 12f, 8f, 14.8f, 1.3f);
                trait(1.2f, 8f, 4f, 8f, 1.3f);
                trait(12f, 8f, 14.8f, 8f, 1.3f);
                disque(8f, 8f, 1.2f);
            }
            case DRAPEAU -> {
                trait(3.8f, 1.8f, 3.8f, 14.2f, 1.4f);
                // deux moitiés penchées : le bout fendu du drapeau, sans trou
                quatre(4.4f, 2.4f, 4.4f, 5.95f, 10.6f, 5.95f, 13.6f, 2.4f);
                quatre(4.4f, 5.9f, 4.4f, 9.4f, 13.6f, 9.4f, 10.6f, 5.9f);
            }
            case PIECE -> {
                anneau(8f, 8f, 5.7f, 1.4f, 0f, 1f);
                trait(6.2f, 5.7f, 6.2f, 10.3f, 1.4f);
                trait(9.8f, 5.7f, 9.8f, 10.3f, 1.4f);
                trait(6.2f, 8f, 9.8f, 8f, 1.4f);
            }
            case HORLOGE -> {
                anneau(8f, 8f, 5.7f, 1.4f, 0f, 1f);
                trait(8f, 8.2f, 8f, 4.9f, 1.3f);
                trait(8f, 8.2f, 10.4f, 9.6f, 1.3f);
            }
            case COEUR -> {
                disque(5.3f, 6.1f, 3.1f);
                disque(10.7f, 6.1f, 3.1f);
                quatre(2.72f, 7.7f, 8f, 13.9f, 13.28f, 7.7f, 8f, 4.6f);
            }
            case ETOILE -> {
                for (int i = 0; i < 10; i += 2) {
                    int a = (i + 9) % 10, b = i + 1;
                    quatre(8f, 8.6f, BRANCHES[2 * a], BRANCHES[2 * a + 1], BRANCHES[2 * i], BRANCHES[2 * i + 1], BRANCHES[2 * b], BRANCHES[2 * b + 1]);
                }
            }
            case COUPE -> {
                quatre(4.4f, 2.2f, 5.4f, 8.4f, 10.6f, 8.4f, 11.6f, 2.2f);
                buste(8f, 8.2f, -2.6f);
                anneau(4.4f, 5f, 2.1f, 1.1f, 0.5f, 1f);
                anneau(11.6f, 5f, 2.1f, 1.1f, 0f, 0.5f);
                rect(7.3f, 10f, 8.7f, 12.4f);
                rect(4.9f, 12.2f, 11.1f, 13.9f);
            }
            case CADENAS -> {
                anneau(8f, 6.2f, 3f, 1.5f, 0.75f, 1f);
                anneau(8f, 6.2f, 3f, 1.5f, 0f, 0.25f);
                rect(4.25f, 6.2f, 5.75f, 8f);
                rect(10.25f, 6.2f, 11.75f, 8f);
                rect(3.2f, 7.6f, 12.8f, 14f);
                c = TROU;
                disque(8f, 10.3f, 1.2f);
                rect(7.4f, 10.3f, 8.6f, 12.4f);
            }
            case COCHE -> {
                trait(3f, 8.4f, 6.5f, 11.9f, 1.9f);
                trait(6.5f, 11.9f, 13f, 4.6f, 1.9f);
            }
            case SUITE -> {
                trait(6f, 3.4f, 10.6f, 8f, 1.6f);
                trait(10.6f, 8f, 6f, 12.6f, 1.6f);
            }
            case PLUS -> {
                trait(8f, 3.4f, 8f, 12.6f, 1.8f);
                trait(3.4f, 8f, 12.6f, 8f, 1.8f);
            }
            case LISTE -> {
                rect(3f, 2.6f, 4.2f, 14.4f);
                rect(11.8f, 2.6f, 13f, 14.4f);
                rect(3f, 2.6f, 13f, 3.8f);
                rect(3f, 13.2f, 13f, 14.4f);
                rect(5.6f, 1.2f, 10.4f, 4.4f);
                rect(5.8f, 6.7f, 10.6f, 7.7f);
                rect(5.8f, 9.7f, 10.6f, 10.7f);
            }
            case ECLAIR -> {
                quatre(10f, 1.4f, 3.6f, 9.2f, 9f, 9.2f, 9.6f, 6.8f);
                quatre(6f, 14.6f, 12.4f, 6.8f, 7f, 6.8f, 6.6f, 9f);
            }
            case LOUPE -> {
                anneau(6.8f, 6.8f, 4.2f, 1.6f, 0f, 1f);
                trait(10.2f, 10.2f, 13.6f, 13.6f, 2f);
            }
            case COFFRE -> {
                quatre(2.4f, 7f, 13.6f, 7f, 12.6f, 3.2f, 3.4f, 3.2f);
                rect(2.4f, 7.8f, 13.6f, 13.6f);
                c = TROU;
                rect(6.7f, 6.2f, 9.3f, 10f);
                c = argb;
                rect(7.4f, 7f, 8.6f, 9.2f);
            }
            case BOUCLIER -> {
                quatre(8f, 1.4f, 2.6f, 3.4f, 2.6f, 8f, 8f, 8f);
                quatre(8f, 1.4f, 8f, 8f, 13.4f, 8f, 13.4f, 3.4f);
                quatre(2.6f, 8f, 4.4f, 11.8f, 8f, 14.6f, 8f, 8f);
                quatre(13.4f, 8f, 8f, 8f, 8f, 14.6f, 11.6f, 11.8f);
            }
            case REPERE -> {
                disque(8f, 6.2f, 4.5f);
                quatre(3.9f, 8f, 8f, 14.8f, 12.1f, 8f, 8f, 6f);
                c = TROU;
                disque(8f, 6.2f, 1.8f);
            }
            case RECYCLER -> {
                for (int i = 0; i < 3; i++) {
                    float de = i / 3f + 0.03f;
                    anneau(8f, 8.2f, 5f, 1.6f, de, de + 0.2f);
                    double t = (de + 0.29f) * 2 * Math.PI, t0 = (de + 0.19f) * 2 * Math.PI;
                    float s = (float) Math.sin(t0), n = (float) Math.cos(t0);
                    quatre(8f + 2.6f * s, 8.2f - 2.6f * n, 8f + 5f * (float) Math.sin(t), 8.2f - 5f * (float) Math.cos(t),
                            8f + 7.4f * s, 8.2f - 7.4f * n, 8f + 7.4f * s, 8.2f - 7.4f * n);
                }
            }
            case SAC -> {
                anneau(8f, 4.4f, 2.3f, 1.3f, 0.75f, 1f);
                anneau(8f, 4.4f, 2.3f, 1.3f, 0f, 0.25f);
                quatre(3.6f, 5f, 2.8f, 14.2f, 13.2f, 14.2f, 12.4f, 5f);
                c = TROU;
                rect(4.9f, 8.7f, 11.1f, 9.6f);
            }
            case CADEAU -> {
                rect(2.4f, 5f, 13.6f, 8f);
                rect(3.4f, 8.6f, 12.6f, 14.2f);
                anneau(5.9f, 3.5f, 1.6f, 1.1f, 0f, 1f);
                anneau(10.1f, 3.5f, 1.6f, 1.1f, 0f, 1f);
                c = TROU;
                rect(7.4f, 5f, 8.6f, 14.2f);
            }
            case HAUT -> {
                trait(8f, 3.6f, 8f, 12.8f, 1.8f);
                trait(4.2f, 7.4f, 8f, 3.4f, 1.8f);
                trait(8f, 3.4f, 11.8f, 7.4f, 1.8f);
            }
            case BAS -> {
                trait(8f, 3.2f, 8f, 12.4f, 1.8f);
                trait(4.2f, 8.6f, 8f, 12.6f, 1.8f);
                trait(8f, 12.6f, 11.8f, 8.6f, 1.8f);
            }
            case RETIRER -> {
                trait(4f, 4f, 12f, 12f, 1.8f);
                trait(12f, 4f, 4f, 12f, 1.8f);
            }
            case ALERTE -> {
                quatre(8f, 1.8f, 1.6f, 13.8f, 14.4f, 13.8f, 14.4f, 13.8f);
                c = TROU;
                rect(7.2f, 6.2f, 8.8f, 10.4f);
                rect(7.2f, 11.2f, 8.8f, 12.6f);
            }
            case COURONNE -> {
                quatre(2.2f, 4.4f, 3.4f, 11.2f, 8f, 11.2f, 8f, 10f);
                quatre(13.8f, 4.4f, 8f, 10f, 8f, 11.2f, 12.6f, 11.2f);
                quatre(8f, 2.4f, 4.6f, 10.8f, 11.4f, 10.8f, 11.4f, 10.8f);
                rect(3.4f, 11.8f, 12.6f, 13.6f);
            }
            case CLE -> {
                anneau(5.4f, 10.6f, 2.8f, 1.7f, 0f, 1f);
                trait(7.4f, 8.6f, 13f, 3f, 1.7f);
                trait(11f, 5f, 13.2f, 7.2f, 1.7f);
            }
            case PORTE -> {
                // cadre, battant entrouvert moins vif, poignée
                rect(2.56f, 0.32f, 4.16f, 15.68f);
                rect(4.16f, 0.32f, 13.44f, 1.92f);
                rect(11.84f, 1.92f, 13.44f, 15.68f);
                c = attenuer(argb, 0.55f);
                quatre(4.16f, 1.92f, 4.16f, 15.68f, 9.28f, 16.32f, 9.28f, 3.52f);
                c = argb;
                disque(8f, 8.8f, 0.88f);
            }
            case MARTEAU -> {
                c = attenuer(argb, 0.75f);
                trait(2.4f, 13.9f, 10.24f, 6.08f, 2.08f);
                c = argb;
                trait(5.6f, 2.4f, 13.9f, 10.7f, 3.84f);
            }
            case BOUCLIER_FENDU -> {
                quatre(8f, 1.4f, 2.6f, 3.4f, 2.6f, 8f, 8f, 8f);
                quatre(2.6f, 8f, 4.4f, 11.8f, 8f, 14.6f, 8f, 8f);
                c = attenuer(argb, 0.7f);
                quatre(8f, 1.4f, 8f, 8f, 13.4f, 8f, 13.4f, 3.4f);
                quatre(13.4f, 8f, 8f, 8f, 8f, 14.6f, 11.6f, 11.8f);
                c = TROU;
                trait(9.7f, 1.3f, 6.8f, 6.7f, 1.2f);
                trait(6.8f, 6.7f, 9.3f, 8.8f, 1.2f);
                trait(9.3f, 8.8f, 7.3f, 14.6f, 1.2f);
            }
            // créateur de personnage (lus par nom, par réflexion, dans le module voix : ne pas renommer)
            case CORPS -> {
                disque(8f, 3.2f, 2.3f);
                rect(5.4f, 6.2f, 10.6f, 11f);
                trait(3.9f, 7f, 3.5f, 11.2f, 1.7f);
                trait(12.1f, 7f, 12.5f, 11.2f, 1.7f);
                rect(5.4f, 11.4f, 7.7f, 15.2f);
                rect(8.3f, 11.4f, 10.6f, 15.2f);
            }
            case VISAGE -> {
                disque(8f, 8f, 6.3f);
                c = TROU;
                disque(5.7f, 6.8f, 1.05f);
                disque(10.3f, 6.8f, 1.05f);
                anneau(8f, 8.4f, 3f, 1.1f, 0.33f, 0.67f);
            }
            case OEIL -> {
                quatre(1.2f, 8f, 8f, 8f, 8f, 3.7f, 4.4f, 4.7f);
                quatre(14.8f, 8f, 11.6f, 4.7f, 8f, 3.7f, 8f, 8f);
                quatre(1.2f, 8f, 4.4f, 11.3f, 8f, 12.3f, 8f, 8f);
                quatre(14.8f, 8f, 8f, 8f, 8f, 12.3f, 11.6f, 11.3f);
                c = TROU;
                disque(8f, 8f, 3f);
                c = argb;
                disque(8f, 8f, 1.5f);
            }
            case CHEVEUX -> {
                c = attenuer(argb, 0.45f);
                disque(8f, 9.4f, 4.9f);
                c = argb;
                anneau(8f, 8.6f, 4.3f, 4f, 0.74f, 1f);
                anneau(8f, 8.6f, 4.3f, 4f, 0f, 0.26f);
                quatre(2.2f, 7.4f, 2.6f, 11.4f, 4.4f, 11f, 5.4f, 7f);
                quatre(13.8f, 7.4f, 10.6f, 7f, 11.6f, 11f, 13.4f, 11.4f);
            }
            case TSHIRT -> {
                rect(4.7f, 4.4f, 11.3f, 14f);
                quatre(5.4f, 2.4f, 1.2f, 5.6f, 3.2f, 8.4f, 5.4f, 6.8f);
                quatre(10.6f, 2.4f, 10.6f, 6.8f, 12.8f, 8.4f, 14.8f, 5.6f);
                rect(5.4f, 4.2f, 10.6f, 5f);
                quatre(5.4f, 2.4f, 5.4f, 4.2f, 7.1f, 4.2f, 6.2f, 2.4f);
                quatre(10.6f, 2.4f, 9.8f, 2.4f, 8.9f, 4.2f, 10.6f, 4.2f);
            }
            case PANTALON -> {
                rect(3.8f, 1.8f, 12.2f, 4.6f);
                quatre(3.8f, 4.4f, 3.2f, 14.4f, 6.9f, 14.4f, 8.1f, 4.4f);
                quatre(12.2f, 4.4f, 7.9f, 4.4f, 9.1f, 14.4f, 12.8f, 14.4f);
            }
            case CHAUSSURE -> {
                rect(3.2f, 2.4f, 7.8f, 9.4f);
                quatre(3.2f, 9f, 3.2f, 12.4f, 13.8f, 12.4f, 7.8f, 8f);
                rect(2.8f, 12.9f, 14.2f, 14.3f);
            }
            case CICATRICE -> {
                trait(3.4f, 12.6f, 12.6f, 3.4f, 1.6f);
                trait(4.2f, 9.2f, 6.8f, 11.8f, 1.3f);
                trait(6.7f, 6.7f, 9.3f, 9.3f, 1.3f);
                trait(9.2f, 4.2f, 11.8f, 6.8f, 1.3f);
            }
            case DE -> {
                rect(2.6f, 2.6f, 13.4f, 13.4f);
                c = TROU;
                disque(5.4f, 5.4f, 1.15f);
                disque(10.6f, 5.4f, 1.15f);
                disque(8f, 8f, 1.15f);
                disque(5.4f, 10.6f, 1.15f);
                disque(10.6f, 10.6f, 1.15f);
            }
            // tableau de bord des véhicules (24/12)
            case ESSENCE -> {
                // pompe : corps autour de sa fenêtre, socle, tuyau et bec
                rect(2.6f, 1.8f, 9.8f, 3.6f);
                rect(2.6f, 3.6f, 4.2f, 7f);
                rect(8.2f, 3.6f, 9.8f, 7f);
                rect(2.6f, 7f, 9.8f, 12.8f);
                rect(1.6f, 12.8f, 10.8f, 14.4f);
                trait(9.8f, 8.6f, 11.5f, 8.6f, 1.25f);
                trait(11.5f, 8.6f, 11.5f, 12f, 1.25f);
                trait(11.5f, 12f, 13.9f, 12f, 1.25f);
                trait(13.9f, 12f, 13.9f, 5.6f, 1.25f);
                trait(13.9f, 5.6f, 11.6f, 3.2f, 1.25f);
            }
            case CLE_PLATE -> {
                anneau(10.9f, 5.1f, 2.92f, 2.75f, 0.235f, 1f);
                trait(8.6f, 7.4f, 3.6f, 12.4f, 3f);
                disque(3.6f, 12.4f, 1.5f);
            }
            default -> {
            }
        }
        vc = null;
    }

    /** Couleur moins opaque (parties en retrait d'un dessin). */
    private static int attenuer(int argb, float part) {
        return Palette.argb(argb & 0xFFFFFF, Math.round((argb >>> 24) * part));
    }

    // ------------------------------------------------------------------ formes sur la grille
    private static void disque(float x, float y, float r) {
        Formes.disque(vc, m, ox + x * k, oy + y * k, r * k, c, px);
    }

    /** Arc d'épaisseur {@code e} centré sur le rayon {@code r}, de la fraction {@code de} à {@code a} d'un tour (0 = midi). */
    private static void anneau(float x, float y, float r, float e, float de, float a) {
        Formes.arc(vc, m, ox + x * k, oy + y * k, (r - e / 2f) * k, (r + e / 2f) * k, de, a, c, px);
    }

    /** Demi-disque de rayon r posé sur la ligne y (épaules) ; r négatif : pendu sous la ligne (fond de coupe). */
    private static void buste(float x, float y, float r) {
        float cx = ox + x * k, cy = oy + y * k, rr = Math.abs(r) * k;
        if (r > 0) {
            Formes.arc(vc, m, cx, cy, 0f, rr, 0.75f, 1f, c, px);
            Formes.arc(vc, m, cx, cy, 0f, rr, 0f, 0.25f, c, px);
        } else {
            Formes.arc(vc, m, cx, cy, 0f, rr, 0.25f, 0.75f, c, px);
        }
    }

    /** Rectangle aux bords posés sur les pixels de l'écran (jamais plus fin qu'un pixel). */
    private static void rect(float x0, float y0, float x1, float y1) {
        float a = Formes.caler(ox + x0 * k), b = Formes.caler(oy + y0 * k), d = Formes.caler(ox + x1 * k), e = Formes.caler(oy + y1 * k);
        Formes.rect(vc, m, a, b, Math.max(d, a + px), Math.max(e, b + px), c);
    }

    /** Segment d'épaisseur e, bords adoucis d'un pixel d'écran. */
    private static void trait(float x0, float y0, float x1, float y1, float e) {
        float dx = x1 - x0, dy = y1 - y0, l = (float) Math.sqrt(dx * dx + dy * dy);
        if (l < 1e-4f) return;
        float ux = dx / l * e / 2f, uy = dy / l * e / 2f, ax = x0 - ux * 0.6f, ay = y0 - uy * 0.6f, bx = x1 + ux * 0.6f, by = y1 + uy * 0.6f;
        quatre(ax - uy, ay + ux, ax + uy, ay - ux, bx + uy, by - ux, bx - uy, by + ux);
    }

    /** Quadrilatère convexe (ou triangle : dernier point répété), bords adoucis d'un pixel d'écran vers l'extérieur. */
    private static void quatre(float x0, float y0, float x1, float y1, float x2, float y2, float x3, float y3) {
        float ax = ox + x0 * k, ay = oy + y0 * k, bx = ox + x1 * k, by = oy + y1 * k, dx = ox + x2 * k, dy = oy + y2 * k, ex = ox + x3 * k, ey = oy + y3 * k;
        Formes.quad(vc, m, ax, ay, c, bx, by, c, dx, dy, c, ex, ey, c);
        float mx = (ax + bx + dx + ex) / 4f, my = (ay + by + dy + ey) / 4f;
        bord(ax, ay, bx, by, mx, my);
        bord(bx, by, dx, dy, mx, my);
        bord(dx, dy, ex, ey, mx, my);
        bord(ex, ey, ax, ay, mx, my);
    }

    private static void bord(float x0, float y0, float x1, float y1, float mx, float my) {
        float dx = x1 - x0, dy = y1 - y0, l = (float) Math.sqrt(dx * dx + dy * dy);
        if (l < 1e-3f) return;
        float nx = -dy / l * px * 0.8f, ny = dx / l * px * 0.8f;
        if ((mx - x0) * nx + (my - y0) * ny > 0) {
            nx = -nx;
            ny = -ny;
        }
        int vide = c & 0xFFFFFF;
        Formes.quad(vc, m, x0, y0, c, x1, y1, c, x1 + nx, y1 + ny, vide, x0 + nx, y0 + ny, vide);
    }
}
