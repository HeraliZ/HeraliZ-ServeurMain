package fr.heraliz.recolte.serveur.arbres;

import fr.heraliz.decors.bloc.Arbre;
import fr.heraliz.decors.bloc.Souche;
import fr.heraliz.noyau.api.Etalement;
import fr.heraliz.noyau.api.Troncons;
import fr.heraliz.recolte.HeralizRecolte;
import fr.heraliz.recolte.reseau.ReseauRecolte;
import fr.heraliz.recolte.serveur.Reglages;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.level.ChunkEvent;
import net.minecraftforge.eventbus.api.EventPriority;

import java.util.ArrayList;
import java.util.List;

/**
 * Les vrais arbres de la carte côté serveur (24/12, nouvelle île ; {@code arbres_carte} de recolte.json) : 25 000 à 38 000 arbres,
 * blocs du terrain ({@code heraliz_decors:arbre_*}), que l'on abat tous à la hache et qui repoussent. Ce qui tourne :
 * <ul>
 *    <li>un coup reçu ({@link Abattage}) : une fiche cherchée par la place du pied, aucun parcours ;</li>
 *    <li>chaque tick : l'échéance la plus proche est-elle passée ? Sinon rien. Au plus {@code examens_par_tick} arbres regardés ;</li>
 *    <li>un tronçon chargé : ses arbres touchés se réveillent (une recherche dans une table) ; la première fois depuis le démarrage, ses
 *    souches sans fiche (arrêt brutal) sont reprises : on lit seulement la palette de chaque tranche, pas ses blocs.</li>
 * </ul>
 * <p><b>Jamais un arbre perdu ni en double.</b> La fiche (enregistrée chaque minute) et le monde (la souche dit quel arbre était là)
 * se rattrapent l'un l'autre après un arrêt brutal : {@link Repousse#verifier}, {@link #scruter}.</p>
 * Fil du serveur seulement.
 */
public final class ArbresServeur {
    private ArbresServeur() {
    }

    /** Enregistrement des fiches s'il y a du nouveau : chaque minute, jamais au tick de la sauvegarde de Minecraft. */
    private static final int SAUVEGARDE = 1200;
    private static final int DECALAGE = Etalement.decalage("recolte.arbres", SAUVEGARDE);

    /** Cases de feuillage prises par une base pendant ce tick : le feuillage autour s'écarte à la fin du tick. */
    private static final List<BlockPos> A_ELAGUER = new ArrayList<>();
    /** Tronçons dont les souches ont déjà été reprises depuis le démarrage. */
    private static final LongOpenHashSet SCRUTES = new LongOpenHashSet();
    static int reprises;
    /** Souches d'un arbre qui a déjà repoussé ailleurs (arrêt brutal) : ôtées au tick suivant leur chargement. */
    private static final List<BlockPos> DE_TROP = new ArrayList<>();
    /** Une place choisie part dans le fichier du monde au plus tôt tant de ticks après la précédente. */
    private static final int PRESSE = 200;
    private static int derniereEcriture;
    /** Temps donné par tick aux arbres dont l'heure est venue : une grande forêt rasée repousse sur plusieurs ticks. */
    private static final long BUDGET_NS = 1_000_000L;
    // depuis le démarrage, pour /recolte info
    private static int passages;
    private static long tempsNs, tempsMaxNs, ecritureMaxNs;
    /**
     * Tronçons à vrais arbres qu'il faut avoir vus pour dire que la carte a les siens : la nouvelle île en montre des centaines autour d'un
     * seul joueur ; quelques arbres plantés par le staff sur l'ancienne carte ne suffisent pas à lui retirer ses arbres à abattre.
     */
    private static final int CARTE_BOISEE = 30;
    /** Tronçons à vrais arbres vus depuis le démarrage (compté tant que la carte n'est pas reconnue). */
    private static int boises;
    /**
     * La carte vient d'être reconnue (dans un chargement de tronçon) : dit à {@code Apparition} au prochain tick, jamais pendant le
     * chargement du monde (le monde principal n'existe pas encore quand Minecraft cherche le point de départ d'une carte neuve : le serveur
     * plantait au démarrage, banc du 24/12).
     */
    private static boolean decouverte;

