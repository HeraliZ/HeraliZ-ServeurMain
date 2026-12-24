"""Bâtiments propres aux hameaux : puits, fontaine, chai, atelier de potier, tour de garde et porte de village fortifié, maison brûlée, corons, tente de quarantaine."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from registre import batiment  # noqa: E402
from _petits import *  # noqa: E402,F401,F403

H_ = ("hameau",)


@batiment("hameau_puits", "petit", (7, 7, 7), niveau=1, zones=H_, cave=6, note="puits couvert : margelle ronde, treuil, seau")
def hameau_puits(v, alea, o):
    m, toit = choix(v, o, "mur", ["stone_bricks", "d:pierre_seche"]), choix(v, o, "toit", ["d:tuile_brune", "d:bardeau", "d:tuile_grise"])
    for x in range(7):
        for z in range(7):
            d = math.hypot(x - 3, z - 3)
            if d < 3.5:
                v.pose(x, 0, z, "cobblestone")
            if 1 <= max(abs(x - 3), abs(z - 3)) <= 1:
                v.boite(x, -5, z, x, 1, z, m)
    v.vide(3, -2, 3, 3, 1, 3); v.boite(3, -5, 3, 3, -3, 3, "water")
    for x in (1, 5):
        v.boite(x, 1, 3, x, 3, 3, "stripped_dark_oak_log")
    v.boite(1, 4, 3, 5, 4, 3, "stripped_dark_oak_log[axis=x]"); v.pose(3, 3, 3, "u:poulie[facing=south]"); v.pose(3, 2, 3, "u:seau_corde[facing=south]")
    for x in range(0, 7):
        v.pose(x, 4, 2, st(esc(toit), "south")); v.pose(x, 4, 4, st(esc(toit), "north")); v.pose(x, 5, 3, sl(dal(toit)))
    v.conteneur(5, 1, 5, "t2_seau", "south") if chance(v, None, "", .6) else None
    v.entree(3, 6)


@batiment("hameau_fontaine", "petit", (11, 7, 11), niveau=1, zones=H_, cave=2, note="fontaine de place : vasque de pierre, pilier à quatre goulots, eau croupie")
def hameau_fontaine(v, alea, o):
    c = 5
    for x in range(11):
        for z in range(11):
            d = math.hypot(x - c, z - c)
            if d < 5.4:
                v.pose(x, 0, z, "stone_bricks" if d > 4.3 else "cobblestone")
            if d < 3.45:
                v.pose(x, -1, z, "stone_bricks"); v.pose(x, 0, z, "stone_bricks"); v.pose(x, 1, z, "stone_bricks" if d > 2.6 else "water"); v.pose(x, 1, z, "stone_bricks") if d <= .9 else None
            if 2.6 < d < 3.45 and (abs(x - c) > 1 or abs(z - c) > 1):
                v.pose(x, 2, z, sl("stone_brick_slab")) if (abs(x - c) + abs(z - c)) % 2 == 0 and False else None
    v.boite(c, 1, c, c, 4, c, "chiseled_stone_bricks"); v.pose(c, 2, c, "stone_bricks"); v.pose(c, 5, c, "stone_brick_wall"); v.pose(c, 6, c, sl("stone_brick_slab"))
    for f, (dx, dz) in VEC.items():
        v.pose(c + dx, 4, c + dz, st("stone_brick_stairs", OPP[f], "top"))
    v.entree(5, 10); v.vide(0, 1, 0, 0, 1, 0)
    v.conteneur(9, 1, 2, "t1_corbeille_rue", "south"); v.pose(1, 1, 5, "d:banc_parc[facing=west]") if False else None


@batiment("hameau_chai", "commerce", (21, 14, 15), niveau=2, zones=H_, cave=6, note="chai de vigneron : cuves, pressoir, étiquetage, cave voûtée aux tonneaux")
def hameau_chai(v, alea, o):
    mur, toit = choix(v, o, "mur", ["d:pierre_seche", "brown_concrete", "d:enduit_terre"]), choix(v, o, "toit", ["d:tuile_brune", "d:tuile_grise"])
    x0, x1, z0, z1 = 2, 18, 3, 11
    # cave voûtée
    v.piece(x0, -5, z0, 14, 0, z1, mur="stone_bricks", sol="cobblestone", plafond="stone_bricks")
    for x in range(x0 + 1, 14):
        v.pose(x, -1, z0 + 1, st("stone_brick_stairs", "north", "top")); v.pose(x, -1, z1 - 1, st("stone_brick_stairs", "south", "top"))
    v.piece(x0, 0, z0, x1, 5, z1, mur=mur, sol="stone_bricks"); v.vide(x0 + 1, 5, z0 + 1, x1 - 1, 9, z1 - 1); v.murs(x0, 1, z0, x1, 1, z1, "stone_bricks")
    for x in (x0, x1):
        for z in (z0, z1):
            v.boite(x, 1, z, x, 5, z, "stone_bricks")
    v.toit_pentes(x0, z0, x1, z1, 5, esc(toit), "x", pignon=mur); combles(v, 7)
    for x in (6, 10, 14):
        v.boite(x, 5, z0 + 1, x, 5, z1 - 1, "stripped_dark_oak_log[axis=z]")
    # grand portail au sud, porte de côté, baies hautes
    v.boite(9, 0, z1, 12, 4, z1, "stone_bricks"); v.vide(10, 1, z1, 11, 3, z1); v.entree(10, z1 + 1); v.porte(x1, 1, 6, "dark_oak_door", "east"); v.entree(x1 + 1, 6, "east", principale=False)
    for x in (5, 15):
        fenetre(v, x, 2, z1, "south", 2, 2, volet="dark_oak_trapdoor")
    for x in (5, 12):
        fenetre(v, x, 3, z0, "north", 2, 1)
    v.boite(x1, 7, 7, x1, 8, 7, "glass_pane"); v.boite(x0, 7, 7, x0, 8, 7, "glass_pane")
    # cuves, pressoir au centre, table d'étiquetage
    for x in (3, 5):
        v.meuble(x, 1, 5, "cuve_inox", "south")
    v.pose(8, 1, 5, "composter[level=0]"); v.boite(8, 2, 5, 8, 3, 5, "chain"); v.pose(8, 4, 5, "stripped_dark_oak_log[axis=x]"); v.pose(7, 4, 5, "stripped_dark_oak_log[axis=x]"); v.pose(9, 4, 5, "stripped_dark_oak_log[axis=x]")
    v.boite(7, 1, 5, 7, 3, 5, "stripped_dark_oak_log"); v.boite(9, 1, 5, 9, 3, 5, "stripped_dark_oak_log")
    v.conteneur(12, 1, 4, "t2_caisse_bouteilles", "south"); v.conteneur(13, 1, 4, "t2_etagere_archives_penchee", "south"); v.conteneur(17, 1, 9, "t1_cartons_eventres", "west"); v.conteneur(16, 1, 10, "t2_bureau_renverse", "north")
    v.pose(16, 1, 4, "barrel[facing=south]"); v.pose(17, 1, 4, "barrel[facing=south]"); v.pose(17, 2, 4, "barrel[facing=south]")
    # escalier de cave
    v.volee(9, -4, 9, "west", 5, "stone_brick_stairs", 1, degager=3); v.vide(4, 0, 9, 9, 0, 9)
    for i in range(5):
        v.pose(9 - i, -4 + i, 9, st("stone_brick_stairs", "west"))
        for y in range(-3 + i, 1):
            v.pose(9 - i, y, 9, "air")
        for y in range(-4, -4 + i):
            v.pose(9 - i, y, 9, "stone_bricks")
    for x in range(4, 10):
        v.pose(x, 1, 10, "spruce_fence") if v.lire(x, 1, 10) == 1 and x not in (4,) else None
        v.pose(x, 1, 8, "spruce_fence") if v.lire(x, 1, 8) == 1 else None
    v.vide(9, 1, 9, 10, 2, 9)
    # tonneaux et casiers en bas
    for x in (4, 6, 8):
        v.pose(x, -4, 4, "barrel[facing=south]"); v.pose(x, -3, 4, "barrel[facing=south]") if x != 6 else None
    v.conteneur(5, -4, 4, "t2_tonneau", "south"); v.conteneur(10, -4, 4, "t2_casier_vin", "south"); v.conteneur(12, -4, 4, "t2_casier_vin", "south"); v.conteneur(11, -4, 10, "nourriture3_etagere_conserves_penchee", "north")
    v.pose(7, -2, 6, "lantern[hanging=true]") if v.lire(7, -1, 6) == 1 else None; v.pose(12, -4, 7, "d:lanterne_fer[pose=sol,facing=west]"); v.pose(12, 4, 7, "lantern[hanging=true]"); v.pose(12, 5, 7, "chain")
    surprise(v, o, [(13, -4, 9, "t3_coffre_chasse", "west"), (13, -4, 8, "t4_cantine", "west"), (13, -4, 9, "t4_coffre_fort_ouvert", "west")], 1)
    v.boite(8, 0, 12, 13, 0, 14, "cobblestone"); fondations(v, "stone_bricks"); herbes(v, 8, ("grass", "fern"), contre=True)


@batiment("hameau_potier", "commerce", (21, 15, 16), niveau=2, zones=H_, cave=3, note="atelier de potier : tour, étagères de poteries, grand four bouteille")
def hameau_potier(v, alea, o):
    mur, toit = choix(v, o, "mur", ["d:brique_claire", "brown_concrete", "d:enduit_terre"]), choix(v, o, "toit", ["d:tuile_brune", "d:tuile_grise"])
    x0, x1, z0, z1 = 2, 11, 3, 11
    v.piece(x0, 0, z0, x1, 5, z1, mur=mur, sol="d:carreaux_terre_cuite", plafond=None); v.murs(x0, 1, z0, x1, 1, z1, "stone_bricks"); v.vide(x0 + 1, 5, z0 + 1, x1 - 1, 9, z1 - 1)
    v.toit_pentes(x0, z0, x1, z1, 5, esc(toit), "x", pignon=mur); combles(v, 6)
    for x in (5, 8):
        v.boite(x, 5, z0 + 1, x, 5, z1 - 1, "stripped_dark_oak_log[axis=z]")
    v.porte(4, 1, z1, "dark_oak_door", "south", ouverte=True); v.entree(4, z1 + 1); v.vide(x1, 1, 7, x1, 2, 7); v.pose(x1, 0, 7, "stone_bricks")
    v.boite(6, 1, z1, 9, 1, z1, "stone_bricks"); v.boite(6, 2, z1, 9, 3, z1, "glass_pane"); fenetre(v, 5, 2, z0, "north", 2, 2); fenetre(v, x0, 2, 6, "west", 2, 2)
    v.pose(7, 1, 9, "d:table_rustique"); v.pose(6, 1, 9, "d:chaise_paillee[facing=east]"); v.pose(8, 1, 9, "grindstone[face=floor,facing=south]")
    v.conteneur(3, 1, 5, "t2_etagere_poteries", "east"); v.conteneur(3, 1, 6, "t1_etagere_poteries", "east"); v.conteneur(8, 1, 4, "t2_etagere_atelier_penchee", "south"); v.conteneur(4, 1, 4, "t1_etagere_poteries", "south")
    v.pose(7, 1, 4, "d:jarre"); v.pose(10, 1, 9, "d:petite_jarre"); v.pose(10, 1, 10, "d:jarre"); v.conteneur(3, 1, 9, "t2_sacs_engrais", "east") if False else v.conteneur(3, 1, 10, "t1_pots_peinture", "east")
    v.pose(5, 4, 7, "lantern[hanging=true]")
    # four bouteille : ventre rond, gueule à l'ouest vers l'atelier
    cx, cz = 16, 7
    for y in range(-2, 13):
        r = 3.6 if y < 5 else 3.6 - (y - 4) * .42 if y < 11 else 1.3
        for x in range(v.l):
            for z in range(v.p):
                d = math.hypot(x - cx, z - cz)
                if d <= r:
                    v.pose(x, y, z, "bricks" if d > r - 1.25 or y < 1 else "air")
    for x in range(v.l):
        for z in range(v.p):
            d = math.hypot(x - cx, z - cz)
            if 2.3 < d <= 3.6 and v.lire(x, 3, z) > 1:
                v.pose(x, 3, z, "polished_deepslate")
    v.vide(12, 1, 7, 14, 2, 7); v.boite(12, 0, 7, 14, 0, 7, "stone_bricks"); v.pose(13, 3, 7, "bricks"); v.pose(12, 1, 6, "bricks"); v.pose(12, 1, 8, "bricks"); v.pose(12, 2, 6, "bricks"); v.pose(12, 2, 8, "bricks"); v.boite(12, 3, 6, 12, 3, 8, sl("brick_slab"))
    v.boite(15, 0, 6, 17, 0, 8, "light_gray_concrete_powder"); v.pose(17, 1, 8, "d:jarre"); v.pose(16, 1, 6, "d:petite_jarre")
    surprise(v, o, [(17, 1, 7, "t4_cantine", "west"), (17, 1, 6, "t3_caisse_douane", "west"), (16, 1, 8, "t4_caisse_munitions_bois", "north")], 1)
    v.vide(16, 12, 7, 16, 12, 7) if v.dedans(16, 12, 7) else None
    buches(v, 13, 1, 12, 5, 2, "south"); v.pose(19, 1, 11, "clay"); v.pose(19, 1, 12, "clay"); v.pose(18, 1, 13, "clay"); v.pose(7, 1, 13, "d:jarre"); v.pose(8, 1, 13, "d:petite_jarre"); v.pose(10, 1, 13, "d:jarre")
    v.boite(3, 0, 12, 6, 0, 13, "cobblestone"); fondations(v, "stone_bricks"); herbes(v, 8, ("grass", "fern"), contre=True)


@batiment("hameau_tour_garde", "petit", (9, 14, 9), niveau=3, zones=H_, note="tour de garde de rescapés : pieux, tôles, projecteur, échelle")
def hameau_tour_garde(v, alea, o):
    v.notes["sol"] = "pilotis"
    e = "spruce_log"
    for x in (2, 6):
        for z in (2, 6):
            v.boite(x, 0, z, x, 9, z, e)
    for y in (3, 6):
        v.boite(3, y, 6, 5, y, 6, avec(e, axis="x")); v.boite(2, y, 3, 2, y, 5, avec(e, axis="z")); v.boite(6, y, 3, 6, y, 5, avec(e, axis="z"))
    v.boite(1, 7, 1, 7, 7, 7, "spruce_planks"); v.boite(4, 1, 2, 4, 6, 2, e)
    for y in range(1, 8):
        v.pose(4, y, 1, "ladder[facing=north]")
    v.murs(1, 8, 1, 7, 8, 7, "pink_wool"); v.vide(2, 8, 2, 6, 10, 6); v.vide(4, 8, 1, 4, 9, 1)
    for x in (2, 6):
        for z in (2, 6):
            v.boite(x, 8, z, x, 10, z, e)
    v.boite(1, 11, 1, 7, 11, 7, sl("d:tole_grise_dalle")); v.pose(4, 10, 5, "lantern[hanging=true]")
    v.boite(2, 9, 7, 2, 9, 7, "c:sacs_sable"); v.pose(5, 9, 7, "c:sacs_sable"); v.pose(6, 9, 7, "c:sacs_sable")
    v.pose(4, 8, 5, "d:chaise_metal[facing=south]"); v.conteneur(5, 8, 3, "t3_caisses_militaires_renversees" if False else "t3_sac_tactique", "west"); v.conteneur(3, 8, 5, "munitions3_casier_militaire", "east")
    surprise(v, o, [(5, 8, 5, "t5_mitrailleuse_trepied" if False else "t4_caisses_munitions", "west"), (5, 8, 5, "t5_projecteur_campagne", "north")], 1, .6)
    v.entree(3, 0, "north")


@batiment("hameau_porte", "petit", (19, 9, 7), niveau=2, zones=H_, note="porte de village fortifié : deux flancs de tôle et de pneus, vantaux ouverts, passerelle")
def hameau_porte(v, alea, o):
    """À cheval sur une route est-ouest... tournée d'un quart si la route va nord-sud : la route passe au milieu, sur 9 blocs (x = 5 à 13)."""
    v.notes["sol"], v.notes["axe_route_x"] = "pilotis", 9
    for a, b in ((0, 4), (14, 18)):
        v.boite(a, 1, 3, b, 3, 3, "pink_wool"); v.boite(a, 1, 4, b, 1, 4, "d:pneu")
        for x in (a, b):
            v.boite(x, 0, 2, x, 6 if x in (4, 14) else 4, 2, "spruce_log")
        for x in range(a, b + 1):
            v.pose(x, 4, 3, "u:barbeles[facing=south]")
    v.pose(2, 2, 4, "d:barricade[facing=south]"); v.pose(16, 2, 4, "d:barricade[facing=south]")
    # passerelle au-dessus de la route
    for x in range(4, 15):
        for z in (1, 2, 3):
            v.pose(x, 6, z, "spruce_planks" if z != 2 or True else None)
        v.pose(x, 7, 3, "pink_wool" if x % 3 else "spruce_fence"); v.pose(x, 7, 1, "spruce_fence")
    v.boite(4, 0, 1, 4, 5, 1, "spruce_log"); v.boite(14, 0, 1, 14, 5, 1, "spruce_log")
    for y in range(1, 7):
        v.pose(3, y, 1, "ladder[facing=west]")
    v.vide(4, 7, 2, 4, 8, 2); v.pose(4, 7, 1, "air"); v.pose(3, 7, 1, 0)
    # vantaux de bois repliés
    for z in (4, 5, 6):
        for x in (5, 13):
            v.boite(x, 1, z, x, 4, z, "orange_wool" if z != 6 else "spruce_planks") if x == 13 or z < 6 else None
    v.conteneur(13, 7, 2, "t3_caisse_cartouches", "west"); v.pose(9, 7, 2, "d:chaise_metal[facing=south]")
    v.conteneur(1, 1, 5, "t1_fut_brule", "south"); v.conteneur(16, 1, 5, "t1_sacs_poubelle", "south")
    v.pose(1, 2, 5, 0) if False else None; v.entree(9, 6); v.entree(2, 0, "north", principale=False)


