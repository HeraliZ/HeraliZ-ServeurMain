"""Arbres de l'île (24/12) : tronc rond qui s'affine, vraies branches, feuillage en masses pleines ; trois niveaux de détail (de près, de loin, à l'horizon).

La propreté vient de trois choix : aucune carte de feuilles n'a sa propre ombre (la lumière est calculée à chaque sommet d'après le ciel qu'on voit de là, à travers le
feuillage), aucune ne dépasse de la masse à laquelle elle appartient, et les conifères sont faits d'étages de branches jointives, pas de cartes qui flottent.
Ici : lumière, feuillage, image de l'arbre entier, cases. Bois : arbres_bois.py ; espèces et formes : arbres_especes.py ; images : arbres_textures.py.
Unités : pixels de modèle (16 = 1 bloc) ; le pied est en (8, 0, 8)."""
import math

import numpy as np
from numba import njit

from arbres_textures import BORD, CREUX
from geo import Face, repartir, tourner

AXE = np.array([8.0, 0.0, 8.0])
PPB = 48                                                              # points d'image par bloc pour le feuillage


# ------------------------------------------------------------------------------------------------ lumière
@njit(cache=True)
def _ciel(P, T, op, D, W, out):
    """Lumière du ciel (0..1) reçue en chaque point, sans tenir compte de l'orientation : chaque triangle traversé en retient une part."""
    for i in range(P.shape[0]):
        s = 0.0
        for d in range(D.shape[0]):
            dx, dy, dz = D[d]
            tr = 1.0
            for j in range(T.shape[0]):
                ax, ay, az = T[j, 0]
                e1x, e1y, e1z = T[j, 1, 0] - ax, T[j, 1, 1] - ay, T[j, 1, 2] - az
                e2x, e2y, e2z = T[j, 2, 0] - ax, T[j, 2, 1] - ay, T[j, 2, 2] - az
                hx, hy, hz = dy * e2z - dz * e2y, dz * e2x - dx * e2z, dx * e2y - dy * e2x
                a = e1x * hx + e1y * hy + e1z * hz
                if -1e-7 < a < 1e-7:
                    continue
                f = 1.0 / a
                sx, sy, sz = P[i, 0] - ax, P[i, 1] - ay, P[i, 2] - az
                u = f * (sx * hx + sy * hy + sz * hz)
                if u < 0 or u > 1:
                    continue
                qx, qy, qz = sy * e1z - sz * e1y, sz * e1x - sx * e1z, sx * e1y - sy * e1x
                v = f * (dx * qx + dy * qy + dz * qz)
                if v < 0 or u + v > 1:
                    continue
                if f * (e2x * qx + e2y * qy + e2z * qz) > 2.0:
                    tr *= 1 - op[j]
                    if tr < 0.02:
                        break
            s += W[d] * tr
        out[i] = s


def _directions(n=72, sol=0.34):
    i = np.arange(n) + 0.5
    y = 1 - 2 * i / n
    a = math.pi * (1 + 5 ** 0.5) * i
    r = np.sqrt(1 - y * y)
    D = np.stack([r * np.cos(a), y, r * np.sin(a)], 1)
    W = np.where(y > 0, 0.45 + 0.75 * y, sol * (1 + 0.4 * y))
    return D, W / W.sum()


class Morceau:
    """Faces d'un arbre avec leur nature : « feuille » (lumière du volume, sans orientation) ou « bois » (rond, lissé)."""

    touffes = 0                                                          # nombre de touffes posées
    cibles = None                                                        # cases où la version de près doit tenir (forme déjà livrée)

    def __init__(self):
        self.f, self.genre, self.nat, self.op = [], [], [], []

    def feuille(self, p, uv, teinte=(1, 1, 1), envers=0.80, opaque=0.5, uv_envers=None, deux=True):
        f = Face(p, uv, np.ones((len(p), 3)) * teinte)
        self.f.append(f)
        self.genre.append(1.0)
        self.op.append(opaque)
        if deux:
            g = f.verso(uv_envers)
            self.f.append(g)
            self.genre.append(envers)
            self.op.append(0.0)

    def bois(self, p, uv, vc):
        self.f.append(Face(p, uv, vc))
        self.f[-1].mat = "bois"
        self.genre.append(0.0)
        self.op.append(0.85)


