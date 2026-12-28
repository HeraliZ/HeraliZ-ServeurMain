package com.caracrea.client;

import com.caracrea.CaraCrea;
import com.caracrea.CaraCreaConfig;
import com.caracrea.character.Appearance;
import com.caracrea.character.BodyType;
import com.caracrea.character.FaceState;
import com.caracrea.paint.Canvas;
import com.caracrea.paint.Colors;
import com.caracrea.paint.Rect;
import com.caracrea.paint.SkinLayout;
import com.caracrea.paint.SkinPainter;
import com.caracrea.perso2.Atelier2;
import com.caracrea.perso2.Perso2;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.resources.ResourceLocation;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * The painted textures of every player: the skin (vanilla layout, 256x256:
 * tab list, first-person hands, other mods, cubic body) and the atlas of
 * the 3D body (512x512, only on the GPU, with the high-definition head).
 *
 * <p>Everything is painted on background threads, images included: the
 * render thread only uploads. A burst of changes (a slider dragged in the
 * creator) paints only the latest look. The face is painted in all its
 * states (eyes and mouth shapes) ahead of time, so blinking and talking
 * just upload one of them: no painting ever happens during gameplay. Those
 * states are only prepared for the players close enough to be animated,
 * after every skin around is painted, and freed when they stay away.
 *
 * <p>The atlas of the 3D body is only painted for the players actually drawn
 * in the world (and the creator's preview): a player only seen in the tab
 * list, the voice HUD or a menu gets the skin alone. On a full server (150
 * players online, most of them far away) that saves about 1 MB of video
 * memory and 8 ms of painting per player never met (audit of 20/11).
 *
 * <p>Personnage version 2 (28/12, {@link Atelier2}) : même déroulement, mais l'image du corps est plus fine (1024 points de côté, 512 au-delà
 * de {@code finePlayers} joueurs ou si {@code fineCharacters} est éteint), gardée seulement par la carte graphique avec ses réductions, et le
 * corps a ses propres volumes ({@link Corps2}). Un joueur seulement listé ne reçoit que sa peau à plat, fabriquée en petit. Si le nouveau
 * personnage ne se fabrique pas, l'ancien reprend tout seul ({@link Perso2#enPanne}).
 */
public final class CompositeSkins {
    private static final Map<UUID, Entry> ENTRIES = new HashMap<>();
    /** Players around; the creator preview has its own thread so it always reacts at once. */
    private static final ExecutorService PLAYERS = painter("CaraCrea skin painter");
    private static final ExecutorService PREVIEW = painter("CaraCrea preview painter");
    private static ResourceLocation placeholderSkin;
    private static ResourceLocation placeholderDetail;

    private CompositeSkins() {
    }

    private static ExecutorService painter(String name) {
        return Executors.newSingleThreadExecutor(runnable -> {
            Thread thread = new Thread(runnable, name);
            thread.setDaemon(true);
            thread.setPriority(Thread.MIN_PRIORITY + 1);
            return thread;
        });
    }

    private static final class Entry {
        final UUID uuid;
        final ResourceLocation skinLocation;
        final DynamicTexture skin;
        final ResourceLocation detailLocation;
        final DetailTexture detail;
        /** The latest look asked for; paint jobs for older looks give up. */
        final AtomicInteger wanted = new AtomicInteger();
        Appearance appearance;
        FaceState state = FaceState.NEUTRAL;
        boolean painted;
        /** Whether the 3D body atlas is needed: the player is drawn in the world, or is the creator's preview. */
        boolean detailWanted;
        /** Whether the 3D body atlas holds a painted look (until then the placeholder is drawn). */
        boolean detailPainted;
        /** Whether the face states are needed (the player is close enough to be animated). */
        boolean facesWanted;
        /** Look version whose face states are being painted, 0 if none. */
        int facesPainting;
        /** The face in each state, ready to upload; null until painted. */
        NativeImage[] hdFaces;
        NativeImage[][] flatFaces;
        int shownFace = -1;
        /** Personnage version 2 : son image (créée au premier besoin), son corps prêt à dessiner (null : pas encore, ou personnage d'avant). */
        ResourceLocation image2Location;
        Image2 image2;
        Corps2 corps2;
        /** Dessiné en pleine finesse (compte dans {@code finePlayers}). */
        boolean fin;
        /** Où est le visage sur l'image, pour les bandes animées. */
        int visageX, visageY, visagePx;
        /** Les bandes des yeux (3 états) et de la bouche (8 formes), à chaque niveau de réduction ; null tant qu'elles ne sont pas peintes. */
        NativeImage[][] yeux2;
        NativeImage[][] bouches2;
        Atelier2.Visages bandes;
        int yeuxMontres = FaceState.EYES_OPEN;
        int boucheMontree = FaceState.MOUTH_REST;

