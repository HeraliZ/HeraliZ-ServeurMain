"""Fourrés du sous-bois (26/12, demande du propriétaire : dans une forêt, on ne doit pas voir ni tirer sur 500 mètres). Chacun cache vraiment un joueur derrière lui, à toutes les
distances : un cœur de feuillage plein, en murs pliés qui se croisent, et des bouquets penchés autour qui cassent la forme. Trente à cinquante faces de près.

murs : [(x, z, angle, demi-largeur, hauteur, pli, image)] en blocs et en degrés, pli : angle entre les deux moitiés ; bouquets : (combien, image, demi-grandeur) posés comme des écailles
sur l'ellipsoïde volume = (x, y, z, rayon en x, rayon en y, rayon en z) ; eventails : (combien, rayon, penché, demi-largeur, hauteur, clarté), pieds de fougère ; anneau : le cœur plein, à quatre pans."""
import math

import numpy as np

from arbres_textures import Dessin
from palmes_textures import bruit
from style_sapins import _brin, boucher


# ------------------------------------------------------------------------------------------------ images
def _plein(im, dedans, fond, r):
    """Tout ce qui est à l'intérieur du contour devient plein : c'est ce qui cache."""
    H, L = im.shape[:2]
    im = im.copy()
    m = dedans & (im[..., 3] < 0.5)
    im[m, :3] = np.clip(np.array(fond, float) * (0.80 + 0.45 * bruit(r, (H, L), (4.0, 4.0)))[m][:, None], 0, 1)
    im[m, 3] = 1.0
    return im


def ourler(im, g, part=0.15, bois=None):
    """Bas d'un mur de feuillage : au lieu d'un bord droit posé sur l'herbe, des feuilles qui pendent, inégales, du jour dessous, et quelques tiges qui vont jusqu'au sol."""
    H, L = im.shape[:2]
    r = np.random.default_rng(g + 300)
    n = bruit(r, (4, L), (1.0, 7.0))[0] * 0.65 + bruit(r, (4, L), (1.0, 2.2))[0] * 0.35
    n = (n - n.min()) / max(float(np.ptp(n)), 1e-6)
    coupe = H - np.round(H * part * (0.12 + 1.05 * n)).astype(int)
    im = im.copy()
    vide = np.arange(H)[:, None] >= coupe[None]
    tige = np.zeros(L, bool)
    x = r.uniform(3, 8)
    while x < L - 3:
        tige[int(x):int(x) + (2 if r.random() < 0.6 else 1)] = True
        x += r.uniform(7, 14)
    b = np.array(bois or (0.24, 0.18, 0.12))
    m = vide & tige[None]
    im[m, :3] = (b * r.uniform(0.75, 1.15, L)[None, :, None] * np.ones((H, 1, 1)))[m]
    im[m, 3] = 1.0
    im[vide & ~tige[None], 3] = 0.0
    return im


def masse(L, H, g, C, profil, feuille=(4.0, 5.4), large=0.80, grappe=9.0, feuilles=20, neige=0.0, bois=None, tiges=0, baies=None, fond=0.62, dehors=1.0):
    """Mur de feuillage : profil(t) = hauteur (0 à 1) selon la largeur (0 à 1). Des grappes de feuilles, claires dessus et sombres dessous, chacune devant celle du dessus."""
    r = np.random.default_rng(g)
    D = Dessin(L, H)
    C = [np.array(k, float) for k in C]
    ph = r.uniform(0, 6.28, 3)
    haut = lambda x: H - (H - 3) * float(np.clip(profil(min(1.0, max(0.0, x / L))) * (1 + 0.05 * math.sin(x * 0.21 + ph[0]) + 0.05 * math.sin(x * 0.47 + ph[1])), 0, 1))  # noqa: E731
    v_tige = 0.55
    for i in range(tiges):                                               # tiges qui sortent du feuillage, en bas et en haut
        x = L * (0.5 + (i + 0.5 - tiges / 2) / tiges * 0.55)
        b = x + (x - L / 2) * r.uniform(0.35, 0.75)
        D.tige([(x, H), ((x + b) / 2, H * 0.55), (b, haut(b) + r.uniform(-2, 8))], 1.6, 0.7, bois, v_tige + (0.8 if i % 3 == 0 else 0.0))
    centres = []
    for y in np.arange(H + 2, 0, -grappe * 0.72):
        for x in np.arange(grappe * 0.2, L, grappe * 1.02):
            u, v = x + r.normal(0, grappe * 0.28), y + r.normal(0, grappe * 0.22)
            if min(u, L - u) > grappe * (0.42 + 0.35 * math.sin(v * 0.19 + ph[2])) and v > haut(u) + grappe * 0.34:
                centres.append((u, v))
    for u, v in centres:
        q, ton = grappe * r.uniform(0.60, 0.90), r.normal(0, 0.10) + 0.20 * (1 - v / H) - 0.13
        n = int(feuilles * (q / grappe) ** 2 * 1.5)
        for i in range(n):
            a, k = r.uniform(0, 6.28), q * math.sqrt(r.random()) * dehors
            x, y, l = u + math.cos(a) * k, v + math.sin(a) * k, r.uniform(*feuille)
            dessus = -math.sin(a) * k / q
            t = float(np.clip(0.46 + ton + 0.48 * dessus + r.normal(0, 0.09), 0, 1))
            col = C[0] + (C[1] - C[0]) * min(1, t * 2) if t < 0.5 else C[1] + (C[2] - C[1]) * (t - 0.5) * 2
            if neige and dessus > 0.62 - neige + r.normal(0, 0.16):
                col = np.array([0.93, 0.95, 0.99]) * r.uniform(0.92, 1.03)
            D.forme(x - math.cos(a) * l * 0.4, y - math.sin(a) * l * 0.4, a + r.normal(0, 0.8), l, l * large, col, v / H * 2 + 0.30 * dessus + r.uniform(0, 0.25), pli=0.24, base=0.84, pointe=0.6, rond=0.5)
        if baies and r.random() < baies[1]:
            for i in range(int(r.integers(2, 5))):
                D.boule(u + r.normal(0, 2.2), v + r.normal(0, 1.8), baies[2], np.array(baies[0]) * r.uniform(0.8, 1.1), 4.0)
    im = boucher(D.finir(seuil=0.40, fond=C[0] * fond), C[0] * fond, 4, 4)
    X = np.array([haut(x + 0.5) for x in range(L)])
    Y = np.arange(H)[:, None]
    marge = grappe * 0.55
    dedans = (Y > X[None] + marge * 1.2) & (np.arange(L)[None] > marge * 1.9) & (np.arange(L)[None] < L - marge * 1.9)
    return _plein(im, dedans, C[0] * fond, r)


