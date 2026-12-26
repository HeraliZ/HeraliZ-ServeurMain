package fr.heraliz.capture.client;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.client.gameplay.IClientPlayerGunOperator;
import com.tacz.guns.api.event.common.EntityHurtByGunEvent;
import com.tacz.guns.api.event.common.GunFireEvent;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.config.common.AmmoConfig;
import com.tacz.guns.resource.pojo.data.gun.BulletData;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.multiplayer.PlayerInfo;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.LogicalSide;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.function.Consumer;

/**
 * Étape « tir_cible » (23/12, demande du propriétaire : « les balles touchent bien ») : un vrai jeu tire à la vraie arme sur un
 * joueur qui court, en le visant parfaitement là où il est AFFICHÉ (à chaque image, comme une main sans défaut qui compense aussi
 * le recul), et compte les balles que le serveur dit avoir touchées (le message de TaCZ qui fait la croix de touche).
 * <pre>{@code {"tir_cible": "HzBot001", "nom": "40 m course", "de": 190, "a": 210, "tirs": 15, "hauteur": 1.1,
 *  "decalages": [-0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6]}}</pre>
 * {@code decalages} : visée décalée de tant de blocs dans le sens de la course (négatif : derrière), en plus de l'avance due au
 * vol de la balle : si le serveur juge bien, le milieu des décalages qui touchent est 0 ; sinon, son écart est l'erreur du
 * serveur en blocs. {@code de}/{@code a} : trajet de la cible (x) ; pas de tir près des demi-tours. {@code image} : capture
 * pendant les tirs. Le script attend la fin.
 * Les résultats sont dans le journal de la capture : lignes « tirs ».
 */
final class TirCible {
    private static final String TIR = "key.tacz.shoot.desc", VISEE = "key.tacz.aim.desc";
    private static TirCible enCours;
    private static boolean branche;

    private final Consumer<String> journal;
    private final String cible, nom, image;
    private final double de, a, hauteur;
    private final int voulus;
    private final double[] decalages;
    /** {@code "clics": true} : un clic par balle (pistolet, fusil à verrou) au lieu du bouton tenu. */
    private final boolean clics;
    private final KeyMapping tir, visee;
    private int phase = -1, tirs, touches, tetes, attente = 30, ticks, ticksPhase;
    private int totalTirs, totalTouches;
    private boolean captureFaite;
    /** Vitesse affichée de la cible, lissée (blocs par tick). */
    private Vec3 vitesse = Vec3.ZERO;
    private double blocsParTick = 24, gravite = 0.15, frottement = 0.02;
    private final StringBuilder resume = new StringBuilder();

    private TirCible(Minecraft mc, JsonObject o, Consumer<String> journal) {
        this.journal = journal;
        cible = o.get("tir_cible").getAsString();
        nom = o.has("nom") ? o.get("nom").getAsString() : cible;
        de = o.has("de") ? o.get("de").getAsDouble() : -1.0E7;
        a = o.has("a") ? o.get("a").getAsDouble() : 1.0E7;
        hauteur = o.has("hauteur") ? o.get("hauteur").getAsDouble() : 1.1;
        voulus = o.has("tirs") ? o.get("tirs").getAsInt() : 15;
        image = o.has("image") ? o.get("image").getAsString().replaceAll("[^a-zA-Z0-9_-]", "_") : null;
        List<Double> l = new ArrayList<>();
        if (o.has("decalages")) for (JsonElement el : o.getAsJsonArray("decalages")) l.add(el.getAsDouble());
        if (l.isEmpty()) l.add(0.0);
        decalages = l.stream().mapToDouble(Double::doubleValue).toArray();
        clics = o.has("clics");
        tir = reglage(mc, TIR);
        visee = reglage(mc, VISEE);
    }

    static boolean actif() {
        return enCours != null;
    }

