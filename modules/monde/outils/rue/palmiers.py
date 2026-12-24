"""Palmiers du désert : tronc rond en écailles, tronc penché en courbe, couronnes de palmes arquées (coupées en cases), palmes seules, jeune palmier.

Tout est en faces (OBJ) ; l'ombre (ciel vu depuis chaque point, feuillage au-dessus, rondeur du tronc) est cuite dans la couleur des sommets."""
import math

import numpy as np

import palmes_textures as T
from geo import Face, Planche, deplacer, repartir, tourner

AXE = np.array([8.0, 0.0, 8.0])                                       # axe du tronc dans la case
COTES = 8
PAN = 12                                                               # points d'image par pan du tronc


# ------------------------------------------------------------------------------------------------ images
def planche():
    P = Planche("palmier", 512, 256)
    al = np.random.default_rng
    LB, HB = 232, 34
    vert = dict(clair=(0.600, 0.715, 0.330), fonce=(0.235, 0.340, 0.140), nervure=(0.760, 0.735, 0.410), bout=(0.720, 0.710, 0.360))
    P.poser("verte0", T.demi_palme(LB, HB, al(1), **vert))
    P.poser("verte1", T.demi_palme(LB, HB, al(12), **dict(vert, clair=(0.565, 0.690, 0.320), fonce=(0.215, 0.325, 0.140))))
    P.poser("agee", T.demi_palme(LB, HB, al(23), clair=(0.670, 0.690, 0.335), fonce=(0.310, 0.335, 0.150), nervure=(0.760, 0.680, 0.380), bout=(0.750, 0.620, 0.335), manque=0.06))
    P.poser("dessous0", T.demi_palme(LB, HB, al(1), clair=(0.700, 0.785, 0.430), fonce=(0.350, 0.450, 0.215), nervure=(0.860, 0.820, 0.520), bout=(0.750, 0.745, 0.430), dessous=True))
    P.poser("dessous1", T.demi_palme(LB, HB, al(23), clair=(0.730, 0.740, 0.420), fonce=(0.390, 0.410, 0.210), nervure=(0.840, 0.760, 0.480), bout=(0.760, 0.650, 0.370), dessous=True, manque=0.06))
    P.poser("seche0", T.demi_palme(LB, HB, al(4), clair=(0.690, 0.565, 0.375), fonce=(0.360, 0.265, 0.165), nervure=(0.640, 0.520, 0.345), bout=(0.590, 0.450, 0.285), seche=0.7, manque=0.09))
    ec = dict(tons=[(0.610, 0.510, 0.395), (0.555, 0.460, 0.355), (0.655, 0.555, 0.435), (0.585, 0.505, 0.410)], creux=(0.205, 0.158, 0.118), levre=(0.835, 0.745, 0.600))
    P.poser("ecorce0", T.ecorce(COTES, al(5), 2, 16, PAN, 6, **ec), tour=True)
    P.poser("ecorce1", T.ecorce(COTES, al(55), 2, 16, PAN, 6, **ec), tour=True)
    P.poser("moignons", T.ecorce(COTES, al(7), 2, 16, 14, 12, tons=[(0.600, 0.485, 0.340), (0.550, 0.435, 0.300), (0.660, 0.545, 0.385)], creux=(0.205, 0.155, 0.11),
                                 levre=(0.850, 0.745, 0.550), dent=0.6, vert=((0.600, 0.620, 0.320), 0.6)), tour=True)
    P.poser("dattes", T.dattes(24, 44, al(8)))
    P.poser("racines", T.racines(96, 24, al(6), [(0.55, 0.45, 0.34), (0.47, 0.38, 0.28), (0.63, 0.53, 0.41)], (0.17, 0.13, 0.095)), tour=True)
    # à la fin : les palmiers de décor gardent leur place dans la planche
    P.poser("ecorce_haute", np.concatenate([T.ecorce(COTES, al(k), 2, 16, PAN, 6, **ec)[a:b] for k, a, b in ((5, 0, 38), (55, 6, 38))], 0), tour=True)      # quatre rangs : arbres palmiers
    from arbres_textures import coupe
    P.poser("coupe_palmier", coupe(32, 77, (0.74, 0.60, 0.42), (0.52, 0.38, 0.24)))
    return P


# ------------------------------------------------------------------------------------------------ tronc
def lumiere_tour(az):
    """Clarté d'une paroi verticale qui regarde l'azimut az (0 = nord, sens des aiguilles) : comme les blocs du jeu (nord et sud 0,8, est et ouest 0,6),
    mais en continu : le tronc paraît rond."""
    s, c = math.sin(az), math.cos(az)
    return 0.6 * s * s + 0.8 * c * c