def eclairer(m, bas=0.50, haut=1.0, contraste=1.0, sol=0.34):
    """Couleur des sommets : le ciel qu'on voit de là. Une seule valeur par point, la même pour toutes les cartes qui s'y touchent : pas de carte plus sombre que sa voisine."""
    T, op = [], []
    for f, o in zip(m.f, m.op):
        if o <= 0:
            continue
        T.append(f.p[[0, 1, 2]])
        op.append(o)
        if len(f.p) == 4:
            T.append(f.p[[0, 2, 3]])
            op.append(o)
    T, op = np.ascontiguousarray(np.array(T, float)), np.array(op, float)
    cle, pts = {}, []
    for f in m.f:
        for p in f.p:
            k = tuple(np.round(p, 0))
            if k not in cle:
                cle[k] = len(pts)
                pts.append(p)
    P = np.ascontiguousarray(np.array(pts, float))
    D, W = _directions(sol=sol)
    E = np.empty(len(P))
    _ciel(P, T, op, np.ascontiguousarray(D), W, E)
    F = np.array([E[cle[tuple(np.round(p, 0))]] for f, g in zip(m.f, m.genre) if 0 < g <= 1 for p in f.p])
    if not len(F):                                                       # arbre sans feuilles
        F = E
    a, b = np.quantile(F, 0.03), np.quantile(F, 0.97)
    for f, g in zip(m.f, m.genre):
        if g > 1:                                                       # image de l'arbre entier : l'ombre y est déjà
            continue
        e = np.array([E[cle[tuple(np.round(p, 0))]] for p in f.p])
        t = np.clip((e - a) / max(b - a, 1e-6), 0, 1) ** contraste
        if g > 0:
            c = (bas + (haut - bas) * t) * (g + (1 - g) * 0.35 * t)
            # feuilles à l'ombre : un peu plus froides ; au soleil : un peu plus jaunes
            f.vc = np.clip(f.vc * c[:, None] * (1 + np.stack([0.05 * (t - 0.5), 0 * t, -0.10 * (t - 0.5)], 1)), 0, 1)
        else:
            f.vc = np.clip(f.vc * (0.50 + 0.50 * np.clip((e - a * 0.8) / max(b - a * 0.8, 1e-6), 0, 1))[:, None], 0, 1)
    return m


# ------------------------------------------------------------------------------------------------ conifères
def _branche(m, P, cle, o, az, R, haut, bas, creux, teinte, dedans, opaque=0.62, coude=None, deux=True):
    """Une branche en toit : un quadrilatère plié sur son arête (du tronc à la pointe) ; ses deux côtés descendent vers les creux partagés avec les voisines.
    L'image est un cerf-volant de mêmes coins : la découpe des rameaux tombe juste, quelle que soit la branche.
    coude : (fraction de la longueur, hauteur) : la branche file presque droit puis retombe ; deux quadrilatères, et rien sur le dessus près du tronc (l'étage d'au-dessus le cache)."""
    x, y, L, H = P.lieux[cle]
    d = np.array([math.sin(az), 0, math.cos(az)])

    def pose(q, k, recto=True):
        """q : arête du côté du tronc, creux droit, arête du côté de la pointe, creux gauche ; k : leur place le long de l'image."""
        uv = [(x + L * a, y + H / 2 + c * (H / 2 - 0.3)) for a, c in zip(k, (0, -1, 0, 1))]
        if np.cross(q[1] - q[0], q[2] - q[0])[1] < 0:                     # vue de dessus, en gardant l'arête en diagonale
            q, uv = [q[0], q[3], q[2], q[1]], [uv[0], uv[3], uv[2], uv[1]]
        n = len(m.f)
        m.feuille(q, uv, teinte, envers=0.74, opaque=opaque, deux=deux)
        if not recto:
            del m.f[n], m.genre[n], m.op[n]
            m.op[n] = opaque
    A, B = o + d * dedans + np.array([0, haut, 0]), o + d * R + np.array([0, bas, 0])
    if coude is None:
        pose([A, creux[0], B, creux[1]], (dedans / R, CREUX, 1.0, CREUX))
    else:
        M = o + d * R * coude[0] + np.array([0, coude[1], 0])
        pose([A, creux[0], M, creux[1]], (dedans / R, CREUX, coude[0], CREUX), recto=False)
        pose([M, creux[0], B, creux[1]], (coude[0], CREUX, 1.0, CREUX))


# ------------------------------------------------------------------------------------------------ feuillus
def _plans(m, P, cles, c, R, r, n, teinte, aplati=0.88, opaque=0.42, decale=0.22, pente=None):
    """Une masse de feuilles : n cartes qui passent près du centre, tournées également dans toutes les directions ; aucune ne sort de la boule (ni de la portée de sa case)."""
    dep = r.uniform(0, 6)
    e = np.array([1, aplati, 1])
    for i in range(n):
        ny = (i + 0.5) / n * 0.96 if pente is None else r.uniform(*pente)   # normales bien réparties sur une demi-sphère
        a, q = dep + i * 2.399963, math.sqrt(1 - ny * ny)
        N = np.array([q * math.cos(a), ny, q * math.sin(a)])
        ref = np.array([0, 1.0, 0]) if abs(N[1]) < 0.8 else np.array([math.cos(dep), 0, math.sin(dep)])
        U = np.cross(ref, N)
        U /= np.linalg.norm(U)
        V = np.cross(N, U)
        w = r.uniform(-0.30, 0.30)
        U, V = U * math.cos(w) + V * math.sin(w), -U * math.sin(w) + V * math.cos(w)
        k = decale * R * (1 if i % 2 else -1) * r.uniform(0.6, 1.1)
        s = R * math.sqrt(1 - (k / R) ** 2)
        s = min(s, (23.4 - np.abs(N * k * e).max()) / max((np.abs(U * e) + np.abs(V * e)).max(), 1.0))   # reste à portée de la case
        o = c + N * k * e
        x, y, L, H = P.lieux[cles[int(r.integers(len(cles)))]]
        p = [o + (-U + V) * s * e, o + (-U - V) * s * e, o + (U - V) * s * e, o + (U + V) * s * e]
        uv = [(x, y), (x, y + H), (x + L, y + H), (x + L, y)] if r.random() < 0.5 else [(x + L, y), (x + L, y + H), (x, y + H), (x, y)]
        m.feuille(p, uv, teinte, envers=0.96, opaque=opaque)


