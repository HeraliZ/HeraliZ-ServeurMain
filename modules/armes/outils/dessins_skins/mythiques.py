#!/usr/bin/env python3
"""Planche de dessins « Mythiques et éléments » (canal B) : 16 cases de 256 x 256 (gris, 1024 x 1024).

    python mythiques.py [sortie.png]

Deux sortes de cases : « trait » (distance signée au bord du dessin : 128 = le bord, 255 = 24 texels dedans, 0 = 24 dehors) et
« ombre » (un gris libre : relief, dégradé, lumière). r : la case se répète (bords raccordés).
  0 plumes, traits (r)        1 plumes, ombre (r)          2 plumes de feu (r)           3 tête de phénix
  4 méduse, ombrelle          5 méduse, filaments          6 craquelures, traits (r)     7 éclats de glace, ombre (r)
  8 facettes, numéro (r)      9 facettes, arêtes (r)       10 coulures (r en x)          11 oeil du dragon
  12 circuit, pistes (r)      13 puce                      14 palmiers et montagnes      15 écailles, ombre (r)
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

T, S = 256, 4
N = T * S
TAU = 2 * np.pi


# ------------------------------------------------------------------------------------------------ distance, encodage
def distance(m, tx, ty, R=100):
    """Distance (pixels fins) au plus proche point vrai de m, bornée à R ; tx, ty : le dessin se répète."""
    H = m.shape[0]
    g = np.where(m, 0, 4 * R).astype(np.float32)
    for _ in range(2 if ty else 1):
        for y in range(H):
            if y or ty:
                np.minimum(g[y], g[y - 1] + 1, out=g[y])
        for y in range(H - 1, -1, -1):
            if y < H - 1 or ty:
                np.minimum(g[y], g[(y + 1) % H] + 1, out=g[y])
    g *= g
    b = g.copy()
    for dx in range(1, R + 1):
        for s in (dx, -dx):
            q = np.roll(g, s, 1)
            if not tx:
                if s > 0:
                    q[:, :s] = 1e9
                else:
                    q[:, s:] = 1e9
            np.minimum(b, q + dx * dx, out=b)
    return np.minimum(np.sqrt(b), R)


def moyenne(a):
    return a.reshape(T, S, T, S).mean((1, 3))


def trait(m, tx=True, ty=True):
    """Masque fin -> case en champ de distance."""
    d = np.where(m, distance(~m, tx, ty) - 0.5, 0.5 - distance(m, tx, ty))
    return champ(d / S)


def champ(d):
    """Distance signée fine, en texels -> case."""
    return np.clip(128 + moyenne(d) * (127 / 24.0), 0, 255)


def ombre(a):
    return np.clip(moyenne(a), 0, 1) * 255


def grille(w=N, h=N):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return (x + 0.5) / N, (y + 0.5) / N


def bruit(graine, cases, tx=True):
    """Bruit lisse répété, 0..1, `cases` cellules par côté."""
    r = np.random.default_rng(graine).random((cases, cases))
    x, y = grille()
    x, y = x * cases, y * cases
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = lambda di, dj: r[(j + dj) % cases, (i + di) % cases]
    return (a(0, 0) * (1 - fx) + a(1, 0) * fx) * (1 - fy) + (a(0, 1) * (1 - fx) + a(1, 1) * fx) * fy


def lisse(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------------------------------------ plumes et écailles
def peindre(cols, rangs, longueur, forme, graine, sombre=0.62, etendue=0.030, trait_bord=1.7):
    """Rangées en quinconce qui se recouvrent, pointe vers le bas de la case ; peintes de la plus lointaine à la plus proche de la
    racine (le rang du haut passe dessus). forme(x, l, h) -> (écart signé au bord en côtés de case, ombre 0..1, trait intérieur) ;
    x en travers (côtés de case), l de 0 (racine) à 1 (pointe), h trois hasards. Rend (traits, ombre) d'une case répétée."""
    marge = 0.5
    M = int(N * (1 + 2 * marge))
    om, tr = np.zeros((M, M), np.float32), np.zeros((M, M), bool)
    pasx, pasy = 1.0 / cols, 1.0 / rangs
    h = np.random.default_rng(graine).random((rangs, cols, 3))
    lar = pasx * 1.6
    for k in range(int(np.ceil((1 + marge) / pasy)) + 1, -int(np.ceil((marge + longueur) / pasy)) - 2, -1):
        dec = 0.5 * (k % 2)
        for c in range(int(np.ceil((1 + marge) / pasx)) + 2, -int(np.ceil(marge / pasx)) - 3, -1):
            cx, y0 = (c + dec) * pasx, k * pasy
            i0, i1 = int((cx - lar + marge) * N), int((cx + lar + marge) * N)
            j0, j1 = int((y0 + marge) * N), int((y0 + longueur * 1.12 + marge) * N)
            i0, i1, j0, j1 = max(i0, 0), min(i1, M), max(j0, 0), min(j1, M)
            if i0 >= i1 or j0 >= j1:
                continue
            y, x = np.mgrid[j0:j1, i0:i1].astype(np.float32)
            x, l = (x + 0.5) / N - marge - cx, ((y + 0.5) / N - marge - y0) / longueur
            sd, o, t = forme(x, l, h[k % rangs, c % cols])
            dedans = sd < 0
            zo, zt = om[j0:j1, i0:i1], tr[j0:j1, i0:i1]
            # ombre portée sur ce qui est dessous, puis la plume
            f = 1 - sombre * np.exp(-np.maximum(sd, 0) / etendue) * lisse(0.0, 0.25, l)
            zo[:] = np.where(dedans, o, zo * f)
            zt[:] = np.where(dedans, t | (sd > -trait_bord * S / N), zt)
    a = int(marge * N)
    return tr[a:a + N, a:a + N], om[a:a + N, a:a + N]


