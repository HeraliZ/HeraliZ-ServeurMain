package fr.heraliz.capture.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.ConnectScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.multiplayer.ServerData;
import net.minecraft.client.multiplayer.resolver.ServerAddress;
import net.minecraft.core.BlockPos;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import java.util.function.Consumer;
import java.util.regex.Pattern;

/**
 * Étapes d'un joueur qui vit sa partie (24/12, première heure sur la nouvelle île) : ce qu'il a sur lui et ce qu'un coffre contient, dits
 * en toutes lettres dans le journal ; viser le bloc ou l'être le plus proche d'une sorte (le clic, lui, reste une vraie touche) ; se
 * déconnecter et revenir ; et le relevé d'une zone avant et après (« aucune vitre cassée, aucun bloc d'eau entré »).
 */
final class Vie {
    private Vie() {
    }

    // ------------------------------------------------------------------ ce que le joueur a, ce qu'un coffre contient

    /** {@code {"etat": "nom"}} : vie, faim, armure, effets, combat, monde, et tout l'inventaire avec le nom affiché au joueur. */
    static void etat(Minecraft mc, String nom, Consumer<String> journal) {
        StringBuilder b = new StringBuilder();
        for (MobEffectInstance e : mc.player.getActiveEffects()) {
            b.append(b.length() > 0 ? ", " : "").append(e.getEffect().getDisplayName().getString()).append(' ').append(e.getAmplifier() + 1);
        }
        BlockPos p = mc.player.blockPosition();
        journal.accept(String.format(Locale.ROOT, "etat %s : vie %.1f/%.1f, faim %d, armure %d, combat %d s, monde %s en %d %d %d, %s, effets [%s]", nom,
            mc.player.getHealth(), mc.player.getMaxHealth(), mc.player.getFoodData().getFoodLevel(), mc.player.getArmorValue(), combat(),
            mc.level.dimension().location(), p.getX(), p.getY(), p.getZ(), lumiere(mc), b));
        Inventory inv = mc.player.getInventory();
        List<ItemStack> l = new ArrayList<>();
        for (int i = 0; i < inv.getContainerSize(); i++) l.add(inv.getItem(i));
        journal.accept("etat " + nom + " sur lui : " + objets(l));
        List<ItemStack> porte = new ArrayList<>(inv.armor);
        try {                                                      // et les emplacements de Curios (gilet, gants, genouillères, visage, sac)
            Object acces = Class.forName("top.theillusivec4.curios.api.CuriosApi").getMethod("getCuriosInventory", net.minecraft.world.entity.LivingEntity.class).invoke(null, mc.player);
            Object curios = ((net.minecraftforge.common.util.LazyOptional<?>) acces).resolve().orElse(null);
            if (curios != null) {
                var h = (net.minecraftforge.items.IItemHandler) Class.forName("top.theillusivec4.curios.api.type.capability.ICuriosItemHandler").getMethod("getEquippedCurios").invoke(curios);
                for (int i = 0; i < h.getSlots(); i++) porte.add(h.getStackInSlot(i));
            }
        } catch (ReflectiveOperationException | RuntimeException ex) {
            journal.accept("etat " + nom + " : Curios illisible (" + ex + ")");
        }
        journal.accept("etat " + nom + " porté : " + objets(porte));
    }

    /** Lumière à la tête du joueur, et les lampes à 7 blocs dont la lumière n'est pas arrivée jusqu'au jeu (pièce noire, lampe pourtant allumée). */
    private static String lumiere(Minecraft mc) {
        BlockPos t = BlockPos.containing(mc.player.getEyePosition());
        int lampes = 0, eteintes = 0;
        for (BlockPos p : BlockPos.betweenClosed(t.offset(-7, -4, -7), t.offset(7, 5, 7))) {
            int e = mc.level.getBlockState(p).getLightEmission(mc.level, p);
            if (e < 8) continue;
            lampes++;
            if (mc.level.getBrightness(LightLayer.BLOCK, p) < e) eteintes++;
        }
        return "lumière " + mc.level.getBrightness(LightLayer.BLOCK, t) + " (ciel " + mc.level.getBrightness(LightLayer.SKY, t) + "), " + lampes + " lampes dont " + eteintes
            + " sans lumière";
    }

