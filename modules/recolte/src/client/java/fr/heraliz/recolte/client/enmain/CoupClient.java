package fr.heraliz.recolte.client.enmain;

import fr.heraliz.recolte.arbres.Troncs;
import fr.heraliz.recolte.client.arbres.BoisVu;
import fr.heraliz.recolte.entites.Arbre;
import fr.heraliz.recolte.entites.Gisement;
import fr.heraliz.recolte.objets.OutilRecolte;
import fr.heraliz.recolte.reseau.ReseauRecolte;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.ForgeHooksClient;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;

import java.util.WeakHashMap;

/**
 * Le coup d'un outil de récolte chez le joueur (A_FAIRE §7, PROPOSITION §6 bis). Le serveur décide de tout (outil,
 * portée, cadence de 1,2 s, matière) ; ici, seulement quand part l'attaque et ce qu'on voit :
 * <ul>
 *    <li>outil en main, le clic gauche lance le geste ({@link GestesOutils}) au lieu du coup immédiat de Minecraft (les
 *    clics de la touche Attaquer sont pris au début du tick, comme le marteau de CRac) ; d'autres mods peuvent le
 *    refuser comme un clic de Minecraft (joueur à terre, emote, cinématique : même évènement de Forge) ;</li>
 *    <li>vrai arbre de la carte (24/12, bloc de tronc {@link Troncs}) : à l'impact du geste, un paquet dit au serveur quel bloc est touché
 *    ({@link ReseauRecolte.Coup}) ; rien ne passe par la casse de blocs de Minecraft ;</li>
 *    <li>l'attaque normale de Minecraft part À L'IMPACT du geste ({@link Geste#IMPACT}), sur ce que vise le joueur à cet instant
 *    (gisement, arbre, et aussi un joueur ou un zombie : l'outil reste une arme faible). Arbre ou gisement touché : l'outil s'y
 *    arrête net ; sinon le geste va au bout ;</li>
 *    <li>deux coups alternent (hache : droite puis revers ; pioche : en biais puis d'en haut) ; après un temps sans frapper, on
 *    repart du premier ;</li>
 *    <li>la vue suit le geste (première personne, réglage « effets de distorsion » de Minecraft) ;</li>
 *    <li>clic maintenu : un coup dès que la cadence le permet, tant qu'on vise un gisement ou un arbre debout que
 *    l'outil sait récolter. Un clic un peu trop tôt (0,3 s) est gardé ;</li>
 *    <li>cadence vue ici : un coup toutes les {@link #CADENCE} ticks (1,25 s : les 1,2 s du serveur plus une marge
 *    pour le réseau), et jamais plus vite en temps réel ; pas de coup pendant que l'outil sort ;</li>
 *    <li>inspection : la touche « Inspecter » des armes et des couteaux (TaCZ), l'outil au repos ;</li>
 *    <li>les autres joueurs voient le geste : il part avec le geste de la main GAUCHE de Minecraft (jamais fait par un
 *    autre geste de l'outil, la main gauche du serveur étant vide), que les autres jeux reconnaissent
 *    ({@link #ageVu}).</li>
 * </ul>
 * Rien ne tourne sans outil en main (une comparaison par tick). Aucune allocation par image.
 */
public final class CoupClient {
    /** Ticks entre deux coups, et la même chose en temps réel (ms, un peu moins : ticks irréguliers). */
    static final int CADENCE = 25;
    private static final long CADENCE_MS = CADENCE * 50L - 30L;
    /** Clic gardé s'il arrive au plus tant de ticks avant que le coup soit permis. */
    private static final int CLIC_GARDE = 6;
    /** Sortie de l'outil quand on le prend en main (ticks) : pas de coup avant. */
    private static final int SORTIE = 6;
    /** On repart du premier coup après tant de ticks sans frapper. */
    private static final int SUITE = 45;
    /** Mélanges (s) : début d'un coup, d'une inspection, retour quand elle est coupée par la course, outil rangé. */
    private static final float FONDU_COUP = 0.11F, FONDU_INSPECTION = 0.16F, FONDU_RETOUR = 0.28F, FONDU_RANGE = 0.07F;
    /** Petite secousse de la vue quand on touche un être vivant (ticks, degrés). */
    private static final float SECOUSSE = 5.0F, SECOUSSE_TANGAGE = 0.7F, SECOUSSE_ROULIS = 0.4F;
    private static final String TOUCHE_INSPECTER = "key.tacz.inspect.desc";
    private static final long LOIN = Long.MIN_VALUE / 4L;

