package fr.heraliz.recolte.client.enmain;

/**
 * Comment un outil de récolte est tenu vu des autres (A_FAIRE §7) : la place de l'outil dans la main principale. Lu par le rendu de
 * l'objet ({@link RenduOutilObjet}) et la pose des bras ({@link PoseCorps}). À la première personne, les prises sont dans les clés
 * de {@link GestesOutils}.
 */
final class TenueOutil {
    /** Prise (m depuis le bas du manche) d'un outil tenu par autre chose qu'un joueur. */
    static final float PRISE_FIXE = 0.06F;

    /**
     * Vu des autres, l'outil dans la main principale, repère du bras droit (px du modèle, y vers le bas le long du bras, -z
     * devant) : prise (milieu du poing) ; sens du manche et côté qui frappe d'un outil tenu par autre chose qu'un joueur.
     */
    static final float[] PRISE_MAIN = {-1.0F, 9.0F, 0.0F}, MANCHE = {0.7F, -0.6F, -1.0F}, TRANCHANT = {0.0F, 1.0F, -0.35F};
    /** Vu des autres, l'outil est un peu plus grand que nature (avis du propriétaire du 24/12 : « plus gros »). */
    static final float TAILLE_AUTRES = 1.18F;
    /** px du modèle par mètre de l'outil : le joueur est dessiné à 0,9375. */
    static final float PX = 16.0F / 0.9375F * TAILLE_AUTRES;

    private TenueOutil() {
    }
}
