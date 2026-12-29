"""Camping du lac : accueil, sanitaires, épicerie-snack et sa terrasse, chalets à louer, aire de jeux, poste du maître nageur, camp barricadé des familles restées là."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402

BOIS, LATTE, ROND, FIN = "spruce_planks", "spruce_slab[type=%s]", "spruce_log[axis=y]", "spruce_fence"
BLANC, PIERRE, CLAIR = "d:bardage_blanc", "stone_bricks", "d:beton_piste"
TOIT, TOIT_D = "d:bardeau", "d:bardeau_dalle"
F4 = {"n": "north", "s": "south", "e": "east", "o": "west"}


def pose(v, x, y, z, txt, face="south", rayon=2):
    """Comme tente(), mais le terrain du lieu compte aussi comme un sol."""
    for d in range(rayon + 1):
        for a in range(-d, d + 1):
            for b in range(-d, d + 1):
                if max(abs(a), abs(b)) != d or not v.dedans(x + a, y, z + b) or v.lire(x + a, y, z + b) > 1:
                    continue
                if v.lire(x + a, y - 1, z + b) == 1 or v.lire(x + a, y - 1, z + b) == 0 and y > 1:
                    continue
                for f in [face] + [f for f in HOR if f != face]:
                    n = len(v.avis)
                    objet(v, x + a, y, z + b, txt, f)
                    if len(v.avis) == n:
                        return True
                    del v.avis[n:]
    return False


def pieu(v, x, y0, y1, z):
    """Poteau de bois lisse, d'un demi-bloc de côté."""
    for y in range(y0, y1 + 1):
        v.pose(x, y, z, "air") if v.lire(x, y, z) > 1 else None
    poutre(v, x, y0, z, "east", "droite", y1 - y0 + 1, "bois", (False, False), True)


def garnir_a(v, X, Y, Z, liste):
    """Meubles en cases du plan : (x, z, objet, face) ou (x, z, objet, face, hauteur) ; chacun cherche la place libre la plus proche."""
    for x, z, t, f, *h in liste:
        tente(v, X + x, Y + 1 + (h[0] if h else 0), Z + z, t, F4[f], 2)


def auvent(v, x0, z0, x1, z1, y, dalle=TOIT_D, poteau=FIN, pas=4, cote="s"):
    """Avancée de toit plate sur poteaux, sol de planches dessous. cote : côté des poteaux."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            v.pose(x, 0, z, BOIS)
            v.pose(x, y, z, dalle + "[type=bottom]")
    zz = z1 if cote == "s" else z0
    for x in list(range(x0, x1, pas)) + [x1]:
        v.boite(x, 1, zz, x, y - 1, zz, poteau)


def toile_canadienne(v, x, y, z, L=5, demi=2, sens="z", ouverte=True, dechire=None, sol=True):
    """Grande tente à deux pans (toile kaki), haute de demi + 1, longue de L ; ouverte devant. sens : axe du faîte. dechire : tranche sans toile, les arceaux restent."""
    def p(a, h, l, e):
        q = (x + a, y + h, z + l) if sens == "z" else (x + l, y + h, z + a)
        if v.dedans(*q) and v.lire(*q) < 2:
            v.pose(*q, e)
    g, d = ("east", "west") if sens == "z" else ("south", "north")
    for l in range(L):
        nu = dechire is not None and l in dechire
        for h in range(demi):
            if not nu:
                p(-demi + h, h, l, "d:bache_kaki_escalier[facing=%s,half=bottom,shape=straight]" % g), p(demi - h, h, l, "d:bache_kaki_escalier[facing=%s,half=bottom,shape=straight]" % d)
        p(0, demi, l, "d:bache_kaki_dalle[type=bottom]" if not nu else "spruce_fence")
        if l == L - 1:                                                # fond fermé
            for h in range(demi):
                for a in range(-demi + h + 1, demi - h):
                    p(a, h, l, "d:bache_kaki")
        if l in (0, L - 1) and demi > 1 and ouverte:
            pass
    if sol:
        for l in range(L):
            for a in range(-demi + 1, demi):
                q = (x + a, y - 1, z + l) if sens == "z" else (x + l, y - 1, z + a)
                if v.dedans(*q):
                    v.pose(*q, "d:litiere" if (a + l) % 5 == 0 and False else BOIS)


def tente_maison(v, x, y, z, L=5, mur="d:toile_rayee_bleue", dechire=()):
    """Tente familiale, 5 de large : murs de toile rayée, toit kaki à deux pans doux, entrée au nord (z), chambre au fond. dechire : tranches sans toit."""
    def p(a, h, l, e):
        if v.dedans(x + a, y + h, z + l) and v.lire(x + a, y + h, z + l) < 2:
            v.pose(x + a, y + h, z + l, e)
    for l in range(L):
        for a in (-2, 2):
            p(a, 0, l, mur)
        if l == L - 1:
            for a in (-1, 0, 1):
                p(a, 0, l, mur)
            p(0, 1, l, mur)
        if l == 0:
            for a in (-1, 1):
                p(a, 0, l, mur)
        if l not in dechire:
            for a in (-2, 2):
                p(a, 1, l, "d:bache_kaki_dalle[type=bottom]")
            for a in (-1, 1):
                p(a, 1, l, "d:bache_kaki_dalle[type=top]")
            p(0, 2, l, "d:bache_kaki_dalle[type=bottom]")
    for a in (-1, 0, 1):
        for l in range(1, L - 1):
            v.pose(x + a, y - 1, z + l, BOIS)


def arceaux(v, x, y, z):
    """Ce qui reste d'un igloo brûlé : deux arceaux croisés."""
    cable(v, x - 2, y, z, "east", "2x1", 1), cable(v, x - 1, y + 1, z, "east", "1x1", 1) if False else None
    cable(v, x - 2, y, z, "east", "1x1", 2), cable(v, x + 1, y, z, "west", "1x1", 2)


