package fr.heraliz.evenements.convoi;

import net.minecraft.network.FriendlyByteBuf;

/**
 * Tout ce qu'un joueur doit savoir du convoi pour le dessiner lui-même (26/12) : trajet, véhicules, mouvement. Envoyé à son
 * arrivée sur la carte et à chaque changement seulement (départ, arrêt, véhicule touché, soldats descendus). La place de chaque
 * véhicule se calcule des deux côtés avec l'heure du jeu : la même chez tout le monde, quel que soit le ping.
 */
public final class EtatConvoi {
    public static final byte INTACT = 0, FUME = 1, DETRUIT = 2;

    /** Un véhicule : modèle, distance derrière le premier (mètres), état, soldats assis dedans, tireur de tourelle en place. */
    public static final class Membre {
        public final Vehicule type;
        public final float retrait;
        public byte etat;
        public byte aBord;
        /** Entité du tireur de tourelle (cap de la tourelle chez le joueur), 0 : personne. */
        public int tireur;

        public Membre(Vehicule type, float retrait) {
            this.type = type;
            this.retrait = retrait;
        }
    }

    public final int id;
    public final Trajets.Trajet trajet;
    public final Membre[] membres;
    public Allure allure;
    /** En alerte (attaqué) : phares éteints, sirène, moteur poussé. */
    public boolean alerte;

    public EtatConvoi(int id, Trajets.Trajet trajet, Membre[] membres, Allure allure) {
        this.id = id;
        this.trajet = trajet;
        this.membres = membres;
        this.allure = allure;
    }

    /** Abscisse (mètres) du milieu du véhicule i à l'heure t. */
    public double metres(int i, double t) {
        return trajet.metres(allure.en(t)) - membres[i].retrait;
    }

    /** Place du véhicule i à l'heure t (repère du modèle : l'origine du modèle, pas le milieu des essieux). */
    public void placer(int i, double t, Trajets.Place p, double[] travail) {
        Vehicule v = membres[i].type;
        trajet.placer(metres(i, t), v.empattement, p, travail);
        double c = Math.cos(p.pente);
        p.x -= v.milieu * c * Math.cos(p.cap);
        p.z -= v.milieu * c * Math.sin(p.cap);
        p.y -= v.milieu * Math.sin(p.pente);
    }

    public void ecrire(FriendlyByteBuf b) {
        b.writeVarInt(id);
        b.writeVarInt(trajet.rang);
        allure.ecrire(b);
        b.writeBoolean(alerte);
        b.writeByte(membres.length);
        for (Membre m : membres) {
            b.writeByte(m.type.ordinal());
            b.writeFloat(m.retrait);
            b.writeByte(m.etat);
            b.writeByte(m.aBord);
            b.writeVarInt(m.tireur);
        }
    }

    /** Null : trajet inconnu de ce côté (jar des joueurs et du serveur de fabrications différentes). */
    public static EtatConvoi lire(FriendlyByteBuf b) {
        int id = b.readVarInt(), rang = b.readVarInt();
        Allure a = Allure.lire(b);
        boolean alerte = b.readBoolean();
        Membre[] m = new Membre[b.readByte()];
        for (int i = 0; i < m.length; i++) {
            m[i] = new Membre(Vehicule.de(b.readByte()), b.readFloat());
            m[i].etat = b.readByte();
            m[i].aBord = b.readByte();
            m[i].tireur = b.readVarInt();
        }
        if (rang < 0 || rang >= Trajets.tous().size()) return null;
        EtatConvoi e = new EtatConvoi(id, Trajets.tous().get(rang), m, a);
        e.alerte = alerte;
        return e;
    }
}
