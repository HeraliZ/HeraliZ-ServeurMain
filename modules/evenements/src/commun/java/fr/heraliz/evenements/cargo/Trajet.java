package fr.heraliz.evenements.cargo;

import net.minecraft.network.FriendlyByteBuf;

/**
 * Le voyage du cargo, calculé d'après l'heure du jeu, le même calcul chez le serveur et chez les joueurs (comme le train) : il entre par le bord de la carte, longe la
 * côte, jette l'ancre, attend, repart. Rien n'est envoyé pendant le trajet : la route, l'heure d'entrée et la durée de l'escale suffisent.
 * <p>Position : le milieu du navire ({@code modules/evenements/outils/cargo/navire.py}) ; cap en degrés, 0 = vers l'est (+x), 90 = vers le sud (+z). À l'ancre, le cap est un quart de tour
 * exact et le milieu tombe sur un coin de bloc : les blocs du navire et son dessin se superposent.
 */
public final class Trajet {
    /** Étapes du voyage. */
    public static final int AVANT = 0, ENTREE = 1, ANCRE = 2, SORTIE = 3, FINI = 4;
    /** Demi-écart entre les deux points de la route qui donnent le cap (le navire vire large, sans à-coup). */
    private static final double DEMI = 34;

    public final int numero;
    /** Milieu du navire à l'ancre (coin de bloc) et cap (0, 90, 180, 270). */
    public final int x, z, cap;
    /** Heure du jeu (ticks) de l'entrée sur la carte ; durée de l'escale (ticks) ; vitesse de croisière (blocs par tick). */
    public final long debut;
    public final int escale;
    public final float vitesse;
    private final int[] entree, sortie;
    private final double[] rex, rez, rsx, rsz;
    private final double le, ls, frein;
    /** Ticks de l'entrée au mouillage, et du mouillage à la sortie. */
    public final int dureeEntree, dureeSortie;

    /** @param entree x, z, x, z… du bord de la carte au mouillage ; {@code sortie} : du mouillage au bord. */
    public Trajet(int numero, int x, int z, int cap, long debut, int escale, float vitesse, int[] entree, int[] sortie) {
        this.numero = numero;
        this.x = x;
        this.z = z;
        this.cap = Math.floorMod(cap, 360);
        this.debut = debut;
        this.escale = Math.max(20, escale);
        this.vitesse = Math.max(.05f, Math.min(1.5f, vitesse));
        this.entree = entree;
        this.sortie = sortie;
        double[][] e = regulier(entree, x, z, true), s = regulier(sortie, x, z, false);
        rex = e[0];
        rez = e[1];
        rsx = s[0];
        rsz = s[1];
        le = e[2][0];
        ls = s[2][0];
        // il freine (et relance ses machines) sur cette longueur
        frein = Math.min(140, Math.min(le, ls) * .5);
        dureeEntree = (int) Math.ceil((le + frein) / this.vitesse);
        dureeSortie = (int) Math.ceil((ls + frein) / this.vitesse);
    }

    /** Points tous les 4 blocs environ, mouillage compris ; le dernier rang rend la longueur. */
    private static double[][] regulier(int[] p, int x, int z, boolean versAncre) {
        int n = p.length / 2 + 1;
        double[] a = new double[n], b = new double[n], s = new double[n];
        for (int i = 0; i < n; i++) {
            int k = versAncre ? i : i - 1;
            boolean ancre = versAncre ? i == n - 1 : i == 0;
            a[i] = ancre ? x : p[2 * k];
            b[i] = ancre ? z : p[2 * k + 1];
            if (i > 0) s[i] = s[i - 1] + Math.hypot(a[i] - a[i - 1], b[i] - b[i - 1]);
        }
        double l = s[n - 1];
        int m = Math.max(2, (int) Math.round(l / 4) + 1);
        double[] rx = new double[m], rz = new double[m];
        int j = 0;
        for (int i = 0; i < m; i++) {
            double t = l * i / (m - 1);
            while (j < n - 2 && s[j + 1] < t) j++;
            double f = s[j + 1] > s[j] ? (t - s[j]) / (s[j + 1] - s[j]) : 0;
            rx[i] = a[j] + (a[j + 1] - a[j]) * f;
            rz[i] = b[j] + (b[j + 1] - b[j]) * f;
        }
        return new double[][]{rx, rz, {l}};
    }

