package fr.heraliz.crac.terrains;

import fr.heraliz.crac.heraliz.ClanAccess;
import fr.heraliz.crac.heraliz.CoeursClans;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

/** Clic droit dans un terrain : ouvrir un meuble, un portail, un écran, poser le cœur. Tout est décidé d'après la sauvegarde. */
public final class UtiliserServeur {
    private UtiliserServeur() {
    }

    public static void brancher() {
        UtiliserTerrain.MOTEUR.brancher(UtiliserServeur::utiliser);
    }

    static void dire(ServerPlayer p, String cle, String fr, Object... args) {
        p.displayClientMessage(Component.translatableWithFallback(cle, fr, args).withStyle(ChatFormatting.RED), true);
    }

    static void ferme(ServerPlayer p, BlockPos pos) {
        dire(p, "crac.terrain.pas_a_toi", "Ce terrain est celui d'un autre clan.");
        p.serverLevel().playSound(null, pos, SoundEvents.CHEST_LOCKED, SoundSource.BLOCKS, 1.0F, 1.0F);
    }

    /** Ce que le plan met à cette case du monde, ou null. */
    @Nullable
    static Object la(ServerLevel l, Terrain t, @Nullable UUID clan, BlockPos pos) {
        PlanTerrain plan = PlanTerrain.get(l.getServer(), clan);
        return plan == null ? null : plan.parCase.get(t.local(pos).asLong());
    }

    /** Bloc du mod ({@link GrandBloc}) visé par ce joueur. */
    static void utiliser(ServerPlayer p, BlockPos pos) {
        ServerLevel l = p.serverLevel();
        Terrain t = TerrainsAcces.terrain(l, pos);
        if (t == null || p.isSpectator()) {
            return;
        }
        UUID clan = TerrainsAcces.clan(l, t);
        Object o = la(l, t, clan, pos);
        if (clan == null) {
            if (o instanceof PlanTerrain.Plan) {
                EcransTerrain.ouvrir(p, t, VueTerrain.Page.PRISE, "");
            }
            return;
        }
        if (o instanceof PlanTerrain.Portail po) {
            portail(p, l, t, clan, po, pos);
            return;
        }
        if (o instanceof PlanTerrain.Fenetre f) {
            fenetre(p, l, t, clan, f, pos);
            return;
        }
        if (!TerrainsAcces.membre(p, clan)) {
            BaseClan base = BaseClan.get(l.getServer(), clan);
            if (o instanceof PlanTerrain.Mural m && l.getBlockState(pos).getBlock() instanceof BoitierBlock) {
                RaidsTerrain.cliquer(p, t, clan, m.ou());
            } else if (o instanceof PlanTerrain.Place pl && RaidsTerrain.force(base, pl.ou())) {
                if (pl.type() == TypePlace.FOUR) {
                    Fonderie.piller(p, clan, base);
                } else {
                    RaidsTerrain.piller(p, clan, base, pl, pos);
                }
            } else if (o instanceof PlanTerrain.Plan || o instanceof PlanTerrain.Mural) {
                dire(p, "crac.terrain.chez", "Terrain du clan %s.", PontClans.get().nom(clan));
            } else {
                ferme(p, pos);
            }
            return;
        }
        if (o instanceof PlanTerrain.Plan) {
            EcransTerrain.ouvrir(p, t, VueTerrain.Page.BASE, "");
        } else if (o instanceof PlanTerrain.Mural m) {
            EcransTerrain.ouvrir(p, t, VueTerrain.Page.DEFENSE, m.ou());
        } else if (o instanceof PlanTerrain.Place pl) {
            place(p, l, t, clan, pl, pos);
        }
    }

    /** Place d'un meuble : il s'ouvre ; place vide, ou meuble visé accroupi : l'écran pour en choisir un. */
    static void place(ServerPlayer p, ServerLevel l, Terrain t, UUID clan, PlanTerrain.Place pl, BlockPos pos) {
        BaseClan base = BaseClan.get(l.getServer(), clan);
        if (pl.type() == TypePlace.FOUR) {
            Fonderie.ouvrir(p, t, clan, base);
            return;
        }
        Meuble m = base.meuble(pl.cle());
        if (m == null || p.isShiftKeyDown()) {
            EcransTerrain.viser(p, t, clan, pl.cle());
        } else if (!m.article.stockage()) {
            dire(p, "crac.terrain.trousse_info", "Avec cette trousse, ton clan réapparaît ici après une mort.");
        } else if (!TerrainsAcces.coffres(p, clan)) {
            dire(p, "crac.claim.coffre_droit", "Ton clan ne t'a pas donné le droit « Ouvrir les coffres ».");
        } else if (base.isWriteProtected()) {
            dire(p, "crac.terrain.abime", "La sauvegarde de ta base ne se lit pas : préviens le staff, rien n'est perdu.");
        } else {
            Stockages.ouvrir(p, clan, base, pl.cle(), m, pos.immutable());
        }
    }