    /** Horloge du joueur, en ticks (avance à la fin de chaque tick du jeu). */
    private static long horloge;
    /** Geste en cours du joueur (null : repos), tick où il a 0 tick. */
    private static Geste geste;
    private static long gesteDebut = LOIN;
    /** Coup en cours : début, variantes {touché, dans le vide}, son côté (hache-pioche : pic), impact déjà donné. */
    private static long debut = LOIN;
    private static Geste[] coup;
    private static boolean pic, impactFait = true;
    /** Rang du coup dans la suite (deux coups qui alternent). */
    private static int rang;
    /** Prochain coup permis (tick, ms), dernier clic gardé, sortie de l'outil, dernière secousse. */
    private static long pretA, pretMs, clic = LOIN, sortieDebut = LOIN, secousseDebut = LOIN;
    /** Case et objet tenus au dernier tick (sortie de l'outil quand ils changent). */
    private static int caseVue = -1;
    private static Item objetVu;
    /** Touche d'inspection des armes (cherchée une fois), encore enfoncée depuis le tick d'avant. */
    private static KeyMapping inspecter;
    private static boolean inspecterCherchee, inspecterTenue = true;
    /** Dernier coup sans hache dit au serveur (ms). */
    private static long refusMs;
    /** Vrai pendant que l'évènement de clic est posté ici (il ne doit pas être annulé par {@link #touche}). */
    private static boolean posteIci;
    /** Ligne de geste lue pour la vue (fil d'affichage). */
    private static final float[] VUE = new float[Geste.N];
    /** Mouvement de la vue laissé par un geste coupé avant sa fin (degrés) : il s'éteint en {@link #RESTE} ticks. */
    private static final float RESTE = 6.0F;
    private static float resteT, resteL, resteR;
    private static long resteDebut = LOIN;

    /** Dernier coup vu d'une entité (soi compris, vu de dos). */
    static final class CoupVu {
        /** Début du geste (tick), rang dans la suite, ce qui était visé : 0 rien, 1 arbre, 2 gisement. */
        long debut = LOIN;
        int rang, cible;
    }

    /** Coups vus des autres (et le sien) : oubliés avec l'entité. */
    private static final WeakHashMap<Entity, CoupVu> COUPS = new WeakHashMap<>();

    private CoupClient() {
    }

    static void brancher() {
        MinecraftForge.EVENT_BUS.addListener(EventPriority.NORMAL, false, TickEvent.ClientTickEvent.class, CoupClient::tick);
        MinecraftForge.EVENT_BUS.addListener(EventPriority.NORMAL, false, InputEvent.InteractionKeyMappingTriggered.class, CoupClient::touche);
        MinecraftForge.EVENT_BUS.addListener(EventPriority.LOW, false, ViewportEvent.ComputeCameraAngles.class, CoupClient::vue);
        MinecraftForge.EVENT_BUS.addListener(EventPriority.NORMAL, false, ClientPlayerNetworkEvent.LoggingIn.class, e -> oublier());
        // réapparition, changement de monde : l'outil est repris en main
        MinecraftForge.EVENT_BUS.addListener(EventPriority.NORMAL, false, ClientPlayerNetworkEvent.Clone.class, e -> oublier());
    }

    private static void oublier() {
        geste = null;
        gesteDebut = LOIN;
        debut = LOIN;
        coup = null;
        impactFait = true;
        rang = 0;
        pretA = 0L;
        pretMs = 0L;
        clic = LOIN;
        sortieDebut = LOIN;
        secousseDebut = LOIN;
        resteDebut = LOIN;
        caseVue = -1;
        objetVu = null;
        COUPS.clear();
        PremierePersonne.ATTITUDE.oublier();
        PremierePersonne.ALLURE.arreter();
    }

    // ------------------------------------------------------------------------------------------------ état lu au rendu

    /** Geste en cours du joueur (première personne), null au repos. */
    static Geste geste() {
        return geste;
    }

    /** Secondes depuis le début du geste en cours. */
    static float ageGeste(float partiel) {
        return geste == null ? 0.0F : Math.max(0.0F, ((float) (horloge - gesteDebut) + partiel) / 20.0F);
    }

    /** Horloge douce, en secondes (repart de zéro toutes les 54 minutes : la respiration n'a pas besoin de plus). */
    static float temps(float partiel) {
        return ((float) (horloge & 0xFFFFL) + partiel) / 20.0F;
    }

