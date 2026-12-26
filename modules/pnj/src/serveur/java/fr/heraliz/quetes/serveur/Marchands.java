package fr.heraliz.quetes.serveur;

import com.mojang.logging.LogUtils;
import fr.heraliz.quetes.Texte;
import fr.heraliz.quetes.entite.Pnj;
import fr.heraliz.quetes.objet.Bourse;
import fr.heraliz.quetes.objet.ObjetQuete;
import fr.heraliz.quetes.reseau.Reseau;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.TagParser;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.registries.ForgeRegistries;
import org.slf4j.Logger;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * Marchands (clé « marchand » du fichier d'un PNJ) : vendeurs (soins, nourriture, accessoires) et racheteurs (objets de
 * valeur, composants). Tout est décidé ici : prix, solde, objets pris et donnés ; l'écran du joueur ne fait que montrer
 * et demander. Paiements par HeraliZ Économie ({@link Ponts}).
 */
final class Marchands {
    private static final Logger LOG = LogUtils.getLogger();
    /** Marchand ouvert par chaque joueur (identifiant de l'entité PNJ). */
    private static final Map<UUID, Integer> OUVERTS = new HashMap<>();

    private Marchands() {
    }

    static void oublier(UUID u) {
        OUVERTS.remove(u);
        CADENCE.remove(u);
    }

    static void vider() {
        OUVERTS.clear();
        CADENCE.clear();
    }

    /**
     * Au plus {@value #OPERATIONS_PAR_SECONDE} achats, ventes ou échanges par seconde et par joueur (21/11, audit) : chacun
     * écrit le joueur, et souvent les comptes, sur le disque, sur le fil du serveur ; un jeu modifié qui en envoyait des
     * dizaines par seconde (une brindille à la fois) faisait ramer tout le serveur. Comme le recycleur de la carte (4 clics
     * par seconde) et la banque du clan. Le panneau d'achat n'en envoie jamais plus de deux par seconde ; une demande en
     * trop est ignorée (rien n'est pris ni donné, l'écran garde l'état du serveur).
     */
    private static final int OPERATIONS_PAR_SECONDE = 4;
    /** Joueur -> {début de la fenêtre d'une seconde (ms), opérations dans cette fenêtre}. */
    private static final Map<UUID, long[]> CADENCE = new HashMap<>();

    /** Cette opération passe la cadence (comptée même si elle est ensuite refusée pour une autre raison). */
    static boolean cadence(ServerPlayer p) {
        long t = System.currentTimeMillis();
        long[] c = CADENCE.computeIfAbsent(p.getUUID(), k -> new long[2]);
        if (t - c[0] >= 1000 || t < c[0]) {
            c[0] = t;
            c[1] = 0;
        }
        return ++c[1] <= OPERATIONS_PAR_SECONDE;
    }

    private static final String CLE_COMBAT = "heralisz:combat_jusqua", DRAPEAU_MATCH = "heralisz:en_match";

    /**
     * Ce qui empêche ce joueur de commercer maintenant (achat, vente, échange), ou null (Quêtes 1.11.0, mêmes règles que
     * /boutique et /trade de HeraliZ Grades) : en match, en combat, à terre, pendant le tutoriel des bases, et sur la carte
     * (overworld) en survie : les marchands ne servent qu'au spawn. Créatif (staff qui essaie) : jamais bloqué. 21/11 (audit
     * des duplications) : « en match » compte aussi un inventaire mis de côté par le ClashWar (marque de son Coffre, règle
     * commune du noyau).
     */
    static Texte empechement(ServerPlayer p) {
        if (p.isCreative()) return null;
        if (p.getPersistentData().getBoolean(DRAPEAU_MATCH) || p.level().dimension().location().getNamespace().equals("heraliz_clashwar")
                || ObjetsARendre.retenuParMatch(p)) {
            return Texte.cle("heraliz_quetes.marchand.regle.match");
        }
        if (p.getPersistentData().getLong(CLE_COMBAT) > System.currentTimeMillis()) return Texte.cle("heraliz_quetes.marchand.regle.combat");
        if (Ponts.aTerre(p)) return Texte.cle("heraliz_quetes.marchand.regle.a_terre");
        if (p.level().dimension().location().toString().equals("crac:bases") || p.level().dimension().location().toString().equals("crac:tuto")) return Texte.cle("heraliz_quetes.marchand.regle.tutoriel");
        if (p.level().dimension() == net.minecraft.world.level.Level.OVERWORLD) return Texte.cle("heraliz_quetes.marchand.regle.carte");
        return null;
    }