def ronces(L, H, g, C, bois=(0.36, 0.20, 0.17)):
    """Roncier : un dôme bas de feuilles en trois folioles, et de longues tiges épineuses qui se courbent par-dessus ; quelques mûres."""
    r = np.random.default_rng(g)
    im = masse(L, H, g, C, lambda t: 0.74 * (1 - abs(2 * t - 1) ** 2.6) ** 0.55 + 0.02, feuille=(3.8, 5.2), large=0.70, grappe=8.0, feuilles=17, baies=((0.16, 0.07, 0.13), 0.10, 1.25))
    D = Dessin(L, H)
    C = [np.array(k, float) for k in C]
    for i in range(9):
        c = 1 if i % 2 else -1
        x0, x1 = L * r.uniform(0.28, 0.72), 0
        x1 = float(np.clip(x0 + c * L * r.uniform(0.25, 0.48), 3, L - 3))
        top, fin = H * r.uniform(0.04, 0.26), H * r.uniform(0.45, 0.85)
        pts = [(x0 + (x1 - x0) * t, H * 0.75 * (1 - t) ** 2 + 2 * t * (1 - t) * (2 * top - H * 0.30) + fin * t * t) for t in np.linspace(0, 1, 9)]
        D.tige(pts, 1.0, 0.55, bois, 1.0)
        for k, (x, y) in enumerate(pts[1:]):
            a0 = math.atan2(y - pts[k][1], x - pts[k][0])
            for da in (-1.1, 0.0, 1.1):
                a = a0 + (1.35 if k % 2 else -1.35) + da * 0.75
                t = float(np.clip(0.62 + r.normal(0, 0.14), 0, 1))
                D.forme(x, y, a, r.uniform(3.8, 5.2), 3.2, C[1] + (C[2] - C[1]) * max(0, t - 0.4) * 1.6, 2.0 + r.uniform(0, 0.3), pli=0.26, base=0.8, pointe=0.6, rond=0.45)
    arc = D.finir(seuil=0.38, fond=C[0] * 0.6)
    p = arc[..., 3] > 0.5
    im[p] = arc[p]
    return im


def sapinet(L, H, g, C, neige=False):
    """Jeune sapin entier, vu de côté : étages de rameaux qui tombent puis remontent, serrés jusqu'au sol ; plein au milieu."""
    r = np.random.default_rng(g)
    D = Dessin(L, H)
    C = [np.array(k, float) for k in C]
    c, y, cote = L / 2, 4.0, 1
    demi = lambda v: 1.5 + (L / 2 - 2.5) * min(1.0, (v / H) ** 0.82 * 1.04)  # noqa: E731
    while y < H + 3:
        for w in (cote, -cote):
            l = demi(y) * r.uniform(0.70, 1.06)
            a = math.pi / 2 - w * (1.10 + 0.22 * r.random() - 0.10 * y / H)
            z, cl = y / H * 3 + r.uniform(0, 0.2), r.normal(0.0, 0.06)
            for s in np.arange(2.5, l * 0.95, 3.4):
                for q in (-1, 1):
                    _brin(D, r, c + math.cos(a) * s, y + math.sin(a) * s, a + q * r.uniform(0.45, 0.85), (2.4 + 0.20 * l) * (1.05 - 0.6 * s / l), C, z - 0.05, clair=cl - 0.16 + 0.34 * s / l, pousse=0.35, fin=0.6, aiguille=(2.0, 3.0))
            _brin(D, r, c, y, a, l, C, z, clair=cl + 0.02, pousse=0.5, courbe=-w * -0.42, aiguille=(2.1, 3.1))
        cote = -cote
        y += r.uniform(5.0, 7.4) * (0.75 + 0.45 * y / H)
    _brin(D, r, c, 9, -math.pi / 2, 8, C, 9.0, clair=0.12, pousse=0.6)
    im = boucher(D.finir(seuil=0.36, fond=C[0] * 0.6), C[0] * 0.75, 2, 5)
    Y, X = np.mgrid[0:H, 0:L]
    im = _plein(im, (np.abs(X + 0.5 - c) < np.array([demi(v) for v in range(H)])[:, None] * 0.62 - 1.0) & (Y > 5), C[0] * 0.80, r)
    if neige:
        im = enneige(im, g, 0.62)
    return im


