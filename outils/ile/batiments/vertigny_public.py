"""Vertigny, bâtiments publics : hôpital universitaire, bibliothèque municipale, cinéma."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vertigny_aides import *  # noqa: E402,F401,F403
from vertigny_aides import _disque  # noqa: E402,F401
from diagonales import poutre  # noqa: E402

BRIQUE_B, VERRE, ARDOISE = "white_terracotta", "light_blue_stained_glass", "cyan_terracotta"
CHAMBRE_H = ("""
l.p.t
L.L.z
L.L##
.m.d.
.....
""", """
z.p.l
t.L.L
##L.L
.d.m.
.....
""")


def chambre_h(v, x, z, y, nord, etat, butin_=0.3):
    """Chambre d'hôpital de 5 x 5 ; nord : fenêtre au nord."""
    a = v.alea
    l = CHAMBRE_H[int(a.integers(2))].strip("\n").split("\n")
    if not nord:
        l = l[::-1]
    leg = {"L": "lit_hopital", "p": "pied_perfusion", "t": "toilettes", "z": "lavabo_colonne", "m": "moniteur_medical", "l": "l:t1_table_chevet"}
    if etat:
        leg["L"] = ("lit_hopital", "lit_hopital_renverse")[int(a.integers(2))]
        leg.pop("m")
        if etat > 1:
            leg.pop("p")
            if a.random() < 0.5:
                leg.pop("L")
    if a.random() > butin_:
        leg.pop("l")
    elif a.random() < 0.5:
        leg["l"] = ("l:soins1_loot_medical_1", "l:t2_trousse_secours", "l:t3_trousse_soins")[int(a.integers(3))]
    l = ["".join(c if c in leg or c in "#d." else "." for c in q) for q in l]
    plan(v, x, z, y, "\n".join(l), leg, cloison="d:carrelage_blanc", porte="d:porte_sanitaires")


@batiment("vertigny_hopital", "public", (56, 56, 46), niveau=4, zones=ZONE, cave=3, unique=True,
          note="hôpital universitaire de neuf niveaux : urgences, radiologie, pharmacie, blocs opératoires, laboratoire, service condamné au troisième, chambres, héliport")
