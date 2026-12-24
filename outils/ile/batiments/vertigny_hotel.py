"""Vertigny : le Grand Hôtel, dix étages, enseigne sur le toit, incendie ancien au septième."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vertigny_aides import *  # noqa: E402,F401,F403

CREPI, PIERRE, BAS = "white_concrete", "quartz_bricks", "stone_bricks"
CHAMBRE = """
tl#..
..d.a
D.#..
###.p
....c
LLn.m
LL...
"""
LEG = {"t": "toilettes", "l": "lavabo_colonne", "D": "douche", "c": "fauteuil_use", "n": "table_chevet", "p": "", "m": "bureau_chambre"}


def chambre(v, x, z, y, nord, etat):
    """Chambre d'hôtel de 5 x 7 : (x, z) coin nord-ouest ; nord : fenêtre au nord (porte au sud). etat : 0 en ordre, 1 fouillée, 2 presque vide."""
    a = v.alea
    l = [q for q in CHAMBRE.strip("\n").split("\n")]
    if nord:
        l = l[::-1]
    if a.random() < 0.5:                                             # miroir : la porte reste du même côté du mur mitoyen
        l = [q[::-1] for q in l]
    leg = dict(LEG)
    leg["L"] = ("lit_double", "lit_defait", "lit_defait")[etat]
    leg["a"] = ("l:t2_armoire", "armoire_renversee", "")[etat] if etat != 1 else "l:t2_armoire"
    leg["p"] = ("l:t2_valise", "l:t1_valise_ouverte", "")[etat]
    if etat == 2:
        l = [q.replace("c", ".").replace("m", ".").replace("n", "x" if a.random() < 0.3 else ".") for q in l]
        leg["x"] = "l:t1_table_chevet"
    leg = {k: b for k, b in leg.items() if b}
    l = ["".join(c if c in leg or c in "#d." else "." for c in q) for q in l]
    plan(v, x, z, y, "\n".join(l), leg, cloison="d:papier_peint_rayures", porte="d:porte_motel")


