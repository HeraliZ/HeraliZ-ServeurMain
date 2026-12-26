package com.caracrea.client.gui.kit;

import net.minecraft.client.gui.GuiGraphics;

import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.util.HashMap;
import java.util.Map;

/**
 * The HeraliZ core's pictograms ({@code fr.heraliz.noyau.client.kit.Pictogrammes}: shapes, sharp at every size), found by
 * reflection like the server side does with the core ({@code HeralizVoiceCompat}): this mod does not depend on it, and
 * without it nothing is drawn.
 */
public final class Pictos {
    private static final String CLASSE = "fr.heraliz.noyau.client.kit.Pictogrammes";
    private static boolean cherche;
    private static MethodHandle dessiner;
    private static final Map<String, Integer> NUMEROS = new HashMap<>();

    private Pictos() {
    }

    /** Draws the pictogram named {@code nom} ("MEMBRES", "CORPS"...) in a square of side {@code taille}, top left corner (x, y). */
    public static void dessiner(GuiGraphics g, String nom, float x, float y, float taille, int argb) {
        int n = numero(nom);
        if (n < 0) {
            return;
        }
        try {
            dessiner.invokeExact(g, n, x, y, taille, argb);
        } catch (Throwable t) {
            dessiner = null;   // un noyau d'une autre version : plus de pictogrammes, jamais de plantage
        }
    }

    private static int numero(String nom) {
        if (!cherche) {
            cherche = true;
            try {
                dessiner = MethodHandles.publicLookup().findStatic(Class.forName(CLASSE), "dessiner",
                        MethodType.methodType(void.class, GuiGraphics.class, int.class, float.class, float.class, float.class, int.class));
            } catch (ReflectiveOperationException | LinkageError e) {
                dessiner = null;
            }
        }
        if (dessiner == null) {
            return -1;
        }
        Integer n = NUMEROS.get(nom);
        if (n == null) {
            try {
                n = Class.forName(CLASSE).getField(nom).getInt(null);
            } catch (ReflectiveOperationException | LinkageError e) {
                n = -1;
            }
            NUMEROS.put(nom, n);
        }
        return n;
    }
}
