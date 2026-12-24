"""Vertigny, le vieux centre : l'immeuble art déco à angle arrondi et le siège de la banque avec sa salle des coffres."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vertigny_aides import *  # noqa: E402,F401,F403
from vertigny_aides import _disque  # noqa: E402,F401
from _salles import porte_a_carte, salle  # noqa: E402

SABLE, BLANC, SOMBRE = "red_terracotta", "quartz_bricks", "polished_deepslate"
CAFE = """
..........................
.PEHE.F........BBBBBB.....
...............s.s.s......
..........................
CCCCCCCC..................
.s.s.s.s....tt...tt...tt..
.............c....c...c...
..........................
.tt..tt...tt..tt..rr..tt..
.c....c....c...c......c...
..........................
.tt...tt...tt...tt...tt...
..c...c....c....c....c....
..........................
.....p......p.......p.....
"""
NOTAIRE = """
.BB.BB.#..............#...
.f.....#.aa....aa.....#bb.
.bb....#.c......c.....d.c.
..c....#..............#...
.......d.............p#A..
##d#######__#######d######
...........*.............#
.k.k.k.k.................#
.........................#
######d#####_######d######
A.A.A.A..#......#.........
.........#......#.zz.Z....
A.A.v.A..#.ff...#.h..h....
.........#.TT...#.........
.A.AV....#.....p#.p.......
"""
RADIO = """
#########d#######.........
#.tt..tt....#...#..kk.....
#.cc..cc....#.O.#..TT..p..
#...........i.O.#.........
#...........i...#..f.f....
#....M......i.PP#.........
#...........#c..#...y.y...
#########_####d##..........
..........................
.SS..aa..........bb..bb...
.....x...........c....c...
..................x.......
..........................
"""


@batiment("vertigny_art_deco", "immeuble", (40, 66, 40), niveau=3, zones=ZONE, cave=3, unique=True,
          note="immeuble art déco à angle arrondi, onze niveaux en gradins : brasserie, étude de notaire et dentiste, studio de radio, salon panoramique sous le lanternon")
def vertigny_art_deco(v, alea, o):
    ys, toit = [0, 7, 12, 17, 21, 25, 29, 33, 37, 41, 46], 51
    N = rangs(ys, toit)
    R = (5, 5, 34, 34)
    M0, M1, M2 = masque(v, R, {"se": 10}), masque(v, (7, 7, 32, 32), {"se": 9}), masque(v, (10, 10, 29, 29), {"se": 8})

    def regle(u, n, y, f):
        if y == toit:
            return {0: BLANC, 1: BLANC, -1: "smooth_stone"}              # une seule pierre au bord des toits
        i, k, H = N[y]
        w = (u + 2) % 4
        if i == 0:
            if k == 6:
                return {0: SOMBRE, 1: "polished_deepslate_slab/h"}
            if w == 0 or k == 0:
                return {0: SOMBRE, 1: SOMBRE if w == 0 else None}
            return {-1: "glass"} if f in ("south", "east") and k < 6 else {0: SABLE}
        if w == 0:
            return {0: SABLE, 1: BLANC}
        if k == 0 and i in (9, 10):
            return {0: BLANC, 1: BLANC}
        if w == 2:
            return {0: SOMBRE}
        if k in (0, 1) or k == 4:
            return {0: SOMBRE if k == 0 else SABLE}
        return {0: "glass"}
    carcasse_masque(v, [(0, M0), (41, M1), (46, M2)], ys, toit, regle, sol="smooth_stone")
    dans = lambda x, z: bool(D0[z, x])  # noqa: E731
    D0 = eroder(eroder(M0))
    for z, x in np.argwhere(D0):
        v.pose(int(x), 0, int(z), "polished_granite"); v.pose(int(x), 7, int(z), "d:parquet_sombre"); v.pose(int(x), 12, int(z), "d:parquet_clair")
    # le doublage ne sert que sur les étages meublés : ailleurs la façade est nue
    noy = (13, 7, 25, 14)
    boite(v, noy, 1, 45, "d:enduit_blanc")
    cage(v, 14, 8, ys, "north", 1, "d:enduit_blanc", porte="dark_oak_door")
    gaine(v, 20, 12, ys[:-1], "south", "d:enduit_blanc", cabine=21, sommet=5)
    gaine(v, 23, 12, ys[:-1], "south", "d:enduit_blanc", ouvertes=0.4, sommet=5)
    v.boite(19, 1, 8, 25, 45, 10, "d:enduit_blanc")
    v.boite(18, 1, 8, 18, 45, 14, "d:enduit_blanc")
    I = (7, 7, 32, 32)
    plafonds(v, I, ys, toit, (0, 1, 2), "d:plafond_dalles", noy)
    # brasserie : toute la façade arrondie ; hall de l'immeuble et cuisine derrière
    leg = {"P": "cuisine_plaques", "E": "cuisine_meuble_bas", "H": "cuisine_evier", "F": "l:t2_frigo", "B": "l:t2_casier_vin", "s": "tabouret_bar", "C": "comptoir_accueil>s", "t": "table_bistrot", "c": "chaise_bistrot", "r": "table_renversee", "p": "plante_morte"}
    plan(v, 7, 18, 0, CAFE, leg, h=5, garde=dans)
    v.meuble(27, 1, 8, "bibliotheque", "south"); v.conteneur(31, 1, 8, "t2_vaisselier", "south"); v.conteneur(30, 1, 8, "t2_caisse_bouteilles", "south"); v.conteneur(8, 1, 15, "t1_mini_frigo", "east"); v.conteneur(8, 1, 9, "nourriture3_loot_nourriture_2", "east")
    v.conteneur(9, 1, 8, "t2_congelateur_coffre", "south"); v.meuble(28, 1, 11, "table_metal", "south"); v.meuble(29, 1, 11, "table_metal", "south"); v.conteneur(32, 1, 12, "t1_caisses_biere", "west")
    v.boite(26, 1, 15, 32, 5, 15, "d:lambris_blanc"); v.vide(28, 1, 15, 29, 3, 15); v.boite(7, 1, 16, 12, 5, 16, "d:lambris_blanc"); v.vide(10, 1, 16, 11, 3, 16)
    # portes : la brasserie dans l'arrondi, le hall au nord, l'issue de la cuisine à l'ouest
    for q in range(3):
        a, b = 30 - q, 30 + q
        for (x, z) in ((a, b), (a - 1, b), (a, b - 1)):
            if M0[z, x]:
                v.vide(x, 1, z, x, 3, z)
    v.vide(29, 1, 29, 31, 3, 31); v.entree(32, 32)
    v.vide(17, 1, 5, 17, 2, 6); v.vide(16, 1, 34, 17, 3, 34); v.vide(16, 1, 33, 17, 3, 33); v.porte_double(17, 1, 33, "birch_door", "south", True); v.entree(16, 35, principale=False)
    v.vide(5, 1, 13, 6, 2, 13); v.porte(6, 1, 13, "iron_door", "west", ouverte=True); v.entree(4, 13, "west", principale=False)
    for x, z in ((12, 24), (20, 22), (27, 25)):
        v.pose(x, 5, z, "d:lampe_suspendue")
    # marquise de l'arrondi
    for z, x in np.argwhere(masque(v, (5, 5, 37, 37), {"se": 13}) & ~M0):
        if x > 22 and z > 22 and math.hypot(x - 24, z - 24) < 13.4 and abs(x - z) < 9:
            v.pose(int(x), 6, int(z), avec("polished_deepslate_slab", type="top"))
    # premier : étude de notaire à l'ouest, salle d'attente, dentiste à l'est
    plan(v, 7, 17, 7, NOTAIRE, {"B": "etagere_archives", "f": "fauteuil_use", "b": "bureau_travail", "c": "chaise_bureau", "a": "bureau_metal", "A": "classeur_metal", "k": "chaise_bois", "v": "l:t1_classeur_metal", "V": "l:t3_caisse_preuves",
                                "T": "table_basse", "p": "plante_morte", "z": "paillasse_labo", "Z": "l:t2_trousse_secours", "h": "lampe_operation@2"}, garde=dans, cloison="d:papier_peint_vert")
    plan(v, 7, 7, 7, """
