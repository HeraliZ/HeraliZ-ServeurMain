package fr.heraliz.crac.bases;

import com.mojang.authlib.GameProfile;
import com.mojang.brigadier.CommandDispatcher;
import java.util.ArrayList;
import java.util.Collection;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import fr.heraliz.crac.Crac;
import fr.heraliz.crac.admin.AdminManager;
import fr.heraliz.crac.build.model.Building;
import fr.heraliz.crac.build.model.Piece;
import fr.heraliz.crac.build.world.StructureService;
import fr.heraliz.crac.build.world.StructureStore;
import fr.heraliz.crac.claim.Claim;
import fr.heraliz.crac.claim.ClaimData;
import fr.heraliz.crac.claim.ClaimManager;
import fr.heraliz.crac.group.Group;
import fr.heraliz.crac.group.GroupData;
import fr.heraliz.crac.network.C2SRequestNearbyClaimsTraitement;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.GameProfileArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Container;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.phys.AABB;

/**
 * {@code /base effacer <joueur>} (op seulement, demande du propriétaire du 18/10) : la base d'un joueur disparaît d'un
 * coup, contenu compris, rien ne tombe au sol : toutes les pièces et les objets posés du claim de son groupe, le Claim
 * Block et ses planches, puis le claim lui-même ; aussi les bâtiments sans claim qu'il a posés (cabane du tutoriel pas
 * finie). Joueur connecté ou non. Ses homes hors d'une base disparaissent seuls à leur prochain usage ; le tutoriel ne
 * change pas ({@code /tuto rejouer} pour le refaire).
 */
final class EffacerBase {
    private EffacerBase() {
    }

    static void commandes(CommandDispatcher<CommandSourceStack> d) {
        d.register(Commands.literal("base")
            .then(Commands.literal("effacer").requires(s -> s.hasPermission(4)).then(Commands.argument("joueur", GameProfileArgument.gameProfile())
                .executes(c -> {
                    int n = 0;
                    for (GameProfile g : GameProfileArgument.getGameProfiles(c, "joueur")) {
                        n += effacer(c.getSource(), g);
                    }
                    return n;
                }))));
    }

    private static int effacer(CommandSourceStack src, GameProfile profil) {
        MinecraftServer server = src.getServer();
        UUID joueur = profil.getId();
        // une base par clan (1.21.0) : sur un simple membre, ce serait la base de TOUT son clan ; seulement sur le chef
        Group g = GroupData.get(server).getByMember(joueur);
        if (g != null && fr.heraliz.crac.heraliz.BasesClans.estGroupeClan(server, g.id()) && !g.isOwner(joueur)) {
            String tag = g.tag();
            String nom = profil.getName();
            src.sendFailure(T.t("crac.base.effacer.membre",
                "%s n'est pas le chef de son clan : c'est la base du clan [%s]. Pour l'effacer, vise son chef.", nom, tag));
            return 0;
        }
        int[] r = effacerDans(server, joueur, null);
        int pieces = r[0];
        boolean claim = r[1] > 0;
        String nom = profil.getName();
        Crac.LOGGER.info("[CRac] base de {} effacée par {} ({} pièces, claim : {})", nom, src.getTextName(), pieces, claim);
        if (pieces == 0 && !claim) {
            src.sendSuccess(() -> T.t("crac.base.effacer.rien", "%s n'a aucune base.", nom).withStyle(ChatFormatting.YELLOW), false);
            return 0;
        }
        String n = String.valueOf(pieces);
        src.sendSuccess(() -> T.t("crac.base.effacer.fait", "Base de %s effacée (%s pièces).", nom, n).withStyle(ChatFormatting.GREEN), true);
        return 1;
    }

    /**
     * Efface la base du joueur (claim de son groupe et ses bâtiments sans claim) dans tous les mondes, ou dans le seul
     * monde {@code seul} (fin du tutoriel : la cabane d'essai, jamais la vraie base du clan sur la carte). Dans le monde du
     * tutoriel, toujours ses seules cabanes d'essai (21/11), jamais celle d'un autre membre du clan. {pièces, claims}.
     */
    static int[] effacerDans(MinecraftServer server, UUID joueur, @org.jetbrains.annotations.Nullable ServerLevel seul) {
        return effacerDans(server, joueur, seul, null);
    }

