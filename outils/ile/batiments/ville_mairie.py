"""Mairie : perron, avant-corps à colonnes et balcon, combles d'ardoise à lucarnes, campanile à horloge.
Dedans : hall et grand escalier, état civil, archives, salle du conseil, bureau du maire, secrétariat, combles."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _ville import *  # noqa: E402,F401,F403

BUR = {
    "b": "bureau_travail", "c": "chaise_bureau", "k": "l:t1_classeur_metal", "K": "classeur_metal", "a": "etagere_archives", "A": "etagere_archives_penchee",
    "u": "etagere_archives_tombee", "g": "comptoir_accueil", "q": "=d:siege_gare", "p": "plante_pot", "f": "fontaine_eau", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1",
    "R": "=d:radiateur_mural", "v": "papiers_au_sol", "w": "cartons_archives", "y": "cartons_eventres", "z": "chaise_bureau_renversee", "Q": "l:t1_fauteuil", "n": "tableau_liege@1",
    "j": "photocopieur", "e": "poubelle_bureau", "r": "bibliotheque", "L": "l:t1_bibliotheque", "T": "table_basse", "C": "canape_use", "m": "bureau_metal", "M": "l:t1_chariot_menage",
    "V": "l:t1_vestiaire", "S": "l:t2_sacoche", "E": "ecran_mural_casse@1", "H": "chaise_bois", "J": "chaise_bois_renversee", "I": "l:t2_buffet", "X": "l:t1_distributeur_snacks",
    "Y": "l:t2_coffre_bois", "Z": "l:t2_malle", "U": "l:t1_cartons_ecrases", "W": "bibliotheque_renversee", "1": "l:t1_matelas", "2": "l:t2_sac_randonnee", "3": "l:nourriture2_loot_nourriture_4",
}
RDC = """
##oo##oo##oo####oo####oo##oo##oo##
#aa.kK.+t..l+........+l..t+Kkaaaa#
#......+....+........+....+......#
#.bb...++d+++........+++d++.uu.v.#
#..c....+...+........+...+..uu.y.#
#....v..d...d........d...d.......#
#p.....e+..f+........+M..+aa..aa.#
#+++++d++++++........++++++d+++++#
#R......v...+........+...j.....kk#
#...........d........d...........#
#ggggg.ggggg+........+.bb...bb.v.#
#..c.....c..+........+..c....z..R#
#.........v.+........+..........p#
#qq.qq......+p......p+.....bb...n#
#......TT.S.+........+.Q...c....K#
#p.qq.....R.+........+.Q.......e.#
##oo##oo##oo#________#oo##oo##oo##
            #q......q#
            #........#
            ##O#DD#O##
"""
ETAGE = """
##oo##oo##oo####oo####oo##oo##oo##
#r.rL..II..R+ssssssss+Kk.bb...aa.#
#...........+ssssssss+...c.....e.#
#..HHH.HHH..+ssssssss+...........#
#..HHJ.HHH..+ssssssss+jv......QQ.#
#..HHH.HHH..+..ssss..+++++++d+++++
#..HHH.HHJ..+..ssss..+..........r#
#..JHH.HHH..+..ssss..+..........L#
#..HHH.HHH..+........d....bb....r#
#...........d........+....c..v..r#
#..mm.mm.mm.d........+...........#
#...c..c.c..+........+.Q......Q..#
#.v.........+.......p+...TT......#
#p.........p+........+..CC......p#
#...........+........+........Y..#
#R.......S..+........+p.........R#
##oo##oo##oo#++++_+++#oo##oo##oo##
            #r.....II#
            #.CC.TT..#
            ##P#BB#P##
"""
COMBLE = """

 ##o###o###o####hh####o###o###o##
 #aa..aa.w.aa+......+aa...yy..aA#
 #...........+......+...........#
 #.aa..uu..v.+......+..WW...v...#
 #.....uu....+......+...........#
 #...........d......d......1..2.#
 #ZY..aa.aa..+......+.aa.....3..#
 #...........+......+.aa..ZZ....#
 #...........+......+...........#
 #..aa.aa....+......+..uu..aa...#
 #...........+......+..uu.......#
 #.w.......y.+......+.......w...#
 #...........+......+...........#
 #aa..w.aa...+......+..aa..aa..w#
 ##o###o###o##......##o###o###o##
             #......#
             #......#
             ########
