"""Surfaces des appareils volants (hélicoptère, avions, munitions) : chaque pièce est une ou plusieurs « nappes », grilles fines de points
calculées par formule. La même nappe sert à tout : maillage du jeu (près et loin), dépliage de la texture, cuisson de la peinture.

Repère « naturel » : blocs (1 bloc = 1 m), x à droite, y en haut, z vers l'arrière (nez vers -z). Le fichier .geo est en seizièmes de bloc,
x et y retournés (repère des modèles du jeu) : conversion à l'écriture (ecrire.py).
"""
import math

import numpy as np
from scipy.interpolate import PchipInterpolator


def nrm(v):
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.where(n < 1e-12, 1, n)


class Nappe:
    """Une surface : grille fine G [lignes, colonnes, 3], normale vers l'extérieur, matière, partie du modèle.
    ``miroir`` : la même surface est aussi posée de l'autre côté (x opposé), avec la même image. ``dur`` : bords (haut, bas, gauche, droite)
    vifs, où la peinture s'use. ``occulte`` : fait de l'ombre aux autres. ``loin`` : gardée dans le modèle lointain."""

    def __init__(self, partie, G, mat, miroir=False, dur=(0, 0, 0, 0), occulte=True, loin=True, tol=0.006, tol_loin=0.05, densite=1.0,
                 plat=False, uv=None, dehors=None, double=False, **k):
        self.partie, self.G, self.mat, self.miroir, self.dur = partie, np.asarray(G, float), mat, miroir, dur
        self.occulte, self.loin, self.tol, self.tol_loin, self.densite = occulte, loin, tol, tol_loin, densite
        self.uv_fixe, self.double, self.p = uv, double, k
        N = self.normales(plat)
        if dehors is not None:                      # vecteur ou centre : normale vers l'extérieur
            m = (N * (self.G - np.asarray(dehors[1])) if dehors[0] == "centre" else N * np.asarray(dehors[1])).sum()
            if m < 0:
                self.G = self.G[:, ::-1]
                self.dur = (dur[0], dur[1], dur[3], dur[2])
                N = self.normales(plat)
        self.N = N

    def normales(self, plat):
        G = self.G
        if plat:
            n = nrm(np.cross(G[-1, 0] - G[0, 0], G[0, -1] - G[0, 0]) + np.cross(G[-1, -1] - G[0, -1], G[-1, -1] - G[-1, 0]) * 0)
            if np.linalg.norm(n) < 0.5:
                n = nrm(np.cross(G[-1, -1] - G[0, 0], G[0, -1] - G[-1, 0]))
            return np.broadcast_to(n, G.shape).copy()
        du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1)
        if self.p.get("boucle"):                    # colonnes fermées sur elles-mêmes (révolution) : pas de couture d'éclairage
            dv[:, 0] = dv[:, -1] = (G[:, 1] - G[:, -2]) * 0.5
        N = np.cross(du, dv)
        n = np.linalg.norm(N, axis=-1)
        if (n < 1e-9).any():                        # pôles : normale du voisin
            for i in range(G.shape[0]):
                for j in range(G.shape[1]):
                    if n[i, j] < 1e-9:
                        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0)):
                            a, b = i + di, j + dj
                            if 0 <= a < G.shape[0] and 0 <= b < G.shape[1] and n[a, b] > 1e-9:
                                N[i, j] = N[a, b] / n[a, b]
                                break
        return nrm(N)

    def taille(self):
        """Longueurs moyennes (lignes, colonnes) en mètres."""
        if self.p.get("carre"):                     # disque : image carrée vue de face
            return (2 * self.p["disque"][3],) * 2
        G = self.G
        lu = np.linalg.norm(np.diff(G, axis=0), axis=-1).sum(0)
        lv = np.linalg.norm(np.diff(G, axis=1), axis=-1).sum(1)
        return float(np.percentile(lu, 75)), float(np.percentile(lv, 85))

    def choix(self, tol):
        """Lignes et colonnes gardées pour que l'écart à la surface fine reste sous ``tol``."""
        if tol is None:
            return None, None
        G = self.G

        def garder(A):                              # A [n, m, 3] : lignes gardées
            n = A.shape[0]
            g = [0, n - 1]
            while True:
                pire, ou = tol, None
                for a, b in zip(g[:-1], g[1:]):
                    if b - a < 2:
                        continue
                    t = np.linspace(0, 1, b - a + 1)[1:-1, None, None]
                    e = np.linalg.norm(A[a + 1:b] - (A[a] * (1 - t) + A[b] * t), axis=-1).max(1)
                    k = int(e.argmax())
                    if e[k] > pire:
                        pire, ou = e[k], a + 1 + k
                if ou is None:
                    return g
                g = sorted(g + [ou])
        return garder(G), garder(G.transpose(1, 0, 2))

    def faces(self, tol):
        """Quadrilatères (P 4x3, N 4x3, (ligne, colonne) 4x2 dans 0..1), sens direct vu de dehors."""
        li, co = self.choix(tol)
        n, m = self.G.shape[0] - 1, self.G.shape[1] - 1
        s = []
        for a, b in zip(li[:-1], li[1:]):
            for c, d in zip(co[:-1], co[1:]):
                ij = [(a, c), (b, c), (b, d), (a, d)]
                P = np.array([self.G[i, j] for i, j in ij])
                if np.linalg.norm(np.cross(P[2] - P[0], P[3] - P[1])) < 1e-9:
                    continue
                s.append((P, np.array([self.N[i, j] for i, j in ij]), np.array([(i / n, j / m) for i, j in ij])))
        return s


