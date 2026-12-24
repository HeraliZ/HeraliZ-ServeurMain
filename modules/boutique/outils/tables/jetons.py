"""Jetons de poker des tables (textures/machine/jetons.png, 512 x 256) : cinq valeurs, face et tranche.

Zones, en pixels de l'image (le jeu les lit par ChipStacks.java) : faces de 128 x 128 en (0, 0), (128, 0), (256, 0),
(384, 0), (0, 128) ; tranches de 256 x 24 en (128, 128 + k x 25)."""
import math

import numpy as np

import peinture as P

# valeur : fond, fond clair, couleur des marques, chiffre
VALEURS = [
    ("1", (0.86, 0.835, 0.77), (0.12, 0.24, 0.50), (0.12, 0.24, 0.50)),
    ("10", (0.66, 0.075, 0.075), (0.94, 0.91, 0.84), (0.97, 0.94, 0.88)),
    ("100", (0.055, 0.36, 0.205), (0.94, 0.91, 0.84), (0.97, 0.94, 0.88)),
    ("1K", (0.10, 0.20, 0.42), (0.94, 0.91, 0.84), (0.97, 0.94, 0.88)),
    ("10K", (0.085, 0.085, 0.10), (0.86, 0.70, 0.36), (0.93, 0.79, 0.46)),
]
MARQUES = 6


def face(k):
    n = 128 * 5
    txt, fond, marque, chiffre = VALEURS[k]
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xx + 0.5) / n * 2 - 1, (yy + 0.5) / n * 2 - 1
    r, a = np.hypot(x, y), np.arctan2(y, x)
    aa = 2.0 / n * 1.6
    fond = np.asarray(fond, np.float32)
    img = P.plat(n, n, fond)
    sombre = fond * 0.62 if k else fond * 0.86
    # marques du bord : six blocs, un filet sombre de chaque côté
    pas = 2 * math.pi / MARQUES
    da = np.abs((a + pas / 2) % pas - pas / 2) * r
    bord = P.plein(0.735 - r, aa)
    img = P.meler(img, marque, P.plein(da - 0.155, aa) * bord)
    img = P.meler(img, sombre, P.trait(da - 0.185, 0.016, aa) * bord)
    # petits losanges entre les marques
    a2 = (a + pas) % pas - pas / 2
    lx, ly = a2 * r, r - 0.865
    img = P.meler(img, marque, P.plein(np.abs(lx) / 0.085 + np.abs(ly) / 0.062 - 1, aa * 14) * 0.95)
    # couronne guillochée, filets, centre
    img = P.meler(img, sombre, P.plein(r - 0.735, aa))
    guil = 0.5 + 0.5 * np.cos(36 * a + 5 * np.sin(r * 26))
    img = P.meler(img, fond * (1.18 if k != 4 else 1.7), P.plein(np.abs(r - 0.64) - 0.075, aa) * (guil > 0.55) * 0.55)
    img = P.meler(img, marque, P.trait(r - 0.735, 0.022, aa))
    img = P.meler(img, marque, P.trait(r - 0.545, 0.026, aa))
    img = P.meler(img, fond * (1.08 if k else 1.02), P.plein(r - 0.53, aa))
    # chiffre net
    c = np.zeros((n, n), np.float32)
    c = P.texte(c, txt, n / 2, n / 2, n * (0.265 if len(txt) < 3 else 0.215), P.OSWALD)
    img = P.meler(img, sombre * 0.8, np.roll(np.roll(c, 4, 0), 3, 1) * 0.6)
    img = P.meler(img, chiffre, c)
    # arêtes : bord adouci, lumière en haut à gauche
    l = np.clip(-(x * 0.55 + y * 0.83) / np.maximum(r, 1e-3), -1, 1)
    img = img * (1 + (0.20 * l * np.exp(-((r - 0.965) / 0.035) ** 2) + 0.10 * l * np.exp(-((r - 0.745) / 0.02) ** 2))[..., None])
    img = img * (1 - 0.38 * P.lisse(0.955, 1.02, r))[..., None]
    img = img * (1.03 - 0.06 * (x * 0.4 + y * 0.6))[..., None]
    return np.clip(img, 0, 1)


def tranche(k):
    h, w = 24 * 5, 256 * 5
    _, fond, marque, _ = VALEURS[k]
    xx = (np.arange(w, dtype=np.float32) + 0.5) / w
    yy = ((np.arange(h, dtype=np.float32) + 0.5) / h)[:, None]
    img = P.plat(h, w, fond)
    t = np.abs((xx * MARQUES + 0.5) % 1 - 0.5)
    m = np.clip((0.148 - t) * w / MARQUES / 3 + 0.5, 0, 1)
    img = P.meler(img, marque, np.broadcast_to(m, (h, w)))
    f = np.clip(0.5 + (0.012 - np.abs(t - 0.165)) * w / MARQUES / 2, 0, 1)
    img = P.meler(img, np.asarray(fond) * 0.6, np.broadcast_to(f, (h, w)))
    # arrondi du chant et joint sombre entre deux jetons
    o = 1 - 0.62 * np.abs(yy * 2 - 1) ** 5 - 0.10 * (yy - 0.3)
    return np.clip(img * o[..., None], 0, 1)


def peindre(dossier):
    at = P.Atlas((512, 256))
    for k in range(5):
        at.poser(((k % 4) * 128, (k // 4) * 128, 128, 128), face(k))
        at.poser((128, 128 + k * 25, 256, 24), tranche(k))
    # coins des faces : la couleur du bord, pour que les réductions ne bavent pas
    at.ecrire(dossier, "jetons")
    # calque lumineux vide, tout petit (les jetons ne brillent pas)
    P.image(np.zeros((32, 32, 3), np.float32)).save(P.Path(dossier) / "jetons_glow.png", optimize=True)


if __name__ == "__main__":
    import sys
    peindre(sys.argv[1])
