package fr.heraliz.evenements.soldats;

import fr.heraliz.evenements.Entites;
import fr.heraliz.evenements.HeralizEvenements;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.server.ServerStoppingEvent;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;

/**
 * Les escouades de soldats en cours (26/12) : porte d'entrée des événements (convoi, plateforme, cargo). Sans escouade, un seul
 * test par tick. Rien n'est gardé au redémarrage : l'événement recrée la sienne s'il reprend.
 */
public final class Escouades {
    private Escouades() {
    }

    private static final List<EscouadeServeur> TOUTES = new ArrayList<>();

    /** Branché une fois par la partie serveur des événements. */
    public static void brancher() {
        Entites.SOLDAT_USINE.serveur(SoldatServeur::new);
        Entites.SOLDAT_MORT_USINE.serveur(SoldatMortServeur::new);
        TirsSoldats.brancher();
        MinecraftForge.EVENT_BUS.addListener(Escouades::tick);
        MinecraftForge.EVENT_BUS.addListener(Escouades::arret);
    }

    /**
     * Crée une escouade et ses soldats. Rien n'est chargé pour eux : un soldat dont le tronçon n'est pas prêt attend, compté
     * vivant, et apparaît quand quelqu'un s'approche. {@code evenement} : « convoi#12 », ou « cargo#42/pont » pour un groupe
     * parmi plusieurs.
     */
    public static Escouade creer(ServerLevel niveau, String evenement, Ordres ordres, List<Poste> postes, @Nullable Suivi suivi) {
        EscouadeServeur e = new EscouadeServeur(niveau, evenement, ordres, suivi == null ? new Suivi() {
        } : suivi);
        TOUTES.add(e);
        if (!postes.isEmpty()) e.renfort(postes);
        return e;
    }

    @Nullable
    public static Escouade de(String evenement) {
        for (EscouadeServeur e : TOUTES) if (e.evenement().equals(evenement)) return e;
        return null;
    }

    /** Tous les groupes de l'événement (« cargo#42 » : aussi « cargo#42/pont »…). */
    public static List<Escouade> toutes(String evenement) {
        List<Escouade> l = new ArrayList<>();
        for (EscouadeServeur e : TOUTES) if (e.evenement().equals(evenement) || e.evenement().startsWith(evenement + "/")) l.add(e);
        return l;
    }

    /** Soldats et corps enlevés (tous les groupes de l'événement), rien n'est donné. */
    public static void retirer(String evenement) {
        for (Escouade e : toutes(evenement)) e.retirer(true);
    }

    public static boolean estSoldat(@Nullable Entity e) {
        return e instanceof Soldat;
    }

    static void oublier(EscouadeServeur e) {
        TOUTES.remove(e);
    }

    private static void tick(TickEvent.ServerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || TOUTES.isEmpty()) return;
        GrenadesSoldats.tick();
        for (int i = TOUTES.size() - 1; i >= 0; i--) {
            if (i >= TOUTES.size()) continue;
            EscouadeServeur q = TOUTES.get(i);
            try {
                q.tick();
            } catch (RuntimeException ex) {
                HeralizEvenements.LOG.error("[evenements] escouade {} en erreur : retiree", q.evenement(), ex);
                TOUTES.remove(q);
                try {
                    q.retirer(true);
                } catch (RuntimeException encore) {
                    HeralizEvenements.LOG.error("[evenements] escouade {} : retrait en erreur", q.evenement(), encore);
                }
            }
        }
    }

    private static void arret(ServerStoppingEvent e) {
        for (EscouadeServeur q : new ArrayList<>(TOUTES)) q.retirer(true);
        TOUTES.clear();
        GrenadesSoldats.vider();
        SupportsMobiles.vider(false);
    }
}
