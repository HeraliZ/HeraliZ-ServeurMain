package fr.heralisz.camo.client.atelier;

import com.mojang.logging.LogUtils;
import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.client.gameplay.IClientPlayerGunOperator;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.api.item.gun.FireMode;
import com.tacz.guns.client.animation.screen.RefitTransform;
import com.tacz.guns.client.gui.GunRefitScreen;
import com.tacz.guns.client.resource.index.ClientAmmoIndex;
import com.tacz.guns.resource.index.CommonGunIndex;
import com.tacz.guns.resource.pojo.data.gun.GunData;
import fr.heralisz.camo.client.RefitSkinTab;
import fr.heralisz.camo.client.kit.Echelle;
import fr.heralisz.camo.client.kit.SonsUi;
import fr.heralisz.camo.client.kit.Ui;
import fr.heralisz.camo.decor.client.RefitDecorTab;
import fr.heralisz.camo.knife.KnifeSkins;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.CaseVerre;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.Renderable;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import org.slf4j.Logger;

import javax.annotation.Nullable;
import java.util.List;
import java.util.Locale;

/**
 * L'Atelier d'arme : remplace l'écran de modification de TaCZ (sa touche, arme en main) par un écran au style des écrans
 * de clan, en trois onglets : Accessoires (emplacements de l'arme, accessoires de l'inventaire, caractéristiques avant /
 * après), Camo (collection à vie et objets camo, aperçu sur l'arme) et Personnaliser (stickers, StatTrack).
 * <p>
 * Sous-classe de GunRefitScreen : TaCZ y reconnaît toujours son écran (caméra sur l'arme, sa touche pour fermer, barre
 * d'objets bloquée, rafraîchissement après une pose, couleur du laser envoyée à la fermeture). La pose et le retrait des
 * accessoires passent par les paquets de TaCZ, les camos et les stickers par les nôtres : le serveur revérifie tout. Si
 * l'atelier plante, l'écran de TaCZ (avec nos anciens onglets) reprend la main jusqu'au redémarrage du jeu.
 * <p>
 * 18/11 (demande du propriétaire : moins de texte, l'écran est intuitif) : croix « × » au lieu de « Échap Fermer », plus
 * de phrases d'aide ni de pieds de panneau dans les onglets ; restent les noms, valeurs, états, erreurs et la mise en
 * garde avant une pose définitive. Les précisions restent dans les infobulles.
 * <p>
 * 23/12 (charte des interfaces) : l'arme est entière et au centre du regard. Plus de panneaux sur les côtés (celui de
 * gauche cachait le canon) : ce qu'on choisit tient en bandes sous les onglets ({@link #HAUT}), ce que ça change en bas ;
 * entre les deux, l'arme seule, sans bords assombris. En-tête des autres écrans : nom de l'arme, onglets soulignés, croix.
 */
public final class AtelierArme extends GunRefitScreen {
   private static final Logger LOG = LogUtils.getLogger();
   /** L'atelier a planté dans cette session : l'écran de TaCZ s'ouvre à la place. */
   private static boolean enPanne;

   enum Onglet {
      ACCESSOIRES("accessoires"), CAMO("camo"), PERSO("perso");

      final String cle;

      Onglet(String cle) {
         this.cle = cle;
      }
   }

   /** Un onglet : ses éléments (construire), puis son dessin sous et sur les éléments. */
   interface Partie {
      void construire();

      /** Panneaux et textes, sous les éléments. */
      void dessiner(GuiGraphics g, int mouseX, int mouseY, float partialTick);

      /** Par-dessus les éléments (rien par défaut). */
      default void dessinerDessus(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
      }

      /** Molette ; vrai si l'onglet l'a prise. */
      default boolean molette(double mouseX, double mouseY, double delta) {
         return false;
      }

      /** Ce qui, en changeant, demande de reconstruire l'onglet (inventaire, collection…). */
      default String signature() {
         return "";
      }
   }

