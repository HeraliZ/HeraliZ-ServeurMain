package fr.heraliz.recolte.serveur.arbres;

import fr.heraliz.decors.bloc.Arbre;
import fr.heraliz.decors.bloc.Souche;
import fr.heraliz.noyau.api.Troncons;
import fr.heraliz.recolte.HeralizRecolte;
import fr.heraliz.recolte.serveur.Reglages;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.BushBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.phys.AABB;

import javax.annotation.Nullable;
import java.util.BitSet;

/**
 * Ce qu'un arbre touché devient dans le monde (24/12) : sa souche, le jeune arbre à mi-délai et son retour, à une autre place autour de la sienne
 * ({@link Ailleurs}), et le rattrapage après un arrêt brutal. Rien n'est jamais chargé exprès, rien n'attend un tronçon ({@link Troncons}) : un arbre dont le coin de
 * carte n'est pas là dort jusqu'à son chargement ; si son heure est passée, il revient à ce moment-là.
 * <p>Tous ses blocs changent dans le même tick : un seul paquet par tranche de tronçon (16 × 16 × 16) pour chaque joueur, aucun
 * voisin prévenu, aucune lumière à refaire (un arbre laisse passer le jour). Fil du serveur seulement.</p>
 */
final class Repousse {
    private Repousse() {
    }

    /**
     * Drapeaux de setBlock : envoyé aux joueurs (2), formes des voisins laissées (16), rien ne tombe (32), et « déplacé » (64) :
     * {@code Arbre.onRemove} sait alors que l'arbre s'en va d'un seul coup, case par case.
     */
    static final int DRAPEAUX = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS | Block.UPDATE_MOVE_BY_PISTON;
    /** Contrôle d'un arbre revenu, le temps que tous ses tronçons soient enregistrés (arrêt brutal), et nouvel essai d'une case prise (ms). */
    private static final long CONTROLE_MS = 20 * 60_000L;
    /** Joueur trop près : nouvel essai entre ces deux délais (ms), pour que toute une forêt ne se regarde pas au même tick. */
    private static final int PRES_MIN_MS = 20_000, PRES_MAX_MS = 45_000;
    /** Tronçon voisin pas encore complet : nouvel essai (ms), autant de fois, puis l'arbre dort jusqu'au prochain chargement. */
    private static final long VOISIN_MS = 2_000L;
    private static final int VOISIN_ESSAIS = 5;
    /**
     * Entre le choix d'une place et l'arbre qui y pousse (ms) : le temps que ce choix soit écrit dans le fichier du monde. Un arrêt brutal entre les deux ne
     * peut alors ni perdre l'arbre, ni en laisser deux.
     */
    private static final int CHOISIE_MS = 14_000;
    /** Place prise au moment de grandir : tant d'essais, puis il va ailleurs. Vieille souche : ôtée hors de vue, ou au bout de tant d'essais. */
    private static final int PRISE_MAX = 3, SOUCHE_MAX = 4;
    /** Le feuillage ne pousse pas à moins de tant de blocs d'une pièce de base, et s'en écarte quand on la pose. */
    static final int ELAGAGE = 2;
    /** Couches de sol de la carte : le pied d'un arbre prend leur place. */
    private static final TagKey<Block> COUCHES = TagKey.create(Registries.BLOCK, new ResourceLocation("heraliz_decors", "couches"));

    // depuis le démarrage, pour /recolte info
    static int repousses, jeunes, rattrapes, deplaces;

