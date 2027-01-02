package fr.heraliz.loot;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import fr.heraliz.noyau.api.SystemeBases;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import javax.annotation.Nullable;
import net.minecraft.nbt.TagParser;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.network.chat.TextColor;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimpleJsonResourceReloadListener;
import net.minecraft.util.RandomSource;
import net.minecraft.util.profiling.ProfilerFiller;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.registries.ForgeRegistries;

/**
 * Tables de loot (pack de données : {@code data/<ns>/coffres/<nom>.json}).
 * <ul><li>Coffre T7 : la table portant son nom (ex. t7_coffre_fort), sinon « t7 ».</li>
 * <li>Conteneur T1 à T6 et familles (rotation, {@link RotationLoot}) : la table portant son nom exact, sinon celle de
 * son préfixe (t2, nourriture3...), sinon celle de sa famille (nourriture, soins, munitions). Le chiffre du préfixe est
 * le niveau du conteneur : « niveaux » peut donner un nombre de cases par niveau.</li></ul>
 * Format :
 * <pre>{ "emplacements": [6, 10],
 *   "niveaux": { "1": [1, 2], "2": [2, 3] },                       (facultatif)
 *   "objets": [ { "item": "minecraft:diamond", "nombre": [1, 3], "poids": 20, "rarete": "rare",
 *                 "nom": "facultatif", "nbt": "{facultatif}" } ] }</pre>
 * « rarete » est facultatif : sans elle, l'objet reste ordinaire (pas de marque, il s'empile avec les autres). Un objet
 * d'un mod absent est ignoré (journal en DEBUG) ; un objet inconnu d'un mod présent est signalé (WARN).
 * « si » (facultatif, 02/01) : « terrains » ou « rust », l'objet n'est dans la table que si ce système de bases tourne
 * ({@link SystemeBases}) ; sinon il en est retiré à la lecture, comme s'il n'était pas écrit.
 */
public final class TablesCoffres extends SimpleJsonResourceReloadListener {
    private static final Gson GSON = new GsonBuilder().create();
    static final Map<String, Table> TABLES = new HashMap<>();

    /**
     * Une ligne d'une table. {@code suite} (clé « suite » des tables, 26/10) : chance de chaque exemplaire en plus du
     * minimum (on ajoute 1 tant que le tirage passe, jusqu'au maximum : 0,12 = 12 % d'en avoir 2, 1,4 % d'en avoir 3) ;
     * négatif = quantité tirée au hasard entre min et max, toutes également probables. {@code cat} (clé « _cat », 24/12) :
     * sorte d'objet (nourriture, armes…), pour les meubles à thème ({@link ThemesLoot}).
     */
    record Entree(Item item, int min, int max, int poids, @Nullable Rarete rarete, String nom, String nbt, double suite, @Nullable String cat) {
        /** Le même objet avec un autre poids. */
        Entree poids(int autre) {
            return new Entree(item, min, max, autre, rarete, nom, nbt, suite, cat);
        }
    }

    /**
     * {@code poidsCases} : poids du nombre d'objets (indice = nombre), null : nombre au hasard entre min et max.
     * {@code beta} : poids des objets avec le loot de la bêta, calculés au premier tirage ({@link LootBeta}).
     */
    record Table(int min, int max, Map<Integer, int[]> niveaux, List<Entree> objets, @Nullable int[] poidsCases,
                 LootBeta.Cache beta) {}

    /** Table choisie pour un conteneur (id de la table), avec le nombre de cases à remplir. */
    record Choix(String id, Table table, int min, int max) {}

    public TablesCoffres() {
        super(GSON, "coffres");
    }

    /** Tables du pack de données (jar), gardées pour les relire avec les fichiers de config sans tout recharger. */
    private static Map<ResourceLocation, JsonElement> DU_JAR = Map.of();

    /**
     * Dossier des tables modifiables sans redémarrer (24/10) : {@code config/heraliz_loot/coffres/<nom>.json} remplace la
     * table du même nom du jar. Écrit par {@code outils/loot_armes.py} (dépôt : {@code serveur/config/heraliz_loot/coffres/}).
     */
    static java.nio.file.Path dossierConfig() {
        return net.minecraftforge.fml.loading.FMLPaths.CONFIGDIR.get().resolve("heraliz_loot").resolve("coffres");
    }

