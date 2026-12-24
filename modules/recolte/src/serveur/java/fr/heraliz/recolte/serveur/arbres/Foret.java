package fr.heraliz.recolte.serveur.arbres;

import fr.heraliz.decors.bloc.Arbre;
import fr.heraliz.recolte.HeralizRecolte;
import it.unimi.dsi.fastutil.longs.Long2ObjectMap;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import it.unimi.dsi.fastutil.objects.ObjectHeapPriorityQueue;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.dimension.DimensionType;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.storage.LevelResource;

import javax.annotation.Nullable;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.File;
import java.io.IOException;
import java.util.ArrayList;
import java.util.BitSet;
import java.util.Collection;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;

/**
 * Les arbres de la carte auxquels on a touché (24/12) : entamés, abattus, en train de repousser. Gardés dans les données du monde
 * ({@code <monde>/data/heraliz_arbres.dat}, une trentaine d'octets chacun, écrit en fond chaque minute s'il a changé) ; les 25 000 à
 * 38 000 autres arbres de l'île n'y sont pas : aucun parcours de tous les arbres, jamais.
 * <ul>
 *    <li>{@link #parPied} : la fiche d'un arbre par la place de son pied (un coup de hache) ;</li>
 *    <li>{@link #parTroncon} : celles que touche un tronçon (son chargement réveille ses arbres) ;</li>
 *    <li>{@link #file} : les échéances, la plus proche d'abord : un tick sans rien à faire coûte une comparaison.</li>
 * </ul>
 * Fil du serveur seulement.
 */
final class Foret extends SavedData {
    static final String NOM = "heraliz_arbres";
    private static final int VERSION = 1;

    /** Une échéance de la file ; elle ne compte plus si la fiche a été planifiée de nouveau depuis ({@code tour}). */
    record Echeance(long quand, int tour, Fiche fiche) {
    }

    private final Long2ObjectOpenHashMap<Fiche> parPied = new Long2ObjectOpenHashMap<>();
    private final Long2ObjectOpenHashMap<List<Fiche>> parTroncon = new Long2ObjectOpenHashMap<>();
    private ObjectHeapPriorityQueue<Echeance> file = neuve();
    /** Cette carte a de vrais arbres (vus dans un tronçon chargé) : les arbres à abattre d'avant n'y ont plus leur place. */
    boolean vraisArbres;

    @Nullable
    private static Foret cache;
    @Nullable
    private static ServerLevel cacheMonde;

    private static ObjectHeapPriorityQueue<Echeance> neuve() {
        return new ObjectHeapPriorityQueue<>((a, b) -> Long.compare(a.quand, b.quand));
    }

    /** Les arbres touchés de ce monde (lus dans ses données à la première demande). */
    static Foret de(ServerLevel l) {
        Foret f = cache;
        if (f == null || cacheMonde != l) {
            f = l.getDataStorage().computeIfAbsent(Foret::lire, Foret::new, NOM);
            cache = f;
            cacheMonde = l;
        }
        return f;
    }

    /** Celle déjà lue, null avant le premier tronçon chargé. */
    @Nullable
    static Foret lue() {
        return cache;
    }

    /** Arrêt du serveur. */
    static void oublierTout() {
        cache = null;
        cacheMonde = null;
    }

    // ------------------------------------------------------------------ fiches
    int taille() {
        return parPied.size();
    }

    Collection<Fiche> toutes() {
        return parPied.values();
    }

    @Nullable
    Fiche parPied(BlockPos pied) {
        return parPied.get(pied.asLong());
    }

    @Nullable
    List<Fiche> parTroncon(long troncon) {
        return parTroncon.get(troncon);
    }

    Fiche nouvelle(BlockPos pied, Arbre a, Direction sens, byte etat) {
        Fiche f = new Fiche(pied, a, sens, etat);
        f.verifiee = true;
        ajouter(f);
        setDirty();
        return f;
    }

    private void ajouter(Fiche f) {
        Fiche avant = parPied.put(f.pied.asLong(), f);
        if (avant != null) {
            retirerDesTroncons(avant);
            avant.tour++;
        }
        for (long t : f.troncons) {
            parTroncon.computeIfAbsent(t, k -> new ArrayList<>(2)).add(f);
        }
    }