    // ------------------------------------------------------------------ une échéance
    static void traiter(ServerLevel l, Foret foret, Fiche f, long now) {
        Reglages.ArbresCarte r = Reglages.get().arbresCarte;
        if (f.force) {
            BlockPos o = f.origine().pied();
            if (Ailleurs.surTerrain(l, o.getX(), o.getZ(), Ailleurs.largeur(f.origine().arbre()) + r.margeBase())) {
                // /wipe, et sa place d'origine est devenue un terrain de clan (02/01) : debout ailleurs il y reste, abattu il repousse ailleurs, tout de suite
                f.force = false;
                if (f.etat == Fiche.SOUCHE || f.etat == Fiche.JEUNE) {
                    f.abattu = f.retour = now;
                }
                foret.setDirty();
            }
        }
        if (f.etat == Fiche.ENTAMEE && !(f.force && f.ancre != null)) {
            refermer(foret, f, now, r);
            return;
        }
        if (f.entier && f.verifiee && f.total <= 0 && f.etat == Fiche.A_COMPLETER && now >= f.retour && f.ancien == null && !f.force) {
            foret.finir(f);   // revenu entier, et ses tronçons enregistrés depuis : plus rien à contrôler, même loin de tout joueur
            return;
        }
        for (long t : f.troncons) {
            if (Troncons.pret(l, ChunkPos.getX(t), ChunkPos.getZ(t)) == null) {
                if (++f.essais <= VOISIN_ESSAIS) {
                    foret.planifier(f, now + VOISIN_MS);
                } else {
                    foret.dormir(f);
                }
                return;
            }
        }
        f.essais = 0;
        if (!f.verifiee && !verifier(l, foret, f, now)) {
            return;
        }
        boolean vieilleSouche = !ranger(l, foret, f, r);
        if (f.force && f.ancre != null) {
            // /wipe : l'arbre qui a poussé ailleurs s'en va, celui de la carte revient ; un instant plus tard, le temps que ses voisins s'en aillent aussi
            raser(l, f.debout(), f, null);
            Ailleurs.refermer(l, f.pied);
            foret.planifier(foret.rapatrier(f, now), now + CHOISIE_MS / 4);
            return;
        }
        if (f.etat == Fiche.DEPLACE) {
            if (vieilleSouche) {
                foret.planifier(f, now + CONTROLE_MS / 4);
            } else if (f.ancien != null && Troncons.charge(l, f.ancien)) {
                foret.oublierAncien(f);
            }
            return;
        }
        if (f.etat == Fiche.A_COMPLETER) {
            if (now < f.retour && !f.force) {
                foret.planifier(f, f.retour);
            } else {
                completer(l, foret, f, now, r);
            }
            return;
        }
        if (f.force) {
            revenir(l, foret, f, now, r);
        } else if (f.etat == Fiche.SOUCHE) {
            chercher(l, foret, f, now, r);
        } else if (now < f.retour) {
            foret.planifier(f, f.retour);
        } else {
            grandir(l, foret, f, now, r);
        }
    }

    /** /wipe et le staff : l'arbre de la carte revient exactement à sa place, dès qu'elle est libre. */
    private static void revenir(ServerLevel l, Foret foret, Fiche f, long now, Reglages.ArbresCarte r) {
        if (!placeLibre(l, f, f.arbre, r.margeBase())) {
            foret.planifier(f, now + r.reessaiMinutes() * 60_000L);
        } else if (occupee(l, f.pied, f.sens, f.arbre)) {
            foret.planifier(f, now + alea(l.random, PRES_MIN_MS, PRES_MAX_MS));
        } else {
            devenirGrand(l, foret, f, now);
        }
    }

    private static void devenirGrand(ServerLevel l, Foret foret, Fiche f, long now) {
        if (f.etat == Fiche.JEUNE && f.jeune != null) {
            raser(l, f.jeune, f, null);
        }
        int manque = planter(l, foret, f, f.arbre, f.cases, now);
        repousses++;
        revenu(foret, f, now);
        f.entier = manque == 0;
    }

