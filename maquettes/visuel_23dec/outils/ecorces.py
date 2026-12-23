"""Proposition B : écorce des troncs (B1) et des branches (B2), 32 points.

Pourquoi : les arbres de la carte sont bâtis avec des blocs de maison. Leur tronc montre du bois écorcé jaune pâle, des
briques, de la pierre, des planches. On garde les blocs (la carte ne change pas) et on change seulement leur IMAGE, par le
modèle : le mur de briques de terre crue devient un tronc d'écorce rousse, etc.

Choix des blocs : seulement ceux qui, sur la vraie carte, servent à bâtir des arbres (`mesures_carte.py arbres`, sur la
carte entière) : 92 à 100 % de ces blocs touchent un arbre à feuilles, le reste sont les arbres morts de la zone morte, des
souches et quelques barrières de bois. Les briques, planches et pierres des bâtiments sont d'autres blocs : inchangés.

Attention : ces blocs changent PARTOUT, donc aussi au spawn, au casino et dans les arènes. Une barrière ou une trappe en
sapin y prendrait l'aspect d'un rondin (B2). Deux lots séparés pour pouvoir n'en mettre qu'un."""
import math

import numpy as np
import scipy.ndimage as nd

from commun import K, N, NS, grain, octets, palier, reduire

PIN = [(0.10, (78, 62, 49)), (0.26, (108, 87, 67)), (0.42, (138, 113, 87)), (0.58, (162, 134, 104)), (0.74, (184, 155, 121)), (0.90, (206, 178, 142))]
SOMBRE = [(0.10, (48, 41, 36)), (0.26, (68, 59, 51)), (0.42, (90, 79, 68)), (0.58, (110, 97, 84)), (0.74, (131, 117, 102)), (0.90, (153, 139, 123))]
BRANCHE = [(0.10, (56, 45, 35)), (0.26, (76, 62, 48)), (0.42, (97, 80, 62)), (0.58, (116, 97, 76)), (0.74, (136, 116, 92)), (0.90, (156, 136, 110))]
ROUX = [(0.10, (76, 52, 36)), (0.26, (102, 71, 49)), (0.42, (128, 91, 63)), (0.58, (150, 110, 78)), (0.74, (171, 130, 95)), (0.90, (191, 152, 115))]
BLANC = [(0.05, (62, 56, 50)), (0.20, (98, 91, 82)), (0.36, (139, 132, 120)), (0.50, (176, 170, 157)), (0.60, (199, 194, 181)), (0.72, (217, 213, 201))]


def ecorce(g, tons, cotes=6, onde=1.0, creux=0.55, fente=0.45, cassures=0.35, fil=0.10, contraste=0.19, mousse=0.0):
    """Côtes verticales qui ondulent et se rejoignent, fentes sombres entre elles, plaques cassées en travers."""
    rng = np.random.default_rng(g)
    n = N * K
    y, x = np.mgrid[0:n, 0:n] + 0.5
    ph = 2 * math.pi * cotes * x / n + onde * grain(rng, n, n / 9, n / 16) + 0.5 * grain(rng, n, n / 22, n / 40)
    c = np.cos(ph)                                                       # 1 au milieu de la côte, -1 dans la fente
    f = np.clip((-c - 1 + fente * 2) / (fente * 2), 0, 1) * np.clip(0.75 + 0.35 * grain(rng, n, n / 7, n / 20), 0.15, 1.2)
    v = 0.56 + 0.10 * np.sin(ph) * (1 - f)                               # un côté de la côte au jour, l'autre à l'ombre
    num = np.floor((ph + math.pi) / (2 * math.pi)).astype(int) % cotes
    dec, pas = rng.uniform(0, 1, cotes), rng.integers(3, 5, cotes)
    h = (y + 2.0 * grain(rng, n, n / 30, n / 30) + 2.5 * c) / n * pas[num] + dec[num]
    bord = np.minimum(h % 1.0, 1 - h % 1.0) * n / pas[num]                # cassures décalées d'une côte à l'autre
    v += 0.05 * rng.normal(0, 1, (cotes, 8))[num, np.floor(h).astype(int) % pas[num]]
    v += ((0.10 * np.exp(-((bord - 4.5) / 2.0) ** 2) * (h % 1.0 < 0.5)) - cassures * np.clip(1 - bord / 2.6, 0, 1)) * (1 - f)
    v += fil * grain(rng, n, 12, 1.2) + 0.04 * grain(rng, n, 3, 2) - creux * f
    v = reduire(v)
    v = v + 0.6 * (v - nd.gaussian_filter(v, 0.9, mode="wrap"))
    v = v - 0.6 * (nd.gaussian_filter(v, N / 5.0, mode="wrap") - v.mean())
    img = palier(0.52 + (v - v.mean()) / v.std() * contraste, tons)
    if mousse:
        m = reduire(grain(rng, n, n / 9, n / 9))
        img[m > np.quantile(m, 1 - mousse)] *= np.array([0.84, 0.96, 0.66])
    return octets(img)


