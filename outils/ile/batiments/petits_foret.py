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
    toit = choix(v, o, "toit", ["d:bardeau", "d:chaume", "d:bardeau"])
    x0, x1, z0, z1 = 4, 11, 3, 8
    tache(v, 8, 11, 6, 2.6, [("dirt", .6), ("d:litiere", 1)])
    chemin(v, [(7, 10), (7.4, 12), (6.6, 14)], "coarse_dirt", 1.5)
    # cave à gibier
    v.piece(4, -4, 4, 9, 0, 8, mur="granite", sol="coarse_dirt")
    for y in range(-3, 0):
        v.pose(5, y, 7, "ladder[facing=east]")
    # sol, murs, charpente
    v.boite(x0, 0, z0, x1, 0, z1, "spruce_planks")
    v.pose(5, 0, 7, tr("spruce_trapdoor", "east", False, "top"))
    v.vide(x0, 1, z0, x1, 6, z1)
    rondins(v, x0, 1, z0, x1, 4, z1, bois)
    v.toit_pentes(x0, z0, x1, z1, 4, esc(toit), "x", pignon=avec(bois, axis="z"))
    for x in (6, 9):
        v.boite(x, 4, 4, x, 4, 7, "stripped_spruce_log[axis=z]")
    # auvent sur poteaux d'écorce
    v.boite(3, 0, 9, 12, 0, 11, "spruce_planks")
    for x in range(3, 13):
        v.pose(x, 3, 10, sl(dal(toit), "top")); v.pose(x, 3, 11, sl(dal(toit)))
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
    v.conteneur(9, 1, 4, "nourriture2_etagere_conserves_penchee", "south")
    v.meuble(10, 1, 7, "table_cuisine", "north"); v.meuble(9, 1, 6, "chaise_bois", "south")
    v.meuble(8, 1, 7, "chaise_bois_renversee", "west") if chance(v, None, "", .5) else None
    for x, z in ((7, 5), (8, 5), (7, 6), (8, 6), (6, 6)):
        v.pose(x, 1, z, "brown_carpet")
    v.pose(6, 3, 5, "lantern[hanging=true]"); v.pose(9, 3, 6, "lantern[hanging=true]")
    v.conteneur(8, -3, 7, "t3_glaciere_gibier", "west")
    v.pose(5, -3, 5, "d:lanterne_fer[pose=sol,facing=east]")
    # dehors : bûches sous le pignon, billot, tonneau d'eau
    buches(v, 3, 1, 4, 4, 3, "west", "oak_log")
    v.pose(2, 1, 9, "oak_log"); v.pose(1, 1, 10, "oak_log[axis=x]")
    v.conteneur(13, 1, 8, "t2_tonneau", "south")
    v.meuble(10, 1, 9, "banc_parc", "south") if False else v.pose(5, 1, 9, "d:chaise_paillee[facing=south]")
    surprise(v, o, [(7, -3, 5, "t4_etagere_militaire_penchee", "south"), (6, -3, 5, "t5_casier_militaire_ouvert", "south"), (8, -3, 6, "t4_caisse_munitions_bois", "west")], 2)
    fondations(v, "granite")
    herbes(v, 9, ("fern", "grass", "fern"), contre=True)


@batiment("petit_cabane_talus", "petit", (19, 9, 17), niveau=2, zones=F, cave=3, note="cabane de trappeur enterrée sous un toit d'herbe, sortie de secours derrière la butte")
def petit_cabane_talus(v, alea, o):
    bois = choix(v, o, "bois", ["oak_log", "mangrove_log"])
    n = champ(v, ech=5)
    h = np.zeros((v.p, v.l))
    for z in range(v.p):
        for x in range(v.l):
            e = math.hypot(max(6 - x, 0, x - 12), max(6 - z, 0, (z - 11) * 1.5))
            t = max(0, min(1, 1 - e / 6.3))
            h[z, x] = 4.45 * t * t * (3 - 2 * t) + (n[z, x] * .45 * min(1, e / 2) + max(0, n[z, x]) * .8 * (e < 2)) * (t > 0)
    entree = lambda x, z: 5 <= x <= 13 and z >= 11  # noqa: E731
    # la pièce, un pas plus bas que dehors
    v.boite(6, -1, 6, 12, 2, 11, "granite"); v.boite(7, -1, 7, 11, -1, 10, "spruce_planks"); v.vide(7, 0, 7, 11, 2, 10)
    v.boite(6, 3, 6, 12, 3, 11, avec(bois, axis="x"))
    H = butte(v, h, garde=entree)
    # façade de planches grises, linteau en tronc, ailes de pierre
    v.boite(6, -1, 11, 12, 2, 11, "gold_block")
    for x in (6, 12):
        v.boite(x, 0, 11, x, 2, 11, bois)
    v.boite(5, 3, 11, 13, 3, 11, avec(bois, axis="x"))
    for x in range(5, 14):
        v.pose(x, 4, 11, "grass_block") if 6 <= x <= 12 else None
        v.pose(x, 3, 12, sl("spruce_slab"))
    for x in (5, 13):
        for z, q in ((11, 2), (12, 2), (13, 1), (14, 1)):
            v.boite(x, -1, z, x, q, z, "granite")
        v.pose(x, 2, 13, sl("granite_slab"))
        v.pose(x, 3, 11, avec(bois, axis="x"))
    v.porte(8, 0, 11, "d:porte_cloutee_sombre", "south")
    fenetre(v, 11, 1, 11, "south", 2, 1)
    v.vide(6, 0, 12, 12, 2, 13)
    v.boite(6, -1, 12, 12, -1, 12, "cobblestone"); v.boite(6, -1, 13, 12, -1, 13, "dirt")
    for x in range(6, 13):
        v.pose(x, 0, 13, st("cobblestone_stairs", "south") if x in (7, 8, 9) else ("cobblestone" if x in (6, 12) else "dirt"))
        if x in (10, 11):
            v.pose(x, 0, 13, "cobblestone")
    v.entree(8, 14)
    # poêle et tuyau
    v.pose(11, -1, 7, "granite"); v.pose(11, 0, 7, "d:poele_a_bois_arctique[facing=south]")
    v.boite(11, 2, 7, 11, 5, 7, "polished_deepslate_wall"); v.pose(11, 6, 7, tr("iron_trapdoor", "north"))
    # sortie de secours : boyau étayé jusqu'au bord de la butte
    for z in range(6, -1, -1):
        v.vide(7, 0, z, 7, 1, z) if h[z, 7] > .5 or z > 1 else None
        if h[z, 7] > .5:
            v.pose(7, -1, z, "coarse_dirt")
            if z % 2 == 0 or h[z, 7] < 2.4:
                v.pose(7, 2, z, avec(bois, axis="x"))
                for x in (6, 8):
                    v.boite(x, 0, z, x, 1, z, bois)
    v.vide(7, 1, 0, 7, 2, 1); v.pose(7, 0, 1, st("cobblestone_stairs", "north")); v.pose(7, 0, 0, 0)
    # dedans
    v.pose(9, 0, 7, "d:lit_camp_militaire[facing=south]"); v.conteneur(10, 0, 7, "t3_caisse_pieges", "south")
    v.pose(7, 0, 10, "d:table_rustique"); v.pose(7, 0, 9, "d:chaise_paillee[facing=south]")
    v.conteneur(11, 0, 10, "t2_etagere_garage", "north"); v.conteneur(9, 0, 10, "t2_materiel_camping", "north")
    v.pose(9, 2, 8, "lantern[hanging=true]")
    for x, z in ((9, 9), (10, 9), (9, 8), (10, 8)):
        v.pose(x, 0, z, "brown_carpet")
    surprise(v, o, [(11, 0, 8, "t5_casier_militaire_ouvert", "west"), (11, 0, 9, "t3_armoire_fusils_ouverte", "west"), (11, 0, 8, "t4_sac_a_dos", "west")], 1)
    # dehors
    tache(v, 9, 15, 5, 1.6, [("dirt", .6), ("d:litiere", 1)])
    buches(v, 15, 1, 14, 3, 2, "south"); v.conteneur(17, 1, 16, "t3_sacs_appats", "south"); v.pose(1, 1, 15, bois)
    for x, z in ((8, 8), (11, 9), (6, 7), (13, 8), (10, 6), (4, 7), (15, 9), (12, 4)):
        if v.lire(x, H[z, x] + 1, z) == 0 and "couche" not in v.nom_de(x, H[z, x], z):
            plante(v, x, z, "grass" if x % 2 else "fern", H[z, x] + 1)
    herbes(v, 7, ("fern", "grass"), (0, 13, 18, 16))