@batiment("vertigny_hotel", "immeuble", (45, 62, 33), niveau=3, zones=ZONE, cave=3, unique=True, note="Grand Hôtel de dix étages : hall, salon, restaurant, chambres avec salle de bain, suite, incendie au septième, enseigne et piscine vide sur le toit")
def vertigny_hotel(v, alea, o):
    R = X0, Z0, X1, Z1 = (4, 5, 40, 24)
    ys = [0, 5] + [9 + 4 * i for i in range(9)]                      # 11 planchers : 0, 5, 9 … 41
    toit = 45

    def regle(u, n, y, c):
        k = (y - 5) % 4 if y >= 5 else y
        long_ = c in "ns"
        w = u % 6 if long_ else (u + 2) % 5 if False else (u - 1) % 6
        if y == toit:
            return {0: PIERRE, 1: "quartz_stairs/t"}
        if y < 5:
            if y == 0:
                return BAS
            if long_ and w in (2, 3, 4) and y < 5 and c == "s":
                return "glass" if y < 4 else PIERRE
            return BAS
        if y in (5, 13, 41):
            return {0: PIERRE, 1: "quartz_slab/h"}
        if w == 0 or u in (0, n - 1):
            return {0: PIERRE, 1: PIERRE if long_ and 5 < y < 41 and u not in (0, n - 1) and y > 13 else None}
        if w in (2, 3, 4) and k in (1, 2, 3) and (long_ or u in range(3, n - 3)):
            return {0: "air", -1: "glass"} if k != 1 else {0: "quartz_slab/s", -1: CREPI}
        return CREPI
    carcasse(v, R, ys, toit, regle, sol="d:moquette_rouge")
    v.boite(5, 0, 6, 39, 0, 23, "d:carrelage_damier")
    # corridor central et noyau (deux travées au nord)
    noy = (17, 6, 27, 13)
    for y in ys[1:]:
        for z in (13, 16):
            v.boite(5, y + 1, z, 39, y + 3, z, "d:papier_peint_vert")
    boite(v, noy, 1, toit, "d:enduit_blanc")
    cage(v, 18, 7, ys, "north", 1, "d:enduit_blanc", "d:beton_banche_escalier", "smooth_stone", porte="dark_oak_door")
    gaine(v, 23, 11, ys, "south", "d:enduit_blanc", cabine=13)
    gaine(v, 26, 11, ys, "south", "d:enduit_blanc", ouvertes=0.4)
    v.boite(22, 0, 7, 27, toit, 8, "d:enduit_blanc")
    for y in ys:                                                     # lingerie derrière les ascenseurs
        v.vide(23, y + 1, 6, 27, y + 3, 8); v.boite(22, y + 1, 6, 22, y + 3, 9, "d:enduit_blanc"); v.boite(28, y + 1, 6, 28, y + 3, 13, "d:papier_peint_vert") if y else None
    # chambres
    xs = (5, 11, 17, 23, 29, 35)
    for i, y in enumerate(ys[1:]):
        meuble = i in (0, 1, 9)
        for j, x in enumerate(xs):
            for nord in (False, True):
                if nord and j in (2, 3):
                    continue
                if j:
                    v.boite(x - 1, y + 1, 6 if nord else 17, x - 1, y + 3, 12 if nord else 23, "d:papier_peint_rayures")
                if i == 5 and j >= 3:
                    chambre(v, x, 6 if nord else 17, y, nord, 0)
                elif meuble or i % 3 == 2 and (j + nord) % 3 == 0:
                    chambre(v, x, 6 if nord else 17, y, nord, int(alea.integers(0, 2)) if meuble else 1)
                else:
                    chambre(v, x, 6 if nord else 17, y, nord, 2)
                # porte sur le couloir : en face de l'entrée de la chambre (colonne libre du côté du mur)
                zc, zi = (13, 12) if nord else (16, 17)
                col = [c for c in range(5) if v.libre(x + c, y + 1, zi) and v.libre(x + c, y + 1, zi + (-1 if nord else 1)) and g_de(v, x + c, y, zi) == "plein"]
                col = [c for c in col if v.libre(x + c, y + 1, zi + (-3 if nord else 3))] or col
                c = col[0] if col else 3
                if alea.random() < 0.82:
                    v.porte(x + c, y + 1, zc, "dark_oak_door", "south" if nord else "north", ouverte=bool(alea.random() < 0.55))
                else:
                    v.vide(x + c, y + 1, zc, x + c, y + 2, zc)
        for x in (8, 20, 32):
            v.pose(x, y + 3, 14, "d:lampe_suspendue") if meuble else None
        if i % 2:
            v.conteneur(5, y + 1, 14, "t1_chariot_menage", "east")
        v.boite(5, y, 14, 39, y, 15, "d:moquette_rouge")
    # rez-de-chaussée : hall au milieu, salon à l'ouest, restaurant à l'est, cuisine derrière
    for x in (14, 30):
        v.boite(x, 1, 6, x, 4, 23, "d:lambris_blanc"); v.vide(x, 1, 18, x, 3, 21)
    v.boite(28, 1, 13, 39, 4, 13, "d:lambris_blanc"); v.boite(5, 1, 12, 16, 4, 12, "d:lambris_blanc")
    v.vide(15, 1, 6, 16, 4, 11)
    plan(v, 5, 13, 0, """
.BB.k..p.
.f....f..
.TT...TT.
.kk...kk.
.........
.........
.TT...f..
.kk..p...
.........
.....VV..
.........
""", {"B": "bibliotheque", "k": "canape_use", "p": "plante_morte", "f": "fauteuil_use", "T": "table_basse", "V": "l:t2_buffet"}, h=4)
    v.meuble(6, 1, 22, "plante_renversee"); v.conteneur(12, 1, 23, "t2_valises_anciennes", "north")
    plan(v, 15, 14, 0, """
...............
...............
...............
CCCCCC.........
......v........
...........kk..
...........TT..
.p.........kk..
.............p.
""", {"C": "comptoir_accueil>s", "p": "plante_morte", "v": "l:t2_valise", "k": "canape_use", "T": "table_basse"}, h=4)
    v.meuble(16, 1, 16, "chaise_bureau", "south"); v.conteneur(19, 1, 16, "t1_sac_a_main", "north"); v.conteneur(15, 1, 15, "t2_malle", "east")
    v.meuble(17, 1, 9, "etagere_archives_vide", "east") if False else None
    # bagagerie derrière l'accueil (x 5 à 13, z 6 à 11)
    plan(v, 5, 6, 0, """
.VVv..#..c
......#.b.
.v.CC.d...
......#...
##_####..T
.......a..
""", {"V": "l:t2_valises_anciennes", "v": "l:t2_valise", "C": "l:t1_etagere_garage", "b": "bureau_travail", "c": "l:t1_classeur_metal", "T": "classeur_tombe", "a": "papiers_au_sol"}, h=4)
    v.vide(9, 1, 12, 10, 2, 12); v.porte(9, 1, 12, "d:porte_sanitaires", "south", ouverte=True); v.vide(10, 1, 12, 10, 2, 12); v.pose(10, 1, 12, "d:lambris_blanc"); v.pose(10, 2, 12, "d:lambris_blanc")
    # restaurant
    plan(v, 31, 14, 0, """
.........
c.tt.tt..
.........
c.tt.tt.r
.........
..tt.tt..
.........
..tt.r.S.
.........
""", {"c": "l:t2_vaisselier", "t": "table_bistrot", "r": "table_renversee", "S": "chaise_bistrot"}, h=4)
    for x, z in ((33, 14), (34, 16), (36, 14), (37, 16), (33, 18), (36, 18), (34, 20), (37, 20), (33, 22)):
        poser(v, x, 1, z, "chaise_bistrot", ("south", "north")[z % 4 == 2])
    # cuisine
    plan(v, 29, 6, 0, """
.EPEHEE.F..
...........
..TTT.TT...
.......v...
.R.......N.
.......n...
.x......n..
""", {"E": "cuisine_meuble_bas", "P": "cuisine_plaques", "H": "cuisine_evier", "T": "table_metal", "F": "l:t2_frigo", "R": "l:t1_element_cuisine", "N": "l:nourriture3_loot_nourriture_1", "n": "l:nourriture2_loot_nourriture_4", "v": "chaise_bois_renversee",
        "x": "l:t1_poubelle_cuisine"}, h=4, sol="d:carrelage_blanc")
    v.vide(33, 1, 13, 34, 2, 13); v.porte_double(33, 1, 13, "bamboo_door", "south", True)
    v.vide(29, 1, 7, 29, 2, 7)
    # entrée : perron, marquise sur deux colonnes, porte à deux battants
    v.vide(21, 1, Z1, 23, 3, Z1); v.pose(21, 1, Z1, "glass"); v.pose(21, 2, Z1, "glass"); v.pose(21, 3, Z1, "glass"); v.pose(22, 3, Z1, "glass"); v.pose(23, 3, Z1, "glass")
    v.porte_double(23, 1, Z1, "birch_door", "south", True) if False else v.porte_double(22, 1, Z1, "birch_door", "south", True)
    v.boite(17, 0, 25, 27, 0, 29, "polished_diorite"); v.boite(17, 5, 25, 27, 5, 29, PIERRE)
    for x in (17, 27):
        v.boite(x, 1, 29, x, 4, 29, "quartz_pillar")
    v.boite(17, 6, 29, 27, 6, 29, "quartz_slab"); v.boite(17, 6, 25, 17, 6, 29, "quartz_slab"); v.boite(27, 6, 25, 27, 6, 29, "quartz_slab")
    prairie(v, 18, 25, 26, 28, 5, 0.6)
    v.entree(22, 30); v.vide(4, 1, 14, 4, 2, 15); v.porte(4, 1, 14, "iron_door", "west", ouverte=True); v.pose(4, 1, 15, BAS); v.pose(4, 2, 15, BAS); v.entree(3, 14, "west", principale=False)
    v.vide(4, 1, 7, 4, 2, 7) if False else None
    v.vide(40, 1, 8, 40, 2, 8); v.porte(40, 1, 8, "iron_door", "east", ouverte=True); v.entree(41, 8, "east", principale=False)
    # balcons du premier et du dernier étage, au milieu de la façade
    for y in (5, 41):
        for x in range(12, 33):
            v.pose(x, y, 25, PIERRE) if not (17 <= x <= 27 and y == 5) else None
            if not (17 <= x <= 27 and y == 5):
                gardecorps(v, [(x, 25, "s" + ("o" if x == 12 else "") + ("e" if x == 32 else ""))], y + 1)
    # toit : terrasse, piscine vide au milieu, édicule, enseigne
    v.boite(X0, toit, Z0, X1, toit, Z1, "smooth_stone")
    v.murs(X0, toit + 1, Z0, X1, toit + 1, Z1, PIERRE); v.murs(X0, toit + 2, Z0, X1, toit + 2, Z1, "quartz_slab")
    boite(v, (16, 5, 28, 13), toit + 1, toit + 5, CREPI)
    v.vide(17, toit + 1, 6, 27, toit + 4, 12)
    cage(v, 18, 7, [41, toit], "north", 1, "d:enduit_blanc", "d:beton_banche_escalier", "smooth_stone", porte=None)
    v.vide(21, toit + 1, 12, 24, toit + 2, 13); v.vide(18, toit + 1, 12, 20, toit + 2, 12); v.boite(17, toit + 1, 6, 17, toit + 4, 12, CREPI)
    v.boite(16, toit + 5, 5, 28, toit + 5, 13, PIERRE)
    v.vide(20, toit + 1, 13, 21, toit + 2, 13); v.porte(20, toit + 1, 13, "iron_door", "south", ouverte=True); v.pose(21, toit + 1, 13, CREPI); v.pose(21, toit + 2, 13, CREPI)
    v.meuble(23, toit + 1, 6, "cuve_inox", "south"); v.conteneur(26, toit + 1, 7, "t4_caisse_explosifs", "west"); v.conteneur(22, toit + 1, 10, "t3_extincteurs", "south")
    piscine(v, 8, 15, 15, 22, toit)
    toit_technique(v, (29, Z0, X1, Z1), toit, "smooth_stone", None, objets=("grand_groupe_ventilation", "groupe_ventilation", "groupe_ventilation"), friche=0.45)
    v.murs(X0, toit + 1, Z0, X1, toit + 1, Z1, PIERRE)
    for x in range(8, 38, 5):
        v.boite(x, toit + 1, 21, x, toit + 4, 21, "polished_deepslate")
    v.boite(7, toit + 4, 21, 38, toit + 4, 21, "polished_deepslate")
    enseigne(v, 9, toit + 5, 21, "HOTEL", "red_concrete", "south", sauf=(2,), echelle=1) if False else enseigne_hotel(v, 8, toit + 5, 21)
    # dégâts : feu au septième, toit crevé à l'est, plancher tombé
    incendie(v, 22, 25, 5, 40, 29, 24, 0.75)
    plancher_effondre(v, 34, 18, 38, 22, 29, "west", vegetal=0.2)
    trou_toit(v, 35, 11, 3.4, vegetal=0.8, dessus=toit + 1)
    vitres_cassees(v, X0, 6, Z0, X1, 44, Z1, 0.18, 2.2)
    lierre(v, "south", 0.34, y0=1, y1=44, epais=0.5); lierre(v, ["east", "west", "north"], 0.4, y0=1, y1=44, epais=0.5)
    verdure(v, X0, 5, Z0, X1, 44, Z1, 0.2, portee=2)
    breches(v, o)


