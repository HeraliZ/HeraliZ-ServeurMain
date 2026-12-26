"""Atlas des trois tableaux du casino : gagnants, perdants, parieurs (textures/machine/tableau_gagnants.png, 1024 x 512, et sa
lueur). Rectangles partagés avec BoardDesign.java (en vrais pixels).

    python atlas_tableaux.py DOSSIER_RENDUS DOSSIER_TEXTURES
"""
import math
import sys

import numpy as np

import atlas_plinko as ap
import atlas_rotten as ar
import dessin2d as d2
import feuille_bornes as fb
import symboles2d as s2
from dessin2d import LAITON, NOIR, OR, Relief, bruit, flou, rgb

R = dict(ecran=(0, 0, 384, 256), neige=(384, 0, 128, 128), vitre=(384, 128, 128, 128), facade=(512, 0, 512, 176), voile=(0, 256, 384, 256), fronton=(512, 176, 512, 112), couronne=(384, 256, 128, 128),
         crane=(384, 384, 128, 128), jetons=(512, 384, 128, 128), bois=(640, 288, 192, 128), laiton=(832, 288, 128, 128), noir=(960, 288, 64, 64), sombre=(960, 352, 64, 64), led=(640, 416, 64, 64),
         ampoule=(704, 416, 64, 64), bande=(768, 416, 256, 16), tube=(512, 288, 128, 64))
O = dict(coul=OR, metal=1, rug=0.18)
# écran, en pixels du modèle (BoardDesign)
SX0, SX1, SY0, SY1 = -5.6, 21.6, 16.8, 35.2


def ecran(w, h):
    """Dalle éteinte : noir bleuté, légère clarté au centre, fine trame."""
    y, x = s2.grille(h, w)
    u, v = x / w - 0.5, y / h - 0.45
    f = rgb(0x070B10) + rgb(0x1A2632) * (np.exp(-((u / 0.55) ** 2 + (v / 0.5) ** 2)) * 0.75)[..., None]
    f *= (0.93 + 0.07 * (np.arange(h) % 2))[:, None, None]
    b = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y))
    return (f * np.clip(0.45 + b / 26, 0, 1)[..., None]).clip(0, 1).astype(np.float32)


def voile(w, h):
    """Mise en page lumineuse, en gris (teintée par la machine) : bandeau du titre, filets des lignes, bandeau du record."""
    k = 3
    W, H = w * k, h * k
    y, x = s2.grille(H, W)
    X, Y = SX0 + (SX1 - SX0) * x / W, SY1 - (SY1 - SY0) * y / H
    f = np.zeros((H, W), np.float32)
    cote = np.clip(np.minimum(X - SX0 - 0.5, SX1 - 0.5 - X) / 3.0, 0, 1)
    px = (SY1 - SY0) / H

    def filet(yy, force, e=0.045):
        return np.clip((e - np.abs(Y - yy)) / px + 0.5, 0, 1) * force * cote
    f += np.clip((Y - (SY1 - 4.35)) / 4.35, 0, 1) ** 1.3 * 0.30 * (0.35 + 0.65 * np.exp(-((X - 8) / 9) ** 2))
    f += filet(SY1 - 4.35, 0.85, 0.07)
    for i in range(8):
        yy = SY1 - 5.4 - i * 1.45
        if i % 2 == 0:
            f += ((Y > yy - 0.725) & (Y < yy + 0.725)) * 0.055 * np.clip(cote * 4, 0, 1)
        f += filet(yy - 0.725, 0.20)
    f += np.clip((SY0 + 1.62 - Y) / 1.62, 0, 1) * 0.16 * np.clip(cote * 3, 0, 1)
    # losange au milieu du filet du titre
    d = np.abs(X - 8) + np.abs(Y - (SY1 - 4.35)) - 0.26
    f = np.maximum(f, np.clip(-d / px + 0.5, 0, 1))
    f += np.exp(-(((X - 8) / 15) ** 2 + ((Y - 27) / 9) ** 2)) * 0.055
    b = np.minimum(np.minimum(X - SX0, SX1 - X), np.minimum(Y - SY0, SY1 - Y))
    f *= np.clip(b / 0.5, 0, 1)
    f = d2.reduire(f, w, h).clip(0, 1)
    return np.repeat(f[..., None], 3, -1)


def laurier(r, cx, cy, l, s, n=7, t=7.0, coul=OR):
    """Branche de laurier : part du bas au centre et monte vers le côté s (-1 ou 1)."""
    for i in range(n):
        a = math.radians(8 + 118 * i / (n - 1))
        x, y = cx + s * l * math.sin(a), cy + l * math.cos(a) * 0.92
        for e in (-1, 1):
            b = a - math.radians(90) + e * 0.62
            dx, dy = s * -math.cos(b + math.pi / 2 + 0.2 * e), math.sin(b + math.pi / 2)
            f = t * (1.15 - 0.35 * i / n)
            tx, ty = s * math.cos(a), -math.sin(a)
            nx, ny = s * math.sin(a) * e, math.cos(a) * e
            ux, uy = tx * 0.8 + nx * 0.6, ty * 0.8 + ny * 0.6
            x1, y1 = x + ux * f * 1.7, y + uy * f * 1.7
            X, Y = r.X - (x + x1) / 2, r.Y - (y + y1) / 2
            p, q = X * ux + Y * uy, -X * uy + Y * ux
            d = (np.hypot(p / (0.95 * f), q / (0.40 * f)) - 1) * 0.40 * f
            r.bosse(d, 2.4, 2.4, True, coul=coul, metal=0.15, rug=0.2)


