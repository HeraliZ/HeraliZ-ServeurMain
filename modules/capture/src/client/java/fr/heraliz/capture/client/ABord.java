package fr.heraliz.capture.client;

import com.google.gson.JsonObject;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraftforge.registries.ForgeRegistries;
import org.joml.Vector3f;
import org.ywzj.vehicle.entity.vehicle.AbstractVehicle;
import org.ywzj.vehicle.util.VectorUtil;
import org.ywzj.vehicle.vehicle.structure.OBB;

import java.util.Locale;
import java.util.Map;
import java.util.function.BiConsumer;
import java.util.function.Consumer;

/**
 * Étapes « plein », « monter » et « descendre » (24/12) : un joueur et son véhicule (Limitless Vehicle), avec ses vrais gestes, et un
 * verdict à chaque fois : une ligne « monter fourgon : RÉUSSI : ... » ou « ... : RATÉ : ... » dans le journal, dont
 * {@code outils/jeu_essai.py} fait un tableau ; une seule étape ratée et la partie est comptée en échec.
 * <pre>{@code
 * {"plein": 100}                             tant de pour cent dans le réservoir : jerricans en main, un clic droit chacun (12,5 % au plus)
 * {"monter": "fourgon", "cote": "gauche"}    clic droit de la souris, le viseur sur la carrosserie ; "passager": true, puis touche « changer de place »
 * {"monter": "moto", "avec": "key.tacz.interact.desc"}   par cette touche au lieu du clic droit ; "refus": true : réussi s'il reste à pied
 * {"descendre": true}                        touche S'accroupir
 * }</pre>
 * Véhicule : le plus proche (24 blocs), de ce nom s'il est donné (fourgon, buggy, moto, camion ; {@code "vehicule"} pour « plein »).
 * {@code cote} (gauche, droite, avant, arriere) : le joueur est d'abord posé de ce côté, à {@code distance} (1,2) bloc de la
 * carrosserie, tourné vers elle ; sans lui, il clique d'où il est.
 * <p>À savoir : fourgon et camion ont des portières, le premier clic droit ouvre la plus proche et le deuxième fait monter. Un véhicule
 * neuf naît le réservoir vide, et rien ne vide un réservoir : pour 0 ou 3 %, en poser un neuf. Jamais « data merge entity » sur un
 * véhicule : le moteur ajoute alors ses places et ses pièces une deuxième fois.
 */
final class ABord {
    private static final Map<String, String> NOMS = Map.of("fourgon", "hiace", "buggy", "atv_mrzr4", "moto", "motorcycle", "camion", "dump_truck");
    /** Jerrican plein : 125 millièmes de réservoir. */
    private static final int JERRICAN = 125;
    private static ABord enCours;
    private static int numero;

    private final Consumer<String> journal;
    private final BiConsumer<KeyMapping, Integer> touche;
    private final String etape, nom, cote;
    private final double distance, plein;
    private final boolean passager, refus;
    /** Touche ou bouton qui fait monter ; vide : « Utiliser » (clic droit). */
    private final String avec;

    private AbstractVehicle voiture;
    private int phase, t, attente, clics, bidons, reste, place = -1;
    private Vec3 pieds;
    private String vise = "";
    private double depart;

    private ABord(JsonObject o, Consumer<String> journal, BiConsumer<KeyMapping, Integer> touche) {
        this.journal = journal;
        this.touche = touche;
        etape = o.has("monter") ? "monter" : o.has("descendre") ? "descendre" : "plein";
        String n = etape.equals("monter") ? o.get("monter").getAsString() : o.has("vehicule") ? o.get("vehicule").getAsString() : "";
        nom = NOMS.containsKey(n) || NOMS.containsValue(n) ? n : "";
        cote = o.has("cote") ? o.get("cote").getAsString() : "";
        distance = o.has("distance") ? o.get("distance").getAsDouble() : 1.2;
        passager = o.has("passager") && o.get("passager").getAsBoolean();
        refus = o.has("refus") && o.get("refus").getAsBoolean();
        avec = o.has("avec") ? o.get("avec").getAsString() : "";
        plein = etape.equals("plein") ? Mth.clamp(o.get("plein").getAsDouble(), 0, 100) : 0;
    }

