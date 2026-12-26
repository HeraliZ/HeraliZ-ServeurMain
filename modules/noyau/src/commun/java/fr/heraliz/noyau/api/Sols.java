package fr.heraliz.noyau.api;

import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.BiConsumer;
import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.block.state.properties.Property;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Le sol de la carte (24/12, nouvelle île) : ses collines et ses routes en pente sont faites de blocs en couches de 1/8 de
 * bloc ({@code heraliz_decors:couche_herbe}, {@code couche_asphalte}…, propriété {@code niveau} de 1 à 8 ; la neige de
 * Minecraft en montagne), posés sur un bloc plein. Le jeu lit partout le sol par cases entières (cartes des hauteurs, « le bloc sous les pieds »…) : sur une couche, le
 * vrai sol est jusqu'à 7/8 de bloc plus bas. Ici, les questions que tous nos mods se posent, avec une seule réponse.
 * <p>Une couche est reconnue par l'étiquette {@link #COUCHES} (rien à changer ici pour en ajouter une) et sa hauteur par sa
 * forme de collision. Sans HeraliZ Décors, l'étiquette est vide : rien ne change nulle part.
 * <p>Classe lue par d'autres mods : ne pas la renommer, ni ses méthodes.
 */
public final class Sols {
   /** Toutes les couches de sol ({@code data/heraliz_decors/tags/blocks/couches.json}). */
   public static final TagKey<Block> COUCHES = BlockTags.create(new ResourceLocation("heraliz_decors", "couches"));
   /** Sols naturels de la carte, blocs pleins et couches ({@code sols_naturels.json}) : herbe, terre, sable, roche, neige. */
   public static final TagKey<Block> NATURELS = BlockTags.create(new ResourceLocation("heraliz_decors", "sols_naturels"));
   /** Arbres modelés de la nouvelle île ({@code heraliz_decors:arbre_*}) : un seul bloc par arbre, tronc et couronne ensemble. */
   public static final TagKey<Block> ARBRES = BlockTags.create(new ResourceLocation("heraliz_decors", "arbres"));

   private Sols() {
   }

   /**
    * Couche de sol qui ne remplit pas sa case (niveau 1 à 7) : on se tient DANS sa case, et ce qu'on construit prend sa place
    * au lieu de se poser dessus. Un niveau 8 est un bloc plein comme un autre (faux).
    */
   public static boolean couche(BlockState s) {
      return s.is(COUCHES) && hauteur(s) < 1.0;
   }