    /** Hache-pioche : le coup en cours est donné du côté pic (choisi à son début : un gisement visé). */
    static boolean coupPic() {
        return pic;
    }

    /**
     * Dernier coup de cette entité, null si on n'en a vu aucun. Le geste d'un autre joueur est reconnu au geste de sa main gauche
     * (envoyé par son jeu au début du coup) : son début est retrouvé avec {@code swingTime}, même si on le voit un peu après ;
     * ce qu'il vise est cherché une fois, à ce moment. Le sien est noté au début du coup ({@link #lancer}).
     */
    static CoupVu coupVu(LivingEntity e) {
        CoupVu c = COUPS.get(e);
        if (e.swinging && e.swingingArm == InteractionHand.OFF_HAND) {
            long d = horloge - e.swingTime;
            if (c == null) {
                COUPS.put(e, c = new CoupVu());
            }
            if (d > c.debut + 3L) {
                c.rang = d - c.debut > SUITE ? 0 : c.rang + 1;
                c.debut = d;
                c.cible = vise(e);
            }
        }
        return c;
    }

    /** Ticks depuis le début de ce coup, -1 s'il est fini. */
    static float ageVu(CoupVu c, float partiel) {
        if (c == null) {
            return -1.0F;
        }
        float t = (float) (horloge - c.debut) + partiel;
        return t >= 0.0F && t < Geste.FIN ? t : -1.0F;
    }

    /** Ce que vise un joueur, à portée d'outil : 0 rien, 1 un arbre debout, 2 un gisement. */
    private static int vise(LivingEntity e) {
        Vec3 oeil = e.getEyePosition(), bout = oeil.add(e.getLookAngle().scale(4.0));
        int trouve = 0;
        double pres = Double.MAX_VALUE;
        for (Entity r : e.level().getEntities(e, e.getBoundingBox().inflate(4.0), x -> x instanceof Gisement || x instanceof Arbre)) {
            if (r instanceof Arbre a && !a.debout()) {
                continue;
            }
            Vec3 p = r.getBoundingBox().inflate(0.15).clip(oeil, bout).orElse(null);
            if (p != null && p.distanceToSqr(oeil) < pres) {
                pres = p.distanceToSqr(oeil);
                trouve = r instanceof Gisement ? 2 : 1;
            }
        }
        if (trouve == 0) {
            BlockHitResult b = e.level().clip(new ClipContext(oeil, bout, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, e));
            if (b.getType() == HitResult.Type.BLOCK && Troncs.coupable(e.level().getBlockState(b.getBlockPos()))
                    || BoisVu.tronc(e.level(), oeil, e.getLookAngle(), Math.min(Troncs.PORTEE, b.getLocation().distanceTo(oeil))) != null) {
                trouve = 1;
            }
        }
        return trouve;
    }

    /**
     * Le bloc de tronc d'un vrai arbre de la carte que vise le joueur, à portée d'outil ; null sinon. Un tronc fin n'est pas solide partout :
     * le bois que l'on voit compte aussi ({@link BoisVu}).
     */
    private static BlockPos tronc(Minecraft mc) {
        LocalPlayer j = mc.player;
        if (j == null || mc.level == null || !(mc.hitResult instanceof BlockHitResult b)) {
            return null;
        }
        Vec3 oeil = j.getEyePosition();
        double loin = b.getLocation().distanceTo(oeil);
        if (b.getType() == HitResult.Type.BLOCK && loin <= Troncs.PORTEE && Troncs.coupable(mc.level.getBlockState(b.getBlockPos()))) {
            return b.getBlockPos();
        }
        return BoisVu.tronc(mc.level, oeil, j.getLookAngle(), Math.min(loin, Troncs.PORTEE));
    }

    // ------------------------------------------------------------------------------------------------ ticks et touches