    /** Cet arbre est de nouveau comme sur la carte (ou n'existe plus) : plus rien à suivre. */
    void oublier(Fiche f) {
        if (parPied.get(f.pied.asLong()) == f) {
            parPied.remove(f.pied.asLong());
        }
        retirerDesTroncons(f);
        f.tour++;
        f.dort = false;
        setDirty();
    }

    private void retirerDesTroncons(Fiche f) {
        for (long t : f.troncons) {
            List<Fiche> l = parTroncon.get(t);
            if (l != null && l.remove(f) && l.isEmpty()) {
                parTroncon.remove(t);
            }
        }
    }

    // ------------------------------------------------------------------ échéances
    void planifier(Fiche f, long quand) {
        f.tour++;
        f.dort = false;
        if (file.size() > 1024 && file.size() > 4 * parPied.size()) {
            tasser();
        }
        file.enqueue(new Echeance(quand, f.tour, f));
    }

    /** Son coin de carte n'est pas chargé : plus d'échéance, il se réveille avec lui. */
    void dormir(Fiche f) {
        f.tour++;
        f.dort = true;
        f.essais = 0;
    }

    /** L'échéance la plus proche, null si la file est vide. */
    @Nullable
    Echeance prochaine() {
        return file.isEmpty() ? null : file.first();
    }

    void depiler() {
        file.dequeue();
    }

    int enFile() {
        return file.size();
    }

    /** Les échéances périmées (fiches planifiées de nouveau) sont retirées d'un coup, quand il y en a trop. */
    private void tasser() {
        ObjectHeapPriorityQueue<Echeance> n = neuve();
        while (!file.isEmpty()) {
            Echeance e = file.dequeue();
            if (e.tour == e.fiche.tour) {
                n.enqueue(e);
            }
        }
        file = n;
    }

    // ------------------------------------------------------------------ sauvegarde
    /**
     * Écrit maintenant le fichier s'il a changé (chaque minute, et à l'arrêt) ; la compression et l'écriture se font en fond, par un
     * fichier à côté puis un renommage ({@code DonneesFond} du noyau) : un arrêt brutal ne laisse jamais un fichier abîmé.
     */
    void sauver(ServerLevel l) {
        if (!isDirty()) {
            return;
        }
        File dossier = DimensionType.getStorageFolder(l.dimension(), l.getServer().getWorldPath(LevelResource.ROOT)).resolve("data").toFile();
        if (dossier.isDirectory() || dossier.mkdirs()) {
            save(new File(dossier, NOM + ".dat"));
        }
    }

    @Override
    public CompoundTag save(CompoundTag tag) {
        tag.putInt("Version", VERSION);
        tag.putBoolean("VraisArbres", vraisArbres);
        ListTag noms = new ListTag();
        Map<Arbre, Integer> rang = new IdentityHashMap<>();
        ByteArrayOutputStream octets = new ByteArrayOutputStream(16 + 40 * parPied.size());
        try (DataOutputStream o = new DataOutputStream(octets)) {
            for (Long2ObjectMap.Entry<Fiche> e : parPied.long2ObjectEntrySet()) {
                ecrire(o, e.getValue(), noms, rang);
            }
        } catch (IOException ex) {
            throw new IllegalStateException(ex);   // en mémoire : n'arrive pas
        }
        tag.putInt("Nombre", parPied.size());
        tag.put("Formes", noms);
        tag.putByteArray("Arbres", octets.toByteArray());
        return tag;
    }

    private static int rang(@Nullable Arbre a, ListTag noms, Map<Arbre, Integer> rang) {
        if (a == null) {
            return -1;
        }
        Integer r = rang.get(a);
        if (r == null) {
            rang.put(a, r = noms.size());
            noms.add(StringTag.valueOf(a.forme().nom()));
        }
        return r;
    }