        Entry(UUID uuid) {
            this.uuid = uuid;
            Minecraft mc = Minecraft.getInstance();
            skin = new DynamicTexture(Canvas.SKIN_SIZE, Canvas.SKIN_SIZE, false);
            skinLocation = mc.getTextureManager().register("caracrea/skin/" + uuid, skin);
            detail = new DetailTexture(Canvas.DETAIL_SIZE);
            detailLocation = new ResourceLocation(CaraCrea.MOD_ID, "detail/" + uuid);
            mc.getTextureManager().register(detailLocation, detail);
        }

        boolean wants(int version) {
            return ENTRIES.get(uuid) == this && wanted.get() == version;
        }

        void closeFaces() {
            if (hdFaces != null) {
                for (NativeImage image : hdFaces) {
                    image.close();
                }
            }
            if (flatFaces != null) {
                for (NativeImage[] regions : flatFaces) {
                    for (NativeImage image : regions) {
                        image.close();
                    }
                }
            }
            hdFaces = null;
            flatFaces = null;
            shownFace = -1;
            fermer(yeux2);
            fermer(bouches2);
            yeux2 = null;
            bouches2 = null;
            bandes = null;
            yeuxMontres = FaceState.EYES_OPEN;
            boucheMontree = FaceState.MOUTH_REST;
        }

        Image2 image2() {
            if (image2 == null) {
                image2 = new Image2();
                image2Location = new ResourceLocation(CaraCrea.MOD_ID, "perso2/" + uuid);
                Minecraft.getInstance().getTextureManager().register(image2Location, image2);
            }
            return image2;
        }
    }

    private static void fermer(NativeImage[][] images) {
        if (images != null) {
            for (NativeImage[] niveaux : images) {
                for (NativeImage image : niveaux) {
                    image.close();
                }
            }
        }
    }

    /** Le nouveau personnage sert : demandé dans les réglages, et il se fabrique. */
    /** Le personnage du 28/12 est en service (réglage, et sa recette lue sans panne) : sinon, l'ancien personnage et l'ancien créateur. */
    public static boolean nouveau() {
        return CaraCreaConfig.CLIENT.newCharacter.get() && Perso2.disponible();
    }

    /** Côté de l'image du corps d'un joueur : pleine finesse pour soi, l'aperçu et les premiers joueurs rencontrés, légère ensuite. */
    private static int taille(Entry entry) {
        if (!CaraCreaConfig.CLIENT.fineCharacters.get()) {
            entry.fin = false;
            return 512;
        }
        Minecraft mc = Minecraft.getInstance();
        if (ClientAppearances.isPreview(entry.uuid) || mc.player != null && mc.player.getUUID().equals(entry.uuid)) {
            return 1024;
        }
        if (!entry.fin) {
            int fins = 0;
            for (Entry autre : ENTRIES.values()) {
                if (autre.fin) {
                    fins++;
                }
            }
            entry.fin = fins < CaraCreaConfig.CLIENT.finePlayers.get();
        }
        return entry.fin ? 1024 : 512;
    }

