"""Petits compléments de jardin : cabanon, serre, appentis à bois, tonnelle, niche, potager, garage séparé, coin barbecue, jeux."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from registre import batiment  # noqa: E402
from _maisons import *  # noqa: E402,F401,F403

ZJ = ("clairval", "valmont", "tcherno", "port", "marbois", "belcourt")


@maison("jardin_cabanon", "petit", (8, 7, 8), niveau=1, zones=ZJ, cave=2, note="cabanon à outils")
def jardin_cabanon(v, alea, o):
    mur, toit = choix(alea, o, "palette", [("d:bardage_gris", TUILE_GRISE), ("d:bardage_blanc", ARDOISE), ("spruce_planks", ARGENT), ("spruce_planks", BRUN)])
    v.piece(1, 0, 1, 6, 3, 6, mur=mur, sol="spruce_planks")
    v.murs(1, 0, 1, 6, 0, 6, "d:pierre_seche"); v.vide(2, 3, 2, 5, 3, 5)
    toit_doux(v, 1, 1, 6, 6, 3, toit, "z", pignon=mur, bas=3)
    v.porte(3, 1, 6, "d:porte_grange", "south"); v.pose(6, 2, 3, "glass_pane"); v.pose(6, 2, 4, "glass_pane")
    for x, z, n, f in choix(alea, o, "contenu", [((2, 2, "t2_outils_jardin", "south"), (5, 2, "t1_pots_peinture", "south"), (5, 5, "t2_tondeuse", "west")), ((2, 2, "t2_etabli", "south"), (5, 4, "t2_caisse_outils", "west"), (2, 5, "t2_seau", "east")),
                                                   ((4, 2, "t2_etabli", "south"), (2, 2, "t2_outils_jardin", "south"), (2, 4, "t1_jerricans", "east"))]):
        v.conteneur(x, 1, z, n, f)
    v.pose(3, 0, 7, "stone_bricks"); v.entree(3, 7, "south", 1)
    fondations(v)
    vieillir(v, vitres=1, papiers=0, toiles=2)


@maison("jardin_serre", "petit", (9, 7, 11), niveau=1, zones=ZJ, cave=2, note="serre de jardin, plants montés en graine")
def jardin_serre(v, alea, o):
    X0, X1, Z0, Z1 = 1, 7, 1, 9
    verre, vitre = "light_gray_stained_glass", "light_gray_stained_glass_pane"
    v.vide(X0, 1, Z0, X1, 5, Z1); v.boite(X0, 0, Z0, X1, 0, Z1, "gravel"); v.murs(X0, 0, Z0, X1, 1, Z1, "gray_terracotta")
    v.murs(X0, 2, Z0, X1, 3, Z1, vitre)
    for x in (X0, X1):
        for z in (Z0, Z1):
            v.boite(x, 2, z, x, 3, z, "spruce_fence")
    for z in range(Z0, Z1 + 1):                                          # verrière à deux pans : fermes en bois aux bouts et au milieu, faîtage continu
        ferme = z in (Z0, 5, Z1)
        for x in range(X0, X1 + 1):
            k = min(x - X0, X1 - x)
            y = 4 + k // 2 if k < 3 else 5
            if k == 3:
                v.pose(x, 5, z, "spruce_planks")
            elif ferme:
                v.pose(x, y, z, sl("spruce_slab", "top" if k % 2 else "bottom"))
            elif k == 0:
                v.pose(x, y, z, sl("spruce_slab"))
            else:
                v.pose(x, y, z, verre)
    for z in (Z0, Z1):
        v.boite(X0 + 2, 4, z, X1 - 2, 4, z, vitre)
    v.vide(4, 1, Z1, 4, 2, Z1); v.porte(4, 1, Z1, "birch_door", "south")
    for z in range(2, 9):
        for x in (2, 6):
            v.pose(x, 0, z, "farmland[moisture=7]")
            if alea.random() < .8:
                v.pose(x, 1, z, ("wheat[age=%d]", "carrots[age=%d]", "potatoes[age=%d]")[z % 3] % int(alea.integers(4, 8)))
    v.conteneur(4, 1, 2, "t2_caisse_ferme", "south")
    v.pose(4, 0, 10, "stone_bricks"); v.entree(4, 10, "south", 1)
    fondations(v)
    vieillir(v, vitres=2, papiers=0, toiles=1)


@maison("jardin_bois", "petit", (9, 6, 5), niveau=1, zones=ZJ, cave=2, note="appentis à bois de chauffage")
def jardin_bois(v, alea, o):
    toit = choix(alea, o, "toit", [BRUN, TOLE, ARGENT])
    v.boite(1, 0, 1, 7, 0, 3, "coarse_dirt"); v.vide(1, 1, 1, 7, 4, 3)
    v.boite(1, 1, 1, 7, 3, 1, "spruce_planks")
    for x in (1, 7):
        v.boite(x, 1, 3, x, 2, 3, "spruce_log[axis=y]"); v.boite(x, 1, 2, x, 2, 2, "spruce_planks")
    for x in range(0, 9):
        for z, y, t in ((0, 4, "bottom"), (1, 4, "bottom"), (2, 3, "top"), (3, 3, "bottom"), (4, 2, "top")):
            v.pose(x, y, z, sl(toit.d, t))
    buches(v, 2, 1, 2, 5, 2, 2, "spruce_log", "z")
    v.conteneur(6, 1, 2, "t2_caisse_outils", "south")
    v.boite(1, 0, 4, 7, 0, 4, "coarse_dirt"); v.entree(5, 4, "south", 1)
    fondations(v)


@maison("jardin_tonnelle", "petit", (9, 7, 9), niveau=1, zones=ZJ, cave=2, note="tonnelle couverte de vigne, table et bancs")
def jardin_tonnelle(v, alea, o):
    b = choix(alea, o, "bois", ["dark_oak", "spruce"])
    v.boite(1, 0, 1, 7, 0, 7, "stone_bricks" if alea.random() < .5 else "smooth_stone")
    v.vide(1, 1, 1, 7, 5, 7)
    for x in (1, 7):
        for z in (1, 7):
            v.boite(x, 1, z, x, 3, z, b + "_fence")
    for z in (1, 7):
        v.boite(0, 4, z, 8, 4, z, b + "_log[axis=x]")
    for x in (1, 3, 5, 7):
        v.boite(x, 5, 0, x, 5, 8, sl(b + "_slab"))
    for x in range(1, 8):                                                # lattes et tapis de verdure posé dessus, lianes sur les côtés : pas de cubes de feuilles
        for z in range(1, 8):
            if v.lire(x, 5, z) == 1 and x % 2 == 0:
                v.pose(x, 5, z, b + "_trapdoor[half=bottom,open=false,facing=north]")
    for x in (0, 8):
        for z in range(1, 8):
            if alea.random() < .6:
                for y in range(4, 4 - int(alea.integers(1, 4)), -1):
                    if v.lire(x, y, z) == 0 and v.dedans(x, y, z):
                        v.pose(x, y, z, "vine[%s=true]" % ("east" if x == 0 else "west")) if v.lire(1 if x == 0 else 7, y, z) > 1 else None
    v.pose(4, 1, 4, "d:table_rustique[facing=south]"); v.pose(3, 1, 4, "d:chaise_paillee[facing=east]"); v.pose(5, 1, 4, "d:chaise_paillee[facing=west]"); v.pose(4, 1, 2, "d:banc_parc[facing=south]")
    v.conteneur(6, 1, 2, "t2_glaciere", "south"); v.pose(4, 4, 4, "d:lanterne_fer[pose=plafond]") if v.lire(4, 5, 4) > 1 else None
    v.boite(3, 0, 8, 5, 0, 8, "stone_bricks"); v.entree(4, 8, "south", 1)


@maison("jardin_potager", "petit", (12, 3, 10), niveau=1, zones=ZJ, cave=2, note="potager clôturé : rangs de légumes, épouvantail, compost, tonneau")
def jardin_potager(v, alea, o):
    v.boite(0, 0, 0, 11, 0, 8, "coarse_dirt")
    for z in (2, 3, 5, 6):
        for x in range(2, 10):
            v.pose(x, 0, z, "farmland[moisture=7]")
            if alea.random() < .72:
                v.pose(x, 1, z, ("carrots[age=%d]", "potatoes[age=%d]", "wheat[age=%d]", "beetroots[age=%d]")[z % 4] % (int(alea.integers(1, 4)) if z % 4 == 3 else int(alea.integers(4, 8))))
    cloture(v, [(0, 0), (11, 0), (11, 8), (0, 8), (0, 0)], choix(alea, o, "cloture", ["spruce_fence", "birch_fence", "d:grillage"]), trous=((5, 8), (6, 8)))
    v.pose(1, 1, 1, "composter[level=6]"); v.conteneur(10, 1, 1, "t2_tonneau", "south"); v.conteneur(9, 1, 1, "t2_seau", "south") 
    v.pose(1, 1, 4, "spruce_fence"); v.pose(1, 2, 4, "hay_block[axis=y]")
    v.boite(5, 0, 9, 6, 0, 9, "coarse_dirt"); v.entree(5, 9, "south", 1)


@maison("jardin_niche", "petit", (5, 4, 6), niveau=1, zones=ZJ, cave=2, note="niche, gamelle et chaîne")
def jardin_niche(v, alea, o):
    v.boite(1, 0, 1, 3, 0, 4, "coarse_dirt")
    v.meuble(2, 1, 2, "niche_chien", "south"); v.pose(3, 1, 3, "flower_pot"); v.conteneur(1, 1, 3, "t1_sacs_courses", "south") if alea.random() < .5 else None
    v.pose(2, 0, 5, "coarse_dirt"); v.entree(2, 5, "south", 1)


@maison("jardin_garage", "petit", (11, 9, 13), niveau=1, zones=ZJ, cave=3, note="garage séparé, une voiture, établi, porte de côté")
def jardin_garage(v, alea, o):
    mur, toit = choix(alea, o, "palette", [("white_concrete", TUILE_GRISE), ("d:brique_claire", TOLE), ("d:enduit_gris", TUILE_BRUNE), ("gray_terracotta", ARDOISE)])
    X0, X1, Z0, Z1 = 1, 9, 1, 11
    v.piece(X0, 0, Z0, X1, 4, Z1, mur=mur, sol="smooth_stone"); v.murs(X0, 0, Z0, X1, 0, Z1, "stone_bricks"); v.murs(X0, 4, Z0, X1, 4, Z1, mur); v.vide(2, 4, 2, 8, 4, 10)
    toit_doux(v, X0, Z0, X1, Z1, 5, toit, "z", pignon=mur, bas=5)
    v.vide(3, 1, Z1, 7, 3, Z1); v.boite(3, 0, Z1, 7, 0, Z1 + 1, "smooth_stone"); v.boite(2, 4, Z1, 8, 4, Z1, "smooth_stone")
    if alea.random() < .5:                                               # rideau à moitié baissé
        v.boite(3, 3, Z1, 7, 3, Z1, "d:tole_grise")
    v.porte(X1, 1, 3, "dark_oak_door", "east"); v.boite(X0, 2, 4, X0, 2, 6, "glass_pane"); v.boite(X0, 3, 4, X0, 3, 6, "glass_pane"); v.boite(4, 2, Z0, 6, 3, Z0, "glass_pane")
    if alea.random() < .75:
        v.conteneur(5, 1, 7, choix(alea, o, "voiture", ["vehicules_voiture_civile_1_jaune", "vehicules_voiture_civile_1_rouge", "vehicules_moto"]), "south")
    for x, z, n, f in ((2, 2, "t2_etabli", "south"), (4, 2, "t1_etagere_garage", "south"), (7, 2, "t1_pneus", "south"), (8, 9, "t1_pots_peinture", "west")):
        v.conteneur(x, 1, z, n, f)
    v.pose(5, 4, 6, "d:lampe_suspendue") if v.lire(5, 5, 6) > 1 else None
    v.entree(5, 12, "south", 1); v.entree(10, 3, "east", 1, False); v.pose(10, 0, 3, "stone_bricks")
    fondations(v)
    vieillir(v, vitres=1, papiers=0, toiles=3)


@maison("jardin_barbecue", "petit", (9, 4, 8), niveau=1, zones=ZJ, cave=2, note="terrasse de dalles : barbecue, parasol fermé, transats")
def jardin_barbecue(v, alea, o):
    m = v.taches((7, 9), .85, 2.4)
    for z in range(7):
        for x in range(9):
            if m[z, x] or 1 < x < 7 and 0 < z < 6:
                v.pose(x, 0, z, "smooth_stone")
    v.meuble(2, 1, 1, "barbecue", "south"); v.meuble(4, 1, 3, "table_cuisine", "south"); v.meuble(3, 1, 3, "chaise_bois", "east"); v.meuble(6, 1, 3, "chaise_bois", "west"); v.meuble(5, 1, 4, "chaise_bois_renversee", "north")
    v.meuble(7, 1, 1, "parasol", "south"); v.meuble(2, 1, 5, "transat", "south"); v.conteneur(6, 1, 5, "t2_glaciere", "west"); v.conteneur(4, 1, 1, "t2_caisse_bouteilles", "south")
    v.boite(4, 0, 6, 5, 0, 7, "smooth_stone"); v.entree(4, 7, "south", 1)


@maison("jardin_jeux", "petit", (12, 5, 10), niveau=1, zones=ZJ, cave=2, note="jeux d'enfants rouillés : balançoire, toboggan, tourniquet, bac à sable")
def jardin_jeux(v, alea, o):
    v.boite(7, 0, 5, 10, 0, 8, "d:sable_tasse")
    v.meuble(1, 1, 2, "balancoire", "south"); v.meuble(6, 1, 2, "toboggan", "south"); v.meuble(2, 1, 6, "tourniquet", "south"); v.conteneur(9, 1, 6, "t1_coffre_jouets", "south"); v.meuble(10, 1, 2, "banc_parc", "west")
    v.boite(4, 0, 8, 5, 0, 9, "gravel"); v.entree(4, 9, "south", 1)
