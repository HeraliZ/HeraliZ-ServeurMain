package fr.heraliz.capture.client;

import com.mojang.authlib.GameProfile;
import com.tacz.guns.api.DefaultAssets;
import com.tacz.guns.entity.EntityKineticBullet;
import io.netty.buffer.Unpooled;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.UUID;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.RemotePlayer;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.enchantment.Enchantments;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.RenderNameTagEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.Event;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.util.ObfuscationReflectionHelper;
import top.theillusivec4.curios.api.CuriosApi;
import top.theillusivec4.curios.api.type.capability.ICurio;
import top.theillusivec4.curios.api.type.capability.ICuriosItemHandler;
import top.theillusivec4.curios.api.type.inventory.ICurioStacksHandler;
import top.theillusivec4.curios.common.inventory.CurioStacksHandler;

/**
 * Étape « foule » (24/12) : {@code {"foule": 60, "rayon": 14}} : autant de joueurs fictifs, habillés et armés au hasard (toujours les mêmes), marchent devant
 * celui qui regarde ; {@code "sans": ["armures", "armes", "noms"]} : sans ces choses ; {@code "complet": true} : tenues entières
 * (huit pièces, une fois sur dix une combinaison) et un sac pour deux joueurs sur trois, au lieu de quatre pièces au hasard ; {@code "situations": true} : parmi
 * eux, des ghillies, des lunettes de nuit baissées, un joueur qui luit, un invisible, une pièce enchantée ; {@code "distances": [8, 10, 12]} : immobiles, un par distance, décalés pour se voir tous, de face, tenues entières ; {@code {"foule": 0}} : ils partent. Seulement dans ce jeu, le serveur n'en sait rien. Pour
 * savoir ce que coûte une place pleine (soir d'ouverture), avec « mesurer » et « profil_cpu ».
 */
final class Foule {
    private static final class Passant {
        private RemotePlayer joueur;
        private double angle, distance, pas;
        private Vec3 fixe;
    }

    private static final String[] ARMES = {"tacz:ak47", "tacz:m4a1", "tacz:glock_17", "tacz:ak47"};
    private static final List<Passant> PASSANTS = new ArrayList<>();
    private static Vec3 centre = Vec3.ZERO;
    /** Numéros d'entité des passants, en descendant : aucun du serveur n'est négatif. */
    private static final int PREMIER = -50_000;
    private static boolean branche, sansNoms;
    /** Noms toujours montrés (étape « noms »), et ce que le jeu en disait avant. */
    static boolean nomsForces;
    static String constat;

    private Foule() {}

