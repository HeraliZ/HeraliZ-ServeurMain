package fr.heraliz.crac.terrains;

import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import fr.heraliz.crac.Crac;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.block.state.BlockState;
import org.jetbrains.annotations.Nullable;

/**
 * Ce qu'il y a où sur un terrain, d'après les bâtiments du clan : places, portails, boîtiers, plans, blocs des dessins. Tout
 * est dans le repère du terrain (entrée au sud) ; {@link Composition} en tire les blocs du monde. Refait seulement quand les
 * bâtiments changent.
 */
final class PlanTerrain {
    /** Une place : {@code cle} = « bâtiment:place » (celle de la sauvegarde). */
    record Place(String cle, String ou, TypePlace type, BlockPos pos, Direction face, int largeur, int profondeur) {
    }

    record Mural(String ou, BlockPos pos, Direction face) {
    }

    /** Une fenêtre : {@code cle} = « bâtiment:fenêtre » (celle de la sauvegarde). */
    record Fenetre(String cle, String ou, BlockPos pos, Direction face, int largeur, int hauteur, FenetreBlock bloc) {
        void etats(java.util.function.BiConsumer<BlockPos, BlockState> c) {
            this.bloc.cases(this.pos, this.face, this.largeur, this.hauteur, c);
        }
    }

    enum Genre { TABLE_PLAN, PLAN_MURAL, PANNEAU }

    record Plan(Genre genre, BlockPos pos, Direction face) {
    }

    /**
     * Porte d'un bâtiment, d'entrée ou de pièce : toutes s'ouvrent quand son boîtier est forcé. {@code bloc} : posée par le mod
     * (portail, porte d'un modèle 3D) ; {@code de} à {@code a} : rangs, derrière elle, où elle se range une fois ouverte.
     */
    record Porte(String ou, BlockPos pos, Direction face, int largeur, int hauteur, int de, int a, @Nullable PortailBlock bloc) {
        /** Chaque case de ce portail, et son état. */
        void etats(java.util.function.BiConsumer<BlockPos, BlockState> c) {
            this.bloc.cases(this.pos, this.face, this.largeur, this.hauteur, this.de, this.a, c);
        }

        /** Chaque case qui bouge avec elle. */
        void cases(java.util.function.Consumer<BlockPos> c) {
            if (this.bloc != null) {
                this.etats((p, s) -> c.accept(p));
                return;
            }
            for (int i = 0; i < this.largeur; i++) {
                for (int j = 0; j < this.hauteur; j++) {
                    c.accept(GrandBloc.cellule(this.pos, this.face, i, j));
                }
            }
        }
    }

    /** Un bâtiment en modèle 3D, dans le repère du terrain : le joueur le dessine d'après ça ({@link S2CBatiments}). */
    record Pose(String nom, BlockPos origine, net.minecraft.world.level.block.Rotation tour) {
    }

    private record Forme(int maison, int contour, @Nullable Article gauche, @Nullable Article droite, boolean libre) {
    }

    final Map<String, Place> places = new LinkedHashMap<>();
    final Map<String, Mural> boitiers = new LinkedHashMap<>();
    final Map<String, Fenetre> fenetres = new LinkedHashMap<>();
    final List<Mural> alarmes = new ArrayList<>();
    /** Les portes que le mod pose. */
    final List<Porte> portails = new ArrayList<>();
    final List<Porte> portes = new ArrayList<>();
    final List<Plan> plans = new ArrayList<>();
    final List<Pose> poses = new ArrayList<>();
    final Long2ObjectOpenHashMap<BlockState> blocs = new Long2ObjectOpenHashMap<>();
    /** Case du terrain -> {@link Place}, {@link Mural} (boîtier), {@link Porte} (posée par le mod), {@link Fenetre} ou {@link Plan}. */
    final Long2ObjectOpenHashMap<Object> parCase = new Long2ObjectOpenHashMap<>();
    /** Emprise de chaque bâtiment, clôture à part : « ou » -> coins. */
    private final Map<String, BlockPos[]> emprises = new LinkedHashMap<>();
    /** Cases où l'on arrive du ciel sans passer une porte, une fenêtre ni un mur. */
    private final java.util.BitSet dehors = new java.util.BitSet();
    private boolean cloture;
    /** Pieds de qui revient à la base. */
    BlockPos reapparition = new BlockPos(Terrain.rayon(), 1, Terrain.rayon());

