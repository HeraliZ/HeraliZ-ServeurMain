package fr.heraliz.crac.terrains;

import fr.heraliz.crac.heraliz.ClanAccess;
import fr.heraliz.crac.network.NetworkHandler;
import fr.heraliz.crac.network.PacketThrottle;
import java.util.UUID;
import java.util.function.Supplier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkEvent.Context;
import net.minecraftforge.network.PacketDistributor;
import org.jetbrains.annotations.Nullable;

/** Écrans des terrains, côté serveur : l'état envoyé au joueur, et ses demandes vérifiées puis passées à {@link TerrainsService}. */
public final class EcransTerrain {
    /** Un joueur agit sur un terrain s'il est dedans ou tout près. */
    private static final int MARGE = 8;

    private EcransTerrain() {
    }

    static void ouvrir(ServerPlayer p, Terrain t, VueTerrain.Page page, String vise) {
        envoyer(p, vue(p, t, page, vise));
    }

    private static void envoyer(ServerPlayer p, VueTerrain v) {
        NetworkHandler.CHANNEL.send(PacketDistributor.PLAYER.with(() -> p), new S2CTerrain(v));
    }

    static VueTerrain vue(ServerPlayer p, Terrain t, VueTerrain.Page page, String vise) {
        PontClans pont = PontClans.get();
        UUID mien = pont.clanDe(p.getUUID()), clan = TerrainsDonnees.get(p.server).clan(t.id());
        BaseClan b = mien == null ? null : BaseClan.get(p.server, mien);
        VueTerrain v = new VueTerrain();
        v.terrain = t.id();
        v.page = page;
        v.vise = vise;
        v.libre = clan == null;
        v.demenage = b != null && b.titre > 0;
        v.prixPrise = TerrainsService.prixPrise(b);
        PrixTerrains px = PrixTerrains.get();
        for (Article a : Article.tous()) {
            PrixTerrains.Prix x = px.prix(a);
            v.prix[a.ordinal()] = new VueTerrain.Prix(x.deblocage(), x.achat(), x.titre(), a.genre == Article.Genre.MEUBLE ? px.revente(a) : 0,
                a.genre == Article.Genre.FUSIBLE ? px.reparation(a) : 0);
        }
        if (b == null) {
            return v;
        }
        v.clan = pont.nom(mien);
        v.banque = pont.solde(mien);
        v.gerer = pont.peut(p.getUUID(), ClanAccess.Action.MANAGE);
        v.construire = pont.peut(p.getUUID(), ClanAccess.Action.BUILD);
        v.titre = b.titre;
        for (Article a : Article.tous()) {
            if (b.debloque(a)) {
                v.debloques |= 1L << a.ordinal();
            }
        }
        if (!mien.equals(clan)) {
            return v;   // terrain libre (ou d'un autre clan) : rien de la base
        }
        fr.heraliz.crac.claim.Claim c = ClaimsTerrains.claim(p.serverLevel(), t);
        v.raid = c != null && fr.heraliz.crac.raid.RaidBlockManager.isRaidBlocked(p.serverLevel(), c.groupId());
        v.maison = b.maison;
        v.contour = b.contour;
        System.arraycopy(b.alarmes, 0, v.alarmes, 0, 3);
        v.dependances[0] = b.dependances[0];
        v.dependances[1] = b.dependances[1];
        PlanTerrain plan = PlanTerrain.get(p.server, b);
        if (plan != null) {
            for (PlanTerrain.Place x : plan.places.values()) {
                Meuble m = b.meubles.get(x.cle());
                v.places.add(new VueTerrain.Place(x.cle(), x.type(), m == null ? null : m.article, m == null ? 0 : m.occupees()));
            }
        }
        b.reserve.forEach(m -> v.reserve.add(new VueTerrain.EnReserve(m.article, m.occupees())));
        for (String ou : new String[] {BaseClan.MAISON, BaseClan.CONTOUR, BaseClan.COTES[0], BaseClan.COTES[1]}) {
            Boitier bo = b.boitier(ou);
            if (bo != null) {
                v.boitiers.add(new VueTerrain.Boitier(ou, b.defense(ou) - bo.force(), b.defense(ou), bo.cases.clone()));
            }
        }
        v.fusiblesReserve = b.fusiblesReserve.cases.clone();
        return v;
    }

