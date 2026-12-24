"""Immeubles modernes : résidence en gradins à terrasses plantées, tour mince à balcons d'angle en quinconce, résidence en L à coursives autour d'une cour."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _ville import *  # noqa: E402,F401,F403

LOGE = {
    "N": "table_chevet", "L": "lit_double", "E": "lit_simple", "M": "l:t1_matelas", "b": "baignoire", "y": "douche", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1", "m": "machine_a_laver", "A": "armoire_chambre",
    "a": "armoire_renversee", "f": "refrigerateur", "u": "cuisine_meuble_bas + cuisine_meuble_haut@1", "e": "cuisine_evier + cuisine_meuble_haut@1", "q": "cuisine_plaques + cuisine_hotte@1", "7": "cuisine_meuble_casse",
    "V": "meuble_tele", "C": "canape_use>n", "c": "canape_use>e", "3": "canape_use>o", "T": "table_basse", "F": "fauteuil_use", "r": "bibliotheque", "w": "bibliotheque_renversee", "p": "plante_morte", "g": "plante_pot",
    "R": "=d:radiateur_mural", "W": "table_cuisine", "H": "chaise_bois", "I": "chaise_bois_renversee", "j": "bureau_chambre", "J": "chaise_bureau", "K": "l:t1_range_chaussures", "v": "papiers_au_sol", "Q": "lampadaire_salon",
    "S": "l:t2_sac_randonnee", "Z": "cartons_eventres", "z": "cartons_archives", "k": "l:t1_coffre_jouets", "1": "l:t2_commode", "2": "l:t2_valises_anciennes", "4": "l:t1_lave_linge", "5": "l:t2_armoire", "6": "l:t2_frigo",
    "8": "l:t1_sacs_poubelle", "9": "l:nourriture1_loot_nourriture_10", "0": "l:t2_malle",
}
AFFAIRES = {
    "j": "bureau_travail", "c": "chaise_bureau", "z": "chaise_bureau_renversee", "K": "classeur_metal", "k": "classeur_ouvert", "a": "etagere_archives", "A": "etagere_archives_penchee", "u": "etagere_archives_tombee", "N": "table_cuisine",
    "C": "canape_use>n", "T": "table_basse", "W": "=air + tableau_blanc@1", "X": "l:t1_distributeur_snacks", "p": "plante_pot", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1", "m": "l:t1_chariot_menage",
    "e": "cuisine_evier", "q": "refrigerateur", "U": "cuisine_meuble_bas", "Y": "photocopieur", "v": "papiers_au_sol",
}
SPORT = {
    "T": "tapis_course", "M": "banc_musculation", "b": "sac_frappe", "V": "casiers_ecole", "v": "l:t1_casiers_ecole_ouverts", "q": "=d:siege_gare", "J": "l:t2_sac_sport", "u": "cuisine_meuble_bas + cuisine_meuble_haut@1",
    "Q": "cuisine_plaques + cuisine_hotte@1", "e": "cuisine_evier", "f": "l:t2_frigo", "S": "l:t2_congelateur_coffre", "r": "=d:rayonnage_boutique", "R": "l:t2_caisse_bouteilles", "g": "comptoir_accueil", "I": "tabouret_bar",
    "H": "=d:chaise_bistrot", "t": "=d:table_bistrot", "L": "boite_lettres_pied", "p": "plante_pot", "y": "velo_abandonne", "w": "l:t1_sacs_poubelle", "n": "l:t1_poussette", "k": "papiers_au_sol", "j": "=d:jonchee[taille=grand]",
    "C": "canape_use>n", "B_": "",
}
del SPORT["B_"]

GRA = ["""
##hh####oo##oo##oo##oo##oo##
#....+T.T.T.T.T..M..M..M.VV#
#....+T.T.T.T.T..M..M..M...#
#....+....................v#
#....+.*.......*.......*..vo
#....+b.b..qq......J......Vo
#....+.....................#
#....+++__+++++++++++++++++#
#...........+uuQeu.f+rrR.r.#
#..*.....*..+.......+......#
#...........+.SS.*..d.gggg.#
#...........+++++++++.IIII.#
#L..........+..tH....Ht....#
#L..........+..H......H...oo
#..........._.*.......*....#
#.....k....._..............#
#+++d+......+.Ht....tH..Ht.#
#yy..+......+.H......H..H.oo
#....+.qq.q.+.....j........#
#.*..+..CC..+.Ht.Ht..Ht....#
#w.n.+p....p+.H..H...H...p.#
##hh###ODDO###OOOO#OOOO#OO##
""", """
##hh####oo##oo##oo##oo####
#ssss+bb.+NLLN+uefq7.....#
#ssss+..l+.LL.+.....HWWH.o
#ssss+t..+....+.....HWWH.o
#ssss++d++AA..+.*......*.#
#....+....+++d+..........#
#....d.*.................#
#....+K..r..VV...*......rP
#++d++r......TT.....F....B
#....+p......CC........p.#
#....++++++++++++++++++++#
#.....fu+bb.+NLL.+E..AA..#
#K.....q+..l+.LL.+E.....No
#......e+t..+..AA+jj.....#
#......u++d+++d+++++d++++#
#.......*........*.......#
#HWWH....VV.....F..r.....P
#HWWH....TT.....Q..r...v.B
#p.......CC.R....p.......#
##PBBP##oooo##PBBP##oo####
""", """
##hh####oo##oo##oo######
#ssss+aa.AA.+jj.jj.jj.K#
#ssss+......+.c..c..z..#
#ssss+uu..k.+..........o
#ssss+uu.*..+..*....*..#
#ssss+......d..........#
#....d......+jj.jj.jj.K#
#....+......+.c..c..c..o
#+++++++__+++++++i__i++#
#.........*.......*....#
#++d+++d+++............P
#....+t.l.+..CC..NNNN..P
#Ueq.+...m+..TT..NNNN..#
#++++++++++....c.cc.cc.#
#......................B
#jj.jj.jj.*..jj.jj..X..P
#.c..c..z.....c..c....p#
##PBBP##PPPP##PBBP##PP##
""", """
##hh####oo##oo##oo####
#ssss+bb.+NLL.+E.E.AA#
#ssss+..l+.LL.+E.E...o
#ssss+m..+...*+..*...#
#ssss+t..+AA..+....jj#
#ssss++d+++++d++d++++#
#....d......*........#
#....+...............#
#+++++++__+++++__++++#
#fuqeu7....*....*.rr.#
#....................P
#.HWWH.......r.......B
#.HWWH....VV.r...jj..#
#.........TT.....J...P
#p.R......CC..R....p.#
##oo##PBBP##PP##PBBP##
""", """
##hh####oo##oo######
#ssss+M..M.S+Z.Z..z#
#ssss+......+......o
#ssss+M.....+..*..5#
#ssss+...*..+Z....Z#
#ssss+++d+++++d++++#
#....d.............#
#....+......*......#
#+++++++__+++++++++#
#bb.+.......fuq7...#
#l..d..............P
#t..+..HWWH....9...B
#++++....8...CC..p.#
######PBBP##PP##PP##
""", """
##hh####oo##oo####
#ssss+uuqef.+bb.t#
#ssss+......+...l#
#ssss+HWWH..+.*..o
#ssss+HWWH..d....#
#ssss+.....*+++++#
#....d...........#
#....+..VV.r.r...#
#+++++..TT....jj.P
#g.g....CC..*.J..B
#.g..g..........QP
##PP##PBBP##PBBP##
""", """
##hh####oo##oo##
#ssss+zz.0..S.M#
#ssss+.........#
#ssss+..WW....Mo
#ssss+..WW.*...#
#ssss+...I....S#
#....d.........P
#....+9.....*..B
#....+p........#
##oo##PBBP##PP##
"""]


def _tables(b, y, alea, cases, objets):
    """Meubles de terrasse, posés là où c'est libre (coordonnées du volume)."""
    v = b.v
    for X, Z in cases:
        if not objets:
            return
        n, f = objets[-1]
        t = (B.PREVUS.get("heraliz_decors:" + n) or {}).get("taille") or [1, 1, 1]
        if all(v.dedans(X + d[0], y + d[1], Z + d[2]) and v.libre(X + d[0], y + d[1], Z + d[2]) for d in (cellule((i, j, -k), f) for i in range(t[0]) for j in range(t[1]) for k in range(t[2]))):
            v.meuble(X, y, Z, n, f)
            objets.pop()


