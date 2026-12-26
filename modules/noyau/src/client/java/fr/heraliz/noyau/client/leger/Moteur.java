package fr.heraliz.noyau.client.leger;

import fr.heraliz.noyau.HeralizNoyau;
import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.Map;
import java.util.Queue;

/**
 * Ce que le moteur de dessin des joueurs (Embeddium 0.3.31, lu sans en dépendre) sait d'un morceau de carte : sa dernière version est-elle à l'écran, le
 * joueur le regarde-t-il ? Sans lui, si une autre version change ses noms, ou à la première erreur, {@link #gestion} rend null pour de bon et
 * {@link Morceaux} se contente d'un délai : le jeu ne s'arrête jamais pour ça. Fil d'affichage seulement, entre deux images.
 */
final class Moteur {
    private Moteur() {}

    private static final MethodHandle INSTANCE, GESTION, MORCEAU, IMAGE, LISTES, DEMANDE, TRI, TACHE, FAITE, VISITE;
    private static boolean la;

    static {
        MethodHandle[] h = new MethodHandle[10];
        try {
            String p = "me.jellysquid.mods.sodium.client.render.";
            Class<?> monde = Class.forName(p + "SodiumWorldRenderer"), gestion = Class.forName(p + "chunk.RenderSectionManager");
            Class<?> morceau = Class.forName(p + "chunk.RenderSection"), sorte = Class.forName(p + "chunk.ChunkUpdateType");
            h[0] = methode(monde, "instanceNullable").asType(MethodType.methodType(Object.class));
            h[1] = champ(monde, "renderSectionManager").asType(MethodType.methodType(Object.class, Object.class));
            h[2] = methode(gestion, "getRenderSection", int.class, int.class, int.class)
                    .asType(MethodType.methodType(Object.class, Object.class, int.class, int.class, int.class));
            h[3] = champ(gestion, "lastUpdatedFrame").asType(MethodType.methodType(int.class, Object.class));
            h[4] = champ(gestion, "rebuildLists").asType(MethodType.methodType(Map.class, Object.class));
            h[5] = methode(morceau, "getPendingUpdate").asType(MethodType.methodType(Object.class, Object.class));
            h[6] = methode(sorte, "isSort").asType(MethodType.methodType(boolean.class, Object.class));
            h[7] = methode(morceau, "getBuildCancellationToken").asType(MethodType.methodType(Object.class, Object.class));
            h[8] = methode(morceau, "getLastBuiltFrame").asType(MethodType.methodType(int.class, Object.class));
            h[9] = methode(morceau, "getLastVisibleFrame").asType(MethodType.methodType(int.class, Object.class));
            la = true;
        } catch (ReflectiveOperationException | LinkageError | RuntimeException ex) {
            panne(ex);
        }
        INSTANCE = h[0];
        GESTION = h[1];
        MORCEAU = h[2];
        IMAGE = h[3];
        LISTES = h[4];
        DEMANDE = h[5];
        TRI = h[6];
        TACHE = h[7];
        FAITE = h[8];
        VISITE = h[9];
    }

    private static MethodHandle methode(Class<?> c, String nom, Class<?>... p) throws ReflectiveOperationException {
        Method m = c.getDeclaredMethod(nom, p);
        m.setAccessible(true);
        return MethodHandles.lookup().unreflect(m);
    }

    private static MethodHandle champ(Class<?> c, String nom) throws ReflectiveOperationException {
        Field f = c.getDeclaredField(nom);
        f.setAccessible(true);
        return MethodHandles.lookup().unreflectGetter(f);
    }

    private static void panne(Throwable t) {
        la = false;
        HeralizNoyau.LOG.warn("Moteur Embeddium illisible : les arbres changent de version au délai, sans savoir quand la carte est refaite ({})", t.toString());
    }

    /** Les morceaux du monde affiché ; null : inconnus. */
    static Object gestion() {
        if (!la) return null;
        try {
            Object m = (Object) INSTANCE.invokeExact();
            return m == null ? null : (Object) GESTION.invokeExact(m);
        } catch (Throwable t) {
            panne(t);
            return null;
        }
    }

    /** Un morceau (ses coordonnées de morceau), null s'il n'est pas chargé. */
    static Object morceau(Object gestion, int x, int y, int z) {
        try {
            return (Object) MORCEAU.invokeExact(gestion, x, y, z);
        } catch (Throwable t) {
            panne(t);
            return null;
        }
    }

    /** Numéro de la dernière image dont la liste des morceaux à dessiner a été faite. */
    static int image(Object gestion) {
        try {
            return (int) IMAGE.invokeExact(gestion);
        } catch (Throwable t) {
            panne(t);
            return 0;
        }
    }

    /** Image où a été lancée la construction de ce qui est à l'écran (-1 : rien encore). */
    static int faite(Object morceau) {
        try {
            return (int) FAITE.invokeExact(morceau);
        } catch (Throwable t) {
            panne(t);
            return -1;
        }
    }

    /** Un fil le construit en ce moment. */
    static boolean enCours(Object morceau) {
        try {
            return (Object) TACHE.invokeExact(morceau) != null;
        } catch (Throwable t) {
            panne(t);
            return false;
        }
    }

    /** Sa dernière version est à l'écran : rien de demandé (un tri de vitres ne compte pas), rien en construction. */
    static boolean aJour(Object morceau) {
        try {
            Object d = (Object) DEMANDE.invokeExact(morceau);
            return (d == null || (boolean) TRI.invokeExact(d)) && (Object) TACHE.invokeExact(morceau) == null;
        } catch (Throwable t) {
            panne(t);
            return true;
        }
    }

    /** Le moteur y passe : il est à l'écran, ou touche un morceau qui y est (il est alors refait sans attendre d'être vu). */
    static boolean visite(Object gestion, Object morceau) {
        try {
            return (int) VISITE.invokeExact(morceau) == (int) IMAGE.invokeExact(gestion);
        } catch (Throwable t) {
            panne(t);
            return true;
        }
    }

    /** Le fait refaire à la prochaine image, même hors de l'écran, après ceux que l'on voit. */
    @SuppressWarnings("unchecked")
    static void forcer(Object gestion, Object morceau) {
        try {
            Object d = (Object) DEMANDE.invokeExact(morceau);
            if (d == null || (Object) TACHE.invokeExact(morceau) != null) return;
            Queue<Object> l = (Queue<Object>) ((Map<?, ?>) (Map) LISTES.invokeExact(gestion)).get(d);
            if (l != null) l.add(morceau);
        } catch (Throwable t) {
            panne(t);
        }
    }
}