def enneige(im, g, part, epais=3):
    """Neige sur ce qui regarde le ciel : le dessus de chaque paquet clair, et le haut du contour."""
    H, L = im.shape[:2]
    r = np.random.default_rng(g + 60)
    p = im[..., 3] > 0.5
    n = bruit(r, (H, L), (5.0, 8.0)) * 0.6 + bruit(r, (H, L), (2.0, 3.0)) * 0.4
    vide = np.pad(~p, ((epais, 0), (0, 0)))[:H]                            # rien juste au-dessus
    clair = im[..., :3].mean(2) - np.pad(im[..., :3].mean(2), ((0, 3), (0, 0)), mode="edge")[3:]      # plus clair que trois points plus bas : le dessus d'un paquet
    m = p & ((vide & (n > 0.25)) | ((clair > 0.05) & (n > 1 - part)))
    im = im.copy()
    im[m, :3] = np.array([0.93, 0.95, 0.99]) * (0.90 + 0.12 * n[m])[:, None]
    return im


def _fronde_dessin(D, r, x, y, a, l, C, z, clair, courbe=0.0, large=0.30):
    """Une fronde : l'axe, et des folioles par paires, de plus en plus courtes."""
    s = 0.0
    while s < l:
        t = s / l
        b = a + courbe * t
        q = l * large * (1 - t) ** 0.75 * min(1.0, 0.35 + t * 4) + 1.2
        k = float(np.clip(0.42 + clair + 0.18 * t + r.normal(0, 0.07), 0, 1))
        col = C[0] + (C[1] - C[0]) * min(1, k * 2) if k < 0.5 else C[1] + (C[2] - C[1]) * (k - 0.5) * 2
        for w in (-1, 1):
            D.forme(x, y, b + w * 1.12, q, 2.5, col * (1.06 if w * math.cos(b) < 0 else 0.90), z + 0.01 * s, pli=0.20, base=0.80, pointe=0.8, rond=0.35)
        x, y, s = x + math.cos(b) * 1.9, y + math.sin(b) * 1.9, s + 1.9
    return x, y


def fougeraie(L, H, g, C):
    """Mur de grandes fougères : frondes en éventail depuis plusieurs pieds, serrées ; plein en bas et au milieu."""
    r = np.random.default_rng(g)
    D = Dessin(L, H)
    C = [np.array(k, float) for k in C]
    n = max(3, int(L / 13))
    lot = []
    for i in range(n):
        x = L * (i + 0.5) / n + r.normal(0, 1.5)
        bord = 1 - 0.40 * abs(2 * x / L - 1) ** 2
        for k in range(9):
            a = -math.pi / 2 + (k - 4) * 0.27 + r.normal(0, 0.08)
            lot.append((x, H + 1, a, H * bord * r.uniform(0.72, 1.02) * (1 - 0.10 * abs(k - 4) / 4), (1 if a > -math.pi / 2 else -1) * r.uniform(0.35, 0.85), r.random()))
    lot.sort(key=lambda q: q[5])
    for i, (x, y, a, l, cb, z) in enumerate(lot):
        _fronde_dessin(D, r, x, y, a, l, C, i * 0.2, -0.30 + 0.52 * z, courbe=cb, large=0.150)
    im = boucher(D.finir(seuil=0.38, fond=C[0] * 0.6), C[0] * 0.48, 2, 5)
    Y, X = np.mgrid[0:H, 0:L]
    return _plein(im, Y > H * (0.42 + 0.50 * np.abs(2 * (X + 0.5) / L - 1) ** 2.4), C[0] * 0.48, r)


def eventail(L, H, g, C):
    """Pied de fougère : des frondes en éventail, du ras du sol vers le haut, séparées au bout."""
    r = np.random.default_rng(g)
    D = Dessin(L, H)
    C = [np.array(k, float) for k in C]
    ordre = r.permutation(11)
    for i, k in enumerate(ordre):
        u = (k - 5) / 5
        a = -math.pi / 2 + u * 1.12 + r.normal(0, 0.05)
        l = min(H * 0.98 / max(math.cos(u * 0.95), 0.4), L * 0.62) * r.uniform(0.86, 1.02) * (1 - 0.10 * abs(u))
        _fronde_dessin(D, r, L / 2 + u * 4, H + 1, a, l, C, i * 0.3, -0.26 + 0.05 * i, courbe=u * 0.75 + r.normal(0, 0.12), large=0.175)
    return boucher(D.finir(seuil=0.38, fond=C[0] * 0.6), C[0] * 0.5, 2, 5)


