package fr.heraliz.airstrike.client.fx;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import fr.heraliz.airstrike.AirstrikeMod;
import fr.heraliz.airstrike.client.CloudFog;
import fr.heraliz.airstrike.client.gpu.Aeronef;
import fr.heraliz.airstrike.client.gpu.DemiEcran;
import fr.heraliz.airstrike.particle.SmokeBudget;
import fr.heraliz.airstrike.particle.SmokeParticleOptions;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL30;

/**
 * La {@link Nuee} dans le jeu : elle vit au rythme des ticks, connaît le sol et la lumière du monde, et se dessine en une seule commande après
 * les particules de Minecraft (programme {@code airstrike:nuee}). Sans particule : une comparaison par tick et par image.
 */
public final class NueeRendu {
    public static final Nuee NUEE = new Nuee();
    private static final ResourceLocation IMAGE = new ResourceLocation(AirstrikeMod.MODID, "textures/effets/nuee.png");
    /** Lumière d'un décor fermé (cinématique jouée en plein ciel) : bloc * 16 + ciel, la même partout et sans soleil ; −1 : celle du monde. */
    public static int scene = -1;
    private static ShaderInstance programme;
    private static boolean lissee;
    private static BufferBuilder tampon;
    private static VertexBuffer envoi, plaques;
    private static final BlockPos.MutableBlockPos P = new BlockPos.MutableBlockPos();
    private static final Vector3f V = new Vector3f();

    /** Feu le plus proche de la caméra : sa lueur éclaire la fumée autour. Place, rayon, force ; baisse seule s'il n'est plus entretenu. */
    private static double fx, fy, fz;
    private static float fRayon = 5f, fForce, fDistance = 1e9f;

    private NueeRendu() {
    }

    public static void programme(ShaderInstance s) {
        programme = s;
        lissee = false;
    }

    /** Programme illisible, pack de shaders en service, ou {@code /appareils anciennes oui} : les anciennes particules reprennent. */
    public static boolean pret() {
        return programme != null && Aeronef.sansPack() && !Reglage.anciennes();
    }

    private static final Nuee.Decor DECOR = new Nuee.Decor() {
        @Override
        public float sol(double x, double y, double z) {
            ClientLevel l = Minecraft.getInstance().level;
            return l == null ? (float) y - 100f : NueeRendu.sol(l, x, z);
        }

        @Override
        public int lumiere(double x, double y, double z) {
            if (scene >= 0) return scene;
            ClientLevel l = Minecraft.getInstance().level;
            if (l == null) return 15;
            P.set(x, y, z);
            return l.getBrightness(LightLayer.BLOCK, P) << 4 | l.getBrightness(LightLayer.SKY, P);
        }
    };

    public static float sol(ClientLevel l, double x, double z) {
        int bx = Mth.floor(x), bz = Mth.floor(z);
        return (float) fr.heraliz.noyau.api.Sols.dessus(l, bx, l.getHeight(Heightmap.Types.MOTION_BLOCKING, bx, bz), bz);
    }

    /** Couleur de la terre à cet endroit : celle du bloc touché, tirée vers le brun (l'herbe cache de la terre). */
    public static int terre(ClientLevel l, double x, double y, double z) {
        P.set(x, y - 0.4, z);
        MapColor c = l.getBlockState(P).getMapColor(l, P);
        if (c == MapColor.NONE) c = l.getBlockState(P.move(0, -1, 0)).getMapColor(l, P);
        int brun = 0x6E5A42, v = c == MapColor.NONE ? brun : c.col;
        float k = c == MapColor.GRASS || c == MapColor.PLANT || c == MapColor.NONE ? 0.9f : c == MapColor.SNOW ? 0.10f : c == MapColor.SAND ? 0.22f : 0.35f;
        int r = Math.round(Mth.lerp(k, v >> 16 & 255, brun >> 16 & 255)), g = Math.round(Mth.lerp(k, v >> 8 & 255, brun >> 8 & 255)), b = Math.round(Mth.lerp(k, v & 255, brun & 255));
        return r << 16 | g << 8 | b;
    }

    private static final float ECRAN_0 = 0.80f, ECRAN_1 = 2.05f;

    /** Bouffée demandée par l'ancien nom de particule ({@code airstrike:smoke}) : même taille, même durée, même opacité. */
    public static void bouffee(SmokeParticleOptions o, double x, double y, double z, double vx, double vy, double vz) {
        int vie = Math.max(4, (int) (o.lifetime() * (0.85f + NUEE.r() * 0.3f)));
        int i = NUEE.naitre(Nuee.BOUFFEE, Nuee.I_BOUFFEE + (int) (NUEE.r() * 8), Nuee.FUMEE, x, y, z, vx, vy, vz, vie, true);
        NUEE.taille(i, o.size() * 1.0f, o.size() * 2.6f, 2.6f / vie).vol(i, 0.96f, -o.rise() * 0.05f, 0.3f)
                .couleur(i, Math.round(o.r() * 255) << 16 | Math.round(o.g() * 255) << 8 | Math.round(o.b() * 255), o.alpha()).fondu(i, Math.max(1f, vie * 0.08f), 0.5f)
                .tourne(i, NUEE.r() * 6.28f, NUEE.g() * 0.006f);
        // bouffées de l'écran de fumée et du gaz (Nuages) : elles cachent des joueurs, rien ne les allège ; un peu plus petites, elles sont plus denses
        // que les anciennes : le nuage cache autant, au même endroit, sans déborder (contrôle : outils/aeronefs/Opacite.java)
        if (o.size() > 2.5f) NUEE.taille(i, o.size() * ECRAN_0, o.size() * ECRAN_1, 2.6f / vie).ecran(i);
    }

