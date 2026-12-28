package com.caracrea.client;

import com.caracrea.CaraCrea;
import com.caracrea.CaraCreaConfig;
import com.caracrea.perso2.Atelier2;
import com.caracrea.perso2.Perso2;
import com.mojang.blaze3d.platform.NativeImage;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;

import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * Les PNJ dessinés par le générateur du personnage (28/12 : Varga, Mila, le Guide), pour le mod des quêtes : un corps en volumes
 * ({@link Corps2}) et son image, fabriqués une fois sur un fil d'arrière-plan à la première demande, puis gardés jusqu'à {@link #liberer}.
 * Les objets tenus sont dans les familles {@link #OBJET_A} et {@link #OBJET_B} : à cacher par le rendu selon le geste.
 */
public final class Pnj2 {
    /** Bits de « cachees » de {@link Corps2#dessiner} : le premier objet du PNJ (radio, pièce, boussole) et le second (carte, bijou). */
    public static final int OBJET_A = 1 << Atelier2.ACC_HAUT, OBJET_B = 1 << Atelier2.ACC_BAS;
    /** Poses de main de {@link Corps2#dessiner} (droite sur les bits 4 à 7, gauche sur les bits 0 à 3). */
    public static final int MAIN_REPOS = Atelier2.MAIN_REPOS, MAIN_PRISE = Atelier2.MAIN_PRISE, MAIN_INDEX = Atelier2.MAIN_INDEX;

    private static final class Entree {
        Corps2 corps;
        Image2 image;
        ResourceLocation lieu;
    }

    private static final Map<String, Entree> ENTREES = new HashMap<>();
    private static ExecutorService fil;

    private Pnj2() {
    }

    /**
     * Le corps du PNJ de ce nom (« varga », « mila », « guide »), ou null : pas encore fabriqué (il arrive en une seconde), inconnu du
     * générateur, ou nouveau personnage éteint. À appeler du fil du rendu ; ne coûte qu'une lecture de table une fois le corps prêt.
     */
    public static Corps2 corps(String nom) {
        Entree e = ENTREES.get(nom);
        if (e != null) {
            return e.corps;
        }
        if (!CaraCreaConfig.CLIENT.newCharacter.get() || !Perso2.disponible()) {
            return null;
        }
        Entree entree = new Entree();
        ENTREES.put(nom, entree);
        if (!nom.matches("[a-z0-9_]{1,32}")) {
            return null;
        }
        if (fil == null) {
            fil = Executors.newSingleThreadExecutor(r -> {
                Thread t = new Thread(r, "CaraCrea PNJ");
                t.setDaemon(true);
                return t;
            });
        }
        Minecraft mc = Minecraft.getInstance();
        int taille = CaraCreaConfig.CLIENT.fineCharacters.get() ? 1024 : 512;
        fil.execute(() -> {
            try {
                Atelier2.Resultat res = Atelier2.pnj(nom, taille);
                if (res == null) {
                    return;
                }
                NativeImage image = new NativeImage(taille, taille, false);
                for (int y = 0; y < taille; y++) {
                    for (int x = 0; x < taille; x++) {
                        int p = res.atlas[y * taille + x];
                        image.setPixelRGBA(x, y, p & 0xFF00FF00 | (p & 255) << 16 | p >> 16 & 255);
                    }
                }
                res.atlas = null;
                mc.execute(() -> {
                    if (ENTREES.get(nom) != entree) {
                        image.close();      // libéré entre-temps
                        return;
                    }
                    entree.image = new Image2();
                    entree.lieu = new ResourceLocation(CaraCrea.MOD_ID, "pnj2/" + nom.toLowerCase(Locale.ROOT));
                    mc.getTextureManager().register(entree.lieu, entree.image);
                    entree.image.envoyer(image);         // l'envoi referme l'image
                    entree.corps = new Corps2(res.maille, entree.lieu);
                    CaraCrea.LOGGER.debug("PNJ {} fabrique en {} ms ({} faces)", nom, res.micros / 1000, res.maille.nombre);
                });
            } catch (RuntimeException | LinkageError | OutOfMemoryError panne) {
                CaraCrea.LOGGER.warn("PNJ {} : corps non fabriqué, il garde sa peau d'avant ({})", nom, panne.toString());
            }
        });
        return null;
    }

    /** En quittant le serveur : rend les images à la carte graphique. */
    public static void liberer() {
        Minecraft mc = Minecraft.getInstance();
        for (Entree e : ENTREES.values()) {
            if (e.lieu != null) {
                mc.getTextureManager().release(e.lieu);
            }
        }
        ENTREES.clear();
    }
}