    /**
     * Un arbre abattu cherche où repousser, à mi-délai (un jeune arbre d'abord) ou au bout du délai : une place est choisie, écrite dans le fichier du monde, puis
     * l'arbre y pousse, si elle convient toujours et si personne ne le verrait apparaître.
     */
    private static void chercher(ServerLevel l, Foret foret, Fiche f, long now, Reglages.ArbresCarte r) {
        Arbre petit = r.jeune() ? Jeunes.de(f.arbre) : null;
        long debut = petit == null ? f.retour : f.milieu();
        if (now < debut) {
            foret.planifier(f, debut);
            return;
        }
        Fiche.Place p = f.prevue;
        if (p == null) {
            p = Ailleurs.tirer(l, foret, f, r);
            if (p != null) {
                foret.prevoir(f, p, now);
                foret.planifier(f, now + CHOISIE_MS);
            } else if (++f.etape < Ailleurs.ETAPES) {
                foret.planifier(f, now + alea(l.random, 1_000, 4_000));
            } else {
                f.etape = 0;   // rien de libre nulle part (base, forêt serrée) : plus tard
                foret.planifier(f, now + r.reessaiMinutes() * 60_000L);
            }
            return;
        }
        if (!foret.enregistree(f, now)) {
            foret.presse = true;
            foret.setDirty();   // Minecraft a pu l'écrire de son côté, sans que l'on sache quand
            foret.planifier(f, now + 4_000L);
            return;
        }
        if (!Ailleurs.tient(l, foret, f, p, r)) {
            foret.prevoir(f, null, now);
            f.etape = 0;
            foret.planifier(f, now + 1_000L);
            return;
        }
        if (Ailleurs.vu(l, p.pied(), p.arbre().forme().hauteur(), r.distanceJoueurs()) || occupee(l, p.pied(), p.sens(), p.arbre())) {
            foret.planifier(f, now + alea(l.random, PRES_MIN_MS, PRES_MAX_MS));
            return;
        }
        BlockPos quitte = f.pied;
        Fiche n = foret.demenager(f);
        Arbre jeune = r.jeune() && now < n.retour ? Jeunes.de(n.arbre) : null;
        if (jeune == null) {
            devenirGrand(l, foret, n, now);
        } else {
            planter(l, foret, n, jeune, null, now);
            jeunes++;
            n.etat = Fiche.JEUNE;
            n.jeune = jeune;
            foret.planifier(n, n.retour);
        }
        ranger(l, foret, n, r);
        if (deplaces++ == 0) {
            HeralizRecolte.LOG.info("[recolte] premier arbre repousse ailleurs : {} de {} a {}", n.arbre.forme().nom(), quitte.toShortString(), n.pied.toShortString());
        }
    }

    /** Le jeune arbre devient grand, à sa place. Une base ou un autre arbre a pris la place entre-temps : quelques essais, puis il s'en va chercher ailleurs. */
    private static void grandir(ServerLevel l, Foret foret, Fiche f, long now, Reglages.ArbresCarte r) {
        if (Ailleurs.vu(l, f.pied, f.arbre.forme().hauteur(), r.distanceJoueurs()) || occupee(l, f.pied, f.sens, f.arbre)) {
            foret.planifier(f, now + alea(l.random, PRES_MIN_MS, PRES_MAX_MS));
            return;
        }
        if (placeLibre(l, f, f.arbre, r.margeBase()) && Ailleurs.peutGrandir(l, f) && !Ailleurs.surTerrain(l, f.pied.getX(), f.pied.getZ(), Ailleurs.largeur(f.arbre))) {
            devenirGrand(l, foret, f, now);
            return;
        }
        if (++f.prise < PRISE_MAX) {
            foret.planifier(f, now + r.reessaiMinutes() * 60_000L);
            return;
        }
        raser(l, f.jeune, f, null);
        Ailleurs.refermer(l, f.pied);
        f.etat = Fiche.SOUCHE;
        f.jeune = null;
        f.prise = f.etape = 0;
        foret.setDirty();
        foret.planifier(f, now + 1_000L);
    }

    /** La souche de la place quittée : ôtée quand personne ne la regarde, ou au bout d'un moment. Vrai si elle n'est plus là. */
    private static boolean ranger(ServerLevel l, Foret foret, Fiche f, Reglages.ArbresCarte r) {
        if (f.ancien == null || !Troncons.charge(l, f.ancien)) {
            return true;
        }
        if (Ailleurs.souche(l, f.ancien)) {
            if (++f.soucheVue < SOUCHE_MAX && Ailleurs.vu(l, f.ancien, 1, r.distanceJoueurs())) {
                return false;
            }
            Ailleurs.oterSouche(l, f.ancien);
        }
        return true;
    }

