package fr.heraliz.noyau.client;

import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.noyau.HeralizNoyau;
import fr.heraliz.noyau.client.mixin.EtatNomAcces;
import fr.heraliz.noyau.client.mixin.TamponsAcces;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.IEventBus;
import org.lwjgl.opengl.GL11;

/**
 * Envois à la carte graphique regroupés (24/12, foule). Pendant le dessin des entités, Minecraft envoie un paquet à chaque changement d'image : la peau,
 * une pièce d'armure, un nom, puis on recommence au joueur suivant. Soixante joueurs : des centaines de paquets, et c'est leur nombre, pas leur taille, qui
 * occupe le processeur. Ici, les rendus qui se partagent une image (tenues, noms, ombres) gardent leur tampon ouvert jusqu'à la fin des entités, comme
 * Minecraft le fait déjà pour les coffres et les reflets d'enchantement : un paquet par image pour toute la foule. Mêmes sommets, même programme.
 * <p>
 * Les corps des joueurs attendent aussi, après les tenues : ce qu'une armure recouvre n'est plus peint. Avec les entités rangées de la plus proche à la plus
 * lointaine ({@link EntitesTriees}), une foule ne se repeint plus cinq fois l'une sur l'autre.
 * <p>
 * Rien ne s'y confie tout seul : seuls passent ici ceux qui appellent {@link #tampon} (et les corps, les noms et les ombres). Un rendu plein peut attendre
 * sans changer l'image, la profondeur range les points ; un calque posé exactement sur un autre (métier d'un villageois, robe d'un cheval) ne le peut pas, il
 * doit suivre sa base. Ce qui flotte sans profondeur (flamme d'un tir, trait d'une balle, yeux qui luisent) fait partir d'abord ce qui attendait : l'armure
 * de derrière ne vient jamais le recouvrir. Fil de rendu seulement.
 */
public final class EnvoisGroupes {
    /** Ordre d'envoi : rendus pleins, corps des joueurs, ombres au sol, verre, lueurs, puis les noms (à travers les murs, puis nets). */
    public static final int PLEIN = 0, CORPS = 1, OMBRE = 2, VERRE = 3, LUEUR = 4, NOM_A_TRAVERS = 5, NOM = 6;
    private static final int RANGS = 7;
    /** Images des corps modelés (module voix), une par joueur. */
    private static final String IMAGE_CORPS = "caracrea:detail/";
    /** Faux : un envoi par changement d'image, comme Minecraft (HeraliZ Capture mesure la différence). */
    public static boolean actifs = false;   // éteint jusqu'à la lecture de ci_foule_groupes

    /** Un rendu regroupé ; il garde son tampon tant qu'on le voit ({@link #ranger}). */
    private static final class Lot {
        private final RenderType type;
        private final boolean corps;
        private BufferBuilder tampon;
        private int rang, passage = -1;

        private Lot(RenderType type, boolean corps) {
            this.type = type;
            this.corps = corps;
        }
    }

    /** Rendus déjà vus. */
    private static final Map<RenderType, Lot> LOTS = new IdentityHashMap<>();
    /** Tampons libres : les petits (un corps, 48 Ko) et ceux qui servent à toute la foule (400 Ko). Minecraft les agrandit ensuite de 2 Mo d'un coup. */
    private static final ArrayDeque<BufferBuilder> PETITS = new ArrayDeque<>(), GRANDS = new ArrayDeque<>();
    /** Un rendu qui n'a pas servi depuis autant d'images rend son tampon. */
    private static final int OUBLI = 300;
    /** Lots ouverts pendant ce passage, par rang et dans l'ordre de leur premier usage. */
    @SuppressWarnings("unchecked")
    private static final List<Lot>[] OUVERTS = new List[RANGS];
    /** Par nom de type de rendu : peint sans écrire la profondeur. */
    private static final Map<String, Boolean> FLOTTANTS = new HashMap<>();
    private static MultiBufferSource.BufferSource source;
    private static int passage;
    /** Dans le dessin des entités du monde (ni inventaire, ni écran, ni main). */
    private static boolean ouvert;
    /** Un rendu plein, une ombre ou du verre attend peut-être : lu par le mixin à chaque demande de tampon. */
    private static boolean enAttente;

    static {
        for (int i = 0; i < RANGS; i++) OUVERTS[i] = new ArrayList<>();
    }

    private EnvoisGroupes() {
    }

