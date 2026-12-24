"""Pavillons et maisons de village (Clairval, Valmont, faubourgs de Bellerive)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from registre import batiment  # noqa: E402
from _maisons import *  # noqa: E402,F401,F403

CREME = Pal("white_concrete", "stone_bricks", "smooth_stone", TUILE_BRUNE, "spruce_trapdoor", "dark_oak_door")
SABLE = Pal("orange_concrete", "stone_bricks", "smooth_stone", TUILE_GRISE, "dark_oak_trapdoor", "dark_oak_door")
GRIS = Pal("d:enduit_gris", "stone_bricks", "smooth_stone", ARDOISE, "spruce_trapdoor", "dark_oak_door")
TAUPE = Pal("d:enduit_terre", "d:pierre_seche", "smooth_stone", BRUN, "dark_oak_trapdoor", "dark_oak_door")
BRIQUE = Pal("gray_terracotta", "stone_bricks", "smooth_stone", ARDOISE, None, "dark_oak_door")
CLAIRE = Pal("d:brique_claire", "stone_bricks", "smooth_stone", TUILE_GRISE, None, "dark_oak_door")
BLANCHE = Pal("white_terracotta", "gray_terracotta", "smooth_stone", ARDOISE, None, "dark_oak_door")


@batiment("maison_village_lucarnes", "maison", (18, 20, 17), niveau=1, zones=("clairval", "valmont", "tcherno"), cave=3, note="crépi, deux lucarnes, 3 chambres, grenier")
def maison_village_lucarnes(v, alea, o):
    p = choix(alea, o, "palette", [SABLE, GRIS, TAUPE, CREME])
    carrelage = choix(alea, o, "carrelage", ["d:carrelage_damier", "d:carrelage_blanc", "white_wool"])
    pp = papiers(alea, 4, 2)
    m = meubles(S=("canape_use", "east"), A=("fauteuil_use", "south"), b=("bibliotheque", "south"), T=("meuble_tele", "north"), a=("armoire_chambre", "west"), L=("lit_double", "south"), l=("lit_simple", "south"),
                i=("bureau_chambre", "west"), s=("chaise_bureau", "east"), j=("l:t1_bibliotheque", "west"))
    rdc = Etage(v, 2, 2, 0, [
        "##ww###E##ww##",
        "#keqk|^.|bb..#",
        "#f...|^.|....w",
        "w....|^.|p...w",
        "w....|^.|.S..#",
        "#.cc.D..D.S..#",
        "#.tt.|..|....#",
        "w.cc.|..|....w",
        "w....|C.|A..jw",
        "#yy.u|..|.TT.#",
        "##www##E#www##"], p, m=m, pieces=[("cuisine", 1, 1, 4, 9, carrelage), ("entrée", 6, 1, 7, 9, "smooth_stone"), ("séjour", 9, 1, 12, 9, "d:parquet_clair", ("d:lambris_blanc", pp[3]))])
    et = Etage(v, 2, 2, 4, [
        "##ww###w##ww##",
        "#LL.a|v.|HLL.#",
        "#LL.a|v.|.LL.#",
        "wn...|v.|n..iw",
        "w....|v.D..siw",
        "#d...D..||||##",
        "#|||||..|H..l#",
        "#U.zI|..D...lw",
        "h....D..|...Nw",
        "#XX.Z|..|g...#",
        "###ww##w##ww##"], p, m=m, base=-1, pieces=[("chambre", 1, 1, 4, 5, "d:parquet_clair", pp[0]), ("palier", 6, 1, 7, 9, "oak_planks"), ("chambre", 9, 1, 12, 4, "d:parquet_clair", pp[1]),
                                                  ("chambre d'enfant", 9, 6, 12, 9, "d:parquet_clair", pp[2]), ("salle de bain", 1, 7, 4, 9, carrelage, "d:carrelage_blanc")])
    v.boite(1, 8, 1, 16, 8, 13, "oak_planks")
    v.boite(1, 8, 1, 16, 8, 1, p.enc); v.boite(1, 8, 13, 16, 8, 13, p.enc); v.boite(1, 8, 1, 1, 8, 13, p.mur); v.boite(16, 8, 1, 16, 8, 13, p.mur)
    top = toit2(v, 1, 1, 16, 13, 9, p.toit, "x", pignon=p.mur, bas=9)
    for x in (4, 13):
        lucarne(v, x, 11, 10, "south", p, 3, 3, 4)
    for x in (1, 16):                                                    # petite fenêtre dans chaque pignon
        v.boite(x, 11, 7, x, 12, 7, p.vitre)
    # grenier
    v.vide(9, 8, 7, 9, 8, 7)
    for y in range(5, 9):
        v.pose(9, y, 7, "ladder[facing=west]")
    for x, z, n in ((5, 6, "t2_malle"), (12, 7, "t2_valises_anciennes"), (13, 5, "t1_cartons_demenagement")):
        v.conteneur(x, 9, z, n, "south")
    # cheminée sur le pignon est, foyer dans le séjour
    v.boite(17, 0, 6, 17, 4, 8, "stone_bricks"); v.boite(17, 5, 7, 17, top + 1, 7, "stone_bricks")
    v.pose(17, 5, 6, st("stone_brick_stairs", "south")); v.pose(17, 5, 8, st("stone_brick_stairs", "north")); v.pose(17, top + 2, 7, sl("stone_brick_slab"))
    foyer(v, 14, 7, 1, "west", "stone_bricks")
    # perron et auvent
    v.boite(8, 0, 14, 10, 0, 15, "stone_bricks")
    for x in (8, 10):
        v.boite(x, 1, 15, x, 3, 15, p.bois + "_fence")
    for x in range(7, 12):
        v.pose(x, 4, 14, sl(p.toit.d, "top")); v.pose(x, 4, 15, sl(p.toit.d)); 
    v.meuble(12, 1, 14, "jardiniere", "south"); v.meuble(13, 1, 14, "jardiniere", "south"); v.meuble(4, 1, 14, "banc_parc", "south")
    rdc.volees("oak_planks"); rdc.meubler(); et.meubler()
    chaises(v, 3, 1, 3, 14, 11)
    lampes(v, [(4, 3, 8), (12, 3, 6), (9, 3, 9), (4, 7, 5), (12, 7, 5), (9, 7, 10)])
    fondations(v)
    vieillir(v)


@batiment("maison_brique_equerre", "maison", (18, 18, 18), niveau=1, zones=("clairval", "tcherno"), cave=3, note="deux ailes en équerre, grande baie, 2 grandes chambres")
def maison_brique_equerre(v, alea, o):
    p = choix(alea, o, "palette", [BLANCHE, SABLE, CLAIRE, BRIQUE])
    c = choix(alea, o, "carrelage", ["d:carrelage_damier", "d:carrelage_blanc", "white_wool"])
    pp = papiers(alea, 3)
    m = meubles(T=("meuble_tele", "east"), S=("canape_use", "west"), m=("table_basse", "west"), A=("fauteuil_use", "north"), b=("bibliotheque", "south"), j=("l:t1_bibliotheque", "west"),
                X=("baignoire", "west"), a=("armoire_chambre", "south"), i=("bureau_chambre", "south"), s=("chaise_bureau", "north"), d=("l:t2_commode", "west"), n=("table_chevet", "east"))
    rdc = Etage(v, 2, 2, 0, [
        "##ww####E##w##",
        "#keqk..|.^|M.#",
        "#f.....|.^|R$#",
        "w..c...|.^|..w",
        "w..tt..|.^|D|#",
        "w..cc..O..D.Zh",
        "#yy....|C.|.z#",
        "#|oooo|#E#####",
        "#b...pb#      ",
        "#T.mS..w      ",
        "#T.mS..w      ",
        "#A....j#      ",
        "##WWWW##      "], p, m=m, pieces=[("cuisine", 1, 1, 6, 6, c), ("entrée", 8, 1, 9, 6, "smooth_stone"), ("buanderie", 11, 1, 12, 3, c, "d:carrelage_blanc"), ("toilettes", 11, 5, 12, 6, c, "d:carrelage_blanc"),
                                          ("séjour", 1, 8, 6, 11, "d:parquet_sombre", ("d:lambris_blanc", pp[0]))])
    m2 = dict(m, i=("bureau_chambre", "west"), s=("chaise_bureau", "east"), j=("l:t1_bibliotheque", "west"), L=("lit_double", "east"), H=("l:t2_armoire", "west"), l=("lit_double", "south"), d=("l:t2_commode", "south"))
    et = Etage(v, 2, 2, 4, [
        "##ww####w##h##",
        "#ll.daa|.v|.X#",
        "#ll....|.v|.X#",
        "wN.....D.v|.zh",
        "w......|.v|..#",
        "#|||||||..D.Z#",
        "w......D..|.I#",
        "#.....H#w#####",
        "#n.....#      ",
        "#LL...iw      ",
        "#LL..siw      ",
        "#n....j#      ",
        "##wwww##      "], p, m=m2, base=-1, pieces=[("chambre", 1, 1, 6, 4, "d:parquet_clair", pp[1]), ("chambre", 1, 6, 6, 11, "d:parquet_clair", pp[2]), ("palier", 8, 1, 9, 6, "oak_planks"), ("salle de bain", 11, 1, 12, 6, c, "d:carrelage_blanc")])
    for a, b, d, e in ((1, 1, 16, 10), (1, 10, 10, 15)):                # plafond et corniche
        v.boite(a, 8, b, d, 8, e, "spruce_planks")
    v.boite(1, 8, 1, 16, 8, 1, p.enc); v.boite(11, 8, 10, 16, 8, 10, p.enc); v.boite(1, 8, 1, 1, 8, 15, p.enc); v.boite(16, 8, 1, 16, 8, 10, p.enc); v.boite(1, 8, 15, 10, 8, 15, p.enc); v.boite(10, 8, 10, 10, 8, 15, p.enc)
    toit2(v, 1, 1, 16, 10, 9, p.toit, "x", pignon=p.mur, bas=False)
    toit2(v, 1, 1, 10, 15, 9, p.toit, "z", pignon=p.mur, bas=False)
    v.boite(5, 10, 15, 6, 11, 15, p.vitre); v.boite(5, 12, 15, 6, 12, 15, p.enc)
    # avancée de la baie
    for x in range(3, 9):
        v.pose(x, 1, 16, p.soub); v.pose(x, 0, 16, p.soub)
        v.pose(x, 2, 16, p.vitre); v.pose(x, 3, 16, p.vitre); v.pose(x, 4, 16, sl(p.toit.d))
    v.vide(4, 1, 15, 7, 3, 15); v.vide(4, 1, 14, 7, 3, 14); v.boite(4, 0, 14, 7, 0, 15, "oak_planks"); v.pose(4, 1, 15, "d:plante_pot[facing=north]"); 
    # porche dans l'angle
    v.boite(11, 0, 11, 14, 0, 13, "stone_bricks")
    for x, z in ((14, 13),):
        v.boite(x, 1, z, x, 3, z, p.bois + "_fence")
    for x in range(11, 16):
        for z in range(11, 15):
            v.pose(x, 4 if z < 13 else 4, z, sl(p.toit.d, "top" if z < 13 else "bottom"))
    v.meuble(13, 1, 11, "banc_parc", "south"); v.conteneur(11, 1, 13, "t2_boite_aux_lettres", "south") if alea.random() < .6 else None
    cheminee(v, 1, 5, 9, 16, "stone_bricks") if False else None
    cheminee(v, 13, 6, 5, 16, "gray_terracotta" if p.mur != "gray_terracotta" else "stone_bricks")
    rdc.volees("oak_planks"); rdc.meubler(); et.meubler()
    chaises(v, 3, 1, 3, 9, 9)
    lampes(v, [(5, 3, 5), (6, 3, 11), (11, 3, 8), (5, 7, 4), (6, 7, 11), (13, 7, 5)])
    fondations(v)
    vieillir(v)


@batiment("maison_plain_pied", "maison", (23, 8, 17), niveau=1, zones=("clairval", "tcherno"), cave=3, note="plain-pied des années 60, abri voiture, 2 chambres")
def maison_plain_pied(v, alea, o):
    p = choix(alea, o, "palette", [Pal("orange_concrete", "stone_bricks", "spruce_planks", TUILE_GRISE, None, "dark_oak_door", chainage=False), Pal("white_concrete", "d:pierre_seche", "dark_oak_planks", TOLE, None, "cherry_door", chainage=False),
                                   Pal("d:brique_claire", "stone_bricks", "spruce_planks", TOLE, None, "dark_oak_door", chainage=False)])
    c = choix(alea, o, "carrelage", ["white_wool", "d:carrelage_damier"])
    pp = papiers(alea, 2)
    m = meubles(T=("meuble_tele", "east"), S=("canape_use", "west"), m=("table_basse", "west"), A=("fauteuil_use", "north"), b=("bibliotheque", "north"), j=("l:t1_bibliotheque", "north"), X=("baignoire", "south"),
                L=("lit_double", "west"), l=("lit_double", "north"), i=("bureau_chambre", "west"), s=("chaise_bureau", "east"), H=("l:t2_armoire", "south"), h=None, G=None)
    rdc = Etage(v, 2, 2, 0, [
        "##ww##h###ww##",
        "#keqk|XX|H.LL#",
        "#f...|Iz|..LL#",
        "E..cc|.Z|...N#",
        "w..tt|..|d...w",
        "#||O||D||||D##",
        "w............w",
        "w.......||D||#",
        "#T.mS...|..iiw",
        "#T.mS...|a...w",
        "w.......|a.ll#",
        "wp.bbjC.|n.ll#",
        "#WWWWW#E#www##"], p, m=dict(m, a=("armoire_chambre", "east"), i=("bureau_chambre", "south"), n=("table_chevet", "north")), base=0, pieces=[
        ("cuisine", 1, 1, 4, 4, c, "d:carrelage_blanc"), ("salle de bain", 6, 1, 7, 4, "d:carrelage_vert", "d:carrelage_blanc"), ("chambre", 9, 1, 12, 4, "d:moquette_grise", pp[0]), ("séjour", 1, 6, 12, 7, "d:parquet_clair"),
        ("séjour", 1, 8, 7, 11, "d:parquet_clair"), ("chambre", 9, 8, 12, 11, "d:moquette_grise", pp[1])])
    v.boite(1, 4, 1, 16, 4, 15, "white_concrete")
    toit4_doux(v, 1, 1, 16, 15, 4, p.toit, 1, bas=False, pas=2)
    # abri voiture à l'est : poteaux, toit plat, vieille voiture
    v.boite(17, 0, 3, 22, 0, 13, "gravel")
    for x in range(18, 23):
        for z in range(3, 14):
            v.pose(x, 4, z, sl(p.toit.d))
    for x, z in ((21, 3), (21, 8), (21, 13)):
        v.boite(x, 1, z, x, 3, z, p.bois + "_fence")
    v.conteneur(19, 1, 8, choix(alea, o, "voiture", ["vehicules_voiture_civile_5_bleue", "vehicules_voiture_civile_1_jaune", "vehicules_voiture_civile_1_rouge"]), "south")
    v.entree(20, 13, "south", 1, False)
    v.conteneur(18, 1, 3, "t1_etagere_garage", "south"); v.conteneur(19, 1, 3, "t2_caisse_outils", "south"); v.conteneur(18, 1, 13, "t1_bac_roulant", "south")
    # bardage de bois autour de l'entrée
    for x in list(range(8, 11)):
        for y in range(1, 4):
            if v.lire(x, y, 15) > 1 and B.DEFS[B.base(v.lire(x, y, 15))]["plein"]:
                v.pose(x, y, 15, p.enc if "planks" in p.enc else "spruce_planks")
    # cheminée en pierre, à cheval sur le toit
    v.boite(1, 0, 10, 1, 6, 11, p.soub); v.boite(1, 7, 10, 1, 7, 11, sl("stone_brick_slab"))
    # terrasse et dalles
    v.boite(8, 0, 16, 10, 0, 16, "smooth_stone")
    v.meuble(3, 1, 16, "jardiniere", "south"); v.meuble(4, 1, 16, "jardiniere", "south"); v.meuble(6, 1, 16, "banc_parc", "south")
    v.boite(0, 0, 4, 0, 0, 7, "smooth_stone")
    rdc.meubler()
    chaises(v, 3, 1, 3, 9, 7)
    lampes(v, [(4, 3, 5), (6, 3, 11), (12, 3, 5), (12, 3, 12), (11, 3, 8)])
    fondations(v)
    vieillir(v)


@batiment("maison_colombages", "maison", (15, 21, 18), niveau=1, zones=("valmont", "tcherno"), cave=7, note="pans de bois en encorbellement, pignon sur rue, cave, 2 chambres, grenier")
def maison_colombages(v, alea, o):
    bois, torchis = choix(alea, o, "pans", [("stripped_dark_oak_log", "orange_concrete"), ("spruce_log", "white_concrete"), ("stripped_dark_oak_log", "white_concrete")])
    toit = choix(alea, o, "toit", [TUILE_BRUNE, ARGENT, CHAUME])
    pp = papiers(alea, 3)
    p = Pal("clay", "clay", "smooth_stone", toit, None, "d:porte_cloutee_sombre", chainage=False)
    h = Pal(torchis, torchis, None, toit, None, chainage=False)
    # cave voûtée
    v.piece(2, -5, 3, 12, -1, 13, mur="stone_bricks", sol="cobblestone", plafond="stone_bricks")
    for z in (5, 8, 11):
        for x in (3, 11):
            v.pose(x, -2, z, st("stone_brick_stairs", "west" if x == 3 else "east", "top"))
    rdc = Etage(v, 2, 3, 0, [
        "##ww###E###",
        "#kekq|^.|M#",
        "#f...|^.|R#",
        "w..c.|^.D.h",
        "w.tt.|^.|$#",
        "#..c.O..||#",
        "#||||#..|C#",
        "#b......|.#",
        "wb.......j#",
        "w.S....A..w",
        "#.S.......w",
        "#yy.TT..p.#",
        "#WWWW##E###"], p, m=meubles(S=("canape_use", "east"), T=("meuble_tele", "north"), b=("bibliotheque", "east"), y=("l:t2_buffet", "north"), A=("fauteuil_use", "west"), R=None, C=None, u=None, _j=("bibliotheque", "west")),
        pieces=[("cuisine", 1, 1, 4, 5, "polished_deepslate"), ("couloir", 6, 1, 7, 6, "stone_bricks"), ("buanderie", 9, 1, 9, 4, "polished_deepslate", "d:carrelage_blanc"), ("séjour", 1, 7, 9, 11, "d:parquet_sombre")])
    et = Etage(v, 2, 3, 4, [
        "##ww###w###",
        "#LL..|v.|U#",
        "#LL..|v.|.#",
        "wN...|v.|.h",
        "w...d|v.D.#",
        "#H...D..|z#",
        "#|||||..|Z#",
        "#H...|..|I#",
        "w....D..||#",
        "w.g..|....w",
        "#ll..|....w",
        "#n...|bjA.#",
        "##ww###ww##"], h, m=meubles(l=("lit_simple", "east"), b=("bibliotheque", "north"), j=("l:t1_bibliotheque", "north"), d=("l:t2_commode", "west"), A=("fauteuil_use", "west"), L=("lit_double", "south"), H=("l:t2_armoire", "east"),
                                    I=("l:t2_trousse_secours", "north"), U=("douche", "south")), base=-1,
        pieces=[("chambre", 1, 1, 4, 5, "oak_planks", pp[0]), ("salon", 6, 9, 9, 11, "oak_planks", pp[2]), ("palier", 6, 1, 7, 11, "oak_planks"), ("salle de bain", 9, 1, 9, 7, "polished_deepslate", "d:carrelage_blanc"),
                ("chambre", 1, 7, 4, 11, "oak_planks", pp[1])])
    # l'étage avance d'un bloc sur la rue, porté par des consoles
    for x in range(1, 14):
        for y in range(4, 8):
            i = v.lire(x, y, 16)
            v.pose(x, y, 17, NOMS[i] if i > 1 else "air")
            if y > 4 and i > 1:
                v.pose(x, y, 16, "white_concrete")
            elif y in (6, 7) and v.nom_de(x, y, 15).startswith("minecraft:glass_pane"):    # vitre au nu de la façade, banquette dedans
                v.pose(x, y, 15, "air"); v.pose(x, y, 17, p.vitre)
        if x in (1, 5, 9, 13):
            v.pose(x, 3, 17, st("dark_oak_stairs", "north", "top"))
    colombages(v, 1, 2, 13, 17, 4, 8, bois, torchis)
    v.boite(1, 8, 2, 13, 8, 17, "spruce_planks")
    for x in (1, 13):
        v.boite(x, 8, 2, x, 8, 17, bois + "[axis=z]")
    for z in (2, 17):
        v.boite(1, 8, z, 13, 8, z, bois + "[axis=x]")
    top = toit2(v, 1, 2, 13, 17, 9, toit, "z", deb=1, debp=0, pignon=torchis, bas=9)
    for z in (2, 17):                                                    # pans de bois des pignons
        for x in range(1, 14):
            for y in range(9, top + 1):
                if torchis.split(":")[-1] in v.nom_de(x, y, z) and ((x - 1) % 3 == 0 or y == 12):
                    v.pose(x, y, z, bois + "[axis=%s]" % ("x" if y == 12 else "y"))
        v.boite(6, 10, z, 8, 11, z, p.vitre)
    # grenier
    v.vide(9, 8, 9, 9, 8, 9)
    for y in range(5, 9):
        v.pose(9, y, 9, "ladder[facing=west]")
    v.conteneur(5, 9, 6, "t2_malle", "east"); v.conteneur(10, 9, 6, "t2_valises_anciennes", "west"); v.meuble(10, 9, 13, "cartons_eventres", "west"); v.meuble(4, 9, 11, "cartons_archives", "east")
    rdc.volees(); rdc.meubler(); et.meubler()
    v.volee(8, -4, 8, "north", 4, "cobblestone_stairs", 1, sous="cobblestone")          # descente sous la volée
    for x, z, n, f in ((3, 4, "t2_casier_vin", "south"), (4, 4, "t2_casier_vin", "south"), (11, 4, "t2_etagere_conserves", "south"), (11, 12, "t2_tonneau", "west")):
        v.conteneur(x, -4, z, n, f)
    v.meuble(3, -4, 12, "cartons_archives", "east"); v.pose(6, -2, 8, "d:lampe_suspendue[taille=petit]"); v.pose(6, -4, 12, "d:tas_charbon")
    chaises(v, 3, 1, 3, 9, 10)
    cheminee(v, 13, 13, 1, top + 1, "clay")
    lampes(v, [(5, 3, 6), (8, 3, 12), (5, 7, 6), (5, 7, 12), (10, 7, 13)])
    fondations(v)
    vieillir(v)