@batiment("camping_accueil", "loisir", (23, 13, 18), niveau=2, zones=("camping",), cave=3, unique=True, note="accueil du camping : comptoir et tableau des clés, bureau aux registres renversés, remise du jardinier, porche")
def camping_accueil(v, alea, o):
    b = Bat(v, "blanche", 2, 2, mur=BLANC, cadre=BOIS, bas=PIERRE, dedans="d:lambris_blanc", cloison="d:lambris_blanc", sol=BOIS, porte="spruce_door", porte_int="d:porte_maison", dalle=TOIT_D, use=BLANC)
    t = Toile(18, 10).cadre().mur(11, 1, 11, 8).mur(12, 5, 16, 5)
    t.met("d", (11, 3), (11, 7)).met("B", (5, 9)).met("D", (17, 7)).met("O", (2, 9), (3, 9), (7, 9), (8, 9), (0, 3), (0, 4)).met("o", (17, 2), (14, 0), (14, 9), (6, 0))
    n = b.etage(t.texte(), 0, 4, {}, soub=1)
    X, Z = b.ox, b.oz
    tout = b.emprise(n)
    for x, z in tout:
        v.pose(x, 5, z, "d:plafond_dalles" if (x, z) not in couronne(tout) else BLANC)
    toit_doux(v, X, Z - 1, X + 17, Z + 10, 6, TOIT_D, TOIT, "x", 1, BLANC, comble="")      # sans débord au pignon : il faisait des dents de scie vues de face (revue du 29/12)
    b.lampes([(5, 3), (5, 7), (14, 2)], 4)
    garnir_a(v, X, 0, Z, [(2, 4, "comptoir_accueil", "s"), (3, 4, "l:t1_comptoir_accueil", "s"), (4, 4, "comptoir_accueil", "s"), (5, 4, "l:t2_comptoir_accueil", "s"), (6, 4, "comptoir_accueil", "s"), (7, 4, "comptoir_accueil", "s"),
                          (3, 2, "chaise_bureau", "s"), (6, 2, "chaise_bureau_renversee", "e"), (1, 1, "l:t2_classeur_metal", "s"), (9, 1, "etagere_archives", "s"),
                          (10, 6, "l:t1_presentoir_journaux", "o"), (10, 8, "l:t1_distributeur_snacks", "o"), (1, 7, "canape_use", "e"), (1, 5, "plante_renversee", "e"), (8, 6, "l:t1_valise_ouverte", "n"), (4, 6, "papiers_au_sol", "s"), (3, 8, "table_basse", "s"),
                          (12, 1, "bureau_travail", "s"), (13, 2, "chaise_bureau_renversee", "n"), (16, 1, "l:t2_etagere_archives_penchee", "s"), (16, 4, "l:t2_cartons_archives", "o"), (14, 4, "cartons_eventres", "n"), (13, 3, "papiers_au_sol", "s"),
                          (12, 6, "l:t2_outils_jardin", "e"), (13, 8, "l:t2_tondeuse", "n"), (15, 6, "l:t1_etagere_garage", "s"), (16, 8, "l:t2_caisse_outils", "o")])
    v.meuble(X + 3, 2, Z + 1, "tableau_liege", "south"); v.meuble(X + 8, 2, Z + 1, "carte_murale_tactique", "south")      # contre le mur du fond
    auvent(v, X + 1, Z + 11, X + 16, Z + 13, 4)
    for x, t_, f in ((2, "banc_parc", "n"), (9, "l:t1_boite_lettres_pied", "s"), (12, "poubelle_ville", "s"), (14, "velo_abandonne", "s")):
        tente(v, X + x, 1, Z + 12, t_, F4[f], 1)
    b.fondations(n)
    v.entree(X + 5, Z + 14)