    public static void brancher() {
        ReseauRecolte.COUP_SERVEUR.brancher(Abattage::coup);
        Arbre.suivre(new Suivi());
        MinecraftForge.EVENT_BUS.addListener(EventPriority.NORMAL, false, ChunkEvent.Load.class, ArbresServeur::troncon);
    }

    /** Ce monde est celui des arbres (la carte), et ils se coupent. */
    static boolean monde(ServerLevel l) {
        Reglages r = Reglages.get();
        return l.dimension() == r.monde && !"entites".equals(r.arbresCarte.mode());
    }

    /**
     * Cette carte a ses vrais arbres : plus aucun arbre à abattre n'est posé par le serveur ({@code Apparition}). Réglage {@code mode} :
     * « carte » toujours, « entites » jamais, « auto » (par défaut) dès que {@link #CARTE_BOISEE} tronçons à vrais arbres ont été chargés
     * (gardé ensuite avec le monde) : l'ancienne carte, qui n'en a pas, ne change pas.
     */
    public static boolean vraisArbres(ServerLevel carte) {
        return switch (Reglages.get().arbresCarte.mode()) {
            case "carte" -> true;
            case "entites" -> false;
            default -> Foret.de(carte).vraisArbres;
        };
    }

    // ------------------------------------------------------------------ cycle du serveur
    public static void demarrer(ServerLevel carte) {
        Foret f = Foret.de(carte);
        int[] n = compter(f);
        HeralizRecolte.LOG.info("[recolte] vrais arbres de la carte : {} ({} entame(s), {} abattu(s), {} jeune(s), {} a completer, {} repousse(s) ailleurs)",
                vraisArbres(carte) ? "oui" : "non", n[Fiche.ENTAMEE], n[Fiche.SOUCHE], n[Fiche.JEUNE], n[Fiche.A_COMPLETER], n[Fiche.DEPLACE]);
    }

    /** Le serveur va s'arrêter, les joueurs sont encore là. */
    public static void avantArret(ServerLevel carte) {
        Abattage.toutFinir();
        A_ELAGUER.clear();
        Foret.de(carte).sauver(carte);
    }

    public static void arreter() {
        Abattage.oublier();
        Foret.oublierTout();
        A_ELAGUER.clear();
        SCRUTES.clear();
        SCRUTES.trim();
        DE_TROP.clear();
        derniereEcriture = passages = 0;
        tempsNs = tempsMaxNs = ecritureMaxNs = 0L;
        decouverte = false;
        Repousse.repousses = Repousse.jeunes = Repousse.rattrapes = Repousse.deplaces = reprises = boises = 0;
    }

    /** Fin de chaque tick. */
    public static void tick(MinecraftServer s, ServerLevel carte) {
        if (decouverte) {
            decouverte = false;
            fr.heraliz.recolte.serveur.Apparition.arbresChanges(s);
        }
        if (!Abattage.rienNeTombe()) {
            Abattage.suivre();
        }
        Foret f = Foret.lue();
        if (f == null) {
            return;
        }
        long now = System.currentTimeMillis();
        if (!A_ELAGUER.isEmpty()) {
            for (BlockPos p : A_ELAGUER) {
                Repousse.elaguer(carte, f, p, now);
            }
            A_ELAGUER.clear();
        }
        if (!DE_TROP.isEmpty() && s.getTickCount() % 20 == 7) {
            for (BlockPos p : DE_TROP) {
                if (f.parAncien(p) != null) {
                    Ailleurs.oterSouche(carte, p);
                }
            }
            DE_TROP.clear();
        }
        Foret.Echeance e = f.prochaine();
        if (e != null && e.quand() <= now) {
            int budget = Reglages.get().arbresCarte.examensParTick();
            long debut = System.nanoTime(), passe = 0L;
            while (e != null && e.quand() <= now && budget > 0 && passe < BUDGET_NS) {
                f.depiler();
                if (e.tour() == e.fiche().tour) {   // sinon : planifiée de nouveau depuis, cette échéance ne compte plus
                    Repousse.traiter(carte, f, e.fiche(), now);
                    budget--;
                    passe = System.nanoTime() - debut;
                }
                e = f.prochaine();
            }
            if (passe > 0L) {
                passages++;
                tempsNs += passe;
                tempsMaxNs = Math.max(tempsMaxNs, passe);
            }
        }
        if (f.isDirty() && (Etalement.tour(s.getTickCount(), SAUVEGARDE, DECALAGE) || f.presse && s.getTickCount() - derniereEcriture >= PRESSE)) {
            derniereEcriture = s.getTickCount();
            long debut = System.nanoTime();
            f.sauver(carte);
            ecritureMaxNs = Math.max(ecritureMaxNs, System.nanoTime() - debut);
        }
    }

