"""Pavillons et grandes maisons (Clairval, Valmont, faubourgs de Bellerive)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from registre import batiment  # noqa: E402
from _maisons import *  # noqa: E402,F401,F403


@batiment("pavillon_sous_sol", "maison", (18, 14, 18), niveau=1, zones=("clairval", "tcherno"), cave=3, note="garage et cave en bas, logement à l'étage, balcon et escalier dehors")
def pavillon_sous_sol(v, alea, o):
    mur, toit = choix(alea, o, "palette", [("d:enduit_gris", TUILE_BRUNE), ("white_concrete", ARDOISE), ("d:enduit_terre", TUILE_GRISE), ("orange_concrete", BRUN)])
    c = choix(alea, o, "carrelage", ["d:carrelage_damier", "white_wool"])
    pp = papiers(alea, 2)
    bas = Pal("stone_bricks", "stone_bricks", "smooth_stone", toit, None, "dark_oak_door", chainage=False, plancher="smooth_stone", cloison="light_gray_concrete")
    p = Pal(mur, mur, "smooth_stone", toit, "spruce_trapdoor", "dark_oak_door", chainage=False)
    rdc = Etage(v, 2, 2, 0, [
        "##h###E###h###",
        "#M..|..|4..55#",
        "#$..|..|.....#",
        "#R..D..|.....#",
        "#||||..|.....#",
        "#7.x|^.|.....#",
        "#..x|^.D.....#",
        "#1..|^.|.....#",
        "#..8|^.|.....#",
        "#3..D..|6...9#",
        "##w###E#GGGG##"], bas, m=meubles(_3="cartons_archives", _9="l:t2_outils_jardin", _8="cartons_eventres", _5=("l:t2_etabli", "south"), R=None),
        pieces=[("buanderie", 1, 1, 3, 3, c, "d:carrelage_blanc"), ("cave", 1, 5, 3, 9, "smooth_stone"), ("entrée", 5, 1, 6, 9, "stone_bricks"), ("garage", 8, 1, 12, 9, "smooth_stone")])
    et = Etage(v, 2, 2, 4, [
        "##h###w###ww##",
        "#X.Z|..|.LL.a#",
        "#X.z|..|.LL.a#",
        "#I..D..D.n..Nw",
        "#||||..||||||#",
        "#keq|..|b..jA#",
        "wf..|v.|.....w",
        "w...|v.|T.mS.w",
        "#ttc|v.|T.mS.#",
        "#c..D..O....p#",
        "#www##w#WWEW##"], p, m=meubles(X=("baignoire", "east"), a=("armoire_chambre", "west"), L=("lit_double", "south"), T=("meuble_tele", "east"), S=("canape_use", "west"), m=("table_basse", "west"), A=("fauteuil_use", "south"),
                                       j=("l:t1_bibliotheque", "south"), I=("l:t2_trousse_secours", "north"), n=("table_chevet", "south"), N=("l:t2_commode", "west"), b=("bibliotheque", "south")), base=-1,
        pieces=[("salle de bain", 1, 1, 3, 3, c, "d:carrelage_blanc"), ("cuisine", 1, 5, 3, 9, c, "d:carrelage_blanc"), ("chambre", 8, 1, 12, 3, "d:moquette_grise", pp[0]), ("séjour", 8, 5, 12, 9, "d:parquet_clair", ("d:lambris_blanc", pp[1])),
                ("palier", 5, 1, 6, 9, "oak_planks")])
    v.boite(1, 8, 1, 16, 8, 13, "d:plafond_dalles")
    toit_doux(v, 1, 1, 16, 13, 9, toit, "x", pignon=mur, bas=False)
    for z in (1, 13):
        v.boite(1, 8, z, 16, 8, z, mur)
    for x in (1, 16):
        v.boite(x, 8, 1, x, 8, 13, mur)
    # balcon au-dessus du garage et escalier dehors
    for x in range(8, 17):
        v.pose(x, 4, 14, "smooth_stone"); v.pose(x, 4, 15, "smooth_stone")
        v.pose(x, 5, 15, "d:balustrade_fer")
    v.pose(16, 5, 14, "d:balustrade_fer")
    v.boite(16, 0, 15, 16, 3, 15, "stone_bricks")
    v.volee(4, 1, 15, "east", 4, "stone_brick_stairs", 1, sous="stone_bricks", degager=2)
    v.pose(8, 5, 15, "air")
    v.meuble(11, 5, 14, "plante_morte", "south"); v.meuble(15, 5, 14, "chaise_bois_renversee", "west")
    v.boite(10, 0, 14, 13, 0, 17, "gravel")
    if alea.random() < .7:                                               # la voiture est restée au garage
        v.conteneur(12, 1, 7, choix(alea, o, "voiture", ["vehicules_voiture_civile_1_jaune", "vehicules_voiture_civile_1_rouge"]), "south")
    cheminee(v, 6, 6, 9, 13, "stone_bricks")
    v.meuble(3, 1, 14, "jardiniere", "south"); v.conteneur(16, 1, 16, "t2_boite_aux_lettres", "south")
    rdc.volees("stone_bricks"); rdc.meubler(); et.meubler()
    chaises(v, 3, 5, 3, 6, 11)
    lampes(v, [(12, 3, 7), (7, 3, 10), (4, 3, 9), (12, 7, 9), (4, 7, 8), (12, 7, 5)])
    fondations(v)
    vieillir(v)


@batiment("maison_de_maitre", "maison", (20, 22, 19), niveau=2, zones=("valmont", "tcherno", "clairval"), cave=7, note="grande maison bourgeoise : toit à la Mansart, salon, bibliothèque, 4 chambres, chambre de bonne, cave")
def maison_de_maitre(v, alea, o):
    p = choix(alea, o, "palette", [Pal("d:enduit_gris", "stone_bricks", "smooth_stone", ARDOISE, None, "cherry_door", hsoub=2), Pal("gray_terracotta", "stone_bricks", "smooth_stone", ARDOISE, None, "cherry_door", hsoub=2),
                                   Pal("d:enduit_sable", "stone_bricks", "smooth_stone", ARDOISE, None, "cherry_door", hsoub=2)])
    pp = papiers(alea, 6, 4)
    v.piece(2, -4, 2, 17, 0, 14, mur="stone_bricks", sol="cobblestone", plafond="stone_bricks")
    rdc = Etage(v, 2, 2, 1, [
        "##ww###E####ww##",
        "#bb.bb|..^|keqk#",
        "#.....|..^|f...#",
        "w.SS..|..^|....w",
        "w.mm..D..^|.tt.w",
        "#.....|..^|.cc.#",
        "#.....|...||D||#",
        "#.....|...|....#",
        "w...A.D...D.cc.w",
        "w.....|...|.tt.w",
        "#...p.|...|.00.#",
        "#jj...|C..|Ycc.#",
        "#www###EE###www#"], p, h=5, hf=3, m=meubles(S=("canape_use", "south"), m=("table_basse", "south"), A=("fauteuil_use", "west"), b=("bibliotheque", "south"), _0="table_cuisine", Y=("l:t2_vaisselier", "north"), j=("l:t1_bibliotheque", "north")),
        pieces=[("salon", 1, 1, 5, 11, "d:parquet_sombre", ("d:lambris_blanc", pp[0])), ("vestibule", 7, 1, 9, 11, "d:carrelage_damier"), ("cuisine", 11, 1, 14, 5, "white_wool", "d:carrelage_blanc"),
                ("salle à manger", 11, 7, 14, 11, "d:parquet_sombre", ("d:lambris_blanc", pp[1]))])
    et = Etage(v, 2, 2, 6, [
        "##ww###w####ww##",
        "#LL.aa|..v|XX.z#",
        "#LL...|.rv|...Z#",
        "wN....|.rv|I..$w",
        "w.....D.rv|....w",
        "#d....|.r.||D||#",
        "#||||||........w",
        "#H....|..||||D|#",
        "wll...D..|H....w",
        "#ll..i|..|...00#",
        "#n..si|..|b.n00#",
        "#....j|p.|b..gx#",
        "#www###ww###www#"], p, base=-1, bande="smooth_stone", m=meubles(L=("lit_double", "south"), a=("armoire_chambre", "south"), X=("baignoire", "south"), i=("bureau_chambre", "west"), s=("chaise_bureau", "east"), H=("l:t2_armoire", "south"),
                                       d=("l:t2_commode", "east"), x=None, j=("l:t1_bibliotheque", "west"), I=("l:t2_trousse_secours", "east"), p="plante_morte", l=("lit_double", "east"), _0=("lit_double", "west"), b=("bibliotheque", "east")),
        pieces=[("chambre", 1, 1, 5, 5, "d:parquet_clair", pp[2]), ("palier", 7, 1, 14, 6, "oak_planks"), ("chambre", 1, 7, 5, 11, "d:parquet_clair", pp[3]), ("salle de bain", 11, 1, 14, 4, "d:carrelage_damier", "d:carrelage_blanc"),
                ("chambre d'enfant", 10, 8, 14, 11, "d:parquet_clair", pp[4]), ("palier", 7, 7, 8, 11, "oak_planks")])
    q = Pal("white_concrete", "white_concrete", "smooth_stone", ARDOISE, None, chainage=False)
    comb = Etage(v, 2, 2, 10, [
        "################",
        "#.8.....rv.....#",
        "#.......rv.....#",
        "#.......rv...1.#",
        "#.......r......#",
        "#||||D|..||D|||#",
        "#.....|..|.....#",
        "#.....|..|2....#",
        "#l..H.|..|.....#",
        "#l....|..|3...8#",
        "#n..s.|..|.....#",
        "#...ii|..|.....#",
        "################"], q, m=meubles(l=("lit_simple", "south"), H=("l:t2_armoire", "west"), i=("bureau_chambre", "north"), s=("chaise_bureau", "south"), _8="cartons_archives", _3="cartons_eventres", _1=("l:t2_malle", "west"),
                                           _2=("l:t2_valises_anciennes", "east")), double=False, base=-1, pieces=[("grenier", 1, 1, 14, 4, "spruce_planks"), ("chambre de bonne", 1, 6, 5, 11, "oak_planks", pp[5]), ("débarras", 10, 6, 14, 11, "spruce_planks")])
    v.boite(2, 14, 2, 17, 14, 14, "white_concrete")
    for a in ((1, 1, 18, 1), (1, 15, 18, 15), (1, 1, 1, 15), (18, 1, 18, 15)):
        v.boite(a[0], 10, a[1], a[2], 10, a[3], "smooth_stone")
    mansarde(v, 1, 1, 18, 15, 11, ARDOISE, 4, bas=False)
    for x in (4, 9, 14):
        for z, f in ((15, "south"), (1, "north")):
            lucarne_mansarde(v, x, z, 11, f, q, 2)
    for x in (1, 18):                                                    # souches de cheminée sur les pignons
        v.boite(x, 11, 8, x, 19, 9, "gray_terracotta" if p.mur != "gray_terracotta" else "stone_bricks"); v.boite(x, 20, 8, x, 20, 9, sl("stone_brick_slab"))
    foyer(v, 3, 9, 2, "east", "smooth_stone")
    # perron
    v.boite(8, 0, 16, 11, 1, 16, "stone_bricks")
    for x in range(8, 12):
        v.pose(x, 1, 17, st("stone_brick_stairs", "north"))
    for x in (7, 12):
        v.boite(x, 0, 16, x, 1, 17, "stone_bricks")
        v.meuble(x, 2, 17, "jardiniere", "south")
    v.pose(9, 1, 0, st("stone_brick_stairs", "south"))
    rdc.volees(); et.volees()
    v.volee(11, 7, 5, "north", 4, "oak_stairs", 1, sous=None)
    descente(v, 11, 7, 1, "north", 4)
    rdc.meubler(); et.meubler(); comb.meubler()
    for x, z, n, f in ((3, 3, "t2_casier_vin", "south"), (4, 3, "t2_casier_vin", "south"), (16, 3, "t2_etagere_conserves", "south"), (15, 13, "t2_tonneau", "north")):
        v.conteneur(x, -3, z, n, f)
    v.meuble(3, -3, 12, "cartons_archives", "east"); v.pose(7, -1, 8, "d:lampe_suspendue[taille=petit]"); v.pose(14, -1, 8, "d:lampe_suspendue[taille=petit]"); v.pose(5, -3, 13, "d:tas_charbon")
    for x in (7, 12):
        v.boite(x, -3, 8, x, -1, 8, "stone_bricks")
    chaises(v, 3, 2, 3, 16, 14)
    lampes(v, [(5, 5, 6), (10, 5, 12), (14, 5, 5), (14, 5, 11), (5, 9, 5), (10, 9, 9), (5, 9, 11), (14, 9, 11), (5, 13, 11)])
    fondations(v)
    vieillir(v)


@batiment("villa_tour", "maison", (20, 22, 19), niveau=2, zones=("clairval", "tcherno", "belcourt"), cave=3, note="villa à tour carrée : salon dans la tour, bibliothèque, 3 chambres, poste d'observation en haut")
def villa_tour(v, alea, o):
    p = choix(alea, o, "palette", [Pal("gray_terracotta", "stone_bricks", "smooth_stone", TUILE_GRISE, None, "dark_oak_door"), Pal("white_concrete", "d:pierre_seche", "smooth_stone", TUILE_BRUNE, None, "dark_oak_door"),
                                   Pal("d:brique_claire", "stone_bricks", "smooth_stone", ARDOISE, None, "cherry_door"), Pal("white_terracotta", "gray_terracotta", "smooth_stone", TUILE_GRISE, None, "dark_oak_door")])
    pp = papiers(alea, 5, 2)
    rdc = Etage(v, 2, 2, 0, [
        "##ww####E##ww###",
        "#keqk.|^..|bb.j#",
        "#f....|^..|....#",
        "w..c..|^..D..s.w",
        "w..tt.|^..|.ii.w",
        "#..c..D...|||||#",
        "#|oooo|...D....#",
        "#.....|...|S.A.w",
        "wy..cc|...|S...w",
        "wy..tt|C..|...p#",
        "#www###E####m.T#",
        "          #.m.T#",
        "          #....#",
        "          #WWWW#"], p, m=meubles(i=("bureau_chambre", "north"), s=("chaise_bureau", "south"), S=("canape_use", "east"), A=("fauteuil_use", "south"), b=("bibliotheque", "south"), j=("l:t1_bibliotheque", "west"), T=("meuble_tele", "west"),
                                           y=("l:t2_buffet", "east"), m=None),
        pieces=[("cuisine", 1, 1, 5, 5, "white_wool", "d:carrelage_blanc"), ("salle à manger", 1, 6, 5, 9, "d:parquet_sombre", pp[0]), ("vestibule", 7, 1, 9, 9, "d:carrelage_damier"), ("bibliothèque", 11, 1, 14, 4, "d:parquet_sombre", pp[1]),
                ("salon", 11, 6, 14, 12, "d:parquet_sombre", ("d:lambris_blanc", pp[3]))])
    et = Etage(v, 2, 2, 4, [
        "##ww####w##ww###",
        "#LL.aa|v..|X.zZ#",
        "#LL...|v..|X...#",
        "wn....|v..D....w",
        "w....d|v..|$..R#",
        "#.....D...|||||#",
        "#||||||...D....#",
        "#l..H.|...|....w",
        "wl....D...|LL..w",
        "wN..ii|p..|LL.0#",
        "#www###ww###n.0#",
        "          #d...#",
        "          #...j#",
        "          #wwww#"], p, base=-1, m=meubles(L=("lit_double", "south"), l=("lit_simple", "south"), i=("bureau_chambre", "north"), X=("baignoire", "east"), H=("l:t2_armoire", "south"), a=("armoire_chambre", "south"), _0=("armoire_chambre", "west"), R=None,
                                           d=("l:t2_commode", None), j=("l:t1_bibliotheque", "west"), N=("l:t1_table_chevet", "east")),
        pieces=[("chambre", 1, 1, 5, 5, "d:parquet_clair", pp[4]), ("palier", 7, 1, 9, 9, "oak_planks"), ("salle de bain", 11, 1, 14, 4, "d:carrelage_damier", "d:carrelage_blanc"), ("chambre d'enfant", 1, 7, 5, 9, "d:parquet_clair", pp[2]),
                ("chambre", 11, 6, 14, 12, "d:parquet_clair", pp[0])])
    # un étage de plus sur la tour
    v.boite(1, 8, 1, 18, 8, 13, "spruce_planks")
    for a in ((1, 1, 18, 1), (1, 13, 18, 13), (1, 1, 1, 13), (18, 1, 18, 13)):
        v.boite(a[0], 8, a[1], a[2], 8, a[3], "smooth_stone")
    toit4(v, 1, 1, 18, 13, 9, p.toit, 1, bas=False)
    v.piece(11, 8, 8, 18, 13, 16, mur=p.mur, sol="spruce_planks", plafond="spruce_planks")
    v.boite(11, 8, 8, 18, 8, 16, "spruce_planks"); v.murs(11, 8, 8, 18, 8, 16, "smooth_stone"); v.murs(11, 13, 8, 18, 13, 16, "smooth_stone")
    for x in (11, 18):
        for z in (8, 16):
            v.boite(x, 9, z, x, 12, z, "smooth_stone")
    for x in (13, 14, 15, 16):
        v.boite(x, 10, 16, x, 11, 16, p.vitre); v.boite(x, 10, 8, x, 11, 8, p.vitre) if x in (14, 15) else None
    for z in (11, 12, 13):
        v.boite(11, 10, z, 11, 11, z, p.vitre); v.boite(18, 10, z, 18, 11, z, p.vitre)
    v.__dict__["toits"] = {}
    toit4(v, 11, 8, 18, 16, 14, p.toit, 1, bas=False)
    # échelle de la tour, camp d'un guetteur
    v.vide(17, 8, 14, 17, 8, 14)
    for y in range(5, 9):
        v.pose(17, y, 14, "ladder[facing=west]")
    v.pose(18, 8, 14, "smooth_stone")
    v.conteneur(12, 9, 9, "t3_caisse_cartouches", "south"); v.conteneur(12, 9, 15, "t2_sac_randonnee", "north"); v.meuble(15, 9, 9, "cartons_archives", "south"); v.pose(14, 9, 14, "c:carton")
    # porche
    v.boite(8, 0, 14, 10, 0, 16, "stone_bricks")
    for x in range(7, 11):
        for z in (14, 15):
            v.pose(x, 4, z, sl(p.toit.d))
    v.boite(7, 1, 15, 7, 3, 15, "dark_oak_fence")
    v.meuble(2, 1, 14, "jardiniere", "south"); v.meuble(6, 1, 14, "banc_parc", "south")
    cheminee(v, 1, 6, 9, 16, "stone_bricks")
    rdc.volees("oak_planks"); rdc.meubler(); et.meubler()
    chaises(v, 3, 1, 3, 9, 12); chaises(v, 13, 1, 3, 16, 7)
    lampes(v, [(5, 3, 5), (10, 3, 8), (14, 3, 4), (14, 3, 12), (5, 7, 5), (10, 7, 8), (5, 7, 10), (14, 7, 12)])
    fondations(v)
    vieillir(v)


@batiment("maison_bois_galerie", "maison", (17, 16, 17), niveau=1, zones=("clairval", "marbois", "belcourt"), cave=3, note="maison en bardage à galerie couverte, étage sous le toit, 2 chambres")
def maison_bois_galerie(v, alea, o):
    mur, toit = choix(alea, o, "palette", [("d:bardage_gris", TUILE_BRUNE), ("d:bardage_rouge", ARGENT), ("d:bardage_blanc", TOLE)])
    p = Pal(mur, "d:pierre_seche", None, toit, None, "dark_oak_door", chainage=False, cloison="d:lambris_blanc", plancher="oak_planks")
    pp = papiers(alea, 3, 2)
    rdc = Etage(v, 2, 2, 0, [
        "##ww##E##hh##",
        "#keqkf.|XX.Z#",
        "#......|...z#",
        "w..c...D..I.#",
        "w..tt..|||||#",
        "#..cc......^#",
        "#..........^w",
        "wT.mS....jb^#",
        "wT.mS..A..b^#",
        "#www##E##www#"], p, m=meubles(X=("baignoire", "south"), T=("meuble_tele", "east"), S=("canape_use", "west"), m=("table_basse", "west"), A=("fauteuil_use", "west"), j=("l:t1_bibliotheque", "north"), b=("bibliotheque", "west"), I=("l:t2_trousse_secours", "north")),
        pieces=[("salle de bain", 8, 1, 11, 3, "d:carrelage_damier", "d:carrelage_blanc"), ("cuisine", 1, 1, 6, 4, "white_wool"), ("séjour", 1, 5, 11, 8, "d:parquet_clair")])
    et = Etage(v, 2, 2, 4, [
        "#############",
        "#LL..|.|l..g#",
        "#LL..|.|l...#",
        "wn...|.|N...w",
        "wHd..D.D..iiw",
        "#||||..|||.v#",
        "#8........rv#",
        "#1........rv#",
        "#...3.....rv#",
        "#############"], p, base=-1, m=meubles(L=("lit_double", "south"), l=("lit_simple", "south"), H=("l:t2_armoire", "north"), d=("l:t2_commode", "north"), i=("bureau_chambre", "north"), _8="cartons_archives", _1=("l:t2_malle", "east"), _3="cartons_eventres",
                                           g=("l:t1_coffre_jouets", "south")),
        pieces=[("chambre", 1, 1, 4, 4, "oak_planks", pp[0]), ("chambre d'enfant", 8, 1, 11, 4, "oak_planks", pp[2]), ("palier", 1, 5, 11, 8, "oak_planks")])
    v.boite(2, 8, 2, 14, 8, 11, "d:lambris_blanc")
    top = toit2(v, 1, 1, 15, 12, 6, toit, "x", pignon=mur, bas=False)
    # grande lucarne rampante au sud
    for x in range(4, 11):
        for y in range(5, 9):
            v.pose(x, y, 11, mur if y != 7 or x in (4, 10) else p.vitre)
            v.pose(x, 6, 11, p.vitre) if 4 < x < 10 else None
        for z in range(8, 13):
            v.pose(x, 9 if z < 11 else 9, z, sl(toit.d, "top" if z < 11 else "bottom"))
        for z in range(8, 11):
            for y in range(6, 9):
                if toit.e.split(":")[-1] in v.nom_de(x, y, z) or v.nom_de(x, y, z).endswith("lambris_blanc") and y < 8:
                    v.pose(x, y, z, "air")
            v.pose(x, 8, z, "d:lambris_blanc") if v.libre(x, 8, z) else None
    # galerie
    galerie(v, 1, 13, 15, 15, p, 3, 7, marches=(7, 9))
    for x in range(0, 17):
        v.pose(x, 4, 13, sl(toit.d, "top")); v.pose(x, 4, 14, sl(toit.d)); v.pose(x, 4, 15, sl(toit.d)); v.pose(x, 3, 16, sl(toit.d, "top"))
    for x in (7, 8, 9):
        v.pose(x, 0, 16, "spruce_planks")
    v.meuble(3, 1, 13, "banc_parc", "south"); v.meuble(12, 1, 13, "table_bistrot", "south"); v.meuble(13, 1, 13, "chaise_bistrot", "west"); v.conteneur(14, 1, 13, "t2_caisse_bouteilles", "south")
    cheminee(v, 1, 5, 0, top + 1, "d:pierre_seche", "cobblestone_slab"); 
    rdc.volees("oak_planks"); rdc.meubler(); et.meubler()
    chaises(v, 3, 1, 3, 9, 8)
    lampes(v, [(5, 3, 5), (7, 3, 9), (11, 3, 4), (4, 7, 5), (12, 7, 5), (6, 7, 9)])
    fondations(v)
    vieillir(v)
