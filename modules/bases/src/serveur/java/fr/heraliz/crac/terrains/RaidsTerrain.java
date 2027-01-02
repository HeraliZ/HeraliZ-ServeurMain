package fr.heraliz.crac.terrains;

import fr.heraliz.crac.Crac;
import fr.heraliz.crac.raid.RaidBlockManager;
import fr.heraliz.noyau.api.ATerre;
import fr.heraliz.noyau.api.CombatTag;
import fr.heraliz.noyau.api.Matchs;
import fr.heraliz.noyau.api.Notifs;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.event.server.ServerStoppingEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber;
import org.jetbrains.annotations.Nullable;

/**
 * Raid au décodeur. Chaque décodeur posé sur un boîtier est consommé, puis retire ses points à la défense du bâtiment au bout
 * de quelques secondes ; l'avancée est celle du boîtier ({@link BaseClan.Raid}, sauvegardée), pas du joueur. À zéro : fusibles
 * grillés, portes et fenêtres ouvertes à tous un moment, puis tout se referme et le bâtiment est tranquille deux heures.
 * Réglages : {@code raid} de {@code terrains_prix.json}. Sans raid en cours, le tick sort tout de suite.
 */
@EventBusSubscriber(modid = "crac")
public final class RaidsTerrain {
    /** Un décodeur en train de tourner (rendu à son joueur si le serveur s'arrête). */
    private record Pose(UUID clan, String ou, UUID joueur, DecodeurItem decodeur, long fin) {
    }

    /** Une serrure en train de céder au passe-partout. */
    private static final class Serrure {
        final UUID clan;
        final String place;
        final BlockPos pos;
        final long fin;
        long dite = -1;

        Serrure(UUID clan, String place, BlockPos pos, long fin) {
            this.clan = clan;
            this.place = place;
            this.pos = pos;
            this.fin = fin;
        }
    }

    /** « clan|bâtiment » -> décodeur en cours : un seul à la fois par boîtier. */
    private static final Map<String, Pose> POSES = new HashMap<>();
    private static final Map<UUID, Serrure> SERRURES = new HashMap<>();
    /** « clan|bâtiment » -> joueurs qui ont ouvert l'écran de ce boîtier. */
    private static final Map<String, Set<UUID>> REGARDENT = new HashMap<>();
    private static final Map<String, Long> BANDEAUX = new HashMap<>();
    /** Distance d'un meuble à crocheter. */
    private static final double PORTEE_SERRURE = 4;
    private static boolean arret;
    private static int ticks;
    /** Essais automatiques : temps passé en plus de celui de l'horloge (ms). */
    static long decalage;

    private RaidsTerrain() {
    }

    static long maintenant() {
        return System.currentTimeMillis() + decalage;
    }

    private static String cle(UUID clan, String ou) {
        return clan + "|" + ou;
    }

    // ---------------------------------------------------------------------------------------------- état

    /** Ce bâtiment est ouvert à tous en ce moment. */
    static boolean force(BaseClan b, String ou) {
        BaseClan.Raid r = b.forces.contains(ou) ? b.raids.get(ou) : null;
        return r != null && maintenant() < r.fin;
    }

    /** Minutes avant que tout ce qui a été forcé se referme ; 0 si rien ne l'est. */
    static int encoreOuvert(BaseClan b) {
        long fin = 0;
        for (String ou : b.forces) {
            BaseClan.Raid r = b.raids.get(ou);
            fin = Math.max(fin, r == null ? 0 : r.fin);
        }
        return fin == 0 ? 0 : (int) Math.max(1, (fin - maintenant() + 59_999) / 60_000);
    }

    static boolean attaque(BaseClan b, String ou) {
        BaseClan.Raid r = b.raids.get(ou);
        return r != null && r.total > 0;
    }

    /** Un bâtiment de cette base est attaqué ou ouvert : rien ne s'y achète ni ne s'y change. */
    static boolean occupe(BaseClan b) {
        if (!b.forces.isEmpty()) {
            return true;
        }
        for (BaseClan.Raid r : b.raids.values()) {
            if (r.total > 0) {
                return true;
            }
        }
        return false;
    }

    /** Le cœur posé là se prend : le bâtiment où il est a été forcé. */
    public static boolean coeurOuvert(ServerLevel l, BlockPos pos) {
        Terrain t = TerrainsAcces.terrain(l, pos);
        UUID clan = t == null ? null : TerrainsAcces.clan(l, t);
        PlanTerrain plan = clan == null ? null : PlanTerrain.get(l.getServer(), clan);
        Object o = plan == null ? null : plan.parCase.get(t.local(pos).asLong());
        return o instanceof PlanTerrain.Place p && force(BaseClan.get(l.getServer(), clan), p.ou());
    }

