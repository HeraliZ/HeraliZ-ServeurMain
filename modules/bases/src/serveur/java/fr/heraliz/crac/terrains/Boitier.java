package fr.heraliz.crac.terrains;

import net.minecraft.nbt.CompoundTag;
import org.jetbrains.annotations.Nullable;

/**
 * Les fusibles d'un boîtier (maison, contour ou dépendance). Une case : vide, un fusible bon, ou un fusible grillé (il reste
 * là et ne compte plus, jusqu'à sa réparation). N'importe quel fusible va dans n'importe quel boîtier.
 */
public final class Boitier {
    /** Rangs des fusibles, figés (sauvegarde) : 1 petit, 2 moyen, 3 gros, 4 rare ; 0 : case vide. */
    private static final Article[] FUSIBLES = {Article.FUSIBLE_PETIT, Article.FUSIBLE_MOYEN, Article.FUSIBLE_GROS, Article.FUSIBLE_RARE};

    /** Rang du fusible, négatif s'il est grillé. */
    byte[] cases;

    Boitier(int n) {
        this.cases = new byte[n];
    }

    static int rang(Article fusible) {
        for (int i = 0; i < FUSIBLES.length; i++) {
            if (FUSIBLES[i] == fusible) {
                return i + 1;
            }
        }
        return 0;
    }

    @Nullable
    static Article fusible(int rang) {
        int r = Math.abs(rang);
        return r == 0 || r > FUSIBLES.length ? null : FUSIBLES[r - 1];
    }

    public int taille() {
        return this.cases.length;
    }

    @Nullable
    public Article fusible(int i, boolean bon) {
        return i < 0 || i >= this.cases.length || this.cases[i] == 0 || this.cases[i] > 0 != bon ? null : fusible(this.cases[i]);
    }

    public boolean vide(int i) {
        return i >= 0 && i < this.cases.length && this.cases[i] == 0;
    }

    /** Ce que les fusibles bons ajoutent à la défense. */
    public int force() {
        int f = 0;
        for (byte b : this.cases) {
            if (b > 0) {
                f += fusible(b).niveau;
            }
        }
        return f;
    }

    public int bons() {
        int n = 0;
        for (byte b : this.cases) {
            n += b > 0 ? 1 : 0;
        }
        return n;
    }

    public int grilles() {
        int n = 0;
        for (byte b : this.cases) {
            n += b < 0 ? 1 : 0;
        }
        return n;
    }

    /** Boîtier forcé (lot 2) : tous ses fusibles grillent, aucun n'est perdu. */
    public void griller() {
        for (int i = 0; i < this.cases.length; i++) {
            this.cases[i] = (byte) -Math.abs(this.cases[i]);
        }
    }

    CompoundTag ecrire() {
        CompoundTag t = new CompoundTag();
        t.putByteArray("Cases", this.cases.clone());
        return t;
    }

    static Boitier lire(CompoundTag t) {
        byte[] l = t.getByteArray("Cases");
        Boitier b = new Boitier(l.length);
        for (int i = 0; i < l.length; i++) {
            b.cases[i] = fusible(l[i]) == null ? 0 : l[i];
        }
        return b;
    }
}
