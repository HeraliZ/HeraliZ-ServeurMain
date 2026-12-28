package com.caracrea.perso2;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;
import java.util.zip.DataFormatException;
import java.util.zip.Inflater;

/**
 * Le personnage version 2 tel que l'écrit {@code modules/voix/outils/perso_28dec/generer.py} ({@code assets/caracrea/perso/perso_v2.bin}) :
 * les volumes de chaque pièce (tête, coupes, hauts, bras, mains, bas, chaussures), leurs images et leurs dessins. Lu une fois ; chaque dessin
 * n'est décompressé que la première fois qu'un personnage s'en sert.
 */
public final class Recette2 {
    /** Nombres par face : os, famille, image, 12 positions, 3 de normale, 8 de texture. */
    public static final int PAS = 26;

    /** Une image d'une pièce : son dessin, sa taille en unités du modèle et en points à pleine finesse. */
    public record Image(int dessin, float w, float h, int pw, int ph) {
    }

    /** Une pièce : ses faces, et ce que le générateur en dit (images à reprendre pour la peau à plat, hauteurs...). */
    public record Piece(float[] faces, JsonObject infos) {
        public int nombre() {
            return faces.length / PAS;
        }

        /** Image nommée dans les infos ({@code [numéro, hauteur]} ou un numéro), -1 si absente. */
        public int image(String nom) {
            JsonElement e = infos.get(nom);
            return e == null ? -1 : e.isJsonArray() ? e.getAsJsonArray().get(0).getAsInt() : e.getAsInt();
        }

        public float hauteur(String nom) {
            JsonElement e = infos.get(nom);
            return e == null || !e.isJsonArray() ? 0 : e.getAsJsonArray().get(1).getAsFloat();
        }
    }

    public record Morceau(int dessin, float w, float h) {
    }

    private static Recette2 unique;
    private static boolean cassee;

    private final float[][] coefs;
    /** Pour chaque numéro de couleur : les couleurs de base dont il dépend (un bit chacune). */
    final int[] variables;
    public final Image[] images;
    private final Map<String, Piece> pieces = new HashMap<>();
    private final Map<String, Morceau> morceaux = new HashMap<>();
    private final byte[][] compresses;
    private final int[] tailles;
    private final Dessin2.Noeud[] dessins;

    /** La recette, ou null si le fichier manque ou ne se lit pas (le personnage d'avant sert alors). */
    public static synchronized Recette2 lire() {
        if (unique == null && !cassee) {
            try (InputStream in = Recette2.class.getResourceAsStream("/assets/caracrea/perso/perso_v2.bin")) {
                if (in == null) {
                    throw new IOException("perso_v2.bin absent");
                }
                unique = new Recette2(new DataInputStream(in));
            } catch (IOException | RuntimeException | DataFormatException e) {
                cassee = true;
                Perso2.journal("personnage version 2 illisible : " + e);
            }
        }
        return unique;
    }

