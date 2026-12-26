"""Outils de dessin du cargo : faces à carreaux, boîtes, tubes, lancer de rayons. Repère du navire en blocs : x vers l'avant, y vers le haut (0 = dessus du dernier bloc d'eau,
Y 63 du monde), z vers tribord."""
import math

import numba as nb
import numpy as np

OPAQUE, DECALQUE, VERRE, LUMIERE = 0, 1, 2, 3


class Forme:
    def __init__(self, carreaux):
        self.T = carreaux
        self.noms = [n for n in carreaux if not n.startswith("*")]
        self.idx = {n: i for i, n in enumerate(self.noms)}
        self.groupes = {}
        for n in self.noms:                       # « coque_0 » … « coque_5 » : variantes de « coque »
            b, _, k = n.rpartition("_")
            if k.isdigit():
                self.groupes.setdefault(b, []).append(n)
        self.P, self.N, self.AB, self.C, self.M, self.Z, self.G = [], [], [], [], [], [], []
        self.zones = []
        self.solides = []        # boîtes solides (x0, y0, z0, x1, y1, z1)
        self.lueurs = []         # (face, lumière 0..1) : fenêtres allumées
        self.lampes = []         # (x, y, z, portée, zone)
        self.O = {}              # objets cuits (nom -> faces) ; vide quand on ne fait que le corps solide
        self.zone = "dehors"
        self.genre = OPAQUE
        self.teinte = (1, 1, 1)

    # ------------------------------------------------------------------ une face
    def quad(self, p, n, ab, mat, teinte=None, genre=None, zone=None):
        """p : 4 points, n : normale (3) ou une par sommet (4, 3), ab : place dans le carreau en fractions 0..1 (b vers le bas)."""
        z = zone or self.zone
        if z not in self.zones:
            self.zones.append(z)
        n = np.asarray(n, np.float64)
        if n.ndim == 1:
            n = np.repeat(n[None], 4, 0)
        self.P.append(np.asarray(p, np.float64))
        self.N.append(n)
        self.AB.append(np.asarray(ab, np.float64))
        self.C.append(teinte or self.teinte)
        self.M.append(self.idx[mat])
        self.Z.append(self.zones.index(z))
        self.G.append(self.genre if genre is None else genre)

    def variante(self, mat, i, j):
        L = self.groupes.get(mat)
        if not L or mat in self.idx:
            return mat
        return L[(i * 73856093 ^ j * 19349663 ^ (i * j) * 83492791) % 997 % len(L)]

    def poly(self, pts, u, v, mat, o=(0, 0, 0), pas=99.0, teinte=None, genre=None, zone=None, entier=False):
        """Polygone plan convexe (points dans le sens direct vu de dehors) ; u, v : axes de la matière dans l'espace (v vers le haut), en blocs.
        Coupé aux bords des carreaux et tous les « pas » blocs. entier : le carreau est étiré une seule fois sur la face."""
        pts = [np.asarray(p, np.float64) for p in pts]
        n = np.zeros(3)
        for i in range(len(pts)):
            n += np.cross(pts[i], pts[(i + 1) % len(pts)])
        l = np.linalg.norm(n)
        if l < 1e-9:
            return
        n /= l
        o, u, v = (np.asarray(k, np.float64) for k in (o, u, v))
        A = [np.array([(p - o) @ u, (p - o) @ v, *p]) for p in pts]
        a0, b0 = min(k[0] for k in A), min(k[1] for k in A)
        a1, b1 = max(k[0] for k in A), max(k[1] for k in A)
        m0 = mat if mat in self.idx else self.groupes[mat][0]
        L, H = self.T[m0][5:7]
        if entier:
            L, H = a1 - a0, b1 - b0
            for k in A:
                k[0] -= a0
                k[1] -= b0
            a1, b1, a0, b0 = a1 - a0, b1 - b0, 0.0, 0.0

        def coupes(x0, x1, T):
            s = {x0, x1}
            k = math.floor(x0 / T + 1e-6)
            while k * T < x1 - 1e-6:
                c = [k * T + j * T / max(1, math.ceil(T / pas - 1e-6)) for j in range(max(1, math.ceil(T / pas - 1e-6)))]
                s.update(q for q in c if x0 + 1e-3 < q < x1 - 1e-3)
                k += 1
            return sorted(s)

        ca, cb = coupes(a0, a1, L), coupes(b0, b1, H)
        for i in range(len(ca) - 1):
            Q = couper(couper(A, 0, ca[i], 1), 0, ca[i + 1], -1)
            if len(Q) < 3:
                continue
            for j in range(len(cb) - 1):
                R = couper(couper(Q, 1, cb[j], 1), 1, cb[j + 1], -1)
                if len(R) < 3:
                    continue
                ia, ib = math.floor((ca[i] + ca[i + 1]) / 2 / L), math.floor((cb[j] + cb[j + 1]) / 2 / H)
                m = self.variante(mat, ia, ib)
                k = 1
                while k < len(R) - 1:
                    q = [R[0], R[k], R[k + 1], R[k + 2] if k + 2 < len(R) else R[k + 1]]
                    self.quad([x[2:] for x in q], n, [(min(1, max(0, x[0] / L - ia)), 1 - min(1, max(0, x[1] / H - ib))) for x in q], m, teinte, genre, zone)
                    k += 2

    # ------------------------------------------------------------------ boîtes
    AXES = {"+x": ((0, 0, -1), (0, 1, 0)), "-x": ((0, 0, 1), (0, 1, 0)), "+z": ((1, 0, 0), (0, 1, 0)), "-z": ((-1, 0, 0), (0, 1, 0)),
            "+y": ((1, 0, 0), (0, 0, -1)), "-y": ((1, 0, 0), (0, 0, 1))}

    def boite(self, x0, y0, z0, x1, y1, z1, mat, solide=True, faces=None, sans="", pas=99.0, teinte=None, genre=None, zones=None, entier="", base=None):
        """Boîte droite. mat : une matière, ou {face: matière, "*": le reste} ; sans : faces à ne pas faire (« +x-y ») ; entier : faces où la matière est étirée une fois."""
        if solide:
            self.solides.append((x0, y0, z0, x1, y1, z1))
        F = {"+x": [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], "-x": [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)],
             "+z": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], "-z": [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)],
             "+y": [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], "-y": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]}
        for f in (faces or F):
            if f in sans:
                continue
            m = mat if isinstance(mat, str) else mat.get(f, mat.get("*"))
            if m is None:
                continue
            u, v = self.AXES[f]
            z = zones.get(f, zones.get("*")) if zones else None
            o = (0, base if base is not None else y0, 0) if f[1] != "y" else (0, 0, 0)
            self.poly(F[f], u, v, m, o, pas, teinte, genre, z, entier=(f in entier))

    def tournee(self, cx, y0, cz, l, h, e, angle, mat, solide=False, incline=0.0, **k):
        """Boîte tournée autour de la verticale (angle en degrés) puis penchée ; l suivant x, e suivant z, posée en y0, centrée en (cx, cz)."""
        a, b = math.radians(angle), math.radians(incline)
        A = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]) @ np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]])
        self.repere(A, (cx, y0, cz), lambda s: s.boite(-l / 2, 0, -e / 2, l / 2, h, e / 2, mat, solide=False, **k))
        if solide:
            q = np.array([A @ np.array(p) + (cx, y0, cz) for p in [(i * l / 2, j * h, m * e / 2) for i in (-1, 1) for j in (0, 1) for m in (-1, 1)]])
            self.solides.append((*q.min(0), *q.max(0)))

    def repere(self, A, o, f):
        """f dessine dans un repère tourné (matrice A) et déplacé (o)."""
        n = len(self.P)
        f(self)
        o = np.asarray(o, np.float64)
        for i in range(n, len(self.P)):
            self.P[i] = self.P[i] @ A.T + o
            self.N[i] = self.N[i] @ A.T

    # ------------------------------------------------------------------ tubes
    def tube(self, p, q, r, mat, cotes=8, bouts="", solide=False, r2=None, teinte=None, genre=None, zone=None, pas=99.0):
        """Tube de p à q (rayon r, r2 à l'autre bout) ; bouts : « p », « q », « pq ». Volumes francs : carré s'il est fin, six ou huit pans sinon."""
        k = max(r, r2 or 0)
        cotes = min(cotes, 4 if k < .2 else 6 if k < .55 else 8)
        p, q = np.asarray(p, np.float64), np.asarray(q, np.float64)
        d = q - p
        L = np.linalg.norm(d)
        if L < 1e-6:
            return
        w = d / L
        a = np.cross(w, (0, 1, 0) if abs(w[1]) < .9 else (1, 0, 0))
        a /= np.linalg.norm(a)
        b = np.cross(w, a)
        r2 = r if r2 is None else r2
        m0 = mat if mat in self.idx else self.groupes[mat][0]
        tl, th = self.T[m0][5:7]
        ns = max(1, math.ceil(L / min(pas, max(th, 4.0)) - 1e-6))
        tour = min(1.0, 2 * math.pi * max(r, r2) / tl)
        A = [2 * math.pi * k / cotes for k in range(cotes + 1)]
        D = [math.cos(t) * a + math.sin(t) * b for t in A]
        for i in range(ns):
            s0, s1 = i / ns, (i + 1) / ns
            r0, r1 = r + (r2 - r) * s0, r + (r2 - r) * s1
            P0, P1 = p + d * s0, p + d * s1
            m = self.variante(mat, i, int(abs(p[0]) * 7 + abs(p[2]) * 3))
            h = min(1.0, L / ns / th)
            for k in range(cotes):
                self.quad([P0 + D[k + 1] * r0, P1 + D[k + 1] * r1, P1 + D[k] * r1, P0 + D[k] * r0], [D[k + 1], D[k + 1], D[k], D[k]],
                          [(tour * (k + 1) / cotes, h), (tour * (k + 1) / cotes, 0), (tour * k / cotes, 0), (tour * k / cotes, h)], m, teinte, genre, zone)
        for bout, c, ray, s in (("p", p, r, -1), ("q", q, r2, 1)):
            if bout in bouts and ray > 1e-4:
                for k in range(0, cotes, 2):
                    J = [k, k + 1, min(k + 2, cotes)]
                    e = [c] + [c + D[j] * ray for j in J]
                    f = [(.5, .5)] + [(.5 + .45 * math.cos(A[j]) * min(1, ray / tl * 2), .5 + .45 * math.sin(A[j]) * min(1, ray / th * 2)) for j in J]
                    if s > 0:
                        e, f = [e[0], e[3], e[2], e[1]], [f[0], f[3], f[2], f[1]]
                    # sens direct vu de dehors
                    nn = np.cross(e[1] - e[0], e[2] - e[0])
                    if nn @ (w * s) < 0:
                        e, f = e[::-1], f[::-1]
                    self.quad(e, w * s, f, m0, teinte, genre, zone)
        if solide:
            k = max(r, r2) * .92
            e = np.sqrt(np.clip(1 - w * w, 0, 1)) * k
            lo, hi = np.minimum(p, q) - e, np.maximum(p, q) + e
            self.solides.append((*lo, *hi))

    def anneau(self, c, axe, R, r, mat, seg=14, cotes=6, teinte=None):
        """Tore (bouée, volant, pneu)."""
        seg, cotes = min(seg, 8), min(cotes, 4)
        c, w = np.asarray(c, np.float64), np.asarray(axe, np.float64)
        w /= np.linalg.norm(w)
        a = np.cross(w, (0, 1, 0) if abs(w[1]) < .9 else (1, 0, 0))
        a /= np.linalg.norm(a)
        b = np.cross(w, a)
        for i in range(seg):
            t0, t1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
            d0, d1 = math.cos(t0) * a + math.sin(t0) * b, math.cos(t1) * a + math.sin(t1) * b
            tt = teinte(i) if callable(teinte) else teinte
            for k in range(cotes):
                f0, f1 = 2 * math.pi * k / cotes, 2 * math.pi * (k + 1) / cotes
                n = [math.cos(f0) * d0 + math.sin(f0) * w, math.cos(f0) * d1 + math.sin(f0) * w, math.cos(f1) * d1 + math.sin(f1) * w, math.cos(f1) * d0 + math.sin(f1) * w]
                q = [c + d0 * R + n[0] * r, c + d1 * R + n[1] * r, c + d1 * R + n[2] * r, c + d0 * R + n[3] * r]
                if np.cross(q[1] - q[0], q[2] - q[0]) @ (n[0] + n[2]) < 0:
                    q, n = q[::-1], n[::-1]
                self.quad(q, n, [(.1, .1), (.4, .1), (.4, .4), (.1, .4)], mat, tt)

    # ------------------------------------------------------------------ objets cuits
    def objet(self, o, pos, tour=0.0, teinte=None, miroir=False, zone=None, echelle=1.0, incline=None):
        """Pose un objet cuit (o : nom, faces, taille de son image) en pos, tourné de « tour » degrés autour de la verticale (0 : comme il est modelé)."""
        a = math.radians(tour)
        A = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]) * echelle
        if incline is not None:
            A = A @ incline
        S = np.diag([-1.0 if miroir else 1.0, 1, 1])
        P, N = o["P"] @ (A @ S).T + np.asarray(pos, float), o["N"] @ (A @ S).T / echelle
        AB = o["U"] / np.array(o["taille"], float)
        for p, n, ab, l in zip(P, N, AB, o["lum"]):
            if miroir:
                p, n, ab = p[::-1], n[::-1], ab[::-1]
            self.quad(p, n, ab, o["nom"], teinte, LUMIERE if l else None, zone)

    TOUR = {"+z": 0, "+x": 90, "-z": 180, "-x": -90}

    def cuit(self, nom, pos, face=0, **k):
        """Objet cuit par son nom ; face : côté du navire où regarde son avant, ou un angle. Sans effet s'il n'est pas chargé (corps solide seul)."""
        if nom in self.O:
            self.objet(self.O[nom], pos, self.TOUR.get(face, face), **k)

    def plein(self, *b):
        """Boîte solide sans dessin."""
        self.solides.append(b)

    # ------------------------------------------------------------------ rangement
    def tableaux(self):
        P, N, AB = np.array(self.P, np.float32), np.array(self.N, np.float32), np.array(self.AB, np.float32)
        M = np.array(self.M, np.int32)
        t = np.array([self.T[n][1:5] for n in self.noms], np.float32)
        im = np.array([0 if self.T[n][0] == "dehors" else 1 for n in self.noms], np.int32)
        W = np.array([self.T["*dehors"], self.T["*dedans"]], np.float32)
        UV = np.empty_like(AB)
        r = t[M]
        s = W[im[M]]
        UV[..., 0] = (r[:, None, 0] + AB[..., 0] * r[:, None, 2]) / s[:, None, 0]
        UV[..., 1] = (r[:, None, 1] + AB[..., 1] * r[:, None, 3]) / s[:, None, 1]
        s = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1])
        q = np.linalg.norm(s, axis=1) > 1e-7
        faux = q & ((s * N.mean(1)).sum(1) < -1e-7)
        for t in (P, N, UV):                                          # petites pièces dessinées à l'envers : retournées
            t[faux] = t[faux][:, ::-1]
        P, N, UV, M = P[q], N[q], UV[q], M[q]                          # faces sans surface retirées
        c, z, g = (np.array(x)[q] for x in (self.C, self.Z, self.G))
        rang = np.cumsum(q) - 1
        return dict(P=P, N=N, UV=UV, C=c.astype(np.float32), I=im[M], Z=z.astype(np.int32), G=g.astype(np.int32), M=M, lueurs=[(int(rang[i]), v) for i, v in self.lueurs], troue=self.idx["caillebotis"], zone_dehors=self.zones.index("dehors"),
                    coques=[self.idx[n] for g in ("coque", "carene") for n in self.groupes[g]])


