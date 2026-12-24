"""Vraies feuilles du 24/12 : à la place des cubes de feuilles, des rameaux ajourés sur de grands plans penchés, plus larges que le bloc.
On voit le ciel, le tronc et les branches à travers ; la silhouette des arbres n'est plus en escalier.

Ici : les images (64 points), le placement de chaque plan (le même calcul que Feuillage.java) et un rendu hors du jeu (découpe nette,
petites versions des images comme Embeddium, brume, compte des couches dessinées par point de l'écran)."""
import math
import sys
from pathlib import Path

import numpy as np
import scipy.ndimage as nd
from numba import njit, prange

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[2] / "visuel_23dec/outils")]
from commun import NS, octets  # noqa: E402
from feuillages import Toile  # noqa: E402
from feuilles24 import ROSE, TONS, tons  # noqa: E402

N, K = 64, 8
CLAIR = 1.06                                                             # clarté la plus forte des poses : rendue par l'image, pas par le sommet


# ================================================================================================ images
def _reduire(a):
    return a.reshape(N, K, N, K).mean((1, 3))


def finir(T, espece, plein=0.5, nettete=1.0, contraste=0.24, degrade=0.0):
    """Toile (512 points) -> image de 64 points : bord net, trous presque transparents (1 sur 255 : au loin, Embeddium garde alors la même
    quantité de feuilles au lieu de l'éclaircir), couleur des trous prise aux feuilles voisines (aucun bord noir ni pâle)."""
    teinte, soleil, ombre, pointe, part = TONS[espece]
    al = _reduire(T.a)
    vis = al >= max(np.quantile(al, 1 - plein), 0.30)
    v, c, f = (_reduire(z * T.a) / np.maximum(al, 1e-3) for z in (T.v, T.c, T.f))
    fleur, bois = vis & (f > 0.75), vis & (f > 0.25) & (f <= 0.75)
    vert = vis & ~fleur & ~bois
    v = np.where(vis, v, v[vis].mean())
    v = v + nettete * (v - nd.gaussian_filter(v, 0.8))
    v = 0.5 + (v - v[vert].mean()) / v[vert].std() * contraste
    y = (np.arange(N) + 0.5) / N
    v = v + degrade * (0.5 - y)[:, None]
    table = [*ombre[-2:], *soleil]
    img = tons(0.12 + 0.88 * np.clip(v, 0, 1), table)
    q = c + 0.6 * (v - 0.5)
    img[vert & (q > np.quantile(q[vert], 1 - part))] = np.array(pointe, float)
    if fleur.any():
        img[fleur] = tons(0.5 + (v[fleur] - v[fleur].mean()) / (v[fleur].std() + 1e-6) * 0.24, ROSE)
    if bois.any():
        img[bois] = np.array((88, 68, 48.0)) * (0.8 + 0.5 * np.clip(v[bois], 0, 1))[:, None]
    ix = nd.distance_transform_edt(~vis, return_distances=False, return_indices=True)
    flou = np.stack([nd.gaussian_filter(img[ix[0], ix[1], k], 1.5) for k in range(3)], -1)
    out = np.where(vis[..., None], img, flou) / np.array(teinte, float) * 255.0 * CLAIR
    return np.dstack([octets(out), np.where(vis, 255, 1).astype(np.uint8)])


def _rameau_epicea(T, r, x, y, a0, l, courbe, ton, aig=(3.4, 5.2), ep=1.5, bois=True):
    """Une tige (points de l'image finale) garnie d'aiguilles des deux côtés ; bout plus clair."""
    s, pas = 0.0, 0.8
    while s < l:
        t = s / l
        a = a0 + courbe * t
        for c in (-1, 1):
            la = r.uniform(*aig) * (1 - 0.55 * t)
            an = a + c * r.uniform(0.50, 0.80)
            T.forme((x + math.cos(an) * la / 2) * K, (y + math.sin(an) * la / 2) * K, an, la * K, ep * K, ton + 0.22 * t + r.normal(0, 0.05),
                    0.3 * (t + r.normal(0, 0.4)), relief=0.12, nervure=0, bout=0.18, pointe=0.35, ombre=0.14)
        if bois:
            T.forme(x * K, y * K, a, 1.8 * K, 0.85 * K, ton - 0.05, 0.0, relief=0.0, nervure=0, bout=0, pointe=0.2, ombre=0.0, fleur=0.5)
        x, y, s = x + math.cos(a) * pas, y + math.sin(a) * pas, s + pas
    return x, y