    private static long combat() {
        try {
            return (Long) Class.forName("fr.heraliz.noyau.api.EtatClient").getMethod("combatRestantMs").invoke(null) / 1000;
        } catch (ReflectiveOperationException | LinkageError e) {
            return -1;
        }
    }

    /** Objets nommés comme dans l'infobulle, avec leur identifiant et leur nombre. */
    private static String objets(List<ItemStack> l) {
        Map<String, Integer> n = new TreeMap<>();
        for (ItemStack s : l) {
            if (s.isEmpty()) continue;
            n.merge(s.getHoverName().getString() + " <" + ForgeRegistries.ITEMS.getKey(s.getItem()) + ">", s.getCount(), Integer::sum);
        }
        StringBuilder b = new StringBuilder();
        for (Map.Entry<String, Integer> e : n.entrySet()) b.append(b.length() > 0 ? " ; " : "").append(e.getValue()).append(" x ").append(e.getKey());
        return b.length() == 0 ? "rien" : b.toString();
    }

    /** {@code {"contenu": "nom"}} : écran ouvert, son titre, et ce que contient le coffre (pas l'inventaire du joueur). */
    static void contenu(Minecraft mc, String nom, Consumer<String> journal) {
        Screen s = mc.screen;
        if (!(s instanceof AbstractContainerScreen<?> c)) {
            journal.accept("contenu " + nom + " : pas de coffre ouvert (écran " + (s == null ? "aucun" : s.getClass().getName()) + ")");
            return;
        }
        List<ItemStack> l = new ArrayList<>();
        for (Slot k : c.getMenu().slots) if (k.container != mc.player.getInventory()) l.add(k.getItem());
        journal.accept("contenu " + nom + " : « " + s.getTitle().getString() + " », " + l.size() + " cases : " + objets(l));
    }

    /**
     * {@code {"prendre": 3}} : prend (majuscule et clic) les n premiers objets du coffre ouvert ; {@code "objet": "tacz:"} : seulement ceux-là ;
     * {@code "poser": true} : l'inverse, du joueur vers le coffre.
     */
    static void prendre(Minecraft mc, JsonObject o, Consumer<String> journal) {
        if (!(mc.screen instanceof AbstractContainerScreen<?> c)) {
            journal.accept("prendre : pas de coffre ouvert");
            return;
        }
        Pattern p = o.has("objet") ? Pattern.compile(o.get("objet").getAsString()) : null;
        boolean poser = o.has("poser");
        int reste = o.get("prendre").getAsInt();
        List<ItemStack> pris = new ArrayList<>();
        for (int i = 0; i < c.getMenu().slots.size() && reste > 0; i++) {
            Slot k = c.getMenu().slots.get(i);
            if ((k.container == mc.player.getInventory()) != poser || !k.hasItem() || !k.mayPickup(mc.player)) continue;
            String id = ForgeRegistries.ITEMS.getKey(k.getItem().getItem()) + " " + k.getItem().getHoverName().getString();
            if (p != null && !p.matcher(id).find()) continue;
            pris.add(k.getItem().copy());
            mc.gameMode.handleInventoryMouseClick(c.getMenu().containerId, k.index, 0, ClickType.QUICK_MOVE, mc.player);
            reste--;
        }
        journal.accept((poser ? "posé : " : "pris : ") + objets(pris));
    }

    // ------------------------------------------------------------------ viser

