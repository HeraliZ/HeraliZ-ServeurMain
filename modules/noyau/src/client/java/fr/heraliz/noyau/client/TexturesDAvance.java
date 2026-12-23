package fr.heraliz.noyau.client;

import java.io.IOException;
import java.util.Iterator;
import java.util.LinkedHashSet;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import javax.annotation.Nullable;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.SimpleTexture;
import net.minecraft.client.renderer.texture.TextureManager;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;

/**
 * Textures décodées d'avance, en fond. Une image hors des atlas (tenue, arme) est lue par Minecraft au moment où elle est
 * dessinée pour la première fois, sur le fil d'affichage : l'image du jeu reste figée 11 à 29 ms pour une tenue
 * (1024 x 1024), jusqu'à 38 ms pour une arme (2048 x 2048), souvent au début d'un combat. Ici, le PNG est décodé sur un fil
 * de fond et seul l'envoi à la carte graphique reste sur le fil d'affichage : une texture à la fois, une par tick au plus,
 * jamais pendant un rechargement des ressources. Chargée, c'est une texture ordinaire du jeu (F3+T compris). Rien à faire
 * quand la file est vide.
 */
public final class TexturesDAvance {
    private TexturesDAvance() {
    }

    /** Demandées, pas encore lues (fil du jeu seulement). */
    private static final Set<ResourceLocation> FILE = new LinkedHashSet<>();
    /** Texture en cours de lecture en fond, et sa lecture (null : aucune). */
    @Nullable
    private static ResourceLocation enCours;
    @Nullable
    private static CompletableFuture<Prete> lecture;

    /** Branche la file (partie client du noyau). */
    static void enregistrer() {
        MinecraftForge.EVENT_BUS.addListener(EventPriority.NORMAL, false, TickEvent.ClientTickEvent.class, TexturesDAvance::tick);
    }

    /** Prépare cette texture dès que possible ; rien si elle est déjà chargée ou demandée. */
    public static void demander(ResourceLocation texture) {
        Minecraft mc = Minecraft.getInstance();
        if (!mc.isSameThread()) {
            mc.execute(() -> demander(texture));
            return;
        }
        if (!texture.equals(enCours) && mc.getTextureManager().getTexture(texture, null) == null) FILE.add(texture);
    }

    private static void tick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END || (lecture == null && FILE.isEmpty())) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.getOverlay() != null) return;
        TextureManager textures = mc.getTextureManager();
        if (lecture != null) {
            if (!lecture.isDone()) return;
            Prete prete = lecture.join();
            ResourceLocation id = enCours;
            lecture = null;
            enCours = null;
            if (prete == null || id == null) return;
            if (textures.getTexture(id, null) == null) textures.register(id, prete);
            else prete.jeter();   // dessinée entre-temps : le jeu l'a déjà lue
            return;
        }
        ResourceManager rm = mc.getResourceManager();
        for (Iterator<ResourceLocation> it = FILE.iterator(); it.hasNext(); ) {
            ResourceLocation id = it.next();
            it.remove();
            if (textures.getTexture(id, null) != null) continue;
            enCours = id;
            lecture = CompletableFuture.supplyAsync(() -> Prete.lire(rm, id), Util.backgroundExecutor()).exceptionally(x -> null);
            return;
        }
    }

    /** Texture ordinaire dont l'image est déjà décodée au premier chargement ; relue sur le disque aux suivants (F3+T). */
    private static final class Prete extends SimpleTexture {
        @Nullable
        private TextureImage image;

        private Prete(ResourceLocation id, TextureImage image) {
            super(id);
            this.image = image;
        }

        /** Lecture et décodage (fil de fond) ; null si l'image manque ou ne se lit pas (le jeu fera comme d'habitude). */
        @Nullable
        static Prete lire(ResourceManager rm, ResourceLocation id) {
            TextureImage i = TextureImage.load(rm, id);
            try {
                i.throwIfError();
            } catch (IOException ex) {
                return null;
            }
            return new Prete(id, i);
        }

        @Override
        protected TextureImage getTextureImage(ResourceManager rm) {
            TextureImage i = image;
            image = null;
            return i != null ? i : super.getTextureImage(rm);
        }

        /** Rend la mémoire de l'image qui ne servira pas. */
        void jeter() {
            if (image != null) image.close();
            image = null;
        }
    }
}