def epicea_rameau(g):
    """Branche d'épicéa vue de dessus : la tige part du bas de l'image ; rameaux inégaux de chaque côté, eux-mêmes ramifiés. Elle remplit
    un cerf-volant (COUPES) : ce qui est hors du cerf-volant n'est pas dessiné."""
    r, T = np.random.default_rng(g), Toile(N * K)
    lot, t, c = [], 0.05, 1
    while t < 0.95:
        bord = 30.5 * (t / 0.36 if t < 0.36 else (1 - t) / 0.64) + 2.0      # demi-largeur du cerf-volant à cette hauteur
        lot.append((t, c, min(max(bord * r.uniform(0.66, 1.04) - 0.5, 3.0), 30)))
        t, c = t + r.uniform(0.034, 0.066), -c if r.random() < 0.85 else c
    for t, c, l in sorted(lot, key=lambda q: -q[0]):
        x, y, a = 32 + 1.2 * math.sin(3 * t), 63 - 60 * t, -math.pi / 2 + c * r.uniform(1.00, 1.40)
        ton = 0.38 + 0.18 * t + r.normal(0, 0.05)
        for k in range(int(l // 7)):                                      # petits rameaux de côté
            d, cc = l * (0.30 + 0.17 * k), 1 if k % 2 else -1
            _rameau_epicea(T, r, x + math.cos(a) * d, y + math.sin(a) * d, a + cc * r.uniform(0.6, 0.9), l * 0.34, 0.0, ton - 0.04, aig=(2.8, 4.0), ep=1.5, bois=False)
        _rameau_epicea(T, r, x, y, a, l, -c * r.uniform(0.1, 0.4), ton, aig=(3.0, 4.4), ep=1.5, bois=False)
    _rameau_epicea(T, r, 32, 63, -math.pi / 2 + 0.03, 60, -0.06, 0.50, aig=(3.0, 4.4), ep=1.4)
    return finir(T, "epicea", plein=0.44)


def epicea_rideau(g):
    """Rameaux d'épicéa qui pendent d'une branche (haut de l'image), longueurs inégales ; remplit un trapèze (COUPES)."""
    r, T = np.random.default_rng(g), Toile(N * K)
    xs = np.linspace(5, 59, 13) + r.uniform(-1.6, 1.6, 13)
    for k in r.permutation(13):
        l = r.uniform(34, 54) * (1 - 0.30 * abs(xs[k] - 32) / 32)
        a = math.pi / 2 + r.uniform(-0.22, 0.22) + 0.10 * (xs[k] - 32) / 32
        ton = 0.40 + r.normal(0, 0.05)
        for d in np.arange(0.22, 0.85, 0.20):
            cc = r.choice([-1, 1])
            _rameau_epicea(T, r, xs[k] + math.cos(a) * l * d, 5 + math.sin(a) * l * d, a + cc * r.uniform(0.45, 0.75), l * 0.24, 0.0, ton - 0.03, aig=(2.6, 3.8), ep=1.5, bois=False)
        _rameau_epicea(T, r, xs[k], 5 + 3 * abs(xs[k] - 32) / 26, a, l, r.uniform(-0.25, 0.25), ton, aig=(3.2, 4.8), ep=1.5, bois=False)
    _rameau_epicea(T, r, 6, 7, -0.10, 52, 0.25, 0.55, aig=(3.4, 4.8))
    return finir(T, "epicea", plein=0.66, degrade=0.10)


def _points(r, nb, rayon, ecart):
    """Points bien répartis dans un disque un peu ovale."""
    p, essais = [], 0
    while len(p) < nb and essais < 6000:
        essais += 1
        x, y = 32 + r.uniform(-rayon, rayon), 32 + r.uniform(-rayon, rayon)
        if abs((x - 32) / rayon) ** 3.2 + abs((y - 32) / rayon) ** 3.2 < 1 and all((x - u) ** 2 + (y - v) ** 2 > ecart ** 2 for u, v in p):
            p.append((x, y))
        elif essais % 400 == 0:
            ecart *= 0.95
    return p


def _feuillu(g, espece, nb, rayon, ecart, feuilles, L, W, plein, dents=0.0, nervure=0.08, fleurs=0, chaud=0.45, contraste=0.22):
    """Bouquets de feuilles au bout de brindilles qui partent du centre : du vide entre les bouquets, contour irrégulier."""
    r, T = np.random.default_rng(g), Toile(N * K)
    pts, lot = _points(r, nb, rayon, ecart), []
    for x, y in sorted(pts, key=lambda q: math.hypot(q[0] - 32, q[1] - 32)):
        l, a = math.hypot(x - 32, y - 34), math.atan2(y - 34, x - 32)
        for s in np.arange(0, l, 1.0):                                     # la brindille, un peu courbe
            k = s / max(l, 1)
            T.forme((32 + math.cos(a) * s + 2.2 * math.sin(math.pi * k)) * K, (34 + math.sin(a) * s) * K, a, 2.0 * K, 0.9 * K, 0.42, 0, relief=0, nervure=0, bout=0, pointe=0.2, ombre=0, fleur=0.5)
        h, c0, n = r.random(), float(np.clip(r.normal(0, 0.5), -0.5, 0.8)), int(r.integers(feuilles[0], feuilles[1] + 1))
        b0 = a + r.normal(0, 0.4)
        for q in range(n):
            b = b0 + (q - (n - 1) / 2) * 2 * math.pi / (n + 0.8) + r.normal(0, 0.22)
            ll, w = r.uniform(*L), r.uniform(*W)
            lot.append((h + 0.5 * r.random(), x + math.cos(b) * ll * 0.52, y + math.sin(b) * ll * 0.52, b, ll, w, c0))
    lot.sort()
    for h, x, y, a, ll, w, c0 in lot:
        x, y = np.clip(x, ll * 0.5, 64 - ll * 0.5), np.clip(y, ll * 0.5, 64 - ll * 0.5)
        T.forme(x * K, y * K, a, ll * K, w * K, 0.46 + 0.16 * (h - 0.5) + r.normal(0, 0.04), chaud * (c0 + r.normal(0, 0.4)), relief=0.42, nervure=nervure, dents=dents, ombre=0.34)
    for x, y in pts[:fleurs]:
        b = r.uniform(0, 6.28)
        for q in range(5):
            a = b + q * 2 * math.pi / 5
            T.forme((x + 1.8 * math.cos(a)) * K, (y + 1.8 * math.sin(a)) * K, a, 3.8 * K, 3.0 * K, 0.62, relief=0.3, nervure=0, bout=0.12, ombre=0.3 if q < 2 else 0.1, fleur=1.0)
        T.forme(x * K, y * K, 0, 1.4 * K, 1.4 * K, 0.95, relief=0, nervure=0, bout=0, ombre=0, fleur=1.0)
    return finir(T, espece, plein=plein, contraste=contraste, degrade=0.12)


def neige(g):
    """Paquet de neige posé sur un rameau (32 points) : contour irrégulier, creux bleutés, pas teinté."""
    r, n = np.random.default_rng(g), 32
    y, x = np.mgrid[0:n, 0:n] + 0.5
    h = np.zeros((n, n))
    for _ in range(26):
        a, d = r.uniform(0, 6.28), 11.5 * math.sqrt(r.random())
        l, e = r.uniform(3.0, 6.0), r.uniform(0.6, 1.0)
        u, v = x - 16 - math.cos(a) * d, y - 16 - math.sin(a) * d
        c = r.uniform(0, 3.14)
        u, v = u * math.cos(c) + v * math.sin(c), (v * math.cos(c) - u * math.sin(c)) / e
        h = np.maximum(h, 1 - (u * u + v * v) / (l * l))
    vis = h > 0.12
    f = nd.gaussian_filter(h, 0.7)
    gy, gx = np.gradient(f)
    k = np.clip(0.62 + 0.30 * f + 1.6 * (-gx - gy), 0, 1)
    t = np.array(((176, 192, 220), (206, 218, 238), (228, 236, 247), (241, 245, 252), (250, 252, 255)), float)
    img = t[np.clip((k * 5).astype(int), 0, 4)]
    return np.dstack([octets(np.where(vis[..., None], img, (222, 230, 243)) * 1.02), np.where(vis, 255, 1).astype(np.uint8)])


IMAGES = {
    "epicea_rameau": lambda: epicea_rameau(3), "epicea_rideau": lambda: epicea_rideau(5),
    "bouleau": lambda: _feuillu(4, "bouleau", 30, 28, 8.6, (4, 5), (5.8, 7.6), (4.0, 5.0), 0.61, nervure=0.0),
    "chene": lambda: _feuillu(7, "chene", 17, 27, 11.6, (5, 6), (8.4, 10.8), (5.0, 6.6), 0.63, dents=0.14),
    "azalee": lambda: _feuillu(6, "azalee", 32, 28, 8.4, (5, 6), (5.8, 7.6), (4.0, 5.0), 0.70, nervure=0.0),
    "azalee_fleurs": lambda: _feuillu(9, "azalee", 32, 28, 8.4, (5, 6), (5.8, 7.6), (4.0, 5.0), 0.70, nervure=0.0, fleurs=10),
    "neige": lambda: neige(8),
}


# ================================================================================================ placement (le même que Feuillage.java)
# Un plan : quatre coins autour du centre du bloc. Angles en degrés, mesures en blocs. Chaque bloc de feuilles choisit une des 128 poses de
# son arbre : 8 directions (vers le dehors, là où il n'y a pas de feuille) x 16 tirages. Les poses sont calculées une fois, au chargement.
TIRAGES, DIRECTIONS = 16, 8
# réglages retenus (« très allégée ») : deux plans à partir de ce nombre de côtés libres (7 : jamais), un seul en dessous, rien à 0
SEUIL_POINTE = 7
LARGE = 0.95                                                             # LARGEUR de Touffes.java
SEUIL_RIEN = 1                                                           # rien si pas plus de côtés libres que cela, dessus couvert (jamais un buisson)
IMAGES_ORDRE = ("epicea_rameau", "epicea_rideau", "bouleau", "chene", "azalee", "azalee_fleurs", "neige")
#          image, vers le dehors, hauteur, lacet, +-lacet, penche, +-penche, +-roule, largeur, hauteur, base, clartés (dessus : bas, haut ; dessous : bas, haut)
COURONNE = {
    "epicea": ((0, -0.48, 0.14, 0, 50, 114, 22, 36, 1.50, 1.58, 0.0, 0.84, 1.06, 0.60, 0.80), (1, 0.12, -0.02, 20, 90, 0, 30, 24, 1.35, 1.20, 0.5, 0.74, 0.98, 0.66, 0.88)),
    "feuillu": ((-1, 0.06, 0.05, 25, 50, 46, 24, 60, 1.38, 1.38, 0.5, 0.80, 1.06, 0.64, 0.86), (-1, -0.02, -0.04, 125, 60, 50, 24, 60, 1.30, 1.30, 0.5, 0.75, 1.02, 0.61, 0.84)),
}
# feuille déjà cachée par au moins deux voisines : un seul plan
BORD = {"epicea": ((0, -0.48, 0.20, 0, 60, 124, 26, 40, 1.58, 1.64, 0.0, 0.82, 1.06, 0.60, 0.82),), "feuillu": ((-1, 0.04, 0.02, 20, 90, 42, 30, 60, 1.46, 1.46, 0.5, 0.78, 1.06, 0.62, 0.86),)}
# buisson ou haie : posé sur le sol (ou sur une feuille posée au sol) ; trois plans plus droits et plus petits
BUISSON = {
    "epicea": ((0, 0.0, -0.46, 0, 50, 48, 26, 30, 1.30, 1.25, 0.0, 0.76, 1.04, 0.62, 0.86), (0, 0.0, -0.46, 122, 50, 54, 26, 30, 1.30, 1.25, 0.0, 0.76, 1.04, 0.62, 0.86),
               (0, 0.0, -0.46, 241, 50, 42, 26, 30, 1.30, 1.25, 0.0, 0.76, 1.04, 0.62, 0.86)),
    "feuillu": ((-1, 0.05, -0.06, 20, 40, 28, 20, 30, 1.35, 1.25, 0.5, 0.74, 1.04, 0.62, 0.86), (-1, 0.0, -0.06, 110, 40, 28, 20, 30, 1.35, 1.25, 0.5, 0.74, 1.04, 0.62, 0.86),
                (-1, 0.0, 0.16, 60, 90, 78, 16, 30, 1.35, 1.35, 0.5, 0.92, 1.06, 0.66, 0.76)),
}
# neige en couche au-dessus de la feuille : un paquet irrégulier posé sur le rameau, à la place de la plaque carrée
NEIGE = ((6, 0.12, 0.34, 0, 50, 116, 20, 26, 1.45, 1.45, 0.5, 1.06, 1.0, 0.88, 0.80),)
OR = (0.6180339887, 0.7548776662, 0.5698402910, 0.8191725134, 0.6710436067, 0.5497004779)


def tirage(v, k, i):
    """Nombre de -1 à 1, bien réparti sur les 16 tirages : k le réglage, i le plan."""
    t = (v + 0.5) * OR[k] + 0.37 * i + 0.13 * k
    return 2 * (t - math.floor(t)) - 1


def pose(plans, image, direction, v):
    """Les plans d'une pose : [(image, 4 coins, 4 clartés dessus, 4 clartés dessous)]. Même calcul que Touffes.java."""
    out = []
    dehors = math.radians(direction * 45)
    dx, dz = -math.sin(dehors), math.cos(dehors)
    for i, (im, loin, monte, lacet, dl, penche, dp, dr, large, haut, base, b0, h0, b1, h1) in enumerate(plans):
        a = dehors + math.radians(lacet + tirage(v, 0, i) * dl / 2)
        p, q = math.radians(penche + tirage(v, 1, i) * dp / 2), math.radians(tirage(v, 2, i) * dr / 2)
        t = (1 + 0.10 * tirage(v, 3, i)) * LARGE
        n, l = haut * t, large * t / 2
        vers, cote = np.array((-math.sin(a), 0.0, math.cos(a))), np.array((math.cos(a), 0.0, math.sin(a)))
        w = np.array((0.0, math.cos(p), 0.0)) + math.sin(p) * vers
        u = cote * math.cos(q) + np.cross(w, cote) * math.sin(q)
        w = np.cross(u, np.cross(w, u))
        w = w / np.linalg.norm(w)
        c = np.array((loin * dx + 0.10 * tirage(v, 4, i), monte + 0.08 * tirage(v, 5, i), loin * dz + 0.10 * tirage(v, 4, i + 1)))
        out.append((im if im >= 0 else image, np.array([c - u * l - w * base * n, c + u * l - w * base * n, c + u * l + w * (1 - base) * n, c - u * l + w * (1 - base) * n]),
                    tuple(q / CLAIR for q in (b0, b0, h0, h0)), tuple(q / CLAIR for q in (b1, b1, h1, h1))))
    return out


def choix(x, y, z):
    """(tirage, direction par défaut) d'après l'endroit."""
    h = (x * 73428767 ^ y * 91278367 ^ z * 43857439) & 0xFFFFFFFF
    h = ((h ^ (h >> 15)) * 0x2C1B3C6D) & 0xFFFFFFFF
    h = h ^ (h >> 13)
    return h & 15, (h >> 5) & 7


ESPECES_BLOC = {"spruce_leaves": ("epicea", 0, 4), "birch_leaves": ("feuillu", 2, 3), "azalea_leaves": ("feuillu", 4, 0), "flowering_azalea_leaves": ("feuillu", 5, 0)}
AUTRE = ("feuillu", 3, 2)
# bloc de neige accroché dans un arbre : trois paquets irréguliers à la place du cube
PAQUET = ((6, 0.0, 0.20, 0, 360, 90, 26, 26, 1.50, 1.50, 0.5, 0.98, 1.06, 0.80, 0.86), (6, 0.10, -0.06, 40, 90, 46, 24, 40, 1.30, 1.15, 0.5, 0.92, 1.06, 0.80, 0.92),
          (6, -0.10, -0.10, 160, 90, 46, 24, 40, 1.25, 1.10, 0.5, 0.90, 1.04, 0.78, 0.90))
# direction (0 : sud, 2 : ouest, 4 : nord, 6 : est) d'après les côtés libres : est - ouest, sud - nord
VERS = {(0, 1): 0, (-1, 1): 1, (-1, 0): 2, (-1, -1): 3, (0, -1): 4, (1, -1): 5, (1, 0): 6, (1, 1): 7}


SIX = ((1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1), (-1, 0, 0))   # dessus, nord, sud, ouest, est, dessous (haut, sud, est)


def neiges_d_arbre(b, court, F, plein):
    """Blocs de neige accrochés dans un arbre : rien de plein dessous, une feuille à côté, et aucun voisin plein sauf une neige pareille.
    Renvoie [(haut, sud, est, bloc d'où vient la lumière)] et leur masque."""
    n = np.array([c == "snow_block" for c in court])[b]
    pl = plein[b]
    d = lambda t, q: np.roll(t, (-q[0], -q[1], -q[2]), (0, 1, 2))  # noqa: E731
    dans = n & ~d(pl, (-1, 0, 0)) & np.any([d(F, q) for q in SIX], 0)
    ok = dans & np.all([~d(pl, q) | d(dans, q) for q in SIX], 0)
    ok[:2] = ok[-2:] = False
    out = []
    for y, z, x in np.argwhere(ok):
        for q in SIX:
            w = (int(y) + q[0], int(z) + q[1], int(x) + q[2])
            if 0 <= w[1] < b.shape[1] and 0 <= w[2] < b.shape[2] and not pl[w]:
                out.append((y, z, x, w))
                break
    return out, ok, dans


def placer(b, noms, plein, org):
    """Tous les plans de la scène : coins (n, 4, 3) dans le repère de la carte, image, teinte, bloc, clartés des coins (dessus, dessous)."""
    court = [k.split("[")[0].split(":")[1] for k in noms]
    f = np.array([c.endswith("_leaves") for c in court])
    especes = [ESPECES_BLOC.get(c, AUTRE) if c.endswith("_leaves") else None for c in court]
    cas = {}
    F = f[b]
    P = np.argwhere(F)
    bouche, feuille, solide = np.pad(F | plein[b], 2), np.pad(F, 2), np.pad(plein[b], 2)
    ou = lambda t, dy, dz, dx: t[P[:, 0] + 2 + dy, P[:, 1] + 2 + dz, P[:, 2] + 2 + dx]  # noqa: E731
    n, s, o, e, h, d = (~ou(bouche, *q) for q in ((0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1), (1, 0, 0), (-1, 0, 0)))
    libre = sum(k.astype(int) for k in (n, s, o, e, h, d))
    buisson = ou(solide, -1, 0, 0) | (ou(feuille, -1, 0, 0) & ou(solide, -2, 0, 0))
    dx, dz = e.astype(int) - o.astype(int), s.astype(int) - n.astype(int)
    neige = np.array([c == "snow" for c in court])[np.pad(b, 2)[P[:, 0] + 3, P[:, 1] + 2, P[:, 2] + 2]]
    lots = {}
    vues = (libre > 0) & ((libre > SEUIL_RIEN) | h | buisson)
    for i in np.flatnonzero(vues):
        y, z, x = P[i]
        mx, my, mz = int(x) + org[0], int(y) + org[1], int(z) + org[2]
        v, dir0 = choix(mx, my, mz)
        dr = VERS.get((int(dx[i]), int(dz[i])), dir0)
        lots.setdefault((int(b[y, z, x]), 2 if buisson[i] else 0 if libre[i] >= SEUIL_POINTE else 1, bool(neige[i]), dr, v), []).append((mx + 0.5, my + 0.5, mz + 0.5, y, z, x))
    out = []
    for (k, bu, ne, dr, v), l in lots.items():
        genre, image, teinte = especes[k]
        l = np.array(l, float)
        for im, coins, ha, ba in pose((COURONNE, BORD, BUISSON)[bu][genre], image, dr, v) + (pose(NEIGE, 6, dr, v) if ne else []):
            t = 0 if im == 6 else teinte
            m = len(l)
            out.append((l[:, None, :3] + coins[None], np.full(m, im), np.full(m, t), l[:, 3:].astype(int), np.tile(ha, (m, 1)), np.tile(ba, (m, 1))))
    for y, z, x, l in neiges_d_arbre(b, court, F, plein)[0]:
        v, dr = choix(int(x) + org[0], int(y) + org[1], int(z) + org[2])
        for im, coins, ha, ba in pose(PAQUET, 6, dr, v):
            out.append((coins[None] + np.array((x + org[0] + 0.5, y + org[1] + 0.5, z + org[2] + 0.5)), np.array([6]), np.array([0]), np.array([l]), np.array([ha]), np.array([ba])))
    coins, im, te, q, ha, ba = (np.concatenate([w[i] for w in out]) for i in range(6))
    return coins, im, te, q, ha, ba, int(vues.sum())


# ================================================================================================ rendu
@njit(cache=True, parallel=True)
def rasteriser(img, prof, cam, av, dr, ht, tx, ty, coins, tid, coul, ha, ba, td, toff, tw, th, tnl, debut, fin, fog, couches, touches, coupe, cotes):
    """Dessine les plans dans l'ordre donné (du plus près au plus loin, comme le jeu par morceaux de carte). couches : dessins par point.
    coupe : les 4 sommets (u, v) gardés de chaque image, dans le sens direct ; cotes : 0 deux côtés, 1 un seul (cube plein, sans image)."""
    H, W = prof.shape
    nb = 8
    for bande in prange(nb):
        j0, j1 = H * bande // nb, H * (bande + 1) // nb
        for q in range(coins.shape[0]):
            p0, p1, p3 = coins[q, 0], coins[q, 1], coins[q, 3]
            xmin, xmax, ymin, ymax, devant, derriere = 1e9, -1e9, 1e9, -1e9, 0, 0
            for k in range(4):
                a, b, c = coins[q, k, 0] - cam[0], coins[q, k, 1] - cam[1], coins[q, k, 2] - cam[2]
                z = a * av[0] + b * av[1] + c * av[2]
                if z < 0.05:
                    derriere += 1
                    continue
                devant += 1
                sx = (a * dr[0] + b * dr[1] + c * dr[2]) / z / tx
                sy = (a * ht[0] + b * ht[1] + c * ht[2]) / z / ty
                xmin, xmax, ymin, ymax = min(xmin, sx), max(xmax, sx), min(ymin, sy), max(ymax, sy)
            if devant == 0:
                continue
            if derriere:
                xmin, xmax, ymin, ymax = -1.0, 1.0, -1.0, 1.0
            i0, i1 = max(0, int((xmin + 1) / 2 * W)), min(W, int((xmax + 1) / 2 * W) + 2)
            k0, k1 = max(j0, int((1 - ymax) / 2 * H)), min(j1, int((1 - ymin) / 2 * H) + 2)
            if i0 >= i1 or k0 >= k1:
                continue
            u0, u1, u2 = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
            v0, v1, v2 = p3[0] - p0[0], p3[1] - p0[1], p3[2] - p0[2]
            n0, n1, n2 = u1 * v2 - u2 * v1, u2 * v0 - u0 * v2, u0 * v1 - u1 * v0
            lu, lv = u0 * u0 + u1 * u1 + u2 * u2, v0 * v0 + v1 * v1 + v2 * v2
            c0, c1, c2 = p0[0] - cam[0], p0[1] - cam[1], p0[2] - cam[2]
            h = c0 * n0 + c1 * n1 + c2 * n2
            dessus = n1 > 0
            face = (h < 0) == dessus                                      # on voit le côté tourné vers le haut
            t_ = tid[q]
            if cotes[q] and h >= 0:                                        # face vue de dos
                continue
            for j in range(k0, k1):
                sy = (1 - 2 * (j + 0.5) / H) * ty
                for i in range(i0, i1):
                    sx = (2 * (i + 0.5) / W - 1) * tx
                    d0, d1, d2 = av[0] + sx * dr[0] + sy * ht[0], av[1] + sx * dr[1] + sy * ht[1], av[2] + sx * dr[2] + sy * ht[2]
                    den = n0 * d0 + n1 * d1 + n2 * d2
                    if abs(den) < 1e-9:
                        continue
                    t = h / den
                    if t < 0.05:
                        continue
                    e0, e1, e2 = t * d0 - c0, t * d1 - c1, t * d2 - c2
                    s, w = (e0 * u0 + e1 * u1 + e2 * u2) / lu, (e0 * v0 + e1 * v1 + e2 * v2) / lv
                    if s < 0 or s > 1 or w < 0 or w > 1:
                        continue
                    if t_ >= 0:
                        dedans = True
                        for k in range(4):
                            k2 = (k + 1) & 3
                            if (coupe[t_, k2, 0] - coupe[t_, k, 0]) * (w - coupe[t_, k, 1]) - (coupe[t_, k2, 1] - coupe[t_, k, 1]) * (s - coupe[t_, k, 0]) < 0:
                                dedans = False
                                break
                        if not dedans:
                            continue
                    dist = t * math.sqrt(d0 * d0 + d1 * d1 + d2 * d2)
                    if dist >= prof[j, i]:
                        continue
                    couches[j, i] += 1
                    if t_ < 0:                                             # face pleine : opaque
                        prof[j, i] = dist
                        continue
                    rho = 0.0
                    for k in range(2):
                        gx, gy = (2.0 / W * tx, 0.0) if k == 0 else (0.0, -2.0 / H * ty)
                        f0, f1, f2 = d0 + gx * dr[0] + gy * ht[0], d1 + gx * dr[1] + gy * ht[1], d2 + gx * dr[2] + gy * ht[2]
                        de = n0 * f0 + n1 * f1 + n2 * f2
                        tt = h / de if abs(de) > 1e-9 else t
                        r0, r1, r2 = tt * f0 - c0, tt * f1 - c1, tt * f2 - c2
                        du = ((r0 * u0 + r1 * u1 + r2 * u2) / lu - s) * tw[t_]
                        dv = ((r0 * v0 + r1 * v1 + r2 * v2) / lv - w) * th[t_]
                        rho = max(rho, math.sqrt(du * du + dv * dv))
                    lam = min(max(math.log2(max(rho, 1e-9)), 0.0), float(tnl[t_] - 1))
                    l0 = int(lam)
                    fr = lam - l0
                    r0 = r1 = r2 = al = 0.0
                    for k in range(2):
                        l, po = (l0, 1 - fr) if k == 0 else (min(l0 + 1, tnl[t_] - 1), fr)
                        if po <= 0:
                            continue
                        wl, hl = tw[t_] >> l, th[t_] >> l
                        o = toff[t_, l] + min(int((1 - w) * hl), hl - 1) * wl + min(int(s * wl), wl - 1)
                        r0 += td[o, 0] * po
                        r1 += td[o, 1] * po
                        r2 += td[o, 2] * po
                        al += td[o, 3] * po
                    if al < 0.5:
                        continue
                    prof[j, i] = dist
                    touches[j, i] = 1
                    g = ha[q] if face else ba[q]
                    cl = (g[0] * (1 - s) + g[1] * s) * (1 - w) + (g[3] * (1 - s) + g[2] * s) * w
                    f = min(max((dist - debut) / (fin - debut), 0.0), 1.0)
                    f = f * f * (3 - 2 * f)
                    img[j, i, 0] = min(1.0, r0 * coul[q, 0] * cl) * (1 - f) + fog[0] * f
                    img[j, i, 1] = min(1.0, r1 * coul[q, 1] * cl) * (1 - f) + fog[1] * f
                    img[j, i, 2] = min(1.0, r2 * coul[q, 2] * cl) * (1 - f) + fog[2] * f


class SceneTouffes:
    """Une scène (vues24.SceneRapide) dont les feuilles sont dessinées en touffes."""

    def __init__(self, sc, images=None):
        from rendu.scene import mips
        self.sc = sc
        images = images or {k: f() for k, f in IMAGES.items()}
        t = [mips(images[k], 2, "block/leaves/touffe_" + k) for k in IMAGES]
        self.tw, self.th, self.tnl = np.array([q[0].shape[1] for q in t]), np.array([q[0].shape[0] for q in t]), np.array([len(q) for q in t])
        self.toff, o, lot = np.zeros((len(t), 3), np.int64), 0, []
        for i, q in enumerate(t):
            for l, m in enumerate(q):
                self.toff[i, l] = o
                lot.append(m.reshape(-1, 4))
                o += m.shape[0] * m.shape[1]
        self.td = np.concatenate(lot).astype(np.float64) / 255.0
        self.plans = placer(sc.b, sc.noms, sc.s_full, sc.org)
        f = np.array([k.split("[")[0].endswith("_leaves") for k in sc.noms])
        neige = np.array([k.startswith("minecraft:snow[") for k in sc.noms])
        court = [k.split("[")[0].split(":")[1] for k in sc.noms]
        _, blocs, dans = neiges_d_arbre(sc.b, court, f[sc.b], sc.s_full)
        self.sans = np.where(f[sc.b] | (neige[sc.b] & np.roll(f[sc.b] | dans, 1, 0)) | blocs, 0, sc.b)

    def image(self, cam, lacet, tangage, e, L=1600, H=900, vue=6, tex_nuages=None, verdure=None, champ=70.0):
        import ambiance24 as A
        from rendu.moteur import carte
        sc, avec = self.sc, self.sc.b
        sc.b = self.sans
        try:
            img = A.image(sc, cam, lacet, tangage, e, L=L, H=H, vue=vue, tex_nuages=tex_nuages, verdure=verdure, champ=champ)
        finally:
            sc.b = avec
        a, b = math.radians(lacet), math.radians(tangage)
        av = np.array([-math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b)])
        dr = np.array([-math.cos(a), 0.0, -math.sin(a)])
        ht = np.cross(dr, av)
        ty = math.tan(math.radians(champ) / 2)
        coins, im, teinte, P, ha, ba, _ = self.plans
        c = coins.mean(1) - cam
        d = np.linalg.norm(c, axis=1)
        m = (d < (vue + 1) * 16) & ((c @ av) > -1.5)
        idx = np.flatnonzero(m)
        idx = idx[ordre(P[idx], sc.org, cam)]
        lm, tt = e.lumiere(), sc.teintes()
        lum = np.zeros((16, 16, 3))
        for i in range(16):
            for j in range(16):
                carte(lm, 16.0 * j, 16.0 * i, lum[i, j])
        q = P[idx]
        l = lum[sc.ciel[q[:, 0], q[:, 1], q[:, 2]], sc.blocs[q[:, 0], q[:, 1], q[:, 2]]]
        coul = tt[teinte[idx]] * l
        if verdure is not None:
            v = np.ones((len(idx), 3))
            k = teinte[idx] > 0
            v[k] = verdure[teinte[idx][k] - 1, (q[k, 1] + sc.org[2]) & 255, (q[k, 2] + sc.org[0]) & 255]
            coul = coul * v
        fog, _ = e.brume_couleur(sc.biome, vue, av)
        debut, fin = e.brume_distances(vue)
        self.couches, touches = np.zeros((H, L)), np.zeros((H, L), np.uint8)
        rasteriser(img, sc.prof, np.array(cam, float), av, dr, ht, ty * L / H, ty, coins[idx], im[idx], coul, ha[idx].astype(float), ba[idx].astype(float),
                   self.td, self.toff, self.tw, self.th, self.tnl, debut, fin, np.array(fog, float), self.couches, touches, coupes(), np.zeros(len(idx), np.int64))
        return img


def ordre(P, org, cam):
    """Ordre du jeu : morceaux de carte du plus près au plus loin, puis hauteur, sud, est dans chaque morceau."""
    s = (P + np.array((org[1], org[2], org[0]))) // 16
    d = np.linalg.norm(s[:, ::-1][:, (0, 2, 1)] * 16.0 + 8 - np.array(cam)[[0, 1, 2]], axis=1) if False else \
        np.sqrt((s[:, 2] * 16.0 + 8 - cam[0]) ** 2 + (s[:, 0] * 16.0 + 8 - cam[1]) ** 2 + (s[:, 1] * 16.0 + 8 - cam[2]) ** 2)
    return np.lexsort((P[:, 2], P[:, 1], P[:, 0], np.round(d, 3)))


def surface(sc, st, cam, lacet, tangage, vue=6, L=960, H=540, champ=70.0):
    """Points dessinés par point de l'écran, en ligne (cubes pleins) puis avec les rameaux ; et part de l'écran couverte par le décor."""
    import ambiance24 as A
    a, b = math.radians(lacet), math.radians(tangage)
    av = np.array([-math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b)])
    dr = np.array([-math.cos(a), 0.0, -math.sin(a)])
    ht = np.cross(dr, av)
    ty = math.tan(math.radians(champ) / 2)
    e, avec = A.Etat(neuf=True), sc.b
    sc.b = st.sans
    try:
        A.image(sc, cam, lacet, tangage, e, L=L, H=H, vue=vue)
    finally:
        sc.b = avec
    fond = sc.prof.copy()
    rien = np.zeros((1, 3, 4)), np.zeros((1, 4))
    out = {"décor": float((fond < 1e8).mean())}
    f = np.array([k.split("[")[0].endswith("_leaves") for k in sc.noms])[avec]
    bouche = np.pad(f | sc.s_full[avec], 1)
    P0, C0 = np.argwhere(f), []
    o = np.array((sc.org[1], sc.org[2], sc.org[0]))
    for (dy, dz, dx), u, v in (((1, 0, 0), (0, 0, 1), (0, -1, 0)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), ((0, 1, 0), (0, 0, 1), (1, 0, 0)), ((0, -1, 0), (0, 0, -1), (1, 0, 0)),
                               ((0, 0, 1), (0, -1, 0), (1, 0, 0)), ((0, 0, -1), (0, 1, 0), (1, 0, 0))):
        m = ~bouche[P0[:, 0] + 1 + dy, P0[:, 1] + 1 + dz, P0[:, 2] + 1 + dx]
        c = P0[m] + o + 0.5 + 0.5 * np.array((dy, dz, dx))
        u, v = np.array(u) / 2, np.array(v) / 2
        q = np.stack([c - u - v, c + u - v, c + u + v, c - u + v], 1)[:, :, (2, 0, 1)]
        C0.append((q, P0[m]))
    cub, Pc = np.concatenate([q for q, _ in C0]).astype(float), np.concatenate([p for _, p in C0])
    for nom, coins, P, tid, un in (("cubes", cub, Pc, np.full(len(cub), -1), 1), ("rameaux", st.plans[0], st.plans[3], st.plans[1], 0)):
        c = coins.mean(1) - cam
        idx = np.flatnonzero((np.linalg.norm(c, axis=1) < (vue + 1) * 16) & ((c @ av) > -1.5))
        idx = idx[ordre(P[idx], sc.org, cam)]
        n, t = np.zeros((H, L)), np.zeros((H, L), np.uint8)
        z = np.zeros((len(idx), 4))
        rasteriser(np.zeros((H, L, 3)), fond.copy(), np.array(cam, float), av, dr, ht, ty * L / H, ty, coins[idx], tid[idx], np.ones((len(idx), 3)), z, z, st.td, st.toff, st.tw, st.th,
                   st.tnl, 1e6, 2e6, np.zeros(3), n, t, coupes(), np.full(len(idx), un))
        out[nom] = float(n.mean())
        out[nom + " couvrent"] = float((n > 0).mean())
    return out