def anneau(P, cle, c0, r0, y0, c1, r1, y1, v0, v1, decal=0, pan=PAN, ombre=(1.0, 1.0), teinte=(1, 1, 1), tours=COTES, fixe=False):
    """Une rangée de pans entre deux cercles (centres c0, c1 en x, z) ; v0, v1 : lignes de l'image en bas et en haut ; decal : pans de décalage ;
    fixe : même clarté tout autour (pièce que l'état du bloc fait tourner)."""
    x, y, l, h = P.lieux[cle]
    out = []
    for i in range(tours):
        a0, a1 = 2 * math.pi * (i / tours), 2 * math.pi * ((i + 1) / tours)
        def pt(c, r, a, yy):  # noqa: E306
            return (c[0] + r * math.sin(a), yy, c[1] - r * math.cos(a))
        k = (i + decal) % tours
        u0, u1 = x + k * pan, x + (k + 1) * pan
        p = [pt(c1, r1, a1, y1), pt(c0, r0, a1, y0), pt(c0, r0, a0, y0), pt(c1, r1, a0, y1)]
        uv = [(u1, y + v1), (u1, y + v0), (u0, y + v0), (u0, y + v1)]
        t = np.array(teinte, float)
        g0, g1 = (0.875, 0.875) if fixe else (lumiere_tour(a0) / 0.8, lumiere_tour(a1) / 0.8)
        vc = [t * g1 * ombre[1], t * g1 * ombre[0], t * g0 * ombre[0], t * g0 * ombre[1]]
        out.append(Face(p, uv, vc))
    cx = ((c0[0] + c1[0]) / 2, (c0[1] + c1[1]) / 2)
    for i, f in enumerate(out):                                        # la normale s'éloigne de l'axe
        m, n = f.p.mean(0), f.normale()
        if (m[0] - cx[0]) * n[0] + (m[2] - cx[1]) * n[2] < 0:
            out[i] = Face(f.p[::-1], f.uv[::-1], f.vc[::-1])
    return out


R0, R1 = 3.2, 3.95                                                    # rayon en bas et en haut d'un anneau d'écailles (7 px en moyenne)
CLAIR = 1.12                                                          # clarté générale du tronc (les côtés d'un bloc font 0,6 à 0,8)


def droit(y):
    return (8.0, 8.0)


# troncs penchés : (décalage total en blocs, nombre de blocs de haut, forme) ; tout part du bas, incliné, et se redresse
COURBES = [(1.0, 5, 2.1), (2.0, 7, 2.2)]


def _avance(y, courbe):
    """Décalage du centre (px, vers l'avant) à la hauteur y (px) depuis le bas."""
    d, h, e = COURBES[courbe]
    k = min(1.0, max(0.0, y / 16 / h))
    x = d * 16 * (1 - (1 - k) ** e)
    if y < 0:
        x = d * 16 * e / h / 16 * y
    return x


def morceaux(courbe):
    """[(case avancée de tant de blocs, hauteur)] des blocs d'un tronc penché."""
    return [(int(math.floor(_avance((j + 0.5) * 16, courbe) / 16 + 0.5)), j) for j in range(COURBES[courbe][1])]


def penche(P, courbe, j, sens):
    """Bloc j du tronc penché, vers « sens » (vecteur horizontal (x, z)) ; dessiné dans la case qui le porte."""
    c, _ = morceaux(courbe)[j]

    def axe(y):
        a = _avance(y + 16 * j, courbe) - 16 * c
        return (8 + sens[0] * a, 8 + sens[1] * a)
    return pied(P, axe, courbe) if j == 0 else stipe(P, axe, j % 2)


def stipe(P, axe=droit, var=0, y0=0.0):
    """Un bloc de tronc : deux anneaux d'écailles. axe(y) -> (x, z) du centre à la hauteur y (px)."""
    out = []
    H = 38                                                             # 2 rangs de 16 points et 6 de pointes
    for k in range(2):
        b, h = y0 + 8 * k, y0 + 8 * (k + 1)
        # l'anneau descend d'un pixel dans celui du dessous (pas de jour vu d'en haut) et ses pointes montent de 1,5 px sur le suivant
        yb, yh = b - 1.0, h + 1.5
        out += anneau(P, "ecorce%d" % ((var + k) % 2), axe(yb), R0 - 0.07, yb, axe(yh), R1 + 0.12, yh, H, 0, decal=(3 * var + 5 * k) % COTES, ombre=(0.80 * CLAIR, 1.0 * CLAIR))
    return out


