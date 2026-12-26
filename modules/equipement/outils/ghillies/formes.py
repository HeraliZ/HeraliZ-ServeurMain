"""Ghillies (26/12, style validé par le propriétaire) : filet camouflé sur des boîtes droites, bandes de toile, touffes d'herbe et feuilles en cartes plates, au grain des tenues (8 points par unité).

Une forme par famille (intégrale, incomplète), une image par milieu. Les os gardent les noms que lit le jeu (GearRenderer.applyZones) : armorHead_top, _cap (sous un casque), _veil (sous
un masque), armorBody_chest, _back, armorRightArm_band et _bandshort. Les cartes d'un os sont rangées des plus utiles aux moins utiles : de loin, le jeu ne dessine que les premières.
Repère de l'atelier : x = droite du personnage, y = haut (tête 24 à 32), devant = -z."""
import json, math
import numpy as np
from PIL import Image
D = 8
OS = ("armorHead", "armorBody", "armorRightArm", "armorLeftArm", "armorRightLeg", "armorLeftLeg")
PIV = {"armorHead": (0, 24, 0), "armorBody": (0, 24, 0), "armorRightArm": (-5, 22, 0), "armorLeftArm": (5, 22, 0), "armorRightLeg": (-1.9, 12, 0), "armorLeftLeg": (1.9, 12, 0)}


def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def hash_(s):
    h = 0
    for c in s: h = (h * 131 + ord(c)) % 1000003
    return h


class Forme:
    """Boîtes et cartes, os par os ; les images sont demandées par nom et rangées à la fin."""
    def __init__(s, g): s.os = {}; s.r = np.random.default_rng(g); s.im = {}; s.g = g; s.comme = {}

    def boite(s, os_, a, b, faces, nom, comme=None):
        """comme : image déjà là, reprise telle quelle pour une face qu'on voit à peine : (nom, face), ou un nom et les mêmes faces."""
        a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float); s.os.setdefault(os_, []).append(('b', a, b, faces.split(), nom)); t = dict(zip('xyz', b - a))
        for f in faces.split():
            w, h = {'devant': 'xy', 'arriere': 'xy', 'droite': 'zy', 'gauche': 'zy', 'haut': 'xz', 'bas': 'xz'}[f]
            if comme: s.comme[nom, f] = (comme, f) if isinstance(comme, str) else comme
            else: s.im[nom, f] = (max(1, round(t[w] * D)), max(1, round(t[h] * D)))

    def carte(s, os_, p, cap, tilt, roulis, genre, L=None, w=None, poids=0.0, haut=False):
        """p : point d'attache ; cap : direction regardée (degrés, 0 = devant, 90 = droite du personnage) ; tilt : le bas s'écarte du corps ; haut : elle se dresse au lieu de pendre."""
        W, H = GENRES[genre][1:3]; s.im[genre] = (W, H)
        s.os.setdefault(os_, []).append(('c', np.array(p, float), math.radians(cap), math.radians(tilt), math.radians(roulis), genre, w or W / D, L or H / D, poids, haut))


