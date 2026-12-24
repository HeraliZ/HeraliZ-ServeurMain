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
    v.conteneur(19, toit + 1, 9, "t4_caisse_radio", "south"); v.conteneur(9, toit + 1, 13, "t4_cantine", "east")
    toit_technique(v, (X0 + 2, Z0 + 1, X1 - 2, 10), toit, BETON, None, objets=("grand_groupe_ventilation", "groupe_ventilation", "antenne_parabolique"), friche=0.5)
    facades(v, (X0, Z0, X1, Z1 - 7), toit + 1, toit + 1, lambda u, n, y, c: "cyan_terracotta" if 1 < u < n - 2 else None)
    v.vide(12, toit + 1, 18, 21, toit + 3, 20)
    for y in range(toit + 5, toit + 12):
        v.pose(20, y, 13, "chain")
    lierre(v, "tout", 0.16, y0=1, y1=60, epais=0.35, laisser_vitres=0.25, descend=True)
    for z in range(16, 26):                                          # haut de la vitrine est : les carreaux tiennent
        for y in (4, 5):
            if v.lire(26, y, z) == 1:
                v.pose(26, y, z, "glass")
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
    v.conteneur(12, y + 1, 26, "t3_glaciere_gibier", "north"); v.meuble(20, y + 1, 26, "transat", "south")
    prairie(v, 7, 22, 26, 27, y, 0.75, arbustes=0.03)
    for x, z, h in ((9, 25, 7), (16, 26, 5), (24, 24, 8)):
        petit_arbre(v, x, y + 1, z, h)
    facade(v, (5, 5, 28, 28), "s", y + 1, y + 1, lambda u, n, q: "cyan_terracotta" if 1 < u < n - 2 else None)
    v.vide(15, y + 1, 21, 17, y + 2, 21)


# ------------------------------------------------------------------------------------------------ centre administratif
BR = "d:beton_banche"
HALL_ADM = """
.........................
.SS.SS............SS.SS..
.........................
.SS.SS............SS.SS..
.........................
.......p........p........
.........................
.........................
"""


@batiment("vertigny_administration", "public", (52, 58, 44), niveau=4, zones=ZONE, cave=3, unique=True,
          note="centre administratif en béton brut, dix niveaux qui s'élargissent vers le haut, jardinières débordantes : guichets, salle du conseil, cadastre, salle de crise")
