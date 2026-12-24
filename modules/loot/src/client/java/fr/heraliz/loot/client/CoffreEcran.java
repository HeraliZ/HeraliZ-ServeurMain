package fr.heraliz.loot.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.loot.CoffreBlockEntity;
import fr.heraliz.loot.CoffreMenu;
import fr.heraliz.loot.HeralizLoot;
import fr.heraliz.loot.Rarete;
import fr.heraliz.loot.RaretesObjets;
import fr.heraliz.loot.SonsLoot;
import fr.heraliz.noyau.client.kit.EcranConteneurVerre;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.InventaireVerre;
import fr.heraliz.noyau.client.kit.Palette;
import fr.heraliz.noyau.client.kit.PoliceHud;
import fr.heraliz.noyau.client.kit.TexteHud;
import fr.heraliz.noyau.client.kit.Ui;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import org.joml.Matrix4f;

/**
 * Écran d'un coffre T7 et d'une caisse de largage, en verre comme les autres conteneurs de loot ({@link EcranConteneur}),
 * avec un liseré rouge en haut. Les objets pas encore identifiés sont un « ? » rouge ; un carré se trace autour de celui
 * qu'on identifie (la durée dépend de sa rareté, inconnue avant la fin) ; à la révélation, l'objet apparaît en fondu et sa
 * case s'allume de la couleur de sa rareté (halo léger pour légendaire et plus, reflet qui passe pour l'unique), puis garde
 * le fond de rareté de tous nos écrans ({@link RaretesClient}).
 * <p>24/12 : avant, un panneau à part (cases de 18 collées, police en pixels). Même menu, mêmes cases, mêmes règles.
 */
public class CoffreEcran extends EcranConteneurVerre<CoffreMenu> {
    private static final int ROUGE = 0xE0452A, COURANT = 0xFF6A3D;
    private static final int CADRE = InventaireVerre.CADRE, PAD = InventaireVerre.PAD, NB = CoffreBlockEntity.TAILLE;
    /** Durée d'une révélation à l'écran (ticks). */
    private static final int REVELATION = 26;
    private final TexteHud compteur = new TexteHud(PoliceHud.TEXTE);
    /** Tick de la révélation de chaque case (-1 : aucune à montrer) et rareté révélée. */
    private final int[] revelee = new int[NB];
    private final Rarete[] rarete = new Rarete[NB];
    private final boolean[] vu = new boolean[NB];
    private boolean pret;
    private int ticks, restants = -1;

    public CoffreEcran(CoffreMenu menu, Inventory inv, Component titre) {
        super(menu, inv, titre, 9, NB / 9);
        java.util.Arrays.fill(revelee, -1);
    }

    private static boolean reel(ItemStack st) {
        return !st.isEmpty() && !st.is(HeralizLoot.OBJET_INCONNU.get());
    }

    /** Coffre T7 : seulement son palier (19/11, demande du propriétaire) ; caisse de largage : son nom, coupé devant le compteur. */
    @Override
    protected String nom() {
        restants = -1;
        majCompteur();
        if (menu.badge) return "";
        int place = Math.round(imageWidth - 2 * MARGE - compteur.largeur() - 8f);
        return Ui.ellipsis(font, title.getString().replaceFirst("^\\[T\\d] ", ""), PoliceHud.TEXTE_GRAS.id, place);
    }

    @Override
    protected void apresNom(GuiGraphics g, float x, float cy) {
        if (menu.badge) BadgePalier.dessiner(g, font, 7, Math.round(x - 6f), Math.round(cy - 4f));
    }

    private void majCompteur() {
        int n = menu.donnees.get(CoffreMenu.D_RESTANTS);
        if (n == restants) return;
        restants = n;
        compteur.texte(n > 0 ? I18n.get("heraliz_loot.coffre.a_identifier", n) : I18n.get("heraliz_loot.coffre.tout_identifie"));
    }

