"""Vertigny : le grand magasin à atrium (coupole crevée, un arbre au milieu) et le parking à étages avec le camp retranché du deuxième."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vertigny_aides import *  # noqa: E402,F401,F403
from vertigny_aides import _disque  # noqa: E402,F401
from diagonales import cable  # noqa: E402

PIERRE, METAL = "brown_concrete", "polished_deepslate"
AX0, AZ0, AX1, AZ1 = (17, 15, 32, 28)                                # le vide de l'atrium


@batiment("vertigny_grand_magasin", "commerce", (50, 48, 46), niveau=3, zones=ZONE, cave=3, unique=True,
          note="grand magasin de cinq niveaux autour d'un atrium : parfumerie, vêtements, ameublement, jouets, réserve ; coupole de verre crevée, escaliers mécaniques arrêtés")
def vertigny_grand_magasin(v, alea, o):
    R = X0, Z0, X1, Z1 = (4, 5, 45, 38)                              # intérieur x 5 à 44, z 6 à 37
    ys, toit = [0, 6, 11, 16, 21], 26
    N = rangs(ys, toit)

    def regle(u, n, y, c):
        if y == toit:
            return {0: PIERRE, 1: "granite_stairs/t"}
        i, k, H = N[y]
        w = (u - 1) % 8
        if u in (0, n - 1) or w == 0:
            return {0: PIERRE, 1: PIERRE}
        if k == 0 and i:
            return {0: METAL, 1: "polished_deepslate_slab/h"}
        if i == 0:
            return PIERRE if c == "n" or k == 5 else "glass"
        if k == H - 1 and w in (1, 7):
            return PIERRE
        return METAL if w == 4 else "light_gray_stained_glass"
    carcasse(v, R, ys, toit, regle, sol="smooth_stone")
    v.boite(5, 0, 6, 44, 0, 37, "polished_diorite")
    for i, e in ((1, "d:parquet_clair"), (2, "d:parquet_sombre"), (3, "d:linoleum_gris")):
        v.boite(5, ys[i], 6, 44, ys[i], 37, e)
    # atrium : vide sur toute la hauteur, garde-corps à chaque galerie, piliers
    v.vide(AX0, 1, AZ0, AX1, toit, AZ1)
    for y in ys[1:]:
        for x in range(AX0, AX1 + 1):
            gardecorps(v, [(x, AZ0 - 1, "s"), (x, AZ1 + 1, "n")], y + 1)
        for z in range(AZ0, AZ1 + 1):
            gardecorps(v, [(AX0 - 1, z, "e"), (AX1 + 1, z, "o")], y + 1)
    for x in (AX0 - 1, AX1 + 1):
        for z in (AZ0 - 1, AZ1 + 1):
            v.boite(x, 1, z, x, toit - 1, z, METAL)
    for x in (10, 39):
        for z in (10, 21, 33):
            v.boite(x, 1, z, x, toit - 1, z, PIERRE)
    # escaliers mécaniques arrêtés : deux files superposées au nord et au sud du vide
    for y0, y1 in zip(ys, ys[1:]):
        H = y1 - y0
        for z, f, x in ((AZ0, "east", 20), (AZ1 - 1, "west", 29)):
            s, g = (1, z - 1) if f == "east" else (-1, z + 2)       # g : bord de galerie où l'on monte et descend
            for k in range(H):
                a = x + s * k
                for b in (z, z + 1):
                    v.pose(a, y0 + 1 + k, b, avec("d:tole_larmee_escalier", facing=f, half="bottom"))
                    if k:
                        v.pose(a, y0 + k, b, avec("d:tole_larmee_escalier", facing=OPP[f], half="top"))
            for a, y in ((x - s, y0), (x - 2 * s, y0), (x + s * H, y1), (x + s * (H + 1), y1)):
                if y:
                    v.boite(a, y, z, a, y, z + 1, "smooth_stone")
                    v.vide(a, y + 1, z, a, y + 2, z + 1)
                    v.vide(a, y + 1, g, a, y + 1, g)
    # escalier de service et monte-charge au nord
    cage(v, 6, 7, ys + [toit], "north", 1, "light_gray_concrete", porte="acacia_door")
    gaine(v, 42, 7, ys, "south", "light_gray_concrete", cabine=11, ouvertes=0.6)
    v.boite(5, 1, 6, 9, toit, 6, "light_gray_concrete")
    parfumerie(v, 0)
    vetements(v, ys[1])
    ameublement(v, ys[2])
    jouets(v, ys[3])
    reserve(v, ys[4])
    # entrée monumentale : arche, marquise de verre et de métal ; deux autres entrées
    v.vide(22, 1, Z1, 27, 4, Z1)
    for x in (21, 28):
        v.boite(x, 1, Z1 + 1, x, 8, Z1 + 1, PIERRE)
        cable(v, x, 6, Z1 + 3, "north", "1x1", 2, forcer=True)       # tirant de la marquise, scellé dans l'arche
    for x in range(20, 30):
        for z in range(Z1 + 1, Z1 + 5):
            v.pose(x, 5, z, METAL if x in (20, 29) or z == Z1 + 4 or x in (24, 25) else "glass")
    v.entree(24, Z1 + 1); v.entree(25, Z1 + 1, principale=False)
    v.vide(4, 1, 24, 4, 3, 25); v.entree(3, 24, "west", principale=False)
    v.vide(30, 1, 5, 31, 2, 5); v.entree(30, 4, "north", principale=False)
    # toit : tourelles d'angle, coupole de l'atrium
    v.boite(X0, toit, Z0, X1, toit, Z1, "smooth_stone"); v.vide(AX0, toit, AZ0, AX1, toit, AZ1)
    v.vide(6, toit, 7, 8, toit, 11); cage(v, 6, 7, [ys[4], toit], "north", 1, None)
    v.murs(X0, toit + 1, Z0, X1, toit + 1, Z1, PIERRE)
    v.murs(5, toit + 1, 6, 9, toit + 3, 12, "light_gray_concrete"); v.boite(5, toit + 4, 6, 9, toit + 4, 12, "light_gray_concrete"); v.vide(7, toit + 1, 12, 7, toit + 2, 12)
    v.conteneur(41, toit + 1, 9, "t4_caisse_radio", "south"); v.conteneur(12, toit + 1, 33, "t3_mirador_coffre", "north")
    prairie(v, X0 + 1, 13, 15, Z1 - 1, toit, 0.55); prairie(v, 34, Z0 + 1, X1 - 1, Z1 - 1, toit, 0.55); prairie(v, 16, 30, 33, Z1 - 1, toit, 0.5); prairie(v, 10, 6, 33, 13, toit, 0.4)
    for cx in (X0 + 2, X1 - 2):
        tourelle(v, cx, Z1 - 2, toit)
        v.conteneur(cx, toit + 1, Z1 - 1, ("t4_caisse_munitions_bois", "t3_sac_carabine")[cx > 20], "north")
    coupole(v, AX0 - 1, AZ0 - 1, AX1 + 1, AZ1 + 1, toit)
    # dégâts et nature : la galerie sud-est s'est affaissée, un arbre a trouvé la lumière au milieu
    plancher_effondre(v, 34, 29, 42, 33, ys[3], "east", vegetal=0.6)
    plancher_effondre(v, 34, 29, 42, 33, ys[2], "west", vegetal=0.6)
    tas(v, 25, 1, 22, 5.5, 2.0, METAL, vegetal=0.8)
    v.boite(22, 0, 19, 28, 0, 25, "grass_block")
    petit_arbre(v, 25, next(k for k in range(1, 6) if v.lire(25, k, 22) < 2 or genre(v.lire(25, k, 22)) == "plante"), 22, 14)
    vitres_cassees(v, X0, 1, Z0, X1, toit, Z1, 0.18, 2.6)
    lierre(v, "south", 0.22, y0=1, y1=toit, epais=0.5, profondeur=12); lierre(v, ["north", "east", "west"], 0.4, y0=1, y1=toit, epais=0.5)
    for y in ys[1:]:                                                 # lianes au bord des galeries
        for x in range(AX0, AX1 + 1):
            for zz, f in ((AZ0, "north"), (AZ1, "south")):
                if alea.random() < 0.3 and v.lire(x, y, zz) == 1:
                    v.pose(x, y, zz, "vine[%s=true]" % f)
                    for k in range(1, int(alea.integers(1, 4))):
                        if v.lire(x, y - k, zz) != 1:
                            break
                        v.pose(x, y - k, zz, "vine[%s=true]" % f)
    verdure(v, X0, 0, Z0, X1, toit - 1, Z1, 0.24, portee=4)
    oublier_air(v, AX0, 7, AZ0 + 2, AX1, toit + 12, AZ1 - 2)
    fenetres_boisees(v, R, ys[1:8], 3)
    breches(v, o)


def tourelle(v, cx, cz, y):
    """Petite tourelle d'angle ronde : tambour de pierre à fenêtres, toit d'ardoise, porte basse vers le toit."""
    for k in range(1, 6):
        for i in range(-3, 4):
            for j in range(-3, 4):
                d = math.hypot(i, j)
                if d < 3.4 and v.dedans(cx + i, y + k, cz + j):
                    v.pose(cx + i, y + k, cz + j, "air" if d < 2.4 else "glass" if k in (2, 3) and (i == 0 or j == 0) else PIERRE)
    for k, r in enumerate((3.6, 3.0, 2.3, 1.5, 0.6)):
        for i in range(-4, 5):
            for j in range(-4, 5):
                if math.hypot(i, j) < r and v.dedans(cx + i, y + 6 + k, cz + j):
                    v.pose(cx + i, y + 6 + k, cz + j, "deepslate_tiles")
    v.vide(cx, y + 1, cz - 4, cx, y + 2, cz - 3)


def coupole(v, x0, z0, x1, z1, y):
    """Coupole de verre et de fer sur le vide : nervures continues du bord au sommet, deux tiers des vitres au sol, un pan entier arraché."""
    cx, cz, rx, rz = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2 + 0.4, (z1 - z0) / 2 + 0.4

    def haut(x, z):
        e = max(abs(x - cx) / rx, abs(z - cz) / rz)
        return y + 1 + int(round(7.5 * math.sqrt(max(0.0, 1 - (0.55 * math.hypot((x - cx) / rx, (z - cz) / rz) + 0.45 * e) ** 2))))
    trou = _disque(v, cx + 3, cz + 2, 5.5)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                v.boite(x, y, z, x, y + 1, z, METAL)
                continue
            k = haut(x, z)
            bas = min([k] + [haut(a, b) + 1 for a, b in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)) if x0 < a < x1 and z0 < b < z1] + ([y + 2] if x in (x0 + 1, x1 - 1) or z in (z0 + 1, z1 - 1) else []))
            nerv = (x - x0) % 5 == 0 or z in (int(cz), int(cz) + 1)
            for q in range(y + 1, k):
                if v.lire(x, q, z) == 0:
                    v.pose(x, q, z, "air")
            for q in range(min(bas, k), k + 1):
                if nerv and not ((x, z) in trou and (x - x0) % 5 and v.alea.random() < 0.9):
                    v.pose(x, q, z, METAL)
                elif (x, z) not in trou:
                    v.pose(x, q, z, "glass")
    vitres_cassees(v, x0, y + 1, z0, x1, y + 9, z1, 0.5, 3.4)


def parfumerie(v, y):
    leg = {"C": "comptoir_accueil", "K": "comptoir_caisse", "m": "mannequin", "v": "rayon_magasin_vide", "R": "rayon_magasin", "s": "l:t1_sac_a_main", "b": "l:t4_sac_a_dos", "c": "l:t1_caddie_renverse", "D": "l:t2_boites_chaussures"}
    plan(v, 5, 30, y, """