def pied(P, axe=droit, var=0):
    """Bas du tronc : bourrelet de racines, puis les écailles."""
    out = anneau(P, "racines", axe(-1), 6.1, -1.0, axe(4.6), 4.35, 4.6, 24, 1, ombre=(0.72 * CLAIR, 0.92 * CLAIR))
    out += anneau(P, "ecorce1", axe(3.4), 3.55, 3.4, axe(9.4), 4.25, 9.4, 26, 0, decal=2, ombre=(0.74 * CLAIR, 0.98 * CLAIR))
    out += anneau(P, "ecorce0", axe(7), 3.13, 7.0, axe(17.5), R1 + 0.12, 17.5, 38, 0, decal=(3 * var + 5) % COTES, ombre=(0.78 * CLAIR, 1.0 * CLAIR))
    return out


def haut(P, axe=droit):
    """Haut du tronc, sous la couronne : moignons des vieilles palmes, de plus en plus ouverts ; dans l'ombre des palmes."""
    out = anneau(P, "ecorce1", axe(-1), R0 - 0.07, -1.0, axe(6.8), 4.15, 6.8, 32, 0, decal=3, ombre=(0.80 * CLAIR, 0.90 * CLAIR))
    out += anneau(P, "moignons", axe(4.4), 3.3, 4.4, axe(13.6), 5.1, 13.6, 44, 4, decal=1, pan=14, ombre=(0.66 * CLAIR, 0.90 * CLAIR))
    out += anneau(P, "moignons", axe(10.4), 3.6, 10.4, axe(20.5), 6.0, 20.5, 44, 0, decal=4, pan=14, ombre=(0.58 * CLAIR, 0.86 * CLAIR))
    return out


# ------------------------------------------------------------------------------------------------ palmes
class Palme:
    """Une palme : nervure courbe, deux moitiés en V, dessus et dessous."""

    def __init__(self, az, th0, th1, L, racine=(1.5, 5.0), larg=7.6, v0=30, v1=-15, roulis=0.0, n=5, exp=1.25, image="verte0", envers="dessous0", teinte=(1, 1, 1), debut=0.0, fin=1.0, lacet=0.0):
        r = math.radians
        self.az, self.th0, self.th1, self.L, self.racine, self.larg = r(az), r(th0), r(th1), L, racine, larg
        self.v0, self.v1, self.roulis, self.n, self.exp, self.image, self.envers = r(v0), r(v1), r(roulis), n, exp, image, envers
        self.teinte, self.debut, self.fin, self.lacet = np.array(teinte, float), debut, fin, r(lacet)

    def points(self, o=AXE):
        """[(nervure, bord droit, bord gauche, fraction de longueur, demi-largeur, normale)]"""
        m = 200
        s = np.linspace(0, 1, m + 1)
        th = self.th0 + (self.th1 - self.th0) * s ** self.exp
        az = self.az + self.lacet * s ** 1.5                            # la palme tourne un peu en s'éloignant
        d = np.stack([np.cos(th) * np.sin(az), np.sin(th), -np.cos(th) * np.cos(az)], 1)
        q = np.concatenate([[np.zeros(3)], np.cumsum((d[1:] + d[:-1]) / 2 * self.L / m, 0)])
        q = q + o + np.array([self.racine[0] * math.sin(self.az), self.racine[1], -self.racine[0] * math.cos(self.az)])
        t = np.linspace(self.debut, self.fin, self.n + 1)
        out = []
        for i in np.round(t * m).astype(int):
            tg = d[i]
            cote = np.array([math.cos(az[i]), 0, math.sin(az[i])])     # horizontal, à droite quand on regarde vers la pointe
            N = np.cross(cote, tg)
            r = self.roulis * s[i]
            c2 = cote * math.cos(r) + N * math.sin(r)
            N2 = -cote * math.sin(r) + N * math.cos(r)
            v = self.v0 + (self.v1 - self.v0) * s[i]
            w = self.larg * min(max(0.17, float(T.enveloppe(s[i])) * 1.04 + 0.03), 0.06 + (1 - s[i]) * 3.6)
            out.append((q[i], q[i] + w * (c2 * math.cos(v) + N2 * math.sin(v)), q[i] + w * (-c2 * math.cos(v) + N2 * math.sin(v)), s[i], w, N2))
        return out

    def faces(self, P, o=AXE):
        pts, out = self.points(o), []
        for (a, ad, ag, sa, wa, na), (b, bd, bg, sb, wb, nb) in zip(pts, pts[1:]):
            for oa, ob in ((ad, bd), (ag, bg)):
                for envers in (False, True):
                    x, y, l, h = P.lieux[self.envers if envers else self.image]
                    k = (h - 0.02) / self.larg
                    uv = [(x + sa * l, y + wa * k), (x + sa * l, y + 0.01), (x + sb * l, y + 0.01), (x + sb * l, y + wb * k)]
                    p = [oa, a, b, ob]
                    f = Face(p, uv)
                    if (f.normale() @ (na + nb) > 0) == envers:
                        f = Face(p[::-1], uv[::-1])
                    f.vc = np.ones((4, 3)) * self.teinte
                    out.append(f)
        return out


