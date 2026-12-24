"""ClashWar 4v4 "Garnison" (clashwar_4v4_garnison), 101 x 125, new and simple plan of 24/12: a garrison under a little snow.

In the centre the barracks: a hall on the ground floor, one upper floor with windows on every side, two stairs per team (one inside, one
outside). A paved parade ground in front of each guardhouse (spawn, side doors only), a vehicle shed one runs through on one side, a
watchtower on the other. Snow lies in patches on the bare ground only: yards and tracks are cleared. Materials: yellow brick, stone, slate, snow.
Usage: python generer_garnison.py
"""
import xl_carte as K
from simple import *  # noqa: F401,F403

MUR, SOCLE, PIERRE, BORD = M + "green_terracotta", D + "beton_banche", M + "stone_bricks", M + "smooth_stone"
PLAT, TOLE, TOIT, BOIS = M + "sponge", D + "tole_grise", M + "deepslate_tile", M + "coal_block"
SOL, NEIGE, PLACE, PISTE = M + "coarse_dirt", D + "neige_tassee", D + "beton_piste", M + "gravel"
SACS, BLANC = "heralizcasino:sacs_sable", D + "enduit_blanc"
CLARTE = etat("light", level="15", waterlogged="false")

K.init(101, 30, 125, {}, {}, graine=52)
K.ENCEINTE.update(mur=MUR, poteau=PIERRE, socle=SOCLE, chaperon=M + "stone_brick")
K.ESSENCES["sapin"] = ("epicea_neige_1", "epicea_neige_5")


def caserne():
    """Barracks x 34..66, z 50..74 (written whole). Floor of the upper level at y S+4, one stands at S+5."""
    batiment(34, 50, 66, 74, 9, MUR, SOCLE, PIERRE, BORD, pas=8, toit=PLAT, couronne=BORD,
             ouvertures=(("n", 47, 53, 3), ("s", 47, 53, 3), ("o", 61, 63, 3), ("e", 61, 63, 3)),
             fenetres=(("n", 37, 39, 6, 7), ("n", 45, 47, 6, 7), ("n", 53, 55, 6, 7), ("n", 61, 63, 6, 7),
                       ("s", 37, 39, 6, 7), ("s", 45, 47, 6, 7), ("s", 53, 55, 6, 7), ("s", 61, 63, 6, 7),
                       ("o", 54, 56, 6, 7), ("o", 68, 70, 6, 7), ("e", 54, 56, 6, 7), ("e", 68, 70, 6, 7)))
    # a stone course at the level of the floor
    for x in range(34, 67):
        for z in (50, 74):
            pose(x, S + 4, z, PIERRE)
    for z in range(50, 75):
        for x in (34, 66):
            pose(x, S + 4, z, PIERRE)
    bloc(35, S + 4, 51, 65, S + 4, 73, BOIS)
    # white ceiling under the roof
    bloc(35, S + 8, 51, 65, S + 8, 73, BLANC)
    # hall: three walls, no shot from door to door
    bloc(45, S, 62, 55, S + 3, 62, MUR)
    bloc(40, S, 59, 40, S + 3, 65, MUR)
    bloc(60, S, 59, 60, S + 3, 65, MUR)
    # inner stair of team A, along the north wall
    escalier(37, 51, "east", 5, M + "spruce", BOIS)
    vide(37, S + 4, 51, 41, S + 7, 52)
    for x in range(37, 42):
        pose(x, S + 5, 53, garde_corps("north"))
    for z in (51, 52):
        pose(36, S + 5, z, garde_corps("east"))
    # outer stair of team A, along the west wall, and its door
    escalier(33, 53, "south", 5, SOCLE + "_escalier", SOCLE)
    bloc(32, S, 58, 33, S + 4, 59, SOCLE)
    for z in (58, 59):
        pose(32, S + 5, z, garde_corps("west"))
    pose(33, S + 5, 59, garde_corps("south"))
    pose(32, S + 5, 59, garde_corps("south", "west"))
    vide(34, S + 5, 58, 34, S + 7, 58)
    # upper floor: two short walls, low sandbags to crouch behind
    bloc(43, S + 5, 58, 48, S + 7, 58, MUR)
    for (x0, x1, z) in ((55, 58, 56), (49, 51, 62), (36, 38, 66)):
        bloc(x0, S + 5, z, x1, S + 5, z, SACS)
        bloc(x0, S + 6, z, x1, S + 6, z, dalle(BORD, "bottom"))
    neons([(x, z) for x in (37, 43, 50, 57, 63) for z in (55, 69)] + [(37, 62), (63, 62)], S + 3)
    neons([(x, z) for x in (37, 43, 50, 57, 63) for z in (55, 62, 69)], S + 7)
    # and unseen lights between them: as clear inside as outside, the same in every corner
    for x in range(36, 66, 4):
        for z in (52, 57, 60, 64, 67, 72):
            for y in (S + 2, S + 6):
                if K.W.get(x, y, z) is None:
                    pose(x, y, z, CLARTE)


