package fr.heralisz.utils.zombies;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.event.common.EntityHurtByGunEvent;
import com.tacz.guns.resource.index.CommonGunIndex;
import fr.heralisz.utils.HeraliszUtils;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingDamageEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.LogicalSide;
import net.minecraftforge.fml.common.Mod;

import java.util.ArrayList;
import java.util.UUID;

/**
 * Démembrement des zombies HeraliZ (28/12, « à chaque fois qu'on tire à un endroit, ça détruit cet endroit précis ») : règles de
 * {@code maquettes/zombies_28dec/PLAN_DEMEMBREMENT.md}, nombres de la section {@code [demembrement]} de heraliz_zombies-server.toml.
 * <ul>
 * <li>la balle abîme le morceau qu'elle touche, et lui seul : creusé, puis l'os, puis parti (le torse et le cou s'arrêtent à l'os) ;</li>
 * <li>un casque prend d'abord les balles du haut de la tête, un gilet celles de la poitrine et des côtes ;</li>
 * <li>bras ou jambe : un tiers des dégâts ; jambe à l'os : il boite ; jambe partie : il rampe ; bras parti : il frappe moins fort ;</li>
 * <li>tir mortel à la tête : la tête part (entière, le dessus, une moitié ou un coin) ; une fois sur trois il marche encore quelques
 * secondes, la moindre balle le finit ; jamais après un fusil de précision.</li>
 * </ul>
 * Coût : un seul calcul par balle qui touche un zombie (au plus 33 boîtes) ; rien par tick, sauf le compte à rebours des zombies sans
 * tête, quand il y en a ; l'état part vers les joueurs seulement s'il change (deux nombres de {@link ZombieSurvie}). L'usure exacte
 * de chaque morceau reste ici, créée à la première blessure.
 * <p>
 * Le point d'impact vient de {@code TaczImpactZombieMixin} ; le zombie est jugé dans sa pose de repos (ou à plat ventre), pas dans
 * son geste du moment. Le corps à corps ne passe pas par là (il ne dit pas quelle partie est touchée).
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID)
public final class DemembrementServeur {
    private DemembrementServeur() {
    }

    /** Places du tableau d'usure d'un zombie : les 31 morceaux, le casque, les quatre quarts du gilet. */
    private static final int U_CASQUE = Morceaux.NOMBRE, U_GILET = U_CASQUE + 1, U_TAILLE = U_GILET + 4;
    private static final int MORCEAU = 0, CASQUE = 1, CASQUE_SAUTE = 2, GILET = 3, FINIR = 4;
    private static final UUID VITESSE = UUID.fromString("5b0e3c52-7a41-4d0e-9a51-2812c0de0001"), DEGATS = UUID.fromString("5b0e3c52-7a41-4d0e-9a51-2812c0de0002"),
            VUE = UUID.fromString("5b0e3c52-7a41-4d0e-9a51-2812c0de0003");

    // ---- le trajet de la balle en cours, noté par le mixin
    private static ZombieSurvie impactSur;
    private static double ox, oy, oz, dx, dy, dz;
    // ---- la balle en cours, entre la première et la dernière écoute de l'événement de TaCZ
    private static ZombieSurvie cours;
    private static int morceau, action;
    private static float poids;
    private static boolean precision;
    // ---- la dernière balle dans une tête : si elle tue, la tête part
    private static ZombieSurvie teteDe;
    private static long teteTick;
    private static int teteMorceau;
    private static boolean tetePrecision;
    // ---- zombies sans tête qui marchent encore
    private record SansTete(ZombieSurvie z, long fin, DamageSource coup) {
    }

    private static final ArrayList<SansTete> SANS_TETE = new ArrayList<>();
    private static ZombieSurvie epargne;
    private static long epargneTick;
    private static boolean enFin;

    /** Appelé par le mixin, juste avant que TaCZ ne fabrique son événement pour cette balle. */
    public static void impact(ZombieSurvie z, Vec3 de, Vec3 a) {
        impactSur = z;
        ox = de.x;
        oy = de.y;
        oz = de.z;
        dx = a.x - de.x;
        dy = a.y - de.y;
        dz = a.z - de.z;
    }

    // ------------------------------------------------------------------------------------------------ la balle
    /** Avant les règles des armes : quel morceau, et « tête » seulement si c'est vraiment la tête (ou le cou) et qu'aucun casque ne la couvre. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void viser(EntityHurtByGunEvent.Pre e) {
        cours = null;
        if (e.getLogicalSide() != LogicalSide.SERVER || !(e.getHurtEntity() instanceof ZombieSurvie z) || !z.isAlive()) return;
        if (!ZombiesConfig.DEMEMBREMENT.get()) return;
        Corps c = Corps.de(z.apparence());
        int p = z.protections();
        int m = morceau(z, c, e.isHeadShot());
        if (m < 0) return;
        String type = type(e.getGunId());
        precision = "sniper".equals(type);
        poids = poids(type, e, z);
        morceau = m;
        cours = z;
        if ((p & Morceaux.SANS_TETE) != 0) {
            action = FINIR;
        } else if (Morceaux.hautDeTete(m) && c.casque && (p & 3) != Morceaux.COIFFE_PARTIE) {
            boolean perce = precision && ZombiesConfig.PRECISION_CASQUE.get();
            action = perce ? CASQUE_SAUTE : CASQUE;
            e.setHeadshot(perce);
        } else if (m <= Morceaux.COU) {
            action = MORCEAU;
            e.setHeadshot(true);
        } else {
            int quart = m - Morceaux.POITRINE;
            action = c.gilet && quart >= 0 && quart < 4 && (p & Morceaux.giletPerce(quart)) == 0 ? GILET : MORCEAU;
            e.setHeadshot(false);
        }
    }

    /** Après les règles des armes : la blessure, et la part des dégâts qui passe. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void blesser(EntityHurtByGunEvent.Pre e) {
        ZombieSurvie z = cours;
        cours = null;
        if (z == null || z != e.getHurtEntity()) return;
        float base = e.getBaseAmount();
        if (action == FINIR) {
            e.setBaseAmount(Math.max(base, z.getHealth() + z.getAbsorptionAmount() + 1f));
            return;
        }
        long etat = z.etat();
        int p = z.protections();
        toucher(z, morceau, action, poids);
        if (action == CASQUE) {
            e.setBaseAmount(0f);
        } else if (action == GILET) {
            e.setBaseAmount(base * ZombiesConfig.GILET_DEGATS.get().floatValue());
        } else {
            if (morceau >= Morceaux.EPAULE) e.setBaseAmount(base * ZombiesConfig.DEGATS_MEMBRE.get().floatValue());
            if (morceau <= Morceaux.COU) {
                teteDe = z;
                teteTick = z.level().getGameTime();
                teteMorceau = morceau;
                tetePrecision = precision;
            }
        }
        if (etat != z.etat() || p != z.protections()) effets(z);
    }

    /** Une balle de ce poids dans ce morceau (ou dans la protection qui le couvre) : change le corps du zombie s'il y a lieu. */
    private static void toucher(ZombieSurvie z, int m, int action, float poids) {
        long etat = z.etat();
        int p = z.protections();
        Corps c = Corps.de(z.apparence());
        float[] u = usure(z, etat, p);
        if (action == CASQUE) {
            u[U_CASQUE] += poids;
            boolean saute = u[U_CASQUE] >= ZombiesConfig.CASQUE_BALLES.get();
            p = (p & ~3) | (saute ? Morceaux.COIFFE_PARTIE : Morceaux.COIFFE_CABOSSEE);
        } else if (action == GILET) {
            int quart = m - Morceaux.POITRINE;
            u[U_GILET + quart] += poids;
            p |= Morceaux.giletTouche(quart);
            if (u[U_GILET + quart] >= ZombiesConfig.GILET_BALLES.get()) p |= Morceaux.giletPerce(quart);
        } else {
            // chapeau, capuche, cheveux : ils partent avec le morceau de crâne ; le casque percé par un fusil de précision aussi
            if (Morceaux.hautDeTete(m) && c.coiffe && (action == CASQUE_SAUTE || !c.casque)) p |= Morceaux.COIFFE_PARTIE;
            float division = Mth.clamp(z.getMaxHealth() / ZombiesConfig.VIE_MARCHEUR.get().floatValue(), 1f, ZombiesConfig.COSTAUD_BALLES.get().floatValue());
            float v = u[m] += poids / division;
            int nouveau = v >= ZombiesConfig.SEUIL_PARTI.get() ? Morceaux.PARTI : v >= ZombiesConfig.SEUIL_OS.get() ? Morceaux.OS
                    : v >= ZombiesConfig.SEUIL_CREUSE.get() ? Morceaux.CREUSE : Morceaux.INTACT;
            // le torse se troue mais ne part pas ; le cou ne part qu'avec la tête
            if (m >= Morceaux.COU && m < Morceaux.EPAULE && nouveau == Morceaux.PARTI) nouveau = Morceaux.OS;
            if (nouveau > Morceaux.etat(etat, m)) etat = Morceaux.mettre(etat, m, nouveau);
        }
        z.corps(etat, p);
    }

    private static float seuil(int etat) {
        return etat == Morceaux.INTACT ? 0f : etat == Morceaux.CREUSE ? ZombiesConfig.SEUIL_CREUSE.get().floatValue()
                : etat == Morceaux.OS ? ZombiesConfig.SEUIL_OS.get().floatValue() : ZombiesConfig.SEUIL_PARTI.get().floatValue();
    }

    /** L'usure de chaque morceau, créée à la première blessure à partir de ce qui se voit déjà sur le zombie. */
    private static float[] usure(ZombieSurvie z, long etat, int p) {
        float[] u = z.usure;
        if (u == null) {
            u = z.usure = new float[U_TAILLE];
            for (int m = 0; m < Morceaux.NOMBRE; m++) u[m] = seuil(Morceaux.etat(etat, m));
            if ((p & 3) == Morceaux.COIFFE_CABOSSEE) u[U_CASQUE] = 1f;
            for (int q = 0; q < 4; q++) if ((p & Morceaux.giletTouche(q)) != 0) u[U_GILET + q] = 1f;
        }
        return u;
    }

    /** Type de l'arme dans TaCZ : pistol, smg, rifle, shotgun, sniper, mg, rpg ; vide si inconnue. */
    private static String type(ResourceLocation arme) {
        if (arme == null) return "";
        CommonGunIndex index = TimelessAPI.getCommonGunIndex(arme).orElse(null);
        return index == null || index.getType() == null ? "" : index.getType();
    }

    private static float poids(String type, EntityHurtByGunEvent.Pre e, ZombieSurvie z) {
        double v;
        switch (type) {
            case "pistol", "smg" -> v = ZombiesConfig.USURE_PISTOLET.get();
            case "sniper" -> v = ZombiesConfig.USURE_PRECISION.get();
            case "shotgun" -> {
                LivingEntity tireur = e.getAttacker();
                double pres = ZombiesConfig.POMPE_PRES.get();
                v = tireur != null && tireur.distanceToSqr(z) <= pres * pres ? ZombiesConfig.USURE_POMPE_PRES.get() : ZombiesConfig.USURE_POMPE_LOIN.get();
            }
            default -> v = ZombiesConfig.USURE_FUSIL.get();
        }
        return (float) v;
    }

    /**
     * Le morceau que la balle touche : son trajet ramené dans le repère du modèle (16 unités par bloc, y vers le bas, pieds à 24, le
     * visage vers -z), comme le dessin le place. Sans trajet connu : un coin de la tête si TaCZ dit « tête », sinon le torse.
     */
    private static int morceau(ZombieSurvie z, Corps c, boolean teteSelonTacz) {
        long ef = Morceaux.effectif(z.etat());
        long partis = Morceaux.partis(ef);
        if (impactSur == z) {
            impactSur = null;
            float lacet = (180f - z.yBodyRot) * Mth.DEG_TO_RAD;
            float cos = Mth.cos(lacet), sin = Mth.sin(lacet);
            double px = ox - z.getX(), py = oy - z.getY(), pz = oz - z.getZ();
            float mx = (float) -(cos * px - sin * pz) * 16f, my = (float) (1.501 - py) * 16f, mz = (float) (sin * px + cos * pz) * 16f;
            float vx = (float) -(cos * dx - sin * dz), vy = (float) -dy, vz = (float) (sin * dx + cos * dz);
            boolean rampe = Morceaux.jambePartie(ef, 0) || Morceaux.jambePartie(ef, 1);
            int m = c.morceauTouche(mx, my, mz, vx, vy, vz, partis, rampe);
            if (teteSelonTacz && !rampe && m >= Morceaux.POITRINE) {
                // ce que TaCZ compte comme la tête reste la tête (sa boîte est un peu plus large que le crâne) : le bas du visage, du côté touché
                boolean gauche = m < Morceaux.EPAULE ? ((m - Morceaux.POITRINE) & 1) != 0
                        : m < Morceaux.CUISSE ? m >= Morceaux.EPAULE + Morceaux.GAUCHE : m >= Morceaux.CUISSE + Morceaux.GAUCHE;
                int visage = gauche ? 3 : 2;
                if ((partis >>> (2 * visage) & 1L) == 0) m = visage;
            }
            return m;
        }
        impactSur = null;
        RandomSource r = z.getRandom();
        int debut = teteSelonTacz ? 0 : Morceaux.POITRINE, nombre = teteSelonTacz ? 4 : 6, tir = r.nextInt(nombre);
        for (int i = 0; i < nombre; i++) {
            int m = debut + (tir + i) % nombre;
            if ((partis >>> (2 * m) & 1L) == 0 && c.existe(m)) return m;
        }
        return teteSelonTacz ? Morceaux.COU : Morceaux.POITRINE;
    }

    // ------------------------------------------------------------------------------------------------ la tête qui part
    /** Le coup qui tue par la tête l'emporte ; une fois sur trois, le zombie marche encore un moment sans elle. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void degats(LivingDamageEvent e) {
        if (!(e.getEntity() instanceof ZombieSurvie z) || z.level().isClientSide) return;
        long t = z.level().getGameTime();
        int p = z.protections();
        if ((p & Morceaux.SANS_TETE) != 0) {
            // le reste de la balle qui vient d'emporter la tête ne compte pas ; après, le moindre coup le finit
            if (z == epargne && t == epargneTick) e.setCanceled(true);
            else if (!enFin) e.setAmount(Math.max(e.getAmount(), z.getHealth() + 1f));
            return;
        }
        if (z != teteDe || t != teteTick || e.getAmount() < z.getHealth()) return;
        teteDe = null;
        RandomSource r = z.getRandom();
        boolean marche = !tetePrecision && r.nextDouble() < ZombiesConfig.SANS_TETE_CHANCE.get();
        long etat = z.etat();
        int m = teteMorceau, tirage = marche || m == Morceaux.COU ? 0 : r.nextInt(5);
        p |= Morceaux.COIFFE_PARTIE;
        if (tirage < 2) {                                             // la tête entière
            p |= Morceaux.SANS_TETE;
        } else if (tirage == 2) {                                     // le dessus du crâne
            for (int c = 0; c < 8; c++) if (Morceaux.hautDeTete(c)) etat = Morceaux.mettre(etat, c, Morceaux.PARTI);
        } else if (tirage == 3) {                                     // la moitié, du côté touché
            for (int c = 0; c < 8; c++) if ((c & 1) == (m & 1)) etat = Morceaux.mettre(etat, c, Morceaux.PARTI);
        } else {                                                      // le coin touché et celui du dessous (ou du dessus), l'os autour
            etat = Morceaux.mettre(etat, m, Morceaux.PARTI);
            etat = Morceaux.mettre(etat, m ^ 2, Morceaux.PARTI);
            if (Morceaux.etat(etat, m ^ 1) < Morceaux.OS) etat = Morceaux.mettre(etat, m ^ 1, Morceaux.OS);
            if (Morceaux.etat(etat, m ^ 4) < Morceaux.OS) etat = Morceaux.mettre(etat, m ^ 4, Morceaux.OS);
        }
        z.corps(etat, p);
        if (!marche) return;
        e.setCanceled(true);
        z.setHealth(1f);
        z.setSilent(true);
        epargne = z;
        epargneTick = t;
        int min = ZombiesConfig.SANS_TETE_MIN.get(), max = Math.max(min, ZombiesConfig.SANS_TETE_MAX.get());
        SANS_TETE.add(new SansTete(z, t + min + r.nextInt(max - min + 1), e.getSource()));
    }

    /** Rien à faire tant qu'aucun zombie ne marche sans tête. À la fin de son délai, le coup retenu le tue : il est compté à son tireur. */
    @SubscribeEvent
    public static void tick(TickEvent.ServerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || SANS_TETE.isEmpty()) return;
        for (int i = SANS_TETE.size() - 1; i >= 0; i--) {
            SansTete s = SANS_TETE.get(i);
            ZombieSurvie z = s.z;
            if (z.isRemoved() || !z.isAlive()) {
                SANS_TETE.remove(i);
                continue;
            }
            if (z.level().getGameTime() < s.fin) continue;
            SANS_TETE.remove(i);
            enFin = true;
            try {
                z.invulnerableTime = 0;
                z.hurt(s.coup, Float.MAX_VALUE);
                if (z.isAlive()) z.kill();
            } finally {
                enFin = false;
            }
        }
    }

    @SubscribeEvent
    public static void arret(ServerStoppedEvent e) {
        SANS_TETE.clear();
        impactSur = cours = teteDe = epargne = null;
    }

    // ------------------------------------------------------------------------------------------------ ce que ça change pour lui
    /**
     * Vitesse, force et vue du zombie d'après ses blessures (celles reçues depuis son arrivée : voir {@link Morceaux#acquis}). Réglé
     * une fois, quand le corps change : rien par tick. Gardé par Minecraft avec le zombie.
     */
    public static void effets(ZombieSurvie z) {
        long b = z.blessures();
        boolean rampe = Morceaux.jambePartie(b, 0) || Morceaux.jambePartie(b, 1);
        boolean boite = Morceaux.jambeCassee(b, 0) || Morceaux.jambeCassee(b, 1) || Morceaux.etat(b, Morceaux.PIED) == Morceaux.PARTI
                || Morceaux.etat(b, Morceaux.PIED + Morceaux.GAUCHE) == Morceaux.PARTI;
        int bras = (Morceaux.brasParti(b, 0) ? 1 : 0) + (Morceaux.brasParti(b, 1) ? 1 : 0);
        double vitesse = rampe ? ZombiesConfig.VITESSE_RAMPE.get() : boite ? ZombiesConfig.VITESSE_BOITE.get() : 1.0;
        double degats = (bras == 2 ? ZombiesConfig.DEGATS_SANS_BRAS.get() : bras == 1 ? ZombiesConfig.DEGATS_UN_BRAS.get() : 1.0)
                * (rampe ? ZombiesConfig.DEGATS_RAMPE.get() : 1.0);
        double vue = Morceaux.coinsDeTetePartis(b) >= 4 ? ZombiesConfig.VUE_DEMI_TETE.get() : 1.0;
        regler(z, Attributes.MOVEMENT_SPEED, VITESSE, "heraliz_demembrement_vitesse", vitesse);
        regler(z, Attributes.ATTACK_DAMAGE, DEGATS, "heraliz_demembrement_degats", degats);
        regler(z, Attributes.FOLLOW_RANGE, VUE, "heraliz_demembrement_vue", vue);
        // sans mâchoire, il ne crie plus : on l'entend moins venir
        if (Morceaux.sansMachoire(b) || (z.protections() & Morceaux.SANS_TETE) != 0) z.setSilent(true);
    }

    private static void regler(ZombieSurvie z, Attribute quoi, UUID id, String nom, double facteur) {
        AttributeInstance a = z.getAttribute(quoi);
        if (a == null) return;
        AttributeModifier avant = a.getModifier(id);
        double v = facteur - 1.0;
        if (avant != null) {
            if (Math.abs(avant.getAmount() - v) < 1.0e-6) return;
            a.removeModifier(id);
        }
        if (v < -1.0e-6) a.addPermanentModifier(new AttributeModifier(id, nom, v, AttributeModifier.Operation.MULTIPLY_TOTAL));
    }

    // ------------------------------------------------------------------------------------------------ pour le staff (essais, captures)
    /** Pose un corps tel quel (commande /zombies corps) : l'usure repart de ce qui se voit. */
    public static void poser(ZombieSurvie z, long etat, int protections) {
        z.usure = null;
        z.corps(etat, protections);
        effets(z);
    }

    /** Tire {@code nombre} balles de fusil au hasard sur le corps, selon les mêmes règles que les vraies (sans dégâts, la tête ne part pas d'un coup). */
    public static void rafale(ZombieSurvie z, int nombre) {
        Corps c = Corps.de(z.apparence());
        RandomSource r = z.getRandom();
        float poids = ZombiesConfig.USURE_FUSIL.get().floatValue();
        for (int i = 0; i < nombre; i++) {
            long partis = Morceaux.partis(Morceaux.effectif(z.etat()));
            int m = -1;
            for (int essai = 0; essai < 8 && m < 0; essai++) {
                int tir = r.nextInt(Morceaux.NOMBRE);
                if ((partis >>> (2 * tir) & 1L) == 0 && c.existe(tir)) m = tir;
            }
            if (m < 0) continue;
            int p = z.protections(), quart = m - Morceaux.POITRINE;
            int action = Morceaux.hautDeTete(m) && c.casque && (p & 3) != Morceaux.COIFFE_PARTIE ? CASQUE
                    : c.gilet && quart >= 0 && quart < 4 && (p & Morceaux.giletPerce(quart)) == 0 ? GILET : MORCEAU;
            toucher(z, m, action, poids);
        }
        effets(z);
    }
}
