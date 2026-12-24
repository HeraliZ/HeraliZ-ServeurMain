package fr.heraliz.capture.client;

import com.google.gson.JsonObject;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.PlayerInfo;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;

/**
 * Étape « joueurs » (24/12) : {@code {"joueurs": "mur 30 blocs"}} : pour chaque autre joueur connecté, une ligne dans le journal : le serveur l'envoie-t-il à
 * ce jeu (l'anti-triche ne l'envoie plus derrière un mur plein), à quelle distance, debout ou accroupi, et son nom est-il VRAIMENT dessiné au-dessus de sa
 * tête, à travers les murs ou non ({@code NomDessineMixin}, à l'endroit même où le jeu écrit). {@code "voix": "coupee"} ou {@code "parle"} : d'abord, ces
 * joueurs ont la voix coupée, ou parlent (icône au-dessus de la tête) : les robots du banc n'ont pas de voix.
 */
public final class NomsVus {
    private static final Map<Integer, long[]> DESSINES = new HashMap<>();
    private static long image;

    private NomsVus() {}

    /** Un nom vient d'être écrit dans le monde. */
    public static void dessine(Entity e, boolean aTravers) {
        DESSINES.put(e.getId(), new long[]{image, aTravers ? 1 : 0});
    }

    /** Une image de plus (début du dessin des entités). */
    public static void image() {
        image++;
    }

    static void dire(Minecraft mc, JsonObject o, Consumer<String> journal) {
        String nom = o.get("joueurs").getAsString();
        if (o.has("voix")) voix(mc, o.get("voix").getAsString());
        int n = 0;
        for (PlayerInfo i : mc.getConnection().getOnlinePlayers()) {
            UUID id = i.getProfile().getId();
            if (id.equals(mc.player.getUUID())) continue;
            n++;
            Player j = mc.level.getPlayerByUUID(id);
            String s = "joueurs " + nom + " : regle " + regle() + " ; " + i.getProfile().getName() + " : ";
            if (j == null) {
                journal.accept(s + "PAS ENVOYE par le serveur (rien a voir, ni corps ni nom)");
                continue;
            }
            long[] d = DESSINES.get(j.getId());
            boolean vu = d != null && image - d[0] <= 1;
            journal.accept(s + String.format(Locale.ROOT, "envoye, a %.1f blocs, %s, nom %s", j.distanceTo(mc.player), j.isDiscrete() ? "accroupi" : "debout",
                    vu ? d[1] != 0 ? "DESSINE, meme a travers les obstacles" : "DESSINE, sauf derriere un obstacle" : "pas dessine"));
        }
        if (n == 0) journal.accept("joueurs " + nom + " : personne d'autre sur le serveur");
    }

    private static String regle() {
        try {
            return String.valueOf(Class.forName("fr.heraliz.noyau.AffichageConfig").getField("nomsCarte").get(null));
        } catch (ReflectiveOperationException | LinkageError e) {
            return "absente";
        }
    }

    /** Voix coupée ou en train de parler pour tous les autres, comme si le serveur ou leur micro l'avait dit. */
    @SuppressWarnings("unchecked")
    private static void voix(Minecraft mc, String etat) {
        try {
            Class<?> client = Class.forName("com.caracrea.client.voice.VoiceClient");
            var f = client.getDeclaredField("states");
            f.setAccessible(true);
            Map<UUID, Object> etats = new HashMap<>((Map<UUID, Object>) f.get(null));
            var neuf = Class.forName("com.caracrea.network.CaraCreaNetwork$PlayerVoice").getDeclaredConstructors()[0];
            for (Player j : mc.level.players()) {
                if (j == mc.player) continue;
                etats.put(j.getUUID(), neuf.newInstance(j.getUUID(), 0, etat.equals("coupee"), false, false, 0));
                if (etat.equals("parle")) {
                    short[] son = new short[960];
                    for (int k = 0; k < son.length; k++) son[k] = (short) (12000 * Math.sin(k * 0.05));
                    Class.forName("com.caracrea.voice.VoiceActivity").getMethod("report", UUID.class, short[].class, boolean.class).invoke(null, j.getUUID(), son, false);
                }
            }
            f.set(null, etats);
        } catch (ReflectiveOperationException | LinkageError e) {
            throw new IllegalStateException("voix des autres joueurs", e);
        }
    }
}