    /**
     * Le corps version 2 d'un joueur dessiné dans le monde, ou null : pas encore peint (le corps d'avant est alors dessiné en gris, comme
     * toujours, le temps d'une ou deux images) ou personnage d'avant.
     */
    public static Corps2 corps2(UUID uuid) {
        if (uuid == null || !RenderSystem.isOnRenderThread()) {
            return null;
        }
        Entry entry = entry(uuid, true);
        return entry.detailPainted ? entry.corps2 : null;
    }

    /**
     * The entry of a player, created (and painted) on first use. {@code detail}: the caller draws the 3D body, whose
     * atlas is then painted too (once wanted, it stays wanted for as long as the entry lives).
     */
    private static Entry entry(UUID uuid, boolean detail) {
        Entry entry = ENTRIES.get(uuid);
        if (entry == null) {
            entry = new Entry(uuid);
            entry.appearance = ClientAppearances.resolve(uuid);
            entry.detailWanted = detail || ClientAppearances.isPreview(uuid);
            ENTRIES.put(uuid, entry);
            schedule(entry);
        } else if (detail && !entry.detailWanted) {
            // listed (tab list, voice HUD, a menu) before being met in the world: only the atlas is left to paint
            entry.detailWanted = true;
            scheduleDetail(entry);
        }
        return entry;
    }

    /** The skin texture of a player (vanilla layout; a placeholder until painted). */
    public static ResourceLocation skinFor(UUID uuid) {
        if (uuid == null || !RenderSystem.isOnRenderThread()) {
            return placeholderSkin();
        }
        Entry entry = entry(uuid, false);
        return entry.painted ? entry.skinLocation : placeholderSkin();
    }

    /** The atlas of a player's 3D body (a placeholder until painted). Only called for players drawn in the world. */
    public static ResourceLocation detailFor(UUID uuid) {
        if (uuid == null || !RenderSystem.isOnRenderThread()) {
            return placeholderDetail();
        }
        Entry entry = entry(uuid, true);
        return entry.detailPainted ? entry.detailLocation : placeholderDetail();
    }

    private static ExecutorService executor(Entry entry) {
        return ClientAppearances.isPreview(entry.uuid) ? PREVIEW : PLAYERS;
    }

    /**
     * Paints the entry's look in the background (the 3D body atlas only if it is wanted); its face states follow if
     * they are wanted.
     */
    private static void schedule(Entry entry) {
        int version = entry.wanted.incrementAndGet();
        Appearance appearance = entry.appearance;
        boolean withDetail = entry.detailWanted;
        Minecraft mc = Minecraft.getInstance();
        if (nouveau()) {
            fabriquer(entry, version, appearance, withDetail ? taille(entry) : 256);
            return;
        }
        executor(entry).execute(() -> {
            if (entry.wanted.get() != version) {
                return; // a newer look is already waiting
            }
            try {
                NativeImage skin = toImage(SkinPainter.paintSkin(appearance, FaceState.NEUTRAL).pixels(), Canvas.SKIN_SIZE,
                        Canvas.SKIN_SIZE);
                NativeImage detail = withDetail ? toImage(SkinPainter.paintDetail(appearance, FaceState.NEUTRAL).pixels(),
                        Canvas.DETAIL_SIZE, Canvas.DETAIL_SIZE) : null;
                mc.execute(() -> {
                    if (!entry.wants(version)) {
                        skin.close();
                        if (detail != null) {
                            detail.close();
                        }
                        return;
                    }
                    entry.skin.setPixels(skin);
                    entry.skin.upload();
                    entry.corps2 = null;
                    if (detail != null) {
                        entry.detail.upload(detail);
                        entry.detailPainted = true;
                    }
                    entry.closeFaces();
                    entry.facesPainting = 0;
                    entry.shownFace = SkinPainter.index(FaceState.NEUTRAL);
                    entry.painted = true;
                    if (entry.facesWanted) {
                        scheduleFaces(entry);
                    }
                });
            } catch (RuntimeException e) {
                CaraCrea.LOGGER.error("Could not paint {}", appearance, e);
            }
        });
    }

