"""ClashWar 1v1 "Dépôt des locomotives" (clashwar_1v1_depot), 61 x 89, new and simple plan of 24/12.

Three lanes: a railway track on each side, a paved yard in the middle. In the centre a brick engine shed with four doors, a gallery on
each side and a footbridge between them: the only high level, one stair per team. Spawns in a closed locker room, side doors only.
Materials: dark brick, beige stone, ballast, slate roof. Usage: python generer_depot.py
"""
import xl_carte as K
import xl_kit as KT
from simple import *  # noqa: F401,F403

BRIQUE, PIERRE, SOCLE = M + "gray_terracotta", M + "brown_concrete", D + "beton_banche"
TOIT, PLAT, BOIS = M + "deepslate_tile", M + "sponge", M + "spruce_planks"
PAVES, BORD, BALLAST = M + "stone_bricks", M + "smooth_stone", M + "gravel"

K.init(61, 28, 89, {M + "brown_terracotta": M + "cyan_terracotta", M + "purple_concrete": D + "carlingue_kaki"}, {}, graine=21)
K.ENCEINTE.update(mur=BRIQUE, poteau=PIERRE, socle=SOCLE, chaperon=M + "stone_brick")


def remise():
    """Engine shed x 20..40, z 35..53 (built whole: it is its own mirror)."""
    batiment(20, 35, 40, 53, 7, BRIQUE, SOCLE, PIERRE, BORD, pas=5,
             ouvertures=(("n", 28, 32, 4), ("s", 28, 32, 4), ("o", 43, 45, 3), ("e", 43, 45, 3)),
             fenetres=(("o", 38, 40, 5, 5), ("o", 48, 50, 5, 5), ("e", 38, 40, 5, 5), ("e", 48, 50, 5, 5)))
    toit_pente(20, 35, 40, 53, S + 7, TOIT, BRIQUE)
    # gallery along both walls, bridge in the middle; floor y S+3, one stands at S+4
    for x0, x1 in ((21, 23), (37, 39)):
        bloc(x0, S + 3, 36, x1, S + 3, 52, BOIS)
    bloc(24, S + 3, 43, 36, S + 3, 45, BOIS)
    for z in list(range(38, 43)) + list(range(46, 53)):
        pose(23, S + 4, z, garde_corps("east"))
    for x in range(24, 37):
        pose(x, S + 4, 43, garde_corps("north"))
    # stair of team A, right behind its door, against the north wall
    escalier(27, 37, "west", 4, M + "spruce", BOIS)
    vide(24, S + 4, 36, 27, S + 6, 37)
    # the stationary engine under the bridge: nobody shoots through the shed from door to door
    bloc(28, S, 43, 32, S + 1, 45, M + "wet_sponge")
    bloc(28, S + 2, 43, 32, S + 2, 45, dalle(BORD, "bottom"))
    neons([(x, z) for x in (22, 30, 38) for z in (39, 49)] + [(22, 44), (38, 44)], S + 6)
    neons([(22, 40), (22, 48), (38, 40), (38, 48), (30, 44)], S + 2)
    # chimney at the north-east corner: the landmark of the map
    for y in range(S, S + 19):
        bloc(41, y, 36, 43, y, 38, PIERRE if y in (S, S + 9, S + 18) else BRIQUE)


def construire():
    terrain(BALLAST)
    sol(19, 2, 41, 44, PAVES, None)
    for z in range(2, 45):
        for x in (19, 41):
            pose(x, G, z, BORD)
    K.enceinte()
    KT.voie(9, 2, 9, 44)
    KT.voie(51, 2, 51, 44)
    # locker room of team A
    batiment(23, 2, 37, 9, 4, BRIQUE, SOCLE, PIERRE, BORD, ouvertures=(("o", 5, 6, 3), ("e", 5, 6, 3)), toit=PLAT, couronne=BORD)
    neons([(25, 5), (30, 5), (35, 5)], S + 3)
    clarte(24, 3, 36, 8, S + 2, 3)
    remise()
    # yard: one long wall between the locker room and the shed, one cover on each side
    couvert(23, 21, 37, 21, 2, BRIQUE)
    couvert(21, 28, 23, 28, 1.5, BOIS)
    caisse(38, 14)
    # west lane: boxcar, two walls that break the long lines, a low cover
    KT.wagon_couvert(8, 15, long=9)
    couvert(2, 34, 7, 34, 3, BRIQUE)
    couvert(11, 40, 19, 40, 3, BRIQUE)
    couvert(13, 27, 15, 27, 1.5, BOIS)
    # east lane: open wagon, one wall, crates, a low cover
    KT.tombereau(50, 26, long=8)
    couvert(53, 18, 58, 18, 3, BRIQUE)
    caisse(45, 12)
    couvert(45, 32, 47, 32, 1.5, BOIS)


meta = fiche("clashwar_1v1_depot", "Dépôt des locomotives", "Locomotive depot", "1v1", "dépôt ferroviaire", 20,
             [(30.5, 5.5)], (24, 3, 36, 8), 52, 4, "generer_depot.py")

# lanes of team A (way points up to the middle) and cells in front of its exits: contact.py
VOIES = {"ouest": [(21, 5), (12, 12), (9, 38), (9, 44)], "centre": [(21, 5), (21, 24), (30, 34), (26, 44)],
         "est": [(39, 5), (47, 12), (47, 36), (51, 44)]}
SORTIES = [(21, 5), (39, 5)]

if __name__ == "__main__":
    K.construire_carte("clashwar_1v1_depot", construire, meta)
