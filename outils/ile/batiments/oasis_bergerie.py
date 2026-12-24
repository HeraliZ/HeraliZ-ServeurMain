"""Petite oasis : la bergerie en terre crue et le puits à balancier."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _desert as D  # noqa: E402
import diagonales as DG  # noqa: E402
from _desert import PIERRE, Etage, LAMPE, JARRE, JARRE_M, JARRE_P, Mat, batiment  # noqa: E402
from _petits import champ  # noqa: E402

TERRE = Mat("d:enduit_sable", "d:enduit_sable_use", "d:brique_crue", "sable", "d:enduit_sable_mur", "d:enduit_sable_dalle", "d:brique_crue_escalier", "d:brique_crue")
RONDIN = "d:rondin_palmier"
PAILLE = "hay_block"


def _mur_enclos(v, pts, alea, trous=()):
    """Mur d'enclos en terre : arase ondulante, ravinée par la pluie, au demi-bloc ; pied de brique à nu là où l'enduit est tombé."""
    n = champ(v, ech=5.5, octaves=1, alea=alea)
    for (a, b), (c, d) in zip(pts, pts[1:]):
        k = max(abs(c - a), abs(d - b))
        for i in range(k + 1):
            x, z = round(a + (c - a) * i / k), round(b + (d - b) * i / k)
            if (x, z) in trous:
                continue
            t = 2.1 + .75 * n[z, x]
            q = max(2, min(5, round(t * 2)))                          # demi-blocs
            v.pose(x, 0, z, "d:brique_crue")
            for y in range(1, q // 2 + 1):
                v.pose(x, y, z, "d:brique_crue" if y == 1 and n[z, x] < .1 else "d:enduit_sable")
            if q % 2:
                v.pose(x, q // 2 + 1, z, "d:enduit_sable_dalle[type=bottom]")


def _terre(v, cx, cz, rx, rz, haut, morceaux=()):
    """Tas de terre d'un toit ou d'un mur fondu par la pluie : une butte douce, au huitième de bloc, et quelques morceaux de brique qui dépassent."""
    n = champ(v, ech=2.2)
    h = [[max(0, haut * (1 - ((x - cx) / rx) ** 2 - ((z - cz) / rz) ** 2) + .16 * n[z, x]) if abs(x - cx) < rx + 1 and abs(z - cz) < rz + 1 else 0 for x in range(v.l)] for z in range(v.p)]
    for x, z, f in morceaux:
        if v.libre(x, 1, z):
            v.pose(x, 1, z, "d:brique_crue_escalier[facing=%s,half=bottom]" % f)
    for z in range(max(0, int(cz - rz) - 1), min(v.p, int(cz + rz) + 2)):
        for x in range(max(0, int(cx - rx) - 1), min(v.l, int(cx + rx) + 2)):
            t = round(h[z][x] * 8)
            y = 1
            while t > 0 and v.libre(x, y, z) and v.lire(x, y - 1, z) > 1:
                v.pose(x, y, z, "d:sable_tasse" if t >= 8 else "d:couche_sable_tasse[niveau=%d]" % t)
                t -= 8; y += 1


@batiment("oasis_bergerie", "ferme", (31, 10, 26), niveau=1, zones=(), cave=4, unique=True, part=.4,
          note="bergerie en terre crue : chambre du berger, étable ouverte au toit crevé, réserve à grain et sa fosse, enclos, four à pain, auvent de palmes")
def oasis_bergerie(v, alea, o):
    m = TERRE
    v.boite(2, -2, 2, 27, -1, 8, "sandstone")
    com = {"p": ("porte", "d:porte_cloutee_sombre", "south"), "D": ("porte", "dark_oak_door", "west", None, True), "d": ("porte", "dark_oak_door", "west"), "k": ("fen", "claustra", 1, 2),
           "O": ("vide", 3), "I": ("bloc_mur", RONDIN + "[axis=y]", 1, 3), "L": LAMPE, "j": JARRE, "i": JARRE_M, "q": JARRE_P, "Q": ("b", "d:tapis_berbere"), "K": ("b", "d:tapis_kilim"),
           "l": ("m", "lit_simple", "south"), "c": ("c", "t2_coffre_bois", "south"), "e": ("c", "t1_etagere_poteries", "south"), "f": ("b", "d:coussin_rouge"), "g": ("b", "d:coussin"),
           "a": ("c", "nourriture1_sacs_epices", "north"), "t": ("m", "table_plateau", "south"), "m": ("b", PAILLE), "n": ("c", "t2_bottes_paille", "south"), "w": ("c", "t2_outils_jardin", "north"),
           "s": ("c", "t2_sacs_grain", "south"), "r": ("m", "etagere_poteries", "south"), "h": ("b", PAILLE), "x": ("c", "t2_seau", "south"), "z": ("c", "t2_tonneau", "west")}
    Etage(v, 2, 2, 0, 3, """
