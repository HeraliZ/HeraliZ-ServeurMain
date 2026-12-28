package fr.heraliz.quetes.client;

import com.caracrea.character.Appearance;
import com.caracrea.character.AppearanceCodec;
import com.caracrea.client.ClientAppearances;
import com.caracrea.client.CompositeSkins;
import com.caracrea.client.Corps2;
import com.caracrea.client.Pnj2;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.renderer.MultiBufferSource;
import com.mojang.logging.LogUtils;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import org.slf4j.Logger;

import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.Map;
import java.util.UUID;

/**
 * Lien souple avec CaraCrea (classe chargée seulement si le mod est là) : le skin peint d'une apparence de PNJ. Comme les
 * cadavres de HeraliZ Utils, on passe par les « aperçus » du créateur de personnage : une clé par apparence, partagée par
 * tous les PNJ qui la portent. CaraCrea peint en arrière-plan ; d'ici là, sa peau d'attente.
 */
final class CaraCreaPnj {
    private static final Logger LOG = LogUtils.getLogger();
    /** Apparences déjà confiées à CaraCrea (quelques PNJ au plus : jamais libérées avant de quitter le serveur). */
    private static final Map<CompoundTag, UUID> CLES = new HashMap<>();
    /**
     * Clé par objet même (l'étiquette des données synchronisées du PNJ, de la radio) : appelé plusieurs fois par image et
     * par PNJ, sans recalculer à chaque fois l'empreinte de toute l'étiquette NBT (HashMap.get). Vidé au-delà de
     * {@link #VUES_MAX} (les étiquettes remplacées par une mise à jour n'y restent pas).
     */
    private static final Map<CompoundTag, UUID> VUES = new IdentityHashMap<>();
    private static final int VUES_MAX = 64;
    private static boolean casse;

    private CaraCreaPnj() {
    }

    /** Skin peint de l'apparence, ou null (illisible, ou lien avec CaraCrea coupé). */
    static ResourceLocation texture(CompoundTag apparence) {
        if (casse) return null;
        try {
            UUID cle = VUES.get(apparence);
            if (cle == null) cle = CLES.get(apparence);
            if (cle == null) {
                Appearance a = AppearanceCodec.fromNbt(apparence);
                if (a == null) return null;
                cle = UUID.nameUUIDFromBytes(("heraliz_quetes:pnj:" + apparence).getBytes(StandardCharsets.UTF_8));
                ClientAppearances.setPreview(cle, a);
                CLES.put(apparence.copy(), cle);
            }
            if (VUES.size() >= VUES_MAX) VUES.clear();
            VUES.put(apparence, cle);
            return CompositeSkins.skinFor(cle);
        } catch (LinkageError | RuntimeException e) {
            casse = true;
            LOG.warn("[heraliz_quetes] lien avec CaraCrea coupé (skin des fichiers) : {}", e.toString());
            return null;
        }
    }

    /**
     * Le corps en volumes du PNJ (nouveau personnage du 28/12) : celui écrit pour lui (Varga, Mila, le Guide), sinon celui de son
     * apparence ; null tant qu'il n'est pas fabriqué (une seconde, en arrière-plan) ou si CaraCrea garde l'ancien personnage.
     */
    private static Corps2 corps(String id, CompoundTag apparence) {
        if (casse) return null;
        try {
            if (Gestes.connu(id)) {
                Corps2 propre = Pnj2.corps(id);
                if (propre != null) return propre;
            }
            if (apparence.isEmpty() || texture(apparence) == null) return null;
            UUID cle = VUES.get(apparence);
            return cle == null ? null : CompositeSkins.corps2(cle);
        } catch (LinkageError | RuntimeException e) {
            casse = true;
            LOG.warn("[heraliz_quetes] lien avec CaraCrea coupé (corps des PNJ) : {}", e.toString());
            return null;
        }
    }

    /** Le corps en volumes est prêt : le modèle de Minecraft n'a plus à être montré. */
    static boolean pret(String id, CompoundTag apparence) {
        return corps(id, apparence) != null;
    }

    /** Dessine le corps en volumes sur les os du modèle. {@code objets}, {@code mains} : voir {@link Gestes.Etat}. */
    static void dessiner(String id, CompoundTag apparence, PoseStack ps, MultiBufferSource buf, HumanoidModel<?> os, int lumiere, int voile, int objets, int mains) {
        Corps2 corps = corps(id, apparence);
        if (corps == null) return;
        try {
            int cachees = ((objets & Gestes.OBJET_A) == 0 ? Pnj2.OBJET_A : 0) | ((objets & Gestes.OBJET_B) == 0 ? Pnj2.OBJET_B : 0);
            corps.dessiner(ps, buf, os, lumiere, voile, 1F, Gestes.connu(id) ? cachees : 0, mains);
        } catch (LinkageError | RuntimeException e) {
            casse = true;
            LOG.warn("[heraliz_quetes] lien avec CaraCrea coupé (dessin des PNJ) : {}", e.toString());
        }
    }

    /** En quittant le serveur : rend les aperçus à CaraCrea. */
    static void toutLiberer() {
        if (!casse) {
            try {
                for (UUID cle : CLES.values()) ClientAppearances.removePreview(cle);
                Pnj2.liberer();
            } catch (LinkageError | RuntimeException e) {
                casse = true;
            }
        }
        CLES.clear();
        VUES.clear();
    }
}