    /** Ouvre (ouvrir = vrai) ou met à jour l'écran du marchand. */
    static void envoyer(ServerPlayer p, Pnj ent, Defs.Pnj def, boolean ouvrir) {
        Defs.Marchand m = def.marchand;
        if (m == null) return;
        if (ouvrir) {
            Texte refus = empechement(p);
            if (refus != null) {
                Moteur.notif(p, refus, 0xFF6B6B);
                return;
            }
        }
        if (m.recyclage) {
            if (ouvrir) Recyclage.ouvrir(p, ent);
            return;
        }
        // commissaire-priseur (28/10) : l'hôtel des ventes de HeraliZ Grades, avec ses propres règles (au spawn seulement)
        if (m.hdv) {
            if (ouvrir) Ponts.hdv(p);
            return;
        }
        OUVERTS.put(p.getUUID(), ent.getId());
        List<Reseau.Article> articles = new ArrayList<>();
        int[] prix = new int[Reseau.CASES], rar = new int[Reseau.CASES], pts = new int[Reseau.CASES];
        java.util.Arrays.fill(pts, -1);
        int raison = 0;
        if (m.troc) {
            // il ne fait que des échanges : ni articles ni prix de rachat
        } else if (m.rachat) {
            Map<String, Long> ventes = SaisonQuetes.ventes();
            boolean objetEvenement = false;
            for (int i = 0; i < Reseau.CASES; i++) {
                ItemStack s = p.getInventory().items.get(i);
                long pb = Bourses.valeur(s);
                if (pb >= 0) {
                    // bourse de hérals (18/11) : ce qu'elle contient ; 0 si elle ne vaut rien (revendue, copie)
                    prix[i] = (int) Math.min(Integer.MAX_VALUE, pb);
                    rar[i] = Ponts.rarete(s);
                    continue;
                }
                long pe = ObjetsEvenements.prix(s);
                if (pe >= 0) {
                    // objet d'événement (25/10) : son prix et ses points, jamais les règles de rareté du marchand ; 11/11 : -2
                    // pour un objet d'essai (staff), dit au survol (avant : aucune ligne, on croyait les points cassés)
                    prix[i] = (int) Math.min(Integer.MAX_VALUE, pe);
                    pts[i] = pe <= 0 ? -1 : ObjetsEvenements.essai(s) ? -2 : ObjetsEvenements.points(s);
                    objetEvenement |= pe > 0;
                } else {
                    prix[i] = (int) Math.min(Integer.MAX_VALUE, prixRachat(m, s, ventes));
                }
                rar[i] = s.isEmpty() ? -1 : Ponts.rarete(s);
            }
            if (objetEvenement) raison = ObjetsEvenements.raisonSansPoints(p);
        } else {
            for (int i = 0; i < m.articles.size(); i++) {
                ItemStack s = objet(m.articles.get(i), 1);
                if (s.isEmpty()) continue;
                // prix affiché = prix payé : avec l'économie de la bêta (03/11, Ponts.prixAchat)
                articles.add(new Reseau.Article(i, s, Ponts.prixAchat(m.articles.get(i).prix()), Ponts.rarete(s)));
            }
        }
        Reseau.envoyer(p, new Reseau.Boutique(ent.getId(), ouvrir, def.nom.vide() ? ent.nom() : def.nom, def.role,
                Ponts.solde(p.getUUID()), m.rachat && !m.troc, articles, prix, rar, m.troc, Echanges.vue(p, m), pts, raison));
    }