    /** Entamé puis laissé : l'entaille se referme au bout du délai de repousse (elle ne sert jamais à récolter deux fois). */
    private static void refermer(Foret foret, Fiche f, long now, Reglages.ArbresCarte r) {
        long fin = f.touche + r.repousseMs();
        if (now < fin && !f.force) {
            foret.planifier(f, fin);
        } else if (f.cases != null) {
            f.intact();
            f.etat = Fiche.A_COMPLETER;
            f.retour = now;
            foret.setDirty();
            foret.planifier(f, now);
        } else {
            foret.finir(f);
        }
    }

    /** L'arbre est de nouveau debout : encore un contrôle dans 20 minutes (cases qui manquent, arrêt brutal), puis plus rien. */
    private static void revenu(Foret foret, Fiche f, long now) {
        f.etat = Fiche.A_COMPLETER;
        f.jeune = null;
        f.force = false;
        f.abattu = now;   // heure de son retour ({@link #verifier})
        f.retour = now + CONTROLE_MS;
        f.intact();
        foret.setDirty();
        foret.planifier(f, f.retour);
    }

    /** Arbre debout à qui il manque des cases : celles dont la place est libre reviennent ; complet, il n'a plus de fiche. */
    private static void completer(ServerLevel l, Foret foret, Fiche f, long now, Reglages.ArbresCarte r) {
        if (l.getBlockState(f.pied) != f.arbre.etat(f.sens, 0)) {
            foret.oublier(f);
            return;
        }
        BitSet cases = f.cases != null ? f.cases : Foret.completes(f.arbre);
        boolean bases = basesAutour(l, f.pied);
        int libres = 0, prises = 0;
        for (int k = cases.nextSetBit(0); k >= 0; k = cases.nextSetBit(k + 1)) {
            BlockPos p = f.arbre.place(f.pied, f.sens, k);
            BlockState s = l.getBlockState(p);
            if (s == f.arbre.etat(f.sens, k)) {
                continue;
            }
            if (s.getBlock() instanceof Arbre) {
                Fiche v = foret.parPied(Arbre.pied(s, p));
                if (v == null || v.etat != Fiche.JEUNE) {
                    cases.clear(k);   // un voisin debout pour de bon a cette case : elle est à lui
                    continue;
                }
            }
            if (libre(s) && !(bases && baseAutour(l, p, ELAGAGE, ELAGAGE, ELAGAGE))) {
                libres++;
            } else {
                prises++;
            }
        }
        if (libres > 0) {
            if (!f.force && Ailleurs.vu(l, f.pied, f.arbre.forme().hauteur(), r.distanceJoueurs())) {
                foret.planifier(f, now + alea(l.random, PRES_MIN_MS, PRES_MAX_MS));
                return;
            }
            planter(l, foret, f, f.arbre, cases, now);
        }
        f.force = false;
        if (prises > 0) {
            f.cases = cases;
            f.retour = now + CONTROLE_MS;
            foret.setDirty();
            foret.planifier(f, f.retour);
        } else if (f.total > 0 && now < f.touche + r.repousseMs()) {
            f.etat = Fiche.ENTAMEE;
            f.cases = null;
            foret.setDirty();
            foret.planifier(f, f.touche + r.repousseMs());
        } else {
            foret.finir(f);
            if (f.ancien != null && Troncons.charge(l, f.ancien)) {
                if (Ailleurs.souche(l, f.ancien)) {
                    foret.planifier(f, now + CONTROLE_MS / 4);
                } else {
                    foret.oublierAncien(f);   // ses coins de carte sont enregistrés depuis longtemps : elle ne reviendra pas
                }
            }
        }
    }