........................................
.vRRv...CC..CC..........CC..CC...vRRv...
........................................
.....K..CC..CC..........CC..CC..K.......
.........................s..............
.vRRv...CC..CC..........CC..CC...vRRv...
........................................
.m.m.m..m..m..........m..m..m.m.m.m.....
""", leg, h=4)
    plan(v, 5, 14, y, """
......v....
......v....
.CC...R....
.b....R....
......v....
.CC........
......v....
.CC...R..D.
......R....
......v....
.CC........
...........
.....s.....
...........
""", leg, h=4)
    plan(v, 34, 14, y, """
...........
.vv....R...
.RR....R...
.vv....v...
...........
.vv....R...
.RR....v...
.vv....R...
...........
.D..vv.....
....RR.....
....vv.....
.c.........
...........
""", leg, h=4)


def vetements(v, y):
    leg = {"P": "portant_vetements", "m": "mannequin", "K": "comptoir_caisse", "t": "l:t1_tas_vetements", "T": "l:t2_boites_chaussures", "f": "fauteuil_use", "r": "rayon_magasin_vide", "a": "l:t2_armoire", "w": "miroir_mural@1", "S": "l:t2_sac_sport"}
    plan(v, 5, 30, y, """
........................................
..PP..PP..PP......mm.....PP..PP..PP.....
........................................
..PP..PP..PP..K..........PP..PP..PP..T..
...............................t........
..PP......PP..........K..PP......PP.....
.....t..................................
.f..f.......m.m.m..m.m.m........f..f....
""", leg)
    plan(v, 12, 6, y, """