def facade():
    """Socle : acajou verni, trois médailles d'or, d'argent et de bronze sur un podium de laiton."""
    w, h = 512, 176
    r = fb.bois_verni(w, h, 41)
    e = r.rect(7, 7, w - 7, h - 7, 5)
    r.bosse(np.abs(e) - 2.2, 2.6, 2.2, True, **O)
    p = r.rect(22, 22, w - 22, h - 22, 4)
    r.bosse(p, -3.0, 4)
    r.bosse(np.abs(p + 5) - 1.1, 1.4, 1.1, True, **O)
    for i, (x, y, t, c, num) in enumerate(((w / 2, 74, 34, 0xFFC94A, "1"), (w / 2 - 108, 92, 27, 0xDDE4EA, "2"), (w / 2 + 108, 92, 27, 0xE08A4A, "3"))):
        r.bosse(r.rond(x, y, t), 5, 4, True, coul=c, metal=0.1, rug=0.2)
        r.bosse(r.rond(x, y, t * 0.80), -2, 2)
        n = r.texte(num, x, y, t * 0.86)
        r.bosse(n, 3, 2.4, True, coul=c, metal=0.05, rug=0.2)
        r.peint(np.abs(n) - 1.0, 0x2A1808, 0, 0.5, force=0.75)
    r.bosse(r.rect(w / 2 - 54, 122, w / 2 + 54, 128, 1), 3, 3, True, **O)
    for s in (-1, 1):
        r.bosse(r.rect(w / 2 + s * 108 - 42, 134, w / 2 + s * 108 + 42, 140, 1), 3, 3, True, **O)
        laurier(r, w / 2 + s * 196, 92, 24, -1, 6, 6.0, 0xFFD466)
        laurier(r, w / 2 + s * 196, 92, 24, 1, 6, 6.0, 0xFFD466)
        s2_etoile(r, w / 2 + s * 196, 86, 12)
    c, _ = r.rendre()
    return c[..., :3], np.zeros((h, w, 3), np.float32)


def s2_etoile(r, cx, cy, t, coul=0xFFC94A):
    pts = []
    for i in range(10):
        a, q = -math.pi / 2 + i * math.pi / 5, t if i % 2 == 0 else t * 0.42
        pts.append((cx + q * math.cos(a), cy + q * math.sin(a)))
    r.bosse(r.polygone(pts), 3.4, 4.5, coul=coul, metal=0.15, rug=0.18)


def fronton():
    """Fronton cintré : émail vert sombre, rayons, lauriers de laiton de part et d'autre du médaillon."""
    w, h = 512, 112
    r = Relief(w, h, 0x12382A, 0, 0.18)
    a = np.arctan2(r.Y - h * 0.62, r.X - w / 2)
    d = np.hypot(r.X - w / 2, r.Y - h * 0.62)
    r.c = rgb(0x0C261C) + (rgb(0x1F6A4A) - rgb(0x0C261C)) * ((0.5 + 0.5 * np.sign(np.sin(a * 22))) * np.clip(1.1 - d / 300, 0.15, 1) * 0.75)[..., None]
    for s in (-1, 1):
        for i in range(9):
            x = w / 2 + s * (62 + i * 17)
            y = h * 0.66 - 0.0009 * (i * 17) ** 2 + 0.10 * i * i
            for e in (-1, 1):
                ux, uy = s * 0.86, -0.5 * e
                f = 9.5 - 0.35 * i
                X, Y = r.X - (x + ux * f), r.Y - (y + uy * f)
                p, q = X * ux + Y * uy, -X * uy + Y * ux
                r.bosse((np.hypot(p / f, q / (0.42 * f)) - 1) * 0.42 * f, 2.6, 2.6, True, coul=0xFFD466, metal=0.2, rug=0.2)
        r.bosse(r.trait(w / 2 + s * 56, h * 0.66, w / 2 + s * 206, h * 0.70, 1.5), 1.6, 1.5, True, **O)
    c, _ = r.rendre()
    return c[..., :3], np.zeros((h, w, 3), np.float32)