PLI, VRILLE, CARTE = 0.80, 0.30, 0.86                                    # touffe : pli de sa carte à plat, torsion de ses cartes dressées, demi-grandeur de la carte à plat (parts de R)


def touffe(m, P, cles, c, R, r, dehors, dessus=True, teinte=1.0, aplati=0.90, opaque=0.42, reste=23.6, fond=0.22, haut=0.94, carte=None, vers=None):
    """Une touffe posée sur le cœur de la couronne : deux demi-images de feuillage dressées et croisées (où que soit l'œil, l'une des deux fait le contour), et, si « dessus »,
    une carte à plat par-dessus, d'une seule face (le relief vu de devant). Rien ne descend dans le cœur : ce serait peint pour rien.
    c : centre de la case (px) ; fond : part de R enfoncée dans le cœur ; haut : part de R dressée au-dessus ; reste : distance (px) dont une carte peut s'écarter du centre de sa case."""
    demi = cles[0].rstrip("0") + "_demi"                                  # image des cartes dressées : son bas aussi est découpé par les feuilles
    e, d = np.array([1, aplati, 1]), np.array(dehors, float) + r.normal(0, 0.10, 3)
    d /= np.linalg.norm(d)
    A = np.cross((0, 1.0, 0) if abs(d[1]) < 0.85 else (1.0, 0, 0), d)
    A /= np.linalg.norm(A)
    B, dep, k = np.cross(d, A), r.uniform(0, math.pi / 2), 0.88
    lot = []
    for i in range(2):
        w = dep + math.pi / 2 * i + r.uniform(-0.2, 0.2)
        T, n = A * math.cos(w) + B * math.sin(w), -A * math.sin(w) + B * math.cos(w)
        v, n = n * (VRILLE if i else -VRILLE), n * r.uniform(-0.22, 0.22)              # vrillée : vue par la tranche, elle s'ouvre en éventail
        q = [d * haut + n - T * k - v, -d * fond - T, -d * fond + T, d * haut + n + T * k + v]
        lot.append((q, ((0.5 - k / 2, 0), (0, 1), (1, 1), (0.5 + k / 2, 0)), True, (1.04, 0.70)))
    if dessus:
        w, p = r.uniform(0, 2 * math.pi), math.radians(r.uniform(6, 26))
        N = d * math.cos(p) + (A * math.cos(w) + B * math.sin(w)) * math.sin(p)
        U = np.cross((0, 1.0, 0) if abs(N[1]) < 0.94 else (math.cos(w), 0, math.sin(w)), N)
        U /= np.linalg.norm(U)
        V, w = np.cross(N, U), r.uniform(-0.4, 0.4)
        U, V = U * math.cos(w) + V * math.sin(w), -U * math.sin(w) + V * math.cos(w)
        o, pli, q = d * 0.30, d * PLI, carte or CARTE                                      # pliée sur sa diagonale, comme un toit : vue de côté, elle garde du volume au lieu d'une pointe
        lot.append(([o + (-U + V) * q, o + (-U - V) * q - pli, o + (U - V) * q, o + (U + V) * q - pli], ((0, 0), (0, 1), (1, 1), (1, 0)), False, (1.05, 0.80)))
    for q, uv, deux, (clair, bas) in lot:
        q = np.array(q) * e
        s = min(R, reste / np.abs(q).max())                                                          # reste à portée de la case
        p = q * s + np.clip(reste - np.abs(q * s).max(0), 0, 3.0) * r.uniform(-1, 1, 3) + c          # petit écart : casse les alignements
        image = cles[int(r.integers(len(cles)))]                         # tirée même pour rien : les branches des formes déjà posées suivent ce hasard
        x, y, L, H = P.lieux[demi if deux else image]
        m1 = r.random() < 0.5
        n = len(m.f)
        m.feuille(p, [(x + L * (1 - u if m1 else u), y + H * v) for u, v in uv], np.ones((4, 3)) * teinte * np.array([clair, bas, bas, clair])[:, None], envers=0.96, opaque=opaque, deux=deux)
        for f in m.f[n:]:                                              # à quelle touffe elle appartient, et de quel côté est le ciel (elaguer s'en sert pour rattacher)
            f.touffe, f.vers = m.touffes, vers
    m.touffes += 1