   private Onglet onglet = Onglet.ACCESSOIRES;
   private final OngletAccessoires accessoires = new OngletAccessoires(this);
   private final OngletCamo camo = new OngletCamo(this);
   private final OngletPerso perso = new OngletPerso(this);
   /** Infobulle à dessiner à la fin de l'image (posée par l'élément survolé pendant son dessin). */
   @Nullable
   private List<Component> infobulle;
   private String signature = "";
   // en-tête, calculé à la construction
   private String nomArme = "", calibre = "";
   private float calibreX;
   /** Trait sous l'onglet : où il doit être, où il est (il glisse, temps réel ; -1 : à poser tout de suite). */
   private float ongletX, ongletW, traitX = -1, traitW;
   private final Anim.Horloge horloge = new Anim.Horloge();

   public AtelierArme() {
      super();
   }

   /** L'atelier a-t-il planté dans cette session ? (l'écran de TaCZ s'ouvre alors à sa place) */
   public static boolean enPanne() {
      return enPanne;
   }

   /** L'atelier a planté : journal, puis l'écran de TaCZ (au tick suivant) pour le reste de la session. */
   static void secours(Throwable t) {
      if (enPanne) return;
      enPanne = true;
      LOG.error("[Atelier] écran de modification HeraliZ en panne : retour à l'écran de TaCZ pour cette session", t);
      Minecraft mc = Minecraft.getInstance();
      mc.tell(() -> {
         if (mc.screen instanceof AtelierArme) mc.setScreen(new GunRefitScreen());
      });
   }

   // ------------------------------------------------------------------ accès pour les onglets
   static ItemStack arme() {
      LocalPlayer p = Minecraft.getInstance().player;
      return p == null ? ItemStack.EMPTY : p.getMainHandItem();
   }

   /** Texte de l'atelier (clé gui.heralisz_camo.atelier.*). */
   static String tr(String cle, Object... args) {
      return Component.translatable("gui.heralisz_camo.atelier." + cle, args).getString();
   }

   static Component trc(String cle, Object... args) {
      return Component.translatable("gui.heralisz_camo.atelier." + cle, args);
   }

   Font police() {
      return this.font;
   }

   void ajouter(AbstractWidget w) {
      this.addRenderableWidget(w);
   }

   /** Surface d'un panneau (voir {@link Bloc}). */
   void bloc(int x, int y, int w, int h) {
      this.addRenderableWidget(new Bloc(x, y, w, h));
   }

   void infobulle(List<Component> lignes) {
      this.infobulle = lignes;
   }

   void reconstruire() {
      this.rebuildWidgets();
   }

   /** Marge des bords de l'écran, haut des bandes de chaque onglet (sous le filet des onglets), bord du bas. */
   static final int MARGE = 16, HAUT = 50, BAS = 8;

   /** Largeur utile, entre les marges. */
   int libre() {
      return this.width - 2 * MARGE;
   }

   /** Couleur du nom d'un objet : sa rareté (charte), sinon celle du texte. */
   static int couleurNom(ItemStack s) {
      int c = CaseVerre.couleurRarete(s);
      return c < 0 ? Ui.TEXT : Ui.mix(c, 0xFFFFFF, 0.25f);
   }

   /** Les couteaux ont leurs finitions de lame : pas d'onglet Camo. */
   private static boolean camoPossible(ItemStack gun) {
      return KnifeSkins.of(gun) == null;
   }

   private Partie partie() {
      return switch (this.onglet) {
         case ACCESSOIRES -> this.accessoires;
         case CAMO -> this.camo;
         case PERSO -> this.perso;
      };
   }

   void changerOnglet(Onglet o) {
      if (o == this.onglet) return;
      this.onglet = o;
      RefitSkinTab.preview = null;
      RefitDecorTab.arreter();
      if (o != Onglet.ACCESSOIRES && RefitTransform.getCurrentTransformType() != AttachmentType.NONE) {
         RefitTransform.changeRefitScreenView(AttachmentType.NONE);
      }
      this.rebuildWidgets();
   }