    /**
     * Même chose ; {@code recup} non null : le contenu des conteneurs effacés y est ajouté au lieu de disparaître (24/10,
     * fin du tutoriel : ce que le joueur avait rangé dans la caisse de la cabane d'essai était perdu).
     */
    static int[] effacerDans(MinecraftServer server, UUID joueur, @org.jetbrains.annotations.Nullable ServerLevel seul,
                             @org.jetbrains.annotations.Nullable List<net.minecraft.world.item.ItemStack> recup) {
        int pieces = 0;
        int claims = 0;
        Group g = GroupData.get(server).getByMember(joueur);
        // les claims à effacer : celui de son groupe ; dans le monde du tutoriel, l'armoire posée sur SA cabane, même sous
        // un groupe qui n'est plus le sien (clan dissous ou quitté pendant le tutoriel, 1.21.0)
        List<Claim> aEffacer = new ArrayList<>();
        List<ServerLevel> mondes = new ArrayList<>();
        for (ServerLevel level : server.getAllLevels()) {
            if (seul != null && level != seul) {
                continue;
            }
            // monde du tutoriel : seulement les armoires posées sur SES pièces (deux membres d'un clan peuvent y être). 21/11
            // (fin de la validation, a3 n° 1) : aussi pour /base effacer <chef>, qui passe par tous les mondes : avant, il
            // prenait au tutoriel « l'armoire du groupe », parfois la cabane d'essai d'un autre membre du clan en plein tutoriel
            boolean parPieces = seul != null || MondeBases.estTuto(level);
            Claim cg = g == null || parPieces ? null : ClaimData.get(level).getByGroup(g.id());
            if (cg != null) {
                aEffacer.add(cg);
                mondes.add(level);
            }
            if (parPieces) {
                for (Claim c : new ArrayList<>(ClaimData.get(level).all())) {
                    if (c == cg) {
                        continue;
                    }
                    Building b = StructureService.buildingOfClaim(level, c.anchor());
                    if (b != null && StructureStore.get(level).piecesOf(b).stream().anyMatch(x -> joueur.equals(x.owner))) {
                        aEffacer.add(c);
                        mondes.add(level);
                    }
                }
            }
        }
        for (int i = 0; i < aEffacer.size(); i++) {
            Claim c = aEffacer.get(i);
            ServerLevel level = mondes.get(i);
            BlockPos a = c.anchor();
            if (c.estTerrain()) {
                // terrain de clan (01/01) : rendu ; la base payée et son contenu attendent le prochain terrain du clan
                fr.heraliz.crac.terrains.TerrainsService.rendre(server, c);
                claims++;
                continue;
            }
            BlockPos min = new BlockPos(a.getX() - c.radius(), Math.max(level.getMinBuildHeight(), a.getY() - c.yRadius()), a.getZ() - c.radius());
            BlockPos max = new BlockPos(a.getX() + c.radius(), Math.min(level.getMaxBuildHeight() - 1, a.getY() + c.yRadius()), a.getZ() + c.radius());
            Set<Piece> tout = new LinkedHashSet<>(AdminManager.piecesIn(level, min, max));
            Building b = StructureService.buildingOfClaim(level, a);
            if (b != null) {
                tout.addAll(StructureStore.get(level).piecesOf(b));
            }
            vider(level, min, max, recup, joueur);
            pieces += retirer(level, tout);
            AdminManager.removePlacables(level, min, max);
            // l'armoire sans la faire tomber (et sa case du haut, 1.21.0), puis le claim
            if (level.getBlockState(a.above()).getBlock() instanceof fr.heraliz.crac.block.ClaimBlockHaut) {
                level.removeBlock(a.above(), false);
            }
            // 21/11 (validation) : l'armoire seulement si c'en est une (comme la remise à zéro, WipeBases) : jamais le bloc de
            // la carte resté à la place d'une armoire disparue
            if (level.getBlockState(a).getBlock() instanceof fr.heraliz.crac.block.ClaimBlock) {
                level.removeBlock(a, false);
            }
            // HeraliZ (21/11, audit) : le claim de CETTE armoire seulement (au tutoriel, deux membres d'un même clan ont chacun
            // la leur sous le groupe du clan : « le claim du groupe » cassait l'armoire de l'autre cabane, avec son stock)
            if (ClaimManager.getByAnchor(level, a) != null) {
                ClaimManager.removeByAnchor(level, a);
            }
            AccesBase.get(server).effacer(c.groupId());   // accès donnés dans l'armoire
            C2SRequestNearbyClaimsTraitement.pushAll(level);
            ramasser(level, min, max, joueur);
            claims++;
        }
        // ses bâtiments sans claim (cabane du tutoriel pas finie, essais)
        for (ServerLevel level : server.getAllLevels()) {
            if (seul != null && level != seul) {
                continue;
            }
            StructureStore store = StructureStore.get(level);
            Set<Long> batiments = new LinkedHashSet<>();
            for (Piece p : store.index.allPieces()) {
                if (joueur.equals(p.owner) && StructureService.claimOf(level, store.index.building(p.buildingId)) == null) {
                    batiments.add(p.buildingId);
                }
            }
            for (long id : batiments) {
                Building b = store.index.building(id);
                if (b == null) {
                    continue;
                }
                // HeraliZ (23/12, audit) : jamais la base d'un AUTRE clan restée sans armoire (réservée 24 h après un raid), où ce
                // joueur avait posé une pièce quand il en était membre ; au tutoriel, ses cabanes d'essai comme avant
                if (!MondeBases.estTuto(level) && b.ownerGroup != null && (g == null || !b.ownerGroup.equals(g.id()))
                    && GroupData.get(server).getById(b.ownerGroup) != null) {
                    continue;
                }
                List<Piece> ps = store.piecesOf(b);
                AABB zone = null;
                for (Piece p : ps) {
                    AABB box = StructureService.bounds(p);
                    if (box != null) {
                        zone = zone == null ? box : zone.minmax(box);
                    }
                }
                if (zone != null) {
                    BlockPos min = BlockPos.containing(zone.minX, zone.minY, zone.minZ);
                    BlockPos max = BlockPos.containing(zone.maxX, zone.maxY + 3, zone.maxZ);
                    vider(level, min, max, recup, joueur);
                    pieces += retirer(level, ps);
                    AdminManager.removePlacables(level, min, max);
                    ramasser(level, min, max, joueur);
                }
            }
        }
        // HeraliZ (15/11) : base effacée par le staff : plus de réservation après une armoire détruite en raid (pas au tutoriel)
        if (g != null && seul == null) {
            fr.heraliz.crac.heraliz.ArmoiresPerdues.oublier(server, g.id());
        }
        BasesDonnees d = BasesDonnees.get(server);
        BasesDonnees.Joueur j = d.joueur(joueur);
        j.batiment = -1L;
        j.arete = -1;
        d.nettoyerHomes(server);   // les homes qui étaient dans la base effacée
        Protections.majTextes(server);
        return new int[]{pieces, claims};
    }