    /**
     * Cette porte ne bouge pas pour ce joueur : bâtiment forcé (elle reste ouverte), ou porte d'un autre clan ; un intrus
     * enfermé derrière elle passe alors dehors, sans l'ouvrir à personne.
     */
    private static boolean retenue(ServerPlayer p, ServerLevel l, Terrain t, UUID clan, String ou, BlockPos pos) {
        BaseClan base = BaseClan.get(l.getServer(), clan);
        if (base.forces.contains(ou)) {
            if (TerrainsAcces.membre(p, clan)) {
                dire(p, "crac.terrain.porte_forcee", "Porte forcée : elle se refermera toute seule.");
            }
            return true;
        }
        if (TerrainsAcces.peut(p, clan, ClanAccess.Action.DOORS)) {
            return false;
        }
        PlanTerrain plan = PlanTerrain.get(l.getServer(), base);
        if (!TerrainsAcces.membre(p, clan) && plan != null && !ou.isEmpty() && ou.equals(plan.batimentDe(t.local(p.blockPosition())))
            && p.distanceToSqr(Vec3.atCenterOf(pos)) <= 36) {
            devant(l, t, plan, ou, p);
        } else {
            ferme(p, pos);
        }
        return true;
    }

    /** Pose ce joueur devant la porte d'entrée du bâtiment, dehors. */
    static void devant(ServerLevel l, Terrain t, PlanTerrain plan, String ou, ServerPlayer p) {
        BlockPos d = plan.devant(ou);
        if (d == null) {
            Travaux.sortir(l, t, p);
            return;
        }
        Vec3 v = Vec3.atBottomCenterOf(t.monde(d));
        p.stopRiding();
        p.teleportTo(l, v.x, v.y, v.z, p.getYRot(), p.getXRot());
        p.resetFallDistance();
    }

    private static void portail(ServerPlayer p, ServerLevel l, Terrain t, UUID clan, PlanTerrain.Portail po, BlockPos pos) {
        if (retenue(p, l, t, clan, po.ou(), pos)) {
            return;
        }
        BlockState s = l.getBlockState(pos);
        if (s.getBlock() != po.bloc()) {
            return;   // travaux en cours
        }
        boolean ouvre = !s.getValue(PortailBlock.OUVERT);
        po.bloc().cases(po.pos(), po.face(), (la, etat) -> {
            BlockPos q = t.monde(la);
            BlockState c = l.getBlockState(q);
            if (c.getBlock() == po.bloc()) {
                l.setBlock(q, c.setValue(PortailBlock.OUVERT, ouvre), 2 | 16);
            }
        });
        l.playSound(null, pos, ouvre ? SoundEvents.IRON_DOOR_OPEN : SoundEvents.IRON_DOOR_CLOSE, SoundSource.BLOCKS, 1.0F, 0.8F);
    }