    // ------------------------------------------------------------------ rattrapage
    /**
     * Première fois que cet arbre se charge depuis le démarrage du serveur : la fiche et le monde disent-ils la même chose ? Après un
     * arrêt brutal, un tronçon a pu être enregistré avant l'abattage et la fiche après (ou l'inverse, ou un seul de ses deux
     * tronçons). La fiche a raison : un arbre abattu reste abattu (son bois a été donné), sauf si son heure est passée. Une fiche qui
     * ne correspond plus du tout à la carte (carte changée) est jetée. Rend faux si elle l'a été.
     */
    static boolean verifier(ServerLevel l, Foret foret, Fiche f, long now) {
        f.verifiee = true;
        if (f.ancre != null && !f.ancre.pied().equals(f.pied) && foret.parPied(f.ancre.pied()) == null
                && Troncons.etat(l, f.ancre.pied()) == f.ancre.arbre().etat(f.ancre.sens(), 0)) {
            // la carte d'origine a été remise (fichiers du monde remplacés) : son arbre est à sa place, celui d'ailleurs est de trop
            HeralizRecolte.LOG.info("[recolte] arbre {} en {} : la carte a ete remise, plus de place ailleurs", f.arbre.forme().nom(), f.pied.toShortString());
            raser(l, f.debout(), f, null);
            Ailleurs.oterSouche(l, f.pied);
            foret.oublier(f);
            return false;
        }
        if (f.etat == Fiche.SOUCHE && f.prevue != null && adopter(l, foret, f, now)) {
            return false;
        }
        BlockState ici = l.getBlockState(f.pied);
        boolean arbre = ici == f.arbre.etat(f.sens, 0);
        Arbre petit = f.jeune != null ? f.jeune : Jeunes.de(f.arbre);
        boolean jeune = petit != null && ici == petit.etat(f.sens, 0);
        boolean souche = ici.getBlock() == f.arbre.souche() && !ici.getValue(Souche.DECOR);
        if (!arbre && !jeune && !souche && !plausible(l, f.pied, ici)) {
            HeralizRecolte.LOG.info("[recolte] arbre {} en {} : la carte a change, oublie", f.arbre.forme().nom(), f.pied.toShortString());
            foret.oublier(f);
            return false;
        }
        if (f.etat == Fiche.ENTAMEE || f.etat == Fiche.A_COMPLETER || f.etat == Fiche.DEPLACE) {
            if (arbre) {
                return true;
            }
            rattrapes++;
            boolean revenait = f.etat == Fiche.A_COMPLETER && f.abattu > 0L;
            abattue(l, foret, f, now);   // abattu juste avant l'arrêt : son coin de carte a été enregistré, pas sa fiche
            if (revenait) {
                f.retour = now;          // ou revenu juste avant : sa fiche a été enregistrée, pas son coin de carte
            }
        } else if (arbre && now >= f.retour) {
            revenu(foret, f, now);       // revenu juste avant l'arrêt
            return true;
        }
        if (raser(l, f.arbre, f, null) > 0) {
            rattrapes++;
        }
        if (jeune) {
            planter(l, foret, f, petit, null, now);   // un tronçon voisin a pu être enregistré avant lui
        } else if (arbre) {
            poserSouche(l, f);
        }
        if (jeune != (f.etat == Fiche.JEUNE)) {
            f.etat = jeune ? Fiche.JEUNE : Fiche.SOUCHE;
            f.jeune = jeune ? petit : null;
            f.intact();
            foret.setDirty();
        }
        return true;
    }

    /**
     * Arrêt brutal juste après la repousse : le monde a été enregistré, pas la fiche. L'arbre est déjà debout à la place prévue : c'est lui, il n'en repousse pas
     * un deuxième.
     */
    private static boolean adopter(ServerLevel l, Foret foret, Fiche f, long now) {
        Fiche.Place p = f.prevue;
        BlockState la = Troncons.etat(l, p.pied());
        Arbre petit = Jeunes.de(p.arbre());
        boolean grand = la == p.arbre().etat(p.sens(), 0), jeune = petit != null && la == petit.etat(p.sens(), 0);
        if (!grand && !jeune) {
            return false;
        }
        rattrapes++;
        BlockPos quitte = f.pied;
        Fiche n = foret.demenager(f);
        Ailleurs.oterSouche(l, quitte);
        planter(l, foret, n, jeune ? petit : n.arbre, null, now);   // un tronçon voisin a pu être enregistré avant lui
        if (jeune) {
            n.etat = Fiche.JEUNE;
            n.jeune = petit;
            foret.planifier(n, n.retour);
        } else {
            revenu(foret, n, now);
        }
        return true;
    }