def plumes():
    """0 et 1 : plumes d'ange : larges, bout arrondi un peu pointu, tuyau courbé, barbes fines et quelques échancrures."""
    L = 1.02

    def forme(x, l, h):
        w = 0.182
        ax = x + 0.050 * (l * l - 0.25)
        t = np.clip((l - 0.52) / 0.48, 0, 1)
        W = w * (0.62 + 0.38 * lisse(0.0, 0.5, l)) * np.maximum(1 - t ** 2.15, 0) ** 0.66
        r = np.abs(ax) / np.maximum(W, 1e-4)
        # barbes : elles partent du tuyau vers le bout
        ph = (l * L - np.abs(ax) * 1.15) / 0.0195
        n = np.floor(ph)
        fente = (np.abs(np.sin(n * 12.9898 + h[0] * 60 + np.sign(ax) * 3.1)) > 0.93) & (l > 0.45)
        coupe = np.where(fente, np.clip(0.42 * (r - 0.50), 0, 1) - np.abs(ph - n - 0.5) * 1.0, -1)
        pente = 1.0 / np.sqrt(1 + (w * 1.8 * t / 0.48 / L) ** 2)
        sd = np.where(l > 1, np.hypot(ax, (l - 1) * L), (np.abs(ax) - W) * pente)
        sd = np.where(coupe > 0, np.maximum(sd, 0.002), sd)
        o = 0.30 + 0.58 * np.clip(l, 0, 1) ** 1.1 - 0.17 * r ** 2 + 0.020 * np.cos(TAU * ph) * lisse(0.06, 0.3, r)
        o = np.where(np.abs(ax) < 0.012, o + 0.05, o) + 0.05 * (h[1] - 0.5) + 0.05 * np.where(ax > 0, 1, -1) * (1 - r)
        tuyau = np.abs(ax) < 0.0088 * (1.10 - l) + 0.0016
        return sd, o, tuyau & (l < 0.95)

    t, o = peindre(3, 2, L, forme, 11, trait_bord=2.4)
    return trait(t), ombre(o)


def composite(m, l, tx, ty, bord=3.0):
    """Une forme et un dégradé dans la même case : du bord (0) à 4 texels dedans, la distance (jusqu'à 0,25) ; au-delà, 0,25 + 0,72 x l."""
    d = np.where(m, distance(~m, tx, ty) - 0.5, 0.5 - distance(m, tx, ty)) / S
    v = np.minimum(d / 24.0, bord / 24.0) + np.where(m, (0.125 + 0.72 * np.clip(l, 0, 1)) * lisse(1.0, 4.0, d), 0)
    return np.clip(128 + 127 * moyenne(v), 0, 255)


def plumes_feu():
    """2 : grandes plumes de feu qui se recouvrent : longues lames courbes à tige brûlante, fendues par endroits, des vides sombres entre
    elles. Forme et chaleur dans la même case (composite) : 0 au pied, 1 à la pointe et sur la tige."""
    L, w, marge = 1.66, 0.190, 0.5
    M = int(N * (1 + 2 * marge))
    dedans, chal = np.zeros((M, M), bool), np.zeros((M, M), np.float32)
    h = np.random.default_rng(3).random((2, 8))
    Y, X = np.mgrid[0:M, 0:M].astype(np.float32)
    X, Y = (X + 0.5) / N - marge, (Y + 0.5) / N - marge
    # rang par rang, du plus loin de la racine au plus proche (la racine est en haut de la case)
    pieds = sorted(((c * 0.5 + 0.25, k + 0.5 * (c % 2), c % 2) for c in range(-3, 6) for k in range(-3, 3)), key=lambda q: -q[1])
    for cx, y0, c in pieds:
        x, l = X - cx, (Y - y0) / L
        s = 0.070 * np.sin(l * 4.6 + 0.4) + 0.16 * np.clip(l - 0.60, 0, 1) ** 2 * 2.2
        ax = x - s
        T_ = np.clip((l - 0.36) / 0.64, 0, 1)
        W = w * (0.50 + 0.50 * np.sin(np.pi / 2 * np.clip(l / 0.36, 0, 1))) * np.maximum(1 - T_ ** 1.45, 0)
        r = np.abs(ax) / np.maximum(W, 1e-4)
        # fentes : des barbes se séparent, couchées vers la pointe
        ph = l * L - np.abs(ax) * 1.25
        fente = np.zeros_like(x, bool)
        for k in range(4):
            cote = (ax > 0) if k % 2 else (ax <= 0)
            pos = 0.52 + 0.235 * k + 0.10 * (h[c, k] - 0.5)
            fente |= cote & (np.abs(ph - pos) < 0.024 * np.clip((r - 0.30) / 0.70, 0, 1)) & (r > 0.30)
        m = (l > 0) & (l < 1) & (r < 1) & ~fente
        env = (l > 0.06) & (l < 1.02) & (np.abs(ax) < W + 0.026)
        dedans = np.where(env | m, m, dedans)
        cl = np.clip(l, 0, 1)
        ch = 0.80 * np.clip(cl * 1.16 - 0.17, 0, 1) ** 1.45 * (1 - 0.24 * r) * (1 + 0.13 * np.cos(TAU * ph / 0.036) * lisse(0.1, 0.4, r))
        ch = np.maximum(ch, np.exp(-(np.abs(ax) / 0.0100) ** 2) * (0.22 + 0.95 * cl) * lisse(0.98, 0.90, l))
        chal = np.where(m, ch, chal)
    a = int(marge * N)
    return composite(dedans[a:a + N, a:a + N], chal[a:a + N, a:a + N], True, True)


