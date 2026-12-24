"""Atlas des Portes de l'Olympe (textures/machine/portes_olympe.png et _glow.png). Rectangles partagés avec OlympeDesign.java.

    python atlas_olympe.py DOSSIER_RENDUS DOSSIER_TEXTURES
"""
import sys

import numpy as np

import atlas_rotten as ar
import dessin2d as d2
import symboles2d as s2
from dessin2d import OR, Relief, bruit, flou, rgb

CASE = 160
NUIT = (0.030, 0.044, 0.105)
SYM = [("bleu", 0x2F7BFF, .46, .86), ("vert", 0x12D45A, .42, .86), ("jaune", 0xFFB400, .40, .90), ("violet", 0xA03CFF, .46, .90), ("coeur", 0xFF2038, .44, .88), ("calice", 0xFFB43A, .46, .90),
       ("bague", 0x3A8AFF, .50, .92), ("sablier", 0xFFC24A, .44, .90), ("couronne", 0xFFA61E, .56, .94), ("zeus", 0x5AB0FF, .72, .92),
       ("orbe_vert", 0x12D45A, .50, .94), ("orbe_bleu", 0x2F7BFF, .52, .94), ("orbe_violet", 0xA03CFF, .52, .94), ("orbe_rouge", 0xFF2A30, .50, .94)]
R = dict(titre=(320, 320, 512, 160), barre=(832, 320, 128, 32), grille=(832, 352, 128, 128), foudre=(960, 0, 64, 256), eclat=(960, 256, 64, 64), led=(960, 320, 32, 32), noir=(992, 320, 32, 32),
         filet=(960, 352, 64, 16), zeus_a=(0, 480, 240, 480), zeus_b=(240, 480, 240, 480), ecran=(480, 480, 352, 492), nuage=(832, 480, 192, 96), lancer=(832, 576, 144, 144), bonus=(832, 720, 144, 144),
         vitre=(832, 864, 128, 160))