    static boolean actif() {
        return enCours != null;
    }

    /** {@code touche} : vraie touche ou vrai bouton de souris, enfoncé (1) ou relâché (0). */
    static void lancer(JsonObject o, Consumer<String> journal, BiConsumer<KeyMapping, Integer> touche) {
        enCours = new ABord(o, journal, touche);
        numero++;
        Minecraft.getInstance().setWindowActive(true);
    }

    static void tick(Minecraft mc) {
        ABord a = enCours;
        try {
            if (a.attente > 0) a.attente--;
            else if (a.etape.equals("descendre")) a.descendre(mc);
            else if (a.phase == 0) a.trouver(mc);
            else if (a.etape.equals("monter") && mc.player.getVehicle() == a.voiture) a.assis(mc);
            else a.cliquer(mc);
        } catch (RuntimeException | LinkageError ex) {
            a.fin(mc, false, "erreur : " + ex);
        }
    }

    // ------------------------------------------------------------------ le véhicule

    private static String court(AbstractVehicle v) {
        String id = v.getVehicleId().getPath();
        for (Map.Entry<String, String> e : NOMS.entrySet()) if (e.getValue().equals(id)) return e.getKey();
        return id;
    }

    /** Pour cent d'essence que connaît le joueur (ce que montre son tableau de bord). */
    static double essence(AbstractVehicle v) {
        return v.energyInfo == null || v.energyInfo.energyCapacity <= 0 ? 0 : 100.0 * v.getEnergy() / v.energyInfo.energyCapacity;
    }

    private void trouver(Minecraft mc) {
        if (mc.player.isSpectator() || mc.player.getVehicle() != null) {
            fin(mc, false, mc.player.isSpectator() ? "joueur spectateur : il ne peut pas cliquer" : "le joueur est déjà à bord");
            return;
        }
        double d = 24 * 24;
        for (Entity e : mc.level.entitiesForRendering()) {
            if (!(e instanceof AbstractVehicle v) || !e.isAlive() || v.isDestroyed()) continue;
            if (!nom.isEmpty() && !court(v).equals(nom) && !v.getVehicleId().getPath().equals(nom)) continue;
            double dd = e.distanceToSqr(mc.player);
            if (dd < d) {
                d = dd;
                voiture = v;
            }
        }
        if (voiture == null) {   // tout juste posé : le serveur ne l'a peut-être pas encore envoyé
            if (++t > 60) fin(mc, false, "aucun " + (nom.isEmpty() ? "véhicule" : nom) + " à moins de 24 blocs");
            return;
        }
        t = 0;
        phase = 1;
        depart = essence(voiture);
        if (etape.equals("plein") && !bidon(mc)) return;
        if (cote.isEmpty()) {
            attente = 2;
            return;
        }
        pieds = placer(mc);
        if (pieds == null) {
            fin(mc, false, "pas de place libre du côté " + cote);
            return;
        }
        float[] r = regard(pieds.add(0, mc.player.getEyeHeight(), 0), milieu());
        journal.accept(String.format(Locale.ROOT, "console> execute in minecraft:overworld run tp @j %.2f %.2f %.2f %.1f %.1f", pieds.x, pieds.y, pieds.z, r[0], r[1]));
        attente = 10;
    }

    /** Le jerrican suivant en main, réglé pour finir pile à la valeur demandée ; faux : c'est fini. */
    private boolean bidon(Minecraft mc) {
        double e = essence(voiture);
        reste = (int) Math.round((plein - e) * voiture.energyInfo.energyCapacity * 10);   // millièmes de réservoir, comme l'usure du jerrican
        if (reste <= 0) {
            boolean bon = Math.abs(e - plein) < 0.2;
            fin(mc, bon, String.format(Locale.ROOT, "réservoir de %.1f à %.1f %% chez le joueur%s%s", depart, e, bidons == 0 ? "" : ", " + bidons + " jerrican" + (bidons > 1 ? "s" : "") + " ; " + vise,
                    bon ? "" : " ; " + plein + " % demandés : rien ne vide un réservoir, poser un véhicule neuf"));
            return false;
        }
        if (++bidons > 12) {
            fin(mc, false, String.format(Locale.ROOT, "réservoir à %.1f %% au lieu de %.1f %% après 12 jerricans", e, plein));
            return false;
        }
        journal.accept("console> item replace entity @j weapon.mainhand with ywzj_vehicle:fuel_tank{Damage:" + (JERRICAN - Math.min(JERRICAN, reste)) + "}");
        clics = 0;
        return true;
    }

