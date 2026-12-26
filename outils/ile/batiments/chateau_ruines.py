"""Ruines du château : enceinte de 58 x 58, fossé et pont-levis, châtelet, quatre tours (une effondrée, une habitée), donjon éventré, logis, chapelle, écuries, forge, cave et cachots."""
import math
import sys
from pathlib import Path

for _p in (str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from _chateau import BOIS, CB, CM, DAL, DALC, PB, PC, Ruine, coulee, esc, lisser  # noqa: E402,F401
from diagonales import poutre  # noqa: E402
from registre import batiment  # noqa: E402

LOG = "stripped_spruce_log[axis=%s]"
ARD, ARDE = "deepslate_tiles", "deepslate_tile_stairs"
JX, JZ = 41, 43                                                       # puits
CX, CZ = 25, 36                                                       # grand chêne


def percer(v, x0, z0, x1, z1, y=1, h=2):
    v.vide(x0, y, z0, x1, y + h - 1, z1)


# ---------------------------------------------------------------------- dehors et enceinte
def fosse(s):
    v = s.v
    for x in range(v.l):
        bout = min(x + 1, v.l - x)
        for z in range(60, 70):
            n3, n1 = s.e(x, z)
            loin = (70 - z) * (1 + min(1.1, max(0, n3 * 1.1)))
            pres = 2.6 + (z - 59) * 1.3
            p = int(round(min(5 + .3 * n1, loin, pres, bout)))
            if p < 1:
                continue
            v.vide(x, -p + 1, z, x, 2, z)
            m = "grass_block" if n1 < .5 and p < 4 or n3 < -.3 else "moss_block" if n1 > 1.3 else "coarse_dirt" if p < 5 else "mud" if n3 > .9 else "coarse_dirt"
            v.pose(x, -p, z, m)
            v.pose(x, -p - 1, z, "dirt")


def enceinte(s):
    v = s.v
    s.courtine("z", 4, 59, 4, 3, -1, 7, [(46, 5.2, 1.15)], -3)
    s.courtine("z", 4, 59, 59, 3, 1, 7, [(14, 7, .95)], -9)
    s.courtine("x", 4, 61, 4, 3, -1, 7, [(54, 6, .85), (19, 2.3, .9)], -9)
    s.courtine("x", 4, 61, 57, 3, 1, 7, [(48, 2.6, .9)], -6)
    v.volee(20, 1, 55, "west", 7, "stone_brick_stairs", 2, sous=PB)     # escalier de pierre vers le chemin de ronde (z 55 et 54)
    for x in (12, 17, 44, 53):                                           # contreforts du front d'entrée
        v.boite(x, -5, 60, x, 3, 60, PB)
        v.pose(x, 4, 60, esc("north"))


def tours(s):
    v = s.v
    # au sud-ouest : la tour habitée, toit d'ardoise en poivrière
    s.tour(8, 55, 5.35, 1.7, 12, (0, 7, 12), -6, erode=0)
    v.volee(6, 1, 58, "east", 5, "spruce_stairs", sous=BOIS)
    v.volee(10, 6, 57, "north", 2, "spruce_stairs", sous=BOIS)
    v.volee(6, 8, 52, "east", 5, "spruce_stairs", sous=BOIS)
    percer(v, 8, 49, 8, 51)
    percer(v, 5, 49, 6, 51, 8); percer(v, 5, 52, 5, 52, 8)
    percer(v, 12, 57, 13, 57, 8)
    poivriere(s, 8, 55, 15)
    # au nord-ouest : couronne écroulée, à ciel ouvert
    s.tour(8, 8, 5.35, 1.7, 13, (0, 7), -4, manque=lambda x, z: 3.2 - .55 * ((x - 8) + (z - 8)) if (x - 8) + (z - 8) < 4 else 0)
    v.volee(6, 1, 11, "east", 5, "spruce_stairs", sous=BOIS)
    v.volee(10, 6, 10, "north", 2, "spruce_stairs", sous=BOIS)
    percer(v, 11, 5, 14, 6, 8); percer(v, 5, 11, 6, 14, 8); percer(v, 12, 9, 14, 9)
    # au sud-est : basse et creuse
    s.tour(57, 55, 5.35, 1.7, 11, (0, 7), -6, manque=lambda x, z: 1.5 + .5 * ((x - 57) + (z - 55)) if (x - 57) + (z - 55) > -2 else 0)
    v.volee(55, 1, 58, "east", 5, "spruce_stairs", sous=BOIS)
    v.volee(59, 6, 57, "north", 2, "spruce_stairs", sous=BOIS)
    percer(v, 59, 49, 60, 52, 8); percer(v, 51, 57, 53, 57, 8); percer(v, 51, 54, 53, 54)
    for x, z in ((54, 53), (55, 52), (55, 53), (56, 53), (56, 52), (54, 54)):   # plancher crevé
        v.pose(x, 7, z, "air")
    # au nord-est : effondrée, il ne reste que la coque du dehors
    s.tour(57, 8, 5.35, 1.7, 12, (0,), -10, manque=lambda x, z: 3 + 5 * max(0, ((57 - x) + (z - 8)) / 5 + .5), creneaux=False)
    for x, y, z, f in ((8, 9, 60, "south"), (3, 9, 55, "west"), (8, 3, 60, "south"), (3, 3, 55, "west"), (3, 9, 8, "west"), (8, 9, 3, "north"), (3, 3, 8, "west"),
                       (57, 9, 60, "south"), (62, 9, 55, "east"), (57, 3, 60, "south"), (62, 3, 55, "east")):
        s.meurtriere(x, y, z, f)
    for c in (16, 31, 40):                                               # archères des courtines
        s.meurtriere(4, 3, c, "west")
    for c in (24, 32, 40):
        s.meurtriere(61, 3, c, "east")
    s.meurtriere(16, 3, 59, "south"); s.meurtriere(48, 3, 59, "south")


def poivriere(s, cx, cz, y0):
    """Toit conique d'ardoise, crevé sur un côté : on voit les chevrons."""
    v = s.v
    for a in range(0, 360, 45):                                          # poteaux sur les merlons
        x, z = cx + int(round(4.9 * math.cos(math.radians(a)))), cz + int(round(4.9 * math.sin(math.radians(a))))
        for y in (13, 14):
            v.pose(x, y, z, PB if y == 13 else "stripped_spruce_log")
    for k in range(8):
        r = 6.3 - k * .82
        for x in range(cx - 7, cx + 8):
            for z in range(cz - 7, cz + 8):
                d = math.hypot(x - cx, z - cz)
                if not v.dedans(x, y0 + k, z) or d > r or d <= r - 1.45 and k < 7:
                    continue
                an = math.degrees(math.atan2(z - cz, x - cx))
                n3, n1 = s.e(x, z)
                if -78 + 5 * n1 < an < 6 + 5 * n1 and k < 5:              # trou, côté cour
                    if abs((an + 180) % 28 - 14) < 6 and d > r - .9:
                        v.pose(x, y0 + k, z, "spruce_slab[type=%s]" % ("bottom" if k % 2 else "top"))
                    continue
                if d > r - .85 and k < 7:
                    f = ("west" if x > cx else "east") if abs(x - cx) >= abs(z - cz) else ("north" if z > cz else "south")
                    v.pose(x, y0 + k, z, "%s[facing=%s,half=bottom]" % (ARDE, f))
                else:
                    v.pose(x, y0 + k, z, ARD)
    v.pose(cx, y0 + 8, cz, "cobblestone_wall"); v.pose(cx, y0 + 9, cz, "iron_bars")


def chatelet(s):
    v = s.v
    for cx, m in ((25, None), (39, lambda x, z: max(0, (x - 39) * .9 + 1.2))):
        s.tour(cx, 59, 4.35, 1.7, 12, (0, 7, 12), -6, manque=m, erode=.4)
    v.boite(28, -6, 52, 36, 12, 61, PB)
    v.vide(30, 1, 52, 34, 5, 61)
    s.voute_z(30, 34, 52, 61, 5)
    v.boite(30, 0, 52, 34, 0, 61, CB)
    v.vide(30, 8, 54, 34, 11, 60); v.boite(30, 7, 54, 34, 7, 60, BOIS); v.boite(30, 10, 60, 34, 11, 60, PB)
    for x in (28, 29, 35, 36):
        percer(v, x, 59, x, 59, 8)
    for cx in (25, 39):
        percer(v, cx, 54, cx, 56)
        v.boite(cx, 1, 61, cx, 12, 61, "ladder[facing=north]")
        for f, a, c in (("south", cx, 63), ("west" if cx == 25 else "east", cx - 4 if cx == 25 else cx + 4, 60)):
            s.meurtriere(a, 3, c, f, 2); s.meurtriere(a, 9, c, f, 2)
    percer(v, 20, 58, 22, 58, 8); percer(v, 42, 58, 44, 58, 8)
    for x in range(29, 36):                                              # mâchicoulis
        v.pose(x, 11, 62, esc("north", True)); v.pose(x, 12, 62, PB if x % 2 else DAL)
        if x % 3 != 2:
            v.pose(x, 13, 62, PB)
    for x in range(28, 37):
        if x % 3 and s.e(x, 52)[0] < .8:
            v.pose(x, 13, 52, PB)
    s.meurtriere(31, 9, 61, "south", 1); s.meurtriere(33, 9, 61, "south", 1)
    v.vide(31, 8, 52, 33, 10, 53)                                        # baie sur la cour
    v.pose(31, 10, 52, esc("west", True)); v.pose(33, 10, 52, esc("east", True)); v.boite(31, 8, 52, 33, 8, 52, "stone_brick_wall")
    v.pose(32, 7, 61, "chiseled_stone_bricks")
    v.boite(30, 4, 60, 34, 4, 60, "iron_bars"); v.boite(31, 5, 60, 33, 5, 60, "iron_bars"); v.boite(33, 3, 60, 34, 3, 60, "iron_bars")   # herse coincée de travers
    v.boite(30, 1, 55, 30, 4, 56, BOIS); v.pose(30, 4, 56, "air")          # un vantail encore debout contre le mur
    v.boite(31, 9, 60, 33, 9, 60, LOG % "x"); v.pose(30, 8, 60, "spruce_fence"); v.pose(34, 8, 60, "spruce_fence"); v.pose(30, 9, 60, LOG % "y"); v.pose(34, 9, 60, LOG % "y")
    v.pose(32, 8, 60, "chain")


def pont(s):
    """Pont-levis tombé : tablier affaissé, planches manquantes, une chaîne rompue ; des survivants ont remis des planches."""
    v = s.v
    for z in range(62, 70):
        bas = 64 <= z <= 67
        for x in range(30, 35):
            if (x, z) in ((30, 64), (30, 65), (31, 65), (30, 66), (34, 67), (31, 66), (34, 63)):
                continue
            v.pose(x, 0, z, "spruce_slab[type=%s]" % ("bottom" if bas else "top"))
    for x in (30, 34):                                                   # longerons
        v.boite(x, -1, 62, x, -1, 69, "stripped_spruce_log[axis=z]")
    v.vide(30, -1, 64, 30, -1, 66)
    v.pose(30, -2, 64, "stripped_spruce_log[axis=z]"); v.pose(30, -3, 65, "stripped_spruce_log[axis=z]"); v.pose(30, -4, 66, "stripped_spruce_log[axis=z]")
    v.boite(30, -4, 68, 34, -1, 69, PB); v.boite(29, -4, 69, 35, 0, 69, PB); v.boite(30, 0, 69, 34, 0, 69, BOIS)   # culée
    v.boite(29, 4, 62, 29, 7, 62, "chain"); v.pose(29, 1, 69, "chain[axis=z]"); v.boite(35, 6, 62, 35, 7, 62, "chain"); v.pose(35, 1, 69, "chain[axis=x]")


# ---------------------------------------------------------------------- donjon
def donjon(s):
    v = s.v
    X0, X1, Z0, Z1 = 26, 40, 4, 18
    v.boite(X0, -3, Z0, X1, 21, Z1, PB)
    for x, z in ((25, 3), (39, 3), (25, 17)):                             # contreforts d'angle
        v.boite(x, -3, z, x + 2, 19, z + 2, PB)
        for a in range(x, x + 3):
            for c in range(z, z + 3):
                if not (X0 <= a <= X1 and Z0 <= c <= Z1):
                    v.pose(a, 20, c, DAL)
    v.boite(X0, 5, Z1 + 1, X1 - 1, 5, Z1 + 1, "air")
    for y0, y1 in ((1, 6), (8, 11), (13, 16), (18, 29)):
        v.vide(28, y0, 6, 38, y1, 16)
    v.boite(28, 0, 6, 38, 0, 16, PB)
    for y in (7, 12, 17):
        v.boite(28, y, 6, 38, y, 16, BOIS)
        for x in (30, 33, 36):
            v.boite(x, y - 1, 6, x, y - 1, 16, LOG % "z")
    for x in range(X0, X1 + 1):                                          # couronne
        for z in range(Z0, Z1 + 1):
            if (x in (X0, X1) or z in (Z0, Z1)):
                n3, n1 = s.e(x, z)
                if n3 < 1.1:
                    v.pose(x, 22, z, PB)
                    if (x + z) % 4 in (0, 1, 2) and n3 < .7:
                        v.pose(x, 23, z, PB)
    # escaliers
    v.volee(28, 1, 15, "north", 7, "spruce_stairs", sous=BOIS)
    v.volee(33, 8, 6, "east", 5, "spruce_stairs", sous=BOIS)
    v.volee(28, 13, 15, "north", 5, "spruce_stairs", sous=BOIS)
    v.volee(32, 18, 6, "west", 4, "spruce_stairs", sous=BOIS); v.pose(28, 21, 6, BOIS)
    # portes et fenêtres
    percer(v, 30, 17, 31, 18, 1, 3); v.boite(30, 3, 17, 30, 3, 18, esc("west", True)); v.boite(31, 3, 17, 31, 3, 18, esc("east", True))
    percer(v, 26, 6, 27, 6, 8); percer(v, 39, 6, 40, 6, 8)
    for y in (8, 13, 18):
        s.baie_gothique(26, y + 1, 11, "west", 1, 2)
        s.baie_gothique(33, y + 1, 4, "north", 1, 2) if y != 8 else None
        s.baie_gothique(31, y, 18, "south", 2, 2)
        s.baie_gothique(40, y + 1, 9, "east", 1, 2)
    for x, z, f in ((26, 13, "west"), (36, 4, "north"), (40, 11, "east")):
        s.meurtriere(x, 3, z, f, 2)
    v.boite(30, 8, 5, 31, 9, 5, "air"); v.boite(30, 10, 5, 31, 10, 5, "stone_brick_stairs[facing=north,half=top]")   # cheminée dans l'épaisseur du mur
    v.boite(30, 8, 4, 31, 9, 4, CB)
    # pilier et voûte de la salle basse
    v.boite(33, 1, 11, 33, 6, 11, PB); v.pose(33, 6, 11, "chiseled_stone_bricks")
    for f, a, c in (("west", 34, 11), ("east", 32, 11), ("north", 33, 12), ("south", 33, 10)):
        v.pose(a, 5, c, esc(f, True)); v.pose(a, 1, c, esc(f))
    # l'angle éventré, du sol à la couronne
    g = s.bruit(2.0)
    for y in range(1, 26):
        w = -9 if y < 2 else 2.4 + (y - 2) * .44
        for x in range(28, X1 + 1):
            for z in range(6, Z1 + 1):
                d = (X1 - x) + (Z1 - z)
                b = 1.1 * g[(z + 2 * y) % v.p, (x + y) % v.l]
                mur = x >= 39 or z >= 17
                if d < w + b - (0 if mur else 2.6 + .7 * ((x + z) % 3 == 0)):
                    if mur or y in (7, 12, 17, 6, 11, 16):
                        if not (v.nom_de(x, y, z).startswith("minecraft:stripped") and d > w - 4.2):
                            v.pose(x, y, z, "air")
                elif mur and d < w + b + 1.4 and v.lire(x, y, z) > 1 and "stone_bricks" in v.nom_de(x, y, z):
                    v.pose(x, y, z, CB)
    for y in (7, 12, 17):                                                 # cordons d'étage, interrompus par la brèche
        for k in range(X0, X1 + 1):
            for a, c, b, d in ((k, Z1 + 1, k, Z1), (k, Z0 - 1, k, Z0)):
                if v.lire(b, y, d) > 1:
                    s.bandeau(a, y, c)
        for k in range(Z0, Z1 + 1):
            for a, c, b, d in ((X1 + 1, k, X1, k), (X0 - 1, k, X0, k)):
                if v.lire(b, y, d) > 1:
                    s.bandeau(a, y, c)
    for x, y, z in ((35, 17, 9), (36, 17, 9), (36, 17, 10), (34, 17, 12), (34, 17, 13), (33, 17, 13), (33, 17, 14), (35, 17, 13), (34, 17, 14), (33, 17, 12), (35, 17, 12)):
        v.pose(x, y, z, "air")                                             # dernier plancher à moitié parti


# ---------------------------------------------------------------------- logis
def logis(s):
    v = s.v
    v.boite(47, -1, 21, 58, 0, 46, PB)
    v.murs(47, 1, 21, 58, 7, 46, PB)
    v.vide(58, 1, 22, 58, 7, 45)
    v.boite(47, 1, 29, 58, 7, 29, PB)
    for z in (21, 29, 46):                                               # pignons
        for k in range(6):
            v.boite(48 + k, 8 + k, z, 58 - k, 8 + k, z, PB)
    for z in (22, 28, 34, 40, 45):
        v.boite(46, 0, z, 46, 4, z, PB); v.pose(46, 5, z, esc("east"))
    # pignon sud : grande baie, pointe cassée
    s.baie_gothique(52, 3, 46, "south", 3, 5, 1, True)
    for x in range(53, 59):
        for y in range(9, 14):
            if (x - 53) + (y - 9) * 1.1 > 3.6 + s.e(x, y)[1]:
                v.pose(x, y, 46, "air")
    # ouvertures sur la cour
    percer(v, 47, 37, 47, 38, 1, 3); v.pose(47, 4, 37, esc("north", True)); v.pose(47, 4, 38, esc("south", True)); v.boite(47, 5, 37, 47, 5, 38, PB)
    for z in (32, 35, 42, 44):
        s.baie_gothique(47, 3, z, "west", 1, 3, 1)
    s.baie_gothique(47, 2, 26, "west", 1, 2, 1); percer(v, 47, 24, 47, 24)
    percer(v, 49, 29, 50, 29); v.pose(49, 3, 29, esc("west", True)); v.pose(50, 3, 29, esc("east", True))
    # cheminée monumentale, sa souche dépasse du toit
    v.boite(51, 1, 28, 55, 7, 30, PB); v.vide(52, 1, 30, 54, 3, 30); v.boite(52, 1, 29, 54, 3, 29, CB); v.vide(52, 1, 28, 54, 2, 28); v.boite(52, 3, 28, 54, 3, 28, "stone_brick_slab[type=top]")
    v.boite(51, 1, 31, 51, 3, 31, PB); v.boite(55, 1, 31, 55, 3, 31, PB); v.boite(51, 4, 31, 55, 4, 31, PB)
    v.boite(51, 5, 31, 55, 5, 31, esc("north")); v.boite(52, 8, 28, 54, 16, 30, PB); v.vide(53, 4, 29, 53, 16, 29)
    v.boite(52, 17, 28, 54, 17, 30, DAL); v.pose(53, 17, 29, "air"); v.pose(54, 16, 30, "air"); v.pose(54, 17, 30, "air"); v.pose(54, 17, 29, "air"); v.pose(54, 15, 30, DAL)
    poutre(v, 52, 1, 30, "east", "plate_bas", 2, "bois"); v.pose(54, 1, 30, "d:couche_litiere[niveau=2]"); v.pose(53, 1, 28, "d:couche_litiere[niveau=1]"); v.pose(52, 1, 28, "d:jarre[taille=petit]")
    # charpente à nu : fermes tous les trois blocs, pannes, faîtière
    for z in (31, 34, 37, 40, 43):
        if z != 40:
            poutre(v, 48, 8, z, "east", "1x1", 5, "bois")
        else:
            poutre(v, 48, 8, z, "east", "1x1", 2, "bois")
        poutre(v, 58, 8, z, "west", "1x1", 5, "bois")
        if z not in (37, 43):
            poutre(v, 49, 8, z, "east", "plate", 9, "bois")
            v.boite(53, 9, z, 53, 12, z, "spruce_fence")
    v.boite(53, 13, 30, 53, 13, 39, LOG % "z"); v.boite(53, 13, 42, 53, 13, 44, LOG % "z")
    poutre(v, 50, 11, 30, "south", "plate", 9, "bois"); poutre(v, 56, 11, 30, "south", "plate", 15, "bois")
    # toit d'ardoise : entier sur la cuisine, des lambeaux ailleurs
    for z in range(21, 47):
        for k in range(6):
            n3, n1 = s.e(40 + k, z)
            reste = z <= 28 or z in (30, 31) and k < 4 or z >= 44 and k < 2 or 33 <= z <= 36 and k == 0
            trou = z <= 28 and (z - 25) ** 2 + (k - 3) ** 2 < 5 + n1
            for x, f in ((48 + k, "east"), (58 - k, "west")):
                if not reste or trou and f == "east" or z in (21, 29, 46):
                    continue
                if v.libre(x, 8 + k, z) or "poutre" in v.nom_de(x, 8 + k, z):
                    v.pose(x, 8 + k, z, (ARD if k == 5 else "%s[facing=%s,half=bottom]" % (ARDE, f)))
    v.boite(53, 14, 21, 53, 14, 29, "deepslate_tile_slab[type=bottom]")
    v.boite(52, 14, 28, 54, 16, 30, PB); v.vide(53, 14, 29, 53, 16, 29); v.pose(54, 16, 30, "air")
    # chambre au-dessus de la cuisine
    v.boite(48, 5, 22, 58, 5, 28, BOIS); v.boite(51, 5, 28, 55, 5, 28, PB)
    v.volee(54, 1, 22, "east", 5, "spruce_stairs", sous=BOIS)
    v.volee(56, -6, 23, "west", 7, "stone_brick_stairs", sous=PB)          # descente à la cave
    s.baie_gothique(47, 6, 25, "west", 1, 2, 1)


# ---------------------------------------------------------------------- chapelle
def chapelle(s):
    v = s.v
    cx = 12
    for x in range(7, 18):
        for z in range(21, 43):
            abside = z < 26
            d = math.hypot(x - cx, z - 26)
            if abside and d > 5.4:
                continue
            mur = x in (7, 17) or z == 42 or abside and d > 4.45
            v.pose(x, -1, z, PB)
            v.pose(x, 0, z, PB)
            if mur:
                n3, n1 = s.e(x, z)
                h = 8 - max(0, n3 * 1.7 + .4 * n1)
                if z == 42:
                    h = 14 - abs(x - cx) * 1.05 - (0 if x <= cx else (x - cx) * 1.1 + .5 * n1)
                v.boite(x, 1, z, x, int(round(h)), z, PB)
            else:
                v.vide(x, 1, z, x, 14, z)
    for x in range(8, 17):                                               # chœur surélevé
        for z in range(22, 28):
            if v.lire(x, 1, z) == 1:
                v.pose(x, 1, z, "stone_brick_slab[type=bottom]" if z == 27 else PB)
    for z in (29, 34, 39):                                               # contreforts et arcs diaphragmes
        v.boite(18, 0, z, 18, 5, z, PB); v.pose(18, 6, z, esc("west"))
        prof = {4: (1, 8), 3: (7, 9), 2: (9, 10), 1: (10, 11), 0: (11, 12)}
        for k in range(-4, 5):
            if z == 34 and k < 1 or z == 39 and k in (-1, 0, 1, 2):
                if not (z == 39 and k == 2):
                    if not (z == 34 and k == -4):
                        continue
            a, b = prof[abs(k)]
            if z == 34 and k == -4:
                b = 5
            v.boite(cx + k, a, z, cx + k, b, z, PB)
            if abs(k) in (3, 2, 1) and v.libre(cx + k, a - 1, z):
                v.pose(cx + k, a - 1, z, esc("west" if k < 0 else "east", True))
    for z in (31, 32, 36, 37):
        v.vide(17, 3, z, 17, 6, z)
    for z in (31, 36):
        v.pose(17, 6, z, esc("north", True)); v.pose(17, 6, z + 1, esc("south", True))
    for x, z in ((12, 21), (8, 23), (16, 23)):
        for y in range(3, 7):
            if v.dedans(x, y, z) and v.lire(x, y, z) > 1:
                v.pose(x, y, z, "air")
    v.vide(11, 1, 42, 13, 3, 42); v.pose(11, 4, 42, esc("west", True)); v.pose(13, 4, 42, esc("east", True)); v.pose(12, 4, 42, "air")
    v.vide(11, 7, 42, 13, 10, 42); v.boite(12, 7, 42, 12, 9, 42, "stone_brick_wall"); v.pose(11, 10, 42, esc("west", True)); v.pose(13, 10, 42, esc("east", True))
    # autel, pierres tombales
    v.boite(11, 2, 23, 13, 2, 23, PB); v.boite(11, 3, 23, 13, 3, 23, "smooth_stone_slab[type=bottom]")
    v.boite(10, 0, 31, 10, 0, 32, "smooth_stone"); v.boite(14, 0, 36, 14, 0, 37, "smooth_stone"); v.boite(12, 0, 29, 12, 0, 30, "smooth_stone")


# ---------------------------------------------------------------------- communs
def ecuries(s):
    """Appentis contre la courtine nord : quatre stalles, un bout de toit tombé."""
    v = s.v
    v.boite(14, 0, 7, 24, 0, 13, "coarse_dirt")
    for x in range(14, 25):
        for z in range(7, 14):
            n3, n1 = s.e(x, z)
            y2 = 14 - (z - 7)                                             # demi-blocs : 7 au mur, 4 devant
            y = y2 // 2
            if x >= 21 and z >= 10 - (x - 21):
                continue
            v.pose(x, y, z, "d:chaume_dalle[type=%s]" % ("top" if y2 % 2 else "bottom"))
    for x in (14, 17, 20):
        poutre(v, x, 1, 13, "north", "droite", 3, "bois")
    poutre(v, 24, 1, 13, "north", "droite", 2, "bois")
    v.boite(17, 1, 8, 17, 1, 12, BOIS); v.boite(20, 1, 8, 20, 1, 12, BOIS); v.boite(14, 1, 10, 14, 1, 12, BOIS)
    v.pose(14, 1, 8, "air"); v.pose(14, 1, 9, "air")
    poutre(v, 21, 1, 12, "north", "1x1", 5, "bois"); poutre(v, 23, 1, 12, "north", "1x1", 5, "bois")
    for x, z, y in ((21, 11, 2), (22, 11, 2), (22, 10, 3), (21, 10, 3), (23, 10, 3), (22, 12, 1)):    # chaume tombé sur les chevrons
        v.pose(x, y, z, "d:chaume_dalle[type=top]") if v.libre(x, y, z) else None


def forge(s):
    v = s.v
    v.boite(45, 0, 50, 50, 0, 56, CB)
    for x, z, h in [(45, z, 3) for z in range(50, 57)] + [(x, 50, 2) for x in range(46, 50)]:
        n3, n1 = s.e(x, z)
        v.boite(x, 1, z, x, max(1, int(round(h + .6 * n1))), z, CB)
    percer(v, 47, 50, 48, 50, 1, 4)
    v.boite(49, 1, 55, 50, 1, 56, PB); v.pose(49, 2, 55, DAL); v.pose(50, 2, 55, DAL); v.pose(50, 2, 56, "d:couche_litiere[niveau=2]")
    v.boite(49, 4, 55, 50, 4, 56, PB); v.boite(49, 5, 55, 50, 6, 56, PB); v.boite(49, 2, 56, 49, 3, 56, PB)
    v.boite(49, 7, 56, 50, 10, 56, PB)
    v.pose(47, 1, 54, "stripped_oak_log"); v.pose(47, 2, 54, "anvil[facing=north]")
    for x in (45, 48):
        poutre(v, x, 4, 51, "south", "plate", 4, "bois")


def puits(s):
    v, x, z = s.v, JX, JZ
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            d = math.hypot(dx, dz)
            if d < 1.5:
                v.boite(x + dx, -9, z + dz, x + dx, 4, z + dz, "air"); v.pose(x + dx, -10, z + dz, "gravel"); v.boite(x + dx, -9, z + dz, x + dx, -8, z + dz, "water")
            elif d < 2.6:
                v.boite(x + dx, -10, z + dz, x + dx, 0, z + dz, CB); v.pose(x + dx, 1, z + dz, PB if (dx + dz) % 2 or dx * dz else DAL)
    v.pose(x + 2, 1, z + 1, "air"); v.pose(x + 2, 1, z + 2, "air")
    for d in (-2, 2):
        poutre(v, x, 2, z + d, "south", "droite", 3, "bois")
    poutre(v, x, 4, z - 1, "south", "plate", 3, "bois"); v.pose(x, 3, z, "chain"); v.pose(x, 2, z, "u:seau_corde[facing=east]")


# ---------------------------------------------------------------------- dessous
def cave(s):
    """Cave voûtée sous le logis : deux nefs, une file de piliers, le bout sud éboulé."""
    v = s.v
    v.boite(47, -8, 22, 59, -1, 45, PB); v.vide(48, -6, 23, 58, -2, 44); v.boite(48, -7, 23, 58, -7, 44, CB)
    v.volee(56, -6, 23, "west", 7, "stone_brick_stairs", sous=PB)
    v.boite(48, 0, 24, 58, 0, 45, PB)
    for z in range(24, 45):
        for x, f in ((48, "west"), (52, "east"), (54, "west"), (58, "east")):
            v.pose(x, -2, z, esc(f, True))
        v.pose(53, -2, z, PB); v.pose(53, -3, z, PB if z % 4 == 3 else esc("north" if z % 4 == 0 else "south", True) if z % 4 in (0, 2) else "air")
        if z % 4 == 3:
            v.boite(53, -6, z, 53, -3, z, PB)
    # galerie vers les cachots
    v.boite(43, -8, 12, 47, -3, 26, PB); v.vide(45, -6, 21, 47, -4, 25); v.vide(44, -6, 21, 44, -4, 25)
    v.vide(44, -10, 12, 45, -4, 20); v.boite(43, -12, 12, 46, -11, 20, PB); v.boite(43, -11, 12, 43, -3, 20, PB); v.boite(46, -11, 12, 46, -3, 20, PB)
    v.volee(45, -10, 17, "south", 4, "stone_brick_stairs", 2, sous=PB)
    v.boite(44, -7, 12, 45, -7, 16, PB); v.boite(44, -6, 12, 45, -3, 16, PB)


def cachots(s):
    v = s.v
    # salle de garde
    v.boite(39, -12, 4, 48, -6, 13, PB); v.vide(40, -10, 5, 47, -8, 12); v.boite(40, -11, 5, 47, -11, 12, CB)
    v.boite(43, -10, 8, 43, -8, 8, PB)
    for x in range(40, 48):
        v.pose(x, -8, 5, esc("north", True)); v.pose(x, -8, 12, esc("south", True))
    percer(v, 44, 12, 45, 13, -10, 3)
    # couloir et cellules
    v.boite(20, -12, 5, 38, -6, 17, PB)
    v.vide(21, -10, 10, 39, -8, 11); v.boite(21, -11, 10, 39, -11, 11, CB)
    for x0, x1 in ((22, 25), (27, 30), (32, 35)):                        # cellules sud
        v.vide(x0, -10, 13, x1, -8, 16); v.boite(x0, -10, 12, x1, -8, 12, "d:barreaux")
    for x0, x1 in ((22, 26), (28, 31)):                                  # cellules nord
        v.vide(x0, -10, 6, x1, -8, 8); v.boite(x0, -10, 9, x1, -8, 9, "d:barreaux")
    for x, z in ((23, 12), (33, 12)):
        v.porte(x, -10, z, "d:porte_grille", "north")
    v.vide(28, -10, 12, 29, -9, 12); v.vide(24, -10, 9, 24, -9, 9); v.porte(30, -10, 9, "d:porte_grille", "south", ouverte=True)
    # escalier du donjon, le long du mur nord de la salle basse
    v.volee(38, -10, 6, "west", 11, "stone_brick_stairs", sous=None)
    v.vide(39, -10, 6, 39, -8, 6)
    # passage secret : derrière la cellule du fond
    v.vide(32, -10, 7, 33, -9, 7); v.vide(33, -10, 0, 33, -8, 6)
    v.boite(32, -15, 0, 32, -7, 5, CB); v.boite(34, -15, 0, 34, -7, 5, CB); v.boite(33, -7, 0, 33, -7, 5, CB)
    v.boite(33, -11, 4, 33, -11, 7, CB)
    v.volee(33, -14, 0, "south", 4, "cobblestone_stairs", sous=CB)
    v.pose(33, -15, 0, CB)


# ---------------------------------------------------------------------- éboulis
def eboulis(s):
    v = s.v
    def cone(cx, cz, haut, pente, r, x0, z0, x1, z1):
        H = {}
        for x in range(max(0, x0), min(v.l - 1, x1) + 1):
            for z in range(max(0, z0), min(v.p - 1, z1) + 1):
                d = math.hypot(x - cx, z - cz)
                h = haut - pente * d + .55 * s.e(x, z)[1]
                if d < r and h > .3 and v.lire(x, 0, z) != 1 and (v.libre(x, 1, z) or "cobblestone_stairs" in v.nom_de(x, 1, z)):
                    H[(x, z)] = max(.5, h)
        return s.eboulis(lisser(H))
    cone(55, 10, 7.7, .62, 14, 41, 4, 61, 22)
    cone(41, 19, 4.6, .6, 9, 33, 12, 51, 28)
    cone(5, 46, 2.9, .5, 6, 0, 43, 11, 49)
    # dehors, la tour a coulé dans la pente : la suite (hors du volume) est posée par villes/chateau.py, même formule
    for x in range(44, v.l):
        for z in range(0, 24):
            if (x > 61 or z < 4) and (v.libre(x, 1, z) or "_stairs" in v.nom_de(x, 1, z)):
                h = coulee(x, z)
                e = int(math.floor(h * 2))
                if h < -9 or v.lire(x, 7, z) > 1 and h < 1 or max(0, x - 61) + max(0, 4 - z) > 4:      # le coin même est au-dessus du vide
                    continue
                m = CM if s.e(x, z)[0] > .3 else CB
                v.boite(x, min(-7, e // 2), z, x, e // 2, z, m)
                if e % 2 and v.dedans(x, e // 2 + 1, z):
                    v.pose(x, e // 2 + 1, z, ("mossy_" if m == CM else "") + "cobblestone_slab[type=bottom]")


def asseoir(s):
    """Le terrain reste naturel : on dégage la cour au-dessus du sol et on comble dessous, là où il est plus bas que le plancher."""
    v = s.v
    for x in range(4, 62):
        for z in range(4, 60):
            for y in (1, 2, 3):
                if v.lire(x, y, z) == 0:
                    v.pose(x, y, z, "air")
            bas = 6 if x >= 48 and z <= 32 else 2
            for y in range(-bas, 0):
                if v.lire(x, y, z) == 0:
                    v.pose(x, y, z, "dirt")
    for x in range(v.l):                                                  # le pied des murs descend jusqu'au sol, plus bas de 1 à 6 blocs au sud et au nord-ouest
        for z in range(60):
            if (x < 4 or x > 61 or z < 4) and "cobblestone_stairs" in v.nom_de(x, 1, z):
                for y in range(-7, 1):
                    if v.lire(x, y, z) == 0:
                        v.pose(x, y, z, CB)


# ---------------------------------------------------------------------- sol de la cour
def cour(s):
    v = s.v
    A = [((32, 51), (32, 45)), ((32, 45), (34, 36)), ((34, 36), (33, 27)), ((33, 27), (30.5, 19)), ((32, 45), (39, 41)), ((39, 41), (46, 38)), ((31, 47), (20, 47)), ((20, 47), (12, 44)), ((32, 26), (20, 15))]
    def dist(x, z):
        m = 99
        for (a, b), (c, d) in A:
            t = max(0, min(1, ((x - a) * (c - a) + (z - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2)))
            m = min(m, math.hypot(x - a - t * (c - a), z - b - t * (d - b)))
        return m
    for x in range(7, 59):
        for z in range(7, 57):
            if v.lire(x, 0, z):
                continue
            n3, n1 = s.e(x, z)
            d = dist(x, z) - .35 * n1
            r = math.hypot(x - CX, z - CZ)
            m = "grass_block"
            if d < 1.5:
                m = CB if n3 < .7 else CM
            elif d < 2.2:
                m = "coarse_dirt"
            elif r < 4.2 + .6 * n1:
                m = "podzol"
            elif n3 > 1.7:
                m = "coarse_dirt"
            v.pose(x, 0, z, m)


def nature(s):
    import _arbres3d as T
    v = s.v
    T.arbre(v, CX, 1, CZ, "chene", 4, 1)
    s.lierre(0, 0, v.l - 1, v.p - 1, 1.0)
    mou = {"minecraft:grass_block", "minecraft:podzol", "minecraft:coarse_dirt", "minecraft:moss_block"}
    n3, n1, n4 = s.bruit(2.6), s.bruit(1.0), s.bruit(4.0)
    G = s.rg
    pr = [k for k in ((9, 47), (20, 34), (45, 34), (21, 21), (19, 38), (43, 24), (52, 50), (55, 48), (15, 45), (23, 16), (40, 30), (44, 48), (19, 26))]
    for i, (x, z) in enumerate(pr):
        if v.libre(x, 1, z) and v.nom_de(x, 0, z) in mou:
            T.arbre(v, x, 1, z, "buisson", i % 5, i % 4)
    for x, z, k in ((7, 65, 0), (18, 66, 2), (24, 66, 1), (45, 66, 3), (54, 65, 0), (60, 66, 2), (13, 65, 4), (50, 63, 1)):       # ronces du fossé
        for y in range(-5, 2):
            if v.lire(x, y, z) == 1 and v.lire(x, y - 1, z) > 1:
                T.arbre(v, x, y, z, "buisson", k, k % 4)
                break
    import numpy as np
    from scipy import ndimage as nd
    import blocs as B
    plein = np.array([i > 1 and B.DEFS[B.base(i)]["plein"] for i in range(len(B.NOMS))])
    du_mur = nd.distance_transform_edt(~plein[v.a[1 + v.cave]])           # distance au premier mur : la terre s'est amassée au pied, l'herbe y est haute
    for x in range(v.l):
        for z in range(v.p):
            for y in range(-5, 2):
                if v.libre(x, y, z) and v.lire(x, y - 1, z) > 1 and v.nom_de(x, y - 1, z) in mou:
                    break
            else:
                continue
            u, a, c = G.random(), float(n3[z, x]), float(n1[z, x])
            if y == 1 and abs(x - 32) < 7 and 41 < z < 57:                # rien de haut devant le porche : on découvre la cour
                a = min(a, -.2)
            d = float(du_mur[z, x]) if y == 1 and 6 < x < 59 and 6 < z < 57 else 2.0
            niv = int(round(4.8 - 1.5 * d + .9 * c))
            k = .95 * a + .5 * c + (1.0 if d < 2.5 else .15) + (.35 if y < 1 else 0)
            herbe = v.nom_de(x, y - 1, z) != "minecraft:coarse_dirt"
            if niv >= 1 and y == 1 and 6 < x < 59 and 6 < z < 57:
                niv = min(4, niv)
                if u < .42:
                    v.pose(x, y, z, "d:couche_touffe[niveau=%d,sol=herbe,plante=%s]" % (niv, "fougere" if n4[z, x] > .2 else "herbe"))
                elif herbe:
                    v.pose(x, y, z, "d:couche_herbe[niveau=%d]" % niv)
                else:
                    v.pose(x, y, z, "d:couche_terre[niveau=%d]" % niv)
            elif k > 1.45 and u < .8 and v.libre(x, y + 1, z):
                v.plante(x, y, z, "large_fern" if n4[z, x] > .7 else "tall_grass")
            elif k > .45 and u < .72:
                v.pose(x, y, z, "fern" if n4[z, x] > .5 else "grass")
            elif k > -.1 and u < .22:
                v.pose(x, y, z, "d:couche_touffe[niveau=1,sol=herbe,plante=%s]" % ("fougere" if n4[z, x] > .3 else "fleur_blanche" if c > 1.2 else "herbe"))
    for x in range(v.l):                                                  # les éboulis verdissent
        for z in range(v.p):
            for y in range(8, 1, -1):
                if v.lire(x, y, z) > 1:
                    break
                n = v.nom_de(x, y - 1, z)
                if v.lire(x, y, z) in (0, 1) and n in ("minecraft:cobblestone", "minecraft:mossy_cobblestone", "minecraft:gravel") and G.random() < (.2 if "mossy" in n else .09):
                    v.pose(x, y, z, "d:couche_touffe[niveau=%d,sol=herbe,plante=%s]" % (1 + int(G.integers(3)), ("herbe", "fougere", "herbe", "fleur_jaune")[int(G.integers(4))]))
                    break
                if v.lire(x, y - 1, z) > 1:
                    break


@batiment("chateau_ruines", "ruine", (66, 30, 71), niveau=3, zones=("chateau",), cave=15, variantes=1, unique=True, garnir=False,
          note="ruines du château : fossé, châtelet, quatre tours, donjon éventré, logis (camp de survivants), chapelle sans toit, écuries, cave, cachots, passage secret")
def chateau_ruines(v, alea, o):
    s = Ruine(v, 11)
    fosse(s); enceinte(s); tours(s); chatelet(s); donjon(s); logis(s); chapelle(s); ecuries(s); forge(s); cave(s); cachots(s); puits(s)
    cour(s); eboulis(s); asseoir(s)
    s.patiner()
    pont(s)
    if not o.get("nu"):
        import _chateau_meubles as M
        M.meubler(s)
    nature(s)
    v.entree(32, 70, "south", 1)
    v.notes["sol"] = "pilotis"


# ---------------------------------------------------------------------- le passage secret, de l'escalier des cachots au pied de la falaise
@batiment("chateau_passage", "ruine", (15, 31, 36), niveau=5, zones=("chateau",), cave=3, variantes=1, unique=True, garnir=False,
          note="passage secret du château : 25 marches taillées dans la falaise, une cache à mi-pente (le seul T5), sortie derrière la mousse au pied de l'à-pic")
def chateau_passage(v, alea, o):
    s = Ruine(v, 5)
    X = 7
    roche = lambda x, y, z: "mossy_cobblestone" if s.e(x, z + y)[0] > .8 else "stone" if z > 9 and s.e(x + 3, z)[0] > -.4 else CB  # noqa: E731

    def gaine(x0, y0, z0, x1, y1, z1):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    if v.lire(x, y, z) == 0:
                        v.pose(x, y, z, roche(x, y, z))
    for z in range(0, 30):                                                # marches et voûte
        y = 25 - z if z < 10 else 15 if z < 15 else 30 - z
        v.vide(X, y, z, X, y + 3, z)
    v.volee(X, 1, 29, "north", 15, "cobblestone_stairs", sous=None)
    v.volee(X, 16, 9, "north", 10, "cobblestone_stairs", sous=None)
    v.boite(X, 15, 10, X, 15, 14, CB)
    v.vide(X - 1, 16, 10, X, 18, 14); v.boite(X - 1, 15, 10, X, 15, 14, CB)
    v.vide(2, 16, 9, 4, 18, 13); v.boite(2, 15, 9, 4, 15, 13, "stone"); v.vide(5, 16, 12, 5, 17, 12); v.pose(5, 15, 12, CB)      # la cache
    for z in range(0, 30):
        y = 25 - z if z < 10 else 15 if z < 15 else 30 - z
        gaine(X - 1, y - 1, z, X + 1, y + 4, z)
    gaine(1, 14, 8, X + 1, 19, 14)
    # la bouche : une grotte basse sous un rocher en surplomb, au pied de l'à-pic
    for x in range(1, 14):
        for y in range(-3, 9):
            for z in range(25, 35):
                n3, n1 = s.e(x, z + y)
                if ((x - 7) / 5.4) ** 2 + (max(0, y - 1.3) / 5.4) ** 2 + ((z - 29.4) / 4.3) ** 2 < 1 + .22 * n1 and v.lire(x, y, z) in (0, 1) and not (x == X and z < 30):
                    v.pose(x, y, z, "andesite" if s.e(y + 20, z + x)[0] > .9 else "stone")
    v.vide(X - 1, 1, 30, X + 1, 3, 35); v.vide(X - 2, 1, 33, X + 2, 4, 35); v.boite(X - 1, 0, 30, X + 1, 0, 35, "coarse_dirt")
    v.pose(X - 1, 3, 30, "stone"); v.pose(X + 1, 1, 31, "stone"); v.pose(X + 1, 3, 32, "stone")
    for x in range(1, 14):                                                # mousse sur le dessus du rocher
        for z in range(25, 35):
            for y in range(8, 0, -1):
                if v.lire(x, y, z) > 1:
                    if "stone" in v.nom_de(x, y, z) and s.e(x + 9, z)[0] > .1 and v.lire(x, y + 1, z) < 2:
                        v.pose(x, y, z, "d:mousse_sol")
                    break
    for x in range(X - 2, X + 3):
        for z in range(31, 35):
            if v.libre(x, 3, z) and v.lire(x, 4, z) > 1:
                v.pose(x, 3, z, "d:mousse_pendante")
    v.pose(X + 1, 1, 34, "d:rocher[taille=moyen]"); v.pose(X - 2, 1, 34, "d:rocher[taille=petit]")
    v.pose(5, 17, 12, "d:mousse_pendante")
    v.conteneur(2, 16, 10, "t5_coffre_fort_ouvert", "east"); v.conteneur(2, 16, 13, "t4_sac_a_dos", "east")
    v.pose(4, 16, 9, "d:gravats[taille=petit]"); v.pose(3, 16, 13, "d:couche_litiere[niveau=1]")
    s.patiner()
    v.entree(X, 35, "south", 1); v.entree(X, 0, "north", 26)
    v.notes["sol"] = "pilotis"


# ---------------------------------------------------------------------- l'esplanade d'arrivée : parking des visiteurs, tables, panneau
@batiment("chateau_esplanade", "ruine", (32, 6, 18), niveau=2, zones=("chateau",), variantes=1, unique=True, garnir=False,
          note="esplanade du château : parking des anciens visiteurs, coin pique-nique ; le chemin passe au milieu, le sol reste celui du terrain")
def chateau_esplanade(v, alea, o):
    c, m, p = v.conteneur, v.meuble, v.pose
    m(22, 1, 2, "panneau_affichage", "south"); p(25, 1, 2, "d:banc_parc[facing=south]"); m(27, 1, 2, "poubelle_ville", "south")
    c(24, 1, 9, "vehicules_pick_up", "north"); c(29, 1, 10, "vehicules_voiture_civile_1_verte", "south"); m(21, 1, 14, "velo_abandonne", "west")
    m(4, 1, 6, "table_pique_nique", "south"); p(9, 1, 4, "d:banc_parc_casse[facing=west]"); m(3, 1, 9, "poubelle_ville", "east"); m(6, 1, 1, "tronc_couche", "south")
    c(8, 1, 7, "t2_sac_randonnee", "south"); c(27, 1, 6, "t2_glaciere", "east"); m(5, 1, 13, "panneau_direction", "west")
    for x, z, t in ((1, 3, "moyen"), (13, 2, "petit"), (31, 3, "moyen"), (20, 16, "petit"), (2, 12, "petit"), (30, 16, "moyen")):
        p(x, 1, z, "d:rocher[taille=%s]" % t)
    v.entree(18, 17, "south", 1)
    v.notes["sol"] = "pilotis"