.LL..#
.LL.n#
.....#
.....#
#_####
......
.k..W.
......
""", {"L": "lit_double", "n": "table_chevet", "k": "l:t2_malle", "W": "l:t2_armoire"}, cloison="d:papier_peint_vert")
    plan(v, 26, 7, 7, """
..A.R..
.......
.o..o..
.w..w..
.......
.......
......S
.......
""", {"A": "armoire_pharmacie", "R": "l:soins1_loot_medical_1", "o": "moniteur_medical", "w": "fauteuil_use", "S": "l:t3_trousse_soins"}, cloison="d:carrelage_blanc")
    # deuxième : grand appartement bourgeois
    plan(v, 7, 17, 12, """
..BBB...#..LL.a#.EPHEE.F..
.f......#..LL..#..........
.kk.TT..#.n....d...tt.....
........d......#...tt...v.
.p......#......#.c..c.....
##__#########d###########.
...*.........*......*.....
.CC....V..............W...
###_######d#########d#####
.........#.......#........
.MM.....r#.LL.n..#.z...D..
.........#.LL....#........
.kk..f...#....w..#.....l..
.TT......#.......#........
.........#..q..Q.#........
""", {"B": "bibliotheque", "f": "fauteuil_use", "T": "table_basse", "k": "canape_use", "L": "lit_defait", "n": "table_chevet", "a": "l:t2_armoire", "E": "cuisine_meuble_bas", "P": "cuisine_plaques", "H": "cuisine_evier", "F": "refrigerateur_ouvert", "t": "table_cuisine",
           "v": "l:t2_vaisselier", "c": "chaise_bois", "C": "l:t2_buffet", "V": "l:t2_coffre_bois", "W": "horloge_murale", "M": "meuble_tele", "r": "lampadaire_salon", "w": "l:t2_commode", "z": "toilettes", "D": "douche", "l": "l:t1_lave_linge", "q": "l:t1_table_chevet",
           "Q": "l:t3_housse_fusil", "p": "plante_renversee"}, garde=dans, cloison="d:papier_peint_fleurs")
    # studio de radio au neuvième (retrait), salon panoramique tout en haut
    D1, D2 = eroder(M1), eroder(M2)
    plan(v, 8, 17, 41, RADIO, {"t": "table_cuisine", "c": "chaise_bureau", "M": "l:t4_poste_radio", "O": "baie_serveurs_eteinte", "P": "pupitre_commande_eteint", "k": "canape_use", "T": "table_basse", "p": "plante_morte", "f": "fauteuil_use", "y": "photocopieur", "S": "etagere_archives_penchee",
                               "a": "etagere_archives", "b": "bureau_travail", "x": "papiers_au_sol"}, garde=lambda x, z: bool(D1[z, x]), cloison="d:mur_serveurs")
    v.conteneur(28, 42, 9, "t4_caisse_radio", "south"); v.conteneur(9, 42, 9, "t3_valise_scientifique", "south"); v.conteneur(30, 42, 12, "t2_cartons", "west")
    for z, x in np.argwhere(D2):
        if not (13 <= x <= 25 and z <= 14):
            v.pose(int(x), 46, int(z), "d:parquet_sombre")
    plan(v, 11, 16, 46, """