@batiment("petit_affut_perche", "petit", (9, 14, 9), niveau=2, zones=F, note="affût de chasse perché sur quatre troncs, échelle, appâts au pied")
def petit_affut_perche(v, alea, o):
    v.notes["sol"] = "pilotis"
    h = choix(v, o, "h", [5, 6, 7])
    toit = choix(v, o, "toit", ["d:bardeau_dalle", "d:tole_grise_dalle"])
    e = ECORCE[choix(v, o, "bois", ["oak", "spruce"])]
    for x in (2, 6):
        for z in (2, 6):
            v.boite(x, 0, z, x, h, z, e)
    for y in range(3, h, 3):                                              # ceintures
        v.boite(3, y, 6, 5, y, 6, e); v.boite(2, y, 3, 2, y, 5, e); v.boite(6, y, 3, 6, y, 5, e)
    q = h + 1
    v.boite(2, q, 2, 6, q, 6, "spruce_planks")
    v.boite(4, 1, 2, 4, h, 2, "spruce_log")
    for y in range(1, q + 1):
        v.pose(4, y, 1, "ladder[facing=north]")
    # guérite : planches jusqu'à mi-hauteur, fentes de tir sur trois côtés
    v.vide(2, q + 1, 2, 6, q + 3, 6)
    v.murs(2, q + 1, 2, 6, q + 1, 6, "spruce_planks")
    v.boite(2, q + 2, 2, 6, q + 2, 2, "spruce_planks"); v.vide(4, q + 1, 2, 4, q + 2, 2)
    for x in (2, 6):
        for z in (2, 6):
            v.boite(x, q + 1, z, x, q + 2, z, "spruce_log")
    # toit presque plat, plus haut devant
    for x in range(1, 8):
        for z in range(1, 8):
            v.pose(x, q + 3, z, sl(toit, "bottom" if z < 4 else "top"))
    for x in range(2, 7):
        v.pose(x, q + 3, 6, "spruce_log[axis=x]"); v.pose(x, q + 4, 6, sl(toit)); v.pose(x, q + 4, 5, sl(toit)) if False else None
    v.boite(1, q + 4, 6, 7, q + 4, 7, sl(toit)); v.boite(1, q + 3, 7, 7, q + 3, 7, 0); v.pose(1, q + 3, 6, 0); v.pose(7, q + 3, 6, 0)
    v.meuble(4, q + 1, 5, "chaise_bois", "south")
    v.conteneur(5, q + 1, 3, "t2_sac_randonnee", "west")
    v.pose(3, q + 1, 5, "d:lanterne_fer[pose=sol,facing=east]")
    surprise(v, o, [(5, q + 1, 5, "t3_sac_carabine", "north"), (3, q + 1, 3, "t4_caisse_lampes", "east"), (5, q + 1, 5, "t5_caisse_optiques", "north")], 1, .75)
    # au pied : appâts, coffre du mirador, souche
    tache(v, 4, 6, 2.8, 1.8, [("dirt", .7), ("d:litiere", 1)])
    chemin(v, [(4, 0), (2.4, 0), (0, 1)], "coarse_dirt", 1.2)
    v.conteneur(5, 1, 5, "t3_sacs_appats", "south")
    v.pose(1, 1, 8, "spruce_log")
    if chance(v, None, "", .5):
        v.conteneur(7, 1, 3, "t2_caisse_ferme", "east")
    v.entree(3, 0, "north")
    herbes(v, 8, ("fern", "grass", "fern"))


@batiment("petit_poste_observation", "petit", (13, 7, 12), niveau=4, zones=F + ("sommet",), cave=3, note="poste d'observation militaire creusé, sacs de sable et filet de camouflage")
def petit_poste_observation(v, alea, o):
    cx, cz = 6, 6
    # fosse d'un bloc, bordée de sacs
    for z in range(v.p):
        for x in range(v.l):
            d = max(abs(x - cx) + .45 * abs(z - cz), abs(z - cz) + .45 * abs(x - cx))
            if d <= 3.3:
                v.pose(x, -1, z, "coarse_dirt"); v.vide(x, 0, z, x, 4, z)
            elif d <= 4.5:
                v.pose(x, -1, z, "dirt"); v.pose(x, 0, z, "c:sacs_sable")
                if not (z < 3 and 5 <= x <= 7):
                    v.pose(x, 1, z, "c:sacs_sable")
    # chicane d'entrée au nord : deux marches
    v.vide(5, 0, 1, 6, 3, 3); v.boite(5, -1, 1, 6, -1, 3, "coarse_dirt")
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
        v.boite(x, 0 if v.lire(x, 0, z) < 2 else q, z, x, 2, z, "spruce_fence")
    for x in range(2, 11):
        for z in range(3, 10):
            if alea.random() < .94 or 3 < x < 9 and 4 < z < 8:
                if v.libre(x, 2, z) or v.lire(x, 2, z) == 0:
                    v.pose(x, 2, z, "u:filet_camouflage[facing=%s]" % ["north", "east", "south", "west"][int(alea.integers(4))])
    # matériel
    v.conteneur(6, 0, 8, "t5_poste_observation", "north", forcer=False)
    v.conteneur(4, 0, 6, "t4_table_tactique", "east")
    v.conteneur(8, 0, 6, "t4_caisse_radio", "west")
    v.pose(4, 0, 4, "d:lit_camp_militaire[facing=south]")
    v.conteneur(8, 0, 5, "t4_rations", "west")
    surprise(v, o, [(7, 0, 4, "t4_casier_militaire_tombe", "east"), (8, 0, 7, "t5_caisse_optiques", "west"), (7, 0, 4, "t4_poste_radio", "south")], 1)
    v.entree(5, 0, "north")
    tache(v, 6, 1, 3, 1.6, "coarse_dirt")
    herbes(v, 16, ("grass", "fern", "grass"))