def _brulee(v, alea, o, forme=0):
    """Maison incendiée. forme 0 : pignons mangés ; 1 : murs entiers, charpente calcinée encore debout ; 2 : rasée, cheminée seule et escalier vers rien ; 3 : grange à poteaux, tôles tombées."""
    m = choix(v, o, "mur", ["d:enduit_gris", "d:pierre_seche", "white_concrete"])
    x0, x1, z0, z1 = 2, 12, 2, 12
    n, t = champ(v, ech=3), champ(v, ech=4)
    v.boite(x0, 0, z0, x1, 0, z1, "stone_bricks"); v.vide(x0, 1, z0, x1, 7, z1)
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            v.pose(x, 0, z, "crimson_planks" if n[z, x] > -.1 else "coarse_dirt" if n[z, x] < -.55 else "warped_planks")
    def h(x, z):
        c = min(abs(x - x0), abs(x - x1)) + min(abs(z - z0), abs(z - z1))
        p = 3 - abs(z - 7) * .5 if x in (x0, x1) else 0
        if forme == 1:
            return int(max(1, min(9, 4 + (5 - abs(z - 7) if x in (x0, x1) else 0) - (2 if t[z, x] < -.45 else 1 if n[z, x] < -.4 else 0))))
        if forme == 2:
            return int(max(1, min(3, round(1.2 + .9 * t[z, x] + max(0, 1.2 - c)))))
        if forme == 3:
            return 1 if n[z, x] > -.45 else 0
        return int(max(1, min(9, round(3.6 + 1.6 * t[z, x] + max(0, 1.6 - c) + max(0, p) * (1.4 if t[7, x] > -.3 else .3)))))
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                k = h(x, z)
                for y in range(1, k + 1):
                    v.pose(x, y, z, "cobbled_deepslate" if k > 1 and (y == k and n[z, x] > -.35 or y == k - 1 and n[z, x] > .25 or y == k - 2 and n[z, x] > .6) else m)
    if forme < 3:
        k = 1 if forme == 2 else 2
        v.boite(7, 1, 3, 7, k, 6, m); v.pose(7, k + 1, 4, m); v.boite(7, 1, 9, 7, k + (forme != 2), 11, m)
    for x, z, dx in ((4, z1, 2), (9, z1, 2), (4, z0, 2), (9, z0, 2)):       # baies noircies
        for i in range(dx if forme < 2 else 0):
            v.vide(x + i, 2, z, x + i, 3, z)
    v.vide(6, 1, z1, 6, 2, z1); v.pose(6, 0, z1, "stone_bricks"); v.vide(x1, 1, 7, x1, 2, 7); v.entree(6, z1 + 1); v.entree(x1 + 1, 7, "east", principale=False)
    bois = "stripped_dark_oak_log"
    if forme == 1:                                                         # fermes calcinées, une sur trois tombée
        for x in (4, 6, 8, 10):
            tombe = x == (4 if n[7, 4] > n[7, 8] else 8)
            for i in range(5):
                if not tombe or i < 2:
                    v.pose(x, 5 + i, z0 + i, bois + "[axis=z]"); v.pose(x, 5 + i, z1 - i, bois + "[axis=z]") if not (tombe and i) else None
            v.boite(x, 5, z0 + 1, x, 5, z1 - 1, bois + "[axis=z]") if not tombe else None
        v.boite(6 if n[7, 4] > n[7, 8] else 3, 10, 7, 11 if n[7, 4] > n[7, 8] else 7, 10, 7, bois + "[axis=x]")
        for i in range(5):
            v.pose(3 + i, 1 + i // 2, 9, bois + "[axis=x]") if v.lire(3 + i, 1 + i // 2, 9) in (0, 1) else None
    elif forme == 2:                                                       # escalier qui ne mène plus nulle part
        for i in range(4):
            v.boite(3 + i, 1, 11, 3 + i, max(1, i), 11, "stone_bricks") if i else None
            v.pose(3 + i, 1 + i, 11, st("stone_brick_stairs", "east"))
        v.boite(4, 1, 6, 6, 1, 6, bois + "[axis=x]"); v.boite(9, 1, 8, 9, 1, 11, bois + "[axis=z]")
    elif forme == 3:                                                       # poteaux et sablières, tôles au sol
        for x in (2, 7, 12):
            for z in (2, 7, 12):
                v.boite(x, 1, z, x, 5 if (x + z) % 4 else 3, z, "dark_oak_log")
            v.boite(x, 6, 2, x, 6, 12, bois + "[axis=z]") if x != 7 else v.boite(x, 6, 7, x, 6, 12, bois + "[axis=z]")
        v.boite(2, 6, 7, 7, 6, 7, bois + "[axis=x]"); v.boite(2, 6, 12, 12, 6, 12, bois + "[axis=x]")
        for i in range(5):
            v.pose(8 + i // 2, 1 + i, 3 + i, bois + "[axis=z]") if v.lire(8 + i // 2, 1 + i, 3 + i) in (0, 1) else None
        for x, z in ((4, 9), (5, 9), (4, 10), (5, 10), (10, 9), (10, 10), (11, 10), (6, 11)):
            v.pose(x, 1, z, sl("d:tole_grise_dalle")) if v.lire(x, 1, z) == 1 else None
    else:
        for i in range(6):                                                 # charpente tombée en travers
            v.pose(3 + i, 1 + i // 2, 8, bois + "[axis=x]") if v.lire(3 + i, 1 + i // 2, 8) in (0, 1) else None
        for i in range(5):
            v.pose(9, 1 + i // 2 + (i > 3), 4 + i, bois + "[axis=z]") if v.lire(9, 1 + i // 2 + (i > 3), 4 + i) in (0, 1) else None
        v.boite(3, 5, 5, 6, 5, 5, bois + "[axis=x]") if v.lire(x0, 5, 5) > 1 else None
    combles(v, 5)
    # cheminée et cuisine
    if forme < 3:
        v.boite(x1, 1, 4, x1, 9, 4, "bricks"); v.pose(x1, 10, 4, "brick_wall")
        if forme == 2:
            v.boite(x1, 1, 3, x1, 4, 5, "bricks"); v.pose(x1, 5, 3, st("brick_stairs", "south")); v.pose(x1, 5, 5, st("brick_stairs", "north"))
        v.conteneur(8, 1, 3, "t1_cuisine_meuble_casse", "south"); v.meuble(9, 1, 3, "cuisine_plaques", "south"); v.conteneur(11, 1, 3, "nourriture1_refrigerateur_tombe", "west") if v.libre(11, 1, 3) and v.libre(12, 1, 3) else None
        v.conteneur(3, 1, 4, "t1_armoire_renversee", "south"); v.conteneur(11, 1, 10, "t1_cartons_eventres", "west")
    else:
        v.conteneur(4, 1, 4, "t1_etagere_garage_tombee", "south"); v.conteneur(9, 1, 11, "t2_etagere_atelier_penchee", "north"); v.conteneur(3, 1, 11, "t1_jerricans", "north")
    for x, z in ((5, 10), (10, 6), (4, 6), (10, 11), (6, 4)):
        v.pose(x, 1, z, "d:tas_charbon" if (x + z) % 3 == 0 else "d:gravats[taille=%s]" % ("moyen" if x % 2 else "petit")) if v.lire(x, 1, z) == 1 else None
    surprise(v, o, [(11, 1, 11, "t3_caisse_securite_civile", "west"), (3, 1, 10, "t4_coffre_fort_ouvert", "east") if forme == 0 else (3, 1, 10, "t3_malle_pompier", "east"), (11, 1, 8, "t3_malle_pompier", "west")], 1, .5)
    tache(v, 7, 13.4, 5.5, 1.4, [("coal_block" if False else "coarse_dirt", .7), ("dirt", 1)]); fondations(v, "cobblestone")
    herbes(v, 10, ("dead_bush", "grass", "fern"), contre=True)


@batiment("hameau_maison_brulee", "ruine", (15, 13, 15), niveau=1, zones=H_, cave=3, note="maison incendiée : pignons noircis, charpente tombée, cheminée debout, cuisine reconnaissable")
def hameau_maison_brulee(v, alea, o):
    _brulee(v, alea, o, 0)


@batiment("hameau_brulee_charpente", "ruine", (15, 13, 15), niveau=1, zones=H_, cave=3, note="maison incendiée : murs entiers, fermes calcinées encore debout contre le ciel")
def hameau_brulee_charpente(v, alea, o):
    _brulee(v, alea, o, 1)


@batiment("hameau_brulee_cheminee", "ruine", (15, 13, 15), niveau=1, zones=H_, cave=3, note="maison rasée par le feu : grande cheminée seule, escalier de pierre qui ne mène plus nulle part")
def hameau_brulee_cheminee(v, alea, o):
    _brulee(v, alea, o, 2)


@batiment("hameau_brulee_grange", "ruine", (15, 13, 15), niveau=1, zones=H_, cave=3, note="grange brûlée : poteaux noirs, sablières, tôles tombées, établi")
def hameau_brulee_grange(v, alea, o):
    _brulee(v, alea, o, 3)


@batiment("hameau_coron", "maison", (27, 12, 14), niveau=1, zones=H_ + ("mine",), cave=3, note="corons : trois petites maisons de mineurs accolées, jardinets, une vidée, une barricadée")
def hameau_coron(v, alea, o):
    mur, toit = choix(v, o, "mur", ["gray_terracotta", "d:brique_claire"]), choix(v, o, "toit", ["d:tuile_grise", "deepslate_tile"])
    z0, z1 = 2, 9
    v.piece(1, 0, z0, 25, 4, z1, mur=mur, sol="spruce_planks", plafond="spruce_planks"); v.vide(2, 5, z0 + 1, 24, 8, z1 - 1); v.murs(1, 1, z0, 25, 1, z1, "stone_bricks")
    v.toit_pentes(1, z0, 25, z1, 5, esc(toit), "x", pignon=mur); v.murs(1, 5, z0, 25, 5, z1, mur)
    etat_ = [int(k) for k in alea.permutation(3)]
    for i in range(3):
        a = 1 + 8 * i
        if i:
            v.boite(a, 1, z0 + 1, a, 9, z1 - 1, mur)
            for y in range(5, 10):
                for z in range(z0 + 1, z1):
                    if any("tuile" in v.nom_de(a, q, z) or "deepslate_tile" in v.nom_de(a, q, z) for q in range(2, y)):
                        v.pose(a, y, z, 0) if v.lire(a, y, z) > 1 and "tuile" not in v.nom_de(a, y, z) and "deepslate_tile" not in v.nom_de(a, y, z) else None
        c = etat_[i]
        v.porte(a + 2, 1, z1, ["dark_oak_door", "crimson_door", "d:porte_maison"][i], "south", ouverte=(c == 0)); v.entree(a + 2, z1 + 1, principale=(i == 0))
        fenetre(v, a + 5, 2, z1, "south", 2, 1 + 1, volet="dark_oak_trapdoor" if c != 2 else None)
        if c == 2:
            v.pose(a + 5, 2, z1 + 1, "d:barricade[facing=south]"); v.pose(a + 6, 3, z1 + 1, "d:barricade[facing=south]")
        fenetre(v, a + 3, 2, z0, "north", 2, 2); v.porte(a + 6, 1, z0, "acacia_door", "north"); v.entree(a + 6, z0 - 1, "north", principale=False)
        for x in (a + 3, a + 4):                                              # châssis de toit
            v.pose(x, 7, z1 - 1, "gray_stained_glass_pane") if False else None
        # cuisine au fond à gauche, table, poêle ; escalier raide vers la chambre sous le toit
        v.conteneur(a + 1, 1, 4, ["nourriture1_cuisine_meuble_bas", "t1_cuisine_meuble_casse", "t1_cuisine_evier"][c], "east"); v.meuble(a + 1, 1, 5, "cuisine_plaques", "east"); v.meuble(a + 5, 1, 7, "table_cuisine", "north") if c != 0 else v.meuble(a + 5, 1, 7, "table_renversee", "south")
        v.meuble(a + 4, 1, 6, "chaise_bois", "south")
        v.volee(a + 1, 1, 3, "east", 4, "spruce_stairs")
        v.conteneur(a + 7 - (i < 2 and 0), 1, 5, "t1_range_chaussures", "west") if v.libre(a + 7, 1, 5) else None
        v.meuble(a + 2, 5, 7 + 0, "lit_double" if i % 2 else "lit_simple", "north") if False else v.meuble(a + 2, 5, 7, "lit_simple", "south"); v.conteneur(a + 6, 5, 7, ["t1_armoire_renversee", "t2_valise", "t2_table_chevet"][c], "south") if c else v.conteneur(a + 5, 5, 7, "t1_armoire_renversee", "south")
        v.conteneur(a + 7, 5, 4, "t2_casier_mineur_suspendu" if c == 1 else "t1_tas_vetements", "west") if v.libre(a + 7, 5, 4) else None
        v.pose(a + 4, 3, 5, "lantern[hanging=true]") if c else None
        v.boite(a + 7, 6, z0, a + 7, 11, z0, "bricks") if i < 3 and False else None
        # jardinet
        cloture(v, [(a + 0, 10), (a + 0, 13), (a + 7, 13)], "spruce_fence", trous=((a + 2, 13), (a + 3, 13)))
        v.boite(a + 2, 0, 10, a + 2, 0, 13, "cobblestone"); 
        if c == 1:
            v.boite(a + 4, 0, 11, a + 6, 0, 11, "farmland[moisture=7]"); [v.pose(a + 4 + k, 1, 11, "potatoes[age=7]") for k in range(3)]
        elif c == 0:
            v.conteneur(a + 5, 1, 11, "t1_velo" if False else "t2_brouette", "south")
    for x in (9, 17):
        v.boite(x, 8, 5, x, 12 - 1, 5, "bricks")
    surprise(v, o, [(1 + 8 * etat_.index(2) + 4, 5, 4, "t3_coffre_chasse", "south"), (1 + 8 * etat_.index(2) + 4, 5, 4, "t4_sac_a_dos", "south")], 1, .7)
    fondations(v, "stone_bricks"); herbes(v, 8, ("grass", "fern"), contre=True)


@batiment("hameau_quarantaine", "militaire", (19, 8, 13), niveau=3, zones=H_, note="poste sanitaire de quarantaine : tente de tri, douches, barrières, sacs de corps")
def hameau_quarantaine(v, alea, o):
    t = "d:bache_kaki"
    # grande tente en demi-lune, ouverte aux deux bouts
    for x in range(3, 14):
        v.boite(x, 0, 3, x, 0, 9, "smooth_stone" if False else "coarse_dirt")
        for z, y, f in ((2, 1, "south"), (3, 2, "south"), (4, 3, "south"), (10, 1, "north"), (9, 2, "north"), (8, 3, "north")):
            v.pose(x, y, z, st(t + "_escalier", f))
        v.boite(x, 4, 5, x, 4, 7, sl(t + "_dalle")); v.vide(x, 1, 3, x, 1, 9); v.vide(x, 2, 4, x, 2, 8); v.vide(x, 3, 5, x, 3, 7)
    v.boite(3, 1, 3, 3, 2, 4, t); v.boite(3, 1, 8, 3, 2, 9, t); v.pose(3, 1, 3, t); v.pose(3, 3, 5, t); v.pose(3, 3, 7, t); v.boite(3, 2, 4, 3, 3, 4, t) if False else None
    v.entree(2, 6, "west"); v.entree(14, 6, "east", principale=False)
    v.conteneur(5, 1, 4, "soins3_etagere_medicale_penchee" if False else "soins3_chariot_soins_renverse", "east"); v.meuble(8, 1, 4, "lit_hopital", "east"); v.meuble(11, 1, 4, "lit_hopital_renverse", "east"); v.meuble(10, 1, 8, "pied_perfusion", "north") if v.libre(10, 2, 8) else None
    v.conteneur(8, 1, 8, "soins3_brancard_renverse", "east"); v.conteneur(5, 1, 8, "soins2_cartons_medicaux_eventres", "north"); v.conteneur(12, 1, 8, "t3_sac_secours", "north"); v.pose(7, 3, 6, "d:lampe_urgence")
    _t = [("grande_flaque", 9, 6), ("gouttes", 10, 6)]
    for f, x, z in _t:
        v.pose(x, 1, z, "d:tache_sang[forme=%s,facing=south,pose=sol]" % f)
    # couloir de barrières, sacs mortuaires, projecteur
    for x in (15, 16, 17):
        v.pose(x, 1, 3, "d:barrage_routier[facing=south]"); v.pose(x, 1, 9, "d:barrage_routier[facing=south]")
    for x, z in ((15, 11), (16, 11), (17, 11), (15, 12)):
        v.pose(x, 1, z, "d:sac_mortuaire[facing=south]")
    v.pose(1, 1, 2, "u:panneau_radiation") if False else None; v.pose(1, 1, 10, "u:barbeles[facing=west]"); v.pose(1, 1, 11, "u:barbeles[facing=west]"); v.pose(1, 1, 1, "u:barbeles[facing=west]")
    surprise(v, o, [(12, 1, 5, "t5_caisse_medicale_onu", "west"), (12, 1, 7, "t4_caisse_medicale", "west"), (12, 1, 5, "t5_kit_decontamination", "west")], 1, .75)
    herbes(v, 8, ("grass", "dead_bush"))
