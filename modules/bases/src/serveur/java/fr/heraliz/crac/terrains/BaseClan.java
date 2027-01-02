package fr.heraliz.crac.terrains;

import fr.heraliz.crac.Crac;
import fr.heraliz.crac.data.SafeSavedData;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.MinecraftServer;
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;

/**
 * La base d'un clan : tout ce qu'il a payé (maison, contour, dépendances, meubles et leur contenu, fusibles, alarmes). Un fichier par clan ({@code data/crac_terrain_<clan>.dat} du monde principal), indépendant du terrain occupé :
 * déménager ne change que {@link TerrainsDonnees}. Le monde n'est que l'image de cet état ({@link Travaux}).
 */
public final class BaseClan extends SafeSavedData {
    /** Places et boîtiers sont nommés par leur bâtiment : maison, contour, gauche, droite. */
    public static final String MAISON = "maison", CONTOUR = "contour";
    public static final String[] COTES = {"gauche", "droite"};

    /** 0 : jamais eu de terrain ; sinon 1 à 3. */
    int maison;
    /** 0 : aucun ; sinon le niveau de l'article. */
    int contour;
    final Article[] dependances = new Article[2];
    /** « bâtiment:place » -> meuble. */
    final Map<String, Meuble> meubles = new LinkedHashMap<>();
    /** Filet de sécurité, jamais montré : meubles (pleins) restés sans place après un changement de dessin ; reposés dès qu'une place se libère. */
    final List<Meuble> reserve = new ArrayList<>();
    final Map<String, Boitier> boitiers = new LinkedHashMap<>();
    /** « bâtiment:fenêtre » -> 1 store levé, 2 battant ouvert aussi ; absente : fermée ({@link FenetreBlock.Etat}). */
    final Map<String, Integer> fenetres = new LinkedHashMap<>();
    /** Bâtiments au boîtier forcé (lot 2) : leurs fenêtres laissent passer. */
    final Set<String> forces = new java.util.HashSet<>();
    /** Bâtiment -> son alarme (1 sirène, 2 prévient le chef, 3 prévient tout le clan) ; absente : aucune. */
    final Map<String, Integer> alarmes = new LinkedHashMap<>();
    /** Bâtiment -> raid en cours, fermeture à venir ou repos ({@link RaidsTerrain}). */
    final Map<String, Raid> raids = new LinkedHashMap<>();
    /** Dernière fois qu'un membre du clan s'est déconnecté (ms). */
    long vuLe;
    /** Files de la fonderie ({@link Fonderie}) ; null : libre. */
    final Fonderie.File[] fonte = new Fonderie.File[Fonderie.FILES];
    /** Prochain loyer (ms ; 0 : pas encore compté) et loyers refusés de suite. */
    long loyerLe;
    int loyerRetards;
    /** Le cœur du clan attend avec la base (terrain quitté) : il revient avec le prochain terrain. */
    boolean coeurGarde;

    /** Ce que le raid d'un bâtiment doit retenir d'un arrêt du serveur à l'autre (heures en ms). */
    static final class Raid {
        /** Défense à passer, et ce qu'en ont déjà retiré les décodeurs ; {@code total} 0 : pas de raid en cours. */
        int total, passes;
        /** La défense comptait double : clan absent. */
        boolean absent;
        long dernier;
        /** Bâtiment forcé : quand il se referme, et les meubles à clé déjà ouverts au passe-partout. */
        long fin;
        final Set<String> crochetes = new java.util.LinkedHashSet<>();
        /** Pas de nouveau raid avant. */
        long repos;

        int reste() {
            return Math.max(0, this.total - this.passes);
        }

        private CompoundTag ecrire() {
            CompoundTag t = new CompoundTag();
            t.putInt("Total", this.total);
            t.putInt("Passes", this.passes);
            t.putBoolean("Absent", this.absent);
            t.putLong("Dernier", this.dernier);
            t.putLong("Fin", this.fin);
            t.putLong("Repos", this.repos);
            ListTag l = new ListTag();
            this.crochetes.forEach(x -> l.add(StringTag.valueOf(x)));
            t.put("Crochetes", l);
            return t;
        }

