package fr.heralisz.camo.client.atelier;

import fr.heralisz.camo.client.kit.Ui;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.network.chat.Style;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;

import java.util.List;
import java.util.Locale;

/** Petits dessins de l'atelier et de la table d'armurier (cases, pastilles, textes coupés), dans la charte des écrans de clan. */
final class Dessins {
   private Dessins() {
   }

   /** Le texte (en capitales espacées) coupé avec « … » pour tenir dans {@code max} pixels. */
   static String couperEspace(Font font, String s, ResourceLocation f, float espace, float max) {
      if (Ui.spacedWidth(font, s.toUpperCase(Locale.ROOT), f, espace) <= max) return s;
      String t = s;
      while (t.length() > 1 && Ui.spacedWidth(font, (t + "…").toUpperCase(Locale.ROOT), f, espace) > max) {
         t = t.substring(0, t.length() - 1);
      }
      return t.trim() + "…";
   }

   /** Largeur d'une pastille {@link Ui#chip}. */
   static int largeurChip(Font font, String texte) {
      return (int) Ui.spacedWidth(font, texte.toUpperCase(Locale.ROOT), Ui.SMALL, 0.6f) + 10;
   }

   /** Paragraphe coupé à la largeur ; rend la hauteur dessinée. */
   static int paragraphe(GuiGraphics g, Font font, Component c, int x, int y, int largeur, int argb, int interligne) {
      int yy = y;
      for (FormattedCharSequence l : font.split(c, largeur)) {
         g.drawString(font, l, x, yy, argb, false);
         yy += interligne;
      }
      return yy - y;
   }

   /** Hauteur qu'aurait le paragraphe. */
   static int hauteur(Font font, Component c, int largeur, int interligne) {
      List<FormattedCharSequence> l = font.split(c, largeur);
      return l.size() * interligne;
   }

   /** Le texte sur une ou deux lignes de {@code max} au plus, coupé avec « … » seulement si deux lignes ne suffisent pas. */
   static List<Component> deuxLignes(Font font, String s, ResourceLocation f, int max) {
      List<FormattedText> l = font.getSplitter().splitLines(Ui.lit(s, f), max, Style.EMPTY);
      if (l.size() <= 1) return List.of(Ui.lit(Ui.ellipsis(font, s, f, max), f));
      StringBuilder reste = new StringBuilder();
      for (int i = 1; i < l.size(); i++) reste.append(i > 1 ? " " : "").append(l.get(i).getString().trim());
      return List.of(Ui.lit(l.get(0).getString().trim(), f), Ui.lit(Ui.ellipsis(font, reste.toString(), f, max), f));
   }

   /** Case d'icône : fond léger et filet. */
   static void caseIcone(GuiGraphics g, int x, int y, int taille, boolean vive) {
      Ui.soft(g, x, y, taille, taille, Ui.argb(0xFFFFFF, vive ? 14 : 8));
      Ui.softOutline(g, x + 1, y + 1, taille - 2, taille - 2, Ui.argb(0xFFFFFF, vive ? 40 : 22));
   }

   /**
    * Symbole « à vie » (∞, glyphe DM Sans) en gras 14 à sa vraie taille (avant : gras 11 agrandi 1,3 fois), posé sur un
    * point de l'écran ; son milieu reste à sa place d'avant (0,09 plus à droite, 0,14 plus haut, d'après le glyphe).
    */
   static void infini(GuiGraphics g, Font font, int x, int y, int argb) {
      g.pose().pushPose();
      Ui.placer(g, x + 0.09f, y - 0.14f);
      g.drawString(font, Ui.lit("∞", Ui.NOM), 0, 0, argb, false);
      g.pose().popPose();
   }
}
