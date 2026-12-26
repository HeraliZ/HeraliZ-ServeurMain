"""Atelier des meubles de la nouvelle carte (deuxième série) : géométrie, ombres de contact, contrôle, écriture des modèles OBJ.

Repère d'un meuble (celui de la classe Meuble) : pixels (16 = un bloc) ; x vers la droite de celui qui le regarde, y vers le haut,
z vers lui. La case 0 est [0,16] x [0,16] x [0,16] : devant, en bas, à gauche ; le meuble va jusqu'à x = 16 L, y = 16 H et,
vers le fond, z = 16 - 16 P. « facing » = le côté montré : le modèle est écrit facing=south.

L'ombre douce (coins, dessous, contact avec le sol) et les teintes sont dans la couleur des sommets (« vc » du format OBJ de
Forge) : les images restent petites et servent à plusieurs meubles.
"""
import math
from contextlib import contextmanager

import numpy as np

FACES = {"droite": (1, 0, 0), "gauche": (-1, 0, 0), "haut": (0, 1, 0), "bas": (0, -1, 0), "avant": (0, 0, 1), "arriere": (0, 0, -1)}
RACCOURCI = {"d": "droite", "g": "gauche", "h": "haut", "b": "bas", "f": "avant", "a": "arriere"}


class Face:
    __slots__ = ("p", "uv", "tex", "teinte", "lum", "ao", "libre")

    def __init__(self, p, uv, tex, teinte, lum, libre):
        self.p, self.uv, self.tex, self.teinte, self.lum, self.libre = np.asarray(p, float), np.asarray(uv, float), tex, teinte, lum, libre
        self.ao = np.ones(4)

    def normale(self):
        n = np.cross(self.p[2] - self.p[0], self.p[3] - self.p[1])
        l = np.linalg.norm(n)
        return n / l if l > 1e-9 else np.array([0, 1.0, 0])

    def aire(self):
        a = np.linalg.norm(np.cross(self.p[1] - self.p[0], self.p[2] - self.p[0]))
        return 0.5 * (a + np.linalg.norm(np.cross(self.p[2] - self.p[0], self.p[3] - self.p[0])))


