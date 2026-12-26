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


BORDEAUX, CREME, FILET, NOIR = col(112, 24, 28), col(226, 209, 168), col(196, 160, 84), col(30, 30, 32)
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
    """Bruit doux de 0 à 1 (taille : un nombre ou deux, en mètres)."""
    tu, tv = (taille if isinstance(taille, tuple) else (taille, taille))
    x, y = u / tu + 1000, v / tv + 1000
    xi, yi = np.floor(x), np.floor(y); fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = _h(xi, yi, g), _h(xi + 1, yi, g), _h(xi, yi + 1, g), _h(xi + 1, yi + 1, g)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(u, v, taille, g=0, n=4):
    s, p, t = 0, 1.0, 0
    tu, tv = (taille if isinstance(taille, tuple) else (taille, taille))
    for i in range(n):
        s = s + bruit(u, v, (tu / 2 ** i, tv / 2 ** i), g + 17 * i) * p; t += p; p *= 0.5
    return s / t


def photo(nom, u, v, metres, tourne=False):
    """Couleur d'une photo de matière tendue sur `metres` blocs."""
    if nom not in _PH:
        f = [p for d in MATIERES for p in glob.glob(os.path.join(d, nom, '*Color.jpg'))]
        if not f: raise FileNotFoundError('matière %s absente : dossiers dans la variable MATIERES' % nom)
        _PH[nom] = np.asarray(Image.open(f[0]).convert('RGB').resize((512, 512), Image.LANCZOS), np.float32) / 255
    a = _PH[nom]
    if tourne: u, v = v, u
    x, y = (u / metres % 1) * 512 - 0.5, (v / metres % 1) * 512 - 0.5
    # réduit si l'îlot est moins fin que la photo (sinon des points au hasard)
    return np.stack([ndimage.map_coordinates(a[..., c], [y, x], order=1, mode='wrap') for c in range(3)], 2)


def grain(nom, u, v, metres, force=1.0, tourne=False, flou=0):
    """Relief d'une photo, sans sa couleur : autour de 1."""
    p = photo(nom, u, v, metres, tourne).mean(2)
    m = _PH[nom].mean()
    if flou: p = ndimage.gaussian_filter(p, flou)
    return 1 + (p / m - 1) * force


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
    p = photo('Rust009', u, v, 1.1)
    return p * np.array([0.58, 0.60, 0.68])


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
        c = melange(c, c * np.array([0.50, 0.46, 0.42]), np.clip(s * force, 0, 0.85))
    if bas is not None:
        k = (1 - pas(bas[0], bas[1], v)) * (0.30 + 0.55 * fbm(u, v, (0.7, 0.35), g + 3))
        c = melange(c, col(104, 92, 74) * (0.85 + 0.3 * fbm(u, v, 0.06, g + 4, 2))[..., None], np.clip(k * force, 0, 0.75))
    return c


def eclats(X, c, u, v, zone, seuil=0.62, g=60):
    """Peinture partie (zone 0..1) : apprêt gris clair au bord, rouille au cœur."""
    n = fbm(u, v, 0.16, g, 4) + (zone - 1) * 0.5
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
    x, z = X['P'][..., 0], X['t']
    c = np.zeros(x.shape + (3,)) + TOIT
    c = c * grain('CorrugatedSteel005', x, z, 2.2, 0.5)[..., None]
    c = c * (1 + (fbm(x, z, (0.25, 1.6), 9) - 0.5) * 0.35)[..., None]
    for q in np.arange(-10.35, 11, 1.15):                                         # joints agrafés
        d = x - q
        c = c * (1 - 0.35 * ligne(d, 0.03, 0.012, 0.012) + 0.28 * ligne(d, -0.012, 0.014, 0.010))[..., None]
    c = melange(c, rouille(x, z), pas(0.70, 0.80, fbm(x, z, 0.55, 12, 5)) * 0.65)
    c = melange(c, col(70, 66, 58), 0.45 * pas(0.35, 0.0, np.abs(z - X['haut'])) * fbm(x, z, 0.3, 14))
    return c


def bout(X):
    """Paroi d'extrémité : la livrée, assombrie de poussière de frein."""
    z, v = X['P'][..., 2], X['P'][..., 1]
    c = livree(X, z, v, 21)
    c = usure(X, c, z, v, (-1.05, 1.05), (0.9, 2.4), [(-2.1, 2.1, 4.35, 1.3, 0.55), (-1.0, 1.0, 1.35, 0.5, 0.6)], g=48)
    c = melange(c, col(62, 55, 48), 0.30 * fbm(z, v, 0.8, 50))
    return eclats(X, c, z, v, 1 - pas(0.0, 0.6, v - 0.72), 0.60)