    // ------------------------------------------------------------------ le joueur se place, vise et clique

    private Vec3 milieu() {
        return new Vec3(voiture.getMainCubeOBB().obb().center());
    }

    /** Où se tenir : à côté du milieu de ce flanc (ou de ce bout), les pieds sur le sol, le corps libre. */
    private Vec3 placer(Minecraft mc) {
        OBB b = voiture.getMainCubeOBB().obb();
        double x = b.extents().x, z = b.extents().z, r = distance + mc.player.getBbWidth() / 2;
        for (double d : new double[]{0, 0.25, -0.25, 0.4, -0.4}) {
            Vec3 l = switch (cote) {
                case "droite" -> new Vec3(-x - r, 0, d * 2 * z);
                case "avant" -> new Vec3(d * 2 * x, 0, z + r);
                case "arriere" -> new Vec3(d * 2 * x, 0, -z - r);
                default -> new Vec3(x + r, 0, d * 2 * z);
            };
            Vec3 p = voiture.relativeRotPos(new Vec3(voiture.getX() + l.x, voiture.getY(), voiture.getZ() + l.z), false);
            double y = sol(mc, p.x, milieu().y + 1.2, p.z);
            if (y != y) continue;
            Vec3 q = new Vec3(p.x, y, p.z);
            if (libre(mc, mc.player.getDimensions(Pose.STANDING).makeBoundingBox(q).deflate(0.01))) return q;
        }
        return null;
    }

    /** Aucun bloc dans cette boîte (les véhicules, eux, ne comptent pas). */
    private static boolean libre(Minecraft mc, AABB boite) {
        return !mc.level.getBlockCollisions(mc.player, boite).iterator().hasNext();
    }

    private static double sol(Minecraft mc, double x, double y, double z) {
        int bx = Mth.floor(x), bz = Mth.floor(z);
        for (int k = Mth.floor(y); k > y - 6; k--) {
            BlockPos p = new BlockPos(bx, k, bz);
            VoxelShape f = mc.level.getBlockState(p).getCollisionShape(mc.level, p);
            if (!f.isEmpty() && k + f.max(Direction.Axis.Y) <= y) return k + f.max(Direction.Axis.Y);
        }
        return Double.NaN;
    }

    private static float[] regard(Vec3 oeil, Vec3 but) {
        Vec3 v = but.subtract(oeil);
        return new float[]{(float) Math.toDegrees(Math.atan2(-v.x, v.z)), (float) -Math.toDegrees(Math.atan2(v.y, Math.hypot(v.x, v.z)))};
    }

    /** Vers où tourner la tête pour toucher la carrosserie, au plus près de son milieu ; null si ce joueur est trop loin. */
    private static float[] viser(Player j, AbstractVehicle v) {
        OBB b = v.getMainCubeOBB().obb();
        Vector3f c = b.center(), e = b.extents();
        Vec3 oeil = j.getEyePosition();
        double bras = j.getEntityReach();
        for (double h : new double[]{0.3, 0, 0.6, -0.3, -0.6, 0.9, -0.85}) {
            for (double d : new double[]{0, 0.25, -0.25, 0.5, -0.5, 0.75, -0.75}) {
                Vec3 p = v.relativeRotPos(new Vec3(v.getX(), v.getY(), v.getZ() + d * e.z), false);
                Vec3 but = new Vec3(p.x, c.y + h * e.y, p.z);
                Vec3 touche = VectorUtil.closestHitObbPosition(v, oeil, oeil.add(but.subtract(oeil).normalize().scale(bras)));
                if (touche == null) continue;
                HitResult mur = j.level().clip(new ClipContext(oeil, touche, ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, j));
                if (mur.getType() == HitResult.Type.MISS || mur.getLocation().distanceToSqr(oeil) >= touche.distanceToSqr(oeil)) return regard(oeil, but);
            }
        }
        return null;
    }

