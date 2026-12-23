package fr.heraliz.grades.serveur;

import fr.heraliz.grades.Grade;
import net.minecraft.server.level.ServerPlayer;

import java.util.UUID;

/**
 * API des grades pour nos autres mods (côté serveur seulement ; appelée par réflexion, par exemple par la zone VIP du
 * casino). Ne jamais renommer cette classe ni changer ses signatures. Fil serveur seulement.
 */
public final class GradesApi {
    private GradesApi() {
    }

    /**
     * Rang du grade de la boutique du joueur : 0 aucun (Survivant), 1 Rescapé, 2 Traqueur, 3 Roi de la Zone. 0 aussi
     * hors d'un serveur démarré ou si le fichier des grades est illisible.
     */
    public static int rangBoutique(UUID joueur) {
        RegistreGrades r = ServeurGrades.registre;
        if (r == null || joueur == null) return 0;
        RegistreGrades.Fiche f = r.fiche(joueur);
        return f == null || f.boutique() == null ? 0 : f.boutique().rang;
    }

    /**
     * Vrai si quelques jours du grade de la boutique {@code grade} ne donneraient rien à ce joueur : il en a déjà un à vie, au
     * moins aussi haut (même règle que {@link RegistreGrades#acheter}, réponse VIE_DEJA). Les caisses ne tirent pas ce lot
     * pour lui (23/12).
     */
    public static boolean gradeSansEffet(UUID joueur, String grade) {
        RegistreGrades r = ServeurGrades.registre;
        RegistreGrades.Fiche f = r == null || joueur == null ? null : r.fiche(joueur);
        Grade g = Grade.parId(grade);
        return g != null && f != null && f.boutique() != null && f.finBoutique() == 0L && g.rang <= f.boutique().rang;
    }

    /**
     * Valeur d'une permission de grade pour ce joueur (2.0.0, réglée dans l'éditeur des grades) : le meilleur réglage de
     * ses grades, sinon celui de Survivant. Clés : {@code tpa_recharge}, {@code tpa_delai}, {@code home_recharge},
     * {@code rtp_recharge} (secondes), {@code homes} (nombre), {@code planque_lignes}, {@code coffre_vip_lignes} (lignes de
     * 9 cases, 0 = pas d'accès), {@code zones_vip} (0 ou 1) ; depuis le 22/10 : {@code tp_reduction} (pourcentage retiré
     * au délai du /home), {@code coffre_vip_cases} (cases du coffre VIP, 0 à 54, remplace {@code coffre_vip_lignes}),
     * {@code nick} et {@code chat_couleur} (0 ou 1). -1 pour une clé inconnue ou hors d'un serveur démarré.
     * Lue par réflexion par CRac (homes, recharges) et HeraliZ Utils (coffres personnels).
     */
    public static int perm(UUID joueur, String cle) {
        fr.heraliz.grades.PermsGrades.Perm p = fr.heraliz.grades.PermsGrades.parCle(cle);
        if (p == null || joueur == null || ServeurGrades.registre == null) return -1;
        return PermsServeur.valeur(joueur, p);
    }

    /**
     * Joueurs qui ont un grade du staff (05/11, wipe de la réouverture de HeraliZ Quêtes, par réflexion) : uuid → {identifiant
     * du grade du staff (« fondateur », « admin »...), dernier pseudo connu}, connectés ou non, tels qu'enregistrés dans
     * {@code heraliz_grades/grades.json}. null si les grades ne sont pas chargés ou si le fichier est illisible : on ne peut
     * alors pas savoir qui est du staff (l'appelant doit refuser ce qui en dépend).
     */
    public static java.util.Map<UUID, String[]> staff() {
        RegistreGrades r = ServeurGrades.registre;
        if (r == null || r.illisible()) return null;
        java.util.Map<UUID, String[]> m = new java.util.LinkedHashMap<>();
        for (java.util.Map.Entry<UUID, RegistreGrades.Fiche> e : r.tous()) {
            Grade s = e.getValue().staff();
            if (s != null) m.put(e.getKey(), new String[]{s.id, e.getValue().nom()});
        }
        return m;
    }

