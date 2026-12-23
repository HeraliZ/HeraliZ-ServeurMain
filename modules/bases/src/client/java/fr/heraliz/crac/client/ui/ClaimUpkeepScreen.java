package fr.heraliz.crac.client.ui;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.crac.Config;
import fr.heraliz.crac.block.entity.ClaimBlockEntity;
import fr.heraliz.crac.claim.UpkeepResource;
import fr.heraliz.crac.client.kit.Dessin;
import fr.heraliz.crac.menu.ClaimUpkeepMenu;
import fr.heraliz.noyau.client.kit.CasesEcran;
import fr.heraliz.noyau.client.kit.EcranConteneurVerre;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.InventaireVerre;
import fr.heraliz.noyau.client.kit.Palette;
import fr.heraliz.noyau.client.kit.PoliceHud;
import fr.heraliz.noyau.client.kit.TexteHud;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import org.joml.Matrix4f;

/**
 * Armoire de la base, onglet Entretien : le stock de planches, pierre, métal et plaques, et le temps qu'il tient. 23/12 : en
 * verre comme les coffres, le sac et l'inventaire ({@link EcranConteneurVerre} du noyau, aperçu validé le 14/11), avec les
 * trois onglets de {@link EcranAccesBase} ; c'était le dernier écran des bases dans l'ancien style (fond bleu, police de
 * Minecraft). Même menu, mêmes cases, mêmes règles : côté serveur rien ne change.
 * <p>Sous chaque case : ce que l'armoire contient / ce qu'il faut pour {@code upkeepHours} heures ; le bord de la case dit
 * l'état (vert : assez, ambre : moins d'un quart, rouge : vide, discret : aucune pièce de cette matière). Case vide : l'objet
 * attendu en transparence, le détail au survol.
 */
public class ClaimUpkeepScreen extends EcranConteneurVerre<ClaimUpkeepMenu> {
    private static final int CASES = ClaimBlockEntity.SLOTS, CADRE = InventaireVerre.CADRE, PAD = InventaireVerre.PAD;
    /** Onglets : haut, hauteur, écart. */
    private static final int ONGLETS_Y = 26, ONGLETS_H = 13, ONGLETS_ECART = 4;
    /** Cases du stock : coin de la première (cadre), écart de l'une à l'autre. */
    private static final int STOCK_X = 25, STOCK_Y = 46, STOCK_PAS = 50;
    /** Milieu des comptes et du compte à rebours, haut et épaisseur de la barre (depuis le haut du panneau). */
    private static final float COMPTE_CY = 72.5F, RESTE_CY = 84F, BARRE_Y = 91F, BARRE_H = 3F;

    private final TexteHud[] comptes = new TexteHud[CASES];
    private final long[] comptesVus = new long[CASES];
    private final ItemStack[] fantomes = new ItemStack[CASES];
    private TexteHud reste;
    private int minutesVues, couleurReste;
    private boolean usureVue;

    public ClaimUpkeepScreen(ClaimUpkeepMenu menu, Inventory inv, Component titre) {
        // trois rangées réservées au-dessus de l'inventaire : onglets, cases et comptes, compte à rebours et barre
        super(menu, inv, titre, CASES, 3);
    }

    /** Même titre que les deux autres onglets. */
    @Override
    protected String nom() {
        return Component.translatable("crac.acces.titre").getString();
    }

    @Override
    protected void init() {
        Arrays.fill(this.comptes, null);   // langue ou taille changée : textes refaits
        this.reste = null;
        super.init();
    }

    @Override
    protected void disposer() {
        super.disposer();
        for (int i = 0; i < CASES; i++) {
            CasesEcran.placer(this.menu.slots.get(i), STOCK_X + i * STOCK_PAS + PAD, STOCK_Y + PAD);
        }
    }

