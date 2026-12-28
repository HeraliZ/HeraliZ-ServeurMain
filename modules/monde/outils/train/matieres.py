"""Matières peintes point par point : chaque fonction reçoit la place exacte des points (P), leur orientation (N), les mètres le long
de l'îlot (s, t : t vers le bas) et rend une couleur. Photos de matières : ambientCG (CC0), dossiers donnés par MATIERES."""
import glob
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

ICI = os.path.dirname(os.path.abspath(__file__))
MATIERES = [d for d in os.environ.get('MATIERES', '').split(':') if d]
POLICES = {'gras': os.path.join(ICI, '../../../noyau/src/client/resources/assets/heraliz_noyau/font/dmsans_bold.ttf'),
           'etroit': os.path.join(ICI, '../../../noyau/src/client/resources/assets/heraliz_noyau/font/oswald_bold.ttf')}
_PH, _POL = {}, {}


# ------------------------------------------------------------------------------------------------ outils
def col(r, g, b):
    return np.array([r, g, b], float) / 255


BORDEAUX, CREME, FILET, NOIR = col(179, 32, 42), col(236, 233, 223), col(226, 177, 60), col(34, 33, 36)      # 28/12 : peinture remise à neuf (avant : 128 20 26, 236 213 158, 214 168 74)
USURE = 0.3                                                                      # 28/12 : « le train fait trop vieux » : éclats, coulures, rouille et boue de la caisse (1 : comme avant)
TOIT, ACIER, BOIS_C = col(98, 100, 99), col(122, 124, 124), col(120, 66, 36)


def melange(a, b, k):
    k = np.asarray(k)
    if k.ndim == 2: k = k[..., None]
    return a * (1 - k) + b * k