    private static void tick(TickEvent.ClientTickEvent e) {
        Minecraft mc = Minecraft.getInstance();
        if (e.phase == TickEvent.Phase.START) {
            debutTick(mc);
            return;
        }
        horloge++;
        LocalPlayer joueur = mc.player;
        if (joueur == null) {
            caseVue = -1;
            objetVu = null;
            return;
        }
        if (!suivre(joueur)) {
            return;
        }
        if (geste != null && (!joueur.isAlive() || ATerre.oui(joueur))) {
            // mort ou mis à terre en plein geste : rien ne part, l'outil redescend au repos
            impactFait = true;
            clic = LOIN;
            reposer();
        }
        if (!impactFait && horloge - debut >= (long) Geste.IMPACT) {
            impactFait = true;
            if (impact(mc, joueur) && geste == coup[1]) {
                geste = coup[0]; // même chemin jusqu'ici : l'outil s'arrête dans le bois ou sur la pierre
            }
        }
        boolean fini = geste != null && horloge - gesteDebut >= (long) Math.ceil(geste.duree * 20.0F);
        if (fini) {
            geste = null;
        }
        boolean court = joueur.isSprinting();
        if (court && geste != null && impactFait && horloge - sortieDebut > SORTIE && horloge - debut > (long) Geste.FIN) {
            reposer(); // inspection coupée par la course
        }
        PremierePersonne.ALLURE.avancer(court && geste == null, joueur.isCrouching(), joueur.onGround() ? 0.0F : (float) joueur.getDeltaMovement().y);
    }

    /** Début du tick, avant les touches de Minecraft : clics de la touche Attaquer, clic maintenu, inspection. */
    private static void debutTick(Minecraft mc) {
        LocalPlayer joueur = mc.player;
        if (joueur == null || mc.level == null || mc.gameMode == null
                || !(joueur.getMainHandItem().getItem() instanceof OutilRecolte outil)) {
            inspecterTenue = true;
            return;
        }
        int clics = 0;
        while (mc.options.keyAttack.consumeClick()) {
            clics++;
        }
        boolean appui = appuiInspecter(mc);
        if (mc.screen != null || mc.getOverlay() != null || joueur.isSpectator() || !joueur.isAlive() || joueur.isUsingItem()
                || joueur.isHandsBusy()) {
            return; // comme Minecraft : clics perdus
        }
        // le geste lancé à ce tick a 0 tick juste après lui
        long maintenant = horloge + 1L;
        if (clics > 0) {
            clic = maintenant;
        }
        if (appui && geste == null && !joueur.isSprinting()) {
            commencer(GestesOutils.jeu(outil.id()).inspection, maintenant, FONDU_INSPECTION);
        }
        if (maintenant < pretA || System.currentTimeMillis() < pretMs || maintenant - sortieDebut < (long) SORTIE) {
            return;
        }
        boolean demande = maintenant - clic <= CLIC_GARDE;
        if (!demande && mc.options.keyAttack.isDown() && mc.mouseHandler.isMouseGrabbed()) {
            demande = viseRessource(mc, outil);
        }
        if (demande) {
            lancer(mc, joueur, outil, maintenant);
        }
    }

    /** Vrai au tick où la touche « Inspecter » de TaCZ vient d'être enfoncée (clavier ou souris, comme elle est réglée). */
    private static boolean appuiInspecter(Minecraft mc) {
        if (!inspecterCherchee) {
            inspecterCherchee = true;
            for (KeyMapping k : mc.options.keyMappings) {
                if (TOUCHE_INSPECTER.equals(k.getName())) {
                    inspecter = k;
                    break;
                }
            }
        }
        boolean tenue = inspecter != null && inspecter.isDown(), appui = tenue && !inspecterTenue;
        inspecterTenue = tenue;
        return appui;
    }

    /** Vise un gisement ou un arbre debout que cet outil récolte (le clic maintenu ne frappe rien d'autre). */
    private static boolean viseRessource(Minecraft mc, OutilRecolte outil) {
        return mc.hitResult instanceof EntityHitResult h ? recolte(h.getEntity(), outil) : outil.coupeLesArbres() && tronc(mc) != null;
    }

    private static boolean recolte(Entity cible, OutilRecolte outil) {
        return cible instanceof Gisement && outil.casseLesGisements()
                || cible instanceof Arbre a && a.debout() && outil.coupeLesArbres();
    }

    private static void commencer(Geste g, long quand, float fondu) {
        quitter();
        geste = g;
        gesteDebut = quand;
        PremierePersonne.ATTITUDE.lancer(fondu);
    }

    /** Le geste en cours s'arrête là : ce qu'il faisait à la vue s'éteint en douceur au lieu de sauter. */
    private static void quitter() {
        if (geste == null) {
            return;
        }
        float[] l = new float[Geste.N];
        geste.lire(ageGeste(0.0F), l);
        resteT = l[Geste.VUE_T];
        resteL = l[Geste.VUE_L];
        resteR = l[Geste.VUE_R];
        resteDebut = horloge;
        geste = null;
    }