   // ------------------------------------------------------------------ construction
   @Override
   public void init() {
      Echelle.forcer(this);
      this.clearWidgets();
      try {
         this.construire();
      } catch (RuntimeException | LinkageError e) {
         this.clearWidgets();
         secours(e);
      }
   }

   private void construire() {
      this.infobulle = null;
      Effets.vider();
      ItemStack gun = arme();
      IGun iGun = IGun.getIGunOrNull(gun);
      if (iGun == null) return;
      if (this.onglet == Onglet.CAMO && !camoPossible(gun)) this.onglet = Onglet.ACCESSOIRES;
      RefitDecorTab.open = this.onglet == Onglet.PERSO;
      if (this.onglet != Onglet.PERSO) RefitDecorTab.arreter();
      if (this.onglet != Onglet.CAMO) RefitSkinTab.preview = null;

      GunData data = TimelessAPI.getCommonGunIndex(iGun.getGunId(gun)).map(CommonGunIndex::getGunData).orElse(null);

      // à droite de l'en-tête : croix, mode de tir (cliquable s'il y en a plusieurs), puis « Décharger » s'il y a des balles
      int droite = this.width - 8 - Ui.CROIX;
      this.addRenderableWidget(new Zone(droite, 8, Ui.CROIX, Ui.CROIX, (g, z, mx, my, pt) -> Ui.croix(g, this.font, z.getX(), z.getY(), z.survol()), this::onClose, null));
      droite -= 8;
      FireMode mode = iGun.getFireMode(gun);
      boolean plusieurs = data != null && data.getFireModeSet() != null && data.getFireModeSet().size() > 1;
      String texteMode = tr("mode", tr("mode." + mode.name().toLowerCase(Locale.ROOT)));
      int mw = this.largeurBouton(texteMode) + (plusieurs ? 12 : 0);
      droite -= mw;
      this.addRenderableWidget(new Zone(droite, 8, mw, Ui.CROIX, (g, z, mx, my, pt) -> {
         int c = this.dessinerBouton(g, z, texteMode, plusieurs);
         if (plusieurs) Pictogrammes.dessiner(g, Pictogrammes.RECYCLER, z.getX() + z.getWidth() - 15, z.getY() + 2, 10, c);
         if (plusieurs && z.survol()) this.infobulle = List.of(trc("mode_aide"));
      }, plusieurs ? this::changerMode : null, null));
      // décharger : balles rendues à l'inventaire, chargeur gardé, vide
      boolean charge = iGun.getCurrentAmmoCount(gun) > 0 || iGun.hasBulletInBarrel(gun);
      if (charge && !iGun.useDummyAmmo(gun) && !iGun.useInventoryAmmo(gun)) {
         String texteDech = tr("decharger");
         int dw = this.largeurBouton(texteDech);
         droite -= dw + 5;
         this.addRenderableWidget(new Zone(droite, 8, dw, Ui.CROIX, (g, z, mx, my, pt) -> {
            this.dessinerBouton(g, z, texteDech, true);
            if (z.survol()) this.infobulle = List.of(trc("decharger_aide"));
         }, this::decharger, null));
      }

      // titre : nom de l'arme (sans codes de couleur « § » : dessinés lettre par lettre, ils laisseraient leur lettre), calibre
      int place = droite - 12 - MARGE;
      this.nomArme = Ui.ellipsis(this.font, TableArmurier.brut(gun.getHoverName().getString()), Ui.TITRE, place);
      this.calibreX = MARGE + this.font.width(Ui.lit(this.nomArme, Ui.TITRE)) + 9;
      String cal = data == null ? "" : TimelessAPI.getClientAmmoIndex(data.getAmmoId()).map(ClientAmmoIndex::getName)
         .map(n -> TableArmurier.brut(Component.translatable(n).getString())).orElse("");
      float reste = MARGE + place - this.calibreX;
      this.calibre = cal.isEmpty() || reste < 40 ? "" : Dessins.couperEspace(this.font, cal, Ui.SMALL, 0.8f, reste);

      // onglets, sous le titre
      int x = MARGE;
      for (Onglet o : Onglet.values()) {
         if (o == Onglet.CAMO && !camoPossible(gun)) continue;
         float w = Ui.spacedWidth(this.font, tr("onglet." + o.cle).toUpperCase(Locale.ROOT), Ui.SMALL, 1.1f);
         if (o == this.onglet) {
            this.ongletX = x;
            this.ongletW = w;
         }
         int zw = (int) Math.ceil(w) + 16;
         this.addRenderableWidget(new Zone(x - 8, 29, zw, 16, (g, z, mx, my, pt) -> this.dessinerOnglet(g, z, o), () -> this.changerOnglet(o), null));
         x += zw;
      }

      this.partie().construire();
      this.signature = this.signatureActuelle();
   }