def chassis(X):
    """Acier noir gras du dessous."""
    u, v = X['s'], X['t']
    c = np.zeros(u.shape + (3,)) + col(44, 43, 43)
    c = c * grain('Metal024', u, v, 1.3, 0.9)[..., None]
    c = melange(c, col(94, 78, 60), 0.55 * pas(0.42, 0.8, fbm(u, v, 0.4, 70)))
    return melange(c, rouille(u, v) * 0.8, pas(0.66, 0.74, fbm(u, v, 0.3, 71, 5)) * 0.7)


def metal(base, photo_nom='Metal024', force=0.6, rouil=0.72, sale=0.25):
    def m(X):
        u, v = X['s'], X['t']
        c = np.zeros(u.shape + (3,)) + np.asarray(base, float)
        c = c * grain(photo_nom, u, v, 1.1, force)[..., None]
        c = c * (1 + (fbm(u, v, 0.35, 81) - 0.5) * sale)[..., None]
        if rouil < 1: c = melange(c, rouille(u, v) * 0.9, pas(rouil, rouil + 0.07, fbm(u, v, 0.22, 82, 5)) * 0.8)
        return c
    return m


def lisse_metal(base, contraste=0.35):
    """Chrome, laiton, aluminium : dégradé de reflet en travers (bandes)."""
    def m(X):
        k = X['t'] / X['haut']
        r = 0.72 + contraste * (np.exp(-((k - 0.33) / 0.10) ** 2) * 1.5 + 0.55 * np.exp(-((k - 0.72) / 0.14) ** 2) - 0.45 * np.exp(-((k - 0.52) / 0.07) ** 2))
        c = np.asarray(base, float) * r[..., None]
        return c * (1 + (fbm(X['s'], X['t'], (0.3, 0.03), 90) - 0.5) * 0.18)[..., None]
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
    """Porte latérale : bas bordeaux, haut crème, cadre de vitre, joint noir tout autour, tôle emboutie."""
    u, v = X['P'][..., 0], X['P'][..., 1]
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']
    c = livree(X, u, v, 31)
    b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t))
    r = np.maximum(np.abs(s - L / 2) - (L / 2 - 0.24), np.abs(v - 1.52) - 0.24)      # panneau embouti du bas
    c = c * (1 + 0.28 * ligne(r, 0.0, 0.012, 0.012) * np.where(v > 1.52, -1, 1))[..., None]
    c = usure(X, c, u, v, (), (1.1, 1.9), [(u.min() + 0.2, u.max() - 0.2, 2.42, 0.7, 0.7)], g=52)
    c = eclats(X, c, u, v, 1 - pas(0.0, 0.14, b), 0.60, 63)
    return melange(c, col(26, 26, 27), 1 - pas(0.030, 0.036, b))


# ------------------------------------------------------------------------------------------------ intérieur
def bois(nom='Wood060', metres=1.3, ton=(1, 1, 1), tourne=False, vernis=0.0, sombre=1.0):
    def m(X):
        c = photo(nom, X['s'] + X.get('dec', 0), X['t'], metres, tourne) * np.asarray(ton) * sombre
        return c * (1 + (fbm(X['s'], X['t'], 0.5, 101) - 0.5) * 0.22)[..., None]
    return m


ACAJOU = (1.12, 0.92, 0.78)