# ------------------------------------------------------------------------------------------------ lumière cuite
def _rayons(n, graine=3):
    i = np.arange(n) + 0.5
    y = 1 - 2 * i / n
    a = math.pi * (1 + 5 ** 0.5) * i + graine
    r = np.sqrt(1 - y * y)
    return np.stack([r * np.cos(a), y, r * np.sin(a)], 1)


def eclairer(faces, obstacles=None, n=96, opaque=0.5, mini=0.5, gain=1.0, sable=0.5):
    """Couleur des sommets = lumière du ciel reçue à cet endroit (feuillage autour compris), plus un peu de lumière à travers la feuille."""
    tri = []
    for f in obstacles if obstacles is not None else faces:
        tri.append(f.p[[0, 1, 2]])
        if len(f.p) == 4:
            tri.append(f.p[[0, 2, 3]])
    tri = np.array(tri)
    _, u = np.unique(np.round(tri.mean(1), 1), axis=0, return_index=True)   # dessus et dessous se superposent : une seule compte
    tri = tri[u]
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    D = _rayons(n)
    ciel = np.where(D[:, 1] > 0, 0.62 + 0.38 * np.abs(D[:, 1]) ** 0.7, sable * (0.75 + 0.25 * np.abs(D[:, 1])))
    cle, idx, pts, nrm = {}, [], [], []
    for f in faces:
        m, cen, l = f.normale(), f.p.mean(0), []
        for p in f.p:
            k = tuple(np.round(p, 1)) + tuple(np.round(m, 1))
            if k not in cle:
                cle[k] = len(pts)
                pts.append(p + (cen - p) * 0.12 + m * 0.35)
                nrm.append(m)
            l.append(cle[k])
        idx.append(l)
    pts, nrm = np.array(pts), np.array(nrm)
    E = np.zeros(len(pts))
    s = pts[:, None] - tri[None, :, 0]
    q = np.cross(s, e1[None])
    te = np.einsum("ijk,jk->ij", q, e2)
    for d, c_ in zip(D, ciel):
        h = np.cross(d, e2)
        a = np.einsum("ij,ij->i", e1, h)
        ok = np.abs(a) > 1e-7
        fi = np.where(ok, 1 / np.where(ok, a, 1), 0)
        uu = np.einsum("ijk,jk->ij", s, h) * fi
        vv = (q @ d) * fi
        nb = (ok & (uu > 0) & (vv > 0) & (uu + vv < 1) & (te * fi > 0.6)).sum(1)
        lum = c_ * ((1 - opaque) ** np.minimum(nb, 5)) + 0.10 * (nb > 0)  # le feuillage diffuse un peu de lumière
        cos = nrm @ d
        E += lum * (np.maximum(cos, 0) + 0.42 * np.maximum(-cos, 0))
    E = np.clip((E / n * 4 / 1.12 * gain) ** 0.72, mini, 1.0)
    for f, l in zip(faces, idx):
        f.vc = f.vc * E[l][:, None]
    return faces


# ------------------------------------------------------------------------------------------------ couronnes
def bulbe(P):
    """Cœur : bases des palmes serrées, ferme le haut du tronc."""
    out = anneau(P, "moignons", (8, 8), 4.6, -1.0, (8, 8), 3.6, 7.5, 40, 8, decal=2, pan=14, ombre=(0.60, 0.78), teinte=(0.95, 1.0, 0.82), fixe=True)
    return out + anneau(P, "moignons", (8, 8), 3.4, 5.0, (8, 8), 1.4, 12.5, 40, 6, decal=5, pan=14, ombre=(0.68, 0.94), teinte=(0.90, 1.0, 0.72), fixe=True)