def tete_phenix():
    """3 : tête de phénix de profil, le bec vers la bouche de l'arme (à droite) : huppe et cou en plumes de flamme (composite)."""
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    x, y = (x + 0.5) / N, 1 - (y + 0.5) / N
    dedans, chal = np.zeros((N, N), bool), np.zeros((N, N), np.float32)

    def masque(pts):
        im = Image.new("L", (N, N), 0)
        ImageDraw.Draw(im).polygon([(a * N, (1 - b) * N) for a, b in pts], fill=255)
        return np.asarray(im) > 127

    def courbe(*q, n=60):
        """Suite de cubiques : p0, c1, c2, p1, c1, c2, p2..."""
        out = []
        for k in range(0, len(q) - 1, 3):
            p0, c1, c2, p1 = [np.array(z, float) for z in q[k:k + 4]]
            for u in np.linspace(0, 1, n, endpoint=False):
                out.append((1 - u) ** 3 * p0 + 3 * u * (1 - u) ** 2 * c1 + 3 * u * u * (1 - u) * c2 + u ** 3 * p1)
        return out + [np.array(q[-1], float)]

    def poser(m, c, vide=0.0095):
        nonlocal dedans, chal
        g = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * int(vide * N) + 1))) > 127
        dedans = np.where(g, m, dedans)
        chal = np.where(m, c, chal)

    def plume(p0, c1, c2, p1, w, ventre=0.35):
        """Plume effilée le long d'une courbe, fendue d'une tige claire."""
        q = np.array(courbe(p0, c1, c2, p1, n=80))
        u = np.linspace(0, 1, len(q))
        d = np.gradient(q, axis=0)
        n = np.stack([-d[:, 1], d[:, 0]], 1) / np.hypot(d[:, 0], d[:, 1])[:, None]
        W = w * np.where(u < ventre, 0.62 + 0.38 * np.sin(np.pi / 2 * u / ventre), np.maximum(1 - (np.maximum(u - ventre, 0) / (1 - ventre)) ** 1.5, 0))
        m = masque([tuple(z) for z in q + n * W[:, None]] + [tuple(z) for z in (q - n * W[:, None])[::-1]])
        # chaleur : de plus en plus vive vers la pointe, tige brûlante
        im = Image.new("F", (N, N), 0.0)
        dr = ImageDraw.Draw(im)
        for k in range(len(q) - 1):
            a, b = q[k] + n[k] * w * 1.3, q[k] - n[k] * w * 1.3
            c, e = q[k + 1] + n[k + 1] * w * 1.3, q[k + 1] - n[k + 1] * w * 1.3
            dr.polygon([(a[0] * N, (1 - a[1]) * N), (c[0] * N, (1 - c[1]) * N), (e[0] * N, (1 - e[1]) * N), (b[0] * N, (1 - b[1]) * N)], fill=float(0.30 + 0.62 * u[k]))
        ti = Image.new("L", (N, N), 0)
        ImageDraw.Draw(ti).line([(a * N, (1 - b) * N) for a, b in q[2:60]], fill=255, width=int(0.007 * N))
        ti = np.asarray(ti.filter(ImageFilter.GaussianBlur(3))) / 255.0
        poser(m, np.maximum(np.asarray(im), ti))

    # cou, de bas en haut, puis huppe
    plume((0.600, 0.470), (0.560, 0.360), (0.500, 0.230), (0.505, 0.030), 0.034)
    plume((0.530, 0.460), (0.460, 0.370), (0.370, 0.240), (0.335, 0.030), 0.040)
    plume((0.470, 0.480), (0.370, 0.420), (0.260, 0.310), (0.175, 0.095), 0.041)
    plume((0.425, 0.530), (0.310, 0.510), (0.180, 0.420), (0.070, 0.240), 0.041)
    plume((0.410, 0.600), (0.290, 0.610), (0.150, 0.550), (0.022, 0.405), 0.039)
    plume((0.420, 0.660), (0.300, 0.705), (0.160, 0.690), (0.012, 0.570), 0.036)
    plume((0.455, 0.710), (0.350, 0.795), (0.200, 0.805), (0.022, 0.725), 0.036)
    plume((0.510, 0.735), (0.430, 0.865), (0.270, 0.905), (0.075, 0.865), 0.035)
    plume((0.565, 0.735), (0.520, 0.890), (0.380, 0.975), (0.185, 0.968), 0.030)
    # bec du bas, face, bec du haut
    poser(masque(courbe((0.640, 0.500), (0.690, 0.506), (0.740, 0.510), (0.792, 0.500), (0.760, 0.462), (0.700, 0.438), (0.630, 0.446), (0.626, 0.466), (0.630, 0.484), (0.640, 0.500))), 0.62)
    face = masque(courbe((0.655, 0.676), (0.630, 0.735), (0.560, 0.772), (0.490, 0.752), (0.425, 0.732), (0.388, 0.660), (0.410, 0.585),
                         (0.432, 0.505), (0.520, 0.448), (0.622, 0.452), (0.640, 0.480), (0.655, 0.500), (0.668, 0.524), (0.655, 0.580), (0.650, 0.630), (0.655, 0.676)))
    poser(face, 0.42 + 0.45 * np.clip((x - 0.40) / 0.28, 0, 1))
    poser(masque(courbe((0.660, 0.680), (0.745, 0.705), (0.850, 0.640), (0.878, 0.452), (0.848, 0.512), (0.808, 0.536), (0.762, 0.534), (0.722, 0.532), (0.692, 0.522), (0.668, 0.522),
                         (0.656, 0.572), (0.652, 0.630), (0.660, 0.680))), 0.86, 0.007)
    # oeil fendu, sourcil, narine : vides ; prunelle claire
    oe = masque(courbe((0.500, 0.612), (0.545, 0.668), (0.605, 0.668), (0.640, 0.612), (0.600, 0.590), (0.545, 0.588), (0.500, 0.612)))
    sourcil = masque(courbe((0.448, 0.640), (0.500, 0.712), (0.590, 0.722), (0.648, 0.650), (0.590, 0.700), (0.505, 0.690), (0.448, 0.640)))
    nar = masque(courbe((0.715, 0.622), (0.735, 0.632), (0.755, 0.622), (0.765, 0.604), (0.745, 0.606), (0.728, 0.610), (0.715, 0.622)))
    joue = masque(courbe((0.650, 0.516), (0.585, 0.520), (0.520, 0.545), (0.480, 0.600), (0.512, 0.530), (0.580, 0.500), (0.650, 0.504), (0.650, 0.508), (0.650, 0.512), (0.650, 0.516)))
    dedans &= ~(oe | sourcil | nar | joue)
    iris_ = np.hypot(x - 0.588, y - 0.628) < 0.0215
    dedans |= iris_ & oe
    chal = np.where(iris_, 1.0, chal)
    return composite(dedans, chal, False, False)