def paroi(X):
    """Paroi intérieure : plinthe noire, lambris d'acajou verni en panneaux, baguette laiton, laque crème, frise de bois."""
    x, v = X['P'][..., 0] if X.get('axe', 'x') == 'x' else X['P'][..., 2], X['P'][..., 1]
    px = 1 / X['dens']
    lac = np.zeros(x.shape + (3,)) + col(228, 214, 182)
    lac = lac * (1 + (fbm(x, v, 0.9, 110) - 0.5) * 0.10 + (fbm(x, v, 0.05, 111, 2) - 0.5) * 0.03)[..., None]
    for q in X.get('joints', ()):
        lac = lac * (1 - 0.30 * ligne(x, q, px * 0.6, px) + 0.10 * ligne(x, q + 2 * px, px * 0.5, px))[..., None]
    b = photo('Wood060', x, v, 1.1, True) * np.array(ACAJOU)
    pas_p = X.get('panneau', 1.0); d = ((x + X.get('dec', 0.0)) % pas_p) - pas_p / 2
    r = np.maximum(np.abs(d) - (pas_p / 2 - 0.10), np.abs(v - 1.60) - 0.27)          # panneaux à moulure
    b = b * (0.86 + 0.14 * pas(0.0, -0.02, r))[..., None]
    b = b * (1 + 0.45 * ligne(r, 0, 0.012, 0.010) * np.where((v < 1.60), 1, -0.8))[..., None]
    c = melange(b, lac, pas(1.99, 1.995, v))
    c = melange(c, col(188, 146, 72) * (1 + 0.6 * ligne(v, 2.008, 0.004, 0.006))[..., None], ligne(v, 2.0, 0.016, 0.004))
    c = melange(c, col(36, 30, 28), 1 - pas(1.225, 1.232, v))
    c = c * (1 - 0.25 * ligne(v, 1.236, 0.004, 0.01))[..., None]
    c = melange(c, photo('Wood060', x, v, 1.0) * np.array(ACAJOU) * 0.9, ligne(v, 3.95, 0.05, 0.006))
    c = c * relief(X, v, 3.95, 0.07, 0.25)[..., None]
    salete = (1 - pas(1.2, 1.9, v)) * 0.20 * fbm(x, v, 0.4, 112) + 0.22 * pas(0.60, 0.80, fbm(x, v, 0.8, 113)) * (v > 2)
    return melange(c, col(74, 58, 40), np.clip(salete, 0, 0.5))


def plafond(X):
    """Plafond crème, cintres d'acajou tous les deux mètres, auréoles d'humidité rares."""
    x, t = X['P'][..., 0], X['t']
    c = np.zeros(x.shape + (3,)) + col(222, 210, 182)
    c = c * (1 + (fbm(x, t, 1.1, 120) - 0.5) * 0.10)[..., None]
    d = np.abs(((x + 1.0) % 2.0) - 1.0)
    b = photo('Wood060', t, x, 1.0) * np.array(ACAJOU)
    c = c * (1 - 0.35 * ligne(d, 0.062, 0.006, 0.012))[..., None]
    c = melange(c, b * (1 + 0.25 * ligne(d, 0.045, 0.006, 0.01))[..., None], 1 - pas(0.052, 0.056, d))
    m = fbm(x, t, 0.9, 121, 5); k = pas(0.66, 0.69, m)
    c = melange(c, c * np.array([0.82, 0.72, 0.55]), 0.55 * k * (1 - 0.6 * pas(0.69, 0.74, m)))
    return c


def sol(X):
    """Plancher : lames de chêne sombre, tapis d'allée bordeaux à liseré, usé au milieu ; papiers et traces selon la voiture."""
    x, z = X['P'][..., 0], X['P'][..., 2]
    c = photo('WoodFloor043', x, z, 1.6) * np.array([1.16, 0.98, 0.86])
    lame = np.abs((z % 0.14) - 0.07)
    c = c * (1 - 0.45 * pas(0.062, 0.068, lame))[..., None]
    jo = ((x + _h(np.floor(z / 0.14), z * 0, 7) * 1.7) % 1.7); c = c * (1 - 0.4 * (jo < 0.012))[..., None]
    c = c * (1 + (fbm(x, z, 0.8, 130) - 0.5) * 0.3)[..., None]
    if X.get('tapis', True):
        dans = (np.abs(z) < 0.62) & (np.abs(x) < 7.18)
        tp = np.zeros(x.shape + (3,)) + col(120, 28, 32)
        tp = tp * grain('Fabric030', x, z, 0.35, 1.2)[..., None] * (1 + (fbm(x, z, 0.35, 131) - 0.5) * 0.35)[..., None]
        tp = melange(tp, col(200, 168, 104) * grain('Fabric030', x, z, 0.35, 1.0)[..., None], np.maximum(ligne(np.abs(z), 0.53, 0.018, 0.006), ligne(np.abs(z), 0.475, 0.006, 0.006)))
        tp = melange(tp, col(96, 62, 50), 0.35 * (1 - pas(0.0, 0.34, np.abs(z))) * pas(0.3, 0.7, fbm(x, z, (1.2, 0.3), 132)))
        c = np.where(dans[..., None], tp, c)
        c = c * (1 - 0.35 * ligne(np.abs(z), 0.625, 0.006, 0.015) * (np.abs(x) < 7.2))[..., None]
    return c


