package fr.heraliz.recolte.serveur.arbres;

import fr.heraliz.decors.bloc.Arbre;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.ChunkPos;

import javax.annotation.Nullable;
import java.util.Arrays;
import java.util.BitSet;

/**
 * Un arbre de la carte auquel on a touché ({@link Foret}). Les autres (presque tous) n'ont aucune fiche : ils sont dans les
 * fichiers du monde, un point c'est tout. Fil du serveur seulement.
 */
final class Fiche {
    /** Debout, entamé à la hache : son travail et ses bûches déjà données. */
    static final byte ENTAMEE = 0;
    /** Abattu : sa souche est là (ou une base par-dessus), il attend son heure. */
    static final byte SOUCHE = 1;
    /** Un jeune arbre de la même espèce ({@link #jeune}) tient sa place, à mi-repousse. */
    static final byte JEUNE = 2;
    /** Debout, mais il lui manque des cases (une base a pris un bout de son feuillage), ou revenu depuis peu : à contrôler. */
    static final byte A_COMPLETER = 3;
    /** Debout et entier, à une autre place que la sienne sur la carte ({@link #ancre}) : plus rien à faire, sa place d'origine reste connue (/wipe). */
    static final byte DEPLACE = 4;

    /**
     * La place d'un arbre sur la carte d'origine : on tire toujours les nouvelles places autour d'elle (une forêt ne s'en va pas à la dérive au fil des
     * coupes), et /wipe l'y remet tel quel. {@code sol} : matière du sol, {@link Ailleurs#genre}.
     */
    record Ancre(BlockPos pied, Arbre arbre, Direction sens, @Nullable BitSet cases, byte sol) {
    }

    /** Une place tirée au sort, et la forme qui y poussera. */
    record Place(BlockPos pied, Arbre arbre, Direction sens) {
    }

    final BlockPos pied;
    final Arbre arbre;
    final Direction sens;
    byte etat;
    /**
     * Cases que l'arbre a dans le monde, à remettre telles quelles (deux couronnes se touchent : chaque case n'est qu'à un seul) ;
     * null : pas encore relevées (entamé), toutes à défaut.
     */
    @Nullable
    BitSet cases;
    /**
     * Heure (ms) où il a été abattu, et heure de son retour. {@link #A_COMPLETER} : heure où il est revenu (0 : il n'était pas parti), et
     * heure de son contrôle.
     */
    long abattu, retour;
    @Nullable
    Arbre jeune;
    /** Remis par /wipe ou par le staff : revient à sa place d'origine dès qu'elle est libre, sans attendre que les joueurs s'éloignent. */
    boolean force;

    // ---- repousse ailleurs (24/12)
    /** Sa place sur la carte, s'il n'y est plus ; null : {@link #pied} est sa place d'origine. */
    @Nullable
    Ancre ancre;
    /** Matière du sol à sa place d'origine (0 : pas encore relevée). */
    byte sol;
    /**
     * Abattu : la place où il va repousser, et l'heure (ms) où elle a été choisie. Écrite dans le fichier AVANT que l'arbre n'y pousse : après un arrêt
     * brutal, un arbre déjà debout à cet endroit est reconnu, il n'en repousse pas un deuxième.
     */
    @Nullable
    Place prevue;
    long decidee;
    /** La place qu'il vient de quitter : une souche qui y réapparaît (arrêt brutal) est de trop. */
    @Nullable
    BlockPos ancien;

    // coupe en cours, de l'arbre debout à cette place (l'arbre, ou le jeune)
    double avance;
    int donne, total;
    /** Heure (ms) du dernier coup. */
    long touche;

    // ---- en mémoire seulement
    /** Numéro de sa dernière échéance ({@link Foret#planifier}) : les plus vieilles de la file ne comptent plus. */
    int tour;
    /** Aucune échéance : attend que son coin de carte se recharge. */
    boolean dort;
    /** Revenu entier depuis le démarrage du serveur : son contrôle n'aura pas besoin de son coin de carte. */
    boolean entier;
    /** Comparée au monde depuis le démarrage du serveur (arrêt brutal : l'un a pu être enregistré sans l'autre). */
    boolean verifiee;
    /** Essais de suite avec un tronçon voisin pas encore complet. */
    byte essais;
    /** Où en est la recherche d'une place ({@link Ailleurs#tirer}) ; essais de suite d'une place prise ; essais d'ôter la vieille souche. */
    byte etape, prise, soucheVue;
    /** Tronçons que touchent l'arbre et le jeune arbre, sa place d'origine et sa place prévue ({@link #relever}). */
    long[] troncons;

    Fiche(BlockPos pied, Arbre arbre, Direction sens, byte etat) {
        this.pied = pied.immutable();
        this.arbre = arbre;
        this.sens = sens;
        this.etat = etat;
        relever();
    }

    /** À refaire quand {@link #ancre} ou {@link #prevue} change (par {@link Foret} seulement : elle range les fiches par tronçon). */
    void relever() {
        long[] t = troncons(new long[0], pied, arbre, sens);
        if (ancre != null) {
            t = troncons(t, ancre.pied(), ancre.arbre(), ancre.sens());
        }
        this.troncons = prevue == null ? t : troncons(t, prevue.pied(), prevue.arbre(), prevue.sens());
    }

    /** Sa place d'origine sur la carte. */
    Ancre origine() {
        return ancre != null ? ancre : new Ancre(pied, arbre, sens, cases, sol);
    }

    /** La forme debout à cette place : le jeune arbre à mi-repousse, sinon l'arbre. */
    Arbre debout() {
        return etat == JEUNE && jeune != null ? jeune : arbre;
    }

    /** Heure du jeune arbre : la moitié du délai. */
    long milieu() {
        return abattu + (retour - abattu) / 2;
    }

    /** Plus aucune coupe en cours. */
    void intact() {
        entier = false;
        avance = 0.0;
        donne = total = 0;
        touche = 0L;
    }

    /** Comme si {@code ms} s'étaient écoulées depuis (essais du staff). */
    void vieillir(long ms) {
        abattu -= abattu > 0L ? ms : 0L;
        retour -= retour > 0L ? ms : 0L;
        touche -= touche > 0L ? ms : 0L;
    }

    private static long[] troncons(long[] deja, BlockPos pied, Arbre a, Direction sens) {
        long[] t = Arrays.copyOf(deja, deja.length + 4);
        int n = deja.length;
        Arbre jeune = Jeunes.de(a);
        for (Arbre b = a; b != null; b = b == a ? jeune : null) {
            for (int k = 0; k < b.nombre(); k++) {
                BlockPos p = b.place(pied, sens, k);
                long c = ChunkPos.asLong(p.getX() >> 4, p.getZ() >> 4);
                boolean vu = false;
                for (int i = 0; i < n && !vu; i++) {
                    vu = t[i] == c;
                }
                if (!vu) {
                    if (n == t.length) {
                        t = Arrays.copyOf(t, n * 2);
                    }
                    t[n++] = c;
                }
            }
        }
        return Arrays.copyOf(t, n);
    }
}
