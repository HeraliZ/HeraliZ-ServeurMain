package fr.heraliz.recolte.serveur.arbres;

import fr.heraliz.decors.bloc.Arbre;
import fr.heraliz.decors.bloc.Souche;
import fr.heraliz.noyau.api.ATerre;
import fr.heraliz.noyau.api.Troncons;
import fr.heraliz.recolte.arbres.Troncs;
import fr.heraliz.recolte.objets.ObjetsRecolte;
import fr.heraliz.recolte.objets.OutilRecolte;
import fr.heraliz.recolte.reseau.ReseauRecolte;
import fr.heraliz.recolte.serveur.Coups;
import fr.heraliz.recolte.serveur.Effets;
import fr.heraliz.recolte.serveur.Reglages;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraftforge.network.PacketDistributor;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * Abattre un vrai arbre de la carte (24/12), avec les règles des arbres à abattre d'avant ({@link Coups} : hache ou hache-pioche,
 * portée, cadence, usure, bûches au fil des coups, dernières bûches quand l'arbre a fini de tomber). Un coup sur n'importe quelle case
 * du tronc compte pour l'arbre entier ; plusieurs joueurs peuvent s'y mettre. L'entaille se voit : des fissures à hauteur de hache.
 * <p>Au dernier coup, toutes ses cases partent dans le même tick ({@link Repousse#abattre}), sa souche reste, et les joueurs autour
 * reçoivent un seul paquet : leur jeu dessine l'arbre qui bascule à l'opposé du bûcheron. Aucune entité. Fil du serveur seulement.</p>
 */
final class Abattage {
    private Abattage() {
    }

    /** Marge des calculs en fraction de travail. */
    private static final double FINI = 1.0 - 1.0E-6;

    /** Un arbre qui tombe : ses dernières bûches attendent la fin de sa chute. */
    private static final class EnChute {
        ServerLevel monde;
        BlockPos pied;
        Arbre arbre;
        float direction;
        /** Il bascule (sinon il s'efface sur place) ; ticks jusqu'à l'impact et jusqu'à la fin ({@link Troncs}). */
        boolean bascule;
        int impactA, fin;
        /** Heure de jeu du dernier coup. */
        long debut;
        int bois;
        UUID abatteur;
        boolean impact;
    }

    private static final List<EnChute> CHUTES = new ArrayList<>();
    // depuis le démarrage, pour /recolte info
    static int coups, abattus;

    /** Un coup de hache sur un bloc de tronc : le serveur juge tout (paquet d'un jeu modifié compris). */
    static void coup(ReseauRecolte.Recu r) {
        ServerPlayer j = r.joueur();
        ServerLevel l = j.serverLevel();
        BlockPos p = r.bloc();
        if (l.isOutsideBuildHeight(p)) {
            return;
        }
        // jamais un tronçon chargé ni attendu pour un paquet : un vrai joueur ne frappe que ce qu'il a sous les yeux
        LevelChunk c = Troncons.pret(l, p);
        BlockState s = c == null ? null : c.getBlockState(p);
        if (s == null || !Troncs.coupable(s)) {
            return;
        }
        VoxelShape forme = s.getCollisionShape(l, p);
        Arbre a = (Arbre) s.getBlock();
        Direction sens = s.getValue(Arbre.FACING);
        int taille = a.forme().taille().ordinal();
        Reglages reglages = Reglages.get();
        if (forme.isEmpty() || ATerre.aTerre(j)) {
            return;
        }
        BlockPos pied = Arbre.pied(s, p);
        if (Troncons.etat(l, pied) != a.etat(sens, 0)) {
            return;   // un bout de tronc sans son arbre
        }
        AABB boite = forme.bounds().move(p);
        // ailleurs que sur la carte (spawn), un morceau d'arbre géant, un tronc couché, une taille mise à zéro coup dans les réglages, ou planté
        // sur du bois (houppier d'un géant, d'un arbre tombé entre deux immeubles) : il tient le décor
        boolean decor = !ArbresServeur.monde(l) || !Troncs.abattable(a) || reglages.coupsArbre(taille, false) <= 0
                || reglages.arbresCarte.intouchable(pied.getX(), pied.getZ()) || surDuBois(l, pied);
        if (decor && !(j.getMainHandItem().getItem() instanceof OutilRecolte o && o.coupeLesArbres())) {
            return;   // sans hache, rien : « il faut une hache » enverrait en chercher une pour rien
        }
        OutilRecolte outil = Coups.juger(j, boite, true);
        if (outil == null) {
            return;
        }
        if (decor) {
            j.displayClientMessage(Component.translatableWithFallback("heraliz_recolte.refus.arbre_decor", "Cet arbre-là ne se coupe pas."), true);
            return;
        }
        long now = System.currentTimeMillis();
        Foret foret = Foret.de(l);
        Fiche f = foret.parPied(pied);
        if (f != null && !f.verifiee && !Repousse.verifier(l, foret, f, now)) {
            f = null;
        }
        if (f != null && (f.etat == Fiche.SOUCHE || f.debout() != a || f.sens != sens)) {
            if (l.getBlockState(p) != s) {
                return;   // arbre abattu avant un arrêt brutal : il vient d'être remis comme il était, en souche
            }
            foret.oublier(f);   // autre arbre à la même place (carte retouchée par le staff)
            f = null;
        }
        if (f != null && f.etat == Fiche.DEPLACE) {
            f.etat = Fiche.ENTAMEE;   // il avait repoussé ailleurs : sa place d'origine reste connue
            foret.planifier(f, now + reglages.arbresCarte.repousseMs());
        }
        if (f == null) {
            f = foret.nouvelle(pied, a, sens, Fiche.ENTAMEE);
            foret.planifier(f, now + reglages.arbresCarte.repousseMs());
        }
        frapper(l, foret, f, a, taille, j, outil, p, boite, now);
    }

    /** Un arbre de la carte qui se coupe : ni un morceau d'arbre géant, ni un tronc couché, ni un arbre qui tient le décor. */
    static boolean coupable(ServerLevel l, Arbre a, BlockPos pied) {
        return Troncs.abattable(a) && !Reglages.get().arbresCarte.intouchable(pied.getX(), pied.getZ()) && !surDuBois(l, pied);
    }

    /** Planté sur une bûche ou une écorce de Minecraft (les géants du décor en sont faits), pas sur une souche ni sur un autre bloc modelé. */
    private static boolean surDuBois(ServerLevel l, BlockPos pied) {
        BlockState s = Troncons.etat(l, pied.below());
        return s != null && s.is(BlockTags.LOGS) && !(s.getBlock() instanceof Arbre) && !(s.getBlock() instanceof Souche);
    }

    private static void frapper(ServerLevel l, Foret foret, Fiche f, Arbre a, int taille, ServerPlayer j, OutilRecolte outil, BlockPos p, AABB boite, long now) {
        Reglages r = Reglages.get();
        boolean legendaire = outil.legendaire();
        if (f.total <= 0) {
            f.total = Math.max(1, r.boisArbre(taille, l.random, legendaire));
        }
        f.avance = Math.min(1.0, f.avance + 1.0 / Math.max(1, r.coupsArbre(taille, legendaire)));
        f.touche = now;
        coups++;
        boolean fini = f.avance >= FINI;
        Vec3 point = Coups.pointTouche(j, boite);
        Coups.user(j);
        int du = Coups.part(fini ? 1.0 : f.avance, Math.max(0, f.total - r.chuteArbre(taille, f.total)));
        if (du > f.donne) {
            Coups.donner(j, ObjetsRecolte.BUCHE.get(), du - f.donne);
            f.donne = du;
        }
        foret.setDirty();
        Effets.Essence e = Effets.essence(a.forme().espece());
        Effets.coupTronc(l, e, point, f.pied, a.forme().hauteur());
        if (!fini) {
            // fissures de Minecraft, de plus en plus profondes (les joueurs à moins de 32 blocs)
            l.destroyBlockProgress(fissure(f.pied), entaille(l, a, f, p), Math.min(9, (int) (f.avance * 10.0)));
            return;
        }
        l.destroyBlockProgress(fissure(f.pied), p, -1);
        EnChute t = new EnChute();
        t.monde = l;
        t.pied = f.pied;
        t.arbre = a;
        t.bascule = Troncs.bascule(a);
        t.impactA = Troncs.impact(a);
        t.fin = Troncs.fin(a);
        t.direction = Coups.lacetLoinDe(j, f.pied.getX() + 0.5, f.pied.getZ() + 0.5);
        t.debut = l.getGameTime();
        t.bois = Math.max(0, f.total - f.donne);
        t.abatteur = j.getUUID();
        ReseauRecolte.CANAL.send(PacketDistributor.TRACKING_CHUNK.with(() -> l.getChunkAt(t.pied)),
                new ReseauRecolte.Chute(f.pied, a.etat(f.sens, 0), t.direction));
        Effets.craqueTronc(l, e, f.pied);
        Repousse.abattre(l, foret, f, now);
        CHUTES.add(t);
        abattus++;
    }

    /** Numéro de fissure d'un arbre : toujours le même, jamais celui d'une entité (négatif). */
    private static int fissure(BlockPos pied) {
        return -2 - (pied.hashCode() & 0x3FFFFFFF);
    }

    /** Où se voit l'entaille : toujours à hauteur de hache (deuxième bloc du tronc), que le coup soit donné plus haut ou plus bas. */
    private static BlockPos entaille(ServerLevel l, Arbre a, Fiche f, BlockPos p) {
        int y = f.pied.getY() + 1;
        for (int k = 0; k < a.forme().troncs() && p.getY() != y; k++) {
            BlockPos q = a.place(f.pied, f.sens, k);
            if (q.getY() == y && !a.etat(f.sens, k).getCollisionShape(l, q).isEmpty()) {
                return q;
            }
        }
        return p;
    }

    static boolean rienNeTombe() {
        return CHUTES.isEmpty();
    }

    /** Chaque tick tant qu'un arbre tombe : poussière et bruit à l'impact, puis les dernières bûches quand le tronc s'efface. */
    static void suivre() {
        for (int i = CHUTES.size() - 1; i >= 0; i--) {
            EnChute t = CHUTES.get(i);
            long age = t.monde.getGameTime() - t.debut;
            if (!t.impact && age >= t.impactA) {
                t.impact = true;
                if (t.bascule) {
                    Effets.impactTronc(t.monde, Effets.essence(t.arbre.forme().espece()), t.pied, t.direction, t.arbre.forme().hauteur());
                }
            }
            if (age >= t.fin || age < 0L) {
                CHUTES.remove(i);
                finir(t);
            }
        }
    }

    private static void finir(EnChute t) {
        MinecraftServer s = t.monde.getServer();
        double x = t.pied.getX() + 0.5, z = t.pied.getZ() + 0.5;
        if (t.bois > 0) {
            ServerPlayer j = s.getPlayerList().getPlayer(t.abatteur);
            if (j != null && j.isAlive() && j.level() == t.monde && j.distanceToSqr(x, t.pied.getY(), z) < 64.0 * 64.0) {
                Coups.donner(j, ObjetsRecolte.BUCHE.get(), t.bois);
            } else if (Troncons.charge(t.monde, t.pied)) {
                Coups.lacher(t.monde, x, t.pied.getY() + 0.6, z, ObjetsRecolte.BUCHE.get(), t.bois);
            }
        }
        if (t.impact) {
            Effets.departTronc(t.monde, Effets.essence(t.arbre.forme().espece()), t.pied, t.direction, t.bascule ? t.arbre.forme().hauteur() : 1);
        }
    }

    /** Arrêt du serveur, joueurs encore là : les arbres en l'air donnent leurs dernières bûches tout de suite. */
    static void toutFinir() {
        for (EnChute t : CHUTES) {
            t.impact = false;
            finir(t);
        }
        CHUTES.clear();
    }

    static void oublier() {
        CHUTES.clear();
        coups = abattus = 0;
    }
}
