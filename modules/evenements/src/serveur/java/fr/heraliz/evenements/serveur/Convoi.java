package fr.heraliz.evenements.serveur;

import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.evenements.convoi.ConvoiServeur;
import fr.heraliz.evenements.convoi.ReglagesConvoi;
import fr.heraliz.evenements.convoi.Trajets;
import fr.heraliz.evenements.convoi.VehiculeConvoiServeur;
import fr.heraliz.evenements.Entites;
import fr.heraliz.evenements.soldats.ReglagesSoldats;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.Random;

/**
 * Convoi militaire (26/12, docs/EVENEMENTS.md §4.5) : quelques véhicules et leurs soldats traversent l'île par les vraies routes,
 * s'arrêtent, repartent. Ils ne se battent que si on les attaque. Trois tailles tirées au sort ({@code convoi.json}) : plus c'est
 * dur, plus il y a de butin. À l'arrêt, la cargaison (caisses T6, coffre T7) est posée derrière le camion, fermée tant qu'un
 * soldat est debout ; s'il repart, elle repart avec lui. Tous morts : elle s'ouvre, un objet d'événement à revendre à Mila est
 * dans le coffre T7 (sinon sur le corps du chef), et les clans qui se sont battus gagnent des points de saison
 * ({@code events.points.convoi}, multipliés par la taille, plafond par clan et par jour). Personne n'attaque : il sort de la
 * carte, rien n'est donné. Le mouvement et le combat : {@link ConvoiServeur}. Sans convoi : un test par tick.
 */
final class Convoi implements Evenement {
    static final String ID = "convoi";
    private static final Random ALEA = new Random();

    @Nullable
    private ConvoiServeur convoi;
    private String id = "";
    private boolean points, attaqueDite;
    @Nullable
    private MinecraftServer serveur;
    private final List<BlockPos> coffresT7 = new ArrayList<>();
    private int caissesPosees;
    /** Taille demandée par le staff pour le prochain ({@code /event convoi <taille>}). */
    @Nullable
    private static String tailleDemandee;
    /** Essai du staff ({@code /event convoi essai}) : ce trajet, à partir de cette distance ; -1 : tiré au sort, depuis le début. */
    private static int trajetDemande = -1, metresDemandes;
    /** Essai réglé sur le train ({@code /event convoi essai <taille> <trajet> train}) : il arrive au passage à niveau en même temps que lui, sans étape. */
    private static boolean avecTrain;

