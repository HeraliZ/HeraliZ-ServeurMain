"""Maisons de bourg en pierre, étroites et mitoyennes, pour Valmont : murs aveugles à l'est et à l'ouest, façade à 3 cases du bord sud (z = p - 3), comme les autres mitoyennes.
Options : palette (0 à 2), degats (0 à 3)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _maisons import *  # noqa: E402,F401,F403
from _maisons import maison, REGLAGES, B, VEC, etat, avec  # noqa: E402

ZB = ("valmont", "tcherno", "belcourt")
TAILLE_ = "smooth_stone"                                                 # pierre de taille des encadrements
REGLAGES.update({
    "bourg_etroite": (13, [((2, 3, 6, 7, -4), "conserves", dict(debout=1, penche=1, tombe=0, cartons=1))]),
    "bourg_echoppe": (17, [((2, 11, 10, 14, 1), "magasin", dict(debout=2, penche=0, tombe=1, cartons=1)), ((2, 3, 7, 6, 1), "atelier", dict(debout=1, penche=1, tombe=0, cartons=1))]),
    "bourg_passage": (15, [((2, 10, 7, 14, 5), "livres", dict(debout=1, penche=0, tombe=1, cartons=2))]),
    "bourg_galerie": (14, [((2, 3, 8, 7, 1), "conserves", dict(debout=1, penche=1, tombe=0, cartons=1))]),
})


def palette(alea, o):
    """(mur, soubassement, toit, volets, porte) : pierre sèche partout, ce qui change est la pierre du bas, le toit et les menuiseries."""
    return choix(alea, o, "palette", [("d:pierre_seche", "stone_bricks", TUILE_BRUNE, "spruce_trapdoor", "d:porte_cloutee_sombre"), ("d:pierre_seche", "cobblestone", ARDOISE, "dark_oak_trapdoor", "cherry_door"),
                                      ("d:pierre_seche", "stone_bricks", ARDOISE, "spruce_trapdoor", "dark_oak_door")])


def arc(v, x0, x1, z, y, m="stone_brick_stairs", clef="chiseled_stone_bricks"):
    """Arc plein cintre au-dessus d'une ouverture x0..x1, y : première case de l'arc."""
    v.pose(x0, y, z, st(m, "west", "top")); v.pose(x1, y, z, st(m, "east", "top"))
    for x in range(x0, x1 + 1):
        v.pose(x, y + 1, z, clef if x == (x0 + x1) // 2 and x1 - x0 > 1 else "stone_bricks")


def corniche(v, x0, x1, z, y, m="stone_brick_stairs", f="south"):
    for x in range(x0, x1 + 1):
        v.pose(x, y, z, st(m, OPP[f], "top"))


@maison("bourg_etroite", "maison", (9, 21, 19), niveau=1, zones=ZB, cave=6, note="maison de bourg étroite en pierre : cuisine à foyer, chambre, mansarde sous les ardoises, cave voûtée")
def bourg_etroite(v, alea, o):
    mur, soub, toit, vol, porte = palette(alea, o)
    p = Pal(mur, soub, TAILLE_, toit, vol, porte, chainage=False, cloison="white_concrete")
    pp = papiers(alea, 2)
    v.piece(1, -5, 2, 7, -1, 9, mur="stone_bricks", sol="cobblestone", plafond="stone_bricks")
    rdc = Etage(v, 1, 2, 0, [
        "###E###",
        "#x...f#",
        "#....k#",
        "#tt..e#",
        "#cc..q#",
        "#.....#",
        "#|O||||",
        "#.<<<<#",
        "#.....#",
        "#|O||||",
        "#....b#",
        "#A...b#",
        "#..m..#",
        "##E#ww#"], p, m=meubles(x=("l:t2_buffet", "south") if False else ("l:nourriture1_cuisine_meuble_bas", "east"), f=("refrigerateur", "west"), k=("cuisine_meuble_bas", "west"), e=("cuisine_evier", "west"), q=("cuisine_plaques", "west"), A=("fauteuil_use", "east"), m=("plante_pot", "south"),
                                    b=("bibliotheque", "west")),
        pieces=[("cuisine", 1, 1, 5, 5, "d:carreaux_terre_cuite"), ("escalier", 1, 7, 5, 8, "stone_bricks"), ("salle", 1, 10, 5, 12, "spruce_planks")])
    e1 = Etage(v, 1, 2, 4, [
        "##ww###",
        "#XX.z.#",
        "#....Z#",
        "#|D||||",
        "#.....#",
        "#.>>>.#",
        "#.....#",
        "#.vvvv#",
        "#.....#",
        "#|D||||",
        "#H....#",
        "#.....#",
        "#LL..d#",
        "#wwnww#" if False else "##ww###"], p, base=-1, m=meubles(X=("baignoire", "south"), z=("lavabo_colonne", "south"), Z=("toilettes", "west"), H=("l:t2_armoire", "south"), L=("lit_simple", "east"), d=("l:t2_commode", "west")),
        pieces=[("salle d'eau", 1, 1, 5, 2, "d:carrelage_blanc", "d:carrelage_blanc"), ("palier", 1, 4, 5, 8, "oak_planks"), ("chambre", 1, 10, 5, 12, "oak_planks", pp[0])])
    e2 = Etage(v, 1, 2, 8, [
        "#######",
        "#.....#",
        "#8...3#",
        "#.....#",
        "#.rrrr#" if False else "#.....#",
        "#.vvv.#",
        "#.rrr.#",
        "#.....#",
        "#||D|||",
        "#n....#",
        "#l...i#",
        "#l..s.#",
        "#....H#",
        "#######"], p, base=-1, volets=False, m=meubles(_8="cartons_archives", _3="cartons_eventres", l=("lit_simple", "south"), n=("table_chevet", "east"), i=("l:t1_bureau_ecolier", "west"), s=None, H=("l:t2_armoire", "west")),
        pieces=[("grenier", 1, 1, 5, 7, "spruce_planks"), ("mansarde", 1, 9, 5, 12, "oak_planks", pp[1])])
    toit2(v, 0, 1, 8, 16, 11, toit, "x", debp=0, pignon=mur, bas=False)
    lucarne(v, 4, 15, 10, "south", p, 3, 3, 4)
    corniche(v, 0, 8, 17, 10)
    v.boite(0, 11, 8, 0, 20, 9, "stone_bricks")
    arc(v, 3, 3, 16, 3); v.pose(3, 3, 16, TAILLE_)
    v.boite(2, 0, 17, 4, 0, 18, "stone_bricks"); v.meuble(6, 1, 17, "jardiniere", "south"); v.meuble(7, 1, 17, "jardiniere", "south")
    v.volee(5, -4, 7, "west", 4, "cobblestone_stairs", 1, sous="cobblestone") if False else None
    # trappe et échelle de meunier vers la cave, dans la cuisine
    v.volee(5, -4, 8, "north", 4, "cobblestone_stairs", 1) if False else None
    for y in range(-4, 1):
        v.pose(6, y, 7, "ladder[facing=west]")
    v.conteneur(2, -4, 9 - 1, "t2_casier_vin", "east"); v.conteneur(3, -4, 3, "t2_tonneau", "south"); v.pose(4, -2, 5, "d:lampe_suspendue")
    rdc.volees(); e1.volees(); [k.meubler() for k in (rdc, e1, e2)]
    chaises(v, 1, 1, 3, 7, 7)
    lampes(v, [(4, 3, 4), (3, 3, 13), (4, 7, 13), (4, 7, 8), (4, 11, 5), (3, 11, 13)])
    v.entree(3, 17, "south", 1); v.entree(4, 0, "north", 1, False); v.boite(3, 0, 0, 5, 0, 0, "stone_bricks")
    fondations(v)
    vieillir(v)
