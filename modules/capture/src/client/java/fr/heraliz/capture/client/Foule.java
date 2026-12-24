package fr.heraliz.capture.client;

import com.mojang.authlib.GameProfile;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.UUID;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.RemotePlayer;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.RenderNameTagEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.Event;

/**
 * Étape « foule » (24/12) : {@code {"foule": 60, "rayon": 14}} : autant de joueurs fictifs, habillés et armés au hasard (toujours les mêmes), marchent devant
 * celui qui regarde ; {@code "sans": ["armures", "armes", "noms"]} : sans ces choses ; {@code {"foule": 0}} : ils partent. Seulement dans ce jeu, le serveur n'en sait rien. Pour
 * savoir ce que coûte une place pleine (soir d'ouverture), avec « mesurer » et « profil_cpu ».
 */
final class Foule {
    private static final class Passant {
        private RemotePlayer joueur;
        private double angle, distance, pas;
    }

    private static final String[] ARMES = {"tacz:ak47", "tacz:m4a1", "tacz:glock_17", "tacz:ak47"};
    private static final List<Passant> PASSANTS = new ArrayList<>();
    private static Vec3 centre = Vec3.ZERO;
    /** Numéros d'entité des passants, en descendant : aucun du serveur n'est négatif. */
    private static final int PREMIER = -50_000;
    private static boolean branche, sansNoms;

    private Foule() {}

    static void poser(Minecraft mc, int nombre, double rayon, List<String> sans) {
        sansNoms = sans.contains("noms");
        for (Passant p : PASSANTS) mc.level.removeEntity(p.joueur.getId(), Entity.RemovalReason.DISCARDED);
        PASSANTS.clear();
        if (nombre <= 0) return;
        if (!branche) {
            branche = true;
            MinecraftForge.EVENT_BUS.addListener(Foule::tick);
            MinecraftForge.EVENT_BUS.addListener((RenderNameTagEvent e) -> {
                if (sansNoms && e.getEntity().getId() <= PREMIER) e.setResult(Event.Result.DENY);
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
            // le tirage se fait toujours : les mêmes tenues, que les armures soient montrées ou non
            for (Map.Entry<EquipmentSlot, List<Item>> e : armures.entrySet()) {
                ItemStack s = new ItemStack(e.getValue().get(h.nextInt(e.getValue().size())));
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

    private static Vec3 place(Passant p) {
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
            Vec3 v = place(p);
            float lacet = (float) Math.toDegrees(p.angle) + (p.pas > 0 ? 0 : 180);
            p.joueur.lerpTo(v.x, v.y, v.z, lacet, 0, 3, true);
            p.joueur.setYHeadRot(lacet);
        }
    }
}
