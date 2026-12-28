package fr.heralisz.utils.cine;

import com.mojang.authlib.GameProfile;
import fr.heraliz.airstrike.client.fx.Nuee;
import fr.heraliz.airstrike.client.fx.NueeRendu;
import fr.heraliz.airstrike.client.fx.Recettes;
import fr.heralisz.utils.HeraliszUtils;
import fr.heralisz.utils.train.ModeleTrain;
import fr.heralisz.utils.train.PlateauRendu;
import fr.heralisz.utils.train.TrainSons;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.UUID;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.ReceivingLevelScreen;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.player.RemotePlayer;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Marker;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.client.event.MovementInputUpdateEvent;
import net.minecraftforge.client.event.RenderGuiEvent;
import net.minecraftforge.client.event.RenderGuiOverlayEvent;
import net.minecraftforge.client.event.RenderHandEvent;
import net.minecraftforge.client.event.RenderNameTagEvent;
import net.minecraftforge.client.event.RenderPlayerEvent;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.Event;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Cinématique d'arrivée sur HeraliZ (côté client, ~110 s, ESPACE maintenu = passer), jouée sur le plateau de la vraie rame
 * (PlateauRendu : voiture de queue, voiture du joueur, motrice ; tunnel sans fin, puis la grotte du terminus), avec des
 * acteurs faits sur mesure (Goule : morts sculptés pliés par leur squelette, Gestes ; CineActeurs : corps du joueur, sang sur les
 * vitres), une lumière à elle (CineLumiere) et des sons faits sur mesure (CineSons). Déroulé :
 * 0. la gare, la nuit : un plan large, il court sur le quai, la horde loin derrière ; par ses yeux, il saute dans la voiture de
 *    queue ; le train part, la horde s'accroche, on la voit du quai courir derrière les feux rouges ;
 * 1. il traverse le train qui file dans le tunnel (un plan du dehors : la motrice de face) ; un mort s'écrase contre la vitre ; il
 *    recule, tombe assis ; gros plan : un pilier arrache le corps, la tête reste collée au verre, seule, puis glisse le long de la
 *    vitre en laissant sa traînée de sang, se coince dans l'angle et tombe ;
 * 2. la motrice : des cadavres, un mort accroupi qui dévore quelqu'un ; 3. la cabine : le conducteur, de dos ; « Hé ! » ; le
 *    fauteuil pivote ; le courant saute ; la lumière revient, il est debout, sur lui : corps à corps ;
 * 4. il le repousse sur le pupitre (le klaxon hurle) ; le tunnel débouche dans la grotte du terminus, « fin de voie », le mort
 *    revient ; la rame saute des rails, passe au ras de la caméra, percute le heurtoir, se met en portefeuille ; par ses yeux, il est
 *    projeté dehors, le nez dans les cailloux face à l'épave ; le réservoir saute, la grotte s'embrase ; noir ;
 * 5. réveil au spawn (on cligne des yeux, allongé), on se relève devant l'épave qui brûle, retour à nos yeux.
 * Caméra = entité invisible ; rien n'est envoyé au serveur. Pour les essais : -Dheralisz.cine.debut=<tick> commence au
 * milieu (chaque scène se met en place toute seule), -Dheralisz.cine.captures=<t1,t2,...> prend des captures.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID, value = Dist.CLIENT)
public final class Cinematique {
    private static final int CHOC = Cinematique.T_DEBUT + Cinematique.POV + 42, NOIR = CHOC + 112, REVEIL = NOIR + 5, FIN = NOIR + 171;
    private static final float OEIL = 1.62f;
    private static final double HAUT_PLATEAU = 400, VITESSE = 0.7;
    private static final float PL = 1.12f, YEUX = PL + 1.62f;
    // la vitre de la goule (voiture du joueur, côté droit) : baie de x 1,3 à 2,7, de y 2,07 à 3,37, verre en z = 2,12
    private static final double VX = 2.0, VY = PL + 1.6, VZ = 2.12;
    // la motrice (repère du plateau) : porte arrière, cloison du vestibule, porte de la cabine, siège du conducteur
    // (modèle « automotrice », outils/train : porte 101 en x -11,07, cloison 105 en -7,3, porte de cabine 104 en
    // 8,2, fauteuil centré en 9,6 / z -0,8, assise à PL + 0,5, nez en 11,66)
    private static final double T = PlateauRendu.TETE, T_ARR = T - 11.07, T_VEST = T - 7.3, T_CAB = T + 8.2, NEZ = 11.66;
    private static final double SIEGE_X = T + 9.58, SIEGE_Z = -0.8, SIEGE_Y = PL + 0.5;
    /** Hauteur (pieds) d'un mort assis sur le fauteuil : ses hanches sur l'assise. */
    private static final double ASSISE = SIEGE_Y + Gestes.CUISSE - Gestes.HANCHES;
    /** Axe du fauteuil pivotant (groupe « fauteuil » de la motrice). */
    private static final double PIVOT_X = T + 9.55, PIVOT_Z = SIEGE_Z;
    private static boolean actif;
    private static int t, passer, attente;
    private static ClientLevel differe;
    private static Oeil cam;
    private static double bx, by, bz;
    private static Mannequin moi;
    private static Goule fenetre, tete, chauffeur, mangeur;
    private static final List<Goule> CADAVRES = new ArrayList<>();
    private static CineActeurs.Trace impact, fissures;
    private static CameraType vueAvant;
    private static Vec3 reveil, dirPuits;
    private static float yawPuits;
    private static double sx, sy, sz;
    private static float flash, noir, secousse, bandes, fov = -1, titre, voile;
    private static float pluieAvant, orageAvant;
    /** Lumière (bloc) des acteurs du plateau ; -1 hors du plateau. */
    static int lumiereActeurs = -1;
    private static String sousTitre = "";
    private static int sousTitreFin;
    private static final RandomSource R = RandomSource.create();
    private static final List<Entity> CREES = new ArrayList<>();
    private static final List<Boucle> BOUCLES = new ArrayList<>();
    private static Boucle roulement, coeur, mastication, gresille, horde, essouffle, souffle;
    private static final List<Goule> HORDE = new ArrayList<>();
    private static double sauteurX, sauteurZ;
    private static boolean porteVestSon;
    /** Changement de plan depuis le dernier tick : les lampes ne glissent pas d'une scène à l'autre. */
    private static boolean coupePlan;
    /** La caméra est dans le train (qui avance) : son lissage suit le train. */
    private static boolean embarque;
    /** Roulis de la caméra (degrés) : balancement de la course, chute, culbutes de l'éjection. */
    private static float roulisCam, roulisAvant;
    /** Courant coupé (0..1) : presque le noir, sans toucher aux lampes. */
    private static float creux;

    private Cinematique() {}

    public static boolean actif() {
        return actif;
    }

    static final class Oeil extends Marker {
        Oeil(Level l) {
            super(EntityType.MARKER, l);
        }

        @Override
        protected float getEyeHeight(Pose p, EntityDimensions d) {
            return OEIL;
        }
    }

    static final class Mannequin extends RemotePlayer {
        Mannequin(ClientLevel l, GameProfile p) {
            super(l, p);
        }

        @Override
        public ResourceLocation getSkinTextureLocation() {
            AbstractClientPlayer p = Minecraft.getInstance().player;
            return p != null ? p.getSkinTextureLocation() : super.getSkinTextureLocation();
        }

        @Override
        public String getModelName() {
            AbstractClientPlayer p = Minecraft.getInstance().player;
            return p != null ? p.getModelName() : super.getModelName();
        }

        @Override
        protected void pushEntities() {
        }
    }

    /** Son qui tourne en boucle pendant la cinématique (roulement, cœur, mastication, néon), volume réglable. */
    static final class Boucle extends AbstractTickableSoundInstance {
        private boolean fini;

        Boucle(SoundEvent e, float v) {
            super(e, SoundSource.MASTER, SoundInstance.createUnseededRandom());
            looping = true;
            delay = 0;
            volume = v;
            relative = true;
            attenuation = SoundInstance.Attenuation.NONE;
        }

        void vol(float v) {
            volume = v;
        }

        void couper() {
            fini = true;
        }

        @Override
        public void tick() {
            if (!actif || fini) {
                stop();
            }
        }
    }

    private static Boucle boucle(SoundEvent e, float v) {
        Boucle b = new Boucle(e, v);
        BOUCLES.add(b);
        Minecraft.getInstance().getSoundManager().play(b);
        return b;
    }

    // ---------------------------------------------------------------------------------------------- démarrage / fin
    public static void demarrer() {
        Minecraft mc = Minecraft.getInstance();
        if (actif || mc.level == null || mc.player == null) {
            return;
        }
        if (mc.screen instanceof ReceivingLevelScreen) {
            differe = mc.level;                                   // lancée quand l'écran de chargement se ferme
            demander();
            return;
        }
        differe = null;
        CineDecor.Etat d = CineDecor.client();
        reveil = d.reveil();
        dirPuits = d.regard();
        yawPuits = d.cap();
        sx = Math.floor(reveil.x) + 0.5;
        sy = HAUT_PLATEAU;
        sz = Math.floor(reveil.z) + 0.5;
        ClientLevel l = mc.level;
        cam = new Oeil(l);
        moi = new Mannequin(l, new GameProfile(UUID.randomUUID(), mc.player.getGameProfile().getName()));
        ajouter(l, -4200, moi, reveil.x, reveil.y, reveil.z, yawPuits);
        moi.setInvisible(true);
        CineActeurs.vider();
        CADAVRES.clear();
        fenetre = tete = chauffeur = mangeur = null;
        impact = fissures = null;
        creux = 0f;
        porteVestSon = false;
        PlateauRendu.ox = sx;
        PlateauRendu.oy = sy;
        PlateauRendu.oz = sz;
        PlateauRendu.mode = -1;
        HORDE.clear();
        java.util.Arrays.fill(PlateauRendu.portesLaterales, 0f);
        PlateauRendu.fauteuil = 0f;
        PlateauRendu.parcours = PlateauRendu.parcoursAvant = 0;
        PlateauRendu.train = PlateauRendu.trainAvant = 0;
        PlateauRendu.porteBout = PlateauRendu.porteCloison = 0;
        PlateauRendu.porteArriereTete = PlateauRendu.porteVestTete = PlateauRendu.porteCabine = 0;
        PlateauRendu.dedansTete = 7f;
        PlateauRendu.rameFixe();
        PlateauRendu.phares = 1f;
        PlateauRendu.locoVisible = true;
        PlateauRendu.visible = true;
        lumiereActeurs = 9;
        motrice();
        pluieAvant = l.getRainLevel(1f);
        orageAvant = l.getThunderLevel(1f);
        l.setRainLevel(0f);
        l.setThunderLevel(0f);
        t = 0;
        Integer debut = Integer.getInteger("heralisz.cine.debut");
        if (debut != null) {
            t = Mth.clamp(debut, 0, FIN - 1);
        }
        attente = 0;
        passer = 0;
        feu = 0f;
        NueeRendu.scene = 5 << 4;                                   // le plateau est en plein ciel : la fumée y prend la lumière de la scène
        noir = 1f;
        flash = bandes = titre = secousse = voile = 0f;
        fov = -1;
        sousTitre = "";
        demander();
        actif = true;
        vueAvant = mc.options.getCameraType();
        mc.options.setCameraType(CameraType.FIRST_PERSON);
        camera(sx - 6.4, sy + YEUX, sz + 0.2, sx, sy + YEUX - 0.2, sz, 1f);
        mc.setCameraEntity(cam);
    }

    /** Tout ce que la cinématique affichera, lu en arrière-plan ; {@link #charge} l'envoie à la carte graphique pendant que l'écran est noir. */
    private static void demander() {
        PlateauRendu.demander();
        for (String s : TRACES) {
            ModeleTrain.demander(CineActeurs.tex(s));
        }
        zombies = 0;
    }

    private static int zombies;

    /** Une fois par tick, écran noir : tout est-il prêt ? Les images des zombies de l'île (petites) sont lues une par tick. */
    private static boolean charge() {
        if (zombies < TENUES.length) {
            MortModele.corps();
            MortModele.machoire();
            MortModele.cou();
            com.mojang.blaze3d.systems.RenderSystem.setShaderTexture(0, Goule.CHAIR);
            com.mojang.blaze3d.systems.RenderSystem.setShaderTexture(0, MortModele.image(TENUES[zombies]));
            com.mojang.blaze3d.systems.RenderSystem.setShaderTexture(0, MortModele.image("machoire_" + TENUES[zombies]));
            zombies++;
            return false;
        }
        for (String s : TRACES) {
            if (!ModeleTrain.prete(CineActeurs.tex(s))) {
                return false;
            }
        }
        return PlateauRendu.charge();
    }

    /** Tenues des zombies de l'île qu'on y croise. */
    private static final String[] TENUES = {"ville_0", "ville_1", "ville_2", "ville_3", "ville_4", "militaire", "police", "prisonnier"};
    private static final String[] TRACES = {"fissures", "lambeaux", "sang_impact", "sang_tete"};

    /** Fin : décors, morts et images rendus à la carte graphique. */
    private static void rendre() {
        MortModele.vider();
        PlateauRendu.vider();
        for (String s : TRACES) {
            ModeleTrain.oublierImage(CineActeurs.tex(s));
        }
    }

    private static void finir() {
        Minecraft mc = Minecraft.getInstance();
        boolean passe = t < NOIR + 136;
        if (actif && mc.getConnection() != null) {
            // le serveur note la fin (HeraliZ Quêtes enchaîne : « Allez voir le Commandant Varga »)
            CineReseau.CANAL.sendToServer(new CineReseau.Fin());
        }
        embarque = false;
        actif = false;
        fov = -1;
        lumiereActeurs = -1;
        if (PlateauRendu.visible) {                                 // passée au milieu : rien ne traîne
            NueeRendu.vider();
        }
        NueeRendu.scene = -1;
        PlateauRendu.visible = false;
        PlateauRendu.rameFixe();
        CineActeurs.vider();
        rendre();
        CADAVRES.clear();
        HORDE.clear();
        java.util.Arrays.fill(PlateauRendu.portesLaterales, 0f);
        PlateauRendu.fauteuil = 0f;
        PlateauRendu.mode = 0;
        for (Boucle b : BOUCLES) {
            b.couper();
        }
        BOUCLES.clear();
        if (mc.player != null) {
            mc.setCameraEntity(mc.player);
            if (passe) {
                regarderLePuits(mc);
            }
        }
        if (vueAvant != null) {
            mc.options.setCameraType(vueAvant);
            vueAvant = null;
        }
        if (mc.level != null) {
            for (Entity e : CREES) {
                mc.level.removeEntity(e.getId(), Entity.RemovalReason.DISCARDED);
            }
            mc.level.setRainLevel(pluieAvant);
            mc.level.setThunderLevel(orageAvant);
        }
        CREES.clear();
        fenetre = tete = chauffeur = mangeur = null;
        moi = null;
        cam = null;
        roulement = coeur = mastication = gresille = horde = essouffle = souffle = null;
    }

    private static void regarderLePuits(Minecraft mc) {
        if (reveil != null && mc.player.distanceToSqr(reveil) < 64) {
            mc.player.setYRot(yawPuits);
            mc.player.yRotO = yawPuits;
            mc.player.setYHeadRot(yawPuits);
            mc.player.setXRot(-4f);
            mc.player.xRotO = -4f;
        }
    }

    private static void ajouter(ClientLevel l, int id, Entity e, double x, double y, double z, float yaw) {
        e.moveTo(x, y, z, yaw, 0f);
        e.setYHeadRot(yaw);
        e.setYBodyRot(yaw);
        e.setId(id);
        if (e instanceof AbstractClientPlayer p) {
            l.addPlayer(id, p);
        } else {
            l.putNonPlayerEntity(id, e);
        }
        CREES.add(e);
    }

    // ---------------------------------------------------------------------------------------------- les acteurs
    /** La motrice : le conducteur assis dans la cabine, de dos ; des cadavres dans la salle ; le mort accroupi dans le coin avant
     *  droit, sur un corps. Posés dès le début (ils sont derrière deux portes fermées). */
    private static void motrice() {
        chauffeur = new Goule("ville_2");                         // le vieil homme
        Gestes.assis(chauffeur);
        chauffeur.place(SIEGE_X, ASSISE, SIEGE_Z, -90f);
        chauffeur.figer();
        CineActeurs.GOULES.add(chauffeur);
        String[] v = {"ville_0", "ville_3", "ville_4", "prisonnier"};
        double[][] pos = {{T - 4.45, 0.0, 90f}, {T - 0.65, -0.25, -90f}, {T + 2.75, 0.25, 90f}, {T + 7.05, 1.4, -90f}};
        for (int i = 0; i < 4; i++) {
            Goule c = new Goule(v[i]);
            Gestes.couche(c, i % 3);
            c.place(pos[i][0], PL + 0.02, pos[i][1], (float) pos[i][2]);
            c.amener(c.point("hanches"), new Vec3(pos[i][0], PL + (i % 3 == 2 ? 0.24 : 0.13), pos[i][1]));
            c.figer();
            CADAVRES.add(c);
            CineActeurs.GOULES.add(c);
        }
        mangeur = new Goule("ville_1");
        mangeur.place(T + 6.95, PL, 0.42, 0f);                                   // tourné vers le corps, dos à l'allée
        Gestes.festin(mangeur, 0, PL);
        mangeur.figer();
        CineActeurs.GOULES.add(mangeur);
    }

    private static void montrerMotrice(boolean v) {
        if (chauffeur != null) {
            chauffeur.visible = v;
        }
        if (mangeur != null) {
            mangeur.visible = v;
        }
        for (Goule g : CADAVRES) {
            g.visible = v;
        }
    }

    // ---------------------------------------------------------------------------------------------- outils
    private static float lisse(float a) {
        a = Mth.clamp(a, 0f, 1f);
        return a * a * (3 - 2 * a);
    }

    private static float k(int a, int b) {
        return lisse((t - a) / (float) (b - a));
    }

    private static void plan(double x, double y, double z, double tx, double ty, double tz, float lissage) {
        camera(sx + x, sy + y, sz + z, sx + tx, sy + ty, sz + tz, lissage);
    }