def bouleau(g=34):
    """Écorce de bouleau : claire, marques sombres en travers et quelques plaques rugueuses."""
    rng = np.random.default_rng(g)
    n = N * K
    v = 0.60 + 0.06 * grain(rng, n, 3, 16) + 0.05 * grain(rng, n, 16, 5) + 0.02 * grain(rng, n, 1.2, 4)
    y, x = np.mgrid[0:n, 0:n] + 0.5
    rang = rng.permutation(30)                                           # une marque par rang : pas de bande sombre à chaque bloc
    for k in range(33):
        plaque = k >= 30
        cx, cy = (rng.uniform(0, n), rng.uniform(0, n)) if plaque else ((k * 0.618 + rng.uniform(0, 0.12)) % 1 * n, (rang[k] + rng.uniform(0, 1)) * n / 30)
        l, h = (rng.uniform(10, 18), rng.uniform(7, 13)) if plaque else (rng.uniform(8, 26), rng.uniform(2.2, 4.2))
        dx, dy = (x - cx + n / 2) % n - n / 2, (y - cy + n / 2) % n - n / 2
        if plaque:
            v -= 0.6 * np.clip(1.5 - (np.abs(dx / l) + np.abs(dy / h)) * 1.5 + 0.25 * grain(rng, n, 3, 3), 0, 1)
        else:
            v -= rng.uniform(0.28, 0.62) * np.clip(1.4 - ((dx / l) ** 2 + (dy / h) ** 2) * 1.4, 0, 1)
    return octets(palier(np.clip(reduire(v), 0, 1), BLANC))


TEXTURES = {
    "pin": lambda: ecorce(5, PIN), "sombre": lambda: ecorce(7, SOMBRE, cotes=7, onde=1.15),
    "sombre_mousse": lambda: ecorce(7, SOMBRE, cotes=7, onde=1.15, mousse=0.38),
    "branche": lambda: ecorce(9, BRANCHE, cotes=8, onde=1.1, cassures=0.22, contraste=0.16),
    "rousse": lambda: ecorce(11, ROUX, cassures=0.45), "bouleau": bouleau}
# bloc de la carte -> écorce
BOIS = {"stripped_birch_wood": "pin", "stripped_spruce_wood": "rousse"}
MURS = {"andesite_wall": "sombre", "mud_brick_wall": "rousse", "diorite_wall": "bouleau", "mossy_cobblestone_wall": "sombre_mousse"}
BARRIERES = {"spruce": "branche", "dark_oak": "sombre", "jungle": "rousse", "birch": "bouleau", "oak": "branche"}
TRAPPES = {"spruce_trapdoor": "branche"}


def _t(e):
    return NS + ":block/ecorces/" + e


def modeles_troncs():
    """Nom du modèle de Minecraft remplacé -> contenu (même forme, autre image)."""
    o = {b: {"parent": "minecraft:block/cube_column", "textures": {"end": _t(e), "side": _t(e)}} for b, e in BOIS.items()}
    for b, e in MURS.items():
        for f in ("post", "side", "side_tall"):
            o["%s_%s" % (b, f)] = {"parent": "minecraft:block/template_wall_" + f, "textures": {"wall": _t(e)}}
    return o


def modeles_branches():
    o = {}
    for b, e in BARRIERES.items():
        for f in ("post", "side"):
            o["%s_fence_%s" % (b, f)] = {"parent": "minecraft:block/fence_" + f, "textures": {"texture": _t(e)}}
        for f in ("", "_open", "_wall", "_wall_open"):
            o["%s_fence_gate%s" % (b, f)] = {"parent": "minecraft:block/template_fence_gate" + f, "textures": {"texture": _t(e)}}
    for b, e in TRAPPES.items():
        for f in ("bottom", "top", "open"):
            o["%s_%s" % (b, f)] = {"parent": "minecraft:block/template_orientable_trapdoor_" + f, "textures": {"texture": _t(e)}}
    return o


def _dessiner(lot, modeles, ecorces):
    for nom in sorted(set(ecorces)):
        lot.image(NS + "/textures/block/ecorces/" + nom, TEXTURES[nom]())
    for nom, d in modeles.items():
        lot.json("minecraft/models/block/%s.json" % nom, d)


def dessiner_troncs(lot):
    _dessiner(lot, modeles_troncs(), [*BOIS.values(), *MURS.values()])


def dessiner_branches(lot):
    _dessiner(lot, modeles_branches(), [*BARRIERES.values(), *TRAPPES.values()])