@batiment("petit_cabane_chevron", "chalet", (15, 13, 17), niveau=2, zones=F + ("montagne",), cave=3, note="chalet en A : séjour vitré, coin cuisine, lit en mezzanine, terrasse")
def petit_cabane_chevron(v, alea, o):
    toit = choix(v, o, "toit", ["d:bardeau", "d:tuile_grise", "d:bardeau"])
    mur = choix(v, o, "mur", ["spruce_planks", "gold_block", "oak_planks"])
    pl, cx, z0, z1 = ple(toit), 7, 4, 11
    v.boite(2, 0, z0 - 1, 12, 0, z1 + 1, "stone_bricks"); v.boite(3, 0, z0, 11, 0, z1, "spruce_planks")
    for i in range(5):                                                     # vide dedans, puis pignons
        a, b, y = cx - 4 + i, cx + 4 - i, 1 + 2 * i
        v.vide(a, y, z0, b, y + 1, z1)
        for z in (z0, z1):
            v.boite(a, y, z, b, y + 1, z, mur)
    for z in range(z0 - 1, z1 + 2):
        for i in range(5):
            for x, f in ((cx - 5 + i, "east"), (cx + 5 - i, "west")):
                v.pose(x, 1 + 2 * i, z, pl); v.pose(x, 2 + 2 * i, z, st(esc(toit), f))
        v.pose(cx, 11, z, sl(dal(toit)))
    # façade vitrée, poutre à mi-hauteur
    v.boite(4, 3, z1, 10, 3, z1, "stripped_dark_oak_log[axis=x]")
    for x in (4, 5, 9, 10):
        v.boite(x, 1, z1, x, 2, z1, "glass_pane")
    v.boite(6, 4, z1, 8, 6, z1, "glass_pane"); v.boite(7, 7, z1, 7, 8, z1, "glass_pane")
    for x in (3, 6, 8, 11):
        v.boite(x, 1, z1, x, 2, z1, "stripped_dark_oak_log")
    v.porte(7, 1, z1, "dark_oak_door", "south")
    v.entree(7, z1 + 1)
    fenetre(v, 6, 2, z0, "north", 2, 1); v.boite(7, 6, z0, 7, 7, z0, "glass_pane")
    # mezzanine, échelle, garde-corps
    v.boite(4, 4, z0 + 1, 10, 4, 8, "spruce_planks")
    v.boite(9, 1, 8, 9, 3, 8, "stripped_spruce_log")
    for y in range(1, 5):
        v.pose(9, y, 9, "ladder[facing=south]")
    v.boite(5, 5, 8, 8, 5, 8, "spruce_fence")
    v.meuble(7, 5, 6, "lit_double", "south"); v.conteneur(6, 5, 5, "t1_table_chevet", "south"); v.conteneur(9, 5, 5, "t2_malle", "west")
    # coin cuisine sous la mezzanine
    v.conteneur(4, 1, 5, "t1_cuisine_meuble_casse", "south"); v.meuble(5, 1, 5, "cuisine_evier", "south"); v.meuble(6, 1, 5, "cuisine_meuble_bas", "south"); v.meuble(7, 1, 5, "cuisine_plaques", "south")
    v.conteneur(8, 1, 5, "nourriture2_refrigerateur_ouvert", "south"); v.conteneur(10, 1, 6, "nourriture2_etagere_conserves_penchee", "west")
    v.pose(6, 3, 6, "lantern[hanging=true]")
    # séjour : poêle, canapé face à la vue
    v.pose(3, 0, 8, "stone_bricks"); v.pose(3, 1, 8, "d:poele_a_bois_arctique[facing=east]"); v.boite(3, 3, 8, 3, 6, 8, "polished_deepslate_wall"); v.pose(3, 7, 8, tr("iron_trapdoor", "east"))
    v.conteneur(3, 1, 10, "t1_canape_use", "east")
    v.pose(10, 1, 10, "d:table_rustique"); v.pose(10, 1, 9, "d:chaise_paillee[facing=south]"); v.pose(9, 1, 10, "d:chaise_paillee[facing=east]")
    v.meuble(5, 1, 10, "tapis_salon", "south") if v.libre(5, 1, 10) and v.libre(6, 1, 8) else None
    # terrasse
    v.boite(3, 0, 13, 11, 0, 15, "spruce_planks")
    for x in (3, 11):
        v.boite(x, 1, 13, x, 1, 15, "spruce_fence")
    v.boite(4, 1, 15, 5, 1, 15, "spruce_fence"); v.boite(9, 1, 15, 10, 1, 15, "spruce_fence")
    v.meuble(10, 1, 14, "transat", "south"); v.meuble(4, 1, 13, "barbecue", "south")
    surprise(v, o, [(11, 1, 8, "t3_armoire_fusils_ouverte", "west"), (3, 1, 6, "t5_casier_militaire_ouvert", "east"), (5, 5, 7, "t4_sac_a_dos", "east")], 1)
    # abords
    chemin(v, [(7, 15), (7.6, 17)], "coarse_dirt", 1.8)
    tache(v, 7, 15.5, 5, 1.4, [("dirt", .55), ("d:litiere", 1)])
    buches(v, 13, 1, 9, 4, 2, "east", "oak_log") if False else buches(v, 13, 1, 9, 4, 2, "east")
    fondations(v, "stone_bricks")
    herbes(v, 10, ("fern", "grass", "fern"), contre=True)


@batiment("petit_bivouac", "petit", (17, 6, 14), niveau=2, zones=F + ("pre",), note="bivouac de randonneurs quitté en pleine nuit : tente de toile, igloo, feu éteint")
def petit_bivouac(v, alea, o):
    tache(v, 9, 7, 5.5, 4.6, [("coarse_dirt", .35), ("dirt", .72), ("d:litiere", 1)], flou=.5)
    # tente de toile : faîtière est-ouest, ouverte au levant
    t = choix(v, o, "toile", ["d:bache_kaki", "d:bache_kaki", "d:toile_safran"]) if False else "d:bache_kaki"
    for x in range(2, 7):
        v.pose(x, 1, 2, st(t + "_escalier", "south")); v.pose(x, 2, 3, st(t + "_escalier", "south"))
        v.pose(x, 1, 6, st(t + "_escalier", "north")); v.pose(x, 2, 5, st(t + "_escalier", "north"))
        v.pose(x, 3, 4, sl(t + "_dalle")); v.pose(x, 1, 3, "air"); v.pose(x, 1, 4, "air"); v.pose(x, 1, 5, "air"); v.pose(x, 2, 4, "air")
        v.pose(x, 0, 3, "dirt"); v.pose(x, 0, 4, "dirt"); v.pose(x, 0, 5, "dirt")
    v.boite(2, 1, 3, 2, 1, 5, t); v.pose(2, 2, 4, t)
    v.pose(7, 1, 4, "air"); v.boite(7, 1, 4, 7, 2, 4, "spruce_fence") if False else None
    v.conteneur(3, 1, 3, "t1_tas_vetements", "south"); v.pose(3, 1, 5, "green_carpet"); v.pose(4, 1, 5, "green_carpet"); v.pose(4, 1, 3, "gray_carpet"); v.pose(5, 1, 3, "gray_carpet")
    v.pose(4, 2, 4, "lantern[hanging=true]")
    # igloo, corde à linge entre deux poteaux
    v.conteneur(12, 1, 4, "t2_tente_igloo", "west"); v.meuble(11, 1, 11, "corde_linge", "south") if chance(v, None, "", .7) else None
    # feu et sièges
    feu(v, 9, 7)
    tronc_couche(v, 8, 10, "x", 3, "oak_log"); tronc_couche(v, 12, 6, "z", 2, "oak_log") if v.libre(12, 1, 6) and v.libre(12, 1, 7) else None
    v.pose(6, 1, 8, "spruce_log")
    v.conteneur(7, 1, 9, "t2_materiel_camping", "east")
    v.conteneur(14, 1, 7, "t2_glaciere", "west"); v.conteneur(12, 1, 9, "t2_sac_randonnee", "west")
    if chance(v, None, "", .6):
        v.pose(8, 1, 5, "d:tache_sang[forme=trainee,facing=west,pose=sol]"); v.pose(7, 1, 5, "d:tache_sang[forme=gouttes,facing=west,pose=sol]")
    surprise(v, o, [(3, 1, 5, "t4_rations", "north") if False else (1, 1, 8, "t4_rations", "east"), (15, 1, 3, "t3_sac_chasse", "west"), (15, 1, 10, "t4_sac_a_dos", "west")], 1)
    v.entree(9, 13); chemin(v, [(9, 10.5), (9.5, 12), (8, 14)], "coarse_dirt", 1.3)
    herbes(v, 14, ("fern", "grass", "grass"))


