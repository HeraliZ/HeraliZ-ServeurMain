import com.caracrea.character.Appearance;
import com.caracrea.character.AppearanceRandomizer;
import com.caracrea.character.Catalog;
import com.caracrea.character.Trait;
import com.caracrea.perso2.Atelier2;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.PrintWriter;
import java.util.Locale;
import java.util.Random;

/**
 * Essai du peintre du personnage hors du jeu : fabrique quelques personnages et écrit leur image, leur peau à plat et leurs volumes
 * (relus par apercu.py, qui les dessine en 3D). Lancé par essai.py ; rien d'ici ne part dans le mod.
 */
public final class Essai {
    public static void main(String[] args) throws Exception {
        // -Dpropre=1 : sans le vécu du survivant (la peinture d'avant le 28/12 au soir), pour la planche avant / après
        Atelier2.vecu = System.getProperty("propre") == null;
        File dossier = new File(args[0]);
        dossier.mkdirs();
        int taille = args.length > 1 ? Integer.parseInt(args[1]) : 1024;
        if (System.getProperty("pnj") != null) {
            // -Dpnj=varga,mila,guide : les PNJ écrits par le générateur, à la place des personnages au hasard
            String[] noms = System.getProperty("pnj").split(",");
            for (int n = 0; n < noms.length; n++) {
                long debut = System.nanoTime();
                Atelier2.Resultat r = Atelier2.pnj(noms[n], taille);
                System.out.printf(Locale.ROOT, "%s : %d ms, %d faces%n", noms[n], (System.nanoTime() - debut) / 1_000_000, r.maille.nombre);
                ecrire(r.atlas, r.taille, r.taille, new File(dossier, "atlas_" + n + ".png"));
                maille(r, dossier, n);
            }
            return;
        }
        int nombre = args.length > 2 ? Integer.parseInt(args[2]) : 6;
        Random hasard = new Random(7);
        for (int n = 0; n < nombre; n++) {
            Appearance a = AppearanceRandomizer.random(hasard);
            for (int k = 3; k + 1 < args.length; k += 2) {
                Trait trait = Trait.valueOf(args[k]);
                String[] valeurs = args[k + 1].split(",");
                String v = valeurs[n % valeurs.length];
                int valeur = -1;
                for (int i = 0; i < Catalog.count(trait); i++) {
                    if (Catalog.id(trait, i).equals(v)) {
                        valeur = i;
                    }
                }
                a = a.with(trait, valeur >= 0 ? valeur : Integer.parseInt(v));
            }
            long debut = System.nanoTime();
            Atelier2.Resultat r = Atelier2.fabriquer(a, taille);
            long ms = (System.nanoTime() - debut) / 1_000_000;
            debut = System.nanoTime();
            Atelier2.Visages v = Atelier2.visages(a, r);
            long msVisages = (System.nanoTime() - debut) / 1_000_000;
            System.out.printf(Locale.ROOT, "%d : %d ms (visages %d ms), %d faces, coupe %s, haut %s, bas %s, chaussures %s, barbe %s%n", n, ms, msVisages, r.maille.nombre,
                    Catalog.optionId(a, Trait.HAIR_STYLE), Catalog.optionId(a, Trait.SHIRT_STYLE), Catalog.optionId(a, Trait.PANTS_STYLE), Catalog.optionId(a, Trait.SHOES_STYLE),
                    Catalog.optionId(a, Trait.FACIAL_HAIR));
            ecrire(r.atlas, r.taille, r.taille, new File(dossier, "atlas_" + n + ".png"));
            ecrire(r.peau, 256, 256, new File(dossier, "peau_" + n + ".png"));
            if (n == 0) {
                // les cadrages des vignettes du créateur (CharacterCreatorScreen2) : yeux, nez, coupe, barbe, haut, bas, chaussures, état
                float[][] cadres = {{0, -4.0F, 7.4F}, {0.55F, -3.4F, 7.4F}, {0.45F, -4.6F, 14.5F}, {0.3F, -2.9F, 10.5F}, {0.35F, 5.4F, 17.5F}, {0.35F, 17.6F, 15F}, {0.6F, 20.5F, 11F},
                        {0.35F, 8F, 34F}};
                Atelier2.Resultat petit = Atelier2.fabriquer(a, 512);
                for (int k = 0; k < cadres.length; k++) {
                    ecrire(com.caracrea.perso2.Apercu2.dessiner(petit, 140, 156, cadres[k][0], cadres[k][1], cadres[k][2], 0), 140, 156, new File(dossier, "vignette_" + k + ".png"));
                }
            }
            if (n == 0 && v != null) {
                for (int e = 0; e < 3; e++) {
                    ecrire(v.yeux[e][0], v.yeuxW, v.yeuxH, new File(dossier, "yeux_" + e + ".png"));
                }
                for (int e = 0; e < 8; e++) {
                    ecrire(v.bouches[e][0], v.boucheW, v.boucheH, new File(dossier, "bouche_" + e + ".png"));
                }
            }
            maille(r, dossier, n);
        }
    }

    private static void maille(Atelier2.Resultat r, File dossier, int n) throws Exception {
        try (PrintWriter w = new PrintWriter(new File(dossier, "maille_" + n + ".txt"), "UTF-8")) {
            for (int i = 0; i < r.maille.faces.length; i++) {
                lignes(w, i / Atelier2.FAMILLES, i % Atelier2.FAMILLES, r.maille.faces[i]);
            }
            for (int i = 0; i < r.maille.mains.length; i++) {
                lignes(w, 2 + i % 2, 10 + i / 2, r.maille.mains[i]);
            }
        }
    }

    private static void lignes(PrintWriter w, int os, int famille, float[] f) {
        if (f == null) {
            return;
        }
        for (int q = 0; q < f.length; q += Atelier2.PAS) {
            StringBuilder s = new StringBuilder().append(os).append(' ').append(famille);
            for (int k = 0; k < Atelier2.PAS; k++) {
                s.append(' ').append(f[q + k]);
            }
            w.println(s);
        }
    }

    private static void ecrire(int[] argb, int w, int h, File fichier) throws Exception {
        BufferedImage image = new BufferedImage(w, h, BufferedImage.TYPE_INT_ARGB);
        image.setRGB(0, 0, w, h, argb, 0, w);
        ImageIO.write(image, "png", fichier);
    }
}
