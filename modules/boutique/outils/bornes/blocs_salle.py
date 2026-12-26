"""Murs et sols du casino (textures/block, 64 x 64 comme avant) : mêmes blocs, mêmes dessins, mais propres et sans taches qui se
répètent ; toutes les images se raccordent d'un bloc à l'autre.

    python blocs_salle.py DOSSIER_BLOCS
"""
import math
import os
import sys

import numpy as np
from PIL import Image

import dessin2d as d2
from dessin2d import LAITON, OR, Relief, flou, rgb

N, SS = 64, 4


def bruit(ech, graine=0, octaves=3):
    """Bruit doux 0..1 qui se raccorde sur les bords ; ech = taille des taches, en pixels."""
    q, s, t, a = np.random.RandomState(graine), 0.0, 0.0, 1.0
    for o in range(octaves):
        k = max(2, int(round(N / max(1.0, ech / 2 ** o))))
        g = np.tile(q.rand(k, k).astype(np.float32), (3, 3))
        im = np.asarray(Image.fromarray(g).resize((N * SS * 3,) * 2, Image.BICUBIC))
        s, t, a = s + a * im[N * SS:2 * N * SS, N * SS:2 * N * SS], t + a, a * 0.55
    s = s / t
    return ((s - s.min()) / (s.max() - s.min() + 1e-6)).astype(np.float32)


def grain(graine=0, r=0.6):
    f = np.random.RandomState(graine).rand(N * SS, N * SS).astype(np.float32) - 0.5
    f = np.tile(f, (3, 3))[N * SS - 8:2 * N * SS + 8, N * SS - 8:2 * N * SS + 8]
    f = flou(f, r * SS)[8:-8, 8:-8]
    return f / (np.abs(f).max() + 1e-6)


def surface(coul, metal=0.0, rug=0.5):
    return Relief(N, N, coul, metal, rug, ss=SS)


def fini(r, ambiance=0.52, soleil=0.55, creux=0.5):
    """Éclaire la tuile entourée d'elle-même (les ombres des bords se raccordent)."""
    g = Relief(N + 24, N + 24, 0, ss=SS)
    m = 12 * SS
    for n in "zcmrla":
        a = getattr(r, n)
        setattr(g, n, np.pad(a, ((m, m), (m, m)) + ((0, 0),) * (a.ndim - 2), mode="wrap"))
    # le reflet du métal ne dépend pas de la hauteur dans la tuile
    g.Y = np.full_like(g.Y, g.h / 2)
    c, _ = g.rendre(ambiance, soleil, creux)
    return c[12:12 + N, 12:12 + N]


def joint(d, l):
    """Distance au joint le plus proche d'un réseau de pas l."""
    return np.abs((d + l / 2) % l - l / 2)


def veines(a, b, graine, force=0.55, finesse=0.02, plein=0.35):
    """Veines de marbre obliques qui se raccordent : a, b = nombre de passages par bloc en x et en y."""
    X, Y = np.meshgrid((np.arange(N * SS) + 0.5) / SS, (np.arange(N * SS) + 0.5) / SS)
    t = (a * X + b * Y) / N + force * bruit(34, graine, 4)
    e = np.abs((t + 0.5) % 1 - 0.5)
    k = np.clip(bruit(26, graine + 50, 2) * 1.7 - plein, 0, 1)
    return (np.exp(-(e / finesse) ** 2) * k).astype(np.float32)


def beton(huile=False):
    r = surface(0x8E908C if not huile else 0x6E716F, 0, 0.6 if not huile else 0.35)
    r.c *= (0.93 + 0.12 * bruit(30, 1 + huile) + 0.05 * grain(2, 0.35))[..., None]
    e = np.minimum(joint(r.X, N), joint(r.Y, N))
    r.bosse(e - 0.7, -1.4, 0.8)
    if not huile:
        for x in (10, N - 10):
            for y in (10, N - 10):
                r.bosse(r.rond(x, y, 2.0), -1.6, 1.0, coul=0x6A6C69)
    return fini(r)


