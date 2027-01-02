package fr.heraliz.crac.terrains;

import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.builder.RequiredArgumentBuilder;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import java.util.Collection;
import java.util.List;
import java.util.UUID;
import java.util.function.Function;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber;
import org.jetbrains.annotations.Nullable;

/**
 * {@code /terrain} : {@code quitter} pour le clan (rendre son terrain, base gardée) ; pour le staff {@code liste}, {@code etat},
 * {@code reparer}, {@code donner}, {@code creer} / {@code supprimer} un terrain d'essai sans toucher au fichier de l'île, et
 * {@code vitrine} (y montrer une base, meublée ou non, sans clan ni achat), {@code ouvrants} (ses portes et fenêtres). Ce qui efface des blocs ou rend un terrain demande « confirmer ».
 */
@EventBusSubscriber(modid = "crac")
public final class TerrainCommande {
    private TerrainCommande() {
    }

    @SubscribeEvent
    public static void commandes(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("terrain")
            .then(Commands.literal("quitter").executes(c -> dire(c, avertir("quitter", "Le terrain de ton clan sera rendu. Ta base et tout son contenu attendront le prochain. Pour le faire : /terrain quitter confirmer")))
                .then(Commands.literal("confirmer").executes(c -> dire(c, si(() -> TerrainsService.quitter(c.getSource().getPlayerOrException()))))))
            .then(staff("liste", 2).executes(c -> si(() -> Reponse.oui("crac.terrain.cmd.liste", "%s terrain(s), dont %s pris.",
                ListeTerrains.get().tous().size(), TerrainsDonnees.get(c.getSource().getServer()).prises().size())).ok() ? liste(c.getSource()) : dire(c, RUST)))
            .then(surTerrain(staff("etat", 2), TerrainCommande::etat))
            .then(surTerrain(staff("reparer", 4).then(Commands.literal("tout").executes(c -> dire(c, si(() -> reparerTout(c.getSource()))))), TerrainCommande::reparer))
            .then(staff("donner", 4).then(Commands.argument("joueur", EntityArgument.player())
                .executes(c -> dire(c, si(() -> donner(c, ici(c.getSource())))))
                .then(nom(l -> l).executes(c -> dire(c, si(() -> donner(c, ListeTerrains.get().terrain(StringArgumentType.getString(c, "terrain")))))))))
            .then(staff("creer", 4).then(nom(l -> List.of())
                .executes(c -> dire(c, avertir("creer", "Tout ce qui se trouve à %s blocs autour de toi, jusqu'à %s blocs de haut, sera effacé. Pour le faire, regarde vers la future entrée : même commande, puis « confirmer ».", Terrain.rayon(), Composition.HAUT)))
                .then(Commands.literal("confirmer").executes(c -> dire(c, si(() -> creer(c.getSource(), StringArgumentType.getString(c, "terrain"))))))))
            .then(staff("vitrine", 4).then(nom(l -> l)
                .then(Commands.argument("maison", IntegerArgumentType.integer(0, 3)).then(Commands.argument("cloture", IntegerArgumentType.integer(0, 4))
                    .executes(c -> vitrine(c, false))
                    .then(cote("gauche").then(cote("droite").executes(c -> vitrine(c, false))
                        .then(Commands.literal("meuble").executes(c -> vitrine(c, true)))))))))
            .then(staff("ouvrants", 2).then(nom(l -> l).then(Commands.argument("etat", IntegerArgumentType.integer(0, 2))
                .executes(c -> dire(c, si(() -> ouvrants(c.getSource().getServer(), StringArgumentType.getString(c, "terrain"), IntegerArgumentType.getInteger(c, "etat"))))))))
            .then(staff("supprimer", 4).then(nom(l -> l)
                .executes(c -> dire(c, avertir("supprimer", "Le terrain d'essai sera effacé ; un clan qui y est garde sa base pour son prochain terrain. Pour le faire : même commande, puis « confirmer ».")))
                .then(Commands.literal("confirmer").executes(c -> dire(c, si(() -> supprimer(c.getSource(), StringArgumentType.getString(c, "terrain")))))))));
    }

    // ---------------------------------------------------------------------------------------------- outils

    private static final Reponse RUST = Reponse.non("crac.terrain.cmd.rust", "Les terrains de clan sont éteints sur ce serveur (réglage « systeme »).");

    @FunctionalInterface
    private interface Fait {
        Reponse get() throws com.mojang.brigadier.exceptions.CommandSyntaxException;
    }

    private static Reponse si(Fait f) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        return Systeme.terrains() ? f.get() : RUST;
    }

    private static Reponse avertir(String cle, String fr, Object... args) {
        return Reponse.oui("crac.terrain.cmd.avertir." + cle, fr, args);
    }

    private static int dire(CommandContext<CommandSourceStack> c, Reponse r) {
        if (r.ok()) {
            c.getSource().sendSuccess(r::texte, false);
        } else {
            c.getSource().sendFailure(r.texte());
        }
        return r.ok() ? 1 : 0;
    }

    private static LiteralArgumentBuilder<CommandSourceStack> staff(String nom, int niveau) {
        return Commands.literal(nom).requires(s -> s.hasPermission(niveau));
    }

    private static RequiredArgumentBuilder<CommandSourceStack, String> nom(Function<List<String>, Collection<String>> proposes) {
        return Commands.argument("terrain", StringArgumentType.word())
            .suggests((c, b) -> SharedSuggestionProvider.suggest(proposes.apply(ListeTerrains.get().tous().stream().map(Terrain::id).toList()), b));
    }

    private interface SurTerrain {
        Reponse faire(CommandSourceStack s, Terrain t);
    }

    /** Le terrain nommé, ou celui où l'on se tient. */
    private static LiteralArgumentBuilder<CommandSourceStack> surTerrain(LiteralArgumentBuilder<CommandSourceStack> l, SurTerrain f) {
        return l.executes(c -> dire(c, si(() -> avec(c.getSource(), ici(c.getSource()), f))))
            .then(nom(x -> x).executes(c -> dire(c, si(() -> avec(c.getSource(), ListeTerrains.get().terrain(StringArgumentType.getString(c, "terrain")), f)))));
    }

    private static Reponse avec(CommandSourceStack s, @Nullable Terrain t, SurTerrain f) {
        return t == null ? inconnu() : f.faire(s, t);
    }

    private static Reponse inconnu() {
        return Reponse.non("crac.terrain.cmd.inconnu", "Aucun terrain ici ni de ce nom (voir /terrain liste).");
    }

    @Nullable
    private static Terrain ici(CommandSourceStack s) {
        return TerrainsAcces.terrain(s.getLevel(), BlockPos.containing(s.getPosition()));
    }

    // ---------------------------------------------------------------------------------------------- staff

    private static int liste(CommandSourceStack s) {
        TerrainsDonnees d = TerrainsDonnees.get(s.getServer());
        Collection<Terrain> l = ListeTerrains.get().tous();
        s.sendSuccess(() -> Component.translatableWithFallback("crac.terrain.cmd.liste", "%s terrain(s), dont %s pris.", l.size(), d.prises().size()), false);
        for (Terrain t : l) {
            UUID clan = d.clan(t.id());
            BlockPos p = t.centre();
            String aller = "/tp @s " + p.getX() + " " + (p.getY() + 1) + " " + p.getZ();
            s.sendSuccess(() -> Component.literal(" • " + t.id() + "  " + p.getX() + " " + p.getY() + " " + p.getZ() + "  "
                + (clan == null ? "—" : PontClans.get().nom(clan)) + (d.essais.containsKey(t.id()) ? "  *" : ""))
                .withStyle(x -> x.withClickEvent(new ClickEvent(ClickEvent.Action.SUGGEST_COMMAND, aller))), false);
        }
        return l.size();
    }

    static Reponse etat(CommandSourceStack s, Terrain t) {
        UUID clan = TerrainsDonnees.get(s.getServer()).clan(t.id());
        if (clan == null) {
            return Reponse.oui("crac.terrain.cmd.libre", "Terrain « %s » : libre.", t.id());
        }
        BaseClan b = BaseClan.get(s.getServer(), clan);
        int bons = 0, grilles = 0, objets = 0;
        for (Boitier x : b.boitiers.values()) {
            bons += x.bons();
            grilles += x.grilles();
        }
        for (Meuble m : b.meubles.values()) {
            objets += m.occupees();
        }
        return Reponse.oui("crac.terrain.cmd.etat", "Terrain « %s » : clan %s, maison %s, clôture %s, %s meuble(s) avec %s case(s) pleine(s), %s fusible(s) dont %s grillé(s), banque %s%s.",
            t.id(), PontClans.get().nom(clan), b.maison, b.contour, b.meubles.size() + b.reserve.size(), objets, bons + grilles, grilles, PontClans.get().solde(clan),
            (Travaux.enCours(t.id()) ? ", travaux en cours" : "") + (b.isWriteProtected() ? ", SAUVEGARDE ILLISIBLE (voir la console)" : ""));
    }

    /** Les blocs du terrain remis comme la sauvegarde le dit ; aucun contenu n'est touché. */
    static Reponse reparer(CommandSourceStack s, Terrain t) {
        ServerLevel level = TerrainsService.monde(s.getServer());
        if (TerrainsDonnees.get(s.getServer()).batis.contains(t.id())) {
            Travaux.demander(level, t);
        } else {
            Travaux.revoir(level, t);   // jamais bâti : seulement sa pancarte, la carte reste comme l'île l'a faite
        }
        return Reponse.oui("crac.terrain.cmd.repare", "Terrain « %s » : ses blocs vont être remis en place.", t.id());
    }

    private static Reponse reparerTout(CommandSourceStack s) {
        Collection<Terrain> l = ListeTerrains.get().tous();
        l.forEach(t -> reparer(s, t));
        return Reponse.oui("crac.terrain.cmd.repare_tout", "%s terrain(s) : leurs blocs vont être remis en place (les terrains loin des joueurs, dès qu'on s'en approche).", l.size());
    }

    private static Reponse donner(CommandContext<CommandSourceStack> c, @Nullable Terrain t) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        ServerPlayer p = EntityArgument.getPlayer(c, "joueur");
        return t == null ? inconnu() : TerrainsService.donner(c.getSource().getServer(), p.getUUID(), t);
    }

    static Reponse creer(CommandSourceStack s, String id) {
        if (s.getLevel().dimension() != Level.OVERWORLD) {
            return Reponse.non("crac.terrain.cmd.monde", "Un terrain se crée seulement dans le monde de la carte.");
        }
        if (!ListeTerrains.idValide(id)) {
            return Reponse.non("crac.terrain.cmd.nom", "Nom refusé : lettres minuscules sans accent, chiffres et _ seulement.");
        }
        Terrain t = new Terrain(id, BlockPos.containing(s.getPosition()).below(), net.minecraft.core.Direction.fromYRot(s.getRotation().y));
        if (t.centre().getY() <= s.getLevel().getMinBuildHeight() || t.centre().getY() + Composition.HAUT >= s.getLevel().getMaxBuildHeight()) {
            return Reponse.non("crac.terrain.cmd.hauteur", "Trop bas ou trop haut pour une maison.");
        }
        for (Terrain x : ListeTerrains.get().tous()) {
            if (x.id().equals(id) || Math.abs(x.centre().getX() - t.centre().getX()) < Terrain.cote() && Math.abs(x.centre().getZ() - t.centre().getZ()) < Terrain.cote()) {
                return Reponse.non("crac.terrain.cmd.touche", "Le terrain « %s » a déjà ce nom ou touche cet endroit.", x.id());
            }
        }
        if (PlanTerrain.get(s.getServer(), (BaseClan) null) == null) {
            return Reponse.non("crac.terrain.dessin", "Ce bâtiment n'est pas encore prêt sur le serveur : rien n'est débité, préviens le staff.");
        }
        TerrainsDonnees d = TerrainsDonnees.get(s.getServer());
        d.essais.put(id, t);
        TerrainsVie.composer(s.getServer());
        Travaux.demander(s.getLevel(), t);
        d.ecrireMaintenant(s.getServer());
        return Reponse.oui("crac.terrain.cmd.cree", "Terrain « %s » créé. Sa pancarte arrive : un clan peut le prendre.", id);
    }

    /** Un terrain d'essai bâti pour être montré : la base d'un clan qui n'existe pas. 0 et 0 : de nouveau libre. */
    private static final List<Article> A_COTE = java.util.Arrays.stream(Article.values()).filter(a -> a.genre == Article.Genre.DEPENDANCE).toList();

    /** Un côté de la vitrine : « rien » ou le nom d'un bâtiment (garage, entrepot, atelier, fonderie). */
    private static RequiredArgumentBuilder<CommandSourceStack, String> cote(String nom) {
        return Commands.argument(nom, StringArgumentType.word()).suggests((c, b) -> SharedSuggestionProvider.suggest(
            java.util.stream.Stream.concat(java.util.stream.Stream.of("rien"), A_COTE.stream().map(a -> a.id)), b));
    }

    private static int vitrine(CommandContext<CommandSourceStack> c, boolean meuble) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        Article[] cotes = new Article[2];
        boolean dits = c.getNodes().stream().anyMatch(n -> n.getNode().getName().equals("droite"));
        for (int i = 0; dits && i < 2; i++) {
            String s = StringArgumentType.getString(c, BaseClan.COTES[i]);
            cotes[i] = A_COTE.stream().filter(a -> a.id.equals(s)).findFirst().orElse(null);
        }
        return dire(c, si(() -> vitrine(c.getSource().getServer(), StringArgumentType.getString(c, "terrain"), IntegerArgumentType.getInteger(c, "maison"),
            IntegerArgumentType.getInteger(c, "cloture"), cotes[0], cotes[1], meuble)));
    }

    static Reponse vitrine(net.minecraft.server.MinecraftServer server, String id, int maison, int cloture, @Nullable Article gauche, @Nullable Article droite, boolean meuble) {
        TerrainsDonnees d = TerrainsDonnees.get(server);
        Terrain t = d.essais.get(id);
        UUID personne = personne(id), la = d.clan(id);
        if (t == null || la != null && !la.equals(personne)) {
            return Reponse.non("crac.terrain.cmd.vitrine_non", "Seulement sur un terrain libre créé avec /terrain creer.");
        }
        BaseClan b = BaseClan.get(server, personne);
        b.maison = maison;
        b.contour = cloture;
        b.dependances[0] = gauche;
        b.dependances[1] = droite;
        b.fenetres.clear();
        b.meubles.clear();
        PlanTerrain plan = PlanTerrain.get(server, b);
        if (meuble && plan != null) {
            for (PlanTerrain.Place p : plan.places.values()) {   // le plus grand meuble de chaque place, vide
                java.util.Arrays.stream(Article.values()).filter(a -> a.genre == Article.Genre.MEUBLE && a.place == p.type() && !a.name().startsWith("COFFRE_FORT"))
                    .max(java.util.Comparator.comparingInt(a -> a.niveau)).ifPresent(a -> b.meubles.put(p.cle(), new Meuble(a)));
            }
        }
        b.ecrireMaintenant(server, personne);
        d.donner(personne, maison + cloture == 0 ? null : id);
        d.ecrireMaintenant(server);
        Travaux.demander(TerrainsService.monde(server), t);
        return Reponse.oui("crac.terrain.cmd.vitrine", "Terrain « %s » : maison %s, clôture %s, pour regarder (aucun clan).", id, maison, cloture);
    }

    /** Personne n'habite une vitrine : la « base » montrée est celle de ce faux clan. */
    private static UUID personne(String id) {
        return UUID.nameUUIDFromBytes(("vitrine:" + id).getBytes(java.nio.charset.StandardCharsets.UTF_8));
    }

    /** Vitrine seulement : 0, tout fermé ; 1, stores levés ; 2, portes, portails et fenêtres ouverts. */
    static Reponse ouvrants(net.minecraft.server.MinecraftServer server, String id, int etat) {
        TerrainsDonnees d = TerrainsDonnees.get(server);
        Terrain t = d.essais.get(id);
        BaseClan b = BaseClan.get(server, personne(id));
        PlanTerrain plan = t == null || !personne(id).equals(d.clan(id)) ? null : PlanTerrain.get(server, b);
        if (plan == null) {
            return Reponse.non("crac.terrain.cmd.pas_vitrine", "« %s » n'est pas une vitrine (/terrain vitrine).", id);
        }
        net.minecraft.server.level.ServerLevel l = TerrainsService.monde(server);
        for (String ou : plan.portes.stream().map(PlanTerrain.Porte::ou).distinct().toList()) {
            RaidsTerrain.portes(l, t, plan, ou, etat == 2);
        }
        for (PlanTerrain.Fenetre f : plan.fenetres.values()) {
            b.fenetres.put(f.cle(), etat);
            UtiliserServeur.montrer(l, t, b, f);
        }
        b.setDirty();
        return Reponse.oui("crac.terrain.cmd.ouvrants", "Terrain « %s » : ouvrants %s.", id, etat);
    }

    static Reponse supprimer(CommandSourceStack s, String id) {
        TerrainsDonnees d = TerrainsDonnees.get(s.getServer());
        Terrain t = d.essais.get(id);
        if (t == null) {
            return Reponse.non("crac.terrain.cmd.pas_essai", "« %s » n'est pas un terrain créé par le staff : ceux de l'île sont dans terrains.json.", id);
        }
        UUID clan = d.clan(id);
        if (clan != null) {
            TerrainsService.liberer(s.getServer(), clan);
        }
        d.essais.remove(id);
        d.batis.remove(id);
        TerrainsVie.composer(s.getServer());
        Travaux.effacer(TerrainsService.monde(s.getServer()), t);
        d.ecrireMaintenant(s.getServer());
        return Reponse.oui("crac.terrain.cmd.supprime", "Terrain « %s » supprimé : il reste un carré d'herbe.", id);
    }
}
