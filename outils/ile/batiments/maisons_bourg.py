"""Maisons de bourg en pierre, étroites et mitoyennes, pour Valmont : murs aveugles à l'est et à l'ouest, façade à 3 cases du bord sud (z = p - 3), comme les autres mitoyennes.
Options : palette (0 à 2 : pierre ; 3 à 7 : crème, ocre pâle, blanc cassé, rose passé, sable clair, avec soubassement et chaînes d'angle en pierre), degats (0 à 3)."""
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


PIERRES = [("d:pierre_seche", "stone_bricks", TUILE_BRUNE, "spruce_trapdoor", "d:porte_cloutee_sombre"), ("d:pierre_seche", "cobblestone", TUILE_GRISE, "dark_oak_trapdoor", "cherry_door"),
           ("d:pierre_seche", "stone_bricks", ARDOISE, "spruce_trapdoor", "dark_oak_door")]
ENDUITS = [("d:enduit_blanc", "stone_bricks", TUILE_BRUNE, "spruce_trapdoor", "d:porte_cloutee_sombre"),         # 3 : crème
           ("d:enduit_sable", "stone_bricks", TUILE_BRUNE, "dark_oak_trapdoor", "dark_oak_door"),                 # 4 : ocre pâle
           ("d:enduit_blanc_use", "stone_bricks", ARDOISE, "spruce_trapdoor", "dark_oak_door"),                   # 5 : blanc cassé
           ("white_concrete", "stone_bricks", TUILE_BRUNE, "dark_oak_trapdoor", "d:porte_cloutee_sombre"),        # 6 : rose passé
           ("orange_concrete", "stone_bricks", TUILE_GRISE, "dark_oak_trapdoor", "cherry_door")]                  # 7 : sable clair