#.w#.w#.w#.w#.w##....
#..#t.#..#..#S.##.PP.
#..#..#..#..#..##....
##d##d##d##d##d##....
.....................
.....................
..PP..PP..PP..PP...a.
.....................
""", leg, cloison="d:lambris_blanc")
    plan(v, 6, 14, y, """
.r.......
.r.PP....
.r.......
...PP....
.........
.r.......
.r..mm...
.r.......
...PP....
.........
.T.PP....
.........
""", leg)
    plan(v, 34, 14, y, """
.........
..PP..r..
......r..
..PP..r..
.........
..PP.....
......r..
..mm..r..
.........
""", leg)


def ameublement(v, y):
    leg = {"L": "lit_double", "D": "lit_defait", "n": "table_chevet", "A": "armoire_chambre", "a": "l:t2_armoire", "k": "canape_use", "f": "fauteuil_use", "T": "table_basse", "t": "table_cuisine", "c": "chaise_bois", "B": "bibliotheque", "l": "lampadaire_salon", "C": "l:t2_commode",
           "b": "l:t2_buffet", "e": "cuisine_meuble_bas", "P": "cuisine_plaques", "H": "cuisine_evier", "K": "comptoir_caisse", "r": "l:t2_coffre_bois", "x": "chaise_bois_renversee"}
    plan(v, 5, 30, y, """
