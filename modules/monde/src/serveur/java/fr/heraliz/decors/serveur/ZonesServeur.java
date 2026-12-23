package fr.heraliz.decors.serveur;

import com.google.gson.JsonParser;
import fr.heraliz.decors.HeralizDecors;
import fr.heraliz.decors.ambiance.Ambiance;
import fr.heraliz.decors.ambiance.ConfigZones;
import fr.heraliz.decors.ambiance.Zone;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.storage.LevelResource;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.registries.ForgeRegistries;

/**
 * Zones dangereuses (1.4.0), côté serveur. Les zones du monde (data/heraliz_zones.json, écrit par la map) : gaz,
 * radiation, froid. Chaque seconde, pour chaque joueur, une exposition qui monte quand il est dans une zone sans la
 * protection voulue (plus vite au cœur qu'en bordure) et redescend dehors ; selon l'exposition, des effets de plus en
 * plus durs, puis des dégâts :
 * <ul>
 *   <li>gaz (masque à gaz ou combinaison Hazmat de l'Armurerie) : nausée, poison, faiblesse, puis flétrissement ;</li>
 *   <li>radiation (Hazmat) : faim, faiblesse, effet « irradié » s'il existe (GeckoLib du serveur), dégâts magiques que
 *   l'Armurerie réduit selon la protection contre la radiation ;</li>
 *   <li>froid (combinaison arctique) : gel (le givre de Minecraft, que l'Armurerie annule pour les combinaisons).</li>
 * </ul>
 * Les objets qui protègent sont reconnus à leur identifiant (Armurerie), portés en armure, en main gauche ou dans un
 * emplacement Curios (lu par réflexion : rien à installer en plus). Le client reçoit l'exposition pour l'écran.
 * <p>Usure (1.12.0, demande du propriétaire du 23/10) : dans une zone, la pièce qui protège de CETTE zone perd 1 point de
 * durabilité toutes les N secondes (heraliz_decors-server.toml, section [usure]) ; à 1 point de la casse (barre vide),
 * elle est « usée » : elle ne protège plus de la zone (le joueur subit ses effets) tant qu'elle n'est pas réparée.
 * Elle n'est jamais détruite par cette usure. L'Armurerie lit la même règle (Protection.usee) pour ses filtres.
 * Commandes (op) : /zones info ; relues par /recharger du noyau (/recharger zones).
 */
