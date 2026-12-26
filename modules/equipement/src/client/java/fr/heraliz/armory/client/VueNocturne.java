package fr.heraliz.armory.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import fr.heraliz.armory.HeralizArmory;
import fr.heraliz.armory.nvg.NightVision;
import fr.heraliz.noyau.client.TexturesDouces;
import net.minecraft.Util;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.ResourceManagerReloadListener;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.RegisterShadersEvent;
import org.jetbrains.annotations.Nullable;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.lwjgl.opengl.GL14;

import java.io.Reader;
import java.util.HashMap;
import java.util.Map;

/**
 * Vue a travers les lunettes de vision nocturne (24/12) : une image par casque (un tube, deux tubes, deux tubes recents,
 * quatre tubes panoramiques), qui descend devant les yeux avec les lunettes, s'allume en une demi-seconde avec un leger
 * eclat, et que les lampes et les tirs tout proches eblouissent un peu.
 * <p>L'image du jeu est multipliee par la « part gardee » (couleur constante du melange) et la lumiere du phosphore, avec son
 * grain, s'y ajoute : une seule couche dans les tubes ; le bord n'est melange que la ou il est, le noir plein est pose tel
 * quel. Les bandes de l'image a dessiner sont dans assets/heraliz_armory/vue_nocturne/*.json (ecrit par l'outil
 * nvg_vue.py) : au total, pas plus de surface melangee que l'ancien filtre, qui couvrait tout l'ecran. La clarte obtenue est
 * la meme qu'avant (0,537 x image + 0,32). Programme de carte graphique refuse, ou reglage vue_nocturne_par_casque a false :
 * l'ancien filtre est dessine a la place.
 */
public final class VueNocturne implements ResourceManagerReloadListener {
    public static final VueNocturne INSTANCE = new VueNocturne();
    private static final String[] CASQUES = {"nocturne_cheveche", "nocturne_hulotte", "nocturne_effraie", "nocturne_grand_duc"};
    /** Duree de l'allumage (ms). */
    private static final float ALLUMAGE_MS = 500.0F;

    /** Image et reglages d'un casque ; tube, bord et noir : bandes {u0, u1, v0, v1} de l'image a dessiner. */
    private record Modele(ResourceLocation image, float aspect, float[] voile, float[] garde, float grain, float pas, float[] tube,
                          float[] bord, float[] noir) {
    }

    @Nullable
    private static ShaderInstance programme;
    private final Map<String, Modele> modeles = new HashMap<>();

    /** Moment ou les lunettes sont arrivees devant les yeux (-1 : pas en service). */
    private static long allumeDepuis = -1;
    /** Eblouissement : tir (force au moment du tir, date, place dans l'image) et lampes (suivi en douceur). */
    private static float tir, tirX = 0.5F, tirY = 0.5F, lumiere, lumiereCible;
    private static long tirDate;

    private VueNocturne() {
    }

    static void programmes(RegisterShadersEvent e) {
        try {
            e.registerShader(new ShaderInstance(e.getResourceProvider(), HeralizArmory.id("vue_nocturne"), DefaultVertexFormat.POSITION_TEX),
                    s -> programme = s);
        } catch (Exception ex) {
            HeralizArmory.LOGGER.error("Vue nocturne illisible : ancien filtre", ex);
            programme = null;
        }
    }

    @Override
    public void onResourceManagerReload(ResourceManager manager) {
        modeles.clear();
        for (String nom : CASQUES) {
            var res = manager.getResource(HeralizArmory.id("vue_nocturne/" + nom + ".json"));
            if (res.isEmpty()) continue;
            try (Reader r = res.get().openAsReader()) {
                JsonObject j = JsonParser.parseReader(r).getAsJsonObject();
                float w = j.getAsJsonArray("taille").get(0).getAsFloat(), h = j.getAsJsonArray("taille").get(1).getAsFloat();
                float cx = j.get("case").getAsFloat() / w, cy = j.get("case").getAsFloat() / h;
                modeles.put(nom, new Modele(new ResourceLocation(j.get("image").getAsString()), w / h, trois(j.getAsJsonArray("voile")),
                        trois(j.getAsJsonArray("garde")), j.get("grain").getAsFloat(), j.get("pas").getAsFloat(),
                        bandes(j.getAsJsonArray("tube"), cx, cy), bandes(j.getAsJsonArray("bord"), cx, cy), bandes(j.getAsJsonArray("noir"), cx, cy)));
            } catch (Exception ex) {
                HeralizArmory.LOGGER.error("Vue nocturne illisible : {}", nom, ex);
            }
        }
    }

    private static float[] trois(JsonArray a) {
        return new float[]{a.get(0).getAsFloat(), a.get(1).getAsFloat(), a.get(2).getAsFloat()};
    }

    private static float[] bandes(JsonArray a, float cx, float cy) {
        float[] out = new float[a.size() * 4];
        for (int i = 0; i < a.size(); i++) {
            JsonArray b = a.get(i).getAsJsonArray();
            out[4 * i] = b.get(0).getAsFloat() * cx;
            out[4 * i + 1] = b.get(1).getAsFloat() * cx;
            out[4 * i + 2] = b.get(2).getAsFloat() * cy;
            out[4 * i + 3] = b.get(3).getAsFloat() * cy;
        }
        return out;
    }