    /** Le marchand que le joueur a ouvert, s'il est toujours là, à portée, et marchand ; sinon null. */
    static Defs.Pnj verifier(ServerPlayer p, int entite) {
        Integer ouvert = OUVERTS.get(p.getUUID());
        if (ouvert == null || ouvert != entite || !p.isAlive()) return null;
        Entity e = p.level().getEntity(entite);
        if (!(e instanceof Pnj pnj) || e.distanceToSqr(p) > 8 * 8) return null;
        Defs.Pnj def = Catalogue.pnj(pnj.pnjId());
        return def == null || def.marchand == null ? null : def;
    }

    /**
     * Achat d'un article, confirmé par le joueur dans le panneau de l'écran du marchand (19/11, demande du propriétaire :
     * « un panneau de sécurité au cas où on clique par erreur, et combien on en veut : 500 brindilles, c'est 500 clics »).
     * Le serveur revérifie tout, et c'est tout ou rien :
     * <ul>
     * <li>quantité de 1 à {@link Reseau#ACHAT_MAX} (le panneau n'envoie jamais autre chose : un paquet hors bornes est
     * ignoré, rien ne bouge) ;</li>
     * <li>prix à l'unité : celui que le joueur a vu et confirmé ; s'il a changé entre-temps (marchand modifié au Registre,
     * /recharger quetes, économie de la bêta), rien n'est acheté et l'écran est remis à jour ;</li>
     * <li>place : tout le lot doit tenir dans l'inventaire AVANT de payer (sinon refus : jamais d'objet au sol, 02/11) ;</li>
     * <li>hérals : retirés d'un coup par l'économie (solde trop bas : refus, rien n'est pris) ; puis le lot est donné.</li>
     * </ul>
     * Les marchands n'ont ni stock ni limite par jour : rien d'autre à compter.
     */
    static void achat(ServerPlayer p, Reseau.Achat a) {
        if (!cadence(p)) return;
        Defs.Pnj def = verifier(p, a.entite());
        if (def == null || def.marchand.rachat || def.marchand.troc || a.index() < 0 || a.index() >= def.marchand.articles.size()) return;
        if (a.quantite() < 1 || a.quantite() > Reseau.ACHAT_MAX) return;
        Texte refus = empechement(p);
        if (refus != null) {
            Moteur.notif(p, refus, 0xFF6B6B);
            return;
        }
        Defs.ArticleDef art = def.marchand.articles.get(a.index());
        int q = a.quantite();
        ItemStack modele = objet(art, 1);
        if (modele.isEmpty()) return;
        // 03/11 : prix de l'économie de la bêta (le même qu'à l'écran) ; 19/11 : le prix confirmé, sinon rien
        long unite = Ponts.prixAchat(art.prix());
        if (unite != a.prix()) {
            Moteur.notif(p, Texte.cle("heraliz_quetes.notif.prix_change", Ponts.texteObjet(modele)), 0xFF6B6B);
            envoyerA(p, a.entite(), def);
            return;
        }
        long total = unite * q;
        // 02/11 (audit point 23) : sans la place pour tout le lot, l'achat est refusé avant de payer (avant, le reste
        // tombait au sol)
        List<ItemStack> lot = lot(modele, q, def.id);
        if (!ObjetsARendre.tiennent(p.getInventory(), lot)) {
            Moteur.notif(p, Texte.cle("heraliz_quetes.notif.place_achat", Texte.brut(q), Ponts.texteObjet(modele)), 0xFF6B6B);
            return;
        }
        if (!Ponts.retirer(p.getUUID(), total, "Achat : " + art.objet() + " x" + q)) {
            Moteur.notif(p, Texte.cle("heraliz_quetes.notif.pas_assez", Texte.brut(Ponts.nombre(total))), 0xFF6B6B);
            return;
        }
        // place vérifiée avant le paiement ; par sécurité, un reste attendrait de la place (jamais au sol)
        for (ItemStack s : lot) ObjetsARendre.donner(p, s);
        // 19/11 (audit des duplications, B3) : hérals sortis du compte écrits d'abord, puis le joueur avec ses achats ; avant,
        // si le joueur était écrit avant le compte (sous 60 s), un plantage rendait les hérals ET gardait l'achat
        Ponts.sauvegarderEconomie();
        Ponts.sauverJoueur(p);
        p.playNotifySound(SoundEvents.ITEM_PICKUP, SoundSource.PLAYERS, 0.7F, 1.0F);
        Moteur.notif(p, Texte.cle("heraliz_quetes.notif.achete", Texte.brut(q), Ponts.texteObjet(modele),
                Texte.brut(Ponts.nombre(total))), 0xE8C36A);
        LOG.info("[heraliz_quetes] {} achète {} x{} à {} pour {} hérals", p.getGameProfile().getName(), art.objet(), q, def.id, total);
        envoyerA(p, a.entite(), def);
    }