    /** Fin du geste avant l'heure : l'outil revient en douceur au repos. */
    private static void reposer() {
        quitter();
        PremierePersonne.ATTITUDE.lacher(FONDU_RETOUR);
    }

    private static void lancer(Minecraft mc, LocalPlayer joueur, OutilRecolte outil, long maintenant) {
        clic = LOIN;
        // les mods qui refusent un clic (joueur à terre, emote, cinématique...) le refusent ici aussi
        InputEvent.InteractionKeyMappingTriggered ev;
        posteIci = true;
        try {
            ev = ForgeHooksClient.onClickInput(0, mc.options.keyAttack, InteractionHand.MAIN_HAND);
        } finally {
            posteIci = false;
        }
        if (ev.isCanceled()) {
            return;
        }
        boolean gisement = mc.hitResult instanceof EntityHitResult h && h.getEntity() instanceof Gisement;
        boolean cotePic = outil.legendaire() && gisement;
        rang = maintenant - debut > SUITE || cotePic != pic ? 0 : rang + 1;
        pic = cotePic;
        debut = maintenant;
        impactFait = false;
        pretA = maintenant + CADENCE;
        pretMs = System.currentTimeMillis() + CADENCE_MS;
        Geste[][] suite = GestesOutils.jeu(outil.id()).coups(pic);
        coup = suite[rang % suite.length];
        commencer(coup[1], maintenant, FONDU_COUP);
        CoupVu c = COUPS.get(joueur);
        if (c == null) {
            COUPS.put(joueur, c = new CoupVu());
        }
        c.debut = maintenant;
        c.rang = rang;
        c.cible = gisement ? 2 : viseRessource(mc, outil) ? 1 : 0;
        // geste de la main gauche : les autres jeux y voient le début du coup (VueDesAutres)
        joueur.swing(InteractionHand.OFF_HAND);
    }

    /**
     * Impact du geste : l'attaque normale de Minecraft sur ce que vise le joueur, ou rien (coup dans le vide). Rend vrai si
     * l'outil s'arrête (arbre ou gisement qu'il sait récolter).
     */
    private static boolean impact(Minecraft mc, LocalPlayer joueur) {
        if (mc.gameMode == null || joueur.isSpectator() || !joueur.isAlive()
                || !(joueur.getMainHandItem().getItem() instanceof OutilRecolte outil)) {
            return false;
        }
        if (!(mc.hitResult instanceof EntityHitResult h)) {
            BlockPos t = tronc(mc);
            if (t == null) {
                return false;
            }
            if (!outil.coupeLesArbres()) {
                sansHache(t);   // la pioche sur un tronc
                return false;
            }
            ReseauRecolte.CANAL.sendToServer(new ReseauRecolte.Coup(t));
            return true;
        }
        Entity cible = h.getEntity();
        if (cible == joueur || !cible.isAlive() || !cible.isAttackable()) {
            return false;
        }
        mc.gameMode.attack(joueur, cible);
        boolean ressource = recolte(cible, outil);
        if (ressource && cible instanceof Gisement) {
            etincelles(mc, h.getLocation(), joueur);
        } else if (!ressource) {
            secousseDebut = horloge;
        }
        return ressource;
    }

    /** Quelques étincelles brèves de l'acier sur la pierre, minuscules, tout de suite (les éclats de matière viennent du serveur). */
    private static void etincelles(Minecraft mc, Vec3 p, LocalPlayer joueur) {
        RandomSource r = joueur.getRandom();
        Vec3 v = joueur.getLookAngle();
        for (int i = 0; i < 8; i++) {
            Particle q = mc.particleEngine.createParticle(ParticleTypes.ELECTRIC_SPARK, p.x - v.x * 0.05, p.y - v.y * 0.05, p.z - v.z * 0.05,
                    (r.nextGaussian() * 0.5 - v.x) * 0.55, 0.35 + r.nextDouble() * 0.7, (r.nextGaussian() * 0.5 - v.z) * 0.55);
            if (q != null) {
                q.setColor(1.0F, 0.72F + r.nextFloat() * 0.2F, 0.35F + r.nextFloat() * 0.25F);
                q.setLifetime(3 + r.nextInt(4));
                q.scale(0.09F + r.nextFloat() * 0.05F); // à la taille de Minecraft : des croix de 30 cm
            }
        }
    }

