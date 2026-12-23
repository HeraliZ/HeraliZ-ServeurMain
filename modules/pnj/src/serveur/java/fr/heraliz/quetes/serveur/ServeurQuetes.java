package fr.heraliz.quetes.serveur;

import fr.heraliz.quetes.HeralizQuetes;
import fr.heraliz.quetes.entite.Pnj;
import fr.heraliz.quetes.objet.Baguette;
import fr.heraliz.quetes.pont.Partie;
import fr.heraliz.quetes.reseau.Reseau;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.event.server.ServerStoppingEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.IEventBus;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * Partie serveur de HeraliZ Quêtes : fichiers des PNJ, progression des joueurs, dialogues, commandes, et les événements
 * du jeu qui font avancer les quêtes (créatures tuées, clics sur les points, endroits atteints, extraction, mort).
 */
public final class ServeurQuetes implements Partie {
    private static int ticks;
    /** 19/11 (audit des lenteurs, C2) : jamais sur le tick de la sauvegarde automatique de Minecraft (Etalement du noyau). */
    private static final int DECALAGE_ECRITURE = fr.heraliz.noyau.api.Etalement.decalage("quetes.progressions", 600);
    /** Dernières lueurs envoyées à chaque joueur (pour ne renvoyer que ce qui change). */
    private static final Map<UUID, Integer> LUEURS = new HashMap<>();