    /**
     * Le lot de {@code n} objets d'un achat, en piles pleines (19/11 : 500 brindilles = 8 piles, plus 500 objets un par un).
     * Chaque pile est un exemplaire neuf ({@link Ponts#exemplaire} : bons de HeraliZ Grades) ; un objet que l'exemplaire
     * change (un bon reçoit son numéro) est donné un par un, pour que chacun ait le sien.
     */
    private static List<ItemStack> lot(ItemStack modele, int n, String pnj) {
        ItemStack essai = modele.copy();
        Ponts.exemplaire(essai, "marchand " + pnj);
        int max = ItemStack.isSameItemSameTags(essai, modele) ? Math.max(1, modele.getMaxStackSize()) : 1;
        List<ItemStack> lot = new ArrayList<>((n + max - 1) / max);
        for (int reste = n; reste > 0; reste -= max) {
            ItemStack s = modele.copy();
            s.setCount(Math.min(max, reste));
            Ponts.exemplaire(s, "marchand " + pnj);
            lot.add(s);
        }
        return lot;
    }

    static void vente(ServerPlayer p, Reseau.Vente v) {
        if (!cadence(p)) return;
        Defs.Pnj def = verifier(p, v.entite());
        if (def == null || !def.marchand.rachat || def.marchand.troc) return;
        Texte refus = empechement(p);
        if (refus != null) {
            Moteur.notif(p, refus, 0xFF6B6B);
            return;
        }
        // 25/10 : économie injoignable = rien n'est pris (avant, les objets partaient sans être payés)
        if (!Ponts.economie()) {
            Moteur.notif(p, Texte.cle("heraliz_quetes.notif.economie_absente"), 0xFF6B6B);
            return;
        }
        // 26/12 (accord du propriétaire) : « Tout vendre » ne part pas avec la tenue et les armes sans l'avoir demandé ; ce sont les objets du serveur
        // qui comptent, jamais ce que dit le jeu du joueur
        List<Integer> cases = v.cases();
        if (v.mode() == Reseau.VENTE_TOUT || v.mode() == Reseau.VENTE_SAUF_TENUE) {
            List<Integer> reste = new ArrayList<>();
            int personnels = 0;
            Map<String, Long> prix = SaisonQuetes.ventes();
            for (int c : new LinkedHashSet<>(cases)) {
                if (c < 0 || c >= Reseau.CASES) continue;
                ItemStack s = p.getInventory().items.get(c);
                if (s.isEmpty()) continue;
                if (Ponts.tenueOuArme(s) && prixRachat(def.marchand, s, prix) > 0) personnels += s.getCount();
                else reste.add(c);
            }
            if (v.mode() == Reseau.VENTE_TOUT && personnels > 0) {
                Reseau.envoyer(p, new Reseau.DemandeVente(v.entite(), cases, personnels, prevu(p, def.marchand, cases, prix), prevu(p, def.marchand, reste, prix)));
                return;
            }
            if (v.mode() == Reseau.VENTE_SAUF_TENUE) cases = reste;
        }
        long total = 0, horsBoutique = 0, pointsEvenement = 0;
        int nombre = 0, essais = 0, sansPoints = 0, boursesRefusees = 0;
        Map<String, Long> ventes = SaisonQuetes.ventes();
        // 21/11 (validation de l'audit) : un compte ne dépasse jamais son plafond (10 000 000 hérals) et l'économie coupait le
        // dépôt sans rien dire : Mila prenait tous les objets sans tout payer. Le total est maintenant compté d'abord, sans rien
        // changer (bourses, objets d'événement, rachat) ; s'il ne tient pas sur le compte, rien n'est pris
        if (prevu(p, def.marchand, cases, ventes) > Ponts.place(p.getUUID())) {
            Moteur.notif(p, Texte.cle("heraliz_quetes.notif.compte_plein", Texte.brut(Ponts.nombre(Math.max(0, Ponts.plafond())))), 0xFF6B6B);
            envoyerA(p, v.entite(), def);
            return;
        }
        for (int c : new LinkedHashSet<>(cases)) {
            if (c < 0 || c >= Reseau.CASES) continue;
            ItemStack s = p.getInventory().items.get(c);
            if (s.getItem() instanceof Bourse) {
                // bourse de hérals (18/11) : numéro effacé du registre AVANT le paiement (une copie ne paie jamais deux
                // fois) ; ni points de saison ni quête du jour « vendre » (ce sont des hérals déjà gagnés)
                long vb = Bourses.encaisser(p, s);
                if (vb <= 0) {
                    boursesRefusees++;
                    continue;
                }
                total += vb;
                nombre++;
                p.getInventory().items.set(c, ItemStack.EMPTY);
                continue;
            }
            long pe = ObjetsEvenements.prix(s);
            if (pe >= 0) {
                // objet d'événement (25/10) : noté vendu par le module des événements AVANT le paiement, points au clan
                boolean essai = pe > 0 && ObjetsEvenements.essai(s);
                long[] r = pe > 0 ? ObjetsEvenements.vendre(p, s) : null;
                if (r == null) continue;
                total += r[0];
                pointsEvenement += r[1];
                if (essai) essais++;
                else if (r[1] <= 0) sansPoints++;
                nombre++;
                p.getInventory().items.set(c, ItemStack.EMPTY);
                continue;
            }
            long u = prixRachat(def.marchand, s, ventes);
            if (u <= 0) continue;
            total += u * s.getCount();
            // points de saison : seulement pour ce qu'aucun marchand ne vend (acheter puis revendre ne fait pas de points)
            if (!SaisonQuetes.vendu(ventes, s)) horsBoutique += u * s.getCount();
            nombre += s.getCount();
            p.getInventory().items.set(c, ItemStack.EMPTY);
        }
        if (boursesRefusees > 0) Moteur.notif(p, Texte.cle("heraliz_quetes.bourse.refusee"), 0xFF6B6B);
        if (nombre == 0) return;
        if (!Ponts.deposer(p.getUUID(), total, "vente:" + def.id)) {
            LOG.error("[heraliz_quetes] vente de {} : {} hérals NON versés (économie absente)", p.getGameProfile().getName(), total);
        } else {
            SaisonQuetes.vente(p, horsBoutique);
            Journalieres.vente(p, horsBoutique);
        }
        // 23/10 : objets partis et hérals versés écrits tout de suite (un arrêt brutal ne rend plus les deux) : le joueur
        // sans les objets d'abord, puis les hérals (02/11 : avant, les hérals n'étaient écrits qu'à l'autosave suivante,
        // jusqu'à 60 s plus tard ; un plantage dans ce délai perdait les objets ET les hérals)
        Ponts.sauverJoueur(p);
        Ponts.sauvegarderEconomie();
        p.playNotifySound(SoundEvents.EXPERIENCE_ORB_PICKUP, SoundSource.PLAYERS, 0.6F, 1.2F);
        Moteur.notif(p, Texte.cle("heraliz_quetes.notif.vendu", Texte.brut(nombre), Texte.brut(Ponts.nombre(total))), 0xE8C36A);
        if (pointsEvenement > 0) Moteur.notif(p, Texte.cle("heraliz_quetes.notif.points_evenement", Texte.brut(pointsEvenement)), 0x7BD88F);
        // 11/11 : un objet d'événement vendu sans points dit pourquoi (objet d'essai du staff, ou la raison de la saison)
        if (essais > 0) Moteur.notif(p, Texte.cle("heraliz_quetes.notif.objet_essai"), 0xE8B34A);
        if (sansPoints > 0) {
            int raison = ObjetsEvenements.raisonSansPoints(p);
            Moteur.notif(p, Texte.cle(raison == 0 ? "gui.heraliz_quetes.marchand.sans_points.plafond" : "gui.heraliz_quetes.marchand.sans_points." + raison),
                    0xE8B34A);
        }
        LOG.info("[heraliz_quetes] {} vend {} objets à {} pour {} hérals", p.getGameProfile().getName(), nombre, def.id, total);
        envoyerA(p, v.entite(), def);
    }

