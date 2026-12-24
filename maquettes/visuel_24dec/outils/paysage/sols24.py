"""Sols et roches du 24/12 (32 points) : bord du bloc d'herbe, terre, neige bleutée à reliefs doux, pierre et andésite des falaises, eau."""
import json
import math
import sys
from pathlib import Path

import numpy as np
import scipy.ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "visuel_23dec/outils"))
from commun import K, N, NS, grain, octets, reduire, semis  # noqa: E402

HERBE = (150, 187, 97)                                                   # teinte de l'herbe en plaine (teintes24.HERBE)


def plat(v, k=0.6, s=N / 5.0):
    """Retire les grandes taches : rien ne saute aux yeux quand l'image se répète."""
    return v - k * (nd.gaussian_filter(v, s, mode="wrap") - v.mean())


# ------------------------------------------------------------------------------------------------ bord du bloc d'herbe
def retombee(g=7):
    """Herbe qui retombe sur le bord (teintée par le biome) : petits brins de longueurs inégales, clairs en haut, sombres en bas."""
    r = np.random.default_rng(g)
    n = N * K
    c, a = np.zeros((n, n, 3)), np.zeros((n, n))
    y, x = np.mgrid[0:n, 0:n] + 0.5
    haut, milieu, bas = (np.array(q, float) for q in ((122, 156, 76), (92, 126, 56), (62, 90, 42)))
    creux = grain(r, n, 2, n / 9)[0]                                       # par endroits l'herbe descend plus bas
    lot = [(r.random(), r.uniform(0, n)) for _ in range(150)]
    lot.sort()
    for q, bx in lot:
        l = (12.0 + 2.2 * creux[int(bx)] + r.normal(0, 1.8) + 2.5 * (1 - q)) * K
        l = max(7.5 * K, min(l, 21 * K))
        pente, w0, ton = r.normal(0, 0.16), r.uniform(1.1, 1.9) * K, 0.86 + 0.22 * q + r.normal(0, 0.05)
        t = y / l
        d = (x - bx - pente * y + n / 2) % n - n / 2
        dans = (np.abs(d) < w0 * 0.5 * np.maximum(1 - t, 0) ** 0.55 + 0.25) & (t <= 1)
        s = np.where(t[..., None] < 0.4, haut + (milieu - haut) * (t[..., None] / 0.4), milieu + (bas - milieu) * np.clip((t[..., None] - 0.4) / 0.6, 0, 1))
        c[dans] = (s * ton * (1 + 0.09 * np.sign(-d))[..., None] * (1 + max(0, r.normal(0, 0.10)) * np.array((0.5, 0.1, -0.5))))[dans]
        a[dans] = 1
    al = reduire(a)
    col = np.stack([reduire(c[..., q] * a) for q in range(3)], -1) / np.maximum(al, 1e-3)[..., None]
    vis = al >= 0.45
    vis[:3] = True
    col[:3] = np.where((al[:3] > 0.3)[..., None], col[:3], haut)
    col = np.where(vis[..., None], col, col[vis].mean(0)) / np.array(HERBE, float) * 255
    return np.dstack([octets(col), np.where(vis, 255, 0).astype(np.uint8)])


TERRE = [(66, 46, 31), (82, 58, 39), (98, 71, 47), (113, 84, 56), (128, 98, 67), (143, 112, 79), (156, 126, 92)]


