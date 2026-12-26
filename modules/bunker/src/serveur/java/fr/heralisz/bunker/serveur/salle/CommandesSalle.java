package fr.heralisz.bunker.serveur.salle;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.builder.RequiredArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import com.hbm_m.block.entity.doors.DoorBlockEntity;
import fr.heralisz.bunker.keycard.AccessLevel;
import fr.heralisz.bunker.keycard.BunkerPont;
import fr.heralisz.bunker.keycard.KeycardConfig;
import fr.heralisz.bunker.keycard.KeycardDoors;
import fr.heralisz.bunker.keycard.KeycardRegistry;
import fr.heralisz.bunker.serveur.BunkerServeur;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.commands.arguments.coordinates.BlockPosArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;

import javax.annotation.Nullable;
import java.util.List;
import java.util.Map;

/**
 * Commande du staff (op 2) des salles à carte :
 * <ul><li>/salle baguette — donne la baguette (clic gauche = coin 1, clic droit = coin 2) ;</li>
 * <li>/salle coin1 [x y z], /salle coin2 [x y z] — coins par coordonnées (sans coordonnées : le bloc où l'on se tient) ;</li>
 * <li>/salle selection [effacer] — taille de la sélection, ou l'oublier ;</li>
 * <li>/salle creer &lt;nom&gt; [verte|bleue|rouge] — salle = la sélection ; portes à carte trouvées à 3 blocs autour liées,
 * couleur prise d'elles si elle n'est pas donnée ; loot de la salle rempli ;</li>
 * <li>/salle creer &lt;nom&gt; verte|bleue|rouge &lt;x y z&gt; &lt;x y z&gt; (24/12) — la même chose, boîte donnée par deux coins : sans
 * joueur, donc aussi depuis la console et les lots de commandes ({@code execute in <monde> run salle creer …}) ; les tronçons
 * de la salle sont chargés le temps de la commande ;</li>
 * <li>/salle redefinir &lt;nom&gt; — nouvelle boîte = la sélection ;</li>
 * <li>/salle lier|delier &lt;nom&gt; — lie (ou délie) la porte à carte visée (ou celle de son lecteur) ;</li>
 * <li>/salle liste, /salle voir [nom] — état des salles (voir : contour montré 30 s) ;</li>
 * <li>/salle recharger &lt;nom&gt; — loot remis tout de suite ; /salle retirer &lt;nom&gt;.</li>
 * <li>/salle bunker [ajouter [nom] | retirer] — porte visée (ou celle du lecteur visé) : son état de porte de bunker, en
 * faire une (ouverte seulement par un lecteur de carte posé à côté, 20 min, annoncée à tout le serveur : 17/11) ou la
 * rendre ordinaire ; /salle bunker porte &lt;x y z&gt; [nom] (24/12) : en faire une par la place d'une de ses pièces, sans
 * joueur (console, lots de commandes).</li></ul>
 * Réponses en message direct à celui qui tape la commande.
 */
final class CommandesSalle {
   private CommandesSalle() {}

   private static final SuggestionProvider<CommandSourceStack> SALLES = (c, b) -> SharedSuggestionProvider.suggest(
      SallesMonde.get(c.getSource().getLevel()).salles.keySet(), b);