def regime(P, az, r=5.0, y=2.5, h=10.5, l=6.0):
    """Un régime de dattes : deux plans croisés, recto verso, sous les palmes du bas."""
    a = math.radians(az)
    c = AXE + np.array([r * math.sin(a), y, -r * math.cos(a)])
    x, yy, L, H = P.lieux["dattes"]
    out = []
    for k in (30, 120):
        b = a + math.radians(k)
        d = np.array([math.cos(b), 0, math.sin(b)]) * l / 2
        bas = np.array([0, -h, 0])
        f = Face([c - d, c - d + bas, c + d + bas, c + d], [(x, yy), (x, yy + H), (x + L, yy + H), (x + L, yy)])
        out += [f, f.verso()]
    return out


def couronne(P, modele, nombre=None, pans=None, echelle=1.0):
    """(faces des palmes, faces du cœur) d'une couronne entière, dans le repère de la case du cœur.
    nombre, pans : moins de palmes, moins de morceaux par palme (arbres palmiers, versions de loin) ; echelle : longueur des palmes."""
    R = np.random.default_rng((101, 202, 303)[modele])
    n, L0, ouvre, penche = ((19, 58, 1.0, 0.0), (18, 50, 0.90, 0.0), (17, 55, 1.04, 8.0))[modele]
    n, L0 = nombre or n, L0 * echelle
    palmes, seches, d = [], [], []
    dep = R.uniform(0, 360)
    for i in range(n):
        t = i / (n - 1)
        az = dep + i * 137.508 + R.normal(0, 5)
        th0 = 83 - 82 * t ** 0.92 * ouvre + R.normal(0, 3.5) + penche * math.cos(math.radians(az - 60))
        th1 = max(-82, 30 - 118 * t ** 0.62 + R.normal(0, 6))
        L = L0 * (0.62 + 0.42 * min(1, t / 0.32)) * (1 - 0.10 * max(0, t - 0.7) / 0.3) * R.uniform(0.94, 1.06)
        age = max(0, (t - 0.45) / 0.55)
        tei = np.array([0.97, 1.0, 0.90]) * (1 - age) + np.array([1.0, 0.95, 0.86]) * age
        palmes.append(Palme(az, th0, th1, L, racine=(0.6 + 2.4 * t, 10.5 - 7.5 * t), larg=(5.6 + 2.9 * min(1, t / 0.3)) * R.uniform(0.94, 1.06), v0=34 - 14 * t, v1=-4 - 30 * t,
                            roulis=R.uniform(-34, 34) * min(1, t * 2 + 0.2), n=pans or (5 if 0.18 < t < 0.62 else 4), exp=1.18 + 0.25 * t, image="verte%d" % (i % 2) if t < 0.72 else "agee",
                            envers="dessous0" if t < 0.72 else "dessous1", teinte=tei * R.uniform(0.94, 1.0), lacet=R.uniform(-16, 16)))
    ns = (3, 2, 4)[modele] if pans != 2 else 0
    for i in range(ns):
        az = dep + 40 + i * (360 / ns) + R.normal(0, 18)
        seches.append(Palme(az, R.uniform(-28, -12), -84, R.uniform(33, 42), racine=(3.6, 1.6), larg=R.uniform(5.0, 6.2), v0=40, v1=56, roulis=R.uniform(-30, 30), n=min(pans or 3, 3), exp=0.62,
                            image="seche0", envers="seche0", teinte=(0.98, 0.98, 0.98)))
    f = [q for p in palmes + seches for q in p.faces(P)]
    for i in range((3, 2, 0)[modele] if pans != 2 else 0):
        d += regime(P, dep + 15 + i * 120 + R.normal(0, 12), r=R.uniform(4.6, 5.6), h=R.uniform(9.5, 11.5))
    return eclairer(f + d), bulbe(P)


INTERDITES = ((0, -1, 0), (0, -2, 0), (0, -3, 0))                       # là où passe le tronc


def cases(faces):
    """Couronne coupée en cases : [((dx, dy, dz) depuis le cœur, faces dans le repère de cette case)], le cœur d'abord."""
    r = repartir(faces, INTERDITES)
    l = sorted(r, key=lambda c: (c != (0, 0, 0), c[1], c[2], c[0]))
    return [(c, deplacer(r[c], (-16 * c[0], -16 * c[1], -16 * c[2]))) for c in l]


