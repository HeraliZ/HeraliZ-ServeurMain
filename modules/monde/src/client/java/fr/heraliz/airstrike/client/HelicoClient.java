package fr.heraliz.airstrike.client;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.airstrike.client.fx.Flares;
import fr.heraliz.airstrike.client.fx.FxQuality;
import fr.heraliz.airstrike.client.fx.Nuee;
import fr.heraliz.airstrike.client.fx.NueeRendu;
import fr.heraliz.airstrike.client.fx.Recettes;
import fr.heraliz.airstrike.client.gpu.Aeronef;
import fr.heraliz.airstrike.client.gpu.Maille;
import fr.heraliz.airstrike.client.model.ModModels;
import fr.heraliz.airstrike.client.render.HelicopterRenderer;
import fr.heraliz.airstrike.client.render.ModRenderTypes;
import fr.heraliz.airstrike.client.sound.HelicoSound;
import fr.heraliz.airstrike.entity.Helicopter;
import fr.heraliz.airstrike.network.HelicoPositionPacket;
import fr.heraliz.airstrike.network.HelicoRoquettePacket;
import fr.heraliz.airstrike.network.HelicoTirPacket;
import fr.heraliz.airstrike.registry.ModSounds;
import fr.heraliz.airstrike.strike.FlightPath;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;

/**
 * L'hélicoptère chez le joueur, hors du modèle lui-même ({@code HelicopterRenderer}) : les sons en boucle (rotor proche,
 * rotor lointain, alarme), la fumée et le feu des moteurs selon la santé, la traînée de la chute, les traçantes et
 * étincelles du minigun, les roquettes (19/11), les flammes et la fumée de l'épave. Un hélicoptère est suivi par son entité
 * quand le serveur l'envoie (64 blocs, spigot.yml), sinon par la position reçue 4 fois par seconde
 * ({@link HelicoPositionPacket}), prolongée et lissée entre deux paquets : on l'entend avant de le voir.
 * <p>19/11 (demande du propriétaire : « à 60-70 blocs je ne le vois plus, il faudrait le voir à 200-300 ») : sans son entité,
 * le modèle est dessiné à cette position jusqu'à {@link #LOIN_MAX} blocs ({@link #rendreLointains}), sans le brouillard de la
 * distance de vue (sauf brouillard de la météo) ; dès que le serveur envoie l'entité, c'est elle qu'on voit, au même endroit
 * (même position, même cap) : pas de saut. Le dessin lointain n'alloue rien de plus que celui de l'entité (listes
 * parcourues par leur rang, rotations et points réutilisés). Sans hélicoptère ni roquette, {@link #tick()} et
 * {@link #rendre} sortent tout de suite.</p>
 */
public final class HelicoClient {
    private HelicoClient() {
    }

    /** Un hélicoptère connu de ce jeu. */
    public static final class Suivi {
        final int id;
        /** Position affichée (son, modèle lointain) ; celle du tick d'avant (lissage à l'image). */
        public double x, y, z;
        double xo, yo, zo;
        /** Vitesse (blocs par tick). */
        double vx, vy, vz;
        /** Position du serveur prolongée depuis le dernier paquet : la position affichée la rejoint en douceur. */
        double sx, sy, sz;
        /** Cap, tangage et roulis affichés (degrés), au tick d'avant, et visés (dernier paquet, cap prolongé). */
        float lacet, lacetO, lacetS, vLacet, tangage, tangageO, tangageS, roulis, roulisO, roulisS;
        /** Cap du dernier paquet et ticks depuis (vitesse de virage). */
        float lacetPaquet;
        int depuisPaquet;
        /** Angles des pales et du rotor de queue (radians), et au tick d'avant. */
        float pales, palesO, queue, queueO;
        public float rotor = 1f, chute, sante = 1f;
        byte phase;
        int sansNouvelles;
        /** A une position (entité ou paquet) : le modèle lointain peut être dessiné. */
        boolean place;
        /** Vu par son entité ce tick ; dernières nouvelles venues de l'entité (pas d'un paquet). */
        boolean vuEntite, parEntite;
        boolean fini;
        /** Tick client du dernier coup de chaque minigun. */
        long tirG = -1000, tirD = -1000;
        /**
         * Visée de chaque tourelle (26/12), radians, repère du modèle naturel : lacet (positif vers la gauche) et site (positif vers le haut), au
         * tick d'avant, maintenant, et voulus (le dernier coup). Sans tir depuis {@link #REPOS_TOURELLE} ticks, elles reviennent devant.
         */
        final float[] visee = new float[4], viseeO = new float[4], viseeS = new float[4];
        /** Chute : rotor de queue arraché, sol touché, morceaux déjà perdus. */
        boolean sansQueue, touche;
        int pertes;
        @Nullable
        HelicoSound pres, loin, alarme;