def pas(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def _h(x, y, g):
    k = (x.astype(np.int64) * 374761393 + y.astype(np.int64) * 668265263 + g * 1442695041) & 0xFFFFFFFF
    k = ((k ^ (k >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((k ^ (k >> 16)) & 0xFFFFFF) / 0xFFFFFF


def bruit(u, v, taille, g=0):
    """Bruit doux de 0 à 1 (taille : un nombre ou deux, en mètres). PER : période en u, pour les îlots qui se répètent."""
    tu, tv = (taille if isinstance(taille, tuple) else (taille, taille))
    n = 0
    if PER[0]: n = max(1, int(round(PER[0] / tu))); tu = PER[0] / n
    x, y = u / tu + (0 if n else 1000), v / tv + 1000
    xi, yi = np.floor(x), np.floor(y); fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    xj = xi + 1
    if n: xi, xj = xi % n, xj % n
    a, b, c, d = _h(xi, yi, g), _h(xj, yi, g), _h(xi, yi + 1, g), _h(xj, yi + 1, g)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(u, v, taille, g=0, n=4):
    s, p, t = 0, 1.0, 0
    tu, tv = (taille if isinstance(taille, tuple) else (taille, taille))
    for i in range(n):
        s = s + bruit(u, v, (tu / 2 ** i, tv / 2 ** i), g + 17 * i) * p; t += p; p *= 0.5
    return s / t


DENS = [64.0]                                                                    # finesse de l'îlot en cours (points par bloc)


def _image(nom, genre, cote):
    k = (nom, genre, cote)
    if k not in _PH:
        f = [p for d in MATIERES for p in glob.glob(os.path.join(d, nom, '*_%s.jpg' % genre))]
        if not f:
            if genre == 'Color': raise FileNotFoundError('matière %s absente : dossiers dans la variable MATIERES' % nom)
            _PH[k] = None; return None
        im = Image.open(f[0]); im = im.convert('RGB' if genre in ('Color', 'NormalGL', 'NormalDX') else 'L').resize((cote, cote), Image.LANCZOS)
        a = np.asarray(im, np.float32) / 255; _PH[k] = a if a.ndim == 3 else a[..., None]
    return _PH[k]


def _lire(a, u, v, metres):
    c = a.shape[0]; x, y = (u / metres % 1) * c - 0.5, (v / metres % 1) * c - 0.5
    return np.stack([ndimage.map_coordinates(a[..., k], [y, x], order=1, mode='grid-wrap') for k in range(a.shape[2])], 2)


def photo(nom, u, v, metres, tourne=False, genre='Color'):
    """Photo de matière tendue sur `metres` blocs, réduite d'avance à la finesse de l'îlot (nette, sans points au hasard)."""
    cote = int(np.clip(2 ** np.round(np.log2(max(DENS[0] * metres, 16)) + 0.2), 32, 1024))
    a = _image(nom, genre, cote)
    if a is None: return None
    if tourne: u, v = v, u
    r = _lire(a, u, v, metres)
    return r if r.shape[2] == 3 else r[..., 0]


def grain(nom, u, v, metres, force=1.0, tourne=False, flou=0):
    """Relief d'une photo, sans sa couleur : autour de 1."""
    p = photo(nom, u, v, metres, tourne).mean(2)
    m = max(p.mean(), 1e-3)
    if flou: p = ndimage.gaussian_filter(p, flou)
    return 1 + (p / m - 1) * force


def matiere(nom, u, v, metres, relief=1.0, creux=1.0, tourne=False, brille=0.0):
    """Matière de photo avec son relief CUIT : lumière venant du dessus, creux sombres, arêtes claires, brillance peinte. v : vers le bas."""
    c = photo(nom, u, v, metres, tourne)
    n = photo(nom, u, v, metres, tourne, 'NormalGL')
    if n is not None:
        n = n * 2 - 1
        if tourne: n = np.stack([-n[..., 1], -n[..., 0], n[..., 2]], 2)
        l = (n[..., 1] * 0.78 + n[..., 0] * -0.28) * relief + np.clip(n[..., 2], 0.2, 1)
        c = c * np.clip(l, 0.35, 1.7)[..., None]
        if brille:
            r = photo(nom, u, v, metres, tourne, 'Roughness'); r = 0.5 if r is None else r
            c = c + brille * (1 - r)[..., None] * np.clip(n[..., 1] * 1.6 + 0.10, 0, 1)[..., None] ** 2 * 0.6
    o = photo(nom, u, v, metres, tourne, 'AmbientOcclusion')
    if o is not None: c = c * (o ** (1.2 * creux))[..., None]
    return c


def ton(c, vers, force=1.0):
    """Reteinte : garde le grain et les contrastes de c, prend la couleur `vers`."""
    m = c.reshape(-1, 3).mean(0); l = c.mean(2, keepdims=True) / max(m.mean(), 1e-3)
    return melange(c, np.asarray(vers) * l, force)


def cuire(X, c, h, lum=1.0, creux=1.0, brille=0.0, dur=24):
    """Relief peint : h = hauteur en mètres sur la grille de l'îlot. Lumière du dessus et un peu de gauche ; creux sombres, arêtes claires."""
    px = 1.0 / X['dens']; gy, gx = np.gradient(h, px)
    n = np.stack([-gx, gy, np.ones_like(h)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True)   # y vers le haut
    l = n @ np.array([-0.35, 0.72, 0.60])
    c = c * np.clip(1 + (l / 0.60 - 1) * 0.55 * lum, 0.30, 1.75)[..., None]
    for sg, f in ((1.2, 26.0), (4.0, 9.0)):
        d = h - ndimage.gaussian_filter(h, sg, mode='nearest')
        c = c * np.clip(1 + d * f * creux * 2, 0.45, 1.35)[..., None]
    if brille:
        k = np.clip(n @ np.array([-0.18, 0.44, 0.88]), 0, 1) ** dur - 0.88 ** dur * 0.4
        c = c + brille * np.clip(k, 0, 1)[..., None] * np.array([1.0, 0.96, 0.88])
    return c


def rect(x, y, cx, cy, dx, dy, r=0.0):
    """Distance signée à un rectangle (négatif dedans)."""
    a, b = np.abs(x - cx) - dx + r, np.abs(y - cy) - dy + r
    return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r


def boulons(u, v, xs, ys, r, h=0.006):
    """Têtes rondes (rivets, vis) : hauteur, et masque."""
    z = np.zeros(np.broadcast(u, v).shape); m = z.copy()
    for x in np.atleast_1d(xs):
        for y in np.atleast_1d(ys):
            d = np.hypot(u - x, v - y) / r
            z = np.maximum(z, h * np.sqrt(np.clip(1 - d ** 2, 0, 1))); m = np.maximum(m, 1 - pas(0.92, 1.05, d))
    return z, m


def ligne(x, centre, demi, doux=0.004):
    return 1 - pas(demi, demi + doux, np.abs(x - centre))


def relief(X, x, centre, larg, force=0.35):
    """Moulure horizontale : clair au-dessus, sombre au-dessous (x = hauteur)."""
    d = (x - centre) / larg
    return 1 + force * np.where(np.abs(d) < 1, np.sin(d * np.pi) * (1 - np.abs(d)) * 2, 0)


def texte(X, mot, cx, cy, haut, u, v, police='gras', espace=0):
    """Masque (0..1) d'un mot centré en (cx, cy), hauteur des capitales `haut` mètres ; u vers la droite, v vers le haut."""
    d = 256
    k = (mot, police, espace)
    if k not in _POL:
        f = ImageFont.truetype(POLICES[police], d)
        l = f.getlength(mot) + espace * d * len(mot)
        im = Image.new('L', (int(l) + 60, int(d * 1.5))); dr = ImageDraw.Draw(im); x = 30
        for c in mot:
            dr.text((x, d * 0.1), c, font=f, fill=255); x += f.getlength(c) + espace * d
        b = im.getbbox(); cap = f.getbbox('H')
        _POL[k] = (np.asarray(im, np.float32) / 255, (b[0] + b[2]) / 2, d * 0.1 + (cap[1] + cap[3]) / 2, cap[3] - cap[1])
    a, mx, my, ch = _POL[k]
    e = ch / haut
    x, y = (u - cx) * e + mx, -(v - cy) * e + my
    dens = X['dens']; red = e / dens                                            # points de police par point d'image
    if red > 1.5: a = ndimage.gaussian_filter(a, red * 0.45)
    return ndimage.map_coordinates(a, [y, x], order=1, mode='constant', cval=0)


def rouille(u, v, g=3):
    return matiere('Rust009', u, v, 0.9, 1.2) * np.array([0.60, 0.60, 0.66])


# ------------------------------------------------------------------------------------------------ carrosserie
def peinture(X, base, g=1, brillance=0.05):
    """Laque de train vieillie : nuances larges, grain fin."""
    u, v = X['s'], X['P'][..., 1]
    k = 1 + (fbm(u, v, 1.6, g) - 0.5) * 0.13 + (fbm(u, v, 0.09, g + 5, 2) - 0.5) * 0.05
    return base * k[..., None]


def usure(X, c, u, v, coutures=(), bas=None, gouttes=(), force=1.0, g=40, fond=None):
    """Coutures de tôle avec rivets, coulures sous les gouttes, poussière du bas de caisse, éclats de peinture."""
    dens = X['dens']; px = 1.0 / dens
    for x in coutures:
        d = u - x
        c = c * (1 - 0.42 * ligne(d, 0, px * 0.6, px))[..., None]
        c = c * (1 + 0.16 * ligne(d, px * 1.9, px * 0.5, px))[..., None]
        for cote in (-0.055, 0.055):
            dv = (v % 0.16) - 0.08; r = np.hypot(d - cote, dv)
            c = c * (1 + 0.30 * (1 - pas(0.010, 0.019, r)) * np.where(dv > -0.002, 1, -0.8))[..., None]
    if len(gouttes):
        s = np.zeros_like(u)
        for (x0, x1, y0, long, f) in gouttes:                                    # coulures : de y0 vers le bas
            dans = pas(x0 - 0.02, x0 + 0.02, u) * (1 - pas(x1 - 0.02, x1 + 0.02, u))
            l = long * (0.35 + 0.9 * bruit(u, u * 0, (0.045, 1), g + 1))
            h = np.where(v < y0, np.clip(1 - (y0 - v) / l, 0, 1), 0)
            s = np.maximum(s, dans * h * f * (0.35 + 0.65 * bruit(u, u * 0, (0.022, 1), g + 2)))
        c = melange(c, c * np.array([0.50, 0.46, 0.42]), np.clip(s * force * USURE, 0, 0.85))
    if bas is not None:
        k = (1 - pas(bas[0], bas[1], v)) * (0.30 + 0.55 * fbm(u, v, (0.7, 0.35), g + 3))
        c = melange(c, col(104, 92, 74) * (0.85 + 0.3 * fbm(u, v, 0.06, g + 4, 2))[..., None], np.clip(k * force * (0.35 + 0.65 * USURE), 0, 0.75))
    return c


def eclats(X, c, u, v, zone, seuil=0.62, g=60):
    """Peinture partie (zone 0..1) : apprêt gris clair au bord, rouille au cœur."""
    n = fbm(u, v, 0.16, g, 4) + (zone * (0.55 + 0.45 * USURE) - 1) * 0.5
    k = pas(seuil, seuil + 0.02, n)
    c = melange(c, c * 0.45 + col(150, 140, 126) * 0.5, k)
    k2 = pas(seuil + 0.035, seuil + 0.055, n)
    c = melange(c, rouille(u, v), k2)
    return c


FEN = (-6, -4, -2, 0, 2, 4, 6)
COUTURES = (-10.8, -8.35, -7, -5, -3, -1, 1, 3, 5, 7, 8.35, 10.8)
BANDE0, BANDE1 = 1.93, 3.52                                                      # bande crème (hauteurs), entre deux bordeaux


def livree(X, u, v, g=1, creme0=BANDE0, creme1=BANDE1):
    """Bordeaux, bande crème à hauteur des fenêtres, deux filets laiton, soubassement noir."""
    c = np.zeros(u.shape + (3,)) + BORDEAUX
    k = pas(creme0, creme0 + 0.008, v) * (1 - pas(creme1, creme1 + 0.008, v))
    c = melange(c, CREME, k)
    for y in (creme0 - 0.075, creme1 + 0.075):
        c = melange(c, FILET, ligne(v, y, 0.016, 0.008))
    c = melange(c, NOIR, 1 - pas(1.02, 1.028, v))
    k = 1 + (fbm(u, v, 1.6, g) - 0.5) * 0.14 + (fbm(u, v, 0.09, g + 5, 2) - 0.5) * 0.05
    c = c * k[..., None]
    c = c * relief(X, v, creme0 - 0.02, 0.045, 0.22)[..., None] * relief(X, v, creme1 + 0.02, 0.045, 0.22)[..., None] * relief(X, v, 1.03, 0.04, 0.3)[..., None]
    for y in (1.13, 1.80):                                          # nervures du bas de caisse
        c = c * relief(X, v, y, 0.045, 0.20)[..., None]
    return c


def flanc(X):
    """Flanc de la voiture : livrée, nom de la ligne en lettres laiton ombrées, numéro et classe."""
    u, v = X['P'][..., 0], X['P'][..., 1]
    c = livree(X, u, v)
    cote = X.get('cote', 1); w = u * cote                                       # w : vers la droite, vu de dehors
    for mot, x, y, h, p, e, coul, omb in ((X.get('nom', 'HERALI TRAIN'), 0.0, 1.50, 0.33, 'etroit', 0.10, FILET, 1), ('2', -7.35, 2.75, 0.34, 'etroit', 0, BORDEAUX, 0),
                                          ('2', 7.35, 2.75, 0.34, 'etroit', 0, BORDEAUX, 0), (X.get('numero', 'HT 2047'), -6.1, 1.24, 0.11, 'etroit', 0.05, FILET, 0),
                                          ('42 places', 6.1, 1.24, 0.10, 'gras', 0.02, FILET, 0)):
        if omb: c = melange(c, BORDEAUX * 0.35, texte(X, mot, x + 0.02, y - 0.02, h, w, v, p, e))
        c = melange(c, coul * (1 + (fbm(u, v, 0.15, 7) - 0.5) * 0.2)[..., None], texte(X, mot, x, y, h, w, v, p, e) * (1 - 0.8 * pas(0.66, 0.74, fbm(u, v, 0.14, 8, 4))))
    g = [(f - 0.78, f + 0.78, 2.03, 0.75, 0.75) for f in FEN] + [(-11, 11, 4.30, 0.8, 0.38), (8.6, 10.6, 1.1, 0.4, 0.4), (-10.6, -8.6, 1.1, 0.4, 0.4)]
    c = usure(X, c, u, v, COUTURES, (0.95, 1.75), g)
    bord = np.maximum(1 - pas(0.0, 0.5, v - 0.92), 0)
    for f in FEN: bord = np.maximum(bord, (1 - pas(0.72, 0.86, np.abs(u - f))) * (1 - pas(0.04, 0.22, np.abs(v - 2.0))))
    for x in (8.7, 10.5, -8.7, -10.5): bord = np.maximum(bord, (1 - pas(0.02, 0.18, np.abs(u - x))) * (v < 3.9))
    return eclats(X, c, u, v, bord * 0.95, 0.60)


def toit(X):
    """Tôle de toit galvanisée : joints agrafés en relief, coulures en travers, suie au faîte."""
    x, z = X['P'][..., 0] - X.get('cx', 0), X['t']
    c = ton(matiere('CorrugatedSteel005', x, z, 1.85, 0.8), col(120, 124, 122)); h = np.zeros(x.shape)
    for q in X.get('joints', (-0.925,)): h += 0.014 * np.exp(-((x - q) / 0.016) ** 2); h += 0.004 * pas(0.05, 0.045, np.abs(x - q))
    c = cuire(X, c, h, 1.1, 1.0)
    c = c * (0.90 + 0.20 * fbm(x, z, (0.10, 1.4), 9))[..., None]
    c = melange(c, rouille(x, z), 0.75 * pas(0.70, 0.78, fbm(x, z, 0.5, 12, 5)))
    c = melange(c, col(84, 74, 58), 0.40 * pas(0.35, 0.0, X['haut'] - z) * fbm(x, z, 0.25, 14))
    return melange(c, col(60, 58, 54), 0.35 * pas(0.5, 0.0, z) * fbm(x, z, 0.4, 15))


def bout(X):
    """Paroi d'extrémité : livrée, rivets, suie de frein et coulures."""
    z, v = X['P'][..., 2], X['P'][..., 1]
    c = carrosserie(X, z, v, (-1.08, 1.08), (), [(-0.75, 0.75, 1.12, 3.72)], (-1.6, 1.6), 21)
    return melange(c, col(58, 48, 40), 0.32 * pas(3.2, 1.2, v) * (0.4 + fbm(z, v, 0.5, 50)))


def chassis(X):
    """Acier gras du dessous : noir, graisse luisante, poussière collée, rouille aux arêtes."""
    u, v = X['s'], X['t']; c = ton(matiere('Metal024', u, v, 1.1, 1.0), col(70, 62, 58)); c = c * (0.62 + 0.75 * fbm(u, v, 0.35, 69))[..., None]
    c = melange(c, col(134, 106, 74), 0.60 * pas(0.45, 0.8, fbm(u, v, 0.30, 70))); return melange(c, rouille(u, v), 0.8 * pas(0.62, 0.72, fbm(u, v, 0.25, 71, 5)))


def metal(base, photo_nom='Metal024', force=0.6, rouil=0.72, sale=0.25):
    def m(X):
        u, v = X['s'], X['t']; c = ton(matiere(photo_nom, u, v, 0.8, 0.9), np.asarray(base, float), 1.0)
        c = c * (1 + (fbm(u, v, 0.35, 81) - 0.5) * (sale + 0.15))[..., None]
        if rouil < 1: c = melange(c, rouille(u, v), 0.85 * pas(rouil, rouil + 0.05, fbm(u, v, 0.18, 82, 5)))
        return c
    return m


def lisse_metal(base, contraste=0.45):
    """Chrome et laiton : reflet de ciel, ligne d'horizon sombre, éclat fin, rayures dans la longueur."""
    def m(X):
        k = X['t'] / X['haut']; r = 0.66 + contraste * (np.exp(-((k - 0.30) / 0.09) ** 2) * 1.7 + 0.55 * np.exp(-((k - 0.74) / 0.13) ** 2) - 0.75 * np.exp(-((k - 0.52) / 0.06) ** 2) - 0.3 * np.exp(-((k - 0.98) / 0.10) ** 2))
        c = np.asarray(base, float) * r[..., None]; return c * (1 + (fbm(X['s'], X['t'], (0.25, 0.02), 90) - 0.5) * 0.35)[..., None]
    return m


def uni(base, bruite=0.12, photo_nom=None, taille=0.7, force=0.6):
    def m(X):
        u, v = X['s'], X['t']
        c = np.zeros(u.shape + (3,)) + np.asarray(base, float)
        if photo_nom: c = c * grain(photo_nom, u, v, taille, force)[..., None]
        return c * (1 + (fbm(u, v, 0.18, 95) - 0.5) * bruite)[..., None]
    return m


# ------------------------------------------------------------------------------------------------ portes
def porte_ext(X):
    """Porte latérale : tôle emboutie à panneau, arêtes écaillées, joint de caoutchouc, traces de mains près de la poignée."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; v = 3.87 - t
    b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t))
    c = carrosserie(X, s, v, (), [(0.27, L - 0.25, 2.42, 3.42)], [(0.04, L - 0.04, 1.16, 3.83)], (), 31)
    h = np.zeros(s.shape); r = rect(s, v, L / 2, 1.55, L / 2 - 0.20, 0.26, 0.05); h -= 0.012 * pas(0.012, -0.012, r)
    c = cuire(X, c, h, 1.2, 1.0)
    c = melange(c, c * 0.62, 0.55 * np.exp(-((s - 0.13) / 0.12) ** 2 - ((v - 2.15) / 0.25) ** 2) * (0.4 + fbm(s, t, 0.06, 33)))
    return melange(c, col(26, 26, 28) * (1 + 0.5 * pas(0.020, 0.0, b))[..., None], 1 - pas(0.030, 0.034, b))


# ------------------------------------------------------------------------------------------------ intérieur
def bois(nom='Wood060', metres=1.3, ton_=(1, 1, 1), tourne=False, vernis=0.0, sombre=1.0):
    def m(X):
        s, t = X['s'], X['t']
        if nom == 'Wood060': return bois_verni(s, t, ACAJOU * sombre * np.asarray(ton_), 0.9)
        return matiere(nom, s, t, metres, 1.0, 1.0, tourne) * np.asarray(ton_)
    return m


ACAJOU = col(134, 62, 28)


def paroi(X):
    """Paroi intérieure : plinthe, lambris d'acajou à panneaux moulurés, baguette de laiton vissée, laque crème, corniche."""
    ax = X.get('axe', 'x'); x = (X['P'][..., 0] if ax == 'x' else X['P'][..., 2]) - X.get('cx', 0.0); v = X['P'][..., 1]
    h = np.zeros(x.shape); g = X.get('g', 110)
    c = laque(x, v, g)
    # lambris : montants, traverses, panneaux
    pp = X.get('panneau', 1.0); u = (x + X.get('dec', 0.5)) % pp; r = rect(u, v, pp / 2, 1.605, pp / 2 - 0.085, 0.265, 0.0)
    montant = bois_verni(x, v, ACAJOU * 0.92, tourne=True); traverse = bois_verni(x + 5, v, ACAJOU * 0.98); champ = bois_verni(x + 9, v + 2, ACAJOU * np.array([1.12, 1.06, 1.0]), 1.4)
    b = np.where((np.abs(u - pp / 2) > pp / 2 - 0.085)[..., None], montant, traverse); b = np.where((r < 0)[..., None], champ, b)
    ba = v < 1.992; c = np.where(ba[..., None], b, c); h = np.where(ba, moulure(r) + 0.004 - 0.003 * pas(0.004, 0.0, np.abs(np.abs(u - pp / 2) - (pp / 2 - 0.085))) * (np.abs(v - 1.605) > 0.265), h)
    # plinthe noire frottée, baguette de laiton
    pl = v < 1.232; c = np.where(pl[..., None], ton(photo('Wood076', x, v, 0.8), col(52, 40, 36)) * (1 + 0.8 * pas(0.60, 0.72, fbm(x, v, (0.10, 0.02), g + 7)))[..., None], c); h = np.where(pl, 0.016 - 0.010 * pas(1.215, 1.232, v), h)
    k = pas(0.021, 0.018, np.abs(v - 2.008)); c = melange(c, laiton(x, v, 1.0, 1), k); h = h * (1 - k) + k * (0.004 + 0.008 * np.sqrt(np.clip(1 - ((v - 2.008) / 0.021) ** 2, 0, 1)))
    z = ((x / 0.25) % 1 - 0.5) * 0.25; q = np.hypot(z, v - 2.008) / 0.008; c = melange(c, col(96, 66, 28), pas(1.1, 0.8, q) * 0.8)
    # couvre-joints verticaux peints, vis de laiton
    for j in X.get('joints', ()):
        d = np.abs(x - j); hh = (v > 2.03) & (v < 3.88); h = np.where(hh, np.maximum(h, 0.0065 * pas(0.034, 0.026, d)), h)
        z = ((v / 0.30) % 1 - 0.5) * 0.30; q = np.hypot(x - j, z) / 0.0095; kk = pas(1.1, 0.9, q) * hh; c = melange(c, laiton(x, v, 0.85, 2), kk); h = h + kk * 0.003
        c = c * (1 - 0.8 * kk * pas(0.0025, 0.0012, np.abs(x - j + z * 0.6)))[..., None]
    # corniche d'acajou
    k = pas(0.066, 0.062, np.abs(v - 3.95)); c = melange(c, bois_verni(x, v + 4, ACAJOU * 0.95), k); w = (v - 3.95) / 0.066
    h = h * (1 - k) + k * (0.012 + 0.016 * np.sqrt(np.clip(1 - (w * 1.5 - 0.35) ** 2, 0, 1)))
    c = cuire(X, c, h, 1.1, 1.0, 0.16)
    # vécu : gras des têtes au-dessus des dossiers, suie au-dessus des appliques, coulures sous les baies, poussière du bas
    if ax == 'x' and X.get('salle', True):
        d1 = np.minimum(np.abs(x - 0.95), np.abs(x + 0.95)); c = melange(c, c * np.array([0.72, 0.60, 0.44]), 0.55 * np.exp(-(d1 / 0.13) ** 2 - ((v - 2.36) / 0.17) ** 2) * (0.5 + 0.7 * fbm(x, v, 0.08, g + 8)))
        d2 = np.minimum(np.abs(x - 1.0), np.abs(x + 1.0)); c = melange(c, c * np.array([0.50, 0.42, 0.34]), 0.55 * np.exp(-(d2 / 0.09) ** 2) * pas(3.12, 3.30, v) * pas(3.88, 3.45, v))
    s = pas(0.50, 0.75, bruit(x, v * 0, (0.05, 1), g + 9)) * pas(3.9, 2.4, v) * (v > 2.03) * fbm(x, v, (0.03, 0.7), g + 10); c = melange(c, c * np.array([0.70, 0.60, 0.46]), 0.42 * s)
    return melange(c, col(92, 74, 52), 0.35 * pas(1.42, 1.13, v) * fbm(x, v, 0.12, g + 11))


def plafond(X):
    """Plafond lambrissé peint crème, cintres d'acajou, rosace de suie autour des lampes, auréole d'eau par endroits."""
    x, t = X['P'][..., 0] - X.get('cx', 0.0), X['t']; h = np.zeros(x.shape)
    c = laque(x, t, 120) * np.array([1.0, 0.99, 0.97]); la = (t % 0.095) / 0.095
    h -= 0.005 * np.exp(-((la - 0.5) * 0.095 / 0.0045) ** 2); c = c * (1 + (_h(np.floor(t / 0.095), t * 0, 121) - 0.5) * 0.07)[..., None]
    d = np.abs(np.abs(x) - 1.0) if 'cx' in X else np.abs(((x + 1) % 2) - 1)
    k = pas(0.062, 0.058, d); c = melange(c, bois_verni(x, t, ACAJOU * 0.95, tourne=True), k); h = h * (1 - k) + k * (0.010 + 0.022 * np.sqrt(np.clip(1 - (d / 0.062) ** 2, 0, 1)))
    c = cuire(X, c, h, 0.9, 1.0, 0.10)
    r = np.hypot(x, X['haut'] - t); c = melange(c, c * np.array([0.62, 0.52, 0.40]), 0.50 * np.exp(-((r - 0.24) / 0.10) ** 2) * (0.5 + 0.7 * fbm(x, t, 0.12, 122)))
    if X.get('eau'):
        m = fbm(x, t, 0.8, 121, 5); c = melange(c, c * np.array([0.78, 0.62, 0.40]), 0.62 * pas(0.55, 0.57, m) * (1 - 0.65 * pas(0.57, 0.63, m)))
    return c


def sol(X):
    """Plancher de chêne brun et tapis de coursive tissé (bordeaux, liserés or, losanges), usé par le passage."""
    x, z = X['P'][..., 0] - X.get('cx', 0.0), X['P'][..., 2]
    c = ton(matiere('WoodFloor041', z + 0.3, x, 2.0, 1.0, 1.0, False), col(150, 92, 50))
    c = c * np.clip(grain('Wood060', x, z, 1.0, 0.5), 0.6, 1.4)[..., None]
    c = c * (1 + (fbm(x, z, 0.8, 130) - 0.5) * 0.25)[..., None]
    c = melange(c, c * 1.35 + 0.02, 0.6 * np.exp(-((np.abs(z) - 0.86) / 0.14) ** 2) * fbm(x, z, (0.5, 0.15), 134))      # bois poli par les pas, de chaque côté du tapis
    c = melange(c, col(70, 52, 36), 0.55 * pas(1.55, 2.07, np.abs(z)) * fbm(x, z, 0.15, 135))
    if not X.get('tapis', True): return c
    a = np.abs(z); dans = a < 0.62; h = 0.010 * pas(0.624, 0.612, a)
    t = np.zeros(x.shape + (3,)) + col(146, 22, 30)
    lo = np.abs(((x / 0.20) % 1) - 0.5) + np.abs(((z / 0.20 + 0.5) % 1) - 0.5)                                      # losanges
    t = melange(t, col(96, 12, 22), pas(0.44, 0.47, lo) * pas(0.56, 0.53, lo) * 0.9 + pas(0.50, 0.48, lo) * 0.0); t = melange(t, col(214, 164, 84), pas(0.095, 0.075, lo) * 0.9)
    bord = a > 0.455; t = np.where(bord[..., None], np.zeros(3) + col(110, 14, 24), t)
    for q, e in ((0.465, 0.008), (0.590, 0.008)): t = melange(t, col(222, 174, 92), pas(e + 0.003, e, np.abs(a - q)))
    gr = np.abs(((x / 0.115) % 1) - 0.5) * 0.115 + np.abs(a - 0.528); t = melange(t, col(222, 174, 92), pas(0.034, 0.028, gr) * pas(0.014, 0.019, gr))
    tis = matiere('Fabric030', x, z, 0.40, 1.3); t = t * (tis.mean(2) / 0.39)[..., None]
    us = pas(0.40, 0.0, a) * pas(0.35, 0.75, fbm(x, z, (0.9, 0.22), 132)); t = melange(t, ton(tis, col(150, 100, 82)), 0.55 * us)
    t = t * (1 + (fbm(x, z, 0.30, 131) - 0.5) * 0.30)[..., None]
    c = np.where(dans[..., None], t, c)
    return cuire(X, c, h, 1.0, 1.0)


def velours(X):
    """Banquette : velours côtelé vert profond, passepoil or, têtière de lin brodée, nez d'assise élimé jusqu'à la trame."""
    s, t, L = X['s'], X['t'], X['larg']; e = np.minimum(s, L - s); tete = X.get('tetiere', (99, 99))
    base = np.asarray(X.get('teinte', col(18, 92, 62)))
    tis = matiere('Fabric030', s, t, 0.45, 1.2); c = ton(tis, base)
    ca = 0.086; k = np.abs(((s - L / 2) % ca) - ca / 2) / (ca / 2); corps = (e > 0.055)
    h = np.where(corps, 0.013 * np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1)), 0.016 * np.sqrt(np.clip(1 - ((e - 0.027) / 0.030) ** 2, 0, 1)))
    c = c * (1 + (fbm(s, t, (0.05, 0.30), 140) - 0.5) * 0.45)[..., None]                                           # poil couché, brossé par les passagers
    for a, b in X.get('lustre', ()):
        u = np.exp(-((t - a) / b) ** 2) * pas(0.06, 0.22, e); c = melange(c, ton(tis, base * 0.55 + np.array([0.40, 0.42, 0.26])), 0.62 * u * pas(0.25, 0.75, fbm(s, t, (0.25, 0.08), 142)))
    q = np.abs(e - 0.050); c = melange(c, col(206, 164, 84) * (0.8 + 0.4 * np.sin(t * 700) ** 2)[..., None], pas(0.0075, 0.0055, q)); h = h + 0.006 * np.sqrt(np.clip(1 - (q / 0.0075) ** 2, 0, 1))
    c = cuire(X, c, h, 1.25, 1.1)
    if tete[0] < 90:                                                              # têtière : du haut (a) jusqu'à la dentelle (b)
        a, b = tete; fe = 0.012 * np.abs(np.sin(s * np.pi / 0.045)); k = pas(a - 0.002, a, t) * (1 - pas(b + fe - 0.003, b + fe, t)) * pas(0.055, 0.058, e)
        li = ton(matiere('Fabric066', s, t, 0.40, 1.0), col(240, 228, 196)); li = li * (1 + (fbm(s, t, (0.12, 0.35), 141) - 0.5) * 0.22)[..., None]
        li = melange(li, li * np.array([0.86, 0.72, 0.48]), 0.75 * np.exp(-((s - L / 2) / 0.20) ** 2 - ((t - (a + b) / 2 - 0.02) / 0.11) ** 2) * (0.5 + 0.8 * fbm(s, t, 0.06, 143)))   # gras des cheveux
        for y in (b - 0.024, b - 0.033): li = melange(li, col(150, 24, 30), pas(0.0030, 0.0016, np.abs(t - y)) * (np.sin(s * 420) > -0.4))
        li = melange(li, col(150, 24, 30), 0.92 * texte(X, 'HT', L / 2, -(b - 0.095), 0.058, s, -t, 'etroit', 0.10))
        for y in (0.30, 0.62): li = li * (1 - 0.10 * np.exp(-((s / L - y) / 0.012) ** 2))[..., None]                       # plis du repassage
        c = c * (1 - 0.50 * pas(0.022, 0.0, np.abs(t - b - 0.014)) * (e > 0.05))[..., None]; c = melange(c, li, k)
    return c


def rideau(X):
    """Rideau de lin ocre doublé, galon bordeaux, bas sali."""
    s, t, H = X['s'], X['t'], X['haut']
    c = ton(matiere('Fabric066', s, t, 0.42, 1.1), col(222, 170, 88)); h = 0.010 * np.sin(s * 100) ** 2
    c = c * (1 + (fbm(s, t, (0.05, 0.9), 151) - 0.5) * 0.30)[..., None]
    for y, e in ((H - 0.115, 0.024), (H - 0.170, 0.007)): c = melange(c, ton(photo('Fabric030', s, t, 0.4), col(150, 24, 30)), pas(e + 0.003, e, np.abs(t - y)))
    c = cuire(X, c, h, 1.0, 1.0); return melange(c, c * np.array([0.62, 0.52, 0.40]), 0.6 * pas(H * 0.55, H, t) * fbm(s, t, 0.2, 150))


def porte_int(X):
    """Porte intérieure d'acajou : montants, panneau mouluré, plaque de propreté et plaque de pied en laiton rayé."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; e = np.minimum(s, L - s); v = H - t
    mo, tr = bois_verni(s, t, ACAJOU * 0.95, tourne=True), bois_verni(s + 3, t, ACAJOU); c = np.where((e < 0.10)[..., None], mo, tr)
    r = rect(s, v, L / 2, 0.53, L / 2 - 0.10, 0.30); c = np.where((r < 0)[..., None], bois_verni(s + 7, t, ACAJOU * np.array([1.15, 1.08, 1.0]), 1.3, True), c)
    h = moulure(r) - 0.003 * pas(0.004, 0.0, np.abs(e - 0.10)) * (r > 0.01)
    k = v < 0.125; c = np.where(k[..., None], laiton(s, t, 0.95) * (1 - 0.40 * pas(0.60, 0.70, fbm(s, t, (0.015, 0.16), 161)))[..., None], c); h = np.where(k, 0.004, h)
    q, m = boulons(s, v, np.linspace(0.05, L - 0.05, 4), (0.018, 0.108), 0.0085, 0.003); h += q; c = c * (1 - 0.25 * m)[..., None]
    c = cuire(X, c, h, 1.15, 1.0, 0.20)
    return melange(c, c * np.array([0.60, 0.50, 0.42]), 0.55 * np.exp(-(np.minimum(np.abs(s - 0.05), np.abs(s - L + 0.05)) / 0.12) ** 2 - ((v - 1.10) / 0.22) ** 2))


# ------------------------------------------------------------------------------------------------ verre
def verre(X):
    """Vitre : reflets en biais, poussière dans les coins, bas plus sale ; etat : 0 propre, 1 étoilée, 2 trouée de balles, 3 brisée (trou ouvert,
    éclats restés dans le cadre) ; essuie : arc propre laissé par l'essuie-glace."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; g = X.get('graine', 0); e = X.get('etat', 0)
    d = (s + (H - t) * 0.55 + g * 0.37) % 1.9; f = 1 + 0.25 * (fbm(s, t, (0.02, 0.4), 169) - 0.5)
    ref = (0.22 * pas(0.25, 0.33, d) * (1 - pas(0.62, 0.72, d)) + 0.14 * pas(0.80, 0.85, d) * (1 - pas(0.92, 0.99, d))) * f * (0.6 + 0.6 * pas(H, 0, t))
    b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t))
    sale = 0.60 * np.exp(-b / 0.06) * (0.4 + fbm(s, t, 0.05, 171 + g)) + 0.20 * pas(0.50, 0.85, fbm(s, t, 0.35, 170 + g)) + 0.20 * pas(0.60, 1.0, t / H) * (0.4 + fbm(s, t, (0.02, 0.3), 172 + g))
    if 'essuie' in X:
        x, y, r0, r1 = X['essuie']; r, a = np.hypot(s - x, t - y), np.degrees(np.arctan2(y - t, s - x)); arc = pas(r0, r0 + 0.02, r) * pas(r1, r1 - 0.02, r) * pas(28, 32, a) * pas(152, 148, a)
        crasse = 0.30 + 0.40 * fbm(s, t, 0.25, 175) + 0.10 * fbm(s, t, 0.012, 176, 2); sale = np.maximum(sale, crasse) * (1 - arc) + arc * (0.05 + 0.10 * pas(0.60, 0.75, fbm(r, a * 0, (0.02, 1), 178)) * fbm(s, t, 0.2, 177)) + 0.30 * np.exp(-((r - r1) / 0.012) ** 2) * pas(26, 40, a) * pas(154, 140, a)
    sale = np.clip(sale, 0, 0.85); a = 0.08 + ref + sale * 0.62
    c = (col(206, 224, 236) * ref[..., None] * 2.0 + col(150, 126, 92) * sale[..., None] * 0.62 + col(70, 96, 96) * 0.08) / a[..., None]
    if e:
        im = Image.new('L', (X['P'].shape[1] * 4, X['P'].shape[0] * 4)); dr = ImageDraw.Draw(im); tr = Image.new('L', im.size); dt = ImageDraw.Draw(tr)
        r = np.random.default_rng(300 + g); w, h = im.size; ech = w / L
        for _ in range({1: 1, 2: 3, 3: 1}[e]):
            cx, cy = r.uniform(0.3, 0.7) * w, r.uniform(0.3, 0.7) * h; R = {1: 0.75, 2: 0.24, 3: 0.95}[e] * h; n = r.integers(11, 17); an = np.sort(r.uniform(0, 2 * np.pi, n)); pts = []
            for q in an:
                x, y, l = cx, cy, []
                for i in range(8): l.append((x, y)); q += r.uniform(-0.16, 0.16); x += np.cos(q) * R / 7 * r.uniform(0.6, 1.2); y += np.sin(q) * R / 7 * r.uniform(0.6, 1.2)
                pts.append(l); dr.line(l, fill=235, width=2)
            for i in (1, 2, 3, 4, 5):
                for j in range(n):
                    if r.random() < 0.72: dr.line([pts[j][i], pts[(j + 1) % n][i]], fill=190, width=2)
            if e == 2: dr.ellipse([cx - 0.016 * ech, cy - 0.016 * ech, cx + 0.016 * ech, cy + 0.016 * ech], fill=255); dt.ellipse([cx - 0.010 * ech, cy - 0.010 * ech, cx + 0.010 * ech, cy + 0.010 * ech], fill=255)
            if e == 3: dt.polygon([p[int(r.integers(2, 6))] for p in pts], fill=255)
        f = np.asarray(im.resize((X['P'].shape[1], X['P'].shape[0]), Image.LANCZOS), float) / 255; k = np.asarray(tr.resize((X['P'].shape[1], X['P'].shape[0]), Image.LANCZOS), float) / 255
        yy, xx = np.mgrid[-3:4, -3:4]; bord = np.clip(ndimage.grey_dilation(k, footprint=np.hypot(xx, yy) < 2.7) - k, 0, 1); f = np.maximum(f, bord); c = melange(c, col(232, 242, 246), np.clip(f * 1.2, 0, 1)); a = np.clip(a + f * 0.80, 0, 0.95) * (1 - k)
    return np.concatenate([c, a[..., None]], 2)


# ------------------------------------------------------------------------------------------------ plaques et affiches
def plaque(fond, encre, lignes, bord=None, usee=0.3):
    """Plaque émaillée : lignes = [(texte, x, y, hauteur)] en parts de la largeur et de la hauteur."""
    def m(X):
        s, t, L, H = X['s'], X['t'], X['larg'], X['haut']
        c = np.zeros(s.shape + (3,)) + np.asarray(fond, float)
        for mot, fx, fy, h in lignes:
            c = melange(c, np.asarray(encre, float), texte(X, mot, fx * L, -fy * H, h * H, s, -t, 'etroit', 0.06))
        b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t))
        if bord is not None: c = melange(c, np.asarray(bord, float), ligne(b, 0.05 * H + 0.004, 0.02 * H + 0.002, 0.003))
        c = c * (1 + (fbm(s, t, 0.12, 180) - 0.5) * 0.18)[..., None]
        return melange(c, rouille(s, t), usee * pas(0.62, 0.7, fbm(s, t, 0.10, 181, 4) + 0.18 * (1 - pas(0, 0.03, b))))
    return m