    /**
     * Personnage version 2 : fabrique en arrière-plan la peau à plat et, si {@code taille} vaut 512 ou 1024, l'image et les volumes du corps
     * ({@code taille} 256 : un joueur seulement listé, sa peau seule, en petit). Un échec fait revenir au personnage d'avant.
     */
    private static void fabriquer(Entry entry, int version, Appearance appearance, int taille) {
        Minecraft mc = Minecraft.getInstance();
        boolean corps = taille > 256;
        executor(entry).execute(() -> {
            if (entry.wanted.get() != version) {
                return;
            }
            try {
                Atelier2.Resultat res = Atelier2.fabriquer(appearance, taille);
                if (res == null) {
                    throw new IllegalStateException("personnage version 2 absent");
                }
                NativeImage skin = toImage(res.peau, Canvas.SKIN_SIZE, Canvas.SKIN_SIZE);
                NativeImage image = corps ? toImage(res.atlas, taille, taille) : null;
                res.atlas = null;
                res.peau = null;
                mc.execute(() -> {
                    if (!entry.wants(version)) {
                        skin.close();
                        if (image != null) {
                            image.close();
                        }
                        return;
                    }
                    entry.skin.setPixels(skin);
                    entry.skin.upload();
                    if (image != null) {
                        entry.image2().envoyer(image);
                        entry.corps2 = new Corps2(res.maille, entry.image2Location);
                        entry.visageX = res.visageX;
                        entry.visageY = res.visageY;
                        entry.visagePx = res.visagePx;
                        entry.detailPainted = true;
                    }
                    entry.closeFaces();
                    entry.facesPainting = 0;
                    entry.shownFace = SkinPainter.index(FaceState.NEUTRAL);
                    entry.painted = true;
                    if (entry.facesWanted) {
                        scheduleFaces(entry);
                    }
                    CaraCrea.LOGGER.debug("Personnage fabrique en {} ms ({} points de cote, {} faces)", res.micros / 1000, taille, res.maille.nombre);
                });
            } catch (RuntimeException | LinkageError | OutOfMemoryError e) {
                Perso2.enPanne(e);
                mc.execute(() -> {
                    if (entry.wants(version)) {
                        schedule(entry);      // avec le personnage d'avant
                    }
                });
            }
        });
    }

    /**
     * Paints only the 3D body atlas of the entry's current look (its skin is painted or on its way): a player first
     * listed, now drawn in the world. Queued behind the paint job of that look, if one is waiting; a newer look
     * makes it give up (that look's own job paints the atlas, now wanted).
     */
    private static void scheduleDetail(Entry entry) {
        if (nouveau()) {
            schedule(entry);    // personnage version 2 : la peau était fabriquée en petit, tout est refait à la bonne taille
            return;
        }
        int version = entry.wanted.get();
        Appearance appearance = entry.appearance;
        Minecraft mc = Minecraft.getInstance();
        executor(entry).execute(() -> {
            if (entry.wanted.get() != version) {
                return;
            }
            try {
                NativeImage detail = toImage(SkinPainter.paintDetail(appearance, FaceState.NEUTRAL).pixels(), Canvas.DETAIL_SIZE,
                        Canvas.DETAIL_SIZE);
                mc.execute(() -> {
                    if (!entry.wants(version)) {
                        detail.close();
                        return;
                    }
                    entry.detail.upload(detail);
                    entry.detailPainted = true;
                    // the atlas was painted with the resting face: the face shown on the skin goes on the 3D head too
                    int index = entry.shownFace;
                    if (entry.hdFaces != null && index >= 0 && index != SkinPainter.index(FaceState.NEUTRAL)) {
                        Rect hd = SkinPainter.hdFaceRect();
                        entry.detail.uploadRegion(entry.hdFaces[index], hd.x(), hd.y());
                    }
                });
            } catch (RuntimeException e) {
                CaraCrea.LOGGER.error("Could not paint the body of {}", appearance, e);
            }
        });
    }

