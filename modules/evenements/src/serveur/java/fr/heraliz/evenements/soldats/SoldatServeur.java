package fr.heraliz.evenements.soldats;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import javax.annotation.Nullable;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.List;
import java.util.UUID;

/**
 * Soldat d'événement, côté serveur (26/12). Il décide 4 fois par seconde, chacun à son tour : un seul rayon de vue par décision,
 * deux de plus quand il cherche un abri. Calme : à son poste ou en ronde. Au combat : il se met à couvert, accroupi entre deux
 * rafales, debout pour tirer, change de place, contourne un joueur caché, lui lance rarement une grenade. Il tire de vraies
 * balles ({@link TirsSoldats}), avec un temps de réaction et une imprécision réglables, jamais au travers d'un mur, d'un
 * véhicule, d'un fourré ou d'un fumigène. Créé seulement par son escouade ; jamais par {@code new}.
 */
public class SoldatServeur extends Soldat {
    private static final double YEUX = 1.62;

    @Nullable
    private EscouadeServeur escouade;
    @Nullable
    private EscouadeServeur.Fiche fiche;

    // ------------------------------------------------------------------ cible et tir
    @Nullable
    private UUID cible;
    /** Heure où la cible actuelle a été vue pour la première fois, puis pour la dernière ; 0 : pas vue. */
    private long vueDepuis, vueFin;
    private int reaction, pause, reste, recharge, balles, chauffe, regardIndex;
    private double accumule;
    private boolean premiere = true, voit;
    private Vec3 dernierVu = Vec3.ZERO;
    private float versLacet, versTangage;

    // ------------------------------------------------------------------ marche
    @Nullable
    private Vec3 but;
    private final Deque<Vec3> etapes = new ArrayDeque<>();
    private boolean aLabri, coince;
    /** Pas avant cette heure : recherche d'un abri de ceux qui se couvrent d'abord. */
    private long prochainAbri;
    /**
     * Soldats aguerris : l'abri choisi et, tout près, la place d'où l'on voit la cible ({@code guet}, null : on la voit de l'abri même, ou pas d'abri).
     * Il sort, tire sa rafale, rentre. Un véhicule est plus haut qu'un homme : à l'abri derrière lui, debout, on ne voit rien.
     */
    @Nullable
    private Vec3 abri, guet, essaiGuet;
    private boolean auGuet;
    private long sorti;
    private int bloque, ronde, regardAuHasard;
    private long prochainMouvement, prochainPas;
    private double restait = 1e9, allure = 1;
    /** Recherche d'abri en cours : meilleure place essayée. */
    @Nullable
    private Vec3 essai;
    private double essaiNote;
    private boolean essaiAbri;
    private int essais;
    /** Sur un objet mobile : place dans son repère. */
    private double lx, ly, lz;

    public SoldatServeur(EntityType<? extends Soldat> type, Level level) {
        super(type, level);
    }

    /** Donne à cette entité neuve l'homme qu'elle joue (avant son arrivée dans le monde). */
    void incarner(EscouadeServeur e, EscouadeServeur.Fiche f) {
        escouade = e;
        fiche = f;
        entityData.set(TENUE, f.tenue);
        getAttribute(Attributes.MAX_HEALTH).setBaseValue(f.pvMax);
        getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(0.27 * f.r.vitesse());
        setHealth(Math.max(1f, Math.min(f.pvMax, f.pv)));
        balles = f.r.chargeur();
        pause = e.alea.nextInt(20);
        if (f.support != null) {
            entityData.set(SUPPORT, f.support.id());
            lx = f.place.x;
            ly = f.place.y;
            lz = f.place.z;
            entityData.set(LOCAL, new Vector3f((float) lx, (float) ly, (float) lz));
            setNoGravity(true);
            noPhysics = true;
        }
        if (f.role == Role.TOURELLE) {
            setInvisible(true);
            setInvulnerable(true);
        }
        yHeadRot = yBodyRot = getYRot();
        versLacet = getYRot();
        if (!f.arme.isEmpty()) {
            setItemSlot(EquipmentSlot.MAINHAND, TirsSoldats.arme(f.arme));
            setDropChance(EquipmentSlot.MAINHAND, 0);
            TirsSoldats.preparer(this);
            balistique = TirsSoldats.balistique(f.arme);
        }
    }

