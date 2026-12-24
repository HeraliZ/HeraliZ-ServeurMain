"""Vertigny, immeubles de bureaux : la tour Miroir (verre) et le centre administratif en béton."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vertigny_aides import *  # noqa: E402,F401,F403

BETON = "light_gray_concrete"
RUINE_BUREAU = ("bureau_renverse", "chaise_bureau_renversee", "classeur_tombe", "bureau_metal", "chaise_bureau", "cartons_eventres")

HALL = """
....................
.a.p..........p..a..
.a................a.
....................
.....#d#####........
.....#v...x#........
.....#v..k.#........
.....###i###........
....................
....................
"""


@batiment("vertigny_tour_miroir", "immeuble", (34, 84, 34), niveau=3, zones=ZONE, cave=4, unique=True, note="tour de bureaux en verre, 17 niveaux : hall double, open space, salle des serveurs, direction et terrasse plantée")
def vertigny_tour_miroir(v, alea, o):
    X0, Z0, X1, Z1 = R = (5, 5, 28, 28)
    ys = [0, 6] + [10 + 4 * i for i in range(15)]                    # 17 planchers, le dernier à 66
    toit, ret = 70, 50                                               # à partir de 50, la façade sud recule de 7 : terrasse
    coupe = {(0, 0), (1, 0), (0, 1)}                                 # angles abattus
    FIN = (2, 8, 15, 21)

    def dans(x, z, y):
        a, b = min(x - X0, X1 - x), min(z - Z0, (Z1 if y < ret else Z1 - 7) - z)
        return a >= 0 and b >= 0 and (a, b) not in coupe
    v.boite(X0, -4, Z0, X1, 0, Z1, "smooth_stone")
    V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for y in range(0, toit + 1):
        for z in range(Z0, Z1 + 1):
            for x in range(X0, X1 + 1):
                dd = dans(x, z, y)
                if not dd and not (y == ret and dans(x, z, 0)):
                    continue
                bord = any(not dans(x + i, z + j, 0 if y == ret else y) for i, j in V4)
                if y in ys or y == toit:
                    v.pose(x, y, z, "cyan_terracotta" if bord and y else BETON if y not in (6, 10) else "d:moquette_grise")
                elif y < 6:                                          # hall : la vitre est deux blocs en retrait, on passe sous la tour
                    dedans_ = X0 + 2 <= x <= X1 - 2 and Z0 + 2 <= z <= Z1 - 2
                    b2 = dedans_ and (x in (X0 + 2, X1 - 2) or z in (Z0 + 2, Z1 - 2))
                    col = bord and ((x - X0) in FIN and z in (Z0, Z1) or (z - Z0) in FIN and x in (X0, X1))
                    v.pose(x, y, z, "smooth_stone" if col else "glass" if b2 else "air")
                else:
                    v.pose(x, y, z, "cyan_stained_glass" if bord else "air")
    for c in "nsoe":                                                 # ailettes de béton sur toute la hauteur
        for (a, b, Rq) in ((6, ret, R), (ret + 1, toit + 3, (X0, Z0, X1, Z1 - 7))):
            facade(v, Rq, c, a, b, lambda u, n, y: {1: "smooth_stone"} if u in (FIN if n == 24 else (2, 8, 14)) else None)
    # noyau : escalier, deux ascenseurs, sanitaires derrière
    boite(v, (11, 11, 21, 17), 1, toit + 3, BETON)
    v.vide(16, 1, 12, 20, toit - 1, 13)
    for y in ys[1:]:
        v.boite(16, y, 12, 20, y, 13, BETON)
    cage(v, 12, 12, ys + [toit], "north", 1, BETON, porte="acacia_door")
    gaine(v, 16, 15, ys, "south", BETON, cabine=22)
    gaine(v, 19, 15, ys, "south", BETON, cabine=None, ouvertes=0.35)
    for y in ys:                                                     # local derrière les ascenseurs : porte au nord
        v.porte(18, y + 1, 11, "acacia_door", "north", ouverte=bool(alea.random() < 0.5))
        v.meuble(16, y + 1, 12, "toilettes", "south"); v.meuble(20, y + 1, 12, "lavabo_colonne", "south")
        v.pose(19, y + 1, 13, "d:jonchee[taille=petit]")
    v.vide(13, toit + 1, 17, 13, toit + 2, 17)
    # hall
    v.boite(X0, 0, Z0, X1, 0, Z1, "smooth_stone")
    v.boite(8, 0, 8, 25, 0, 25, "d:carrelage_blanc")
    for z in (26,):
        v.vide(15, 1, z, 18, 3, z)
        v.porte_double(16, 1, z, "birch_door", "south", True)
        v.boite(15, 1, z, 15, 3, z, "cyan_terracotta"); v.boite(18, 1, z, 18, 3, z, "cyan_terracotta"); v.boite(15, 4, z, 18, 4, z, "cyan_terracotta")
        v.pose(16, 3, z, "glass"); v.pose(17, 3, z, "glass")
    v.vide(7, 1, 16, 7, 2, 17); v.porte_double(7, 1, 17, "birch_door", "west", True)
    v.entree(16, 29); v.entree(4, 16, "west", principale=False)
    for x in range(14, 20):
        v.meuble(x, 1, 21, "comptoir_accueil", "south")
    v.meuble(15, 1, 19, "chaise_bureau", "south"); v.meuble(18, 1, 20, "chaise_bureau_renversee", "east")
    v.conteneur(19, 1, 20, "t1_sac_a_main", "south"); v.conteneur(13, 1, 21, "t2_sacoche", "south")
    for z in (23, 24):
        v.meuble(9, 1, z, "canape_use", "east", forcer=False) if z == 23 else None
    v.meuble(23, 1, 22, "canape_use", "west"); v.meuble(23, 1, 24, "fauteuil_use", "west"); v.meuble(21, 1, 23, "table_basse", "east"); v.meuble(9, 1, 25, "plante_morte"); v.meuble(24, 1, 25, "plante_renversee")
    v.meuble(8, 1, 8, "plante_morte"); v.conteneur(8, 1, 10, "t1_distributeur_snacks", "east"); v.conteneur(8, 1, 11, "t1_distributeur_snacks", "east"); v.meuble(8, 1, 13, "fontaine_eau", "east")
    # poste de sécurité dans l'angle nord-est du hall
    plan(v, 20, 8, 0, """