   private void decharger() {
      LocalPlayer p = Minecraft.getInstance().player;
      if (p == null || p.isSpectator() || !IGun.mainHandHoldGun(p)) return;
      fr.heraliz.tactique.decharger.Decharger.demander(p.getInventory().selected);
   }

   private void changerMode() {
      LocalPlayer p = Minecraft.getInstance().player;
      if (p == null || p.isSpectator() || !IGun.mainHandHoldGun(p)) return;
      IClientPlayerGunOperator.fromLocalPlayer(p).fireSelect();
   }

   /** Ce qui, en changeant, reconstruit l'écran : accessoires posés, mode de tir, vue de la caméra, et ce que suit l'onglet. */
   private String signatureActuelle() {
      ItemStack gun = arme();
      IGun iGun = IGun.getIGunOrNull(gun);
      if (iGun == null) return "";
      StringBuilder sb = new StringBuilder();
      sb.append(iGun.getGunId(gun)).append('|').append(iGun.getFireMode(gun)).append('|').append(iGun.hasAttachmentLock(gun));
      sb.append('|').append(iGun.getCurrentAmmoCount(gun) > 0 || iGun.hasBulletInBarrel(gun));
      for (AttachmentType t : AttachmentType.values()) {
         if (t != AttachmentType.NONE) sb.append('|').append(iGun.getAttachmentId(gun, t));
      }
      sb.append('|').append(RefitTransform.getCurrentTransformType()).append('|').append(this.partie().signature());
      return sb.toString();
   }

   // ------------------------------------------------------------------ vie de l'écran
   @Override
   public void tick() {
      try {
         ItemStack gun = arme();
         if (IGun.getIGunOrNull(gun) == null) {
            this.onClose();
            return;
         }
         // Camo et Personnaliser montrent l'arme entière (une vue refusée pendant un mouvement de caméra est redemandée)
         if (this.onglet != Onglet.ACCESSOIRES && RefitTransform.getCurrentTransformType() != AttachmentType.NONE) {
            RefitTransform.changeRefitScreenView(AttachmentType.NONE);
         }
         String s = this.signatureActuelle();
         if (!s.equals(this.signature)) this.rebuildWidgets();
      } catch (RuntimeException | LinkageError e) {
         secours(e);
      }
   }

