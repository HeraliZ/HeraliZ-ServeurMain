package fr.heralisz.utils.zombies.client;

import fr.heralisz.utils.HeraliszUtils;
import fr.heralisz.utils.zombies.Morceaux;
import fr.heralisz.utils.zombies.ZombiesSurvie.Tenue;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;
import java.util.zip.GZIPInputStream;

/**
 * Les faces des zombies du 28/12, lues une fois dans {@code assets/heralisz_utils/zombies_28dec/faces.bin} (écrit par
 * modules/monde/outils/zombies_28dec/fabriquer.py). Chaque face porte l'os qui la tient, ses quatre coins, sa part de la grande
 * image à trois finesses, et les conditions qui disent dans quels états du corps elle se dessine (decoupe.py). Le jeu ne calcule
 * aucune blessure : il compare des nombres, une fois, quand le corps d'un zombie change, et garde la liste des faces à dessiner
 * ({@link #visibles}), partagée par tous les zombies dans le même état.
 */
final class FacesZombies {
    private FacesZombies() {
    }

    /** Drapeaux d'une face : dessinée en pleine lumière (yeux, plaies qui luisent) ; dessinée de près seulement (doigts, cratères). */
    static final int LUEUR = 1, PRES = 2;

    static final class Faces {
        int nombre;
        long etat0;
        byte[] os, drapeaux, styles;
        /** 12 nombres par face : quatre coins dans le repère de l'os. */
        float[] coins;
        /** 3 nombres par face. */
        float[] normales;
        /** 12 nombres par face : (u0, v0, u1, v1) à chacune des trois finesses. */
        float[] uv;
        long[] zero, un, sauf, abime;
        int[] zeroP, unP, abimeP;
    }

    private static final Faces[] PAR_TENUE = new Faces[Tenue.values().length];
    private static boolean lu;
    private static final int[] RIEN = new int[0];

    /** Les faces d'une tenue du 28/12 ; null si le fichier n'a pas pu être lu (on dessine alors l'ancien zombie). */
    static Faces de(Tenue t) {
        if (!lu) charger();
        return PAR_TENUE[t.visuel().ordinal()];
    }

    private static synchronized void charger() {
        if (lu) return;
        try (InputStream brut = FacesZombies.class.getResourceAsStream("/assets/heralisz_utils/zombies_28dec/faces.bin");
             DataInputStream in = new DataInputStream(new BufferedInputStream(new GZIPInputStream(brut), 1 << 16))) {
            byte[] signe = new byte[4];
            in.readFully(signe);
            if (signe[0] != 'H' || signe[1] != 'Z' || signe[2] != 'Z' || signe[3] != '2') throw new IllegalStateException("signature");
            in.readInt();
            in.readInt();
            int tenues = in.readInt();
            for (int k = 0; k < tenues; k++) {
                String nom = in.readUTF();
                Faces f = new Faces();
                f.etat0 = in.readLong();
                int n = f.nombre = in.readInt();
                f.os = new byte[n];
                f.drapeaux = new byte[n];
                f.styles = new byte[n];
                f.coins = new float[n * 12];
                f.normales = new float[n * 3];
                f.uv = new float[n * 12];
                f.zero = new long[n];
                f.un = new long[n];
                f.sauf = new long[n];
                f.abime = new long[n];
                f.zeroP = new int[n];
                f.unP = new int[n];
                f.abimeP = new int[n];
                for (int i = 0; i < n; i++) {
                    f.os[i] = in.readByte();
                    f.drapeaux[i] = in.readByte();
                    f.styles[i] = in.readByte();
                    for (int c = 0; c < 12; c++) f.coins[i * 12 + c] = in.readFloat();
                    for (int c = 0; c < 3; c++) f.normales[i * 3 + c] = in.readFloat();
                    for (int c = 0; c < 12; c++) f.uv[i * 12 + c] = in.readFloat();
                    f.zero[i] = in.readLong();
                    f.un[i] = in.readLong();
                    f.sauf[i] = in.readLong();
                    f.abime[i] = in.readLong();
                    f.zeroP[i] = in.readInt();
                    f.unP[i] = in.readInt();
                    f.abimeP[i] = in.readInt();
                }
                try {
                    PAR_TENUE[Tenue.valueOf(nom).ordinal()] = f;
                } catch (IllegalArgumentException ex) {
                    // tenue inconnue de cette version du mod : ignorée
                }
            }
        } catch (Exception ex) {
            HeraliszUtils.LOG.error("[zombies] faces.bin illisible : anciens zombies gardes", ex);
            java.util.Arrays.fill(PAR_TENUE, null);
        }
        lu = true;
    }

    private record Cle(int tenue, long etat, int protections, int style, int loin) {
    }

    private static final Map<Cle, int[]> LISTES = new HashMap<>();

    /**
     * Numéros des faces à dessiner pour ce corps, à cette distance (0 près, 1 moyen, 2 loin). Calculé une fois par état, puis gardé :
     * tous les zombies intacts d'une même tenue partagent la même liste. Fil d'affichage seulement.
     */
    static int[] visibles(Tenue tenue, Faces f, long etat, int protections, int style, int loin) {
        if (f == null) return RIEN;
        long e = Morceaux.deLoin(Morceaux.effectif(etat), loin);
        Cle cle = new Cle(tenue.ordinal(), e, protections, style, loin);
        int[] l = LISTES.get(cle);
        if (l != null) return l;
        if (LISTES.size() > 2048) LISTES.clear();
        long partis = Morceaux.partis(e);
        int[] tmp = new int[f.nombre];
        int n = 0;
        for (int i = 0; i < f.nombre; i++) {
            if (loin != 0 && (f.drapeaux[i] & PRES) != 0) continue;
            if ((f.styles[i] >> style & 1) == 0) continue;
            long un = f.un[i], ab = f.abime[i];
            if ((e & f.zero[i]) != 0 || (e & un) != un || (ab != 0 && (e & ab) == 0) || (partis & f.sauf[i]) != 0) continue;
            int unP = f.unP[i], abP = f.abimeP[i];
            if ((protections & f.zeroP[i]) != 0 || (protections & unP) != unP || (abP != 0 && (protections & abP) == 0)) continue;
            tmp[n++] = i;
        }
        l = java.util.Arrays.copyOf(tmp, n);
        LISTES.put(cle, l);
        return l;
    }
}
