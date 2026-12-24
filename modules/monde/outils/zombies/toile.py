"""Peinture des peaux de zombies : toiles (une par pièce du corps et par couche), bruit, relief, tissus, plaies.

Une pièce du corps de joueur est une boîte ; sur la peau, ses quatre côtés forment une bande qui en fait le tour (droite, devant, gauche,
dos). On peint cette bande d'un seul tenant (les motifs, les plis et les taches passent donc d'une face à l'autre sans coupure), plus le
dessus et le dessous. Tout se mesure en unités de modèle (1 = un pixel d'une peau 64 x 64) ; on peint à 16 points par unité et
l'image finale en garde 4, comme les murs des bases, les armures et les vêtements des joueurs.
"""
import numpy as np
from PIL import Image

K = 4            # points par unité dans l'image finale
S = 4            # suréchantillonnage de la peinture
E = K * S


def c255(*c):
    return np.array(c, np.float32) / 255


def doux(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Zone:
    """Une surface à peindre : s = place autour de la pièce, y = hauteur (0 en haut), x = distance au milieu de la face avant."""

    def __init__(self, s, y, tour, milieu, boucle):
        self.s, self.y, self.tour, self.boucle = s.astype(np.float32), y.astype(np.float32), tour, boucle
        self.x = ((self.s - milieu + tour / 2) % tour) - tour / 2
        self.c = np.zeros(s.shape + (3,), np.float32)
        self.a = np.ones(s.shape, np.float32)
        self.r = np.zeros(s.shape, np.float32)
        self.b = np.zeros(s.shape, np.float32)      # brillance (cuir, métal, sang frais)

    def pose(self, m, c, k=1.0):
        m = (m * k)[..., None]
        self.c = self.c * (1 - m) + np.asarray(c, np.float32) * m

    def fonce(self, m, k):
        """Multiplie : k < 1 assombrit, k > 1 éclaircit, là où m vaut 1."""
        self.c = self.c * (1 - np.clip(m, 0, 1) * (1 - k))[..., None]

    def teinte(self, m, c, k=1.0):
        """Teinte en multipliant (tache sur un tissu : le tissu se voit encore dessous)."""
        m = (np.clip(m, 0, 1) * k)[..., None]
        self.c = self.c * (1 - m) + self.c * np.asarray(c, np.float32) * m


class Toile:
    def __init__(self, w, h, d):
        self.w, self.h, self.d = w, h, d
        tour, mil = 2 * (w + d), d + w / 2
        y, s = np.mgrid[0:h * E, 0:tour * E]
        self.tour = Zone((s + .5) / E, (y + .5) / E, tour, mil, True)
        y, s = np.mgrid[0:d * E, 0:w * E]
        self.dessus = Zone((s + .5) / E + d, (y + .5) / E - d, tour, mil, False)
        self.dessous = Zone((s + .5) / E + d, h + d - (y + .5) / E, tour, mil, False)
        self.zones = [self.tour, self.dessus, self.dessous]

    def copie(self, autre):
        for a, b in zip(self.zones, autre.zones):
            a.c, a.a, a.r, a.b = b.c.copy(), b.a.copy(), b.r.copy(), b.b.copy()

    def vide(self):
        for z in self.zones:
            z.a[:] = 0
        return self


# ------------------------------------------------------------------------------------------------ bruit, flou
_TABLES = {}


def _table(g):
    if g not in _TABLES:
        _TABLES[g] = np.random.default_rng(g).random((256, 256)).astype(np.float32)
    return _TABLES[g]


def bruit(z, g, fs, fy, octaves=1, gain=0.5):
    """Bruit doux entre 0 et 1, sans couture autour de la pièce. fs, fy : grains par unité."""
    r, amp, tot = 0, 1.0, 0.0
    for o in range(octaves):
        n = max(2, round(z.tour * fs * 2 ** o))
        u, v = z.s * n / z.tour, z.y * fy * 2 ** o + 40
        iu, iv = np.floor(u).astype(int), np.floor(v).astype(int)
        fu, fv = u - iu, v - iv
        fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
        t = _table(g * 31 + o)
        a, b, c, d = t[iv % 256, iu % n % 256], t[iv % 256, (iu + 1) % n % 256], t[(iv + 1) % 256, iu % n % 256], t[(iv + 1) % 256, (iu + 1) % n % 256]
        r = r + amp * ((a * (1 - fu) + b * fu) * (1 - fv) + (c * (1 - fu) + d * fu) * fv)
        tot += amp
        amp *= gain
    return r / tot


def flou(a, sigma, boucle=False):
    """Flou gaussien (sigma en unités) ; la bande se referme sur elle-même."""
    sg = sigma * E
    n = int(max(1, round(sg * 2.6)))
    k = np.exp(-(np.arange(-n, n + 1) / sg) ** 2 / 2)
    k = (k / k.sum()).astype(np.float32)
    p = np.pad(a, ((n, n), (0, 0)), mode="edge")
    f = np.zeros_like(a)
    for i, w in enumerate(k):
        f += w * p[i:i + a.shape[0]]
    p = np.pad(f, ((0, 0), (n, n)), mode="wrap" if boucle else "edge")
    f = np.zeros_like(a)
    for i, w in enumerate(k):
        f += w * p[:, i:i + a.shape[1]]
    return f


# ------------------------------------------------------------------------------------------------ formes (1 dedans, 0 dehors)
def bord(d, l=0.0):
    """Masque à partir d'une distance signée (unités) ; l = largeur du fondu."""
    return np.clip(0.5 - d / max(l, 1 / E), 0, 1)


def dx(z, x):
    return ((z.x - x + z.tour / 2) % z.tour) - z.tour / 2


def ellipse(z, x, y, rx, ry, ang=0.0, l=0.0, ondule=0.0, g=0, f=1.0):
    a, b = dx(z, x), z.y - y
    ca, sa = np.cos(ang), np.sin(ang)
    u, v = a * ca + b * sa, -a * sa + b * ca
    d = np.sqrt((u / rx) ** 2 + (v / ry) ** 2)
    if ondule:
        d = d + (bruit(z, g, f, f, 3) - .5) * 2 * ondule
    return bord((d - 1) * min(rx, ry), l)


def trait(z, x0, y0, x1, y1, e, l=0.0, e1=None):
    """Segment d'épaisseur e (e1 au bout)."""
    a, b = dx(z, x0), z.y - y0
    vx, vy = x1 - x0, y1 - y0
    t = np.clip((a * vx + b * vy) / (vx * vx + vy * vy + 1e-9), 0, 1)
    d = np.hypot(a - t * vx, b - t * vy)
    ep = e if e1 is None else e + (e1 - e) * t
    return bord(d - ep / 2, l)


def rect(z, x0, y0, x1, y1, l=0.0, rayon=0.0):
    a, b = dx(z, (x0 + x1) / 2), z.y - (y0 + y1) / 2
    qx, qy = np.abs(a) - (x1 - x0) / 2 + rayon, np.abs(b) - (y1 - y0) / 2 + rayon
    d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rayon
    return bord(d, l)


def poly(z, pts, l=0.0):
    """Polygone quelconque (points dans l'ordre), x compté depuis le milieu de la face avant."""
    xs, ys = dx(z, 0), z.y
    d = np.full(xs.shape, 1e9, np.float32)
    dedans = np.zeros(xs.shape, bool)
    n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
        ex, ey = bx - ax, by - ay
        wx, wy = xs - ax, ys - ay
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(wx - t * ex, wy - t * ey))
        c = (ay > ys) != (by > ys)
        with np.errstate(divide="ignore", invalid="ignore"):
            dedans ^= c & (xs < (bx - ax) * (ys - ay) / (by - ay + 1e-12) + ax)
    return bord(np.where(dedans, -d, d), l)