   static void enregistrer(CommandDispatcher<CommandSourceStack> d) {
      d.register(Commands.literal("salle").requires(s -> s.hasPermission(2))
         .then(Commands.literal("baguette").executes(c -> baguette(c.getSource())))
         .then(coin("coin1", 1))
         .then(coin("coin2", 2))
         .then(Commands.literal("selection").executes(c -> selection(c.getSource()))
            .then(Commands.literal("effacer").executes(c -> {
               Selections.effacer(c.getSource().getPlayerOrException());
               ok(c.getSource(), Component.translatableWithFallback("heralisz_bunker.salle.selection.effacee", "Sélection effacée"));
               return 1;
            })))
         .then(Commands.literal("creer").then(Commands.argument("nom", StringArgumentType.word())
            .executes(c -> creer(c, null))
            .then(couleurSalle("verte", AccessLevel.GREEN))
            .then(couleurSalle("bleue", AccessLevel.BLUE))
            .then(couleurSalle("rouge", AccessLevel.RED))))
         .then(Commands.literal("redefinir").then(nom().executes(CommandesSalle::redefinir)))
         .then(Commands.literal("lier").then(nom().executes(c -> lier(c, true))))
         .then(Commands.literal("delier").then(nom().executes(c -> lier(c, false))))
         .then(Commands.literal("liste").executes(c -> liste(c.getSource())))
         .then(Commands.literal("voir").executes(c -> voir(c.getSource(), null))
            .then(nom().executes(c -> voir(c.getSource(), StringArgumentType.getString(c, "nom")))))
         .then(Commands.literal("recharger").then(nom().executes(CommandesSalle::recharger)))
         .then(Commands.literal("retirer").then(nom().executes(CommandesSalle::retirer)))
         .then(Commands.literal("bunker").executes(c -> bunker(c.getSource()))
            .then(Commands.literal("ajouter").executes(c -> bunkerAjouter(c.getSource(), ""))
               .then(Commands.argument("nom", StringArgumentType.greedyString())
                  .executes(c -> bunkerAjouter(c.getSource(), StringArgumentType.getString(c, "nom")))))
            .then(Commands.literal("porte").then(Commands.argument("pos", BlockPosArgument.blockPos())
               .executes(c -> bunkerPorte(c, ""))
               .then(Commands.argument("nom", StringArgumentType.greedyString())
                  .executes(c -> bunkerPorte(c, StringArgumentType.getString(c, "nom"))))))
            .then(Commands.literal("retirer").executes(c -> bunkerRetirer(c.getSource())))));
   }

   private static RequiredArgumentBuilder<CommandSourceStack, String> nom() {
      return Commands.argument("nom", StringArgumentType.word()).suggests(SALLES);
   }

   /** /salle creer &lt;nom&gt; &lt;couleur&gt; : la sélection du joueur, ou deux coins écrits (console, lots de commandes). */
   private static LiteralArgumentBuilder<CommandSourceStack> couleurSalle(String mot, AccessLevel niveau) {
      return Commands.literal(mot).executes(c -> creer(c, niveau))
         .then(Commands.argument("coin1", BlockPosArgument.blockPos()).then(Commands.argument("coin2", BlockPosArgument.blockPos())
            .executes(c -> creer(c, niveau, new Selections.Sel(c.getSource().getLevel().dimension(),
               BlockPosArgument.getBlockPos(c, "coin1"), BlockPosArgument.getBlockPos(c, "coin2"))))));
   }

   private static LiteralArgumentBuilder<CommandSourceStack> coin(String mot, int n) {
      return Commands.literal(mot)
         .executes(c -> {
            ServerPlayer p = c.getSource().getPlayerOrException();
            Selections.coin(p, BlockPos.containing(p.position()), n);
            return 1;
         })
         .then(Commands.argument("pos", BlockPosArgument.blockPos()).executes(c -> {
            Selections.coin(c.getSource().getPlayerOrException(), BlockPosArgument.getBlockPos(c, "pos"), n);
            return 1;
         }));
   }

   // ------------------------------------------------------------------------------------------ textes
   private static void ok(CommandSourceStack s, Component c) {
      s.sendSuccess(() -> c, false);
   }

   private static void echec(CommandSourceStack s, Component c) {
      s.sendFailure(c);
   }

   static Component couleur(AccessLevel n) {
      String fr = switch (n) {
         case GREEN -> "verte";
         case BLUE -> "bleue";
         case RED -> "rouge";
         case BUNKER_BOIS -> "du Bunker des Bois";
         case BUNKER_PIC -> "du Bunker du Pic";
      };
      return Component.translatableWithFallback("heralisz_bunker.salle.couleur." + n.id, fr).withStyle(n.color);
   }

   static Component duree(long ticks) {
      long s = Math.max(0, ticks) / 20;
      if (s >= 3600) {
         return Component.translatableWithFallback("heralisz_bunker.salle.duree.h", "%1$s h %2$s min",
            String.valueOf(s / 3600), String.format("%02d", (s % 3600) / 60));
      }
      if (s >= 60) {
         return Component.translatableWithFallback("heralisz_bunker.salle.duree.min", "%1$s min %2$s s",
            String.valueOf(s / 60), String.format("%02d", s % 60));
      }
      return Component.translatableWithFallback("heralisz_bunker.salle.duree.s", "%s s", String.valueOf(s));
   }

