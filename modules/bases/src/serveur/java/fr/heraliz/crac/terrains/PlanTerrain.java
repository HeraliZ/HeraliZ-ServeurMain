package fr.heraliz.crac.terrains;

import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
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

    record Portail(String ou, BlockPos pos, Direction face, PortailBlock bloc) {
    }

    /** Une fenêtre : {@code cle} = « bâtiment:fenêtre » (celle de la sauvegarde). */
    record Fenetre(String cle, String ou, BlockPos pos, Direction face, FenetreBlock bloc) {
    }

    enum Genre { TABLE_PLAN, PLAN_MURAL, PANNEAU }

    record Plan(Genre genre, BlockPos pos, Direction face) {
    }

    /** Porte d'entrée d'un bâtiment (boîtier forcé : elle s'ouvrira, lot 2). */
    record Porte(String ou, BlockPos pos, Direction face, int largeur, int hauteur) {
    }

    private record Forme(int maison, int contour, @Nullable Article gauche, @Nullable Article droite, boolean libre) {
    }

    final Map<String, Place> places = new LinkedHashMap<>();
    final Map<String, Mural> boitiers = new LinkedHashMap<>();
    final Map<String, Fenetre> fenetres = new LinkedHashMap<>();
    final List<Mural> alarmes = new ArrayList<>();
    final List<Portail> portails = new ArrayList<>();
    final List<Porte> portes = new ArrayList<>();
    final List<Plan> plans = new ArrayList<>();
    final Long2ObjectOpenHashMap<BlockState> blocs = new Long2ObjectOpenHashMap<>();
    /** Case du terrain -> {@link Place}, {@link Mural} (boîtier), {@link Portail}, {@link Fenetre} ou {@link Plan}. */
    final Long2ObjectOpenHashMap<Object> parCase = new Long2ObjectOpenHashMap<>();
    /** Pieds de qui revient à la base. */
    BlockPos reapparition = new BlockPos(Terrain.RAYON, 1, Terrain.RAYON);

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
            BlockPos ou = new BlockPos(14, 1, 29);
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
        return p;
    }

    private boolean poser(@Nullable Modele m, String ou, String cote) {
        Modele.Lieu lieu = m == null ? null : m.lieux.get(cote);
        if (lieu == null) {
            return false;
        }
        for (Modele.Bloc b : m.blocs) {
            this.blocs.put(m.local(lieu, b.x(), b.y(), b.z()).asLong(), b.etat().rotate(lieu.tour()));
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
            this.portes.add(new Porte(ou, pos, face, x.largeur(), x.hauteur()));
            if (x.portail() != null) {
                Portail po = new Portail(ou, pos, face, x.portail());
                this.portails.add(po);
                for (int i = 0; i < po.bloc.largeur; i++) {
                    for (int j = 0; j < po.bloc.hauteur; j++) {
                        this.parCase.put(GrandBloc.cellule(pos, face, i, j).asLong(), po);
                    }
                }
            }
        }
        for (Modele.Fenetre x : m.fenetres) {
            Fenetre fe = new Fenetre(ou + ":" + x.id(), ou, local(m, lieu, x.pos()), lieu.tour().rotate(x.face()), x.bloc());
            this.fenetres.put(fe.cle, fe);
            for (int i = 0; i < fe.bloc.largeur; i++) {
                for (int j = 0; j < fe.bloc.hauteur; j++) {
                    this.parCase.put(GrandBloc.cellule(fe.pos, fe.face, i, j).asLong(), fe);
                }
            }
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
