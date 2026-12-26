package fr.heraliz.evenements.soldats;

/** Quand ils se battent. */
public enum Engagement {
    /** Seulement contre ceux qui les ont touchés (ou désignés par {@link Escouade#alerter}) ; leurs alliés proches aussi si « groupe » de soldats.json est au-dessus de 0. */
    SI_ATTAQUE,
    /** Contre tout joueur en survie vu dans leur zone, en plus de ceux qui les touchent. */
    A_VUE
}