   private static Component inconnue(String nom) {
      return Component.translatableWithFallback("heralisz_bunker.salle.inconnue", "Salle inconnue : %s (/salle liste)", nom);
   }

   private static Component lootAbsent() {
      return Component.translatableWithFallback("heralisz_bunker.salle.loot.absent",
         "HeraliZ Loot absent : le loot de la salle n'est pas géré (la porte, si)").withStyle(ChatFormatting.GRAY);
   }

   // ------------------------------------------------------------------------------------------ baguette, sélection
   private static int baguette(CommandSourceStack s) throws CommandSyntaxException {
      ServerPlayer p = s.getPlayerOrException();
      ItemStack it = new ItemStack(KeycardRegistry.BAGUETTE_SALLE.get());
      if (!p.getInventory().add(it)) p.drop(it, false);
      ok(s, Component.translatableWithFallback("heralisz_bunker.salle.baguette",
         "Baguette des salles : clic gauche = coin 1, clic droit = coin 2, puis /salle creer <nom>").withStyle(ChatFormatting.YELLOW));
      return 1;
   }

   private static int selection(CommandSourceStack s) throws CommandSyntaxException {
      ServerPlayer p = s.getPlayerOrException();
      Selections.Sel sel = Selections.de(p);
      if (sel == null || !sel.complete()) {
         echec(s, Component.translatableWithFallback("heralisz_bunker.salle.selection.incomplete",
            "Sélection incomplète : pose les deux coins (baguette, ou /salle coin1 et /salle coin2)"));
         return 0;
      }
      ok(s, Selections.taille(sel));
      Selections.envoyer(p);
      return 1;
   }

   /** Sélection complète du joueur, vérifiée (taille) ; null après un message d'échec. */
   @Nullable
   private static Selections.Sel selectionValide(CommandSourceStack s, ServerPlayer p) {
      Selections.Sel sel = Selections.de(p);
      if (sel == null || !sel.complete()) {
         echec(s, Component.translatableWithFallback("heralisz_bunker.salle.selection.incomplete",
            "Sélection incomplète : pose les deux coins (baguette, ou /salle coin1 et /salle coin2)"));
         return null;
      }
      return bonneTaille(s, sel);
   }

   /** La boîte, si elle n'est pas trop grande ; null après un message d'échec. */
   @Nullable
   private static Selections.Sel bonneTaille(CommandSourceStack s, Selections.Sel sel) {
      BlockPos a = sel.min(), b = sel.max();
      if (b.getX() - a.getX() + 1 > SallesMonde.MAX_LARGEUR || b.getZ() - a.getZ() + 1 > SallesMonde.MAX_LARGEUR
         || b.getY() - a.getY() + 1 > SallesMonde.MAX_HAUTEUR) {
         echec(s, Component.translatableWithFallback("heralisz_bunker.salle.trop_grande", "Salle trop grande (au plus %1$s × %2$s × %1$s blocs)",
            String.valueOf(SallesMonde.MAX_LARGEUR), String.valueOf(SallesMonde.MAX_HAUTEUR)));
         return null;
      }
      return sel;
   }

   /** Une autre salle touche-t-elle cette boîte ? -> son nom, ou null. */
   @Nullable
   private static String chevauche(SallesMonde m, BlockPos a, BlockPos b, @Nullable String sauf) {
      for (SallesMonde.Salle x : m.salles.values()) {
         if (!x.nom.equals(sauf) && x.touche(a, b)) return x.nom;
      }
      return null;
   }

   // ------------------------------------------------------------------------------------------ créer, redessiner
   private static int creer(CommandContext<CommandSourceStack> c, @Nullable AccessLevel couleur) throws CommandSyntaxException {
      return creer(c, couleur, null);
   }