    Convoi() {
        Entites.VEHICULE_USINE.serveur(VehiculeConvoiServeur::new);
        MinecraftForge.EVENT_BUS.addListener(this::tick);
        MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent e) -> montrer(e.getEntity()));
        MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerChangedDimensionEvent e) -> montrer(e.getEntity()));
        MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerRespawnEvent e) -> montrer(e.getEntity()));
    }

    private void montrer(net.minecraft.world.entity.player.Player p) {
        ConvoiServeur c = convoi;
        if (c != null && p instanceof ServerPlayer s && s.level().dimension() == Level.OVERWORLD) c.montrer(s);
    }

    private void tick(TickEvent.ServerTickEvent e) {
        if (convoi == null || e.phase != TickEvent.Phase.END) return;
        try {
            convoi.tick();
        } catch (RuntimeException ex) {
            HeralizEvenements.LOG.error("[evenements] {} en erreur : annule", id, ex);
            annuler(e.getServer(), "erreur");
        }
    }

    @Override
    public String id() {
        return ID;
    }

    static boolean demander(String taille) {
        if (!ReglagesConvoi.tailles().containsKey(taille)) return false;
        tailleDemandee = taille;
        return true;
    }

    @Nullable
    @Override
    public String refus(MinecraftServer server) {
        if (Trajets.tous().isEmpty()) return "trajets absents du mod";
        String reseau = fr.heralisz.utils.train.TrainServeur.donnees(server).reseau;
        if (!Trajets.reseau().equals(reseau)) return (trajetDemande >= 0 ? "trajet " + (trajetDemande + 1) : "aucun trajet") + " introuvable sur cette carte (routes de « " + Trajets.reseau()
                + " », ici « " + reseau + " »)";
        if (trajetDemande >= 0) return avecTrain && ConvoiServeur.departTrain(server.overworld(), Trajets.tous().get(trajetDemande)) < 0
                ? "pas de train au passage a niveau de ce trajet dans les trois minutes (ou aucun passage)" : null;
        return ConvoiServeur.candidats(server.overworld(), 120).isEmpty() ? "un joueur est pres de chaque point de depart" : null;
    }

    @Override
    public boolean demarrer(MinecraftServer server, int numero, boolean points, String par) {
        ServerLevel l = server.overworld();
        int joueurs = Outils.joueursCarte(server);
        ReglagesConvoi.Taille t = taille(joueurs);
        List<Trajets.Trajet> possibles = ConvoiServeur.candidats(l, 120);
        if (t == null || possibles.isEmpty() && trajetDemande < 0) return false;
        Trajets.Trajet trajet = trajetDemande >= 0 ? Trajets.tous().get(trajetDemande) : possibles.get(0);
        boolean direct = avecTrain;
        double depart = direct ? ConvoiServeur.departTrain(l, trajet) : trajetDemande >= 0 ? Mth.clamp(metresDemandes, 0, trajet.longueur - 80) : 0;
        if (depart < 0) return false;
        // entre le moins et le plus de la taille, selon le monde sur la carte (au plus à 20 joueurs)
        int soldats = t.soldatsMin() + (int) Math.round((t.soldatsMax() - t.soldatsMin()) * Mth.clamp((joueurs - 4) / 16.0, 0, 1));
        boolean lourd = ALEA.nextDouble() < t.minigun();
        id = ID + "#" + numero;
        this.points = points;
        serveur = server;
        coffresT7.clear();
        caissesPosees = 0;
        attaqueDite = false;
        convoi = new ConvoiServeur(l, numero, id, t, trajet, depart, soldats, lourd, rapport());
        if (direct) convoi.sansEtape();
        double[] a = new double[3], b = new double[3];
        trajet.point(depart, a);
        trajet.point(trajet.longueur, b);
        String de = Outils.secteur(l, a[0], a[2]), vers = Outils.secteur(l, b[0], b[2]);
        Outils.journal(id + " lance par " + par + " : " + t.id() + ", " + soldats + " soldats" + (lourd ? " dont un minigun" : "") + ", trajet " + trajet.nom + " (" + de + " vers " + vers
                + ", " + Math.round(trajet.longueur) + " m)" + (points ? "" : ", sans points"));
        Outils.annoncer(server, Outils.t("heraliz_evenements.convoi.depart." + t.id(), "Un convoi militaire est entré sur l'île, secteur %s, en route vers %s.", de, vers)
                .withStyle(ChatFormatting.GOLD), true);
        return true;
    }

    @Nullable
    private static ReglagesConvoi.Taille taille(int joueurs) {
        Map<String, ReglagesConvoi.Taille> l = ReglagesConvoi.tailles();
        String demande = tailleDemandee;
        tailleDemandee = null;
        if (demande != null && l.containsKey(demande)) return l.get(demande);
        int total = 0;
        for (ReglagesConvoi.Taille t : l.values()) if (joueurs >= t.joueursMin()) total += t.poids();
        if (total <= 0) return l.isEmpty() ? null : l.values().iterator().next();
        int n = ALEA.nextInt(total);
        for (ReglagesConvoi.Taille t : l.values()) {
            if (joueurs < t.joueursMin()) continue;
            n -= t.poids();
            if (n < 0) return t;
        }
        return null;
    }

    private ConvoiServeur.Rapport rapport() {
        return new ConvoiServeur.Rapport() {
            @Override
            public void attaque(ConvoiServeur c, ServerPlayer par) {
                String sec = Outils.secteur(par.serverLevel(), c.ou().x, c.ou().z);
                Outils.journal(id + " : attaque par " + par.getGameProfile().getName() + " (secteur " + sec + ")");
                if (attaqueDite) return;                                       // une seule annonce par convoi
                attaqueDite = true;
                Outils.annoncer(par.server, Outils.t("heraliz_evenements.convoi.attaque", "Le convoi est attaqué, secteur %s !", sec).withStyle(ChatFormatting.GOLD), false);
            }

            @Override
            public void arrete(ConvoiServeur c) {
                poser(c);
            }

            @Override
            public void repart(ConvoiServeur c) {
                reprendre();
            }

            @Override
            public void vaincu(ConvoiServeur c) {
                Convoi.this.vaincu(c);
            }

            @Override
            public void fini(ConvoiServeur c, String pourquoi) {
                if (!Etat.recompense(id)) reprendre();
                Outils.journal(id + " : fin (" + pourquoi + ")");
                if (serveur != null && pourquoi.equals("fin du trajet")) {
                    Outils.annoncer(serveur, Outils.t("heraliz_evenements.convoi.parti", "Le convoi militaire a quitté l'île sans être inquiété.").withStyle(ChatFormatting.GRAY), false);
                }
                convoi = null;
            }
        };
    }

    // ------------------------------------------------------------------ cargaison
    /**
     * Places derrière le camion (recul, 0, côté), les meilleures d'abord. Une route est faite de couches d'un à huit huitièmes de bloc : HeraliZ Loot remplit
     * celles qui sont sous la caisse (PointsT7.socle), ce qui fait une bosse, un demi-bloc le plus souvent. On cherche donc la plus petite bosse, jusqu'à
     * 12 blocs derrière : 12 cm en général (essai sur 1 642 endroits des routes de l'île).
     */
    private static List<Vec3> places(ConvoiServeur c) {
        List<Vec3> l = new ArrayList<>();
        java.util.Map<Vec3, Double> notes = new java.util.IdentityHashMap<>();
        for (double recul = 1.8; recul < 12; recul += 0.8) {
            for (double cote : new double[]{0, 1.7, -1.7, 3.4, -3.4, 5.1, -5.1}) {
                double b = bosse(c, recul, cote);
                if (Double.isNaN(b)) continue;
                Vec3 v = new Vec3(recul, 0, cote);
                l.add(v);
                notes.put(v, b + 0.02 * recul);
            }
        }
        l.sort(java.util.Comparator.comparingDouble(notes::get));
        return l;
    }

    /** De combien le sol est sous le bloc où la caisse se poserait, ici et juste autour ; NaN : pas de sol. */
    private static double bosse(ConvoiServeur c, double recul, double cote) {
        Vec3 s = c.derriere(recul, cote);
        if (s == null) return Double.NaN;
        double haut = Math.ceil(s.y - 1.0E-3), pire = haut - s.y;
        for (int k = 0; k < 4; k++) {
            Vec3 q = c.derriere(recul + (k == 0 ? 1 : k == 1 ? -1 : 0), cote + (k == 2 ? 1 : k == 3 ? -1 : 0));
            if (q == null) return Double.NaN;
            pire = Math.max(pire, q.y > haut + 0.02 ? 1 : haut - q.y);       // plus haut : la caisse serait enfoncée dans le talus
        }
        return pire;
    }

    /** Coffre T7 et caisses T6 derrière le camion, fermés tant qu'un soldat est debout. */
    private void poser(ConvoiServeur c) {
        if (serveur == null || caissesPosees > 0) return;
        ServerLevel l = serveur.overworld();
        int presence = (ReglagesConvoi.presence()) * 1200;
        // là où le sol est le plus au niveau d'un bloc entier, le plus près possible derrière le camion
        List<Vec3> places = places(c);
        List<BlockPos> prises = new ArrayList<>();
        Direction face = Direction.fromYRot(c.cap() + 180);
        String nom = objet();
        int t7 = c.taille.t7(), t6 = c.taille.t6(), suivant = 0;
        List<String> noms = new ArrayList<>(ReglagesConvoi.caissesT6());
        Collections.shuffle(noms, ALEA);
        for (Vec3 v : places) {
            if (t7 <= 0 && t6 <= 0) break;
            Vec3 s = c.derriere(v.x, v.z);
            if (s == null) continue;
            BlockPos p = BlockPos.containing(s.x, Math.ceil(s.y - 1.0E-3), s.z);
            boolean loin = true;
            for (BlockPos q : prises) loin &= q.distSqr(p) >= 6;
            if (!loin || !c.libre(new AABB(p), 0.35)) continue;
            if (t7 > 0) {
                if (!Caisses.t7(l, p, face, ReglagesConvoi.coffreT7(), presence, nom)) continue;
                coffresT7.add(p);
                t7--;
            } else {
                boolean pose = false;
                for (int k = 0; k < Math.min(4, noms.size()) && !pose; k++) pose = Caisses.t6(l, p, face, noms.get((suivant + k) % noms.size()), presence, nom, b -> c.libre(b, 0.25));
                if (!pose) continue;
                suivant++;
                t6--;
            }
            prises.add(p);
            caissesPosees++;
        }
        if (!Etat.recompense(id)) Caisses.noter(nom, prises);
        Outils.journal(id + " : a l'arret en " + BlockPos.containing(c.ou()).toShortString() + ", " + caissesPosees + " caisse(s) posee(s)" + (t7 + t6 > 0 ? ", " + (t7 + t6) + " SANS PLACE" : ""));
    }

    /** Il repart (ou le staff l'annule) sans avoir été vaincu : les caisses fermées repartent avec lui. */
    private void reprendre() {
        if (serveur == null || caissesPosees == 0) return;
        Caisses.retirer(serveur.overworld(), objet(), coffresT7);
        Caisses.oublier(objet());
        coffresT7.clear();
        caissesPosees = 0;
    }

    /** Numéro porté par les caisses et l'objet : « !essai » sans points (hérals à la revente, jamais de points). */
    private String objet() {
        return points ? id : id + ObjetsServeur.SUFFIXE_ESSAI;
    }

    @Nullable
    @Override
    public Component refusOuverture(ServerPlayer p, String quoi) {
        ConvoiServeur c = convoi;
        String base = quoi.endsWith(ObjetsServeur.SUFFIXE_ESSAI) ? quoi.substring(0, quoi.length() - ObjetsServeur.SUFFIXE_ESSAI.length()) : quoi;
        if (Etat.recompense(base)) return null;
        if (c != null && base.equals(id)) {
            int n = c.escouade().vivants();
            if (n > 0 && !c.escouade().toucher(p, false)) return Outils.t("heraliz_evenements.soldat.averti", "Les soldats te surveillent · insiste et ils tirent").withStyle(ChatFormatting.RED);
            return (n > 1 ? Outils.t("heraliz_evenements.convoi.caisse_soldats", "Caisse verrouillée · %s soldats encore debout", String.valueOf(n))
                    : Outils.t("heraliz_evenements.convoi.caisse_soldat", "Caisse verrouillée · 1 soldat encore debout")).withStyle(ChatFormatting.GOLD);
        }
        // caisse d'un convoi interrompu (serveur coupé en plein combat) : jamais gagnée, elle reste fermée jusqu'à sa disparition
        return Outils.t("heraliz_evenements.convoi.caisse_perdue", "Caisse scellée · le convoi est reparti").withStyle(ChatFormatting.GRAY);
    }

    // ------------------------------------------------------------------ victoire
    private void vaincu(ConvoiServeur c) {
        MinecraftServer server = serveur;
        if (server == null || !Etat.recompenser(id)) return;                      // noté sur le disque AVANT de donner quoi que ce soit
        Caisses.oublier(objet());
        ServerLevel l = server.overworld();
        if (caissesPosees == 0) poser(c);                                          // tués avant l'arrêt complet
        String sec = Outils.secteur(l, c.ou().x, c.ou().z);
        // l'objet d'événement : HeraliZ Loot le met dans le coffre T7 ; sans coffre T7, il est sur le corps du chef
        if (coffresT7.isEmpty()) {
            ItemStack s = ObjetsServeur.creer(objet());
            if (!s.isEmpty() && !c.escouade().glisser(s)) {
                Vec3 v = c.derriere(2, 0);
                if (v == null) v = c.ou().add(0, 1, 0);
                l.addFreshEntity(new net.minecraft.world.entity.item.ItemEntity(l, v.x, v.y + 0.3, v.z, s));
            }
        }
        Outils.annoncer(server, Outils.t("heraliz_evenements.convoi.pris", "Le convoi du secteur %s est tombé : sa cargaison est à prendre.", sec).withStyle(ChatFormatting.GOLD), true);
        Partage.donner(server, id, ID, c.escouade().degats(), c.taille.points(), ReglagesConvoi.partMin(), points);
    }

    // ------------------------------------------------------------------ staff
    static LiteralArgumentBuilder<CommandSourceStack> commande() {
        return Commands.literal("convoi").requires(s -> s.hasPermission(4))
                .then(Commands.literal("info").executes(c -> {
                    Convoi e = (Convoi) Directeur.EVENEMENTS.get(ID);
                    ConvoiServeur q = e.convoi;
                    String t = q == null ? "Aucun convoi en cours." : e.id + " : " + q.taille.id() + ", trajet " + q.trajet() + ", en " + BlockPos.containing(q.ou()).toShortString() + " (secteur "
                            + Outils.secteur(c.getSource().getServer().overworld(), q.ou().x, q.ou().z) + "), " + q.escouade().vivants() + "/" + q.escouade().total() + " soldats debout"
                            + (q.attaque() ? ", ATTAQUÉ" : "") + (e.points ? "" : ", sans points") + (q.escouade().bilan().isEmpty() ? "" : " ; " + q.escouade().bilan());
                    return dire(c.getSource(), t);
                }))
                .then(Commands.literal("arret").executes(c -> {
                    Convoi e = (Convoi) Directeur.EVENEMENTS.get(ID);
                    String non = e.convoi == null ? "Aucun convoi en cours." : e.convoi.etape();
                    if (non == null) return dire(c.getSource(), "Le convoi s'arrête au prochain endroit permis.");
                    c.getSource().sendFailure(Component.literal(non));
                    return 0;
                }))
                .then(Commands.literal("lancer").then(Commands.argument("taille", StringArgumentType.word())
                        .suggests((c, b) -> SharedSuggestionProvider.suggest(ReglagesConvoi.tailles().keySet(), b))
                        .executes(c -> lancer(c, false))
                        .then(Commands.literal("avec_points").executes(c -> lancer(c, true)))))
                // essai : ce trajet (numéro, 1 au premier), à partir de cette distance de son début (mètres), sans points sauf « avec_points » ;
                // « train » : parti pour arriver au passage à niveau en même temps que le train
                .then(Commands.literal("essai").then(Commands.argument("taille", StringArgumentType.word())
                        .suggests((c, b) -> SharedSuggestionProvider.suggest(ReglagesConvoi.tailles().keySet(), b))
                        .then(Commands.argument("trajet", IntegerArgumentType.integer(1))
                                .then(Commands.literal("train").executes(c -> essai(c, 0, true, false)))
                                .then(Commands.argument("metres", IntegerArgumentType.integer(0))
                                        .executes(c -> essai(c, IntegerArgumentType.getInteger(c, "metres"), false, false))
                                        .then(Commands.literal("avec_points").executes(c -> essai(c, IntegerArgumentType.getInteger(c, "metres"), false, true)))))));
    }

    private static int essai(CommandContext<CommandSourceStack> c, int metres, boolean train, boolean points) {
        int n = IntegerArgumentType.getInteger(c, "trajet") - 1;
        if (n >= Trajets.tous().size()) {
            c.getSource().sendFailure(Component.literal("Trajets : 1 à " + Trajets.tous().size() + "."));
            return 0;
        }
        trajetDemande = n;
        metresDemandes = metres;
        avecTrain = train;
        try {
            return lancer(c, points);
        } finally {
            trajetDemande = -1;
            avecTrain = false;
        }
    }

    /** Réponse au staff, visible aussi quand la règle sendCommandFeedback est coupée. */
    private static int dire(CommandSourceStack s, String t) {
        if (s.getEntity() instanceof ServerPlayer p) p.sendSystemMessage(Component.literal(t));
        else s.sendSuccess(() -> Component.literal(t), false);
        return 1;
    }

    private static int lancer(CommandContext<CommandSourceStack> c, boolean points) {
        String t = StringArgumentType.getString(c, "taille");
        if (!demander(t)) {
            c.getSource().sendFailure(Component.literal("Taille inconnue : " + t + " (" + String.join(", ", ReglagesConvoi.tailles().keySet()) + ")."));
            return 0;
        }
        try {
            return Commandes.lancer(c, ID, points);
        } finally {
            tailleDemandee = null;
        }
    }

    // ------------------------------------------------------------------ cycle
    @Override
    public boolean actif() {
        return convoi != null;
    }

    @Override
    public void seconde(MinecraftServer server) {
    }

    @Override
    public void minute(MinecraftServer server) {
        Caisses.minute(server);                                                     // aussi celles de la plateforme
    }

    @Override
    public void annuler(MinecraftServer server, String motif) {
        ConvoiServeur c = convoi;
        if (c == null) return;
        c.retirer(motif, true);
        convoi = null;
    }

    /** Arrêt du serveur : un convoi vaincu laisse ses caisses ouvertes ; sinon tout est repris. */
    @Override
    public void arret(MinecraftServer server) {
        annuler(server, "arret du serveur");
    }

    @Override
    public void recharger() {
        ReglagesConvoi.charger();
        ReglagesSoldats.charger();
    }
}
