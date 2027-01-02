"""Formes des bases, version 5 : des quadrilatères, chacun avec son image, sa teinte et sa case dans l'image de lumière.

Repère : x vers l'est, y vers le haut, z vers le sud ; un bloc = 1. Un quadrilatère se donne vu de face : haut gauche, bas gauche, bas droite, haut droite."""
import math
from contextlib import contextmanager

import numpy as np

PLEIN, DECOUPE, VERRE, LAMPE = 0, 1, 2, 3
BLANC = (1.0, 1.0, 1.0)
LARGES = {"tole_onde", "persienne", "grille"}                            # images sans motif en largeur
UNIES = {"peint", "mur_creme", "tissu", "terre", "soubassement", "vitre"}                # images sans motif à caler : étirées plutôt que répétées


def hexa(c):
    return tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)) if isinstance(c, str) else tuple(c)


def rot(axe, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axe], float)


class Modele:
    def __init__(self, tailles):
        """tailles : {image: (largeur, hauteur) en blocs}"""
        self.t, self.q = tailles, []
        self.R, self.T = np.eye(3), np.zeros(3)
        self.lot = None                                                  # mur percé : une seule case de lumière pour tous ses morceaux
        self.genre, self.dens, self.gain, self.groupe = PLEIN, 12, 1.0, "dehors"

    @contextmanager
    def en(self, d=(0, 0, 0), y=0, x=0, z=0):
        """Repère déplacé de d puis tourné (degrés) autour de ses axes."""
        R, T = self.R, self.T
        self.T = T + R @ np.array(d, float)
        self.R = R @ rot("y", y) @ rot("x", x) @ rot("z", z)
        yield self
        self.R, self.T = R, T

    @contextmanager
    def avec(self, **k):
        """genre, dens (points de lumière par bloc), gain, groupe : le temps d'un bloc."""
        v = {a: getattr(self, a) for a in k}
        for a, b in k.items():
            setattr(self, a, b)
        yield self
        for a, b in v.items():
            setattr(self, a, b)

    # ------------------------------------------------------------------------------------------ faces
    def face(self, p, uv, tex, t=BLANC, ronde=None):
        """ronde : normales des quatre sommets, pour qu'une suite de faces plates s'éclaire comme une courbe."""
        p = np.array(p, float) @ self.R.T + self.T
        if ronde is not None:
            self.lot = (len(self.q), p, np.array([(0, 0), (0, 1), (1, 1), (1, 0)], float), np.array(ronde, float) @ self.R.T)
        self.q.append((p, np.array(uv, float), tex, hexa(t), self.genre, self.dens, self.gain, self.groupe, self.lot))
        if ronde is not None:
            self.lot = None

    def nappe(self, a, b, c, d, tex, u=0.0, v=0.0, lu=None, lv=None, t=BLANC, tourne=False, dos=False, miroir=False, ronde=None):
        """a haut gauche, b bas gauche, c bas droite, d haut droite. lu, lv : blocs d'image couverts (par défaut la vraie taille) ; 0 < tourne : l'image couchée."""
        a, b, c, d = (np.array(k, float) for k in (a, b, c, d))
        L = max(np.linalg.norm(c - b), np.linalg.norm(d - a)) if lu is None else lu
        H = max(np.linalg.norm(a - b), np.linalg.norm(d - c)) if lv is None else lv
        if tourne:
            uv = [(u + H, v), (u, v), (u, v + L), (u + H, v + L)] if lu is None and lv is None else [(u + L, v), (u, v), (u, v + H), (u + L, v + H)]
        else:
            uv = [(u, v), (u, v + H), (u + L, v + H), (u + L, v)]
        if miroir:
            uv = [uv[3], uv[2], uv[1], uv[0]]
        self.face([a, b, c, d], uv, tex, t, ronde)
        if dos:
            self.face([d, c, b, a], [uv[3], uv[2], uv[1], uv[0]], tex, t)

    def tri(self, a, b, c, tex, t=BLANC, uv=None):
        """Triangle : un quadrilatère au dernier sommet doublé."""
        uv = uv or [(0, 0), (0, .05), (.05, .05)]
        self.face([a, b, c, a], [uv[0], uv[1], uv[2], uv[0]], tex, t)

    def boite(self, a, b, tex, t=BLANC, bis=0.0, f="nseohb", sur=None, couche="", u=None, v=None, tb=None):
        """Pavé de a à b ; bis : biseau ; f : faces dessinées ; sur : {face: (image, teinte[, lu, lv])} ; couche : faces où l'image est couchée ; tb : teinte du biseau."""
        a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float)
        r = min(bis, .45 * float((b - a).min())) if bis > .0155 else 0     # un biseau plus fin ne se voit pas
        sur = sur or {}
        ax = {"o": (0, -1), "e": (0, 1), "b": (1, -1), "h": (1, 1), "n": (2, -1), "s": (2, 1)}
        u0 = (a[0] * .37 + a[2] * .61 + a[1] * .23) % 1 if u is None else u
        v0 = (a[1] * .41 + a[0] * .17) % 1 if v is None else v
        i, j = a + r, b - r
        C = {"s": ((i[0], j[1], b[2]), (i[0], i[1], b[2]), (j[0], i[1], b[2]), (j[0], j[1], b[2])), "n": ((j[0], j[1], a[2]), (j[0], i[1], a[2]), (i[0], i[1], a[2]), (i[0], j[1], a[2])),
             "e": ((b[0], j[1], j[2]), (b[0], i[1], j[2]), (b[0], i[1], i[2]), (b[0], j[1], i[2])), "o": ((a[0], j[1], i[2]), (a[0], i[1], i[2]), (a[0], i[1], j[2]), (a[0], j[1], j[2])),
             "h": ((i[0], b[1], i[2]), (i[0], b[1], j[2]), (j[0], b[1], j[2]), (j[0], b[1], i[2])), "b": ((i[0], a[1], j[2]), (i[0], a[1], i[2]), (j[0], a[1], i[2]), (j[0], a[1], j[2]))}
        C = {k: np.array(w) for k, w in C.items()}
        if r:                                                            # une face voisine absente : la face va jusqu'au bord
            for k in f:
                for g in ax:
                    if g not in f and ax[g][0] != ax[k][0]:
                        x, s = ax[g]
                        m = np.abs(C[k][:, x] - (i[x] if s < 0 else j[x])) < 1e-9
                        C[k][m, x] = a[x] if s < 0 else b[x]
        for k in f:
            s = sur.get(k, (tex, t))
            lu, lv = (s[2], s[3]) if len(s) > 2 else (None, None)
            self.nappe(*C[k], s[0], 0 if lu else u0, 0 if lu else v0, lu, lv, s[1], tourne=k in couche)
        if not r:
            return
        tb = tb or t
        for x in range(3):                                               # douze arêtes
            y, z = (x + 1) % 3, (x + 2) % 3
            for sy in (-1, 1):
                for sz in (-1, 1):
                    ky, kz = (next(k for k, w in ax.items() if w == (q, s)) for q, s in ((y, sy), (z, sz)))
                    if ky not in f or kz not in f:
                        continue
                    n = {s: next(k for k, w in ax.items() if w == (x, s)) for s in (-1, 1)}
                    lo, hi = (i[x] if n[-1] in f else a[x]), (j[x] if n[1] in f else b[x])
                    P = np.zeros((4, 3))
                    P[:2, x], P[2:, x] = lo, hi
                    P[[0, 3], y], P[[0, 3], z] = (b[y] if sy > 0 else a[y]), (j[z] if sz > 0 else i[z])
                    P[[1, 2], y], P[[1, 2], z] = (j[y] if sy > 0 else i[y]), (b[z] if sz > 0 else a[z])
                    N = np.cross(P[1] - P[0], P[2] - P[1])
                    if N[y] * sy + N[z] * sz < 0:
                        P = P[::-1]
                    self.nappe(*P, tex, u0, v0, lv=.03, t=tb)
        for sx in (-1, 1):                                               # huit coins
            for sy in (-1, 1):
                for sz in (-1, 1):
                    k = [next(k for k, w in ax.items() if w == (q, s)) for q, s in ((0, sx), (1, sy), (2, sz))]
                    if all(q in f for q in k):
                        g = [(j if s > 0 else i)[q] for q, s in ((0, sx), (1, sy), (2, sz))]
                        o = [(b if s > 0 else a)[q] for q, s in ((0, sx), (1, sy), (2, sz))]
                        P = [np.array((o[0], g[1], g[2])), np.array((g[0], o[1], g[2])), np.array((g[0], g[1], o[2]))]
                        if np.dot(np.cross(P[1] - P[0], P[2] - P[1]), (sx, sy, sz)) < 0:
                            P = P[::-1]
                        self.tri(*P, tex, tb)

    def poutre(self, p, q, l, h, tex, t=BLANC, bis=0.0, f="nseohb", haut=(0, 1, 0), **k):
        """Pavé le long de p vers q (axe z du pavé), largeur l, hauteur h, centré."""
        p, q = np.array(p, float), np.array(q, float)
        z = q - p
        L = np.linalg.norm(z)
        z /= L
        x = np.cross(haut, z)
        x /= np.linalg.norm(x)
        y = np.cross(z, x)
        R, T = self.R, self.T
        self.T, self.R = T + R @ p, R @ np.stack([x, y, z], 1)
        self.boite((-l / 2, -h / 2, 0), (l / 2, h / 2, L), tex, t, bis, f, **k)
        self.R, self.T = R, T

    def tour(self, profil, n=12, tex="peint", t=BLANC, ferme=(False, False), arc=(0, 360)):
        """Solide tourné autour de l'axe y du repère ; profil : [(rayon, y)] du bas vers le haut."""
        A = [math.radians(arc[0] + (arc[1] - arc[0]) * i / n) for i in range(n + 1)]
        for (r0, y0), (r1, y1) in zip(profil[:-1], profil[1:]):
            H = math.hypot(r1 - r0, y1 - y0)
            for i in range(n):
                a, b = A[i], A[i + 1]
                P = lambda r, y, k: (r * math.sin(k), y, r * math.cos(k))  # noqa: E731
                w = max(r0, r1) * (b - a)
                if r1 < 1e-6:
                    self.tri(P(0, y1, a), P(r0, y0, a), P(r0, y0, b), tex, t, [(w * i, 0), (w * i, H), (w * i + w, H)])
                elif r0 < 1e-6:
                    self.tri(P(0, y0, a), P(r1, y1, b), P(r1, y1, a), tex, t, [(w * i, 0), (w * i, H), (w * i + w, H)])
                else:
                    ny = (r0 - r1) / H
                    k = math.sqrt(max(0, 1 - ny * ny)) * (1 if y1 >= y0 else -1)
                    na, nb = (k * math.sin(a), ny, k * math.cos(a)), (k * math.sin(b), ny, k * math.cos(b))
                    self.nappe(P(r1, y1, a), P(r0, y0, a), P(r0, y0, b), P(r1, y1, b), tex, w * i, y0, w, H, t, ronde=(na, na, nb, nb) if H > 1e-6 else None)
        for k, (r, y) in ((0, profil[0]), (1, profil[-1])):
            if ferme[k]:
                self.disque(r, y, n, tex, t, k == 1)

    def courbe(self, P, x0, x1, tex, t=BLANC, sens=1, l=None):
        """Voûte : profil P [(z, y)] tiré de x0 à x1, éclairée en rond ; sens 1 : vue de dehors, profil du sud au nord ; -1 : vue de dedans."""
        P = np.array(P, float)
        n = np.array([(b[1] - a[1], a[0] - b[0]) for a, b in zip(P[:-1], P[1:])])  # (z, y) vers dehors
        n /= np.linalg.norm(n, axis=1)[:, None]
        e = np.concatenate([n[:1], n[:-1] + n[1:], n[-1:]])
        e = e / np.linalg.norm(e, axis=1)[:, None] * sens
        s = 0
        for i in range(len(P) - 1):
            (za, ya), (zb, yb) = P[i], P[i + 1]
            A, B = (0, e[i][1], e[i][0]), (0, e[i + 1][1], e[i + 1][0])
            if sens > 0:
                self.nappe((x0, yb, zb), (x0, ya, za), (x1, ya, za), (x1, yb, zb), tex, 0, s, t=t, ronde=(B, A, A, B))
            else:
                self.nappe((x0, ya, za), (x0, yb, zb), (x1, yb, zb), (x1, ya, za), tex, 0, s, t=t, ronde=(A, B, B, A))
            s += math.dist(P[i], P[i + 1])

    def disque(self, r, y, n=12, tex="peint", t=BLANC, haut=True):
        P = [(r * math.sin(2 * math.pi * i / n), y, r * math.cos(2 * math.pi * i / n)) for i in range(n)]
        uv = lambda p: (p[0] + .5, p[2] + .5)  # noqa: E731
        for i in range(0, n - 2, 2):
            q = [P[0], P[i + 1], P[i + 2], P[(i + 3) % n] if i + 3 < n else P[0]]
            q = q if haut else q[::-1]
            self.face(q, [uv(p) for p in q], tex, t)

    def coule(self, profil, p, q, tex, t=BLANC, bouts=(False, False), ferme=False, haut=(0, 1, 0), **k):
        """Profil [(x, y)] tiré de p à q ; vu depuis q, le profil tourne dans le sens inverse des aiguilles d'une montre autour de la matière."""
        p, q = np.array(p, float), np.array(q, float)
        z = q - p
        L = np.linalg.norm(z)
        z /= L
        x = np.cross(haut, z)
        x /= np.linalg.norm(x)
        R, T = self.R, self.T
        self.T, self.R = T + R @ p, R @ np.stack([x, np.cross(z, x), z], 1)
        P = list(profil) + ([profil[0]] if ferme else [])
        s = 0
        for a, b in zip(P[:-1], P[1:]):
            H = math.dist(a, b)
            self.face([(b[0], b[1], L), (a[0], a[1], L), (a[0], a[1], 0), (b[0], b[1], 0)][::-1], [(0, s + H), (0, s), (L, s), (L, s + H)][::-1], tex, t)
            s += H
        for k_, zz in ((0, 0.0), (1, L)):
            if bouts[k_]:
                self.plaque([(a, b, zz) for a, b in (profil if k_ else profil[::-1])], tex, t)
        self.R, self.T = R, T

    def plaque(self, P, tex, t=BLANC, uv=None):
        """Polygone convexe, sommets dans le sens inverse des aiguilles d'une montre vu de face."""
        P = [np.array(p, float) for p in P]
        N = np.cross(P[1] - P[0], P[2] - P[1])
        k = [i for i in range(3) if i != int(np.argmax(np.abs(N)))]
        uv = uv or [(p[k[0]], -p[k[1]]) for p in P]
        for i in range(1, len(P) - 1, 2):
            g = [0, i, i + 1, i + 2 if i + 2 < len(P) else 0]
            self.face([P[j] for j in g], [uv[j] for j in g], tex, t)

    def mur(self, o, ux, L, H, tex, trous=(), u=0.0, v=None, t=BLANC, pas=99.0):
        """Mur debout depuis le coin bas gauche o (vu de face), ux : direction vers la droite ; trous (x0, y0, x1, y1) ; l'image est calée sur le bas du mur."""
        o, ux = np.array(o, float), np.array(ux, float)
        xs = sorted({0, L, *(min(max(k, 0), L) for a in trous for k in (a[0], a[2])), *(pas * i for i in range(1, int(L / pas) + 1))})
        h = self.t[tex][1]
        coins = np.array([o + (0, H, 0), o, o + ux * L, o + ux * L + (0, H, 0)]) @ self.R.T + self.T
        cle = len(self.q)
        for a, b in zip(xs[:-1], xs[1:]):
            if b - a < 1e-6:
                continue
            m = (a + b) / 2
            y = 0
            for q in sorted((q for q in trous if q[0] < m < q[2]), key=lambda q: q[1]) + [(0, H, 0, H + 1)]:
                if q[1] - y > 1e-6:
                    P = lambda x, w: o + ux * x + np.array((0, w, 0))  # noqa: E731
                    self.lot = (cle, coins, np.array([(a / L, 1 - q[1] / H), (a / L, 1 - y / H), (b / L, 1 - y / H), (b / L, 1 - q[1] / H)]))
                    self.nappe(P(a, q[1]), P(a, y), P(b, y), P(b, q[1]), tex, u + a, ((v or 0) + h - q[1]) % h, t=t)
                y = q[3]
        self.lot = None

    def compte(self, groupe=None, garde=None):
        """Faces une fois les images découpées (une image ne se répète pas dans la planche du jeu)."""
        n = 0
        for i, (p, uv, tex, _, _, _, _, g, _) in enumerate(self.q):
            if groupe and g != groupe or garde is not None and not garde[i]:
                continue
            l, h = self.t.get(tex, (99, 99))
            k = 1
            for i, s in () if tex in UNIES else ((1, h),) if tex in LARGES else ((0, l), (1, h)):
                a, b = uv[:, i].min() / s, uv[:, i].max() / s
                k *= max(1, math.ceil(b - 1e-4) - math.floor(a + 1e-4))
            n += k
        return n