   /** {@code boite} : deux coins écrits dans la commande (aucun joueur nécessaire) ; null : la sélection du joueur. */
   private static int creer(CommandContext<CommandSourceStack> c, @Nullable AccessLevel couleur, @Nullable Selections.Sel boite)
         throws CommandSyntaxException {
      CommandSourceStack s = c.getSource();
      ServerPlayer p = boite == null ? s.getPlayerOrException() : s.getPlayer();
      ServerLevel l = s.getLevel();
      String nom = StringArgumentType.getString(c, "nom");
      SallesMonde m = SallesMonde.get(l);
      if (m.salle(nom) != null) {
         echec(s, Component.translatableWithFallback("heralisz_bunker.salle.existe", "La salle %s existe déjà (/salle redefinir pour changer sa boîte)", nom));
         return 0;
      }
      Selections.Sel sel = boite == null ? selectionValide(s, p) : bonneTaille(s, boite);
      if (sel == null) return 0;
      String autre = chevauche(m, sel.min(), sel.max(), null);
      if (autre != null) {
         echec(s, Component.translatableWithFallback("heralisz_bunker.salle.chevauche", "La sélection touche la salle %s", autre));
         return 0;
      }
      if (boite != null) charger(l, sel.min(), sel.max());
      Map<BlockPos, AccessLevel> portes = SallesServeur.portesAutour(l, sel.min(), sel.max(), 3);
      AccessLevel niveau = couleur;
      if (niveau == null) {
         java.util.Set<AccessLevel> vues = java.util.EnumSet.noneOf(AccessLevel.class);
         vues.addAll(portes.values());
         if (vues.size() != 1) {
            echec(s, vues.isEmpty()
               ? Component.translatableWithFallback("heralisz_bunker.salle.couleur.aucune",
                  "Aucune porte à carte autour : précise la couleur (/salle creer %s verte|bleue|rouge)", nom)
               : Component.translatableWithFallback("heralisz_bunker.salle.couleur.plusieurs",
                  "Portes de plusieurs couleurs autour : précise la couleur (/salle creer %s verte|bleue|rouge)", nom));
            return 0;
         }
         niveau = vues.iterator().next();
      }
      SallesMonde.Salle x = new SallesMonde.Salle(nom, sel.min(), sel.max(), niveau);
      x.portes.addAll(SallesServeur.portesDeCouleur(portes, niveau));
      x.lootVu = true;
      m.salles.put(nom, x);
      m.setDirty();
      ok(s, Component.translatableWithFallback("heralisz_bunker.salle.creee", "Salle %1$s créée : carte %2$s, %3$s × %4$s × %5$s blocs, %6$s porte(s) liée(s)",
         nom, couleur(niveau), String.valueOf(x.largeurX()), String.valueOf(x.hauteur()), String.valueOf(x.largeurZ()),
         String.valueOf(x.portes.size())).withStyle(ChatFormatting.GREEN));
      if (x.portes.isEmpty()) {
         ok(s, Component.translatableWithFallback("heralisz_bunker.salle.sans_porte",
            "Aucune porte à carte de cette couleur à 3 blocs de la salle : regarde la porte (ou son lecteur) et tape /salle lier %s", nom)
            .withStyle(ChatFormatting.GOLD));
      }
      loot(s, l, x);
      if (p != null) Selections.envoyer(p);
      return 1;
   }

   /**
    * Commande sans joueur sur place (24/12) : les tronçons de la boîte (et de ses portes, 3 blocs autour) sont lus maintenant,
    * sinon aucune porte ni aucun conteneur ne serait trouvé. 100 tronçons au plus ({@link SallesMonde#MAX_LARGEUR}), une fois.
    */
   private static void charger(ServerLevel l, BlockPos a, BlockPos b) {
      for (int cx = (a.getX() - 3) >> 4; cx <= (b.getX() + 3) >> 4; cx++) {
         for (int cz = (a.getZ() - 3) >> 4; cz <= (b.getZ() + 3) >> 4; cz++) l.getChunk(cx, cz);
      }
   }

   /** Déclare la salle à HeraliZ Loot et la remplit ; dit combien de conteneurs y sont. */
   private static void loot(CommandSourceStack s, ServerLevel l, SallesMonde.Salle x) {
      int n = LootSalles.declarer(l, x);
      if (n < 0) {
         ok(s, lootAbsent());
         return;
      }
      int r = LootSalles.recharger(l, x.nom);
      x.rechargeA = -1;
      ok(s, Component.translatableWithFallback("heralisz_bunker.salle.loot.declare",
         "Loot : %1$s conteneur(s) dans la salle, %2$s rempli(s). Il réapparaît %3$s après la sortie du dernier joueur, jamais pendant qu'on est dedans",
         String.valueOf(n), String.valueOf(Math.max(0, r)), duree(KeycardConfig.rechargeTicks(x.niveau))).withStyle(ChatFormatting.GRAY));
   }