    /** Ce que paierait la vente de ces cases (au plus : une bourse ou un objet refusés ensuite ne paient rien), sans rien changer. */
    private static long prevu(ServerPlayer p, Defs.Marchand m, List<Integer> cases, Map<String, Long> ventes) {
        long prevu = 0;
        for (int c : new LinkedHashSet<>(cases)) {
            if (c < 0 || c >= Reseau.CASES) continue;
            ItemStack s = p.getInventory().items.get(c);
            long b = Bourses.valeur(s);
            if (b >= 0) {
                prevu += b;
                continue;
            }
            long pe = ObjetsEvenements.prix(s);
            if (pe >= 0) {
                prevu += pe;
                continue;
            }
            long u = prixRachat(m, s, ventes);
            if (u > 0) prevu += u * s.getCount();
        }
        return prevu;
    }

    static void envoyerA(ServerPlayer p, int entite, Defs.Pnj def) {
        if (p.level().getEntity(entite) instanceof Pnj ent) envoyer(p, ent, def, false);
    }

    /**
     * Prix de rachat à l'unité (0 : il ne le prend pas). Règle des propriétaires (25/10, pour toujours) : un objet qu'un
     * marchand vend au prix P (fichiers ou changements en jeu au Registre, {@code ventes}) est racheté au plus 50 % de P
     * (arrondi en dessous), donc min(prix de sa règle de rareté, P / 2) ; plus petit P si plusieurs marchands le vendent.
     * 23/10 : brindilles achetées 2 hérals au Bâtisseur, revendues 8 à Mila, sans limite. Un objet reçu par un échange
     * (P = 0) n'est jamais racheté : échanger puis revendre ne fait pas d'hérals.
     */
    static long prixRachat(Defs.Marchand m, ItemStack s, Map<String, Long> ventes) {
        long regle = prixRachat(m, s);
        if (regle <= 0) return 0;
        // économie de la bêta (03/11) : facteur « rachat » (1 par défaut) ; le plafond des 50 % ci-dessous compte le prix
        // d'achat réduit (SaisonQuetes.ventes), donc acheter puis revendre fait toujours perdre au moins la moitié
        double facteur = Ponts.beta("rachat");
        if (facteur != 1.0) regle = Math.max(1, Math.round(regle * facteur));
        long achat = SaisonQuetes.prixVente(ventes, s);
        return achat < 0 ? regle : Math.min(regle, achat / 2);
    }