class Meuble:
    """Un meuble en construction. rendu : solid, cutout_mipped (images trouées) ; appui : ce qui le cache (sol, mur, plafond).

    porteuses : pour un grand objet (véhicule), les cases (largeur, hauteur, profondeur) qui portent chacune un morceau du modèle. Le jeu ne
    dessine un modèle qui dépasse que d'un bloc autour de son cube de 16 : au-delà, il disparaît au bord de l'écran. centre : case du milieu
    de la version à fouiller (le dessin entier est alors écrit une deuxième fois, dans son repère)."""

    def __init__(self, nom, l=1, h=1, p=1, rendu="solid", appui="sol", lumiere=0, boites=None, son="bois", traverse=False, porteuses=None, centre=None):
        self.nom, self.l, self.h, self.p, self.porteuses, self.centre = nom, l, h, p, porteuses, centre
        self.rendu, self.appui, self.lumiere, self.boites, self.son, self.traverse = rendu, appui, lumiere, boites, son, traverse
        self.faces, self.m, self.n = [], np.eye(4), 0
        self.finition = {}                                           # réglages de finir() propres à cet objet
        self.solides = []                                            # collisions d'un grand objet : boîtes dans le repère où elles sont posées
        self.niveau = 0                                              # 0 : de près ; 1 : de loin (44 blocs) ; 2 : d'horizon (96 blocs)
        self.dedans = 0                                              # niveau jusqu'auquel on dessine l'intérieur (faces « libre »)
        self.descend = 0.0                                           # objet posé sur l'eau : points dont il descend sous sa case, une fois fini

    # ------------------------------------------------------------------ repères
    @contextmanager
    def t(self, x=0, y=0, z=0, rx=0, ry=0, rz=0, pivot=(0, 0, 0), ech=1.0):
        """Déplace, tourne (degrés, autour de pivot) et agrandit ce qui est dessiné dans le bloc « with »."""
        garde = self.m
        px, py, pz = pivot
        m = garde @ _dep(x + px, y + py, z + pz)
        for axe, a in (("y", ry), ("x", rx), ("z", rz)):
            if a:
                m = m @ _rot(axe, a)
        if ech != 1.0:
            m = m @ np.diag([ech, ech, ech, 1.0])
        self.m = m @ _dep(-px, -py, -pz)
        try:
            yield self
        finally:
            self.m = garde

    def _pts(self, pts):
        a = np.c_[np.asarray(pts, float), np.ones(len(pts))]
        return (a @ self.m.T)[:, :3]

    # ------------------------------------------------------------------ formes
    def q(self, pts, tex, teinte=None, lum=False, double=False, uv=None, libre=False, tourne=0, garde=False):
        """Quadrilatère (bas gauche, bas droite, haut droite, haut gauche, vu de devant) ; double : les deux côtés ; garde : pièce qui porte les autres
        (pied, mât, bras), gardée de loin même mince : sans elle, le reste paraît flotter."""
        self.n += 1
        if self.niveau and (libre and self.niveau > self.dedans or not garde and _aire(pts) < (6.0, 26.0)[self.niveau - 1]):
            return                                                   # intérieur, ou trop petit pour être vu à cette distance
        if uv is None:
            uv = tex.uv_face(pts, self.n)
        uv = np.roll(np.asarray(uv, float), tourne, 0)
        P = self._pts(pts)
        self.faces.append(Face(P, uv, tex, teinte, lum, libre))
        if double:
            self.faces.append(Face(P[[1, 0, 3, 2]], np.asarray(uv)[[1, 0, 3, 2]], tex, teinte, lum, libre))

    def b(self, x0, y0, z0, x1, y1, z1, mat, sauf="", teinte=None, lum=False, libre=False, garde=False, **f):
        """Boîte. sauf : lettres des faces à ne pas dessiner (d g h b f a) ; f, a, d, g, h, b = image propre à une face (sans teinte), ou (image, teinte)."""
        if self.niveau and not garde and sorted((x1 - x0, y1 - y0, z1 - z0))[1] < (3.0, 7.0)[self.niveau - 1]:
            return
        c = {"droite": [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], "gauche": [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)],
             "haut": [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], "bas": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
             "avant": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], "arriere": [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)]}
        for k, nom in RACCOURCI.items():
            if k in sauf:
                continue
            m, te = (f[k], None) if k in f else (mat, teinte)
            if isinstance(m, tuple):
                m, te = m
            if m is not None:
                self.q(c[nom], m, te, lum, libre=libre, garde=garde and nom not in ("haut", "bas"))

    def anneau(self, bas, haut, mat, teinte=None, lum=False, tours=1.0, v0=0.0, v1=1.0, dedans=False, libre=False):
        """Bande entre deux contours fermés de même nombre de points (vus de dessus, sens inverse des aiguilles)."""
        n = len(bas)
        for i in range(n):
            j = (i + 1) % n
            p = [bas[i], bas[j], haut[j], haut[i]]
            uv = mat.uv_bande(i / n * tours, (i + 1) / n * tours, v0, v1, p)
            if dedans:
                p, uv = [p[1], p[0], p[3], p[2]], [uv[1], uv[0], uv[3], uv[2]]
            self.q(p, mat, teinte, lum, uv=uv, libre=libre)

    def disque(self, contour, mat, teinte=None, lum=False, dessous=False, plat=True, libre=False):
        """Polygone plein découpé en quadrilatères ; plat : l'image est vue de face, posée à plat sur la boîte du contour."""
        c = [np.asarray(p, float) for p in contour]
        n = len(c)
        a = np.array(c)
        lo, hi = a.min(0), a.max(0)
        ax = [k for k in range(3) if hi[k] - lo[k] > 1e-6][:2] if (hi - lo).min() < 1e-6 else [0, 2]
        if len(ax) < 2:
            ax = [0, 2]

        def uv(p):
            u, v = (p[ax[0]] - lo[ax[0]]) / (hi[ax[0]] - lo[ax[0]]), (p[ax[1]] - lo[ax[1]]) / (hi[ax[1]] - lo[ax[1]])
            return mat.point(u, v if ax[1] == 2 else 1 - v, hi[ax[0]] - lo[ax[0]], hi[ax[1]] - lo[ax[1]])
        i, j = 0, n - 1
        while j - i >= 2:
            p = [c[i], c[i + 1], c[j - 1], c[j]] if j - i >= 3 else [c[i], c[i + 1], c[j], c[j]]
            if dessous:
                p = [p[1], p[0], p[3], p[2]] if j - i >= 3 else [p[1], p[0], p[2], p[2]]
            self.q(p, mat, teinte, lum, uv=[uv(x) for x in p], libre=libre)
            i, j = i + 1, j - 1

    def cyl(self, x, y0, z, r, y1, n, mat, r2=None, dessus=True, dessous=False, teinte=None, lum=False, tours=1.0, phase=0.5, v0=0.0, v1=1.0, sz=1.0, libre=False):
        """Cylindre (ou cône tronqué) debout ; dessus, dessous : True (même matière), une image, ou False. sz : aplati en z."""
        r2 = r if r2 is None else r2
        if self.niveau:
            if max(r, r2, abs(y1 - y0) / 2) < (1.2, 3.5)[self.niveau - 1]:
                return
            n = max(5, round(n * 0.6)) if self.niveau == 1 else 4
        c = lambda y, rr: [(x + rr * math.cos(2 * math.pi * (i + phase) / n), y, z - rr * sz * math.sin(2 * math.pi * (i + phase) / n)) for i in range(n)]
        self.anneau(c(y0, r), c(y1, r2), mat, teinte, lum, tours, v0, v1, libre=libre)
        if dessus:
            self.disque(c(y1, r2), mat if dessus is True else dessus, teinte, lum, libre=libre)
        if dessous:
            self.disque(c(y0, r), mat if dessous is True else dessous, teinte, lum, dessous=True, libre=libre)

    def tube(self, pts, r, mat, n=4, teinte=None, bouts=False, lum=False, phase=0.5, libre=False, garde=False):
        """Tube le long d'une ligne brisée (n côtés, coudes ajustés) ; r : un rayon, ou un par point (branche, racine, pointe)."""
        R = list(r) if isinstance(r, (list, tuple)) else [r] * len(pts)
        r = max(R)
        if self.niveau:
            if not garde and r < (0.6, 1.5)[self.niveau - 1]:
                return
            n, bouts = 3, bouts and self.niveau == 1
        P = [np.asarray(p, float) for p in pts]
        k = len(P)
        dirs = [_unit(P[i + 1] - P[i]) for i in range(k - 1)]
        ref = np.array([0, 1.0, 0]) if abs(dirs[0][1]) < 0.9 else np.array([1.0, 0, 0])
        u = _unit(np.cross(ref, dirs[0]))
        v = np.cross(dirs[0], u)
        anneaux = []
        for i in range(k):
            if i == 0:
                d, e = dirs[0], dirs[0]
            elif i == k - 1:
                d, e = dirs[-1], dirs[-1]
            else:
                d, e = _unit(dirs[i - 1] + dirs[i]), dirs[i - 1]
            c = []
            for j in range(n):
                a = 2 * math.pi * (j + phase) / n
                q = P[i] + (u * math.cos(a) + v * math.sin(a)) * R[i]
                # projection sur le plan du coude, le long du segment d'avant
                t = np.dot(P[i] - q, d) / max(0.35, np.dot(e, d))
                c.append(q + e * t)
            anneaux.append(c)
            if 0 < i < k - 1:                                         # le repère tourne avec la ligne
                w = dirs[i]
                u = _unit(u - w * np.dot(u, w))
                v = np.cross(w, u)
        l = 0.0
        for i in range(k - 1):
            dl = float(np.linalg.norm(P[i + 1] - P[i]))
            for j in range(n):
                jj = (j + 1) % n
                p = [anneaux[i][j], anneaux[i][jj], anneaux[i + 1][jj], anneaux[i + 1][j]]
                self.q(p, mat, teinte, lum, uv=mat.uv_tube(j / n, (j + 1) / n, l, l + dl), libre=libre, garde=garde)
            l += dl
        if bouts:
            for c in (anneaux[0][::-1], anneaux[-1]):
                i, j = 0, n - 1
                while j - i >= 2:
                    p = [c[i], c[i + 1], c[j - 1], c[j]] if j - i >= 3 else [c[i], c[i + 1], c[j], c[j]]
                    self.q(p, mat, teinte, lum, uv=mat.uv_tube(0.10, 0.25, 0, r), libre=libre)
                    i, j = i + 1, j - 1

    def coussin(self, x0, y0, z0, x1, y1, z1, mat, r=1.0, teinte=None, sauf="b", h=None):
        """Matelas, coussin : boîte au dessus arrondi (pans coupés tout autour du dessus)."""
        y = y1 - r
        self.b(x0, y0, z0, x1, y, z1, mat, sauf="h" + sauf, teinte=teinte)
        bas = [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]
        ht = [(x0 + r, y1, z1 - r), (x1 - r, y1, z1 - r), (x1 - r, y1, z0 + r), (x0 + r, y1, z0 + r)]
        for i in range(4):
            j = (i + 1) % 4
            if "fdag"[i] in sauf:
                continue
            self.q([bas[i], bas[j], ht[j], ht[i]], mat, teinte)
        self.q(ht, h or mat, teinte)

    def pan(self, pts, tex, axes, teinte=None, lum=False, double=False, libre=False):
        """Quadrilatère sur lequel l'image est projetée bien droit : axes = (axe de u, début, fin, axe de v, bas, haut), dans le repère où l'on dessine."""
        i, a0, a1, j, b0, b1 = axes
        self.q(pts, tex, teinte, lum, double, uv=[tex.abs((p[i] - a0) / (a1 - a0), 1 - (p[j] - b0) / (b1 - b0)) for p in pts], libre=libre)

    def couper(self, axe, *plans):
        """Coupe les faces qui traversent le plan « axe = valeur » (points du modèle) : chaque morceau ira à la case qui le porte."""
        for val in plans:
            self.faces = [g for f in self.faces for g in _couper_face(f, axe, val)]

    def solide(self, x0, y0, z0, x1, y1, z1):
        """Collision d'un grand objet : boîte dans le repère courant (elle suit ses rotations, arrondie à 4 points près)."""
        self.solides.append((np.linalg.inv(self.m), np.array([x0, y0, z0], float), np.array([x1, y1, z1], float), self.m))

    def collisions(self, i, j, k):
        """Boîtes de collision de la case (largeur, hauteur, profondeur), dans son repère."""
        o, out, grille = np.array([16.0 * i, 16.0 * j, -16.0 * k]), [], np.zeros((4, 4, 4), bool)
        c = (np.mgrid[0:4, 0:4, 0:4].reshape(3, -1).T + 0.5) * 4 + o
        for inv, lo, hi, m in self.solides:
            r = np.abs(m[:3, :3])
            if np.allclose(np.sort(r, 1)[:, :2], 0, atol=1e-6):      # droite : boîte exacte
                a, b = m[:3, :3] @ lo + m[:3, 3], m[:3, :3] @ hi + m[:3, 3]
                a, b = np.maximum(np.minimum(a, b) - o, 0), np.minimum(np.maximum(a, b) - o, 16)
                if (b - a > 0.3).all():
                    out.append((*a, *b))
            else:
                p = (np.c_[c, np.ones(len(c))] @ inv.T)[:, :3]
                grille |= ((p > lo - 0.5) & (p < hi + 0.5)).all(1).reshape(4, 4, 4)
        g = grille.copy()
        while g.any():                                               # petits cubes voisins réunis en boîtes
            x, y, z = np.argwhere(g)[0]
            X, Yy, Zz = x + 1, y + 1, z + 1
            while X < 4 and g[X, y, z]:
                X += 1
            while Zz < 4 and g[x:X, y, Zz].all():
                Zz += 1
            while Yy < 4 and g[x:X, Yy, z:Zz].all():
                Yy += 1
            g[x:X, y:Yy, z:Zz] = False
            out.append((4.0 * x, 4.0 * y, 4.0 * z, 4.0 * X, 4.0 * Yy, 4.0 * Zz))
        return out

    def _bloc_de(self, f, objets):
        """Rang du bloc où se trouve le milieu de la face."""
        c, d = f.p.mean(0), []
        for _, (i0, j0, k0), (l, h, p), _ in objets:
            lo = np.array([16.0 * i0, 16.0 * j0, 16 - 16.0 * (k0 + p)])
            d.append(float(np.linalg.norm(np.maximum(np.maximum(lo - c, c - lo - 16.0 * np.array([l, h, p])), 0))))
        return int(np.argmin(d))

    def ajuster(self, objets):
        """Grand objet en plusieurs blocs = [(suffixe, case d'origine (i, j, k), taille (l, h, p), centre ou None)] : coupe les faces qui ne tiendraient
        dans aucune case de leur bloc à un bloc près. À faire avant finir(), pour que les ombres suivent."""
        reste, out = [(f, 0) for f in self.faces], []
        while reste:
            f, n = reste.pop()
            _, (i0, j0, k0), (l, h, p), _ = objets[self._bloc_de(f, objets)]
            lo, hi = f.p.min(0), f.p.max(0)
            coupe = None
            for axe, (c0, c1) in enumerate(((i0, i0 + l), (j0, j0 + h), (1 - k0 - p, 1 - k0))):
                a, b = max(c0, math.ceil((hi[axe] - 17.2) / 16) - 1), min(c1 - 1, math.floor((lo[axe] + 17.2) / 16))
                if a > b:                                            # aucune case : on coupe au bord de bloc le plus proche du milieu
                    # de préférence tous les deux blocs, aux mêmes plans pour toutes les faces : deux faces voisines se coupent au même endroit
                    v, t = 16.0 * round((lo[axe] + hi[axe]) / 32), 32.0 * round((lo[axe] + hi[axe]) / 64)
                    for w in (t, t + 32, t - 32, v, v + 16, v - 16):
                        if lo[axe] + 0.4 < w < hi[axe] - 0.4:
                            coupe = (axe, w)
                            break
                if coupe:
                    break
            if coupe is None or n > 8:
                out.append(f)
            else:
                reste += [(g, n + 1) for g in _couper_face(f, *coupe)]
        self.faces = out[::-1]

    def morceler(self, objets, pres=None):
        """Range les faces dans leurs blocs et choisit les cases porteuses (pres : les blocs de la version de près, mêmes cases qu'eux). Rend les blocs."""
        blocs = []
        for suffixe, (i0, j0, k0), (l, h, p), centre in objets:
            b = Meuble(self.nom + suffixe, l, h, p, self.rendu, self.appui, self.lumiere, None, self.son, self.traverse, centre=centre)
            b.o = np.array([16.0 * i0, 16.0 * j0, -16.0 * k0])
            b.niveau = self.niveau
            b.boites_cases = [self.collisions(i0 + c % l, j0 + c // (l * p), k0 + c // l % p) for c in range(l * h * p)] if pres is None else None
            blocs.append(b)
        for f in self.faces:
            blocs[self._bloc_de(f, objets)].faces.append(f)
        for b in blocs:
            for f in b.faces:
                f.p = f.p - b.o
            b.porteuses = b._choisir() if pres is None else pres[b.nom].porteuses
        return blocs

    def _choisir(self):
        """Plus petit choix (glouton) de cases porteuses : à chaque tour, celle qui contient le plus de faces encore sans case, la plus centrale d'abord."""
        lo, hi = np.array([f.p.min(0) for f in self.faces]), np.array([f.p.max(0) for f in self.faces])
        reste, out = np.ones(len(lo), bool), []
        cases = [(i, j, k) for j in range(self.h) for k in range(self.p) for i in range(self.l)]
        tient = {c: ((lo > np.array([16.0 * c[0], 16.0 * c[1], -16.0 * c[2]]) - 17.4) & (hi < np.array([16.0 * c[0], 16.0 * c[1], -16.0 * c[2]]) + 33.4)).all(1) for c in cases}
        while reste.any():
            c = max(cases, key=lambda c: (int((tient[c] & reste).sum()), -abs(c[0] - (self.l - 1) / 2) - abs(c[1] - (self.h - 1) / 2) - abs(c[2] - (self.p - 1) / 2)))
            if not (tient[c] & reste).any():
                break
            out.append(c)
            reste &= ~tient[c]
        return out

    def repartir(self):
        """{rang de la case : ses faces}. Chaque face va à la case porteuse la plus proche qui la contient à un bloc près."""
        if not self.porteuses:
            return {0: self.faces}, []
        out, defauts = {(j * self.p + k) * self.l + i: [] for i, j, k in self.porteuses}, []
        reste = [(f, 0) for f in self.faces]
        while reste:
            f, n = reste.pop(0)
            lo, hi, choix = f.p.min(0), f.p.max(0), []
            for i, j, k in self.porteuses:
                o = np.array([16.0 * i, 16.0 * j, -16.0 * k])
                if (lo > o - 17.6).all() and (hi < o + 33.6).all():
                    choix.append((float(np.linalg.norm((lo + hi) / 2 - o - 8)), (j * self.p + k) * self.l + i))
            axe = int(np.argmax(hi - lo))
            v = 16.0 * round((lo[axe] + hi[axe]) / 32)
            if choix:
                out[min(choix)[1]].append(f)
            elif self.niveau and n < 6 and lo[axe] + 0.5 < v < hi[axe] - 0.5:            # version de loin : mêmes cases que celle de près, on recoupe
                reste += [(g, n + 1) for g in _couper_face(f, axe, v)]
            else:
                defauts.append("%s : face trop grande pour une case porteuse, de %s à %s" % (self.nom, np.round(lo, 1), np.round(hi, 1)))
        return out, defauts

    # ------------------------------------------------------------------ finitions
    def finir(self, dur=0.60, portee=9.0, rayons=36, souder=False, regard=1e9):
        """Retire les faces cachées, calcule l'ombre douce de chaque sommet, contrôle les faces superposées. Rend la liste des défauts.
        regard : au-delà de cette distance, le sol ne cache plus rien (dessous d'une aile ou d'une pale, vu par un joueur)."""
        tri = _triangles([f for f in self.faces if not f.tex.ajour])
        dirs = _hemisphere(rayons)
        garde = []
        for f in self.faces:
            n = f.normale()
            if f.aire() < 1e-3:
                continue
            # les points du bord comptent : d'une bride enfilée sur un tuyau, on ne voit que le liseré
            g = np.array([0.006, 0.12, 0.37, 0.63, 0.88, 0.994] if f.aire() > 14 else [0.01, 0.5, 0.99])
            uv = np.array([(u, v) for v in g for u in g])
            u, v = uv[:, :1], uv[:, 1:]
            pts = (f.p[0] * (1 - u) + f.p[1] * u) * (1 - v) + (f.p[3] * (1 - u) + f.p[2] * u) * v + n * 0.02
            occ, sort = self._rayons(pts, _orienter(dirs, n), tri, portee, regard)
            if not f.libre and sort.max() <= 0:
                continue                                             # aucun rayon ne sort : personne ne la verra jamais
            # plan d'ombre ajusté sur les points qu'on voit (ceux recouverts par un autre objet ne comptent pas)
            vu = sort > 0.07
            if vu.sum() >= 4:
                A = np.c_[np.ones(len(uv)), uv, uv[:, 0] * uv[:, 1]]
                reg = np.diag([0, 1, 1, 1]) * 0.10 * vu.sum()
                c = np.linalg.solve(A[vu].T @ A[vu] + reg + np.eye(4) * 1e-6, A[vu].T @ occ[vu])
                coin = np.clip(np.array([(1, 0, 0, 0), (1, 1, 0, 0), (1, 1, 1, 1), (1, 0, 1, 0)]) @ c, occ[vu].min(), occ[vu].max())
            else:
                coin = np.full(4, occ[vu].mean() if vu.any() else 0.7)
            f.ao = 1 - dur * (0.62 if f.tex.clair else 1.0) * np.clip(coin * 1.10, 0, 1) ** 1.15
            garde.append(f)
        self.faces = garde
        if souder:                                                   # grandes faces coupées en morceaux : même ombre de part et d'autre de la coupe
            coins = {}
            for f in garde:
                n = tuple(np.round(f.normale() * 20).astype(int))
                for i in range(4):
                    coins.setdefault((n, f.tex.nom, tuple(np.round(f.p[i] * 8).astype(int))), []).append((f, i))
            for l in coins.values():
                m = float(np.mean([f.ao[i] for f, i in l]))
                for f, i in l:
                    f.ao[i] = m
        return self.superposees()

    def _rayons(self, pts, w, tri, portee, regard=1e9):
        """Part cachée (pondérée par la distance) et part des rayons qui sortent librement, pour chaque point, dans les directions w."""
        t = _lancer(pts, w, *tri)
        libre = t > 1e8
        # le sol, le mur ou le plafond qui porte le meuble
        for axe, val, sens in {"sol": ((1, 0.0, -1),), "mur": ((2, 16.0 - 16 * self.p, -1),), "plafond": ((1, 16.0 * self.h, 1),), "rien": ()}[self.appui]:
            dd = np.tile(w[:, axe] * sens, (len(pts), 1))
            l = np.where(dd > 1e-6, (val - pts[:, axe:axe + 1]) * sens / np.where(dd > 1e-6, dd, 1), 1e9)
            l = np.where(l > -0.2, np.maximum(l, 0), 1e9)
            t = np.minimum(t, l)
            libre &= l > min(regard, 1e8)
        return np.where(t < portee, 1 - t / portee, 0).mean(1), libre.mean(1)

    def superposees(self):
        """Paires de faces visibles du même côté, dans le même plan et qui se recouvrent : elles scintilleraient."""
        out = []
        N = [f.normale() for f in self.faces]
        D = [float(n @ f.p[0]) for n, f in zip(N, self.faces)]
        for i, f in enumerate(self.faces):
            for j in range(i + 1, len(self.faces)):
                g = self.faces[j]
                if N[i] @ N[j] < 0.9999 or abs(D[i] - float(N[i] @ g.p.mean(0))) > 0.018:
                    continue
                if max(abs(float(N[i] @ p) - D[i]) for p in g.p) > 0.018:
                    continue
                s = _commun(f, g, N[i])
                if s > 0.12:                                         # en dessous : un coude de tube, invisible
                    out.append("%s : faces superposées sur %.2f px2 vers %s" % (self.nom, s, np.round(g.p.mean(0), 1)))
        return out

    def enfoncer(self):
        """Descend l'objet dans l'eau (à faire après finir(), qui le voit posé à plat)."""
        for f in self.faces:
            f.p = f.p - np.array([0, self.descend, 0])

    def hors_boite(self, marge=0.6):
        a = np.concatenate([f.p for f in self.faces])
        lo, hi = a.min(0), a.max(0)
        b0, b1 = np.array([0, -self.descend, 16 - 16 * self.p]), np.array([16 * self.l, 16 * self.h, 16])
        if (lo < b0 - marge).any() or (hi > b1 + marge).any():
            return ["%s : dépasse de son encombrement (%s à %s)" % (self.nom, np.round(lo, 1), np.round(hi, 1))]
        return []

    # ------------------------------------------------------------------ écriture
    def obj(self, mtl, faces=None, case=(0, 0, 0)):
        """Fichier OBJ ; faces : seulement celles-là ; case : celle qui le porte (l'origine du fichier)."""
        vs, vts, vns, vcs, corps, mat = {}, {}, {}, {}, [], None
        ind = lambda d, k: d.setdefault(k, len(d) + 1)
        o = np.array([16.0 * case[0], 16.0 * case[1], -16.0 * case[2]])
        for f in sorted(self.faces if faces is None else faces, key=lambda f: (f.tex.planche, f.lum)):
            m = f.tex.planche + ("_lum" if f.lum else "")
            if m != mat:
                corps.append("usemtl " + m)
                mat = m
            n = ind(vns, "%.3f %.3f %.3f" % tuple(f.normale() + 0.0))
            t = np.asarray(f.teinte or (1, 1, 1), float)
            l = []
            for p, uv, ao in zip(f.p, f.uv, f.ao):
                c = np.clip(t * (1.0 if f.lum else ao), 0, 1)
                s = "%d/%d/%d/%d" % (ind(vs, "%.4f %.4f %.4f" % tuple((p - o) / 16 + 0.0)), ind(vts, "%.5f %.5f" % tuple(uv)), n, ind(vcs, "%.2f %.2f %.2f 1" % tuple(c)))
                if s not in l:
                    l.append(s)
            if len(l) >= 3:
                corps.append("f " + " ".join(l))
        L = ["mtllib " + mtl] + ["v " + k for k in vs] + ["vt " + k for k in vts] + ["vn " + k for k in vns] + ["vc " + k for k in vcs]
        return "\n".join(L + corps) + "\n"


def sens(q, dehors):
    """Ordre des quatre coins pour que la face regarde vers « dehors »."""
    p = np.asarray(q, float)
    n = np.cross(p[2] - p[0], p[3] - p[1])
    return (0, 1, 2, 3) if n @ np.asarray(dehors, float) > 0 else (1, 0, 3, 2)


def _aire(pts):
    a, b, c, d = (np.asarray(p, float) for p in pts)
    return 0.5 * (np.linalg.norm(np.cross(b - a, c - a)) + np.linalg.norm(np.cross(c - a, d - a)))


def _couper_face(f, axe, val):
    d = f.p[:, axe] - val
    if d.min() > -0.02 or d.max() < 0.02:
        return [f]
    out, n = [], 3 if np.allclose(f.p[2], f.p[3]) else 4
    for s in (1, -1):
        P, U, O = [], [], []
        for a in range(n):
            b = (a + 1) % n
            if d[a] * s >= -1e-9:
                P.append(f.p[a])
                U.append(f.uv[a])
                O.append(f.ao[a])
            if d[a] * d[b] < -1e-12:
                t = d[a] / (d[a] - d[b])
                P.append(f.p[a] + (f.p[b] - f.p[a]) * t)
                U.append(f.uv[a] + (f.uv[b] - f.uv[a]) * t)
                O.append(f.ao[a] + (f.ao[b] - f.ao[a]) * t)
        for i in range(1, len(P) - 1, 2):
            k = [0, i, i + 1, i + 2 if i + 2 < len(P) else i + 1]
            g = Face([P[x] for x in k], [U[x] for x in k], f.tex, f.teinte, f.lum, f.libre)
            g.ao = np.array([O[x] for x in k])
            out.append(g)
    return out


# ==================================================================== calculs
def _lancer_boucle(pts, w, a, e1, e2):
    """Distance au premier obstacle, pour chaque point et chaque direction (1e9 : rien)."""
    n, d, m = len(pts), len(w), len(a)
    out = np.full((n, d), 1e9)
    for i in range(n):
        o0, o1, o2 = pts[i, 0], pts[i, 1], pts[i, 2]
        for j in range(d):
            r0, r1, r2 = w[j, 0], w[j, 1], w[j, 2]
            mieux = 1e9
            for k in range(m):
                h0, h1, h2 = r1 * e2[k, 2] - r2 * e2[k, 1], r2 * e2[k, 0] - r0 * e2[k, 2], r0 * e2[k, 1] - r1 * e2[k, 0]
                det = e1[k, 0] * h0 + e1[k, 1] * h1 + e1[k, 2] * h2
                if abs(det) < 1e-9:
                    continue
                q0, q1, q2 = o0 - a[k, 0], o1 - a[k, 1], o2 - a[k, 2]
                u = (q0 * h0 + q1 * h1 + q2 * h2) / det
                if u < -1e-6 or u > 1 + 1e-6:
                    continue
                g0, g1, g2 = q1 * e1[k, 2] - q2 * e1[k, 1], q2 * e1[k, 0] - q0 * e1[k, 2], q0 * e1[k, 1] - q1 * e1[k, 0]
                v = (r0 * g0 + r1 * g1 + r2 * g2) / det
                if v < -1e-6 or u + v > 1 + 1e-6:
                    continue
                l = (e2[k, 0] * g0 + e2[k, 1] * g1 + e2[k, 2] * g2) / det
                if 1e-3 < l < mieux:
                    mieux = l
            out[i, j] = mieux
    return out


def _lancer_numpy(pts, w, a, e1, e2):
    k, d = len(pts), len(w)
    O, D = np.repeat(pts, d, 0), np.tile(w, (k, 1))
    t = np.full(len(O), 1e9)
    for s in range(0, len(O), 4000):
        o, r = O[s:s + 4000, None], D[s:s + 4000, None]
        h = np.cross(r, e2[None])
        det = (e1[None] * h).sum(-1)
        inv = 1 / np.where(np.abs(det) < 1e-9, 1e9, det)
        q = o - a[None]
        u = (q * h).sum(-1) * inv
        g = np.cross(q, e1[None])
        v = (r * g).sum(-1) * inv
        l = (e2[None] * g).sum(-1) * inv
        ok = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (l > 1e-3) & (np.abs(det) > 1e-9)
        t[s:s + 4000] = np.where(ok, l, 1e9).min(1)
    return t.reshape(k, d)


try:                                                                 # numba, s'il est là : cent fois plus rapide, mêmes nombres
    from numba import njit
    _lancer = njit(cache=False)(_lancer_boucle)
except ImportError:
    _lancer = _lancer_numpy


def _dep(x, y, z):
    m = np.eye(4)
    m[:3, 3] = x, y, z
    return m


def _rot(axe, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    m = np.eye(4)
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axe]
    m[i, i], m[i, j], m[j, i], m[j, j] = c, -s, s, c
    return m


def _unit(v):
    return v / max(1e-9, np.linalg.norm(v))


def _triangles(faces):
    a, b, c = [], [], []
    for f in faces:
        for t in ((0, 1, 2), (0, 2, 3)):
            a.append(f.p[t[0]])
            b.append(f.p[t[1]])
            c.append(f.p[t[2]])
    a, b, c = np.array(a), np.array(b), np.array(c)
    return a, b - a, c - a


def _hemisphere(n):
    """Directions réparties sur la demi-sphère z > 0, pondérées vers la normale."""
    i = np.arange(n) + 0.5
    r, a = np.sqrt(i / n), i * 2.399963
    return np.c_[r * np.cos(a), r * np.sin(a), np.sqrt(np.maximum(0.004, 1 - r * r))]


def _orienter(d, n):
    r = np.array([0, 1.0, 0]) if abs(n[1]) < 0.9 else np.array([1.0, 0, 0])
    u = _unit(np.cross(r, n))
    v = np.cross(n, u)
    return d[:, :1] * u + d[:, 1:2] * v + d[:, 2:] * n


def _commun(f, g, n):
    """Surface commune de deux faces du même plan."""
    u = _unit(np.cross([0, 1.0, 0] if abs(n[1]) < 0.9 else [1.0, 0, 0], n))
    v = np.cross(n, u)
    pr = lambda q: np.c_[q @ u, q @ v]
    a, c = pr(f.p), [tuple(p) for p in pr(g.p)]
    for i in range(4):
        o, e = a[i], a[(i + 1) % 4] - a[i]
        if abs(e).max() < 1e-7 or not c:
            continue
        d = lambda p: e[0] * (p[1] - o[1]) - e[1] * (p[0] - o[0])
        r = []
        for j in range(len(c)):
            p, q = c[j], c[(j + 1) % len(c)]
            dp, dq = d(p), d(q)
            if dp >= 0:
                r.append(p)
            if (dp >= 0) != (dq >= 0):
                t = dp / (dp - dq)
                r.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        c = r
    return abs(sum(c[i][0] * c[(i + 1) % len(c)][1] - c[(i + 1) % len(c)][0] * c[i][1] for i in range(len(c)))) / 2 if len(c) > 2 else 0.0


# ==================================================================== images
class Image2:
    """Une image d'une planche. pose = (x, y, l, h) en points ; dens = points par pixel de modèle ; fil : le veinage suit la longueur.
    clair : linge blanc, il se renvoie sa propre lumière (ombres plus légères). ajour : vitres percées, la lumière et le regard passent."""
    clair = ajour = False

    def __init__(self, nom, planche, pose, cote, dens=4.0, fit=False, fil=False):
        self.nom, self.planche, self.pose, self.cote, self.dens, self.fit, self.fil = nom, planche, pose, cote, dens, fit, fil

    def abs(self, u, v):
        """Point de l'image (0..1, v vers le bas) en coordonnées de la planche, un demi-point en dedans des bords."""
        x, y, l, h = self.pose
        W, H = self.cote
        return ((x + 0.4 + (l - 0.8) * min(1, max(0, u))) / W, (y + 0.4 + (h - 0.8) * min(1, max(0, v))) / H)

    def _place(self, a, b, k):
        """Morceau de a x b points dans l'image (décalé selon k), réduit s'il est trop grand."""
        _, _, l, h = self.pose
        ru, rv = min(1.0, a / l), min(1.0, b / h)
        r = np.random.default_rng(1000 + k * 7919)
        ou, ov = r.random() * (1 - ru), r.random() * (1 - rv)
        return ou, ov, ru, rv

    def uv_face(self, pts, k=0):
        if self.fit:
            return [self.abs(0, 1), self.abs(1, 1), self.abs(1, 0), self.abs(0, 0)]
        p = np.asarray(pts, float)
        a = max(np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[2] - p[3])) * self.dens
        b = max(np.linalg.norm(p[3] - p[0]), np.linalg.norm(p[2] - p[1])) * self.dens
        if self.fil and b > a:                                       # veinage dans le sens de la longueur
            ou, ov, ru, rv = self._place(b, a, k)
            return [self.abs(ou, ov), self.abs(ou, ov + rv), self.abs(ou + ru, ov + rv), self.abs(ou + ru, ov)]
        ou, ov, ru, rv = self._place(a, b, k)
        return [self.abs(ou, ov + rv), self.abs(ou + ru, ov + rv), self.abs(ou + ru, ov), self.abs(ou, ov)]

    def uv_bande(self, u0, u1, v0, v1, pts):
        if self.fit:
            a, b = u0 % 1.0, u1 % 1.0 or 1.0
            if b < a:
                b = 1.0
            return [self.abs(a, 1 - v0), self.abs(b, 1 - v0), self.abs(b, 1 - v1), self.abs(a, 1 - v1)]
        # matière : continue autour de la pièce (réduite si le tour est plus long que l'image)
        p = np.asarray(pts, float)
        _, _, l, h = self.pose
        tour = max(np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[2] - p[3])) / max(1e-6, u1 - u0) * self.dens
        ru, rv = min(1.0, tour / l), min(1.0, np.linalg.norm(p[3] - p[0]) * self.dens / h)
        return [self.abs(u0 * ru, rv), self.abs(u1 * ru, rv), self.abs(u1 * ru, 0), self.abs(u0 * ru, 0)]

    def uv_tube(self, j0, j1, l0, l1):
        """Tube : u = tour du tube (reflets toujours à la même place), v = longueur."""
        if self.fit:
            L = self.pose[3] / self.dens
            a = l0 % L / L
            b = min(1.0, a + (l1 - l0) / L)
            return [self.abs(j0, a), self.abs(j1, a), self.abs(j1, b), self.abs(j0, b)]
        d = (l1 - l0) * self.dens
        ou, ov, ru, rv = self._place(d, 6, int(j0 * 13 + l0))
        return [self.abs(ou, ov), self.abs(ou, ov + rv), self.abs(ou + ru, ov + rv), self.abs(ou + ru, ov)]

    def point(self, u, v, a, b):
        if self.fit:
            return self.abs(u, v)
        _, _, l, h = self.pose
        return self.abs(0.5 + (u - 0.5) * min(1.0, a * self.dens / l), 0.5 + (v - 0.5) * min(1.0, b * self.dens / h))
