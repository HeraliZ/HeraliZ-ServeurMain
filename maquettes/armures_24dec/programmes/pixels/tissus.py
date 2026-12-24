"""Tissus, cuirs et accessoires des tenues, peints par aplats : plis en traits nets (un trait d'ombre, un trait de lumière au-dessus), coutures en
tirets, rabats, boucles. t.s : place le long du tour de la pièce (posée par Tenue.tube), pour qu'un pli passe d'une facette à l'autre sans couture."""
import numpy as np
from pix import Piece, Rampe, alea, hexa

GOMME = Rampe("#131211", "#201e1c", "#2f2c29", "#45413c", "#5c5750", base=2)
FER = Rampe("#2c2e30", "#4b4f52", "#73787c", "#9ea4a8", "#cfd4d6", base=2)
CREME = Rampe("#a8986e", "#c9b98c", "#e8dab0", "#f5ecca", base=2)
CUIR = Rampe("#24160c", "#3b2413", "#573719", "#74502a", "#93703f", base=2)


def met(t, m, r, i):
    t.im[m, :3] = r(np.full(t.i.shape, i))[m]


def fond(t, r, i=0, grain=0.045, taille=2, g=5):
    """Aplat vivant : quelques paquets de 2 x 2 points un rien plus clairs ou plus sombres."""
    s = getattr(t, "s", t.x + t.z)
    a = alea(np.floor(s * t.D / taille).astype(int), np.floor(t.y * t.D / taille).astype(int), g)
    t.aplat(r, i=i)
    t.im[a > 0.82, :3] *= 1 + grain
    t.im[a < 0.18, :3] *= 1 - grain


def trame(t, f=0.04):
    """Toile épaisse : un point sur deux, en quinconce, un rien plus sombre."""
    t.im[(t.u + t.v) % 2 == 0, :3] *= 1 - f


def pli(t, r, traits, i=0):
    """traits : [(s0, y0, s1, y1, creux)] ; arc de (s0, y0) à (s1, y1), creusé de « creux » vers le bas au milieu."""
    px = 1.0 / t.D
    for s0, y0, s1, y1, c in traits:
        k = (t.s - s0) / (s1 - s0)
        y = y0 + (y1 - y0) * k - c * 4 * k * (1 - k)
        d = (t.y - y) / px
        m = (k > 0) & (k < 1)
        f = m & (k > 0.18) & (k < 0.82)
        t.im[m & (np.abs(d) < 0.5), :3] *= 0.80                                      # creux net
        t.im[f & (d <= -0.5) & (d > -1.5), :3] *= 0.92
        t.im[f & (d >= 0.5) & (d < 1.5), :3] *= 1.10                                 # dessus pris dans la lumière


def tirets(t, m, r, i, long=2, trou=1, axe="u"):
    """Couture : m, une ligne d'un point ; points de long « long », espacés de « trou »."""
    k = (t.u if axe == "u" else t.v) % (long + trou) < long
    met(t, m & k, r, i)


def ligne_y(t, y):
    """Ligne d'un point à la hauteur y."""
    px = 1.0 / t.D
    return (t.y > y - px / 2) & (t.y <= y + px / 2)


def bande(t, y0, y1, r, i=0, relief=True, dessous=None):
    """Bande (sangle, ceinture, ourlet) : aplat, arête claire en haut, ombre d'un point dessous."""
    px = 1.0 / t.D
    m = (t.y >= y0) & (t.y < y1)
    met(t, m, r, r.base + i)
    if relief:
        met(t, m & (t.y >= y1 - px), r, r.base + i + 1)
        met(t, m & (t.y < y0 + px), r, r.base + i - 1)
    if dessous is not None:
        met(t, (t.y < y0) & (t.y >= y0 - px), dessous, dessous.base - 2)
    return m


def cadre(t, x0, x1, y0, y1, r, i=0, axe="x", ombre=None):
    """Pièce cousue à plat : aplat, contour sombre, couture en tirets à un point du bord."""
    px = 1.0 / t.D
    a = getattr(t, axe)
    m = (a >= x0) & (a < x1) & (t.y >= y0) & (t.y < y1)
    b = m & ((a < x0 + px) | (a >= x1 - px) | (t.y < y0 + px) | (t.y >= y1 - px))
    met(t, m, r, r.base + i)
    met(t, b, r, r.base + i - 1)
    met(t, b & (t.y >= y1 - px), r, r.base + i + 1)
    if ombre is not None:
        met(t, (a >= x0) & (a < x1) & (t.y < y0) & (t.y >= y0 - px), ombre, ombre.base - 2)
    return m