def boule(m, P, cles, c, R, r, n=3, chapeau=True, teinte=1.0, aplati=0.9, reste=17.6, bas=0.72):
    """Petite boule de feuilles que l'on voit de tout près (buissons, arbustes, jeunes arbres) : n cartes dressées qui se croisent au centre, et une presque à plat par-dessus.
    Pas de cœur opaque ici : à trois blocs, on verrait ses pans. c : centre (px) ; reste : débord permis hors d'une case."""
    libre = reste + 7.9 - np.abs(np.mod(c, 16.0) - 8.0)                    # demi-grandeur permise sur chaque axe, d'après la place du centre dans sa case
    dep = r.uniform(0, math.pi)
    for i in range(n + (1 if chapeau else 0)):
        if i < n:
            a, t = dep + math.pi * i / n + r.uniform(-0.10, 0.10), r.uniform(-0.20, 0.20)
            N, o, k = np.array([math.cos(a) * math.cos(t), math.sin(t), math.sin(a) * math.cos(t)]), np.zeros(3), 1.0
            U = np.array([-math.sin(a), 0, math.cos(a)])
        else:
            a, t = r.uniform(0, 6), r.uniform(0.10, 0.30)
            N, o, k = np.array([math.cos(a) * math.sin(t), math.cos(t), math.sin(a) * math.sin(t)]), np.array([0, R * 0.30 * aplati, 0]), 0.94
            U = np.cross((math.cos(a + 1), 0, math.sin(a + 1)), N)
            U /= np.linalg.norm(U)
        V, w = np.cross(N, U), r.uniform(-0.25, 0.25)
        V = V if V[1] >= 0 or i >= n else -V
        U, V = U * math.cos(w) + V * math.sin(w), -U * math.sin(w) + V * math.cos(w)
        U, V = U * (1, aplati, 1), V * (1, aplati, 1)
        s = min(R * k, float(((libre - np.abs(o)) / np.maximum(np.abs(U) + np.abs(V), 1e-3)).min()))
        q = [c + o + (-U + V) * s, c + o + (-U - V) * s, c + o + (U - V) * s, c + o + (U + V) * s]
        x, y, L, H = P.lieux[cles[int(r.integers(len(cles)))]]
        uv = [(x, y), (x, y + H), (x + L, y + H), (x + L, y)] if r.random() < 0.5 else [(x + L, y), (x + L, y + H), (x, y + H), (x, y)]
        l = np.array([1.05, bas, bas, 1.05]) if i < n else np.full(4, 1.0)
        m.feuille(q, uv, np.ones((4, 3)) * teinte * l[:, None], envers=0.95, opaque=0.42)


class Couronne:
    """Forme d'une couronne : un ellipsoïde (centre et demi-axes en blocs depuis le pied) couvert de gros lobes ronds, avec des creux entre eux (creux : leur profondeur)."""

    def __init__(self, centre, axes, lobes, r, creux=0.26):
        self.c, self.a, self.creux = np.array(centre, float) * 16 + (8, 0, 8), np.array(axes, float) * 16, creux
        i = np.arange(lobes) + 0.5
        y, w = 1 - 1.72 * i / lobes, i * 2.399963 + r.uniform(0, 6)          # moins de lobes tout en bas
        q = np.sqrt(1 - y * y)
        u = np.stack([q * np.cos(w), y, q * np.sin(w)], 1) + r.normal(0, 0.10, (lobes, 3))
        self.u = u / np.linalg.norm(u, axis=1, keepdims=True)
        self.l, self.k = 1.18 * math.acos(1 - 1.86 / lobes), r.uniform(0.80, 1.0, lobes)    # demi-largeur et hauteur des lobes

    def rayon(self, D):
        """Rayon (1 = l'ellipsoïde) dans les directions D, et le lobe qui s'y trouve."""
        x = np.arccos(np.clip(D @ self.u.T, -1, 1)) / self.l
        g = np.sqrt(np.clip(1 - x * x, 0, 1)) * self.k
        return 1 - self.creux + self.creux * g.max(-1), g.argmax(-1)

    def point(self, D, k=1.0):
        return self.c + self.a * D * (self.rayon(D)[0] * k)[..., None]

    def ecart(self, p, k):
        """Distance (px) du point p à la surface du cœur de grandeur k (négative : dedans), et la direction vers dehors."""
        d = np.asarray(p, float) - self.c
        D = d / self.a
        D = D / max(np.linalg.norm(D), 1e-6)
        return float(np.linalg.norm(d) - np.linalg.norm(self.point(D[None], k)[0] - self.c)), d / max(np.linalg.norm(d), 1e-6)

    def ombre(self, p, force=1.0):
        """Relief : chaque lobe est clair dessus, sombre dessous, et les creux entre lobes sont foncés (facteur de couleur des points p)."""
        D = (np.asarray(p, float) - self.c) / self.a
        d = np.maximum(np.linalg.norm(D, axis=-1, keepdims=True), 1e-6)
        x = np.arccos(np.clip(D / d @ self.u.T, -1, 1)) / self.l
        g = np.sqrt(np.clip(1 - x * x, 0, 1)) * self.k
        i = g.argmax(-1)
        n = D - self.u[i] * (1 - self.creux) * 0.66
        n = n[..., 1] / np.maximum(np.linalg.norm(n, axis=-1), 1e-6)
        return 1 + force * ((0.93 + 0.22 * n) * (0.60 + 0.40 * g.max(-1) ** 0.7) - 1)

    def cases(self, nombre, r, interdit=(), dedans=0.62, dehors=0.90):
        """Cases près de la surface, bien réparties (chaque début de la liste l'est aussi) : [(case, direction vers dehors)]."""
        lo, hi = np.floor((self.c - self.a) / 16).astype(int) - 1, np.ceil((self.c + self.a) / 16).astype(int) + 1
        q = np.array([(i, j, k) for i in range(lo[0], hi[0]) for j in range(max(0, lo[1]), hi[1]) for k in range(lo[2], hi[2]) if (i, j, k) not in interdit])
        D = (q * 16 + 8 - self.c) / self.a
        d = np.linalg.norm(D, axis=1)
        D = D / np.maximum(d, 1e-6)[:, None]
        ra, lobe = self.rayon(D)
        bon = (d / ra > dedans) & (d / ra <= dehors)
        q, D, lobe, d, v = q[bon], D[bon], lobe[bon], d[bon], (d / ra)[bon]
        X, note, pres, pris = q * (1, 1.1, 1.0), 0.8 * v + r.uniform(0, 0.12, len(q)), np.full(len(q), 3.2), []
        while len(pris) < min(nombre, len(q)):                              # le plus loin des déjà pris
            w = np.minimum(pres, 3.0) + note
            w[pris] = -9
            pris.append(int(np.argmax(w)))
            pres = np.minimum(pres, np.sqrt(((X - X[pris[-1]]) ** 2).sum(1)))
        return [(tuple(int(z) for z in q[i]), (D[i] * d[i] - 0.42 * self.u[lobe[i]]) / self.a * 16) for i in pris]


