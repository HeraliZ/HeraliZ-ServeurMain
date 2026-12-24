"""Vertigny : la résidence aux balcons (douze niveaux, un jardin suspendu) et l'immeuble de brique aux escaliers de secours."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vertigny_aides import *  # noqa: E402,F401,F403

BETON, BLANC = "d:beton_banche", "white_concrete"
# appartement traversant de 13 x 12 : chambre, salle de bain et cuisine au nord, couloir, séjour et chambre au sud ; porte sur le palier à l'est
APPART = """
LLn.a#tDw#E.F
LL...#...#P..
.c...#v..#H.t
##d####d##E.t
.............
###__####d###
B......k#...A
B......k#....
..TT...f#n...
M......p#LL..
M...f...#LL..
.............
"""


def appartement(v, x, z, y, miroir, etat, papier=("d:papier_peint_fleurs", "d:papier_peint_vert")):
    """etat : 0 habité puis quitté en hâte, 1 fouillé, 2 vidé (cloisons seulement)."""
    a = v.alea
    leg = {"L": ("lit_double", "lit_defait", "lit_defait")[etat], "n": "table_chevet", "t": "toilettes", "D": "douche", "w": "machine_a_laver", "v": "lavabo_colonne", "E": "cuisine_meuble_bas", "P": "cuisine_plaques",
           "H": "cuisine_evier", "F": "refrigerateur", "B": "bibliotheque", "k": "canape_use", "T": "table_basse", "M": "meuble_tele", "f": "fauteuil_use", "p": "plante_morte", "c": "chaise_bois", "t": "table_cuisine", "a": "armoire_chambre"}
    leg["t"], l = "table_cuisine", [q for q in APPART.strip("\n").split("\n")]
    l[0], l[2], l[3] = l[0].replace("tDw", "zDw"), l[2], l[3]
    leg["z"] = "toilettes"
    but = [("a", "l:t2_armoire"), ("F", "l:t2_frigo"), ("w", "l:t1_lave_linge"), ("M", "l:t1_meuble_tv"), ("k", "l:t1_canape"), ("p", "l:t2_valise"), ("A", "l:t2_commode"), ("n", "l:t1_table_chevet"), ("E", "l:t1_element_cuisine")]
    leg.pop("a")
    if etat == 1:
        leg.update(B="bibliotheque_renversee" if False else "bibliotheque", c="chaise_bois_renversee", p="plante_renversee")
    if etat == 2:
        leg = {"z": "toilettes", "v": "lavabo_colonne", "H": "cuisine_evier", "E": "cuisine_meuble_casse"}
        if a.random() < 0.5:
            leg["L"] = "lit_defait"
        if a.random() < 0.3:
            leg["T"] = "table_renversee"
    n = {0: 4, 1: 3, 2: 1 if a.random() < 0.42 else 0}[etat]
    for i in a.permutation(len(but))[:n]:
        k, q = but[i]
        if q in ("l:t1_meuble_tv", "l:t1_canape") and etat == 2 or q == "l:t2_frigo" and y % 5:
            continue
        leg[k] = q
    if miroir:
        l = [q[::-1] for q in l]
    l = ["".join(c if c in leg or c in "#d_." else "." for c in q) for q in l]
    if etat < 2:
        X = lambda c: x + (12 - c if miroir else c)  # noqa: E731
        for (c0, c1, r0, r1, m) in ((0, 4, 0, 2, papier[0]), (0, 7, 6, 11, papier[1]), (9, 12, 6, 11, papier[0])):
            pass
    plan(v, x, z, y, "\n".join(l), leg, cloison="d:enduit_blanc" if etat == 2 else papier[int(a.integers(2))], porte="d:porte_motel")
    for c0, c1, r0, r1 in ((6, 8, 0, 2), (10, 12, 0, 3)):            # carrelage de la salle de bain et de la cuisine
        for c in range(c0, c1 + 1):
            for r in range(r0, r1 + 1):
                v.pose(x + (12 - c if miroir else c), y, z + r, "d:carrelage_blanc")


@batiment("vertigny_residence", "immeuble", (44, 62, 28), niveau=2, zones=ZONE, cave=3, unique=True,
          note="résidence de douze niveaux à balcons devenus jardins suspendus, appartements traversants, angle effondré sur trois étages, potager de survivants sur le toit")
def vertigny_residence(v, alea, o):
    R = X0, Z0, X1, Z1 = (4, 5, 39, 20)                              # pièces de x 6 à 37, z 7 à 18
    ys, toit = [0, 5, 10, 15, 19, 23, 27, 31, 35, 39, 43, 47], 52
    N = rangs(ys, toit)

    def regle(u, n, y, c):
        if y == toit:
            return {0: BETON, -1: "smooth_stone"}
        i, k, H = N[y]
        dbl = "d:enduit_blanc"
        if c in "eo":                                                # pignons : une seule file de fenêtres
            return {-1: "glass"} if 7 <= u <= 8 and k in (2, 3) else {0: BETON, -1: dbl if k else None}
        x = X0 + u if c == "s" else X1 - u
        if k == 0:
            return {0: "smooth_stone"}
        if x in (4, 5, 18, 19, 24, 25, 38, 39):
            return {0: BETON, -1: dbl}
        if 19 < x < 24:                                              # cage d'escalier : claustra vitré
            return {0: BLANC, -1: dbl} if k == 1 or H > 4 and k == 4 else {-1: "glass"}
        a = x - 6 if x < 19 else 37 - x                              # colonne dans l'appartement
        if i == 0:
            return {-1: "glass"} if k in (1, 2, 3) and a not in (3, 9) and c == "s" else {0: BETON, -1: dbl}
        if c == "s":
            if a <= 7:
                return {-1: "glass"} if 1 <= a <= 6 and k <= 3 else {0: BLANC, -1: dbl}
            return {-1: "glass"} if a in (10, 11) and k in (2, 3) else {0: BLANC, -1: dbl}
        return {-1: "glass"} if a in (1, 2, 3, 7, 11) and k in (2, 3) else {0: BLANC, -1: dbl}
    carcasse(v, R, ys, toit, regle, sol="smooth_stone")
    I, noy = (6, 7, 37, 18), (19, 7, 24, 18)
    meubles = (1, 2, 11)
    for i in meubles:
        v.boite(6, ys[i], 7, 37, ys[i], 18, ("d:parquet_clair", "d:parquet_sombre", "d:parquet_clair")[meubles.index(i)])
    # noyau : palier au milieu, ascenseur au nord, escalier au sud
    for x in (19, 24):
        v.boite(x, 1, 7, x, toit, 18, BLANC)
    cage(v, 20, 13, ys + [toit], "south", 1, BLANC, porte="acacia_door")
    v.boite(23, 1, 12, 23, toit, 18, BLANC)
    gaine(v, 20, 7, ys, "south", BLANC, cabine=23, sommet=5)
    for y in ys:
        v.boite(23, y + 1, 7, 23, y + 3, 9, "air"); v.boite(19, y, 10, 24, y, 11, "smooth_stone")
        v.vide(20, y + 1, 10, 23, y + 3, 11)
    plafonds(v, I, ys, toit, (0, 1, 2, 11), "d:plafond_dalles", noy)
    for i, y in enumerate(ys):
        if i == 0:
            continue
        for miroir, x in ((False, 6), (True, 25)):
            e = 2 if i not in meubles else (0 if (i + miroir) % 2 else 1)
            appartement(v, x, 7, y, miroir, e)
            v.porte(19 if not miroir else 24, y + 1, 11, "dark_oak_door", "east" if not miroir else "west", ouverte=bool(alea.random() < 0.6))
        if i % 3 == 0:
            v.meuble(23, y + 1, 8, "velo_abandonne", "west") if False else v.meuble(23, y + 1, 7, "plante_morte")
    # balcons : dalles de 2, garde-corps plein, un étage sur deux décalé ; la nature a pris les bacs
    for i, y in enumerate(ys[1:], 1):
        for miroir in (False, True):
            a0, a1 = (0, 8) if i % 2 else (1, 12)
            xs = [6 + a if not miroir else 37 - a for a in range(a0, a1 + 1)]
            x0, x1 = min(xs), max(xs)
            v.boite(x0, y, 21, x1, y, 22, "smooth_stone")
            v.vide(x0, y + 1, 21, x1, y + 2, 22)
            bacs = []
            for x in range(x0, x1 + 1):
                if (x - x0) % 5 in (1, 2, 3) or x in (x0, x1):
                    v.pose(x, y + 1, 22, BLANC)
                else:
                    gardecorps(v, [(x, 22, "s")], y + 1)
            for x, f in ((x0, "west"), (x1, "east")):
                v.pose(x, y + 1, 21, BLANC)
            for x in range(x0 + 1, x1):
                if v.nom_de(x, y + 1, 22).endswith("white_concrete") and alea.random() < 0.55:
                    bacs.append((x, 22, "south"))
            jardiniere(v, bacs, y + 1, ("oak", "dark_oak", "azalea")[i % 3], 3)
            # porte-fenêtre du séjour
            xp = 6 + 4 if not miroir else 37 - 4
            v.vide(xp, y + 1, 19, xp, y + 2, 20); v.porte(xp, y + 1, 19, "birch_door", "south", ouverte=bool(alea.random() < 0.6))
            if alea.random() < 0.3:
                poser(v, xp + 2, y + 1, 21, ("chaise_bistrot", "transat", "corde_linge")[int(alea.integers(3))], "north" if False else "south")
            if i % 4 == 2:
                petit_arbre(v, x0 + 1 if miroir else x1 - 1, y + 1, 21, 3, "dark_oak", "oak_fence" if False else "oak_log", 1.6)
    for x in (4, 5, 19, 24, 38, 39):                                 # refends verticaux qui tiennent les balcons
        v.boite(x, 0, 21, x, toit + 1, 22 if x not in (5, 38) else 21, BETON)
    # rez-de-chaussée : hall traversant, laverie, loge du gardien, local à vélos, petite épicerie
    v.vide(20, 1, 19, 23, 3, 22); v.vide(21, 1, 19, 22, 3, 20)
    plan(v, 6, 7, 0, """
