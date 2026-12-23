package fr.heraliz.capture.client;

import com.mojang.logging.LogUtils;
import org.slf4j.Logger;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.locks.LockSupport;

/**
 * Où passe le temps du fil de rendu du client (étape {@code {"profil_cpu": "nom", "secondes": 30}}, 23/12) : la pile
 * d'appels est relevée toutes les 4 ms environ, puis comptée par mod, par méthode (elle-même) et par méthode de nos mods
 * (avec ce qu'elle appelle). Les appels à la carte graphique (org.lwjgl) sont comptés à part : sur la machine d'essai,
 * sans carte graphique, ils prennent bien plus de temps que chez un joueur ; le reste (Java) est comparable. Résultat dans
 * {@code capture/profil-<nom>.txt}. Outil d'essai, jamais livré.
 */
final class Profileur extends Thread {
    private static final Logger LOG = LogUtils.getLogger();
    private static final long PAS_NS = 4_000_000L;
    /** Débuts de paquets et nom affiché ; le premier trouvé en partant du haut de la pile porte l'échantillon. */
    private static final String[][] MODS = {
        {"fr.heralisz.tactical", "LR Tactical (armes)"}, {"fr.heraliz.", null}, {"fr.heralisz.", null}, {"com.heraliz.", null},
        {"com.caracrea.", "com.caracrea (voix)"}, {"com.hbm.", "HBM (bunker)"}, {"com.tacz.", "TaCZ"}, {"com.mrcrayfish.", "Backpacked / cfm"},
        {"org.embeddedt.", "Embeddium"}, {"me.jellysquid.", "Embeddium"}, {"dev.tr7zw.", "EntityCulling"}, {"software.bernie.", "GeckoLib"},
        {"dev.kosmx.", "Emotecraft"}, {"io.github.kosmx.", "Emotecraft"}, {"top.theillusivec4.", "Curios"}, {"org.ywzj.", "Véhicules"},
        {"com.ywzj.", "Véhicules"}, {"com.corosus.", "CoroUtil"}, {"org.embeddedt.modernfix", "ModernFix"},
    };

    private final Thread cible = Thread.currentThread();
    private final Path sortie;
    private final String nom;
    private final long finNs;
    private final Map<String, Integer> parMod = new HashMap<>();
    private final Map<String, Integer> soi = new HashMap<>();
    private final Map<String, Integer> nos = new HashMap<>();
    private final Map<String, Integer> graphique = new HashMap<>();
    private int echantillons, gl;

    /** À créer sur le fil de rendu (c'est lui qui est mesuré). */
    Profileur(Path dossier, String nom, int secondes) {
        super("heraliz-capture-profil");
        setDaemon(true);
        this.nom = nom.replaceAll("[^a-zA-Z0-9_-]", "_");
        this.sortie = dossier.resolve("profil-" + this.nom + ".txt");
        this.finNs = System.nanoTime() + secondes * 1_000_000_000L;
    }

    @Override
    public void run() {
        while (System.nanoTime() < finNs && cible.isAlive()) {
            noter(cible.getStackTrace());
            LockSupport.parkNanos(PAS_NS);
        }
        ecrire();
    }

    private static String mod(String classe) {
        for (String[] m : MODS) {
            if (!classe.startsWith(m[0])) continue;
            if (m[1] != null) return m[1];
            int a = classe.indexOf('.', m[0].length());
            return a < 0 ? classe : classe.substring(0, a);
        }
        return null;
    }

    private void noter(StackTraceElement[] pile) {
        if (pile.length == 0) return;
        echantillons++;
        String porteur = null, premier = null;
        boolean natif = false;
        Set<String> vus = new HashSet<>();
        for (int i = 0; i < pile.length; i++) {
            String c = pile[i].getClassName();
            String cle = c + "." + pile[i].getMethodName();
            if (c.startsWith("org.lwjgl.")) {
                if (i == 0) natif = true;
                continue;
            }
            if (premier == null && !c.startsWith("java.") && !c.startsWith("jdk.") && !c.startsWith("sun.")) premier = cle + ":" + pile[i].getLineNumber();
            String m = mod(c);
            if (porteur == null && m != null) porteur = m;
            if (m != null && (c.startsWith("fr.heral") || c.startsWith("com.heraliz.") || c.startsWith("com.caracrea.")) && vus.add(cle)) nos.merge(cle, 1, Integer::sum);
        }
        if (premier == null) premier = pile[0].getClassName() + "." + pile[0].getMethodName();
        parMod.merge(porteur == null ? "Minecraft et Forge" : porteur, 1, Integer::sum);
        if (natif) {
            gl++;
            graphique.merge((porteur == null ? "Minecraft et Forge" : porteur) + " : " + premier, 1, Integer::sum);
        } else {
            soi.merge((porteur == null ? "" : "[" + porteur + "] ") + premier, 1, Integer::sum);
        }
    }

    private void table(List<String> l, String titre, Map<String, Integer> m, int max) {
        l.add("");
        l.add("== " + titre);
        m.entrySet().stream().sorted((a, b) -> b.getValue() - a.getValue()).limit(max)
            .forEach(e -> l.add(String.format(Locale.ROOT, "%6.2f %%  %s", 100.0 * e.getValue() / Math.max(1, echantillons), e.getKey())));
    }

    private void ecrire() {
        List<String> l = new ArrayList<>();
        l.add("Profil « " + nom + " » du fil de rendu : " + echantillons + " relevés, " + String.format(Locale.ROOT, "%.1f", 100.0 * gl / Math.max(1, echantillons))
            + " % dans les appels à la carte graphique (sans carte graphique ici : exagérés)");
        table(l, "par mod (premier mod trouvé dans la pile)", parMod, 40);
        table(l, "Java : méthode en cours", soi, 90);
        table(l, "nos mods, avec ce qu'ils appellent", nos, 120);
        table(l, "appels graphiques : qui les fait", graphique, 40);
        try {
            Files.createDirectories(sortie.getParent());
            Files.write(sortie, l, StandardCharsets.UTF_8);
            LOG.info("[capture] profil écrit : {}", sortie.getFileName());
        } catch (IOException ex) {
            LOG.error("[capture] profil non écrit", ex);
        }
    }
}
