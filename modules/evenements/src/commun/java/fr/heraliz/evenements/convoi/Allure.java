package fr.heraliz.evenements.convoi;

import net.minecraft.network.FriendlyByteBuf;

/**
 * Mouvement du convoi depuis une heure donnée : à cette heure il était en {@code h0} (mètres « à pleine allure » du trajet) à
 * la vitesse {@code v0} ; il va vers la vitesse {@code v1} avec l'accélération {@code a}, puis la garde. Vitesses en blocs par
 * tick. Une seule ligne envoyée aux joueurs à chaque changement (départ, freinage, accélération) : entre deux, rien.
 */
public record Allure(long t0, double h0, double v0, double v1, double a) {
    public static final Allure ARRET = new Allure(0, 0, 0, 0, 0.01);

    /** Où il en est à l'heure {@code t} (ticks du jeu, avec la fraction de l'image chez le joueur). */
    public double en(double t) {
        double dt = t - t0;
        if (dt <= 0) return h0 + v0 * dt;
        double fin = Math.abs(v1 - v0) / a, s = v1 >= v0 ? 1 : -1;
        if (dt < fin) return h0 + v0 * dt + s * a * dt * dt / 2;
        return h0 + v0 * fin + s * a * fin * fin / 2 + v1 * (dt - fin);
    }

    public double vitesse(double t) {
        double dt = Math.max(0, t - t0), fin = Math.abs(v1 - v0) / a;
        return dt >= fin ? v1 : v0 + (v1 >= v0 ? a : -a) * dt;
    }

    /** À l'arrêt complet à cette heure ? */
    public boolean arrete(double t) {
        return v1 == 0 && t - t0 >= Math.abs(v0) / a;
    }

    /** Le même convoi, à partir de maintenant, vers une autre vitesse. */
    public Allure vers(long t, double vitesse, double acceleration) {
        return new Allure(t, en(t), vitesse(t), vitesse, acceleration);
    }

    /** Freine pour s'arrêter exactement en {@code h} (déjà passé ou trop près : freinage au plus fort). */
    public Allure jusqua(long t, double h, double plusFort) {
        double ici = en(t), v = vitesse(t), d = h - ici;
        double a = d <= 0.05 ? plusFort : Math.min(plusFort, v * v / (2 * d));
        return new Allure(t, ici, v, 0, Math.max(a, 1.0e-4));
    }

    public void ecrire(FriendlyByteBuf b) {
        b.writeLong(t0);
        b.writeDouble(h0);
        b.writeFloat((float) v0);
        b.writeFloat((float) v1);
        b.writeDouble(a);
    }

    /** Les vitesses passent en simple précision : le serveur garde la même valeur que celle envoyée ({@link #arrondie}). */
    public Allure arrondie() {
        return new Allure(t0, h0, (float) v0, (float) v1, a);
    }

    public static Allure lire(FriendlyByteBuf b) {
        return new Allure(b.readLong(), b.readDouble(), b.readFloat(), b.readFloat(), b.readDouble());
    }
}