    public long arrivee() {
        return debut + dureeEntree;
    }

    public long depart() {
        return arrivee() + escale;
    }

    public long fin() {
        return depart() + dureeSortie;
    }

    public int etape(double temps) {
        return temps < debut ? AVANT : temps < arrivee() ? ENTREE : temps < depart() ? ANCRE : temps < fin() ? SORTIE : FINI;
    }

    /** Où est le navire : milieu (x, z), cap en degrés, vitesse en blocs par tick (0 à l'ancre). */
    public static final class Place {
        public double x, z, vitesse;
        public float cap;
    }

    /** Place du navire à cette heure du jeu (ticks, avec la fraction de l'image chez le joueur). */
    public Place place(double temps, Place p) {
        double t = temps - debut;
        if (t >= dureeEntree && t <= (double) dureeEntree + escale) {
            p.x = x;
            p.z = z;
            p.cap = cap;
            p.vitesse = 0;
            return p;
        }
        boolean arrive = t < dureeEntree;
        double u = arrive ? Math.max(0, t) : Math.min(dureeSortie, t - dureeEntree - escale);
        // vitesse constante, puis ralentissement régulier sur « frein » blocs (l'inverse au départ)
        double l = arrive ? le : ls, d = arrive ? dureeEntree - u : u, tf = 2 * frein / vitesse, reste;
        if (d < tf) {
            reste = frein * (d / tf) * (d / tf);
            p.vitesse = vitesse * d / tf;
        } else {
            reste = frein + (d - tf) * vitesse;
            p.vitesse = vitesse;
        }
        double s = arrive ? l - reste : reste;
        p.x = lire(arrive ? rex : rsx, s / l);
        p.z = lire(arrive ? rez : rsz, s / l);
        double ax = suivre(s + DEMI, arrive, true), az = suivre(s + DEMI, arrive, false), bx = suivre(s - DEMI, arrive, true), bz = suivre(s - DEMI, arrive, false);
        p.cap = (float) Math.toDegrees(Math.atan2(az - bz, ax - bx));
        return p;
    }

    /** Point de la route à la distance s, prolongée tout droit au-delà du mouillage et du bord de la carte. */
    private double suivre(double s, boolean arrive, boolean enX) {
        double l = arrive ? le : ls;
        double[] a = arrive ? (enX ? rex : rez) : (enX ? rsx : rsz);
        if (s >= 0 && s <= l) return lire(a, s / l);
        double c = Math.toRadians(cap), dir = enX ? Math.cos(c) : Math.sin(c);
        int n = a.length;
        if (arrive && s > l) return a[n - 1] + dir * (s - l);
        if (!arrive && s < 0) return a[0] + dir * s;
        double pas = l / (n - 1);
        return s < 0 ? a[0] + (a[0] - a[1]) / pas * -s : a[n - 1] + (a[n - 1] - a[n - 2]) / pas * (s - l);
    }

    private static double lire(double[] a, double f) {
        double q = Math.max(0, Math.min(1, f)) * (a.length - 1);
        int i = Math.min(a.length - 2, (int) q);
        return a[i] + (a[i + 1] - a[i]) * (q - i);
    }

    // ------------------------------------------------------------------ réseau
    public void ecrire(FriendlyByteBuf b) {
        b.writeVarInt(numero);
        b.writeInt(x);
        b.writeInt(z);
        b.writeShort(cap);
        b.writeLong(debut);
        b.writeVarInt(escale);
        b.writeFloat(vitesse);
        points(b, entree);
        points(b, sortie);
    }

    public static Trajet lire(FriendlyByteBuf b) {
        return new Trajet(b.readVarInt(), b.readInt(), b.readInt(), b.readShort(), b.readLong(), b.readVarInt(), b.readFloat(), points(b), points(b));
    }

    private static void points(FriendlyByteBuf b, int[] a) {
        b.writeVarInt(a.length);
        for (int v : a) b.writeShort(v);
    }

    private static int[] points(FriendlyByteBuf b) {
        int[] r = new int[Math.max(0, Math.min(2048, b.readVarInt()))];
        for (int i = 0; i < r.length; i++) r[i] = b.readShort();
        return r;
    }
}