@batiment("petit_tente_velo", "petit", (10, 7, 9), niveau=1, zones=F + ("pre", "route"), note="campement d'un voyageur à vélo sous un arbre couché, journal et réchaud")
def petit_tente_velo(v, alea, o):
    tache(v, 5, 5, 3.6, 2.8, [("dirt", .55), ("d:litiere", 1)])
    tronc_couche(v, 0, 2, "x", 9, "oak_log"); v.pose(0, 1, 1, "oak_log"); v.pose(0, 2, 2, "oak_log[axis=y]"); v.pose(0, 1, 3, "oak_log[axis=z]")
    for x, y, z in ((8, 2, 2), (9, 1, 2), (9, 2, 2), (9, 2, 1), (9, 1, 1), (8, 2, 1), (9, 1, 3), (9, 3, 2), (8, 1, 1), (9, 2, 3)):
        v.pose(x, y, z, "oak_leaves" + FEUILLE)
    v.pose(3, 2, 2, "moss_carpet"); v.pose(4, 2, 2, "moss_carpet"); v.pose(6, 2, 2, "moss_carpet")
    v.conteneur(2, 1, 4, "t2_tente_igloo", "south"); v.meuble(6, 1, 3, "velo_abandonne", "south")
    feu(v, 5, 6, pierres=True)
    v.conteneur(7, 1, 5, "t2_sac_randonnee", "west"); v.conteneur(3, 1, 7, "t2_sacoche", "north")
    surprise(v, o, [(1, 1, 3, "t3_trousse_soins", "south"), (8, 1, 7, "t3_sac_secours", "west")], 1, .45)
    v.entree(5, 8)
    herbes(v, 9, ("fern", "grass"))


@batiment("petit_planque_deserteur", "petit", (17, 6, 13), niveau=3, zones=F, cave=4, note="abri creusé d'un déserteur : tranchée, toit de rondins sous la terre, jours comptés au mur")
def petit_planque_deserteur(v, alea, o):
    n = champ(v, ech=4)
    h = np.zeros((v.p, v.l))
    for z in range(v.p):
        for x in range(v.l):
            e = math.hypot(max(6 - x, 0, x - 11), max(3 - z, 0, z - 7))
            t = max(0, 1 - e / 3.6)
            h[z, x] = (1.35 * t * t * (3 - 2 * t) + n[z, x] * .3 * t)
    tranchee = lambda x, z: (3 <= z <= 7 and 12 <= x <= 14) or (z in (7, 8, 9, 10) and 11 <= x <= 14) or x <= 4 and 4 <= z <= 6 or (x <= 5 and z == 5)  # noqa: E731
    # l'abri : cinq sur quatre, plafond de rondins
    v.boite(5, -3, 2, 12, 0, 8, "dirt")
    v.boite(5, -3, 2, 12, -1, 8, "spruce_planks"); v.vide(6, -2, 3, 11, -1, 7); v.boite(6, -3, 3, 11, -3, 7, "coarse_dirt")
    v.boite(5, 0, 2, 12, 0, 8, "oak_log[axis=z]")
    for x in (6, 11):
        for z in (3, 7):
            pass
    H = butte(v, h, garde=tranchee)
    # tranchée d'accès en baïonnette, étayée de planches
    v.vide(13, -2, 5, 13, 1, 10); v.boite(13, -3, 5, 13, -3, 10, "coarse_dirt"); v.vide(12, -2, 5, 12, -1, 5); v.pose(12, -3, 5, "coarse_dirt")
    for z in range(4, 11):
        for x in (12, 14):
            if not (x == 12 and z == 5):
                v.boite(x, -2, z, x, 0, z, "stripped_spruce_log" if z % 3 == 1 else "spruce_planks")
    v.boite(13, -2, 4, 13, 0, 4, "spruce_planks")
    for i, z in enumerate((8, 9, 10)):
        v.boite(13, -2, z, 13, -3 + i, z, "coarse_dirt") if i else None
        v.pose(13, -2 + i, z, st("cobblestone_stairs", "south")) if i < 3 else None
    v.entree(13, 11)
    for x in range(11, 16):
        for z in range(3, 8):
            v.pose(x, 1, z, "u:filet_camouflage[facing=%s]" % ("north", "east", "south", "west")[int(alea.integers(4))]) if v.lire(x, 1, z) in (0, 1) else None
    # trou de secours de l'autre côté
    v.vide(4, -2, 5, 5, -1, 5); v.boite(4, -3, 5, 5, -3, 5, "coarse_dirt"); v.vide(4, 0, 5, 4, 1, 5)
    for y in range(-2, 1):
        v.pose(4, y, 5, "ladder[facing=east]") if False else v.pose(4, y, 5, "ladder[facing=west]") if False else None
    v.boite(3, -2, 5, 3, 0, 5, "spruce_planks")
    for y in range(-2, 1):
        v.pose(4, y, 5, "ladder[facing=east]")
    v.pose(4, 1, 5, tr("spruce_trapdoor", "west", True)) if False else None
    v.pose(3, 1, 4, "d:rocher[taille=moyen]"); v.pose(3, 1, 6, "d:rocher[taille=grand]") if v.lire(3, 1, 6) == 0 else None
    # dedans
    v.pose(6, -2, 7, "d:lit_camp_militaire[facing=north]"); v.pose(6, -1, 7, 1)
    v.pose(9, -1, 3, "d:tableau_compteur_jours[facing=south]")
    v.conteneur(8, -2, 3, "t4_cantine", "south"); v.conteneur(10, -2, 3, "t4_casier_militaire_ouvert", "south")
    v.pose(11, -2, 7, "d:table_metal"); v.pose(11, -1, 7, "d:radio_militaire[facing=north]"); v.pose(10, -2, 7, "d:chaise_metal[facing=east]")
    v.conteneur(8, -2, 7, "t2_etagere_conserves", "north")
    v.pose(8, -1, 5, "lantern[hanging=true]")
    v.pose(7, -2, 5, "gray_carpet"); v.pose(8, -2, 5, "gray_carpet")
    surprise(v, o, [(11, -2, 3, "t4_gilets_pare_balles", "south"), (9, -2, 6, "t5_caisses_militaires_renversees", "north") if False else (9, -2, 7, "t5_caisse_munitions_lourdes", "north"), (11, -2, 3, "t4_sac_a_dos", "south")], 1)
    for x, z in ((6, 3), (8, 6), (10, 2), (7, 8), (9, 4), (5, 7), (11, 8), (9, 9)):
        y = H[z, x] + 1
        if v.lire(x, y, z) == 0:
            plante(v, x, z, "fern" if x % 2 else "grass", y)
    herbes(v, 12, ("fern", "grass", "fern"))