   private static int redefinir(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
      CommandSourceStack s = c.getSource();
      ServerPlayer p = s.getPlayerOrException();
      ServerLevel l = p.serverLevel();
      String nom = StringArgumentType.getString(c, "nom");
      SallesMonde m = SallesMonde.get(l);
      SallesMonde.Salle x = m.salle(nom);
      if (x == null) {
         echec(s, inconnue(nom));
         return 0;
      }
      Selections.Sel sel = selectionValide(s, p);
      if (sel == null) return 0;
      String autre = chevauche(m, sel.min(), sel.max(), nom);
      if (autre != null) {
         echec(s, Component.translatableWithFallback("heralisz_bunker.salle.chevauche", "La sélection touche la salle %s", autre));
         return 0;
      }
      x.boite(sel.min(), sel.max());
      x.seuils = null;
      for (BlockPos porte : SallesServeur.portesDeCouleur(SallesServeur.portesAutour(l, x.min, x.max, 3), x.niveau)) {
         if (!x.portes.contains(porte)) x.portes.add(porte);
      }
      m.setDirty();
      ok(s, Component.translatableWithFallback("heralisz_bunker.salle.redefinie", "Salle %1$s : nouvelle boîte %2$s × %3$s × %4$s blocs, %5$s porte(s) liée(s)",
         nom, String.valueOf(x.largeurX()), String.valueOf(x.hauteur()), String.valueOf(x.largeurZ()), String.valueOf(x.portes.size()))
         .withStyle(ChatFormatting.GREEN));
      loot(s, l, x);
      Selections.envoyer(p);
      return 1;
   }

   // ------------------------------------------------------------------------------------------ portes
   private static int lier(CommandContext<CommandSourceStack> c, boolean lier) throws CommandSyntaxException {
      CommandSourceStack s = c.getSource();
      ServerPlayer p = s.getPlayerOrException();
      ServerLevel l = p.serverLevel();
      String nom = StringArgumentType.getString(c, "nom");
      SallesMonde m = SallesMonde.get(l);
      SallesMonde.Salle x = m.salle(nom);
      if (x == null) {
         echec(s, inconnue(nom));
         return 0;
      }
      BlockPos porte = SallesServeur.porteVisee(p);
      if (porte == null) {
         echec(s, Component.translatableWithFallback("heralisz_bunker.salle.porte.aucune",
            "Regarde une porte à carte (ou son lecteur), à 8 blocs au plus"));
         return 0;
      }
      if (lier) {
         if (!x.portes.contains(porte)) x.portes.add(porte);
      } else if (!x.portes.remove(porte)) {
         echec(s, Component.translatableWithFallback("heralisz_bunker.salle.porte.pas_liee", "Cette porte n'est pas liée à la salle %s", nom));
         return 0;
      }
      x.seuils = null;
      m.setDirty();
      if (!lier && l.getBlockEntity(porte) instanceof com.hbm_m.block.entity.doors.DoorBlockEntity d) d.checkRedstonePower();
      ok(s, Component.translatableWithFallback(lier ? "heralisz_bunker.salle.porte.liee" : "heralisz_bunker.salle.porte.deliee",
         lier ? "Porte en %1$s liée à la salle %2$s (%3$s porte(s))" : "Porte en %1$s déliée de la salle %2$s (%3$s porte(s))",
         Selections.coords(porte), nom, String.valueOf(x.portes.size())).withStyle(ChatFormatting.GREEN));
      return 1;
   }

   // ------------------------------------------------------------------------------------------ portes de bunker
   private static final int NOM_BUNKER_MAX = 48;

   private static Component aucunePorte() {
      return Component.translatableWithFallback("heralisz_bunker.bunker.porte.aucune",
         "Regarde une porte (ou un lecteur posé à côté), à 8 blocs au plus");
   }

