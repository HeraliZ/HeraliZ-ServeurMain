package fr.heraliz.evenements.soldats;

import javax.annotation.Nullable;

/** Ordres d'une escouade à sa création : difficulté (soldats.json), règle d'engagement, zone, portée, butin, objet mobile. */
public final class Ordres {
    final String difficulte;
    Engagement engagement = Engagement.SI_ATTAQUE;
    Zone zone = Zone.partout();
    String butin = "";
    double portee;
    @Nullable
    SupportMobile support;
    @Nullable
    Chemins chemins;
    @Nullable
    Obstacles obstacles;

    /** Ce qui arrête le regard et les balles sans être un bloc (véhicules du convoi), demandé à chaque rayon. */
    @FunctionalInterface
    public interface Obstacles {
        boolean coupe(net.minecraft.world.phys.Vec3 de, net.minecraft.world.phys.Vec3 a);
    }

    private Ordres(String difficulte) {
        this.difficulte = difficulte;
    }

    /** « facile », « normal » ou « dur » ; inconnue : « normal ». */
    public static Ordres de(String difficulte) {
        return new Ordres(difficulte);
    }

    public Ordres engagement(Engagement e) {
        this.engagement = e;
        return this;
    }

    public Ordres zone(Zone z) {
        this.zone = z;
        return this;
    }

    /** Table de butin imposée à tous (soldats.json, « butins ») ; sans elle, celle du rôle. */
    public Ordres butin(String table) {
        this.butin = table;
        return this;
    }

    /** Jusqu'où ils voient et tirent, en blocs ; sans elle, celle de la difficulté. */
    public Ordres portee(double blocs) {
        this.portee = blocs;
        return this;
    }

    public Ordres support(SupportMobile s) {
        this.support = s;
        return this;
    }

    public Ordres chemins(Chemins c) {
        this.chemins = c;
        return this;
    }

    public Ordres obstacles(Obstacles o) {
        this.obstacles = o;
        return this;
    }
}