def parpaing(coul=0xA2A49F, marque=False):
    r = surface(coul, 0, 0.7)
    r.c *= (0.94 + 0.10 * bruit(20, 5) + 0.08 * grain(3, 0.3))[..., None]
    r.z += 0.35 * grain(4, 0.4)
    rang = (r.Y // 16).astype(int)
    e = np.minimum(joint(r.Y, 16), joint(r.X + 16 * (rang % 2), 32))
    r.bosse(e - 0.75, -1.8, 0.9, coul=0x7C7E7A)
    if marque:
        from atlas_plinko import enseigne_carte
        z = r.z.copy()
        c = r.c.copy()
        enseigne_carte(r, 32, 32, 13, 0, 0xC99A3A, 0.0, 0)
        # pochoir passé : la peinture a gardé le grain du parpaing
        r.c = c + (r.c - c) * (0.42 + 0.20 * bruit(9, 15))[..., None]
        r.z = z
    return fini(r)


def briques():
    r = surface(0xA5472F, 0, 0.7)
    rang = (r.Y // 8).astype(int)
    col = ((r.X + 8 * (rang % 2)) % N // 16).astype(int)
    t = np.random.RandomState(4).uniform(0.86, 1.12, (8, 4)).astype(np.float32)[rang, col]
    r.c *= (t * (0.96 + 0.08 * grain(5, 0.35)))[..., None]
    e = np.minimum(joint(r.Y, 8), joint(r.X + 8 * (rang % 2), 16))
    r.bosse(-(e - 0.65), 1.7, 0.9)
    r.peint(e - 0.65, 0xC9BEAC, 0, 0.8)
    return fini(r)


def enduit():
    r = surface(0xE6DABB, 0, 0.7)
    r.z += 0.5 * bruit(16, 8) + 0.12 * grain(6, 0.5)
    r.c *= (0.97 + 0.05 * bruit(32, 9))[..., None]
    return fini(r, 0.58, 0.46)


def bois(r, graine, clair, fonce, vertical=False, pas=5.0):
    """Veinage de bois le long de x (ou de y), qui se raccorde."""
    a = r.Y if not vertical else r.X
    b = bruit(26, graine, 2)
    v = 0.5 + 0.5 * np.sin(2 * math.pi * (a * round(N / pas) / N + 1.1 * b))
    v = 0.6 * v + 0.4 * np.asarray(Image.fromarray(np.random.RandomState(graine).rand(*((N * 2, 8) if not vertical else (8, N * 2))).astype(np.float32)).resize((N * SS, N * SS), Image.BICUBIC)).clip(0, 1)
    r.c = rgb(clair) * v[..., None] + rgb(fonce) * (1 - v)[..., None]
    return r


def lambris():
    r = bois(surface(0), 3, 0x8A5230, 0x6A3C20, True, 9)
    e = r.rect(0, 0, N, N)
    r.bosse(np.minimum(joint(r.X, N), joint(r.Y, N)) - 0.6, -1.6, 0.8, coul=0x331B0E)
    p = r.rect(8, 8, N - 8, N - 8, 1)
    r.bosse(np.abs(p) - 1.6, 2.4, 1.6, True)
    r.bosse(np.abs(p + 4.2) - 0.7, 0.9, 0.7, True, coul=LAITON, metal=0.7, rug=0.25)
    r.bosse(p + 7, 1.6, 3)
    return fini(r)


def damier():
    r = surface(0xF1EEE7, 0, 0.18)
    n = ((r.X // 32).astype(int) + (r.Y // 32).astype(int)) % 2 == 0
    ve = np.clip(veines(1, 2, 12) + veines(2, -1, 13, 0.7, 0.015), 0, 1)
    r.c = np.where(n[..., None], rgb(0x1B1B22) + rgb(0x8A8A96) * (ve * 0.45)[..., None], rgb(0xF1EEE7) - (ve * 0.20 + 0.05 * bruit(30, 14))[..., None])
    r.bosse(np.minimum(joint(r.X, 32), joint(r.Y, 32)) - 0.45, -1.0, 0.6, coul=0x6E6A62)
    return fini(r, 0.60, 0.42)


def marbre_noir():
    r = surface(0x17171D, 0, 0.12)
    r.c += rgb(0xD8A644) * (veines(1, 1, 21, 0.8, 0.017, -0.15) * 0.95)[..., None] + rgb(0xC99A3C) * (veines(-1, 2, 24, 0.9, 0.012, 0.1) * 0.7)[..., None]
    r.c += rgb(0x8E8E9A) * (veines(2, 1, 22, 0.9, 0.012) * 0.30)[..., None]
    r.c += (0.03 * bruit(24, 23))[..., None]
    return fini(r, 0.62, 0.42)


def moquette():
    """Losanges d'or sur rouge profond, étoiles et anneaux aux croisements."""
    r = surface(0x8A1820, 0, 0.9)
    u, v = joint(r.X + r.Y, 32) / math.sqrt(2), joint(r.X - r.Y, 32) / math.sqrt(2)
    r.peint(np.minimum(u, v) - 1.0, 0x5C0E16)
    r.peint(np.minimum(u, v) - 0.55, 0xC89232)
    x, y = (r.X + 16) % 32 - 16, (r.Y + 16) % 32 - 16
    d = np.hypot(x, y)
    a = np.arctan2(y, x)
    # étoiles aux croisements pairs, anneaux aux autres
    x2, y2 = r.X % 32 - 16, r.Y % 32 - 16
    r.peint(d - (3.2 + 1.7 * np.cos(8 * a)), 0xE2B044)
    r.peint(d - 1.3, 0x8A1820)
    d2_ = np.hypot(x2, y2)
    r.peint(np.abs(d2_ - 4.0) - 0.7, 0xE2B044)
    r.peint(d2_ - 1.5, 0xE2B044)
    r.z += 0.9 * grain(7, 0.35)
    r.c *= (0.94 + 0.10 * grain(8, 0.3))[..., None]
    return fini(r)


def tapis():
    r = surface(0x74111F, 0, 0.9)
    u, v = joint(r.X + r.Y, 64) / math.sqrt(2), joint(r.X - r.Y, 64) / math.sqrt(2)
    for e, c in ((1.5, 0x4E0A14), (0.5, 0xB98436)):
        r.peint(np.minimum(u, v) - e, c)
    for cx, cy in ((0, 0), (32, 32), (64, 0), (0, 64), (64, 64)):
        x, y = np.abs(r.X - cx), np.abs(r.Y - cy)
        d, a = np.hypot(x, y), np.arctan2(y, x)
        r.peint(d - (6.4 + 2.2 * np.cos(4 * a)), 0xB98436)
        r.peint(d - (5.2 + 2.2 * np.cos(4 * a)), 0x74111F)
        r.peint(d - (2.2 + 0.9 * np.cos(4 * a)), 0xD8A646)
    for cx, cy in ((32, 0), (0, 32), (64, 32), (32, 64)):
        r.peint(np.abs(r.X - cx) + np.abs(r.Y - cy) - 3.6, 0xB98436)
        r.peint(np.abs(r.X - cx) + np.abs(r.Y - cy) - 2.0, 0x4E0A14)
    r.z += 0.9 * grain(9, 0.35)
    r.c *= (0.94 + 0.10 * grain(10, 0.3))[..., None]
    return fini(r)


def parquet():
    h = bois(surface(0), 31, 0xB87A44, 0x99612F, False, 6).c
    v = bois(surface(0), 32, 0xB87A44, 0x99612F, True, 6).c
    r = surface(0x8A5A30, 0, 0.3)
    cx, cy = (r.X // 32).astype(int), (r.Y // 32).astype(int)
    k = (cx + cy) % 2 == 0
    r.c = np.where(k[..., None], h, v)
    lame = np.where(k, r.Y // 8, r.X // 8).astype(int)
    r.c *= np.random.RandomState(5).uniform(0.90, 1.08, (8, 2, 2)).astype(np.float32)[lame, cx, cy][..., None]
    e = np.minimum(np.minimum(joint(r.X, 32), joint(r.Y, 32)), np.where(k, joint(r.Y, 8), joint(r.X, 8)))
    r.bosse(e - 0.35, -1.0, 0.5, coul=0x5A3518)
    return fini(r)


def palettes():
    r = bois(surface(0), 41, 0xBE935C, 0x9C7444, False, 5)
    l = (r.Y // 16).astype(int)
    r.c *= np.array([1.0, 0.92, 1.05, 0.96], np.float32)[l][..., None]
    r.bosse(joint(r.Y, 16) - 1.1, -3.0, 1.2, coul=0x3A2614)
    r.rivets([(x, 8 + 16 * i) for i in range(4) for x in (6, N - 6)], 1.4, 1.0, coul=0x8E949A, metal=1, rug=0.3)
    return fini(r)


def carton():
    r = surface(0xC79A62, 0, 0.8)
    r.z += 0.22 * np.sin(r.X * 2 * math.pi / 4)
    r.c *= (0.96 + 0.07 * bruit(32, 51))[..., None]
    r.bosse(joint(r.Y, N) - 0.5, -0.8, 0.6, coul=0x9A7242)
    return fini(r)


def tole(coul, metal):
    r = surface(coul, metal, 0.32)
    u = (r.X % 8) / 8
    r.z += 2.6 * (0.5 - 0.5 * np.cos(2 * math.pi * u))
    r.c *= (0.95 + 0.08 * bruit(32, 61) + 0.03 * grain(11, 0.4))[..., None]
    r.rivets([(x, y) for x in (4, 36) for y in (6, N - 6)], 1.3, 1.0, coul=0xC8CED4, metal=1, rug=0.25)
    return fini(r, 0.50, 0.62)


def blindage():
    r = surface(0x2F4A42, 0.08, 0.32)
    r.c *= (0.95 + 0.09 * bruit(32, 71))[..., None]
    r.bosse(np.minimum(joint(r.X, 32), joint(r.Y, 32)) - 0.6, -1.8, 0.8, coul=0x14201C)
    pts = [(cx + a, cy + b) for cx in (0, 32) for cy in (0, 32) for a, b in ((4, 4), (28, 4), (4, 28), (28, 28), (16, 4), (16, 28), (4, 16), (28, 16))]
    r.rivets(pts, 1.25, 1.1, coul=LAITON, metal=1, rug=0.25)
    return fini(r)


def sacs():
    r = surface(0x2A2418, 0, 0.8)
    r.z -= 2
    for i in range(4):
        for j in range(-1, 3):
            x, y = 32 * j + 16 * (i % 2) + 16, 16 * i + 8
            for q in (0, N):
                d = r.rect(x - 15.2 + q, y - 7.4, x + 15.2 + q, y + 7.4, 6)
                r.bosse(d, 5, 6, True, coul=0xB7A27A)
                r.peint(np.maximum(np.abs(d + 2.2) - 0.35, -d - 4), 0x8A7650, force=0.7)
    r.z += 0.35 * grain(12, 0.4)
    r.c *= (0.95 + 0.10 * grain(13, 0.35))[..., None]
    return fini(r)


def bache():
    r = surface(0x2A6CC4, 0, 0.35)
    r.z += 2.6 * bruit(30, 81, 2) + 0.15 * np.sin(r.X * math.pi) + 0.15 * np.sin(r.Y * math.pi)
    r.c *= (0.94 + 0.10 * bruit(32, 82))[..., None]
    return fini(r, 0.55, 0.52)


def grillage():
    r = surface(0xB4BCC4, 0.05, 0.3)
    a = np.abs((r.X + r.Y + 8) % 16 - 8) / math.sqrt(2) - 0.85
    b = np.abs((r.X - r.Y + 8) % 16 - 8) / math.sqrt(2) - 0.85
    r.a = r._k(np.minimum(a, b))
    r.bosse(a, 1.4, 0.9, True)
    r.bosse(b, 1.4, 0.9, True)
    c = d2.bouche_bords(fini(r))
    c[..., 3] = (c[..., 3] > 0.42).astype(np.float32)
    return c


def poteau(vieux):
    """Tranche du grillage : un tube d'acier, à la place exacte de l'ancien."""
    al = vieux[..., 3]
    r = surface(0xAEB6BE, 0.05, 0.3)
    xs = np.where(al.max(0) > 0.5)[0]
    c, h = (xs.min() + xs.max() + 1) / 2, (xs.max() + 1 - xs.min()) / 2
    r.z += 3.5 * np.sqrt(np.clip(1 - ((r.X - c) / h) ** 2, 0, 1))
    k = fini(r)
    k[..., 3] = al
    return k


def main():
    d = sys.argv[1]
    T = dict(beton_bunker=beton(), beton_tache=beton(True), parpaing=parpaing(), parpaing_tague=parpaing(marque=True), briques_sales=briques(), enduit_creme=enduit(), lambris=lambris(),
             damier_marbre=damier(), marbre_noir=marbre_noir(), moquette_casino=moquette(), tapis_bordeaux=tapis(), parquet_use=parquet(), palettes=palettes(), carton=carton(),
             tole_ondulee=tole(0x4E6E58, 0.05), tole_rouillee=tole(0x8E9AA4, 0.05), blindage=blindage(), sacs_sable=sacs(), bache_bleue=bache(), grillage=grillage())
    T["grillage_edge"] = poteau(np.asarray(Image.open(os.path.join(d, "grillage_edge.png")).convert("RGBA"), np.float32) / 255)
    for n, c in T.items():
        p = os.path.join(d, n + ".png")
        v = Image.open(p)
        if n != "grillage" and n != "grillage_edge":
            c = c.copy()
            c[..., 3] = 1
        d2.image(c).convert(v.mode).save(p, optimize=True)
    # éclats quand on casse : tôle peinte et bois verni au lieu de la rouille
    for n, c in (("caisse_particle", 0x7A4526), ("decor_particle", 0x545B63)):
        p = os.path.join(d, n + ".png")
        v = Image.open(p)
        r = surface(c, 0.1, 0.3)
        r.c *= (0.92 + 0.16 * bruit(20, 91))[..., None]
        k = fini(r)
        k[..., 3] = 1
        d2.image(k).resize(v.size, Image.LANCZOS).convert(v.mode).save(p, optimize=True)


if __name__ == "__main__":
    main()
