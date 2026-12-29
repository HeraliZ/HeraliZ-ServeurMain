"""Aménager un lieu militaire : une fenêtre du terrain, un Volume de même taille pour les clôtures, les murs, les objets semés dehors.
    L = Lieu(T, poses, "silo", (x0, z0, x1, z1)); L.cloture(points, trous=[(x, z, rayon)]); L.pose(x, z, "t4_futs", "south"); return L.finir()"""
import math

import numpy as np
import scipy.ndimage as nd

from _militaire import AIR, BETON, BETON_P, Volume, coin
import enceinte as ENC  # noqa: E402

O = 2048


def cases(pts):
    """Cases d'une ligne brisée, voisines par les côtés (jamais par un coin)."""
    out = []
    for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
        k = max(1, int(max(abs(bx - ax), abs(bz - az))))
        for i in range(k + (1 if (bx, bz) == tuple(pts[-1]) else 0)):
            q = (round(ax + (bx - ax) * i / k), round(az + (bz - az) * i / k))
            if out and q[0] != out[-1][0] and q[1] != out[-1][1]:
                out.append((q[0], out[-1][1]))
            if not out or q != out[-1]:
                out.append(q)
    return out


class Lieu:
    def __init__(self, T, poses, ville, fenetre, graine=5, haut=16):
        import _urbain as U
        self.T, (self.x0, self.z0, self.x1, self.z1) = T, fenetre
        self.c = (slice(self.z0 + O, self.z1 + O + 1), slice(self.x0 + O, self.x1 + O + 1))
        self.h, self.n, self.occ = T["h"][self.c].astype(int), T["n"][self.c], T["occupe"][self.c]
        self.base = int(self.h.min()) - 4
        self.v = Volume(self.x1 - self.x0 + 1, int(self.h.max()) - self.base + haut, self.z1 - self.z0 + 1, cave=0, nom="sol_" + ville, graine=graine)
        self.al = np.random.default_rng(graine)
        self.bati = np.zeros(self.h.shape, bool)
        for p in poses:
            if p.get("ville") != ville:
                continue
            f = U.fiche(p["nom"], p["graine"], p["quarts"], {k: q for k, q in p["opts"].items() if k not in ("chevauche", "route", "y")})
            a, b = p["z"] - self.z0, p["x"] - self.x0
            r = self.bati[max(0, a):a + f.bati.shape[0], max(0, b):b + f.bati.shape[1]]
            r |= f.bati[max(0, -a):max(0, -a) + r.shape[0], max(0, -b):max(0, -b) + r.shape[1]]
        self.voie = np.isin(self.occ, (1, 2, 4))
        self.marge = nd.binary_dilation(self.voie, iterations=2)
        self.pris = np.zeros(self.h.shape, bool)

    def ok(self, x, z):
        return self.x0 <= x <= self.x1 and self.z0 <= z <= self.z1

    def haut(self, x, z):
        """Première case libre au-dessus du sol, dans le Volume."""
        return self.h[z - self.z0, x - self.x0] + 1 - self.base

    def libre(self, x, z, voie=True):
        i = (z - self.z0, x - self.x0)
        return self.ok(x, z) and not self.bati[i] and not (voie and self.marge[i]) and self.v.libre(x - self.x0, self.haut(x, z), z - self.z0)

    def cloture(self, pts, trous=(), e="d:grillage_haut", barbeles=False):
        """Grillage le long d'une ligne brisée ; ouvert devant les voies, les bâtiments et dans les trous (x, z, rayon)."""
        for x, z in cases(pts):
            if not self.ok(x, z) or any(math.hypot(x - a, z - b) < r for a, b, r in trous) or not self.libre(x, z):
                continue
            y = self.haut(x, z)
            if e == "d:grillage_haut":                                  # enceinte : trois blocs au moins, mesurés depuis le côté haut d'une pente (enceinte.py, 29/12)
                pile = ENC.colonne(self.T, x, z, y + self.base, lambda a, b: not self.ok(a, b) or self.bati[b - self.z0, a - self.x0])
            else:
                pile = [e]
            for k, q in enumerate(pile):
                if self.v.dedans(x - self.x0, y + k, z - self.z0) and (k == 0 or self.v.libre(x - self.x0, y + k, z - self.z0)):
                    self.v.pose(x - self.x0, y + k, z - self.z0, q)
            self.pris[z - self.z0, x - self.x0] = True

    def pose(self, x, z, nom, face="south"):
        """Objet seul, posé au sol si la place est libre (coin nord-ouest de l'emprise)."""
        if self.libre(x, z):
            coin(self.v, x - self.x0, self.haut(x, z), z - self.z0, nom, face)
            self.pris[z - self.z0, x - self.x0] = True

    def sacs(self, pts, h=1):
        for x, z in pts:
            if self.libre(x, z):
                for k in range(h):
                    self.v.pose(x - self.x0, self.haut(x, z) + k, z - self.z0, "c:sacs_sable")
                self.pris[z - self.z0, x - self.x0] = True

    def dalle(self, m, mat=BETON_P, bord=BETON, use="gravel", part=0.06, niveau=None):
        """Aire revêtue (masque sur la fenêtre) mise à plat, liseré, dalles usées par taches. Renvoie le niveau du sol."""
        m = m & ~self.bati & ~self.voie
        y = int(np.median(self.h[m])) if niveau is None else niveau
        self.T["h"][self.c][m], self.T["n"][self.c][m] = y, 0
        self.h[m] = y
        b = m & ~nd.binary_erosion(m, iterations=1)
        g = nd.gaussian_filter(self.al.normal(size=self.h.shape), 2.2)
        u = m & (g < np.quantile(g[m], part)) if use else np.zeros_like(m)
        for k, q in np.argwhere(m):
            self.v.pose(int(q), y - self.base, int(k), bord if b[k, q] and bord else use if u[k, q] else mat)
        self.pris |= m
        return y

    def cratere(self, x, z, r=3):
        """Trou d'obus : cuvette de terre, bourrelet, gravats."""
        for a in range(x - r - 2, x + r + 3):
            for b in range(z - r - 2, z + r + 3):
                if not self.ok(a, b) or self.bati[b - self.z0, a - self.x0]:
                    continue
                d = math.hypot(a - x, b - z) + self.al.normal() * 0.25
                g = self.haut(a, b)
                if d < r:
                    p = 1 if d > r * 0.55 else 2
                    for k in range(p):
                        self.v.pose(a - self.x0, g - 1 - k, b - self.z0, AIR)
                    self.v.pose(a - self.x0, g - 1 - p, b - self.z0, "coarse_dirt")
                elif d < r + 1.2:
                    self.v.pose(a - self.x0, g - 1, b - self.z0, "coarse_dirt")

    def pelouse(self, boite, marge=2):
        """Rend à la végétation commune le sol libre d'un grand bâtiment enterré : boite (x0, z0, x1, z1) du monde ; seuls le bâti, les voies et une marge restent nets."""
        x0, z0, x1, z1 = boite
        m = np.zeros(self.h.shape, bool)
        m[max(0, z0 - self.z0):z1 - self.z0 + 1, max(0, x0 - self.x0):x1 - self.x0 + 1] = True
        m &= np.isin(self.occ, (8, 9)) & ~nd.binary_dilation(self.bati, iterations=marge) & ~self.voie
        self.occ[m] = 0
        return int(m.sum())

    def sentier(self, pts, large=1.5):
        """Sentier de terre usé par le passage : ligne douce, bords irréguliers, interrompu sur le béton et les voies."""
        import matieres as M                                         # terrain/matieres.py (mis sur le chemin par _militaire_falaise)
        from _militaire_piste import catmull
        P = np.asarray(catmull(pts, 2.0), float)
        zz, xx = np.mgrid[self.z0:self.z1 + 1, self.x0:self.x1 + 1]
        d = np.min([np.hypot(xx - a, zz - b) for a, b in P], axis=0) + nd.gaussian_filter(self.al.normal(size=self.h.shape), 1.6) * 2.2
        m = (d < large) & ~self.bati & ~self.voie & ~self.pris
        self.T["mat"][self.c][m] = M.TERRE
        self.T["n"][self.c][m] = 0
        return int(m.sum())

    def finir(self):
        import _militaire_piste as P
        self.occ[nd.binary_dilation(self.pris, iterations=1) & np.isin(self.occ, (0, 3, 8))] = 7
        return P.vers_points(self.v, self.x0, self.base, self.z0)