    /** Le meilleur prix de rachat de cet objet chez tous les racheteurs (plafond des 50 % compris), 0 si aucun ne le prend. */
    static long meilleurRachat(ItemStack s, Map<String, Long> ventes) {
        long best = 0;
        for (Defs.Pnj d : Catalogue.tous()) {
            if (d.marchand != null && d.marchand.rachat && !d.marchand.troc) best = Math.max(best, prixRachat(d.marchand, s, ventes));
        }
        return best;
    }

    /** Prix de la règle seule, sans regarder les ventes. La première règle dont le tag correspond fixe le prix. */
    static long prixRachat(Defs.Marchand m, ItemStack s) {
        // objets à vie, prêtés par un match, à camo à vie, de quête : jamais rachetés (1.11.0)
        if (s.isEmpty() || s.getItem() instanceof ObjetQuete || Echanges.interdit(s)) return 0;
        for (Defs.Regle r : m.regles) {
            if (r.tag().startsWith("=")) {
                // règle d'un seul objet (ajoutée en jeu)
                ResourceLocation id = ForgeRegistries.ITEMS.getKey(s.getItem());
                if (id == null || !r.tag().substring(1).equals(id.toString())) continue;
            } else {
                ResourceLocation rl = ResourceLocation.tryParse(r.tag().startsWith("#") ? r.tag().substring(1) : r.tag());
                if (rl == null || !s.is(TagKey.create(Registries.ITEM, rl))) continue;
            }
            int rang = Ponts.rarete(s);
            String nom = rang < 0 ? "commun" : rang == 5 ? "mythique" : Ponts.RARETES.get(rang);
            Long v = r.prix().get(nom);
            if (v == null && rang == 5) v = r.prix().get("unique");
            long prix = v == null ? 0 : Math.max(0, v);
            return r.selonEtatMin() >= 0 ? selonEtat(prix, Recyclage.etatPct(s), r.selonEtatMin()) : prix;
        }
        return 0;
    }