        Suivi(int id) {
            this.id = id;
        }

        public boolean fini() {
            return fini;
        }

        /** En feu : l'alarme de la cabine sonne (en vol comme en chute). */
        public boolean alarme() {
            return sante < 0.25f;
        }
    }

    /** Une traçante : trajet du coup, âge et durée de vie (ticks). */
    private static final class Tracante {
        final double x0, y0, z0, dx, dy, dz, longueur;
        final float vie;
        int age;

        /** (bx, by, bz) : la bouche du minigun telle qu'elle est dessinée (la tourelle tourne ; le serveur tire de sa place au repos). */
        Tracante(HelicoTirPacket p, double bx, double by, double bz) {
            x0 = bx;
            y0 = by;
            z0 = bz;
            double ex = p.x1 - bx, ey = p.y1 - by, ez = p.z1 - bz;
            longueur = Math.max(1e-3, Math.sqrt(ex * ex + ey * ey + ez * ez));
            dx = ex / longueur;
            dy = ey / longueur;
            dz = ez / longueur;
            // une balle de minigun fait ~40 blocs par tick
            vie = (float) Mth.clamp(longueur / 40.0, 1.0, 4.0);
        }
    }

    /** Une roquette en vol (19/11) : position, au tick d'avant, vitesse (blocs par tick), direction et cap du modèle. */
    private static final class Roquette {
        final int id;
        double x, y, z, xo, yo, zo;
        final double vx, vy, vz, ux, uy, uz;
        final float lacet, tangage;
        int age;

        Roquette(HelicoRoquettePacket p) {
            id = p.id;
            x = xo = p.x;
            y = yo = p.y;
            z = zo = p.z;
            vx = p.vx;
            vy = p.vy;
            vz = p.vz;
            double v = Math.max(1e-6, Math.sqrt(vx * vx + vy * vy + vz * vz));
            ux = vx / v;
            uy = vy / v;
            uz = vz / v;
            lacet = (float) FlightPath.yawOf(vx, vz);
            tangage = (float) Math.toDegrees(Math.atan2(-vy, Math.max(1e-4, Math.sqrt(vx * vx + vz * vz))));
        }
    }

    private static final Int2ObjectOpenHashMap<Suivi> SUIVIS = new Int2ObjectOpenHashMap<>();
    /** Les mêmes, dans une liste : parcourus sans rien allouer (rendu à chaque image). */
    private static final List<Suivi> LISTE = new ArrayList<>();
    private static final List<Tracante> TRACANTES = new ArrayList<>();
    private static final List<Roquette> ROQUETTES = new ArrayList<>();
    private static final RandomSource R = RandomSource.create();
    /** Rotule des tourelles minigun, repère naturel du modèle (blocs) : même x et même hauteur que leur bouche. */
    public static final double PIVOT_ARME_Z = -1.70;
    private static final int REPOS_TOURELLE = 45;
    /** Modèle sans entité jusqu'à cette distance (blocs) : celle des paquets de position ({@code HelicopterServeur.PORTEE_SON}). */
    private static final double LOIN_MAX = 320;
    /** Part de l'écart rattrapée chaque tick entre la position affichée et celle du serveur prolongée. */
    private static final float RAPPEL = 0.25f;
    private static final ResourceLocation TEX_MUNITIONS = ModModels.texture("ordnance"), TEX_FLAMME = ModModels.texture("designator_display");
    private static final Matrix4f POSE_ROQUETTE = new Matrix4f();
    /** Vie d'une roquette chez le joueur s'il n'apprend pas sa fin (ticks ; 100 au serveur). */
    private static final int ROQUETTE_VIE = 110;
    private static final Vector3f CENTRE = new Vector3f();
    private static long ticks;

    // ------------------------------------------------------------------ suivi
    private static Suivi suivi(int id) {
        Suivi s = SUIVIS.get(id);
        if (s == null) {
            s = new Suivi(id);
            SUIVIS.put(id, s);
            LISTE.add(s);
            ModModels.prechaufferHelicoptere();
        }
        return s;
    }

    private static void sons(Suivi s) {
        if (s.pres != null) return;
        Minecraft mc = Minecraft.getInstance();
        s.pres = new HelicoSound(s, HelicoSound.Couche.PRES, ModSounds.HELICO_ROTOR.get());
        s.loin = new HelicoSound(s, HelicoSound.Couche.LOIN, ModSounds.HELICO_ROTOR_LOIN.get());
        s.alarme = new HelicoSound(s, HelicoSound.Couche.ALARME, ModSounds.HELICO_ALARME.get());
        mc.getSoundManager().play(s.pres);
        mc.getSoundManager().play(s.loin);
        mc.getSoundManager().play(s.alarme);
    }