   private static int bunker(CommandSourceStack s) throws CommandSyntaxException {
      DoorBlockEntity d = SallesServeur.porteQuelconqueVisee(s.getPlayerOrException());
      if (d == null) {
         echec(s, aucunePorte());
         return 0;
      }
      String coords = Selections.coords(d.getBlockPos());
      if (!d.estBunker()) {
         echec(s, Component.translatableWithFallback("heralisz_bunker.bunker.pas_bunker",
            "Porte en %s : porte ordinaire (/salle bunker ajouter [nom] pour en faire une porte de bunker)", coords));
         return 0;
      }
      long reste = d.getBunkerJusqua() - System.currentTimeMillis();
      boolean ouverte = d.getState() == 1 || d.getState() == 3;
      Component etat = !ouverte
         ? Component.translatableWithFallback("heralisz_bunker.bunker.etat.fermee", "fermée").withStyle(ChatFormatting.GREEN)
         : reste > 0
            ? Component.translatableWithFallback("heralisz_bunker.bunker.etat.ouverte_reste", "ouverte, se ferme dans %s", duree(reste / 50))
               .withStyle(ChatFormatting.GOLD)
            : Component.translatableWithFallback("heralisz_bunker.bunker.etat.ouverte", "ouverte").withStyle(ChatFormatting.GOLD);
      int lecteurs = KeycardDoors.lecteursAPortee(d.getLevel(), KeycardDoors.parts(d));
      ok(s, Component.translatableWithFallback("heralisz_bunker.bunker.etat",
         "Porte de bunker en %1$s : %2$s ; %3$s lecteur(s) de carte à côté. Annonce : %4$s",
         coords, etat, String.valueOf(lecteurs), BunkerServeur.annonce(d.getBunker(), BunkerPont.ouvertureMs())));
      return 1;
   }

   private static int bunkerAjouter(CommandSourceStack s, String nom) throws CommandSyntaxException {
      return bunkerAjouter(s, SallesServeur.porteQuelconqueVisee(s.getPlayerOrException()), nom);
   }

   /** /salle bunker porte &lt;x y z&gt; [nom] : la porte dont ce bloc est une pièce (24/12, console et lots de commandes). */
   private static int bunkerPorte(CommandContext<CommandSourceStack> c, String nom) {
      CommandSourceStack s = c.getSource();
      BlockPos pos = BlockPosArgument.getBlockPos(c, "pos");
      ServerLevel l = s.getLevel();
      charger(l, pos, pos);
      BlockPos maitre = SallesServeur.controleur(l, pos);
      if (maitre != null && l.getBlockEntity(maitre) instanceof DoorBlockEntity d) return bunkerAjouter(s, d, nom);
      echec(s, Component.translatableWithFallback("heralisz_bunker.bunker.porte.absente", "Aucune porte en %s", Selections.coords(pos)));
      return 0;
   }

   private static int bunkerAjouter(CommandSourceStack s, @Nullable DoorBlockEntity d, String nom) {
      if (d == null) {
         echec(s, aucunePorte());
         return 0;
      }
      AccessLevel niveau = KeycardDoors.levelOf(d.getBlockState().getBlock());
      if (niveau != null) {
         echec(s, Component.translatableWithFallback("heralisz_bunker.bunker.porte_a_carte",
            "Cette porte s'ouvre déjà avec une carte %s : prends une porte ordinaire (l'écluse à air ronde, par exemple)", couleur(niveau)));
         return 0;
      }
      String n = nom.trim();
      if (n.length() > NOM_BUNKER_MAX) n = n.substring(0, NOM_BUNKER_MAX).trim();
      d.setBunker(n);
      long ms = BunkerPont.ouvertureMs();
      ok(s, Component.translatableWithFallback("heralisz_bunker.bunker.ajoutee",
         "Porte en %1$s : porte de bunker. Elle ne s'ouvre plus qu'avec un lecteur de carte posé à 2 blocs au plus, puis reste ouverte %2$s min. Annonce : %3$s",
         Selections.coords(d.getBlockPos()), String.valueOf(ms / 60_000L), BunkerServeur.annonce(n, ms)).withStyle(ChatFormatting.GREEN));
      int lecteurs = KeycardDoors.lecteursAPortee(d.getLevel(), KeycardDoors.parts(d));
      if (lecteurs < 2) {
         ok(s, Component.translatableWithFallback("heralisz_bunker.bunker.lecteurs",
            "%s lecteur(s) de carte à côté : pose-en un dehors et un dedans, à 2 blocs au plus de la porte (couleur du lecteur = carte qu'il faut)",
            String.valueOf(lecteurs)).withStyle(ChatFormatting.YELLOW));
      }
      return 1;
   }