def vertigny_administration(v, alea, o):
    BX0, BZ0, BX1, BZ1 = (11, 10, 40, 33)                            # au sol : 30 x 24, puis un bloc de plus de chaque côté tous les deux étages
    ys, toit = [0, 7, 12, 17] + [21 + 4 * i for i in range(6)], 45
    N = rangs(ys, toit)
    ext = lambda i: min(4, max(0, i // 2))  # noqa: E731
    RI = lambda i: (BX0 - ext(i), BZ0 - ext(i), BX1 + ext(i), BZ1 + ext(i))  # noqa: E731
    boite(v, RI(0), -3, 0, "smooth_stone")
    for i, y in enumerate(ys):
        R, H = RI(i), (ys + [toit])[i + 1] - y
        if i:
            boite(v, R, y, y, BR)
            boite(v, dedans(R, 2), y, y, "light_gray_concrete" if i > 3 else ("d:moquette_grise", "d:linoleum_gris", "d:moquette_grise")[i - 1])
        boite(v, dedans(R, 1), y + 1, y + H - 1, "air")

        def regle(u, n, yy, c, i=i, y=y, H=H):
            k = yy - y
            if i == 0:
                return None
            if k == 0:
                return {0: BR, 1: BR}
            if u % 4 == 1 or u in (0, n - 1):
                return {0: BR, -1: BR if 1 < u < n - 2 else None}
            if k == 1:
                return {0: BR if i % 2 else "rooted_dirt", 1: BR if not i % 2 else None}
            return {-1: "brown_stained_glass"} if k < H - 1 or H < 5 else BR
        facades(v, R, y, y + H - 1, regle)
    RT = RI(len(ys) - 1)
    boite(v, RT, toit, toit, BR)
    # rez-de-chaussée : piles massives, hall vitré en retrait
    for x in (BX0, BX0 + 9, BX1 - 10, BX1 - 1):
        for z in (BZ0, BZ1 - 1):
            v.boite(x, 1, z, x + 1, 6, z + 1, BR)
    for z in (BZ0 + 11,):
        for x in (BX0, BX1 - 1):
            v.boite(x, 1, z, x + 1, 6, z + 1, BR)
    I0 = (BX0 + 3, BZ0 + 3, BX1 - 3, BZ1 - 3)
    v.murs(I0[0], 1, I0[1], I0[2], 6, I0[3], "brown_stained_glass")
    for x in range(I0[0], I0[2] + 1, 6):
        for z in (I0[1], I0[3]):
            v.boite(x, 1, z, x, 6, z, BR)
    v.boite(I0[0], 0, I0[1], I0[2], 0, I0[3], "polished_diorite")
    noy = (20, 15, 31, 22)
    boite(v, noy, 1, toit + 3, "light_gray_concrete")
    cage(v, 21, 16, ys + [toit], "north", 1, "light_gray_concrete", porte="acacia_door")
    gaine(v, 26, 20, ys, "south", "light_gray_concrete", cabine=17, ouvertes=0.6)
    gaine(v, 29, 20, ys, "south", "light_gray_concrete", ouvertes=0.4)
    v.boite(25, 1, 16, 30, toit + 3, 18, "light_gray_concrete")
    plafonds(v, dedans(RI(1), 2), ys, toit, (0, 1, 2), "d:plafond_dalles", noy)
    # hall : guichets au nord, attente au sud
    leg = {"S": "siege_gare", "p": "plante_morte", "C": "comptoir_accueil", "c": "chaise_bureau", "k": "l:t1_classeur_metal", "D": "l:t1_distributeur_snacks", "b": "bureau_travail", "B": "bureau_metal", "a": "classeur_metal", "A": "classeur_ouvert", "x": "papiers_au_sol", "E": "etagere_archives",
           "e": "etagere_archives_vide", "g": "etagere_archives_penchee", "T": "etagere_archives_tombee", "t": "table_cuisine", "m": "tableau_blanc@1", "v": "l:t3_valise_scientifique", "s": "l:t2_sacoche", "V": "l:t2_cartons", "r": "bureau_renverse", "f": "fontaine_eau", "F": "photocopieur",
           "P": "l:t4_porte_cartes", "R": "l:t4_poste_radio", "Q": "table_tactique", "w": "carte_murale_tactique@1", "K": "l:t4_cantine_officier", "G": "l:t3_armoire_fusils", "o": "siege_gare", "l": "ecran_mural@1", "z": "l:t5_poste_commandement"}
    plan(v, 15, 14, 0, """
.CCC.
..c..
.....
.k...
D....
""", leg, h=5)
    plan(v, 15, 23, 0, """
......................
.SS.SS..........SS.SS.
......................
.SS.SS....x.....SS.SS.
......................
.p.................p..
""", leg, h=5)
    plan(v, 32, 14, 0, """
.CC..
.c...
...c.
.CCC.
..s..
""", leg, h=5)
    v.vide(24, 1, I0[3], 27, 3, I0[3]); v.entree(25, BZ1 + 1); v.vide(I0[0], 1, 19, I0[0], 3, 20); v.entree(BX0 - 1, 19, "west", principale=False); v.vide(I0[2], 1, 24, I0[2], 3, 24); v.entree(BX1 + 1, 24, "east", principale=False)
    # premier : la salle du conseil en hémicycle ; bureaux au nord
    y = ys[1]
    for n, r in enumerate((4.5, 6.5, 8.5)):
        for k in range(40):
            t = math.pi * k / 39
            x, z = int(round(25.5 + r * 1.25 * math.cos(t))), int(round(30 - r * 0.75 * math.sin(t)))
            if v.libre(x, y + 1, z) and z > 22 and x not in (25, 26):
                v.meuble(x, y + 1, z, "comptoir_accueil", "south") if n % 2 == 0 and alea.random() < 0.85 and False else None
                if alea.random() < 0.7:
                    v.pose(x, y + 1, z, avec("d:siege_gare", facing="south")) if "facing" in B.DEFS["heraliz_decors:siege_gare"]["p"] else None
    v.boite(21, y + 1, 31, 30, y + 1, 31, "d:parquet_sombre"); v.meuble(24, y + 2, 31, "table_cuisine", "north"); v.meuble(26, y + 2, 31, "table_cuisine", "north")
    plan(v, 13, 12, y, """
.aa.A.
......
.bb.b.
.c..c.
......
..x.k.
""", leg)
    plan(v, 33, 12, y, """
.a.Aa.
......
.bb...
.c..F.
......
.s....
""", leg)
    # deuxième : cadastre ; troisième : service des permis
    y = ys[2]
    plan(v, 12, 23, y, """
............................
.EE.EE.EE.......EE.gg.EE....
............................
.EE.ee.EE...bb..EE.EE.ee.V..
............c...............
.gg.EE.EE.......EE.EE.EE....
.........................k..
""", leg)
    plan(v, 12, 11, y, """
.EE.EE..
........
.EE.gg..
........
.v......
........
""", leg)
    y = ys[3]
    plan(v, 12, 23, y, """
............................
.bb.bb.bb..#...#..bb..bb.a..
.c..c...c..#.t.#..c...c..A..
...........d.t.d............
.bb.bb.rr..#.m.#..bb..bb....
.c...c.....#...#...c..c..k..
...........#####............
""", leg)
    # tout en haut : la salle de crise du préfet
    y = ys[-1]
    plan(v, 12, 24, y, """
......#...............#.....
.G.G..#..w......l.....#.bb..
......#...............#..c..
.K....d..QQ...tttt....d.....
......#..QQ...tttt..R.#...P.
.zz...#..cc...cccc....#.....
......#...............#..x..
""".replace("QQ", "Q."), leg)
    for i in range(4, len(ys) - 1):
        y, R = ys[i], RI(i)
        colonnes(v, [(16, 14), (35, 14), (16, 29), (35, 29)], y + 1, y + 3, BR)
        cloisons(v, (R[0] + 3, 24, R[2] - 3, R[3] - 3), y, 3, 2)
        semer(v, (R[0] + 3, R[1] + 3, R[2] - 3, R[3] - 3), y, ["bureau_renverse", "classeur_tombe", "chaise_bureau_renversee", "papiers_au_sol"], au_mur=False)
        semer(v, (R[0] + 3, R[1] + 3, R[2] - 3, R[3] - 3), y, [("l:t2_cartons", "l:t3_caisse_securite_civile", "l:t1_classeur_metal", "l:t2_bac_rangement", "l:t3_sac_secours")[(i - 4) % 5], "l:t1_cartons_ecrases"])
    # jardinières : un étage sur deux, la terre déborde
    for i in range(2, len(ys), 2):
        R = RI(i)
        for c in "nsoe":
            f, n, pos = cote(R, c)
            for u in range(1, n - 1):
                x, z = pos(u)
                if v.nom_de(x, ys[i] + 1, z).endswith("rooted_dirt"):
                    if alea.random() < 0.55:
                        v.pose(x, ys[i] + 2, z, ("azalea", "fern", "flowering_azalea", "azalea", "grass")[int(alea.integers(5))])
                    a, b = x + VEC[f][0] * 2, z + VEC[f][1] * 2
                    if alea.random() < 0.6:
                        for k in range(int(alea.integers(1, 5))):
                            q = (x + VEC[f][0], ys[i] - k, z + VEC[f][1])
                            q = (a, ys[i] + 1 - k, b)
                            if v.dedans(*q) and v.lire(*q) < 2 and genre(v.lire(q[0] - VEC[f][0], q[1], q[2] - VEC[f][1])) == "plein":
                                v.pose(*q, "vine[%s=true]" % OPP[f])
    # toit : terrasse, édicule, mâts
    v.murs(RT[0], toit + 1, RT[1], RT[2], toit + 1, RT[3], BR)
    v.boite(20, toit + 4, 15, 31, toit + 4, 22, BR)
    prairie(v, RT[0] + 1, 24, RT[2] - 1, RT[3] - 1, toit, 0.6); prairie(v, RT[0] + 1, RT[1] + 1, 18, 23, toit, 0.5)
    for x, z, h in ((11, 28, 7), (40, 31, 6)):
        petit_arbre(v, x, toit + 1, z, h, "dark_oak")
    v.conteneur(38, toit + 1, 13, "t4_caisse_radio", "south"); v.conteneur(35, toit + 1, 13, "t3_mirador_coffre", "south")
    for x in (34, 37):
        v.boite(x, toit + 1, 18, x, toit + 9, 18, "chain")
    # dégâts : plafond de la salle du conseil et angle nord-ouest
    plancher_effondre(v, 13, 24, 20, 28, ys[5], "west", vegetal=0.6)
    trou_toit(v, 13, 13, 3.4, vegetal=0.8, dessus=toit)
    vitres_cassees(v, 0, 1, 0, 51, toit - 1, 43, 0.2, 2.6)
    lierre(v, "tout", 0.22, y0=1, y1=toit, epais=0.5, profondeur=12)
    verdure(v, 6, 0, 5, 45, toit - 1, 38, 0.2, portee=3)
    breches(v, o)