    /** Le pied peut-il encore être celui d'un arbre : du sol dessous, et à sa place ni terrain ni tronc d'un autre arbre ? */
    private static boolean plausible(ServerLevel l, BlockPos pied, BlockState ici) {
        BlockState sol = l.getBlockState(pied.below());
        if (sol.isAir() || !sol.getFluidState().isEmpty() || sol.getBlock() instanceof Arbre) {
            return false;
        }
        if (ici.getBlock() instanceof Arbre) {
            return !Arbre.estTronc(ici);
        }
        return libre(ici) || ici.is(COUCHES) || ici.hasBlockEntity() || deBase(ici) || !ici.isCollisionShapeFullBlock(l, pied);
    }

    // ------------------------------------------------------------------ blocs
    /**
     * L'arbre abattu : ses propres cases partent, sa souche reste. {@code f.cases} garde celles qu'il avait. Rend le nombre de cases
     * retirées.
     */
    static int abattre(ServerLevel l, Foret foret, Fiche f, long now) {
        int n;
        if (f.etat == Fiche.JEUNE && f.jeune != null) {
            n = raser(l, f.jeune, f, null);   // le jeune arbre : l'arbre d'origine garde ses cases, et sa souche d'avant
            f.jeune = null;
        } else {
            BitSet la = new BitSet(f.arbre.nombre());
            n = raser(l, f.arbre, f, la);
            if (f.cases != null) {
                la.or(f.cases);
            }
            f.cases = la;
        }
        poserSouche(l, f);
        abattue(l, foret, f, now);
        return n;
    }

    /** La fiche d'un arbre qui vient de tomber : ses heures, tirées une fois pour toutes. */
    static void abattue(ServerLevel l, Foret foret, Fiche f, long now) {
        Reglages.ArbresCarte r = Reglages.get().arbresCarte;
        f.etat = Fiche.SOUCHE;
        f.jeune = null;
        f.abattu = now;
        f.retour = now + (long) (r.repousseMs() * (1.0 + r.hasard() * (2.0 * l.random.nextDouble() - 1.0)));
        f.intact();
        f.etape = f.prise = f.soucheVue = 0;
        if (f.ancre == null && f.sol == 0) {
            f.sol = Ailleurs.sousLePied(l, f.pied);
        }
        if (f.prevue != null) {
            foret.prevoir(f, null, now);
        }
        if (f.cases == null) {
            f.cases = Foret.completes(f.arbre);
        }
        foret.setDirty();
        foret.planifier(f, r.jeune() && Jeunes.de(f.arbre) != null ? f.milieu() : f.retour);
    }

    private static void poserSouche(ServerLevel l, Fiche f) {
        Block s = f.arbre.souche();   // type Block et non Souche : le jar est renommé sans les classes des autres modules
        if (s != null && Troncons.charge(l, f.pied) && libre(l.getBlockState(f.pied))) {
            l.setBlock(f.pied, s.defaultBlockState().setValue(Souche.FACING, f.sens), DRAPEAUX);
        }
    }

    /**
     * Retire du monde les cases de cette forme, et elles seules (jamais celles d'un voisin). {@code la} reçoit celles qui y étaient ;
     * une case dans un tronçon pas complet y est mise aussi, et l'arbre sera comparé au monde à son chargement.
     */
    private static int raser(ServerLevel l, Arbre a, Fiche f, @Nullable BitSet la) {
        int n = 0;
        for (int k = a.nombre() - 1; k >= 0; k--) {
            BlockPos p = a.place(f.pied, f.sens, k);
            if (!Troncons.charge(l, p)) {
                f.verifiee = false;
            } else if (l.getBlockState(p) != a.etat(f.sens, k)) {
                continue;
            } else {
                l.setBlock(p, Blocks.AIR.defaultBlockState(), DRAPEAUX);
                n++;
            }
            if (la != null) {
                la.set(k);
            }
        }
        return n;
    }

