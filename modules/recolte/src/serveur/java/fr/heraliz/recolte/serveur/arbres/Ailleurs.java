package fr.heraliz.recolte.serveur.arbres;

import com.heraliz.extraction.serveur.ExtractionZones;
import fr.heraliz.decors.bloc.Arbre;
import fr.heraliz.decors.bloc.Souche;
import fr.heraliz.noyau.api.Sols;
import fr.heraliz.noyau.api.Troncons;
import fr.heraliz.recolte.HeralizRecolte;
import fr.heraliz.recolte.arbres.Troncs;
import fr.heraliz.recolte.serveur.Reglages;
import fr.heralisz.utils.spawn.PointsDepart;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.BushBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

import javax.annotation.Nullable;
import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;

/**
 * Où repousse un arbre abattu (24/12, demande du propriétaire : « qu'il repousse pas toujours au même endroit, il respawn dans une zone un peu autour, un peu à
 * la Rust », et « si on build sur un arbre qui existait déjà, il ne repousse pas, il repousse à un endroit à côté où c'est possible »). Une place tirée au sort
 * autour de sa place d'origine, où un arbre de la même espèce et de la même taille tient en entier :
 * <ul>
 *    <li>sur un sol naturel comme le sien (herbe, neige, sable...), pas trop en pente ; ni route, ni sentier, ni eau, ni bâtiment, ni objet à trois blocs ;</li>
 *    <li>couronne entière, à quatre blocs au moins des autres troncs ;</li>
 *    <li>loin des bases ({@code marge_base}), hors des zones d'extraction et des points d'arrivée ; là où l'on ne construit pas (abords des villes, des routes et des
 *    rails), jamais un arbre venu d'ailleurs.</li>
 * </ul>
 * Rien de libre : on cherche plus loin, puis plus tard. Une douzaine de places regardées par échéance, dans des tronçons déjà chargés ; aucun parcours. Fil du
 * serveur seulement.
 */
final class Ailleurs {
    private Ailleurs() {
    }

    /** Une recherche : deux fois autour de lui, un peu plus loin, sa propre place, puis de plus en plus loin. */
    static final int ETAPES = 6;
    private static final int CHEZ_LUI = 3;
    private static final int TIRAGES = 12;
    /** Autour du pied, sol naturel et rien de posé (blocs) ; et pas un sentier. */
    private static final int BATI = 3, SENTIER = 2;
    /** Dénivelé accepté sous le tronc (3 x 3 blocs), et par rapport à sa place d'origine. */
    private static final double PENTE = 1.3;
    private static final int DENIVELE = 8;
    /** Case de couronne qui peut manquer, une sur tant, quand un jeune arbre devient grand (même règle que sur la carte d'origine). */
    private static final int MANQUE = 10;

    // matières du sol, pour qu'un sapin ne repousse pas dans le sable d'un chemin
    static final byte HERBE = 1, NEIGE = 2, SABLE = 3, TERRE = 4, GRAVIER = 5, ROCHE = 6;

    static byte genre(BlockState s) {
        String n = BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();
        if (n.startsWith("couche_")) {
            n = n.substring(7);
        }
        return switch (n) {
            case "herbe", "touffe", "litiere", "mousse", "mousse_sol", "grass_block", "moss_block", "podzol", "mycelium" -> HERBE;
            case "neige", "neige_tassee", "snow", "snow_block" -> NEIGE;
            case "sable", "sable_tasse", "sand", "red_sand", "sandstone", "smooth_sandstone", "red_sandstone" -> SABLE;
            case "terre", "dirt", "coarse_dirt", "rooted_dirt", "mud", "packed_mud", "dirt_path", "clay" -> TERRE;
            case "gravier", "gravel" -> GRAVIER;
            default -> ROCHE;
        };
    }

    /** Matière du sol sous ce pied. */
    static byte sousLePied(ServerLevel l, BlockPos pied) {
        BlockState s = Troncons.etat(l, pied.below());
        return s != null && Sols.naturel(s) ? genre(s) : HERBE;
    }