    /** Vol des balles de son arme ; null : inconnu, tir droit. */
    @Nullable
    private double[] balistique;

    @Nullable
    EscouadeServeur escouade() {
        return escouade;
    }

    @Nullable
    EscouadeServeur.Fiche fiche() {
        return fiche;
    }

    boolean coince() {
        return coince;
    }

    /** Place dans le repère de l'escouade (objet mobile, sinon monde). */
    Vec3 place() {
        return fiche != null && fiche.support != null ? new Vec3(lx, ly, lz) : position();
    }

    /** Ramené à son poste par le garde-fou de l'escouade. */
    void replacer(Vec3 repere, Vec3 monde) {
        lx = repere.x;
        ly = repere.y;
        lz = repere.z;
        arreter();
        teleportTo(monde.x, monde.y, monde.z);
        coince = false;
    }

    private void arreter() {
        but = null;
        etapes.clear();
        bloque = 0;
        getNavigation().stop();
    }

    double degatsBalle() {
        return fiche == null || escouade == null ? 0 : fiche.r.degats() * escouade.difficulte.degats();
    }

    // ------------------------------------------------------------------ chaque tick
    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        EscouadeServeur e = escouade;
        EscouadeServeur.Fiche f = fiche;
        if (e == null || f == null || e.retiree()) {
            discard();
            return;
        }
        long t = level().getGameTime();
        if ((t + getId()) % 5 == 0) decider(e, f, t);
        tourner();
        feu(e, f, t);
    }

    @Override
    public void tick() {
        super.tick();
        if (!isRemoved() && fiche != null && fiche.support != null) marcherSurObjet(fiche);
    }

    private void decider(EscouadeServeur e, EscouadeServeur.Fiche f, long t) {
        LivingEntity c = e.enRepli() && !f.fixe ? null : choisir(e, t);
        voit = c != null && t - vueFin < 6;
        if (c == null) {
            calme(e, f, t);
            return;
        }
        if (voit) {
            dernierVu = c.position();
            viserVers(c.getX(), c.getY() + c.getBbHeight() * 0.62, c.getZ());
        } else if (dernierVu != Vec3.ZERO) {
            viserVers(dernierVu.x, dernierVu.y + 1.1, dernierVu.z);
        }
        TirsSoldats.viser(this, true);
        if (!f.fixe) {
            if (c instanceof ServerPlayer) e.regard(distanceTo(c), !voit && (aLabri || guet != null));
            bouger(e, f, c, t);
        }
        // accroupi à l'abri entre deux rafales, debout pour tirer
        boolean bas = !f.fixe && !lourd() && (recharge > 0 || aLabri && but == null && (pause > 8 || !voit));
        gestes(bas, true, recharge > 0);
        // une grenade contre celui qui reste caché
        if (!voit && !f.fixe && !lourd() && c instanceof ServerPlayer && dernierVu != Vec3.ZERO && t - vueFin > 70 && t - vueFin < 400) {
            double d = dernierVu.distanceTo(position());
            if (d > 7 && d < 24 && random.nextDouble() < e.difficulte.grenades() / 4 && e.grenadePermise()) GrenadesSoldats.lancer(this, dernierVu);
        }
    }

    // ------------------------------------------------------------------ qui viser
    /** Un rayon par décision : la cible actuelle, sinon la suivante de la liste. */
    @Nullable
    private LivingEntity choisir(EscouadeServeur e, long t) {
        ServerLevel l = (ServerLevel) level();
        ServerPlayer actuelle = cible == null ? null : l.getServer().getPlayerList().getPlayer(cible);
        double portee = (actuelle == null ? e.portee() : e.porteeContre(actuelle)) * 1.1;
        if (cible != null && (actuelle == null || !e.estCible(actuelle) || !EscouadeServeur.visable(actuelle) || actuelle.level() != l
                || actuelle.distanceToSqr(this) > portee * portee * 1.7)) {
            actuelle = null;
            cible = null;
            vueDepuis = vueFin = 0;
        }
        if (actuelle != null) {
            if (regarde(e, actuelle, t)) {
                noter(e, actuelle, t);
                return actuelle;
            }
            if (t - vueFin < 60) return actuelle;
        }
        ServerPlayer autre = suivante(e, l, actuelle);
        if (autre != null && regarde(e, autre, t)) {
            if (!autre.getUUID().equals(cible)) {
                cible = autre.getUUID();
                vueDepuis = 0;
            }
            if (!e.estCible(autre)) e.alerter(autre);
            noter(e, autre, t);
            return autre;
        }
        if (actuelle != null) return actuelle;
        // personne en vue : la cible connue la plus proche, là où elle a été vue ou d'où elle a tiré
        EscouadeServeur.Cible proche = null;
        double mieux = Double.MAX_VALUE;
        for (EscouadeServeur.Cible c : e.lesCibles().values()) {
            if (c.ou == null) continue;
            double d = c.ou.distanceToSqr(position());
            if (d < mieux) {
                mieux = d;
                proche = c;
            }
        }
        if (proche != null) {
            ServerPlayer p = l.getServer().getPlayerList().getPlayer(proche.id);
            if (p != null && p.level() == l && EscouadeServeur.visable(p)) {
                if (!proche.id.equals(cible)) {
                    cible = proche.id;
                    vueDepuis = vueFin = 0;
                }
                if (dernierVu == Vec3.ZERO || t - vueFin > 100) dernierVu = proche.ou;
                return p;
            }
        }
        LivingEntity m = e.menace;
        if (m != null && m.isAlive() && m.distanceToSqr(this) < 144 && regarde(e, m, t)) {
            if (vueDepuis == 0) {
                vueDepuis = t;
                reaction = 14;
            }
            vueFin = t;
            return m;
        }
        return null;
    }

    private void noter(EscouadeServeur e, ServerPlayer p, long t) {
        if (vueDepuis == 0 || t - vueFin > 50) {
            vueDepuis = t;
            premiere = true;
            ReglagesSoldats.Difficulte d = e.difficulte;
            reaction = d.reactionMin() + random.nextInt(Math.max(1, d.reactionMax() - d.reactionMin() + 1));
        }
        vueFin = t;
        dernierVu = p.position();
        e.vu(p);
    }

    /** La cible suivante à essayer : celles de l'escouade, et (à vue) les joueurs de la zone. */
    @Nullable
    private ServerPlayer suivante(EscouadeServeur e, ServerLevel l, @Nullable ServerPlayer sauf) {
        List<ServerPlayer> joueurs = l.players();
        int n = joueurs.size();
        boolean aVue = e.ordres.engagement == Engagement.A_VUE;
        if (n == 0 || !aVue && e.lesCibles().isEmpty()) return null;
        for (int k = 0; k < n; k++) {
            ServerPlayer p = joueurs.get((regardIndex + k) % n);
            double portee = e.porteeContre(p) * 1.1;
            if (p == sauf || p.distanceToSqr(this) > portee * portee || !EscouadeServeur.visable(p)) continue;
            if (!e.estCible(p)) {
                if (!aVue) continue;
                Vec3 q = p.position();
                if (fiche != null && fiche.support != null) q = fiche.support.versLocal(q.x, q.y, q.z, l.getGameTime());
                if (!e.ordres.zone.contient(q.x, q.y, q.z)) continue;
            }
            regardIndex = (regardIndex + k + 1) % n;
            return p;
        }
        return null;
    }

    private Vec3 yeux() {
        return new Vec3(getX(), getY() + (fiche != null && fiche.fixe ? getEyeHeight() : YEUX), getZ());
    }

    /** Vois-je ce corps (une fois la poitrine, une fois la tête) ? */
    private boolean regarde(EscouadeServeur e, LivingEntity c, long t) {
        double portee = (c instanceof ServerPlayer p ? e.porteeContre(p) : e.portee()) * 1.1;
        if (c.distanceToSqr(this) > portee * portee) return false;
        Vec3 b = new Vec3(c.getX(), c.getY() + c.getBbHeight() * ((t / 5 + getId() & 1) == 0 ? 0.6 : 0.9), c.getZ());
        return libre(e, yeux(), b);
    }

    private boolean libre(EscouadeServeur e, Vec3 a, Vec3 b) {
        if (e.dansLaFumee(a, b)) return false;
        if (fiche != null && fiche.support != null) {
            double t = level().getGameTime();
            Vec3 la = fiche.support.versLocal(a.x, a.y, a.z, t), lb = fiche.support.versLocal(b.x, b.y, b.z, t);
            if (fiche.support.arret(la.x, la.y, la.z, lb.x, lb.y, lb.z) >= 0) return false;
        }
        if (e.ordres.obstacles != null && e.ordres.obstacles.coupe(a, b)) return false;
        return SolSoldats.degage((ServerLevel) level(), a, b);
    }

    private void viserVers(double x, double y, double z) {
        Vec3 o = yeux();
        double dx = x - o.x, dy = y - o.y, dz = z - o.z;
        versLacet = (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90f;
        versTangage = (float) -(Mth.atan2(dy, Math.sqrt(dx * dx + dz * dz)) * Mth.RAD_TO_DEG);
    }

    /** Tourne vers ce qu'il vise, sans pivoter d'un coup (le lourd, encore moins vite) ; en marche sans rien voir, il regarde où il va. */
    private void tourner() {
        if (but != null && !voit && !getNavigation().isDone()) return;
        float vitesse = lourd() ? 7f : 16f, l = Mth.approachDegrees(yHeadRot, versLacet, vitesse);
        setYRot(l);
        yHeadRot = l;
        yBodyRot = l;
        setXRot(Mth.approachDegrees(getXRot(), versTangage, vitesse));
    }

    // ------------------------------------------------------------------ tir
    private void feu(EscouadeServeur e, EscouadeServeur.Fiche f, long t) {
        if (recharge > 0) {
            if (--recharge == 0) {
                balles = f.r.chargeur();
                gestes(accroupi(), vise(), false);
            }
            return;
        }
        if (reste > 0) {
            if (chauffe > 0) {                                                       // le minigun monte en régime
                chauffe--;
                return;
            }
            if (!voit && t - vueFin > 14 && !lourd() || cible == null && e.menace == null) {
                finRafale(e);
                return;
            }
            accumule += f.r.cadence() / 1200.0;
            while (accumule >= 1 && reste > 0) {
                accumule -= 1;
                reste--;
                balles--;
                balle(e, f);
            }
            if (reste <= 0) finRafale(e);
            if (balles <= 0) {
                recharge = lourd() ? 70 : f.role == Role.APPUI ? 80 : 46;
                gestes(accroupi(), true, true);
                TirsSoldats.bruitRecharge(this);
            }
            return;
        }
        if (pause > 0) {
            pause--;
            return;
        }
        if (!voit || vueDepuis == 0 || t - vueDepuis < reaction || accroupi()) return;
        if (Math.abs(Mth.wrapDegrees(yHeadRot - versLacet)) > 12) return;
        reste = f.r.rafaleMin() + random.nextInt(Math.max(1, f.r.rafaleMax() - f.r.rafaleMin() + 1));
        accumule = 1;
        chauffe = f.r.chauffe();
        if (chauffe > 0) TirsSoldats.bruitChauffe(this);
    }

    private void finRafale(EscouadeServeur e) {
        ServerPlayer vise = cible != null && voit && level().getServer() != null ? level().getServer().getPlayerList().getPlayer(cible) : null;
        if (vise != null) e.rafale(vise);
        reste = 0;
        premiere = false;
        ReglagesSoldats.Difficulte d = e.difficulte;
        pause = d.pauseMin() + random.nextInt(Math.max(1, d.pauseMax() - d.pauseMin() + 1));
        if (fiche != null && fiche.role == Role.PRECISION) pause += 20;
        if (e.tireurLoin() != null && !e.eclaireur(fiche)) pause *= 2;             // à couvert : il se montre moins souvent
    }

    private void balle(EscouadeServeur e, EscouadeServeur.Fiche f) {
        LivingEntity c = cible == null ? e.menace : ((ServerLevel) level()).getServer().getPlayerList().getPlayer(cible);
        Vec3 o = yeux();
        float lacet = versLacet, tangage = versTangage;
        double ecart = e.difficulte.imprecision() * f.r.imprecision() * (premiere ? 1.6 : 1.0);
        if (c != null && c.level() == level() && voit) {
            // là où elle sera au tick suivant : un joueur qui court n'est pas visé derrière lui
            double dx = c.getX() * 2 - c.xOld - o.x, dz = c.getZ() * 2 - c.zOld - o.z, dy = c.getY() + c.getBbHeight() * 0.6 - o.y;
            lacet = (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90f;
            double plat = Math.sqrt(dx * dx + dz * dz);
            dy += TirsSoldats.chute(balistique, plat);                                  // visé un peu haut : la balle tombe en route
            tangage = (float) -(Mth.atan2(dy, plat) * Mth.RAD_TO_DEG);
            if (c.isSprinting()) ecart *= 1.45;
            else if (c instanceof ServerPlayer p) ecart *= e.reglage(p, plat);
        } else {
            ecart *= 1.8;                                                            // tir de couverture vers l'endroit où il était
        }
        if (f.support != null || !getNavigation().isDone()) ecart *= 1.25;
        e.tir();
        TirsSoldats.tirer(this, (float) Mth.clamp(tangage + random.nextGaussian() * ecart, -89, 89), (float) (lacet + random.nextGaussian() * ecart));
    }

    // ------------------------------------------------------------------ marche
    private void calme(EscouadeServeur e, EscouadeServeur.Fiche f, long t) {
        reste = 0;
        vueDepuis = vueFin = 0;
        aLabri = false;
        abri = guet = null;
        auGuet = false;
        essais = 0;
        dernierVu = Vec3.ZERO;
        if (vise()) TirsSoldats.viser(this, false);
        if (recharge <= 0) gestes(false, false, false);
        List<Vec3> tournee = f.poste.ronde();
        if (!f.fixe) {
            Vec3 poste = tournee.isEmpty() ? f.poste.point() : tournee.get(ronde % tournee.size());
            if (but == null && place().distanceToSqr(poste) > (tournee.isEmpty() ? 1.2 : 2.0)) {
                if (t >= prochainPas || e.enRepli()) aller(poste, e.enRepli() ? 1.25 : 0.62);
                if (but == null) prochainPas = t + 40;
            } else if (but == null && !tournee.isEmpty()) {
                ronde++;
                prochainPas = t + 40 + random.nextInt(80);
            }
            avancer(e, t);
        }
        if (but == null && regardAuHasard-- <= 0) {
            regardAuHasard = 10 + random.nextInt(24);
            float base = tournee.isEmpty() ? f.poste.cap() + (f.support == null ? 0 : f.support.cap(t)) : yHeadRot;
            versLacet = base + (random.nextFloat() - 0.5f) * 110f;
            versTangage = random.nextFloat() * 12f - 3f;
        }
    }

    private void bouger(EscouadeServeur e, EscouadeServeur.Fiche f, LivingEntity c, long t) {
        avancer(e, t);
        if (reste > 0 && !lourd()) return;                                           // il ne court pas au milieu d'une rafale
        if (f.role == Role.MINIGUN) {
            // le lourd avance droit vers sa cible, puis s'arrête et arrose
            if (but == null && t >= prochainMouvement && reste <= 0 && c.distanceTo(this) > 14) {
                prochainMouvement = t + 40;
                essayerPlace(e, f, place().add(c.position().subtract(position()).normalize().scale(5)), 0.75);
            }
            return;
        }
        if (essais > 0) {                                                            // un abri essayé par décision, le meilleur de cinq
            chercherAbri(e, f, c);
            return;
        }
        if (e.tireurLoin() != null) {                                                // attaqués de trop loin : à couvert, un ou deux avancent par bonds
            guet = null;
            auGuet = false;
            if (but != null || t < prochainMouvement) return;
            boolean bond = avance(e, f, c);
            if (bond || !aLabri || random.nextInt(4) == 0) {
                essais = 7;
                essai = null;
                essaiNote = -1e9;
            }
            prochainMouvement = t + (bond ? 45 + random.nextInt(40) : 120 + random.nextInt(160));
            return;
        }
        if (guet != null) {                                                           // aguerri, abri et poste de tir connus : il va de l'un à l'autre
            if (but != null) return;
            if (auGuet) {
                if (recharge > 0 || reste <= 0 && pause > 10 || !voit && t - sorti > 50) {
                    auGuet = false;
                    aLabri = true;
                    aller(abri, 1.3);
                }
                return;
            }
            if (recharge <= 0 && pause <= 8) {
                if (t >= prochainMouvement) {                                         // il change d'abri de temps en temps
                    guet = null;
                    aLabri = false;
                    prochainAbri = 0;
                } else {
                    auGuet = true;
                    aLabri = false;
                    sorti = t;
                    aller(guet, 1.25);
                }
            }
            return;
        }
        if (e.difficulte.couvert() && !aLabri && but == null && t >= prochainAbri) {     // découvert : à l'abri d'abord
            essais = 8;
            essai = null;
            essaiNote = -1e9;
            prochainAbri = t + 80;
            prochainMouvement = t + 240 + random.nextInt(200);
            return;
        }
        boolean tient = f.role == Role.APPUI || f.role == Role.PRECISION, cache = !voit && t - vueFin > 100;
        if (but != null || t < prochainMouvement && !(cache && !tient && t > prochainMouvement - 100)) return;
        if (!aLabri || !tient) {
            essais = 5;
            essai = null;
            essaiNote = -1e9;
        }
        prochainMouvement = t + 100 + random.nextInt(tient ? 300 : 140);
    }

    /** Éclaireur encore trop loin de sa cible : il bondit vers elle. */
    private static boolean avance(EscouadeServeur e, EscouadeServeur.Fiche f, LivingEntity c) {
        double pres = e.portee() * 0.85;
        return e.eclaireur(f) && f.entite != null && f.entite.distanceToSqr(c) > pres * pres;
    }

    /**
     * Une place possible autour de lui : à l'abri accroupi, d'où l'on voit debout, sans trop s'éloigner de son poste. Attaqués de loin : d'abord les
     * abris des véhicules ; un éclaireur cherche de 6 à 11 blocs devant lui, vers le tireur.
     */
    private void chercherAbri(EscouadeServeur e, EscouadeServeur.Fiche f, LivingEntity c) {
        essais--;
        Vec3 ici = place(), p;
        boolean loin = e.tireurLoin() != null, bond = loin && avance(e, f, c);
        if (bond) {
            double a = Math.atan2(c.getZ() - ici.z, c.getX() - ici.x) + (random.nextDouble() - 0.5) * 1.5, r = 6 + random.nextDouble() * 5;
            p = ici.add(Math.cos(a) * r, 0, Math.sin(a) * r);
        } else if (!e.couverts.isEmpty() && random.nextInt(loin || e.difficulte.couvert() ? 8 : 3) > 0) {
            p = e.couverts.get(random.nextInt(e.couverts.size()));
        } else {
            double a = random.nextDouble() * Math.PI * 2, r = 2.5 + random.nextDouble() * 7;
            p = ici.add(Math.cos(a) * r, 0, Math.sin(a) * r);
        }
        double laisse = loin && e.eclaireur(f) ? ReglagesSoldats.bond : ReglagesSoldats.laisse;
        if (p.distanceToSqr(f.poste.point()) <= laisse * laisse && e.ordres.zone.contient(p.x, p.y, p.z)) {
            double y = hauteur(f, p);
            Vec3 m = Double.isNaN(y) ? null : f.support == null ? new Vec3(p.x, y, p.z) : f.support.versMonde(p.x, y, p.z, level().getGameTime());
            if (m != null && !prise(e, m)) {
                Vec3 oeil = new Vec3(c.getX(), c.getEyeY(), c.getZ());
                boolean abri = !libre(e, oeil, m.add(0, 0.75, 0));
                boolean vue = libre(e, m.add(0, YEUX, 0), oeil), aguerri = e.difficulte.couvert() && !loin && f.support == null;
                Vec3 g = aguerri && abri && !vue ? posteDeTir(e, m, oeil) : null;
                double note = bond ? (distanceTo(c) - m.distanceTo(c.position())) * 0.25 + random.nextDouble() * 0.5
                        : loin ? (abri ? 5 : 0) - m.distanceTo(position()) * 0.08 + random.nextDouble() * 0.5
                        : (aguerri ? abri ? vue ? 7 : g != null ? 6.5 : 0.5 : vue ? 2 : 0 : (abri ? 3 : 0) + (vue ? 2 : 0)) - Math.abs(m.distanceTo(c.position()) - 18) * 0.05 - m.distanceTo(position()) * 0.05 + random.nextDouble() * 0.5;
                if (note > essaiNote && (abri || !bond)) {                            // un bond ne finit jamais à découvert : sinon il attend un vrai abri devant lui
                    essaiNote = note;
                    essai = new Vec3(p.x, y, p.z);
                    essaiAbri = abri;
                    essaiGuet = g;
                }
            }
        }
        if (essais == 0 && essai != null) {
            aLabri = essaiAbri;
            abri = essai;
            guet = essaiGuet;
            auGuet = false;
            aller(essai, 1.18);
            essai = null;
            essaiGuet = null;
        }
    }

    /** À un pas et demi ou deux de l'abri, d'un côté ou de l'autre : la place d'où l'on voit la cible, au milieu d'un bloc (là où le chemin s'arrête) ; null : aucune. */
    @Nullable
    private Vec3 posteDeTir(EscouadeServeur e, Vec3 m, Vec3 oeil) {
        double dx = oeil.x - m.x, dz = oeil.z - m.z, d = Math.sqrt(dx * dx + dz * dz);
        if (d < 1) return null;
        double cote = random.nextBoolean() ? 1 : -1;
        for (int k = 0; k < 4; k++) {
            double r = (k < 2 ? 1.5 : 2.3) * ((k & 1) == 0 ? cote : -cote);
            double x = Mth.floor(m.x - dz / d * r) + 0.5, z = Mth.floor(m.z + dx / d * r) + 0.5, y = SolSoldats.sol((ServerLevel) level(), x, m.y, z, 1);
            if (!Double.isNaN(y) && libre(e, new Vec3(x, y + YEUX, z), oeil)) return new Vec3(x, y, z);
        }
        return null;
    }

    private double hauteur(EscouadeServeur.Fiche f, Vec3 p) {
        return f.support != null ? f.support.sol(p.x, p.y, p.z) : SolSoldats.sol((ServerLevel) level(), p.x, p.y, p.z, 3);
    }

    /** Un autre y est déjà, ou y va. */
    private boolean prise(EscouadeServeur e, Vec3 m) {
        for (EscouadeServeur.Fiche f : e.hommes()) {
            if (f == fiche || f.entite == null || f.entite.isRemoved()) continue;
            SoldatServeur s = f.entite;
            if (s.distanceToSqr(m) < 2.6 || s.but != null && f.support == null && s.but.distanceToSqr(m) < 2.6) return true;
        }
        return false;
    }

    private void essayerPlace(EscouadeServeur e, EscouadeServeur.Fiche f, Vec3 p, double vitesse) {
        double laisse = ReglagesSoldats.laisse;
        if (p.distanceToSqr(f.poste.point()) > laisse * laisse || !e.ordres.zone.contient(p.x, p.y, p.z)) return;
        double y = hauteur(f, p);
        if (!Double.isNaN(y)) aller(new Vec3(p.x, y, p.z), vitesse);
    }

    /** Va à cette place (repère de l'escouade) : chemin court du jeu, ou chemins fournis pour l'objet mobile. */
    private void aller(Vec3 p, double vitesse) {
        etapes.clear();
        but = p;
        allure = vitesse;
        restait = 1e9;
        bloque = 0;
        EscouadeServeur.Fiche f = fiche;
        if (f != null && f.support != null) {
            if (!f.support.passe(lx, ly, lz, p.x, p.y, p.z)) {
                Chemins c = escouade == null ? null : escouade.ordres.chemins;
                List<Vec3> l = c == null ? List.of() : c.trajet(place(), p);
                if (l.isEmpty()) {
                    but = null;
                    return;
                }
                etapes.addAll(l);
            }
            etapes.add(p);
            return;
        }
        if (!getNavigation().moveTo(p.x, p.y, p.z, vitesse)) but = null;
    }

    /** Arrivé, ou plus aucun progrès depuis 2 s : il s'arrête là. */
    private void avancer(EscouadeServeur e, long t) {
        if (but == null) return;
        double d = place().distanceToSqr(but);
        // vers un poste de tir, au plus juste : à un mètre près, il resterait caché
        if (d < (auGuet ? 0.1 : 0.9) || fiche != null && fiche.support == null && getNavigation().isDone() && d < 4) {
            arreter();
            coince = false;
            return;
        }
        if (d < restait - 0.15) {
            restait = d;
            bloque = 0;
        } else if (++bloque > 8) {
            arreter();
            aLabri = false;
            prochainMouvement = t + 40;
            prochainPas = t + 40;
            // au calme, il n'arrive pas à revenir à son poste : au garde-fou de l'escouade de le ramener
            if (!e.enCombat() && fiche != null && place().distanceToSqr(fiche.poste.point()) > 9) coince = true;
        }
    }

    /** Sur un objet mobile : un pas dans son repère, à la hauteur du pont, puis dans le monde à l'heure du jeu. */
    private void marcherSurObjet(EscouadeServeur.Fiche f) {
        SupportMobile s = f.support;
        long t = level().getGameTime();
        Vec3 p = f.fixe ? null : etapes.peek();
        if (p != null) {
            double dx = p.x - lx, dz = p.z - lz, d = Math.sqrt(dx * dx + dz * dz), pas = Math.min(d, 0.17 * allure * f.r.vitesse());
            if (d < 0.2) etapes.poll();
            if (d > 1e-4) {
                double nx = lx + dx / d * pas, nz = lz + dz / d * pas, y = s.sol(nx, ly, nz);
                if (Double.isNaN(y)) {
                    arreter();
                } else {
                    lx = nx;
                    ly = y;
                    lz = nz;
                    if (!voit) versLacet = (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90f + s.cap(t);
                }
            }
        }
        Vector3f v = entityData.get(LOCAL);
        if ((t & 1) == 0 && Math.abs(v.x - lx) + Math.abs(v.y - ly) + Math.abs(v.z - lz) > 0.02) entityData.set(LOCAL, new Vector3f((float) lx, (float) ly, (float) lz));
        Vec3 m = s.versMonde(lx, ly, lz, t);
        setPos(m.x, m.y, m.z);
        setDeltaMovement(Vec3.ZERO);
        fallDistance = 0;
    }

    // ------------------------------------------------------------------ dégâts et mort
    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (escouade == null || fiche == null || isDeadOrDying() || source.getEntity() instanceof Soldat) return false;
        if (source.getEntity() instanceof ServerPlayer p) {
            if (p.isSpectator()) return false;
            if (p.distanceTo(this) > ReglagesSoldats.porteeMax) amount *= (float) ReglagesSoldats.partLoin;
            float avant = getHealth();
            boolean oui = super.hurt(source, amount);
            if (oui && !p.isCreative()) escouade.touche(this, p, Math.max(0, avant - Math.max(0, getHealth())));
            return oui;
        }
        return super.hurt(source, amount);
    }

    @Override
    public void die(DamageSource source) {
        boolean deja = dead;
        super.die(source);
        if (deja || escouade == null) return;
        ServerPlayer par = source.getEntity() instanceof ServerPlayer p ? p : getKillCredit() instanceof ServerPlayer q ? q : null;
        escouade.mort(this, par);
    }

    /** Le corps fouillable a déjà pris sa place : l'entité s'en va tout de suite. */
    @Override
    protected void tickDeath() {
        if (!level().isClientSide && !isRemoved()) remove(RemovalReason.KILLED);
    }

    @Override
    protected void dropAllDeathLoot(DamageSource source) {
    }

    @Override
    protected void dropEquipment() {
    }

    @Override
    public boolean isPickable() {
        return (fiche == null || fiche.role != Role.TOURELLE) && super.isPickable();
    }

    @Override
    public boolean causeFallDamage(float hauteur, float mult, DamageSource s) {
        return false;
    }

    @Override
    public boolean canPickUpLoot() {
        return false;
    }
}
