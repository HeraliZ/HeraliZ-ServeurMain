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
import net.minecraft.client.renderer.FogRenderer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.joml.Matrix4f;

/**
 * Ce que des blocs ne savent pas faire sur une route qui tourne ou qui monte : chaussée lisse (sans marches d'un huitième
 * de bloc), lignes blanches fines, bordure et trottoir continus, sans dents d'un bloc. Même principe que la voie ferrée (VoieRendu) : le tracé vient d'un fichier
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
    /** Bordure (largeur), dessus du trottoir au-dessus de la chaussée, bas des faces cachées, arrondi de la chaussée au milieu. */
    private static final double BORDURE = 0.32, TROTTOIR = 0.14, JUPE = 0.15, ROND = 0.05;
    /** Contrôle du bord : distance en dedans et en dehors où l'on regarde le bloc (une case en biais en couvre 1,41). */
    private static final double MARGE = 1.5;
    private static final Long2ObjectOpenHashMap<Carre> CARRES = new Long2ObjectOpenHashMap<>();
    private static RoutesFichier fichier;
    private static ClientLevel monde;
    private static int tour;
    private static boolean panne;
    /**
     * Dessinées avant le terrain (24/12) : les blocs de route, juste dessous, ne sont alors plus peints pour rien. Même image : tout est opaque, l'ordre
     * n'y change rien. Faux : après lui, comme avant (essais de HeraliZ Capture).
     */
    private static boolean avantTerrain = true;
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

    /** Après les autres écouteurs : la lumière rouge des alarmes ({@code AlarmeRouge}) est réglée à la fin du ciel, elle aussi. */
    @SubscribeEvent(priority = EventPriority.LOW)
    public static void rendu(RenderLevelStageEvent e) {
        if (e.getStage() != (avantTerrain ? RenderLevelStageEvent.Stage.AFTER_SKY : RenderLevelStageEvent.Stage.AFTER_CUTOUT_BLOCKS) || panne) return;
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
            dessiner(f, lvl, e, e.getPoseStack(), e.getProjectionMatrix(), e.getCamera().getPosition(), e.getFrustum(),
                    Math.min(PORTEE, mc.options.getEffectiveRenderDistance() * 16.0));
        } catch (Exception ex) {
            HeraliszUtils.LOG.error("Lignes des routes en panne : plus dessinées jusqu'au prochain lancement", ex);
            panne = true;
        }
    }

    private static void dessiner(RoutesFichier f, ClientLevel lvl, RenderLevelStageEvent e, PoseStack ps, Matrix4f proj, Vec3 cam, Frustum frustum, double portee) {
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
                boolean pres = d < 24 * 24;
                if (libre && (!c.construit ? vu : maintenant >= c.prochain && (pres || n == tour)) && charge(lvl, c.boite)) {
                    libre = false;
                    int s = signature(f, c.m, lvl);
                    if (!c.construit || s != c.signature) {
                        construire(f, c, lvl);
                        c.signature = s;
                        c.construit = true;
                    }
                    // tout près : un trou creusé dans la route se voit en une demi-seconde ; au loin : la lumière d'un morceau de
                    // carte arrive après lui, on revérifie vite les premières fois, puis rarement
                    c.prochain = maintenant + (pres ? 10 : c.controles++ < 3 ? 20 : 200);
                }
                if (!vu || c.vbo == null || c.vide) continue;
                if (sh == null) {
                    brumeDuTerrain(e, lvl, cam);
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

    /** Minecraft ne la règle qu'après le ciel, juste avant le terrain : ici elle est encore celle du ciel. */
    private static void brumeDuTerrain(RenderLevelStageEvent e, ClientLevel lvl, Vec3 cam) {
        Minecraft mc = Minecraft.getInstance();
        boolean epaisse = lvl.effects().isFoggyAt(Mth.floor(cam.x), Mth.floor(cam.y)) || mc.gui.getBossOverlay().shouldCreateWorldFog();
        FogRenderer.setupFog(e.getCamera(), FogRenderer.FogMode.FOG_TERRAIN, Math.max(mc.gameRenderer.getRenderDistance(), 32f), epaisse, e.getPartialTick());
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

    /** Les morceaux de carte sont là, et leur lumière aussi : elle arrive un peu après eux, et une route construite trop tôt était noire. */
    private static boolean charge(ClientLevel lvl, AABB b) {
        int x0 = Mth.floor(b.minX) >> 4, x1 = Mth.floor(b.maxX) >> 4, z0 = Mth.floor(b.minZ) >> 4, z1 = Mth.floor(b.maxZ) >> 4;
        for (int x = x0; x <= x1; x++)
            for (int z = z0; z <= z1; z++)
                if (!lvl.getChunkSource().hasChunk(x, z) || !lvl.getLightEngine().lightOnInSection(SectionPos.of(x, 4, z))) return false;
        return true;
    }

    // ------------------------------------------------------------------------------------------------ monde

    private static final BlockPos.MutableBlockPos POS = new BlockPos.MutableBlockPos();

    /**
     * Dessus de la chaussée (goudron, pavés) sous ce point, y attendu à un bloc près ; NaN s'il n'y en a pas ou plus. Un objet posé
     * dessus (voiture, caisse, sac de sable) ne compte pas : la route continue sous lui, et son trottoir aussi.
     */
    private static double dessus(ClientLevel lvl, double x, double y, double z) {
        int bx = Mth.floor(x), by = Mth.floor(y + 0.6), bz = Mth.floor(z);
        for (int k = 0; k < 3; k++) {
            BlockState s = lvl.getBlockState(POS.set(bx, by - k, bz));
            if (s.isAir()) continue;
            if (s.is(BlocsCouches.ASPHALTE.get()) || s.is(BlocsCouches.ASPHALTE_USE.get()) || s.is(BlocsCouches.PAVE.get())) {
                return by - k + s.getValue(Couche.NIVEAU) / 8.0;
            }
            if (s.canOcclude() || s.getBlock() instanceof Couche) return Double.NaN;
        }
        return Double.NaN;
    }

    private static boolean chaussee(ClientLevel lvl, double x, double y, double z) {
        return !Double.isNaN(dessus(lvl, x, y, z));
    }

    /** Le sol fini (couche ou bloc plein) à cet endroit, y attendu à un bloc près ; null s'il a été creusé. POS reste dessus. */
    private static BlockState sol(ClientLevel lvl, double x, double y, double z) {
        int bx = Mth.floor(x), by = Mth.floor(y + 0.6), bz = Mth.floor(z);
        for (int k = 0; k < 3; k++) {
            BlockState s = lvl.getBlockState(POS.set(bx, by - k, bz));
            if (s.getBlock() instanceof Couche) return by - k + s.getValue(Couche.NIVEAU) / 8.0 > y - 0.7 ? s : null;
            if (!s.isAir() && s.canOcclude()) return by - k + 1 > y - 0.7 ? s : null;
        }
        return null;
    }

    /**
     * Le mètre de chaussée centré ici se dessine-t-il ? Oui sur un bloc de route. Au bord d'une route en biais, il tombe souvent sur
     * une case d'accotement : oui aussi si la case voisine, vers l'axe, est de la route, et s'il y a encore du sol ici.
     */
    private static boolean mene(ClientLevel lvl, double x, double y, double z, double versAxeX, double versAxeZ) {
        return chaussee(lvl, x, y, z) || (versAxeX != 0 || versAxeZ != 0) && chaussee(lvl, x + versAxeX, y, z + versAxeZ) && sol(lvl, x, y, z) != null;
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
            if (b.type == RoutesFichier.CHAUSSEE) {                          // chaque case de la chaussée : un bloc creusé doit se voir
                int k = rangs(b);
                double w = b.largeur / k;
                for (int p = m.t[i + 1]; p < m.t[i + 2]; p++) {
                    C.lire(b, p + 0.5, null);
                    for (int j = 0; j < k; j++) {
                        double e = -b.largeur / 2 + (j + 0.5) * w, c = b.jupe && k > 2 ? j == 0 ? w : j == k - 1 ? -w : 0 : 0;
                        h = h * 31 + (mene(lvl, C.x + C.nx * e, C.y, C.z + C.nz * e, C.nx * c, C.nz * c) ? 1 : 7);
                    }
                }
            }
            // la dernière rangée est sur le carré voisin : sans elle, un bord resté noir ne se corrigeait jamais
            C.lire(b, Math.min(m.t[i + 2], b.longueur), lvl);
            h = (h * 31 + C.l0) * 31 + C.l1;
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

    private static final double[] R = new double[6];
    private static final Repere C = new Repere();

    /** Un point du tracé : position, normale vers la droite (le dehors), lumière au bord et au bout du trottoir. */
    private static final class Repere {
        double x, y, z, nx, nz, gauche, droite, rond;
        /** Au-dessus du tracé : juste de quoi passer sur les blocs (arrondis au huitième), un peu plus quand la route monte. */
        double marge;
        int l0, l1;

        void lire(RoutesFichier.Bande b, double s, ClientLevel lvl) {
            b.point(s + 0.75, R);
            double ax = R[0], ay = R[1], az = R[2];
            b.point(s - 0.75, R);
            double tx = ax - R[0], tz = az - R[2], l = Math.max(1e-9, Math.sqrt(tx * tx + tz * tz));
            nx = -tz / l;
            nz = tx / l;
            marge = 0.07 + 0.55 * Math.min(0.2, Math.abs(ay - R[1]) / l);
            b.point(s, R);
            x = R[0];
            y = R[1];
            z = R[2];
            if (b.type == RoutesFichier.CHAUSSEE) {
                gauche = R[3];
                droite = R[4];
                rond = R[5];
            }
            if (lvl == null) return;
            if (b.type == RoutesFichier.CHAUSSEE) {
                double d = b.largeur / 2 - 0.6;
                l0 = lumiere(lvl, x - nx * d, y, z - nz * d);
                l1 = lumiere(lvl, x + nx * d, y, z + nz * d);
                return;
            }
            l0 = lumiere(lvl, x - nx * 0.3, y, z - nz * 0.3);
            l1 = b.type == RoutesFichier.TROTTOIR ? lumiere(lvl, x + nx * (b.largeur - 0.5), y, z + nz * (b.largeur - 0.5)) : l0;
            if (l1 == 0) l1 = l0;
        }
    }

    /** Hauteur de la chaussée dessinée à l'écart d de l'axe : les deux bords suivent le carrefour voisin, le milieu est bombé de 5 cm. */
    private static double travers(Repere r, double d, double demi) {
        double u = d / demi;
        return (u < 0 ? -u * r.gauche : u * r.droite) + ROND * (1 - u * u) * r.rond + r.marge;
    }

    /**
     * Hauteur de la chaussée dessinée en (x, z), cherchée autour de la hauteur y ; NaN s'il n'y en a pas ici. Sert à poser les roues
     * des véhicules dessus ({@code RouesSurRoute}). {@code trace} (bande, mètre ; -1 au départ) garde la place trouvée d'un appel à
     * l'autre : un véhicule qui roule n'a que quelques mètres à regarder. Fil du jeu seulement.
     */
    public static double surface(double x, double y, double z, int[] trace) {
        RoutesFichier f = fichier;
        ClientLevel lvl = monde;
        if (f == null || lvl == null || panne || lvl != Minecraft.getInstance().level) return Double.NaN;
        if (trace[0] >= 0 && trace[0] < f.bandes.length) {
            double h = surface(f.bandes[trace[0]], trace[1] - 4, trace[1] + 5, x, y, z, trace, trace[0], lvl);
            if (h == h) return h;
        }
        trace[0] = -1;
        for (int i = 0; i < 4; i++) {                                         // la route déborde de son carré : les quatre qui touchent ce point
            int cx = Math.floorDiv(Mth.floor(x + (i & 1) * 12 - 6), CARRE), cz = Math.floorDiv(Mth.floor(z + (i >> 1) * 12 - 6), CARRE);
            if ((i & 1) == 1 && cx == Math.floorDiv(Mth.floor(x - 6), CARRE) || i > 1 && cz == Math.floorDiv(Mth.floor(z - 6), CARRE)) continue;
            RoutesFichier.Morceaux m = f.carres.get(RoutesFichier.cle(cx, cz));
            if (m == null || x < m.x0 - 8 || x > m.x1 + 8 || z < m.z0 - 8 || z > m.z1 + 8 || y < m.y0 - 2 || y > m.y1 + 2) continue;
            for (int k = 0; k < m.n; k += 3) {
                double h = surface(f.bandes[m.t[k]], m.t[k + 1], m.t[k + 2], x, y, z, trace, m.t[k], lvl);
                if (h == h) return h;
            }
        }
        return Double.NaN;
    }

    private static double surface(RoutesFichier.Bande q, int p0, int p1, double x, double y, double z, int[] trace, int bande, ClientLevel lvl) {
        if (q.type != RoutesFichier.CHAUSSEE) return Double.NaN;
        double demi = q.largeur / 2, mieux = 0.9, ici = 0;
        for (int p = Math.max(0, p0), fin = Math.min(p1, Mth.ceil(q.longueur)); p < fin; p++) {
            q.point(p + 0.5, R);
            double dx = x - R[0], dz = z - R[2];
            if (dx * dx + dz * dz > (demi + 1) * (demi + 1) || Math.abs(R[1] - y) > 1.2) continue;
            C.lire(q, p + 0.5, null);
            double avance = dx * C.nz - dz * C.nx;                             // le long de la route, depuis le milieu de ce mètre
            if (Math.abs(avance) >= mieux || Math.abs(dx * C.nx + dz * C.nz) > demi) continue;
            mieux = Math.abs(avance);
            ici = p + 0.5 + avance;
            trace[0] = bande;
            trace[1] = p;
        }
        if (mieux >= 0.9) return Double.NaN;
        C.lire(q, ici, null);
        double d = (x - C.x) * C.nx + (z - C.z) * C.nz;
        return Math.abs(d) > demi || !chaussee(lvl, x, C.y, z) ? Double.NaN : C.y + travers(C, d, demi);
    }

    /** Nombre de bandes d'un mètre dans la largeur de la chaussée. */
    private static int rangs(RoutesFichier.Bande b) {
        return Math.max(1, Math.round(b.largeur));
    }

    private static int hasard(int a, int b, int c) {
        int h = a * 73856093 ^ b * 19349663 ^ c * 83492791;
        h ^= h >>> 13;
        h *= 1274126177;
        return (h ^ h >>> 16) & 0x7fffffff;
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
        TextureAtlasSprite[] paves = variantes("smooth_stone", 5), neuf = variantes("black_wool", 5), use = variantes("green_wool", 5);
        Repere a = new Repere(), b = new Repere();
        int faces = 0, troncon = -1;
        BlockState cote = null;                                               // matière de l'accotement, la même sur huit mètres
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
                    faces += peindre(bb, q, a, b, p, sm, ligne);
                    Repere t = a;
                    a = b;
                    b = t;
                    if (s1 > sm) {
                        b.lire(q, s1, lvl);
                        faces += peindre(bb, q, a, b, sm, s1, ligne);
                        t = a;
                        a = b;
                        b = t;
                    }
                    continue;
                }
                b.lire(q, s1, lvl);
                if (q.type == RoutesFichier.CHAUSSEE) {
                    faces += rouler(bb, q, a, b, c.m.t[i], p, s1, neuf, use, lvl);
                } else if (q.type == RoutesFichier.RIVE && q.surface) {
                    if (chaussee(lvl, (a.x + b.x) / 2 - a.nx * MARGE, (a.y + b.y) / 2, (a.z + b.z) / 2 - a.nz * MARGE)) {
                        faces += combler(bb, q, a, b, (float) ((s1 - p) * 16), q.matiere == 1 ? use : neuf, p);
                    }
                } else if (bord(lvl, (a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2, a.nx, a.nz)) {
                    float v1 = (float) ((s1 - p) * 16);
                    int h = (p * 7919 ^ c.m.t[i] * 104729) & 0x7fffffff;
                    if (q.type == RoutesFichier.RIVE) {
                        faces += rive(bb, a, b, v1, ligne);
                        if (troncon != p / 8 || p == p0) {
                            troncon = p / 8;
                            cote = matiereDuBord(q, troncon * 8, lvl);
                        }
                        if (cote != null) faces += accotement(bb, a, b, v1, cote, lvl, (h & 1) == 0);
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

    /** Ligne de peinture, posée sur la chaussée dessinée ; tirets si demandé. */
    private static int peindre(BufferBuilder bb, RoutesFichier.Bande q, Repere a, Repere b, double s0, double s1, TextureAtlasSprite sp) {
        if (q.plein > 0 && (s0 + s1) / 2 % (q.plein + q.creux) > q.plein) return 0;
        double w = q.largeur / 2, ha = a.marge + 0.014, hb = b.marge + 0.014;
        float v0 = (float) ((s0 - Math.floor(s0)) * 16), v1 = v0 + (float) ((s1 - s0) * 16);
        int c = q.type == RoutesFichier.JAUNE ? 0xFFE8B23C : 0xFFFFFFFF;
        plat(bb, a, -w, ha, a, w, ha, b, w, hb, b, -w, hb, sp, 0, v0, 16, v1, a.l0, a.l0, b.l0, b.l0, c);
        return 1;
    }

    /** Ce qui borde la route ici : gravier, sable, neige... s'il y en a dans ces huit mètres, sinon l'herbe ; null : rien à dessiner. */
    private static BlockState matiereDuBord(RoutesFichier.Bande q, int metre, ClientLevel lvl) {
        BlockState herbe = null;
        for (int o = 1; o < 8; o += 3) {
            C.lire(q, Math.min(metre + o, q.longueur), null);
            BlockState s = sol(lvl, C.x + C.nx * 1.15, C.y, C.z + C.nz * 1.15);
            if (s == null) continue;
            if (s.is(Blocks.SNOW_BLOCK)) return BlocsCouches.NEIGE.get().defaultBlockState();
            if (s.is(Blocks.GRASS_BLOCK)) herbe = BlocsCouches.HERBE.get().defaultBlockState();
            if (s.is(BlocsCouches.GRAVIER.get()) || s.is(BlocsCouches.SABLE_TASSE.get()) || s.is(BlocsCouches.SABLE.get()) || s.is(BlocsCouches.NEIGE.get())
                    || s.is(BlocsCouches.TERRE.get()) || s.is(BlocsCouches.ROCHE.get())) return s;
            if (s.is(BlocsCouches.HERBE.get()) || s.is(BlocsCouches.LITIERE.get())) herbe = s;
        }
        return herbe;
    }

    /**
     * Accotement : un mètre de la matière d'à côté, au ras du goudron puis sous le sol. Il couvre les cases de route qui dépassent
     * en dents de scie du bord lisse quand la route est en biais. Construit une fois, comme le reste.
     */
    private static int accotement(BufferBuilder bb, Repere a, Repere b, float v1, BlockState s, ClientLevel lvl, boolean retourne) {
        Minecraft mc = Minecraft.getInstance();
        TextureAtlasSprite sp = mc.getBlockRenderer().getBlockModelShaper().getParticleIcon(s);
        int t = mc.getBlockColors().getColor(s, lvl, POS.set(a.x, a.y, a.z), 0), c = t == -1 ? -1 : 0xFF000000 | t;
        double ha = a.marge - 0.004, hb = b.marge - 0.004;
        float v0 = retourne ? v1 : 0, w1 = retourne ? 0 : v1;                  // un mètre sur deux environ à l'envers : la matière ne se répète pas
        plat(bb, a, 0, ha, a, 0.72, ha, b, 0.72, hb, b, 0, hb, sp, 0, v0, 11.5f, w1, a.l0, a.l0, b.l0, b.l0, c);
        plat(bb, a, 0.72, ha, a, 1.02, -0.09, b, 1.02, -0.09, b, 0.72, hb, sp, 11.5f, v0, 16, w1, a.l0, a.l0, b.l0, b.l0, c);
        return 2;
    }

    /** Un mètre de chaussée : des carrés d'un mètre qui suivent la courbe et la pente, goudron neuf et vieux par grandes reprises
     *  dans le sens de la route. Un carré dont le bloc a été creusé ou recouvert n'est pas dessiné. */
    private static int rouler(BufferBuilder bb, RoutesFichier.Bande q, Repere a, Repere b, int bande, int metre, double s1, TextureAtlasSprite[] neuf,
                              TextureAtlasSprite[] use, ClientLevel lvl) {
        int n = rangs(q), faces = 0;
        double demi = q.largeur / 2, w = q.largeur / n, y = (a.y + b.y) / 2;
        float v = (float) ((s1 - metre) * 16), u = (float) (Math.min(1, w) * 16);
        boolean troncon = hasard(bande, metre / 46, 3) % 100 < (q.matiere == 1 ? 38 : 75);
        for (int i = 0; i < n; i++) {
            double d0 = -demi + i * w, d1 = d0 + w, dm = (d0 + d1) / 2;
            double c = q.jupe && n > 2 ? i == 0 ? w : i == n - 1 ? -w : 0 : 0;    // en ville, le trottoir couvre déjà le bord
            if (!mene(lvl, (a.x + a.nx * dm + b.x + b.nx * dm) / 2, y, (a.z + a.nz * dm + b.z + b.nz * dm) / 2, a.nx * c, a.nz * c)) continue;
            boolean nf = troncon ^ hasard(bande, metre / 9, 11 + i / 3) % 100 < 10;
            int h = hasard(bande, metre, i), t = h % 15;
            TextureAtlasSprite sp = (nf ? neuf : use)[t < 6 ? 0 : t < 11 ? 1 : t < 13 ? 2 : t - 10];
            boolean fu = (h >> 5 & 1) == 0, fv = (h >> 6 & 1) == 0;
            int la0 = i < n / 2 ? a.l0 : a.l1, lb0 = i < n / 2 ? b.l0 : b.l1, la1 = i + 1 <= n / 2 ? a.l0 : a.l1, lb1 = i + 1 <= n / 2 ? b.l0 : b.l1;
            plat(bb, a, d0, travers(a, d0, demi), a, d1, travers(a, d1, demi), b, d1, travers(b, d1, demi), b, d0, travers(b, d0, demi), sp,
                    fu ? 0 : u, fv ? 0 : v, fu ? u : 0, fv ? v : 0, la0, la1, lb1, lb0, -1);
            faces++;
        }
        if (q.jupe && faces > 0) {                                            // l'épaisseur du goudron au-dessus de l'accotement
            TextureAtlasSprite sp = (troncon ? neuf : use)[0];
            plat(bb, a, demi, travers(a, demi, demi), a, demi, -JUPE, b, demi, -JUPE, b, demi, travers(b, demi, demi), sp, 0, 0, 3, v, a.l1, a.l1, b.l1, b.l1, -1);
            plat(bb, b, -demi, travers(b, -demi, demi), b, -demi, -JUPE, a, -demi, -JUPE, a, -demi, travers(a, -demi, demi), sp, 0, v, 3, 0, b.l0, b.l0, a.l0, a.l0, -1);
            faces += 2;
        }
        return faces;
    }

    /** Goudron de l'arrondi d'un carrefour, entre les deux chaussées et sa bordure courbe. */
    private static int combler(BufferBuilder bb, RoutesFichier.Bande q, Repere a, Repere b, float v, TextureAtlasSprite[] sp, int metre) {
        double w = q.largeur, ha = a.marge - 0.012, hb = b.marge - 0.012;
        for (int i = 0; i < 3; i++) {
            double d0 = -w + i * w / 3, d1 = d0 + w / 3;
            plat(bb, a, d0, ha, a, d1, ha, b, d1, hb, b, d0, hb, sp[(metre + i) % 2], 0, 0, 16, v, a.l0, a.l0, b.l0, b.l0, -1);
        }
        plat(bb, a, 0, ha, a, 0, -JUPE, b, 0, -JUPE, b, 0, hb, sp[0], 0, 0, 3, v, a.l0, a.l0, b.l0, b.l0, -1);
        return 4;
    }

    /** Ligne blanche de rive, à 46 cm du bord. */
    private static int rive(BufferBuilder bb, Repere a, Repere b, float v1, TextureAtlasSprite ligne) {
        plat(bb, a, -0.62, a.marge + 0.03, a, -0.46, a.marge + 0.026, b, -0.46, b.marge + 0.026, b, -0.62, b.marge + 0.03, ligne, 0, 0, 16, v1, a.l0, a.l0,
                b.l0, b.l0, -1);
        return 1;
    }

    /** Trottoir : bordure de pierre côté route, dalles qui suivent la courbe, chant côté terrain, bouts fermés. */
    private static int trottoir(BufferBuilder bb, RoutesFichier.Bande q, Repere a, Repere b, double s0, double s1, float v1, TextureAtlasSprite bo,
                                TextureAtlasSprite[] paves, int hasard) {
        double w = q.largeur, ta = a.marge + TROTTOIR, tb = b.marge + TROTTOIR;
        plat(bb, b, 0, tb, b, 0, -JUPE, a, 0, -JUPE, a, 0, ta, bo, 0, v1, 5, 0, b.l0, b.l0, a.l0, a.l0, -1);
        plat(bb, a, 0, ta, a, BORDURE, ta, b, BORDURE, tb, b, 0, tb, bo, 0, 0, 5, v1, a.l0, a.l0, b.l0, b.l0, -1);
        int n = Math.max(1, (int) Math.ceil(w - BORDURE - 0.05));
        double l = (w - BORDURE) / n;
        for (int i = 0; i < n; i++) {
            double d0 = BORDURE + i * l, d1 = d0 + l;
            int la0 = i == 0 ? a.l0 : a.l1, lb0 = i == 0 ? b.l0 : b.l1;
            plat(bb, a, d0, ta, a, d1, ta, b, d1, tb, b, d0, tb, paves[(hasard + i * 3) % paves.length], 0, 0, (float) (Math.min(1, l) * 16), v1, la0, a.l1, b.l1, lb0, -1);
        }
        plat(bb, a, w, ta, a, w, -2 * JUPE, b, w, -2 * JUPE, b, w, tb, bo, 0, 0, 7, v1, a.l1, a.l1, b.l1, b.l1, -1);
        int f = 3 + n;
        if (s0 <= 1e-6 && !q.fermee) {
            plat(bb, a, 0, ta, a, 0, -2 * JUPE, a, w, -2 * JUPE, a, w, ta, bo, 0, 0, 7, 16, a.l0, a.l0, a.l1, a.l1, -1);
            f++;
        }
        if (s1 >= q.longueur - 1e-6 && !q.fermee) {
            plat(bb, b, w, tb, b, w, -2 * JUPE, b, 0, -2 * JUPE, b, 0, tb, bo, 0, 0, 7, 16, b.l1, b.l1, b.l0, b.l0, -1);
            f++;
        }
        return f;
    }

    /** Quadrilatère : quatre coins donnés par un repère, un écart vers la droite et une hauteur au-dessus du tracé.
     *  Texture : u0..u1 en travers (coins 0-1), v0..v1 le long (coins 0-3). */
    private static void plat(BufferBuilder bb, Repere r0, double d0, double h0, Repere r1, double d1, double h1, Repere r2, double d2, double h2,
                             Repere r3, double d3, double h3, TextureAtlasSprite sp, float u0, float v0, float u1, float v1, int l0, int l1, int l2, int l3,
                             int argb) {
        double x0 = r0.x + r0.nx * d0, y0 = r0.y + h0, z0 = r0.z + r0.nz * d0;
        double x1 = r1.x + r1.nx * d1, y1 = r1.y + h1, z1 = r1.z + r1.nz * d1;
        double x2 = r2.x + r2.nx * d2, y2 = r2.y + h2, z2 = r2.z + r2.nz * d2;
        double x3 = r3.x + r3.nx * d3, y3 = r3.y + h3, z3 = r3.z + r3.nz * d3;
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
