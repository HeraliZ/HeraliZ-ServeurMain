"""Maisons de pêcheurs (Port-Margot)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _maisons import *  # noqa: E402,F401,F403

ZP = ("port", "tcherno")


def filets(v, pts):
    """Filets de pêche mis à sécher (props) et bouées."""
    for x, y, z, f in pts:
        v.meuble(x, y, z, "filet_peche", f)


@maison("pecheur_ponton", "maison", (20, 13, 20), niveau=1, zones=ZP, cave=8, note="cabane de pêcheur sur pilotis : grande terrasse de planches, barque, séchoir à filets ; à poser au bord de l'eau")
def pecheur_ponton(v, alea, o):
    mur, toit = choix(alea, o, "palette", [("d:bardage_gris", TUILE_GRISE), ("spruce_planks", TUILE_GRISE), ("d:bardage_blanc", TOLE)])
    p = Pal(mur, mur, None, toit, None, "d:porte_phare", bois="spruce", cloison="d:lambris_blanc", plancher="spruce_planks", chainage=False)
    v.notes["sol"] = "pilotis"
    # plateforme et pieux
    v.boite(1, 0, 1, 18, 0, 18, "spruce_planks")
    for x in (1, 6, 12, 18):
        for z in (1, 7, 13, 18):
            v.boite(x, -v.cave, z, x, -1, z, "spruce_log[axis=y]")
    for z in (1, 18):
        v.boite(1, -1, z, 18, -1, z, "spruce_log[axis=x]")
    for x in (1, 18):
        v.boite(x, -1, 2, x, -1, 17, "spruce_log[axis=z]")
    rdc = Etage(v, 3, 2, 0, [
        "##ww##h##ww##",
        "#keqf|UZz|LL#",
        "#....|...|LL#",
        "w....|D|||n.w",
        "w.tt...m.D..w",
        "#.cc.SS..|.H#",
        "#x......j|d.#",
        "##www#E##www#"], p, double=False, porte_int="dark_oak_door", m=meubles(U=("douche", "south"), Z=("toilettes", "south"), z=("lavabo_colonne", "south"), L=("lit_double", "south"), H=("l:t2_armoire", "west"), d=("l:t2_commode", "north"), x=("l:t2_etagere_conserves", "north"), S=("canape_use", "north"), m=None,
                                                                     j=("l:t1_bibliotheque", "north"), n=("table_chevet", "east")),
        pieces=[("cuisine", 1, 1, 4, 6, "spruce_planks"), ("salle d'eau", 6, 1, 8, 2, "d:carrelage_blanc"), ("chambre", 10, 1, 11, 6, "spruce_planks")])
    v.boite(4, 4, 3, 14, 4, 8, "d:lambris_blanc")
    toit2(v, 3, 2, 15, 9, 4, toit, "x", pignon=mur, bas=False)
    for x in (3, 15):
        v.pose(x, 6, 5, "glass_pane"); v.pose(x, 6, 6, "glass_pane")
    cheminee(v, 3, 5, 4, 10, "d:tole_grise", "d:tole_grise_dalle")
    # terrasse : rambarde, séchoir à filets, casiers, barque, établi
    for x in range(1, 19):
        if x not in (9, 10, 11):
            v.pose(x, 1, 18, "spruce_fence")
    for z in range(10, 18):
        v.pose(1, 1, z, "spruce_fence")
        v.pose(18, 1, z, "spruce_fence") if z not in (13, 14) else None
    for x in (3, 7):
        v.boite(x, 1, 13, x, 3, 13, "spruce_fence")
    v.boite(3, 4, 13, 7, 4, 13, "spruce_log[axis=x]")
    filets(v, ((4, 1, 13, "south"), (13, 1, 11, "south")))
    for x, z, n in ((15, 16, "casier_peche"), (16, 16, "casier_peche"), (16, 15, "casier_peche"), (13, 17, "bitte_amarrage"), (7, 17, "bitte_amarrage")):
        v.meuble(x, 1, z, n, "south")
    v.pose(16, 2, 16, "d:casier_peche[facing=west]") if v.libre(16, 2, 16) else None
    v.conteneur(3, 1, 16, "t2_caisse_peche", "south"); v.conteneur(5, 1, 16, "t2_glaciere", "south"); v.conteneur(16, 1, 11, "t3_bouee_sauvetage", "west"); v.conteneur(11, 1, 11, "t2_coffre_bois", "south")
    v.meuble(8, 1, 15, "chaise_bois", "south")
    v.boite(9, 0, 19, 11, 0, 19, "spruce_planks")
    rdc.meubler()
    chaises(v, 4, 1, 3, 8, 8)
    lampes(v, [(5, 3, 6), (9, 3, 7), (13, 3, 6)])
    v.pose(8, 3, 10, "d:lanterne_fer[facing=south,pose=mur]")
    v.entree(10, 19, "south", 1); v.entree(18, 13, "east", 1, False)
    vieillir(v)


@maison("pecheur_pierre", "maison", (18, 15, 19), niveau=1, zones=ZP, cave=3, note="maison de pêcheur en pierre : remise à bateau en bas, logement à l'étage par un escalier de pierre dehors")
def pecheur_pierre(v, alea, o):
    mur, toit = choix(alea, o, "palette", [("d:pierre_seche", TUILE_BRUNE), ("white_concrete", ARDOISE), ("d:pierre_seche", ARDOISE), ("white_concrete", TUILE_GRISE)])
    p = Pal(mur, "d:pierre_seche", "smooth_stone", toit, "dark_oak_trapdoor" if mur != "d:pierre_seche" else None, "d:porte_phare", chainage=False, cloison="white_concrete", plancher="oak_planks")
    pp = papiers(alea, 2)
    rdc = Etage(v, 2, 2, 0, [
        "##h##h##E####",
        "#x..|...|M$.#",
        "#...|...|...#",
        "#8..D...D..R#",
        "#...|...|||##",
        "#4......^.55#",
        "#.......^...#",
        "#3......^...#",
        "#6......^..9#",
        "##GGGG####w##"], p, m=meubles(x=("l:t2_caisse_peche", "south"), _8="cartons_eventres", _3="casier_peche", _4=("l:t1_etagere_garage", "east"), _5=("l:t2_etabli", "west"), _6="casier_peche", _9=("l:t2_caisse_outils", "north"), R=None),
        pieces=[("réserve", 1, 1, 3, 4, "cobblestone"), ("passage", 5, 1, 7, 4, "cobblestone"), ("buanderie", 9, 1, 11, 3, "d:carrelage_damier", "d:carrelage_blanc"), ("remise", 1, 5, 11, 8, "cobblestone")])
    et = Etage(v, 2, 2, 4, [
        "##ww##ww#ww##",
        "#LL.H|XX|.LL#",
        "#LL..|.z|.LL#",
        "#n...|.Z|H..#",
        "#||D||D|||D##",
        "#ke.qf..v...#",
        "#.......v..j#",
        "w..tt...v.S.w",
        "w..cc...v.S.#",
        "##www##ww#E##"], p, base=-1, m=meubles(X=("baignoire", "south"), Z=("toilettes", "west"), z=("lavabo_colonne", "west"), L=("lit_double", "south"), H=("l:t2_armoire", "south"), n=("table_chevet", "north"), j=("l:t1_bibliotheque", "west"), S=("canape_use", "west")),
        pieces=[("chambre", 1, 1, 4, 3, "oak_planks", pp[0]), ("salle d'eau", 6, 1, 7, 3, "d:carrelage_damier", "d:carrelage_blanc"), ("chambre", 9, 1, 11, 3, "oak_planks", pp[1]), ("séjour", 1, 4, 11, 8, "oak_planks")])
    v.boite(1, 8, 1, 15, 8, 12, "spruce_planks"); v.murs(1, 8, 1, 15, 8, 12, mur)
    top = toit2(v, 1, 1, 15, 12, 9, toit, "x", pignon=mur, bas=False)
    # escalier de pierre dehors, jusqu'à la porte de l'étage
    v.volee(8, 1, 13, "east", 4, "stone_brick_stairs", 1, sous="d:pierre_seche", degager=2)
    v.boite(12, 0, 13, 14, 4, 14, "d:pierre_seche"); v.vide(12, 5, 13, 14, 7, 14)
    for x in (12, 13, 14):
        v.pose(x, 5, 14, "d:balustrade_fer")
    v.pose(14, 5, 13, "d:balustrade_fer")
    # la barque sort de la remise
    v.boite(3, 0, 13, 7, 0, 18, "gravel")
    v.pose(5, 1, 9, "d:barque_buche[facing=south]"); v.meuble(4, 1, 15, "filet_peche", "south"); v.meuble(2, 1, 14, "casier_peche", "south"); v.meuble(2, 1, 15, "casier_peche", "south"); v.conteneur(16, 1, 14, "t2_tonneau", "south"); v.conteneur(16, 1, 16, "t2_glaciere", "south")
    cheminee(v, 15, 6, 9, top + 1, "d:pierre_seche", "cobblestone_slab", 1, 2)
    v.entree(5, 17, "south", 1, False)
    rdc.volees("cobblestone"); rdc.meubler(); et.meubler()
    chaises(v, 3, 5, 3, 9, 11)
    lampes(v, [(6, 3, 8), (5, 7, 4), (13, 7, 4), (6, 7, 9), (12, 7, 9)])
    fondations(v)
    vieillir(v)


@maison("pecheur_haute", "maison", (14, 23, 17), niveau=1, zones=ZP, cave=3, note="maison haute de pêcheur : boutique d'accastillage, logement, belvédère vitré pour guetter le large")
def pecheur_haute(v, alea, o):
    mur, enc, toit = choix(alea, o, "palette", [("d:bardage_gris", "d:lambris_blanc", ARDOISE), ("spruce_planks", "d:lambris_blanc", ARDOISE), ("d:bardage_blanc", "spruce_planks", TOLE)])
    p = Pal(mur, "d:pierre_seche", enc, toit, None, "d:porte_phare", chainage=True, cloison="d:lambris_blanc", plancher="spruce_planks", bois="spruce")
    pp = papiers(alea, 2)
    rdc = Etage(v, 2, 2, 0, [
        "##E#hh####",
        "#..|..x7.#",
        "#..D.....#",
        "#..|.....#",
        "#^.||O||||",
        "#^.|0...4#",
        "#^.|0....#",
        "#^.|..KK.#",
        "#..D.....#",
        "#C.|6...8#",
        "##E#www###"], p, m=meubles(x=("l:t2_caisse_peche", "south"), _7="cartons_archives", _0="rayon_magasin", _4=("l:t1_etagere_garage", "west"), K=("caisse_supermarche", "north"), _6="casier_peche", _8=("l:t3_jerricans_essence", "north")),
        pieces=[("entrée", 1, 1, 2, 9, "stone_bricks"), ("réserve", 4, 1, 8, 3, "spruce_planks"), ("boutique", 4, 5, 8, 9, "spruce_planks")])
    e1 = Etage(v, 2, 2, 4, [
        "##w##ww###",
        "#..|keqf.#",
        "#..D.tt..#",
        "#..|.cc..#",
        "#v.||O||||",
        "#v.|b...T#",
        "#v.|....T#",
        "#v.|j.S..#",
        "#..D..S.p#",
        "#..|.....#",
        "##w#wwww##"], p, base=-1, m=meubles(b=("bibliotheque", "east"), j=("l:t1_bibliotheque", "east"), T=("meuble_tele", "west"), S=("canape_use", "east")),
        pieces=[("palier", 1, 1, 2, 9, "spruce_planks"), ("cuisine", 4, 1, 8, 3, "d:carrelage_damier", "d:carrelage_blanc"), ("séjour", 4, 5, 8, 9, "spruce_planks", pp[0])])
    e2 = Etage(v, 2, 2, 8, [
        "##w##hh###",
        "#..|XX.Zz#",
        "#..D....I#",
        "#..||||||#",
        "#v.|LL.H.#",
        "#v.|LL..d#",
        "#v.|n....#",
        "#v.D.....#",
        "#..|..|..#",
        "#..|N..aa#",
        "##w#wwww##"], p, base=-1, m=meubles(X=("baignoire", "south"), Z=("toilettes", "south"), z=("lavabo_colonne", "south"), I=("l:t2_trousse_secours", "west"), L=("lit_double", "south"), H=("l:t2_armoire", "south"), d=("l:t2_commode", "west"), a=("armoire_chambre", "north"),
                                           N=("l:t1_table_chevet", "north"), n=("table_chevet", "east")),
        pieces=[("palier", 1, 1, 2, 9, "spruce_planks"), ("salle d'eau", 4, 1, 8, 2, "d:carrelage_damier", "d:carrelage_blanc"), ("chambre", 4, 4, 8, 9, "spruce_planks", pp[1])])
    v.boite(1, 12, 1, 12, 12, 13, "spruce_planks"); v.murs(1, 12, 1, 12, 12, 13, enc)
    toit4(v, 1, 1, 12, 13, 13, toit, 1, coupe=4, plat="spruce_planks", bas=False)
    # belvédère : pièce vitrée au sommet, échelle depuis le palier
    X0, X1, Z0, Z1 = 4, 9, 4, 10
    v.boite(X0, 15, Z0, X1, 15, Z1, "spruce_planks"); v.vide(X0, 16, Z0, X1, 18, Z1)
    for y in (16, 17, 18):
        v.murs(X0, y, Z0, X1, y, Z1, enc if y != 17 else "glass_pane")
    for x in (X0, X1):
        for z in (Z0, Z1):
            v.boite(x, 16, z, x, 18, z, enc)
    v.__dict__["toits"] = {}
    toit4(v, X0, Z0, X1, Z1, 19, toit, 1, bas=False)
    # échelle de la chambre au belvédère, contre un poteau, dans une gaine de planches
    for y in range(9, 16):
        v.pose(8, y, 10, "spruce_planks") if y < 16 and v.lire(8, y, 10) in (0, 1) else None
        v.pose(8, y, 9, "ladder[facing=north]")
    for y in (13, 14):
        for x, z in ((7, 9), (9, 9), (8, 8), (7, 8), (9, 8), (7, 10), (9, 10)):
            v.pose(x, y, z, "spruce_planks") if v.lire(x, y, z) in (0, 1) else None
    v.conteneur(8, 16, 5, "t2_sac_randonnee", "south"); v.conteneur(5, 16, 9, "t3_sac_chasse", "north"); v.meuble(5, 16, 5, "chaise_bois", "south")
    v.boite(3, 0, 14, 5, 0, 15, "stone_bricks"); v.meuble(7, 1, 14, "casier_peche", "south"); v.meuble(8, 1, 14, "casier_peche", "south"); v.conteneur(10, 1, 14, "t2_glaciere", "south"); v.pose(6, 3, 14, "d:bouee_sauvetage[facing=south]")
    rdc.volees("spruce_planks"); v.volee(3, 5, 9, "north", 4, "oak_stairs", 1, sous=None)
    [k.meubler() for k in (rdc, e1, e2)]
    chaises(v, 5, 5, 3, 10, 6)
    lampes(v, [(8, 3, 9), (8, 3, 4), (4, 3, 11), (8, 7, 4), (8, 7, 10), (8, 11, 9)])
    fondations(v)
    vieillir(v)
