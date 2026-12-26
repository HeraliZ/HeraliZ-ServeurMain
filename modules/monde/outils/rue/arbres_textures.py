"""Images des arbres, dessinées par le programme : demi-branches de conifères, bouquets de feuilles, flèche, écorces.

Entre les feuilles, l'opacité n'est pas nulle mais faible (sous le seuil de 0,5) : de près c'est un trou, de loin les petites versions de l'image (mipmaps)
gardent un feuillage plein au lieu de le trouer ou de le faire scintiller."""
import math

import numpy as np

from palmes_textures import bruit

SUR = 4


class Dessin:
    """Toile fine (SUR fois la taille finale) où l'on pose des feuilles et des aiguilles ; la plus haute gagne."""

    def __init__(self, L, H):
        self.L, self.H = L, H
        self.c = np.zeros((H * SUR, L * SUR, 3))
        self.z = np.full((H * SUR, L * SUR), -9.0)

    def forme(self, x, y, angle, long, large, couleur, z, pli=0.35, bout=None, base=0.75, pointe=0.8, rond=0.45):
        """Feuille ou aiguille : part de (x, y) (points finals) dans la direction angle ; large au milieu, pointue ; pli : versants clair et sombre."""
        s = SUR
        ca, sa = math.cos(angle), math.sin(angle)
        x1, y1 = x + ca * long, y + sa * long
        m = large * 0.6 + 1
        i0, i1 = int(max(0, (min(x, x1) - m) * s)), int(min(self.L * s, (max(x, x1) + m) * s + 1))
        j0, j1 = int(max(0, (min(y, y1) - m) * s)), int(min(self.H * s, (max(y, y1) + m) * s + 1))
        if i1 <= i0 or j1 <= j0:
            return
        X, Y = np.meshgrid((np.arange(i0, i1) + 0.5) / s - x, (np.arange(j0, j1) + 0.5) / s - y)
        a, b = (X * ca + Y * sa) / long, -X * sa + Y * ca
        w = 0.5 * large * np.where(a < rond, np.sqrt(np.clip(a / rond, 0, 1)), np.clip((1 - a) / (1 - rond), 0, 1) ** pointe)
        d = np.abs(b) / np.maximum(w, 1e-3)
        v = (a > 0) & (a < 1) & (d < 1) & (z > self.z[j0:j1, i0:i1])
        if not v.any():
            return
        c = np.asarray(couleur, float) * (base + (1.12 - base) * a)[..., None]
        c = c * np.where(b > 0, 1 - pli * 0.55, 1 + pli * 0.35)[..., None] * (1 - 0.30 * d ** 3)[..., None]
        if bout is not None:
            t = np.clip((a - 0.6) / 0.4, 0, 1)[..., None]
            c = c + (np.asarray(bout, float) - c) * t * 0.8
        self.c[j0:j1, i0:i1][v] = c[v]
        self.z[j0:j1, i0:i1][v] = z

    def boule(self, x, y, q, couleur, z):
        s = SUR
        i0, i1, j0, j1 = int(max(0, (x - q) * s)), int(min(self.L * s, (x + q) * s + 1)), int(max(0, (y - q) * s)), int(min(self.H * s, (y + q) * s + 1))
        X, Y = np.meshgrid(((np.arange(i0, i1) + 0.5) / s - x) / q, ((np.arange(j0, j1) + 0.5) / s - y) / q)
        v = X * X + Y * Y < 1
        k = 0.62 + 0.50 * np.clip(-0.5 * X - 0.7 * Y + 0.45, 0, 1)
        self.c[j0:j1, i0:i1][v] = (np.asarray(couleur, float) * k[..., None] + 0.35 * np.clip(1 - np.hypot(X + 0.35, Y + 0.4) / 0.28, 0, 1)[..., None])[v]
        self.z[j0:j1, i0:i1][v] = z

    def tige(self, points, r0, r1, couleur, z):
        n = max(1, len(points) - 1)
        for k, ((x0, y0), (x1, y1)) in enumerate(zip(points, points[1:])):
            a, b = r0 + (r1 - r0) * k / n, r0 + (r1 - r0) * (k + 1) / n
            s = SUR
            m = max(a, b) + 1
            i0, i1 = int(max(0, (min(x0, x1) - m) * s)), int(min(self.L * s, (max(x0, x1) + m) * s + 1))
            j0, j1 = int(max(0, (min(y0, y1) - m) * s)), int(min(self.H * s, (max(y0, y1) + m) * s + 1))
            if i1 <= i0 or j1 <= j0:
                continue
            X, Y = np.meshgrid((np.arange(i0, i1) + 0.5) / s, (np.arange(j0, j1) + 0.5) / s)
            l2 = max((x1 - x0) ** 2 + (y1 - y0) ** 2, 1e-6)
            t = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / l2, 0, 1)
            d = np.hypot(X - x0 - t * (x1 - x0), Y - y0 - t * (y1 - y0)) / (a + (b - a) * t)
            v = (d < 1) & (z > self.z[j0:j1, i0:i1])
            self.c[j0:j1, i0:i1][v] = (np.asarray(couleur, float) * (1.1 - 0.5 * d ** 2)[..., None])[v]
            self.z[j0:j1, i0:i1][v] = z

    def finir(self, seuil=0.42, trou=None, fond=(0.1, 0.15, 0.06)):
        """(H, L, 4) ; trou(X, Y) : opacité des points vides (0..0,49), pour un jeu qui coupe à 0,5 ; la planche les vide (voir geo.Planche.poser)."""
        s, H, L = SUR, self.H, self.L
        p = (self.z > -8).reshape(H, s, L, s)
        cov = p.mean((1, 3))
        som = (self.c * (self.z > -8)[..., None]).reshape(H, s, L, s, 3).sum((1, 3))
        rgb = som / np.maximum(p.sum((1, 3)), 1)[..., None]
        plein = cov >= seuil
        X, Y = np.meshgrid(np.arange(L) + 0.5, np.arange(H) + 0.5)
        al = np.where(plein, 1.0, 0.0 if trou is None else np.clip(trou(X, Y), 0, 0.49))
        rgb = np.where(plein[..., None], rgb, np.asarray(fond, float))
        return np.dstack([np.clip(rgb, 0, 1), al])