def lettres(mot, haut, couleur=FILET, ombre=True):
    """Lettres peintes (fond percé)."""
    def m(X):
        s, t = X['s'], X['t']
        k = texte(X, mot, X['larg'] / 2, -X['haut'] / 2, haut, s, -t, espace=0.06)
        c = np.zeros(s.shape + (3,)) + np.asarray(couleur) * (1 + (fbm(s, t, 0.2, 190) - 0.5) * 0.25)[..., None]
        o = texte(X, mot, X['larg'] / 2 + 0.014, -X['haut'] / 2 - 0.014, haut, s, -t, espace=0.06) if ombre else k
        c = melange(np.zeros_like(c) + col(48, 10, 12), c, k)
        us = pas(0.70, 0.76, fbm(s, t, 0.12, 191, 4))
        return np.concatenate([c, (np.where(np.maximum(k, o * 0.95) * (1 - us) > 0.5, 1.0, 0.0))[..., None]], 2)
    return m


def porte_ext_dedans(X):
    """Face intérieure de la porte : laque crème, soubassement d'acajou, plaque de seuil, chaîne de consignes."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; v = 3.87 - t; h = np.zeros(s.shape)
    c = laque(s, v, 200); bo = bois_verni(s, v, tourne=True); c = np.where((v < 1.99)[..., None], bo, c)
    r = rect(s, v, L / 2, 1.62, L / 2 - 0.16, 0.26, 0.02); h += moulure(r)
    c = melange(c, laiton(s, v), pas(0.020, 0.016, np.abs(v - 2.0))); h += 0.006 * pas(0.020, 0.014, np.abs(v - 2.0))
    c = np.where((v < 1.24)[..., None], laiton(s, v, 0.8, 3) * (1 - 0.35 * pas(0.62, 0.70, fbm(s, v, (0.02, 0.2), 203)))[..., None], c)
    q, m = boulons(s, v, (0.10, L / 2, L - 0.10), (1.15, 1.21), 0.011, 0.004); h += q
    c = cuire(X, c, h, 1.0, 1.0, 0.10); b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t))
    c = melange(c, c * np.array([0.60, 0.52, 0.42]), 0.55 * np.exp(-((s - 0.14) / 0.14) ** 2 - ((v - 2.2) / 0.28) ** 2))
    return melange(c, col(30, 29, 30), 1 - pas(0.022, 0.026, b))


def coffre(X):
    """Coffre sous caisse : deux portes de tôle noire, charnières, loquets, boue."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; c = ton(matiere('Metal024', s, t, 0.9, 1.0), col(74, 70, 70)); h = np.zeros(s.shape); w = L / 2
    u = s % w; r = rect(u, t, w / 2, H / 2, w / 2 - 0.04, H / 2 - 0.045, 0.02); h += 0.010 * pas(0.006, -0.006, r)
    for x in (0.16, w - 0.16): k = pas(0.004, 0, rect(u, t, x, 0.045, 0.045, 0.016)); h += 0.008 * k; c = melange(c, col(120, 112, 100), k * 0.7)
    k = pas(0.004, 0, rect(u, t, w / 2, H * 0.55, 0.060, 0.016, 0.01)); h += 0.012 * k; c = melange(c, col(170, 160, 142), k * 0.8)
    q, m = boulons(u, t, (0.07, w - 0.07), (0.09, H - 0.08), 0.011, 0.005); h += q
    z = pas(0.03, 0.0, np.abs(r)); kk, r2 = ecailles(s, t, z * 0.95, 0.58, 72); c = melange(c, col(150, 138, 120), kk); c = melange(c, rouille(s, t), r2)
    c = cuire(X, c, h, 1.2, 1.0); return melange(c, col(126, 100, 70), np.clip(0.75 * pas(H * 0.35, H, t) * (0.3 + fbm(s, t, 0.12, 73)), 0, 0.85))