def epines(L, H, g, C, profil, bois, feuille=(2.2, 3.4)):
    """Buisson sec : un fouillis de rameaux clairs, quelques feuilles, plein au milieu."""
    r = np.random.default_rng(g)
    C = [np.array(k, float) for k in C]
    im = masse(L, H, g, C, profil, feuille=feuille, large=0.42, grappe=8.0, feuilles=13, fond=0.70)
    D = Dessin(L, H)
    bois = np.array(bois, float)

    def rameau(x, y, a, l, q, z):
        pts = [(x, y)]
        for _ in range(5):
            a += r.normal(0, 0.22)
            x, y = x + math.cos(a) * l / 5, y + math.sin(a) * l / 5
            pts.append((x, y))
        D.tige(pts, q, q * 0.55, bois * r.uniform(0.75, 1.15), z)
        if l > 9:
            for p in pts[1:]:
                rameau(p[0], p[1], a + r.choice([-1, 1]) * r.uniform(0.4, 1.0), l * r.uniform(0.35, 0.60), q * 0.62, z + 0.1)
    for i in range(13):
        t = (i + 0.5) / 13
        rameau(L * (0.35 + 0.30 * t), H, -math.pi / 2 + (t - 0.5) * 2.3 + r.normal(0, 0.1), H * r.uniform(0.70, 0.98), 1.25, i * 0.01)
    ra = D.finir(seuil=0.46, fond=bois * 0.5)
    p = ra[..., 3] > 0.5
    haut = np.array([H - (H - 3) * profil((x + 0.5) / L) for x in range(L)])
    p &= np.arange(H)[:, None] > haut[None] - 5
    im[p] = ra[p]
    return im


def plumet(L, H, g, C):
    """Rameaux de cyprès dressés, serrés, en flammes."""
    r = np.random.default_rng(g)
    D = Dessin(L, H)
    C = [np.array(k, float) for k in C]
    for i in range(22):
        t = r.random()
        x, y = L * (0.5 + (t - 0.5) * 0.80), H * r.uniform(0.30, 1.0)
        a = -math.pi / 2 + (t - 0.5) * 0.55 + r.normal(0, 0.08)
        l, cl = min(y - 2, H * r.uniform(0.26, 0.52)), r.normal(-0.02, 0.09)
        for s in np.arange(2, l * 0.9, 3.4):
            for q in (-1, 1):
                _brin(D, r, x + math.cos(a) * s, y + math.sin(a) * s, a + q * r.uniform(0.35, 0.62), (2.2 + 0.20 * l) * (1.05 - 0.75 * s / l), C, y / H - 0.02, clair=cl - 0.10 + 0.24 * s / l, pousse=0.35, aiguille=(1.8, 2.7), fin=0.6)
        _brin(D, r, x, y, a, l, C, y / H, clair=cl + 0.05, pousse=0.4, aiguille=(1.9, 2.8))
    return boucher(D.finir(seuil=0.36, fond=C[0] * 0.6), C[0] * 0.70, 3, 5)


DOME = lambda p, h=1.0: lambda t: h * (1 - abs(2 * t - 1) ** p) ** (1 / p * 1.25) + 0.02  # noqa: E731
COULEURS = {
    "noisetier": ((0.165, 0.265, 0.105), (0.36, 0.50, 0.19), (0.60, 0.72, 0.32)), "ronce": ((0.13, 0.215, 0.10), (0.285, 0.41, 0.17), (0.50, 0.62, 0.28)),
    "houx": ((0.065, 0.135, 0.075), (0.15, 0.275, 0.125), (0.40, 0.54, 0.30)), "haie": ((0.145, 0.235, 0.10), (0.32, 0.445, 0.18), (0.54, 0.655, 0.29)),
    "sapinet": ((0.115, 0.205, 0.125), (0.29, 0.435, 0.235), (0.55, 0.675, 0.35)), "fougere": ((0.175, 0.285, 0.095), (0.42, 0.585, 0.19), (0.67, 0.80, 0.32)),
    "genevrier": ((0.105, 0.175, 0.125), (0.24, 0.35, 0.235), (0.43, 0.54, 0.36)), "tamaris": ((0.235, 0.26, 0.15), (0.455, 0.475, 0.28), (0.67, 0.66, 0.42)),
    "epines": ((0.27, 0.215, 0.13), (0.50, 0.415, 0.255), (0.72, 0.62, 0.41)),
}