def hangar():
    """Vehicle shed x 6..20, z 26..39: a door at each end, not opposite each other."""
    batiment(6, 26, 20, 39, 5, TOLE, SOCLE, BORD, BORD, ouvertures=(("n", 8, 11, 4), ("s", 15, 18, 4)))
    toit_pente(6, 26, 20, 39, S + 5, TOIT, TOLE, axe="z")
    caisse(8, 34)
    neons([(9, 30), (17, 30), (9, 36), (17, 36)], S + 4)


def mirador(x=86, z=30):
    """Watchtower: four legs on a base (a cover), a cabin under a slate roof. The landmark of each half; nobody climbs it."""
    bloc(x - 2, S, z - 2, x + 2, S + 1, z + 2, SOCLE)
    for dx in (-2, 2):
        for dz in (-2, 2):
            bloc(x + dx, S + 2, z + dz, x + dx, S + 14, z + dz, M + "spruce_log")
    bloc(x - 2, S + 10, z - 2, x + 2, S + 10, z + 2, BOIS)
    for i in range(-2, 3):
        for (a, b) in ((i, -2), (i, 2), (-2, i), (2, i)):
            pose(x + a, S + 11, z + b, BOIS)
    toit_pente(x - 2, z - 2, x + 2, z + 2, S + 14, TOIT, BOIS)


def neige():
    """Snow left in wide patches on the ground, never on a yard, a track or a floor."""
    for x in range(2, K.SX - 2):
        for z in range(2, (K.SZ + 1) // 2):
            if K.W.get(x, G, z) == SOL and K._bruit(x, z, 13, 5) + 0.25 * K._bruit(x, z, 5, 9) > 0.62:
                pose(x, G, z, NEIGE)


def construire():
    terrain(SOL)
    sol(31, 2, 69, 49, PLACE, BORD)
    # cleared tracks: one along each lane, one across the middle
    bloc(12, G, 2, 18, G, 62, PISTE)
    bloc(82, G, 2, 88, G, 62, PISTE)
    bloc(2, G, 56, 98, G, 62, PISTE)
    K.enceinte()
    batiment(38, 2, 62, 11, 4, MUR, SOCLE, PIERRE, BORD, pas=8, ouvertures=(("o", 6, 7, 3), ("e", 8, 9, 3)), toit=PLAT, couronne=BORD)
    neons([(42, 6), (50, 6), (58, 6)], S + 3)
    caserne()
    hangar()
    mirador()
    # parade ground: a screen beside each exit, a long low wall, two rows of sandbags
    couvert(34, 12, 34, 25, 3, MUR)
    couvert(66, 12, 66, 25, 3, MUR)
    couvert(40, 26, 60, 26, 2, MUR)
    # north to south: nobody holds the whole half from one fence; and two short walls that shelter the door of the barracks
    couvert(40, 29, 40, 37, 3, MUR)
    couvert(60, 38, 60, 46, 3, MUR)
    couvert(45, 47, 45, 49, 3, MUR)
    couvert(55, 47, 55, 49, 3, MUR)
    couvert(33, 42, 36, 42, 1.5, SACS)
    couvert(63, 32, 66, 32, 1.5, SACS)
    # west lane: the shed, two walls one after the other, sandbags
    couvert(20, 20, 23, 20, 1.5, SACS)
    couvert(2, 44, 19, 44, 3, MUR)
    couvert(20, 53, 31, 53, 3, MUR)
    # east lane: a wall, the watchtower, crates, sandbags
    couvert(83, 18, 98, 18, 3, MUR)
    couvert(76, 27, 79, 27, 1.5, SACS)
    caisse(92, 37)
    couvert(76, 44, 84, 44, 3, MUR)
    for (x, z) in ((5, 9), (24, 8), (25, 32), (25, 45), (4, 50), (95, 9), (75, 8), (95, 27), (74, 38), (95, 46), (91, 53)):
        K.planter(x, z, "sapin")
    neige()


meta = fiche("clashwar_4v4_garnison", "Garnison", "Garrison", "4v4", "garnison sous un peu de neige", 24,
             [(44.5, 6.5), (48.5, 6.5), (52.5, 6.5), (56.5, 6.5)], (39, 3, 61, 10), 80, 9, "generer_garnison.py")
VOIES = {"ouest": [(36, 6), (15, 18), (9, 28), (17, 40), (24, 46), (17, 54), (12, 62)],
         "centre": [(36, 6), (37, 24), (43, 44), (50, 51), (43, 61)],
         "est": [(64, 8), (78, 18), (80, 36), (88, 44), (88, 62)]}
SORTIES = [(36, 6), (64, 8)]

if __name__ == "__main__":
    K.construire_carte("clashwar_4v4_garnison", construire, meta)
