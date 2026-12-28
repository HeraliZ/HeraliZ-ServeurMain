package fr.heralisz.utils.zombies.client;

import fr.heralisz.utils.HeraliszUtils;
import fr.heralisz.utils.zombies.animaux.Espece;
import fr.heralisz.utils.zombies.animaux.MorceauxAnimal;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;
import java.util.zip.GZIPInputStream;

/**
 * Les faces des animaux zombies, lues une fois dans {@code assets/heralisz_utils/zombies_28dec/animaux.bin} (écrit par
 * modules/monde/outils/zombies_28dec/fabriquer_animaux.py). Chaque face porte l'os qui la tient, ses quatre coins, sa part de la grande
 * image à trois finesses, et le morceau et les états où elle se dessine. Le jeu compare des nombres une fois, quand le corps d'un animal
 * change, et garde la liste des faces à dessiner ({@link #visibles}), partagée par tous les animaux dans le même état.
 */
final class FacesAnimaux {
    private FacesAnimaux() {
    }

    /** Drapeaux d'une face (comme les zombies) : pleine lumière (yeux) ; de près seulement (côtes, oreilles, mâchoire). */
    static final int LUEUR = 1, PRES = 2;
    /** Morceau d'une face qui ne dépend d'aucun état. */
    private static final int TOUJOURS = 255;

    static final class Faces {
        int nombre;
        byte[] os, drapeaux, morceau, masque;
        /** 12 nombres par face : quatre coins dans le repère de l'os. */
        float[] coins;
        /** 3 nombres par face. */
        float[] normales;
        /** 12 nombres par face : (u0, v0, u1, v1) à chacune des trois finesses. */
        float[] uv;
    }

    private static final Faces[] PAR_ESPECE = new Faces[Espece.nombre()];
    private static boolean lu;
    private static final int[] RIEN = new int[0];

    /** Les faces d'une espèce ; null si le fichier n'a pas pu être lu (l'animal ne se dessine pas). */
    static Faces de(Espece e) {
        if (!lu) charger();
        return PAR_ESPECE[e.ordinal()];
    }

    private static synchronized void charger() {
        if (lu) return;
        try (InputStream brut = FacesAnimaux.class.getResourceAsStream("/assets/heralisz_utils/zombies_28dec/animaux.bin");
             DataInputStream in = new DataInputStream(new BufferedInputStream(new GZIPInputStream(brut), 1 << 16))) {
            byte[] signe = new byte[4];
            in.readFully(signe);
            if (signe[0] != 'H' || signe[1] != 'Z' || signe[2] != 'A' || signe[3] != '1') throw new IllegalStateException("signature");
            in.readInt();
            in.readInt();
            int especes = in.readInt();
            for (int k = 0; k < especes; k++) {
                String nom = in.readUTF();
                Faces f = new Faces();
                in.readInt();                                          // état de départ : celui d'animaux.json fait foi
                int n = f.nombre = in.readInt();
                f.os = new byte[n];
                f.drapeaux = new byte[n];
                f.morceau = new byte[n];
                f.masque = new byte[n];
                f.coins = new float[n * 12];
                f.normales = new float[n * 3];
                f.uv = new float[n * 12];
                for (int i = 0; i < n; i++) {
                    f.os[i] = in.readByte();
                    f.drapeaux[i] = in.readByte();
                    f.morceau[i] = in.readByte();
                    f.masque[i] = in.readByte();
                    for (int c = 0; c < 12; c++) f.coins[i * 12 + c] = in.readFloat();
                    for (int c = 0; c < 3; c++) f.normales[i * 3 + c] = in.readFloat();
                    for (int c = 0; c < 12; c++) f.uv[i * 12 + c] = in.readFloat();
                }
                Espece e = Espece.parNom(nom);
                if (e != null) PAR_ESPECE[e.ordinal()] = f;           // espèce inconnue de cette version du mod : ignorée
            }
        } catch (Exception ex) {
            HeraliszUtils.LOG.error("[zombies] animaux.bin illisible : les animaux zombies ne se dessinent pas", ex);
            java.util.Arrays.fill(PAR_ESPECE, null);
        }
        lu = true;
    }

    private static final Map<Integer, int[]> LISTES = new HashMap<>();

    /**
     * Numéros des faces à dessiner pour ce corps, à cette distance (0 près, 1 moyen, 2 loin). Calculé une fois par état, puis gardé : tous
     * les animaux d'une espèce dans le même état partagent la même liste. Fil d'affichage seulement.
     */
    static int[] visibles(Espece espece, Faces f, int etat, int loin) {
        if (f == null) return RIEN;
        int pres = loin == 0 ? 0 : 1;
        Integer cle = espece.ordinal() << 11 | pres << 10 | etat & 0x3FF;
        int[] l = LISTES.get(cle);
        if (l != null) return l;
        int[] tmp = new int[f.nombre];
        int n = 0;
        for (int i = 0; i < f.nombre; i++) {
            if (pres != 0 && (f.drapeaux[i] & PRES) != 0) continue;
            int m = f.morceau[i] & 0xFF;
            if (m != TOUJOURS && (f.masque[i] >> MorceauxAnimal.etat(etat, m) & 1) == 0) continue;
            tmp[n++] = i;
        }
        l = java.util.Arrays.copyOf(tmp, n);
        LISTES.put(cle, l);
        return l;
    }
}
