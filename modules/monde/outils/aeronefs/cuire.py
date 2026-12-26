"""Texture d'un modèle : range les nappes dans une image carrée, calcule l'ombre des creux par lancer de rayons, puis peint chaque point de
l'image d'après sa vraie place en 3D (camouflage, tôles, rivets, usure des arêtes, suie…). Rouge vert bleu : couleur ; alpha des pièces
pleines : brillance (le rendu du jeu s'en sert), alpha des vitres et des disques flous : opacité."""
import math
import os

import numpy as np
from numba import njit, prange

os.environ.setdefault("NUMBA_NUM_THREADS", "2")


# ------------------------------------------------------------------ bruit
@njit(cache=True)
def _h(i, j, k, g):
    h = (i * 374761393 + j * 668265263 + k * 1274126177 + g * 982451653) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1103515245) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


@njit(cache=True, parallel=True)
def _bruit(P, ech, g, oct_, pers):
    n = P.shape[0]
    r = np.zeros(n)
    for q in prange(n):
        s, a, t, f = 0.0, 1.0, 0.0, ech
        for o in range(oct_):
            x, y, z = P[q, 0] * f, P[q, 1] * f, P[q, 2] * f
            i, j, k = math.floor(x), math.floor(y), math.floor(z)
            fx, fy, fz = x - i, y - j, z - k
            fx, fy, fz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
            v = 0.0
            for c in range(8):
                a1, b1, c1 = c & 1, c >> 1 & 1, c >> 2
                w = (fx if a1 else 1 - fx) * (fy if b1 else 1 - fy) * (fz if c1 else 1 - fz)
                v += w * _h(int(i) + a1, int(j) + b1, int(k) + c1, g + o * 17)
            s += a * v
            t += a
            a *= pers
            f *= 2.03
        r[q] = s / t
    return r


def bruit(P, ech=1.0, graine=0, octaves=4, pers=0.5, etire=None):
    """Bruit lisse entre 0 et 1 (moyenne 0,5) en chaque point 3D ; ``etire`` : échelle par axe."""
    s = P.shape[:-1]
    Q = P.reshape(-1, 3).astype(np.float64)
    if etire is not None:
        Q = Q * np.asarray(etire)
    return _bruit(Q + 100.0, float(ech), int(graine), int(octaves), float(pers)).reshape(s)


