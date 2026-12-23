package fr.heralisz.camo.client.atelier;

import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import fr.heralisz.camo.Camo;
import fr.heralisz.camo.CamoData;
import fr.heralisz.camo.CollectionVue;
import fr.heralisz.camo.HeraliszCamo;
import fr.heralisz.camo.client.RefitSkinTab;
import fr.heralisz.camo.client.kit.HzButton;
import fr.heralisz.camo.client.kit.Ui;
import fr.heralisz.camo.item.CamoItem;
import fr.heralisz.camo.network.ApplyCamoPacket;
import fr.heralisz.camo.network.CamoNetwork;
import fr.heralisz.camo.network.CollectionCamoPacket;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;

/**
 * Onglet Camo : sous les onglets, le camo de l'arme et le choix « À vie » / « Inventaire », puis les camos du joueur en une
 * rangée de cartes (l'arme photographiée avec le camo) ; en bas, l'aperçu choisi à confirmer. L'arme entière reste visible entre
 * les deux : un clic lui met le camo (aperçu, chez le joueur seulement) ; « Appliquer » l'envoie au serveur, qui revérifie tout
 * (possession, délai après une mort, arme compatible, camo définitif).
 * <p>
 * 18/11 (moins de texte) : ni légende, ni mode d'emploi ; la pastille dit « à vie » ou « définitif ». La mise en garde du
 * bandeau (pose définitive, une arme à la fois) reste ; les détails sont dans les infobulles des cartes.
 * <p>
 * 23/12 : la grille de droite cachait la crosse et la moitié de l'arme, juste ce qu'on veut voir changer de couleur.
 */
final class OngletCamo implements AtelierArme.Partie {
   private enum Vue { VIE, INVENTAIRE }

   private static final int RANG_H = 28, CARTE_MIN = 62, CARTE_H = 58, ECART = 4, MARGE_BANDE = 4, BANDEAU_H = 40;

   private final AtelierArme a;
   private Vue vue = Vue.VIE;
   /** Première carte affichée (molette). */
   private int defil;
   @Nullable
   private Camo apercu;
   private boolean apercuVie;
   private int apercuSlot = -1;
   /** Copies de l'arme tenue avec chaque camo (cartes) ; refaites si l'arme change. */
   private final Map<Camo, ItemStack> rendus = new EnumMap<>(Camo.class);
   private String rendusArme = "";
   // état de l'arme et du joueur (construire)
   @Nullable
   private Camo courant;
   private boolean aMoi, definitif, autre;
   private List<Camo> vie = List.of();
   private List<Integer> objets = List.of();
   /** Nom de chaque carte affichée, sur deux lignes au plus. */
   private final Map<Camo, List<Component>> noms = new EnumMap<>(Camo.class);
   // géométrie : camo de l'arme, choix de la vue (vx = 0 : aucun), rangée de cartes, bandeau du bas
   private int gw, vx, bandeY, bandeH, listeX, listeW, carteW, visibles, total;
   private int bx, by, bw;

   OngletCamo(AtelierArme a) {
      this.a = a;
   }