    /**
     * Pose les cases voulues (toutes si null) là où la place est libre ; le feuillage s'arrête à deux blocs d'une base. Le tronc prend la
     * place d'un bout de feuillage d'un voisin (un jeune arbre a poussé là entre-temps) : ce voisin le retrouvera s'il le peut. Rend le
     * nombre de cases qui n'ont pas pu être posées.
     */
    private static int planter(ServerLevel l, Foret foret, Fiche f, Arbre a, @Nullable BitSet cases, long now) {
        boolean bases = basesAutour(l, f.pied);
        int manque = 0;
        for (int k = 0; k < a.nombre(); k++) {
            boolean tronc = k < a.forme().troncs();
            if (cases != null && !cases.get(k) && !tronc) {
                continue;
            }
            BlockPos p = a.place(f.pied, f.sens, k);
            BlockState s = l.getBlockState(p);
            if (tronc && feuillage(s) && !Arbre.pied(s, p).equals(f.pied)) {
                noter(l, foret, Arbre.pied(s, p), s, now);
            } else if (!libre(s) && !(k == 0 && s.is(COUCHES))) {
                manque += s == a.etat(f.sens, k) ? 0 : 1;
                continue;
            }
            if (tronc || !bases || !baseAutour(l, p, ELAGAGE, ELAGAGE, ELAGAGE)) {
                l.setBlock(p, a.etat(f.sens, k), DRAPEAUX);
            } else {
                manque++;
            }
        }
        return manque;
    }

    // ------------------------------------------------------------------ place
    /** De l'air, une herbe, une souche... : ce dont un arbre peut prendre la place. */
    private static boolean libre(BlockState s) {
        return s.isAir() || s.canBeReplaced() || s.getBlock() instanceof BushBlock;
    }

    private static boolean feuillage(BlockState s) {
        return s.getBlock() instanceof Arbre && !Arbre.estTronc(s);
    }

    /** Tout le tronc a la place (sa souche, son jeune arbre, du feuillage comptent comme libres), et aucune pièce de base n'est contre lui. */
    private static boolean placeLibre(ServerLevel l, Fiche f, Arbre a, int marge) {
        for (int k = 0; k < a.forme().troncs(); k++) {
            BlockPos p = a.place(f.pied, f.sens, k);
            BlockState s = l.getBlockState(p);
            boolean alui = s == a.etat(f.sens, k) || f.jeune != null && s.getBlock() == f.jeune && Arbre.pied(s, p).equals(f.pied);
            if (!libre(s) && !alui && !feuillage(s) && !(k == 0 && s.is(COUCHES))) {
                return false;
            }
        }
        return marge <= 0 || !basesAutour(l, f.pied) || !baseAutour(l, f.pied.above(), marge, 2, 3);
    }

    /** Quelqu'un (ou un véhicule, un cadavre) se tient là où le tronc va revenir. */
    private static boolean occupee(ServerLevel l, BlockPos pied, Direction sens, Arbre a) {
        AABB b = new AABB(pied).minmax(new AABB(a.place(pied, sens, Math.min(3, a.forme().troncs() - 1)))).inflate(0.6, 0.0, 0.6);
        return !l.getEntities((Entity) null, b, e -> !e.isSpectator() && (e instanceof LivingEntity || e.isPickable() || e.canBeCollidedWith())).isEmpty();
    }

    /** Un bloc de CRac (pièce de base, armoire, coffre...). */
    static boolean deBase(BlockState s) {
        return "crac".equals(s.getBlock().builtInRegistryHolder().key().location().getNamespace());
    }