def poser(P):
    from style_sapins import paquet
    K = COULEURS
    P.poser("noisetier", ourler(masse(104, 86, 201, K["noisetier"], DOME(3.0), feuille=(5.0, 6.8), large=0.92, grappe=11.0, feuilles=17, bois=(0.38, 0.29, 0.20), tiges=6), 978, bois=(0.33, 0.25, 0.17)))
    P.poser("ronce", ourler(ronces(116, 58, 202, K["ronce"]), 535, bois=(0.30, 0.17, 0.14)))
    P.poser("houx", ourler(masse(68, 86, 203, K["houx"], lambda t: max(0.02, 1 - abs(2 * t - 1) ** 1.9) ** 0.72, feuille=(3.8, 5.0), large=0.56, grappe=8.5, feuilles=20, baies=((0.78, 0.10, 0.07), 0.24, 1.35)), 452))
    P.poser("haie", ourler(masse(116, 66, 204, K["haie"], lambda t: (0.84 + 0.10 * math.sin(t * 17.0 + 0.6) + 0.06 * math.sin(t * 41.0)) * min(1.0, 9 * min(t, 1 - t) + 0.45), feuille=(2.9, 4.0), large=0.74, grappe=8.5, feuilles=26, baies=((0.70, 0.16, 0.10), 0.07, 1.1), bois=(0.33, 0.27, 0.21), tiges=5), 407, bois=(0.29, 0.23, 0.17)))
    P.poser("haie_bout", ourler(masse(56, 66, 212, K["haie"], lambda t: (0.85 + 0.10 * math.sin(t * 9.0 + 2.0)) * min(1.0, 5 * min(t, 1 - t) + 0.40), feuille=(2.9, 4.0), large=0.74, grappe=8.5, feuilles=26), 944, bois=(0.29, 0.23, 0.17)))
    P.poser("sapinet", sapinet(54, 86, 205, K["sapinet"]))
    P.poser("sapinet_neige", sapinet(54, 86, 206, K["sapinet"], True))
    P.poser("fougeraie", ourler(fougeraie(98, 54, 207, K["fougere"]), 951, bois=(0.20, 0.24, 0.09)))
    P.poser("eventail", eventail(66, 48, 208, K["fougere"]))
    P.poser("genevrier", ourler(masse(98, 70, 209, K["genevrier"], DOME(2.6), feuille=(3.0, 4.4), large=0.30, grappe=9.0, feuilles=30, neige=0.42), 967))
    P.poser("tamaris", ourler(masse(94, 76, 210, K["tamaris"], DOME(2.8), feuille=(3.2, 5.0), large=0.26, grappe=9.0, feuilles=26, bois=(0.40, 0.29, 0.22), tiges=7), 753, bois=(0.34, 0.25, 0.18)))
    P.poser("cypres_b", plumet(44, 60, 213, ((0.105, 0.20, 0.12), (0.25, 0.385, 0.21), (0.44, 0.57, 0.31))))
    P.poser("epines", ourler(epines(84, 56, 211, K["epines"], DOME(2.4), (0.62, 0.52, 0.38)), 644, bois=(0.46, 0.37, 0.26)))
    for k, n, f in (("noisetier", 221, dict(feuille=(5.0, 6.6), large=0.92, nb=30)), ("ronce", 222, dict(feuille=(3.8, 5.0), large=0.70)), ("houx", 223, dict(feuille=(3.8, 4.8), large=0.56, nb=54)),
                    ("haie", 224, dict(feuille=(2.9, 3.9), large=0.74, nb=60)), ("genevrier", 225, dict(feuille=(3.0, 4.2), large=0.30, nb=84)), ("tamaris", 226, dict(feuille=(3.2, 4.8), large=0.26, nb=84)),
                    ("epines", 227, dict(feuille=(2.4, 3.6), large=0.42, nb=62))):
        im = paquet(52, n, K[k], grappes=8, **f)
        im = enneige(im, n, 0.55) if k == "genevrier" else im
        p = im[..., 3] > 0.5
        y, x = np.nonzero(p.sum(1) > 1)[0], np.nonzero(p.sum(0) > 1)[0]
        P.poser(k + "_b", im[y[0]:y[-1] + 1, x[0]:x[-1] + 1])


# ------------------------------------------------------------------------------------------------ formes
def _mur(m, P, r, x, z, angle, demi, haut, pli, image, niveau, sombre=1.0):
    """Mur de feuillage debout, plié en son milieu : deux moitiés, jamais un X tout droit. De loin, d'un seul tenant."""
    X, Y, L, H = P.lieux[image]
    c = np.array([8 + 16 * x, -1.0, 8 + 16 * z])
    pen = np.array([r.normal(0, 0.07), 0, r.normal(0, 0.07)]) * haut * 16
    h = np.array([0, haut * 16 + 1.0, 0]) + pen
    u0, u1 = (X, X + L) if r.random() < 0.5 else (X + L, X)
    um = (u0 + u1) / 2
    bouts = [np.array([math.sin(math.radians(angle + s * pli / 2)), 0, math.cos(math.radians(angle + s * pli / 2))]) * demi * 16 * s for s in (-1, 1)]
    vc = lambda a, b: np.array([[b], [a], [a], [b]]) * sombre * np.ones((4, 3))  # noqa: E731
    if niveau:
        a, b = c + bouts[0], c + bouts[1]
        m.feuille([a + h, a, b, b + h], [(u0, Y), (u0, Y + H), (u1, Y + H), (u1, Y)], vc(0.72, 1.06), envers=0.98, opaque=0.8)
        return
    m.feuille([c + bouts[0] + h, c + bouts[0], c, c + h], [(u0, Y), (u0, Y + H), (um, Y + H), (um, Y)], vc(0.72, 1.06), envers=0.98, opaque=0.8)
    m.feuille([c + h, c, c + bouts[1], c + bouts[1] + h], [(um, Y), (um, Y + H), (u1, Y + H), (u1, Y)], vc(0.72, 1.06), envers=0.98, opaque=0.8)