DENTELLE = 0.080                                                         # chaque pan du cœur dépasse de tant de sa grandeur : son tour déchiqueté couvre l'arête


def _agrandir(q, e):
    """Le même pan, prolongé de e de sa grandeur de chaque côté."""
    q = np.array(q, float)
    k = [(-e, -e), (-e, 1 + e), (1 + e, 1 + e), (1 + e, -e)]
    return [(1 - s) * (1 - t) * q[0] + (1 - s) * t * q[1] + s * t * q[2] + s * (1 - t) * q[3] for s, t in k]


def _tient(p, cases, portee):
    """Cette face tient-elle à portée d'une des cases ?"""
    p, C = np.asarray(p, float), np.asarray(cases, float) * 16
    return bool(((C - portee <= p.min(0) + 1e-6) & (C + 16 + portee >= p.max(0) - 1e-6)).all(1).any())


def _fendre(q, uv, cases, reste=2):
    """Le pan, coupé en deux dans sa longueur tant qu'il ne tient à portée d'aucune case (le réduire ferait une fente dans le cœur)."""
    if not reste or _tient(q, cases, 17.6):
        return [(q, uv)]
    q, w = [np.array(p, float) for p in q], [np.array(p, float) for p in uv]
    if np.linalg.norm(q[0] + q[3] - q[1] - q[2]) > np.linalg.norm(q[0] + q[1] - q[2] - q[3]):       # plus long de 0-3 vers 1-2
        a, b, ua, ub = (q[0] + q[1]) / 2, (q[3] + q[2]) / 2, (w[0] + w[1]) / 2, (w[3] + w[2]) / 2
        l = [([q[0], a, b, q[3]], [w[0], ua, ub, w[3]]), ([a, q[1], q[2], b], [ua, w[1], w[2], ub])]
    else:
        a, b, ua, ub = (q[0] + q[3]) / 2, (q[1] + q[2]) / 2, (w[0] + w[3]) / 2, (w[1] + w[2]) / 2
        l = [([q[0], q[1], b, a], [w[0], w[1], ub, ua]), ([a, b, q[2], q[3]], [ua, ub, w[2], w[3]])]
    return [z for p, u in l for z in _fendre(p, u, cases, reste - 1)]


def coeur(m, P, cle, C, r, k=0.80, cote=34.0, teinte=1.0, plancher=None, dentelle=DENTELLE):
    """Cœur de la couronne : une enveloppe opaque de feuillage sombre, une seule face, peinte une seule fois. Elle bouche les trous entre les touffes et cache ce qui est
    derrière ; l'intérieur est vide. k : grandeur par rapport à la couronne ; cote : grandeur d'un pan, au plus (px) ; plancher : hauteur sous laquelle elle ne descend pas (px)."""
    n, ne, dep, x, y, L, H = 6, 3, r.uniform(0, 6), *P.lieux[cle]
    k = k / (1 + dentelle)
    if not dentelle:                                                    # pans à bords droits (couronne géante, toute couverte de touffes) : seulement le plein de l'image
        x, y, L, H = x + BORD, y + BORD, L - 2 * BORD, H - 2 * BORD
    essai, mieux = 0, None
    while True:                                                         # assez de pans pour que chacun tienne à portée d'une case
        q = np.random.default_rng(7)
        an = []
        for i in range(1, ne):
            w, h = dep + 2 * math.pi * (np.arange(n) + q.uniform(-0.08, 0.08, n)) / n, math.pi * i / ne
            an.append(C.point(np.stack([math.sin(h) * np.cos(w), np.full(n, math.cos(h)), math.sin(h) * np.sin(w)], 1), k))
        haut, bas = C.point(np.array([[0, 1.0, 0]]), k)[0], C.point(np.array([[0, -1.0, 0]]), k)[0]
        if plancher is not None:                                        # dessous aplati et relevé : on se tient sous l'arbre sans avoir le cœur devant les yeux
            for l in an + [bas]:
                l[..., 1] = np.maximum(l[..., 1], plancher + q.uniform(-2.5, 2.5, np.shape(l[..., 1])))
        pans = [[an[i][j], an[i + 1][j], an[i + 1][(j + 1) % n], an[i][(j + 1) % n]] for i in range(ne - 2) for j in range(n)]
        pans += [[ap, l[j], l[(j + 1) % n], l[(j + 2) % n]] for ap, l in ((haut, an[0]), (bas, an[-1])) for j in range(0, n, 2)]
        pans = [_agrandir(p, dentelle) for p in pans]
        tour = max((np.ptp([p[1], p[2]], axis=0)[[0, 2]].max() for p in pans[:(ne - 2) * n]), default=0)
        haute = max([np.ptp(p, axis=0).max() for p in pans])
        if haute <= cote:
            if not m.cibles:
                break
            hors = sum(not _tient(p, m.cibles, 17.6) for p in pans)      # forme déjà livrée : on tourne le cœur jusqu'à ce que ses pans tombent bien dans ses cases
            if mieux is None or hors < mieux[0]:
                mieux = hors, pans
            essai += 1
            if hors and essai < 48:
                dep += 2 * math.pi / n / 48
                continue
            pans = mieux[1]
            break
        if tour > cote or n < ne * 1.2:
            n += 2
        else:
            ne += 1
    for q in pans:
        u = (x, x + L) if r.random() < 0.5 else (x + L, x)
        uv = [(u[0], y), (u[0], y + H), (u[1], y + H), (u[1], y)]
        if np.cross(q[2] - q[0], q[3] - q[1]) @ (sum(q) / 4 - C.c) < 0:
            q, uv = q[::-1], uv[::-1]
        N = np.cross(q[2] - q[0], q[3] - q[1])
        clair = teinte * (1.07 + 0.09 * N[1] / max(np.linalg.norm(N), 1e-6))      # le dessus, qui se voit contre le ciel, presque aussi clair que les touffes
        for q, uv in _fendre(q, uv, m.cibles) if m.cibles else [(q, uv)]:
            m.feuille(q, uv, clair, opaque=0.97, deux=False)
    return m


