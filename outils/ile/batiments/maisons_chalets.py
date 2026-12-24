"""Chalets et maisons de bûcheron (Marbois, Belcourt)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _maisons import *  # noqa: E402,F401,F403

ZC = ("marbois", "belcourt")


@maison("chalet_rondins", "chalet", (19, 17, 20), niveau=1, zones=ZC, cave=3, note="chalet de rondins : séjour haut de plafond, grand foyer, mezzanine, 2 chambres, terrasse")
def chalet_rondins(v, alea, o):
    bois, toit = choix(alea, o, "palette", [("spruce_log", ARGENT), ("stripped_spruce_log", ARDOISE), ("stripped_spruce_log", ARGENT)])
    p = Pal(bois, "d:pierre_seche", None, toit, None, "d:porte_chalet_isolee", bois="spruce", cloison="spruce_planks", plancher="oak_planks", chainage=False)
    rdc = Etage(v, 3, 3, 0, [
        "##ww##E#hh###",
        "#keqkf.|XX.Z#",
        "#......|...z#",
        "w..tt..D..I.#",
        "w..cc..|||||#",
        "#..........^#",
        "#..........^#",
        "#...S......^#",
        "#...S......^#",
        "#........A..#",
        "#p...jb.....#",
        "##WWWW#EE####"], p, double=False, porte_int="dark_oak_door", m=meubles(X=("baignoire", "south"), I=("l:t2_trousse_secours", "north"), S=("canape_use", "west"), A=("fauteuil_use", "west"), j=("l:t1_bibliotheque", "north"), b=("bibliotheque", "north")),
        pieces=[("cuisine", 1, 1, 6, 4, "stone_bricks"), ("salle de bain", 8, 1, 11, 3, "d:carrelage_damier"), ("séjour", 1, 5, 11, 10, "oak_planks")])
    et = Etage(v, 3, 3, 4, [
        "##ww#####ww##",
        "#LL..|..LL.d#",
        "#LL..|..LL..#",
        "#n...|..n...#",
        "#H...|...H..#",
        "#|||D|||D|..#",
        "#..........v#",
        "#rrrrrr...rv#",
        "#vvvvvr...rv#",
        "#vvvvvr.A...#",
        "#vvvvvr.bj..#",
        "##wwwwwwwww##"], p, double=False, porte_int="dark_oak_door", base=-1, hf=2, m=meubles(L=("lit_double", "south"), d=("l:t2_commode", "west"), H=("l:t2_armoire", "north"), n=("table_chevet", "south"), A=("fauteuil_use", "south"), b=("bibliotheque", "north"), j=("l:t1_bibliotheque", "north")),
        pieces=[("chambre", 1, 1, 4, 4, "oak_planks"), ("chambre", 6, 1, 11, 4, "oak_planks"), ("mezzanine", 1, 6, 11, 10, "oak_planks")])
    x0, z0, x1, z1 = 3, 3, 15, 14
    rondins(v, x0, z0, x1, z1, 2, 9, bois)
    v.boite(4, 8, 4, 14, 8, 7, "spruce_planks")
    top = toit2(v, x0, z0, x1, z1, 7, toit, "z", deb=2, debp=2, pignon="spruce_planks", bas=5)
    s = v.boite_vue(4, 9, 4, 14, top, 7); s[s == 1] = 0                  # au-dessus des chambres : vide fermé
    for x in range(4, 15):                                               # la cloison des chambres monte jusqu'au toit
        for y in range(8, top + 1):
            if v.lire(x, y, 8) == 1:
                v.pose(x, y, 8, "spruce_planks")
    v.boite(7, 9, z1, 11, 10, z1, p.vitre); v.boite(8, 10, z0, 10, 10, z0, p.vitre)
    # foyer et grande cheminée de pierre au mur ouest
    foyer(v, 4, 10, 1, "east", "d:pierre_seche", 3)
    v.boite(2, 0, 9, 2, 6, 11, "d:pierre_seche"); v.boite(2, 7, 10, 2, top + 1, 10, "d:pierre_seche"); v.pose(2, top + 2, 10, sl("cobblestone_slab"))
    v.boite(3, 1, 9, 3, 5, 11, "d:pierre_seche")
    # terrasse au sud
    v.boite(3, 0, 15, 15, 0, 18, "spruce_planks")
    for x in range(3, 16):
        if not 9 <= x <= 12:
            v.pose(x, 1, 18, "d:balustrade_bois")
    for z in (15, 16, 17):
        v.pose(3, 1, z, "d:balustrade_bois"); v.pose(15, 1, z, "d:balustrade_bois")
    v.boite(9, 0, 19, 12, 0, 19, "spruce_planks")
    v.meuble(5, 1, 16, "table_rustique", "south"); v.meuble(6, 1, 16, "chaise_paillee", "west"); v.meuble(4, 1, 16, "chaise_paillee", "east")
    buches(v, 16, 1, 5, 17, 2, 9, "spruce_log", "x"); v.boite(16, 0, 5, 17, 0, 9, "coarse_dirt")
    v.conteneur(13, 1, 16, "t2_coffre_bois", "north")
    rdc.volees(); rdc.meubler(); et.meubler()
    chaises(v, 4, 1, 4, 9, 8)
    lampes(v, [(6, 3, 6), (12, 3, 5), (5, 7, 6), (12, 7, 6)])
    v.pose(9, 7, 10, "d:lanterne_fer[pose=plafond]") if v.lire(9, 8, 10) > 1 else None
    fondations(v)
    vieillir(v)


@maison("chalet_pointu", "chalet", (17, 17, 18), niveau=1, zones=ZC, cave=3, note="chalet en A : le toit descend jusqu'au sol, façade vitrée, chambre en mezzanine")
def chalet_pointu(v, alea, o):
    toit = choix(alea, o, "toit", [ARGENT, TUILE_BRUNE, BRUN])
    bois = "spruce_planks"
    X0, X1, Z0, Z1 = 1, 15, 2, 14                                        # 15 de large, faîte en x = 8
    v.vide(X0 + 1, 1, Z0, X1 - 1, 13, Z1)
    v.boite(X0, 0, Z0, X1, 0, Z1, "oak_planks"); v.boite(X0, 0, Z0 - 1, X1, 0, Z0 - 1, "d:pierre_seche")
    for z in range(0, 18):
        for k in range(0, 7):                                            # deux blocs de haut par bloc d'avancée
            for x, f in ((X0 + k, "east"), (X1 - k, "west")):
                if z < Z0 - 1 or z > Z1 + 2:
                    continue
                y = 2 * k
                v.a[y + 2 + v.cave:, z, x] = 0
                v.pose(x, y, z, toit.p if k else "d:pierre_seche"); v.pose(x, y + 1, z, st(toit.e, f))
        if Z0 - 1 <= z <= Z1 + 2:
            v.a[15 + v.cave:, z, 8] = 0
            v.pose(8, 13, z, toit.p); v.pose(8, 14, z, sl(toit.d)); v.pose(8, 12, z, "spruce_log[axis=z]")
    # pignons : bois au nord, verre et montants au sud
    for x in range(X0 + 1, X1):
        k = min(x - X0, X1 - x)
        for y in range(1, 2 * k + 1 if x != 8 else 12):
            v.pose(x, y, Z0, bois)
            cadre = x == 8 or y == 4 and k > 2 or y >= 2 * k - 1
            v.pose(x, y, Z1, ("stripped_spruce_log[axis=%s]" % ("x" if y == 4 and x != 8 else "y")) if cadre else "glass_pane")
    v.boite(5, 2, Z0, 6, 3, Z0, "glass_pane"); v.boite(7, 6, Z0, 9, 7, Z0, "glass_pane")
    v.vide(10, 1, Z1, 11, 2, Z1); v.porte_double(11, 1, Z1, "d:porte_chalet_isolee", "south"); v.boite(10, 3, Z1, 11, 3, Z1, "stripped_spruce_log[axis=x]")
    v.porte(10, 1, Z0, "d:porte_chalet_isolee", "north")
    # salle de bain au fond à l'est, cuisine à l'ouest
    v.boite(11, 1, 3, 11, 3, 6, bois); v.boite(11, 1, 6, 13, 3, 6, bois); v.porte(11, 1, 5, "dark_oak_door", "east"); v.boite(12, 0, 3, 13, 0, 5, "d:carrelage_damier")
    v.meuble(12, 1, 3, "toilettes", "south"); v.meuble(13, 1, 4, "lavabo_colonne", "west")
    for x, n in ((3, "cuisine_meuble_bas"), (4, "cuisine_evier"), (6, "cuisine_meuble_bas")):
        v.meuble(x, 1, 3, n, "south")
    v.conteneur(5, 1, 3, "t1_cuisiniere", "south"); v.conteneur(7, 1, 3, "t2_frigo", "south")
    v.meuble(4, 1, 6, "table_cuisine", "south"); v.meuble(4, 1, 7, "chaise_bois", "north"); v.meuble(5, 1, 5, "chaise_bois", "south")
    # mezzanine et escalier droit
    v.boite(4, 4, 3, 12, 4, 8, "oak_planks"); v.boite(4, 4, 8, 12, 4, 8, "stripped_spruce_log[axis=x]")
    v.volee(12, 1, 11, "north", 4, "oak_stairs", 1, sous=None, degager=3)
    for x in range(5, 12):
        v.pose(x, 5, 8, "spruce_fence")
    v.meuble(6, 5, 4, "lit_double", "south"); v.conteneur(5, 5, 6, "t2_malle", "east"); v.conteneur(10, 5, 3, "t2_commode", "south"); v.meuble(8, 5, 3, "table_chevet", "south"); v.conteneur(9, 5, 6, "t1_valise_ouverte", "south")
    # séjour : poêle, canapé tourné vers la vue
    v.pose(3, 1, 9, "d:poele_a_bois_arctique[facing=east]"); v.meuble(6, 1, 10, "canape_use", "south"); v.meuble(6, 1, 12, "table_basse", "north"); v.conteneur(3, 1, 11, "t2_coffre_bois", "east"); v.meuble(4, 1, 13, "plante_morte", "south")
    v.conteneur(13, 1, 12, "t2_sac_randonnee", "west"); v.conteneur(3, 1, 8, "t1_bibliotheque", "east")
    # terrasse
    v.boite(2, 0, 15, 14, 0, 17, bois)
    for x in range(3, 14):
        if x not in (10, 11, 12):
            v.pose(x, 1, 17, "d:balustrade_bois")
    v.meuble(5, 1, 16, "banc_parc", "south"); v.pose(14, 1, 16, "d:lampe_mineur")
    v.boite(9, 0, 0, 11, 0, 0, "stone_bricks")
    buches(v, 2, 1, 0, 6, 2, 0, "spruce_log", "z"); v.boite(2, 0, 0, 6, 0, 0, "coarse_dirt")
    v.pose(8, 11, 10, "d:lampe_suspendue[taille=grand]"); v.pose(6, 3, 6, "d:lampe_suspendue")
    v.entree(11, 17, "south", 1); v.entree(10, 1, "north", 1, False)
    fondations(v)
    vieillir(v)


@maison("maison_bucheron", "chalet", (21, 13, 16), niveau=1, zones=ZC, cave=3, note="maison de bûcheron : cuisine, chambre, atelier d'affûtage, bûcher ouvert contre le mur")
def maison_bucheron(v, alea, o):
    mur, toit = choix(alea, o, "palette", [("d:bardage_gris", BRUN), ("d:bardage_rouge", ARGENT), ("d:bardage_gris", TUILE_BRUNE)])
    p = Pal(mur, "d:pierre_seche", None, toit, "spruce_trapdoor", "d:porte_chalet_isolee", bois="spruce", cloison="spruce_planks", plancher="oak_planks", chainage=False)
    rdc = Etage(v, 2, 2, 0, [
        "##ww##E#h####",
        "#keqkf.|XX.z#",
        "#......D...Z#",
        "w..tt..|||||#",
        "w..cc..|H.LL#",
        "#......D..LL#",
        "#>>>>..|.n.aw",
        "#......|...aw",
        "#A..bj.|d...#",
        "##www##E#ww##"], p, porte_int="dark_oak_door", m=meubles(X=("baignoire", "south"), H=("l:t2_armoire", "south"), L=("lit_double", "south"), a=("armoire_chambre", "west"), d=("l:t2_commode", "north"), A=("fauteuil_use", "north"), b=("bibliotheque", "north"), j=("l:t3_armoire_fusils", "north"), n=("table_chevet", "north")),
        pieces=[("cuisine", 1, 1, 6, 8, "stone_bricks"), ("salle de bain", 8, 1, 11, 2, "d:carrelage_damier", "d:carrelage_blanc"), ("chambre", 8, 4, 11, 8, "oak_planks")])
    et = Etage(v, 2, 2, 4, [
        "#############",
        "#8...|...3..#",
        "#....|......#",
        "#..1.|...l..#",
        "#....D...l..#",
        "#.rrrr...N..#",
        "#.vvv.......#",
        "#..........2#",
        "#.8.........#",
        "#############"], p, base=-1, porte_int="dark_oak_door", m=meubles(_8="cartons_archives", _1=("l:t2_malle", "south"), _3="cartons_eventres", l=("lit_simple", "south"), N=("l:t3_sac_chasse", "west"), _2=("l:t2_materiel_camping", "west")), pieces=[("grenier", 1, 1, 11, 8, "spruce_planks")])
    toit2(v, 1, 1, 15, 12, 5, toit, "x", pignon=mur, bas=5)
    for x in (1, 15):
        v.boite(x, 6, 6, x, 7, 7, p.vitre)
    lucarne(v, 8, 11, 5, "south", p, 3, 3, 3)
    # bûcher ouvert à l'est : appentis plein de bûches, billot, scie
    v.boite(16, 0, 2, 20, 0, 12, "coarse_dirt")
    appentis(v, 16, 1, 20, 12, 3, toit, "east")
    for z in (2, 7, 12):
        v.boite(19, 1, z, 19, 3, z, "spruce_log[axis=y]")
    buches(v, 16, 1, 2, 17, 2, 6, "spruce_log", "x"); buches(v, 16, 1, 9, 16, 2, 11, "stripped_spruce_log", "x")
    v.pose(18, 1, 8, "spruce_log[axis=y]"); v.conteneur(17, 1, 11, "t2_outils_jardin", "north"); v.conteneur(18, 1, 3, "t2_caisse_outils", "south")
    v.boite(8, 0, 13, 10, 0, 14, "stone_bricks"); v.conteneur(3, 1, 13, "t2_brouette", "south"); v.meuble(6, 1, 13, "banc_parc", "south")
    cheminee(v, 1, 4, 5, 11, "d:pierre_seche", "cobblestone_slab", 1, 2)
    v.entree(18, 13, "south", 1, False); v.boite(17, 0, 13, 19, 0, 13, "coarse_dirt")
    rdc.volees("oak_planks"); rdc.meubler(); et.meubler()
    chaises(v, 3, 1, 3, 9, 8)
    lampes(v, [(5, 3, 5), (12, 3, 8), (11, 3, 4), (10, 7, 7)])
    fondations(v)
    vieillir(v)


@maison("chalet_montagne", "chalet", (21, 20, 22), niveau=2, zones=("belcourt", "marbois"), cave=3, note="grand chalet de montagne : rez-de-chaussée en pierre (motoneige, skis, chaufferie), deux étages en bois à balcons, 4 chambres")
def chalet_montagne(v, alea, o):
    bois, toit = choix(alea, o, "palette", [("spruce_planks", ARDOISE), ("dark_oak_planks", ARGENT), ("d:bardage_gris", BRUN)])
    bas = Pal("d:pierre_seche", "d:pierre_seche", "spruce_planks", toit, None, "d:porte_chalet_isolee", bois="spruce", cloison="white_concrete", plancher="stone_bricks", chainage=False)
    p = Pal(bois, bois, None, toit, None, "d:porte_chalet_isolee", bois="spruce", cloison="spruce_planks", plancher="oak_planks", chainage=False)
    rdc = Etage(v, 3, 3, 0, [
        "##h###E####h###",
        "#4..5|...|....#",
        "#...5|...|.7x.#",
        "#....D...D....#",
        "#....|...||||##",
        "#....|^..|..M.#",
        "#....|^..D...R#",
        "#....|^..|....#",
        "#....|^..|8..3#",
        "#6...D...|....#",
        "#....|C.p|.3..#",
        "#GGG##EE###ww##"], bas, porte_int="dark_oak_door", m=meubles(_5=("l:t2_etabli", "west"), _6=("l:t2_caisse_outils", "east"), _7=("l:t2_casier_vin", "south"), x=("l:t2_etagere_conserves", "south"), M=("l:t1_lave_linge", "south"), R="cartons_eventres", _8="cartons_archives", _3="cartons_archives"),
        pieces=[("garage", 1, 1, 4, 10, "smooth_stone"), ("hall", 6, 1, 8, 10, "stone_bricks"), ("cave", 10, 1, 13, 3, "cobblestone"), ("local", 10, 5, 13, 10, "smooth_stone")])
    e1 = Etage(v, 3, 3, 4, [
        "##ww##w##hh####",
        "#keqkf..|XX.zZ#",
        "#.......|.....#",
        "w..tt...D...I.#",
        "w..cc...||||||#",
        "#....|vr......#",
        "#....|vr...yy.#",
        "w....|vr......w",
        "wS.m......T...w",
        "wS.m..A...T...w",
        "#.........bj.p#",
        "##WWWWE##WWWW##"], p, base=-1, porte_int="dark_oak_door", m=meubles(X=("baignoire", "south"), I=("l:t2_trousse_secours", "north"), S=("canape_use", "east"), m=("table_basse", "east"), T=("meuble_tele", "west"), y=("l:t2_buffet", "south"), A=("fauteuil_use", "east"), b=("bibliotheque", "north"), j=("l:t1_bibliotheque", "north")),
        pieces=[("cuisine", 1, 1, 7, 4, "stone_bricks"), ("salle de bain", 9, 1, 13, 3, "d:carrelage_damier", "d:carrelage_blanc"), ("séjour", 1, 5, 13, 10, "oak_planks")])
    e2 = Etage(v, 3, 3, 8, [
        "##ww##w##ww####",
        "#LL.H|..|H.LL.#",
        "#LL..|..|..LL.#",
        "#n...D..D...n.#",
        "#|||||..|||||##",
        "#.8..|vr|.....#",
        "#....|vr|..1..#",
        "#....|vr|.....#",
        "#....|vr|.....#",
        "#l...D..D.LL..#",
        "#l.ii|..|.LLN.#",
        "##www#EE##www##"], p, base=-1, porte_int="dark_oak_door", m=meubles(L=("lit_double", "south"), H=("l:t2_armoire", "south"), l=("lit_simple", "north"), i=("bureau_chambre", "north"), _8="cartons_archives", _1=("l:t2_malle", "south"), N=("l:t1_table_chevet", "north"), n=("table_chevet", "north")),
        pieces=[("chambre", 1, 1, 4, 3, "oak_planks"), ("chambre", 9, 1, 13, 3, "oak_planks"), ("chambre", 1, 5, 4, 10, "oak_planks"), ("chambre", 9, 5, 13, 10, "oak_planks"), ("palier", 6, 1, 7, 10, "oak_planks")])
    v.boite(3, 12, 3, 17, 12, 14, "spruce_planks")
    top = toit_doux(v, 2, 2, 18, 15, 12, toit, "z", deb=2, debp=3, pignon=bois, bas=False)
    # balcons au sud, sur toute la largeur
    for y, x0, x1 in ((4, 2, 18), (8, 4, 16)):
        v.boite(x0, y, 16, x1, y, 17, "spruce_planks")
        for x in range(x0, x1 + 1):
            v.pose(x, y + 1, 17, "d:balustrade_bois")
        for x in (x0, x1):
            v.pose(x, y + 1, 16, "d:balustrade_bois")
        for x in (x0, (x0 + x1) // 2, x1):
            v.pose(x, y - 1, 16, st("spruce_stairs", "north", "top"))
    for x in (2, 10, 18):
        v.boite(x, 1, 17, x, 3, 17, "spruce_log[axis=y]"); v.pose(x, 0, 17, "d:pierre_seche")
    v.pose(5, 1, 9, "d:motoneige[facing=south]"); v.pose(8, 1, 12, "d:skis_croises[facing=east]") if v.libre(8, 1, 12) else None
    v.boite(4, 0, 16, 6, 0, 18, "gravel"); v.boite(9, 0, 16, 10, 0, 18, "stone_bricks")
    buches(v, 19, 1, 5, 20, 2, 10, "spruce_log", "x"); v.boite(19, 0, 5, 20, 0, 10, "coarse_dirt")
    cheminee(v, 14, 8, 12, top + 2, "d:pierre_seche", "cobblestone_slab", 2, 1)
    rdc.volees("stone_bricks"); e1.volees(); v.volee(9, 5, 11, "north", 4, "oak_stairs", 1, sous=None)
    [k.meubler() for k in (rdc, e1, e2)]
    chaises(v, 4, 5, 4, 9, 9)
    lampes(v, [(6, 3, 8), (11, 3, 5), (7, 7, 6), (7, 7, 12), (15, 7, 11), (6, 11, 5), (14, 11, 5), (6, 11, 11), (14, 11, 11)])
    fondations(v)
    vieillir(v)