# ------------------------------------------------------------------------------------------------ lumière cuite et assemblage
def eclairer(t, force=1.0, creux=0.55):
    """Relief -> lumière venant d'en haut à gauche, ombres dans les creux, reflets doux."""
    for z in t.zones:
        h = flou(z.r, 0.045, z.boucle)
        gy, gx = np.gradient(h * E)
        if z.boucle:
            gx[:, 0] = (h[:, 1] - h[:, -1]) * E / 2
            gx[:, -1] = (h[:, 0] - h[:, -2]) * E / 2
        nn = 1 / np.sqrt(gx * gx + gy * gy + 1)
        L = np.array([-0.38, -0.72, 0.80])
        L = L / np.linalg.norm(L)
        dif = (-(gx * L[0]) - (gy * L[1]) + L[2]) * nn / L[2]
        k = np.clip(1 + (dif - 1) * force, 0.45, 1.6)
        ao = np.clip((flou(h, 0.28, z.boucle) - h) * 2.2, 0, 1) * creux
        z.c = z.c * (k * (1 - ao))[..., None]
        # reflet : demi-vecteur entre la lumière et l'œil en face
        Hh = L + np.array([0, 0, 1])
        Hh = Hh / np.linalg.norm(Hh)
        sp = np.clip((-(gx * Hh[0]) - (gy * Hh[1]) + Hh[2]) * nn, 0, 1) ** 26
        z.c = z.c + (z.b * np.clip(sp - 0.12, 0, 1) * 0.75)[..., None]


def reduire(z, a_dur=True):
    h, w = z.a.shape
    a = z.a.reshape(h // S, S, w // S, S)
    c = (np.clip(z.c, 0, 1) * z.a[..., None]).reshape(h // S, S, w // S, S, 3).sum((1, 3))
    s = a.sum((1, 3))
    c = np.where(s[..., None] > 0, c / np.maximum(s, 1e-6)[..., None], 0)
    al = s / (S * S)
    if a_dur:
        al = (al >= 0.5).astype(np.float32)
    return np.dstack([c, al])


def poser(atlas, t, u, v, a_dur=True):
    """Range une toile dans la peau à l'endroit (u, v) du découpage de Minecraft."""
    w, h, d = t.w, t.h, t.d
    def met(z, x, y):
        p = reduire(z, a_dur)
        atlas[y * K:y * K + p.shape[0], x * K:x * K + p.shape[1]] = p
    met(t.tour, u, v + d)
    met(t.dessus, u + d, v)
    met(t.dessous, u + d + w, v)


def image(atlas):
    a = atlas.copy()
    a[a[..., 3] == 0] = 0
    return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), "RGBA")