def _gros_chene(v, cx, cz, r, y1, branches, haut, f="oak_leaves", gros=3.4, tronc="oak_wood"):
    """Très gros arbre : tronc carré de côté 2r+1 (r=0 : un bloc), racines, charpentières, houppier en boules."""
    e = tronc
    v.boite(cx - r, 0, cz - r, cx + r, y1, cz + r, tronc)
    for a, b, h in ((r + 1, 0, 3), (-r - 1, 0, 2), (0, r + 1, 2), (0, -r - 1, 3), (r + 2, 0, 1), (0, -r - 2, 1), (-r - 1, -r, 1), (r, r + 1, 1)):
        if v.dedans(cx + a, 1, cz + b):
            v.boite(cx + a, 0, cz + b, cx + a, h, cz + b, e)
    for a, d, y0, y2, rr in branches:
        a = math.radians(a)
        n = int(d * 1.6)
        for i in range(n + 1):
            t = i / n
            q = (int(round(cx + math.cos(a) * (r + d * t))), int(round(y0 + (y2 - y0) * t ** .8)), int(round(cz + math.sin(a) * (r + d * t))))
            if v.dedans(*q) and v.lire(*q) in (0, 1):
                v.pose(*q, e)
        _boule_(v, cx + math.cos(a) * (r + d), y2 + 1, cz + math.sin(a) * (r + d), rr, f + FEUILLE)
    _boule_(v, cx, haut, cz, gros, f + FEUILLE)


def _boule_(v, x, y, z, r, e):
    from _petits import _boule
    _boule(v, x, y, z, r, e, 0.72, 0.9, sur=(0,))


@batiment("petit_cabane_arbre", "petit", (25, 24, 20), niveau=2, zones=F, note="cabane dans un grand chêne, échelle au tronc, passerelle vers un second arbre")
def petit_cabane_arbre(v, alea, o):
    v.notes["sol"] = "pilotis"
    mur = choix(v, o, "mur", ["spruce_planks", "gold_block"])
    toit = choix(v, o, "toit", ["d:bardeau", "d:chaume", "d:bardeau"])
    P0 = 6
    # plateforme du grand arbre : solives, plancher, garde-corps
    for x in (4, 12):
        v.boite(x, P0 - 1, 3, x, P0 - 1, 14, "stripped_spruce_log[axis=z]")
    for z in (6, 12):
        v.boite(3, P0 - 1, z, 13, P0 - 1, z, "stripped_spruce_log[axis=x]")
    for x in range(3, 14):
        for z in range(3, 15):
            if (x in (3, 13)) and z == 14:
                continue
            v.pose(x, P0, z, "spruce_planks")
    for x in range(3, 14):
        for z in range(8, 15):
            if (x in (3, 13) or z == 14 or (z == 13 and x in (3, 13))) and v.lire(x, P0, z) > 1 and not (x == 13 and z == 11):
                v.pose(x, P0 + 1, z, "spruce_fence")
    v.pose(4, P0 + 1, 13, 0); v.pose(12, P0 + 1, 13, 0)
    # la cabane, côté nord
    v.piece(4, P0, 3, 12, P0 + 3, 7, mur=mur, sol="spruce_planks"); v.vide(5, P0 + 3, 4, 11, P0 + 5, 6)
    for x in (4, 12):
        for z in (3, 7):
            v.boite(x, P0 + 1, z, x, P0 + 3, z, "stripped_spruce_log")
    v.toit_pentes(4, 3, 12, 7, P0 + 3, esc(toit), "x", pignon=mur)
    v.porte(5, P0 + 1, 7, "dark_oak_door", "south", ouverte=True)
    fenetre(v, 8, P0 + 2, 3, "north", 2, 1, volet="spruce_trapdoor"); fenetre(v, 4, P0 + 2, 5, "west", 1, 1); fenetre(v, 11, P0 + 2, 7, "south", 1, 1)
    # second arbre et sa vigie
    for x in range(18, 24):
        for z in range(8, 14):
            if not (x in (18, 23) and z in (8, 13)):
                v.pose(x, P0, z, "spruce_planks")
                if (x in (18, 23) or z in (8, 13)) and not (x == 18 and z == 11):
                    v.pose(x, P0 + 1, z, "spruce_fence")
    for z in (9, 12):
        v.boite(18, P0 - 1, z, 23, P0 - 1, z, "stripped_spruce_log[axis=x]")
    # passerelle qui fléchit
    for x, t in ((14, "top"), (15, "bottom"), (16, "bottom"), (17, "top")):
        v.pose(x, P0, 11, sl("spruce_slab", t))
    for z in (10, 12):
        v.boite(14, P0 + 1, z, 17, P0 + 1, z, "oak_fence"); v.pose(13, P0 + 1, z, "spruce_fence"); v.pose(18, P0 + 1, z, "spruce_fence")
    # les arbres
    _gros_chene(v, 8, 9, 1, 13, [(200, 5, 10, 13, 3.2), (320, 5, 10, 14, 3.3), (80, 5.5, 10, 13, 3.3), (140, 4.5, 11, 14, 3.0), (20, 4.5, 11, 13, 2.8)], 17.5, gros=4.4)
    _gros_chene(v, 21, 11, 0, 11, [(300, 3, 9, 11, 2.4), (60, 2.4, 9, 12, 2.5), (180, 2.2, 10, 12, 2.3)], 14, gros=3.0)
    # échelle contre le tronc
    v.pose(8, 1, 11, 0); v.pose(8, 2, 11, 0)
    for y in range(1, P0 + 1):
        v.pose(8, y, 11, "ladder[facing=south]")
    v.pose(9, 1, 11, 0) if False else None
    v.vide(8, P0 + 1, 11, 8, P0 + 2, 13)
    # dedans
    v.meuble(11, P0 + 1, 5, "lit_simple", "south"); v.conteneur(10, P0 + 1, 4, "t1_coffre_jouets", "south"); v.conteneur(5, P0 + 1, 5, "t1_bibliotheque_renversee", "south")
    v.pose(8, P0 + 1, 6, "d:table_rustique"); v.pose(7, P0 + 1, 6, "d:chaise_paillee[facing=east]")
    v.pose(8, P0 + 3, 5, "lantern[hanging=true]"); v.pose(6, P0 + 1, 5, "green_carpet"); v.pose(7, P0 + 1, 5, "green_carpet"); v.pose(7, P0 + 1, 4, "green_carpet")
    v.conteneur(12, P0 + 1, 12, "t2_sac_randonnee", "west")
    v.conteneur(19, P0 + 1, 9, "t2_boites_chaussures" if False else "t2_malle", "south")
    surprise(v, o, [(22, P0 + 1, 9, "t3_sac_carabine", "west"), (22, P0 + 1, 12, "t4_sac_a_dos", "west"), (22, P0 + 1, 9, "t4_caisse_fumigenes", "west")], 1)
    # au pied : balançoire en pneu, feuilles mortes
    v.pose(4, 1, 13, "d:pneu"); v.boite(4, 2, 13, 4, P0 - 1, 13, "u:corde[facing=south]")
    tache(v, 8, 12, 4.4, 3, [("dirt", .5), ("d:litiere", 1)]); tache(v, 21, 11, 2.4, 2.4, "d:litiere")
    v.entree(8, 14)
    herbes(v, 14, ("fern", "grass", "fern"))