#d###
#...m
#.c.m
#.b.a
#.b.a
##i##""".replace("m", "M").replace("a", "A"), {"M": "ecran_mural_casse>o", "A": "l:t3_casier_police>o", "b": "bureau_metal", "c": "chaise_bureau"}, h=4, cloison="d:enduit_blanc", porte="acacia_door")
    v.conteneur(22, 1, 9, "t3_caisse_police", "south")
    # premier étage : open space ; deuxième : salle des serveurs et salles de réunion
    bureaux(v, 6)
    reunions(v, 10)
    # direction, à 50 : la terrasse
    direction(v, ret)
    # les autres plateaux : nus, chacun son histoire
    nus = [y for y in ys if y not in (0, 6, 10, ret)]
    for n, y in enumerate(nus):
        z1 = Z1 - 1 if y < ret else Z1 - 8
        I = (X0 + 1, Z0 + 1, X1 - 1, z1)
        colonnes(v, [(9, 9), (24, 9), (9, z1 - 3), (24, z1 - 3)], y + 1, y + 3)
        if n % 2:
            cloisons(v, I, y, 3, 3)
        semer(v, I, y, [RUINE_BUREAU[int(alea.integers(len(RUINE_BUREAU)))] for _ in range(3)] + ["papiers_au_sol"] * 2, au_mur=False)
        semer(v, I, y, [["l:t1_classeur_metal", "l:t2_cartons", "l:t2_sacoche", "l:t1_cartons_ecrases"][int(alea.integers(4))]] + (["l:t3_valise_scientifique"] if n % 5 == 2 else []))
    # trois planchers éventrés dans l'angle sud-est : on monte de 18 à 30 par les gravats
    for y, vers in ((22, "north"), (26, "south"), (30, "north")):
        plancher_effondre(v, 22, 19, 26, 26, y, vers, vegetal=0.7)
    for y in (18, 22, 26, 30):
        for z in range(18, 29):
            for x in range(20, 29):
                if v.nom_de(x, y + 1, z).endswith("glass") and math.hypot(x - 28, z - 26) < 6 + alea.normal() * 0.7:
                    v.boite(x, y + 1, z, x, y + 3, z, "air")
    vitres_cassees(v, X0, 7, Z0, X1, toit - 1, Z1, 0.13, 3.0)
    vitres_cassees(v, X0, 1, Z0, X1, 5, Z1, 0.18, 2.4)
    verdure(v, X0, 6, Z0, X1, 66, Z1, 0.22, portee=3)
    # toit : édicule du noyau, antennes, friche
    boite(v, (11, 11, 21, 17), toit + 4, toit + 4, "cyan_terracotta")
    toit_technique(v, (X0 + 2, Z0 + 1, X1 - 2, 10), toit, BETON, None, objets=("grand_groupe_ventilation", "groupe_ventilation", "antenne_parabolique"), friche=0.5)
    facades(v, (X0, Z0, X1, Z1 - 7), toit + 1, toit + 1, lambda u, n, y, c: "cyan_terracotta" if 1 < u < n - 2 else None)
    v.vide(12, toit + 1, 18, 21, toit + 3, 20)
    for y in range(toit + 5, toit + 12):
        v.pose(20, y, 13, "chain")
    v.conteneur(19, toit + 1, 9, "t4_caisse_radio", "south"); v.conteneur(9, toit + 1, 13, "t4_cantine", "east")
    lierre(v, "tout", 0.16, y0=1, y1=60, epais=0.35, laisser_vitres=0.25, descend=True)
    breches(v, o)


