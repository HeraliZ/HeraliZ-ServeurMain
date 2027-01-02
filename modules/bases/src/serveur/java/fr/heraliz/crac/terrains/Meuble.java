package fr.heraliz.crac.terrains;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.world.item.ItemStack;
import org.jetbrains.annotations.Nullable;

/**
 * Un meuble acheté par un clan, avec ce qu'il contient. Il vit dans la sauvegarde du clan ({@link BaseClan}), jamais dans
 * un bloc : le bloc posé sur le terrain n'est qu'une image. Améliorer la maison, déménager ou s'arrêter en pleine pose ne
 * touche donc jamais à son contenu.
 */
public final class Meuble {
    Article article;
    /** Toujours {@code article.cases} cases ; jamais de null. */
    ItemStack[] cases;
    /** Ce que la sauvegarde contenait au-delà des cases, ou illisible : gardé tel quel. */
    private final ListTag illisibles = new ListTag();

    Meuble(Article article) {
        this.article = article;
        this.cases = vides(article.cases);
    }

    private static ItemStack[] vides(int n) {
        ItemStack[] t = new ItemStack[n];
        java.util.Arrays.fill(t, ItemStack.EMPTY);
        return t;
    }

    public Article article() {
        return this.article;
    }

    public ItemStack objet(int i) {
        return i >= 0 && i < this.cases.length ? this.cases[i] : ItemStack.EMPTY;
    }

    public boolean vide() {
        for (ItemStack s : this.cases) {
            if (!s.isEmpty()) {
                return false;
            }
        }
        return this.illisibles.isEmpty();
    }

    public int occupees() {
        int n = 0;
        for (ItemStack s : this.cases) {
            if (!s.isEmpty()) {
                n++;
            }
        }
        return n;
    }

    /** Le même meuble, en plus grand : son contenu reste à sa place. Jamais plus petit. */
    boolean agrandir(Article a) {
        if (a.cases < this.cases.length) {
            return false;
        }
        ItemStack[] t = vides(a.cases);
        System.arraycopy(this.cases, 0, t, 0, this.cases.length);
        this.article = a;
        this.cases = t;
        return true;
    }

    CompoundTag ecrire() {
        CompoundTag t = new CompoundTag();
        t.putString("Meuble", this.article.id);
        ListTag l = new ListTag();
        for (int i = 0; i < this.cases.length; i++) {
            ItemStack s = this.cases[i];
            if (!s.isEmpty()) {
                CompoundTag o = new CompoundTag();
                s.save(o);
                o.putInt("Case", i);
                if (s.getCount() > Byte.MAX_VALUE) {
                    o.putInt("Nombre", s.getCount());   // Minecraft n'écrit qu'un octet
                }
                l.add(o);
            }
        }
        l.addAll(this.illisibles);
        t.put("Objets", l);
        return t;
    }

    @Nullable
    static Meuble lire(CompoundTag t) {
        Article a = Article.de(t.getString("Meuble"));
        if (a == null || a.genre != Article.Genre.MEUBLE) {
            return null;
        }
        Meuble m = new Meuble(a);
        ListTag l = t.getList("Objets", Tag.TAG_COMPOUND);
        for (int i = 0; i < l.size(); i++) {
            CompoundTag o = l.getCompound(i);
            int c = o.getInt("Case");
            ItemStack s = ItemStack.of(o);
            if (s.isEmpty() || c < 0 || c >= m.cases.length || !m.cases[c].isEmpty()) {
                m.illisibles.add(o.copy());   // objet d'un mod retiré : il revient avec lui
                continue;
            }
            if (o.contains("Nombre", Tag.TAG_INT)) {
                s.setCount(o.getInt("Nombre"));
            }
            m.cases[c] = s;
        }
        return m;
    }
}