    /** Lumiere des tubes apres t ms : noir, eclat, puis stable. */
    private static float allumage(float t) {
        if (t < 60.0F) return 0.12F * t / 60.0F;
        if (t < 150.0F) return 0.12F + 1.38F * (t - 60.0F) / 90.0F;
        if (t >= ALLUMAGE_MS) return 1.0F;
        float k = 1.0F - (t - 150.0F) / (ALLUMAGE_MS - 150.0F);
        return 1.0F + 0.50F * k * k;
    }

    /**
     * Dessine la vue du casque ; pose : 0 (lunettes relevees) a 1 (devant les yeux). Faux : rien n'a pu etre dessine (le
     * programme ou les reglages manquent, ou le joueur a repris l'ancienne vue), l'appelant dessine l'ancien filtre.
     */
    boolean dessiner(GuiGraphics g, String casque, float pose, int w, int h) {
        Modele m = modeles.get(casque);
        if (m == null || programme == null || !ConfigArmurerieClient.vueParCasque()) return false;
        // casque porte : son image est lue d'avance, sans figer l'ecran a la premiere mise en service
        boolean prete = TexturesDouces.prete(m.image());
        if (pose < 0.02F || !prete) {
            allumeDepuis = -1;
            return true;
        }
        long now = Util.getMillis();
        if (pose < 0.98F) allumeDepuis = -1;
        else if (allumeDepuis < 0) allumeDepuis = now;
        float allume = allumeDepuis < 0 ? 0.0F : allumage(now - allumeDepuis);
        float flash = tir * (float) Math.exp(-(now - tirDate) / 90.0F);
        boolean parTir = flash > lumiere;
        float eclat = Math.min(1.0F, allume) * Math.max(flash, lumiere);

        float lw = h * m.aspect(), x0 = (w - lw) / 2.0F, y0 = -(1.0F - pose) * h;
        Matrix4f mat = g.pose().last().pose();
        RenderSystem.disableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.setShaderColor(1.0F, 1.0F, 1.0F, 1.0F);
        BufferBuilder b = Tesselator.getInstance().getBuilder();
        // noir plein : pose tel quel, sans melange ni image
        RenderSystem.disableBlend();
        RenderSystem.setShader(GameRenderer::getPositionColorShader);
        b.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);
        for (int i = 0; i < m.noir().length; i += 4) {
            float[] q = m.noir();
            float a = Math.max(0.0F, x0 + q[i] * lw), c = Math.min(w, x0 + q[i + 1] * lw), haut = y0 + q[i + 2] * h, bas = y0 + q[i + 3] * h;
            if (c <= a || bas <= 0.0F) continue;
            b.vertex(mat, a, bas, 0.0F).color(0, 0, 0, 255).endVertex();
            b.vertex(mat, c, bas, 0.0F).color(0, 0, 0, 255).endVertex();
            b.vertex(mat, c, haut, 0.0F).color(0, 0, 0, 255).endVertex();
            b.vertex(mat, a, haut, 0.0F).color(0, 0, 0, 255).endVertex();
        }
        BufferUploader.drawWithShader(b.end());

