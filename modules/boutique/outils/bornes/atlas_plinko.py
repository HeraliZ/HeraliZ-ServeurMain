"""Atlas du Plinko (textures/machine/plinko.png et plinko_glow.png). Rectangles partagés avec PlinkoDesign.java.

    python atlas_plinko.py DOSSIER_RENDUS DOSSIER_TEXTURES
"""
import math
import sys

import numpy as np

import atlas_rotten as ar
import dessin2d as d2
import feuille_bornes as fb
import symboles2d as s2
from dessin2d import LAITON, NOIR, OR, Relief, bruit, flou, rgb

R = dict(plateau=(0, 0, 640, 704), enseigne=(0, 704, 640, 112), panneau=(0, 816, 640, 160), bois=(640, 0, 256, 192), laiton=(896, 0, 128, 128), neon=(640, 192, 256, 64), clou=(896, 128, 64, 64),
         bille=(960, 128, 64, 64), bac=(640, 256, 128, 128), noir=(768, 256, 64, 64), chaud=(832, 256, 64, 64), ampoule=(896, 256, 64, 64), bande=(640, 384, 256, 16), vitre=(640, 400, 128, 160))
CX, DX, DY, ROW0, RANGS = 8.0, 2.8, 2.7, 51.6, 12
X0, X1, Y0, Y1 = -13.5, 29.5, 13.9, 58.5            # face du plateau, en pixels du modèle
O = dict(coul=OR, metal=1, rug=0.18)


def plateau():
    """Laque bleu nuit : soleil d'or qui part de l'entonnoir, losanges, encadrement ; une rondelle et une ombre sous chaque clou."""
    w, h = 640, 704
    r = Relief(w, h, 0x10204E, 0, 0.16, ss=2)
    kx, ky = w / (X1 - X0), h / (Y1 - Y0)

    def P(x, y):
        return (x - X0) * kx, (Y1 - y) * ky
    cx, cy = P(CX, ROW0 + 3.4)
    a = np.arctan2(r.X - cx, r.Y - cy)
    d = np.hypot(r.X - cx, r.Y - cy)
    ra = 0.5 + 0.5 * np.sign(np.sin(a * 24))
    r.c = rgb(0x101F52) + (rgb(0x2A54BC) - rgb(0x101F52)) * (ra * np.clip(1.15 - d / 820, 0.22, 1) * 0.80)[..., None]
    r.c += rgb(0x3F78E8) * (np.exp(-(d / 210) ** 2) * 0.42)[..., None]
    # semis de petits losanges d'or très discrets
    u, v = (r.X % 40) - 20, (r.Y % 40) - 20
    lo = np.abs(u) + np.abs(v) - 2.6
    r.peint(lo, 0xC89A3A, 0, 0.4, force=0.30)
    # triangle d'or qui borde le champ de clous
    top = P(CX, ROW0 + 1.2)
    ga, dr = P(CX - 7.75 * DX, ROW0 - RANGS * DY + 0.4), P(CX + 7.75 * DX, ROW0 - RANGS * DY + 0.4)
    for e, hh in ((0, 2.6), (11, 1.4)):
        for s, q in ((-1, ga), (1, dr)):
            x0, y0 = top[0] + s * (2.9 * kx + e), top[1] - e * 0.4
            r.bosse(r.trait(x0, y0, q[0] + s * e, q[1], 2.4 if e == 0 else 1.1), hh, 2.0, True, **O)
    # cadre
    e = r.rect(13, 13, w - 13, h - 13, 6)
    r.bosse(np.abs(e) - 2.4, 2.8, 2.4, True, **O)
    r.bosse(np.abs(e + 9) - 0.9, 1.2, 0.9, True, **O)
    for x, y in ((40, 40), (w - 40, 40)):
        s2.meandre(r, x - 15, y - 13, 30, 26, 2.0, O)
    # pique, cœur, carreau, trèfle dans les deux grands coins
    for i, (x, y, t) in enumerate(((92, 150, 30), (w - 92, 150, 30), (62, 262, 22), (w - 62, 262, 22))):
        enseigne_carte(r, x, y, t, i, 0xE0B04A)
    im, _ = r.rendre(0.55, 0.55)
    im = im[..., :3]
    y, x = s2.grille(h, w)
    g = im * 0.16 + rgb(0x3F78E8) * (np.exp(-(np.hypot(x - cx, y - cy) / 200) ** 2) * 0.10)[..., None]
    # clous : ombre portée vers le bas à droite, rondelle de laiton
    for q in range(RANGS):
        for k in range(q + 3):
            px, py = P(CX + (k - (q + 2) / 2) * DX, ROW0 - q * DY)
            ys, ye, xs, xe = max(0, int(py - 30)), min(h, int(py + 40)), max(0, int(px - 30)), min(w, int(px + 40))
            yy, xx = y[ys:ye, xs:xe], x[ys:ye, xs:xe]
            om = np.exp(-(((xx - px - 5) / 8) ** 2 + ((yy - py - 9) / 12) ** 2)) * 0.62
            im[ys:ye, xs:xe] *= (1 - om)[..., None]
            dd = np.hypot(xx - px, yy - py)
            an = np.clip(10.2 - dd, 0, 1) * np.clip(dd - 3.0, 0, 1)
            li = 0.72 + 0.42 * np.clip((-(xx - px) - (yy - py)) / 14, -1, 1)
            im[ys:ye, xs:xe] = im[ys:ye, xs:xe] * (1 - an[..., None]) + (rgb(0xF0BE50) * li[..., None]).clip(0, 1) * an[..., None]
    return im.clip(0, 1), g.clip(0, 1)


