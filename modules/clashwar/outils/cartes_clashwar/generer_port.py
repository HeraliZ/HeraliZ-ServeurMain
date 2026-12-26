"""ClashWar 3v3 "Port à sec" (clashwar_3v3_port), 85 x 117, new and simple plan of 24/12: a dry dock.

A stranded barge lies across the middle of the map: two passages through its hull, one deck above with a cabin at each end, one gangway per
team; the side lanes go round its ends. A few containers, one portal crane per half (yellow for one team, red for the other). Spawns in the
customs house, side doors only. Materials: pale concrete slabs, cobbled quay, container steel, dark hull. Usage: python generer_port.py
"""
import xl_carte as K
import xl_kit as KT
from simple import *  # noqa: F401,F403

DALLE, QUAI, BORD, BETON = D + "beton_piste", M + "stone_bricks", M + "smooth_stone", D + "beton_banche"
COQUE, CARENE, PONT, BLANC = M + "cyan_terracotta", M + "purple_concrete", M + "light_blue_wool", D + "panneau_polaire_blanc"
ENDUIT, PLAT, JAUNE, FER = D + "enduit_blanc", M + "sponge", M + "yellow_terracotta", M + "wet_sponge"
C_ = D + "conteneur_"

K.init(85, 30, 117, {JAUNE: D + "panneau_polaire_rouge"},
       {C_ + "paroi_bleu": C_ + "paroi_rouge", C_ + "porte_bleu": C_ + "porte_rouge", C_ + "paroi_rouge": C_ + "paroi_bleu", C_ + "porte_rouge": C_ + "porte_bleu"},
       graine=33)
K.ENCEINTE.update(mur=BETON, poteau=BORD, socle=BORD, chaperon=M + "smooth_stone")


def chaland():
    """Barge x 21..63, z 53..63 (written whole): hull five high, tapered ends, deck at y S+3 (one stands at S+4), a bulwark one high."""
    for x in range(21, 64):
        r = min(x - 21, 63 - x)
        dz = 5 if r >= 4 else 2 + r // 2 + (r % 2)
        for z in range(58 - dz, 59 + dz):
            bord = abs(z - 58) == dz or r == 0
            for y in range(S, S + 3):
                pose(x, y, z, (CARENE if y == S else COQUE) if bord else None)
            pose(x, S + 3, z, COQUE if bord else PONT)
            if bord:
                pose(x, S + 4, z, COQUE)
            pose(x, G, z, FER)
    # two passages straight through the hull, closed off from the rest of the hold
    for xa in (31, 49):
        for x in (xa - 1, xa + 5):
            bloc(x, S, 54, x, S + 2, 62, FER)
        vide(xa, S, 53, xa + 4, S + 2, 53)
        vide(xa, S, 63, xa + 4, S + 2, 63)
    # in each passage, crates off the axis: nobody shoots straight through
    bloc(31, S, 56, 33, S + 1, 57, M + "orange_wool")
    bloc(33, S, 60, 35, S + 1, 61, M + "orange_wool")
    neons([(33, 55), (51, 55), (33, 61), (51, 61)], S + 2)
    clarte(31, 54, 35, 62, S + 2, 4)
    clarte(49, 54, 53, 62, S + 2, 4)
    # gangway of team A: stair along the hull, rising east, then a gap in the bulwark
    escalier(39, 51, "east", 4, BETON + "_escalier", BETON, largeur=2)
    bloc(43, S, 51, 44, S + 3, 52, BETON)
    vide(43, S + 4, 53, 44, S + 4, 53)
    for x in (43, 44):
        pose(x, S + 4, 51, garde_corps("north"))
    # deck: a cabin near each end, a hatch in the middle
    for y in range(S + 4, S + 7):
        for x in range(25, 31):
            for z in range(56, 61):
                if x in (25, 30) or z in (56, 60):
                    pose(x, y, z, BLANC)
    bloc(25, S + 7, 56, 30, S + 7, 60, PLAT)
    vide(30, S + 4, 58, 30, S + 5, 58)
    vide(27, S + 5, 56, 28, S + 5, 56)
    vide(27, S + 5, 60, 28, S + 5, 60)
    neons([(28, 58)], S + 6)
    bloc(40, S + 4, 57, 44, S + 4, 59, FER)
    bloc(40, S + 5, 57, 44, S + 5, 59, dalle(BORD, "bottom"))