    // ---------------------------------------------------------------------------------------------- mémoire

    private static final Map<Forme, PlanTerrain> FAITS = new java.util.HashMap<>();

    static void oublier() {
        FAITS.clear();
        Modele.oublier();
    }

    /** Le plan de cette base ({@code base} null : terrain libre), ou null si un dessin manque. */
    @Nullable
    static PlanTerrain get(MinecraftServer server, @Nullable BaseClan base) {
        Forme f = base == null ? new Forme(0, 0, null, null, true)
            : new Forme(base.maison, base.contour, base.dependances[0], base.dependances[1], false);
        PlanTerrain p = FAITS.get(f);
        if (p == null) {
            p = faire(server, f);
            if (p != null) {
                FAITS.put(f, p);
            }
        }
        return p;
    }

    /** Le plan du terrain pris par ce clan, ou d'un terrain libre. */
    @Nullable
    static PlanTerrain get(MinecraftServer server, @Nullable UUID clan) {
        return get(server, clan == null ? null : BaseClan.get(server, clan));
    }

    @Nullable
    private static PlanTerrain faire(MinecraftServer server, Forme f) {
        PlanTerrain p = new PlanTerrain();
        Modele sol = Modele.get(server, "terrain_vide");
        if (sol == null) {
            return null;
        }
        if (f.libre) {
            p.poser(sol, "", "");
            BlockPos ou = new BlockPos(Terrain.rayon() - 1, 1, Terrain.cote() - 2);
            Direction face = Direction.SOUTH;
            if (sol.plan != null) {
                ou = sol.plan.pos();
                face = sol.plan.face();
            }
            p.plan(Genre.PANNEAU, ou, face, 3, 2);
            return p;
        }
        // sol seulement : les piquets et la pancarte du terrain libre s'en vont
        Modele.Lieu lieu = sol.lieux.get("");
        for (Modele.Bloc b : sol.blocs) {
            if (b.y() == 0) {
                p.blocs.put(sol.local(lieu, b.x(), 0, b.z()).asLong(), b.etat());
            }
        }
        Article[] dep = {f.gauche, f.droite};
        if (f.contour > 0 && !p.poser(Modele.get(server, Article.de(Article.Genre.CONTOUR, f.contour).batiment()), BaseClan.CONTOUR, "")) {
            return null;
        }
        for (int i = 0; i < 2; i++) {
            if (dep[i] != null && !p.poser(Modele.get(server, dep[i].batiment()), BaseClan.COTES[i], BaseClan.COTES[i])) {
                return null;
            }
        }
        if (f.maison > 0 && !p.poser(Modele.get(server, Article.de(Article.Genre.MAISON, f.maison).batiment()), BaseClan.MAISON, "")) {
            return null;
        }
        p.cloture = f.contour > 0;
        p.chercherDehors();
        return p;
    }

    // ---------------------------------------------------------------------------------------------- dedans, dehors

    private static int numero(int x, int y, int z) {
        return (y * Terrain.cote() + z) * Terrain.cote() + x;
    }

    private static boolean contient(int x, int y, int z) {
        return x >= 0 && z >= 0 && x < Terrain.cote() && z < Terrain.cote() && y >= 1 && y <= Composition.HAUT;
    }

    private void chercherDehors() {
        java.util.BitSet murs = new java.util.BitSet();
        this.blocs.forEach((k, s) -> {
            BlockPos c = BlockPos.of(k);
            if (contient(c.getX(), c.getY(), c.getZ()) && !s.getCollisionShape(net.minecraft.world.level.EmptyBlockGetter.INSTANCE, BlockPos.ZERO).isEmpty()) {
                murs.set(numero(c.getX(), c.getY(), c.getZ()));
            }
        });
        for (Porte x : this.portes) {
            for (int i = 0; i < x.largeur; i++) {
                for (int j = 0; j < x.hauteur; j++) {
                    murer(murs, GrandBloc.cellule(x.pos, x.face, i, j));
                }
            }
        }
        for (Fenetre x : this.fenetres.values()) {
            for (int i = 0; i < x.largeur; i++) {
                for (int j = 0; j < x.hauteur; j++) {
                    murer(murs, GrandBloc.cellule(x.pos, x.face, i, j));
                }
            }
        }
        java.util.ArrayDeque<BlockPos> file = new java.util.ArrayDeque<>();
        for (int x = 0; x < Terrain.cote(); x++) {
            for (int z = 0; z < Terrain.cote(); z++) {
                for (int y = 1; y <= Composition.HAUT; y++) {
                    if (x == 0 || z == 0 || x == Terrain.cote() - 1 || z == Terrain.cote() - 1 || y == Composition.HAUT) {
                        this.ouvert(murs, file, x, y, z);
                    }
                }
            }
        }
        while (!file.isEmpty()) {
            BlockPos c = file.poll();
            for (Direction d : Direction.values()) {
                this.ouvert(murs, file, c.getX() + d.getStepX(), c.getY() + d.getStepY(), c.getZ() + d.getStepZ());
            }
        }
    }

