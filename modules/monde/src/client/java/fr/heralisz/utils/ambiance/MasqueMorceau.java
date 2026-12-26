package fr.heralisz.utils.ambiance;

/** Cubes pleins d'un morceau de carte, portés par sa fiche d'Embeddium, du fil qui le construit au fil de rendu ({@link Caches}). */
public interface MasqueMorceau {
    long[] heraliz$masque();

    void heraliz$masque(long[] m);
}
