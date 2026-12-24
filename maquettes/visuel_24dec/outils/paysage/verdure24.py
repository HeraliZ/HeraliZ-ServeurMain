"""Verts qui varient d'un endroit à l'autre : même calcul que Verdure.java (module monde, client). Une table de 256 x 256 blocs, qui se
raccorde, calculée une fois au démarrage ; le jeu la lit quand il construit un morceau de carte, jamais à chaque image."""
import numpy as np

# réglages : (force du jaune-vert au bleu-vert, force clair-sombre) pour l'herbe, les feuilles, le bouleau, l'épicéa
FORCES = ((0.085, 0.035), (0.13, 0.06), (0.10, 0.05), (0.12, 0.06))
CHAUD = np.array((1.0, 0.18, -1.0))                                      # sens « chaud » : plus de rouge, moins de bleu


def hasard(i, j, graine):
    """Nombre 0..1 d'une case, comme Verdure.hasard (entiers de 32 bits)."""
    h = (np.int64(i) * 374761393 + np.int64(j) * 668265263 + graine * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def bruit(cases, graine):
    """Bruit doux sur 256 x 256 blocs, « cases » cases de côté (doit diviser 256), qui se raccorde."""
    y, x = np.mgrid[0:256, 0:256] * (cases / 256.0)
    i, j = np.floor(y).astype(np.int64), np.floor(x).astype(np.int64)
    fy, fx = (q * q * (3 - 2 * q) for q in (y - i, x - j))
    g = lambda a, b: hasard(a % cases, b % cases, graine)  # noqa: E731
    return (g(i, j) * (1 - fx) + g(i, j + 1) * fx) * (1 - fy) + (g(i + 1, j) * (1 - fx) + g(i + 1, j + 1) * fx) * fy


def tables():
    """[herbe, feuilles, bouleau, épicéa][z, x] -> facteurs rouge, vert, bleu."""
    out = np.ones((4, 256, 256, 3))
    for k, (chaud, clair) in enumerate(FORCES):
        a = (0.62 * bruit(16 if k else 8, 11 + k) + 0.38 * bruit(32, 21 + k)) * 2 - 1
        b = (0.6 * bruit(32, 31 + k) + 0.4 * bruit(64, 41 + k)) * 2 - 1
        out[k] = (1 + 1.5 * chaud * a[..., None] * CHAUD) * (1 + 1.5 * clair * b[..., None])
    return np.clip(out, 0.7, 1.25)
