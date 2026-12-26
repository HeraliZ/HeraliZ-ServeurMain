"""Quatre fermes complètes, chacune autour de sa cour : elles assemblent les bâtiments de maisons_fermes.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import maisons_fermes  # noqa: E402,F401
from registre import batiment, construire  # noqa: E402
from _maisons import *  # noqa: E402,F401,F403

ZF = maisons_fermes.ZF


def bat(v, nom, alea, x, z, q=0, **o):
    """Colle un bâtiment de ferme, tourné de q quarts (0 : façade au sud, 1 : à l'ouest, 2 : au nord, 3 : à l'est)."""
    w = construire(nom, int(alea.integers(1, 9999)), **o)
    v.coller(w, x, 0, z, q)
    return w


def cour(v, x0, z0, x1, z1, part=.55):
    """Sol de cour : gravier et terre battue par plaques, herbe au bord."""
    m, n = v.taches((z1 - z0 + 1, x1 - x0 + 1), part, 3.0), v.taches((z1 - z0 + 1, x1 - x0 + 1), .35, 2.5)
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            if v.dedans(x, 0, z) and v.lire(x, 0, z) == 0:
                a, b = m[z - z0, x - x0], n[z - z0, x - x0]
                bord = min(x - x0, x1 - x, z - z0, z1 - z) < 1
                v.pose(x, 0, z, "grass_block" if bord and b else "gravel" if a else "coarse_dirt" if b else "dirt")
                if v.lire(x, -1, z) == 0:
                    v.pose(x, -1, z, "dirt")


def puits(v, x, z):
    v.murs(x - 1, 1, z - 1, x + 1, 1, z + 1, "cobblestone"); v.boite(x, 0, z, x, 0, z, "water"); v.pose(x, 1, z, "air"); v.pose(x, -1, z, "cobblestone")
    v.murs(x - 1, 0, z - 1, x + 1, 0, z + 1, "cobblestone")
    for a in (x - 1, x + 1):
        v.boite(a, 2, z, a, 3, z, "spruce_fence")
    for a in range(x - 1, x + 2):
        for b in (z - 1, z, z + 1):
            v.pose(a, 4, b, sl("spruce_slab") if b != z else "spruce_planks")
    v.pose(x, 3, z, "chain[axis=y]"); v.pose(x, 2, z, "air")


def abreuvoir(v, x, z, l=3, axe="x"):
    """Auge en pierre pleine d'eau."""
    X1, Z1 = (x + l + 1, z + 2) if axe == "x" else (x + 2, z + l + 1)
    v.boite(x, 1, z, X1, 1, Z1, "stone_bricks"); v.boite(x + 1, 1, z + 1, X1 - 1, 1, Z1 - 1, "water")


def fumier(v, x, z, l=4, p=3):
    for a in range(l):
        for b in range(p):
            v.pose(x + a, 1, z + b, "podzol" if (a + b) % 3 else "hay_block[axis=x]")
            if 0 < a < l - 1 and b < p - 1:
                v.pose(x + a, 2, z + b, "podzol")


def muret(v, pts, trous=(), m="d:pierre_seche", dessus="cobblestone_slab", h=1, ecroule=.10):
    """Mur bas en pierre sèche avec sa couvertine ; quelques pierres tombées."""
    for (a, b), (c, d) in zip(pts, pts[1:]):
        n = max(abs(c - a), abs(d - b), 1)
        for k in range(n + 1):
            x, z = round(a + (c - a) * k / n), round(b + (d - b) * k / n)
            if (x, z) in trous or not v.dedans(x, 1, z) or not v.libre(x, 1, z):
                continue
            bas = v.alea.random() < ecroule
            if v.lire(x, 0, z) == 0:
                v.pose(x, 0, z, m)
            for y in range(1, h + 1):
                if not (bas and y == h):
                    v.pose(x, y, z, m)
            v.pose(x, h if bas else h + 1, z, sl(dessus))


def portail(v, x0, x1, z, m="d:pierre_seche"):
    """Deux piliers et une barrière ouverte."""
    for x in (x0, x1):
        v.boite(x, 0, z, x, 2, z, m); v.pose(x, 3, z, sl("cobblestone_slab"))
    v.pose(x0 + 1, 1, z, "spruce_fence_gate[facing=south,open=true]"); v.pose(x1 - 1, 1, z, "spruce_fence_gate[facing=south,open=true]")


