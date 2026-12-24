package fr.heraliz.capture.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.registries.ForgeRegistries;
import org.ywzj.vehicle.entity.vehicle.WheeledVehicle;

import java.lang.reflect.Method;
import java.util.LinkedHashSet;
import java.util.Locale;
import java.util.Set;
import java.util.function.Consumer;

/**
 * Étape « conduire » (24/12, nouvelle île) : le joueur, déjà au volant, suit une ligne avec les vraies touches du véhicule, pendant tant
 * de secondes. Tout est mesuré dans SON jeu : ce qu'un joueur voit.
 * <pre>{@code {"conduire": "N1_plaine", "titre": "N1 en plaine", "points": [[x, y, z, gauche, droite], ...], "secondes": 50, "vitesse": 58,
 *  "photos": [[12, 0, 14], [30, 80, 8]]}}</pre>
 * {@code points} : la ligne, avec la place libre de chaque côté (blocs) et, dans un passage étroit, une vitesse à ne pas dépasser (km/h) ; {@code vitesse} : à ne pas dépasser (km/h) ; {@code photos} :
 * seconde, regard tourné de tant de degrés par rapport à la route, tangage ; image {@code conduite_<nom>_<seconde>.png}. En plus :
 * {@code "photos_ligne"} (pareil, mais en blocs parcourus sur la ligne), {@code "arriere": 4} (à l'arrivée, recule tant de secondes),
 * {@code "dedans": true} (vue du conducteur au lieu de la vue de derrière).
 * <p>Journal : une ligne « conduite <nom> <s> s » par seconde, puis « conduite <nom> BILAN {...} » (tableau de
 * {@code outils/jeu_essai.py}). RATÉ si la voiture reste bloquée plus de 3 secondes ou sort de la route. La hauteur des roues est
 * comptée depuis ce que l'on voit sous elles : la chaussée dessinée ({@code RoutesRendu.surface}) ou, sans elle, le dessus des blocs.
 */
final class Conduire {
    private static final int DEPART = 120;   // le moteur met cinq secondes à donner toute sa force
    private static Conduire enCours;
    private static boolean branche;
    private static Method surface;

    private final Consumer<String> journal;
    private final String nom, titre;
    private final double[][] points;
    private final Pilote pilote;
    private final double voulue;
    private final int duree;
    private final double[][] photos;
    private final KeyMapping avant, frein, gauche, droite;
    private final int[] trace = {-1, 0};
    private final BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();

    private int t, arrete, arretMax, dehors, dehorsMax, sorties, fin = -1, mesures, images, imagesParSeconde = 20;
    private double x0, y0, z0, v, vy, tangage0, roulis0;
    /** Chemin fait aux dix derniers ticks : la vitesse sur une demi-seconde (d'un tick à l'autre, elle suit les images du jeu, pas la voiture). */
    private final double[] hier = new double[10];
    private double vitesse;
    private double vMax, vSomme, ecartSomme, ecartMax, roueSomme, roueMin = 9, roueMax = -9, sautMax, sautSomme, basculeMax, chemin;
    private double sSaut, sMin = 9, sMax = -9;
    private int surRoute;
    private String rate;
    private final int arriere;
    private final boolean dedans;
    private final double[][] photosLigne;
    private int recule;
    private double recul, essence, reste;
    // à chaque image : la voiture et la caméra tremblent-elles ?
    private double ix, iy, iz, camera, tremble, trembleMax, cameraMax;
    private int vues, reculs;

    private Conduire(Minecraft mc, JsonObject o, Consumer<String> journal) {
        this.journal = journal;
        nom = o.get("conduire").getAsString().replaceAll("[^a-zA-Z0-9_-]", "_");
        titre = o.has("titre") ? o.get("titre").getAsString() : nom;
        JsonArray a = o.getAsJsonArray("points");
        points = new double[a.size()][6];
        for (int i = 0; i < points.length; i++) {
            JsonArray p = a.get(i).getAsJsonArray();
            for (int j = 0; j < 6; j++) points[i][j] = j < p.size() ? p.get(j).getAsDouble() : j == 5 ? 0 : 3.5;
        }
        pilote = new Pilote(points);
        duree = (o.has("secondes") ? o.get("secondes").getAsInt() : 50) * 20;
        voulue = (o.has("vitesse") ? o.get("vitesse").getAsDouble() : 58) / 72.0;
        JsonArray ph = o.has("photos") ? o.getAsJsonArray("photos") : new JsonArray();
        photos = new double[ph.size()][];
        int k = 0;
        for (JsonElement el : ph) {
            JsonArray p = el.getAsJsonArray();
            photos[k++] = new double[]{p.get(0).getAsDouble(), p.size() > 1 ? p.get(1).getAsDouble() : 0, p.size() > 2 ? p.get(2).getAsDouble() : 14};
        }
        JsonArray pl = o.has("photos_ligne") ? o.getAsJsonArray("photos_ligne") : new JsonArray();
        photosLigne = new double[pl.size()][];
        k = 0;
        for (JsonElement el : pl) {
            JsonArray p = el.getAsJsonArray();
            photosLigne[k++] = new double[]{p.get(0).getAsDouble(), p.get(1).getAsDouble(), p.get(2).getAsDouble(), 0};
        }
        arriere = o.has("arriere") ? o.get("arriere").getAsInt() * 20 : 0;
        dedans = o.has("dedans") && o.get("dedans").getAsBoolean();
        avant = reglage(mc, "forward");
        frein = reglage(mc, "backward");
        gauche = reglage(mc, "left");
        droite = reglage(mc, "right");
    }