    /**
     * Chaque tick, pour chaque hélicoptère que le serveur envoie (Helicopter.TICK_CLIENT) : tout est repris de l'entité
     * (position, cap, assiette, pales), pour que le modèle lointain reparte d'ici sans saut si l'entité s'en va.
     */
    public static void entite(Helicopter h) {
        Suivi s = suivi(h.getId());
        s.xo = h.xo;
        s.yo = h.yo;
        s.zo = h.zo;
        s.x = s.sx = h.getX();
        s.y = s.sy = h.getY();
        s.z = s.sz = h.getZ();
        s.vx = h.getX() - h.xo;
        s.vy = h.getY() - h.yo;
        s.vz = h.getZ() - h.zo;
        s.lacetO = h.yRotO;
        s.lacet = s.lacetS = s.lacetPaquet = h.getYRot();
        s.vLacet = Mth.wrapDegrees(h.getYRot() - h.yRotO);
        s.depuisPaquet = 0;
        s.tangageO = h.tangage(0f);
        s.tangage = s.tangageS = h.tangage(1f);
        s.roulisO = h.roulis(0f);
        s.roulis = s.roulisS = h.roulis(1f);
        s.palesO = h.pales(0f);
        s.pales = h.pales(1f);
        s.queueO = h.rotorQueue(0f);
        s.queue = h.rotorQueue(1f);
        s.rotor = h.rotor();
        s.sante = h.sante();
        s.phase = h.phase();
        float c = h.chute(0f);
        s.chute = Math.max(0f, c);
        s.place = true;
        s.vuEntite = true;
        s.parEntite = true;
        s.sansNouvelles = 0;
        tourelles(s);
        sons(s);
        HelicoEffets.enVol(s);
    }

    /**
     * Position reçue (4 fois par seconde) : seulement pour un hélicoptère que le serveur n'envoie pas (trop loin). La
     * première fois, il apparaît là ; ensuite, la position du serveur est prolongée à sa vitesse et la position affichée la
     * rejoint en douceur ({@link #avancer}) ; le cap tourne à la vitesse des deux derniers paquets.
     */
    public static void position(HelicoPositionPacket p) {
        ClientLevel level = Minecraft.getInstance().level;
        if (level == null || level.getEntity(p.entite) instanceof Helicopter) return;
        Suivi s = suivi(p.entite);
        if (!s.place) {
            s.x = s.xo = s.sx = p.x;
            s.y = s.yo = s.sy = p.y;
            s.z = s.zo = s.sz = p.z;
            s.lacet = s.lacetO = s.lacetS = p.lacet;
            s.vLacet = 0f;
            s.tangage = s.tangageO = p.tangage;
            s.roulis = s.roulisO = p.roulis;
            s.place = true;
        } else {
            s.vLacet = Mth.clamp(Mth.wrapDegrees(p.lacet - s.lacetPaquet) / Math.max(1, s.depuisPaquet), -8f, 8f);
            s.sx = p.x;
            s.sy = p.y;
            s.sz = p.z;
            s.lacetS = p.lacet;
        }
        s.lacetPaquet = p.lacet;
        s.depuisPaquet = 0;
        s.vx = p.vx;
        s.vy = p.vy;
        s.vz = p.vz;
        s.tangageS = p.tangage;
        s.roulisS = p.roulis;
        s.rotor = p.rotor;
        s.sante = p.sante;
        s.phase = p.phase;
        // en chute, vue de loin : avancement d'après le rotor, qui ralentit de 1 à 0,45 pendant la chute (son plus grave) ;
        // le modèle tombe jusqu'au sol, puis la marque « retiré » de l'impact l'efface (HelicoCarte)
        s.chute = p.phase == Helicopter.CHUTE ? Mth.clamp((1f - p.rotor) / 0.55f, 0f, 1f) : 0f;
        s.parEntite = false;
        s.sansNouvelles = 0;
        sons(s);
    }

    /**
     * Fin de tick client : prolonge les hélicoptères sans entité, oublie ceux dont on n'a plus de nouvelles, vieillit les
     * traçantes, fait voler les roquettes.
     */
    public static void tick() {
        if (LISTE.isEmpty() && TRACANTES.isEmpty() && ROQUETTES.isEmpty()) return;
        ticks++;
        for (int i = LISTE.size() - 1; i >= 0; i--) {
            Suivi s = LISTE.get(i);
            if (s.vuEntite) {
                s.vuEntite = false;
                continue;
            }
            // écrasé (fin de la chute vue de près) : le rotor se tait tout de suite ; plus de nouvelles : oublié
            if (s.phase == Helicopter.CHUTE && s.chute > 0.9f && s.parEntite || ++s.sansNouvelles > 50) {
                s.fini = true;
                LISTE.remove(i);
                SUIVIS.remove(s.id);
                continue;
            }
            avancer(s);
        }
        if (!TRACANTES.isEmpty()) TRACANTES.removeIf(t -> ++t.age > t.vie + 1);
        if (!ROQUETTES.isEmpty()) roquettes();
    }