    /** Un raideur peut fouiller ce meuble : bâtiment ouvert, et serrure crochetée s'il ferme à clé. */
    static boolean pille(ServerPlayer p, UUID clan, BaseClan b, String place, Meuble m) {
        String ou = place.substring(0, Math.max(0, place.indexOf(':')));
        return force(b, ou) && !TerrainsAcces.membre(p, clan) && capable(p) && (!m.article.cle || b.raids.get(ou).crochetes.contains(place));
    }

    /** En état d'agir : vivant, debout, hors match. */
    private static boolean capable(ServerPlayer p) {
        return p.isAlive() && !p.isSpectator() && !p.hasDisconnected() && !ATerre.aTerreReanimation(p) && !Matchs.enMatch(p);
    }

    /** Personne du clan n'est là, ni n'y était il y a peu. */
    static boolean absent(MinecraftServer server, UUID clan, BaseClan b) {
        for (UUID j : PontClans.get().membres(clan)) {
            if (server.getPlayerList().getPlayer(j) != null) {
                return false;
            }
        }
        return maintenant() - b.vuLe >= PrixTerrains.get().raid.absenceMs();
    }

    private static void suivre(MinecraftServer server, UUID clan, BaseClan b) {
        TerrainsDonnees d = TerrainsDonnees.get(server);
        if (occupe(b) ? d.raids.add(clan) : d.raids.remove(clan)) {
            d.setDirty();
        }
    }

    // ---------------------------------------------------------------------------------------------- poser un décodeur

    /** Pourquoi ce joueur ne peut pas forcer ce bâtiment ; null s'il peut. */
    @Nullable
    private static Reponse interdit(ServerPlayer p, Terrain t, @Nullable UUID clan, String ou) {
        if (clan == null) {
            return Reponse.non("crac.terrain.rien_la", "Il n'y a rien ici.");
        }
        BaseClan b = BaseClan.get(p.server, clan);
        PlanTerrain plan = PlanTerrain.get(p.server, b);
        PlanTerrain.Mural boitier = plan == null ? null : plan.boitiers.get(ou);
        if (TerrainsAcces.membre(p, clan)) {
            return Reponse.non("crac.terrain.raid.ton_clan", "C'est la base de ton clan.");
        }
        if (arret || !p.server.isRunning()) {
            return Reponse.non("crac.terrain.raid.arret", "Le serveur s'arrête : plus de raid pour l'instant.");
        }
        if (Matchs.enMatch(p)) {
            return Reponse.non("crac.terrain.raid.match", "Pas de raid pendant un match.");
        }
        if (!capable(p)) {
            return Reponse.non("crac.terrain.raid.a_terre", "Impossible dans cet état.");
        }
        if (boitier == null || b.batiment(ou) == null || b.defense(ou) <= 0 && !b.forces.contains(ou) || b.isWriteProtected()) {
            return Reponse.non("crac.terrain.rien_la", "Il n'y a rien ici.");
        }
        ServerLevel l = TerrainsService.monde(p.server);
        if (fr.heraliz.crac.heraliz.Purge.raidInterdit(l, t.monde(boitier.pos()))) {
            return Reponse.non("crac.terrain.raid.purge", "Cette base ne se raide pas en ce moment (/purge pour les horaires).");
        }
        double max = PrixTerrains.get().raid.distance();
        if (p.level() != l || p.position().distanceToSqr(Vec3.atCenterOf(t.monde(boitier.pos()))) > max * max) {
            return Reponse.non("crac.terrain.raid.loin", "Approche-toi du boîtier.");
        }
        if (b.forces.contains(ou)) {
            return Reponse.non("crac.terrain.raid.deja", "Il est déjà forcé : entre.");
        }
        BaseClan.Raid r = b.raids.get(ou);
        long reste = r == null ? 0 : r.repos - maintenant();
        if (reste > 0) {
            return Reponse.non("crac.terrain.raid.repos", "Forcé il y a peu : il ne se force de nouveau que dans %s min.", (reste + 59_999) / 60_000);
        }
        if (!ou.equals(BaseClan.CONTOUR) && b.contour > 0 && b.defense(BaseClan.CONTOUR) > 0 && !b.forces.contains(BaseClan.CONTOUR)
            && plan.batimentDe(t.local(p.blockPosition())) == null) {
            return Reponse.non("crac.terrain.raid.cloture", "Force d'abord la clôture.");
        }
        return null;
    }

