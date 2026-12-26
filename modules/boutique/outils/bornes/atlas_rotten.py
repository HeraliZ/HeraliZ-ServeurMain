"""Atlas de Rotten (textures/machine/rotten.png et rotten_glow.png) : symboles, fond de l'écran, titre, zombie, boutons.
Rectangles partagés avec RottenDesign.java. Couleur 1024 x 1024, lueur 512 x 512.

    python atlas_rotten.py DOSSIER_RENDUS DOSSIER_TEXTURES
"""
import sys

import numpy as np

import dessin2d as d2
import symboles2d as s2
from dessin2d import Relief, bruit, flou, rgb

CASE = 160
RENDUS = sys.argv[1] if len(sys.argv) > 1 else ""
# nom du rendu, couleur derrière le symbole, force, échelle, buste posé en bas, plaque
SYM = [("dix", 0xFF7A14, .30, 1.10, 0, None), ("j", 0xFFC814, .26, 1.12, 0, None), ("q", 0x1E7CFF, .36, 1.12, 0, None), ("k", 0x9A3CFF, .38, 1.12, 0, None), ("a", 0xF0202A, .36, 1.12, 0, None),
       ("soldat", 0x7FC02A, .50, 1.10, 1, None), ("policier", 0x2F6FFF, .56, 1.08, 1, None), ("combinaison", 0xFFB414, .50, 1.10, 1, None), ("boucher", 0xE01A14, .50, 1.08, 1, None),
       ("clown", 0xC02AE0, .55, 1.06, 1, None), ("wild", 0x5CFF1E, .62, 1.06, 0, None), ("savant", 0x4CFF3A, .60, .86, 0, ("SAVANT FOU", 0xB8FF9A, 0x0C3A12, 0x4CE03A)),
       ("invasion", 0xFF2014, .62, .86, 0, ("INVASION", 0xFFD2C4, 0x4A0A08, 0xFF3A2A)), ("mutation", 0xA040FF, .62, .86, 0, ("MUTATION", 0xEAD6FF, 0x2C0E50, 0xB06AFF))]