    /** Remplit ce qu'il faut pour dessiner cet hélicoptère depuis son entité ({@code HelicopterRenderer}). */
    public static void pose(Helicopter h, float pt, HelicopterRenderer.Pose p) {
        p.lacet = h.lacet(pt);
        p.tangage = h.tangage(pt);
        p.roulis = h.roulis(pt);
        p.pales = h.pales(pt);
        p.queue = h.rotorQueue(pt);
        p.regime = h.rotor();
        p.horloge = h.tickCount;
        p.t = h.tickCount + pt;
        p.pt = pt;
        Suivi s = SUIVIS.get(h.getId());
        if (s == null) {
            p.tirG = p.tirD = 1000;
            p.lacetG = p.lacetD = p.siteG = p.siteD = p.feu = 0f;
            p.sansQueue = false;
        } else {
            armes(s, pt, p);
        }
    }

    private static void armes(Suivi s, float pt, HelicopterRenderer.Pose p) {
        p.tirG = ticks - s.tirG;
        p.tirD = ticks - s.tirD;
        p.lacetG = Mth.lerp(pt, s.viseeO[0], s.visee[0]);
        p.siteG = Mth.lerp(pt, s.viseeO[1], s.visee[1]);
        p.lacetD = Mth.lerp(pt, s.viseeO[2], s.visee[2]);
        p.siteD = Mth.lerp(pt, s.viseeO[3], s.visee[3]);
        p.sansQueue = s.sansQueue;
        p.feu = s.phase == Helicopter.CHUTE ? 0.55f : s.sante < 0.25f ? 0.35f : 0f;
    }

    /** Un tick des tourelles : elles suivent leur cible sans à-coup, puis reviennent devant. */
    private static void tourelles(Suivi s) {
        for (int c = 0; c < 4; c++) {
            if (ticks - (c < 2 ? s.tirG : s.tirD) > REPOS_TOURELLE) s.viseeS[c] = 0f;
            s.viseeO[c] = s.visee[c];
            s.visee[c] += Mth.clamp((s.viseeS[c] - s.visee[c]) * 0.45f, -0.5f, 0.5f);
        }
    }

    /** Un tick sans entité : position et cap prolongés, rappelés vers ceux du serveur ; assiette lissée ; pales. */
    private static void avancer(Suivi s) {
        s.xo = s.x;
        s.yo = s.y;
        s.zo = s.z;
        s.lacetO = s.lacet;
        s.tangageO = s.tangage;
        s.roulisO = s.roulis;
        s.sx += s.vx;
        s.sy += s.vy;
        s.sz += s.vz;
        s.x += s.vx;
        s.y += s.vy;
        s.z += s.vz;
        s.x += (s.sx - s.x) * RAPPEL;
        s.y += (s.sy - s.y) * RAPPEL;
        s.z += (s.sz - s.z) * RAPPEL;
        s.lacetS += s.vLacet;
        s.lacet = Mth.wrapDegrees(s.lacet + s.vLacet + Mth.wrapDegrees(s.lacetS - s.lacet) * RAPPEL);
        s.tangage += (s.tangageS - s.tangage) * 0.2f;
        s.roulis += (s.roulisS - s.roulis) * 0.2f;
        s.depuisPaquet++;
        // pales : comme l'entité (Helicopter.tickClient)
        float v = s.rotor * Helicopter.VITESSE_PALES;
        s.palesO = s.pales;
        s.queueO = s.queue;
        s.pales = (s.pales + v) % (Mth.TWO_PI * 64);
        s.queue = (s.queue + v * 1.7f) % (Mth.TWO_PI * 64);
        if (s.palesO > s.pales) s.palesO -= Mth.TWO_PI * 64;
        if (s.queueO > s.queue) s.queueO -= Mth.TWO_PI * 64;
        tourelles(s);
        HelicoEffets.enVol(s);
    }

    /** Hélicoptère retiré (carte M : impact, départ, annulation) : ses sons et son modèle lointain s'arrêtent tout de suite. */
    public static void retire(int id) {
        Suivi s = SUIVIS.remove(id);
        if (s != null) {
            s.fini = true;
            LISTE.remove(s);
        }
    }

    public static void vider() {
        for (Suivi s : LISTE) s.fini = true;
        SUIVIS.clear();
        LISTE.clear();
        TRACANTES.clear();
        ROQUETTES.clear();
    }

