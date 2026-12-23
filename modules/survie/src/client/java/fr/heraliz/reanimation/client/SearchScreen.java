package fr.heraliz.reanimation.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.CasesEcran;
import fr.heraliz.noyau.client.kit.EcranConteneurVerre;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.InventaireVerre;
import fr.heraliz.noyau.client.kit.Palette;
import fr.heraliz.noyau.client.kit.PoliceHud;
import fr.heraliz.noyau.client.kit.TexteHud;
import fr.heraliz.reanimation.menu.SearchMenu;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import org.joml.Matrix4f;

/**
 * Fouille d'un joueur à terre, en verre comme l'inventaire, le sac et les coffres ({@link EcranConteneurVerre} du noyau) : en
 * haut « Fouille : X » et le temps qu'il lui reste avant de mourir, avec la barre qui se vide ; son équipement et ses
 * emplacements Curios (masque, gilet, gants, sac à dos…), son sac et sa barre rapide ; dessous, « ton inventaire ».
 * <p>23/12 : avant, son propre style (cases noires, bande bleue qui débordait des panneaux, « 24 S » sans explication) et les
 * emplacements Curios dans une colonne à part, à gauche. Mêmes cases aux mêmes numéros et mêmes règles : seule leur place à
 * l'écran change ({@link CasesEcran}).
 */
public class SearchScreen extends EcranConteneurVerre<SearchMenu> {
   private static final int PAS = InventaireVerre.PAS, CADRE = InventaireVerre.CADRE, PAD = InventaireVerre.PAD;
   /** Cases d'équipement (4 pièces d'armure et la main gauche), puis les emplacements Curios sur la même rangée. */
   private static final int EQUIPEMENT = 5, COLONNES = 9;
   private static final int HOTBAR = SearchMenu.FIRST_BACKPACK + 27;

   private final TexteHud sac = new TexteHud(PoliceHud.MINI_GRAS, 0.9F), mort = new TexteHud(PoliceHud.MINI);
   private final Anim.Horloge horloge = new Anim.Horloge();
   private final int ySac;
   private int secondes = -1;
   private float vie = -1.0F;

   public SearchScreen(SearchMenu menu, Inventory inventory, Component title) {
      // cinq rangées : toutes les cases de la victime ont une place (aucune n'est cachée), posée ensuite par disposer()
      super(menu, inventory, title, COLONNES, 5);
      int rangs = (EQUIPEMENT + menu.curiosCount() + COLONNES - 1) / COLONNES;
      this.ySac = Y_CONTENU + rangs * PAS - (PAS - CADRE) + 8 + InventaireVerre.ETIQUETTE;
      int yGrille = this.ySac + 3 * PAS + 2 + CADRE + 15 + InventaireVerre.ETIQUETTE;
      int yBarre = yGrille + InventaireVerre.HAUTEUR + 9 + InventaireVerre.ETIQUETTE;
      this.imageHeight = yBarre + CADRE + MARGE;
      this.inventaire.disposer(MARGE, yGrille, yBarre);
   }

   @Override
   protected void init() {
      super.init();
      this.sac.texte(Component.translatable("gui.reanimation.backpack").getString());
      this.secondes = -1;
   }

   @Override
   protected void disposer() {
      super.disposer();
      for (int i = 0; i < SearchMenu.TARGET_SIZE; i++) {
         if (i < EQUIPEMENT) {
            this.poser(i, i, Y_CONTENU);
         } else if (i < HOTBAR) {
            int k = i - SearchMenu.FIRST_BACKPACK;
            this.poser(i, k % COLONNES, this.ySac + k / COLONNES * PAS);
         } else {
            this.poser(i, i - HOTBAR, this.ySac + 3 * PAS + 2);
         }
      }
      for (int k = 0; k < this.menu.curiosCount(); k++) {
         int place = EQUIPEMENT + k;
         this.poser(SearchMenu.FIRST_CURIOS + k, place % COLONNES, Y_CONTENU + place / COLONNES * PAS);
      }
   }

   private void poser(int index, int colonne, int y) {
      CasesEcran.placer(this.menu.slots.get(index), MARGE + PAD + colonne * PAS, y + PAD);
   }

   @Override
   public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
      super.render(g, mouseX, mouseY, partialTick);
      // case Curios vide survolée : nom de l'emplacement
      Slot survol = this.hoveredSlot;
      if (survol != null && survol.index >= SearchMenu.FIRST_CURIOS && !survol.hasItem() && this.menu.getCarried().isEmpty()) {
         String id = this.menu.curiosId(survol.index - SearchMenu.FIRST_CURIOS);
         Component nom = Component.translatableWithFallback("curios.identifier." + id, id);
         g.renderTooltip(this.font, Component.translatable("gui.reanimation.curios_slot", nom), mouseX, mouseY);
      }
   }

   @Override
   protected void renderBg(GuiGraphics g, float partialTick, int mouseX, int mouseY) {
      super.renderBg(g, partialTick, mouseX, mouseY);
      int x = this.leftPos, y = this.topPos;
      this.sac.ajouter(g, x + MARGE, y + this.ySac - InventaireVerre.ETIQUETTE, Palette.argb(Palette.ATTENUE, 255), TexteHud.GAUCHE, false);
      ClientDowned.Info info = ClientDowned.get(this.menu.targetId());
      if (info != null && info.has(1)) {
         // temps avant sa mort, et la même barre que chez lui (HudATerre) sur le filet du titre
         int s = (info.bleed + 19) / 20;
         if (s != this.secondes) {
            this.secondes = s;
            this.mort.texte(Component.translatable("hud.reanimation.bleed_timer", s).getString());
         }
         this.mort.ajouter(g, x + this.imageWidth - MARGE, y + TITRE_CY, Palette.argb(Palette.clair(Palette.DANGER, 0.5F), 255), TexteHud.DROITE, false);
         float part = info.bleedMax <= 0 ? 0.0F : Mth.clamp((float) info.bleed / info.bleedMax, 0.0F, 1.0F), dt = this.horloge.dt();
         this.vie = this.vie < 0.0F ? part : Anim.lisser(this.vie, part, dt, 8.0F);
         g.flush();
         VertexConsumer vc = Formes.tampon(g);
         Matrix4f m = g.pose().last().pose();
         float x0 = x + 10, x1 = x + this.imageWidth - 10, y0 = y + SEPARATION - 0.5F;
         Formes.degradeH(vc, m, x0, y0, x0 + (x1 - x0) * this.vie, y0 + 1.5F, Palette.argb(0x7A0A0A, 255), Palette.argb(Palette.DANGER, 255));
      }
      g.flush();
   }
}