def _anneau(m, P, r, forme, niveau):
    """Mur de feuillage fermé, à six pans (quatre de loin), un peu plus étroit en haut : il cache ce qui est dedans et derrière, sans lame qui dépasse."""
    q = forme["anneau"]
    if "sommets" in q:                                                   # haie : pans donnés, (x, z, image, moitié de l'image du pan qui commence là)
        s = [(x, z) for x, z, _, _ in q["sommets"]]
        im = [(k, h) for _, _, k, h in q["sommets"]]
    else:
        n, R = 4, q["R"] * (1.0 if niveau == 0 else 1.22)
        s = [(math.sin(a) * R * k, math.cos(a) * R * k) for a, k in ((math.radians(q.get("dep", 0)) + 2 * math.pi * i / n, r.uniform(0.92, 1.08)) for i in range(n))]
        im = [(q["image"], i % 2) for i in range(n)]
    ha = [q["haut"] * r.uniform(0.90, 1.03) for _ in s]
    sr, bas = (0.80, -2.0) if niveau == 0 else (0.92, -5.0)                 # de loin, le bas découpé s'enfonce un peu : il doit cacher autant que de près
    for i in range(len(s)):
        a, b, (cle, h) = s[i], s[(i + 1) % len(s)], im[i]
        X, Y, L, H = P.lieux[cle]
        u0, u1 = (X + L * 0.12, X + L / 2) if h == 0 else (X + L / 2, X + L * 0.88)      # sans le bord déchiqueté : les pans se touchent
        if h == 2:
            u0, u1 = X, X + L
        p = [np.array([8 + 16 * c[0] * k, y, 8 + 16 * c[1] * k]) for c, k, y in ((a, sr, ha[i] * 16), (a, 0.74, bas), (b, 0.74, bas), (b, sr, ha[(i + 1) % len(s)] * 16))]
        m.feuille(p, [(u0, Y), (u0, Y + H), (u1, Y + H), (u1, Y)], np.array([[0.98], [0.60], [0.60], [0.98]]) * q.get("clair", 0.90 if niveau == 0 else 1.0) * np.ones((4, 3)), envers=0.90, opaque=0.85)


def bouquets(images):
    """Les bouquets du nouveau style à la place des images d'avant : « hetre0 » -> hetre_p0, hetre_p1."""
    return tuple(k.rstrip("0") + "_p%d" % i for k in images for i in range(2))


def ecailles(m, P, r, n, image, R, centre, axes, etendue=1.48, teinte=1.0, sol=True, jupe=0):
    """n bouquets penchés sur un ellipsoïde (en blocs), du sommet vers le bas : la forme se casse, on voit des paquets de feuilles et du jour entre eux."""
    x, y, z = centre
    ax, ay, az = axes
    dep = r.uniform(0, 6.28)
    for i in range(jupe):                                                # en bas, une couronne régulière de rameaux qui retombent jusqu'au sol : on ne voit plus le pied du cœur
        X, Y, L, H = P.lieux[image if isinstance(image, str) else image[int(r.integers(len(image)))]]
        w = dep + 2 * math.pi * (i + r.uniform(-0.16, 0.16)) / jupe
        d = np.array([math.cos(w), 0, math.sin(w)])
        N = d / np.array([ax, 1.0, az])
        N = N / np.linalg.norm(N)
        q, pen, lac, rou = R * 16 * r.uniform(0.86, 1.06), math.radians(r.uniform(16, 38)), r.uniform(-0.30, 0.30), r.uniform(-0.22, 0.22)
        c = np.array([-N[2], 0, N[0]]) * math.cos(lac) + N * math.sin(lac)
        up = -N * math.sin(pen) + np.array([0, math.cos(pen), 0])
        c, up = c * math.cos(rou) + up * math.sin(rou), -c * math.sin(rou) + up * math.cos(rou)
        Tx, Vy = c * q * L / max(L, H), up * q * H / max(L, H)
        o = np.array([8 + 16 * x, 0, 8 + 16 * z]) + d * np.array([ax, 0, az]) * 16 * r.uniform(0.92, 1.04) + Vy
        co = [o - Tx + Vy, o - Tx - Vy - N * q * 0.18, o + Tx - Vy, o + Tx + Vy - N * q * 0.18]
        e = min(p[1] for p in co) + 0.5
        co = [p - np.array([0, e, 0]) for p in co]
        uv = [(X, Y), (X, Y + H), (X + L, Y + H), (X + L, Y)]
        uv = uv if r.random() < 0.5 else [(2 * X + L - a, b) for a, b in uv]
        m.feuille(co, uv, np.array([[1.02], [0.80], [0.80], [1.02]]) * teinte * r.uniform(0.92, 1.06) * np.ones((4, 3)), envers=0.92, opaque=0.4)
    for i in range(n):
        X, Y, L, H = P.lieux[image if isinstance(image, str) else image[int(r.integers(len(image)))]]
        v = 1 - etendue * (i + 0.5) / n                                 # du sommet au ras du sol
        w = dep + i * 2.399963
        k = math.sqrt(max(0.0, 1 - v * v))
        u = np.array([math.cos(w) * k, v, math.sin(w) * k]) + r.normal(0, 0.07, 3)
        p = np.array([8 + 16 * x, 16 * y, 8 + 16 * z]) + np.array([ax, ay, az]) * 16 * u * r.uniform(0.84, 1.0)
        N = u / np.array([ax, ay, az])
        N = N / np.linalg.norm(N)
        T = np.cross((0, 1.0, 0), N) if abs(N[1]) < 0.95 else np.array([1.0, 0, 0])
        T = T / np.linalg.norm(T)
        S = np.cross(N, T)
        inc, w = math.radians(r.uniform(10, 34)) * (1 if r.random() < 0.7 else -1), r.uniform(-0.5, 0.5)
        T2, S2 = T * math.cos(w) + S * math.sin(w), -T * math.sin(w) + S * math.cos(w)
        V = S2 * math.cos(inc) - N * math.sin(inc)
        F = np.cross(T2, V)
        q = R * 16 * r.uniform(0.85, 1.12)
        Tx, Vy = T2 * q * L / max(L, H), V * q * H / max(L, H)
        pl = 0.42 * q * (1 if F @ N > 0 else -1)
        co = [p - Tx + Vy - F * pl, p - Tx - Vy, p + Tx - Vy - F * pl, p + Tx + Vy]
        e = min(c[1] for c in co) + 1.0
        if sol and e < 0:                                                # jamais sous le sol
            co = [c - np.array([0, e, 0]) for c in co]
        uv = [(X, Y), (X, Y + H), (X + L, Y + H), (X + L, Y)]
        uv = uv if r.random() < 0.5 else [(2 * X + L - a, b) for a, b in uv]
        m.feuille(co, uv, np.ones(3) * teinte * r.uniform(0.93, 1.08) * (1 + r.normal(0, 0.02, 3)), envers=0.94, opaque=0.4)