    // ------------------------------------------------------------------ formes
    private static final Map<Arbre, List<Arbre>> SOEURS = new IdentityHashMap<>(), PETITES = new IdentityHashMap<>();

    /** Formes de la même espèce : de la même taille (elles donnent le même bois), et plus petites ou égales. */
    private static List<Arbre> famille(Arbre a, boolean petites) {
        return (petites ? PETITES : SOEURS).computeIfAbsent(a, k -> {
            List<Arbre> l = new ArrayList<>();
            for (Arbre b : Arbre.tous()) {
                int t = b.forme().taille().compareTo(k.forme().taille());
                if (b.forme().espece().equals(k.forme().espece()) && Troncs.abattable(b) && (t == 0 || petites && t < 0)) {
                    l.add(b);
                }
            }
            return l;
        });
    }

    // ------------------------------------------------------------------ tirage
    /** Pied trouvé par le dernier {@link #tient} réussi. */
    private static BlockPos trouve = BlockPos.ZERO;

    /** Une place pour cet arbre abattu, null si aucune des places tirées ne convient ({@code f.etape} dit jusqu'où l'on cherche). */
    @Nullable
    static Fiche.Place tirer(ServerLevel l, Foret foret, Fiche f, Reglages.ArbresCarte r) {
        Fiche.Ancre o = f.origine();
        if (r.rayon() <= 0 || f.etape == CHEZ_LUI) {
            return chezLui(l, foret, f, r) ? new Fiche.Place(o.pied(), o.arbre(), o.sens()) : null;
        }
        double rayon = Math.min(Math.max(r.rayon(), r.rayonMax()), r.rayon() * switch (f.etape) {
            case 0, 1 -> 1.0;
            case 2 -> 1.5;
            case 4 -> 2.0;
            default -> 3.0;
        });
        RandomSource h = l.random;
        List<Arbre> formes = famille(o.arbre(), f.etape > CHEZ_LUI);
        for (int i = 0; i < TIRAGES; i++) {
            double angle = h.nextDouble() * Math.PI * 2.0, d = rayon * Math.sqrt(h.nextDouble());
            int x = Mth.floor(o.pied().getX() + 0.5 + Math.cos(angle) * d), z = Mth.floor(o.pied().getZ() + 0.5 + Math.sin(angle) * d);
            Arbre a = i % 3 == 0 || formes.isEmpty() ? o.arbre() : formes.get(h.nextInt(formes.size()));
            Direction sens = Direction.from2DDataValue(h.nextInt(4));
            if (tient(l, foret, f, x, z, a, sens, r)) {
                return new Fiche.Place(trouve, a, sens);
            }
        }
        return null;
    }

    /** La place prévue convient-elle toujours ? */
    static boolean tient(ServerLevel l, Foret foret, Fiche f, Fiche.Place p, Reglages.ArbresCarte r) {
        Fiche.Ancre o = f.origine();
        if (p.pied().equals(o.pied()) && p.arbre() == o.arbre() && p.sens() == o.sens()) {
            return chezLui(l, foret, f, r);
        }
        return tient(l, foret, f, p.pied().getX(), p.pied().getZ(), p.arbre(), p.sens(), r) && trouve.equals(p.pied());
    }

    /**
     * Sa place d'origine est-elle libre ? Il y a déjà poussé : ni le sol ni ce qui l'entoure ne comptent (un arbre de rue, entre deux murs, ne peut revenir que
     * là), seulement qu'aucun autre arbre, ni base, ne soit venu depuis.
     */
    private static boolean chezLui(ServerLevel l, Foret foret, Fiche f, Reglages.ArbresCarte r) {
        Fiche.Ancre o = f.origine();
        BlockPos p = o.pied();
        int large = largeur(o.arbre()), cote = large + r.margeBase() + 1, manque = 0;
        if (!Troncons.zone(l, p.getX() - cote, p.getZ() - cote, p.getX() + cote, p.getZ() + cote) || promis(foret, f, p.getX(), p.getZ(), r.ecart())
                || base(l, p.getX(), p.getZ(), large + r.margeBase()) || venuDepuis(l, foret, p, r.ecart())) {
            return false;
        }
        for (int k = 0; k < o.arbre().nombre(); k++) {
            boolean tronc = k < o.arbre().forme().troncs();
            BlockState s = l.getBlockState(o.arbre().place(p, o.sens(), k));
            if (libre(s) || k == 0 && s.is(Sols.COUCHES) || !tronc && (Sols.naturel(s) || o.cases() != null && !o.cases().get(k))) {
                continue;
            }
            if (tronc || ++manque * MANQUE > o.arbre().nombre()) {
                return false;
            }
        }
        return true;
    }

