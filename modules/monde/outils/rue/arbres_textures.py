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
        """(H, L, 4) ; trou(X, Y) : opacité des points vides (0..0,49)."""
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
def _brin(D, r, x, y, a, l, ton, z, T, aiguille, courbe=0.0, taille=1.0, epais=1.45):
    """Un rameau garni d'aiguilles des deux côtés, plus clair au bout ; T : (sombre, moyen, clair)."""
    s = 0.0
    while s < l:
        t = s / l
        b = a + courbe * t
        for c in (-1, 1):
            q = r.uniform(*aiguille) * (1 - 0.50 * t) * taille
            k = float(np.clip(ton + 0.42 * t + r.normal(0, 0.09), 0, 1))
            col = T[0] + (T[1] - T[0]) * min(1, k * 2) if k < 0.5 else T[1] + (T[2] - T[1]) * (k - 0.5) * 2
            D.forme(x, y, b + c * r.uniform(0.42, 0.72), q, epais, col, z + 0.05 * t + r.uniform(0, 0.04), pli=0.18, base=0.80)
        x, y, s = x + math.cos(b) * 0.95, y + math.sin(b) * 0.95, s + 0.95


def _neiger(D, r, neige):
    H, L = D.z.shape
    n = bruit(r, (H, L), (3.0 * SUR, 5.0 * SUR)) * 0.6 + bruit(r, (H, L), (1.3 * SUR, 1.9 * SUR)) * 0.4
    yy = (np.arange(H) + 0.5)[:, None] / H
    m = (D.z > -8) & (n > 0.62 - 0.34 * neige + 0.30 * yy)
    D.c[m] = (np.array([0.93, 0.955, 1.0]) * (0.86 + 0.16 * n)[..., None])[m]


CREUX = 0.60                                                          # place du creux entre deux branches, en fraction de la longueur


def branche(L, H, g, clair, moyen, sombre, bois=(0.34, 0.26, 0.19), pas=6.0, aiguille=(3.8, 5.0), neige=None, angle=(50, 36), dense=1.0):
    """Branche entière de conifère vue de dessus, tronc à gauche, pointe à droite. Pleine jusqu'aux creux (elle y touche ses voisines), puis bord
    découpé par les rameaux jusqu'à la pointe : la silhouette est celle des rameaux, jamais celle du quadrilatère."""
    r = np.random.default_rng(g)
    D = Dessin(L, H)
    T = [np.array(k, float) for k in (sombre, moyen, clair)]
    c0 = H / 2
    for c in (-1, 1):
        x, k = L * 0.01 + (0 if c > 0 else pas / 2), 0
        while x < L - 4:
            t = x / L
            a = math.radians(angle[0] + (angle[1] - angle[0]) * t + r.normal(0, 4.5))
            # jusqu'où va ce rameau : le bord du cerf-volant (droite du creux à la pointe), ou plus loin près du tronc (la géométrie le coupe)
            ca, sa = math.cos(a), math.sin(a)
            bord = (L - x) * (H / 2) / (sa * L * (1 - CREUX) + ca * H / 2)
            l = min(bord * r.uniform(0.74, 0.99), (H / 2 + 6) / sa)
            z = (k % 2) * 0.5 + r.uniform(0, 0.3)
            if l > 2.5:
                ton = 0.17 + 0.25 * t + r.normal(0, 0.05)
                if l > 9:
                    for d in np.arange(0.28, 0.90, 0.17 / dense):
                        q = 1 if r.random() < 0.5 else -1
                        _brin(D, r, x + ca * l * d, c0 + c * sa * l * d, c * (a + q * r.uniform(0.5, 0.8)), l * 0.27, ton - 0.06, z - 0.2, T, aiguille, taille=0.85)
                _brin(D, r, x, c0, c * a, l, ton, z, T, aiguille, courbe=-c * r.uniform(0.04, 0.22))
            x += pas * r.uniform(0.85, 1.15) * (1 - 0.35 * t)
            k += 1
    _brin(D, r, 0, c0, 0.0, L - 1.5, 0.42, 3.0, T, aiguille, taille=0.8)
    D.tige([(0, c0), (L * 0.70, c0)], 1.5, 0.5, bois, 5)
    if neige:
        _neiger(D, r, neige)

    def trou(X, Y):
        e = np.where(X < CREUX * L, H / 2, (L - X) / (1 - CREUX) / L * H / 2)
        v = np.abs(Y - c0) / np.maximum(e, 1)
        return np.where(v < 0.96, 0.46 * np.clip(1.3 - v, 0, 1) ** 0.5, 0)
    return D.finir(trou=trou, fond=T[0] * 0.62)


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
def bouquet(N, g, clair, moyen, sombre, bois=(0.33, 0.25, 0.18), feuille=(7.0, 9.0), large=0.62, nb=150, bout=None, rond=0.45, bosses=9, chaud=None, part_chaude=0.0):
    """Masse de feuilles : contour arrondi et bosselé, feuilles du bord tournées vers dehors ; plus claires en haut du paquet."""
    r = np.random.default_rng(g)
    D = Dessin(N, N)
    clair, moyen, sombre = (np.array(k, float) for k in (clair, moyen, sombre))
    c = N / 2
    ph = r.uniform(0, 2 * math.pi, 3)

    def bord(a):
        return (N / 2 - 1.0) * (0.86 + 0.075 * np.sin(bosses * a + ph[0]) + 0.045 * np.sin((bosses * 2 - 1) * a + ph[1]) + 0.03 * np.sin(3 * a + ph[2]))
    for i in range(7):                                                      # brindilles qui partent du centre
        a = 2 * math.pi * i / 7 + r.normal(0, 0.2)
        l = float(bord(a)) * 0.78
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
            t = float(np.clip(0.42 + 0.30 * (h - 0.5) + 0.16 * (1 - y / N * 2) + r.normal(0, 0.10), 0, 1))
            col = sombre + (moyen - sombre) * min(1, t * 2) if t < 0.5 else moyen + (clair - moyen) * (t - 0.5) * 2
            if chaud is not None and r.random() < part_chaude:
                col = np.array(chaud, float) * r.uniform(0.85, 1.1)
            lot.append((h * 0.8 + 0.4 * r.random(), x - math.cos(b) * lo * 0.35, y - math.sin(b) * lo * 0.35, b, lo, lo * large, col))
    lot.sort(key=lambda q: q[0])
    for z, x, y, b, lo, la, col in lot:
        D.forme(x, y, b, lo, la, col * (0.80 + 0.26 * z), 1 + z, pli=0.42, bout=bout, base=0.78, pointe=0.75, rond=rond)

    def trou(X, Y):
        return np.where(np.hypot(X - c, Y - c) < 0.97 * bord(np.arctan2(Y - c, X - c)), 0.47, 0)
    return D.finir(seuil=0.40, trou=trou, fond=sombre * 0.60)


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