    private static void camera(double x, double y, double z, double tx, double ty, double tz, float lissage) {
        boolean coupe = lissage >= 1f;
        coupePlan |= coupe;
        if (embarque && !coupe) {                                   // dans le train qui roule : on lisse par rapport au train
            double d = PlateauRendu.train - PlateauRendu.trainAvant;
            bx += d;
        }
        bx = coupe ? x : Mth.lerp(lissage, bx, x);
        by = coupe ? y : Mth.lerp(lissage, by, y);
        bz = coupe ? z : Mth.lerp(lissage, bz, z);
        double nx = bx, ny = by, nz = bz;
        if (secousse > 0) {                                         // tremblement continu (3-5 Hz), interpolé entre les ticks
            double s = secousse * 0.035, u = t;
            nx += Math.sin(u * 1.05 + 1.3) * Math.sin(u * 0.37) * s;
            ny += Math.sin(u * 1.31 + 0.4) * Math.sin(u * 0.53 + 2.0) * s;
            nz += Math.sin(u * 0.93 + 2.6) * Math.sin(u * 0.41 + 1.0) * s;
        }
        double dx = tx - bx, dy = ty - by, dz = tz - bz;
        float yaw = (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90f;
        float pitch = (float) (-(Mth.atan2(dy, Math.sqrt(dx * dx + dz * dz)) * Mth.RAD_TO_DEG));
        orienter(nx, ny, nz, yaw, pitch, coupe ? 1f : Math.min(1f, lissage * 1.5f), coupe);
    }

    private static void orienter(double x, double y, double z, float yaw, float pitch, float f, boolean coupe) {
        float cy = cam.getYRot(), cp = cam.getXRot();
        float ny = cy + Mth.wrapDegrees(yaw - cy) * f, np = Mth.lerp(f, cp, pitch);
        cam.setPos(x, y - OEIL, z);
        cam.setYRot(ny);
        cam.setXRot(np);
        if (coupe) {
            cam.xo = cam.getX();
            cam.yo = cam.getY();
            cam.zo = cam.getZ();
            cam.yRotO = ny;
            cam.xRotO = np;
        }
    }

    private static void avancerCamera() {
        cam.xo = cam.getX();
        cam.yo = cam.getY();
        cam.zo = cam.getZ();
        cam.yRotO = cam.getYRot();
        cam.xRotO = cam.getXRot();
    }

    private static void son(SoundEvent e, float pitch, float vol) {
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(e, pitch, vol));
    }

    private static void son(net.minecraftforge.registries.RegistryObject<SoundEvent> e, float pitch, float vol) {
        son(e.get(), pitch, vol);
    }

    private static void dire(String s, int duree) {
        sousTitre = s;
        sousTitreFin = t + duree;
    }

    private static void particule(net.minecraft.core.particles.ParticleOptions p, double x, double y, double z, double vx, double vy, double vz) {
        Minecraft.getInstance().level.addParticle(p, sx + x, sy + y, sz + z, vx, vy, vz);
    }

    // ---------------------------------------------------------------------------------------------- feu, fumée, étincelles
    /** Les particules des frappes (fr.heraliz.airstrike.client.fx) : une seule nuée pour tout le jeu, dessinée d'un coup. */
    private static final Nuee N = NueeRendu.NUEE;
    /** Couleur de la terre de la grotte. */
    private static final int TERRE = 0x6E5A46;

    /** Gerbe d'étincelles d'un acier qui frotte : (vx) le sens de la marche, elles partent en éventail et rebondissent. */
    private static void etincelles(double x, double y, double z, double vx, int n, float force) {
        if (!NueeRendu.pret()) {
            for (int i = 0; i < n; i++) {
                particule(ParticleTypes.ELECTRIC_SPARK, x, y, z, vx * R.nextFloat(), R.nextFloat() * 0.3 * force, (R.nextFloat() - 0.5) * 0.5);
            }
            return;
        }
        for (int k = 0; k < n; k++) {
            float h = N.r();
            int i = N.naitre(Nuee.TRAIT, Nuee.I_TRAIT, Nuee.LUEUR, sx + x + N.g() * 0.06, sy + y, sz + z + N.g() * 0.05, vx * (0.25 + 0.95 * N.r()) + N.g() * 0.05,
                    (0.04 + 0.34 * h * h) * force, N.g() * 0.11 * force, 9 + (int) (N.r() * 20), false);
            N.taille(i, 0.055f + 0.05f * N.r(), 0.018f, 0.05f).longueur(i, 1.25f).vol(i, 0.955f, 0.032f, 0f).couleur(i, N.r() < 0.45f ? 0xFFEBC0 : 0xFFA84E, 1f)
                    .fondu(i, 0.01f, 0.30f).auSol(i, sy - 0.68);
        }
    }

    /** Bouffée de poussière, de vapeur ou de brume : couleur, opacité, taille, durée. */
    private static void bouffee(double x, double y, double z, double vx, double vy, double vz, int couleur, float opaque, float taille, int vie) {
        if (!NueeRendu.pret()) {
            return;
        }
        int i = N.naitre(Nuee.BOUFFEE, Nuee.I_BOUFFEE + (int) (N.r() * 8), Nuee.FUMEE, sx + x, sy + y, sz + z, vx, vy, vz, vie, true);
        N.taille(i, taille * 0.45f, taille, 0.07f).vol(i, 0.94f, -0.0006f, 0.4f).couleur(i, couleur, opaque).fondu(i, vie * 0.12f, 0.25f).tourne(i, N.r() * 6.28f, N.g() * 0.012f)
                .auSol(i, sy - 0.7);
    }

    /** Lueur posée au sol (la lumière d'un feu sur ce qui l'entoure). */
    private static void lueurSol(double x, double y, double z, float taille, float force) {
        if (!NueeRendu.pret()) {
            return;
        }
        int i = N.naitre(Nuee.PLAT, Nuee.I_HALO, Nuee.LUEUR, x, y + 0.06, z, 0, 0, 0, 5, true);
        N.taille(i, taille, taille, 0.1f).couleur(i, 0xFF7A2C, force).fondu(i, 2f, 0.35f);
    }

    // ---------------------------------------------------------------------------------------------- le déroulé
    @SubscribeEvent
    public static void tick(TickEvent.ClientTickEvent e) {
        long d = System.nanoTime();
        if (e.phase == TickEvent.Phase.END && (!actif || t >= NOIR)) {
            feuxEpave();
        }
        tickCorps(e);
        if (MESURE && actif && e.phase == TickEvent.Phase.END) {
            tickNs = System.nanoTime() - d;
            noterTick();
        }
    }

    // ---------------------------------------------------------------------------------------------- mesure des images (essais)
    /** -Dheralisz.cine.perf : un CSV par tick (cine_perf.csv du dossier du jeu) : images, pire image, nos rendus, notre
     *  tick, ramasse-miettes (ms) ; pour trouver les saccades. */
    private static final boolean MESURE = System.getProperty("heralisz.cine.perf") != null;
    private static long imagePrec, imagePire, rendusNs, tickNs, gcPrec;
    private static int images;
    private static java.io.PrintWriter journal;

    @SubscribeEvent
    public static void imageCine(TickEvent.RenderTickEvent e) {
        if (!MESURE || !actif || e.phase != TickEvent.Phase.END) {
            return;
        }
        long n = System.nanoTime();
        if (imagePrec != 0) {
            images++;
            imagePire = Math.max(imagePire, n - imagePrec);
        }
        imagePrec = n;
    }

    /** Temps passé dans nos rendus (plateau, acteurs, épave), ajouté par TrainClient. */
    public static void rendus(long ns) {
        if (MESURE && actif) {
            rendusNs += ns;
        }
    }

    private static void noterTick() {
        try {
            if (journal == null) {
                journal = new java.io.PrintWriter(new java.io.FileWriter(new java.io.File(Minecraft.getInstance().gameDirectory, "cine_perf.csv")));
                journal.println("t;images;pire_ms;rendus_ms;tick_ms;gc_ms");
            }
            long gc = 0;
            for (var b : java.lang.management.ManagementFactory.getGarbageCollectorMXBeans()) {
                gc += Math.max(0, b.getCollectionTime());
            }
            journal.printf(java.util.Locale.ROOT, "%d;%d;%.1f;%.2f;%.2f;%d%n", t, images, imagePire / 1e6, rendusNs / 1e6, tickNs / 1e6,
                    gcPrec == 0 ? 0 : gc - gcPrec);
            journal.flush();
            gcPrec = gc;
        } catch (java.io.IOException ex) {
            HeraliszUtils.LOG.warn("Mesure de la cinématique : {}", ex.toString());
        }
        images = 0;
        imagePire = 0;
        rendusNs = 0;
    }

    private static void tickCorps(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (differe != null && !(mc.screen instanceof ReceivingLevelScreen)) {
            boolean memeMonde = differe == mc.level;
            differe = null;
            if (memeMonde) {
                demarrer();
            }
        }
        if (!actif) {
            return;
        }
        if (mc.level == null || mc.player == null || cam == null || mc.getCameraEntity() != cam) {
            finir();
            return;
        }
        avancerCamera();
        CineActeurs.tick();
        BrasFP.tick();
        BrasFP.pose = BrasFP.Pose.AUCUNE;
        roulisAvant = roulisCam;
        roulisCam = 0f;
        creux = 0f;
        PlateauRendu.rameTick();
        PlateauRendu.parcoursAvant = PlateauRendu.parcours;
        PlateauRendu.trainAvant = PlateauRendu.train;
        if (attente >= 0) {                                        // écran noir le temps que le spawn arrive, et que tout soit chargé
            boolean pret = mc.level.getChunkSource().hasChunk(Mth.floor(reveil.x) >> 4, Mth.floor(reveil.z) >> 4);
            if ((!charge() || !pret) && attente < 240) {
                attente++;
                return;
            }
            attente = -20;
        }
        if (attente < -1) {
            attente++;
            return;
        }
        if (mc.options.keyJump.isDown()) {
            if (++passer > 25) {
                finir();
                return;
            }
        } else {
            passer = 0;
        }
        if (roulement == null && t >= V_DEBUT && t < CHOC) {
            roulement = boucle(TrainSons.ROULEMENT.get(), 0.55f);
        }
        t++;
        String cap = System.getProperty("heralisz.cine.captures");
        if (cap != null && ("," + cap + ",").contains("," + t + ",")) {
            net.minecraft.client.Screenshot.grab(mc.gameDirectory, "cine_" + t + ".png", mc.getMainRenderTarget(), m -> {});
        }
        secousse = Math.max(0f, secousse * 0.85f - 0.05f);
        flash = Math.max(0f, flash * 0.72f - 0.02f);               // un éclair sec : en baissant tout droit, il laissait un voile gris une demi-seconde
        bandes = t < 20 ? t / 20f : t > FIN - 20 ? (FIN - t) / 20f : 1f;
        if (t <= 30) {
            noir = 1f - k(0, 30);
        } else if (t < NOIR - 30) {
            noir = 0f;
        }
        if (t >= V_DEBUT && t < T_DEBUT) {                          // la rame file dans le tunnel
            PlateauRendu.parcours += VITESSE;
            if (t % 19 == 0) {
                secousse = Math.max(secousse, 0.7f);                // joints des rails
            }
            PlateauRendu.dedans = gresillement(9.8f);
            lumiereActeurs = 9;
        }
        String dbg = System.getProperty("heralisz.cine.camdebug");          // essais : caméra fixe (repère du plateau)
        if (t < V_DEBUT) {
            gare(mc);
        } else if (t < V_FIN) {
            voiture(mc);
        } else if (t < C_DEBUT) {
            salle(mc);
        } else if (t < T_DEBUT) {
            cabine(mc);
        } else if (t < NOIR) {
            terminus(mc);
        } else if (t < REVEIL) {
            sombre(mc);
        } else {
            reveil(mc);
        }
        if (coupePlan) {                                            // nouveau plan : son penchant d'emblée
            roulisAvant = roulisCam;
        }
        if (PlateauRendu.visible) {
            lumieres();
        }
        if (t < V_DEBUT) {                                                  // à la gare, la rame bouge : les acteurs de la
            montrerMotrice(false);                                          // motrice (posés à l'arrêt) resteraient en l'air
        }
        if (t >= V_DEBUT) {                                                 // dans le train : jamais les bras à l'écran
            BrasFP.pose = BrasFP.Pose.AUCUNE;
        }
        if (t == C_DEBUT) {
            PlateauRendu.demanderEpave();                            // elle attendra au réveil
        }
        if (t >= V_DEBUT && t < NOIR) {
            peur();
        }
        if (dbg != null && t < NOIR) {                                      // « t0:x,y,z,tx,ty,tz;t1:... »
            String[] v = null;
            for (String morceau : dbg.split(";")) {
                String[] tv = morceau.split(":");
                if (t >= Integer.parseInt(tv[0])) {
                    v = tv[1].split(",");
                }
            }
            if (v != null) {
                plan(Double.parseDouble(v[0]), Double.parseDouble(v[1]), Double.parseDouble(v[2]), Double.parseDouble(v[3]),
                        Double.parseDouble(v[4]), Double.parseDouble(v[5]), 1f);
            }
        }
    }

    // ---------------------------------------------------------------------------------------------- la peur (sons)
    private static float phaseCoeur;

    /** Dans le train : le cœur bat un battement à la fois, de plus en plus vite quand il a peur, et son souffle suit. */
    private static void peur() {
        float bpm, vol, souffle;
        if (t < V_VITRE) {                                          // il reprend son souffle, le cœur ralentit
            bpm = Mth.lerp(k(V_DEBUT, V_DEBUT + 300), 118f, 76f);
            vol = 0.45f * k(V_DEBUT, V_DEBUT + 60) - 0.15f * k(V_DEBUT + 200, V_VITRE);
            souffle = Mth.lerp(k(V_DEBUT, V_DEBUT + 260), 0.75f, 0.1f);
        } else if (t < M_DEBUT) {                                   // la vitre : il s'emballe d'un coup, puis s'apaise un peu
            bpm = Mth.lerp(k(V_VITRE, V_VITRE + 70), 150f, 178f) - 55f * k(V_RELEVE + 8, V_RELEVE + 178);
            vol = 1f - 0.45f * k(V_RELEVE + 8, V_RELEVE + 178);
            souffle = Mth.lerp(k(V_VITRE + 10, V_VITRE + 40), 0.1f, 0.85f) - 0.45f * k(V_RELEVE + 18, V_RELEVE + 178);
        } else if (t < C_DEBUT) {                                   // la motrice : il s'arrête net, le cœur de plus en plus vite
            int pres = M_FURTIF + 108;                               // le mangeur lève la tête
            bpm = Mth.lerp(k(M_STOP, M_STOP + 90), 112f, 168f) + 18f * k(pres, pres + 6) * (1f - k(pres + 40, pres + 80));
            vol = Mth.lerp(k(M_STOP, M_STOP + 50), 0.5f, 1f);
            souffle = t < M_STOP ? 0.3f : t < M_FURTIF ? Mth.lerp(k(M_STOP, M_STOP + 30), 0.3f, 0.7f)
                    : t < M_PORTE ? Mth.lerp(k(M_FURTIF, M_FURTIF + 20), 0.7f, 0.18f)        // accroupi : il retient son souffle
                    : 0.45f;
        } else if (t < T_DEBUT) {                                   // la cabine : le « Hé », le fauteuil qui pivote, le cri
            bpm = Mth.lerp(k(C_DEBUT, C_CRI), 150f, 196f);
            vol = 1f;
            souffle = t < C_CRI ? 0.25f : Mth.lerp(k(C_CRI, C_CRI + 15), 0.25f, 1f);
        } else {                                                    // le terminus : vu de loin, il s'éteint
            bpm = 196f;
            vol = 1f - 0.75f * k(T_DEBUT + POV - 10, T_DEBUT + POV + 10);
            souffle = 1f - 0.8f * k(T_DEBUT + POV - 10, T_DEBUT + POV + 10);
        }
        if (coeur != null) {                                        // la boucle de la course s'efface
            coeur.vol(0.5f * (1f - k(V_DEBUT, V_DEBUT + 60)));
            if (t >= V_DEBUT + 60) {
                coeur.couper();
                coeur = null;
            }
        }
        if (essouffle != null) {
            essouffle.vol(Math.max(0f, souffle));
        }
        phaseCoeur += bpm / 1200f;                                  // 20 ticks par seconde
        if (phaseCoeur >= 1f) {
            phaseCoeur -= 1f;
            if (vol > 0.02f) {
                son(CineSons.BATTEMENT, 0.97f + R.nextFloat() * 0.06f, vol);
            }
        }
    }

    // ---------------------------------------------------------------------------------------------- animations du corps
    /** Le corps du joueur vu de dehors (tête visible) ; créé à la demande. */
    private static CineActeurs.Corps perso() {
        if (CineActeurs.corps == null) {
            CineActeurs.corps = new CineActeurs.Corps();
        }
        CineActeurs.Corps c = CineActeurs.corps;
        c.visible = true;
        c.tete = true;
        return c;
    }

    /** Pas (marche ou course) : jambes et bras en opposition ; amp : ampleur ; bras : bras levés en garde (peur). */
    private static void pas(CineActeurs.Corps c, float phase, float amp, float bras) {
        float s = Mth.sin(phase);
        c.a("jambe_g", -amp * s, 0, -0.03f);
        c.a("jambe_d", amp * s, 0, 0.03f);
        c.a("bras_g", amp * 0.85f * s - bras, -0.1f * bras, -0.08f);
        c.a("bras_d", -amp * 0.85f * s - bras, 0.1f * bras, 0.08f);
    }

    /** Il court, terrifié : grandes enjambées, buste penché, regard par-dessus l'épaule (arriere 0..1). */
    private static void course(CineActeurs.Corps c, float phase, float arriere) {
        pas(c, phase, 1.05f, 0.25f);
        c.pivot = 0f;
        c.tangage = 11f;
        c.a("tete", -0.15f + 0.05f * Mth.sin(phase * 2), 1.7f * arriere, 0);
        c.a("corps", 0, 0.35f * arriere, 0);
    }

    /** Il marche lentement, apeuré : petits pas, bras un peu levés, la tête qui balaie à gauche et à droite. */
    private static void marchePeur(CineActeurs.Corps c, float phase, float regard) {
        pas(c, phase, 0.38f, 0.35f);
        c.pivot = 0f;
        c.tangage = 3f;
        c.a("tete", 0.05f, regard, 0);
        c.a("corps", 0, 0.2f * regard, 0);
    }

    /** Accroupi, il longe la paroi (pas courts, buste penché, bras près du corps). */
    private static void furtif(CineActeurs.Corps c, float phase, float regard) {
        float s = Mth.sin(phase);
        c.pivot = 0.703f;
        c.tangage = 24f;
        c.a("jambe_g", -0.55f - 0.3f * s, 0, -0.05f);
        c.a("jambe_d", -0.55f + 0.3f * s, 0, 0.05f);
        c.a("bras_g", -0.6f + 0.15f * s, 0, -0.1f);
        c.a("bras_d", -0.6f - 0.15f * s, 0, 0.1f);
        c.a("tete", -0.35f, regard, 0);
        c.a("corps", 0, 0, 0);
    }