##########################
#..ce.%mmm.....nm.%jsr..z#
#l....%,,,,,,,,,,,%......#
#.QQ..D,,,,,,,,,,,d.....q#
#l....%,,,,,,,,,,,%......#
#f.g.a%,x,,,,,,,,w%i....h#
##p#k##OOOIOOOIOOO##k#####
""", com, mur="d:enduit_sable", sols=("d:sable_tasse", "coarse_dirt"), dehors="d:sable_tasse", plafond="d:bois_palmier")
    # murs : pied en brique crue, un contrefort à chaque angle et au milieu du mur nord
    D.socle(v, 2, 2, 27, 8, m, 0, 1)
    for x in (2, 8, 14, 20, 27):
        v.pose(x, 0, 1, "d:brique_crue"); v.pose(x, 1, 1, "d:brique_crue"); v.pose(x, 2, 1, "d:brique_crue_escalier[facing=south,half=bottom]")
    for z in (3, 7):
        for x, f in ((1, "east"), (28, "west")):
            v.pose(x, 0, z, "d:brique_crue"); v.pose(x, 1, z, "d:brique_crue_escalier[facing=%s,half=bottom]" % f)
    # toit de terre sur des poutres de palmier
    v.boite(2, 4, 2, 27, 4, 8, "d:bois_palmier"); v.murs(2, 4, 2, 27, 4, 8, "d:enduit_sable")
    v.boite(3, 5, 3, 26, 5, 7, "d:couche_sable_tasse[niveau=2]")
    v.murs(2, 5, 2, 27, 5, 8, "d:enduit_sable_dalle[type=bottom]")
    D.user(v, 2, 1, 2, 27, 4, 8, m, .16)
    for x in range(4, 27, 3):
        D.bout(v, x, 4, 9, "south"); D.bout(v, x, 4, 1, "north")
    # le toit de l'étable s'est crevé
    trou = [(12, 4), (13, 4), (14, 4), (15, 4), (11, 5), (12, 5), (13, 5), (14, 5), (15, 5), (16, 5), (12, 6), (13, 6), (14, 6), (15, 6), (16, 6), (13, 7), (14, 7)]
    for x, z in trou:
        v.pose(x, 4, z, "air"); v.pose(x, 5, z, "air")
    for x, z in ((10, 5), (16, 4), (12, 7), (15, 7), (17, 5), (11, 4), (17, 6), (11, 6)):                          # bord rongé : la couche de terre est partie, il reste le bois
        v.pose(x, 5, z, "air")
    DG.poutre(v, 11, 1, 5, "east", "1x1", 3, "bois"); DG.poutre(v, 16, 1, 6, "north", "1x1", 3, "bois")
    _terre(v, 14, 5, 3.0, 2.1, 1.35, ((12, 6, "north"), (15, 4, "west"), (16, 6, "south")))
    for x, z, f in ((10, 6, "east"), (14, 7, "south")):
        if v.libre(x, 1, z):
            v.pose(x, 1, z, "d:palme_seche[facing=%s,au_sol=true]" % f)
    # réserve : fosse à grain sous la trappe, derrière les bottes de paille
    v.boite(21, -4, 3, 26, -1, 7, "d:brique_crue"); v.vide(22, -3, 4, 25, -1, 6)
    v.boite(22, -4, 4, 25, -4, 6, "d:sable_tasse")
    v.pose(25, 0, 6, "dark_oak_trapdoor[facing=west,half=top,open=false]")
    for y in (-3, -2, -1):
        v.pose(25, y, 6, "ladder[facing=west]")
    v.pose(26, 0, 6, "d:sable_tasse"); v.pose(26, 1, 6, PAILLE); v.pose(24, 1, 7, PAILLE); v.pose(24, 2, 7, "d:jarre[taille=petit]")
    v.conteneur(22, -3, 4, "t3_coffre_chasse", "south"); v.pose(24, -3, 4, "d:jarre[taille=grand]"); v.pose(25, -3, 4, "d:jarre[taille=moyen]"); v.conteneur(22, -3, 6, "t2_sacs_grain", "north")
    v.pose(23, -1, 5, "d:lanterne_orientale[pose=plafond]")
    for x, z in ((4, 5), (23, 5)):
        v.pose(x, 3, z, "d:lanterne_orientale[pose=plafond]")
    # enclos
    v.boite(3, 0, 9, 26, 0, 22, "d:sable_tasse")
    porte = {(x, 23) for x in range(13, 17)}
    _mur_enclos(v, [(2, 9), (2, 21), (4, 23), (25, 23), (27, 21), (27, 9)], alea, porte | {(27, 12), (27, 13), (27, 14)})
    for x in (12, 17):
        v.boite(x, 1, 23, x, 3, 23, "d:enduit_sable"); v.pose(x, 1, 23, "d:brique_crue"); v.pose(x, 0, 23, "d:brique_crue"); v.pose(x, 4, 23, "d:enduit_sable_dalle[type=bottom]")
    v.boite(13, 0, 23, 16, 0, 23, "d:sable_tasse")
    DG.poutre(v, 13, 3, 23, "east", "plate", 4, "bois")
    v.pose(13, 1, 23, "oak_fence_gate[facing=south,open=true]"); v.pose(16, 1, 23, "oak_fence")
    v.boite(26, 0, 12, 28, 0, 14, "d:sable_tasse")
    _terre(v, 27, 13, 2.6, 1.7, .9, ((28, 12, "west"), (26, 14, "east")))                                                                                # brèche à l'est : le mur a coulé dehors
    # auvent de palmes dans l'angle, mangeoire dessous
    for x, z in ((20, 15), (26, 15), (20, 20), (26, 20), (23, 15), (23, 20)):
        v.boite(x, 1, z, x, 3, z, "oak_fence")
    for z, e in ((14, "bottom"), (15, "bottom"), (16, "top"), (17, "top"), (18, "top"), (19, "top"), (20, "bottom"), (21, "bottom")):
        for x in range(19, 27):
            if not ((x, z) in ((19, 14), (19, 21), (22, 21), (23, 21), (20, 14), (24, 18), (25, 18), (24, 17))):
                v.pose(x, 4, z, "d:bois_palmier_dalle[type=%s]" % e)
    for x in (21, 22, 24, 25):
        v.pose(x, 1, 18, PAILLE if x != 24 else "d:palmes_sechees")
    v.pose(20, 1, 18, "oak_fence"); v.pose(26, 1, 18, "oak_fence")
    v.conteneur(25, 1, 21, "t2_brouette", "north")
    # abreuvoir de pierre alimenté à la main
    D.bassin(v, 5, 17, 9, 19, 1, "d:pierre_sable", "d:pierre_sable", None)
    v.pose(5, 1, 17, "d:pierre_sable_dalle[type=bottom]"); v.pose(9, 1, 19, "d:pierre_sable_dalle[type=bottom]")
    v.conteneur(4, 1, 16, "t2_seau", "south"); v.pose(10, 1, 17, "d:petite_jarre")
    # four à pain
    for x in range(4, 7):
        for z in range(11, 14):
            v.pose(x, 0, z, "d:brique_crue"); v.pose(x, 1, z, "d:brique_crue")
    for x, z, f in ((4, 12, "east"), (6, 12, "west"), (5, 11, "south"), (5, 13, "north")):
        v.pose(x, 2, z, "d:brique_crue_escalier[facing=%s,half=bottom]" % f)
    v.pose(5, 2, 12, "d:brique_crue"); v.pose(5, 1, 13, "air"); v.pose(5, 1, 12, "campfire[lit=false]")
    for x, z in ((4, 11), (6, 11), (4, 13), (6, 13)):
        v.pose(x, 1, z, "d:brique_crue_escalier[facing=%s,half=bottom]" % ("south" if z == 11 else "north"))
    v.pose(7, 1, 13, "stripped_oak_log[axis=z]"); v.pose(8, 1, 13, "stripped_oak_log[axis=z]")
    v.pose(11, 1, 10, "d:jarre[taille=grand]"); v.pose(19, 1, 10, "d:jarre[taille=moyen]")
    v.meuble(13, 1, 20, "corde_linge", "south")
    for x, z in ((10, 14), (16, 12), (12, 18), (18, 21), (8, 21), (17, 16)):                                        # paille piétinée, os
        if v.libre(x, 1, z):
            v.pose(x, 1, z, "d:palme_seche[facing=%s,au_sol=true]" % ("east", "north", "south", "west")[(x + z) % 4])
    # dehors : échelle pour monter faire sécher les dattes, claies sur le toit
    for y in range(1, 5):
        v.pose(1, y, 5, "ladder[facing=west]")
    v.pose(2, 5, 5, "air")
    for x, z in ((21, 4), (22, 4), (21, 5), (22, 5)):
        v.pose(x, 5, z, "d:palmes_sechees") if x == 21 else v.pose(x, 5, z, "d:bois_palmier_dalle[type=bottom]")
    v.pose(24, 5, 5, "d:jarre[taille=moyen]")
    v.entree(14, 24)


@batiment("oasis_puits", "petit", (17, 8, 11), niveau=1, zones=(), cave=6, unique=True, note="puits à balancier : margelle ronde, perche et contrepoids, seau, longue auge de pierre pour les bêtes")
def oasis_puits(v, alea, o):
    cx, cz = 11, 4
    v.boite(0, 0, 0, 16, 0, 10, "")
    for x in range(17):                                               # dallage usé, mangé par le sable
        for z in range(11):
            d = ((x - cx) ** 2 + (z - cz) ** 2) ** .5
            if d < 3.4 or d < 4.4 and alea.random() < .45:
                v.pose(x, 0, z, "d:dallage_sable")
            elif d < 6 and alea.random() < .5:
                v.pose(x, 0, z, "d:sable_tasse")
    D.puits(v, cx, 0, cz, PIERRE, 4, False)
    # balancier : deux montants, traverse, perche qui monte vers le puits, pierres au bout court
    for z in (cz - 1, cz + 1):
        v.boite(7, 1, z, 7, 3, z, RONDIN + "[axis=y]"); v.pose(7, 0, z, "d:pierre_sable")
    v.pose(7, 3, cz, RONDIN + "[axis=z]")
    DG.poutre(v, 3, 2, cz, "east", "1x2", 9, "bois")
    v.pose(3, 1, cz, "d:pierre_sable"); v.pose(2, 1, cz, "d:pierre_sable_dalle[type=bottom]"); v.pose(3, 0, cz, "d:sable_tasse")
    for y in (5, 4, 3):
        v.pose(cx, y, cz, "chain") if v.lire(cx, y, cz) <= 1 else None
    v.pose(cx, 2, cz, "u:seau_corde[facing=south]")
    # auge
    D.bassin(v, 4, 7, 10, 9, 1, "d:pierre_sable", "d:pierre_sable", None)
    v.pose(4, 1, 7, "d:pierre_sable_escalier[facing=south,half=bottom]"); v.pose(10, 1, 9, "d:pierre_sable_dalle[type=bottom]")
    v.pose(12, 1, 8, "d:jarre[taille=grand]"); v.pose(13, 1, 7, "d:petite_jarre"); v.pose(14, 1, 3, "d:pierre_sable_escalier[facing=east,half=bottom]"); v.pose(14, 1, 4, "d:pierre_sable_escalier[facing=east,half=bottom]")
    v.conteneur(14, 1, 6, "t2_seau", "west")
    v.entree(12, 10)
