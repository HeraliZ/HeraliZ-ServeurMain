"""Maisons de ville mitoyennes : façades étroites, murs pleins à l'est et à l'ouest (elles se collent), 2 à 3 niveaux.
La largeur du volume est exactement celle de la maison, et le nu de la façade est toujours à 3 cases du bord sud (z = p - 3) : alignées par le sud, elles se touchent sans trou."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _maisons import *  # noqa: E402,F401,F403

PIERRE_ = "smooth_stone"


def corniche(v, x0, x1, z, y, m, f="south"):
    """Corniche en saillie sous le toit."""
    for x in range(x0, x1 + 1):
        v.pose(x, y, z, st(m, OPP[f], "top"))


@maison("mitoyenne_brique", "maison", (10, 21, 20), niveau=1, zones=("tcherno", "valmont", "port", "belcourt"), cave=3, note="mitoyenne étroite en brique, 3 niveaux, escalier au milieu, cour derrière")
def mitoyenne_brique(v, alea, o):
    mur, soub, toit = choix(alea, o, "palette", [("d:brique_claire", "stone_bricks", TUILE_GRISE), ("white_terracotta", "gray_terracotta", ARDOISE), ("gray_terracotta", "stone_bricks", ARDOISE)])
    p = Pal(mur, soub, PIERRE_, toit, None, choix(alea, o, "porte", ["cherry_door", "dark_oak_door"]), chainage=False)
    pp = papiers(alea, 4, 3)
    rdc = Etage(v, 1, 2, 0, [
        "#E#www##",
        "#.kekqf#",
        "#......#",
        "#..c...#",
        "#.tt..x#",
        "#O|||||#",
        "#.>>>>.#",
        "#......#",
        "#.|O|||#",
        "#.|...T#",
        "#.|...T#",
        "#.|b...#",
        "#.|bSS.#",
        "#C|...p#",
        "#E#wwww#"], p, m=meubles(T=("meuble_tele", "west"), S=("canape_use", "north"), b=("l:t1_bibliotheque", "east")),
        pieces=[("cuisine", 1, 1, 6, 4, "d:carrelage_damier", "d:carrelage_blanc"), ("entrée", 1, 6, 6, 7, "smooth_stone"), ("entrée", 1, 8, 1, 13, "smooth_stone"), ("séjour", 3, 9, 6, 13, "d:parquet_sombre", ("d:lambris_blanc", pp[0]))])
    e1 = Etage(v, 1, 2, 4, [
        "##hh#ww#",
        "#XX.M$.#",
        "#......#",
        "#Z|.U.z#",
        "#.D..R.#",
        "#|||||D#",
        "#|vvvv.#",
        "#|<<<<.#",
        "#|||||D#",
        "#H.aa..#",
        "#......#",
        "#LL...d#",
        "#LL...j#",
        "#n....p#",
        "#ww##ww#"], p, base=-1, bande=PIERRE_, m=meubles(X=("baignoire", "south"), U=("douche", "north"), a=("armoire_chambre", "south"), H=("l:t2_armoire", "south"), L=("lit_double", "east"), d=("l:t2_commode", "west"), n=("table_chevet", "east"), p="plante_morte"),
        pieces=[("salle de bain", 1, 1, 6, 4, "d:carrelage_damier", "d:carrelage_blanc"), ("palier", 1, 6, 6, 7, "oak_planks"), ("chambre", 1, 9, 6, 13, "d:parquet_clair", pp[1])])
    e2 = Etage(v, 1, 2, 8, [
        "########",
        "#......#",
        "#.LL.ii#",
        "#nLL.s.#",
        "#.....H#",
        "#D|||||#",
        "#......#",
        "#.vvvv.#",
        "#D|||||#",
        "#..g..8#",
        "#.....l#",
        "#...n.l#",
        "#......#",
        "#......#",
        "########"], p, base=-1, m=meubles(L=("lit_defait", "south"), i=("bureau_chambre", "south"), s=("chaise_bureau", "north"), H=("l:t2_armoire", "west"), n=("table_chevet", "south"), g=("l:t1_coffre_jouets", "south"), l=("lit_simple", "south"), _8="cartons_archives"),
        pieces=[("chambre", 1, 1, 6, 4, "oak_planks", pp[2]), ("palier", 1, 6, 6, 7, "oak_planks"), ("chambre d'enfant", 1, 9, 6, 13, "oak_planks", pp[3])])
    v.boite(1, 12, 2, 8, 12, 16, "white_concrete")
    toit2(v, 0, 1, 9, 17, 10, toit, "x", debp=0, pignon=mur, bas=False)
    for x, z, f in ((4, 15, "south"), (5, 3, "north")):
        lucarne(v, x, z, 10, f, p, 3, 3, 4)
    corniche(v, 0, 9, 18, 9, "stone_brick_stairs")
    v.boite(0, 9, 17, 9, 9, 17, PIERRE_)
    for x in (0,):                                                       # souche sur le mur mitoyen
        v.boite(x, 10, 8, x, 20, 9, mur)
    v.boite(0, 20, 8, 0, 20, 9, sl("stone_brick_slab"))
    v.boite(2, 0, 18, 2, 0, 19, "stone_bricks"); v.meuble(5, 1, 18, "jardiniere", "south"); v.meuble(6, 1, 18, "jardiniere", "south"); v.conteneur(8, 1, 18, "t1_poubelle_metal", "south")
    rdc.volees("oak_planks"); e1.volees(); [k.meubler() for k in (rdc, e1, e2)]
    chaises(v, 2, 1, 3, 7, 6)
    lampes(v, [(4, 3, 4), (3, 3, 9), (6, 3, 13), (4, 7, 4), (4, 7, 12), (7, 7, 8), (4, 11, 4), (4, 11, 12)])
    fondations(v)
    vieillir(v)


@maison("mitoyenne_oriel", "maison", (11, 20, 18), niveau=1, zones=("tcherno", "valmont", "port"), cave=3, note="mitoyenne à oriel et combles à la Mansart, 3 chambres")
def mitoyenne_oriel(v, alea, o):
    mur, soub, toit = choix(alea, o, "palette", [("d:enduit_terre", "stone_bricks", ARDOISE), ("d:enduit_gris", "stone_bricks", TUILE_GRISE), ("white_concrete", "stone_bricks", ARDOISE)])
    p = Pal(mur, soub, PIERRE_, toit, None, "dark_oak_door", chainage=False, hsoub=1)
    pp = papiers(alea, 5, 3)
    rdc = Etage(v, 1, 2, 0, [
        "##E##www#",
        "#..|keqk#",
        "#..|f...#",
        "#..|.cc.#",
        "#..D.tt.#",
        "#^.|.cc.#",
        "#^.||O||#",
        "#^.|b..T#",
        "#^.|b..T#",
        "#..|....#",
        "#..D.SS.#",
        "#C.|...p#",
        "##E#wwww#"], p, m=meubles(T=("meuble_tele", "west"), S=("canape_use", "north"), b=("bibliotheque", "east")),
        pieces=[("entrée", 1, 1, 2, 11, "d:carrelage_damier"), ("cuisine", 4, 1, 7, 5, "white_wool", "d:carrelage_blanc"), ("séjour", 4, 7, 7, 11, "d:parquet_sombre", ("d:lambris_blanc", pp[0]))])
    e1 = Etage(v, 1, 2, 4, [
        "##w##hh##",
        "#..|XX.Z#",
        "#..D...z#",
        "#..|I..M#",
        "#..||||||",
        "#v.|LL.H#",
        "#v.|LL..#",
        "#v.|n..d#",
        "#v.D....#",
        "#..|||||#",
        "#..D.ii.#",
        "#p.|j.s.#",
        "##w#wwww#"], p, base=-1, bande=PIERRE_, m=meubles(X=("baignoire", "south"), I=("l:t2_trousse_secours", "north"), L=("lit_double", "south"), H=("l:t2_armoire", "west"), d=("l:t2_commode", "west"), n=("table_chevet", "north"), i=("bureau_travail", "south"),
                                            j=("l:t1_bibliotheque", "east"), s=("chaise_bureau", "north")),
        pieces=[("palier", 1, 1, 2, 11, "oak_planks"), ("salle de bain", 4, 1, 7, 3, "d:carrelage_damier", "d:carrelage_blanc"), ("chambre", 4, 5, 7, 8, "d:parquet_clair", pp[1]), ("bureau", 4, 10, 7, 11, "d:parquet_sombre", pp[2])])
    q = Pal("white_concrete", "white_concrete", PIERRE_, toit, None, chainage=False)
    e2 = Etage(v, 1, 2, 8, [
        "#########",
        "#..|l..g#",
        "#..|l...#",
        "#..D...N#",
        "#..|H...#",
        "#v.|||||#",
        "#v.|...8#",
        "#v.D.3..#",
        "#v.|||||#",
        "#..|....#",
        "#..D..LL#",
        "#1.|H.LL#",
        "#########"], q, double=False, base=-1, m=meubles(l=("lit_simple", "south"), g=("l:t1_coffre_jouets", "south"), H=("l:t2_armoire", "north"), N=("l:t1_table_chevet", "west"), _8="cartons_eventres", _3="cartons_archives", L=("lit_defait", "west"),
                                                          _1=("l:t2_malle", "north")),
        pieces=[("palier", 1, 1, 2, 11, "oak_planks"), ("chambre d'enfant", 4, 1, 7, 4, "oak_planks", pp[3]), ("débarras", 4, 6, 7, 7, "spruce_planks"), ("chambre", 4, 9, 7, 11, "oak_planks", pp[4])])
    v.boite(1, 12, 2, 9, 12, 14, "white_concrete")
    # Mansart côté rue et côté cour, pignons pleins
    for x in range(0, 11):
        for z, f in ((15, "south"), (1, "north")):
            dz = VEC[f][1]
            v.pose(x, 8, z, PIERRE_); v.pose(x, 8, z + dz, st("stone_brick_stairs", OPP[f], "top"))
            v.boite(x, 9, z, x, 11, z, toit.p); v.pose(x, 12, z, st(toit.e, OPP[f]))
        for k, z in enumerate(range(2, 9)):
            for zz in (z, 16 - z):
                v.pose(x, 13 + (k >> 1), zz, sl(toit.d, "top" if k & 1 else "bottom"))
                if x in (0, 10):
                    v.boite(x, 8, zz, x, 12 + (k >> 1), zz, mur)
    v.boite(0, 8, 1, 0, 11, 1, mur); v.boite(10, 8, 1, 10, 11, 1, mur); v.boite(0, 8, 15, 0, 11, 15, mur); v.boite(10, 8, 15, 10, 11, 15, mur)
    lucarne_mansarde(v, 6, 15, 9, "south", q, 3, toit); lucarne_mansarde(v, 2, 15, 9, "south", q, 1, toit); lucarne_mansarde(v, 6, 1, 9, "north", q, 2, toit)
    # oriel au premier
    for x in range(5, 10):
        v.pose(x, 4, 16, PIERRE_ if x in (5, 9) else mur); v.pose(x, 5, 16, mur)
        for y in (6, 7):
            v.pose(x, y, 16, p.vitre); v.pose(x, y, 15, "air" if 5 <= x <= 8 else v.nom_de(x, y, 15) or "air")
        v.pose(x, 8, 16, sl(toit.d))
    for x in (6, 8):
        v.pose(x, 3, 16, st("stone_brick_stairs", "north", "top"))
    v.boite(0, 14, 7, 0, 18, 8, "gray_terracotta"); v.boite(0, 19, 7, 0, 19, 8, sl("stone_brick_slab"))
    v.boite(2, 0, 16, 4, 0, 17, "stone_bricks"); v.meuble(6, 1, 17, "banc_parc", "south")
    rdc.volees("oak_planks"); v.volee(2, 5, 10, "north", 4, "oak_stairs", 1, sous=None)
    [k.meubler() for k in (rdc, e1, e2)]
    chaises(v, 2, 1, 3, 9, 8); chaises(v, 5, 5, 12, 9, 13)
    lampes(v, [(6, 3, 4), (6, 3, 10), (3, 3, 11), (6, 7, 4), (6, 7, 9), (3, 7, 3), (6, 11, 4), (6, 11, 12)])
    fondations(v)
    vieillir(v)


@maison("mitoyenne_redents", "maison", (9, 22, 18), niveau=1, zones=("tcherno", "port", "belcourt"), cave=3, note="pignon à redents sur rue, atelier d'artisan en bas, logement au-dessus, comble habité")
def mitoyenne_redents(v, alea, o):
    mur, enc, toit = choix(alea, o, "palette", [("white_terracotta", PIERRE_, TUILE_BRUNE), ("gray_terracotta", PIERRE_, TUILE_GRISE), ("d:brique_claire", PIERRE_, TUILE_BRUNE)])
    p = Pal(mur, "stone_bricks", enc, toit, None, "d:porte_cloutee_sombre", chainage=True)
    pp = papiers(alea, 4)
    rdc = Etage(v, 1, 2, 0, [
        "#E#www#",
        "#.keqf#",
        "#.....#",
        "#.tt..#",
        "#.cc.x#",
        "#O||||#",
        "#>>>>.#",
        "#.....#",
        "#|ooo|#",
        "#5....#",
        "#5...4#",
        "#6...8#",
        "#E#WWW#"], p, m=meubles(_5=("l:t2_etabli", "east"), _8="cartons_eventres", _6=("l:t2_caisse_outils", "north")),
        pieces=[("cuisine", 1, 1, 5, 4, "polished_deepslate", "d:carrelage_blanc"), ("passage", 1, 6, 5, 7, "stone_bricks"), ("atelier", 1, 8, 5, 11, "stone_bricks", "d:lambris_blanc")])
    e1 = Etage(v, 1, 2, 4, [
        "##hh###",
        "#XX.Z.#",
        "#....z#",
        "#M...I#",
        "#U....#",
        "#||||D#",
        "#vvvv.#",
        "#<<<<.#",
        "#||||D#",
        "#T....#",
        "#T..S.#",
        "#b..Sp#",
        "#wwwww#"], p, base=-1, m=meubles(X=("baignoire", "south"), U=("douche", "east"), M=("l:t1_lave_linge", "east"), I=("l:t2_trousse_secours", "west"), T=("meuble_tele", "east"), S=("canape_use", "west"), b=("bibliotheque", "east")),
        pieces=[("salle de bain", 1, 1, 5, 4, "d:carrelage_damier", "d:carrelage_blanc"), ("palier", 1, 6, 5, 7, "oak_planks"), ("séjour", 1, 9, 5, 11, "d:parquet_sombre", ("d:lambris_blanc", pp[0]))])
    e2 = Etage(v, 1, 2, 8, [
        "##ww###",
        "#LL.ii#",
        "#LL.s.#",
        "#n....#",
        "#..H.d#",
        "#D||||#",
        "#.....#",
        "#vvvv.#",
        "#D||||#",
        "#.....#",
        "#.00.H#",
        "#.00.j#",
        "##www##"], p, base=-1, m=meubles(L=("lit_double", "south"), i=("bureau_chambre", "south"), s=("chaise_bureau", "north"), H=("l:t2_armoire", "north"), d=("l:t2_commode", "north"), n=("table_chevet", "east"), _0=("lit_defait", "north"), j=("l:t1_bibliotheque", "west")),
        pieces=[("chambre", 1, 1, 5, 4, "oak_planks", pp[1]), ("palier", 1, 6, 5, 7, "oak_planks"), ("chambre", 1, 9, 5, 11, "oak_planks", pp[2])])
    v.boite(0, 12, 1, 8, 12, 15, "oak_planks")
    for z in (1, 15):
        v.boite(0, 12, z, 8, 12, z, enc)
    for x in (0, 8):
        v.boite(x, 12, 1, x, 12, 15, mur)
    toit2(v, 0, 1, 8, 14, 14, toit, "z", deb=0, debp=0, pignon=mur, bas=13)
    for x in (0, 8):
        v.boite(x, 13, 1, x, 13, 15, mur)
    for z in (1,):
        v.boite(1, 13, z, 7, 13, z, mur)
    v.vide(1, 13, 2, 7, 13, 14)
    # pignon à redents
    v.boite(0, 13, 15, 8, 20, 15, "")
    for k, (y0, y1) in enumerate(((13, 14), (15, 16), (17, 18), (19, 19))):
        v.boite(k, y0, 15, 8 - k, y1, 15, mur)
        for x in (k, 8 - k):
            v.pose(x, y1 + 1, 15, sl("smooth_stone_slab"))
    v.pose(4, 20, 15, mur); v.pose(4, 21, 15, sl("smooth_stone_slab"))
    for x in (3, 4, 5):
        v.boite(x, 14, 15, x, 15, 15, p.vitre)
    v.boite(3, 16, 15, 5, 16, 15, enc); v.boite(3, 13, 15, 5, 13, 15, enc); v.pose(4, 18, 15, p.vitre)
    v.boite(4, 15, 1, 4, 16, 1, p.vitre)
    # comble : échelle depuis la chambre sur rue
    v.vide(6, 12, 11, 6, 12, 11)
    for y in range(9, 13):
        v.pose(6, y, 11, "ladder[facing=west]")
    v.conteneur(5, 13, 13, "t2_malle", "north") ; v.meuble(3, 13, 12, "lit_simple", "north"); v.conteneur(4, 13, 4, "t2_valises_anciennes", "south"); v.meuble(5, 13, 6, "cartons_archives", "south")
    # enseigne, marche, caisses devant l'atelier
    v.boite(1, 0, 16, 2, 0, 17, "stone_bricks"); v.pose(3, 4, 16, "d:lanterne_fer[facing=south,pose=mur]"); v.conteneur(7, 1, 16, "t1_palette_cartons", "south") ; v.pose(0, 0, 17, "stone_bricks") if False else None
    rdc.volees("oak_planks"); e1.volees(); [k.meubler() for k in (rdc, e1, e2)]
    chaises(v, 2, 1, 3, 6, 6)
    lampes(v, [(4, 3, 4), (4, 3, 12), (4, 7, 4), (4, 7, 11), (4, 11, 4), (4, 11, 11)])
    fondations(v)
    vieillir(v)


@maison("mitoyenne_boutique", "maison", (12, 17, 19), niveau=1, zones=("tcherno", "clairval", "valmont", "port"), cave=3, note="épicerie au rez-de-chaussée, deux niveaux de logement, toit-terrasse")
def mitoyenne_boutique(v, alea, o):
    mur, bois = choix(alea, o, "palette", [("d:enduit_gris", "dark_oak_planks"), ("orange_concrete", "dark_oak_planks"), ("d:enduit_terre", "spruce_planks"), ("white_concrete", "spruce_planks")])
    p = Pal(mur, "stone_bricks", PIERRE_, ARDOISE, None, "cherry_door", chainage=False)
    pp = papiers(alea, 4, 2)
    rdc = Etage(v, 1, 2, 0, [
        "##E##E#hh#",
        "#..|8.4.3#",
        "#..|8...7#",
        "#..D....x#",
        "#^.|||O||#",
        "#^.|0....#",
        "#^.|0.22.#",
        "#^.|0.22.#",
        "#^.|0....#",
        "#..|0.22.#",
        "#..|..22.#",
        "#..|....G#".replace("G", "9"),
        "#C.|.KK..#",
        "##E#WWEWW#"], p, h=5, m=meubles(_8="cartons_archives", _3="cartons_eventres", _4=("l:t1_eta_4", "south"), _7="l:t2_caisse_bouteilles", _0=("rayon_magasin", "east"), _2=("rayon_magasin_vide", "south"), K=("caisse_supermarche", "north"),
                                          _9=("l:t1_frigo_boissons", "west")),
        pieces=[("entrée", 1, 1, 2, 12, "d:carrelage_damier"), ("réserve", 4, 1, 8, 3, "smooth_stone"), ("épicerie", 4, 5, 8, 12, "white_wool", "d:lambris_blanc")])
    e1 = Etage(v, 1, 2, 5, [
        "##w##ww###",
        "#..|keqf.#",
        "#..D.....#",
        "#..|.tt.y#",
        "#v.|.cc.y#",
        "#v.||||||#",
        "#v.|XX.Z.#",
        "#v.D...zI#",
        "#v.||||||#",
        "#..|bj.TT#",
        "#..D.....#",
        "#..|..SS.#",
        "#p.|A....#",
        "##w#wwwww#"], p, base=-1, bande=PIERRE_, m=meubles(y=("l:t2_buffet", "west"), X=("baignoire", "south"), I=("l:t2_trousse_secours", "west"), T=("meuble_tele", "south"), S=("canape_use", "north"), b=("bibliotheque", "south"), j=("l:t1_bibliotheque", "south"), A=("fauteuil_use", "east")),
        pieces=[("palier", 1, 1, 2, 12, "oak_planks"), ("cuisine", 4, 1, 8, 4, "white_wool", "d:carrelage_blanc"), ("salle de bain", 4, 6, 8, 7, "d:carrelage_damier", "d:carrelage_blanc"), ("séjour", 4, 9, 8, 12, "d:parquet_clair", ("d:lambris_blanc", pp[0]))])
    e2 = Etage(v, 1, 2, 9, [
        "##w##ww###",
        "#..|.LL.H#",
        "#..D.LL..#",
        "#..|n...d#",
        "#v.||||||#",
        "#v.|l..ii#",
        "#v.|l..s.#",
        "#v.D....g#",
        "#..||||||#",
        "#..|....a#",
        "#..D....a#",
        "#..|5500.#".replace("5500.", ".00.."),
        "#1.|n00.j#",
        "##w#ww#ww#"], p, base=-1, bande=PIERRE_, m=meubles(L=("lit_double", "south"), H=("l:t2_armoire", "west"), d=("l:t2_commode", "west"), l=("lit_simple", "south"), i=("bureau_chambre", "south"), s=("chaise_bureau", "north"), g=("l:t1_coffre_jouets", "west"),
                                            a=("armoire_chambre", "west"), _0=("lit_defait", "north"), j=("l:t1_bibliotheque", "north"), _1=("l:t2_valises_anciennes", "north"), n=("table_chevet", None)),
        pieces=[("palier", 1, 1, 2, 12, "oak_planks"), ("chambre", 4, 1, 8, 3, "d:parquet_clair", pp[1]), ("chambre d'enfant", 4, 5, 8, 7, "d:parquet_clair", pp[2]), ("chambre", 4, 9, 8, 12, "d:parquet_clair", pp[3])])
    # toit-terrasse : dalle, gravier, acrotère et corniche
    v.boite(0, 13, 1, 11, 13, 16, "smooth_stone"); v.boite(1, 13, 2, 10, 13, 15, "gravel"); v.boite(1, 12, 2, 10, 12, 15, "d:plafond_dalles") if False else None
    v.murs(0, 13, 1, 11, 14, 16, mur)
    for x in range(0, 12):
        v.pose(x, 15, 1, sl("smooth_stone_slab")); v.pose(x, 15, 16, sl("smooth_stone_slab"))
    for z in range(2, 16):
        v.pose(0, 15, z, sl("smooth_stone_slab")); v.pose(11, 15, z, sl("smooth_stone_slab"))
    corniche(v, 0, 11, 17, 13, "stone_brick_stairs")
    v.vide(3, 13, 4, 3, 13, 4)
    for y in range(10, 14):
        v.pose(3, y, 4, "ladder[facing=west]")
    v.pose(4, 13, 4, "smooth_stone")
    v.boite(8, 14, 4, 9, 15, 5, "gray_terracotta"); v.boite(8, 16, 4, 9, 16, 5, sl("smooth_stone_slab")); v.pose(6, 14, 12, "d:antenne_parabolique[facing=south]"); v.conteneur(9, 14, 14, "t2_materiel_camping", "west"); v.pose(7, 14, 14, "c:carton")
    # devanture : vitrine au ras de la rue, encadrée de bois, store
    for x in range(4, 11):
        for y in range(1, 5):
            cadre = x in (4, 10) or y == 4
            porte = x == 7 and y < 3
            v.pose(x, y, 16, bois if cadre else ("air" if porte else (p.vitre)))
            if 5 <= x <= 9 and y < 4 and x != 7:
                v.pose(x, y, 15, "air")
        v.pose(x, 0, 16, "stone_bricks")
    v.pose(7, 3, 16, bois)
    for x in range(4, 11):
        v.pose(x, 4, 17, "d:toile_rayee_rouge") if False else v.pose(x, 4, 17, sl("dark_oak_slab" if "dark" in bois else "spruce_slab", "top"))
    v.conteneur(5, 1, 17, "t1_cagettes_marche", "south"); v.conteneur(9, 1, 17, "t1_presentoir_journaux", "south"); v.meuble(3, 1, 17, "poubelle_ville", "south")
    v.boite(2, 0, 17, 9, 0, 17, "stone_bricks")
    rdc.volees("oak_planks"); v.volee(2, 6, 9, "north", 4, "oak_stairs", 1, sous=None)
    [k.meubler() for k in (rdc, e1, e2)]
    chaises(v, 5, 6, 3, 9, 7)
    lampes(v, [(7, 4, 9), (7, 4, 13), (7, 8, 5), (7, 8, 13), (3, 8, 3), (7, 12, 5), (7, 12, 12), (3, 4, 13)])
    fondations(v)
    vieillir(v)


@maison("mitoyenne_porche", "maison", (12, 20, 18), niveau=1, zones=("tcherno", "valmont"), cave=3, note="passage couvert vers la cour, loge de gardien, deux niveaux à pans de bois")
def mitoyenne_porche(v, alea, o):
    if o.get("palette", 0) >= 3:                                         # 3 à 7 : seulement si on les demande (mêmes numéros que les maisons de bourg)
        bois, torchis, toit = [("stripped_dark_oak_log", "d:enduit_blanc", TUILE_BRUNE), ("spruce_log", "d:enduit_sable", TUILE_BRUNE), ("stripped_dark_oak_log", "d:enduit_blanc_use", ARDOISE),
                               ("stripped_dark_oak_log", "white_concrete", TUILE_BRUNE), ("spruce_log", "orange_concrete", TUILE_GRISE)][(o["palette"] - 3) % 5]
    else:
        bois, torchis, toit = choix(alea, o, "palette", [("stripped_dark_oak_log", "d:enduit_gris", TUILE_GRISE), ("spruce_log", "orange_concrete", ARDOISE), ("stripped_dark_oak_log", "orange_concrete", TUILE_BRUNE)])
    p = Pal("d:pierre_seche", "d:pierre_seche", PIERRE_, toit, None, "dark_oak_door", chainage=False)
    h = Pal(torchis, torchis, None, toit, None, chainage=False)
    pp = papiers(alea, 4, 3)
    rdc = Etage(v, 1, 2, 0, [
        "    ##ww##",
        "    #keq.#",
        "    #.cc.#",
        "    w.tt.#",
        "    #....#",
        "    ##|D|#",
        "    #...^#",
        "    #...^#",
        "    E...^#",
        "    #...^#",
        "    #...^#",
        "    #C...#",
        "    ##ww##"], p, h=5, m=meubles(), pieces=[("loge", 5, 1, 8, 4, "polished_deepslate"), ("entrée", 5, 6, 8, 11, "stone_bricks")])
    # passage : sol pavé, mur mitoyen à l'ouest, voûte
    v.boite(0, 0, 1, 1, 4, 15, "d:pierre_seche"); v.boite(2, 0, 1, 4, 0, 15, "cobblestone"); v.vide(2, 1, 1, 4, 4, 15)
    for z in (1, 6, 10, 15):
        v.pose(2, 4, z, st("stone_brick_stairs", "west", "top")); v.pose(4, 4, z, st("stone_brick_stairs", "east", "top")); v.pose(3, 4, z, "stone_bricks") if z in (1, 15) else None
    e1 = Etage(v, 1, 2, 5, [
        "##ww##h###",
        "#keqf|XX.#",
        "#....|..Z#",
        "#.tt.|z..#",
        "#.cc.||D|#",
        "#|O|||...#",
        "#b.......#",
        "#T.mS...v#",
        "#T.mS...v#",
        "#.......v#",
        "#A......v#",
        "#..j.y..|#".replace("j.y", "jyy"),
        "#www##ww##"], h, base=-1, m=meubles(X=("baignoire", "south"), T=("meuble_tele", "east"), S=("canape_use", "west"), m=("table_basse", "west"), b=("bibliotheque", "east"), A=("fauteuil_use", "east"), j=("l:t1_bibliotheque", "north"), y=("l:t2_buffet", "north")),
        pieces=[("cuisine", 1, 1, 4, 4, "polished_deepslate", "d:carrelage_blanc"), ("salle de bain", 6, 1, 8, 3, "polished_deepslate", "d:carrelage_blanc"), ("séjour", 1, 5, 8, 11, "d:parquet_sombre", pp[0])])
    e2 = Etage(v, 1, 2, 9, [
        "##ww##ww##",
        "#LL.a|ll.#",
        "#LL.a|ll.#",
        "#n...|..H#",
        "#..d.|.N.#",
        "#|D|||D||#",
        "#.......v#",
        "#.......v#",
        "#|||D||.v#",
        "#l...g|.v#",
        "#l....|.|#",
        "#N..ii|1|#",
        "#www##ww##"], h, base=-1, m=meubles(L=("lit_double", "south"), a=("armoire_chambre", "west"), l=("lit_double", "south"), H=("l:t2_armoire", "west"), d=("l:t2_commode", "north"), N=("l:t1_table_chevet", "north"), i=("bureau_chambre", "north"),
                                            g=("l:t1_coffre_jouets", "south"), _1=("l:t2_malle", "north")),
        pieces=[("chambre", 1, 1, 4, 4, "oak_planks", pp[1]), ("chambre", 6, 1, 8, 4, "oak_planks", pp[2]), ("palier", 1, 6, 8, 7, "oak_planks"), ("chambre d'enfant", 1, 9, 5, 11, "oak_planks", pp[3])])
    colombages(v, 0, 1, 11, 15, 5, 13, bois, torchis, 3, ("south", "north"))
    for z in (1, 15):
        v.boite(0, 9, z, 11, 9, z, bois + "[axis=x]")
    v.boite(0, 13, 1, 11, 13, 15, "spruce_planks")
    for z in (1, 15):
        v.boite(0, 13, z, 11, 13, z, bois + "[axis=x]")
    for x in (0, 11):
        v.boite(x, 5, 2, x, 13, 14, torchis)
    toit2(v, 0, 1, 11, 15, 14, toit, "x", debp=0, pignon=torchis, bas=False)
    lucarne(v, 3, 13, 14, "south", h, 3, 3, 4); lucarne(v, 8, 13, 14, "south", h, 3, 3, 4)
    v.boite(11, 14, 7, 11, 21, 8, "stone_bricks") if False else None
    rdc.volees("oak_planks"); v.volee(9, 6, 11, "north", 4, "oak_stairs", 1, sous=None) if False else v.volee(9, 6, 11, "north", 4, "oak_stairs", 1, sous=None)
    [k.meubler() for k in (rdc, e1, e2)]
    v.entree(3, 16, "south", 1, False)
    v.conteneur(2, 1, 3, "t1_bac_roulant", "east"); v.conteneur(2, 1, 12, "t2_brouette", "east")
    chaises(v, 2, 1, 3, 9, 6); chaises(v, 2, 6, 3, 5, 6)
    lampes(v, [(3, 4, 8), (7, 4, 4), (7, 4, 10), (3, 8, 4), (4, 8, 10), (4, 12, 4), (8, 12, 4), (4, 12, 12)])
    fondations(v)
    vieillir(v)