"""


ARC = {"a": "l:t4_etagere_archives", "A": "l:t3_etagere_archives_penchee", "b": "l:t3_etagere_archives", "u": "l:t3_etagere_archives_tombee", "K": "l:t4_classeur_ouvert", "k": "l:t3_classeur_ouvert",
       "w": "l:t3_cartons_eventres", "c": "l:t4_cartons_archives", "v": "papiers_au_sol", "z": "cartons_archives", "y": "cartons_eventres"}
CAVE = """
#############
#z..........#
#.y.*....*..#
#+++++++++..#
#K......k+..#
#..*...v.+..#
#w..uu..k++++
#...uu...++++
#c.....*.++++
#aa.AA.bb++++
#############
"""


@batiment("ville_mairie", "public", (42, 42, 36), niveau=2, zones=("tcherno", "valmont", "clairval"), cave=3,
          note="mairie : hall, état civil, archives, salle du conseil, bureau du maire, combles, campanile à horloge")
def mairie(v, alea, o):
    b = Ville(v, o.get("palette", ("creme_pierre", "pierre_grise", "creme_blanc")[int(alea.integers(3))]), 4, 5)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(sol="spruce_planks", porte_int="d:porte_motel")
    y0, y1, y2 = 2, 7, 12
    verte = o.get("salle") == "verte"                                # cave aux archives derrière une porte à carte ; on y descend par la salle des archives
    rdc = RDC
    if verte:
        b.etage("\n".join(" " * 21 + q for q in CAVE.strip("\n").split("\n")), -2, 3, ARC, sol="smooth_stone", mur=P["bas"], dedans="stone_bricks", cloison="stone_bricks", casse=0)
        for p, q in (("Kkaaaa#", "Kkaa..#"), ("+++d++.uu.v.#", "+++d++.uu...#"), ("+...+..uu.y.#", "+...+..uu...#"), ("+aa..aa.#", "+aa.....#")):
            rdc = rdc.replace(p, q)
    r = b.etage(rdc, y0, 4, BUR, dessous=5, bande=P["bas"], cloison="d:enduit_blanc")
    if verte:
        v.volee(ox + 31, -1, oz + 2, "south", 4, "stone_brick_stairs", 2, sous="stone_bricks")
        for z in (2, 3, 4):
            v.pose(ox + 30, y0 + 1, oz + z, "d:garde_corps[east=true]")
        for x in (31, 32):
            v.pose(ox + x, y0 + 1, oz + 1, "d:garde_corps[south=true]")
        b.carte_verte("Archives de la mairie", (ox + 22, -1, oz + 4, ox + 29, 1, oz + 9), (ox + 25, -1, oz + 3), "north")
    e = b.etage(ETAGE, y1, 4, BUR, bande=P["cadre"], cloison="d:enduit_sable", dedans="d:enduit_sable")
    # sols : damier de marbre dans le hall, carreaux dans les sanitaires
    v.boite(ox + 13, y0, oz + 1, ox + 20, y0, oz + 18, "c:damier_marbre")
    for x0, z0, x1, z1 in ((8, 1, 11, 2), (22, 1, 25, 2), (9, 4, 11, 6), (22, 4, 24, 6)):
        v.boite(ox + x0, y0, oz + z0, ox + x1, y0, oz + z1, "white_wool")
    # grand escalier : une volée au centre, un palier, deux volées qui reviennent
    v.boite(ox + 13, y0 + 1, oz + 1, ox + 20, y0 + 2, oz + 2, P["cadre"])
    v.boite(ox + 13, y0 + 3, oz + 1, ox + 20, y0 + 3, oz + 2, "smooth_stone")
    v.volee(ox + 15, y0 + 1, oz + 5, "north", 3, "stone_brick_stairs", 4, sous=P["cadre"])
    v.volee(ox + 14, y0 + 4, oz + 3, "south", 2, "stone_brick_stairs", 2)
    v.volee(ox + 20, y0 + 4, oz + 3, "south", 2, "stone_brick_stairs", 2)
    for x in (15, 18):
        for z in (5, 6, 7):
            v.pose(ox + x, y1 + 1, oz + z, "d:garde_corps[%s=true]" % ("west" if x == 15 else "east"))
    for x in (16, 17):
        v.pose(ox + x, y1 + 1, oz + 7, "d:garde_corps[south=true]")
    v.pose(ox + 15, y1 + 1, oz + 7, "d:garde_corps[south=true,west=true]")
    v.pose(ox + 18, y1 + 1, oz + 7, "d:garde_corps[south=true,east=true]")
    # combles
    c = b.etage(COMBLE, y2, 3, BUR, sol="spruce_planks", mur=P["toit_plein"], dedans="spruce_planks", cloison="spruce_planks", bande=P["cadre"], casse=0.15)
    v.volee(ox + 13, y1 + 1, oz + 14, "north", 5, "spruce_stairs", 2, sous="spruce_planks")
    for z in range(10, 15):
        v.pose(ox + 15, y2 + 1, oz + z, "d:garde_corps[west=true]")
    # façade : chaînages, appuis, corniche
    b.chainage(r, y0 + 1, y2 - 1)
    b.appuis(r)
    b.appuis(e, haut=P["dalle"])
    for X, Z, n, k in b.coque(e):
        v.pose(X, y2, Z, P["cadre"])
    b.corniche(e, y2)
    # versant bas des combles (ardoise), lucarnes, haut du toit
    m = b.masque(e)
    m[oz + 17:, :] = False
    m[oz + 16:, :] = False
    m2 = np.zeros_like(m)
    m2[oz - 1:oz + 18, ox - 1:ox + 35] = True
    b.croupes(m2, y2 + 1, 1, vider=False)
    for x, z, n in [(3, 0, "north"), (7, 0, "north"), (11, 0, "north"), (22, 0, "north"), (26, 0, "north"), (30, 0, "north"), (3, 16, "south"), (7, 16, "south"), (11, 16, "south"),
                    (22, 16, "south"), (26, 16, "south"), (30, 16, "south")]:
        d = -1 if n == "north" else 1
        for k in (-1, 0, 1):
            X, Z = ox + x + k, oz + z + d
            for y in range(y2 + 1, y2 + 4):
                v.pose(X, y, Z, "air" if k == 0 and y > y2 + 1 else P["cadre"])
            v.pose(X, y2 + 4, Z, avec(P["toit"], facing="east" if k < 0 else "west", half="bottom") if k else P["toit_plein"])
        v.pose(ox + x, y2 + 5, oz + z + d, avec(P["toit_dalle"], type="bottom"))
    h = np.zeros_like(m)
    h[oz:oz + 17, ox:ox + 34] = True
    yy, reste = b.croupes(h, y2 + 4, 4, dessus="smooth_stone")
    # fronton de l'avant-corps
    v.boite(ox + 13, y2, oz + 14, ox + 20, y2, oz + 19, "spruce_planks")
    v.toit_pentes(ox + 11, oz + 15, ox + 22, oz + 20, y2 + 1, P["toit"], "z", P["mur"], debord=1, faitage=P["toit_plein"])
    v.boite(ox + 16, y2 + 2, oz + 20, ox + 17, y2 + 4, oz + 20, P["cadre"])
    v.boite(ox + 16, y2 + 3, oz + 20, ox + 17, y2 + 3, oz + 20, "glass_pane")
    # campanile
    X0, X1, Z0, Z1 = ox + 14, ox + 19, oz + 5, oz + 10
    v.piece(X0, y2 + 5, Z0, X1, y2 + 15, Z1, P["mur"], "spruce_planks", "spruce_planks")
    for a, d in ((X0, Z0), (X1, Z0), (X0, Z1), (X1, Z1)):
        b.colonne(a, d, y2 + 5, y2 + 14, P["angle"])
    for k in (y2 + 8, y2 + 15):
        for a in range(X0 - 1, X1 + 2):
            for d, f in ((Z0 - 1, "south"), (Z1 + 1, "north")):
                v.pose(a, k, d, avec(P["corniche"], facing=f, half="top"))
        for d in range(Z0, Z1 + 1):
            for a, f in ((X0 - 1, "east"), (X1 + 1, "west")):
                v.pose(a, k, d, avec(P["corniche"], facing=f, half="top"))
    yc = y2 + 10                                                     # cadrans : disque clair cerclé, aiguilles de fer
    for k in range(4):
        for i in range(4):
            q = P["toit_plein"] if i in (0, 3) and k in (0, 3) else "snow_block"
            for d in (Z0, Z1):
                v.pose(X0 + 1 + i, yc + k, d, q)
            for a in (X0, X1):
                v.pose(a, yc + k, Z0 + 1 + i, q)
    for d in (Z0 - 1, Z1 + 1):
        v.pose(X0 + 2, yc + 1, d, "chain[axis=y]")
        v.pose(X0 + 2, yc + 2, d, "chain[axis=y]")
        v.pose(X0 + 3, yc + 1, d, "chain[axis=x]")
    v.boite(X0, y2 + 16, Z0, X1, y2 + 16, Z1, "smooth_stone")
    v.vide(X0, y2 + 17, Z0, X1, y2 + 19, Z1)
    for a, d in ((X0, Z0), (X1, Z0), (X0, Z1), (X1, Z1)):
        b.colonne(a, d, y2 + 17, y2 + 19, P["colonne"])
    for a in range(X0 + 1, X1):
        for d in (Z0, Z1):
            v.pose(a, y2 + 17, d, "d:garde_corps[%s=true]" % ("north" if d == Z0 else "south"))
    for d in range(Z0 + 1, Z1):
        for a in (X0, X1):
            v.pose(a, y2 + 17, d, "d:garde_corps[%s=true]" % ("west" if a == X0 else "east"))
    k = np.zeros_like(m)
    k[Z0 - 1:Z1 + 2, X0 - 1:X1 + 2] = True
    v.boite(X0, y2 + 20, Z0, X1, y2 + 20, Z1, "spruce_planks")
    yt, _ = b.croupes(k, y2 + 20, 4, raide=False)
    v.pose(X0 + 2, y2 + 19, Z0 + 2, "bell[attachment=ceiling]")
    # perron et portique à colonnes, balcon
    zf = oz + 20
    v.boite(ox + 11, 0, zf + 1, ox + 22, y0, zf + 4, P["bas"])
    v.boite(ox + 11, y0, zf + 1, ox + 22, y0, zf + 4, "smooth_stone")
    v.volee(ox + 11, 1, zf + 6, "north", 2, "stone_brick_stairs", 12)
    for x in (11, 14, 19, 22):
        b.colonne(ox + x, zf + 4, y0 + 1, y1 - 1, P["colonne"], P["cadre"])
    v.boite(ox + 11, y1, zf + 1, ox + 22, y1, zf + 4, P["cadre"])
    for x in range(10, 24):
        v.pose(ox + x, y1, zf + 5, avec(P["corniche"], facing="north", half="top"))
    for z in range(zf + 1, zf + 5):
        v.pose(ox + 10, y1, z, avec(P["corniche"], facing="east", half="top"))
        v.pose(ox + 23, y1, z, avec(P["corniche"], facing="west", half="top"))
    v.vide(ox + 11, y1 + 1, zf + 1, ox + 22, y1 + 3, zf + 4)
    for x in range(11, 23):
        q = dict(south="true")
        if x == 11:
            q["west"] = "true"
        if x == 22:
            q["east"] = "true"
        v.pose(ox + x, y1 + 1, zf + 4, avec("d:garde_corps", **q))
    for z in range(zf + 1, zf + 4):
        v.pose(ox + 11, y1 + 1, z, "d:garde_corps[west=true]")
        v.pose(ox + 22, y1 + 1, z, "d:garde_corps[east=true]")
    for x in (15, 18):
        v.pose(ox + x, y0 + 3, zf + 1, "d:lanterne_fer[facing=south,pose=mur]")
    b.fondations(r)
    b.user(y0 + 1, y2 - 1, 0.07)
    # lampes
    for x, z in ((6, 11), (27, 11), (3, 4), (29, 4), (16, 10), (16, 17)):
        v.pose(ox + x, y0 + 4, oz + z, "d:lampe_suspendue[taille=moyen]")
    for x, z in ((6, 6), (27, 10), (27, 3), (17, 12), (16, 18)):
        v.pose(ox + x, y1 + 4, oz + z, "d:lampe_suspendue[taille=moyen]")
    v.entree(ox + 16, v.p - 2, "south", 1)
    b.finir(total=32, niveau=2)