    /**
     * Paints the face states of the entry's current look in the background. Queued behind the
     * textures already waiting, so players arriving together all get their skin first.
     */
    private static void scheduleFaces(Entry entry) {
        int version = entry.wanted.get();
        if (entry.facesPainting == version || entry.hdFaces != null || entry.yeux2 != null) {
            return;
        }
        entry.facesPainting = version;
        Appearance appearance = entry.appearance;
        Minecraft mc = Minecraft.getInstance();
        if (entry.corps2 != null) {
            bandes(entry, version, appearance);
            return;
        }
        if (nouveau()) {
            entry.facesPainting = 0;     // personnage version 2 pas encore dessiné dans le monde : pas de visage à animer
            return;
        }
        executor(entry).execute(() -> {
            if (entry.wanted.get() != version) {
                return;
            }
            try {
                long start = System.nanoTime();
                SkinPainter.FaceVariants faces = SkinPainter.paintFaceVariants(appearance);
                NativeImage[] hd = new NativeImage[SkinPainter.FACE_STATES];
                NativeImage[][] flat = new NativeImage[SkinPainter.FACE_STATES][];
                Rect hdRect = SkinPainter.hdFaceRect();
                Rect[] regions = SkinPainter.faceRegions();
                for (int i = 0; i < hd.length; i++) {
                    hd[i] = toImage(faces.hd()[i], hdRect.w(), hdRect.h());
                    flat[i] = new NativeImage[regions.length];
                    for (int r = 0; r < regions.length; r++) {
                        flat[i][r] = toImage(faces.flat()[i][r], regions[r].w(), regions[r].h());
                    }
                }
                long micros = (System.nanoTime() - start) / 1000;
                mc.execute(() -> {
                    if (entry.facesPainting == version) {
                        entry.facesPainting = 0;
                    }
                    if (!entry.wants(version) || !entry.facesWanted) {
                        close(hd, flat);
                        return;
                    }
                    entry.closeFaces();
                    entry.shownFace = SkinPainter.index(FaceState.NEUTRAL);
                    entry.hdFaces = hd;
                    entry.flatFaces = flat;
                    showFace(entry);
                    CaraCrea.LOGGER.debug("Painted the face states of a character in {} us", micros);
                });
            } catch (RuntimeException e) {
                CaraCrea.LOGGER.error("Could not paint the faces of {}", appearance, e);
            }
        });
    }

    /** Personnage version 2 : peint en arrière-plan les bandes des yeux et de la bouche dans tous leurs états. */
    private static void bandes(Entry entry, int version, Appearance appearance) {
        Minecraft mc = Minecraft.getInstance();
        Atelier2.Resultat ou = new Atelier2.Resultat();
        ou.visageX = entry.visageX;
        ou.visageY = entry.visageY;
        ou.visagePx = entry.visagePx;
        executor(entry).execute(() -> {
            if (entry.wanted.get() != version) {
                return;
            }
            try {
                Atelier2.Visages v = Atelier2.visages(appearance, ou);
                if (v == null) {
                    return;
                }
                NativeImage[][] yeux = images(v.yeux, v.yeuxW, v.yeuxH);
                NativeImage[][] bouches = images(v.bouches, v.boucheW, v.boucheH);
                mc.execute(() -> {
                    if (entry.facesPainting == version) {
                        entry.facesPainting = 0;
                    }
                    if (!entry.wants(version) || !entry.facesWanted || entry.corps2 == null) {
                        fermer(yeux);
                        fermer(bouches);
                        return;
                    }
                    entry.closeFaces();
                    entry.yeux2 = yeux;
                    entry.bouches2 = bouches;
                    entry.bandes = v;
                    showFace(entry);
                });
            } catch (RuntimeException e) {
                CaraCrea.LOGGER.error("Could not paint the faces of {}", appearance, e);
            }
        });
    }

