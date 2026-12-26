package fr.heraliz.carte.client;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.Supplier;

/**
 * Marques des événements sur la carte M (26/12 : convoi militaire, navire, plateforme), pour tous les mods : chacun déclare une
 * fois sa source ({@link #source}, partie client) et la carte la lit à chaque image, seulement quand elle est ouverte et sur
 * l'île. Une source sans événement rend une liste vide ({@code List.of()}). Les textes sont des clés de langue du mod qui
 * déclare ; l'hélicoptère garde ses propres marques ({@code HelicoCarte}).
 */
public final class MarquesEvenement {
    private MarquesEvenement() {
    }

    /** Dessins disponibles (Pixels, écrits par modules/monde/outils/carte_pixels.py), en blanc et gris : teintés par la marque. */
    public enum Signe {
        CONVOI(Pixels.CONVOI), NAVIRE(Pixels.NAVIRE), PLATEFORME(Pixels.PLATEFORME);

        final int n;

        Signe(int n) {
            this.n = n;
        }
    }

    /**
     * Une marque : place dans le monde, dessin, couleur (0xAARRGGBB ; clignotante : à tour de rôle avec le blanc), titre et
     * aide (clés de langue) montrés sous la souris.
     */
    public record Marque(double x, double z, Signe signe, int couleur, boolean clignote, String titre, String aide) {
    }

    private static final List<Supplier<List<Marque>>> SOURCES = new CopyOnWriteArrayList<>();

    /** Déclare une source de marques (une fois, au démarrage du jeu). Appelée sur le fil d'affichage, carte ouverte. */
    public static void source(Supplier<List<Marque>> s) {
        SOURCES.add(s);
    }

    static List<Marque> toutes() {
        List<Marque> l = null;
        for (Supplier<List<Marque>> s : SOURCES) {
            List<Marque> m = s.get();
            if (m.isEmpty()) continue;
            if (l == null) l = new ArrayList<>(4);
            l.addAll(m);
        }
        return l == null ? List.of() : l;
    }
}
