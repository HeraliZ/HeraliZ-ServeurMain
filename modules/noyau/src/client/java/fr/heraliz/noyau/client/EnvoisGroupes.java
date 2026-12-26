package fr.heraliz.noyau.client;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.noyau.AffichageConfig;
import fr.heraliz.noyau.HeralizNoyau;
import fr.heraliz.noyau.client.mixin.EtatNomAcces;
import fr.heraliz.noyau.client.mixin.TamponAcces;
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
import org.jetbrains.annotations.Nullable;
import org.joml.Matrix4f;
import org.lwjgl.opengl.GL11;
import org.lwjgl.system.MemoryUtil;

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
 * doit suivre sa base. Ce qui se mélange à l'image déjà peinte (flamme d'un tir, trait d'une balle, yeux qui luisent) fait partir d'abord ce qui attendait :
 * l'armure de derrière ne vient jamais le recouvrir. Fil de rendu seulement.
 */
public final class EnvoisGroupes {
    /** Ordre d'envoi : rendus pleins, corps des joueurs, ombres au sol, verre, lueurs, puis les noms (à travers les murs, puis nets). */
    public static final int PLEIN = 0, CORPS = 1, OMBRE = 2, VERRE = 3, LUEUR = 4, NOM_A_TRAVERS = 5, NOM = 6;
    private static final int RANGS = 7;
    /** Images des corps modelés (module voix), une par joueur. */
    private static final String IMAGE_CORPS = "caracrea:detail/";
    /** Faux : un envoi par changement d'image, comme Minecraft (HeraliZ Capture mesure la différence). Pour tout le monde : {@link AffichageConfig}. */
    public static boolean actifs = true;

    /** Un rendu regroupé ; il garde son tampon tant qu'on le voit ({@link #ranger}). */
    private static final class Lot {
        private final RenderType type;
        /** Rang où ce rendu attend sans que personne le demande ({@link #avant}), ou -1. */
        private int attend;
        private BufferBuilder tampon;
        private int rang, passage = -1;

        private Lot(RenderType type, int attend) {
            this.type = type;
            this.attend = attend;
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
    /** Par nom de type de rendu : se mélange à ce qui est déjà peint, ou n'écrit pas la profondeur. */
    private static final Map<String, Boolean> MELANGES = new HashMap<>();
    private static MultiBufferSource.BufferSource source;
    private static int passage;
    /** Dans le dessin des entités du monde (ni inventaire, ni écran, ni main). */
    private static boolean ouvert;
    /**
     * Corps vus à partir desquels ce qui attendait part déjà : les joueurs les plus proches couvrent presque tout l'écran, ceux de derrière ne sont alors plus
     * peints là où ils les cachent. Vide : un seul départ, à la fin.
     */
    public static int[] paliers = {};
    private static int corpsVus;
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
        if (!actifs || !AffichageConfig.fouleGroupee) return;
        source = Minecraft.getInstance().renderBuffers().bufferSource();
        corpsVus = 0;
        viser();
        if (++passage % OUBLI == 0) ranger(OUBLI);
        ouvert = true;
    }

    /** Vrai pendant le dessin des entités du monde, regroupé. */
    public static boolean ouvert() {
        return ouvert;
    }

    /** Numéro de l'image en cours (dessin des entités). */
    public static int passage() {
        return passage;
    }

    /** Centre de la perspective dans le repère des poses des entités ; pas un nombre : projection à plat, ou inconnu. */
    private static double oeilX, oeilY, oeilZ;

    /** Le point que la projection du moment (balancement de la marche compris) envoie en x = y = w = 0 ; même calcul que pour les armes (module armes). */
    private static void viser() {
        oeilX = oeilY = oeilZ = Double.NaN;
        Matrix4f m = new Matrix4f(RenderSystem.getProjectionMatrix()).mul(RenderSystem.getModelViewMatrix());
        double a = m.m11() * (double) m.m23() - m.m21() * (double) m.m13(), b = m.m21() * (double) m.m03() - m.m01() * (double) m.m23();
        double c = m.m01() * (double) m.m13() - m.m11() * (double) m.m03(), det = m.m00() * a + m.m10() * b + m.m20() * c;
        if (!(Math.abs(det) > 1.0E-6)) return;
        double dx = -m.m30() / det, dy = -m.m31() / det, dw = -m.m33() / det;
        oeilX = dx * a + dy * (m.m20() * (double) m.m13() - m.m10() * (double) m.m23()) + dw * (m.m10() * (double) m.m21() - m.m20() * (double) m.m11());
        oeilY = dx * b + dy * (m.m00() * (double) m.m23() - m.m20() * (double) m.m03()) + dw * (m.m20() * (double) m.m01() - m.m00() * (double) m.m21());
        oeilZ = dx * c + dy * (m.m10() * (double) m.m03() - m.m00() * (double) m.m13()) + dw * (m.m00() * (double) m.m11() - m.m10() * (double) m.m01());
    }