# ------------------------------------------------------------------------------------------------ conifères
def _brin(D, r, x, y, a, l, ton, z, C, aiguille, courbe=0.0, taille=1.0, epais=1.35, pas=1.15, jeune=0.30, teinte=1.0):
    """Un rameau garni d'aiguilles des deux côtés, bien séparées, plus claires au bout (pousses de l'année) ; C : (sombre, moyen, clair)."""
    s = 0.0
    while s < l:
        t = s / l
        b = a + courbe * t
        for c in (-1, 1):
            q = r.uniform(*aiguille) * (1.0 - 0.42 * t * t) * taille
            k = float(np.clip(ton + 0.24 * t + jeune * max(0, t - 0.62) / 0.38 + r.normal(0, 0.08), 0, 1))
            col = C[0] + (C[1] - C[0]) * min(1, k * 2) if k < 0.5 else C[1] + (C[2] - C[1]) * (k - 0.5) * 2
            D.forme(x, y, b + c * r.uniform(0.50, 0.86) * (1 - 0.35 * t), q, epais, col * teinte, z + 0.05 * t + r.uniform(0, 0.04), pli=0.16, base=0.74, rond=0.3, pointe=0.7)
        x, y, s = x + math.cos(b) * pas, y + math.sin(b) * pas, s + pas
    q = min(aiguille[1], 5.5) * taille
    D.forme(x - math.cos(b) * 1.0, y - math.sin(b) * 1.0, b, q, epais, C[2] * teinte, z + 0.1, pli=0.1, base=0.9)


def _neiger(D, r, neige):
    H, L = D.z.shape
    n = bruit(r, (H, L), (3.0 * SUR, 5.0 * SUR)) * 0.6 + bruit(r, (H, L), (1.3 * SUR, 1.9 * SUR)) * 0.4
    yy = (np.arange(H) + 0.5)[:, None] / H
    m = (D.z > -8) & (n > 0.62 - 0.34 * neige + 0.30 * yy)
    D.c[m] = (np.array([0.93, 0.955, 1.0]) * (0.86 + 0.16 * n)[..., None])[m]


CREUX = 0.60                                                          # place du creux entre deux branches, en fraction de la longueur


def branche(L, H, g, clair, moyen, sombre, bois=(0.36, 0.265, 0.19), pas=9.0, aiguille=(4.6, 6.6), neige=None, angle=(54, 33)):
    """Branche entière de conifère vue de dessus, tronc à gauche, pointe à droite. Des rameaux distincts, un long, un court, chacun d'une teinte un peu différente, garnis
    d'aiguilles et clairs au bout : le bord est profondément découpé, jamais une ligne droite ; près de l'arête, de petits rameaux sombres bouchent les trous."""
    r = np.random.default_rng(g)
    D = Dessin(L, H)
    C = [np.array(k, float) for k in (sombre, moyen, clair)]
    c0 = H / 2
    for c in (-1, 1):
        x, k = L * 0.02 + (0 if c > 0 else pas / 2), 0
        while x < L - 6:
            t = x / L
            a = math.radians(angle[0] + (angle[1] - angle[0]) * t + r.normal(0, 4.0))
            ca, sa = math.cos(a), math.sin(a)
            bord = (L - x) * (H / 2) / (sa * L * (1 - CREUX) + ca * H / 2)              # du rameau au bord du cerf-volant
            l = min(bord * (r.uniform(0.90, 1.0) if k % 2 == 0 else r.uniform(0.58, 0.80)), (H / 2 + 6) / sa) - 2.5
            tei = np.array([1.0, 1.0, 1.0]) + r.normal(0, 1, 3) * (0.07, 0.03, 0.06)
            z, ton = (k % 2) * -0.35 + r.uniform(0, 0.25), 0.16 + 0.20 * t + r.normal(0, 0.05)
            if l > 3:
                for d in np.arange(0.10, 0.80 if l > 12 else 0.4, 7.0 / max(l, 12)):      # petits rameaux de côté, plus sombres : ils remplissent près de l'arête
                    for q in (-1, 1):
                        m = min(9.5, l * 0.30) * (1.0 - 0.75 * d)
                        if m > 2.2:
                            _brin(D, r, x + ca * l * d, c0 + c * sa * l * d, c * (a + q * r.uniform(0.55, 0.85)), m, ton - 0.10, z - 0.6, C, aiguille, taille=0.80, jeune=0.10, teinte=tei * 0.90)
                _brin(D, r, x, c0, c * a, l, ton, z, C, aiguille, courbe=-c * r.uniform(0.05, 0.26), teinte=tei)
                D.tige([(x, c0), (x + ca * l * 0.55, c0 + c * sa * l * 0.55)], 0.55, 0.25, bois, z + 0.12)
            x += pas * r.uniform(0.86, 1.14) * (1 - 0.30 * t)
            k += 1
    _brin(D, r, 0, c0, 0.0, L - 6.5, 0.40, 3.0, C, aiguille, taille=0.85)
    D.tige([(0, c0), (L * 0.80, c0)], 1.5, 0.5, bois, 5)
    if neige:
        _neiger(D, r, neige)
    def trou(X, Y):
        e = np.where(X < CREUX * L, H / 2, (L - X) / (1 - CREUX) / L * H / 2)
        v = np.abs(Y - c0) / np.maximum(e, 1)
        return np.where(v < 0.66, 0.47, np.where(v < 0.97, 0.47 - 0.95 * (v - 0.66), 0))
    return D.finir(seuil=0.40, trou=trou, fond=C[0] * 0.55)