.tt.tt..tt.tt..tt.
.c...c...c...c....
..................
..................
..................
......P...........
..................
.tt.tt....tt..rr..
.c..c......c......
..................
.p.CCCCCC..S....p.
...s.s.s..........
..................
""", {"t": "table_bistrot", "c": "chaise_bistrot", "P": "l:t2_malle", "r": "table_renversee", "p": "plante_morte", "C": "comptoir_accueil", "S": "l:t2_casier_vin", "s": "tabouret_bar"}, garde=lambda x, z: bool(D2[z, x]), h=4)
    v.conteneur(27, 47, 12, "t4_cantine_officier", "south"); v.conteneur(27, 47, 14, "t3_sac_carabine", "west") if D2[14, 27] else None
    # étages vides
    for i in range(3, 9):
        y = ys[i]
        colonnes(v, [(10, 20), (10, 28), (20, 20), (20, 29), (28, 20)], y + 1, y + 3, "smooth_stone")
        for z, x in np.argwhere(eroder(M0) & ~D0):                   # sans doublage
            if v.nom_de(int(x), y + 1, int(z)).endswith("enduit_blanc") and not (13 <= x <= 25 and z <= 14):
                v.boite(int(x), y + 1, int(z), int(x), y + 3, int(z), "air")
        cloisons(v, (7, 16, 24, 32), y, 3, 3, "d:papier_peint_rayures" if i % 2 else "d:papier_peint_vert")
        semer(v, (7, 16, 27, 31), y, ["table_renversee", "chaise_bois_renversee", "cartons_eventres", "papiers_au_sol", "bibliotheque_renversee"], au_mur=False)
        semer(v, (7, 7, 31, 31), y, [("l:t2_commode", "l:t2_malle", "l:t1_cartons_demenagement", "l:t2_machine_coudre", "l:t2_valises_anciennes", "l:t3_glaciere_gibier")[i - 3], "l:t1_tas_vetements"])
    # terrasses des gradins : la végétation déborde
    for y, m, d in ((41, M0, M1), (46, M1, M2)):
        bord = m & ~eroder(m)
        for z, x in np.argwhere(m & ~d):
            x, z = int(x), int(z)
            if bord[z, x]:
                v.pose(x, y, z, BLANC); v.pose(x, y + 1, z, BLANC)
            else:
                v.pose(x, y, z, "grass_block")
                if alea.random() < 0.5:
                    v.pose(x, y + 1, z, "azalea" if alea.random() < 0.1 else "d:couche_touffe[niveau=1,sol=herbe,plante=%s]" % ("herbe" if alea.random() < 0.5 else "fougere"))
        for x, z in ((14, 32 if y == 41 else 30), (33 if y == 41 else 31, 15), (6 if y == 41 else 8, 20)):
            if (m & ~d)[z, x]:
                petit_arbre(v, x, y + 1, z, 8)
    v.vide(20, 42, 31, 20, 43, 32); v.vide(8, 42, 20, 7, 43, 20); v.vide(20, 47, 28, 20, 48, 29)
    # lanternon : douze colonnes et une flèche
    ML = masque(v, (14, 14, 25, 25), {"se": 5, "so": 5, "ne": 5, "no": 5})
    MC = ML & ~eroder(ML)
    for u, (x, z, f) in enumerate(contour(ML)):
        v.boite(x, 52, z, x, 57, z, BLANC if u % 3 == 0 else "glass")
        v.pose(x, 58, z, SOMBRE); v.pose(x, 52, z, BLANC)
    for z, x in np.argwhere(eroder(ML)):
        v.vide(int(x), 52, int(z), int(x), 57, int(z)); v.pose(int(x), 58, int(z), SOMBRE)
    for k in range(59, 65):
        r = max(0, (64 - k) // 2)
        v.boite(19 - r, k, 19 - r, 20 + r, k, 20 + r, SOMBRE)
    v.boite(18, 46, 8, 18, 46, 8, "smooth_stone")
    for k in range(47, 52):                                          # échelle de service vers le lanternon
        v.pose(12, k, 12, avec("ladder", facing="south")) if v.lire(12, k, 11) > 1 else None
    v.vide(12, 51, 12, 12, 53, 12)
    v.vide(19, 52, 14, 20, 53, 14); v.conteneur(19, 52, 23, "t4_caisse_munitions_bois", "north"); v.conteneur(21, 52, 22, "t5_poste_observation", "west")
    prairie(v, 11, 11, 28, 28, 51, 0.5)
    # dégâts : brèche au sud-ouest du quatrième au sixième, plancher effondré
    plancher_effondre(v, 8, 24, 15, 28, ys[5], "east", vegetal=0.6)
    plancher_effondre(v, 8, 24, 15, 28, ys[6], "west", vegetal=0.6)
    mur_ouvert(v, 11, ys[5] + 1, 34, "south", 9, 7, vegetal=0.5, gravats=False)
    vitres_cassees(v, 4, 8, 4, 35, 50, 35, 0.15, 2.2)
    lierre(v, ["south", "east"], 0.24, y0=1, y1=50, epais=0.5); lierre(v, ["north", "west"], 0.42, y0=1, y1=45, epais=0.5)
    verdure(v, 5, 7, 5, 34, 45, 34, 0.22, portee=2)
    fenetres_boisees(v, (5, 5, 34, 34), ys[1:8], 3)
    breches(v, o)


@batiment("vertigny_banque", "immeuble", (40, 56, 42), niveau=4, zones=ZONE, cave=10, unique=True,
          note="siège de banque : grand hall à colonnes et guichets, bureaux du change, salle du conseil, sous-sol avec sas et salle des coffres derrière une porte à carte bleue")
def vertigny_banque(v, alea, o):
    R = X0, Z0, X1, Z1 = (5, 4, 34, 31)                              # pièces de x 7 à 32 et z 6 à 29
    ys, toit = [0, 9, 14, 19, 23, 27, 31, 35], 40
    N = rangs(ys, toit)
    PIERRE, FUT, NOIR = "quartz_block", "quartz_pillar", "polished_deepslate"

    def regle(u, n, y, c):
        if y == toit:
            return {0: PIERRE, 1: "quartz_stairs/t", -1: "smooth_stone"}
        i, k, H = N[y]
        w = (u - 1) % 4 if c in "ns" else (u - 1) % 4
        if i == 0:
            if k == 8:
                return {0: PIERRE, 1: "quartz_stairs/t", -1: "d:lambris_blanc"}
            if k and c != "s" and w in (2, 3) and 3 <= k <= 6 and 2 < u < n - 3:
                return {-1: "black_stained_glass" if c == "n" else "glass"}      # au nord, le noyau des escaliers est juste derrière
            if c == "s" and 2 < u < n - 3 and w and 1 <= k <= 7:
                return {-1: "glass"} if k < 7 else {0: PIERRE, -1: "d:lambris_blanc"}
            return {0: PIERRE if k > 1 else "stone_bricks", -1: "d:lambris_blanc" if k else None}
        if k == 0 and i in (1, 7):
            return {0: PIERRE, 1: "quartz_slab/h"}
        if w == 0 or u in (0, 1, n - 2, n - 1):
            return {0: PIERRE, 1: PIERRE if w == 0 and 1 < i < 7 else None, -1: "d:enduit_blanc" if k else None}
        if k == 0:
            return {0: NOIR}
        return {-1: "black_stained_glass"} if k < 4 else {0: PIERRE, -1: "d:enduit_blanc"}
    carcasse(v, R, ys, toit, regle, sol="smooth_stone")
    I = (7, 6, 32, 29)
    v.boite(7, 0, 6, 32, 0, 29, "polished_diorite")
    for z in range(16, 30, 4):                                       # tapis de marbre sombre
        v.boite(9, 0, z, 30, 0, z, NOIR)
    for y, e in ((9, "d:parquet_sombre"), (14, "d:moquette_grise"), (35, "d:moquette_grise")):
        v.boite(7, y, 6, 32, y, 29, e)
    noy = (15, 6, 26, 12)
    boite(v, noy, 1, toit, "d:lambris_blanc")
    cage(v, 16, 7, [9] + ys[2:] + [toit], "north", 1, "d:enduit_blanc", porte="dark_oak_door")
    gaine(v, 22, 10, ys, "south", "d:enduit_blanc", cabine=14, sommet=5)
    gaine(v, 25, 10, ys, "south", "d:enduit_blanc", ouvertes=0.4, sommet=5)
    v.boite(20, 1, 7, 26, toit, 8, "d:enduit_blanc")
    plafonds(v, I, ys, toit, (1, 2, 7), "d:plafond_dalles", noy)
    # portique : perron, six colonnes, fronton
    v.boite(X0, 0, 32, X1, 0, 36, "stone_bricks")
    for x in (7, 12, 17, 22, 27, 32):
        v.boite(x, 1, 35, x, 8, 35, FUT); v.pose(x, 1, 35, PIERRE); v.pose(x, 8, 35, PIERRE)
    v.boite(X0, 9, 32, X1, 10, 36, PIERRE); v.boite(X0, 9, 32, X1, 9, 35, "smooth_quartz")
    for k in range(0, 5):                                            # fronton
        v.boite(X0 + 3 * k, 11 + k, 36, X1 - 3 * k, 11 + k, 36, PIERRE)
    prairie(v, X0 + 1, 32, X1 - 1, 35, 10, 0.6)
    v.vide(17, 1, 29, 22, 4, 31)
    for x in (17, 22):
        v.boite(x, 1, 30, x, 4, 30, NOIR)
    v.porte_double(20, 1, 30, "dark_oak_door", "south", True); v.boite(18, 3, 30, 21, 4, 30, "glass"); v.boite(18, 1, 30, 18, 2, 30, "glass"); v.boite(21, 1, 30, 21, 2, 30, "glass")
    v.porte_double(20, 1, 30, "dark_oak_door", "south", True)
    v.entree(19, 33); v.entree(20, 33, principale=False)
    # grand hall : colonnes intérieures, guichets, bancs ; escalier d'honneur vers la galerie
    for x in (11, 28):
        for z in (15, 21, 27):
            v.boite(x, 1, z, x, 8, z, FUT)
    leg = {"C": "comptoir_accueil>s", "c": "chaise_bureau", "g": "=glass@1", "b": "banc_eglise", "T": "table_bistrot", "p": "plante_morte", "P": "plante_renversee", "D": "distributeur_billets", "a": "distributeur_billets", "s": "l:t2_sacoche", "S": "l:t1_sac_a_main",
           "x": "papiers_au_sol", "k": "l:t1_classeur_metal", "f": "barriere_file_attente", "r": "chaise_bureau_renversee", "v": "l:t2_malle"}
    plan(v, 7, 13, 0, """