........................................
.nLLn..nLLn....kk..f....................
..LL....LL.....TT.......................
................f..f....................
.......................K................
.nDDn..C....tt.tt.......................
..DD........cc.cc..x....................
........................................
""", leg)
    plan(v, 11, 6, y, """
.AA..a..BB.BB....bb...ePeHe..
.............................
..........f..f...............
....kk....TT.....tt..........
....TT...........cc....tt....
.......................cc....
.............................
""", leg)
    plan(v, 6, 15, y, """
.........
.kk..l...
.........
.TT..f...
.........
.C.......
.........
.r..BB...
.........
""", leg)
    plan(v, 34, 15, y, """
..........
...lkk....
..........
...TT..C..
..........
...f.f....
..........
..........
""", leg)


def jouets(v, y):
    leg = {"R": "rayon_magasin", "v": "rayon_magasin_vide", "j": "l:t1_coffre_jouets", "b": "table_bistrot", "c": "chaise_bistrot", "C": "comptoir_accueil", "g": "l:t2_glaciere", "m": "l:nourriture2_loot_nourriture_4", "o": "toboggan",
           "q": "tourniquet", "e": "cuisine_plaques", "h": "cuisine_evier", "p": "l:t1_poubelle_cuisine", "V": "l:t1_frigo_boissons"}
    plan(v, 5, 30, y, """
........................................
.RvRR..RRvR....bb...bb...bb.............
...............c....c....c..............
.vRRv..vRRR.......bb...bb...............
..................c....c................
.RRvR..RvvR...bb.....bb.....bb..........
.......j......c.......c......c..........
........................................
""", leg)
    plan(v, 11, 6, y, """
.R.R.vv..RR..vv..CCCCCCC.....
.v.R.............eeh...m.....
.R.v.vR..Rv..vR........V.....
.........................p...
.....................g.......
.............................
.............................
""", leg)
    plan(v, 6, 15, y, """
.........
.qq......
.qq..o...
.....o...
.........
.j.......
.........
.vRR.....
.........
""", leg)


def reserve(v, y):
    leg = {"E": "etagere_archives", "e": "etagere_archives_vide", "p": "etagere_archives_penchee", "c": "l:t1_cartons_demenagement", "C": "l:t2_cartons", "P": "l:t1_palette_cartons", "b": "bureau_travail", "h": "chaise_bureau", "k": "l:t1_classeur_metal", "m": "mannequin", "v": "l:t1_vestiaire",
           "x": "cartons_eventres", "S": "l:t3_casier_police", "s": "l:t3_caisse_police", "w": "ecran_mural_casse@1", "l": "banc_eglise", "g": "l:t1_etagere_garage"}
    plan(v, 11, 6, y, """
.bb.k..#.bb.k..#SS...w#......
.h.....#.h.....#...bbw#.vv...
.......#.......#...h..#......
...x...#.......#....s.#.ll...
##d######d######d######d#####
.............................
.............................
""", leg)
    plan(v, 5, 30, y, """
