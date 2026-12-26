package fr.heralisz.camo.client.atelier;

import com.mojang.blaze3d.systems.RenderSystem;
import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.item.IAttachment;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.client.animation.screen.RefitTransform;
import com.tacz.guns.client.gui.GunRefitScreen;
import com.tacz.guns.client.resource.GunDisplayInstance;
import com.tacz.guns.client.resource.index.ClientAttachmentIndex;
import com.tacz.guns.client.resource.pojo.display.LaserConfig;
import com.tacz.guns.client.sound.SoundPlayManager;
import com.tacz.guns.network.NetworkHandler;
import com.tacz.guns.network.message.ClientMessageRefitGun;
import com.tacz.guns.network.message.ClientMessageUnloadAttachment;
import com.tacz.guns.sound.SoundManager;
import fr.heralisz.camo.client.kit.HzButton;
import fr.heralisz.camo.client.kit.Ui;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Onglet Accessoires : sous les onglets, une case par emplacement de l'arme, dans l'ordre où on les voit sur elle (bouche à
 * gauche, crosse à droite) ; sous les cases, les accessoires de l'emplacement choisi (effets en pastilles) et les boutons ; en
 * bas, les caractéristiques de l'arme et ce que changerait l'accessoire choisi. Clic : choisir (aperçu des caractéristiques) ;
 * double-clic ou bouton : poser. Pose et retrait par les paquets de TaCZ (le serveur revérifie, rend l'ancien accessoire à
 * l'inventaire).
 * <p>
 * 23/12 (retour du propriétaire : le panneau de gauche cachait le canon) : plus rien sur les côtés, l'arme est entière entre
 * les bandes du haut et les deux blocs du bas (son chargeur descend entre eux).
 */
final class OngletAccessoires implements AtelierArme.Partie {
   /** Ordre des emplacements : celui de l'arme à l'écran, de la bouche à la crosse. */
   private static final AttachmentType[] ORDRE = {AttachmentType.MUZZLE, AttachmentType.LASER, AttachmentType.GRIP, AttachmentType.SCOPE,
      AttachmentType.EXTENDED_MAG, AttachmentType.STOCK};
   /** Couleurs proposées pour un laser : rouge, orange, jaune, vert, cyan, bleu, violet, blanc. */
   private static final int[] LASERS = {0xFF2D2D, 0xFF8A1F, 0xFFE53B, 0x3BFF5C, 0x2EE6FF, 0x3B6BFF, 0xB04DFF, 0xFFFFFF};
   /** Case d'un emplacement, bande des accessoires (cartes, marge, colonne des boutons), écarts. */
   private static final int CASE_H = 28, CASE_MAX = 149, CARTE_H = 34, CARTE_MIN = 122, CARTE_MAX = 200, MARGE_BANDE = 4, BOUTONS_W = 84, ECART = 4;

   private final AtelierArme a;
   /** Accessoire choisi : son emplacement d'inventaire (-1 : aucun) et une copie pour vérifier que c'est toujours lui. */
   private int slotChoisi = -1;
   private ItemStack choisi = ItemStack.EMPTY;
   /** Première carte affichée (molette). */
   private int defil;
   @Nullable
   private Component erreur;
   private long erreurFin;
   private final Map<AttachmentType, List<Integer>> candidats = new EnumMap<>(AttachmentType.class);
   private List<AttachmentType> types = List.of();
   private AttachmentType courant = AttachmentType.NONE;
   // géométrie (construire) : bande des accessoires (bw = 0 : aucun emplacement choisi), liste des cartes, couleurs du laser
   private int bx, by, bw, bh, listeX, listeW, carteW, cartes, visibles, casesX, casesW;
   @Nullable
   private LaserConfig laser;
   private int laserX, laserY, laserW;
   private List<Stats.Ligne> stats = List.of();
   /** Noms déjà mis en lignes, par nom et largeur (vidé à chaque construction). */
   private final Map<String, List<Component>> lignes = new HashMap<>();

   OngletAccessoires(AtelierArme a) {
      this.a = a;
   }

   // ------------------------------------------------------------------ construction
   @Override
   public void construire() {
      LocalPlayer p = Minecraft.getInstance().player;
      ItemStack gun = AtelierArme.arme();
      IGun iGun = IGun.getIGunOrNull(gun);
      if (p == null || iGun == null) return;
      this.lignes.clear();
      Inventory inv = p.getInventory();
      List<AttachmentType> t = new ArrayList<>();
      for (AttachmentType type : ORDRE) {
         if (iGun.allowAttachmentType(gun, type)) t.add(type);
      }
      this.types = t;
      this.candidats.clear();
      for (AttachmentType type : this.types) this.candidats.put(type, new ArrayList<>());
      for (int i = 0; i < inv.getContainerSize(); i++) {
         ItemStack s = inv.getItem(i);
         IAttachment ia = IAttachment.getIAttachmentOrNull(s);
         if (ia == null) continue;
         List<Integer> l = this.candidats.get(ia.getType(s));
         if (l != null && iGun.allowAttachment(gun, s)) l.add(i);
      }
      AttachmentType vue = RefitTransform.getCurrentTransformType();
      this.courant = this.types.contains(vue) ? vue : AttachmentType.NONE;
      if (this.slotChoisi >= 0) {
         List<Integer> l = this.candidats.get(this.courant);
         if (l == null || !l.contains(this.slotChoisi) || !ItemStack.isSameItemSameTags(inv.getItem(this.slotChoisi), this.choisi)) {
            this.slotChoisi = -1;
            this.choisi = ItemStack.EMPTY;
         }
      }

      ItemStack avec = this.slotChoisi >= 0 ? inv.getItem(this.slotChoisi) : ItemStack.EMPTY;
      this.stats = Stats.calculer(gun, avec.isEmpty() ? null : avec);

      // emplacements : une case chacun, sur toute la largeur
      int n = this.types.size(), libre = this.a.libre();
      int caseW = n == 0 ? 0 : Math.min(CASE_MAX, (libre - (n - 1) * ECART) / n);
      this.casesW = n == 0 ? 0 : n * caseW + (n - 1) * ECART;
      this.casesX = (this.a.width - this.casesW) / 2;
      for (int i = 0; i < n; i++) {
         AttachmentType type = this.types.get(i);
         this.a.ajouter(new Zone(this.casesX + i * (caseW + ECART), AtelierArme.HAUT, caseW, CASE_H, (g, z, mx, my, pt) -> this.dessinerEmplacement(g, z, type),
            () -> this.choisirType(type), null));
      }

      // accessoires de l'emplacement choisi, dessous
      this.bw = 0;
      this.by = AtelierArme.HAUT + (n == 0 ? 0 : CASE_H + ECART);
      this.laser = laser(gun, iGun, this.courant);
      if (this.courant != AttachmentType.NONE) this.construireBande(gun, iGun, inv);
      // couleur du laser (celui de l'accessoire posé, ou de l'arme elle-même si aucun emplacement n'est choisi)
      if (this.laser != null) {
         String titre = this.titreLaser();
         this.laserW = 10 + (int) Math.ceil(Ui.spacedWidth(this.a.police(), titre.toUpperCase(Locale.ROOT), Ui.SMALL, 0.8f)) + 8 + LASERS.length * 18 - 4 + 5;
         this.laserX = AtelierArme.MARGE;
         this.laserY = this.by + (this.bw > 0 ? this.bh + ECART : 0);
         this.a.bloc(this.laserX, this.laserY, this.laserW, 22);
         this.ajouterLasers(this.laserX + this.laserW - 5 - (LASERS.length * 18 - 4), this.laserY + 4);
      }
   }

   private String titreLaser() {
      return AtelierArme.tr(this.courant == AttachmentType.NONE ? "laser_arme" : "laser");
   }

   private void construireBande(ItemStack gun, IGun iGun, Inventory inv) {
      this.bx = AtelierArme.MARGE;
      this.bw = this.a.libre();
      this.bh = CARTE_H + 2 * MARGE_BANDE;
      AttachmentType type = this.courant;
      ItemStack pose = iGun.getAttachment(gun, type);
      boolean verrou = iGun.hasAttachmentLock(gun);
      List<Integer> toutes = new ArrayList<>();
      if (!pose.isEmpty()) toutes.add(-1);
      toutes.addAll(this.candidats.getOrDefault(type, List.of()));
      this.listeX = this.bx + MARGE_BANDE;
      this.listeW = this.bw - 2 * MARGE_BANDE - BOUTONS_W - 6;
      // peu d'accessoires : cartes plus larges, tous leurs effets se lisent
      this.cartes = toutes.size();
      this.visibles = Math.max(1, (this.listeW + ECART) / (CARTE_MIN + ECART));
      int n = Math.max(1, Math.min(this.visibles, this.cartes));
      this.carteW = Math.min(CARTE_MAX, (this.listeW - (n - 1) * ECART) / n);
      this.defil = Math.max(0, Math.min(this.defil, this.cartes - this.visibles));
      int x = this.listeX, y = this.by + MARGE_BANDE;
      for (int k = this.defil; k < Math.min(this.cartes, this.defil + this.visibles); k++) {
         int slot = toutes.get(k);
         if (slot < 0) {
            this.a.ajouter(new Zone(x, y, this.carteW, CARTE_H, (g, z, mx, my, pt) -> this.dessinerCarte(g, z, pose, true, false), null, null));
         } else {
            this.a.ajouter(new Zone(x, y, this.carteW, CARTE_H, (g, z, mx, my, pt) -> this.dessinerCarte(g, z, inv.getItem(slot), false, slot == this.slotChoisi),
               () -> this.choisir(slot, inv), () -> this.poser(slot)));
         }
         x += this.carteW + ECART;
      }
      // boutons au bout de la bande : poser l'accessoire choisi, retirer celui qui est posé
      int tx = this.bx + this.bw - MARGE_BANDE - BOUTONS_W;
      boolean deux = !pose.isEmpty();
      HzButton poser = new HzButton(tx, deux ? y : y + (CARTE_H - 18) / 2, BOUTONS_W, deux ? 16 : 18, AtelierArme.trc("poser"), Ui.OR, () -> this.poser(this.slotChoisi))
         .look(HzButton.Look.PRIMARY);
      poser.active = this.slotChoisi >= 0 && !verrou;
      this.a.ajouter(poser);
      if (deux) {
         HzButton retirer = new HzButton(tx, y + CARTE_H - 16, BOUTONS_W, 16, AtelierArme.trc("retirer"), Ui.accent(), this::retirer).danger();
         retirer.active = !verrou;
         this.a.ajouter(retirer);
      }
      this.a.bloc(this.bx, this.by, this.bw, this.bh);
   }

   private void ajouterLasers(int x, int y) {
      AttachmentType type = this.courant;
      for (int i = 0; i < LASERS.length; i++) {
         int rgb = LASERS[i];
         this.a.ajouter(new Zone(x + i * 18, y, 14, 14, (g, z, mx, my, pt) -> {
            LaserConfig cfg = this.laser;
            boolean actuel = cfg != null && (couleurLaser(AtelierArme.arme(), type, cfg) & 0xFFFFFF) == rgb;
            Ui.soft(g, z.getX(), z.getY(), 14, 14, Ui.argb(rgb, 255));
            if (actuel) Ui.softOutline(g, z.getX() - 1, z.getY() - 1, 16, 16, Ui.argb(0xFFFFFF, 230));
            else if (z.survol()) Ui.softOutline(g, z.getX(), z.getY(), 14, 14, Ui.argb(0xFFFFFF, 120));
         }, () -> ecrireLaser(AtelierArme.arme(), type, rgb), null));
      }
   }

   // ------------------------------------------------------------------ actions
   private void choisirType(AttachmentType type) {
      AttachmentType cible = RefitTransform.getCurrentTransformType() == type ? AttachmentType.NONE : type;
      // refusé pendant un mouvement de caméra (un quart de seconde) : il suffit de recliquer
      if (RefitTransform.changeRefitScreenView(cible)) {
         this.slotChoisi = -1;
         this.choisi = ItemStack.EMPTY;
         this.defil = 0;
         this.erreur = null;
         this.a.reconstruire();
      }
   }

   private void choisir(int slot, Inventory inv) {
      if (this.slotChoisi == slot) {
         this.slotChoisi = -1;
         this.choisi = ItemStack.EMPTY;
      } else {
         this.slotChoisi = slot;
         this.choisi = inv.getItem(slot).copy();
      }
      this.a.reconstruire();
   }

   private void poser(int slot) {
      LocalPlayer p = Minecraft.getInstance().player;
      ItemStack gun = AtelierArme.arme();
      IGun iGun = IGun.getIGunOrNull(gun);
      if (p == null || iGun == null || slot < 0 || iGun.hasAttachmentLock(gun) || this.courant == AttachmentType.NONE) return;
      Inventory inv = p.getInventory();
      ItemStack s = inv.getItem(slot);
      if (IAttachment.getIAttachmentOrNull(s) == null || !iGun.allowAttachment(gun, s)) return;
      SoundPlayManager.playerRefitSound(s, p, SoundManager.INSTALL_SOUND);
      NetworkHandler.CHANNEL.sendToServer(new ClientMessageRefitGun(slot, inv.selected, this.courant));
      this.slotChoisi = -1;
      this.choisi = ItemStack.EMPTY;
   }

   private void retirer() {
      LocalPlayer p = Minecraft.getInstance().player;
      ItemStack gun = AtelierArme.arme();
      IGun iGun = IGun.getIGunOrNull(gun);
      if (p == null || iGun == null || this.courant == AttachmentType.NONE) return;
      ItemStack pose = iGun.getAttachment(gun, this.courant);
      if (pose.isEmpty()) return;
      Inventory inv = p.getInventory();
      if (inv.getFreeSlot() == -1) {
         this.erreur = AtelierArme.trc("inventaire_plein");
         this.erreurFin = Util.getMillis() + 4000L;
         return;
      }
      SoundPlayManager.playerRefitSound(pose, p, SoundManager.UNINSTALL_SOUND);
      NetworkHandler.CHANNEL.sendToServer(new ClientMessageUnloadAttachment(inv.selected, this.courant));
   }

   @Override
   public boolean molette(double mx, double my, double delta) {
      if (this.bw == 0 || mx < this.bx || mx >= this.bx + this.bw || my < this.by || my >= this.by + this.bh) return false;
      int avant = this.defil;
      this.defil = Math.max(0, Math.min(Math.max(0, this.cartes - this.visibles), this.defil - (int) Math.signum(delta)));
      if (this.defil != avant) this.a.reconstruire();
      return true;
   }

   /** Une erreur est affichée (elle s'efface seule après 4 s). */
   private boolean erreurVisible() {
      return this.erreur != null && Util.getMillis() < this.erreurFin;
   }

   @Override
   public String signature() {
      LocalPlayer p = Minecraft.getInstance().player;
      if (p == null) return "";
      StringBuilder sb = new StringBuilder();
      Inventory inv = p.getInventory();
      for (int i = 0; i < inv.getContainerSize(); i++) {
         ItemStack s = inv.getItem(i);
         IAttachment ia = IAttachment.getIAttachmentOrNull(s);
         if (ia != null) sb.append(i).append(':').append(ia.getAttachmentId(s)).append(';');
      }
      return sb.toString();
   }

   // ------------------------------------------------------------------ dessin
   @Override
   public void dessiner(GuiGraphics g, int mx, int my, float pt) {
      Font font = this.a.police();
      if (this.types.isEmpty()) {
         String t = AtelierArme.tr("aucun_emplacement");
         int w = this.a.police().width(Ui.lit(t, Ui.FONT)) + 24;
         Ui.glass(g, (this.a.width - w) / 2, AtelierArme.HAUT, w, 22);
         Ui.centre(g, font, Ui.lit(t, Ui.FONT), Ui.FONT, this.a.width / 2f, AtelierArme.HAUT + 11, Ui.argb(Ui.TEXT, 255));
      }
      if (this.bw > 0) this.dessinerBande(g, font);
      if (this.laser != null) {
         Ui.glass(g, this.laserX, this.laserY, this.laserW, 22);
         Ui.spacedMilieu(g, font, this.titreLaser(), Ui.SMALL, this.laserX + 10, this.laserY + 11, Ui.argb(Ui.MUTED, 255), 0.8f);
      }
      // en bas : la puissance à gauche, la tenue en main à droite
      int w = Math.min(244, (this.a.libre() - 112) / 2), y = this.a.height - AtelierArme.BAS - Stats.HAUTEUR;
      Stats.dessiner(g, font, this.stats, Stats.PUISSANCE, AtelierArme.MARGE, y, w);
      if (!this.stats.isEmpty()) Stats.dessiner(g, font, this.stats, Stats.TENUE, this.a.width - AtelierArme.MARGE - w, y, w);
   }

   private void dessinerBande(GuiGraphics g, Font font) {
      Ui.glass(g, this.bx, this.by, this.bw, this.bh);
      float cy = this.by + this.bh / 2f;
      if (this.cartes == 0) {
         silhouette(g, AtelierArme.arme(), this.courant, this.listeX + 8, (int) cy - 8, 16, 0.7f);
         String t = Ui.ellipsis(font, AtelierArme.tr("aucun_candidat"), Ui.FONT, this.listeW - 36);
         Ui.gauche(g, font, Ui.lit(t, Ui.FONT), Ui.FONT, this.listeX + 32, cy, Ui.argb(Ui.TEXT, 255));
      } else if (this.cartes > this.visibles) {
         // plus de cartes que de place : petite barre de défilement sous elles
         int l = Math.max(16, this.listeW * this.visibles / this.cartes), y = this.by + this.bh - 3;
         int x = this.listeX + (this.listeW - l) * this.defil / Math.max(1, this.cartes - this.visibles);
         g.fill(this.listeX, y, this.listeX + this.listeW, y + 2, Ui.argb(0xFFFFFF, 26));
         g.fill(x, y, x + l, y + 2, Ui.argb(Ui.accent(), 230));
      }
      if (this.erreurVisible()) {
         // sous les boutons, le temps de la lire
         String t = this.erreur.getString();
         int w = font.width(Ui.lit(t, Ui.FONT)) + 16, x = this.bx + this.bw - w, y = this.by + this.bh + ECART;
         Ui.glass(g, x, y, w, 18);
         Ui.gauche(g, font, Ui.lit(t, Ui.FONT), Ui.FONT, x + 8, y + 9, Ui.argb(Ui.DANGER, 255));
      }
   }

   /** Silhouette d'un emplacement vide (image de TaCZ). */
   private static void silhouette(GuiGraphics g, ItemStack gun, AttachmentType type, int x, int y, int t, float alpha) {
      int u = GunRefitScreen.getSlotTextureXOffset(gun, type);
      if (u < 0) return;
      RenderSystem.enableBlend();
      RenderSystem.setShaderColor(1.0F, 1.0F, 1.0F, alpha);
      g.blit(GunRefitScreen.ICONS_TEXTURE, x, y, t, t, (float) u, 0.0F, 32, 32, GunRefitScreen.getSlotsTextureWidth(), 32);
      RenderSystem.setShaderColor(1.0F, 1.0F, 1.0F, 1.0F);
   }

   /** Un nom entier : sur une ligne en 11 s'il tient, sinon sur deux en 9 (coupé en tout dernier recours). */
   private List<Component> nom(Font font, String s, int large) {
      return this.lignes.computeIfAbsent(large + "|" + s, k -> font.width(Ui.lit(s, Ui.FONT)) <= large ? List.of(Ui.lit(s, Ui.FONT)) : Dessins.deuxLignes(font, s, Ui.SMALL, large));
   }

   /** Un emplacement : son image (ou l'accessoire posé), son nom, et combien d'accessoires de l'inventaire y vont. */
   private void dessinerEmplacement(GuiGraphics g, Zone z, AttachmentType type) {
      Font font = this.a.police();
      ItemStack gun = AtelierArme.arme();
      IGun iGun = IGun.getIGunOrNull(gun);
      if (iGun == null) return;
      int accent = Ui.accent(), x = z.getX(), y = z.getY(), w = z.getWidth(), h = z.getHeight();
      boolean actif = this.courant == type;
      Ui.glass(g, x, y, w, h);
      if (actif) {
         Ui.soft(g, x, y, w, h, Ui.argb(accent, 46));
         Ui.softOutline(g, x, y, w, h, Ui.argb(accent, 255));
      } else if (z.survol()) {
         Ui.soft(g, x, y, w, h, Ui.argb(0xFFFFFF, 18));
      }
      ItemStack pose = iGun.getAttachment(gun, type);
      Dessins.caseIcone(g, x + 3, y + 3, 22, actif || z.survol());
      if (!pose.isEmpty()) g.renderItem(pose, x + 6, y + 6);
      else silhouette(g, gun, type, x + 6, y + 6, 16, 0.6f);
      int tx = x + 31, droite = x + w - 7;
      int compte = this.candidats.getOrDefault(type, List.of()).size();
      if (compte > 0) {
         Component c = Ui.lit("+" + compte, Ui.BOLD);
         Ui.droite(g, font, c, Ui.BOLD, droite, y + h / 2f, Ui.argb(Ui.OK, 255));
         droite -= font.width(c) + 4;
      }
      int couleur = Ui.argb(pose.isEmpty() ? Ui.MUTED : AtelierArme.couleurNom(pose), 255);
      List<Component> nom = this.nom(font, pose.isEmpty() ? AtelierArme.tr("vide") : TableArmurier.brut(pose.getHoverName().getString()), droite - tx);
      if (nom.size() == 1) {
         String titre = Dessins.couperEspace(font, AtelierArme.tr("type." + type.name().toLowerCase(Locale.ROOT)), Ui.SMALL, 0.7f, droite - tx);
         Ui.spacedMilieu(g, font, titre, Ui.SMALL, tx, y + 8.5f, Ui.argb(Ui.MUTED, 255), 0.7f);
         Ui.gauche(g, font, nom.get(0), nom.get(0).getStyle().getFont(), tx, y + 19.5f, couleur);
      } else {
         // nom trop long pour une ligne : deux lignes à la place du type (l'image de l'accessoire le dit déjà)
         Ui.gauche(g, font, nom.get(0), Ui.SMALL, tx, y + 9f, couleur);
         Ui.gauche(g, font, nom.get(1), Ui.SMALL, tx, y + 19f, couleur);
      }
      if (z.survol() && !pose.isEmpty()) this.a.infobulle(this.infobulleDe(pose));
   }

   /** Un accessoire : image, nom à la couleur de sa rareté, effets en pastilles (« Posé » d'abord pour celui de l'arme). */
   private void dessinerCarte(GuiGraphics g, Zone z, ItemStack s, boolean pose, boolean choisie) {
      if (s.isEmpty()) return;
      Font font = this.a.police();
      int x = z.getX(), y = z.getY(), w = z.getWidth(), h = z.getHeight();
      boolean survol = z.survol();
      Ui.soft(g, x, y, w, h, choisie ? Ui.argb(Ui.OR, 34) : Ui.argb(0xFFFFFF, survol ? 22 : 10));
      Ui.softOutline(g, x + 1, y + 1, w - 2, h - 2, choisie ? Ui.argb(Ui.OR, 255) : pose ? Ui.argb(Ui.OK, 150) : Ui.argb(0xFFFFFF, survol ? 90 : 28));
      Dessins.caseIcone(g, x + 4, y + 4, 26, choisie || survol);
      g.pose().pushPose();
      g.pose().translate(x + 6, y + 6, 0);
      g.pose().scale(1.375f, 1.375f, 1);
      g.renderItem(s, 0, 0);
      g.pose().popPose();
      int tx = x + 35, droite = x + w - 5;
      List<Component> nom = this.nom(font, TableArmurier.brut(s.getHoverName().getString()), droite - tx);
      int couleur = Ui.argb(AtelierArme.couleurNom(s), 255);
      boolean deux = nom.size() > 1;
      Ui.gauche(g, font, nom.get(0), nom.get(0).getStyle().getFont(), tx, y + (deux ? 7.5f : 10.5f), couleur);
      if (deux) Ui.gauche(g, font, nom.get(1), Ui.SMALL, tx, y + 16f, couleur);
      // effets : autant de pastilles que la place le permet, le reste dans l'infobulle
      List<Effets.Effet> liste = new ArrayList<>();
      if (pose) liste.add(new Effets.Effet(AtelierArme.tr("pose"), Ui.OK));
      liste.addAll(Effets.sur(AtelierArme.arme(), s));
      int cx = tx, cy = y + h - (deux ? 13 : 15);
      for (int i = 0; i < liste.size(); i++) {
         Effets.Effet e = liste.get(i);
         int reste = liste.size() - i - 1;
         int place = droite - cx - (reste > 0 ? Dessins.largeurChip(font, "+" + reste) + 3 : 0);
         String t = e.texte();
         if (Dessins.largeurChip(font, t) > place && i == 0) t = Dessins.couperEspace(font, t, Ui.SMALL, 0.6f, place - 10);
         int cw = Dessins.largeurChip(font, t);
         if (cw > place) {
            Ui.chip(g, font, "+" + (liste.size() - i), cx, cy, Ui.MUTED);
            break;
         }
         Ui.chip(g, font, t, cx, cy, e.couleur());
         cx += cw + 3;
      }
      if (survol) this.a.infobulle(this.infobulleDe(s));
   }

   private List<Component> infobulleDe(ItemStack s) {
      List<Component> l = new ArrayList<>();
      l.add(Ui.lit(TableArmurier.brut(s.getHoverName().getString()), Ui.BOLD).withStyle(st -> st.withColor(AtelierArme.couleurNom(s))));
      for (Effets.Effet e : Effets.sur(AtelierArme.arme(), s)) {
         l.add(Ui.lit(e.texte(), Ui.FONT).withStyle(st -> st.withColor(e.couleur())));
      }
      return l;
   }

   // ------------------------------------------------------------------ couleur du laser
   /** Réglage du laser modifiable : celui de l'arme (aucun emplacement choisi) ou celui de l'accessoire posé. */
   @Nullable
   private static LaserConfig laser(ItemStack gun, IGun iGun, AttachmentType type) {
      if (type == AttachmentType.NONE) {
         return TimelessAPI.getGunDisplay(gun).map(GunDisplayInstance::getLaserConfig).filter(LaserConfig::canEdit).orElse(null);
      }
      ItemStack att = iGun.getAttachment(gun, type);
      IAttachment ia = IAttachment.getIAttachmentOrNull(att);
      if (ia == null) return null;
      return TimelessAPI.getClientAttachmentIndex(ia.getAttachmentId(att)).map(ClientAttachmentIndex::getLaserConfig)
         .filter(LaserConfig::canEdit).orElse(null);
   }

   private static int couleurLaser(ItemStack gun, AttachmentType type, LaserConfig cfg) {
      IGun iGun = IGun.getIGunOrNull(gun);
      if (iGun == null) return cfg.getDefaultColor();
      if (type == AttachmentType.NONE) return iGun.hasCustomLaserColor(gun) ? iGun.getLaserColor(gun) : cfg.getDefaultColor();
      ItemStack att = iGun.getAttachment(gun, type);
      IAttachment ia = IAttachment.getIAttachmentOrNull(att);
      return ia != null && ia.hasCustomLaserColor(att) ? ia.getLaserColor(att) : cfg.getDefaultColor();
   }

   /**
    * Nouvelle couleur, sur l'arme tenue (chez le joueur) : TaCZ l'envoie au serveur à la fermeture de l'écran
    * (ClientMessageLaserColor). L'accessoire rendu par getAttachment est une copie : il est réécrit dans l'arme.
    */
   private static void ecrireLaser(ItemStack gun, AttachmentType type, int rgb) {
      IGun iGun = IGun.getIGunOrNull(gun);
      if (iGun == null) return;
      if (type == AttachmentType.NONE) {
         iGun.setLaserColor(gun, rgb);
         return;
      }
      ItemStack att = iGun.getAttachment(gun, type);
      IAttachment ia = IAttachment.getIAttachmentOrNull(att);
      if (ia == null) return;
      ia.setLaserColor(att, rgb);
      CompoundTag tag = new CompoundTag();
      att.save(tag);
      gun.getOrCreateTag().put("Attachment" + type.name(), tag);
   }
}