    private Recette2(DataInputStream in) throws IOException, DataFormatException {
        byte[] marque = new byte[4];
        in.readFully(marque);
        if (marque[0] != 'H' || marque[1] != 'Z' || marque[2] != 'P' || marque[3] != '2') {
            throw new IOException("ce n'est pas un personnage version 2");
        }
        JsonObject tete = JsonParser.parseString(new String(bloc(in), StandardCharsets.UTF_8)).getAsJsonObject();
        JsonArray couleurs = tete.getAsJsonArray("couleurs");
        coefs = new float[couleurs.size()][];
        variables = new int[coefs.length];
        for (int i = 0; i < coefs.length; i++) {
            JsonArray c = couleurs.get(i).getAsJsonArray();
            JsonArray termes = c.get(0).getAsJsonArray();
            JsonArray fixe = c.get(1).getAsJsonArray();
            float[] f = new float[3 + termes.size() * 4];
            for (int k = 0; k < 3; k++) {
                f[k] = fixe.get(k).getAsFloat();
            }
            for (int t = 0; t < termes.size(); t++) {
                JsonArray terme = termes.get(t).getAsJsonArray();
                int variable = Couleurs2.numero(terme.get(0).getAsString());
                variables[i] |= 1 << variable;
                f[3 + t * 4] = variable;
                for (int k = 0; k < 3; k++) {
                    f[4 + t * 4 + k] = terme.get(1 + k).getAsFloat();
                }
            }
            coefs[i] = f;
        }
        JsonArray regions = tete.getAsJsonArray("regions");
        images = new Image[regions.size()];
        for (int i = 0; i < images.length; i++) {
            JsonObject r = regions.get(i).getAsJsonObject();
            images[i] = new Image(r.get("d").getAsInt(), r.get("w").getAsFloat(), r.get("h").getAsFloat(), r.get("pw").getAsInt(), r.get("ph").getAsInt());
        }
        for (Map.Entry<String, JsonElement> e : tete.getAsJsonObject("pieces").entrySet()) {
            JsonObject p = e.getValue().getAsJsonObject();
            JsonArray quads = p.getAsJsonArray("quads");
            float[] faces = new float[quads.size() * PAS];
            for (int q = 0; q < quads.size(); q++) {
                JsonArray a = quads.get(q).getAsJsonArray();
                for (int k = 0; k < PAS; k++) {
                    faces[q * PAS + k] = a.get(k).getAsFloat();
                }
            }
            p.remove("quads");
            pieces.put(e.getKey(), new Piece(faces, p));
        }
        for (Map.Entry<String, JsonElement> e : tete.getAsJsonObject("fragments").entrySet()) {
            JsonObject m = e.getValue().getAsJsonObject();
            morceaux.put(e.getKey(), new Morceau(m.get("d").getAsInt(), m.get("w").getAsFloat(), m.get("h").getAsFloat()));
        }
        int n = tete.get("dessins").getAsInt();
        compresses = new byte[n][];
        tailles = new int[n];
        dessins = new Dessin2.Noeud[n];
        for (int i = 0; i < n; i++) {
            int z = in.readInt();
            tailles[i] = in.readInt();
            compresses[i] = new byte[z];
            in.readFully(compresses[i]);
        }
    }

    private static byte[] bloc(DataInputStream in) throws IOException, DataFormatException {
        byte[] z = new byte[in.readInt()];
        int taille = in.readInt();
        in.readFully(z);
        return ouvrir(z, taille);
    }

    private static byte[] ouvrir(byte[] z, int taille) throws DataFormatException {
        Inflater inflater = new Inflater();
        inflater.setInput(z);
        byte[] out = new byte[taille];
        int lu = 0;
        while (lu < taille && !inflater.finished()) {
            int k = inflater.inflate(out, lu, taille - lu);
            if (k == 0 && inflater.needsInput()) {
                break;
            }
            lu += k;
        }
        inflater.end();
        return out;
    }

    public Piece piece(String nom) {
        return pieces.get(nom);
    }

    public Morceau morceau(String nom) {
        return morceaux.get(nom);
    }

    /** Le dessin numéro {@code i}, décompressé à son premier usage. */
    public synchronized Dessin2.Noeud dessin(int i) {
        if (dessins[i] == null) {
            try {
                dessins[i] = Dessin2.lire(ByteBuffer.wrap(ouvrir(compresses[i], tailles[i])), variables);
                compresses[i] = null;
            } catch (DataFormatException e) {
                throw new IllegalStateException(e);
            }
        }
        return dessins[i];
    }

    /** Les vraies couleurs (0xRRGGBB) de tous les numéros, pour les couleurs de base d'un personnage. */
    public int[] couleurs(float[][] bases) {
        int[] out = new int[coefs.length];
        for (int i = 0; i < out.length; i++) {
            float[] f = coefs[i];
            float r = f[0];
            float g = f[1];
            float b = f[2];
            for (int t = 3; t < f.length; t += 4) {
                float[] base = bases[(int) f[t]];
                r += f[t + 1] * base[0];
                g += f[t + 2] * base[1];
                b += f[t + 3] * base[2];
            }
            out[i] = Couleurs2.rgb(r, g, b);
        }
        return out;
    }
}
