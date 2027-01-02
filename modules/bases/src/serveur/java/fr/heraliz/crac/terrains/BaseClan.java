package fr.heraliz.crac.terrains;

import fr.heraliz.crac.Crac;
import fr.heraliz.crac.data.SafeSavedData;
import java.util.ArrayList;
import java.util.EnumSet;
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
 * La base d'un clan : tout ce qu'il a payé (titre, maison, contour, dépendances, meubles et leur contenu, fusibles, alarmes,
 * déblocages). Un fichier par clan ({@code data/crac_terrain_<clan>.dat} du monde principal), indépendant du terrain occupé :
 * déménager ne change que {@link TerrainsDonnees}. Le monde n'est que l'image de cet état ({@link Travaux}).
 */
public final class BaseClan extends SafeSavedData {
    /** Places et boîtiers sont nommés par leur bâtiment : maison, contour, gauche, droite. */
    public static final String MAISON = "maison", CONTOUR = "contour";
    public static final String[] COTES = {"gauche", "droite"};

    int titre;
    int maison;
    /** 0 : aucun ; sinon le niveau de l'article. */
    int contour;
    final Article[] dependances = new Article[2];
    /** « bâtiment:place » -> meuble. */
    final Map<String, Meuble> meubles = new LinkedHashMap<>();
    /** Meubles repris ou sans place : à reposer quand le clan veut. */
    final List<Meuble> reserve = new ArrayList<>();
    final Map<String, Boitier> boitiers = new LinkedHashMap<>();
    /** Fusibles d'un boîtier disparu (dépendance démolie), bons et grillés, par rang. */
    final Boitier fusiblesReserve = new Boitier(64);
    /** « bâtiment:fenêtre » -> 1 store levé, 2 battant ouvert aussi ; absente : fermée ({@link FenetreBlock.Etat}). */
    final Map<String, Integer> fenetres = new LinkedHashMap<>();
    /** Bâtiments au boîtier forcé (lot 2) : leurs fenêtres laissent passer. */
    final Set<String> forces = new java.util.HashSet<>();
    final Set<Article> debloques = EnumSet.noneOf(Article.class);
    /** Saison des déblocages. */
    int saison;
    /** Alarme montée à chacune des trois places de la maison (1 sirène, 2 alerte du chef, 3 alerte du clan ; 0 : libre). */
    final int[] alarmes = new int[3];
    /** Prochain loyer (ms ; 0 : pas encore compté) et loyers refusés de suite. */
    long loyerLe;
    int loyerRetards;
    /** Le cœur du clan attend avec la base (terrain quitté) : il revient avec le prochain terrain. */
    boolean coeurGarde;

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
        this.titre = this.maison = this.contour = this.loyerRetards = 0;
        this.loyerLe = 0;
        this.coeurGarde = false;
        java.util.Arrays.fill(this.alarmes, 0);
        this.dependances[0] = this.dependances[1] = null;
        this.meubles.clear();
        this.reserve.clear();
        this.boitiers.clear();
        this.fusiblesReserve.cases = new byte[64];
        this.debloques.clear();
        this.fenetres.clear();
        this.forces.clear();
        this.illisibles.clear();
        this.setDirty();
    }

    public int titre() {
        return this.titre;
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

    /** Les déblocages d'une saison passée ne comptent plus. */
    boolean debloque(Article a) {
        int s = PontClans.get().saison();
        if (s > 0 && s != this.saison) {   // 0 : hors saison, ou saison pas encore lue
            this.saison = s;
            this.debloques.clear();
            this.setDirty();
        }
        return PrixTerrains.get().prix(a).deblocage() == 0 || this.debloques.contains(a);
    }

    public static BaseClan load(CompoundTag tag) {
        BaseClan b = new BaseClan();
        b.titre = borne(tag.getInt("Titre"), 3);
        b.maison = borne(tag.getInt("Maison"), 3);
        b.contour = borne(tag.getInt("Contour"), 4);
        int[] al = tag.getIntArray("Alarmes");
        for (int i = 0; i < Math.min(3, al.length); i++) {
            b.alarmes[i] = borne(al[i], 3);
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
        if (tag.contains("FusiblesReserve", Tag.TAG_COMPOUND)) {
            b.fusiblesReserve.cases = java.util.Arrays.copyOf(Boitier.lire(tag.getCompound("FusiblesReserve")).cases,
                Math.max(64, tag.getCompound("FusiblesReserve").getByteArray("Cases").length));
        }
        ListTag d = tag.getList("Debloques", Tag.TAG_STRING);
        for (int i = 0; i < d.size(); i++) {
            Article a = Article.de(d.getString(i));
            if (a != null) {
                b.debloques.add(a);
            }
        }
        CompoundTag fe = tag.getCompound("Fenetres");
        for (String cle : fe.getAllKeys()) {
            b.fenetres.put(cle, borne(fe.getInt(cle), 2));
        }
        ListTag fo = tag.getList("Forces", Tag.TAG_STRING);
        for (int i = 0; i < fo.size(); i++) {
            b.forces.add(fo.getString(i));
        }
        b.saison = tag.getInt("Saison");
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
        tag.putInt("Titre", this.titre);
        tag.putInt("Maison", this.maison);
        tag.putInt("Contour", this.contour);
        tag.putIntArray("Alarmes", this.alarmes.clone());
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
        tag.put("FusiblesReserve", this.fusiblesReserve.ecrire());
        ListTag d = new ListTag();
        this.debloques.forEach(a -> d.add(StringTag.valueOf(a.id)));
        tag.put("Debloques", d);
        CompoundTag fe = new CompoundTag();
        this.fenetres.forEach(fe::putInt);
        tag.put("Fenetres", fe);
        ListTag fo = new ListTag();
        this.forces.forEach(x -> fo.add(StringTag.valueOf(x)));
        tag.put("Forces", fo);
        tag.putInt("Saison", this.saison);
        tag.putLong("LoyerLe", this.loyerLe);
        tag.putInt("LoyerRetards", this.loyerRetards);
        tag.putBoolean("CoeurGarde", this.coeurGarde);
        return tag;
    }
}