@batiment("camping_sanitaires", "loisir", (23, 10, 16), niveau=1, zones=("camping",), cave=3, unique=True, note="bloc sanitaire : toilettes et douches carrelées, bacs à vaisselle et lave-linge sous l'auvent, réserve d'eau des familles")
def camping_sanitaires(v, alea, o):
    CB, CV = "d:carrelage_blanc", "d:carrelage_vert"
    b = Bat(v, "blanche", 2, 2, mur="d:enduit_blanc_use", cadre=PIERRE, bas=PIERRE, dedans=CV + "/" + CB, cloison=CV + "/" + CB, carrele=CB, sol="d:carrelage_blanc", porte="spruce_door", dalle="d:tole_grise_dalle", use="d:enduit_blanc_use")
    t = Toile(18, 9).cadre().mur(9, 1, 9, 7)
    for x in (2, 4, 6, 8):
        t.mur(x, 1, x, 2, "|")
    for x in (11, 13, 15):
        t.mur(x, 1, x, 2, "|")
    t.mur(1, 3, 8, 3, "|").mur(10, 3, 16, 3, "|")
    t.met("&", (1, 3), (3, 3), (5, 3), (7, 3), (10, 3), (12, 3), (14, 3), (16, 3)).met("D", (6, 8), (12, 8)).met("h", (2, 8), (3, 8), (15, 8), (16, 8), (0, 5), (17, 5), (3, 0), (7, 0), (12, 0), (16, 0))
    n = b.etage(t.texte(), 0, 3, {}, soub=1)
    X, Z = b.ox, b.oz
    tout = b.emprise(n)
    for x, z in tout:
        v.pose(x, 4, z, "d:plafond_dalles" if (x, z) not in couronne(tout) else "d:enduit_blanc_use")
    toit_doux(v, X - 1, Z - 1, X + 18, Z + 9, 5, "d:tole_grise_dalle", "d:tole_grise", "x", 1, "d:enduit_blanc_use", comble="")
    b.lampes([(3, 5), (7, 5), (12, 5), (15, 5)], 3)
    garnir_a(v, X, 0, Z, [(1, 1, "toilettes", "s"), (3, 1, "toilettes_sales", "s"), (5, 1, "toilettes", "s"), (7, 1, "toilettes_sales", "s"), (10, 1, "douche", "s"), (12, 1, "douche", "s"), (14, 1, "douche", "s"), (16, 1, "douche", "s"),
                          (1, 7, "lavabo_colonne + miroir_mural@1", "n"), (2, 7, "lavabo_sale", "n"), (3, 7, "l:soins1_lavabo_colonne", "n"), (8, 5, "l:t1_panier_linge", "o"), (1, 5, "l:t2_seau", "e"), (5, 5, "papiers_au_sol", "s"),
                          (16, 7, "lavabo_colonne + miroir_mural@1", "n"), (15, 7, "l:soins2_lavabo_colonne", "n"), (14, 7, "lavabo_sale", "n"), (10, 6, "l:t2_bidons_lait", "e"), (10, 5, "l:t2_seau", "e"), (13, 5, "l:t1_tas_vetements", "s")])
    auvent(v, X + 0, Z + 10, X + 17, Z + 12, 3, "d:tole_grise_dalle", FIN, 4)
    for x in range(0, 18):
        for z in (10, 11, 12):
            v.pose(X + x, 0, Z + z, CLAIR)
    for x, z, t_, f in ((1, 10, "cuisine_evier", "s"), (2, 10, "cuisine_evier", "s"), (3, 10, "l:t1_cuisine_evier", "s"), (9, 10, "l:t1_lave_linge", "s"), (10, 10, "l:t1_machine_a_laver", "s"), (15, 10, "l:t1_chariot_linge", "s"), (14, 11, "l:t2_seau", "s"), (4, 11, "banc_parc_casse", "n")):
        tente(v, X + x, 1, Z + z, t_, F4[f], 1)
    b.fondations(n)
    v.entree(X + 8, Z + 13)