        RenderSystem.setShaderTexture(0, m.image());
        ShaderInstance p = programme;
        RenderSystem.setShader(() -> p);
        // le programme pose lui-meme son melange s'il differe du precedent : on le fait passer d'abord, le notre ensuite
        p.apply();
        p.clear();
        RenderSystem.enableBlend();
        float pas = Math.max(1.0F, m.pas() * Minecraft.getInstance().getWindow().getHeight() / 1080.0F);
        p.safeGetUniform("Voile").set(m.voile()[0], m.voile()[1], m.voile()[2], m.grain());
        p.safeGetUniform("Etat").set(allume, eclat, (now / 40L % 997L) * 0.618034F % 1.0F, 1.0F / pas);
        p.safeGetUniform("Centre").set(parTir ? tirX : 0.5F, parTir ? tirY : 0.5F, m.aspect(), 0.0F);
        // interieur des tubes : image du jeu x part gardee + lumiere du phosphore
        float k = Math.max(0.25F, Math.min(1.0F, allume));
        RenderSystem.blendFunc(GlStateManager.SourceFactor.ONE, GlStateManager.DestFactor.CONSTANT_COLOR);
        GL14.glBlendColor(m.garde()[0] * k, m.garde()[1] * k, m.garde()[2] * k, 1.0F);
        b.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX);
        quads(b, mat, m.tube(), x0, y0, lw, h, w);
        BufferUploader.drawWithShader(b.end());
        // bord noir et reflet de la bague ; ecrans plus larges que l'image : le bord continue jusqu'au bout
        p.safeGetUniform("Centre").set(0.5F, 0.5F, m.aspect(), 1.0F);
        RenderSystem.blendFunc(GlStateManager.SourceFactor.ONE, GlStateManager.DestFactor.ONE_MINUS_SRC_ALPHA);
        b.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX);
        quads(b, mat, m.bord(), x0, y0, lw, h, w);
        if (x0 > 0.0F) {
            quad(b, mat, 0.0F, x0, y0, y0 + h, 0.0F, 0.0F, 0.0F, 1.0F);
            quad(b, mat, x0 + lw, w, y0, y0 + h, 1.0F, 1.0F, 0.0F, 1.0F);
        }
        BufferUploader.drawWithShader(b.end());
        GL14.glBlendColor(0.0F, 0.0F, 0.0F, 0.0F);
        RenderSystem.defaultBlendFunc();
        RenderSystem.disableBlend();
        RenderSystem.depthMask(true);
        RenderSystem.enableDepthTest();
        return true;
    }

    /** Bandes de l'image visibles a l'ecran. */
    private static void quads(BufferBuilder b, Matrix4f mat, float[] q, float x0, float y0, float lw, float h, int w) {
        for (int i = 0; i < q.length; i += 4) {
            float a = x0 + q[i] * lw, c = x0 + q[i + 1] * lw, bas = y0 + q[i + 3] * h;
            if (c <= 0.0F || a >= w || bas <= 0.0F) continue;
            quad(b, mat, a, c, y0 + q[i + 2] * h, bas, q[i], q[i + 1], q[i + 2], q[i + 3]);
        }
    }

    private static void quad(BufferBuilder b, Matrix4f mat, float x0, float x1, float y0, float y1, float u0, float u1, float v0, float v1) {
        b.vertex(mat, x0, y1, 0.0F).uv(u0, v1).endVertex();
        b.vertex(mat, x1, y1, 0.0F).uv(u1, v1).endVertex();
        b.vertex(mat, x1, y0, 0.0F).uv(u1, v0).endVertex();
        b.vertex(mat, x0, y0, 0.0F).uv(u0, v0).endVertex();
    }

    /** Les lunettes du joueur sont en service et il regarde a travers. */
    private static boolean enService(Minecraft mc) {
        return allumeDepuis >= 0 && mc.player != null && mc.level != null && mc.options.getCameraType().isFirstPerson()
                && NightVision.isDown(mc.player.getItemBySlot(EquipmentSlot.HEAD));
    }

    /** Lampes : lumiere des blocs la ou l'on est et la ou l'on regarde (24 blocs), mesuree 5 fois par seconde. */
    static void tick(Minecraft mc) {
        if (!enService(mc)) {
            lumiere = lumiereCible = 0.0F;
            return;
        }
        LocalPlayer p = mc.player;
        if (p.tickCount % 4 == 0) {
            int ici = mc.level.getBrightness(LightLayer.BLOCK, BlockPos.containing(p.getEyePosition())), devant = 0;
            if (p.pick(24.0, 1.0F, false) instanceof BlockHitResult hit && hit.getType() == HitResult.Type.BLOCK) {
                devant = mc.level.getBrightness(LightLayer.BLOCK, hit.getBlockPos().relative(hit.getDirection()));
            }
            lumiereCible = Math.max(Math.max(0, ici - 10) * 0.04F, Math.max(0, devant - 10) * 0.06F);
        }
        lumiere += (lumiereCible - lumiere) * 0.25F;
    }

    /** Un tir (le sien, ou celui d'un joueur visible a moins de 48 blocs) eblouit les tubes un instant, la ou il part. */
    static void tir(LivingEntity tireur) {
        Minecraft mc = Minecraft.getInstance();
        if (!enService(mc)) return;
        float force;
        float x = 0.5F, y = 0.53F;
        if (tireur == mc.player) {
            force = 0.28F;
        } else {
            Camera cam = mc.gameRenderer.getMainCamera();
            Vec3 r = tireur.getEyePosition().subtract(cam.getPosition());
            double d = r.length(), z = le(r, cam.getLookVector());
            // jamais a travers un mur : l'eclat ne doit rien apprendre au joueur
            if (d > 48.0 || z < 0.3 * d || !mc.player.hasLineOfSight(tireur)) return;
            double k = 0.5 / (Math.tan(Math.toRadians(mc.options.fov().get()) / 2.0) * z);
            Modele m = INSTANCE.modeles.values().stream().findFirst().orElse(null);
            x = (float) (0.5 - le(r, cam.getLeftVector()) * k / (m == null ? 2.37F : m.aspect()));
            y = (float) (0.5 - le(r, cam.getUpVector()) * k);
            force = 0.70F * (float) (1.0 - d / 48.0);
        }
        long now = Util.getMillis();
        if (force < tir * Math.exp(-(now - tirDate) / 90.0F)) return;
        tir = force;
        tirX = x;
        tirY = y;
        tirDate = now;
    }

    /** Longueur de r le long d'un axe de la camera. */
    private static double le(Vec3 r, Vector3f axe) {
        return r.x * axe.x() + r.y * axe.y() + r.z * axe.z();
    }
}