def fleche(L, H, g, clair, moyen, sombre, aiguille=(3.2, 4.4), neige=None):
    """La pointe d'un conifère : une tige droite, rameaux courts vers le haut, qui raccourcissent."""
    r = np.random.default_rng(g)
    D = Dessin(L, H)
    T = [np.array(k, float) for k in (sombre, moyen, clair)]
    cx, y = L / 2, H - 1.0
    while y > H * 0.22:
        t = 1 - y / H
        l = (L / 2 - 1.5) * (1 - t) ** 0.85 * r.uniform(0.85, 1.05) + 1.5
        for c in (-1, 1):
            _brin(D, r, cx, y, -math.pi / 2 + c * r.uniform(0.80, 1.05), l, 0.25 + 0.2 * t, r.uniform(0, 0.5), T, aiguille)
        y -= 4.6
    _brin(D, r, cx, H - 1, -math.pi / 2, H - 2.5, 0.42, 2, T, aiguille)
    if neige:
        _neiger(D, r, neige)
    return D.finir(trou=lambda X, Y: 0.40 * (np.abs(X - cx) < (L / 2 - 1) * (Y / H) ** 0.85), fond=T[0] * 0.62)


# ------------------------------------------------------------------------------------------------ feuillus
def _contour(N, r, creux=0.15):
    """Contour d'une masse de feuilles : ni rond ni carré, des avancées et des creux inégaux (bord(angle) en points)."""
    ph, am = r.uniform(0, 2 * math.pi, 5), r.uniform(0.7, 1.0, 5)
    n = np.array([3, 5, 7, 11, 16])
    p = np.array([0.34, 0.36, 0.28, 0.20, 0.12]) * creux * am

    def bord(a):
        a = np.asarray(a, float)
        carre = (np.abs(np.cos(a)) ** 2.8 + np.abs(np.sin(a)) ** 2.8) ** (-1 / 2.8)
        return (N / 2 - 1.0) * np.minimum(1.0 / np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a))), carre * (1.03 - 0.75 * p.sum() + (p * np.sin(n * a[..., None] + ph)).sum(-1)))
    return bord


def bouquet(N, g, clair, moyen, sombre, bois=(0.33, 0.25, 0.18), feuille=(7.0, 9.0), large=0.62, nb=150, bout=None, rond=0.45, creux=0.15, chaud=None, part_chaude=0.0, fruits=0, neige=None, demi=None):
    """Masse de feuilles : contour irrégulier, feuilles du bord tournées vers dehors ; plus claires en haut du paquet. demi : ne garde que le haut, sur tant de points,
    et des feuilles entières : le bas est découpé comme le reste (cartes dressées des touffes)."""
    r = np.random.default_rng(g)
    D = Dessin(N, N)
    clair, moyen, sombre = (np.array(k, float) for k in (clair, moyen, sombre))
    c = N / 2
    bord = _contour(N, r, creux)
    for i in range(7):                                                      # brindilles qui partent du centre
        a = 2 * math.pi * i / 7 + r.normal(0, 0.2)
        l = float(bord(a)) * 0.78
        if demi and c + math.sin(a) * l > demi - 3:
            continue
        D.tige([(c, c), (c + math.cos(a + 0.12) * l * 0.5, c + math.sin(a + 0.12) * l * 0.5), (c + math.cos(a) * l, c + math.sin(a) * l)], 1.1, 0.4, bois, 0.0)
    lot = []
    for i in range(int(nb)):                                               # paquets de 3 à 5 feuilles, bien répartis (spirale)
        k = math.sqrt((i + 0.5) / nb)
        a = i * 2.399963 + r.normal(0, 0.12)
        R = k * (float(bord(a)) - feuille[1] * 0.42)
        x, y = c + math.cos(a) * R, c + math.sin(a) * R
        h, m, b0 = r.random(), int(r.integers(3, 6)), r.uniform(0, 2 * math.pi)
        for j in range(m):
            b = a + r.normal(0, 0.95) if k > 0.72 else b0 + 2 * math.pi * j / m + r.normal(0, 0.3)
            lo = r.uniform(*feuille) * (0.92 if k > 0.72 else 1.0)
            t = float(np.clip(0.42 + 0.30 * (h - 0.5) + 0.22 * (1 - y / N * 2) + r.normal(0, 0.10), 0, 1))
            col = sombre + (moyen - sombre) * min(1, t * 2) if t < 0.5 else moyen + (clair - moyen) * (t - 0.5) * 2
            if chaud is not None and r.random() < part_chaude:
                col = np.array(chaud, float) * r.uniform(0.85, 1.1)
            lot.append((h * 0.8 + 0.4 * r.random(), x - math.cos(b) * lo * 0.35, y - math.sin(b) * lo * 0.35, b, lo, lo * large, col))
    lot.sort(key=lambda q: q[0])
    for z, x, y, b, lo, la, col in lot:
        if demi and max(y, y + math.sin(b) * lo) + 0.3 * la > demi - 0.6:
            continue
        D.forme(x, y, b, lo, la, col * (0.80 + 0.26 * z), 1 + z, pli=0.42, bout=bout, base=0.78, pointe=0.75, rond=rond)

    for i in range(fruits):                                                 # pommes : petites boules rouges et jaunes, un reflet
        k, a = 0.80 * math.sqrt((i + 0.6) / fruits), i * 2.399963 + 1.0
        x, y, q = c + math.cos(a) * k * N / 2 * 0.86, c + math.sin(a) * k * N / 2 * 0.86, r.uniform(3.0, 3.9)
        D.boule(x, y, q, np.array([0.80, 0.16, 0.10]) * (1 - (m := r.random() * 0.45)) + np.array([0.86, 0.66, 0.18]) * m, 4.0)

    if neige:
        _neiger(D, r, neige)

    def trou(X, Y):
        return np.where(np.hypot(X - c, Y - c) < 0.97 * bord(np.arctan2(Y - c, X - c)), 0.47, 0)
    return D.finir(seuil=0.40, trou=trou, fond=sombre * 0.60)[:demi]