    /**
     * Fenêtre, de l'intérieur seulement : un clic lève le store, le suivant ouvre le battant ; accroupi, l'inverse. Gardé dans
     * la sauvegarde : une fenêtre reste comme on l'a laissée.
     */
    private static void fenetre(ServerPlayer p, ServerLevel l, Terrain t, UUID clan, PlanTerrain.Fenetre f, BlockPos pos) {
        BaseClan base = BaseClan.get(l.getServer(), clan);
        if (base.fenetre(f) == FenetreBlock.Etat.FORCEE) {
            return;
        }
        if (!TerrainsAcces.peut(p, clan, ClanAccess.Action.DOORS)) {
            ferme(p, pos);
            return;
        }
        if (l.getBlockState(pos).getBlock() != f.bloc()) {
            return;
        }
        net.minecraft.core.Direction dehors = t.monde(f.face());
        Vec3 d = p.getEyePosition().subtract(Vec3.atCenterOf(pos));
        if (d.x * dehors.getStepX() + d.z * dehors.getStepZ() >= 0) {
            dire(p, "crac.terrain.fenetre_dehors", "Une fenêtre se manœuvre de l'intérieur.");
            return;
        }
        int la = base.fenetres.getOrDefault(f.cle(), 0), apres = Math.max(0, Math.min(2, la + (p.isShiftKeyDown() ? -1 : 1)));
        if (apres == la) {
            p.displayClientMessage(la == 0 ? Component.translatableWithFallback("crac.terrain.fenetre_fermee", "Déjà fermée. Un clic lève le store.")
                : Component.translatableWithFallback("crac.terrain.fenetre_ouverte", "Déjà ouverte. Accroupi, un clic la referme."), true);
            return;
        }
        if (apres == 0) {
            base.fenetres.remove(f.cle());
        } else {
            base.fenetres.put(f.cle(), apres);
        }
        base.setDirty();   // écrit avec le monde : rien de précieux, pas d'écriture à chaque clic
        montrer(l, t, base, f);
        boolean store = Math.min(la, apres) == 0;
        l.playSound(null, pos, store ? SoundEvents.BAMBOO_WOOD_TRAPDOOR_OPEN : apres > la ? SoundEvents.IRON_TRAPDOOR_OPEN : SoundEvents.IRON_TRAPDOOR_CLOSE,
            SoundSource.BLOCKS, 0.8F, 1.0F);
    }

    /** La fenêtre du monde passe à l'état gardé dans la sauvegarde. */
    static void montrer(ServerLevel l, Terrain t, BaseClan base, PlanTerrain.Fenetre f) {
        for (int i = 0; i < f.bloc().largeur; i++) {
            for (int j = 0; j < f.bloc().hauteur; j++) {
                BlockPos q = t.monde(GrandBloc.cellule(f.pos(), f.face(), i, j));
                BlockState c = l.getBlockState(q);
                if (c.getBlock() == f.bloc()) {
                    l.setBlock(q, c.setValue(FenetreBlock.ETAT, base.fenetre(f)), 2 | 16);
                }
            }
        }
    }

    /** Porte d'un bâtiment : le clan seulement. Le serveur l'ouvre lui-même (une région de la carte ne la retient pas). */
    static void porte(ServerPlayer p, ServerLevel l, Terrain t, UUID clan, BlockPos pos, BlockState s, DoorBlock d) {
        PlanTerrain plan = PlanTerrain.get(l.getServer(), clan);
        PlanTerrain.Porte la = plan == null ? null : plan.porte(t.local(pos));
        if (retenue(p, l, t, clan, la == null ? "" : la.ou(), pos)) {
            return;
        }
        boolean ouvre = !s.getValue(DoorBlock.OPEN);
        BlockPos bas = s.getValue(DoorBlock.HALF) == net.minecraft.world.level.block.state.properties.DoubleBlockHalf.LOWER ? pos : pos.below();
        for (int i = 0; i < 2; i++) {
            BlockPos q = bas.above(i);
            BlockState c = l.getBlockState(q);
            if (c.getBlock() == d) {
                l.setBlock(q, c.setValue(DoorBlock.OPEN, ouvre), 2 | 16);   // sans réveiller les voisins : un grillage se détacherait
            }
        }
        l.playSound(null, pos, ouvre ? d.type().doorOpen() : d.type().doorClose(), SoundSource.BLOCKS, 1.0F, 0.9F + l.random.nextFloat() * 0.1F);
    }

    /** Le cœur tenu en main, posé à sa place dans la maison. */
    static void coeur(ServerPlayer p, ServerLevel l, Terrain t, UUID clan, PlanTerrain.Place pl, ItemStack tenu) {
        UUID groupe = PontClans.get().groupe(p.server, p.getUUID());
        if (groupe == null || !TerrainsAcces.peut(p, clan, ClanAccess.Action.MANAGE)) {
            dire(p, "crac.coeur.pas_droit_poser", "Seuls le chef et les membres qui gèrent la base posent le cœur.");
            return;
        }
        if (CoeursClans.place(p.server, groupe) != null) {
            dire(p, "crac.terrain.coeur_deja", "Ton clan a déjà un cœur posé.");
            return;
        }
        if (!p.isCreative()) {
            tenu.shrink(1);
            p.inventoryMenu.broadcastChanges();
            Joueurs.ecrire(p);
        }
        CoeursClans.poserDansLaBase(p, groupe, net.minecraft.core.GlobalPos.of(l.dimension(), t.monde(pl.pos())));
        Travaux.demander(l, t);
    }
}