VVVV.#tz#C..C
.....#..#C...
.....#d##C..e
bb...d......e
.....#.......
##d###..###d#
RR.R#...#wWw.
....d...#....
R..R#...d..TT
....#...#c...
R.RR#...#www.
....#...#....
""", {"V": "velo_abandonne", "b": "l:t2_etabli", "t": "toilettes", "z": "lavabo_colonne", "C": "l:t1_etagere_garage", "e": "l:t2_caisse_outils", "R": "rayon_magasin_vide", "w": "machine_a_laver", "W": "l:t1_lave_linge", "T": "table_cuisine", "c": "chaise_bois"},
         h=3, porte="acacia_door", sol="d:linoleum_gris")
    plan(v, 25, 7, 0, """
.LLn#bb..C#z.
.LL.#.c...#.t
.....#....d..
#d####....###
.............
####_#####d##
kk..f#......r
.TT..#R.RR..r
Mp...#......r
M....#R.RR..C
.....#......C
.............
""", {"L": "lit_simple", "n": "l:t1_table_chevet", "b": "bureau_travail", "c": "chaise_bureau", "C": "l:t3_caisse_police" if False else "l:t1_classeur_metal", "z": "lavabo_colonne", "t": "toilettes", "k": "canape_use", "f": "fauteuil_use", "T": "table_basse",
          "M": "meuble_tele", "p": "plante_morte", "R": "rayon_magasin", "r": "l:t2_etagere_conserves"}, h=3, porte="acacia_door", sol="d:linoleum_gris")
    v.vide(19, 1, 11, 19, 2, 11); v.vide(24, 1, 11, 24, 2, 11)
    v.vide(18, 1, 12, 18, 2, 18) if False else None
    v.boite(20, 0, 12, 23, 0, 22, "smooth_stone")
    v.porte(23, 1, 12, "acacia_door", "south") if False else None
    # entrée du hall : le palier du rez-de-chaussée se rejoint par les deux ailes
    for x, s in ((15, 1), (28, -1)):
        v.vide(x, 1, 19, x, 2, 20); v.porte(x, 1, 19, "birch_door", "south", ouverte=True); v.entree(x, 21, principale=s == 1)
    v.vide(12, 1, 5, 12, 2, 6); v.porte(12, 1, 6, "iron_door", "north", ouverte=True); v.entree(12, 4, "north", principale=False)
    v.boite(12, 4, 21, 31, 4, 22, "smooth_stone")
    # toit : potager des survivants, édicule, citernes
    v.murs(X0, toit + 1, Z0, X1, toit + 1, Z1, BETON)
    boite(v, (19, 9, 24, 18), toit + 1, toit + 4, BLANC); v.vide(20, toit + 1, 10, 23, toit + 3, 17)
    v.vide(20, toit, 13, 22, toit + 3, 16); cage(v, 20, 13, [47, toit], "south", 1, None, porte=None)
    v.boite(19, toit + 4, 9, 24, toit + 4, 18, "smooth_stone"); v.vide(21, toit + 1, 9, 21, toit + 2, 9); v.porte(21, toit + 1, 9, "acacia_door", "north", ouverte=True)
    potager(v, 7, 8, 16, 17, toit)
    toit_technique(v, (27, 7, 37, 18), toit, "smooth_stone", None, objets=("groupe_ventilation", "antenne_parabolique"), friche=0.7)
    for x, z, h in ((30, 10, 6), (34, 15, 7)):
        petit_arbre(v, x, toit + 1, z, h)
    # l'angle est s'est ouvert sur trois étages : appartements visibles de la rue, rampes de gravats
    for y in (23, 27, 31):
        raser(v, 27, y + 1, 12, 37, y + 3, 18)
    plancher_effondre(v, 30, 13, 36, 17, 27, "west", vegetal=0.7)
    plancher_effondre(v, 29, 13, 35, 17, 31, "east", vegetal=0.7)
    for y in range(21, 35):
        for z in range(9, 24):
            for x in range(33, 44):
                d = math.hypot((x - 41) / 7.5, (y - 28.5) / 7.0, (z - 20) / 9.0) + alea.normal() * 0.045
                if d < 1 and v.lire(x, y, z) > 1 and (x >= 37 or z >= 19 or y in (27, 31) and x > 36) and y not in (23,):
                    casser(v, x, y, z)
    tas(v, 41, 1, 19, 3.0, 2.0, "white_concrete", vegetal=0.7)
    v.conteneur(27, 28, 12, "t3_sac_secours", "south"); v.conteneur(28, 24, 18, "t2_malle", "north")
    vitres_cassees(v, X0, 6, Z0, X1, 50, Z1, 0.16, 2.2)
    lierre(v, ["east", "west", "north"], 0.4, y0=1, y1=50, epais=0.5); lierre(v, "south", 0.22, y0=1, y1=50, epais=0.6)
    verdure(v, X0, 5, Z0, X1, 50, Z1, 0.2, portee=2)
    breches(v, o)


def potager(v, x0, z0, x1, z1, y):
    """Bacs de culture en planches, abandonnés depuis peu : le camp des derniers habitants."""
    for z in range(z0, z1, 3):
        v.boite(x0, y + 1, z, x1 - 3, y + 1, z, "rooted_dirt")
        for x in range(x0, x1 - 2):
            if v.alea.random() < 0.75:
                v.pose(x, y + 2, z, ("fern", "grass", "potatoes[age=7]" if "minecraft:potatoes" in B.DEFS else "fern", "wheat[age=7]" if "minecraft:wheat" in B.DEFS else "grass", "azalea")[int(v.alea.integers(5))])
    v.conteneur(x1, y + 1, z0, "t2_outils_jardin", "west"); v.conteneur(x1, y + 1, z0 + 2, "t2_tonneau", "west"); v.conteneur(x1, y + 1, z0 + 4, "t4_sac_eau", "west"); v.conteneur(x1, y + 1, z0 + 6, "t3_sac_chasse", "west")
    v.meuble(x1 - 1, y + 1, z1, "tente_igloo", "north", forcer=False)


# ------------------------------------------------------------------------------------------------ immeuble de brique
BRIQUE = "gray_terracotta"
ATELIER = """
.EEE.....sss..aa....
...........c........
..tt..tt............
..tt..tt......%.....
%...................
.........tt..tt.....
..CC.....tt..tt...C.
..CC..............C.
"""


@batiment("vertigny_briques", "immeuble", (34, 50, 32), niveau=2, zones=ZONE, cave=3, unique=True,
          note="immeuble de brique de huit niveaux : épicerie, atelier de couture, lofts, dépôt ; escaliers de secours en façade et château d'eau en bois sur le toit")
def vertigny_briques(v, alea, o):
    R = X0, Z0, X1, Z1 = (4, 5, 29, 24)                              # pièces de x 6 à 27, z 7 à 22
    ys, toit = [0, 5, 10, 15, 19, 23, 27, 31], 35
    N = rangs(ys, toit)

    def regle(u, n, y, c):
        if y == toit:
            return {0: "stone_bricks", 1: "stone_brick_stairs/t", -1: "smooth_stone"}
        i, k, H = N[y]
        w = (u - 1) % 4
        ded = "black_wool" if i in (0, 3, 4, 6, 7) else "d:enduit_blanc"
        if i == 0:
            if c == "s" and 2 <= u <= n - 3 and w and 1 <= k <= 3:
                return {-1: "glass"}
            return {0: "stone_bricks", 1: "stone_brick_slab/h" if k == 4 else None, -1: ded if k else None}
        if w in (1, 2) and 1 < u < n - 2:
            if k in (2, 3):
                return {-1: "glass"}
            if k == 1:
                return {0: BRIQUE, 1: "smooth_stone_slab/h", -1: ded}
        return {0: BRIQUE, -1: ded if k else None}
    carcasse(v, R, ys, toit, regle, sol="oak_planks")
    I = (6, 7, 27, 22)
    # noyau à l'arrière : escalier et monte-charge
    boite(v, (13, 7, 21, 13), 1, toit, "black_wool")
    cage(v, 14, 8, ys + [toit], "north", 1, "black_wool", "spruce_stairs", "oak_planks", porte="acacia_door")
    gaine(v, 19, 11, ys, "south", "black_wool", cabine=10, ouvertes=0.7)
    v.boite(18, 1, 8, 21, toit, 9, "black_wool")
    plafonds(v, I, ys, toit, (0, 1, 2), "d:lambris_blanc", (13, 7, 21, 13))
    colonnes(v, [(x, 17) for x in (9, 24)], 1, toit - 1, "polished_deepslate")
    # rez-de-chaussée : épicerie à gauche, passage et boîtes aux lettres au milieu, quincaillerie à droite
    v.boite(6, 0, 7, 27, 0, 22, "d:carrelage_damier")
    plan(v, 6, 7, 0, """