def grille(X):
    """Grille de chauffage en laiton sous les banquettes : jours en losange, chaleur sombre derrière."""
    s, t, H = X['s'], X['t'], X['haut']; e = np.minimum(t, H - t)
    a, b = (s + t) / 0.040, (s - t) / 0.040; k = np.minimum(np.abs(a % 1 - 0.5), np.abs(b % 1 - 0.5)); barre = pas(0.36, 0.40, np.maximum(np.abs(a % 1 - 0.5), np.abs(b % 1 - 0.5)))
    c = melange(np.zeros(s.shape + (3,)) + col(22, 14, 10), laiton(s, t, 0.85), barre); h = 0.006 * barre
    ca = e < 0.040; c = np.where(ca[..., None], laiton(s, t, 0.95), c); h = np.where(ca, 0.009, h)
    return cuire(X, c, h, 1.1, 1.0)


# ------------------------------------------------------------------------------------------------ affaires laissées dans le train
def valise(X):
    """Valise de cuir patiné : grain, coutures, coins renforcés cloutés, sangles à boucle, serrures."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; a, b = np.minimum(s, L - s), np.minimum(t, H - t); e = np.minimum(a, b)
    c = ton(matiere('Metal027', s, t, 0.35, 1.6), np.asarray(X['teinte'])); c = c * (1 + (fbm(s, t, 0.10, 210) - 0.5) * 0.45)[..., None]; h = np.zeros(s.shape)
    h += 0.004 * pas(0.012, 0.018, e); c = melange(c, c * 1.5, pas(0.003, 0.001, np.abs(e - 0.021)) * (np.sin((s + t) * 600) > 0))
    coin = a + b * 0.9 < 0.085; c = np.where(coin[..., None], ton(matiere('Metal027', s, t, 0.3, 1.6), col(96, 56, 28)), c); h = np.where(coin, 0.008, h)
    for x in (0.26, 0.74):
        d = np.abs(s - x * L); k = pas(0.024, 0.021, d); c = melange(c, ton(matiere('Metal027', s, t, 0.3, 1.8), col(88, 48, 24)), k); h = h * (1 - k) + 0.009 * k
        c = melange(c, c * 1.6, pas(0.0022, 0.001, np.abs(d - 0.016)) * (np.sin(t * 700) > 0))
        if X.get('tranche'):
            r = rect(s, t, x * L, H * 0.42, 0.030, 0.024, 0.006); kk = pas(0.003, 0, np.abs(r) - 0.006); c = melange(c, laiton(s, t), kk); h += 0.006 * kk
    if X.get('tranche'):
        for x in (0.42, 0.58):
            r = rect(s, t, x * L, H * 0.40, 0.024, 0.018, 0.004); k = pas(0.002, 0, r); c = melange(c, laiton(s, t, 1.1), k); h = h * (1 - k) + k * 0.010
            c = melange(c, col(40, 26, 12), pas(0.0045, 0.003, np.hypot(s - x * L, t - H * 0.42)))
    c = cuire(X, c, h, 1.2, 1.2, 0.10); return melange(c, c * 1.5 + 0.06, 0.65 * pas(0.022, 0.0, e) * pas(0.42, 0.60, fbm(s, t, 0.04, 213)))


def caisse_bois(X):
    """Face de caisse : planches clouées dans un cadre, marque au pochoir."""
    s, t, L, H = X['s'] / X['larg'], X['t'] / X['haut'], 1.0, 1.0
    p = photo('PaintedWood007C' if X.get('clair') else 'Wood049', s, t, 1.0) * np.array([0.86, 0.80, 0.72])
    n = 5; k = np.abs((t * n) % 1 - 0.5) * 2
    c = p * (1 + (_h(np.floor(t * n), t * 0, 9) - 0.5) * 0.35)[..., None]
    c = c * (1 - 0.65 * pas(0.93, 0.97, k))[..., None]
    b = np.minimum(np.minimum(s, 1 - s), np.minimum(t, 1 - t)); q = photo('PaintedWood007C' if X.get('clair') else 'Wood049', t, s, 1.0) * np.array([0.98, 0.90, 0.80])
    mot = X.get('mot')
    if mot: c = melange(c, c * 0.30, 0.85 * texte(dict(X, dens=X['dens'] * X['larg']), mot, 0.5, -0.5, 0.13, s, -t, 'etroit', 0.08) * (fbm(s, t, 0.05, 221) > 0.36))
    c = c * (1 - 0.45 * ligne(b, 0.125, 0.004, 0.022))[..., None]
    c = np.where((b < 0.12)[..., None], q, c)
    for x in (0.06, 0.94):
        for y in (0.06, 0.94, 0.35, 0.65):
            c = c * (1 - 0.6 * (np.hypot(s - x, t - y) < 0.012))[..., None]
    return c * (1 + (fbm(s, t, 0.3, 222) - 0.5) * 0.25)[..., None]


def carton(X):
    s, t = X['s'] / X['larg'], X['t'] / X['haut']
    c = np.zeros(s.shape + (3,)) + col(172, 130, 84)
    c = c * (1 + (fbm(s, t, 0.4, 230) - 0.5) * 0.2)[..., None] * (1 + 0.03 * np.sin(t * 260))[..., None]
    c = melange(c, col(196, 172, 128) * (1 + (fbm(s, t, 0.08, 231) - 0.5) * 0.2)[..., None], ligne(t, 0.5, 0.055, 0.004) * 0.8)
    if X.get('mot'): c = melange(c, col(60, 36, 26), 0.8 * texte(dict(X, dens=X['dens'] * X['larg']), X['mot'], 0.5, -0.76, 0.12, s, -t, 'etroit', 0.05))
    b = np.minimum(np.minimum(s, 1 - s), np.minimum(t, 1 - t))
    return melange(c, c * 0.72, pas(0.05, 0.0, b) * 0.6)


def papier(X):
    s, t = X['s'], X['t']
    c = np.zeros(s.shape + (3,)) + col(214, 206, 184)
    l = ((t % 0.026) < 0.011) & (np.abs(s - X['larg'] / 2) < X['larg'] * 0.40) & (bruit(s, np.floor(t / 0.026), (0.03, 1), 240) > 0.30) & (t > 0.03)
    c = np.where(l[..., None], c * 0.48, c)
    return c * (1 + (fbm(s, t, 0.12, 241) - 0.5) * 0.22)[..., None]


def drap(X):
    s, t = X['s'], X['t']
    c = np.zeros(s.shape + (3,)) + np.asarray(X.get('teinte', col(196, 190, 176)))
    c = c * grain('Fabric061', s, t, 0.4, 0.16)[..., None] * (0.78 + 0.44 * fbm(s, t, (0.10, 0.5), 250))[..., None]
    if X.get('sang'):
        k = pas(0.60, 0.72, fbm(s, t, 0.45, 251, 5)); c = melange(c, col(92, 20, 16), 0.85 * k)
    return c


def boite_soin(X):
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']
    c = np.zeros(s.shape + (3,)) + col(206, 204, 194)
    c = c * (1 + (fbm(s, t, 0.12, 260) - 0.5) * 0.18)[..., None]
    k = min(L, H) * 0.30; x, y = np.abs(s - L / 2), np.abs(t - H / 2)
    cr = ((x < k) & (y < k * 0.34)) | ((y < k) & (x < k * 0.34))
    c = np.where(cr[..., None], col(170, 28, 28), c)
    b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t))
    return melange(c, c * 0.6, 1 - pas(0.006, 0.012, b))


def affiche_plan(gares):
    """Plan de la ligne : tracé en boucle, gares, bandeau bordeaux."""
    def m(X):
        s, t, L, H = X['s'], X['t'], X['larg'], X['haut']
        c = np.zeros(s.shape + (3,)) + col(226, 218, 194)
        c = c * (1 + (fbm(s, t, 0.25, 270) - 0.5) * 0.14)[..., None]
        c = melange(c, BORDEAUX, 1 - pas(H * 0.15, H * 0.155, t))
        c = melange(c, CREME, texte(X, 'HERALI TRAIN  ·  PLAN DE LA LIGNE', L / 2, -H * 0.078, H * 0.066, s, -t, 'etroit', 0.03))
        cx, cy, rx, ry = L / 2, H * 0.58, L * 0.33, H * 0.25
        a = np.arctan2((t - cy) / ry, (s - cx) / rx); r = np.hypot((s - cx) / rx, (t - cy) / ry)
        c = melange(c, col(150, 34, 34), ligne(r, 1.0, 0.030, 0.02))
        for i, g in enumerate(gares):
            q = -np.pi / 2 + i * 2 * np.pi / len(gares); x, y = cx + rx * np.cos(q), cy + ry * np.sin(q)
            d = np.hypot(s - x, t - y)
            c = melange(c, col(40, 34, 32), 1 - pas(0.017, 0.020, d)); c = melange(c, col(240, 236, 220), 1 - pas(0.010, 0.013, d))
            c = melange(c, col(46, 38, 36), texte(X, g, x + np.cos(q) * L * 0.095, -(y + np.sin(q) * H * 0.10 + (0.0 if abs(np.cos(q)) > 0.35 else 0)), H * 0.036, s, -t, 'gras'))
        b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t))
        return melange(c, c * 0.62, pas(0.02, 0.0, b))
    return m


def impacts(X):
    """Trous de balles (fond percé)."""
    s, t = X['s'], X['t']; r = np.random.default_rng(X.get('graine', 1)); c = np.zeros(s.shape + (4,))
    for _ in range(X.get('nb', 4)):
        x, y = r.uniform(0.08, X['larg'] - 0.08), r.uniform(0.08, X['haut'] - 0.08); d = np.hypot(s - x, t - y) * (1 + 0.35 * (bruit(np.arctan2(t - y, s - x), s * 0, 0.4, 7) - 0.5))
        k = d < 0.036
        c[k] = np.concatenate([np.where((d < 0.016)[..., None], col(16, 13, 11), col(120, 96, 66) * (0.7 + 8 * d)[..., None]), np.ones(s.shape + (1,))], 2)[k]
    return c


def sang(X):
    """Sang séché (fond percé) : forme en éclaboussure, traînée ou mare."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; g = X.get('graine', 0)
    x, y = (s / L - 0.5) * 2, (t / H - 0.5) * 2
    if X.get('forme') == 'trainee':
        d = np.abs(y + 0.35 * np.sin(x * 2.2 + g)) * 1.9 + 0.35 * np.abs(x) ** 3
        n = fbm(s, t, (0.9, 0.09), 280 + g, 5)
    else:
        d = np.hypot(x, y); n = fbm(s, t, 0.35, 280 + g, 5)
    k = 0.95 - d + (n - 0.5) * 1.3
    if X.get('forme') == 'eclat':
        r = np.random.default_rng(g + 3)
        for _ in range(26):
            a, q = r.uniform(0, 6.28), r.uniform(0.35, 0.95); k = np.maximum(k, 1.0 - np.hypot(x - np.cos(a) * q, y - np.sin(a) * q) / r.uniform(0.02, 0.09))
    c = melange(np.zeros(s.shape + (3,)) + col(86, 14, 12), col(48, 8, 8), pas(0.25, 0.9, k))
    c = c * (1 + (fbm(s, t, 0.06, 285) - 0.5) * 0.3)[..., None]
    return np.concatenate([c, (k > 0.12).astype(float)[..., None]], 2)