def couper(Q, axe, val, sens):
    """Polygone gardé du côté sens (+1 : axe >= val)."""
    R = []
    n = len(Q)
    for i in range(n):
        a, b = Q[i], Q[(i + 1) % n]
        da, db = (a[axe] - val) * sens, (b[axe] - val) * sens
        if da >= -1e-7:
            R.append(a)
        if (da > 1e-7 and db < -1e-7) or (da < -1e-7 and db > 1e-7):
            R.append(a + (b - a) * (da / (da - db)))
    # points confondus
    S = []
    for p in R:
        if not S or np.abs(p[2:] - S[-1][2:]).max() > 1e-6:
            S.append(p)
    if len(S) > 1 and np.abs(S[0][2:] - S[-1][2:]).max() <= 1e-6:
        S.pop()
    return S


# ====================================================================== rayons (arbre de boîtes)
@nb.njit(cache=True)
def _arbre(lo, hi, c, ordre, taille):
    n = len(ordre)
    nlo, nhi = np.empty((2 * n + 2, 3), np.float32), np.empty((2 * n + 2, 3), np.float32)
    deb, fin, droite = np.empty(2 * n + 2, np.int32), np.empty(2 * n + 2, np.int32), np.zeros(2 * n + 2, np.int32)
    pile = [(0, 0, n)]
    nn = 1
    while pile:
        k, a, b = pile.pop()
        for d in range(3):
            nlo[k, d], nhi[k, d] = 1e9, -1e9
        mlo, mhi = np.full(3, 1e9), np.full(3, -1e9)
        for i in range(a, b):
            t = ordre[i]
            for d in range(3):
                nlo[k, d] = min(nlo[k, d], lo[t, d])
                nhi[k, d] = max(nhi[k, d], hi[t, d])
                mlo[d] = min(mlo[d], c[t, d])
                mhi[d] = max(mhi[d], c[t, d])
        deb[k], fin[k] = a, b
        if b - a <= taille:
            continue
        ax = 0
        for d in range(1, 3):
            if mhi[d] - mlo[d] > mhi[ax] - mlo[ax]:
                ax = d
        q = ordre[a:b]
        s = np.argsort(c[q, ax])
        ordre[a:b] = q[s]
        m = (a + b) // 2
        droite[k] = nn
        pile.append((nn, a, m))
        pile.append((nn + 1, m, b))
        nn += 2
    return nlo[:nn], nhi[:nn], deb[:nn], fin[:nn], droite[:nn]


