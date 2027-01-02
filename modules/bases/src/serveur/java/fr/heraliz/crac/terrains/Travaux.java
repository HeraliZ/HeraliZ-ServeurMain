package fr.heraliz.crac.terrains;

import fr.heraliz.crac.Crac;
import fr.heraliz.crac.block.entity.CoeurClanBlockEntity;
import fr.heraliz.noyau.api.Troncons;
import java.util.HashSet;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Clearable;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.decoration.HangingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.Property;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.level.ChunkEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber;
import net.minecraftforge.registries.ForgeRegistries;
import org.jetbrains.annotations.Nullable;

/**
 * Met le monde à l'image de la sauvegarde ({@link Composition}), terrain par terrain, un petit morceau à chaque tick : chaque
 * case est comparée, seules les différentes changent. Rien n'est noté de l'avancement, et rien n'a besoin de l'être : chaque
 * terrain déjà bâti est comparé en entier à son premier chargement après un démarrage, donc un arrêt ou un plantage en
 * pleine pose se termine tout seul. Aucun contenu ne passe par ici (les meubles vivent dans {@link BaseClan}).
 * <p>Sans travail en attente, le tick sort tout de suite ; un terrain pas chargé attend le chargement de ses tronçons.
 */
@EventBusSubscriber(modid = "crac")
public final class Travaux {
    /** Temps au plus par tick, tous terrains ensemble. */
    private static final long BUDGET_NS = 5_000_000L;
    /** Blocs changés au plus par tick et par terrain : le bâtiment monte à vue, et les joueurs n'ont pas tout d'un coup. */
    private static final int CHANGES = 500;
    private static final int DRAPEAUX = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS;
    /** Cases d'un terrain à regarder. */
    private static int cases() {
        return Terrain.cote() * Terrain.cote() * (Composition.HAUT + 1);
    }

    private static final ResourceLocation CORPS = new ResourceLocation("heralisz_utils", "corps");

    private static final class Travail {
        @Nullable
        Composition cible;
        int i;
        int changes;
        /** Case laissée telle quelle (corps d'un joueur avec ses affaires) : le terrain est revu plus tard. */
        boolean laisse;
        boolean encore;
    }

    /** En cours ou prêts (tronçons chargés). */
    private static final Map<String, Travail> FILE = new LinkedHashMap<>();
    /** Terrains à mettre à jour dès que leurs tronçons sont chargés. */
    private static final Set<String> ATTENTE = new HashSet<>();
    /** Terrains comparés depuis le démarrage. */
    private static final Set<String> VUS = new HashSet<>();
    /** Terrains avec un corps au milieu : revus chaque minute. */
    private static final Set<String> A_REVOIR = new HashSet<>();
    private static int ticks;
    /** Essais automatiques : le serveur « s'arrête » après tant de blocs changés (-1 : jamais). */
    static int arretApres = -1;

    private Travaux() {
    }

    /** Le terrain est à remettre à l'image de la sauvegarde (achat, déménagement, réparation…). */
    static void demander(ServerLevel level, Terrain t) {
        TerrainsDonnees d = TerrainsDonnees.get(level.getServer());
        if (d.batis.add(t.id())) {
            d.setDirty();
        }
        Batiments3D.change(level.getServer(), t);
        Travail w = FILE.get(t.id());
        if (w != null) {
            w.encore = true;
        } else if (charge(level, t)) {
            FILE.put(t.id(), new Travail());
        } else {
            attendre(level, t);
        }
    }

    /** Pas tout chargé : gardé à l'œil si un morceau l'est, sinon repris au chargement ({@link #chargement}). */
    private static void attendre(ServerLevel level, Terrain t) {
        VUS.remove(t.id());
        if (enPartie(level, t)) {
            ATTENTE.add(t.id());
        } else {
            ATTENTE.remove(t.id());
        }
    }

    private static boolean enPartie(ServerLevel level, Terrain t) {
        BlockPos c = t.centre();
        for (int cx = (c.getX() - Terrain.rayon()) >> 4; cx <= (c.getX() + Terrain.rayon()) >> 4; cx++) {
            for (int cz = (c.getZ() - Terrain.rayon()) >> 4; cz <= (c.getZ() + Terrain.rayon()) >> 4; cz++) {
                if (Troncons.pret(level, cx, cz) != null) {
                    return true;
                }
            }
        }
        return false;
    }

    /** Serveur démarré : les terrains des tronçons déjà chargés (avant que la liste soit lue) sont comparés aussi. */
    static void demarrer(ServerLevel level) {
        for (Terrain t : ListeTerrains.get().tous()) {
            if (!VUS.contains(t.id()) && !FILE.containsKey(t.id())) {
                attendre(level, t);
            }
        }
    }