   private static int bunkerRetirer(CommandSourceStack s) throws CommandSyntaxException {
      DoorBlockEntity d = SallesServeur.porteQuelconqueVisee(s.getPlayerOrException());
      if (d == null) {
         echec(s, aucunePorte());
         return 0;
      }
      String coords = Selections.coords(d.getBlockPos());
      if (!d.estBunker()) {
         echec(s, Component.translatableWithFallback("heralisz_bunker.bunker.pas_bunker",
            "Porte en %s : porte ordinaire (/salle bunker ajouter [nom] pour en faire une porte de bunker)", coords));
         return 0;
      }
      d.setBunker(null);
      ok(s, Component.translatableWithFallback("heralisz_bunker.bunker.retiree", "Porte en %s : redevenue une porte ordinaire", coords)
         .withStyle(ChatFormatting.GREEN));
      return 1;
   }

   // ------------------------------------------------------------------------------------------ état
   private static Component etat(ServerLevel l, SallesMonde.Salle x) {
      long now = l.getGameTime();
      MutableComponent e;
      if (x.occupants > 0) {
         e = Component.translatableWithFallback("heralisz_bunker.salle.etat.occupee", "occupée (%s joueur(s)), loot bloqué",
            String.valueOf(x.occupants)).withStyle(ChatFormatting.RED);
      } else if (x.rechargeA >= 0) {
         e = Component.translatableWithFallback("heralisz_bunker.salle.etat.recharge", "vide, loot dans %s", duree(x.rechargeA - now))
            .withStyle(ChatFormatting.YELLOW);
      } else {
         e = Component.translatableWithFallback("heralisz_bunker.salle.etat.prete", "vide, loot en place").withStyle(ChatFormatting.GREEN);
      }
      int[] lo = LootSalles.etat(l, x.nom);
      if (lo != null) {
         e.append(Component.translatableWithFallback("heralisz_bunker.salle.etat.loot", " ; %1$s/%2$s conteneur(s) remplis (%3$s déjà ouverts)",
            String.valueOf(lo[1]), String.valueOf(lo[0]), String.valueOf(lo[2])).withStyle(ChatFormatting.GRAY));
      }
      if (x.tenue) e.append(Component.translatableWithFallback("heralisz_bunker.salle.etat.ouverte", " ; porte tenue ouverte")
         .withStyle(ChatFormatting.GRAY));
      return e;
   }

   private static int liste(CommandSourceStack s) {
      ServerLevel l = s.getLevel();
      SallesMonde m = SallesMonde.get(l);
      if (m.salles.isEmpty()) {
         ok(s, Component.translatableWithFallback("heralisz_bunker.salle.liste.vide",
            "Aucune salle à carte dans ce monde (/salle baguette pour en délimiter une)"));
         return 0;
      }
      ok(s, Component.translatableWithFallback("heralisz_bunker.salle.liste.titre", "%1$s salle(s) à carte (%2$s)",
         String.valueOf(m.salles.size()), l.dimension().location().toString()).withStyle(ChatFormatting.GOLD));
      for (SallesMonde.Salle x : m.salles.values()) {
         MutableComponent ligne = Component.literal(x.nom).withStyle(st -> st.withColor(ChatFormatting.YELLOW)
            .withClickEvent(new ClickEvent(ClickEvent.Action.SUGGEST_COMMAND, "/salle voir " + x.nom)));
         ligne.append(Component.literal(" — ").withStyle(ChatFormatting.GRAY)).append(couleur(x.niveau))
            .append(Component.literal(" — ").withStyle(ChatFormatting.GRAY)).append(etat(l, x))
            // 17/11 : où elle est (coins de sa boîte), pour la retrouver depuis la console
            .append(Component.literal(" — " + x.min.getX() + " " + x.min.getY() + " " + x.min.getZ() + " → "
               + x.max.getX() + " " + x.max.getY() + " " + x.max.getZ()).withStyle(ChatFormatting.GRAY));
         ok(s, ligne);
      }
      return m.salles.size();
   }