@batiment("ferme_longere", "ferme", (46, 17, 38), niveau=1, zones=ZF, cave=3, variantes=4, note="ferme complète : longère, grange à foin, hangar à tracteur, poulailler, puits")
def ferme_longere(v, alea, o):
    bat(v, "ferme_longere_seule", alea, 4, 0, 0, **({"palette": o["palette"]} if "palette" in o else {}))
    bat(v, "ferme_grange", alea, 0, 17, 3)
    bat(v, "ferme_hangar", alea, 33, 17, 1)
    bat(v, "ferme_poulailler", alea, 34, 2, 0)
    cour(v, 19, 12, 33, 35)
    cour(v, 3, 12, 18, 16, .3)
    cour(v, 34, 12, 40, 16, .3)
    puits(v, 25, 21)
    fumier(v, 21, 30)
    muret(v, [(19, 36), (34, 36), (34, 34)], trous=[(x, 36) for x in range(25, 30)])
    portail(v, 24, 30, 36)
    v.conteneur(29, 1, 14, "t2_ruche", "south"); v.conteneur(31, 1, 14, "t2_ruche", "south")
    v.entree(27, 37, "south", 1)
    fondations(v)


@batiment("ferme_cour", "ferme", (46, 19, 44), niveau=1, zones=ZF, cave=3, variantes=4, note="ferme complète en U : maison, grande grange, étable et silo autour de la cour")
def ferme_cour(v, alea, o):
    bat(v, "ferme_grange", alea, 14, 0, 0)
    bat(v, "ferme_etable", alea, 31, 4, 3)
    bat(v, "ferme_maison_seule", alea, 0, 20, 3)
    bat(v, "ferme_silo", alea, 33, 29, 1)
    cour(v, 17, 20, 32, 41)
    cour(v, 30, 26, 44, 29, .4)
    abreuvoir(v, 27, 22, 3, "x")
    fumier(v, 38, 38, 5, 3)
    v.conteneur(21, 1, 36, "vehicules_tracteur_1_gris" if alea.random() < .5 else "vehicules_pick_up", "west")
    v.conteneur(14, 1, 17, "t2_clapier", "west") if v.libre(14, 1, 17) else None
    muret(v, [(17, 42), (44, 42), (44, 40)], trous=[(x, 42) for x in range(23, 28)], h=2)
    portail(v, 22, 28, 42)
    v.entree(25, 43, "south", 1)
    fondations(v)


@batiment("ferme_laitiere", "ferme", (52, 19, 38), niveau=1, zones=ZF, cave=3, variantes=4, note="ferme laitière : longue étable, deux silos, hangar ouvert, maison en brique claire, pré clôturé")
def ferme_laitiere(v, alea, o):
    bat(v, "ferme_etable", alea, 10, 0, 0, palette=0)
    bat(v, "ferme_silo", alea, 32, 1, 3); bat(v, "ferme_silo", alea, 41, 1, 3)
    bat(v, "ferme_hangar", alea, 38, 15, 1)
    bat(v, "ferme_maison_seule", alea, 0, 18, 3, palette=2)
    for x in range(3, 11):                                               # chemin de l'étable
        for z in (3, 4, 5, 6, 7):
            if v.lire(x, 0, z) == 0:
                v.pose(x, 0, z, "gravel" if (x + z) % 4 else "coarse_dirt")
    cour(v, 17, 12, 38, 33)
    cour(v, 3, 8, 10, 17, .4)
    v.boite(28, 0, 1, 32, 0, 3, "gravel")
    abreuvoir(v, 20, 14, 4, "x")
    v.conteneur(29, 1, 14, "t2_bidons_lait", "south"); v.conteneur(30, 1, 14, "t2_bidons_lait", "south")
    # citerne de lait posée dans la cour
    v.conteneur(26, 1, 25, "vehicules_camion_citerne_vert", "west")
    cloture(v, [(17, 34), (17, 36), (38, 36), (38, 33)], "spruce_fence", trous=[(x, 36) for x in range(25, 30)])
    v.boite(25, 0, 36, 29, 0, 37, "gravel")
    v.entree(27, 37, "south", 1)
    fondations(v)