    static void lancer(Minecraft mc, JsonObject o, Consumer<String> journal) {
        if (!branche) {
            branche = true;
            MinecraftForge.EVENT_BUS.addListener(TirCible::tire);
            MinecraftForge.EVENT_BUS.addListener(TirCible::touche);
            // avant l'envoi de la rotation au serveur (LocalPlayer.tick), et à chaque image avant le rendu
            MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, TirCible::debutTick);
            MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, TirCible::image);
        }
        enCours = new TirCible(mc, o, journal);
        // sans gestionnaire de fenêtres, la fenêtre du jeu n'a pas le « focus » : TaCZ ne tirerait pas
        mc.setWindowActive(true);
        mc.mouseHandler.grabMouse();
    }

    private static KeyMapping reglage(Minecraft mc, String n) {
        for (KeyMapping k : mc.options.keyMappings) if (k.getName().equals(n)) return k;
        throw new IllegalStateException("touche absente : " + n);
    }

    private static void tire(GunFireEvent e) {
        TirCible t = enCours;
        if (t != null && e.getLogicalSide() == LogicalSide.CLIENT && e.getShooter() == Minecraft.getInstance().player) t.tirs++;
    }

    private static void touche(EntityHurtByGunEvent.Post e) {
        TirCible t = enCours;
        if (t == null || e.getLogicalSide() != LogicalSide.CLIENT || !(e.getHurtEntity() instanceof AbstractClientPlayer p)) return;
        if (!p.getGameProfile().getName().equals(t.cible)) return;
        t.touches++;
        if (e.isHeadShot()) t.tetes++;
    }

    private static void debutTick(TickEvent.ClientTickEvent e) {
        TirCible t = enCours;
        if (t == null || e.phase != TickEvent.Phase.START) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) return;
        try {
            t.tick(mc);
        } catch (RuntimeException ex) {
            t.journal.accept("tirs " + t.nom + " en erreur : " + ex);
            t.finir();
        }
    }

    private static void image(TickEvent.RenderTickEvent e) {
        TirCible t = enCours;
        Minecraft mc = Minecraft.getInstance();
        if (t != null && e.phase == TickEvent.Phase.START && mc.player != null && mc.level != null) t.viser(mc, e.renderTickTime);
    }

    private AbstractClientPlayer trouver(Minecraft mc) {
        for (AbstractClientPlayer p : mc.level.players()) if (p.getGameProfile().getName().equals(cible)) return p;
        return null;
    }

    private void tick(Minecraft mc) {
        ticks++;
        AbstractClientPlayer c = trouver(mc);
        if (c == null) {
            if (ticks > 200) {
                journal.accept("tirs " + nom + " : cible " + cible + " jamais vue");
                finir();
            }
            return;
        }
        Vec3 v = new Vec3(c.getX() - c.xo, c.getY() - c.yo, c.getZ() - c.zo);
        // demi-tour : la vitesse lissée repart du nouveau sens
        vitesse = v.x * vitesse.x < 0 ? v : vitesse.scale(0.7).add(v.scale(0.3));
        // l'image que le joueur vient de voir : fin du tick d'avant (partiel 1). mc.getFrameTime() est déjà celui de l'image
        // SUIVANTE : avec les places du tick d'avant, la visée partait jusqu'à un tick en retard (0,17 à 0,25 bloc sur un coureur)
        viser(mc, 1.0F);
        visee.setDown(true);
        boolean droit = c.getX() > de + 3 && c.getX() < a - 3;
        if (phase < 0) {
            // arme sortie, visée finie
            lireArme(mc);
            if (--attente > 0 && ticks < 200) return;
            suivante();
            return;
        }
        ticksPhase++;
        if (tirs < voulus && ticksPhase < 400) {
            if (!clics) tir.setDown(droit);
            else if (ticksPhase % 7 == 0 && droit) Script.entree(mc, tir.getKey(), 1);
            else if (ticksPhase % 7 == 2) Script.entree(mc, tir.getKey(), 0);
            if (image != null && !captureFaite && tirs >= 3) {
                captureFaite = true;
                Screenshot.grab(mc.gameDirectory, image + ".png", mc.getMainRenderTarget(), m -> { });
            }
            attente = 12 + latence(mc) / 50;   // dernière balle en vol, puis le retour du serveur
            return;
        }
        tir.setDown(false);
        if (--attente > 0) return;
        noter(mc);
        suivante();
    }

    private void suivante() {
        phase++;
        tirs = touches = tetes = ticksPhase = 0;
        if (phase >= decalages.length) {
            journal.accept(String.format(Locale.ROOT, "tirs %s : TOTAL %d/%d ; %s", nom, totalTouches, totalTirs, resume));
            finir();
        }
    }

    private void noter(Minecraft mc) {
        totalTirs += tirs;
        totalTouches += touches;
        resume.append(String.format(Locale.ROOT, "%+.2f=%d%% ", decalages[phase], tirs == 0 ? 0 : Math.round(100f * touches / tirs)));
        journal.accept(String.format(Locale.ROOT, "tirs %s : decalage %+.2f : %d/%d (%d tetes) ; vitesse affichee %.3f, ping %d ms, %s", nom,
            decalages[phase], touches, tirs, tetes, vitesse.horizontalDistance(), latence(mc), mc.fpsString.split(" ")[0] + " ips"));
    }

    private static int latence(Minecraft mc) {
        PlayerInfo i = mc.player.connection.getPlayerInfo(mc.player.getUUID());
        return i == null ? 0 : i.getLatency();
    }

    private void finir() {
        tir.setDown(false);
        visee.setDown(false);
        enCours = null;
    }

    private void lireArme(Minecraft mc) {
        ItemStack st = mc.player.getMainHandItem();
        IGun g = IGun.getIGunOrNull(st);
        if (g == null) return;
        TimelessAPI.getCommonGunIndex(g.getGunId(st)).ifPresent(i -> {
            BulletData b = i.getBulletData();
            blocsParTick = b.getSpeed() / 20.0 * AmmoConfig.GLOBAL_BULLET_SPEED_MODIFIER.get();
            gravite = b.getGravity();
            frottement = b.getFriction();
        });
        IClientPlayerGunOperator op = IClientPlayerGunOperator.fromLocalPlayer(mc.player);
        if (ticks % 40 == 1) {
            journal.accept(String.format(Locale.ROOT, "tirs %s : arme %s, %.1f blocs/tick, viseur %.2f", nom, g.getGunId(st), blocsParTick,
                op.getClientAimingProgress(1f)));
        }
    }

    /** Vise la cible là où elle est affichée à cette image, plus le vol de la balle et le décalage demandé. */
    private void viser(Minecraft mc, float partiel) {
        AbstractClientPlayer c = trouver(mc);
        if (c == null) return;
        Vec3 p = new Vec3(Mth.lerp(partiel, c.xo, c.getX()), Mth.lerp(partiel, c.yo, c.getY()), Mth.lerp(partiel, c.zo, c.getZ()));
        Vec3 oeil = mc.player.getEyePosition(partiel);
        double loin = p.distanceTo(oeil), vol = 0, chute = 0, vy = 0, x = 0, vx = blocsParTick;
        // vol de la balle comme TaCZ : un pas par tick, frottement puis gravité
        while (x < loin && vol < 60) {
            double k = Math.min(1, (loin - x) / vx);
            x += vx * k;
            chute += vy * k;
            vol += k;
            vx *= 1 - frottement;
            vy = vy * (1 - frottement) - gravite;
        }
        double h = vitesse.horizontalDistance();
        Vec3 sens = h > 0.02 ? new Vec3(vitesse.x / h, 0, vitesse.z / h) : new Vec3(1, 0, 0);
        double d = phase >= 0 && phase < decalages.length ? decalages[phase] : 0;
        Vec3 but = p.add(0, hauteur - chute, 0).add(sens.scale(h * vol + d));
        double dx = but.x - oeil.x, dy = but.y - oeil.y, dz = but.z - oeil.z;
        float lacet = (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90f, tangage = (float) -(Mth.atan2(dy, Math.sqrt(dx * dx + dz * dz)) * Mth.RAD_TO_DEG);
        // par le chemin le plus court, comme la souris (jamais un tour complet d'un coup)
        mc.player.setYRot(mc.player.getYRot() + Mth.wrapDegrees(lacet - mc.player.getYRot()));
        mc.player.setXRot(tangage);
    }
}
