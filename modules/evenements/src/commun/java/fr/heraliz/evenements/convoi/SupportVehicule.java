package fr.heraliz.evenements.convoi;

import fr.heraliz.evenements.soldats.SupportMobile;
import net.minecraft.world.phys.Vec3;

/** Le tireur de tourelle d'un véhicule du convoi, porté par lui (26/12) : sa place suit le véhicule, des deux côtés. */
public final class SupportVehicule implements SupportMobile {
    private final EtatConvoi etat;
    private final int rang;
    private final Trajets.Place place = new Trajets.Place();
    private final double[] t = new double[3];
    private double heure = Double.NaN;
    private Allure pour;

    public SupportVehicule(EtatConvoi etat, int rang) {
        this.etat = etat;
        this.rang = rang;
    }

    public static String id(int convoi, int rang) {
        return "convoi" + convoi + "/" + rang;
    }

    @Override
    public String id() {
        return id(etat.id, rang);
    }

    public Vehicule vehicule() {
        return etat.membres[rang].type;
    }

    private void placer(double temps) {
        if (temps == heure && pour == etat.allure) return;
        heure = temps;
        pour = etat.allure;
        etat.placer(rang, temps, place, t);
    }

    @Override
    public Vec3 versMonde(double x, double y, double z, double temps) {
        placer(temps);
        place.versMonde(x, y, z, t);
        return new Vec3(t[0], t[1], t[2]);
    }

    @Override
    public Vec3 versLocal(double x, double y, double z, double temps) {
        placer(temps);
        place.versLocal(x, y, z, t);
        return new Vec3(t[0], t[1], t[2]);
    }

    @Override
    public float cap(double temps) {
        placer(temps);
        return place.lacet();
    }

    /** Il ne quitte jamais sa trappe. */
    @Override
    public double sol(double x, double y, double z) {
        return Double.NaN;
    }

    @Override
    public boolean passe(double x0, double y0, double z0, double x1, double y1, double z1) {
        return false;
    }

    /** Ses propres tirs passent au-dessus du toit : les boîtes du véhicule arrêtent les balles des autres, pas les siennes. */
    @Override
    public double arret(double x0, double y0, double z0, double x1, double y1, double z1) {
        return -1;
    }
}