........................................
.EE.EE.ee......PP....EE.EE.ee...........
........................................
.ee.EE.pp..x.........EE.pp.EE.....g.g...
.....................................C..
.EE.ee.EE...c..mm.m..ee.EE.EE...........
........................................
........................................
""", leg)


@batiment("vertigny_parking", "public", (48, 36, 40), niveau=3, zones=ZONE, cave=3, unique=True,
          note="parking de six niveaux : rampes croisées, voitures sous la mousse, camp retranché au deuxième, épaves brûlées au quatrième, prairie sur le toit")
def vertigny_parking(v, alea, o):
    R = X0, Z0, X1, Z1 = (4, 5, 43, 34)                              # intérieur x 5 à 42, z 6 à 33
    ys, toit = [0, 4, 8, 12, 16, 20], 24
    BET, SOL = "light_gray_concrete", "d:beton_piste"
    N = rangs(ys, toit)

    def regle(u, n, y, c):
        if y == toit:
            return {0: BET, 1: BET}
        i, k, H = N[y]
        if u in (0, n - 1) or (u % 6 == 0 if n == 40 else (u + 3) % 6 == 0):
            return BET
        if k == 0:
            return {0: BET, 1: BET if i else None}
        if k == 1:
            return {0: BET if i == 0 else None, 1: BET if i else None}
        return None
    carcasse(v, R, ys, toit, regle, sol=SOL)
    for x in (10, 16, 32, 38):
        for z in (12, 27):
            v.boite(x, 1, z, x, toit - 1, z, BET)
    v.boite(5, 0, 6, 42, 0, 33, SOL)
    for y in ys + [toit]:                                            # marquage des places
        for x in range(8, 41, 4):
            for z in (6, 7, 8, 31, 32, 33):
                v.pose(x, y, z, "d:marquage_blanc")
    # rampes : 8 de long pour 4 de haut, en demi-blocs ; une file monte vers l'est, l'autre vers l'ouest
    for i, (y0, y1) in enumerate(zip(ys, ys[1:] + [toit])):
        est = i % 2 == 0
        z0 = 14 if est else 21
        for k in range(8):
            x = 20 + k if est else 27 - k
            for z in range(z0, z0 + 5):
                v.vide(x, y0 + 1, z, x, y1 + 2, z)
                for h in range(1, k + 2):                            # k + 1 demi-blocs
                    if h % 2 == 0:
                        v.pose(x, y0 + h // 2, z, SOL)
                if (k + 1) % 2:
                    v.pose(x, y0 + 1 + k // 2, z, "d:beton_piste_dalle[type=bottom]")
        for x in range(20, 28):                                      # murets de rive, et garde au bout haut de la trémie
            for z in (z0 - 1, z0 + 5):
                v.pose(x, y1 + 1, z, BET)
        for z in range(z0, z0 + 5):
            v.pose(19 if est else 28, y1 + 1, z, BET)
    cage(v, 39, 7, ys + [toit], "north", 1, BET, porte="acacia_door")
    for x, y, z, n, f in ((13, 0, 9, "voiture_civile_5_bleue", "south"), (30, 0, 30, "voiture_civile_1_rouge", "north"), (35, 0, 30, "camionnette_verte", "north"), (14, 4, 30, "voiture_civile_1_jaune", "north"), (26, 4, 9, "voiture_civile_5_rouge", "south"),
                          (34, 12, 9, "voiture_civile_1_verte", "south"), (21, 12, 30, "voiture_civile_5_jaune", "north"), (30, 16, 30, "voiture_civile_1_orange", "north"), (14, 20, 9, "bus_bleu", "south"), (38, 24, 30, "voiture_civile_5_bleue", "north"),
                          (14, 24, 30, "pick_up", "north")):
        voiture(v, x, y + 1, z, n, f, 0.5 if y > 12 else 0.2)
    # caisse et barrières à l'entrée
    plan(v, 6, 13, 0, """
