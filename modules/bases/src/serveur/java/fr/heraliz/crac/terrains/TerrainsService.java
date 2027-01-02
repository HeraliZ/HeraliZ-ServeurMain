package fr.heraliz.crac.terrains;

import fr.heraliz.crac.Crac;
import fr.heraliz.crac.claim.Claim;
import fr.heraliz.crac.data.SafeSavedData;
import fr.heraliz.crac.heraliz.ClanAccess;
import fr.heraliz.crac.heraliz.CoeursClans;
import fr.heraliz.crac.raid.RaidBlockManager;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Supplier;
import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;

/**
 * Tout ce qu'un clan fait de son terrain : le prendre, le quitter, déménager, débloquer, acheter, placer ses meubles, ranger
 * ses fusibles. Chaque demande est vérifiée ici (droit de clan, titre, déblocage, place, argent) et rien ne change avant que
 * tout soit bon ; l'argent débité est rendu si la suite échoue. Une action réussie est écrite tout de suite sur le disque.
 * Les distances sont vérifiées par qui appelle (paquets, clics). Fil du serveur seulement.
 */
public final class TerrainsService {
    private TerrainsService() {
    }

    static ServerLevel monde(MinecraftServer server) {
        return server.getLevel(Level.OVERWORLD);
    }

    public static Component nom(Article a) {
        return Component.translatableWithFallback(a.cle(), a.id.replace('_', ' '));
    }

    /** Un clan, son terrain et sa base, avec ce qu'il faut pour agir dessus. */
    private record Dossier(MinecraftServer server, UUID joueur, String auteur, UUID clan, @Nullable Terrain terrain, BaseClan base) {
        void ecrire() {
            this.base.ecrireMaintenant(this.server, this.clan);
        }

        void travaux() {
            if (this.terrain != null) {
                Travaux.demander(monde(this.server), this.terrain);
            }
        }

        boolean enRaid() {
            Claim c = this.terrain == null ? null : ClaimsTerrains.claim(monde(this.server), this.terrain);
            return c != null && RaidBlockManager.isRaidBlocked(monde(this.server), c.groupId());
        }
    }

    private static final class Refus extends RuntimeException {
        final transient Reponse reponse;

        Refus(Reponse r) {
            super(null, null, false, false);
            this.reponse = r;
        }
    }

    private static Refus refus(String cle, String fr, Object... args) {
        return new Refus(Reponse.non(cle, fr, args));
    }

    private static Reponse faire(Supplier<Reponse> s) {
        try {
            return s.get();
        } catch (Refus r) {
            return r.reponse;
        }
    }

    private static Dossier dossier(ServerPlayer p, ClanAccess.Action droit, boolean avecTerrain) {
        return dossier(p.server, p.getUUID(), p.getGameProfile().getName(), droit, avecTerrain);
    }

    private static Dossier dossier(MinecraftServer server, UUID joueur, String auteur, ClanAccess.Action droit, boolean avecTerrain) {
        UUID clan = PontClans.get().clanDe(joueur);
        if (clan == null) {
            throw refus("crac.terrain.sans_clan", "Il faut un clan pour avoir un terrain.");
        }
        if (!PontClans.get().peut(joueur, droit)) {
            throw refus("crac.terrain.sans_droit", "Ton clan ne t'a pas donné ce droit.");
        }
        Terrain t = ListeTerrains.get().terrain(TerrainsDonnees.get(server).terrain(clan));
        if (avecTerrain && t == null) {
            throw refus("crac.terrain.aucun", "Ton clan n'a pas de terrain : prends-en un à sa pancarte.");
        }
        Dossier d = new Dossier(server, joueur, auteur, clan, t, BaseClan.get(server, clan));
        if (d.base.isWriteProtected()) {
            throw refus("crac.terrain.abime", "La sauvegarde de ta base ne se lit pas : préviens le staff, rien n'est perdu.");
        }
        if (d.enRaid()) {
            throw refus("crac.terrain.en_raid", "Impossible pendant un raid.");
        }
        return d;
    }

    // ---------------------------------------------------------------------------------------------- argent

    /** Débite, fait, et rend l'argent si « faire » échoue (refus ou erreur). */
    private static Reponse payer(Dossier d, long montant, String motif, Supplier<Reponse> faire) {
        if (montant > 0 && !PontClans.get().debiter(d.clan, montant, motif, d.joueur)) {
            throw refus("crac.terrain.pas_assez", "Il faut %s hérals dans la banque du clan.", montant);
        }
        boolean fait = false;
        try {
            Reponse r = faire.get();
            fait = r.ok();
            return r;
        } finally {
            if (!fait && montant > 0) {
                PontClans.get().crediter(d.clan, montant, motif, d.joueur);
            }
        }
    }

    /** Titre de l'article ; rend son prix en un seul geste : l'achat, et le déblocage s'il n'est pas encore fait. */
    private static long permis(Dossier d, Article a) {
        PrixTerrains.Prix p = PrixTerrains.get().prix(a);
        if (!p.enVente()) {
            throw refus("crac.terrain.pas_en_vente", "« %s » ne s'achète pas : on le trouve sur la carte.", nom(a));
        }
        titre(d, a);
        return p.achat() + (d.base.debloque(a) ? 0 : p.deblocage());
    }

    private static void titre(Dossier d, Article a) {
        int t = PrixTerrains.get().prix(a).titre();
        if (d.base.titre < t) {
            throw refus("crac.terrain.titre", "« %s » demande le titre de terrain %s.", nom(a), t);
        }
    }