    @Override
    protected void apply(Map<ResourceLocation, JsonElement> fichiers, ResourceManager rm, ProfilerFiller pf) {
        DU_JAR = Map.copyOf(fichiers);
        charger();
    }

    /** Système de bases pour lequel les tables ont été lues. */
    private static boolean terrains;

    /** Les données sont lues avant le réglage du système de bases : tables relues s'il n'est pas celui qu'on croyait. */
    static void demarrage(net.minecraftforge.event.server.ServerAboutToStartEvent e) {
        if (SystemeBases.terrains() != terrains) charger();
    }

    /** Relit les tables du dossier de config par-dessus celles du jar ({@code /recharger loot}) ; nombre de tables. */
    static int charger() {
        Map<ResourceLocation, JsonElement> fichiers = new HashMap<>(DU_JAR);
        int remplacees = 0;
        java.nio.file.Path d = dossierConfig();
        if (java.nio.file.Files.isDirectory(d)) {
            try (java.util.stream.Stream<java.nio.file.Path> s = java.nio.file.Files.list(d)) {
                for (java.nio.file.Path p : s.filter(x -> x.getFileName().toString().endsWith(".json")).toList()) {
                    String nom = p.getFileName().toString();
                    try {
                        fichiers.put(new ResourceLocation(HeralizLoot.MODID, nom.substring(0, nom.length() - 5)),
                                com.google.gson.JsonParser.parseString(java.nio.file.Files.readString(p, java.nio.charset.StandardCharsets.UTF_8)));
                        remplacees++;
                    } catch (Exception ex) {
                        HeralizLoot.LOG.error("Table de coffre {} (config) illisible : celle du jar est gardée", nom, ex);
                    }
                }
            } catch (java.io.IOException ex) {
                HeralizLoot.LOG.error("Dossier {} illisible", d, ex);
            }
        }
        if (remplacees > 0) HeralizLoot.LOG.info("{} table(s) de loot prise(s) dans {}", remplacees, d);
        TABLES.clear();
        terrains = SystemeBases.terrains();
        int[] absents = {0};
        fichiers.forEach((id, json) -> {
            try {
                JsonObject o = json.getAsJsonObject();
                JsonArray e = o.getAsJsonArray("emplacements");
                Map<Integer, int[]> niveaux = new HashMap<>();
                if (o.has("niveaux")) {
                    for (Map.Entry<String, JsonElement> n : o.getAsJsonObject("niveaux").entrySet()) {
                        JsonArray a = n.getValue().getAsJsonArray();
                        niveaux.put(Integer.parseInt(n.getKey().trim()), new int[]{a.get(0).getAsInt(), a.get(1).getAsInt()});
                    }
                }
                List<Entree> l = new ArrayList<>();
                for (JsonElement x : o.getAsJsonArray("objets")) {
                    JsonObject j = x.getAsJsonObject();
                    if (j.has("si") && !SystemeBases.permis(j.get("si").getAsString())) continue;
                    String cle = j.get("item").getAsString();
                    ResourceLocation rl = ResourceLocation.tryParse(cle);
                    // le registre des objets a une valeur par défaut (air) : un id inconnu se teste avec containsKey
                    Item it = rl == null || !ForgeRegistries.ITEMS.containsKey(rl) ? null : ForgeRegistries.ITEMS.getValue(rl);
                    if (it == null) {
                        if (rl != null && !ModList.get().isLoaded(rl.getNamespace())) {
                            absents[0]++;
                            HeralizLoot.LOG.debug("Table {} : {} ignoré (mod {} absent)", id, cle, rl.getNamespace());
                        } else {
                            HeralizLoot.LOG.warn("Table {} : objet inconnu {}", id, cle);
                        }
                        continue;
                    }
                    JsonArray n = j.has("nombre") ? j.getAsJsonArray("nombre") : null;
                    int min = Math.max(1, n == null ? 1 : n.get(0).getAsInt());
                    int max = Math.max(min, n == null ? 1 : n.get(1).getAsInt());
                    l.add(new Entree(it, min, max, j.has("poids") ? Math.max(0, j.get("poids").getAsInt()) : 10,
                            j.has("rarete") ? Rarete.de(j.get("rarete").getAsString()) : null,
                            j.has("nom") ? j.get("nom").getAsString() : null, j.has("nbt") ? j.get("nbt").getAsString() : null,
                            j.has("suite") ? Math.max(0, Math.min(0.95, j.get("suite").getAsDouble())) : -1,
                            j.has("_cat") ? j.get("_cat").getAsString() : null));
                }
                int[] poids = null;
                if (o.has("cases_poids")) {
                    JsonObject cp = o.getAsJsonObject("cases_poids");
                    int haut = 0;
                    for (String k : cp.keySet()) haut = Math.max(haut, Integer.parseInt(k.trim()));
                    poids = new int[haut + 1];
                    for (Map.Entry<String, JsonElement> c : cp.entrySet()) {
                        int n = Integer.parseInt(c.getKey().trim());
                        if (n >= 1) poids[n] = Math.max(0, c.getValue().getAsInt());
                    }
                }
                TABLES.put(id.getPath(), new Table(e.get(0).getAsInt(), e.get(1).getAsInt(), niveaux, l, poids, new LootBeta.Cache()));
            } catch (Exception ex) {
                HeralizLoot.LOG.error("Table de coffre {} illisible", id, ex);
            }
        });
        HeralizLoot.LOG.info("{} tables de loot{}", TABLES.size(), absents[0] > 0 ? " (" + absents[0] + " objets de mods absents ignorés)" : "");
        LootBeta.invalider();
        // contenu logique des meubles (config/heraliz_loot/themes.json), relu avec les tables (24/12)
        ThemesLoot.charger();
        // règles du butin des zombies (config/heraliz_loot/zombies.json), relues avec les tables (26/10)
        ButinZombies.charger();
        return TABLES.size();
    }

