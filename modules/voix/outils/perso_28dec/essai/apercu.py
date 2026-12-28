"""Aperçu en 3D des personnages fabriqués par essai.py (image + volumes), sans le jeu : une planche de vues de face, de trois quarts et de dos.

    python modules/voix/outils/perso_28dec/essai/apercu.py <dossier d'essai> <planche.png> [numéros...] [--pose repos|prise|index] [--cache 1,2] [--zoom tete]

Petit dessin au tampon de profondeur (numpy) : il sert à contrôler les volumes et le placement des images, pas à juger la lumière du jeu.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PIVOTS = [(0, 0, 0), (0, 0, 0), (-5, 2, 0), (5, 2, 0), (-1.9, 12, 0), (1.9, 12, 0)]
LUM = np.array([-.35, -.75, -.55])
LUM = LUM / np.linalg.norm(LUM)


def lire(dossier, n, pose, cachees):
    atlas = np.asarray(Image.open(dossier / f"atlas_{n}.png").convert("RGBA"), float) / 255
    faces = []
    for ligne in (dossier / f"maille_{n}.txt").read_text().splitlines():
        v = ligne.split()
        os_, fam = int(v[0]), int(v[1])
        if fam >= 10 and fam - 10 != pose or fam in cachees:
            continue
        f = np.array(v[2:], float)
        coins = f[:20].reshape(4, 5).copy()
        coins[:, :3] += PIVOTS[os_]
        faces.append((coins, f[20:23], fam == 1))
    return atlas, faces


def dessiner(atlas, faces, angle, larg, haut, zoom=None, fond=(.16, .17, .19)):
    img = np.empty((haut, larg, 3))
    img[:] = fond
    zb = np.full((haut, larg), 1e9)
    c, s = np.cos(angle), np.sin(angle)
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    if zoom == "tete":
        e, cx, cy = haut / 13, larg / 2, haut * .80
    else:
        e, cx, cy = haut / 37, larg / 2, haut * .30
    T = atlas.shape[0]
    for coins, n, cheveux in sorted(faces, key=lambda f: f[2]):
        p = coins[:, :3] @ R.T
        nn = n @ R.T
        if nn[2] > .05 and not cheveux:                       # face tournée vers le fond
            continue
        l = .62 + .38 * max(0, -(n @ LUM))
        sx, sy = cx + p[:, 0] * e, cy + p[:, 1] * e
        for tri in ((0, 1, 2), (0, 2, 3)):
            x, y, z, uv = sx[list(tri)], sy[list(tri)], p[list(tri), 2], coins[list(tri), 3:5]
            x0, x1 = max(0, int(np.floor(x.min()))), min(larg - 1, int(np.ceil(x.max())))
            y0, y1 = max(0, int(np.floor(y.min()))), min(haut - 1, int(np.ceil(y.max())))
            if x1 < x0 or y1 < y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if abs(d) < 1e-9:
                continue
            a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
            b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
            g = 1 - a - b
            m = (a >= -1e-6) & (b >= -1e-6) & (g >= -1e-6)
            zz = a * z[0] + b * z[1] + g * z[2]
            m &= zz < zb[y0:y1 + 1, x0:x1 + 1]
            if not m.any():
                continue
            u = (a * uv[0, 0] + b * uv[1, 0] + g * uv[2, 0]) * T - .5
            v = (a * uv[0, 1] + b * uv[1, 1] + g * uv[2, 1]) * T - .5
            u0, v0 = np.clip(np.floor(u).astype(int), 0, T - 2), np.clip(np.floor(v).astype(int), 0, T - 2)
            fu, fv = np.clip(u - u0, 0, 1)[..., None], np.clip(v - v0, 0, 1)[..., None]
            px = (atlas[v0, u0] * (1 - fu) + atlas[v0, u0 + 1] * fu) * (1 - fv) + (atlas[v0 + 1, u0] * (1 - fu) + atlas[v0 + 1, u0 + 1] * fu) * fv
            al = px[..., 3]
            m &= al > .1
            zone = img[y0:y1 + 1, x0:x1 + 1]
            zone[m] = zone[m] * (1 - al[m][:, None]) + px[..., :3][m] * l * al[m][:, None]
            zb[y0:y1 + 1, x0:x1 + 1][m & (al > .5)] = zz[m & (al > .5)]
    return img


def main():
    args = sys.argv[1:]
    dossier, sortie = Path(args[0]), args[1]
    pose, cachees, zoom, nums = 0, set(), None, []
    i = 2
    while i < len(args):
        if args[i] == "--pose":
            pose = ("repos", "prise", "index").index(args[i + 1]); i += 2
        elif args[i] == "--cache":
            cachees = {int(x) for x in args[i + 1].split(",")}; i += 2
        elif args[i] == "--zoom":
            zoom = args[i + 1]; i += 2
        else:
            nums.append(int(args[i])); i += 1
    nums = nums or [0]
    angles = (0, .6, -1.57, 3.14) if zoom is None else (0, .7)
    L, H = (300, 560) if zoom is None else (520, 560)
    planche = np.zeros((H * len(nums), L * len(angles), 3))
    for r, n in enumerate(nums):
        atlas, faces = lire(dossier, n, pose, cachees)
        for k, a in enumerate(angles):
            planche[r * H:(r + 1) * H, k * L:(k + 1) * L] = dessiner(atlas, faces, a, L, H, zoom)
    Image.fromarray((np.clip(planche, 0, 1) * 255).astype(np.uint8)).save(sortie, quality=90)


if __name__ == "__main__":
    main()