def ecailles():
    """15 : écailles de dragon : boucliers en pointe, carène, bord poli, cernes de croissance."""
    L = 0.50

    def forme(x, l, h):
        w = 0.127
        t = np.clip((l - 0.42) / 0.58, 0, 1)
        W = w * (0.90 + 0.10 * lisse(0, 0.42, l)) * np.maximum(1 - t ** 1.75, 0) ** 0.80
        r = np.abs(x) / np.maximum(W, 1e-4)
        pente = 1.0 / np.sqrt(1 + (w * 1.7 * t / 0.58 / L) ** 2)
        sd = np.where(l > 1, np.hypot(x, (l - 1) * L), (np.abs(x) - W) * pente)
        b = np.clip(-sd / 0.024, 0, 1)                       # 0 au bord, 1 dedans
        o = 0.30 + 0.34 * np.clip(l, 0, 1) - 0.20 * r ** 2 * (1 - 0.4 * l)
        o += 0.20 * np.exp(-np.abs(x) / 0.010) * lisse(0.98, 0.5, l) + 0.06 * np.where(x > 0, -1, 1) * (1 - r)
        o += 0.34 * (1 - b) ** 1.5 * lisse(0.25, 0.7, l) - 0.12 * np.exp(-((b - 0.62) / 0.16) ** 2) * lisse(0.2, 0.6, l)
        return sd, o + 0.07 * (h[0] - 0.5), np.zeros_like(x, bool)

    return ombre(peindre(4, 4, L, forme, 3, sombre=0.80, etendue=0.018)[1])