def enseigne_hotel(v, x, y, z):
    """HOTEL en lettres rouges de 5 de haut ; le T s'est couché sur le toit."""
    k = x
    for n, c in enumerate("HOTEL"):
        m = LETTRES[c]
        for j, l in enumerate(m):
            for i, p in enumerate(l):
                if p != "#":
                    continue
                for a in (0, 1):
                    if n == 2:
                        v.pose(k + i * 2 + a, y - 4, z - 5 + (4 - j) if False else z - 1 - (4 - j), "red_concrete") if v.libre(k + i * 2 + a, y - 4, z - 1 - (4 - j)) else None
                    else:
                        v.pose(k + i * 2 + a - (1 if len(l) == 3 and i == 2 and False else 0), y + 4 - j, z, "red_concrete")
        k += 6


def piscine(v, x0, z0, x1, z1, y):
    """Bassin vide creusé dans la terrasse : on y marche, l'eau de pluie reste au fond."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            bord = x in (x0, x1) or z in (z0, z1)
            v.pose(x, y, z, "d:carrelage_blanc" if bord else "air")
    v.boite(x0 - 1, y, z0 - 1, x1 + 1, y, z0 - 1, "d:carrelage_blanc"); v.boite(x0 - 1, y, z1 + 1, x1 + 1, y, z1 + 1, "d:carrelage_blanc")
    v.boite(x0 - 1, y, z0 - 1, x0 - 1, y, z1 + 1, "d:carrelage_blanc"); v.boite(x1 + 1, y, z0 - 1, x1 + 1, y, z1 + 1, "d:carrelage_blanc")
