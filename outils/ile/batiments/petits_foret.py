"""Petits lieux des bois : cabanes de chasseur, affût, postes, bivouacs, cabane dans un arbre, planques."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from registre import batiment  # noqa: E402
from _petits import *  # noqa: E402,F401,F403

F = ("foret",)


@batiment("petit_cabane_rondins", "petit", (16, 12, 14), niveau=2, zones=F, cave=5, note="cabane de chasseur en rondins, auvent, cheminée de pierre, cave à gibier sous une trappe")
def petit_cabane_rondins(v, alea, o):
    bois = choix(v, o, "bois", ["oak_log", "mangrove_log", "oak_log"])
    toit = choix(v, o, "toit", ["acacia", "spruce", "dark_oak"])
    x0, x1, z0, z1 = 4, 11, 3, 8
    tache(v, 8, 11, 6, 2.6, [("dirt", .6), ("podzol", 1)])
    chemin(v, [(7, 10), (7.4, 12), (6.6, 14)], "dirt", 1.5)
    # cave à gibier
    v.piece(4, -4, 4, 9, 0, 8, mur="granite", sol="coarse_dirt")
    for y in range(-3, 0):
        v.pose(5, y, 7, "ladder[facing=east]")
    # sol, murs, charpente
    v.boite(x0, 0, z0, x1, 0, z1, "spruce_planks")
    v.pose(5, 0, 7, tr("spruce_trapdoor", "east", False, "top"))
    v.vide(x0, 1, z0, x1, 6, z1)
    rondins(v, x0, 1, z0, x1, 4, z1, bois)
    v.toit_pentes(x0, z0, x1, z1, 4, toit + "_stairs", "x", pignon=avec(bois, axis="z"))
    for x in (6, 9):
        v.boite(x, 4, 4, x, 4, 7, "stripped_spruce_log[axis=z]")
    # auvent sur poteaux d'écorce
    v.boite(3, 0, 9, 12, 0, 11, "spruce_planks")
    for x in range(3, 13):
        v.pose(x, 3, 10, sl(toit + "_slab", "top")); v.pose(x, 3, 11, sl(toit + "_slab"))
    for x in (3, 6, 9, 12):
        v.boite(x, 1, 11, x, 2, 11, ECORCE["oak"])
    v.boite(10, 1, 11, 11, 1, 11, "spruce_fence"); v.boite(4, 1, 11, 5, 1, 11, "spruce_fence")
    v.porte(7, 1, 8, "dark_oak_door", "south", ouverte=chance(v, None, "", .5))
    v.entree(7, 12)
    fenetre(v, 10, 2, 8, "south", 2, 1, volet="spruce_trapdoor")
    fenetre(v, 6, 2, 3, "north", 2, 1, volet="spruce_trapdoor")
    # cheminée et foyer
    v.boite(12, 0, 4, 12, 3, 6, "granite"); v.pose(12, 4, 4, st("granite_stairs", "south")); v.pose(12, 4, 6, st("granite_stairs", "north"))
    v.boite(12, 4, 5, 12, 8, 5, "granite"); v.pose(12, 9, 5, "granite_wall")
    v.boite(11, 1, 4, 11, 3, 6, "granite"); v.pose(11, 1, 5, "campfire[lit=false,facing=west]"); v.pose(11, 2, 5, "air"); v.pose(11, 0, 5, "granite")
    v.pose(10, 0, 5, "granite")
    # dedans : une pièce, tout contre les murs
    v.meuble(5, 1, 5, "lit_superpose_bois", "south")
    v.conteneur(6, 1, 4, "t2_coffre_bois", "south")
    v.conteneur(8, 1, 4, "t3_ratelier_chasse", "south")
    v.conteneur(9, 1, 4, "t2_etagere_conserves", "south")
    v.pose(10, 1, 4, "barrel[facing=up]")
    v.meuble(10, 1, 7, "table_cuisine", "north"); v.meuble(9, 1, 6, "chaise_bois", "south")
    v.meuble(8, 1, 7, "chaise_bois_renversee", "west") if chance(v, None, "", .5) else None
    for x, z in ((7, 5), (8, 5), (7, 6), (8, 6), (6, 6)):
        v.pose(x, 1, z, "brown_carpet")
    v.pose(6, 3, 5, "lantern[hanging=true]"); v.pose(9, 3, 6, "lantern[hanging=true]")
    v.conteneur(8, -3, 7, "t3_glaciere_gibier", "west")
    v.pose(8, -3, 5, "d:lanterne_fer[pose=sol,facing=west]")
    # dehors : bûches sous le pignon, billot, tonneau d'eau
    buches(v, 3, 1, 4, 4, 3, "west", "oak_log")
    v.pose(2, 1, 9, "oak_log"); v.pose(1, 1, 10, "oak_log[axis=x]")
    v.conteneur(13, 1, 8, "t2_tonneau", "south")
    v.meuble(10, 1, 9, "banc_parc", "south") if False else v.pose(5, 1, 9, "d:chaise_paillee[facing=south]")
    surprise(v, o, [(7, -3, 5, "t4_caisse_munitions_bois", "south"), (6, -3, 5, "t5_caisse_optiques", "south"), (8, -3, 6, "t4_caisse_rangers", "west")], 2)
    fondations(v, "granite")
    herbes(v, 9, ("fern", "grass", "fern"), contre=True)


@batiment("petit_cabane_talus", "petit", (17, 10, 14), niveau=2, zones=F, cave=3, note="cabane de trappeur enterrée sous un toit d'herbe, sortie de secours derrière la butte")
def petit_cabane_talus(v, alea, o):
    v.notes["sol"] = "enterre"
    n = champ(v, ech=4.5)
    H = np.zeros((v.p, v.l), int)
    for z in range(v.p):
        for x in range(v.l):
            d = ((abs(x - 8) / 8.6) ** 2.6 + (abs(z - 5.0) / (6.2 if z < 5 else 5.2)) ** 2.6)
            H[z, x] = int(round(max(0, 5.4 * max(0, 1 - d) ** .55 + n[z, x] * .55))) if z <= 8 else 0
    H[3:9, 5:12] = np.maximum(H[3:9, 5:12], 5)
    for z in range(v.p):
        for x in range(v.l):
            k = H[z, x]
            if k:
                v.boite(x, -1, z, x, k - 1, z, "dirt"); v.pose(x, k, z, "grass_block")
    # la pièce
    v.boite(5, 0, 3, 11, 0, 8, "spruce_planks")
    v.boite(5, 1, 3, 11, 3, 8, "granite"); v.vide(6, 1, 4, 10, 3, 7)
    v.boite(5, 4, 3, 11, 4, 8, "oak_log[axis=x]")
    # façade de planches grises entre deux ailes de pierre
    v.boite(5, 1, 8, 11, 3, 8, "gold_block")
    for x in (5, 11):
        v.boite(x, 1, 8, x, 3, 8, "oak_log")
    v.boite(4, 4, 9, 12, 4, 9, "oak_log[axis=x]")
    for x in (4, 12):
        v.boite(x, 1, 9, x, 3, 9, ECORCE["oak"])
    v.porte(7, 1, 8, "d:porte_cloutee_sombre", "south")
    v.entree(7, 9)
    fenetre(v, 10, 2, 8, "south", 2, 1)
    for x, h in ((4, 3), (3, 3), (2, 2), (1, 1), (12, 3), (13, 3), (14, 2), (15, 1)):
        v.boite(x, 0, 8, x, h, 8, "granite")
        for q in range(h + 1, 6):
            if x not in (4, 12) and v.lire(x, q, 8) > 1:
                v.pose(x, q, 8, 0)
        if x in (2, 1, 14, 15):
            v.pose(x, h + 1, 8, sl("granite_slab"))
    # tuyau de poêle
    v.pose(10, 0, 4, "granite"); v.pose(10, 1, 4, "d:poele_a_bois_arctique[facing=south]"); v.pose(10, 3, 4, "polished_deepslate_wall")
    v.boite(10, 4, 4, 10, 6, 4, "polished_deepslate_wall"); v.pose(10, 7, 4, tr("iron_trapdoor", "north"))
    # sortie derrière : boyau étayé qui débouche dans un buisson
    v.vide(6, 1, 0, 6, 2, 3)
    for z in (0, 2):
        for y in (1, 2):
            pass
    v.boite(5, 0, 0, 7, 0, 2, "packed_mud")
    for z in range(0, 3):
        for x in (5, 7):
            v.boite(x, 1, z, x, 2, z, "granite") if H[z, x] else None
        if H[z, 6] >= 2 or z:
            v.pose(6, 3, z, "oak_log[axis=x]")
    # dedans
    v.meuble(9, 1, 4, "lit_simple", "west") if False else v.meuble(8, 1, 4, "d:lit_camp_militaire", "south")
    v.pose(6, 1, 7, "d:table_rustique"); v.pose(6, 1, 6, "d:chaise_paillee[facing=south]"); 
    v.conteneur(9, 1, 7, "t3_caisse_pieges", "north"); v.conteneur(10, 1, 7, "t2_etagere_conserves", "north")
    v.conteneur(10, 1, 6, "t2_materiel_camping", "west")
    v.pose(8, 3, 6, "lantern[hanging=true]")
    v.pose(7, 1, 5, "brown_carpet"); v.pose(8, 1, 5, "brown_carpet"); v.pose(8, 1, 6, "brown_carpet")
    surprise(v, o, [(6, 1, 4, "t4_sac_a_dos", "east"), (6, 1, 4, "t3_housse_fusil", "east")], 1)
    # dehors
    tache(v, 8, 11, 5.5, 2.2, [("dirt", .6), ("podzol", 1)])
    chemin(v, [(7, 9), (7.5, 11), (9, 14)], "dirt", 1.4)
    buches(v, 14, 1, 9, 3, 2, "south") if False else buches(v, 13, 1, 10, 2, 2, "west")
    v.conteneur(3, 1, 10, "t3_sacs_appats", "south"); v.pose(2, 1, 11, "oak_log")
    for x, z in ((6, 6), (9, 3), (4, 5), (12, 6), (8, 7), (3, 4)):
        plante(v, x, z, "grass" if x % 2 else "fern", H[z, x] + 1)
    buisson(v, 6, 0, 1.4, 1, "oak_leaves") if False else None
    herbes(v, 8, ("fern", "grass"), (0, 9, 16, 13))


@batiment("petit_affut_perche", "petit", (9, 14, 9), niveau=2, zones=F, note="affût de chasse perché sur quatre troncs, échelle, appâts au pied")
def petit_affut_perche(v, alea, o):
    v.notes["sol"] = "pilotis"
    h = choix(v, o, "h", [5, 6, 7])
    tole = choix(v, o, "tole", ["spruce_slab", "acacia_slab"])
    e = ECORCE[choix(v, o, "bois", ["oak", "spruce"])]
    for x in (2, 6):
        for z in (2, 6):
            v.boite(x, -0, z, x, h, z, e)
    for y in range(3, h, 3):                                              # ceintures
        v.boite(3, y, 6, 5, y, 6, e); v.boite(2, y, 3, 2, y, 5, e); v.boite(6, y, 3, 6, y, 5, e)
    P_ = h + 1
    v.boite(2, P_, 2, 6, P_, 6, "spruce_planks")
    v.boite(4, 1, 2, 4, h, 2, "spruce_log")
    for y in range(1, P_ + 1):
        v.pose(4, y, 1, "ladder[facing=north]")
    v.murs(2, P_ + 1, 2, 6, P_ + 1, 6, "spruce_planks"); v.vide(3, P_ + 1, 3, 5, P_ + 3, 5)
    for x in (2, 6):
        for z in (2, 6):
            v.boite(x, P_ + 1, z, x, P_ + 3, z, "spruce_log")
    v.boite(3, P_ + 2, 2, 5, P_ + 2, 2, "spruce_planks"); v.vide(4, P_ + 1, 2, 4, P_ + 2, 2)
    for x in range(1, 8):
        for z in range(1, 8):
            k = 7 - z
            v.pose(x, P_ + 3 + ((k + 3) // 4), z, sl(tole, "bottom")) if False else None
    appentis(v, 1, 1, 7, 7, P_ + 4, tole, "north")
    for x in (3, 4, 5):                                                    # fronton sous la pente
        v.pose(x, P_ + 3, 2, "spruce_planks")
    for z in range(2, 7):
        k = (z - 1) >> 1
        for x in (2, 6):
            for y in range(P_ + 3, P_ + 4 + k):
                if v.lire(x, y, z) < 2 and y > P_ + 3 or v.lire(x, y, z) < 2 and z in (2,):
                    v.pose(x, y, z, "spruce_planks")
    for x in (3, 4, 5):
        for y in range(P_ + 4, P_ + 6):
            if v.lire(x, y, 6) < 2:
                v.pose(x, y, 6, "spruce_planks")
    v.meuble(4, P_ + 1, 4, "chaise_bois", "south")
    v.conteneur(5, P_ + 1, 3, "t2_sac_randonnee", "west")
    v.pose(3, P_ + 1, 5, "d:lanterne_fer[pose=sol,facing=east]")
    surprise(v, o, [(5, P_ + 1, 5, "t3_sac_carabine", "north"), (3, P_ + 1, 3, "t4_caisse_lampes", "east"), (5, P_ + 1, 5, "t5_caisse_optiques", "north")], 1, .75)
    # au pied : appâts, pierre à sel sur une souche, traces
    tache(v, 4, 7, 2.6, 1.4, [("dirt", .7), ("podzol", 1)])
    chemin(v, [(4, 1), (2.5, 0), (0, 1)], "dirt", 1.2)
    v.conteneur(5, 1, 5, "t3_sacs_appats", "south")
    v.pose(1, 1, 8, "spruce_log"); v.pose(1, 2, 8, sl("diorite_slab")) if False else None
    v.entree(4, 0, "north")
    herbes(v, 8, ("fern", "grass", "fern"))


@batiment("petit_poste_observation", "petit", (13, 7, 12), niveau=4, zones=F + ("sommet",), cave=3, note="poste d'observation militaire creusé, sacs de sable et filet de camouflage")
def petit_poste_observation(v, alea, o):
    cx, cz = 6, 6
    # fosse d'un bloc, bordée de sacs
    for z in range(v.p):
        for x in range(v.l):
            d = max(abs(x - cx) + .45 * abs(z - cz), abs(z - cz) + .45 * abs(x - cx))
            if d <= 3.3:
                v.pose(x, -1, z, "packed_mud"); v.vide(x, 0, z, x, 4, z)
            elif d <= 4.5:
                v.pose(x, -1, z, "dirt"); v.pose(x, 0, z, "c:sacs_sable")
                if not (z < 3 and 5 <= x <= 7):
                    v.pose(x, 1, z, "c:sacs_sable")
    # chicane d'entrée au nord : deux marches
    v.vide(5, 0, 1, 6, 3, 3); v.boite(5, -1, 1, 6, -1, 3, "packed_mud")
    for x in (5, 6):
        v.pose(x, 0, 1, st("spruce_stairs", "north"))
    for x in (4, 7):
        for z in (1, 2):
            v.pose(x, 0, z, "c:sacs_sable")
    v.pose(4, 1, 2, "c:sacs_sable"); v.pose(7, 1, 2, "c:sacs_sable")
    # créneau d'observation au sud
    v.pose(6, 1, 10, "air") if v.dedans(6, 1, 10) else None
    for x in (5, 6, 7):
        for z in (9, 10):
            if v.lire(x, 1, z) > 1:
                v.pose(x, 1, z, sl("spruce_slab") if False else "air")
    # filet tendu sur des perches
    for x, z in ((3, 4), (9, 4), (3, 8), (9, 8)):
        q = 1 if v.lire(x, 1, z) < 2 else 2
        v.boite(x, 0 if v.lire(x, 0, z) < 2 else q, z, x, 2, z, ECORCE["spruce"])
    for x in range(2, 11):
        for z in range(3, 10):
            if alea.random() < .94 or 3 < x < 9 and 4 < z < 8:
                if v.libre(x, 2, z) or v.lire(x, 2, z) == 0:
                    v.pose(x, 2, z, "u:filet_camouflage[facing=%s]" % ["north", "east", "south", "west"][int(alea.integers(4))])
    # matériel
    v.conteneur(6, 0, 8, "t5_poste_observation", "north", forcer=False)
    v.meuble(4, 0, 6, "table_tactique", "east") if v.libre(4, 0, 6) else None
    v.conteneur(8, 0, 6, "t4_caisse_radio", "west")
    v.pose(4, 0, 4, "d:lit_camp_militaire[facing=south]")
    v.conteneur(8, 0, 5, "t4_rations", "west")
    surprise(v, o, [(8, 0, 7, "t4_caisses_munitions", "west"), (4, 0, 7, "t5_caisse_optiques", "east"), (7, 0, 4, "t4_poste_radio", "south")], 1)
    v.entree(5, 0, "north")
    tache(v, 6, 1, 3, 1.6, "coarse_dirt")
    herbes(v, 16, ("grass", "fern", "grass"))