    // ------------------------------------------------------------------ tirs
    public static void tir(HelicoTirPacket p) {
        Minecraft mc = Minecraft.getInstance();
        ClientLevel level = mc.level;
        if (level == null) return;
        Suivi s = SUIVIS.get(p.entite);
        if (s != null) {
            if (p.droite) s.tirD = ticks;
            else s.tirG = ticks;
        }
        double bx = p.x0, by = p.y0, bz = p.z0;
        if (s != null && s.place) {
            viser(s, p);
            bx = BOUCHE[0];
            by = BOUCHE[1];
            bz = BOUCHE[2];
        }
        if (TRACANTES.size() < 64) TRACANTES.add(new Tracante(p, bx, by, bz));
        if (p.impact == HelicoTirPacket.AIR) return;
        Vec3 cam = mc.gameRenderer.getMainCamera().getPosition();
        double d = Math.sqrt(cam.distanceToSqr(p.x1, p.y1, p.z1));
        if (d > 160) return;
        if (p.impact == HelicoTirPacket.BLOC) {
            if (NueeRendu.pret()) Recettes.obus(NueeRendu.NUEE, p.x1, p.y1, p.z1, 0.7f * FxQuality.at(d), NueeRendu.terre(level, p.x1, p.y1, p.z1), d < 90);
            if (d < 40 && R.nextInt(2) == 0) {
                mc.getSoundManager().play(new SimpleSoundInstance(ModSounds.BULLET_IMPACT.get().getLocation(), SoundSource.HOSTILE, 0.8f,
                        0.9f + R.nextFloat() * 0.4f, R, false, 0, SoundInstance.Attenuation.LINEAR, p.x1, p.y1, p.z1, false));
            }
        }
    }

    private static final double[] BOUCHE = new double[3], DIR = new double[3];

    /**
     * Tourne la tourelle vers le point touché, et rend la place de sa bouche dans le monde ({@link #BOUCHE}) : direction du coup ramenée dans le
     * repère du modèle (rotations inverses de {@link Helicopter#versMonde}), puis lacet et site. Bornée : elle ne tire pas à travers sa cabine.
     */
    private static void viser(Suivi s, HelicoTirPacket p) {
        double[] c = p.droite ? Helicopter.CANON_D : Helicopter.CANON_G;
        Helicopter.versMonde(c[0], c[1], PIVOT_ARME_Z, s.lacet, s.tangage, s.roulis, Helicopter.CENTRE, DIR);
        double dx = p.x1 - s.x - DIR[0], dy = p.y1 - s.y - DIR[1], dz = p.z1 - s.z - DIR[2], v = Math.sqrt(dx * dx + dy * dy + dz * dz);
        if (v < 1e-3) return;
        double k = Math.toRadians(180.0 - s.lacet), x = (dx * Math.cos(k) - dz * Math.sin(k)) / v, z = (dx * Math.sin(k) + dz * Math.cos(k)) / v, y = dy / v;
        double b = Math.toRadians(s.tangage), y1 = y * Math.cos(b) - z * Math.sin(b), z1 = y * Math.sin(b) + z * Math.cos(b);
        double r = Math.toRadians(s.roulis), x2 = x * Math.cos(r) - y1 * Math.sin(r), y2 = x * Math.sin(r) + y1 * Math.cos(r);
        // lacet positif vers la gauche ; la tourelle droite s'arrête un peu avant de regarder vers la gauche, et l'autre de même
        float lacet = (float) Math.atan2(-x2, -z1), site = (float) Math.asin(Mth.clamp(y2, -1, 1));
        lacet = p.droite ? Mth.clamp(lacet, -2.4f, 0.35f) : Mth.clamp(lacet, -0.35f, 2.4f);
        site = Mth.clamp(site, -1.2f, 0.35f);
        int o = p.droite ? 2 : 0;
        s.viseeS[o] = lacet;
        s.viseeS[o + 1] = site;
        double l = PIVOT_ARME_Z - c[2], cs = Math.cos(site);
        Helicopter.versMonde(c[0] - cs * Math.sin(lacet) * l, c[1] + Math.sin(site) * l, PIVOT_ARME_Z - cs * Math.cos(lacet) * l, s.lacet, s.tangage, s.roulis, Helicopter.CENTRE, BOUCHE);
        BOUCHE[0] += s.x;
        BOUCHE[1] += s.y;
        BOUCHE[2] += s.z;
    }

    // ------------------------------------------------------------------ roquettes (19/11)
    /** Départ d'une roquette (elle vole en ligne droite chez le joueur) ou sa fin (le jeu cesse de la dessiner). */
    public static void roquette(HelicoRoquettePacket p) {
        if (p.type == HelicoRoquettePacket.LANCEE) {
            if (ROQUETTES.size() < 48) ROQUETTES.add(new Roquette(p));
            return;
        }
        for (int i = 0; i < ROQUETTES.size(); i++) {
            if (ROQUETTES.get(i).id == p.id) {
                ROQUETTES.remove(i);
                return;
            }
        }
    }