        private static Raid lire(CompoundTag t) {
            Raid r = new Raid();
            r.total = Math.max(0, t.getInt("Total"));
            r.passes = Math.max(0, t.getInt("Passes"));
            r.absent = t.getBoolean("Absent");
            r.dernier = t.getLong("Dernier");
            r.fin = t.getLong("Fin");
            r.repos = t.getLong("Repos");
            ListTag l = t.getList("Crochetes", Tag.TAG_STRING);
            for (int i = 0; i < l.size(); i++) {
                r.crochetes.add(l.getString(i));
            }
            return r;
        }
    }

    private final List<CompoundTag> illisibles = new ArrayList<>();

    public static String id(UUID clan) {
        return "crac_terrain_" + clan;
    }

    public static BaseClan get(MinecraftServer server, UUID clan) {
        return server.overworld().getDataStorage().computeIfAbsent(BaseClan::load,
            () -> SafeSavedData.fresh(server.overworld(), id(clan), new BaseClan()), id(clan));
    }

    /** Écrit tout de suite (après un achat, à la fermeture d'un meuble). */
    void ecrireMaintenant(MinecraftServer server, UUID clan) {
        this.setDirty();
        this.sauverMaintenant(SafeSavedData.dataFile(server.overworld(), id(clan)).toFile());
    }

    /** Clan dissous ou remise à zéro : plus rien (l'appelant garde une copie du fichier). */
    void vider() {
        this.maison = this.contour = this.loyerRetards = 0;
        this.loyerLe = 0;
        this.coeurGarde = false;
        this.alarmes.clear();
        this.dependances[0] = this.dependances[1] = null;
        this.meubles.clear();
        this.reserve.clear();
        this.boitiers.clear();
        this.fenetres.clear();
        this.forces.clear();
        this.raids.clear();
        java.util.Arrays.fill(this.fonte, null);
        this.illisibles.clear();
        this.setDirty();
    }

    public int maison() {
        return this.maison;
    }

    public int contour() {
        return this.contour;
    }

    @Nullable
    public Article dependance(int cote) {
        return this.dependances[cote];
    }

    @Nullable
    public Meuble meuble(String place) {
        return this.meubles.get(place);
    }

    /** L'article bâti à cet endroit (« maison », « contour », « gauche », « droite »), ou null. */
    @Nullable
    public Article batiment(String ou) {
        return switch (ou) {
            case MAISON -> Article.de(Article.Genre.MAISON, this.maison);
            case CONTOUR -> Article.de(Article.Genre.CONTOUR, this.contour);
            case "gauche" -> this.dependances[0];
            case "droite" -> this.dependances[1];
            default -> null;
        };
    }

    /** Le boîtier de ce bâtiment, à sa taille d'aujourd'hui ; null s'il n'en a pas. */
    @Nullable
    public Boitier boitier(String ou) {
        Article a = this.batiment(ou);
        int n = a == null ? 0 : PrixTerrains.get().defense(a.id).cases();
        Boitier b = this.boitiers.get(ou);
        if (n == 0 && (b == null || b.bons() + b.grilles() == 0)) {
            return null;
        }
        if (b == null) {
            b = new Boitier(n);
            this.boitiers.put(ou, b);
        } else if (b.taille() < n) {
            b.cases = java.util.Arrays.copyOf(b.cases, n);
        }
        return b;   // réglage baissé : les cases en trop restent lisibles, rien ne se perd
    }

    FenetreBlock.Etat fenetre(PlanTerrain.Fenetre f) {
        return this.forces.contains(f.ou()) ? FenetreBlock.Etat.FORCEE : FenetreBlock.Etat.values()[borne(this.fenetres.getOrDefault(f.cle(), 0), 2)];
    }

    /** Défense d'un bâtiment : sa base et ses fusibles bons. */
    public int defense(String ou) {
        Article a = this.batiment(ou);
        if (a == null) {
            return 0;
        }
        Boitier b = this.boitier(ou);
        return PrixTerrains.get().defense(a.id).base() + (b == null ? 0 : b.force());
    }