..........................
..........................
.p......................p.
..........................
..c..c...c..c..c...r.c....
.CCCCCCCCCCCCCCCCCCCCCCCC.
......x...................
....f.f...........f.f.....
D.........................
D..........S..............
a...bb................bb..
..........x...............
....bb................bb..
...................s......
.p......................P.
...T..................T...
..........................
""", leg, h=8)
    for x in range(8, 32):                                           # vitres des guichets, à moitié brisées
        if x % 5 and alea.random() < 0.6:
            v.pose(x, 2, 18, "glass")
    v.vide(20, 1, 18, 20, 3, 18)                                     # le portillon entre deux guichets
    for x in (13, 26):
        v.pose(x, 7, 22, "d:lampe_suspendue")
    # derrière le hall : bureau du directeur d'agence (ouest), escalier d'honneur (est)
    v.boite(7, 1, 12, 14, 8, 12, "d:lambris_blanc")
    plan(v, 7, 6, 0, """
.BB.k..#
.f..bb.#
....c..#
T......#
k....p.#
.......#
####d###
""", {"B": "bibliotheque", "k": "l:t1_classeur_metal", "f": "fauteuil_use", "b": "bureau_travail", "c": "chaise_bureau", "T": "l:t3_valise_scientifique", "p": "plante_morte"}, h=4, cloison="d:lambris_blanc", porte="dark_oak_door")
    v.boite(7, 5, 6, 14, 8, 12, "d:lambris_blanc"); v.boite(7, 5, 6, 14, 5, 11, "d:plafond_dalles")
    # escalier d'honneur à deux volées dans l'angle nord-est : du hall au premier
    v.boite(27, 1, 6, 27, 8, 11, "d:lambris_blanc")
    v.vide(28, 1, 6, 32, 9, 12)
    for k in range(4):
        v.boite(28, 1 + k, 11 - k, 29, 1 + k, 11 - k, avec("quartz_stairs", facing="north", half="bottom")); v.boite(28, 1, 11 - k, 29, k, 11 - k, PIERRE) if k else None
    v.boite(28, 4, 6, 32, 4, 7, PIERRE)
    for k in range(5):
        v.boite(31, 5 + k, 8 + k, 32, 5 + k, 8 + k, avec("quartz_stairs", facing="south", half="bottom"))
    v.vide(28, 5, 8, 30, 9, 12)
    v.boite(30, 1, 8, 30, 4, 12, "d:lambris_blanc")
    # premier étage : palier de l'escalier, bureaux du change et salle d'attente
    v.boite(28, 9, 13, 32, 9, 13, "d:parquet_sombre")
    plan(v, 7, 13, 9, """