    static Table table(String nom) {
        Table t = TABLES.get(nom);
        if (t == null && nom.startsWith("t7")) {
            t = TABLES.get("t7");
        }
        return t;
    }

    /**
     * Table d'un conteneur de la rotation (t2_frigo, nourriture3_loot_nourriture_1...) : nom exact, puis préfixe (t2,
     * nourriture3), puis famille (nourriture). Null si aucune table ne convient.
     */
    @Nullable
    static Choix pourConteneur(String nom) {
        int i = nom.indexOf('_');
        String prefixe = i > 0 ? nom.substring(0, i) : nom;
        int j = prefixe.length();
        while (j > 0 && Character.isDigit(prefixe.charAt(j - 1))) j--;
        String famille = prefixe.substring(0, j);
        int niveau = 1;
        try {
            if (j < prefixe.length()) niveau = Integer.parseInt(prefixe.substring(j));
        } catch (NumberFormatException ignore) {
            // chiffre trop long : niveau 1
        }
        String id = nom;
        Table t = TABLES.get(id);
        if (t == null) t = TABLES.get(id = prefixe);
        if (t == null && famille.length() > 1) t = TABLES.get(id = famille);
        if (t == null) return null;
        // table générale d'un niveau (t1 à t6) : parts des sortes d'objets selon le meuble (24/12)
        if (id.equals(prefixe) && famille.equals("t")) t = ThemesLoot.de(nom, id, t);
        int[] n = t.niveaux().get(niveau);
        return n != null ? new Choix(id, t, n[0], n[1]) : new Choix(id, t, t.min(), t.max());
    }

    /**
     * Nombre d'objets d'un conteneur : tiré avec les poids « cases_poids » de la table s'il y en a (23/10), sinon au
     * hasard entre min et max ; puis la quantité du loot de la bêta (03/11, {@link LootBeta#nombre}).
     */
    static int nombre(Table t, int min, int max, RandomSource r) {
        return LootBeta.nombre(nombreTable(t, min, max, r), r);
    }