   /**
    * Feuillage que l'on traverse (24/12) : couronne d'un arbre modelé, palmes. Dessiné, mais sans corps : il ne gêne ni une
    * construction, ni une arrivée, ni une caisse, qui prennent sa place. Faux pour un tronc et pour les feuilles de Minecraft
    * (pleines).
    */
   public static boolean feuillage(BlockState s) {
      return (s.is(ARBRES) || s.is(BlockTags.LEAVES)) && s.getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO).isEmpty();
   }

   /**
    * Terrain naturel (24/12) : herbe, terre, sable, neige, roche, plein ou en couche ; jamais une route, un bâtiment, un arbre ni de l'eau. Une fondation
    * peut l'entailler d'un bloc, et il revient quand elle s'en va.
    */
   public static boolean naturel(BlockState s) {
      return s.is(NATURELS) && s.getFluidState().isEmpty() && !s.is(ARBRES) && !s.hasBlockEntity();
   }

   /** Souche d'un arbre abattu (nom figé de HeraliZ Décors). */
   public static boolean souche(BlockState s) {
      return BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath().startsWith("arbre_souche_");
   }

   /** Souche laissée par un abattage : l'arbre repousse ailleurs. Faux pour une souche du décor, qui reste. */
   public static boolean soucheAbattue(BlockState s) {
      return souche(s) && s.getValues().entrySet().stream().noneMatch(e -> e.getKey().getName().equals("decor") && Boolean.TRUE.equals(e.getValue()));
   }

   /** Rocher, tronc couché ou arbre géant du décor (noms figés de HeraliZ Décors) : ni la hache ni la pioche ne l'enlèvent. */
   public static boolean decor(BlockState s) {
      ResourceLocation id = BuiltInRegistries.BLOCK.getKey(s.getBlock());
      String n = id.getPath();
      return n.startsWith("arbre_") && id.getNamespace().equals("heraliz_decors") && (n.startsWith("arbre_rocher") || n.startsWith("arbre_tronc_couche") || n.startsWith("arbre_geant"))
            && !s.getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO).isEmpty();
   }

   /** Buissons, arbustes et fourrés des sous-bois (noms figés de HeraliZ Décors, 26/12). */
   private static final String[] BUISSONS = {"arbre_buisson", "arbre_arbuste", "arbre_noisetier", "arbre_ronce", "arbre_houx", "arbre_jeune_sapin", "arbre_fougere", "arbre_haie", "arbre_fourre"};

   /** Buisson ou fourré modelé : une forme d'arbre qui ne se coupe pas et que l'on traverse. */
   public static boolean buisson(BlockState s) {
      if (!s.is(ARBRES)) {
         return false;
      }
      String n = BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();
      for (String b : BUISSONS) {
         if (n.startsWith(b)) {
            return true;
         }
      }
      return false;
   }

   /** Couche de sol qui ressemble à un bloc plein du terrain ({@code heraliz_decors:couche_<sol>}). */
   private static final Map<String, String> EN_COUCHE = Map.ofEntries(Map.entry("grass_block", "herbe"), Map.entry("moss_block", "herbe"), Map.entry("podzol", "litiere"),
         Map.entry("litiere", "litiere"), Map.entry("mousse_sol", "mousse"), Map.entry("sand", "sable"), Map.entry("sandstone", "sable"), Map.entry("sable_tasse", "sable_tasse"),
         Map.entry("gravel", "gravier"), Map.entry("snow_block", "neige"), Map.entry("neige_tassee", "neige"), Map.entry("dirt", "terre"), Map.entry("coarse_dirt", "terre"),
         Map.entry("rooted_dirt", "terre"), Map.entry("mud", "terre"), Map.entry("packed_mud", "terre"), Map.entry("dirt_path", "terre"));

   /**
    * Le même sol, qui ne dépasse pas la hauteur {@code max} (0 à 1) de sa case : ce qu'on voit d'un terrain entaillé au bord d'une fondation. Un bloc plein
    * devient la couche qui lui ressemble ; null si rien ne reste.
    */
   @Nullable
   public static BlockState abaisse(BlockState s, double max) {
      int n = (int) Math.floor(max * 8.0 + 1.0E-6);
      if (n < 1) {
         return null;
      }
      BlockState c = s;
      if (!s.is(COUCHES)) {
         String nom = BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();
         c = BuiltInRegistries.BLOCK.get(new ResourceLocation("heraliz_decors", "couche_" + EN_COUCHE.getOrDefault(nom, "roche"))).defaultBlockState();
      }
      Property<?> p = c.getBlock().getStateDefinition().getProperty("niveau");
      if (p == null) {
         p = c.getBlock().getStateDefinition().getProperty("layers");
      }
      return !(p instanceof IntegerProperty niveau) ? null : c.setValue(niveau, s.is(COUCHES) ? Math.min(n, s.getValue(niveau)) : Math.min(n, 8));
   }

   /** Case où l'on peut poser quelque chose : air, herbes et fleurs, feuillage que l'on traverse ({@link #feuillage}). */
   public static boolean libre(BlockState s) {
      return s.isAir() || s.canBeReplaced() || feuillage(s);
   }

   /** Hauteur (0 à 1) du dessus d'une couche, lue dans sa forme ; 0 pour un bloc sans collision. */
   public static double hauteur(BlockState s) {
      VoxelShape f = s.getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
      return f.isEmpty() ? 0.0 : f.max(Direction.Axis.Y);
   }

   /**
    * Le dessus de ce bloc (forme de collision) est-il assez large pour qu'un corps y tienne ? Non pour un tronc de palmier, un
    * poteau ou un lampadaire : les cartes des hauteurs les comptent comme du sol, et on se retrouverait perché dessus.
    */
   public static boolean assezLarge(VoxelShape forme) {
      return !forme.isEmpty() && forme.max(Direction.Axis.X) - forme.min(Direction.Axis.X) >= 0.6
         && forme.max(Direction.Axis.Z) - forme.min(Direction.Axis.Z) >= 0.6;
   }

   /**
    * Vrai dessus du sol de la colonne (x, z), d'après la case {@code y} rendue par une carte des hauteurs (la première libre
    * au-dessus du sol) : le dessus de la couche, de la dalle ou du chemin qui la porte ; {@code y} pour un bloc plein, l'eau ou
    * une plante. Deux blocs lus, dans un tronçon que l'appelant vient de lire.
    */
   public static double dessus(BlockGetter l, int x, int y, int z) {
      BlockPos p = new BlockPos(x, y, z);
      BlockState ici = l.getBlockState(p);
      if (ici.is(COUCHES)) {
         return y + hauteur(ici);   // couche si basse que la carte des hauteurs ne la compte pas
      }
      BlockPos sous = p.below();
      VoxelShape f = l.getBlockState(sous).getCollisionShape(l, sous);
      return f.isEmpty() ? y : y - 1 + Math.min(1.0, f.max(Direction.Axis.Y));
   }

   /**
    * Part de sa case (0 à 1) que remplit à l'œil le bloc de sol {@code s} : pour poser à plat dessus ce qu'on dessine au sol
    * (bords de zones, cercles). 1 pour un bloc plein, l'eau ou un bloc sans contour.
    */
   public static double hautVisible(BlockGetter l, BlockPos p, BlockState s) {
      if (!s.getFluidState().isEmpty()) {
         return 1.0;
      }
      VoxelShape f = s.getShape(l, p);
      return f.isEmpty() ? 1.0 : Math.min(1.0, f.max(Direction.Axis.Y));
   }

   /**
    * Décalage de hauteur qui pose {@code boite} (le corps de {@code e}, ou de personne) sur le sol juste dessous ou juste
    * dessus : en descendant de {@code haut} blocs au-dessus de sa place à {@code bas} blocs dessous. NaN : rien ne la porte à
    * cette hauteur, ou pas la place. Même calcul que les pas d'un joueur (collisions du jeu), pour viser juste sur une pente.
    */
   public static double poser(Level l, @Nullable Entity e, AABB boite, double haut, double bas) {
      double depart = haut;
      AABB b = boite.move(0.0, depart, 0.0);
      if (!l.noCollision(e, b)) {
         depart = 0.0;   // plafond bas : depuis sa place
         b = boite;
         if (!l.noCollision(e, b)) {
            return Double.NaN;
         }
      }
      double chute = depart + bas + 1.0E-4;
      double dy = Entity.collideBoundingBox(e, new Vec3(0.0, -chute, 0.0), b, l, List.of()).y;
      return dy <= -chute + 1.0E-6 ? Double.NaN : depart + dy;
   }

   private static volatile BiConsumer<ServerLevel, BlockPos> socle;

   /** Partie serveur du noyau, au chargement ({@code serveur/sols/Socles}). */
   public static void brancher(BiConsumer<ServerLevel, BlockPos> travail) {
      socle = travail;
   }

   /**
    * Un objet qui remplit sa case (coffre d'une épave, caisse, drapeau) vient d'être posé au-dessus de {@code sous} : si c'est
    * une couche de sol, elle devient pleine tant qu'il est là (sinon il flotte jusqu'à 7/8 de bloc au-dessus d'une pente), puis
    * reprend son niveau d'elle-même quand il s'en va. Rien pour un autre bloc. Serveur seulement.
    */
   public static void combler(ServerLevel l, BlockPos sous) {
      BiConsumer<ServerLevel, BlockPos> t = socle;
      if (t != null) {
         t.accept(l, sous);
      }
   }

   /**
    * La même couche sans la plante qui pousse dessus ({@code heraliz_decors:couche_touffe[niveau, sol, plante]} -> couche de
    * {@code sol}, même niveau) : ce qu'on voit d'une couche gardée sous une base (sinon l'herbe traverse le plancher).
    * {@code s} lui-même pour toute autre.
    */
   public static BlockState nue(BlockState s) {
      return s.getBlock().getStateDefinition().getProperty("plante") == null || !s.is(COUCHES) ? s : NUES.computeIfAbsent(s, Sols::sansPlante);
   }

   /** Couches sans leur plante, déjà cherchées (64 états au plus) : lu à chaque pas au bord d'une base. */
   private static final Map<BlockState, BlockState> NUES = new ConcurrentHashMap<>();

   private static BlockState sansPlante(BlockState s) {
      Property<?> sol = s.getBlock().getStateDefinition().getProperty("sol");
      if (sol == null) {
         return s;
      }
      Block b = BuiltInRegistries.BLOCK.get(new ResourceLocation("heraliz_decors", "couche_" + s.getValue(sol).toString().toLowerCase(Locale.ROOT)));
      Property<?> n = b.getStateDefinition().getProperty("niveau"), ici = s.getBlock().getStateDefinition().getProperty("niveau");
      return n instanceof IntegerProperty a && ici instanceof IntegerProperty c ? b.defaultBlockState().setValue(a, s.getValue(c)) : s;
   }

   /** La même couche, pleine (niveau 8, neige : 8 couches) ; {@code s} lui-même si ce n'est pas une couche. */
   public static BlockState pleine(BlockState s) {
      if (!couche(s)) {
         return s;
      }
      Property<?> p = s.getBlock().getStateDefinition().getProperty("niveau");
      if (p == null) {
         p = s.getBlock().getStateDefinition().getProperty("layers");   // neige de Minecraft
      }
      if (!(p instanceof IntegerProperty niveau)) {
         return s;
      }
      int max = 0;
      for (int v : niveau.getPossibleValues()) {
         max = Math.max(max, v);
      }
      return s.setValue(niveau, max);
   }
}
