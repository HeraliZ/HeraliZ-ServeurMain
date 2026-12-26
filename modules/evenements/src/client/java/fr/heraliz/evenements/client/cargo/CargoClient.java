package fr.heraliz.evenements.client.cargo;

import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.evenements.cargo.CargoAncre;
import fr.heraliz.evenements.cargo.CargoMod;
import fr.heraliz.evenements.cargo.Coque;
import fr.heraliz.evenements.cargo.SupportCargo;
import fr.heraliz.evenements.cargo.Trajet;
import fr.heraliz.evenements.soldats.Heure;
import fr.heraliz.evenements.soldats.SupportsMobiles;
import net.minecraft.client.Minecraft;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import javax.annotation.Nullable;

/**
 * Le cargo chez le joueur : le trajet reçu du serveur, le navire à dessiner, ses caisses. Aucun travail et rien en mémoire sans
 * cargo.
 */
public final class CargoClient {
    @Nullable
    private static Trajet trajet;
    @Nullable
    private static ModeleCargo modele, ancien;
    @Nullable
    static CargoMod.Caisses caisses;
    static long recues;
    private static boolean panne;
    private static final Trajet.Place P = new Trajet.Place();
    @Nullable
    private static CargoSons sons;

    private CargoClient() {
    }

    @Nullable
    static Trajet trajet() {
        Minecraft mc = Minecraft.getInstance();
        return trajet != null && !panne && mc.level != null && mc.level.dimension() == Level.OVERWORLD ? trajet : null;
    }

    @Nullable
    static ModeleCargo modele() {
        return modele;
    }

    /** Heure du cargo pour l'image en cours : l'heure lissée commune aux événements ({@link Heure}), qui n'avance que tant qu'un support est inscrit. */
    static double temps(float partiel) {
        Minecraft mc = Minecraft.getInstance();
        return mc.level == null ? 0 : Heure.image(mc.level, partiel);
    }

    /** Paquets du serveur, sur le fil du jeu. */
    static void recevoir(Object m) {
        if (m instanceof CargoMod.Navire n) {
            trajet = n.trajet();
            CargoAncre.actif = trajet == null ? null : CargoAncre.de(trajet);
            if (trajet == null) oublier();
            else {
                panne = false;
                Coque c = Coque.get();                               // formes lues maintenant, pas au premier pas à bord
                if (c != null) SupportsMobiles.inscrire(true, new SupportCargo(CargoAncre.actif, c));
            }
        } else if (m instanceof CargoMod.Caisses c) {
            caisses = c.caisses().length == 0 ? null : c;
            recues = System.nanoTime();
        }
    }

    /** Une fois par tick du jeu ; rien sans cargo. */
    static void tick() {
        if (trajet == null && modele == null && ancien == null) return;
        Minecraft mc = Minecraft.getInstance();
        if (ancien != null && !ancien.enLecture()) {
            ancien.vider();
            ancien = null;
        }
        Trajet t = trajet;
        if (t == null || mc.level == null) return;
        double horloge = Heure.de(mc.level);
        // le dessin est lu une minute avant son entrée, et gardé jusqu'à son départ
        if (modele == null && ancien == null && horloge > t.debut - 1200 && horloge < t.fin()) {
            modele = new ModeleCargo();
            modele.charger();
        }
        if (trajet() == null || mc.player == null) return;
        int e = t.etape(horloge);
        if (e == Trajet.AVANT || e == Trajet.FINI) {
            couper();
            return;
        }
        t.place(horloge, P);
        Vec3 p = mc.player.position();
        boolean pres = (p.x - P.x) * (p.x - P.x) + (p.z - P.z) * (p.z - P.z) < 170 * 170;
        if (pres && (sons == null || sons.isStopped()) && !mc.isPaused()) {
            sons = new CargoSons();
            mc.getSoundManager().play(sons);
        } else if (!pres) couper();
    }

    private static void couper() {
        if (sons != null) {
            sons.fin();
            sons = null;
        }
    }

    /** Position du navire pour les sons et la carte. */
    static Trajet.Place place() {
        Minecraft mc = Minecraft.getInstance();
        if (trajet != null && mc.level != null) trajet.place(Heure.de(mc.level), P);
        return P;
    }

    /** Le navire est-il sur la carte en ce moment ? */
    static boolean visible() {
        Trajet t = trajet();
        if (t == null) return false;
        int e = t.etape(Heure.de(Minecraft.getInstance().level));
        return e != Trajet.AVANT && e != Trajet.FINI;
    }

    /** Une erreur de dessin : plus de dessin jusqu'au prochain cargo, le jeu continue. */
    static void panne(Throwable ex) {
        if (!panne) HeralizEvenements.LOG.error("[cargo] dessin en panne : arrete jusqu'au prochain cargo", ex);
        panne = true;
    }

    private static void oublier() {
        couper();
        caisses = null;
        SupportsMobiles.retirer(true, SupportCargo.ID);
        if (modele != null) {
            if (ancien != null) ancien.vider();
            ancien = modele;
            modele = null;
        }
    }

    static void deconnexion() {
        trajet = null;
        CargoAncre.actif = null;
        oublier();
        if (ancien != null && !ancien.enLecture()) {
            ancien.vider();
            ancien = null;
        }
    }
}