# ------------------------------------------------------------------------------------------------ méduse
def meduse():
    """4 : l'ombrelle (moitié haute) et ses bras ; 5 : les filaments, qui partent du haut de la case."""
    x, y = grille()
    X = x - 0.5
    y1, R, H = 0.47, 0.415, 0.405
    q = np.clip((y1 - y) / H, -1, 1)
    W = R * np.maximum(1 - np.abs(q) ** 2.35, 0) ** 0.55 * (1 - 0.07 * lisse(0.25, 0.0, q))
    ondes = 0.016 * np.abs(np.cos(np.arcsin(np.clip(X / R, -1, 1)) * 9))
    marge = y1 - 0.012 + ondes - 0.028 * (X / R) ** 2
    d = (y < marge) & (np.abs(X) < W)
    r = np.where(W > 1e-4, np.abs(X) / np.maximum(W, 1e-4), 1)
    phi = np.arcsin(np.clip(X / np.maximum(W, 1e-3), -1, 1))
    cotes = np.maximum(np.cos(phi * 16), 0) ** 10
    bord = np.clip(1 - (W - np.abs(X)) / 0.030, 0, 1) ** 1.5
    haut = np.exp(-((1 - q) * H) / 0.016) * np.clip(1 - r, 0, 1)
    a = 0.15 + 0.17 * (1 - q) + 0.42 * bord + 0.26 * r ** 5 + 0.15 * cotes * lisse(0.95, 0.2, q) * (0.4 + 0.6 * r) + 0.40 * haut
    # reflet du dôme ; coeur : une seule lueur douce, sans anneau
    a += 0.22 * np.exp(-(((X + 0.17) / 0.070) ** 2 + ((y - 0.180) / 0.036) ** 2))
    a += 0.34 * np.exp(-((X / 0.17) ** 2 + ((y - 0.335) / 0.075) ** 2)) * (0.72 + 0.28 * np.cos(phi * 16))
    a = np.where(d, a, 0)
    a += 0.72 * np.exp(-((y - marge) / 0.0048) ** 2) * (np.abs(X) < R * 0.955)
    # perles du bord
    n = np.round(np.arcsin(np.clip(X / R, -1, 1)) * 18 / np.pi - 0.5) + 0.5
    px = np.sin(n * np.pi / 18) * R
    a += 0.75 * np.exp(-((X - px) ** 2 + (y - marge) ** 2) / 0.0070 ** 2) * (np.abs(n) < 8.6)
    # bras froncés
    bras = np.zeros_like(a)
    for k, (dx, amp, ph, lo) in enumerate(((-0.105, 0.030, 0.0, 0.88), (-0.036, 0.036, 1.7, 1.0), (0.038, 0.034, 3.6, 0.97), (0.108, 0.030, 5.1, 0.84))):
        v = np.clip((y - 0.42) / (lo - 0.42), 0, 1)
        c = dx * (1 + 0.55 * v) + amp * np.sin(v * 7.5 + ph) * v
        fr = 0.5 + 0.5 * np.sin(y * 190 + ph * 3 + 2.0 * np.sin(y * 57))
        l = 0.044 * (1 - v) ** 0.55 * (0.62 + 0.38 * fr)
        e = np.abs(X - c)
        on = (y > 0.42) & (y < lo)
        bras += on * (0.13 * (e < l) + 0.44 * np.exp(-((e - l) / 0.0055) ** 2) + 0.15 * np.exp(-(e / 0.008) ** 2)) * (1 - v) ** 0.45
    a = np.where(d, a + 0.35 * bras * lisse(0.42, 0.46, y), a + bras)
    halo = 0.10 * np.exp(-np.maximum(np.hypot(X / 1.06, y - 0.30) - 0.27, 0) / 0.07) * (1 - d)
    cloche = ombre(a + halo * lisse(0.0, 0.06, x) * lisse(1.0, 0.94, x) * lisse(0.0, 0.06, y))
    # filaments
    f = np.zeros_like(a)
    g = np.random.default_rng(21)
    for k in range(17):
        x0 = -0.385 + 0.77 * k / 16
        lo, ph, am = 0.62 + 0.38 * g.random(), g.random() * TAU, 0.014 + 0.016 * g.random()
        v = np.clip(y / lo, 0, 1)
        c = x0 * (1 - 0.30 * v) + am * np.sin(y * (9 + 4 * g.random()) + ph) * lisse(0, 0.3, y)
        e = np.abs(X - c)
        perle = 0.55 + 0.45 * np.maximum(np.sin(y * 150 + ph * 7), 0) ** 6
        f += (y < lo) * (0.95 * np.exp(-(e / 0.0042) ** 2) * perle + 0.13 * np.exp(-(e / 0.014) ** 2)) * (1 - v) ** 0.8
    return cloche, ombre(f)


# ------------------------------------------------------------------------------------------------ glace et cristal
def voronoi(pts, x, y):
    """Deux plus proches germes (répétés) : distance exacte à l'arête, numéro du germe."""
    f1, f2 = np.full_like(x, 9), np.full_like(x, 9)
    n1, p1, p2 = np.zeros(x.shape, int), np.zeros(x.shape + (2,), np.float32), np.zeros(x.shape + (2,), np.float32)
    for i, (a, b) in enumerate(pts):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                d = (x - a - dx) ** 2 + (y - b - dy) ** 2
                m1 = d < f1
                m2 = ~m1 & (d < f2)
                f2 = np.where(m1, f1, np.where(m2, d, f2))
                p2 = np.where(m1[..., None], p1, np.where(m2[..., None], np.float32([a + dx, b + dy]), p2))
                f1 = np.where(m1, d, f1)
                p1 = np.where(m1[..., None], np.float32([a + dx, b + dy]), p1)
                n1 = np.where(m1, i, n1)
    e = (f2 - f1) / (2 * np.maximum(np.hypot(p2[..., 0] - p1[..., 0], p2[..., 1] - p1[..., 1]), 1e-4))
    return e, n1, p1


def glace():
    """6 et 7 : glace fendue : longues fractures droites qui traversent la case, d'épaisseur changeante, et leurs fêlures fines ; plaques."""
    x, y = grille()
    n1, n3, n4 = bruit(1, 7), bruit(3, 26), bruit(4, 26)
    wx, wy = x + 0.014 * (n1 - 0.5) + 0.007 * (n3 - 0.5), y + 0.014 * (bruit(2, 7) - 0.5) + 0.007 * (n4 - 0.5)
    # familles de droites entières (a x + b y + c = entier) : elles se raccordent d'une case à l'autre
    fam = [(1, 2, 0.13, 1.0), (2, -1, 0.42, 0.9), (1, -1, 0.80, 1.0), (3, 1, 0.31, 0.55), (0, 2, 0.07, 0.45), (1, 3, 0.62, 0.45), (2, 3, 0.05, 0.40), (3, -2, 0.55, 0.40)]
    d, num, levre = np.full_like(x, -1.0), np.zeros_like(x), np.zeros_like(x)
    for k, (a, b_, c, f) in enumerate(fam):
        v = a * wx + b_ * wy + c + 0.05 * (bruit(30 + k, 3) - 0.5)
        e = np.abs(v - np.round(v)) / np.hypot(a, b_)
        m = bruit(50 + k, 4)
        # épaisseur : fuseaux le long de la fracture ; les petites familles n'existent que par endroits
        ep = f * (0.0025 + 0.0150 * np.clip(m * 1.9 - 0.62, 0, 1) ** 1.8) if k < 3 else 0.0060 * f - 0.050 * np.clip(0.60 - m, 0, 1)
        d = np.maximum(d, ep - e)
        fr = v - np.floor(v)
        if k < 4:
            num = num + np.abs(fr - 0.5) * (1.5 - 0.3 * k) * (1 if k % 2 else -1)
        if k < 3:
            # une lèvre claire d'un côté de la fracture, sombre de l'autre
            levre += np.where(fr < 0.5, np.exp(-fr / 0.10), -np.exp(-(1 - fr) / 0.16)) * (0.34 - 0.04 * k)
    num = (num - num.min()) / np.ptp(num)
    p = 0.10 + 0.55 * num ** 1.4 + levre + 0.06 * (n3 - 0.5) + 0.10 * (n1 - 0.5)
    return champ(d * T), ombre(np.clip(p, 0.0, 1))


