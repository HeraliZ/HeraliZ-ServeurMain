"""Îlots de la médina de Mirage : maisons serrées, ruelles tortueuses, placettes, passages couverts, toits reliés. Un îlot = un seul volume, posé d'un bloc."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _desert as D  # noqa: E402
from _desert import BLANC, BRIQUE, SABLE  # noqa: E402,F401
from _desert_medina import Ilot  # noqa: E402
from _degats import mur_ouvert, trou_toit  # noqa: E402
from _desert import batiment  # noqa: E402

Z = ("mirage",)

# une case = 2 x 2 blocs ; '.' ruelle, ',' placette dallée, '=' passage couvert, lettre = maison
OUEST = """
AAAAABBBBBBB..CCCCCDDDDDEEEEEE
AAAAABBBBBBB..CCCCCDDDDDEEEEEE
AAAAABBBBBBB==CCCCCDDDDDEEEEEE
AAAAABBBBBBB==CCCCCDDDDDEEEEEE
AAAAAFFFFFFF..CCCCCDDDDDEEEEEE
AAAAAFFFFFFF......GGGGGGEEEEEE
HHHHHFFFFFFF......GGGGGGIIIIII
HHHHHFFFFFFF,,,,..GGGGGGIIIIII
HHHHHFFFFFFF,,,,..GGGGGGIIIIII
HHHHHFFFFFFF,,,,........IIIIII
HHHHH........,,,........JJJJJJ
HHHHH........,,,..KKKK..JJJJJJ
HHHHH..LLLL.......KKKK..JJJJJJ
.......LLLL.......KKKK..JJJJJJ
.......LLLL..MMMMMKKKK...==...
NNNNNNNLLLL..MMMMMKKKK...==...
NNNNNNNOOOO==MMMMMPPPPPPQQQQQQ
NNNNNNNOOOO==MMMMMPPPPPPQQQQQQ
NNNNNNNOOOO..MMMMMPPPPPPQQQQQQ
NNNNNNNOOOO.....,,PPPPPPQQQQQQ
RRRRRRROOOO.....,,PPPPPPQQQQQQ
RRRRRRRSSSSSSS.........TTTTTTT
RRRRRRRSSSSSSS.........TTTTTTT
RRRRRRRSSSSSSS..UUUUU..TTTTTTT
VVVVVVVSSSSSSS..UUUUU..TTTTTTT
VVVVVVVSSSSSSS..UUUUU..TTTTTTT
VVVVVVVSSSSSSS..UUUUU..TTTTTTT
VVVVVVVSSSSSSS..UUUUU..TTTTTTT
"""
SUD = """
AAAAAABBBBBCCCCC..DDDDDDEEEE
AAAAAABBBBBCCCCC..DDDDDDEEEE
AAAAAABBBBBCCCCC==DDDDDDEEEE
AAAAAABBBBBCCCCC==DDDDDDEEEE
AAAAAAFFFFGGGGGG..DDDDDDEEEE
HHHHHHFFFFGGGGGG..DDDDDDIIII
HHHHHHFFFFGGGGGG..JJJJJJIIII
HHHHHHFFFFGGGGGG..JJJJJJIIII
HHHHHH............JJJJJJIIII
HHHHHH............JJJJJJIIII
HHHHHH..KKKKK..,,,,.........
........KKKKK..,,,,.........
........KKKKK..,,,,...LLLLLL
MMMMMM..KKKKK.........LLLLLL
MMMMMM..KKKKK.........LLLLLL
MMMMMM==NNNNN..OOOOOOOLLLLLL
MMMMMM==NNNNN..OOOOOOOLLLLLL
MMMMMM..NNNNN..OOOOOOOLLLLLL
MMMMMM..NNNNN..OOOOOOOPPPPPP
QQQQQQ.........OOOOOOOPPPPPP
QQQQQQRRRR.....SSSSSSSPPPPPP
QQQQQQRRRR..,,,SSSSSSSPPPPPP
QQQQQQRRRR..,,,SSSSSSSPPPPPP
QQQQQQRRRR..,,,SSSSSSSPPPPPP
"""
NORD = """
AAAABBBB..CCCCCDDDDDDEEEEE
AAAABBBB..CCCCCDDDDDDEEEEE
AAAABBBB==CCCCCDDDDDDEEEEE
AAAABBBB==CCCCCDDDDDDEEEEE
AAAABBBB..FFFFFDDDDDDGGGGG
AAAAHHHH..FFFFFDDDDDDGGGGG
IIIIHHHH..FFFFFJJJJJJGGGGG
IIIIHHHH..FFFFFJJJJJJGGGGG
IIIIHHHH.......JJJJJJGGGGG
IIIIHHHH.......JJJJJJKKKKK
IIIIHHHHLLLLL........KKKKK
IIIIHHHHLLLLL........KKKKK
.......,LLLLL..MMMM..KKKKK
.......,LLLLL..MMMM..KKKKK
NNNNN...LLLLL..MMMM..==...
NNNNN...,,,....MMMM..==...
NNNNN...,,,....MMMMOOOOOOO
NNNNN.......PPPPPPPOOOOOOO
QQQQQRRRRR==PPPPPPPOOOOOOO
QQQQQRRRRR==PPPPPPPOOOOOOO
QQQQQRRRRR..PPPPPPPOOOOOOO
QQQQQRRRRR..PPPPPPPOOOOOOO
"""


def _entrees(v, il):
    """Une entrée au milieu de chaque ruelle qui débouche sur le bord."""
    W, H = il.W, il.H
    for cote, l in (("north", [(x, 0) for x in range(W)]), ("south", [(x, H - 1) for x in range(W)]), ("west", [(0, z) for z in range(H)]), ("east", [(W - 1, z) for z in range(H)])):
        s = []
        for p in l + [None]:
            if p is not None and il.ruelle(*p):
                s.append(p)
            elif s:
                if len(s) >= 3:
                    m = s[len(s) // 2]
                    v.entree(m[0], m[1], cote)
                s = []


def _ilot(v, alea, o, carte, fiches, planches, fontaine=None):
    il = Ilot(v, carte, alea, 0, 0, 2, fiches)
    for p in planches:
        il.planches(*p)
    if fontaine:
        x, z = fontaine
        D.fontaine(v, x, 0, z, 1)
    il.liaisons()
    il.rue()
    _entrees(v, il)
    return il


@batiment("desert_medina_ouest", "desert", (60, 24, 56), niveau=2, zones=Z, cave=3, variantes=2, unique=True, note="îlot de médina : 22 maisons, ruelles, placette à fontaine, trois passages couverts, toits reliés")
def desert_medina_ouest(v, alea, o):
    il = _ilot(v, alea, o, OUEST, {"B": {"n": 3}, "C": {"n": 2}, "F": {"n": 2, "porte": "south"}, "G": {"n": 3}, "M": {"n": 3}, "O": {"n": 2}, "J": {"n": 2}, "Q": {"n": 2}, "L": {"n": 1, "genre": "boutique"}, "K": {"n": 2},
                                  "U": {"n": 2}, "S": {"n": 3}, "T": {"n": 2}, "H": {"n": 1, "genre": "atelier"}, "D": {"n": 2}, "E": {"n": 3}, "P": {"n": 1}, "I": {"n": 1}},
               [(34, 25, "z"), (30, 48, "x"), (44, 24, "x")], (27, 18))
    D.abimer(v, o.get("degats", 1), lambda: trou_toit(v, 41, 5, 2.6), lambda: mur_ouvert(v, 14, 1, 34, "east", 3, 3))
    return il


@batiment("desert_medina_sud", "desert", (56, 24, 48), niveau=2, zones=Z, cave=3, variantes=2, unique=True, note="îlot de médina : 19 maisons, placette, deux passages couverts, toits reliés")
def desert_medina_sud(v, alea, o):
    il = _ilot(v, alea, o, SUD, {"C": {"n": 2}, "D": {"n": 3}, "M": {"n": 2}, "N": {"n": 2}, "G": {"n": 3}, "K": {"n": 2, "genre": "boutique"}, "J": {"n": 2}, "O": {"n": 2}, "L": {"n": 3}, "B": {"n": 2}, "F": {"n": 1},
                                "R": {"n": 1, "genre": "atelier"}, "S": {"n": 3}, "A": {"n": 3}, "E": {"n": 1}, "H": {"n": 2}},
               [(28, 30, "x"), (13, 24, "x")], (33, 22))
    D.abimer(v, o.get("degats", 1), lambda: trou_toit(v, 50, 28, 2.6), lambda: mur_ouvert(v, 12, 1, 44, "south", 3, 3))
    return il


@batiment("desert_medina_nord", "desert", (52, 24, 44), niveau=2, zones=Z, cave=3, variantes=2, unique=True, note="îlot de médina : 18 maisons, placette, trois passages couverts, toits reliés")
def desert_medina_nord(v, alea, o):
    il = _ilot(v, alea, o, NORD, {"B": {"n": 2}, "C": {"n": 3}, "K": {"n": 2}, "O": {"n": 2}, "R": {"n": 3}, "P": {"n": 2}, "H": {"n": 2}, "L": {"n": 1, "genre": "boutique"}, "F": {"n": 2}, "J": {"n": 3}, "M": {"n": 1},
                                 "D": {"n": 2}, "N": {"n": 2}, "A": {"n": 1}, "G": {"n": 1, "genre": "atelier"}},
               [(28, 24, "x"), (18, 24, "x")], None)
    D.abimer(v, o.get("degats", 1), lambda: trou_toit(v, 4, 28, 2.4), lambda: mur_ouvert(v, 51, 1, 5, "east", 3, 3))
    return il