def frange(m, P, images, C, r, n, k=0.72, sortie=20.0, chute=9.0, y=-0.22):
    """Feuillage déchiqueté tout autour du dessous du cœur : vu d'en bas, ses pans droits ne se voient plus. n cartes, de « sortie » px vers dehors et « chute » px vers le bas."""
    h, dep, debut = math.acos(y), r.uniform(0, 6), len(m.f)
    for i in range(n):
        w = dep + 2 * math.pi * i / n
        o, e = np.array([math.cos(w), 0, math.sin(w)]), np.array([-math.sin(w), 0, math.cos(w)])
        p = C.point(np.array([[math.sin(h) * o[0], y, math.sin(h) * o[2]]]), k)[0]
        l = min(17.0, math.pi * np.linalg.norm((p - C.c) * (1, 0, 1)) / n * 1.30)
        x, yy, L, H = P.lieux[images[i % len(images)]]
        u = (x, x + L) if r.random() < 0.5 else (x + L, x)
        q = p + o * sortie * r.uniform(0.85, 1.15) - np.array([0, chute * r.uniform(0.7, 1.4), 0])
        m.feuille([p - e * l, q - e * l, q + e * l, p + e * l], [(u[0], yy + H * 0.52), (u[0], yy + H), (u[1], yy + H), (u[1], yy + H * 0.52)], 0.92, envers=0.95, opaque=0.5)
        for f in m.f[-2:]:
            f.touffe, f.vers = m.touffes, o
        m.touffes += 1
    m.frange = range(getattr(m, "frange", range(debut, debut)).start, len(m.f))                                   # jamais élaguée


# ------------------------------------------------------------------------------------------------ image de l'arbre entier (versions de loin)
@njit(cache=True)
def _trace(V, U, C, img, x0, y0, e, im, z):
    """Dessine des triangles vus de face (x à droite, y en haut, z vers l'œil) dans im [H, L, 4] ; e : points par pixel de modèle."""
    H, L = z.shape
    for t in range(V.shape[0]):
        a, b, c = V[t, 0], V[t, 1], V[t, 2]
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if d <= 1e-9:                                                    # vue de derrière
            continue
        i0 = max(0, int((min(a[0], b[0], c[0]) - x0) * e - 1))
        i1 = min(L, int((max(a[0], b[0], c[0]) - x0) * e + 2))
        j0 = max(0, int((y0 - max(a[1], b[1], c[1])) * e - 1))
        j1 = min(H, int((y0 - min(a[1], b[1], c[1])) * e + 2))
        for j in range(j0, j1):
            y = y0 - (j + 0.5) / e
            for i in range(i0, i1):
                x = x0 + (i + 0.5) / e
                v = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / d
                w = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / d
                u = 1 - v - w
                if u < 0 or v < 0 or w < 0:
                    continue
                q = u * a[2] + v * b[2] + w * c[2]
                if q <= z[j, i]:
                    continue
                tx = int(u * U[t, 0, 0] + v * U[t, 1, 0] + w * U[t, 2, 0])
                ty = int(u * U[t, 0, 1] + v * U[t, 1, 1] + w * U[t, 2, 1])
                tx = min(max(tx, 0), img.shape[1] - 1)
                ty = min(max(ty, 0), img.shape[0] - 1)
                if img[ty, tx, 3] < 0.5:
                    continue
                z[j, i] = q
                for k in range(3):
                    im[j, i, k] = img[ty, tx, k] * (u * C[t, 0, k] + v * C[t, 1, k] + w * C[t, 2, k])
                im[j, i, 3] = 1.0


