package com.caracrea.client.gui;

import com.caracrea.character.Appearance;
import com.caracrea.perso2.Apercu2;
import com.caracrea.perso2.Atelier2;
import com.mojang.blaze3d.platform.NativeImage;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.resources.ResourceLocation;

import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Les vignettes du créateur de personnage (28/12) : chaque choix montré sur le personnage en cours, avec ses couleurs. Elles sont
 * fabriquées une par une sur un fil d'arrière-plan (le vrai personnage, en petit, dessiné sans la carte graphique) et rangées sur une seule
 * image ; l'écran ne fait que les afficher. Un changement de personnage ou d'onglet abandonne celles qui ne servent plus.
 */
final class Vignettes2 {
    /** Une vignette à fabriquer : le personnage à montrer et le cadrage (voir {@link Apercu2#dessiner}). */
    record Demande(Appearance apparence, float tourne, float milieu, float hauteur) {
    }

    private static final int COLONNES = 8, RANGS = 4;
    static final int PLACES = COLONNES * RANGS;

    private final int lv, hv;
    private final DynamicTexture image;
    private final ResourceLocation lieu;
    private final ExecutorService fil;
    private final AtomicInteger version = new AtomicInteger();
    /** Ce que montre chaque place : la demande dont l'image est arrivée (null : rien encore). */
    private final Demande[] montrees = new Demande[PLACES];
    private boolean fermees;

    /** {@code lv} x {@code hv} : taille d'une vignette, en points de l'écran. */
    Vignettes2(int lv, int hv) {
        this.lv = lv;
        this.hv = hv;
        image = new DynamicTexture(lv * COLONNES, hv * RANGS, true);
        lieu = Minecraft.getInstance().getTextureManager().register("caracrea/vignettes2", image);
        fil = Executors.newSingleThreadExecutor(r -> {
            Thread t = new Thread(r, "CaraCrea vignettes");
            t.setDaemon(true);
            t.setPriority(Thread.MIN_PRIORITY + 1);
            return t;
        });
    }

    ResourceLocation lieu() {
        return lieu;
    }

    int largeur() {
        return lv;
    }

    int hauteur() {
        return hv;
    }

    /** La place {@code i} montre déjà une image (peut-être celle d'avant, le temps que la nouvelle arrive). */
    boolean prete(int i) {
        return montrees[i] != null;
    }

    float u0(int i) {
        return (i % COLONNES) / (float) COLONNES;
    }

    float v0(int i) {
        return (i / COLONNES) / (float) RANGS;
    }

    float u1(int i) {
        return (i % COLONNES + 1) / (float) COLONNES;
    }

    float v1(int i) {
        return (i / COLONNES + 1) / (float) RANGS;
    }

    /** Oublie toutes les images (changement d'onglet : les places changent de sens). */
    void vider() {
        version.incrementAndGet();
        java.util.Arrays.fill(montrees, null);
    }

    /** Demande les vignettes des places 0, 1, 2... ; celles qui montrent déjà la même chose ne sont pas refaites. */
    void demander(List<Demande> demandes) {
        if (fermees) {
            return;
        }
        int v = version.incrementAndGet();
        Minecraft mc = Minecraft.getInstance();
        for (int i = 0; i < demandes.size() && i < PLACES; i++) {
            Demande d = demandes.get(i);
            if (d.equals(montrees[i])) {
                continue;
            }
            int place = i;
            fil.execute(() -> {
                if (version.get() != v) {
                    return;
                }
                try {
                    Atelier2.Resultat res = Atelier2.fabriquer(d.apparence(), 512);
                    if (res == null) {
                        return;
                    }
                    int[] points = Apercu2.dessiner(res, lv, hv, d.tourne(), d.milieu(), d.hauteur(), 0);
                    mc.execute(() -> poser(v, place, d, points));
                } catch (RuntimeException e) {
                    // une vignette manquante n'empêche rien : la case reste vide, le nom du choix se lit dessous
                }
            });
        }
    }

    private void poser(int v, int place, Demande d, int[] points) {
        NativeImage pixels = image.getPixels();
        if (fermees || version.get() != v || pixels == null) {
            return;
        }
        int x0 = place % COLONNES * lv, y0 = place / COLONNES * hv;
        for (int y = 0; y < hv; y++) {
            for (int x = 0; x < lv; x++) {
                int p = points[y * lv + x];
                pixels.setPixelRGBA(x0 + x, y0 + y, p & 0xFF00FF00 | (p & 255) << 16 | p >> 16 & 255);
            }
        }
        image.bind();
        pixels.upload(0, x0, y0, x0, y0, lv, hv, false, false);
        montrees[place] = d;
    }

    void fermer() {
        fermees = true;
        version.incrementAndGet();
        fil.shutdownNow();
        Minecraft.getInstance().getTextureManager().release(lieu);
    }
}