    /** Identifiant du grade affiché du joueur (« traqueur », « helper »... ; « survivant » par défaut). */
    public static String gradeAffiche(UUID joueur) {
        RegistreGrades r = ServeurGrades.registre;
        return r == null || joueur == null ? Grade.SURVIVANT.id : r.affiche(joueur).id;
    }

    /**
     * Grade affiché du joueur pour son profil (19/11, {@code /profil} de HeraliZ Clans, par réflexion) : {identifiant, nom
     * français, anglais, russe, couleur en hexadécimal RRGGBB, famille (STAFF, BOUTIQUE, SPECIAL, BASE, SOUTIEN)}. Null hors
     * d'un serveur démarré.
     */
    public static String[] gradeAfficheTextes(UUID joueur) {
        RegistreGrades r = ServeurGrades.registre;
        if (r == null || joueur == null) return null;
        Grade g = r.affiche(joueur);
        return new String[]{g.id, g.nomFr == null ? "" : g.nomFr, g.nomEn == null ? "" : g.nomEn, g.nomRu == null ? "" : g.nomRu,
                String.format(java.util.Locale.ROOT, "%06X", g.couleur & 0xFFFFFF), g.type == null ? "" : g.type.name()};
    }

    /**
     * Vrai si le joueur est caché par vanish du staff (2.7.0) : à ne pas montrer aux joueurs qui ne sont pas du staff (listes,
     * comptes de joueurs en ligne). Lisible par réflexion par nos autres mods.
     */
    public static boolean cache(UUID joueur) {
        return VanishServeur.cache(joueur);
    }

    /**
     * Vrai si ce joueur voit le staff caché (21/11 : staff connecté sur AuthMe, comme pour le tab) : seuls ceux-là reçoivent
     * la ligne d'un caché dans les listes de nos autres mods (tags des clans, liste vocale de CaraCrea) et entendent sa
     * voix. Lisible par réflexion par nos autres mods.
     */
    public static boolean voitLesCaches(ServerPlayer joueur) {
        return joueur != null && VanishServeur.voitLesCaches(joueur);
    }

    /**
     * Vrai si le joueur est connecté sur AuthMe (serveur cracké ; toujours vrai sinon). AuthMe injoignable : faux. Sert aux
     * commandes réservées (par exemple /inspecter de HeraliZ Utils) : un pseudo d'op ne vaut rien avant le /login.
     */
    public static boolean authentifie(ServerPlayer joueur) {
        return joueur != null && PontBukkit.authentifie(joueur);
    }

    /**
     * Le joueur a-t-il le grade du staff « fondateur », connecté à son compte (AuthMe) ? 14/11 : établi et artisanat réservés
     * aux fondateurs, lu par réflexion par HeraliZ Loot ({@code fr.heraliz.loot.CraftReserve}). Faux hors d'un serveur démarré.
     */
    public static boolean fondateur(ServerPlayer joueur) {
        RegistreGrades r = ServeurGrades.registre;
        RegistreGrades.Fiche f = r == null || joueur == null ? null : r.fiche(joueur.getUUID());
        return f != null && f.staff() == Grade.FONDATEUR && authentifie(joueur);
    }

    /**
     * Nom d'un objet tel que le joueur le voit, pour un message envoyé par le serveur (03/11, {@link fr.heraliz.noyau.api.NomsObjets}) : le vrai
     * nom d'une arme, d'une munition ou d'un accessoire de TaCZ (pas la clé « item.tacz.modern_kinetic_gun »), sinon le nom
     * donné ou le nom habituel. Lue par réflexion par HeraliZ Quêtes (messages des marchands, quêtes, échanges).
     */
    public static net.minecraft.network.chat.Component nomObjet(net.minecraft.world.item.ItemStack objet) {
        return fr.heraliz.noyau.api.NomsObjets.nom(objet);
    }
}
