package fr.heraliz.crac.terrains;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.chat.Component;
import org.jetbrains.annotations.Nullable;

/**
 * Ce qu'un joueur voit d'un terrain et de la base de son clan : calculé par le serveur, renvoyé après chaque action. Les
 * écrans ne font que le montrer ; ils ne décident de rien.
 */
public final class VueTerrain {
    /** Un écran, une question. L'ordre ne sert qu'au réseau : ajouter à la fin. */
    public enum Page { PRISE, BASE, MAISON, CLOTURE, BATIMENTS, DEFENSE, FUSIBLES, ALARME, MEUBLE, RAID, FONDERIE }

    /** Prix d'un article ({@code montant} -1 : pas en vente), maison qu'il faut, ce que rend ou coûte la suite, et défense de départ d'un bâtiment. */
    public record Prix(long montant, int maison, long revente, long reparation, int defense) {
    }

    /** La place visée ; {@code meuble} null : libre. */
    public record Place(String cle, TypePlace type, @Nullable Article meuble, int occupees) {
    }

    /** Ce qu'apporte un niveau de maison. */
    public record Niveau(int rangements, int etageres, int etablis, int fusibles, int defense) {
    }

    /** Défense d'un bâtiment : ses fusibles, une case chacun : rang (1 à 4), négatif grillé, 0 vide. */
    public record Boitier(String ou, Article batiment, int defense, int alarme, byte[] cases) {
    }

    /**
     * Où en est le raid d'un boîtier, pour qui le force. {@code msDuree} 0 : aucun décodeur ne tourne ; {@code encore} : combien
     * il en faut ensuite, de {@code points} chacun ; {@code absent} : clan absent, défense doublée.
     */
    public record Raid(Article batiment, int reste, int total, int msRestants, int msDuree, int encore, int surSoi, int points, boolean absent) {
    }

    /** Une file de la fonderie : lingots en tout, déjà prêts, et temps avant le dernier ; {@code sorte} null : libre. */
    public record File(@Nullable Fonte sorte, int lingots, int prets, int msReste) {
    }

    /** Ce qu'il faut de ce minerai pour un lingot, et combien de lingots au plus par file. */
    public record Recette(int parLingot, int parFile, int secondes) {
    }

    public String terrain = "";
    /** Terrain à prendre : {@code prixPrise} à payer (premier terrain, ou déménagement si {@code demenage}). */
    public boolean demenage;
    public long prixPrise, banque;
    public int maison, contour;
    public final Article[] dependances = new Article[2];
    public final Prix[] prix = new Prix[Article.tous().length];
    public final Niveau[] maisons = new Niveau[3];
    public final List<Boitier> boitiers = new ArrayList<>();
    @Nullable
    public Place place;
    @Nullable
    public Raid raid;
    /** Page FONDERIE seulement : les files, et une recette par {@link Fonte}. */
    public final List<File> files = new ArrayList<>();
    public final List<Recette> recettes = new ArrayList<>();
    /** Nouvelles d'un raid : ne rouvre pas un écran fermé. */
    public boolean maj;

    /** Écran à montrer, et le bâtiment dont on regarde la défense. */
    public Page page = Page.BASE;
    public String ou = BATIMENT_MAISON;
    /** Réponse à la dernière action ; null à l'ouverture. {@code fermer} : c'est fait, l'écran se ferme. */
    @Nullable
    public Component reponse;
    public boolean reussi, fermer;

    public static final String BATIMENT_MAISON = "maison";

    public Prix prix(Article a) {
        return this.prix[a.ordinal()];
    }

    /** Le boîtier de ce bâtiment, ou le premier. */
    @Nullable
    public Boitier boitier(String ou) {
        for (Boitier b : this.boitiers) {
            if (b.ou.equals(ou)) {
                return b;
            }
        }
        return this.boitiers.isEmpty() ? null : this.boitiers.get(0);
    }