# ------------------------------------------------------------------------------------------------ écorces
def ecorce(L, H, g, ton, creux, clair, cretes=7, long=22, ecailles=0.0, mousse=0.0):
    """Écorce crevassée qui se répète à gauche-droite et haut-bas ; cretes : bourrelets sur la largeur ; ecailles : plaques (pin, épicéa)."""
    r = np.random.default_rng(g)

    def tour(pas_y, pas_x):
        ny, nx = max(2, int(round(H / pas_y))), max(2, int(round(L / pas_x)))
        q = r.random((ny, nx))
        y, x = (np.arange(H) + 0.5) / H * ny, (np.arange(L) + 0.5) / L * nx
        i, j = np.floor(y).astype(int), np.floor(x).astype(int)
        f, k = y - i, x - j
        f, k = (f * f * (3 - 2 * f))[:, None], (k * k * (3 - 2 * k))[None]
        a = q[i % ny][:, j % nx] * (1 - k) + q[i % ny][:, (j + 1) % nx] * k
        b = q[(i + 1) % ny][:, j % nx] * (1 - k) + q[(i + 1) % ny][:, (j + 1) % nx] * k
        return a * (1 - f) + b * f
    onde = (tour(long * 1.4, L / 3) - 0.5) * 1.0 + (tour(long * 0.45, L / 9) - 0.5) * 0.55
    x = (np.arange(L) + 0.5)[None] / L
    s = np.abs(np.sin(math.pi * (cretes * x + onde))) ** 0.7 * (0.66 + 0.55 * tour(long, L / cretes))   # 0 dans les crevasses
    casse = np.clip((tour(4.5, L / cretes / 1.3) - 0.70) / 0.10, 0, 1)     # crevasses en travers : bourrelets coupés en plaques
    s = s * (1 - 0.62 * casse)
    fil = tour(7, 1.2)
    if ecailles:
        q = tour(5.5, 4.5) * 0.6 + tour(2.6, 2.4) * 0.4
        s = s * (1 - ecailles) + np.clip((q - 0.25) * 1.7, 0, 1) * ecailles
    v = np.clip(s * 0.80 + 0.30 * fil - 0.08, 0, 1)[..., None]
    ton, creux, clair = (np.array(k, float) for k in (ton, creux, clair))
    c = np.where(v < 0.55, creux + (ton - creux) * v / 0.55, ton + (clair - ton) * (v - 0.55) / 0.45)
    if mousse:
        m = np.clip((tour(16, 14) * 0.6 + tour(5, 5) * 0.4 - (0.72 - 0.35 * mousse)) / 0.08, 0, 1)[..., None]
        c = c + (np.array([0.36, 0.42, 0.20]) * (0.6 + 0.7 * fil[..., None]) - c) * m * 0.75
    return np.dstack([np.clip(c, 0, 1), np.ones((H, L))])


def ecorce_bouleau(L, H, g):
    """Écorce blanche : fines lignes en travers, cicatrices noires en losange, un peu de gris ; se répète dans les deux sens."""
    r = np.random.default_rng(g)
    y, x = np.mgrid[0:H, 0:L] + 0.5
    c = np.ones((H, L)) * 0.90
    for _ in range(46):                                                  # lignes horizontales fines (lenticelles)
        cy, cx, l, e = r.uniform(0, H), r.uniform(0, L), r.uniform(3, 13), r.uniform(0.4, 0.8)
        dx, dy = (x - cx + L / 2) % L - L / 2, (y - cy + H / 2) % H - H / 2
        c -= r.uniform(0.10, 0.34) * np.exp(-(dy / e) ** 2) * (np.abs(dx) < l / 2)
    for _ in range(7):                                                   # cicatrices de branches
        cy, cx, l, h = r.uniform(0, H), r.uniform(0, L), r.uniform(7, 15), r.uniform(2.2, 5.0)
        dx, dy = (x - cx + L / 2) % L - L / 2, (y - cy + H / 2) % H - H / 2
        d = np.abs(dx) / (l / 2) + np.abs(dy + 0.10 * np.abs(dx)) / (h / 2)
        c = np.where(d < 1, 0.16 + 0.10 * r.random((H, L)), np.where(d < 1.35, c * 0.72, c))
    grain = r.random((H, L)) * 0.07 - 0.035
    c = np.clip(c + grain, 0.08, 1)
    col = np.array([0.93, 0.92, 0.87]) * c[..., None]
    col[..., 2] *= 0.97 + 0.03 * c
    return np.dstack([np.clip(col, 0, 1), np.ones((H, L))])