    /** Clic d'un joueur d'un autre clan sur un boîtier. */
    static void cliquer(ServerPlayer p, Terrain t, UUID clan, String ou) {
        BaseClan b = BaseClan.get(p.server, clan);
        Reponse non = interdit(p, t, clan, ou);
        if (non != null) {
            p.displayClientMessage(non.texte().copy().withStyle(net.minecraft.ChatFormatting.RED), true);
        } else if (!attaque(b, ou) && compte(p.getInventory()) == 0) {
            UtiliserServeur.dire(p, "crac.terrain.raid.sans_decodeur", "Terrain du clan %s. Ce boîtier se force avec un décodeur.", PontClans.get().nom(clan));
        } else {
            REGARDENT.computeIfAbsent(cle(clan, ou), k -> new HashSet<>()).add(p.getUUID());
            EcransTerrain.envoyer(p, vue(p, t, clan, b, ou, false));
        }
    }

    private static int compte(Inventory inv) {
        int n = 0;
        for (int i = 0; i < inv.getContainerSize(); i++) {
            n += inv.getItem(i).getItem() instanceof DecodeurItem ? inv.getItem(i).getCount() : 0;
        }
        return n;
    }

    /** La case du décodeur à poser : le plus gros qui ne gâche rien, sinon le plus petit ; -1 sans décodeur. */
    private static int choisir(Inventory inv, int reste) {
        int juste = -1, petit = -1;
        for (int i = 0; i < inv.getContainerSize(); i++) {
            if (inv.getItem(i).getItem() instanceof DecodeurItem d) {
                if (d.points <= reste && (juste < 0 || d.points > ((DecodeurItem) inv.getItem(juste).getItem()).points)) {
                    juste = i;
                }
                if (petit < 0 || d.points < ((DecodeurItem) inv.getItem(petit).getItem()).points) {
                    petit = i;
                }
            }
        }
        return juste >= 0 ? juste : petit;
    }

    private static int total(MinecraftServer server, UUID clan, BaseClan b, String ou) {
        return Math.max(1, b.defense(ou)) * (absent(server, clan, b) ? PrixTerrains.get().raid.absenceFois() : 1);
    }

    /** Pose un décodeur de l'inventaire du joueur sur ce boîtier. */
    static Reponse poser(ServerPlayer p, Terrain t, String ou) {
        UUID clan = TerrainsDonnees.get(p.server).clan(t.id());
        Reponse non = interdit(p, t, clan, ou);
        if (non != null) {
            return non;
        }
        if (POSES.containsKey(cle(clan, ou))) {
            return Reponse.non("crac.terrain.raid.un_seul", "Un décodeur tourne déjà sur ce boîtier.");
        }
        BaseClan b = BaseClan.get(p.server, clan);
        BaseClan.Raid r = b.raids.get(ou);
        boolean nouveau = r == null || r.total <= 0;
        int i = choisir(p.getInventory(), nouveau ? total(p.server, clan, b, ou) : r.reste());
        if (i < 0) {
            return Reponse.non("crac.terrain.raid.plus_de_decodeur", "Tu n'as pas de décodeur sur toi.");
        }
        PrixTerrains.Raid px = PrixTerrains.get().raid;
        long maintenant = maintenant();
        DecodeurItem d = (DecodeurItem) p.getInventory().removeItem(i, 1).getItem();
        p.inventoryMenu.broadcastChanges();
        Joueurs.ecrire(p);   // parti tout de suite : un plantage ne le rend pas une fois ses points retirés
        if (nouveau) {
            if (r == null) {
                r = new BaseClan.Raid();
                b.raids.put(ou, r);
            }
            r.absent = absent(p.server, clan, b);
            r.total = total(p.server, clan, b, ou);
            r.passes = 0;
            PontClans.get().journal(clan, "crac.journal.terrain.raid." + nature(b, ou), assaillant(p));
            Crac.LOGGER.info("[CRac terrains] raid : {} force « {} » du clan {} (terrain {}), défense {}{}", p.getGameProfile().getName(), ou, clan, t.id(), r.total,
                r.absent ? ", clan absent" : "");
        }
        r.dernier = maintenant;
        POSES.put(cle(clan, ou), new Pose(clan, ou, p.getUUID(), d, maintenant + px.decodeurMs()));
        suivre(p.server, clan, b);
        b.ecrireMaintenant(p.server, clan);
        ServerLevel l = TerrainsService.monde(p.server);
        PlanTerrain plan = PlanTerrain.get(p.server, b);
        BlockPos pos = t.monde(plan.boitiers.get(ou).pos());
        CombatTag.marquer(p);
        RaidBlockManager.trigger(l, pos);
        if (nouveau) {
            boitier(l, t, plan, b, ou);
            PlacesLibres.change(p.server, t);
        }
        l.playSound(null, pos, SoundEvents.COMPARATOR_CLICK, SoundSource.BLOCKS, 1.0F, 0.7F);
        sonner(l, t, plan, clan, b, ou, true);
        REGARDENT.computeIfAbsent(cle(clan, ou), k -> new HashSet<>()).add(p.getUUID());
        montrer(p.server, t, clan, b, ou, p);
        return Reponse.oui("crac.terrain.raid.pose", "Décodeur posé.");
    }