    /**
     * {@code {"viser_bloc": "heraliz_loot:t2_.*", "rayon": 6}} : regarde le bloc le plus proche dont l'identifiant (et l'état, « id[a=b] »)
     * correspond et que rien ne cache ; {@code "rang": 1} : le deuxième. Le journal dit lequel, ou qu'il n'y en a pas.
     */
    static void viserBloc(Minecraft mc, JsonObject o, Consumer<String> journal) {
        Pattern p = Pattern.compile(o.get("viser_bloc").getAsString());
        int r = o.has("rayon") ? o.get("rayon").getAsInt() : 5, rang = o.has("rang") ? o.get("rang").getAsInt() : 0;
        Vec3 oeil = mc.player.getEyePosition();
        BlockPos ici = BlockPos.containing(oeil);
        TreeMap<Double, Object[]> trouves = new TreeMap<>();
        int caches = 0;
        for (BlockPos b : BlockPos.betweenClosed(ici.offset(-r, -r, -r), ici.offset(r, r, r))) {
            BlockState s = mc.level.getBlockState(b);
            if (s.isAir() || !p.matcher(nom(s)).find()) continue;
            VoxelShape f = s.getShape(mc.level, b);
            if (f.isEmpty()) continue;
            Vec3 vu = null;
            for (AABB a : f.toAabbs()) {
                Vec3 v = a.getCenter().add(b.getX(), b.getY(), b.getZ());
                BlockHitResult h = mc.level.clip(new ClipContext(oeil, v.add(v.subtract(oeil).normalize().scale(0.6)), ClipContext.Block.OUTLINE,
                    ClipContext.Fluid.NONE, mc.player));
                if (h.getType() == HitResult.Type.BLOCK && h.getBlockPos().equals(b)) {
                    vu = v;
                    break;
                }
            }
            if (vu == null) caches++;
            else trouves.put(vu.distanceTo(oeil) + trouves.size() * 1.0E-6, new Object[]{b.immutable(), vu, nom(s)});
        }
        if (trouves.size() <= rang) {
            journal.accept("viser_bloc : rien (" + p + " à " + r + " blocs ; " + caches + " cachés)");
            return;
        }
        Map.Entry<Double, Object[]> e = new ArrayList<>(trouves.entrySet()).get(rang);
        regarder(mc, (Vec3) e.getValue()[1]);
        journal.accept(String.format(Locale.ROOT, "viser_bloc : %s en %s à %.1f blocs (%d vus, %d cachés)", e.getValue()[2],
            ((BlockPos) e.getValue()[0]).toShortString(), e.getKey(), trouves.size(), caches));
    }

    /** {@code {"viser_entite": "heraliz_quetes:pnj", "nom": "Mila", "rayon": 8}} : regarde l'être le plus proche de cette sorte. */
    /**
     * Gros meuble (24/12) : balaie tout ce que le joueur peut viser d'ici, compte les regards dont le point tombe à plus d'un bloc du centre du bloc annoncé
     * (ceux que le serveur de Minecraft refuse en silence) et s'arrête sur le pire.
     */
    static void viserLoin(Minecraft mc, JsonObject o, Consumer<String> journal) {
        Pattern p = Pattern.compile(o.get("viser_loin").getAsString());
        Vec3 oeil = mc.player.getEyePosition();
        double portee = mc.gameMode.getPickRange(), pire = 0;
        int touches = 0, refuses = 0;
        float lacet = 0, hauteur = 0;
        String quoi = null;
        for (float h = -60; h <= 85; h += 1.5F) {
            for (float l = -180; l < 180; l += 1.5F) {
                BlockHitResult r = mc.level.clip(new ClipContext(oeil, oeil.add(Vec3.directionFromRotation(h, l).scale(portee)), ClipContext.Block.OUTLINE,
                    ClipContext.Fluid.NONE, mc.player));
                if (r.getType() != HitResult.Type.BLOCK) continue;
                BlockState s = mc.level.getBlockState(r.getBlockPos());
                if (!p.matcher(nom(s)).find()) continue;
                touches++;
                Vec3 d = r.getLocation().subtract(Vec3.atCenterOf(r.getBlockPos()));
                double ecart = Math.max(Math.abs(d.x), Math.max(Math.abs(d.y), Math.abs(d.z)));
                if (ecart > 1.0) refuses++;
                if (ecart > pire) {
                    pire = ecart;
                    lacet = l;
                    hauteur = h;
                    quoi = nom(s) + " en " + r.getBlockPos().toShortString();
                }
            }
        }
        if (quoi != null) {
            mc.player.setYRot(lacet);
            mc.player.setXRot(hauteur);
        }
        journal.accept(String.format(Locale.ROOT, "viser_loin : %s, point à %.2f bloc du centre ; %d regards sur %d à plus d'un bloc (%d %%)", quoi, pire, refuses,
            touches, touches == 0 ? 0 : Math.round(100F * refuses / touches)));
    }

