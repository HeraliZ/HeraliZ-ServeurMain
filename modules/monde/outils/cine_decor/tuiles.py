"""Matières répétées du décor de la cinématique (512 x 512, relief cuit, raccord invisible) : photos CC0 d'ambientCG reteintes, et ballast calculé."""
import os
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../train'))
import matieres as M


def grille(n, metres):
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * metres; M.DENS[0] = n / metres; return x, y, dict(s=x, t=y, dens=n / metres, larg=metres, haut=metres)


def per(x, y, metres, taille, g, n=4):
    """Bruit qui se raccorde des deux côtés."""
    M.PER[0] = metres; k = y / metres; a = M.fbm(x, y, taille, g, n); b = M.fbm(x, y - metres, taille, g, n); M.PER[0] = None; return a * (1 - k) + b * k


def pierres(n, metres, taille, g, aplati=0.55):
    """Lit de cailloux : pavage de Voronoï périodique ; rend hauteur (0..1), teinte propre de chaque pierre, distance au joint."""
    r = np.random.default_rng(g); m = int(round(metres / taille)); y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * m; ix, iy = np.floor(x).astype(int), np.floor(y).astype(int); P = r.uniform(0.12, 0.88, (m, m, 2)); T = r.random((m, m, 3)); d1 = np.full((n, n), 9.0); d2 = d1.copy(); w = np.zeros((n, n, 3)); D = np.zeros((n, n, 2))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            i, j = (iy + a) % m, (ix + b) % m; dx, dy = ix + b + P[i, j, 0] - x, iy + a + P[i, j, 1] - y; an = T[i, j, 0] * 3.14; u, v = dx * np.cos(an) + dy * np.sin(an), -dx * np.sin(an) + dy * np.cos(an); d = np.maximum(np.hypot(u, v * (1 + aplati * T[i, j, 1])), (np.abs(u) + np.abs(v)) * 0.80)
            p = d < d1; d2 = np.where(p, d1, np.minimum(d2, d)); w = np.where(p[..., None], T[i, j], w); D = np.where(p[..., None], np.stack([u, v], -1), D); d1 = np.where(p, d, d1)
    e = d2 - d1; return np.clip(e / 0.35, 0, 1) ** 0.5 * (0.55 + 0.45 * w[..., 2]) + 0.10 * D[..., 0] * (w[..., 0] - 0.5), w, e


def ballast(n=512, metres=1.8):
    """Pierres concassées en trois couches : poussière et éclats au fond, pierres moyennes, grosses pierres posées dessus ; chaque facette penche à sa façon."""
    x, y, X = grille(n, metres); c = np.zeros((n, n, 3)); h = np.zeros((n, n)); teintes = np.array([M.col(140, 126, 110), M.col(104, 98, 96), M.col(162, 146, 122), M.col(124, 100, 82), M.col(88, 84, 86)])
    for taille, garde, haut, g, recul in ((0.026, 1.0, 0.004, 3, 0.62), (0.052, 0.80, 0.014, 5, 0.85), (0.086, 0.46, 0.028, 7, 1.0)):
        hh, w, e = pierres(n, metres, taille, g, 0.75); la = (w[..., 1] * 7.13 % 1 < garde) & (e > 0.07); p = taille * 0.5; t = teintes[(w[..., 0] * 4.99).astype(int)] * (0.78 + 0.40 * w[..., 2])[..., None] * recul
        f = np.clip(e / 0.42, 0, 1); an = w[..., 0] * 6.28; pl = np.cos(an) * (M.bruit(x, y, taille * 1.3, g + 40) - 0.5) + np.sin(an) * (M.bruit(y, x, taille * 1.3, g + 41) - 0.5) if taille > 0.04 else 0
        t = t * (0.72 + 0.36 * f + 0.55 * pl)[..., None] if taille > 0.04 else t * (0.6 + 0.5 * f)[..., None]; c = np.where(la[..., None], t, c * (0.42 + 0.58 * np.clip((0.07 - e) / 0.03 + 1, 0, 1))[..., None] if taille > 0.04 else c); h = np.where(la, haut * (0.10 + 0.90 * f + 0.7 * (pl if taille > 0.04 else 0)), h)
    c = c * (0.86 + 0.28 * per(x, y, metres, 0.014, 8, 2))[..., None]; c = M.melange(c, c * M.col(255, 190, 140) * 1.05, 0.35 * M.pas(0.45, 0.70, per(x, y, metres, 0.5, 11))); return M.cuire(X, c, ndimage.gaussian_filter(h, 0.6, mode='wrap'), 0.9, 0.8, 0.05)