def velours(X):
    """Banquette : velours vert bouteille côtelé, passepoil clair, têtière de lin, assise lustrée par l'usage."""
    s, t = X['s'], X['t']
    v = np.zeros(s.shape + (3,)) + np.asarray(X.get('teinte', col(48, 80, 60)))
    v = v * grain('Fabric030', s, t, 0.30, 1.1)[..., None]
    cote = np.abs((s % 0.075) - 0.0375) / 0.0375
    v = v * (0.84 + 0.20 * np.sqrt(np.clip(1 - cote ** 2.4, 0, 1)))[..., None]
    v = v * (1 + (fbm(s, t, 0.22, 140) - 0.5) * 0.30)[..., None]
    for a, b in X.get('lustre', ()):
        v = melange(v, v * 1.35 + 0.03, 0.55 * np.exp(-((t - a) / b) ** 2) * (1 - pas(0.30, 0.44, np.abs(s - X['larg'] / 2))))
    e = np.minimum(s, X['larg'] - s)
    v = melange(v, col(176, 150, 98), ligne(e, 0.022, 0.007, 0.004) * 0.85)
    if 'tetiere' in X:
        a, b = X['tetiere']; k = pas(a, a + 0.004, t) * (1 - pas(b, b + 0.004, t)) * pas(0.07, 0.074, e)
        l = col(216, 206, 182) * grain('Fabric061', s, t, 0.4, 0.14)[..., None] * (1 + (fbm(s, t, 0.2, 141) - 0.5) * 0.25)[..., None]
        v = v * (1 - 0.35 * (ligne(t, b + 0.012, 0.008, 0.012) * (e > 0.07)))[..., None]
        v = melange(v, l, k)
    return v


def rideau(X):
    s, t = X['s'], X['t']
    c = np.zeros(s.shape + (3,)) + col(196, 158, 96)
    c = c * grain('Fabric061', s, t, 0.35, 0.18)[..., None]
    c = c * (0.84 + 0.20 * np.sin(s * 95) ** 2)[..., None]
    c = melange(c, col(120, 34, 34), ligne(t, X['haut'] - 0.10, 0.022, 0.004) + ligne(t, X['haut'] - 0.155, 0.006, 0.004))
    return c * (1 - 0.25 * pas(0.5, 1.0, t / X['haut']) * fbm(s, t, 0.3, 150))[..., None]


def porte_int(X):
    """Porte intérieure : acajou verni, cadre, plaque de poussée en laiton."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']
    c = photo('Wood060', s, t, 1.1, True) * np.array(ACAJOU)
    b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t))
    c = c * (1 - 0.3 * ligne(b, 0.10, 0.004, 0.008) + 0.25 * ligne(b, 0.112, 0.004, 0.008))[..., None]
    r = np.maximum(np.abs(s - L / 2) - (L / 2 - 0.15), np.abs(t - (H - 0.46)) - 0.28)
    c = c * (1 + 0.4 * ligne(r, 0, 0.010, 0.010) * np.where(t > H - 0.46, 1, -0.8))[..., None]
    k = (t > H - 0.11) & (b > 0.0)
    return np.where(k[..., None], col(170, 132, 66) * (0.9 + 0.3 * fbm(s, t, (0.3, 0.02), 160))[..., None], c)


# ------------------------------------------------------------------------------------------------ verre
def verre(X):
    """Vitre : reflets en biais, poussière dans les coins, bas plus sale. etat : 0 propre, 1 étoilée, 2 trouée de balles, 3 brisée."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']
    g = X.get('graine', 0)
    d = (s + (H - t) * 0.55 + g * 0.37) % 1.9
    ref = 0.20 * pas(0.25, 0.33, d) * (1 - pas(0.62, 0.72, d)) + 0.13 * pas(0.80, 0.85, d) * (1 - pas(0.92, 0.99, d))
    b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t))
    sale = np.clip(0.55 * np.exp(-b / 0.07) + 0.22 * pas(0.45, 0.8, fbm(s, t, 0.35, 170 + g)) + 0.18 * pas(0.55, 1.0, t / H), 0, 0.8)
    a = 0.10 + ref + sale * 0.62
    c = (col(196, 214, 224) * ref[..., None] * 2.2 + col(118, 104, 80) * sale[..., None] * 0.62 + col(60, 74, 70) * 0.10) / a[..., None]
    e = X.get('etat', 0)
    if e:
        im = Image.new('L', (X['P'].shape[1] * 4, X['P'].shape[0] * 4)); dr = ImageDraw.Draw(im)
        r = np.random.default_rng(300 + g); w, h = im.size
        for _ in range({1: 1, 2: 3, 3: 1}[e]):
            cx, cy = r.uniform(0.3, 0.7) * w, r.uniform(0.3, 0.7) * h
            R = {1: 0.75, 2: 0.22, 3: 0.9}[e] * h
            n = r.integers(9, 14); an = np.sort(r.uniform(0, 2 * np.pi, n)); pts = []
            for q in an:
                x, y, l = cx, cy, []
                for i in range(7):
                    l.append((x, y)); q += r.uniform(-0.22, 0.22); x += np.cos(q) * R / 6 * r.uniform(0.6, 1.2); y += np.sin(q) * R / 6 * r.uniform(0.6, 1.2)
                pts.append(l); dr.line(l, fill=255, width=2)
            for i in (1, 2, 3, 4):
                for j in range(n):
                    if r.random() < 0.75: dr.line([pts[j][i], pts[(j + 1) % n][i]], fill=210, width=2)
            if e == 2: dr.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=255)
        f = np.asarray(im.resize((X['P'].shape[1], X['P'].shape[0]), Image.LANCZOS), float) / 255
        c = melange(c, col(226, 234, 236), np.clip(f * 1.3, 0, 1)); a = np.clip(a + f * 0.8, 0, 0.95)
    return np.concatenate([c, a[..., None]], 2)


