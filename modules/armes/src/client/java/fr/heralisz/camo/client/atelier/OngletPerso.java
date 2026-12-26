package fr.heralisz.camo.client.atelier;

import fr.heralisz.camo.client.kit.Ui;
import fr.heralisz.camo.decor.DecorCatalog;
import fr.heralisz.camo.decor.DecorData;
import fr.heralisz.camo.decor.DecorItems;
import fr.heralisz.camo.decor.client.RefitDecorTab;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;

import java.util.ArrayList;
import java.util.List;

/**
 * Onglet Personnaliser : sous les onglets, une case par place sur l'arme (5 stickers et le StatTrack) : un clic reprend celui
 * qui est collé pour le déplacer, sa croix le gratte ; dessous, les stickers et modules StatTrack de l'inventaire. Choisir un
 * sticker, puis cliquer sur l'arme pour le coller (molette : tourner, Maj + molette : taille, clic droit : annuler) ; le
 * StatTrack se pose tout seul. Placement et envoi au serveur : RefitDecorTab (le serveur revérifie tout).
 * <p>
 * 18/11 (moins de texte) : le mode d'emploi est dans l'infobulle de chaque objet ; pendant une pose, seulement ce qui ne se
 * devine pas : molette et Maj + molette.
 * <p>
 * 23/12 : plus de panneaux sur les côtés, l'arme est libre d'un bout à l'autre : un sticker se colle aussi sur le canon et
 * sur la crosse.
 */
final class OngletPerso implements AtelierArme.Partie {
   private static final int RANG_H = 28, CASE = 28, CROIX = 14, ECART = 4, MARGE_BANDE = 4;

   private final AtelierArme a;
   private List<DecorData.Sticker> stickers = List.of();
   private boolean statTrack;
   private List<Integer> objets = List.of();
   /** Bande des objets de l'inventaire : haut, largeur, hauteur. */
   private int bandeY, bandeW, bandeH;

   OngletPerso(AtelierArme a) {
      this.a = a;
   }

   @Override
   public void construire() {
      LocalPlayer p = Minecraft.getInstance().player;
      if (p == null) return;
      ItemStack gun = AtelierArme.arme();
      Font font = this.a.police();
      this.stickers = DecorData.stickers(gun);
      this.statTrack = DecorData.hasStatTrak(gun);

      // les places de l'arme : 5 stickers, puis le StatTrack
      int n = DecorData.MAX_STICKERS + 1, w = (this.a.libre() - (n - 1) * ECART) / n, y = AtelierArme.HAUT;
      for (int i = 0; i < n; i++) {
         int x = AtelierArme.MARGE + i * (w + ECART), index = i;
         boolean stat = i == n - 1, plein = stat ? this.statTrack : i < this.stickers.size();
         if (plein && !stat) {
            // gratter : la croix au bout de la case (avant elle dans la liste pour prendre le clic, donc dessinée par la case)
            this.a.ajouter(new Zone(x + w - CROIX - 3, y + (RANG_H - CROIX) / 2, CROIX, CROIX, (g, z, mx, my, pt) -> {
               if (z.survol()) this.a.infobulle(List.of(Ui.in(AtelierArme.trc("gratter"), Ui.FONT).withStyle(st -> st.withColor(Ui.DANGER))));
            }, () -> RefitDecorTab.gratterSticker(index), null));
         }
         this.a.ajouter(new Zone(x, y, w, RANG_H, (g, z, mx, my, pt) -> this.dessinerPlace(g, z, index, stat, plein, mx, my),
            !plein ? null : stat ? RefitDecorTab::deplacerStatTrack : () -> RefitDecorTab.deplacerSticker(index), null));
      }
      this.a.bloc(AtelierArme.MARGE, y, this.a.libre(), RANG_H);

      // les objets de l'inventaire
      Inventory inv = p.getInventory();
      List<Integer> o = new ArrayList<>();
      for (int i = 0; i < inv.getContainerSize(); i++) {
         ItemStack s = inv.getItem(i);
         if (s.getItem() instanceof DecorItems.StickerItem || s.getItem() instanceof DecorItems.StatTrakItem) o.add(i);
      }
      this.objets = o;
      this.bandeY = y + RANG_H + ECART;
      int parRang = Math.max(1, (this.a.libre() - 2 * MARGE_BANDE + 2) / (CASE + 2)), nb = Math.min(o.size(), 2 * parRang);
      int rangs = (nb + parRang - 1) / parRang;
      this.bandeW = nb == 0 ? font.width(Ui.lit(AtelierArme.tr("decor_inventaire_vide"), Ui.FONT)) + 24 : 2 * MARGE_BANDE + Math.min(nb, parRang) * (CASE + 2) - 2;
      this.bandeH = nb == 0 ? 24 : 2 * MARGE_BANDE + rangs * (CASE + 2) - 2;
      for (int k = 0; k < nb; k++) {
         int slot = o.get(k);
         this.a.ajouter(new Zone(AtelierArme.MARGE + MARGE_BANDE + (k % parRang) * (CASE + 2), this.bandeY + MARGE_BANDE + (k / parRang) * (CASE + 2), CASE, CASE,
            (g, z, mx, my, pt) -> this.dessinerCase(g, z, slot), () -> RefitDecorTab.choisirObjet(slot), null));
      }
      this.a.bloc(AtelierArme.MARGE, this.bandeY, this.bandeW, this.bandeH);
   }

