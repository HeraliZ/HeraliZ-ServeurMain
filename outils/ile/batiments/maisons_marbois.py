"""Bâtiments propres à Marbois : grande scierie, église de bois, poste forestier, auberge des bûcherons."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _maisons import *  # noqa: E402,F401,F403
from _maisons import maison, REGLAGES, THEMES, avec, B, VEC, etat, buches, rondins  # noqa: E402

ZM = ("marbois",)
THEMES["armurerie"] = (("t3_armoire_fusils_ouverte", "t3_casier_militaire", "t3_etagere_garage"), ("t2_etagere_archives_penchee",), ("t3_casier_militaire_tombe",), ("t2_cartons_eventres", "munitions3_loot_munitions_4"))
REGLAGES.update({
    "scierie": (22, [((2, 15, 7, 20, 1), "atelier", dict(debout=2, penche=1, tombe=1, cartons=1)), ((2, 9, 7, 13, 5), "bureau", dict(debout=1, penche=1, tombe=0, cartons=1))]),
})


def pile_planches(v, x0, z0, x1, z1, y, n, bois="spruce"):
    """Pile de planches qui sèchent : des lits de demi-blocs séparés par des tasseaux, entamée par un bout (on peut y grimper)."""
    for k in range(n):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if k > (x1 - x if x1 - x0 >= n - 1 else n):
                    continue
                if v.libre(x, y + k, z):
                    v.pose(x, y + k, z, "%s_slab[type=bottom]" % bois)


@maison("scierie", "industrie", (46, 18, 34), niveau=2, zones=ZM, cave=6, unique=True,
        note="grande scierie : halle de charpente ouverte, chariot à grume devant la scie à ruban, convoyeur, fosse à sciure, atelier d'affûtage, bureau vitré à l'étage, séchoir à planches")
def scierie(v, alea, o):
    mur, base, bois = "d:bardage_gris", "d:pierre_seche", "stripped_spruce_log"
    toit = choix(alea, o, "toit", [TOLE, ARGENT, BRUN])
    p = Pal(mur, base, None, toit, "spruce_trapdoor", "d:porte_atelier", bois="spruce", cloison="spruce_planks", plancher="spruce_planks", chainage=False)
    # ---- halle
    v.boite(9, 0, 5, 36, 0, 24, "smooth_stone"); v.vide(10, 1, 6, 35, 6, 23)
    v.boite(10, 0, 8, 35, 0, 20, "spruce_planks"); v.boite(10, 0, 11, 35, 0, 13, "smooth_stone")
    P = (9, 14, 20, 26, 31, 36)
    for x in range(9, 37):
        for z in (5, 24):
            if z == 24 and 14 < x < 31 and x not in P:
                continue
            v.pose(x, 1, z, base); v.boite(x, 2, z, x, 6, z, mur)
    for z in range(5, 25):
        v.pose(36, 1, z, base); v.boite(36, 2, z, 36, 6, z, mur); v.pose(9, 1, z, base); v.boite(9, 2, z, 9, 6, z, mur)
    v.vide(36, 1, 10, 36, 4, 17)                                         # sortie des planches à l'est
    for a, b in ((10, 13), (16, 19), (22, 25), (28, 30)):                # bandeaux vitrés au nord
        v.boite(a, 4, 5, b, 5, 5, "glass_pane")
    for a, b in ((7, 8), (19, 21)):
        v.boite(36, 4, a, 36, 5, b, "glass_pane")
    toit_doux(v, 9, 5, 36, 24, 7, toit, "x", deb=2, debp=1, pignon=mur, bas=1)
    # ---- charpente : poteaux, entraits, poinçons, pannes
    for x in P:
        for z in (5, 24):
            v.boite(x, 1, z, x, 6, z, bois + "[axis=y]")
        if 9 < x < 36:
            v.boite(x, 7, 7, x, 7, 22, bois + "[axis=z]")
            for z in (9, 12, 14, 15, 17, 20):
                y = 8
                while v.libre(x, y, z) and y < 11:
                    v.pose(x, y, z, bois + "[axis=y]")
                    y += 1
    v.boite(15, 6, 24, 30, 6, 24, bois + "[axis=x]")
    # ---- lanterneau
    for x in range(13, 33):
        for z in range(12, 18):
            for y in (11, 12):
                v.pose(x, y, z, "air" if 13 < x < 32 and 12 < z < 17 else mur if x in (13, 32) else "glass_pane" if x % 5 != 2 else bois + "[axis=y]")
        for z, t in ((11, "bottom"), (12, "bottom"), (13, "top"), (14, "top"), (15, "top"), (16, "top"), (17, "bottom"), (18, "bottom")):
            v.pose(x, 13, z, sl(toit.d, t))
    # ---- fosse à sciure sous la scie, escalier par l'est
    v.boite(18, -5, 8, 29, -5, 19, "cobblestone"); v.murs(18, -4, 8, 29, -1, 19, "cobblestone"); v.vide(19, -4, 9, 28, -1, 18)
    v.vide(27, 0, 16, 28, 0, 18)
    v.volee(24, -4, 18, "east", 5, "cobblestone_stairs", 1, sous="cobblestone"); v.vide(24, 0, 18, 28, 0, 18); v.boite(24, 0, 16, 28, 0, 17, "spruce_planks")
    v.volee(24, -4, 18, "east", 5, "cobblestone_stairs", 1, sous="cobblestone")
    for x in range(23, 29):
        v.pose(x, 1, 17, "spruce_fence")
    v.pose(23, 1, 18, "spruce_fence")
    # ---- chariot à grume, scie à ruban, convoyeur vers l'est
    for x in range(11, 23):
        v.pose(x, 1, 11, "rail[shape=east_west]"); v.pose(x, 1, 13, "rail[shape=east_west]")
    for x in range(12, 21):
        v.pose(x, 1, 12, "spruce_slab[type=top]"); v.boite(x, 2, 12, x, 3, 12, "spruce_log[axis=x]")
    for x in (13, 19):
        v.pose(x, 1, 12, "polished_andesite"); v.boite(x, 2, 11, x, 3, 11, "iron_trapdoor[facing=north,half=bottom,open=true]"); v.boite(x, 2, 13, x, 3, 13, "iron_trapdoor[facing=south,half=bottom,open=true]")
    v.boite(22, 1, 14, 24, 5, 15, "d:carlingue_kaki"); v.boite(22, 1, 14, 24, 1, 15, "d:tole_larmee"); v.boite(22, 5, 12, 24, 6, 13, "d:carlingue_kaki"); v.boite(23, 1, 12, 23, 4, 12, "iron_bars"); v.boite(22, 5, 11, 24, 5, 11, "d:tole_larmee")
    v.vide(21, 1, 12, 21, 4, 13)
    v.pose(10, 1, 12, "spruce_log[axis=y]"); v.boite(11, 1, 12, 11, 2, 12, "spruce_log[axis=y]")
    for a, b in ((22, 14), (23, 15), (24, 14), (22, 12), (23, 13), (24, 12)):
        v.pose(a, 6 if b > 13 else 7, b, "iron_bars")
    for x in range(25, 37):
        v.pose(x, 1, 12, "d:convoyeur[facing=east]")
    v.boite(27, 2, 12, 29, 2, 12, "spruce_slab[type=bottom]"); v.boite(33, 2, 12, 34, 2, 12, "spruce_slab[type=bottom]")
    v.meuble(25, 1, 16, "pupitre_commande_eteint", "north"); v.meuble(33, 1, 6, "armoire_electrique_ouverte", "south"); v.meuble(34, 1, 6, "armoire_electrique", "south"); v.meuble(29, 1, 7, "moteur_diesel", "south")
    # palan sur rail au plafond
    v.boite(12, 6, 10, 34, 7, 10, bois + "[axis=x]")
    v.boite(17, 4, 10, 17, 5, 10, "chain[axis=y]"); v.pose(17, 3, 10, "d:crochet_grue")
    pile_planches(v, 31, 19, 34, 21, 1, 3); pile_planches(v, 27, 20, 29, 22, 1, 2, "oak"); pile_planches(v, 12, 7, 15, 8, 1, 3)
    v.conteneur(11, 1, 22, "t2_caisse_outils", "north"); v.conteneur(35, 1, 22, "t2_etabli", "west"); v.conteneur(20, 1, 6, "t2_servante", "south"); v.conteneur(24, 1, 6, "t1_jerricans", "south"); v.conteneur(13, 1, 22, "t1_palette_cartons", "north")
    # ---- bureaux à l'ouest, deux niveaux
    rdc = Etage(v, 0, 8, 0, [
        "###ww##E##",
        "#C.tt|...#",
        "#C.cc|..^#",
        "#....D..^#",
        "#f.kq|..^#",
        "#||D||..^#",
        "#........#",
        "#........D",
        "w........#",
        "w........#",
        "#........#",
        "#........#",
        "#........#",
        "###ww#####"], p, double=False, porte_int="d:porte_atelier", m=meubles(C=("l:t1_vestiaire", "east"), q=("cuisine_plaques", "north"), k=("cuisine_meuble_bas", "north"), f=("l:t2_frigo", "north")),
        pieces=[("vestiaire", 1, 1, 4, 4, "d:linoleum_gris"), ("couloir", 6, 1, 8, 5, "smooth_stone"), ("affutage", 1, 6, 8, 12, "smooth_stone")])
    et = Etage(v, 0, 8, 4, [
        "###ww#####",
        "#.....#..#",
        "#.....#rv#",
        "w.....D.v#",
        "w.....#rv#",
        "#.....#rv#",
        "#|||D||..#",
        "#........#",
        "#........w",
        "w.ii.....w",
        "w.s......w",
        "#........w",
        "#Kaa..bj.#",
        "###ww#####"], p, double=False, base=-1, porte_int="d:porte_atelier", m=meubles(i=("bureau_travail", "south"), s=("chaise_bureau", "north"), K=("l:t2_classeur_metal", "north"), a=("etagere_archives", "north"), b=("l:t2_classeur_ouvert", "north"), j=("l:t3_caisse_securite_civile", "north")),
        pieces=[("archives", 1, 1, 5, 5, "spruce_planks"), ("palier", 7, 1, 8, 6, "spruce_planks"), ("bureau", 1, 7, 8, 12, "d:parquet_sombre")])
    toit_doux(v, 0, 8, 9, 21, 8, toit, "x", deb=1, debp=1, pignon=mur, bas=False)
    # ---- séchoir à planches à l'est
    v.boite(37, 0, 6, 45, 0, 22, "gravel"); v.boite(37, 0, 10, 45, 0, 17, "coarse_dirt")
    appentis(v, 37, 5, 45, 23, 4, toit, "east", bas=1)
    for z in (6, 11, 17, 22):
        for x in (39, 44):
            v.boite(x, 1, z, x, 3 + (45 - x) // 2, z, bois + "[axis=y]")
    for a, b, h in ((7, 9, 4), (18, 21, 3)):
        pile_planches(v, 40, a, 43, b, 1, h)
    pile_planches(v, 40, 12, 41, 15, 1, 2, "oak")
    v.conteneur(43, 1, 14, "t2_malle", "west")
    # ---- cyclone à sciure au nord-est
    for x, z in ((38, 1), (40, 1), (38, 3), (40, 3)):
        v.boite(x, 0, z, x, 3, z, "spruce_log[axis=y]")
    v.boite(38, 4, 1, 40, 9, 3, "d:tole_grise"); v.pose(39, 3, 2, "d:tole_grise"); v.boite(38, 10, 1, 40, 10, 3, sl("d:tole_grise_dalle"))
    v.boite(39, 8, 4, 39, 8, 6, "d:gros_tuyau_gris[axis=z]") if "heraliz_decors:gros_tuyau_gris" in B.DEFS and "axis" in B.DEFS["heraliz_decors:gros_tuyau_gris"]["p"] else v.boite(39, 8, 4, 39, 8, 6, "d:tole_grise")
    v.boite(37, 0, 0, 41, 0, 4, "gravel")
    for x, z in ((39, 2), (39, 1), (40, 2)):
        v.pose(x, 1, z, "u:sable_desert")
    # ---- grumes et rampe au sud
    v.boite(9, 0, 25, 36, 0, 33, "coarse_dirt"); v.boite(20, 0, 25, 26, 0, 33, "gravel")
    for a, b in ((10, 18), (28, 35)):
        buches(v, a, 1, 27, b, 3, 31, "spruce_log", "x")
        for z in (26, 32):
            for x in (a + 1, b - 1):
                v.boite(x, 1, z, x, 2, z, "spruce_fence")
    v.conteneur(19, 1, 29, "t2_outils_jardin", "east"); v.conteneur(23, 1, 28, choix(alea, o, "engin", ["vehicules_tracteur_2_vert", "vehicules_tracteur_1_orange", "vehicules_tracteur_3_rouge"]), "north")
    # ---- la fosse : tas de sciure, réserve cachée
    import _degats as D
    for x, z, r in ((22, 12, 2.6), (26, 11, 2.0), (20, 16, 1.8)):
        for a in range(19, 29):
            for b in range(9, 17):
                h = r - ((a - x) ** 2 + (b - z) ** 2) ** .5 * .8
                if h > .4 and v.libre(a, -4, b):
                    v.boite(a, -4, b, a, -4 + int(h - .4), b, "u:sable_desert")
    v.conteneur(19, -4, 9, "t3_coffre_chasse", "south"); v.conteneur(28, -4, 9, "t3_sac_chasse", "west")
    rdc.volees("spruce_planks"); rdc.meubler(); et.meubler()
    chaises(v, 1, 1, 9, 5, 12)
    lampes(v, [(4, 3, 10), (4, 3, 17), (7, 3, 11), (4, 7, 18), (3, 7, 11)])
    for x in (17, 23, 29):
        for y in (6, 5):
            v.pose(x, y, 16, "chain[axis=y]" if y == 6 else "d:lampe_suspendue[taille=grand]")
    v.entree(22, 25, "south", 1); v.entree(7, 7, "north", 1, False); v.entree(37, 13, "east", 1, False)
    v.boite(6, 0, 5, 8, 0, 7, "stone_bricks")
    fondations(v)
    vieillir(v)


# ------------------------------------------------------------------------------------------------ église de bois
REGLAGES["eglise_bois"] = (12, [])


@maison("eglise_bois", "public", (23, 34, 34), niveau=2, zones=ZM, cave=5, unique=True,
        note="petite église de bois debout : porche, clocher à flèche, nef à deux rangs de bancs, bas-côtés, chœur, sacristie, crypte basse ; refuge de fortune")
def eglise_bois(v, alea, o):
    mur, base, bois = "d:bardage_blanc", "d:pierre_seche", "stripped_dark_oak_log"
    tuile = choix(alea, o, "toit", [ARGENT, BRUN, ARDOISE])
    p = Pal(mur, base, None, tuile, None, "d:porte_cloutee_sombre", bois="dark_oak", cloison="spruce_planks", plancher="spruce_planks", chainage=False)
    # nef x 5..17, z 8..23 ; chœur x 7..15, z 3..8 ; clocher x 8..14, z 23..29 ; porche au sud
    v.boite(4, 0, 9, 18, 0, 24, "stone_bricks"); v.boite(6, 0, 2, 16, 0, 9, "stone_bricks")
    v.boite(5, 0, 10, 17, 0, 23, "spruce_planks"); v.boite(10, 0, 9, 12, 0, 23, "stone_bricks"); v.boite(7, 0, 3, 15, 0, 8, "spruce_planks")
    v.vide(5, 1, 10, 17, 12, 23); v.vide(7, 1, 3, 15, 8, 9)
    for x0, z0, x1, z1, h in ((4, 9, 18, 24, 6), (6, 2, 16, 9, 5)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    if 5 <= x <= 17 and 10 <= z <= 23:
                        continue
                    v.pose(x, 1, z, base); v.boite(x, 2, z, x, h, z, mur)
    v.vide(9, 1, 9, 13, 6, 9)                                            # arc du chœur
    for x in (8, 14):
        v.boite(x, 1, 9, x, 6, 9, bois + "[axis=y]")
    v.boite(8, 7, 9, 14, 7, 9, bois + "[axis=x]")
    # poteaux d'angle et de travée
    for x, z in ((4, 9), (18, 9), (4, 24), (18, 24), (4, 14), (18, 14), (4, 19), (18, 19), (6, 2), (16, 2)):
        v.boite(x, 1, z, x, 6 if z >= 9 else 5, z, bois + "[axis=y]")
    # fenêtres hautes et étroites, vitraux sobres
    for z in (11, 12, 16, 17, 21, 22):
        for x in (4, 18):
            v.boite(x, 3, z, x, 5, z, "glass_pane" if z % 2 else "light_gray_stained_glass_pane")
    for x in (10, 11, 12):
        v.boite(x, 3, 2, x, 6 if x == 11 else 5, 2, "yellow_stained_glass_pane" if x == 11 else "light_gray_stained_glass_pane")
    for x in (6, 16):
        v.boite(x, 3, 5, x, 4, 6, "glass_pane")
    # toits : nef raide sur bas-côtés, chœur plus bas
    top = toit2(v, 4, 9, 18, 24, 7, tuile, "z", deb=2, debp=1, pignon=mur, bas=1)
    toit2(v, 6, 2, 16, 9, 6, tuile, "z", deb=1, debp=1, pignon=mur, bas=1)
    # poteaux de la nef et entraits
    for z in (12, 16, 20):
        for x in (7, 15):
            v.boite(x, 1, z, x, 9, z, bois + "[axis=y]")
        v.boite(8, 8, z, 14, 8, z, bois + "[axis=x]")
        v.boite(11, 9, z, 11, 12, z, bois + "[axis=y]")
    # ---- clocher carré, chambre des cloches ajourée, flèche
    v.boite(8, 0, 24, 14, 0, 30, "stone_bricks"); v.murs(8, 1, 24, 14, 1, 30, base); v.murs(8, 2, 24, 14, 17, 30, mur); v.vide(9, 1, 25, 13, 17, 29)
    for x, z in ((8, 24), (14, 24), (8, 30), (14, 30)):
        v.boite(x, 1, z, x, 17, z, bois + "[axis=y]")
    for y in (5, 13):
        v.boite(9, y, 25, 13, y, 29, "spruce_planks")
    v.vide(10, 1, 24, 12, 4, 24)                                         # du porche à la nef
    v.boite(10, 14, 24, 12, 16, 24, "air"); v.boite(10, 14, 30, 12, 16, 30, "air"); v.boite(8, 14, 26, 8, 16, 28, "air"); v.boite(14, 14, 26, 14, 16, 28, "air")
    for x, z in [(x, z) for z in (24, 30) for x in (10, 11, 12)] + [(x, z) for x in (8, 14) for z in (26, 27, 28)]:
        v.pose(x, 14, z, "dark_oak_fence"); v.pose(x, 15, z, "air")
    v.boite(11, 9, 30, 11, 10, 30, "glass_pane")
    for y, a, plein in ((18, 4, 0), (19, 3, 0), (20, 2, 1), (21, 2, 0), (22, 1, 1), (23, 1, 0), (24, 0, 1), (25, 0, 1)):                 # flèche : deux blocs de haut pour un de retrait
        for x in range(11 - a, 12 + a):
            for z in range(27 - a, 28 + a):
                if max(abs(x - 11), abs(z - 27)) == a or plein:
                    f = "south" if z == 27 - a else "north" if z == 27 + a else "east" if x == 11 - a else "west"
                    v.pose(x, y, z, tuile.p if plein else st(tuile.e, f))
    v.boite(11, 26, 27, 11, 29, 27, "dark_oak_fence"); v.pose(10, 28, 27, "dark_oak_fence"); v.pose(12, 28, 27, "dark_oak_fence")
    v.vide(9, 14, 25, 13, 17, 29)
    v.pose(11, 17, 27, "dark_oak_planks"); v.boite(9, 17, 27, 13, 17, 27, bois + "[axis=x]"); v.pose(11, 16, 27, "bell[attachment=ceiling,facing=north]")
    # escalier du clocher : échelle de meunier en trois volées
    v.volee(13, 1, 28, "north", 4, "spruce_stairs", 1); v.vide(13, 5, 25, 13, 5, 28)
    for y in range(6, 14):
        v.pose(9, y, 26, "ladder[facing=east]")
    v.pose(9, 13, 26, "ladder[facing=east]")
    v.boite(12, 6, 26, 12, 6, 28, "spruce_fence")
    # porche : perron, deux poteaux, auvent
    v.boite(8, 0, 31, 14, 0, 32, "stone_bricks"); v.boite(9, 0, 33, 13, 0, 33, "stone_brick_slab[type=bottom]")
    v.vide(10, 1, 30, 11, 2, 30); v.porte(11, 1, 30, "d:porte_cloutee_sombre", "south")
    v.pose(10, 1, 30, base); v.pose(10, 2, 30, mur)
    for x in (9, 13):
        v.boite(x, 1, 32, x, 3, 32, bois + "[axis=y]")
    for x in range(8, 15):
        k = 3 - abs(x - 11)
        for z in (31, 32, 33):
            v.pose(x, 4 + max(0, k - 0) // 1 if k > 0 else 4, z, st(tuile.e, "east" if x < 11 else "west") if x != 11 else sl(tuile.d)) if v.dedans(x, 4 + max(0, k), z) else None
    # ---- mobilier : bancs, allée, chœur, sacristie de fortune
    for z in (13, 15, 17, 19, 21):
        for x in (8, 13):
            if (x, z) in ((13, 17),):
                continue
            v.meuble(x, 1, z, "banc_eglise", "north")
    for x in (9, 13):
        v.meuble(x, 1, 4, "bougeoir", "south")
    # campement de réfugiés dans la nef : lits de camp, poêle, provisions, barricade d'une fenêtre
    v.meuble(16, 1, 11, "matelas", "west") if "heraliz_decors:matelas" in B.DEFS else v.pose(16, 1, 11, "c:matelas[facing=west]" if "facing" in B.DEFS["heralizcasino:matelas"]["p"] else "c:matelas")
    v.conteneur(17, 1, 13, "t1_tas_vetements", "west"); v.conteneur(17, 1, 21, "t2_sac_randonnee", "west"); v.conteneur(5, 1, 17, "t1_cartons_eventres", "east"); v.conteneur(5, 1, 14, "nourriture2_loot_nourriture_4", "east")
    v.conteneur(17, 1, 18, "soins2_cartons_medicaux_eventres", "west"); v.conteneur(7, 1, 7, "t1_bibliotheque_haute", "east")
    v.conteneur(15, 1, 7, "t2_malle", "west"); v.conteneur(15, 1, 4, "t2_trousse_secours", "west"); v.conteneur(7, 1, 4, "t2_classeur_ouvert", "east")
    v.conteneur(10, 6, 28, "t3_sac_carabine", "north"); v.conteneur(12, 14, 25, "t3_coffre_chasse", "south")
    v.pose(11, 7, 16, "air"); lampes(v, [(11, 7, 12), (11, 7, 20), (11, 7, 16)], "lantern[hanging=true]")
    v.pose(11, 4, 27, "lantern[hanging=true]")
    v.entree(11, 31, "south", 1)
    v.porte(16, 1, 4, "dark_oak_door", "east"); v.entree(17, 4, "east", 1, False)
    v.boite(17, 0, 3, 18, 0, 5, "stone_bricks")
    fondations(v)
    vieillir(v, vitres=2)


# ------------------------------------------------------------------------------------------------ auberge des bûcherons
REGLAGES["auberge_bois"] = (20, [((3, 4, 10, 13, -3), "conserves", dict(debout=2, penche=1, tombe=1, cartons=1, ilot=1))])


@maison("auberge_bois", "commerce", (25, 21, 22), niveau=2, zones=ZM + ("belcourt",), cave=6, unique=True,
        note="auberge de bûcherons : salle commune à grand foyer, comptoir, cuisine, cellier, cave ; quatre chambres et salle d'eau à l'étage, balcon sur la place")
def auberge_bois(v, alea, o):
    haut, toit = choix(alea, o, "palette", [("dark_oak_planks", ARGENT), ("d:bardage_gris", BRUN), ("stripped_spruce_log[axis=x]", TUILE_BRUNE)])
    p = Pal("d:pierre_seche", "d:pierre_seche", "spruce_planks", toit, None, "d:porte_cloutee_sombre", bois="spruce", cloison="white_concrete", plancher="stone_bricks", chainage=False)
    e_ = Pal(haut, haut, None, toit, "spruce_trapdoor", "d:porte_chalet_isolee", bois="spruce", cloison="spruce_planks", plancher="oak_planks", chainage=False)
    rdc = Etage(v, 3, 3, 0, [
        "###ww##E###h##ww###",
        "#keqkf|....|xx.7.8#",
        "#.....|V...|......#",
        "w.tt..DV...D....8.#",
        "#.cc..|V...|......#",
        "#||||O|V..|||||||||",
        "#.................#",
        "w.00000...tt..tt..w",
        "w..o.o.o..cc..cc..w",
        "#.................#",
        "#.tt...........tt.#",
        "#.cc....p......cc.#",
        "###WWWW##E##WWWW###"], p, porte_int="dark_oak_door", m=meubles(_0="b:dark_oak_planks", o=("tabouret_bar", "north"), x=("l:nourriture2_etagere_conserves", "south"), _7=("l:t2_casier_vin", "south"), _8=("l:t2_tonneau", "west"), f=("refrigerateur", "west")),
        pieces=[("cuisine", 1, 1, 5, 4, "d:carrelage_damier", "d:carrelage_blanc"), ("couloir", 7, 1, 10, 5, "stone_bricks"), ("cellier", 12, 1, 17, 4, "cobblestone"), ("salle", 1, 6, 17, 11, "spruce_planks")])
    et = Etage(v, 3, 3, 4, [
        "##ww##h###ww###ww##",
        "#LL..|....|.LL.H..#",
        "#LL..|.vr.|.LL....#",
        "#n...|.vr.|.n.....w",
        "w.H..|.vr.|.......w",
        "#||D||.vr.|||D|||||",
        "#.................#",
        "#||D||||D||D|||D|||",
        "#...H|XX.|H..|...H#",
        "w....|...|...|....w",
        "#.LL.|Z.z|.l.|.LL.#",
        "#.LL.|...|.l.|.LL.#",
        "##ww###h##ww##ww###"], e_, base=-1, porte_int="dark_oak_door", m=meubles(L=("lit_double", "south"), l=("lit_simple", "north"), H=("l:t2_armoire", "south"), X=("baignoire", "south"), n=("table_chevet", "north"), Z=("toilettes", "east"), z=("lavabo_colonne", "west")),
        pieces=[("chambre", 1, 1, 4, 4, "oak_planks"), ("palier", 6, 1, 9, 6, "oak_planks"), ("chambre", 11, 1, 17, 4, "oak_planks"), ("chambre", 1, 8, 4, 11, "oak_planks"), ("salle d'eau", 6, 8, 8, 11, "d:carrelage_damier", "d:carrelage_blanc"),
                ("chambre", 10, 8, 12, 11, "oak_planks"), ("chambre", 14, 8, 17, 11, "oak_planks"), ("couloir", 1, 6, 17, 6, "oak_planks")])
    v.boite(2, 8, 2, 22, 8, 16, "spruce_planks")
    toit2(v, 2, 2, 22, 16, 9, toit, "x", deb=2, debp=2, pignon=haut, bas=False)
    lucarne(v, 7, 15, 10, "south", e_, 3, 3, 4); lucarne(v, 17, 15, 10, "south", e_, 3, 3, 4)
    # balcon sur toute la façade, porté par des poteaux ; terrasse dessous
    v.boite(2, 4, 17, 22, 4, 19, "spruce_planks")
    for x in range(2, 23):
        v.pose(x, 5, 19, "d:balustrade_bois")
    for x in (2, 22):
        v.pose(x, 5, 17, "d:balustrade_bois"); v.pose(x, 5, 18, "d:balustrade_bois")
    for x in (2, 7, 12, 17, 22):
        v.boite(x, 1, 19, x, 3, 19, "spruce_log[axis=y]")
    v.boite(2, 0, 17, 22, 0, 20, "spruce_planks"); v.boite(11, 0, 21, 13, 0, 21, "spruce_slab[type=top]")
    v.vide(13, 5, 15, 13, 6, 16); v.porte(13, 5, 15, "d:porte_chalet_isolee", "south")
    for x in (4, 15):
        v.meuble(x, 1, 18, "table_rustique", "south")
    v.meuble(3, 1, 18, "chaise_bois", "east"); v.meuble(14, 1, 18, "chaise_bois_renversee", "south"); v.conteneur(20, 1, 17, "t1_caisses_biere", "south"); v.conteneur(9, 1, 17, "t2_sac_randonnee", "south")
    # grand foyer sur le mur est, cheminée
    v.boite(20, 1, 12, 21, 3, 12, "stone_bricks"); v.boite(20, 1, 14, 21, 3, 14, "stone_bricks"); v.pose(20, 3, 13, "stone_bricks"); v.pose(21, 1, 13, "campfire[lit=false,facing=west]"); v.boite(21, 2, 13, 21, 3, 13, "air"); v.pose(20, 1, 13, "stone_brick_slab"); v.pose(20, 2, 13, "air")
    cheminee(v, 22, 12, 0, 17, "d:pierre_seche", "cobblestone_slab", 1, 3)
    # cave sous la cuisine et la salle, descente sous l'escalier
    v.piece(2, -5, 3, 13, -1, 14, mur="stone_bricks", sol="cobblestone", plafond="stone_bricks")
    descente(v, 10, 5, 0, "south", 4)
    for a, b, n, f in ((12, 5, "t2_tonneau", "west"), (12, 7, "t2_tonneau", "west"), (12, 11, "t3_coffre_chasse", "west"), (4, 13, "t2_casier_vin", "north")):
        v.conteneur(a, -4, b, n, f)
    v.pose(7, -2, 9, "d:lampe_suspendue")
    rdc.volees(); rdc.meubler(); et.meubler()
    chaises(v, 3, 1, 3, 21, 15)
    lampes(v, [(6, 3, 5), (8, 3, 11), (15, 3, 11), (12, 3, 9), (15, 3, 5), (5, 7, 6), (15, 7, 6), (12, 7, 9), (5, 7, 13), (18, 7, 13)])
    v.entree(12, 20, "south", 1); v.entree(10, 1, "north", 1, False)
    v.boite(9, 0, 0, 11, 0, 1, "stone_bricks")
    fondations(v)
    vieillir(v)


# ------------------------------------------------------------------------------------------------ poste forestier
REGLAGES["poste_forestier"] = (18, [((3, 9, 7, 13, 1), "armurerie", dict(debout=2, penche=0, tombe=1, cartons=1))])


@maison("poste_forestier", "public", (28, 22, 21), niveau=3, zones=ZM, cave=4, unique=True,
        note="poste forestier : accueil et grande carte, armurerie des gardes, garage du tout-terrain, cuisine et dortoir, vigie de bois au-dessus du toit, mât radio")
def poste_forestier(v, alea, o):
    mur, toit = choix(alea, o, "palette", [("d:bardage_gris", TUILE_BRUNE), ("spruce_planks", ARDOISE), ("dark_oak_planks", ARGENT)])
    p = Pal(mur, "d:pierre_seche", None, toit, "spruce_trapdoor", "d:porte_chalet_isolee", bois="spruce", cloison="spruce_planks", plancher="oak_planks", chainage=False)
    rdc = Etage(v, 2, 3, 0, [
        "##ww###E##w##ww#######",
        "#l.lH|....|4.....5...#",
        "#l.l.|....|..........#",
        "wN...D....D..........#",
        "#||||||.^^|..........w",
        "#.....|.^^|..........w",
        "#.....|.^^|..........#",
        "#.....|.^^|..........#",
        "#.....|...|..........#",
        "#.....D...|.6......9.#",
        "#||||||...|##GGGG#####",
        "wkeqf.....w,,,,,,,,,,,",
        "w...tt.ii.w,,,,,,,,,,,",
        "#...cc.s..#,,,,,,,,,,,",
        "###ww##E###,,,,,,,,,,,"], p, porte_int="dark_oak_door", m=meubles(l=("lit_superpose_bois", "south"), H=("l:t2_armoire", "south"), N=("l:t1_table_chevet_lampe", "east"), f=("refrigerateur", "south"), k=("cuisine_meuble_bas", "south"),
        e=("cuisine_evier", "south"), q=("cuisine_plaques", "south"), _4=("l:t2_etagere_garage", "south"), _5=("l:t2_etabli_outils", "south"), _6=("l:t2_caisse_outils", "north"), _9=("l:t3_jerricans_essence", "north"),
        i=("l:t2_bureau_travail", "north"), s=("chaise_bureau", "north")),
        pieces=[("dortoir", 1, 1, 4, 3, "oak_planks"), ("couloir", 6, 1, 9, 9, "stone_bricks"), ("armurerie", 1, 5, 5, 9, "smooth_stone"), ("garage", 11, 1, 20, 9, "smooth_stone"), ("accueil", 1, 11, 9, 13, "oak_planks")])
    # corps principal nord-sud (x 1..13) et garage en équerre à l'est (x 13..24)
    v.boite(1, 4, 2, 13, 4, 18, "spruce_planks"); v.boite(13, 4, 2, 24, 4, 14, "spruce_planks")
    toit2(v, 13, 2, 24, 14, 5, toit, "x", deb=1, debp=1, pignon=mur, bas=False)
    toit2(v, 1, 2, 13, 18, 5, toit, "z", deb=1, debp=1, pignon=mur, bas=5)
    for z in (2, 18):
        v.boite(6, 6, z, 8, 7, z, p.vitre)
    # vigie : cage de bois qui sort du toit, plate-forme couverte
    x0, z0, x1, z1 = 4, 7, 10, 13
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        v.boite(x, 5, z, x, 17, z, "stripped_spruce_log[axis=y]")
    v.boite(x0, 13, z0, x1, 13, z1, "spruce_planks")
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                if v.lire(x, 14, z) <= 1:
                    v.pose(x, 14, z, "d:balustrade_bois")
                    v.pose(x, 15, z, "air"); v.pose(x, 16, z, "air")
            else:
                v.boite(x, 14, z, x, 16, z, "air")
    toit4_doux(v, x0, z0, x1, z1, 17, toit, 1, bas=False)
    # escalier du rez-de-chaussée au grenier, puis échelle de la vigie
    v.vide(10, 4, 7, 11, 4, 10)
    v.boite(5, 5, 8, 9, 12, 12, "air")
    for x in range(x0, x1 + 1):                                          # tour fermée de planches entre le toit et la plate-forme, une fenêtre par face
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                for y in range(7, 13):
                    if v.libre(x, y, z):
                        v.pose(x, y, z, p.vitre if y in (10, 11) and (x in (6, 7, 8) or z in (9, 10, 11)) else mur)
    for y in range(5, 14):
        v.pose(7, y, 9, "spruce_planks"); v.pose(7, y, 10, "ladder[facing=south]")
    v.vide(7, 14, 9, 7, 16, 10); v.pose(7, 13, 10, "ladder[facing=south]")
    v.conteneur(5, 14, 8, "t4_poste_observation" if "t4_poste_observation" in CONT else "t3_mirador_coffre", "south"); v.conteneur(9, 14, 12, "t3_sac_tactique", "north"); v.meuble(9, 14, 8, "chaise_bois", "south")
    v.conteneur(4, 5, 5, "t2_cartons_archives", "south"); v.conteneur(9, 5, 15, "t2_malle", "west"); v.meuble(6, 5, 16, "etagere_archives", "north")
    # grande carte et radio de l'accueil, au mur
    v.conteneur(11, 1, 15, "t4_poste_radio", "west"); v.pose(9, 2, 13, "air")
    for x in (4, 5, 6):
        v.pose(x, 2, 14, "d:carte_murale_tactique[facing=south]") if "facing" in B.DEFS["heraliz_decors:carte_murale_tactique"]["p"] and x == 5 else None
    # mât radio haubané contre le pignon
    v.boite(25, 0, 3, 25, 0, 3, "stone_bricks"); v.boite(25, 1, 3, 25, 12, 3, "spruce_fence"); v.pose(25, 13, 3, "lightning_rod")
    # dalle devant le garage, tout-terrain, cour
    v.boite(15, 0, 14, 22, 0, 20, "gravel"); v.conteneur(18, 1, 9, "vehicules_pick_up", "south")
    for x0, z0, x1, z1 in ((15, 20, 22, 20), (15, 15, 15, 20), (22, 15, 22, 20)):          # la cour du garage domine le chemin : mur de soutènement en pierre sèche
        v.boite(x0, -4, z0, x1, -1, z1, "d:pierre_seche"); v.boite(x0, 0, z0, x1, 0, z1, "stone_bricks")
    v.boite(8, 0, 18, 11, 0, 20, "stone_bricks"); v.meuble(4, 1, 19, "banc_parc", "south"); v.conteneur(14, 1, 17, "t2_materiel_camping", "south")
    v.entree(9, 18, "south", 1); v.entree(9, 2, "north", 1, False); v.entree(17, 14, "south", 1, False)
    v.boite(8, 0, 0, 10, 0, 1, "stone_bricks")
    rdc.volees("oak_planks"); rdc.meubler()
    chaises(v, 2, 1, 13, 12, 17)
    lampes(v, [(5, 3, 5), (9, 3, 6), (5, 3, 10), (18, 3, 7), (6, 3, 15)])
    fondations(v)
    vieillir(v)


# ------------------------------------------------------------------------------------------------ fontaine de la place
REGLAGES["fontaine_village"] = (0, [])


@maison("fontaine_village", "petit", (11, 7, 11), niveau=1, zones=ZM + ("valmont", "clairval", "belcourt"), cave=2, note="fontaine de village : bassin de pierre à huit pans, colonne, margelle où s'asseoir")
def fontaine_village(v, alea, o):
    c = 5
    for x in range(11):
        for z in range(11):
            a, b = abs(x - c), abs(z - c)
            r = max(a, b, (a + b) * .72)
            if r > 5.05:
                continue
            v.boite(x, -1, z, x, 0, z, "stone_bricks" if r > 3.9 else "cobblestone")
            v.boite(x, 1, z, x, 6, z, "air")
            if 2.9 < r <= 3.9:
                v.pose(x, 1, z, "stone_bricks" if (x + z) % 5 else "mossy_stone_bricks")
            elif r <= 2.9:
                v.pose(x, 1, z, "water" if r > .9 else "stone_bricks")
            elif alea.random() < .3:
                v.pose(x, 0, z, "mossy_stone_bricks")
    v.boite(c, 1, c, c, 3, c, "chiseled_stone_bricks"); v.pose(c, 4, c, "stone_brick_wall"); v.pose(c, 5, c, "stone_brick_slab")
    for f, (dx, dz) in VEC.items():
        v.pose(c + dx, 1, c + dz, "stone_brick_wall"); v.pose(c + dx, 2, c + dz, st("stone_brick_stairs", OPP[f], "top"))
    v.entree(5, 10, "south", 1)


# ------------------------------------------------------------------------------------------------ grand sapin mort tombé en travers d'une rue
REGLAGES["sapin_tombe"] = (0, [])


@maison("sapin_tombe", "petit", (31, 10, 13), niveau=1, zones=ZM + ("belcourt",), cave=2, note="grand sapin mort, déraciné et tombé en travers de la chaussée : tronc qu'on enjambe, chicots de branches")
def sapin_tombe(v, alea, o):
    zc = 6
    for y in range(-1, 7):                                               # souche arrachée, dressée
        for z in range(1, 12):
            r = ((y - 2) ** 2 + (z - zc) ** 2) ** .5
            if r < 3.7 + .5 * alea.random():
                v.pose(2, y, z, "rooted_dirt" if r < 2.4 else "mangrove_roots" if alea.random() < .55 else "coarse_dirt")
                if r < 1.6:
                    v.pose(3, y, z, "spruce_wood")
                elif r > 2.6 and alea.random() < .3:
                    v.pose(1, y, z, "mangrove_roots")
    for x in range(3, 30):                                               # tronc qui s'affine et repose sur le sol
        if x < 11:
            v.boite(x, 1, zc, x, 2, zc + 1, "spruce_log[axis=x]")
        elif x < 21:
            v.boite(x, 1, zc, x, 1, zc + 1, "spruce_log[axis=x]")
        else:
            v.pose(x, 1, zc, "spruce_log[axis=x]")
    for x in range(13, 30, 2):                                           # chicots de branches, plus courts vers la cime ; sans une feuille
        n = max(1, int((31 - x) / 5))
        c = int(alea.integers(4))
        if c == 0:
            v.boite(x, 2, zc, x, 1 + n, zc, "spruce_fence")
        elif c == 1:
            v.boite(x, 1, zc + 2 if x < 21 else zc + 1, x, 1, (zc + 1 if x < 21 else zc) + n, "spruce_log[axis=z]")
        elif c == 2:
            v.boite(x, 1, zc - n, x, 1, zc - 1, "spruce_log[axis=z]")
        else:
            v.pose(x, 2, zc, "spruce_log[axis=y]"); v.boite(x, 3, zc, x, 1 + n, zc, "spruce_fence") if n > 1 else None
    for x in (0, 1):
        for z in range(3, 10):
            v.pose(x, 0, z, "coarse_dirt")
    v.entree(15, 11, "south", 1)
    v.notes["sol"] = "pilotis"