    /**
     * Prix d'un objet selon son état (02/11, choix du propriétaire : Mila rachetait une arme ruinée au prix d'une neuve) :
     * prix x état (usure d'une arme TaCZ, durabilité, 100 % sinon), jamais moins de {@code minPct} % du prix, 1 héral au
     * moins. Une arme à 50 % se revend moitié prix ; à 0 %, 10 % du prix avec {@code minPct} = 10.
     */
    static long selonEtat(long prix, int etatPct, int minPct) {
        if (prix <= 0) return 0;
        int pct = Math.max(minPct, Math.min(100, etatPct));
        return Math.max(1, Math.round(prix * pct / 100.0));
    }

    private static final Map<Defs.ArticleDef, ItemStack> CACHE = new HashMap<>();

    static void oublierCache() {
        CACHE.clear();
        SaisonQuetes.oublierVentes();
    }

    /** L'objet d'un article (vide si l'identifiant est inconnu). */
    static ItemStack objet(Defs.ArticleDef a, int n) {
        ItemStack s = CACHE.computeIfAbsent(a, k -> {
            ResourceLocation rl = ResourceLocation.tryParse(k.objet());
            Item it = rl == null ? null : ForgeRegistries.ITEMS.getValue(rl);
            if (it == null || it == Items.AIR) {
                LOG.warn("[heraliz_quetes] marchand : objet inconnu {}", k.objet());
                return ItemStack.EMPTY;
            }
            ItemStack st = new ItemStack(it);
            if (!k.nbt().isEmpty()) {
                try {
                    st.setTag(TagParser.parseTag(k.nbt()));
                } catch (Exception ex) {
                    LOG.warn("[heraliz_quetes] marchand : données illisibles pour {} : {}", k.objet(), ex.getMessage());
                }
            }
            return st;
        });
        if (s.isEmpty()) return ItemStack.EMPTY;
        ItemStack c = s.copy();
        c.setCount(n);
        return c;
    }
}