@batiment("camping_epicerie", "loisir", (27, 13, 25), niveau=2, zones=("camping",), cave=3, unique=True, note="épicerie et snack du camping : rayons pillés, cuisine, réserve, terrasse de planches à parasols, comptoir à glaces")
def camping_epicerie(v, alea, o):
    b = Bat(v, "blanche", 2, 2, mur=BOIS, cadre="d:bardage_blanc", bas=PIERRE, dedans="d:lambris_blanc", cloison="d:lambris_blanc", sol="d:carrelage_damier", porte="spruce_door", porte_int="d:porte_maison", dalle=TOIT_D, use=BOIS)
    t = Toile(21, 11).cadre().mur(12, 1, 12, 9).mur(13, 5, 19, 5)
    t.met("d", (12, 3), (12, 7)).met("B", (5, 10), (6, 10)).met("D", (20, 7)).met("P", (2, 10), (3, 10), (8, 10), (9, 10)).met("O", (14, 10), (15, 10), (16, 10), (0, 4), (0, 5)).met("o", (20, 3), (16, 0), (5, 0))
    n = b.etage(t.texte(), 0, 4, {}, soub=1)
    X, Z = b.ox, b.oz
    tout = b.emprise(n)
    for x, z in tout:
        v.pose(x, 5, z, "d:plafond_dalles" if (x, z) not in couronne(tout) else BOIS)
    toit_doux(v, X, Z - 1, X + 20, Z + 11, 6, TOIT_D, TOIT, "x", 1, BOIS, comble="")       # sans débord au pignon (revue du 29/12)
    b.lampes([(3, 3), (9, 3), (3, 7), (9, 7), (16, 3), (16, 8)], 4)
    garnir_a(v, X, 0, Z, [(2, 1, "l:nourriture1_rayon_magasin", "s"), (5, 1, "rayon_magasin_vide", "s"), (8, 1, "l:nourriture2_rayon_magasin", "s"), (3, 4, "rayon_magasin", "n"), (6, 4, "l:nourriture1_rayon_magasin_tombe", "s"), (9, 5, "rayon_magasin_vide", "n"),
                          (1, 7, "l:t2_caisse_supermarche", "e"), (11, 8, "l:nourriture2_vitrine_refrigeree", "o"), (11, 5, "l:t2_congelateur_coffre", "o"), (4, 7, "l:t1_caddie_renverse", "e"), (7, 7, "jonchee", "s"), (10, 9, "l:t1_presentoir_journaux", "n"),
                          (13, 1, "cuisine_meuble_bas", "s"), (14, 1, "cuisine_plaques + cuisine_hotte@1", "s"), (15, 1, "l:nourriture1_cuisine_meuble_bas", "s"), (17, 1, "cuisine_evier", "s"), (18, 1, "l:nourriture2_refrigerateur_ouvert", "s"), (19, 3, "l:nourriture2_cuisine_meuble_haut", "o", 1),
                          (15, 3, "table_cuisine", "s"), (13, 4, "l:t1_poubelle_cuisine", "e"),
                          (13, 9, "l:t1_frigo_boissons", "n"), (15, 6, "l:nourriture2_etagere_conserves", "s"), (17, 6, "etagere_conserves_tombee", "s"), (19, 9, "l:t1_caisses_biere", "o"), (18, 9, "l:t2_caisse_bouteilles", "n")])
    # guichet à glaces : on servait par la fenêtre de la réserve
    for x in (14, 15, 16):
        v.pose(X + x, 4, Z + 12, "d:auvent_toile_rouge[facing=south]"), v.pose(X + x, 1, Z + 12, "d:comptoir_caisse[facing=south]") if "heraliz_decors:comptoir_caisse" in B.DEFS and "facing" in B.DEFS["heraliz_decors:comptoir_caisse"]["p"] else None
    for x in range(1, 11):
        v.pose(X + x, 4, Z + 12, "d:auvent_toile_rouge[facing=south]")
    # terrasse
    for x in range(-1, 22):
        for z in range(12, 21):
            v.pose(X + x, 0, Z + z, BOIS)
    for x in range(-1, 22):
        if x not in (5, 6, 7):
            v.pose(X + x, 1, Z + 20, "spruce_fence")
    for z in range(13, 20):
        v.pose(X - 1, 1, Z + z, "spruce_fence")
        if z not in (15, 16):
            v.pose(X + 21, 1, Z + z, "spruce_fence")
    for x, z, t_, f in ((2, 15, "table_bistrot", "s"), (1, 15, "chaise_bistrot", "e"), (3, 15, "chaise_bistrot", "o"), (4, 17, "parasol", "s"), (2, 18, "table_bistrot", "s"), (2, 17, "chaise_bistrot", "s"), (8, 16, "table_pique_nique", "s"), (12, 18, "parasol", "s"), (12, 15, "table_pique_nique", "s"),
                        (16, 17, "table_bistrot", "s"), (17, 17, "chaise_bistrot", "o"), (15, 18, "tabouret_bar", "s"), (18, 14, "l:t1_poubelle_metal", "s"), (19, 18, "l:t2_glaciere", "n"), (9, 18, "l:t1_sac_a_main", "s"), (0, 13, "jardiniere", "s"), (20, 13, "jardiniere", "s"), (14, 14, "tabouret_bar", "n"), (16, 14, "tabouret_bar", "n")):
        tente(v, X + x, 1, Z + z, t_, F4[f], 1)
    b.fondations(n)
    v.entree(X + 6, Z + 21)


@batiment("camping_chalet", "loisir", (15, 11, 15), niveau=2, zones=("camping",), cave=4, note="chalet à louer : séjour-cuisine, deux chambres, salle d'eau, petite terrasse couverte")
def camping_chalet(v, alea, o):
    g = int(o.get("genre", alea.integers(3))) % 3
    m = (BOIS, "dark_oak_planks", BOIS)[g]
    b = Bat(v, "blanche", 2, 2, mur=m, cadre="d:bardage_blanc", bas=PIERRE, dedans="d:lambris_blanc", cloison="d:lambris_blanc", carrele="d:carrelage_blanc", sol=BOIS, porte="spruce_door", porte_int="d:porte_maison", dalle=TOIT_D, use=m)
    t = Toile(11, 9).cadre().mur(1, 4, 9, 4).mur(4, 1, 4, 3).mur(6, 1, 6, 3)
    t.met("d", (3, 4), (8, 4)).met("&", (5, 4)).met("D", (3, 8)).met("O", (6, 8), (7, 8), (10, 6)).met("o", (2, 0), (8, 0), (0, 6), (10, 2)).met("h", (5, 0))
    n = b.etage(t.texte(), 0, 3, {}, soub=1)
    X, Z = b.ox, b.oz
    tout = b.emprise(n)
    for x, z in tout:
        v.pose(x, 4, z, "d:plafond_dalles" if (x, z) not in couronne(tout) else m)
    toit_doux(v, X - 1, Z - 1, X + 11, Z + 9, 5, TOIT_D, TOIT, "x", 1, m, comble="")
    b.lampes([(3, 6), (8, 6)], 3)
    garnir_a(v, X, 0, Z, [(1, 1, "lit_double" if g != 1 else "lit_defait", "s"), (3, 1, ("l:t1_armoire_chambre", "l:t2_valise", "l:t2_commode")[g], "s"), (1, 3, "l:t1_table_chevet_lampe", "e"),
                          (5, 1, "douche", "s"), (5, 2, "toilettes" if g else "toilettes_sales", "o"), (5, 3, "l:soins1_lavabo_colonne", "e"),
                          (9, 1, "lit_superpose_bois", "s"), (7, 1, ("l:t1_coffre_jouets", "l:t1_tas_vetements", "l:t2_sac_randonnee")[g], "s"), (7, 3, "matelas_brule" if False else "tapis_salon", "s"),
                          (9, 5, "l:nourriture%d_refrigerateur_ouvert" % (1 + g % 2), "o"), (9, 6, "cuisine_evier", "o"), (9, 7, "cuisine_plaques", "o"), (6, 6, "table_cuisine", "s"), (5, 6, "chaise_bois", "e"), (7, 7, "chaise_bois_renversee", "n"),
                          (1, 5, "canape_use", "e"), (1, 7, ("l:t1_meuble_tele", "l:t1_bibliotheque", "l:t2_malle")[g], "e")])
    auvent(v, X + 0, Z + 10, X + 10, Z + 11, 3, TOIT_D, FIN, 5)
    for x, z, t_, f in ((6, 10, ("=c:chaise_jardin", "transat", "banc_parc")[g], "s"), (9, 10, ("l:t2_glaciere", "l:t1_poubelle_metal", "l:t2_bac_rangement")[g], "s"), (0, 10, "plante_renversee" if g else "jardiniere", "s")):
        try:
            tente(v, X + x, 1, Z + z, t_, F4[f], 1)
        except Exception:  # noqa: BLE001
            pass
    b.fondations(n)
    if o.get("degats"):
        trou_toit(v, X + 7, Z + 4, 2.2)
    v.entree(X + 3, Z + 12)