def aiguilles(N, g, clair, moyen, sombre, nb=58, long=(9.5, 13.0), demi=None):
    """Masse de pin : houppes d'aiguilles bien séparées, en étoile au bout de leur rameau, sombres au cœur et claires au bout ; contour irrégulier."""
    r = np.random.default_rng(g)
    D = Dessin(N, N)
    clair, moyen, sombre = (np.array(k, float) for k in (clair, moyen, sombre))
    c, bord, lot = N / 2, _contour(N, r, 0.17), []
    for i in range(nb):
        k = math.sqrt((i + 0.5) / nb)
        a = i * 2.399963 + r.normal(0, 0.16)
        R = k * max(4.0, float(bord(a)) - long[1] * 0.74) * r.uniform(0.94, 1.02)
        lot.append((r.random() * 0.75 + 0.25 * k, c + math.cos(a) * R, c + math.sin(a) * R, a, k))
    for z, x, y, a, k in sorted(lot):
        D.tige([(x - math.cos(a) * 9, y - math.sin(a) * 9), (x, y)], 0.8, 0.6, (0.46, 0.31, 0.20), z - 0.05)
        ton, tei = float(np.clip(0.26 + 0.34 * z + 0.12 * (1 - y / N * 2) + r.normal(0, 0.05), 0, 1)), 1 + r.normal(0, 1, 3) * (0.06, 0.03, 0.06)
        for couche, (n, f, plus) in enumerate(((22, 1.0, -0.10), (15, 0.66, 0.14))):      # longues aiguilles dessous, courtes et claires dessus
            for j in range(n):
                b = 2 * math.pi * (j + 0.5 * couche) / n + r.normal(0, 0.10)
                if demi and max(y, y + math.sin(b) * long[1] * f) > demi - 1.0:
                    continue
                t = float(np.clip(ton + plus + r.normal(0, 0.08), 0, 1))
                col = sombre + (moyen - sombre) * min(1, t * 2) if t < 0.5 else moyen + (clair - moyen) * (t - 0.5) * 2
                D.forme(x, y, b, r.uniform(*long) * f * (0.84 + 0.24 * math.cos(b - a) * k), 1.45, col * tei, 1 + z + 0.02 * couche + r.uniform(0, 0.015), pli=0.10, base=0.52, bout=np.minimum(clair * 1.06, 1), rond=0.35,
                        pointe=0.6)
    return D.finir(seuil=0.40, trou=lambda X, Y: np.where(np.hypot(X - c, Y - c) < 0.90 * bord(np.arctan2(Y - c, X - c)), 0.47, 0), fond=sombre * 0.55)[:demi]


def rideau(L, H, g, clair, moyen, sombre, brins=11):
    """Rameaux de saule qui pendent : longues tiges fines garnies de feuilles étroites, longueurs inégales."""
    r = np.random.default_rng(g)
    D = Dessin(L, H)
    clair, moyen, sombre = (np.array(k, float) for k in (clair, moyen, sombre))
    xs = np.linspace(4, L - 4, brins) + r.uniform(-1.5, 1.5, brins)
    for i in r.permutation(brins):
        x, y, a = xs[i], 0.0, math.pi / 2 + r.normal(0, 0.05)
        fin = H * r.uniform(0.62, 0.99) * (1 - 0.18 * abs(xs[i] - L / 2) / (L / 2))
        z, ton, pts = r.random(), r.uniform(0.32, 0.55), [(x, y)]
        while y < fin:
            a += r.normal(0, 0.05) + 0.12 * (math.pi / 2 - a)
            x, y = x + math.cos(a) * 1.9, y + math.sin(a) * 1.9
            pts.append((x, y))
            for c in (-1, 1):
                t = float(np.clip(ton + 0.22 * y / H + r.normal(0, 0.10), 0, 1))
                col = sombre + (moyen - sombre) * min(1, t * 2) if t < 0.5 else moyen + (clair - moyen) * (t - 0.5) * 2
                D.forme(x, y, a + c * r.uniform(0.25, 0.62), r.uniform(6.5, 9.5) * (1 - 0.35 * y / H), 2.1, col, z + r.uniform(0, 0.02), pli=0.25, base=0.80, rond=0.35)
        D.tige(pts[::4], 0.55, 0.3, (0.50, 0.44, 0.24), z + 0.03)
    return D.finir(seuil=0.40, trou=lambda X, Y: 0.40 * (Y < H * 0.80), fond=sombre * 0.62)


def trou(L, H, g):
    """Creux d'un vieux tronc : bourrelet d'écorce clair autour d'un fond noir ; contour découpé."""
    r = np.random.default_rng(g)
    s = SUR
    y, x = (np.mgrid[0:H * s, 0:L * s] + 0.5) / s
    b = bruit(r, (H * s, L * s), (6 * s, 4 * s)) * 0.24
    d = np.hypot((x - L / 2) / (L / 2), (y - H / 2) / (H / 2)) + b
    c = np.where((d < 0.72)[..., None], np.array([0.05, 0.04, 0.035]) + 0.05 * bruit(r, (H * s, L * s), (3 * s, 1.2 * s))[..., None],
                 np.array([0.52, 0.43, 0.34]) * (0.70 + 0.5 * bruit(r, (H * s, L * s), (7 * s, 1.4 * s)))[..., None])
    c = c * (1 - 0.5 * np.clip(1 - np.abs(d - 0.74) / 0.10, 0, 1))[..., None]
    a = (d < 1.0).reshape(H, s, L, s).mean((1, 3)) > 0.5
    return np.dstack([np.clip(c, 0, 1).reshape(H, s, L, s, 3).mean((1, 3)), a.astype(float)])


def coupe(N, g, clair, fonce):
    """Bois fraîchement scié, vu de dessus : cernes, fentes qui partent du cœur, aubier plus clair."""
    r = np.random.default_rng(g)
    s = SUR
    y, x = (np.mgrid[0:N * s, 0:N * s] + 0.5) / s - N / 2
    a, d = np.arctan2(y, x), np.hypot(x + 1.2, y - 0.8)
    n = bruit(r, (N * s, N * s), (9 * s, 9 * s)) * 2.2 + 0.5 * np.sin(3 * a + 1)
    an = 0.5 + 0.5 * np.sin((d + n) * 2.3)
    clair, fonce = np.array(clair, float), np.array(fonce, float)
    c = clair + (fonce - clair) * (0.16 + 0.46 * an ** 2 + 0.30 * np.clip(1 - d / (N * 0.24), 0, 1))[..., None]
    for _ in range(5):
        b, l = r.uniform(-math.pi, math.pi), r.uniform(0.35, 0.95) * N / 2
        e = np.abs(np.angle(np.exp(1j * (a - b)))) * np.maximum(d, 0.5)
        c = c * (1 - 0.45 * (e < 0.32) * (d < l))[..., None]
    c = c * (0.93 + 0.14 * bruit(r, (N * s, N * s), (1.0 * s, 1.0 * s)))[..., None]
    return np.dstack([np.clip(c, 0, 1).reshape(N, s, N, s, 3).mean((1, 3)), np.ones((N, N))])