    private static NativeImage[][] images(int[][][] points, int w, int h) {
        NativeImage[][] images = new NativeImage[points.length][];
        for (int i = 0; i < points.length; i++) {
            images[i] = new NativeImage[points[i].length];
            for (int n = 0; n < points[i].length; n++) {
                images[i][n] = toImage(points[i][n], Math.max(1, w >> n), Math.max(1, h >> n));
            }
        }
        return images;
    }

    private static NativeImage toImage(int[] pixels, int width, int height) {
        NativeImage image = new NativeImage(width, height, false);
        for (int y = 0; y < height; y++) {
            for (int x = 0; x < width; x++) {
                image.setPixelRGBA(x, y, Colors.toAbgr(pixels[y * width + x]));
            }
        }
        return image;
    }

    private static void close(NativeImage[] hd, NativeImage[][] flat) {
        for (NativeImage image : hd) {
            image.close();
        }
        for (NativeImage[] regions : flat) {
            for (NativeImage image : regions) {
                image.close();
            }
        }
    }

    /** Uploads the face matching the entry's state, if it is not shown yet (a few kilobytes, no painting). */
    private static void showFace(Entry entry) {
        if (entry.corps2 != null) {
            // personnage version 2 : deux petites bandes de l'image, à chaque niveau de réduction
            Atelier2.Visages v = entry.bandes;
            if (!entry.painted || v == null) {
                return;
            }
            int yeux = Math.max(0, Math.min(2, entry.state.eyes()));
            int bouche = Math.max(0, Math.min(7, entry.state.mouth()));
            if (yeux != entry.yeuxMontres) {
                for (int n = 0; n < entry.yeux2[yeux].length && n <= Image2.NIVEAUX; n++) {
                    entry.image2.envoyerBande(entry.yeux2[yeux][n], n, v.yeuxX >> n, v.yeuxY >> n);
                }
                entry.yeuxMontres = yeux;
            }
            if (bouche != entry.boucheMontree) {
                for (int n = 0; n < entry.bouches2[bouche].length && n <= Image2.NIVEAUX; n++) {
                    entry.image2.envoyerBande(entry.bouches2[bouche][n], n, v.boucheX >> n, v.boucheY >> n);
                }
                entry.boucheMontree = bouche;
            }
            return;
        }
        int index = SkinPainter.index(entry.state);
        if (!entry.painted || entry.hdFaces == null || index == entry.shownFace) {
            return;
        }
        Rect hd = SkinPainter.hdFaceRect();
        entry.detail.uploadRegion(entry.hdFaces[index], hd.x(), hd.y());
        Rect[] regions = SkinPainter.faceRegions();
        entry.skin.bind();
        for (int r = 0; r < regions.length; r++) {
            NativeImage image = entry.flatFaces[index][r];
            image.upload(0, regions[r].x(), regions[r].y(), 0, 0, image.getWidth(), image.getHeight(), false, false, false, false);
        }
        entry.shownFace = index;
    }

    /** The player is close enough to be animated: get their face states ready (cheap when they are). */
    public static void wantFaces(UUID uuid) {
        Entry entry = ENTRIES.get(uuid);
        if (entry == null || entry.facesWanted) {
            return;
        }
        entry.facesWanted = true;
        if (entry.painted) {
            scheduleFaces(entry);
        }
    }

    /** The player has stayed out of animation range: show the resting face and free the states. */
    public static void dropFaces(UUID uuid) {
        Entry entry = ENTRIES.get(uuid);
        if (entry == null || !entry.facesWanted) {
            return;
        }
        entry.state = FaceState.NEUTRAL;
        showFace(entry);
        entry.facesWanted = false;
        entry.facesPainting = 0;
        entry.closeFaces();
        entry.shownFace = SkinPainter.index(FaceState.NEUTRAL);
    }

