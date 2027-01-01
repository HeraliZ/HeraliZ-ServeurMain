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
                EcransTerrain.ouvrir(p, t, VueTerrain.Page.TERRAIN, "");
            }
            return;
        }
        if (o instanceof PlanTerrain.Portail po) {
            portail(p, l, t, clan, po, pos);
            return;
        }
        if (!TerrainsAcces.membre(p, clan)) {
            if (o instanceof PlanTerrain.Plan || o instanceof PlanTerrain.Mural) {
                dire(p, "crac.terrain.chez", "Terrain du clan %s.", PontClans.get().nom(clan));
            } else {
                ferme(p, pos);
            }
            return;
        }
        if (o instanceof PlanTerrain.Plan) {
            EcransTerrain.ouvrir(p, t, VueTerrain.Page.TERRAIN, "");
        } else if (o instanceof PlanTerrain.Mural m) {
            EcransTerrain.ouvrir(p, t, VueTerrain.Page.BOITIER, m.ou());
        } else if (o instanceof PlanTerrain.Place pl) {
            place(p, l, t, clan, pl, pos);
        }
    }

    /** Place d'un meuble : elle est ouverte s'il y en a un, sinon l'écran des meubles s'ouvre sur elle. */
    static void place(ServerPlayer p, ServerLevel l, Terrain t, UUID clan, PlanTerrain.Place pl, BlockPos pos) {
        BaseClan base = BaseClan.get(l.getServer(), clan);
        Meuble m = base.meuble(pl.cle());
        if (m == null) {
            if (pl.type() != TypePlace.COEUR) {
                EcransTerrain.ouvrir(p, t, VueTerrain.Page.INTERIEUR, pl.cle());
            }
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

    private static void portail(ServerPlayer p, ServerLevel l, Terrain t, UUID clan, PlanTerrain.Portail po, BlockPos pos) {
        if (!TerrainsAcces.peut(p, clan, ClanAccess.Action.DOORS)) {
            ferme(p, pos);
            return;
        }
        BlockState s = l.getBlockState(pos);
        if (s.getBlock() != po.bloc()) {
            return;   // travaux en cours
        }
        boolean ouvre = !s.getValue(PortailBlock.OUVERT);
        for (int i = 0; i < po.bloc().largeur; i++) {
            for (int j = 0; j < po.bloc().hauteur; j++) {
                BlockPos q = t.monde(GrandBloc.cellule(po.pos(), po.face(), i, j));
                BlockState c = l.getBlockState(q);
                if (c.getBlock() == po.bloc()) {
                    l.setBlock(q, c.setValue(PortailBlock.OUVERT, ouvre), 2 | 16);
                }
            }
        }
        l.playSound(null, pos, ouvre ? SoundEvents.IRON_DOOR_OPEN : SoundEvents.IRON_DOOR_CLOSE, SoundSource.BLOCKS, 1.0F, 0.8F);
    }

    /** Porte d'un bâtiment : le clan seulement. Le serveur l'ouvre lui-même (une région de la carte ne la retient pas). */
    static void porte(ServerPlayer p, ServerLevel l, UUID clan, BlockPos pos, BlockState s, DoorBlock d) {
        if (!TerrainsAcces.peut(p, clan, ClanAccess.Action.DOORS)) {
            ferme(p, pos);
            return;
        }
        d.setOpen(p, l, s, pos, !s.getValue(DoorBlock.OPEN));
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