    /** Des blocs de ce terrain sont en train de changer (ou vont changer) : ce qu'on y lit ne veut rien dire. */
    public static boolean enCours(Level level, BlockPos pos) {
        if (FILE.isEmpty() && ATTENTE.isEmpty() || level.dimension() != Level.OVERWORLD) {
            return false;
        }
        Terrain t = ListeTerrains.get().a(pos.getX(), pos.getY(), pos.getZ());
        return t != null && enCours(t.id());
    }

    static boolean enCours(String terrain) {
        return FILE.containsKey(terrain) || ATTENTE.contains(terrain);
    }

    static boolean charge(ServerLevel level, Terrain t) {
        BlockPos c = t.centre();
        return Troncons.zone(level, c.getX() - Terrain.rayon(), c.getZ() - Terrain.rayon(), c.getX() + Terrain.rayon(), c.getZ() + Terrain.rayon());
    }

    @SubscribeEvent
    public static void chargement(ChunkEvent.Load e) {
        if (!Systeme.terrains() || !(e.getLevel() instanceof ServerLevel level) || level.dimension() != Level.OVERWORLD) {
            return;
        }
        ChunkPos c = e.getChunk().getPos();
        for (Terrain t : ListeTerrains.get().duTroncon(c.x, c.z)) {
            if (!VUS.contains(t.id()) && !FILE.containsKey(t.id())) {
                ATTENTE.add(t.id());   // comparé dès que tous ses tronçons sont là
            }
        }
    }