# ------------------------------------------------------------------------------------------------ plaques et affiches
def plaque(fond, encre, lignes, bord=None, usee=0.3):
    """Plaque émaillée : lignes = [(texte, x, y, hauteur)] en parts de la largeur et de la hauteur."""
    def m(X):
        s, t, L, H = X['s'], X['t'], X['larg'], X['haut']
        c = np.zeros(s.shape + (3,)) + np.asarray(fond, float)
        for mot, fx, fy, h in lignes:
            c = melange(c, np.asarray(encre, float), texte(X, mot, fx * L, -fy * H, h * H, s, -t))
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
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']
    c = np.zeros(s.shape + (3,)) + col(222, 206, 168)
    c = c * (1 + (fbm(s, t, 0.7, 200) - 0.5) * 0.14)[..., None]
    b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t))
    r = np.maximum(np.abs(s - L / 2) - (L / 2 - 0.22), np.abs(t - (H - 0.52)) - 0.34)
    c = c * (1 + 0.3 * ligne(r, 0, 0.010, 0.012) * np.where(t > H - 0.52, 1, -1))[..., None]
    c = melange(c, col(90, 66, 44), 0.35 * pas(H - 0.7, H, t) * fbm(s, t, 0.3, 201))
    c = eclats(X, c, s, t, (1 - pas(0, 0.12, b)) * 0.9, 0.62, 202)
    return melange(c, col(30, 30, 30), 1 - pas(0.02, 0.026, b))