def medaillon(k):
    """Médaillon rond : couronne (gagnants), crâne (perdants), piles de jetons (parieurs)."""
    n = 128
    fond = (0x8E1418, 0x23262C, 0x14306E)[k]
    r = Relief(n, n, fond, 0, 0.2)
    r.alpha(r.rond(64, 64, 62))
    r.c *= (1.25 - 0.5 * r.Y / n)[..., None]
    r.bosse(np.abs(r.rond(64, 64, 56)) - 5.5, 6, 5.5, True, coul=0xFFC94A, metal=0.35, rug=0.16)
    for i in range(24):
        a = 2 * math.pi * i / 24
        r.bosse(r.rond(64 + 56 * math.cos(a), 64 + 56 * math.sin(a), 1.6), 1.6, 1.6, True, coul=0xFFE6A0, metal=0.3, rug=0.2)
    if k == 0:
        pts = [(34, 82), (30, 46), (47, 62), (64, 36), (81, 62), (98, 46), (94, 82)]
        r.bosse(r.polygone(pts), 6, 5, True, coul=0xFFC94A, metal=0.5, rug=0.16)
        r.bosse(r.rect(33, 84, 95, 93, 2), 5, 4, True, coul=0xFFC94A, metal=0.5, rug=0.16)
        for x, y, q in ((30, 44, 4.6), (64, 33, 5.4), (98, 44, 4.6)):
            r.bosse(r.rond(x, y, q), 5, q, True, coul=0xFFE08A, metal=0.4, rug=0.12)
        for x, c in ((46, 0x3A9AF0), (64, 0xF03A3A), (82, 0x3A9AF0)):
            r.bosse(r.rond(x, 75, 4.4), 3, 4.4, True, coul=c, metal=0, rug=0.06)
    elif k == 1:
        d = np.minimum(np.hypot((r.X - 64) / 1.08, (r.Y - 57) / 1.0) - 26, r.rect(49, 68, 79, 90, 6))
        r.bosse(d, 7, 8, True, coul=0xF2EAD6, metal=0, rug=0.4)
        for s in (-1, 1):
            r.bosse(np.hypot((r.X - 64 - s * 11), (r.Y - 59) / 1.08) - 7.8, -4, 3, coul=0x1A0E10, metal=0, rug=0.5)
        r.bosse(r.polygone([(64, 67), (59.5, 76), (68.5, 76)]), -3, 2, coul=0x1A0E10, metal=0, rug=0.5)
        for x in (54, 60.7, 67.3, 74):
            r.peint(r.trait(x, 81, x, 90, 0.9), 0x3A2A24, 0, 0.5)
    else:
        for x, n2, c in ((44, 4, 0xD8342A), (84, 5, 0xF2B414), (64, 7, 0x2F9A4A)):
            for i in range(n2):
                y = 92 - i * 7.2
                d = r.rect(x - 15, y - 6.4, x + 15, y, 2)
                r.bosse(d, 3, 2.4, True, coul=c, metal=0, rug=0.2)
                for q in (-9, 0, 9):
                    r.peint(np.maximum(d, np.abs(r.X - x - q) - 2.0), 0xFBF4E4, 0, 0.3)
    c, _ = r.rendre(0.55, 0.62)
    c = d2.bouche_bords(c)
    return c, c[..., :3] * c[..., 3:] * 0.22


def main():
    textures = sys.argv[2]
    A = d2.Atlas(1024, 512)
    A.c[..., :3] = 0.03
    e = ecran(384, 256)
    v = voile(384, 256)
    q = np.random.RandomState(1)
    ne = np.repeat((q.rand(128, 128, 1) ** 2.2).astype(np.float32), 3, -1)
    A.pose(R["ecran"], e, e * 0.9)
    A.pose(R["voile"], v, v)
    A.pose(R["neige"], ne, ne)
    A.pose(R["vitre"], ar.vitre(128, 128), None)
    A.pose(R["facade"], *facade())
    A.pose(R["fronton"], *fronton())
    for i, n in enumerate(("couronne", "crane", "jetons")):
        A.pose(R[n], *medaillon(i))
    A.pose(R["bois"], *fb.bois_verni(192, 128, 37).rendre())
    A.pose(R["laiton"], d2.reduire(fb.laiton()[0][..., :3], 128, 128))
    A.pose(R["noir"], *fb.noir())
    A.pose(R["sombre"], np.zeros((64, 64, 3), np.float32) + 0.045)
    A.pose(R["led"], np.ones((64, 64, 3), np.float32), np.ones((64, 64, 3), np.float32))
    A.pose(R["ampoule"], *fb.ampoule())
    A.pose(R["bande"], *fb.bande(LAITON))
    # tube de verre depoli (éteint) : la lumière teintée est ajoutée par-dessus
    y, x = s2.grille(64, 128)
    t = np.interp(x / 128, (0, 0.12, 0.30, 0.5, 0.88, 1), (0.10, 0.34, 0.72, 0.46, 0.26, 0.08)).astype(np.float32)
    A.pose(R["tube"], np.repeat(t[..., None], 3, -1), np.repeat(np.interp(x / 128, (0, 0.2, 0.5, 0.8, 1), (0.25, 0.8, 1, 0.8, 0.25)).astype(np.float32)[..., None], 3, -1))
    m = A.c[..., :3]
    f = np.where(m < 0.5, m * 1.22, 0.61 + (m - 0.5) * 0.78).clip(0, 1)
    for n in ("ecran", "voile", "neige"):
        x, y, w, h = R[n]
        f[y:y + h, x:x + w] = m[y:y + h, x:x + w]
    A.c[..., :3] = f
    A.ecrire(textures + "/tableau_gagnants.png", textures + "/tableau_gagnants_glow.png", (512, 256))


if __name__ == "__main__":
    main()