    /** Debout, immobile, le souffle court ; regard (radians, lacet de la tête). */
    private static void debout(CineActeurs.Corps c, float regard, float haletement) {
        c.pivot = 0f;
        c.tangage = 2f + 2f * haletement * Mth.sin(t * 0.8f);
        c.a("jambe_g", 0, 0, -0.04f);
        c.a("jambe_d", 0, 0, 0.04f);
        c.a("bras_g", -0.15f, 0, -0.12f);
        c.a("bras_d", -0.1f, 0, 0.12f);
        c.a("tete", 0.08f * haletement * Mth.sin(t * 0.8f), regard, 0);
        c.a("corps", 0, 0, 0);
    }

    // ---------------------------------------------------------------------------------------------- 0 : la gare (ouverture)
    // Un plan large d'abord : la gare déserte, la nuit, lui qui court sur le quai, loin derrière lui des yeux rouges. Puis par ses
    // yeux : il court, essoufflé ; il se retourne ; la horde ; il fonce dans la voiture de queue, jusqu'à la vitre du bout ; le train
    // démarre avant qu'ils soient là, lentement : ils le rattrapent, s'empilent, tombent, l'un saute la main tendue… et rate. Du quai,
    // on voit la rame partir, la horde derrière elle dans la lumière des lampes. Il se retourne et avance, épuisé, jusqu'à sa voiture
    // (le tunnel arrive pendant qu'il marche : aucune coupure).
    private static final int G_LARGE = 64, G_PORTE = 221, G_FERME = 250, G_DEPART = 258, G_SAUT = 296, G_QUAI = 350, G_VITRE = 404, G_RETOURNE = 440;
    private static final double PORTE_X = PlateauRendu.QUEUE - 9.6, PORTE_Z = 2.16;      // porte arrière droite, voiture de queue
    private static final double BOUT_X = PlateauRendu.QUEUE - 11.07;                     // vitre du bout de la voiture de queue
    private static final double DEPART_X = -95, COURSE = (PORTE_X - DEPART_X) / G_PORTE;  // ~0,28 bloc/tick : un sprint
    private static final float FOULEE = 0.46f;                                            // radians de foulée par tick

    /** La horde : 24 morts aux yeux rouges, à 40-55 blocs derrière lui, sur la voie et le bas-côté. */
    private static void horde() {
        if (!HORDE.isEmpty()) {
            return;
        }
        for (int i = 0; i < 24; i++) {
            Goule g = new Goule(TENUES[(i * 5 + 4) % TENUES.length]);
            g.yeuxRouges();
            double x = i == 0 ? DEPART_X - 54 : DEPART_X - 42 - R.nextFloat() * 14;
            g.place(x, -0.72, -2.4 + R.nextFloat() * 4.6, -90f);
            g.figer();
            HORDE.add(g);
            CineActeurs.GOULES.add(g);
        }
    }

    /** Hauteur du sol à l'abscisse x pour quelqu'un sur le quai (le ballast avant la rampe). */
    private static double solQuai(double x, double z) {
        if (z < 2.6) {
            return -0.72;
        }
        double q0 = PlateauRendu.GARE_QUAI0;
        return x >= q0 ? PlateauRendu.QUAI : x <= q0 - 7 ? -0.72 : Mth.lerp((x - (q0 - 7)) / 7.0, -0.72, PlateauRendu.QUAI);
    }

    /** Par ses yeux : la caméra aux yeux du corps, le regard selon son lacet + celui de la tête (degrés) et un tangage. */
    private static void yeux(CineActeurs.Corps c, float lacetTete, float tangage, float lissage) {
        Vec3 o = c.oeil(1f);
        double y = Math.toRadians(c.lacet + lacetTete), p = Math.toRadians(tangage);
        double dx = -Math.sin(y) * Math.cos(p), dz = Math.cos(y) * Math.cos(p), dy = -Math.sin(p);
        plan(o.x, o.y, o.z, o.x + dx * 6, o.y + dy * 6, o.z + dz * 6, lissage);
    }

    /** Par ses yeux, depuis (x, y, z) du plateau : lacet (convention des entités : 0 = +z, -90 = +x) et tangage (degrés). */
    private static void regard(double x, double y, double z, float lacet, float tangage, float lissage) {
        double ly = Math.toRadians(lacet), p = Math.toRadians(tangage);
        plan(x, y, z, x - Math.sin(ly) * Math.cos(p) * 6, y - Math.sin(p) * 6, z + Math.cos(ly) * Math.cos(p) * 6, lissage);
    }

    /** Paupières lourdes : de courts noirs (il s'endort debout) aux instants donnés (début de chaque clignement). */
    private static void paupieres(int... debuts) {
        for (int d : debuts) {
            if (t >= d && t < d + 14) {
                float a = (t - d) / 14f;
                noir = Math.max(noir, a < 0.45f ? a / 0.45f : 1f - (a - 0.45f) / 0.55f);
            }
        }
    }

    /** Regard par-dessus l'épaule, centré sur `centre` : il tourne la tête doucement, regarde, revient (0..1). */
    private static float regardEpaule(int centre) {
        float d = Math.abs(t - centre);
        return d >= 22 ? 0f : lisse(Math.min(1f, (22 - d) / 12f));
    }

    private static void gare(Minecraft mc) {
        if (PlateauRendu.mode != 2) {                              // mise en place
            PlateauRendu.mode = 2;
            PlateauRendu.train = PlateauRendu.trainAvant = 0;
            PlateauRendu.parcours = PlateauRendu.parcoursAvant = 0;
            PlateauRendu.dedans = 11f;
            PlateauRendu.phares = 1f;
            PlateauRendu.portesLaterales_queue[3] = 1f;
            lumiereActeurs = 7;
        }
        horde();
        if (horde == null) {
            horde = boucle(CineSons.HORDE.get(), 0.25f);
            souffle = boucle(CineSons.SOUFFLE_COURSE.get(), 1f);          // le halètement de la course
            coeur = boucle(CineSons.COEUR_RAPIDE.get(), 0.7f);
        }
        if (essouffle == null && t >= G_PORTE + 6) {                 // dans le train : il reprend son souffle
            essouffle = boucle(CineSons.ESSOUFFLEMENT.get(), 0f);
        }
        if (souffle != null) {
            float a = k(G_PORTE + 6, G_PORTE + 46);
            souffle.vol(t < G_LARGE ? 0.35f : 1f - a);
            if (a >= 1f) {
                souffle.couper();
                souffle = null;
            }
        }
        PlateauRendu.dedans = t >= G_PORTE && (t < G_QUAI || t >= G_VITRE) ? 8.8f : 11f;
        double xt = PlateauRendu.train;
        CineActeurs.Corps c = perso();
        c.tete = false;
        c.visible = false;
        c.lumiere = 8;
        boolean large = t < G_LARGE, quai = t >= G_QUAI && t < G_VITRE;
        embarque = t >= G_PORTE && !quai;
        double rearX = BOUT_X - 0.45 + xt;                          // arrière du train (tampons), qui s'éloigne au départ
        // --------------------------------------------------- lui
        float regardArriere = 0f, tangageVue = 3f;
        if (t < G_PORTE) {                                         // il court, il court
            float ph = t * FOULEE;
            c.x = DEPART_X + COURSE * t;
            c.z = c.x < -62 ? 4.4 : Mth.lerp(Mth.clamp((c.x + 62) / 25.0, 0, 1), 4.4, 3.3);
            float bob = Mth.sin(ph);
            c.y = solQuai(c.x, c.z) + 0.045 * bob * bob;            // le pas qui secoue, sans à-coup
            c.lacet = -90f;
            regardArriere = Math.max(regardEpaule(96), regardEpaule(166));
            course(c, ph, large ? regardEpaule(34) : 0f);
            roulisCam = large ? 0f : 1.6f * Mth.sin(ph) * (1 - regardArriere);
            tangageVue = 3f + 1.2f * Mth.cos(ph * 2) + 4f * regardArriere;
            BrasFP.pose = large ? BrasFP.Pose.AUCUNE : BrasFP.Pose.COURSE;
            BrasFP.phase = ph;
            BrasFP.ampleur = 1f - 0.7f * regardArriere;
            if ((int) (ph / Mth.PI) != (int) ((ph - FOULEE) / Mth.PI)) {        // un pas à chaque demi-foulée
                son(CineSons.PAS_COURSE, 0.95f + R.nextFloat() * 0.1f, large ? 0.35f : 0.75f);
            }
        } else if (t < 266) {                                      // il tourne dans la porte, fonce vers la vitre du bout
            float a = k(G_PORTE, G_PORTE + 12);                     // le virage dans la porte (vers l'intérieur)
            float b = k(G_PORTE + 8, 264);                           // la course jusqu'au bout de la voiture
            c.x = Mth.lerp(b, PORTE_X, BOUT_X + 0.55) + xt;
            c.z = Mth.lerp(a, 3.3, 1.1) - 0.72 * b;
            c.y = Mth.lerp(a, PlateauRendu.QUAI, PL);
            c.lacet = -90f - 90f * a - 90f * lisse(k(G_PORTE + 10, 258));   // face à la porte, puis vers le bout
            BrasFP.pose = BrasFP.Pose.COURSE;
            BrasFP.phase = t * FOULEE;
            BrasFP.ampleur = 1f - 0.6f * b;
            tangageVue = 3f + 4f * b;
            if (t == G_PORTE + 3) {
                son(CineSons.PAS_COURSE, 0.8f, 1f);
            }
        } else if (t < G_RETOURNE) {                               // à la vitre du bout : la horde arrive ; le départ
            c.x = BOUT_X + 0.55 + xt;
            c.z = 0.38;
            c.y = PL;
            c.lacet = -270f;
            BrasFP.pose = quai ? BrasFP.Pose.AUCUNE : BrasFP.Pose.VITRE;
            BrasFP.phase = t;
            tangageVue = t >= 285 && t < 340 ? 12f : 5f;            // il baisse les yeux sur ceux qui s'agrippent
        } else {                                                   // il recule, se retourne, et s'en va, épuisé
            float a = k(G_RETOURNE, G_RETOURNE + 30);
            c.x = BOUT_X + 0.55 + 1.2 * a + Math.max(0, (t - G_RETOURNE - 30) * 0.08) + xt;
            c.z = 0.38 - 0.38 * a;
            c.y = PL;
            c.lacet = Mth.lerp(lisse(a), -270f, -450f);
            BrasFP.pose = BrasFP.Pose.MARCHE;
            BrasFP.phase = t * 0.28f;
            BrasFP.ampleur = 0.5f;
            tangageVue = 9f + 3f * Mth.sin(t * 0.07f);
        }
        PlateauRendu.portesLaterales_queue[3] = t < G_FERME ? 1f : 1f - k(G_FERME, G_FERME + 14);
        if (t == G_FERME) {
            son(CineSons.PORTE_PNEUMATIQUE, 1f, 1f);
        }
        if (t >= G_RETOURNE + 30) {                                // la cloison du vestibule s'ouvre devant lui
            PlateauRendu.cloisonArQueue = Mth.clamp((float) ((c.x - xt) - (PlateauRendu.QUEUE - 7.3 - 1.8)) / 1.4f, 0f, 1f);
        }
        // --------------------------------------------------- le train : il démarre avant qu'ils soient là, lentement
        double vTrain = t >= G_DEPART ? Math.min(0.55, 0.004 * (t - G_DEPART)) : 0;
        if (t >= G_DEPART) {
            if (t == G_DEPART) {
                son(CineSons.DEMARRAGE, 1f, 1f);
                secousse = 4f;
            }
            PlateauRendu.train += vTrain;
            PlateauRendu.parcours += vTrain;
            if (roulement == null && t > G_DEPART + 30) {
                roulement = boucle(TrainSons.ROULEMENT.get(), 0.25f);
            }
            if (t < G_VITRE && t % 2 == 0) {                          // vapeur et poussière sous les caisses
                bouffee(xt + PlateauRendu.QUEUE - 8 + R.nextFloat() * 14, -0.35, R.nextBoolean() ? 1.7 : -1.7, 0.02, 0.012, 0, 0x5C6470, 0.20f, 1.6f + R.nextFloat(), 46);
            }
        }
        // --------------------------------------------------- la horde : elle court, rattrape, s'empile, tombe, renonce
        for (int i = 0; i < HORDE.size(); i++) {
            Goule g = HORDE.get(i);
            if (i == 0 && t >= G_SAUT) {
                continue;                                         // le sauteur : traité à part
            }
            double vitesse = i == 0 ? 0.42 : 0.31 + 0.022 * (i % 4);
            int couche = i % 3;                                    // une fois collés au train : au sol, grimpés, au sommet
            double place = rearX - 0.62 - 0.72 * ((i / 3) % 4);
            boolean colle = g.x >= place - 0.15;
            boolean lache = vTrain > vitesse + 0.02 || (t > G_SAUT + 10 && couche > 0);
            float ph = t * (0.50f + 0.02f * (i % 5)) + i * 1.7f;
            if (!lache && !colle) {                                // la course
                g.x = Math.min(place, g.x + vitesse);
                g.z += (Mth.clamp(g.z, -1.4, 1.4) - g.z) * 0.05;
                g.lacet = -90f + 7f * Mth.sin(t * 0.1f + i);
                g.tangage = 0f;
                Gestes.course(g, ph, i, 1f);
                Gestes.auSol(g, -0.72 + 0.05 * Math.abs(Mth.cos(ph)));
                g.compteur = 0;
            } else if (!lache) {                                   // collés à l'arrière : ils suivent, grimpent, griffent
                g.x = place;
                double haut = couche == 0 ? 0 : couche == 1 ? 0.85 : 1.55;
                g.y = Mth.lerp(0.2, g.y, -0.72 + haut);
                g.lacet = -90f;
                g.tangage = couche == 0 ? 4f : 22f + 14f * couche;
                Gestes.grimpe(g, t * 0.45f, i);
                if ((t + i * 7) % 61 == 0) {                       // il y en a qui tombent, et qui se relèvent
                    g.y -= 0.6;
                }
            } else {                                               // le train prend trop de vitesse : ils retombent, renoncent
                g.compteur++;
                float a = Math.min(1f, g.compteur / 20f);
                g.tangage = couche > 0 && g.compteur < 18 ? 62f * Mth.sin(a * Mth.PI) : Mth.lerp(a, g.tangage, 0f);
                if (g.compteur < 78) {
                    g.x += vitesse * (1 - g.compteur / 78f);
                    Gestes.course(g, ph, i, 1f);
                } else {
                    Gestes.voute(g, t * 0.08f, i);
                }
                if (g.compteur > 18) {
                    Gestes.auSol(g, -0.72);
                } else {
                    g.y = Mth.lerp(a, g.y, -0.72);
                }
            }
        }
        if (t >= G_SAUT && !HORDE.isEmpty()) {
            sauteur(HORDE.get(0), rearX);
        }
        // --------------------------------------------------- sons
        if (horde != null) {
            float loin = (float) Mth.clamp(0.25 + 0.75 * (t - 20) / 300.0, 0.25, 1.0);
            horde.vol(loin * (t > 380 ? 1f - 0.85f * k(380, G_RETOURNE) : 1f));
        }
        if (t == 30 || t == 120 || t == 268 || t == 312 || t == G_SAUT) {
            son(CineSons.GOULE_HURLEMENT, 0.85f + R.nextFloat() * 0.3f, t < 200 ? 0.45f : 0.8f);
        }
        if (t >= 285 && t < 325 && t % 9 == 0) {
            son(CineSons.FRAPPE_VITRE, 0.8f + R.nextFloat() * 0.3f, 0.5f);
        }
        if (essouffle != null) {
            essouffle.vol(Math.min(k(G_PORTE + 6, G_PORTE + 46), t < G_RETOURNE ? 1f : 0.85f));
        }
        if (coeur != null) {
            coeur.vol(t < 380 ? 0.85f : Mth.lerp(k(380, G_RETOURNE + 60), 0.85f, 0.5f));
        }
        paupieres(496);
        // --------------------------------------------------- cadrages
        if (large) {                                                // de haut, par-dessus la voie : la gare, lui, eux
            c.visible = c.tete = true;
            float a = k(0, G_LARGE + 20);
            plan(Mth.lerp(a, -66.0, -69.5), Mth.lerp(a, 4.9, 2.7), Mth.lerp(a, -5.2, -2.6), Mth.lerp(a, -88, c.x - 3), Mth.lerp(a, 2.5, 1.9), Mth.lerp(a, 3.0, 3.4),
                    t < 2 ? 1f : 0.35f);
        } else if (quai) {                                          // du quai, dans leur dos : la rame s'en va, ils courent derrière ses feux
            float a = (t - G_QUAI) / (float) (G_VITRE - G_QUAI);
            plan(Mth.lerp(a, -31.0, -25.0), Mth.lerp(a, 2.35, 2.7), Mth.lerp(a, 5.2, 4.6), rearX + 2, 1.7, 0.0, t == G_QUAI ? 1f : 0.45f);
        } else {
            yeux(c, 150f * regardArriere, tangageVue, t == G_LARGE || t == G_VITRE ? 1f : 0.99f);
        }
    }

    /** Le plus rapide de la horde : il rattrape l'arrière du train, bondit la main tendue vers la vitre… le train a pris
     *  trop de vitesse : il retombe sur la voie et roule. */
    private static void sauteur(Goule g, double rearX) {
        int u = t - G_SAUT;
        if (u == 0) {
            son(CineSons.SAUT_ZOMBIE, 1f, 1f);
            sauteurX = g.x;
            sauteurZ = g.z;
        }
        if (u < 18) {                                             // le bond : il monte vers la vitre, le bras tendu
            float a = u / 18f;
            g.x = Mth.lerp(0.35, g.x, rearX - 0.75 - 0.014 * u * u);  // tout près… et la vitre s'éloigne
            sauteurX = g.x;
            g.z = Mth.lerp(a, sauteurZ, 0.3);
            g.y = -0.72 + 1.75 * Mth.sin(a * Mth.PI * 0.85f);
            g.lacet = -90f;
            g.tangage = 26f * a;
            Gestes.grimpe(g, t * 0.35f, 0);
            g.a("bras_d", -2.75f, 0, 0.12f);                         // la main tendue vers la vitre qui s'éloigne
            g.a("tete", -0.55f, 0, 0.1f);
            g.machoire = 1f;
            return;
        }
        float a = k(G_SAUT + 18, G_SAUT + 40);                     // il retombe, roule sur le ballast, reste à terre
        g.x = sauteurX + 1.6 * a;
        g.y = Mth.lerp(a, -0.72 + 0.5, -0.62) + 0.25 * Mth.sin(a * Mth.PI);
        g.tangage = 30f + 58f * a;
        g.roulis = 50f * Mth.sin(a * 5f) * (1 - a);
        Gestes.course(g, t * 0.3f * (1 - a), 0, 0.4f);
        g.a("bras_d", -2.6f * (1 - a), 0, 0.2f);
        if (u == 24) {
            bouffee(g.x, -0.5, g.z, 0.05, 0.03, 0, 0x6A6258, 0.35f, 2.2f, 40);
        }
    }

