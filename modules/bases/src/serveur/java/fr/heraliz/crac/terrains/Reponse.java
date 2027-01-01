package fr.heraliz.crac.terrains;

import net.minecraft.network.chat.Component;

/** Ce qu'a donné une demande sur un terrain : faite, ou refusée, avec le texte pour le joueur. */
public record Reponse(boolean ok, Component texte) {
    static Reponse oui(String cle, String fr, Object... args) {
        return new Reponse(true, Component.translatableWithFallback(cle, fr, args));
    }

    static Reponse non(String cle, String fr, Object... args) {
        return new Reponse(false, Component.translatableWithFallback(cle, fr, args));
    }
}
