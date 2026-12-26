package fr.heraliz.crac.build.client;

import fr.heraliz.crac.heraliz.Txt;
import com.mojang.blaze3d.platform.InputConstants;
import java.util.ArrayList;
import java.util.List;
import fr.heraliz.crac.build.model.Piece;
import fr.heraliz.crac.build.model.PieceKind;
import fr.heraliz.crac.build.model.Tier;
import fr.heraliz.crac.build.net.C2SHammer;
import fr.heraliz.crac.build.net.S2CPieceInfo;
import fr.heraliz.crac.build.world.BuildCost;
import fr.heraliz.crac.client.kit.Textes;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;
import org.jetbrains.annotations.Nullable;

import static fr.heraliz.crac.client.kit.Dessin.*;

/**
 * Hammer wheel on the targeted piece: upgrade to each tier (with its cost), repair, and demolish while allowed. The
 * current tier has a white edge, lower tiers are dimmed, Demolish is red; the hub tells what the entry under the mouse
 * costs or why it cannot be used.
 * <p>23/12 : une matière par case, à sa couleur (la même que dans la fiche technique), avec ses deux matières à payer (en rouge
 * celle qui manque) ; tout ce qui est refusé est grisé ; le moyeu dit la solidité gagnée (« 250 → 500 PV »). Roue prévue pour
 * huit cases.
 */
@OnlyIn(Dist.CLIENT)
public class HammerRadialScreen extends RadialMenuScreen {
    private static final int REPAIR = -1;
    private static final int DEMOLISH = -2;
    /** HeraliZ (28/10) : retirer la vitre ou les barreaux d'une fenêtre. */
    private static final int RETIRER = -3;
    /** HeraliZ (23/12) : tourner la pièce posée, comme dans Rust, pendant le même délai que la démolition. */
    private static final int TOURNER = -4;
    private static final net.minecraft.resources.ResourceLocation ICONE_TOURNER = new net.minecraft.resources.ResourceLocation("crac", "textures/gui/tourner.png");

    private final Piece target;
    /** Tier ordinal per entry, or REPAIR / DEMOLISH. */
    private final List<Integer> entries = new ArrayList<>();

    public HammerRadialScreen(InputConstants.Key trigger, Piece target) {
        super(Component.translatable("crac.hammer.title"), trigger);
        this.target = target;
        for (Tier t : Tier.values()) {
            if (t != Tier.TWIG) {
                this.entries.add(t.ordinal());
            }
        }
        this.entries.add(REPAIR);
        if (target.kind() == PieceKind.WINDOW && target.insert() != Piece.INSERT_NONE) {
            this.entries.add(RETIRER);
        }
        PieceInfoCache.Entry info = PieceInfoCache.get(target.id);
        if (info != null && info.canDemolish()) {
            if (target.kind().seTourne()) {
                this.entries.add(TOURNER);
            }
            this.entries.add(DEMOLISH);
        }
    }

    @Nullable
    private S2CPieceInfo info() {
        PieceInfoCache.Entry e = PieceInfoCache.get(this.target.id);
        return e == null ? null : e.info();
    }

    @Override
    protected int count() {
        return this.entries.size();
    }

    @Override
    protected boolean enabled(int i) {
        return this.refus(i) == null;
    }

    /** Refus de chaque case, recalculés à chaque tick (lus plusieurs fois par image : distance, inventaire). */
    private final java.util.Map<Integer, String> refus = new java.util.HashMap<>();

    @Nullable
    private String refus(int i) {
        if (!this.refus.containsKey(i)) {
            this.refus.put(i, this.problem(i));
        }
        return this.refus.get(i);
    }

    @Override
    public void tick() {
        this.refus.clear();
        super.tick();
    }

    @Override
    protected boolean active(int i) {
        return this.entries.get(i) == this.target.tier.ordinal();
    }

    @Override
    protected boolean conseille(int i) {
        return fr.heraliz.crac.bases.TutoClient.bois() && this.entries.get(i) == Tier.WOOD.ordinal()
            && this.target.tier.ordinal() < Tier.WOOD.ordinal();
    }

    @Override
    protected Look look(int i) {
        int entry = this.entries.get(i);
        if (entry == DEMOLISH) {
            return Look.DANGER;
        }
        if (this.active(i)) {
            return Look.CURRENT;
        }
        return this.refus(i) != null ? Look.DIMMED : Look.NORMAL;
    }

    @Override
    protected int bande(int i) {
        int entry = this.entries.get(i);
        return entry >= 0 ? couleur(Tier.byOrdinal(entry)) : entry == DEMOLISH ? ROUGE : -1;
    }

