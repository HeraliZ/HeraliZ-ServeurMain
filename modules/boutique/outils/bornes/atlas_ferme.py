"""Atlas de « Souffle du Loup » (souffle_loup, souffle_loup_cadres) et de « La Niche » (la_niche), couleur et lueur.
Rectangles partagés avec LoupDesign.java et NicheDesign.java.

    python atlas_ferme.py DOSSIER_RENDUS DOSSIER_TEXTURES [loup] [niche]
"""
import sys

import numpy as np

import atlas_rotten as ar
import dessin2d as d2
import feuille_bornes_suite as fs
import symboles2d as s2
from dessin2d import LAITON, OR, Relief, bruit, flou, rgb

CASE = 160
LOUP = [("l10", 0x2F86F0, .34, 1.06, 0, None), ("lj", 0x2FB83A, .32, 1.06, 0, None), ("lq", 0xE0469A, .34, 1.06, 0, None), ("lk", 0xF08A14, .32, 1.06, 0, None), ("la", 0xE0242A, .34, 1.06, 0, None),
        ("cochon_paille", 0xFFC84A, .50, 1.0, 1, None), ("cochon_bois", 0xE05A3A, .50, 1.0, 1, None), ("cochon_brique", 0x4A8AF0, .50, 1.0, 1, None),
        ("loup", 0x5A7AF0, .62, .96, 0, ("LOUP", 0xE8EEFF, 0x1C2450, 0x8AA8FF)), ("casque", 0xFFB43A, .58, .92, 0, ("CHAPEAU", 0xFFF0C8, 0x4E2E08, 0xFFC23A)),
        ("scie", 0x4AA8FF, .58, .84, 0, ("SCIE", 0xE0F2FF, 0x10345C, 0x6AC0FF)), ("scie_or", 0xFFB43A, .66, .84, 0, ("SCIE D'OR", 0xFFF0C8, 0x5A3206, 0xFFD25A)),
        ("maison_paille", 0xFFD04A, .54, .96, 0, None), ("maison_bois", 0xE08A3A, .54, .96, 0, None), ("maison_brique", 0xF05A3A, .54, .96, 0, None)]
NICHE = LOUP[:5] + [("os", 0xFFE0B0, .46, .90, 0, ("OS", 0xFFF6E0, 0x4A3418, 0xE8CC98)), ("collier", 0xE02A2A, .50, .90, 0, ("COLLIER", 0xFFD8D0, 0x4E0C0C, 0xFF5A4A)),
                    ("teckel", 0xE08A3A, .50, .98, 0, ("TECKEL", 0xFFE8CC, 0x4A280E, 0xE09A50)), ("beagle", 0xF0C080, .50, .98, 0, ("BEAGLE", 0xFFF2DC, 0x4A3418, 0xE8C088)),
                    ("boxer", 0xE0A060, .50, .98, 0, ("BOXER", 0xFFECD0, 0x46260E, 0xE0A868)), ("berger", 0x6A9AF0, .56, .98, 0, ("BERGER", 0xE4EEFF, 0x142448, 0x7AA8FF)),
                    ("niche2", 0x3A8AFF, .58, .88, 0, ("WILD", 0xE8F4FF, 0x10305C, 0x6AC0FF)), ("niche3", 0xFF4A2A, .58, .88, 0, ("WILD", 0xFFE4DC, 0x560E08, 0xFF6A4A)),
                    ("patte", 0xFFB43A, .66, .86, 0, ("BONUS", 0xFFF0C8, 0x5A3206, 0xFFD25A))]
R = dict(a=(0, 480, 272, 272), b=(272, 480, 272, 272), ecran=(544, 480, 256, 356), lancer=(800, 480, 144, 144), bonus=(800, 624, 144, 144), eclat=(944, 480, 80, 80), vitre=(800, 768, 128, 160),
         titre=(0, 864, 512, 160), barre=(544, 840, 256, 32), led=(960, 448, 32, 32), noir=(992, 448, 32, 32))