   // ------------------------------------------------------------------ construction
   @Override
   public void construire() {
      LocalPlayer p = Minecraft.getInstance().player;
      ItemStack gun = AtelierArme.arme();
      IGun iGun = IGun.getIGunOrNull(gun);
      if (p == null || iGun == null) return;
      Font font = this.a.police();
      Inventory inv = p.getInventory();
      ResourceLocation gunId = iGun.getGunId(gun);
      this.courant = CamoData.get(gun);
      UUID owner = CamoData.owner(gun);
      this.aMoi = this.courant != null && p.getUUID().equals(owner);
      this.definitif = this.courant != null && owner == null;
      this.autre = this.courant != null && owner != null && !this.aMoi;
      List<Camo> v = new ArrayList<>();
      for (Camo c : CollectionVue.possedes()) {
         if (c.fits(gunId)) v.add(c);
      }
      this.vie = v;
      List<Integer> o = new ArrayList<>();
      for (int i = 0; i < inv.getContainerSize(); i++) {
         // skins à vie (Séraphin, Chaînes de l'Enfer) : seulement depuis la collection, jamais posés depuis l'objet
         if (inv.getItem(i).getItem() instanceof CamoItem ci && ci.camo().fits(gunId)
            && !fr.heraliz.tactique.avie.ObjetsAVie.estSkinAVie(ci.camo())) o.add(i);
      }
      this.objets = o;
      // l'aperçu choisi existe-t-il encore ?
      if (this.definitif) {
         this.apercu = null;
      } else if (this.apercu != null) {
         boolean ok = this.apercuVie ? this.vie.contains(this.apercu)
            : this.apercuSlot >= 0 && inv.getItem(this.apercuSlot).getItem() instanceof CamoItem ci && ci.camo() == this.apercu;
         if (!ok) this.apercu = null;
      }
      if (this.apercu == null) this.apercuSlot = -1;
      RefitSkinTab.preview = this.apercu;
      String cle = gunId + "|" + iGun.getGunDisplayId(gun);
      if (!cle.equals(this.rendusArme)) {
         this.rendus.clear();
         this.rendusArme = cle;
      }

      // le camo de l'arme, à gauche de la première rangée
      this.gw = 206;
      this.a.bloc(AtelierArme.MARGE, AtelierArme.HAUT, this.gw, RANG_H);
      if (this.aMoi) {
         Camo c = this.courant;
         String t = AtelierArme.tr("retirer");
         int w = (int) Math.ceil(Ui.spacedWidth(font, t.toUpperCase(Locale.ROOT), Ui.SMALL, 0.8f));
         this.a.ajouter(new HzButton(AtelierArme.MARGE + this.gw - 9 - w, AtelierArme.HAUT + 14, w, 11, Component.literal(t), Ui.DANGER, () -> this.retirer(c))
            .look(HzButton.Look.LINK).danger());
      }

      // les camos du joueur (rien à choisir sur un camo définitif)
      this.vx = 0;
      this.total = 0;
      if (!this.definitif) this.construireChoix(font, inv);

      // en bas : l'aperçu à confirmer
      if (this.apercu != null) this.construireBandeau();
   }

   private void construireChoix(Font font, Inventory inv) {
      // à droite de la première rangée : À vie | Inventaire
      this.vx = this.a.width - AtelierArme.MARGE - 4;
      for (Vue v : new Vue[]{Vue.INVENTAIRE, Vue.VIE}) {
         String label = AtelierArme.tr(v == Vue.VIE ? "vue.vie" : "vue.inventaire");
         String n = String.valueOf(v == Vue.VIE ? this.vie.size() : this.objets.size());
         int w = (int) Math.ceil(Ui.spacedWidth(font, label.toUpperCase(Locale.ROOT), Ui.SMALL, 0.8f)) + 5 + font.width(Ui.lit(n, Ui.SMALL)) + 18;
         this.vx -= w;
         this.a.ajouter(new Zone(this.vx, AtelierArme.HAUT + 4, w, RANG_H - 8, (g, z, mx, my, pt) -> this.dessinerSegment(g, z, v, label, n), () -> this.changerVue(v), null));
      }
      this.vx -= 4;
      // cartes, en une rangée
      this.total = this.vue == Vue.VIE ? this.vie.size() : this.objets.size();
      this.bandeY = AtelierArme.HAUT + RANG_H + ECART;
      this.bandeH = this.total == 0 ? RANG_H : CARTE_H + 2 * MARGE_BANDE;
      this.listeX = AtelierArme.MARGE + MARGE_BANDE;
      this.listeW = this.a.libre() - 2 * MARGE_BANDE;
      this.visibles = Math.max(1, (this.listeW + ECART) / (CARTE_MIN + ECART));
      this.carteW = (this.listeW - (this.visibles - 1) * ECART) / this.visibles;
      this.defil = Math.max(0, Math.min(this.defil, this.total - this.visibles));
      this.noms.clear();
      for (int k = this.defil; k < Math.min(this.total, this.defil + this.visibles); k++) {
         int x = this.listeX + (k - this.defil) * (this.carteW + ECART), y = this.bandeY + MARGE_BANDE, slot = this.vue == Vue.VIE ? -1 : this.objets.get(k);
         Camo c = slot < 0 ? this.vie.get(k) : inv.getItem(slot).getItem() instanceof CamoItem ci ? ci.camo() : null;
         if (c == null) continue;
         this.noms.put(c, Dessins.deuxLignes(font, Component.translatable(c.nameKey()).getString(), Ui.SMALL, this.carteW - 6));
         this.a.ajouter(new Zone(x, y, this.carteW, CARTE_H, (g, z, mx, my, pt) -> this.dessinerCarte(g, z, c, slot),
            slot < 0 ? () -> this.choisirVie(c) : () -> this.choisirObjet(slot, c), null));
      }
      this.a.bloc(AtelierArme.MARGE, AtelierArme.HAUT, this.a.libre(), this.bandeY + this.bandeH - AtelierArme.HAUT);
   }