   @Override
   public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
      try {
         this.infobulle = null;
         this.vignette(g);
         ItemStack gun = arme();
         if (IGun.getIGunOrNull(gun) == null) return;
         this.entete(g);
         Partie p = this.partie();
         p.dessiner(g, mouseX, mouseY, partialTick);
         for (GuiEventListener l : this.children()) {
            if (l instanceof Renderable r) r.render(g, mouseX, mouseY, partialTick);
         }
         p.dessinerDessus(g, mouseX, mouseY, partialTick);
         if (this.infobulle != null) Ui.tooltip(g, this.font, this.infobulle, mouseX, mouseY, Ui.accent());
      } catch (RuntimeException | LinkageError e) {
         secours(e);
      }
   }

   @Override
   public boolean mouseClicked(double mouseX, double mouseY, int button) {
      try {
         return super.mouseClicked(mouseX, mouseY, button);
      } catch (RuntimeException | LinkageError e) {
         secours(e);
         return true;
      }
   }

   @Override
   public boolean mouseScrolled(double mouseX, double mouseY, double delta) {
      try {
         if (this.partie().molette(mouseX, mouseY, delta)) return true;
      } catch (RuntimeException | LinkageError e) {
         secours(e);
      }
      return super.mouseScrolled(mouseX, mouseY, delta);
   }

   @Override
   public void onClose() {
      SonsUi.fermer(0.5F);
      super.onClose();
   }

   @Override
   public void removed() {
      Echelle.restaurer();
      RefitSkinTab.preview = null;
      RefitDecorTab.open = false;
      RefitDecorTab.arreter();
      super.removed();
   }

   // ------------------------------------------------------------------ dessin
   /** Haut et bas assombris derrière les textes ; le milieu et les côtés restent à l'arme. */
   private void vignette(GuiGraphics g) {
      g.fillGradient(0, 0, this.width, 70, Ui.argb(0, 170), Ui.argb(0, 0));
      g.fillGradient(0, this.height - 80, this.width, this.height, Ui.argb(0, 0), Ui.argb(0, 130));
   }

   private void entete(GuiGraphics g) {
      Ui.titre(g, this.font, this.nomArme, MARGE, 9);
      // même ligne de base que le titre (capitales de 14 au-dessus, de 9 pour le calibre)
      if (!this.calibre.isEmpty()) Ui.spacedMilieu(g, this.font, this.calibre, Ui.SMALL, this.calibreX, 16.2f, Ui.argb(Ui.MUTED, 255), 0.8f);
      g.fill(MARGE, 45, this.width - MARGE, 46, Ui.argb(0xFFFFFF, 30));
      float dt = this.horloge.dt();
      if (this.traitX < 0) {
         this.traitX = this.ongletX;
         this.traitW = this.ongletW;
      } else {
         this.traitX = Anim.lisser(this.traitX, this.ongletX, dt, 22f);
         this.traitW = Anim.lisser(this.traitW, this.ongletW, dt, 22f);
      }
      Formes.rect(Formes.tampon(g), g.pose().last().pose(), this.traitX, 44, this.traitX + this.traitW, 46, Ui.argb(Ui.accent(), 255));
      g.flush();
   }

   private void dessinerOnglet(GuiGraphics g, Zone z, Onglet o) {
      int c = o == this.onglet ? 0xFFFFFF : z.survol() ? Ui.TEXT : Ui.MUTED;
      Ui.spacedMilieu(g, this.font, tr("onglet." + o.cle), Ui.SMALL, z.getX() + 8, 36.5f, Ui.argb(c, 255), 1.1f);
   }

   private int largeurBouton(String texte) {
      return (int) Math.ceil(Ui.spacedWidth(this.font, texte.toUpperCase(Locale.ROOT), Ui.SMALL, 0.7f)) + 14;
   }

   /** Bouton de l'en-tête, en contour, de la hauteur de la croix ; sans action, un simple cadre gris. Rend la couleur du texte. */
   private int dessinerBouton(GuiGraphics g, Zone z, String texte, boolean action) {
      boolean survol = action && z.survol();
      int x = z.getX(), y = z.getY(), w = z.getWidth(), h = z.getHeight();
      Ui.soft(g, x, y, w, h, Ui.argb(0xFFFFFF, survol ? 30 : action ? 14 : 6));
      Ui.softOutline(g, x + 1, y + 1, w - 2, h - 2, Ui.argb(0xFFFFFF, survol ? 130 : action ? 56 : 24));
      int c = Ui.argb(survol ? 0xFFFFFF : action ? Ui.TEXT : Ui.MUTED, 255);
      Ui.spacedMilieu(g, this.font, texte, Ui.SMALL, x + 7, y + h / 2f, c, 0.7f);
      return c;
   }
}