    /** Outil tout juste pris en main (autre case ou autre outil) : il sort. Rend vrai si un outil est tenu. */
    private static boolean suivre(LocalPlayer joueur) {
        ItemStack s = joueur.getMainHandItem();
        boolean outil = s.getItem() instanceof OutilRecolte;
        int c = joueur.getInventory().selected;
        if (outil && (c != caseVue || s.getItem() != objetVu)) {
            quitter(); // coup en cours avec l'outil d'avant : il ne part pas
            sortieDebut = horloge;
            impactFait = true;
            geste = GestesOutils.jeu(((OutilRecolte) s.getItem()).id()).sortie;
            gesteDebut = horloge;
            PremierePersonne.ATTITUDE.oublier();
            PremierePersonne.ALLURE.arreter();
        } else if (!outil && objetVu != null) {
            quitter();
            impactFait = true;
            PremierePersonne.ATTITUDE.lancer(FONDU_RANGE); // l'outil descend depuis sa place du moment (PremierePersonne.rangement)
        }
        caseVue = outil ? c : -1;
        objetVu = outil ? s.getItem() : null;
        return outil;
    }

    /**
     * Outil en main : Minecraft ne frappe ni ne casse rien de lui-même (bloc tenu au clic maintenu, clic venu d'ailleurs) ;
     * seuls nos coups partent, à l'impact.
     */
    private static void touche(InputEvent.InteractionKeyMappingTriggered e) {
        if (posteIci || !e.isAttack()) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer joueur = mc.player;
        if (joueur != null && joueur.getMainHandItem().getItem() instanceof OutilRecolte) {
            e.setCanceled(true);
            e.setSwingHand(false);
        } else if (joueur != null && joueur.getMainHandItem().isEmpty() && !joueur.isSpectator()) {
            BlockPos t = tronc(mc);
            if (t != null) {
                sansHache(t);   // à mains nues sur un tronc, comme sur un arbre à abattre d'avant
            }
        }
    }

    /**
     * Un tronc frappé sans hache : le serveur répond « il faut une hache », sauf devant un arbre qui ne se coupe pas (spawn, figuier géant),
     * ce que lui seul sait. Une fois toutes les 2 s au plus.
     */
    private static void sansHache(BlockPos tronc) {
        long t = System.currentTimeMillis();
        if (t - refusMs > 2000L) {
            refusMs = t;
            ReseauRecolte.CANAL.sendToServer(new ReseauRecolte.Coup(tronc));
        }
    }

    /** La vue suit le geste : on s'arme, choc dans le bois ou sur la pierre (première personne). */
    private static void vue(ViewportEvent.ComputeCameraAngles e) {
        float partiel = (float) e.getPartialTick();
        float s = age(secousseDebut, partiel), q = age(resteDebut, partiel);
        boolean secousse = s >= 0.0F && s < SECOUSSE, reste = q >= 0.0F && q < RESTE;
        if (geste == null && !secousse && !reste) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (!mc.options.getCameraType().isFirstPerson()) {
            return;
        }
        float t = 0.0F, l = 0.0F, r = 0.0F;
        if (geste != null) {
            geste.lire(ageGeste(partiel), VUE);
            t = VUE[Geste.VUE_T];
            l = VUE[Geste.VUE_L];
            r = VUE[Geste.VUE_R];
        }
        if (reste) {
            float k = 1.0F - q / RESTE;
            k *= k * (3.0F - 2.0F * k);
            t += resteT * k;
            l += resteL * k;
            r += resteR * k;
        }
        if (secousse) {
            float a = 1.0F - s / SECOUSSE;
            t += SECOUSSE_TANGAGE * a * a * Mth.sin(s * 2.6F + 0.4F);
            r += SECOUSSE_ROULIS * a * a * Mth.sin(s * 3.3F + 1.1F);
        }
        float force = mc.options.screenEffectScale().get().floatValue();
        float cote = mc.player != null && mc.player.getMainArm() == HumanoidArm.LEFT ? -force : force;
        e.setPitch(e.getPitch() + t * force);
        e.setYaw(e.getYaw() + l * cote);
        e.setRoll(e.getRoll() + r * cote);
    }

    /** Ticks depuis ce moment, -1 s'il n'a pas eu lieu. */
    private static float age(long debut, float partiel) {
        return debut == LOIN ? -1.0F : (float) (horloge - debut) + partiel;
    }
}
