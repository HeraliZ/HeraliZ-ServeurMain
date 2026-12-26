package fr.heraliz.crac.client.ui;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.crac.Config;
import fr.heraliz.crac.block.entity.ClaimBlockEntity;
import fr.heraliz.crac.claim.UpkeepResource;
import fr.heraliz.crac.client.kit.Textes;
import fr.heraliz.crac.menu.ClaimUpkeepMenu;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.CaseVerre;
import fr.heraliz.noyau.client.kit.CasesEcran;
import fr.heraliz.noyau.client.kit.EcranConteneurVerre;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.InventaireVerre;
import fr.heraliz.noyau.client.kit.Palette;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.minecraft.ChatFormatting;
import net.minecraft.Util;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import org.joml.Matrix4f;

/**
 * Armoire de la base, onglet Entretien : le temps que la base tient encore, et le stock de planches, pierre, métal et plaques.
 * 23/12 : même fenêtre que les onglets Accès et Base ({@link CadreArmoire}) ; en haut le temps restant, dessous une case par
 * matière avec ce que l'armoire contient / ce qu'il faut pour {@code upkeepHours} heures et sa barre : on voit tout de suite
 * laquelle manquera la première (avant : une seule barre pour tout). Même menu, mêmes cases, mêmes règles : côté serveur rien
 * ne change.
 * <p>Couleurs : vert, assez ; ambre, moins d'un quart ; rouge, vide ; discret, aucune pièce de cette matière. Case vide :
 * l'objet attendu en transparence, le détail au survol.
 */
public class ClaimUpkeepScreen extends EcranConteneurVerre<ClaimUpkeepMenu> {
    private static final int CASES = ClaimBlockEntity.SLOTS, CADRE = InventaireVerre.CADRE, PAD = InventaireVerre.PAD;
    /** Inventaire du joueur : haut de la grille et de la barre d'accès rapide. */
    private static final int GRILLE_Y = 122, BARRE_Y = 208;
    /** Cases du stock : coin de la première (cadre), écart de l'une à l'autre. */
    private static final int STOCK_X = 25, STOCK_Y = 65, STOCK_PAS = 50;
    /** Milieu du temps restant et des comptes, haut, largeur et épaisseur des barres. */
    private static final float RESTE_CY = 56F, COMPTE_CY = 91.5F, JAUGE_Y = 97.5F, JAUGE_L = 40F, JAUGE_H = 2F;

    private final ItemStack[] fantomes = new ItemStack[CASES];
    private final String[] stocks = new String[CASES], besoins = new String[CASES];
    private final long[] comptesVus = new long[CASES];
    private String reste;
    private int minutesVues, couleurReste;
    private boolean usureVue;
    private long ouvert;

    public ClaimUpkeepScreen(ClaimUpkeepMenu menu, Inventory inv, Component titre) {
        super(menu, inv, titre, CASES, 3);
        // fenêtre commune aux trois onglets de l'armoire
        this.imageWidth = CadreArmoire.L;
        this.imageHeight = CadreArmoire.H;
        this.inventaire.disposer(CadreArmoire.MARGE, GRILLE_Y, BARRE_Y);
    }