    // ------------------------------------------------------------------ tronçons
    /** Un tronçon vient d'être chargé : ses arbres touchés se réveillent, une seconde plus tard (il n'est pas encore tout à fait prêt). */
    private static void troncon(ChunkEvent.Load e) {
        if (!(e.getLevel() instanceof ServerLevel l) || !(e.getChunk() instanceof LevelChunk c) || !monde(l)) {
            return;
        }
        Foret f = Foret.de(l);
        long cle = c.getPos().toLong();
        if (SCRUTES.add(cle)) {
            scruter(l, f, c);
        }
        List<Fiche> ici = f.parTroncon(cle);
        if (ici == null) {
            return;
        }
        long now = System.currentTimeMillis();
        for (Fiche a : ici) {
            a.essais = 0;
            if (a.dort || !a.verifiee || a.force) {
                f.planifier(a, now + Repousse.alea(l.random, 800, 2500));
            }
        }
    }

    /**
     * Souches sans fiche de ce tronçon : l'arbre a été abattu juste avant un arrêt brutal, le tronçon a été enregistré mais pas sa fiche.
     * La souche dit la forme et le sens : une fiche neuve, il repoussera. Au passage : cette carte a-t-elle de vrais arbres ?
     */
    private static void scruter(ServerLevel l, Foret f, LevelChunk c) {
        LevelChunkSection[] tranches = c.getSections();
        boolean boise = false;
        for (int i = 0; i < tranches.length; i++) {
            LevelChunkSection t = tranches[i];
            if (t.hasOnlyAir()) {
                continue;
            }
            if (!f.vraisArbres && !boise && t.maybeHas(s -> s.getBlock() instanceof Arbre) && contient(t)) {
                boise = true;
                if (++boises >= CARTE_BOISEE) {
                    f.vraisArbres = true;
                    f.setDirty();
                    HeralizRecolte.LOG.info("[recolte] cette carte a de vrais arbres : plus d'arbre a abattre pose par le serveur");
                    decouverte = true;
                }
            }
            if (!t.maybeHas(ArbresServeur::souche)) {
                continue;
            }
            int bas = c.getSectionYFromSectionIndex(i) << 4;
            for (int y = 0; y < 16; y++) {
                for (int z = 0; z < 16; z++) {
                    for (int x = 0; x < 16; x++) {
                        BlockState s = t.getBlockState(x, y, z);
                        if (souche(s)) {
                            reprendre(l, f, new BlockPos(c.getPos().getMinBlockX() + x, bas + y, c.getPos().getMinBlockZ() + z), s);
                        }
                    }
                }
            }
        }
    }

    private static boolean contient(LevelChunkSection t) {
        for (int i = 0; i < 4096; i++) {
            if (t.getBlockState(i & 15, i >> 8, i >> 4 & 15).getBlock() instanceof Arbre) {
                return true;
            }
        }
        return false;
    }

    private static boolean souche(BlockState s) {
        return s.getBlock() instanceof Souche && !s.getValue(Souche.DECOR);
    }