def bac_plante(b, N, y, alea, faces, dense=0.7, tombe=0.45, garde=True, bande=None):
    """Bandeau de béton en saillie au niveau y tout autour de l'étage N : verdure irrégulière au-dessus (garde-corps là où elle manque), lianes qui retombent."""
    v, P = b.v, b.P
    f1, f2, f3 = alea.random(3) * 6.28
    for X, Z, n in b.anneau(N):
        if not v.dedans(X, y, Z) or v.lire(X, y, Z) > 1:
            continue
        v.pose(X, y, Z, bande or P["cadre"])
        if n not in faces or not v.libre(X, y + 1, Z):
            continue
        u = X if n in ("south", "north") else Z
        s = np.sin(u * 0.55 + f1) + 0.6 * np.sin(u * 1.3 + f2) + 0.4 * np.sin(y * 1.1 + f3)
        dx, dz = VEC[n]
        if s > 1.7 - 2.6 * dense:
            v.pose(X, y + 1, Z, ("oak_leaves[persistent=true]", "azalea_leaves[persistent=true]", "azalea_leaves[persistent=true]")[int(alea.integers(3))])
            if s > 1.25 and alea.random() < 0.5 and v.libre(X, y + 2, Z):
                v.pose(X, y + 2, Z, "azalea_leaves[persistent=true]")
            if alea.random() < tombe and v.dedans(X + dx, y, Z + dz):
                for k in range(0, 1 + int(alea.integers(1, 5))):
                    if v.dedans(X + dx, y - k, Z + dz) and y - k > 0 and v.libre(X + dx, y - k, Z + dz):
                        v.pose(X + dx, y - k, Z + dz, "vine[%s=true]" % OPP[n])
        elif garde:
            v.pose(X, y + 1, Z, "d:garde_corps[%s=true]" % n)