    static void viserEntite(Minecraft mc, JsonObject o, Consumer<String> journal) {
        Pattern p = Pattern.compile(o.get("viser_entite").getAsString());
        String nom = o.has("nom") ? o.get("nom").getAsString().toLowerCase(Locale.ROOT) : "";
        double r = o.has("rayon") ? o.get("rayon").getAsDouble() : 8, d = r * r;
        Entity vue = null;
        for (Entity e : mc.level.entitiesForRendering()) {
            if (e == mc.player || !p.matcher(String.valueOf(ForgeRegistries.ENTITY_TYPES.getKey(e.getType()))).find()) continue;
            if (!nom.isEmpty() && !e.getDisplayName().getString().toLowerCase(Locale.ROOT).contains(nom)) continue;
            if (e.distanceToSqr(mc.player) < d) {
                d = e.distanceToSqr(mc.player);
                vue = e;
            }
        }
        if (vue == null) {
            journal.accept("viser_entite : rien (" + p + " " + nom + " à " + r + " blocs)");
            return;
        }
        regarder(mc, vue.getBoundingBox().getCenter());
        journal.accept(String.format(Locale.ROOT, "viser_entite : %s « %s » à %.1f blocs", ForgeRegistries.ENTITY_TYPES.getKey(vue.getType()),
            vue.getDisplayName().getString(), Math.sqrt(d)));
    }

    /** {@code {"entites": "nom", "rayon": 32}} : ce qu'il y a de vivant et d'objets au sol autour, compté par sorte. */
    static void entites(Minecraft mc, JsonObject o, Consumer<String> journal) {
        double r = o.has("rayon") ? o.get("rayon").getAsDouble() : 32;
        Map<String, Integer> n = new TreeMap<>();
        for (Entity e : mc.level.entitiesForRendering()) {
            if (e != mc.player && e.distanceTo(mc.player) <= r) {
                n.merge(ForgeRegistries.ENTITY_TYPES.getKey(e.getType()) + " « " + e.getDisplayName().getString() + " »", 1, Integer::sum);
            }
        }
        journal.accept("entites " + o.get("entites").getAsString() + " : " + n);
    }

    private static final Map<String, double[]> MARQUES = new HashMap<>();

    /**
     * {@code {"marquer": "f1", "bloc": "^crac:structure", "rayon": 6}} : retient le milieu du dessus des blocs de cette sorte autour du joueur (une
     * fondation qu'il vient de poser, où qu'elle soit tombée) ; {@code {"aller_marque": "f1", "regard": [90, 52]}} : le serveur l'y pose (étape
     * « console »), {@code "ecart": [0, 0, -3]} à côté.
     */
    static void marquer(Minecraft mc, JsonObject o, Consumer<String> journal) {
        Pattern p = Pattern.compile(o.get("bloc").getAsString());
        int r = o.has("rayon") ? o.get("rayon").getAsInt() : 6, haut = Integer.MIN_VALUE;
        BlockPos ici = mc.player.blockPosition();
        List<BlockPos> l = new ArrayList<>();
        for (BlockPos b : BlockPos.betweenClosed(ici.offset(-r, -r, -r), ici.offset(r, r, r))) {
            if (!p.matcher(nom(mc.level.getBlockState(b))).find()) continue;
            if (b.getY() > haut) {
                haut = b.getY();
                l.clear();
            }
            if (b.getY() == haut) l.add(b.immutable());
        }
        String nom = o.get("marquer").getAsString();
        if (l.isEmpty()) {
            MARQUES.remove(nom);
            journal.accept("marquer " + nom + " : rien");
            return;
        }
        double x = 0, z = 0;
        for (BlockPos b : l) {
            x += b.getX() + 0.5;
            z += b.getZ() + 0.5;
        }
        MARQUES.put(nom, new double[]{x / l.size(), haut + 1, z / l.size()});
        journal.accept(String.format(Locale.ROOT, "marquer %s : %d blocs, milieu %.2f %d %.2f", nom, l.size(), x / l.size(), haut + 1, z / l.size()));
    }