    private static int nombreTable(Table t, int min, int max, RandomSource r) {
        int[] p = t.poidsCases();
        if (p != null) {
            int total = 0;
            for (int w : p) total += w;
            if (total > 0) {
                int x = r.nextInt(total);
                for (int n = 1; n < p.length; n++) {
                    x -= p[n];
                    if (x < 0) return n;
                }
            }
        }
        return min + r.nextInt(Math.max(1, max - min + 1));
    }

    /** Tire un objet de la table (poids) ; si l'entrée a une rareté, elle est inscrite dessus. */
    static ItemStack tirer(Table t, RandomSource r) {
        return tirer(t, r, 0);
    }

    /**
     * Tire un objet avec un bonus de loot ({@link BonusLoot}, en %) : l'objet a ce pourcentage de chances d'être tiré une
     * seconde fois, on garde le plus rare des deux (rareté inscrite, sinon le plus petit poids) ; sa quantité est
     * augmentée d'autant (arrondi au hasard : +10 % sur 5 balles = 6 une fois sur deux).
     */
    static ItemStack tirer(Table t, RandomSource r, int bonus) {
        Entree e = entree(t, r);
        if (e == null) return ItemStack.EMPTY;
        if (bonus > 0 && r.nextInt(100) < bonus) {
            Entree autre = entree(t, r);
            if (autre != null && plusRare(autre, e)) e = autre;
        }
        return objet(e, r, bonus);
    }

    /**
     * Comme {@link #tirer(Table, RandomSource, int)}, mais sans doublon dans un même conteneur (choix du propriétaire,
     * 22/10) : jamais deux fois le même objet, sauf les munitions ; un seul sac à dos, une seule grenade. Un objet déjà sorti ({@code deja}) est retiré (jusqu'à 20 fois),
     * sinon la case reste vide.
     */
    static ItemStack tirerUnique(Table t, RandomSource r, int bonus, java.util.Set<String> deja) {
        ItemStack st = tirer(t, r, bonus);
        for (int i = 0; deja.contains(cleUnique(st)) && i < 20; i++) st = tirer(t, r, bonus);
        String k = cleUnique(st);
        if (deja.contains(k)) return ItemStack.EMPTY;
        if (k != null) deja.add(k);
        return st;
    }

    /**
     * Balles au plus par case, bonus de loot compris (22/10 : 15 ; 26/10, demande du propriétaire : plus de munitions, 40) :
     * réglage balles_max de [quantites], heraliz_loot-server.toml (02/11, audit mods-2 §21 ; avant écrit ici).
     */
    static int maxBalles() {
        return ConfigLoot.ballesMax();
    }

    /**
     * Comme {@link #tirerUnique}, mais jamais une case vide (« minecraft:air » des tables) : sert à la première case
     * d'un conteneur, pour qu'un conteneur rempli ne soit jamais vide (22/10).
     */
    static ItemStack tirerPlein(Table t, RandomSource r, int bonus, java.util.Set<String> deja) {
        ItemStack st = ItemStack.EMPTY;
        for (int i = 0; st.isEmpty() && i < 20; i++) st = tirerUnique(t, r, bonus, deja);
        return st;
    }

    /** Munitions TaCZ (balles et boîtes) : seuls objets qui peuvent sortir en quantité et plusieurs fois. */
    static boolean munition(Item item) {
        net.minecraft.resources.ResourceLocation id = net.minecraftforge.registries.ForgeRegistries.ITEMS.getKey(item);
        return id != null && id.getNamespace().equals("tacz") && (id.getPath().equals("ammo") || id.getPath().equals("ammo_box"));
    }

