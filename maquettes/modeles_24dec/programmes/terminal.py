#!/usr/bin/env python3
"""
Terminal d'extraction : même géométrie, même disposition de la planche (tuiles de 16 sur 128), image quatre fois plus fine (512 x 512, entité : hors de la
grande texture des blocs). Matières photographiées (CC0, ambientCG) qui se raccordent, décors dessinés huit fois plus grands puis réduits. Aucun texte,
aucun logo : touches nues, pictogrammes d'extraction (fusée, chevrons).      python3 terminal.py sortie.png
"""
import glob
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 64                                                            # une tuile
D = "TRAVAIL/modeles/atelier/matieres/"
rng = np.random.default_rng(5)


def photo(nom, cote=S, zoom=1, canal="Color"):
    """Photo entière (elle se raccorde), réduite puis répétée zoom fois."""
    im = Image.open(glob.glob(f"{D}{nom}/*_{canal}.*")[0]).convert("RGB")
    c = cote // zoom
    a = np.asarray(im.resize((c, c), Image.LANCZOS), float) / 255
    return np.tile(a, (zoom, zoom, 1))


def lum(a):
    return a @ [0.299, 0.587, 0.114]


def teinter(nom, coul, contraste=1.0, zoom=1, cote=S, sat=0.0):
    """Matière : relief de la photo, couleur voulue."""
    a = photo(nom, cote, zoom)
    l = lum(a)
    r = 1 + (l / max(l.mean(), 1e-3) - 1) * contraste
    c = np.array(coul, float) / 255
    out = c * r[..., None]
    if sat:
        out = out + (a - l[..., None]) * sat
    return np.clip(out, 0, 1)


def periodique(cote, taille, graine):
    """Bruit doux qui se raccorde (0..1)."""
    g = np.random.default_rng(graine).random((taille, taille))
    x = np.arange(cote) / cote * taille
    i = np.floor(x).astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    a = lambda u, v: g[np.ix_((i + v) % taille, (i + u) % taille)]
    fx, fy = f[None], f[:, None]
    return (a(0, 0) * (1 - fx) + a(1, 0) * fx) * (1 - fy) + (a(0, 1) * (1 - fx) + a(1, 1) * fx) * fy


def melange(a, b, m):
    return a * (1 - m[..., None]) + (np.array(b, float) / 255 if not isinstance(b, np.ndarray) else b) * m[..., None]


def rayures(a, n, graine, force=0.35, coul=(150, 156, 160)):
    im = Image.new("L", (S * 4, S * 4))
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(graine)
    for _ in range(n):
        x, y, t, L = r.uniform(20, 236), r.uniform(20, 236), r.uniform(0, 3.14), r.uniform(14, 60)
        d.line([(x, y), (x + L * math.cos(t), y + L * math.sin(t))], fill=int(r.uniform(90, 230)), width=int(r.integers(2, 5)))
    m = np.asarray(im.resize((S, S), Image.LANCZOS), float) / 255 * force
    return melange(a, coul, m)


def peint(coul, graine, eclats=0.62):
    """Acier peint kaki : éclats au métal bordés de rouille."""
    a = teinter("PaintedMetal004", coul, 0.22, 1) * (0.88 + 0.24 * periodique(S, 5, graine + 7))[..., None]
    b = 0.6 * periodique(S, 8, graine) + 0.4 * periodique(S, 16, graine + 1)
    a = melange(a, (150, 78, 34), np.clip((b - eclats) / 0.05, 0, 1) * 0.85)
    return melange(a, (96, 92, 86), np.clip((b - eclats - 0.075) / 0.03, 0, 1))


def dessin(w, h, f, fond):
    """Dessin fait 8 fois plus grand : f(ImageDraw, échelle) peint sur une image RVBA, posée sur le fond."""
    K = 8
    im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0))
    f(ImageDraw.Draw(im), K)
    q = np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255
    return fond * (1 - q[..., 3:]) + q[..., :3] * q[..., 3:]