    @Override
    protected void init() {
        CadreArmoire.ouvrir();
        this.reste = null;   // langue ou taille changée : textes refaits
        for (int i = 0; i < CASES; i++) {
            this.stocks[i] = null;
        }
        if (this.ouvert == 0) {
            this.ouvert = Util.getMillis();
        }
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

    /** Tout le panneau : la fenêtre commune, le temps restant, le stock, puis l'inventaire comme dans les autres coffres. */
    @Override
    protected void renderBg(GuiGraphics g, float pt, int mx, int my) {
        int x = this.leftPos, y = this.topPos;
        CadreArmoire.dessiner(g, this.font, x, y, CadreArmoire.ENTRETIEN, mx, my);
        this.majReste();
        float entree = Anim.sortie(Anim.progression(this.ouvert, 260));

        VertexConsumer vc = Formes.tampon(g);
        Matrix4f m = g.pose().last().pose();
        this.inventaire.filet(vc, m, x + CadreArmoire.MARGE, x + this.imageWidth - CadreArmoire.MARGE, y);
        for (int i = 0; i < this.menu.slots.size(); i++) {
            Slot s = this.menu.slots.get(i);
            if (s.isActive()) {
                CaseVerre.dessiner(vc, m, x + s.x - PAD, y + s.y - PAD, CADRE, this.isHovering(s.x, s.y, 16, 16, mx, my));
            }
        }
        float px = Formes.pixel();
        for (int i = 0; i < CASES; i++) {
            int etat = this.etat(i);
            if (etat < 0) {
                continue;
            }
            float cx = x + STOCK_X + i * STOCK_PAS + CADRE / 2F, jx = cx - JAUGE_L / 2F, jy = y + JAUGE_Y;
            Formes.bord(vc, m, x + STOCK_X + i * STOCK_PAS, y + STOCK_Y, CADRE, CADRE, 2 * px, Palette.argb(etat, 190));
            float part = Math.min(1F, this.menu.stored(i) / (float) this.menu.needed(i));
            Formes.rect(vc, m, jx, jy, jx + JAUGE_L, jy + JAUGE_H, Palette.argb(0xFFFFFF, 30));
            Formes.rect(vc, m, jx, jy, jx + JAUGE_L * part * entree, jy + JAUGE_H, Palette.argb(etat, 240));
        }
        // temps restant : pictogramme et texte, centrés ensemble
        int clair = Palette.argb(Palette.clair(this.couleurReste, 0.2F), 255);
        Textes.Police pr = Textes.largeur(Textes.GRAS_11, this.reste) + 14 <= CadreArmoire.L - 2 * CadreArmoire.MARGE ? Textes.GRAS_11 : Textes.GRAS_9;
        float w = Textes.largeur(pr, this.reste), ix = x + (this.imageWidth - w - 13F) / 2F;
        if (this.minutesVues < 0) {
            Formes.coche(vc, m, ix + 4.5F, y + RESTE_CY, 8F, 1.4F, entree, clair);
        } else {
            Pictogrammes.centrer(vc, m, Pictogrammes.HORLOGE, ix + 4.5F, y + RESTE_CY, 11F, clair);
        }
        g.flush();

        for (int i = 0; i < CASES; i++) {
            if (!this.menu.getSlot(i).hasItem()) {
                this.fantome(g, i, x + STOCK_X + i * STOCK_PAS + PAD, y + STOCK_Y + PAD);
            }
        }

        Textes.ecrire(g, pr, this.reste, ix + 13F, y + RESTE_CY, clair, Textes.GAUCHE);
        for (int i = 0; i < CASES; i++) {
            this.compte(g, i, x + STOCK_X + i * STOCK_PAS + CADRE / 2F, y + COMPTE_CY);
        }
        this.inventaire.etiquettes(g, x, y);
        g.flush();
    }

    /** « 120 / 96 » sous une case : ce qu'il y a (rouge s'il en manque trop) et ce qu'il faut, plus discret. */
    private void compte(GuiGraphics g, int i, float cx, float cy) {
        int besoin = this.menu.needed(i), stock = this.menu.stored(i), etat = this.etat(i);
        long cle = (long) stock << 32 | besoin & 0xFFFFFFFFL;
        if (this.stocks[i] == null || this.comptesVus[i] != cle) {
            this.comptesVus[i] = cle;
            this.stocks[i] = String.valueOf(stock);
            this.besoins[i] = besoin <= 0 ? "" : " / " + besoin;
        }
        Textes.Police p = Textes.largeur(Textes.GRAS_9, this.stocks[i]) + Textes.largeur(Textes.TEXTE_9, this.besoins[i]) <= STOCK_PAS - 4 ? Textes.GRAS_9 : Textes.GRAS_7;
        Textes.Police q = p == Textes.GRAS_9 ? Textes.TEXTE_9 : Textes.TEXTE_7;
        float ws = Textes.largeur(p, this.stocks[i]), wb = Textes.largeur(q, this.besoins[i]), x0 = cx - (ws + wb) / 2F;
        int couleur = besoin <= 0 ? Palette.ATTENUE : etat == Palette.OK ? Palette.TEXTE : Palette.clair(etat, 0.3F);
        Textes.ecrire(g, p, this.stocks[i], x0, cy, Palette.argb(couleur, 255), Textes.GAUCHE);
        Textes.ecrire(g, q, this.besoins[i], x0 + ws, cy, Palette.argb(Palette.ATTENUE, 255), Textes.GAUCHE);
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

    /** État d'une case (couleur du bord et de la barre) : -1 quand aucune pièce de la base n'a besoin de cette matière. */
    private int etat(int i) {
        int besoin = this.menu.needed(i), stock = this.menu.stored(i);
        if (besoin <= 0) {
            return -1;
        }
        return stock <= 0 ? Palette.DANGER : stock < besoin * 0.25 ? Palette.ALERTE : Palette.OK;
    }

    /** Temps restant : texte et couleur, refaits seulement s'ils changent. */
    private void majReste() {
        int minutes = this.menu.upkeepMinutes();
        boolean usure = this.menu.decayEnabled();
        if (this.reste != null && minutes == this.minutesVues && usure == this.usureVue) {
            return;
        }
        this.minutesVues = minutes;
        this.usureVue = usure;
        this.reste = texteReste(minutes, usure).getString();
        this.couleurReste = couleurReste(minutes, usure);
    }

    /** Ce que dit l'armoire du temps restant (aussi dans l'onglet Base). */
    static Component texteReste(int minutes, boolean usure) {
        if (minutes < 0) {
            return Component.translatable("crac.upkeep.none");
        }
        if (!usure) {
            // dégradation coupée sur le serveur : l'entretien se consomme, mais rien ne s'use quand il manque
            return minutes == 0 ? Component.translatable("crac.upkeep.empty_off") : Component.translatable("crac.upkeep.lasts", duree(minutes));
        }
        return minutes == 0 ? Component.translatable("crac.upkeep.decaying_now") : Component.translatable("crac.upkeep.decays_in", duree(minutes));
    }

    static int couleurReste(int minutes, boolean usure) {
        if (minutes < 0) {
            return Palette.OK;
        }
        if (!usure) {
            return Palette.ATTENUE;
        }
        return minutes < 60 ? Palette.DANGER : minutes < 360 ? Palette.ALERTE : Palette.OK;
    }

    static Component duree(int minutes) {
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

    // ------------------------------------------------------------------------------------------------ souris

    @Override
    public boolean mouseClicked(double mx, double my, int bouton) {
        if (bouton == 0) {
            if (CadreArmoire.surCroix(this.leftPos, this.topPos, mx, my)) {
                this.onClose();
                return true;
            }
            int onglet = CadreArmoire.onglet(this.leftPos, this.topPos, mx, my);
            if (onglet > 0) {
                CadreArmoire.clic();
                EcranAccesBase.demander(this.menu.pos(), onglet == CadreArmoire.BASE);
            }
            if (onglet >= 0) {
                return true;
            }
        }
        return super.mouseClicked(mx, my, bouton);
    }
}
