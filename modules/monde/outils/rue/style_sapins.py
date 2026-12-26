"""Feuillage des sapins et des feuillus (26/12, choisi en images par le propriétaire). STYLE["sapin"] : A, rameaux pendants, pour les jeunes et les moyens ; C, vieux sapin de montagne,
peu de branches, longues, avec un rideau de brins ; D, le mélange posé dans le mod (A jusqu'à 17 blocs, C au-delà). STYLE["feuillu"] : A, des masses de feuilles au bout de vraies branches.

Ce qui coûte : le nombre de cartes que l'œil traverse quand on est dans l'arbre, trous compris. Avant d'en ajouter, mesurer (ci_foret : au moins 40 % de mieux que les arbres en blocs)."""
import math
import os

import numpy as np

from arbres_textures import SUR, Dessin
from palmes_textures import bruit

STYLE = {"sapin": os.environ.get("HZ_SAPIN", "D"), "feuillu": os.environ.get("HZ_FEUILLU", "A")}      # style posé dans le mod ; les variables d'environnement servent à comparer


# ------------------------------------------------------------------------------------------------ images
def _brin(D, r, x, y, a, l, C, z, clair=0.0, pousse=0.0, courbe=0.0, aiguille=(2.6, 3.8), ep=1.05, pas=1.05, fin=0.55):
    """Un brin garni de fines aiguilles : sombre en son milieu, chaque aiguille un peu plus claire au bout ; pousse : clarté du bout du brin (jeune bois)."""
    s, cote = 0.0, 1
    while s < l:
        t = s / l
        b = a + courbe * t
        q = r.uniform(*aiguille) * (1 - (1 - fin) * t)
        k = float(np.clip(0.34 + clair + 0.12 * t + pousse * max(0.0, t - 0.55) / 0.45 + r.normal(0, 0.11), 0, 1))
        c = C[0] + (C[1] - C[0]) * min(1, k * 2) if k < 0.5 else C[1] + (C[2] - C[1]) * (k - 0.5) * 2
        for w in (cote, -cote):
            D.forme(x, y, b + w * r.uniform(0.55, 1.0) * (1 - 0.3 * t), q, ep, c * r.uniform(0.92, 1.08), z + 0.03 * t + r.uniform(0, 0.05), pli=0.0, base=0.70, rond=0.35, pointe=0.8)
        cote = -cote
        x, y, s = x + math.cos(b) * pas, y + math.sin(b) * pas, s + pas
    D.forme(x - math.cos(b), y - math.sin(b), b, aiguille[1] * 0.9, ep, C[1] + (C[2] - C[1]) * min(1, 0.2 + pousse), z + 0.06, pli=0.0, base=0.9)
    return x, y


def rameau(L, H, g, C, large=0.42, serre=6.4, pendant=(62, 84), plein=1.0, pousse=0.35, neige=None, irreg=0.45, axe=1.0):
    """Une branche posée à plat dans un cerf-volant (tronc à gauche, bout à droite) : l'axe est caché par des aiguilles, des brins séparés partent de chaque côté.
    large : place du plus large ; serre : écart des brins ; pendant : angle des brins avec l'axe, au tronc puis au bout ; irreg : inégalité des longueurs ;
    neige : épaisseur du bourrelet posé sur l'axe (None : aucune)."""
    r = np.random.default_rng(g)
    D = Dessin(L, H)
    C = [np.array(k, float) for k in C]
    c0 = H / 2
    bord = lambda x: H / 2 * (min(1.0, (x + 0.06 * L) / (large * L)) ** 0.8 if x < large * L else ((L - x) / (L * (1 - large))) ** 0.92)  # noqa: E731
    for c in (-1, 1):
        x = r.uniform(1, serre)
        while x < L - 5:
            t = x / L
            a = math.radians(pendant[0] + (pendant[1] - pendant[0]) * (1 - t) + r.normal(0, 7))
            ca, sa = math.cos(a), math.sin(a)
            l = bord(min(L - 2, x + ca * bord(x) * 0.5)) / max(sa, 0.3) * (1 - irreg * r.random() ** 1.6) * plein - 1.5
            if l > 3:
                z, cl = r.uniform(-0.3, 0.3), 0.10 * (t - 0.5) + r.normal(0, 0.07)
                X, Y = _brin(D, r, x, c0, c * a, l, C, z, clair=cl, pousse=pousse * r.uniform(0.2, 1.0), courbe=-c * r.uniform(-0.10, 0.30))
                for d in np.arange(0.18, 0.86, 6.5 / max(l, 8)):               # brindilles du brin, courtes
                    q = r.choice([-1, 1])
                    m = min(7.5, l * 0.30) * (1.1 - 0.7 * d)
                    if m > 2.5:
                        _brin(D, r, x + ca * l * d, c0 + c * sa * l * d, c * a + q * r.uniform(0.45, 0.8), m, C, z - 0.15, clair=cl - 0.06, pousse=pousse * 0.5, fin=0.7)
            x += serre * r.uniform(0.75, 1.3) * (1 - 0.25 * t)
    for k in range(3):                                                   # l'axe : trois brins couchés l'un sur l'autre, aucune nervure
        _brin(D, r, 0, c0 + (k - 1) * 1.6 * axe, 0.0, L - 6 - 5 * abs(k - 1), C, 0.6 + 0.1 * k, clair=0.03 * k, pousse=pousse, aiguille=(3.0, 4.6))
    im = D.finir(seuil=0.36, fond=C[0] * 0.6)
    if neige:
        im = enneiger(im, g + 50, neige)
    return im