# ------------------------------------------------------------------------------------------------ images des cartes : matière (-1 vide) et rang dans la rampe, communs à tous les milieux
def bande(M, R, x0, x1, y0, y1, mat, g):
    """Bande de toile déchirée : largeur qui varie, léger vrillage, ombre en haut (sous la rangée du dessus), bout effiloché, quelques fils clairs."""
    r = np.random.default_rng(g); w = x1 - x0; a, b, c = r.uniform(0, 6.3), r.uniform(-2.2, 2.2), r.uniform(.05, .22)
    for y in range(max(0, y0), min(y1, M.shape[0])):
        k = (y - y0) / max(1, y1 - y0); l = w * (.80 + .20 * math.sin(y * .23 + a)) * (1 - .35 * max(0, k - .75) / .25); d = b * k * k + 1.1 * math.sin(y * c + a); u0 = int(round(x0 + (w - l) / 2 + d)); u1 = int(round(u0 + max(1.6, l)))
        for x in range(max(0, u0), min(u1, M.shape[1])):
            if k > .86 and r.random() < (k - .86) * 5: continue
            M[y, x] = mat; R[y, x] = (-2 if k < .10 else (-1 if k < .24 else 0)) + (1 if x == u0 and .2 < k < .9 and (y // 3 + g) % 3 else 0) + (-1 if x == u1 - 1 and w > 3 else 0) + (1 if k > .55 and r.random() < .07 else 0)


def pend(M, R, x, y1, mat, g):
    """Herbe glissée entre deux bandes, pointe en bas."""
    d = int(np.random.default_rng(900 + g).integers(-3, 4))
    for y in range(4, min(y1, M.shape[0])):
        u = int(round(x + d * (y / y1) ** 1.5))
        if 0 <= u < M.shape[1]: M[y, u] = mat; R[y, u] = 1 if y % 5 else 0


def brin(M, R, x, y0, y1, dx, mat, ep=2, rang=0):
    """Brin d'herbe dressé : de la pointe (y0) à la base (y1), large en bas."""
    n = y1 - y0
    for i in range(n):
        k = i / max(1, n - 1); u0 = int(round(x + dx * (1 - k) ** 1.6))
        for j in range(max(1, round(ep * min(1, .35 + k)))):
            u, y = u0 + j, y0 + i
            if 0 <= u < M.shape[1] and 0 <= y < M.shape[0]: M[y, u] = mat; R[y, u] = rang + (1 if j == 0 and k < .7 else 0) - (1 if k > .85 else 0)


def feuille(M, R, cx, cy, l, h, a, mat, rang=0, lobes=True):
    """Feuille : nervure claire, une moitié plus sombre, bord en trois lobes."""
    c, s = math.cos(a), math.sin(a)
    for y in range(M.shape[0]):
        for x in range(M.shape[1]):
            u, v = (x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c
            if abs(v) > h / 2: continue
            t = (v + h / 2) / h; e = l / 2 * math.sin(math.pi * min(1, max(0, t)) ** .8) * (1 + (.22 * math.sin(t * math.pi * 5) if lobes else 0))
            if abs(u) <= max(.5, e): M[y, x] = mat; R[y, x] = rang + (1 if abs(u) < .6 else (0 if u < 0 else -1))


# matières : 0, 1, 2 toiles, 3 herbe, 4 feuille, 5 brindille, 6 propre au milieu (neige, lichen, sable)
GENRES = {}


def genre(nom, w, h):
    def deco(f): GENRES[nom] = (f, w, h); return f
    return deco


def _toile(k, mat, autre):
    """Quatre bandes de la même toile, une d'une autre, deux brins d'herbe : longueurs et largeurs toutes différentes."""
    def f(M, R):
        r = np.random.default_rng(40 + k); x = -1
        for i in range(5): w = int(r.integers(4, 8)); bande(M, R, x, x + w, 0, int(r.integers(20, 36)), autre if i == (k * 2 + 1) % 5 else mat, 7 * k + i); x += w - int(r.integers(0, 3))
        for q in range(2): pend(M, R, int(r.integers(3, 18)), int(r.integers(24, 35)), 3, k * 3 + q)
    return f


def _herbe(k):
    def f(M, R):
        r = np.random.default_rng(70 + k)
        for i in range(9): x = 2 + i * 2.2; brin(M, R, x, int(r.integers(0, 14)), 30, (x - 10) * r.uniform(.2, .7), 3, 2, int(r.integers(-1, 2)))
    return f


def _feuilles(k):
    def f(M, R):
        r = np.random.default_rng(80 + k)
        for y in range(3, 24): M[y, 11 + (y + k) // 9 % 2] = 5; R[y, 11 + (y + k) // 9 % 2] = 0
        for x, y, a in ((6, 8, .7), (16, 11, -.8), (6, 17, .9), (15, 20, -.6), (11, 24, .05)): feuille(M, R, x + r.uniform(-1, 1), y + r.uniform(-1, 1), 8.5, 11, a, 4, int(r.integers(-1, 2)))
    return f


def _tas(k):
    def f(M, R):
        r = np.random.default_rng(600 + k)
        for i in range(6): feuille(M, R, 4 + (i % 3) * 7 + r.uniform(-1, 1), 6 + (i // 3) * 11 + r.uniform(-2, 2), 8, 11, r.uniform(-1.2, 1.2), 4 if i % 5 else 6, int(r.integers(-1, 2)))
    return f


def _courte(k):
    def f(M, R): bande(M, R, 1, 6, 0, 14 + 3 * k, (0, 2)[k], k + 300); bande(M, R, 7, 13, 0, 18 - 2 * k, (1, 0)[k], k + 301); bande(M, R, 14, 19, 0, 13 + 2 * k, (2, 1)[k], k + 302)
    return f


def _brindille(M, R):
    for y in range(34): x = 7 + int(round(math.sin(y / 7) * 1.4)); M[y, x] = 5; R[y, x] = 0; M[y, x + 1] = 5; R[y, x + 1] = -1
    for y, d in ((6, 1), (13, -1), (20, 1)):
        for i in range(5): x = min(13, max(0, 7 + d * (i + 1))); M[y - i, x] = 5; R[y - i, x] = 0
    for x, y in ((12, 2), (2, 9), (12, 16)): feuille(M, R, x, y, 5, 6, .6, 4, 0, False)


for _k, (_m, _a) in enumerate(((0, 1), (1, 2), (2, 0), (0, 2), (1, 0), (2, 1))): genre(f'toile{_k}', 21, 36)(_toile(_k, _m, _a))
for _k in range(3): genre(f'herbe{_k}', 22, 30)(_herbe(_k)); genre(f'tas{_k}', 22, 24)(_tas(_k))
for _k in range(4): genre(f'feuilles{_k}', 22, 30)(_feuilles(_k))
for _k in range(2): genre(f'courte{_k}', 20, 20)(_courte(_k))
genre('brindille', 14, 34)(_brindille)


# ------------------------------------------------------------------------------------------------ formes
def patch(p, g):
    """Tache de camouflage : 0, 1 ou 2 selon la place sur le corps (grandes taches, pas du bruit)."""
    v = []
    for k in range(3): a = np.random.default_rng(g + k * 7).uniform(0, 6.28, 3); v.append(math.sin(p[0] * .42 + a[0]) + math.sin(p[1] * .36 + a[1] + p[0] * .12) + math.sin(p[2] * .5 + a[2]))
    return int(np.argmax(v))


def tour(f, os_, cx, cz, rx, rz, y, pas, caps, choix, tilt, decal=0.0, L=None, roulis=13, bornes=None):
    """Rangée de cartes autour d'une boîte ; caps : côtés servis ; bornes : (côté, x mini, x maxi) à respecter (veste ouverte)."""
    C = {'devant': ((cx + rx, cz - rz), (cx - rx, cz - rz), 0), 'arriere': ((cx - rx, cz + rz), (cx + rx, cz + rz), 180), 'droite': ((cx + rx, cz + rz), (cx + rx, cz - rz), 90), 'gauche': ((cx - rx, cz - rz), (cx - rx, cz + rz), -90)}
    for c in caps:
        (x0, z0), (x1, z1), cap = C[c]; n = max(1, round(math.hypot(x1 - x0, z1 - z0) / pas))
        for i in range(n):
            t = ((i + .5 + decal) / n) % 1; p = np.array((x0 + (x1 - x0) * t, y + f.r.uniform(-.25, .25), z0 + (z1 - z0) * t))
            if bornes and c == bornes[0] and bornes[1] < p[0] < bornes[2]: continue
            k = choix(p); q = 1.9 if k[:3] == 'tas' else 1                             # un paquet de feuilles ne s'aligne pas : plus tourné, plus haut ou plus bas que ses voisins
            f.carte(os_(c, p) if callable(os_) else os_, p + (0, f.r.uniform(-.7, .5) if q > 1 else 0, 0), cap + f.r.uniform(-14, 14) * q, tilt + f.r.uniform(-5, 9) * q, f.r.uniform(-roulis, roulis) * q, k, L=(L or 4.5) * f.r.uniform(.82, 1.18), poids=.2)


ZONE = lambda c, p: 'armorBody_chest' if c == 'devant' or (c != 'arriere' and p[2] < 0) else 'armorBody_back'
COTES = ('devant', 'droite', 'arriere', 'gauche')


def bande_bras(b, y):
    """Bras droit : tout ce qui pendrait sur un brassard (la couleur de l'équipe) part dans la zone que le jeu cache quand on en porte un."""
    return b + '_band' if 'Right' in b and y > 17.5 else b


def bras(f, K, dx0, dx1, hz, y0, haut, L=None):
    for s, b in ((1, 'armorRightArm'), (-1, 'armorLeftArm')):
        f.boite(b, (s * dx0, y0, -hz), (s * dx1, haut, hz), 'devant arriere droite gauche haut bas', 'bras'); cote = ('devant', 'droite' if s > 0 else 'gauche', 'arriere'); cx, rx = s * (dx0 + dx1) / 2, (dx1 - dx0) / 2 + .03
        for i, y in enumerate((24.5, 22.6, 20.6, 18.6, 16.8)): tour(f, bande_bras(b, y), cx, 0, rx, hz, y, 1.7, cote, K, 15, .35 * (i % 2), L=3.6 if y < 17 else L)
        if s > 0: tour(f, b + '_bandshort', cx, 0, rx, hz, 24.5, 1.7, cote, K, 20, .2, L=3.0); tour(f, b + '_bandshort', cx, 0, rx, hz, 22.9, 1.7, cote, lambda p: 'courte%d' % f.r.integers(0, 2), 14, L=1.7)
        for x in (4.4, 6.0, 7.6):                                                    # épaule : touffes couchées vers l'extérieur
            for z in (-1.3, 1.3): f.carte(b, (s * x, haut + .2, z), 90 * s, 62, f.r.uniform(-25, 25), K((x * s, 24, z)), L=3.4)


def capuche(f, K):
    """Côtés et arrière, auvent au-dessus du front, frange ; le dessus part sous un casque."""
    f.boite('armorHead', (-4.64, 23.6, -3.4), (4.64, 29.4, 4.7), 'arriere droite gauche', 'capuche'); f.boite('armorHead_top', (-4.8, 29.3, -4.95), (4.8, 32.7, 4.9), 'devant arriere droite gauche haut', 'calotte'); f.boite('armorHead_cap', (-4.55, 29.4, -4.25), (4.55, 32.35, 4.65), 'devant arriere droite gauche haut', 'calotte_c', 'calotte')
    for i, y in enumerate((29.6, 27.4, 25.6)): tour(f, 'armorHead_top' if y > 28 else 'armorHead', 0, .65, 4.7, 4.1, y, 1.75, ('droite', 'arriere', 'gauche'), K, 14, .35 * (i % 2), L=4.0)
    for i, y in enumerate((32.9, 31.3)): tour(f, 'armorHead_top', 0, -.05, 4.6 + .25 * i, 4.75 + .2 * i, y, 1.8, ('droite', 'arriere', 'gauche'), K, 30 - 12 * i, .35 * (i % 2), L=4.0)
    tour(f, 'armorHead_top', 0, -.05, 4.85, 5.0, 31.7, 1.5, ('devant',), lambda p: 'courte%d' % f.r.integers(0, 2), 9, L=2.3); tour(f, 'armorHead_top', 0, -.05, 4.7, 4.8, 33.0, 1.5, ('devant',), K, 32, .5, L=3.3)
    for q, n in ((.6, 5), (2.4, 9), (3.9, 12)):
        for i in range(n): a = 2 * math.pi * (i + .3) / n; f.carte('armorHead_top', (q * math.sin(a), 33.5 - .12 * q, -q * math.cos(a)), math.degrees(a), 68, f.r.uniform(-14, 14), K((q * math.sin(a), 33, q * math.cos(a))), L=3.6)


def integrale(g=11):
    """Intégrale : capuche, veste, manches et jambes couvertes ; les yeux restent visibles, un voile de bandes sous le nez."""
    f = Forme(g); K = lambda p: 'toile%d' % (patch(p, g) + 3 * int(f.r.integers(0, 2))); f.boite('armorBody', (-4.66, 10.5, -2.66), (4.66, 24.4, 2.66), 'devant arriere droite gauche haut', 'corps')          # descend sur les hanches : rien à voir entre le corps et les jambes en course
    for i, y in enumerate((24.3, 22.2, 20.0, 17.8, 15.6, 13.4)): tour(f, ZONE if y > 14 else 'armorBody', 0, 0, 4.7, 2.7, y, 1.75, COTES, K, 13, .35 * (i % 2))
    bras(f, K, 3.6, 8.55, 2.55, 13.7, 24.5)                                          # jusqu'aux gants : les manches des armures ne sont plus dessinées dessous
    for s, b in ((1, 'armorRightLeg'), (-1, 'armorLeftLeg')):
        z = 2.6 if s > 0 else 2.57                                                 # l'intérieur dépasse un peu l'axe : le pantalon ne se voit pas quand on court ; les deux jambes ne sont pas à la même profondeur
        f.boite(b, (s * -.28, 3.4, -z), (s * 4.62, 12.0, z), 'devant arriere droite gauche bas', 'jambe'); f.boite(b, (s * -.28, 11.9, -z), (s * 4.62, 12.0, z), 'haut bas', 'hanche', ('jambe', 'bas'))                  # deux faces : une seule serait prise pour une mèche, que le jeu balance et retire de loin
        for i, y in enumerate((12.0, 10.0, 8.0, 6.0, 4.6)): tour(f, b, s * 2.3, 0, 2.33, 2.65, y, 1.7, ('devant', 'droite' if s > 0 else 'gauche', 'arriere'), K, 12, .35 * (i % 2), L=4.2 if y < 5 else None)
    capuche(f, K); franges(f, K)
    f.boite('armorHead_veil', (-4.62, 23.5, -4.66), (4.62, 26.3, -4.6), 'devant arriere', 'voile')          # voile sous les yeux : toujours dessiné, de loin aussi
    for x in (-3.9, -2.3, -.8, .8, 2.3, 3.9): f.carte('armorHead_veil', (x, 26.6 + .6 * (abs(x) > 3), -4.8 - .1 * (int(x) % 2)), f.r.uniform(-6, 6), 7, f.r.uniform(-8, 8), K((x, 25, -4)), L=f.r.uniform(3.0, 3.9))
    f.boite('armorHead_veil', (-4.64, 23.5, -4.66), (4.64, 29.4, -3.3), 'droite gauche', 'joue')   # joues fermées jusqu'au devant : aucune peau entre le voile et la capuche
    f.boite('armorHead_veil', (-4.7, 23.5, -4.74), (4.7, 23.6, 4.78), 'haut bas', 'menton', ('capuche', 'arriere'))   # dessous de la capuche, vu quand la tête se lève
    for s in (1, -1): f.carte('armorHead', (s * 4.55, 30.4, -4.7), 12 * s, 6, 5 * s, K((4 * s, 28, -4)), L=4.6, w=1.7)
    semis(f); return f


def incomplete(g=23):
    """Incomplète : capuche et veste ouverte sur l'armure, pans jusqu'aux cuisses ; surtout des feuilles, jambes libres."""
    f = Forme(g); K = lambda p: ('toile%d' % (patch(p, g) + 3 * int(f.r.integers(0, 2)))) if f.r.random() < .55 else 'tas%d' % f.r.integers(0, 3)
    f.boite('armorBody', (-4.6, 12, 2.3), (4.6, 24.6, 2.7), 'arriere droite gauche haut devant', 'dos'); f.boite('armorBody', (4.2, 12, -2.6), (4.6, 24.6, 2.4), 'devant droite gauche haut', 'cote'); f.boite('armorBody', (-4.6, 12, -2.6), (-4.2, 24.6, 2.4), 'devant droite gauche haut', 'cote')
    for s in (1, -1): f.boite('armorBody', (s * 1.9, 12, -2.72), (s * 4.6, 24.6, -2.4), 'devant droite gauche haut', 'pan'); f.boite('armorBody', (s * 1.6, 23.9, -2.7), (s * 4.55, 24.65, 2.65), 'haut bas', 'epaule')
    for y in (21.4, 18.4, 15.4): f.boite('armorBody_chest', (-2.4, y, -2.95), (2.4, y + .7, -2.75), 'devant haut bas', 'sangle')
    for i, y in enumerate((24.4, 22.2, 20.0, 17.8, 15.6, 13.4)): tour(f, ZONE if y > 14 else 'armorBody', 0, 0, 4.68, 2.78, y, 1.85, COTES, K, 14, .35 * (i % 2), bornes=('devant', -2.3, 2.3))
    bras(f, lambda p: K(p) if f.r.random() < .25 else 'toile%d' % (patch(p, g) + 3 * int(f.r.integers(0, 2))), 3.6, 8.45, 2.55, 15.4, 24.75)                                         # juste au-dessus des manches des armures (24,62)
    for s, b in ((1, 'armorRightLeg'), (-1, 'armorLeftLeg')):
        f.boite(b, (s * 0, 9.2, 2.3), (s * 4.6, 12, 2.7), 'arriere devant', 'pan_bas'); f.boite(b, (s * 4.2, 9.2, -2.6), (s * 4.6, 12, 2.4), 'droite gauche', 'pan_cote'); f.boite(b, (s * 1.9, 9.2, -2.72), (s * 4.6, 12, -2.4), 'devant arriere', 'pan_av')
        for i, y in enumerate((12.0, 10.6)): tour(f, b, s * 2.35, 0, 2.35, 2.78, y, 1.8, ('devant', 'droite' if s > 0 else 'gauche', 'arriere'), K, 13, .35 * (i % 2), L=3.6, bornes=('devant', -2.3, 2.3))
    capuche(f, K); franges(f, K, lambda o, p: not (abs(p[0]) < 2.6 and p[2] < 0 and p[1] < 25) and p[1] > 12); semis(f, .72, lambda o, p: not (abs(p[0]) < 2.3 and p[2] < 0 and p[1] < 25) and p[1] > 9.5); return f


def franges(f, K, garder=None):
    """Seconde couche : longues bandes plus écartées, posées en quinconce, qui débordent du corps et cassent le contour."""
    A = [(ZONE('devant' if z < 0 else 'arriere', (x, y, z)) if y > 14 else 'armorBody', (x, y, z), 0 if z < 0 else 180) for y in (23.4, 19.0, 14.8) for x in (-3.6, -.6, 2.4) for z in (-2.9, 2.9)] + [(ZONE('droite', (0, y, z)) if y > 14 else 'armorBody', (s * 4.9, y, z), 90 * s) for y in (21.0, 16.6) for z in (-1.0, 1.4) for s in (1, -1)]
    for s, b in ((1, 'armorRightArm'), (-1, 'armorLeftArm')):
        A += [(bande_bras(b, y), (s * 8.8, y, z), 90 * s) for y, z in ((24.2, -1.4), (24.0, 1.2), (21.6, 0.2), (19.2, -1.2), (18.8, 1.5))] + [(bande_bras(b, y), (s * x, y, z), 0 if z < 0 else 180) for y, x in ((23.2, 6.6), (19.4, 7.4)) for z in (-2.8, 2.8)]
        l = 'armorRightLeg' if s > 0 else 'armorLeftLeg'; A += [(l, (s * 4.9, y, z), 90 * s) for y, z in ((11.4, -1), (8.6, 1.2), (6.2, -.6))] + [(l, (s * 2.6, y, z), 0 if z < 0 else 180) for y in (10.8, 7.0) for z in (-2.9, 2.9)]
    A += [('armorHead_top', (s * 5.0, 32.6, z), 90 * s) for s in (1, -1) for z in (-3.2, -.6, 2.4)] + [('armorHead_top', (s * 5.0, 29.4, z), 90 * s) for s in (1, -1) for z in (-1.6, 1.4)] + [('armorHead_top', (x, 32.6, 5.1), 180) for x in (-3.4, 0, 3.4)] + [('armorHead_top', (x, 29.0, 5.1), 180) for x in (-2, 2)]
    for o, p, c in A:
        if garder and not garder(o, p): continue
        f.carte(o, np.array(p) + f.r.uniform(-.4, .4, 3) * (1, 1, .2), c + f.r.uniform(-30, 30), f.r.uniform(24, 40), f.r.uniform(-24, 24), K(p), L=f.r.uniform(4.0, 5.6), poids=.6)


def semis(f, feuilles=.55, garder=None):
    """Herbes dressées, bouquets de feuilles et brindilles piqués partout : c'est eux qui cassent la silhouette."""
    A = []
    for y in (22.8, 20.6, 18.2, 15.8, 13.2):
        z_ = 'armorBody_chest' if y > 14 else 'armorBody', 'armorBody_back' if y > 14 else 'armorBody'
        for x in (-3.4, -1.2, 1.2, 3.4): A += [(z_[0], (x, y, -2.9), 0), (z_[1], (x, y, 2.9), 180)]
        for z in (-1.2, 1.2): A += [(z_[z > 0], (4.9, y, z), 90), (z_[z > 0], (-4.9, y, z), -90)]
    for s, b in ((1, 'armorRightArm'), (-1, 'armorLeftArm')):
        for y in (23.6, 20.8, 17.6):
            o = bande_bras(b, y); A += [(o, (s * 8.75, y, z), 90 * s) for z in (-1.3, 1.3)] + [(o, (s * 6.2, y, -2.8), 0), (o, (s * 6.2, y, 2.8), 180)]
        l = 'armorRightLeg' if s > 0 else 'armorLeftLeg'
        for y in (10.6, 7.6, 5.2): A += [(l, (s * 2.4, y, -2.9), 0), (l, (s * 2.4, y, 2.9), 180), (l, (s * 4.85, y, 0), 90 * s)]
    for y in (31.0, 28.2):
        o = 'armorHead_top'; A += [(o, (s * 5.1, y, z), 90 * s) for z in (-1.6, 1.4, 3.6) for s in (1, -1)] + [(o, (x, y, 5.2), 180) for x in (-3.0, 0, 3.0)]
    for x, z in ((-3, -3), (3, -2.5), (-2.6, 2.6), (2.8, 3), (0, .5), (0, -4)): A.append(('armorHead_top', (x, 33.1, z), math.degrees(math.atan2(x, -z))))
    for o, p, c in A:
        if garder and not garder(o, p): continue
        u = f.r.random(); q = np.array(p) + f.r.uniform(-.5, .5, 3) * (1, 1, .3); toit = p[1] >= 33
        if u < feuilles: f.carte(o, q, c + f.r.uniform(-20, 20), 60 if toit else 20 + f.r.uniform(0, 18), f.r.uniform(-30, 30), 'feuilles%d' % f.r.integers(0, 4) if u < feuilles * .6 else 'tas%d' % f.r.integers(0, 3))
        elif u < .94 or toit: f.carte(o, q, c + f.r.uniform(-25, 25), (4 if toit else 12) + f.r.uniform(0, 18), f.r.uniform(-28, 28), 'herbe%d' % f.r.integers(0, 3), haut=True)
        else: f.carte(o, q, c + f.r.uniform(-40, 40), 14, f.r.uniform(-30, 30), 'brindille', haut=True)


# ------------------------------------------------------------------------------------------------ écriture
def filet(k, w, l, g):
    """Dessous : grandes taches de camouflage en brins serrés, quelques bandes peintes. De loin, c'est lui qui porte les couleurs : le jeu ne dessine plus que quelques cartes."""
    nom, face = k; h = hash_(nom + face); r = np.random.default_rng(h % 9999); y, x = np.mgrid[0:l, 0:w]
    def n(q, t): a = np.random.default_rng(q).random((l // t + 3, w // t + 3)); i, j = y // t, x // t; u, v = (y % t) / t, (x % t) / t; return (a[i, j] * (1 - v) + a[i, j + 1] * v) * (1 - u) + (a[i + 1, j] * (1 - v) + a[i + 1, j + 1] * v) * u
    M = np.stack([n(g * 31 + m + h % 997, 13) + .3 * n(g * 77 + m, 5) for m in range(3)]).argmax(0); R = np.zeros((l, w), int)
    for u in range(w):                                                              # brins pendus, tous de longueurs différentes : jamais de lignes qui se croisent en carreaux
        v = -int(r.integers(0, 9))
        while v < l: n_ = int(r.integers(5, 15)); R[max(0, v):max(0, v + n_), u] = int(r.choice((-1, 0, 0, 0, 1))); v += n_
    if nom == 'sangle': return np.full((l, w), 5), np.where(y % 6 == 0, 1, np.where(np.abs(x - w // 2) < 5, 2, 0)), None
    for _ in range(max(2, w * l // 420)): X, Y, m = int(r.integers(0, w)), int(r.integers(0, l)), int(r.integers(0, 4)); q = (np.abs(x - X) < 2) & (y >= Y) & (y < Y + int(r.integers(7, 15))); M = np.where(q, m, M); R = np.where(q, np.where(x - X == 1, -1, 0), R)
    return M, R, None


def dessiner(k, milieu, M, R):
    """Image d'une carte : le dessin propre au milieu s'il en a un (« feuilles », « tas », « herbe », « brindille »), sinon celui de la forêt."""
    nom = k.rstrip('0123456789'); f = milieu.get('dessin', {}).get(nom)
    if f: f(int(k[len(nom):] or 0), M, R)
    else: GENRES[k][0](M, R)


def ecrire(f, milieu, racine, geo, image, forme=True):
    """milieu : {0..6 : Rampe, « apres » : retouche d'une carte}. Range les images (même place pour tous les milieux), peint, écrit le modèle."""
    noms = sorted(f.im, key=lambda k: (-f.im[k][1], -f.im[k][0], str(k))); W = 256; x = y = h = 0; pl = {}
    for k in noms:
        w, l = f.im[k]
        if x + w + 2 > W: x, y, h = 0, y + h, 0
        pl[k] = (x + 1, y + 1); x += w + 2; h = max(h, l + 2)
    H = -(-(y + h) // 32) * 32; im = np.zeros((H, W, 4), np.uint8)
    for k, (x, y) in pl.items():
        w, l = f.im[k]; rgb = np.zeros((l, w, 3))
        if isinstance(k, str):
            M, R = np.full((l, w), -1, int), np.zeros((l, w), int); dessiner(k, milieu, M, R)
            if 'apres' in milieu: milieu['apres'](k, M, R)
        else: M, R, _ = filet(k, w, l, f.g)
        for m in range(7):
            q = M == m
            if q.any(): r = milieu[m]; rgb[q] = r(r.base + R)[q]
        a = im[y:y + l, x:x + w]; a[..., :3] = np.clip(rgb, 0, 255); a[..., 3] = np.where(M >= 0, 255, 0)
        if (M < 0).any() and (M >= 0).any(): a[M < 0, :3] = rgb[M >= 0].mean(0)
    p = racine / f'textures/armor/{image}.png'; p.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(im).save(p, optimize=True)
    if not forme: return W, H
    N = {"devant": "north", "arriere": "south", "droite": "east", "gauche": "west", "haut": "up", "bas": "down"}; B = []; r4 = lambda v: [round(float(q), 4) + 0.0 for q in v]
    for o in list(OS) + sorted(k for k in f.os if k not in OS):
        C = []; L = f.os.get(o, []); c = [q for q in L if q[0] == 'c']; al = np.random.default_rng(5); c = [c[i] for i in np.argsort([-q[8] + al.random() * .5 for q in c])] if c else c
        for _, a, z, faces, nom in (q for q in L if q[0] == 'b'): C.append({"origin": r4((-z[0], a[1], a[2])), "size": r4(z - a), "uv": {N[k]: {"uv": list(pl[f.comme.get((nom, k), (nom, k))]), "uv_size": list(f.im[f.comme.get((nom, k), (nom, k))])} for k in faces}})
        for _, p, cap, tilt, rou, gen, w, l, _p, haut in c:
            M = Ry(-cap) @ Rx(-tilt if haut else tilt) @ Rz(rou)                      # à plat devant (-z), pend de p ; le bas s'écarte du corps
            ry = math.asin(max(-1, min(1, -M[2, 0]))); rx, rz = math.atan2(M[2, 1], M[2, 2]), math.atan2(M[1, 0], M[0, 0]); W_, H_ = GENRES[gen][1:3]; x, y = pl[gen]
            C.append({"origin": r4((-p[0] - w / 2, p[1] - (0 if haut else l), p[2])), "size": r4((w, l, 0)), "pivot": r4((-p[0], p[1], p[2])), "rotation": r4((-math.degrees(rx), -math.degrees(ry), math.degrees(rz))), "uv": {"north": {"uv": [x, y], "uv_size": [W_, H_]}}})
        rac = o.split('_')[0]; B.append({"name": o, **({"parent": rac} if o != rac else {}), "pivot": list(PIV[rac]), "cubes": C})
    d = {"identifier": "geometry." + geo, "texture_width": W, "texture_height": H, "visible_bounds_width": 4, "visible_bounds_height": 4, "visible_bounds_offset": [0, 1.5, 0]}
    q = racine / f'geo/{geo}.geo.json'; q.parent.mkdir(parents=True, exist_ok=True); q.write_text(json.dumps({"format_version": "1.12.0", "minecraft:geometry": [{"description": d, "bones": B}]}, separators=(",", ":")) + "\n", encoding='utf-8', newline='\n')
    return W, H
