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
                    v.pose(X(x), 1, Z(z), "mangrove_stairs[facing=south,half=bottom]")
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
                v.pose(X(x), 7, Z(z), "mangrove_stairs[facing=south,half=bottom]")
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
    DG.trou_toit(v, X(22), Z(18), rayon=3)                           # le toit a cédé au-dessus du parterre : le jour tombe sur les fauteuils
    b.finir(total=30, niveau=2)
