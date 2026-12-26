"""Le joueur du jeu (peaux/ : dessinées par le créateur de personnages lui-même) : cubes de Minecraft, tête en 8 points par unité (atlas de détail), corps en 4 (peau)."""
from pathlib import Path

import numpy as np
from PIL import Image
ICI = Path(__file__).resolve().parent


def cube(a, b, u, v, W, H):
    """Cube de peau : a, b en repère atelier ; u, v : coin de l'image (unités de 64)."""
    (x0, y0, z0), (x1, y1, z1) = a, b
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    F = [([(x1, y1, z0), (x1, y0, z0), (x0, y0, z0), (x0, y1, z0)], u + dz, v + dz, dx, dy), ([(x0, y1, z1), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1)], u + 2 * dz + dx, v + dz, dx, dy),
         ([(x1, y1, z1), (x1, y0, z1), (x1, y0, z0), (x1, y1, z0)], u, v + dz, dz, dy), ([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], u + dz + dx, v + dz, dz, dy),
         ([(x1, y1, z1), (x1, y1, z0), (x0, y1, z0), (x0, y1, z1)], u + dz, v, dx, dz),
         ([(x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y0, z0)], u + dz + dx, v, dx, dz)]
    out = []
    for q, uu, vv, w, h in F:
        q = np.array(q, float)
        n = np.cross(q[2] - q[0], q[3] - q[1])
        out.append((q, n / np.linalg.norm(n), np.array([(uu, vv), (uu, vv + h), (uu + w, vv + h), (uu + w, vv)], float) / (W, H)))
    return out


def tete(i=0):
    im = Image.open(ICI / f"peaux/detail{i}.png").convert("RGBA").crop((0, 0, 256, 128))
    return cube((-4, 24, -4), (4, 32, 4), 0, 0, 32, 16), im


def corps(i=0):
    im = Image.open(ICI / f"peaux/peau{i}.png").convert("RGBA")
    Q = cube((-4, 12, -2), (4, 24, 2), 16, 16, 64, 64) + cube((4, 12, -2), (8, 24, 2), 40, 16, 64, 64) + cube((-8, 12, -2), (-4, 24, 2), 32, 48, 64, 64)
    Q += cube((-0.1, 0, -2), (3.9, 12, 2), 0, 16, 64, 64) + cube((-3.9, 0, -2), (0.1, 12, 2), 16, 48, 64, 64)
    return Q, im