..........................
..................#.......
##d####i_i####d####.......
...#........#......i......
.aa#.k..k...#.aa...i..kk..
.c.#....t...#.c....d..TT..
...#.k..t...#...A..#..kk..
.AA#........#......#......
####_i####_i##d#####......
..........................
..........................
.aa...aa..aa...aa..aa.....
.c....c....r...c...c...p..
.A.v......x......s........
..A......A.....A...A......
..........................
""", {"a": "bureau_travail", "c": "chaise_bureau", "A": "classeur_metal", "k": "fauteuil_use", "t": "table_basse", "T": "table_basse", "p": "plante_morte", "r": "chaise_bureau_renversee", "x": "papiers_au_sol", "v": "l:t2_cartons", "s": "l:t1_classeur_metal"},
         cloison="d:lambris_blanc", h=3)
    plan(v, 7, 6, 9, """
.AA.AA..
........
.aa..aa.
.c....c.
........
.....v..
........
""", {"A": "classeur_ouvert", "a": "bureau_travail", "c": "chaise_bureau", "v": "l:t2_sacoche"})
    # salle du conseil au deuxième et coffres privés
    plan(v, 7, 14, 14, """
#######_####_#############
#........................#
#...cccccccc......f..f..p#
#...tttttttt.............#
#...tttttttt......TT.....#
#...cccrcccc......f..f...#
#........................#
#.B.B.VV..B.B.h..........#
#######_####_##d##########
..............#..........#
.aa...........#..SSSSS...#
.c....kk......#..........#
......TT......#.M........#
..x...........#......GG..#
..............#..........#
..............############
""", {"c": "chaise_bureau", "t": "table_cuisine", "r": "chaise_bureau_renversee", "f": "fauteuil_use", "p": "plante_morte", "T": "table_basse", "B": "bibliotheque", "V": "l:t2_buffet", "h": "horloge_murale@1", "a": "bureau_travail", "k": "canape_use", "x": "papiers_au_sol",
           "S": "casiers_ecole", "M": "l:t3_cage_scelles", "G": "table_metal"}, cloison="d:lambris_blanc")
    v.conteneur(31, 15, 28, "t4_cantine", "west")
    # derniers étages : vides, sauf la direction tout en haut
    for i in range(3, 7):
        y = ys[i]
        colonnes(v, [(x, z) for x in (11, 28) for z in (16, 25)], y + 1, y + 3)
        cloisons(v, (7, 14, 32, 29), y, 3, 2 + i % 2, "d:enduit_blanc")
        semer(v, (7, 14, 32, 28), y, ["bureau_renverse", "chaise_bureau_renversee", "classeur_tombe", "papiers_au_sol", "etagere_archives_tombee"], au_mur=False)
        semer(v, (7, 6, 32, 29), y, [("l:t1_classeur_metal", "l:t2_bac_rangement", "l:t3_sac_saisie", "l:t2_cartons")[i - 3], "etagere_archives_penchee", "cartons_archives"])
    plan(v, 7, 14, 35, """
