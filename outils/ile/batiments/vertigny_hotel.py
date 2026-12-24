"""Vertigny : le Grand Hôtel, dix étages, enseigne sur le toit, incendie ancien aux cinquième et sixième."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vertigny_aides import *  # noqa: E402,F401,F403

CREPI, PIERRE, BAS = "white_concrete", "quartz_bricks", "stone_bricks"
MUR = "d:papier_peint_rayures"
CHAMBRE = """
tl#..
..d.a
D.#..
###..
.mm.c
LLn..
LL..p
"""


def chambre(v, x, z, y, nord, etat, butin_=0.5):
    """Chambre d'hôtel de 5 x 7 : (x, z) coin nord-ouest ; nord : fenêtre au nord (porte au sud). etat : 0 en ordre, 1 fouillée, 2 presque vide. butin_ : chance d'y trouver un conteneur."""
    a = v.alea
    l = CHAMBRE.strip("\n").split("\n")
    if nord:
        l = l[::-1]
    if a.random() < 0.5:                                             # miroir : jamais deux chambres pareilles côte à côte
        l = [q[::-1] for q in l]
    leg = {"t": "toilettes", "l": "lavabo_colonne", "D": "douche", "c": "fauteuil_use", "n": "table_chevet", "m": "bureau_chambre", "L": "lit_double" if etat == 0 else "lit_defait"}
    if etat == 2:
        leg = {"t": "toilettes", "l": "lavabo_colonne"}
        if a.random() < 0.45:
            leg["L"] = "lit_defait"
        elif a.random() < 0.5:
            leg["m"] = "table_renversee"
    if a.random() < butin_:
        leg[("a", "p")[int(a.integers(2))]] = ("l:t2_armoire", "l:t2_valise", "l:t1_valise_ouverte", "l:t2_valises_anciennes", "l:t1_tas_vetements")[int(a.integers(5))]
    elif etat == 1:
        leg["p"] = "plante_renversee"
    l = ["".join(c if c in leg or c in "#d." else "." for c in q) for q in l]
    plan(v, x, z, y, "\n".join(l), leg, cloison=MUR, porte="d:porte_motel")


SALON = """
.BB.kk.p.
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
"""
ACCUEIL = """
...............
...............
...............
CCCCCC.........
......v........
...........kk..
...........TT..
.p.........kk..
.............p.
"""
RESTAURANT = """
.........
c.tt.tt..
.........
c.tt.tt..
.........
..tt.trr.
.........
..tt.rr.S
.........
"""
CUISINE = """
.EPEHEE.F..
...........
..TTT.TT...
.......v...
.R.......N.
.......n...
.x......n..
"""
BAGAGES = """
.VVv..#..c
......#bb.
.v.CC.d...
......#..T
##_####..T
.......a..
"""


@batiment("vertigny_hotel", "immeuble", (45, 58, 33), niveau=3, zones=ZONE, cave=3, unique=True,
          note="Grand Hôtel de dix étages : hall, salon, restaurant, cuisine, chambres avec salle de bain, deux étages brûlés, piscine vide et enseigne sur le toit")
def vertigny_hotel(v, alea, o):
    R = X0, Z0, X1, Z1 = (3, 4, 41, 25)                              # façade dehors, doublage dedans : pièces de x 5 à 39 et z 6 à 23
    ys, toit = [0, 6, 11, 16, 20, 24, 28, 32, 36, 40], 45
    N = rangs(ys, toit)

    def regle(u, n, y, c):
        w = (u - 1) % 6
        if y == toit:
            return {0: PIERRE, 1: "quartz_stairs/t", -1: "smooth_stone"}
        i, k, H = N[y]
        baie = w in (2, 3, 4)
        if i == 0:
            if c == "s" and baie and k:
                return {-1: "glass"} if k < 5 else {0: PIERRE, -1: "d:lambris_blanc"}
            if baie and k in (2, 3):
                return {-1: "glass"}
            return {0: BAS, -1: "d:lambris_blanc" if k else None}
        if k == 0 and i in (1, 3, 9):
            return {0: PIERRE, 1: "quartz_slab/h"}
        if w == 0 or u in (0, 1, n - 2, n - 1):
            return {0: PIERRE, -1: MUR, 1: PIERRE if c in "ns" and w == 0 and ys[3] < y < ys[9] and 1 < u < n - 2 else None}
        if baie and 1 <= k <= 3:
            return {-1: "glass"} if k > 1 else {0: "quartz_slab/s", -1: MUR}
        return {0: CREPI, -1: MUR}
    carcasse(v, R, ys, toit, regle, sol="smooth_stone")
    I, noy = (5, 6, 39, 23), (17, 6, 27, 13)
    v.boite(5, 0, 6, 39, 0, 23, "polished_diorite")
    for i, y in enumerate(ys[1:], 1):                                # moquette : entière là où l'hôtel est meublé, en lambeaux ailleurs
        v.boite(5, y, 6, 39, y, 23, "d:moquette_rouge")
        if i not in (1, 2, 9):
            for dz, dx in np.argwhere(v.taches((1, 18, 35), 0.70, 6.5)[0]):      # de grands lambeaux, jamais des carrés semés
                v.pose(5 + int(dx), y, 6 + int(dz), "smooth_stone")
        for z in (13, 16):
            v.boite(5, y + 1, z, 39, y + 3, z, "d:papier_peint_vert")
    # noyau : escalier, deux ascenseurs, le reste plein (rien à dessiner)
    boite(v, noy, 1, toit, "d:enduit_blanc")
    cage(v, 18, 8, ys + [toit], "north", 1, "d:enduit_blanc", porte="dark_oak_door")
    gaine(v, 23, 11, ys, "south", "d:enduit_blanc", cabine=16, sommet=5)
    gaine(v, 26, 11, ys, "south", "d:enduit_blanc", ouvertes=0.4, sommet=5)
    plafonds(v, I, ys, toit, (0, 1, 2, 9), "d:plafond_dalles", noy)
    # chambres
    for i, y in enumerate(ys[1:], 1):
        meuble = i in (1, 2, 9)
        for j, x in enumerate((5, 11, 17, 23, 29, 35)):
            for nord in (True, False):
                if nord and j in (2, 3):
                    continue
                if j:
                    v.boite(x - 1, y + 1, 6 if nord else 17, x - 1, y + 3, 12 if nord else 23, MUR)
                chambre(v, x, 6 if nord else 17, y, nord, int(alea.integers(0, 2)) if meuble else 2, 0.55 if meuble else 0.10)
                zc, zi, s = (13, 12, -1) if nord else (16, 17, 1)    # la porte donne sur l'entrée de la chambre, jamais sur la salle de bain
                col = [c for c in range(5) if all(v.libre(x + c, y + 1, zi + s * k) for k in (0, 1, 2, 3))]
                c = col[0] if col else 3
                if alea.random() < 0.82:
                    v.porte(x + c, y + 1, zc, "dark_oak_door", "south" if nord else "north", ouverte=bool(alea.random() < 0.55))
                else:
                    v.vide(x + c, y + 1, zc, x + c, y + 2, zc)
        if meuble:
            for x in (8, 20, 32):
                v.pose(x, y + 3, 14, "d:lampe_suspendue")
        if i % 4 == 1:
            v.conteneur(10, y + 1, 14, "t1_chariot_menage", "south")
    # rez-de-chaussée : hall au milieu, salon à l'ouest, restaurant à l'est, cuisine et bagagerie derrière
    for x in (14, 30):
        v.boite(x, 1, 6, x, 4, 23, "d:lambris_blanc"); v.vide(x, 1, 18, x, 3, 21)
    v.boite(28, 1, 13, 39, 4, 13, "d:lambris_blanc"); v.boite(5, 1, 12, 16, 4, 12, "d:lambris_blanc")
    v.vide(15, 1, 6, 16, 4, 11)
    leg = {"B": "bibliotheque", "k": "canape_use", "p": "plante_morte", "f": "fauteuil_use", "T": "table_basse", "V": "l:t2_buffet", "C": "comptoir_accueil>s", "v": "l:t2_valise", "c": "l:t2_vaisselier", "t": "table_bistrot",
           "r": "table_renversee", "S": "chaise_bistrot"}
    plan(v, 5, 13, 0, SALON, leg, h=4)
    v.meuble(6, 1, 22, "plante_renversee"); v.conteneur(12, 1, 23, "t2_valises_anciennes", "north")
    plan(v, 15, 14, 0, ACCUEIL, leg, h=4)
    v.meuble(16, 1, 16, "chaise_bureau", "south"); v.conteneur(19, 1, 16, "t1_sac_a_main", "north"); v.conteneur(15, 1, 15, "t2_malle", "east")
    plan(v, 5, 6, 0, BAGAGES, {"V": "l:t2_valises_anciennes", "v": "l:t2_valise", "C": "l:t1_etagere_garage", "b": "bureau_travail", "c": "l:t1_classeur_metal", "T": "classeur_tombe", "a": "papiers_au_sol"}, h=4)
    v.porte(11, 1, 12, "d:porte_sanitaires", "south", ouverte=True)
    plan(v, 31, 14, 0, RESTAURANT, leg, h=4)
    for x, z in ((33, 14), (34, 16), (36, 14), (37, 16), (33, 18), (36, 18), (34, 20), (37, 20), (33, 22)):
        poser(v, x, 1, z, "chaise_bistrot", ("south", "north")[z % 4 == 2])
    plan(v, 29, 6, 0, CUISINE, {"E": "cuisine_meuble_bas", "P": "cuisine_plaques", "H": "cuisine_evier", "T": "table_metal", "F": "l:t2_frigo", "R": "l:t1_element_cuisine", "N": "l:nourriture3_loot_nourriture_1",
                                "n": "l:nourriture2_loot_nourriture_4", "v": "chaise_bois_renversee", "x": "l:t1_poubelle_cuisine"}, h=4, sol="d:carrelage_blanc")
    v.vide(33, 1, 13, 34, 2, 13); v.porte_double(33, 1, 13, "bamboo_door", "south", True)
    for x, z in ((9, 17), (22, 18), (35, 18)):
        v.pose(x, 4, z, "d:lampe_suspendue")
    # entrée : perron et marquise ; portes de service à l'ouest et à l'est
    v.vide(21, 1, 24, 23, 3, 25); v.boite(21, 1, 24, 21, 3, 24, "glass"); v.boite(21, 3, 24, 23, 3, 24, "glass")
    v.porte_double(22, 1, 24, "birch_door", "south", True)
    v.boite(17, 0, 25, 27, 0, 29, "polished_diorite"); v.boite(17, 5, 26, 27, 5, 29, PIERRE)
    for x in (17, 27):
        v.boite(x, 1, 29, x, 4, 29, "quartz_pillar")
        v.boite(x, 6, 26, x, 6, 29, "quartz_slab")
    v.boite(17, 6, 29, 27, 6, 29, "quartz_slab")
    prairie(v, 18, 26, 26, 28, 5, 0.6)
    v.entree(22, 30)
    v.vide(3, 1, 14, 4, 2, 14); v.porte(4, 1, 14, "iron_door", "west", ouverte=True); v.entree(2, 14, "west", principale=False)
    v.vide(40, 1, 8, 41, 2, 8); v.porte(40, 1, 8, "iron_door", "east", ouverte=True); v.entree(42, 8, "east", principale=False)
    # balcons filants du premier et du dernier étage
    for y in (6, 40):
        for x in range(10, 35):
            if 17 <= x <= 27 and y == 6:
                continue
            v.pose(x, y, 26, PIERRE)
            gardecorps(v, [(x, 26, "s" + ("o" if x == 10 or x == 28 and y == 6 else "") + ("e" if x == 34 or x == 16 and y == 6 else ""))], y + 1)
        for x in (13, 31):
            v.vide(x, y + 1, 24, x, y + 2, 25)
    # toit : terrasse, piscine, édicule, enseigne
    v.boite(X0, toit, Z0, X1, toit, Z1, "smooth_stone")
    v.murs(X0, toit + 1, Z0, X1, toit + 1, Z1, PIERRE); v.murs(X0, toit + 2, Z0, X1, toit + 2, Z1, "quartz_slab")
    v.murs(16, toit + 1, 6, 28, toit + 4, 13, CREPI); v.vide(21, toit + 1, 8, 27, toit + 3, 12); v.boite(16, toit + 5, 6, 28, toit + 5, 13, PIERRE)
    v.vide(17, toit + 1, 7, 27, toit + 4, 7); v.boite(17, toit + 1, 7, 21, toit + 4, 7, "d:enduit_blanc")
    v.vide(21, toit + 1, 8, 21, toit + 3, 11); v.vide(22, toit + 1, 13, 22, toit + 2, 13); v.porte(22, toit + 1, 13, "iron_door", "south", ouverte=True)
    v.meuble(25, toit + 1, 9, "cuve_inox", "south"); v.conteneur(27, toit + 1, 10, "t4_caisse_explosifs", "west"); v.conteneur(24, toit + 1, 12, "t3_extincteurs", "north")
    piscine(v, 7, 14, 15, 22, toit)
    toit_technique(v, (29, Z0 + 1, X1 - 1, Z1 - 1), toit, "smooth_stone", None, objets=("grand_groupe_ventilation", "groupe_ventilation", "groupe_ventilation"), friche=0.45)
    prairie(v, 16, 14, 28, 24, toit, 0.35)
    for x in range(8, 38, 5):
        v.boite(x, toit + 1, 24, x, toit + 3, 24, "polished_deepslate")
    v.boite(7, toit + 4, 24, 38, toit + 4, 24, "polished_deepslate")
    k = 8
    for n, c in enumerate("HOTEL"):                                  # lettres doublées en largeur ; le T s'est couché sur la terrasse
        for j, l in enumerate(LETTRES[c]):
            for i, p in enumerate(l):
                for a in (0, 1):
                    if p == "#":
                        v.pose(k + i * 2 + a, toit + 1 if n == 2 else toit + 9 - j, 23 - (4 - j) if n == 2 else 24, "red_concrete")
        k += 6
    # dégâts : feu au cinquième et au sixième dans l'angle est, toit crevé
    for y in (ys[5], ys[6]):
        raser(v, 29, y + 1, 17, 39, y + 3, 23)
    plancher_effondre(v, 31, 18, 37, 21, ys[6], "west", vegetal=0.2)
    v.conteneur(39, ys[5] + 1, 22, "t3_malle_pompier", "west"); v.conteneur(29, ys[6] + 1, 23, "t3_tenue_feu", "east")
    incendie(v, 22, ys[5], Z0, X1, ys[7] + 3, Z1, 0.75)
    trou_toit(v, 35, 11, 3.4, vegetal=0.8)
    vitres_cassees(v, X0, 6, Z0, X1, 44, Z1, 0.18, 2.2)
    lierre(v, "south", 0.34, y0=1, y1=44, epais=0.5); lierre(v, ["east", "west", "north"], 0.4, y0=1, y1=44, epais=0.5)
    verdure(v, X0, 6, Z0, X1, 44, Z1, 0.2, portee=2)
    fenetres_boisees(v, R, ys[1:8], 5)
    breches(v, o)


def piscine(v, x0, z0, x1, z1, y):
    """Bassin vide surélevé : margelle à y + 2, marches pour y monter et en sortir ; fond de carrelage, eau de pluie et mousse dans un coin."""
    v.murs(x0, y + 1, z0, x1, y + 2, z1, "d:carrelage_blanc")
    v.boite(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, "d:carrelage_blanc")
    v.vide(x0 + 1, y + 1, z0 + 1, x1 - 1, y + 4, z1 - 1)
    for k in (0, 1):
        for x in (x1 + 1 + (1 - k),):
            v.boite(x, y + 1, z0 + 2, x, y + 1 + k, z0 + 4, "d:carrelage_blanc")
            v.boite(x, y + 1 + k, z0 + 2, x, y + 1 + k, z0 + 4, avec("quartz_stairs", facing="west"))
        v.boite(x1 - 1 - (1 - k), y + 1 + k, z0 + 2, x1 - 1 - (1 - k), y + 1 + k, z0 + 4, avec("quartz_stairs", facing="east")) if k else v.boite(x1 - 2, y + 1, z0 + 2, x1 - 2, y + 1, z0 + 4, avec("quartz_stairs", facing="east"))
    v.boite(x1 - 1, y + 1, z0 + 2, x1 - 1, y + 1, z0 + 4, "d:carrelage_blanc")
    v.meuble(x0 + 3, y + 1, z0 + 1, "transat", "east"); v.conteneur(x0 + 5, y + 1, z1 - 1, "t2_sac_sport", "north")
    prairie(v, x0 + 1, z0 + 3, x0 + 5, z1 - 1, y, 0.55)
