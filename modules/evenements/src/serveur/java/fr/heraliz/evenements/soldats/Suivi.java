package fr.heraliz.evenements.soldats;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;

import javax.annotation.Nullable;

/** Ce qu'une escouade raconte à son événement. Fil du serveur. */
public interface Suivi {
    /** Premier contact, ou nouveau combat après un retour au calme. */
    default void alerte(Escouade e, ServerPlayer par) {
    }

    default void mort(Escouade e, Role role, Vec3 ou, @Nullable ServerPlayer par) {
    }

    /** Touchés depuis {@code harcele_s} sans pouvoir riposter (tireur trop loin ou jamais vu) : à l'événement de les faire partir. */
    default void harcele(Escouade e) {
    }

    /** Plus personne à pourchasser. */
    default void calme(Escouade e) {
    }

    /** Tous morts, une seule fois ({@link Escouade#renfort} peut la relancer). */
    default void fini(Escouade e) {
    }
}