    /** Toutes ensemble (23/12, audit des lenteurs) : une par une, 40 bases de 800 pièces (/wipe serveur) gelaient le serveur. */
    static int retirer(ServerLevel level, Collection<Piece> pieces) {
        return StructureService.removeAll(level, pieces, StructureService.Cause.ADMIN);
    }

    /**
     * Tous les conteneurs de la zone vidés avant d'être retirés : leur contenu disparaît au lieu de tomber, ou va dans
     * {@code recup} s'il n'est pas null. Sans {@code recup}, les objets à vie ne disparaissent jamais : gardés pour
     * {@code joueur} ({@link ObjetsAVieBases}, 02/11, audit point 8).
     */
    private static void vider(ServerLevel level, BlockPos min, BlockPos max,
                              @org.jetbrains.annotations.Nullable List<net.minecraft.world.item.ItemStack> recup,
                              @org.jetbrains.annotations.Nullable UUID joueur) {
        for (int cx = min.getX() >> 4; cx <= max.getX() >> 4; cx++) {
            for (int cz = min.getZ() >> 4; cz <= max.getZ() >> 4; cz++) {
                for (BlockEntity be : level.getChunk(cx, cz).getBlockEntities().values()) {
                    BlockPos q = be.getBlockPos();
                    if (be instanceof Container c && q.getX() >= min.getX() && q.getX() <= max.getX() && q.getY() >= min.getY()
                        && q.getY() <= max.getY() && q.getZ() >= min.getZ() && q.getZ() <= max.getZ()) {
                        for (int i = 0; i < c.getContainerSize(); i++) {
                            net.minecraft.world.item.ItemStack s = c.getItem(i);
                            if (s.isEmpty()) {
                                continue;
                            }
                            if (recup != null) {
                                recup.add(s.copy());
                            } else if (ObjetsAVieBases.estAVie(s)) {
                                ObjetsAVieBases.garder(level.getServer(), joueur, s, "base effacée");
                            } else {
                                // 14/11 : un sac à dos rangé dans un coffre de la base, avec des objets à vie dedans
                                for (net.minecraft.world.item.ItemStack a : ObjetsAVieBases.objetsAVieDedans(s)) {
                                    ObjetsAVieBases.garder(level.getServer(), joueur, a, "sac d'une base effacée");
                                }
                            }
                        }
                        c.clearContent();
                        be.setChanged();
                    }
                }
            }
        }
    }

    /** Ce qui serait quand même tombé (objets posés sur une pièce retirée) est retiré aussi. */
    static void ramasser(ServerLevel level, BlockPos min, BlockPos max) {
        ramasser(level, min, max, null);
    }

    /**
     * Même chose ; les objets à vie au sol ne disparaissent jamais : gardés pour {@code joueur} ({@link ObjetsAVieBases},
     * null : sans propriétaire connu, rendus par le staff ; 02/11, audit point 8).
     */
    static void ramasser(ServerLevel level, BlockPos min, BlockPos max, @org.jetbrains.annotations.Nullable UUID joueur) {
        AABB zone = new AABB(min, max.offset(1, 1, 1)).inflate(2);
        for (ItemEntity it : level.getEntitiesOfClass(ItemEntity.class, zone)) {
            if (ObjetsAVieBases.estAVie(it.getItem())) {
                ObjetsAVieBases.garder(level.getServer(), joueur, it.getItem(), "au sol d'une base effacée");
            } else {
                for (net.minecraft.world.item.ItemStack a : ObjetsAVieBases.objetsAVieDedans(it.getItem())) {
                    ObjetsAVieBases.garder(level.getServer(), joueur, a, "sac au sol d'une base effacée");
                }
            }
            it.discard();
        }
    }
}