def palette(alea, o):
    """(mur, soubassement, toit, volets, porte). 0 à 2 : pierre sèche, tirées au sort ; 3 à 7 : enduit clair sur soubassement de pierre et chaînes d'angle, seulement si on les demande."""
    if o.get("palette", 0) >= 3:
        return ENDUITS[(o["palette"] - 3) % len(ENDUITS)]
    return choix(alea, o, "palette", PIERRES)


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
    p = Pal(mur, soub, TAILLE_, toit, vol, porte, chainage=mur != "d:pierre_seche", cloison="white_concrete")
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
        "##E#ww#"], p, m=meubles(x=("l:nourriture1_cuisine_meuble_bas", "east"), f=("refrigerateur", "west"), k=("cuisine_meuble_bas", "west"), e=("cuisine_evier", "west"), q=("cuisine_plaques", "west"), A=("fauteuil_use", "east"), m=("plante_pot", "south"),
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
        "##ww###"], p, base=-1, m=meubles(X=("baignoire", "south"), z=("lavabo_colonne", "south"), Z=("toilettes", "west"), H=("l:t2_armoire", "south"), L=("lit_simple", "east"), d=("l:t2_commode", "west")),
        pieces=[("salle d'eau", 1, 1, 5, 2, "d:carrelage_blanc", "d:carrelage_blanc"), ("palier", 1, 4, 5, 8, "oak_planks"), ("chambre", 1, 10, 5, 12, "oak_planks", pp[0])])
    e2 = Etage(v, 1, 2, 8, [
        "#######",
        "#.....#",
        "#8...3#",
        "#.....#",
        "#.....#",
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
    lucarne(v, 4, 15, 10, "south", p, 3, 3, 4, mur=TAILLE_)
    corniche(v, 0, 8, 17, 10)
    v.boite(0, 11, 8, 0, 20, 9, "stone_bricks")
    arc(v, 3, 3, 16, 3); v.pose(3, 3, 16, TAILLE_)
    v.boite(2, 0, 17, 4, 0, 18, "stone_bricks"); v.meuble(6, 1, 17, "jardiniere", "south"); v.meuble(7, 1, 17, "jardiniere", "south")
    # trappe et échelle de meunier vers la cave, dans la cuisine
    for y in range(-4, 1):
        v.pose(6, y, 7, "ladder[facing=west]")
    v.conteneur(2, -4, 8, "t2_casier_vin", "east"); v.conteneur(3, -4, 3, "t2_tonneau", "south"); v.pose(4, -2, 5, "d:lampe_suspendue")
    rdc.volees(); e1.volees(); [k.meubler() for k in (rdc, e1, e2)]
    chaises(v, 1, 1, 3, 7, 7)
    lampes(v, [(4, 3, 4), (3, 3, 13), (4, 7, 13), (4, 7, 8), (4, 11, 5), (3, 11, 13)])
    v.entree(3, 17, "south", 1); v.entree(4, 0, "north", 1, False); v.boite(3, 0, 0, 5, 0, 0, "stone_bricks")
    fondations(v)
    vieillir(v)


@maison("bourg_echoppe", "commerce", (11, 22, 20), niveau=1, zones=ZB, cave=3, note="maison de bourg en pierre avec échoppe de cordonnier : devanture en arc, atelier derrière, logement sur deux niveaux")
def bourg_echoppe(v, alea, o):
    mur, soub, toit, vol, porte = palette(alea, o)
    p = Pal(mur, soub, TAILLE_, toit, vol, porte, chainage=mur != "d:pierre_seche", cloison="white_concrete")
    pp = papiers(alea, 3)
    rdc = Etage(v, 1, 2, 0, [
        "##ww#E###",
        "#5.6|...#",
        "#...|..^#",
        "#...D..^#",
        "#.4.|..^#",
        "#||||..^#",
        "#.......#",
        "#K.....b#",
        "#|||O||||",
        "#.......#",
        "#0000...#",
        "#.......#",
        "#.......#",
        "#.......#",
        "##WWW#E##"], p, m=meubles(_0="b:spruce_planks", _5=("l:t2_machine_coudre", "south"), _6=("l:t2_boites_chaussures", "south"), _4=("table_rustique", "south"), K=("l:t2_malle", "east"), b=("bibliotheque", "west")),
        pieces=[("atelier", 1, 1, 3, 4, "spruce_planks"), ("couloir", 5, 1, 7, 7, "stone_bricks"), ("couloir", 1, 6, 4, 7, "stone_bricks"), ("échoppe", 1, 9, 7, 13, "spruce_planks", "d:lambris_blanc")])
    e1 = Etage(v, 1, 2, 4, [
        "##ww##ww#",
        "#keqf|..#",
        "#....|.^#",
        "#tt..D.^#",
        "#cc..|.^#",
        "#|||||.^#",
        "#.......#",
        "#.......#",
        "#||D||D|#",
        "#....|..#",
        "#LL..|.z#",
        "#LL..|.Z#",
        "#n...|..#",
        "#..H.|XX#",
        "##ww##ww#"], p, base=-1, bande=TAILLE_, m=meubles(X=("baignoire", "north"), z=("lavabo_colonne", "west"), Z=("toilettes", "west"), H=("l:t2_armoire", "north"), L=("lit_double", "east"), n=("table_chevet", "east")),
        pieces=[("cuisine", 1, 1, 4, 4, "d:carreaux_terre_cuite", "d:carrelage_blanc"), ("palier", 6, 1, 7, 7, "oak_planks"), ("palier", 1, 6, 5, 7, "oak_planks"), ("chambre", 1, 9, 4, 13, "oak_planks", pp[0]), ("salle d'eau", 6, 9, 7, 13, "d:carrelage_blanc", "d:carrelage_blanc")])
    e2 = Etage(v, 1, 2, 8, [
        "#########",
        "#.......#",
        "#8....rv#",
        "#.....rv#",
        "#3....rv#",
        "#.....rv#",
        "#......r#",
        "#|||D||||",
        "#.......#",
        "#l.....l#",
        "#l.....l#",
        "#n..ii.N#",
        "#...s...#",
        "#.H.....#",
        "#########"], p, base=-1, volets=False, m=meubles(_8="cartons_archives", _3=("l:t2_valises_anciennes", "east"), l=("lit_simple", "south"), n=("table_chevet", "north"), N=("l:t1_table_chevet_lampe", "north"), i=("l:t1_bureau_chambre", "south"), s=("chaise_bureau", "north"), H=("l:t2_armoire", "north")),
        pieces=[("grenier", 1, 1, 7, 6, "spruce_planks"), ("chambre d'enfants", 1, 8, 7, 13, "oak_planks", pp[1])])
    toit2(v, 0, 1, 10, 17, 11, toit, "x", debp=0, pignon=mur, bas=False)
    for x in (3, 8):
        lucarne(v, x, 16, 10, "south", p, 3, 3, 4, mur=TAILLE_)
    corniche(v, 0, 10, 18, 10)
    v.boite(10, 11, 8, 10, 21, 9, "stone_bricks")
    # devanture : arc de pierre, étal et auvent de bois
    for x in range(2, 7):
        v.pose(x, 3, 18, sl("spruce_slab", "top"))
    arc(v, 3, 5, 17, 3)
    v.boite(3, 1, 18, 5, 1, 18, "spruce_slab[type=top]"); v.boite(6, 0, 18, 8, 0, 19, "stone_bricks"); v.conteneur(9, 1, 18, "t1_poubelle_metal", "south")
    rdc.volees(); e1.volees(); [k.meubler() for k in (rdc, e1, e2)]
    chaises(v, 1, 5, 3, 6, 7)
    lampes(v, [(3, 3, 4), (5, 3, 9), (4, 3, 14), (8, 3, 14), (3, 7, 5), (5, 7, 9), (3, 7, 13), (4, 11, 5), (5, 11, 13)])
    v.entree(7, 18, "south", 1); v.entree(6, 0, "north", 1, False); v.boite(5, 0, 0, 7, 0, 0, "stone_bricks")
    fondations(v)
    vieillir(v)


@maison("bourg_passage", "maison", (12, 22, 19), niveau=1, zones=ZB, cave=3, note="maison de bourg en pierre sur passage voûté vers la cour : cuisine en bas, bibliothèque et chambre au-dessus, mansardes")
def bourg_passage(v, alea, o):
    mur, soub, toit, vol, porte = palette(alea, o)
    p = Pal(mur, soub, TAILLE_, toit, vol, porte, chainage=mur != "d:pierre_seche", cloison="white_concrete")
    pp = papiers(alea, 3)
    rdc = Etage(v, 1, 2, 0, [
        "##ww##",
        "#keqf#",
        "#....#",
        "#.tt.#",
        "#.cc.E",
        "#|||O#",
        "#....#",
        "#^..A#",
        "#^...#",
        "#^...#",
        "#^...#",
        "#^.bj#",
        "#....#",
        "##ww##"], p, h=5, m=meubles(A=("fauteuil_use", "west"), b=("bibliotheque", "north"), j=("l:t1_bibliotheque", "north")),
        pieces=[("cuisine", 1, 1, 4, 4, "d:carreaux_terre_cuite", "d:carrelage_blanc"), ("salle", 1, 6, 4, 12, "stone_bricks")])
    # passage voûté à l'est, jusqu'à la cour
    v.boite(11, 0, 1, 11, 4, 16, mur); v.boite(8, 0, 1, 10, 0, 16, "cobblestone"); v.vide(8, 1, 1, 10, 4, 16)
    for z in range(1, 17, 3):
        v.pose(8, 4, z, st("stone_brick_stairs", "west", "top")); v.pose(10, 4, z, st("stone_brick_stairs", "east", "top"))
        if z in (1, 16):
            v.pose(9, 4, z, "stone_bricks")
    e1 = Etage(v, 1, 2, 5, [
        "##ww##ww##",
        "#LL.H|XX.#",
        "#LL..|..Z#",
        "#n...|...#",
        "#....|.z.#",
        "#||D||D|||",
        "#........#",
        "#vr......#",
        "#vr......#",
        "#vr.SS..^#",
        "#vr.mm..^#",
        "#vr.....^#",
        "#.A.....^#",
        "##www#ww##"], p, base=-1, bande=TAILLE_, m=meubles(X=("baignoire", "south"), Z=("toilettes", "west"), z=("lavabo_colonne", "north"), H=("l:t2_armoire", "south"), L=("lit_double", "east"), n=("table_chevet", "east"), S=("canape_use", "south"), m=("table_basse", "south"), A=("fauteuil_use", "north")),
        pieces=[("chambre", 1, 1, 4, 4, "oak_planks", pp[0]), ("salle d'eau", 6, 1, 8, 4, "d:carrelage_blanc", "d:carrelage_blanc"), ("bibliothèque", 1, 6, 8, 12, "d:parquet_sombre", pp[1])])
    e2 = Etage(v, 1, 2, 9, [
        "##########",
        "#8.....3.#",
        "#........#",
        "#|||D|||||",
        "#l..n.ii.#",
        "#l....s..#",
        "#H.......#",
        "#||||D||||",
        "#........#",
        "#LL....rv#",
        "#LL....rv#",
        "#n.....rv#",
        "#..H...rv#",
        "##########"], p, base=-1, volets=False, m=meubles(_8="cartons_archives", _3="cartons_eventres", l=("lit_simple", "south"), i=("l:t1_bureau_ecolier", "south") if "t1_bureau_ecolier" in CONT and len(CONT["t1_bureau_ecolier"]["cellules"]) == 2 else ("bureau_chambre", "south"), s=("chaise_bureau", "north"),
        H=("l:t2_armoire", "south"), L=("lit_defait", "east"), n=("table_chevet", "south")),
        pieces=[("grenier", 1, 1, 8, 2, "spruce_planks"), ("chambre d'enfant", 1, 4, 8, 6, "oak_planks", pp[2]), ("mansarde", 1, 8, 8, 12, "oak_planks")])
    toit2(v, 0, 1, 11, 16, 12, toit, "x", debp=0, pignon=mur, bas=False)
    for x in (3, 8):
        lucarne(v, x, 15, 11, "south", p, 3, 3, 4, mur=TAILLE_)
    corniche(v, 0, 11, 17, 11)
    v.boite(0, 12, 8, 0, 21, 9, "stone_bricks")
    v.boite(7, 0, 17, 11, 0, 18, "cobblestone"); v.boite(2, 0, 17, 6, 0, 17, "stone_bricks"); v.meuble(3, 1, 17, "jardiniere", "south"); v.meuble(4, 1, 17, "jardiniere", "south")
    v.conteneur(10, 1, 4, "t1_bac_roulant", "west"); v.conteneur(8, 1, 12, "t2_brouette", "east")
    rdc.volees(); e1.volees(); [k.meubler() for k in (rdc, e1, e2)]
    chaises(v, 1, 1, 3, 6, 7)
    lampes(v, [(3, 4, 4), (4, 4, 9), (9, 3, 8), (3, 8, 5), (6, 8, 10), (8, 8, 4), (4, 12, 7), (5, 12, 12)])
    v.entree(9, 17, "south", 1); v.entree(9, 0, "north", 1, False); v.boite(8, 0, 0, 10, 0, 0, "cobblestone")
    fondations(v)
    vieillir(v)


@maison("bourg_galerie", "maison", (10, 21, 19), niveau=1, zones=ZB, cave=3, note="maison de vigneron en pierre : chai et salle en bas, logement, galerie de bois sous l'avant-toit")
def bourg_galerie(v, alea, o):
    mur, soub, toit, vol, porte = palette(alea, o)
    p = Pal(mur, soub, TAILLE_, toit, vol, porte, chainage=mur != "d:pierre_seche", cloison="white_concrete")
    pp = papiers(alea, 2)
    rdc = Etage(v, 1, 2, 0, [
        "##h##E##",
        "#7.7...#",
        "#......#",
        "#.....^#",
        "#8....^#",
        "#.....^#",
        "#.....^#",
        "#||D||||",
        "#..tt..#",
        "#..cc..#",
        "#k.....#",
        "#e....A#",
        "#q....b#",
        "#ww##E##"], p, m=meubles(_7=("l:t2_casier_vin", "south"), _8=("l:t2_tonneau", "east"), k=("cuisine_meuble_bas", "east"), e=("cuisine_evier", "east"), q=("cuisine_plaques", "east"), A=("fauteuil_use", "west"), b=("bibliotheque", "west")),
        pieces=[("chai", 1, 1, 6, 6, "cobblestone"), ("salle", 1, 8, 6, 12, "stone_bricks")])
    e1 = Etage(v, 1, 2, 4, [
        "##w#ww##",
        "#XX|...#",
        "#..|...#",
        "#z.D..^#",
        "#Z.|..^#",
        "#|||..^#",
        "#.....^#",
        "#|||D|||",
        "#LL..H.#",
        "#LL....#",
        "#n.....#",
        "#.....d#",
        "#.ii..j#",
        "##ww#w##"], p, base=-1, bande=TAILLE_, m=meubles(X=("baignoire", "south"), z=("lavabo_colonne", "east"), Z=("toilettes", "east"), H=("l:t2_armoire", "south"), L=("lit_double", "east"), n=("table_chevet", "east"), d=("l:t2_commode", "west"), j=("l:t1_bibliotheque", "west"), i=("bureau_chambre", "north")),
        pieces=[("salle d'eau", 1, 1, 2, 4, "d:carrelage_blanc", "d:carrelage_blanc"), ("palier", 4, 1, 6, 6, "oak_planks"), ("chambre", 1, 8, 6, 12, "oak_planks", pp[0])])
    v.boite(0, 8, 1, 9, 8, 16, "spruce_planks")
    e2 = Etage(v, 1, 2, 8, [
        "########",
        "#8...3.#",
        "#......#",
        "#....rv#",
        "#....rv#",
        "#....rv#",
        "#....rv#",
        "#|D|||||",
        "#l....l#",
        "#l....l#",
        "#n..H..#",
        "##w##E##"], p, base=-1, volets=False, m=meubles(_8="cartons_archives", _3=("l:t2_valises_anciennes", "south"), l=("lit_simple", "south"), n=("table_chevet", "north"), H=("l:t2_armoire", "north")),
        pieces=[("grenier", 1, 1, 6, 6, "spruce_planks"), ("chambre", 1, 8, 6, 10, "oak_planks", pp[1])])
    # galerie de bois en haut, sur toute la largeur, sous l'avant-toit
    v.vide(1, 9, 15, 8, 11, 17)
    for x in (0, 9):
        v.boite(x, 8, 14, x, 11, 16, mur)
    v.boite(0, 8, 17, 9, 8, 17, "spruce_planks")
    for x in range(0, 10):
        v.pose(x, 9, 17, "d:balustrade_bois")
    for x in (0, 3, 6, 9):
        v.boite(x, 9, 17, x, 11, 17, "spruce_log[axis=y]")
        v.pose(x, 7, 17, st("spruce_stairs", "north", "top"))
    toit2(v, 0, 1, 9, 17, 12, toit, "x", debp=0, pignon=mur, bas=False)
    v.boite(0, 12, 8, 0, 20, 9, "stone_bricks")
    v.boite(4, 0, 17, 8, 0, 18, "stone_bricks"); v.meuble(2, 1, 17, "jardiniere", "south"); v.conteneur(3, 1, 17, "t2_caisse_bouteilles", "south"); v.conteneur(2, 9, 16, "t2_panier", "north")
    rdc.volees(); e1.volees(); [k.meubler() for k in (rdc, e1, e2)]
    chaises(v, 1, 1, 9, 8, 14)
    lampes(v, [(4, 3, 4), (4, 3, 12), (4, 7, 12), (6, 7, 3), (4, 11, 4), (4, 11, 11)])
    v.entree(6, 17, "south", 1); v.entree(6, 0, "north", 1, False); v.boite(5, 0, 0, 7, 0, 0, "stone_bricks")
    fondations(v)
    vieillir(v)