    private static void murer(java.util.BitSet murs, BlockPos c) {
        if (contient(c.getX(), c.getY(), c.getZ())) {
            murs.set(numero(c.getX(), c.getY(), c.getZ()));
        }
    }

    private void ouvert(java.util.BitSet murs, java.util.ArrayDeque<BlockPos> file, int x, int y, int z) {
        if (contient(x, y, z) && !murs.get(numero(x, y, z)) && !this.dehors.get(numero(x, y, z))) {
            this.dehors.set(numero(x, y, z));
            file.add(new BlockPos(x, y, z));
        }
    }

    /** Le bâtiment fermé où se trouve cette case ; la clôture pour la cour qu'elle ferme ; null dehors. */
    @Nullable
    String batimentDe(BlockPos c) {
        int y = Math.max(1, c.getY());
        if (!contient(c.getX(), y, c.getZ())) {
            return null;
        }
        if (!this.dehors.get(numero(c.getX(), y, c.getZ()))) {
            for (Map.Entry<String, BlockPos[]> e : this.emprises.entrySet()) {
                BlockPos a = e.getValue()[0], b = e.getValue()[1];
                if (c.getX() >= a.getX() && c.getX() <= b.getX() && c.getZ() >= a.getZ() && c.getZ() <= b.getZ()) {
                    return e.getKey();
                }
            }
        }
        boolean cour = c.getX() > 0 && c.getZ() > 0 && c.getX() < Terrain.cote() - 1 && c.getZ() < Terrain.cote() - 2;   // le mur du sud recule d'une case
        return cour && this.cloture ? BaseClan.CONTOUR : null;
    }

    /** La porte qui passe par cette case, ou null. */
    @Nullable
    Porte porte(BlockPos c) {
        for (Porte x : this.portes) {
            for (int i = 0; i < x.largeur; i++) {
                for (int j = 0; j < x.hauteur; j++) {
                    if (GrandBloc.cellule(x.pos, x.face, i, j).equals(c)) {
                        return x;
                    }
                }
            }
        }
        return null;
    }

    /** Une case devant la porte d'entrée de ce bâtiment, dehors ; null s'il n'en a pas. */
    @Nullable
    BlockPos devant(String ou) {
        for (Porte x : this.portes) {
            if (x.ou.equals(ou)) {
                for (Direction d : new Direction[] {x.face, x.face.getOpposite()}) {
                    BlockPos c = GrandBloc.cellule(x.pos, x.face, x.largeur / 2, 0).relative(d);
                    if (!ou.equals(this.batimentDe(c))) {
                        return c;
                    }
                }
            }
        }
        return null;
    }

