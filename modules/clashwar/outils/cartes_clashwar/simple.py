"""Shapes of the five ClashWar places, version of 24/12 (owner: "simple but clean"): few objects, each one useful, three or four materials
per place, straight walls, plain grounds.

A generator (generer_*.py) calls K.init() (xl_carte: grid and mirrored writer), builds the north half with these shapes, and ends with
K.construire_carte(). Everything is written twice: as given, and turned by 180 degrees for the other team.

Heights that matter in a fight: a cover is 1.5 high (hides a crouched player, a standing one shoots over it) or 2 to 3 high (hides a
standing player). Nothing between: no step to hop on, no corner to get stuck in.
"""
import xl_carte as K
import xl_lib as xl
from xl_lib import dalle, etat, marche, oriente
from xl_formes import C, D, G, M, S, U, LUMIERE, garde_corps  # noqa: F401 (used by the generators through `from simple import *`)

COTES = {"n": "north", "s": "south", "o": "west", "e": "east"}


def pose(x, y, z, b):
    K.W.set(x, y, z, b)


def bloc(x0, y0, z0, x1, y1, z1, b):
    K.W.fill(x0, y0, z0, x1, y1, z1, b)


def vide(x0, y0, z0, x1, y1, z1):
    K.W.clear(x0, y0, z0, x1, y1, z1)