def cadre(p, ppb):
    """Image d'un arbre vu de face : (largeur, hauteur en points, x0, x1, y0, y1 en pixels de modèle) pour les points p ; toujours centrée sur le pied."""
    e, y0 = ppb / 16.0, max(-2.0, p[:, 1].min())
    L, H = int(math.ceil(2 * max(8 - p[:, 0].min(), p[:, 0].max() - 8) * e / 2)) * 2, int(math.ceil((p[:, 1].max() - y0) * e))
    return L, H, 8 - L / 2 / e, 8 + L / 2 / e, y0, y0 + H / e


GAMMA = 2.2                                                              # le jeu réduit ses images en lumière vraie : nos moyennes aussi, sinon l'arbre de l'horizon est un quart trop sombre


def clarte(P, faces, tours=6):
    """Couleur moyenne (rouge, vert, bleu) du feuillage vu de côté, telle que le jeu la montre de loin."""
    s, n = np.zeros(3), 0
    q = Morceau()
    for k in range(tours):
        q.f = tourner([f for f in faces if f.mat != "bois"], angle=360 / tours * k + 7)
        im = portrait(P, q, 20, 1, brut=True)
        v = im[..., 3] >= 0.5
        s, n = s + (im[..., :3][v] ** GAMMA).sum(0), n + v.sum()
    return (s / max(n, 1)) ** (1 / GAMMA)


def surface(P, faces, tours=6):
    """Blocs carrés de feuillage que l'on voit, en moyenne : de côté, et de vingt degrés plus haut."""
    s, q, a = 0, Morceau(), math.radians(-20)
    for k in range(tours):
        l = tourner([f for f in faces if f.mat != "bois"], angle=360 / tours * k + 7)
        for pente in (False, True):
            if pente:
                for f in l:
                    y, z = f.p[:, 1].copy(), f.p[:, 2] - 8
                    f.p[:, 1], f.p[:, 2], f.n = y * math.cos(a) + z * math.sin(a), z * math.cos(a) - y * math.sin(a) + 8, None
            q.f = l
            s += (portrait(P, q, 10, 1, brut=True)[..., 3] >= 0.5).sum() / 100
    return s / (2 * tours)


def portrait(P, m, ppb=10, fin=4, brut=False):
    """Image de l'arbre entier vu de face, ombre comprise : (image H x L x 4, (x0, x1, y0, y1) en pixels de modèle)."""
    V, U, C = [], [], []
    for f in m.f:
        for t in ((0, 1, 2), (0, 2, 3))[:len(f.p) - 2]:
            V.append(f.p[list(t)])
            U.append(f.uv[list(t)])
            C.append(f.vc[list(t)])
    V, U, C = (np.ascontiguousarray(np.array(q, float)) for q in (V, U, C))
    e = ppb / 16.0
    L, H, x0, x1, y0, y1 = cadre(V.reshape(-1, 3), ppb)
    im, z = np.zeros((H * fin, L * fin, 4)), np.full((H * fin, L * fin), -1e9)
    _trace(V, U, C, np.ascontiguousarray(P.a.astype(float)), x0, y1, e * fin, im, z)
    if brut:                                                             # les points tels quels
        return im
    a = im[..., 3].reshape(H, fin, L, fin)
    cov = a.mean((1, 3))
    rgb = ((im[..., :3] ** GAMMA * im[..., 3:]).reshape(H, fin, L, fin, 3).sum((1, 3)) / np.maximum(a.sum((1, 3)), 1)[..., None]) ** (1 / GAMMA)
    plein = cov >= 0.45
    # couleur des trous : celle des feuilles voisines, plus sombre ; opacité faible dans la silhouette
    moy = rgb[plein].mean(0) if plein.any() else np.zeros(3)
    fond = rgb.copy()
    poids = cov.copy()
    for _ in range(4):
        q = np.pad(fond * poids[..., None], ((1, 1), (1, 1), (0, 0)))
        w = np.pad(poids, 1)
        s = sum(q[1 + a:q.shape[0] - 1 + a, 1 + b:q.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1))
        k = sum(w[1 + a:w.shape[0] - 1 + a, 1 + b:w.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1))
        fond = np.where(k[..., None] > 0, s / np.maximum(k, 1e-6)[..., None], moy)
        poids = np.minimum(1, k / 9 + 1e-3 * (k > 0))
    rgb = np.where(plein[..., None], rgb, fond * 0.85)
    al = np.where(plein, 1.0, np.where(cov > 0.02, 0.30 + 0.35 * cov, 0.0))
    return np.dstack([np.clip(rgb, 0, 1), np.where(plein, 1.0, np.minimum(al, 0.47))]), (x0, x1, y0, y1)


