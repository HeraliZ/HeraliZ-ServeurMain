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
    public enum Page { TERRAIN, INTERIEUR, AMELIORATIONS, BOITIER }

    /** Prix d'un article : {@code achat} -1 s'il n'est pas en vente. */
    public record Prix(long deblocage, long achat, int titre, long revente, long reparation) {
    }

    /** Une place d'un bâtiment ; {@code meuble} null : libre. */
    public record Place(String cle, TypePlace type, @Nullable Article meuble, int occupees) {
        public String ou() {
            return this.cle.substring(0, Math.max(0, this.cle.indexOf(':')));
        }
    }

    public record EnReserve(Article meuble, int occupees) {
    }

    /** Fusibles d'un bâtiment, une case chacun : rang (1 à 4), négatif grillé, 0 vide. */
    public record Boitier(String ou, int base, int defense, byte[] cases) {
    }

    public String terrain = "";
    /** Terrain à prendre : {@code prixPrise} à payer (premier terrain, ou déménagement si {@code demenage}). */
    public boolean libre, demenage;
    public long prixPrise;
    public String clan = "";
    public long banque;
    public boolean gerer, construire, raid;
    public int titre, maison, contour;
    /** Alarme de chaque place de la maison (0 : libre). */
    public final int[] alarmes = new int[3];
    public final Article[] dependances = new Article[2];
    /** Articles débloqués, un bit par rang. */
    public long debloques;
    public final Prix[] prix = new Prix[Article.tous().length];
    public final List<Place> places = new ArrayList<>();
    public final List<EnReserve> reserve = new ArrayList<>();
    public final List<Boitier> boitiers = new ArrayList<>();
    public byte[] fusiblesReserve = {};

    /** Écran demandé, et la place ou le boîtier visé. */
    public Page page = Page.TERRAIN;
    public String vise = "";
    /** Réponse à la dernière action ; null à l'ouverture. */
    @Nullable
    public Component reponse;
    public boolean reussi;

    public boolean debloque(Article a) {
        return (this.debloques >> a.ordinal() & 1) != 0;
    }

    public Prix prix(Article a) {
        return this.prix[a.ordinal()];
    }

    /** Ce que coûte l'article en un seul geste : l'achat, et le déblocage s'il n'est pas encore fait. */
    public long total(Article a) {
        return this.prix(a).achat() + (this.debloque(a) ? 0 : this.prix(a).deblocage());
    }

    public static void encode(VueTerrain v, FriendlyByteBuf b) {
        b.writeUtf(v.terrain, 32);
        b.writeBoolean(v.libre);
        b.writeBoolean(v.demenage);
        b.writeVarLong(v.prixPrise);
        b.writeUtf(v.clan, 64);
        b.writeVarLong(v.banque);
        b.writeBoolean(v.gerer);
        b.writeBoolean(v.construire);
        b.writeBoolean(v.raid);
        b.writeVarInt(v.titre);
        b.writeVarInt(v.maison);
        b.writeVarInt(v.contour);
        for (int a : v.alarmes) {
            b.writeVarInt(a);
        }
        article(b, v.dependances[0]);
        article(b, v.dependances[1]);
        b.writeVarLong(v.debloques);
        for (Prix p : v.prix) {
            b.writeVarLong(p.deblocage);
            b.writeVarLong(p.achat + 1);
            b.writeVarInt(p.titre);
            b.writeVarLong(p.revente);
            b.writeVarLong(p.reparation);
        }
        b.writeCollection(v.places, (x, p) -> {
            x.writeUtf(p.cle, 64);
            x.writeEnum(p.type);
            article(x, p.meuble);
            x.writeVarInt(p.occupees);
        });
        b.writeCollection(v.reserve, (x, r) -> {
            article(x, r.meuble);
            x.writeVarInt(r.occupees);
        });
        b.writeCollection(v.boitiers, (x, o) -> {
            x.writeUtf(o.ou, 32);
            x.writeVarInt(o.base);
            x.writeVarInt(o.defense);
            x.writeByteArray(o.cases);
        });
        b.writeByteArray(v.fusiblesReserve);
        b.writeEnum(v.page);
        b.writeUtf(v.vise, 64);
        b.writeNullable(v.reponse, FriendlyByteBuf::writeComponent);
        b.writeBoolean(v.reussi);
    }

    public static VueTerrain decode(FriendlyByteBuf b) {
        VueTerrain v = new VueTerrain();
        v.terrain = b.readUtf(32);
        v.libre = b.readBoolean();
        v.demenage = b.readBoolean();
        v.prixPrise = b.readVarLong();
        v.clan = b.readUtf(64);
        v.banque = b.readVarLong();
        v.gerer = b.readBoolean();
        v.construire = b.readBoolean();
        v.raid = b.readBoolean();
        v.titre = b.readVarInt();
        v.maison = b.readVarInt();
        v.contour = b.readVarInt();
        for (int i = 0; i < v.alarmes.length; i++) {
            v.alarmes[i] = b.readVarInt();
        }
        v.dependances[0] = article(b);
        v.dependances[1] = article(b);
        v.debloques = b.readVarLong();
        for (int i = 0; i < v.prix.length; i++) {
            v.prix[i] = new Prix(b.readVarLong(), b.readVarLong() - 1, b.readVarInt(), b.readVarLong(), b.readVarLong());
        }
        v.places.addAll(b.readList(x -> new Place(x.readUtf(64), x.readEnum(TypePlace.class), article(x), x.readVarInt())));
        v.reserve.addAll(b.readList(x -> new EnReserve(java.util.Objects.requireNonNull(article(x)), x.readVarInt())));
        v.boitiers.addAll(b.readList(x -> new Boitier(x.readUtf(32), x.readVarInt(), x.readVarInt(), x.readByteArray(256))));
        v.fusiblesReserve = b.readByteArray(1024);
        v.page = b.readEnum(Page.class);
        v.vise = b.readUtf(64);
        v.reponse = b.readNullable(FriendlyByteBuf::readComponent);
        v.reussi = b.readBoolean();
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
}
