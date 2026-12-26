"""Colonnes « Souffle du Loup » et « La Niche » de la feuille commune des bornes (voir feuille_bornes.py)."""
import math

import numpy as np

import dessin2d as d2
import symboles2d as s2
from dessin2d import LAITON, OR, Relief, bruit, flou, rgb


def planches(r, coul, fonce, n, graine=1, sens="v", joint=1.2):
    """Planches peintes et vernies : veines, joints creux."""
    H, W = r.z.shape
    ss = r.ss
    a, b = (r.X, r.Y) if sens == "v" else (r.Y, r.X)
    lar = (r.w if sens == "v" else r.h) / n
    i = np.floor(a / lar)
    q = np.random.RandomState(graine)
    te = q.uniform(0.86, 1.10, 64)[(i.astype(int)) % 64]
    dec = q.uniform(0, 900, 64)[(i.astype(int)) % 64]
    n1 = bruit(H, W, 0.35 * max(H, W), graine, 4)
    v = 0.5 + 0.5 * np.sin((a + 0.35 * lar * np.sin((b + dec) / (7.0 * lar))) * 2.3 + 6 * n1 + dec)
    f = d2.bruit(max(8, H // (14 if sens == "v" else 1)), max(8, W // (1 if sens == "v" else 14)), 4 * ss, graine + 5, 3)
    f = np.asarray(d2.Image.fromarray(f).resize((W, H), d2.Image.BICUBIC))
    k = np.clip(0.55 * v + 0.55 * f - 0.05, 0, 1)
    r.c = (rgb(fonce) + (rgb(coul) - rgb(fonce)) * k[..., None]) * te[..., None]
    d = np.minimum(a % lar, lar - a % lar)
    r.z += -2.2 * np.exp(-(d / joint) ** 2) + 0.12 * k
    return r


def medaillon(r, cx, cy, ra, fond, dessin):
    """Médaillon rond : fond sombre, anneau de laiton, dessin en relief doré."""
    o = dict(coul=OR, metal=1, rug=0.18)
    q = r.rond(cx, cy, ra)
    r.peint(q, fond, 0, 0.25)
    r.bosse(np.abs(q) - 2.6, 3.0, 2.6, True, **o)
    r.bosse(np.abs(q + 6) - 0.7, 1.0, 0.7, True, **o)
    dessin(r, o)


def patte2d(r, cx, cy, t, o, h=3.0):
    d = np.minimum(np.hypot((r.X - cx) / 1.12, r.Y - cy - 0.22 * t) - 0.30 * t, np.hypot((np.abs(r.X - cx) - 0.17 * t), r.Y - cy - 0.32 * t) - 0.17 * t)
    for x, y, q in ((0.46, -0.08, 0.135), (0.17, -0.36, 0.145)):
        d = np.minimum(d, np.hypot((np.abs(r.X - cx) - x * t) * 1.25, r.Y - cy - y * t) - q * t)
    r.bosse(d, h, 3.5, True, **o)
    return d


def os2d(r, cx, cy, t, o, h=3.0, inc=0.0):
    c, s = math.cos(inc), math.sin(inc)
    x, y = (r.X - cx) * c + (r.Y - cy) * s, -(r.X - cx) * s + (r.Y - cy) * c
    d = np.maximum(np.abs(x) - 0.62 * t, np.abs(y) - 0.13 * t)
    d = np.minimum(d, np.hypot(np.abs(x) - 0.68 * t, np.abs(y) - 0.13 * t) - 0.17 * t)
    r.bosse(d, h, 3.0, True, **o)
    return d


def cadre_flanc(r):
    o = dict(coul=LAITON, metal=1, rug=0.2)
    r.bosse(np.abs(r.rect(6, 6, 122, 442, 8)) - 1.8, 2.0, 1.8, True, **o)
    r.bosse(np.abs(r.rect(14, 15, 114, 300, 6)) - 1.0, 1.3, 1.0, True, **o)
    q = r.rect(16, 312, 112, 432, 6)
    r.bosse(q, 2.2, 3.5)
    for i in range(6):
        e = r.rect(30, 334 + i * 14, 98, 340 + i * 14, 3)
        r.bosse(e, -3.5, 2.5)
        r.peint(e + 1, 0x050506, 0, 0.8)
    r.rivets([(11, 11), (117, 11), (11, 306), (117, 306), (11, 437), (117, 437), (22, 320), (106, 320), (22, 424), (106, 424)], 2.6, 1.9, **o)


def montant_bois(coul, fonce, graine):
    r = Relief(48, 448, coul, 0, 0.22)
    planches(r, coul, fonce, 1, graine)
    r.bosse(r.rect(9, 5, 39, 443, 5), 2.6, 4)
    for x in (4, 44):
        r.bosse(r.rect(x - 2.4, -5, x + 2.4, 453, 2), 2.4, 2.4, True, coul=LAITON, metal=1, rug=0.2)
    return r.rendre()


# ====================================================================== Souffle du Loup
def nuit_ferme(w, h, rendus, maisons=True, lune=True):
    """Colline au clair de lune : lune énorme (ou pas), nuages, sapins, les trois maisons aux fenêtres allumées."""
    y, x = s2.grille(h, w)
    u, v = x / w, y / h
    t = np.clip(v / 0.75, 0, 1)[..., None]
    f = rgb(0x0B1440) * (1 - t) + rgb(0x4A5AB0) * t
    lx, ly, lr = 0.70 * w, 0.30 * h, 0.21 * h
    if not lune:
        ly = -2 * h
    d = np.hypot(x - lx, y - ly)
    f += rgb(0xFFE6B0) * (np.exp(-np.maximum(d - lr, 0) / (0.13 * h)) * 0.42)[..., None]
    n = bruit(h, w, 0.16 * h, 4, 4)
    lu = rgb(0xFFF0C8) * (0.82 + 0.22 * n)[..., None]
    k = np.clip((lr - d) / 1.5, 0, 1)[..., None]
    f = f * (1 - k) + lu * k
    q = np.random.RandomState(2)
    for _ in range(70):
        sx, sy = q.uniform(0, w), q.uniform(0, 0.55 * h)
        f += (np.exp(-(((x - sx) ** 2 + (y - sy) ** 2) / 1.1)) * q.uniform(0.3, 0.9))[..., None] * (1 - k)
    nn = bruit(h, w, 0.5 * w, 9, 5) * np.exp(-((v - 0.36) / 0.13) ** 2)
    f = f * (1 - np.clip(nn - 0.35, 0, 1)[..., None] * 0.9) + rgb(0x8A92C8) * (np.clip(nn - 0.35, 0, 1) * 0.55)[..., None]
    # sapins puis colline
    for base, coul, ech, gr in ((0.66, 0x141C40, 0.16, 3), (0.72, 0x0C1228, 0.22, 8)):
        q = np.random.RandomState(gr)
        m = np.zeros((h, w), np.float32)
        for i in range(26):
            cx, hh = q.uniform(-0.02, 1.02) * w, ech * h * q.uniform(0.6, 1.1)
            yb = base * h + 6
            e = np.clip((y - (yb - hh)) / hh, 0, 1)
            lw = hh * 0.30 * e * (0.72 + 0.28 * ((e * 4.0) % 1))
            m = np.maximum(m, np.where((y < yb) & (y > yb - hh), np.clip((lw - np.abs(x - cx)) + 0.5, 0, 1), 0))
        f = f * (1 - m[..., None]) + rgb(coul) * m[..., None]
    co = 0.70 + 0.045 * np.sin(u * 5.2 + 0.6)
    m = np.clip((v - co) * h + 0.5, 0, 1)[..., None]
    he = rgb(0x22401E) * (0.75 + 0.6 * bruit(h, w, 9, 6, 3))[..., None] * (1.25 - 0.9 * np.clip((v - co) / 0.3, 0, 1))[..., None] + rgb(0x7A88C0) * (np.exp(-(v - co).clip(0) / 0.02) * 0.30)[..., None]
    f = f * (1 - m) + he * m
    g = f * 0.42
    if maisons:
        for nom, cx, cy, ta in (("maison_paille", 0.20, 0.80, 0.33), ("maison_bois", 0.50, 0.86, 0.38), ("maison_brique", 0.80, 0.80, 0.36)):
            t = int(ta * h * 1.25)
            z = d2.lire("%s/ferme/%s.png" % (rendus, nom), t)
            z[..., :3] = z[..., :3] * np.array([0.72, 0.74, 0.92], np.float32)
            px, py = int(cx * w - t / 2), int(cy * h - t * 0.62)
            d2.melange(f, z, px, py)
            fe = ((z[..., 0] > 0.62) & (z[..., 1] > 0.45) & (z[..., 2] < 0.45)).astype(np.float32) * z[..., 3]
            a = np.concatenate([z[..., :3] * 0.40 + rgb(0xFFC24A) * fe[..., None] * 0.9, z[..., 3:]], -1)
            d2.melange(g, a, px, py)
    return f.clip(0, 1), g.clip(0, 1)


def facade_loup(rendus, w=440, h=348):
    f, g = nuit_ferme(w, h, rendus)
    # ombre du loup sur la lune
    z = d2.lire(rendus + "/ferme/loup.png", int(0.36 * h))
    z[..., :3] = rgb(0x05070F)
    z[..., 3] *= 0.94
    t = z.shape[0]
    d2.melange(f, z, int(0.70 * w - t / 2), int(0.30 * h - t * 0.42))
    d2.melange(g, z, int(0.70 * w - t / 2), int(0.30 * h - t * 0.42))
    for s in (-1, 1):
        yy, xx = s2.grille(h, w)
        e = np.exp(-(((xx - 0.70 * w - s * 0.036 * h) / 3.2) ** 2 + ((yy - 0.272 * h) / 1.9) ** 2))[..., None]
        f += e * rgb(0xFFD020)
        g += e * rgb(0xFFD020)
    return f.clip(0, 1), g.clip(0, 1)


def loup(A, reg, rendus):
    ro, fo = 0x9A2C20, 0x541410
    r = Relief(128, 448, ro, 0, 0.24)
    planches(r, ro, fo, 6, 41)

    def tete(r, o):
        cx, cy = 64, 142
        p = [(-26, -34), (-12, -14), (12, -14), (26, -34), (28, 2), (18, 16), (8, 24), (6, 34), (0, 38), (-6, 34), (-8, 24), (-18, 16), (-28, 2)]
        r.bosse(r.polygone([(cx + x, cy + y) for x, y in p]), 3.4, 3.4, **o)
        for s in (-1, 1):
            e = r.polygone([(cx + s * 5, cy + 6), (cx + s * 17, cy - 1), (cx + s * 15, cy + 7)])
            r.bosse(e, -2.6, 1.6)
            r.peint(e, 0x1A0A06, 0, 0.5)
        e = r.polygone([(cx - 5, cy + 27), (cx + 5, cy + 27), (cx, cy + 34)])
        r.peint(e, 0x1A0A06, 0, 0.5)
    medaillon(r, 64, 146, 46, 0x16204E, tete)
    cadre_flanc(r)
    A.pose(reg["flanc"], *r.rayures(18, 44, 0.05).rendre())
    A.pose(reg["montant"], *montant_bois(0x9A5A2C, 0x4E2812, 45))
    r = Relief(80, 224, ro, 0, 0.26)
    A.pose(reg["mat_a"], *planches(r, ro, fo, 4, 46).rendre())
    r = Relief(80, 224, 0x8A4E26, 0, 0.26)
    A.pose(reg["mat_b"], *planches(r, 0x9A5A2C, 0x4E2812, 4, 47).rendre())
    import feuille_bornes as fb
    A.pose(reg["facade"], *fb.cadre_facade(*facade_loup(rendus)))
    # enseigne : planche gravée pour le caisson de la roue
    r = Relief(256, 112, 0x8A4E26, 0, 0.22)
    planches(r, 0x9A5A2C, 0x4E2812, 3, 48, "h")
    r.bosse(np.abs(r.rect(5, 5, 251, 107, 6)) - 1.8, 2.2, 1.8, True, coul=LAITON, metal=1, rug=0.2)
    r.rivets([(14, 14), (242, 14), (14, 98), (242, 98)], 3.4, 2.4, coul=LAITON, metal=1, rug=0.2)
    A.pose(reg["enseigne"], *r.rendre())


# ====================================================================== La Niche
def tuiles(w, h, coul=0xB8281E, graine=3):
    """Toit de tuiles écailles rouges."""
    r = Relief(w, h, coul, 0, 0.34)
    L, H = 16.0, 14.0
    q = np.random.RandomState(graine)
    te = q.uniform(0.80, 1.12, (64, 64))
    z = np.zeros_like(r.z)
    c = np.zeros_like(r.c)
    for j in range(int(h / H) + 2, -1, -1):
        y0 = j * H
        dx = (j % 2) * L / 2
        i = np.floor((r.X + dx) / L)
        u = (r.X + dx) - (i + 0.5) * L
        dans = np.where(r.Y - y0 < H * 0.55, np.abs(u) - L / 2 + 0.6, np.hypot(u, (r.Y - y0 - H * 0.55)) - L / 2 + 0.6)
        m = (dans < 0) & (r.Y >= y0 - 2) & (r.Y < y0 + H * 0.55 + L / 2)
        hh = 3.0 + 1.6 * np.clip((r.Y - y0) / H, 0, 1.3) - 0.03 * u * u + np.clip(dans + 1.5, 0, 2) * -0.8
        z = np.where(m, hh, z)
        t = te[(j * 7) % 64, (i.astype(int) * 3 + j) % 64]
        c = np.where(m[..., None], rgb(coul) * t[..., None], c)
    r.z, r.c = z, c
    return r.grain(0.08, 20, graine)


def facade_niche(rendus, w=440, h=348):
    """La porte de la niche : arche blanche dans les planches bleues, le chien de garde dans l'ombre."""
    r = Relief(w, h, 0x3F78BC, 0, 0.26, ss=2)
    planches(r, 0x4A86CC, 0x1E447C, 11, 61)
    cx = w / 2
    bo = dict(coul=0xF2EAD8, metal=0, rug=0.25)

    def arche(e):
        d = np.maximum(np.abs(r.X - cx) - 104 - e, np.maximum(152 - r.Y, r.Y - h - 40))
        return np.minimum(d, np.hypot(r.X - cx, r.Y - 152) - 104 - e)
    r.bosse(arche(16), 6, 5, **bo)
    tr = arche(0)
    r.bosse(tr, -6, 3)
    p = r.rect(cx - 62, 10, cx + 62, 48, 8)
    r.bosse(p, 9, 4, **bo)
    r.bosse(np.abs(p + 5) - 1.2, 1.4, 1.2, True, coul=LAITON, metal=1, rug=0.2)
    r.peint(r.texte("REX", cx, 29, 21, espace=5), 0xB01A16, 0, 0.3)
    c, _ = r.rendre()
    c = c[..., :3]
    m = d2.reduire(r._k(tr), w, h)[..., None]
    y, x = s2.grille(h, w)
    fo = rgb(0x0A0E1C) + rgb(0x2A4C9A) * (np.exp(-(((x - cx) / 80) ** 2 + ((y - 170) / 90) ** 2)) * 0.55)[..., None]
    z = d2.lire(rendus + "/ferme/garde_a.png", 270)
    im = np.zeros((h, w, 4), np.float32)
    d2.melange(im, z, int(cx - 135), h - 262)
    a = im[..., 3:]
    dg = d2.vif(im[..., :3], 1.12, 1.08, 1.12)
    fo = fo * (1 - a) + dg * a
    bord = np.clip(1 - d2.reduire(np.clip(-tr, 0, 26), w, h) / 26, 0, 1)[..., None]
    fo *= 1 - 0.75 * bord
    c = c * (1 - m) + fo * m
    g = c * 0.24
    ye = ((im[..., 0] > 0.75) & (im[..., 1] > 0.48) & (im[..., 2] < 0.35)).astype(np.float32) * im[..., 3]
    ye[:h - 262 + 90] = 0
    ye[h - 262 + 140:] = 0
    g += flou(ye, 2)[..., None] * rgb(0xFFC030) * m
    # lanterne chaude au-dessus de la porte
    ch = np.exp(-(((x - cx) / 170) ** 2 + ((y - 40) / 120) ** 2))[..., None]
    c = c + ch * rgb(0xFFB45A) * 0.16
    g = g + ch * rgb(0xFFB45A) * 0.22 * c
    return c.clip(0, 1), g.clip(0, 1)


def pignon(w, h):
    """Pignon de la niche : planches bleues, bord blanc, grand os doré et deux pattes."""
    r = Relief(w, h, 0x4A86CC, 0, 0.24)
    planches(r, 0x4A86CC, 0x1E447C, 15, 71)
    t = r.polygone([(0, h), (w / 2, 0), (w, h)])
    r.bosse(np.abs(t + 7) - 6, 4, 4, True, coul=0xF2EAD8, rug=0.25)
    r.bosse(np.abs(t + 14.5) - 1.2, 1.6, 1.2, True, coul=LAITON, metal=1, rug=0.2)
    o = dict(coul=OR, metal=1, rug=0.16)
    d = os2d(r, w / 2, h - 27, 40, o, 4.5)
    for s in (-1, 1):
        patte2d(r, w / 2 + s * 58, h - 24, 22, o, 2.6)
    c, _ = r.rendre()
    f = d2.reduire(r._k(d), w, h)[..., None]
    return c, (f * rgb(0xFFC84A) * 0.35).clip(0, 1)


def niche(A, reg, rendus):
    bl, fo = 0x3F7AC4, 0x1C4680
    r = Relief(128, 448, bl, 0, 0.24)
    planches(r, bl, fo, 6, 51)
    medaillon(r, 64, 146, 46, 0x7A1612, lambda r, o: patte2d(r, 64, 146, 44, o))
    os2d(r, 64, 238, 40, dict(coul=0xF2EAD8, metal=0, rug=0.25), 3.0)
    cadre_flanc(r)
    A.pose(reg["flanc"], *r.rayures(18, 54, 0.05).rendre())
    A.pose(reg["montant"], *montant_bois(0xE8DEC8, 0xB8A888, 55))
    r = Relief(80, 224, bl, 0, 0.26)
    A.pose(reg["mat_a"], *planches(r, bl, fo, 4, 56).rendre())
    A.pose(reg["mat_b"], *tuiles(80, 224).rendre())
    import feuille_bornes as fb
    A.pose(reg["facade"], *fb.cadre_facade(*facade_niche(rendus)))
    A.pose(reg["enseigne"], *pignon(256, 112))