# ------------------------------------------------------------------------------------------------ palmes seules, jeune palmier
def palme_seule(P, genre):
    """Une palme à poser à la main ; elle part du fond de sa case (côté tronc) et va vers le nord."""
    fond = np.array([8.0, 0.0, 16.0])
    if genre == "palme":
        l = [Palme(0, 44, -46, 37, racine=(0, 7.5), larg=7.8, v0=30, v1=-20, roulis=14, n=5), Palme(27, 18, -62, 28, racine=(0, 5.0), larg=6.8, v0=24, v1=-28, roulis=-20, n=4, image="agee", envers="dessous1")]
    elif genre == "palme_diagonale":
        fond = np.array([0.0, 0.0, 16.0])
        l = [Palme(45, 40, -50, 48, racine=(0, 7.5), larg=8.2, v0=30, v1=-22, roulis=-16, n=5, image="verte1"), Palme(22, 12, -64, 30, racine=(0, 5.0), larg=6.6, v0=24, v1=-28, roulis=20, n=4)]
    elif genre == "palme_retombante":
        l = [Palme(-6, 8, -83, 35, racine=(0, 13.0), larg=7.4, v0=22, v1=-30, roulis=10, n=5, image="agee", envers="dessous1", exp=0.9),
             Palme(24, -12, -86, 28, racine=(0, 11.5), larg=6.4, v0=26, v1=-20, roulis=-22, n=4, image="agee", envers="dessous1", exp=0.8, teinte=(1.0, 0.92, 0.80))]
    elif genre == "palme_seche":
        l = [Palme(4, -42, -88, 31, racine=(0, 15.0), larg=5.6, v0=40, v1=56, roulis=18, n=4, exp=0.6, image="seche0", envers="seche0"),
             Palme(-34, -52, -88, 25, racine=(0, 14.0), larg=5.0, v0=44, v1=60, roulis=-24, n=3, exp=0.6, image="seche0", envers="seche0", teinte=(0.90, 0.88, 0.86))]
    else:                                                               # tombée au sol : seulement le dessus
        fond = np.array([5.0, 0.0, 15.0])
        l = [Palme(8, 7, -8, 40, racine=(0, 0.5), larg=8.0, v0=9, v1=3, roulis=0, n=5, exp=1.0, image="seche0", envers="seche0", lacet=34),
             Palme(-28, 6, -9, 24, racine=(-3.0, 0.4), larg=6.0, v0=8, v1=3, roulis=0, n=3, exp=1.0, image="seche0", envers="seche0", lacet=-24, teinte=(0.88, 0.86, 0.84))]
    f = [q for p in l for q in p.faces(P, fond)]
    f = eclairer(f, mini=0.55)
    if genre == "palme_au_sol":
        f = [q for q in f if q.normale()[1] > 0]
        for q in f:
            q.p[:, 1] = np.maximum(q.p[:, 1], 0.25)
            q.vc = np.clip(q.vc * 1.05, 0, 1)
    return f


def jeune(P, modele):
    """Jeune palmier sans tronc : une rosette au ras du sol, 2 à 3 blocs de large."""
    R = np.random.default_rng((11, 27)[modele])
    n, l, dep = (10, 9)[modele], [], R.uniform(0, 360)
    for i in range(n):
        t = i / (n - 1)
        age = max(0, t - 0.6) / 0.4
        l.append(Palme(dep + i * 137.508 + R.normal(0, 6), 84 - 44 * t, 24 - 78 * t ** 0.8, (26 + 7 * min(1, t / 0.4)) * R.uniform(0.92, 1.04), racine=(0.5 + 1.6 * t, 0.2),
                       larg=(4.8 + 1.6 * min(1, t / 0.4)), v0=36 - 10 * t, v1=6 - 26 * t, roulis=R.uniform(-30, 30), n=4 if 0.1 < t < 0.7 else 3, exp=1.3,
                       image="verte%d" % (i % 2) if t < 0.85 else "agee", envers="dessous0" if t < 0.85 else "dessous1", lacet=R.uniform(-18, 18),
                       teinte=np.array([0.97, 1.0, 0.88]) * (1 - age) + np.array([1.0, 0.95, 0.84]) * age))
    f = [q for p in l for q in p.faces(P)]
    sol = [Face([(-40, 0, -40), (-40, 0, 56), (56, 0, 56), (56, 0, -40)], [(0, 0)] * 4)]
    return eclairer(f, obstacles=f + sol, sable=0.0, gain=1.25)
