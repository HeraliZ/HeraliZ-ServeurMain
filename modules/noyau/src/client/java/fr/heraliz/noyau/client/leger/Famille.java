package fr.heraliz.noyau.client.leger;

import java.util.function.IntSupplier;

/**
 * Objets qui changent de dessin aux mêmes distances : meubles et objets de décor, arbres, anciens conteneurs de loot. Distances en blocs, jusqu'au
 * bord le plus proche du morceau de carte ; 0 : jamais.
 */
public final class Famille {
    static final int MAX = 4;
    static final Famille[] TOUTES = new Famille[MAX];
    private static int nombre;

    /** Meubles et objets de décor : photos ({@link Cartes}), puis les petits disparaissent. */
    public static final Famille DECOR = new Famille(32, ReglagesLegers::decorLoin, ReglagesLegers::decorPetits);
    /** Arbres et tout modèle livré avec sa version « _loin » (et « _horizon »). */
    public static final Famille ARBRES = new Famille(32, ReglagesLegers::arbresLoin, ReglagesLegers::arbresHorizon);

    final int rang;
    /** Points par bloc de ses photos ({@link Cartes}). */
    final int finesse;
    private final IntSupplier loin, horizon;

    /** Autre famille, pour un autre module (constructeur du mod seulement, {@link #MAX} en tout). */
    public Famille(int finesse, IntSupplier loin, IntSupplier horizon) {
        this.finesse = finesse;
        this.loin = loin;
        this.horizon = horizon;
        synchronized (TOUTES) {
            rang = nombre++;
            TOUTES[rang] = this;
        }
    }

    /** Distance d'où l'on passe au niveau n (1 : loin, 2 : horizon) ; infinie si ce niveau est coupé. */
    double seuil(int n) {
        int d = n == 1 ? loin.getAsInt() : horizon.getAsInt();
        return d <= 0 ? Double.MAX_VALUE : n == 1 ? d : Math.max(d, loin.getAsInt());
    }
}
