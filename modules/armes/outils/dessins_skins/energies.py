#!/usr/bin/env python3
"""Dessins des skins « énergies et espace », canal vert de la planche : python energies.py [sortie.png] (1024 x 1024, 16 cases de 256).
Tout est tracé par le code (aucune image reprise) ; hasard fixe : même planche à chaque fois.
 0 foudre (deux éclairs couchés, moitié haute et moitié basse, raccordés à gauche et à droite)   1 arcs de plasma (raccordés)
 2 veines et bulbes (raccordés dans les deux sens)   3 boucles d'éruption solaire   4 barres de brouillage (raccordées à gauche et à droite)
 5 arêtes d'un pavage de facettes (raccordé)   6 les mêmes facettes, une teinte grise par facette (pas une distance)
 7 gerbe de filaments à perles   8 constellation d'Orion   9 étoile à quatre branches   10 veines vivantes à perles (raccordées)   11 les bulbes de la case 2, seuls"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from champ import case  # noqa: E402

N = 1024


def toile():
    im = Image.new("L", (N, N), 0)
    return im, ImageDraw.Draw(im)


def trace(g, pts, r0, r1, dx=(0,), dy=(0,)):
    """Trait à bouts ronds, de rayon r0 à r1, redessiné aux décalages dx, dy (bords raccordés)."""
    long_ = [0.0]
    for a, b in zip(pts, pts[1:]):
        long_.append(long_[-1] + math.dist(a, b))
    tot = max(long_[-1], 1e-6)
    for ox in dx:
        for oy in dy:
            for (a, b, la, lb) in zip(pts, pts[1:], long_, long_[1:]):
                n = max(1, int((lb - la) / 1.5))
                for k in range(n + 1):
                    f = k / n
                    r = r0 + (r1 - r0) * (la + (lb - la) * f) / tot
                    x, y = a[0] + (b[0] - a[0]) * f + ox, a[1] + (b[1] - a[1]) * f + oy
                    if -40 < x < N + 40 and -40 < y < N + 40:
                        g.ellipse((x - r, y - r, x + r, y + r), fill=255)


def brisee(R, a, b, ecart, niveaux):
    """Ligne brisée de a à b : milieu déplacé en travers, de moins en moins."""
    pts = [a, b]
    for _ in range(niveaux):
        q = [pts[0]]
        for u, v in zip(pts, pts[1:]):
            l = math.dist(u, v)
            nx, ny = -(v[1] - u[1]) / l, (v[0] - u[0]) / l
            m = R.uniform(0.38, 0.62)
            d = R.uniform(-1, 1) * ecart * l
            q += [(u[0] + (v[0] - u[0]) * m + nx * d, u[1] + (v[1] - u[1]) * m + ny * d), v]
        pts = q
    return pts


def foudre():
    im, g = toile()
    R = random.Random(11)
    for y0, graine in ((256, 5), (768, 23)):
        R.seed(graine)
        a = brisee(R, (0, y0), (N * 0.52, y0 + R.uniform(-70, 70)), 0.24, 1)
        b = brisee(R, a[-1], (N, y0), 0.24, 1)
        gros = a + b[1:]
        tronc = [gros[0]]
        for u, v in zip(gros, gros[1:]):
            tronc += brisee(R, u, v, 0.16, 3)[1:]
        trace(g, tronc, 4.4, 4.4, (-N, 0, N))
        # branches : elles partent du tronc dans le sens du courant, s'écartent et s'effilent
        for k in range(7):
            i = int(len(tronc) * (0.06 + 0.13 * k)) + R.randrange(3)
            u = tronc[min(i, len(tronc) - 2)]
            s = 1 if (k + (graine & 1)) % 2 else -1
            l, an = R.uniform(150, 330), s * R.uniform(0.35, 0.80)
            v = (u[0] + l * math.cos(an), max(y0 - 236, min(y0 + 236, u[1] + l * math.sin(an))))
            br = brisee(R, u, v, 0.17, 4)
            trace(g, br, 3.4, 2.0, (-N, 0, N))
            for _ in range(2):
                j = R.randrange(len(br) // 3, len(br) - 2)
                w = br[j]
                l2, an2 = R.uniform(50, 130), an + R.choice((-1, 1)) * R.uniform(0.4, 0.9)
                z = (w[0] + l2 * math.cos(an2), max(y0 - 240, min(y0 + 240, w[1] + l2 * math.sin(an2))))
                trace(g, brisee(R, w, z, 0.16, 3), 2.6, 1.8, (-N, 0, N))
    return im, True


def plasma():
    im, g = toile()
    R = random.Random(4)
    lignes = []
    for y0, y1, r in ((170, 170, 6.0), (430, 430, 7.5), (640, 640, 5.0), (880, 880, 6.5)):
        m = (N * R.uniform(0.35, 0.65), y0 + R.uniform(-120, 120))
        l = brisee(R, (0, y0), m, 0.17, 5)[:-1] + brisee(R, m, (N, y1), 0.17, 5)
        lignes.append(l)
        trace(g, l, r, r, (-N, 0, N), (-N, 0, N))
    # ponts d'un arc à l'autre
    for a, b in ((0, 1), (1, 2), (2, 3), (1, 0), (3, 2)):
        i = R.randrange(4, len(lignes[a]) - 4)
        u = lignes[a][i]
        v = min(lignes[b], key=lambda q: abs(q[0] - u[0] - 170))
        trace(g, brisee(R, u, v, 0.15, 4), 4.2, 3.0, (-N, 0, N), (-N, 0, N))
    for _ in range(16):
        l = R.choice(lignes)
        u = l[R.randrange(2, len(l) - 2)]
        an, d = R.uniform(-1.3, 1.3) + (math.pi if R.random() < 0.4 else 0), R.uniform(60, 150)
        trace(g, brisee(R, u, (u[0] + d * math.cos(an), u[1] + d * math.sin(an)), 0.18, 3), 3.6, 1.2, (-N, 0, N), (-N, 0, N))
    return im, True


def courbe(R, x, y, an, l, pas_, tours, tire=0.0, but=0.0):
    """Chemin qui serpente : l'angle change doucement."""
    pts, w = [(x, y)], R.uniform(-1, 1)
    for _ in range(int(l / pas_)):
        w += R.uniform(-1, 1) * 0.5 - w * 0.12
        an += w * tours + (but - an) * tire
        x, y = x + pas_ * math.cos(an), y + pas_ * math.sin(an)
        pts.append((x, y))
    return pts


