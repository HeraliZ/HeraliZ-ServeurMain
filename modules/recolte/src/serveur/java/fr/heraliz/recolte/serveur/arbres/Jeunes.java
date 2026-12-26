package fr.heraliz.recolte.serveur.arbres;

import fr.heraliz.decors.bloc.Arbre;
import fr.heraliz.recolte.arbres.Troncs;

import javax.annotation.Nullable;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;

/**
 * Le jeune arbre qui tient la place d'un arbre abattu à mi-repousse : la plus petite forme de la même espèce, si elle fait au plus
 * les deux tiers de sa hauteur (un petit arbre repousse d'un coup). Jamais pour un arbre mort ou brûlé : il ne grandit pas, il revient.
 * Cherché une fois par forme.
 */
final class Jeunes {
    private static final double TAILLE_MAX = 0.67;
    private static final Map<Arbre, Arbre> TROUVES = new IdentityHashMap<>();

    private Jeunes() {
    }

    @Nullable
    static Arbre de(Arbre a) {
        if (TROUVES.containsKey(a)) {
            return TROUVES.get(a);
        }
        Arbre petit = null;
        String espece = a.forme().espece();
        for (Arbre b : espece.contains("mort") || espece.contains("brule") || !Troncs.abattable(a) ? List.<Arbre>of() : Arbre.tous()) {
            if (b != a && b.forme().espece().equals(espece) && Troncs.abattable(b)
                    && b.forme().hauteur() <= a.forme().hauteur() * TAILLE_MAX && (petit == null || b.forme().hauteur() < petit.forme().hauteur())) {
                petit = b;
            }
        }
        TROUVES.put(a, petit);
        return petit;
    }
}