def fourre(P, forme, g, niveau=0):
    from arbres import Morceau
    r = np.random.default_rng(g)
    m = Morceau()
    if "anneau" in forme:
        _anneau(m, P, r, forme, niveau)
    for i, q in enumerate(forme.get("murs", ())):
        x, z, a, l, h, pli, image = q
        if niveau and forme.get("loin") and i not in forme["loin"]:
            r.random(3)
            continue
        _mur(m, P, r, x, z, a, l, h, pli, image, niveau)
    for (n, image, R), (x, y, z, ax, ay, az) in zip(forme.get("bouquets", ()), forme.get("volumes", ())):
        n, R = (n, R) if niveau == 0 else (max(3, int(round(n * 0.36))), R * 1.50)
        j = min(n - 3, 6) if niveau == 0 else 3
        ecailles(m, P, r, n - j if niveau == 0 else max(2, n - j), image, R, (x, y, z), (ax * 1.05, ay * 1.12, az * 1.05), 1.12, jupe=j)
    for n, R, penche, demi, haut, clair in forme.get("eventails", ()):         # pieds de fougère en couronne, penchés vers dehors
        k = 1.0 if niveau == 0 else 1.45
        n = n if niveau == 0 else max(3, int(round(n * 0.55)))
        X, Y, L, H = P.lieux["eventail"]
        dep = r.uniform(0, 6.28)
        for i in range(n):
            w = dep + 2 * math.pi * (i + r.uniform(-0.18, 0.18)) / n
            d, c = np.array([math.cos(w), 0, math.sin(w)]), np.array([-math.sin(w), 0, math.cos(w)]) * demi * 16 * k * r.uniform(0.9, 1.1)
            p = math.radians(penche + r.normal(0, 5))
            o = np.array([8, -0.5, 8]) + d * R * 16
            h = (d * math.sin(p) + np.array([0, math.cos(p), 0])) * haut * 16 * r.uniform(0.90, 1.06)
            u0, u1 = (X, X + L) if r.random() < 0.5 else (X + L, X)
            m.feuille([o - c + h, o - c, o + c, o + c + h], [(u0, Y), (u0, Y + H), (u1, Y + H), (u1, Y)], np.array([[1.05], [0.62], [0.62], [1.05]]) * clair * r.uniform(0.92, 1.06) * np.ones((4, 3)), envers=0.88, opaque=0.45)
    m.tronc, m.dur, m.rayon, m.pied = [(0, 0, 0)], {}, 0.0, None
    return m


def _bosquet(image, lot):
    """Jeunes sapins serrés : deux murs croisés chacun. lot : [(x, z, demi-largeur, hauteur)]."""
    return [(x, z, a + 31 * i, l, h, 0.0, image) for i, (x, z, l, h) in enumerate(lot) for a in (0, 90)]