    // ---------------------------------------------------------------------------------------------- 1 : la voiture, le tunnel
    private static final int V_DEBUT = 530, V_VITRE = 870;
    /** La vitre : gros plan ; le pilier (la tête se détache) ; le corps part ; la tête glisse ; se coince ; tombe ; plan large ; il se relève. */
    private static final int V_GROS = V_VITRE + 92, V_PILIER = V_VITRE + 110, V_ARRACHE = V_VITRE + 127, V_GLISSE = V_VITRE + 138, V_COINCE = V_GLISSE + 62, V_TOMBE = V_COINCE + 12,
            V_LARGE = V_TOMBE + 12, V_RELEVE = V_LARGE + 24, V_FIN = V_RELEVE + 208;
    /** Un plan du dehors pendant qu'il marche : la motrice, de face, qui file dans le tunnel. */
    private static final int V_DEHORS = V_DEBUT + 108, V_DEDANS = V_DEHORS + 56;

    private static void voiture(Minecraft mc) {
        embarque = false;
        if (PlateauRendu.mode != 0) {                              // la rame entre dans le tunnel : le tunnel sans fin
            PlateauRendu.mode = 0;
            double xt = PlateauRendu.train;
            PlateauRendu.train = PlateauRendu.trainAvant = 0;
            PlateauRendu.portesLaterales_queue[3] = 0f;
            CineActeurs.GOULES.removeAll(HORDE);
            HORDE.clear();
            if (horde != null) {
                horde.couper();
                horde = null;
            }
            if (roulement != null) {
                roulement.vol(0.55f);
            }
            montrerMotrice(true);                                  // la rame est recalée sur 0 : ils sont à leur place
            CineActeurs.Corps c = perso();
            c.x -= xt;                                             // même place dans le train
            c.xo -= xt;
            bx -= xt;
            cam.setPos(cam.getX() - xt, cam.getY(), cam.getZ());
            cam.xo -= xt;
        }
        CineActeurs.Corps c = perso();
        c.tete = false;
        c.lumiere = -1;
        if (t < V_VITRE) {                                        // par ses yeux : il traverse, épuisé, jusqu'à sa voiture
            double x0 = PlateauRendu.QUEUE - 11.07 + 0.55 + 1.2 + (V_DEBUT - G_RETOURNE - 30) * 0.08;
            float a = (t - V_DEBUT) / (float) (V_VITRE - 22 - V_DEBUT);
            c.x = Mth.lerp(Math.min(1f, a), x0, 1.0);
            c.z = 0.1 * Mth.sin(t * 0.02f);
            if (t >= V_VITRE - 22) {                              // il ralentit, s'arrête dans l'allée
                float b = k(V_VITRE - 22, V_VITRE - 6);
                c.x = Mth.lerp(b, 1.0, 1.5);
                c.z = Mth.lerp(b, 0.0, 0.1);
            }
            c.y = PL;
            c.lacet = -90f;
            marchePeur(c, t * 0.3f, 0f);
            c.a("tete", 0.2f, 0, 0);
            paupieres(V_DEBUT + 62, V_DEBUT + 214);
            double qx = c.x - PlateauRendu.QUEUE;                   // les portes s'ouvrent devant lui
            PlateauRendu.cloisonArQueue = 1f;
            PlateauRendu.cloisonAvQueue = Mth.clamp((float) (qx - 5.2) / 1.4f, 0f, 1f);
            PlateauRendu.porteAvQueue = Mth.clamp((float) (qx - 9.2) / 1.4f, 0f, 1f);
            PlateauRendu.porteArJoueur = Mth.clamp((float) (c.x - (-13.0)) / 1.4f, 0f, 1f);
            PlateauRendu.cloisonArJoueur = Mth.clamp((float) (c.x - (-9.4)) / 1.4f, 0f, 1f);
            for (double seuil : new double[]{PlateauRendu.QUEUE + 5.2, PlateauRendu.QUEUE + 9.2, -13.0, -9.4}) {
                if (Math.abs(c.x - seuil) < 0.05) {
                    son(CineSons.PORTE_COULISSANTE, 0.92f + R.nextFloat() * 0.1f, 0.8f);
                }
            }
            if (t % 14 == 0) {
                son(CineSons.PAS, 0.88f + R.nextFloat() * 0.1f, 0.4f);
            }
            c.visible = false;
            BrasFP.pose = BrasFP.Pose.MARCHE;
            BrasFP.phase = t * 0.3f;
            BrasFP.ampleur = 0.55f;
            if (t >= V_DEHORS && t < V_DEDANS) {                    // du dehors : la motrice de face, les lampes qui défilent
                float b = (t - V_DEHORS) / (float) (V_DEDANS - V_DEHORS);
                BrasFP.pose = BrasFP.Pose.AUCUNE;
                plan(T + NEZ + Mth.lerp(b, 9.0, 4.2), Mth.lerp(b, 0.9, 2.3), Mth.lerp(b, -2.6, -3.2), T + NEZ - 3, Mth.lerp(b, 2.3, 2.1), 0.0, t == V_DEHORS ? 1f : 0.4f);
                secousse = Math.max(secousse, 1.2f);
                return;
            }
            if (t >= V_VITRE - 12) {                              // d'un coup, il tourne la tête vers la vitre
                BrasFP.pose = BrasFP.Pose.AUCUNE;
                float r = lisse(k(V_VITRE - 12, V_VITRE - 2));
                regard(c.x, YEUX, c.z, Mth.lerp(r, -90f, -14f), Mth.lerp(r, 6f, -6f), 0.99f);
            } else {
                float r = 35f * Mth.sin((t - V_DEBUT) / 38f);           // il regarde les vitres noires, à gauche, à droite
                yeux(c, r, 7f + 2f * Mth.sin(t * 0.09f), t == V_DEDANS ? 1f : 0.12f);
            }
            return;
        }
        vitre(mc);                                                 // le mort de la vitre (choc, frappes, arrachement)
        int v = t - V_VITRE;
        c.tete = false;
        c.visible = false;
        if (v < 14) {                                              // le choc : il lève les mains, toujours debout
            BrasFP.pose = BrasFP.Pose.TREMBLE;
            plan(1.5, YEUX - 0.04 * k(V_VITRE, V_VITRE + 6), 0.1 - 0.12 * k(V_VITRE, V_VITRE + 14), VX, VY, VZ, 0.6f);
            return;
        }
        if (v < 80) {                                              // il recule en fixant la vitre, trébuche, tombe assis
            float r = k(V_VITRE + 14, V_VITRE + 46), f = k(V_VITRE + 46, V_VITRE + 64);
            double z = f > 0 ? Mth.lerp(f, -0.4, -0.75) : Mth.lerp(r, -0.02, -0.4);
            double y = Mth.lerp(f, YEUX - 0.04, PL + 0.98) + (f > 0 ? 0 : 0.03 * Mth.sin(v * 0.9f));
            float bascule = Mth.sin(f * Mth.PI);
            roulisCam = -16f * bascule;
            BrasFP.pose = f > 0.1f && f < 0.95f ? BrasFP.Pose.AUCUNE : BrasFP.Pose.TREMBLE;
            BrasFP.phase = t;
            if (v >= 64) {                                         // assis : ses jambes devant lui
                reculChute(c, 1f);
                c.visible = true;
                c.bras = false;
            }
            if (v == 20) {
                son(CineSons.SOUFFLE_PANIQUE, 1f, 0.9f);
            }
            if (v == 52) {                                         // le talon accroche
                son(CineSons.PAS, 0.7f, 1f);
            }
            if (v == 63) {
                son(CineSons.CHUTE_BANQUETTE, 1f, 1f);
                secousse = 7f;
            }
            double ty = v < 64 ? VY + 2.6 * bascule : v < 72 ? PL + 0.25 : VY;
            double tz = v < 64 ? VZ - 0.8 * bascule : v < 72 ? 0.4 : VZ;
            plan(1.5, y, z, v >= 64 && v < 72 ? 1.6 : VX, ty, tz, 0.35f);
            return;
        }
        if (t < V_GROS || t >= V_LARGE && t < V_RELEVE) {          // assis par terre : il frappe ; plus tard, la vitre vide et sa traînée
            reculChute(c, 1f);
            c.visible = true;
            c.bras = false;
            Vec3 o = c.oeil(1f);
            plan(o.x, o.y, o.z, VX, VY - 0.1, VZ, t == V_LARGE ? 1f : 0.25f);
            return;
        }
        if (t < V_LARGE) {                                         // gros plan, au-dessus de la tablette : la tête, à un bloc
            grosPlan();
            return;
        }
        fov = -1;
        c.bras = true;
        v = t - V_RELEVE;
        PlateauRendu.dedans = gresillement(Mth.lerp(k(V_RELEVE, V_RELEVE + 30), SOMBRE, 9.8f));
        if (v < 80) {                                              // il se relève, regarde partout, effrayé
            float a = k(V_RELEVE, V_RELEVE + 26);
            if (v == 2) {
                son(CineSons.TISSU, 1f, 0.9f);
            }
            double y = Mth.lerp(a, PL + 0.98, YEUX) + 0.02 * Mth.sin(t * 0.8f);       // il se relève
            float lacet = v < 28 ? 0f : v < 42 ? 70f * k(V_RELEVE + 28, V_RELEVE + 40)
                    : v < 60 ? Mth.lerp(k(V_RELEVE + 42, V_RELEVE + 56), 70f, -75f) : Mth.lerp(k(V_RELEVE + 60, V_RELEVE + 78), -75f, -90f);
            regard(1.65, y, Mth.lerp(a, -0.75, -0.3), lacet, Mth.lerp(a, -12f, 4f), 0.2f);
            return;
        }
        // il traverse jusqu'à la motrice, lentement, les portes s'ouvrent devant lui
        float a = (v - 80) / (float) (V_FIN - V_RELEVE - 80);
        double x = Mth.lerp(a, 1.65, T_ARR + 0.6), z = Mth.lerp(Math.min(1, (v - 80) / 20f), -0.3, 0.0);
        PlateauRendu.porteCloison = Mth.clamp((float) (x - 4.8) / 1.6f, 0f, 1f);
        PlateauRendu.porteBout = Mth.clamp((float) (x - 8.6) / 1.6f, 0f, 1f);
        PlateauRendu.porteArriereTete = Mth.clamp((float) (x - 9.6) / 1.6f, 0f, 1f);
        for (double seuil : new double[]{4.8, 8.6, 9.6}) {
            if (Math.abs(x - seuil) < 0.047) {
                son(CineSons.PORTE_COULISSANTE, 0.92f + R.nextFloat() * 0.1f, 0.8f);
            }
        }
        if (t % 14 == 0) {
            son(CineSons.PAS, 0.95f, 0.4f);
        }
        regard(x, YEUX + 0.03 * Mth.sin(t * 0.33f), z, -90f + 32f * Mth.sin(t * 0.04f), 4f, v == 80 ? 0.6f : 0.15f);
    }

    /** Gros plan sur la vitre, à hauteur du visage : il recule d'un coup au choc du pilier, puis suit la tête en s'approchant un peu. */
    private static void grosPlan() {
        double recul = 0.10 * k(V_PILIER, V_PILIER + 3) * (1 - k(V_PILIER + 8, V_GLISSE)) - 0.12 * k(V_GLISSE, V_COINCE);
        double a = glisse(), suit = 0.35;
        plan(VX + 0.03 - 0.12 * k(V_GLISSE, V_COINCE), VY - 0.02 - 0.06 * k(V_GLISSE, V_COINCE), 0.98 - recul, VX - 0.02 + suit * (teteX(a) - teteX(0)) * 0.6,
                VY - 0.10 + suit * (teteY(a) - teteY(0)), VZ, t == V_GROS ? 1f : 0.25f);
    }

    /** Il recule devant la vitre (a 0..0,55), son talon accroche (0,55..0,7), il tombe assis dans l'allée (0,7..1), les
     *  jambes vers la vitre, en appui sur les mains. */
    private static void reculChute(CineActeurs.Corps c, float a) {
        c.lacet = 0f;
        c.x = 1.6;
        c.z = Mth.lerp(lisse(Math.min(1, a / 0.7f)), 0.1, -0.75);
        if (a < 0.55f) {
            float b = a / 0.55f;
            pas(c, b * 9f, -0.45f, 1.3f);                          // pas en arrière, les mains en garde
            c.pivot = 0f;
            c.tangage = -6f;
            c.y = PL;
            c.a("tete", -0.2f, 0.15f * Mth.sin(b * 6f), 0);
        } else {
            float b = lisse((a - 0.55f) / 0.45f);
            c.pivot = 0.703f;
            c.y = PL + (0.12f - 0.703f) * b;
            c.tangage = -38f * Mth.sin(b * Mth.PI) - 14f * b;
            float jambes = Mth.sin(b * Mth.PI) * 0.6f + b * 1.45f;
            c.a("jambe_g", -jambes, 0, -0.08f);
            c.a("jambe_d", -jambes * 0.92f, 0, 0.1f);
            c.a("bras_g", Mth.lerp(b, -1.3f, 0.55f), 0, -0.35f);    // les mains partent en arrière pour se rattraper
            c.a("bras_d", Mth.lerp(b, -1.3f, 0.55f), 0, 0.35f);
            c.a("tete", 0.25f * b, 0, 0);
        }
    }

    /** Lumière de la voiture après le choc du pilier (elle a faibli) ; elle revient quand il se relève. */
    private static final float SOMBRE = 4.6f;
    private static final int[] COUPS = {15, 41, 56, 69, 80, 97, 104}, COUPS_G = {15, 41, 69, 97}, COUPS_D = {56, 80, 104};

    /** Avancée de la tête sur la vitre (0..1) : elle colle, lâche, recolle (quatre à-coups). */
    private static double glisse() {
        double s = Mth.clamp((t - V_GLISSE) / (double) (V_COINCE - V_GLISSE), 0, 1);
        return s - 0.036 * Math.sin(s * Math.PI * 8);
    }

    /** Chemin du visage sur le verre : vers l'arrière du train (le vent) et vers le bas, sous la barre, jusqu'à l'angle de la baie. */
    private static double teteX(double a) {
        return VX + 0.36 - 0.79 * a;
    }

    private static double teteY(double a) {
        return VY - 0.05 - 0.30 * Math.pow(Math.max(0, a), 1.6);
    }

    /** Le mort de la vitre. Collé au verre, il frappe ; un pilier du tunnel l'accroche (V_PILIER) : le cou lâche, la tête reste collée à la
     *  vitre, le corps sans tête s'agrippe encore une seconde à côté d'elle, puis part d'un coup (V_ARRACHE). Seule, elle claque des
     *  dents, puis glisse (V_GLISSE) en basculant, laisse sa traînée et des coulures, se coince dans l'angle (V_COINCE), tombe (V_TOMBE). */
    private static void vitre(Minecraft mc) {
        int v = t - V_VITRE;
        if (t >= V_PILIER && t < V_RELEVE) {
            PlateauRendu.dedans = t < V_PILIER + 10 && (t & 3) < 2 ? 1.5f : gresillement(SOMBRE);
        }
        if (t < V_PILIER) {
            collee(v);
            return;
        }
        if (t == V_PILIER) {
            son(CineSons.CHOC_PILIER, 1f, 1f);
            son(CineSons.DECHIREMENT, 1f, 1f);
            secousse = 7f;
            flash = 0.30f;
            // l'éclaboussure part du cou, autour de la tête ; des lambeaux restent collés
            impact = CineActeurs.trace("sang_impact", new Vec3(teteX(0) - 0.55, VY - 0.06, VZ + 0.012), new Vec3(teteX(0) + 0.55, VY - 0.06, VZ + 0.012), new Vec3(0, 0.56, 0));
            impact.alpha = impact.alphaO = 0.62f;
            for (int i = 0; i < 4; i++) {
                lambeau(teteX(0) - 0.40 + R.nextFloat() * 0.35, VY - 0.42 + R.nextFloat() * 0.25, 0.03 + R.nextFloat() * 0.04);
            }
        }
        if (fenetre != null) {
            corpsSansTete();
        }
        coulures();
        if (t < V_TOMBE + 7) {
            teteSeule();
        } else if (tete != null) {
            CineActeurs.GOULES.remove(tete);
            tete = null;
        }
    }

    /** Collé à la vitre, il frappe, il hurle ; avant le gros plan, il rampe vers l'avant de la baie. */
    private static void collee(int v) {
        float va = k(V_VITRE + 64, V_GROS - 2);
        Vec3 face = new Vec3(VX + 0.02 + 0.32 * va, VY + 0.02 - 0.04 * va, VZ + 0.045);      // le visage touche le verre
        boolean neuf = fenetre == null;
        if (neuf) {
            fenetre = new Goule("ville_3");
            fenetre.place(VX, PL - 0.4, VZ + 0.5, 180f);
            fenetre.a("bras_g", -2.4f, 0, 0.10f);
            fenetre.a("bras_d", -2.4f, 0, -0.10f);
            CineActeurs.GOULES.add(fenetre);
            // l'éclaboussure du choc, sous et autour du visage (il reste lisible) ; elle s'épaissit à chaque coup
            impact = CineActeurs.trace("sang_impact", new Vec3(VX - 0.52, VY - 0.34, VZ + 0.012), new Vec3(VX + 0.62, VY - 0.34, VZ + 0.012), new Vec3(0, 0.57, 0));
            impact.alpha = impact.alphaO = 0.30f;
            if (v <= 1) {
                son(CineSons.IMPACT_VITRE, 1f, 1f);
                son(CineSons.GOULE_VITRE_CRI, 1f, 1f);                       // entendu à travers le verre
                secousse = 9f;
                flash = 0.12f;
            }
        }
        Gestes.vitre(fenetre, t, 1f);
        fenetre.machoire = 0.45f + 0.55f * Math.abs(Mth.sin(t * 0.21f));
        Gestes.visageA(fenetre, face.add(0.02 * Mth.sin(t * 0.31f), 0.02 * Mth.sin(t * 0.7f), 0));
        // de part et d'autre du visage ; la main qui frappe se décolle puis claque
        fenetre.bras("g", new Vec3(face.x - 0.48 - 0.07 * va, VY + 0.30 - 0.10 * va, VZ + 0.16 + 0.40 * frappe(v, COUPS_G)));
        fenetre.bras("d", new Vec3(face.x + 0.48 - 0.06 * va, VY + 0.24, VZ + 0.16 + 0.40 * frappe(v, COUPS_D)));
        if (neuf) {
            fenetre.figer();
        }
        for (int f : COUPS) {
            if (v == f) {
                son(CineSons.FRAPPE_VITRE, 0.9f + R.nextFloat() * 0.2f, 1f);
                secousse = Math.max(secousse, 4f);
                impact.alpha = Math.min(0.55f, impact.alpha + 0.05f);
                if (fissures == null && v >= 41) {                           // l'étoile part des poings, à côté du visage
                    fissures = CineActeurs.trace("fissures", new Vec3(VX - 0.72, VY + 0.10, VZ - 0.005), new Vec3(VX + 0.16, VY + 0.10, VZ - 0.005), new Vec3(0, 0.44, 0));
                    son(CineSons.VITRE_FISSURE, 1f, 1f);
                }
            }
        }
        if (v == 23 || v == 63) {
            son(CineSons.GOULE_VITRE_RALE, 0.95f + R.nextFloat() * 0.1f, 1f);
        }
        if (t == V_GROS) {
            son(CineSons.GOULE_VITRE_CRI, 1.08f, 1f);
        }
    }

