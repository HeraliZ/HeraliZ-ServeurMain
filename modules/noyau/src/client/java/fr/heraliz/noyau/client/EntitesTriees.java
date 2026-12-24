package fr.heraliz.noyau.client;

import fr.heraliz.noyau.AffichageConfig;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/**
 * Êtres vivants dessinés du plus proche au plus lointain (24/12, foule). Minecraft les prend dans l'ordre de leur arrivée : ceux de derrière étaient peints en
 * entier, puis recouverts. Le plus proche d'abord, la carte graphique laisse les points cachés. Les autres entités (véhicules et leurs vitres, balles, objets
 * au sol) viennent ensuite, dans leur ordre d'avant. Même image. Fil de rendu seulement.
 */
public final class EntitesTriees {
    /** Faux : l'ordre de Minecraft (HeraliZ Capture mesure la différence). Pour tout le monde : {@link AffichageConfig}. */
    public static boolean actives = false;   // éteint jusqu'à la lecture de ci_foule_sol

    private static final List<Entity> TOUTES = new ArrayList<>(), AUTRES = new ArrayList<>();
    private static Entity[] vivants = new Entity[64];
    private static double[] distances = new double[64];
    /** Une image est en cours : un second monde dessiné au milieu (lunette, caméra) prend l'ordre de Minecraft, la liste sert encore. */
    private static boolean enCours;

    private EntitesTriees() {
    }

    /** Entités à dessiner cette image, à la place de {@code ClientLevel.entitiesForRendering} ({@code EntitesTrieesMixin}). */
    public static Iterable<Entity> de(ClientLevel monde) {
        Iterable<Entity> brut = monde.entitiesForRendering();
        if (!actives || !AffichageConfig.fouleGroupee || enCours) {
            enCours = false;
            return brut;
        }
        enCours = true;
        Vec3 oeil = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition();
        TOUTES.clear();
        AUTRES.clear();
        int n = 0;
        for (Entity e : brut) {
            if (!(e instanceof LivingEntity)) {
                AUTRES.add(e);
                continue;
            }
            if (n == vivants.length) {
                vivants = Arrays.copyOf(vivants, n * 2);
                distances = Arrays.copyOf(distances, n * 2);
            }
            // insertion à sa place : la liste est courte et change peu d'une image à l'autre
            double d = e.distanceToSqr(oeil);
            int i = n++;
            for (; i > 0 && distances[i - 1] > d; i--) {
                vivants[i] = vivants[i - 1];
                distances[i] = distances[i - 1];
            }
            vivants[i] = e;
            distances[i] = d;
        }
        for (int i = 0; i < n; i++) {
            TOUTES.add(vivants[i]);
            vivants[i] = null;
        }
        TOUTES.addAll(AUTRES);
        return TOUTES;
    }

    /** Rien ne garde une entité une fois l'image finie : un monde quitté doit pouvoir partir de la mémoire. */
    static void vider() {
        TOUTES.clear();
        AUTRES.clear();
        enCours = false;
    }
}