    /** Étincelle demandée par l'ancien nom ({@code airstrike:spark} : balles sur la carlingue, sur l'épave). */
    public static void etincelle(double x, double y, double z, double vx, double vy, double vz) {
        int i = NUEE.naitre(Nuee.TRAIT, Nuee.I_TRAIT, Nuee.LUEUR, x, y, z, vx, vy, vz, 10 + (int) (NUEE.r() * 14), false);
        NUEE.taille(i, 0.10f, 0.03f, 0.05f).longueur(i, 1.1f).vol(i, 0.965f, 0.032f, 0f).couleur(i, NUEE.r() < 0.4f ? 0xFFE6B4 : 0xFFAE58, 1f).fondu(i, 0.01f, 0.3f);
    }

    /** Un feu ou une explosion à cet endroit éclaire la fumée voisine. Le plus proche de la caméra l'emporte. */
    public static void foyer(double x, double y, double z, float rayon, float force) {
        Vec3 c = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition();
        float d = (float) c.distanceToSqr(x, y, z);
        if (d > fDistance * 1.05f && fForce > force * 0.3f) return;
        fx = x;
        fy = y;
        fz = z;
        fRayon = rayon;
        fForce = Math.max(fForce, force);
        fDistance = d;
    }

    public static void tick() {
        if (fForce > 0f) {
            fForce *= 0.90f;
            if (fForce < 0.02f) {
                fForce = 0f;
                fDistance = 1e9f;
            }
        }
        boolean garde = DemiEcran.enMemoire();
        DemiEcran.entretien();
        if (garde && !DemiEcran.enMemoire() && Reglage.compte()) AirstrikeMod.LOGGER.info("[nuee] petite image rendue à la carte graphique");
        if (NUEE.vide()) {
            demi = false;
            return;
        }
        if (Minecraft.getInstance().level == null) {
            NUEE.vider();
            return;
        }
        if (Minecraft.getInstance().isPaused() || Reglage.fige()) return;
        NUEE.tick(DECOR);
        SmokeBudget.vivantes(NUEE.nombre());
    }

    public static void vider() {
        NUEE.vider();
        demi = false;
        if (RenderSystem.isOnRenderThread()) DemiEcran.liberer();
        fForce = 0f;
        fDistance = 1e9f;
    }

    /** Écrit un sommet : la « normale » porte la chaleur, l'usure et la façon de peindre ; la case du voile de couleur, la rotation de l'image. */
    private static final Nuee.Sortie SORTIE = (x, y, z, r, g, b, a, u, v, bloc, ciel, chaleur, usure, peinture, co, si) ->
            tampon.vertex(x, y, z, r, g, b, a, u, v, (int) (co * 32767f) & 0xFFFF | (int) (si * 32767f) << 16, bloc << 4 | ciel << 20, chaleur / 1.27f, usure, peinture);