    public static void traiter(C2STerrain m, Supplier<Context> ctx) {
        ServerPlayer p = ctx.get().getSender();
        ctx.get().enqueueWork(() -> {
            if (p != null && PacketThrottle.allowBurst(p, PacketThrottle.Kind.TERRAIN, 200, 12)) {
                recu(p, m);
            }
        });
        ctx.get().setPacketHandled(true);
    }

    /** Près de ce terrain, en vie, dans le bon monde. */
    private static boolean pres(ServerPlayer p, Terrain t) {
        return p.isAlive() && !p.isSpectator() && p.level().dimension() == net.minecraft.world.level.Level.OVERWORLD
            && Math.abs(p.getBlockX() - t.centre().getX()) <= Terrain.RAYON + MARGE && Math.abs(p.getBlockZ() - t.centre().getZ()) <= Terrain.RAYON + MARGE
            && Math.abs(p.getBlockY() - t.centre().getY()) <= Terrain.HAUTEUR;
    }

    /** Une demande d'écran : rend la réponse (null : ignorée). */
    @Nullable
    static Reponse recu(ServerPlayer p, C2STerrain m) {
        Terrain t = ListeTerrains.get().terrain(m.terrain());
        if (!Systeme.terrains() || t == null || !pres(p, t)) {
            return null;
        }
        UUID clan = TerrainsDonnees.get(p.server).clan(t.id());
        boolean prendre = m.action() == C2STerrain.Action.PRENDRE, premier = m.action() == C2STerrain.Action.DEBLOQUER && m.article() == Article.TITRE_1;
        if (!prendre && !premier && !TerrainsAcces.membre(p, clan)) {
            return null;   // écran resté ouvert sur un terrain perdu
        }
        Article a = m.article();
        boolean sansArticle = switch (m.action()) {
            case DEBLOQUER, ACHETER, MEUBLER, REPOSER, VENDRE, FUSIBLE_ACHETER, FUSIBLE_POSER -> a == null;
            default -> false;
        };
        if (sansArticle) {
            return null;
        }
        Reponse r = switch (m.action()) {
            case PRENDRE -> TerrainsService.prendre(p, t.id());
            case QUITTER -> TerrainsService.quitter(p);
            case DEBLOQUER -> TerrainsService.debloquer(p, a);
            case ACHETER -> TerrainsService.acheter(p, a, m.ou());
            case DEMOLIR -> TerrainsService.demolir(p, m.ou());
            case MEUBLER -> TerrainsService.meubler(p, a, m.ou());
            case REPRENDRE -> TerrainsService.reprendre(p, m.ou());
            case REPOSER -> TerrainsService.reposer(p, m.i(), a, m.ou());
            case VENDRE -> TerrainsService.vendre(p, m.i(), a, m.ou().isEmpty() ? null : m.ou());
            case FUSIBLE_ACHETER -> TerrainsService.acheterFusible(p, a);
            case FUSIBLE_POSER -> TerrainsService.poserFusible(p, m.ou(), m.i(), a);
            case FUSIBLE_RETIRER -> TerrainsService.retirerFusible(p, m.ou(), m.i());
            case FUSIBLE_PASSER -> TerrainsService.passerFusible(p, m.ou(), m.i(), m.vers(), -1);
            case FUSIBLE_REPARER -> TerrainsService.reparer(p, m.ou(), m.i());
            case FUSIBLES_POSER -> TerrainsService.toutPoserFusibles(p, m.ou());
            case TOUT_REPOSER -> TerrainsService.toutReposer(p);
        };
        boolean boitier = m.action().name().startsWith("FUSIBLE");
        VueTerrain v = vue(p, t, boitier ? VueTerrain.Page.BOITIER : VueTerrain.Page.TERRAIN, m.ou());
        v.reponse = r.texte();
        v.reussi = r.ok();
        envoyer(p, v);
        return r;
    }
}