    private static void reprendre(ServerLevel l, Foret f, BlockPos p, BlockState s) {
        Arbre a = ((Souche) s.getBlock()).arbre();
        if (a == null || f.parPied(p) != null) {
            return;
        }
        if (f.parAncien(p) != null) {
            DE_TROP.add(p);   // il a déjà repoussé ailleurs : son coin de carte a été enregistré avant
            return;
        }
        Fiche n = f.nouvelle(p, a, s.getValue(Souche.FACING), Fiche.SOUCHE);
        Repousse.abattue(l, f, n, System.currentTimeMillis());
        n.verifiee = false;   // ses voisins ont pu garder un bout de son feuillage
        reprises++;
    }

    // ------------------------------------------------------------------ arbres changés par autre chose que la hache
    private static final class Suivi implements Arbre.Suivi {
        @Override
        public void casePrise(Level n, BlockPos pied, BlockState etat, BlockPos place) {
            if (n instanceof ServerLevel l && monde(l) && l.getServer().isSameThread()) {
                Repousse.noter(l, Foret.de(l), pied, etat, System.currentTimeMillis());
                A_ELAGUER.add(place.immutable());
            }
        }

        @Override
        public void retire(Level n, BlockPos pied, BlockState etat, BlockState neuf) {
            if (!(n instanceof ServerLevel l) || !monde(l) || !l.getServer().isSameThread()) {
                return;
            }
            Foret foret = Foret.de(l);
            Fiche f = foret.parPied(pied);
            if (neuf.isAir()) {
                if (f != null) {
                    foret.oublier(f);   // retiré à la main par le staff : il ne revient pas
                }
            } else if (etat.getBlock() instanceof Arbre a) {
                // une caisse est tombée pile sur le tronc : il repousse, comme abattu, quand la place est libre
                Direction sens = etat.getValue(Arbre.FACING);
                if (f == null || f.debout() != a || f.sens != sens) {
                    f = foret.nouvelle(pied, a, sens, Fiche.SOUCHE);
                }
                Repousse.abattue(l, foret, f, System.currentTimeMillis());
            }
        }
    }

    // ------------------------------------------------------------------ staff et /wipe
    /** Nombre de fiches par état. */
    static int[] compter(Foret f) {
        int[] n = new int[5];
        for (Fiche a : f.toutes()) {
            n[a.etat]++;
        }
        return n;
    }

    /**
     * Tous les arbres reviennent ({@code /wipe tout}, {@code /recolte arbres retablir}) : ceux des coins de carte chargés tout de suite,
     * quelques-uns par tick, même devant un joueur ; les autres au chargement de leur coin de carte. Rend le nombre d'arbres remis.
     */
    public static int toutRetablir(ServerLevel carte) {
        Foret f = Foret.de(carte);
        long now = System.currentTimeMillis();
        int n = 0;
        for (Fiche a : new ArrayList<>(f.toutes())) {
            if (a.etat == Fiche.ENTAMEE && a.cases == null && a.ancre == null) {
                f.oublier(a);
                continue;
            }
            a.force = true;
            a.intact();
            n += a.etat == Fiche.A_COMPLETER ? 0 : 1;
            if (Troncons.charge(carte, a.pied)) {
                f.planifier(a, now);
            }
        }
        f.setDirty();
        return n;
    }

    /** Un terrain de clan à {@code marge} blocs au plus : ni arbre ni gisement ({@link Ailleurs#surTerrain}). */
    public static boolean surTerrain(ServerLevel l, int x, int z, int marge) {
        return Ailleurs.surTerrain(l, x, z, marge);
    }

    /** Noms des formes d'arbres de la carte ({@code /recolte arbres planter}). */
    public static List<String> formes() {
        return Arbre.tous().stream().map(a -> a.forme().nom()).toList();
    }

