"""Grands ensembles : barre d'habitation à deux cages d'escalier et loggias, tour de neuf niveaux à quatre logements par palier, bureaux à mur-rideau.
Chaque étage a sa façon de vivre : famille partie en hâte, logement pillé, palier barricadé, squat."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _ville import *  # noqa: E402,F401,F403

LOG = {
    "n": "table_chevet", "L": "lit_double", "z": "lit_defait", "s_": "", "E": "lit_simple", "b": "baignoire", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1", "m": "machine_a_laver", "A": "armoire_chambre",
    "a": "l:t2_armoire", "r": "bibliotheque", "R": "bibliotheque_renversee", "f": "refrigerateur", "F": "l:t2_frigo", "u": "cuisine_meuble_bas + cuisine_meuble_haut@1", "U": "l:t1_element_cuisine",
    "w": "cuisine_evier + cuisine_meuble_haut@1", "q": "cuisine_plaques + cuisine_hotte@1", "Q": "l:t1_cuisiniere", "V": "meuble_tele", "v": "l:t1_meuble_tv", "C": "canape_use", "c": "l:t1_canape",
    "T": "table_basse", "N": "table_cuisine", "H": "chaise_bois", "J": "chaise_bois_renversee", "j": "bureau_chambre", "k": "l:t2_commode", "K": "l:t1_range_chaussures", "p": "plante_morte", "M": "l:t1_matelas",
    "x_": "", "S": "l:t2_sac_randonnee", "y": "l:t1_tas_vetements", "Y": "l:t1_lave_linge", "Z": "l:t1_cartons_demenagement", "1": "papiers_au_sol", "2": "l:t1_coffre_jouets", "3": "l:t1_meuble_vasque",
    "4": "l:t1_sacs_poubelle", "5": "l:t1_poussette", "6": "fauteuil_use", "7": "=d:gravats[taille=moyen]", "8": "l:t2_valises_anciennes", "9": "l:nourriture1_loot_nourriture_10", "(": "boite_lettres_pied",
    ")": "velo_abandonne", "&": "l:t1_vestiaire",
}
LOG = {k: e for k, e in LOG.items() if e}


def miroir(l):
    return [q[::-1] for q in l]


# logement traversant : 9 de large, 12 de profond ; la porte palière est au bord droit, lignes 6 et 7
APT = {
    "famille": ["nLL.+bb.l", ".LL.+...t", "....+m...", "AA..++d++", "+++d+....", "k......K.", "++__+++++", "fuwqu.VV.", ".........", "HNNH*.CC.", "......TT.", "p.......p"],
    "vieux": ["n.zz+bb.3", "..zz+...t", "k...+Y...", "AA..++d++", "+++d+....", "r.K......", "++__+++++", "FwqUu.vv.", ".........", "HNN.*.6TT", ".......CC", "p......p."],
    "pille": ["nLL.+bb.l", ".LL.+...t", "..1.+4...", "a...++d++", "+++d+....", "..y....1.", "++__+++++", "f.wqU.RVV", "......R..", "JNN.*....", "...7..cc.", "p.1....8."],
    "squat": ["M..M+bb.t", "....+...l", "S...+4...", "yM..++d++", "+++d+....", "Z......4.", "++__+++++", "fuwQ...Z.", ".........", "NN.H*.cc.", "NN.9..TT.", "p......8."],
}
APT = {k: [(q + "." * 9)[:9] for q in l] for k, l in APT.items()}
CHAMBRE = ["E..j", "E..c", "....", "2..k"]
CHAMBRE2 = ["8..Z", "....", "E...", "E.jj"]


def cage(g, d, i, rdc=False):
    """Une cage d'escalier de 24 de large : logement à gauche, escalier, logement à droite ; quatrième pièce devant l'escalier."""
    e = [["ssss" if not rdc and 1 <= k <= 5 else "...."][0] for k in range(1, 8)]
    r = []
    for k in range(12):
        a, b = g[k], miroir(d)[k]
        if k < 7:
            m = ("d" if k == 5 else "+") + e[k] + ("d" if k == 5 else "+")
        elif rdc:
            m = "+" + ["....", ".*..", "(..)", "(...", "...."][k - 7] + "+"
        else:
            m = ("+" + ["++++"] [0] + "+") if k == 7 else ("_" if k == 9 else "+") + CHAMBRE[k - 8] + "+"
        r.append(a + m + b)
    return r


def barre_hlm(etages, alea, rdc=False, porte=True):
    ligs = [""] * 12
    for i in range(2):
        g, d = (APT[list(APT)[int(alea.integers(4))]] for _ in range(2))
        c = cage(g, d, i, rdc)
        ligs = [a + ("+" if i else "") + b for a, b in zip(ligs, c)]
    n = "".join(("##oo##h##" + "#" + "#hh#" + "#" + "##h##oo##") + ("#" if i == 0 else "") for i in range(2))
    s = "".join(("#oo##BPP#" + "#" + ("#DD#" if rdc else "#oo#") + "#" + "#PPB##oo#") + ("#" if i == 0 else "") for i in range(2))
    return "\n".join(["#" + n + "#"] + ["#" + l + "#" for l in ligs] + ["#" + s + "#"])


@batiment("ville_barre", "immeuble", (57, 32, 22), niveau=1, zones=("tcherno", "clairval", "port", "radio"), cave=3,
          note="barre d'habitation : deux cages, loggias au sud, cinq niveaux ; pignons aveugles (peut se prolonger par une autre barre à l'est ou à l'ouest)")
def ville_barre(v, alea, o):
    b = Ville(v, o.get("palette", "beton"), 3, 4)
    P, ox, oz = b.P, b.ox, b.oz
    pan = ("d:enduit_terre", "d:brique_claire", "d:mur_prison", "gray_terracotta")[int(alea.integers(4))]
    P.update(mur="d:enduit_gris", use="d:enduit_gris", cadre="smooth_stone", angle="d:enduit_gris", bas="d:beton_banche", porte="birch_door", porte_int="d:porte_motel", corniche="d:beton_banche_escalier")
    N = []
    ne = 5
    for i in range(ne):
        q = b.etage(barre_hlm(ne, alea, i == 0), 4 * i, 3, butin(LOG, alea, 0.08), bas=1 if i == 0 else 0, sol=PARQUETS[int(alea.integers(4))], dedans=PAPIERS[int(alea.integers(5))], cloison=PAPIERS[int(alea.integers(5))],
                    bande=P["cadre"] if i else P["bas"], allege=pan, planches=0.04)
        N.append(q)
        for c in (0, 25):                                            # carrelage des salles de bain, béton de l'escalier
            for x0, x1 in ((6, 9), (16, 19)):
                b.sol(c + x0, 1, c + x1, 3, 4 * i, "d:carrelage_blanc")
            b.sol(c + 11, 1, c + 14, 7, 4 * i, "smooth_stone")
            if i == 0:
                b.sol(c + 11, 8, c + 14, 12, 0, "smooth_stone")
    for c in (0, 25):
        for i in range(ne - 1):
            b.escalier(c + 11, 7, 4 * i, 4, "north", 2, "d:beton_banche_escalier", "smooth_stone", premier=i == 0, fond=1)
        b.garde({"y": 4 * (ne - 1), (c + 13, 6): "n", (c + 14, 6): "n", (c + 12, 5): "e"})
    zf = oz + 13
    for i in range(1, ne):                                           # loggias
        for c in (0, 25):
            for x0, x1 in ((6, 8), (17, 19)):
                b.balcon(ox + c + x0 - 1, ox + c + x1 + 1, 4 * i, zf + 1 - 1, "south", 2, "smooth_stone")
                if i > 1:
                    for a in (x0 - 2, x1 + 2):
                        pass
    for c in (0, 25):                                                # séparations de loggias, auvents d'entrée
        for x in (4, 10, 15, 21):
            for y in range(4, 4 * ne):
                for z in (zf + 1, zf + 2):
                    if v.libre(ox + c + x, y, z):
                        v.pose(ox + c + x, y, z, pan)
        v.boite(ox + c + 11, 3, zf + 1, ox + c + 14, 3, zf + 3, "smooth_stone_slab[type=top]")
        v.boite(ox + c + 10, 0, zf + 1, ox + c + 15, 0, zf + 3, "smooth_stone")
    b.terrasse(N[-1], 4 * ne, "smooth_stone", 1, P["dalle"], P["cadre"], corniche=False)
    for c in (0, 25):                                                # édicules, antennes, ventilations
        v.boite(ox + c + 10, 4 * ne + 1, oz + 1, ox + c + 15, 4 * ne + 3, oz + 5, pan)
        v.boite(ox + c + 9, 4 * ne + 4, oz, ox + c + 16, 4 * ne + 4, oz + 6, "smooth_stone_slab[type=bottom]")
        v.pose(ox + c + 12, 4 * ne + 5, oz + 3, "d:antenne_parabolique[facing=south]")
        for k in range(1, 6):
            v.pose(ox + c + 5, 4 * ne + k, oz + 6, "stone_brick_wall" if k < 5 else "lightning_rod[facing=up]")
        b.ventilation(c + 18, 7, 4 * ne + 1)
    v.boite(ox - 1, 1, oz + 5, ox - 1, 4 * ne - 1, oz + 7, pan)
    v.boite(ox + 50, 1, oz + 5, ox + 50, 4 * ne - 1, oz + 7, pan)
    b.fondations(N[0])
    v.entree(ox + 12, zf + 4, "south", 1)
    v.entree(ox + 37, zf + 4, "south", 1, principale=False)
    b.finir(total=40, niveau=1)


# tour : deux logements par palier, de part et d'autre du noyau (8 de large : chambre et bain au nord, séjour au sud)
NORD = {"famille": ["nLL.+bb.", ".LL.+..l", "....+t..", "AA..++d+", "+++d+...", "K......."], "vieux": ["n.zz+bb.", "..zz+..3", "k...+t..", "AA..++d+", "+++d+...", "r......."],
        "pille": ["nLL.+bb.", ".LL.+4.l", "..1.+t..", "a...++d+", "+++d+...", ".y....1."], "squat": ["M..M+bb.", "S...+..l", "....+t..", "yZ..++d+", "+++d+...", "4......."]}
SUD = {"famille": ["fuwqu.r.", "........", "HNNH*...", "....VV..", "........", "..CC.TT.", "p......p"], "vieux": ["FwqU..rr", "........", "HNN.*...", "...vv...", "........", "..CC.TT.", "p......8"],
       "pille": ["f.wQU.RR", "........", "JNN.*...", "...7VV..", "..1.....", "..cc....", "p.....Z."], "squat": ["fuwQ..Z.", "........", "NN.H*...", "NN.9....", "........", "..cc.TT.", "8......p"]}
PIECE = {"famille": ["E..AA", "E....", ".....", ".....", ".jj..", "..c.2"], "vieux": ["rrr.k", ".....", ".....", ".....", ".6.6.", "p.TT."], "pille": ["E..aA"[:5], "E....", "..1..", ".....", ".Z...", "....8"],
         "squat": ["M.M.M", ".....", "....S", ".....", ".9...", "....Z"]}


@batiment("ville_tour", "immeuble", (32, 50, 26), niveau=1, zones=("tcherno", "radio"), cave=3,
          note="tour d'habitation de neuf niveaux : hall, deux logements par palier, escalier central, toit accessible ; petit parvis au sud")
def ville_tour(v, alea, o):
    b = Ville(v, o.get("palette", "beton"), 4, 4)
    P, ox, oz = b.P, b.ox, b.oz
    pan = ("d:enduit_terre", "gray_terracotta", "d:mur_prison")[int(alea.integers(3))]
    P.update(mur="white_concrete", use="d:enduit_blanc_use", cadre="smooth_stone", angle="smooth_stone", bas="d:beton_banche", porte="birch_door", porte_int="d:porte_motel", corniche="d:beton_banche_escalier",
             dalle="smooth_stone_slab")
    N, ne = [], 9
    for i in range(ne):
        k = [list(NORD)[int(alea.integers(4))] for _ in range(2)]
        l = ["##oo##h###hhhh###h##oo##"]
        for r in range(6):
            w = "d" if r == 5 else "+"
            l.append("#" + NORD[k[0]][r] + w + ("ssss" if i and r < 5 else "....") + w + NORD[k[1]][r][::-1] + "#")
        l.append("#++__+++++....+++++__++#")
        for r in range(7):
            if i == 0:
                c = ("+....+", "+....+", "+(..(+", "+(..(+", "+.*..+", "+)...+", "+....+")[r]
            else:
                q = PIECE[k[0]]
                c = "++++++" if r == 0 else ("_" if r == 3 else "+") + q[r - 1][:4] + "+"
            l.append("#" + SUD[k[0]][r] + c + SUD[k[1]][r][::-1] + "#")
        l.append("##oo##PB#" + ("##DD##" if i == 0 else "##oo##") + "#BP##oo##")
        q = b.etage("\n".join(l), 4 * i, 3, butin(LOG, alea, 0.1), bas=1 if i == 0 else 0, sol=PARQUETS[int(alea.integers(4))], dedans=PAPIERS[int(alea.integers(5))], cloison="d:enduit_blanc",
                    bande=P["cadre"] if i else P["bas"], allege=pan, planches=0.05)
        N.append(q)
        for x0, x1 in ((6, 8), (15, 17)):
            b.sol(x0, 1, x1, 3, 4 * i, "d:carrelage_blanc")
        b.sol(10, 1, 13, 7, 4 * i, "smooth_stone")
        if i == 0:
            b.sol(10, 8, 13, 14, 0, "smooth_stone")
    for i in range(ne):
        b.escalier(10, 7, 4 * i, 4, "north", 2, "d:beton_banche_escalier", "smooth_stone", premier=i == 0, fond=1) if i < ne - 1 else None
    zf = oz + 15
    for i in range(1, ne):                                           # balcons
        for x0, x1 in ((5, 8), (15, 18)):
            b.balcon(ox + x0, ox + x1, 4 * i, zf + 1, "south", 1 if i % 2 else 2, "smooth_stone")
    # toit : terrasse accessible, édicule, réservoir, antennes
    yt = 4 * ne
    b.terrasse(N[-1], yt, "smooth_stone", 1, P["dalle"], P["mur"])
    b.escalier(10, 7, yt - 4, 4, "north", 2, "d:beton_banche_escalier", "smooth_stone", premier=False, fond=1)
    v.boite(ox + 9, yt, oz + 0, ox + 14, yt + 4, oz + 8, pan)
    v.vide(ox + 10, yt, oz + 1, ox + 13, yt + 3, oz + 5)
    v.vide(ox + 10, yt + 1, oz + 6, ox + 13, yt + 3, oz + 7)
    v.boite(ox + 10, yt, oz + 6, ox + 13, yt, oz + 7, "smooth_stone")
    b.escalier(10, 7, yt - 4, 4, "north", 2, "d:beton_banche_escalier", "smooth_stone", premier=False, fond=1)
    b.garde({"y": yt, (12, 6): "n", (13, 6): "n", (11, 5): "e"})
    v.porte(ox + 11, yt + 1, oz + 8, "acacia_door", "south")
    v.boite(ox + 8, yt + 5, oz - 1, ox + 15, yt + 5, oz + 9, "smooth_stone_slab[type=bottom]")
    v.meuble(ox + 19, yt + 1, oz + 5, "cuve_inox", "south")
    b.ventilation(3, 10, yt + 1)
    b.ventilation(18, 10, yt + 1)
    for k in range(1, 8):
        v.pose(ox + 4, yt + k, oz + 3, "stone_brick_wall" if k < 7 else "lightning_rod[facing=up]")
    v.conteneur(ox + 6, yt + 1, oz + 5, "t3_sac_carabine", "south")
    v.conteneur(ox + 7, yt + 1, oz + 12, "t2_sac_randonnee", "south")
    # bandeau vertical de couleur sur les pignons, auvent
    for y in range(1, yt):
        for z in range(6, 10):
            for x in (-1, 24):
                if v.lire(ox + x, y, oz + z) > 1:
                    v.pose(ox + x, y, oz + z, pan)
    v.boite(ox + 9, 3, zf + 2, ox + 14, 3, zf + 4, "smooth_stone")
    for x in (9, 14):
        b.colonne(ox + x, zf + 4, 0, 2, "smooth_stone")
    v.boite(ox + 8, 0, zf + 2, ox + 15, 0, zf + 5, "smooth_stone")
    b.fondations(N[0])
    b.user(3, yt - 1, 0.04)
    v.entree(ox + 11, zf + 5, "south", 1)
    b.finir(total=38, niveau=1)


# bureaux : plateaux libres derrière un mur-rideau
BUR = {
    "j": "bureau_travail", "c": "chaise_bureau", "z": "chaise_bureau_renversee", "J": "bureau_renverse", "K": "classeur_metal", "k": "l:t1_classeur_metal", "o_": "", "O_": "", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1",
    "p": "plante_pot", "q": "plante_renversee", "f": "fontaine_eau", "x_": "", "X": "l:t1_distributeur_snacks", "Y": "photocopieur", "N": "table_cuisine", "n": "tableau_liege@1", "W": "tableau_blanc@1", "E": "ecran_mural@1",
    "e": "ecran_mural_casse@1", "v": "papiers_au_sol", "a": "etagere_archives", "A": "etagere_archives_penchee", "u": "etagere_archives_tombee", "w": "cartons_archives", "y": "cartons_eventres", "R": "baie_serveurs",
    "r": "baie_serveurs_eteinte", "Q": "baie_serveurs_ouverte", "T": "baie_serveurs_tombee", "V": "cables_au_sol", "C": "canape_use", "F": "l:t1_fauteuil", "g": "comptoir_accueil", "S": "l:t2_sacoche", "Z": "l:t1_vestiaire",
    "1": "l:t1_cartons_ecrases", "2": "l:t3_valise_scientifique", "3": "poubelle_bureau", "4": "l:t2_trousse_secours", "5": "l:t1_matelas", "6": "l:t2_sac_randonnee", "7": "dalle_plafond_tombee", "8": "table_basse",
}
BUR = {k: e for k, e in BUR.items() if e}
HALL = """
#OOOOOOOOO#oo##OOOOOOOOO#
#........+....+Z.t.t.l.k#
#.C..88..+....+.........#
#.C......+....+..NNN..X.#
#....p...+....+..NNN....#
#........+....++++++++d++
#...............*.......#
#..*....................O
O.......+++++++.......p.O
O.......+.....+.........O
O..CC...+ggggg+....CC...O
O..88...........*..88...O
O..CC....*.........CC...O
O.......................O
#p.....................p#
#OOOOOO###DDDD####OOOOOO#
"""
PLATEAUX = ["""
#OOOOOOOOO#oo##OOOOOOOOO#
#jj.jj.jj+ssss+jj.jj.KkK#
#.c..c..z+ssss+.c..c....#
#........+ssss+.........#
#jj.Jj.jj+ssss+jj.jj.jj.#
#.c....c.+....+.c..z..c.#
#...*....+....+....*....#
O........d....d.........O
O.v.....+++++++.....v...O
Ojj.jj..+t.l.f+.jj.jj...O
O.c..c..++d++++..c..c...O
O.........*.............O
OKK.jj.jj..p...jj.jj.nn.O
O....c..z.......c..c....O
#Y.3.................p.X#
#OOOOOOOOOOOOOOOOOOOOOOO#
""", """
#OOOOOOOOO#oo##OOOOOOOOO#
#EE......+ssss+aa.aa.aa.#
#..NNNN..+ssss+.........#
#.cNNNNc.+ssss+aa.AA.aa.#
#.cNNNNc.+ssss+.....v..k#
#..z..c..+....+uu.aa.aa.#
#...*....+....+uu..*..y.#
O++i__i+++....+++d+++++++
O........d....d.........O
Ojj+jj+..+++++++.jj+jj+.O
O.c+.c+..+t.l.f+.c.+.c+.O
O..+..+..++d++++...+..+.O
O.........*.............O
Ojj.jj.jj..jj.jj..jj.jj.O
#.c..c..c...z..c...c..c.#
#OOOOOOOOOOOOOOOOOOOOOOO#
""", """
#OOOOOOOOO#oo##OOOOOOOOO#
#RrRrRr.k+ssss+K.kK.CC..#
#........+ssss+.........#
#..V.....+ssss+..jj...8.#
#QrTR.r..+ssss+..c....8.#
#..T..V..+....+.....*...#
#...*...2+....+p...v...F#
#++d++++++....++++d+++++#
O........d....d.........O
O.......+++++++.........O
Ojj.jj..+t.l.f+.NNNNNN..O
O.c..z..++d++++.NNNNNN..O
O.........*....cccc.cc..O
OJj.jj.jj...............O
#..7..c..v....WW....EE.p#
#OOOOOOOOOOOOOOOOOOOOOOO#
""", """
#OOOOOOOOO#oo##OOOOOOOOO#
#5..5..6.+ssss+jj.jj.jj.#
#........+ssss+.c..c..c.#
#5....4..+ssss+.........#
#..1.....+ssss+JJ.jj.1..#
#jj.JJ...+....+.....z...#
#...*....+....+....*....#
O........d....d..7......O
O.......+++++++.........O
O.jj.jj.+t.l.f+..aa.aa..O
O.c...z.++d++++.........O
O.........*......aa.uu..O
O.v..y.........w....uu..O
OCC.8....p...........k..O
#CC.8.S..........y....X.#
#OOOOOOOOOOOOOOOOOOOOOOO#
"""]


@batiment("ville_bureaux", "commerce", (31, 42, 26), niveau=2, zones=("tcherno", "radio"), cave=3,
          note="immeuble de bureaux de sept niveaux à mur-rideau : hall, plateaux, salle de réunion, salle des serveurs, archives, étage occupé par des survivants ; toit accessible")
def ville_bureaux(v, alea, o):
    b = Ville(v, "beton", 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(mur="polished_deepslate", use="polished_deepslate", cadre="d:tole_blanche"[:0] or "smooth_stone", angle="smooth_stone", bas="polished_deepslate", porte="birch_door", porte_int="bamboo_door",
             vitre="gray_stained_glass_pane", dedans="d:enduit_blanc", cloison="d:enduit_blanc", lampe="c:neon_plafond", dalle="smooth_stone_slab", corniche="d:beton_banche_escalier")
    N = [b.etage(HALL, 0, 4, BUR, sol="c:damier_marbre", bande=P["bas"], retrait=False)]
    ne = 6
    ordre = [int(q) for q in alea.permutation(4)]
    ordre = (ordre + [int(q) for q in alea.permutation(4)])[:ne]
    for i in range(ne):
        q = b.etage(PLATEAUX[ordre[i]], 5 + 4 * i, 3, butin(BUR, alea, 0.45), sol="d:moquette_grise", bande=P["cadre"], planches=0.01, casse=0.1)
        N.append(q)
        if ordre[i] == 2:
            b.sol(1, 1, 8, 6, 5 + 4 * i, "d:sol_technique")
            b.peindre(0, 0, 9, 7, 6 + 4 * i, 8 + 4 * i, "d:mur_serveurs")
        b.sol(9, 9, 13, 10, 5 + 4 * i, "d:carrelage_blanc")
    niv = [0] + [5 + 4 * i for i in range(ne + 1)]
    yt = niv[-1]
    b.terrasse(N[-1], yt, "smooth_stone", 1, P["dalle"], P["cadre"], corniche=False)
    for i in range(ne + 1):
        H = niv[i + 1] - niv[i]
        b.escalier(10, 7, niv[i], H, "north", 2, "d:beton_banche_escalier", "smooth_stone", premier=i == 0, fond=0 if H == 5 else 1)
    v.boite(ox + 9, yt, oz, ox + 14, yt + 4, oz + 8, P["mur"])
    v.vide(ox + 10, yt, oz + 1, ox + 13, yt + 3, oz + 5)
    v.vide(ox + 10, yt + 1, oz + 6, ox + 13, yt + 3, oz + 7)
    v.boite(ox + 10, yt, oz + 6, ox + 13, yt, oz + 7, "smooth_stone")
    b.escalier(10, 7, niv[-2], 4, "north", 2, "d:beton_banche_escalier", "smooth_stone", premier=False, fond=1)
    b.garde({"y": yt, (12, 6): "n", (13, 6): "n", (11, 5): "e"})
    v.porte(ox + 11, yt + 1, oz + 8, "acacia_door", "south")
    # trame verticale claire tous les six blocs, bandeaux
    for N_ in N:
        for X, Z, n, c in b.coque(N_):
            x, z = X - ox, Z - oz
            if (n in ("north", "south") and x % 6 == 0) or (n in ("east", "west") and z % 5 == 0) or c == "a":
                for y in range(N_["y"], N_["y"] + N_["h"] + 1):
                    if not (N_["y"] == 0 and n == "south" and 9 < x < 14):
                        v.pose(X, y, Z, P["cadre"])
    for x, z in ((2, 3), (18, 3), (3, 11), (18, 11)):
        b.ventilation(x, z, yt + 1)
    for k in range(1, 10):
        v.pose(ox + 22, yt + k, oz + 13, "stone_brick_wall" if k < 9 else "lightning_rod[facing=up]")
    v.pose(ox + 20, yt + 1, oz + 13, "d:antenne_parabolique[facing=south]")
    v.boite(ox + 8, 4, oz + 17, ox + 15, 4, oz + 19, P["cadre"])
    for x in (8, 15):
        b.colonne(ox + x, oz + 19, 0, 3, P["cadre"])
    v.boite(ox + 7, 0, oz + 17, ox + 16, 0, oz + 20, "smooth_stone")
    b.fondations(N[0])
    v.entree(ox + 11, oz + 20, "south", 1)
    b.finir(total=38, niveau=2)


# petit immeuble de bureaux : cabinet médical au rez-de-chaussée, trois plateaux, toit accessible
MED = dict(BUR, a="armoire_pharmacie", A="l:soins2_etagere_medicale_penchee", b="lit_hopital", e="chariot_soins_renverse", M="etagere_archives", q="=d:siege_gare", T="table_basse", J="l:t1_coffre_jouets", E="l:soins2_cartons_medicaux_eventres")
PB0 = """
#oo##oo##hh##oo##oo#
#jj..aa+....+a.A.l.#
#.c....+....+......#
#......+....+b..b.e#
#b....*+....+.*....#
#......+....+....E.#
#++d++++....++++d++#
#..................#
#.*......*......*..#
#+++d+++....+d+++++#
#MM..uu+....+......#
#....uu+....+qqq.q.#
#..*...+gg..+...*..#
#jj.K..+....+.T..qq#
#.c..kp+....+p.J..p#
#oo##oo##DD##oo##oo#
"""
PBE = ["""
#OOOOOO##oo##OOOOOO#
#jj.jj.+ssss+jj.jjK#
#.c..c.+ssss+.c..c.#
#......+ssss+......#
#jj.Jj.+ssss+jj.jj.#
#.c..z.+....+.c....#
#...*..+....+...*..#
O......d....d......O
O......++++++......O
Ojj.jj.+t.l.+.jj.jjO
O.c..c.+++d++..c..cO
O........*.........O
OKK.jj..p...jj.jj..O
O....c..z....c..c..O
#Y.3.............X.#
#OOOOOOOOOOOOOOOOOO#
""", """
#OOOOOO##oo##OOOOOO#
#EE....+ssss+aa.aa.#
#.NNNN.+ssss+......#
#cNNNN.+ssss+aa.AA.#
#.NNNNc+ssss+...v..#
#..z...+....+uu.aa.#
#...*..+....+uu*..y#
#+i__i++....+++d+++#
O..................O
O.*......*......*..O
#+++d++++d++++d++++#
#.jj..K+t.l+KK..aa.#
#..c..K+...+.......#
#...*..+.*.+...*.jj#
#CC.8.p+...+JJ.v.c.#
#OOOOOO#hhh#OOOOOOO#
""", """
#OOOOOO##oo##OOOOOO#
#RrRr.k+ssss+5..5.6#
#......+ssss+......#
#..V...+ssss+.....4#
#Qr.T..+ssss+5..1..#
#..T...+....+......#
#...*.2+....+..*..1#
#++d++++....++++d++#
O..................O
O.*...........*....O
Ojj.jj..NNNNNN..jj.O
O.c..z..NNNNNN..c..O
O.......cccc.c.....O
OJj.jj......7....S.O
#.v....WW.......EE.#
#OOOOOOOOOOOOOOOOOO#
"""]


@batiment("ville_petits_bureaux", "commerce", (24, 26, 20), niveau=2, zones=("tcherno", "belcourt", "vertigny"), cave=3,
          note="petit immeuble de bureaux de quatre niveaux (planchers à 0, 5, 9 et 13, toit à 17) : cabinet médical et salle d'attente, plateau, salle de réunion et archives, étage occupé ; toit accessible")
def petits_bureaux(v, alea, o):
    b = Ville(v, o.get("palette", ("claire_gris", "gris_blanc", "sable_blanc", "brique_gris")[int(alea.integers(4))]), 2, 2)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(porte="birch_door", porte_int="bamboo_door", dedans="d:enduit_blanc", cloison="d:enduit_blanc", lampe="c:neon_plafond", vitre="gray_stained_glass_pane")
    N = [b.etage(PB0, 0, 4, MED, sol="d:linoleum_vert", bas=1, bande=P["bas"])]
    b.sol(1, 7, 18, 8, 0, "smooth_stone")
    b.sol(8, 9, 11, 14, 0, "smooth_stone")
    b.sol(13, 1, 18, 5, 0, "d:carrelage_blanc")
    ordre = [int(q) for q in alea.permutation(3)]
    for i in range(3):
        t = PBE[ordre[i]]
        if i > 0:
            l = t.strip("\n").split("\n")
            l[5] = l[5][:8] + "ssss" + l[5][12:]
            t = "\n".join(l)
        N.append(b.etage(t, 5 + 4 * i, 3, butin(BUR, alea, 0.45), sol="d:moquette_grise", bande=P["cadre"], casse=0.1))
        if ordre[i] == 2:
            b.sol(1, 1, 6, 6, 5 + 4 * i, "d:sol_technique")
            b.peindre(0, 0, 7, 7, 6 + 4 * i, 8 + 4 * i, "d:mur_serveurs")
        if ordre[i] == 1:
            b.sol(8, 11, 10, 14, 5 + 4 * i, "d:carrelage_blanc")
        if ordre[i] == 0:
            b.sol(8, 9, 11, 9, 5 + 4 * i, "d:carrelage_blanc")
    niv = [0, 5, 9, 13, 17]
    yt = niv[-1]
    b.terrasse(N[-1], yt, "smooth_stone", 1, P["dalle"], P["cadre"], corniche=False)
    v.boite(ox + 7, yt, oz, ox + 12, yt + 4, oz + 8, P["mur"])
    v.vide(ox + 8, yt, oz + 1, ox + 11, yt + 3, oz + 5)
    v.vide(ox + 8, yt + 1, oz + 6, ox + 11, yt + 3, oz + 7)
    v.boite(ox + 8, yt, oz + 6, ox + 11, yt, oz + 7, "smooth_stone")
    v.boite(ox + 7, yt + 5, oz, ox + 12, yt + 5, oz + 8, avec(P["dalle"], type="bottom"))
    for i in range(4):
        H = niv[i + 1] - niv[i]
        b.escalier(8, 7, niv[i], H, "north", 2, "d:beton_banche_escalier", "smooth_stone", premier=i == 0, fond=0 if H == 5 else 1)
    b.garde({"y": yt, (10, 6): "n", (11, 6): "n", (9, 5): "e"})
    v.porte(ox + 9, yt + 1, oz + 8, "acacia_door", "south")
    b.chainage(N[0], 2, yt)
    b.ventilation(2, 3, yt + 1)
    b.ventilation(15, 11, yt + 1)
    v.pose(ox + 16, yt + 1, oz + 4, "d:antenne_parabolique[facing=south]")
    v.conteneur(ox + 3, yt + 1, oz + 12, "t2_sac_randonnee", "south")
    v.boite(ox + 7, 0, oz + 17, ox + 12, 0, oz + 17, "smooth_stone")
    v.boite(ox + 7, 4, oz + 17, ox + 12, 4, oz + 17, avec(P["dalle"], type="top"))
    b.fondations(N[0])
    b.user(2, yt - 1, 0.04)
    v.entree(ox + 9, oz + 17, "south", 1)
    b.finir(total=26, niveau=2)