    /** Changes the blink / mouth state of a player. */
    public static void setFaceState(UUID uuid, FaceState state) {
        Entry entry = ENTRIES.get(uuid);
        if (entry == null || entry.state.equals(state)) {
            return;
        }
        entry.state = state;
        showFace(entry);
    }

    /** Whether a player's textures are painted (the creator waits for this instead of showing the grey placeholder). */
    public static boolean isPainted(UUID uuid) {
        if (uuid == null || !RenderSystem.isOnRenderThread()) {
            return false;
        }
        Entry entry = entry(uuid, false);
        return entry.painted && (!entry.detailWanted || entry.detailPainted);
    }

    /** Current face state of a player, if their skin exists. */
    public static FaceState faceState(UUID uuid) {
        Entry entry = ENTRIES.get(uuid);
        return entry == null ? FaceState.NEUTRAL : entry.state;
    }

    private static ResourceLocation placeholderSkin() {
        if (placeholderSkin == null) {
            NativeImage image = new NativeImage(Canvas.SKIN_SIZE, Canvas.SKIN_SIZE, true);
            int grey = Colors.toAbgr(Colors.rgb(96, 92, 88));
            for (SkinLayout.Part part : SkinLayout.Part.VALUES) {
                if (!part.outer) {
                    Rect r = SkinLayout.bounds(part, BodyType.MALE);
                    for (int y = r.y(); y < r.y1(); y++) {
                        for (int x = r.x(); x < r.x1(); x++) {
                            image.setPixelRGBA(x, y, grey);
                        }
                    }
                }
            }
            placeholderSkin = Minecraft.getInstance().getTextureManager().register("caracrea/placeholder", new DynamicTexture(image));
        }
        return placeholderSkin;
    }

    private static ResourceLocation placeholderDetail() {
        if (placeholderDetail == null) {
            // Plain grey everywhere: a neutral silhouette for the frame or two before painting.
            NativeImage image = new NativeImage(16, 16, false);
            image.fillRect(0, 0, 16, 16, Colors.toAbgr(Colors.rgb(96, 92, 88)));
            placeholderDetail = Minecraft.getInstance().getTextureManager().register("caracrea/placeholder_detail", new DynamicTexture(image));
        }
        return placeholderDetail;
    }

    /** The appearance of a player changed: repaint in the background (the old look stays until then). */
    public static void invalidate(UUID uuid) {
        Entry entry = ENTRIES.get(uuid);
        if (entry == null) {
            return;
        }
        if (RenderSystem.isOnRenderThread()) {
            entry.appearance = ClientAppearances.resolve(uuid);
            schedule(entry);
        } else {
            Minecraft.getInstance().execute(() -> {
                if (ENTRIES.get(uuid) == entry) {
                    entry.appearance = ClientAppearances.resolve(uuid);
                    schedule(entry);
                }
            });
        }
    }

    public static void release(UUID uuid) {
        Entry entry = ENTRIES.remove(uuid);
        if (entry != null) {
            entry.wanted.incrementAndGet();
            entry.closeFaces();
            Minecraft.getInstance().getTextureManager().release(entry.skinLocation);
            Minecraft.getInstance().getTextureManager().release(entry.detailLocation);
            if (entry.image2Location != null) {
                Minecraft.getInstance().getTextureManager().release(entry.image2Location);
            }
        }
    }

    /** Frees the textures of players who left; called every few seconds. */
    public static void retainOnly(Set<UUID> present) {
        List<UUID> gone = new ArrayList<>();
        for (UUID uuid : ENTRIES.keySet()) {
            if (!present.contains(uuid) && !ClientAppearances.isPreview(uuid)) {
                gone.add(uuid);
            }
        }
        gone.forEach(CompositeSkins::release);
    }

    public static void clear() {
        for (UUID uuid : new ArrayList<>(ENTRIES.keySet())) {
            release(uuid);
        }
    }

    public static int count() {
        return ENTRIES.size();
    }
}