FOURRES = {
    "noisetier": [
        dict(anneau=dict(image="noisetier", R=1.12, haut=2.75, dep=8), bouquets=[(17, "noisetier_b", 1.00)], volumes=[(0, 1.20, 0, 1.36, 1.55, 1.36)]),
        dict(anneau=dict(image="noisetier", R=0.95, haut=2.25, dep=40), bouquets=[(14, "noisetier_b", 0.86)], volumes=[(0, 0.98, 0, 1.12, 1.28, 1.12)]),
    ],
    "ronce": [
        dict(anneau=dict(image="ronce", R=1.30, haut=2.40, dep=20), bouquets=[(18, "ronce_b", 0.92)], volumes=[(0, 0.75, 0, 1.55, 1.18, 1.55)]),
        dict(anneau=dict(image="ronce", R=1.02, haut=1.85, dep=50), bouquets=[(14, "ronce_b", 0.78)], volumes=[(0, 0.50, 0, 1.25, 0.98, 1.25)]),
    ],
    "houx": [
        dict(anneau=dict(image="houx", R=0.86, haut=2.60, dep=12), bouquets=[(14, "houx_b", 0.80)], volumes=[(0, 0.90, 0, 0.92, 1.80, 0.92)]),
        dict(anneau=dict(image="houx", R=0.76, haut=2.05, dep=40), bouquets=[(12, "houx_b", 0.70)], volumes=[(0, 0.70, 0, 0.80, 1.36, 0.80)]),
    ],
    "jeune_sapin": [
        dict(murs=_bosquet("sapinet", [(0.0, 0.0, 1.18, 3.0), (0.05, 0.92, 1.00, 2.45), (0.84, -0.50, 1.05, 2.70), (-0.86, -0.46, 1.00, 2.30)])),
        dict(murs=_bosquet("sapinet", [(0.05, 0.42, 1.05, 2.60), (-0.62, -0.32, 0.98, 2.30), (0.60, -0.35, 0.95, 2.15)])),
    ],
    "fougere": [
        dict(anneau=dict(image="fougeraie", clair=0.72, R=0.90, haut=2.55, dep=15), eventails=[(8, 0.62, 44, 1.10, 1.85, 1.0), (6, 0.42, 14, 1.18, 2.55, 1.03)]),
        dict(anneau=dict(image="fougeraie", clair=0.72, R=0.78, haut=2.05, dep=45), eventails=[(7, 0.50, 44, 0.90, 1.50, 1.0), (5, 0.34, 14, 0.98, 2.05, 1.03)]),
    ],
    "haie": [
        dict(anneau=dict(haut=2.35, sommets=[(-1.95, 0, "haie_bout", 0), (-1.40, 0.62, "haie", 0), (0, 0.68, "haie", 1), (1.40, 0.62, "haie_bout", 1), (1.95, 0, "haie_bout", 0), (1.40, -0.62, "haie", 0), (0, -0.68, "haie", 1), (-1.40, -0.62, "haie_bout", 1)]), bouquets=[(13, "haie_b", 0.86), (13, "haie_b", 0.86)], volumes=[(-0.98, 1.0, 0, 1.05, 1.25, 0.86), (0.98, 1.0, 0, 1.05, 1.25, 0.86)]),
        dict(anneau=dict(haut=2.15, sommets=[(-1.40, 0, "haie_bout", 0), (-1.01, 0.58, "haie", 0), (0, 0.64, "haie", 1), (1.01, 0.58, "haie_bout", 1), (1.40, 0, "haie_bout", 0), (1.01, -0.58, "haie", 0), (0, -0.64, "haie", 1), (-1.01, -0.58, "haie_bout", 1)]), bouquets=[(16, "haie_b", 0.82)], volumes=[(0, 0.90, 0, 1.45, 1.20, 0.84)]),
    ],
    "jeune_sapin_neige": [
        dict(murs=_bosquet("sapinet_neige", [(0.0, 0.0, 1.18, 3.0), (-0.10, -0.92, 1.00, 2.55), (0.88, 0.42, 1.02, 2.35), (-0.82, 0.52, 1.05, 2.70)])),
        dict(murs=_bosquet("sapinet_neige", [(-0.05, 0.40, 1.05, 2.55), (0.62, -0.34, 0.97, 2.10), (-0.60, -0.36, 0.97, 2.25)])),
    ],
    "fourre_neige": [
        dict(anneau=dict(image="genevrier", R=1.08, haut=2.35, dep=30), bouquets=[(16, "genevrier_b", 0.92)], volumes=[(0, 0.90, 0, 1.30, 1.36, 1.30)]),
    ],
    "fourre_sec": [
        dict(anneau=dict(image="tamaris", R=1.02, haut=2.55, dep=10), bouquets=[(16, "tamaris_b", 0.94)], volumes=[(0, 1.10, 0, 1.38, 1.52, 1.38)]),
        dict(anneau=dict(image="epines", R=0.98, haut=2.30, dep=45), bouquets=[(13, "epines_b", 0.82)], volumes=[(0, 0.80, 0, 1.18, 1.18, 1.18)]),
    ],
}
TONS = {"noisetier": [(0.97, 0.98, 0.95), (0.87, 0.93, 0.86), (1.0, 0.94, 0.78)], "ronce": [(0.97, 0.98, 0.96), (0.88, 0.93, 0.88), (1.0, 0.92, 0.80)], "houx": [(1.0, 1.0, 1.0), (0.90, 0.95, 0.94)],
        "jeune_sapin": [(0.96, 0.98, 0.96), (0.85, 0.91, 0.92), (1.0, 0.97, 0.82)], "fougere": [(0.97, 0.98, 0.95), (0.88, 0.94, 0.86), (1.0, 0.90, 0.68)], "haie": [(0.97, 0.98, 0.95), (0.88, 0.93, 0.87), (1.0, 0.94, 0.80)],
        "jeune_sapin_neige": [(1.0, 1.0, 1.0), (0.93, 0.95, 1.0)], "fourre_neige": [(1.0, 1.0, 1.0), (0.94, 0.96, 1.0)], "fourre_sec": [(1.0, 1.0, 1.0), (0.92, 0.92, 0.88), (1.0, 0.95, 0.86)]}
TEXTES = {"noisetier": ("Noisetier", "Hazel thicket", "Заросли орешника"), "ronce": ("Ronces", "Brambles", "Заросли ежевики"), "houx": ("Houx", "Holly", "Падуб"), "jeune_sapin": ("Jeunes sapins", "Young spruces", "Молодой ельник"),
          "fougere": ("Grandes fougères", "Tall ferns", "Высокий папоротник"), "haie": ("Haie sauvage", "Wild hedge", "Дикая изгородь"), "jeune_sapin_neige": ("Jeunes sapins enneigés", "Snowy young spruces", "Молодой ельник в снегу"),
          "fourre_neige": ("Fourré enneigé", "Snowy thicket", "Заснеженные заросли"), "fourre_sec": ("Fourré sec", "Dry thicket", "Сухие заросли")}