   private void construireBandeau() {
      Camo c = this.apercu;
      if (c == null) return;
      this.bw = Math.min(400, this.a.libre());
      this.bx = (this.a.width - this.bw) / 2;
      this.by = this.a.height - AtelierArme.BAS - BANDEAU_H;
      this.a.bloc(this.bx, this.by, this.bw, BANDEAU_H);
      int aw = 76, nw = 62;
      HzButton appliquer = new HzButton(this.bx + this.bw - 12 - aw, this.by + 11, aw, 18, AtelierArme.trc("appliquer"), Ui.OR, this::appliquer)
         .look(HzButton.Look.PRIMARY);
      appliquer.active = this.apercuVie ? CollectionVue.rechargeRestanteMs(c) <= 0 && !(this.aMoi && this.courant == c) : this.apercuSlot >= 0;
      HzButton annuler = new HzButton(this.bx + this.bw - 12 - aw - 6 - nw, this.by + 11, nw, 18, AtelierArme.trc("annuler"), Ui.accent(), this::annuler);
      this.a.ajouter(annuler);
      this.a.ajouter(appliquer);
   }

   // ------------------------------------------------------------------ actions
   private void changerVue(Vue v) {
      if (v == this.vue) return;
      this.vue = v;
      this.defil = 0;
      this.a.reconstruire();
   }

   private void choisirVie(Camo c) {
      boolean meme = this.apercuVie && this.apercu == c;
      this.apercu = meme ? null : c;
      this.apercuVie = !meme;
      this.apercuSlot = -1;
      RefitSkinTab.preview = this.apercu;
      this.a.reconstruire();
   }

   private void choisirObjet(int slot, Camo c) {
      boolean meme = !this.apercuVie && this.apercu != null && this.apercuSlot == slot;
      this.apercu = meme ? null : c;
      this.apercuVie = false;
      this.apercuSlot = meme ? -1 : slot;
      RefitSkinTab.preview = this.apercu;
      this.a.reconstruire();
   }

   private void annuler() {
      this.apercu = null;
      this.apercuSlot = -1;
      RefitSkinTab.preview = null;
      this.a.reconstruire();
   }

   private void appliquer() {
      LocalPlayer p = Minecraft.getInstance().player;
      Camo c = this.apercu;
      if (p == null || c == null || this.definitif) return;
      if (this.apercuVie) {
         if (CollectionVue.rechargeRestanteMs(c) > 0) return;
         CamoNetwork.CHANNEL.sendToServer(new CollectionCamoPacket(CollectionCamoPacket.APPLIQUER, c.id));
      } else {
         if (this.apercuSlot < 0) return;
         CamoNetwork.CHANNEL.sendToServer(new ApplyCamoPacket(this.apercuSlot));
      }
      p.playSound(SoundEvents.SMITHING_TABLE_USE, 0.8F, 1.2F);
      this.annuler();
   }

   private void retirer(Camo c) {
      LocalPlayer p = Minecraft.getInstance().player;
      if (p == null) return;
      CamoNetwork.CHANNEL.sendToServer(new CollectionCamoPacket(CollectionCamoPacket.RETIRER, c.id));
      p.playSound(SoundEvents.BRUSH_GENERIC, 0.8F, 1.0F);
   }

   @Override
   public boolean molette(double mx, double my, double delta) {
      if (this.total <= this.visibles || my < this.bandeY || my >= this.bandeY + this.bandeH || mx < AtelierArme.MARGE || mx >= this.a.width - AtelierArme.MARGE) return false;
      int avant = this.defil;
      this.defil = Math.max(0, Math.min(this.total - this.visibles, this.defil - 3 * (int) Math.signum(delta)));
      if (this.defil != avant) this.a.reconstruire();
      return true;
   }

   @Override
   public String signature() {
      LocalPlayer p = Minecraft.getInstance().player;
      if (p == null) return "";
      ItemStack gun = AtelierArme.arme();
      StringBuilder sb = new StringBuilder();
      sb.append(CamoData.get(gun)).append('|').append(CamoData.owner(gun)).append('|').append(CamoData.token(gun)).append('|')
         .append(CollectionVue.version()).append('|').append(CollectionVue.enRecharge()).append('|');
      Inventory inv = p.getInventory();
      for (int i = 0; i < inv.getContainerSize(); i++) {
         ItemStack s = inv.getItem(i);
         if (s.getItem() instanceof CamoItem ci) sb.append(i).append(':').append(ci.camo().id).append('x').append(s.getCount()).append(';');
      }
      return sb.toString();
   }

