package fr.heraliz.noyau.client.leger;

import java.util.function.IntSupplier;

/**
 * Objets qui changent de dessin aux mêmes distances : meubles, conteneurs et objets de décor d'un côté, arbres et véhicules de l'autre. Distances en
 * blocs, jusqu'au bord le plus proche du morceau de carte ; 0 : jamais.
 */
public final class Famille {
    static final int MAX = 5;
    static final Famille[] TOUTES = new Famille[MAX];
    private static int nombre;

    /**
     * Meubles, conteneurs de loot et objets de décor : photos ({@link Cartes}), puis les petits disparaissent. Vingt points par bloc : même écart à l'œil
     * qu'à trente-deux, pour moins de la moitié de la place.
     */
    public static final Famille DECOR = new Famille(20, ReglagesLegers::decorLoin, ReglagesLegers::decorPetits);
    /** Arbres et tout modèle livré avec sa version « _loin » (et « _horizon »). */
    public static final Famille ARBRES = new Famille(32, ReglagesLegers::arbresLoin, ReglagesLegers::arbresHorizon);
    /** Herbes, fleurs et plantes d'eau : une sur deux, puis plus aucune ({@link Plantes}). */
    static final Famille PLANTES = new Famille(32, ReglagesLegers::plantesLoin, ReglagesLegers::plantesFin);
    /** Terrain naturel en couches : des pentes au lieu de petites marches ({@link SolLointain}), à la distance où les plantes s'arrêtent. */
    static final Famille SOL = new Famille(32, ReglagesLegers::solLoin, () -> 0);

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