def ressort(X):
    """Ressort à boudin peint à plat : spires claires et noires."""
    s, t = X['s'], X['t']
    k = ((t + s * 0.18) / 0.062) % 1
    r = np.where(k < 0.62, np.sin(np.clip(k / 0.62, 0, 1) * np.pi), 0)
    return col(24, 22, 21) * (1 - (r > 0)[..., None]) + col(122, 116, 108) * (0.35 + 0.75 * r)[..., None] * (r > 0)[..., None]


# ------------------------------------------------------------------------------------------------ avant, cabine, locomotive
def face_avant(X):
    """Avant du train : livrée qui plonge en pointe, moustache de laiton, plaque de numéro, rivets, moucherons, coulures sous les glaces."""
    z, v = -X['P'][..., 2] * np.sign(np.mean(X['P'][..., 0])), X['P'][..., 1]; a = np.abs(z)                  # z : vers la droite, vu de face
    X = dict(X, creme=(1.93 - 0.42 * (1 - pas(0.0, 2.1, a)), 3.52 + 0.42 * (1 - pas(1.74, 2.13, a))))
    c = carrosserie(X, z, v, (-1.93, 1.93), [(-1.72, -0.07, 2.46, 3.80), (0.07, 1.72, 2.46, 3.80), (-1.46, -1.10, 1.40, 1.75), (1.10, 1.46, 1.40, 1.75)], (), (-1.2, 1.2), 57)
    h = np.zeros(z.shape); r = rect(z, v, 0, 1.80, 0.44, 0.085, 0.015); k = pas(0.002, 0, r); h += 0.012 * pas(0.004, -0.004, r)
    p = np.zeros(z.shape + (3,)) + col(22, 20, 22); p = melange(p, laiton(z, v), pas(0.004, 0.002, np.abs(r + 0.012))); p = melange(p, CREME, texte(X, X.get('numero', 'HT 67'), 0, 1.80, 0.105, z, v, 'etroit', 0.10)); c = melange(c, p, k)
    c = cuire(X, c, h, 1.0, 1.0); m = pas(0.80, 0.84, fbm(z, v, 0.022, 58, 2)) * (0.35 + 0.65 * fbm(z, v, 0.5, 59))
    return melange(c, col(58, 40, 24), 0.60 * m * pas(4.3, 1.2, v))


def faisceau(X):
    x, y = X['s'] / X['larg'], (X['t'] / X['haut'] - 0.5) * 2
    k = np.exp(-(y * 2.0) ** 2) * (1 - pas(0.0, 1.0, x)) ** 1.4 * pas(1.0, 0.80, np.abs(y))
    c = np.zeros(x.shape + (3,)) + col(255, 232, 190)
    return np.concatenate([c, (k * 0.34)[..., None]], 2)


def cadran(c, X, u, v, cx, cy, r, maxi, unite, aiguille, zone=None):
    """Cadran rond à aiguille dessiné dans l'image c."""
    d = np.hypot(u - cx, v - cy); a = np.arctan2(v - cy, u - cx)
    c = melange(c, col(150, 146, 136), 1 - pas(r * 1.13, r * 1.15, d)); c = melange(c, col(30, 29, 28), 1 - pas(r * 1.04, r * 1.06, d))
    c = melange(c, col(228, 220, 196), 1 - pas(r * 0.97, r * 0.99, d))
    f = np.clip((np.radians(225) - ((a + np.radians(135)) % (2 * np.pi) - np.radians(135))) / np.radians(270), -1, 2)     # 0 en bas à gauche, 1 en bas à droite
    an = (np.radians(225) - a) % (2 * np.pi); f = an / np.radians(270)
    for n, l, e in ((10, 0.16, 0.018), (50, 0.08, 0.008)):
        k = np.abs(f * n - np.round(f * n)) / n * np.radians(270) * d
        c = melange(c, col(36, 32, 30), ((k < e * r * 1.2) & (d > r * (0.92 - l)) & (d < r * 0.92) & (f <= 1.001)) * 1.0)
    if zone: c = melange(c, np.asarray(zone[2]), ((f > zone[0]) & (f < zone[1]) & (d > r * 0.84) & (d < r * 0.93)) * 0.85)
    for i in range(0, 11, 2):
        q = np.radians(225 - 27 * i); c = melange(c, col(36, 32, 30), texte(X, str(int(maxi * i / 10)), cx + np.cos(q) * r * 0.60, cy + np.sin(q) * r * 0.60, r * 0.16, u, v, 'gras'))
    c = melange(c, col(80, 70, 60), texte(X, unite, cx, cy - r * 0.36, r * 0.13, u, v, 'gras'))
    q = np.radians(225 - 270 * aiguille); w = (u - cx) * np.cos(q) + (v - cy) * np.sin(q); n = np.abs(-(u - cx) * np.sin(q) + (v - cy) * np.cos(q))
    c = melange(c, col(150, 24, 20), ((w > -r * 0.18) & (w < r * 0.78) & (n < r * 0.035 * (1.2 - w / r))) * 1.0)
    return melange(c, col(40, 38, 36), 1 - pas(r * 0.09, r * 0.11, d))