   // ------------------------------------------------------------------ dessin
   @Override
   public void dessiner(GuiGraphics g, int mx, int my, float pt) {
      Font font = this.a.police();
      this.dessinerActuel(g, font);
      if (this.vx > 0) this.dessinerChoix(g, font);
      if (this.apercu != null) this.dessinerBandeau(g, font, this.apercu);
   }

   /** Le camo de l'arme : image, « à vie » ou « définitif », nom à la couleur de son niveau. */
   private void dessinerActuel(GuiGraphics g, Font font) {
      int x = AtelierArme.MARGE, y = AtelierArme.HAUT, tx = x + 32;
      Ui.glass(g, x, y, this.gw, RANG_H);
      Camo c = this.courant;
      Dessins.caseIcone(g, x + 3, y + 3, 22, c != null);
      String titre = AtelierArme.tr("sur_arme");
      Ui.spacedMilieu(g, font, titre, Ui.SMALL, tx, y + 8.5f, Ui.argb(Ui.MUTED, 255), 0.7f);
      if (c == null) {
         Ui.gauche(g, font, Ui.lit(AtelierArme.tr("aucun_camo"), Ui.FONT), Ui.FONT, tx, y + 19.5f, Ui.argb(Ui.TEXT, 255));
         return;
      }
      g.renderItem(new ItemStack(HeraliszCamo.CAMO_ITEMS.get(c).get()), x + 6, y + 6);
      int cx = tx + (int) Math.ceil(Ui.spacedWidth(font, titre.toUpperCase(Locale.ROOT), Ui.SMALL, 0.7f)) + 6;
      Ui.chip(g, font, AtelierArme.tr(this.definitif ? "definitif" : "a_vie"), cx, y + 3, this.definitif ? Ui.MUTED : Ui.OR);
      int fin = x + this.gw - 9 - (this.aMoi ? (int) Math.ceil(Ui.spacedWidth(font, AtelierArme.tr("retirer").toUpperCase(Locale.ROOT), Ui.SMALL, 0.8f)) + 8 : 0);
      String nom = Ui.ellipsis(font, Component.translatable(c.nameKey()).getString(), Ui.FONT, fin - tx);
      Ui.gauche(g, font, Ui.lit(nom, Ui.FONT), Ui.FONT, tx, y + 19.5f, Ui.argb(Ui.mix(couleurTier(c.tier), 0xFFFFFF, 0.2f), 255));
   }

   private void dessinerChoix(GuiGraphics g, Font font) {
      int droite = this.a.width - AtelierArme.MARGE;
      // camo à vie d'un autre joueur : il va partir (la seule phrase de l'onglet)
      if (this.autre) {
         int x = AtelierArme.MARGE + this.gw + ECART, w = this.vx - ECART - x;
         Component t = Ui.in(AtelierArme.trc("vie_autre"), Ui.SMALL);
         Ui.glass(g, x, AtelierArme.HAUT, w, RANG_H);
         Dessins.paragraphe(g, font, t, x + 8, AtelierArme.HAUT + (RANG_H - Dessins.hauteur(font, t, w - 16, 10)) / 2 + 1, w - 16, Ui.argb(Ui.AMBRE, 255), 10);
      }
      Ui.glass(g, this.vx, AtelierArme.HAUT, droite - this.vx, RANG_H);
      Ui.glass(g, AtelierArme.MARGE, this.bandeY, this.a.libre(), this.bandeH);
      if (this.total == 0) {
         String vide = Ui.ellipsis(font, AtelierArme.tr(this.vue == Vue.VIE ? "collection_vide" : "inventaire_vide"), Ui.FONT, this.listeW - 16);
         Ui.gauche(g, font, Ui.lit(vide, Ui.FONT), Ui.FONT, this.listeX + 8, this.bandeY + this.bandeH / 2f, Ui.argb(Ui.TEXT, 255));
      } else if (this.total > this.visibles) {
         int l = Math.max(16, this.listeW * this.visibles / this.total), y = this.bandeY + this.bandeH - 3;
         int x = this.listeX + (this.listeW - l) * this.defil / Math.max(1, this.total - this.visibles);
         g.fill(this.listeX, y, this.listeX + this.listeW, y + 2, Ui.argb(0xFFFFFF, 26));
         g.fill(x, y, x + l, y + 2, Ui.argb(Ui.accent(), 230));
      }
   }