def prisme():
    """8 et 9 : cristal taillé : grands triangles ; numéro (une teinte par facette) et arêtes."""
    g = np.random.default_rng(5)
    n = 5
    P = np.array([[((i + 0.5 * (j % 2) + 0.62 * (g.random() - 0.5)) / n, (j + 0.62 * (g.random() - 0.5)) / (n - 1)) for i in range(n)] for j in range(n - 1)])
    M = 2 * N
    im, ar = Image.new("F", (M, M), 0.0), Image.new("L", (M, M), 0)
    d, da = ImageDraw.Draw(im), ImageDraw.Draw(ar)
    pt = lambda i, j: (P[j % (n - 1), i % n, 0] + i // n, P[j % (n - 1), i % n, 1] + j // (n - 1))
    val = {}
    # teintes : bien réparties, deux voisins jamais pareils
    for j in range(-2, 3 * n):
        for i in range(-2, 3 * n):
            dec = j % 2
            a, b = pt(i, j), pt(i + 1, j)
            c, e = pt(i + dec - 1 + 0, j + 1), pt(i + dec, j + 1)
            for k, tri in enumerate(((a, b, e), (a, e, c))):
                cle = (i % n, j % (n - 1), k)
                if cle not in val:
                    val[cle] = (len(val) * 0.6180339 + 0.1) % 1.0
                q = [((u + 0.0) * N, (w + 0.0) * N) for u, w in tri]
                d.polygon(q, fill=0.04 + 0.92 * val[cle])
                da.line(q + [q[0]], fill=255, width=int(1.7 * S))
    num = np.asarray(im)[N // 2:N // 2 + N, N // 2:N // 2 + N]
    lig = np.asarray(ar)[N // 2:N // 2 + N, N // 2:N // 2 + N] > 127
    # sans mélange de deux numéros : un texel = le pixel du milieu
    return num.reshape(T, S, T, S)[:, S // 2, :, S // 2] * 255, trait(lig)


# ------------------------------------------------------------------------------------------------ coulures, oeil
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def coulures():
    """10 : liquide épais qui déborde du haut et coule en gouttes lourdes (se répète en x)."""
    x, y = grille()
    d = y - (0.135 + 0.030 * np.sin(x * TAU * 2 + 0.6) + 0.018 * np.sin(x * TAU * 5 + 2.0))
    for cx, lo, r in ((0.045, 0.52, 0.021), (0.135, 0.30, 0.017), (0.225, 0.90, 0.034), (0.330, 0.42, 0.019), (0.405, 0.67, 0.026),
                      (0.500, 0.27, 0.016), (0.585, 0.965, 0.038), (0.690, 0.55, 0.022), (0.765, 0.35, 0.018), (0.850, 0.76, 0.030), (0.945, 0.24, 0.016)):
        X = (x - cx + 0.5) % 1 - 0.5
        v = np.clip(y / lo, 0, 1)
        X = X - 0.006 * np.sin(y * 13 + cx * 40)
        fil = np.abs(X) - r * (0.50 + 0.22 * (1 - v) ** 2)                      # filet
        fil = np.maximum(fil, y - lo)
        gout = np.hypot(X, (y - lo + r * 1.2) * np.where(y > lo - r * 1.2, 1.0, 0.62)) - r * 1.22      # goutte au bout
        d = smin(d, smin(fil, gout, 0.020), 0.038)
    # gouttes détachées
    for cx, cy, r in ((0.135, 0.405, 0.013), (0.405, 0.765, 0.013), (0.765, 0.455, 0.014), (0.045, 0.615, 0.011), (0.945, 0.335, 0.011)):
        X = (x - cx + 0.5) % 1 - 0.5
        d = np.minimum(d, np.hypot(X, (y - cy) * np.where(y > cy, 1.0, 0.60)) - r)
    return champ(-d * T)


def oeil():
    """11 : oeil de reptile. Au-dessus de 128 : l'iris (lumière) ; en dessous : distance aux paupières (128 au bord, 0 à 0,21 case)."""
    x, y = grille()
    X, Y = x - 0.5, 0.5 - y
    c, s = np.cos(0.16), np.sin(0.16)
    X, Y = X * c + Y * s, -X * s + Y * c
    u = np.clip(np.abs(X) / 0.445, 0, 1)
    hau, bas = 0.262 * (1 - u ** 2.1) ** 0.92, -0.205 * (1 - u ** 2.0) ** 0.95
    e = np.minimum(hau - Y, Y - bas) * 0.90
    e = np.where(np.abs(X) > 0.445, -np.hypot(np.abs(X) - 0.445, Y), e)
    r, a = np.hypot(X, Y * 0.96), np.arctan2(Y, X)
    g = np.random.default_rng(4)
    fib = np.zeros_like(r)
    for k in (37, 61, 97, 143):
        fib += np.sin(a * k + g.random() * TAU + 3.0 * np.sin(a * 5 + k) + r * 26 * (g.random() - 0.5)) / 4
    R = 0.262
    pup = 0.034 * np.maximum(1 - (np.abs(Y) / 0.235) ** 1.9, 0)
    dp = np.abs(X) - pup
    ir = 0.98 - 0.72 * (r / R) ** 1.25 + 0.17 * fib * lisse(0.02, 0.10, r)
    ir += 0.30 * np.exp(-((r - 0.155) / 0.018) ** 2) * (0.5 + 0.5 * fib)
    ir *= lisse(0.0, 0.012, dp) * (0.25 + 0.75 * lisse(1.02, 0.86, r / R))
    ir *= 0.45 + 0.55 * lisse(0.0, 0.085, hau - Y)                              # ombre de la paupière
    ir = np.where(r > R, 0.035 + 0.05 * lisse(0, 0.05, e), ir)
    ir += 0.9 * np.exp(-(((X + 0.080) / 0.026) ** 2 + ((Y - 0.105) / 0.020) ** 2) ** 2)     # reflet
    return moyenne(np.where(e > 0, 130 + 125 * np.clip(ir, 0, 1), np.clip(128 + e * 610, 0, 127)))


# ------------------------------------------------------------------------------------------------ circuit, puce, décor de nuit
def circuit():
    """12 : pistes à 45 degrés en nappes parallèles, pastilles aux bouts (se répète)."""
    n = 20
    g = np.random.default_rng(38)
    pris = np.zeros((n, n), bool)
    D8 = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    traces = []
    im = Image.new("L", (3 * N, 3 * N), 0)
    d = ImageDraw.Draw(im)
    c = N / n

    def libre(i, j, a, b):
        if pris[j % n, i % n]:
            return False
        if a and b:                                  # une diagonale ne coupe pas une autre diagonale
            if pris[j % n, (i - a) % n] and pris[(j - b) % n, i % n]:
                return False
        return True

    for essai in range(900):
        i, j = int(g.integers(n)), int(g.integers(n))
        k = int(g.choice([0, 0, 0, 4, 4, 2, 6]))
        if pris[j, i]:
            continue
        nap = int(g.integers(1, 5))                  # nappe de pistes parallèles
        for m in range(nap):
            a, b = D8[(k + 2) % 8]
            x, y = i + a * m, j + b * m
            if pris[y % n, x % n]:
                break
            tr, kk = [(x, y)], k
            pris[y % n, x % n] = True
            lon = int(g.integers(5, 15))
            vir = int(g.integers(2, 6))
            sens = 1 if (essai % 2) else -1
            for p in range(lon):
                if p == vir + m * (1 if sens > 0 else 0):
                    kk = (kk + sens) % 8
                if p == vir + 3 + (nap - m if sens < 0 else m):
                    kk = (kk - sens) % 8
                a, b = D8[kk]
                if not libre(x + a, y + b, a, b):
                    break
                x, y = x + a, y + b
                pris[y % n, x % n] = True
                tr.append((x, y))
            if len(tr) >= 3:
                traces.append(tr)
    for dx in (-1, 0, 1, 2, 3):
        for dy in (-1, 0, 1, 2, 3):
            f = lambda q: ((q[0] + 0.5) * c + dx * N, (q[1] + 0.5) * c + dy * N)
            for tr in traces:
                q = [f(z) for z in tr]
                d.line(q, fill=255, width=int(3.0 * S), joint="curve")
                for z in (q[0], q[-1]):
                    R = 4.3 * S
                    d.ellipse([z[0] - R, z[1] - R, z[0] + R, z[1] + R], fill=255)
            for tr in traces:
                for z in (f(tr[0]), f(tr[-1])):
                    R = 1.7 * S
                    d.ellipse([z[0] - R, z[1] - R, z[0] + R, z[1] + R], fill=0)
    return trait(np.asarray(im)[N:2 * N, N:2 * N] > 127)


def puce():
    """13 : le processeur : boîtier à coins coupés, coeur, pattes et nappes qui partent à 45 degrés."""
    im = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(im)
    C, u = N / 2, N / 64
    # pattes et pistes
    for k in range(9):
        o = (k - 4) * 2.35
        for (ax, ay) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            f = lambda l, t: (C + (ax * l - ay * t) * u, C + (ay * l + ax * t) * u)
            ecart = np.sign(o) * (abs(o) * 0.62)
            p1, p2, p3, p4 = f(12.5, o), f(16.0 + (4 - abs(k - 4)) * 1.35, o), f(16.0 + (4 - abs(k - 4)) * 1.35 + abs(ecart), o + ecart), f(31.0 - (k % 3) * 1.9, o + ecart)
            d.line([p1, p2, p3, p4], fill=255, width=int(0.80 * u), joint="curve")
            q = 1.05 * u
            d.ellipse([p4[0] - q, p4[1] - q, p4[0] + q, p4[1] + q], fill=255)
            q = 0.42 * u
            d.ellipse([p4[0] - q, p4[1] - q, p4[0] + q, p4[1] + q], fill=0)
    b = 11.4
    d.polygon([(C + a * u, C + c_ * u) for a, c_ in ((-b + 2, -b), (b, -b), (b, b), (-b, b), (-b, -b + 2))], fill=0)
    for a, f in ((10.6, 255), (9.7, 0), (6.6, 255), (5.9, 0)):
        k = 1.8 if a > 9 else 1.0
        d.polygon([(C + p * u, C + q * u) for p, q in ((-a + k, -a), (a, -a), (a, a), (-a, a), (-a, -a + k))], fill=f)
    # emblème du coeur : losange et croix fine (signe inventé)
    d.polygon([(C, C - 3.9 * u), (C + 3.9 * u, C), (C, C + 3.9 * u), (C - 3.9 * u, C)], fill=255)
    d.polygon([(C, C - 2.6 * u), (C + 2.6 * u, C), (C, C + 2.6 * u), (C - 2.6 * u, C)], fill=0)
    d.polygon([(C, C - 1.5 * u), (C + 1.5 * u, C), (C, C + 1.5 * u), (C - 1.5 * u, C)], fill=255)
    for sx in (-1, 1):
        for sy in (-1, 1):
            q = 0.62 * u
            d.ellipse([C + sx * 8.1 * u - q, C + sy * 8.1 * u - q, C + sx * 8.1 * u + q, C + sy * 8.1 * u + q], fill=255)
    return trait(np.asarray(im) > 127, False, False)


def palmiers():
    """14 : silhouettes : deux palmiers penchés (haut de la case), crête de montagnes (se répète en x, bas de la case)."""
    im = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(im)

    def palmier(bx, by, tx, ty, t):
        # tronc courbé, effilé, annelé
        q = []
        for k in range(41):
            v = k / 40
            cx = bx + (tx - bx) * v ** 1.7
            cy = by + (ty - by) * v
            w = t * (0.075 - 0.040 * v) * (1 + 0.16 * ((k % 4) == 0)) + (0.05 * t if k == 0 else 0)
            q.append((cx, cy, w))
        d.polygon([((x - w) * N, y * N) for x, y, w in q] + [((x + w) * N, y * N) for x, y, w in reversed(q)], fill=255)
        # palmes : nervure en arc, folioles pendantes
        for a, l in ((2.95, 1.0), (2.45, 0.96), (1.95, 0.78), (1.35, 0.78), (0.80, 0.94), (0.25, 1.02), (-0.18, 0.86), (3.36, 0.84)):
            ne = []
            for k in range(33):
                v = k / 32
                x = tx + np.cos(a) * l * t * v
                y = ty - np.sin(a) * l * t * v * 0.80 + 0.66 * t * v ** 2.1
                ne.append((x, y))
            for k in range(32):
                (x0, y0), (x1, y1) = ne[k], ne[k + 1]
                d.line([(x0 * N, y0 * N), (x1 * N, y1 * N)], fill=255, width=int(max(2, 0.026 * t * N * (1 - k / 36))))
                if k > 2:
                    v = k / 32
                    lo = 0.24 * t * np.sin(np.pi * min(1, v * 0.80 + 0.12)) ** 0.7
                    dx, dy = x1 - x0, y1 - y0
                    n_ = np.hypot(dx, dy)
                    for co in (-1, 1) if k % 2 else ():
                        ex, ey = x0 + dx / n_ * lo * 0.55 + co * -dy / n_ * lo * 0.42, y0 + dy / n_ * lo * 0.55 + co * dx / n_ * lo * 0.42 + lo * 0.50
                        e = 0.021 * t
                        d.polygon([((x0 - dx / n_ * e) * N, (y0 - dy / n_ * e) * N), (ex * N, ey * N), ((x0 + dx / n_ * e) * N, (y0 + dy / n_ * e) * N)], fill=255)

    palmier(0.16, 0.74, 0.30, 0.235, 0.265)
    palmier(0.90, 0.74, 0.755, 0.345, 0.205)
    im = np.asarray(im).copy() > 127
    x, y = grille()
    h = np.array([0.885, 0.815, 0.870, 0.795, 0.850, 0.905, 0.835, 0.875, 0.805, 0.860])
    k = x * len(h)
    i = np.floor(k).astype(int)
    f = k - i
    crete = h[i % len(h)] * (1 - f) + h[(i + 1) % len(h)] * f
    im |= (y > crete)
    return trait(im, True, False)


CASES = [((0, 1), plumes), ((2,), plumes_feu), ((3,), tete_phenix), ((4, 5), meduse), ((6, 7), glace), ((8, 9), prisme), ((10,), coulures), ((11,), oeil),
         ((12,), circuit), ((13,), puce), ((14,), palmiers), ((15,), ecailles)]


def main():
    p = np.zeros((4 * T, 4 * T), np.uint8)
    for nums, f in CASES:
        r = f()
        for n, a in zip(nums, r if isinstance(r, tuple) else (r,)):
            p[n // 4 * T:n // 4 * T + T, n % 4 * T:n % 4 * T + T] = np.clip(np.rint(a), 0, 255).astype(np.uint8)
    Image.fromarray(p, "L").save(sys.argv[1] if len(sys.argv) > 1 else "motifs.png", optimize=True)


if __name__ == "__main__":
    main()