# ------------------------------------------------------------------------------------------------ grounds
def terrain(mat, sous=M + "dirt"):
    """One plain ground for the whole map (two layers)."""
    for x in range(K.SX):
        for z in range((K.SZ + 1) // 2):
            pose(x, G - 1, z, sous)
            pose(x, G, z, mat)


def sol(x0, z0, x1, z1, mat, bordure=None):
    """Plain rectangle of ground, with a kerb one block wide around it (flat: nothing to trip on)."""
    bloc(x0, G, z0, x1, G, z1, mat)
    if bordure:
        for x in range(x0, x1 + 1):
            pose(x, G, z0, bordure)
            pose(x, G, z1, bordure)
        for z in range(z0, z1 + 1):
            pose(x0, G, z, bordure)
            pose(x1, G, z, bordure)


# ------------------------------------------------------------------------------------------------ covers
def couvert(x0, z0, x1, z1, haut, mat, chaperon=M + "smooth_stone"):
    """Straight cover, 1.5 (haut=1.5), 2 or 3 blocks high; a thin coping on the ones a player cannot see over."""
    h = int(haut)
    bloc(x0, S, z0, x1, S + h - 1, z1, mat)
    if haut != h or chaperon:
        bloc(x0, S + h, z0, x1, S + h, z1, dalle(chaperon, "bottom"))


def caisse(x, z, cote=2, haut=2, mat=M + "orange_wool"):
    bloc(x, S, z, x + cote - 1, S + haut - 1, z + cote - 1, mat)


# ------------------------------------------------------------------------------------------------ buildings
def batiment(x0, z0, x1, z1, haut, mur, socle, angle, sol_, ouvertures=(), fenetres=(), pas=0, toit=None, couronne=None):
    """Plain rectangular building: base course, walls, corner posts (and one post every `pas` blocks), floor, openings.
    ouvertures: (side, a, b, height) from the ground; fenetres: (side, a, b, y0, y1), bare openings from y S + y0 to S + y1.
    toit: flat roof material at y S + haut with a low parapet `couronne`."""
    for y in range(S, S + haut):
        for x in range(x0, x1 + 1):
            for z in (z0, z1):
                poteau = x in (x0, x1) or (pas and (x - x0) % pas == 0 and (x1 - x) >= pas // 2)
                pose(x, y, z, angle if poteau else socle if y == S else mur)
        for z in range(z0, z1 + 1):
            for x in (x0, x1):
                poteau = z in (z0, z1) or (pas and (z - z0) % pas == 0 and (z1 - z) >= pas // 2)
                pose(x, y, z, angle if poteau else socle if y == S else mur)
    bloc(x0 + 1, G, z0 + 1, x1 - 1, G, z1 - 1, sol_)
    vide(x0 + 1, S, z0 + 1, x1 - 1, S + haut - 1, z1 - 1)
    if toit:
        bloc(x0, S + haut, z0, x1, S + haut, z1, toit)
        if couronne:
            for x in range(x0, x1 + 1):
                for z in (z0, z1):
                    pose(x, S + haut, z, couronne)
                    pose(x, S + haut + 1, z, dalle(couronne, "bottom"))
            for z in range(z0, z1 + 1):
                for x in (x0, x1):
                    pose(x, S + haut, z, couronne)
                    pose(x, S + haut + 1, z, dalle(couronne, "bottom"))
    for (c, a, b, h) in ouvertures:
        percer(x0, z0, x1, z1, c, a, b, 0, h - 1, sol_)
    for (c, a, b, y0, y1) in fenetres:
        percer(x0, z0, x1, z1, c, a, b, y0, y1)


def percer(x0, z0, x1, z1, c, a, b, y0, y1, seuil=None):
    if c in "ns":
        z = z0 if c == "n" else z1
        vide(a, S + y0, z, b, S + y1, z)
        if seuil:
            bloc(a, G, z, b, G, z, seuil)
    else:
        x = x0 if c == "o" else x1
        vide(x, S + y0, a, x, S + y1, b)
        if seuil:
            bloc(x, G, a, x, G, b, seuil)


def toit_pente(x0, z0, x1, z1, y, mat, pignon, axe="x", debord=1):
    """Low pitched roof, half a block up per block, closed, ridge along `axe`; gables filled with `pignon`."""
    if axe == "x":
        a0, a1, u0, u1 = z0 - debord, z1 + debord, x0 - debord, x1 + debord
    else:
        a0, a1, u0, u1 = x0 - debord, x1 + debord, z0 - debord, z1 + debord
    for a in range(a0, a1 + 1):
        k = min(a - a0, a1 - a)
        yy, t = y + k // 2, "bottom" if k % 2 == 0 else "top"
        for u in range(u0, u1 + 1):
            x, z = (u, a) if axe == "x" else (a, u)
            pose(x, yy, z, dalle(mat, t))
        if a0 + debord <= a <= a1 - debord:
            for u in (u0 + debord, u1 - debord):
                x, z = (u, a) if axe == "x" else (a, u)
                # the gable goes up to the underside of the roof: no slit of sky
                bloc(x, y, z, x, yy - 1, z, pignon) if yy > y else None
                if t == "top":
                    pose(x, yy, z, dalle(mat, "double"))


def escalier(x, z, sens, n, mat, plein, largeur=2, y0=S):
    """Straight solid stair, `n` steps rising toward `sens`, `largeur` wide to the right of that direction."""
    dx, dz = xl.DIRS[sens]
    px, pz = xl.DIRS[xl.CW[sens]]
    for i in range(n):
        for l_ in range(largeur):
            cx, cz = x + dx * i + px * l_, z + dz * i + pz * l_
            for yy in range(y0, y0 + i):
                pose(cx, yy, cz, plein)
            pose(cx, y0 + i, cz, marche(mat, sens))


def rambarde(x0, z0, x1, z1, y, cote):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for z in range(min(z0, z1), max(z0, z1) + 1):
            pose(x, y, z, garde_corps(cote))


def neons(cases, y):
    for (x, z) in cases:
        pose(x, y, z, LUMIERE)


def clarte(x0, z0, x1, z1, y, pas=4):
    """Unseen lights (level 15, no lamp: xl_carte.lampes) between the lamps of a room: as clear in every corner as outside."""
    for x in range(x0, x1 + 1, pas):
        for z in range(z0, z1 + 1, pas):
            if K.W.get(x, y, z) is None:
                pose(x, y, z, etat("light", level="15", waterlogged="false"))


# ------------------------------------------------------------------------------------------------ card of the map
def fiche(ident, nom_fr, nom_en, fmt, theme, haut, spawns, barriere, rayon_depart, rayon_min, generateur):
    """JSON of an arena: same keys as before for everything the game reads."""
    cx, cz = K.SX / 2.0, K.SZ / 2.0
    bx0, bz0, bx1, bz1 = barriere
    a = [[float(x), float(S), float(z), 0.0] for (x, z) in spawns]
    ba = [[float(bx0), float(S), float(bz0), 0.0], [float(bx1), float(S + 2), float(bz1), 0.0]]
    mx = lambda v: float(K.SX - 1 - v)  # noqa: E731
    mz = lambda v: float(K.SZ - 1 - v)  # noqa: E731
    bb = [[mx(bx1), float(S), mz(bz1), 0.0], [mx(bx0), float(S + 2), mz(bz0), 0.0]]

    def meta(n):
        return {
            "id": ident, "nom_fr": nom_fr, "nom_en": nom_en, "type": "clashwar_" + fmt, "dimension": "heraliz_clashwar:arenes",
            "taille": [K.SX, K.SY, K.SZ], "bornes": [2, 0, 2, K.SX - 3, K.SY + 3, K.SZ - 3],
            "points": {
                "spawn_a": a, "spawn_b": [K.miroir_point(p) for p in a], "barriere_a": ba, "barriere_b": bb,
                "zone_centre": [[cx, float(S), cz, 0.0]],
                # inside the bounds: a spectator outside them is brought back to this point every tick
                "spectateur": [[cx, float(S + haut), 2.5, 0.0], [cx, float(S + haut), K.SZ - 2.5, 180.0]],
            },
            "format": fmt, "joueurs_par_equipe": int(fmt[0]), "theme": theme,
            "zone": {"centre": [cx, S, cz], "rayon_depart": float(rayon_depart), "rayon_min": float(rayon_min)},
            "symetrie": "centrale (demi-tour autour du point x = %g, z = %g)" % (cx, cz), "blocs": n,
            "generateur": "modules/clashwar/outils/cartes_clashwar/" + generateur,
        }
    return meta