def gerbe(L, H, g, C, ecart=10.5, angle=(56, 36), sous=5.2, irreg=0.40, pousse=0.45, large=0.40, remplir=1.0, aiguille=(2.6, 3.9), neige=None):
    """Une branche avec ses rameaux, vue de dessus (tronc à gauche) : l'axe ondule, les rameaux partent en alternance, inégaux, courbés vers le bout, et portent leurs brindilles ;
    on voit le jour entre eux. Aucune symétrie : ce n'est pas une feuille de fougère."""
    r = np.random.default_rng(g)
    D = Dessin(L, H)
    C = [np.array(k, float) for k in C]
    ph, am = r.uniform(0, 6.28), H * 0.035
    ax = lambda x: H / 2 + am * math.sin(ph + x / L * 5.0) * min(1, x / 12) * min(1, (L - x) / 12)  # noqa: E731
    env = lambda x: (H / 2) * 0.97 * min(max(x, 0) / (0.46 * L), (L - x) / (0.64 * L))      # toujours dans le cerf-volant découpé (voir feuillage) : jamais un bord droit  # noqa: E731
    x, cote = r.uniform(2, 6), 1
    while x < L - 7:
        t = x / L
        a = math.radians(angle[0] + (angle[1] - angle[0]) * t + r.normal(0, 5))
        l = env(min(L - 3, x + math.cos(a) * env(x) * 0.7)) / math.sin(a) * (1.04 - irreg * r.random() ** 1.5)
        if l > 4:
            z, cl, cb = r.uniform(-0.4, 0.4), 0.26 * (t - 0.50) + r.normal(0, 0.07), r.uniform(0.05, 0.35)
            py, px, s, k = ax(x), x, 0.0, 0
            while s < l:                                                 # brindilles du rameau, puis le rameau lui-même par-dessus
                u = s / l
                b = cote * (a - cb * u)
                if s > 2.5:
                    for q in ((1, -1) if r.random() < 0.8 * remplir else (1 if k % 2 else -1,)):
                        m = (3.0 + 0.26 * l) * (1.05 - 0.75 * u) * r.uniform(0.6, 1.1)
                        m = min(m, max(0.0, env(px) - abs(py - H / 2)) / 0.75 + 1.0)
                        if m > 2.4:
                            _brin(D, r, px, py, b + q * r.uniform(0.55, 0.85), min(m, 12.5), C, z - 0.2 + 0.1 * u, clair=cl - 0.04 + 0.08 * u, pousse=pousse * r.uniform(0.2, 0.9), aiguille=aiguille, fin=0.6)
                px, py, s, k = px + math.cos(b) * sous, py + math.sin(b) * sous, s + sous * r.uniform(0.8, 1.2), k + 1
            _brin(D, r, x, ax(x), cote * a, l, C, z, clair=cl + 0.05, pousse=pousse * r.uniform(0.4, 1.0), courbe=-cote * cb, aiguille=aiguille)
        cote = -cote
        x += ecart * 0.5 * r.uniform(0.7, 1.35) * (1 - 0.30 * t)
    x = 0.0
    while x < L - 5:                                                     # l'axe
        b = math.atan2(ax(x + 6) - ax(x), 6)
        _brin(D, r, x, ax(x), b, min(9.0, L - 3 - x), C, 0.7, clair=0.10 * x / L, pousse=pousse if x > L - 16 else 0, aiguille=(aiguille[0] + 0.6, aiguille[1] + 0.8), fin=0.95)
        x += 7.0
    D.tige([(q, ax(q)) for q in (0.0, 0.12 * L, 0.26 * L, 0.42 * L)], 1.7, 0.7, (0.25, 0.185, 0.135), 0.66)      # le bois de la branche, du tronc à mi-longueur : elle n'a jamais l'air de flotter
    im = boucher(D.finir(seuil=0.36, fond=C[0] * 0.6), C[0] * 0.70, 2, 6)
    if neige:
        im = enneiger(im, g + 50, neige, ax=np.array([ax(q + 0.5) for q in range(L)]))
    return im