    private static void journal(Dossier d, String cle, String... args) {
        String[] t = new String[args.length + 1];
        t[0] = d.auteur;
        System.arraycopy(args, 0, t, 1, args.length);
        try {
            PontClans.get().journal(d.clan, "crac.journal.terrain." + cle, t);
        } catch (RuntimeException | LinkageError e) {
            Crac.LOGGER.warn("[CRac terrains] journal du clan {} : {}", d.clan, e.toString());   // ne défait jamais un achat déjà écrit
        }
        Crac.LOGGER.info("[CRac terrains] clan {} : {} {} par {}", d.clan, cle, String.join(" ", args), d.auteur);
    }

    /** Débloque un article pour la saison (un titre ou un passe-partout aussi). */
    public static Reponse debloquer(ServerPlayer p, Article a) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.MANAGE, a != Article.TITRE_1);
            PrixTerrains.Prix prix = PrixTerrains.get().prix(a);
            if (!prix.enVente() || a.genre == Article.Genre.RAID || a.genre == Article.Genre.FUSIBLE) {
                throw refus("crac.terrain.pas_a_debloquer", "« %s » ne se débloque pas.", nom(a));
            }
            if (d.base.debloque(a)) {
                throw refus("crac.terrain.deja_debloque", "« %s » est déjà débloqué.", nom(a));
            }
            titre(d, a);
            return payer(d, prix.deblocage(), "terrain : déblocage", () -> {
                d.base.debloques.add(a);
                d.ecrire();
                journal(d, "debloque." + a.id);
                return Reponse.oui("crac.terrain.debloque", "« %s » est débloqué pour toute la saison.", nom(a));
            });
        });
    }

    // ---------------------------------------------------------------------------------------------- terrain

    /** Ce que coûte ce terrain libre à ce clan : premier titre (déblocage compris), ou un déménagement. */
    static long prixPrise(@Nullable BaseClan b) {
        PrixTerrains px = PrixTerrains.get();
        if (b != null && b.titre > 0) {
            return px.demenagement;
        }
        PrixTerrains.Prix t = px.prix(Article.TITRE_1);
        return t.achat() + (b != null && b.debloque(Article.TITRE_1) ? 0 : t.deblocage());
    }

    /** Prend ce terrain libre ; si le clan en a déjà un, il déménage avec toute sa base. */
    public static Reponse prendre(ServerPlayer p, String terrain) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.MANAGE, false);
            TerrainsDonnees dt = TerrainsDonnees.get(d.server);
            Terrain t = ListeTerrains.get().terrain(terrain);
            if (t == null || dt.clan(t.id()) != null) {
                throw refus("crac.terrain.pris", "Ce terrain est déjà pris.");
            }
            if (PlanTerrain.get(d.server, d.base) == null || PlanTerrain.get(d.server, (BaseClan) null) == null) {
                throw refus("crac.terrain.dessin", "Ce bâtiment n'est pas encore prêt sur le serveur : rien n'est débité, préviens le staff.");
            }
            UUID groupe = PontClans.get().groupe(d.server, d.joueur);
            if (groupe == null) {
                throw refus("crac.terrain.sans_clan", "Il faut un clan pour avoir un terrain.");
            }
            boolean premier = d.base.titre == 0;
            return payer(d, prixPrise(d.base), premier ? "terrain de clan" : "terrain : déménagement", () -> {
                if (premier) {
                    d.base.debloques.add(Article.TITRE_1);
                    d.base.titre = 1;
                }
                installer(d.server, d.clan, groupe, d.base, t);
                journal(d, d.terrain == null ? "pris" : "demenage");
                return d.terrain == null ? Reponse.oui("crac.terrain.pris_ok", "Ce terrain est à ton clan : la maison se monte.")
                    : Reponse.oui("crac.terrain.demenage_ok", "Ta base déménage ici, avec tout ce qu'elle contient.");
            });
        });
    }

    /** Le clan passe sur ce terrain (sans rien payer) : base, cœur et contenu le suivent. */
    static void installer(MinecraftServer server, UUID clan, UUID groupe, BaseClan base, Terrain t) {
        ServerLevel level = monde(server);
        TerrainsDonnees dt = TerrainsDonnees.get(server);
        Terrain avant = ListeTerrains.get().terrain(dt.terrain(clan));
        boolean coeur = base.coeurGarde || avant != null && coeurChezLui(server, groupe, avant);
        Stockages.fermerTous(base);
        if (base.maison == 0) {
            base.maison = 1;
        }
        if (avant != null) {
            ClaimsTerrains.retirer(level, avant);
        }
        dt.donner(clan, t.id());
        ClaimsTerrains.poser(level, t, groupe);
        base.coeurGarde = false;
        placerCoeur(server, groupe, base, t, coeur);
        base.ecrireMaintenant(server, clan);
        dt.ecrireMaintenant(server);
        if (avant != null) {
            Travaux.demander(level, avant);
        }
        Travaux.demander(level, t);
        accueil(server, base, t);
    }

    /** Le point de retour à la base suit la maison. */
    private static void accueil(MinecraftServer server, BaseClan base, Terrain t) {
        PlanTerrain p = PlanTerrain.get(server, base);
        if (p != null) {
            ClaimsTerrains.home(monde(server), t, p.reapparition);
        }
    }

    private static boolean coeurChezLui(MinecraftServer server, UUID groupe, Terrain t) {
        GlobalPos g = CoeursClans.place(server, groupe);
        return g != null && g.dimension() == Level.OVERWORLD && t.contient(g.pos());
    }

    /** Le cœur va à la place prévue de la maison d'aujourd'hui (ou attend avec la base si elle n'en a pas). */
    private static void placerCoeur(MinecraftServer server, UUID groupe, BaseClan base, Terrain t, boolean coeur) {
        if (!coeur) {
            return;
        }
        PlanTerrain p = PlanTerrain.get(server, base);
        PlanTerrain.Place place = p == null ? null : p.libre(TypePlace.COEUR, java.util.Set.of(), null);
        if (place == null) {
            base.coeurGarde = true;
            CoeursClans.deplacerAvecLaBase(server, groupe, null);
        } else {
            CoeursClans.deplacerAvecLaBase(server, groupe, GlobalPos.of(Level.OVERWORLD, t.monde(place.pos())));
        }
    }

    /** Rend le terrain ; la base (meubles, contenu, fusibles, cœur) attend le prochain. */
    public static Reponse quitter(ServerPlayer p) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.MANAGE, true);
            liberer(d.server, d.clan);
            journal(d, "quitte");
            return Reponse.oui("crac.terrain.quitte", "Terrain rendu. Ta base et tout son contenu attendent ton prochain terrain.");
        });
    }

    /** Le terrain de ce clan redevient libre ; sa base est gardée. */
    static void liberer(MinecraftServer server, UUID clan) {
        ServerLevel level = monde(server);
        TerrainsDonnees dt = TerrainsDonnees.get(server);
        String id = dt.terrain(clan);
        if (id == null) {
            return;
        }
        BaseClan base = BaseClan.get(server, clan);
        Stockages.fermerTous(base);
        Terrain t = ListeTerrains.get().terrain(id);
        if (t != null) {
            Claim c = ClaimsTerrains.claim(level, t);
            if (c != null && coeurChezLui(server, c.groupId(), t)) {
                base.coeurGarde = true;
                CoeursClans.deplacerAvecLaBase(server, c.groupId(), null);
            }
            ClaimsTerrains.retirer(level, t);
        }
        dt.donner(clan, null);
        base.ecrireMaintenant(server, clan);
        dt.ecrireMaintenant(server);
        if (t != null) {
            Travaux.demander(level, t);
        }
    }

    /** Clan dissous : terrain rendu, base effacée ; son fichier est copié à côté pour le staff. */
    public static void dissoudre(MinecraftServer server, UUID clan) {
        if (!SafeSavedData.dataFile(server.overworld(), BaseClan.id(clan)).toFile().isFile() && TerrainsDonnees.get(server).terrain(clan) == null) {
            return;
        }
        liberer(server, clan);
        BaseClan b = BaseClan.get(server, clan);
        b.ecrireMaintenant(server, clan);
        SafeSavedData.copyAside(SafeSavedData.dataFile(server.overworld(), BaseClan.id(clan)), "dissous");
        b.vider();
        b.ecrireMaintenant(server, clan);
        Crac.LOGGER.info("[CRac terrains] clan {} dissous : son terrain est libre", clan);
    }

    /** {@code /base effacer} sur un terrain : rendu, la base du clan est gardée. */
    public static void rendre(MinecraftServer server, Claim c) {
        UUID clan = TerrainsDonnees.get(server).clan(c.terrain());
        if (clan != null) {
            liberer(server, clan);
        } else {
            fr.heraliz.crac.claim.ClaimData.get(monde(server)).removeByAnchor(c.anchor());
        }
    }

    /**
     * Remise à zéro du serveur ({@code /wipe}) : tous les terrains rendus, toutes les bases vidées ; les objets à garder
     * ({@code garder}) sont mis de côté pour le chef du groupe du clan. Rend le nombre de terrains rendus.
     */
    public static int toutEffacer(MinecraftServer server, java.util.function.Predicate<ItemStack> garder, Map<UUID, List<ItemStack>> rendus) {
        Map<String, UUID> prises = TerrainsDonnees.get(server).prises();
        java.util.Set<UUID> clans = new java.util.LinkedHashSet<>(prises.values());
        String avant = BaseClan.id(new UUID(0, 0)).replaceAll("[0-9a-f]{8}-.*", "");
        String[] fichiers = SafeSavedData.dataFile(server.overworld(), "x").getParent().toFile().list();
        for (String f : fichiers == null ? new String[0] : fichiers) {
            if (f.startsWith(avant) && f.endsWith(".dat")) {
                try {
                    clans.add(UUID.fromString(f.substring(avant.length(), f.length() - 4)));
                } catch (IllegalArgumentException e) {
                    Crac.LOGGER.warn("[CRac terrains] fichier ignoré : {}", f);
                }
            }
        }
        for (UUID clan : clans) {
            liberer(server, clan);
            BaseClan b = BaseClan.get(server, clan);
            UUID gid = fr.heraliz.crac.heraliz.BasesClans.groupeDuClan(server, clan);
            fr.heraliz.crac.group.Group g = gid == null ? null : fr.heraliz.crac.group.GroupData.get(server).getById(gid);
            List<Meuble> meubles = new ArrayList<>(b.meubles.values());
            meubles.addAll(b.reserve);
            for (Meuble m : meubles) {
                fr.heraliz.crac.bases.WipeBases.garderDe(new net.minecraft.world.SimpleContainer(m.cases), g == null ? null : g.owner(), garder, rendus);
            }
            b.vider();
            b.ecrireMaintenant(server, clan);
        }
        return prises.size();
    }

    // ---------------------------------------------------------------------------------------------- bâtiments

    /** Achète un titre, une maison, un contour, une alarme, ou une dépendance du côté {@code ou} (« gauche », « droite »). */
    public static Reponse acheter(ServerPlayer p, Article a, String ou) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.MANAGE, true);
            long prix = permis(d, a);
            BaseClan b = d.base;
            return switch (a.genre) {
                case TITRE -> {
                    suivant(a, b.titre, 1);
                    yield payer(d, prix, "terrain : titre " + a.niveau, () -> {
                        b.titre = a.niveau;
                        return fini(d, a, false);
                    });
                }
                case MAISON -> {
                    suivant(a, b.maison, 1);
                    yield batir(d, a, prix, () -> b.maison = a.niveau);
                }
                case CONTOUR -> {
                    suivant(a, b.contour, 4);
                    yield batir(d, a, prix, () -> b.contour = a.niveau);
                }
                case ALARME -> {
                    int i = placeAlarme(b, ou);
                    if (b.alarmes[i] == a.niveau) {
                        throw refus("crac.terrain.deja_la", "Ton clan a déjà « %s ».", nom(a));
                    }
                    yield payer(d, prix, "terrain : alarme " + a.niveau, () -> {
                        b.alarmes[i] = a.niveau;
                        return fini(d, a, true);
                    });
                }
                case DEPENDANCE -> {
                    int cote = cote(ou);
                    if (b.dependances[cote] != null) {
                        throw refus("crac.terrain.cote_pris", "Ce côté a déjà une dépendance : démolis-la d'abord.");
                    }
                    if (b.dependances[1 - cote] == a) {
                        throw refus("crac.terrain.deja_la", "Ton clan a déjà « %s ».", nom(a));
                    }
                    if ((b.dependances[0] == null ? 0 : 1) + (b.dependances[1] == null ? 0 : 1) >= PrixTerrains.get().dependancesMax) {
                        throw refus("crac.terrain.dependances_max", "Ton clan a déjà toutes ses dépendances.");
                    }
                    yield batir(d, a, prix, () -> b.dependances[cote] = a);
                }
                default -> throw refus("crac.terrain.pas_encore", "« %s » ne s'achète pas ici.", nom(a));
            };
        });
    }

    /** Plus haut que ce que le clan a, de {@code pas} niveaux au plus. */
    private static void suivant(Article a, int la, int pas) {
        if (a.niveau <= la) {
            throw refus("crac.terrain.deja_la", "Ton clan a déjà « %s ».", nom(a));
        }
        if (a.niveau > la + pas) {
            throw refus("crac.terrain.dans_l_ordre", "Il faut d'abord le niveau juste avant.");
        }
    }

    /** Place d'alarme demandée (« 0 » à « 2 »), ou la première libre si rien n'est demandé. */
    private static int placeAlarme(BaseClan b, String ou) {
        for (int i = 0; i < b.alarmes.length; i++) {
            if (ou.isEmpty() ? b.alarmes[i] == 0 : ou.equals(String.valueOf(i))) {
                return i;
            }
        }
        throw refus("crac.terrain.alarmes_pleines", "Les trois places d'alarme sont prises.");
    }

    private static int cote(String ou) {
        for (int i = 0; i < 2; i++) {
            if (BaseClan.COTES[i].equals(ou)) {
                return i;
            }
        }
        throw refus("crac.terrain.pas_encore", "« %s » ne s'achète pas ici.", ou);
    }

    /**
     * Change un bâtiment : le nouveau plan est vérifié avant de payer, puis les meubles sont reposés dans les places du même
     * type (d'abord au même nom) ; ceux qui n'ont plus de place vont dans la réserve, pleins.
     */
    private static Reponse batir(Dossier d, Article a, long prix, Runnable change) {
        BaseClan b = d.base;
        int maison = b.maison, contour = b.contour;
        Article g = b.dependances[0], dr = b.dependances[1];
        return payer(d, prix, "terrain : " + a.id.replace('_', ' '), () -> {
            change.run();
            PlanTerrain p = PlanTerrain.get(d.server, b);
            if (p == null) {
                b.maison = maison;
                b.contour = contour;
                b.dependances[0] = g;
                b.dependances[1] = dr;
                return Reponse.non("crac.terrain.dessin", "Ce bâtiment n'est pas encore prêt sur le serveur : rien n'est débité, préviens le staff.");
            }
            replacer(d, p);
            return fini(d, a, true);
        });
    }

    private static void replacer(Dossier d, PlanTerrain p) {
        Stockages.fermerTous(d.base);
        Map<String, Meuble> avant = new LinkedHashMap<>(d.base.meubles), apres = new LinkedHashMap<>();
        // d'abord ceux qui retrouvent leur place, puis les autres dans ce qui reste
        avant.forEach((cle, m) -> {
            PlanTerrain.Place la = p.places.get(cle);
            if (la != null && la.type() == m.article.place) {
                apres.put(cle, m);
            }
        });
        List<Meuble> reserve = new ArrayList<>();
        avant.forEach((cle, m) -> {
            if (apres.get(cle) != m) {
                PlanTerrain.Place ailleurs = p.libre(m.article.place, apres.keySet(), null);
                if (ailleurs == null) {
                    reserve.add(m);
                } else {
                    apres.put(ailleurs.cle(), m);
                }
            }
        });
        d.base.meubles.clear();
        d.base.meubles.putAll(apres);
        d.base.reserve.addAll(reserve);
        d.base.fenetres.keySet().retainAll(p.fenetres.keySet());
        ServerLevel level = monde(d.server);
        Claim c = ClaimsTerrains.claim(level, d.terrain);
        if (c != null) {
            placerCoeur(d.server, c.groupId(), d.base, d.terrain, coeurChezLui(d.server, c.groupId(), d.terrain));
        }
        accueil(d.server, d.base, d.terrain);
    }

    private static Reponse fini(Dossier d, Article a, boolean travaux) {
        if (!d.base.debloque(a)) {   // payé avec l'achat
            d.base.debloques.add(a);
        }
        d.ecrire();
        if (travaux) {
            d.travaux();
        }
        journal(d, "achat." + a.id);
        return Reponse.oui("crac.terrain.achete", "« %s » : c'est fait.", nom(a));
    }

    /** Démolit une dépendance : ses meubles (pleins) et ses fusibles vont dans la réserve. Rien n'est remboursé. */
    public static Reponse demolir(ServerPlayer p, String ou) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.MANAGE, true);
            int cote = cote(ou);
            BaseClan b = d.base;
            Article a = b.dependances[cote];
            if (a == null) {
                throw refus("crac.terrain.rien_la", "Il n'y a rien ici.");
            }
            Boitier bo = b.boitiers.get(ou);
            int aRanger = bo == null ? 0 : bo.bons() + bo.grilles();
            if (aRanger > libres(b.fusiblesReserve)) {
                throw refus("crac.terrain.reserve_pleine", "La réserve de fusibles est pleine.");
            }
            b.dependances[cote] = null;
            PlanTerrain plan = PlanTerrain.get(d.server, b);
            if (plan == null) {
                b.dependances[cote] = a;
                throw refus("crac.terrain.dessin", "Ce bâtiment n'est pas encore prêt sur le serveur : rien n'est débité, préviens le staff.");
            }
            if (bo != null) {
                for (byte f : bo.cases) {
                    if (f != 0) {
                        b.fusiblesReserve.cases[caseLibre(b.fusiblesReserve)] = f;
                    }
                }
                b.boitiers.remove(ou);
            }
            replacer(d, plan);
            d.ecrire();
            d.travaux();
            journal(d, "demoli." + a.id);
            return Reponse.oui("crac.terrain.demoli", "« %s » démoli : meubles et fusibles sont dans la réserve.", nom(a));
        });
    }

    // ---------------------------------------------------------------------------------------------- meubles

    private static PlanTerrain.Place place(Dossier d, String cle) {
        PlanTerrain p = PlanTerrain.get(d.server, d.base);
        PlanTerrain.Place pl = p == null ? null : p.places.get(cle);
        if (pl == null) {
            throw refus("crac.terrain.place_inconnue", "Cette place n'existe plus.");
        }
        return pl;
    }

    /**
     * Achète un meuble pour cette place libre, ou un plus grand à la place d'un meuble du même genre (le contenu reste).
     * Sans place ({@code cle} vide), il attend dans la réserve du clan.
     */
    public static Reponse meubler(ServerPlayer p, Article a, String cle) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.MANAGE, true);
            if (a.genre != Article.Genre.MEUBLE) {
                throw refus("crac.terrain.pas_encore", "« %s » ne s'achète pas ici.", nom(a));
            }
            long prix = permis(d, a);
            if (cle.isEmpty()) {
                if (d.base.reserve.size() >= RESERVE_MAX) {
                    throw refus("crac.terrain.reserve_meubles", "La réserve du clan est pleine : pose ou revends d'abord un meuble.");
                }
                return payer(d, prix, "terrain : " + a.id.replace('_', ' '), () -> {
                    d.base.reserve.add(new Meuble(a));
                    return fini(d, a, false);
                });
            }
            PlanTerrain.Place pl = place(d, cle);
            if (pl.type() != a.place) {
                throw refus("crac.terrain.mauvaise_place", "« %s » ne va pas à cette place.", nom(a));
            }
            Meuble la = d.base.meubles.get(cle);
            if (la != null && (!la.article.stockage() || a.cases < la.article.cases || a == la.article || a.cases == la.article.cases && !a.cle)) {
                throw refus("crac.terrain.place_prise", "Cette place est prise : reprends d'abord son meuble, ou choisis-en un plus grand.");
            }
            long rendu = la == null ? 0 : PrixTerrains.get().revente(la.article);
            return payer(d, prix, "terrain : " + a.id.replace('_', ' '), () -> {
                if (la == null) {
                    d.base.meubles.put(cle, new Meuble(a));
                } else {
                    Stockages.fermer(la);
                    if (!la.agrandir(a)) {
                        return Reponse.non("crac.terrain.place_prise", "Cette place est prise : reprends d'abord son meuble, ou choisis-en un plus grand.");
                    }
                }
                Reponse r = fini(d, a, true);
                if (rendu > 0) {
                    PontClans.get().crediter(d.clan, rendu, "terrain : reprise de l'ancien meuble", d.joueur);
                }
                return r;
            });
        });
    }

    /** Reprend un meuble vide : il va dans la réserve et se repose ailleurs sans payer. */
    public static Reponse reprendre(ServerPlayer p, String cle) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.BUILD, true);
            Meuble m = d.base.meubles.get(cle);
            if (m == null) {
                throw refus("crac.terrain.rien_la", "Il n'y a rien ici.");
            }
            vide(m);
            d.base.meubles.remove(cle);
            d.base.reserve.add(m);
            d.ecrire();
            d.travaux();
            journal(d, "repris." + m.article.id);
            return Reponse.oui("crac.terrain.repris", "« %s » est dans la réserve.", nom(m.article));
        });
    }

    private static void vide(Meuble m) {
        Stockages.fermer(m);
        if (!m.vide()) {
            throw refus("crac.terrain.pas_vide", "« %s » n'est pas vide.", nom(m.article));
        }
    }

    private static Meuble enReserve(Dossier d, int i, Article a) {
        // l'article attendu est donné par l'écran : la réserve a pu bouger entre-temps
        if (i < 0 || i >= d.base.reserve.size() || d.base.reserve.get(i).article != a) {
            throw refus("crac.terrain.reserve_change", "La réserve a changé : regarde encore.");
        }
        return d.base.reserve.get(i);
    }

    /** Repose un meuble de la réserve dans une place libre. */
    public static Reponse reposer(ServerPlayer p, int i, Article a, String cle) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.BUILD, true);
            Meuble m = enReserve(d, i, a);
            PlanTerrain.Place pl = place(d, cle);
            if (pl.type() != m.article.place) {
                throw refus("crac.terrain.mauvaise_place", "« %s » ne va pas à cette place.", nom(a));
            }
            if (d.base.meubles.containsKey(cle)) {
                throw refus("crac.terrain.place_prise", "Cette place est prise : reprends d'abord son meuble, ou choisis-en un plus grand.");
            }
            d.base.reserve.remove(i);
            d.base.meubles.put(cle, m);
            d.ecrire();
            d.travaux();
            journal(d, "pose." + m.article.id);
            return Reponse.oui("crac.terrain.repose", "« %s » est posé.", nom(m.article));
        });
    }

    /** Repose tous les meubles de la réserve qui trouvent une place libre de leur type. */
    public static Reponse toutReposer(ServerPlayer p) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.BUILD, true);
            PlanTerrain plan = PlanTerrain.get(d.server, d.base);
            int n = 0;
            for (java.util.Iterator<Meuble> it = d.base.reserve.iterator(); plan != null && it.hasNext(); ) {
                Meuble m = it.next();
                PlanTerrain.Place pl = plan.libre(m.article.place, d.base.meubles.keySet(), null);
                if (pl != null) {
                    it.remove();
                    d.base.meubles.put(pl.cle(), m);
                    n++;
                }
            }
            if (n == 0) {
                throw refus("crac.terrain.rien_a_poser", "Rien à poser, ou plus de place libre.");
            }
            d.ecrire();
            d.travaux();
            journal(d, "tout_pose", String.valueOf(n));
            return Reponse.oui("crac.terrain.tout_pose", "%s meuble(s) posé(s).", n);
        });
    }

    /** Revend un meuble vide, de la réserve ({@code cle} null) ou de sa place. */
    public static Reponse vendre(ServerPlayer p, int i, Article a, @Nullable String cle) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.MANAGE, true);
            Meuble m = cle == null ? enReserve(d, i, a) : d.base.meubles.get(cle);
            if (m == null || m.article != a) {
                throw refus("crac.terrain.rien_la", "Il n'y a rien ici.");
            }
            vide(m);
            if (cle == null) {
                d.base.reserve.remove(i);
            } else {
                d.base.meubles.remove(cle);
            }
            d.ecrire();   // le meuble d'abord, l'argent ensuite : un plantage entre les deux ne rend jamais deux fois
            long rendu = PrixTerrains.get().revente(a);
            if (rendu > 0) {
                PontClans.get().crediter(d.clan, rendu, "terrain : revente", d.joueur);
            }
            if (cle != null) {
                d.travaux();
            }
            journal(d, "vendu." + a.id);
            return Reponse.oui("crac.terrain.vendu", "« %s » revendu : %s hérals dans la banque du clan.", nom(a), rendu);
        });
    }

    // ---------------------------------------------------------------------------------------------- fusibles

    /** Meubles que garde la réserve du clan pour un achat sans place (un meuble plein y va toujours). */
    private static final int RESERVE_MAX = 64;
    /** Nom de la réserve de fusibles dans les demandes. */
    public static final String RESERVE = "reserve";

    private static Boitier boitier(Dossier d, String ou) {
        Boitier b = RESERVE.equals(ou) ? d.base.fusiblesReserve : d.base.boitier(ou);
        if (b == null) {
            throw refus("crac.terrain.sans_boitier", "Ce bâtiment n'a pas de boîtier.");
        }
        return b;
    }

    private static int caseLibre(Boitier b) {
        for (int i = 0; i < b.taille(); i++) {
            if (b.vide(i)) {
                return i;
            }
        }
        return -1;
    }

    private static int libres(Boitier b) {
        return b.taille() - b.bons() - b.grilles();
    }

    private static void rangee(Dossier d, String ou, Boitier b, int i) {
        // un boîtier dont le réglage a baissé garde ses cases en trop, mais n'y reçoit plus rien
        Article bati = d.base.batiment(ou);
        int n = RESERVE.equals(ou) ? b.taille() : bati == null ? 0 : PrixTerrains.get().defense(bati.id).cases();
        if (i < 0 || i >= n || !b.vide(i)) {
            throw refus("crac.terrain.case_prise", "Cette case n'est pas libre.");
        }
    }

    /** Pose un fusible de l'inventaire du joueur dans un boîtier ({@code i} -1 : première case libre). */
    public static Reponse poserFusible(ServerPlayer p, String ou, int i, Article f) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.BUILD, true);
            Boitier b = RESERVE.equals(ou) ? null : boitier(d, ou);
            if (b == null || Boitier.rang(f) == 0) {
                throw refus("crac.terrain.sans_boitier", "Ce bâtiment n'a pas de boîtier.");
            }
            int c = i < 0 ? caseLibre(b) : i;
            rangee(d, ou, b, c);
            int ouDansLeSac = -1;
            for (int k = 0; k < p.getInventory().getContainerSize(); k++) {
                if (p.getInventory().getItem(k).getItem() instanceof FusibleItem fi && fi.article == f) {
                    ouDansLeSac = k;
                    break;
                }
            }
            if (ouDansLeSac < 0) {
                throw refus("crac.terrain.pas_de_fusible", "Tu n'as pas de « %s » sur toi.", nom(f));
            }
            // le joueur écrit d'abord : un plantage entre les deux ne donne jamais deux fusibles
            p.getInventory().removeItem(ouDansLeSac, 1);
            b.cases[c] = (byte) Boitier.rang(f);
            p.inventoryMenu.broadcastChanges();
            Joueurs.ecrire(p);
            d.ecrire();
            d.travaux();
            journal(d, "fusible_pose." + f.id);
            return Reponse.oui("crac.terrain.fusible_pose", "« %s » posé : défense %s.", nom(f), d.base.defense(ou));
        });
    }

    /** Pose dans ce boîtier tous les fusibles que le joueur a sur lui, les plus forts d'abord, tant qu'il y a des cases. */
    public static Reponse toutPoserFusibles(ServerPlayer p, String ou) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.BUILD, true);
            Boitier b = RESERVE.equals(ou) ? null : boitier(d, ou);
            Article bati = d.base.batiment(ou);
            if (b == null || bati == null) {
                throw refus("crac.terrain.sans_boitier", "Ce bâtiment n'a pas de boîtier.");
            }
            int cases = Math.min(b.taille(), PrixTerrains.get().defense(bati.id).cases()), n = 0, c = 0;
            net.minecraft.world.entity.player.Inventory inv = p.getInventory();
            for (int rang = 4; rang > 0; rang--) {
                for (int k = 0; k < inv.getContainerSize(); k++) {
                    while (inv.getItem(k).getItem() instanceof FusibleItem f && Boitier.rang(f.article) == rang) {
                        while (c < cases && !b.vide(c)) {
                            c++;
                        }
                        if (c >= cases) {
                            break;
                        }
                        inv.removeItem(k, 1);
                        b.cases[c] = (byte) rang;
                        n++;
                    }
                }
            }
            if (n == 0) {
                throw refus("crac.terrain.rien_a_poser", "Rien à poser, ou plus de place libre.");
            }
            p.inventoryMenu.broadcastChanges();
            Joueurs.ecrire(p);   // le joueur d'abord, comme pour un seul
            d.ecrire();
            d.travaux();
            journal(d, "fusibles_poses", String.valueOf(n));
            return Reponse.oui("crac.terrain.fusibles_poses", "%s fusible(s) posé(s) : défense %s.", n, d.base.defense(ou));
        });
    }

    /** Retire un fusible bon d'un boîtier (ou de la réserve) : il revient dans l'inventaire du joueur. */
    public static Reponse retirerFusible(ServerPlayer p, String ou, int i) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.MANAGE, true);
            Boitier b = boitier(d, ou);
            Article f = bon(b, i);
            ItemStack s = new ItemStack(ContenuTerrains.FUSIBLES.get(f).get());
            if (!Joueurs.place(p, s)) {
                throw refus("crac.terrain.inventaire_plein", "Fais une place dans ton inventaire.");
            }
            b.cases[i] = 0;
            d.ecrire();   // le boîtier d'abord
            p.getInventory().add(s);
            p.inventoryMenu.broadcastChanges();
            Joueurs.ecrire(p);
            d.travaux();
            journal(d, "fusible_retire." + f.id);
            return Reponse.oui("crac.terrain.fusible_retire", "« %s » repris.", nom(f));
        });
    }

    private static Article bon(Boitier b, int i) {
        Article f = b.fusible(i, true);
        if (f == null) {
            throw b.fusible(i, false) != null ? refus("crac.terrain.fusible_grille", "Ce fusible est grillé : répare-le d'abord.")
                : refus("crac.terrain.rien_la", "Il n'y a rien ici.");
        }
        return f;
    }

    /** Passe un fusible bon d'un boîtier à un autre ({@code vers} : première case libre si {@code j} vaut -1). */
    public static Reponse passerFusible(ServerPlayer p, String ou, int i, String vers, int j) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.BUILD, true);
            Boitier a = boitier(d, ou), b = boitier(d, vers);
            Article f = bon(a, i);
            int c = j < 0 ? caseLibre(b) : j;
            rangee(d, vers, b, c);
            b.cases[c] = a.cases[i];
            a.cases[i] = 0;
            d.ecrire();
            d.travaux();
            journal(d, "fusible_passe." + f.id);
            return Reponse.oui("crac.terrain.fusible_passe", "« %s » déplacé.", nom(f));
        });
    }

    /** Achète un fusible en vente : il arrive dans l'inventaire du joueur. */
    public static Reponse acheterFusible(ServerPlayer p, Article f) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.MANAGE, true);
            if (Boitier.rang(f) == 0) {
                throw refus("crac.terrain.pas_encore", "« %s » ne s'achète pas ici.", nom(f));
            }
            permis(d, f);
            ItemStack s = new ItemStack(ContenuTerrains.FUSIBLES.get(f).get());
            if (!Joueurs.place(p, s)) {
                throw refus("crac.terrain.inventaire_plein", "Fais une place dans ton inventaire.");
            }
            return payer(d, PrixTerrains.get().prix(f).achat(), "terrain : fusible", () -> {
                p.getInventory().add(s);
                p.inventoryMenu.broadcastChanges();
                Joueurs.ecrire(p);
                journal(d, "achat." + f.id);
                return Reponse.oui("crac.terrain.fusible_achete", "« %s » est dans ton inventaire.", nom(f));
            });
        });
    }

    /** Ce que coûte la réparation d'une case ({@code i} -1 : tous les fusibles grillés du boîtier). */
    static long prixReparation(Boitier b, int i) {
        long n = 0;
        for (int k = i < 0 ? 0 : i; k < (i < 0 ? b.taille() : Math.min(b.taille(), i + 1)); k++) {
            Article f = b.fusible(k, false);
            n += f == null ? 0 : PrixTerrains.get().reparation(f);
        }
        return n;
    }

    /** Répare un fusible grillé, ou tous ceux du boîtier ({@code i} -1), avec la banque du clan : tout ou rien. */
    public static Reponse reparer(ServerPlayer p, String ou, int i) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.MANAGE, true);
            Boitier b = boitier(d, ou);
            int avant = b.grilles();
            if (i < 0 ? avant == 0 : b.fusible(i, false) == null) {
                throw refus("crac.terrain.rien_a_reparer", "Aucun fusible grillé ici.");
            }
            return payer(d, prixReparation(b, i), "terrain : réparation de fusibles", () -> {
                for (int k = 0; k < b.taille(); k++) {
                    if (i < 0 || k == i) {
                        b.cases[k] = (byte) Math.abs(b.cases[k]);
                    }
                }
                d.ecrire();
                d.travaux();
                int n = avant - b.grilles();
                journal(d, "fusibles_repares", String.valueOf(n));
                return Reponse.oui("crac.terrain.fusibles_repares", "%s fusible(s) réparé(s).", n);
            });
        });
    }

    // ---------------------------------------------------------------------------------------------- loyer, entretien

    /**
     * Loyers ({@code loyer} de {@code terrains_prix.json} ; éteint à 0) : appelé toutes les 5 secondes, ne lit que l'heure
     * de chaque base prise. Trop de refus de suite : le terrain est rendu, la base gardée.
     */
    static void loyers(MinecraftServer server, long maintenant) {
        PrixTerrains px = PrixTerrains.get();
        if (px.loyer <= 0) {
            return;
        }
        long duree = px.loyerHeures * 3_600_000L;
        TerrainsDonnees.get(server).prises().forEach((terrain, clan) -> {
            BaseClan b = BaseClan.get(server, clan);
            if (b.loyerLe == 0 || b.loyerLe > maintenant + duree) {
                b.loyerLe = maintenant + duree;
                b.setDirty();
            }
            if (b.loyerLe > maintenant) {
                return;
            }
            b.loyerLe = maintenant + duree;   // serveur arrêté longtemps : un seul loyer dû
            if (PontClans.get().debiter(clan, px.loyer, "terrain : loyer", null)) {
                b.loyerRetards = 0;
                b.ecrireMaintenant(server, clan);
                return;
            }
            b.loyerRetards++;
            b.ecrireMaintenant(server, clan);
            PontClans.get().journal(clan, "crac.journal.terrain.loyer_impaye", String.valueOf(b.loyerRetards), String.valueOf(px.loyerRetards));
            if (b.loyerRetards >= px.loyerRetards) {
                b.loyerRetards = 0;
                liberer(server, clan);
                PontClans.get().journal(clan, "crac.journal.terrain.loyer_rendu");
                Crac.LOGGER.info("[CRac terrains] clan {} : loyer impayé, terrain {} rendu", clan, terrain);
            }
        });
    }

    /** Au démarrage : chaque terrain pris a sa zone (fichier des zones remis à la main, prise interrompue…). */
    static void verifierZones(MinecraftServer server) {
        ServerLevel level = monde(server);
        TerrainsDonnees.get(server).prises().forEach((id, clan) -> {
            Terrain t = ListeTerrains.get().terrain(id);
            if (t == null) {
                Crac.LOGGER.error("[CRac terrains] le terrain « {} » du clan {} n'est plus dans terrains.json : sa base attend, rien n'est perdu", id, clan);
                return;
            }
            if (ClaimsTerrains.claim(level, t) == null) {
                UUID g = fr.heraliz.crac.heraliz.BasesClans.groupeDuClan(server, clan);
                if (g != null) {
                    ClaimsTerrains.poser(level, t, g);
                    accueil(server, BaseClan.get(server, clan), t);
                }
            }
        });
    }
}