@Mod.EventBusSubscriber(modid = HeralizDecors.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class ZonesServeur {
    private ZonesServeur() {}

    private static List<Zone> zones = new ArrayList<>();
    /** Boîte de chaque zone (même ordre), bordure comprise : {minX, maxX, minZ, maxZ}. Un joueur dehors n'y est pas du tout
     *  (01/11 : avant, chaque seconde, chaque joueur était mesuré contre chaque côté de chaque zone de la carte). */
    private static float[][] boites = new float[0][];
    private static final Map<UUID, float[]> EXPO = new HashMap<>();          // gaz, radiation, froid (secondes)
    private static final Map<UUID, int[]> USURE = new HashMap<>();           // gaz, radiation, froid (secondes portées)
    /** Dernière exposition envoyée à chaque joueur : on n'envoie plus rien tant qu'elle ne change pas (24/10). */
    private static final Map<UUID, Ambiance.Exposition> ENVOYEE = new HashMap<>();
    private static final Ambiance.Exposition AUCUNE = new Ambiance.Exposition(0f, 0f, 0f, false, false, false);

    // protections (identifiants, * = n'importe quelle fin) : section [protections] de heraliz_decors-server.toml (02/11,
    // audit mods-2 §21 ; avant écrites ici : une nouvelle tenue de l'Armurerie demandait un nouveau jar)

    @SubscribeEvent
    public static void demarrage(ServerStartedEvent e) {
        EXPO.clear();
        ENVOYEE.clear();
        charger(e.getServer());
    }

    static void charger(MinecraftServer srv) {
        Path f = srv.getWorldPath(LevelResource.ROOT).resolve("data").resolve("heraliz_zones.json");
        List<Zone> l = new ArrayList<>();
        if (Files.exists(f)) {
            try (Reader r = Files.newBufferedReader(f, StandardCharsets.UTF_8)) {
                l = Zone.lireJson(JsonParser.parseReader(r).getAsJsonObject());
            } catch (Exception ex) {
                HeralizDecors.LOG.error("Zones dangereuses illisibles ({})", f, ex);
            }
        }
        float[][] b = new float[l.size()][];
        for (int i = 0; i < b.length; i++) b[i] = boite(l.get(i));
        zones = l;
        boites = b;
        HeralizDecors.LOG.info("Zones dangereuses : {}", zones.size());
        Ambiance.CANAL.send(PacketDistributor.ALL.noArg(), new Ambiance.Zones(zones));
    }

    @SubscribeEvent
    public static void connexion(PlayerEvent.PlayerLoggedInEvent e) {
        if (e.getEntity() instanceof ServerPlayer sp) {
            Ambiance.CANAL.send(PacketDistributor.PLAYER.with(() -> sp), new Ambiance.Zones(zones));
        }
    }

    @SubscribeEvent
    public static void deconnexion(PlayerEvent.PlayerLoggedOutEvent e) {
        EXPO.remove(e.getEntity().getUUID());
        USURE.remove(e.getEntity().getUUID());
        ENVOYEE.remove(e.getEntity().getUUID());
    }

    /** Mort : l'exposition repart de zéro (avant, elle restait et le joueur était empoisonné dès son retour sur la carte). */
    @SubscribeEvent
    public static void reapparition(PlayerEvent.PlayerRespawnEvent e) {
        if (!e.isEndConquered()) EXPO.remove(e.getEntity().getUUID());
    }

    /**
     * 18/11 (quêtes de Varga : la boîte noire se trouve dans les caisses de la zone irradiée de Radio ; lu par réflexion par
     * heraliz_quetes) : niveau de la zone de ce genre (« gaz », « radiation », « froid ») en ce point de la carte, 0 dehors.
     */
    public static float niveauZone(String genre, double x, double y, double z) {
        List<Zone> zs = zones;
        float[][] bs = boites;
        float n = 0f;
        for (int i = 0; i < zs.size() && i < bs.length; i++) {
            float[] bo = bs[i];
            if (x < bo[0] || x > bo[1] || z < bo[2] || z > bo[3]) continue;
            Zone zo = zs.get(i);
            if (zo.genre().equals(genre)) n = Math.max(n, zo.niveau(x, y, z));
        }
        return n;
    }

    /**
     * 19/11 (audit ; lu par réflexion par heraliz_quetes au démarrage) : nombre de zones de ce genre (« gaz », « radiation »,
     * « froid ») sur la carte. 0 : une étape de quête qui en demande une (la boîte noire de Varga, dans la zone irradiée de
     * Radio) ne peut pas être finie.
     */
    public static int nombreZones(String genre) {
        int n = 0;
        for (Zone z : zones) if (z.genre().equals(genre)) n++;
        return n;
    }

    /** Envoie l'exposition au joueur seulement si elle a changé (avant : un paquet par joueur et par seconde, même à 0). */
    private static void envoyer(ServerPlayer p, Ambiance.Exposition x) {
        if (x.equals(ENVOYEE.get(p.getUUID()))) return;
        ENVOYEE.put(p.getUUID(), x);
        Ambiance.CANAL.send(PacketDistributor.PLAYER.with(() -> p), x);
    }

    @SubscribeEvent
    public static void tick(TickEvent.ServerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || zones.isEmpty()) return;
        MinecraftServer srv = e.getServer();
        if (srv.getTickCount() % 20 != 0) return;
        for (ServerPlayer p : srv.getPlayerList().getPlayers()) {
            if (p.isCreative() || p.isSpectator() || p.level() != srv.overworld()) {
                // hors de la carte (spawn, bases, matchs) ou staff : l'exposition est gardée telle quelle, mais l'écran du
                // joueur redevient clair (avant, le voile vert restait affiché au spawn après une mort dans le gaz)
                envoyer(p, AUCUNE);
                continue;
            }
            float g = 0, ra = 0, fr = 0;
            List<Zone> zs = zones;
            float[][] bs = boites;
            double px = p.getX(), pz = p.getZ();
            for (int i = 0; i < zs.size(); i++) {
                float[] bo = bs[i];
                if (px < bo[0] || px > bo[1] || pz < bo[2] || pz > bo[3]) continue;   // loin de la zone : niveau 0
                Zone z = zs.get(i);
                float n = z.niveau(px, p.getY(), pz);
                if (n <= 0) continue;
                switch (z.genre()) {
                    case "gaz" -> g = Math.max(g, n);
                    case "radiation" -> ra = Math.max(ra, n);
                    case "froid" -> fr = Math.max(fr, n);
                    default -> { }
                }
            }
            boolean[] us = new boolean[3];
            ItemStack sg = g > 0 ? protection(p, ConfigZones.PROTECTION_GAZ.get(), us, 0) : ItemStack.EMPTY;
            ItemStack sr = ra > 0 ? protection(p, ConfigZones.PROTECTION_RADIATION.get(), us, 1) : ItemStack.EMPTY;
            ItemStack sf = fr > 0 ? protection(p, ConfigZones.PROTECTION_FROID.get(), us, 2) : ItemStack.EMPTY;
            boolean pg = !sg.isEmpty(), pr = !sr.isEmpty(), pf = !sf.isEmpty();   // hors d'une zone : sans effet
            if (ConfigZones.USURE.get() && (g > 0 || ra > 0 || fr > 0)) {
                int[] t = USURE.computeIfAbsent(p.getUUID(), k -> new int[3]);
                user(p, sg, t, 0, ConfigZones.SECONDES_GAZ.get());
                user(p, sr, t, 1, ConfigZones.SECONDES_RADIATION.get());
                user(p, sf, t, 2, ConfigZones.SECONDES_FROID.get());
            }
            // pièce usée et rien d'autre pour protéger : rappel toutes les 15 s
            if ((us[0] && sg.isEmpty() || us[1] && sr.isEmpty() || us[2] && sf.isEmpty()) && srv.getTickCount() % 300 == 0) {
                p.displayClientMessage(Component.translatableWithFallback("heraliz_decors.zones.usee_rappel",
                        "Votre protection est usée : elle ne vous protège plus. Il faut la réparer."), true);
            }
            float[] ex = EXPO.computeIfAbsent(p.getUUID(), k -> new float[3]);
            ex[0] = avancer(ex[0], pg ? 0 : g);
            ex[1] = avancer(ex[1], pr ? 0 : ra);
            ex[2] = avancer(ex[2], pf ? 0 : fr);
            effetsGaz(p, ex[0]);
            effetsRadiation(p, ex[1]);
            effetsFroid(p, ex[2], fr > 0 && !pf);
            envoyer(p, new Ambiance.Exposition(
                    Math.min(1f, ex[0] / 60f), Math.min(1f, ex[1] / 60f), Math.min(1f, ex[2] / 60f), pg && g > 0, pr && ra > 0, pf && fr > 0));
        }
    }

    /**
     * Boîte de la zone, bordure comprise : hors d'elle, {@link Zone#niveau} rend 0 (dehors et à plus de {@code bord} blocs
     * du polygone, puisque plus loin que {@code bord} de la boîte du polygone dans un des deux sens).
     */
    private static float[] boite(Zone z) {
        float minX = Float.MAX_VALUE, maxX = -Float.MAX_VALUE, minZ = Float.MAX_VALUE, maxZ = -Float.MAX_VALUE;
        for (int i = 0; i < z.xs().length; i++) {
            minX = Math.min(minX, z.xs()[i]);
            maxX = Math.max(maxX, z.xs()[i]);
            minZ = Math.min(minZ, z.zs()[i]);
            maxZ = Math.max(maxZ, z.zs()[i]);
        }
        float m = Math.max(0f, z.bord()) + 1f;   // un bloc de marge (arrondis des flottants)
        return new float[]{minX - m, maxX + m, minZ - m, maxZ + m};
    }

    /** Une seconde de plus : l'exposition monte selon l'intensité (jusqu'à 120 s), redescend deux fois plus vite dehors. */
    private static float avancer(float e, float n) {
        return n > 0 ? Math.min(120f, e + 0.4f + n) : Math.max(0f, e - 2f);
    }

    private static void effet(ServerPlayer p, MobEffect m, int secondes, int niveau) {
        if (m == null) return;
        p.addEffect(new MobEffectInstance(m, secondes * 20, niveau, true, false, true));
    }

    private static void effetsGaz(ServerPlayer p, float e) {
        if (e < 3) return;
        effet(p, MobEffects.CONFUSION, 8, 0);
        if (e >= 10) effet(p, MobEffects.POISON, 3, e >= 30 ? 1 : 0);
        if (e >= 25) effet(p, MobEffects.WEAKNESS, 4, 0);
        if (e >= 45) effet(p, MobEffects.WITHER, 3, e >= 80 ? 1 : 0);
    }

    private static final ResourceLocation IRRADIE = new ResourceLocation("geckolib", "irradiated");

    private static void effetsRadiation(ServerPlayer p, float e) {
        if (e < 5) return;
        effet(p, MobEffects.HUNGER, 4, e >= 30 ? 1 : 0);
        if (e >= 15) effet(p, MobEffects.WEAKNESS, 4, 0);
        MobEffect irr = ForgeRegistries.MOB_EFFECTS.getValue(IRRADIE);
        if (irr != null) effet(p, irr, 4, e >= 60 ? 1 : 0);
        if (e >= 20) p.hurt(p.damageSources().magic(), e >= 60 ? 2.0f : 1.0f);   // l'Armurerie réduit selon la radiation
    }

    private static void effetsFroid(ServerPlayer p, float e, boolean dedans) {
        if (e < 8 || !dedans) return;
        int voulu = Math.min(p.getTicksRequiredToFreeze() + 40, (int) (e * 4));
        if (p.getTicksFrozen() < voulu) p.setTicksFrozen(Math.min(voulu, p.getTicksFrozen() + 60));
        if (e >= 40) effet(p, MobEffects.MOVEMENT_SLOWDOWN, 3, 0);
    }

    // ------------------------------------------------------------------------------------------------ protection
    private static final EquipmentSlot[] PORTES = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET,
            EquipmentSlot.OFFHAND};

    /** Vrai si une pièce portée (pas usée) protège de ce genre de zone. */
    static boolean protege(ServerPlayer p, List<? extends String> ids) {
        return !protection(p, ids, new boolean[3], 0).isEmpty();
    }

    /**
     * Masque à gaz ou combinaison Hazmat porté et pas usé (liste « gaz » des réglages). Lu aussi par le nuage de la frappe au
     * gaz (23/12, EffectCloudEntityServeur) : même règle que les zones de gaz de la carte.
     */
    public static boolean protegeDuGaz(ServerPlayer p) {
        return protege(p, ConfigZones.PROTECTION_GAZ.get());
    }

    /**
     * Pièce portée qui protège de ce genre de zone et n'est pas usée (la vraie pile, modifiable), sinon EMPTY ;
     * usee[i] passe à vrai si une pièce de ce genre est portée mais usée.
     */
    static ItemStack protection(ServerPlayer p, List<? extends String> ids, boolean[] usee, int i) {
        for (EquipmentSlot s : PORTES) {
            ItemStack st = p.getItemBySlot(s);
            if (!correspond(st, ids)) continue;
            if (!usee(st)) return st;
            usee[i] = true;
        }
        for (ItemStack st : curios(p)) {
            if (!correspond(st, ids)) continue;
            if (!usee(st)) return st;
            usee[i] = true;
        }
        return ItemStack.EMPTY;
    }

    /** Usée : à 1 point de la casse (barre vide). Même règle que fr.heraliz.armory.armor.Protection.usee. */
    public static boolean usee(ItemStack st) {
        return st.isDamageableItem() && st.getDamageValue() >= st.getMaxDamage() - 1;
    }

    /** Une seconde de port dans la zone ; toutes les « secondes » secondes, 1 point de durabilité en moins, jamais cassée. */
    private static void user(ServerPlayer p, ItemStack st, int[] t, int i, int secondes) {
        if (st.isEmpty() || !st.isDamageableItem()) return;
        if (++t[i] < secondes) return;
        t[i] = 0;
        if (st.getDamageValue() < st.getMaxDamage() - 2) {
            st.hurtAndBreak(1, p, x -> { });   // il reste au moins 2 points : jamais cassée ici
        } else {
            st.setDamageValue(st.getMaxDamage() - 1);   // dernier point posé directement, sans passer par la casse
        }
        if (usee(st)) {
            p.displayClientMessage(Component.translatableWithFallback("heraliz_decors.zones.usee",
                    "%s est usé(e) : ne protège plus de cette zone. Il faut le (la) réparer.", fr.heraliz.noyau.api.NomsObjets.nom(st)), true);
        }
    }

    private static boolean correspond(ItemStack st, List<? extends String> ids) {
        if (st == null || st.isEmpty()) return false;
        ResourceLocation k = ForgeRegistries.ITEMS.getKey(st.getItem());
        if (k == null) return false;
        return motifs(ids).correspond(k.toString());
    }

    /**
     * Motifs d'une liste du réglage [protections] : identifiants exacts, et motifs avec « * » (n'importe quelle suite de
     * caractères ; tout le reste est pris tel quel, point compris). 15/11 (audit monde B3) : compilés une fois par liste
     * et gardés jusqu'à la relecture du réglage (Forge rend alors une nouvelle liste) ; avant, chaque motif était recompilé
     * à chaque contrôle (chaque seconde, pour chaque joueur dans une zone et chaque pièce portée), et un point dans un
     * motif ne pouvait jamais correspondre (« . » devenait « \\. »).
     */
    private record Motifs(java.util.Set<String> exacts, java.util.regex.Pattern[] jokers) {
        boolean correspond(String id) {
            if (exacts.contains(id)) return true;
            for (java.util.regex.Pattern p : jokers) {
                if (p.matcher(id).matches()) return true;
            }
            return false;
        }
    }

    /** Motifs compilés, par liste du réglage (même objet tant que le réglage n'est pas relu ; fil serveur seulement). */
    private static final Map<List<? extends String>, Motifs> MOTIFS = new java.util.IdentityHashMap<>();

    private static Motifs motifs(List<? extends String> ids) {
        Motifs m = MOTIFS.get(ids);
        if (m != null) return m;
        if (MOTIFS.size() >= 12) MOTIFS.clear();                         // réglage relu : les anciennes listes partent
        java.util.Set<String> exacts = new java.util.HashSet<>();
        List<java.util.regex.Pattern> jokers = new ArrayList<>();
        for (String s : ids) {
            if (s.indexOf('*') < 0) exacts.add(s);
            else jokers.add(joker(s));
        }
        m = new Motifs(exacts, jokers.toArray(new java.util.regex.Pattern[0]));
        MOTIFS.put(ids, m);
        return m;
    }

    /** « mod:masque_* » : les morceaux entre les « * » pris tels quels (Pattern.quote), chaque « * » = n'importe quelle suite. */
    static java.util.regex.Pattern joker(String motif) {
        StringBuilder re = new StringBuilder();
        int debut = 0;
        for (int i = motif.indexOf('*'); i >= 0; i = motif.indexOf('*', debut)) {
            if (i > debut) re.append(java.util.regex.Pattern.quote(motif.substring(debut, i)));
            re.append(".*");
            debut = i + 1;
        }
        if (debut < motif.length()) re.append(java.util.regex.Pattern.quote(motif.substring(debut)));
        return java.util.regex.Pattern.compile(re.toString());
    }

    /** Objets portés dans les emplacements Curios (par réflexion : Curios n'est pas une dépendance de compilation). */
    private static List<ItemStack> curios(ServerPlayer p) {
        List<ItemStack> out = new ArrayList<>();
        try {
            Class<?> api = Class.forName("top.theillusivec4.curios.api.CuriosApi");
            Object lazy = api.getMethod("getCuriosInventory", net.minecraft.world.entity.LivingEntity.class).invoke(null, p);
            Object h = lazy.getClass().getMethod("orElse", Object.class).invoke(lazy, (Object) null);
            if (h == null) return out;
            Object inv = h.getClass().getMethod("getEquippedCurios").invoke(h);
            int n = (int) inv.getClass().getMethod("getSlots").invoke(inv);
            var get = inv.getClass().getMethod("getStackInSlot", int.class);
            for (int i = 0; i < n; i++) out.add((ItemStack) get.invoke(inv, i));
        } catch (Throwable ignore) {
            // pas de Curios (ou autre version) : seules l'armure et la main gauche comptent
        }
        return out;
    }

    @SubscribeEvent
    public static void commandes(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("zones").requires(s -> s.hasPermission(2))
                .then(Commands.literal("info").executes(c -> {
                    // noms et genres des zones : ceux du fichier de la map (data/heraliz_zones.json), tels quels
                    StringBuilder b = new StringBuilder();
                    for (Zone z : zones) b.append("\n - ").append(z.nom()).append(" (").append(z.genre()).append(")");
                    Component t = Component.translatableWithFallback("heraliz_decors.zones.info", "Zones dangereuses : %s",
                            String.valueOf(zones.size())).append(b.toString());
                    c.getSource().sendSuccess(() -> t, false);
                    return 1;
                })));
        // 02/11 (audit point 36) : plus de « /zones recharger » ; /recharger (noyau) relit les zones (/recharger zones)
        fr.heraliz.noyau.api.Rechargements.ajouter("zones", s -> {
            charger(s.getServer());
            s.sendSuccess(() -> Component.translatableWithFallback("heraliz_decors.zones.rechargees", "Zones rechargées : %s",
                    String.valueOf(zones.size())), true);
            return 1;
        });
    }
}
