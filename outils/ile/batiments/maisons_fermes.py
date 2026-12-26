"""Fermes : bâtiments (longère, maison, grange, étable, hangar, poulailler, silo, pigeonnier) ; les fermes complètes sont dans maisons_fermes_completes.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _maisons import *  # noqa: E402,F401,F403

ZF = ("valmont", "clairval", "marbois", "tcherno")


def poutres(v, x0, z0, x1, z1, y, pas, m="spruce_log", bas=1):
    """Charpente : poteaux le long des longs côtés et entraits en travers (sens x), avec aisseliers."""
    for z in range(z0, z1 + 1, pas):
        for x in (x0, x1):
            v.boite(x, bas, z, x, y, z, m + "[axis=y]")
        v.boite(x0, y, z, x1, y, z, m + "[axis=x]")
        v.pose(x0 + 1, y - 1, z, st("spruce_stairs", "west", "top"))
        v.pose(x1 - 1, y - 1, z, st("spruce_stairs", "east", "top"))


@maison("ferme_longere_seule", "ferme", (29, 13, 14), niveau=1, zones=ZF, cave=3, note="longère basse : cuisine, séjour, chambre et salle d'eau en bas, chambre et grenier sous le toit")
def ferme_longere_seule(v, alea, o):
    mur, toit = choix(alea, o, "palette", [("white_concrete", CHAUME), ("d:pierre_seche", ARDOISE), ("d:enduit_terre", CHAUME), ("d:pierre_seche", CHAUME)])
    p = Pal(mur, "d:pierre_seche", "spruce_planks" if mur == "d:pierre_seche" else "stone_bricks", toit, "spruce_trapdoor", "d:porte_cloutee_sombre", chainage=False)
    pp = papiers(alea, 3)
    rdc = Etage(v, 2, 2, 0, [
        "##h####ww##ww###www###E##",
        "#XXz|LL.a|keqkf|b..TT|.^#",
        "#..Z|LL.a|.....|b....|.^#",
        "h...|n...|..tt.|..mm.|.^#",
        "h...D....D..cc.O..SS.D.^#",
        "#M.I|...H|.....|A....|..#",
        "#R..|d...|yy.x.|jj..p|C.#",
        "##h####ww##ww###www###E##"], p, porte_int="dark_oak_door", m=meubles(X=("baignoire", "south"), M=("l:t1_lave_linge", "east"), R=None, I=("l:t2_trousse_secours", "west"), L=("lit_double", "south"), a=("armoire_chambre", "west"), H=("l:t2_armoire", "west"), d=("l:t2_commode", "north"),
                                                   y=("l:t2_buffet", "north"), x=("l:t2_etagere_conserves", "north"), T=("meuble_tele", "south"), m=("table_basse", "north"), S=("canape_use", "north"), A=("fauteuil_use", "east"), b=("bibliotheque", "east"),
                                                   j=("l:t1_bibliotheque", "north"), n=("table_chevet", "east")),
        pieces=[("salle d'eau", 1, 1, 3, 6, "d:carrelage_damier", "d:carrelage_blanc"), ("chambre", 5, 1, 8, 6, "oak_planks", pp[0]), ("cuisine", 10, 1, 14, 6, "stone_bricks"), ("séjour", 16, 1, 20, 6, "d:parquet_sombre"), ("entrée", 22, 1, 23, 6, "stone_bricks")])
    et = Etage(v, 2, 2, 4, [
        "#########################",
        "#.......|.......|.......#",
        "#8.1....|l....ii|......v#",
        "#.......|l....s.|......v#",
        "#.......D.......D......v#",
        "#..3...2|N....H.|b..A...#",
        "#.......|.......|.......#",
        "#########################"], p, base=-1, porte_int="dark_oak_door", m=meubles(_8="cartons_archives", _1=("l:t2_malle", "south"), _3="cartons_eventres", _2=("l:t2_valises_anciennes", "north"), l=("lit_simple", "south"), i=("bureau_chambre", "south"), s=("chaise_bureau", "north"),
                                                           N=("l:t1_table_chevet", "east"), H=("l:t2_armoire", "north"), b=("bibliotheque", "south"), A=("fauteuil_use", "north")),
        pieces=[("grenier", 1, 1, 7, 6, "spruce_planks"), ("chambre", 9, 1, 15, 6, "oak_planks", pp[1]), ("palier", 17, 1, 23, 6, "oak_planks")])
    toit2(v, 1, 1, 27, 10, 5, toit, "x", pignon=mur, bas=5)
    for x in (14, 22):
        lucarne(v, x, 9, 5, "south", p, 3, 3, 3, mur=mur)
    for x in (1, 27):
        v.boite(x, 6, 5, x, 7, 6, p.vitre)
    cheminee(v, 17, 2, 5, 11, "d:pierre_seche", "cobblestone_slab", 1, 2)
    v.meuble(10, 1, 11, "banc_parc", "south"); v.conteneur(6, 1, 11, "t2_tonneau", "south"); v.meuble(20, 1, 11, "jardiniere", "south"); v.pose(26, 1, 11, "d:tas_charbon")
    v.boite(24, 0, 11, 25, 0, 12, "stone_bricks")
    rdc.volees("oak_planks"); rdc.meubler(); et.meubler()
    chaises(v, 11, 1, 3, 17, 8)
    lampes(v, [(8, 3, 5), (14, 3, 7), (20, 3, 7), (4, 3, 5), (14, 7, 6), (22, 7, 6)])
    fondations(v)
    vieillir(v)


@maison("ferme_maison_seule", "ferme", (15, 17, 17), niveau=1, zones=ZF, cave=3, note="maison de ferme carrée : grande cuisine, cellier, 2 chambres")
def ferme_maison_seule(v, alea, o):
    mur, toit = choix(alea, o, "palette", [("d:pierre_seche", TUILE_BRUNE), ("white_concrete", TUILE_GRISE), ("d:brique_claire", TUILE_BRUNE)])
    p = Pal(mur, "stone_bricks", "smooth_stone", toit, "dark_oak_trapdoor", "d:porte_cloutee_sombre", chainage=mur != "d:pierre_seche")
    pp = papiers(alea, 3, 1)
    rdc = Etage(v, 2, 2, 0, [
        "##ww##E####",
        "#keqk..|x7#",
        "#f.....|..#",
        "w......D..#",
        "w..tt..|8.#",
        "#..cc..||##",
        "#.......^b#",
        "#yy.....^.w",
        "w.......^.w",
        "w.SS....^p#",
        "#.....A...#",
        "##www##E###"], p, porte_int="dark_oak_door", m=meubles(S=("canape_use", "north"), A=("fauteuil_use", "north"), b=("bibliotheque", "south"), y=("l:t2_buffet", "south"), x=("l:t2_etagere_conserves", "south"), _7=("l:t2_casier_vin", "south"), _8="cartons_eventres"),
        pieces=[("grande cuisine", 1, 1, 6, 10, "stone_bricks"), ("cellier", 8, 1, 9, 4, "cobblestone"), ("grande cuisine", 7, 6, 9, 10, "stone_bricks")])
    et = Etage(v, 2, 2, 4, [
        "##ww##w####",
        "#LL.H|..Xz#",
        "#LL..|..XZ#",
        "wn...|.I..h",
        "w....|D||##",
        "#d...D....#",
        "#||||||...#",
        "#l...g|.vrw",
        "wl....D.vrw",
        "w.....|.vr#",
        "#N.ii.|.v.#",
        "##www##w###"], p, base=-1, porte_int="dark_oak_door", m=meubles(L=("lit_double", "south"), H=("l:t2_armoire", "west"), X=("baignoire", "west"), I=("l:t2_trousse_secours", "south"), d=("l:t2_commode", "east"), l=("lit_simple", "south"), g=("l:t1_coffre_jouets", "south"), i=("bureau_chambre", "north"),
                                             N=("l:t1_table_chevet", "north"), n=("table_chevet", "east")),
        pieces=[("chambre", 1, 1, 4, 5, "oak_planks", pp[0]), ("salle de bain", 6, 1, 9, 3, "d:carrelage_damier", "d:carrelage_blanc"), ("chambre d'enfant", 1, 7, 5, 10, "oak_planks", pp[1]), ("palier", 6, 5, 9, 10, "oak_planks")])
    v.boite(1, 8, 1, 13, 8, 14, "spruce_planks"); v.murs(1, 8, 1, 13, 8, 14, mur if mur == "d:pierre_seche" else "smooth_stone")
    top = toit4(v, 1, 1, 13, 14, 9, toit, 1, bas=False)
    cheminee(v, 1, 9, 5, top + 1, "stone_bricks", "stone_brick_slab", 1, 2)
    for x in range(7, 12):
        v.pose(x, 4, 15, sl(toit.d))
    v.boite(8, 0, 15, 10, 0, 16, "stone_bricks"); v.conteneur(12, 1, 15, "t2_bidons_lait", "south"); v.meuble(5, 1, 15, "banc_parc", "south")
    rdc.volees("oak_planks"); rdc.meubler(); et.meubler()
    chaises(v, 3, 1, 3, 9, 8)
    lampes(v, [(6, 3, 5), (5, 3, 10), (10, 3, 5), (4, 7, 5), (5, 7, 11), (9, 7, 7)])
    fondations(v)
    vieillir(v)


@maison("ferme_grange", "ferme", (14, 17, 20), niveau=1, zones=ZF + ("mirage",), cave=3, note="grande grange en planches : foin, fenil avec escalier, porte charretière au sud, petite porte derrière")
def ferme_grange(v, alea, o):
    mur, toit = choix(alea, o, "palette", [("d:bardage_gris", TOLE), ("d:bardage_rouge", TUILE_GRISE), ("spruce_planks", TUILE_BRUNE), ("d:bardage_gris", TUILE_BRUNE)])
    X0, X1, Z0, Z1 = 1, 12, 1, 17
    v.vide(X0, 1, Z0, X1, 7, Z1); v.boite(X0, 0, Z0, X1, 0, Z1, "coarse_dirt")
    v.murs(X0, 0, Z0, X1, 1, Z1, "d:pierre_seche"); v.murs(X0, 2, Z0, X1, 6, Z1, mur)
    poutres(v, X0, Z0, X1, Z1, 6, 4)
    toit2(v, X0, Z0, X1, Z1, 7, toit, "z", pignon=mur, bas=7)
    # porte charretière et ses vantaux ouverts, porte de derrière, ouverture du fenil avec sa potence
    v.vide(5, 1, Z1, 8, 4, Z1); v.boite(4, 1, Z1, 4, 5, Z1, "spruce_log[axis=y]"); v.boite(9, 1, Z1, 9, 5, Z1, "spruce_log[axis=y]"); v.boite(4, 5, Z1, 9, 5, Z1, "spruce_log[axis=x]")
    v.boite(5, 0, Z1, 8, 0, Z1 + 2, "coarse_dirt")
    for x in (2, 3, 10, 11):
        for y in (1, 2, 3, 4):
            v.pose(x, y, Z1 + 1, "spruce_trapdoor[facing=south,half=bottom,open=true]")
    v.vide(6, 8, Z1, 7, 9, Z1); v.pose(6, 11, Z1 + 1, "spruce_log[axis=z]"); v.pose(6, 10, Z1 + 1, "chain[axis=y]")
    v.porte(3, 1, Z0, "d:porte_grange", "north")
    for z in (3, 11, 15):
        for x in (X0, X1):
            v.pose(x, 4, z, "glass_pane")
    # fenil au fond, escalier droit le long du mur ouest
    v.boite(2, 6, 2, 11, 6, 8, "spruce_planks")
    v.volee(2, 1, 14, "north", 6, "spruce_stairs", 1, sous=None, degager=3)
    for x in (3, 4, 5, 6, 7, 8, 9, 11):
        v.pose(x, 7, 8, "spruce_fence")
    v.boite(10, 6, 9, 10, 6, 13, "spruce_planks")                        # passerelle le long du mur, jusqu'à l'entrait
    # foin en tas, au fond et à droite
    for (a, b, c, d, h) in ((9, 9, 11, 12, 3), (10, 13, 11, 15, 2), (8, 2, 11, 4, 2)):
        for x in range(a, c + 1):
            for z in range(b, d + 1):
                k = min(h, x - a + 1)                                    # en gradins : on peut grimper
                for y in range(1, k + 1):
                    v.pose(x, y, z, "hay_block[axis=%s]" % ("x" if (y + z) % 2 else "z"))
    for x in range(6, 12):
        for z in range(2, 5):
            if x + z > 8:
                v.pose(x, 7, z, "hay_block[axis=x]")
                if x > 8 and z < 4:
                    v.pose(x, 8, z, "hay_block[axis=z]")
    for x, y, z, n, f in ((3, 1, 3, "t2_sacs_grain", "south"), (5, 1, 2, "t2_caisse_ferme", "south"), (10, 1, 6, "t2_outils_jardin", "west"), (8, 1, 12, "t2_bottes_paille", "west"), (4, 1, 16, "t2_brouette", "north"), (3, 7, 3, "t2_malle", "south"),
                          (4, 7, 6, "t3_caisse_pieges", "south"), (9, 7, 6, "t2_bottes_paille", "south")):
        v.conteneur(x, y, z, n, f)
    v.pose(5, 7, 3, "c:matelas[facing=south]")                           # quelqu'un a dormi là-haut
    v.pose(6, 5, 9, "d:lanterne_fer[pose=plafond]"); v.pose(6, 5, 13, "d:lanterne_fer[pose=plafond]")
    v.entree(6, Z1 + 1, "south", 1); v.entree(3, 0, "north", 1, False)
    fondations(v)
    vieillir(v, papiers=0, toiles=5)


@maison("ferme_etable", "ferme", (22, 11, 12), niveau=1, zones=ZF, cave=3, note="étable à vaches : deux rangs de stalles, allée centrale, laiterie au bout")
def ferme_etable(v, alea, o):
    mur, toit = choix(alea, o, "palette", [("d:brique_claire", TOLE), ("white_terracotta", TUILE_GRISE), ("d:pierre_seche", TUILE_BRUNE)])
    X0, X1, Z0, Z1 = 1, 20, 1, 9
    v.piece(X0, 0, Z0, X1, 5, Z1, mur=mur, sol="smooth_stone")
    v.murs(X0, 0, Z0, X1, 1, Z1, "stone_bricks")
    toit_doux(v, X0, Z0, X1, Z1, 5, toit, "x", pignon=mur, bas=5)
    for x in range(4, 16, 4):                                            # entraits
        v.boite(x, 4, Z0 + 1, x, 4, Z1 - 1, "spruce_log[axis=z]")
    # laiterie à l'est
    v.boite(16, 1, 2, 16, 5, 8, "white_concrete"); v.porte(16, 1, 5, "d:porte_sanitaires", "east")
    v.boite(17, 0, 2, 19, 0, 8, "white_wool")
    # stalles : barrière tous les trois blocs, mangeoires contre le mur
    for x in range(2, 16):
        for z in (2, 3, 7, 8):
            if alea.random() < .45:
                v.pose(x, 0, z, "coarse_dirt")
        for z in (2, 8):
            if x % 3 == 0:
                v.boite(x, 1, z, x, 2, z, "spruce_fence"); v.pose(x, 1, 3 if z == 2 else 7, "spruce_fence")
            else:
                v.pose(x, 1, z, "composter[level=%d]" % int(alea.integers(1, 5)) if x % 3 == 1 else "hay_block[axis=x]")
    for x in (4, 7, 10, 13):
        for z in (Z0, Z1):
            v.boite(x, 3, z, x + 1, 3, z, "glass_pane")
    v.boite(18, 2, Z1, 18, 3, Z1, "glass_pane")
    v.vide(X0, 1, 4, X0, 3, 6); v.boite(X0, 0, 4, X0, 0, 6, "smooth_stone"); v.boite(X0, 4, 3, X0, 4, 7, "spruce_log[axis=z]"); v.boite(0, 0, 4, 0, 0, 6, "gravel")
    v.porte(18, 1, Z0, "d:porte_grange", "north")
    for x, z, n, f in ((17, 8, "t2_bidons_lait", "west"), (19, 7, "t2_caisse_lait", "west"), (19, 3, "t2_etagere_conserves", "west"), (13, 7, "t2_seau", "north"), (5, 3, "t2_bottes_paille", "south"), (13, 3, "t2_sacs_engrais", "south")):
        v.conteneur(x, 1, z, n, f)
    v.meuble(17, 1, 2, "cuisine_evier", "south"); v.meuble(19, 1, 5, "refrigerateur_ouvert", "west")
    v.pose(8, 3, 5, "d:lampe_suspendue"); v.pose(18, 3, 5, "d:lampe_suspendue")
    v.entree(0, 5, "west", 1); v.entree(18, 0, "north", 1, False)
    fondations(v)
    vieillir(v, papiers=.004, toiles=6)


@maison("ferme_hangar", "ferme", (17, 9, 12), niveau=1, zones=ZF, cave=3, note="hangar ouvert au sud : tracteur, bois, établi")
def ferme_hangar(v, alea, o):
    toit = choix(alea, o, "toit", [BITUME, TOLE, TOLE]); mur = choix(alea, o, "mur", ["spruce_planks", "d:bardage_gris"])
    X0, X1, Z0, Z1 = 1, 15, 1, 10
    v.vide(X0, 1, Z0, X1, 6, Z1); v.boite(X0, 0, Z0, X1, 0, Z1, "gravel")
    v.boite(X0, 0, Z0, X1, 1, Z0, "d:pierre_seche"); v.boite(X0, 2, Z0, X1, 6, Z0, mur)
    for x in (X0, X1):
        v.boite(x, 0, Z0, x, 1, Z1 - 3, "d:pierre_seche"); v.boite(x, 2, Z0, x, 5, Z1 - 3, mur)
    for x in (X0, 6, 11, X1):
        v.boite(x, 1, Z1, x, 4, Z1, "spruce_log[axis=y]")
    v.boite(X0, 5, Z1, X1, 5, Z1, "spruce_log[axis=x]")
    for x in range(X0 - 1, X1 + 2):                                      # une seule pente, basse devant
        for z in range(Z0 - 1, Z1 + 2):
            k = (Z1 + 1 - z) // 3
            v.pose(x, 5 + ((k + 1) >> 1) if z < Z1 else 5, z, sl(toit.d, "bottom" if (k + 1) % 2 == 0 else "top")) if z not in (Z1,) else v.pose(x, 6, z, sl(toit.d))
    v.conteneur(3, 1, 6, choix(alea, o, "tracteur", ["vehicules_tracteur_1_gris", "vehicules_tracteur_2_jaune", "vehicules_tracteur_2_rouge"]), "south")
    for y in (1, 2, 3):                                                  # bois de chauffage, en escalier
        for x in range(11, 15):
            if x - 10 >= y:
                v.boite(x, y, 2, x, y, 3, "spruce_log[axis=z]")
    for x, z, n, f in ((7, 2, "t2_etabli", "south"), (9, 2, "t1_etagere_garage", "south"), (10, 2, "t2_caisse_outils", "south"), (14, 6, "t1_jerricans", "west"), (8, 8, "t1_pneus", "south"), (13, 8, "t2_sacs_engrais", "west")):
        v.conteneur(x, 1, z, n, f)
    v.entree(8, Z1 + 1, "south", 1); v.boite(7, 0, Z1 + 1, 10, 0, Z1 + 1, "gravel")
    fondations(v)


@maison("ferme_poulailler", "ferme", (12, 7, 10), niveau=1, zones=ZF + ("port",), cave=2, note="poulailler en planches et son enclos grillagé")
def ferme_poulailler(v, alea, o):
    mur, toit = choix(alea, o, "palette", [("spruce_planks", ARGENT), ("d:bardage_gris", TOLE)])
    v.boite(1, 0, 1, 10, 0, 8, "coarse_dirt")
    v.piece(1, 1, 1, 5, 4, 5, mur=mur, sol="spruce_planks")
    for x in (1, 5):
        for z in (1, 5):
            v.boite(x, 1, z, x, 3, z, "spruce_log[axis=y]")
    toit_doux(v, 1, 1, 5, 5, 4, toit, "x", pignon=mur, bas=False)
    v.porte(5, 2, 3, "d:porte_grange", "east"); v.pose(6, 1, 3, st("spruce_stairs", "west")); v.pose(3, 3, 5, "glass_pane"); v.pose(3, 3, 1, "glass_pane")
    for z in (2, 4):                                                     # pondoirs
        v.pose(2, 2, z, "hay_block[axis=x]")
    v.pose(2, 2, 3, "composter[level=3]"); v.pose(3, 2, 2, "hay_block[axis=z]")
    v.conteneur(3, 2, 4, "t2_panier", "north")
    cloture(v, [(6, 1), (10, 1), (10, 8), (1, 8), (1, 6)], "d:grillage", trous=((8, 8),))
    v.pose(8, 1, 8, "spruce_fence_gate[facing=south,open=true]")
    v.conteneur(9, 1, 2, "t2_sacs_grain", "south"); v.pose(3, 1, 7, "composter[level=1]")
    v.pose(8, 0, 9, "coarse_dirt"); v.entree(8, 9, "south", 1)
    fondations(v)


@maison("ferme_silo", "ferme", (9, 18, 9), niveau=1, zones=ZF, cave=3, note="silo à grain en tôle, échelle, porte au pied")
def ferme_silo(v, alea, o):
    for x in range(9):
        for z in range(9):
            r = ((x - 4) ** 2 + (z - 4) ** 2) ** .5
            if r >= 3.7:
                continue
            v.pose(x, 0, z, "smooth_stone"); bord = r > 2.6
            v.boite(x, 1, z, x, 12, z, "d:tole_grise" if bord else "air")
            if bord:
                v.pose(x, 1, z, "smooth_stone")
            h = 13 + int(max(0, 3.4 - r))                                # cône fermé
            v.boite(x, 13, z, x, h, z, "d:tole_grise"); v.pose(x, h + 1, z, sl("d:tole_grise_dalle"))
    v.vide(4, 1, 7, 4, 2, 7); v.porte(4, 1, 7, "d:porte_atelier", "south")
    v.conteneur(3, 1, 4, "t2_sacs_grain", "south"); v.conteneur(5, 1, 3, "t2_sacs_grain", "south")
    for y in range(1, 13):
        v.pose(8, y, 4, "ladder[facing=east]")
    v.boite(3, 0, 8, 5, 0, 8, "gravel"); v.entree(4, 8, "south", 1)
    fondations(v)


@maison("ferme_pigeonnier", "ferme", (9, 18, 10), niveau=1, zones=ZF, cave=3, note="pigeonnier carré en pierre : trois niveaux, bon poste de guet")
def ferme_pigeonnier(v, alea, o):
    toit = choix(alea, o, "toit", [ARDOISE, TUILE_GRISE, TUILE_BRUNE])
    X0, X1, Z0, Z1 = 1, 7, 1, 7
    v.piece(X0, 0, Z0, X1, 12, Z1, mur="d:pierre_seche", sol="stone_bricks")
    for x in (X0, X1):
        for z in (Z0, Z1):
            v.boite(x, 0, z, x, 12, z, "stone_bricks")
    v.murs(X0, 9, Z0, X1, 9, Z1, "stone_bricks")
    for y in (5, 9):
        v.boite(2, y, 2, 6, y, 6, "spruce_planks")
    v.volee(2, 1, 6, "north", 5, "spruce_stairs", 1, sous=None)
    v.volee(6, 6, 5, "north", 4, "spruce_stairs", 1, sous=None)
    v.porte(4, 1, Z1, "d:porte_cloutee_sombre", "south"); v.boite(3, 0, 8, 5, 0, 9, "stone_bricks"); v.pose(4, 3, Z1, "stone_bricks")
    for z in (3, 5):                                                     # boulins : petites ouvertures en haut
        v.pose(X0, 11, z, "air"); v.pose(X1, 11, z, "air"); v.pose(z, 11, Z1, "air"); v.pose(z, 11, Z0, "air")
    v.boite(4, 6, Z1, 4, 7, Z1, "glass_pane"); v.pose(X0, 7, 4, "glass_pane")
    toit4(v, X0, Z0, X1, Z1, 12, toit, 1, bas=10)
    for x, y, z, n, f in ((6, 1, 2, "t2_caisses_pommes", "south"), (5, 6, 6, "t2_coffre_bois", "north"), (4, 10, 2, "t3_ratelier_chasse", "south"), (2, 10, 6, "t2_sac_randonnee", "east")):
        v.conteneur(x, y, z, n, f)
    v.pose(4, 4, 4, "d:lanterne_fer[pose=plafond]")
    v.entree(4, 8, "south", 1)
    fondations(v)
    vieillir(v, vitres=1, papiers=0, toiles=4)