    private void cliquer(Minecraft mc) {
        t++;
        boolean faire = etape.equals("plein");
        if (phase == 1) {          // en place ? alors il tourne la tête vers la carrosserie
            if (pieds != null && mc.player.position().distanceToSqr(pieds) > 0.6) {
                if (t > 60) fin(mc, false, String.format(Locale.ROOT, "le joueur n'est pas arrivé à côté du véhicule : il est en %.1f %.1f %.1f", mc.player.getX(), mc.player.getY(), mc.player.getZ()));
                return;
            }
            ItemStack main = mc.player.getMainHandItem();
            if (faire && !(String.valueOf(ForgeRegistries.ITEMS.getKey(main.getItem())).equals("ywzj_vehicle:fuel_tank") && main.getDamageValue() == JERRICAN - Math.min(JERRICAN, reste))) {
                if (t > 60) fin(mc, false, "le jerrican n'est pas arrivé en main : " + main);
                return;
            }
            pieds = null;
            float[] r = viser(mc.player, voiture);
            if (r == null) {
                fin(mc, false, String.format(Locale.ROOT, "trop loin : aucun point de la carrosserie à portée de main (%.1f blocs), milieu du véhicule à %.1f blocs", mc.player.getEntityReach(), mc.player.getEyePosition().distanceTo(milieu())));
                return;
            }
            mc.player.setYRot(r[0]);
            mc.player.setXRot(r[1]);
            phase = 2;
            attente = 3;
        } else if (phase == 2) {   // le viseur du jeu est-il bien dessus ? alors vrai clic de la souris
            HitResult h = mc.hitResult;
            if (!(h instanceof EntityHitResult eh) || eh.getEntity() != voiture) {
                fin(mc, false, "le viseur n'est pas sur le véhicule mais sur " + vise(mc));
                return;
            }
            if (vise.isEmpty()) vise = String.format(Locale.ROOT, "viseur sur la carrosserie%s, à %.1f bloc des yeux (portée %.1f)", cote.isEmpty() ? "" : ", côté " + cote, h.getLocation().distanceTo(mc.player.getEyePosition()), mc.player.getEntityReach());
            touche.accept(bouton(mc), 1);
            clics++;
            phase = 3;
            attente = 1;
        } else if (phase == 3) {
            touche.accept(bouton(mc), 0);
            phase = 4;
            t = 0;
        } else {                   // réponse du serveur : essence en plus, ou à bord (assis) ; sinon la portière s'est ouverte, on reclique
            if (faire && essence(voiture) * voiture.energyInfo.energyCapacity * 10 > plein * voiture.energyInfo.energyCapacity * 10 - reste + 0.5) {
                if (bidon(mc)) {
                    phase = 1;
                    t = 0;
                    attente = 6;
                }
            } else if (t > (faire ? 30 : 14)) {
                if (refus && clics >= 3) fin(mc, true, "reste à pied, comme voulu, après " + clics + " appuis" + avecQuoi(mc) + " ; " + vise);
                else if (faire || clics >= 3) fin(mc, false, (faire ? "le jerrican n'a rien ajouté" : "toujours pas à bord après " + clics + " appuis" + avecQuoi(mc)) + " ; " + vise);
                else phase = 1;
                t = 0;
            }
        }
    }

    private static String vise(Minecraft mc) {
        HitResult h = mc.hitResult;
        if (h instanceof BlockHitResult b && h.getType() == HitResult.Type.BLOCK) return "un bloc (" + ForgeRegistries.BLOCKS.getKey(mc.level.getBlockState(b.getBlockPos()).getBlock()) + " en " + b.getBlockPos().toShortString() + ")";
        if (h instanceof EntityHitResult e) return "autre chose (" + ForgeRegistries.ENTITY_TYPES.getKey(e.getEntity().getType()) + ")";
        return "rien";
    }

    // ------------------------------------------------------------------ à bord

    private static int siege(AbstractVehicle v, Player j) {
        for (AbstractVehicle.Seat s : v.seats) if (s.passengerId == j.getId()) return s.seatIndex;
        return -1;
    }

