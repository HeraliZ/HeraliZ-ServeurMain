"""Outils de dessin communs aux textures de cette étude : bruit qui se raccorde, semis de points, tons francs.
Rien n'est lu ni copié d'une image existante : tout est calculé, graines fixes (relancer redonne les mêmes images)."""
import json

import numpy as np
import scipy.ndimage as nd
from PIL import Image

N, K = 32, 4               # textures de 32 points (comme l'herbe, le sable et la pierre), dessinées 4 fois plus grand
NS = "heralisz_utils"      # espace de noms des textures et modèles nouveaux (celui du pack heraliz_terrain)


def grain(rng, n, sy, sx=None):
    """Bruit doux qui se raccorde d'un bord à l'autre ; moyenne 0, écart 1."""
    a = nd.gaussian_filter(rng.standard_normal((n, n)), (sy, sy if sx is None else sx), mode="wrap")
    return (a - a.mean()) / a.std()


def semis(rng, n, nb, ecart, essais_max=40000):
    """nb points répartis sur un carré qui se raccorde ; l'écart se resserre peu à peu si la place manque."""
    pts, e, k = [], float(ecart), 0
    while len(pts) < nb and k < essais_max:
        k += 1
        if k % 1500 == 0:
            e *= 0.93
        c = rng.uniform(0, n, 2)
        if all(min(abs(c[0] - d[0]), n - abs(c[0] - d[0])) ** 2 + min(abs(c[1] - d[1]), n - abs(c[1] - d[1])) ** 2 > e * e for d in pts):
            pts.append(c)
    return pts


def reduire(a):
    """Grande image -> 32 points (moyenne de chaque carré de K points)."""
    n = a.shape[0] // K
    return a.reshape(n, K, n, K).mean((1, 3))


def palier(v, tons):
    """Clarté -> couleur du ton le plus proche : dessin net, quelques tons francs. tons = [(clarté, (r, v, b)), ...]"""
    return np.array([c for _, c in tons], float)[np.abs(v[..., None] - np.array([s for s, _ in tons])).argmin(-1)]


def octets(a):
    return np.clip(a, 0, 255).round().astype(np.uint8)


class Lot:
    """Fichiers d'une proposition, rangés comme dans le pack (chemins sous « assets »)."""

    def __init__(self):
        self.fichiers = {}

    def image(self, chemin, a):
        import io
        o = io.BytesIO()
        Image.fromarray(a, "RGBA" if a.shape[-1] == 4 else "RGB").save(o, "PNG", optimize=True)
        self.fichiers[chemin + ".png"] = o.getvalue()

    def json(self, chemin, d):
        self.fichiers[chemin] = (json.dumps(d, indent=1, ensure_ascii=False) + "\n").encode()