def enseigne_carte(r, cx, cy, t, k, coul, h=2.4, metal=1):
    """Pique, cœur, carreau ou trèfle (k = 0..3), demi-hauteur t."""
    X, Y = (r.X - cx) / t, (r.Y - cy) / t
    ax = np.abs(X)
    pied = np.maximum(ax - 0.10 - 0.42 * np.clip(Y - 0.45, 0, 1), np.maximum(Y - 1.0, 0.2 - Y))
    if k == 0:
        d = np.minimum(np.hypot(ax - 0.40, Y - 0.22) - 0.42, np.maximum(ax * 0.8 - Y * 0.6 - 0.608, Y + 0.032))
        d = np.minimum(d, np.maximum(ax - 0.40, np.maximum(-0.1 - Y, Y - 0.30)))
        d = np.minimum(d, pied)
    elif k == 1:
        d = np.minimum(np.hypot(ax - 0.42, Y + 0.38) - 0.46, np.maximum(ax * 0.8 + Y * 0.6 - 0.568, -0.104 - Y))
        d = np.minimum(d, np.maximum(ax - 0.42, np.maximum(-0.38 - Y, Y)))
    elif k == 2:
        d = (ax * 1.30 + np.abs(Y) - 1.0) * 0.62
    else:
        d = np.minimum(np.minimum(np.hypot(ax - 0.44, Y - 0.20) - 0.42, np.hypot(X, Y + 0.48) - 0.42), np.hypot(X, Y) - 0.2)
        d = np.minimum(d, pied)
    r.bosse(r.masque((d < 0).astype(np.float32)), h, 3.0, True, coul=coul, metal=metal, rug=0.2)


def mot(r, t, cx, cy, taille, coul=OR, h=5, espace=6, ombre=0x05070E, metal=1, biseau=4.0):
    d = r.texte(t, cx, cy, taille, espace=espace)
    r.peint(d - 3.5, ombre, 0, 0.5)
    r.bosse(d, h, biseau, True, coul=coul, metal=metal, rug=0.16)
    return d


def enseigne():
    """PLINKO en grandes lettres d'or sur émail rouge, rampe d'ampoules peintes tout autour."""
    w, h = 640, 112
    r = Relief(w, h, 0x8E1418, 0, 0.18)
    y = r.Y / h
    r.c *= (1.25 - 0.55 * np.abs(y - 0.4) * 2)[..., None]
    e = r.rect(5, 5, w - 5, h - 5, 16)
    r.peint(-(e + 19), NOIR, 0, 0.25)
    r.bosse(np.abs(e + 20) - 1.6, 2.0, 1.6, True, **O)
    r.bosse(np.abs(e) - 3, 3.4, 3, True, **O)
    d = mot(r, "PLINKO", w / 2, h / 2 + 1, 52, espace=14)
    for s in (-1, 1):
        for i, k in enumerate((0, 1)):
            enseigne_carte(r, w / 2 + s * (196 + 46 * i), h / 2 + 1, 15, k if s < 0 else k + 2, 0xFFC23A)
    c, _ = r.rendre()
    c = c[..., :3]
    yy, xx = s2.grille(h, w)
    g = c * 0.22 + d2.reduire(r._k(d), w, h)[..., None] * rgb(0xFFC85A) * 0.55
    pts = [(16 + (w - 32) * i / 38, q) for i in range(39) for q in (15, h - 15)] + [(q, 15 + (h - 30) * i / 5) for i in range(1, 5) for q in (15, w - 15)]
    for px, py in pts:
        ys, ye, xs, xe = max(0, int(py - 9)), min(h, int(py + 10)), max(0, int(px - 9)), min(w, int(px + 10))
        dd = np.hypot(xx[ys:ye, xs:xe] - px, yy[ys:ye, xs:xe] - py)
        k = np.clip(5.2 - dd, 0, 1)[..., None]
        v = rgb(0xFFE6A8) * np.interp(dd, (0, 3, 5.2), (1.0, 0.9, 0.62))[..., None]
        c[ys:ye, xs:xe] = c[ys:ye, xs:xe] * (1 - k) + v * k
        g[ys:ye, xs:xe] = g[ys:ye, xs:xe] * (1 - k) + v * k * 0.75 + rgb(0xFFB040) * (np.exp(-(dd / 4.5) ** 2) * 0.22)[..., None]
    return c.clip(0, 1), g.clip(0, 1)