.EEE.L#
......#
.kk...#
......#
......#
###d###
r.....d
r.RR.R.
......#
r.RR.R#
r.....#
..CC..#
......#
.N..n.#
......#
......#
""", {"E": "l:t2_etagere_conserves", "L": "l:t2_frigo", "k": "l:t2_congelateur_coffre", "r": "rayon_magasin_vide", "R": "rayon_magasin", "C": "caisse_supermarche", "N": "l:nourriture2_loot_nourriture_4", "n": "l:t1_caddie_renverse"}, h=3, cloison="d:lambris_blanc", porte="acacia_door")
    plan(v, 21, 14, 0, """
#.EEE..
#.....r
_..RR.r
_.....r
#..RR..
#.....p
#.CC...
#.....v
#......
""", {"E": "l:t1_etagere_garage", "r": "rayon_magasin_vide", "R": "rayon_magasin_tombe", "C": "comptoir_accueil", "p": "l:t1_pots_peinture", "v": "l:t2_caisse_outils"}, h=3, cloison="d:lambris_blanc", porte="acacia_door")
    v.boite(22, 1, 7, 27, 4, 13, "black_wool"); v.vide(22, 1, 8, 27, 3, 12); v.vide(24, 1, 13, 24, 2, 13); v.porte(24, 1, 13, "acacia_door", "south", ouverte=True)
    v.conteneur(27, 1, 9, "t2_etabli", "west") if False else v.conteneur(22, 1, 8, "t2_servante", "south"); v.conteneur(26, 1, 8, "t2_caisse_outils", "south"); v.meuble(27, 1, 11, "touret_cable", "west")
    for x in (9, 16, 24):
        v.vide(x, 1, 23, x + (1 if x == 16 else 0), 3, 24)
        if x == 16:
            v.porte_double(17, 1, 23, "dark_oak_door", "south", True); v.pose(16, 3, 23, "glass"); v.pose(17, 3, 23, "glass")
        else:
            v.porte(x, 1, 23, "birch_door", "south", ouverte=True); v.pose(x, 3, 23, "glass")
        v.entree(x, 25, principale=x == 16)
    v.boite(6, 5, 25, 27, 5, 26, "spruce_slab[type=bottom]")          # auvent des boutiques
    for x in (14, 15):
        v.conteneur(x, 1, 14, "t2_boite_aux_lettres", "south") if x == 14 else None
    # atelier de couture au premier, loft habité au deuxième
    y = ys[1]
    plan(v, 6, 14, y, ATELIER.replace("%", "."), {"E": "l:t2_boites_chaussures" if False else "etagere_archives", "s": "l:t2_machine_coudre", "a": "portant_vetements", "c": "chaise_bois", "t": "table_cuisine", "C": "l:t2_cartons"}, h=3)
    plan(v, 6, 7, y, """