    /** Un arbre de la carte planté par le staff ; faux si la forme n'existe pas, si le tronc n'a pas la place ou sur un terrain de clan. */
    public static boolean planter(ServerLevel l, BlockPos pied, String forme, Direction sens) {
        for (Arbre a : Arbre.tous()) {
            if (a.forme().nom().equals(forme)) {
                if (Ailleurs.surTerrain(l, pied.getX(), pied.getZ(), Ailleurs.largeur(a)) || !a.poser(l, pied, sens, Repousse.DRAPEAUX)) {
                    return false;
                }
                Foret f = monde(l) ? Foret.de(l) : null;
                Fiche avant = f == null ? null : f.parPied(pied);
                if (avant != null) {
                    f.oublier(avant);
                }
                return true;
            }
        }
        return false;
    }

    /**
     * Tous les arbres à moins de {@code rayon} blocs tombent d'un coup, sans donner de bois (staff : dégager un terrain, essayer la repousse) ; ils repoussent
     * comme les autres. Rend leur nombre.
     */
    public static int raser(ServerLevel l, Vec3 ici, int rayon) {
        if (!monde(l)) {
            return 0;
        }
        Foret f = Foret.de(l);
        long now = System.currentTimeMillis();
        int n = 0;
        BlockPos c = BlockPos.containing(ici);
        for (BlockPos q : BlockPos.betweenClosed(c.offset(-rayon, -24, -rayon), c.offset(rayon, 24, rayon))) {
            BlockState s = Troncons.etat(l, q);
            if (s == null || !(s.getBlock() instanceof Arbre a) || !Arbre.pied(s, q).equals(q) || c.distSqr(new BlockPos(q.getX(), c.getY(), q.getZ())) > rayon * rayon
                    || !Abattage.coupable(l, a, q)) {
                continue;
            }
            BlockPos p = q.immutable();
            Fiche a1 = f.parPied(p);
            if (a1 == null || a1.debout() != a) {
                a1 = f.nouvelle(p, a, s.getValue(Arbre.FACING), Fiche.ENTAMEE);
            }
            Repousse.abattre(l, f, a1, now);
            n++;
        }
        return n;
    }

    /** Le temps passe pour les arbres touchés autour (essais du staff) : comme si tant de minutes s'étaient écoulées. Rend leur nombre. */
    public static int avancer(ServerLevel carte, Vec3 ici, double rayon, int minutes) {
        Foret f = Foret.de(carte);
        long ms = minutes * 60_000L, now = System.currentTimeMillis();
        int n = 0;
        for (Fiche a : new ArrayList<>(f.toutes())) {
            double dx = a.pied.getX() + 0.5 - ici.x, dz = a.pied.getZ() + 0.5 - ici.z;
            if (dx * dx + dz * dz <= rayon * rayon) {
                a.vieillir(ms);
                if (!a.dort) {
                    f.planifier(a, now);
                }
                n++;
            }
        }
        f.setDirty();
        return n;
    }

    /** Pour /recolte info : ticks où des arbres ont été regardés, temps moyen et au plus (ms), écriture du fichier au plus (ms). */
    public static double[] temps() {
        return new double[]{passages, passages == 0 ? 0.0 : tempsNs / 1e6 / passages, tempsMaxNs / 1e6, ecritureMaxNs / 1e6};
    }

    /**
     * Pour /recolte info : {entamés, abattus, jeunes, à compléter, minutes avant le prochain retour (-1 : aucun), abattus et repoussés depuis le démarrage,
     * repoussés ailleurs que sur la carte d'origine}.
     */
    public static int[] etat(ServerLevel carte) {
        Foret f = Foret.de(carte);
        int[] n = compter(f);
        long now = System.currentTimeMillis(), pres = Long.MAX_VALUE;
        for (Fiche a : f.toutes()) {
            if (a.etat == Fiche.SOUCHE || a.etat == Fiche.JEUNE) {
                pres = Math.min(pres, a.retour);
            }
        }
        return new int[]{n[Fiche.ENTAMEE], n[Fiche.SOUCHE], n[Fiche.JEUNE], n[Fiche.A_COMPLETER],
                pres == Long.MAX_VALUE ? -1 : (int) Math.max(0L, (pres - now + 59_999L) / 60_000L), Abattage.abattus, Repousse.repousses, n[Fiche.DEPLACE]};
    }
}