    @Override
    protected void containerTick() {
        super.containerTick();
        ticks++;
        for (int i = 0; i < NB; i++) {
            if (vu[i]) continue;
            ItemStack st = menu.getSlot(i).getItem();
            if (!reel(st)) continue;
            vu[i] = true;
            if (!pret) continue;
            // rareté inscrite (coffres T7), sinon celle de l'objet (caisses de largage : raretes.json)
            Rarete r = RaretesObjets.de(st);
            r = r == null ? Rarete.COMMUN : r;
            revelee[i] = ticks;
            rarete[i] = r;
            minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SonsLoot.revelation(r), 1f, r.haute() ? 0.75f : 0.45f));
        }
        pret = true;
        int c = menu.donnees.get(CoffreMenu.D_COURANT), p = menu.donnees.get(CoffreMenu.D_PROGRES),
                d = Math.max(1, menu.donnees.get(CoffreMenu.D_DUREE));
        if (c >= 0 && p > 0 && p % 10 == 0) {
            minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SonsLoot.TIC.get(), 0.9f + 0.5f * p / d, 0.18f));
        }
    }

    /** Âge de la révélation de cette case en ticks, ou une valeur plus grande que {@link #REVELATION} s'il n'y a rien à montrer. */
    private float age(int i, float maintenant) {
        return revelee[i] < 0 ? 999f : maintenant - revelee[i];
    }

    @Override
    protected void renderBg(GuiGraphics g, float pt, int mx, int my) {
        super.renderBg(g, pt, mx, my);
        int x = leftPos, y = topPos, courant = menu.donnees.get(CoffreMenu.D_COURANT);
        float px = Formes.pixel(), maintenant = ticks + pt;
        VertexConsumer vc = Formes.tampon(g);
        Matrix4f m = g.pose().last().pose();
        Formes.rect(vc, m, x + 2, y, x + imageWidth - 2, y + 1.5f, Palette.argb(ROUGE, 255));
        for (int i = 0; i < NB; i++) {
            Slot s = menu.slots.get(i);
            if (!s.isActive() || !s.hasItem()) continue;
            float sx = x + s.x - PAD, sy = y + s.y - PAD;
            if (!reel(s.getItem())) {
                boolean enCours = i == courant;
                int a = enCours ? (int) (34 + 16 * Mth.sin(maintenant * 0.25f)) : 14;
                Formes.rect(vc, m, sx + 1, sy + 1, sx + CADRE - 1, sy + CADRE - 1, Palette.argb(enCours ? COURANT : ROUGE, a));
                Formes.bord(vc, m, sx, sy, CADRE, CADRE, px, Palette.argb(ROUGE, 120));
                if (enCours) {
                    float f = menu.donnees.get(CoffreMenu.D_PROGRES) / (float) Math.max(1, menu.donnees.get(CoffreMenu.D_DUREE));
                    trace(vc, m, sx, sy, Mth.clamp(f, 0f, 1f), Palette.argb(COURANT, 255));
                }
                continue;
            }
            float vif = 1f - age(i, maintenant) / 14f;
            if (vif <= 0f) continue;
            Formes.rect(vc, m, sx + 1, sy + 1, sx + CADRE - 1, sy + CADRE - 1, Palette.argb(rarete[i].couleur, (int) (70 * vif)));
            Formes.bord(vc, m, sx, sy, CADRE, CADRE, 1f, Palette.argb(rarete[i].couleur, (int) (230 * vif)));
        }
        g.flush();
        majCompteur();
        compteur.ajouter(g, x + imageWidth - MARGE, y + TITRE_CY, Palette.argb(restants > 0 ? Palette.ATTENUE : Palette.OK, 255), TexteHud.DROITE, false);
        g.flush();
    }

    /** Carré tracé autour de la case (sens horaire depuis le coin haut gauche), fraction f du périmètre. */
    private static void trace(VertexConsumer vc, Matrix4f m, float x, float y, float f, int c) {
        float t = CADRE, l = f * 4f * t;
        Formes.rect(vc, m, x, y, x + Math.min(t, l), y + 1f, c);
        if (l > t) Formes.rect(vc, m, x + t - 1f, y, x + t, y + Math.min(t, l - t), c);
        if (l > 2f * t) Formes.rect(vc, m, x + t - Math.min(t, l - 2f * t), y + t - 1f, x + t, y + t, c);
        if (l > 3f * t) Formes.rect(vc, m, x, y + t - Math.min(t, l - 3f * t), x + 1f, y + t, c);
    }

    /**
     * Révélations, par-dessus les objets et sous les infobulles (dessin déjà placé au coin du panneau) : l'objet apparaît
     * en fondu ; halo doux pour légendaire et plus ; reflet pour l'unique.
     */
    @Override
    protected void renderLabels(GuiGraphics g, int mx, int my) {
        float maintenant = ticks + minecraft.getFrameTime();
        boolean dessin = false;
        for (int i = 0; i < NB; i++) {
            float age = age(i, maintenant);
            if (age > REVELATION) continue;
            Slot s = menu.slots.get(i);
            if (!s.isActive()) continue;
            if (!dessin) {
                dessin = true;
                g.pose().pushPose();
                g.pose().translate(0, 0, 300);
            }
            VertexConsumer vc = Formes.tampon(g);
            Matrix4f m = g.pose().last().pose();
            Rarete r = rarete[i];
            float sx = s.x - PAD, sy = s.y - PAD, voile = 1f - Math.max(0f, age) / 7f;
            if (voile > 0.01f) Formes.rect(vc, m, s.x, s.y, s.x + 16, s.y + 16, Palette.argb(Palette.VERRE, (int) (Math.min(1f, voile) * 235)));
            if (r.haute()) {
                float k = Mth.clamp(age / 18f, 0f, 1f), d = 1f + k * 3f;
                int a = (int) (130 * (1f - k));
                if (a > 4) Formes.bord(vc, m, sx - d, sy - d, CADRE + 2f * d, CADRE + 2f * d, 1f, Palette.argb(r.couleur, a));
            }
            if (r == Rarete.UNIQUE && age > 4f && age < 20f) {
                float bande = (age - 4f) / 16f * 26f - 4f;
                for (int k = 0; k < 16; k++) {
                    float xx = s.x + bande + k / 3f - 4f;
                    if (xx > s.x && xx < s.x + 14) Formes.rect(vc, m, xx, s.y + k, xx + 2f, s.y + k + 1, 0x40FFFFFF);
                }
            }
        }
        if (dessin) {
            g.flush();
            g.pose().popPose();
        }
    }
}
