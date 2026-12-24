package fr.heraliz.recolte.client.enmain;

import net.minecraft.world.entity.Entity;

import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;

/** Joueur mis à terre (Réanimation) : lu dans le noyau ({@code fr.heraliz.noyau.api.ATerre}), sans dépendre de lui. */
final class ATerre {
    private static final MethodHandle LIRE = trouver();

    private ATerre() {
    }

    private static MethodHandle trouver() {
        try {
            return MethodHandles.publicLookup().findStatic(Class.forName("fr.heraliz.noyau.api.ATerre"), "aTerreReanimation",
                    MethodType.methodType(boolean.class, Entity.class));
        } catch (ReflectiveOperationException | LinkageError e) {
            return null;
        }
    }

    static boolean oui(Entity e) {
        if (LIRE == null) {
            return false;
        }
        try {
            return (boolean) LIRE.invokeExact(e);
        } catch (Throwable t) {
            return false;
        }
    }
}