    @Override
    public void init(IEventBus busMod) {
        HeralizQuetes.PNJ_USINE.serveur(PnjServeur::new);
        // PNJ présents dans les mondes (20/11, audit du tick) : cherchés là plutôt que parmi toutes les entités
        PnjCharges.enregistrer();
        Baguette.SERVEUR = ServeurQuetes::baguette;
        Reseau.CHOIX.brancher(r -> Dialogues.choix(r.joueur(), r.message()));
        // bloc recycleur du spawn (25/10)
        fr.heraliz.quetes.bloc.Recycleur.OUVRIR.brancher(o -> Recyclage.ouvrirBloc(o.joueur(), o.pos()));
        // recycleur de la carte (31/10) : contenu partagé, gardé hors du monde par sa version serveur
        HeralizQuetes.RECYCLEUR_CARTE_USINE.serveur(RecycleurCarteEntiteServeur::new);
        fr.heraliz.quetes.bloc.RecycleurCarte.OUVRIR_CARTE.brancher(o -> Recyclage.ouvrirCarte(o.joueur(), o.pos()));
        // 21/11 (audit) : journal et actions du journal, 4 demandes par seconde au plus (chacune refait et renvoie le journal)
        Reseau.DEMANDE_JOURNAL.brancher(r -> {
            if (demandeOk(r.joueur())) Moteur.envoyerJournal(r.joueur(), r.message().ouvrir());
        });
        Reseau.ACTION.brancher(r -> {
            if (demandeOk(r.joueur())) action(r.joueur(), r.message());
        });
        Reseau.ACHAT.brancher(r -> Marchands.achat(r.joueur(), r.message()));
        Reseau.VENTE.brancher(r -> Marchands.vente(r.joueur(), r.message()));
        Reseau.MODIF.brancher(r -> EditionMarchands.modif(r.joueur(), r.message()));
        Reseau.TROC.brancher(r -> Echanges.troc(r.joueur(), r.message()));
        Reseau.AJOUT_ECHANGE.brancher(r -> EditionMarchands.ajoutEchange(r.joueur(), r.message()));
        Reseau.CODE.brancher(r -> Moteur.code(r.joueur(), r.message().point(), r.message().code()));
        // quêtes du jour (26/10) ; 6 = écran fermé (la remise en attente se fait tout de suite). 21/11 (validation de l'audit) :
        // 4 demandes par seconde au plus, comme le journal (chacune refait et renvoie l'écran) ; la fermeture passe toujours
        Reseau.JOUR_ACTION.brancher(r -> {
            if (r.message().type() == 6) Journalieres.ferme(r.joueur());
            else if (cadence(DEMANDES_JOUR, r.joueur())) Journalieres.action(r.joueur(), r.message());
        });

        // progressions des joueurs écrites sur un fil à part (01/11), attendues à l'arrêt du serveur
        EcrituresFond.init();
        MinecraftForge.EVENT_BUS.addListener(ServeurQuetes::demarrage);
        MinecraftForge.EVENT_BUS.addListener(ServeurQuetes::arret);
        // bourses de hérals (18/11) : registre réécrit et fermé quand plus rien ne bouge (après l'enregistrement des joueurs)
        MinecraftForge.EVENT_BUS.addListener((net.minecraftforge.event.server.ServerStoppedEvent e) -> Bourses.arreter());
        MinecraftForge.EVENT_BUS.addListener((RegisterCommandsEvent e) -> Commandes.enregistrer(e.getDispatcher()));
        MinecraftForge.EVENT_BUS.addListener(ServeurQuetes::connexion);
        MinecraftForge.EVENT_BUS.addListener(ServeurQuetes::deconnexion);
        // 02/11 : recycleur du spawn ouvert à la déconnexion : son contenu revient dans l'inventaire AVANT que le joueur
        // soit enregistré (en premier : avant le bilan des quêtes du jour) ; objets gardés rendus à la réapparition
        MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, (PlayerEvent.PlayerLoggedOutEvent e) -> {
            if (e.getEntity() instanceof ServerPlayer p) MenuRecycleurServeur.deconnexion(p);
        });
        MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerRespawnEvent e) -> {
            if (!(e.getEntity() instanceof ServerPlayer p)) return;
            GardeRecycleur.rendre(p);
            ObjetsARendre.rendre(p);
        });
        MinecraftForge.EVENT_BUS.addListener(ServeurQuetes::changementMonde);
        // 15/11 : tick de la dernière réapparition (en premier, avant toute téléportation qui la suit) : voir changementMonde
        MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, (PlayerEvent.PlayerRespawnEvent e) -> {
            if (!e.isEndConquered() && e.getEntity() instanceof ServerPlayer p) REAPPARUS.put(p.getUUID(), p.server.getTickCount());
        });
        MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, ServeurQuetes::mortATerre);
        MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, ServeurQuetes::mort);
        MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, ServeurQuetes::blessure);
        MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGH, ServeurQuetes::clicBloc);
        MinecraftForge.EVENT_BUS.addListener(ServeurQuetes::tickJoueur);
        MinecraftForge.EVENT_BUS.addListener(ServeurQuetes::tickServeur);
        MinecraftForge.EVENT_BUS.addListener(SaisonQuetes::ramassage);
        MinecraftForge.EVENT_BUS.addListener(SaisonQuetes::poseParTable);
    }

    private static void demarrage(ServerStartedEvent e) {
        Bourses.demarrer(e.getServer());
        Moteur.demarrer(e.getServer());
        Moteur.brancherCaptures();   // étape « capturer » (15/11) : prises de zones de HeraliZ Clans
        Donnees.demarrer(e.getServer().getServerDirectory().toPath());
        EditionMarchands.demarrer(e.getServer().getServerDirectory().toPath());
        PointsGuide.demarrer(e.getServer().getServerDirectory().toPath());
        Catalogue.charger();
        Ponts.relireArmes();
        Journalieres.demarrer(e.getServer());
        LUEURS.clear();
        zonesAVerifier = true;
    }

    /** Zones dangereuses demandées par les quêtes, contrôlées au premier tick (HeraliZ Décors les lit au même démarrage). */
    private static boolean zonesAVerifier;

    /**
     * 21/11 (audit) : demandes du journal des quêtes et actions du journal (suivre, abandonner, visite du Guide), au plus
     * {@value #DEMANDES_PAR_SECONDE} par seconde et par joueur. Chacune refait et renvoie le journal ; un jeu modifié pouvait
     * en envoyer en boucle. Un joueur normal n'en envoie jamais autant (touche J, boutons, Espace pendant la visite) ; une
     * demande en trop est ignorée (rien ne change).
     */
    private static final int DEMANDES_PAR_SECONDE = 4;
    /** Joueur -> {début de la fenêtre d'une seconde (ms), demandes dans cette fenêtre}. */
    private static final Map<UUID, long[]> DEMANDES = new HashMap<>();

    /** Écran des quêtes du jour (21/11, validation) : même cadence, compte à part (le journal n'en prend rien). */
    private static final Map<UUID, long[]> DEMANDES_JOUR = new HashMap<>();

    private static boolean demandeOk(ServerPlayer p) {
        return cadence(DEMANDES, p);
    }

    private static boolean cadence(Map<UUID, long[]> demandes, ServerPlayer p) {
        long t = System.currentTimeMillis();
        long[] c = demandes.computeIfAbsent(p.getUUID(), k -> new long[2]);
        if (t - c[0] >= 1000 || t < c[0]) {
            c[0] = t;
            c[1] = 0;
        }
        return ++c[1] <= DEMANDES_PAR_SECONDE;
    }

    private static void arret(ServerStoppingEvent e) {
        // 21/11 : dernier essai d'écrire les recycleurs de la carte dont l'écriture avait raté
        RecycleurCarteEntiteServeur.arret();
        Donnees.arreter();
        Dialogues.vider();
        Marchands.vider();
        Moteur.arreter();
        Journalieres.arreter();
        ObjetsARendre.vider();
        GardeRecycleur.vider();
        LUEURS.clear();
        DEMANDES.clear();
        DEMANDES_JOUR.clear();
    }

    private static void connexion(PlayerEvent.PlayerLoggedInEvent e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || Moteur.serveur == null) return;
        Donnees.DJoueur j = Donnees.de(p.getUUID());
        j.nom = p.getGameProfile().getName();
        Moteur.nettoyer(p);
        Moteur.envoyerSuivi(p);
        WipeServeur.connexion(p);
        Journalieres.connexion(p);
        GardeRecycleur.rendre(p);
        ObjetsARendre.rendre(p);
    }

    private static void deconnexion(PlayerEvent.PlayerLoggedOutEvent e) {
        if (Moteur.serveur == null) return;
        Dialogues.oublier(e.getEntity().getUUID());
        LUEURS.remove(e.getEntity().getUUID());
        DEMANDES.remove(e.getEntity().getUUID());
        DEMANDES_JOUR.remove(e.getEntity().getUUID());
        A_TERRE_A_LA_MORT.remove(e.getEntity().getUUID());
        Moteur.oublier(e.getEntity().getUUID());
        Marchands.oublier(e.getEntity().getUUID());
        Accueil.oublier(e.getEntity().getUUID());
        SaisonQuetes.oublier(e.getEntity().getUUID());
        Journalieres.deconnexion(e.getEntity().getUUID());
        ObjetsARendre.oublier(e.getEntity().getUUID());
        REAPPARUS.remove(e.getEntity().getUUID());
        GardeRecycleur.oublier(e.getEntity().getUUID());
        Donnees.liberer(e.getEntity().getUUID());
    }

    /** Tick de la dernière réapparition de chaque joueur (15/11). */
    private static final Map<UUID, Integer> REAPPARUS = new HashMap<>();

    private static void changementMonde(PlayerEvent.PlayerChangedDimensionEvent e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || Moteur.serveur == null || !p.isAlive()) return;
        // 15/11 : téléporté au camp dans le tick même de sa réapparition (point de réveil bouché, base refusée) : c'est
        // une mort, pas une extraction (avant, mourir sur la carte comptait comme une extraction pour les quêtes)
        Integer reapparu = REAPPARUS.remove(p.getUUID());
        boolean apresMort = reapparu != null && reapparu == p.server.getTickCount();
        // 25/10 : seulement en revenant de la carte (extraction) ; avant, tout retour au spawn comptait (sortie d'une
        // arène du ClashWar, fin du tutoriel des bases...)
        if (!apresMort && e.getTo().location().toString().equals(Moteur.SPAWN) && e.getFrom() == net.minecraft.world.level.Level.OVERWORLD) {
            Moteur.arriveeSpawn(p);
            Journalieres.extraction(p);
        } else Moteur.envoyerSuivi(p);
    }

    /**
     * Joueurs à terre au moment de leur mort, relevés en priorité HAUTE (24/10) : Réanimation efface l'état « à terre » dans
     * son propre écouteur de mort, de même priorité que {@link #mort} ; selon l'ordre de chargement des mods, l'exécution
     * pouvait ne jamais compter.
     */
    private static final java.util.Map<java.util.UUID, Integer> A_TERRE_A_LA_MORT = new java.util.HashMap<>();

    private static void mortATerre(LivingDeathEvent e) {
        if (e.getEntity() instanceof ServerPlayer p && !p.level().isClientSide && Ponts.aTerre(p)) {
            A_TERRE_A_LA_MORT.put(p.getUUID(), p.server.getTickCount());   // valable ce tick seulement (mort annulée)
        }
    }

    private static void mort(LivingDeathEvent e) {
        if (Moteur.serveur == null || e.getEntity().level().isClientSide) return;
        if (e.getEntity() instanceof ServerPlayer p) {
            if (p.getTags().contains("heraliz_bot")) return;   // bots de charge (/bots) : ni étape « exécuter » ni mort comptée
            // achevé à terre (exécution de Réanimation ou coup de grâce) : l'état « à terre » dure jusqu'à la mort
            Integer releve = A_TERRE_A_LA_MORT.remove(p.getUUID());
            boolean aTerre = (releve != null && releve == p.server.getTickCount()) || Ponts.aTerre(p);
            if (aTerre && e.getSource().getEntity() instanceof ServerPlayer tueur) Moteur.execution(p, tueur);
            if (e.getSource().getEntity() instanceof ServerPlayer tueur) Journalieres.kill(tueur, p);
            Moteur.mortJoueur(p);
            return;
        }
        if (e.getEntity() instanceof Pnj) return;
        ServerPlayer tueur = e.getSource().getEntity() instanceof ServerPlayer sp ? sp : null;
        Moteur.mort(e.getEntity(), tueur);
    }

    private static void blessure(LivingHurtEvent e) {
        if (Moteur.serveur == null || e.getAmount() <= 0 || !(e.getEntity() instanceof ServerPlayer p)) return;
        Moteur.blesse(p);
    }

    private static void clicBloc(PlayerInteractEvent.RightClickBlock e) {
        if (Moteur.serveur == null || e.getHand() != InteractionHand.MAIN_HAND || !(e.getEntity() instanceof ServerPlayer p)) return;
        if (p.getMainHandItem().getItem() instanceof Baguette) return;
        BlockPos pos = e.getPos();
        if (Moteur.clic(p, pos, p.level().getBlockState(pos))) {
            e.setCanceled(true);
            e.setCancellationResult(InteractionResult.SUCCESS);
        }
    }

    private static void tickJoueur(TickEvent.PlayerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || Moteur.serveur == null || !(e.player instanceof ServerPlayer p)) return;
        int t = p.tickCount;
        if (t % 10 == 0) Moteur.tick(p);
        if (t % 10 == 3) SaisonQuetes.fabrication(p);
        if (t % 20 == 5) {
            Donnees.DJoueur j = Donnees.de(p.getUUID());
            if (!j.suivie.isEmpty()) Moteur.suiviBientot(p);
        }
        if (t % 20 == 13) Accueil.seconde(p);
        if (t % 20 == 9) Journalieres.seconde(p);
        if (t % 40 == 7) lueurs(p);
    }

    private static void tickServeur(TickEvent.ServerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || Moteur.serveur == null) return;
        if (zonesAVerifier) {
            zonesAVerifier = false;
            Moteur.verifierZonesDanger();
        }
        Moteur.envoyerSuivisEnAttente();
        WipeServeur.tick(e.getServer());
        ObjetsARendre.tick(e.getServer());
        GardeRecycleur.tick(e.getServer());
        RecycleurCarteEntiteServeur.reessayerEcritures(e.getServer());   // 21/11 : rien tant qu'aucune écriture n'a raté
        if (ticks % 20 == 11) Journalieres.tick(e.getServer());
        // 23/12 (audit avant l'ouverture) : étalée sur 10 s (avant : tous les joueurs dans le même tick)
        if (fr.heraliz.noyau.api.Etalement.tour(++ticks, 600, DECALAGE_ECRITURE)) Donnees.commencerTour();
        Donnees.tick();
    }

    private static void action(ServerPlayer p, Reseau.Action a) {
        Donnees.DJoueur j = Donnees.de(p.getUUID());
        switch (a.type()) {
            case 1 -> {
                if (j.actives.containsKey(a.cle())) j.suivie = a.cle();
            }
            case 2 -> {
                if (a.cle().equals(j.suivie)) j.suivie = "";
            }
            case 3 -> Moteur.abandonner(p, a.cle(), false);
            case 4 -> {
                // toute la visite du Guide passée (jeux d'avant le 04/11 : Espace maintenu, 1.10.4), comme finie
                Accueil.passerVisite(p);
                return;
            }
            case 5 -> {
                // Espace pendant la visite du Guide (04/11) : étape suivante
                Accueil.visiteSuivante(p);
                return;
            }
            case 6 -> {
                // « Quitter le tutoriel » de la fenêtre « Appeler le staff » (18/11)
                Accueil.quitterTuto(p);
                return;
            }
            default -> {
                return;
            }
        }
        Donnees.sale(p.getUUID());
        Moteur.envoyerSuivi(p);
        Moteur.envoyerJournal(p, false);
    }

    private static void lueurs(ServerPlayer p) {
        List<BlockPos> quete = Moteur.lueursQuete(p);
        Accueil.lueurs(p, quete);
        List<BlockPos> staff = new ArrayList<>();
        ItemStack main = p.getMainHandItem();
        if (main.getItem() instanceof Baguette && p.hasPermissions(2)) {
            String monde = p.level().dimension().location().toString();
            for (Points.Point pt : Moteur.points().tous()) {
                if (pt.monde().equals(monde) && pt.pos().distToCenterSqr(p.position()) < 48 * 48) staff.add(pt.pos());
            }
        }
        int h = quete.hashCode() * 31 + staff.hashCode();
        Integer avant = LUEURS.put(p.getUUID(), h);
        if (avant != null && avant == h) return;
        Reseau.envoyer(p, new Reseau.Lueurs(quete, staff));
    }

    /** Baguette du staff : clic droit = poser un point du groupe ; accroupi = retirer le point du bloc. */
    private static InteractionResult baguette(UseOnContext c) {
        if (!(c.getPlayer() instanceof ServerPlayer p) || !p.hasPermissions(2) || Moteur.serveur == null) return InteractionResult.PASS;
        Points pts = Moteur.points();
        BlockPos pos = c.getClickedPos();
        var monde = c.getLevel().dimension().location();
        if (p.isShiftKeyDown()) {
            Points.Point pt = pts.auBloc(monde, pos);
            if (pt != null && pts.retirer(pt.id())) {
                p.sendSystemMessage(Component.translatableWithFallback("heraliz_quetes.cmd.point_retire", "Point %s retiré.", pt.id()));
            }
            LUEURS.remove(p.getUUID());
            return InteractionResult.SUCCESS;
        }
        String groupe = c.getItemInHand().hasTag() ? c.getItemInHand().getTag().getString(Baguette.GROUPE) : "";
        if (groupe.isEmpty()) {
            p.sendSystemMessage(Component.translatableWithFallback("heraliz_quetes.cmd.baguette_vide",
                    "Cette baguette n'a pas de groupe : /quete baguette <groupe>."));
            return InteractionResult.SUCCESS;
        }
        Points.Point deja = pts.auBloc(monde, pos);
        Points.Point pt = pts.ajouter(groupe, monde, pos, "");
        p.sendSystemMessage(deja != null
                ? Component.translatableWithFallback("heraliz_quetes.cmd.point_deja", "Ce bloc est déjà le point %s.", deja.id())
                : Component.translatableWithFallback("heraliz_quetes.cmd.point_ajoute", "Point %s posé en %s %s %s.", pt.id(),
                pos.getX(), pos.getY(), pos.getZ()));
        LUEURS.remove(p.getUUID());
        return InteractionResult.SUCCESS;
    }
}