   private void dessinerSegment(GuiGraphics g, Zone z, Vue v, String label, String n) {
      Font font = this.a.police();
      boolean actif = v == this.vue;
      int x = z.getX(), y = z.getY(), w = z.getWidth(), h = z.getHeight();
      if (actif) {
         Ui.soft(g, x, y, w, h, Ui.argb(0xFFFFFF, 22));
         g.fill(x + 9, y + h - 2, x + w - 9, y + h, Ui.argb(Ui.accent(), 255));
      } else if (z.survol()) {
         Ui.soft(g, x, y, w, h, Ui.argb(0xFFFFFF, 12));
      }
      Ui.spacedMilieu(g, font, label, Ui.SMALL, x + 9, y + h / 2f - 0.5f, Ui.argb(actif ? 0xFFFFFF : z.survol() ? Ui.TEXT : Ui.MUTED, 255), 0.8f);
      Ui.droite(g, font, Ui.lit(n, Ui.SMALL), Ui.SMALL, x + w - 9, y + h / 2f - 0.5f, Ui.argb(Ui.MUTED, 255));
   }

   private void dessinerCarte(GuiGraphics g, Zone z, Camo c, int slot) {
      Font font = this.a.police();
      int x = z.getX(), y = z.getY(), w = z.getWidth(), h = z.getHeight();
      boolean survol = z.survol();
      boolean choisie = this.apercu == c && (slot < 0 ? this.apercuVie : !this.apercuVie && this.apercuSlot == slot);
      boolean surArme = slot < 0 && this.aMoi && this.courant == c;
      long reste = slot < 0 ? CollectionVue.rechargeRestanteMs(c) : 0L;
      int tier = couleurTier(c.tier);
      Ui.soft(g, x, y, w, h, choisie ? Ui.argb(Ui.OR, 34) : Ui.argb(0xFFFFFF, survol ? 22 : 10));
      g.fillGradient(x + 1, y + 1, x + w - 1, y + h - 1, Ui.argb(tier, 0), Ui.argb(tier, 40));
      Ui.softOutline(g, x + 1, y + 1, w - 2, h - 2, choisie ? Ui.argb(Ui.OR, 255) : surArme ? Ui.argb(Ui.OK, 170) : Ui.argb(0xFFFFFF, survol ? 90 : 26));
      g.fill(x + 1, y + h - 2, x + w - 1, y + h, Ui.argb(tier, 255));
      // l'arme tenue, photographiée avec ce camo
      float echelle = 2f;
      g.pose().pushPose();
      g.pose().translate(x + w / 2f - 8 * echelle, y + 1, 0);
      g.pose().scale(echelle, echelle, 1);
      g.renderItem(this.rendu(c), 0, 0);
      g.pose().popPose();
      // nom entier, sur deux lignes s'il le faut, à la couleur de son niveau
      List<Component> nom = this.noms.getOrDefault(c, List.of());
      for (int i = 0; i < nom.size(); i++) {
         Ui.centre(g, font, nom.get(i), Ui.SMALL, x + w / 2f, y + 44.5f + (i - (nom.size() - 1) / 2f) * 9f, Ui.argb(Ui.mix(tier, 0xFFFFFF, 0.3f), 255));
      }
      // par-dessus l'arme : délai, sur l'arme, aperçu, nombre d'objets
      g.pose().pushPose();
      g.pose().translate(0, 0, 300);
      if (reste > 0) {
         g.fill(x + 1, y + 1, x + w - 1, y + 35, Ui.argb(0x0D0F14, 185));
         Component m = Ui.lit(AtelierArme.tr("minutes", minutes(reste)), Ui.BOLD);
         int mx0 = x + (w - font.width(m) - 13) / 2;
         Pictogrammes.dessiner(g, Pictogrammes.HORLOGE, mx0 - 1, y + 11.5f, 12, Ui.argb(Ui.DANGER, 255));
         Ui.gauche(g, font, m, Ui.BOLD, mx0 + 13, y + 17.5f, Ui.argb(Ui.DANGER, 255));
      }
      if (surArme) {
         // celui de l'arme : une coche (l'aperçu, lui, a son bord doré et son bandeau en bas)
         Formes.disque(Formes.tampon(g), g.pose().last().pose(), x + w - 10, y + 10, 6f, Ui.argb(0x14301F, 235), Formes.pixel());
         g.flush();
         Pictogrammes.dessiner(g, Pictogrammes.COCHE, x + w - 15, y + 5, 10, Ui.argb(Ui.OK, 255));
      }
      if (slot >= 0) {
         LocalPlayer p = Minecraft.getInstance().player;
         int n = p == null ? 1 : p.getInventory().getItem(slot).getCount();
         if (n > 1) Ui.gauche(g, font, Ui.lit("×" + n, Ui.BOLD), Ui.BOLD, x + 4, y + 8, Ui.argb(Ui.TEXT, 255));
      }
      g.pose().popPose();
      if (survol) {
         List<Component> l = new ArrayList<>();
         l.add(Ui.lit(Component.translatable(c.nameKey()).getString(), Ui.BOLD).withStyle(st -> st.withColor(tier)));
         l.add(Ui.in(Component.translatable(c.tier.key()), Ui.FONT).withStyle(st -> st.withColor(tier)));
         l.add(Ui.in(AtelierArme.trc(slot < 0 ? "info_vie" : "info_objet"), Ui.FONT).withStyle(st -> st.withColor(slot < 0 ? Ui.OR : Ui.MUTED)));
         if (surArme) l.add(Ui.in(AtelierArme.trc("deja"), Ui.FONT).withStyle(st -> st.withColor(Ui.OK)));
         if (reste > 0) l.add(Ui.in(AtelierArme.trc("attente", minutes(reste)), Ui.FONT).withStyle(st -> st.withColor(Ui.DANGER)));
         this.a.infobulle(l);
      }
   }