    public static void encode(VueTerrain v, FriendlyByteBuf b) {
        b.writeUtf(v.terrain, 32);
        b.writeBoolean(v.demenage);
        b.writeVarLong(v.prixPrise);
        b.writeVarLong(v.banque);
        b.writeVarInt(v.maison);
        b.writeVarInt(v.contour);
        article(b, v.dependances[0]);
        article(b, v.dependances[1]);
        for (Prix p : v.prix) {
            b.writeVarLong(p.montant + 1);
            b.writeVarInt(p.maison);
            b.writeVarLong(p.revente);
            b.writeVarLong(p.reparation);
            b.writeVarInt(p.defense);
        }
        for (Niveau n : v.maisons) {
            b.writeVarInt(n.rangements);
            b.writeVarInt(n.etageres);
            b.writeVarInt(n.etablis);
            b.writeVarInt(n.fusibles);
            b.writeVarInt(n.defense);
        }
        b.writeCollection(v.boitiers, (x, o) -> {
            x.writeUtf(o.ou, 32);
            article(x, o.batiment);
            x.writeVarInt(o.defense);
            x.writeVarInt(o.alarme);
            x.writeByteArray(o.cases);
        });
        b.writeNullable(v.place, (x, p) -> {
            x.writeUtf(p.cle, 64);
            x.writeEnum(p.type);
            article(x, p.meuble);
            x.writeVarInt(p.occupees);
        });
        b.writeNullable(v.raid, (x, r) -> {
            article(x, r.batiment);
            x.writeVarInt(r.reste);
            x.writeVarInt(r.total);
            x.writeVarInt(r.msRestants);
            x.writeVarInt(r.msDuree);
            x.writeVarInt(r.encore);
            x.writeVarInt(r.surSoi);
            x.writeVarInt(r.points);
            x.writeBoolean(r.absent);
        });
        b.writeCollection(v.files, (x, f) -> {
            x.writeVarInt(f.sorte == null ? 0 : f.sorte.ordinal() + 1);
            x.writeVarInt(f.lingots);
            x.writeVarInt(f.prets);
            x.writeVarInt(f.msReste);
        });
        b.writeCollection(v.recettes, (x, r) -> {
            x.writeVarInt(r.parLingot);
            x.writeVarInt(r.parFile);
            x.writeVarInt(r.secondes);
        });
        b.writeBoolean(v.maj);
        b.writeEnum(v.page);
        b.writeUtf(v.ou, 32);
        b.writeNullable(v.reponse, FriendlyByteBuf::writeComponent);
        b.writeBoolean(v.reussi);
        b.writeBoolean(v.fermer);
    }

    public static VueTerrain decode(FriendlyByteBuf b) {
        VueTerrain v = new VueTerrain();
        v.terrain = b.readUtf(32);
        v.demenage = b.readBoolean();
        v.prixPrise = b.readVarLong();
        v.banque = b.readVarLong();
        v.maison = b.readVarInt();
        v.contour = b.readVarInt();
        v.dependances[0] = article(b);
        v.dependances[1] = article(b);
        for (int i = 0; i < v.prix.length; i++) {
            v.prix[i] = new Prix(b.readVarLong() - 1, b.readVarInt(), b.readVarLong(), b.readVarLong(), b.readVarInt());
        }
        for (int i = 0; i < v.maisons.length; i++) {
            v.maisons[i] = new Niveau(b.readVarInt(), b.readVarInt(), b.readVarInt(), b.readVarInt(), b.readVarInt());
        }
        v.boitiers.addAll(b.readList(x -> new Boitier(x.readUtf(32), sur(x), x.readVarInt(), x.readVarInt(), x.readByteArray(256))));
        v.place = b.readNullable(x -> new Place(x.readUtf(64), x.readEnum(TypePlace.class), article(x), x.readVarInt()));
        v.raid = b.readNullable(x -> new Raid(sur(x), x.readVarInt(), x.readVarInt(), x.readVarInt(), x.readVarInt(), x.readVarInt(), x.readVarInt(),
            x.readVarInt(), x.readBoolean()));
        v.files.addAll(b.readList(x -> {
            int s = x.readVarInt();
            return new File(s <= 0 || s > Fonte.toutes().length ? null : Fonte.toutes()[s - 1], x.readVarInt(), x.readVarInt(), x.readVarInt());
        }));
        v.recettes.addAll(b.readList(x -> new Recette(x.readVarInt(), x.readVarInt(), x.readVarInt())));
        v.maj = b.readBoolean();
        v.page = b.readEnum(Page.class);
        v.ou = b.readUtf(32);
        v.reponse = b.readNullable(FriendlyByteBuf::readComponent);
        v.reussi = b.readBoolean();
        v.fermer = b.readBoolean();
        return v;
    }

    static void article(FriendlyByteBuf b, @Nullable Article a) {
        b.writeVarInt(a == null ? 0 : a.ordinal() + 1);
    }

    @Nullable
    static Article article(FriendlyByteBuf b) {
        int i = b.readVarInt();
        return i <= 0 || i > Article.tous().length ? null : Article.tous()[i - 1];
    }

    private static Article sur(FriendlyByteBuf b) {
        return java.util.Objects.requireNonNull(article(b));
    }
}
