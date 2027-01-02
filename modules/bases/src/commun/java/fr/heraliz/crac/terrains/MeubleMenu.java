package fr.heraliz.crac.terrains;

import fr.heraliz.crac.registry.ModMenus;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.DataSlot;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.common.extensions.IForgeMenuType;
import net.minecraftforge.registries.RegistryObject;
import org.jetbrains.annotations.NotNull;

/**
 * Meuble de rangement d'un terrain : au plus 54 cases à l'écran, le reste par pages. Le joueur ne reçoit que la page ouverte ;
 * le contenu entier reste au serveur ({@code Stockages}).
 */
public class MeubleMenu extends AbstractContainerMenu {
    public static final RegistryObject<net.minecraft.world.inventory.MenuType<MeubleMenu>> TYPE =
        ModMenus.MENUS.register("meuble_terrain", () -> IForgeMenuType.create(MeubleMenu::new));
    /** Boutons (clickMenuButton) : page d'avant, page d'après. */
    public static final int AVANT = 0, APRES = 1;

    private final Container tout;
    private final Article article;
    private final boolean grosSeulement, sansGros;
    private final int visibles;
    private final DataSlot page = DataSlot.standalone();

    /** Joueur. */
    public MeubleMenu(int id, Inventory inv, FriendlyByteBuf buf) {
        this(id, inv, article(buf), buf.readBoolean());
    }

    private static Article article(FriendlyByteBuf buf) {
        Article a = Article.tous()[Math.floorMod(buf.readVarInt(), Article.tous().length)];
        return a.stockage() ? a : Article.RANGEMENT_PETIT;
    }

    private MeubleMenu(int id, Inventory inv, Article a, boolean sansGros) {
        this(id, inv, new SimpleContainer(a.cases), a, sansGros);
    }

    public MeubleMenu(int id, Inventory inv, Container tout, Article a, boolean sansGros) {
        super(TYPE.get(), id);
        checkContainerSize(tout, a.cases);
        this.tout = tout;
        this.article = a;
        this.grosSeulement = a.gros;
        this.sansGros = sansGros && !a.gros;
        this.visibles = a.colonnes() * a.lignes();
        boolean client = inv.player.level().isClientSide;
        // le joueur : une page qui reçoit ce que le serveur montre ; le serveur : une fenêtre sur le contenu entier
        Container vue = client ? new SimpleContainer(this.visibles) : new Page();
        tout.startOpen(inv.player);
        int x0 = (176 - a.colonnes() * 18) / 2 + 1;
        for (int i = 0; i < this.visibles; i++) {
            this.addSlot(new Slot(vue, i, x0 + i % a.colonnes() * 18, 18 + i / a.colonnes() * 18) {
                @Override
                public boolean mayPlace(@NotNull ItemStack s) {
                    return MeubleMenu.this.accepte(s);
                }
            });
        }
        int yi = 18 + a.lignes() * 18 + 13;
        for (int i = 0; i < 27; i++) {
            this.addSlot(new Slot(inv, i + 9, 8 + i % 9 * 18, yi + i / 9 * 18));
        }
        for (int c = 0; c < 9; c++) {
            this.addSlot(new Slot(inv, c, 8 + c * 18, yi + 58));
        }
        this.addDataSlot(this.page);
    }

    public Article article() {
        return this.article;
    }

    public int page() {
        return this.page.get();
    }

    public int pages() {
        return (this.article.cases + this.visibles - 1) / this.visibles;
    }

    boolean accepte(ItemStack s) {
        return this.grosSeulement ? GrosObjets.est(s) : !this.sansGros || !GrosObjets.est(s);
    }

    @Override
    public boolean clickMenuButton(@NotNull Player p, int b) {
        int n = this.page.get() + (b == APRES ? 1 : b == AVANT ? -1 : 0);
        if (n < 0 || n >= this.pages() || n == this.page.get()) {
            return false;
        }
        this.page.set(n);
        this.broadcastChanges();
        return true;
    }

    @NotNull
    @Override
    public ItemStack quickMoveStack(@NotNull Player p, int index) {
        Slot slot = this.slots.get(index);
        if (!slot.hasItem()) {
            return ItemStack.EMPTY;
        }
        ItemStack st = slot.getItem(), avant = st.copy();
        if (index < this.visibles) {
            if (!this.moveItemStackTo(st, this.visibles, this.slots.size(), true)) {
                return ItemStack.EMPTY;
            }
        } else if (!this.accepte(st) || !this.moveItemStackTo(st, 0, this.visibles, false)) {
            return ItemStack.EMPTY;
        }
        if (st.isEmpty()) {
            slot.setByPlayer(ItemStack.EMPTY);
        } else {
            slot.setChanged();
        }
        return avant;
    }

    @Override
    public boolean stillValid(@NotNull Player p) {
        return this.tout.stillValid(p);
    }

    @Override
    public void removed(@NotNull Player p) {
        super.removed(p);
        this.tout.stopOpen(p);
    }

    /** La page ouverte, vue comme un conteneur : chaque case est une case du contenu entier. */
    private final class Page implements Container {
        private int vraie(int i) {
            return MeubleMenu.this.page.get() * MeubleMenu.this.visibles + i;
        }

        @Override
        public int getContainerSize() {
            return MeubleMenu.this.visibles;
        }

        @Override
        public boolean isEmpty() {
            return MeubleMenu.this.tout.isEmpty();
        }

        @NotNull
        @Override
        public ItemStack getItem(int i) {
            return MeubleMenu.this.tout.getItem(this.vraie(i));
        }

        @NotNull
        @Override
        public ItemStack removeItem(int i, int n) {
            return MeubleMenu.this.tout.removeItem(this.vraie(i), n);
        }

        @NotNull
        @Override
        public ItemStack removeItemNoUpdate(int i) {
            return MeubleMenu.this.tout.removeItemNoUpdate(this.vraie(i));
        }

        @Override
        public void setItem(int i, @NotNull ItemStack s) {
            MeubleMenu.this.tout.setItem(this.vraie(i), s);
        }

        @Override
        public boolean canPlaceItem(int i, @NotNull ItemStack s) {
            return MeubleMenu.this.accepte(s);
        }

        @Override
        public void setChanged() {
            MeubleMenu.this.tout.setChanged();
        }

        @Override
        public boolean stillValid(@NotNull Player p) {
            return MeubleMenu.this.tout.stillValid(p);
        }

        @Override
        public void clearContent() {
            // jamais vidé d'un coup
        }
    }
}