    private static float frappe(int v, int[] coups) {
        float f = 0;
        for (int c : coups) {
            f = Math.max(f, Mth.clamp(1 - Math.abs(v - (c - 3)) / 3f, 0, 1));
        }
        return f;
    }

    /** Le corps, tiré vers l'arrière, le cou ouvert à côté de la tête restée collée ; il s'accroche, puis le pilier suivant l'emporte. */
    private static void corpsSansTete() {
        int u = t - V_PILIER;
        if (t < V_ARRACHE) {
            float a = lisse(u / 13f), tremble = Mth.sin(t * 1.7f);
            fenetre.cache = Goule.SANS_TETE;
            fenetre.roulis = 4f + 18f * a + 3f * tremble;
            fenetre.a("torse", 0.06f, 0.10f * tremble, 0);
            fenetre.a("jambe_g", -0.5f + 0.5f * Mth.sin(t * 0.9f), 0, -0.05f);
            fenetre.a("jambe_d", -0.5f - 0.5f * Mth.sin(t * 0.9f), 0, 0.05f);
            double nx = VX + 0.24 - 0.54 * a, ny = VY - 0.40 - 0.05 * Mth.sin(a * Mth.PI) + 0.015 * tremble;
            fenetre.amener(fenetre.point("tete"), new Vec3(nx, ny, VZ + 0.25));             // le cou, là où il le faut
            fenetre.bras("g", new Vec3(VX - 0.45, VY + 0.10 + 0.05 * tremble, VZ + 0.10));
            fenetre.bras("d", new Vec3(VX + 0.06 - 0.10 * a, VY - 0.02 + 0.10 * Mth.sin(t * 1.1f), VZ + 0.12));
            if (u < 14) {
                giclee(nx, ny + 0.05, VZ + 0.25, u < 5 ? 5 : 2);
            }
            return;
        }
        if (t == V_ARRACHE) {
            son(CineSons.CHOC_PILIER, 1.25f, 1f);
            secousse = 9f;
        }
        float b = (t - V_ARRACHE + 1) / 4f;                                  // en quatre ticks il est loin derrière
        fenetre.x -= 0.55 * b * b + 0.25;
        fenetre.z += 0.06 * b;
        fenetre.roulis = 22f + 40f * b;
        fenetre.a("bras_g", -2.8f, 0, -0.4f);
        fenetre.a("bras_d", -2.8f, 0, 0.4f);
        if (t >= V_ARRACHE + 5) {
            CineActeurs.GOULES.remove(fenetre);
            fenetre = null;
        }
    }

    /** La tête restée sur le verre : elle claque des dents, glisse en basculant, se coince, tombe. */
    private static void teteSeule() {
        boolean neuve = tete == null;
        if (neuve) {
            tete = new Goule("ville_3");
            tete.cache = Goule.TETE_SEULE;
            tete.place(VX, PL - 0.4, VZ + 0.5, 180f);
            CineActeurs.GOULES.add(tete);
        }
        double a = glisse();
        int u = t - V_PILIER;
        float choc = u < 8 ? (1 - u / 8f) * Mth.sin(u * 2.4f) : 0f;                         // le verre vibre encore
        tete.a("tete", 0.02f, 0.10f * choc, (float) (0.10 + 1.22 * a) + 0.10f * choc + 0.012f * Mth.sin(t * 1.3f));
        // la bouche s'ouvre et se referme, de moins en moins ; un dernier spasme quand elle se coince
        float vie = 1f - 0.75f * k(V_ARRACHE, V_COINCE), spasme = k(V_COINCE + 2, V_COINCE + 5) * (1 - k(V_COINCE + 8, V_COINCE + 12));
        tete.machoire = 0.15f + 0.85f * vie * Math.abs(Mth.sin(t * 0.33f)) + 0.9f * spasme;
        double x = teteX(a) + 0.02 * choc, y = teteY(a), z = VZ + 0.045;
        if (t >= V_TOMBE) {                                                 // elle bascule en arrière et file sous la vitre
            double c = (t - V_TOMBE + 1) / 3.0;
            x -= 0.07 * c * c;
            y -= 0.10 * c * c;
            z += 0.10 * c;
            tete.a("tete", -0.5f * (float) c, 0.4f * (float) c, 1.32f + 0.35f * (float) c);
        }
        tete.amener(tete.visage(), new Vec3(x, y, z));
        if (neuve) {
            tete.figer();
        }
        if (t == V_GLISSE - 6) {
            son(CineSons.GOULE_VITRE_RALE, 0.72f, 0.6f);
        }
        if (t == V_GLISSE) {
            son(CineSons.RACLEMENT_VITRE, 0.92f, 1f);
        }
        if (t == V_COINCE) {
            son(CineSons.FRAPPE_VITRE, 0.7f, 0.7f);
            secousse = Math.max(secousse, 2.5f);
        }
        if (t == V_TOMBE + 2) {
            son(CineSons.DECHIREMENT, 1.35f, 0.45f);
        }
        if (t < V_GLISSE || t >= V_TOMBE) {
            return;
        }
        // la traînée s'arrête au bord du visage (elle ne le couvre pas) : on la fait partir d'un peu plus haut que lui
        double q = a - RETARD;
        if (q > -0.10) {
            CineActeurs.sang.aller(teteX(q), teteY(q));
        }
        if (t < V_COINCE && t % 9 == 0) {
            lambeau(teteX(q) + R.nextFloat() * 0.1, teteY(q) - 0.05 + R.nextFloat() * 0.14, 0.02 + R.nextFloat() * 0.025);
        }
    }

    /** La traînée suit le visage à cette distance (part de son chemin). */
    private static final double RETARD = 0.17;
    /** Rebord bas de la baie : le sang s'y arrête et s'étale. */
    private static final float REBORD = (float) VY - 0.622f;
    /** Les seize coulures : de l'éclaboussure (0 ; écart en x) ou de la traînée (1 ; part du chemin où elle naît), départ sous le milieu
     *  (blocs), largeur (0 à 3), allure (blocs par tick), décalage de ses arrêts, longueur, numéro de celle qu'elle rejoint. */
    private static final float[][] COULEES = {{0, 0.12f, 0.09f, 1, 0.0031f, 3, 0.26f, -1}, {0, 0.05f, 0.12f, 3, 0.0130f, 14, 0.90f, -1}, {0, -0.03f, 0.12f, 0, 0.0110f, 22, 0.90f, 1}, {0, 0.17f, 0.05f, 0, 0.0060f, 9, 0.17f, -1},
            {1, 0.02f, 0.10f, 2, 0.0043f, 2, 0.42f, -1}, {1, 0.10f, 0.12f, 0, 0.0034f, 30, 0.17f, -1}, {1, 0.17f, 0.10f, 3, 0.0165f, 17, 0.90f, -1}, {1, 0.23f, 0.12f, 1, 0.0135f, 6, 0.90f, 6}, {1, 0.30f, 0.09f, 0, 0.0032f, 25, 0.21f, -1},
            {1, 0.37f, 0.12f, 2, 0.0030f, 11, 0.42f, -1}, {1, 0.44f, 0.10f, 1, 0.0150f, 20, 0.90f, 11}, {1, 0.49f, 0.11f, 3, 0.0061f, 5, 0.90f, -1}, {1, 0.57f, 0.12f, 0, 0.0038f, 28, 0.14f, -1}, {1, 0.64f, 0.09f, 2, 0.0170f, 8, 0.90f, -1},
            {1, 0.70f, 0.11f, 1, 0.0044f, 19, 0.24f, 13}, {1, 0.78f, 0.08f, 0, 0.0040f, 1, 0.16f, -1}};

    /** Le sang coule : de l'éclaboussure dès que le cou lâche, de la traînée au passage de la tête, et bien après sa chute. */
    private static void coulures() {
        if (CineActeurs.sang == null) {
            CineActeurs.sang = new CineActeurs.Sang((float) VZ + 0.011f, 0.24f, REBORD);
        }
        CineActeurs.Sang s = CineActeurs.sang;
        double q = glisse() - RETARD;
        for (int i = 0; i < COULEES.length; i++) {
            float[] c = COULEES[i];
            if (!s.nee(i) && (c[0] == 0 ? t >= V_PILIER + 6 + 5 * i : t >= V_GLISSE && q >= c[1])) {
                double x = c[0] == 0 ? teteX(0) + c[1] : teteX(c[1]), y = (c[0] == 0 ? VY - 0.06 : teteY(c[1])) - c[2];
                s.naitre(i, x, y, (int) c[3], c[4], (int) c[5], c[6], (int) c[7]);
            }
        }
        s.couler(t);
    }

    /** Le sang qui gicle du cou, emporté par le vent du tunnel. */
    private static void giclee(double x, double y, double z, int n) {
        if (!NueeRendu.pret()) {
            return;
        }
        for (int k = 0; k < n; k++) {
            int i = N.naitre(Nuee.ECLAT, Nuee.I_ECLAT + (int) (N.r() * 8), Nuee.MATIERE, sx + x, sy + y, sz + z, -0.03 - 0.10 * N.r(), 0.05 + 0.09 * N.r(), N.g() * 0.02, 12 + (int) (N.r() * 8), false);
            float e = 0.030f + 0.045f * N.r();
            N.taille(i, e, e, 0.1f).vol(i, 0.97f, 0.018f, 0f).couleur(i, k % 2 == 0 ? 0x661512 : 0x3E0B0A, 1f).fondu(i, 0.01f, 0.9f).tourne(i, N.r() * 6.28f, N.g() * 0.4f);
        }
        int i = N.naitre(Nuee.BOUFFEE, Nuee.I_BOUFFEE + (int) (N.r() * 8), Nuee.FUMEE, sx + x, sy + y, sz + z, -0.09, 0.03, 0, 9, false);
        N.taille(i, 0.10f, 0.34f, 0.2f).couleur(i, 0x4A0D0C, 0.50f).fondu(i, 1f, 0.4f).tourne(i, N.r() * 6.28f, 0.02f);
    }

    /** Un morceau resté collé dehors sur la vitre (planche « lambeaux » : 4 × 2 morceaux tirés au sort). */
    private static void lambeau(double x, double y, double s) {
        int i = R.nextInt(8);
        CineActeurs.Trace l = CineActeurs.trace("lambeaux", new Vec3(x - s, y, VZ + 0.008), new Vec3(x + s, y, VZ + 0.008), new Vec3(0, s, 0));
        l.u0 = (i % 4) / 4f;
        l.u1 = l.u0 + 0.25f;
        l.v0 = (i / 4) / 2f;
        l.v1 = l.v0 + 0.5f;
    }

    // ---------------------------------------------------------------------------------------------- 2 : la motrice
    // Il entre ; il s'arrête net : des corps partout, le cœur qui s'emballe ; il avance, prudent, en enjambant les corps ;
    // à quelques mètres du mangeur il hésite, puis longe la paroi accroupi, lentement ; la porte de la cabine s'ouvre.
    private static final int M_DEBUT = V_FIN, M_STOP = M_DEBUT + 36, M_AVANCE = M_DEBUT + 82, M_HESITE = M_DEBUT + 192,
            M_FURTIF = M_DEBUT + 214, M_PORTE = M_DEBUT + 362, C_DEBUT = M_DEBUT + 400, M_PRES = M_FURTIF + 96;

    /** Lumière de la salle : les plafonniers tiennent ; de temps en temps un creux de deux ticks, jamais le noir (les veilleuses et les
     *  lampes du tunnel restent). */
    private static float gresillement(float plein) {
        int c = Math.floorMod(t * 7 + t / 13, 61);
        return c < 2 ? plein * 0.38f : c == 5 ? plein * 0.65f : plein * (0.97f + 0.05f * Mth.sin(t * 1.7f));
    }

    private static void salle(Minecraft mc) {
        PlateauRendu.porteCloison = PlateauRendu.porteBout = PlateauRendu.porteArriereTete = 1f;
        if (gresille == null) {
            gresille = boucle(CineSons.LAMPE_GRESILLE.get(), 0.3f);
            mastication = boucle(CineSons.MASTICATION.get(), 0.0f);
        }
        PlateauRendu.dedansTete = gresillement(9.6f);
        CineActeurs.Corps c = perso();
        c.tete = false;
        c.visible = false;
        double x, z, oeil = YEUX - 0.06, tx, ty, tz;
        float lissage = 0.1f;
        BrasFP.pose = BrasFP.Pose.AUCUNE;
        if (t < M_STOP) {                                         // il passe la porte du vestibule
            float a = (t - M_DEBUT) / (float) (M_STOP - M_DEBUT);
            x = Mth.lerp(a, T_ARR + 0.6, T_VEST + 0.9);
            z = 0.0;
            PlateauRendu.porteVestTete = Mth.clamp((float) (x - (T_VEST - 1.8)) / 1.4f, 0f, 1f);
            if (PlateauRendu.porteVestTete > 0f && !porteVestSon) {
                porteVestSon = true;
                son(CineSons.PORTE_COULISSANTE, 0.9f, 0.8f);
            }
            BrasFP.pose = BrasFP.Pose.MARCHE;
            BrasFP.phase = t * 0.3f;
            BrasFP.ampleur = 0.45f;
            tx = x + 4;
            ty = PL + 1.3;
            tz = 0.0;
            oeil += 0.03 * Mth.sin(t * 0.3f);
            if (t % 14 == 0) {
                son(CineSons.PAS, 0.95f, 0.3f);
            }
        } else if (t < M_AVANCE) {                                // il s'arrête net : les corps ; le cœur s'emballe
            PlateauRendu.porteVestTete = 1f;
            x = T_VEST + 0.9;
            z = 0.0;
            float r = k(M_STOP, M_STOP + 12);
            tx = Mth.lerp(r, x + 4, T - 4.45);
            ty = Mth.lerp(r, PL + 1.3, PL + 0.35);
            tz = 0.05 * Mth.sin(t * 0.07f);
            oeil -= 0.04 * r;
            lissage = 0.08f;
            if (t == M_STOP) {
                son(CineSons.COEUR_LENT, 0.9f, 1f);
                son(CineSons.SOUFFLE_PANIQUE, 1f, 0.6f);
            }
        } else if (t < M_HESITE) {                                // il avance, prudent, il enjambe les corps
            float a = (t - M_AVANCE) / (float) (M_HESITE - M_AVANCE);
            x = Mth.lerp(a, T_VEST + 0.9, T - 1.2);
            z = 0.05 * Mth.sin(t * 0.03f);
            BrasFP.pose = BrasFP.Pose.MARCHE;
            BrasFP.phase = t * 0.22f;
            BrasFP.ampleur = 0.3f;
            double proche = 9;
            for (Goule g : CADAVRES) {
                proche = Math.min(proche, Math.abs(g.x - x));
            }
            tx = x + 2.5;
            ty = proche < 2.5 ? PL + 0.25 : PL + 0.85;             // il regarde où il met les pieds
            tz = 0.3 * Mth.sin(t * 0.04f);
            oeil += 0.02 * Mth.sin(t * 0.22f);
            if (t % 18 == 0) {
                son(CineSons.PAS, 0.9f, 0.22f);
            }
        } else if (t < M_FURTIF) {                                // le mangeur, là-bas : il hésite
            x = T - 1.2;
            z = Mth.lerp(k(M_HESITE + 6, M_FURTIF), 0.05, -0.55);
            tx = mangeur.x;
            ty = PL + 0.7;
            tz = mangeur.z + 0.2;
            lissage = 0.09f;
        } else if (t < M_PORTE) {                                 // accroupi, il longe la paroi, lentement, sans le quitter des yeux
            float a = (t - M_FURTIF) / (float) (M_PORTE - M_FURTIF);
            x = Mth.lerp(a, T - 1.2, T_CAB - 0.5);
            z = -0.62;
            oeil = PL + 1.18 + 0.025 * Mth.sin(t * 0.25f);
            boolean devant = a > 0.84f;
            tx = devant ? T_CAB + 2 : mangeur.x;
            ty = devant ? PL + 1.2 : PL + 0.75;
            tz = devant ? 0.0 : mangeur.z + 0.1;
            if (t % 22 == 0) {
                son(CineSons.PAS, 0.85f, 0.12f);
            }
        } else {                                                  // il se relève devant la porte de la cabine, qui s'ouvre
            x = T_CAB - 0.5;
            z = Mth.lerp(k(M_PORTE, M_PORTE + 20), -0.62, 0.0);
            oeil = Mth.lerp(k(M_PORTE, M_PORTE + 15), PL + 1.18, YEUX - 0.06);
            PlateauRendu.porteCabine = k(M_PORTE + 12, C_DEBUT);
            if (t == M_PORTE + 12) {
                son(CineSons.PORTE_CABINE, 1f, 1f);
            }
            tx = T_CAB + 2;
            ty = YEUX - 0.2;
            tz = 0.0;
        }
        if (mastication != null) {
            mastication.vol((float) Mth.clamp(1.2 - Math.abs(x - mangeur.x) / 9.0, 0.15, 1.0));
        }
        // le mangeur : il arrache, mâche ; quand il passe tout près, il s'arrête, lève la tête et la tourne vers lui
        boolean regarde = t >= M_PRES && t <= M_PRES + 34;
        Gestes.festin(mangeur, regarde ? 0 : t * 0.9f, PL);
        if (regarde) {
            float v = k(M_PRES, M_PRES + 9) * (1 - k(M_PRES + 26, M_PRES + 34));
            mangeur.a("torse", 0.60f - 0.30f * v, -0.45f * v, 0);
            mangeur.a("tete", 0.20f - 0.35f * v, -1.05f * v, 0.14f * v);
            mangeur.machoire = 0.30f + 0.60f * v;
            if (t == M_PRES + 2) {
                son(CineSons.GOULE_RALE, 0.8f, 0.9f);
            }
        }
        plan(x, oeil, z, tx, ty, tz, t == M_DEBUT ? 0.6f : lissage);
    }