def fondu(bas, haut, H):
    """Écorce qui passe de « bas » à « haut » (même largeur) sur H lignes, par plaques : pas de ligne nette."""
    r = np.random.default_rng(3)
    L = bas.shape[1]
    y = (np.arange(H) + 0.5)[:, None] / H
    n = bruit(r, (H, L), (7, 5)) * 0.6 + bruit(r, (H, L), (2.5, 2.0)) * 0.4
    k = np.clip((y * 1.5 - 0.25 - n) / 0.10 + 0.5, 0, 1)[..., None]        # 0 en haut : écorce du haut
    return haut[:H] * (1 - k) + bas[:H] * k


BORD = 6                                                                 # tour déchiqueté des images de cœur, en points


def feuillage_plein(N, g, clair, moyen, sombre, feuille=(6.0, 8.0), large=0.62, nb=420, aiguille=False, bord=BORD):
    """Feuillage serré, sans trou : le cœur des couronnes. Sombre au fond, quelques feuilles claires devant. Le tour (« bord » points) est découpé par les feuilles
    elles-mêmes : contre le ciel, un pan du cœur ne finit jamais par une ligne droite."""
    r = np.random.default_rng(g)
    D = Dessin(N, N)
    clair, moyen, sombre = (np.array(k, float) for k in (clair, moyen, sombre))
    lot = []
    for i in range(nb):
        x, y, h, b0 = r.uniform(-3, N + 3), r.uniform(-3, N + 3), r.random(), r.uniform(0, 2 * math.pi)
        m = 12 if aiguille else int(r.integers(3, 6))
        for j in range(m):
            b, lo = b0 + 2 * math.pi * j / m + r.normal(0, 0.3), r.uniform(*feuille)
            t = float(np.clip(0.22 + 0.42 * h + r.normal(0, 0.09), 0, 1))
            col = sombre + (moyen - sombre) * min(1, t * 2) if t < 0.5 else moyen + (clair - moyen) * (t - 0.5) * 2
            f = (h * 0.8 + 0.4 * r.random(), x, y, b, lo, 1.6 if aiguille else lo * large, col)
            px, py, d = x + math.cos(b) * lo, y + math.sin(b) * lo, bord * 0.7
            if d < x < N - d and d < y < N - d and 0.6 < px < N - 0.6 and 0.6 < py < N - 0.6:      # feuille entière, attachée au plein
                lot.append(f)
    lot.sort(key=lambda q: q[0])
    for z, x, y, b, lo, la, col in lot:
        D.forme(x, y, b, lo, la, col * (0.66 + 0.34 * z), 1 + z, pli=0.10 if aiguille else 0.42, base=0.78, pointe=0.75)
    im = D.finir(seuil=0.40, fond=sombre * 0.60)
    X = np.minimum(np.arange(N) + 0.5, N - 0.5 - np.arange(N))
    im[..., 3] = np.maximum(im[..., 3], np.minimum(X[:, None], X[None]) >= bord)
    return im


def ecorce_platane(L, H, g):
    """Écorce de platane : plaques qui se détachent, crème, olive, gris et brun, bords nets ; se répète dans les deux sens."""
    r = np.random.default_rng(g)
    y, x = np.mgrid[0:H, 0:L] + 0.5
    pal = np.array([(0.74, 0.70, 0.56), (0.56, 0.56, 0.41), (0.50, 0.46, 0.38), (0.63, 0.60, 0.50), (0.42, 0.40, 0.31)])
    c, haut = np.ones((H, L, 3)) * pal[1], np.zeros((H, L))
    for i in range(90):
        cy, cx, a, b, w = r.uniform(0, H), r.uniform(0, L), r.uniform(4, 13), r.uniform(3, 7.5), r.uniform(-0.5, 0.5)
        dx, dy = (x - cx + L / 2) % L - L / 2, (y - cy + H / 2) % H - H / 2
        u, v = dx * math.cos(w) + dy * math.sin(w), -dx * math.sin(w) + dy * math.cos(w)
        az = np.arctan2(v, u)
        d = np.hypot(u / b, v / a) * (1 + 0.16 * np.sin(3 * az + i) + 0.10 * np.sin(5 * az + 2 * i))
        k = pal[int(r.choice(5, p=[0.30, 0.22, 0.18, 0.18, 0.12]))] * r.uniform(0.94, 1.05)
        c = np.where((d < 1)[..., None], k * (1 - 0.34 * np.clip((d - 0.84) / 0.16, 0, 1))[..., None], c)
    c = c * (0.93 + 0.14 * r.random((H, L)))[..., None]
    return np.dstack([np.clip(c, 0, 1), np.ones((H, L))])