    /** Un arbre venu d'ailleurs a poussé contre cette place ; ceux qui y étaient déjà sur la carte, si serrés soient-ils, ne comptent pas. */
    private static boolean venuDepuis(ServerLevel l, Foret foret, BlockPos p, int ecart) {
        for (BlockPos q : BlockPos.betweenClosed(p.offset(-ecart, -DENIVELE / 2, -ecart), p.offset(ecart, DENIVELE / 2, ecart))) {
            BlockState s = l.getBlockState(q);
            if (Mth.square(q.getX() - p.getX()) + Mth.square(q.getZ() - p.getZ()) < ecart * ecart && s.getBlock() instanceof Arbre && Arbre.pied(s, q).equals(q)) {
                Fiche v = foret.parPied(q);
                if (v != null && v.ancre != null) {
                    return true;
                }
            }
        }
        return false;
    }

    private static boolean tient(ServerLevel l, Foret foret, Fiche f, int x, int z, Arbre a, Direction sens, Reglages.ArbresCarte r) {
        int large = largeur(a), cote = Math.max(Math.max(BATI, r.ecart()), large + r.margeBase()) + 1;
        if (!Troncons.zone(l, x - cote, z - cote, x + cote, z + cote)) {
            return false;
        }
        Fiche.Ancre o = f.origine();
        byte voulu = o.sol() != 0 ? o.sol() : HERBE;
        int h = l.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z) - 1;
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        BlockState sol = l.getBlockState(m.set(x, h, z));
        if (vieille(sol)) {
            sol = l.getBlockState(m.set(x, --h, z));   // une large souche compte comme du sol dans la carte des hauteurs
        }
        if (Math.abs(h - o.pied().getY()) > DENIVELE || !Sols.naturel(sol) || !memeSol(genre(sol), voulu)) {
            return false;
        }
        boolean couche = Sols.couche(sol);
        if (couche && !Sols.naturel(l.getBlockState(m.set(x, h - 1, z)))) {
            return false;
        }
        BlockPos pied = new BlockPos(x, couche ? h : h + 1, z);
        if (foret.ancre(pied) && !pied.equals(o.pied()) || r.intouchable(x, z) || defendu(l, x, z, o.pied()) || !autour(l, x, z, voulu, r.ecart(), m)
                || !entier(l, pied, a, sens) || promis(foret, f, x, z, r.ecart()) || base(l, x, z, large + r.margeBase())) {
            return false;
        }
        trouve = pied;
        return true;
    }

    /** Souche laissée par un abattage (pas une souche du décor). */
    private static boolean vieille(BlockState s) {
        return s.getBlock() instanceof Souche && !s.getValue(Souche.DECOR);
    }

    /** Un arbre des bois pousse dans l'herbe et la litière, un palmier dans le sable ; terre, gravier et roche nus, souvent un sentier : seulement s'il en vient. */
    private static boolean memeSol(byte ici, byte voulu) {
        return ici == voulu || ici == HERBE && voulu != NEIGE;
    }

    /** Sol naturel et rien de posé dessus à trois blocs, pas de sentier à deux, pas de tronc à {@code ecart} ; le pied presque à plat. */
    private static boolean autour(ServerLevel l, int x, int z, byte voulu, int ecart, BlockPos.MutableBlockPos m) {
        double bas = Double.MAX_VALUE, haut = -Double.MAX_VALUE;
        int cote = Math.max(BATI, ecart);
        for (int i = -cote; i <= cote; i++) {
            for (int k = -cote; k <= cote; k++) {
                int h = l.getHeight(Heightmap.Types.MOTION_BLOCKING, x + i, z + k) - 1;
                BlockState s = l.getBlockState(m.set(x + i, h, z + k));
                if (s.getBlock() instanceof Arbre) {
                    if (i * i + k * k < ecart * ecart) {
                        return false;   // un tronc, un rocher
                    }
                    continue;
                }
                int loin = Math.max(Math.abs(i), Math.abs(k));
                if (loin > BATI) {
                    continue;
                }
                if (vieille(s)) {
                    s = l.getBlockState(m.set(x + i, --h, z + k));
                }
                if (!Sols.naturel(s) || loin <= SENTIER && !memeSol(genre(s), voulu)) {
                    return false;
                }
                BlockState dessus = l.getBlockState(m.set(x + i, h + 1, z + k));
                if (!dessus.getFluidState().isEmpty() || !Sols.libre(dessus) && !Sols.couche(dessus) && !(dessus.getBlock() instanceof BushBlock) && !vieille(dessus)) {
                    return false;
                }
                if (loin <= 1) {
                    double y = Sols.dessus(l, x + i, h + 1, z + k);
                    bas = Math.min(bas, y);
                    haut = Math.max(haut, y);
                }
            }
        }
        return haut - bas <= PENTE;
    }

    /** Toutes ses cases sont libres ; une branche qui entre dans la pente ne manque pas. */
    private static boolean entier(ServerLevel l, BlockPos pied, Arbre a, Direction sens) {
        for (int k = 0; k < a.nombre(); k++) {
            BlockState s = l.getBlockState(a.place(pied, sens, k));
            if (!libre(s) && !(k == 0 && s.is(Sols.COUCHES)) && !(k >= a.forme().troncs() && Sols.naturel(s))) {
                return false;
            }
        }
        return true;
    }

    /** De l'air, une herbe, une souche : jamais de l'eau, ni le feuillage d'un autre. */
    private static boolean libre(BlockState s) {
        return s.isAir() || (s.canBeReplaced() || s.getBlock() instanceof BushBlock) && s.getFluidState().isEmpty();
    }

    /** Le jeune arbre devient grand : la couronne a la place, à une case sur dix près (un voisin a pu pousser entre-temps). */
    static boolean peutGrandir(ServerLevel l, Fiche f) {
        int manque = 0;
        for (int k = f.arbre.forme().troncs(); k < f.arbre.nombre(); k++) {
            BlockPos p = f.arbre.place(f.pied, f.sens, k);
            BlockState s = l.getBlockState(p);
            boolean alui = f.jeune != null && s.getBlock() == f.jeune && Arbre.pied(s, p).equals(f.pied);
            manque += libre(s) || alui || Sols.naturel(s) || f.cases != null && !f.cases.get(k) ? 0 : 1;
        }
        return manque * MANQUE <= f.arbre.nombre();
    }

    /** Demi-largeur de la couronne (blocs). */
    static int largeur(Arbre a) {
        int n = 1;
        for (int k = 0; k < a.nombre(); k++) {
            BlockPos p = a.place(BlockPos.ZERO, Direction.NORTH, k);
            n = Math.max(n, Math.max(Math.abs(p.getX()), Math.abs(p.getZ())));
        }
        return n;
    }

    /** Un autre arbre a déjà choisi une place trop près. */
    private static boolean promis(Foret foret, Fiche f, int x, int z, int ecart) {
        for (int cx = x - ecart >> 4; cx <= x + ecart >> 4; cx++) {
            for (int cz = z - ecart >> 4; cz <= z + ecart >> 4; cz++) {
                List<Fiche> ici = foret.parTroncon(ChunkPos.asLong(cx, cz));
                for (int i = 0; ici != null && i < ici.size(); i++) {
                    Fiche.Place p = ici.get(i).prevue;
                    if (p != null && ici.get(i) != f && Mth.square(p.pied().getX() - x) + Mth.square(p.pied().getZ() - z) < ecart * ecart) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    /** Un terrain de clan, pris ou libre, ou une pièce ou un objet de base à moins de {@code marge} blocs, à toute hauteur (ce sont des entités de bloc : une courte liste par tronçon). */
    static boolean base(ServerLevel l, int x, int z, int marge) {
        if (surTerrain(l, x, z, marge)) {
            return true;
        }
        for (int cx = x - marge >> 4; cx <= x + marge >> 4; cx++) {
            for (int cz = z - marge >> 4; cz <= z + marge >> 4; cz++) {
                LevelChunk c = Troncons.pret(l, cx, cz);
                if (c == null) {
                    continue;
                }
                for (BlockEntity e : c.getBlockEntities().values()) {
                    BlockPos p = e.getBlockPos();
                    if (Math.abs(p.getX() - x) <= marge && Math.abs(p.getZ() - z) <= marge && Repousse.deBase(e.getBlockState())) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    // ------------------------------------------------------------------ lieux défendus
    /**
     * Zone d'extraction, point d'arrivée (sauf si l'arbre y était déjà), et lieux où l'on ne construit pas (masque de CRac : villes, lieux à loot, abords des
     * routes et des rails) quand il n'en vient pas.
     */
    private static boolean defendu(ServerLevel l, int x, int z, BlockPos origine) {
        for (ExtractionZones.Zone e : ExtractionZones.get(l.getServer()).all()) {
            if (e.dimension().equals(l.dimension().location()) && pres(e.pos().x, e.pos().z, x, z, e.radius() + 3.0)
                    && !pres(e.pos().x, e.pos().z, origine.getX(), origine.getZ(), e.radius() + 3.0)) {
                return true;
            }
        }
        for (PointsDepart.Point p : PointsDepart.get(l).points.values()) {
            if (pres(p.x(), p.z(), x, z, 6.0)) {
                return true;
            }
        }
        return sansConstruction(x, z) && !sansConstruction(origine.getX(), origine.getZ());
    }

    private static boolean pres(double x, double z, int px, int pz, double rayon) {
        return Mth.square(px + 0.5 - x) + Mth.square(pz + 0.5 - z) < rayon * rayon;
    }

    /** {@code ZonesConstruction.interdit} du module bases, par réflexion (Récolte ne dépend pas de lui) ; sans lui : nulle part. */
    @Nullable
    private static final MethodHandle INTERDIT = interdit();

    @Nullable
    private static MethodHandle interdit() {
        try {
            return MethodHandles.publicLookup().findStatic(Class.forName("fr.heraliz.crac.heraliz.ZonesConstruction"), "interdit",
                    MethodType.methodType(boolean.class, int.class, int.class));
        } catch (ReflectiveOperationException | LinkageError ex) {
            HeralizRecolte.LOG.warn("[recolte] zones de construction introuvables : les arbres repoussent sans en tenir compte ({})", ex.toString());
            return null;
        }
    }

    /**
     * {@code BaseCracApi.terrainPres} du module bases (02/01) : un terrain de clan, pris ou libre, à {@code marge} blocs au plus. Un arbre n'y repousse jamais,
     * même à sa place d'origine : il pousserait dans la maison d'un clan. Sans terrains de clan (« RUST ») : nulle part.
     */
    static boolean surTerrain(ServerLevel l, int x, int z, int marge) {
        try {
            return TERRAIN != null && (boolean) TERRAIN.invokeExact(l, x, z, marge);
        } catch (Throwable t) {
            return false;
        }
    }

    @Nullable
    private static final MethodHandle TERRAIN = terrain();

    @Nullable
    private static MethodHandle terrain() {
        try {
            return MethodHandles.publicLookup().findStatic(Class.forName("fr.heraliz.crac.api.BaseCracApi"), "terrainPres",
                    MethodType.methodType(boolean.class, ServerLevel.class, int.class, int.class, int.class));
        } catch (ReflectiveOperationException | LinkageError ex) {
            HeralizRecolte.LOG.warn("[recolte] terrains de clan introuvables : les arbres repoussent sans en tenir compte ({})", ex.toString());
            return null;
        }
    }

    private static boolean sansConstruction(int x, int z) {
        try {
            return INTERDIT != null && (boolean) INTERDIT.invokeExact(x, z);
        } catch (Throwable t) {
            return false;
        }
    }

    // ------------------------------------------------------------------ regards
    /**
     * Quelqu'un verrait un arbre apparaître là : un joueur à moins de {@code distance} blocs, ou plus loin, jusqu'au bout de ce qu'il voit, et tourné vers cet
     * endroit. Rien de plus fin (un mur entre les deux) : l'arbre attend simplement qu'il regarde ailleurs.
     */
    static boolean vu(ServerLevel l, BlockPos pied, int hauteur, int distance) {
        double x = pied.getX() + 0.5, y = pied.getY() + hauteur * 0.5, z = pied.getZ() + 0.5;
        double loin = (l.getServer().getPlayerList().getViewDistance() + 1) * 16.0;
        for (ServerPlayer j : l.players()) {
            double dx = x - j.getX(), dz = z - j.getZ(), d2 = dx * dx + dz * dz;
            if (d2 > loin * loin || j.isSpectator()) {
                continue;
            }
            if (d2 < (double) distance * distance) {
                return true;
            }
            Vec3 r = j.getViewVector(1.0F);
            double dy = y - j.getEyeY(), d = Math.sqrt(d2 + dy * dy);
            if (r.x * dx + r.y * dy + r.z * dz > 0.34 * d) {   // 70 degrés de part et d'autre du regard : plus que l'écran le plus large
                return true;
            }
        }
        return false;
    }

    // ------------------------------------------------------------------ vieille souche
    /**
     * La souche de la place quittée s'en va, et le sol se referme : le pied d'un arbre prend la place d'une couche de sol, il resterait un trou au milieu d'une
     * pente. La couche des voisines, à leur hauteur moyenne. Rien si autre chose a pris sa place.
     */
    static void oterSouche(ServerLevel l, BlockPos p) {
        BlockState s = Troncons.etat(l, p);
        if (s != null && vieille(s)) {
            l.setBlock(p, comblement(l, p), Repousse.DRAPEAUX);
        }
    }

    /** L'arbre venu là s'en va pour de bon (/wipe, place reprise) : le sol se referme aussi, souche ou pas. */
    static void refermer(ServerLevel l, BlockPos p) {
        BlockState s = Troncons.etat(l, p);
        if (s != null && (s.isAir() || vieille(s))) {
            BlockState c = comblement(l, p);
            if (c != s) {
                l.setBlock(p, c, Repousse.DRAPEAUX);
            }
        }
    }

    static boolean souche(ServerLevel l, BlockPos p) {
        BlockState s = Troncons.etat(l, p);
        return s != null && vieille(s);
    }

    private static BlockState comblement(ServerLevel l, BlockPos p) {
        BlockState air = Blocks.AIR.defaultBlockState(), modele = null;
        BlockState dessous = Troncons.etat(l, p.below());
        if (dessous == null || !Sols.naturel(dessous)) {
            return air;
        }
        double somme = 0.0;
        int n = 0;
        for (Direction d : Direction.Plane.HORIZONTAL) {
            BlockState v = Troncons.etat(l, p.relative(d));
            if (v == null || v.getBlock() instanceof Arbre || v.getBlock() instanceof Souche) {
                continue;
            }
            n++;
            if (Sols.naturel(v)) {
                somme += Math.min(1.0, Sols.hauteur(v));
                modele = modele == null || Sols.couche(v) && !Sols.couche(modele) ? Sols.nue(v) : modele;
            }
        }
        BlockState c = modele == null ? null : Sols.abaisse(Sols.pleine(modele), Math.round(somme / n * 8.0) / 8.0);
        return c == null ? air : c;
    }
}
