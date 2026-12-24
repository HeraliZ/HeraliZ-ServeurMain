"""Propositions D (sable), E (terre du bord de l'herbe) et F (litière de la zone morte), 32 points."""
import math

import numpy as np
import scipy.ndimage as nd

from commun import K, N, NS, grain, octets, palier, reduire


def vif(c, k):
    """Même clarté, couleur k fois plus vive (les textures proposées ne doivent pas ternir l'image)."""
    c = np.asarray(c, float)
    l = (c @ (0.2126, 0.7152, 0.0722))[..., None]
    return l + (c - l) * k


# ------------------------------------------------------------------------------------------------ D : sable
SABLE = [(-2.0, (178, 160, 116)), (-1.1, (193, 175, 128)), (-0.35, (204, 187, 139)), (0.4, (213, 197, 149)), (1.2, (222, 207, 161)), (2.1, (233, 219, 176))]


def sable(g, rides=0.0):
    """Grain fin et doux. rides : petites vagues du vent, les mêmes pour toutes les variantes, donc elles continuent d'un
    bloc à l'autre (dessus seulement ; les variantes ne changent que le grain)."""
    r = np.random.default_rng(g)
    v = 0.75 * grain(r, N, 0.55) + 0.35 * grain(r, N, 1.4)
    if rides:
        y, x = np.mgrid[0:N, 0:N] + 0.5
        ph = 2 * math.pi * (4 * y + x) / N + 0.9 * grain(np.random.default_rng(77), N, 4.5, 6.5)
        o = np.sin(ph) + 0.35 * np.sin(2 * ph + 0.8)                     # une pente douce, une pente courte
        v = 0.62 * v + rides * o / o.std()
    img = palier(v / v.std() * 0.66, SABLE)                              # 24/12 : rides plus douces, elles tranchaient à côté du sable tassé
    m = r.random((N, N))                                                 # quelques grains clairs et bruns
    img[m < 0.010] = (227, 212, 171)
    img[m > 0.993] = (186, 166, 122)
    return octets(vif(img, 1.13))


def dessiner_sable(lot):
    lot.image("minecraft/textures/block/sand", sable(3))                 # côtés, dessous, et tout ce qui se sert du sable
    tirages = []
    for k in (1, 2, 3):
        nom = "sable_%d" % k
        lot.image(NS + "/textures/block/sol/" + nom, sable(10 + k, 0.62))
        lot.json(NS + "/models/block/sol/%s.json" % nom, {"parent": "minecraft:block/cube_bottom_top", "textures": {
            "top": NS + ":block/sol/" + nom, "side": "minecraft:block/sand", "bottom": "minecraft:block/sand"}})
        tirages.append({"model": NS + ":block/sol/" + nom})
    lot.json("minecraft/blockstates/sand.json", {"variants": {"": tirages}})


# ------------------------------------------------------------------------------------------------ E : terre
TERRE = [(-1.9, (71, 52, 35)), (-1.0, (86, 63, 43)), (-0.2, (99, 74, 51)), (0.6, (111, 84, 58)), (1.4, (124, 96, 68)), (2.2, (138, 109, 79))]


def terre(g, bord=False):
    """Terre meuble. bord : mottes couchées et ombre légère sous l'herbe qui retombe ; sinon mottes sans direction (le jeu
    tourne ce bloc au hasard : des mottes couchées y feraient un damier)."""
    r = np.random.default_rng(g)
    fin, gros = ((0.8, 1.2), (1.6, 3.2)) if bord else ((0.9, 0.9), (2.0, 2.0))
    v = 0.8 * grain(r, N, *fin) + 0.6 * grain(r, N, *gros) + 0.25 * grain(r, N, 0.5)
    v = v - 0.6 * nd.gaussian_filter(v, 6, mode="wrap")
    v = v / v.std()
    if bord:
        v = v - 0.45 * np.exp(-((np.arange(N)[:, None] - 12) / 5.0) ** 2)
    img = palier(v, TERRE)
    img[r.random((N, N)) < 0.005] = (142, 115, 86)
    return octets(img)


def dessiner_terre(lot):
    lot.image("minecraft/textures/block/grass_block_side", terre(4, True))
    lot.image("minecraft/textures/block/dirt", terre(5))


# ------------------------------------------------------------------------------------------------ F : litière (podzol)
def litiere(g=6):
    """Aiguilles et feuilles sèches couchées, brun neutre."""
    r = np.random.default_rng(g)
    n = N * K
    c = np.zeros((n, n, 3))
    c[:] = (74, 57, 39)
    tons = np.array([[96, 74, 48], [112, 86, 54], [128, 98, 60], [104, 78, 46], [120, 96, 66], [140, 108, 64]], float)
    lot = [(r.uniform(0, n), r.uniform(0, n), r.uniform(0, math.pi), r.uniform(18, 34), r.uniform(4.0, 5.5), 0) for _ in range(190)]
    lot += [(r.uniform(0, n), r.uniform(0, n), r.uniform(0, math.pi), r.uniform(13, 20), r.uniform(7, 10), 1) for _ in range(34)]
    r.shuffle(lot)
    for cx, cy, a, L, W, feuille in lot:
        R = int(L / 2 + 4)
        i, j = np.arange(int(cy) - R, int(cy) + R + 1), np.arange(int(cx) - R, int(cx) + R + 1)
        dy, dx = np.meshgrid(i + 0.5 - cy, j + 0.5 - cx, indexing="ij")
        ix = np.ix_(i % n, j % n)

        def masque(dx, dy):
            u, w = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
            t = np.clip(2 * u / L, -1, 1)
            return np.clip(W / 2 * (1 - t * t) ** (0.7 if feuille else 0.35) - np.abs(w) + 0.5, 0, 1) * (np.abs(2 * u / L) <= 1), w
        c[ix] *= 1 - 0.22 * masque(dx - 1.5, dy - 2.5)[0][..., None]     # ombre portée
        k, w = masque(dx, dy)
        t = tons[int(r.integers(0, len(tons)))] * r.uniform(0.94, 1.10)
        q = t * (1 + 0.10 * np.clip(-(dx + dy) / L, -1, 1)[..., None]) * (1 - 0.18 * feuille * np.clip(1.2 - np.abs(w), 0, 1))[..., None]
        c[ix] = c[ix] * (1 - k[..., None]) + q * k[..., None]
    out = np.stack([reduire(c[..., q]) for q in range(3)], -1)
    l = out.mean(-1)
    d = l + 0.7 * (l - nd.gaussian_filter(l, 0.8, mode="wrap")) - 0.7 * (nd.gaussian_filter(l, N / 5, mode="wrap") - l.mean())
    out = out * (d / l)[..., None]
    return octets(vif((84.0 + (out - out.mean()) * 0.72) * np.array([1.03, 0.98, 0.86]), 1.18))


def dessiner_litiere(lot):
    lot.image("minecraft/textures/block/podzol_top", litiere())