@batiment("petit_abri_contrebandier", "petit", (23, 8, 13), niveau=3, zones=F + ("cote", "pre"), cave=6, note="bûcher et puits sec reliés par une cave de contrebandiers : on entre par l'un, on sort par l'autre")
def petit_abri_contrebandier(v, alea, o):
    bas = -5
    # cave voûtée de bois
    v.piece(4, bas, 3, 11, -1, 8, mur="cobblestone", sol="stone_bricks", plafond="oak_log[axis=z]")
    for x in (5, 10):
        for z in (4, 7):
            v.boite(x, bas + 1, z, x, -2, z, "air")
    v.boite(4, 0, 3, 11, 0, 8, "dirt")
    # galerie vers le puits
    v.boite(11, bas, 5, 17, -2, 7, "cobblestone"); v.vide(11, bas + 1, 6, 18, bas + 2, 6); v.boite(11, bas, 6, 17, bas, 6, "coarse_dirt")
    for x in (13, 15):
        v.pose(x, bas + 3, 6, "oak_log[axis=z]")
    v.boite(17, bas, 5, 19, 0, 7, "mossy_cobblestone"); v.vide(18, bas + 1, 6, 18, 2, 6); v.vide(17, bas + 1, 6, 17, bas + 2, 6)
    for x in range(17, 20):
        for z in range(5, 8):
            if (x, z) != (18, 6):
                v.pose(x, 1, z, "mossy_cobblestone")
    for y in range(bas + 1, 2):
        v.pose(18, y, 6, "ladder[facing=west]")
    for z in (5, 7):
        v.boite(18, 2, z, 18, 3, z, ECORCE["oak"])
    for z in range(4, 9):
        v.pose(17, 4, z, st("d:bardeau_escalier", "east")); v.pose(19, 4, z, st("d:bardeau_escalier", "west")); v.pose(18, 5, z, sl("d:bardeau_dalle"))
    v.boite(18, 4, 5, 18, 4, 7, "stripped_spruce_log[axis=z]"); v.pose(18, 3, 6, "u:seau_corde[facing=west]")
    # le bûcher au-dessus : trois murs de planches grises, une pente de bardeaux
    v.vide(4, 1, 4, 10, 3, 8)
    v.boite(3, 1, 3, 11, 3, 3, "gold_block"); v.boite(3, 1, 3, 3, 3, 7, "gold_block"); v.boite(11, 1, 3, 11, 3, 5, "gold_block")
    for x in (3, 7, 11):
        v.boite(x, 1, 8, x, 2, 8, ECORCE["oak"])
    for x in (3, 11):
        v.boite(x, 1, 3, x, 3, 3, "oak_log")
    appentis(v, 2, 2, 12, 9, 3, "d:bardeau_dalle", "south")
    for x in (3, 11):
        for z in range(3, 8):
            for y in (3, 4, 5):
                if v.lire(x, y, z) in (0, 1) and any("bardeau_dalle" in v.nom_de(x, q, z) for q in range(y + 1, 8)):
                    v.pose(x, y, z, "gold_block")
    v.boite(3, 4, 3, 11, 5, 3, "gold_block")
    for x in range(2, 13):
        for y in (4, 5, 6):
            if "bardeau_dalle" in v.nom_de(x, y, 3) and y == 6:
                pass
    v.boite(4, 0, 4, 10, 0, 7, "coarse_dirt")
    # la trappe, derrière les bûches
    v.pose(5, 0, 4, tr("spruce_trapdoor", "east", False, "top"))
    for y in range(bas + 1, 0):
        v.pose(5, y, 4, "ladder[facing=east]")
    v.boite(4, 1, 5, 4, 2, 7, "oak_log[axis=x]"); v.boite(5, 1, 6, 6, 2, 7, "oak_log[axis=x]"); v.pose(6, 2, 6, "air"); v.pose(7, 1, 7, "air")
    v.pose(10, 1, 4, "hay_block"); v.pose(10, 2, 4, "hay_block[axis=x]"); v.pose(9, 1, 4, "hay_block[axis=z]")
    v.conteneur(9, 1, 6, "t2_brouette", "south"); v.pose(12, 1, 7, "oak_log")
    v.conteneur(13, 1, 5, "t2_tonneau", "south")
    # la marchandise
    v.boite(10, bas + 1, 4, 10, bas + 2, 4, "orange_wool"); v.conteneur(9, bas + 1, 4, "t2_cartons_eventres", "south"); v.conteneur(10, bas + 1, 5, "t1_cartons_ecrases", "west")
    v.conteneur(5, bas + 1, 7, "t2_casier_vin", "north"); v.conteneur(6, bas + 1, 7, "t1_caisses_biere", "north"); v.conteneur(6, bas + 1, 4, "t3_etagere_scelles_penchee", "south")
    v.pose(9, bas + 1, 7, "d:table_rustique"); v.pose(9, bas + 2, 7, "d:lanterne_fer[pose=sol,facing=north]"); v.pose(8, bas + 1, 7, "d:chaise_paillee[facing=east]")
    v.pose(7, -2, 6, "lantern[hanging=true]")
    surprise(v, o, [(8, bas + 1, 4, "t3_valise_arme", "south"), (8, bas + 1, 4, "t4_caisse_munitions_bois", "south"), (8, bas + 1, 4, "t5_caisse_fusees", "south")], 1, .8)
    v.entree(8, 9); v.entree(17, 9, principale=False)
    chemin(v, [(8, 9), (12, 10), (17, 9)], "coarse_dirt", 1.5); chemin(v, [(12, 10), (13, 13)], "coarse_dirt", 1.3)
    herbes(v, 14, ("fern", "grass", "grass"), contre=True)


@batiment("petit_tombe", "petit", (14, 13, 12), niveau=1, zones=F + ("pre", "sommet"), cave=2, note="tombe isolée sous un vieux chêne ; une seconde fosse est creusée, vide")
def petit_tombe(v, alea, o):
    chene(v, 9, 5, 7, 3.7, 0)
    for a, b in ((1, 0), (-1, 0), (0, 1)):
        v.pose(9 + a, 1, 5 + b, "oak_wood")
    tache(v, 5, 7, 3.6, 2.8, [("dirt", .5), ("d:litiere", 1)])
    # la tombe : terre levée, bordure de pierres, deux planches clouées en croix
    v.pose(4, 1, 6, "d:couche_terre[niveau=5]"); v.pose(4, 1, 7, "d:couche_terre[niveau=4]"); v.pose(4, 0, 6, "dirt"); v.pose(4, 0, 7, "dirt")
    v.pose(4, 1, 5, "spruce_fence"); v.pose(4, 2, 5, "u:echaf_croix[facing=south]")
    cailloux(v, ((3, 6), (5, 7), (4, 8)))
    v.pose(3, 1, 5, "lantern"); v.plante(5, 1, 6, "poppy") if False else plante(v, 5, 6, "poppy"); plante(v, 3, 7, "cornflower"); plante(v, 5, 5, "oxeye_daisy") if v.lire(5, 1, 5) == 0 else None
    # la fosse vide
    v.vide(7, 0, 8, 7, 1, 9); v.pose(7, -1, 8, "coarse_dirt"); v.pose(7, -1, 9, "coarse_dirt")
    v.pose(8, 1, 9, "d:couche_terre[niveau=7]"); v.pose(8, 1, 8, "d:couche_terre[niveau=4]"); v.pose(8, 0, 9, "dirt"); v.pose(8, 0, 8, "dirt")
    v.conteneur(6, 1, 10, "t2_outils_jardin", "south")
    v.pose(2, 1, 8, "d:banc_parc_casse[facing=north]" if chance(v, None, "", .5) else "d:banc_parc[facing=north]") if False else v.pose(2, 1, 9, "oak_log[axis=x]"); 
    surprise(v, o, [(7, 0, 8, "t4_cantine", "south"), (7, 0, 8, "t3_housse_fusil", "south")], 1, .5)
    v.entree(5, 11)
    chemin(v, [(5, 9), (4.5, 10), (5, 12)], "coarse_dirt", 1.1)
    herbes(v, 14, ("grass", "fern", "poppy", "grass", "cornflower"))