    // ---------------------------------------------------------------------------------------------- 3 : la cabine
    private static final int C_HE = C_DEBUT + 40, C_PIVOT = C_DEBUT + 55, C_NOIR = C_DEBUT + 112, C_CRI = C_DEBUT + 120, T_DEBUT = C_DEBUT + 150;
    /** Le fauteuil pivote d'environ 70 % d'un demi-tour ; la tête rattrape le reste (radians). */
    private static final float ANGLE_FAUTEUIL = -120f, TETE_CHAUFFEUR = 0.12f;
    /** D'où il regarde, dans la cabine (à droite du fauteuil : il voit le pupitre, l'épaule et les mains du conducteur). */
    private static final double CAB_X = T + 8.45, CAB_Z = 0.62;
    /** Terminus : durée du plan par ses yeux, sans coupure depuis la cabine ; quand il repousse le conducteur, quand celui-ci revient. */
    private static final int POV = 78, T_REPOUSSE = T_DEBUT + 22, T_REVIENT = T_DEBUT + 62;
    /** Le conducteur referme les mâchoires sur lui (ticks depuis C_CRI). */
    private static final int[] MORSURES = {14, 32, 45};

    /** Le conducteur sur son fauteuil pivotant : angle du fauteuil (degrés) ; le corps tourne avec lui autour de l'axe. */
    private static void fauteuil(float angle) {
        PlateauRendu.fauteuil = angle;
        double ox = SIEGE_X - PIVOT_X, oz = SIEGE_Z - PIVOT_Z;
        double r = Math.toRadians(angle);
        double cx = PIVOT_X + ox * Math.cos(r) + oz * Math.sin(r), cz = PIVOT_Z - ox * Math.sin(r) + oz * Math.cos(r);
        chauffeur.place(PlateauRendu.train + cx, ASSISE, cz, -90f - angle);           // il roule avec le train
    }

    private static void cabine(Minecraft mc) {
        if (gresille != null) {
            gresille.vol(Mth.lerp(k(C_DEBUT, C_DEBUT + 15), 0.3f, t >= C_PIVOT ? 0.35f : 0.08f));
        }
        if (mastication != null) {
            mastication.vol(Mth.lerp(k(C_DEBUT, C_DEBUT + 15), 0.3f, 0.05f));
        }
        PlateauRendu.porteCabine = 1f;
        PlateauRendu.dedansTete = gresillement(8.4f);
        lumiereActeurs = 8;
        CineActeurs.Corps c = perso();
        c.visible = false;
        if (t >= C_CRI) {
            if (t == C_CRI) {                                       // la lumière revient d'un coup : il est debout, sur lui
                son(CineSons.HURLEMENT_CHAUFFEUR, 1f, 1f);
                son(CineSons.CHOC_PILIER, 0.8f, 0.7f);
                secousse = 8f;
                flash = 0.35f;
            }
            PlateauRendu.dedansTete = gresillement(3.6f);
            corpsACorps(t - C_CRI);
            return;
        }
        // le fauteuil pivote à 65-70 % d'un demi-tour (~120°), par à-coups de lumière ; la tête rattrape le reste en se penchant
        float piv = lisse(k(C_PIVOT, C_PIVOT + 40));
        fauteuil(ANGLE_FAUTEUIL * piv);
        int f = t - C_PIVOT;
        if (f >= 3 && f < 6 || f >= 14 && f < 18 || f >= 27 && f < 34) {     // le courant hésite ; au dernier creux il finit de se tourner
            creux = 0.80f;
        }
        if (t == C_PIVOT + 2) {
            son(CineSons.CRAQUEMENT_COU, 0.85f, 0.7f);                    // le grincement du pied du fauteuil
        }
        if (t == C_PIVOT + 42) {
            son(CineSons.CRAQUEMENT_COU, 1f, 1f);
        }
        float tete = lisse(k(C_PIVOT + 36, C_PIVOT + 52));
        chauffeur.a("tete", 0.12f - 0.14f * tete, TETE_CHAUFFEUR * tete, 0.06f + 0.42f * tete);              // la tête se couche sur l'épaule
        chauffeur.machoire = 0.10f + 0.45f * k(C_PIVOT + 46, C_NOIR);
        if (t == C_HE) {
            dire(I18n.get("heralisz_utils.cine.he"), 40);
        }
        if (t == C_PIVOT + 47) {
            son(CineSons.GOULE_RALE, 0.7f, 1f);
        }
        if (t >= C_NOIR) {                                         // le courant saute : seuls les cadrans, à peine ; plus personne ne bouge
            creux = 0.985f;
            if (t == C_NOIR) {
                son(CineSons.VITRE_FISSURE, 0.7f, 0.8f);
            }
        }
        Vec3 tt = chauffeur.visage();                              // entré dans la cabine : juste derrière le grand dossier
        float e = lisse(k(C_DEBUT, C_DEBUT + 24));
        double x = Mth.lerp(e, T_CAB - 0.5, CAB_X), z = Mth.lerp(e, 0.0, CAB_Z);
        float vers = lisse(k(C_PIVOT + 8, C_PIVOT + 40));             // le regard suit le fauteuil qui pivote
        plan(x, YEUX - 0.03 + 0.015 * Mth.sin(t * 0.1f), z, Mth.lerp(vers, T + 10.7, tt.x), Mth.lerp(vers, PL + 1.15, tt.y),
                Mth.lerp(vers, -0.55, tt.z), t == C_DEBUT ? 0.6f : 0.12f);
    }

    /** Le conducteur debout, tourné vers (cx, cz), le visage en (x, y, z), les bras tendus sur celui qu'il attrape. */
    private static void debout(Goule g, double x, double y, double z, double cx, double cz, float gueule, float penche, float bras) {
        g.raz();
        g.tangage = g.roulis = 0f;
        g.lacet = (float) (Mth.atan2(-(cx - x), cz - z) * Mth.RAD_TO_DEG);
        g.a("torse", 0.28f, 0.10f * Mth.sin(t * 0.8f), 0);
        g.a("tete", -0.28f, 0, penche);
        g.a("bras_g", -1.42f + bras, 0, -0.12f);
        g.a("bras_d", -1.40f - bras, 0, 0.12f);
        g.a("jambe_g", -0.30f, 0, 0);
        g.a("jambe_d", 0.40f, 0, 0);
        g.machoire = gueule;
        Gestes.visageA(g, new Vec3(x, y, z));
    }

    /** Par ses yeux : le conducteur l'a saisi et le plaque contre la cloison ; il se débat, évite les morsures. w : ticks depuis C_CRI. La
     *  scène passe de la cabine au terminus sans coupure : tout est compté depuis le train. */
    private static void corpsACorps(int w) {
        double xt = PlateauRendu.train;
        float mord = 0;
        for (int m : MORSURES) {
            mord = Math.max(mord, Mth.clamp(1 - Math.abs(w - m) / 4f, 0, 1));
            if (w == m) {
                son(CineSons.FRAPPE_VITRE, 0.6f, 0.8f);                    // les dents claquent, la tête cogne la cloison
                secousse = Math.max(secousse, 5f);
            }
        }
        if (w == 5) {
            son(CineSons.CHUTE_BANQUETTE, 1.2f, 0.9f);                      // le dos contre la cloison
            secousse = Math.max(secousse, 5f);
        }
        if (w == 12) {
            son(CineSons.SOUFFLE_PANIQUE, 1f, 1f);
        }
        if (w == 37) {
            son(CineSons.GOULE_RALE, 1.05f, 1f);
        }
        float plaque = k(C_CRI, C_CRI + 6);
        double cx = CAB_X - 0.08 * plaque + 0.03 * Mth.sin(w * 0.7f), cy = YEUX - 0.05 - 0.10 * plaque + 0.04 * Mth.sin(w * 1.1f) - 0.05 * mord,
                cz = CAB_Z + 0.06 * plaque + 0.05 * Mth.sin(w * 0.47f);
        double angle = 0.17 * Mth.sin(w * 0.35f), d = (w < 6 ? Mth.lerp(w / 6f, 1.05f, 0.60f) : 0.60) + 0.04 * Mth.sin(w * 0.9f) - 0.16 * mord;
        double dx = 0.80 * Math.cos(angle) + 0.60 * Math.sin(angle), dz = -0.60 * Math.cos(angle) + 0.80 * Math.sin(angle);
        float gueule = 1.55f + 0.15f * Mth.sin(w * 1.9f);
        for (int m : MORSURES) {
            gueule *= 1f - 0.85f * Mth.clamp(1 - Math.abs(w - m - 2) / 3f, 0, 1);         // elle se referme juste après
        }
        double fx = cx + dx * d, fy = cy + 0.02 + 0.03 * Mth.sin(w * 0.8f), fz = cz + dz * d;
        debout(chauffeur, xt + fx, fy, fz, xt + cx, cz, gueule, 0.16f * Mth.sin(w * 0.6f), 0.12f * Mth.sin(w * 0.9f));
        if (w == 0) {
            chauffeur.figer();
        }
        roulisCam = plaque * (8f * Mth.sin(w * 0.55f) + 5f * mord);
        fov = -1;
        plan(xt + cx, cy, cz, xt + fx, fy - 0.04, fz, w == 0 ? 0.9f : 0.75f);
    }

    // ---------------------------------------------------------------------------------------------- 4 : le terminus
    /** Déraillement ; éjection ; la grande explosion ; plans qui s'enchaînent autour du choc. */
    private static final int DERAILLE = CHOC - 42, IMPACT = CHOC - 19, EJECTE = CHOC + 9, GRANDE = CHOC + 52;
    /** Éclat du feu au bout de la voie (0..1), qui éclaire la grotte, et sa place. */
    private static float feu;
    private static double feuX, feuY, feuZ;

    private static void terminus(Minecraft mc) {
        double P = PlateauRendu.PORTAIL, H = PlateauRendu.HEURTOIR;
        double xHeurtoir = P + H - 0.7 - T - NEZ;                     // train quand le nez touche le heurtoir
        double v = VITESSE * 1.07;
        embarque = t < T_DEBUT + POV;                               // la vue depuis la cabine suit le train
        if (PlateauRendu.mode != 1) {                              // mise en place (aussi en commençant au milieu)
            fov = -1;
            PlateauRendu.mode = 1;
            // toujours dans la cabine : la rame sort du tunnel une seconde et demie plus tard ; caméra et conducteur suivent
            double saut = P - 30.5 - T - 8.6 - PlateauRendu.train;           // sortie du tunnel vers T_DEBUT + 41
            PlateauRendu.train = PlateauRendu.trainAvant = P - 30.5 - T - 8.6;
            bx += saut;
            cam.setPos(cam.getX() + saut, cam.getY(), cam.getZ());
            cam.xo += saut;
            PlateauRendu.dedans = 11f;
            PlateauRendu.dedansTete = 8f;
            lumiereActeurs = 7;
            feu = 0f;
            if (roulement != null) {
                roulement.vol(0.45f);
            }
            for (Boucle b : new Boucle[]{gresille, mastication}) {
                if (b != null) {
                    b.couper();
                }
            }
            son(CineSons.GRAVE_TERMINUS, 1f, 1f);
            mangeur.visible = false;
            for (Goule g : CADAVRES) {
                g.visible = false;
            }
            if (CineActeurs.corps != null) {
                CineActeurs.corps.visible = false;
            }
            PlateauRendu.fauteuil = ANGLE_FAUTEUIL;
            corpsACorps(t - 1 - C_CRI);
            chauffeur.figer();
        }
        if (t == T_DEBUT + POV) {                                    // de loin : la rame revient au fond du tunnel
            PlateauRendu.train = PlateauRendu.trainAvant = xHeurtoir - v * (CHOC - t);
        }
        double nez = PlateauRendu.train + T + NEZ;
        if (t < CHOC) {
            PlateauRendu.train += v;
            PlateauRendu.parcours += v;
            float pres = (float) Mth.clamp(1 - (P + H - nez) / 90.0, 0, 1);
            if (roulement != null) {
                roulement.vol(0.45f + 1.0f * pres);
            }
            secousse = Math.max(secousse, 2.5f * pres * pres);
            if (t == T_REPOUSSE + 7 || t == DERAILLE - 8) {             // son dos sur le bouton ; puis il ne s'arrête plus
                son(CineSons.KLAXON_PROCHE, 1f, 1f);
            }
        }
        double xt = PlateauRendu.train;
        // déraillement : la motrice saute des rails, laboure le ballast, la rame se tord
        if (t >= DERAILLE - 8 && t < DERAILLE) {                     // les roues bloquées : des étincelles sous toute la rame
            etincelles(xt + T + 8, 0.05, 1.0, 0.55, 5, 0.7f);
            etincelles(xt + T - 8, 0.05, -1.0, 0.55, 4, 0.7f);
            etincelles(xt + 7, 0.05, R.nextBoolean() ? 1.0 : -1.0, 0.50, 3, 0.6f);
        }
        if (t >= DERAILLE && t < CHOC) {
            int w = t - DERAILLE;
            float a = k(DERAILLE, DERAILLE + 30);
            if (w == 0) {
                son(CineSons.DERAILLEMENT, 1f, 1f);
            }
            // elle saute d'un demi-bloc, retombe à côté des rails, se couche en rebondissant
            float[] m = PlateauRendu.rame[2], j = PlateauRendu.rame[1], q = PlateauRendu.rame[0];
            float saute = w < 9 ? 0.55f * Mth.sin(w / 9f * Mth.PI) : 0.12f * Math.abs(Mth.sin((w - 9) * 0.7f)) * (1 - a);
            m[2] = 2.6f * a * a;
            m[1] = saute - 0.45f * a;
            m[3] = 15f * a * a;
            m[4] = -19f * a;
            m[5] = 3f * saute;
            j[2] = 1.0f * a * a;
            j[1] = -0.2f * a;
            j[3] = -9f * a * a;
            j[4] = -7f * a;
            q[3] = 4f * a * a;
            if (w == 9) {                                             // les bogies retombent sur le ballast
                son(CineSons.CHOC_PILIER, 0.6f, 1f);
                secousse = 14f;
            }
            etincelles(xt + T + 9, 0.0, m[2] * 0.9 + 1.1, 0.62, 12, 1.2f);
            etincelles(xt + T + 9, 0.0, m[2] * 0.9 - 1.1, 0.62, 8, 1.1f);
            etincelles(xt + T - 6, 0.0, m[2] * 0.4 - 1.0, 0.55, 6, 0.9f);
            etincelles(xt + 6, 0.0, j[2] + 1.0, 0.5, 4, 0.8f);
            if (NueeRendu.pret() && t % 2 == 0) {                     // le chasse-pierres laboure le ballast
                Recettes.labour(N, sx + xt + T + NEZ - 0.6, sy - 0.6, sz + m[2] * 1.1, 1, 0.12, 0.8f, TERRE);
                bouffee(xt + T + 4, -0.4, m[2] + 1.8, 0.16, 0.06, 0.05, 0x84745E, 0.45f, 3.0f, 60);
                bouffee(xt + T - 2, -0.4, m[2] - 1.8, 0.14, 0.05, -0.05, 0x84745E, 0.40f, 2.8f, 60);
            }
            secousse = Math.max(secousse, 5f + 6f * a);
        }
        if (t == CHOC) {
            flash = 0.95f;
            secousse = 22f;
            if (roulement != null) {
                roulement.couper();
            }
            son(CineSons.CRASH, 1f, 1f);
            son(CineSons.DEBRIS, 1f, 0.9f);
            PlateauRendu.phares = 0f;
            boum(P + H - 0.6, 0.4, 1.6, 0.75f);
            etincelles(P + H - 1, 1.0, 1.0, -0.35, 60, 2.2f);
        }
        if (t == CHOC + 5) {
            son(CineSons.EXPLOSION, 1f, 0.8f);
            boum(P + H - 6, 0.4, 2.6, 0.9f);
        }
        if (t > CHOC && t <= CHOC + 18) {                            // la rame se met en portefeuille contre la paroi
            float c = k(CHOC, CHOC + 16);
            float[] m = PlateauRendu.rame[2], j = PlateauRendu.rame[1], q = PlateauRendu.rame[0];
            m[0] = -2.5f * c;
            m[2] = 2.6f + 1.2f * c;
            m[3] = 15f + 23f * c;
            m[4] = -19f - 58f * c;
            m[5] = 8f * c;
            j[0] = -3.5f * c;
            j[2] = 1.0f - 2.4f * c;
            j[3] = -9f - 29f * c;
            j[4] = -7f - 14f * c;
            j[5] = -12f * c;
            q[0] = -4.2f * c;
            q[2] = 1.1f * c;
            q[3] = 4f + 22f * c;
            q[4] = 9f * c;
            etincelles(xt + T - 4 - 4 * c, 0.2, m[2] - 1.2, -0.12, 10, 1.6f);
            etincelles(xt + 8, 0.2, j[2] + 1.2, -0.10, 6, 1.4f);
            if (t % 3 == 0) {
                bouffee(xt + T - 6 + R.nextFloat() * 14, -0.3, R.nextFloat() * 5 - 1, 0.05, 0.07, 0, 0x8A7A64, 0.6f, 4.5f, 80);
            }
        }
        if (t > CHOC + 6) {                                         // les feux prennent sur l'épave
            for (int i = 0; i < 3; i++) {
                double fx = P + H - 4 - i * 9.5, fz = 3.6 - i * 2.6;
                if (NueeRendu.pret()) {
                    Recettes.flamme(N, sx + fx + N.g() * 0.7, sy - 0.4 + i % 2, sz + fz + N.g() * 0.5, 1.5f + 0.7f * (i == 0 ? 1 : 0), false);
                    if (t % 4 == i) {
                        Recettes.fumeeDeFeu(N, sx + fx, sy + 1.4, sz + fz, 1.6f, 0.6f, 90);
                    }
                }
            }
        }
        if (t == GRANDE) {                                          // le réservoir de la motrice : la grotte entière s'embrase
            son(CineSons.EXPLOSION, 0.8f, 1f);
            son(CineSons.CRASH, 0.7f, 0.8f);
            flash = 0.85f;
            secousse = 20f;
            embrasement(P + H - 6, 2.8);
        }
        // l'éclat du feu : il monte d'un coup aux explosions, retombe, tient sur les flammes
        float cible = t < CHOC ? 0f : t < GRANDE ? 0.35f + 0.06f * Mth.sin(t * 1.3f) : t < GRANDE + 36 ? 1.75f + 0.25f * Mth.sin(t * 1.4f)
                : 0.85f + 0.14f * Mth.sin(t * 1.1f) + 0.08f * Mth.sin(t * 2.7f);
        feu = t == CHOC ? 0.9f : t == CHOC + 5 ? 1f : t == GRANDE ? 2.4f : feu + (cible - feu) * 0.14f;
        feuX = P + H - (t < GRANDE ? 3.5 : 6);
        feuY = t < GRANDE ? 2.0 : 3.6;
        feuZ = t < GRANDE ? -0.5 : 1.2;
        if (t == T_DEBUT + POV) {
            chauffeur.visible = false;
            PlateauRendu.fauteuil = 0f;
        }
        if (t < T_REPOUSSE) {                                       // par ses yeux, sans coupure (placés APRÈS l'avance du train : sinon un tick de retard)
            PlateauRendu.dedansTete = gresillement(3.6f);
            corpsACorps(t - C_CRI);
        } else if (t < T_DEBUT + POV) {
            finDeVoie();
        } else if (t < IMPACT) {                                    // au ras du ballast : elle saute des rails, passe à deux blocs au-dessus de nous
            roulisCam = -4f;
            secousse = Math.max(secousse, 4f + 9f * (float) Mth.clamp(1 - Math.abs(nez - P - 38) / 16.0, 0, 1));
            plan(P + 34.0, -0.25, -3.3, nez - 1.5, 1.7, 0.3 + PlateauRendu.rame[2][2], t == DERAILLE ? 1f : 0.6f);
        } else if (t < EJECTE) {                                    // juste derrière le heurtoir : elle arrive droit sur nous, puis nous rejette
            float a = k(IMPACT, CHOC), rejet = k(CHOC, CHOC + 6);
            roulisCam = 5f + 16f * rejet;
            plan(P + H + 3.0 + 0.7 * rejet, 2.0 + 0.25 * rejet, 0.2 - 0.9 * rejet, Math.min(nez, P + H) - 3.0, 1.9, 0.4 + 1.5 * a, t == IMPACT ? 1f : 0.45f);
        } else if (t < GRANDE - 4) {
            ejection(P + H);
        } else {                                                    // de loin, la grotte entière : le réservoir saute
            corpsAuSol(P + H);
            float a = (t - (GRANDE - 4)) / (float) (NOIR - GRANDE + 4);
            plan(P + H - 18.0 - 1.2 * a, 3.1 + 0.4 * a, -9.4, P + H - 7.6, 3.5 + 0.9 * a, 3.4, t == GRANDE - 4 ? 1f : 0.3f);
            noir = Math.max(noir, k(NOIR - 8, NOIR));
        }
    }