def terre(g, bord=False):
    """Terre meuble : mottes, petits cailloux et radicelles. bord : ombre douce sous l'herbe qui retombe."""
    r = np.random.default_rng(g)
    n = N * K
    if bord:
        v = 0.55 * grain(r, n, 5, 7) + 0.45 * grain(r, n, 11, 14) + 0.22 * grain(r, n, 2, 2)
    else:                                                                # dessus : mottes plus petites (raccords invisibles une fois tournées)
        v = 0.75 * grain(r, n, 3.6) + 0.35 * grain(r, n, 8) + 0.30 * grain(r, n, 1.8)
    gy = np.roll(v, 3, 0) - np.roll(v, -3, 0)                              # relief éclairé d'en haut
    v = reduire(plat(v / v.std(), 0.6, n / 5) + (0.9 * gy / gy.std() if bord else 0))      # le dessus est tourné au hasard : pas de relief dirigé
    v = v / v.std()
    if bord:
        v = v - 0.7 * np.exp(-((np.arange(N)[:, None] - 15) / 5.0) ** 2) + 0.25 * np.clip((np.arange(N)[:, None] - 22) / 10, 0, 1)
    img = np.array(TERRE, float)[np.clip(((v * (0.17 if bord else 0.145) + 0.52) * len(TERRE)).astype(int), 0, len(TERRE) - 1)]
    for px, py in semis(r, N, 5, 10.0):                                    # cailloux : un point clair, un point sombre dessous
        i, j = int(py), int(px)
        ton = np.array((146, 126, 100.0)) * r.uniform(0.86, 1.05)
        img[i % N, j % N], img[i % N, (j + 1) % N], img[(i + 1) % N, j % N], img[(i + 1) % N, (j + 1) % N] = ton * 1.06, ton * 0.98, ton * 0.80, ton * 0.72
    for px, py in semis(r, N, 5 if bord else 0, 10.0):                      # radicelles
        x, y = px, py
        for _ in range(int(r.integers(3, 6))):
            img[int(y) % N, int(x) % N] = (150, 122, 86)
            x, y = x + r.uniform(-0.9, 0.9), y + 0.9
    return octets(img)


# ------------------------------------------------------------------------------------------------ neige
NEIGE = [(213, 225, 244), (222, 232, 247), (231, 238, 250), (238, 243, 252), (244, 248, 253), (250, 252, 254)]


def neige(g):
    """Neige bleutée dans les creux, blanche sur les bosses, de rares grains qui brillent. Sans direction : le jeu tourne ce bloc.
    Pas de grain bleu isolé : sur une plaine, ces points se voyaient un par un et revenaient partout."""
    r = np.random.default_rng(g)
    n = N * K
    v = 0.75 * grain(r, n, 13) + 0.45 * grain(r, n, 6) + 0.16 * grain(r, n, 2)
    v = reduire(plat(v / v.std(), 0.45, n / 4.5))
    v = v / v.std()
    img = np.array(NEIGE, float)[np.clip(((v * 0.155 + 0.60) * len(NEIGE)).astype(int), 0, len(NEIGE) - 1)]
    m = r.random((N, N))
    img[m < 0.004] = (255, 255, 255)
    return octets(img)


# ------------------------------------------------------------------------------------------------ roches
PIERRE = [(88, 82, 80), (108, 101, 96), (127, 119, 110), (145, 136, 123), (162, 152, 136), (178, 168, 149), (194, 184, 163)]
ANDESITE = [(72, 63, 57), (89, 78, 70), (105, 93, 83), (121, 108, 95), (137, 123, 108), (153, 139, 121), (170, 156, 136)]


def roche(g, tons, couches=1.0, fissures=0.9, lichen=0.02, mousse=(138, 142, 96), contraste=0.145):
    """Rocher : grain fin, couches couchées qui prennent le jour par le haut, quelques fissures, un peu de lichen. Aucune grande tache :
    le jeu retourne la pierre en miroir et une tache y dessinerait des losanges."""
    r = np.random.default_rng(g)
    n = N * K
    y, x = np.mgrid[0:n, 0:n].astype(float)
    pli = 9.0 * grain(r, n, n / 7, n / 9)                                    # couches plissées, qui s'interrompent
    c = nd.map_coordinates(grain(r, n, 4.0, 13) + 0.45 * grain(r, n, 8, 20), [y + pli, x], order=1, mode="grid-wrap")
    relief = np.roll(c, 2, 0) - np.roll(c, -2, 0)
    v = couches * (0.45 * c / c.std() + 0.75 * relief / relief.std()) + 0.65 * grain(r, n, 4.2, 5.0) + 0.60 * grain(r, n, 1.8, 2.2)
    f = grain(r, n, 9, 13)                                                 # fissures : là où un bruit doux change de signe
    trait = np.clip(1 - np.abs(f) / 0.055, 0, 1) * np.clip(0.2 + grain(r, n, 14, 14), 0, 1)
    v = v / v.std() - fissures * 1.6 * trait + fissures * 0.5 * np.roll(trait, 5, 0)
    v = plat(reduire(v), 0.92, 3.2)
    v = v - 0.95 * (v.mean(1, keepdims=True) - v.mean())                     # aucune bande qui continue d'un bloc à l'autre
    v = v / v.std()
    img = np.array(tons, float)[np.clip(((v * contraste + 0.52) * len(tons)).astype(int), 0, len(tons) - 1)]
    froid = reduire(grain(r, n, n / 12))                                   # grains tantôt chauds, tantôt un peu bleutés
    img = img * (1 + 0.025 * np.clip(froid / froid.std(), -1.5, 1.5)[..., None] * np.array((-1.0, -0.1, 1.2)))
    if lichen:
        m = reduire(grain(r, n, 4)) + 0.2 * v
        t = m > np.quantile(m, 1 - lichen)
        img[t] = 0.55 * img[t] + 0.45 * np.array(mousse, float)
    return octets(img)