    /** Couleur d'une matière : la même que dans la fiche technique des bases. */
    private static int couleur(Tier t) {
        return fr.heraliz.crac.client.ui.EcranFicheBase.couleur(t.id);
    }

    @Override
    protected String heading() {
        String s = BuildClient.pieceName(this.target.kind()).getString() + " · " + BuildClient.tierName(this.target.tier).getString();
        S2CPieceInfo info = this.info();
        return info == null ? s : s + " · " + Component.translatable("crac.wheel.hp", info.hp(), info.maxHp()).getString();
    }

    private List<BuildCost> cost(int entry) {
        if (entry == REPAIR) {
            return BuildClient.repairCost(this.target.tier);
        }
        return entry >= 0 ? BuildClient.upgradeCost(this.target.kind(), Tier.byOrdinal(entry)) : List.of();
    }

    /** Why entry {@code i} cannot be used, or null. */
    @Nullable
    private String problem(int i) {
        int entry = this.entries.get(i);
        LocalPlayer player = this.minecraft == null ? null : this.minecraft.player;
        if (player == null || entry == DEMOLISH || entry == TOURNER) {
            return null;
        }
        S2CPieceInfo info = this.info();
        if (entry == REPAIR) {
            return info == null ? "crac.hammer.waiting" : HammerController.repairProblem(player, info);
        }
        if (entry == RETIRER) {
            return info != null && !info.privileged() ? "crac.build.not_yours" : null;
        }
        Tier tier = Tier.byOrdinal(entry);
        if (info != null && !info.privileged()) {
            return "crac.build.not_yours";
        }
        if (tier.ordinal() <= this.target.tier.ordinal()) {
            return tier == this.target.tier ? Txt.k("crac.build.already", BuildClient.tierName(tier)) : "crac.hammer.lower";
        }
        if (!BuildClient.has(player, this.cost(entry))) {
            return "crac.hammer.not_enough";
        }
        // HeraliZ (27/10) : on améliore de près (upgradeReach), le serveur le vérifie aussi
        double r = BuildClient.upgradeReach();
        if (!player.getAbilities().instabuild && fr.heraliz.crac.build.logic.PlacementRules.distanceYeux(player.getEyePosition(),
            this.target.key(), fr.heraliz.crac.build.geom.PieceSolids.collisionBlocks(this.target.key())) > r + 0.3) {
            return Txt.k("crac.hammer.trop_loin", r == Math.rint(r) ? String.valueOf((long) r) : String.valueOf(r));
        }
        return null;
    }

    /** Refus faute de matières : le moyeu montre alors les matières et ce qui manque, pas la phrase. */
    private static boolean matieres(String problem) {
        return problem.startsWith("crac.hammer.not_enough") || problem.startsWith("crac.hammer.need");
    }

    private String retirerCle() {
        return this.target.insert() == Piece.INSERT_BARS ? "crac.hammer.retirer_barreaux" : "crac.hammer.retirer_vitre";
    }

    /** « 250 → 500 PV » : solidité de la pièce avant et après, d'après les réglages reçus du serveur ; null sans eux. */
    @Nullable
    private Component solidite(Tier tier) {
        if (!fr.heraliz.crac.build.BuildConfig.SPEC.isLoaded()) {
            return null;
        }
        S2CPieceInfo info = this.info();
        int avant = info != null ? info.maxHp() : fr.heraliz.crac.build.BuildConfig.maxHp(this.target.tier, this.target.kind());
        return Component.translatable("crac.wheel.gain", avant, fr.heraliz.crac.build.BuildConfig.maxHp(tier, this.target.kind()));
    }