    static void poser(Minecraft mc, int nombre, double rayon, List<String> sans, boolean complet, boolean situations) {
        sansNoms = sans.contains("noms");
        for (Passant p : PASSANTS) mc.level.removeEntity(p.joueur.getId(), Entity.RemovalReason.DISCARDED);
        PASSANTS.clear();
        if (nombre <= 0) return;
        if (!branche) {
            branche = true;
            MinecraftForge.EVENT_BUS.addListener(Foule::tick);
            MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, (RenderNameTagEvent e) -> {
                if (e.getEntity().getId() > PREMIER) return;
                if (constat == null) {
                    // pourquoi un nom se voit ou non : dit une fois, pour l'étape « noms »
                    Entity x = e.getEntity();
                    constat = "nom « " + e.getContent().getString() + " » : reponse des mods " + e.getResult() + ", interface " + (Minecraft.renderNames() ? "montree" : "cachee") + ", invisible "
                            + x.isInvisibleTo(mc.player) + ", porte quelqu'un " + x.isVehicle() + ", equipe " + x.getTeam() + ", a " + Math.round(mc.player.distanceTo(x)) + " blocs";
                }
                if (sansNoms) e.setResult(Event.Result.DENY);
                else if (nomsForces) e.setResult(Event.Result.ALLOW);
            });
        }
        Map<EquipmentSlot, List<Item>> armures = new EnumMap<>(EquipmentSlot.class);
        for (Item i : BuiltInRegistries.ITEM) {
            ResourceLocation id = BuiltInRegistries.ITEM.getKey(i);
            if (i instanceof ArmorItem a && id.getNamespace().equals("heraliz_armory")) armures.computeIfAbsent(a.getEquipmentSlot(), k -> new ArrayList<>()).add(i);
        }
        Item arme = BuiltInRegistries.ITEM.get(new ResourceLocation("tacz", "modern_kinetic_gun"));
        Random h = new Random(24);
        // devant celui qui regarde, pour qu'ils soient tous à l'écran
        double r = Math.toRadians(mc.player.getYRot());
        centre = mc.player.position().add(-Math.sin(r) * (rayon * 0.5 + 2), 0, Math.cos(r) * (rayon * 0.5 + 2));
        for (int i = 0; i < nombre; i++) {
            Passant p = new Passant();
            p.joueur = new RemotePlayer(mc.level, new GameProfile(UUID.nameUUIDFromBytes(("foule" + i).getBytes(StandardCharsets.UTF_8)), "Passant" + i));
            p.angle = h.nextDouble() * Math.PI * 2;
            p.distance = 1 + (rayon * 0.5 - 1) * Math.sqrt(h.nextDouble());
            p.pas = (h.nextBoolean() ? 0.11 : -0.11) / p.distance;
            if (complet) {
                if (!sans.contains("armures")) habiller(p.joueur, i, h, situations);
            } else for (Map.Entry<EquipmentSlot, List<Item>> e : armures.entrySet()) {
                ItemStack s = new ItemStack(e.getValue().get(h.nextInt(e.getValue().size())));
                // le tirage se fait toujours : les mêmes tenues, que les armures soient montrées ou non
                if (!sans.contains("armures")) p.joueur.setItemSlot(e.getKey(), s);
            }
            if (i % 3 != 0 && !sans.contains("armes")) {
                ItemStack a = new ItemStack(arme);
                a.getOrCreateTag().putString("GunId", ARMES[i % ARMES.length]);
                a.getOrCreateTag().putInt("GunCurrentAmmoCount", 10);
                p.joueur.setItemSlot(EquipmentSlot.MAINHAND, a);
            }
            Vec3 v = place(p);
            p.joueur.setId(PREMIER - i);
            p.joueur.moveTo(v.x, v.y, v.z, 0, 0);
            p.joueur.setOldPosAndRot();
            mc.level.addPlayer(p.joueur.getId(), p.joueur);
            PASSANTS.add(p);
        }
    }

    /** Les dix tenues du jeu et les combinaisons (CLAUDE.md, module equipement). */
    private static final String[] TENUES = {"belier", "blizzard", "citadin", "cobra", "gardien", "mastodonte", "ours", "ranger", "siberie", "vipere"};
    private static final String[] COMBINAISONS = {"arctique", "arctique_renforcee", "hazmat", "hazmat_renforce", "plongee"};
    private static final String[][] CURIOS = {{"face", "mask"}, {"vest", "belt"}, {"hands", "hands"}, {"knees", "knees"}};

    /** Une tenue entière six fois sur dix, des pièces de tenues différentes trois fois, une combinaison une fois. */
    private static void habiller(RemotePlayer j, int i, Random h, boolean situations) {
        ICuriosItemHandler curios = CuriosApi.getCuriosInventory(j).resolve().orElse(null);
        Map<String, ICurioStacksHandler> cases = new LinkedHashMap<>();
        int sorte = i % 10;
        String tenue = TENUES[h.nextInt(TENUES.length)];
        if (sorte == 9) {
            j.setItemSlot(EquipmentSlot.CHEST, piece(COMBINAISONS[i / 10 % COMBINAISONS.length] + "_suit"));
        } else {
            j.setItemSlot(EquipmentSlot.HEAD, piece((sorte < 6 ? tenue : TENUES[h.nextInt(TENUES.length)]) + "_head"));
            j.setItemSlot(EquipmentSlot.CHEST, piece((sorte < 6 ? tenue : TENUES[h.nextInt(TENUES.length)]) + "_chest"));
            j.setItemSlot(EquipmentSlot.LEGS, piece((sorte < 6 ? tenue : TENUES[h.nextInt(TENUES.length)]) + "_legs"));
            j.setItemSlot(EquipmentSlot.FEET, piece((sorte < 6 ? tenue : TENUES[h.nextInt(TENUES.length)]) + "_feet"));
            for (String[] c : CURIOS) ranger(cases, curios, c[1], piece((sorte < 6 ? tenue : TENUES[h.nextInt(TENUES.length)]) + "_" + c[0]));
        }
        if (situations) switch (i % 15) {
            case 1 -> j.getItemBySlot(EquipmentSlot.CHEST).enchant(Enchantments.UNBREAKING, 1);
            case 3 -> ranger(cases, curios, "body", piece("ghillie_full_forest"));
            case 6 -> ranger(cases, curios, "body", piece("ghillie_leafy_snow"));
            case 8, 9 -> {
                ItemStack casque = piece("nocturne_effraie_head");
                casque.getOrCreateTag().putBoolean("NvgDown", true);
                j.setItemSlot(EquipmentSlot.HEAD, casque);
            }
            case 12 -> luire(j);
            case 14 -> j.setInvisible(true);
            default -> {
            }
        }
        if (i % 3 != 1) ranger(cases, curios, "back", new ItemStack(BuiltInRegistries.ITEM.get(new ResourceLocation("backpacked", "backpack"))));
        if (curios != null) curios.setCurios(cases);
    }

    /** L'effet de lueur, sans serveur : le drapeau que Minecraft lit pour dessiner le contour. */
    private static void luire(RemotePlayer j) {
        try {
            ObfuscationReflectionHelper.findMethod(Entity.class, "m_20115_", int.class, boolean.class).invoke(j, 6, true);
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException("lueur", e);
        }
    }

    private static ItemStack piece(String nom) {
        ItemStack s = new ItemStack(BuiltInRegistries.ITEM.get(new ResourceLocation("heraliz_armory", nom)));
        if (s.isEmpty()) throw new IllegalStateException("pièce inconnue : " + nom);
        return s;
    }

    private static void ranger(Map<String, ICurioStacksHandler> cases, ICuriosItemHandler curios, String nom, ItemStack s) {
        if (curios == null || s.isEmpty()) return;
        ICurioStacksHandler c = new CurioStacksHandler(curios, nom, 1, true, false, true, ICurio.DropRule.DEFAULT);
        c.getStacks().setStackInSlot(0, s);
        cases.put(nom, c);
    }

    /** Un joueur immobile à chacune de ces distances, tourné vers celui qui regarde. */
    static void aligner(Minecraft mc, List<Double> distances) {
        poser(mc, distances.size(), 14, List.of("armes"), true, false);
        double r = Math.toRadians(mc.player.getYRot());
        for (int i = 0; i < PASSANTS.size(); i++) {
            Passant p = PASSANTS.get(i);
            // de gauche à droite sur 60 degrés
            double a = r + Math.toRadians(-30 + 60.0 * (i + 0.5) / PASSANTS.size());
            p.fixe = mc.player.position().add(-Math.sin(a) * distances.get(i), 0, Math.cos(a) * distances.get(i));
            p.pas = 0;
            p.angle = a;
            RemotePlayer j = p.joueur;
            float lacet = (float) Math.toDegrees(a) + 180;
            j.moveTo(p.fixe.x, p.fixe.y, p.fixe.z, lacet, 0);
            j.setYHeadRot(lacet);
            j.setYBodyRot(lacet);
            j.setOldPosAndRot();
            String tenue = TENUES[i % TENUES.length];
            for (EquipmentSlot e : new EquipmentSlot[]{EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET}) {
                j.setItemSlot(e, piece(tenue + "_" + (e == EquipmentSlot.HEAD ? "head" : e == EquipmentSlot.CHEST ? "chest" : e == EquipmentSlot.LEGS ? "legs" : "feet")));
            }
            ICuriosItemHandler curios = CuriosApi.getCuriosInventory(j).resolve().orElse(null);
            Map<String, ICurioStacksHandler> cases = new LinkedHashMap<>();
            for (String[] c : CURIOS) ranger(cases, curios, c[1], piece(tenue + "_" + c[0]));
            if (curios != null) curios.setCurios(cases);
        }
    }

    /**
     * Balles traçantes tirées par les passants armés les uns vers les autres, en plein vol devant et derrière les tenues : à l'image suivante, elles y sont
     * encore. C'est tout ce qui se voit du tir d'un autre : TaCZ ne dessine la flamme et la douille que chez le tireur.
     */
    static void tirer(Minecraft mc, int nombre) {
        Random h = new Random(7);
        for (int i = 0, n = 0; n < nombre && i < nombre * 20; i++) {
            RemotePlayer tireur = PASSANTS.get(h.nextInt(PASSANTS.size())).joueur, cible = PASSANTS.get(h.nextInt(PASSANTS.size())).joueur;
            Vec3 bouche = tireur.getEyePosition().add(0, -0.25, 0), chemin = cible.getEyePosition().add(0, -0.4 - h.nextDouble(), 0).subtract(bouche);
            if (chemin.length() < 4) continue;
            Vec3 d = chemin.normalize(), ici = bouche.add(d.scale(2.5 + h.nextDouble() * (chemin.length() - 2)));
            FriendlyByteBuf t = new FriendlyByteBuf(Unpooled.buffer());
            t.writeFloat((float) Math.toDegrees(Math.atan2(d.y, Math.hypot(d.x, d.z)))).writeFloat((float) Math.toDegrees(Math.atan2(d.x, d.z)));
            t.writeDouble(d.x * 6).writeDouble(d.y * 6).writeDouble(d.z * 6);
            t.writeInt(tireur.getId());
            t.writeResourceLocation(new ResourceLocation("tacz", "762x39"));
            t.writeFloat(0).writeBoolean(false).writeBoolean(false).writeBoolean(false).writeFloat(0).writeFloat(0).writeInt(10).writeFloat(6).writeFloat(0).writeInt(1);
            t.writeBoolean(true);
            t.writeResourceLocation(new ResourceLocation("tacz", "ak47"));
            t.writeResourceLocation(DefaultAssets.DEFAULT_GUN_DISPLAY_ID);
            EntityKineticBullet b = new EntityKineticBullet(EntityKineticBullet.TYPE, mc.level);
            b.readSpawnData(t);
            t.release();
            b.setPos(ici);
            b.setOldPosAndRot();
            b.setId(PREMIER - 1000 - n++);
            mc.level.putNonPlayerEntity(b.getId(), b);
        }
    }

    /** Trois passants dans la caisse du véhicule le plus proche, debout derrière ses vitres ; dit le véhicule, ou qu'il n'y en a pas. */
    static String embarquer(Minecraft mc) {
        Entity v = null;
        for (Entity e : mc.level.entitiesForRendering()) {
            if (e.getType().getDescriptionId().contains("ywzj") && e.distanceTo(mc.player) < 24 && (v == null || e.distanceTo(mc.player) < v.distanceTo(mc.player))) v = e;
        }
        if (v == null) return "aucun vehicule a moins de 24 blocs";
        double r = Math.toRadians(v.getYRot());
        for (int i = 0; i < 3 && i < PASSANTS.size(); i++) {
            double avant = 0.6 - 0.9 * i, cote = i % 2 == 0 ? 0.45 : -0.45;
            Passant p = PASSANTS.get(i);
            p.fixe = v.position().add(-Math.sin(r) * avant + Math.cos(r) * cote, 0.35, Math.cos(r) * avant + Math.sin(r) * cote);
            p.joueur.moveTo(p.fixe.x, p.fixe.y, p.fixe.z, v.getYRot() + 40 * i, 0);
            p.joueur.setYHeadRot(v.getYRot() + 40 * i);
            p.joueur.setYBodyRot(v.getYRot() + 40 * i);
            p.joueur.setShiftKeyDown(true);
            p.joueur.setPose(Pose.CROUCHING);
            p.joueur.setOldPosAndRot();
        }
        return v.getType().getDescriptionId() + " a " + Math.round(v.distanceTo(mc.player)) + " blocs";
    }

    private static Vec3 place(Passant p) {
        if (p.fixe != null) return p.fixe;
        return centre.add(Math.cos(p.angle) * p.distance, 0, Math.sin(p.angle) * p.distance);
    }

    private static void tick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END || PASSANTS.isEmpty()) return;
        if (Minecraft.getInstance().level == null || PASSANTS.get(0).joueur.level() != Minecraft.getInstance().level) {
            PASSANTS.clear();
            return;
        }
        for (Passant p : PASSANTS) {
            p.angle += p.pas;
            if (p.fixe != null) continue;
            Vec3 v = place(p);
            float lacet = (float) Math.toDegrees(p.angle) + (p.pas > 0 ? 0 : 180);
            p.joueur.lerpTo(v.x, v.y, v.z, lacet, 0, 3, true);
            p.joueur.setYHeadRot(lacet);
        }
    }
}
