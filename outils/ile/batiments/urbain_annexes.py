"""Annexes des jardins : garages, abris, serre, bûcher, poulailler de jardin, appentis à vélos. Petits volumes posés dans la parcelle d'une maison."""
from registre import batiment
from blocs import avec

TOUTES = ("clairval", "tcherno", "valmont", "marbois", "belcourt", "port")
MURS = [("white_concrete", "stone_bricks", "d:tuile_grise"), ("orange_concrete", "stone_bricks", "d:tuile_brune"), ("gray_terracotta", "stone_bricks", "deepslate_tile"), ("d:enduit_gris", "stone_bricks", "d:tuile_brune"),
        ("d:bardage_gris", "stone_bricks", "d:bardeau"), ("d:pierre_seche", "stone_bricks", "d:tuile_grise")]


def _toit(m):
    return (m + "_stairs", m + "_slab") if ":" not in m else (m + "_escalier", m + "_dalle")


@batiment("urbain_garage", "petit", (8, 8, 10), niveau=1, zones=TOUTES, cave=3, note="garage de pavillon, porte relevée, établi et étagères", variantes=6)
def garage(v, al, o):
    mur, sou, toit = MURS[o.get("mur", int(al.integers(len(MURS))))]
    es, da = _toit(toit)
    v.boite(1, -3, 1, 6, -1, 8, sou)
    v.piece(1, 0, 1, 6, 4, 8, mur=mur, sol="smooth_stone")
    v.murs(1, 0, 1, 6, 0, 8, sou)
    v.murs(1, 1, 1, 6, 1, 8, sou)
    v.vide(2, 4, 2, 5, 4, 7)
    v.toit_pentes(1, 1, 6, 8, 4, es, axe="z", pignon=mur, debord=1)
    # grande porte au sud, relevée sous le linteau
    v.vide(2, 1, 8, 5, 3, 8)
    v.boite(2, 0, 8, 5, 0, 9, "smooth_stone")
    if al.random() < .55:
        for x in range(2, 6):
            v.pose(x, 3, 8, "iron_trapdoor[facing=north,half=top,open=false]")
    # petite fenêtre et porte de côté
    v.pose(1, 2, 4, "glass_pane")
    v.porte(6, 1, 3, "d:porte_atelier", face="east")
    v.entree(7, 3, "east", principale=False)
    v.entree(3, 9, "south")
    k = al.permutation(4)
    fond = ["t1_etagere_garage", "t2_etabli", "t1_pots_peinture", "t1_pneus"]
    v.conteneur(2, 1, 2, fond[k[0]] if fond[k[0]] != "t2_etabli" else "t1_etagere_garage", "south")
    v.conteneur(4, 1, 2, "t2_etabli", "south")
    if al.random() < .6:
        v.conteneur(2, 1, 5, ["t1_jerricans", "t1_pneus", "t2_caisse_outils"][int(al.integers(3))], "east")
    v.pose(3, 3, 5, "d:lampe_suspendue")
    v.usure(1, 1, 1, 6, 5, 8, "white_concrete", "d:enduit_blanc_use", .1)


@batiment("urbain_abri", "petit", (6, 6, 6), niveau=1, zones=TOUTES, cave=2, note="abri de jardin en bois", variantes=4)
def abri(v, al, o):
    bois = ["spruce_planks", "d:bardage_gris", "oak_planks", "dark_oak_planks"][int(al.integers(4))]
    es = ["d:bardeau_escalier", "spruce_stairs", "d:tole_grise_escalier"][int(al.integers(3))]
    v.boite(1, -2, 1, 4, -1, 4, "stone_bricks")
    v.piece(1, 0, 1, 4, 3, 4, mur=bois, sol="spruce_planks")
    for x, z in ((1, 1), (4, 1), (1, 4), (4, 4)):
        v.boite(x, 0, z, x, 2, z, "stripped_spruce_log[axis=y]")
    v.vide(2, 3, 2, 3, 3, 3)
    v.toit_pentes(1, 1, 4, 4, 3, es, axe="x", pignon=bois, debord=1)
    v.porte(2, 1, 4, "dark_oak_door", face="south", ouverte=al.random() < .5)
    v.pose(4, 2, 2, "glass_pane")
    v.entree(2, 5)
    v.conteneur(2, 1, 2, ["t2_outils_jardin", "t1_etagere_garage"][int(al.integers(2))], "south")
    v.conteneur(3, 1, 2, ["t2_tondeuse", "t2_caisse_outils", "t1_pots_peinture", "t2_seau"][int(al.integers(4))], "south")