def racines():
    """Grosses veines couchées, rameaux qui s'effilent, bulbes ronds aux embranchements : (veines et bulbes, bulbes seuls)."""
    im, g = toile()
    bu, gb = toile()
    R = random.Random(8)
    D = (-N, 0, N)
    noeuds = []
    for y0, r0 in ((230, 36), (560, 26), (860, 40)):
        # tronc qui traverse et se raccorde
        pts, ph = [], [R.uniform(0, 6.28) for _ in range(3)]
        for k in range(0, 129):
            x = k * N / 128
            a = 2 * math.pi * x / N
            pts.append((x, y0 + 52 * math.sin(a + ph[0]) + 26 * math.sin(2 * a + ph[1]) + 12 * math.sin(5 * a + ph[2])))
        trace(g, pts, r0, r0, D, D)
        for k in range(7):
            u = pts[R.randrange(4, 124)]
            s = R.choice((-1, 1))
            an = s * R.uniform(0.45, 1.0) + (math.pi if R.random() < 0.25 else 0)
            br = courbe(R, u[0], u[1], an, R.uniform(260, 520), 6, 0.07, 0.012, 0.0)
            trace(g, br, r0 * R.uniform(0.42, 0.62), 4.0, D, D)
            noeuds.append((u, r0))
            for _ in range(2):
                w = br[R.randrange(len(br) // 4, len(br) - 6)]
                trace(g, courbe(R, w[0], w[1], an + R.choice((-1, 1)) * R.uniform(0.5, 1.1), R.uniform(90, 220), 5, 0.09), r0 * 0.28, 3.4, D, D)
    poses = []
    for (x, y), r0 in noeuds:
        y += R.choice((-1, 1)) * R.uniform(20, 60)
        r = R.uniform(38, 72)
        # bulbes écartés les uns des autres, bords raccordés compris
        if all(math.hypot((x - q[0] + N / 2) % N - N / 2, (y - q[1] + N / 2) % N - N / 2) > 230 for q in poses):
            poses.append((x, y))
            for f, ex, ey in ((1.0, 0, 0), (0.52, r * 1.25, -r * 0.55)):
                for ox in D:
                    for oy in D:
                        for h in (g, gb):
                            h.ellipse((x + ex - r * f + ox, y + ey - r * f + oy, x + ex + r * f + ox, y + ey + r * f + oy), fill=255)
    return (im, True), (bu, True)


def eruptions():
    """Le bord du soleil est en bas (uv.y = 0) : trois grandes boucles de plasma, chacune de deux brins qui s'épaississent au pied."""
    im, g = toile()
    R = random.Random(6)
    for cx, l, h, pen, r in ((512, 178, 800, 0.10, 13.0), (168, 88, 430, 0.10, 9.5), (862, 84, 360, -0.14, 9.0)):
        for f, e in ((1.0, 1.0), (0.80, 0.55)):
            ph = R.uniform(0, 6.28)
            pts = []
            for i in range(161):
                a = math.pi * i / 160
                x = cx - l * f * math.cos(a) * (1.0 + 0.16 * math.sin(a) ** 2) + pen * h * f * math.sin(a) + 7 * math.sin(a * 5 + ph)
                pts.append((x, N + 6 - h * f * math.sin(a) ** 0.92))
            m = 80 + R.randrange(-14, 14)
            trace(g, pts[:m + 1][::-1], r * e * 0.50, r * e * 1.25)
            trace(g, pts[m:], r * e * 0.50, r * e * 1.25)
    return im, False


def brouillage():
    """Barres couchées de longueurs inégales, serrées au milieu de la case, de plus en plus rares vers les bords."""
    im, g = toile()
    R = random.Random(19)
    y = 6
    while y < N - 8:
        h = R.choice((9, 9, 13, 13, 20, 20, 30, 44))
        d = math.exp(-((y + h / 2 - N / 2) / 330) ** 2)
        x = R.uniform(-80, 60)
        while x < N:
            c = math.exp(-((x - N * 0.5) / 300) ** 2)
            if R.random() < 0.07 + 0.46 * c * d:
                l = R.uniform(24, 90) if R.random() < 0.45 else R.uniform(120, 360) * (0.5 + c)
                for o in (-N, 0, N):
                    g.rectangle((x + o, y, x + l + o, y + h), fill=255)
                x += l + R.uniform(18, 70)
            else:
                x += R.uniform(60, 220)
        y += h + R.choice((10, 14, 20, 34))
    return im, True


def facettes():
    """Pavage de triangles inégaux, raccordé : (arêtes, teintes)."""
    R = random.Random(31)
    K = 5
    s = N / K
    P = {(i, j): (i * s + R.uniform(-0.34, 0.34) * s, j * s + R.uniform(-0.34, 0.34) * s) for i in range(K) for j in range(K)}

    def pt(i, j):
        x, y = P[(i % K, j % K)]
        return x + (i // K) * N, y + (j // K) * N
    ar, ga = toile()
    te = Image.new("L", (N, N), 128)
    gt = ImageDraw.Draw(te)
    tri = []
    for i in range(K):
        for j in range(K):
            a, b, c, d = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)
            pa, pb, pc, pd = (pt(*q) for q in (a, b, c, d))
            tri += [(a, b, c), (a, c, d)] if math.dist(pa, pc) < math.dist(pb, pd) else [(a, b, d), (b, c, d)]
    # teintes : la voisine n'est jamais proche
    vals = [16 + 224 * k / (len(tri) - 1) for k in range(len(tri))]
    R.shuffle(vals)
    for t, v in zip(tri, vals):
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                q = [(pt(*k)[0] + ox, pt(*k)[1] + oy) for k in t]
                gt.polygon(q, fill=int(v))
                if ox == oy == 0 or True:
                    for u, w in zip(q, q[1:] + q[:1]):
                        ga.line((u, w), fill=255, width=12)
    return (ar, True), te.resize((256, 256), Image.BOX)


def gerbe():
    """Filaments qui partent d'un pied (en bas à gauche) et s'ouvrent, une perle au bout."""
    im, g = toile()
    R = random.Random(14)
    for k in range(17):
        f = k / 16
        an = -math.radians(6 + 80 * f + R.uniform(-3, 3))
        l = R.uniform(620, 1010) * (1.0 - 0.30 * abs(f - 0.45))
        x, y, a = 40 + 10 * R.random(), N - 40 - 10 * R.random(), an
        pli = R.uniform(-0.9, 0.9) - 0.5 * (f - 0.5)
        pts = [(x, y)]
        for i in range(int(l / 6)):
            u = i * 6 / l
            a += pli * 0.018 * (0.3 + u)
            x, y = x + 6 * math.cos(a), y + 6 * math.sin(a)
            pts.append((x, y))
        trace(g, pts, 5.0, 3.0)
        x, y = pts[-1]
        r = R.uniform(13, 27)
        if 30 < x < N - 30 and 30 < y < N - 30:
            g.ellipse((x - r, y - r, x + r, y + r), fill=255)
        for _ in range(2):
            u = pts[R.randrange(len(pts) // 3, len(pts) - 8)]
            r = R.uniform(7, 11)
            g.ellipse((u[0] - r, u[1] - r, u[0] + r, u[1] + r), fill=255)
    return im, False


def veines():
    """Filaments vivants : tiges couchées et sinueuses, rameaux qui s'en détachent en courbe et finissent par une perle, de tailles inégales."""
    im, g = toile()
    R = random.Random(21)
    D = (-N, 0, N)

    def perle(q, r):
        for ox in D:
            for oy in D:
                g.ellipse((q[0] - r + ox, q[1] - r + oy, q[0] + r + ox, q[1] + r + oy), fill=255)
    for y0, r0 in ((190, 6.5), (520, 8.0), (850, 6.0)):
        ph = [R.uniform(0, 6.28) for _ in range(3)]
        pts = [(k * N / 160, y0 + 78 * math.sin(2 * math.pi * k / 160 + ph[0]) + 34 * math.sin(4 * math.pi * k / 160 + ph[1]) + 12 * math.sin(10 * math.pi * k / 160 + ph[2])) for k in range(161)]
        trace(g, pts, r0, r0, D, D)
        for k in range(11):
            i = min(6 + 14 * k + R.randrange(8), 156)
            u, w = pts[i], pts[i + 3]
            s = 1 if k % 2 else -1
            an = math.atan2(w[1] - u[1], w[0] - u[0])
            l = R.uniform(120, 330)
            x, y, a, br = u[0], u[1], an, [u]
            pli = s * R.uniform(0.010, 0.026)
            for _ in range(int(l / 5)):
                a += pli
                pli *= 0.985
                x, y = x + 5 * math.cos(a), y + 5 * math.sin(a)
                br.append((x, y))
            trace(g, br, r0 * 0.75, 3.0, D, D)
            perle(br[-1], R.choice((9, 12, 15, 20, 27)))
            if l > 200:
                j = len(br) // 2
                x, y, a = br[j][0], br[j][1], math.atan2(br[j + 1][1] - br[j][1], br[j + 1][0] - br[j][0])
                b2 = [br[j]]
                for _ in range(R.randrange(14, 30)):
                    a -= s * 0.034
                    x, y = x + 5 * math.cos(a), y + 5 * math.sin(a)
                    b2.append((x, y))
                trace(g, b2, 3.6, 2.6, D, D)
                perle(b2[-1], R.choice((7, 9, 12)))
    for _ in range(26):
        perle((R.uniform(0, N), R.uniform(0, N)), R.choice((5, 6, 7, 9, 12)))
    return im, True


def orion():
    """La constellation, couchée (la tête vers la crosse) : étoiles reliées de traits fins."""
    im, g = toile()
    E = {"betelgeuse": (0.335, 0.250, 30), "bellatrix": (0.330, 0.640, 23), "meissa": (0.170, 0.470, 14), "alnitak": (0.560, 0.360, 22), "alnilam": (0.545, 0.450, 24),
         "mintaka": (0.525, 0.535, 21), "saiph": (0.830, 0.300, 22), "rigel": (0.820, 0.700, 34), "epee1": (0.640, 0.455, 11), "epee2": (0.690, 0.460, 15),
         "massue1": (0.180, 0.170, 12), "massue2": (0.060, 0.110, 11), "arc1": (0.255, 0.860, 12), "arc2": (0.345, 0.890, 14), "arc3": (0.440, 0.875, 12), "arc4": (0.150, 0.800, 10)}
    L = [("meissa", "betelgeuse"), ("meissa", "bellatrix"), ("betelgeuse", "bellatrix"), ("betelgeuse", "alnitak"), ("bellatrix", "mintaka"), ("alnitak", "alnilam"), ("alnilam", "mintaka"),
         ("alnitak", "saiph"), ("mintaka", "rigel"), ("saiph", "rigel"), ("betelgeuse", "massue1"), ("massue1", "massue2"), ("bellatrix", "arc2"), ("arc4", "arc1"), ("arc1", "arc2"), ("arc2", "arc3"),
         ("alnilam", "epee1"), ("epee1", "epee2")]
    for a, b in L:
        (x0, y0, r0), (x1, y1, r1) = E[a], E[b]
        d = math.hypot(x1 - x0, y1 - y0) * N
        u, w = (x1 - x0) * N / d, (y1 - y0) * N / d
        g.line((x0 * N + u * (r0 + 14), y0 * N + w * (r0 + 14), x1 * N - u * (r1 + 14), y1 * N - w * (r1 + 14)), fill=255, width=6)
    for x, y, r in E.values():
        branche(g, x * N, y * N, r * 1.55, r * 0.62) if r > 18 else g.ellipse((x * N - r, y * N - r, x * N + r, y * N + r), fill=255)
    return im, False


def branche(g, x, y, R1, r):
    """Étoile à quatre branches effilées autour d'un coeur rond."""
    pts = []
    for k in range(8):
        a = k * math.pi / 4
        l = R1 if k % 2 == 0 else r * 0.62
        pts.append((x + l * math.cos(a), y + l * math.sin(a)))
    g.polygon(pts, fill=255)
    g.ellipse((x - r, y - r, x + r, y + r), fill=255)


def etoile():
    im, g = toile()
    c = N / 2
    pts = []
    for k in range(361):
        a = math.radians(k)
        l = 480 * (0.045 / (0.045 + abs(math.sin(a) * math.cos(a)) ** 0.8 * 1.0)) ** 0.9
        pts.append((c + l * math.cos(a), c + l * math.sin(a)))
    g.polygon(pts, fill=255)
    g.ellipse((c - 70, c - 70, c + 70, c + 70), fill=255)
    return im, False


def main():
    aretes, teintes = facettes()
    chair, bulbes = racines()
    cases = [foudre(), plasma(), chair, eruptions(), brouillage(), aretes, None, gerbe(), orion(), etoile(), veines(), bulbes]
    p = np.zeros((1024, 1024), np.uint8)
    for k, c in enumerate(cases):
        y, x = k // 4 * 256, k % 4 * 256
        if k == 6:
            p[y:y + 256, x:x + 256] = np.asarray(teintes)
        elif c is not None:
            p[y:y + 256, x:x + 256] = case(*c)
    Image.fromarray(p, "L").save(sys.argv[1] if len(sys.argv) > 1 else "motifs.png", optimize=True)


if __name__ == "__main__":
    main()