def portique(x0=65, z0=23):
    """Portal crane: four legs, a frame ten blocks up, a cabin and a jib toward the barge. The landmark of each half; nobody climbs it."""
    x1, z1 = x0 + 10, z0 + 10
    for (x, z) in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        bloc(x, S, z, x, S + 9, z, JAUNE)
    for z in (z0, z1):
        bloc(x0, S + 10, z, x1, S + 10, z, JAUNE)
    for x in (x0, x1):
        bloc(x, S + 10, z0, x, S + 10, z1, JAUNE)
    bloc(x0 + 3, S + 10, z0, x0 + 7, S + 10, z1, JAUNE)
    bloc(x0 + 3, S + 11, z0 + 3, x0 + 7, S + 13, z0 + 7, JAUNE)
    bloc(x0 + 3, S + 14, z0 + 3, x0 + 7, S + 14, z0 + 7, PLAT)
    bloc(x0 + 5, S + 13, z0 + 8, x0 + 5, S + 13, z0 + 22, JAUNE)
    bloc(x0 + 5, S + 9, z0 + 21, x0 + 5, S + 12, z0 + 21, etat(M + "chain", axis="y", waterlogged="false"))


def construire():
    terrain(DALLE)
    # cobbled quay in the middle, with a yellow line on its edge
    bloc(2, G, 46, 82, G, 58, QUAI)
    bloc(2, G, 45, 82, G, 45, D + "marquage_jaune")
    K.enceinte()
    batiment(32, 2, 52, 11, 4, ENDUIT, BETON, BORD, D + "linoleum_gris", ouvertures=(("o", 6, 7, 3), ("e", 8, 9, 3)), toit=PLAT, couronne=BORD)
    neons([(36, 6), (42, 6), (48, 6)], S + 3)
    clarte(33, 3, 51, 10, S + 2, 3)
    chaland()
    portique()
    # centre: two containers end to end, two low blocks
    KT.conteneur(36, 21, couleur="blanc", long=6, portes=False)
    KT.conteneur(42, 21, couleur="gris", long=6)
    couvert(37, 35, 40, 35, 1.5, BETON)
    couvert(50, 38, 53, 38, 1.5, BETON)
    # north to south, on each side of the yard: nobody holds the whole half from one fence (longest view about 60)
    KT.conteneur(51, 24, axe="z", couleur="bleu", long=9)
    KT.conteneur(30, 34, axe="z", couleur="gris", long=10)
    # on the quay, across: nobody shoots from one fence to the other along the hull
    KT.conteneur(46, 45, axe="z", couleur="bleu", long=6)
    # west lane: a stack of two, then two containers one after the other; a low block
    for niv in (0, 1):
        KT.conteneur(5, 17, couleur=("bleu", "gris")[niv], niveau=niv, long=7)
    KT.conteneur(27, 12, axe="z", couleur="gris", long=9)
    KT.conteneur(2, 33, couleur="blanc", long=11)
    KT.conteneur(13, 44, couleur="rouge", long=9)
    couvert(16, 26, 19, 26, 1.5, BETON)
    # east lane: a container under the crane, one against the fence, a wall, a low block
    KT.conteneur(55, 12, axe="z", couleur="rouge", long=9)
    KT.conteneur(67, 26, couleur="bleu", long=7)
    KT.conteneur(74, 42, couleur="gris", long=9)
    couvert(71, 15, 74, 15, 1.5, BETON)
    caisse(60, 36)


meta = fiche("clashwar_3v3_port", "Port à sec", "Dry harbour", "3v3", "cale sèche", 22,
             [(38.5, 6.5), (42.5, 6.5), (46.5, 6.5)], (33, 3, 51, 10), 72, 10, "generer_port.py")
VOIES = {"ouest": [(30, 6), (15, 23), (15, 38), (8, 45), (10, 58)], "centre": [(30, 6), (34, 28), (35, 48), (34, 58)],
         "est": [(54, 8), (62, 24), (70, 38), (70, 50), (72, 58)]}
SORTIES = [(30, 6), (54, 8)]

if __name__ == "__main__":
    K.construire_carte("clashwar_3v3_port", construire, meta)
