package fr.heraliz.corps.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.corps.client.kit.HzButton;
import fr.heraliz.corps.client.kit.Ui;
import fr.heraliz.corps.entite.CorpsContenu;
import fr.heraliz.corps.entite.CorpsEntity;
import fr.heraliz.corps.menu.CorpsMenu;
import fr.heraliz.noyau.client.kit.CasesEcran;
import fr.heraliz.noyau.client.kit.CaseVerre;
import fr.heraliz.noyau.client.kit.EcranConteneurVerre;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.InventaireVerre;
import fr.heraliz.noyau.client.kit.Palette;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import fr.heraliz.noyau.client.kit.PoliceHud;
import fr.heraliz.noyau.client.kit.TexteHud;
import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import org.joml.Matrix4f;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Fouille d'un corps, en verre comme l'inventaire, le sac et les conteneurs de loot ({@link EcranConteneurVerre} du noyau) :
 * EN HAUT le corps, EN DESSOUS « ton inventaire ».
 * <ul>
 *     <li>en-tete : « Corps de X » (petit rond de la couleur du clan si le mort en etait), a droite le temps avant que le
 *     corps disparaisse (detail au survol), dessous la cause de la mort ;</li>
 *     <li>equipement (tete, torse, jambes, pieds, main gauche), sac (avec le nombre d'objets dedans) et accessoires (Curios)
 *     qu'il portait, son inventaire (3 rangees, puis sa barre rapide), ses autres objets, puis « Tout prendre » ;</li>
 *     <li>« Inventaire plein », en rouge a cote de « Sur toi », s'il reste des objets sur le corps et plus aucune place.</li>
 * </ul>
 * 23/12 : avant, la texture grise du coffre de Minecraft et sa police en pixels, le style qu'avaient les conteneurs avant que
 * le proprietaire les passe en verre (14/11). Memes cases aux memes numeros et memes regles : seule leur place a l'ecran
 * change ({@link CasesEcran}) ; {@code Disposition} (places du menu) ne sert plus a l'ecran.
 */
public class CorpsEcran extends EcranConteneurVerre<CorpsMenu> {
    private static final int PAS = InventaireVerre.PAS, CADRE = InventaireVerre.CADRE, PAD = InventaireVerre.PAD, COLONNES = 9;
    /** Milieu du nom et de la cause de la mort, filet sous l'en-tete, haut des cases, hauteur du bouton. */
    private static final float NOM_CY = 11f, CAUSE_CY = 21f;
    private static final int FILET_Y = 28, CASES_Y = 34, BOUTON_H = 16;
    /** Rangee du haut : 4 pieces d'armure (tete en premier), main gauche, sac ; les accessoires suivent. */
    private static final int EQUIPEMENT = 6;

    private final int yInventaire, yBarre, yAutres, yBouton;
    private final TexteHud nom = new TexteHud(PoliceHud.TEXTE_GRAS), cause = new TexteHud(PoliceHud.MINI), temps = new TexteHud(PoliceHud.TEXTE_GRAS),
            etiquette = new TexteHud(PoliceHud.MINI_GRAS, 0.9f), plein = new TexteHud(PoliceHud.MINI_GRAS), nombreSac = new TexteHud(PoliceHud.MINI_GRAS);
    private HzButton toutPrendre;
    /** Il reste des objets sur le corps et plus aucune place chez le joueur. */
    private boolean pleinAffiche;
    private long secondes = -1;
    private int dansSac;

    public CorpsEcran(CorpsMenu menu, Inventory inv, Component titre) {
        // assez de rangees pour toutes les cases du corps (aucune n'est cachee), posees ensuite par disposer()
        super(menu, inv, titre, COLONNES, (menu.nbCorps() + COLONNES - 1) / COLONNES);
        int rangs = (EQUIPEMENT + menu.nbCurios() + COLONNES - 1) / COLONNES, autres = (menu.nbAutres() + COLONNES - 1) / COLONNES;
        yInventaire = CASES_Y + rangs * PAS - (PAS - CADRE) + 7 + InventaireVerre.ETIQUETTE;
        yBarre = yInventaire + 3 * PAS + 2;
        yAutres = yBarre + PAS + 2;
        yBouton = (autres > 0 ? yAutres + autres * PAS - (PAS - CADRE) : yBarre + CADRE) + 6;
        int yGrille = yBouton + BOUTON_H + 14 + InventaireVerre.ETIQUETTE, yRapide = yGrille + InventaireVerre.HAUTEUR + 8 + InventaireVerre.ETIQUETTE;
        imageHeight = yRapide + CADRE + MARGE;
        inventaire.disposer(MARGE, yGrille, yRapide);
    }

    @Override
    protected void init() {
        super.init();
        CorpsEntity c = menu.corps();
        temps.texte("0:00");
        cause.texte(c == null ? "" : Ui.ellipsis(font, c.cause().getString(), PoliceHud.MINI.id, imageWidth - 2 * MARGE));
        etiquette.texte(t("inventaire"));
        plein.texte(t("plein"));
        secondes = -1;
        dansSac = -1;
        toutPrendre = addRenderableWidget(new HzButton(leftPos + MARGE, topPos + yBouton, imageWidth - 2 * MARGE, BOUTON_H,
                Component.translatable("gui.heraliz_corps.tout_prendre"), Ui.OR, this::prendreTout).look(HzButton.Look.PRIMARY));
        toutPrendre.setTooltip(Tooltip.create(Component.translatable("gui.heraliz_corps.tout_prendre_aide")));
        majEtat();
    }

    private static String t(String cle) {
        return Component.translatable("gui.heraliz_corps." + cle).getString();
    }

    @Override
    protected void disposer() {
        super.disposer();
        for (int i = 0; i < menu.nbCorps(); i++) {
            if (i < 9) poser(i, i, yBarre);
            else if (i < CorpsContenu.NB_INVENTAIRE) poser(i, (i - 9) % COLONNES, yInventaire + (i - 9) / COLONNES * PAS);
            else if (i < CorpsContenu.MAIN_GAUCHE) poser(i, 3 - (i - CorpsContenu.ARMURE), CASES_Y);   // tete, torse, jambes, pieds
            else if (i < CorpsContenu.CURIOS + menu.nbCurios()) {
                int k = i - CorpsContenu.ARMURE;   // main gauche, sac, puis les accessoires
                poser(i, k % COLONNES, CASES_Y + k / COLONNES * PAS);
            } else {
                int k = i - CorpsContenu.CURIOS - menu.nbCurios();
                poser(i, k % COLONNES, yAutres + k / COLONNES * PAS);
            }
        }
    }

    private void poser(int index, int colonne, int y) {
        CasesEcran.placer(menu.slots.get(index), MARGE + PAD + colonne * PAS, y + PAD);
    }

    private void prendreTout() {
        if (minecraft.gameMode != null) minecraft.gameMode.handleInventoryButtonClick(menu.containerId, CorpsMenu.BOUTON_TOUT_PRENDRE);
    }

    @Override
    public void containerTick() {
        super.containerTick();
        majEtat();
    }

    /** « Tout prendre » actif tant qu'il reste un objet ; « Inventaire plein » s'il reste des objets et plus de place. */
    private void majEtat() {
        if (toutPrendre == null) return;
        boolean reste = false;
        for (int i = 0; i < menu.nbCorps() && !reste; i++) reste = menu.slots.get(i).hasItem();
        toutPrendre.active = reste;
        boolean place = false;
        for (int i = menu.nbCorps(); i < menu.slots.size() && !place; i++) place = !menu.slots.get(i).hasItem();
        pleinAffiche = reste && !place;
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float pt) {
        super.render(g, mouseX, mouseY, pt);
        // detail du minuteur au survol
        CorpsEntity c = menu.corps();
        float xt = leftPos + imageWidth - MARGE - temps.largeur() - 12;
        if (c != null && hoveredSlot == null && menu.getCarried().isEmpty() && mouseX >= xt && mouseX < leftPos + imageWidth - MARGE + 1
                && mouseY >= topPos + 5 && mouseY < topPos + 17) {
            g.renderTooltip(font, Component.translatable(c.vide() ? "hud.heraliz_corps.vide" : "hud.heraliz_corps.disparait", heure()), mouseX, mouseY);
        }
    }

    private String heure() {
        return String.format(Locale.ROOT, "%d:%02d", secondes / 60, secondes % 60);
    }

    @Override
    protected void renderBg(GuiGraphics g, float pt, int mx, int my) {
        int x = leftPos, y = topPos, xd = x + imageWidth - MARGE;
        CorpsEntity c = menu.corps();
        boolean minuteur = c != null && minecraft.level != null;
        if (minuteur) {
            long s = Math.max(0, c.expire() - minecraft.level.getGameTime()) / 20;
            if (s != secondes) {
                secondes = s;
                temps.texte(heure());
            }
        }
        boolean ami = c != null && c.clanAmi;
        float xNom = x + MARGE + (ami ? 9f : 0f);
        if (nom.vide()) nom.texte(Ui.ellipsis(font, title.getString(), PoliceHud.TEXTE_GRAS.id, Math.round(xd - temps.largeur() - 20 - xNom)));

        Ui.glass(g, x, y, imageWidth, imageHeight, 205);
        VertexConsumer vc = Formes.tampon(g);
        Matrix4f m = g.pose().last().pose();
        float px = Formes.pixel();
        Formes.rect(vc, m, x + 10, y + FILET_Y, x + imageWidth - 10, y + FILET_Y + px, Palette.argb(0xFFFFFF, 23));
        inventaire.filet(vc, m, x + 10, x + imageWidth - 10, y);
        for (int i = 0; i < menu.slots.size(); i++) {
            Slot s = menu.slots.get(i);
            if (s.isActive()) CaseVerre.dessiner(vc, m, x + s.x - PAD, y + s.y - PAD, CADRE, isHovering(s.x, s.y, 16, 16, mx, my));
        }
        if (ami) Formes.disque(vc, m, x + MARGE + 2.5f, y + NOM_CY, 2.5f, Palette.argb(Ui.accent(), 255), px);
        int ct = Palette.argb(minuteur && secondes < 60 ? Palette.clair(Palette.DANGER, 0.45f) : Palette.ATTENUE, 255);
        if (minuteur) Pictogrammes.centrer(vc, m, Pictogrammes.HORLOGE, xd - temps.largeur() - 7f, y + NOM_CY, 8f, ct);
        g.flush();
        nom.ajouter(g, xNom, y + NOM_CY, Palette.argb(Palette.TEXTE, 255), TexteHud.GAUCHE, false);
        cause.ajouter(g, x + MARGE, y + CAUSE_CY, Palette.argb(Palette.ATTENUE, 255), TexteHud.GAUCHE, false);
        if (minuteur) temps.ajouter(g, xd, y + NOM_CY, ct, TexteHud.DROITE, false);
        etiquette.ajouter(g, x + MARGE, y + yInventaire - InventaireVerre.ETIQUETTE, Palette.argb(Palette.ATTENUE, 255), TexteHud.GAUCHE, false);
        inventaire.etiquettes(g, x, y);
        if (pleinAffiche) {
            plein.ajouter(g, xd, y + inventaire.yGrille() - InventaireVerre.ETIQUETTE, Palette.argb(Palette.clair(Palette.DANGER, 0.45f), 255), TexteHud.DROITE, false);
        }
        g.flush();
    }

    /** Nombre d'objets dans le sac, au coin de sa case (par-dessus l'objet). */
    @Override
    protected void renderLabels(GuiGraphics g, int mx, int my) {
        Slot s = menu.slots.get(CorpsContenu.SAC);
        int n = s.hasItem() ? objetsDansSac(s.getItem()) : 0;
        if (n != dansSac) {
            dansSac = n;
            nombreSac.texte(n > 0 ? String.valueOf(n) : "");
        }
        if (n <= 0) return;
        g.pose().pushPose();
        g.pose().translate(0, 0, 250);
        nombreSac.ajouter(g, s.x + 17f, s.y + 13.5f, 0xFFFFFFFF, TexteHud.DROITE, true);
        g.flush();
        g.pose().popPose();
    }

    /** Objets ranges dans un sac (liste « Items » de son NBT, celle de HeraliZ Backpack). */
    private static int objetsDansSac(ItemStack sac) {
        CompoundTag t = sac.getTag();
        return t == null ? 0 : t.getList("Items", 10).size();
    }

    /** Case du corps (et non de l'inventaire du joueur). */
    private boolean estCorps(Slot s) {
        return minecraft != null && minecraft.player != null && s.container != minecraft.player.getInventory();
    }

    @Override
    protected List<Component> getTooltipFromContainerItem(ItemStack stack) {
        List<Component> l = super.getTooltipFromContainerItem(stack);
        Slot s = hoveredSlot;
        if (s != null && estCorps(s)) {
            String id = menu.idCurios(s.getContainerSlot());
            if (!id.isEmpty()) {
                l = new ArrayList<>(l);
                l.add(Component.translatable("gui.heraliz_corps.porte_en", Component.translatable("curios.identifier." + id))
                        .withStyle(ChatFormatting.DARK_GRAY));
            } else if (s.getContainerSlot() == CorpsContenu.SAC) {
                l = new ArrayList<>(l);
                int n = objetsDansSac(stack);
                l.add(Component.translatable(n == 1 ? "gui.heraliz_corps.sac_objet" : "gui.heraliz_corps.sac_objets", n).withStyle(ChatFormatting.DARK_GRAY));
            }
        }
        return l;
    }
}