class Modele:
    def __init__(self):
        self.nappes, self.parties, self.passes, self.points = [], [], {}, {}

    def partie(self, nom, pivot=(0, 0, 0), rot=(0, 0, 0), passe="solid"):
        """Une partie qui bouge (ou dessinée à part) : points donnés dans SON repère si pivot ou rotation."""
        self.parties.append((nom, tuple(pivot), tuple(rot)))
        if "/" not in nom:
            self.passes[nom] = passe
        return nom

    def poser(self, *a, **k):
        n = Nappe(*a, **k)
        self.nappes.append(n)
        return n

    def point(self, nom, p):
        self.points[nom] = tuple(p)

    # ------------------------------------------------------------------ formes
    def fuseau(self, partie, sections, mat, a0=-90, a1=90, z0=None, z1=None, nz=90, na=48, gonfle=0.0, deform=None, fermer=(False, False), **k):
        """Coque : sections (z, haut, bas, demi-largeur, hauteur du plus large, exposant haut, exposant bas) lissées ; demi-tour droit (angles
        de -90 dessous à 90 dessus), l'autre côté par ``miroir``."""
        P = self.coque(sections, a0, a1, z0, z1, nz, na, gonfle)
        if deform is not None:
            P = deform(P)
        return self.poser(partie, P, mat, dehors=("vec", nrm((P - P.mean(1, keepdims=True)) + 1e-9) * 0 + self.dehors_coque(P)), **k)

    @staticmethod
    def dehors_coque(P):
        c = P.copy()
        c[..., 0] = 0
        c[..., 1] = (P[..., 1].max(1, keepdims=True) + P[..., 1].min(1, keepdims=True)) / 2
        return P - c

    @staticmethod
    def coque(sections, a0=-90, a1=90, z0=None, z1=None, nz=90, na=48, gonfle=0.0):
        S = np.array(sections, float)
        f = [PchipInterpolator(S[:, 0], S[:, i]) for i in range(1, S.shape[1])]
        zs = np.linspace(S[0, 0] if z0 is None else z0, S[-1, 0] if z1 is None else z1, nz)
        G = np.zeros((nz, na, 3))
        for i, z in enumerate(zs):
            h, b, w, m, eh, eb = (float(q(z)) for q in f)
            # bornes données en degrés, ou en fonction de z et d'une fonction qui rend l'angle où la coque a telle demi-largeur (au-dessus du plus large)
            ang = lambda x: math.degrees(math.acos(min(1.0, max(0.0, x / max(w, 1e-6))) ** (eh / 2)))
            a = np.radians(np.linspace(a0(z, ang) if callable(a0) else a0, a1(z, ang) if callable(a1) else a1, 400))
            c, s = np.cos(a), np.sin(a)
            e = np.where(s >= 0, eh, eb)
            x = (w + gonfle) * np.sign(c) * np.abs(c) ** (2 / e)
            y = np.where(s >= 0, m + (h - m + gonfle) * np.abs(s) ** (2 / e), m - (m - b + gonfle) * np.abs(s) ** (2 / e))
            l = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
            t = np.linspace(0, l[-1], na)
            G[i, :, 0], G[i, :, 1], G[i, :, 2] = np.interp(t, l, x), np.interp(t, l, y), z
        return G

    def revolution(self, partie, profil, mat, centre=(0, 0, 0), axe=(0, 0, 1), haut=(0, 1, 0), na=24, a0=0, a1=360, fin=None, couvercles=(True, True), **k):
        """Tournage : profil [(t, rayon)] le long de l'axe. Profil à angles vifs : donner deux points au même endroit n'est pas utile, couper."""
        axe = nrm(np.asarray(axe, float))
        e1 = nrm(np.asarray(haut, float) - axe * np.dot(haut, axe))
        e2 = np.cross(axe, e1)
        pr = np.array(profil, float)
        if fin:                                     # profil lissé
            l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pr, axis=0).T))])
            t = np.linspace(0, l[-1], fin)
            pr = np.stack([PchipInterpolator(l, pr[:, i])(t) for i in (0, 1)], -1)
        th = np.radians(np.linspace(a0, a1, na * 2 + 1))
        c = np.asarray(centre, float)
        dirs = np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2
        G = c + pr[:, None, 0:1] * axe + pr[:, None, 1:2] * dirs[None]
        mil = c + pr[:, 0].mean() * axe
        sortie = []
        boucle = a1 - a0 == 360
        if fin or len(pr) == 2:
            sortie.append(self.poser(partie, G, mat, dehors=("vec", nrm(dirs[None] + 1e-9) * np.ones_like(G)), boucle=boucle, **k))
        else:                                       # un anneau par segment : arêtes vives entre eux
            for i in range(len(pr) - 1):
                if abs(pr[i] - pr[i + 1]).max() < 1e-9:
                    continue
                d = pr[i + 1] - pr[i]
                n = d[0] * dirs - d[1] * axe        # dehors : à droite du profil
                sortie.append(self.poser(partie, np.stack([G[i] * (1 - t) + G[i + 1] * t for t in np.linspace(0, 1, 5)]), mat,
                                         dehors=("vec", np.broadcast_to(n, (5,) + n.shape)), dur=(1, 1, 0, 0), boucle=boucle, **k))
        return sortie

    def disque(self, partie, centre, axe, r, mat, r0=0.0, na=20, haut=(0, 1, 0), **k):
        """Disque ou anneau plat, face vers ``axe``."""
        axe = nrm(np.asarray(axe, float))
        e1 = nrm(np.asarray(haut, float) - axe * np.dot(haut, axe))
        e2 = np.cross(axe, e1)
        th = np.radians(np.linspace(0, 360, na * 2 + 1))
        d = np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2
        G = np.asarray(centre, float) + np.linspace(r, r0, 4)[:, None, None] * d[None]
        n = self.poser(partie, G, mat, dehors=("vec", np.broadcast_to(axe, G.shape)), disque=(np.asarray(centre, float), e1, e2, r), carre=True, axe=axe, **k)
        n.N[:] = axe
        return n

    def boite(self, partie, c, d, mat, R=None, faces="xXyYzZ", biseau=0.0, pointe=(1, 1), axe_pointe=2, **k):
        """Pavé centré en c, demi-tailles d, tourné par R (3x3) ; ``pointe`` : largeur relative de chaque bout le long de ``axe_pointe``."""
        c, d = np.asarray(c, float), np.asarray(d, float)
        R = np.eye(3) if R is None else np.asarray(R)
        for f in faces:
            ax = "xyz".index(f.lower())
            s = 1 if f.isupper() else -1
            u, v = [(1, 2), (2, 0), (0, 1)][ax]
            uu, vv = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(-1, 1, 5), indexing="ij")
            q = np.zeros(uu.shape + (3,))
            q[..., ax], q[..., u], q[..., v] = s, uu, vv
            t = (q[..., axe_pointe] + 1) / 2
            w = pointe[0] * (1 - t) + pointe[1] * t
            for i in range(3):
                if i != axe_pointe:
                    q[..., i] *= w
            n = np.zeros(3)
            n[ax] = s
            self.poser(partie, (q * d) @ R.T + c, mat, plat=True, dehors=("vec", R @ n), dur=(1, 1, 1, 1), **k)

    def tube(self, partie, pts, r, mat, na=8, lisse=True, **k):
        """Tuyau le long d'une ligne brisée (lissée)."""
        pts = np.asarray(pts, float)
        if lisse and len(pts) > 2:
            l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
            t = np.linspace(0, l[-1], 24)
            pts = np.stack([PchipInterpolator(l, pts[:, i])(t) for i in range(3)], -1)
        T = nrm(np.gradient(pts, axis=0))
        h = np.array([0, 1, 0.0]) if abs(T[0, 1]) < 0.9 else np.array([1.0, 0, 0])
        rr = np.broadcast_to(np.asarray(r, float), (len(pts),))
        th = np.linspace(0, 2 * math.pi, na * 2 + 1)
        G = np.zeros((len(pts), len(th), 3))
        D = np.zeros_like(G)
        for i in range(len(pts)):
            e1 = nrm(h - T[i] * (h @ T[i]))
            e2 = np.cross(T[i], e1)
            h = e1
            D[i] = np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2
            G[i] = pts[i] + rr[i] * D[i]
        return self.poser(partie, G, mat, dehors=("vec", D), boucle=True, **k)

    def aile(self, partie, racine, bout, mat, ep=(0.1, 0.05), nc=40, ne=24, bombe=0.0, forme=None, chapeau=True, faces="hb", **k):
        """Aile, dérive, pale : ``racine`` et ``bout`` = (bord d'attaque, bord de fuite) en 3D ; épaisseur relative au profil en mètres.
        Deux nappes (dessus, dessous) et un bout fermé."""
        r0, r1 = (np.asarray(p, float) for p in racine)
        b0, b1 = (np.asarray(p, float) for p in bout)
        t = (1 - np.cos(np.linspace(0, math.pi, nc))) / 2
        prof = forme(t) if forme else 2.6 * (0.2969 * np.sqrt(t) - 0.1260 * t - 0.3516 * t ** 2 + 0.2843 * t ** 3 - 0.1036 * t ** 4) * 1.95
        prof = prof / prof.max() * 0.5
        env = nrm((b0 + b1) / 2 - (r0 + r1) / 2)
        corde = nrm(r1 - r0)
        n = nrm(np.cross(corde, env))
        s = np.linspace(0, 1, ne)[:, None, None]
        L = (r0 + (b0 - r0) * s) * (1 - t[None, :, None]) + (r1 + (b1 - r1) * s) * t[None, :, None]
        e = ep[0] * (1 - s) + ep[1] * s
        cambre = bombe * 4 * (t * (1 - t))[None, :, None] * n
        H, B = L + n * e * prof[None, :, None] + cambre, L - n * e * prof[None, :, None] + cambre
        s_ = []
        if "h" in faces:
            s_.append(self.poser(partie, H, mat, dehors=("vec", n), dur=(0, 0, 1, 1), **k))
        if "b" in faces:
            s_.append(self.poser(partie, B, mat, dehors=("vec", -n), dur=(0, 0, 1, 1), **k))
        if chapeau:
            G = np.stack([H[-1] * (1 - w) + B[-1] * w for w in np.linspace(0, 1, 5)])
            s_.append(self.poser(partie, G, mat, dehors=("vec", env), dur=(1, 1, 0, 0), plat=False, **{**k, "loin": False}))
            s_[-1].N[:] = env
        return s_


def rot(axe, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axe], float)
