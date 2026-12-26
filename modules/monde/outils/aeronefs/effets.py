#!/usr/bin/env python3
"""Image des effets (explosions, fumée, feu, terre) : textures/effets/nuee.png.   python effets.py [dossier]

Bouffées de fumée : vrais volumes calculés en 3D (lobes en chou-fleur), éclairés de trois côtés. Rouge : lumière venue d'en haut, vert : de la
gauche, bleu : de la droite, alpha : épaisseur. Le programme de dessin (shaders/core/nuee) mélange les trois selon le soleil, et fait rougeoyer les
creux tant que la bouffée est chaude : la même image sert à la boule de feu et à la fumée noire qu'elle devient.
Cases de l'image (1024 x 1024) : voir CASES, recopiées dans fr.heraliz.airstrike.client.fx.Nuee.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cuire import bruit, marche                                                  # noqa: E402

SORTIE = Path(__file__).resolve().parents[2] / "src/client/resources/assets/airstrike/textures/effets"
CASES = {**{f"bouffee_{i}": (256 * (i % 4), 256 * (i // 4), 256, 256) for i in range(8)},
         **{f"flamme_{i}": (128 * i, 512, 128, 256) for i in range(8)},
         "gerbe": (0, 768, 256, 256), "brulure": (256, 768, 256, 256), "sillon": (512, 768, 256, 256),
         "anneau": (768, 768, 128, 128), "halo": (896, 768, 128, 128),
         **{f"eclat_{i}": (768 + 32 * i, 896, 32, 32) for i in range(8)},
         "trait": (768, 928, 128, 32), "etoile": (896, 928, 96, 96), "poussiere": (768, 960, 64, 64)}


def bouffee(graine, n=132):
    """Un nuage à lobes : sphère bosselée par un bruit en billes, lumière qui traverse la matière."""
    t = np.linspace(-1, 1, n)
    X, Y, Z = np.meshgrid(t, t, t, indexing="ij")      # X droite, Y haut, Z vers l'œil
    g = np.random.default_rng(graine)
    d = np.full(X.shape, -9.0)
    for _ in range(16):                                  # lobes
        c = g.normal(size=3)
        c = c / np.linalg.norm(c) * g.uniform(0.25, 0.50)
        r = g.uniform(0.28, 0.42)
        d = np.maximum(d, r - np.sqrt((X - c[0]) ** 2 + (Y - c[1]) ** 2 + (Z - c[2]) ** 2))
    P = np.stack([X, Y, Z], -1)
    b = 0
    a, f = 1.0, 2.4
    for o in range(4):                                   # creux nets, bosses rondes : chou-fleur
        b = b + a * np.abs(2 * bruit(P, f, graine * 7 + o, 1) - 1)
        a *= 0.55
        f *= 2.0
    d = d + 0.20 * (b - 0.72)
    e = marche(-0.03, 0.15, d) * (0.55 + 0.45 * marche(0.0, 0.3, d))
    e *= marche(1.0, 0.84, np.sqrt(X ** 2 + Y ** 2 + Z ** 2))
    k = 13.0 * 2 / n * 0.95
    haut = np.exp(-k * 0.85 * (np.cumsum(e[:, ::-1], 1)[:, ::-1] - e))
    droite = np.exp(-k * 0.85 * (np.cumsum(e[::-1], 0)[::-1] - e))
    gauche = np.exp(-k * 0.85 * (np.cumsum(e, 0) - e))
    vu = np.exp(-k * 1.6 * (np.cumsum(e[:, :, ::-1], 2)[:, :, ::-1] - e))
    pas = 1 - np.exp(-k * 1.6 * e)
    A = (vu * pas).sum(2)
    im = np.stack([(vu * pas * L).sum(2) / np.maximum(A, 1e-4) for L in (haut, gauche, droite)] + [A], -1)
    im = np.stack([gaussian_filter(im[..., i], 0.5) for i in range(4)], -1)
    im = im.transpose(1, 0, 2)[::-1]                     # lignes de haut en bas
    from PIL import Image as I
    s = np.stack([np.asarray(I.fromarray(im[..., i].astype(np.float32)).resize((256, 256), I.BICUBIC)) for i in range(4)], -1)
    c = s[..., :3]
    c = np.clip(c / np.percentile(c[s[..., 3] > 0.5], 98, axis=0), 0, 1) ** 0.75
    s[..., :3] = c
    y, x = np.mgrid[0:256, 0:256] / 127.5 - 1
    s[..., 3] = np.clip(s[..., 3] * marche(0.995, 0.90, np.hypot(x, y)), 0, 1)
    return s


def flammes():
    """Huit images de la vie d'une flamme : elle naît, se dresse en trois langues, puis se détache du sol. Bords francs, comme dessinés. Rouge, vert et bleu :
    ce qui a déjà refroidi (0 au coeur, 1 au bord et à la pointe) ; alpha : la forme."""
    H, W = 256, 128
    y, x = np.mgrid[0:H, 0:W]
    v = 1 - (y + 0.5) / H
    u = (x + 0.5) / W * 2 - 1
    haut = [0.42, 0.68, 0.90, 1.00, 1.00, 0.96, 0.88, 0.74]
    pied = [0.0, 0.0, 0.0, 0.0, 0.05, 0.16, 0.32, 0.50]
    s = []
    for i in range(8):
        t = i * 0.34
        n = lambda fu, fv, vit, g, o=2: bruit(np.stack([u * fu, v * fv - t * vit, 0 * u + g], -1), 1, g, o)
        w = u + (n(1.3, 1.9, 1.5, 3) - 0.5) * 1.5 * v ** 0.8 + 0.12 * np.sin(v * 6 - t * 3.4) * v
        # trois langues : la grande au milieu, une plus basse de chaque côté
        l = np.maximum.reduce([h * np.clip(1 - (np.abs(w - c) / d) ** 2, 0, 1) ** 0.62 for c, d, h in ((0.02, 0.50, 0.98), (-0.44, 0.36, 0.60 + 0.12 * math.sin(t * 4)), (0.46, 0.34, 0.52 + 0.14 * math.cos(t * 5)))])
        h = l * haut[i] * (0.62 + 0.72 * n(3.6, 2.2, 2.2, 9)) - v
        b = v - pied[i] - 0.16 * (n(3.0, 2.0, 1.0, 17) - 0.35) * (pied[i] > 0) - 0.35 * pied[i] * np.abs(u)
        # pied arrondi, bord franc : posée dans l'herbe, la flamme n'a plus de trait droit en bas
        rond = v - 0.015 - 0.20 * np.clip(np.abs(u) / 0.80, 0, 1) ** 2 - 0.05 * (n(5.0, 0.0, 1.0, 31) - 0.5)
        f = marche(0.0, 0.030, h) * (marche(0.0, 0.05, b) if pied[i] else marche(0.0, 0.022, rond))
        froid = 1 - marche(0.02, 0.62, h * (0.30 + 1.25 * n(4.6, 2.2, 2.6, 23, 3)))
        froid = np.clip(np.maximum(froid, 0.9 * marche(0.16, 0.02, b if pied[i] else rond)) + 0.25 * marche(0.45, 1.0, v), 0, 1)
        s.append(np.stack([froid, froid, froid, f], -1))
    return s


def gerbe():
    """Terre projetée : mottes et filets qui partent en éventail d'un point au bas de l'image."""
    g = np.random.default_rng(12)
    H = W = 512
    im, lu = np.zeros((H, W)), np.zeros((H, W))
    for _ in range(620):                                 # mottes : courtes traînées dans le sens du jet, de plus en plus rares en haut
        a = g.normal(0, 0.30)
        L = g.uniform(0.10, 1.0) ** 0.8 * (1 - 0.30 * abs(a))
        r = g.uniform(0.8, 6.5) ** 1.25 * (1.25 - 0.8 * L) * 0.8
        l = g.uniform(0.01, 0.055)
        x1, y1 = W / 2 + math.sin(a) * L * W * 0.62 + g.normal(0, 7), H - 8 - math.cos(a) * L * H * 0.93
        for t in np.linspace(0, 1, 12):
            x, y = x1 - math.sin(a) * l * (1 - t) * W, y1 + math.cos(a) * l * (1 - t) * H
            q = max(0.8, r * (0.3 + 0.7 * t))
            i0, i1, j0, j1 = int(y - q - 1), int(y + q + 2), int(x - q - 1), int(x + q + 2)
            if i0 < 0 or j0 < 0 or i1 >= H or j1 >= W:
                continue
            yy, xx = np.mgrid[i0:i1, j0:j1]
            m = np.clip(1.5 - np.hypot(yy - y, xx - x) / q, 0, 1) * (0.10 + 0.90 * t ** 2)
            lu[i0:i1, j0:j1] = np.where(m > im[i0:i1, j0:j1], 0.40 + 0.6 * np.clip(0.5 - (yy - y) / q * 0.5 - (xx - x) / q * 0.15, 0, 1), lu[i0:i1, j0:j1])
            im[i0:i1, j0:j1] = np.maximum(im[i0:i1, j0:j1], m)
    y, x = np.mgrid[0:H, 0:W]
    v, u = 1 - y / H, x / W * 2 - 1
    voile = marche(1.0, 0.25, np.abs(u) / (0.20 + 0.62 * v ** 0.8)) * marche(1.02, 0.35, v + 0.55 * (0.5 - bruit(np.stack([u * 5, v * 3, 0 * u], -1), 1, 14, 3))) * marche(0.22, 0.62, bruit(np.stack([u * 9, v * 5, 0 * u], -1), 1, 4, 4, 0.6)) * 0.92
    A = np.clip(np.maximum(im * marche(0.12, 0.45, v + 0.2), voile) * marche(1.0, 0.86, np.abs(u)), 0, 1)
    c = np.clip(np.where(im > 0.25, lu, 0.42 + 0.5 * bruit(np.stack([u * 8, v * 6 + u * 2, 0 * u], -1), 1, 17, 4, 0.6)), 0, 1)
    r = np.stack([c, c, c, A], -1)
    return np.stack([np.asarray(Image.fromarray(r[..., i].astype(np.float32)).resize((256, 256), Image.BOX)) for i in range(4)], -1)


def disque(n):
    y, x = np.mgrid[0:n, 0:n]
    x, y = (x + 0.5) / n * 2 - 1, (y + 0.5) / n * 2 - 1
    return x, y, np.hypot(x, y), np.arctan2(y, x)


def pareil(c, a):
    return np.stack([np.clip(c, 0, 1)] * 3 + [np.clip(a, 0, 1)], -1)


def brulure():
    x, y, r, th = disque(256)
    c = np.stack([np.cos(th) * 3, np.sin(th) * 3, 0 * r], -1)
    ray = bruit(np.stack([np.cos(th) * 9, np.sin(th) * 9, r * 1.2], -1), 1, 5, 3)
    n = bruit(np.stack([x * 6, y * 6, 0 * x], -1), 1, 9, 4, 0.6)
    bord = 0.62 + 0.55 * (ray - 0.5) + 0.18 * (bruit(c, 1, 3, 2) - 0.5)
    a = marche(bord + 0.32, bord - 0.34, r) * (0.62 + 0.55 * n)
    a = np.clip(a + 0.25 * marche(0.35, 0.0, r), 0, 1) * marche(1.0, 0.86, r)
    return pareil(0.25 + 0.55 * n * marche(0.1, 0.8, r), a)


def sillon():
    """Terre labourée : tranchée sombre au milieu, bourrelets clairs, mottes ; la longueur est en hauteur."""
    x, y, r, th = disque(256)
    P = np.stack([x * 7, y * 7, 0 * x], -1)
    n, f = bruit(P, 1, 21, 4, 0.6), bruit(P, 4, 23, 3, 0.6)
    raies = bruit(np.stack([x * 16, y * 1.6, 0 * x], -1), 1, 25, 3)
    l = np.abs(x + 0.10 * (n - 0.5)) / (0.78 - 0.18 * marche(-0.2, 0.9, y))
    c = 0.16 + 0.30 * raies * marche(0.75, 0.3, l) + marche(0.42, 0.72, l) * (0.42 + 0.35 * f)
    a = marche(1.0, 0.78, l + 0.35 * (f - 0.5)) * marche(1.0, 0.80, np.abs(y) + 0.2 * (n - 0.5))
    return pareil(c * (0.75 + 0.5 * f), a)


def anneau():
    x, y, r, th = disque(128)
    n = bruit(np.stack([np.cos(th) * 5, np.sin(th) * 5, r * 3], -1), 1, 31, 3)
    a = np.exp(-((r - 0.86) / 0.055) ** 2) * (0.6 + 0.7 * n) + 0.35 * marche(0.35, 0.86, r) * (r < 0.87) * n
    return pareil(np.ones_like(r), a * marche(1.0, 0.95, r))


def halo():
    x, y, r, th = disque(128)
    a = np.clip(np.exp(-(r / 0.17) ** 2) + 0.42 * np.exp(-(r / 0.42) ** 2), 0, 1) * marche(1.0, 0.62, r)
    return pareil(np.ones_like(r), a)


def etoile():
    x, y, r, th = disque(96)
    a = np.exp(-(r / 0.16) ** 2)
    for k, l in ((0.35, 1.0), (1.42, 0.7), (2.55, 0.9), (0.95, 0.5)):
        u, v = x * math.cos(k) + y * math.sin(k), -x * math.sin(k) + y * math.cos(k)
        a = a + 0.85 * np.exp(-(v / 0.035) ** 2) * np.exp(-(np.abs(u) / (0.40 * l)) ** 1.5)
    return pareil(np.ones_like(r), np.clip(a, 0, 1) * marche(1.0, 0.8, r))


def trait():
    y, x = np.mgrid[0:32, 0:128]
    u, v = (x + 0.5) / 128, (y + 0.5) / 16 - 1
    a = np.exp(-(v / (0.16 + 0.22 * u)) ** 2) * marche(0.0, 0.85, u) * marche(1.0, 0.93, u)
    return pareil(np.ones_like(a), a)


def eclat(graine):
    g = np.random.default_rng(graine + 50)
    y, x = np.mgrid[0:32, 0:32]
    x, y = (x + 0.5) / 16 - 1, (y + 0.5) / 16 - 1
    d = np.full(x.shape, 9.0)
    k = g.integers(4, 7)
    al = g.uniform(1.0, 2.1)
    for i in range(k):
        a = math.tau * (i + g.uniform(-0.25, 0.25)) / k
        d = np.minimum(d, g.uniform(0.40, 0.70) - (x * math.cos(a) * al + y * math.sin(a)))
    a = marche(-0.03, 0.05, d)
    pli = x * math.cos(graine) + y * math.sin(graine)
    c = 0.45 + 0.35 * (pli > 0.05) + 0.25 * marche(0.12, 0.0, d) + 0.15 * (bruit(np.stack([x * 5, y * 5, 0 * x], -1), 1, graine, 2) - 0.5)
    return pareil(c, a)


def poussiere():
    x, y, r, th = disque(64)
    n = bruit(np.stack([x * 2.4, y * 2.4, 0 * x], -1), 1, 41, 4, 0.6)
    return pareil(0.6 + 0.4 * n, marche(0.95, 0.15, r + 0.7 * (0.5 - n)) * 0.9)


def main():
    sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else SORTIE
    sortie.mkdir(parents=True, exist_ok=True)
    im = np.zeros((1024, 1024, 4), np.float32)

    def poser(nom, a):
        x, y, w, h = CASES[nom]
        im[y:y + h, x:x + w] = a
    for i in range(8):
        poser(f"bouffee_{i}", bouffee(100 + i))
        poser(f"eclat_{i}", eclat(i))
    for i, f in enumerate(flammes()):
        poser(f"flamme_{i}", f)
    for f in (gerbe, brulure, sillon, anneau, halo, trait, etoile, poussiere):
        poser(f.__name__, f())
    im = (np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(im, "RGBA").save(sortie / "nuee.png", optimize=True)
    contours(im[..., 3])
    print("nuee.png", (sortie / "nuee.png").stat().st_size, "octets")


def contours(a):
    """Jusqu'où va chaque image (bouffées, halo, étoile, flammes, gerbe) dans huit directions, 1 = le bord du cadre : à recopier dans Nuee.CONTOURS si
    l'image change. Rend les lignes Java."""
    L = []
    for nom, x, y, w, h, seuil in ([(f"bouffée {i}", 256 * (i % 4), 256 * (i // 4), 256, 256, 0.016) for i in range(8)] + [("halo", 896, 768, 128, 128, 0.012), ("étoile", 896, 928, 96, 96, 0.012)]
                                   + [(f"flamme {i}", 128 * i, 512, 128, 256, 0.02) for i in range(8)] + [("gerbe", 0, 768, 256, 256, 0.02)]):
        b = a[y:y + h, x:x + w] / 255.0
        yy, xx = np.nonzero(b > seuil)
        u, v = (xx + 0.5) / w * 2 - 1, 1 - (yy + 0.5) / h * 2
        t = [min(1.0 if k % 2 == 0 else 1.4143, float((u * np.cos(k * np.pi / 4) + v * np.sin(k * np.pi / 4)).max()) + 3.2 / w) for k in range(8)]
        L.append("            {" + ", ".join(f"{q:.3f}f" for q in t) + "}")
        print(L[-1] + ",  //", nom, f"{(b > seuil).mean():.2f} du cadre")
    return L


def pleins(a, haut=1.0):
    """Valeur basse (une sur huit est en dessous) de chaque case (16 points de côté) des huit bouffées (16 x 16 cases) puis des huit flammes (8 x 16), une lettre par case (a : 0, z : ``haut``) : à recopier dans Nuee.PLEIN (opacité)
    et Nuee.TENUE (résistance à l'usure, comme dans le programme) si l'image change. Rend les lignes Java."""
    L = []
    for x0, y0, l in [(256 * (i % 4), 256 * (i // 4), 256) for i in range(8)] + [(128 * i, 512, 128) for i in range(8)]:
        b = np.pad(a[y0:y0 + 256, x0:x0 + l], 2)
        m = [[np.percentile(b[y * 16:y * 16 + 20, x * 16:x * 16 + 20], 12) for x in range(l // 16)] for y in range(16)]
        L.append('            "' + "".join(chr(97 + min(25, int(v / haut * 25 + 1e-6))) for r in m for v in r) + '"')
    return L


if __name__ == "__main__":
    main()