def cellule(s):
    return (s % 6) * CASE, (s // 6) * CASE, CASE, CASE


def flou_case(s):
    return (960, s * 64, 64, 64) if s < 7 else (944, 560 + (s - 7) * 64, 64, 64)


def symboles(A, liste, rendus, floues, sombre):
    for i, (n, c, fo, e, bas, pl) in enumerate(liste):
        lettre = i < 5
        t = d2.tuile("%s/ferme/%s.png" % (rendus, n), CASE, c, fo, e, -0.085 if pl else 0.0, bas=bool(bas), sombre=sombre, sat=1.25 if lettre else 1.12, contraste=1.10, gain=1.04 if lettre else 1.18)
        if pl:
            t = d2.etiquette(t.copy(), pl[0], 0.785, 0.965, pl[1], pl[2], pl[3])
        g = ar.lueur(t, 0.47, 0.80)
        A.pose(cellule(i), t, g)
        if i < floues:
            b = d2.file(t, 64, 64)
            A.pose(flou_case(i), b, b * 0.47)


def commun(A, filet, bleu, lancer):
    b = np.zeros((32, 256, 3), np.float32) + rgb(bleu) * np.linspace(1.35, 0.7, 32)[:, None, None]
    b[1:3] = rgb(filet)
    b[29:31] = rgb(filet)
    A.pose(R["barre"], b, b * 0.6)
    A.pose(R["led"], np.ones((32, 32, 3), np.float32), np.ones((32, 32, 3), np.float32))
    A.pose(R["noir"], np.zeros((32, 32, 3), np.float32) + 0.04, np.zeros((32, 32, 3), np.float32))
    e = ar.eclat(80)
    A.pose(R["eclat"], e, e)
    A.pose(R["vitre"], ar.vitre(128, 160), None)
    A.pose(R["lancer"], *ar.bouton("LANCER", *lancer))
    A.pose(R["bonus"], *ar.bouton("BONUS", 0xE09A10, 0xFFE07A))


def bustes(A, rendus, a, b, lum):
    for r, n in ((R["a"], a), (R["b"], b)):
        z = ar.detoure("%s/ferme/%s.png" % (rendus, n), 272, 272, 1.10)
        g = z[..., :3] * z[..., 3:] * 0.42
        v = (z[..., 0:1] > 0.80) & (z[..., 1:2] > 0.52) & (z[..., 2:3] < 0.42)
        A.pose(r, z, (g + flou((v * z[..., 3:]).astype(np.float32), 2.0) * rgb(lum) * 0.6).clip(0, 1))


def titre(rendus, nom, w, h, fond, glow, extra=None, lum=0.60):
    k = 2
    W, H = w * k, h * k
    f, g = fond(W, H)
    if extra:
        f, g = extra(f, g)
    t = d2.lire("%s/ferme/%s.png" % (rendus, nom), (W, H))
    al = t[..., 3]
    f *= (1 - 0.75 * flou(np.roll(al, (8, 3), (0, 1)), 7))[..., None]
    f += rgb(glow) * (flou(al, 18) * (1 - al) * 0.38)[..., None]
    c = d2.dilate(al, 4)
    f *= (1 - c * 0.92)[..., None]
    g *= (1 - c * 0.92)[..., None]
    col = d2.vif(t[..., :3], 1.15, 1.12, 1.10)
    f = f * (1 - al[..., None]) + col * al[..., None]
    g = g * (1 - al[..., None]) + col * al[..., None] * lum
    return d2.accentue(d2.reduire(f.clip(0, 1), w, h).clip(0, 1), 0.3), d2.reduire(g.clip(0, 1), w, h).clip(0, 1)


def vent(w, h):
    """Bourrasque : filets clairs qui s'enroulent (lumière seulement)."""
    k = 3
    W, H = w * k, h * k
    y, x = s2.grille(H, W)
    g = np.zeros((H, W), np.float32)
    q = np.random.RandomState(5)
    for i in range(9):
        y0, a, f0 = H * (0.12 + 0.095 * i), H * q.uniform(0.015, 0.05), q.uniform(3, 6)
        u0, u1 = q.uniform(0.02, 0.18), q.uniform(0.72, 0.97)
        u = x / W
        d = np.abs(y - y0 - a * np.sin(u * f0 + i))
        e = np.clip((u - u0) / 0.16, 0, 1) * np.clip((u1 - u) / 0.10, 0, 1)
        g += (np.exp(-(d / (1.2 * k)) ** 2) * 0.85 + np.exp(-(d / (4.0 * k)) ** 2) * 0.28) * e
    for cx, cy, r in ((0.80, 0.30, 0.13), (0.87, 0.66, 0.10)):
        d = np.abs(np.hypot(x - cx * W, y - cy * H) - r * H)
        an = np.arctan2(y - cy * H, x - cx * W)
        g += np.exp(-(d / (1.2 * k)) ** 2) * np.clip(np.cos(an * 0.5 + 0.8), 0, 1)
    g = d2.reduire(g.clip(0, 1), w, h).clip(0, 1)
    return np.repeat(g[..., None], 3, 2)


def piece(n):
    """Grande pièce d'or lisse : fond des gains révélés."""
    r = Relief(n, n, 0x14100A, 0, 0.3)
    f = d2.fond_tuile(n, 0xFFB43A, 0.45)
    o = dict(coul=OR, metal=1, rug=0.2)
    c = n / 2
    r.bosse(r.rond(c, c, n * 0.41), 5, 6, True, **o)
    r.bosse(r.rond(c, c, n * 0.33), -2.4, 2.5)
    r.rivets([(c + n * 0.37 * np.cos(a), c + n * 0.37 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 24, endpoint=False)], 1.8, 1.2, **o)
    r.alpha(r.rond(c, c, n * 0.41))
    k, _ = r.rendre()
    k[..., :3] *= 0.86
    f = f * (1 - k[..., 3:]) + k[..., :3] * k[..., 3:]
    return f


def loup(rendus, textures):
    A = d2.Atlas(1024)
    A.c[..., :3] = 0.03
    symboles(A, LOUP, rendus, 9, (0.056, 0.046, 0.044))
    # chapeau détouré, case vide, pièce des gains
    z = ar.detoure(rendus + "/ferme/casque.png", CASE, CASE)
    A.pose(cellule(15), z, z[..., :3] * z[..., 3:] * 0.45)
    t = d2.fond_tuile(CASE, 0x6A4A2A, 0.12, (0.045, 0.038, 0.034))
    A.pose(cellule(16), t, t * 0.4)
    t = piece(CASE)
    A.pose(cellule(17), t, t * 0.40)
    bustes(A, rendus, "loup_a", "loup_b", 0xFFC820)
    e, g = fs.nuit_ferme(256, 356, rendus, maisons=False, lune=False)
    e = e * 0.85
    A.pose(R["ecran"], e, e * 0.70)
    v = vent(256, 112)
    A.pose((0, 752, 256, 112), v, v)

    def fond(w, h):
        f, g = fs.nuit_ferme(w, h * 2, rendus, maisons=False)
        f = f[int(h * 0.20):int(h * 0.20) + h] * 0.62
        return f, f * 0.5

    def extra(f, g):
        h, w = f.shape[:2]
        y, x = s2.grille(h, w)
        for yy in (12, h - 12):
            d = np.abs(y - yy) / 2
            f += rgb(0xFFB43A) * (np.clip(1.4 - d, 0, 1) + 0.3 * np.exp(-d / 5))[..., None]
            g += rgb(0xFFB43A) * (np.clip(1.4 - d, 0, 1) * 0.6)[..., None]
        return f, g
    A.pose(R["titre"], *titre(rendus, "titre_loup", 512, 160, fond, 0xFFA83A, extra, 0.34))
    commun(A, 0xE8A03A, 0x2A1810, (0xE01818, 0xFF8A5A))
    A.ecrire(textures + "/souffle_loup.png", textures + "/souffle_loup_glow.png", (512, 512))

    # ---- feuille des bonus
    C = d2.Atlas(1024)
    C.c[..., 3] = 0
    for i, n in enumerate(("cadre_paille", "cadre_bois", "cadre_brique")):
        z = ar.detoure("%s/ferme/%s.png" % (rendus, n), 256, 256)
        C.pose((256 * i, 0, 256, 256), z, z[..., :3] * z[..., 3:] * 0.30)
    for r, n in (((768, 0, 256, 256), "scie"), ((0, 256, 256, 256), "scie_or")):
        z = ar.detoure("%s/ferme/%s.png" % (rendus, n), 256, 256)
        C.pose(r, z, z[..., :3] * z[..., 3:] * 0.40)
    z = ar.detoure(rendus + "/ferme/casque.png", 420, 420)
    m = np.zeros((512, 512, 4), np.float32)
    d2.melange(m, z, 46, -10)
    k = 3
    im = d2.Image.new("RGBA", (512 * k, 150 * k), (0, 0, 0, 0))
    dr = d2.ImageDraw.Draw(im)
    fo = d2.ImageFont.truetype(d2.OSWALD, 118 * k)
    dr.text((256 * k, 72 * k), "MÉGA", font=fo, anchor="mm", fill=(255, 255, 255, 255), stroke_width=9 * k, stroke_fill=(30, 10, 0, 255))
    a = np.asarray(im, np.float32) / 255
    bl = (a[..., :3].min(-1) > 0.5)[..., None]
    gr = np.linspace(0, 1, 150 * k)[:, None, None]
    ora = rgb(0xFFE07A) * (1 - gr) + rgb(0xF0601A) * gr
    a = np.concatenate([np.where(bl, ora, a[..., :3]), a[..., 3:]], -1)
    d2.melange(m, d2.reduire(a, 512, 150).clip(0, 1), 0, 352)
    m = d2.bouche_bords(m)
    C.pose((256, 256, 512, 512), m, m[..., :3] * m[..., 3:] * 0.45)
    r = Relief(512, 128, 0x9A1614, 0, 0.18)
    p = r.rect(6, 8, 506, 120, 26)
    r.alpha(p)
    r.bosse(np.abs(p + 5) - 5, 5, 5, True, coul=OR, metal=1, rug=0.18)
    r.bosse(np.abs(p + 16) - 1.4, 1.6, 1.4, True, coul=OR, metal=1, rug=0.18)
    t = r.texte("SUPER", 256, 65, 62, espace=5)
    r.bosse(t - 3, 1.5, 1.5, coul=0x3A0604)
    r.bosse(t, 5, 4, True, coul=OR, metal=1, rug=0.15)
    for x in (56, 456):
        e = np.minimum(np.abs(r.X - x) * 3.6 + np.abs(r.Y - 64), np.abs(r.X - x) + np.abs(r.Y - 64) * 3.6) * 0.45 - 9
        r.bosse(e, 4, 3, True, coul=OR, metal=1, rug=0.15)
    c, _ = r.rendre()
    tx = d2.reduire(r._k(t), 512, 128)[..., None]
    C.pose((0, 768, 512, 128), c, c[..., :3] * c[..., 3:] * (0.25 + 0.35 * tx))
    # échafaudage des rangées du haut
    r = Relief(512, 256, 0x17151A, 0, 0.5)
    r.c *= (0.8 + 0.4 * bruit(256 * r.ss, 512 * r.ss, 90, 4, 4))[..., None]
    o = dict(coul=0xB8BEC6, metal=1, rug=0.25)
    for i in range(6):
        r.bosse(r.rect(i * 101 - 1, 0, i * 101 + 8, 256), 5, 4.5, True, **o)
    for i in range(5):
        r.bosse(r.trait(i * 101 + 6, 22, i * 101 + 98, 124, 2.6), 3, 2.6, True, **o)
        r.bosse(r.trait(i * 101 + 98, 134, i * 101 + 6, 244, 2.6), 3, 2.6, True, **o)
    for y0 in (124, 244):
        r.bosse(r.rect(-9, y0, 521, y0 + 9, 1), 6, 4, True, coul=0xA8703A, rug=0.5)
    b = r.rect(-9, 0, 521, 18)
    s = ((r.X + r.Y) % 40) - 20
    r.bosse(b, 3, 2)
    r.peint(np.maximum(b, -s), 0xF2B414, 0, 0.35)
    r.peint(np.maximum(b, s), 0x17181A, 0, 0.35)
    c, _ = r.rendre()
    C.pose((512, 768, 512, 256), c, c[..., :3] * 0.32)
    C.ecrire(textures + "/souffle_loup_cadres.png", textures + "/souffle_loup_cadres_glow.png", (512, 512))


def cadre_or(n):
    """Cadre doré riveté d'un wild collant."""
    r = Relief(n, n, OR, 1, 0.18)
    c = n / 2
    e, i = r.rect(3, 3, n - 3, n - 3, 14), r.rect(17, 17, n - 17, n - 17, 8)
    d = np.maximum(e, -i)
    r.a = np.minimum(r.a, r._k(d))
    r.bosse(d, 6, 6, True)
    r.rivets([(10, 10), (n - 10, 10), (10, n - 10), (n - 10, n - 10), (c, 10), (c, n - 10), (10, c), (n - 10, c)], 4, 2.8, coul=0xFFF0C0, metal=1, rug=0.12)
    k, _ = r.rendre()
    return k


def grillage(w, h):
    """Grillage losangé et ses deux montants."""
    r = Relief(w, h, 0xB4BCC6, 1, 0.3)
    r.a[:] = 0
    p = 16.0
    for s in (1, -1):
        u = (r.X + s * r.Y) % p
        d = np.minimum(u, p - u) * 0.7071 - 0.95
        r.a = np.maximum(r.a, r._k(d))
        r.bosse(d, 1.4, 0.95, True)
    for a, b in ((r.rect(-2, 2, w + 2, 10, 3), 6), (r.rect(-2, h - 10, w + 2, h - 2, 3), 6)):
        r.a = np.maximum(r.a, r._k(a))
        r.bosse(a, 6, 4, True)
    k, _ = r.rendre()
    return d2.bouche_bords(k)


def patte_boue(n):
    """Patte boueuse plaquée sur la vitre."""
    r = Relief(n, n, 0x5A3818, 0, 0.25)
    c = n / 2
    d = fs.patte2d(r, c, c + 4, n * 0.92, dict(coul=0x5A3818), 7)
    d = d + 5 * (bruit(n * r.ss, n * r.ss, 14 * r.ss, 3, 3) - 0.5)
    for a, q, t in ((0.4, 0.92, 4), (1.9, 0.88, 3), (3.6, 0.95, 5), (5.1, 0.90, 3)):
        d = np.minimum(d, r.rond(c + q * c * np.cos(a), c + q * c * np.sin(a), t))
    r.a = r._k(d)
    r.grain(0.18, 14, 4, 0.8)
    k, _ = r.rendre(brillant=0.3)
    return d2.bouche_bords(k)


def nuit_niche(w, h, lune=True):
    """Jardin la nuit : ciel bleu profond, lune (ou pas), palissade, herbe."""
    y, x = s2.grille(h, w)
    u, v = x / w, y / h
    f = rgb(0x081434) * (1 - v)[..., None] + rgb(0x2A62B8) * v[..., None]
    q = np.random.RandomState(6)
    for _ in range(60):
        f += (np.exp(-((x - q.uniform(0, w)) ** 2 + (y - q.uniform(0, 0.6 * h)) ** 2) / 0.9) * q.uniform(0.3, 0.9))[..., None]
    d = np.hypot(x - 0.76 * w, y - (0.30 if lune else -3) * h)
    lr = 0.085 * h
    f += rgb(0xFFF0C8) * (np.exp(-np.maximum(d - lr, 0) / (0.10 * h)) * 0.35)[..., None]
    k = np.clip((lr - d) / 1.2, 0, 1)[..., None]
    f = f * (1 - k) + rgb(0xFFF2D0) * (0.86 + 0.16 * bruit(h, w, 14, 3, 3))[..., None] * k
    lp = w / 11
    px = (x % lp) / lp
    top = 0.60 * h + np.abs(px - 0.5) * lp * 0.9
    m = np.clip((y - top) + 0.5, 0, 1) * (np.minimum(px, 1 - px) * lp > 0.7)
    bo = rgb(0x3E6EA8) * (0.55 + 0.35 * bruit(h, w, 20, 7, 3))[..., None] * (1 - 0.45 * np.abs(px - 0.45))[..., None]
    f = f * (1 - m[..., None]) + bo * m[..., None]
    co = 0.86 + 0.012 * np.sin(x * 0.7) + 0.008 * np.sin(x * 1.9)
    m = np.clip((v - co) * h, 0, 1)[..., None]
    f = f * (1 - m) + rgb(0x1E4A22) * (0.6 + 0.6 * bruit(h, w, 7, 9, 3))[..., None] * m
    return f.clip(0, 1)


def niche(rendus, textures):
    A = d2.Atlas(1024)
    A.c[..., :3] = 0.03
    symboles(A, NICHE, rendus, 11, (0.036, 0.048, 0.074))
    z = ar.detoure(rendus + "/ferme/cadenas.png", CASE, CASE)
    A.pose(cellule(14), z, z[..., :3] * z[..., 3:] * 0.40)
    z = patte_boue(CASE)
    A.pose(cellule(15), z, z[..., :3] * z[..., 3:] * 0.15)
    z = cadre_or(CASE)
    A.pose(cellule(16), z, z[..., :3] * z[..., 3:] * 0.45)
    t = d2.fond_tuile(CASE, 0x3A6AB0, 0.16, (0.036, 0.048, 0.074))
    r = Relief(CASE, CASE, 0x000000)
    d = fs.patte2d(r, 80, 80, 90, dict(coul=0), 1)
    t = t + (d2.reduire(r._k(d), CASE, CASE)[..., None] * rgb(0x5A8AD0)) * 0.10
    A.pose(cellule(17), t, t * 0.4)
    bustes(A, rendus, "garde_a", "garde_b", 0xFFB820)
    e = nuit_niche(256, 356, False) * 0.85
    A.pose(R["ecran"], e, e * 0.70)
    z = grillage(256, 112)
    A.pose((0, 752, 256, 112), z, z[..., :3] * z[..., 3:] * 0.25)
    r = Relief(112, 112, 0x3F7AC4, 0, 0.26)
    c, _ = fs.planches(r, 0x4A86CC, 0x1E447C, 6, 81).rendre()
    A.pose((256, 752, 112, 112), c, c[..., :3] * 0.35)
    c, _ = fs.tuiles(176, 112).rendre()
    A.pose((368, 752, 176, 112), c, c[..., :3] * 0.35)

    def fond(w, h):
        f = nuit_niche(w, h * 2)[int(h * 0.55):int(h * 0.55) + h] * 0.62
        return f, f * 0.5

    def extra(f, g):
        h, w = f.shape[:2]
        y, x = s2.grille(h, w)
        for yy in (12, h - 12):
            d = np.abs(y - yy) / 2
            f += rgb(0x6AC8FF) * (np.clip(1.4 - d, 0, 1) + 0.3 * np.exp(-d / 5))[..., None]
            g += rgb(0x6AC8FF) * (np.clip(1.4 - d, 0, 1) * 0.6)[..., None]
        z = d2.lire(rendus + "/ferme/patte.png", 190)
        for px, m in ((44, 1), (w - 44 - 190, -1)):
            q = z[:, ::m]
            d2.melange(f, np.concatenate([np.zeros_like(q[..., :3]), flou(q[..., 3], 8)[..., None] * 0.7], -1), px + 4, (h - 190) // 2 + 8)
            d2.melange(f, q, px, (h - 190) // 2)
            d2.melange(g, np.concatenate([q[..., :3] * 0.55, q[..., 3:]], -1), px, (h - 190) // 2)
        return f, g
    A.pose(R["titre"], *titre(rendus, "titre_niche", 512, 160, fond, 0x6AC8FF, extra))
    commun(A, 0x5AB4F0, 0x0C1C38, (0xE01818, 0xFF8A5A))
    A.ecrire(textures + "/la_niche.png", textures + "/la_niche_glow.png", (512, 512))


def main():
    q = sys.argv[3:] or ["loup", "niche"]
    if "loup" in q:
        loup(sys.argv[1], sys.argv[2])
    if "niche" in q:
        niche(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()