    /** {@code {"viser_marque": "f1", "ecart": [1.3, 0, 0.5]}} : regarde ce point, compté depuis la marque. */
    static void viserMarque(Minecraft mc, JsonObject o, Consumer<String> journal) {
        double[] m = MARQUES.get(o.get("viser_marque").getAsString());
        if (m == null) {
            journal.accept("viser_marque " + o.get("viser_marque").getAsString() + " : pas de marque");
            return;
        }
        JsonArray e = o.getAsJsonArray("ecart");
        regarder(mc, new Vec3(m[0] + e.get(0).getAsDouble(), m[1] + e.get(1).getAsDouble(), m[2] + e.get(2).getAsDouble()));
    }

    static void allerMarque(Minecraft mc, JsonObject o, Consumer<String> journal) {
        double[] m = MARQUES.get(o.get("aller_marque").getAsString());
        if (m == null) {
            journal.accept("aller_marque " + o.get("aller_marque").getAsString() + " : pas de marque");
            return;
        }
        double[] e = {0, 0, 0};
        if (o.has("ecart")) for (int i = 0; i < 3; i++) e[i] = o.getAsJsonArray("ecart").get(i).getAsDouble();
        JsonArray g = o.getAsJsonArray("regard");
        journal.accept(String.format(Locale.ROOT, "console> execute in %s run tp @j %.2f %.2f %.2f %.1f %.1f", mc.level.dimension().location(), m[0] + e[0], m[1] + e[1] + 0.05,
            m[2] + e[2], g.get(0).getAsDouble(), g.get(1).getAsDouble()));
    }

    private static void regarder(Minecraft mc, Vec3 cible) {
        Vec3 v = cible.subtract(mc.player.getEyePosition());
        mc.player.setYRot((float) Math.toDegrees(Math.atan2(-v.x, v.z)));
        mc.player.setXRot((float) -Math.toDegrees(Math.atan2(v.y, Math.hypot(v.x, v.z))));
    }

    /** « Block{id}[a=b] » devient « id[a=b] ». */
    private static String nom(BlockState s) {
        return s.toString().replace("Block{", "").replace("}", "");
    }

    // ------------------------------------------------------------------ partir et revenir

    private static ServerData serveur;
    private static int retour = -1;
    /** Heure du départ, quand le serveur est tué net pendant l'absence : l'outil écrit ce fichier quand il est de nouveau prêt. */
    private static long tue;
    private static final java.nio.file.Path PRET = net.minecraftforge.fml.loading.FMLPaths.GAMEDIR.get().resolve("capture").resolve("serveur_pret.txt");

    /**
     * {@code {"reconnecter": 60}} : le joueur ferme sa partie (comme « Se déconnecter » du menu) et revient sur le même serveur après tant
     * de ticks. L'étape suivante attend qu'il soit de nouveau dans le monde.
     */
    static void partir(Minecraft mc, int ticks, boolean tuer, Consumer<String> journal) {
        serveur = mc.getCurrentServer();
        if (serveur == null) {
            serveur = new ServerData("essai", mc.getConnection().getConnection().getRemoteAddress().toString().replaceAll("^.*/", ""), false);
        }
        retour = ticks;
        mc.level.disconnect();
        mc.clearLevel(new TitleScreen());
        tue = 0L;
        if (tuer) {
            tue = System.currentTimeMillis();
            journal.accept("console> !tuer");   // compris par outils/jeu_essai.py : kill -9, puis le serveur repart
        }
    }

    /** Appelé hors du monde, à chaque tick : vrai tant que le retour est en cours. */
    static boolean revenir(Minecraft mc) {
        if (retour < 0) return false;
        if (retour > 0) {
            retour--;
            return true;
        }
        if (tue > 0L && !(java.nio.file.Files.exists(PRET) && PRET.toFile().lastModified() >= tue)) return true;
        retour = -1;
        ConnectScreen.startConnecting(new TitleScreen(), mc, ServerAddress.parseString(serveur.ip), serveur, false);
        return true;
    }