def panneau():
    """Façade du meuble : acajou verni, trois caissons, l'invite en lettres d'or."""
    w, h = 640, 160
    r = fb.bois_verni(w, h, 23)
    e = r.rect(8, 8, w - 8, h - 8, 5)
    r.bosse(np.abs(e) - 2.2, 2.6, 2.2, True, **O)
    for x0, x1 in ((22, 112), (124, w - 124), (w - 112, w - 22)):
        p = r.rect(x0, 22, x1, h - 22, 4)
        r.bosse(p, -3.0, 4)
        r.bosse(np.abs(p + 5) - 1.1, 1.4, 1.1, True, **O)
    enseigne_carte(r, 67, h / 2, 34, 0, 0xFFC24E, 3.4, 0.15)
    enseigne_carte(r, w - 67, h / 2, 34, 1, 0xFFC24E, 3.4, 0.15)
    mot(r, "LÂCHEZ LA BILLE", w / 2, 62, 30, coul=0xFFC24E, espace=4, metal=0.1, h=3, biseau=2.0)
    d = r.texte("VISEZ LES BORDS", w / 2, 113, 17, espace=5)
    r.peint(d - 2, 0x1A0804, 0, 0.5)
    r.peint(d, 0xF4E6C4, 0, 0.3)
    for s in (-1, 1):
        x = w / 2 + s * 168
        f = np.minimum(r.trait(x - s * 26, 113, x, 113, 2.0), np.minimum(r.trait(x + s * 3, 113, x - s * 9, 104, 2.0), r.trait(x + s * 3, 113, x - s * 9, 122, 2.0)))
        r.bosse(f, 2.0, 2.0, True, **O)
    c, _ = r.rendre()
    return c[..., :3], np.zeros((h, w, 3), np.float32)


def clou():
    """Tête de clou en laiton poli, vue de face."""
    r = Relief(64, 64, 0xFFC848, 0.25, 0.3)
    r.alpha(r.rond(32, 32, 28))
    r.bosse(r.rond(32, 32, 28), 14, 28, True)
    c, _ = r.rendre(creux=0.2)
    y, x = s2.grille(64, 64)
    c[..., :3] += (np.exp(-(((x - 23) / 5) ** 2 + ((y - 22) / 4) ** 2)) * 0.75)[..., None]
    c = d2.bouche_bords(c.clip(0, 1))
    return c, c[..., :3] * c[..., 3:] * 0.18


def bac():
    """Bac émaillé (teinté par la machine) : bord arrondi, reflet franc, liseré sombre."""
    r = Relief(128, 128, 0xF4F4F4, 0, 0.12)
    e = r.rect(3, 3, 125, 125, 12)
    r.bosse(e, 9, 9, True)
    r.bosse(np.abs(e + 15) - 1.2, -1.4, 1.2)
    c, _ = r.rendre(0.62, 0.45)
    y, x = s2.grille(128, 128)
    c = c[..., :3] * (1.04 - 0.30 * y / 128)[..., None]
    c += (np.clip(1 - np.abs(y - 17) / 7, 0, 1) * np.clip(np.minimum(x, 127 - x) / 18 - 0.5, 0, 1) * 0.35)[..., None]
    k = d2.reduire(r._k(e), 128, 128)[..., None]
    return (c * k + 0.10 * (1 - k)).clip(0, 1), np.zeros((128, 128, 3), np.float32)


def main():
    textures = sys.argv[2]
    A = d2.Atlas(1024)
    A.c[..., :3] = 0.03
    A.pose(R["plateau"], *plateau())
    A.pose(R["enseigne"], *enseigne())
    A.pose(R["panneau"], *panneau())
    A.pose(R["bois"], *fb.bois_verni(256, 192, 29).rendre())
    A.pose(R["laiton"], d2.reduire(fb.laiton()[0][..., :3], 128, 128))
    A.pose(R["neon"], np.ones((64, 256, 3), np.float32), np.ones((64, 256, 3), np.float32))
    A.pose(R["clou"], *clou())
    A.pose(R["bille"], fb.chrome()[0][..., :3], fb.chrome()[0][..., :3] * 0.35)
    A.pose(R["bac"], *bac())
    A.pose(R["noir"], *fb.noir())
    y, x = s2.grille(64, 64)
    c = rgb(0xFFE6B0) * np.interp(np.hypot(x - 32, y - 32), (0, 20, 45), (1, 0.95, 0.7))[..., None]
    A.pose(R["chaud"], c.astype(np.float32), c.astype(np.float32))
    A.pose(R["ampoule"], *fb.ampoule())
    A.pose(R["bande"], *fb.bande(LAITON))
    A.pose(R["vitre"], ar.vitre(128, 160), None)
    m = A.c[..., :3]
    A.c[..., :3] = np.where(m < 0.5, m * 1.22, 0.61 + (m - 0.5) * 0.78).clip(0, 1)
    A.ecrire(textures + "/plinko.png", textures + "/plinko_glow.png", (512, 512))


if __name__ == "__main__":
    main()