@nb.njit(cache=True, fastmath=True)
def touche(T, nlo, nhi, deb, fin, droite, ordre, o0, o1, o2, d0, d1, d2, tmax):
    """Le rayon touche-t-il un triangle avant tmax ?"""
    i0, i1, i2 = 1 / (d0 if abs(d0) > 1e-9 else 1e-9), 1 / (d1 if abs(d1) > 1e-9 else 1e-9), 1 / (d2 if abs(d2) > 1e-9 else 1e-9)
    pile = np.empty(64, np.int32)
    pile[0] = 0
    n = 1
    while n:
        n -= 1
        k = pile[n]
        a, b = (nlo[k, 0] - o0) * i0, (nhi[k, 0] - o0) * i0
        t0, t1 = min(a, b), max(a, b)
        a, b = (nlo[k, 1] - o1) * i1, (nhi[k, 1] - o1) * i1
        t0, t1 = max(t0, min(a, b)), min(t1, max(a, b))
        a, b = (nlo[k, 2] - o2) * i2, (nhi[k, 2] - o2) * i2
        t0, t1 = max(t0, min(a, b)), min(t1, max(a, b))
        if t1 < max(t0, 0) or t0 > tmax:
            continue
        if droite[k]:
            pile[n] = droite[k]
            pile[n + 1] = droite[k] + 1
            n += 2
            continue
        for i in range(deb[k], fin[k]):
            t = ordre[i]
            e10, e11, e12 = T[t, 3], T[t, 4], T[t, 5]
            e20, e21, e22 = T[t, 6], T[t, 7], T[t, 8]
            p0, p1, p2 = d1 * e22 - d2 * e21, d2 * e20 - d0 * e22, d0 * e21 - d1 * e20
            det = e10 * p0 + e11 * p1 + e12 * p2
            if abs(det) < 1e-9:
                continue
            f = 1 / det
            s0, s1, s2 = o0 - T[t, 0], o1 - T[t, 1], o2 - T[t, 2]
            u = (s0 * p0 + s1 * p1 + s2 * p2) * f
            if u < 0 or u > 1:
                continue
            q0, q1, q2 = s1 * e12 - s2 * e11, s2 * e10 - s0 * e12, s0 * e11 - s1 * e10
            v = (d0 * q0 + d1 * q1 + d2 * q2) * f
            if v < 0 or u + v > 1:
                continue
            w = (e20 * q0 + e21 * q1 + e22 * q2) * f
            if 1e-4 < w < tmax:
                return True
    return False


def arbre(P):
    """Triangles des quads P (n, 4, 3) et leur arbre."""
    T = np.concatenate([P[:, [0, 1, 2]], P[:, [0, 2, 3]]], 0).astype(np.float32)
    T = T[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-8]
    lo, hi = T.min(1), T.max(1)
    ordre = np.arange(len(T), dtype=np.int64)
    A = _arbre(lo, hi, (lo + hi) / 2, ordre, 4)
    E = np.concatenate([T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]], 1)
    return (E, *A, ordre)
