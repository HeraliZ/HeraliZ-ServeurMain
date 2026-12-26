package fr.heraliz.evenements.client.cargo;

import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.evenements.cargo.Trajet;

import java.lang.reflect.Constructor;
import java.lang.reflect.InvocationTargetException;
import java.util.List;
import java.util.function.Supplier;

/**
 * Le cargo sur la carte M : une marque qui avance avec lui, déclarée à {@code fr.heraliz.carte.client.MarquesEvenement} (module monde). Par réflexion : la carte et le cargo peuvent être
 * livrés l'un sans l'autre. La carte ne lit la marque que quand elle est ouverte.
 */
final class CarteCargo {
    private CarteCargo() {
    }

    private static Constructor<?> marque;
    private static Object signe;

    static void brancher() {
        try {
            Class<?> c = Class.forName("fr.heraliz.carte.client.MarquesEvenement");
            Class<?> s = Class.forName("fr.heraliz.carte.client.MarquesEvenement$Signe");
            marque = Class.forName("fr.heraliz.carte.client.MarquesEvenement$Marque").getConstructor(double.class, double.class, s, int.class, boolean.class, String.class, String.class);
            for (Object o : s.getEnumConstants()) if (((Enum<?>) o).name().equals("NAVIRE")) signe = o;
            if (signe == null) return;
            Supplier<List<?>> source = CarteCargo::marques;
            c.getMethod("source", Supplier.class).invoke(null, source);
        } catch (ReflectiveOperationException | LinkageError e) {
            HeralizEvenements.LOG.info("[cargo] carte M sans marques d'evenement : le cargo n'y sera pas montre");
        }
    }

    private static List<?> marques() {
        if (!CargoClient.visible()) return List.of();
        Trajet.Place p = CargoClient.place();
        try {
            return List.of(marque.newInstance(p.x, p.z, signe, 0xFFFF6A46, true, "heraliz_evenements.carte.navire", "heraliz_evenements.carte.navire.aide"));
        } catch (InstantiationException | IllegalAccessException | InvocationTargetException e) {
            return List.of();
        }
    }
}
