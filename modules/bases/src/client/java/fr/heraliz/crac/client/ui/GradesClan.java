package fr.heraliz.crac.client.ui;

import fr.heraliz.crac.Crac;
import java.util.UUID;
import net.minecraftforge.fml.ModList;
import org.jetbrains.annotations.Nullable;

/**
 * Grade et droits d'un membre dans la base, lus dans l'état du clan que le joueur a déjà reçu (HeraliZ Clans) : rien n'est
 * demandé au serveur. Sans ce mod, ou pour quelqu'un qui n'est pas du clan du joueur : null (l'écran montre alors le rôle
 * envoyé avec la liste). Les droits ne sont donnés que s'ils sont sûrs : les siens, le chef, et ceux de tout le monde pour
 * qui règle les permissions (les autres ne reçoivent pas les réglages individuels).
 */
final class GradesClan {
    private GradesClan() {
    }

    /** Droits utiles dans une base. */
    static final int PORTES = 1, COFFRES = 2, CONSTRUIRE = 4;

    /** {@code grade} : clé de traduction ; {@code rang} : 0 chef, 1 haut gradé, 2 membre, 3 recrue ; {@code droits} : -1 inconnus. */
    record Fiche(String grade, int rang, int droits) {
    }

    private static boolean absent;

    @Nullable
    static Fiche de(UUID joueur) {
        if (absent || ModList.get() == null || !ModList.get().isLoaded("heralisz_clans")) {
            return null;
        }
        try {
            return Lien.de(joueur);
        } catch (LinkageError | RuntimeException e) {
            absent = true;
            Crac.LOGGER.warn("[CRac] grades du clan illisibles dans l'armoire : rôles simples", e);
            return null;
        }
    }

    /** La seule classe qui nomme HeraliZ Clans : chargée au premier appel, donc seulement quand le mod est là. */
    private static final class Lien {
        @Nullable
        static Fiche de(UUID joueur) {
            fr.heralisz.clans.model.ClanSnapshot s = fr.heralisz.clans.client.ClientClans.snapshot();
            fr.heralisz.clans.model.ClanSnapshot.MembreVue v = s == null ? null : s.membre(joueur);
            if (v == null) {
                return null;
            }
            boolean sur = v.grade() == fr.heralisz.clans.model.Grade.CHEF || joueur.equals(s.moi())
                || s.jePeux(fr.heralisz.clans.model.Perm.GERER_PERMISSIONS);
            int d = -1;
            if (sur) {
                d = (s.peut(joueur, fr.heralisz.clans.model.Perm.BASE_PORTES) ? PORTES : 0)
                    | (s.peut(joueur, fr.heralisz.clans.model.Perm.BASE_COFFRES) ? COFFRES : 0)
                    | (s.peut(joueur, fr.heralisz.clans.model.Perm.BASE_CONSTRUIRE) ? CONSTRUIRE : 0);
            }
            return new Fiche(v.grade().libelle(), v.grade().ordinal(), d);
        }
    }
}