class Tenue(Piece):
    """Une tenue entière : chaque facette sait à quelle pièce du jeu elle appartient (chest, vest, hands, legs, knees, feet, head, face)."""
    def __init__(self, D=8):
        super().__init__(D)
        self.item, self.items = "chest", []

    def pour(self, item):
        self.item = item

    def _note(self):
        while len(self.items) < len(self.f):
            self.items.append(self.item)

    def tube(self, anneaux, peintre, partie, haut=None, bas=None, sans=(), doux=False, miroir=False):
        """Pile d'anneaux de n points [(x, y, z)...] du bas vers le haut, dans le sens : devant gauche -> droite du personnage -> dos. peintre(t, i, k) : côté, étage."""
        R = [np.array(r, float) for r in anneaux]
        n = len(R[0])
        L = np.zeros((len(R), n + 1))
        ref = max(range(len(R)), key=lambda a: np.ptp(R[a][:, 0]) + np.ptp(R[a][:, 2]))
        tour = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(R[ref], -1, 0) - R[ref], axis=1))])
        c = [r.mean(0) for r in R]
        for k in range(len(R) - 1):
            for i in range(n):
                if i in sans or (i, k) in sans:
                    continue
                j = (i + 1) % n
                if max(np.linalg.norm(R[k][j] - R[k][i]), np.linalg.norm(R[k + 1][j] - R[k + 1][i])) < 0.01:
                    continue                                                         # coin non coupé : facette sans largeur
                q = [R[k + 1][j], R[k][j], R[k][i], R[k + 1][i]]

                def f(t, i=i, k=k):
                    # le tour va de i (à droite de l'image) à i + 1 (à gauche)
                    t.s = tour[i + 1] - (t.u + 0.5) / t.w * (tour[i + 1] - tour[i])
                    peintre(t, i, k)
                nn = None
                if doux:
                    nn = []
                    for a, b in ((k + 1, j), (k, j), (k, i), (k + 1, i)):
                        d = R[a][b] - c[a]
                        d[1] = 0
                        nn.append(d / max(np.linalg.norm(d), 1e-9))
                self.face(q, f, partie, n=nn)
        for r, g, s in ((R[-1], haut, 1), (R[0], bas, -1)):
            if g is None:
                continue
            lo, hi = 0, n - 1
            while hi - lo >= 2:
                q = [r[hi - 1], r[lo + 1], r[lo], r[hi]] if hi - lo >= 3 else [r[lo + 1], r[lo + 1], r[lo], r[hi]]
                v = np.array(q, float)
                if np.linalg.norm(np.cross(v[2] - v[0], v[3] - v[1])) > 0.01:
                    self.face(q if s > 0 else q[::-1], lambda t: (setattr(t, "s", t.x + t.z), g(t))[1], partie)
                lo, hi = lo + 1, hi - 1
        self._note()

    def pose(self, a, b, peintre, faces="devant droite gauche haut bas", partie="body"):
        self.boite(a, b, lambda t, k: (setattr(t, "s", t.x + t.z), peintre(t, k))[1], faces, partie)
        self._note()

    def double(self, depuis):
        """Recopie en miroir (bras ou jambe gauches) toutes les facettes posées depuis « depuis »."""
        for a in range(depuis, len(self.f)):
            partie, q, im, v, n = self.f[a]
            m = q[[3, 2, 1, 0]] * (-1, 1, 1)
            nn = None if n is None else np.array(n, float)[[3, 2, 1, 0]] * (-1, 1, 1)
            self.f.append([partie.replace("right", "left"), m, im[:, ::-1].copy(), v, nn])
            self.items.append(self.items[a])


def octo(x0, x1, z0, z1, y, c=(0, 0, 0, 0)):
    """Anneau à huit points d'un rectangle à coins coupés ; c : (devant gauche, devant droite, dos droite, dos gauche). Un coin à 0 garde un point double."""
    a, b, d, e = [max(v, 1e-4) for v in c]
    return [(x0 + a, y, z0), (x1 - b, y, z0), (x1, y, z0 + b), (x1, y, z1 - d), (x1 - d, y, z1), (x0 + e, y, z1), (x0, y, z1 - e), (x0, y, z0 + a)]