    static void brancher(IEventBus bus) {
        bus.addListener(EventPriority.LOWEST, false, RenderLevelStageEvent.class, e -> {
            if (e.getStage() == RenderLevelStageEvent.Stage.AFTER_CUTOUT_BLOCKS) ouvrir();
        });
        // avant tout ce que nos mods dessinent à la fin des entités
        bus.addListener(EventPriority.HIGHEST, false, RenderLevelStageEvent.class, e -> {
            if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES) return;
            fermer();
            EntitesTriees.vider();
        });
    }

    private static void ouvrir() {
        if (ouvert) fermer();   // image précédente coupée en route
        if (!actifs) return;
        source = Minecraft.getInstance().renderBuffers().bufferSource();
        if (++passage % OUBLI == 0) ranger(OUBLI);
        ouvert = true;
    }

    /** Oublie les rendus qui n'ont pas servi pendant ces dernières images (joueurs partis, images d'un autre pack de ressources). */
    private static void ranger(int images) {
        LOTS.values().removeIf(l -> {
            if (passage - l.passage <= images) return false;
            if (l.tampon != null) libres(l.rang).push(l.tampon);
            return true;
        });
    }

    private static void fermer() {
        if (!ouvert) return;
        ouvert = false;
        enAttente = false;
        source.endLastBatch();
        Map<RenderType, BufferBuilder> gardes = ((TamponsAcces) source).heraliz$gardes();
        for (List<Lot> rang : OUVERTS) {
            for (Lot l : rang) {
                source.endBatch(l.type);
                gardes.remove(l.type);
            }
            rang.clear();
        }
    }

    private static ArrayDeque<BufferBuilder> libres(int rang) {
        return rang == CORPS || rang == OMBRE ? PETITS : GRANDS;
    }

    /**
     * Tampon d'un rendu, regroupé si l'on dessine les entités du monde ; sinon (inventaire, contour lumineux, tampon d'un autre mod) celui de la source,
     * comme avant.
     */
    public static VertexConsumer tampon(MultiBufferSource s, RenderType type, int rang) {
        if (ouvert && s == source) garder(type, rang);
        return s.getBuffer(type);
    }

    private static void garder(RenderType type, int rang) {
        garder(lot(type), rang);
    }

    private static Lot lot(RenderType type) {
        Lot l = LOTS.get(type);
        if (l == null) {
            if (LOTS.size() >= 1024) ranger(0);
            LOTS.put(type, l = new Lot(type, ((EtatNomAcces) type).heraliz$nom().equals("entity_translucent") && type.toString().contains(IMAGE_CORPS)));
        }
        return l;
    }

    private static void garder(Lot l, int rang) {
        if (rang < NOM_A_TRAVERS) enAttente = true;
        if (l.passage == passage) return;
        Map<RenderType, BufferBuilder> gardes = ((TamponsAcces) source).heraliz$gardes();
        if (gardes.containsKey(l.type)) return;   // Minecraft le garde déjà
        l.passage = passage;
        if (l.tampon == null) {
            l.rang = rang;
            l.tampon = libres(rang).poll();
            if (l.tampon == null) l.tampon = new BufferBuilder(libres(rang) == PETITS ? 1 << 13 : 1 << 16);   // six fois plus en octets
        }
        // si ce rendu était justement en cours dans le tampon commun, il part avant de changer de tampon
        source.endLastBatch();
        gardes.put(l.type, l.tampon);
        OUVERTS[rang].add(l);
    }

    /** Avant chaque demande de tampon ({@code EnvoisGroupesMixin}). */
    public static void avant(Object qui, RenderType type) {
        if (!ouvert || qui != source) return;
        Lot l = lot(type);
        if (l.passage == passage) return;
        if (l.corps) {
            garder(l, CORPS);
            return;
        }
        if (!enAttente || !flottant(type)) return;
        enAttente = false;
        for (int r = PLEIN; r < NOM_A_TRAVERS; r++) for (Lot x : OUVERTS[r]) source.endBatch(x.type);
    }

    /** Vrai si ce rendu n'écrit pas la profondeur ; demandé une fois par nom de type à OpenGL. */
    private static boolean flottant(RenderType type) {
        String nom = ((EtatNomAcces) type).heraliz$nom();
        Boolean f = FLOTTANTS.get(nom);
        if (f == null) {
            type.setupRenderState();
            f = !GL11.glGetBoolean(GL11.GL_DEPTH_WRITEMASK);
            type.clearRenderState();
            FLOTTANTS.put(nom, f);
            HeralizNoyau.LOG.debug("Rendu {} : {}", nom, f ? "sans profondeur" : "avec profondeur");
        }
        return f;
    }

    /** Corps de Minecraft entièrement caché (le nôtre le remplace) : inutile de préparer la carte graphique pour ne rien dessiner. */
    public static boolean vide(PlayerModel<?> m) {
        return actifs && !(m.head.visible || m.hat.visible || m.body.visible || m.jacket.visible || m.rightArm.visible || m.leftArm.visible || m.rightSleeve.visible
                || m.leftSleeve.visible || m.rightLeg.visible || m.leftLeg.visible || m.rightPants.visible || m.leftPants.visible);
    }

    /** Pour l'étiquette d'un nom : chaque police y garde son tampon ; la même source hors du dessin des entités. */
    public static MultiBufferSource pourUnNom(MultiBufferSource s) {
        return ouvert && s == source ? NOMS : s;
    }

    private static final MultiBufferSource NOMS = type -> tampon(source, type, ((EtatNomAcces) type).heraliz$nom().contains("see_through") ? NOM_A_TRAVERS : NOM);

    /** Pour l'ombre d'une entité au sol. */
    public static MultiBufferSource pourUneOmbre(MultiBufferSource s) {
        return ouvert && s == source ? OMBRES : s;
    }

    private static final MultiBufferSource OMBRES = type -> tampon(source, type, OMBRE);
}