   private void dessinerBandeau(GuiGraphics g, Font font, Camo c) {
      Ui.glass(g, this.bx, this.by, this.bw, BANDEAU_H);
      int x = this.bx + 12;
      if (this.apercuVie) Dessins.infini(g, font, x, this.by + 14, Ui.argb(Ui.OR, 255));
      else Pictogrammes.dessiner(g, Pictogrammes.CADENAS, x, this.by + 13, 14, Ui.argb(Ui.AMBRE, 255));
      int tx = x + 22;
      int textW = this.bw - 12 - 76 - 6 - 62 - 10 - (tx - this.bx);
      String nom = Ui.ellipsis(font, Component.translatable(c.nameKey()).getString(), Ui.BOLD, textW);
      Ui.gauche(g, font, Ui.lit(nom, Ui.BOLD), Ui.BOLD, tx, this.by + 13.5f, Ui.argb(Ui.mix(couleurTier(c.tier), 0xFFFFFF, 0.25f), 255));
      long reste = this.apercuVie ? CollectionVue.rechargeRestanteMs(c) : 0L;
      Component sous;
      int couleur = Ui.MUTED;
      if (this.apercuVie && this.aMoi && this.courant == c) {
         sous = AtelierArme.trc("deja");
         couleur = Ui.OK;
      } else if (reste > 0) {
         sous = AtelierArme.trc("attente", minutes(reste));
         couleur = Ui.DANGER;
      } else {
         sous = AtelierArme.trc(this.apercuVie ? "apercu_vie" : "apercu_objet");
      }
      Dessins.paragraphe(g, font, Ui.in(sous, Ui.SMALL), tx, this.by + 21, textW, Ui.argb(couleur, 255), 9);
   }

   // ------------------------------------------------------------------ outils
   /** L'arme tenue avec ce camo (copie, pour la photo de la carte). */
   private ItemStack rendu(Camo c) {
      return this.rendus.computeIfAbsent(c, k -> {
         ItemStack copie = AtelierArme.arme().copy();
         CompoundTag tag = copie.getTag();
         if (tag != null) {
            for (AttachmentType t : AttachmentType.values()) tag.remove("Attachment" + t.name());
         }
         CamoData.set(copie, k);
         return copie;
      });
   }

   static int couleurTier(Camo.Tier t) {
      return switch (t) {
         case COMMON -> 0x9AA0A6;
         case UNCOMMON -> 0x5FD08A;
         case RARE -> 0x5B9BFF;
         case EPIC -> 0xB57BFF;
         case LEGENDARY -> 0xF0A43A;
         case MYTHIC -> 0xFF3333; // affiché « Unique » : le rouge de son badge (14/11)
      };
   }

   private static long minutes(long ms) {
      return Math.max(1L, (ms + 59_999L) / 60_000L);
   }
}