    public static void dessiner(RenderLevelStageEvent e) {
        if (NUEE.vide() || !pret() || !Reglage.fumee()) return;
        long debut = System.nanoTime();
        Camera c = e.getCamera();
        Vec3 o = c.getPosition();
        Vector3f av = c.getLookVector(), ga = c.getLeftVector(), ha = c.getUpVector();
        NUEE.visible = CloudFog.puffVisibility;
        NUEE.presDeLoeil = CloudFog.nearFade;
        NUEE.loinCache = CloudFog.cullDistance;
        if (tampon == null) tampon = new BufferBuilder(1 << 17);
        tampon.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.NEW_ENTITY);
        NUEE.ouvertureX = e.getProjectionMatrix().m00();
        NUEE.ouvertureY = e.getProjectionMatrix().m11();
        int n = NUEE.dessiner(o.x, o.y, o.z, av.x(), av.y(), av.z(), ga.x(), ga.y(), ga.z(), ha.x(), ha.y(), ha.z(), Reglage.fige() ? 0.5f : e.getPartialTick(), SORTIE);
        BufferBuilder.RenderedBuffer rendu = tampon.end();
        if (n == 0) {
            rendu.release();
            return;
        }
        Matrix4f vue = e.getPoseStack().last().pose();
        if (envoi == null) envoi = new VertexBuffer(VertexBuffer.Usage.DYNAMIC);
        envoi.bind();
        envoi.upload(rendu);
        // écran de fumée et gaz : le fond plein, derrière la première couche
        tampon.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.NEW_ENTITY);
        int m = NUEE.plaques(SORTIE);
        rendu = tampon.end();
        if (m == 0) rendu.release();
        else {
            if (plaques == null) plaques = new VertexBuffer(VertexBuffer.Usage.DYNAMIC);
            plaques.bind();
            plaques.upload(rendu);
        }
        boolean petite = demi() && DemiEcran.commencer(NUEE.bordG, NUEE.bordB, NUEE.bordD, NUEE.bordH);
        ShaderInstance s = etat(vue, o, e.getPartialTick());
        if (m > 0) {
            RenderSystem.depthMask(true);
            plaques.bind();                                 // la petite image a branché son propre carré entre-temps
            plaques.drawWithShader(vue, e.getProjectionMatrix(), s);
            RenderSystem.depthMask(false);
        }
        envoi.bind();
        envoi.drawWithShader(vue, e.getProjectionMatrix(), s);
        if (petite) DemiEcran.poser();
        fini();
        if (Reglage.compte()) compter(System.nanoTime() - debut);
    }

    /**
     * Au-dessus du premier, on passe en demi-taille ; sous le second, on en sort : jamais d'aller-retour d'une image à l'autre. En écrans estimés par le tri
     * (environ deux fois la surface vraie) : sous un écran et demi vraiment peint, relire la profondeur et reposer l'image coûterait plus que le gain.
     */
    private static final float ENTRE = 3.0f, SORT = 2.2f;
    private static boolean demi;

    /** L'écran de fumée ou le gaz couvre-t-il assez d'écran pour que la petite image soit rentable ? Le feu seul et les explosions restent en plein. */
    private static boolean demi() {
        float p = NUEE.peint;
        if (demi ? p < SORT || NUEE.peintEcran < p * 0.35f : p > ENTRE && NUEE.peintEcran > p * 0.5f) demi = !demi;
        return demi && Reglage.demi();
    }

    private static long prochain, duree;
    private static int images;

    /** Au journal, toutes les deux secondes : ce que la nuée a envoyé à la dernière image, et le temps de processeur moyen (tri, sommets, envoi). */
    private static void compter(long ns) {
        duree += ns;
        images++;
        long t = System.currentTimeMillis();
        if (t < prochain) return;
        prochain = t + 2000;
        AirstrikeMod.LOGGER.info("[nuee] {} ; {} us par image ; demi-taille {}, en mémoire {}", NUEE.compte(), duree / 1000 / images, demi && Reglage.demi() && DemiEcran.possible() ? "oui" : "non", DemiEcran.enMemoire() ? "oui" : "non");
        duree = 0;
        images = 0;
    }

    /** Image, lumière et mélange pour dessiner avec le programme de la nuée (aussi les traces au sol, {@link Traces}). */
    static ShaderInstance etat(Matrix4f vue, Vec3 o, float pt) {
        Minecraft mc = Minecraft.getInstance();
        ShaderInstance s = programme;
        RenderSystem.setShader(NueeRendu::lire);
        AbstractTexture t = mc.getTextureManager().getTexture(IMAGE);
        RenderSystem.setShaderTexture(0, t.getId());
        if (!lissee) GlStateManager._bindTexture(t.getId());
        if (!lissee && GL11.glGetTexLevelParameteri(GL11.GL_TEXTURE_2D, 0, GL11.GL_TEXTURE_WIDTH) > 0) {
            lissee = true;
            GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL30.GL_TEXTURE_MAX_LEVEL, 3);
            GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL30.GL_TEXTURE_MAX_LOD, 3f);
            GL30.glGenerateMipmap(GL11.GL_TEXTURE_2D);
            GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MIN_FILTER, GL11.GL_LINEAR_MIPMAP_NEAREST);
            GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MAG_FILTER, GL11.GL_LINEAR);
        }
        mc.gameRenderer.lightTexture().turnOnLightLayer();
        Aeronef.soleil(vue, pt, V);
        s.safeGetUniform("Soleil").set(V.x, V.y, V.z, scene >= 0 ? 0f : Aeronef.force());
        vue.transformPosition(V.set((float) (fx - o.x), (float) (fy - o.y), (float) (fz - o.z)));
        s.safeGetUniform("Foyer").set(V.x, V.y, V.z, fRayon);
        s.safeGetUniform("Braise").set(fForce);
        RenderSystem.enableDepthTest();
        RenderSystem.depthFunc(GL11.GL_LEQUAL);
        RenderSystem.depthMask(false);
        RenderSystem.disableCull();
        RenderSystem.enableBlend();
        RenderSystem.blendFunc(GlStateManager.SourceFactor.ONE, GlStateManager.DestFactor.ONE_MINUS_SRC_ALPHA);
        RenderSystem.setShaderColor(1f, 1f, 1f, 1f);
        return s;
    }

    private static ShaderInstance lire() {
        return programme;
    }

    static void fini() {
        VertexBuffer.unbind();
        RenderSystem.defaultBlendFunc();
        RenderSystem.disableBlend();
        RenderSystem.enableCull();
        RenderSystem.depthMask(true);
        Minecraft.getInstance().gameRenderer.lightTexture().turnOffLightLayer();
        RenderSystem.setShader(GameRenderer::getPositionColorShader);
    }
}
