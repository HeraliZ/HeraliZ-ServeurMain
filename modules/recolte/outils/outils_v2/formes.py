#!/usr/bin/env python3
"""Formes des trois outils de récolte (hache, pioche, hache-pioche), écrites une fois et échantillonnées deux fois : finement pour
le modèle détaillé qui est photographié (cuisson.py, Blender), et en peu de facettes pour le jeu.

Mesures en mètres, manche vers +y depuis y = 0, tranchant de la hache vers +x (pointe de la pioche vers -x), épaisseur en z :
mêmes longueurs, mêmes prises (6 et 34 cm) et mêmes bouts qui frappent que les modèles en cubes du 15/11."""
import math

import numpy as np


# ------------------------------------------------------------------------------------------------------------ courbes

def courbe(xs, ys):
    """Courbe douce qui passe par les points sans les dépasser (Fritsch-Carlson) ; ys : nombres ou vecteurs."""
    x = np.asarray(xs, float)
    y = np.asarray(ys, float)
    seul = y.ndim == 1
    if seul:
        y = y[:, None]
    h = np.diff(x)
    d = np.diff(y, axis=0) / h[:, None]
    m = np.zeros_like(y)
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        a, b = d[i - 1], d[i]
        with np.errstate(divide="ignore", invalid="ignore"):
            v = (w1 + w2) / (w1 / a + w2 / b)
        m[i] = np.where(a * b > 0, v, 0.0)

    def f(t):
        t = np.asarray(t, float)
        q = np.atleast_1d(t)
        i = np.clip(np.searchsorted(x, q, side="right") - 1, 0, len(x) - 2)
        u = ((np.clip(q, x[0], x[-1]) - x[i]) / h[i])[:, None]
        hh = h[i][:, None]
        r = ((2 * u ** 3 - 3 * u ** 2 + 1) * y[i] + (u ** 3 - 2 * u ** 2 + u) * hh * m[i]
             + (-2 * u ** 3 + 3 * u ** 2) * y[i + 1] + (u ** 3 - u ** 2) * hh * m[i + 1])
        if seul:
            r = r[:, 0]
        return r[0] if t.ndim == 0 else r
    return f


