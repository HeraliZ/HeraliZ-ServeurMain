"""Loisirs et petits services : théâtre à l'italienne (foyer, parterre, balcon, scène à cintres, loges), laverie automatique, stade de quartier (tribune couverte, vestiaires, piste)."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _ville import *  # noqa: E402,F401,F403

LEG = {
    "g": "comptoir_accueil", "C": "=d:comptoir_caisse", "q": "=d:siege_gare", "p": "plante_morte", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1", "V": "casiers_ecole", "v": "casiers_ecole_ouverts",
    "Z": "l:t1_vestiaire", "m": "cuisine_meuble_bas + miroir_mural@1", "c": "chaise_bois", "z": "chaise_bois_renversee", "P": "", "r": "portant_vetements", "R": "l:t2_portant_vetements", "n": "mannequin", "a": "etagere_archives",
    "A": "etagere_archives_penchee", "u": "etagere_archives_tombee", "k": "papiers_au_sol", "j": "bureau_travail", "K": "classeur_metal", "x": "", "F": "fauteuil_use", "T": "table_basse", "J": "canape_use", "M": "l:t1_matelas",
    "S": "l:t2_sac_sport", "Q": "l:t1_tas_vetements", "e": "l:t1_fut_brule", "L": "l:t1_lave_linge", "1": "machine_a_laver", "W": "l:t1_panier_linge", "w": "cartons_eventres", "E": "l:t1_etagere_garage",
    "y": "douche", "b": "siege_gare", "3": "l:t2_trousse_secours", "4": "l:t3_brancard", "5": "l:t3_sac_secours", "6": "l:t2_malle", "X": "l:t1_distributeur_snacks", "N": "table_cuisine", "H": "chaise_bois",
    "7": "l:t2_etagere_vetements", "8": "l:t2_etagere_vetements_penchee", "9": "l:t2_etagere_vetements_tombee", "0": "l:t2_armoire",
}
LEG = {k: e for k, e in LEG.items() if e and k not in "Px"}
THEATRE = """
##############################
#77.88.99+..........+r.R.r.n.#
h......99+..........+.......nh
h........+..........+....*...h
#..*.....d..........d.......6#
#7....6..+..........+Q..9900.#
#++++++d++..........++d+99++++
#m.m.m...+..........+.....a.a#
hc.z.c...d..........d..*...u.h
h..*.....+..........+......u.h
#J.J..k..+..........+A..AA...#
#+++++++++..........++++++++++
#............................#
#............................#
#............................#
#............................#
#............................#
#............................#
#............................#
#............................#
#............................#
#............................#
#............................#
#............................#
#............................#
#............................#
#+++++++++++dd++dd++++++++++++
#t.l+....................+KjjK
#...d..p........*.....p..d.c.#
#t.l+...*..............*.+..k#
#++++....................+++++
o....qq................qq....o
o............................o
o....p......gCgg.......p.....o
#............................#
#OOOO##OOO##DDDDDD##OOO##OOOO#
"""


@batiment("ville_theatre", "public", (36, 32, 46), niveau=2, zones=("tcherno",), cave=3, unique=True,
          note="théâtre : péristyle et fronton au sud, foyer, parterre et balcon, scène à cintres, loges et magasin de costumes ; décor abandonné en pleine représentation")
def theatre(v, alea, o):
    b = Ville(v, o.get("palette", ("creme_blanc", "pierre_beige", "sable_blanc")[int(alea.integers(3))]), 3, 4)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(porte="dark_oak_door", porte_int="dark_oak_door", sol="d:parquet_sombre", dedans="d:enduit_sable", cloison="d:enduit_sable")
    X, Z = (lambda x: ox + x), (lambda z: oz + z)
    N = b.etage(THEATRE, 0, 11, LEG, bas=1, bande=P["bas"], lampe="d:lampe_suspendue")
    # petites pièces : plafond à 5 (le reste est tout en hauteur)
    for x0, z0, x1, z1 in ((1, 1, 8, 10), (21, 1, 28, 10), (1, 27, 28, 34)):
        v.boite(X(x0), 5, Z(z0), X(x1), 5, Z(z1), "spruce_planks")
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                if N["g"][z][x] == "*":
                    v.pose(X(x), 11, Z(z), "air")
                    v.pose(X(x), 4, Z(z), "d:lampe_suspendue[taille=moyen]")
    b.sol(1, 27, 3, 29, 0, "d:carrelage_blanc")
    b.sol(5, 27, 24, 34, 0, "c:damier_marbre")
    # scène : plateau à 1,50 m, rideaux rouges, décor peint, passerelle des cintres
    v.boite(X(10), 0, Z(1), X(19), 1, Z(11), "dark_oak_planks")
    v.boite(X(8), 0, Z(12), X(21), 1, Z(13), "dark_oak_planks")
    for x in range(8, 22):
        v.pose(X(x), 2, Z(12), "air")
    for x in range(1, 29):                                           # mur de scène et cadre
        for y in range(1, 12):
            if not (9 <= x <= 20 and y <= 8):
                v.pose(X(x), y, Z(11), "d:enduit_sable" if y < 9 or not 8 <= x <= 21 else P["cadre"])
    for y in range(2, 9):
        v.pose(X(8), y, Z(11), P["colonne"])
        v.pose(X(21), y, Z(11), P["colonne"])
        for x in (9, 10, 19, 20):
            v.pose(X(x), y, Z(11), "red_wool")
        if y > 6:
            for x in range(11, 19):
                v.pose(X(x), y, Z(11), "red_wool")
    for z in (4, 8):                                                 # portes de côté : marches vers le plateau
        for x, f in ((9, "east"), (20, "west")):
            pass
    for z0 in range(2, 10, 3):
        for x in (10, 19):
            v.boite(X(x), 2, Z(z0), X(x), 8, Z(z0 + 1), "red_wool")
    for x in range(11, 19):
        for y in range(2, 8):
            v.pose(X(x), y, Z(1), "blue_wool" if y > 4 else "d:mur_prison_bas" if (x + y) % 5 else "blue_wool")
    v.meuble(X(13), 2, Z(4), "table_cuisine", "south")
    v.meuble(X(12), 2, Z(4), "chaise_bois_renversee", "south")
    v.meuble(X(16), 2, Z(4), "chaise_bois", "west")
    v.conteneur(X(17), 2, Z(7), "t2_malle", "south")
    v.conteneur(X(12), 2, Z(8), "t2_valises_anciennes", "south")
    v.boite(X(10), 10, Z(4), X(19), 10, Z(5), "dark_oak_slab[type=bottom]")
    # couloirs latéraux de plain-pied avec les loges : deux marches vers le plateau
    for x, dx in ((8, 1), (21, -1)):
        pass
    for z in (4, 8):
        v.pose(X(9), 0, Z(z), "dark_oak_planks")
        v.pose(X(20), 0, Z(z), "dark_oak_planks")
        v.pose(X(8), 1, Z(z), "air")
        for x, f in ((10, "east"), (19, "west")):
            v.pose(X(x), 1, Z(z), "dark_oak_stairs[facing=%s,half=bottom]" % f)
            for y in (2, 3, 4):
                v.pose(X(x), y, Z(z), "air")
    # escaliers de la salle vers la scène
    for x in (8, 21):
        v.pose(X(x), 1, Z(14), "dark_oak_stairs[facing=north,half=bottom]")
    # parterre : rangées de fauteuils rouges en pente douce, allée centrale
    for z in range(14, 26):
        for x in range(1, 29):
            v.pose(X(x), 0, Z(z), "red_wool" if x in (1, 2, 14, 15, 27, 28) else "d:parquet_sombre")
        if z >= 16 and z % 2 == 0 and z < 25:
            for x in range(3, 27):
                if x not in (14, 15) and alea.random() > 0.08:
                    v.pose(X(x), 1, Z(z), "red_nether_brick_stairs[facing=south,half=bottom]")
    # balcon en U sur colonnes
    v.boite(X(1), 6, Z(20), X(28), 6, Z(25), "dark_oak_planks")
    for x0, x1 in ((1, 4), (25, 28)):
        v.boite(X(x0), 6, Z(14), X(x1), 6, Z(20), "dark_oak_planks")
    for x in range(5, 25):
        v.pose(X(x), 7, Z(20), P["dalle"] + "[type=bottom]")
    for z in range(14, 21):
        for x in (4, 25):
            v.pose(X(x), 7, Z(z), P["dalle"] + "[type=bottom]")
    for z in (22, 24):
        for x in range(3, 27):
            if x not in (14, 15) and alea.random() > 0.1:
                v.pose(X(x), 7, Z(z), "red_nether_brick_stairs[facing=south,half=bottom]")
    for x, z in ((4, 14), (4, 17), (4, 20), (9, 20), (20, 20), (25, 20), (25, 17), (25, 14)):
        b.colonne(X(x), Z(z), 1, 5, P["colonne"])
    # montée au balcon : volée droite dans le foyer, au-dessus des toilettes ; étage du foyer
    v.volee(X(6), 1, Z(33), "north", 5, "dark_oak_stairs", 2, sous="dark_oak_planks")
    for x in (6, 7):
        for z in range(29, 34):
            v.pose(X(x), 5, Z(z), "air") if z > 29 else None
    v.volee(X(6), 1, Z(33), "north", 5, "dark_oak_stairs", 2, sous="dark_oak_planks")
    for z in range(30, 34):
        v.pose(X(5), 6, Z(z), "d:garde_corps[east=true]")
        v.pose(X(8), 6, Z(z), "d:garde_corps[west=true]")
    v.boite(X(14), 7, Z(26), X(15), 9, Z(26), "air")
    v.pose(X(14), 6, Z(26), "dark_oak_planks")
    v.pose(X(15), 6, Z(26), "dark_oak_planks")
    for x in (14, 15):
        v.pose(X(x), 6, Z(27), "dark_oak_stairs[facing=north,half=bottom]")
    for z in range(27, 35):                                          # murs de l'étage du foyer dégagés (grande salle)
        for x in range(1, 29):
            for y in range(6, 12):
                if N["g"][z][x] in "+d":
                    v.pose(X(x), y, Z(z), "air")
    for x, n, f in ((2, "t2_etagere_archives", "south"), (4, "t2_etagere_archives_penchee", "south"), (22, "t2_etagere_vetements", "south"), (25, "t2_etagere_vetements_penchee", "south")):
        v.conteneur(X(x), 6, Z(27), n, f)
    v.conteneur(X(26), 6, Z(32), "t1_matelas", "west")
    v.conteneur(X(24), 6, Z(33), "t2_sac_randonnee", "north")
    v.meuble(X(12), 6, Z(33), "canape_use", "north")
    v.meuble(X(18), 6, Z(33), "canape_use", "north")
    # grandes fenêtres de l'étage du foyer
    for x in (2, 3, 7, 8, 9, 13, 14, 15, 16, 20, 21, 22, 26, 27):
        for y in range(7, 11):
            v.pose(X(x), y, Z(36), "air")
            v.pose(X(x), y, Z(35), "glass_pane" if alea.random() > 0.1 else "air")
    # salle éclairée : plafond de plâtre à caisson, grand lustre, appliques, rampe de scène
    for z in range(12, 26):
        for x in range(1, 29):
            v.pose(X(x), 12, Z(z), "dark_oak_planks" if 9 <= x <= 20 and z in (15, 22) or x in (9, 20) and 15 <= z <= 22 else "d:enduit_blanc")
    v.pose(X(14), 11, Z(18), "c:lustre[lit=true]")
    for z in (15, 18):
        v.pose(X(1), 4, Z(z), "c:applique_laiton[facing=east,lit=%s]" % ("true" if z == 15 else "false"))
        v.pose(X(28), 4, Z(z), "c:applique_laiton[facing=west,lit=true]")
        v.pose(X(1), 9, Z(z), "c:applique_laiton[facing=east,lit=true]")
        v.pose(X(28), 9, Z(z), "c:applique_laiton[facing=west,lit=%s]" % ("true" if z == 18 else "false"))
    for x in (7, 22):
        v.pose(X(x), 4, Z(25), "c:applique_laiton[facing=north,lit=true]")
    for x in (10, 19):
        v.pose(X(x), 2, Z(13), "d:projecteur[facing=north,pose=sol]")
    v.pose(X(14), 9, Z(5), "d:lampe_suspendue[taille=grand]")
    v.pose(X(15), 11, Z(31), "c:lustre[lit=true]")
    # toits : cage de scène plus haute, ardoise sur la salle
    b.terrasse(N, 12, "smooth_stone", 1, P["dalle"], P["mur"])
    v.boite(X(7), 12, Z(0), X(22), 19, Z(12), P["mur"])
    v.vide(X(8), 12, Z(1), X(21), 18, Z(11))
    for x in range(6, 24):
        for z, f in ((-1, "south"), (13, "north")):
            v.pose(X(x), 19, Z(z), avec(P["corniche"], facing=f, half="top"))
    for z in range(0, 13):
        for x, f in ((6, "east"), (23, "west")):
            v.pose(X(x), 19, Z(z), avec(P["corniche"], facing=f, half="top"))
    v.boite(X(7), 20, Z(0), X(22), 20, Z(12), avec(P["toit_dalle"], type="bottom"))
    m = np.zeros((v.p, v.l), bool)
    m[Z(14):Z(35), X(0):X(30)] = True
    b.croupes(m, 13, 4, dessus=P["toit_plein"])
    # péristyle : six colonnes, fronton
    zf = Z(36)
    v.boite(X(5), 0, zf + 1, X(24), 0, zf + 4, "smooth_stone")
    for x in (5, 9, 12, 17, 20, 24):
        b.colonne(X(x), zf + 3, 1, 9, "quartz_pillar", P["cadre"], P["cadre"])
    v.boite(X(5), 10, zf + 1, X(24), 11, zf + 3, P["cadre"])
    v.toit_pentes(X(5), zf + 1, X(24), zf + 3, 12, P["toit"], "z", P["cadre"], debord=0, faitage=avec(P["toit_dalle"], type="bottom"), pente=0.5)
    b.chainage(N, 2, 11)
    b.pilastres(N, 1, 11)
    b.fondations(N)
    b.user(2, 11, 0.04)
    v.entree(X(14), zf + 5, "south", 1)
    import _degats as DG
    DG.trou_toit(v, X(21), Z(18), rayon=3.6, percer=2)                           # le toit a cédé au-dessus du parterre : le jour tombe sur les fauteuils
    b.finir(total=30, niveau=2)


STA = {
    "v": "casiers_ecole", "V": "l:t2_casiers_ecole_ouverts", "q": "=d:siege_gare", "y": "douche", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1", "K": "classeur_metal", "k": "classeur_ouvert", "j": "bureau_travail",
    "c": "chaise_bureau", "T": "table_basse", "F": "fauteuil_use", "w": "cartons_eventres", "S": "l:t2_sac_sport", "a": "armoire_pharmacie", "A": "l:soins2_etagere_medicale_penchee", "b": "lit_hopital", "e": "chariot_soins_renverse",
    "g": "comptoir_accueil", "C": "=d:comptoir_caisse", "X": "l:t1_distributeur_snacks", "p": "plante_morte", "E": "etagere_garage", "u": "etagere_garage_tombee", "s_": "", "n": "=d:barriere_file_attente", "r": "l:t2_etagere_vetements_penchee",
    "3": "l:t3_brancard", "5": "l:t3_sac_secours", "W": "l:t1_chariot_menage", "f": "=d:tableau_blanc", "z": "chaise_bureau_renversee", "J": "=d:jonchee[taille=grand]", "m": "=d:sac_frappe",
}
del STA["s_"], STA["m"], STA["f"]
_G = """
...................
.*.......*.......*.
+++d++++++++++d++++
vvv.vvvv+y.y.+....K
........d....+.jj.k
qqq.qqq.+y.y.+..c..
........+....+.....
v..*...v+.*..+..*.w
v.qqq..v+t.t.+T.F..
vVv.S.vv+.l.l+...W.
"""
_D = """
...................
.*.......*.......*.
++d++++++d+++++++++
a....+vvv.vvvv+y.y.
a...A+........d....
..b..+qqq.qqq.+y.y.
..b..+........+....
..*..+v..*...v+.*..
j....+v.qqq..V+.t.t
jc.5e+v.Sv.vvv+l.l.
"""
_H = ["......", "..*...", "......", "......", "......", ".*..*.", "......", "gC..gg", "p....X", "......"]


def _tribune():
    g, d = _G.strip("\n").split("\n"), _D.strip("\n").split("\n")
    r = ["#" * 22 + "...." + "#" * 22]
    for i in range(10):
        m = "_" if i < 2 else "+"
        r.append("#" + g[i] + m + _H[i] + m + d[i] + "#")
    return "\n".join(r + ["##hh##hh###hh###oo###" + "#DDDD#" + "###oo###hh##hh###hh##"])


@batiment("ville_stade", "public", (64, 24, 58), niveau=2, zones=("tcherno", "belcourt"), cave=3, unique=True,
          note="stade de quartier : tribune couverte au sud (vestiaires, douches, infirmerie, bureau dessous), pelouse et piste au nord ; un camp d'accueil abandonné occupe une moitié du terrain. Grand emplacement plat de 64 x 58")
def stade(v, alea, o):
    b = Ville(v, o.get("palette", ("brique_blanc", "beton", "creme_gris")[int(alea.integers(3))]), 8, 42)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(porte="acacia_door", porte_int="birch_door", sol="smooth_stone", dedans="d:enduit_blanc", cloison="d:enduit_blanc", lampe="c:neon_plafond")
    # terrain : pelouse, piste de cendrée, lignes à la chaux
    cx, cz = 31.5, 17.0
    herbe = v.taches((60, 64), 0.22, 3.0)
    for z in range(1, 42):
        for x in range(1, 63):
            v.pose(x, 0, z, "grass_block[snowy=false]")
            dx, dz = max(0, abs(x - cx) - 15.5), abs(z - cz)
            q = max((dx * dx + dz * dz) ** 0.5, dz)
            if 11.5 <= q < 15.6:
                v.pose(x, 0, z, "coarse_dirt" if herbe[z, x] else "packed_mud")
            elif 15.6 <= q < 16.3 and z < 34:
                v.pose(x, 0, z, "smooth_stone")
    def ligne(x0, z0, x1, z1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                if alea.random() > 0.3:
                    v.pose(x, 0, z, "snow_block")
    xa, xb, za, zb = 13, 50, 7, 27
    for q in ((xa, za, xb, za), (xa, zb, xb, zb), (xa, za, xa, zb), (xb, za, xb, zb), (31, za, 31, zb), (xa, 12, xa + 5, 12), (xa, 22, xa + 5, 22), (xa + 5, 12, xa + 5, 22), (xb - 5, 12, xb, 12), (xb - 5, 22, xb, 22), (xb - 5, 12, xb - 5, 22)):
        ligne(*q)
    for i in range(64):
        t = i / 64 * 6.283
        ligne(int(round(31 + 4 * np.cos(t))), int(round(17 + 4 * np.sin(t))), int(round(31 + 4 * np.cos(t))), int(round(17 + 4 * np.sin(t))))
    # buts : l'un debout, l'autre couché
    for z in (14, 20):
        v.boite(xa, 1, z, xa, 3, z, "birch_fence")
    v.boite(xa, 4, 14, xa, 4, 20, "birch_slab[type=bottom]")
    for z in range(14, 21):
        if alea.random() > 0.25:
            v.pose(xa - 1, 1, z, "iron_bars")
        if alea.random() > 0.4:
            v.pose(xa - 1, 2, z, "iron_bars")
    for z in range(14, 21):
        v.pose(xb + 2, 1, z, "birch_fence")
    # gradins : huit rangs, bancs de bois sur béton
    y0 = 34
    for i in range(8):
        for z in (y0 + 2 * i, y0 + 2 * i + 1):
            for x in range(8, 56):
                for y in range(0, i + 2):
                    if z < 42 or y == i + 1:
                        v.pose(x, y, z, "smooth_stone")
    N = b.etage(_tribune(), 0, 4, STA, bas=1, bande=P["cadre"], plafond="smooth_stone", dessous=0)
    for z in range(42, 53):
        for x in range(8, 56):
            i = min(7, (z - y0) // 2)
            for y in range(6, i + 1):
                v.pose(x, y, z, "smooth_stone")
            v.pose(x, i + 1, z, "smooth_stone")
    b.sol(1, 4, 8, 10, 0, "d:carrelage_blanc")
    b.sol(10, 4, 13, 10, 0, "d:carrelage_blanc")
    b.sol(28, 4, 32, 10, 0, "d:linoleum_vert")
    b.sol(34, 4, 46, 10, 0, "d:carrelage_blanc")
    allees = (13, 22, 41, 50)
    for i in range(8):
        for x in range(8, 56):
            z = y0 + 2 * i + 1
            if x in allees or x + 1 in allees:
                if i < 7:
                    v.pose(x, i + 2, z, "stone_brick_stairs[facing=south,half=bottom]")
            elif not (28 <= x <= 35 and i < 4) and alea.random() > 0.07 and i < 7:
                v.pose(x, i + 2, z, "spruce_slab[type=bottom]")
    for x in range(8, 56):                                           # montée depuis la piste, garde-corps du premier rang
        if x in allees or x + 1 in allees:
            v.pose(x, 1, y0 - 1, "stone_brick_stairs[facing=south,half=bottom]")
        elif not 29 <= x <= 34:
            v.pose(x, 2, y0, "d:garde_corps[north=true]")
    # tunnel des joueurs : du hall à la pelouse, à ciel ouvert sous les trois premiers rangs
    for z in range(y0 - 1, 43):
        for x in (30, 31, 32, 33):
            for y in range(1, 4):
                v.pose(x, y, z, "air")
            v.pose(x, 0, z, "smooth_stone")
            if z < y0 + 6:
                for y in range(4, 7):
                    v.pose(x, y, z, "air")
        for x in (29, 34):
            i = (z - y0) // 2
            if z >= y0:
                for y in range(1, max(4, i + 2)):
                    if y <= i + 1 or z >= y0 + 4:
                        v.pose(x, y, z, P["bas"])
                if z < y0 + 6:
                    v.pose(x, i + 2, z, "d:garde_corps[%s=true]" % ("east" if x == 29 else "west"))
    for x in range(29, 35):
        v.pose(x, 5, y0 + 6, "d:garde_corps[north=true]")
    # murs du fond et des côtés, travées ouvertes en haut
    for x in range(7, 57):
        for y in range(6, 15):
            q = (x - 7) % 7
            v.pose(x, y, 54, P["cadre"] if y in (6, 14) else P["angle"] if q == 0 else "air" if y in (10, 11, 12) and 1 <= q <= 6 else P["mur"])
            if y in (10,) and 1 <= q <= 6:
                v.pose(x, y, 54, "d:garde_corps[south=true]")
    for x in (7, 56):
        for z in range(y0, 54):
            i = min(7, (z - y0) // 2)
            for y in range(0, i + 4):
                v.pose(x, y, z, P["bas"] if y < 2 else P["mur"])
            v.pose(x, i + 4, z, avec(P["dalle"], type="bottom"))
    # toit de tôle en légère pente, poteaux et consoles
    k = 0
    for z in range(54, 36, -1):
        h2 = 28 + (54 - z) // 3
        for x in range(7, 57):
            v.pose(x, h2 // 2 + 1, z, avec("d:tole_grise_dalle", type="top" if h2 % 2 else "bottom"))
        for x in range(10, 57, 9):
            if v.libre(x, h2 // 2, z):
                v.pose(x, h2 // 2, z, "polished_deepslate" if z > 40 else "polished_deepslate_slab[type=top]")
    for x in range(10, 57, 9):
        v.boite(x, 9, 51, x, 14, 51, "polished_deepslate")
        for i in range(4):
            v.pose(x, 11 + i, 50 - i, "polished_deepslate_stairs[facing=south,half=top]")
    # entrée sur la rue
    v.boite(26, 0, 55, 37, 0, 57, "smooth_stone")
    for x in (27, 36):
        b.colonne(x, 56, 1, 4, P["colonne"])
    v.boite(26, 5, 55, 37, 5, 57, P["cadre"])
    b.enseigne("STADE", 14, 8, 13, "snow_block", "d:beton_peint_vert")
    # clôture : mur bas à pilastres, deux brèches, grand portail à l'ouest
    for x in range(0, 64):
        for z in (0, 55):
            if 7 <= x <= 56 and z == 55:
                continue
            _mur(v, P, x, z, x % 7 == 0)
    for z in range(1, 55):
        for x in (0, 63):
            _mur(v, P, x, z, z % 7 == 0)
    for z in range(36, 41):
        for y in range(1, 4):
            v.pose(0, y, z, "air")
        v.pose(0, 0, z, "smooth_stone")
    v.pose(0, 1, 36, "d:barrage_routier[facing=west]")
    for bx, bz, r in ((44, 0, 4), (63, 12, 3), (0, 10, 2)):          # murs écroulés
        for q in range(-r, r + 1):
            x, z = (bx + q, bz) if bz == 0 else (bx, bz + q)
            for y in range(1 + abs(q) // 2, 4):
                v.pose(x, y, z, "air")
    for x in list(range(1, 7)) + list(range(57, 63)):
        for z in range(42, 55):
            v.pose(x, 0, z, "gravel" if herbe[z, x] else "coarse_dirt" if (x + z) % 7 == 0 else "grass_block[snowy=false]")
    # pylônes d'éclairage
    for x, z, f in ((3, 3, "south"), (60, 3, "south"), (3, 33, "north"), (60, 33, "north")):
        v.boite(x, 0, z, x, 16, z, "d:treillis_acier")
        for a in (-1, 0, 1):
            v.pose(x + a, 17, z, "polished_deepslate")
            v.pose(x + a, 17, z + (1 if f == "south" else -1), "d:projecteur[facing=%s,pose=mur]" % f)
    # tableau d'affichage
    for x in (22, 41):
        v.boite(x, 1, 2, x, 3, 2, "polished_deepslate")
    v.boite(20, 4, 1, 43, 10, 2, "polished_deepslate")
    b.enseigne("2 - 1", 15, 5, -40, "snow_block", None)
    camp(v, b, alea)
    b.fondations(N)
    v.entree(31, 57, "south", 1)
    v.entree(0, 38, "west", 1, principale=False)
    b.finir(total=34, niveau=3)


def _mur(v, P, x, z, pilier):
    v.pose(x, 0, z, P["bas"])
    for y in (1, 2):
        v.pose(x, y, z, P["cadre"] if pilier else P["mur"])
    v.pose(x, 3, z, P["cadre"] if pilier else avec(P["dalle"], type="bottom"))
    if pilier:
        v.pose(x, 4, z, avec(P["dalle"], type="bottom"))


def camp(v, b, alea):
    """Camp d'accueil monté sur la pelouse : deux grandes tentes, lits de camp, tri des blessés, barrières."""
    for x0, z0, plein in ((35, 8, True), (35, 19, False)):
        x1, z1 = x0 + 11, z0 + 6
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                v.pose(x, 0, z, "d:tole_larmee" if 0 < z - z0 < 6 and 0 < x - x0 < 11 and alea.random() > 0.15 else "coarse_dirt")
            if not plein and x > x0 + 6:
                continue
            for k in range(4):                                       # toile à deux pans
                for z, f in ((z0 + k, "south"), (z1 - k, "north")):
                    v.pose(x, 3 + k if k < 3 else 5, z, "d:bache_kaki_escalier[facing=%s,half=bottom]" % f if k < 3 else "d:bache_kaki_dalle[type=top]")
            for z in (z0, z1):
                for y in (1, 2):
                    v.pose(x, y, z, "d:bache_kaki" if alea.random() > 0.1 else "air")
        for z in range(z0 + 1, z1):                                  # pignons ouverts au milieu
            for x in (x0, x1 if plein else x0 + 6):
                for y in range(1, 3 + min(z - z0, z1 - z, 2)):
                    if abs(z - z0 - 3) > 1:
                        v.pose(x, y, z, "d:bache_kaki")
        for i in range(4 if plein else 2):
            for z, f in ((z0 + 1, "south"), (z1 - 1, "north")):
                x = x0 + 2 + 2 * i
                if v.libre(x, 1, z):
                    v.meuble(x, 1, z, "lit_camp_militaire", f) if alea.random() < 0.75 else v.meuble(x, 1, z, "pied_perfusion", f)
        for x in (x0 + 3, x0 + 8):
            if plein or x < x0 + 6:
                v.pose(x, 4, z0 + 3, "d:lampe_suspendue[taille=petit]")
    for x, z, n, f in ((44, 9, "soins2_etagere_medicale", "south"), (44, 13, "soins3_cartons_medicaux_eventres", "north"), (43, 9, "soins2_chariot_soins_renverse", "south"), (37, 23, "t3_caisse_securite_civile", "north"),
                       (45, 21, "t3_caisses_militaires_renversees", "west"), (47, 24, "t2_cartons_eventres", "north"), (48, 11, "t3_brancard", "west"), (49, 17, "t3_jerricans_essence", "west"), (33, 15, "t2_tente_igloo", "south"),
                       (28, 9, "t2_sac_randonnee", "south"), (24, 24, "t1_valise_ouverte", "north"), (46, 16, "nourriture3_caisse_nourriture", "south")):
        if v.libre(x, 1, z):
            v.conteneur(x, 1, z, n, f)
    for x, z in ((25, 8), (21, 11)):
        v.meuble(x, 1, z, "tente_igloo", "south")
    for x in range(33, 48):
        if x not in (39, 40, 41) and v.libre(x, 1, 5) and alea.random() > 0.15:
            v.pose(x, 1, 5, "d:barriere_file_attente")
    for x, z in ((50, 30), (12, 29), (44, 31)):
        v.pose(x, 1, z, "d:banc_parc[facing=north]")