   @Override
   public String signature() {
      LocalPlayer p = Minecraft.getInstance().player;
      if (p == null) return "";
      StringBuilder sb = new StringBuilder();
      ItemStack gun = AtelierArme.arme();
      sb.append(gun.getTag() != null ? String.valueOf(gun.getTag().get(DecorData.KEY)) : "").append('|');
      Inventory inv = p.getInventory();
      for (int i = 0; i < inv.getContainerSize(); i++) {
         ItemStack s = inv.getItem(i);
         if (s.getItem() instanceof DecorItems.StickerItem || s.getItem() instanceof DecorItems.StatTrakItem) {
            sb.append(i).append(':').append(s.getItem()).append('x').append(s.getCount()).append(';');
         }
      }
      return sb.toString();
   }

   // ------------------------------------------------------------------ dessin
   @Override
   public void dessiner(GuiGraphics g, int mx, int my, float pt) {
      Font font = this.a.police();
      Ui.glass(g, AtelierArme.MARGE, this.bandeY, this.bandeW, this.bandeH);
      if (this.objets.isEmpty()) {
         Ui.gauche(g, font, Ui.lit(AtelierArme.tr("decor_inventaire_vide"), Ui.FONT), Ui.FONT, AtelierArme.MARGE + 12, this.bandeY + this.bandeH / 2f, Ui.argb(Ui.TEXT, 255));
      }
   }

   /** Une place sur l'arme : libre (son nom seul), ou ce qui y est collé et « Déplacer ». */
   private void dessinerPlace(GuiGraphics g, Zone z, int index, boolean stat, boolean plein, int mx, int my) {
      Font font = this.a.police();
      int x = z.getX(), y = z.getY(), w = z.getWidth(), h = z.getHeight();
      boolean surCroix = plein && !stat && mx >= x + w - CROIX - 3 && mx < x + w - 3 && my >= y + (h - CROIX) / 2 && my < y + (h + CROIX) / 2;
      boolean bouge = plein && RefitDecorTab.enDeplacement(stat ? 0 : index, stat), survol = plein && z.survol() && !surCroix;
      int accent = Ui.accent();
      Ui.glass(g, x, y, w, h, plein ? Ui.VERRE_ALPHA : 120);
      if (bouge) {
         Ui.soft(g, x, y, w, h, Ui.argb(accent, 46));
         Ui.softOutline(g, x, y, w, h, Ui.argb(accent, 255));
      } else if (survol) {
         Ui.soft(g, x, y, w, h, Ui.argb(0xFFFFFF, 18));
      }
      if (!plein) {
         Ui.spacedCentre(g, font, AtelierArme.tr(stat ? "stattrack" : "sticker"), Ui.SMALL, x + w / 2f, y + h / 2f, Ui.argb(Ui.MUTED, 200), 0.7f);
         return;
      }
      int couleur = stat ? Ui.AMBRE : couleurFinition(this.stickers.get(index).finish()), fin = x + w - (stat ? 6 : 19);
      if (!stat) {
         float cx = x + w - 3 - CROIX / 2f, cy = y + h / 2f;
         if (surCroix) Ui.soft(g, x + w - CROIX - 3, y + (h - CROIX) / 2, CROIX, CROIX, Ui.argb(Ui.DANGER, 60));
         Ui.centre(g, font, Ui.lit("×", Ui.BOLD), Ui.BOLD, cx, cy, Ui.argb(surCroix ? 0xFFFFFF : Ui.MUTED, 255));
      }
      Ui.point(g, x + 7, y + 7, couleur, 255);
      String nom = stat ? AtelierArme.tr("stattrack") : Component.translatable("sticker.heralisz_camo." + this.stickers.get(index).id()).getString();
      Ui.gauche(g, font, Ui.lit(Ui.ellipsis(font, nom, Ui.FONT, fin - x - 16), Ui.FONT), Ui.FONT, x + 16, y + 9f, Ui.argb(Ui.TEXT, 255));
      String t = Dessins.couperEspace(font, AtelierArme.tr("deplacer"), Ui.SMALL, 0.6f, fin - x - 16);
      Ui.spacedMilieu(g, font, t, Ui.SMALL, x + 16, y + 20f, Ui.argb(survol || bouge ? 0xFFFFFF : Ui.mix(accent, 0xFFFFFF, 0.25f), 255), 0.6f);
   }