def norme(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


# ------------------------------------------------------------------------------------------------------------ facettes du jeu

class Face:
    """Un quadrilatère du jeu : 4 points, 4 normales, place dans sa carte (mètres), carte, groupe ; jumelle : partage la texture
    d'une autre face (l'autre côté de la lame), donc pas photographiée."""
    __slots__ = ("p", "photo", "n", "c", "carte", "groupe", "jumelle", "uv")

    def __init__(self, p, n, c, carte, groupe, jumelle=False):
        self.p, self.n, self.c = np.asarray(p, float), norme(n), np.asarray(c, float)
        self.carte, self.groupe, self.jumelle = carte, groupe, jumelle
        self.uv = None
        # sens direct vu de dehors
        g = np.cross(self.p[1] - self.p[0], self.p[2] - self.p[0]) + np.cross(self.p[2] - self.p[0], self.p[3] - self.p[0])
        if g @ self.n.mean(0) < 0:
            self.p, self.n, self.c = self.p[::-1], self.n[::-1], self.c[::-1]


def miroir_z(faces):
    """Les mêmes faces de l'autre côté (z opposé), qui partagent leur texture."""
    s = np.array([1, 1, -1.0])
    return [Face(f.p * s, f.n * s, f.c, f.carte, f.groupe, True) for f in faces]


# ------------------------------------------------------------------------------------------------------------ manche

class Manche:
    """Manche ovale : milieu x(y), demi-largeurs selon x et z."""

    def __init__(self, ys, cx, rx, rz, expo=2.0):
        self.cx, self.rx, self.rz = courbe(ys, cx), courbe(ys, rx), courbe(ys, rz)
        self.expo = expo

    def point(self, y, a, dr=0.0):
        """Point de la surface à la hauteur y, à l'angle a (0 : +x), grossi de dr."""
        c, s = np.cos(a), np.sin(a)
        e = 2.0 / self.expo
        x = self.cx(y) + (self.rx(y) + dr) * np.sign(c) * np.abs(c) ** e
        z = (self.rz(y) + dr) * np.sign(s) * np.abs(s) ** e
        return np.stack(np.broadcast_arrays(x, y, z), -1)

    def tour(self, y):
        a, b = self.rx(y), self.rz(y)
        return math.pi * (3 * (a + b) - np.sqrt((3 * a + b) * (a + 3 * b)))


def tube_jeu(m, ys, surs, carte="manche", groupe="manche", n=8, dephase=0.5, bas=True, haut=True, carte_bas="bas", carte_haut="haut",
             l_carte=None, tour=None):
    """Manche en n pans : anneaux aux hauteurs ys, grossis de surs (ruban). Normales douces : le manche paraît rond."""
    ys, surs = np.asarray(ys, float), np.asarray(surs, float)
    a = 2 * math.pi * (np.arange(n + 1) + dephase) / n
    k = 1.0 / (1 - 0.5 * (1 - math.cos(math.pi / n)))          # pans à mi-chemin entre dedans et dehors : même grosseur à l'œil
    rings = []
    for y, s in zip(ys, surs):
        c = np.array([m.cx(y), y, 0.0])
        rings.append(c + (m.point(np.full(n + 1, y), a, s) - c) * np.array([k, 1, k]))
    tour = tour or max(m.tour(y) for y in ys)
    v = tour * np.arange(n + 1) / n
    faces = []
    for i in range(len(ys) - 1):
        for j in range(n):
            q = [rings[i][j], rings[i + 1][j], rings[i + 1][j + 1], rings[i][j + 1]]
            nor = []
            for (ii, jj) in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                nor.append(_normale_tube(m, ys[ii], a[jj], ys, ii, surs))
            faces.append(Face(q, nor, [(ys[i], v[j]), (ys[i + 1], v[j]), (ys[i + 1], v[j + 1]), (ys[i], v[j + 1])], carte, groupe))
    for (fait, i, sens, c) in ((bas, 0, -1.0, carte_bas), (haut, len(ys) - 1, 1.0, carte_haut)):
        if not fait:
            continue
        r = rings[i][:n]
        nn = np.array([0, sens, 0])
        for (p0, p1, p2, p3) in bouchon(n):
            q = [r[p0], r[p1], r[p2], r[p3]]
            faces.append(Face(q, [nn] * 4, [(p[0] - m.cx(ys[i]), p[2]) for p in q], c, groupe))
    return faces


def bouchon(n):
    """Quadrilatères qui ferment un polygone de n points."""
    out = []
    i, j = 0, n - 1
    while j - i >= 3:
        out.append((i, i + 1, j - 1, j))
        i, j = i + 1, j - 1
    if j - i == 2:
        out.append((i, i + 1, j, j))
    return out


def _normale_tube(m, y, a, ys, i, surs):
    """Normale du manche à la hauteur y, à l'angle a, tournée vers le dehors ; près d'un ressaut (bord du ruban), la pente générale."""
    j0, j1 = max(0, i - 1), min(len(ys) - 1, i + 1)
    tour = m.point(y, a + 0.02) - m.point(y, a - 0.02)
    p0, p1 = m.point(ys[j0], a, surs[j0]), m.point(ys[j1], a, surs[j1])
    if abs(ys[j1] - ys[j0]) < 0.03:
        p0, p1 = m.point(y - 0.004, a), m.point(y + 0.004, a)
    n = np.cross(p1 - p0, tour)
    return n if n @ np.array([math.cos(a), 0, math.sin(a)]) >= 0 else -n


# ------------------------------------------------------------------------------------------------------------ tête de hache

class Lame:
    """Tête de hache par stations (s) de la nuque (0) au tranchant (dernière) : ligne du haut, ligne du bas, courbure de la station,
    demi-épaisseur, rayon des arêtes. t : 0 en haut, 1 en bas."""

    def __init__(self, stations, yh):
        self.s = [k[0] for k in stations]
        self.haut = courbe(self.s, [k[1] for k in stations])
        self.bas = courbe(self.s, [k[2] for k in stations])
        self.ventre = courbe(self.s, [k[3] for k in stations])
        self.ep = courbe(self.s, [k[4] for k in stations])
        self.ar = courbe(self.s, [k[5] for k in stations])
        self.yh = yh

    def plan(self, s, t):
        """Point (x, y) de la station s à la hauteur t (0 à 1)."""
        T, B = self.haut(s), self.bas(s)
        t = np.asarray(t, float)
        p = T + (B - T) * t[..., None]
        p = p + np.stack([self.ventre(s) * 4 * t * (1 - t), np.zeros_like(t)], -1)
        p[..., 1] += self.yh
        return p

    def longueur(self, s):
        return float(np.linalg.norm(self.haut(s) - self.bas(s)))


def lame_jeu(L, stations, ts, carte="lame", carte_haut="dessus", carte_bas="dessous", groupe="tete", biseau=1, nuque="nuque"):
    """Facettes d'une tête de hache. stations : valeurs de s ; ts : hauteurs (0..1) des points de chaque station (celles du
    tranchant suivent sa courbe). biseau : nombre de segments affûtés à la fin (normales à eux, arête nette)."""
    faces = []
    N = len(stations)

    def cotes(i):
        """Points (x, y, z) de la joue +z de la station i, du haut vers le bas."""
        s = stations[i]
        H = L.longueur(s)
        a = L.ar(s) / max(H, 1e-6)
        t = a + (1 - 2 * a) * np.asarray(ts[i], float)
        p = L.plan(s, t)
        return np.concatenate([p, np.full((len(t), 1), L.ep(s))], 1), t

    def normale(s, t, fin):
        """Normale de la joue +z ; fin : biseau affûté."""
        s0, s1 = (stations[N - 1 - biseau], stations[N - 1]) if fin else (max(L.s[0], s - 0.25), min(stations[N - 1 - biseau], s + 0.25))
        if s1 - s0 < 1e-6:
            s0 = s1 - 0.25
        a, b = L.plan(s0, np.array(t)), L.plan(s1, np.array(t))
        da = np.array([*(b - a), L.ep(s1) - L.ep(s0)])
        dv = np.array([*(L.plan(s, np.array(min(1.0, t + 0.05))) - L.plan(s, np.array(max(0.0, t - 0.05)))), 0.0])
        n = np.cross(dv, da)
        return n if n[2] > 0 else -n

    cols = [cotes(i) for i in range(N)]
    for i in range(N - 1):
        (P, tp), (Q, tq) = cols[i], cols[i + 1]
        fin = i >= N - 1 - biseau
        a = b = 0
        # avance le long des deux colonnes : quadrilatères, triangles quand l'une a plus de points
        while a < len(P) - 1 or b < len(Q) - 1:
            na, nb = min(a + 1, len(P) - 1), min(b + 1, len(Q) - 1)
            if na > a and nb > b and abs(tp[na] - tq[nb]) > 0.12:
                if tp[na] < tq[nb]:
                    nb = b
                else:
                    na = a
            q = [P[a], Q[b], Q[nb], P[na]]
            tt = [tp[a], tq[b], tq[nb], tp[na]]
            ss = [stations[i], stations[i + 1], stations[i + 1], stations[i]]
            faces.append(Face(q, [normale(s, t, fin) for s, t in zip(ss, tt)], [p[:2] - (0, L.yh) for p in q], carte, groupe))
            a, b = na, nb
    # arêtes cassées en haut et en bas, puis dessus et dessous
    dessus = []
    for (cote, c2, vy) in ((0, carte_haut, 1.0), (-1, carte_bas, -1.0)):
        long_ = 0.0
        for i in range(N - 1):
            P, Q = cols[i][0][cote], cols[i + 1][0][cote]
            si, sj = stations[i], stations[i + 1]
            Pl, Ql = L.plan(si, np.array(0.0 if cote == 0 else 1.0)), L.plan(sj, np.array(0.0 if cote == 0 else 1.0))
            zi, zj = max(0.0, L.ep(si) - L.ar(si)), max(0.0, L.ep(sj) - L.ar(sj))
            A, B = np.array([*Pl, zi]), np.array([*Ql, zj])
            d = norme(np.array([*(Ql - Pl), 0.0]))
            nh = np.array([-d[1], d[0], 0.0]) * vy
            nh = nh if nh[1] * vy > 0 else -nh
            fin = i >= N - 1 - biseau
            np_, nq = normale(si, 0.0 if cote == 0 else 1.0, fin), normale(sj, 0.0 if cote == 0 else 1.0, fin)
            if L.ar(si) > 1e-5 or L.ar(sj) > 1e-5:
                q = [P, Q, B, A]
                faces.append(Face(q, [np_, nq, nh, nh], [p[:2] - (0, L.yh) for p in q], carte, groupe))
            l1 = long_ + float(np.linalg.norm(Ql - Pl))
            if zi > 1e-6 or zj > 1e-6:
                q = [A, B, B * (1, 1, -1), A * (1, 1, -1)]
                dessus.append(Face(q, [nh] * 4, [(long_, p[2]) for p in (q[0],)] + [(l1, q[1][2]), (l1, q[2][2]), (long_, q[3][2])], c2, groupe))
            long_ = l1
    faces = faces + miroir_z(faces) + dessus
    # nuque (face du marteau) : huit points
    P = cols[0][0]
    s0 = stations[0]
    zi = max(0.0, L.ep(s0) - L.ar(s0))
    Th, Bb = L.plan(s0, np.array(0.0)), L.plan(s0, np.array(1.0))
    poly = [np.array([*Th, zi]), P[0], P[-1], np.array([*Bb, zi]), np.array([*Bb, -zi]), P[-1] * (1, 1, -1), P[0] * (1, 1, -1), np.array([*Th, -zi])]
    for k in bouchon(8):
        q = [poly[j] for j in k]
        faces.append(Face(q, [(-1, 0, 0)] * 4, [(p[2], p[1] - L.yh) for p in q], nuque, groupe))
    return faces


# ------------------------------------------------------------------------------------------------------------ bras de pioche

class Bras:
    """Bras courbe d'une pioche : milieu c(k) (x, y), demi-hauteur h(k), demi-largeur d(k) (z), arête cassée a(k)."""

    def __init__(self, milieu, ks, h, d, a):
        self.c = milieu
        self.h, self.d, self.a = courbe(ks, h), courbe(ks, d), courbe(ks, a)

    def repere(self, k):
        e = 1e-3
        t = norme(np.asarray(self.c(min(1.0, k + e))) - np.asarray(self.c(max(0.0, k - e))))
        n = np.array([-t[1], t[0]])
        return t, n if n[1] > 0 else -n

    def section(self, k):
        """Huit points de la section, depuis le dessus côté +z, dans le sens dessus, +z, dessous, -z."""
        t, n = self.repere(k)
        c, h, d = np.asarray(self.c(k)), self.h(k), self.d(k)
        a = min(self.a(k), h * 0.95, d * 0.95)
        loc = [(h, d - a), (h - a, d), (-(h - a), d), (-h, d - a), (-h, -(d - a)), (-(h - a), -d), (h - a, -d), (h, -(d - a))]
        return np.array([[*(c + n * u), v] for u, v in loc]), n


def bras_jeu(B, ks, carte, groupe="tete", miroir=True):
    """Facettes d'un bras : dessus, dessous, joues, arêtes cassées ; les pans sans largeur ne sont pas écrits. Le côté -z partage la
    texture du côté +z ; dessus et dessous sont entiers."""
    faces = []
    S = [B.section(k) for k in ks]
    lg = [0.0]
    for i in range(1, len(ks)):
        lg.append(lg[-1] + float(np.linalg.norm(np.asarray(B.c(ks[i])) - np.asarray(B.c(ks[i - 1])))))
    # largeurs déroulées : dessus (moitié), arête, joue, arête, dessous (moitié)
    hm, dm, am = max(B.h(k) for k in ks), max(B.d(k) for k in ks), max(B.a(k) for k in ks)

    def nor(i, j):
        P, n = S[i]
        up = np.array([n[0], n[1], 0.0])
        lat = np.array([0, 0, 1.0])
        i0, i1 = max(0, i - 1), min(len(ks) - 1, i + 1)
        # pente du dessus et de la joue le long du bras
        def pente(j_):
            d = S[i1][0][j_] - S[i0][0][j_]
            return d
        if j in (0, 7):
            v = np.cross(pente(j), lat)
            return v if v @ up > 0 else -v
        if j in (3, 4):
            v = np.cross(pente(j), lat)
            return v if v @ up < 0 else -v
        v = np.cross(pente(j), up)
        s = 1.0 if j in (1, 2) else -1.0
        return v if v[2] * s > 0 else -v

    def bande(j0, j1, v0, v1, jum):
        for i in range(len(ks) - 1):
            P, Q = S[i][0], S[i + 1][0]
            q = [P[j0], Q[j0], Q[j1], P[j1]]
            if np.linalg.norm(q[0] - q[3]) < 1e-5 and np.linalg.norm(q[1] - q[2]) < 1e-5:
                continue
            c = [(lg[i], v0(i, 0)), (lg[i + 1], v0(i + 1, 0)), (lg[i + 1], v1(i + 1, 0)), (lg[i], v1(i, 0))]
            faces.append(Face(q, [nor(i, j0), nor(i + 1, j0), nor(i + 1, j1), nor(i, j1)], c, carte + jum[1], groupe, jum[0]))

    H = lambda i: float(B.h(ks[i]))
    D = lambda i: float(B.d(ks[i]))
    A = lambda i: float(min(B.a(ks[i]), H(i) * 0.95, D(i) * 0.95))
    # joue et ses deux arêtes, vues de côté (hauteur projetée)
    for (j0, j1, u0, u1) in ((0, 1, lambda i, _: H(i), lambda i, _: H(i) - A(i)), (1, 2, lambda i, _: H(i) - A(i), lambda i, _: -(H(i) - A(i))),
                             (2, 3, lambda i, _: -(H(i) - A(i)), lambda i, _: -H(i))):
        bande(j0, j1, u0, u1, (False, "_cote"))
    for (j0, j1, u0, u1) in ((7, 6, lambda i, _: H(i), lambda i, _: H(i) - A(i)), (6, 5, lambda i, _: H(i) - A(i), lambda i, _: -(H(i) - A(i))),
                             (5, 4, lambda i, _: -(H(i) - A(i)), lambda i, _: -H(i))):
        bande(j0, j1, u0, u1, (True, "_cote"))
    bande(0, 7, lambda i, _: D(i) - A(i), lambda i, _: -(D(i) - A(i)), (False, "_dessus"))
    bande(3, 4, lambda i, _: D(i) - A(i), lambda i, _: -(D(i) - A(i)), (False, "_dessous"))
    # bout
    P = S[-1][0]
    if np.linalg.norm(P[0] - P[3]) > 2.5e-3 and np.linalg.norm(P[1] - P[6]) > 2.5e-3:
        t, _ = B.repere(1.0)
        for k in bouchon(8):
            q = [P[j] for j in k]
            faces.append(Face(q, [(*t, 0.0)] * 4, [(p[2], (p[:2] - np.asarray(B.c(1.0))) @ B.repere(1.0)[1]) for p in q], carte + "_bout", groupe))
    return faces


# ------------------------------------------------------------------------------------------------------------ douille (œil de la pioche)

class Douille:
    """Douille autour du manche : demi-largeurs x et z selon y, section entre l'ovale et le carré arrondi."""

    def __init__(self, ys, rx, rz, expo=3.4, cx=0.0):
        self.ys = ys
        self.rx, self.rz, self.expo, self.x0 = courbe(ys, rx), courbe(ys, rz), expo, cx

    def point(self, y, a, dr=0.0):
        c, s = np.cos(a), np.sin(a)
        e = 2.0 / self.expo
        return np.stack(np.broadcast_arrays(self.x0 + (self.rx(y) + dr) * np.sign(c) * np.abs(c) ** e, y,
                                            (self.rz(y) + dr) * np.sign(s) * np.abs(s) ** e), -1)


ANGLES8 = np.radians([24, 66, 114, 156, 204, 246, 294, 336, 384])          # pans : grands sur +-x et +-z, coins cassés


def douille_jeu(D, ys, carte="douille", groupe="tete", couronne_haut=True, couronne_bas=True, dedans=(0.017, 0.014), nettes=()):
    """Facettes d'une douille à huit pans : une moitié (z >= 0) photographiée, l'autre jumelle ; couronnes du dessus et du dessous."""
    a = ANGLES8
    faces = []
    rings = [D.point(np.full(9, y), a) for y in ys]
    # déroulé : angle -> mètres, à la grosseur du milieu
    R = max(max(float(D.rx(y)), float(D.rz(y))) for y in ys)
    dv = [0.0]
    for j in range(8):
        dv.append(dv[-1] + float(np.linalg.norm(rings[len(ys) // 2][j + 1] - rings[len(ys) // 2][j])))

    def nor(i, j, k):
        """Normale au point j de l'anneau i, pour le pan k : pans plats, légèrement adoucis vers les coins."""
        m = (a[k] + a[k + 1]) / 2
        pan = np.array([math.cos(m), 0, math.sin(m)])
        i0, i1 = max(0, i - 1), min(len(ys) - 1, i + 1)
        if i in nettes:
            i0 = i1 = i
        pente = (rings[i1][j] - rings[i0][j])
        if np.linalg.norm(pente) < 1e-9:
            pente = np.array([0, 1.0, 0])
        coin = np.array([math.cos(a[j]), 0, math.sin(a[j])])
        n = norme(pan * 0.72 + coin * 0.28)
        p = norme(pente)
        return n - p * (n @ p)

    for i in range(len(ys) - 1):
        for j in range(8):
            q = [rings[i][j], rings[i + 1][j], rings[i + 1][j + 1], rings[i][j + 1]]
            faces.append(Face(q, [nor(i, j, j), nor(i + 1, j, j), nor(i + 1, j + 1, j), nor(i, j + 1, j)],
                              [(ys[i], dv[j]), (ys[i + 1], dv[j]), (ys[i + 1], dv[j + 1]), (ys[i], dv[j + 1])], carte, groupe))
    for (fait, i, s, c) in ((couronne_haut, len(ys) - 1, 1.0, "_haut"), (couronne_bas, 0, -1.0, "_bas")):
        if not fait:
            continue
        r = rings[i][:8]
        for k in bouchon(8):
            q = [r[j] for j in k]
            faces.append(Face(q, [(0, s, 0)] * 4, [(p[0], p[2]) for p in q], carte + c, groupe))
    return faces