rrRr...
.......
.cc....
.mm.mm.
.......
.cc.cc.
.mm.m..
""", {"r": "rouleaux_tapis", "R": "l:t2_malle", "c": "chaise_bois", "m": "table_cuisine"}, h=3)
    for x, z in ((8, 10), (9, 10), (10, 13), (7, 13), (22, 9), (24, 9), (26, 9), (22, 12), (25, 12)):
        v.meuble(x, y + 1, z, "mannequin", "south") if v.libre(x, y + 1, z) and v.libre(x, y + 2, z) and z in (9, 12) else None
    v.conteneur(27, y + 1, 7, "t2_machine_coudre", "south"); v.conteneur(23, y + 1, 7, "t1_tas_vetements", "south")
    y = ys[2]
    v.boite(6, y, 7, 27, y, 22, "d:parquet_sombre"); boite(v, (13, 7, 21, 13), y, y, "black_wool"); cage(v, 14, 8, [ys[2], ys[3]], "north", 1, "black_wool", "spruce_stairs", "oak_planks", porte="acacia_door"); gaine(v, 19, 11, [ys[2]], "south", "black_wool", fond=0, sommet=5)
    plan(v, 6, 7, y, """
LL.n...
LL.....
..a.a..
####_##
tDz#...
...d.p.
w..#...
####...""", {"L": "lit_defait", "n": "l:t1_table_chevet", "a": "l:t2_commode", "t": "toilettes", "D": "douche", "z": "lavabo_colonne", "w": "l:t1_lave_linge", "p": "plante_pot"}, h=3)
    plan(v, 6, 15, y, """
......................
B...ff..........EPHEE.
B...TT............F...
b..kk.........cc......
b.............tt...e..
M.....S.......tt......
M..............c...V..
......................
""", {"B": "bibliotheque", "f": "fauteuil_use", "T": "table_basse", "k": "l:t1_canape", "b": "bibliotheque", "M": "meuble_tele", "S": "sac_frappe", "E": "cuisine_meuble_bas", "P": "cuisine_plaques", "H": "cuisine_evier", "F": "l:t2_frigo" if False else "refrigerateur_ouvert",
          "c": "chaise_bois", "t": "table_cuisine", "e": "l:nourriture2_loot_nourriture_4", "V": "l:t2_vaisselier"}, h=3)
    plan(v, 22, 7, y, """
.cCC..
......
.bb...
.h....
......
_#####""", {"c": "l:t1_classeur_metal", "C": "tableau_liege@1", "b": "bureau_travail", "h": "chaise_bureau"}, h=3)
    # étages du dessus : dépôt, bureaux d'un journal, planchers troués
    for i in range(3, 8):
        y = ys[i]
        if i in (4, 6):
            cloisons(v, (6, 14, 27, 21), y, 3, 2, "d:enduit_blanc")
        if i == 3:
            for z in (16, 19):
                for x in range(11, 24, 2):
                    if x != 17:
                        poser(v, x, y + 1, z, ("etagere_archives", "etagere_archives_vide", "etagere_archives_penchee")[int(alea.integers(3))], "south")
            semer(v, (6, 7, 27, 21), y, ["cartons_archives", "l:t1_cartons_demenagement", "l:t2_bac_rangement", "cartons_eventres", "l:t2_cartons"])
        else:
            semer(v, (6, 7, 27, 21), y, ["chaise_bois_renversee", "table_renversee", "cartons_eventres", "papiers_au_sol", "matelas_brule"], au_mur=False)
            semer(v, (6, 7, 27, 21), y, [("l:t2_malle", "l:t2_valise", "l:t1_matelas", "l:t2_commode")[int(alea.integers(4))], "l:t3_caisse_cartouches" if i == 6 else "l:t1_tas_vetements"])
    plancher_effondre(v, 20, 15, 26, 19, ys[5], "west", vegetal=0.5)
    plancher_effondre(v, 7, 14, 13, 18, ys[7], "east", vegetal=0.5)
    # escaliers de secours sur la façade sud : une volée par étage, toujours dans le même sens
    a0 = 8
    for i, y in enumerate(ys[1:], 1):
        for x in range(a0, a0 + 9):
            v.pose(x, y, 25, avec("d:tole_larmee_dalle", type="top")) if y > 5 else v.pose(x, y, 25, "d:tole_larmee")
            if x == a0 or x >= a0 + 6:
                v.pose(x, y, 26, avec("d:tole_larmee_dalle", type="top")) if y > 5 else v.pose(x, y, 26, "d:tole_larmee")
            v.vide(x, y + 1, 25, x, y + 2, 26)
        for x in (a0 - 1, a0 + 9):
            gardecorps(v, [(x, 25, "o" if x < a0 else "e")], y + 1) if False else None
        H = (ys + [toit])[i + 1] - y
        for k in range(H):                                           # la volée, sur la file de dehors
            v.pose(a0 + 1 + k, y + 1 + k, 26, avec("d:tole_larmee_escalier", facing="east", half="bottom"))
        for x in range(a0, a0 + 9):
            if x == a0 or x >= a0 + 1 + H:
                if v.lire(x, y + 1, 26) < 2:
                    gardecorps(v, [(x, 26, "s" + ("o" if x == a0 else "e" if x == a0 + 8 else ""))], y + 1)
        v.vide(a0 + 7, y + 1, 23, a0 + 7, y + 2, 24)                  # fenêtre arrachée : on entre dans l'étage
    for k in range(5):                                               # l'échelle du bas, déployée
        v.pose(a0 + 8, 1 + k, 26, avec("d:echelle_jaune", facing="south")) if False else None
    for x, z in ((a0 - 1, 26), (a0 + 9, 26)):
        v.boite(x, 1, z, x, toit, z, "polished_deepslate_wall")
    for k in range(5):
        v.pose(a0 + 3, 1 + k, 27, avec("ladder", facing="south"))
        v.pose(a0 + 3, 1 + k, 26, "polished_deepslate") if k < 4 else None
    v.vide(a0 + 2, 6, 27, a0 + 4, 8, 28)
    # toit : château d'eau sur pieds, édicule, pigeonnier
    v.murs(X0, toit + 1, Z0, X1, toit + 1, Z1, BRIQUE); v.murs(X0, toit + 2, Z0, X1, toit + 2, Z1, "stone_brick_slab")
    v.vide(a0 + 5, toit + 1, 23, a0 + 8, toit + 3, 24)
    boite(v, (12, 6, 18, 13), toit + 1, toit + 4, BRIQUE); v.vide(13, toit + 1, 7, 17, toit + 3, 12); v.vide(14, toit, 8, 16, toit + 3, 11)
    cage(v, 14, 8, [ys[7], toit], "north", 1, None, "spruce_stairs", "oak_planks"); v.vide(15, toit + 1, 13, 15, toit + 2, 13); v.porte(15, toit + 1, 13, "acacia_door", "south", ouverte=True)
    chateau_eau(v, 22, 9, toit)
    toit_technique(v, (X0 + 1, Z0 + 1, X1 - 1, Z1 - 1), toit, "smooth_stone", None, objets=("climatiseur", "antenne_parabolique", "groupe_ventilation"), friche=0.5)
    v.conteneur(8, toit + 1, 8, "t3_ratelier_chasse", "south"); v.conteneur(9, toit + 1, 8, "t2_materiel_camping", "south"); v.meuble(8, toit + 1, 11, "tente_igloo", "south")
    trou_toit(v, 22, 19, 2.8, vegetal=0.7, dessus=toit)
    vitres_cassees(v, X0, 6, Z0, X1, toit - 1, Z1, 0.2, 2.0)
    lierre(v, "east", 0.6, y0=1, y1=toit, epais=0.55); lierre(v, ["north", "west"], 0.42, y0=1, y1=toit, epais=0.5); lierre(v, "south", 0.2, y0=5, y1=toit, epais=0.5, profondeur=8)
    verdure(v, X0, 5, Z0, X1, toit - 1, Z1, 0.25, portee=2)
    breches(v, o)