    public static BaseClan load(CompoundTag tag) {
        BaseClan b = new BaseClan();
        b.maison = borne(tag.getInt("Maison"), 3);
        b.contour = borne(tag.getInt("Contour"), 4);
        CompoundTag al = tag.getCompound("Alarmes");
        for (String ou : al.getAllKeys()) {
            b.alarmes.put(ou, borne(al.getInt(ou), 3));
        }
        for (int i = 0; i < 2; i++) {
            Article a = Article.de(tag.getString("Dependance" + i));
            b.dependances[i] = a != null && a.genre == Article.Genre.DEPENDANCE ? a : null;
        }
        ListTag l = tag.getList("Meubles", Tag.TAG_COMPOUND);
        for (int i = 0; i < l.size(); i++) {
            CompoundTag t = l.getCompound(i);
            Meuble m;
            try {
                m = Meuble.lire(t);
            } catch (RuntimeException e) {
                m = null;
            }
            String place = t.getString("Place");
            if (m == null) {
                Crac.LOGGER.error("[CRac terrains] meuble illisible, gardé tel quel : {}", t);
                b.illisibles.add(t.copy());
            } else if (place.isEmpty() || b.meubles.containsKey(place)) {
                b.reserve.add(m);
            } else {
                b.meubles.put(place, m);
            }
        }
        CompoundTag bs = tag.getCompound("Boitiers");
        for (String ou : bs.getAllKeys()) {
            b.boitiers.put(ou, Boitier.lire(bs.getCompound(ou)));
        }
        CompoundTag fe = tag.getCompound("Fenetres");
        for (String cle : fe.getAllKeys()) {
            b.fenetres.put(cle, borne(fe.getInt(cle), 2));
        }
        ListTag fo = tag.getList("Forces", Tag.TAG_STRING);
        for (int i = 0; i < fo.size(); i++) {
            b.forces.add(fo.getString(i));
        }
        CompoundTag ra = tag.getCompound("Raids");
        for (String ou : ra.getAllKeys()) {
            b.raids.put(ou, Raid.lire(ra.getCompound(ou)));
        }
        b.vuLe = tag.getLong("VuLe");
        ListTag fon = tag.getList("Fonderie", Tag.TAG_COMPOUND);
        for (int i = 0; i < Math.min(fon.size(), b.fonte.length); i++) {
            b.fonte[i] = Fonderie.File.lire(fon.getCompound(i));
        }
        b.loyerLe = tag.getLong("LoyerLe");
        b.loyerRetards = tag.getInt("LoyerRetards");
        b.coeurGarde = tag.getBoolean("CoeurGarde");
        return b;
    }

    private static int borne(int v, int max) {
        return Math.max(0, Math.min(max, v));
    }

    @NotNull
    @Override
    public CompoundTag save(@NotNull CompoundTag tag) {
        tag.putInt("Maison", this.maison);
        tag.putInt("Contour", this.contour);
        CompoundTag al = new CompoundTag();
        this.alarmes.forEach(al::putInt);
        tag.put("Alarmes", al);
        for (int i = 0; i < 2; i++) {
            tag.putString("Dependance" + i, this.dependances[i] == null ? "" : this.dependances[i].id);
        }
        ListTag l = new ListTag();
        this.meubles.forEach((place, m) -> {
            CompoundTag t = m.ecrire();
            t.putString("Place", place);
            l.add(t);
        });
        this.reserve.forEach(m -> l.add(m.ecrire()));
        this.illisibles.forEach(t -> l.add(t.copy()));
        tag.put("Meubles", l);
        CompoundTag bs = new CompoundTag();
        this.boitiers.forEach((ou, b) -> bs.put(ou, b.ecrire()));
        tag.put("Boitiers", bs);
        CompoundTag fe = new CompoundTag();
        this.fenetres.forEach(fe::putInt);
        tag.put("Fenetres", fe);
        ListTag fo = new ListTag();
        this.forces.forEach(x -> fo.add(StringTag.valueOf(x)));
        tag.put("Forces", fo);
        CompoundTag ra = new CompoundTag();
        this.raids.forEach((ou, r) -> ra.put(ou, r.ecrire()));
        tag.put("Raids", ra);
        tag.putLong("VuLe", this.vuLe);
        ListTag fon = new ListTag();
        for (Fonderie.File f : this.fonte) {
            fon.add(f == null ? new CompoundTag() : f.ecrire());
        }
        tag.put("Fonderie", fon);
        tag.putLong("LoyerLe", this.loyerLe);
        tag.putInt("LoyerRetards", this.loyerRetards);
        tag.putBoolean("CoeurGarde", this.coeurGarde);
        return tag;
    }
}