def cellule(s):
    return (s % 6) * CASE, (s // 6) * CASE, CASE, CASE


def foudre(w, h):
    """Éclair étiré entre la main de Zeus et la case : cœur blanc, gaine bleue, deux branches."""
    y, x = s2.grille(h, w)
    r = np.random.RandomState(3)
    g = np.zeros((h, w, 3), np.float32)
    pts = [(w * 0.5, 0)]
    n = 9
    for i in range(1, n):
        pts.append((w * 0.5 + r.uniform(-0.24, 0.24) * w, h * i / n))
    pts.append((w * 0.5, h))
    seg = list(zip(pts, pts[1:]))
    for i in (2, 5):
        a = pts[i]
        b = (a[0] + (0.30 if i == 2 else -0.30) * w, a[1] + h * 0.12)
        seg.append((a, b))
    d = np.full((h, w), 1e9, np.float32)
    for (x0, y0), (x1, y1) in seg:
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        d = np.minimum(d, np.hypot(x - x0 - dx * t, y - y0 - dy * t))
    g += (np.clip(1.9 - d, 0, 1))[..., None] * np.array([1, 1, 1], np.float32) + (np.exp(-d / 5.0) * 0.75)[..., None] * rgb(0x5AB4FF)
    e = np.minimum(x, w - 1 - x) / (w * 0.12)
    return (g * np.clip(e, 0, 1)[..., None]).clip(0, 1)


def nuage(w, h):
    """Banc de nuages détouré : boules éclairées d'en haut, bords doux."""
    k = 3
    W, H = w * k, h * k
    y, x = s2.grille(H, W)
    r = np.random.RandomState(11)
    z = np.full((H, W), -1e9, np.float32)
    n = np.zeros((H, W, 3), np.float32)
    b = []
    for i in range(34):
        u = r.uniform(0.08, 0.92)
        e = 1 - abs(u - 0.5) * 1.5
        b.append((u * W, H * (0.60 + 0.14 * r.randn() * e - 0.10 * e), H * (0.13 + 0.17 * r.rand() * max(0.15, e))))
    al = np.zeros((H, W), np.float32)
    for cx, cy, q in b:
        d = np.hypot(x - cx, (y - cy) * 1.12)
        s = np.sqrt(np.clip(1 - (d / q) ** 2, 0, 1)) * q
        m = (d < q) & (s + 0.35 * (H * 0.5 - cy) > z)
        z = np.where(m, s + 0.35 * (H * 0.5 - cy), z)
        n[m] = np.stack([(x - cx) / q, (y - cy) * 1.12 / q, s / q], -1)[m]
        al = np.maximum(al, np.clip((q - d) / (q * 0.16), 0, 1))
    n = flou(n, 5)
    l = np.clip(n @ np.array([-0.35, -0.75, 0.55], np.float32), 0, 1)
    c = rgb(0x8E9CD8) + (rgb(0xFFFFFF) - rgb(0x8E9CD8)) * np.clip(l * 1.15, 0, 1)[..., None]
    c += rgb(0xFFC070) * (np.clip(n[..., 1], 0, 1) * 0.22)[..., None]
    c *= (0.93 + 0.12 * bruit(H, W, 60, 4, 4))[..., None]
    o = np.concatenate([c.clip(0, 1), flou(al, 3)[..., None]], -1)
    o[..., :3] *= o[..., 3:]
    o = d2.reduire(o, w, h).clip(0, 1)
    o[..., :3] = np.where(o[..., 3:] > 1e-3, o[..., :3] / np.maximum(o[..., 3:], 1e-3), 0.9).clip(0, 1)
    return d2.bouche_bords(o)


def titre(rendus, w, h):
    """Lettres d'or devant le ciel, rayons, frises de clefs grecques en haut et en bas, deux foudres."""
    k = 2
    W, H = w * k, h * k
    y, x = s2.grille(H, W)
    f = s2.ciel_olympe(W, H, 31) * 0.55
    q = np.hypot((x - W / 2) / W * 1.2, (y - H / 2) / H)
    f = f * 0.45 + rgb(0x1B3FA8) * 0.32 + rgb(0x8AC4FF) * (np.exp(-(q / 0.42) ** 2) * 0.42)[..., None]
    a = np.arctan2(y - H * 0.55, x - W / 2)
    f += rgb(0xFFE6A8) * ((0.5 + 0.5 * np.sin(a * 26)) ** 3 * np.exp(-q / 0.45) * 0.30)[..., None]
    r = Relief(w, h, 0x0F1E52, 0, 0.25)
    o = dict(coul=OR, metal=1, rug=0.18)
    r.a[:] = 0
    for y0 in (2, h - 18):
        b = r.rect(-4, y0, w + 4, y0 + 16, 0)
        r.a = np.maximum(r.a, r._k(b))
        r.bosse(np.abs(b) - 1.3, 1.6, 1.3, True, **o)
        for i in range(25):
            s2.meandre(r, 6 + i * 20.2, y0 + 4, 15, 8, 1.0, o)
    c, _ = r.rendre()
    c = d2.reduire(c, W, H).clip(0, 1)
    g = f * 0.55
    d2.melange(f, c, 0, 0)
    g = g * (1 - c[..., 3:]) + c[..., :3] * c[..., 3:] * 0.45
    t = d2.lire(rendus + "/olympe/titre.png", (W, H))
    al = t[..., 3]
    f *= (1 - 0.75 * flou(np.roll(al, (7, 3), (0, 1)), 6))[..., None]
    c = d2.dilate(al, 4)
    f *= (1 - c * 0.92)[..., None]
    g *= (1 - c * 0.92)[..., None]
    col = d2.vif(t[..., :3], 1.08, 1.12, 1.14)
    f = f * (1 - al[..., None]) + col * al[..., None]
    g = g * (1 - al[..., None]) + col * al[..., None] * 0.62
    return d2.accentue(d2.reduire(f.clip(0, 1), w, h).clip(0, 1), 0.3), d2.reduire(g.clip(0, 1), w, h).clip(0, 1)


def main():
    rendus, textures = sys.argv[1], sys.argv[2]
    A = d2.Atlas(1024)
    A.c[..., :3] = 0.03
    for i, (n, c, fo, e) in enumerate(SYM):
        t = d2.tuile("%s/olympe/%s.png" % (rendus, n), CASE, c, fo, e, -0.045 if n == "zeus" else 0.0, sombre=NUIT, sat=1.10, contraste=1.14, gain=1.05, contour=2.0)
        if n == "zeus":
            t = d2.etiquette(t.copy(), "ZEUS", 0.785, 0.965, 0xFFE7A8, 0x14235A, 0xF2B632)
        A.pose(cellule(i), t, ar.lueur(t, 0.47, 0.78))
    A.pose(R["titre"], *titre(rendus, 512, 160))
    b = np.zeros((32, 128, 3), np.float32) + rgb(0x0E1A44) * np.linspace(1.35, 0.7, 32)[:, None, None]
    b[1:3] = rgb(0xE8B040)
    b[29:31] = rgb(0xE8B040)
    A.pose(R["barre"], b, b * 0.6)
    y, x = s2.grille(128, 128)
    u = (x / 128 * 6) % 1
    p = rgb(0x0A1234) * (0.75 + 0.45 * np.sin(np.pi * u) ** 2)[..., None] * (1.15 - 0.4 * y / 128)[..., None]
    A.pose(R["grille"], p, p * 0.5)
    e = foudre(64, 256)
    A.pose(R["foudre"], e, e)
    e = ar.eclat(64)
    A.pose(R["eclat"], e, e)
    A.pose(R["led"], np.ones((32, 32, 3), np.float32), np.ones((32, 32, 3), np.float32))
    A.pose(R["noir"], np.zeros((32, 32, 3), np.float32) + 0.04, np.zeros((32, 32, 3), np.float32))
    f = Relief(64, 16, OR, 1, 0.18)
    f.bosse(f.rect(-4, 1, 68, 15, 6), 7, 7.0, True)
    c, _ = f.rendre(creux=0.2)
    A.pose(R["filet"], c, c[..., :3] * 0.5)
    e = s2.ciel_olympe(352, 492, 2)
    A.pose(R["ecran"], e, e * 0.55)
    for n in ("zeus_a", "zeus_b"):
        z = ar.detoure("%s/olympe/%s.png" % (rendus, n), 240, 480, 1.10)
        g = z[..., :3] * z[..., 3:] * 0.40
        v = (z[..., 2:3] > 0.93) & (z[..., 0:1] < 0.97) & (z[..., 1:2] > 0.70)
        g = g + flou((v * z[..., 3:]).astype(np.float32), 2.0) * rgb(0x8AD0FF) * 0.7
        A.pose(R[n], z, g.clip(0, 1))
    n = nuage(192, 96)
    A.pose(R["nuage"], n, n[..., :3] * n[..., 3:] * 0.42)
    A.pose(R["lancer"], *ar.bouton("LANCER", 0x1E5CE8, 0x8AC4FF))
    A.pose(R["bonus"], *ar.bouton("BONUS", 0xE09A10, 0xFFE07A))
    A.pose(R["vitre"], ar.vitre(128, 160), None)
    A.ecrire(textures + "/portes_olympe.png", textures + "/portes_olympe_glow.png", (512, 512))


if __name__ == "__main__":
    main()