POINTS_MESURE = ((639.5, 72, 481.5, 140, -14), (560.5, 73, 440.5, 215, -38), (560.5, 73, 440.5, 200, -4))


# ce qui est gardé de chaque image : 4 sommets (u, v vers le haut), sens direct. Tout ce qui est dehors n'est ni dessiné ni calculé.
CARRE = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
COUPES = {"epicea_rameau": ((0.5, -0.01), (1.0, 0.36), (0.5, 1.01), (0.0, 0.36)), "epicea_rideau": ((0.12, 0.15), (0.88, 0.15), (0.99, 0.95), (0.01, 0.95)),
          "bouleau": ((0.01, 0.01), (0.99, 0.01), (0.99, 0.99), (0.01, 0.99)), "chene": ((0.01, 0.01), (0.99, 0.01), (0.99, 0.99), (0.01, 0.99))}


def coupes():
    return np.array([COUPES.get(k, CARRE) for k in IMAGES_ORDRE], float)


def dessiner(lot):
    """Images des rameaux et modèles vides qui les font trouver par Feuillage.java ; cubes de feuilles du spawn et des arènes, en plus simple."""
    import feuilles24
    feuilles24.dessiner(lot, simple=True)
    for nom, f in IMAGES.items():
        t = "%s:block/leaves/touffe_%s" % (NS, nom)
        lot.image(t.replace(":", "/textures/"), f())
        lot.json(t.replace(":", "/models/") + ".json", {"textures": {"particle": t}})