def vertigny_hopital(v, alea, o):
    R = X0, Z0, X1, Z1 = (4, 5, 51, 22)                              # pièces de x 6 à 49, z 7 à 20 ; couloir z 13 et 14
    ys, toit = [0, 5, 10, 15, 20, 24, 28, 32, 36], 41
    N = rangs(ys, toit)

    def regle(u, n, y, c):
        if y == toit:
            return {0: BRIQUE_B, 1: "smooth_stone_slab/h", -1: "smooth_stone"}
        i, k, H = N[y]
        ded = "d:carrelage_blanc" if i in (0, 1, 2, 8) else "d:enduit_blanc"
        if c in "eo":
            return {-1: VERRE} if u in (8, 9) and k in (1, 2, 3) else {0: BRIQUE_B, -1: ded if k else None}
        if u in (0, 1, n - 2, n - 1):
            return {0: BRIQUE_B, -1: ded if k else None}
        if k in (2, 3):
            x = X0 + u if c == "s" else X1 - u
            return {0: ARDOISE, -1: ded} if (x - 5) % 6 == 0 else {-1: VERRE}
        return {0: ARDOISE if k == 0 and i else BRIQUE_B, -1: ded if k else None}
    carcasse(v, R, ys, toit, regle, sol="d:linoleum_gris")
    v.boite(6, 0, 7, 49, 0, 20, "d:linoleum_vert")
    noy = (23, 7, 35, 12)
    boite(v, noy, 1, toit, "d:enduit_blanc")
    # aile des urgences : deux niveaux devant la façade
    W = (15, 23, 40, 37)
    boite(v, W, -v.cave, 0, "smooth_stone")
    for y in range(1, 10):
        boite(v, dedans(W, 1), y, y, "smooth_stone" if y == 5 else "air")
    boite(v, W, 10, 10, "smooth_stone")

    def aile(u, n, y, c):
        if c == "n":
            return None
        if y in (5, 10):
            return {0: ARDOISE}
        k = y % 5
        if u in (0, n - 1) or u % 5 == 0:
            return BRIQUE_B
        return VERRE if (k <= 3 and y < 5 and c == "s") or k in (2, 3) else BRIQUE_B
    facades(v, W, 0, 10, aile, "eos")
    v.boite(16, 0, 23, 39, 0, 36, "d:linoleum_gris")
    # circulation : couloir, noyau, escalier et ascenseurs à lits
    for y in ys:
        for z in (12, 15):
            v.boite(6, y + 1, z, 49, y + 3, z, "d:carrelage_vert" if y < 15 else "d:enduit_blanc")
    boite(v, noy, 1, toit, "d:enduit_blanc")
    escalier_hopital(v, ys, toit)
    gaine(v, 30, 10, ys, "south", "d:enduit_blanc", cabine=20, sommet=5)
    gaine(v, 33, 10, ys, "south", "d:enduit_blanc", ouvertes=0.4, sommet=5)
    plafonds(v, (6, 7, 49, 20), ys, toit, (0, 1, 2, 3, 8), "d:plafond_dalles", noy)
    # rez-de-chaussée
    leg = {"C": "comptoir_accueil>s", "c": "chaise_bureau", "S": "siege_gare", "b": "l:t3_brancard", "B": "lit_hopital", "p": "pied_perfusion", "P": "paravent_hopital", "m": "moniteur_medical", "r": "fauteuil_roulant", "R": "fauteuil_roulant_renverse", "d": "", "D": "l:t1_distributeur_snacks",
           "x": "papiers_au_sol", "a": "armoire_pharmacie", "A": "l:soins2_loot_medical_3", "s": "l:t3_sac_secours", "k": "l:soins1_loot_medical_1", "V": "l:t1_vestiaire", "w": "l:t2_sac_sport", "g": "bureau_travail", "l": "ecran_mural_casse@1", "z": "table_metal", "f": "fontaine_eau",
           "v": "plante_morte", "K": "classeur_metal", "e": "paillasse_labo", "E": "paillasse_labo_cassee", "F": "l:soins4_paillasse_labo", "h": "l:t5_glaciere_vaccins", "o": "l:t3_valise_scientifique", "L": "lampe_operation@2", "t": "lit_hopital", "u": "l:soins4_chariot_soins_renverse", "T": "l:t5_table_operations"}
    leg.pop("d")
    plan(v, 16, 24, 0, """
........................
.g..............D.D.f...
.c......CCCCCC........B.
K.......c....c........p.
........................
......................B.
S.S.S....x.............p
......................PP
S.S.S.S........r........
.................R......
S.S.S.S...............B.
......................p.
.v...................v..
""".replace(".p\n......................PP", "p.\n......................PP"), leg, h=4)
    v.vide(26, 1, 21, 29, 4, 24); v.vide(26, 1, 15, 29, 3, 15)
    plan(v, 6, 7, 0, """
.P..z#.a.a.#..k..
.z...#.....#....A
.B...#a....#....a
....l#..A..#aa...
.m...#.....#.....
###d######d####d#
""", leg, cloison="d:carrelage_blanc", porte="d:porte_sanitaires")
    plan(v, 36, 7, 0, """
VV.V#.gg...K..
....#lc....K..
....#.........
....#......s..
w...#..x......
#d#####d######
""", leg, cloison="d:carrelage_blanc", porte="d:porte_sanitaires")
    plan(v, 6, 15, 0, """
##d#####d#####d####
....p#.....#p...m..
.P...#.B...#.B..B..
.B.m.#...P.#.......
.....#g...k#..z.k..
s....#c....#.......
""", leg, cloison="d:carrelage_blanc", porte="d:porte_sanitaires")
    plan(v, 31, 15, 0, """
###d######d######d#
.....#.gg....#.....
.B...#.c...K.#.b...
.p.m.#.....K.#.....
.....#.x.....#..k.s
.....#.......#.....
""", leg, cloison="d:carrelage_blanc", porte="d:porte_sanitaires")
    # premier : deux blocs, réveil, laboratoire ; mezzanine administrative dans l'aile
    y = ys[1]
    plan(v, 6, 7, y, """
.a....m.#.......
....L...#.a...u.
.p.TT...#...tL..
........#.p...m.
..z.....#.......
####dd######dd##
""", leg, cloison="d:carrelage_blanc", porte="d:porte_sanitaires")
    plan(v, 36, 7, y, """
ee.eE..F.h....
..............
..ee.ee....o..
..c..c........
...........a..
####d#########
""", leg, cloison="d:carrelage_blanc", porte="d:porte_sanitaires")
    plan(v, 6, 15, y, """
####dd##########d###
....................
.t..t..t..t..#.V.V..
.p..p..p..p..#......
.............#..zz..
.m...k....m..#......
""", leg, cloison="d:carrelage_blanc", porte="d:porte_sanitaires")
    plan(v, 31, 15, y, """
###d####_#######d##
.....#.......#.....
.gg..#.S.S.S.#.gg.K
.c...#.......#.c..K
....K#...D.f.#.....
.x...#.......#..x..
""", leg, cloison="d:carrelage_blanc", porte="d:porte_sanitaires")
    v.vide(26, y + 1, 21, 29, y + 3, 23); v.vide(26, y + 1, 15, 29, y + 3, 15)
    plan(v, 16, 24, y, """
.......#........#......
.gg.K..#........#..gg..
.c..K..#.S.S.S..#..c...
.......d........d......
....x..#........#.....K
#########......########
.......................
.gg..gg..gg....gg..gg..
.c...c...c.....c...c...
.......................
.K.K......x......K..K..
.......................
""", leg, cloison="d:enduit_blanc", porte="d:porte_sanitaires")
    # chambres au deuxième et tout en haut ; service condamné au troisième ; ailleurs, des pièces vides
    for i, y in enumerate(ys):
        if i < 2:
            continue
        for j in range(7):
            x = 6 + 6 * j
            for nord in (True, False):
                if nord and j in (3, 4):
                    continue
                if j and not (nord and j == 5):
                    v.boite(x - 1, y + 1, 7 if nord else 16, x - 1, y + 3, 11 if nord else 20, "d:enduit_blanc")
                chambre_h(v, x, 7 if nord else 16, y, nord, 0 if i in (2, 8) else 2, 0.4 if i in (2, 8) else 0.12)
                zc = 12 if nord else 15
                q = [c for c in range(5) if v.libre(x + c, y + 1, zc + (-1 if nord else 1))]
                c = q[len(q) // 2]
                v.vide(x + c, y + 1, zc, x + c, y + 2, zc)
                if alea.random() < 0.75:
                    v.porte(x + c, y + 1, zc, "d:porte_sanitaires", "south" if nord else "north", ouverte=bool(alea.random() < 0.5))
    y = ys[3]
    for x in (12, 40):                                               # quarantaine : bâches, sacs, matériel de décontamination
        v.boite(x, y + 1, 13, x, y + 3, 14, "d:bache_kaki"); v.vide(x, y + 1, 13, x, y + 2, 13)
    for x, z in ((15, 13), (18, 14), (21, 13), (37, 14)):
        v.pose(x, y + 1, z, "d:sac_mortuaire") if "facing" not in B.DEFS["heraliz_decors:sac_mortuaire"]["p"] else v.pose(x, y + 1, z, avec("d:sac_mortuaire", facing="east"))
    v.pose(13, y + 2, 14, avec("d:panneau_danger", facing="east")) if "facing" in B.DEFS["heraliz_decors:panneau_danger"]["p"] else None
    v.conteneur(30, y + 1, 14, "t5_kit_decontamination", "north"); v.conteneur(33, y + 1, 14, "t5_caisse_medicale_onu", "north"); v.conteneur(27, y + 1, 14, "t5_glaciere_vaccins", "north")
    # entrées : urgences au sud avec auvent des ambulances, hall de service au nord-ouest
    v.vide(27, 1, 37, 29, 3, 37); v.entree(28, 38)
    v.boite(22, 5, 38, 34, 5, 42, "smooth_stone"); v.boite(22, 6, 42, 34, 6, 42, ARDOISE)
    for x in (22, 34):
        v.boite(x, 0, 42, x, 4, 42, ARDOISE)
    v.vide(4, 1, 13, 5, 2, 14); v.entree(3, 13, "west", principale=False)
    v.vide(50, 1, 13, 51, 2, 14); v.entree(52, 13, "east", principale=False)
    croix(v, X0 - 0, 24, 13)
    # toits : terrasse plantée de l'aile, héliport, locaux techniques
    prairie(v, 16, 24, 39, 36, 10, 0.7, arbustes=0.03); v.murs(15, 11, 23, 40, 11, 37, BRIQUE_B); v.boite(16, 11, 22, 39, 11, 23, "air")
    v.vide(27, 11, 21, 28, 12, 22); petit_arbre(v, 20, 11, 30, 8); petit_arbre(v, 35, 11, 28, 6, "dark_oak")
    v.murs(X0, toit + 1, Z0, X1, toit + 1, Z1, BRIQUE_B)
    v.murs(23, toit + 1, 7, 35, toit + 3, 12, BRIQUE_B); v.boite(23, toit + 4, 7, 35, toit + 4, 12, ARDOISE); v.vide(25, toit + 1, 13, 25, toit + 2, 12); v.vide(25, toit + 1, 12, 25, toit + 2, 12)
    heliport(v, 13, 13, toit)
    v.conteneur(33, toit + 1, 10, "t4_caisse_medicale", "west"); v.conteneur(20, toit + 1, 20, "t3_malle_balisage", "north"); v.conteneur(47, toit + 1, 9, "t4_sac_infirmier", "south")
    prairie(v, 36, 6, 50, 21, toit, 0.6); semer(v, (36, 6, 50, 21), toit, ["grand_groupe_ventilation", "groupe_ventilation", "groupe_ventilation"], au_mur=False)
    # dégâts : l'angle nord-est crevé du quatrième au sixième
    for y in (ys[5], ys[6]):
        raser(v, 36, y + 1, 7, 46, y + 3, 11)
    plancher_effondre(v, 37, 7, 43, 10, ys[6], "west", vegetal=0.6)
    trou_toit(v, 43, 17, 3.6, vegetal=0.7, percer=2)
    mur_ouvert(v, 41, ys[5] + 1, 5, "north", 9, 8, vegetal=0.5, gravats=False)
    vitres_cassees(v, X0, 1, Z0, X1, toit - 1, 37, 0.17, 2.4, ("glass",))
    lierre(v, ["south", "north"], 0.3, y0=1, y1=toit, epais=0.5); lierre(v, ["east", "west"], 0.4, y0=1, y1=toit, epais=0.5)
    verdure(v, X0, 5, Z0, X1, toit - 1, Z1, 0.2, portee=2); verdure(v, 15, 0, 22, 40, 5, 37, 0.25, portee=3)
    fenetres_boisees(v, R, ys[1:8], 4)
    breches(v, o)


def escalier_hopital(v, ys, toit):
    cage(v, 24, 7, ys + [toit], "north", 1, "d:enduit_blanc", porte="acacia_door")


def croix(v, x, y, z):
    """Croix blanche sur fond vert, en façade ouest."""
    v.boite(x, y - 4, z - 4, x, y + 4, z + 4, "green_concrete")
    v.boite(x, y - 3, z - 1, x, y + 3, z + 1, "quartz_bricks"); v.boite(x, y - 1, z - 3, x, y + 1, z + 3, "quartz_bricks")


def heliport(v, cx, cz, y):
    """Plateforme ronde surélevée de deux blocs, grand H blanc, rampe d'accès."""
    for i in range(-8, 9):
        for j in range(-8, 9):
            d = math.hypot(i, j)
            if d < 7.4 and v.dedans(cx + i, y + 2, cz + j):
                v.pose(cx + i, y + 2, cz + j, "d:marquage_blanc" if 6.2 < d or abs(i) == 2 and abs(j) <= 3 or j == 0 and abs(i) <= 2 else "d:beton_piste")
                if (abs(i), abs(j)) in ((4, 4), (0, 6), (6, 0), (4, 0)):
                    v.pose(cx + i, y + 1, cz + j, "smooth_stone")
    for k in range(2):
        v.boite(cx + 9 - k, y + 1 + k, cz - 1, cx + 9 - k, y + 1 + k, cz + 1, avec("d:beton_banche_escalier", facing="west", half="bottom"))
    v.boite(cx + 8, y + 1, cz - 1, cx + 8, y + 1, cz + 1, "smooth_stone")


# ------------------------------------------------------------------------------------------------ bibliothèque
@batiment("vertigny_bibliotheque", "public", (50, 44, 50), niveau=3, zones=ZONE, cave=8, unique=True,
          note="bibliothèque municipale à colonnes : grande salle de lecture sous verrière effondrée, deux galeries de livres, archives au sous-sol, bureau du conservateur")
def vertigny_bibliotheque(v, alea, o):
    R = X0, Z0, X1, Z1 = (5, 5, 44, 36)                              # intérieur x 7 à 42, z 7 à 34
    ys, toit = [0, 7, 12], 17
    N = rangs(ys, toit)
    P, BL = "stone_bricks", "quartz_bricks"
    VX0, VZ0, VX1, VZ1 = (14, 13, 35, 28)                            # la grande salle

    def regle(u, n, y, c):
        if y == toit:
            return {0: BL, 1: "quartz_stairs/t", -1: "d:lambris_blanc"}
        w = (u - 1) % 6 if c in "ns" else (u + 2) % 6
        if y <= 1:
            return {0: P, 1: "stone_brick_slab/s" if y == 1 else P, -1: "d:lambris_blanc" if y else None}
        if u in (0, 1, n - 2, n - 1) or w == 0:
            return {0: BL if u in (0, n - 1) else P, 1: P if w == 0 and 1 < u < n - 2 and c != "s" else None, -1: "d:lambris_blanc"}
        if w in (2, 3, 4) and 3 <= y <= 14 and not (y == 14 and w != 3) and y not in (7, 12):
            return {-1: "glass"}
        return {0: P, -1: "d:lambris_blanc"}
    carcasse(v, R, ys, toit, regle, sol="d:parquet_sombre")
    v.boite(7, 0, 7, 42, 0, 34, "d:parquet_clair"); v.boite(VX0, 0, 29, VX1, 0, 34, "polished_diorite")
    v.vide(VX0, 1, VZ0, VX1, toit, VZ1)
    for y in ys[1:]:
        for x in range(VX0, VX1 + 1):
            gardecorps(v, [(x, VZ0 - 1, "s"), (x, VZ1 + 1, "n")], y + 1)
        for z in range(VZ0, VZ1 + 1):
            gardecorps(v, [(VX0 - 1, z, "e"), (VX1 + 1, z, "o")], y + 1)
    for x in (VX0 - 1, 20, 29, VX1 + 1):
        for z in (VZ0 - 1, VZ1 + 1):
            v.boite(x, 1, z, x, toit - 1, z, "quartz_pillar")
    for z in (18, 23):
        for x in (VX0 - 1, VX1 + 1):
            v.boite(x, 1, z, x, toit - 1, z, "quartz_pillar")
    leg = {"B": "bibliotheque", "R": "bibliotheque_renversee", "t": "table_cuisine", "c": "chaise_bois", "x": "papiers_au_sol", "C": "comptoir_accueil", "b": "l:t1_bibliotheque", "s": "l:t1_cartable", "S": "l:t2_sacoche", "k": "l:t1_classeur_metal", "g": "bureau_travail", "h": "chaise_bureau",
           "f": "fauteuil_use", "p": "plante_morte", "r": "chaise_bois_renversee", "v": "l:t2_malle", "T": "table_basse", "w": "l:t3_valise_arme", "m": "horloge_murale@1", "q": "l:t3_valise_scientifique", "E": "etagere_archives"}
    # rez-de-chaussée : salle de lecture, rayons sous les galeries, accueil au sud
    plan(v, 7, 29, 0, """
....................................
.BB.BB...CCCCCC..........BB.BB.BB...
.........h...h......................
.bB.BB...................BB.Bb.BB...
.......p.................p..........
........................s...........
""", leg, h=5)
    plan(v, 7, 7, 0, """
.BBBB..BBB..#######......BBB..BBBB..
............#.gg.k#.................
.BBb...BBB..#.h...#......BBB...BBB..
............d...f.#.................
.BBBB..BBb..#######......bBB..BBBB..
....................................
""", leg, h=5, cloison="d:lambris_blanc", porte="dark_oak_door")
    for z in range(14, 28, 3):
        for x in (8, 38):
            v.meuble(x, 1, z, "bibliotheque", "south") if z % 2 else None
            v.meuble(x + 1, 1, z, "bibliotheque", "south")
            v.meuble(x + 2, 1, z, "bibliotheque", "south")
    plan(v, VX0, VZ0, 0, """
......................
.tt.tt.tt....tt.tt.tt.
.cc.cc.r.....cc..c.cc.
......................
.tt.tt.........tt.tt..
.c..cc.........cc.cr..
......................
.........x............
.tt.tt.........tt.tt..
.cc.r..........cc..c..
......................
.tt.tt.tt....tt.tt.tt.
.cc..c.cc....c..cc.c..
......................
""", leg, h=5)
    # escaliers : deux volées droites symétriques vers la première galerie, puis cage au nord-est ; descente aux archives au nord-ouest
    for s, x in ((1, 15), (-1, 34)):
        f = "east" if s > 0 else "west"
        for k in range(7):
            for z in (30, 31):
                v.vide(x + s * k, 2 + k, z, x + s * k, min(6, 4 + k), z)
                v.pose(x + s * k, 1 + k, z, avec("quartz_stairs", facing=f, half="bottom"))
                if k:
                    v.boite(x + s * k, 1, z, x + s * k, k, z, "d:lambris_blanc")
        for k in range(3, 7):
            v.vide(x + s * k, 7, 30, x + s * k, 7, 31) if k < 6 else None
        for k in range(1, 7):
            v.vide(x + s * k, 8, 30, x + s * k, 9, 31)
    v.boite(22, 7, 30, 27, 7, 31, "d:parquet_sombre")
    cage(v, 38, 8, [7, 12, toit], "north", 1, "d:lambris_blanc", porte="dark_oak_door")
    v.boite(42, 8, 7, 42, toit - 1, 13, "d:lambris_blanc")
    # galeries
    for i, y in ((1, 7), (2, 12)):
        plan(v, 7, 7, y, """
.BBB.BBBB.BB.b.BBB.BBB.BB...
............................
.BB.BBB.BBB.BBBB.BB..R......
....................x.......
............................
""", leg, h=3)
        plan(v, 7, 13, y, """
BB....
......
BB.B..
......
Bb.B..
......
......
BB.B..
......
BB....
......
BB.B..
......
""", leg)
        plan(v, 37, 13, y, """
....BB
......
..B.BB
......
..B.bB
......
......
..B.BB
......
....BB
......
..B.BB
......
""", leg)
        if i == 2:
            plan(v, 7, 30, y, """
.gg.k.#...............#.EE.EE.......
.h....#.BB.BB...BB.BB.#.............
....f.d...............d.EE.EE..q....
.T....#.BB.BB...BB.BB.#.............
.BB.m.#...............#.....v.......
""", leg, cloison="d:lambris_blanc", porte="dark_oak_door")
        else:
            plan(v, 7, 32, y, """
.BB.BB.BB.................BB.BB.BB..
....................................
.f..f..T........S.............f..f..
""", leg)
    # sous-sol : archives, étagères tombées ; l'escalier descend de la galerie nord-ouest
    v.boite(6, -7, 6, 32, -1, 24, "d:beton_banche")
    v.vide(7, -5, 7, 31, -2, 23); v.boite(7, -6, 7, 31, -6, 23, "smooth_stone")
    for k in range(6):
        for x in (8, 9):
            v.vide(x, -k, 13 + k, x, 3 - k, 13 + k)
            v.pose(x, -k, 13 + k, avec("d:beton_banche_escalier", facing="north", half="bottom"))
    v.vide(8, 1, 12, 9, 3, 13)
    archives(v, alea)
    # portique : perron, huit colonnes, fronton
    v.boite(X0 + 3, 0, 37, X1 - 3, 0, 43, P)
    for k in range(3):
        v.boite(X0 + 3 - k, -k, 44 + k, X1 - 3 + k, -k, 44 + k, avec("stone_brick_stairs", facing="north", half="bottom"))
    for x in (9, 14, 19, 30, 35, 40):
        v.boite(x, 1, 42, x, 13, 42, "quartz_pillar"); v.pose(x, 1, 42, BL); v.pose(x, 13, 42, BL)
    v.boite(X0 + 2, 14, 37, X1 - 2, 15, 43, BL); v.boite(X0 + 3, 14, 37, X1 - 3, 14, 42, "smooth_quartz")
    for k in range(6):
        v.boite(X0 + 2 + 3 * k, 16 + k, 41, X1 - 2 - 3 * k, 16 + k, 43, BL if k < 5 else P)
    v.vide(22, 1, 35, 27, 6, 36); v.boite(21, 1, 35, 21, 7, 36, BL); v.boite(28, 1, 35, 28, 7, 36, BL)
    v.entree(24, 38); v.entree(25, 38, principale=False)
    v.vide(5, 1, 32, 6, 2, 32); v.entree(4, 32, "west", principale=False)
    # toit : terrasse et verrière à deux pentes dont il reste la charpente
    v.boite(X0, toit, Z0, X1, toit, Z1, "smooth_stone"); v.vide(VX0, toit, VZ0, VX1, toit, VZ1)
    v.murs(X0, toit + 1, Z0, X1, toit + 1, Z1, BL)
    trou = _disque(v, 23, 21, 7.5)
    for x in range(VX0 - 1, VX1 + 2):
        for z in (VZ0 - 1, VZ1 + 1):
            v.boite(x, toit, z, x, toit + 1, z, "polished_deepslate")
        rang = (x - VX0 + 1) % 4
        if rang == 0:                                                # arbalétriers d'acier, lisses ; au-dessus du trou, un sur deux n'est plus qu'un moignon
            casse = (x - VX0 + 1) % 8 and any((x, VZ0 - 1 + k) in trou or (x, VZ1 + 1 - k) in trou for k in range(1, 9))
            for z, f in ((VZ0, "south"), (VZ1, "north")):
                poutre(v, x, toit + 2, z, f, "1x1", (3 if f == "south" else 2) if casse else 8, "acier")
        for k in range(1, 9):
            for z in (VZ0 - 1 + k, VZ1 + 1 - k):
                if rang and (x, z) not in trou and alea.random() < 0.55:
                    v.pose(x, toit + 1 + k, z, "glass")
    poutre(v, VX0 - 1, toit + 10, VZ0 + 7, "east", "plate", VX1 - VX0 + 3, "acier")
    v.vide(38, toit, 8, 40, toit, 12); cage(v, 38, 8, [12, toit], "north", 1, None)
    v.murs(37, toit + 1, 7, 41, toit + 3, 13, P); v.boite(37, toit + 4, 7, 41, toit + 4, 13, "smooth_stone"); v.vide(39, toit + 1, 13, 39, toit + 2, 13)
    v.conteneur(9, toit + 1, 9, "t4_paquetage", "south"); v.conteneur(37, toit + 1, 15, "t3_armoire_fusils", "south"); v.boite(36, toit, 14, 38, toit, 17, "smooth_stone")
    prairie(v, 6, 6, 13, 35, toit, 0.55); prairie(v, 36, 18, 43, 35, toit, 0.55); prairie(v, 14, 30, 35, 35, toit, 0.6)
    # la verrière est tombée : gravats, puits de lumière et un jeune hêtre au milieu des tables
    tas(v, 23, 1, 21, 5.0, 2.0, "polished_deepslate", vegetal=0.9)
    v.boite(21, 0, 19, 25, 0, 23, "grass_block")
    petit_arbre(v, 23, next(k for k in range(1, 6) if v.lire(23, k, 21) < 2 or genre(v.lire(23, k, 21)) == "plante"), 21, 14)
    raser(v, 37, 13, 14, 42, 15, 24)
    plancher_effondre(v, 38, 15, 42, 21, 12, "south", vegetal=0.5)
    trou_toit(v, 10, 12, 3.2, vegetal=0.6, dessus=toit)
    vitres_cassees(v, X0, 1, Z0, X1, toit + 10, Z1, 0.2, 2.2)
    lierre(v, "south", 0.28, y0=1, y1=toit + 4, epais=0.5, profondeur=14); lierre(v, ["north", "east", "west"], 0.45, y0=1, y1=toit, epais=0.55)
    verdure(v, X0, 0, Z0, X1, toit - 1, Z1, 0.25, portee=4)
    oublier_air(v, VX0, 8, VZ0 + 1, VX1, toit + 9, VZ1 - 1)
    breches(v, o)


def archives(v, alea):
    y = -5
    for z in range(10, 23, 3):
        for x in range(12, 30, 3):
            if x == 21:
                continue
            n = ("etagere_archives", "etagere_archives", "etagere_archives_penchee", "etagere_archives_vide")[int(alea.integers(4))]
            v.meuble(x, y, z, n, "south")
    v.meuble(21, y, 14, "etagere_archives_tombee", "south"); v.meuble(28, y, 8, "bureau_metal", "south"); v.meuble(28, y, 9, "chaise_bureau_renversee", "north")
    butin(v, [(30, y, 7, "t3_caisse_preuves", "south"), (31, y, 13, "t1_classeur_metal", "west"), (31, y, 19, "t4_porte_cartes", "west"), (12, y, 7, "t2_cartons", "south"), (16, y, 7, "t1_cartons_demenagement", "south"), (31, y, 23, "t4_cantine", "north")])
    for x, z in ((10, 21), (22, 17), (28, 11)):
        v.pose(x, -2, z, "d:lampe_urgence")
    for x, z in ((20, 9), (23, 20), (18, 12)):
        poser(v, x, y, z, "cartons_eventres", "south")


# ------------------------------------------------------------------------------------------------ cinéma
@batiment("vertigny_cinema", "public", (40, 40, 54), niveau=2, zones=ZONE, cave=5, unique=True,
          note="cinéma des années 30 : hall, confiserie, salle de trois cents places en gradins, balcon, cabine de projection, plafond crevé au-dessus des fauteuils")
def vertigny_cinema(v, alea, o):
    R = X0, Z0, X1, Z1 = (5, 4, 34, 45)                              # intérieur x 6 à 33, z 5 à 44
    toit = 19
    CR, RG = "white_concrete", "red_concrete"
    boite(v, R, -v.cave, 0, "smooth_stone")
    boite(v, dedans(R, 1), 1, toit - 1, "air")
    boite(v, R, toit, toit, "smooth_stone")

    def regle(u, n, y, c):
        if c in "eon":
            return {0: "gray_terracotta", 1: "gray_terracotta" if u % 7 == 0 else None}
        if y < 5:
            return "polished_blackstone" if u in (0, 1, n - 2, n - 1) or u in (9, 20) else ("glass" if 0 < y < 5 else "polished_blackstone")
        if y == 5:
            return {0: RG}
        return {0: CR, 1: CR if u % 4 == 1 and y < 20 else None}
    facades(v, R, 0, toit, regle, "neos")
    v.murs(X0, toit + 1, Z0, X1, toit + 1, Z1, "gray_terracotta")
    for k, (a, b) in enumerate(((4, 25), (8, 21), (12, 17))):         # fronton à gradins au-dessus de la façade
        v.boite(X0 + a, toit + 1 + 2 * k, Z1, X0 + b, toit + 2 + 2 * k, Z1, CR)
    # marquise lumineuse et enseigne verticale
    v.boite(X0 + 2, 5, 46, X1 - 2, 6, 49, RG); v.boite(X0 + 3, 5, 46, X1 - 3, 5, 48, "smooth_stone")
    v.boite(X0 + 4, 6, 49, X1 - 4, 6, 49, "white_concrete")
    enseigne_verticale(v, 21, 47)
    # hall : sol de pierre claire, guichet central, confiserie, deux escaliers vers le balcon
    v.boite(6, 0, 35, 33, 0, 44, "quartz_block"); v.boite(6, 1, 34, 33, toit - 1, 34, "d:enduit_blanc")
    v.boite(6, 6, 34, 33, 6, 44, "d:parquet_sombre")
    leg = {"C": "comptoir_accueil", "K": "comptoir_caisse", "p": "plante_morte", "S": "l:t1_distributeur_snacks", "V": "l:t1_frigo_boissons", "f": "barriere_file_attente", "k": "banc_eglise", "s": "l:t1_sac_a_main", "n": "l:nourriture1_loot_nourriture_10", "x": "papiers_au_sol", "b": "l:t1_boites_pizza",
           "P": "l:t1_presentoir_journaux"}
    plan(v, 6, 35, 0, """
SV.CCCC................p....
.b....C.....................
......C.....................
..n.CCC.....................
...............x............
..........f.f..f.f..........
.p.....................kk...
.........KK......KK.......s.
............................
..P.........................
""", leg, h=5)
    for k in range(6):
        for x in (31, 32):
            v.vide(x, 1 + k, 41 - k, x, 6 + min(3, k), 41 - k)
            v.pose(x, 1 + k, 41 - k, avec("d:beton_banche_escalier", facing="north", half="bottom"))
            if k:
                v.boite(x, 1, 41 - k, x, k, 41 - k, "smooth_stone")
    v.vide(31, 6, 36, 32, 9, 41); v.boite(31, 6, 35, 32, 6, 35, "d:parquet_sombre")
    v.vide(10, 1, 34, 11, 3, 34); v.vide(28, 1, 34, 29, 3, 34)
    # portes de la rue
    for x in (11, 12, 17, 18, 21, 22, 27, 28):
        if x % 2:
            v.vide(x, 1, 45, x + 1, 3, 45)
    v.entree(17, 46); v.entree(27, 46, principale=False)
    # salle : quatre paliers qui descendent vers l'écran, fauteuils de part et d'autre de deux allées, scène
    SIEGE = lambda f: avec("d:fauteuil_spectacle" if alea.random() < 0.8 else "d:fauteuil_spectacle_casse", facing=f)  # noqa: E731
    for p, (za, zb) in enumerate(((28, 33), (22, 27), (16, 21), (10, 15))):
        v.boite(6, -4, za, 33, -p - 1, zb, "smooth_stone"); v.boite(6, -p, za, 33, -p, zb, "d:moquette_rouge"); v.vide(6, -p + 1, za, 33, toit - 1, zb)
        for z in (za + 1, za + 4):
            for x in range(8, 32):
                if x not in (13, 14, 25, 26) and not (p == 0 and z > 31):
                    r = alea.random()
                    if r < 0.62:
                        v.pose(x, -p + 1, z, SIEGE("north"))
                    elif r < 0.68:
                        v.pose(x, -p + 1, z, "d:jonchee[taille=moyen]")
        if p:
            for x in (13, 14, 25, 26):                               # une marche dans chaque allée
                v.pose(x, -p + 1, zb, avec("d:beton_banche_escalier", facing="south", half="bottom"))
    v.boite(6, -4, 5, 33, -2, 9, "smooth_stone"); v.boite(6, -1, 5, 33, -1, 9, "d:parquet_sombre"); v.vide(6, 0, 5, 33, toit - 1, 9)
    for x in (10, 29):
        v.pose(x, -2, 11, avec("spruce_stairs", facing="north", half="bottom")); v.pose(x, -1, 10, avec("spruce_stairs", facing="north", half="bottom")); v.pose(x, -2, 10, "smooth_stone")
    v.boite(8, 3, 6, 31, 14, 6, "white_wool")                        # l'écran, déchiré ; derrière, les coulisses
    for x in range(15, 30):
        for y in range(3, 12):
            if math.hypot((x - 22) / 5.5, (y - 6) / 4.2) + alea.normal() * 0.07 < 1:
                v.pose(x, y, 6, "air")
    v.boite(6, 0, 7, 7, 16, 7, RG); v.boite(32, 0, 7, 33, 16, 7, RG); v.boite(6, 15, 7, 33, 17, 7, RG)
    # balcon et cabine de projection
    v.boite(6, 8, 26, 33, 8, 33, "d:parquet_sombre"); v.boite(6, 9, 26, 33, 9, 26, RG)
    for x in range(8, 32):
        if x not in (13, 14, 25, 26) and alea.random() < 0.6:
            for z in (28, 31):
                v.pose(x, 9, z, SIEGE("north"))
    v.vide(14, 7, 34, 14, 9, 34); v.vide(13, 9, 34, 14, 11, 34)
    v.boite(6, 7, 35, 30, 10, 35, "air")
    plan(v, 6, 35, 6, """
.........................
.........................
#######d######d##########
.k..#.........#.....gg.k#
....#..OO.....#.....c...#
.LL.#..OO..t..#.........#
.L..#.........#.v.....m.#
....d.........d.........#
.w..#..s...a..#...x.....#
""", {"k": "l:t1_vestiaire", "L": "l:t2_malle", "O": "moteur_diesel", "t": "touret_cable", "g": "bureau_travail", "c": "chaise_bureau", "v": "l:t2_cartons", "m": "l:t3_valise_scientifique", "w": "l:t2_servante", "s": "l:t1_etagere_garage", "a": "classeur_metal", "x": "papiers_au_sol"}, h=3, cloison="d:enduit_blanc")
    v.boite(6, 11, 35, 33, 11, 44, "smooth_stone")
    for x in (13, 14):                                               # deux marches du foyer (6) au balcon (8)
        v.vide(x, 7, 33, x, 11, 35)
        v.pose(x, 7, 34, avec("d:beton_banche_escalier", facing="north", half="bottom")); v.pose(x, 8, 33, avec("d:beton_banche_escalier", facing="north", half="bottom"))
    # dégâts : le plafond est tombé dans la salle, la lumière entre
    trou_toit(v, 17, 19, 5.0, vegetal=0.9, haut=2.0)
    v.boite(17, -2, 18, 19, -2, 20, "grass_block"); petit_arbre(v, 18, -1, 19, 15, "oak", rayon=2.8)
    v.conteneur(31, toit + 1, 43, "t3_sac_tactique", "north")
    prairie(v, 6, 5, 33, 41, toit, 0.6)
    butin(v, [(12, 0, 5, "t3_malle_pompier", "south"), (27, 0, 5, "t2_coffre_bois", "south"), (20, 0, 5, "t4_caisse_filet", "south")])
    for k in range(7, toit + 2):                                     # échelle de service : du foyer au toit
        v.pose(33, k, 43, avec("ladder", facing="west"))
    v.vide(32, 11, 43, 33, 11, 43); v.pose(33, 11, 43, avec("ladder", facing="west")); v.vide(33, 12, 43, 33, toit + 2, 43)
    for k in range(7, toit + 1):
        v.pose(33, k, 43, avec("ladder", facing="west"))
    vitres_cassees(v, X0, 1, Z1, X1, 5, Z1, 0.3, 2.2)
    lierre(v, "south", 0.25, y0=1, y1=26, epais=0.5, profondeur=9); lierre(v, ["north", "east", "west"], 0.5, y0=1, y1=toit, epais=0.55)
    verdure(v, X0, 0, Z0, X1, toit - 1, Z1, 0.25, portee=4)
    oublier_air(v, 6, 9, 5, 33, toit + 8, 25)
    breches(v, o)


def enseigne_verticale(v, x, z):
    """CINEMA de haut en bas, une lettre blanche de 3 x 4 par étage de l'enseigne rouge, vue des deux côtés."""
    v.boite(19, 7, 46, 20, 25, 50, "red_concrete")
    for i, c in enumerate("CINE"):
        m = {"C": ("###", "#..", "#..", "###"), "I": (".#.", ".#.", ".#.", ".#."), "N": ("#.#", "###", "###", "#.#"), "E": ("###", "##.", "#..", "###")}[c]
        for j, l in enumerate(m):
            for k, p in enumerate(l):
                if p == "#":
                    y = 24 - i * 5 - j + 0
                    v.pose(20, y, 49 - k, "quartz_bricks")
                    v.pose(19, y, 47 + k, "quartz_bricks")
