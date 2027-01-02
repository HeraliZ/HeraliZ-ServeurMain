package fr.heraliz.quetes.serveur;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import fr.heraliz.noyau.api.SystemeBases;

import java.util.Map;

/**
 * Ce qui change dans les fichiers des PNJ quand les terrains de clan tournent (02/01), choisi à la lecture :
 * <ul>
 *    <li>clé « terrains » dans n'importe quel objet ({@code {"fr": "...", "terrains": {"fr": "..."}}}) : ce qu'elle contient
 *    remplace les clés du même nom ; avec les bases façon Rust, elle est ignorée ;</li>
 *    <li>clé « si » dans une question de « faq » : « terrains » ou « rust » ({@link Defs#pnj}).</li>
 * </ul>
 */
final class Variantes {
    private Variantes() {
    }

    static final String CLE = "terrains";

    /** Une copie de ce fichier, avec les variantes du système de bases qui tourne. */
    static JsonObject choisir(JsonObject o) {
        return objet(o, SystemeBases.terrains());
    }

    static JsonObject objet(JsonObject o, boolean terrains) {
        JsonObject r = new JsonObject();
        JsonObject variante = o.has(CLE) && o.get(CLE).isJsonObject() ? o.getAsJsonObject(CLE) : null;
        for (Map.Entry<String, JsonElement> e : o.entrySet()) {
            if (e.getValue() != variante) r.add(e.getKey(), valeur(e.getValue(), terrains));
        }
        if (variante != null && terrains) variante.entrySet().forEach(e -> r.add(e.getKey(), valeur(e.getValue(), true)));
        return r;
    }

    private static JsonElement valeur(JsonElement e, boolean terrains) {
        if (e.isJsonObject()) return objet(e.getAsJsonObject(), terrains);
        if (!e.isJsonArray()) return e;
        JsonArray l = new JsonArray();
        e.getAsJsonArray().forEach(x -> l.add(valeur(x, terrains)));
        return l;
    }
}