@batiment("petit_camp_bucherons", "petit", (25, 9, 19), niveau=2, zones=F + ("montagne",), cave=2, note="coupe de bois : piles de grumes, scie, tracteur et roulotte de chantier")
def petit_camp_bucherons(v, alea, o):
    e = choix(v, o, "bois", ["spruce_log", "oak_log", "spruce_log"])
    tache(v, 11, 12, 9, 5, [("coarse_dirt", .55), ("dirt", .8), ("d:litiere", 1)])
    # grumes empilées, calées par des pieux
    for x0, z0, l, r in ((2, 13, 7, (4, 3, 2)), (11, 15, 6, (3, 2))):
        for y, n in enumerate(r):
            for i in range(n):
                z = z0 + i + (y + 1) // 2
                d = int(alea.integers(0, 2))
                v.boite(x0 + d, 1 + y, z, x0 + l - 1 + int(alea.integers(-1, 1)), 1 + y, z, avec(e, axis="x"))
        for x in (x0 + 2, x0 + l - 2):
            for z in (z0 - 1, z0 + r[0]):
                if v.dedans(x, 1, z):
                    v.boite(x, 1, z, x, 1 if z < z0 else 2, z, ECORCE["oak"])
    # chantier de sciage : lame, chevalet, planches neuves, sciure
    tache(v, 14, 11, 2.4, 1.6, "d:sable_tasse", flou=.6)
    v.pose(14, 1, 11, "stonecutter[facing=south]"); v.boite(11, 1, 11, 12, 1, 11, sl("spruce_slab")); v.pose(15, 1, 11, sl("spruce_slab")); v.pose(16, 1, 11, sl("spruce_slab"))
    v.boite(11, 2, 11, 13, 2, 11, avec(e, axis="x")) if False else v.pose(13, 1, 11, avec(e, axis="x"))
    v.boite(18, 1, 14, 20, 1, 15, "spruce_planks"); v.boite(18, 2, 14, 20, 2, 14, sl("spruce_slab")); v.pose(18, 2, 15, sl("spruce_slab"))
    # roulotte de chantier sur roues
    v.boite(3, 2, 2, 10, 2, 5, "spruce_planks"); v.piece(3, 2, 2, 10, 6, 5, mur=choix(v, o, "caisse", ["cherry_planks", "d:bardage_gris", "d:bardage_rouge"]), sol="spruce_planks", plafond="spruce_planks")
    v.boite(2, 7, 1, 11, 7, 6, sl("d:tole_grise_dalle"))
    for x in (4, 9):
        for z in (2, 5):
            v.pose(x, 1, z, "d:pneu")
    v.boite(11, 1, 3, 12, 1, 3, sl("polished_deepslate_slab", "top")); v.pose(6, 1, 3, "stone_bricks")
    v.porte(5, 3, 5, "d:porte_atelier", "south"); v.pose(5, 2, 6, st("spruce_stairs", "north")); v.pose(5, 1, 7, st("spruce_stairs", "north")); v.pose(5, 1, 6, "spruce_planks")
    v.pose(4, 1, 6, "spruce_planks"); v.pose(4, 2, 6, sl("spruce_slab")) if False else None
    v.entree(5, 8)
    fenetre(v, 8, 4, 5, "south", 2, 1); fenetre(v, 5, 4, 2, "north", 2, 1)
    v.meuble(9, 3, 4, "lit_simple", "south") if False else v.pose(9, 3, 3, "d:lit_camp_militaire[facing=west]")
    v.conteneur(4, 3, 3, "t1_casiers_ecole_ouverts", "south"); v.conteneur(6, 3, 3, "t2_etagere_atelier_penchee", "south"); v.pose(7, 3, 4, "d:table_metal"); v.pose(6, 3, 4, "d:chaise_metal[facing=east]")
    v.pose(8, 5, 4, "lantern[hanging=true]")
    # tracteur et coin feu
    v.conteneur(20, 1, 7, choix(v, o, "tracteur", ["vehicules_tracteur_1_rouge", "vehicules_tracteur_3_gris", "vehicules_tracteur_1_vert"]), "west")
    feu(v, 8, 10); v.pose(7, 1, 12, "oak_log") if False else None
    v.pose(10, 1, 9, avec(e, axis="y"))
    v.conteneur(13, 1, 4, "t1_jerricans", "south"); v.conteneur(14, 1, 5, "t2_caisse_outils", "south")
    # souches et grume tombée
    for x, z in ((1, 9), (15, 2), (22, 2), (23, 12), (1, 17), (18, 3), (21, 17), (10, 1)):
        if v.libre(x, 1, z):
            v.pose(x, 1, z, e)
    surprise(v, o, [(4, 3, 4, "t4_caisse_explosifs", "east"), (22, 1, 10, "t4_caisse_genie", "west"), (13, 1, 2, "t3_coffre_pickup", "south")], 1)
    herbes(v, 16, ("fern", "grass", "fern"))


@batiment("petit_tour_guet", "petit", (13, 27, 13), niveau=2, zones=("sommet",) + F, cave=2, note="tour de guet contre les incendies : escalier en vis carrée, guérite vitrée, balcon")
def petit_tour_guet(v, alea, o):
    v.notes["sol"] = "pilotis"
    mur = choix(v, o, "mur", ["spruce_planks", "gold_block", "mangrove_planks"])
    toit = choix(v, o, "toit", ["d:bardeau", "d:tuile_brune", "d:tole_grise"])
    poteau, T = "spruce_log", 15
    for x in (3, 9):
        for z in (3, 9):
            v.boite(x, -2, z, x, T - 1, z, poteau); v.pose(x, 0, z, "stone_bricks")
    for y in (4, 9, 14):
        for c in (3, 9):
            v.boite(4, y, c, 8, y, c, "stripped_spruce_log[axis=x]"); v.boite(c, y, 4, c, y, 8, "stripped_spruce_log[axis=z]")
    # escalier en vis carrée : trois marches par côté, palier dans l'angle
    tour = [((4, 8), None)] + [((x, 8), "east") for x in (5, 6, 7)] + [((8, 8), None)] + [((8, z), "north") for z in (7, 6, 5)] + [((8, 4), None)] + [((x, 4), "west") for x in (7, 6, 5)] + \
        [((4, 4), None)] + [((4, z), "south") for z in (5, 6, 7)]
    y, i = 0, 0
    v.pose(4, 0, 8, "stone_bricks")
    i = 1
    while y < T:
        (x, z), f = tour[i % 16]
        if f:
            y += 1
            v.pose(x, y, z, st("spruce_stairs", f)); v.pose(x, y - 1, z, st("spruce_stairs", OPP[f], "top")) if y > 1 else None
        else:
            v.pose(x, y, z, "spruce_planks")
        i += 1
    # plancher et balcon
    v.boite(2, T, 2, 10, T, 10, "spruce_planks")
    v.pose(5, T, 8, "air"); v.pose(6, T, 8, "air"); v.pose(7, T, 8, st("spruce_stairs", "east")); v.pose(4, T, 8, "spruce_planks")
    for k in range(2, 11):
        for q in ((k, 2), (k, 10), (2, k), (10, k)):
            v.pose(q[0], T + 1, q[1], "spruce_fence")
    # guérite vitrée
    v.vide(3, T + 1, 3, 9, T + 4, 9)
    v.murs(3, T + 1, 3, 9, T + 1, 9, mur)
    v.murs(3, T + 2, 3, 9, T + 3, 9, "glass_pane")
    for x in (3, 9):
        for z in (3, 9):
            v.boite(x, T + 1, z, x, T + 3, z, "stripped_spruce_log")
    v.porte(6, T + 1, 3, "dark_oak_door", "north", ouverte=True); v.pose(6, T + 3, 3, mur)
    v.boite(3, T + 4, 3, 9, T + 4, 9, "spruce_planks")
    for i in range(5):                                                     # toit à quatre pans
        a, b = 2 + i, 10 - i
        for k in range(a, b + 1):
            if a == b:
                v.pose(a, T + 4 + i, a, ple(toit))
                continue
            v.pose(k, T + 4 + i, a, st(esc(toit), "south")); v.pose(k, T + 4 + i, b, st(esc(toit), "north"))
        for k in range(a + 1, b):
            v.pose(a, T + 4 + i, k, st(esc(toit), "east")); v.pose(b, T + 4 + i, k, st(esc(toit), "west"))
    v.boite(4, T + 4, 4, 8, T + 4, 8, "spruce_planks")
    v.boite(6, T + 9, 6, 6, T + 11, 6, "lightning_rod") if v.dedans(6, T + 11, 6) else None
    # dedans : table des cartes au centre, lit, radio
    v.pose(6, T + 1, 5, "d:table_rustique"); v.pose(6, T + 2, 5, "d:radio_militaire[facing=south]") if False else None
    v.pose(8, T + 1, 4, "d:table_metal"); v.pose(8, T + 2, 4, "d:radio_militaire[facing=west]")
    v.pose(4, T + 1, 5, "d:lit_camp_militaire[facing=south]"); v.pose(4, T + 1, 4, 1) if False else None
    v.conteneur(8, T + 1, 6, "t3_caisse_securite_civile", "west"); v.conteneur(4, T + 1, 7, "nourriture2_etagere_conserves_penchee", "east")
    v.pose(6, T + 3, 6, "lantern[hanging=true]")
    v.conteneur(10, 1, 7, "t3_ratelier_pompier", "east")
    surprise(v, o, [(8, T + 1, 5, "t4_caisse_radio", "west"), (8, T + 1, 5, "t5_caisse_optiques", "west"), (8, T + 1, 5, "t3_mallette_radar", "west")], 1)
    v.entree(3, 11); v.vide(3, 1, 8, 3, 2, 8)
    v.pose(4, 1, 8, "air"); v.pose(4, 2, 8, "air")
    chemin(v, [(3, 8), (2.4, 11), (3.4, 13)], "coarse_dirt", 1.4)
    herbes(v, 12, ("grass", "fern"))