@batiment("ville_gradins", "immeuble", (34, 38, 28), niveau=2, zones=("vertigny", "tcherno"), cave=3,
          note="résidence en gradins de sept niveaux (planchers à 0, 5, 9, 13, 17, 21, 25, toit à 29) : chaque étage recule au sud et à l'est, terrasses plantées ; salle de sport et restaurant en bas ; quatre façades finies")
def gradins(v, alea, o):
    b = Ville(v, "gris_blanc", 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    bois = o.get("bardage") or ("spruce_planks", "d:bois_cedre", "d:brique_claire")[int(alea.integers(3))]
    P.update(mur="d:enduit_blanc", use="d:enduit_blanc_use", cadre="smooth_stone", angle="d:enduit_blanc", bas="d:beton_banche", porte="birch_door", porte_int="bamboo_door", vitre="gray_stained_glass_pane", dalle="smooth_stone_slab",
             dedans="d:enduit_blanc", cloison="d:enduit_blanc")
    N = [b.etage(GRA[0], 0, 4, SPORT, sol="smooth_stone", bas=1, bande=P["bas"], fenetre=(1, 3))]
    b.sol(6, 1, 26, 6, 0, "d:moquette_grise")
    b.sol(13, 8, 26, 20, 0, "d:parquet_clair")
    b.sol(13, 8, 19, 10, 0, "d:carrelage_blanc")
    legs = [None, LOGE, AFFAIRES, LOGE, LOGE, LOGE, LOGE]
    for i in range(1, 7):
        y = 5 + 4 * (i - 1)
        M = N[-1]
        for z in range(M["D"]):                                      # dalle du dessus : terrasse et plafond
            for x in range(M["W"]):
                v.pose(ox + x, y, oz + z, "smooth_stone")
        for X, Z, n, c in b.coque(M):
            v.pose(X, y, Z, "smooth_stone")
        q = b.etage(GRA[i], y, 3, butin(legs[i], alea, 0.4), sol="d:parquet_clair" if i != 2 else "d:moquette_grise", mur=bois, allege=bois, bande="smooth_stone", dedans=(PAPIERS[int(alea.integers(5))] if i != 2 else "d:enduit_blanc"), casse=0.12,
                    planches=0.0)
        N.append(q)
        bac_plante(b, M, y, alea, ("south", "east") if i else (), dense=0.5 + 0.35 * float(alea.random()))
        # carrelages
        if i in (1, 3):
            b.sol(6, 1, 8, 3, y, "d:carrelage_blanc")
        if i == 1:
            b.sol(9, 11, 11, 13, y, "d:carrelage_blanc")
        if i == 4:
            b.sol(1, 9, 3, 11, y, "d:carrelage_blanc")
        if i == 5:
            b.sol(13, 1, 16, 4, y, "d:carrelage_blanc")
        # meubles de terrasse
        z1 = oz + q["D"] + 1
        x1 = ox + q["W"] + 1
        obj = [("transat", "south"), ("table_bistrot", "south"), ("chaise_bistrot", "west"), ("parasol", "south"), ("barbecue", "south"), ("transat", "south"), ("jardiniere", "south"), ("banc_parc", "north")]
        obj = [obj[int(k)] for k in alea.permutation(len(obj))[:4]]
        _tables(b, y + 1, alea, [(ox + int(k), z1) for k in alea.permutation(range(2, q["W"] - 2))[:14]] + [(x1, oz + int(k)) for k in alea.permutation(range(2, q["D"] - 2))[:8]], obj)
    # façades nord et ouest : bandeaux à chaque plancher, bacs clairsemés
    for i in range(1, 7):
        bac_plante(b, N[i - 1], 5 + 4 * (i - 1), alea, ("north", "west"), dense=0.12, garde=False)
    niv = [0, 5, 9, 13, 17, 21, 25]
    for i in range(6):
        H = niv[i + 1] - niv[i]
        b.escalier(1, 7, niv[i], H, "north", 2, "d:beton_banche_escalier", "smooth_stone", premier=i == 0, fond=0 if H == 5 else (1 if i < 5 else 0))
    b.garde({"y": 25, (3, 6): "n", (4, 6): "n", (2, 5): "e"}) if v.libre(ox + 3, 26, oz + 6) else None
    # toit du dernier étage : bac central planté, ventilations
    yt = 29
    b.terrasse(N[-1], yt, "smooth_stone", 1, P["dalle"], P["mur"], corniche=False)
    bac_plante(b, N[-1], yt, alea, (), garde=False)
    v.boite(ox + 7, yt + 1, oz + 2, ox + 13, yt + 1, oz + 7, "moss_block")
    for _ in range(26):
        X, Z = ox + 7 + int(alea.integers(7)), oz + 2 + int(alea.integers(6))
        if v.libre(X, yt + 2, Z):
            v.pose(X, yt + 2, Z, ("azalea_leaves[persistent=true]", "fern", "grass", "oak_leaves[persistent=true]")[int(alea.integers(4))])
    b.ventilation(2, 2, yt + 1)
    v.pose(ox + 2, yt + 1, oz + 7, "d:antenne_parabolique[facing=south]")
    # auvent du hall et parvis
    zf = oz + 22
    v.boite(ox + 6, 0, zf + 1, ox + 11, 0, zf + 2, "smooth_stone")
    b.fondations(N[0])
    b.user(2, 28, 0.03)
    v.entree(ox + 8, zf + 2, "south", 1)
    b.finir(total=42, niveau=2)


# tour mince : un logement par étage, noyau au nord, séjour traversant au sud, grands balcons d'angle une fois à l'ouest, une fois à l'est
TM0 = """
##oo##hh##oo##
#vv.+....+w.E#
#...+....+...#
#v.*+....+*.E#
o...+....+...o
#V..+....+kk.#
#...+....+...#
#+d++....++d+#
#............#
#.*........*.#
O.L..q..q....O
O.L..........O
#p.......CC.p#
##OO##DD##OO##
"""
TM = ["""
##oo##hh##oo##
#bb.+ssss+E.A#
#..l+ssss+E.A#
#t..+ssss+.*.#
#*.m+ssss+...#
o...+....+jj.o
#...+....+J..#
#+d++....++d+#
#...++d+++..f#
#...VV.....*q#
or..TT..HWWHeo
Pr..CC..HWWHuP
#p..........7#
##XXXX##YYYY##
""", """
##oo##hh##oo##
#LL.+ssss+t.l#
#LL.+ssss+...#
#N.*+ssss+*..#
#...+ssss+bb.#
o1..+....+..mo
#..A+....+...#
#+dA+....++d+#
#...++d+++..f#
#.*........*u#
oWWH..r.VV..eo
PWWH..r.TT..qP
#..I....CC..7#
##YYYY##XXXX##
""", """
##oo##hh##oo##
#M.M+ssss+bb.#
#...+ssss+..l#
#M.*+ssss+*.t#
#..S+ssss+...#
o...+....+.4.o
#8..+....+...#
#+d++....++d+#
#...++d+++..f#
#Z.........*7#
o...TT..M..Mqo
P9..CC......eP
#Z.........v8#
##XXXX##YYYY##
""", """
##oo##hh##oo##
#jj.+ssss+bb.#
#.J.+ssss+..l#
#r.*+ssss+*.t#
#r..+ssss+...#
or.2+....+m..o
#r..+....+...#
#+d++....++d+#
#k..++d+++..f#
#..*........u#
oLL...HWWH..eo
PLL.N.HWWH..qP
#...........7#
##YYYY##XXXX##
"""]


@batiment("ville_tour_mince", "immeuble", (20, 60, 20), niveau=2, zones=("vertigny", "tcherno"), cave=3,
          note="tour mince de douze niveaux (planchers à 0, 5, 9 … 45, toit à 49) : un logement par étage, grands balcons d'angle en quinconce, toit accessible avec réservoir ; quatre façades finies")
def tour_mince(v, alea, o):
    b = Ville(v, "gris_blanc", 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    c = int(alea.integers(3))
    mur, pan = (("d:enduit_blanc", "gray_terracotta"), ("d:enduit_gris", "spruce_planks"), ("d:brique_claire", "polished_deepslate"))[c]
    P.update(mur=mur, use="d:enduit_blanc_use" if c == 0 else mur, cadre="smooth_stone", angle="smooth_stone", bas="d:beton_banche", porte="birch_door", porte_int="d:porte_motel", vitre="gray_stained_glass_pane", dalle="smooth_stone_slab")
    ne = 12
    N = [b.etage(TM0, 0, 4, dict(SPORT, V="casiers_ecole", E="l:t1_etagere_garage", v="velo_abandonne", k="cartons_archives", C="canape_use>n"), sol="smooth_stone", bas=1, bande=P["bas"], fenetre=(1, 3))]
    ordre = [int(q) for q in np.concatenate([alea.permutation(4) for _ in range(3)])][:ne - 1]
    niv = [0] + [5 + 4 * i for i in range(ne)]
    for i in range(1, ne):
        t = TM[ordre[i - 1]]
        ouest = i % 2 == 1                                           # côté du balcon : X = fenêtres, Y = baies du balcon (retournés au besoin)
        l = t.strip("\n").split("\n")
        l[-1] = "##PBBP##oooo##" if ouest else "##oooo##PBBP##"
        for k in (10, 11):                                           # baies latérales du côté du balcon, fenêtres simples de l'autre
            g, d = ("P", "o") if ouest else ("o", "P")
            l[k] = g + l[k][1:-1] + d
        l[12] = "#" + ("...." + l[12][5:-1] if ouest else l[12][1:9] + "....") + "#"
        if i > 1:
            l[5] = l[5][:5] + "ssss" + l[5][9:]
        q = b.etage("\n".join(l), niv[i], 3, butin(LOGE, alea, 0.35), sol=PARQUETS[int(alea.integers(4))], bande=P["cadre"], allege=pan, dedans=PAPIERS[int(alea.integers(5))], cloison=PAPIERS[int(alea.integers(5))], casse=0.12, planches=0.03)
        N.append(q)
        b.sol(5, 1, 8, 7, niv[i], "smooth_stone")
        for x0, x1 in ((1, 3), (10, 12)):
            if any(q["car"](x, z) in "btl" for x in range(x0, x1 + 1) for z in (1, 2)):
                b.sol(x0, 1, x1, 6, niv[i], "d:carrelage_blanc")
        # balcon d'angle : deux de profondeur, au sud et sur le côté, voile de béton au bout, un bac planté sur deux
        y = niv[i]
        cel = set()
        for x in range(-3, 6):
            for z in (15, 16):
                cel.add((x, z))
        for z in range(9, 17):
            for x in (-3, -2):
                cel.add((x, z))
        if not ouest:
            cel = {(13 - x, z) for x, z in cel}
        for x, z in cel:
            X, Z = ox + x, oz + z
            v.pose(X, y, Z, P["cadre"])
            f = {n: "true" for n, (dx, dz) in VEC.items() if (x + dx, z + dz) not in cel and N[i]["car"](x + dx, z + dz) == " " and (x + dx, z + dz) not in N[i]["coque"] and (x + dx, z + dz) not in N[i]["coins"]}
            if f:
                if i % 3 == 0 and "south" in f and alea.random() < 0.7:
                    v.pose(X, y + 1, Z, "azalea_leaves[persistent=true]")
                else:
                    v.pose(X, y + 1, Z, avec("d:garde_corps", **f))
        if alea.random() < 0.8:
            X = ox + (1 if ouest else 11)
            n = ("table_bistrot", "barbecue", "jardiniere", "transat")[int(alea.integers(4))]
            if n != "transat":
                v.meuble(X, y + 1, oz + 15, n, "south")
    for i in range(ne):
        H = niv[i + 1] - niv[i]
        b.escalier(5, 7, niv[i], H, "north", 2, "d:beton_banche_escalier", "smooth_stone", premier=i == 0, fond=0 if H == 5 else 1) if i < ne - 1 else None
    # montant vertical coloré, chaînages
    b.chainage(N[0], 2, niv[-1])
    for y in range(6, niv[-1]):
        for x in (6, 7):
            if B.base(v.nom_de(ox + x, y, oz - 1) or "") in (B.base(mur), B.base(P["use"])):
                v.pose(ox + x, y, oz - 1, pan)
        for x in (-1, 14):
            for z in (2, 3):
                if B.base(v.nom_de(ox + x, y, oz + z) or "") == B.base(mur):
                    v.pose(ox + x, y, oz + z, pan)
    # toit accessible : édicule, réservoir, antennes, bacs
    yt = niv[-1]
    b.terrasse(N[-1], yt, "smooth_stone", 1, P["dalle"], P["cadre"], corniche=False)
    v.boite(ox + 4, yt, oz, ox + 9, yt + 4, oz + 8, pan)
    v.vide(ox + 5, yt, oz + 1, ox + 8, yt + 3, oz + 5)
    v.vide(ox + 5, yt + 1, oz + 6, ox + 8, yt + 3, oz + 7)
    v.boite(ox + 5, yt, oz + 6, ox + 8, yt, oz + 7, "smooth_stone")
    v.boite(ox + 3, yt + 5, oz - 1, ox + 10, yt + 5, oz + 9, "smooth_stone_slab[type=bottom]")
    b.escalier(5, 7, niv[-2], 4, "north", 2, "d:beton_banche_escalier", "smooth_stone", premier=False, fond=1)
    b.garde({"y": yt, (7, 6): "n", (8, 6): "n", (6, 5): "e"})
    v.porte(ox + 6, yt + 1, oz + 8, "acacia_door", "south")
    v.meuble(ox + 10, yt + 1, oz + 11, "cuve_inox", "south")
    b.ventilation(1, 2, yt + 1)
    v.pose(ox + 12, yt + 1, oz + 2, "d:antenne_parabolique[facing=south]")
    for k in range(1, 9):
        v.pose(ox + 2, yt + k, oz + 9, "stone_brick_wall" if k < 8 else "lightning_rod[facing=up]")
    v.conteneur(ox + 2, yt + 1, oz + 11, "t3_sac_carabine", "east")
    v.conteneur(ox + 4, yt + 1, oz + 12, "t2_tente_igloo", "north")
    # auvent d'entrée
    v.boite(ox + 4, 4, oz + 15, ox + 9, 4, oz + 16, P["cadre"])
    v.boite(ox + 3, 0, oz + 15, ox + 10, 0, oz + 16, "smooth_stone")
    b.fondations(N[0])
    b.user(2, yt - 1, 0.03)
    v.entree(ox + 6, oz + 16, "south", 1)
    b.finir(total=34, niveau=2)


# résidence en L : logements desservis par des coursives ouvertes sur une cour plantée, escalier extérieur dans l'angle
MODS = {"famille": ["K.+b..+uqe", "..+b.l+f.7", "..d.*t+...", "..+++++__+", "......*...", "+d+++.WWH.", "N...+.c.TV", "LL.A+.c.TV", "LL.A+....."],
        "vieux": ["r.+b..+fuq", "r.+b.l+..e", "..d.*t+...", "..+++++__+", "....*.....", "+d+++FTTF.", "E..1+....r", "E..A+.WWHr", "jj.A+....."],
        "pille": ["Z.+b..+7ue", ".v+b.l+..q", "..d.*t+f..", "..+++++__+", "v.....*...", "+d+++.I..w", "N...+.WW.w", "LL.5+..I..", "LL..+....."],
        "squat": ["8.+b..+u7e", "..+b.l+...", "Z.d.*t+f.9", "..+++++__+", "......*...", "+d+++Z...M", "M...+.CC..", "...S+.TT.0", "M.Z.+....."]}
COUDE = {"famille": ["uqef7+bb.", ".....+t.l", ".....++d+", "..*......", "HWWH.....", "...*..+E.A", "r.....+E.A", "r..VV.d..j", "......+*.j", "..TT..++++", "..CC..+LLA", "......+LLA", "r.....d.*.", "p....Q+N.1"],
         "pille": ["7qe..+bb.", "...f.+t.l", ".....++d+", "..*......", ".WWI..v..", "...*..+M.5", "w.....+...", "w..VV.d.2.", "......+*.Z", "..TT..++++", "..CC..+LL.", ".....v+LL5", "r.....d.*.", "Z....Q+N.z"]}


def _quart(l):
    """Module tourné d'un quart (nord vers l'est) ; les canapés suivent."""
    q = {"C": "c", "c": "X", "3": "C", "X": "3"}
    return ["".join(q.get(l[len(l) - 1 - x][i], l[len(l) - 1 - x][i]) for x in range(len(l))) for i in range(len(l[0]))]


def arbre_cour(v, x, z, alea, haut=5, rayon=2.6):
    """Petit arbre de cour (tronc fin, houppier léger)."""
    for y in range(1, haut + 1):
        v.pose(x, y, z, "oak_log[axis=y]")
    for dx in range(-4, 5):
        for dy in range(-2, 4):
            for dz in range(-4, 5):
                d = (dx * dx + dz * dz + (dy * 1.35) ** 2) ** 0.5
                p = (x + dx, haut + 1 + dy, z + dz)
                if d < rayon + alea.random() * 0.7 - 0.2 and v.dedans(*p) and v.libre(*p) and (dx or dz or dy > 0):
                    v.pose(*p, "oak_leaves[persistent=true]")


@batiment("ville_residence_l", "immeuble", (40, 32, 34), niveau=1, zones=("vertigny", "tcherno", "clairval", "valmont"), cave=3,
          note="résidence en L de cinq niveaux (planchers à 0, 5, 9, 13, 17, toit à 21) : coursives et escalier extérieur côté cour (cour au nord-est, comprise), balcons au sud et à l'ouest ; toit accessible")
def residence_l(v, alea, o):
    b = Ville(v, o.get("palette", ("gris_blanc", "sable_blanc", "brique_blanc")[int(alea.integers(3))]), 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    pan = ("spruce_planks", "d:enduit_terre", "polished_deepslate")[int(alea.integers(3))]
    P.update(porte="birch_door", porte_int="bamboo_door", angle="smooth_stone", cadre="smooth_stone", bas="d:beton_banche", dalle="smooth_stone_slab", corniche="d:beton_banche_escalier")
    leg = dict(LOGE, X="canape_use>s")
    # cour : pelouse, allée, jeux
    for z in range(-2, 16):
        for x in range(12, 36):
            v.pose(ox + x, 0, oz + z, "smooth_stone" if x < 14 or z > 13 or (z in (4, 5) and x < 30) or x in (26, 27) and z > 4 else "grass_block[snowy=false]")
    N, niv = [], [0, 5, 9, 13, 17]
    genres = list(MODS)
    for i, y in enumerate(niv):
        k = [genres[int(q)] for q in alea.permutation(4)[:3]]
        nw, s1, s2 = _quart(MODS[k[0]]), MODS[k[1]], MODS[k[2]]
        co = COUDE["famille" if alea.random() < 0.6 else "pille"]
        ouest = {2: "o", 3: "o", 6: "P", 7: "B", 8: "B", 9: "P", 13: "o", 14: "o", 19: "o", 20: "o", 24: "o", 25: "o"}
        l = ["####hh#####"]
        for z in range(1, 11):
            l.append(ouest.get(z, "#") + nw[z - 1] + ("D" if z == 2 else "h" if z == 5 else "#"))
        l.append("#+++++++++#")
        for z in range(12, 17):
            l.append(ouest.get(z, "#") + co[z - 12] + ("D" if z == 15 else "h" if z == 13 else "#"))
        mur_n = "#D##h##oo#"
        l.append("#+++__+++++#" + mur_n + "#" + mur_n + "#")
        for z in range(18, 27):
            l.append(ouest.get(z, "#") + co[z - 13] + "+" + s1[z - 18] + "+" + s2[z - 18] + ("o" if z in (21, 22) else "#"))
        l.append("##PBBP##oo##" + "#oo##PBBP#" + "#" + "#oo##PBBP#" + "#")
        q = b.etage("\n".join(l), y, 4 if i == 0 else 3, butin(leg, alea, 0.3), bas=1 if i == 0 else 0, sol=PARQUETS[int(alea.integers(4))], bande=P["cadre"] if i else P["bas"], dedans=PAPIERS[int(alea.integers(5))],
                    cloison=PAPIERS[int(alea.integers(5))], planches=0.04, casse=0.1)
        N.append(q)
        for x0, z0, x1, z1 in ((15, 18, 17, 20), (26, 18, 28, 20), (7, 12, 9, 13), (7, 4, 9, 6)):
            b.sol(x0, z0, x1, z1, y, "d:carrelage_blanc")
        for x0, z0, x1, z1 in ((19, 18, 21, 20), (30, 18, 32, 20), (1, 12, 5, 13)):
            b.sol(x0, z0, x1, z1, y, "d:linoleum_gris")
    b.chainage(N[0], 2, 20)
    b.terrasse(N[-1], 21, "smooth_stone", 1, P["dalle"], P["cadre"], corniche=False)
    # coursives (le dernier niveau sert de toit), poteaux minces, garde-corps
    for y in niv[1:] + [21]:
        cel = {(x, z) for x in range(12, 35) for z in (14, 15)} | {(x, z) for x in (12, 13) for z in range(-1, 16)}
        for x, z in cel:
            v.pose(ox + x, y, oz + z, "smooth_stone")
            f = {}
            if z == 14 and x >= 18:
                f["north"] = "true"
            if x == 13 and z <= 13:
                f["east"] = "true"
            if x == 34:
                f["east"] = "true"
            if z == -1:
                f["north"] = "true"
            if y == 21 and not 14 <= x <= 17:
                f = {}
            if f:
                v.pose(ox + x, y + 1, oz + z, avec("d:garde_corps", **f))
    for x, z in [(13, -1), (13, 4), (13, 9)] + [(x, 14) for x in (19, 24, 29, 34)]:
        for y in range(1, 21):
            if y not in niv:
                v.pose(ox + x, y, oz + z, "d:beton_banche_mur")
    # escalier extérieur dans l'angle de la cour
    for i in range(5):
        H = (niv + [21])[i + 1] - niv[i]
        b.escalier(14, 15, niv[i], H, "north", 2, "d:beton_banche_escalier", "smooth_stone", premier=i == 0, fond=0 if H == 5 else 1)
    for y in range(0, 26):
        for x in range(14, 19):
            v.pose(ox + x, y, oz + 8, pan if y else P["bas"])
        for z in range(8, 14):
            v.pose(ox + 18, y, oz + z, pan if y else P["bas"])
            if y > 21:
                v.pose(ox + 13, y, oz + z, pan)
    for y in (3, 7, 11, 15, 19):                                     # jours de l'escalier
        for x in (15, 16):
            for q in (0, 1):
                v.pose(ox + x, y + q, oz + 8, "air")
            v.pose(ox + x, y, oz + 8, "d:garde_corps[north=true]")
    v.boite(ox + 13, 25, oz + 8, ox + 18, 25, oz + 13, "smooth_stone")
    for x in (14, 15):                                               # sortie sur le toit : garde-corps au-dessus de la trémie, parapet ouvert
        v.pose(ox + x + 2, 22, oz + 14, "d:garde_corps[north=true]") if v.libre(ox + x + 2, 22, oz + 14) else None
    for x in (15, 16):
        v.vide(ox + x, 22, oz + 16, ox + x, 24, oz + 16)
    # balcons
    for y in niv[1:]:
        b.balcon(ox + 1, ox + 6, y, oz + 28, "south", 2, "smooth_stone")
        for x in (12, 23):
            b.balcon(ox + x + 4, ox + x + 9, y, oz + 28, "south", 2 if (y // 4) % 2 else 1, "smooth_stone")
        b.balcon(oz + 5, oz + 10, y, ox - 1, "west", 2, "smooth_stone")
    # toit : ventilations, antennes, linge, loot
    for x, z in ((3, 3), (5, 21), (15, 22), (27, 22)):
        b.ventilation(x, z, 22)
    v.pose(ox + 8, 22, oz + 8, "d:antenne_parabolique[facing=south]")
    v.meuble(ox + 20, 22, oz + 20, "corde_linge", "south")
    v.meuble(ox + 22, 22, oz + 24, "transat", "south")
    v.conteneur(ox + 24, 22, oz + 24, "t2_sac_randonnee", "north")
    v.conteneur(ox + 3, 22, oz + 12, "t3_sac_carabine", "south")
    # cour
    arbre_cour(v, ox + 31, oz + 1, alea, 5)
    arbre_cour(v, ox + 22, oz + 10, alea, 4, 2.2)
    for x, z, n, f in ((20, 1, "balancoire", "south"), (17, 1, "toboggan", "south"), (24, 3, "banc_parc", "south"), (29, 9, "banc_parc", "west"), (15, 6, "velo_abandonne", "east"), (30, 12, "corde_linge", "south"), (34, 8, "jardiniere", "west")):
        v.meuble(ox + x, 1, oz + z, n, f)
    for x, z, n, f in ((12, 0, "t1_bac_roulant", "east"), (12, 1, "t1_sacs_poubelle", "east"), (33, 13, "t1_caddie_renverse", "north"), (24, 7, "t1_poussette", "south")):
        if v.libre(ox + x, 1, oz + z):
            v.conteneur(ox + x, 1, oz + z, n, f)
    b.fondations(N[0])
    b.user(2, 20, 0.04)
    v.entree(ox + 28, oz - 2, "north", 1, principale=False)
    b.finir(total=44, niveau=2)
