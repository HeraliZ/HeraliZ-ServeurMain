"""Verts qui varient d'un endroit à l'autre : même calcul que Verdure.java (module monde, client), réglages lus dans son code. Une table
de 256 x 256 blocs, calculée une fois au démarrage ; le jeu la lit quand il construit un morceau de carte, jamais à chaque image."""
import numpy as np

from ambiance24 import reglages

R = reglages("Verdure.java")


def hasard(i, j, graine):
    h = (np.int64(i) * 374761393 + np.int64(j) * 668265263 + graine * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def bruit(cases, graine):
    """Bruit doux sur 256 x 256 blocs, « cases » cases de côté, qui se raccorde."""
    y, x = np.mgrid[0:256, 0:256] * (cases / 256.0)
    i, j = np.floor(y).astype(np.int64), np.floor(x).astype(np.int64)
    fy, fx = (q * q * (3 - 2 * q) for q in (y - i, x - j))
    g = lambda a, b: hasard(a % cases, b % cases, graine)  # noqa: E731
    return (g(i, j) * (1 - fx) + g(i, j + 1) * fx) * (1 - fy) + (g(i + 1, j) * (1 - fx) + g(i + 1, j + 1) * fx) * fy


def melange(gros, fin, part, graine):
    return np.round(np.clip((part * bruit(gros, graine) + (1 - part) * bruit(fin, graine + 10)) * 2 - 1, -1, 1) * 127) / 127


def tables():
    """[herbe, feuilles, bouleau, épicéa][z, x] -> facteurs rouge, vert, bleu."""
    out = np.ones((4, 256, 256, 3))
    champs = [(melange(int(R["TACHES"][k]), 32, 0.62, 11 + k), melange(32, 64, 0.60, 31 + k)) for k in range(2)]
    for s in range(4):
        a, b = champs[min(s, 1)]
        c = a * R["FORCE_CHAUD"][s]
        out[s] = np.stack([1 + c, 1 + 0.18 * c, 1 - c], -1) * (1 + b * R["FORCE_CLAIR"][s])[..., None]
    return out