    /** Chaque tick : les roquettes avancent (arrêtées au premier bloc, l'explosion vient du serveur), traînée de fumée. */
    private static void roquettes() {
        Minecraft mc = Minecraft.getInstance();
        ClientLevel level = mc.level;
        if (level == null || mc.player == null) {
            ROQUETTES.clear();
            return;
        }
        Vec3 cam = mc.gameRenderer.getMainCamera().getPosition();
        for (int i = ROQUETTES.size() - 1; i >= 0; i--) {
            Roquette r = ROQUETTES.get(i);
            r.xo = r.x;
            r.yo = r.y;
            r.zo = r.z;
            Vec3 de = new Vec3(r.x, r.y, r.z), vers = new Vec3(r.x + r.vx, r.y + r.vy, r.z + r.vz);
            if (++r.age > ROQUETTE_VIE || level.clip(new ClipContext(de, vers, ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, mc.player))
                    .getType() != HitResult.Type.MISS) {
                ROQUETTES.remove(i);
                continue;
            }
            r.x = vers.x;
            r.y = vers.y;
            r.z = vers.z;
            double d = Math.sqrt(cam.distanceToSqr(r.x, r.y, r.z));
            if (d > 160) continue;
            if (!NueeRendu.pret()) continue;
            Nuee n = NueeRendu.NUEE;
            float q = FxQuality.at(d), gros = FxQuality.grow(q);
            // traînée de fumée claire, serrée (une roquette fait 2 blocs par tick) ; encore chaude à la sortie du moteur
            for (int k = 0, m = Math.max(1, Math.round(3 * q)); k < m; k++) {
                float f = (k + n.r()) / m;
                int j = n.naitre(Nuee.BOUFFEE, Nuee.I_BOUFFEE + (int) (n.r() * 8), Nuee.FUMEE, r.x - r.vx * f, r.y - r.vy * f, r.z - r.vz * f, n.g() * 0.012, 0.008, n.g() * 0.012,
                        34 + (int) (n.r() * 24), true);
                n.taille(j, 0.35f * gros, (1.35f + 0.6f * n.r()) * gros, 0.09f).vol(j, 0.94f, -0.0004f, 1f).couleur(j, 0xCFCAC2, 0.62f).chaleur(j, 0.95f, 2f).fondu(j, 0.5f, 0.1f)
                        .tourne(j, n.r() * 6.28f, n.g() * 0.02f);
            }
        }
    }

