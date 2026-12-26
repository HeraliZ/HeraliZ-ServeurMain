package fr.heraliz.loot;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.item.ItemStack;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * Butin tiré à la main par un autre mod (26/12 : corps des soldats de HeraliZ Événements), avec les mêmes tables, les mêmes
 * raretés et le même écran de fouille qu'un conteneur de la carte. API appelée par réflexion : ne pas renommer. Fil serveur.
 */
public final class ButinEvenement {
    private ButinEvenement() {
    }

    /** Sortes jamais rendues ici, quoi que demande l'appelant : on ne ressort pas armé d'un combat contre des soldats. */
    private static final Set<String> JAMAIS = Set.of("armes", "accessoires", "camos", "skins", "explosifs_t5", "explosifs_t6", "explosifs");
    /** Cases de l'écran de fouille (celles d'un conteneur de la carte). */
    public static final int CASES = RotationLoot.TAILLE;

    /**
     * {@code nombre} objets tirés dans la table (« t5 », « munitions »…) parmi ces sortes ({@code _cat} des tables ; vide :
     * toutes sauf les armes, leurs accessoires et les explosifs), sans doublon sauf les munitions. Table inconnue : rien.
     */
    public static List<ItemStack> tirer(String table, String[] sortes, int nombre, RandomSource r) {
        List<ItemStack> l = new ArrayList<>();
        TablesCoffres.Table t = TablesCoffres.table(table);
        if (t == null || nombre <= 0) return l;
        Set<String> voulues = Set.of(sortes);
        List<TablesCoffres.Entree> parmi = new ArrayList<>();
        int total = 0;
        for (TablesCoffres.Entree e : t.objets()) {
            if (e.cat() != null && JAMAIS.contains(e.cat()) || e.cat() == null && !voulues.isEmpty()) continue;
            if (!voulues.isEmpty() && !voulues.contains(e.cat()) || e.poids() <= 0 || e.item() == net.minecraft.world.item.Items.AIR) continue;
            parmi.add(e);
            total += e.poids();
        }
        if (total <= 0) return l;
        // une table faite des seules lignes voulues : le tirage (quantités, rareté inscrite, nourriture fraîche…) reste celui des conteneurs
        TablesCoffres.Table choix = new TablesCoffres.Table(1, 1, java.util.Map.of(), parmi, null, new LootBeta.Cache());
        Set<String> deja = new HashSet<>();
        for (int i = 0; i < nombre; i++) {
            ItemStack s = TablesCoffres.tirerUnique(choix, r, 0, deja);
            if (!s.isEmpty()) l.add(s);
        }
        return l;
    }

    /** Ouvre l'écran de fouille sur ce contenu ({@link #CASES} cases) : on prend, on ne dépose rien. */
    public static void fouiller(ServerPlayer p, Container c, Component titre) {
        p.openMenu(new SimpleMenuProvider((id, pi, pl) -> new RotationLoot.MenuFouille(id, pi, c), titre));
    }
}
