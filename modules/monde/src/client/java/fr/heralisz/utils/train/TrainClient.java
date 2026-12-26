package fr.heralisz.utils.train;

import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import fr.heralisz.utils.HeraliszUtils;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.RegisterShadersEvent;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Le train côté client : état annoncé par le serveur (actif, décalage de l'horaire), temps de l'horaire (temps du
 * monde + fraction de l'image), et rendu à deux étapes de l'image : la rame opaque puis la voie avant le terrain (ce qu'elles
 * cachent n'est pas peint), les vitres après les blocs translucides.
 */
@OnlyIn(Dist.CLIENT)
public final class TrainClient {
    static boolean actif;
    static long decalage;
    static ShaderInstance shTrain, shEpave;
    /** Temps de l'horaire (secondes) au début du tick client en cours et au tick précédent : les voyageurs sont placés à
     *  tTick, et la rame est dessinée entre les deux (temps), exactement là où le moteur interpole leur position. */
    static double tTick, tPrec;
    /** Horloge du train chez le joueur, en ticks (temps du monde + décalage de l'horaire). Le temps du monde du client
     *  avance d'un tick par tick du jeu et le serveur le recale d'un coup chaque seconde (ClientboundSetTimePacket) : dès
     *  que le serveur tient moins de 20 ticks par seconde, ou que le réseau hésite, le train (et tous ses voyageurs)
     *  reculait de 0,75 à 2 blocs chaque seconde (« micro retour en arrière »). Cette horloge ne recule jamais : elle suit
     *  le temps du monde en accélérant ou ralentissant doucement (au plus de 25 % à 75 %, en pratique quelques pour cent,
     *  invisible), et ne se recale d'un coup qu'après un écart de plus de 3 secondes (serveur gelé, décalage changé). */
    private static double horloge = Double.NaN, debit = 1.0;
    private static final double RECALAGE = 60.0, GAIN = 0.03, GAIN_DEBIT = 0.001;
    /** Vitres cassées par des balles (clés Blindage.cle), reçues du serveur ; voitures qui en ont. */
    static java.util.Set<Integer> vitresCassees = java.util.Set.of();
    private static java.util.Set<Integer> voituresVitres = java.util.Set.of();

    private TrainClient() {}

    /** Paquets du canal heralisz_utils:train reçus du serveur (branché par client.PartieClient). */
    public static void recevoir(Object m) {
        if (m instanceof Train.Annonce a) {
            if (!a.reseau().equals(Reseau.nom())) {                       // autre réseau : voie et rame à recalculer
                Reseau.choisir(a.reseau());
                Minecraft.getInstance().execute(() -> {
                    VoieRendu.vider();
                    RameRendu.vider();
                });
            }
            annonce(a.actif(), a.decalage());
        } else if (m instanceof Train.Recadrer r) {
            recadrage(r.vehicule(), r.lx(), r.lz());
        } else if (m instanceof Train.Voie v) {
            VoieRendu.retouches(v.reseau(), v.retouches());
        } else if (m instanceof Train.BagagesOuverts b) {
            BagagesClient.recevoir(b);
        } else if (m instanceof Train.Vitres v) {
            java.util.Set<Integer> s = new java.util.HashSet<>(), voit = new java.util.HashSet<>();
            for (int k : v.cassees()) {
                s.add(k);
                voit.add(Blindage.vehiculeDe(k));
            }
            vitresCassees = s;
            voituresVitres = voit;
        }
    }

    /** Cette voiture a-t-elle une vitre cassée ? */
    static boolean vitresCassees(int veh) {
        return voituresVitres.contains(veh);
    }

    static void annonce(boolean a, long d) {
        actif = a;
        decalage = d;
        horloge = Double.NaN;                                       // nouvel horaire : recalée au prochain tick
        HeraliszUtils.LOG.info("Train : {} (décalage {} s)", a ? "en service" : "absent", d / 20);
    }

    /** Le train ne roule que sur la carte (overworld, seul monde où le serveur le fait avancer) : ni voie ni rame ni sons
     *  dans le monde du spawn, celui des bases (CRac) ou les arènes, où la voie se dessinait aux mêmes coordonnées. */
    public static boolean actif() {
        Minecraft mc = Minecraft.getInstance();
        return actif && Horaire.get() != null && mc.level != null && mc.level.dimension() == net.minecraft.world.level.Level.OVERWORLD;
    }

    /** Secondes de l'horaire pour l'image en cours. */
    public static double temps(float partial) {
        return tPrec + (tTick - tPrec) * partial;
    }

    /** Avance l'horloge du train d'un tick du jeu (début du tick client). */
    static void avancerHorloge(Minecraft mc) {
        double cible = mc.level.getGameTime() + decalage;
        tPrec = tTick;
        if (mc.isPaused()) return;                                  // solo en pause : le monde ne tourne plus
        double ecart = cible - horloge;
        if (Double.isNaN(horloge) || Math.abs(ecart) > RECALAGE) {
            horloge = cible;
            debit = 1.0;
            tTick = tPrec = horloge / 20.0;
            return;
        }
        debit = Math.max(0.5, Math.min(1.5, debit + GAIN_DEBIT * ecart));
        horloge += Math.max(0.25, Math.min(1.75, debit + GAIN * ecart));
        tTick = horloge / 20.0;
    }

    static boolean estMoi(net.minecraft.world.entity.Entity e) {
        return e == Minecraft.getInstance().player;
    }

    static void envoyer(int v, float x, float z, byte etat, float hauteur) {
        Train.CANAL.sendToServer(new Train.Marche(v, x, z, etat, hauteur));
    }

    /** Touche « Ramper » de TaCZ (s'allonger, se relever), pas avec un écran ouvert. */
    static boolean ramper() {
        Minecraft mc = Minecraft.getInstance();
        try {
            return mc.screen == null && com.tacz.guns.client.input.CrawlKey.CRAWL_KEY.isDown();
        } catch (Throwable t) {
            return false;
        }
    }

    /** TaCZ permet-il de ramper sur ce serveur (réglage EnableCrawl, envoyé par le serveur) ? */
    static boolean ramperPermis() {
        try {
            return Boolean.TRUE.equals(com.tacz.guns.config.sync.SyncConfig.ENABLE_CRAWL.get());
        } catch (Throwable t) {
            return true;
        }
    }

    /** Nom de la touche « Ramper » pour les messages. */
    static net.minecraft.network.chat.Component toucheRamper() {
        try {
            return com.tacz.guns.client.input.CrawlKey.CRAWL_KEY.getTranslatedKeyMessage();
        } catch (Throwable t) {
            return net.minecraft.network.chat.Component.literal("?");
        }
    }

    /** Rappel des touches dans la barre d'action : à bord (devant une banquette, Maj : s'asseoir ; Ramper : s'allonger ;
     *  on descend par une porte ouverte en gare), assis, ou allongé. */
    static void aide(boolean assis) {
        aide(assis, false);
    }

    static void aide(boolean assis, boolean allonge) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) return;
        var saut = mc.options.keyJump.getTranslatedKeyMessage();
        var maj = mc.options.keyShift.getTranslatedKeyMessage();
        net.minecraft.network.chat.Component msg;
        if (allonge) msg = net.minecraft.network.chat.Component.translatable("msg.heralisz_utils.train.allonge", toucheRamper(), saut);
        else if (assis) msg = net.minecraft.network.chat.Component.translatable("msg.heralisz_utils.train.assis", saut);
        else msg = net.minecraft.network.chat.Component.translatable("msg.heralisz_utils.train.a_bord", maj, toucheRamper());
        mc.gui.setOverlayMessage(msg, false);
    }

    /** Touches : saut (se lever ; debout : sauter), accroupi (s'asseoir). */
    static boolean saut() {
        Minecraft mc = Minecraft.getInstance();
        return mc.screen == null && mc.options.keyJump.isDown();
    }

    static boolean accroupi() {
        Minecraft mc = Minecraft.getInstance();
        return mc.screen == null && mc.options.keyShift.isDown();
    }

    static void recadrage(int veh, float x, float z) {
        for (Voyageur v : Voyageurs.CLIENT) {
            if (estMoi(v.getFirstPassenger())) {
                v.pv = veh;
                v.px = x;
                v.pz = z;
                v.vx = 0f;
                v.vz = 0f;
            }
        }
    }

    /** Bus MOD : shader de la rame. */
    @Mod.EventBusSubscriber(modid = HeraliszUtils.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
    public static final class Shaders {
        private Shaders() {}

        @SubscribeEvent
        public static void rendus(net.minecraftforge.client.event.EntityRenderersEvent.RegisterRenderers e) {
            e.registerEntityRenderer(Train.VOYAGEUR.get(), net.minecraft.client.renderer.entity.NoopRenderer::new);
            e.registerBlockEntityRenderer(Train.TABLEAU_BE.get(), TableauRenderer::new);
        }

        @SubscribeEvent
        public static void shaders(RegisterShadersEvent e) {
            PlateauRendu.vider();                                     // les images ont pu changer
            try {
                e.registerShader(new ShaderInstance(e.getResourceProvider(), new ResourceLocation(HeraliszUtils.MODID, "train"),
                        DefaultVertexFormat.POSITION_TEX_COLOR_NORMAL), s -> shTrain = s);
                e.registerShader(new ShaderInstance(e.getResourceProvider(), new ResourceLocation(HeraliszUtils.MODID, "epave"),
                        DefaultVertexFormat.POSITION_TEX_COLOR_NORMAL), s -> shEpave = s);
            } catch (Exception ex) {
                HeraliszUtils.LOG.error("Shader du train illisible : pas de rendu du train", ex);
                shTrain = shEpave = null;
            }
        }
    }

    /** Bus FORGE : rendu, déconnexion. */
    @Mod.EventBusSubscriber(modid = HeraliszUtils.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
    public static final class Evenements {
        private Evenements() {}

        @SubscribeEvent
        public static void rendu(RenderLevelStageEvent e) {
            RenderLevelStageEvent.Stage st = e.getStage();
            Vec3 cam = e.getCamera().getPosition();
            // plateau de la cinématique et épave du refuge : même sans train en service sur ce monde
            if (shTrain != null && (st == RenderLevelStageEvent.Stage.AFTER_ENTITIES || st == RenderLevelStageEvent.Stage.AFTER_TRANSLUCENT_BLOCKS)) {
                boolean vitres = st == RenderLevelStageEvent.Stage.AFTER_TRANSLUCENT_BLOCKS;
                long d0 = System.nanoTime();
                try {
                    if (vitres) {                                      // sang et lambeaux collés dehors sur les vitres
                        fr.heralisz.utils.cine.CineActeurs.decors(e.getPoseStack(), e.getProjectionMatrix(), cam, e.getPartialTick());
                    }
                    PlateauRendu.dessiner(e.getPoseStack().last().pose(), e.getProjectionMatrix(), cam, e.getPartialTick(), vitres);
                    if (!vitres) {                                     // les morts et le corps du joueur
                        fr.heralisz.utils.cine.CineActeurs.opaque(e.getPoseStack(), e.getProjectionMatrix(), cam, e.getPartialTick());
                    }
                    PlateauRendu.dessinerEpave(e.getPoseStack().last().pose(), e.getProjectionMatrix(), cam, e.getPartialTick(), vitres);
                    fr.heralisz.utils.cine.Cinematique.rendus(System.nanoTime() - d0);
                } catch (Exception ex) {
                    HeraliszUtils.LOG.error("Plateau de la cinématique en panne", ex);
                    PlateauRendu.visible = false;
                }
            }
            if (!actif()) return;
            try {
                if (st == RenderLevelStageEvent.Stage.AFTER_CUTOUT_BLOCKS) {
                    if (!RameRendu.avantTerrain) VoieRendu.dessiner(e.getPoseStack(), e.getProjectionMatrix(), cam, e.getFrustum(), null, 0f);
                } else if (st == RenderLevelStageEvent.Stage.AFTER_ENTITIES) {
                    if (!RameRendu.avantTerrain) RameRendu.opaque(e.getPoseStack(), e.getProjectionMatrix(), e.getCamera(), e.getPartialTick(), false);
                    BagagesClient.dessiner(e.getPoseStack(), cam, e.getFrustum(), e.getPartialTick());
                } else if (st == RenderLevelStageEvent.Stage.AFTER_TRANSLUCENT_BLOCKS) {
                    RameRendu.vitres(e.getProjectionMatrix(), e.getPartialTick());
                }
            } catch (Exception ex) {
                HeraliszUtils.LOG.error("Rendu du train en panne : désactivé jusqu'à la prochaine connexion", ex);
                actif = false;
            }
        }

        /** Rame opaque puis voie, avant le terrain ; après les autres écouteurs : la lumière rouge des alarmes est réglée au même moment. */
        @SubscribeEvent(priority = net.minecraftforge.eventbus.api.EventPriority.LOW)
        public static void rameAvantTerrain(RenderLevelStageEvent e) {
            if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_SKY) return;
            RameRendu.avancer();                                      // modèles et images lus en arrière-plan : une part à chaque image
            if (!RameRendu.avantTerrain || !actif()) return;
            try {
                RameRendu.opaque(e.getPoseStack(), e.getProjectionMatrix(), e.getCamera(), e.getPartialTick(), true);
                VoieRendu.dessiner(e.getPoseStack(), e.getProjectionMatrix(), e.getCamera().getPosition(), e.getFrustum(), e.getCamera(), e.getPartialTick());
            } catch (Exception ex) {
                HeraliszUtils.LOG.error("Rendu du train en panne : désactivé jusqu'à la prochaine connexion", ex);
                actif = false;
            }
        }

        /** Nom unique dans le paquet : le bus d'événements de Forge nomme ses adaptateurs d'après paquet + classe simple +
         *  méthode + événement ; un autre « Evenements.tick(ClientTickEvent) » du paquet (TrainSonsClient) prenait sa place
         *  et l'horaire du client restait figé à 0 (train immobile à l'écran). */
        @SubscribeEvent
        public static void horaire(net.minecraftforge.event.TickEvent.ClientTickEvent e) {
            Minecraft mc = Minecraft.getInstance();
            if (e.phase == net.minecraftforge.event.TickEvent.Phase.START) {
                if (mc.level != null) avancerHorloge(mc);
                else horloge = Double.NaN;
                if (actif()) RameRendu.prechauffer();
            }
        }

        @SubscribeEvent
        public static void deconnexion(ClientPlayerNetworkEvent.LoggingOut e) {
            actif = false;
            decalage = 0;
            horloge = Double.NaN;
            vitresCassees = java.util.Set.of();
            voituresVitres = java.util.Set.of();
            fr.heralisz.utils.cine.CineDecor.oublier();                // le décor de la cinématique de ce serveur
            Minecraft.getInstance().execute(() -> {
                VoieRendu.oublier();                                   // et les retouches de la voie de ce serveur
                RameRendu.vider();
                PlateauRendu.vider();
            });
        }
    }
}