def cypres(L, H, g, clair, moyen, sombre, plein=False):
    """Feuillage de cyprès : gerbes serrées qui montent toutes ; plein : pour l'enveloppe, sans trou ; sinon une bande dont le bord droit est découpé en flammes."""
    r = np.random.default_rng(g)
    D = Dessin(L, H)
    T = [np.array(k, float) for k in (sombre, moyen, clair)]
    lot = []
    for i in range(int(L * H / 26)):
        x, y, h = r.uniform(-2, L + 2) if plein else L * r.random() ** 1.15 * 0.86, r.uniform(-3, H + 8), r.random()
        lot.append((h, x, y))
    for h, x, y in sorted(lot):
        t = float(np.clip(0.20 + 0.45 * h + r.normal(0, 0.09), 0, 1))
        col = T[0] + (T[1] - T[0]) * min(1, t * 2) if t < 0.5 else T[1] + (T[2] - T[1]) * (t - 0.5) * 2
        a = -math.pi / 2 + (r.normal(0, 0.20) if plein else 0.10 + 0.40 * x / L + r.normal(0, 0.13))
        for j in range(5):
            D.forme(x, y, a + (j - 2) * 0.16, r.uniform(8, 13) * (1 - 0.13 * abs(j - 2)), 2.2, col * r.uniform(0.92, 1.06), 1 + h + 0.01 * j, pli=0.18, base=0.70, rond=0.35)
    im = D.finir(seuil=0.40, trou=lambda X, Y: np.where(X < L * 0.72, 0.47, 0.12), fond=T[0] * 0.6)
    if plein:
        im[..., 3] = 1.0
    return im


def terre_racines(N, g):
    """Motte de terre arrachée : terre brune, cailloux, racines fines qui partent du centre."""
    r = np.random.default_rng(g)
    D = Dessin(N, N)
    H = N * SUR
    n = bruit(r, (H, H), (7 * SUR, 7 * SUR)) * 0.5 + bruit(r, (H, H), (2.2 * SUR, 2.2 * SUR)) * 0.3 + bruit(r, (H, H), (0.9 * SUR, 0.9 * SUR)) * 0.2
    D.c[:] = np.array([0.165, 0.115, 0.080]) + (np.array([0.43, 0.315, 0.215]) - np.array([0.165, 0.115, 0.080])) * np.clip(n * 1.35 - 0.12, 0, 1)[..., None]
    D.z[:] = 0.0
    for i in range(26):                                                  # cailloux
        D.boule(r.uniform(3, N - 3), r.uniform(3, N - 3), r.uniform(1.0, 2.8), np.array([0.50, 0.46, 0.41]) * r.uniform(0.7, 1.15), 0.5 + 0.01 * i)
    for i in range(46):                                                  # racines
        a, l = i * 2.4 + r.normal(0, 0.2), r.uniform(0.30, 0.62) * N
        k, p = r.uniform(0.0, 0.30) * N, []
        for j in range(7):
            q = k + l * j / 6
            p.append((N / 2 + math.cos(a) * q, N / 2 + math.sin(a) * q))
            a += r.normal(0, 0.11)
        D.tige(p, r.uniform(0.7, 2.0), 0.35, np.array([0.60, 0.47, 0.34]) * r.uniform(0.75, 1.12), 1 + 0.01 * i)
    im = D.finir()
    im[..., 3] = 1.0
    return im


def _tuile(r, L, H, py, px):
    """Bruit lisse qui se répète dans les deux sens."""
    ny, nx = max(2, int(round(H / py))), max(2, int(round(L / px)))
    q = r.random((ny, nx))
    y, x = (np.arange(H) + 0.5) / H * ny, (np.arange(L) + 0.5) / L * nx
    i, j = np.floor(y).astype(int), np.floor(x).astype(int)
    f, k = (y - i)[:, None], (x - j)[None]
    f, k = f * f * (3 - 2 * f), k * k * (3 - 2 * k)
    a = q[i % ny][:, j % nx] * (1 - k) + q[i % ny][:, (j + 1) % nx] * k
    b = q[(i + 1) % ny][:, j % nx] * (1 - k) + q[(i + 1) % ny][:, (j + 1) % nx] * k
    return a * (1 - f) + b * f


def roche(N, g, ton=(0.50, 0.49, 0.465), creux=(0.235, 0.225, 0.215), clair=(0.68, 0.665, 0.635), lichen=0.35):
    """Roche grise : grain, fissures fines, taches de lichen clair ; se répète dans les deux sens."""
    r = np.random.default_rng(g)
    n = _tuile(r, N, N, 26, 26) * 0.42 + _tuile(r, N, N, 9, 9) * 0.30 + _tuile(r, N, N, 3.2, 3.2) * 0.18 + r.random((N, N)) * 0.10
    v = np.clip((n - 0.5) * 2.1 + 0.52, 0, 1)
    f = np.ones((N, N))
    for py, px, l, k in ((38, 26, 0.022, 0.42), (13, 19, 0.016, 0.20)):      # fissures : lignes de niveau d'un bruit lisse
        w = _tuile(r, N, N, py, px) + 0.16 * _tuile(r, N, N, 6, 6)
        f = np.minimum(f, 1 - k * np.exp(-((w - 0.56) / l) ** 2))
    ton, creux, clair = (np.array(k, float) for k in (ton, creux, clair))
    c = np.where(v[..., None] < 0.5, creux + (ton - creux) * v[..., None] * 2, ton + (clair - ton) * (v[..., None] - 0.5) * 2) * f[..., None]
    m = np.clip((_tuile(r, N, N, 13, 13) * 0.7 + _tuile(r, N, N, 3, 3) * 0.3 - (0.86 - 0.42 * lichen)) / 0.05, 0, 1)[..., None]
    c = c + (np.array([0.66, 0.67, 0.56]) * (0.86 + 0.2 * n[..., None]) - c) * m * 0.55
    return np.dstack([np.clip(c, 0, 1), np.ones((N, N))])


