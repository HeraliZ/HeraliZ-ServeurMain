"""ClashWar 2v2 "Cité du Kombinat" (clashwar_2v2_kombinat), 75 x 107, new and simple plan of 24/12: a building site.

In the centre an unfinished concrete building: open ground floor on pillars, one bare deck above, one stair per team. Lanes of beaten earth on
both sides, a paved yard in front of each site office (spawn, side doors only). One tower crane per half as a landmark, a few trees along the
fence. Materials: shuttered concrete, brick infill, pale slabs, earth. Usage: python generer_kombinat.py
"""
import xl_carte as K
from simple import *  # noqa: F401,F403

BETON, DALLE, BORD, BRIQUE = D + "beton_banche", D + "beton_piste", M + "smooth_stone", M + "gray_terracotta"
TOLE, BUNGALOW, PLAT = M + "pink_wool", D + "bardage_blanc", M + "sponge"
TERRE, HERBE, JAUNE = M + "coarse_dirt", M + "grass_block", M + "yellow_terracotta"

K.init(75, 30, 107, {JAUNE: D + "panneau_polaire_rouge"}, {}, graine=14)
K.ENCEINTE.update(mur=TOLE, poteau=BORD, socle=BETON, chaperon=M + "smooth_stone")
K.ESSENCES["large"] = ("chene_2", "platane_2")


def couvert_haut(x0, z0, x1, z1):
    """Low brick wall of the next floor, on the deck: two blocks and a coping, no one shoots over it."""
    bloc(x0, S + 4, z0, x1, S + 5, z1, BRIQUE)
    bloc(x0, S + 6, z0, x1, S + 6, z1, dalle(BORD, "bottom"))


def immeuble():
    """Unfinished building x 25..49, z 43..63: pillars every eight blocks, deck at y S+3 (one stands at S+4), written whole."""
    sol(24, 42, 50, 53, DALLE)
    for x in (25, 33, 41, 49):
        for z in (43, 53):
            bloc(x, S, z, x, S + 2, z, BETON)
    bloc(25, S + 3, 43, 49, S + 3, 63, BETON)
    bloc(26, S + 3, 44, 48, S + 3, 62, BORD)
    # a long wall under the deck: no shot from one yard to the other
    bloc(33, S, 53, 41, S + 2, 53, BRIQUE)
    # walls of the ground floor, one per corner room
    bloc(33, S, 44, 33, S + 2, 47, BRIQUE)
    # stair of team A, in the west bay, rising south
    escalier(28, 45, "south", 4, BETON + "_escalier", BETON, largeur=2)
    vide(27, S + 3, 45, 28, S + 6, 48)
    # deck: a parapet toward the yard with two gaps, a rail toward the lanes, two short walls in the middle
    for x in range(26, 49):
        if x not in (27, 28, 36, 37, 38):
            pose(x, S + 4, 43, BETON)
    for z in range(43, 64):
        pose(25, S + 4, z, garde_corps("west"))
        pose(49, S + 4, z, garde_corps("east"))
    pose(25, S + 4, 43, BETON)
    pose(49, S + 4, 43, BETON)
    for z in range(45, 49):
        pose(26, S + 4, z, garde_corps("east"))
        pose(29, S + 4, z, garde_corps("west"))
    couvert_haut(33, 49, 38, 49)
    # starter bars of the next floor
    for x in (33, 41):
        bloc(x, S + 5, 43, x, S + 6, 43, M + "iron_bars")
    neons([(29, 50), (37, 47), (45, 47), (45, 51), (37, 51)], S + 2)


def grue(x=60, z=27):
    """Tower crane: concrete base (a cover three blocks high), mast, jib along x. The landmark of each half; nobody climbs it."""
    bloc(x - 2, S, z - 2, x + 2, S + 2, z + 2, BETON)
    for (dx, dz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        bloc(x + dx, S + 3, z + dz, x + dx, S + 20, z + dz, JAUNE)
    for y in range(S + 6, S + 21, 4):
        bloc(x - 1, y, z - 1, x + 1, y, z + 1, JAUNE)
    bloc(x - 1, S + 21, z - 1, x + 1, S + 21, z + 1, JAUNE)
    bloc(x - 20, S + 21, z, x + 8, S + 21, z, JAUNE)
    bloc(x + 6, S + 19, z - 1, x + 8, S + 20, z + 1, BETON)
    bloc(x - 18, S + 14, z, x - 18, S + 20, z, etat(M + "chain", axis="y", waterlogged="false"))


def construire():
    terrain(TERRE)
    sol(22, 2, 52, 41, DALLE)
    for z in range(2, 42):
        pose(21, G, z, BORD)
        pose(53, G, z, BORD)
    # grass at the foot of the fence, five trees
    bloc(2, G, 2, 5, G, 53, HERBE)
    bloc(69, G, 2, 72, G, 53, HERBE)
    K.enceinte()
    batiment(29, 2, 45, 9, 4, BUNGALOW, BETON, BORD, D + "linoleum_gris", ouvertures=(("o", 5, 6, 3), ("e", 5, 6, 3)), toit=PLAT, couronne=BORD)
    neons([(32, 5), (37, 5), (42, 5)], S + 3)
    clarte(30, 3, 44, 8, S + 2, 3)
    immeuble()
    grue()
    # yard: a brick screen beside each exit of the office, a long low wall, two low blocks
    couvert(22, 11, 27, 11, 3, BRIQUE)
    couvert(47, 11, 52, 11, 3, BRIQUE)
    couvert(29, 22, 45, 22, 2, BRIQUE)
    couvert(26, 33, 29, 33, 1.5, BETON)
    couvert(44, 31, 47, 31, 1.5, BETON)
    # west lane: site cabin, a low block, two walls one after the other
    bloc(8, S, 17, 11, S + 2, 23, TOLE)
    bloc(8, S + 3, 17, 11, S + 3, 23, dalle(BORD, "bottom"))
    couvert(14, 28, 17, 28, 1.5, BETON)
    couvert(2, 37, 12, 37, 3, BRIQUE)
    couvert(13, 47, 24, 47, 3, BRIQUE)
    # east lane: a wall, the crane, a pile of crates, a low block
    couvert(63, 16, 72, 16, 3, BRIQUE)
    caisse(66, 38)
    couvert(54, 38, 57, 38, 1.5, BETON)
    for (x, z) in ((4, 12), (4, 28), (4, 46), (70, 30), (70, 48)):
        K.planter(x, z, "large")


meta = fiche("clashwar_2v2_kombinat", "Cité du Kombinat", "Kombinat estate", "2v2", "chantier de béton", 22,
             [(35.5, 5.5), (39.5, 5.5)], (30, 3, 44, 8), 64, 7, "generer_kombinat.py")
VOIES = {"ouest": [(27, 5), (14, 14), (13, 40), (12, 53)], "centre": [(27, 5), (24, 30), (30, 42), (29, 53)],
         "est": [(47, 5), (56, 18), (62, 36), (62, 53)]}
SORTIES = [(27, 5), (47, 5)]

if __name__ == "__main__":
    K.construire_carte("clashwar_2v2_kombinat", construire, meta)