    /** Qui attaque, pour le journal : son clan, sinon son nom. */
    private static String assaillant(ServerPlayer p) {
        UUID c = PontClans.get().clanDe(p.getUUID());
        return c == null ? p.getGameProfile().getName() : PontClans.get().nom(c);
    }

    /** « maison », « contour », « garage »… : pour les textes. */
    static String nature(BaseClan b, String ou) {
        Article a = b.batiment(ou);
        return a == null || a.genre != Article.Genre.DEPENDANCE ? ou : a.id;
    }

    // ---------------------------------------------------------------------------------------------- écran

    static VueTerrain vue(ServerPlayer p, Terrain t, UUID clan, BaseClan b, String ou, boolean maj) {
        VueTerrain v = EcransTerrain.vue(p, t, VueTerrain.Page.RAID, "");
        BaseClan.Raid r = b.raids.get(ou);
        boolean attaque = r != null && r.total > 0;
        int total = attaque ? r.total : total(p.server, clan, b, ou), reste = attaque ? r.reste() : total;
        Pose pose = POSES.get(cle(clan, ou));
        int i = choisir(p.getInventory(), reste), n = compte(p.getInventory());
        int points = pose != null ? pose.decodeur.points : i < 0 ? 5 : ((DecodeurItem) p.getInventory().getItem(i).getItem()).points;
        int apres = pose == null ? reste : Math.max(0, reste - pose.decodeur.points);
        v.ou = ou;
        v.maj = maj;
        v.raid = new VueTerrain.Raid(b.batiment(ou), reste, total, pose == null ? 0 : (int) Math.max(0, pose.fin - maintenant()),
            pose == null ? 0 : (int) PrixTerrains.get().raid.decodeurMs(), (apres + points - 1) / points, n, points, attaque ? r.absent : absent(p.server, clan, b));
        return v;
    }

    /** Ceux qui regardent ce boîtier voient où il en est ; {@code sauf} a déjà sa réponse. */
    private static void montrer(MinecraftServer server, Terrain t, UUID clan, BaseClan b, String ou, @Nullable ServerPlayer sauf) {
        Set<UUID> l = REGARDENT.get(cle(clan, ou));
        if (l == null) {
            return;
        }
        boolean fini = b.forces.contains(ou) || b.batiment(ou) == null;
        for (Iterator<UUID> it = l.iterator(); it.hasNext(); ) {
            ServerPlayer p = server.getPlayerList().getPlayer(it.next());
            if (p == null || p.level() != TerrainsService.monde(server) || p.blockPosition().distSqr(t.centre()) > 64 * 64) {
                it.remove();
            } else if (p != sauf) {
                VueTerrain v = vue(p, t, clan, b, ou, true);
                v.fermer = fini;
                EcransTerrain.envoyer(p, v);
            }
        }
        if (fini || l.isEmpty()) {
            REGARDENT.remove(cle(clan, ou));
        }
    }

    // ---------------------------------------------------------------------------------------------- suivi