    private static KeyMapping reglage(Minecraft mc, String n) {
        for (KeyMapping k : mc.options.keyMappings) if (k.getName().equals("key.ywzj_vehicle." + n + ".desc")) return k;
        throw new IllegalStateException("touche du véhicule absente : " + n);
    }

    static boolean actif() {
        return enCours != null;
    }

    static void lancer(Minecraft mc, JsonObject o, Consumer<String> journal) {
        if (!branche) {
            branche = true;
            MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, Conduire::debutTick);   // avant que le mod ne lise ses touches
            MinecraftForge.EVENT_BUS.addListener(Conduire::imagePeinte);
            try {
                surface = Class.forName("fr.heralisz.utils.routes.RoutesRendu").getMethod("surface", double.class, double.class, double.class, int[].class);
            } catch (ReflectiveOperationException ex) {
                journal.accept("conduite : hauteur de la chaussée dessinée inconnue (" + ex + "), roues comparées aux blocs");
            }
        }
        enCours = new Conduire(mc, o, journal);
        mc.setWindowActive(true);
        if (enCours.dedans) changerVue(mc);
    }

    /** Vrai appui sur la touche « changer de vue » du véhicule. */
    private static void changerVue(Minecraft mc) {
        int touche = reglage(mc, "switch_view").getKey().getValue();
        for (int action = 1; action >= 0; action--) mc.keyboardHandler.keyPress(mc.getWindow().getWindow(), touche, 0, action, 0);
    }

    private static void imagePeinte(TickEvent.RenderTickEvent e) {
        Conduire c = enCours;
        if (c == null || e.phase != TickEvent.Phase.END) return;
        c.images++;
        Minecraft mc = Minecraft.getInstance();
        if (mc.player != null && mc.player.getVehicle() instanceof WheeledVehicle v && c.t > DEPART) c.trembler(mc, v);
    }

    /**
     * Une image : la voiture telle qu'elle vient d'être dessinée. Dans une pente régulière elle ne fait qu'avancer le long de la route ;
     * ce qui s'en écarte en hauteur est du tremblement, et une image où elle recule en roulant se voit comme un à-coup. Pour la caméra,
     * la distance à la voiture d'une image à l'autre.
     */
    private void trembler(Minecraft mc, WheeledVehicle voiture) {
        float f = mc.getFrameTime();
        double x = Mth.lerp(f, voiture.xo, voiture.getX()), y = Mth.lerp(f, voiture.yo, voiture.getY()), z = Mth.lerp(f, voiture.zo, voiture.getZ());
        Vec3 cam = mc.gameRenderer.getMainCamera().getPosition();
        double loin = cam.distanceTo(new Vec3(x, y, z));
        if (vues++ > 0 && v > 0.1 && recule == 0) {
            double lacet = Math.toRadians(voiture.getYRot()), avance = (z - iz) * Math.cos(lacet) - (x - ix) * Math.sin(lacet);
            double ecart = Math.abs(y - iy + avance * Math.tan(Math.toRadians(voiture.getXRot())));
            if (avance < -0.01) reculs++;
            tremble += ecart * ecart;
            trembleMax = Math.max(trembleMax, ecart);
            cameraMax = Math.max(cameraMax, Math.abs(loin - camera));
        }
        ix = x;
        iy = y;
        iz = z;
        camera = loin;
    }

    private static void debutTick(TickEvent.ClientTickEvent e) {
        Conduire c = enCours;
        if (c == null || e.phase != TickEvent.Phase.START) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) return;
        try {
            c.tick(mc);
        } catch (RuntimeException | LinkageError ex) {
            c.rate = "erreur : " + ex;
            c.finir();
        }
    }

    private void tick(Minecraft mc) {
        Entity e = mc.player.getVehicle();
        if (!(e instanceof WheeledVehicle voiture) || !e.isAlive()) {
            rate = t == 0 ? "le joueur n'est pas au volant" : "le joueur n'est plus à bord après " + t / 20 + " s";
            finir();
            return;
        }
        if (t == 0) {
            essence = ABord.essence(voiture);
            if (essence <= 0 || voiture.getDriver() != mc.player) {
                rate = essence <= 0 ? "réservoir vide (étape « plein » à jouer avant de monter)" : "le joueur est à bord mais pas au volant";
                finir();
                return;
            }
        }
        double x = e.getX(), y = e.getY(), z = e.getZ();
        if (t++ == 0) {
            x0 = x;
            y0 = y;
            z0 = z;
        }
        reste = ABord.essence(voiture);
        double pas = Math.hypot(x - x0, z - z0), monte = y - y0;
        v += (pas - v) * 0.5;
        chemin += pas;
        vitesse = t > 10 ? (chemin - hier[t % 10]) / 10 : v;
        hier[t % 10] = chemin;
        // peu d'images par seconde : la voiture est vue avec plus de retard, on roule moins vite
        double retard = 3.0 + 10.0 / Math.max(4, imagesParSeconde), limite = imagesParSeconde >= 12 ? voulue : Math.min(voulue, imagesParSeconde >= 8 ? 0.55 : 0.4);
        pilote.conduire(x, z, e.getYRot(), v, voiture.getTurnAngle(), voiture.maxTurn, Math.max(0.25, voiture.turnStep), voiture.maxSpeedForward,
                voiture.getMainCubeOBB().depth, limite, retard);
        boolean arrive = fin >= 0;
        appuyer(avant, !arrive && pilote.avant);
        if (arrive && arriere > 0 && v < 0.03 && recule == 0) recule = t;   // arrêtée : marche arrière, volant droit
        boolean enArriere = recule > 0 && t - recule < arriere;
        if (enArriere) recul -= (z - z0) * Math.cos(Math.toRadians(e.getYRot())) - (x - x0) * Math.sin(Math.toRadians(e.getYRot()));
        appuyer(frein, enArriere || (arrive ? recule == 0 && v > 0.05 : pilote.frein));
        appuyer(gauche, !arrive && pilote.gauche);
        appuyer(droite, !arrive && pilote.droite);
        regarder(mc, e);
        mesurer(mc.level, voiture, x, y, z, monte, pas);
        x0 = x;
        y0 = y;
        z0 = z;
        vy = monte;
        if (t % 20 == 0) {
            imagesParSeconde = images;
            images = 0;
            seconde(e, x, y, z);
        }
        for (double[] p : photos) if (t == (int) (p[0] * 20)) Screenshot.grab(mc.gameDirectory, "conduite_" + nom + "_" + (int) p[0] + ".png", mc.getMainRenderTarget(), m -> { });
        for (double[] p : photosLigne) {
            if (p[3] == 0 && pilote.avance >= p[0]) {
                p[3] = 1;
                Screenshot.grab(mc.gameDirectory, "conduite_" + nom + "_a" + (int) p[0] + ".png", mc.getMainRenderTarget(), m -> { });
            }
        }
        if (arrive) {
            if (recule > 0 ? t - recule >= arriere + 60 || t - recule >= arriere && v < 0.02 : arriere == 0 && v < 0.02 || t - fin > 160) finir();
            return;
        }
        if (arrete > 60 || dehors > 12) {
            rate = arrete > 60 ? "bloquée plus de 3 s en " + place(x, y, z) + autour(mc.level, e) : "sortie de la route en " + place(x, y, z) + autour(mc.level, e);
            Screenshot.grab(mc.gameDirectory, "conduite_" + nom + "_rate.png", mc.getMainRenderTarget(), m -> { });
            finir();
        } else if (t >= duree || pilote.avance > pilote.longueur() - 14) {
            fin = t;
        }
    }

    private static void appuyer(KeyMapping k, boolean bas) {
        if (k.isDown() != bas) k.setDown(bas);
    }

    /** Le joueur regarde la route ; un peu avant une photo, il tourne la tête comme demandé. */
    private void regarder(Minecraft mc, Entity e) {
        double lacet = 0, tangage = 14;
        for (double[] p : photos) {
            if (t > p[0] * 20 - 14 && t <= p[0] * 20 + 1) {
                lacet = p[1];
                tangage = p[2];
            }
        }
        float vers = (float) Mth.wrapDegrees(e.getYRot() + lacet);
        for (double[] p : photosLigne) {
            if (p[3] == 0 && pilote.avance > p[0] - 6) {
                lacet = p[1];
                tangage = p[2];
            }
        }
        mc.player.setYRot(mc.player.getYRot() + Mth.wrapDegrees(vers - mc.player.getYRot()) * 0.6f);
        mc.player.setXRot((float) tangage);
    }

    private static double[][] roues(WheeledVehicle v) {
        return switch (v.getVehicleId().getPath()) {
            case "atv_mrzr4" -> new double[][]{{0.86, 1.89}, {-0.86, 1.89}, {0.86, -1.85}, {-0.86, -1.85}};
            case "dump_truck" -> new double[][]{{1.02, 3.19}, {-1.02, 3.19}, {1.02, -2.5}, {-1.02, -2.5}};
            case "motorcycle" -> new double[][]{{0, 0.86}, {0, -0.73}};
            default -> new double[][]{{0.94, 1.44}, {-0.94, 1.44}, {0.94, -1.56}, {-0.94, -1.56}};
        };
    }

    private void mesurer(ClientLevel l, WheeledVehicle voiture, double x, double y, double z, double monte, double pas) {
        double[] p = points[pilote.etape()];
        double bord = pilote.ecart < 0 ? -pilote.ecart - p[3] : pilote.ecart - p[4];
        dehors = bord > 0.5 ? dehors + 1 : 0;
        if (dehors == 1) sorties++;
        dehorsMax = Math.max(dehorsMax, dehors);
        if (t <= DEPART / 2) return;
        arrete = v * 72 < 1.5 && t > DEPART && fin < 0 ? arrete + 1 : 0;
        arretMax = Math.max(arretMax, arrete);
        double somme = 0, mn = 9, mx = -9;
        int n = 0;
        boolean route = false;
        for (double[] r : roues(voiture)) {
            Vec3 w = voiture.relativeRotPos(new Vec3(x + r[0], y, z + r[1]), false);
            double g = dessine(w.x, w.y, w.z);
            if (g == g) route = true;
            else g = sol(l, w.x, w.y + 1.6, w.z);
            if (g != g) continue;
            double h = w.y - g;
            somme += h;
            mn = Math.min(mn, h);
            mx = Math.max(mx, h);
            n++;
        }
        double saut = Math.abs(monte - vy), bascule = Math.max(Math.abs(voiture.getXRot() - tangage0), Math.abs(voiture.getZRot() - roulis0));
        tangage0 = voiture.getXRot();
        roulis0 = voiture.getZRot();
        if (n == 0) return;
        if (route) surRoute++;
        mesures++;
        roueSomme += somme / n;
        roueMin = Math.min(roueMin, mn);
        roueMax = Math.max(roueMax, mx);
        sMin = Math.min(sMin, mn);
        sMax = Math.max(sMax, mx);
        sautMax = Math.max(sautMax, saut);
        sSaut = Math.max(sSaut, saut);
        sautSomme += saut * saut;
        if (mesures > 1) basculeMax = Math.max(basculeMax, bascule);
        vMax = Math.max(vMax, vitesse);
        vSomme += pas;
        ecartSomme += Math.abs(pilote.ecart);
        ecartMax = Math.max(ecartMax, Math.abs(pilote.ecart));
    }

    /** Hauteur de la chaussée lisse dessinée sous ce point, NaN s'il n'y en a pas. */
    private double dessine(double x, double y, double z) {
        if (surface == null) return Double.NaN;
        try {
            return (double) surface.invoke(null, x, y, z, trace);
        } catch (ReflectiveOperationException ex) {
            surface = null;
            return Double.NaN;
        }
    }

    /** Dessus des blocs dans cette colonne, de haut en bas depuis y ; NaN au-dessus du vide. */
    private double sol(ClientLevel l, double x, double y, double z) {
        int bx = Mth.floor(x), bz = Mth.floor(z);
        for (int k = Mth.floor(y); k > y - 6; k--) {
            BlockState s = l.getBlockState(pos.set(bx, k, bz));
            if (s.isAir()) continue;
            VoxelShape f = s.getCollisionShape(l, pos);
            if (f.isEmpty()) continue;
            double h = f.max(Direction.Axis.Y, z - bz, x - bx);
            if (h != Double.NEGATIVE_INFINITY) return k + h;
        }
        return Double.NaN;
    }

    private static String place(double x, double y, double z) {
        return String.format(Locale.ROOT, "(%.1f, %.2f, %.1f)", x, y, z);
    }

    private void seconde(Entity e, double x, double y, double z) {
        double[] p = points[pilote.etape()];
        journal.accept(String.format(Locale.ROOT, "conduite %s %d s : %s %.1f km/h ; ligne %.0f sur %.0f, écart %+.1f (place : %.1f à gauche, %.1f à droite) ; roues %+.2f à %+.2f ; tangage %+.1f roulis %+.1f ; saut %.2f ; %d images/s",
                nom, t / 20, place(x, y, z), vitesse * 72, pilote.avance, pilote.longueur(), pilote.ecart, p[3], p[4], sMin > 8 ? 0 : sMin, sMax < -8 ? 0 : sMax, e.getXRot(),
                ((WheeledVehicle) e).getZRot(), sSaut, imagesParSeconde));
        sMin = 9;
        sMax = -9;
        sSaut = 0;
    }

    /**
     * Pour comprendre un arrêt : les blocs de devant qui dépassent la pente de la voiture de plus d'une demi-roue. Ce n'est que ce que voit le
     * jeu du joueur, pas ce qui a arrêté le moteur.
     */
    private static String autour(ClientLevel l, Entity e) {
        Set<String> vus = new LinkedHashSet<>();
        double c = Math.cos(Math.toRadians(e.getYRot())), s = Math.sin(Math.toRadians(e.getYRot()));
        double pente = -Math.tan(Math.toRadians(e.getXRot()));
        for (double a = 1; a < 6 && vus.size() < 8; a += 0.5) for (double g = -1.2; g <= 1.2; g += 0.6) for (int h = 0; h < 3; h++) {
            double roues = e.getY() + pente * a;
            BlockPos p = BlockPos.containing(e.getX() - s * a + c * g, roues + h, e.getZ() + c * a + s * g);
            BlockState q = l.getBlockState(p);
            VoxelShape f = q.isAir() ? null : q.getCollisionShape(l, p);
            if (f != null && !f.isEmpty() && p.getY() + f.max(Direction.Axis.Y) > roues + 0.55 && p.getY() + f.min(Direction.Axis.Y) < roues + 2) vus.add(ForgeRegistries.BLOCKS.getKey(q.getBlock()) + " en " + p.toShortString());
        }
        return vus.isEmpty() ? " ; aucun bloc plus haut que les roues devant elle" : " ; blocs plus hauts que les roues devant elle : " + String.join(", ", vus);
    }

    private void finir() {
        for (KeyMapping k : new KeyMapping[]{avant, frein, gauche, droite}) k.setDown(false);
        if (dedans) changerVue(Minecraft.getInstance());
        int n = Math.max(1, mesures);
        JsonObject b = new JsonObject();
        b.addProperty("nom", nom);
        b.addProperty("titre", titre);
        b.addProperty("resultat", rate == null ? "RÉUSSI" : "RATÉ : " + rate);
        nombre(b, "secondes", t / 20.0);
        nombre(b, "blocs", chemin);
        nombre(b, "ligne", 100 * pilote.avance / pilote.longueur());
        nombre(b, "moyenne", vSomme / n * 72);
        nombre(b, "max", vMax * 72);
        nombre(b, "arret", arretMax / 20.0);
        nombre(b, "ecart", ecartSomme / n);
        nombre(b, "ecart_max", ecartMax);
        b.addProperty("sorties", sorties);
        nombre(b, "roues", roueSomme / n);
        nombre(b, "roues_min", mesures == 0 ? 0 : roueMin);
        nombre(b, "roues_max", mesures == 0 ? 0 : roueMax);
        nombre(b, "chaussee", 100.0 * surRoute / n);
        nombre(b, "saut", Math.sqrt(sautSomme / n));
        nombre(b, "saut_max", sautMax);
        nombre(b, "bascule", basculeMax);
        nombre(b, "tremblement", Math.sqrt(tremble / Math.max(1, vues)));
        nombre(b, "tremblement_max", trembleMax);
        b.addProperty("images_en_arriere", reculs);
        nombre(b, "camera", cameraMax);
        nombre(b, "images", vues / Math.max(1.0, (t - DEPART) / 20.0));
        nombre(b, "essence", essence);
        nombre(b, "essence_fin", reste);
        if (arriere > 0) nombre(b, "recul", recul);
        journal.accept("conduite " + nom + " BILAN " + b);
        enCours = null;
    }

    private static void nombre(JsonObject b, String cle, double x) {
        b.addProperty(cle, Math.round(x * 1000) / 1000.0);
    }
}
