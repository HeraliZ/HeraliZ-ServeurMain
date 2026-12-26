package fr.heralisz.utils.ambiance;

import fr.heraliz.decors.BlocsCouches;
import fr.heraliz.decors.bloc.Arbre;
import fr.heralisz.utils.HeraliszUtils;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import me.jellysquid.mods.sodium.client.model.quad.BakedQuadView;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.BushBlock;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.TextureStitchEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Faces sans trou rangées avec le terrain plein (26/12, images par seconde). Un arbre ou un meuble dont UNE face est trouée (feuille, grille) est dessiné en entier
 * dans la passe des images trouées : la carte graphique y essaie chaque point avant de savoir s'il compte, même sur un tronc. Ici, à la construction d'un morceau de
 * carte, chaque face dont le bout d'image n'a aucun trou passe dans la passe pleine : dessinée d'abord, sans essai, elle cache d'office ce qu'il y a derrière elle.
 * Mêmes sommets, même image, mêmes couleurs ; rien à calculer ensuite. Interrupteur : {@code faces_pleines} de heraliz_affichage-server.toml, {@code /lumiere pleines}.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID, value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.MOD)
public final class FacesPleines {
    private FacesPleines() {}

    /** Demandé par {@link Rendu} ; changer refait les morceaux de carte. */
    static volatile boolean actif = true;

    /** Trous d'une image : nombre de points troués au-dessus et à gauche de chaque coin (compte de n'importe quel rectangle en quatre lectures). */
    private static final class Trous {
        static final Trous AUCUN = new Trous(0, 0, null);
        final int l, h;
        final int[] sommes;

        Trous(int l, int h, int[] sommes) {
            this.l = l;
            this.h = h;
            this.sommes = sommes;
        }

        boolean dans(int x0, int y0, int x1, int y1) {
            int n = l + 1;
            return sommes[y1 * n + x1] - sommes[y0 * n + x1] - sommes[y1 * n + x0] + sommes[y0 * n + x0] != 0;
        }
    }

    private static final Map<TextureAtlasSprite, Trous> IMAGES = new ConcurrentHashMap<>();
    /** Embeddium ne dessine pas un point sous 0,1 d'opacité ; au-dessus, il le peint en entier : pas un trou. */
    private static final int SEUIL = 26;
    private static final ResourceLocation PHOTOS = new ResourceLocation("heraliz_noyau", "block/photos");

    /** Grande texture refaite : les images d'avant n'existent plus. */
    @SubscribeEvent
    public static void textures(TextureStitchEvent.Post e) {
        IMAGES.clear();
    }

    /** Cette face, d'une passe trouée, peut-elle aller avec le terrain plein ? Fils de construction de la carte. */
    public static boolean pleine(BlockState etat, BakedQuadView q) {
        if (!actif) return false;
        Block b = etat.getBlock();
        // ce que le vent balance reste avec les images trouées : seule leur passe sait plier (FacesTerrain)
        if (b instanceof LeavesBlock || b instanceof BushBlock || b instanceof Arbre && q.hasColor() || b == BlocsCouches.TOUFFE.get()) return false;
        return sansTrou(q);
    }

    /** Le bout d'image de cette face n'a aucun trou, même vu de loin. */
    static boolean sansTrou(BakedQuadView q) {
        TextureAtlasSprite s = q.getSprite();
        if (s == null) return false;
        Trous t = IMAGES.get(s);
        if (t == null) IMAGES.put(s, t = lire(s));
        if (t == Trous.AUCUN) return true;
        float u0 = Float.MAX_VALUE, v0 = Float.MAX_VALUE, u1 = -Float.MAX_VALUE, v1 = -Float.MAX_VALUE;
        for (int i = 0; i < 4; i++) {
            float u = q.getTexU(i), v = q.getTexV(i);
            u0 = Math.min(u0, u);
            u1 = Math.max(u1, u);
            v0 = Math.min(v0, v);
            v1 = Math.max(v1, v);
        }
        if (t.sommes == null) return false;
        // vue de loin, la carte graphique lit des versions réduites de l'image : le rectangle est élargi à leurs points
        int pas = 1 << Minecraft.getInstance().options.mipmapLevels().get();
        float ku = t.l / (s.getU1() - s.getU0()), kv = t.h / (s.getV1() - s.getV0());
        int x0 = bas((u0 - s.getU0()) * ku + 0.01f, pas), y0 = bas((v0 - s.getV0()) * kv + 0.01f, pas);
        int x1 = haut((u1 - s.getU0()) * ku - 0.01f, pas, t.l), y1 = haut((v1 - s.getV0()) * kv - 0.01f, pas, t.h);
        return x1 > x0 && y1 > y0 && !t.dans(x0, y0, x1, y1);
    }

    private static int bas(float v, int pas) {
        return Math.max(0, (int) Math.floor(v) / pas * pas);
    }

    private static int haut(float v, int pas, int max) {
        return Math.min(max, ((int) Math.ceil(v) + pas - 1) / pas * pas);
    }

    /** Une image, une fois. Animée : pleine seulement si toutes ses images le sont (l'essai par rectangle ne vaudrait que pour la première). */
    private static Trous lire(TextureAtlasSprite s) {
        int l = s.contents().width(), h = s.contents().height(), n = l + 1, total = 0;
        // photos des meubles vus de loin (Legers) : envoyées à la carte graphique après coup, l'image d'origine n'en dit rien ; déjà rangées, pleines d'un côté, trouées de l'autre
        if (s.contents().name().equals(PHOTOS)) return new Trous(l, h, null);
        try {
            int[] images = s.contents().getUniqueFrames().toArray();
            int[] t = new int[n * (h + 1)];
            for (int i : images) {
                for (int y = 0; y < h; y++) {
                    int ligne = 0;
                    for (int x = 0; x < l; x++) {
                        if ((s.getPixelRGBA(i, x, y) >>> 24) < SEUIL) {
                            ligne++;
                            total++;
                        }
                        if (images.length == 1) t[(y + 1) * n + x + 1] = t[y * n + x + 1] + ligne;
                    }
                }
            }
            return total == 0 ? Trous.AUCUN : new Trous(l, h, images.length == 1 ? t : null);
        } catch (RuntimeException ex) {
            return new Trous(l, h, null);                                // illisible : reste avec les images trouées
        }
    }
}