    /** Il le repousse : le conducteur s'écrase à la renverse sur le pupitre, le klaxon se coince. Derrière lui, le pare-brise : la grotte,
     *  « fin de voie », le heurtoir. Il s'approche, il comprend ; le mort revient sur lui ; la rame saute des rails. */
    private static void finDeVoie() {
        double xt = PlateauRendu.train;
        PlateauRendu.dedansTete = gresillement(t < T_REPOUSSE + 8 ? 2.0f : 5.5f);
        fov = -1;
        float vol = Math.min(1f, (t - T_REPOUSSE) / 7f), avance = k(T_REPOUSSE + 10, T_REPOUSSE + 34), revient = k(T_REVIENT, T_REVIENT + 7);
        double cx = Mth.lerp(avance, CAB_X - 0.05, T + 9.45), cy = Mth.lerp(avance, YEUX - 0.12, YEUX + 0.12) + 0.02 * Mth.sin(t * 0.21f), cz = Mth.lerp(avance, CAB_Z + 0.06, 0.60);
        if (t == T_REPOUSSE) {
            son(CineSons.SAUT_ZOMBIE, 0.9f, 0.8f);
        }
        if (t == T_REPOUSSE + 6) {
            son(CineSons.CHOC_PILIER, 0.85f, 1f);
            secousse = 9f;
        }
        if (t == T_REVIENT) {
            son(CineSons.GOULE_HURLEMENT, 1.15f, 1f);
        }
        double fx, fy, fz;
        if (t < T_REVIENT) {                                        // à la renverse sur le pupitre, il gigote
            float g = Mth.sin(t * 0.9f);
            fx = Mth.lerp(vol, CAB_X + 0.42, T + 10.25);
            fy = Mth.lerp(vol, YEUX - 0.10, PL + 1.55) + 0.12 * Mth.sin(vol * Mth.PI) + 0.015 * g;
            fz = Mth.lerp(vol, CAB_Z - 0.34, -0.55);
            debout(chauffeur, xt + fx, fy, fz, xt + cx, cz, 0.7f + 0.5f * Math.abs(Mth.sin(t * 0.4f)), 0, 0);
            chauffeur.tangage = -28f * vol;
            chauffeur.a("torse", -0.35f * vol, 0, 0.05f * g);
            chauffeur.a("tete", 0.32f * vol, 0.12f * g, 0.30f * vol);
            chauffeur.a("bras_g", -2.5f + 0.25f * g, 0, 0.7f * vol);
            chauffeur.a("bras_d", -0.7f - 0.3f * g, 0, 0.8f * vol);
        } else {                                                    // il se jette de nouveau sur lui, par la gauche
            float mord = Mth.clamp(1 - Math.abs(t - T_REVIENT - 12) / 4f, 0, 1);
            fx = Mth.lerp(revient, T + 10.25, cx + 0.40 - 0.06 * mord);
            fy = Mth.lerp(revient, PL + 1.55, cy - 0.01 + 0.03 * Mth.sin(t * 0.9f));
            fz = Mth.lerp(revient, -0.55, cz - 0.42 + 0.08 * mord);
            debout(chauffeur, xt + fx, fy, fz, xt + cx, cz, 1.6f - 0.9f * mord, 0.18f * revient, 0.10f * Mth.sin(t * 0.9f));
        }
        Gestes.visageA(chauffeur, new Vec3(xt + fx, fy, fz));       // après la pose : le visage reste où on le veut
        // le regard : lui, puis la voie qui finit
        float voie = k(T_REPOUSSE + 12, T_REPOUSSE + 30);
        double tx = Mth.lerp(voie, Mth.lerp(vol, CAB_X + 0.42, T + 10.6), T + 13.0), ty = Mth.lerp(voie, Mth.lerp(vol, YEUX - 0.14, PL + 1.5), PL + 1.38), tz = Mth.lerp(voie, Mth.lerp(vol, CAB_Z - 0.34, -0.30), 0.03 - 0.12 * revient);
        roulisCam = 6f * (1 - vol) + 7f * revient * Mth.sin(t * 0.7f);
        if (t >= T_DEBUT + POV - 4) {                               // le plancher se dérobe
            int w = t - (T_DEBUT + POV - 4);
            if (w == 0) {
                secousse = 11f;
                son(CineSons.CHOC_PILIER, 0.7f, 1f);
            }
            cy += 0.10 * w;
            roulisCam = -6f * w;
            creux = (w & 1) == 1 ? 0.85f : 0f;
        }
        plan(xt + cx, cy, cz, xt + tx, ty, tz, t < T_REPOUSSE + 8 ? 0.5f : 0.35f);
    }

    /** Le réservoir de la motrice saute ({@link CineFeux#embrasement}). */
    private static void embrasement(double x, double z) {
        if (!NueeRendu.pret()) {
            boum(x, 1, z, 2f);
            return;
        }
        CineFeux.embrasement(N, sx + x, sy - 0.6, sz + z);
        etincelles(x, 1.2, z, 0.25, 90, 3.2f);
        NueeRendu.foyer(sx + x, sy + 3, sz + z, 18f, 1.6f);
    }

    /** Explosion de l'équipe des frappes (éclair, boule de feu, onde, terre, brandons) sur le plateau. */
    private static void boum(double x, double y, double z, float taille) {
        if (NueeRendu.pret()) {
            Recettes.explosion(N, sx + x, sy + y - 0.9, sz + z, taille, 1f, TERRE, true);
            NueeRendu.foyer(sx + x, sy + y + 1, sz + z, 9f, 1f);
            return;
        }
        for (int i = 0; i < 40; i++) {
            double ex = x + R.nextFloat() * 5 - 2.5, ey = y + R.nextFloat() * 3, ez = z + R.nextFloat() * 5 - 2.5;
            particule(ParticleTypes.FLAME, ex, ey, ez, (R.nextFloat() - 0.5) * 0.6, R.nextFloat() * 0.45, (R.nextFloat() - 0.5) * 0.6);
            particule(ParticleTypes.LARGE_SMOKE, ex, ey, ez, (R.nextFloat() - 0.5) * 0.3, 0.12, (R.nextFloat() - 0.5) * 0.3);
        }
    }

