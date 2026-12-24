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
    toit = choix(alea, o, "toit", [BRUN, ARGENT, TOLE])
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
    v.boite(22, 1, 14, 24, 5, 15, "gray_concrete"); v.boite(22, 1, 14, 24, 1, 15, "polished_deepslate"); v.boite(22, 5, 12, 24, 6, 13, "gray_concrete"); v.boite(23, 1, 12, 23, 4, 12, "iron_bars"); v.pose(22, 5, 11, "yellow_concrete"); v.pose(24, 5, 11, "yellow_concrete")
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
    v.boite(0, 8, 8, 8, 8, 21, "spruce_planks") if False else None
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
    v.boite(38, 4, 1, 40, 9, 3, "d:tole_grise"); v.pose(39, 3, 2, "hopper[facing=down]") if False else v.pose(39, 3, 2, "d:tole_grise"); v.boite(38, 10, 1, 40, 10, 3, sl("d:tole_grise_dalle"))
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
    v.conteneur(19, -4, 9, "t3_coffre_chasse", "south"); v.conteneur(28, -4, 9, "t4_caisse_fusils" if False else "t3_sac_chasse", "west")
    v.pose(27, -1, 13, "d:lampe_urgence") if False else None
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
    mur, base, bois, tuile = "d:bardage_gris", "d:pierre_seche", "stripped_dark_oak_log", ARGENT if o.get("claire") else ARDOISE
    tuile = choix(alea, o, "toit", [ARDOISE, BRUN, ARGENT])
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
    for k in range(9):                                                   # flèche en pavillon, de plus en plus raide
        a = [4, 3, 3, 2, 2, 1, 1, 1, 0][k]
        y = 18 + k * 1 + (1 if k > 2 else 0) + (1 if k > 4 else 0) + (1 if k > 6 else 0)
        for x in range(11 - a, 12 + a):
            for z in range(27 - a, 28 + a):
                if max(abs(x - 11), abs(z - 27)) == a or k == 0 and max(abs(x - 11), abs(z - 27)) >= 3:
                    f = "south" if z == 27 - a and abs(x - 11) <= a else "north" if z == 27 + a else "east" if x == 11 - a else "west"
                    v.pose(x, y, z, tuile.p if a < 3 or k in (2,) else st(tuile.e, f))
                    if k in (2, 4, 6) or a == 0:
                        v.pose(x, y + 1, z, tuile.p if a else "dark_oak_fence")
    v.pose(11, 31, 27, "dark_oak_fence"); v.pose(11, 32, 27, "dark_oak_fence"); v.pose(10, 31, 27, "dark_oak_fence"); v.pose(12, 31, 27, "dark_oak_fence")
    v.vide(9, 14, 25, 13, 17, 29)
    v.pose(11, 17, 27, "dark_oak_planks"); v.boite(9, 17, 27, 13, 17, 27, bois + "[axis=x]"); v.pose(11, 16, 27, "bell[attachment=ceiling,facing=north]")
    # escalier du clocher : échelle de meunier en trois volées
    v.volee(13, 1, 28, "north", 4, "spruce_stairs", 1); v.vide(13, 5, 25, 13, 5, 28)
    v.pose(13, 5, 25, "spruce_planks") if False else None
    for y in range(6, 14):
        v.pose(9, y, 26, "ladder[facing=east]")
    v.pose(9, 13, 26, "ladder[facing=east]")
    v.boite(12, 6, 26, 12, 6, 28, "spruce_fence")
    # porche : perron, deux poteaux, auvent
    v.boite(8, 0, 31, 14, 0, 32, "stone_bricks"); v.boite(9, 0, 33, 13, 0, 33, "stone_brick_slab[type=bottom]")
    v.vide(10, 1, 30, 11, 2, 30); v.porte_double(10, 1, 30, "d:porte_cloutee_sombre", "south") if False else v.porte(11, 1, 30, "d:porte_cloutee_sombre", "south")
    v.pose(10, 1, 30, base); v.pose(10, 2, 30, mur)
    for x in (9, 13):
        v.boite(x, 1, 32, x, 3, 32, bois + "[axis=y]")
    toit2(v, 9, 31, 13, 32, 5, tuile, "z", deb=1, debp=1, pignon=mur, bas=False) if False else None
    for x in range(8, 15):
        k = 3 - abs(x - 11)
        for z in (31, 32, 33):
            v.pose(x, 4 + max(0, k - 0) // 1 if k > 0 else 4, z, st(tuile.e, "east" if x < 11 else "west") if x != 11 else sl(tuile.d)) if v.dedans(x, 4 + max(0, k), z) else None
    # ---- mobilier : bancs, allée, chœur, sacristie de fortune
    for z in (13, 15, 17, 19, 21):
        for x in (8, 13):
            if (x, z) in ((13, 17),):
                continue
            v.meuble(x + 1 if False else x, 1, z, "banc_eglise", "north")
    v.meuble(9, 1, 4, "table_rustique", "south") if False else None
    v.boite(10, 1, 4, 12, 1, 4, "chiseled_stone_bricks"); v.boite(10, 2, 4, 12, 2, 4, "white_carpet") if False else None
    for x in (9, 13):
        v.meuble(x, 1, 4, "bougeoir", "south")
    v.pose(11, 2, 4, "lantern") if False else None
    v.boite(9, 1, 3, 13, 1, 3, "spruce_planks") if False else None
    # campement de réfugiés dans la nef : lits de camp, poêle, provisions, barricade d'une fenêtre
    v.conteneur(5, 1, 11, "t2_valises_anciennes", "east"); v.conteneur(5, 1, 20, "nourriture2_etagere_conserves_penchee", "east") if False else None
    v.meuble(16, 1, 11, "matelas", "west") if "heraliz_decors:matelas" in B.DEFS else v.pose(16, 1, 11, "c:matelas[facing=west]" if "facing" in B.DEFS["heralizcasino:matelas"]["p"] else "c:matelas")
    v.conteneur(17, 1, 13, "t1_tas_vetements", "west"); v.conteneur(17, 1, 21, "t2_sac_randonnee", "west"); v.conteneur(5, 1, 17, "t1_cartons_eventres", "east"); v.conteneur(5, 1, 14, "nourriture2_loot_nourriture_4", "east")
    v.conteneur(17, 1, 18, "soins2_cartons_medicaux_eventres", "west"); v.conteneur(8, 1, 6, "t1_armoire_chambre", "east") if False else v.conteneur(7, 1, 7, "t1_bibliotheque_haute", "east")
    v.conteneur(15, 1, 7, "t2_malle", "west"); v.conteneur(15, 1, 4, "t2_trousse_secours", "west"); v.conteneur(7, 1, 4, "t2_classeur_ouvert", "east")
    v.conteneur(10, 6, 28, "t3_sac_carabine", "north"); v.conteneur(12, 14, 25, "t3_coffre_chasse", "south")
    v.pose(11, 7, 16, "air"); lampes(v, [(11, 7, 12), (11, 7, 20), (11, 7, 16)], "d:lustre_oriental" if False else "lantern[hanging=true]")
    v.pose(11, 4, 27, "lantern[hanging=true]")
    v.entree(11, 31, "south", 1)
    v.porte(16, 1, 4, "dark_oak_door", "east"); v.entree(17, 4, "east", 1, False)
    v.boite(17, 0, 3, 18, 0, 5, "stone_bricks")
    fondations(v)
    vieillir(v, vitres=2)