    private void assis(Minecraft mc) {
        KeyMapping changer = passager ? touche(mc, "key.ywzj_vehicle.change_seat.desc") : null;
        if (phase < 10) {
            touche.accept(bouton(mc), 0);
            phase = 10;
            attente = 6;           // la liste des places arrive juste après
            t = 0;
            return;
        }
        int s = siege(voiture, mc.player);
        if (passager && voiture.seats.size() > 1) {
            if (phase == 10 && s == 0) {
                touche.accept(changer, 1);
                phase = 11;
                return;
            }
            if (phase == 11 && s <= 0 && ++t < 60) return;
            if (phase == 11) {
                touche.accept(changer, 0);
                phase = 12;
                attente = 4;
                return;
            }
        }
        boolean bon = passager ? s > 0 : s == 0 && voiture.getDriver() == mc.player;
        fin(mc, bon && !refus, (refus ? "monté alors qu'il devait rester à pied : " : "") + String.format(Locale.ROOT, "%s, réservoir à %.1f %% ; %s ; %d clic%s", s == 0 ? "au volant" : s > 0 ? "passager, place " + (s + 1) + " sur " + voiture.seats.size() : "à bord mais sans place", essence(voiture), vise,
                clics, (clics > 1 ? "s (portière ouverte par le premier)" : "") + avecQuoi(mc)));
    }

    private KeyMapping bouton(Minecraft mc) {
        return avec.isEmpty() ? mc.options.keyUse : touche(mc, avec);
    }

    private String avecQuoi(Minecraft mc) {
        ItemStack main = mc.player.getMainHandItem();
        return " (" + bouton(mc).getTranslatedKeyMessage().getString() + (main.isEmpty() ? ", main vide" : ", en main : " + ForgeRegistries.ITEMS.getKey(main.getItem())) + ")";
    }

    private static KeyMapping touche(Minecraft mc, String n) {
        for (KeyMapping k : mc.options.keyMappings) if (k.getName().equals(n)) return k;
        throw new IllegalStateException("touche absente : " + n);
    }

    private void descendre(Minecraft mc) {
        t++;
        if (phase == 0) {
            if (!(mc.player.getVehicle() instanceof AbstractVehicle v)) {
                fin(mc, false, "le joueur n'est pas à bord");
                return;
            }
            voiture = v;
            touche.accept(mc.options.keyShift, 1);
            phase = 1;
            t = 0;
        } else if (phase == 1) {
            if (mc.player.getVehicle() == null) {
                touche.accept(mc.options.keyShift, 0);
                reste = t;
                t = 0;
                phase = 2;
                attente = 15;      // le temps de poser les pieds par terre
            } else if (t > 80) {
                touche.accept(mc.options.keyShift, 0);
                fin(mc, false, "toujours à bord après 4 secondes de touche tenue");
            }
        } else {
            boolean libre = libre(mc, mc.player.getBoundingBox().deflate(0.02)), vole = mc.player.getAbilities().flying, sol = mc.player.onGround() || vole;
            if (!sol && t < 40) return;
            double loin = mc.player.position().distanceTo(voiture.position());
            fin(mc, libre && sol && loin < 8, String.format(Locale.ROOT, "sorti %d ticks après l'appui, à %.1f blocs du milieu du véhicule, %s, %s", reste, loin, vole ? "en vol (creatif)" : sol ? "les pieds au sol" : "en l'air",
                    libre ? "le corps libre" : "le corps dans un bloc"));
        }
    }

    // ------------------------------------------------------------------ verdict

    private void fin(Minecraft mc, boolean ok, String detail) {
        String qui = voiture == null ? nom.isEmpty() ? "vehicule" : nom : court(voiture);
        if (!ok) Screenshot.grab(mc.gameDirectory, "rate_" + numero + "_" + etape + "_" + qui + ".png", mc.getMainRenderTarget(), m -> { });
        if (etape.equals("plein") && bidons > 0) journal.accept("console> item replace entity @j weapon.mainhand with minecraft:air");
        journal.accept(etape + " " + qui + " : " + (ok ? "RÉUSSI" : "RATÉ") + " : " + detail);
        enCours = null;
    }
}