if __name__ == "__main__":
    from PIL import Image
    f = [Image.fromarray(q()) for q in IMAGES.values()]
    im = Image.new("RGB", (len(f) * 270, 540), (120, 165, 225))
    for i, q in enumerate(f):
        teinte = np.array(TONS[("epicea", "epicea", "bouleau", "chene", "azalee", "azalee", "azalee")[i]][0]) / 255
        a = np.asarray(q).copy()
        c = np.array(COUPES.get(list(IMAGES)[i], CARRE))
        v_, u_ = np.mgrid[0:a.shape[0], 0:a.shape[1]] + 0.5
        u_, v_ = u_ / a.shape[1], 1 - v_ / a.shape[0]
        dd = np.ones(u_.shape, bool)
        for k in range(4):
            p, q_ = c[k], c[(k + 1) % 4]
            dd &= (q_[0] - p[0]) * (v_ - p[1]) - (q_[1] - p[1]) * (u_ - p[0]) >= 0
        o_ = a[..., 3] > 127
        print("%-14s découpe %.0f %% de l'image, pleine à %.0f %% ; %.0f %% du dessin gardé" % (list(IMAGES)[i], 100 * dd.mean(), 100 * o_[dd].mean(), 100 * o_[dd].sum() / o_.sum()))
        a[~dd & ~o_] = (255, 255, 255, 40)
        a[..., :3] = (a[..., :3] * teinte).astype(np.uint8)
        a[..., 3] = np.where(a[..., 3] > 127, 255, np.where(a[..., 3] == 40, 70, 0))
        z = Image.fromarray(a).resize((256, 256), Image.NEAREST)
        im.paste(z, (i * 270 + 7, 7), z)
        z = Image.fromarray(a).resize((128, 128), Image.NEAREST)
        im.paste(z, (i * 270 + 70, 330), z)
    im.save(sys.argv[1])