@batiment("camping_jeux", "loisir", (21, 9, 17), niveau=1, zones=("camping",), cave=2, unique=True, note="aire de jeux : tour de bois et toboggan, balançoires, tourniquet, bac à sable, petite clôture, jouets laissés là")
def camping_jeux(v, alea, o):
    for x in range(1, 20):
        for z in range(1, 16):
            d = abs((x - 10) / 9.4) ** 3 + abs((z - 8) / 7.4) ** 3
            if d <= 1:
                v.pose(x, 0, z, "sand" if abs((x - 5) / 3.6) ** 2 + abs((z - 11) / 3.0) ** 2 <= 1 else "d:litiere")
    c = [(x, z) for x in range(0, 21) for z in range(0, 17) if x in (0, 20) or z in (0, 16)]
    for x, z in c:
        if not (z == 16 and 8 <= x <= 11) and alea.random() > .12:
            v.pose(x, 1, z, "spruce_fence")
    # tour de bois : quatre poteaux, plancher, toit pointu, échelle et toboggan
    v.boite(12, 2, 3, 15, 2, 6, BOIS)
    for x in (12, 15):
        for z in (3, 6):
            pieu(v, x, 1, 1, z), pieu(v, x, 3, 5, z)
    for a, y in ((0, 6), (1, 7)):
        for x in range(12 + a, 16 - a):
            for z in range(3 + a, 7 - a):
                v.pose(x, y, z, TOIT_D + "[type=bottom]")
    for z in (4, 5):
        v.pose(12, 3, z, "spruce_fence")
    for x in (13, 14):
        v.pose(x, 3, 3, "spruce_fence")
    v.pose(16, 1, 4, "ladder[facing=east]"), v.pose(16, 2, 4, "ladder[facing=east]")
    for k in range(3):
        v.pose(13, 2 - k if k < 2 else 1, 7 + k, "d:tole_grise_dalle[type=%s]" % ("top" if k == 0 else "bottom")) if k != 1 else v.pose(13, 1, 8, "d:tole_grise_dalle[type=top]")
    for x, z, t_, f in ((3, 3, "balancoire", "s"), (7, 3, "balancoire", "s"), (16, 11, "tourniquet", "s"), (9, 8, "toboggan", "s"), (5, 11, "l:t2_seau", "s"), (4, 12, "l:t1_coffre_jouets", "s"), (18, 14, "banc_parc", "o"), (2, 14, "banc_parc_casse", "e"), (14, 13, "l:t1_poussette", "s"),
                        (11, 13, "velo_abandonne", "s"), (18, 3, "poubelle_ville", "s"), (13, 5, "l:t2_sac_randonnee", "s")):
        pose(v, x, 1 if t_ != "l:t2_sac_randonnee" else 3, z, t_, F4[f], 1)
    v.entree(9, 16)


