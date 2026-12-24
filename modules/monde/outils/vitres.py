#!/usr/bin/env python3
"""Vitres de la carte (glass, light_gray_stained_glass, gray_stained_glass et leurs panneaux) : verre propre au milieu, crasse douce dans les coins et le long
du cadre, reflets légers. Aucun point isolé : l'image se répète à chaque carreau. Même taille qu'avant (64 x 64), rendu translucide.

    python modules/monde/outils/vitres.py
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

SORTIE = Path(__file__).resolve().parents[3] / "modules/interface/src/main/resources/resourcepacks/textures/assets/minecraft/textures/block"
N, F = 64, 4
C = N * F
# image : (teinte du verre, opacité, cadre, crasse en plus dans les coins, force des reflets)
VITRES = {"glass": ((206, 219, 225), 36, (66, 68, 70), 92, 1.0), "light_gray_stained_glass": ((190, 198, 200), 64, (63, 65, 67), 96, 1.0),
          "gray_stained_glass": ((94, 100, 104), 130, (48, 50, 52), 84, .45)}
CRASSE = np.array((128, 121, 106), float)


def doux(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bruit(g, s):
    v = nd.gaussian_filter(np.random.default_rng(g).normal(0, 1, (C, C)), s, mode="wrap")
    return v / v.std()


def vitre(teinte, opacite, cadre, plus, reflet):
    y, x = (np.mgrid[0:C, 0:C] + .5) / C
    # crasse : dans les coins (plus en bas qu'en haut) et en liseré le long du cadre
    k = np.zeros((C, C))
    for cx, cy, f, r in ((0, 1, 1.0, .44), (1, 1, .85, .38), (0, 0, .50, .26), (1, 0, .60, .30)):
        d = np.hypot(x - cx, (y - cy) * 1.15) + .030 * bruit(int(7 + 3 * cx + 5 * cy), 14) + .012 * bruit(int(31 + 3 * cx + 5 * cy), 5)
        k = np.maximum(k, f * doux(r, .02, d) ** 1.3)
    bord = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    k = np.maximum(k, .42 * doux(.085, .01, bord + .008 * bruit(51, 10)))
    # reflets en biais, larges et pâles
    s = x + y + .010 * bruit(61, 30)
    e = .85 * doux(.075, .0, np.abs(s - .60)) + .50 * doux(.022, .0, np.abs(s - .74)) + .45 * doux(.040, .0, np.abs(s - 1.42))
    e = e * doux(.0, .16, bord) * reflet
    a = opacite + 30 * e * (1 - k) + plus * k
    c = np.zeros((C, C, 3)) + np.array(teinte, float)
    c = c + (np.array((244, 248, 250.0)) - c) * (e * .7 * (1 - k))[..., None]
    c = c + (CRASSE * (1 + .04 * bruit(71, 6))[..., None] - c) * np.clip(k * 1.15, 0, 1)[..., None]
    q = np.dstack([c * a[..., None], a])                                     # réduction pondérée par l'opacité
    q = q.reshape(N, F, N, F, 4).mean((1, 3))
    c, a = q[..., :3] / q[..., 3:], q[..., 3]
    t = np.zeros((N, N), bool)
    t[0], t[-1], t[:, 0], t[:, -1] = True, True, True, True
    c[t], a[t] = np.array(cadre, float), 235
    return np.dstack([np.clip(c + .5, 0, 255), np.clip(a + .5, 0, 255)]).astype(np.uint8)


def main():
    for nom, v in VITRES.items():
        Image.fromarray(vitre(*v), "RGBA").save(SORTIE / (nom + ".png"), "PNG", optimize=True)
    print("[vitres] %d images de %d points" % (len(VITRES), N))


if __name__ == "__main__":
    main()