    // ------------------------------------------------------------------ rendu
    /**
     * Après les entités (RenderLevelStageEvent) : hélicoptères lointains, roquettes (missile, flamme), traçantes et
     * traînées lumineuses. Rien sans hélicoptère, roquette ni traçante.
     */
    public static void rendre(RenderLevelStageEvent e) {
        if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES) return;
        if (LISTE.isEmpty() && TRACANTES.isEmpty() && ROQUETTES.isEmpty()) return;
        Minecraft mc = Minecraft.getInstance();
        ClientLevel level = mc.level;
        if (level == null) return;
        Vec3 cam = e.getCamera().getPosition();
        PoseStack ps = e.getPoseStack();
        float pt = e.getPartialTick();
        MultiBufferSource.BufferSource buffers = mc.renderBuffers().bufferSource();
        if (!LISTE.isEmpty()) {
            rendreLointains(e.getCamera(), mc, level, cam, ps, pt, buffers);
            ombres(e, level, cam, ps, pt, buffers);
        }
        if (!ROQUETTES.isEmpty()) rendreRoquettes(e.getCamera(), cam, ps, pt, buffers);
        if (TRACANTES.isEmpty() && ROQUETTES.isEmpty()) return;
        VertexConsumer vc = buffers.getBuffer(ModRenderTypes.GLOW);
        Matrix4f mat = ps.last().pose();
        for (int i = 0; i < TRACANTES.size(); i++) {
            Tracante t = TRACANTES.get(i);
            float p = (t.age + pt) / t.vie;
            if (p > 1f) continue;
            double tete = p * t.longueur, queue = Math.max(0, tete - 7);
            double hx = t.x0 + t.dx * tete - cam.x, hy = t.y0 + t.dy * tete - cam.y, hz = t.z0 + t.dz * tete - cam.z;
            double qx = t.x0 + t.dx * queue - cam.x, qy = t.y0 + t.dy * queue - cam.y, qz = t.z0 + t.dz * queue - cam.z;
            ruban(vc, mat, qx, qy, qz, hx, hy, hz, 0.06f, 1f, 0.86f, 0.5f, 0.95f);
            ruban(vc, mat, qx, qy, qz, hx, hy, hz, 0.2f, 1f, 0.5f, 0.12f, 0.35f);
        }
        // roquettes : flamme qui file derrière elles
        for (int i = 0; i < ROQUETTES.size(); i++) {
            Roquette r = ROQUETTES.get(i);
            double bx = Mth.lerp(pt, r.xo, r.x) - r.ux * 0.6 - cam.x, by = Mth.lerp(pt, r.yo, r.y) - r.uy * 0.6 - cam.y,
                    bz = Mth.lerp(pt, r.zo, r.z) - r.uz * 0.6 - cam.z;
            ruban(vc, mat, bx - r.ux * 3.5, by - r.uy * 3.5, bz - r.uz * 3.5, bx, by, bz, 0.16f, 1f, 0.62f, 0.2f, 0.85f);
        }
        buffers.endBatch(ModRenderTypes.GLOW);
    }

    /**
     * Hélicoptères sans entité chez ce joueur (au-delà de 64 blocs) : leur modèle à la position lissée, jusqu'à
     * {@link #LOIN_MAX} blocs. Le brouillard de la distance de vue (6 tronçons sur le serveur, ~96 blocs) l'effacerait :
     * pendant son dessin, le brouillard commence au-delà de {@link #LOIN_MAX} (réduit d'autant si la météo en met un plus
     * proche), puis il est remis tel quel. Au-delà de la portée de la caméra, il est dessiné plus près et plus petit, dans
     * la même direction (même taille à l'écran). Derrière la caméra : rien.
     */
    private static void rendreLointains(Camera camera, Minecraft mc, ClientLevel level, Vec3 cam, PoseStack ps, float pt,
                                        MultiBufferSource.BufferSource buffers) {
        boolean ouvert = false;
        float debut = 0f, fin = 0f;
        Vector3f regard = camera.getLookVector();
        float vue = mc.options.getEffectiveRenderDistance() * 16f;
        // plan lointain de la caméra de Minecraft : 4 fois la distance de vue
        double limite = Math.max(48.0, vue * 4.0 * 0.8);
        HelicopterRenderer.Pose p = HelicopterRenderer.POSE;
        for (int i = 0; i < LISTE.size(); i++) {
            Suivi s = LISTE.get(i);
            // l'entité est là : c'est elle qu'on voit ; chute vue de près : l'entité vient de s'écraser, rien de plus
            if (s.fini || !s.place || level.getEntity(s.id) instanceof Helicopter || s.parEntite && s.phase == Helicopter.CHUTE) continue;
            double x = Mth.lerp(pt, s.xo, s.x) - cam.x, y = Mth.lerp(pt, s.yo, s.y) - cam.y, z = Mth.lerp(pt, s.zo, s.z) - cam.z;
            double d2 = x * x + y * y + z * z;
            if (d2 > LOIN_MAX * LOIN_MAX || d2 < 1) continue;
            double d = Math.sqrt(d2);
            if (x * regard.x() + y * regard.y() + z * regard.z() < -0.35 * d - 12) continue;
            if (!ouvert) {
                ouvert = true;
                buffers.endLastBatch();   // ce qui attend encore garde le brouillard normal
                debut = RenderSystem.getShaderFogStart();
                fin = RenderSystem.getShaderFogEnd();
                float k = vue > 1f ? Mth.clamp(fin / vue, 0.15f, 1f) : 1f;   // < 1 : brouillard de la météo, plus proche
                RenderSystem.setShaderFogStart((float) LOIN_MAX * 1.1f * k);
                RenderSystem.setShaderFogEnd((float) LOIN_MAX * 1.6f * k);
            }
            p.echelle = d > limite ? (float) (limite / d) : 1f;
            p.x = x * p.echelle;
            p.y = y * p.echelle;
            p.z = z * p.echelle;
            p.bloc = 0;
            p.ciel = 15;
            p.lacet = Mth.rotLerp(pt, s.lacetO, s.lacet);
            p.tangage = Mth.lerp(pt, s.tangageO, s.tangage);
            p.roulis = Mth.lerp(pt, s.roulisO, s.roulis);
            p.pales = Mth.lerp(pt, s.palesO, s.pales);
            p.queue = Mth.lerp(pt, s.queueO, s.queue);
            p.regime = s.rotor;
            p.horloge = ticks;
            p.t = ticks + pt;
            p.pt = pt;
            armes(s, pt, p);
            HelicopterRenderer.dessiner(p, ps.last().pose(), d > HelicopterRenderer.LOIN, ps, buffers);
        }
        if (ouvert) {
            HelicopterRenderer.finir(buffers);
            RenderSystem.setShaderFogStart(debut);
            RenderSystem.setShaderFogEnd(fin);
        }
    }

    /** Ombre de l'hélicoptère au sol quand il vole bas ({@link OmbreAuSol}) : elle dit où il est mieux que tout. */
    private static void ombres(RenderLevelStageEvent e, ClientLevel level, Vec3 cam, PoseStack ps, float pt, MultiBufferSource.BufferSource buffers) {
        if (!fr.heraliz.airstrike.client.fx.Reglage.modeles()) return;
        float ciel = Mth.clamp((level.getSkyDarken(pt) - 0.2f) / 0.8f, 0f, 1f) * 0.85f + 0.15f;
        for (int i = 0; i < LISTE.size(); i++) {
            Suivi s = LISTE.get(i);
            if (s.fini || !s.place) continue;
            fr.heraliz.airstrike.client.render.OmbreAuSol.dessiner(fr.heraliz.airstrike.client.render.OmbreAuSol.HELICO, Mth.lerp(pt, s.xo, s.x), Mth.lerp(pt, s.yo, s.y), Mth.lerp(pt, s.zo, s.z),
                    Mth.rotLerp(pt, s.lacetO, s.lacet), Mth.lerp(pt, s.roulisO, s.roulis), 48, 0.5f, ciel, ps, buffers, cam, e.getFrustum());
        }
        buffers.endLastBatch();
    }

    /** Roquettes : le missile du modèle des munitions (sans son rail), tourné dans le sens du vol, et l'éclat du moteur. */
    private static void rendreRoquettes(Camera camera, Vec3 cam, PoseStack ps, float pt, MultiBufferSource.BufferSource buffers) {
        if (Aeronef.pret()) {
            Maille munitions = ModModels.maille(ModModels.MUNITIONS);
            Maille.Piece missile = munitions.piece("roquette");
            float echelle = missile == null ? 0.6f : 1f;
            if (missile == null) missile = munitions.piece("missile");
            Matrix4f vue = ps.last().pose();
            Aeronef.commencer(vue, TEX_MUNITIONS, 0, 15, pt);
            for (int i = 0; i < ROQUETTES.size(); i++) {
                Roquette r = ROQUETTES.get(i);
                Aeronef.dessiner(missile, Aeronef.poser(POSE_ROQUETTE, vue, Mth.lerp(pt, r.xo, r.x) - cam.x, Mth.lerp(pt, r.yo, r.y) - cam.y, Mth.lerp(pt, r.zo, r.z) - cam.z,
                        r.lacet, r.tangage, (r.age + pt) * 24f, 0f, 0f, 0f, echelle));
            }
            Aeronef.finir();
        }
        VertexConsumer flamme = buffers.getBuffer(RenderType.eyes(TEX_FLAMME));
        Matrix4f mat = ps.last().pose();
        for (int i = 0; i < ROQUETTES.size(); i++) {
            Roquette r = ROQUETTES.get(i);
            CENTRE.set((float) (Mth.lerp(pt, r.xo, r.x) - r.ux * 0.6 - cam.x), (float) (Mth.lerp(pt, r.yo, r.y) - r.uy * 0.6 - cam.y),
                    (float) (Mth.lerp(pt, r.zo, r.z) - r.uz * 0.6 - cam.z));
            float k = 0.75f + 0.25f * Mth.abs(Mth.sin((ticks + pt) * 5.1f + r.id));
            Flares.billboard(flamme, mat, ps.last().normal(), CENTRE, camera.getLeftVector(), camera.getUpVector(), 1.7f * k, k, 0.62f * k, 0.22f * k);
        }
        buffers.endBatch(RenderType.eyes(TEX_FLAMME));
    }

    /** Quad face à la caméra entre deux points (relatifs à la caméra) : transparent en a, opaque en b. */
    private static void ruban(VertexConsumer vc, Matrix4f mat, double ax, double ay, double az, double bx, double by, double bz,
                              float largeur, float r, float g, float b, float alpha) {
        double dx = bx - ax, dy = by - ay, dz = bz - az;
        // côté = direction × vers la caméra
        double sx = dy * az - dz * ay, sy = dz * ax - dx * az, sz = dx * ay - dy * ax;
        double l = Math.sqrt(sx * sx + sy * sy + sz * sz);
        if (l < 1e-6) return;
        sx = sx / l * largeur;
        sy = sy / l * largeur;
        sz = sz / l * largeur;
        vc.vertex(mat, (float) (ax - sx), (float) (ay - sy), (float) (az - sz)).color(r, g, b, 0f).endVertex();
        vc.vertex(mat, (float) (ax + sx), (float) (ay + sy), (float) (az + sz)).color(r, g, b, 0f).endVertex();
        vc.vertex(mat, (float) (bx + sx), (float) (by + sy), (float) (bz + sz)).color(r, g, b, alpha).endVertex();
        vc.vertex(mat, (float) (bx - sx), (float) (by - sy), (float) (bz - sz)).color(r, g, b, alpha).endVertex();
    }
}