def pupitre(X):
    """Pupitre : émail vert bouteille écaillé aux arêtes, platines noires vissées, logements des cadrans, basculeurs, étiquettes, câbles."""
    u, v = X['s'] - X['larg'] / 2, X['haut'] / 2 - X['t']; h = np.zeros(u.shape); D = X['haut'] / 2
    c = email(u, v, VERT, 300); b = np.minimum(X['larg'] / 2 - np.abs(u), D - np.abs(v))
    k, r2 = ecailles(u, v, pas(0.075, 0.0, b), 0.60, 303, 0.09); c = melange(c, col(178, 166, 140), k); c = melange(c, rouille(u, v), r2); h -= 0.0015 * k
    c = melange(c, c * np.array([0.62, 0.52, 0.42]), 0.6 * np.exp(-((u + 0.05) / 0.35) ** 2 - ((v + 0.33) / 0.12) ** 2) * (0.4 + fbm(u, v, 0.05, 304)))       # là où l'on pose les mains
    for x0, x1 in ((-1.58, -0.18), (0.10, 1.42)):
        r = rect(u, v, (x0 + x1) / 2, 0.0, (x1 - x0) / 2, 0.245, 0.02); p = pas(0.002, -0.002, r)
        c = melange(c, col(44, 42, 44) * (0.9 + 0.25 * fbm(u, v, 0.006, 305, 2))[..., None], p); h += 0.006 * pas(0.004, -0.004, r)
        q, m = boulons(u, v, (x0 + 0.03, (x0 + x1) / 2, x1 - 0.03), (-0.215, 0.215), 0.011, 0.004); h += q; c = melange(c, laiton(u, v), m)
    for x, y, r in ((-1.33, 0.05, 0.165), (-0.95, 0.09, 0.118), (-0.68, 0.09, 0.118), (-0.41, 0.09, 0.118), (0.30, 0.07, 0.130), (0.60, 0.07, 0.130)):          # lunettes de laiton
        d = np.hypot(u - x, v - y) - r; c = melange(c, laiton(u, v, 1.05), pas(0.004, 0.0, np.abs(d) - 0.010)); h += 0.012 * np.sqrt(np.clip(1 - (d / 0.012) ** 2, 0, 1)); c = c * (1 - 0.8 * pas(0.0, -0.01, d + 0.008))[..., None]
    for i in range(9):
        x = -1.02 + i * 0.095; k = pas(0.002, 0, rect(u, v, x, -0.195, 0.034, 0.011)); c = melange(c, col(236, 220, 170), k); c = melange(c, col(60, 40, 30), k * (bruit(u, v * 0, (0.006, 1), 306) > 0.5) * (np.abs(v + 0.195) < 0.005))
        r = rect(u, v, x, -0.140, 0.017, 0.028, 0.006); c = melange(c, laiton(u, v), pas(0.002, 0, np.abs(r) - 0.004)); c = melange(c, col(20, 18, 18), pas(0.0, -0.002, r)); up = i in (1, 2, 5, 8)
        k = pas(0.002, 0, rect(u, v, x, -0.128 if up else -0.152, 0.008, 0.014, 0.004)); c = melange(c, col(214, 208, 190), k); h += 0.012 * k
    for i in range(10):
        x, y = 0.86 + (i % 5) * 0.095, 0.10 - (i // 5) * 0.11; d = np.hypot(u - x, v - y); c = melange(c, laiton(u, v), pas(0.031, 0.029, d)); h += 0.006 * pas(0.031, 0.027, d); c = melange(c, col(14, 12, 12), pas(0.023, 0.021, d))
        k = pas(0.002, 0, rect(u, v, x, y - 0.047, 0.032, 0.008)); c = melange(c, col(236, 220, 170), k)
    k = pas(0.003, 0, rect(u, v, 0.45, -0.150, 0.26, 0.050, 0.008)); c = melange(c, col(214, 62, 34), k); c = melange(c, CREME, texte(X, 'SURCHAUFFE : RÉDUIRE', 0.45, -0.150, 0.036, u, v, 'etroit', 0.05))
    k = pas(0.003, 0, rect(u, v, 1.13, -0.155, 0.24, 0.045, 0.006)); c = melange(c, CREME, k); c = melange(c, col(140, 26, 30), texte(X, 'KLAXON AVANT GARE', 1.13, -0.155, 0.030, u, v, 'etroit', 0.05))
    c = cuire(X, c, h, 1.2, 1.1, 0.08); return melange(c, col(188, 160, 116), 0.22 * pas(0.45, 0.8, fbm(u, v, 0.10, 308)))


def armoire(X):
    """Armoire électrique : porte ouverte sur les disjoncteurs de porcelaine, barres de cuivre, faisceau de câbles, consigne de danger."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; h = np.zeros(s.shape); c = email(s, t, VERT, 310)
    r = rect(s, t, L / 2, H * 0.36, L / 2 - 0.075, H * 0.285, 0.02); h -= 0.030 * pas(0.004, -0.004, r); d = r < -0.004
    c = np.where(d[..., None], ton(photo('Wood076', s, t, 0.7), col(46, 34, 28)), c)
    for i in range(5):                                                           # barres de cuivre horizontales
        y = H * 0.115 + i * 0.262; k = pas(0.012, 0.009, np.abs(t - y)) * d; c = melange(c, laiton(s, t, 1.0, 5) * np.array([1.0, 0.74, 0.60]), k); h += 0.010 * k
        for j in range(7):
            x = 0.155 + j * 0.123; q = rect(s, t, x, y + 0.115, 0.042, 0.075, 0.012); k = pas(0.003, 0, q) * d; c = melange(c, col(232, 224, 204) * (0.85 + 0.3 * fbm(s, t, 0.03, 311 + j))[..., None], k); h += 0.030 * pas(0.004, -0.010, q) * d
            on = _h(np.float64(i), np.float64(j), 5) > 0.25; k = pas(0.002, 0, rect(s, t, x, y + (0.095 if on else 0.135), 0.012, 0.022, 0.005)); c = melange(c, col(30, 26, 26) if on else col(196, 34, 26), k); h += 0.018 * k
            k = pas(0.002, 0, rect(s, t, x, y + 0.168, 0.030, 0.010)); c = melange(c, laiton(s, t), k)
    for j in range(6):                                                           # faisceau de câbles
        x = 0.115 + 0.012 * j + 0.010 * np.sin(t * 5 + j); k = pas(0.0065, 0.005, np.abs(s - x)) * (t > H * 0.10) * (t < H * 0.62); c = melange(c, [col(170, 30, 26), col(30, 60, 120), col(214, 170, 60), col(30, 30, 30), col(36, 110, 60), col(200, 190, 170)][j], k); h += 0.006 * k
    y = H * 0.80; q = np.maximum(np.abs(s - L / 2) * 1.732 + (t - y) - 0.17, -(t - y) - 0.0 + (t - y) * 2 - 0.17)                             # triangle « danger »
    tri = (t - y < 0.10) & (np.abs(s - L / 2) * 1.732 < (t - y) + 0.17); c = np.where(tri[..., None], col(236, 184, 40), c); k = tri & ((t - y > 0.082) | (np.abs(s - L / 2) * 1.732 > (t - y) + 0.14)); c = np.where(k[..., None], col(24, 22, 22), c)
    px, py = s - L / 2, t - y; z = ((np.abs(px) < 0.011) & (py > -0.075) & (py < 0.030)) | (np.hypot(px, py - 0.055) < 0.013); c = np.where((z & tri)[..., None], col(24, 22, 22), c)
    c = melange(c, CREME, texte(X, 'DANGER DE MORT', L / 2, -(y + 0.145), 0.045, s, -t, 'etroit', 0.08))
    e = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t)); k, r2 = ecailles(s, t, np.maximum(pas(0.06, 0, e), pas(0.05, 0, np.abs(r))), 0.60, 312, 0.09); c = melange(c, col(178, 166, 140), k); c = melange(c, rouille(s, t), r2)
    return cuire(X, c, h, 1.2, 1.0, 0.06)


def paroi_cabine(X):
    """Cabine : laque crème en haut, émail brun-rouge en bas, baguette de laiton, couvre-joints vissés, câbles agrafés."""
    ax = X.get('axe', 'x'); x, v = X['P'][..., 0] if ax == 'x' else X['P'][..., 2], X['P'][..., 1]; h = np.zeros(x.shape)
    c = np.where((v > 2.0)[..., None], laque(x, v, 320), email(x, v, col(112, 40, 30), 325))
    k = pas(0.019, 0.016, np.abs(v - 2.0)); c = melange(c, laiton(x, v), k); h += k * 0.008 * np.sqrt(np.clip(1 - ((v - 2.0) / 0.019) ** 2, 0, 1))
    d = np.abs((x + 0.3) % 0.85 - 0.425); d = 0.425 - d; k = pas(0.030, 0.026, d); h += 0.005 * k
    z = ((v / 0.22) % 1 - 0.5) * 0.22; q = np.hypot(d, z); kk = pas(0.012, 0.010, q); c = melange(c, laiton(x, v, 0.9), kk); h += 0.005 * kk
    if ax == 'x':
        for i, co in enumerate((col(34, 32, 32), col(150, 34, 28))):              # deux câbles sous la corniche
            k = pas(0.012, 0.009, np.abs(v - 3.98 - 0.032 * i - 0.010 * np.sin(x * 7 + i))); c = melange(c, co, k); h += 0.010 * k
        a = np.abs(((x / 0.36) % 1) - 0.5) * 0.36; k = pas(0.012, 0.010, a) * pas(0.045, 0.042, np.abs(v - 3.995)); c = melange(c, laiton(x, v), k); h += 0.012 * k
    k, r2 = ecailles(x, v, np.maximum(0.95 * pas(1.34, 1.12, v), 0.88 * pas(0.05, 0.02, np.abs(v - 1.96))), 0.60, 322, 0.10); c = melange(c, col(186, 170, 142), k); c = melange(c, rouille(x, v), r2)
    c = cuire(X, c, h, 1.1, 1.0, 0.05); c = melange(c, col(96, 74, 50), 0.40 * pas(1.45, 1.12, v) * fbm(x, v, 0.12, 321))
    s = pas(0.55, 0.80, bruit(x, v * 0, (0.05, 1), 323)) * pas(3.9, 2.4, v) * (v > 2.03); return melange(c, c * np.array([0.72, 0.60, 0.44]), 0.40 * s * fbm(x, v, (0.03, 0.7), 324))


def sol_cabine(X):
    """Tôle larmée usée jusqu'au brillant devant la porte, caillebotis de bois sous le conducteur."""
    x, z = X['P'][..., 0], X['P'][..., 2]; h = np.zeros(x.shape); c = ton(matiere('DiamondPlate008D', x, z, 0.8, 1.6), col(104, 88, 72))
    c = c * (0.70 + 0.55 * fbm(x, z, 0.35, 330))[..., None]; us = np.exp(-(z / 0.42) ** 2) * pas(10.4, 8.6, x); c = melange(c, c * 1.5 + 0.05, 0.6 * us * fbm(x, z, 0.12, 331))
    r = rect(x, z, 9.95, -0.80, 0.42, 0.62); k = r < 0; la = ((z + 0.80) / 0.104) % 1
    b = bois_verni(x, z, col(168, 116, 64), 0.8, False, 0.9, 0.0); j = (la > 0.80); c = np.where(k[..., None], np.where(j[..., None], col(24, 18, 14), b), c); h = np.where(k & ~j, 0.022, h)
    c = np.where((k & (np.abs(np.abs(x - 9.95) - 0.34) < 0.03) & ~j)[..., None], b * 0.86, c); c = cuire(X, c, h, 1.1, 1.1)
    return melange(c, col(120, 92, 62), 0.40 * pas(0.45, 0.8, fbm(x, z, 0.2, 332)) * ~k)


def persienne(X):
    """Grille de prise d'air : lames inclinées en relief dans un cadre vissé, poussière et gras."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; e = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t)); k = (t / 0.075) % 1; h = 0.028 * (k ** 0.8)
    c = email(s, t, X.get('teinte', col(150, 138, 112)), 340); c = c * (0.18 + 1.0 * pas(0.06, 0.55, k))[..., None]
    for x in (0.33, 0.66): q = pas(0.016, 0.013, np.abs(s - x * L)); h = h * (1 - q) + 0.034 * q; c = melange(c, email(s, t, col(120, 110, 92), 341), q)
    ca = e < 0.055; c = np.where(ca[..., None], email(s, t, X.get('cadre', BORDEAUX), 342), c); h = np.where(ca, 0.040, h)
    q, m = boulons(s, t, (0.028, L / 2, L - 0.028), (0.028, H / 2, H - 0.028), 0.012, 0.006); h += q; c = cuire(X, c, h, 1.1, 1.0)
    c = melange(c, col(52, 44, 36), 0.55 * pas(0.45, 0.8, fbm(s, t, (0.05, 0.5), 343)) * ~ca); return melange(c, rouille(s, t), 0.8 * ecailles(s, t, pas(0.09, 0.03, np.abs(e - 0.055)) * 0.9, 0.62, 344)[0])


def flanc_loco(X):
    """Travée de la locomotive (1,8 bloc) : mêmes tôles rivetées que les voitures."""
    u, v = X['P'][..., 0] - X['cx'], X['P'][..., 1]; f = [(-0.675, 0.675, 2.12, 3.22)] if X.get('grille', True) else [(-0.4, 0.4, 2.32, 3.12)]
    return carrosserie(X, u, v, (-0.9, 0.9), f, (), X.get('roues', ()), 401)


def cuir(X):
    """Cuir brun patiné : grain, plis, coutures, une déchirure qui montre la bourre."""
    s, t = X['s'], X['t']
    c = np.zeros(s.shape + (3,)) + col(116, 74, 48)
    c = c * (1 + (fbm(s, t, 0.018, 350, 2) - 0.5) * 0.24 + (fbm(s, t, 0.25, 351) - 0.5) * 0.45)[..., None]
    k = pas(0.735, 0.75, fbm(s, t, 0.20, 352, 5)); return melange(c, col(176, 150, 104) * (1 + (fbm(s, t, 0.03, 353) - 0.5) * 0.5)[..., None], k)


def mains(X):
    """Traces de mains ensanglantées (fond percé), doigts qui ont glissé."""
    s, t = X['s'], X['t']; r = np.random.default_rng(X.get('graine', 1)); k = np.zeros(s.shape)
    for _ in range(3):
        x, y, a, sg = r.uniform(0.14, X['larg'] - 0.14), r.uniform(0.14, X['haut'] - 0.24), r.uniform(-0.5, 0.5), r.choice((-1, 1))
        u, v = (s - x) * np.cos(a) + (t - y) * np.sin(a), -(s - x) * np.sin(a) + (t - y) * np.cos(a); u = u * sg
        k = np.maximum(k, 1.1 - np.hypot(u / 0.042, v / 0.048))
        for i, (dx, l) in enumerate(((-0.036, 0.072), (-0.012, 0.086), (0.012, 0.082), (0.035, 0.062))):
            w = np.clip(-v - 0.030, 0, l); k = np.maximum(k, 1.15 - np.hypot(u - dx - dx * 0.35 * w / l, v + 0.030 + w) / 0.0115)
        w = np.clip(u - 0.03, 0, 0.055); k = np.maximum(k, 1.15 - np.hypot(u - 0.03 - w, v + 0.005 + w * 0.6) / 0.0125)
        l = r.uniform(0.04, 0.16); w = np.clip(v - 0.02, 0, l); k = np.maximum(k, 0.95 - np.abs(u) / 0.032 - 0.6 * w / l - 3 * np.abs(v - 0.02 - w) / 0.03)
    n = fbm(s, t, 0.05, 360, 3); c = melange(np.zeros(s.shape + (3,)) + col(96, 16, 14), col(60, 9, 9), pas(0.4, 0.9, k * n * 1.6))
    return np.concatenate([c, (k + (n - 0.5) * 0.7 > 0.18).astype(float)[..., None]], 2)


def ventilateur(X):
    u, v = X['s'] - 0.6, X['t'] - 0.6; r, a = np.hypot(u, v), np.arctan2(v, u)
    c = np.zeros(u.shape + (3,)) + col(26, 26, 27)
    k = ((a + r * 1.2) / (2 * np.pi) * 7) % 1
    c = np.where(((k < 0.55) & (r > 0.12))[..., None], col(86, 86, 84) * (0.55 + 0.7 * k)[..., None], c)
    c = np.where((r < 0.13)[..., None], col(104, 102, 98), c)
    g = np.maximum(ligne((r % 0.085) - 0.0425, 0, 0.006, 0.005), ligne(np.minimum(np.abs(u), np.abs(v)), 0, 0.008, 0.005))
    return melange(c, col(134, 134, 130), g)


def porte_loco(X):
    """Porte de cabine de la locomotive, glace peinte avec son reflet."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; v = 3.87 - t; b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t))
    c = carrosserie(X, s, v, (), [(L / 2 - 0.21, L / 2 + 0.21, 2.46, 3.26)], [(0.03, L - 0.03, 1.15, 3.84)], (), 420); h = np.zeros(s.shape); r = rect(s, v, L / 2, 2.86, 0.21, 0.40, 0.06)
    k = (s * 1.3 + v * 0.6) % 1.1; g = np.zeros(s.shape + (3,)) + col(26, 38, 46); g = g * (1 + 2.2 * pas(0.30, 0.50, k) * (1 - pas(0.62, 0.75, k)))[..., None]; c = melange(c, g, pas(0.003, 0, r))
    c = melange(c, col(178, 182, 182), pas(0.018, 0.015, np.abs(r - 0.018))); h += 0.014 * np.sqrt(np.clip(1 - ((r - 0.018) / 0.02) ** 2, 0, 1)); q = rect(s, v, L / 2, 1.62, L / 2 - 0.13, 0.28, 0.04); h -= 0.010 * pas(0.010, -0.010, q)
    return melange(cuire(X, c, h, 1.1, 1.0), col(26, 26, 28), 1 - pas(0.022, 0.027, b))


def cuir_cousu(X):
    """Cuir du fauteuil : capitons verticaux, passepoil, têtière séparée, dos lisse, une déchirure."""
    s, t, L = X['s'], X['t'], X['larg']
    c = cuir(X)
    e = X['larg_capiton']; p = np.abs(((s - L / 2) % e) - e / 2) / (e / 2); dedans = np.minimum(s, L - s) > 0.045
    creux = 0.80 + 0.26 * np.sqrt(np.clip(1 - (1 - p) ** 2.2, 0, 1))
    dv = X.get('dos', 9); devant = t < dv
    c = np.where((dedans & devant)[..., None], c * creux[..., None], c)
    c = c * (1 - 0.45 * ligne(np.minimum(s, L - s), 0.045, 0.003, 0.008))[..., None]
    c = melange(c, c * 1.35, ligne(np.minimum(s, L - s), 0.032, 0.006, 0.004))
    if 'tete' in X:
        a, b = X['tete']
        c = c * (1 - 0.6 * ligne(t, a, 0.004, 0.010))[..., None]
        c = np.where((devant & (t > a) & dedans)[..., None], cuir(X) * (0.94 + 0.12 * np.sin(np.clip((t - a) / (b - a), 0, 1) * np.pi))[..., None], c)
        c = melange(c, c * 1.3 + 0.03, 0.4 * np.exp(-((t - (a + b) / 2) / 0.12) ** 2) * (np.abs(s - L / 2) < 0.18))
        c = c * (1 - 0.4 * ligne(t, dv, 0.004, 0.012))[..., None]
    return c


PER = [None]


def bois_verni(u, v, teinte=ACAJOU, metres=0.9, tourne=False, relief=0.5, vernis=0.10):
    """Bois sombre verni : veine de photo reteinte, relief léger, satiné."""
    c = matiere('Wood076', u, v, metres, relief, 0.8, tourne)
    c = ton(c, teinte); g = grain('Wood060', u, v, 1.1, 0.35, tourne, 1.0)
    c = c * np.clip(g, 0.6, 1.4)[..., None] * (1 + (fbm(u, v, (0.10, 0.55) if tourne else (0.55, 0.10), 101) - 0.5) * 0.34)[..., None]
    return c + vernis * 0.25 * np.array([1.0, 0.86, 0.66])


def laiton(u, v, sombre=1.0, g=0):
    """Laiton patiné : éclat, rayures, vert-de-gris léger dans les creux."""
    c = ton(photo('Metal009', u, v, 0.5), col(206, 150, 62)) * sombre
    c = c * (0.86 + 0.34 * fbm(u, v, (0.35, 0.05), 201 + g))[..., None]
    return melange(c, col(96, 78, 40), 0.45 * pas(0.55, 0.85, fbm(u, v, 0.12, 202 + g)))


def ecailles(u, v, zone, seuil=0.60, g=60, taille=0.13):
    """Où la peinture est partie : (peinture partie, rouille au cœur), 0..1 ; seulement là où zone > 0 (arêtes, chocs)."""
    n = fbm(u, v, taille, g, 5) * 0.8 + 0.2 * bruit(u, v, taille / 9, g + 9) + (zone - 1) * 0.5
    return pas(seuil, seuil + 0.012, n), pas(seuil + 0.05, seuil + 0.085, n)


def carrosserie(X, u, v, coutures=(), fen=(), portes=(), roues=(), g=1, bas=0.72):
    """Tôle peinte et rivetée : couleurs de la livrée, plaques et rivets en relief, coulures, boue qui monte du bas, éclats aux arêtes."""
    h = np.zeros(u.shape)
    creme0, creme1 = X.get('creme', (BANDE0, BANDE1))
    if np.ndim(creme1) == 0: creme1 = np.zeros(u.shape) + creme1
    if np.ndim(creme0) == 0: creme0 = np.zeros(u.shape) + creme0
    c = np.zeros(u.shape + (3,)) + BORDEAUX
    c = melange(c, CREME, pas(0, 0.006, v - creme0) * (1 - pas(0, 0.006, v - creme1)))
    c = melange(c, NOIR, 1 - pas(1.035, 1.040, v))
    c = c * peau_laque(u, v, g)[..., None]
    for y in (creme0 - 0.085, creme1 + 0.085):                                     # filets en relief
        c = melange(c, FILET * (1 + (fbm(u, v, 0.2, g + 6) - 0.5) * 0.3)[..., None], pas(0.024, 0.019, np.abs(v - y))); h += 0.007 * np.sqrt(np.clip(1 - ((v - y) / 0.024) ** 2, 0, 1))
    h += 0.006 * pas(1.050, 1.040, v)
    h += 0.0045 * fbm(u, v, (0.9, 0.7), g + 7, 2)                                  # tôle qui gondole : reflet vivant
    for x in coutures:                                                            # couvre-joints et leurs deux rangs de rivets
        d = np.abs(u - x); h += 0.0040 * pas(0.046, 0.041, d)
        for q in (-0.026, 0.026):
            z = ((v / 0.095) % 1 - 0.5) * 0.095; r = np.hypot(u - x - q, z) / 0.0130
            h = np.where(r < 1.4, np.maximum(h, 0.0040 + 0.008 * np.sqrt(np.clip(1 - r ** 2, 0, 1))), h)
    for y in (1.078, YHAUT - 0.055):                                               # rivets du longeron et de la gouttière
        z = ((u / 0.10) % 1 - 0.5) * 0.10; r = np.hypot(z, v - y) / 0.0125; h = np.maximum(h, 0.008 * np.sqrt(np.clip(1 - r ** 2, 0, 1)))
    # éclats aux arêtes seulement : bas de caisse, portes, coins bas des fenêtres, pied des couvre-joints
    zone = 0.97 * pas(1.12, 0.74, v)
    for x0, x1, y0, y1 in portes: zone = np.maximum(zone, pas(0.07, 0.0, np.abs(rect(u, v, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2))) * 0.93)
    for x0, x1, y0, y1 in fen:
        for x in (x0, x1): zone = np.maximum(zone, 0.95 * pas(0.17, 0.06, np.hypot(u - x, v - y0 + 0.02)))
    for x in coutures: zone = np.maximum(zone, pas(0.07, 0.03, np.abs(u - x)) * pas(1.9, 1.1, v) * 0.90)
    k, r2 = ecailles(u, v, zone * (0.55 + 0.45 * USURE), 0.61, g + 60, 0.10); k, r2 = k * USURE ** 0.5, r2 * USURE ** 0.5
    c = melange(c, col(176, 160, 138) * (1 + (fbm(u, v, 0.03, g + 61, 2) - 0.5) * 0.3)[..., None], k); c = melange(c, rouille(u, v), r2); h -= 0.0016 * k
    c = cuire(X, c, h, 1.0, 1.0)
    # reflet doux du ciel en haut des bandes, sol sombre dans le bas
    c = c * (1 + 0.16 * np.exp(-((v - 3.28) / 0.20) ** 2) + 0.30 * np.exp(-((v - 4.12) / 0.11) ** 2) + 0.16 * np.exp(-((v - 1.74) / 0.10) ** 2) - 0.09 * np.exp(-((v - 2.25) / 0.25) ** 2))[..., None]
    s = np.zeros(u.shape); f1 = bruit(u, u * 0, (0.06, 1), g + 21); f2 = fbm(u, u * 0, (0.030, 1), g + 22, 2)       # coulures sous les baies et la gouttière
    for x0, x1, y0, y1 in fen:
        d = pas(x0 - 0.02, x0 + 0.06, u) * (1 - pas(x1 - 0.06, x1 + 0.02, u)); cn = np.maximum(np.exp(-((u - x0 - 0.03) / 0.045) ** 2), np.exp(-((u - x1 + 0.03) / 0.045) ** 2))
        l = 0.12 + 0.45 * f1 + 0.65 * cn; s = np.maximum(s, d * np.where(v < y0 - 0.05, np.clip(1 - (y0 - 0.05 - v) / l, 0, 1), 0) ** 0.8 * (0.10 + 0.40 * pas(0.35, 0.75, f2) + 0.55 * cn))
    l = 0.20 + 0.8 * f1; s = np.maximum(s, np.where(v < YHAUT - 0.05, np.clip(1 - (YHAUT - 0.05 - v) / l, 0, 1), 0) * (0.05 + 0.40 * pas(0.45, 0.8, f2)))
    c = melange(c, c * np.array([0.44, 0.37, 0.30]), np.clip(s, 0, 0.80) * USURE)
    rr = np.zeros(u.shape)                                                        # quelques larmes de rouille sous les rivets
    for x in coutures:
        for q in (-0.026, 0.026):
            i = np.floor(v / 0.095); a = _h(i * 0 + round((x + q) * 100), i + 1, g + 23) > 0.86; dv = 1 - ((v / 0.095) % 1)
            rr = np.maximum(rr, a * np.exp(-((u - x - q) / 0.007) ** 2) * pas(0.45, 0.60, dv) * (1.0 - 0.4 * dv))
    c = melange(c, col(132, 60, 26), np.clip(rr, 0, 0.6) * USURE)
    k, cb = boue(u, v, bas, 0.40 + sum(0.55 * np.exp(-((u - x) / 0.9) ** 2) for x in roues), g)
    return melange(c, cb, k * (0.35 + 0.65 * USURE))


YHAUT = 4.35


def flanc_travee(X):
    """Une travée de deux blocs du flanc, fenêtre au milieu (l'image sert à toutes les travées)."""
    u, v = X['P'][..., 0] - X['cx'], X['P'][..., 1]
    return carrosserie(X, u, v, (-1.0, 1.0), [(-0.7, 0.7, 2.07, 3.37)], (), X.get('roues', ()), X.get('g', 1))


def flanc_bout(X):
    """Bout de caisse, de la dernière travée (x0) au coin : porte, petites glaces, roues dessous."""
    u, v = np.abs(X['P'][..., 0]) - X.get('x0', 7.0), X['P'][..., 1]; p = X.get('porte', (1.7, 3.5))
    return carrosserie(X, u, v, X.get('coutures', (0.0, 1.35, 3.80)), X.get('fen', ()), [(p[0], p[1], 1.12, 3.87)], X.get('roues', (1.0,)), 5)


def lettrage(mots, couleur=FILET, ombre=True):
    """Lettres peintes au pochoir ombré, un peu mangées (fond percé) : mots = [(texte, x, y, hauteur, police, espace)] en mètres depuis le coin."""
    def m(X):
        s, t = X['s'], X['t']; k, o = np.zeros(s.shape), np.zeros(s.shape)
        for mot, x, y, h, p, e in mots:
            k = np.maximum(k, texte(X, mot, x, -y, h, s, -t, p, e))
            if ombre: o = np.maximum(o, texte(X, mot, x + h * 0.06, -y - h * 0.06, h, s, -t, p, e))
        c = np.zeros(s.shape + (3,)) + np.asarray(couleur) * (1 + (fbm(s, t, 0.12, 190) - 0.5) * 0.30)[..., None]
        c = c * (1 + 0.20 * pas(0.5, -0.5, (t - X['haut'] / 2) / (X['haut'] / 2)))[..., None]
        c = melange(np.zeros_like(c) + col(44, 8, 10), c, pas(0.35, 0.65, k)); us = ecailles(s, t, np.ones(s.shape) * 0.78, 0.60, 191, 0.10)[0]
        return np.concatenate([c, (np.maximum(k, o) * (1 - us) > 0.45).astype(float)[..., None]], 2)
    return m


def laque(u, v, g=110):
    """Laque crème vieillie : jaunie, griffures fines, craquelures rares."""
    c = np.zeros(u.shape + (3,)) + col(241, 221, 172); c = c * peau_laque(u, v, g, 0.5)[..., None]
    c = melange(c, c * np.array([0.93, 0.84, 0.64]), 0.55 * fbm(u, v, 0.7, g + 2))
    cr = np.abs(fbm(u, v, 0.14, g + 3, 4) - 0.5); return melange(c, c * 0.74, pas(0.0045, 0.0, cr) * pas(0.58, 0.70, fbm(u, v, 0.6, g + 4)))


def moulure(r, prof=0.013):
    """Panneau à moulure : r = distance au bord du panneau (négatif dedans) ; rainure, quart-de-rond, champ relevé."""
    h = -prof * pas(0.004, -0.004, r) + 0.010 * np.sqrt(np.clip(1 - ((r + 0.014) / 0.012) ** 2, 0, 1)) * (r < 0.0)
    return h + prof * 0.8 * pas(-0.045, -0.085, r)


def strie(X):
    """Tôle larmée des marchepieds, usée au milieu."""
    u, v = X['s'], X['t']; c = ton(matiere('DiamondPlate008D', u, v, 1.0, 1.6), col(104, 100, 96)); c = c * (0.7 + 0.6 * fbm(u, v, 0.3, 501))[..., None]
    return melange(c, col(126, 100, 70), 0.55 * pas(0.45, 0.75, fbm(u, v, 0.2, 502)))


def peau_laque(u, v, g=0, force=1.0):
    """Vieille laque, propre : grain très fin, longues griffures, plages un peu plus mates. Autour de 1."""
    f = 1 + (fbm(u, v, 0.03, 700 + g, 2) - 0.5) * 0.045 + (fbm(u, v, (0.012, 0.35), 701 + g, 3) - 0.5) * 0.10 + (fbm(u, v, 1.2, 702 + g, 3) - 0.5) * 0.14
    r = photo('Scratches003', u, v, 1.0); return f * (1 + force * 0.28 * (np.clip(r.mean(2) * 2.2, 0, 1)) * pas(0.45, 0.62, fbm(u, v, 0.45, 703 + g)))


def boue(u, v, bas, haut, g):
    """Boue de voie : voile dense en bas, qui se défait en gouttelettes vers le haut. (masque, couleur)"""
    b = np.clip(1 - (v - bas) / np.maximum(haut, 0.1), 0, 1); n = fbm(u, v, (0.16, 0.26), g + 32, 5)
    voile = pas(0.98, 0.10, 1 - b ** 1.2 + (0.5 - n) * 0.55) * 0.90
    # gouttes : petits ronds étirés, de plus en plus rares en montant
    gx, gy = u / 0.030, v / 0.034; ix, iy = np.floor(gx), np.floor(gy); ox, oy, on, ot = _h(ix, iy, g + 1), _h(ix, iy, g + 2), _h(ix, iy, g + 3), _h(ix, iy, g + 4)
    d = np.hypot(gx - ix - 0.25 - 0.5 * ox, (gy - iy - 0.25 - 0.5 * oy) * 0.75) / (0.10 + 0.22 * ot); gou = pas(1.0, 0.7, d) * (on < b ** 1.6 * 0.75)
    c = col(148, 116, 78) * (0.72 + 0.50 * fbm(u, v, 0.035, g + 31, 3))[..., None]; return np.clip(np.maximum(voile, gou * 0.75), 0, 0.92), c


def roue(X):
    """Roue pleine vue de face (centre au milieu de l'îlot) : bandage poli, voile gris de frein, moyeu gras, craie."""
    x, y = X['s'] - 0.5, 0.5 - X['t']; r, a = np.hypot(x, y), np.arctan2(y, x)
    c = ton(matiere('Metal024', x, y, 0.55, 1.2), col(112, 98, 86)); c = c * (0.70 + 0.55 * fbm(x, y, 0.09, 519, 4))[..., None]
    c = melange(c, rouille(x, y), 0.60 * pas(0.56, 0.74, fbm(x, y, 0.13, 520, 4)) * (r > 0.12))
    g = fbm(np.cos(a) * 0.5, np.sin(a) * 0.5, 0.055, 521, 2); c = melange(c, col(32, 27, 24), np.clip(pas(0.36, 0.10, r) * pas(0.35, 0.62, g) * 0.92 + pas(0.15, 0.11, r), 0, 0.95))      # graisse centrifugée
    h = 0.020 * pas(0.130, 0.115, r) - 0.014 * pas(0.365, 0.335, r) * pas(0.10, 0.14, r) + 0.010 * pas(0.385, 0.395, r)
    for i in range(6): q = i * np.pi / 3; h += 0.012 * pas(0.016, 0.012, np.hypot(x - 0.085 * np.cos(q), y - 0.085 * np.sin(q)))
    k = pas(0.420, 0.427, r); po = ton(photo('Metal009', a * 0.4, r, 0.4), col(168, 164, 158)) * (0.75 + 0.45 * np.cos(a * 2 - 1.4) ** 2)[..., None]; c = melange(c, po, k)
    c = melange(c, col(230, 226, 214), 0.75 * (np.abs(x - 0.20) < 0.055) * (np.abs(y - 0.13 - 0.02 * np.sin(x * 90)) < 0.005) + 0.75 * (np.abs(x - 0.20 - (y - 0.13) * 0.3) < 0.005) * (np.abs(y - 0.13) < 0.05))
    return cuire(X, c, h, 1.2, 1.0)


def cadre_alu(X):
    """Cadre d'aluminium embouti, de l'arête extérieure (haut de la zone) au joint noir (bas)."""
    s, t = X['s'], X['t'] / X['haut']; c = ton(photo('Metal009', s, X['t'], 0.5), col(186, 190, 192)) * (0.92 + 0.30 * np.sin(np.clip(t / 0.80, 0, 1) * np.pi) - 0.22 * t)[..., None]
    c = melange(c, col(66, 64, 62), 0.6 * pas(0.10, 0.0, t)); return melange(c, col(28, 28, 30), pas(0.80, 0.86, t))


def cadre_bois(X):
    """Encadrement d'acajou mouluré autour des glaces, de dehors (haut de la zone) vers la vitre (bas)."""
    s, t = X['s'], X['t'] / X['haut']; c = bois_verni(s, X['t'], ACAJOU * 1.05)
    c = c * (0.80 + 0.55 * np.exp(-((t - 0.30) / 0.14) ** 2) + 0.22 * np.exp(-((t - 0.66) / 0.10) ** 2) - 0.35 * np.exp(-((t - 0.50) / 0.05) ** 2))[..., None]
    c = c * (1 - 0.5 * pas(0.08, 0.0, t))[..., None]; return melange(c, laiton(s, X['t']), pas(0.82, 0.86, t))


VERT = col(20, 78, 58)


def email(u, v, teinte, g=600):
    """Émail de machine : couleur franche, griffures, plages mates."""
    return (np.zeros(u.shape + (3,)) + np.asarray(teinte)) * peau_laque(u, v, g, 1.0)[..., None]


def affiche(ville, slogan, genre):
    """Affiche de tourisme lithographiée (dessin à nous) : aplats, soleil, le train au premier plan."""
    def m(X):
        L, H = X['larg'], X['haut']; s, t = X['s'] / L, X['t'] / H; c = np.zeros(s.shape + (3,))
        haut, bas = (col(236, 150, 70), col(250, 214, 140)) if genre == 'lac' else (col(38, 120, 150), col(214, 226, 190))
        c = melange(np.zeros_like(c) + haut, np.zeros_like(c) + bas, pas(0.0, 0.52, t)); d = np.hypot((s - 0.68) * L / H, t - 0.27)
        c = melange(c, col(252, 236, 188), pas(0.092, 0.089, d))
        r = np.random.default_rng(5 if genre == 'lac' else 9)
        for i, (y, co) in enumerate(((0.44, col(150, 92, 104)), (0.50, col(96, 66, 96)), (0.56, col(42, 58, 84))) if genre == 'lac' else ((0.42, col(110, 156, 150)), (0.52, col(52, 104, 96)), (0.60, col(24, 66, 58)))):
            p = r.uniform(0, 6, 4); l = y + sum(0.055 / (q + 1) * np.sin(s * (4.0 + 5.1 * q) + p[q]) for q in range(4)) - (0.10 * np.maximum(0, 1 - np.abs(s - 0.32) * 4) if i == 0 else 0)
            c = melange(c, co, pas(l - 0.002, l + 0.002, t)); 
            if i == 0: c = melange(c, col(246, 238, 226), pas(l - 0.002, l + 0.002, t) * pas(l + 0.045, l + 0.035, t + 0.02 * np.sin(s * 60)) * (np.abs(s - 0.32) < 0.13))
        eau = pas(0.638, 0.642, t); c = melange(c, melange(np.zeros_like(c) + col(228, 138, 76), np.zeros_like(c) + col(36, 62, 96), pas(0.64, 0.80, t)) if genre == 'lac' else np.zeros_like(c) + col(30, 110, 132), eau)
        c = melange(c, col(252, 226, 164), eau * (np.abs(s - 0.68) < 0.10 + 0.05 * np.sin(t * 90)) * (np.sin(t * 260) > 0.2) * 0.8)
        y = 0.80 - 0.10 * s; c = melange(c, col(30, 26, 30), pas(y + 0.052, y + 0.055, t)); k = pas(y - 0.030, y - 0.028, t) * (1 - pas(y + 0.036, y + 0.038, t)) * (s < 0.80)                  # le train
        c = melange(c, BORDEAUX * 1.15, k); c = melange(c, CREME, k * pas(y - 0.014, y - 0.012, t) * (1 - pas(y + 0.010, y + 0.012, t))); c = melange(c, col(40, 44, 60), k * (np.abs(t - y + 0.001) < 0.008) * (((s * 14) % 1) < 0.62) * (s < 0.70))
        c = melange(c, CREME, pas(0.868, 0.870, t)); u, v = X['s'], -X['t']
        c = melange(c, col(140, 26, 30), texte(X, ville, L / 2, -H * 0.915, H * 0.052, u, v, 'etroit', 0.14)); c = melange(c, col(60, 40, 40), texte(X, slogan, L / 2, -H * 0.965, H * 0.022, u, v, 'gras', 0.04))
        c = melange(c, CREME, texte(X, 'HERALI TRAIN', L / 2, -H * 0.055, H * 0.036, u, v, 'etroit', 0.30) * 0.95)
        b = np.minimum(np.minimum(X['s'], L - X['s']), np.minimum(X['t'], H - X['t'])); c = np.where((b < 0.018)[..., None], CREME, c)
        c = c * (1 + (fbm(X['s'], X['t'], 0.02, 800, 2) - 0.5) * 0.10)[..., None]
        for q in (0.33, 0.66): c = c * (1 - 0.16 * np.exp(-((t - q) / 0.004) ** 2) + 0.10 * np.exp(-((t - q - 0.008) / 0.004) ** 2))[..., None]
        return melange(c, c * np.array([0.80, 0.66, 0.44]), 0.55 * pas(0.10, 0.0, b) * fbm(X['s'], X['t'], 0.10, 801) + 0.18)
    return m


def cadran_rond(X):
    """Cadran éclairé par derrière (îlot carré) : aiguille, graduations, halo chaud."""
    r = X['larg'] / 2; u, v = X['s'] - r, r - X['t']; c = np.zeros(u.shape + (3,)) + col(30, 26, 22)
    c = cadran(c, X, u, v, 0, 0, r * 0.86, X['maxi'], X['unite'], X['aig'], X.get('zone')); d = np.hypot(u, v) / r
    return c * np.array([1.0, 0.86, 0.60]) * (0.78 + 0.42 * np.exp(-((d - 0.72) / 0.20) ** 2) + 0.10)[..., None]


def carnet(X):
    """Carnet de bord ouvert : colonnes, écriture serrée, la dernière ligne s'arrête au milieu."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; c = np.zeros(s.shape + (3,)) + col(240, 226, 188); u = np.abs(s - L / 2)
    c = c * (0.70 + 0.32 * pas(0.0, 0.035, u))[..., None]; l = (t / 0.0165) % 1; c = melange(c, col(120, 150, 176), pas(0.10, 0.04, l) * 0.5); g = s < L / 2
    for x in (0.035, 0.075): c = melange(c, col(190, 70, 60), pas(0.0016, 0.0008, np.abs((s % (L / 2)) - x)) * 0.6)
    i = np.floor(t / 0.0165); ecrit = (l > 0.30) & (l < 0.80) & (t > 0.045) & (np.where(g, 1, (i < 9) & ~((i == 8) & (s > L * 0.72)))) & ((s % (L / 2)) > 0.012) & ((s % (L / 2)) < L / 2 - 0.018)
    w = bruit(s, i * 7.3, (0.006, 1), 340) + 0.35 * bruit(s, i * 3.1, (0.022, 1), 341); c = melange(c, col(34, 38, 74), ecrit * pas(0.62, 0.74, w) * 0.85)
    c = melange(c, col(120, 16, 14), 0.85 * pas(0.60, 0.66, fbm(s, t, 0.07, 342, 4)) * pas(L * 0.55, L * 0.95, s)); return c


def tasse(X):
    s, t = X['s'], X['t'] / X['haut']; c = np.zeros(s.shape + (3,)) + col(238, 232, 214); c = c * (0.80 + 0.30 * np.cos(s * 40) ** 2)[..., None]; c = np.where((t < 0.10)[..., None], col(30, 60, 120), c)
    return melange(c, col(40, 34, 32), pas(0.70, 0.74, fbm(s, t * 0.1, 0.03, 350)))