    // ------------------------------------------------------------------ arbres autour
    private static final Map<String, java.util.Set<BlockPos>> ARBRES = new HashMap<>();

    /**
     * {@code {"arbres": "nom", "rayon": 32}} : les troncs d'arbres modelés autour du joueur (rayon en blocs), les souches, l'écart entre les deux plus proches, la
     * pièce de base la plus près d'un tronc ; la même étape une deuxième fois (même nom) dit combien ont disparu et combien sont nouveaux, et de combien de
     * blocs les nouveaux sont loin de la place vide la plus proche.
     */
    static void arbres(Minecraft mc, JsonObject o, Consumer<String> journal) {
        String nom = o.get("arbres").getAsString();
        int r = o.has("rayon") ? o.get("rayon").getAsInt() : 32;
        BlockPos c = mc.player.blockPosition();
        java.util.Set<BlockPos> pieds = new java.util.LinkedHashSet<>();
        List<BlockPos> bases = new ArrayList<>();
        int souches = 0, jeunes = 0;
        for (BlockPos p : BlockPos.betweenClosed(c.offset(-r, -30, -r), c.offset(r, 30, r))) {
            if (Math.hypot(p.getX() - c.getX(), p.getZ() - c.getZ()) > r) continue;
            BlockState s = mc.level.getBlockState(p);
            String id = nom(s);
            if (id.startsWith("crac:")) bases.add(p.immutable());
            if (!id.startsWith("heraliz_decors:arbre_") || id.contains("buisson") || id.contains("arbuste") || id.contains("rocher") || id.contains("roseau")) continue;
            if (id.startsWith("heraliz_decors:arbre_souche_")) {
                souches++;
                continue;
            }
            boolean pied = true;
            for (Map.Entry<net.minecraft.world.level.block.state.properties.Property<?>, Comparable<?>> e : s.getValues().entrySet()) {
                String n = e.getKey().getName();
                if ((n.equals("case") || n.equals("dizaine")) && !e.getValue().toString().equals("0")) pied = false;
            }
            if (pied) pieds.add(p.immutable());
            if (pied && id.contains("jeune")) jeunes++;
        }
        double serre = 99.0, base = 99.0;
        for (BlockPos a : pieds) {
            for (BlockPos b : pieds) if (a != b) serre = Math.min(serre, Math.hypot(a.getX() - b.getX(), a.getZ() - b.getZ()));
            for (BlockPos b : bases) base = Math.min(base, Math.max(Math.abs(a.getX() - b.getX()), Math.abs(a.getZ() - b.getZ())));
        }
        String suite = "";
        java.util.Set<BlockPos> avant = ARBRES.putIfAbsent(nom, pieds);
        if (avant != null) {
            List<BlockPos> neufs = new ArrayList<>(pieds), partis = new ArrayList<>(avant);
            neufs.removeAll(avant);
            partis.removeAll(pieds);
            double loin = 0.0, somme = 0.0;
            for (BlockPos a : neufs) {
                double d = 99.0;
                for (BlockPos b : partis) d = Math.min(d, Math.hypot(a.getX() - b.getX(), a.getZ() - b.getZ()));
                loin = Math.max(loin, d);
                somme += d;
            }
            suite = String.format(Locale.ROOT, " ; depuis le premier relevé : %d arbres au départ, %d partis, %d à une place nouvelle (à %.1f blocs en moyenne, %.1f au plus, d'une place vide)",
                avant.size(), partis.size(), neufs.size(), neufs.isEmpty() ? 0.0 : somme / neufs.size(), loin);
        }
        journal.accept(String.format(Locale.ROOT, "arbres %s : %d debout (dont %d jeunes), %d souches, troncs les plus proches à %.1f blocs, base la plus proche d'un tronc à %.0f blocs (%d blocs de base)%s",
            nom, pieds.size(), jeunes, souches, serre, base, bases.size(), suite));
    }

    // ------------------------------------------------------------------ relevé d'une zone