    @SubscribeEvent
    public static void tick(TickEvent.ServerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || FILE.isEmpty() && ATTENTE.isEmpty() && A_REVOIR.isEmpty()) {
            return;
        }
        ServerLevel level = e.getServer().getLevel(Level.OVERWORLD);
        if (level == null) {
            return;
        }
        ticks++;
        if (ticks % 1200 == 0 && !A_REVOIR.isEmpty()) {
            ATTENTE.addAll(A_REVOIR);
            A_REVOIR.clear();
        }
        if (ticks % 10 == 0 && !ATTENTE.isEmpty()) {
            for (Iterator<String> it = ATTENTE.iterator(); it.hasNext(); ) {
                Terrain t = ListeTerrains.get().terrain(it.next());
                if (t == null || !enPartie(level, t)) {
                    it.remove();   // déchargé : son prochain chargement le remettra là
                } else if (charge(level, t)) {
                    it.remove();
                    FILE.putIfAbsent(t.id(), new Travail());
                }
            }
        }
        if (!FILE.isEmpty()) {
            avancer(level, System.nanoTime() + BUDGET_NS, CHANGES);
        }
    }

    private static void avancer(ServerLevel level, long fin, int changes) {
        for (Iterator<Map.Entry<String, Travail>> it = FILE.entrySet().iterator(); it.hasNext(); ) {
            Map.Entry<String, Travail> x = it.next();
            Terrain t = ListeTerrains.get().terrain(x.getKey());
            if (t == null) {
                it.remove();
                continue;
            }
            if (!charge(level, t)) {
                it.remove();   // plus personne autour : repris au prochain chargement
                attendre(level, t);
                continue;
            }
            Travail w = x.getValue();
            if (w.encore) {
                w.encore = false;
                w.cible = null;   // la base a changé depuis : on repart de la sauvegarde d'aujourd'hui
            }
            try {
                if (!morceau(level, t, w, fin, changes)) {
                    return;
                }
            } catch (RuntimeException ex) {
                Crac.LOGGER.error("[CRac terrains] travaux du terrain « {} » arrêtés par une erreur", t.id(), ex);
            }
            it.remove();
            finir(level, t, w);
            if (System.nanoTime() > fin) {
                return;
            }
        }
    }

    /** Vrai quand le terrain est entièrement comparé. */
    private static boolean morceau(ServerLevel level, Terrain t, Travail w, long fin, int changes) {
        if (w.cible == null) {
            if (!TerrainsDonnees.get(level.getServer()).batis.contains(t.id())) {
                pancarte(level, t);   // terrain de l'île jamais pris : il reste comme l'île l'a fait
                return true;
            }
            w.cible = Composition.faire(level, t);
            w.i = 0;
            w.laisse = false;
            if (w.cible == null) {
                return true;   // dessin manquant : déjà dit dans la console, rien n'est touché
            }
        }
        ecarter(level, t, w.cible);
        int n = 0;
        for (; w.i < cases(); w.i++) {
            if (n >= changes || (w.i & 127) == 0 && System.nanoTime() > fin) {
                return false;
            }
            if (arretApres >= 0 && w.changes >= arretApres) {
                return false;
            }
            int y = w.i / (Terrain.cote() * Terrain.cote()), r = w.i % (Terrain.cote() * Terrain.cote());
            int x = r % Terrain.cote(), z = r / Terrain.cote();
            BlockPos pos = t.monde(x, y, z);
            BlockState la = level.getBlockState(pos), voulu = w.cible.voulu(x, y, z, la);
            if (pareil(la, voulu)) {
                continue;
            }
            if (CORPS.equals(ForgeRegistries.BLOCKS.getKey(la.getBlock()))) {
                w.laisse = true;
                continue;
            }
            BlockEntity be = la.hasBlockEntity() ? level.getBlockEntity(pos) : null;
            if (be != null) {
                Clearable.tryClear(be);   // décor de la carte avec du butin : rien ne tombe
            }
            level.setBlock(pos, voulu, DRAPEAUX);
            n++;
            w.changes++;
        }
        return true;
    }

    private static void finir(ServerLevel level, Terrain t, Travail w) {
        VUS.add(t.id());
        if (w.laisse) {
            A_REVOIR.add(t.id());
        }
        if (w.cible == null) {
            return;
        }
        if (w.cible.coeur != null && level.getBlockEntity(w.cible.coeur) instanceof CoeurClanBlockEntity be) {
            be.setGroupe(w.cible.groupe);
        }
        if (w.changes > 0) {
            Crac.LOGGER.info("[CRac terrains] terrain « {} » : {} bloc(s) changé(s)", t.id(), w.changes);
        }
    }

    /** Terrain de l'île encore libre, jamais bâti par le mod : seulement sa pancarte, si elle manque. */
    private static void pancarte(ServerLevel level, Terrain t) {
        PlanTerrain p = PlanTerrain.get(level.getServer(), (BaseClan) null);
        if (p == null) {
            return;
        }
        for (PlanTerrain.Plan x : p.plans) {
            GrandBloc b = ContenuTerrains.PANNEAU.get();
            for (int i = 0; i < b.largeur; i++) {
                for (int j = 0; j < b.hauteur; j++) {
                    BlockPos pos = t.monde(GrandBloc.cellule(x.pos(), x.face(), i, j));
                    BlockState s = b.etat(x.face(), i == 0 && j == 0).rotate(t.rotation());
                    if (level.getBlockState(pos) != s) {
                        level.setBlock(pos, s, DRAPEAUX);
                    }
                }
            }
        }
    }

    /**
     * Le même bloc, à ce qui bouge tout seul près : porte ouverte, lampe allumée, courant, neige sur l'herbe. Une herbe
     * devenue terre sous un plancher compte aussi.
     */
    private static boolean pareil(BlockState la, BlockState voulu) {
        if (la == voulu) {
            return true;
        }
        if (la.getBlock() != voulu.getBlock()) {
            return la.isAir() && voulu.isAir() || la.is(Blocks.DIRT) && voulu.is(Blocks.GRASS_BLOCK);
        }
        for (Property<?> p : la.getProperties()) {
            if (p != BlockStateProperties.OPEN && p != BlockStateProperties.POWERED && p != BlockStateProperties.LIT && p != BlockStateProperties.SNOWY
                && !la.getValue(p).equals(voulu.getValue(p))) {
                return false;
            }
        }
        return true;
    }

    // ---------------------------------------------------------------------------------------------- joueurs

    /**
     * Un terrain vide vient d'être pris (02/01) : ce qui traînait dessus (cadavre, véhicule, zombie) est posé dehors, à côté du chemin. Un
     * cadavre enfermé dans la maison d'un clan serait perdu pour son propriétaire.
     */
    static void deblayer(ServerLevel level, Terrain t) {
        if (charge(level, t)) {
            int n = 0;
            for (Entity e : restes(level, t)) {
                poserDehors(level, t, e, n++);
            }
        }
    }

    /** Ce qui n'est ni un joueur, ni conduit par lui, ni un objet au sol, ni un projectile. */
    private static List<Entity> restes(ServerLevel level, Terrain t) {
        BlockPos c = t.centre();
        return level.getEntities((Entity) null, new AABB(c.offset(-Terrain.rayon(), 0, -Terrain.rayon()), c.offset(Terrain.rayon() + 1, Composition.HAUT, Terrain.rayon() + 1)),
            e -> !(e instanceof Player) && !(e instanceof ItemEntity) && !(e instanceof Projectile) && !e.isPassenger() && !e.hasExactlyOnePlayerPassenger()
                && !(e instanceof HangingEntity));
    }

    private static void poserDehors(ServerLevel level, Terrain t, Entity e, int n) {
        BlockPos d = t.monde(Terrain.rayon() + (n % 2 == 0 ? 6 : -6) + n / 2 % 3 * (n % 2 == 0 ? 3 : -3), 1, Terrain.cote() + 5 + n / 6 * 3);
        int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, d.getX(), d.getZ());
        e.teleportTo(d.getX() + 0.5, Math.abs(y - d.getY()) <= 12 ? y : d.getY(), d.getZ() + 0.5);
    }

    /** Un joueur, un véhicule ou un cadavre qui serait pris dans un futur mur est posé devant l'entrée du terrain. */
    private static void ecarter(ServerLevel level, Terrain t, Composition cible) {
        for (ServerPlayer p : level.players()) {
            if (t.contient(p.getBlockX(), p.getBlockY(), p.getBlockZ()) && !p.isSpectator() && gene(level, t, cible, p)) {
                sortir(level, t, p);
            }
        }
        int n = 0;
        for (Entity e : restes(level, t)) {
            if (gene(level, t, cible, e)) {
                poserDehors(level, t, e, n++);
            }
        }
    }

    private static boolean gene(ServerLevel level, Terrain t, Composition cible, Entity p) {
        for (BlockPos pos : BlockPos.betweenClosed(BlockPos.containing(p.getBoundingBox().minX, p.getY() + 0.01, p.getBoundingBox().minZ),
            BlockPos.containing(p.getBoundingBox().maxX, p.getBoundingBox().maxY, p.getBoundingBox().maxZ))) {
            BlockPos l = t.local(pos);
            BlockState s = l.getY() < 0 ? null : cible.blocs.get(l.asLong());
            if (s != null && !(s.getBlock() instanceof LimiteBlock) && !s.getCollisionShape(level, pos).isEmpty()
                && s.getCollisionShape(level, pos).move(pos.getX(), pos.getY(), pos.getZ()).bounds().intersects(p.getBoundingBox())) {
                return true;
            }
        }
        return false;
    }

    /** Devant l'entrée, trois blocs dehors, au sol. */
    static Vec3 dehors(ServerLevel level, Terrain t) {
        BlockPos d = t.monde(Terrain.rayon(), 1, Terrain.cote() + 2);
        level.getChunk(d);
        int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, d.getX(), d.getZ());
        return new Vec3(d.getX() + 0.5, Math.abs(y - d.getY()) <= 12 ? y : d.getY(), d.getZ() + 0.5);
    }

    static void sortir(ServerLevel level, Terrain t, ServerPlayer p) {
        Vec3 d = dehors(level, t);
        p.stopRiding();
        p.teleportTo(level, d.x, d.y, d.z, t.sens().getOpposite().toYRot(), 0);
        p.resetFallDistance();
    }

    // ---------------------------------------------------------------------------------------------- arrêt

    @SubscribeEvent
    public static void arret(ServerStoppedEvent e) {
        toutOublier();
    }

    static void toutOublier() {
        FILE.clear();
        ATTENTE.clear();
        VUS.clear();
        A_REVOIR.clear();
        arretApres = -1;
        Batiments3D.oublier();
        PlanTerrain.oublier();
    }

    /** Terrain d'essai supprimé : tout ce qui dépasse du sol s'en va d'un coup (commande du staff, rare). */
    static void effacer(ServerLevel level, Terrain t) {
        FILE.remove(t.id());
        ATTENTE.remove(t.id());
        VUS.remove(t.id());
        A_REVOIR.remove(t.id());
        BlockPos c = t.centre();
        for (BlockPos p : BlockPos.betweenClosed(c.offset(-Terrain.rayon(), 1, -Terrain.rayon()), c.offset(Terrain.rayon(), Composition.HAUT, Terrain.rayon()))) {
            BlockState la = level.getBlockState(p);
            if (!la.isAir() && !CORPS.equals(ForgeRegistries.BLOCKS.getKey(la.getBlock()))) {
                Clearable.tryClear(la.hasBlockEntity() ? level.getBlockEntity(p) : null);
                level.setBlock(p, Blocks.AIR.defaultBlockState(), DRAPEAUX);
            }
        }
    }

    /** Essais et {@code /terrain reparer} : le terrain sera comparé en entier, comme au premier chargement. */
    static void revoir(ServerLevel level, Terrain t) {
        if (!FILE.containsKey(t.id())) {
            attendre(level, t);
        }
    }
}