    private boolean poser(@Nullable Modele m, String ou, String cote) {
        Modele.Lieu lieu = m == null ? null : m.lieux.get(cote);
        if (lieu == null) {
            return false;
        }
        if ((ou.isEmpty() || ou.equals(BaseClan.CONTOUR)) && m.l != Terrain.cote()) {
            Crac.LOGGER.error("[CRac terrains] « {} » est dessiné pour un terrain de {} blocs, ceux de terrains.json en font {} : les deux doivent aller ensemble",
                m.nom, m.l, Terrain.cote());
        }
        for (Modele.Bloc b : m.blocs) {
            this.blocs.put(m.local(lieu, b.x(), b.y(), b.z()).asLong(), b.etat().rotate(lieu.tour()));
        }
        if (m.modele3d) {
            this.poses.add(new Pose(m.nom, m.local(lieu, 0, 0, 0), lieu.tour()));
        }
        if (!ou.isEmpty() && !ou.equals(BaseClan.CONTOUR)) {
            BlockPos a = m.local(lieu, 0, 0, 0), b = m.local(lieu, m.l - 1, 0, m.p - 1);
            this.emprises.put(ou, new BlockPos[] {new BlockPos(Math.min(a.getX(), b.getX()), 0, Math.min(a.getZ(), b.getZ())),
                new BlockPos(Math.max(a.getX(), b.getX()), 0, Math.max(a.getZ(), b.getZ()))});
        }
        for (Modele.Place x : m.places) {
            Place pl = new Place(ou + ":" + x.id(), ou, x.type(), local(m, lieu, x.pos()), lieu.tour().rotate(x.face()), x.largeur(), x.profondeur());
            this.places.put(pl.cle, pl);
            for (int i = 0; i < pl.largeur; i++) {
                for (int k = 0; k < pl.profondeur; k++) {
                    // sol visé sous la place, et deux cases au-dessus (un meuble haut)
                    for (int j = -1; j < 2; j++) {
                        this.parCase.put(GrandBloc.cellule(pl.pos, pl.face, i, j).relative(pl.face.getOpposite(), k).asLong(), pl);
                    }
                }
            }
        }
        for (Modele.Porte x : m.portes) {
            BlockPos pos = local(m, lieu, x.pos());
            Direction face = lieu.tour().rotate(x.face());
            Porte po = new Porte(ou, pos, face, x.largeur(), x.hauteur(), x.de(), x.a(), x.portail());
            this.portes.add(po);
            if (po.bloc != null) {
                this.portails.add(po);
                po.cases(c -> this.parCase.put(c.asLong(), po));
            }
        }
        for (Modele.Fenetre x : m.fenetres) {
            Fenetre fe = new Fenetre(ou + ":" + x.id(), ou, local(m, lieu, x.pos()), lieu.tour().rotate(x.face()), x.largeur(), x.hauteur(), x.bloc());
            this.fenetres.put(fe.cle, fe);
            fe.etats((c, s) -> this.parCase.put(c.asLong(), fe));
        }
        if (m.boitier != null) {
            Mural b = new Mural(ou, local(m, lieu, m.boitier.pos()), lieu.tour().rotate(m.boitier.face()));
            this.boitiers.put(ou, b);
            this.parCase.put(b.pos.asLong(), b);
        }
        for (Modele.Mural a : m.alarmes) {
            this.alarmes.add(new Mural(ou, local(m, lieu, a.pos()), lieu.tour().rotate(a.face())));
        }
        if (!ou.isEmpty()) {
            if (m.plan != null) {
                this.plan(Genre.TABLE_PLAN, local(m, lieu, m.plan.pos()), lieu.tour().rotate(m.plan.face()), 1, 1);
            }
            if (m.planInterieur != null) {
                this.plan(Genre.PLAN_MURAL, local(m, lieu, m.planInterieur.pos()), lieu.tour().rotate(m.planInterieur.face()), 1, 1);
            }
        }
        if (m.reapparition != null) {
            this.reapparition = local(m, lieu, m.reapparition);
        }
        return true;
    }

    private void plan(Genre g, BlockPos pos, Direction face, int l, int h) {
        Plan pl = new Plan(g, pos, face);
        this.plans.add(pl);
        for (int i = 0; i < l; i++) {
            for (int j = 0; j < h; j++) {
                this.parCase.put(GrandBloc.cellule(pos, face, i, j).asLong(), pl);
            }
        }
    }

    private static BlockPos local(Modele m, Modele.Lieu lieu, BlockPos p) {
        return m.local(lieu, p.getX(), p.getY(), p.getZ());
    }

    /** La première place libre de ce type, dans la maison d'abord ; {@code prefere} d'abord si elle convient. */
    @Nullable
    Place libre(TypePlace type, java.util.Set<String> prises, @Nullable String prefere) {
        Place p = prefere == null ? null : this.places.get(prefere);
        if (p != null && p.type == type && !prises.contains(p.cle)) {
            return p;
        }
        Place autre = null;
        for (Place x : this.places.values()) {
            if (x.type == type && !prises.contains(x.cle)) {
                if (BaseClan.MAISON.equals(x.ou)) {
                    return x;
                }
                autre = autre == null ? x : autre;
            }
        }
        return autre;
    }
}