@batiment("urbain_serre", "petit", (7, 6, 9), niveau=1, zones=TOUTES, cave=2, note="serre de jardin, vitres cassées, tomates folles", variantes=3)
def serre(v, al, o):
    v.boite(1, -2, 1, 5, -1, 7, "stone_bricks")
    v.piece(1, 0, 1, 5, 4, 7, mur=None, sol="gravel")
    v.murs(1, 0, 1, 5, 0, 7, "stone_bricks")
    v.murs(1, 1, 1, 5, 1, 7, "stone_bricks")
    casse = lambda: al.random() < .16  # noqa: E731
    for x in range(1, 6):
        for z in range(1, 8):
            bord = x in (1, 5) or z in (1, 7)
            if not bord:
                continue
            for y in (2, 3):
                coin = x in (1, 5) and z in (1, 7)
                v.pose(x, y, z, "iron_bars" if coin and y == 9 else "spruce_fence" if coin else "air" if casse() else "glass_pane")
    for z in range(1, 8):
        for x in (1, 2, 3, 4, 5):
            if x == 3:
                v.pose(x, 5, z, "glass" if not casse() else "air")
            elif x in (2, 4):
                v.pose(x, 4, z, "glass" if not casse() else "air")
    v.vide(3, 1, 7, 3, 2, 7)
    v.porte(3, 1, 7, "birch_door", face="south", ouverte=True)
    v.entree(3, 8)
    for z in (2, 3, 4, 5):
        v.pose(2, 0, z, "farmland[moisture=7]")
        v.pose(4, 0, z, "farmland[moisture=7]")
        if al.random() < .8:
            v.pose(2, 1, z, "carrots[age=%d]" % al.integers(3, 8))
        if al.random() < .8:
            v.pose(4, 1, z, "potatoes[age=%d]" % al.integers(3, 8))
    v.conteneur(3, 1, 2, ["t2_brouette", "t2_seau", "t2_panier"][int(al.integers(1, 3))], "south")


@batiment("urbain_bucher", "petit", (7, 5, 5), niveau=1, zones=TOUTES, cave=2, note="bûcher sous appentis", variantes=2)
def bucher(v, al, o):
    v.boite(1, -2, 1, 5, -1, 3, "stone_bricks")
    v.boite(1, 0, 1, 5, 0, 3, "gravel")
    v.vide(1, 1, 1, 5, 3, 3)
    for x in (1, 5):
        v.boite(x, 1, 3, x, 2, 3, "spruce_fence")
        v.boite(x, 1, 1, x, 3, 1, "stripped_spruce_log[axis=y]")
    v.boite(2, 1, 1, 4, 3, 1, "spruce_planks")
    for x in range(0, 7):
        v.pose(x, 4, 1, "d:bardeau_dalle[type=bottom]")
        v.pose(x, 3, 2, "d:bardeau_dalle[type=top]")
        v.pose(x, 3, 3, "d:bardeau_dalle[type=bottom]")
        v.pose(x, 3, 4, "d:bardeau_dalle[type=bottom]") if False else None
    for x in range(2, 5):
        h = 2 if x < 4 else 1
        for y in range(1, 1 + h):
            v.pose(x, y, 2, "spruce_log[axis=z]")
    v.conteneur(4, 2, 2, "t2_caisse_outils", "south") if al.random() < .3 else None
    v.entree(3, 4)