@batiment("ferme_pigeonnier_murs", "ferme", (44, 19, 42), niveau=2, zones=ZF, cave=3, variantes=4, note="ferme fortifiée : hauts murs, porche, pigeonnier d'angle, longère, grange ; cour fermée facile à défendre")
def ferme_pigeonnier_murs(v, alea, o):
    bat(v, "ferme_longere_seule", alea, 7, 1, 0, palette=1)
    bat(v, "ferme_grange", alea, 23, 19, 1)
    bat(v, "ferme_pigeonnier", alea, 2, 16, 3)
    cour(v, 3, 14, 40, 38)
    # enceinte haute, couverte de dalles, porche au sud
    for (a, b), (c, d) in (((2, 2), (2, 39)), ((2, 39), (41, 39)), ((41, 39), (41, 2)), ((41, 2), (36, 2)), ((2, 2), (7, 2))):
        n = max(abs(c - a), abs(d - b))
        for k in range(n + 1):
            x, z = a + (c - a) * k // n, b + (d - b) * k // n
            if v.libre(x, 2, z):
                v.boite(x, 0, z, x, 3, z, "d:pierre_seche"); v.pose(x, 4, z, sl("cobblestone_slab"))
    v.vide(12, 1, 39, 15, 4, 39); v.boite(12, 0, 38, 15, 0, 40, "cobblestone")
    for x in (11, 16):
        v.boite(x, 0, 38, x, 5, 40, "stone_bricks")
    v.boite(11, 5, 38, 16, 5, 40, "spruce_log[axis=x]")
    for z in range(37, 42):
        k = abs(z - 39)
        for x in range(10, 18):
            v.pose(x, 7 - k + (1 if k == 0 else 0) if k else 7, z, "d:tuile_brune" if k == 0 else st("d:tuile_brune_escalier", "south" if z < 39 else "north"))
    v.boite(11, 6, 39, 16, 6, 39, "d:pierre_seche"); v.pose(12, 4, 39, st("stone_brick_stairs", "west", "top")); v.pose(15, 4, 39, st("stone_brick_stairs", "east", "top"))
    puits(v, 16, 27)
    # potager dans l'angle, tonneaux, charrette
    for x in range(4, 10):
        for z in range(30, 36):
            v.pose(x, 0, z, "farmland[moisture=7]" if x % 3 else "coarse_dirt")
            if x % 3 and alea.random() < .75:
                v.pose(x, 1, z, ("carrots", "potatoes", "wheat")[z % 3] + "[age=7]")
    v.conteneur(12, 1, 33, "t2_brouette", "south"); v.conteneur(35, 1, 15, "t2_tonneau", "south"); v.conteneur(36, 1, 15, "t2_tonneau", "south"); v.conteneur(4, 1, 28, "t2_coffre_jardin", "east")
    v.entree(13, 40, "south", 1)
    fondations(v)


@batiment("ferme_en_ruine", "ferme", (46, 17, 38), niveau=2, zones=ZF, cave=3, variantes=4, note="ferme abandonnée depuis longtemps : longère éventrée, grange au toit crevé, arbre couché dans la cour, un survivant dans le fenil")
def ferme_en_ruine(v, alea, o):
    import _degats as D
    bat(v, "ferme_longere_seule", alea, 4, 0, 0, degats=3)
    bat(v, "ferme_grange", alea, 0, 17, 3, degats=2)
    bat(v, "ferme_pigeonnier", alea, 35, 22, 1)
    cour(v, 19, 12, 34, 35, .3)
    cour(v, 3, 12, 18, 16, .2)
    puits(v, 25, 21)
    muret(v, [(19, 36), (45, 36), (45, 14), (33, 14)], trous=[(x, 36) for x in range(25, 30)], ecroule=.45)
    from _arbres3d import arbre as modele
    for x, z, k in ((38, 17, 2), (30, 33, 2), (22, 28, 2)):               # la cour redevient bois : arbres modelés seulement
        modele(v, x, 1, z, "chene", k, None, alea) if v.libre(x, 1, z) else None
    D.arbre_couche(v, (40, 1, 33), (18, 4, 24), diametre=2, feuillage=0, lianes=0)
    v.conteneur(31, 1, 15, "t2_brouette", "south"); v.conteneur(23, 1, 31, "t1_fut_brule", "south")
    v.entree(27, 37, "south", 1)
    fondations(v)
