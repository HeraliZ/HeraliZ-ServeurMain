package fr.heraliz.evenements.client;

import fr.heraliz.carte.client.MarquesEvenement;
import fr.heraliz.evenements.Entites;
import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.evenements.convoi.EtatConvoi;
import fr.heraliz.evenements.convoi.EtatsConvoi;
import fr.heraliz.evenements.convoi.SupportVehicule;
import fr.heraliz.evenements.convoi.Trajets;
import fr.heraliz.evenements.pont.Partie;
import fr.heraliz.evenements.reseau.Reseau;
import fr.heraliz.evenements.soldats.Heure;
import fr.heraliz.evenements.soldats.SupportsMobiles;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.FogRenderer;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.renderer.entity.NoopRenderer;
import net.minecraft.util.Mth;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.client.event.RegisterShadersEvent;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.IEventBus;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** Partie joueur des événements (26/12) : soldats, véhicules du convoi, bruits, repères sur la carte M. Hors événement : un test par tick et par image. */
public final class PartieClient implements Partie {
    @Override
    public void init(IEventBus busMod) {
        busMod.addListener((EntityRenderersEvent.RegisterRenderers e) -> {
            e.registerEntityRenderer(Entites.SOLDAT.get(), RenduSoldat::new);
            e.registerEntityRenderer(Entites.SOLDAT_MORT.get(), RenduSoldatMort::new);
            e.registerEntityRenderer(Entites.VEHICULE.get(), NoopRenderer::new);
        });
        busMod.addListener(PartieClient::shaders);
        Reseau.RECEPTION.brancher(PartieClient::recevoir);
        MinecraftForge.EVENT_BUS.addListener(PartieClient::tick);
        MinecraftForge.EVENT_BUS.addListener(PartieClient::rendu);
        MinecraftForge.EVENT_BUS.addListener(ConvoiAmbiance::tir);
        MinecraftForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingOut e) -> oublier());
        MarquesEvenement.source(PartieClient::marques);
    }

    private static void shaders(RegisterShadersEvent e) {
        ConvoiRendu.vider();                                                   // nouvelles ressources : tout se relit à la prochaine vue
        try {
            e.registerShader(new ShaderInstance(e.getResourceProvider(), Tampons.de("vehicule"), Tampons.FORMAT), s -> Tampons.shader = s);
            e.registerShader(new ShaderInstance(e.getResourceProvider(), Tampons.de("vehicule_opaque"), Tampons.FORMAT), s -> Tampons.opaque = s);
        } catch (Exception ex) {
            HeralizEvenements.LOG.error("[evenements] programme de dessin illisible : ni vehicules ni soldats", ex);
            Tampons.shader = Tampons.opaque = null;
        }
    }

    /** Événements immobiles en cours (plateforme) : leur repère sur la carte M. */
    private static final Map<String, Reseau.Repere> REPERES = new HashMap<>();

    private static void oublier() {
        REPERES.clear();
        A_FAIRE.clear();
        EtatsConvoi.vider(true);
        SupportsMobiles.vider(true);
        ConvoiAmbiance.vider();
        Heure.oublier();
        enPanne = false;
    }

    private static void recevoir(Object m) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;
        if (m instanceof Reseau.Convoi c) {
            EtatConvoi avant = EtatsConvoi.de(true, c.id());
            if (avant != null) for (int i = 0; i < avant.membres.length; i++) SupportsMobiles.retirer(true, SupportVehicule.id(c.id(), i));
            if (c.etat() == null) {
                EtatsConvoi.retirer(true, c.id());
                return;
            }
            if (EtatsConvoi.tous(true).isEmpty()) Heure.avancer(mc.level.getGameTime());
            if (avant == null) preparer(mc, c.etat());
            EtatsConvoi.poser(true, c.etat());
            for (int i = 0; i < c.etat().membres.length; i++) SupportsMobiles.inscrire(true, new SupportVehicule(c.etat(), i));
        } else if (m instanceof Reseau.Effet e) {
            ConvoiAmbiance.effet(mc.level, e);
        } else if (m instanceof Reseau.Repere r) {
            if (r.etat() == Reseau.Repere.PARTI) REPERES.remove(r.id());
            else REPERES.put(r.id(), r);
        }
    }

    /** Un convoi vient d'entrer sur l'île, encore loin : images lues en arrière-plan, puis un modèle par tick. Sinon l'image sautait à sa première apparition. */
    private static final ArrayDeque<Runnable> A_FAIRE = new ArrayDeque<>();

    private static void preparer(Minecraft mc, EtatConvoi e) {
        Set<String> noms = new HashSet<>();
        for (EtatConvoi.Membre m : e.membres) if (noms.add(m.type.nom)) {
            mc.getTextureManager().preload(Tampons.de("textures/vehicules/" + m.type.nom + ".png"), Util.backgroundExecutor());
            A_FAIRE.add(() -> ModeleVehicule.de(m.type.nom));
        }
        for (int i = 0; i < ModeleSoldat.TENUES.length; i++) {
            int tenue = i;
            mc.getTextureManager().preload(Tampons.de("textures/entity/soldat/" + ModeleSoldat.TENUES[i] + ".png"), Util.backgroundExecutor());
            A_FAIRE.add(() -> ModeleSoldat.de(tenue));
        }
    }

    private static boolean carte(Minecraft mc) {
        return mc.level != null && mc.level.dimension() == Level.OVERWORLD;
    }

    private static void tick(TickEvent.ClientTickEvent e) {
        if (EtatsConvoi.tous(true).isEmpty() && SupportsMobiles.aucun(true)) return;
        Minecraft mc = Minecraft.getInstance();
        if (!carte(mc) || mc.isPaused()) return;
        Runnable r = A_FAIRE.poll();
        if (r != null) r.run();
        if (e.phase == TickEvent.Phase.START) Heure.avancer(mc.level.getGameTime());
        else ConvoiAmbiance.tick(mc, mc.level);
    }

    private static boolean enPanne;

    /** Minecraft ne règle la brume du terrain qu'après le ciel, juste avant le terrain : à ce moment, elle est encore celle du ciel. */
    private static void brumeDuTerrain(RenderLevelStageEvent e) {
        Minecraft mc = Minecraft.getInstance();
        Vec3 c = e.getCamera().getPosition();
        boolean epaisse = mc.level.effects().isFoggyAt(Mth.floor(c.x), Mth.floor(c.y)) || mc.gui.getBossOverlay().shouldCreateWorldFog();
        FogRenderer.setupFog(e.getCamera(), FogRenderer.FogMode.FOG_TERRAIN, Math.max(mc.gameRenderer.getRenderDistance(), 32f), epaisse, e.getPartialTick());
    }

    private static void rendu(RenderLevelStageEvent e) {
        if (enPanne || EtatsConvoi.tous(true).isEmpty()) return;
        RenderLevelStageEvent.Stage s = e.getStage();
        boolean vitres = s == RenderLevelStageEvent.Stage.AFTER_TRANSLUCENT_BLOCKS;
        boolean avant = ConvoiRendu.avantTerrain;
        if (!vitres && s != (avant ? RenderLevelStageEvent.Stage.AFTER_SKY : RenderLevelStageEvent.Stage.AFTER_ENTITIES) || !carte(Minecraft.getInstance())) return;
        try {
            Vec3 cam = e.getCamera().getPosition();
            ConvoiRendu.dessiner(e.getPoseStack(), e.getProjectionMatrix(), cam, e.getFrustum(), e.getPartialTick(), vitres, !vitres && avant ? () -> brumeDuTerrain(e) : null);
        } catch (RuntimeException ex) {
            HeralizEvenements.LOG.error("[evenements] dessin du convoi en panne : arrete jusqu'a la prochaine connexion", ex);
            enPanne = true;
        }
    }

    private static final Trajets.Place P = new Trajets.Place();
    private static final double[] T = new double[3];

    /** Repères de la carte M : appelé seulement quand elle est ouverte. À une centaine de blocs près, jamais le point exact (règle des événements). */
    private static List<MarquesEvenement.Marque> marques() {
        Minecraft mc = Minecraft.getInstance();
        if (EtatsConvoi.tous(true).isEmpty() && REPERES.isEmpty() || !carte(mc)) return List.of();
        List<MarquesEvenement.Marque> l = new ArrayList<>();
        for (Reseau.Repere r : REPERES.values()) {
            boolean combat = r.etat() == Reseau.Repere.COMBAT;
            l.add(new MarquesEvenement.Marque(r.x(), r.z(), MarquesEvenement.Signe.PLATEFORME, combat ? 0xFFE0483A : 0xFFE0B04A, combat, "heraliz_evenements.carte.plateforme",
                    combat ? "heraliz_evenements.carte.plateforme.combat" : "heraliz_evenements.carte.plateforme.aide"));
        }
        for (EtatConvoi c : EtatsConvoi.tous(true)) {
            c.placer(0, Heure.de(mc.level), P, T);
            double x = Math.floor(P.x / 96) * 96 + 48, z = Math.floor(P.z / 96) * 96 + 48;
            l.add(new MarquesEvenement.Marque(x, z, MarquesEvenement.Signe.CONVOI, c.alerte ? 0xFFE0483A : 0xFFE0B04A, c.alerte, "heraliz_evenements.carte.convoi",
                    c.alerte ? "heraliz_evenements.carte.convoi.attaque" : "heraliz_evenements.carte.convoi.aide"));
        }
        return l;
    }
}
