package fr.heralisz.utils.routes;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import fr.heraliz.decors.BlocsCouches;
import fr.heraliz.decors.bloc.Couche;
import fr.heralisz.utils.HeraliszUtils;
import fr.heralisz.utils.train.Reseau;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.joml.Matrix4f;

/**
 * Ce que des blocs ne savent pas faire sur une route qui tourne : lignes blanches fines, bordure et trottoir continus,
 * rive de goudron lisse, sans dents d'un bloc. Même principe que la voie ferrée (VoieRendu) : le tracé vient d'un fichier
 * du jar (RoutesFichier), découpé en carrés de 48 blocs ; chaque carré est un tampon de sommets construit UNE fois quand
 * on s'en approche, au plus un par image, libéré au loin. Rien n'est recalculé à chaque image : on regarde seulement, à
 * tour de rôle, si la lumière ou les blocs d'un carré ont changé, et on ne le refait que dans ce cas.
 * <p>
 * Les blocs de route restent dessous (on marche sur eux) et font foi : là où ils ne sont pas exactement à la place prévue
 * (rue déplacée, route creusée ou recouverte, autre carte), rien n'est dessiné.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID, value = Dist.CLIENT)
public final class RoutesRendu {
    /** Au-delà de cette distance (blocs) rien n'est dessiné : une ligne de 16 cm ne se voit plus. */
    private static final double PORTEE = 208;
    static final int CARRE = 48;
    /** Bordure (largeur), dessus du trottoir au-dessus de la chaussée, bas des faces cachées. */
    private static final double BORDURE = 0.32, TROTTOIR = 0.20, JUPE = 0.12;
    /** Contrôle du bord : distance en dedans et en dehors où l'on regarde le bloc (une case en biais en couvre 1,41). */
    private static final double MARGE = 1.5;
    private static final Long2ObjectOpenHashMap<Carre> CARRES = new Long2ObjectOpenHashMap<>();
    private static RoutesFichier fichier;
    private static ClientLevel monde;
    private static int tour;
    private static boolean panne;
    private static BufferBuilder tampon;

    private RoutesRendu() {}

    private static final class Carre {
        final RoutesFichier.Morceaux m;
        final AABB boite;
        final BlockPos origine;
        VertexBuffer vbo;
        boolean construit, vide;
        int signature, controles;
        long prochain;

        Carre(RoutesFichier.Morceaux m) {
            this.m = m;
            this.boite = new AABB(m.x0 - 6, m.y0 - 1, m.z0 - 6, m.x1 + 6, m.y1 + 1, m.z1 + 6);
            this.origine = BlockPos.containing(m.x0, m.y0, m.z0);
        }

        void liberer() {
            if (vbo != null) vbo.close();
            vbo = null;
            construit = false;
            controles = 0;
            prochain = 0;
        }
    }

    public static void vider() {
        CARRES.values().forEach(Carre::liberer);
        CARRES.clear();
    }

    @SubscribeEvent
    public static void deconnexion(ClientPlayerNetworkEvent.LoggingOut e) {
        Minecraft.getInstance().execute(RoutesRendu::vider);
    }

    @SubscribeEvent
    public static void rendu(RenderLevelStageEvent e) {
        if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_CUTOUT_BLOCKS || panne) return;
        Minecraft mc = Minecraft.getInstance();
        ClientLevel lvl = mc.level;
        if (lvl == null || lvl.dimension() != Level.OVERWORLD) return;
        RoutesFichier f = RoutesFichier.pour(Reseau.nom());
        if (f != fichier || lvl != monde) {
            vider();
            fichier = f;
            monde = lvl;
        }
        if (f == null) return;
        try {
            dessiner(f, lvl, e.getPoseStack(), e.getProjectionMatrix(), e.getCamera().getPosition(), e.getFrustum(),
                    Math.min(PORTEE, mc.options.getEffectiveRenderDistance() * 16.0));
        } catch (Exception ex) {
            HeraliszUtils.LOG.error("Lignes des routes en panne : plus dessinées jusqu'au prochain lancement", ex);
            panne = true;
        }
    }

    private static void dessiner(RoutesFichier f, ClientLevel lvl, PoseStack ps, Matrix4f proj, Vec3 cam, Frustum frustum, double portee) {
        int cx0 = Mth.floor((cam.x - portee) / CARRE), cx1 = Mth.floor((cam.x + portee) / CARRE);
        int cz0 = Mth.floor((cam.z - portee) / CARRE), cz1 = Mth.floor((cam.z + portee) / CARRE);
        long maintenant = lvl.getGameTime();
        boolean libre = true;                                                // un seul carré construit ou contrôlé par image
        RenderType rt = RenderType.cutout();
        ShaderInstance sh = null;
        int n = 0, vises = (cx1 - cx0 + 1) * (cz1 - cz0 + 1);
        tour = (tour + 1) % Math.max(1, vises);
        for (int cx = cx0; cx <= cx1; cx++) {
            for (int cz = cz0; cz <= cz1; cz++, n++) {
                long cle = RoutesFichier.cle(cx, cz);
                Carre c = CARRES.get(cle);
                if (c == null) {
                    RoutesFichier.Morceaux m = f.carres.get(cle);
                    if (m == null) continue;
                    CARRES.put(cle, c = new Carre(m));
                }
                double d = c.boite.distanceToSqr(cam);
                if (d > portee * portee) continue;
                boolean vu = frustum.isVisible(c.boite);
                if (libre && (!c.construit ? vu : n == tour && maintenant >= c.prochain) && charge(lvl, c.boite)) {
                    int s = signature(f, c.m, lvl);
                    if (!c.construit || s != c.signature) {
                        construire(f, c, lvl);
                        c.signature = s;
                        c.construit = true;
                        libre = false;
                    }
                    // la lumière d'un morceau de carte arrive après lui : on revérifie vite les premières fois, puis rarement
                    c.prochain = maintenant + (c.controles++ < 3 ? 20 : 200);
                }
                if (!vu || c.vbo == null || c.vide) continue;
                if (sh == null) {
                    rt.setupRenderState();
                    RenderSystem.enablePolygonOffset();
                    RenderSystem.polygonOffset(-1.0f, -3.0f);                // jamais de scintillement avec le bloc du dessous
                    sh = RenderSystem.getShader();
                    if (sh == null) break;
                    for (int i = 0; i < 12; ++i) sh.setSampler("Sampler" + i, RenderSystem.getShaderTexture(i));
                    if (sh.MODEL_VIEW_MATRIX != null) sh.MODEL_VIEW_MATRIX.set(ps.last().pose());
                    if (sh.PROJECTION_MATRIX != null) sh.PROJECTION_MATRIX.set(proj);
                    if (sh.COLOR_MODULATOR != null) sh.COLOR_MODULATOR.set(RenderSystem.getShaderColor());
                    if (sh.FOG_START != null) sh.FOG_START.set(RenderSystem.getShaderFogStart());
                    if (sh.FOG_END != null) sh.FOG_END.set(RenderSystem.getShaderFogEnd());
                    if (sh.FOG_COLOR != null) sh.FOG_COLOR.set(RenderSystem.getShaderFogColor());
                    if (sh.FOG_SHAPE != null) sh.FOG_SHAPE.set(RenderSystem.getShaderFogShape().getIndex());
                    if (sh.TEXTURE_MATRIX != null) sh.TEXTURE_MATRIX.set(RenderSystem.getTextureMatrix());
                    if (sh.GAME_TIME != null) sh.GAME_TIME.set(RenderSystem.getShaderGameTime());
                    RenderSystem.setupShaderLights(sh);
                    sh.apply();
                }
                if (sh.CHUNK_OFFSET != null) {
                    sh.CHUNK_OFFSET.set((float) (c.origine.getX() - cam.x), (float) (c.origine.getY() - cam.y), (float) (c.origine.getZ() - cam.z));
                    sh.CHUNK_OFFSET.upload();
                }
                c.vbo.bind();
                c.vbo.draw();
            }
        }
        if (sh != null) {
            if (sh.CHUNK_OFFSET != null) sh.CHUNK_OFFSET.set(0f, 0f, 0f);
            sh.clear();
            VertexBuffer.unbind();
            RenderSystem.polygonOffset(0f, 0f);
            RenderSystem.disablePolygonOffset();
            rt.clearRenderState();
        }
        if (maintenant % 40 == 0 && CARRES.size() > 160) elaguer(cam, portee + 3 * CARRE);
    }

    /** Libère les carrés loin derrière. */
    private static void elaguer(Vec3 cam, double loin) {
        var it = CARRES.long2ObjectEntrySet().fastIterator();
        while (it.hasNext()) {
            Carre c = it.next().getValue();
            if (c.boite.distanceToSqr(cam) > loin * loin) {
                c.liberer();
                it.remove();
            }
        }
    }

    private static boolean charge(ClientLevel lvl, AABB b) {
        int x0 = Mth.floor(b.minX) >> 4, x1 = Mth.floor(b.maxX) >> 4, z0 = Mth.floor(b.minZ) >> 4, z1 = Mth.floor(b.maxZ) >> 4;
        for (int x = x0; x <= x1; x++)
            for (int z = z0; z <= z1; z++)
                if (!lvl.getChunkSource().hasChunk(x, z)) return false;
        return true;
    }

    // ------------------------------------------------------------------------------------------------ monde

    private static final BlockPos.MutableBlockPos POS = new BlockPos.MutableBlockPos();

    /** Dessus de la chaussée (goudron, pavés) sous ce point, y attendu à un bloc près ; NaN s'il n'y en a pas ou plus. */
    private static double dessus(ClientLevel lvl, double x, double y, double z) {
        int bx = Mth.floor(x), by = Mth.floor(y + 0.6), bz = Mth.floor(z);
        for (int k = 0; k < 3; k++) {
            BlockState s = lvl.getBlockState(POS.set(bx, by - k, bz));
            if (s.isAir()) continue;
            return s.is(BlocsCouches.ASPHALTE.get()) || s.is(BlocsCouches.ASPHALTE_USE.get()) || s.is(BlocsCouches.PAVE.get())
                    ? by - k + s.getValue(Couche.NIVEAU) / 8.0 : Double.NaN;
        }
        return Double.NaN;
    }

    private static boolean chaussee(ClientLevel lvl, double x, double y, double z) {
        return !Double.isNaN(dessus(lvl, x, y, z));
    }

    /**
     * Le bord de la route est-il bien ici dans CE monde ? De la chaussée 1,5 bloc en dedans, plus de chaussée 1,5 bloc en
     * dehors. Sinon (rue déplacée depuis que le mod a été fabriqué, route creusée, autre carte) rien n'est dessiné : jamais
     * une bordure ou une ligne au mauvais endroit.
     */
    private static boolean bord(ClientLevel lvl, double x, double y, double z, double nx, double nz) {
        return chaussee(lvl, x - nx * MARGE, y, z - nz * MARGE) && !chaussee(lvl, x + nx * MARGE, y, z + nz * MARGE);
    }

    /** Une ligne de peinture n'est tracée que si les deux bords de sa route sont à leur place. */
    private static boolean enPlace(RoutesFichier.Bande q, Repere a, Repere b, ClientLevel lvl) {
        if (q.temoins != null) {
            for (int i = 0; i + 3 < q.temoins.length; i += 4) {
                if (!bord(lvl, q.temoins[i], a.y, q.temoins[i + 1], q.temoins[i + 2], q.temoins[i + 3])) return false;
            }
            return true;
        }
        if (q.demi <= 0) return true;
        double x = (a.x + b.x) / 2, y = (a.y + b.y) / 2, z = (a.z + b.z) / 2;
        return bord(lvl, x + a.nx * q.demi, y, z + a.nz * q.demi, a.nx, a.nz) && bord(lvl, x - a.nx * q.demi, y, z - a.nz * q.demi, -a.nx, -a.nz);
    }

    /** Lumière à un point du sol : le plus clair de deux hauteurs (un mur voisin ne l'éteint pas). */
    private static int lumiere(ClientLevel lvl, double x, double y, double z) {
        int bx = Mth.floor(x), bz = Mth.floor(z), bloc = 0, ciel = 0;
        for (int k = 0; k < 2; k++) {
            POS.set(bx, Mth.floor(y + 0.55 + k), bz);
            bloc = Math.max(bloc, lvl.getBrightness(LightLayer.BLOCK, POS));
            ciel = Math.max(ciel, lvl.getBrightness(LightLayer.SKY, POS));
        }
        return LightTexture.pack(bloc, ciel);
    }

    /** Empreinte de la lumière et des blocs sous quelques points du carré : si elle ne bouge pas, il n'y a rien à refaire. */
    private static int signature(RoutesFichier f, RoutesFichier.Morceaux m, ClientLevel lvl) {
        int h = 17;
        for (int i = 0; i < m.n; i += 3) {
            RoutesFichier.Bande b = f.bandes[m.t[i]];
            for (int p = m.t[i + 1]; p < m.t[i + 2]; p += 4) {
                b.point(p + 0.5, R);
                BlockState s = lvl.getBlockState(POS.set(R[0], R[1] - 0.3, R[2]));
                h = h * 31 + lumiere(lvl, R[0], R[1], R[2]);
                h = h * 31 + net.minecraft.world.level.block.Block.getId(s);
            }
        }
        return h;
    }

    // ------------------------------------------------------------------------------------------------ géométrie

    private static final double[] R = new double[3];

    /** Un point du tracé : position, normale vers la droite (le dehors), lumière au bord et au bout du trottoir. */
    private static final class Repere {
        double x, y, z, nx, nz;
        int l0, l1;

        void lire(RoutesFichier.Bande b, double s, ClientLevel lvl) {
            b.point(s + 0.75, R);
            double ax = R[0], az = R[2];
            b.point(s - 0.75, R);
            double tx = ax - R[0], tz = az - R[2], l = Math.max(1e-9, Math.sqrt(tx * tx + tz * tz));
            nx = -tz / l;
            nz = tx / l;
            b.point(s, R);
            x = R[0];
            y = R[1];
            z = R[2];
            l0 = lumiere(lvl, x - nx * 0.3, y, z - nz * 0.3);
            l1 = b.type == RoutesFichier.TROTTOIR ? lumiere(lvl, x + nx * (b.largeur - 0.5), y, z + nz * (b.largeur - 0.5)) : l0;
            if (l1 == 0) l1 = l0;
        }
    }

    private static double ox, oy, oz;

    private static TextureAtlasSprite sprite(String nom) {
        return Minecraft.getInstance().getTextureAtlas(InventoryMenu.BLOCK_ATLAS).apply(new ResourceLocation(nom));
    }

    /** Les textures des blocs de route eux-mêmes (avec leurs variantes) : la partie dessinée ne se distingue pas d'eux. */
    private static TextureAtlasSprite[] variantes(String base, int n) {
        TextureAtlasSprite[] t = new TextureAtlasSprite[n];
        t[0] = sprite("minecraft:block/" + base);
        for (int i = 1; i < n; i++) t[i] = sprite(HeraliszUtils.MODID + ":block/ville/" + base + "_" + (i + 1));
        return t;
    }

    private static void construire(RoutesFichier f, Carre c, ClientLevel lvl) {
        if (tampon == null) tampon = new BufferBuilder(1 << 18);
        BufferBuilder bb = tampon;
        bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.BLOCK);
        ox = c.origine.getX();
        oy = c.origine.getY();
        oz = c.origine.getZ();
        TextureAtlasSprite ligne = sprite(HeraliszUtils.MODID + ":block/ligne_route"), bordure = sprite("minecraft:block/light_gray_concrete");
        TextureAtlasSprite[] paves = variantes("smooth_stone", 5), neuf = variantes("black_wool", 3), use = variantes("green_wool", 3);
        Repere a = new Repere(), b = new Repere();
        int faces = 0;
        for (int i = 0; i < c.m.n; i += 3) {
            RoutesFichier.Bande q = f.bandes[c.m.t[i]];
            int p0 = c.m.t[i + 1], p1 = c.m.t[i + 2];
            boolean peinture = q.type == RoutesFichier.BLANC || q.type == RoutesFichier.JAUNE;
            a.lire(q, p0, lvl);
            for (int p = p0; p < p1; p++) {                                   // un pas = un mètre
                double s1 = Math.min(p + 1, q.longueur);
                if (peinture) {
                    b.lire(q, s1, lvl);
                    if (!enPlace(q, a, b, lvl)) {
                        Repere t = a;
                        a = b;
                        b = t;
                        continue;
                    }
                    double sm = Math.min(p + 0.5, q.longueur);
                    b.lire(q, sm, lvl);
                    faces += peindre(bb, q, a, b, p, sm, ligne, lvl);
                    Repere t = a;
                    a = b;
                    b = t;
                    if (s1 > sm) {
                        b.lire(q, s1, lvl);
                        faces += peindre(bb, q, a, b, sm, s1, ligne, lvl);
                        t = a;
                        a = b;
                        b = t;
                    }
                    continue;
                }
                b.lire(q, s1, lvl);
                if (bord(lvl, (a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2, a.nx, a.nz)) {
                    float v1 = (float) ((s1 - p) * 16);
                    int h = (p * 7919 ^ c.m.t[i] * 104729) & 0x7fffffff;
                    if (q.type == RoutesFichier.RIVE) {
                        faces += rive(bb, q, a, b, v1, (q.matiere == 1 ? use : neuf)[h % 3], ligne);
                    } else {
                        faces += trottoir(bb, q, a, b, p, s1, v1, bordure, paves, h);
                    }
                }
                Repere t = a;
                a = b;
                b = t;
            }
        }
        BufferBuilder.RenderedBuffer rb = bb.end();
        c.vide = faces == 0;
        if (c.vide) {
            rb.release();
            return;
        }
        if (c.vbo == null) c.vbo = new VertexBuffer(VertexBuffer.Usage.STATIC);
        c.vbo.bind();
        c.vbo.upload(rb);
        VertexBuffer.unbind();
    }

    /** Ligne de peinture : posée sur le dessus exact du bloc (marches d'un huitième comprises) ; tirets si demandé. */
    private static int peindre(BufferBuilder bb, RoutesFichier.Bande q, Repere a, Repere b, double s0, double s1, TextureAtlasSprite sp, ClientLevel lvl) {
        if (q.plein > 0 && (s0 + s1) / 2 % (q.plein + q.creux) > q.plein) return 0;
        double h = dessus(lvl, (a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2);
        if (Double.isNaN(h)) return 0;
        h += 0.012;
        double w = q.largeur / 2;
        float v0 = (float) ((s0 - Math.floor(s0)) * 16), v1 = v0 + (float) ((s1 - s0) * 16);
        int c = q.type == RoutesFichier.JAUNE ? 0xFFE8B23C : 0xFFFFFFFF;
        plat(bb, a, -w, h, a, w, h, b, w, h, b, -w, h, sp, 0, v0, 16, v1, a.l0, a.l0, b.l0, b.l0, c, true);
        return 1;
    }

    /** Rive de goudron d'une route de campagne : le bord est une vraie courbe, avec sa petite épaisseur et sa ligne blanche. */
    private static int rive(BufferBuilder bb, RoutesFichier.Bande q, Repere a, Repere b, float v1, TextureAtlasSprite sp, TextureAtlasSprite ligne) {
        plat(bb, a, -1.5, 0.03, a, -0.75, 0.055, b, -0.75, 0.055, b, -1.5, 0.03, sp, 0, 0, 12, v1, a.l0, a.l0, b.l0, b.l0, -1, false);
        plat(bb, a, -0.75, 0.055, a, 0, 0.075, b, 0, 0.075, b, -0.75, 0.055, sp, 4, 0, 16, v1, a.l0, a.l0, b.l0, b.l0, -1, false);
        plat(bb, a, 0, 0.075, a, 0, -JUPE, b, 0, -JUPE, b, 0, 0.075, sp, 0, 0, 3, v1, a.l0, a.l0, b.l0, b.l0, -1, false);
        if (!q.blanche) return 3;
        plat(bb, a, -0.62, 0.072, a, -0.46, 0.078, b, -0.46, 0.078, b, -0.62, 0.072, ligne, 0, 0, 16, v1, a.l0, a.l0, b.l0, b.l0, -1, false);
        return 4;
    }

    /** Trottoir : bordure de pierre côté route, dalles qui suivent la courbe, chant côté terrain, bouts fermés. */
    private static int trottoir(BufferBuilder bb, RoutesFichier.Bande q, Repere a, Repere b, double s0, double s1, float v1, TextureAtlasSprite bo,
                                TextureAtlasSprite[] paves, int hasard) {
        double w = q.largeur, t = TROTTOIR;
        plat(bb, b, 0, t, b, 0, -JUPE, a, 0, -JUPE, a, 0, t, bo, 0, v1, 5, 0, b.l0, b.l0, a.l0, a.l0, -1, false);
        plat(bb, a, 0, t, a, BORDURE, t, b, BORDURE, t, b, 0, t, bo, 0, 0, 5, v1, a.l0, a.l0, b.l0, b.l0, -1, false);
        int n = Math.max(1, (int) Math.ceil(w - BORDURE - 0.05));
        double l = (w - BORDURE) / n;
        for (int i = 0; i < n; i++) {
            double d0 = BORDURE + i * l, d1 = d0 + l;
            int la0 = i == 0 ? a.l0 : a.l1, lb0 = i == 0 ? b.l0 : b.l1;
            plat(bb, a, d0, t, a, d1, t, b, d1, t, b, d0, t, paves[(hasard + i * 3) % paves.length], 0, 0, (float) (Math.min(1, l) * 16), v1, la0, a.l1, b.l1, lb0, -1, false);
        }
        plat(bb, a, w, t, a, w, -2 * JUPE, b, w, -2 * JUPE, b, w, t, bo, 0, 0, 7, v1, a.l1, a.l1, b.l1, b.l1, -1, false);
        int f = 3 + n;
        if (s0 <= 1e-6 && !q.fermee) {
            plat(bb, a, 0, t, a, 0, -2 * JUPE, a, w, -2 * JUPE, a, w, t, bo, 0, 0, 7, 16, a.l0, a.l0, a.l1, a.l1, -1, false);
            f++;
        }
        if (s1 >= q.longueur - 1e-6 && !q.fermee) {
            plat(bb, b, w, t, b, w, -2 * JUPE, b, 0, -2 * JUPE, b, 0, t, bo, 0, 0, 7, 16, b.l1, b.l1, b.l0, b.l0, -1, false);
            f++;
        }
        return f;
    }

    /** Quadrilatère : quatre coins donnés par un repère, un écart vers la droite et une hauteur (au-dessus du tracé, ou absolue).
     *  Texture : u0..u1 en travers (coins 0-1), v0..v1 le long (coins 0-3). */
    private static void plat(BufferBuilder bb, Repere r0, double d0, double h0, Repere r1, double d1, double h1, Repere r2, double d2, double h2,
                             Repere r3, double d3, double h3, TextureAtlasSprite sp, float u0, float v0, float u1, float v1, int l0, int l1, int l2, int l3,
                             int argb, boolean absolu) {
        double x0 = r0.x + r0.nx * d0, y0 = absolu ? h0 : r0.y + h0, z0 = r0.z + r0.nz * d0;
        double x1 = r1.x + r1.nx * d1, y1 = absolu ? h1 : r1.y + h1, z1 = r1.z + r1.nz * d1;
        double x2 = r2.x + r2.nx * d2, y2 = absolu ? h2 : r2.y + h2, z2 = r2.z + r2.nz * d2;
        double x3 = r3.x + r3.nx * d3, y3 = absolu ? h3 : r3.y + h3, z3 = r3.z + r3.nz * d3;
        double ux = x1 - x0, uy = y1 - y0, uz = z1 - z0, vx = x3 - x0, vy = y3 - y0, vz = z3 - z0;
        double nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = Math.sqrt(nx * nx + ny * ny + nz * nz);
        if (l < 1e-9) return;
        float fx = (float) (nx / l), fy = (float) (ny / l), fz = (float) (nz / l);
        float sh = (fy >= 0 ? fy * fy : fy * fy * 0.5f) + fx * fx * 0.6f + fz * fz * 0.8f;
        int r = (int) (((argb >> 16) & 255) * sh), g = (int) (((argb >> 8) & 255) * sh), b = (int) ((argb & 255) * sh);
        float a0 = sp.getU(u0), a1 = sp.getU(u1), b0 = sp.getV(v0), b1 = sp.getV(v1);
        sommet(bb, x0, y0, z0, r, g, b, a0, b0, l0, fx, fy, fz);
        sommet(bb, x1, y1, z1, r, g, b, a1, b0, l1, fx, fy, fz);
        sommet(bb, x2, y2, z2, r, g, b, a1, b1, l2, fx, fy, fz);
        sommet(bb, x3, y3, z3, r, g, b, a0, b1, l3, fx, fy, fz);
    }

    private static void sommet(BufferBuilder bb, double x, double y, double z, int r, int g, int b, float u, float v, int lum, float nx, float ny, float nz) {
        bb.vertex((float) (x - ox), (float) (y - oy), (float) (z - oz)).color(r, g, b, 255).uv(u, v).uv2(lum).normal(nx, ny, nz).endVertex();
    }
}
