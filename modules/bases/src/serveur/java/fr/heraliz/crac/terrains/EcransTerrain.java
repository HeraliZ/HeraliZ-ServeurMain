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
    /** Jusqu'où une place se vise. */
    private static final double PORTEE = 8;

    private EcransTerrain() {
    }

    /** {@code ou} : bâtiment dont on regarde la défense, ou place visée (page MEUBLE). */
    static void ouvrir(ServerPlayer p, Terrain t, VueTerrain.Page page, String ou) {
        envoyer(p, vue(p, t, page, ou));
    }

    static void envoyer(ServerPlayer p, VueTerrain v) {
        NetworkHandler.CHANNEL.send(PacketDistributor.PLAYER.with(() -> p), new S2CTerrain(v));
    }

    static VueTerrain vue(ServerPlayer p, Terrain t, VueTerrain.Page page, String ou) {
        PontClans pont = PontClans.get();
        UUID mien = pont.clanDe(p.getUUID()), clan = TerrainsDonnees.get(p.server).clan(t.id());
        BaseClan b = mien == null ? null : BaseClan.get(p.server, mien);
        VueTerrain v = new VueTerrain();
        v.terrain = t.id();
        v.page = page;
        v.demenage = b != null && b.maison > 0;
        v.prixPrise = TerrainsService.prixPrise(b);
        PrixTerrains px = PrixTerrains.get();
        for (Article a : Article.tous()) {
            PrixTerrains.Prix x = px.prix(a);
            v.prix[a.ordinal()] = new VueTerrain.Prix(x.montant(), x.maison(), a.genre == Article.Genre.MEUBLE ? px.revente(a) : 0,
                a.genre == Article.Genre.FUSIBLE ? px.reparation(a) : 0, px.defense(a.id).base());
        }
        for (int i = 0; i < 3; i++) {
            v.maisons[i] = niveau(p.server, Article.de(Article.Genre.MAISON, i + 1));
        }
        if (b == null) {
            return v;
        }
        v.banque = pont.solde(mien);
        if (!mien.equals(clan)) {
            return v;   // terrain libre (ou d'un autre clan) : rien de la base
        }
        v.maison = b.maison;
        v.contour = b.contour;
        v.dependances[0] = b.dependances[0];
        v.dependances[1] = b.dependances[1];
        for (String x : new String[] {BaseClan.MAISON, BaseClan.CONTOUR, BaseClan.COTES[0], BaseClan.COTES[1]}) {
            Boitier bo = b.boitier(x);
            if (bo != null) {
                v.boitiers.add(new VueTerrain.Boitier(x, b.batiment(x), b.defense(x), b.alarmes.getOrDefault(x, 0), bo.cases.clone()));
            }
        }
        if (page == VueTerrain.Page.FONDERIE) {
            Fonderie.montrer(v, b);
        } else if (page == VueTerrain.Page.MEUBLE) {
            PlanTerrain plan = PlanTerrain.get(p.server, b);
            PlanTerrain.Place x = plan == null ? null : plan.places.get(ou);
            if (x != null) {
                Meuble m = b.meubles.get(ou);
                v.place = new VueTerrain.Place(ou, x.type(), m == null ? null : m.article, m == null ? 0 : m.occupees());
            }
        } else if (!ou.isEmpty()) {
            v.ou = ou;
        }
        return v;
    }

    private static VueTerrain.Niveau niveau(net.minecraft.server.MinecraftServer server, Article maison) {
        Modele m = Modele.get(server, maison.batiment());
        PrixTerrains.Defense d = PrixTerrains.get().defense(maison.id);
        int[] n = new int[TypePlace.values().length];
        if (m != null) {
            m.places.forEach(x -> n[x.type().ordinal()]++);
        }
        return new VueTerrain.Niveau(n[TypePlace.RANGEMENT.ordinal()], n[TypePlace.ETAGERE.ordinal()], n[TypePlace.ETABLI.ordinal()], d.cases(), d.base());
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
            && Math.abs(p.getBlockX() - t.centre().getX()) <= Terrain.rayon() + MARGE && Math.abs(p.getBlockZ() - t.centre().getZ()) <= Terrain.rayon() + MARGE
            && Math.abs(p.getBlockY() - t.centre().getY()) <= Terrain.HAUTEUR;
    }

    /** Une demande d'écran : rend la réponse (null : ignorée, ou simple ouverture). */
    @Nullable
    static Reponse recu(ServerPlayer p, C2STerrain m) {
        Terrain t = ListeTerrains.get().terrain(m.terrain());
        if (!Systeme.terrains() || t == null || !pres(p, t)) {
            return null;
        }
        UUID clan = TerrainsDonnees.get(p.server).clan(t.id());
        if (m.action() == C2STerrain.Action.DECODEUR) {
            return raid(p, t, clan, m.ou());
        }
        if (m.action() != C2STerrain.Action.PRENDRE && !TerrainsAcces.membre(p, clan)) {
            return null;   // écran resté ouvert sur un terrain perdu
        }
        Article a = m.article();
        boolean sansArticle = switch (m.action()) {
            case ACHETER, MEUBLER, FUSIBLE_ACHETER, FUSIBLE_POSER -> a == null;
            default -> false;
        };
        if (sansArticle) {
            return null;
        }
        if (m.action() == C2STerrain.Action.VISER) {
            viser(p, t, clan, m.ou());
            return null;
        }
        Reponse r = switch (m.action()) {
            case PRENDRE -> TerrainsService.prendre(p, t.id());
            case ACHETER -> TerrainsService.acheter(p, a, m.ou());
            case DEMOLIR -> TerrainsService.demolir(p, m.ou());
            case MEUBLER -> TerrainsService.meubler(p, a, m.ou());
            case RETIRER -> TerrainsService.retirer(p, m.ou());
            case FUSIBLE_ACHETER -> TerrainsService.acheterFusible(p, m.ou(), a);
            case FUSIBLE_POSER -> TerrainsService.poserFusible(p, m.ou(), m.i(), a);
            case FUSIBLES_POSER -> TerrainsService.toutPoserFusibles(p, m.ou());
            case FUSIBLE_RETIRER -> TerrainsService.retirerFusible(p, m.ou(), m.i());
            case REPARER -> TerrainsService.reparer(p, m.ou(), m.i());
            case FONDRE -> Fonderie.fondre(p, clan, m.i());
            case LINGOTS -> Fonderie.prendre(p, clan);
            case VISER, DECODEUR -> throw new IllegalStateException();
        };
        VueTerrain.Page page = switch (m.action()) {
            case PRENDRE -> VueTerrain.Page.PRISE;
            case ACHETER -> switch (a.genre) {
                case MAISON -> VueTerrain.Page.MAISON;
                case CONTOUR -> VueTerrain.Page.CLOTURE;
                case ALARME -> VueTerrain.Page.ALARME;
                default -> VueTerrain.Page.BATIMENTS;
            };
            case DEMOLIR -> VueTerrain.Page.BATIMENTS;
            case MEUBLER, RETIRER -> VueTerrain.Page.MEUBLE;
            case FONDRE, LINGOTS -> VueTerrain.Page.FONDERIE;
            default -> VueTerrain.Page.DEFENSE;
        };
        boolean defense = page == VueTerrain.Page.DEFENSE || page == VueTerrain.Page.ALARME;
        VueTerrain v = vue(p, t, defense && r.ok() ? VueTerrain.Page.DEFENSE : page, defense || page == VueTerrain.Page.MEUBLE ? m.ou() : "");
        v.reponse = r.texte();
        v.reussi = r.ok();
        v.fermer = r.ok() && !defense && page != VueTerrain.Page.FONDERIE;   // on voit le chantier, pas l'écran
        if (r.ok() && page != VueTerrain.Page.FONDERIE) {
            fr.heraliz.noyau.api.Notifs.envoyer(p, r.texte(), null, fr.heraliz.noyau.api.Notifs.OK);
        }
        envoyer(p, v);
        return r;
    }

    /** Un raideur pose un décodeur depuis l'écran du boîtier : tout est revérifié ({@link RaidsTerrain#poser}). */
    @Nullable
    private static Reponse raid(ServerPlayer p, Terrain t, @Nullable UUID clan, String ou) {
        BaseClan b = clan == null ? null : BaseClan.get(p.server, clan);
        if (b == null || TerrainsAcces.membre(p, clan) || b.batiment(ou) == null || b.boitier(ou) == null) {
            return null;
        }
        Reponse r = RaidsTerrain.poser(p, t, ou);
        VueTerrain v = RaidsTerrain.vue(p, t, clan, b, ou, false);
        v.reponse = r.texte();
        v.reussi = r.ok();
        v.fermer = b.forces.contains(ou);
        envoyer(p, v);
        return r;
    }

    /** Une place visée dans la base du clan : choisir son meuble, le changer ou le retirer. */
    static void viser(ServerPlayer p, Terrain t, UUID clan, String cle) {
        PlanTerrain plan = PlanTerrain.get(p.server, clan);
        PlanTerrain.Place pl = plan == null ? null : plan.places.get(cle);
        if (pl == null || !pl.type().meublable() || t.monde(pl.pos()).distToCenterSqr(p.getEyePosition()) > PORTEE * PORTEE) {
            return;
        }
        if (!TerrainsService.reposer(p.server, clan, t, pl)) {
            ouvrir(p, t, VueTerrain.Page.MEUBLE, cle);
        }
    }
}