    private static final Map<String, Map<Long, BlockState>> RELEVES = new HashMap<>();
    private static final Pattern VERRE = Pattern.compile("glass|verriere|hublot|vitr|fenetre|cfm:vb_");

    /**
     * {@code {"releve": "labo", "zone": [x0, y0, z0, x1, y1, z1]}} : note chaque bloc de la zone vu par le jeu ; la même étape une deuxième fois
     * (même nom) dit tout ce qui a changé : verre, eau, autres. {@code "garder": true} : compare encore au tout premier relevé la fois d'après.
     */
    static void releve(Minecraft mc, JsonObject o, Consumer<String> journal) {
        String nom = o.get("releve").getAsString();
        JsonArray z = o.getAsJsonArray("zone");
        int[] c = new int[6];
        for (int i = 0; i < 6; i++) c[i] = z.get(i).getAsInt();
        Map<Long, BlockState> neuf = new HashMap<>();
        int absents = 0, eau = 0, verre = 0;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int x = Math.min(c[0], c[3]); x <= Math.max(c[0], c[3]); x++) {
            for (int k = Math.min(c[2], c[5]); k <= Math.max(c[2], c[5]); k++) {
                if (!mc.level.getChunkSource().hasChunk(x >> 4, k >> 4)) {
                    absents++;
                    continue;
                }
                for (int y = Math.min(c[1], c[4]); y <= Math.max(c[1], c[4]); y++) {
                    BlockState s = mc.level.getBlockState(p.set(x, y, k));
                    neuf.put(p.asLong(), s);
                    if (!s.getFluidState().isEmpty()) eau++;
                    if (VERRE.matcher(nom(s)).find()) verre++;
                }
            }
        }
        Map<Long, BlockState> avant = RELEVES.get(nom);
        if (avant == null) {
            RELEVES.put(nom, neuf);
            journal.accept("releve " + nom + " : " + neuf.size() + " blocs notés, " + verre + " de verre, " + eau + " d'eau, " + absents + " colonnes pas chargées");
            return;
        }
        int casses = 0, entrees = 0, autres = 0, vus = 0;
        List<String> dits = new ArrayList<>();
        Map<String, Integer> sortes = new TreeMap<>();   // ce qu'étaient les blocs changés
        for (Map.Entry<Long, BlockState> e : avant.entrySet()) {
            BlockState a = e.getValue(), b = neuf.get(e.getKey());
            if (b == null) continue;
            vus++;
            if (a == b) continue;
            sortes.merge(nom(a), 1, Integer::sum);
            boolean v = VERRE.matcher(nom(a)).find() && a.getBlock() != b.getBlock(), w = a.getFluidState().isEmpty() && !b.getFluidState().isEmpty();
            if (v) casses++;
            if (w) entrees++;
            if (!v && !w) autres++;
            if (dits.size() < 40) dits.add(BlockPos.of(e.getKey()).toShortString() + " " + nom(a) + " -> " + nom(b));
        }
        journal.accept("releve " + nom + " BILAN : " + vus + " blocs comparés, " + casses + " vitre(s) cassée(s), " + entrees + " bloc(s) d'eau entré(s), " + autres
            + " autre(s) changement(s)" + (sortes.isEmpty() ? "" : " ; ce qui était là : " + sortes) + (dits.isEmpty() ? "" : " : " + String.join(" | ", dits)));
        if (!o.has("garder")) RELEVES.put(nom, neuf);
    }

    // ------------------------------------------------------------------ messages montrés au joueur

    private static Object radioVue;
    private static String suiviVu = "", dialogueVu = "";

    /** Radio de Varga, suivi à droite de l'écran et page de dialogue d'un PNJ, dans le journal quand ils changent (lus chez HeraliZ Quêtes, sans dépendance). */
    static void ecouter(Consumer<String> journal) {
        try {
            Class<?> texte = Class.forName("fr.heraliz.quetes.Texte");
            java.lang.reflect.Method dire = Class.forName("fr.heraliz.quetes.client.TexteClient").getMethod("str", texte);
            java.lang.reflect.Field r = Class.forName("fr.heraliz.quetes.client.RadioVarga").getDeclaredField("radio");
            r.setAccessible(true);
            Object radio = r.get(null);
            if (radio != radioVue) {
                radioVue = radio;
                if (radio != null) journal.accept("radio< " + lire(radio, "nom", dire) + " : " + lire(radio, "texte", dire));
            }
            java.lang.reflect.Field f = Class.forName("fr.heraliz.quetes.client.HudQuetes").getDeclaredField("suivi");
            f.setAccessible(true);
            Object s = f.get(null);
            StringBuilder b = new StringBuilder(lire(s, "pnj", dire) + " | " + lire(s, "titre", dire));
            for (Object l : (List<?>) appel(s, "lignes")) {
                for (java.lang.reflect.RecordComponent k : l.getClass().getRecordComponents()) {
                    if (k.getType() == texte) b.append(" | ").append(dire.invoke(null, appel(l, k.getName())));
                }
            }
            String t = b.toString().replaceAll("[0-9][0-9 ,.]* ?k?m\\b", "N m");       // une distance qui change n'est pas un nouveau message
            if (!t.equals(suiviVu)) {
                suiviVu = t;
                journal.accept("suivi< " + t);
            }
            String dit = "";
            Screen e = Minecraft.getInstance().screen;
            if (e != null && e.getClass().getSimpleName().equals("EcranDialogue")) {
                StringBuilder c = new StringBuilder(String.valueOf(champ(e, "texte")));
                int n = 0;
                for (String o : reponses(e)) c.append(" [").append(++n).append("] ").append(o);
                dit = c.toString();
                if (!dit.equals(dialogueVu)) journal.accept("dialogue< " + dit);
            }
            dialogueVu = dit;
        } catch (ReflectiveOperationException | RuntimeException | LinkageError e) {
            // HeraliZ Quêtes absent ou changé : rien à dire
        }
    }

    private static Object champ(Object o, String nom) throws ReflectiveOperationException {
        java.lang.reflect.Field f = o.getClass().getDeclaredField(nom);
        f.setAccessible(true);
        return f.get(o);
    }

    /** Réponses proposées par un PNJ, dans l'ordre de leurs numéros. */
    private static List<String> reponses(Screen e) throws ReflectiveOperationException {
        java.lang.reflect.Method dire = Class.forName("fr.heraliz.quetes.client.TexteClient").getMethod("str", Class.forName("fr.heraliz.quetes.Texte"));
        List<String> l = new ArrayList<>();
        for (Object o : (List<?>) appel(champ(e, "d"), "options")) l.add(lire(o, "libelle", dire));
        return l;
    }

    /** {@code {"repondre": "visiter"}} : choisit la réponse d'un PNJ qui contient ce texte, avec la touche de son numéro. */
    static void repondre(Minecraft mc, String voulu, Consumer<String> journal) {
        Screen e = mc.screen;
        if (e == null || !e.getClass().getSimpleName().equals("EcranDialogue")) {
            journal.accept("repondre « " + voulu + " » : aucun dialogue ouvert");
            return;
        }
        try {
            List<String> l = reponses(e);
            for (int i = 0; i < l.size() && i < 9; i++) {
                if (!l.get(i).toLowerCase(Locale.ROOT).contains(voulu.toLowerCase(Locale.ROOT))) continue;
                e.keyPressed(49 + i, 0, 0);                         // texte encore en train de s'écrire : le premier appui le finit, le second choisit
                if (mc.screen == e) e.keyPressed(49 + i, 0, 0);
                journal.accept("repondre « " + l.get(i) + " »");
                return;
            }
            journal.accept("repondre « " + voulu + " » : pas proposé " + l);
        } catch (ReflectiveOperationException ex) {
            journal.accept("repondre impossible : " + ex);
        }
    }

    private static Object appel(Object o, String m) throws ReflectiveOperationException {
        java.lang.reflect.Method k = o.getClass().getDeclaredMethod(m);
        k.setAccessible(true);
        return k.invoke(o);
    }

    private static String lire(Object o, String m, java.lang.reflect.Method dire) throws ReflectiveOperationException {
        return String.valueOf(dire.invoke(null, appel(o, m)));
    }
}