   /** Pendant un placement : une ligne discrète en bas de l'écran, ce qui ne se devine pas (molette, Maj + molette). */
   @Override
   public void dessinerDessus(GuiGraphics g, int mx, int my, float pt) {
      if (!RefitDecorTab.enPose(-1)) return;
      Font font = this.a.police();
      Component t = Ui.in(AtelierArme.trc("pose_aide"), Ui.FONT);
      int w = Math.min(this.a.libre(), font.width(t) + 28);
      int x = (this.a.width - w) / 2, y = this.a.height - AtelierArme.BAS - 22;
      Ui.glass(g, x, y, w, 22);
      Ui.centre(g, font, t, Ui.FONT, this.a.width / 2f, y + 11, Ui.argb(Ui.TEXT, 255));
   }

   private void dessinerCase(GuiGraphics g, Zone z, int slot) {
      LocalPlayer p = Minecraft.getInstance().player;
      if (p == null) return;
      ItemStack s = p.getInventory().getItem(slot);
      if (s.isEmpty()) return;
      boolean choisie = RefitDecorTab.enPose(slot);
      boolean posable = RefitDecorTab.posable(s);
      int x = z.getX(), y = z.getY();
      int accent = Ui.accent();
      Ui.soft(g, x, y, CASE, CASE, choisie ? Ui.argb(accent, 40) : Ui.argb(0xFFFFFF, z.survol() && posable ? 16 : 8));
      Ui.softOutline(g, x + 1, y + 1, CASE - 2, CASE - 2, choisie ? Ui.argb(accent, 220) : Ui.argb(0xFFFFFF, z.survol() && posable ? 60 : 22));
      g.pose().pushPose();
      g.pose().translate(x + 2, y + 2, 0);
      g.pose().scale(1.5f, 1.5f, 1);
      g.renderItem(s, 0, 0);
      g.pose().popPose();
      if (s.getCount() > 1) {
         g.pose().pushPose();
         g.pose().translate(0, 0, 300);
         Component n = Ui.lit(String.valueOf(s.getCount()), Ui.BOLD);
         Ui.droite(g, this.a.police(), n, Ui.BOLD, x + CASE - 2.5f, y + CASE - 6f, Ui.argb(0, 210));
         Ui.droite(g, this.a.police(), n, Ui.BOLD, x + CASE - 3f, y + CASE - 6.5f, 0xFFFFFFFF);
         g.pose().popPose();
      }
      if (!posable) {
         g.pose().pushPose();
         g.pose().translate(0, 0, 300);
         g.fill(x + 1, y + 1, x + CASE - 1, y + CASE - 1, Ui.argb(0x0D0F14, 150));
         g.pose().popPose();
      }
      if (z.survol()) {
         List<Component> l = new ArrayList<>();
         l.add(Ui.in(s.getHoverName(), Ui.BOLD));
         l.add(Ui.in(AtelierArme.trc(!posable ? (s.getItem() instanceof DecorItems.StatTrakItem ? "stattrack_deja" : "stickers_pleins")
            : s.getItem() instanceof DecorItems.StatTrakItem ? "stattrack_aide" : "sticker_aide"), Ui.FONT)
            .withStyle(st -> st.withColor(posable ? Ui.MUTED : Ui.AMBRE)));
         this.a.infobulle(l);
      }
   }

   private static int couleurFinition(int finition) {
      DecorCatalog.Finish[] f = DecorCatalog.Finish.values();
      if (finition < 0 || finition >= f.length) return Ui.MUTED;
      Integer c = f[finition].color.getColor();
      return c == null ? Ui.MUTED : c;
   }
}