    @SubscribeEvent
    public static void tick(TickEvent.ServerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || !Systeme.terrains() || ++ticks % 5 != 0) {
            return;
        }
        Set<UUID> raids = TerrainsDonnees.get(e.getServer()).raids;
        if (!raids.isEmpty()) {
            avancer(e.getServer(), new ArrayList<>(raids));
        }
    }

    static void avancer(MinecraftServer server, List<UUID> clans) {
        long maintenant = maintenant();
        for (UUID clan : clans) {
            BaseClan b = BaseClan.get(server, clan);
            Terrain t = ListeTerrains.get().terrain(TerrainsDonnees.get(server).terrain(clan));
            if (t == null) {
                oublier(server, clan, b);
                continue;
            }
            for (String ou : List.copyOf(b.raids.keySet())) {
                try {
                    batiment(server, t, clan, b, ou, maintenant);
                } catch (RuntimeException ex) {
                    Crac.LOGGER.error("[CRac terrains] raid de « {} », clan {}", ou, clan, ex);
                }
            }
            suivre(server, clan, b);
        }
        serrures(server, maintenant);
    }

    private static void batiment(MinecraftServer server, Terrain t, UUID clan, BaseClan b, String ou, long maintenant) {
        BaseClan.Raid r = b.raids.get(ou);
        if (b.forces.contains(ou)) {
            if (maintenant >= r.fin && Travaux.charge(TerrainsService.monde(server), t)) {
                fermer(server, t, clan, b, ou);
            }
            return;
        }
        if (r.total <= 0) {
            return;
        }
        Pose pose = POSES.get(cle(clan, ou));
        if (pose == null) {
            if (maintenant - r.dernier >= PrixTerrains.get().raid.abandonMs() && Travaux.charge(TerrainsService.monde(server), t)) {
                abandonner(server, t, clan, b, ou);
            }
            return;
        }
        ServerPlayer p = server.getPlayerList().getPlayer(pose.joueur);
        PlanTerrain plan = PlanTerrain.get(server, b);
        double max = PrixTerrains.get().raid.distance();
        boolean la = p != null && capable(p) && p.level() == TerrainsService.monde(server)
            && p.position().distanceToSqr(Vec3.atCenterOf(t.monde(plan.boitiers.get(ou).pos()))) <= max * max;
        if (la && maintenant < pose.fin) {
            return;
        }
        POSES.remove(cle(clan, ou));
        r.dernier = maintenant;
        if (!la) {
            if (p != null) {
                Notifs.envoyer(p, Component.translatableWithFallback("crac.terrain.raid.perdu", "Décodeur perdu"),
                    Component.translatableWithFallback("crac.terrain.raid.perdu_texte", "Reste près du boîtier jusqu'au bout."), Notifs.ALERTE);
            }
            b.ecrireMaintenant(server, clan);
            montrer(server, t, clan, b, ou, null);
            return;
        }
        r.passes += pose.decodeur.points;
        if (r.reste() == 0) {
            forcer(server, t, clan, b, ou, p);
        } else {
            b.ecrireMaintenant(server, clan);
            TerrainsService.monde(server).playSound(null, t.monde(plan.boitiers.get(ou).pos()), SoundEvents.NOTE_BLOCK_BIT.value(), SoundSource.BLOCKS, 1.0F, 1.4F);
            montrer(server, t, clan, b, ou, null);
        }
    }

    /** La défense est tombée : les fusibles grillent et tout s'ouvre, pour un moment. */
    static void forcer(MinecraftServer server, Terrain t, UUID clan, BaseClan b, String ou, @Nullable ServerPlayer par) {
        BaseClan.Raid r = b.raids.computeIfAbsent(ou, k -> new BaseClan.Raid());
        Boitier bo = b.boitier(ou);
        if (bo != null) {
            bo.griller();
        }
        r.total = r.passes = 0;
        r.crochetes.clear();
        r.fin = maintenant() + PrixTerrains.get().raid.ouvertMs();
        b.forces.add(ou);
        b.ecrireMaintenant(server, clan);
        suivre(server, clan, b);
        ServerLevel l = TerrainsService.monde(server);
        PlanTerrain plan = PlanTerrain.get(server, b);
        portes(l, t, plan, ou, true);
        boitier(l, t, plan, b, ou);
        Travaux.demander(l, t);   // fenêtres, limite de la clôture
        PlacesLibres.change(server, t);
        montrer(server, t, clan, b, ou, null);
        String nature = nature(b, ou);
        PontClans.get().journal(clan, "crac.journal.terrain.force." + nature, par == null ? "?" : assaillant(par));
        if (par != null) {
            RaidBlockManager.trigger(l, t.monde(plan.boitiers.get(ou).pos()));
            Notifs.envoyer(par, Component.translatableWithFallback("crac.terrain.raid.ouvert", "C'est ouvert"),
                Component.translatableWithFallback("crac.terrain.raid.ouvert_texte", "Tout se referme dans %s min.", PrixTerrains.get().raid.ouvertMs() / 60_000), Notifs.OK);
        }
        sonner(l, t, plan, clan, b, ou, true);
        Crac.LOGGER.info("[CRac terrains] raid : « {} » du clan {} (terrain {}) forcé par {}", ou, clan, t.id(), par == null ? "le staff" : par.getGameProfile().getName());
    }

    /** Plus de décodeur depuis longtemps : la défense remonte entière, aucun fusible ne grille. */
    private static void abandonner(MinecraftServer server, Terrain t, UUID clan, BaseClan b, String ou) {
        b.raids.remove(ou);
        suivre(server, clan, b);
        b.ecrireMaintenant(server, clan);
        ServerLevel l = TerrainsService.monde(server);
        PlanTerrain plan = PlanTerrain.get(server, b);
        boitier(l, t, plan, b, ou);
        sonner(l, t, plan, clan, b, ou, false);
        PlacesLibres.change(server, t);
        montrer(server, t, clan, b, ou, null);
        PontClans.get().journal(clan, "crac.journal.terrain.tenu." + nature(b, ou));
        Crac.LOGGER.info("[CRac terrains] raid abandonné : « {} » du clan {} (terrain {})", ou, clan, t.id());
    }

    /** Fin du temps ouvert : tout se referme. Qui est dedans y reste, et peut ressortir ({@link UtiliserServeur}). */
    static void fermer(MinecraftServer server, Terrain t, UUID clan, BaseClan b, String ou) {
        ServerLevel l = TerrainsService.monde(server);
        PlanTerrain plan = PlanTerrain.get(server, b);
        b.forces.remove(ou);
        BaseClan.Raid r = new BaseClan.Raid();
        r.repos = maintenant() + PrixTerrains.get().raid.reposMs();
        b.raids.put(ou, r);
        suivre(server, clan, b);
        b.ecrireMaintenant(server, clan);
        Stockages.verifier(b);
        ecarter(l, t, plan, ou);
        portes(l, t, plan, ou, false);
        boitier(l, t, plan, b, ou);
        sonner(l, t, plan, clan, b, ou, false);
        Travaux.demander(l, t);
        PlacesLibres.change(server, t);
        Crac.LOGGER.info("[CRac terrains] raid : « {} » du clan {} (terrain {}) s'est refermé", ou, clan, t.id());
    }

    /** Base rendue, vidée ou déménagée par le staff : plus aucun raid. Le décodeur en cours revient à son joueur. */
    static void oublier(MinecraftServer server, UUID clan, BaseClan b) {
        for (String ou : List.copyOf(b.raids.keySet())) {
            rendre(server, POSES.remove(cle(clan, ou)));
            REGARDENT.remove(cle(clan, ou));
        }
        SERRURES.values().removeIf(s -> s.clan.equals(clan));
        if (!b.raids.isEmpty() || !b.forces.isEmpty()) {
            b.raids.clear();
            b.forces.clear();
            b.setDirty();
        }
        suivre(server, clan, b);
    }

    private static void rendre(MinecraftServer server, @Nullable Pose pose) {
        ServerPlayer p = pose == null ? null : server.getPlayerList().getPlayer(pose.joueur);
        if (p != null) {
            ItemStack s = new ItemStack(pose.decodeur);
            if (!p.getInventory().add(s)) {
                p.drop(s, false);
            }
            p.inventoryMenu.broadcastChanges();
        }
    }

    // ---------------------------------------------------------------------------------------------- blocs

    private static void portes(ServerLevel l, Terrain t, PlanTerrain plan, String ou, boolean ouvre) {
        boolean son = false;
        for (PlanTerrain.Porte x : plan.portes) {
            if (!x.ou().equals(ou)) {
                continue;
            }
            List<BlockPos> bougees = new ArrayList<>();
            x.cases(c -> {
                BlockPos pos = t.monde(c);
                BlockState s = l.getBlockState(pos);
                if ((s.getBlock() instanceof DoorBlock || s.getBlock() instanceof PortailBlock) && s.getValue(BlockStateProperties.OPEN) != ouvre) {
                    l.setBlock(pos, s.setValue(BlockStateProperties.OPEN, ouvre), 2 | 16);
                    bougees.add(pos);
                }
            });
            if (!son && !bougees.isEmpty()) {
                l.playSound(null, bougees.get(0), ouvre ? SoundEvents.IRON_DOOR_OPEN : SoundEvents.IRON_DOOR_CLOSE, SoundSource.BLOCKS, 1.5F, 0.8F);
                son = true;
            }
        }
    }

    private static void boitier(ServerLevel l, Terrain t, PlanTerrain plan, BaseClan b, String ou) {
        PlanTerrain.Mural m = plan.boitiers.get(ou);
        if (m != null) {
            BlockPos pos = t.monde(m.pos());
            BlockState s = l.getBlockState(pos);
            if (s.getBlock() instanceof BoitierBlock) {
                l.setBlock(pos, s.setValue(BoitierBlock.ETAT, Composition.etat(b, ou)), 2 | 16);
            }
        }
    }

    /** Joueurs sur le seuil ou dans une fenêtre qui se referme : posés devant la porte, jamais pris dedans. */
    private static void ecarter(ServerLevel l, Terrain t, PlanTerrain plan, String ou) {
        List<AABB> trous = new ArrayList<>();
        for (PlanTerrain.Porte x : plan.portes) {
            if (x.ou().equals(ou)) {
                trous.add(trou(t, x.pos(), x.face(), x.largeur(), x.hauteur()));
            }
        }
        for (PlanTerrain.Fenetre x : plan.fenetres.values()) {
            if (x.ou().equals(ou)) {
                trous.add(trou(t, x.pos(), x.face(), x.bloc().largeur, x.bloc().hauteur));
            }
        }
        for (ServerPlayer p : l.getPlayers(x -> t.contient(x.blockPosition()) && !x.isSpectator())) {
            for (AABB a : trous) {
                if (a.intersects(p.getBoundingBox())) {
                    UtiliserServeur.devant(l, t, plan, ou, p);
                    break;
                }
            }
        }
    }

    private static AABB trou(Terrain t, BlockPos pos, net.minecraft.core.Direction face, int largeur, int hauteur) {
        return new AABB(t.monde(pos)).minmax(new AABB(t.monde(GrandBloc.cellule(pos, face, largeur - 1, hauteur - 1))));
    }

    // ---------------------------------------------------------------------------------------------- alarmes

    /** Alarme du bâtiment : sirène et lumière ({@code marche}), et au plus un bandeau par minute au chef ou à tout le clan. */
    private static void sonner(ServerLevel l, Terrain t, PlanTerrain plan, UUID clan, BaseClan b, String ou, boolean marche) {
        int niveau = b.alarmes.getOrDefault(ou, 0);
        if (niveau == 0) {
            return;
        }
        BlockPos la = plan.boitiers.get(ou).pos();   // un dessin sans place d'alarme sonne à son boîtier
        for (PlanTerrain.Mural a : plan.alarmes) {
            if (a.ou().equals(ou)) {
                la = a.pos();
                BlockState s = l.getBlockState(t.monde(la));
                if (s.getBlock() instanceof AlarmeBlock && s.getValue(AlarmeBlock.ALLUMEE) != marche) {
                    l.setBlock(t.monde(la), s.setValue(AlarmeBlock.ALLUMEE, marche), 2 | 16);
                }
                break;
            }
        }
        if (marche) {
            l.playSound(null, t.monde(la), ContenuTerrains.SIRENE.get(), SoundSource.BLOCKS, 1.0F, 1.0F);
        }
        long maintenant = maintenant();
        Long avant = BANDEAUX.get(cle(clan, ou));
        if (!marche || niveau < 2 || avant != null && maintenant - avant < 60_000) {
            return;
        }
        BANDEAUX.put(cle(clan, ou), maintenant);
        String nature = nature(b, ou);
        boolean forcee = b.forces.contains(ou);
        UUID chef = PontClans.get().chef(clan);
        for (UUID j : niveau >= 3 ? PontClans.get().membres(clan) : chef == null ? List.<UUID>of() : List.of(chef)) {
            ServerPlayer p = l.getServer().getPlayerList().getPlayer(j);
            if (p != null) {
                Notifs.envoyer(p, Component.translatableWithFallback("crac.terrain.alerte." + nature, "Ta base est attaquée"),
                    forcee ? Component.translatableWithFallback("crac.terrain.alerte.forcee", "Les portes ont cédé.")
                        : Component.translatableWithFallback("crac.terrain.alerte.texte", "Quelqu'un force le boîtier."), Notifs.DANGER);
            }
        }
    }

    // ---------------------------------------------------------------------------------------------- pillage

    /** Un joueur d'un autre clan ouvre un meuble d'un bâtiment forcé ; fermé à clé, il lui faut un passe-partout. */
    static void piller(ServerPlayer p, UUID clan, BaseClan b, PlanTerrain.Place pl, BlockPos pos) {
        Meuble m = b.meuble(pl.cle());
        if (m == null || !m.article.stockage() || !capable(p) || b.isWriteProtected()) {
            return;
        }
        if (pille(p, clan, b, pl.cle(), m)) {
            Stockages.ouvrir(p, clan, b, pl.cle(), m, pos.immutable());
            return;
        }
        if (passePartout(p) < 0) {
            UtiliserServeur.dire(p, "crac.terrain.raid.a_cle", "Fermé à clé : il faut un passe-partout.");
            p.serverLevel().playSound(null, pos, SoundEvents.CHEST_LOCKED, SoundSource.BLOCKS, 1.0F, 1.0F);
            return;
        }
        Serrure la = SERRURES.get(p.getUUID());
        if (la == null || !la.place.equals(pl.cle()) || !la.clan.equals(clan)) {
            SERRURES.put(p.getUUID(), new Serrure(clan, pl.cle(), pos.immutable(), maintenant() + PrixTerrains.get().raid.serrureMs()));
            p.serverLevel().playSound(null, pos, SoundEvents.CHAIN_HIT, SoundSource.BLOCKS, 0.8F, 1.3F);
        }
    }

    private static int passePartout(ServerPlayer p) {
        for (int i = 0; i < p.getInventory().getContainerSize(); i++) {
            if (p.getInventory().getItem(i).is(ContenuTerrains.PASSE_PARTOUT.get())) {
                return i;
            }
        }
        return -1;
    }

    private static void serrures(MinecraftServer server, long maintenant) {
        for (Iterator<Map.Entry<UUID, Serrure>> it = SERRURES.entrySet().iterator(); it.hasNext(); ) {
            Map.Entry<UUID, Serrure> e = it.next();
            Serrure s = e.getValue();
            ServerPlayer p = server.getPlayerList().getPlayer(e.getKey());
            BaseClan b = BaseClan.get(server, s.clan);
            Meuble m = b.meuble(s.place);
            String ou = s.place.substring(0, s.place.indexOf(':'));
            if (p == null || m == null || !force(b, ou) || !capable(p) || p.level() != TerrainsService.monde(server)
                || p.position().distanceToSqr(Vec3.atCenterOf(s.pos)) > PORTEE_SERRURE * PORTEE_SERRURE || passePartout(p) < 0) {
                it.remove();
                if (p != null) {
                    UtiliserServeur.dire(p, "crac.terrain.raid.serrure_ratee", "Serrure abandonnée : ton passe-partout est intact.");
                }
                continue;
            }
            BaseClan.Raid r = b.raids.get(ou);
            if (maintenant < s.fin && !r.crochetes.contains(s.place)) {
                long reste = (s.fin - maintenant + 999) / 1000;
                if (reste != s.dite) {
                    s.dite = reste;
                    p.displayClientMessage(Component.translatableWithFallback("crac.terrain.raid.serrure", "Serrure : %s s", reste), true);
                }
                continue;
            }
            it.remove();
            if (r.crochetes.add(s.place)) {   // déjà ouverte par un autre entre-temps : le passe-partout reste
                p.getInventory().removeItem(passePartout(p), 1);
                p.inventoryMenu.broadcastChanges();
                Joueurs.ecrire(p);
                b.ecrireMaintenant(server, s.clan);
                p.serverLevel().playSound(null, s.pos, SoundEvents.IRON_TRAPDOOR_OPEN, SoundSource.BLOCKS, 1.0F, 1.2F);
                Crac.LOGGER.info("[CRac terrains] raid : {} ouvre {} du clan {} au passe-partout", p.getGameProfile().getName(), s.place, s.clan);
            }
            Stockages.ouvrir(p, s.clan, b, s.place, m, s.pos);
        }
    }

    // ---------------------------------------------------------------------------------------------- arrêt et reprise

    /** Un membre s'en va : c'est de là que compte l'absence du clan. */
    @SubscribeEvent
    public static void deconnexion(PlayerEvent.PlayerLoggedOutEvent e) {
        if (!Systeme.terrains() || !(e.getEntity() instanceof ServerPlayer p)) {
            return;
        }
        UUID clan = PontClans.get().clanDe(p.getUUID());
        if (clan != null && TerrainsDonnees.get(p.server).terrain(clan) != null) {
            BaseClan b = BaseClan.get(p.server, clan);
            b.vuLe = maintenant();
            b.setDirty();
        }
    }

    /** Arrêt propre : les décodeurs en cours reviennent à leurs joueurs, l'heure est notée. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void arreter(ServerStoppingEvent e) {
        if (Systeme.terrains()) {
            arret = true;
            suspendre(e.getServer());
        }
    }

    static void suspendre(MinecraftServer server) {
        POSES.values().forEach(p -> rendre(server, p));
        POSES.clear();
        SERRURES.clear();
        TerrainsDonnees d = TerrainsDonnees.get(server);
        d.arretLe = maintenant();
        d.setDirty();
    }

    /** Démarrage : les raids reprennent où ils en étaient, le temps de l'arrêt ne compte pas. */
    static void reprendre(MinecraftServer server) {
        TerrainsDonnees d = TerrainsDonnees.get(server);
        long absence = d.arretLe == 0 ? 0 : Math.max(0, maintenant() - d.arretLe);   // 0 : plantage, l'horloge a tourné
        d.arretLe = 0;
        d.raids.clear();   // refaite d'après les bases : elles seules font foi
        d.prises().forEach((terrain, clan) -> {
            BaseClan b = BaseClan.get(server, clan);
            b.forces.forEach(ou -> b.raids.computeIfAbsent(ou, k -> new BaseClan.Raid()));
            if (absence > 0 && (b.vuLe > 0 || !b.raids.isEmpty())) {
                b.vuLe += b.vuLe > 0 ? absence : 0;
                for (BaseClan.Raid r : b.raids.values()) {
                    r.dernier += r.total > 0 ? absence : 0;
                    r.fin += r.fin > 0 ? absence : 0;
                }
                b.ecrireMaintenant(server, clan);   // avec l'heure d'arrêt oubliée : jamais décalé deux fois
            }
            if (occupe(b)) {
                d.raids.add(clan);
            }
        });
        d.ecrireMaintenant(server);
    }

    @SubscribeEvent
    public static void arrete(ServerStoppedEvent e) {
        POSES.clear();
        SERRURES.clear();
        REGARDENT.clear();
        BANDEAUX.clear();
        arret = false;
        decalage = 0;
    }
}