def marche(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ rayons
def _bvh(T):
    n = len(T)
    lo, hi = T.min(1), T.max(1)
    c = (lo + hi) / 2
    ordre = np.arange(n)
    noeuds, pile = [], [(0, n, -1, 0)]
    while pile:
        a, b, parent, cote = pile.pop()
        k = len(noeuds)
        ids = ordre[a:b]
        noeuds.append([*lo[ids].min(0), *hi[ids].max(0), a, b, -1, -1])
        if parent >= 0:
            noeuds[parent][8 + cote] = k
        if b - a > 4:
            ax = int(np.ptp(c[ids], axis=0).argmax())
            ordre[a:b] = ids[np.argsort(c[ids, ax], kind="stable")]
            m = (a + b) // 2
            pile += [(m, b, k, 1), (a, m, k, 0)]
    N = np.array(noeuds, float)
    return N[:, :6], N[:, 6:].astype(np.int64), T[ordre]


@njit(cache=True)
def _tir(B, I, T, ox, oy, oz, dx, dy, dz, tmax):
    ix = 1 / dx if abs(dx) > 1e-12 else 1e12
    iy = 1 / dy if abs(dy) > 1e-12 else 1e12
    iz = 1 / dz if abs(dz) > 1e-12 else 1e12
    pile = np.empty(64, np.int64)
    n, pile[0] = 1, 0
    t = tmax
    while n:
        n -= 1
        k = pile[n]
        a, b = (B[k, 0] - ox) * ix, (B[k, 3] - ox) * ix
        c, d = (B[k, 1] - oy) * iy, (B[k, 4] - oy) * iy
        e, f = (B[k, 2] - oz) * iz, (B[k, 5] - oz) * iz
        t0 = max(min(a, b), min(c, d), min(e, f), 0.0)
        t1 = min(max(a, b), max(c, d), max(e, f), t)
        if t0 > t1:
            continue
        if I[k, 2] >= 0:
            pile[n], pile[n + 1] = I[k, 2], I[k, 3]
            n += 2
            continue
        for q in range(I[k, 0], I[k, 1]):
            ax, ay, az = T[q, 0, 0], T[q, 0, 1], T[q, 0, 2]
            ux, uy, uz = T[q, 1, 0] - ax, T[q, 1, 1] - ay, T[q, 1, 2] - az
            vx, vy, vz = T[q, 2, 0] - ax, T[q, 2, 1] - ay, T[q, 2, 2] - az
            px, py, pz = dy * vz - dz * vy, dz * vx - dx * vz, dx * vy - dy * vx
            det = ux * px + uy * py + uz * pz
            if abs(det) < 1e-12:
                continue
            sx, sy, sz = ox - ax, oy - ay, oz - az
            u = (sx * px + sy * py + sz * pz) / det
            if u < 0 or u > 1:
                continue
            qx, qy, qz = sy * uz - sz * uy, sz * ux - sx * uz, sx * uy - sy * ux
            v = (dx * qx + dy * qy + dz * qz) / det
            if v < 0 or u + v > 1:
                continue
            w = (vx * qx + vy * qy + vz * qz) / det
            if 1e-5 < w < t:
                t = w
    return t


@njit(cache=True, parallel=True)
def _ombre(B, I, T, P, N, nr, pres, loin, sol):
    """Creux proches et larges, et part de ciel vue : [n, 3] entre 0 (caché) et 1 (libre)."""
    n = P.shape[0]
    R = np.zeros((n, 3))
    for q in prange(n):
        nx, ny, nz = N[q]
        if abs(ny) < 0.9:
            tx, ty, tz = nz, 0.0, -nx
        else:
            tx, ty, tz = 0.0, -nz, ny
        l = math.sqrt(tx * tx + ty * ty + tz * tz)
        tx, ty, tz = tx / l, ty / l, tz / l
        bx, by, bz = ny * tz - nz * ty, nz * tx - nx * tz, nx * ty - ny * tx
        dec = _h(q, q >> 7, 3, 5)
        a = b = c = 0.0
        for i in range(nr):
            u1, u2 = (i + 0.5) / nr, (i * 0.6180339887 + dec) % 1.0
            r, ph = math.sqrt(u1), 6.283185307 * u2
            x, y, z = r * math.cos(ph), r * math.sin(ph), math.sqrt(1 - u1)
            dx, dy, dz = tx * x + bx * y + nx * z, ty * x + by * y + ny * z, tz * x + bz * y + nz * z
            t = _tir(B, I, T, P[q, 0] + nx * 0.004, P[q, 1] + ny * 0.004, P[q, 2] + nz * 0.004, dx, dy, dz, loin)
            a += min(1.0, t / pres)
            b += min(1.0, t / loin)
            c += (1.0 if t >= loin else t / loin * 0.7) * max(0.0, min(1.0, dy * 0.75 + 0.62))
        R[q, 0], R[q, 1], R[q, 2] = a / nr, b / nr, c / nr
    return R


# ------------------------------------------------------------------ dépliage
class Atlas:
    def __init__(self, modele, cote, marge=3, densite=None, hauteur=None):
        self.m, self.W, self.H, self.marge = modele, cote, hauteur or cote, marge
        lib = [n for n in modele.nappes if n.uv_fixe is None]
        self.cles = {}
        uniques = []
        for n in lib:                               # nappes jumelles (k image=...) : une seule place
            c = n.p.get("image")
            if c is None or c not in self.cles:
                uniques.append(n)
                if c is not None:
                    self.cles[c] = n
        t = [n.taille() for n in uniques]
        if densite is None:
            a, b = 10.0, 400.0
            for _ in range(13):
                d = (a + b) / 2
                if self.ranger(uniques, t, d):
                    a = d
                else:
                    b = d
            densite = a
        self.densite = densite
        if not self.ranger(uniques, t, densite):
            raise SystemExit(f"texture trop petite pour {densite:.0f} points par bloc")
        for n in lib:
            c = n.p.get("image")
            if c is not None:
                n.case = self.cles[c].case
        self.uniques = uniques

    def ranger(self, ns, t, d):
        mg = self.marge
        tailles = []
        for n, (lu, lv) in zip(ns, t):
            k = d * n.densite
            h, w = max(3, round(lu * k)), max(3, round(lv * k))
            w, h = min(w, self.W - 2 * mg - 2), min(h, self.H - 2 * mg - 2)
            tailles.append((w, h))
        ordre = sorted(range(len(ns)), key=lambda i: (-max(tailles[i][:2]), -min(tailles[i][:2])))
        # plus grands vides (« maxrects ») : chaque image va dans le vide le plus juste, tournée si ça tombe mieux
        vides = [(0, 0, self.W, self.H)]
        for i in ordre:
            mieux = None
            for tourne in (False, True):
                w, h = tailles[i][:2]
                if tourne:
                    w, h = h, w
                w2, h2 = w + 2 * mg, h + 2 * mg
                for (x, y, l, e) in vides:
                    if w2 <= l and h2 <= e:
                        q = (min(l - w2, e - h2), max(l - w2, e - h2), x, y, w, h, tourne)
                        if mieux is None or q < mieux:
                            mieux = q
            if mieux is None:
                return False
            _, _, x, y, w, h, tourne = mieux
            ns[i].case = (x + mg, y + mg, w, h, tourne)
            x1, y1 = x + w + 2 * mg, y + h + 2 * mg
            neuf = []
            for (a, b, l, e) in vides:
                if a >= x1 or a + l <= x or b >= y1 or b + e <= y:
                    neuf.append((a, b, l, e))
                    continue
                if a < x:
                    neuf.append((a, b, x - a, e))
                if a + l > x1:
                    neuf.append((x1, b, a + l - x1, e))
                if b < y:
                    neuf.append((a, b, l, y - b))
                if b + e > y1:
                    neuf.append((a, y1, l, b + e - y1))
            vides = [v for k, v in enumerate(neuf) if not any(o != k and u[0] <= v[0] and u[1] <= v[1] and u[0] + u[2] >= v[0] + v[2] and u[1] + u[3] >= v[1] + v[3]
                                                              and (u != v or o < k) for o, u in enumerate(neuf))]
        return True

    @staticmethod
    def uv(n, ij):
        """Coin (ligne, colonne) dans 0..1 -> points de l'image."""
        if n.uv_fixe is not None:
            x0, y0, x1, y1 = n.uv_fixe
            return x0 + ij[..., 1] * (x1 - x0), y0 + ij[..., 0] * (y1 - y0)
        x, y, w, h, tourne = n.case
        if getattr(n, "retourne", False):           # double en miroir d'une pièce : même image, colonnes à l'envers
            ij = np.stack([ij[..., 0], 1 - ij[..., 1]], -1)
        if n.p.get("carre"):
            G = n.G
            i, j = ij[..., 0] * (G.shape[0] - 1), ij[..., 1] * (G.shape[1] - 1)
            P = G[np.round(i).astype(int), np.round(j).astype(int)]
            c, e1, e2, r = n.p["disque"]
            ij = np.stack([0.5 + (P - c) @ e1 / (2 * r), 0.5 + (P - c) @ e2 / (2 * r)], -1)
        a, b = (ij[..., 0], ij[..., 1]) if tourne else (ij[..., 1], ij[..., 0])
        return x + a * w, y + b * h

    # -------------------------------------------------------------- cuisson
    def cuire(self, matieres, rayons=64, pres=0.22, loin=1.8, decor=None, sol=None):
        """Image RGBA. ``matieres[nom](c)`` rend (couleur 0..1, alpha 0..1)."""
        img = np.zeros((self.H, self.W, 4), np.float32)
        plein = np.zeros((self.H, self.W), bool)
        groupes = {}
        for n in self.m.nappes:
            if n.occulte:
                for P, _, _ in n.faces(min(n.tol, 0.003)):
                    for t in ((0, 1, 2), (0, 2, 3)):
                        groupes.setdefault(n.p.get("groupe", "fixe"), []).append(P[list(t)])
                        if n.miroir:
                            groupes[n.p.get("groupe", "fixe")].append((P * [-1, 1, 1])[list(t)][::-1])
        if sol is not None:                         # le sol fait aussi de l'ombre (épave posée)
            q = np.array([[-40, sol, -40], [-40, sol, 40], [40, sol, 40], [40, sol, -40]], float)
            groupes["fixe"] += [q[[0, 1, 2]], q[[0, 2, 3]]]
        arbres = {g: _bvh(np.array(T, float)) for g, T in groupes.items()}
        for k, n in enumerate(self.uniques):
            x, y, w, h, tourne = n.case
            a, b = (w, h) if tourne else (h, w)     # a lignes, b colonnes de points
            c = Contexte(n, a, b, k)
            g = n.p.get("groupe", "fixe")
            if g in arbres and n.p.get("creux", True):
                f = 2 if a * b > 1600 else 1
                Pg, Ng = c.monde[::f, ::f], c.normale[::f, ::f]
                R = _ombre(*arbres[g], Pg.reshape(-1, 3), Ng.reshape(-1, 3), rayons, pres, loin, -1).reshape(Pg.shape)
                if f > 1:
                    from scipy.ndimage import zoom, gaussian_filter
                    R = np.stack([gaussian_filter(zoom(R[..., i], (a / R.shape[0], b / R.shape[1]), order=1, mode="nearest", grid_mode=True), 0.8) for i in range(3)], -1)[:a, :b]
                c.creux, c.large, c.ciel = R[..., 0], R[..., 1], R[..., 2]
            rgb, al = matieres[n.mat](c)
            px = np.concatenate([np.clip(rgb, 0, 1), np.clip(np.broadcast_to(al, rgb.shape[:2]), 0, 1)[..., None]], -1)
            if tourne:
                px = px.transpose(1, 0, 2)
            img[y:y + h, x:x + w] = px
            plein[y:y + h, x:x + w] = True
        if decor:
            decor(img, plein)
        # couleur du bord poussée autour (vue de loin, le jeu mélange les points voisins)
        for _ in range(self.marge + 4):
            vide = ~plein
            s, nb = np.zeros_like(img), np.zeros(plein.shape, np.float32)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                m = np.roll(plein, (dy, dx), (0, 1))
                s += np.roll(img, (dy, dx), (0, 1)) * m[..., None]
                nb += m
            m = vide & (nb > 0)
            img[m] = s[m] / nb[m][:, None]
            plein |= m
        self.image = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
        return self.image


class Contexte:
    """Ce qu'une matière sait de chaque point de son image."""

    def __init__(self, n, a, b, graine):
        G, N = (n.G[:, ::-1], n.N[:, ::-1]) if getattr(n, "retourne", False) else (n.G, n.N)
        i = (np.arange(a) + 0.5) / a * (G.shape[0] - 1)
        j = (np.arange(b) + 0.5) / b * (G.shape[1] - 1)
        i0, j0 = np.minimum(i.astype(int), G.shape[0] - 2), np.minimum(j.astype(int), G.shape[1] - 2)
        fi, fj = (i - i0)[:, None, None], (j - j0)[None, :, None]

        def lire(A):
            return (A[i0][:, j0] * (1 - fi) + A[i0 + 1][:, j0] * fi) * (1 - fj) + (A[i0][:, j0 + 1] * (1 - fi) + A[i0 + 1][:, j0 + 1] * fi) * fj
        self.n, self.p, self.graine = n, n.p, graine
        if n.p.get("carre"):
            c, e1, e2, r = n.p["disque"]
            a1, b1 = np.meshgrid(((np.arange(a) + 0.5) / a * 2 - 1) * r, ((np.arange(b) + 0.5) / b * 2 - 1) * r, indexing="ij")
            self.P = c + a1[..., None] * e1 + b1[..., None] * e2
            self.N = np.broadcast_to(np.asarray(n.p["axe"], float), self.P.shape).copy()
        else:
            self.P = lire(G)
            self.N = lire(N)
        self.N /= np.maximum(np.linalg.norm(self.N, axis=-1, keepdims=True), 1e-9)
        self.monde, self.normale = self.P, self.N
        if "repos" in n.p:                          # pièce déformée : la peinture suit la forme d'origine
            self.P, self.N = lire(n.p["repos"][0]), lire(n.p["repos"][1])
            self.N /= np.maximum(np.linalg.norm(self.N, axis=-1, keepdims=True), 1e-9)
        lu, lv = n.taille()
        self.u, self.v = np.meshgrid((np.arange(a) + 0.5) / a, (np.arange(b) + 0.5) / b, indexing="ij")
        self.lu, self.lv = lu, lv
        self.s, self.t = self.u * lu, self.v * lv                 # mètres le long des lignes et des colonnes
        d = np.full((a, b), 9.0)
        for q, e in enumerate((self.s, lu - self.s, self.t, lv - self.t)):
            if n.dur[q]:
                d = np.minimum(d, e)
        self.bord = d
        self.point = max(lu / a, lv / b)                          # taille d'un point (m)
        self.creux = self.large = self.ciel = np.ones((a, b))
        self.x, self.y, self.z = self.P[..., 0], self.P[..., 1], self.P[..., 2]