# ------------------------------------------------------------------------------------------------ eau
IMAGES = 32
CREUX, BASE, REFLET = (np.array(c) for c in ((186.0, 213.0, 167.0), (221.0, 242.0, 195.0), (252.0, 254.0, 248.0)))


def ondes(g, n, nb, kmin, kmax, t):
    rng = np.random.default_rng(g)
    y, x = np.mgrid[0:n, 0:n] / n
    h = np.zeros((n, n))
    for _ in range(nb):
        k = 0.0
        while not kmin <= k <= kmax:
            kx, ky = (int(q) for q in rng.integers(-int(kmax) - 1, int(kmax) + 2, 2))
            k = math.hypot(kx, ky)
        h += np.cos(2 * math.pi * (kx * x + ky * y + int(rng.choice([-2, -1, 1, 2])) * t) + rng.uniform(0, 2 * math.pi)) / k ** 0.6
    return h


def eau(n, g, blocs=1):
    """32 images qui bouclent : eau un peu plus verte, fines vagues, reflets légers. Même couleur moyenne et même transparence qu'avant : seuls les gros éclats sont
    partis, ils revenaient à chaque bloc et la mer paraissait semée de points alignés."""
    out = []
    for i in range(IMAGES):
        h = ondes(g, n, 30, 2.0 * blocs, 6.0 * blocs, i / IMAGES) * 0.40
        px, py = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * n / 32, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * n / 32
        q = (0.45 * px + 0.9 * py) / 0.62
        q = q / q.std()
        c = 0.5 + 0.5 * np.tanh(0.75 * q)
        f = 0.42 * np.clip((q - 1.2) / 1.0, 0, 1) ** 1.3
        img = CREUX + (BASE - CREUX) * c[..., None]
        img = img + (REFLET - img) * f[..., None]
        out.append(np.dstack([img, 176 + 8 * c + 14 * f]))
    return octets(np.concatenate(out, 0))


def dessiner(lot):
    b = "minecraft/textures/block/"
    lot.image(b + "grass_block_side_overlay", retombee())
    lot.image(b + "grass_block_side", terre(4, True))
    lot.image(b + "dirt", terre(5))
    lot.image(b + "stone", roche(3, PIERRE))
    lot.image(b + "andesite", roche(8, ANDESITE, couches=0.55, fissures=0.5, lichen=0.03, contraste=0.18))
    lot.image(b + "snow", neige(3))
    lot.image(NS + "/textures/block/sol/neige_2", neige(12))
    lot.json(NS + "/models/block/sol/neige_2.json", {"parent": "minecraft:block/cube_all", "textures": {"all": NS + ":block/sol/neige_2"}})
    lot.json("minecraft/blockstates/snow_block.json", {"variants": {"": [{"model": m, **({"y": y} if y else {})}
                                                                       for m in ("minecraft:block/snow_block", NS + ":block/sol/neige_2") for y in (0, 90, 180, 270)]}})
    for nom, a, duree in (("water_still", eau(32, 12), 3), ("water_flow", eau(64, 21, 2), 2)):
        lot.image(b + nom, a)
        lot.fichiers[b + nom + ".png.mcmeta"] = (json.dumps({"animation": {"frametime": duree}}) + "\n").encode()
