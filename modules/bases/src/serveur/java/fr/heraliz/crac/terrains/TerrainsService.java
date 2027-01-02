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
 * Tout ce qu'un clan fait de son terrain : le prendre, le quitter, déménager, acheter, placer ses meubles et ses
 * fusibles. Chaque demande est vérifiée ici (droit de clan, maison, place, argent) et rien ne change avant que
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
                PlacesLibres.change(this.server, this.terrain);
            }
        }

        boolean enRaid() {
            Claim c = this.terrain == null ? null : ClaimsTerrains.claim(monde(this.server), this.terrain);
            return RaidsTerrain.occupe(this.base) || c != null && RaidBlockManager.isRaidBlocked(monde(this.server), c.groupId());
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
            int minutes = RaidsTerrain.encoreOuvert(d.base);
            if (minutes > 0) {
                throw refus("crac.terrain.en_raid_minutes", "Ta base est encore ouverte : réessaie dans %s min.", minutes);
            }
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

    /** Le prix de l'article, s'il est en vente et que la maison du clan suffit. */
    private static long prix(Dossier d, Article a) {
        PrixTerrains.Prix p = PrixTerrains.get().prix(a);
        if (!p.enVente()) {
            throw refus("crac.terrain.pas_en_vente", "« %s » ne s'achète pas : on le trouve sur la carte.", nom(a));
        }
        if (d.base.maison < p.maison()) {
            throw refus("crac.terrain.maison", "Il faut d'abord la maison %s.", p.maison());
        }
        return p.montant();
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

    // ---------------------------------------------------------------------------------------------- terrain

    /** Ce que coûte ce terrain libre à ce clan : le premier, maison comprise, ou un déménagement. */
    /** Ce terrain peut être pris tout de suite. */
    public static boolean libre(MinecraftServer server, Terrain t) {
        return ListeTerrains.get().terrain(t.id()) != null && TerrainsDonnees.get(server).clan(t.id()) == null;
    }

    /** Terrains libres, au hasard, {@code max} au plus (/rtp). */
    public static List<Terrain> libres(MinecraftServer server, int max) {
        List<Terrain> l = new java.util.ArrayList<>(ListeTerrains.get().tous());
        l.removeIf(t -> !libre(server, t));
        java.util.Collections.shuffle(l);
        return List.copyOf(l.subList(0, Math.min(max, l.size())));
    }

    static long prixPrise(@Nullable BaseClan b) {
        PrixTerrains px = PrixTerrains.get();
        return b != null && b.maison > 0 ? px.demenagement : px.prix(Article.MAISON_1).montant();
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
            boolean premier = d.base.maison == 0;
            return payer(d, prixPrise(d.base), premier ? "terrain de clan" : "terrain : déménagement", () -> {
                installer(d.server, d.clan, groupe, d.base, t);
                journal(d, d.terrain == null ? "pris" : "demenage");
                return d.terrain == null ? Reponse.oui("crac.terrain.pris_ok", "Ce terrain est à ton clan : la maison se monte.")
                    : Reponse.oui("crac.terrain.demenage_ok", "Ta base déménage ici, avec tout ce qu'elle contient.");
            });
        });
    }

    /** Le staff met le clan de ce joueur sur ce terrain libre, sans rien débiter ; il y déménage s'il en a déjà un. */
    static Reponse donner(MinecraftServer server, UUID joueur, Terrain t) {
        return faire(() -> {
            UUID clan = PontClans.get().clanDe(joueur), groupe = clan == null ? null : PontClans.get().groupe(server, joueur);
            if (groupe == null) {
                throw refus("crac.terrain.cmd.sans_clan", "Ce joueur n'a pas de clan.");
            }
            if (TerrainsDonnees.get(server).clan(t.id()) != null) {
                throw refus("crac.terrain.pris", "Ce terrain est déjà pris.");
            }
            BaseClan b = BaseClan.get(server, clan);
            if (b.isWriteProtected()) {
                throw refus("crac.terrain.abime", "La sauvegarde de ta base ne se lit pas : préviens le staff, rien n'est perdu.");
            }
            if (PlanTerrain.get(server, b) == null || PlanTerrain.get(server, (BaseClan) null) == null) {
                throw refus("crac.terrain.dessin", "Ce bâtiment n'est pas encore prêt sur le serveur : rien n'est débité, préviens le staff.");
            }
            installer(server, clan, groupe, b, t);
            Crac.LOGGER.info("[CRac terrains] clan {} mis sur le terrain « {} » par le staff", clan, t.id());
            return Reponse.oui("crac.terrain.cmd.donne", "Terrain « %s » donné au clan %s.", t.id(), PontClans.get().nom(clan));
        });
    }

    /** Le clan passe sur ce terrain (sans rien payer) : base, cœur et contenu le suivent. */
    static void installer(MinecraftServer server, UUID clan, UUID groupe, BaseClan base, Terrain t) {
        ServerLevel level = monde(server);
        TerrainsDonnees dt = TerrainsDonnees.get(server);
        Terrain avant = ListeTerrains.get().terrain(dt.terrain(clan));
        RaidsTerrain.oublier(server, clan, base);   // déménagé par le staff en plein raid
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
        Travaux.deblayer(level, t);
        Travaux.demander(level, t);
        accueil(server, base, t);
        PlacesLibres.change(server, t);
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
        RaidsTerrain.oublier(server, clan, base);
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
        if (t != null) {
            PlacesLibres.change(server, t);
        }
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

    /**
     * Achète une maison, un contour, une dépendance du côté {@code ou} (« gauche », « droite », vide : le premier libre), ou une
     * alarme pour le bâtiment {@code ou}. Un niveau plus haut se paie plein prix, l'ancien n'est pas repris.
     */
    public static Reponse acheter(ServerPlayer p, Article a, String ou) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.MANAGE, true);
            long prix = prix(d, a);
            BaseClan b = d.base;
            return switch (a.genre) {
                case MAISON -> {
                    suivant(a, b.maison, 1);
                    yield batir(d, a, prix, () -> b.maison = a.niveau);
                }
                case CONTOUR -> {
                    suivant(a, b.contour, 4);
                    yield batir(d, a, prix, () -> b.contour = a.niveau);
                }
                case ALARME -> {
                    boitier(d, ou);   // une alarme sonne quand un boîtier cède
                    suivant(a, b.alarmes.getOrDefault(ou, 0), 3);
                    yield payer(d, prix, "terrain : alarme " + a.niveau, () -> {
                        b.alarmes.put(ou, a.niveau);
                        return fini(d, a, true);
                    });
                }
                case DEPENDANCE -> {
                    int cote = !ou.isEmpty() ? cote(ou) : b.dependances[0] == null ? 0 : 1;
                    if (b.dependances[1] != null && b.dependances[0] != null) {
                        throw refus("crac.terrain.dependances_max", "Ton clan a déjà tous ses bâtiments.");
                    }
                    if (b.dependances[cote] != null) {
                        throw refus("crac.terrain.cote_pris", "Ce côté a déjà un bâtiment : démolis-le d'abord.");
                    }
                    if (b.dependances[1 - cote] == a) {
                        throw refus("crac.terrain.deja_la", "Ton clan a déjà « %s ».", nom(a));
                    }
                    if ((b.dependances[0] == null ? 0 : 1) + (b.dependances[1] == null ? 0 : 1) >= PrixTerrains.get().dependancesMax) {
                        throw refus("crac.terrain.dependances_max", "Ton clan a déjà tous ses bâtiments.");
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
     * type (d'abord au même nom) ; un meuble sans place (aucun dessin livré n'en laisse) attend, plein, la prochaine place libre.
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
        List<Meuble> sansPlace = new ArrayList<>();
        avant.forEach((cle, m) -> {
            if (apres.get(cle) != m) {
                sansPlace.add(m);
            }
        });
        sansPlace.addAll(d.base.reserve);
        d.base.reserve.clear();
        for (Meuble m : sansPlace) {
            PlanTerrain.Place ailleurs = p.libre(m.article.place, apres.keySet(), null);
            if (ailleurs == null) {
                d.base.reserve.add(m);
            } else {
                apres.put(ailleurs.cle(), m);
            }
        }
        d.base.meubles.clear();
        d.base.meubles.putAll(apres);
        d.base.fenetres.keySet().retainAll(p.fenetres.keySet());
        ServerLevel level = monde(d.server);
        Claim c = ClaimsTerrains.claim(level, d.terrain);
        if (c != null) {
            placerCoeur(d.server, c.groupId(), d.base, d.terrain, coeurChezLui(d.server, c.groupId(), d.terrain));
        }
        accueil(d.server, d.base, d.terrain);
    }

    private static Reponse fini(Dossier d, Article a, boolean travaux) {
        d.ecrire();
        if (travaux) {
            d.travaux();
        }
        journal(d, "achat." + a.id);
        return Reponse.oui("crac.terrain.achete", "« %s » : c'est fait.", nom(a));
    }

    /** Démolit un bâtiment vide : ses meubles sont revendus avec lui, le bâtiment n'est pas remboursé. */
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
            if (bo != null && bo.bons() + bo.grilles() > 0) {
                throw refus("crac.terrain.demolir_fusibles", "Reprends d'abord les fusibles de ce bâtiment.");
            }
            if (a == Article.FONDERIE && Fonderie.occupee(b)) {
                throw refus("crac.terrain.demolir_fonderie", "Reprends d'abord les lingots de la fonderie.");
            }
            long rendu = 0;
            List<String> dedans = new ArrayList<>();
            for (Map.Entry<String, Meuble> e : b.meubles.entrySet()) {
                if (e.getKey().startsWith(ou + ":")) {
                    vide(e.getValue());
                    dedans.add(e.getKey());
                    rendu += PrixTerrains.get().revente(e.getValue().article);
                }
            }
            b.dependances[cote] = null;
            PlanTerrain plan = PlanTerrain.get(d.server, b);
            if (plan == null) {
                b.dependances[cote] = a;
                throw refus("crac.terrain.dessin", "Ce bâtiment n'est pas encore prêt sur le serveur : rien n'est débité, préviens le staff.");
            }
            dedans.forEach(b.meubles::remove);
            b.boitiers.remove(ou);
            b.alarmes.remove(ou);
            b.raids.remove(ou);
            replacer(d, plan);
            d.ecrire();   // les meubles d'abord, l'argent ensuite
            if (rendu > 0) {
                PontClans.get().crediter(d.clan, rendu, "terrain : revente", d.joueur);
            }
            d.travaux();
            journal(d, "demoli." + a.id);
            return Reponse.oui("crac.terrain.demoli", "« %s » est démoli.", nom(a));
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
     * Achète un meuble pour cette place libre, ou un plus grand à la place de celui qui y est (plein prix, le contenu reste).
     */
    public static Reponse meubler(ServerPlayer p, Article a, String cle) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.MANAGE, true);
            if (a.genre != Article.Genre.MEUBLE) {
                throw refus("crac.terrain.pas_encore", "« %s » ne s'achète pas ici.", nom(a));
            }
            long prix = prix(d, a);
            PlanTerrain.Place pl = place(d, cle);
            if (pl.type() != a.place) {
                throw refus("crac.terrain.mauvaise_place", "« %s » ne va pas à cette place.", nom(a));
            }
            Meuble la = d.base.meubles.get(cle);
            if (la != null && !a.remplace(la.article)) {
                throw refus("crac.terrain.place_prise", "Cette place est prise : choisis un meuble plus grand, ou retire d'abord celui-là.");
            }
            return payer(d, prix, "terrain : " + a.id.replace('_', ' '), () -> {
                if (la == null) {
                    d.base.meubles.put(cle, new Meuble(a));
                } else {
                    Stockages.fermer(la);
                    if (!la.agrandir(a)) {
                        return Reponse.non("crac.terrain.place_prise", "Cette place est prise : choisis un meuble plus grand, ou retire d'abord celui-là.");
                    }
                }
                return fini(d, a, true);
            });
        });
    }

    private static void vide(Meuble m) {
        Stockages.fermer(m);
        if (!m.vide()) {
            throw refus("crac.terrain.pas_vide", "« %s » n'est pas vide.", nom(m.article));
        }
    }

    /** Un meuble resté sans place (filet de sécurité) revient ici s'il convient. Rend vrai s'il y en avait un. */
    static boolean reposer(MinecraftServer server, UUID clan, Terrain t, PlanTerrain.Place pl) {
        BaseClan b = BaseClan.get(server, clan);
        for (Meuble m : b.reserve) {
            if (m.article.place == pl.type() && !b.meubles.containsKey(pl.cle())) {
                b.reserve.remove(m);
                b.meubles.put(pl.cle(), m);
                b.ecrireMaintenant(server, clan);
                Travaux.demander(monde(server), t);
                PlacesLibres.change(server, t);
                return true;
            }
        }
        return false;
    }

    /** Retire un meuble vide de sa place : une part de son prix revient à la banque du clan. */
    public static Reponse retirer(ServerPlayer p, String cle) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.MANAGE, true);
            Meuble m = d.base.meubles.get(cle);
            if (m == null) {
                throw refus("crac.terrain.rien_la", "Il n'y a rien ici.");
            }
            vide(m);
            d.base.meubles.remove(cle);
            d.ecrire();   // le meuble d'abord, l'argent ensuite : un plantage entre les deux ne rend jamais deux fois
            long rendu = PrixTerrains.get().revente(m.article);
            if (rendu > 0) {
                PontClans.get().crediter(d.clan, rendu, "terrain : revente", d.joueur);
            }
            d.travaux();
            journal(d, "vendu." + m.article.id);
            return Reponse.oui("crac.terrain.vendu", "« %s » retiré : %s hérals rendus à la banque du clan.", nom(m.article), rendu);
        });
    }

    // ---------------------------------------------------------------------------------------------- fusibles

    private static Boitier boitier(Dossier d, String ou) {
        Boitier b = d.base.boitier(ou);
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

    private static void rangee(Dossier d, String ou, Boitier b, int i) {
        // un boîtier dont le réglage a baissé garde ses cases en trop, mais n'y reçoit plus rien
        Article bati = d.base.batiment(ou);
        int n = bati == null ? 0 : PrixTerrains.get().defense(bati.id).cases();
        if (i < 0 || i >= n || !b.vide(i)) {
            throw refus("crac.terrain.case_prise", "Cette case n'est pas libre.");
        }
    }

    /** Pose un fusible de l'inventaire du joueur dans un boîtier ({@code i} -1 : première case libre). */
    public static Reponse poserFusible(ServerPlayer p, String ou, int i, Article f) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.BUILD, true);
            Boitier b = boitier(d, ou);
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
            Boitier b = boitier(d, ou);
            int cases = Math.min(b.taille(), PrixTerrains.get().defense(d.base.batiment(ou).id).cases()), n = 0, c = 0;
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
                throw refus("crac.terrain.rien_a_poser", "Aucun fusible sur toi, ou plus de place ici.");
            }
            p.inventoryMenu.broadcastChanges();
            Joueurs.ecrire(p);   // le joueur d'abord, comme pour un seul
            d.ecrire();
            d.travaux();
            journal(d, "fusibles_poses", String.valueOf(n));
            return Reponse.oui("crac.terrain.fusibles_poses", "%s fusible(s) posé(s) : défense %s.", n, d.base.defense(ou));
        });
    }

    /** Retire un fusible bon d'un boîtier : il revient dans l'inventaire du joueur. */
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

    /** Achète un fusible en vente : il va tout de suite dans ce boîtier. */
    public static Reponse acheterFusible(ServerPlayer p, String ou, Article f) {
        return faire(() -> {
            Dossier d = dossier(p, ClanAccess.Action.MANAGE, true);
            if (Boitier.rang(f) == 0) {
                throw refus("crac.terrain.pas_encore", "« %s » ne s'achète pas ici.", nom(f));
            }
            long prix = prix(d, f);
            Boitier b = boitier(d, ou);
            int c = caseLibre(b);
            rangee(d, ou, b, c);
            return payer(d, prix, "terrain : fusible", () -> {
                b.cases[c] = (byte) Boitier.rang(f);
                d.ecrire();
                d.travaux();
                journal(d, "achat." + f.id);
                return Reponse.oui("crac.terrain.fusible_pose", "« %s » posé : défense %s.", nom(f), d.base.defense(ou));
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