def bureaux(v, y):
    """Open space : trois îlots de bureaux au sud, bureaux fermés à l'ouest, coin café à l'est."""
    leg = {"b": "bureau_travail>n", "B": "bureau_travail>s", "c": "chaise_bureau>s", "C": "chaise_bureau>n", "r": "bureau_renverse", "t": "chaise_bureau_renversee", "k": "l:t1_classeur_metal", "a": "classeur_metal",
           "x": "papiers_au_sol", "p": "plante_morte", "f": "fontaine_eau", "F": "photocopieur", "u": "poubelle_bureau", "s": "l:t2_sacoche", "S": "l:t1_distributeur_snacks", "v": "l:t2_cartons", "T": "table_basse", "m": "l:t1_micro_ondes",
           "e": "cuisine_evier", "g": "tableau_blanc@1"}
    plan(v, 6, 6, y, """
  gg.........a.k.a.x
 .......................
 ......................
 ......................
 ......................
""", leg)
    plan(v, 6, 18, y, """
......................
.cc.cc....c.cc.....em.
.bbubb....bbbb......f.
.BB.BB....BBrr........
.CC.CC....CC.t......TT
......x...............
.cc..c....cc.cc..#####
.bb.bb....bb.bb..d...k
.BB.BB....BB.BB..#bb.v
 C. CC.s...C.CC.p#.cpa
""", leg)


def reunions(v, y):
    leg = {"t": "table_cuisine", "c": "chaise_bureau", "e": "tableau_blanc@1", "E": "ecran_mural_casse@1", "s": "baie_serveurs_eteinte", "S": "baie_serveurs", "O": "baie_serveurs_ouverte", "l": "l:t3_valise_scientifique", "k": "cables_au_sol",
           "p": "plante_morte", "b": "bureau_travail", "a": "l:t1_classeur_metal", "x": "papiers_au_sol", "r": "chaise_bureau_renversee", "v": "l:t2_cartons", "n": "neon_decroche@2", "B": "baie_serveurs_tombee"}
    plan(v, 6, 18, y, """
......................
......................
##i_ii##......##i_ii##
#......#......#......#
#.cccc.#......#.crcc.#
#.ttttE#......#e.tttt#
#.ttttE#......#e.tttt#
#.cc.c.#..p...#..c.cc#
#...x..#......#......#
 .a..v.#......#..a.p.
""", leg)
    plan(v, 6, 6, y, """
 .SsO.sS.sSOs..k#.a...
 ...k.....k.....#.bb..
 .sSs.OSs...l.B.#.c...
 .....n.......B.d...x.
#####...........#....
""", leg, cloison="d:mur_serveurs")


def direction(v, y):
    leg = {"t": "table_cuisine", "c": "chaise_bureau", "b": "bureau_travail", "f": "fauteuil_use", "k": "canape_use", "B": "bibliotheque", "C": "l:t2_buffet", "V": "l:t4_cantine_officier", "g": "l:t6_coffre_mural@1", "p": "plante_morte",
           "x": "papiers_au_sol", "a": "l:t1_classeur_metal", "l": "l:t3_valise_scientifique", "h": "cadre_mural@1"}
    for x in range(6, 28):                                           # parquet partout, sauf dans le noyau
        for z in range(6, 21):
            if not (11 <= x <= 21 and 11 <= z <= 17):
                v.pose(x, y, z, "d:parquet_sombre")
    plan(v, 6, 6, y, """
 .BBCC..#..cccccc..BB.
 ...f...#..tttttt.....
 .bb.x..#..tttttt..l..
 .c...h.#..cc.ccc.....
 .p..kk.d.............
""", leg, sol=None, cloison="d:lambris_blanc")
    # la terrasse : bacs plantés devenus un petit bois
    v.boite(6, y, 22, 27, y, 27, "smooth_stone")
    prairie(v, 7, 22, 26, 27, y, 0.75, arbustes=0.03)
    for x, z, h in ((9, 25, 7), (16, 26, 5), (24, 24, 8)):
        petit_arbre(v, x, y + 1, z, h)
    facade(v, (5, 5, 28, 28), "s", y + 1, y + 1, lambda u, n, q: "cyan_terracotta" if 1 < u < n - 2 else None)
    v.vide(15, y + 1, 21, 17, y + 2, 21)
    v.conteneur(12, y + 1, 26, "t3_glaciere_gibier", "north"); v.meuble(20, y + 1, 26, "transat", "south")