@batiment("camping_vigie", "loisir", (9, 11, 11), niveau=2, zones=("camping",), cave=3, unique=True, note="poste du maître nageur : cabine blanche sur pilotis de bois, échelle, garde-corps, bouée")
def camping_vigie(v, alea, o):
    for x in (2, 6):
        for z in (2, 6):
            v.boite(x, -2, z, x, 0, z, ROND), pieu(v, x, 1, 3, z)
    for z in (2, 6):
        croix(v, 3, 1, z, "east", 3, "bois")
    for x in (2, 6):
        croix(v, x, 1, 3, "south", 3, "bois")
    for x in range(1, 8):
        for z in range(1, 9):
            v.pose(x, 4, z, BOIS)
    for x in (2, 6):
        for z in (2, 6):
            pieu(v, x, 5, 7, z)
    for x in range(2, 7):
        for z in range(2, 7):
            if x in (2, 6) or z in (2, 6):
                if (x, z) in ((2, 2), (6, 2), (2, 6), (6, 6)):
                    continue
                v.pose(x, 5, z, BLANC)
                v.pose(x, 6, z, "glass_pane" if z == 6 or x in (2, 6) else BLANC), v.pose(x, 7, z, BLANC)
    v.vide(4, 5, 6, 4, 7, 6)
    for x in range(1, 8):
        for z in range(1, 8):
            v.pose(x, 8, z, TOIT_D + "[type=bottom]" if x in (1, 7) or z in (1, 7) else TOIT)
    for x, z in rond(4, 4, 1.5):
        v.pose(x, 9, z, TOIT_D + "[type=bottom]")
    garde(v, {(x, z) for x in range(1, 8) for z in range(1, 9)}, 4, sauf={(4, 9)}, bloc="d:garde_corps")
    for y in range(1, 5):
        v.pose(4, y, 9, "ladder[facing=south]")
    for x in (3, 4, 5):                                               # traverses derrière l'échelle
        v.pose(x, 1, 8, "spruce_fence") if False else None
    v.boite(4, 1, 8, 4, 3, 8, BOIS)
    for x, y, z, t_, f in ((5, 5, 3, "l:t2_sac_sport", "n"), (3, 5, 3, "l:t2_trousse_secours", "s"), (3, 5, 5, "chaise_bois", "s"), (6, 5, 8, "bouee_sauvetage", "s"), (2, 5, 8, "l:t1_sac_a_main", "n")):
        tente(v, x, y, z, t_, F4[f], 1)
    v.entree(4, 10)