    /** Par ses yeux : projeté par le pare-brise, il voit la rame se tordre en tournoyant ; il retombe sur le flanc dans les cailloux, perd
     *  connaissance un instant, rouvre les yeux sur l'épave qui prend feu. */
    private static void ejection(double xMur) {
        perso().visible = false;
        int u = t - EJECTE;
        if (u == 0) {
            son(CineSons.EJECTION, 1f, 1f);
        }
        float a = Math.min(1f, u / 18f), tour = 1f - (1f - a) * (1f - a);
        double x = Mth.lerp(a, xMur - 3.6, xMur - 2.6), y = Mth.lerp(a, 2.3, -0.25) + 1.6 * Mth.sin(a * Mth.PI), z = Mth.lerp(a, -0.6, -6.2);
        roulisCam = 24f - 360f * (1f - tour);                       // un tour complet, fini avant la chute
        if (a < 1f) {                                               // des éclats de verre brillent autour de lui
            etincelles(x - 0.8, y + 0.2, z + 0.8, 0.03, 2, 0.5f);
            particule(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.GLASS.defaultBlockState()), x - 0.6, y + 0.3, z + 0.6,
                    (R.nextFloat() - 0.5) * 0.3, R.nextFloat() * 0.2, (R.nextFloat() - 0.5) * 0.3);
        } else if (u == 18) {
            son(CineSons.CHUTE_BANQUETTE, 0.7f, 1f);
            secousse = 16f;
            bouffee(x - 0.9, -0.5, z + 0.9, 0, 0.04, 0, 0x8A7A64, 0.45f, 1.6f, 30);
        }
        if (u == 24) {
            son(CineSons.ACOUPHENE, 1f, 0.35f);
        }
        paupieres(EJECTE + 19);
        plan(x, y, z, xMur - 9.0, 1.7, 1.2, u == 0 ? 1f : 0.9f);
    }

    /** Vu de loin : son corps étendu sur le dos dans les cailloux. */
    private static void corpsAuSol(double xMur) {
        CineActeurs.Corps c = perso();
        c.lumiere = 11;
        c.pivot = 0.95f;
        c.x = xMur - 2.6;
        c.y = -1.52;
        c.z = -6.2;
        c.lacet = -10f;
        c.tangage = -270f;
        c.roulis = 0f;
        c.a("corps", 0, 0, 0);
        c.a("tete", 0, 0.3f, 0);
        c.a("bras_g", -0.15f, 0, -1.25f);
        c.a("bras_d", 0.05f, 0, 0.85f);
        c.a("jambe_g", -0.05f, 0, -0.16f);
        c.a("jambe_d", 0.02f, 0, 0.24f);
        if (t == GRANDE - 4) {
            c.tick();
        }
    }

    // ---------------------------------------------------------------------------------------------- 9 : le réveil
    private static void sombre(Minecraft mc) {
        noir = 1f;
        fov = -1;
        flash = 0f;
        if (t == NOIR || PlateauRendu.visible) {                    // le souffle : plus rien
            son(CineSons.DEBRIS, 0.8f, 0.6f);
            PlateauRendu.visible = false;
            lumiereActeurs = -1;
            NueeRendu.scene = -1;
            NueeRendu.vider();
            CineActeurs.vider();
            CADAVRES.clear();
            HORDE.clear();
            son(CineSons.ACOUPHENE, 1f, 1f);
            if (coeur != null) {
                coeur.couper();
                coeur = null;
            }
        }
        if (t == NOIR + 6) {
            son(CineSons.COEUR_LENT, 1f, 0.9f);
        }
        orienter(reveil.x - dirPuits.x * 0.6, reveil.y + 0.22, reveil.z - dirPuits.z * 0.6, yawPuits, -62f, 1f, true);
    }

    /** Regard du réveil, allongé (degrés au-dessus de l'horizon). */
    private static final float COUCHE = -24f;

    private static void reveil(Minecraft mc) {
        int r = NOIR;                                               // du noir au refuge : deux secondes, en trois battements de paupières
        cendres();
        voile = 1f - k(r + 46, r + 78);                             // la nuit paraît claire à des yeux qui s'ouvrent ; elle reprend sa couleur debout
        if (t <= r + 46) {                                          // allongé, on cligne des yeux : le ciel, le haut de l'épave et son feu
            if (t == REVEIL + 1) {
                son(CineSons.SOUFFLE_REVEIL, 1f, 1f);
            }
            float[][] seq = {{r, 1f}, {r + 7, 1f}, {r + 14, 0.20f}, {r + 19, 1f}, {r + 22, 0.95f}, {r + 29, 0.05f}, {r + 34, 0.75f}, {r + 37, 0.65f}, {r + 44, 0f}};
            for (int i = 0; i < seq.length - 1; i++) {
                if (t >= seq[i][0] && t < seq[i + 1][0]) {
                    noir = Mth.lerp((t - seq[i][0]) / (seq[i + 1][0] - seq[i][0]), seq[i][1], seq[i + 1][1]);
                }
            }
            if (t >= r + 44) {
                noir = 0f;
            }
            orienter(reveil.x - dirPuits.x * 0.6, reveil.y + 0.22, reveil.z - dirPuits.z * 0.6,
                    yawPuits + 6f * Mth.sin(t / 17f), COUCHE + 3f * Mth.sin(t / 11f), t == REVEIL ? 1f : 0.25f, t == REVEIL);
        } else if (t <= r + 81) {                                  // on se relève
            if (t == r + 47) {
                son(CineSons.TISSU, 0.9f, 1f);
                regarderLePuits(mc);
            }
            float a = k(r + 47, r + 78);
            orienter(reveil.x - dirPuits.x * 0.6 * (1 - a), Mth.lerp(a, reveil.y + 0.22, reveil.y + OEIL),
                    reveil.z - dirPuits.z * 0.6 * (1 - a), yawPuits, Mth.lerp(a, COUCHE, -3f), 0.5f, false);
        } else if (t <= r + 146) {                                  // debout, par ses yeux : l'épave qui brûle, le titre
            if (t == r + 82) {
                son(CineSons.CARILLON_TITRE, 1f, 1f);
            }
            titre = t < r + 101 ? k(r + 82, r + 101) : 1f - k(r + 126, r + 142);
            float balaye = Mth.lerp(k(r + 82, r + 144), -18f, 14f);
            orienter(reveil.x, reveil.y + OEIL, reveil.z, yawPuits + balaye, 3f, 0.15f, false);
            if (t >= r + 131) {
                noir = k(r + 131, r + 145);
            }
        } else {                                                    // retour à nos yeux
            if (t == r + 147) {
                titre = 0f;
                regarderLePuits(mc);
            }
            Vec3 yeux = mc.player.getEyePosition();
            orienter(yeux.x, yeux.y, yeux.z, mc.player.getYRot(), mc.player.getXRot(), 1f, true);
            noir = 1f - k(r + 147, r + 171);
            if (t >= FIN) {
                finir();
            }
        }
    }

    /** Interrupteur des essais (HeraliZ Capture) : ce que coûtent les trois feux. */
    static boolean feuxVisibles = true;

    /** L'épave du refuge brûle encore : flammes, fumée noire, lueur au sol (à moins de 70 blocs ; ailleurs, une comparaison). */
    private static void feuxEpave() {
        Minecraft mc = Minecraft.getInstance();
        if (!feuxVisibles || mc.level == null || mc.isPaused() || !NueeRendu.pret()) {
            return;
        }
        Vec3 o = mc.gameRenderer.getMainCamera().getPosition();
        if (!PlateauRendu.epavePres(mc.level, o, 70)) {
            return;
        }
        long g = mc.level.getGameTime();
        List<double[]> feux = PlateauRendu.feux();
        for (int i = 0; i < feux.size(); i++) {
            double[] f = feux.get(i);
            float h = (float) f[3];
            Recettes.flamme(N, f[0] + N.g() * 0.45 * h, f[1] + 0.05, f[2] + N.g() * 0.45 * h, 1.8f * h, true);
            if ((g + i * 2) % 6 == 0) {
                Recettes.fumeeDeFeu(N, f[0] + N.g() * 0.3, f[1] + 1.5 * h, f[2] + N.g() * 0.3, 1.1f * h, 0.45f, 80);
            }
            if ((g + i) % 3 == 0) {
                lueurSol(f[0], f[1], f[2], 6.5f * h, 0.20f);
            }
            if ((g + i * 9) % 40 == 0) {
                Recettes.etincelles(N, f[0], f[1] + 0.8, f[2], 0.25f, 3, 0.5f, 0);
            }
        }
        if (!feux.isEmpty()) {
            double[] f = feux.get(0);
            NueeRendu.foyer(f[0], f[1] + 0.8, f[2], 4f, 0.8f);
        }
    }

    /** Au réveil, des cendres encore rouges passent devant lui. */
    private static void cendres() {
        if (!NueeRendu.pret() || t % 3 != 0) {
            return;
        }
        double d = 2.0 + 7.0 * N.r(), l = N.g() * 3.0;
        int i = N.naitre(Nuee.BOUFFEE, Nuee.I_HALO, Nuee.LUEUR, reveil.x + dirPuits.x * d - dirPuits.z * l, reveil.y + 0.2 + 2.2 * N.r(), reveil.z + dirPuits.z * d + dirPuits.x * l,
                N.g() * 0.012, 0.012 + 0.018 * N.r(), N.g() * 0.012, 60 + (int) (N.r() * 60), true);
        N.taille(i, 0.05f, 0.025f, 0.02f).vol(i, 0.99f, -0.0003f, 1.5f).couleur(i, 0xFF8A3A, 0.9f).fondu(i, 8f, 0.4f);
    }

    // ---------------------------------------------------------------------------------------------- lumière des scènes
    private static final float[] CHAUD = {1.0f, 0.66f, 0.31f};

    /** Lampes, ambiance, contre-jour, brume et exposition du tick (CineLumiere) : tout l'éclairage de la cinématique est ici. Les lampes
     *  données après cuites() sont déjà peintes dans le décor : elles n'éclairent que le train et les acteurs. */
    private static void lumieres() {
        CineLumiere.tick();
        if (coupePlan) {
            CineLumiere.coupe();
            coupePlan = false;
        }
        double xt = PlateauRendu.train;
        if (PlateauRendu.mode == 2) {
            CineLumiere.ciel(0.030f, 0.042f, 0.075f);
            CineLumiere.sol(0.018f, 0.018f, 0.024f);
            CineLumiere.contreJour(0.62f, 0.42f, -0.66f, 1f, 0.16f, 0.22f, 0.36f);
            boolean dedans = t >= G_PORTE + 12 && !(t >= G_QUAI && t < G_VITRE);
            CineLumiere.brume(0.030f, 0.042f, 0.070f, 0.010f);
            CineLumiere.brumeBasse(1.2f, 1.2f, 0.012f, 8f);
            CineLumiere.image(dedans ? 1.42f : 1.55f, 1.04f);
            if (PlateauRendu.phares > 0.02f) {
                CineLumiere.lampe(xt + T + NEZ + 5, 1.7, 0, 26f, 1f, 0.90f, 0.68f, 9f * PlateauRendu.phares, 1.2f);
            }
            CineLumiere.lampe(xt + BOUT_X - 1.2, 0.9, 0, 3.4f, 1f, 0.22f, 0.13f, 0.20f, 1.2f);       // feux rouges de queue : à peine une teinte sur les plus proches
            CineLumiere.cuites();
            // les lampes du quai les plus proches de la caméra ; chacune garde sa place dans la liste
            double x = cam == null ? 0 : cam.getX() - sx;
            float[][] l = PlateauRendu.LAMPES_GARE;
            int d = 0;
            while (d + 4 < l.length && Math.abs(l[d + 4][0] - x) < Math.abs(l[d][0] - x)) {
                d++;
            }
            for (int s = 0; s < 4; s++) {
                int i = d + Math.floorMod(s - d, 4);
                CineLumiere.lampe(l[i][0], l[i][1], l[i][2], 11f, CHAUD[0], CHAUD[1], CHAUD[2], 6.8f, 0.25f);
            }
            if (t < G_VITRE && !HORDE.isEmpty()) {                 // la horde : une lueur froide de l'autre côté d'elle, qui la découpe
                CineLumiere.lampe(HORDE.get(1).x + (t >= G_QUAI ? 9 : -7), 4.5, -3.0, 20f, 0.40f, 0.55f, 0.90f, 16f, 2f);
            }
            return;
        }
        if (PlateauRendu.mode == 0) {
            CineLumiere.ciel(0.034f, 0.036f, 0.048f);
            CineLumiere.sol(0.024f, 0.022f, 0.022f);
            CineLumiere.contreJour(1f, 0.3f, 0f, 1f, 0.05f, 0.05f, 0.06f);
            CineLumiere.brume(0.012f, 0.011f, 0.012f, 0.012f);
            CineLumiere.brumeBasse(0f, 1f, 0f, 4f);
            boolean cabine = t >= C_DEBUT;
            CineLumiere.image((t >= V_DEHORS && t < V_DEDANS ? 1.55f : cabine ? 1.30f : 1.18f) * (1f - creux), 1f);
            CineLumiere.lampe(T + NEZ + 5, 1.7, 0, 28f, 1f, 0.92f, 0.72f, 10f, 1.2f);
            CineLumiere.cuites();
            double x = cam == null ? 0 : cam.getX() - sx;
            float[] cote = new float[1];
            for (int s = 0; s < 3; s++) {                           // les lampes du tunnel qui passent
                for (int i = -2; i <= 1; i++) {
                    double lx = PlateauRendu.lampeTunnel(x, i, cote);
                    if (Math.floorMod(Math.round((lx + PlateauRendu.parcours - 6) / 12.0), 3L) == s) {
                        CineLumiere.lampe(lx, 3.3, 3.75 * cote[0], 13f, 1f, 0.66f, 0.32f, 5.4f, 0.4f);
                        break;
                    }
                }
            }
            interieur(0.0, x);
            if (t >= V_VITRE && t < V_GROS) {                       // le mort de la vitre, éclairé en plein par la voiture : bien là, derrière le verre
                CineLumiere.lampe(VX - 0.3, PL + 1.9, 1.35, 3.6f, 1f, 0.86f, 0.64f, 2.6f, 0.35f);
            } else if (t >= V_GROS && t < V_RELEVE + 90) {          // gros plan : une lampe courte qui suit la tête (les reflets de la vitre restent sombres), puis sa traînée
                double a = t < V_TOMBE ? glisse() : Mth.lerp(k(V_TOMBE, V_LARGE), 1.0, 0.45);
                CineLumiere.lampe(teteX(a) + 0.05, teteY(a) + 0.08, 1.58, t < V_LARGE ? 1.25f : 1.6f, 1f, 0.88f, 0.70f, 2.9f, 0.35f);
            }
            secours();
            return;
        }
        // le terminus
        double P = PlateauRendu.PORTAIL;
        CineLumiere.ciel(0.034f, 0.040f, 0.056f);
        CineLumiere.sol(0.026f, 0.023f, 0.021f);
        CineLumiere.contreJour(0.4f, 0.6f, 0.4f, 1f, 0.10f, 0.12f, 0.17f);
        CineLumiere.brume(0.060f + 0.10f * feu, 0.052f + 0.045f * feu, 0.046f + 0.012f * feu, 0.006f + 0.002f * Math.min(1f, feu));
        CineLumiere.brumeBasse(-0.4f, 1.5f, 0.008f, 8f);
        CineLumiere.image((t < T_DEBUT + POV ? 1.28f : 1.45f) * (1f - creux), 1.04f);
        double nez = xt + T + NEZ;
        if (PlateauRendu.phares > 0.02f) {
            CineLumiere.lampe(nez + 5, 1.6, PlateauRendu.rame[2][2], 30f, 1f, 0.90f, 0.70f, 16f * PlateauRendu.phares, 1.2f);
        }
        if (t >= DERAILLE && t < CHOC) {                        // la lueur des étincelles sous la caisse
            float e = 0.6f + 0.4f * Mth.sin(t * 2.9f);
            CineLumiere.lampe(xt + T + 9, 0.1, PlateauRendu.rame[2][2] - 1.3, 9f, 1f, 0.62f, 0.28f, 7f * e, 0.4f);
        }
        if (feu > 0.01f) {
            CineLumiere.lampe(feuX, feuY, feuZ, 24f + 26f * Math.min(1.5f, feu), 1f, 0.43f, 0.12f, 34f * feu, 2.2f);
            CineLumiere.lampe(feuX - 11, 1.8, feuZ - 1.8, 20f, 1f, 0.40f, 0.10f, 12f * Math.min(1f, feu), 1.2f);
        }
        CineLumiere.cuites();
        for (int s = 0; s < 2; s++) {
            double x = cam == null ? 0 : cam.getX() - sx - P;
            float[] m = null;
            for (int i = s; i < PlateauRendu.LAMPES_GROTTE.length; i += 2) {
                if (m == null || Math.abs(PlateauRendu.LAMPES_GROTTE[i][0] - x) < Math.abs(m[0] - x)) {
                    m = PlateauRendu.LAMPES_GROTTE[i];
                }
            }
            CineLumiere.lampe(P + m[0], m[1], m[2], 22f, 1f, 0.66f, 0.33f, 26f, 0.5f);
        }
        if (t < T_DEBUT + POV) {
            interieur(xt, cam == null ? 0 : cam.getX() - sx);
            secours();
        }
    }

    /** La lampe de secours de la cabine, rouge, au-dessus de lui : elle éclaire de face le conducteur qui l'attaque. */
    private static void secours() {
        if (t < C_CRI || t >= T_DEBUT + POV || cam == null) {
            return;
        }
        float f = (t >= T_REPOUSSE && t < T_REVIENT ? 1.5f : 2.3f) * (0.82f + 0.18f * Mth.sin(t * 0.55f));
        CineLumiere.lampe(cam.getX() - sx - 0.05, cam.getY() + OEIL - sy + 0.35, cam.getZ() - sz + 0.05, 2.4f, 1f, 0.36f, 0.20f, f, 0.35f);
    }

    /** Lampes de l'intérieur qui éclairent les acteurs : plafonniers les plus proches, veilleuse ambrée (elle ne tremble pas : quand le
     *  courant faiblit, on distingue toujours la pièce), pupitre de la cabine. */
    private static void interieur(double xt, double x) {
        double u = x - xt;
        boolean cabine = u > T + 7.4;
        float g = (u > T - 12 ? PlateauRendu.dedansTete : PlateauRendu.dedans) / 11f;
        if (cabine) {
            CineLumiere.lampe(xt + T + 9.4, PL + 2.25, 0.1, 5f, 1f, 0.84f, 0.60f, 3.2f * g, 0.5f);
            CineLumiere.lampe(xt + T + 10.7, PL + 1.05, 0.25, 4f, 0.55f, 0.95f, 0.62f, 0.75f, 0.25f);      // les cadrans, par en dessous
            CineLumiere.lampe(xt + T + 11.6, PL + 1.9, -0.9, 5f, 0.62f, 0.72f, 1f, 0.55f, 0.4f);           // un peu de froid par le pare-brise
            return;
        }
        double c = Math.round(u / 2.6) * 2.6;
        CineLumiere.lampe(xt + c, PL + 2.35, 0, 6.5f, 1f, 0.82f, 0.56f, 3.6f * g, 0.5f);
        if (u > T - 12) {
            CineLumiere.lampe(xt + T + 7.3, PL + 2.15, 0.75, 7.5f, 1f, 0.52f, 0.20f, 1.7f, 0.5f);           // veilleuse près du mangeur
        }
    }

    // ---------------------------------------------------------------------------------------------- rendu et verrous
    @SubscribeEvent
    public static void overlays(RenderGuiOverlayEvent.Pre e) {
        if (actif) {
            e.setCanceled(true);
        }
    }

    /** Avant tous les autres : TaCZ dessine son arme dans ce même événement ; annulé d'abord, il ne la dessine plus. */
    @SubscribeEvent(priority = net.minecraftforge.eventbus.api.EventPriority.HIGHEST)
    public static void mains(RenderHandEvent e) {
        if (actif) {
            e.setCanceled(true);
            if (e.getHand() == net.minecraft.world.InteractionHand.MAIN_HAND) {
                // lumière de la scène, pas celle du monde (le plateau est en plein ciel)
                BrasFP.dessiner(e.getPoseStack(), e.getMultiBufferSource(), lumiereActeurs < 0 ? e.getPackedLight()
                        : net.minecraft.client.renderer.LightTexture.pack(lumiereActeurs, 0), e.getPartialTick());
            }
        }
    }

    @SubscribeEvent
    public static void nom(RenderNameTagEvent e) {
        // aucun nom de joueur pendant la cinématique (ni le sien, ni celui des autres arrivants)
        if (actif && (e.getEntity() == moi || e.getEntity() instanceof net.minecraft.world.entity.player.Player)) {
            e.setResult(Event.Result.DENY);
        }
    }

    @SubscribeEvent
    public static void gui(RenderGuiEvent.Post e) {
        if (!actif) {
            return;
        }
        GuiGraphics g = e.getGuiGraphics();
        Minecraft mc = Minecraft.getInstance();
        int w = g.guiWidth(), h = g.guiHeight();
        int bar = (int) (h * 0.11f * bandes);
        if (voile > 0.004f) {                                       // éclaircit les noirs, plus en haut (le ciel) qu'en bas
            g.fillGradient(0, 0, w, h, (int) (voile * 105) << 24 | 0x3D5580, (int) (voile * 38) << 24 | 0x3D5580);
        }
        if (noir > 0.004f) {
            g.fill(0, 0, w, h, ((int) (Mth.clamp(noir, 0f, 1f) * 255) << 24));
        }
        if (flash > 0.004f) {
            g.fill(0, 0, w, h, ((int) (Mth.clamp(flash, 0f, 1f) * 255) << 24) | 0xFFF4E6);
        }
        g.fill(0, 0, w, bar, 0xFF000000);
        g.fill(0, h - bar, w, h, 0xFF000000);
        // titres dans des polices DM Sans à leur vraie taille (22, 44 et 16 : avant, la police de Minecraft agrandie 2, 4
        // et 1,5 fois, floue) ; même centre et même milieu des capitales qu'avant (police de Minecraft : capitales de 7
        // points sous le haut de la ligne, milieu à 3,5 x l'agrandissement)
        if (t < sousTitreFin && !sousTitre.isEmpty()) {
            titreNet(g, mc, Component.literal(sousTitre).withStyle(st -> st.withFont(TITRE_22)), 22,
                    2 * (w / 4), 2 * ((h - bar) / 2 - 16) + 2 * 3.5f, 0xFFFFFF);
        }
        int a = (int) (Mth.clamp(titre, 0f, 1f) * 255);
        if (a > 8) {
            titreNet(g, mc, Component.literal("HERALIZ").withStyle(st -> st.withFont(TITRE_44)), 44,
                    4 * (w / 8), 4 * (h / 8 - 12) + 4 * 3.5f, (a << 24) | 0xF2E6D0);
            titreNet(g, mc, Component.translatable("heralisz_utils.cine.sous_titre").withStyle(st -> st.withFont(TITRE_16)), 16,
                    1.5f * (int) (w / 3f), 1.5f * ((int) (h / 3f) - 2) + 1.5f * 3.5f, (a << 24) | 0xB8B0A0);
        }
        if (attente == -1) {
            Component c = Component.translatable("heralisz_utils.cine.passer",
                    mc.options.keyJump.getTranslatedKeyMessage().getString().toUpperCase(Locale.ROOT)).withStyle(st -> st.withFont(PASSER));
            titreNet(g, mc, c, 9, 8 + mc.font.getSplitter().stringWidth(c) / 2f, h - Math.max(9f, h * 0.055f), 0xB0FFFFFF);
        }
    }

    /** Polices des titres (DM Sans gras 22 et 44, normale 16), tracées à leur vraie taille. */
    private static final ResourceLocation TITRE_22 = new ResourceLocation(HeraliszUtils.MODID, "ui_bold_22"),
            TITRE_44 = new ResourceLocation(HeraliszUtils.MODID, "ui_bold_44"),
            TITRE_16 = new ResourceLocation(HeraliszUtils.MODID, "ui_16"), PASSER = new ResourceLocation(HeraliszUtils.MODID, "ui_small");

    /**
     * Titre centré sur cx, milieu des capitales sur cy (DM Sans, décalage 1 : taille x 0,49309 - 1 sous le point de
     * dessin), à la vraie taille de sa police, posé sur un point de l'écran ; avec son ombre, comme avant.
     */
    private static void titreNet(GuiGraphics g, Minecraft mc, Component c, float taille, float cx, float cy, int couleur) {
        float x = cx - mc.font.getSplitter().stringWidth(c) / 2f, y = cy - (taille * 0.49309f - 1f);
        g.pose().pushPose();
        org.joml.Matrix4f m = g.pose().last().pose();
        double s = mc.getWindow().getGuiScale();
        float ex = m.m00() * x + m.m30(), ey = m.m11() * y + m.m31();
        float rx = (float) (Math.round(ex * s) / s), ry = (float) (Math.round(ey * s) / s);
        float kx = m.m00() == 0 ? 1 : m.m00(), ky = m.m11() == 0 ? 1 : m.m11();
        g.pose().translate(x + (rx - ex) / kx, y + (ry - ey) / ky, 0);
        g.drawString(mc.font, c, 0, 0, couleur, true);
        g.pose().popPose();
    }

    @SubscribeEvent
    public static void cacherJoueur(RenderPlayerEvent.Pre e) {
        // seul dans sa cinématique : tous les vrais joueurs sont cachés (soi et les autres arrivants), seuls les
        // acteurs de la scène (entités du client, numéros négatifs) restent
        if (actif && e.getEntity().getId() >= 0) {
            e.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void bloquer(MovementInputUpdateEvent e) {
        if (actif) {
            e.getInput().forwardImpulse = 0;
            e.getInput().leftImpulse = 0;
            e.getInput().up = e.getInput().down = e.getInput().left = e.getInput().right = false;
            e.getInput().jumping = false;
            e.getInput().shiftKeyDown = false;
        }
    }

    @SubscribeEvent
    public static void clics(InputEvent.InteractionKeyMappingTriggered e) {
        if (actif) {
            e.setCanceled(true);
            e.setSwingHand(false);
        }
    }

    @SubscribeEvent
    public static void angles(ViewportEvent.ComputeCameraAngles e) {
        if (actif) {
            float r = Mth.lerp((float) e.getPartialTick(), roulisAvant, roulisCam);
            if (secousse > 0.5f) {                                  // roulis du tremblement : lisse, pas un tirage par image
                float u = t + (float) e.getPartialTick();
                r += Mth.sin(u * 1.17f) * Mth.sin(u * 0.43f + 1f) * secousse * 0.3f;
            }
            e.setRoll(e.getRoll() + r);
        }
    }

    /** Brume du jeu pendant la cinématique (corps et bras du joueur, fumée) : loin, celle des décors est peinte par leur programme ;
     *  au réveil, celle du monde. */
    public static void brume(ViewportEvent.RenderFog e) {
        if (t >= NOIR || e.getType() != net.minecraft.world.level.material.FogType.NONE) {
            return;
        }
        e.setNearPlaneDistance(PlateauRendu.mode == 2 ? 25f : 40f);
        e.setFarPlaneDistance(PlateauRendu.mode == 2 ? 130f : 170f);
        e.setFogShape(com.mojang.blaze3d.shaders.FogShape.SPHERE);
        e.setCanceled(true);
    }

    public static void couleurBrume(ViewportEvent.ComputeFogColor e) {
        if (t >= NOIR) {
            return;
        }
        float[] c = PlateauRendu.mode == 2 ? BRUME_GARE : PlateauRendu.mode == 1 ? BRUME_GROTTE : BRUME_TUNNEL;
        e.setRed(c[0]);
        e.setGreen(c[1]);
        e.setBlue(c[2]);
    }

    private static final float[] BRUME_GARE = {0.13f, 0.17f, 0.25f}, BRUME_GROTTE = {0.20f, 0.17f, 0.15f}, BRUME_TUNNEL = {0.02f, 0.02f, 0.02f};

    @SubscribeEvent
    public static void champ(ViewportEvent.ComputeFov e) {
        if (actif && fov > 0) {
            e.setFOV(fov);
        }
    }
}