@batiment("petit_rucher", "petit", (17, 9, 14), niveau=1, zones=F + ("pre",), cave=2, note="rucher : ruches peintes en rang, appentis de l'apiculteur, carré de fleurs")
def petit_rucher(v, alea, o):
    # appentis fermé : extracteur, pots
    v.piece(2, 0, 2, 7, 4, 6, mur="gold_block", sol="spruce_planks"); v.vide(2, 4, 2, 7, 5, 6)
    for x in (2, 7):
        for z in (2, 6):
            v.boite(x, 1, z, x, 3, z, "oak_log")
    appentis(v, 1, 1, 8, 7, 4, "d:bardeau_dalle", "south", False)
    for x in range(2, 8):
        for z in range(2, 7):
            y = 4 + ((7 - z) >> 1)
            for q in range(4, y):
                if z == 2 or x in (2, 7):
                    v.pose(x, q, z, "gold_block")
    v.porte(4, 1, 6, "dark_oak_door", "south", ouverte=chance(v, None, "", .5)); fenetre(v, 6, 2, 6, "south", 1, 1); fenetre(v, 2, 2, 4, "west", 1, 1)
    v.entree(4, 7)
    v.conteneur(3, 1, 3, "nourriture1_etagere_conserves", "south"); v.pose(6, 1, 3, "composter[level=0]"); v.pose(5, 1, 3, "barrel[facing=up]")
    v.pose(6, 1, 5, "d:table_rustique"); v.pose(6, 2, 5, 1) if False else None
    v.conteneur(3, 1, 5, "t1_pots_peinture" if chance(v, None, "", .5) else "t2_seau", "east")
    v.pose(4, 3, 4, "lantern[hanging=true]")
    # les ruches, sur leurs tasseaux, face au soleil
    k = 0
    for z in (4, 7):
        for x in (10, 12, 14):
            v.pose(x, 0, z, "gravel")
            if k in (1, 3, 5):
                v.conteneur(x, 1, z, "t2_ruche", "south")
            elif k == 2 and chance(v, None, "", .6):                       # une ruche renversée
                v.pose(x, 1, z, "beehive[facing=east]"); v.pose(x + 1, 1, z, sl("d:bardeau_dalle"))
            else:
                v.pose(x, 1, z, "beehive[facing=south]"); v.pose(x, 2, z, sl("d:bardeau_dalle"))
            k += 1
    # fleurs et barrière basse
    for z in range(9, 13):
        for x in range(9, 16):
            if alea.random() < .62 and x not in (12, 15):
                plante(v, x, z, ("allium", "cornflower", "oxeye_daisy", "allium")[int(alea.integers(4))])
    cloture(v, [(8, 2), (16, 2), (16, 13), (8, 13)], "spruce_fence", trous=((8, 13), (9, 13), (11, 13), (12, 13), (13, 13), (16, 8)))
    chemin(v, [(4, 7), (7, 9), (12, 10), (12, 14)], "coarse_dirt", 1.3)
    surprise(v, o, [(15, 1, 12, "t3_trousse_soins", "west"), (6, 1, 4, "t3_sac_chasse", "west")], 1, .4)
    herbes(v, 8, ("grass", "poppy", "grass"))


@batiment("petit_parachute", "petit", (17, 18, 15), niveau=4, zones=F + ("pre", "montagne"), note="largage raté : la voile est restée dans les branches, la caisse au pied")
def petit_parachute(v, alea, o):
    v.notes["sol"] = "pilotis"
    sapin(v, 6, 6, 13, 3.6); sapin(v, 11, 4, 9, 2.6)
    a, b = choix(v, o, "voile", [("d:toile_safran", "yellow_wool"), ("yellow_wool", "d:bache_kaki")])
    # voile à demi affaissée : une coupole penchée, à côtes de deux couleurs
    cx, cz, y0 = 8, 7, 8
    for x in range(v.l):
        for z in range(v.p):
            dx, dz = x - cx, z - cz
            r = math.hypot(dx, dz * 1.12)
            if r > 5.2:
                continue
            y = y0 + 4.4 * math.sqrt(max(0, 1 - (r / 5.4) ** 2)) - dx * .34 - dz * .22
            e = a if int((math.degrees(math.atan2(dz, dx)) + 360) // 45) % 2 else b
            y = int(round(y))
            if v.dedans(x, y, z) and alea.random() > .05 * (r > 4):
                v.pose(x, y, z, e)
                if r > 4.2 and v.dedans(x, y - 1, z) and v.lire(x, y - 1, z) == 0 and alea.random() < .55:
                    v.pose(x, y - 1, z, e)
    # suspentes jusqu'à la caisse
    for x, z in ((8, 10), (10, 9), (11, 10)):
        y = 2
        while v.dedans(x, y, z) and v.lire(x, y, z) in (0, 1):
            v.pose(x, y, z, "u:corde[facing=south]"); y += 1
    tache(v, 9, 10, 2.6, 2, [("coarse_dirt", .6), ("dirt", 1)])
    if chance(v, o, part=.8):
        v.conteneur(9, 1, 10, "t5_palette_largage", "south"); v.notes["surprise"] = [{"p": [9, 1, 10], "nom": "t5_palette_largage"}]
    else:                                                                  # déjà pillée : il ne reste que le bois
        v.pose(9, 1, 10, "orange_wool"); v.pose(10, 1, 11, sl("spruce_slab")); v.pose(8, 1, 11, sl("spruce_slab"))
    v.conteneur(12, 1, 11, "t2_sac_randonnee", "south") if chance(v, None, "", .5) else v.conteneur(6, 1, 11, "t4_caisse_conserves", "south")
    v.entree(9, 13)
    herbes(v, 12, ("fern", "grass"))