    // ------------------------------------------------------------------------------------------------ dessin

    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        super.render(g, mx, my, pt);
        if (this.hoveredSlot != null && this.hoveredSlot.index < CASES && !this.hoveredSlot.hasItem()) {
            g.renderComponentTooltip(this.font, this.infobulle(this.hoveredSlot.index), mx, my);
        }
    }

    @Override
    protected void renderBg(GuiGraphics g, float pt, int mx, int my) {
        super.renderBg(g, pt, mx, my);
        int x = this.leftPos, y = this.topPos;
        this.dessinerOnglets(g, mx, my);
        this.majReste();

        VertexConsumer vc = Formes.tampon(g);
        Matrix4f m = g.pose().last().pose();
        float px = Formes.pixel();
        for (int i = 0; i < CASES; i++) {
            int etat = this.etat(i);
            if (etat >= 0) {
                Formes.bord(vc, m, x + STOCK_X + i * STOCK_PAS, y + STOCK_Y, CADRE, CADRE, 2 * px, Palette.argb(etat, 190));
            }
        }
        float x0 = x + MARGE, x1 = x + this.imageWidth - MARGE, by = y + BARRE_Y;
        Formes.rect(vc, m, x0, by, x1, by + BARRE_H, Palette.argb(0xFFFFFF, 26));
        Formes.rect(vc, m, x0, by, x0 + (x1 - x0) * this.part(), by + BARRE_H, Palette.argb(this.couleurReste, 235));
        g.flush();

        for (int i = 0; i < CASES; i++) {
            if (!this.menu.getSlot(i).hasItem()) {
                this.fantome(g, i, x + STOCK_X + i * STOCK_PAS + PAD, y + STOCK_Y + PAD);
            }
        }

        for (int i = 0; i < CASES; i++) {
            int besoin = this.menu.needed(i), stock = this.menu.stored(i), etat = this.etat(i);
            int couleur = besoin <= 0 ? Palette.ATTENUE : etat == Palette.OK ? Palette.TEXTE : Palette.clair(etat, 0.25F);
            this.compte(i, stock, besoin).ajouter(g, x + STOCK_X + i * STOCK_PAS + CADRE / 2F, y + COMPTE_CY, Palette.argb(couleur, 255), TexteHud.CENTRE, false);
        }
        this.reste.ajouter(g, x + this.imageWidth / 2F, y + RESTE_CY, Palette.argb(Palette.clair(this.couleurReste, 0.2F), 255), TexteHud.CENTRE, false);
        g.flush();
    }

    /** Objet attendu dans une case vide, assombri. */
    private void fantome(GuiGraphics g, int i, int x, int y) {
        Item item = ClaimBlockEntity.resourceForSlot(i).item();
        if (item == Items.AIR) {
            return;
        }
        if (this.fantomes[i] == null || !this.fantomes[i].is(item)) {
            this.fantomes[i] = new ItemStack(item);
        }
        g.renderFakeItem(this.fantomes[i], x, y);
        g.pose().pushPose();
        g.pose().translate(0, 0, 200);   // devant l'objet (dessiné vers 150)
        g.fill(x, y, x + 16, y + 16, Palette.argb(Palette.VERRE, 150));
        g.pose().popPose();
    }

    /** État d'une case (couleur du bord) : -1 quand aucune pièce de la base n'a besoin de cette matière. */
    private int etat(int i) {
        int besoin = this.menu.needed(i), stock = this.menu.stored(i);
        if (besoin <= 0) {
            return -1;
        }
        return stock <= 0 ? Palette.DANGER : stock < besoin * 0.25 ? Palette.ALERTE : Palette.OK;
    }

    /** « 120/480 » (ou « 120 » sans besoin), dans la première police où il tient sous sa case ; refait s'il change. */
    private TexteHud compte(int i, int stock, int besoin) {
        long cle = (long) stock << 32 | besoin & 0xFFFFFFFFL;
        if (this.comptes[i] == null || this.comptesVus[i] != cle) {
            this.comptesVus[i] = cle;
            this.comptes[i] = tient(besoin <= 0 ? String.valueOf(stock) : stock + "/" + besoin, STOCK_PAS - 4);
        }
        return this.comptes[i];
    }

    /** Compte à rebours : texte et couleur, refaits seulement s'ils changent. */
    private void majReste() {
        int minutes = this.menu.upkeepMinutes();
        boolean usure = this.menu.decayEnabled();
        if (this.reste != null && minutes == this.minutesVues && usure == this.usureVue) {
            return;
        }
        this.minutesVues = minutes;
        this.usureVue = usure;
        Component texte;
        if (minutes < 0) {
            texte = Component.translatable("crac.upkeep.none");
            this.couleurReste = Palette.OK;
        } else if (!usure) {
            // dégradation coupée sur le serveur : l'entretien se consomme, mais rien ne s'use quand il manque
            texte = minutes == 0 ? Component.translatable("crac.upkeep.empty_off") : Component.translatable("crac.upkeep.lasts", duree(minutes));
            this.couleurReste = Palette.ATTENUE;
        } else if (minutes == 0) {
            texte = Component.translatable("crac.upkeep.decaying_now");
            this.couleurReste = Palette.DANGER;
        } else {
            texte = Component.translatable("crac.upkeep.decays_in", duree(minutes));
            this.couleurReste = minutes < 60 ? Palette.DANGER : minutes < 360 ? Palette.ALERTE : Palette.OK;
        }
        this.reste = tient(texte.getString(), this.imageWidth - 2 * MARGE);
    }

    /** Part de la barre remplie : temps qui reste sur {@code upkeepHours} heures (pleine sans entretien à payer). */
    private float part() {
        if (this.minutesVues < 0) {
            return 1F;
        }
        return (float) Math.min(1.0, this.minutesVues / Math.max(1.0, Config.upkeepHours.get() * 60.0));
    }

    /** Texte gras 8, ou 6,5 s'il ne tient pas en {@code place} unités. */
    private static TexteHud tient(String s, float place) {
        TexteHud t = new TexteHud(PoliceHud.TEXTE_GRAS).texte(s);
        return t.largeur() <= place ? t : new TexteHud(PoliceHud.MINI_GRAS).texte(s);
    }

    private static Component duree(int minutes) {
        int h = minutes / 60, m = minutes % 60;
        return h > 0 ? Component.translatable("crac.upkeep.duration_hm", String.valueOf(h), String.valueOf(m))
            : Component.translatable("crac.upkeep.duration_m", String.valueOf(m));
    }

    /** Case vide survolée : la matière, l'objet attendu, la quantité qu'il faut. */
    private List<Component> infobulle(int i) {
        UpkeepResource res = ClaimBlockEntity.resourceForSlot(i);
        Item item = res.item();
        int besoin = this.menu.needed(i);
        List<Component> l = new ArrayList<>(3);
        l.add(Component.translatable("crac.upkeep.res_title", Component.translatable("crac.upkeep.res." + res.name().toLowerCase(Locale.ROOT))));
        if (item != Items.AIR) {
            l.add(Component.translatable("crac.upkeep.item", item.getDescription().copy().withStyle(ChatFormatting.WHITE)).withStyle(ChatFormatting.GRAY));
        }
        double h = Config.upkeepHours.get();
        l.add(besoin <= 0 ? Component.translatable("crac.upkeep.no_pieces").withStyle(ChatFormatting.DARK_GRAY)
            : Component.translatable("crac.upkeep.needs", besoin, h == Math.floor(h) ? String.valueOf((int) h) : String.valueOf(h)).withStyle(ChatFormatting.GRAY));
        return l;
    }

    // ------------------------------------------------------------------------------------------------ onglets

    private String[] noms() {
        return new String[]{Component.translatable("crac.acces.onglet.entretien").getString(), Component.translatable("crac.acces.onglet.acces").getString(),
            Component.translatable("crac.acces.onglet.base").getString()};
    }

    /** Onglet n° {@code i} (x, largeur depuis le bord gauche du panneau), mêmes largeurs que dans {@link EcranAccesBase}. */
    private float[] onglet(String[] noms, int i) {
        float x = MARGE;
        for (int k = 0; k < i; k++) {
            x += Dessin.largeurPetitBouton(this.font, noms[k], false) + 8 + ONGLETS_ECART;
        }
        return new float[]{x, Dessin.largeurPetitBouton(this.font, noms[i], false) + 8};
    }

    /** Onglet sous la souris, -1 sinon. */
    private int ongletSous(String[] noms, double mx, double my) {
        double ry = my - this.topPos, rx = mx - this.leftPos;
        if (ry >= ONGLETS_Y && ry < ONGLETS_Y + ONGLETS_H) {
            for (int i = 0; i < noms.length; i++) {
                float[] o = this.onglet(noms, i);
                if (rx >= o[0] && rx < o[0] + o[1]) {
                    return i;
                }
            }
        }
        return -1;
    }

    private void dessinerOnglets(GuiGraphics g, int mx, int my) {
        String[] noms = this.noms();
        int survol = this.ongletSous(noms, mx, my);
        for (int i = 0; i < noms.length; i++) {
            float[] o = this.onglet(noms, i);
            Dessin.petitBouton(g, this.font, this.leftPos + o[0], this.topPos + ONGLETS_Y, o[1], ONGLETS_H, noms[i], i == 0 ? Dessin.VERT : -1, survol == i, false, Formes.pixel());
        }
    }

    @Override
    public boolean mouseClicked(double mx, double my, int bouton) {
        int onglet = bouton == 0 ? this.ongletSous(this.noms(), mx, my) : -1;
        if (onglet > 0) {
            EcranAccesBase.demander(this.menu.pos(), onglet == 2);
            return true;
        }
        return onglet == 0 || super.mouseClicked(mx, my, bouton);
    }
}