    /** Clé d'un objet limité à un par conteneur (null : pas de limite, munitions). */
    @Nullable
    static String cleUnique(ItemStack st) {
        if (st.isEmpty() || munition(st.getItem())) return null;
        net.minecraft.resources.ResourceLocation id = net.minecraftforge.registries.ForgeRegistries.ITEMS.getKey(st.getItem());
        if (id == null) return null;
        if (id.getNamespace().equals("backpacked")) return "sac";
        if (id.toString().equals("heralisz_tactical:throwable")) return "grenade"; // une seule grenade, toutes sortes
        // même objet = même identifiant et même NBT (arme, accessoire, soin...), sans la rareté, l'état de la
        // nourriture ni le nom affiché, qui ne changent pas l'objet
        net.minecraft.nbt.CompoundTag tag = st.getTag() == null ? null : st.getTag().copy();
        if (tag != null) {
            tag.remove(Rarete.CLE);
            tag.remove("FoodState");
            tag.remove("display");
        }
        return id + (tag == null || tag.isEmpty() ? "" : tag.toString());
    }

    @Nullable
    private static Entree entree(Table t, RandomSource r) {
        // loot de la bêta (03/11) : poids recalculés une fois par table (raretés hautes plus fréquentes, LootBeta)
        LootBeta.Poids p = LootBeta.poids(t);
        if (p != null) {
            if (p.total() <= 0) return null;
            double k = r.nextDouble() * p.total();
            double[] w = p.poids();
            for (int i = 0; i < w.length; i++) {
                k -= w[i];
                if (k < 0) return t.objets().get(i);
            }
            // arrondi des doubles : le dernier objet qui a un poids
            for (int i = w.length - 1; i >= 0; i--) if (w[i] > 0) return t.objets().get(i);
            return null;
        }
        int total = t.objets().stream().mapToInt(Entree::poids).sum();
        if (total <= 0) return null;
        int k = r.nextInt(total);
        for (Entree e : t.objets()) {
            k -= e.poids();
            if (k < 0) return e;
        }
        return null;
    }

    /** a est-elle plus rare que b ? La rareté inscrite d'abord (coffres T7), sinon le poids le plus petit. */
    private static boolean plusRare(Entree a, Entree b) {
        int ra = a.rarete() == null ? -1 : a.rarete().ordinal(), rb = b.rarete() == null ? -1 : b.rarete().ordinal();
        return ra != rb ? ra > rb : a.poids() < b.poids();
    }

    private static ItemStack objet(Entree e, RandomSource r, int bonus) {
        int n;
        if (e.suite() >= 0) {
            n = e.min();
            while (n < e.max() && r.nextDouble() < e.suite()) n++;
        } else {
            n = e.min() + r.nextInt(e.max() - e.min() + 1);
        }
        // 26/10 (demande du propriétaire : « trop d'objets à l'unité, une balle, une ferraille ») : la quantité « nombre »
        // des tables compte pour tout objet (avant le 26/10 : un seul exemplaire, sauf les munitions) ; le bonus de loot
        // monte la quantité de tout objet tiré en plusieurs exemplaires
        if (bonus > 0 && e.max() > 1) {
            double x = n * (1.0 + bonus / 100.0);
            n = (int) x;
            if (r.nextDouble() < x - n) n++;
        }
        if (munition(e.item())) n = Math.min(n, maxBalles());
        ItemStack st = new ItemStack(e.item(), n);
        if (e.nbt() != null) {
            try {
                st.setTag(TagParser.parseTag(e.nbt()));
            } catch (Exception ex) {
                HeralizLoot.LOG.warn("NBT illisible pour {} : {}", e.item(), e.nbt());
            }
        }
        // pile maximale selon la pile (NBT compris) : munitions TaCZ, soins et grenades data-driven
        st.setCount(Math.min(n, Math.max(1, st.getMaxStackSize())));
        Rarete ra = e.rarete();
        if (e.nom() != null) {
            Style s = Style.EMPTY.withItalic(false);
            st.setHoverName(Component.literal(e.nom()).setStyle(ra != null ? s.withColor(TextColor.fromRgb(ra.couleur)) : s));
        }
        if (ra != null) st.getOrCreateTag().putString(Rarete.CLE, ra.id);
        // nourriture ArkaniaZ : état (bon, pourri, périmé) fixé ici, sinon il change à chaque renvoi au joueur
        EtatNourriture.fixer(st, r);
        return st;
    }
}