@batiment("camping_refuge", "loisir", (35, 10, 29), niveau=2, zones=("camping",), cave=3, unique=True, note="camp barricadé : caravanes et tôles en cercle, portail de fortune, grande tente dortoir, cuisine commune, guet sur un toit ; une brèche au nord-est")
def camping_refuge(v, alea, o):
    TOLE, TX = "d:tole_grise", 17
    for x in range(1, 34):                                            # sol piétiné, plus dur au milieu
        for z in range(1, 28):
            d = math.hypot((x - 17) / 15.5, (z - 14) / 12.5) + .05 * math.sin(x * .9) + .05 * math.cos(z * 1.1)
            if d < .52:
                v.pose(x, 0, z, "d:litiere" if d > .40 else "d:terre_battue" if "heraliz_decors:terre_battue" in B.DEFS else "dirt")
    # caravanes qui font mur
    for x, z, t_, f in ((7, 4, "l:t2_caravane_abandonnee", "e"), (4, 12, "caravane_abandonnee", "s"), (30, 19, "l:t1_caravane_abandonnee", "s"), (22, 24, "l:t2_caravane_abandonnee", "e")):
        if not pose(v, x, 1, z, t_, F4[f], 3):
            v.avis.append("caravane non posée : %s" % t_)
    # entre elles : tôles debout sur poteaux, hauteurs inégales
    tour = [(2, 2), (13, 2), (20, 2), (27, 2)], [(33, 8), (33, 26)], [(32, 27), (27, 27)], [(17, 27), (2, 27)], [(1, 26), (1, 3)]
    for l in tour:
        for k, (x, z, _, _) in enumerate(Dehors.ligne(l, 1.0)):
            x, z = int(round(x)), int(round(z))
            q, f = (k // 4 + len(l) + l[0][0]) % 4, "south" if abs(l[1][0] - l[0][0]) > abs(l[1][1] - l[0][1]) else "east"      # quatre sortes de pans, par tronçons de quatre
            if not v.dedans(x, 1, z) or v.lire(x, 1, z) > 1:
                continue
            if k % 4 == 0:
                v.boite(x, 1, z, x, 3, z, ROND)
                continue
            for y in range(1, 4 - (q % 2)):
                if v.lire(x, y, z) < 2:
                    v.pose(x, y, z, TOLE if q != 1 else BOIS if y == 1 else "d:barricade[facing=%s]" % f)
            if q == 3:
                v.pose(x, 3, z, "d:barricade[facing=%s]" % f)
    # brèche au nord-est : tôles couchées, terre retournée, ce qui est passé par là
    for x, z in ((29, 4), (30, 4), (30, 5), (31, 5), (29, 5), (31, 6)):
        v.pose(x, 1, z, "d:tole_grise_dalle[type=bottom]")
    # portail de fortune au sud : deux sacs de sable, une barrière levée
    for x in (14, 15, 19, 20):
        pose(v, x, 1, 26, "sacs_sable", "south", 0)
    # grande tente dortoir
    toile_canadienne(v, 12, 1, 8, 8, 3, "z", dechire=(5,))
    for x, z, t_, f in ((11, 10, "lit_camp_militaire", "s"), (13, 13, "lit_camp_militaire", "s"), (11, 14, "=c:matelas", "s"), (12, 12, "l:t1_tas_vetements", "s")):
        try:
            pose(v, x, 1, z, t_, F4[f], 1)
        except Exception:  # noqa: BLE001
            pass
    # cuisine commune sous une bâche, tables, feu, eau, linge, enfants
    for x in (20, 25):
        for z in (8, 11):
            v.boite(x, 1, z, x, 3, z, ROND)
    v.boite(20, 4, 8, 25, 4, 11, "d:bache_kaki_dalle[type=bottom]")
    for x, z, t_, f in ((21, 8, "l:nourriture2_cuisine_meuble_bas", "s"), (22, 8, "cuisine_plaques", "s"), (23, 8, "l:nourriture1_etagere_conserves", "s"), (22, 10, "table_pique_nique", "s"), (18, 14, "=campfire[lit=false,facing=south]", "s"), (16, 13, "chaise_bois", "e"), (20, 15, "chaise_bois", "o"), (18, 16, "table_pique_nique", "s"),
                        (16, 16, "chaise_bois_renversee", "n"), (26, 13, "corde_linge", "s"), (26, 15, "corde_linge", "s"), (29, 13, "l:t1_panier_linge", "o"), (29, 15, "l:t2_bidons_lait", "o"), (24, 14, "l:t2_seau", "s"), (8, 21, "l:t1_coffre_jouets", "e"), (10, 23, "l:t1_poussette", "n"), (6, 23, "velo_abandonne", "s"),
                        (26, 20, "l:t2_materiel_camping", "o"), (24, 18, "barbecue", "s"), (14, 20, "l:t2_tente_igloo", "s"), (11, 20, "tente_igloo", "e"), (19, 20, "tente_igloo", "s"), (6, 9, "l:t2_etagere_garage_tombee", "s"), (25, 5, "l:t1_cadavre_zombie_4", "s"), (28, 7, "l:t1_cadavre_zombie_11", "e"),
                        (30, 10, "l:t3_sac_chasse", "o"), (27, 10, "l:t3_trousse_soins", "o"), (16, 6, "l:t2_cartons_eventres", "s"), (3, 20, "l:t2_outils_jardin", "e"), (18, 24, "panneau_affichage", "n")):
        pose(v, x, 1, z, t_, F4[f], 2)
    # guet : palettes empilées et échelle contre la caravane du sud
    v.boite(26, 1, 22, 28, 1, 24, ROND), v.boite(26, 2, 22, 28, 2, 24, ROND), v.boite(26, 3, 22, 28, 3, 24, BOIS)
    for y in (1, 2, 3):
        v.pose(27, y, 21, "ladder[facing=north]")
    pose(v, 27, 4, 23, "l:t3_sac_carabine", "south", 1), pose(v, 28, 4, 22, "chaise_bois", "east", 1)
    v.entree(17, 28), v.entree(31, 3, "north", principale=False)


GENRES = ("igloos", "canadienne", "caravane", "effondree", "caravane2", "brulee", "retournee", "famille", "fourgon")


@batiment("camping_emplacement", "loisir", (12, 7, 12), niveau=1, zones=("camping",), cave=2, note="emplacement de camping : tente, caravane ou fourgon, table, linge, vélo, haie d'arbustes sur trois côtés (option genre 0 à 8)")
def camping_emplacement(v, alea, o):
    import _arbres3d as A3
    g = int(o.get("genre", 0)) % len(GENRES)
    bas = [k for k, f in enumerate(A3.FICHES["buisson"]) if f["hauteur"] <= 2]
    trous = set(int(t) for t in alea.integers(0, 17, 3))
    k = 0
    for x, z in [(0, z) for z in range(9, -1, -2)] + [(x, 0) for x in range(2, 11, 2)] + [(11, z) for z in range(1, 10, 2)]:       # haie en U, l'entrée au sud
        k += 1
        if k in trous or k in (1,) and g == 2:
            continue
        A3.arbre(v, x, 1, z, "buisson", bas[int(alea.integers(len(bas)))], int(alea.integers(4)))
    # terre tassée là où l'on vivait
    for x in range(1, 11):
        for z in range(1, 12):
            d = math.hypot((x - 5.5) / 4.6, (z - 6.5) / 4.4) + .10 * math.sin(x * 1.7 + g) * math.cos(z * 1.3)
            if d < .86:
                v.pose(x, 0, z, "black_terracotta" if g == 5 and d < .62 else "d:litiere" if d < .5 else "dirt" if False else "d:litiere" if (d < .86 and g in (1, 7)) else "")
    def p(x, z, t_, f="s", y=1, r=2):
        try:
            return pose(v, x, y, z, t_, F4[f], r)
        except Exception:  # noqa: BLE001
            return False
    if g == 0:                                                        # deux igloos autour du feu
        p(3, 4, "tente_igloo", "s"), p(7, 4, "l:t2_tente_igloo", "s"), p(5, 8, "=campfire[lit=false,facing=south]", r=0), p(3, 8, "=c:chaise_jardin", "e"), p(7, 8, "=c:chaise_jardin", "o"), p(9, 7, "l:t2_glaciere", "o"), p(2, 6, "l:t1_sac_a_main", "s")
        p(8, 10, "velo_abandonne", "s")
    elif g == 1:                                                      # grande canadienne
        p(3, 3, "tente_igloo", "s"), p(7, 3, "tente_igloo", "e")       # deux tentes modelées : la canadienne en cubes de toile rayée ne se lisait pas (revue du 29/12)
        p(4, 5, "l:t1_tas_vetements", "s", r=1), p(4, 3, "=c:matelas", "s", r=1), p(8, 6, "table_pique_nique", "s"), p(9, 9, "barbecue", "o"), p(8, 3, "corde_linge", "s"), p(2, 10, "l:t2_materiel_camping", "s")
    elif g in (2, 4):                                                 # caravane et son auvent
        p(5, 3, ("l:t1_caravane_abandonnee", "l:t2_caravane_abandonnee")[g == 4], "e", r=1)
        c = "bleue" if g == 2 else "rouge"
        for x in range(3, 9):
            if v.lire(x, 3, 5) < 2 and v.lire(x, 3, 6) < 2:
                v.pose(x, 3, 6, "d:auvent_toile_%s[facing=south]" % c)
        for x in (3, 8):
            v.boite(x, 1, 7, x, 2, 7, "d:cable_pente[facing=south,pente=droite,suspente=false]")      # mâts fins de l'auvent
        p(5, 8, "table_pique_nique", "s"), p(9, 8, "barbecue", "o"), p(2, 8, "transat" if g == 4 else "=c:chaise_jardin", "e"), p(8, 10, "velo_abandonne", "s"), p(10, 6, "l:t1_poubelle_metal", "o") if g == 2 else p(10, 6, "l:t2_bidons_lait", "o")
    elif g == 3:                                                      # tente affaissée sur ce qu'elle contenait
        for x in range(2, 8):
            for z in range(3, 8):
                d = abs(x - 4.5) / 3.2 + abs(z - 5) / 2.9
                if d < 1.05:
                    v.pose(x, 1, z, "d:bache_kaki" if d < .32 else "d:bache_kaki_dalle[type=bottom]")
        for x, z in ((4, 5), (5, 5), (4, 4)):
            v.pose(x, 2 if v.lire(x, 1, z) > 1 and "dalle" not in v.nom_de(x, 1, z) else 1, z, "d:bache_kaki_dalle[type=bottom]")
        cable(v, 7, 1, 6, "east", "2x1", 2), cable(v, 2, 1, 3, "west", "1x1", 1), cable(v, 5, 2, 7, "south", "1x1", 2)
        p(9, 5, "l:t1_valise_ouverte", "o"), p(3, 9, "l:t1_coffre_jouets", "s"), p(8, 9, "table_renversee", "s"), p(5, 10, "jonchee", "s")
    elif g == 5:                                                      # brûlé : arceaux nus, cendres
        for a, b, f in ((3, 5, "east"), (6, 5, "west"), (5, 3, "south"), (5, 6, "north")):
            cable(v, a, 1, b, f, "1x1", 2)
        p(8, 7, "matelas_brule", "s"), p(9, 4, "l:t1_fut_brule", "o"), p(8, 10, "l:t1_cadavre_zombie_7", "o"), p(3, 9, "chaise_metal", "s"), p(2, 3, "l:t1_pneus", "s")
    elif g == 6:                                                      # igloo retourné par le vent, le fond en l'air, piquets arrachés
        for x in range(3, 7):
            for z in range(3, 7):
                bx, bz = x in (3, 6), z in (3, 6)
                if bx and bz:
                    continue
                if bx or bz:
                    f = "east" if x == 3 else "west" if x == 6 else "south" if z == 3 else "north"
                    v.pose(x, 1, z, "d:bache_kaki_escalier[facing=%s,half=top,shape=straight]" % f)
                else:
                    v.pose(x, 1, z, "d:bache_kaki_dalle[type=bottom]")
        cable(v, 7, 1, 4, "east", "1x1", 2), cable(v, 4, 2, 6, "south", "1x1", 1)
        p(9, 6, "l:t2_sac_randonnee", "o"), p(8, 9, "=c:chaise_jardin", "o"), p(3, 9, "l:t2_glaciere", "s"), p(8, 2, "corde_linge", "s"), p(6, 9, "papiers_au_sol", "s"), p(2, 7, "tente_igloo", "e")
    elif g == 7:                                                      # famille : canadienne basse, igloo des enfants, linge
        p(3, 4, "tente_igloo", "e")                                    # tente modelée à la place de la canadienne en cubes (revue du 29/12)
        p(7, 3, "tente_igloo", "s"), p(8, 6, "corde_linge", "s"), p(5, 9, "table_pique_nique", "s"), p(9, 9, "l:t1_poussette", "o"), p(2, 9, "l:t1_coffre_jouets", "e"), p(3, 4, "l:t1_panier_linge", "s", r=1)
    else:                                                             # fourgon aménagé
        p(5, 4, "l:t1_camionnette_bleue", "e", r=2)
        for x in range(4, 8):
            v.pose(x, 3, 7, "d:auvent_toile_bleue[facing=south]") if v.lire(x, 3, 7) < 2 else None
        for x in (4, 7):
            v.boite(x, 1, 8, x, 2, 8, "d:cable_pente[facing=south,pente=droite,suspente=false]")
        p(8, 9, "table_pique_nique", "s"), p(2, 9, "transat", "s"), p(10, 7, "l:t2_glaciere", "o"), p(3, 10, "=c:radio_cassette", "s")
    v.entree(5, 11)