    /** La caméra dans le repère d'une pose, écrite en o, o + 1, o + 2 ; pas un nombre si elle est inconnue ou la pose écrasée. */
    public static void oeil(Matrix4f p, float[] ou, int o) {
        double c0 = (double) p.m11() * p.m22() - (double) p.m12() * p.m21(), c1 = (double) p.m12() * p.m20() - (double) p.m10() * p.m22();
        double c2 = (double) p.m10() * p.m21() - (double) p.m11() * p.m20(), det = p.m00() * c0 + p.m01() * c1 + p.m02() * c2;
        double x = oeilX - p.m30(), y = oeilY - p.m31(), z = oeilZ - p.m32();
        if (!(Math.abs(det) > 1.0E-12)) x = Double.NaN;
        ou[o] = (float) ((c0 * x + c1 * y + c2 * z) / det);
        ou[o + 1] = (float) ((((double) p.m02() * p.m21() - (double) p.m01() * p.m22()) * x + ((double) p.m00() * p.m22() - (double) p.m02() * p.m20()) * y
                + ((double) p.m01() * p.m20() - (double) p.m00() * p.m21()) * z) / det);
        ou[o + 2] = (float) ((((double) p.m01() * p.m12() - (double) p.m02() * p.m11()) * x + ((double) p.m02() * p.m10() - (double) p.m00() * p.m12()) * y
                + ((double) p.m00() * p.m11() - (double) p.m01() * p.m10()) * z) / det);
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
        for (int r = 0; r < RANGS; r++) {
            envoyer(r);
            for (Lot l : OUVERTS[r]) gardes.remove(l.type);
            OUVERTS[r].clear();
        }
    }

    /** Le verre et les lueurs partent du plus lointain au plus proche : on voit une visière à travers une autre. */
    private static void envoyer(int rang) {
        List<Lot> l = OUVERTS[rang];
        boolean envers = rang == VERRE || rang == LUEUR;
        for (int i = 0; i < l.size(); i++) source.endBatch(l.get(envers ? l.size() - 1 - i : i).type);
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

    /**
     * Le même tampon, à remplir soi-même d'un coup ({@link #place}, puis {@link #ecrits}) ; null hors du dessin des entités : passer par {@link #tampon}.
     * Seulement pour un rendu au format des entités ({@code NEW_ENTITY}).
     */
    @Nullable
    public static BufferBuilder brut(MultiBufferSource s, RenderType type, int rang) {
        if (!ouvert || s != source) return null;
        Lot l = lot(type);
        garder(l, rang);
        if (l.passage != passage) return null;
        s.getBuffer(type);   // commencé, comme pour tout le monde
        return l.tampon;
    }

    /** Octets d'un sommet d'entité : position, couleur, image, surcouche, lumière, normale. */
    public static final int OCTETS = 36;

    /** Adresse où écrire ces sommets à la suite des autres. */
    public static long place(BufferBuilder t, int sommets) {
        TamponAcces a = (TamponAcces) t;
        a.heraliz$agrandir(sommets * OCTETS);
        return MemoryUtil.memAddress(a.heraliz$octets(), a.heraliz$suite());
    }

    /** Ces sommets sont écrits. */
    public static void ecrits(BufferBuilder t, int sommets) {
        TamponAcces a = (TamponAcces) t;
        a.heraliz$suite(a.heraliz$suite() + sommets * OCTETS);
        a.heraliz$sommets(a.heraliz$sommets() + sommets);
    }

    private static void garder(RenderType type, int rang) {
        garder(lot(type), rang);
    }

    private static Lot lot(RenderType type) {
        Lot l = LOTS.get(type);
        if (l == null) {
            if (LOTS.size() >= 1024) ranger(0);
            String nom = ((EtatNomAcces) type).heraliz$nom();
            // corps modelé d'un joueur ; losange de clan au-dessus d'une tête (IconeClan, module clans) : avec les noms
            LOTS.put(type, l = new Lot(type, (nom.equals("entity_translucent") || nom.equals("entity_cutout_no_cull")) && type.toString().contains(IMAGE_CORPS) ? CORPS : nom.equals("debug_quads") ? NOM : -1));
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
        if (l.attend >= 0) {
            if (l.attend == CORPS) {
                corpsVus++;
                for (int p : paliers) {
                    if (p != corpsVus) continue;
                    envoyer(PLEIN);
                    envoyer(CORPS);
                }
            }
            garder(l, l.attend);
            return;
        }
        // un rendu que Minecraft garde partira de toute façon à la fin
        if (!enAttente || !melange(type) || ((TamponsAcces) source).heraliz$gardes().containsKey(type)) return;
        enAttente = false;
        for (int r = PLEIN; r < NOM_A_TRAVERS; r++) envoyer(r);
    }

    /** Demandé une fois par nom de type à OpenGL. */
    private static boolean melange(RenderType type) {
        String nom = ((EtatNomAcces) type).heraliz$nom();
        Boolean m = MELANGES.get(nom);
        if (m == null) {
            type.setupRenderState();
            m = GL11.glIsEnabled(GL11.GL_BLEND) || !GL11.glGetBoolean(GL11.GL_DEPTH_WRITEMASK);
            type.clearRenderState();
            MELANGES.put(nom, m);
            HeralizNoyau.LOG.debug("Rendu {} : {}", nom, m ? "se mélange" : "plein");
        }
        return m;
    }

    /** Le corps d'un être à forme humaine qui garde celui de Minecraft (personnage du serveur, mannequin) attend comme ceux des joueurs. */
    public static void corps(@Nullable RenderType type) {
        if (ouvert && type != null && ((EtatNomAcces) type).heraliz$nom().equals("entity_translucent")) lot(type).attend = CORPS;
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