..........................
..........................
#####_####################
.....................#....
.BBB..ff....f........d....
......TT..........bb.#.G..
..kk..............c..#....
.............g.......#....
.VV................p.#....
.....................#....
""", {"B": "bibliotheque", "f": "fauteuil_use", "T": "table_basse", "k": "canape_use", "b": "bureau_travail", "c": "chaise_bureau", "g": "tapis_kilim", "V": "l:t2_buffet", "p": "plante_morte", "G": "l:t4_cantine_officier"},
         cloison="d:lambris_blanc")
    # sous-sol : escalier depuis le hall (derrière les guichets), sas, salle des coffres à carte bleue
    sous_sol_coffres(v, alea)
    # toit : terrasse, verrière brisée, groupe froid
    v.murs(X0, toit + 1, Z0, X1, toit + 1, Z1, PIERRE)
    boite(v, (15, 6, 26, 12), toit + 1, toit + 4, PIERRE); v.vide(16, toit + 1, 7, 25, toit + 3, 11)
    v.vide(16, toit, 7, 18, toit, 10)
    v.vide(20, toit + 1, 12, 20, toit + 2, 12); v.porte(20, toit + 1, 12, "iron_door", "south", ouverte=True)
    v.conteneur(31, toit + 1, 28, "t4_paquetage_tente", "north"); v.conteneur(29, toit + 1, 28, "t3_sac_carabine", "north")
    prairie(v, X0 + 1, 13, X1 - 1, Z1 - 1, toit, 0.5)
    semer(v, (X0 + 1, 13, X1 - 1, Z1 - 1), toit, ["grand_groupe_ventilation", "groupe_ventilation", "groupe_ventilation", "antenne_parabolique"], au_mur=False)
    for x, z, h in ((9, 26, 8), (13, 17, 6)):
        petit_arbre(v, x, toit + 1, z, h, "dark_oak")
    # dégâts : le toit et deux planchers ont cédé à l'ouest, un arbre pousse dans le trou
    trou_toit(v, 11, 20, 4.2, vegetal=0.8, dessus=toit, percer=2)
    plancher_effondre(v, 24, 20, 30, 25, ys[5], "east", vegetal=0.5)
    vitres_cassees(v, X0, 1, Z0, X1, toit - 1, Z1, 0.16, 2.2)
    lierre(v, "south", 0.25, y0=1, y1=toit, epais=0.5, profondeur=12); lierre(v, ["east", "west", "north"], 0.4, y0=1, y1=toit, epais=0.5)
    verdure(v, X0, 9, Z0, X1, toit - 1, Z1, 0.22, portee=2); verdure(v, X0, 0, 24, X1, 0, 31, 0.3, portee=3)
    fenetres_boisees(v, R, ys[1:8], 3)
    breches(v, o)


def sous_sol_coffres(v, alea):
    """Sous-sol de la banque : plancher -7, plafond -2. Escalier derrière les guichets, couloir grillagé, porte de chambre forte, douze conteneurs dedans."""
    B_, D = "d:beton_banche", "smooth_stone"
    v.boite(6, -9, 5, 33, -1, 30, B_)
    # descente : deux de large, du hall (z 14 à 16, x 8) vers l'ouest puis le sud
    v.vide(8, -6, 14, 14, -2, 27)
    v.boite(8, -7, 14, 14, -7, 27, D)
    for k in range(7):                                               # volée vers le sud le long du mur ouest
        for x in (8, 9):
            z = 14 + k
            v.vide(x, -k + 0, z, x, min(3, -k + 3), z)
            v.pose(x, -k, z, avec("d:beton_banche_escalier", facing="north", half="bottom"))
            v.boite(x, -7, z, x, -k - 1, z, D) if k < 6 else None
    for k in range(4, 7):
        for x in (8, 9):
            v.vide(x, -k + 1, 14 + k, x, -2, 14 + k)
    # couloir de contrôle : grille, table du garde
    v.boite(10, -6, 14, 10, -2, 20, B_)
    v.vide(11, -6, 14, 14, -2, 27)
    v.boite(8, -6, 24, 14, -2, 24, "iron_bars"); v.vide(11, -6, 24, 12, -4, 24)
    v.meuble(9, -6, 27, "bureau_metal", "north"); v.meuble(9, -6, 26, "chaise_bureau_renversee", "south"); v.conteneur(13, -6, 27, "t3_casier_police", "north")
    v.conteneur(14, -6, 14, "t3_caisse_preuves", "south"); v.meuble(12, -6, 14, "etagere_archives_penchee", "south")
    v.vide(10, -6, 22, 10, -4, 23)
    # la chambre forte : 14 x 14 de béton, porte étanche tournée vers l'ouest
    v.vide(17, -6, 13, 31, -3, 27); v.boite(17, -7, 13, 31, -7, 27, "polished_diorite"); v.boite(17, -2, 13, 31, -2, 27, D)
    v.boite(15, -6, 13, 16, -2, 27, D)
    v.vide(15, -6, 19, 16, -4, 21)
    porte_a_carte(v, 15, -6, 20, "qe_containment_door", "west")
    # murs de petits coffres, par travées entre des piliers ; deux îlots de coffres dos à dos font trois allées
    COFFRES = "d:carlingue_grise"                                    # quatre petites portes d'acier par bloc
    for i in range(15):
        if i % 5 != 4:
            v.boite(17 + i, -6, 12, 17 + i, -4, 12, COFFRES); v.boite(17 + i, -6, 28, 17 + i, -4, 28, COFFRES); v.boite(32, -6, 13 + i, 32, -4, 13 + i, COFFRES)
    for x in (20, 26):
        for z in (17, 22):
            v.boite(x, -6, z, x + 3, -5, z + 1, COFFRES); v.boite(x, -4, z, x + 3, -4, z + 1, D)
    l = [(17, -6, 13, "t5_caisse_pieces_blinde", "south"), (19, -6, 13, "t6_coffres_banque", "south"), (22, -6, 13, "t6_coffre_fort_grand", "south"), (25, -6, 13, "t5_coffre_fort_ouvert", "south"), (28, -6, 13, "t4_caisse_munitions_bois", "south"),
         (31, -6, 16, "t6_coffres_banque", "west"), (31, -6, 19, "t5_armoire_armes", "west"), (31, -6, 22, "t6_caisse_lingots", "west"), (18, -6, 27, "t6_chariot_fonds", "north"), (21, -6, 27, "t6_valise_fonds", "north"), (26, -6, 27, "t5_caisse_optiques", "north"),
         (29, -6, 27, "t6_coffre_code", "north")]
    butin(v, l)
    for x in (18, 21, 24, 26, 27, 30):
        poser(v, x, -6, 13, "casiers_ecole" if x % 2 else "casiers_ecole_ouverts", "south")
    for z in (14, 18, 21, 25):
        poser(v, 31, -6, z, "casiers_ecole", "west")
    # le tri des fonds, abandonné en pleine évacuation
    v.meuble(23, -6, 20, "table_metal", "south"); v.meuble(24, -6, 20, "table_metal", "south"); v.meuble(23, -6, 21, "chaise_bureau_renversee", "south")
    for x, z, n, f in ((20, 15, "papiers_au_sol", "south"), (28, 20, "papiers_au_sol", "west"), (24, 25, "papiers_au_sol", "south"), (30, 24, "caisse_scelles_ouverte", "west"), (24, 23, "cartons_archives", "north"), (25, 17, "cartons_eventres", "south"),
                       (19, 24, "chaise_bureau", "east"), (30, 14, "cartons_archives", "south")):
        poser(v, x, -6, z, n, f)
    for x, z in ((21, 17), (27, 23)):
        v.pose(x, -3, z, "d:lampe_urgence")
    v.pose(12, -2, 18, "d:lampe_urgence"); v.pose(12, -2, 26, "d:lampe_urgence")
    salle(v, "Chambre forte", (17, -6, 13, 31, -3, 27))