    /** Une base dans les tronçons à 8 blocs du pied ? (les pièces sont des entités de bloc : une courte liste par tronçon) */
    private static boolean basesAutour(ServerLevel l, BlockPos pied) {
        for (int cx = (pied.getX() - 8) >> 4; cx <= (pied.getX() + 8) >> 4; cx++) {
            for (int cz = (pied.getZ() - 8) >> 4; cz <= (pied.getZ() + 8) >> 4; cz++) {
                LevelChunk c = Troncons.pret(l, cx, cz);
                if (c == null) {
                    continue;
                }
                for (BlockEntity be : c.getBlockEntities().values()) {
                    if (deBase(be.getBlockState())) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    /** Une pièce de base à moins de {@code cote} blocs sur les côtés, {@code bas} dessous et {@code haut} dessus. */
    private static boolean baseAutour(ServerLevel l, BlockPos p, int cote, int bas, int haut) {
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int x = -cote; x <= cote; x++) {
            for (int z = -cote; z <= cote; z++) {
                LevelChunk c = Troncons.pret(l, (p.getX() + x) >> 4, (p.getZ() + z) >> 4);
                if (c == null) {
                    continue;
                }
                for (int y = -bas; y <= haut; y++) {
                    if (deBase(c.getBlockState(m.set(p.getX() + x, p.getY() + y, p.getZ() + z)))) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    static long alea(RandomSource r, int min, int max) {
        return min + r.nextInt(max - min + 1);
    }

    // ------------------------------------------------------------------ bases contre un arbre debout
    /**
     * Un vrai bloc vient de prendre une case de feuillage en {@code p} : les cases de feuillage à deux blocs autour s'écartent aussi
     * (pas de branches dans la pièce qu'on construit). Chaque arbre qui en perd est noté, et les retrouve quand la place est libre.
     */
    static void elaguer(ServerLevel l, Foret foret, BlockPos p, long now) {
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        if (!deBase(etat(l, p))) {
            return;   // une caisse, un coffre : seule sa case est partie
        }
        for (int x = -ELAGAGE; x <= ELAGAGE; x++) {
            for (int y = -ELAGAGE; y <= ELAGAGE; y++) {
                for (int z = -ELAGAGE; z <= ELAGAGE; z++) {
                    BlockPos q = m.set(p.getX() + x, p.getY() + y, p.getZ() + z);
                    BlockState s = etat(l, q);
                    if (feuillage(s)) {
                        noter(l, foret, Arbre.pied(s, q.immutable()), s, now);
                        l.setBlock(q.immutable(), Blocks.AIR.defaultBlockState(), DRAPEAUX);
                    }
                }
            }
        }
    }

    private static BlockState etat(ServerLevel l, BlockPos p) {
        LevelChunk c = Troncons.pret(l, p);
        return c == null ? Blocks.AIR.defaultBlockState() : c.getBlockState(p);
    }

    /** L'arbre debout de cette case ({@code etat}) va perdre, ou vient de perdre, un bout de feuillage : ses cases sont relevées. */
    static void noter(ServerLevel l, Foret foret, BlockPos pied, BlockState etat, long now) {
        Arbre a = (Arbre) etat.getBlock();
        Fiche f = foret.parPied(pied);
        if (f != null && (f.debout() != a || f.etat == Fiche.JEUNE || f.etat == Fiche.SOUCHE)) {
            return;   // un jeune arbre : l'arbre d'origine sait déjà toutes les siennes
        }
        if (f == null || f.etat == Fiche.DEPLACE) {
            if (f == null) {
                f = foret.nouvelle(pied, a, etat.getValue(Arbre.FACING), Fiche.A_COMPLETER);
            }
            f.etat = Fiche.A_COMPLETER;
            f.abattu = 0L;
            f.retour = now + CONTROLE_MS;
            foret.planifier(f, f.retour);
        }
        if (f.cases == null) {
            f.cases = new BitSet(a.nombre());
            for (int k = 0; k < a.nombre(); k++) {
                BlockPos p = a.place(pied, f.sens, k);
                if (!Troncons.charge(l, p) || l.getBlockState(p) == a.etat(f.sens, k)) {
                    f.cases.set(k);
                }
            }
        }
        f.cases.set(a.numero(etat));
        foret.setDirty();
    }
}
