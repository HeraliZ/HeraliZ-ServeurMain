package fr.heraliz.noyau.serveur.diag;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;

/**
 * La machine sous Java (23/12, audit avant l'ouverture) : serveur vide, des pauses de mémoire de 0,1 à 0,9 s pour 30 Mo à
 * copier, avec 13 fils qui n'avaient le processeur qu'un quart du temps (gc.log du 21 au 23/12). Deux causes possibles, que
 * Java ne montre pas : une partie de sa mémoire rangée sur le disque par l'hébergeur (« swap »), ou le processeur pris par
 * d'autres serveurs de la même machine. Cette ligne, écrite dans chaque rapport et dans {@code /diag etat}, les montre.
 * <p>Linux seulement (petits fichiers de {@code /proc} et du conteneur, quelques dizaines de microsecondes) ; ailleurs ou
 * illisible : rien. Relevé de départ une fois par minute, sur le fil du veilleur. Que des nombres.</p>
 */
final class Machine {
    private static final long INTERVALLE = 60_000_000_000L;
    /** Une ligne par heure dans le journal du serveur : la tendance se lit sans commande. */
    private static final long JOURNAL = 3_600_000_000_000L;
    /** Dernier relevé : pages relues du disque, processeur volé, total du processeur, freinages du conteneur (null : aucun). */
    private static volatile long[] avant;
    private static volatile long avantNs;
    private static long journalNs;

    private Machine() {
    }

    /** Fil du veilleur : relevé de départ une fois par minute ; rend la ligne à écrire dans le journal, ou null. */
    static String minute() {
        long t = System.nanoTime();
        if (avant != null && t - avantNs < INTERVALLE) return null;
        String l = null;
        if (journalNs == 0) {
            journalNs = t - JOURNAL + 10 * INTERVALLE;   // la première, 10 minutes après le démarrage
        } else if (t - journalNs >= JOURNAL) {
            journalNs = t;
            l = ligne().trim();
        }
        avant = relever();
        avantNs = t;
        return l == null || l.isEmpty() ? null : l;
    }

    private static long[] relever() {
        long[] v = new long[4];
        try {
            String s = lire("/proc/self/stat");
            String[] c = s.substring(s.lastIndexOf(')') + 2).split(" ");
            v[0] = Long.parseLong(c[9]);   // majflt : champ 12, le premier après la parenthèse est le champ 3
        } catch (Exception | Error e) {
            v[0] = -1;
        }
        try {
            String s = lire("/proc/stat");
            String[] c = s.substring(0, s.indexOf('\n')).trim().split("\\s+");
            long total = 0;
            for (int i = 1; i < Math.min(9, c.length); i++) total += Long.parseLong(c[i]);
            v[1] = c.length > 8 ? Long.parseLong(c[8]) : 0;
            v[2] = total;
        } catch (Exception | Error e) {
            v[1] = v[2] = -1;
        }
        v[3] = -1;
        for (String f : new String[]{"/sys/fs/cgroup/cpu.stat", "/sys/fs/cgroup/cpu/cpu.stat"}) {
            try {
                long n = nombre(lire(f), "nr_throttled");
                if (n >= 0) {
                    v[3] = n;
                    break;
                }
            } catch (Exception | Error e) {
                // fichier absent (autre version de Linux) : le suivant
            }
        }
        return v;
    }

    /** La ligne « Machine : ... » (avec le retour à la ligne), vide si rien n'est lisible. */
    static String ligne() {
        StringBuilder s = new StringBuilder();
        try {
            String st = lire("/proc/self/status");
            long rangee = nombre(st, "VmSwap:") >> 10, presente = nombre(st, "VmRSS:") >> 10;
            s.append(String.format(Locale.ROOT, "Machine : mémoire de Java rangée sur le disque (swap) %d Mo, en mémoire vive %d Mo", rangee, presente));
            if (rangee >= 200) s.append("  <- demander à l'hébergeur de couper le swap de ce serveur (Swap = 0)");
        } catch (Exception | Error e) {
            return "";
        }
        long[] a = avant, m = relever();
        long secondes = (System.nanoTime() - avantNs) / 1_000_000_000L;
        if (m[0] >= 0) {
            s.append(" ; pages relues du disque ").append(m[0]).append(" depuis le démarrage");
            if (a != null && a[0] >= 0) s.append(" (").append(m[0] - a[0]).append(" depuis ").append(secondes).append(" s)");
        }
        if (a != null && m[2] > a[2] && a[2] >= 0) {
            s.append(String.format(Locale.ROOT, " ; processeur pris par d'autres %.1f %%", 100.0 * (m[1] - a[1]) / (m[2] - a[2])));
        }
        try {
            String c = lire("/proc/loadavg");
            s.append(" ; charge de la machine ").append(c, 0, c.indexOf(' ', c.indexOf(' ', c.indexOf(' ') + 1) + 1))
                    .append(" pour ").append(Runtime.getRuntime().availableProcessors()).append(" cœurs");
        } catch (Exception | Error e) {
            // pas de charge : rien de plus
        }
        if (m[3] >= 0) {
            s.append(" ; freinages du conteneur ").append(m[3]);
            if (a != null && a[3] >= 0) s.append(" (").append(m[3] - a[3]).append(" depuis ").append(secondes).append(" s)");
        }
        return s.append('\n').toString();
    }

    private static String lire(String fichier) throws java.io.IOException {
        return new String(Files.readAllBytes(Path.of(fichier)), StandardCharsets.US_ASCII);
    }

    /** Premier nombre après {@code cle} en début de ligne, ou -1. */
    private static long nombre(String texte, String cle) {
        int i = texte.startsWith(cle) ? 0 : texte.indexOf('\n' + cle) + 1;
        if (i == 0 && !texte.startsWith(cle)) return -1;
        i += cle.length();
        while (i < texte.length() && (texte.charAt(i) == ' ' || texte.charAt(i) == '\t')) i++;
        int j = i;
        while (j < texte.length() && Character.isDigit(texte.charAt(j))) j++;
        return j == i ? -1 : Long.parseLong(texte.substring(i, j));
    }
}
