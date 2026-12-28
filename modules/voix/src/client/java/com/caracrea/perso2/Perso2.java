package com.caracrea.perso2;

import java.util.function.Consumer;

/**
 * Le personnage version 2 (28/12) : peinture nette faite de tracés aux bords lissés, vraie main à doigts, coupes en volume. Cette classe
 * dit seulement s'il sert ; le reste est dans {@link Atelier2} (fabrication) et {@code com.caracrea.client.Corps2} (dessin en jeu).
 */
public final class Perso2 {
    /** Où écrire un incident (le journal du jeu ; la sortie d'erreur hors du jeu). */
    public static Consumer<String> journal = System.err::println;
    /** Une fabrication a échoué : on revient au personnage d'avant jusqu'au prochain lancement, sans jamais bloquer le joueur. */
    private static volatile boolean panne;

    private Perso2() {
    }

    static void journal(String message) {
        journal.accept("[CaraCrea] " + message);
    }

    public static void enPanne(Throwable cause) {
        if (!panne) {
            panne = true;
            journal("le nouveau personnage ne se fabrique pas, retour à l'ancien : " + cause);
        }
    }

    /** Le nouveau personnage peut servir (aucune fabrication n'a échoué). Ne lit rien : sans attente, même sur le fil du rendu. */
    public static boolean disponible() {
        return !panne;
    }

    /** Lit le fichier du personnage d'avance, en arrière-plan : la première rencontre d'un joueur n'attend pas sa lecture. */
    public static void preparer() {
        Thread fil = new Thread(() -> {
            if (Recette2.lire() == null) {
                enPanne(new IllegalStateException("perso_v2.bin illisible"));
            }
        }, "CaraCrea personnage");
        fil.setDaemon(true);
        fil.setPriority(Thread.MIN_PRIORITY + 1);
        fil.start();
    }
}