def cellule(s):
    return (s % 6) * CASE, (s // 6) * CASE, CASE, CASE


def flou_case(s):
    return (960, s * 64, 64, 64) if s < 7 else (704 + (s - 7) * 64, 800, 64, 64)


R = dict(titre=(320, 320, 512, 160), main=(832, 320, 128, 128), barre=(832, 448, 128, 32), led=(960, 448, 32, 32), noir=(992, 448, 32, 32), ecran=(0, 480, 384, 536),
         zombie_a=(384, 480, 320, 320), zombie_b=(704, 480, 320, 320), lancer=(384, 800, 160, 160), bonus=(544, 800, 160, 160), eclat=(704, 864, 96, 96), vitre=(800, 864, 128, 160))


def lueur(t, k=0.47, seuil=0.72):
    """Calque lumineux d'une image : elle-même atténuée, plus l'éclat de ses parties vives."""
    m = t.max(-1, keepdims=True)
    return (t * k + flou(np.clip((t - seuil) / (1 - seuil), 0, 1) * m, t.shape[0] / 90) * 0.55).clip(0, 1)


def ecran(w, h):
    """Fond : couloir de bunker en perspective, brume verte, deux néons, silhouettes au loin."""
    y, x = s2.grille(h, w)
    u, v = (x / w - 0.5) * w / h, y / h
    cx, cy = 0.0, 0.44
    dx, dy = u - cx, v - cy
    d = np.maximum(np.abs(dx) / 0.36, np.abs(dy) / np.where(dy > 0, 0.56, 0.44))      # 0 au fond, 1 au bord
    p = 0.16 / np.maximum(d, 0.12)                                                  # profondeur
    n = bruit(h, w, 90, 5, 5)
    f = rgb(0x0E130F) * (0.8 + 0.5 * n)[..., None] * (0.35 + 1.1 * np.clip(d, 0, 1.2))[..., None]
    # panneaux de béton : joints selon la profondeur
    j = np.abs(((np.log(np.maximum(d, 0.02)) * 3.4) % 1) - 0.5)
    f *= (1 - 0.55 * np.exp(-j / 0.03))[..., None]
    mur = np.abs(dx) / 0.36 > np.abs(dy) / np.where(dy > 0, 0.56, 0.44)
    f *= np.where(mur, 1.0, np.where(dy > 0, 0.80, 0.62))[..., None]
    # bande de danger au bas des murs
    b = mur & (np.abs(dy / np.maximum(d, 1e-3) - 0.40) < 0.035)
    s = ((np.log(np.maximum(d, 0.02)) * 26) % 2) < 1
    f = np.where(b[..., None], np.where(s[..., None], rgb(0x8A6A0C), rgb(0x0C0C0C)) * (0.35 + 0.8 * d)[..., None], f)
    # lumière du fond et néons du plafond
    q = np.hypot(dx * 1.2, dy)
    li = np.exp(-(q / 0.10) ** 2) * 1.05 + np.exp(-q / 0.20) * 0.50
    f += rgb(0x7CFF3A) * li[..., None]
    pl = (~mur) & (dy < 0) & (np.abs(dx / np.maximum(d, 1e-3)) < 0.045) & ((np.log(np.maximum(d, 0.02)) * 3.4) % 1 < 0.6)
    pl = pl & (v > 0.16)
    nn = d2.flou(pl.astype(np.float32), 1.0)
    f += rgb(0xC8FFA0) * (nn * 0.9 + d2.flou(pl.astype(np.float32), 14) * 0.9)[..., None]
    # trois morts-vivants sortent de la brume (silhouettes des vrais modeles, yeux allumes)
    for (sx, sy, t, n_) in ((0.215, 0.47, 0.27, "zombie_a"), (0.545, 0.43, 0.22, "soldat"), (0.36, 0.455, 0.16, "clown")):
        q = int(t * w)
        z = d2.lire("%s/rotten/%s.png" % (RENDUS, n_), q)
        yy, xx = int(sy * h), int(sx * w)
        al = z[..., 3] * np.clip((q - np.arange(q))[:, None] / (0.45 * q), 0, 1)
        c = np.zeros((q, q, 4), np.float32)
        c[..., :3] = rgb(0x0A1A08)
        c[..., 3] = al * 0.92
        d2.melange(f, c, xx, yy)
        o = ((z[..., 1] > 0.80) & (z[..., 0] > 0.62) & (z[..., 2] < 0.70) & (np.arange(q)[:, None] < q * 0.55)).astype(np.float32) * z[..., 3]
        f[yy:yy + q, xx:xx + q] += rgb(0xC8FF5A) * np.clip(flou(o, 1.2) * 1.6, 0, 1)[..., None]
    # brume au sol
    br = np.clip((v - 0.62) / 0.38, 0, 1) * bruit(h, w, 130, 9, 5)
    f += rgb(0x5CD02A) * (br * 0.30)[..., None]
    f *= (1 - 0.45 * np.clip((np.abs(u) / 0.36 - 0.72) / 0.28, 0, 1) ** 1.5)[..., None]
    return f.clip(0, 1)


def titre(rendus, w, h):
    """Enseigne lumineuse : lettres en volume sur tôle sombre, trèfles en néon, filets verts."""
    k = 2
    W, H = w * k, h * k
    y, x = s2.grille(H, W)
    u, v = x / W - 0.5, y / H - 0.5
    f = rgb(0x0A120A) * (1.1 - 0.7 * np.abs(v) * 2)[..., None] + rgb(0x3FB01A) * (np.exp(-((u / 0.40) ** 2 + (v / 0.42) ** 2)) * 0.62)[..., None]
    f *= (0.92 + 0.08 * np.sin(y * 1.55))[..., None]
    for yy in (7 * k, H - 7 * k):
        d = np.abs(y - yy) / k
        f += rgb(0x8CFF3A) * (np.clip(1.3 - d, 0, 1) + 0.35 * np.exp(-d / 5))[..., None]
    g = f * 0.6
    for cx in (48 * k, W - 48 * k):
        c, l = s2.neon_biohazard(74 * k)
        d2.melange(f, c, cx - 37 * k, H // 2 - 37 * k)
        a = np.concatenate([l, c[..., 3:]], -1)
        d2.melange(g, a, cx - 37 * k, H // 2 - 37 * k)
    t = d2.lire(rendus + "/rotten/titre.png", (W, H))
    al = t[..., 3]
    om = flou(np.roll(al, (8, 3), (0, 1)), 7)
    f *= (1 - 0.8 * om)[..., None]
    f += rgb(0x8CFF3A) * (flou(al, 16) * (1 - al) * 0.45)[..., None]
    c = d2.dilate(al, 4)
    f *= (1 - c * 0.95)[..., None]
    g *= (1 - c * 0.95)[..., None]
    col = d2.vif(t[..., :3], 1.25, 1.12, 1.06)
    f = f * (1 - al[..., None]) + col * al[..., None]
    g = g * (1 - al[..., None]) + col * al[..., None] * 0.62
    return d2.accentue(d2.reduire(f.clip(0, 1), w, h).clip(0, 1), 0.3), d2.reduire(g.clip(0, 1), w, h).clip(0, 1)


def bouton(texte, coul, coul2):
    """Gros bouton rond : dôme translucide éclairé, texte blanc net."""
    r = Relief(160, 160, coul, 0, 0.08, ss=3)
    c = 80
    q = np.hypot(r.X - c, r.Y - c) / 80
    r.c = rgb(coul) * (1.0 - 0.55 * np.clip(q, 0, 1.2) ** 2)[..., None] + rgb(coul2) * (np.exp(-((r.X - c) ** 2 + (r.Y - c - 14) ** 2) / (2 * 34 ** 2)) * 0.75)[..., None]
    r.bosse(r.rond(c, c, 79), 16, 40, True)
    t = r.texte(texte, c, c + 1, 29 if len(texte) > 5 else 34)
    o = r._k(t - 3.0)[..., None]
    r.c = r.c * (1 - o * 0.75)
    r.peint(t, 0xFFFFFF)
    im, _ = r.rendre(0.62, 0.45, 0.2, 0.22)
    im = im[..., :3]
    y, x = s2.grille(160, 160)
    # reflet en croissant
    e = np.clip(1 - np.abs(np.hypot((x - 80) / 58, (y - 88) / 62) - 1) / 0.10, 0, 1) * np.clip((62 - y) / 34, 0, 1)
    im = im + (e * 0.55)[..., None]
    tx = d2.reduire(r._k(t), 160, 160)[..., None]
    qq = np.hypot(x - 80, y - 80) / 80
    g = rgb(coul) * (0.95 - 0.45 * np.clip(qq, 0, 1))[..., None] + rgb(coul2) * (np.exp(-(qq / 0.45) ** 2) * 0.5)[..., None]
    g = g * (1 - tx) + tx * np.array([1, 0.97, 0.90], np.float32)
    return im.clip(0, 1), g.clip(0, 1)


def vitre(w, h):
    """Vitre propre : un grand reflet doux en biais et un liseré clair en haut."""
    y, x = s2.grille(h, w)
    u, v = x / w, y / h
    s = u + v * 0.62
    a = np.clip(1 - np.abs(s - 0.42) / 0.16, 0, 1) ** 1.4 * 0.30 + np.clip(1 - np.abs(s - 0.70) / 0.05, 0, 1) ** 1.4 * 0.20 + np.exp(-v / 0.03) * 0.35
    a *= np.clip(1.15 - v, 0, 1)
    c = np.ones((h, w, 4), np.float32) * np.array([0.90, 0.96, 1.0, 0], np.float32)
    c[..., 3] = a
    return c


def eclat(n):
    y, x = s2.grille(n, n)
    d = np.hypot(x - (n - 1) / 2, y - (n - 1) / 2) / (n / 2)
    g = np.clip(1 - d, 0, 1) ** 1.7
    return np.repeat(g[..., None], 3, 2)


def detoure(chemin, w, h, sat=1.15):
    """Image détourée (zombie, main) avec contour sombre."""
    k = 2
    t = d2.lire(chemin, (w * k, h * k))
    al = t[..., 3]
    c = np.clip(d2.dilate(al, 3.0), 0, 1)
    o = np.zeros((h * k, w * k, 4), np.float32)
    o[..., :3] = d2.vif(t[..., :3], sat, 1.08, 1.06) * al[..., None] + 0.02 * (1 - al[..., None])
    o[..., 3] = np.maximum(al, c)
    o = d2.reduire(o, w, h).clip(0, 1)
    return d2.bouche_bords(o)


def main():
    rendus, textures = sys.argv[1], sys.argv[2]
    A = d2.Atlas(1024)
    A.c[..., :3] = 0.03
    for i, (n, c, fo, e, bas, pl) in enumerate(SYM):
        t = d2.tuile("%s/rotten/%s.png" % (rendus, n), CASE, c, fo, e, -0.075 if pl else 0.0, bas=bool(bas), sat=1.30 if i < 5 else 1.15, contraste=1.10, gain=1.06 if i < 5 or i > 9 else 1.38)
        if pl:
            t = d2.etiquette(t.copy(), pl[0], 0.775, 0.965, pl[1], pl[2], pl[3])
        g = lueur(t)
        A.pose(cellule(i), t, g)
        if i <= 10:
            b = d2.file(t, 64, 64)
            A.pose(flou_case(i), b, b * 0.47)
    t, g = titre(rendus, 512, 160)
    A.pose(R["titre"], t, g)
    m = detoure(rendus + "/rotten/main.png", 128, 128)
    A.pose(R["main"], m, m[..., :3] * m[..., 3:] * 0.42)
    # bandeaux : verre sombre, filets verts
    r = Relief(128, 32, 0x0C120D, 0, 0.2)
    b = np.zeros((32, 128, 3), np.float32) + rgb(0x0B110C) * np.linspace(1.5, 0.7, 32)[:, None, None]
    b[1:3] = rgb(0x7FD830)
    b[29:31] = rgb(0x7FD830)
    A.pose(R["barre"], b, b * 0.6)
    A.pose(R["led"], np.ones((32, 32, 3), np.float32), np.ones((32, 32, 3), np.float32))
    A.pose(R["noir"], np.zeros((32, 32, 3), np.float32) + 0.04, np.zeros((32, 32, 3), np.float32))
    e = ecran(384, 536)
    A.pose(R["ecran"], e, e * 0.85)
    for n in ("zombie_a", "zombie_b"):
        z = detoure("%s/rotten/%s.png" % (rendus, n), 320, 320)
        g = z[..., :3] * z[..., 3:] * 0.40
        v = (z[..., 1:2] > 0.80) & (z[..., 0:1] > 0.50) & (z[..., 2:3] < 0.75)
        g = g + flou((v * z[..., 3:]).astype(np.float32), 2.5) * rgb(0xB6FF2A) * 0.8
        A.pose(R[n], z, g.clip(0, 1))
    A.pose(R["lancer"], *bouton("LANCER", 0xE01818, 0xFF8A5A))
    A.pose(R["bonus"], *bouton("BONUS", 0xE09A10, 0xFFE07A))
    e = eclat(96)
    A.pose(R["eclat"], e, e)
    A.pose(R["vitre"], vitre(128, 160), None)
    A.ecrire(textures + "/rotten.png", textures + "/rotten_glow.png", (512, 512))


if __name__ == "__main__":
    main()