    private static void ecrire(DataOutputStream o, Fiche f, ListTag noms, Map<Arbre, Integer> rang) throws IOException {
        o.writeLong(f.pied.asLong());
        o.writeShort(rang(f.arbre, noms, rang));
        o.writeShort(f.arbre.nombre());
        o.writeByte(f.etat | f.sens.get2DDataValue() << 2 | (f.force ? 16 : 0) | (f.cases != null ? 32 : 0) | (f.total > 0 ? 64 : 0));
        o.writeLong(f.abattu);
        o.writeLong(f.retour);
        o.writeShort(rang(f.etat == Fiche.JEUNE ? f.jeune : null, noms, rang));
        if (f.cases != null) {
            byte[] c = f.cases.toByteArray();
            o.writeByte(c.length);
            o.write(c);
        }
        if (f.total > 0) {
            o.writeDouble(f.avance);
            o.writeShort(f.donne);
            o.writeShort(f.total);
            o.writeLong(f.touche);
        }
    }

    private static Foret lire(CompoundTag tag) {
        Foret foret = new Foret();
        foret.vraisArbres = tag.getBoolean("VraisArbres");
        ListTag noms = tag.getList("Formes", Tag.TAG_STRING);
        Arbre[] formes = new Arbre[noms.size()];
        for (int i = 0; i < formes.length; i++) {
            for (Arbre a : Arbre.tous()) {
                if (a.forme().nom().equals(noms.getString(i))) {
                    formes[i] = a;
                }
            }
        }
        int n = tag.getInt("Nombre"), perdues = 0;
        try (DataInputStream i = new DataInputStream(new ByteArrayInputStream(tag.getByteArray("Arbres")))) {
            for (int k = 0; k < n; k++) {
                if (!lire(i, foret, formes)) {
                    perdues++;
                }
            }
        } catch (IOException | RuntimeException ex) {
            HeralizRecolte.LOG.error("[recolte] heraliz_arbres.dat abime apres {} arbre(s) sur {} : les souches des autres les feront revenir",
                    foret.parPied.size(), n, ex);
        }
        if (perdues > 0) {
            HeralizRecolte.LOG.warn("[recolte] {} arbre(s) d'une forme qui n'existe plus : oublies", perdues);
        }
        return foret;
    }

    private static boolean lire(DataInputStream i, Foret foret, Arbre[] formes) throws IOException {
        BlockPos pied = BlockPos.of(i.readLong());
        int forme = i.readShort(), nombre = i.readShort(), b = i.readByte();
        long abattu = i.readLong(), retour = i.readLong();
        int jeune = i.readShort();
        BitSet cases = null;
        if ((b & 32) != 0) {
            byte[] c = new byte[i.readUnsignedByte()];
            i.readFully(c);
            cases = BitSet.valueOf(c);
        }
        double avance = 0.0;
        int donne = 0, total = 0;
        long touche = 0L;
        if ((b & 64) != 0) {
            avance = i.readDouble();
            donne = i.readShort();
            total = i.readShort();
            touche = i.readLong();
        }
        Arbre a = forme >= 0 && forme < formes.length ? formes[forme] : null;
        if (a == null) {
            return false;
        }
        Fiche f = new Fiche(pied, a, Direction.from2DDataValue(b >> 2 & 3), (byte) (b & 3));
        f.abattu = abattu;
        f.retour = retour;
        f.force = (b & 16) != 0;
        // la forme a été redessinée depuis (autre découpe en cases) : toutes ses cases
        f.cases = nombre == a.nombre() ? cases : null;
        f.jeune = jeune >= 0 && jeune < formes.length ? formes[jeune] : null;
        if (f.etat == Fiche.JEUNE && f.jeune == null) {
            f.etat = Fiche.SOUCHE;
        }
        f.avance = avance;
        f.donne = donne;
        f.total = total;
        f.touche = touche;
        f.dort = true;   // réveillée avec son coin de carte
        foret.ajouter(f);
        return true;
    }

    /** Toutes les cases de cet arbre. */
    static BitSet completes(Arbre a) {
        BitSet b = new BitSet(a.nombre());
        b.set(0, a.nombre());
        return b;
    }
}
