package fr.heraliz.evenements.serveur;

import net.minecraft.ChatFormatting;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * Points de saison d'un combat contre des soldats (convoi, plateforme), partagés selon les dégâts faits (26/12) : tout au clan qui en a
 * fait le plus, la moitié à chaque autre clan qui s'est vraiment battu. À appeler après {@link Etat#recompenser}.
 */
final class Partage {
    private Partage() {
    }

    /** {@code nom} : l'événement dans les textes (« convoi ») ; {@code points} faux : lancé par le staff, chacun le lit. */
    static void donner(MinecraftServer server, String id, String source, Map<UUID, Double> degats, double multiplie, double partMin, boolean points) {
        Map<UUID, Double> parClan = new HashMap<>(), record = new HashMap<>();
        Map<UUID, ServerPlayer> meilleur = new HashMap<>();
        double total = 0;
        for (Map.Entry<UUID, Double> x : degats.entrySet()) {
            total += x.getValue();
            ServerPlayer p = server.getPlayerList().getPlayer(x.getKey());
            UUID clan = Outils.clanDe(x.getKey()), cle = clan == null ? x.getKey() : clan;      // sans clan : lui-même, pour lui dire pourquoi il n'a rien
            Outils.journal(id + " :   " + (p == null ? x.getKey() : p.getGameProfile().getName()) + " " + Math.round(x.getValue()) + " degats" + (clan == null ? ", sans clan" : ""));
            parClan.merge(cle, x.getValue(), Double::sum);
            if (p != null && x.getValue() > record.getOrDefault(cle, 0.0)) {
                record.put(cle, x.getValue());
                meilleur.put(cle, p);
            }
        }
        List<Map.Entry<UUID, Double>> ordre = new ArrayList<>(parClan.entrySet());
        ordre.sort((a, b) -> Double.compare(b.getValue(), a.getValue()));
        for (int i = 0; i < ordre.size(); i++) {
            ServerPlayer p = meilleur.get(ordre.get(i).getKey());
            if (p == null || ordre.get(i).getValue() < total * partMin) continue;
            if (!points) {
                p.sendSystemMessage(Outils.t("heraliz_evenements.combat.sans_points", "Événement lancé par le staff : aucun point de saison (essai).").withStyle(ChatFormatting.GRAY));
                continue;
            }
            double pts = Outils.pointsSaison(p, source, multiplie * (i == 0 ? 1 : 0.5));
            Outils.journal(id + " : " + p.getGameProfile().getName() + " : " + pts + " point(s) de saison");
            p.sendSystemMessage(pts > 0 ? Outils.t("heraliz_evenements.combat.points", "+%s points de saison pour ton clan (%s).", String.valueOf(Math.round(pts)),
                    Outils.t("heraliz_evenements.nom." + source, source)).withStyle(ChatFormatting.GREEN) : Outils.sansPoints(p).withStyle(ChatFormatting.GRAY));
        }
    }
}