def coffre(X):
    """Coffre sous caisse : tôle noire, deux portes à charnières, crasse."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']
    c = chassis(X) * 1.35
    d = np.abs(((s + L / 4) % (L / 2)) - L / 4); 
    r = np.maximum(np.abs(((s) % (L / 2)) - L / 4) - (L / 4 - 0.05), np.abs(t - H / 2) - (H / 2 - 0.05))
    c = c * (1 - 0.5 * ligne(r, 0, 0.008, 0.008) + 0.35 * ligne(r, -0.014, 0.004, 0.008))[..., None]
    x = np.abs(((s) % (L / 2)) - L / 4)
    p = np.maximum(x - 0.05, np.abs(t - H * 0.5) - 0.018)
    return melange(c, col(150, 146, 138), (1 - pas(0, 0.006, p)))


def grille(X):
    """Grille de chauffage sous les banquettes : lames et ombre."""
    s, t = X['s'], X['t']
    k = np.abs((s % 0.055) - 0.0275) / 0.0275
    c = np.zeros(s.shape + (3,)) + col(120, 92, 50)
    c = np.where((k < 0.55)[..., None], col(20, 17, 15), c * (1.15 - 0.3 * k)[..., None])
    b = np.minimum(t, X['haut'] - t)
    return np.where((b < 0.045)[..., None], col(104, 80, 44), c)


# ------------------------------------------------------------------------------------------------ affaires laissées dans le train
def valise(X):
    """Cuir ou carton bouilli : coins renforcés, sangles, serrures. face : dessus ou tranche."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']
    c = np.zeros(s.shape + (3,)) + np.asarray(X['teinte'])
    c = c * grain('Fabric061', s, t, 0.25, 0.8)[..., None] * (1 + (fbm(s, t, 0.14, 210) - 0.5) * 0.35)[..., None]
    a, b = np.minimum(s, L - s), np.minimum(t, H - t); e = np.minimum(a, b)
    c = melange(c, c * 0.55, 1 - pas(0.010, 0.016, e))
    coin = pas(0.075, 0.069, a + b * 0.9)
    c = melange(c, col(82, 52, 30) * (1 + (fbm(s, t, 0.05, 211) - 0.5) * 0.3)[..., None], coin)
    for x in (0.26, 0.74):
        d = np.abs(s - x * L)
        c = c * (1 - 0.4 * ligne(d, 0.026, 0.003, 0.006))[..., None]
        c = melange(c, col(70, 42, 24) * (1 + (fbm(s, t, 0.06, 212) - 0.5) * 0.4)[..., None], 1 - pas(0.021, 0.024, d))
    if X.get('tranche'):
        for x in (0.40, 0.60):
            k = np.maximum(np.abs(s - x * L) - 0.022, np.abs(t - H * 0.40) - 0.018)
            c = melange(c, col(196, 156, 84), 1 - pas(0, 0.004, k))
    return melange(c, c * 1.5 + 0.05, 0.35 * pas(0.03, 0.0, e) * (fbm(s, t, 0.05, 213) > 0.45))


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
    """Avant du train : livrée qui plonge en pointe, moustache laiton, plaque de numéro, girouette."""
    z, v = -X['P'][..., 2] * np.sign(np.mean(X['P'][..., 0])), X['P'][..., 1]          # z : vers la droite, vu de face
    a = np.abs(z)
    c = np.zeros(z.shape + (3,)) + BORDEAUX
    pointe = 1.93 - 0.42 * (1 - pas(0.0, 2.1, a)) ** 1.0                          # la bande crème descend en V
    haut = 3.52 + 0.42 * (1 - pas(1.74, 2.13, a))
    k = pas(0, 0.008, v - pointe) * (1 - pas(0, 0.008, v - haut))
    c = melange(c, CREME, k)
    for d in (-0.075, -0.125): c = melange(c, FILET, ligne(v, pointe + d, 0.016, 0.008))
    c = melange(c, FILET, ligne(v, haut + 0.075, 0.016, 0.008))
    c = melange(c, NOIR, 1 - pas(1.02, 1.028, v))
    kk = 1 + (fbm(z, v, 1.6, 21) - 0.5) * 0.14 + (fbm(z, v, 0.09, 26, 2) - 0.5) * 0.05
    c = c * kk[..., None] * relief(X, v, 1.03, 0.04, 0.3)[..., None]
    r = np.maximum(a - 0.44, np.abs(v - 1.80) - 0.085)                            # plaque de numéro
    c = melange(c, col(24, 22, 24), 1 - pas(0, 0.004, r)); c = melange(c, FILET, ligne(r, -0.012, 0.004, 0.003))
    c = melange(c, CREME, texte(X, X.get('numero', 'HT 67'), 0, 1.80, 0.10, z, v, 'etroit', 0.10))
    g = [(q * s0 - 0.15 if s0 > 0 else -q - 0.15, (q * s0 + 0.15) if s0 > 0 else -q + 0.15, 1.40, 0.5, 0.6) for q in (1.28,) for s0 in (1, -1)] + [(-1.7, -0.1, 2.44, 0.45, 0.6), (0.1, 1.7, 2.44, 0.45, 0.6), (-2.1, 2.1, 4.1, 0.6, 0.35)]
    c = usure(X, c, z, v, (-1.93, 1.93), (0.95, 1.6), g, g=57)
    mouches = pas(0.80, 0.86, fbm(z, v, 0.05, 58, 2)) * 0.35                       # insectes et gravillons
    c = melange(c, col(60, 48, 38), mouches * (1 - pas(1.2, 3.8, v)))
    return eclats(X, c, z, v, 1 - pas(0.0, 0.55, v - 0.72), 0.60, 59)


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
    """Pupitre de conduite : tôle vert d'eau écaillée, cadrans, voyants, interrupteurs, étiquettes."""
    u, v = X['s'] - X['larg'] / 2, X['haut'] / 2 - X['t']
    c = np.zeros(u.shape + (3,)) + col(92, 108, 98)
    c = c * grain('Metal009', u, v, 0.6, 0.5)[..., None] * (1 + (fbm(u, v, 0.3, 300) - 0.5) * 0.2)[..., None]
    b = np.minimum(X['larg'] / 2 - np.abs(u), X['haut'] / 2 - np.abs(v))
    for x0, x1 in ((-1.58, -0.18), (0.10, 1.35)):                                 # platines noires vissées
        r = np.maximum(np.abs(u - (x0 + x1) / 2) - (x1 - x0) / 2, np.abs(v) - 0.235)
        c = melange(c, col(46, 48, 48) * (1 + (fbm(u, v, 0.05, 301) - 0.5) * 0.15)[..., None], 1 - pas(0, 0.004, r)); c = c * (1 + 0.5 * ligne(r, 0.004, 0.003, 0.004))[..., None]
    c = cadran(c, X, u, v, -1.33, 0.05, 0.150, 120, 'km/h', 0.62, (0.83, 1.0, col(170, 30, 26)))
    c = cadran(c, X, u, v, -0.95, 0.09, 0.105, 10, 'bar', 0.48, (0.0, 0.3, col(170, 30, 26)))
    c = cadran(c, X, u, v, -0.68, 0.09, 0.105, 10, 'bar', 0.10, (0.0, 0.3, col(170, 30, 26)))
    c = cadran(c, X, u, v, -0.41, 0.09, 0.105, 1500, 'A', 0.80, (0.8, 1.0, col(206, 120, 30)))
    c = cadran(c, X, u, v, 0.30, 0.07, 0.115, 120, '°C', 0.90, (0.8, 1.0, col(170, 30, 26)))
    c = cadran(c, X, u, v, 0.60, 0.07, 0.115, 2000, 'tr/min', 0.74, None)
    for i in range(9):                                                           # basculeurs et leurs étiquettes
        x = -1.02 + i * 0.095; k = np.maximum(np.abs(u - x) - 0.016, np.abs(v + 0.14) - 0.026)
        c = melange(c, col(196, 188, 164), (np.maximum(np.abs(u - x) - 0.030, np.abs(v + 0.194) - 0.009) < 0) * 0.85)
        c = melange(c, col(18, 18, 18), 1 - pas(0, 0.003, k)); c = melange(c, col(140, 138, 130), ((k < -0.004) & (v > -0.14)) * 0.6)
    for i in range(10): 
        x, y = 0.86 + (i % 5) * 0.095, 0.10 - (i // 5) * 0.11; d = np.hypot(u - x, v - y)
        c = melange(c, col(110, 108, 100), 1 - pas(0.029, 0.031, d)); c = melange(c, col(16, 16, 16), 1 - pas(0.022, 0.024, d))
    c = melange(c, col(196, 188, 164), (np.maximum(np.abs(u - 0.45) - 0.24, np.abs(v + 0.13) - 0.055) < 0) * 1.0)
    c = melange(c, col(48, 42, 38), texte(X, 'SURCHAUFFE : RÉDUIRE', 0.45, -0.13, 0.034, u, v, 'etroit', 0.05))
    return eclats(X, c, u, v, 1 - pas(0, 0.10, b), 0.60, 303)


def armoire(X):
    """Armoire électrique de cabine : rangées de disjoncteurs, étiquettes, câbles."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']
    c = np.zeros(s.shape + (3,)) + col(104, 116, 106)
    c = c * grain('Metal009', s, t, 0.6, 0.5)[..., None]
    r = np.maximum(np.abs(s - L / 2) - (L / 2 - 0.07), np.abs(t - H * 0.36) - H * 0.28)
    c = melange(c, col(40, 42, 42), 1 - pas(0, 0.005, r)); c = c * (1 + 0.5 * ligne(r, 0.006, 0.004, 0.004))[..., None]
    x, y = (s - 0.09) / 0.052, (t - (H * 0.08 + 0.02)) / 0.17
    fx, fy = x % 1, y % 1; dans = r < -0.02
    k = (np.abs(fx - 0.5) < 0.36) & (np.abs(fy - 0.40) < 0.26); up = _h(np.floor(x), np.floor(y), 5) > 0.22
    c = np.where((k & dans)[..., None], col(24, 24, 25), c)
    c = np.where((dans & (np.abs(fx - 0.5) < 0.20) & (np.abs(fy - np.where(up, 0.32, 0.50)) < 0.09))[..., None], np.where(up[..., None], col(196, 192, 180), col(176, 34, 28)), c)
    c = np.where((dans & (np.abs(fy - 0.80) < 0.07) & (np.abs(fx - 0.5) < 0.40))[..., None], col(206, 198, 172), c)
    c = eclats(X, c, s, t, 1 - pas(0, 0.10, np.minimum(np.minimum(s, L - s), np.minimum(t, H - t))), 0.60, 310)
    return c


def paroi_cabine(X):
    """Cabine : tôle vert d'eau, soubassement gris, vis, éclats ; plus sale que la salle."""
    x, v = X['P'][..., 0] if X.get('axe', 'x') == 'x' else X['P'][..., 2], X['P'][..., 1]
    c = np.zeros(x.shape + (3,)) + col(142, 154, 138)
    c = melange(c, col(82, 90, 84), 1 - pas(2.0, 2.006, v))
    c = melange(c, col(196, 158, 86), ligne(v, 2.0, 0.010, 0.004))
    c = c * (1 + (fbm(x, v, 0.8, 320) - 0.5) * 0.22)[..., None]
    d = np.abs((x % 0.9) - 0.45); c = c * (1 - 0.3 * pas(0.443, 0.449, d))[..., None]
    c = melange(c, col(70, 58, 44), 0.42 * (1 - pas(1.15, 2.2, v)) * fbm(x, v, 0.4, 321))
    return eclats(X, c, x, v, 0.75 * (1 - pas(1.12, 1.8, v)), 0.62, 322)


def sol_cabine(X):
    x, z = X['P'][..., 0], X['P'][..., 2]
    c = photo('DiamondPlate008D', x, z, 1.4) * np.array([0.72, 0.68, 0.62])
    return melange(c, col(66, 54, 42), 0.4 * fbm(x, z, 0.5, 330))


def persienne(X):
    """Grille de prise d'air de la locomotive : lames inclinées dans un cadre."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']
    k = (t / 0.085) % 1
    c = np.zeros(s.shape + (3,)) + np.asarray(X.get('teinte', col(112, 112, 106)))
    c = c * (0.30 + 0.95 * pas(0.10, 0.75, k) * (1 - 0.5 * pas(0.90, 1.0, k)))[..., None]
    c = c * (1 + (fbm(s, t, (0.05, 0.3), 340) - 0.5) * 0.3)[..., None]
    b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t))
    c = np.where((b < 0.05)[..., None], np.asarray(X.get('cadre', BORDEAUX * 0.92)), c); c = c * (1 - 0.5 * ligne(b, 0.052, 0.005, 0.01) + 0.3 * ligne(b, 0.010, 0.004, 0.006))[..., None]
    for x in (0.33, 0.66): c = np.where((np.abs(s - x * L) < 0.014)[..., None], col(60, 60, 60), c)
    return melange(c, rouille(s, t), 0.7 * pas(0.70, 0.78, fbm(s, t, 0.3, 341, 5)))


def flanc_loco(X):
    """Flanc de la locomotive : même livrée, grandes tôles rivetées, nom et numéro."""
    u, v = X['P'][..., 0], X['P'][..., 1]; w = u * X['cote']
    c = livree(X, u, v, 401)
    c = melange(c, BORDEAUX * 0.35, texte(X, 'HERALI TRAIN', 0.02, 1.48, 0.33, w, v, 'etroit', 0.10))
    c = melange(c, FILET, texte(X, 'HERALI TRAIN', 0, 1.50, 0.33, w, v, 'etroit', 0.10) * (1 - 0.8 * pas(0.66, 0.74, fbm(u, v, 0.14, 8, 4))))
    for x in (-6.0, 6.0): c = melange(c, FILET, texte(X, 'HT 67', x, 1.50, 0.18, w, v, 'etroit', 0.08))
    g = [(x - 0.75, x + 0.75, 2.12, 0.6, 0.6) for x in (-5.4, -3.6, -1.8, 0, 1.8, 3.6, 5.4)] + [(-10, 10, 4.32, 0.9, 0.42)]
    c = usure(X, c, u, v, (-8.9, -6.45, -4.5, -2.7, -0.9, 0.9, 2.7, 4.5, 6.45, 8.9), (0.95, 1.55), g, g=410)
    return eclats(X, c, u, v, np.maximum(1 - pas(0, 0.5, v - 0.92), 0) * 0.95, 0.60, 411)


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
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; v = 3.87 - t
    c = livree(X, s, v, 420)
    r = np.maximum(np.abs(s - L / 2) - 0.21, np.abs(v - 2.86) - 0.40)
    c = melange(c, col(30, 38, 42) * (1 + 1.6 * pas(0.3, 0.5, (s * 1.3 + v * 0.6) % 1.1) * (1 - pas(0.62, 0.75, (s * 1.3 + v * 0.6) % 1.1)))[..., None], 1 - pas(0, 0.004, r))
    c = melange(c, col(150, 152, 151), ligne(r, 0.018, 0.016, 0.003))
    b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t)); c = c * (1 + (fbm(s, t, 0.6, 420) - 0.5) * 0.14)[..., None]
    c = eclats(X, c, s, t, 1 - pas(0, 0.14, b), 0.60, 421)
    return melange(c, col(26, 26, 27), 1 - pas(0.020, 0.026, b))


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