def chateau_eau(v, x, z, y):
    """Citerne de bois cerclée sur quatre pieds de métal (5 x 5, douves et toit conique) ; un trou dans le fond : planque."""
    for i, j in ((0, 0), (4, 0), (0, 4), (4, 4)):
        v.boite(x + i, y + 1, z + j, x + i, y + 4, z + j, "polished_deepslate")
    v.boite(x, y + 4, z, x + 4, y + 4, z + 4, "spruce_planks")
    for k in range(5, 10):
        for i in range(5):
            for j in range(5):
                if (i, j) in ((0, 0), (4, 0), (0, 4), (4, 4)):
                    v.pose(x + i, y + k, z + j, "polished_deepslate_wall") if k in (6, 8) and False else None
                elif i in (0, 4) or j in (0, 4):
                    v.pose(x + i, y + k, z + j, "dark_oak_planks" if k not in (6, 8) else "polished_deepslate")
                else:
                    v.pose(x + i, y + k, z + j, "air")
    for k, r in ((10, 2), (11, 1), (12, 0)):
        for i in range(-r - (1 if k == 10 else 0), r + 1 + (1 if k == 10 else 0)):
            for j in range(-r - (1 if k == 10 else 0), r + 1 + (1 if k == 10 else 0)):
                if abs(i) + abs(j) < 2 * r + 2 and not (abs(i) == 3 and abs(j) == 3):
                    b = max(abs(i), abs(j)) == r + (1 if k == 10 else 0)
                    f = "north" if j > 0 and abs(j) >= abs(i) else "south" if j < 0 and abs(j) >= abs(i) else "west" if i > 0 else "east"
                    v.pose(x + 2 + i, y + k, z + 2 + j, avec("deepslate_tile_stairs", facing=f, half="bottom") if b and r else "deepslate_tiles")
    v.vide(x + 2, y + 4, z + 2, x + 2, y + 4, z + 2)
    v.boite(x + 2, y + 1, z + 3, x + 2, y + 6, z + 3, "polished_deepslate"); v.pose(x + 2, y + 5, z + 3, "air"); v.pose(x + 2, y + 6, z + 3, "air")
    for k in range(1, 5):
        v.pose(x + 2, y + k, z + 2, avec("ladder", facing="north"))
    v.conteneur(x + 1, y + 5, z + 1, "t4_paquetage", "south"); v.conteneur(x + 3, y + 5, z + 1, "t4_caisse_munitions_bois", "south")
