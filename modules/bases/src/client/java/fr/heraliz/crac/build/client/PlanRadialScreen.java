package fr.heraliz.crac.build.client;

import com.mojang.blaze3d.platform.InputConstants;
import java.util.ArrayList;
import java.util.List;
import fr.heraliz.crac.build.model.PieceKind;
import fr.heraliz.crac.build.world.BuildCost;
import fr.heraliz.crac.client.kit.Textes;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;

import static fr.heraliz.crac.client.kit.Dessin.*;

/**
 * Roue du plan de construction : une case par pièce qu'on peut poser (sans les pièces retirées : toits depuis le 26/10, rampe
 * triangle depuis le 28/10), avec son image au bord et son prix vers le centre. Ce que le joueur ne
 * peut pas payer est grisé, son prix en rouge (la pièce se choisit quand même : le fantôme dit pourquoi elle ne se pose pas). Le
 * moyeu montre la pièce visée, sinon celle qu'il a en main.
 */
@OnlyIn(Dist.CLIENT)
public class PlanRadialScreen extends RadialMenuScreen {
    /**
     * Ordre des cases, du haut dans le sens des aiguilles d'une montre : sols, murs, ouvertures, escaliers, chaque famille d'un
     * seul tenant. Une pièce absente d'ici (et pas retirée) vient à la fin : aucune ne peut être oubliée.
     */
    private static final PieceKind[] KINDS = ordre(PieceKind.FOUNDATION, PieceKind.TRI_FOUNDATION, PieceKind.FLOOR, PieceKind.TRI_FLOOR, PieceKind.HATCH,
        PieceKind.WALL, PieceKind.HALF_WALL, PieceKind.LOW_WALL, PieceKind.DOORWAY, PieceKind.DOUBLE_DOORWAY, PieceKind.WALL_FRAME, PieceKind.GARAGE,
        PieceKind.WINDOW, PieceKind.STAIRS_L, PieceKind.STAIRS_U, PieceKind.STAIRS_SPIRAL, PieceKind.RAMP);

    private static PieceKind[] ordre(PieceKind... voulu) {
        java.util.LinkedHashSet<PieceKind> l = new java.util.LinkedHashSet<>(List.of(voulu));
        l.addAll(List.of(PieceKind.values()));
        l.removeIf(PieceKind::isRetired);
        return l.toArray(new PieceKind[0]);
    }

    /** Place d'une pièce dans la roue (la fiche technique la suit). */
    public static int rang(String id) {
        for (int i = 0; i < KINDS.length; i++) {
            if (KINDS[i].id.equals(id)) {
                return i;
            }
        }
        return KINDS.length;
    }

    public PlanRadialScreen(InputConstants.Key trigger) {
        super(Component.translatable("crac.plan.title"), trigger);
    }

    @Override
    protected int count() {
        return KINDS.length;
    }

    @Override
    protected boolean enabled(int i) {
        return true;
    }

    @Override
    protected boolean active(int i) {
        return KINDS[i] == PlanState.selected();
    }

    @Override
    protected boolean conseille(int i) {
        return KINDS[i].ordinal() == fr.heraliz.crac.bases.TutoClient.roue();
    }

    @Override
    protected Look look(int i) {
        return this.active(i) ? Look.CURRENT : this.payable(i, BuildClient.placeCost(KINDS[i])) ? Look.NORMAL : Look.DIMMED;
    }

    @Override
    protected String heading() {
        return Component.translatable("crac.plan.title").getString();
    }

    @Override
    protected void drawEntry(GuiGraphics g, int i, float x, float y, boolean hover, float alpha) {
        PieceKind kind = KINDS[i];
        float size = hover ? this.icone * 1.12F : this.icone;
        float r = this.rExt - 4F - this.icone / 2F, ix = this.axeX(i, r), iy = this.axeY(i, r);
        if (!BuildIcons.draw(g, BuildIcons.piece(kind), ix - size / 2, iy - size / 2, size, alpha)) {
            // no icon: the name in its place
            this.label(g, BuildClient.pieceName(kind).getString(), ix, iy, a(TEXTE, 255 * alpha));
        }
        List<BuildCost> cost = BuildClient.placeCost(kind);
        if (!cost.isEmpty()) {
            // à la même distance du bord intérieur, que la case soit en haut (prix couché) ou sur le côté
            Textes.Police p = this.count() <= 12 ? Textes.GRAS_11 : Textes.GRAS_9;
            double a = i * 2 * Math.PI / this.count();
            float rp = this.rInt + 4F + (float) (Math.abs(Math.sin(a)) * largeurPrix(cost, p, true) + Math.abs(Math.cos(a)) * 10F * Math.min(3, cost.size())) / 2F;
            this.prix(g, cost, this.axeX(i, rp), this.axeY(i, rp), p, true);
        }
    }

    @Override
    protected void drawHub(GuiGraphics g, float cx, float cy) {
        PieceKind kind = this.hovered >= 0 ? KINDS[this.hovered] : PlanState.selected();
        List<HubLine> lines = new ArrayList<>();
        lines.add(title(BuildClient.pieceName(kind).getString()));
        lines.add(costs(BuildClient.placeCost(kind)));
        this.hub(g, cx, cy, lines);
    }

    @Override
    protected void pick(int i) {
        PlanState.select(KINDS[i]);
    }
}