def relief(w, h, forme, prof=0.5, flou=2.0):
    """Éclairage d'une forme en relief (masque dessiné 8 fois plus grand) : arêtes claires en haut à gauche, sombres en bas à droite."""
    K = 8
    im = Image.new("L", (w * K, h * K))
    forme(ImageDraw.Draw(im), K)
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(flou * K / 2)), float) / 255
    gy, gx = np.gradient(m)
    e = -(gx * 0.7 + gy * 0.9) * K * prof * 3
    e = np.asarray(Image.fromarray(np.clip(e * 127 + 128, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), float) / 127 - 128 / 127
    om = np.asarray(im.filter(ImageFilter.GaussianBlur(flou * K)).resize((w, h), Image.LANCZOS), float) / 255
    plein = np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255
    return e, np.clip(om - plein, 0, 1), plein                    # éclairage, ombre portée autour, plein


def eclairer(a, e, ombre=None):
    a = np.clip(a * (1 + e[..., None]) + np.maximum(e, 0)[..., None] * 0.10, 0, 1)
    return a * (1 - 0.65 * ombre[..., None]) if ombre is not None else a


def planche():
    P = np.zeros((512, 512, 3)) + np.array((38, 38, 42)) / 255
    t = {}
    plast = rayures(teinter("Plastic012A", (70, 80, 90), 0.45, 1) * (0.93 + 0.14 * periodique(S, 6, 2))[..., None], 10, 3, 0.45)
    t[0, 0] = plast
    t[1, 0] = teinter("Plastic012A", (44, 50, 57), 0.45) * (0.93 + 0.14 * periodique(S, 5, 4))[..., None]
    t[2, 0] = teinter("Rubber004", (31, 31, 33), 1.1, 2)
    t[3, 0] = teinter("Plastic012A", (27, 28, 31), 0.8, 2)
    # touche nue : cuvette, arêtes adoucies, usure au milieu
    e, o, m = relief(S, S, lambda d, k: d.rounded_rectangle((5 * k, 5 * k, 59 * k, 57 * k), 8 * k, fill=255), 0.75, 4)
    q = teinter("Plastic012A", (78, 83, 90), 0.6, 2)
    yy, xx = np.mgrid[0:S, 0:S] / S - 0.5
    q = q * (0.92 + 0.22 * np.exp(-((xx * 2.2) ** 2 + (yy * 2.4) ** 2) * 2.0))[..., None]
    t[4, 0] = eclairer(q * m[..., None] + np.array((22, 23, 26)) / 255 * (1 - m[..., None]), e)
    t[5, 0] = teinter("Plastic012A", (39, 41, 46), 0.7, 2)
    e, o, m = relief(S, S, lambda d, k: d.rounded_rectangle((3 * k, 3 * k, 61 * k, 61 * k), 5 * k, fill=255), -0.55, 3)
    t[6, 0] = eclairer(rayures(teinter("Plastic012A", (62, 69, 77), 0.35), 12, 8, 0.30), e)
    t[7, 0] = teinter("Plastic012A", (32, 35, 39), 0.4)
    t[0, 1] = peint((96, 110, 54), 11)
    t[1, 1] = peint((66, 76, 38), 21, 0.66)
    a = teinter("Metal021", (150, 153, 154), 0.8)
    t[2, 1] = melange(a, (150, 80, 38), np.clip((periodique(S, 8, 31) * 0.6 + periodique(S, 16, 32) * 0.4 - 0.68) / 0.06, 0, 1) * 0.8)
    t[3, 1] = teinter("PaintedMetal004", (38, 41, 28), 0.7)
    a = teinter("Fabric030", (186, 189, 184), 0.35, 2)                                            # scotch gris : trame fine, plis
    pli = np.abs(periodique(S, 6, 41) - 0.5)
    t[4, 1] = np.clip(a * (0.80 + 0.32 * np.clip(pli / 0.12, 0, 1))[..., None], 0, 1)
    yb = (np.arange(S) + 0.5) / S
    rond = (0.72 + 0.5 * np.exp(-((yb - 0.36) / 0.20) ** 2))[:, None, None]
    t[5, 1] = np.clip(teinter("Rubber004", (32, 32, 34), 0.5) * 1.0, 0, 1)
    t[6, 1] = np.clip(teinter("Rubber004", (176, 30, 26), 0.5) * 1.0, 0, 1)
    t[7, 1] = np.clip(teinter("PaintedMetal004", (206, 40, 30), 0.16) * (0.90 + 0.2 * periodique(S, 5, 71))[..., None], 0, 1)
    t[0, 2] = teinter("Rubber004", (40, 41, 44), 0.7)
    r = np.hypot(xx, yy) * 2
    f = np.clip(r, 0, 1)[..., None]
    t[1, 2] = np.clip((1 - f) * np.array((255, 244, 200)) / 255 + f * np.array((255, 104, 26)) / 255, 0, 1)
    for x, c in ((2, (80, 255, 130)), (3, (255, 62, 44))):
        t[x, 2] = np.clip((1 - f * 0.25) * np.array(c) / 255 + np.clip(0.55 - r, 0, 1)[..., None] * 0.8, 0, 1)
    # aérations, prises
    fentes = lambda d, k: [d.rounded_rectangle((x * k, 9 * k, (x + 3.6) * k, 55 * k), 1.8 * k, fill=255) for x in range(4, 60, 7)]
    e, o, m = relief(S, S, fentes, -0.8, 1.6)
    t[4, 2] = eclairer(melange(plast, (6, 6, 8), m), e * (1 - m))
    trous = lambda d, k: [d.rounded_rectangle((x * k, 20 * k, (x + w) * k, 44 * k), 2 * k, fill=255) for x, w in ((4, 14), (23, 18), (46, 14))]
    e, o, m = relief(S, S, trous, -0.9, 2)
    q = eclairer(melange(plast, (9, 9, 11), m), e * (1 - m))

    def broches(d, k):
        for x, w in ((4, 14), (23, 18), (46, 14)):
            d.rectangle(((x + 3) * k, 30 * k, (x + w - 3) * k, 35 * k), fill=(196, 160, 74, 255))
    t[5, 2] = dessin(S, S, broches, q)

    # autocollant : triangle d'avertissement, coin déchiré
    def autocollant(d, k):
        d.polygon([(2 * k, 2 * k), (46 * k, 2 * k), (52 * k, 9 * k), (62 * k, 18 * k), (62 * k, 62 * k), (2 * k, 62 * k)], fill=(232, 176, 26, 255))
        d.line([(32 * k, 11 * k), (55 * k, 52 * k), (9 * k, 52 * k), (32 * k, 11 * k), (55 * k, 52 * k)], fill=(26, 24, 22, 255), width=5 * k, joint="curve")
        d.polygon([(29 * k, 25 * k), (35 * k, 25 * k), (34 * k, 39 * k), (30 * k, 39 * k)], fill=(26, 24, 22, 255))
        d.ellipse((29.4 * k, 42 * k, 34.6 * k, 47.2 * k), fill=(26, 24, 22, 255))
    q = dessin(S, S, autocollant, plast)
    sale = np.clip((periodique(S, 5, 51) * 0.6 + periodique(S, 14, 52) * 0.4 - 0.50) / 0.25, 0, 1) * 0.45
    t[6, 2] = rayures(melange(q, (70, 54, 34), sale), 8, 9, 0.4, (90, 92, 92))

    # étiquette du fumigène : bandes orange et blanches, flèche
    def etiquette(d, k):
        d.rectangle((0, 0, 64 * k, 64 * k), fill=(226, 221, 206, 255))
        for y in (0, 52):
            d.rectangle((0, y * k, 64 * k, (y + 12) * k), fill=(226, 108, 24, 255))
        d.polygon([(32 * k, 17 * k), (44 * k, 31 * k), (37 * k, 31 * k), (37 * k, 47 * k), (27 * k, 47 * k), (27 * k, 31 * k), (20 * k, 31 * k)], fill=(38, 36, 34, 255))
    t[7, 2] = melange(dessin(S, S, etiquette, plast), (120, 96, 64), sale * 0.8)
    for (x, y), a in t.items():
        P[y * S:(y + 1) * S, x * S:(x + 1) * S] = a

    # écran (64 x 44 -> 256 x 176) : verre noir vert, lignes fines, reflet, vrai éclat d'impact ; place du texte laissée sombre
    W, H = 256, 176
    yy, xx = np.mgrid[0:H, 0:W]
    v = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
    e = np.zeros((H, W, 3)) + np.array((3, 22, 15)) / 255
    e *= (1.25 - 0.55 * np.clip(v, 0, 1.4))[..., None]
    e *= np.where(yy % 4 < 2, 1.0, 0.80)[..., None]
    b = np.exp(-(((xx * 0.55 + yy) - 70) / 24.0) ** 2) * 0.050 + np.exp(-(((xx * 0.55 + yy) - 112) / 9.0) ** 2) * 0.028
    e += b[..., None] * np.array((0.75, 0.95, 0.90))
    K = 4
    im = Image.new("L", (W * K, H * K))
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(12)
    cx, cy = 214, 26                                                                          # impact en haut à droite, loin du texte
    rays = []
    for i in range(13):
        a = 2 * math.pi * i / 13 + r.uniform(-0.16, 0.16)
        L = r.uniform(26, 62) if 0.4 < a < 3.6 else r.uniform(18, 40)
        p = [(cx, cy)]
        for s in range(1, 7):
            a += r.uniform(-0.13, 0.13)
            p.append((p[-1][0] + L / 6 * math.cos(a), p[-1][1] + L / 6 * math.sin(a)))
        rays.append(p)
        d.line([(x * K, y * K) for x, y in p], fill=int(r.uniform(130, 215)), width=int(r.integers(3, 6)), joint="curve")
    for s, k in ((1, 225), (2, 170), (3, 120), (4, 80)):
        for a, b_ in zip(rays, rays[1:] + rays[:1]):
            if r.random() < 0.78:
                d.line([(a[s][0] * K, a[s][1] * K), (b_[s][0] * K, b_[s][1] * K)], fill=k, width=3)
    d.ellipse(((cx - 3) * K, (cy - 3) * K, (cx + 3) * K, (cy + 3) * K), fill=250)
    f = np.asarray(im.resize((W, H), Image.LANCZOS), float) / 255
    ha = np.asarray(im.filter(ImageFilter.GaussianBlur(6 * K)).resize((W, H), Image.LANCZOS), float) / 255
    e = np.clip(e + ha[..., None] * np.array((0.20, 0.34, 0.28)) + f[..., None] * np.array((0.55, 0.72, 0.64)), 0, 1)
    P[192:192 + H, 0:W] = e

    # dos de l'écran : coque nervurée, vis, plaque ronde sans dessin, éraflures
    c = np.tile(teinter("Plastic012A", (72, 83, 93), 0.40, 1), (3, 4, 1))[:H, :W] * (0.86 + 0.28 * np.concatenate([np.concatenate([periodique(128, 4, i + 2 * j) for i in range(2)], 1) for j in range(2)])[:H, :W])[..., None]

    def nerv(d, k):
        d.rounded_rectangle((14 * k, 12 * k, 242 * k, 164 * k), 14 * k, fill=255)
        for x in (52, 84, 172, 204):
            d.rounded_rectangle((x * k, 30 * k, (x + 12) * k, 146 * k), 5 * k, fill=0)
        d.ellipse((101 * k, 61 * k, 155 * k, 115 * k), fill=0)
    e1, o1, m1 = relief(W, H, nerv, 0.55, 3)
    c = eclairer(c, e1, o1 * 0.6)
    e2, o2, m2 = relief(W, H, lambda d, k: d.ellipse((108 * k, 68 * k, 148 * k, 108 * k), fill=255), 0.6, 2)
    c = eclairer(melange(c, (52, 58, 63), m2), e2, o2)

    def deco(d, k):
        for x, y in ((24, 22), (232, 22), (24, 154), (232, 154)):
            d.ellipse(((x - 4) * k, (y - 4) * k, (x + 4) * k, (y + 4) * k), fill=(128, 130, 128, 255))
            d.line(((x - 2.4) * k, (y - 2.4) * k, (x + 2.4) * k, (y + 2.4) * k), fill=(30, 30, 32, 255), width=int(1.4 * k))
        for i in range(3):                                                                    # trois chevrons vers le haut
            y = 97 - i * 8
            d.line([(119 * k, y * k), (128 * k, (y - 7) * k), (137 * k, y * k)], fill=(214, 164, 40, 255), width=int(3.4 * k), joint="curve")
    c = dessin(W, H, deco, c)
    R = np.random.default_rng(77)
    im = Image.new("L", (W * 4, H * 4))
    d = ImageDraw.Draw(im)
    for _ in range(38):
        x, y, a, L = R.uniform(0, W * 4), R.uniform(0, H * 4), R.uniform(0, 3.14), R.uniform(20, 160)
        d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=int(R.uniform(70, 220)), width=int(R.integers(2, 6)))
    c = melange(c, (150, 156, 158), np.asarray(im.resize((W, H), Image.LANCZOS), float) / 255 * 0.35)
    P[192:192 + H, W:2 * W] = c

    # côté de la caisse (48 x 16 -> 192 x 64) : kaki, hélicoptère d'extraction et chevrons au pochoir
    c = np.concatenate([peint((96, 110, 54), 11), peint((96, 110, 54), 61, 0.60), peint((96, 110, 54), 81)], 1)

    def pochoir(d, k):
        j = (222, 176, 52, 255)
        x0 = 56
        d.ellipse(((x0 + 2) * k, 25 * k, (x0 + 36) * k, 47 * k), fill=j)
        d.polygon([((x0 + 30) * k, 30 * k), ((x0 + 70) * k, 31 * k), ((x0 + 70) * k, 35 * k), ((x0 + 30) * k, 41 * k)], fill=j)
        d.polygon([((x0 + 66) * k, 22 * k), ((x0 + 72) * k, 22 * k), ((x0 + 71) * k, 37 * k), ((x0 + 66) * k, 36 * k)], fill=j)
        d.rectangle(((x0 - 8) * k, 17 * k, (x0 + 50) * k, 20 * k), fill=j)
        d.rectangle(((x0 + 18) * k, 19 * k, (x0 + 22) * k, 27 * k), fill=j)
        d.rectangle(((x0 + 2) * k, 51 * k, (x0 + 40) * k, 54 * k), fill=j)
        for x in (10, 30):
            d.rectangle(((x0 + x) * k, 45 * k, (x0 + x + 3) * k, 52 * k), fill=j)
        for s, xs in ((1, (14, 24, 34)), (-1, (178, 168, 158))):
            for x in xs:
                d.line([((x - 5 * s) * k, 22 * k), (x * k, 35 * k), ((x - 5 * s) * k, 48 * k)], fill=j, width=int(4 * k), joint="curve")
    q = dessin(192, 64, pochoir, c)
    b = np.concatenate([0.5 * periodique(S, 9, s) + 0.5 * periodique(S, 20, s + 1) for s in (91, 95, 99)], 1)
    m = np.clip((b - 0.36) / 0.10, 0, 1)[..., None]                                               # pochoir écaillé
    P[384:448, 0:192] = q * m + c * (1 - m)
    return Image.fromarray((np.clip(P, 0, 1) * 255).round().astype(np.uint8))


if __name__ == "__main__":
    im = planche()
    im.save(sys.argv[1], optimize=True)
    print(im.size)