def boucher(im, fond, tours=3, assez=5, bords=(0, 0)):
    """Remplit de vert sombre les petits trous au milieu du feuillage : une branche se lit pleine, avec du relief, et le jour passe au bord et entre les branches. Un trou coûte
    aussi cher à dessiner qu'une feuille, et laisse dessiner ce qui est derrière : c'est ce qui rendait la première version trop lourde. bords : raccord en hauteur, en largeur."""
    im = im.copy()
    H, L = im.shape[:2]
    for k in range(tours):
        p = im[..., 3] > 0.5
        q = np.pad(p, 1)
        if bords[0]:
            q[0, 1:-1], q[-1, 1:-1] = p[-1], p[0]
        v = sum(q[1 + a:H + 1 + a, 1 + b:L + 1 + b].astype(int) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b)
        m = ~p & (v >= assez)
        if not m.any():
            break
        cl = sum(np.pad(im[..., :3] * p[..., None], ((1, 1), (1, 1), (0, 0)))[1 + a:H + 1 + a, 1 + b:L + 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b) / np.maximum(sum(np.pad(p, 1)[1 + a:H + 1 + a, 1 + b:L + 1 + b].astype(int) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b), 1)[..., None]
        im[m, :3] = cl[m] * 0.15 + np.array(fond, float)[None] * 0.85
        im[m, 3] = 1.0
    return im


def enneiger(im, g, part, haut=False, ax=None):
    """Neige posée sur le dessus : un bourrelet continu le long de l'axe (ou du haut de l'image), qui s'avance sur les brins ; bord en festons, ombre bleue dessous. Les bouts
    des brins restent verts."""
    H, L = im.shape[:2]
    r = np.random.default_rng(g)
    y, x = np.mgrid[0:H, 0:L]
    d = np.abs(y + 0.5 - (H / 2 if ax is None else ax[None, :])) / (H / 2) if not haut else (y + 0.5) / H
    n = bruit(r, (H, L), (5.0, 4.0)) * 0.65 + bruit(r, (H, L), (2.0, 1.8)) * 0.35
    lim = part * (0.55 + 0.95 * n) * (1 - 0.25 * (x / L))
    plein = im[..., 3] > 0.5
    # la neige bouche aussi les petits trous sous elle
    gros = plein.copy()
    for _ in range(2):
        q = np.pad(gros, 1)
        gros = sum(q[1 + a:H + 1 + a, 1 + b:L + 1 + b].astype(int) for a in (-1, 0, 1) for b in (-1, 0, 1)) >= 3
    m = (d < lim) & (plein | gros)
    if haut:
        creux = y < 5.0 * bruit(r, (H, L), (9.0, 5.0))[:1] - 0.6
        im = im.copy()
        im[creux, 3] = 0.0
        m &= ~creux
    bas = np.clip((lim - d) / 0.16, 0, 1)
    c = np.array([0.72, 0.79, 0.90]) + (np.array([0.965, 0.975, 0.995]) - np.array([0.72, 0.79, 0.90])) * (bas ** 0.7)[..., None]
    c = c * (0.94 + 0.10 * n)[..., None]
    im = im.copy()
    im[m, :3] = np.clip(c[m], 0, 1)
    im[m, 3] = 1.0
    return im


def liserer(im, g, tour=0.55):
    """Dessous d'une branche enneigée : un peu de neige déborde au bord, par paquets."""
    H, L = im.shape[:2]
    r = np.random.default_rng(g + 90)
    plein = im[..., 3] > 0.5
    q = np.pad(plein, 3)
    voisins = sum(q[3 + a:H + 3 + a, 3 + b:L + 3 + b].astype(int) for a in range(-3, 4) for b in range(-3, 4)) / 49
    n = bruit(r, (H, L), (7.0, 9.0))
    m = plein & (voisins < 0.62) & (n > 1 - tour)
    im = im.copy()
    im[m, :3] = np.array([0.90, 0.93, 0.985]) * (0.90 + 0.12 * n[m])[:, None]
    return im


def rideau(L, H, g, C, brins=13, pousse=0.35, court=0.62):
    """Brins qui pendent d'une branche : l'attache en haut, longueurs inégales, brindilles, jours entre eux ; court : raccourci vers le bout de la branche (à droite)."""
    r = np.random.default_rng(g)
    D = Dessin(L, H)
    C = [np.array(k, float) for k in C]
    for i in range(brins):
        x = (i + 0.5 + r.uniform(-0.35, 0.35)) * L / brins
        l = (H - 3) * (1 - court * (x / L) ** 1.3) * r.uniform(0.45, 1.0)
        z, cl, b = r.uniform(-0.3, 0.3), r.normal(0, 0.08), math.pi / 2 + r.normal(0, 0.12)
        for s in np.arange(3, l * 0.85, 4.6):
            for q in (-1, 1):
                if r.random() < 0.8:
                    _brin(D, r, x + math.cos(b) * s, math.sin(b) * s, b + q * r.uniform(0.35, 0.7), min(9.0, (2.5 + 0.22 * l) * (1.1 - 0.7 * s / l)), C, z - 0.1, clair=cl - 0.05 + 0.12 * s / H, pousse=pousse * 0.6, fin=0.6)
        _brin(D, r, x, 0, b, l, C, z, clair=cl, pousse=pousse * r.uniform(0.3, 1), aiguille=(2.6, 3.8))
    x = 0.0
    while x < L - 6:
        _brin(D, r, x, 1.5, r.normal(0, 0.05), 8, C, 0.8, clair=0.05, fin=0.95)
        x += 6.5
    return boucher(D.finir(seuil=0.36, fond=C[0] * 0.6), C[0] * 0.70, 2, 6)


def coeur_aiguilles(N, g, C):
    """Intérieur du sapin : brins serrés, sombres, qui pendent ; le bas de l'image est déchiqueté (12 points)."""
    r = np.random.default_rng(g)
    D = Dessin(N, N)
    C = [np.array(k, float) for k in C]
    for i in range(int(N * 1.5)):
        x, y = r.uniform(-2, N + 2), r.uniform(-8, N - 10)
        _brin(D, r, x, y, math.pi / 2 + r.normal(0, 0.30), min(r.uniform(10, 19), N - 2 - y), C, y / N + r.uniform(0, 0.3), clair=-0.16 + 0.10 * r.random(), pousse=0.08)
    im = D.finir(seuil=0.30, fond=C[0] * 0.55)
    haut = np.arange(N) < N - 13                                         # plein partout sauf au bas
    t = haut[:, None] & (im[..., 3] < 0.5)
    im[t, :3], im[t, 3] = C[0] * 0.62, 1.0
    return im


def fleche(L, H, g, C, neige=None):
    """Cime : un jet dressé, des brins courts qui montent."""
    r = np.random.default_rng(g)
    D = Dessin(L, H)
    C = [np.array(k, float) for k in C]
    cx, y = L / 2, H - 1.0
    while y > H * 0.16:
        t = 1 - y / H
        for c in (-1, 1):
            _brin(D, r, cx, y, -math.pi / 2 + c * r.uniform(0.75, 1.10), (L / 2 - 1.0) * (1 - t) ** 0.8 * r.uniform(0.6, 1.05) + 1.5, C, r.uniform(0, 0.4), pousse=0.4)
        y -= 4.2 * r.uniform(0.7, 1.3)
    _brin(D, r, cx, H - 1, -math.pi / 2, H - 3.5, C, 1.0, clair=0.1, pousse=0.4)
    im = D.finir(seuil=0.36, fond=C[0] * 0.6)
    if neige:
        yy, xx = np.mgrid[0:H, 0:L]
        n = bruit(np.random.default_rng(g + 9), (H, L), (4.0, 3.0))
        m = (im[..., 3] > 0.5) & (n > 0.62 - 0.30 * neige)
        im[m, :3] = np.array([0.95, 0.965, 0.99]) * (0.90 + 0.12 * n[m])[:, None]
    return im


def corps(L, H, g, C, nb=46, neige=None):
    """L'intérieur du sapin vu de côté, tout le long du tronc : des rameaux courts qui partent de l'axe et retombent, serrés au milieu, épars au bord ; se répète en hauteur."""
    r = np.random.default_rng(g)
    D = Dessin(L, H)
    C = [np.array(k, float) for k in C]
    for i in range(nb):
        y, c = (i + r.random()) / nb * H, r.choice([-1, 1])
        l = (L / 2 - 3) * r.uniform(0.35, 1.0)
        for dy in (-H, 0, H):                                            # le haut et le bas se raccordent
            if -40 < y + dy < H + 40:
                q = np.random.default_rng(g * 100 + i)
                a = math.pi / 2 - c * q.uniform(0.75, 1.25)
                z, cl = q.uniform(-0.3, 0.3), q.normal(-0.10, 0.07)
                for s in np.arange(4, l * 0.95, 4.8):
                    for w in (-1, 1):
                        _brin(D, q, L / 2 + math.cos(a) * s, y + dy + math.sin(a) * s, a + w * q.uniform(0.4, 0.8), (3 + 0.22 * l) * (1.05 - 0.7 * s / l), C, z - 0.1, clair=cl + 0.12 * s / l, pousse=0.2, fin=0.6)
                _brin(D, q, L / 2, y + dy, a, l, C, z, clair=cl, pousse=0.3, courbe=c * 0.25)
    im = boucher(D.finir(seuil=0.36, fond=C[0] * 0.6), C[0] * 0.72, 3, 5, bords=(1, 0))
    if neige:
        n = bruit(np.random.default_rng(g + 5), (H, L), (4.0, 7.0))
        haut = np.pad(im[..., 3] > 0.5, ((3, 0), (0, 0)))[:H] == 0        # neige sur le dessus de ce qui dépasse
        m = (im[..., 3] > 0.5) & (haut | np.pad(haut, ((2, 0), (0, 0)))[:H]) & (n > 1 - neige)
        im[m, :3] = np.array([0.92, 0.945, 0.99]) * (0.90 + 0.12 * n[m])[:, None]
    return im


# ------------------------------------------------------------------------------------------------ formes
REGLAGES = {
    # nb : branches (près, loin) ; w : demi-largeur / longueur ; pend : de combien les côtés tombent ; pente : chute du bout / longueur, en bas puis en haut ; court : la plus petite branche ;
    # rideau : hauteur des brins pendants / longueur ; travers : une branche sur « travers » porte son rideau en travers, à mi-longueur, vers celui qui regarde
    "A": dict(nb=(54, 16), w=0.45, pend=0.24, pente=(0.44, -0.12), court=0.74, cone=0.95, rideau=0.0, sur=(3, 2), travers=0, arc=0.10, gros=1.12, corps=(0, 0.36), rep=0.94, max=99),
    "B": dict(nb=(112, 44), w=0.52, pend=0.26, pente=(0.36, -0.20), court=0.70, cone=1.0, rideau=0.0, sur=(1, 1), travers=1, arc=0.06, gros=1.45, corps=(0.66, 0.78), rep=0.94, max=27),
    "C": dict(nb=(44, 14), w=0.42, pend=0.12, pente=(0.40, -0.02), court=0.62, cone=0.85, rideau=0.42, sur=(2, 1), travers=0, arc=0.13, gros=1.12, corps=(0, 0.28), rep=0.92, max=99),
}


for _q in filter(None, os.environ.get("HZ_REG", "").split(";")):         # essais : « A.nb=(50,16);C.corps=(0,0.3) »
    REGLAGES[_q[0]][_q[2:].split("=")[0]] = eval(_q.split("=", 1)[1])


def feuillage(m, P, forme, g, niveau, H, R0, bas, axe, rt):
    st = STYLE["sapin"] if STYLE["sapin"] != "D" else "A" if forme["h"] <= 17 else "C"
    q, z_ = REGLAGES[st], st + "_"
    r = np.random.default_rng(g + 1000)
    neige = forme.get("images", ("",))[0].startswith("neige")
    n_ = "n_" if neige else ""
    bas = forme["nu"] * 16.0 + (0.10 * R0 if forme["nu"] < 1 else 0.20 * R0)      # les branches les plus basses finissent à la même hauteur qu'aujourd'hui
    cone = forme.get("cone", 0.86) * q["cone"]
    fl, alea = 17.0, forme.get("alea", 0.12)
    haut = H - fl * 0.72
    rayon = lambda t: max(5.0, R0 * (1 - t) ** cone * min(1.0, 0.86 + 2.0 * t))  # noqa: E731
    dense = (H / 256.0) ** 0.75 * (R0 / 51.0) ** 0.35
    petit = min(1.0, max(0.0, (16.0 - forme["h"]) / 8.0))                 # jeune sapin : serré, garni jusqu'en bas
    nb = int(round(q["nb"][min(niveau, 1)] * dense * forme.get("serre", 1.0) ** -0.5 * (1 + 0.75 * petit)))
    gros, sur = 1.0 if niveau == 0 else q["gros"], q["sur"][min(niveau, 1)]
    az = r.uniform(0, 6.28)
    if q["corps"][min(niveau, 1)] + (0.20 if niveau == 0 else 0.10) * petit:                                        # le corps : deux plans croisés le long du tronc
        x, yy, L, h = P.lieux[n_ + z_ + "corps"]
        ys = np.linspace(bas + 0.10 * R0, H - fl * 0.9, 3 if niveau == 0 or H > 200 else 2)
        for i, (y0, y1) in enumerate(zip(ys, ys[1:])):
            a0, a1 = ((q["corps"][min(niveau, 1)] + (0.20 if niveau == 0 else 0.10) * petit) * rayon((v - bas) / (H - bas)) for v in (y0, y1))
            for j in range(2):
                d = np.array([math.sin(az + j * math.pi / 2), 0, math.cos(az + j * math.pi / 2)])
                hv = min(h, (y1 - y0) * L / (a0 + a1) * 0.8)
                m.feuille([axe(y1) - d * a1, axe(y0) - d * a0, axe(y0) + d * a0, axe(y1) + d * a1], [(x, yy), (x, yy + hv), (x + L, yy + hv), (x + L, yy)], 0.70 if niveau == 0 else 0.86, envers=1.0, opaque=0.5, deux=True)
    pend = q["pend"] if niveau == 0 else 0.62                              # de loin on voit l'arbre de côté : les branches retombent davantage, sinon elles se montrent par la tranche et l'arbre devient un poteau
    for k in range(nb):
        t = ((k + 0.5 + r.uniform(-0.45, 0.45)) / nb) ** (q["rep"] if niveau == 0 else 0.80)
        az += 2.399963 + r.normal(0, 0.30)
        y = bas + (haut - bas) * t
        lg = q["court"] + (1.08 - q["court"]) * r.random() ** 0.6
        R = rayon(t) * lg * r.uniform(1 - alea, 1 + 0.4 * alea)
        if forme.get("vides") and r.random() < forme["vides"] * (1 - 0.7 * t):
            continue
        R = min(R * (1.0 if niveau == 0 else 1.42), 56.0)
        o = axe(y)
        d, c = np.array([math.sin(az), 0, math.cos(az)]), np.array([math.cos(az), 0, -math.sin(az)])
        pente = q["pente"][0] + (q["pente"][1] - q["pente"][0]) * t ** 0.8 + r.normal(0, 0.08)
        R1 = max(0.0, R - q["max"])                                      # branches courtes : elles partent du corps, pas du tronc
        A = o + d * max(R1, min(rt * (1 - t) * 0.5, R * 0.3)) + np.array([0, 0.12 * R - pente * R1, 0])
        B = o + d * R + c * R * r.normal(0, 0.08) + np.array([0, 0.12 * R - pente * R, 0])
        w, sens = q["w"] * (R - R1) * gros * (1 + 0.22 * petit) * min(1.0, 24.0 / (R - R1)) ** 0.55, r.choice([-1, 1])
        cle = n_ + z_ + ("%d" % int(r.integers(2)) if R - R1 > 24 else "2")
        x, yy, L, h = P.lieux[cle]
        ve = P.lieux[cle.replace("n_", "d_")]
        f1, f2 = 0.40 + 0.07 * sens, 0.40 - 0.07 * sens                   # les deux côtés n'ont ni la même place ni la même chute : le pli ne dessine plus un chevron
        cotes = [A + (B - A) * ff + c * w * s * r.uniform(0.88, 1.12) - np.array([0, (pend if niveau else pend + 0.45 * t) * (R - R1) * (r.uniform(0.15, 1.75) if niveau == 0 and t < 0.3 else r.uniform(0.6, 1.3)) + 0.02 * R, 0]) for s, ff in ((1, f1), (-1, f2))]
        e = sens if r.random() < 0.5 else -sens                           # image retournée une fois sur deux
        uv = lambda z, l: [(z[0] + z[2] * a, z[1] + z[3] / 2 + s * e * (z[3] / 2 - 0.3)) for a, s in l]  # noqa: E731
        c0, c1, c2, c3, mm = (0.01, 0), (f1, -1), (1.0, 0), (f2, 1), ((f1 + f2) / 2, 0)
        if R - R1 > 27 and niveau == 0:                                        # grande branche : elle descend, puis se redresse vers le bout
            M = A + (B - A) * mm[0] - np.array([0, R * q["arc"] * r.uniform(0.6, 1.4), 0])
            pans = [([A, cotes[0], M, cotes[1]], (c0, c1, mm, c3)), ([M, cotes[0], B, cotes[1]], (mm, c1, c2, c3))]
        else:
            pans = [([A, cotes[0], B, cotes[1]], (c0, c1, c2, c3))]
        tei = np.ones(3) * r.uniform(0.90, 1.10) * (1 if neige else 1 + r.normal(0, 0.02, 3))
        for quad, l in pans:
            u, v = uv((x, yy, L, h), l), uv(ve, l)
            if np.cross(quad[2] - quad[0], quad[3] - quad[1])[1] < 0:
                quad, u, v = quad[::-1], u[::-1], v[::-1]
            if len(pans) > 1:                                             # le pli suit l'axe de la branche
                if np.allclose(quad[0], cotes[0]) or np.allclose(quad[0], cotes[1]):
                    quad, u, v = quad[1:] + quad[:1], u[1:] + u[:1], v[1:] + v[:1]
            elif r.random() < 0.5:                                        # pli dans un sens ou dans l'autre
                quad, u, v = quad[1:] + quad[:1], u[1:] + u[:1], v[1:] + v[:1]
            vc = np.array([0.66 + 0.46 * min(1.0, np.linalg.norm((p - o) * (1, 0, 1)) / max(R, 1)) for p in quad])[:, None] * tei
            m.feuille(quad, u, vc, envers=0.84, opaque=0.45, uv_envers=v, deux=True)
        if q["rideau"] and k % sur == 0 and R > 9:
            x, yy, L, h = P.lieux[n_ + z_ + "rideau"]
            hb = q["rideau"] * 0.78 * R * r.uniform(0.75, 1.25) * gros * (1 + 0.25 * petit)
            if q["travers"] and (k // sur) % q["travers"] == 0:       # en travers de la branche, sous son milieu
                p0 = A + (B - A) * r.uniform(0.45, 0.62)
                a, b = p0 + c * w * 1.05 + d * r.uniform(-0.1, 0.1) * R, p0 - c * w * 1.05 + d * r.uniform(-0.1, 0.1) * R
                a, b = a - np.array([0, q["pend"] * R * 0.8, 0]), b - np.array([0, q["pend"] * R * 0.8, 0])
            else:                                                        # le long de la branche
                a, b = A + (B - A) * 0.02 - np.array([0, 0.4 * q["arc"] * R, 0]), B + (A - B) * 0.10 - np.array([0, 0.9 * q["arc"] * R, 0])      # sous la branche, qui plie : son bord droit ne dépasse jamais
            p = [a, a - np.array([0, hb, 0]), b - np.array([0, hb, 0]), b]
            vc = np.array([0.66 + 0.40 * min(1.0, np.linalg.norm((v - o) * (1, 0, 1)) / max(R, 1)) for v in p])[:, None] * tei
            m.feuille(p, [(x, yy), (x, yy + h), (x + L, yy + h), (x + L, yy)], vc, envers=1.0, opaque=0.35, deux=True)


E_ = 2.0 / 3.0                                                            # points d'image par pixel de modèle, sur trois : 32 par bloc, comme les plus fines images des blocs du jeu


def poser(P, verts):
    """Images du style choisi, à la place de celles d'aujourd'hui."""
    for s in ("AC" if STYLE["sapin"] == "D" else STYLE["sapin"]):
        C = dict(A=((0.115, 0.205, 0.125), (0.29, 0.435, 0.235), (0.55, 0.675, 0.35)), B=((0.105, 0.21, 0.15), (0.265, 0.425, 0.275), (0.50, 0.655, 0.41)), C=((0.115, 0.205, 0.12), (0.285, 0.43, 0.215), (0.535, 0.665, 0.33)))[s]
        k = dict(A=dict(ecart=8.4, irreg=0.45), B=dict(ecart=8.0, irreg=0.42, angle=(52, 34)), C=dict(ecart=9.4, irreg=0.55, angle=(60, 42)))[s]
        k.update(sous=4.0, aiguille=(2.1, 3.1))
        for n, ne in (("", None), ("n_", dict(A=0.44, B=0.46, C=0.42)[s])):
            for i, (l, h, g) in enumerate(((110, 56, 11), (110, 56, 12), (60, 40, 13))):
                kk = k if i < 2 else dict(k, ecart=k["ecart"] * 0.85, sous=3.6)
                P.poser("%s%s_%d" % (n, s, i), gerbe(l, h, g, C, neige=ne and ne * (1.35 if i == 2 else 1.0), **kk))      # les petites branches sont celles du haut : plus de neige
                if ne:                                                   # dessous des branches enneigées : vert, la neige ne dépasse qu'au bord
                    P.poser("d_%s_%d" % (s, i), liserer(gerbe(l, h, g, C, **kk), g))
        co = corps(60, 88, 21, C, nb=54)
        P.poser(s + "_corps", co)
        P.poser("n_%s_corps" % s, corps(60, 88, 21, C, nb=54, neige=0.70))
        if REGLAGES[s]["rideau"]:
            ri = rideau(86, 40, 4, C, brins=11)[:30]
            P.poser(s + "_rideau", ri)
            P.poser("n_%s_rideau" % s, enneiger(ri, 77, 0.36, haut=True))
    for ne in (None, 0.9):
        P.poser("fleche_neige" if ne else "fleche_epicea", fleche(24, 46, 6, C, neige=ne))


# ================================================================================================ feuillus
def paquet(N, g, C, nb=46, feuille=(3.6, 5.0), large=0.80, creux=0.10, trous=0.26, bois=(0.34, 0.26, 0.19), grappes=13, fruits=0):
    """Un bout de branche feuillu vu de face : des grappes de feuilles séparées par du jour, autour de brindilles ; feuilles larges de quatre à cinq points, lisibles une à une,
    claires vers le haut de chaque grappe."""
    r = np.random.default_rng(g)
    D = Dessin(N, N)
    C = [np.array(k, float) for k in C]
    c = N / 2
    ph = r.uniform(0, 6.28, 3)
    carre = lambda a: min(1.20, 1 / max(abs(math.cos(a)), abs(math.sin(a))))      # l'image remplit presque son carré : rien n'est peint pour du vide  # noqa: E731
    bord = lambda a: (N / 2 - 1.5) * carre(a) * (1 - creux * (0.5 + 0.5 * math.sin(3 * a + ph[0]) * 0.55 + 0.5 * math.sin(5 * a + ph[1]) * 0.45))  # noqa: E731
    centres = [(c + r.normal(0, 1), c + r.normal(0, 1), N * 0.17)]
    for i in range(grappes):
        a = i * 2.399963 + r.normal(0, 0.25)
        k = math.sqrt((i + 0.9) / grappes) * (bord(a) - N * 0.105)
        centres.append((c + math.cos(a) * k, c + math.sin(a) * k, N * r.uniform(0.105, 0.155)))
    for x, y, q in centres[1:]:
        D.tige([(c, c), ((c + x) / 2 + r.normal(0, 1.5), (c + y) / 2 + r.normal(0, 1.5)), (x, y)], 0.8, 0.4, bois, 0.0)
    lot = []
    for x, y, q in centres:
        n = int(nb * (q / (N * 0.13)) ** 2 / 2.2)
        h = r.uniform(-0.12, 0.12)
        for i in range(n):
            a, k = r.uniform(0, 6.28), q * math.sqrt(r.random())
            u, v = x + math.cos(a) * k, y + math.sin(a) * k
            l = r.uniform(*feuille)
            haut = -math.sin(a) * k / q                                    # +1 : dessus de la grappe
            t = float(np.clip(0.50 + h + 0.26 * haut + r.normal(0, 0.12), 0, 1))
            col = C[0] + (C[1] - C[0]) * min(1, t * 2) if t < 0.5 else C[1] + (C[2] - C[1]) * (t - 0.5) * 2
            lot.append((r.random() + 0.7 * haut, u, v, a + r.normal(0, 0.8), l, col))
    lot.sort(key=lambda z: z[0])
    for i, (z, u, v, a, l, col) in enumerate(lot):
        D.forme(u - math.cos(a) * l * 0.4, v - math.sin(a) * l * 0.4, a, l, l * large, col, 1 + i * 1e-3, pli=0.22, base=0.86, pointe=0.6, rond=0.5)
    for i in range(fruits):                                              # pommes, dans les grappes
        x, y, q = centres[int(r.integers(len(centres)))]
        D.boule(x + r.normal(0, q * 0.5), y + r.normal(0, q * 0.4), 2.3, np.array((0.80, 0.20, 0.10)) * r.uniform(0.85, 1.1), 9.0)
    return boucher(D.finir(seuil=0.42, fond=C[0] * 0.65), C[0] * 0.92, 3, 5)


FEUILLUS = {
    # touffes : combien par unité de surface de couronne (près, loin) ; R : demi-grandeur en blocs ; penche : angle de la carte avec la surface ; masses : sous-couronnes ; coeur : touffes intérieures, sombres
    "A": dict(touffes=(0.38, 0.120), R=(1.20, 1.90), masses=8, grand=0.52, coeur=0.0, bas=0.74),
    "B": dict(touffes=(0.27, 0.090), R=(1.28, 2.05), masses=0, grand=1.0, coeur=0.22, bas=0.70),
}


def centres(C, r, n):
    """Sous-couronnes : une au sommet, les autres en spirale, à des hauteurs et des distances inégales."""
    o = [C.c + C.a * np.array([r.normal(0, 0.10), 0.52, r.normal(0, 0.10)])]
    dep = r.uniform(0, 6.28)
    for i in range(n - 1):
        w = dep + i * 2.399963 + r.normal(0, 0.2)
        h = 0.40 - 0.95 * (i + 0.5) / (n - 1) + r.normal(0, 0.08)
        k = 0.60 * math.sqrt(max(0.1, 1 - (h * 0.8) ** 2)) * r.uniform(0.88, 1.08)
        o.append(C.c + C.a * np.array([math.cos(w) * k, h, math.sin(w) * k]))
    return o


def couronne(m, P, forme, g, niveau, C, masses=None):
    """Cartes posées comme des écailles, jamais dans le rayon : vues de face elles font des feuilles, vues au bord elles dépassent en biais ; aucune ne se montre par la tranche au
    milieu de la couronne, et il n'y a plus de coque lisse dessous."""
    q = FEUILLUS[STYLE["feuillu"]]
    r = np.random.default_rng(g + 2000 + niveau)
    n1 = min(niveau, 1)
    base = forme["images"][0].rstrip("0")
    a, b, c = C.a / 16
    aire = 4 * math.pi * (((a * b) ** 1.6 + (a * c) ** 1.6 + (b * c) ** 1.6) / 3) ** (1 / 1.6)
    lots = []
    R0 = q["R"][n1] * min(1.0, (C.a.mean() / 16 / 3.2) ** 0.5)
    if q["masses"]:
        for ce in masses:
            for u, k in _sphere(max(5 if n1 == 0 else 3, int(round(aire * q["touffes"][n1] / len(masses)))), r, -0.55):
                lots.append((ce, C.a * q["grand"] * 0.80 * (1, 0.86, 1), u, 1.0))
    else:
        for u, k in _sphere(int(round(aire * q["touffes"][n1])), r, -0.80):
            lots.append((C.c, C.a * C.rayon(u[None])[0][0] * 0.86, u, 1.0))
        for u, k in _sphere(int(round(aire * q["touffes"][n1] * q["coeur"])), r, -0.9):
            lots.append((C.c, C.a * 0.46, u, 0.72))
    for ce, ax, u, fonce in lots:
        p = ce + ax * u * r.uniform(0.90, 1.06)
        N = u / ax
        N = N / np.linalg.norm(N)
        T = np.cross((0, 1.0, 0), N) if abs(N[1]) < 0.95 else np.array([1.0, 0, 0])
        T = T / np.linalg.norm(T)
        S = np.cross(N, T)
        inc = math.radians(r.uniform(28, 52)) * (1 if r.random() < 0.72 else -1)      # l'écaille : le haut vers l'intérieur, le bas vers dehors ; une sur quatre à l'envers
        w = r.uniform(-0.6, 0.6)
        T2, S2 = T * math.cos(w) + S * math.sin(w), -T * math.sin(w) + S * math.cos(w)
        V = S2 * math.cos(inc) - N * math.sin(inc)
        F = np.cross(T2, V)
        R = R0 * 16 * r.uniform(0.86, 1.10) * (0.92 if fonce < 1 else 1)
        pli = r.uniform(0.38, 0.62) * R * (1 if F @ N > 0 else -1)      # bombée comme un petit dôme : vue de côté, elle garde de l'épaisseur
        x, y, L, H = P.lieux[base + ("_p%d" % int(r.integers(2)))]
        k = int(r.integers(4)) if fonce == 1 and abs(N[1]) > 0.8 else 0
        hx, hy = (L, H) if k % 2 == 0 else (H, L)                       # l'image est rognée au plus près des feuilles : la carte aussi, rien n'est dessiné pour du vide
        Tx, Vy = T2 * (R * 0.86 * hx / 80), V * (R * 0.86 * hy / 80)
        co = [p - Tx + Vy - F * pli, p - Tx - Vy, p + Tx - Vy - F * pli, p + Tx + Vy]
        uv = [(x, y), (x, y + H), (x + L, y + H), (x + L, y)]
        uv = uv if r.random() < 0.5 else [(2 * x + L - a_, b_) for a_, b_ in uv]
        uv = uv[k:] + uv[:k]
        n0 = len(m.f)
        tei = np.ones(3) * fonce * r.uniform(0.92, 1.07) * (1 + r.normal(0, 0.025, 3))
        m.feuille(co, uv, tei, envers=0.94, opaque=0.34, deux=True)
        for f in m.f[n0:]:
            f.touffe = m.touffes
        m.touffes += 1


def _sphere(n, r, bas):
    """n directions bien réparties, au-dessus de la hauteur « bas » (-1 : le pôle du dessous)."""
    dep = r.uniform(0, 6.28)
    for i in range(n):
        y = 1 - (1 - bas) * (i + 0.5) / n
        w = dep + i * 2.399963
        k = math.sqrt(max(0.0, 1 - y * y))
        u = np.array([math.cos(w) * k, y, math.sin(w) * k]) + r.normal(0, 0.10, 3)
        yield u / np.linalg.norm(u), 1.0


def poser_feuillus(P, verts):
    for k, n, f in (("chene", 3, dict(feuille=(3.8, 5.2), large=0.78)), ("bouleau", 21, dict(feuille=(2.9, 3.9), large=0.86, nb=62)), ("hetre", 31, dict(feuille=(3.6, 4.8), large=0.74)),
                    ("tilleul", 101, dict(feuille=(3.8, 5.0), large=0.95)), ("platane", 103, dict(feuille=(5.0, 6.6), large=0.92, nb=34)), ("marronnier", 105, dict(feuille=(5.2, 7.0), large=0.52, nb=40)),
                    ("pommier", 107, dict(feuille=(3.4, 4.4), large=0.74, fruits=4)), ("buisson", 51, dict(feuille=(3.0, 4.1), large=0.70, nb=58)), ("saule", 41, dict(feuille=(4.6, 6.4), large=0.40)), ("pin", 61, dict(feuille=(4.6, 6.2), large=0.22, nb=90))):
        v = verts[k]
        C = [np.array(v[c]) * e for c, e in (("sombre", 1.12), ("moyen", 1.05), ("clair", 1.03))]
        for i in range(2):
            im = paquet(80, n + 500 + i, C, **f)
            plein = im[..., 3] > 0.5
            y, x = np.nonzero(plein.sum(1) > 2)[0], np.nonzero(plein.sum(0) > 2)[0]
            P.poser("%s_p%d" % (k, i), im[y[0]:y[-1] + 1, x[0]:x[-1] + 1])