def croix(m, P, cle, boite, morceaux, angles=(0.0, math.pi / 2), centre=(8.0, 8.0), k=1.0):
    """Plans verticaux croisés qui portent l'image de l'arbre entier, coupés en (colonnes, lignes) ; chaque morceau est réduit à ce qu'il montre vraiment."""
    x, y, L, H = P.lieux[cle]
    x0, x1, y0, y1 = boite
    nc, nl = morceaux
    al = P.a[y:y + H, x:x + L, 3] >= 0.5
    for i in range(nc):
        for j in range(nl):
            c0, c1, l0, l1 = round(i * L / nc), round((i + 1) * L / nc), round(j * H / nl), round((j + 1) * H / nl)
            w = np.argwhere(al[l0:l1, c0:c1])
            if len(w) < 4:
                continue
            (j0, i0), (j1, i1) = w.min(0), w.max(0) + 1
            u0, u1, v0, v1 = (c0 + i0) / L, (c0 + i1) / L, (l0 + j0) / H, (l0 + j1) / H
            v0, v1 = (v0 if j0 > 0 else l0 / H), (v1 if j1 < l1 - l0 else l1 / H)
            for a in angles:
                d = np.array([math.cos(a), 0, math.sin(a)])
                q = [np.array([centre[0], y1 + (y0 - y1) * v, centre[1]]) + d * (x0 + (x1 - x0) * u - 8) * k for u, v in ((u0, v0), (u0, v1), (u1, v1), (u1, v0))]
                uv = [(x + L * u, y + H * v) for u, v in ((u0, v0), (u0, v1), (u1, v1), (u1, v0))]
                f = Face(q, uv)
                m.f += [f, f.verso()]
                m.genre += [2.0, 2.0]                                     # déjà éclairé
                m.op += [0, 0]


# ------------------------------------------------------------------------------------------------ cases
def _troncons(f, C, portee, assez=3):
    """La face coupée en travers de sa longueur, en « assez » morceaux au plus, chacun à portée d'une case ; None si c'est impossible."""
    if len(f.p) != 4:
        return None
    i, j = ((0, 3), (1, 2)) if np.linalg.norm(f.p[0] + f.p[3] - f.p[1] - f.p[2]) > np.linalg.norm(f.p[0] + f.p[1] - f.p[2] - f.p[3]) else ((0, 1), (3, 2))
    plages = []                                                          # part de la longueur (de 0 à 1) que chaque case peut porter
    for c in C:
        u = [0.0, 1.0]
        for s in range(2):
            for a, d, lo, hi in zip(f.p[i[s]], f.p[j[s]] - f.p[i[s]], c - portee, c + 16 + portee):
                if abs(d) < 1e-9:
                    u = u if lo - 1e-6 <= a <= hi + 1e-6 else [1.0, 0.0]
                else:
                    x = sorted(((lo - a) / d, (hi - a) / d))
                    u = [max(u[0], x[0]), min(u[1], x[1])]
        if u[1] - u[0] > 1e-3:
            plages.append(u)

    def avancer(l):                                                      # la case qui mène le plus loin, puis la suivante
        t = [0.0]
        while t[-1] < 1 - 1e-6:
            b = max([u[1] for u in l if u[0] <= t[-1] + 1e-6] or [0.0])
            if b <= t[-1] + 1e-3 or len(t) > assez:
                return None
            t.append(b)
        return t
    t, r = avancer(plages), avancer([[1 - u[1], 1 - u[0]] for u in plages])
    if t is None:
        return None
    if r and len(r) == len(t) == 3:                                      # deux morceaux : la coupe au milieu de ce qui est permis
        t[1] = (t[1] + 1 - r[1]) / 2
    o = []
    for a, b in zip(t, t[1:]):
        g = f.copie()
        g.touffe, g.vers = f.touffe, f.vers
        for x, y in ((g.p, f.p), (g.uv, f.uv), (g.vc, f.vc)):
            for s in range(2):
                x[i[s]], x[j[s]] = y[i[s]] + (y[j[s]] - y[i[s]]) * a, y[i[s]] + (y[j[s]] - y[i[s]]) * b
        o.append(g)
    return o


LARGE = 25.6                                                             # portée des rares faces qui ne tiennent nulle part autrement : une demi-case de plus que la marge du jeu


def tenir(faces, cases, portee):
    """Chaque face à portée d'une des cases figées de l'arbre. Une face un peu trop loin reste où elle est (la déplacer sortait la tige d'un sapin de l'arbre : un bâton
    noir à côté de la cime, 24/12), une face trop longue est coupée sur place ; à défaut seulement, elle est réduite et rapprochée."""
    C, faces, sortie = np.array(cases, float) * 16, list(faces), []
    e = max(portee, LARGE)
    for f in faces:
        lo, hi = f.p.min(0), f.p.max(0)
        l = None if ((C - e <= lo + 1e-6) & (C + 16 + e >= hi - 1e-6)).all(1).any() else _troncons(f, C, portee)
        sortie += l or [f]
    portee = e
    for f in sortie:
        for _ in range(12):
            lo, hi = f.p.min(0), f.p.max(0)
            if ((C - portee <= lo + 1e-6) & (C + 16 + portee >= hi - 1e-6)).all(1).any():
                break
            proche = C[np.argmin(((C + 8 - (lo + hi) / 2) ** 2).sum(1))] + 8
            f.p = f.p.mean(0) + (f.p - f.p.mean(0)) * 0.93 + np.clip(proche - f.p.mean(0), -2.5, 2.5)
    return sortie


def couper(m):
    """{case: faces} ; les cases du tronc existent toujours (collision) et portent d'abord ce qui est à leur portée. Marge du jeu hors de la case : 1,125 bloc."""
    r = repartir(m.f, portee=17.6, dabord=m.tronc, essais=16 if len(m.f) < 600 else 2, large=LARGE)
    for c in m.tronc:
        r.setdefault(c, [])
    return r
