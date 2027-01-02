package fr.heraliz.crac.terrains;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraftforge.registries.ForgeRegistries;

/** Ce que fond la fonderie : un minerai de la carte (HeraliZ Récolte) en lingots. L'ordre sert au réseau : ajouter à la fin. */
public enum Fonte {
    METAL("heraliz_recolte:minerai_fer"), TITANE("heraliz_recolte:minerai_rare");

    private static final Fonte[] TOUTES = values();

    public final ResourceLocation minerai;
    public final String lingot = "lingot_" + this.name().toLowerCase(java.util.Locale.ROOT);

    Fonte(String minerai) {
        this.minerai = new ResourceLocation(minerai);
    }

    public static Fonte[] toutes() {
        return TOUTES;
    }

    /** Le minerai ; l'air si HeraliZ Récolte n'est pas là. */
    public Item minerai() {
        Item i = ForgeRegistries.ITEMS.getValue(this.minerai);
        return i == null ? net.minecraft.world.item.Items.AIR : i;
    }

    public Item lingot() {
        return ContenuTerrains.LINGOTS.get(this).get();
    }
}