   private static int voir(CommandSourceStack s, @Nullable String nom) throws CommandSyntaxException {
      ServerPlayer p = s.getPlayerOrException();
      ServerLevel l = p.serverLevel();
      SallesMonde m = SallesMonde.get(l);
      SallesMonde.Salle x = nom != null ? m.salle(nom) : m.salleA(p.getX(), p.getY(), p.getZ());
      if (x == null) {
         echec(s, nom != null ? inconnue(nom) : Component.translatableWithFallback("heralisz_bunker.salle.voir.hors",
            "Tu n'es dans aucune salle : /salle voir <nom>"));
         return 0;
      }
      ok(s, Component.translatableWithFallback("heralisz_bunker.salle.voir.titre", "Salle %1$s — carte %2$s", x.nom, couleur(x.niveau))
         .withStyle(ChatFormatting.GOLD));
      ok(s, Component.translatableWithFallback("heralisz_bunker.salle.voir.boite", "Boîte : de %1$s à %2$s (%3$s × %4$s × %5$s blocs)",
         Selections.coords(x.min), Selections.coords(x.max), String.valueOf(x.largeurX()), String.valueOf(x.hauteur()),
         String.valueOf(x.largeurZ())));
      List<BlockPos> portes = x.portes;
      MutableComponent lp = Component.translatableWithFallback("heralisz_bunker.salle.voir.portes", "Portes liées : %s", String.valueOf(portes.size()));
      for (BlockPos b : portes) {
         lp.append(" ").append(Component.literal("[" + Selections.coords(b) + "]").withStyle(st -> st.withColor(ChatFormatting.AQUA)
            .withClickEvent(new ClickEvent(ClickEvent.Action.SUGGEST_COMMAND, "/tp @s " + b.getX() + " " + (b.getY() + 1) + " " + b.getZ()))));
      }
      ok(s, lp);
      ok(s, Component.translatableWithFallback("heralisz_bunker.salle.voir.etat", "État : %s", etat(l, x)));
      Selections.montrer(p, x);
      return 1;
   }

   // ------------------------------------------------------------------------------------------ loot, retrait
   private static int recharger(CommandContext<CommandSourceStack> c) {
      CommandSourceStack s = c.getSource();
      ServerLevel l = s.getLevel();
      String nom = StringArgumentType.getString(c, "nom");
      SallesMonde m = SallesMonde.get(l);
      SallesMonde.Salle x = m.salle(nom);
      if (x == null) {
         echec(s, inconnue(nom));
         return 0;
      }
      if (LootSalles.etat(l, nom) == null) LootSalles.declarer(l, x);
      int r = LootSalles.recharger(l, nom);
      if (r < 0) {
         ok(s, lootAbsent());
         return 0;
      }
      x.rechargeA = -1;
      m.setDirty();
      ok(s, Component.translatableWithFallback("heralisz_bunker.salle.rechargee", "Salle %1$s : %2$s conteneur(s) remplis à neuf",
         nom, String.valueOf(r)).withStyle(ChatFormatting.GREEN));
      return r;
   }

   private static int retirer(CommandContext<CommandSourceStack> c) {
      CommandSourceStack s = c.getSource();
      ServerLevel l = s.getLevel();
      String nom = StringArgumentType.getString(c, "nom");
      SallesMonde m = SallesMonde.get(l);
      SallesMonde.Salle x = m.salles.remove(nom);
      if (x == null) {
         echec(s, inconnue(nom));
         return 0;
      }
      m.setDirty();
      x.tenue = false;
      SallesMonde.notifier(l, x);                                   // ses portes reprennent le simple signal du lecteur
      LootSalles.retirer(l, nom);
      ok(s, Component.translatableWithFallback("heralisz_bunker.salle.retiree",
         "Salle %s retirée : ses conteneurs reprennent la rotation habituelle du loot", nom).withStyle(ChatFormatting.GREEN));
      return 1;
   }
}