def photo(nom, metres, teinte=None, force=0.6, relief=1.2, creux=1.1, sale=None, n=512, sature=1.15, clair=1.0):
    def f():
        x, y, X = grille(n, metres); c = M.matiere(nom, x, y, metres, relief, creux)
        if teinte is not None: c = M.ton(c, teinte, force)
        g = c.mean(2, keepdims=True); c = np.clip(g + (c - g) * sature, 0, 1) * clair; c = c * (0.86 + 0.28 * per(x, y, metres, metres / 3, 21))[..., None]
        if sale is not None: c = M.melange(c, np.asarray(sale) * np.ones((n, n, 1)), 0.24 * M.pas(0.45, 0.80, per(x, y, metres, metres / 4, 22)))
        return c
    return f


def roche(n=1024, metres=6.4):
    """Paroi de la grotte : strates photographiées, coupées de blocs plus lisses, fentes sombres, coulées de calcaire claires, humidité verdâtre."""
    x, y, X = grille(n, metres); a = M.matiere('Rock022', x, y, metres, 1.15, 1.0); b = M.matiere('Rock050', x, y, metres / 2, 1.3, 1.0); k = M.pas(0.44, 0.58, per(x, y, metres, 1.6, 61, 5)); c = M.melange(M.ton(a, M.col(136, 122, 106), 0.65), M.ton(b, M.col(118, 108, 98), 0.65), k)
    ca = M.pas(0.56, 0.74, per(x, y * 0.35, metres, 0.55, 62, 4)); c = M.melange(c, M.col(178, 164, 138) * np.ones((n, n, 1)) * (0.8 + 0.4 * per(x, y, metres, 0.06, 63, 3))[..., None], 0.42 * ca); c = M.melange(c, M.col(76, 82, 58) * np.ones((n, n, 1)), 0.30 * M.pas(0.55, 0.78, per(x, y, metres, 1.1, 64, 4)))
    g = c.mean(2, keepdims=True); return np.clip(0.44 + (c - 0.44) * 0.84 + (c - g) * 0.25, 0, 1) * (0.88 + 0.24 * per(x, y, metres, 2.0, 65))[..., None]


def quai():
    """Dalles du quai : grandes dalles usées, joints sombres, traces de roues de chariot, chewing-gums et taches d'huile discrètes."""
    n, metres = 512, 3.0; x, y, X = grille(n, metres); c = M.matiere('PavingStones136', x, y, metres, 1.4, 1.3); c = M.ton(c, M.col(190, 164, 128), 0.65); c = c * (0.80 + 0.40 * per(x, y, metres, 1.0, 31))[..., None]; c = c * (0.90 + 0.2 * per(x, y, metres, 0.02, 32, 2))[..., None]
    return M.melange(c, M.col(74, 62, 54) * np.ones((n, n, 1)), 0.20 * M.pas(0.50, 0.80, per(x, y, metres, 0.75, 33, 5)))


TUILES = {'ballast': (ballast, 1.8), 'quai': (quai, 3.0), 'brique': (photo('Bricks101', 2.6, M.col(168, 78, 52), 0.35, 1.5, 1.3, M.col(92, 58, 44)), 2.6), 'voute': (photo('Bricks097', 2.6, M.col(150, 88, 62), 0.40, 1.7, 1.4, M.col(58, 44, 38)), 2.6),
          'pierre': (photo('Bricks076A', 3.2, M.col(136, 126, 112), 0.55, 1.6, 1.3, M.col(74, 82, 56)), 3.2), 'roche': (roche, 6.4), 'terre': (photo('Ground110', 2.4, M.col(128, 100, 74), 0.40, 1.5, 1.2), 2.4), 'beton': (photo('Concrete035', 3.0, M.col(150, 144, 130), 0.5, 1.3, 1.2), 3.0)}


def construire(vers, quoi=None):
    os.makedirs(vers + '/textures/cine/decor', exist_ok=True)
    for n in quoi or TUILES: Image.fromarray((np.clip(TUILES[n][0](), 0, 1) * 255 + 0.5).astype(np.uint8)).save(vers + '/textures/cine/decor/%s.png' % n, optimize=True)


if __name__ == '__main__': construire(sys.argv[1], sys.argv[2:] or None)