#ii#
i.ci
#bb#
#d##
""", {"b": "bureau_metal", "c": "chaise_bureau"}, h=3, cloison="d:beton_peint_bleu", porte="acacia_door")
    v.meuble(12, 1, 18, "barrage_routier", "west"); v.meuble(12, 1, 20, "barrage_routier", "west"); v.conteneur(41, 1, 15, "t3_extincteur_chariot", "west"); v.conteneur(41, 1, 19, "t1_corbeille_rue", "west")
    v.vide(4, 1, 17, 4, 3, 22); v.entree(3, 19, "west", principale=False)
    v.vide(24, 1, 34, 28, 3, 34); v.entree(26, 35)
    # deuxième : camp retranché derrière des sacs de sable
    y = 8
    for z in range(6, 14):
        if z not in (9, 10):
            v.meuble(17, y + 1, z, "sacs_sable", "west")
    for x in range(6, 17):
        if x not in (11, 12):
            v.meuble(x, y + 1, 14, "sacs_sable", "south")
    butin(v, [(6, y + 1, 6, "t4_lit_picot", "south"), (9, y + 1, 6, "t4_lit_picot", "south"), (12, y + 1, 6, "t4_cantine", "south"), (14, y + 1, 6, "t4_caisse_conserves", "south"), (15, y + 1, 6, "t5_bidons_eau_onu", "south"), (6, y + 1, 9, "t4_table_armurier", "east"),
              (6, y + 1, 11, "t4_caisses_munitions", "east"), (13, y + 1, 11, "t4_poste_radio", "south")])
    v.meuble(9, y + 1, 11, "table_tactique", "south"); v.pose(11, y + 1, 9, "campfire[lit=false]"); v.meuble(8, y + 1, 13, "cartons_archives", "north")
    v.conteneur(41, y + 1, 20, "t1_fut_brule", "west"); v.conteneur(41, y + 1, 24, "t2_caisse_outils", "west"); v.conteneur(30, y + 1, 33, "t1_pneus", "north"); v.conteneur(6, y + 1, 30, "t1_jerricans", "east")
    # quatrième : épaves brûlées
    y = 16
    incendie(v, 5, y, 6, 18, y + 4, 19, 0.7, suie=False)
    p = B.DEFS["heraliz_decors:voiture_accidentee"]["p"]
    for x, z in ((8, 9), (13, 9), (9, 17)):
        v.pose(x, y + 1, z, avec("d:voiture_accidentee", **({"facing": "south"} if "facing" in p else {})))
        v.pose(x + 1, y + 1, z, "d:jonchee[taille=grand]")
    butin(v, [(6, y + 1, 13, "t3_extincteurs", "east"), (41, y + 1, 30, "t2_servante", "west"), (6, 13, 32, "t1_cartons_ecrases", "east"), (41, 13, 26, "t2_bac_rangement", "west"), (6, 21, 29, "t3_jerricans_essence", "east"), (41, 21, 22, "t1_pneus", "west"),
              (41, 5, 28, "t1_etagere_garage", "west")])
    # toit : prairie, bosquet, bivouac
    v.murs(X0, toit + 1, Z0, X1, toit + 1, Z1, BET)
    v.murs(38, toit + 1, 6, 42, toit + 3, 12, BET); v.boite(38, toit + 4, 6, 42, toit + 4, 12, BET); v.vide(40, toit + 1, 12, 40, toit + 2, 12); v.porte(40, toit + 1, 12, "acacia_door", "south", ouverte=True)
    v.conteneur(24, toit + 1, 31, "t4_paquetage_tente", "north"); v.meuble(27, toit + 1, 32, "tente_igloo", "north"); v.pose(26, toit + 1, 29, "campfire[lit=false]"); v.conteneur(30, toit + 1, 30, "t3_sac_chasse", "west")
    prairie(v, X0 + 1, Z0 + 1, X1 - 6, Z1 - 1, toit, 0.62, arbustes=0.03)
    for x, z, h in ((8, 12, 8), (33, 18, 7), (10, 27, 6), (32, 25, 9)):
        petit_arbre(v, x, toit + 1, z, h, ("oak", "dark_oak")[x % 2])
    # dégâts : l'angle sud-ouest s'est écrasé
    plancher_effondre(v, 6, 21, 13, 25, 16, "west", vegetal=0.6)
    plancher_effondre(v, 6, 21, 13, 25, 20, "east", vegetal=0.6)
    trou_toit(v, 9, 23, 3.6, vegetal=0.8, dessus=toit)
    mur_ouvert(v, 4, 17, 23, "west", 9, 6, vegetal=0.5)
    lierre(v, "tout", 0.42, y0=1, y1=toit, epais=0.55)
    verdure(v, X0, 0, Z0, X1, toit - 1, Z1, 0.3, portee=4)
    breches(v, o)