    @Override
    protected void drawEntry(GuiGraphics g, int i, float x, float y, boolean hover, float alpha) {
        int entry = this.entries.get(i);
        // image, nom, puis ce qu'il faut payer ; sans prix, l'image et le nom descendent au milieu de la case
        List<BuildCost> cost = entry == REPAIR || entry > this.target.tier.ordinal() ? this.cost(entry) : List.of();
        float mid = y - (cost.isEmpty() ? 6 : 11), size = hover ? 34 * 1.12F : 34;
        float top = mid - size / 2;
        float labelY = mid + 22.5F;
        int text = a(BLANC, 255 * alpha);
        if (entry >= 0) {
            Tier tier = Tier.byOrdinal(entry);
            String name = BuildClient.tierName(tier).getString();
            if (!BuildIcons.draw(g, BuildIcons.tier(tier), x - size / 2, top, size, alpha)) {
                this.label(g, name, x, top + size / 2, text);
            }
            this.label(g, entry == this.target.tier.ordinal() ? Component.translatable("crac.wheel.current", name).getString() : name, x, labelY, text);
        } else if (entry == REPAIR) {
            marteaux(g, x, top + size / 2, size * 0.36F, a(0xE3E6EB, 255 * alpha));
            this.label(g, Component.translatable("crac.hammer.repair").getString(), x, labelY, text);
        } else if (entry == TOURNER) {
            BuildIcons.draw(g, ICONE_TOURNER, x - size / 2, top, size, alpha);
            this.label(g, Component.translatable("crac.hammer.tourner").getString(), x, labelY, text);
        } else if (entry == RETIRER) {
            objet(g, new net.minecraft.world.item.ItemStack(this.target.insert() == Piece.INSERT_BARS
                ? fr.heraliz.crac.registry.ModItems.METAL_WINDOW.get() : fr.heraliz.crac.registry.ModItems.GLASS_WINDOW.get()), x - size / 2, top, size);
            this.label(g, Component.translatable(this.retirerCle()).getString(), x, labelY, text);
        } else {
            croix(g, x, top + size / 2, size * 0.24F, size * 0.11F, a(hover ? BLANC : ROUGE_PALE, 255 * alpha));
            PieceInfoCache.Entry e = PieceInfoCache.get(this.target.id);
            int left = e == null ? -1 : e.demolishSecondsLeft();
            this.label(g, Component.translatable("crac.hammer.demolish").getString(), x, labelY, text);
            if (left > 0) {
                this.label(g, String.format("%d:%02d", left / 60, left % 60), x, labelY + 9, a(ROSE, 255 * alpha));
            }
        }
        if (!cost.isEmpty()) {
            this.prix(g, cost, x, labelY + 10.5F, Textes.GRAS_9, false);
        }
    }

    @Override
    protected void drawHub(GuiGraphics g, float cx, float cy) {
        List<HubLine> lines = new ArrayList<>();
        if (this.hovered < 0 || this.active(this.hovered)) {
            lines.add(title(BuildClient.pieceName(this.target.kind()).getString()));
            lines.add(line(BuildClient.tierName(this.target.tier), a(mix(couleur(this.target.tier), BLANC, 0.3F), 255)));
            S2CPieceInfo info = this.info();
            if (info != null) {
                lines.add(line(Component.translatable("crac.wheel.hp", info.hp(), info.maxHp()), a(TEXTE, 255)));
            }
            this.hub(g, cx, cy, lines);
            return;
        }
        int entry = this.entries.get(this.hovered);
        String title = (entry >= 0 ? Component.translatable("crac.hammer.upgrade_to", BuildClient.tierName(Tier.byOrdinal(entry)))
            : Component.translatable(entry == REPAIR ? "crac.hammer.repair" : entry == RETIRER ? this.retirerCle()
                : entry == TOURNER ? "crac.hammer.tourner" : "crac.hammer.demolish")).getString();
        lines.add(title(title));
        String problem = this.refus(this.hovered);
        if (entry > this.target.tier.ordinal()) {
            Component pv = this.solidite(Tier.byOrdinal(entry));
            if (pv != null) {
                lines.add(line(pv, a(VERT_PALE, 255)));
            }
        }
        if (entry == DEMOLISH) {
            lines.add(line(Component.translatable("crac.hammer.no_refund"), a(ROSE, 255)));
        } else if (problem != null && !matieres(problem)) {
            // not about materials: say why
            lines.add(line(Txt.c(problem), a(ROUGE_PALE, 255)));
        } else if (entry == TOURNER) {
            lines.add(line(Component.translatable("crac.hud.free"), a(VERT_PALE, 255)));
        } else if (entry == RETIRER) {
            lines.add(line(Component.translatable("crac.hammer.retirer_rendu"), a(TEXTE, 255)));
        } else {
            lines.add(costs(this.cost(entry)));
        }
        this.hub(g, cx, cy, lines);
    }

    @Override
    protected void pick(int i) {
        int entry = this.entries.get(i);
        if (entry == REPAIR) {
            HammerController.startAutoRepair();
        } else if (entry == DEMOLISH) {
            HammerController.send(C2SHammer.DEMOLISH, Tier.TWIG);
        } else if (entry == RETIRER) {
            HammerController.send(C2SHammer.RETIRER_INSERT, Tier.TWIG);
        } else if (entry == TOURNER) {
            HammerController.send(C2SHammer.TOURNER, Tier.TWIG);
        } else {
            HammerController.send(C2SHammer.UPGRADE, Tier.byOrdinal(entry));
        }
    }
}