def couverte(im, g, clair, moyen, sombre, part=0.7, grain=2.4):
    """La même roche, couverte de mousse ou de neige par plaques aux bords découpés."""
    r = np.random.default_rng(g)
    H, L = im.shape[:2]
    n = _tuile(r, L, H, 22, 22) * 0.55 + _tuile(r, L, H, 7, 7) * 0.30 + _tuile(r, L, H, grain, grain) * 0.15
    m = np.clip((n - (0.82 - 0.62 * part)) / 0.035, 0, 1)[..., None]
    v = np.clip(_tuile(r, L, H, grain, grain) * 0.55 + _tuile(r, L, H, 8, 8) * 0.30 + r.random((H, L)) * 0.15, 0, 1)[..., None]
    clair, moyen, sombre = (np.array(k, float) for k in (clair, moyen, sombre))
    c = np.where(v < 0.5, sombre + (moyen - sombre) * v * 2, moyen + (clair - moyen) * (v - 0.5) * 2)
    ombre = 1 - 0.35 * np.clip(1 - np.abs(m - 0.5) * 2, 0, 1)
    o = im.copy()
    o[..., :3] = np.clip((im[..., :3] * (1 - m) + c * m) * ombre, 0, 1)
    return o


def gres(L, H, g):
    """Grès du désert : strates ocres et rousses, inégales, un peu ondulées, creusées par le vent."""
    r = np.random.default_rng(g)
    y = np.arange(H) + 0.5
    o = (_tuile(r, L, H, H / 3, L / 2) - 0.5) * 7
    k, haut, tons = np.zeros(H), 0.0, np.array([(0.86, 0.73, 0.53), (0.80, 0.65, 0.46), (0.91, 0.80, 0.61), (0.74, 0.58, 0.41), (0.83, 0.69, 0.50)])
    bandes = []
    while haut < H:
        e = r.uniform(4, 12)
        bandes.append((haut, min(H, haut + e), int(r.integers(5)), r.uniform(0.93, 1.05)))
        haut += e
    yy = (y[:, None] + o) % H
    c = np.zeros((H, L, 3))
    for a, b, i, q in bandes:
        v = (yy >= a) & (yy < b)
        bord = np.clip(np.minimum(yy - a, b - yy) / 1.6, 0, 1)
        c = np.where(v[..., None], tons[i] * q * (0.70 + 0.30 * bord)[..., None], c)
    n = _tuile(r, L, H, 3, 9) * 0.6 + _tuile(r, L, H, 1.8, 1.8) * 0.4
    return np.dstack([np.clip(c * (0.86 + 0.26 * n)[..., None], 0, 1), np.ones((H, L))])


def mousse(L, H, g):
    """Plaque de mousse, bord découpé."""
    r = np.random.default_rng(g)
    y, x = np.mgrid[0:H, 0:L] + 0.5
    d = np.hypot((x - L / 2) / (L / 2), (y - H / 2) / (H / 2)) + (_tuile(r, L, H, 7, 7) - 0.5) * 0.7 + (_tuile(r, L, H, 2.4, 2.4) - 0.5) * 0.3
    v = np.clip(_tuile(r, L, H, 2.4, 2.4) * 0.6 + _tuile(r, L, H, 8, 8) * 0.25 + r.random((H, L)) * 0.15, 0, 1)[..., None]
    c = np.array([0.16, 0.23, 0.07]) + (np.array([0.47, 0.57, 0.20]) - np.array([0.16, 0.23, 0.07])) * v
    return np.dstack([c, np.where(d < 0.86, 1.0, np.where(d < 1.05, 0.3, 0.0))])


def roseaux(L, H, g, massettes=0, tiges=26):
    """Roseaux dressés, plus serrés en bas ; massettes : épis bruns en cigare au bout de quelques tiges, sinon plumets clairs."""
    r = np.random.default_rng(g)
    D = Dessin(L, H)
    verts = np.array([(0.42, 0.50, 0.22), (0.52, 0.58, 0.28), (0.62, 0.62, 0.34), (0.35, 0.43, 0.19), (0.66, 0.58, 0.36)])
    for i in range(tiges):
        z, x = r.random(), L / 2 + r.normal(0, L * 0.17)
        x, h, a = min(max(x, 5), L - 5), H * r.uniform(0.62, 0.97), -math.pi / 2 + (x - L / 2) / L * 0.42 + r.normal(0, 0.05)
        c = verts[int(r.integers(5))] * r.uniform(0.88, 1.10)
        p = [(x, H)]
        for j in range(7):
            p.append((p[-1][0] + math.cos(a) * h / 7, p[-1][1] + math.sin(a) * h / 7))
            a += r.normal(0, 0.035)
        D.tige(p, 1.0, 0.55, c, z)
        for j in range(3):                                               # feuilles longues
            q = p[int(r.integers(1, 5))]
            D.forme(q[0], q[1], a + r.choice([-1, 1]) * r.uniform(0.22, 0.62), r.uniform(0.24, 0.42) * H, 2.6, c * r.uniform(0.9, 1.12), z + 0.02, pli=0.25, base=0.72, rond=0.2, pointe=0.9)
        if i < massettes:
            e = p[-1]
            D.forme(e[0] - math.cos(a) * 1, e[1] - math.sin(a) * 1, a, 13, 4.6, (0.36, 0.22, 0.12), z + 2, pli=0.35, base=0.95, rond=0.5, pointe=0.35)
        elif not massettes and r.random() < 0.45:
            e = p[-1]
            for j in range(9):
                D.forme(e[0], e[1] + 5, a + r.normal(0, 0.28), r.uniform(8, 13), 1.6, np.array([0.72, 0.62, 0.44]) * r.uniform(0.85, 1.1), z + 1, pli=0.1, base=0.85)
    return D.finir(seuil=0.38, trou=lambda X, Y: 0.40 * (np.abs(X - L / 2) < L * 0.30) * (Y > H * 0.45), fond=(0.20, 0.25, 0.10))
