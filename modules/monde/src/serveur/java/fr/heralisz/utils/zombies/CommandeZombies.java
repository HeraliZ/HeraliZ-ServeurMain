package fr.heralisz.utils.zombies;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import fr.heralisz.utils.HeraliszUtils;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import fr.heralisz.utils.zombies.ZombiesSurvie.Tenue;
import fr.heralisz.utils.zombies.animaux.AnimalZombie;
import fr.heralisz.utils.zombies.animaux.CorpsAnimal;
import fr.heralisz.utils.zombies.animaux.DemembrementAnimaux;
import fr.heralisz.utils.zombies.animaux.Espece;
import fr.heralisz.utils.zombies.animaux.MorceauxAnimal;
import fr.heralisz.utils.zombies.animaux.ReglagesAnimaux;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.Entity;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * {@code /zombies} (staff, permission 2) : état du système de zombies, zones de population.
 * <ul>
 *     <li>{@code stats} : zombies HeraliZ suivis et par niveau d'IA, zombies du peuplement, monstres de la carte, chemins
 *     calculés / partagés / refusés, bruits et zombies attirés, coups retenus par les jetons, secteurs entamés, ms par tick ;</li>
 *     <li>{@code zone ajouter <id> <police|militaire|danger|village|calme|cote|desert|radioactif|prison|gardiens|foret|ville|hopital|chantier>
 *     <rayon>} à l'endroit où on se tient,
 *     {@code zone retirer <id>}, {@code zone liste} ({@link ZonesZombies}) ;</li>
 *     <li>{@code reserves} : capacité et places disponibles des secteurs autour de soi ({@link ReservesZombies}) ;</li>
 *     <li>(28/12, essais et captures) {@code tenue <cibles> <nom>} : donne une tenue à des zombies HeraliZ ;
 *     {@code corps <cibles> morceau <nom> <intact|creuse|os|parti>}, {@code corps <cibles> casque <neuf|cabosse|parti>},
 *     {@code corps <cibles> gilet <neuf|touche|perce>}, {@code corps <cibles> tete <partie|remise>}, {@code corps <cibles> balles <nombre>}
 *     (autant de balles de fusil au hasard, mêmes règles que les vraies), {@code corps <cibles> neuf} ({@link DemembrementServeur}).</li>
 *     <li>(28/12) {@code animal <espece> [nombre]} : pose des animaux zombies autour de soi ;
 *     {@code animal_corps <cibles> <tete|patte_avant_d|...|tout> <intact|os|parti>} : change leur corps ({@link DemembrementAnimaux}).</li>
 * </ul>
 * 02/11 (audit point 36) : {@code banc <nombre> [rayon]} et {@code banc retirer} sont retirés (jusqu'à 3 000 zombies
 * jamais retirés d'eux-mêmes, « jamais en production » ; le banc de charge de GitHub a ses bots). Des zombies déjà posés
 * par lui portent l'étiquette {@code heraliz_banc_zombie} : {@code /kill @e[tag=heraliz_banc_zombie]} les retire.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID)
public final class CommandeZombies {
    private CommandeZombies() {
    }

    @SubscribeEvent
    public static void enregistrer(RegisterCommandsEvent e) {
        CommandDispatcher<CommandSourceStack> d = e.getDispatcher();
        d.register(Commands.literal("zombies").requires(s -> s.hasPermission(2))
                .then(Commands.literal("stats").executes(CommandeZombies::stats))
                .then(Commands.literal("reserves").executes(CommandeZombies::reserves))
                .then(Commands.literal("tenue").then(Commands.argument("cibles", EntityArgument.entities())
                        .then(Commands.argument("nom", StringArgumentType.word()).suggests(parmi(tenues())).executes(CommandeZombies::tenue))))
                .then(Commands.literal("corps").then(Commands.argument("cibles", EntityArgument.entities())
                        .then(Commands.literal("neuf").executes(c -> corps(c, "neuf")))
                        .then(Commands.literal("morceau").then(Commands.argument("nom", StringArgumentType.word()).suggests(parmi(Morceaux.noms()))
                                .then(Commands.argument("etat", StringArgumentType.word()).suggests(parmi(ETATS)).executes(c -> corps(c, "morceau")))))
                        .then(Commands.literal("casque").then(Commands.argument("etat", StringArgumentType.word()).suggests(parmi(CASQUE))
                                .executes(c -> corps(c, "casque"))))
                        .then(Commands.literal("gilet").then(Commands.argument("etat", StringArgumentType.word()).suggests(parmi(GILET))
                                .executes(c -> corps(c, "gilet"))))
                        .then(Commands.literal("tete").then(Commands.argument("etat", StringArgumentType.word()).suggests(parmi(TETE))
                                .executes(c -> corps(c, "tete"))))
                        .then(Commands.literal("balles").then(Commands.argument("nombre", IntegerArgumentType.integer(1, 200))
                                .executes(c -> corps(c, "balles"))))))
                .then(Commands.literal("animal").then(Commands.argument("espece", StringArgumentType.word()).suggests(parmi(especes()))
                        .executes(c -> animal(c, 1))
                        .then(Commands.argument("nombre", IntegerArgumentType.integer(1, 40)).executes(c -> animal(c, IntegerArgumentType.getInteger(c, "nombre"))))))
                .then(Commands.literal("animal_corps").then(Commands.argument("cibles", EntityArgument.entities())
                        .then(Commands.argument("nom", StringArgumentType.word()).suggests(parmi(morceauxAnimal()))
                                .then(Commands.argument("etat", StringArgumentType.word()).suggests(parmi(ETATS_ANIMAL)).executes(CommandeZombies::corpsAnimal)))))
                .then(Commands.literal("zone")
                        .then(Commands.literal("liste").executes(CommandeZombies::zones))
                        .then(Commands.literal("retirer").then(Commands.argument("id", StringArgumentType.word())
                                .executes(CommandeZombies::retirerZone)))
                        .then(Commands.literal("ajouter").then(Commands.argument("id", StringArgumentType.word())
                                .then(Commands.argument("type", StringArgumentType.word())
                                        .suggests((c, b) -> {
                                            for (ZonesZombies.Type t : ZonesZombies.Type.values()) b.suggest(t.nom);
                                            return b.buildFuture();
                                        })
                                        .then(Commands.argument("rayon", IntegerArgumentType.integer(4, 1024))
                                                .executes(CommandeZombies::ajouterZone)))))));
    }

    private static MutableComponent t(String cle, String fr, Object... args) {
        return Component.translatableWithFallback("heralisz_utils.zombies.cmd." + cle, fr, args);
    }

    private static String types() {
        StringBuilder sb = new StringBuilder();
        for (ZonesZombies.Type t : ZonesZombies.Type.values()) sb.append(sb.length() == 0 ? "" : ", ").append(t.nom);
        return sb.toString();
    }

    private static void ok(CommandSourceStack s, MutableComponent c) {
        s.sendSuccess(() -> c, false);
    }

    private static int stats(CommandContext<CommandSourceStack> c) {
        CommandSourceStack s = c.getSource();
        MinecraftServer srv = s.getServer();
        int[] n = IaZombies.niveaux();
        long[] ch = CheminsZombies.compteurs(), st = StimuliZombies.compteurs();
        ok(s, t("stats.titre", "Zombies HeraliZ : %s suivis (proches %s, moyens %s, loin %s, endormis %s)",
                IaZombies.suivis(), n[0], n[1], n[2], n[3]).withStyle(ChatFormatting.GOLD));
        ok(s, t("stats.peuplement", "Peuplement : %s zombies poses ; monstres sur la carte : %s ; secteurs entames : %s",
                Peuplement.suivis(), PlafondZombies.total(), ReservesZombies.entames()));
        int[] pz = PlafondZombies.suivi();
        ok(s, t("stats.plafond", "Plafond : %s monstres suivis a leur arrivee ; %s oublie(s) au dernier recensement complet (%s depuis le demarrage)",
                pz[0], pz[1], pz[2]));
        ok(s, t("stats.chemins", "Chemins depuis le demarrage : %s calcules, %s partages, %s refuses (budget)", ch[0], ch[1], ch[2]));
        ok(s, t("stats.directs", "Poursuites en ligne droite (sans calcul de chemin) : %s", ch[3]));
        ok(s, t("stats.chemins_temps", "Chemins gardes (cible loin ou hors d'atteinte) : %s ; refuses faute de temps : %s ; pire tick : %s ms de calcul",
                ch[5], ch[4], String.format(Locale.ROOT, "%.2f", ch[6] / 1_000_000.0)));
        ok(s, t("stats.plus_long", "Plus long calcul isole : %s ; chemins de voisins impossibles a rejoindre : %s", CheminsZombies.plusLong(), ch[7]));
        int[] ro = RodeurZombies.compteurs();
        ok(s, t("stats.rodeur", "Rodeurs : %s partis, %s en route, %s arrives, %s ont vu quelqu'un, %s abandons ; personne ne pouvait venir : %s ; cible prise sans la voir : %s",
                ro[0], ro[1], ro[2], ro[3], ro[4], ro[5], ro[6]));
        ok(s, t("stats.bruit", "Bruits : %s, zombies attires : %s ; coups retenus (3 attaquants au plus) : %s",
                st[0], st[1], JetonsAttaque.refuses()));
        int[] an = PeuplementAnimaux.comptes();
        ok(s, ReglagesAnimaux.lus().actif()
                ? t("stats.animaux", "Animaux zombies : %s sur la carte (peuplement) ; %s poses et %s retires depuis le demarrage", an[0], an[1], an[2])
                : t("stats.animaux_coupes", "Animaux zombies : coupes (actif = false dans config/heraliz_zombies/animaux.json) ; %s encore sur la carte", an[0]));
        ok(s, t("stats.tick", "Tick moyen : %s ms", String.format(Locale.ROOT, "%.1f", srv.getAverageTickTime())));
        return 1;
    }

    private static int reserves(CommandContext<CommandSourceStack> c) {
        CommandSourceStack s = c.getSource();
        Vec3 p = s.getPosition();
        long now = System.currentTimeMillis();
        int taille = ReservesZombies.taille();
        StringBuilder sb = new StringBuilder();
        for (int dz = -1; dz <= 1; dz++) {
            for (int dx = -1; dx <= 1; dx++) {
                long cle = ReservesZombies.cle(p.x + dx * taille, p.z + dz * taille);
                sb.append(ReservesZombies.disponible(cle, now)).append('/').append(ReservesZombies.capacite(cle)).append(dx < 1 ? "  " : "");
            }
            if (dz < 1) sb.append(" | ");
        }
        ZonesZombies.Zone z = ZonesZombies.ici(p.x, p.z);
        ok(s, t("reserves", "Places disponibles / capacite des 9 secteurs autour (ligne par ligne, du nord au sud) : %s", sb.toString()));
        ok(s, t("reserves.zone", "Zone ici : %s", z == null ? "-" : z.id() + " (" + z.type().nom + ")"));
        return 1;
    }

    private static int zones(CommandContext<CommandSourceStack> c) {
        if (ZonesZombies.toutes().isEmpty()) {
            ok(c.getSource(), t("zone.aucune", "Aucune zone de zombies."));
            return 0;
        }
        for (ZonesZombies.Zone z : ZonesZombies.toutes()) {
            ok(c.getSource(), t("zone.ligne", "%s : %s, centre %s %s, rayon %s", z.id(), z.type().nom, (int) z.x(), (int) z.z(), (int) z.rayon()));
        }
        return ZonesZombies.toutes().size();
    }

    private static int ajouterZone(CommandContext<CommandSourceStack> c) {
        String id = StringArgumentType.getString(c, "id");
        ZonesZombies.Type type = ZonesZombies.Type.parNom(StringArgumentType.getString(c, "type"));
        if (type == null) {
            c.getSource().sendFailure(t("zone.type2", "Type inconnu : %s.", types()));
            return 0;
        }
        Vec3 p = c.getSource().getPosition();
        int r = IntegerArgumentType.getInteger(c, "rayon");
        ZonesZombies.ajouter(new ZonesZombies.Zone(id, type, p.x, p.z, r));
        ok(c.getSource(), t("zone.ajoutee", "Zone %s (%s) posee ici, rayon %s.", id, type.nom, r));
        return 1;
    }

    private static int retirerZone(CommandContext<CommandSourceStack> c) {
        String id = StringArgumentType.getString(c, "id");
        if (!ZonesZombies.retirer(id)) {
            c.getSource().sendFailure(t("zone.inconnue", "Zone inconnue : %s", id));
            return 0;
        }
        ok(c.getSource(), t("zone.retiree", "Zone %s retiree.", id));
        return 1;
    }

    // ------------------------------------------------------------------------------------------------ tenues et corps (28/12)
    private static final String[] ETATS = {"intact", "creuse", "os", "parti"}, CASQUE = {"neuf", "cabosse", "parti"}, GILET = {"neuf", "touche", "perce"},
            TETE = {"partie", "remise"};

    private static String[] tenues() {
        Tenue[] t = Tenue.values();
        String[] noms = new String[t.length];
        for (int i = 0; i < t.length; i++) noms[i] = t[i].name().toLowerCase(Locale.ROOT);
        return noms;
    }

    private static SuggestionProvider<CommandSourceStack> parmi(String[] mots) {
        return (c, b) -> {
            for (String m : mots) if (m.startsWith(b.getRemainingLowerCase())) b.suggest(m);
            return b.buildFuture();
        };
    }

    private static int place(String[] mots, String mot) {
        for (int i = 0; i < mots.length; i++) if (mots[i].equals(mot)) return i;
        return -1;
    }

    /** Les zombies HeraliZ de la sélection ; message d'erreur et liste vide s'il n'y en a aucun. */
    private static List<ZombieSurvie> cibles(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
        List<ZombieSurvie> l = new ArrayList<>();
        for (Entity e : EntityArgument.getEntities(c, "cibles")) if (e instanceof ZombieSurvie z && z.isAlive()) l.add(z);
        if (l.isEmpty()) c.getSource().sendFailure(t("corps.aucun", "Aucun zombie HeraliZ dans la selection."));
        return l;
    }

    private static int inconnu(CommandContext<CommandSourceStack> c, String mot, String[] possibles) {
        c.getSource().sendFailure(t("corps.inconnu", "Inconnu : %s. Possibles : %s.", mot, String.join(", ", possibles)));
        return 0;
    }

    private static int tenue(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
        String nom = StringArgumentType.getString(c, "nom").toLowerCase(Locale.ROOT);
        int n = place(tenues(), nom);
        if (n < 0) return inconnu(c, nom, tenues());
        List<ZombieSurvie> l = cibles(c);
        Tenue tenue = Tenue.values()[n];
        for (ZombieSurvie z : l) {
            z.tenue(tenue);
            DemembrementServeur.poser(z, z.etat(), 0);
        }
        if (!l.isEmpty()) ok(c.getSource(), t("tenue.ok", "%s zombie(s) : tenue %s.", l.size(), nom));
        return l.size();
    }

    private static int corps(CommandContext<CommandSourceStack> c, String quoi) throws CommandSyntaxException {
        int morceau = -1, etat = -1, nombre = 0;
        if (quoi.equals("morceau")) {
            String nom = StringArgumentType.getString(c, "nom").toLowerCase(Locale.ROOT);
            morceau = Morceaux.parNom(nom);
            if (morceau < 0) return inconnu(c, nom, Morceaux.noms());
        }
        if (quoi.equals("balles")) {
            nombre = IntegerArgumentType.getInteger(c, "nombre");
        } else if (!quoi.equals("neuf")) {
            String[] possibles = quoi.equals("morceau") ? ETATS : quoi.equals("casque") ? CASQUE : quoi.equals("gilet") ? GILET : TETE;
            String mot = StringArgumentType.getString(c, "etat").toLowerCase(Locale.ROOT);
            etat = place(possibles, mot);
            if (etat < 0) return inconnu(c, mot, possibles);
        }
        List<ZombieSurvie> l = cibles(c);
        for (ZombieSurvie z : l) {
            long e = z.etat();
            int p = z.protections();
            switch (quoi) {
                case "neuf" -> {
                    e = Corps.de(z.apparence()).etat0;
                    p = 0;
                }
                case "morceau" -> e = Morceaux.mettre(e, morceau, etat);
                case "casque" -> p = (p & ~3) | (etat == 0 ? 0 : etat == 1 ? Morceaux.COIFFE_CABOSSEE : Morceaux.COIFFE_PARTIE);
                case "gilet" -> {
                    for (int q = 0; q < 4; q++) {
                        p &= ~(Morceaux.giletTouche(q) | Morceaux.giletPerce(q));
                        if (etat >= 1) p |= Morceaux.giletTouche(q);
                        if (etat == 2) p |= Morceaux.giletPerce(q);
                    }
                }
                case "tete" -> p = etat == 0 ? p | Morceaux.SANS_TETE | Morceaux.COIFFE_PARTIE : p & ~Morceaux.SANS_TETE;
                default -> {
                }
            }
            if (quoi.equals("balles")) DemembrementServeur.rafale(z, nombre);
            else DemembrementServeur.poser(z, e, p);
        }
        if (!l.isEmpty()) ok(c.getSource(), t("corps.ok", "%s zombie(s) : corps change.", l.size()));
        return l.size();
    }

    // ------------------------------------------------------------------------------------------------ animaux zombies (28/12)
    private static final String[] ETATS_ANIMAL = {"intact", "os", "parti"};

    private static String[] especes() {
        String[] noms = new String[Espece.nombre()];
        for (int i = 0; i < noms.length; i++) noms[i] = Espece.de(i).cle;
        return noms;
    }

    /**
     * {@code /zombies animal <espece> [nombre]} : pose des animaux zombies autour de soi (essais du staff). Ils ne portent pas l'étiquette
     * du peuplement : ni butin ni points, et Minecraft les retire de lui-même loin des joueurs.
     */
    private static int animal(CommandContext<CommandSourceStack> c, int nombre) {
        CommandSourceStack s = c.getSource();
        String nom = StringArgumentType.getString(c, "espece");
        Espece espece = Espece.parNom(nom);
        if (espece == null) return inconnu(c, nom, especes());
        ServerLevel sl = s.getLevel();
        Vec3 p = s.getPosition();
        RandomSource rnd = sl.getRandom();
        double rayon = nombre == 1 ? 0 : 1.5 + Math.sqrt(nombre);
        int poses = 0;
        for (int i = 0; i < nombre; i++) {
            AnimalZombie a = ZombiesSurvie.ANIMAL.get().create(sl);
            if (a == null) break;
            double angle = rnd.nextDouble() * Math.PI * 2, d = Math.sqrt(rnd.nextDouble()) * rayon;
            a.espece(espece);
            a.moveTo(p.x + Math.cos(angle) * d, p.y, p.z + Math.sin(angle) * d, rnd.nextFloat() * 360f, 0f);
            a.finalizeSpawn(sl, sl.getCurrentDifficultyAt(a.blockPosition()), MobSpawnType.COMMAND, null, null);
            if (sl.addFreshEntity(a)) poses++;
        }
        ok(s, t("animal.ok", "%s animal(aux) zombie(s) : %s.", poses, espece.cle));
        return poses;
    }

    /** Les cinq morceaux d'un animal, et « tout ». */
    private static String[] morceauxAnimal() {
        String[] m = MorceauxAnimal.noms(), l = java.util.Arrays.copyOf(m, m.length + 1);
        l[m.length] = "tout";
        return l;
    }

    /**
     * {@code /zombies animal_corps <cibles> <tete|patte_avant_d|...|tout> <intact|os|parti>} : change le corps d'animaux zombies (essais,
     * captures). {@code tout intact} : le corps de départ de l'espèce. Tête partie : l'animal tombe.
     */
    private static int corpsAnimal(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
        String nom = StringArgumentType.getString(c, "nom").toLowerCase(Locale.ROOT), mot = StringArgumentType.getString(c, "etat").toLowerCase(Locale.ROOT);
        boolean tout = nom.equals("tout");
        int morceau = MorceauxAnimal.parNom(nom);
        if (morceau < 0 && !tout) return inconnu(c, nom, morceauxAnimal());
        int k = place(ETATS_ANIMAL, mot);
        if (k < 0) return inconnu(c, mot, ETATS_ANIMAL);
        int etat = k == 0 ? MorceauxAnimal.INTACT : k == 1 ? MorceauxAnimal.OS : MorceauxAnimal.PARTI;
        int n = 0;
        for (Entity e : EntityArgument.getEntities(c, "cibles")) {
            if (!(e instanceof AnimalZombie a) || !a.isAlive()) continue;
            int corps = a.etat();
            if (!tout) corps = MorceauxAnimal.mettre(corps, morceau, etat);
            else if (etat == MorceauxAnimal.INTACT) corps = CorpsAnimal.de(a.espece()).etat0;
            else for (int m = 0; m < MorceauxAnimal.NOMBRE; m++) corps = MorceauxAnimal.mettre(corps, m, etat);
            DemembrementAnimaux.poser(a, corps);
            n++;
        }
        if (n == 0) c.getSource().sendFailure(t("animal.aucun", "Aucun animal zombie dans la selection."));
        else ok(c.getSource(), t("animal.corps", "%s animal(aux) zombie(s) : corps change.", n));
        return n;
    }
}
