"""Petits lieux de campagne et de montagne, en pierre : refuge, bergerie, ruine, chapelle, lavoir, source, belvédère, four à chaux, grotte, borie, verger, ponts."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from registre import batiment  # noqa: E402
from _petits import *  # noqa: E402,F401,F403
from _petits import _boule  # noqa: E402

C = ("pre", "campagne")
M = ("montagne", "sommet")


@batiment("petit_refuge", "chalet", (17, 15, 17), niveau=2, zones=M, cave=3, note="refuge de montagne : salle commune et poêle en bas, dortoir sous le toit, terrasse")
def petit_refuge(v, alea, o):
    haut = choix(v, o, "haut", ["gold_block", "d:bardage_rouge", "spruce_planks"])
    toit = choix(v, o, "toit", ["d:bardeau", "deepslate_tile", "d:bardeau"])
    x0, x1, z0, z1 = 2, 13, 3, 10
    v.piece(x0, 0, z0, x1, 4, z1, mur="granite", sol="stone_bricks", plafond="spruce_planks")
    v.boite(x0 + 1, 0, z0 + 1, x1 - 1, 0, z1 - 1, "spruce_planks")
    v.vide(x0 + 1, 5, z0 + 1, x1 - 1, 9, z1 - 1); v.murs(x0, 5, z0, x1, 6, z1, haut)
    v.boite(x0, 4, z1, x1, 4, z1, "stripped_spruce_log[axis=x]"); v.boite(x0, 4, z0, x1, 4, z0, "stripped_spruce_log[axis=x]")
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            v.pose(x, 4, z, "stripped_spruce_log[axis=z]")
    v.toit_pentes(x0, z0, x1, z1, 6, esc(toit), "x", pignon=haut)
    for x in (x0 - 1, x1 + 1):                                             # bouts de pannes sous les débords
        for z in (z0, z1):
            v.pose(x, 6, z, "stripped_spruce_log[axis=x]")
    v.porte(5, 1, z1, "dark_oak_door", "south"); v.entree(5, z1 + 1)
    v.porte(x1, 1, 8, "dark_oak_door", "east"); v.entree(x1 + 1, 8, "east", principale=False)
    for x in (8, 11):
        fenetre(v, x, 2, z1, "south", 1 if x == 11 else 2, 1, volet="dark_oak_trapdoor")
    fenetre(v, 4, 2, z0, "north", 2, 1, volet="dark_oak_trapdoor")
    for cx in (5, 10):                                                     # deux lucarnes rampantes
        v.boite(cx - 1, 7, 10, cx + 1, 8, 10, haut); v.boite(cx, 7, 10, cx, 8, 10, "glass_pane"); v.vide(cx, 7, 8, cx, 8, 9)
        for z in (8, 9):
            for x in (cx - 1, cx + 1):
                v.boite(x, 7, z, x, 8, z, haut)
        for z in range(8, 12):
            for x in range(cx - 2, cx + 3):
                v.pose(x, 9, z, sl(dal(toit)))
    fenetre(v, x0, 7, 6, "west", 2, 1); fenetre(v, x1, 7, 6, "east", 2, 1)
    # escalier droit le long du mur nord
    v.volee(8, 1, z0 + 1, "east", 4, "spruce_stairs")
    for x in range(8, 12):
        v.pose(x, 5, z0 + 2, "spruce_fence")
    # cheminée
    v.boite(1, 0, 6, 1, 4, 8, "granite"); v.boite(1, 5, 7, 1, 11, 7, "granite"); v.pose(1, 5, 6, st("granite_stairs", "south")); v.pose(1, 5, 8, st("granite_stairs", "north")); v.pose(1, 12, 7, "granite_wall")
    v.pose(2, 1, 7, "campfire[lit=false,facing=east]"); v.pose(2, 2, 7, "air"); v.pose(3, 0, 7, "stone_bricks")
    # salle commune : longue table, coin cuisine, casiers des guides
    v.boite(6, 1, 7, 9, 1, 7, "d:table_rustique")
    for x in (6, 8, 9):
        v.pose(x, 1, 8, "d:chaise_paillee[facing=north]")
    for x in (7, 9):
        v.pose(x, 1, 6, "d:chaise_paillee[facing=south]")
    v.conteneur(3, 1, 4, "t2_cuisiniere_bois", "south"); v.meuble(4, 1, 4, "cuisine_evier", "south"); v.conteneur(5, 1, 4, "t2_vaisselier", "south"); v.conteneur(6, 1, 4, "nourriture2_etagere_conserves_penchee", "south")
    v.conteneur(12, 1, 6, "t2_etagere_vetements_penchee", "west")
    v.conteneur(12, 1, 9, "t3_brancard" if False else "t2_materiel_camping", "west"); v.conteneur(3, 1, 9, "t2_caisse_bouteilles", "east")
    v.pose(7, 3, 7, "lantern[hanging=true]"); v.pose(10, 3, 6, "lantern[hanging=true]"); v.pose(11, 2, 9, "d:skis_croises[facing=north]") if "heraliz_decors:skis_croises" in B.DEFS else None
    # dortoir : couchettes de part et d'autre
    for x in (3, 6, 8):
        v.meuble(x, 5, 8, "lit_simple", "north")
    v.meuble(3, 5, 5, "lit_simple", "south"); v.meuble(5, 5, 5, "lit_simple", "south")
    v.conteneur(4, 5, 4, "t1_table_chevet", "south"); v.conteneur(12, 5, 8, "t2_sac_randonnee", "west"); v.conteneur(12, 5, 5, "t2_casiers_ecole_ouverts", "west")
    v.pose(8, 7, 7, "lantern[hanging=true]") if False else v.pose(9, 5, 9, "d:lanterne_fer[pose=sol,facing=north]")
    # terrasse dallée et muret
    v.boite(2, 0, 11, 13, 0, 14, "stone_bricks")
    muret(v, [(2, 12), (2, 14), (3, 14)], "granite", "granite_slab", 1, 0); muret(v, [(8, 14), (13, 14), (13, 12)], "granite", "granite_slab", 1, 0)
    v.pose(9, 1, 13, "d:table_rustique"); v.pose(10, 1, 13, "d:table_rustique"); v.pose(10, 1, 12, "d:banc_parc[facing=south]")
    v.pose(5, 3, 11, "d:lanterne_fer[pose=mur,facing=south]"); buches(v, 7, 1, 11, 3, 1, "south")
    surprise(v, o, [(11, 1, 9, "t3_sac_secours", "north"), (10, 5, 9, "t4_sac_infirmier", "north"), (11, 5, 9, "soins4_cartons_medicaux_eventres", "north")], 1)
    chemin(v, [(5, 14), (5.5, 17)], "gravel", 1.8)
    fondations(v, "granite"); herbes(v, 8, ("grass", "fern"), contre=True)


@batiment("petit_bergerie", "petit", (24, 9, 19), niveau=2, zones=M + C, cave=2, note="bergerie de pierre : étable, chambre du berger, enclos de murets")
def petit_bergerie(v, alea, o):
    x0, x1, z0, z1 = 2, 16, 2, 7
    v.piece(x0, 0, z0, x1, 4, z1, mur="granite", sol="coarse_dirt")
    v.boite(x0 + 1, 0, z0 + 1, 5, 0, z1 - 1, "cobblestone"); v.boite(6, 1, z0 + 1, 6, 4, z1 - 1, "granite")
    v.usure(x0, 1, z0, x1, 4, z1, "granite", "cobblestone", .10)
    v.toit_pentes(x0, z0, x1, z1, 4, "polished_andesite_stairs", "x", pignon="granite", pente=.5, debord=1)
    v.vide(x0 + 1, 4, z0 + 1, 5, 4, z1 - 1); v.vide(7, 4, z0 + 1, x1 - 1, 4, z1 - 1)
    for x in (9, 12):
        v.boite(x, 4, z0 + 1, x, 4, z1 - 1, "stripped_spruce_log[axis=z]"); v.boite(x, 1, z0 + 1, x, 3, z0 + 1, ECORCE["oak"])
    # coin écroulé du toit et du mur, au levant
    for x in range(14, 18):
        for z in range(1, 5):
            if (x - 13) + (5 - z) > 4:
                for y in range(3, 7):
                    if v.lire(x, y, z) > 1:
                        v.pose(x, y, z, "air" if x < 16 and z > 2 else 0)
    v.pose(17, 1, 3, "d:gravats[taille=grand]"); v.pose(17, 1, 4, "granite"); v.pose(18, 1, 3, sl("granite_slab")); v.pose(15, 1, 3, "d:gravats[taille=moyen]"); v.pose(16, 1, 1, sl("granite_slab"))
    # portes : chambre du berger, grande baie de l'étable
    v.porte(4, 1, z1, "dark_oak_door", "south"); v.entree(4, z1 + 1)
    v.vide(10, 1, z1, 11, 2, z1); v.boite(9, 3, z1, 12, 3, z1, "stripped_spruce_log[axis=x]"); v.entree(10, z1 + 1, principale=False)
    fenetre(v, x0, 2, 5, "west", 1, 1); fenetre(v, 8, 2, z0, "north", 1, 1, "iron_bars"); fenetre(v, 14, 2, z1, "south", 1, 1, "iron_bars")
    v.vide(6, 1, 5, 6, 2, 5)
    # la chambre
    v.meuble(3, 1, 4, "lit_simple", "south"); v.conteneur(5, 1, 4, "t2_malle", "west"); v.pose(3, 1, 6, "d:table_rustique"); v.pose(3, 2, 6, 1) if False else None
    v.pose(4, 3, 4, "lantern[hanging=true]"); v.conteneur(4, 1, 3, "nourriture1_etagere_conserves", "south") if chance(v, None, "", .5) else v.conteneur(4, 1, 3, "t2_etagere_garage", "south")
    # l'étable : litière, râtelier, barrière
    v.boite(7, 1, 3, 8, 1, 3, "hay_block"); v.pose(7, 2, 3, "hay_block[axis=x]"); v.pose(7, 1, 4, "hay_block[axis=z]")
    v.conteneur(10, 1, 3, "t2_etagere_atelier_penchee", "south"); v.conteneur(8, 1, 6, "t2_bidons_lait", "north"); v.conteneur(13, 1, 6, "t2_sacs_grain", "north"); v.pose(12, 1, 6, "oak_fence"); v.pose(12, 1, 5, "oak_fence")
    # enclos de pierre sèche, abreuvoir, portillon ouvert
    muret(v, [(2, 8), (2, 16), (6, 17), (15, 17), (21, 15), (22, 9), (20, 6), (17, 6)], "granite", "granite_slab", 1, .14, trous=((10, 17), (11, 17)))
    v.pose(9, 1, 17, "oak_fence"); v.pose(12, 1, 17, "oak_fence"); v.pose(9, 1, 16, "oak_fence_gate[facing=east,open=true]") if False else None
    tache(v, 11, 11, 6.5, 3.6, [("coarse_dirt", .45), ("dirt", .8), ("d:litiere", 1)])
    for x in (18, 19, 20):
        v.pose(x, 1, 12, sl("stone_brick_slab")) if False else None
    v.boite(17, 1, 12, 20, 1, 12, "stone_bricks"); v.boite(18, 1, 12, 19, 1, 12, "water") if False else None
    v.pose(18, 1, 12, st("stone_brick_stairs", "west", "bottom")); v.pose(19, 1, 12, st("stone_brick_stairs", "east", "bottom"))
    v.pose(5, 1, 13, "hay_block"); v.pose(5, 1, 14, "d:couche_herbe[niveau=1]") if False else None
    v.conteneur(4, 1, 12, "t2_bottes_paille", "east")
    v.entree(10, 18, principale=False)
    chemin(v, [(4, 8), (6, 11), (10.5, 14), (10.5, 19)], "coarse_dirt", 1.4)
    surprise(v, o, [(15, 1, 6, "t3_sac_carabine", "north"), (5, 1, 6, "t3_sac_chasse", "west"), (13, 1, 3, "t4_sac_marin", "south")], 1)
    fondations(v, "granite"); herbes(v, 16, ("grass", "grass", "fern"))


@batiment("petit_ruine_ferme", "ruine", (21, 12, 18), niveau=1, zones=C + M, cave=5, note="ferme en ruine : murs éventrés, cheminée debout, un frêne a poussé dans la salle, cave voûtée")
def petit_ruine_ferme(v, alea, o):
    m = choix(v, o, "mur", ["brown_concrete", "granite", "cobblestone"])
    x0, x1, z0, z1 = 2, 17, 3, 12
    # cave
    v.piece(11, -4, 4, 17, 0, 9, mur="cobblestone", sol="stone_bricks", plafond="cobblestone")
    # sol envahi
    n, t = champ(v, ech=3.5), champ(v, ech=5)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            v.pose(x, 0, z, "stone_bricks" if n[z, x] > -.15 else ("grass_block" if n[z, x] < -.4 else "coarse_dirt")); v.vide(x, 1, z, x, 5, z)
    # murs : arase déchiquetée, mais angles debout
    def arase(k, x, z):
        c = min(abs(x - x0) + abs(z - z0), abs(x - x1) + abs(z - z0), abs(x - x0) + abs(z - z1), abs(x - x1) + abs(z - z1), abs(x - 10) + min(abs(z - z0), abs(z - z1)))
        return max(1, min(7, int(round(3.1 + 2.6 * t[z, x] + max(0, 2.2 - c * .7)))))
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            v.boite(x, 1, z, x, arase(0, x, z), z, m)
    for z in range(z0 + 1, z1):
        for x in (x0, 10, x1):
            v.boite(x, 1, z, x, arase(0, x, z) if x != 10 else max(2, arase(0, x, z)), z, m)
    # baies : linteaux de bois
    for x, z, l in ((5, z1, 2), (13, z1, 2), (6, z0, 2), (14, z0, 1)):
        for i in range(l):
            v.vide(x + i, 2, z, x + i, 3, z)
            if v.lire(x + i, 4, z) > 1:
                v.pose(x + i, 4, z, "stripped_dark_oak_log[axis=x]")
    v.vide(8, 1, z1, 8, 3, z1); v.pose(8, 0, z1, "stone_bricks"); v.pose(7, 3, z1, m); v.pose(9, 3, z1, m); v.boite(7, 1, z1, 7, 3, z1, m); v.boite(9, 1, z1, 9, 3, z1, m); v.boite(7, 4, z1, 9, 4, z1, "stripped_dark_oak_log[axis=x]")
    v.vide(10, 1, 9, 10, 2, 9); v.vide(x0, 1, 6, x0, 2, 7)
    v.entree(8, z1 + 1); v.entree(x0 - 1, 6, "west", principale=False)
    # grande cheminée restée debout sur le refend
    v.boite(10, 1, 5, 10, 8, 6, m); v.boite(9, 1, 4, 9, 2, 4, m); v.boite(9, 1, 7, 9, 2, 7, m); v.boite(9, 3, 4, 9, 3, 7, sl("stone_brick_slab", "top")); v.pose(9, 1, 5, "campfire[lit=false,facing=west]"); v.pose(10, 9, 5, m)
    # poutres noircies encore en place ou tombées
    v.boite(3, 5, 6, 9, 5, 6, "stripped_dark_oak_log[axis=x]") if v.lire(x0, 4, 6) > 1 or True else None
    v.boite(11, 4, 11, 14, 4, 11, "stripped_dark_oak_log[axis=x]") if False else None
    v.boite(x0, 1, 6, x0, 5, 6, m) if False else None
    for y, x, z in ((1, 12, 7), (1, 13, 7), (2, 14, 7), (2, 15, 7), (3, 16, 7)):
        v.pose(x, y, z, "stripped_dark_oak_log[axis=x]")
    v.boite(x0, 5, 6, 2, 5, 6, m)
    v.boite(2, 1, 5, 2, 5, 5, m); v.boite(2, 3, 6, 2, 5, 6, m)
    # le frêne dans la salle, gravats, herbes
    chene(v, 5, 9, 7, 3.0, 1, "oak_wood", "birch_leaves" if chance(v, None, "", .3) else "oak_leaves")
    for x, z, g in ((3, 11, "grand"), (12, 11, "moyen"), (16, 4, "grand"), (9, 11, "petit"), (18, 10, "grand"), (1, 9, "moyen"), (15, 13, "moyen")):
        if v.dedans(x, 1, z) and v.lire(x, 1, z) in (0, 1):
            v.pose(x, 1, z, "d:gravats[taille=%s]" % g)
    for x, z in ((18, 6), (19, 7), (3, 13), (14, 14), (1, 11)):
        v.pose(x, 1, z, sl("cobblestone_slab") if x % 2 else "mossy_cobblestone") if v.lire(x, 1, z) == 0 else None
    # escalier de cave
    v.vide(11, 0, 8, 14, 0, 8)
    for i in range(4):
        v.pose(11 + i, -i, 8, st("cobblestone_stairs", "west")); v.vide(11 + i, 1 - i, 8, 11 + i, 2, 8) if i else v.vide(11, 1, 8, 11, 3, 8)
        if i < 3:
            v.boite(11 + i, -3, 8, 11 + i, -i - 1, 8, "cobblestone")
    v.conteneur(16, -3, 5, "t2_tonneau", "south"); v.conteneur(12, -3, 5, "t2_casier_vin", "south"); v.conteneur(13, -3, 5, "nourriture2_etagere_conserves_penchee", "south"); v.pose(16, -3, 8, "d:lanterne_fer[pose=sol,facing=west]")
    v.conteneur(3, 1, 5, "t2_armoire_renversee", "south")
    v.conteneur(13, 1, 4, "t1_cartons_eventres", "south"); v.conteneur(12, 1, 10, "t2_coffre_bois", "north") if v.lire(12, 1, 10) in (0, 1) else None
    surprise(v, o, [(15, -3, 5, "t4_cantine", "south"), (16, -3, 7, "t3_coffre_chasse", "west"), (15, -3, 5, "t5_casier_militaire_ouvert", "south")], 1)
    chemin(v, [(8, 13), (8.5, 15), (10, 18)], "coarse_dirt", 1.6)
    for q in range(26):
        x, z = int(alea.integers(x0, x1 + 1)), int(alea.integers(z0, z1 + 1))
        if v.lire(x, 1, z) == 1 and B.base(v.lire(x, 0, z)) in ("minecraft:grass_block", "minecraft:coarse_dirt"):
            v.pose(x, 1, z, "grass" if q % 3 else "fern")
    herbes(v, 14, ("grass", "fern", "grass"))


@batiment("petit_chapelle", "petit", (15, 19, 24), niveau=2, zones=C + M, cave=3, note="chapelle de campagne : clocher-mur, nef aux bancs repoussés, sacristie ; des familles s'y sont barricadées")
def petit_chapelle(v, alea, o):
    mur, enc = choix(v, o, "mur", [("d:enduit_blanc", "brown_concrete"), ("granite", "brown_concrete"), ("white_concrete", "stone_bricks")])
    toit = "deepslate_tile"
    x0, x1, z0, z1 = 3, 11, 6, 18                                         # nef : sept de large
    v.piece(x0, 0, z0, x1, 6, z1, mur=mur, sol="smooth_quartz")
    v.murs(x0, 1, z0, x1, 1, z1, enc)
    for x in (x0, x1):
        for z in (z0, z1):
            v.boite(x, 1, z, x, 6, z, enc)
    v.toit_pentes(x0, z0, x1, z1, 6, esc(toit), "z", pignon=mur)
    # clocher-mur sur la façade
    v.boite(5, 6, z1, 9, 12, z1, mur); v.boite(5, 6, z1, 5, 12, z1, enc); v.boite(9, 6, z1, 9, 12, z1, enc)
    v.boite(4, 12, z1, 10, 12, z1, sl("stone_brick_slab", "top")); v.boite(5, 12, z1, 9, 13, z1, enc); v.boite(5, 13, z1, 5, 15, z1, enc); v.boite(9, 13, z1, 9, 15, z1, enc); v.vide(6, 14, z1, 8, 15, z1)
    v.pose(6, 16, z1, enc); v.pose(8, 16, z1, enc); v.pose(7, 16, z1, "stripped_dark_oak_log[axis=x]"); v.pose(7, 15, z1, "bell[attachment=ceiling,facing=south]"); v.pose(5, 16, z1, st("stone_brick_stairs", "east")); v.pose(9, 16, z1, st("stone_brick_stairs", "west"))
    v.boite(6, 17, z1, 8, 17, z1, sl("stone_brick_slab"))
    # portail encadré de pierre, petit auvent, rosace
    v.boite(6, 1, z1, 6, 3, z1, enc); v.boite(8, 1, z1, 8, 3, z1, enc); v.pose(7, 3, z1, enc)
    v.porte(7, 1, z1, "d:porte_cloutee_sombre", "south", ouverte=True)
    for x in (5, 9):
        v.boite(x, 1, 20, x, 2, 20, "stripped_dark_oak_log")
    v.boite(5, 3, 19, 5, 3, 20, "stripped_dark_oak_log[axis=z]"); v.boite(9, 3, 19, 9, 3, 20, "stripped_dark_oak_log[axis=z]")
    for z in (19, 20, 21):
        v.pose(4, 3, z, st(esc(toit), "east")) ; v.pose(10, 3, z, st(esc(toit), "west"))
        v.pose(5, 4, z, st(esc(toit), "east")); v.pose(9, 4, z, st(esc(toit), "west")); v.pose(6, 5, z, st(esc(toit), "east")); v.pose(8, 5, z, st(esc(toit), "west")); v.pose(7, 6, z, sl(dal(toit)))
    v.boite(6, 4, 20, 8, 4, 20, mur); v.pose(7, 5, 20, mur)
    v.boite(6, 8, z1, 8, 10, z1, "glass_pane"); v.pose(7, 9, z1, "yellow_stained_glass_pane"); v.boite(6, 7, z1, 8, 7, z1, enc); v.boite(6, 11, z1, 8, 11, z1, enc)
    for z in (9, 13, 16):
        for x, f in ((x0, "west"), (x1, "east")):
            k = -1 if x == x0 else 1
            v.boite(x, 3, z - 1, x, 5, z - 1, ["blue_stained_glass_pane", "yellow_stained_glass_pane", "glass_pane"][(z // 3) % 3])
            v.boite(x + k, 0, z + 1 if z < 16 else z + 1, x + k, 3, z + 1, enc); v.pose(x + k, 4, z + 1, st("stone_brick_stairs", OPP[f]))
    # chevet à pans et sacristie
    v.piece(5, 0, 2, 9, 5, 6, mur=mur, sol="smooth_quartz"); v.murs(5, 1, 2, 9, 1, 6, enc); v.vide(6, 1, 3, 8, 4, 6); v.vide(4, 1, 7, 10, 5, 7)
    v.vide(6, 5, 3, 8, 5, 5)
    for x in range(4, 11):
        for z in range(1, 6):
            k = min(x - 4, 10 - x, z - 1)
            f = "south" if k == z - 1 else ("east" if k == x - 4 else "west")
            v.pose(x, 5 + k, z, st(esc(toit), f)) if v.lire(x, 5 + k, z) in (0, 1) or k == 1 else None
    v.boite(7, 3, 2, 7, 4, 2, "yellow_stained_glass_pane")
    v.piece(11, 0, 7, 14, 4, 11, mur=mur, sol="spruce_planks"); v.murs(11, 1, 7, 14, 1, 11, enc)
    for x in range(12, 15):
        v.boite(x, 5 if x < 14 else 4, 6, x, 5 if x < 14 else 4, 12, sl(dal(toit), "bottom" if x != 12 else "top"))
    v.vide(12, 4, 8, 13, 4, 10)
    v.porte(11, 1, 8, "dark_oak_door", "east"); v.porte(13, 1, 11, "dark_oak_door", "south"); v.entree(13, 12, principale=False); fenetre(v, 14, 2, 9, "east", 1, 1)
    # autel, bancs repoussés contre la porte, matelas
    v.boite(6, 1, 4, 8, 1, 4, "stone_bricks"); v.pose(6, 2, 4, "candle[candles=3]"); v.pose(8, 2, 4, "candle[candles=2]"); v.boite(6, 0, 5, 8, 0, 5, "red_wool") if False else None
    for z in (9, 11, 13):
        v.meuble(5, 1, z, "banc_eglise", "north"); v.meuble(10, 1, z, "banc_eglise", "north") if z != 11 else v.meuble(9, 1, 12, "banc_eglise", "south")
    v.meuble(9, 1, 16, "banc_eglise", "west"); v.pose(4, 1, 16, "gray_carpet"); v.pose(4, 1, 15, "gray_carpet"); v.pose(5, 1, 16, "green_carpet"); v.pose(5, 1, 15, "green_carpet")
    for z in range(7, 18):
        v.pose(7, 1, z, "red_carpet") if v.lire(7, 1, z) == 1 and alea.random() < .92 else None
    v.pose(7, 6, 11, "d:lampe_suspendue[taille=grand]"); v.conteneur(4, 1, 17, "t1_tas_vetements", "east"); v.conteneur(10, 1, 14, "soins2_cartons_medicaux_eventres", "west"); v.conteneur(4, 1, 14, "t1_valise_ouverte", "east")
    v.conteneur(13, 1, 10, "t2_armoire_chambre", "north"); v.conteneur(13, 1, 8, "t2_coffre_bois", "west")
    surprise(v, o, [(8, 1, 3, "t3_trousse_soins", "south"), (6, 1, 3, "t4_sac_infirmier", "south"), (12, 1, 8, "t4_caisse_medicale", "south")], 1)
    v.boite(5, 0, 19, 9, 0, 21, "stone_bricks"); v.entree(7, 21)
    chemin(v, [(7, 21), (7.4, 24)], "gravel", 2)
    for x, z in ((1, 12), (1, 15), (2, 19)):                                # trois vieilles pierres dressées
        v.pose(x, 1, z, "stone_brick_wall"); plante(v, x, z + 1, "oxeye_daisy")
    fondations(v, "cobblestone"); herbes(v, 12, ("grass", "fern", "grass"), contre=True)


@batiment("petit_lavoir", "petit", (17, 9, 13), niveau=1, zones=C, cave=3, note="lavoir : grand toit sur poteaux, bassin, pierres à laver, linge oublié")
def petit_lavoir(v, alea, o):
    toit = choix(v, o, "toit", ["deepslate_tile", "d:tuile_brune", "d:tuile_grise"])
    x0, x1, z0, z1 = 2, 14, 2, 9
    v.boite(x0, 0, z0, x1, 0, z1, "stone_bricks"); v.vide(x0, 1, z0, x1, 4, z1)
    # bassin : deux bacs, margelle inclinée
    v.boite(4, -1, 4, 12, -1, 7, "stone_bricks"); v.boite(5, 0, 5, 11, 0, 6, "water"); v.boite(8, 0, 5, 8, 0, 6, "stone_bricks")
    for x in range(4, 13):
        v.pose(x, 1, 4, sl("stone_brick_slab")); v.pose(x, 1, 7, st("stone_brick_stairs", "north") if x in (6, 7, 10) else sl("stone_brick_slab"))
    for z in (5, 6):
        v.pose(4, 1, z, sl("stone_brick_slab")); v.pose(12, 1, z, sl("stone_brick_slab"))
    v.pose(8, 1, 5, sl("stone_brick_slab")); v.pose(8, 1, 6, sl("stone_brick_slab"))
    # mur du fond et sa source
    v.boite(x0, 1, z0, x1, 3, z0, "brown_concrete"); v.boite(x0, 1, z0, x0, 3, 5, "brown_concrete"); v.boite(x1, 1, z0, x1, 3, 5, "brown_concrete")
    v.boite(7, 1, z0, 9, 3, z0, "stone_bricks"); v.pose(8, 2, 3, "d:tuyau[facing=south]") if False else None
    v.pose(8, 1, 3, "stone_bricks"); v.pose(8, 2, 3, st("stone_brick_stairs", "north"))
    # charpente : poteaux, sablières, toit à deux pentes
    for x in (x0, 6, 10, x1):
        v.boite(x, 1, z1, x, 3, z1, "stripped_dark_oak_log")
    v.boite(x0, 4, z0, x1, 4, z0, "stripped_dark_oak_log[axis=x]"); v.boite(x0, 4, z1, x1, 4, z1, "stripped_dark_oak_log[axis=x]")
    for x in (x0, 6, 10, x1):
        v.boite(x, 4, z0 + 1, x, 4, z1 - 1, "stripped_dark_oak_log[axis=z]")
    v.toit_pentes(x0, z0, x1, z1, 4, esc(toit), "x", pignon=None)
    for x in (x0, x1):
        for y, a, b in ((5, 3, 8), (6, 4, 7), (7, 5, 6)):
            v.boite(x, y, a, x, y, b, "spruce_planks")
    # linge, paniers, banc
    v.conteneur(13, 1, 6, "t1_chariot_linge", "west"); v.conteneur(3, 1, 7, "t1_grand_cabas", "east")
    v.pose(3, 1, 4, "d:banc_parc[facing=east]"); v.meuble(6, 1, 11, "corde_linge", "south") if chance(v, None, "", .7) else None
    v.pose(5, 1, 8, "white_carpet") if False else v.pose(10, 2, 7, 0)
    v.pose(8, 3, 6, "lantern[hanging=true]")
    v.conteneur(11, 1, 8, "t2_seau", "north") if v.libre(11, 1, 8) else None
    surprise(v, o, [(13, 1, 3, "t3_sac_secours", "west"), (13, 1, 3, "soins2_loot_medical_3", "west")], 1, .3)
    combles(v, 5)
    v.entree(8, 10); v.boite(6, 0, 10, 10, 0, 10, "cobblestone"); chemin(v, [(8, 10), (8.6, 13)], "gravel", 1.8)
    fondations(v, "stone_bricks"); herbes(v, 12, ("grass", "fern", "poppy"))


@batiment("petit_source", "petit", (15, 9, 13), niveau=1, zones=C + M + ("foret",), cave=3, note="source aménagée : niche de pierre moussue, vasque, banc sous un saule")
def petit_source(v, alea, o):
    n = champ(v, ech=4)
    h = np.zeros((v.p, v.l))
    for z in range(v.p):
        for x in range(v.l):
            t = max(0, 1 - math.hypot((x - 7) / 7.2, (z + .5) / 6.6))
            h[z, x] = 4.6 * t * t * (3 - 2 * t) + n[z, x] * .4 * min(1, t * 3)
    butte(v, h, garde=lambda x, z: 5 <= x <= 9 and z >= 4 or z >= 7)
    # niche voûtée
    m = "mossy_cobblestone"
    v.boite(5, -1, 3, 9, 4, 4, m); v.vide(6, 1, 4, 8, 2, 4); v.pose(6, 3, 4, st("mossy_cobblestone_stairs", "west", "top")); v.pose(8, 3, 4, st("mossy_cobblestone_stairs", "east", "top")); v.pose(7, 3, 4, "air")
    v.boite(4, 5, 3, 10, 5, 4, sl("mossy_cobblestone_slab")); v.pose(7, 5, 3, "stone_bricks"); v.pose(7, 5, 4, st("stone_brick_stairs", "north"))
    for x, q in ((4, 3), (10, 3), (3, 2), (11, 2)):
        v.boite(x, 0, 4, x, q, 4, m)
    v.pose(7, 3, 3, "water"); v.pose(7, 3, 4, "water[level=1]"); v.pose(7, 2, 4, "water[level=8]"); v.pose(7, 1, 4, "water[level=8]")
    # vasque demi-ronde, trop-plein vers un filet d'eau
    v.boite(5, -1, 4, 9, -1, 8, "stone_bricks"); v.boite(5, 0, 5, 9, 0, 7, "stone_bricks"); v.boite(6, 0, 5, 8, 0, 6, "water"); v.boite(6, 0, 4, 8, 0, 4, "stone_bricks"); v.pose(7, 0, 4, "water")
    for x, z in ((5, 5), (5, 6), (9, 5), (9, 6), (6, 7), (8, 7), (5, 7), (9, 7)):
        v.pose(x, 1, z, sl("stone_brick_slab"))
    v.pose(7, 0, 7, "water"); v.pose(7, 0, 8, "water"); v.pose(7, -1, 8, "gravel"); v.pose(6, 0, 8, "mossy_cobblestone"); v.pose(8, 0, 8, "mossy_cobblestone"); v.pose(7, 0, 9, "gravel"); v.pose(7, 0, 10, "gravel")
    # saule, banc, offrandes
    chene(v, 12, 8, 5, 3.0, 1, "oak_wood", "birch_leaves" if False else "oak_leaves")
    for x in range(8, 15):
        for z in range(4, 13):
            if v.dedans(x, 4, z) and "leaves" in v.nom_de(x, 5, z) and v.lire(x, 4, z) == 0 and alea.random() < .35:
                v.pose(x, 4, z, "d:mousse_pendante")
    v.pose(3, 1, 7, "d:banc_parc[facing=east]"); v.pose(3, 1, 9, "d:rocher[taille=grand]"); v.pose(10, 1, 6, "lantern")
    tache(v, 7, 9, 4, 2.4, [("moss_block", .55), ("dirt", .8)])
    v.conteneur(4, 1, 10, "t2_panier", "east"); v.conteneur(10, 1, 9, "t1_sac_a_main", "west") if chance(v, None, "", .5) else None
    surprise(v, o, [(11, 1, 5, "t3_trousse_soins", "south"), (11, 1, 6, "t3_sac_chasse", "west")], 1, .35)
    v.entree(5, 11); chemin(v, [(5, 9), (4.6, 11), (6, 13)], "coarse_dirt", 1.4)
    for x, z in ((2, 1), (5, 1), (9, 1), (12, 2), (1, 3)):
        y = int(h[z, x]) + 1
        plante(v, x, z, "fern", y) if v.lire(x, y, z) == 0 else None
    herbes(v, 14, ("fern", "grass", "azure_bluet", "fern"))


@batiment("petit_belvedere", "petit", (17, 10, 15), niveau=2, zones=M + ("cote",), cave=5, note="belvédère : terrasse ronde, kiosque, longue-vue ; un tireur s'y était installé")
def petit_belvedere(v, alea, o):
    toit = choix(v, o, "toit", ["deepslate_tile", "d:bardeau"])
    cx, cz, R = 8, 6, 6.4
    for z in range(v.p):
        for x in range(v.l):
            d = math.hypot(x - cx, z - cz)
            if d <= R:
                v.pose(x, 0, z, "stone_bricks" if d > 4.6 else "smooth_quartz" if False else "cobblestone" if d > 3.4 else "stone_bricks")
                v.vide(x, 1, z, x, 6, z)
                if d > R - 1:
                    for y in range(-4, 0):
                        v.pose(x, y, z, "stone_bricks")
                    if z < 11:
                        v.pose(x, 1, z, "stone_brick_wall")
    # kiosque : huit poteaux, toit pointu
    for x, z in ((6, 4), (10, 4), (6, 8), (10, 8), (5, 6), (11, 6)):
        v.boite(x, 1, z, x, 3, z, "stripped_dark_oak_log")
    for r in range(5):
        for x in range(cx - 4 + r, cx + 5 - r):
            for z in range(cz - 4 + r, cz + 5 - r):
                if max(abs(x - cx), abs(z - cz)) == 4 - r and not (r < 4 and abs(x - cx) == abs(z - cz) and r == 0):
                    f = "south" if z - cz == -(4 - r) else "north" if z - cz == 4 - r else "east" if x < cx else "west"
                    v.pose(x, 4 + r, z, st(esc(toit), f) if r < 4 else ple(toit))
    combles(v, 5); v.pose(cx, 9, cz, "lightning_rod")
    v.pose(cx, 7, cz, "stripped_dark_oak_log"); v.pose(cx, 6, cz, "chain"); v.pose(cx, 5, cz, "d:lampe_suspendue[taille=moyen]")
    # table d'orientation, bancs, longue-vue
    v.pose(8, 1, 2, "stone_bricks"); v.pose(8, 2, 2, sl("smooth_stone_slab")) if False else v.pose(7, 1, 2, st("stone_brick_stairs", "west", "top"))
    v.pose(9, 1, 2, st("stone_brick_stairs", "east", "top"))
    v.pose(4, 1, 8, "d:banc_parc[facing=east]"); v.pose(12, 1, 8, "d:banc_parc_casse[facing=west]")
    v.conteneur(12, 1, 4, "t1_corbeille_rue", "west"); v.pose(7, 1, 6, "d:table_rustique"); v.pose(8, 1, 6, "d:table_rustique"); v.pose(8, 1, 7, "d:chaise_paillee[facing=north]")
    v.conteneur(9, 1, 7, "t1_sacs_courses", "west")
    # le nid du tireur
    v.boite(6, 1, 1, 7, 1, 1, "c:sacs_sable") if False else None
    v.pose(4, 1, 4, "green_carpet"); v.pose(4, 1, 3, "c:sacs_sable") if v.lire(4, 1, 3) != 0 else None
    v.conteneur(5, 1, 3, "t2_sac_randonnee", "south")
    surprise(v, o, [(10, 1, 3, "t3_sac_carabine", "south"), (10, 1, 3, "t5_poste_observation", "north"), (4, 1, 5, "t4_caisses_munitions", "east")], 1, .75)
    v.entree(8, 13); v.boite(7, 0, 12, 9, 0, 13, "stone_bricks"); chemin(v, [(8, 13), (8.5, 15)], "gravel", 2)
    herbes(v, 10, ("grass", "fern"))


@batiment("petit_four_chaux", "ruine", (19, 16, 20), niveau=2, zones=C + M, cave=3, note="four à chaux : tour de pierre, gueule voûtée, rampe de chargement, rails et wagonnets")
def petit_four_chaux(v, alea, o):
    m = choix(v, o, "mur", ["cobblestone", "granite"])
    cx, cz = 9, 8
    n, k2 = champ(v, ech=4), champ(v, ech=2.6)
    # rampe de terre derrière, jusqu'à la plate-forme de chargement
    h = np.zeros((v.p, v.l))
    for z in range(7):
        for x in range(v.l):
            t = max(0, 1 - max(0, abs(x - 9 + (z - 6) * .35) - 1.6) / 5.0)
            h[z, x] = min(9.2, 2.4 + z * 1.18) * t * t * (3 - 2 * t) * min(1, (z + 1) / 1.6) + n[z, x] * .3 * (t > .1)
    # la tour : fruit marqué, arase mangée
    for y in range(-2, 13):
        R = 5.4 - .13 * max(0, y)
        for z in range(v.p):
            for x in range(v.l):
                d = math.hypot(x - cx, z - cz)
                if d <= R and y <= 10.4 + 1.9 * k2[z, x]:
                    v.pose(x, y, z, m if d > 1.7 + max(0, y - 4) * .16 or y < 1 else "air")
    v.usure(3, 1, 2, 15, 12, 14, m, "mossy_cobblestone", .10)
    for y in (4, 8):                                                       # cerclages de fer
        R = 5.4 - .13 * y
        for z in range(v.p):
            for x in range(v.l):
                d = math.hypot(x - cx, z - cz)
                if R - 1 < d <= R and v.lire(x, y, z) > 1:
                    v.pose(x, y, z, "polished_deepslate")
    butte(v, h, garde=lambda x, z: v.lire(x, 1, z) > 1)
    # avant-corps de pierre taillée et gueule voûtée
    v.boite(5, -2, 12, 13, 5, 14, "stone_bricks"); v.boite(6, 6, 12, 12, 6, 14, sl("stone_brick_slab")); v.pose(5, 5, 14, st("stone_brick_stairs", "east")); v.pose(13, 5, 14, st("stone_brick_stairs", "west"))
    v.vide(7, 1, 10, 11, 2, 14); v.vide(8, 3, 10, 10, 4, 14); v.vide(8, 1, 7, 10, 3, 10)
    for z in range(11, 15):
        v.pose(7, 3, z, st("stone_brick_stairs", "west", "top")); v.pose(11, 3, z, st("stone_brick_stairs", "east", "top"))
        v.pose(8, 4, z, st("stone_brick_stairs", "west", "top")); v.pose(10, 4, z, st("stone_brick_stairs", "east", "top"))
    v.pose(9, 5, 14, "chiseled_stone_bricks")
    v.boite(7, 0, 10, 11, 0, 14, "stone_bricks"); v.boite(8, 0, 7, 10, 0, 9, "light_gray_concrete_powder"); v.pose(9, 1, 7, "d:gravats[taille=grand]"); v.pose(8, 1, 7, "d:couche_gravier[niveau=5]")
    v.pose(7, 2, 12, "d:lanterne_fer[pose=mur,facing=east]")
    # en haut : plancher de chargement et garde-corps
    for x in (7, 11):
        for z in (4, 5):
            if v.lire(x, 9, z) > 1:
                pass
    # voie et wagonnets
    for z in range(13, 20):
        v.pose(9, 1, z, "d:rail_mine[facing=south]")
        v.pose(9, 0, z, "gravel") if z > 14 else None
    v.pose(9, 1, 18, "d:berline_charbon[facing=south]"); v.conteneur(12, 1, 17, "t2_wagonnet_renverse", "south"); v.pose(14, 1, 18, "d:tas_charbon")
    tache(v, 9, 17, 5, 2.4, [("light_gray_concrete_powder", .35), ("gravel", .7), ("coarse_dirt", 1)])
    v.conteneur(5, 1, 16, "t2_outils_jardin", "south"); v.conteneur(11, 1, 11, "t2_caisse_outils", "west"); v.conteneur(7, 1, 10, "t1_jerricans", "east")
    surprise(v, o, [(8, 1, 9, "t4_caisse_explosifs", "south"), (10, 1, 9, "t3_sac_chasse", "south"), (10, 1, 9, "t4_cantine", "south")], 1)
    v.entree(8, 17); v.entree(14, 19, principale=False)
    # arbuste au sommet, lierre, herbes folles
    for x, z in ((6, 6), (12, 10)):
        y = max([q for q in range(1, 14) if v.lire(x, q, z) > 1] or [0])
        if y > 8:
            v.pose(x, y, z, "grass_block"); buisson(v, x, z, 1.5, y + 1)
    for x in range(v.l):
        for z in range(v.p):
            for f, (dx, dz) in VEC.items():
                if v.lire(x, 5, z) == 0 and v.dedans(x + dx, 5, z + dz) and B.famille(v.lire(x + dx, 5, z + dz))[1] and k2[z, x] > .2 and z < 12:
                    for y in range(2 + int(3 * alea.random()), 9):
                        if v.lire(x, y, z) == 0 and B.famille(v.lire(x + dx, y, z + dz))[1]:
                            v.pose(x, y, z, "vine[%s=true]" % f)
                    break
    herbes(v, 16, ("fern", "grass"))
    for x, z in ((8, 1), (11, 3), (9, 4), (6, 3), (12, 2), (10, 1)):
        y = int(h[z, x]) + 1
        plante(v, x, z, "grass", y) if v.lire(x, y, z) == 0 else None


@batiment("petit_grotte", "petit", (23, 17, 21), niveau=3, zones=M + ("foret",), cave=3, note="grotte habitée : rocher creusé, foyer, couchages, réserve au fond, seconde issue")
def petit_grotte(v, alea, o):
    n, m2, mo = champ(v, ech=4.5, octaves=3), champ(v, ech=3.2), champ(v, ech=3)
    e = choix(v, o, "roche", [("stone", "andesite"), ("andesite", "tuff"), ("stone", "cobblestone")])
    top, haut = np.zeros((v.p, v.l), int), np.zeros((v.p, v.l))
    for z in range(v.p):
        for x in range(v.l):
            d = math.hypot((x - 11) / 10.8, (z - 8.6) / (8.8 if z < 9 else 9.0)) + n[z, x] * .20
            if d < 1:
                t = min(1, (1 - d) / .30)
                g = (3.2 + 5.6 * t ** .8 + 1.0 * (1 - d)) + m2[z, x] * (1.5 if t < 1 else .8)
                k = max(1, int(g))
                top[z, x] = k
                for y in range(-1, k + 1):
                    v.pose(x, y, z, e[0] if mo[z, x] + .3 * math.sin(y * 1.1 + x * .4) < .22 else e[1])
                haut[z, x] = g
    for z in range(1, v.p - 1):                                            # dessus herbeux loin des bords, mousse sur les arêtes
        for x in range(1, v.l - 1):
            k = top[z, x]
            if k >= 6 and min(top[z - 1:z + 2, x - 1:x + 2].ravel()) >= k - 1:
                r8 = int((haut[z, x] - k) * 8)
                v.pose(x, k, z, "dirt" if r8 else "grass_block")
                if r8 and v.dedans(x, k + 1, z):
                    v.pose(x, k + 1, z, "d:couche_herbe[niveau=%d]" % r8)
            elif k and m2[z, x] > .30:
                v.pose(x, k, z, "mossy_cobblestone" if k < 6 else "moss_block")
    for z in range(1, v.p - 1):                                            # arêtes cassées : la roche n'est jamais lisse
        for x in range(1, v.l - 1):
            for y in range(2, top[z, x] - 1):
                if (v.lire(x - 1, y, z) == 0 or v.lire(x + 1, y, z) == 0 or v.lire(x, y, z - 1) == 0 or v.lire(x, y, z + 1) == 0) and math.sin(x * 1.7 + y * 2.3) + math.sin(z * 1.9 - y * 1.3) > 1.35:
                    v.pose(x, y, z, 0)
    # la salle : bulles creusées, sol tassé
    def creuse(cx, cy, cz, rx, ry, rz):
        for y in range(1, 9):
            for z in range(v.p):
                for x in range(v.l):
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2 < 1 + n[z, x] * .22 and v.dedans(x, y, z) and v.lire(x, y, z) > 1:
                        v.pose(x, y, z, "air")
                        if y == 1:
                            v.pose(x, 0, z, "coarse_dirt" if mo[z, x] < .3 else "gravel")
    creuse(11, 1.4, 10, 4.6, 3.4, 3.8); creuse(11, 1.2, 15, 2.2, 2.9, 5.0); creuse(6.5, 1.2, 7.5, 3.0, 2.4, 2.6); creuse(16, 1.2, 6.5, 2.4, 2.4, 2.8); creuse(19, 1.2, 5, 4.2, 2.1, 1.3)
    v.vide(10, 1, 16, 12, 3, 20)
    for x in range(10, 13):
        for z in range(15, 21):
            v.pose(x, 0, z, "dirt") if v.lire(x, 0, z) > 1 or z < 20 else None
    # étai de bois à l'entrée, peau tendue
    for x in (9, 13):
        v.boite(x, 1, 16, x, 3, 16, "oak_log") if v.lire(x, 1, 16) > 1 or True else None
    v.boite(9, 4, 16, 13, 4, 16, "oak_log[axis=x]")
    v.entree(11, 19)
    q = [x for x in range(v.l - 1, 14, -1) if v.lire(x, 1, 5) == 1 and v.lire(x, 2, 5) == 1]
    if q:
        v.entree(q[0], 5, "east", principale=False)
    # vie dedans : feu au centre, lits, étagères, réserve
    feu(v, 11, 10); v.pose(12, 1, 12, "oak_log") if v.lire(12, 1, 12) == 1 else None
    def au_mur(x, z, nom, f, y=1):
        return v.conteneur(x, y, z, nom, f) if v.lire(x, y, z) == 1 else False
    def lit(x, z):
        if v.lire(x, 1, z) == 1 and v.lire(x, 1, z - 1) == 1:
            v.pose(x, 1, z, "d:lit_camp_militaire[facing=south]")
    lit(6, 8); lit(8, 8)
    au_mur(5, 7, "t2_coffre_bois", "east"); au_mur(7, 6, "t2_etagere_garage", "south"); au_mur(14, 11, "t2_materiel_camping", "west"); au_mur(15, 8, "t2_tonneau", "west")
    v.pose(13, 1, 8, "d:table_rustique") if v.lire(13, 1, 8) == 1 else None
    v.pose(9, 1, 7, "d:lanterne_fer[pose=sol,facing=south]") if v.lire(9, 1, 7) == 1 else None
    v.pose(16, 1, 7, "d:lanterne_fer[pose=sol,facing=south]") if v.lire(16, 1, 7) == 1 else None
    surprise(v, o, [(15, 1, 5, "t4_etagere_militaire_penchee", "south"), (16, 1, 5, "t5_casier_militaire_ouvert", "south"), (17, 1, 6, "t4_cantine_ouverte", "west"), (15, 1, 6, "t4_etagere_militaire_tombee", "south"), (16, 1, 6, "t4_sac_a_dos", "south")], 1, .8)
    tache(v, 11, 19, 3.4, 1.8, [("dirt", .7), ("d:litiere", 1)])
    for i in range(24):
        x, z = int(alea.integers(1, v.l - 1)), int(alea.integers(1, v.p - 1))
        y = top[z, x] + 1
        if top[z, x] >= 5 and v.nom_de(x, y - 1, z).startswith("minecraft:grass_block"):
            v.pose(x, y, z, "grass" if i % 3 else "fern") if v.lire(x, y, z) == 0 else None
    if chance(v, None, "", .85):
        for x, z in ((8, 6), (14, 9), (11, 5), (6, 9), (12, 7), (9, 8)):
            if top[z, x] >= 6 and v.nom_de(x, top[z, x], z).startswith("minecraft:grass_block"):
                sapin(v, x, z, 5, 1.8, top[z, x] + 1) if top[z, x] + 6 < v.h else None
                break
    cailloux(v, ((3, 17), (19, 16), (7, 19), (20, 10)), "grand"); herbes(v, 8, ("fern", "grass"))


@batiment("petit_borie", "petit", (13, 9, 13), niveau=1, zones=C + M, cave=2, note="cabane de pierre sèche en ruche, banc de pierre, muret et jarre à eau")
def petit_borie(v, alea, o):
    m = choix(v, o, "mur", ["polished_andesite", "polished_andesite", "granite"])
    cx, cz = 6, 6
    r = [4.2, 4.2, 4.1, 3.8, 3.2, 2.4, 1.4]
    for y in range(-2, 8):
        R = r[min(max(y - 1, 0), 6)]
        for z in range(v.p):
            for x in range(v.l):
                d = math.hypot(x - cx, z - cz)
                if d <= R:
                    v.pose(x, y, z, "air" if d < R - 1.35 and 1 <= y <= 5 else (m if y != 0 or d > 2.7 else "coarse_dirt"))
    for z in range(v.p):
        for x in range(v.l):
            for y in range(2, 8):                                          # adouci par des dalles
                if v.lire(x, y, z) == 0 and v.lire(x, y - 1, z) > 1 and "slab" not in v.nom_de(x, y - 1, z) and any(v.dedans(x + a, y, z + b) and v.lire(x + a, y, z + b) > 1 and "slab" not in v.nom_de(x + a, y, z + b) for a, b in VEC.values()):
                    v.pose(x, y, z, sl(m + "_slab"))
    v.pose(cx, 8, cz, sl(m + "_slab")) if v.lire(cx, 7, cz) > 1 and v.dedans(cx, 8, cz) else None
    # porte basse au sud : linteau massif
    v.vide(6, 1, 8, 6, 2, 11); v.boite(5, 3, 10, 7, 3, 10, "stripped_dark_oak_log[axis=x]"); v.pose(6, 3, 9, m); v.boite(5, 1, 10, 5, 2, 10, "stone_bricks"); v.boite(7, 1, 10, 7, 2, 10, "stone_bricks"); v.pose(6, 0, 9, m); v.pose(6, 0, 10, m)
    v.entree(6, 11); v.pose(3, 2, 6, "air"); v.pose(2, 2, 6, "air"); v.pose(4, 2, 6, "air")
    v.conteneur(5, 1, 4, "t2_malle", "south") if v.lire(5, 1, 4) == 1 else None
    v.conteneur(7, 1, 4, "t2_panier", "south") if v.lire(7, 1, 4) == 1 else None
    v.pose(8, 1, 6, "hay_block") if v.lire(8, 1, 6) == 1 else None; v.pose(4, 1, 7, "d:lanterne_fer[pose=sol,facing=east]") if v.lire(4, 1, 7) == 1 else None
    surprise(v, o, [(6, 1, 4, "t3_sac_chasse", "south"), (6, 1, 4, "t3_caisse_cartouches", "south")], 1, .5)
    muret(v, [(9, 11), (12, 9), (12, 4)], m, m + "_slab", 1, .2); v.pose(9, 1, 10, st(m + "_stairs", "north")) if v.lire(9, 1, 10) == 0 else None
    v.pose(3, 1, 11, "d:jarre") if v.lire(3, 1, 11) == 0 else None
    chemin(v, [(6, 10), (6.3, 13)], "coarse_dirt", 1.3); herbes(v, 14, ("grass", "grass", "poppy", "fern"))


@batiment("petit_verger", "petit", (21, 8, 17), niveau=1, zones=C, note="verger abandonné : pommiers taillés, échelle, cagettes, épouvantail")
def petit_verger(v, alea, o):
    for i, x in enumerate((4, 10, 16)):
        for j, z in enumerate((4, 11)):
            a, b = x + int(alea.integers(-1, 2)), z + int(alea.integers(-1, 2))
            if (i, j) == (1, 1):
                tronc_couche(v, a - 1, b, "x", 3, "oak_log"); buisson(v, a + 3, b, 1.6)
                continue
            for y in (1, 2):
                v.pose(a, y, b, "mud_brick_wall")
            v.pose(a, 3, b, "oak_wood")
            _boule(v, a, 4.4, b, 2.3, "oak_leaves" + FEUILLE, .8)
            for _ in range(5):                                             # fruits tombés
                p, q = a + int(alea.integers(-2, 3)), b + int(alea.integers(-2, 3))
                plante(v, p, q, "poppy" if False else "grass") if alea.random() < .5 else None
    v.boite(5, 1, 6, 5, 3, 6, "d:echelle_bois_brut[facing=south]") if v.lire(5, 1, 6) == 0 else None
    v.conteneur(7, 1, 7, "t2_caisses_pommes", "south"); v.conteneur(8, 1, 8, "t2_caisse_ferme", "south"); v.conteneur(12, 1, 7, "t2_brouette", "south")
    v.pose(13, 1, 13, "spruce_fence"); v.pose(13, 2, 13, "u:echaf_croix[facing=south]"); v.pose(13, 3, 13, "d:petite_jarre")
    cloture(v, [(0, 1), (20, 1), (20, 15), (0, 15), (0, 1)], "spruce_fence", trous=[(x, 15) for x in (9, 10, 11)] + [(20, 6), (20, 7), (0, 10), (3, 1), (4, 1)])
    chemin(v, [(10, 16), (10.4, 12), (9, 8)], "coarse_dirt", 1.3)
    surprise(v, o, [(18, 1, 3, "t3_sac_chasse", "west")], 1, .3)
    v.entree(10, 16); herbes(v, 26, ("grass", "grass", "oxeye_daisy", "poppy"))


@batiment("petit_pont_bois", "petit", (7, 8, 19), niveau=1, zones=("sentier",), cave=7, note="pont de rondins sur un ruisseau, garde-corps, une planche manquante")
def petit_pont_bois(v, alea, o):
    v.notes["sol"], v.notes["ruisseau"], v.notes["creux"] = "eau", 7, 4
    e = ECORCE[choix(v, o, "bois", ["oak", "spruce"])]
    # culées de pierre
    for z0, z1 in ((0, 4), (14, 18)):
        v.boite(1, -5, z0 if z0 else 2, 5, -1, z1 if z0 == 0 else 16, "cobblestone")
        v.boite(1, 0, z0, 5, 0, z1, "coarse_dirt"); v.boite(2, 0, z0, 4, 0, z1, "dirt")
    # tablier légèrement bombé : dalles hautes, puis pleins au milieu
    for z in range(3, 16):
        d = min(z - 3, 15 - z)
        for x in range(1, 6):
            if d < 2:
                v.pose(x, 0, z, "spruce_planks"); y = 0
            elif d < 4:
                v.pose(x, 1, z, sl("spruce_slab")); v.pose(x, 0, z, 0) if v.lire(x, 0, z) else None
            else:
                v.pose(x, 1, z, sl("spruce_slab", "top"))
    for x in (1, 5):
        v.boite(x, 0, 4, x, 0, 14, "stripped_spruce_log[axis=z]")
        for z in (3, 6, 9, 12, 15):
            y = 1 if min(z - 3, 15 - z) < 2 else 2
            v.boite(x, 1, z, x, y + (0 if y == 1 else 0), z, e)
            v.pose(x, y, z, e)
        for z in range(4, 15):
            if z % 3:
                v.pose(x, 1 if min(z - 3, 15 - z) < 2 else 2, z, "spruce_fence")
    # pieux dans le lit
    for x in (1, 5):
        for z in (7, 11):
            v.boite(x, -7, z, x, -1, z, e)
    for z in (7, 11):
        v.boite(2, -1, z, 4, -1, z, "stripped_spruce_log[axis=x]")
    if chance(v, None, "", .6):
        v.pose(3, 1, 10, 0) if False else v.pose(4, 1, 8, "air")
    v.conteneur(2, 1, 1, "t2_sac_randonnee", "south") if chance(v, None, "", .4) else None
    if chance(v, None, "", .35):
        v.conteneur(4, 1, 17, "t2_caisse_peche", "north")
    v.entree(3, 18); v.entree(3, 0, "north", principale=False)


@batiment("petit_passerelle", "petit", (7, 9, 25), niveau=1, zones=("ravin",), cave=6, note="passerelle suspendue au-dessus d'un ravin, planches qui manquent")
def petit_passerelle(v, alea, o):
    v.notes["sol"], v.notes["ruisseau"], v.notes["creux"] = "eau", 15, 9
    for z0, z1, zp in ((0, 3, 3), (21, 24, 21)):                            # têtes de pont : massifs de pierre et portiques
        v.boite(1, -4, z0, 5, -1, z1, "cobblestone"); v.boite(1, 0, z0, 5, 0, z1, "cobblestone"); v.boite(2, 0, z0, 4, 0, z1, "dirt")
        for x in (1, 5):
            v.boite(x, 1, zp, x, 5, zp, "spruce_log"); v.pose(x, 1, z0 if z0 == 0 else z1, "granite_wall")
        v.boite(1, 5, zp, 5, 5, zp, "stripped_spruce_log[axis=x]")
    manque = set(int(q) for q in alea.choice(np.arange(6, 19), 3, replace=False))
    for z in range(4, 21):
        t = abs(z - 12) / 8.0
        c = -2.0 * (1 - t * t)                                              # chaînette
        y, haut = math.floor(c + .001), (c - math.floor(c + .001)) >= .5
        y = int(y) + 0
        for x in (2, 3, 4):
            if z in manque and x == 3 + (z % 3 - 1):
                continue
            v.pose(x, y, z, sl("spruce_slab", "top" if haut else "bottom"))
        for x in (1, 5):                                                    # câbles porteurs et montants
            q = int(round(y + 1 + (1.2 + 2.2 * t * t)))
            v.pose(x, max(y + 1, min(5, q)), z, "chain[axis=z]")
            for w in range(y + 1, max(y + 1, min(5, q))):
                if z % 2 == 0:
                    v.pose(x, w, z, "u:corde[facing=south]")
            v.pose(x, y, z, sl("spruce_slab", "top" if haut else "bottom")) if z % 4 == 0 else None
    v.entree(3, 24); v.entree(3, 0, "north", principale=False)
    if chance(v, None, "", .5):
        v.conteneur(4, 1, 1, "t2_sac_randonnee", "south")
