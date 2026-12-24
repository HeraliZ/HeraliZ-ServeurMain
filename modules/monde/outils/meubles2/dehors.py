"""Rue, campagne, rivage, stand de tir : barrières levantes, cible, souches de cheminée, table de pique-nique, tronc couché, barques,
croix de pharmacie. Aucune marque, aucun texte lisible.

Les objets de plus de deux blocs passent par « grand » : cases porteuses choisies toutes seules, versions de loin."""
import math

import numpy as np

from atelier import sens
from dessin import Dessin, soleil
from planches import BOIS_PEINT, GALVA, NOIR, P, PIN, PLAST, TERRE, TISSU, TOLE, TOLE_USEE, Planche, Troue, photo, salir

LISTE, GRANDS = [], []
dehors = Planche("dehors", 512, 384)


def meuble(*a, **k):
    def d(f):
        LISTE.append((f, a, k))
        return f
    return d


def grand(nom, l, h, p, centre=None, **k):
    """Grand objet d'un seul tenant ; centre : case du milieu de sa version à fouiller."""
    def d(f):
        GRANDS.append((f, nom, (l, h, p), [("", (0, 0, 0), (l, h, p), centre)], {"rendu": "cutout_mipped", "son": "bois", **k}))
        return f
    return d


def panneau(nom, L, H, dens, f, S=3, troue=False, fit=True, fil=False):
    """Image d'un panneau de L x H points de modèle ; f(hauteur, largeur, L, H, graine) la peint."""
    g = sum(map(ord, nom)) % 900 + 7
    p = lambda h, w: f(h, w, L, H, g)
    return dehors(nom, int(round(L * dens)), int(round(H * dens)), Troue(lambda h, w: _deux(p(h, w))) if troue else p, dens, fit=fit, fil=fil, S=S)


def _deux(r):
    return r if isinstance(r, tuple) else (r, np.ones(r.shape[:2], np.float32))


# ==================================================================== images : barrière et cible
JAUNE = (0.520, 0.415, 0.135)
ROUGE = (0.460, 0.078, 0.062)
BLANC = (0.700, 0.690, 0.650)


def _bras(h, w, L, H, g):
    """Bras de barrière : bandes rouges et blanches réfléchissantes, passées, éraflées."""
    D = Dessin(h, w, L, H, soleil(h, w, BLANC, g, 0.2))
    D.a = P.meler(D.a, soleil(h, w, ROUGE, g + 1, 0.3), D.couv(np.abs((D.x % 12.0) - 6.0) - 3.0))
    D.bosse(0.35 - np.minimum(D.y, H - D.y), -0.2, 0.2)
    D.eclairer(0.5, 0.6)
    D.user(g, 0.42, 0.2, 0.0, 0.7)
    D.rayer(g, 22, 0.16, 6)
    return D.rendu()


def _disque_stop(h, w, L, H, g):
    """Disque de barrière : rouge bordé de blanc, barre blanche."""
    D = Dessin(h, w, L, H, soleil(h, w, ROUGE, g, 0.3))
    r = D.rond(L / 2, H / 2, L / 2 - 0.25)
    D.trait(r + 0.45, 0.8, BLANC)
    D.peindre(D.rect(L * 0.2, H * 0.41, L * 0.8, H * 0.59), BLANC)
    D.user(g, 0.4, 0.4, 0.0, 0.6)
    D.impact(L * 0.66, H * 0.70, 3, 0.4)
    D.trou(-r)
    return D.rendu()


def _coffret(h, w, L, H, g):
    """Pied de barrière : porte de visite, ouïes, serrure, bandes jaunes et noires."""
    D = Dessin(h, w, L, H, soleil(h, w, JAUNE, g, 0.35))
    D.joint(D.rect(0.9, 1.0, L - 0.9, H - 3.4, 0.4), 0.22, 0.4)
    D.bosse(D.rect(L * 0.70, H * 0.40, L * 0.82, H * 0.51, 0.2), 0.4, 0.2)
    for i in range(4):
        D.bosse(D.rect(2.0, 2.2 + i * 0.95, L - 2.0, 2.65 + i * 0.95, 0.1), -0.5, 0.14)
    D.eclairer(0.6, 0.8)
    D.a = P.meler(D.a, (0.055, 0.055, 0.055), D.couv(np.maximum(np.abs(((D.x + D.y) % 2.8) - 1.4) - 0.7, H - 2.7 - D.y)))
    return D.user(g, 0.45, 0.7, 0.7, 0.8).rendu()


def _cible(dos):
    def f(h, w, L, H, g):
        """Cible de tir : silhouette noire sur papier brun, anneaux, vrais trous de balles ; un coin arraché. dos : le même papier vu de derrière."""
        g = 77
        a = P.plat(h, w, (0.62, 0.535, 0.40)) * (0.86 + 0.28 * P.bruit(h, w, w / 2, g, 4))[..., None]
        D = Dessin(h, w, L, H, a)
        X = L - D.x if dos else D.x
        c = L / 2
        if not dos:
            s = np.minimum.reduce([P.d_rect(D.x, D.y, c, H * 0.80, L * 0.27, H * 0.17, L * 0.12), D.rect(c - L * 0.08, H * 0.60, c + L * 0.08, H * 0.75),
                                   D.poly((c - L * 0.40, H * 0.03), (c + L * 0.40, H * 0.03), (c + L * 0.41, H * 0.50), (c + L * 0.25, H * 0.65), (c - L * 0.25, H * 0.65), (c - L * 0.41, H * 0.50))])
            D.a = P.meler(D.a, (0.075, 0.075, 0.080), D.couv(s))
            for r in (1.0, 2.2, 3.4):
                D.a = P.meler(D.a, (0.56, 0.54, 0.48), D.couv(np.abs(np.hypot(D.x - c, (D.y - H * 0.38) * 0.8) - r) - 0.08) * 0.8)
            D.trait(D.rect(0.5, 0.5, L - 0.5, H - 0.5), 0.12, (0.25, 0.21, 0.16), 0.6)
        else:
            for y in (H * 0.12, H * 0.80):                            # collé sur du carton
                D.a = P.meler(D.a, (0.50, 0.43, 0.31), D.couv(np.abs(D.y - y) - 0.7) * 0.5)
            D.a = D.a * (1 + 0.05 * np.sin(D.x * 9))[..., None]
        D.a = P.meler(D.a, (0.33, 0.26, 0.17), P.lisse(0.58, 0.90, P.bruit(h, w, w / 3, g + 3, 4)) * 0.5)
        r = np.random.default_rng(g)
        for i in range(17):
            x, y = c + r.normal() * L * 0.17, H * 0.42 + r.normal() * H * 0.17
            d = np.hypot(X - x, D.y - y)
            D.a = P.meler(D.a, (0.72, 0.66, 0.54), D.couv(d - 0.52) * 0.85)
            D.trou(d - 0.31)
        D.trou(X * 0.8 + (H - D.y) - 2.8 + (np.sin(X * 5) + np.sin(D.y * 7)) * 0.25)
        return D.rendu()
    return f


# ==================================================================== images : cheminées
def _souche(h, w, L, H, g):
    """Souche de cheminée, vue de face : zinc au pied, briques brunes aux joints mangés, suie en haut, lichen."""
    D = Dessin(h, w, L, H, P.plat(h, w, (0.44, 0.405, 0.350)) * (0.85 + 0.3 * P.bruit(h, w, w / 6, g, 4))[..., None])
    bl, bh = 4.0, 1.35
    r = np.floor(D.y / bh).astype(int)
    x = D.x + (r % 2) * bl / 2
    c = np.floor(x / bl).astype(int)
    ton = np.random.default_rng(g).random((400, 60))[np.clip(r, 0, 399), np.clip(c, 0, 59)]
    d = np.maximum(np.abs((x % bl) - bl / 2) - bl / 2 + 0.17, np.abs((D.y % bh) - bh / 2) - bh / 2 + 0.17)
    b = np.asarray((0.380, 0.222, 0.168)) * (0.70 + 0.58 * ton)[..., None] * (0.86 + 0.28 * P.bruit(h, w, w / 14, g + 1, 4))[..., None]
    b = P.meler(b, (0.285, 0.245, 0.215), (ton > 0.84).astype(np.float32) * 0.6)
    D.a = P.meler(D.a, b, D.couv(d))
    D.bosse(d, 0.30, 0.16)
    D.eclairer(0.6, 0.8)
    D.a = P.meler(D.a, (0.36, 0.375, 0.27), P.lisse(0.60, 0.78, P.bruit(h, w, w / 7, g + 4, 5)) * P.lisse(0.75, 0.2, D.y / H) * 0.55)
    D.a = P.meler(D.a, (0.075, 0.068, 0.062), P.lisse(0.42, 1.05, D.y / H + (P.bruit(h, w, w / 4, g + 3, 4) - 0.5) * 0.5) * 0.66)
    z = D.y - 3.0 - 1.1 * np.floor((D.x % 8) / 4)                     # solin de zinc en escalier
    zn = np.asarray((0.40, 0.42, 0.43)) * (0.80 + 0.4 * P.bruit(h, w, w / 6, g + 6, 4))[..., None]
    D.a = P.meler(D.a, np.zeros(3, np.float32), np.clip(1 - np.abs(z) / 0.5, 0, 1) * 0.5)
    D.a = P.meler(D.a, zn, D.couv(z))
    return D.rendu()


def _mitre(h, w, L, H, g):
    """Mitre de terre cuite déroulée (u : tour, v : hauteur) : lèvre éclairée, anneau, suie qui coule."""
    D = Dessin(h, w, L, H, P.plat(h, w, (0.540, 0.285, 0.190)) * (0.84 + 0.32 * P.bruit(h, w, w / 4, g, 4, 2.5, 0.8))[..., None])
    D.z += 0.8 * P.lisse(0.7, 0.3, np.abs(D.y - H + 0.9)) + 0.45 * P.lisse(0.5, 0.2, np.abs(D.y - H * 0.24))
    D.eclairer(0.6, 0.8)
    D.a = D.a * (0.74 + 0.36 * np.clip(np.cos((D.x / L - 0.30) * 2 * math.pi) * 0.5 + 0.5, 0, 1))[..., None]
    D.a = P.meler(D.a, (0.080, 0.070, 0.062), P.lisse(0.52, 1.08, D.y / H + (P.bruit(h, w, w / 9, g + 1, 3, 1, 0.3) - 0.5) * 0.7) * 0.80)
    D.a = P.meler(D.a, (0.50, 0.47, 0.37), P.lisse(0.58, 0.80, P.bruit(h, w, w / 4, g + 2, 4)) * P.lisse(0.6, 0.1, D.y / H) * 0.5)
    return D.rendu()


def _dessus_souche(h, w, L, H, g):
    """Dalle de béton vue de dessus : mortier noirci autour des mitres, mousse."""
    D = Dessin(h, w, L, H, np.asarray(photo("Concrete042A", h, w, 40, 10, 700)) * 0.78)
    D.a = P.meler(D.a, (0.10, 0.09, 0.08), P.lisse(0.35, 0.8, P.bruit(h, w, w / 5, g, 4)) * 0.45)
    D.a = P.meler(D.a, (0.20, 0.23, 0.12), P.lisse(0.60, 0.74, P.bruit(h, w, w / 8, g + 1, 5)) * 0.6)
    return salir(D.a, g, 0.2)


def _antenne(h, w, L, H, g):
    """Antenne râteau vue à plat : barre centrale et brins, deux brins tordus (image découpée)."""
    D = Dessin(h, w, L, H, (0.40, 0.41, 0.41))
    D.a = D.a * (0.7 + 0.6 * P.bruit(h, w, w / 3, g, 3))[..., None]
    d = np.abs(D.y - H / 2) - 0.42
    for i in range(7):
        x, l = 1.0 + i * (L - 2.0) / 6, H * (0.47 - 0.030 * i)
        t = {2: 0.9, 5: -0.7}.get(i, 0.0)
        d = np.minimum(d, D.seg(x - t, H / 2 - l, x + t, H / 2 + l) - 0.30)
    D.trou(-d)
    return D.rendu()


# ==================================================================== images : bois, tronc, herbes
def _planches_table(h, w, L, H, g):
    """Dessus de table : cinq planches grises de pluie, clous, marques au couteau, mousse dans les fentes."""
    b = np.asarray(photo("Wood062", h, w, 30, 60, 1100))
    b = (b * 0.45 + b.mean(-1, keepdims=True) * 0.55) * np.asarray((1.12, 1.03, 0.88), np.float32)
    D = Dessin(h, w, L, H, b)
    n = max(1, int(round(H / 3.6)))
    for i in range(n):
        D.a = D.a * (1 + (0.12 * math.sin(i * 7.3 + g) * D.couv(D.rect(-1, i * H / n, L + 1, (i + 1) * H / n))))[..., None]
    for i in range(1, n):
        D.z -= 1.0 * P.lisse(0.30, 0.12, np.abs(D.y - i * H / n))
    for x in (L * 0.15, L * 0.85):
        for i in range(n):
            D.rivet(x, (i + 0.32) * H / n, 0.24)
            D.rivet(x, (i + 0.68) * H / n, 0.24)
    D.eclairer(0.6, 0.9)
    for i in range(1, n):
        D.a = P.meler(D.a, (0.045, 0.045, 0.030), D.couv(np.abs(D.y - i * H / n) - 0.15) * 0.9)
        D.a = P.meler(D.a, (0.205, 0.245, 0.125), P.lisse(1.0, 0.1, np.abs(D.y - i * H / n)) * P.lisse(0.52, 0.70, P.bruit(h, w, D.k * 4, g + i, 4)) * 0.7)
    D.rayer(g, 16, 0.10, 6)
    for x, y, q in ((L * 0.36, H * 0.48, 0.6), (L * 0.71, H * 0.31, 0.45)):   # croix gravées au couteau
        for a, b in ((-1, 1), (1, 1)):
            D.peindre(D.seg(x - a * q, y - b * q, x + a * q, y + b * q) - 0.10, (0.13, 0.10, 0.07), 0.9)
    return D.rendu()


def _ecorce(h, w, L, H, g):
    """Écorce déroulée (u : tour, v : longueur) : crevasses, mousse épaisse sur le dessus, bois nu où elle est tombée."""
    b = np.asarray(photo("Bark012", h, w, 10, 40, 620, True))
    b = (b * 0.35 + b.mean(-1, keepdims=True) * 0.65) / b.mean() * np.asarray((0.262, 0.232, 0.196), np.float32)
    D = Dessin(h, w, L, H, np.clip(b, 0, 1))
    u = D.x / L
    n = P.bruit(h, w, w / 3, g, 5)
    dessus = np.abs(((u - 0.25 + 0.5) % 1) - 0.5)                     # 0 : dessus du tronc ; 0,5 : dessous
    nu = P.lisse(0.64, 0.70, P.bruit(h, w, w / 2.2, g + 7, 4, 1, 2.2)) * P.lisse(0.18, 0.30, dessus)
    D.a = P.meler(D.a, np.asarray(photo("Wood059", h, w, 0, 0, 500, True)) * np.asarray((0.66, 0.61, 0.52), np.float32), nu)
    D.a = P.meler(D.a, (0.05, 0.04, 0.03), np.clip(P.flouter(nu, w / 60) * 2.2 * (1 - nu), 0, 1) * 0.6)
    m = P.lisse(0.36, 0.10, dessus + (n - 0.5) * 0.42)
    v = np.asarray((0.215, 0.275, 0.110)) * (0.55 + 0.95 * P.bruit(h, w, w / 22, g + 3, 4))[..., None]
    D.a = P.meler(D.a, v, m * 0.94)
    return np.clip(D.a, 0, 1)


def _bout_tronc(h, w, L, H, g):
    """Bout cassé : bois éclaté, cernes, centre pourri."""
    b = np.asarray(photo("Wood059", h, w, 80, 30, 460))
    D = Dessin(h, w, L, H, (b * 0.5 + b.mean(-1, keepdims=True) * 0.5) * np.asarray((0.92, 0.80, 0.62), np.float32))
    r = np.hypot(D.x - L / 2, D.y - H / 2) / (L / 2)
    t = np.arctan2(D.y - H / 2, D.x - L / 2)
    D.z += 0.5 * np.sin(r * 26 + P.bruit(h, w, w / 4, g, 3) * 9) + 0.8 * (P.bruit(h, w, w / 12, g + 1, 3) - 0.5)
    D.eclairer(0.6, 0.7)
    D.a = P.meler(D.a, (0.075, 0.055, 0.040), P.lisse(0.36, 0.10, r + 0.08 * np.sin(t * 5)))
    D.a = P.meler(D.a, (0.17, 0.14, 0.11), P.lisse(0.84, 0.94, r))
    return D.a


def _racines(h, w, L, H, g):
    """Galette de racines vue de face : motte de terre bombée, cailloux pris dedans, grosses racines tordues qui courent dessus, radicelles qui pendent (image découpée)."""
    r = np.random.default_rng(g)
    D = Dessin(h, w, L, H, P.rampe(np.clip(P.bruit(h, w, w / 6, g, 5) * 1.3 - 0.15, 0, 1), [(0, (0.090, 0.066, 0.048)), (0.5, (0.190, 0.140, 0.098)), (1, (0.330, 0.250, 0.175))]))
    cx, cy = L / 2, H / 2
    a, q0 = np.arctan2(D.y - cy, D.x - cx), np.hypot(D.x - cx, D.y - cy)
    tout = q0 - L * 0.405 * (1 + 0.075 * np.sin(a * 3 + 0.9) + 0.055 * np.sin(a * 7 + 2.0) + 0.035 * np.sin(a * 13)) - (P.bruit(h, w, D.k * 2.6, g + 1, 4) - 0.5) * 3.6
    D.z += 2.0 * np.sqrt(np.clip(1 - (q0 / (L * 0.47)) ** 2, 0, 1)) + (P.bruit(h, w, D.k * 1.5, g + 5, 4) - 0.5) * 1.5
    for _ in range(11):                                               # cailloux
        t, e = 2 * math.pi * r.random(), L * 0.36 * math.sqrt(r.random())
        x, y, c = cx + e * math.cos(t), cy + e * math.sin(t), 0.35 + 0.55 * r.random()
        d = np.hypot((D.x - x) * (0.8 + 0.4 * r.random()), D.y - y) - c
        D.peindre(d, np.asarray((0.40, 0.375, 0.33)) * (0.75 + 0.4 * r.random()), 0.9)
        D.bosse(d, 0.7, 0.35)

    def racine(x, y, t, l, e, tours):
        nonlocal tout
        c, n = np.asarray((0.300, 0.228, 0.158)) * (0.82 + 0.34 * r.random()), 9
        for s in range(n):
            t += r.normal() * 0.17 + tours / n
            x1, y1 = x + l / n * math.cos(t), y + l / n * math.sin(t)
            q = D.seg(x, y, x1, y1) - e * (1 - 0.72 * s / n)
            D.a = P.meler(D.a, c * (0.92 + 0.16 * r.random()), D.couv(q))
            D.a = P.meler(D.a, c * 0.45, np.clip(1 - np.abs(q - 0.35) / 0.35, 0, 1) * (q > 0) * 0.7)      # ombre au ras de la racine
            D.bosse(q, 0.7, 0.4)
            tout = np.minimum(tout, q)
            if s in (3, 5) and e > 0.8 and l > 8:                     # fourche
                racine(x1, y1, t + (0.7 if r.random() < 0.5 else -0.7), l * 0.38, e * 0.5, r.normal() * 0.4)
            x, y = x1, y1
    for i, (t, l, e) in enumerate(((0.2, 0.44, 1.45), (0.85, 0.36, 0.95), (1.35, 0.47, 1.25), (2.05, 0.34, 0.8), (2.55, 0.45, 1.5), (3.2, 0.36, 1.0), (3.85, 0.42, 1.2), (4.5, 0.33, 0.85), (5.05, 0.40, 1.3), (5.75, 0.35, 0.9))):
        racine(cx + 1.6 * math.cos(t), cy + 1.6 * math.sin(t), t, L * l, e, (0.9 if i % 2 else -0.7) * (0.5 + r.random()))
    for _ in range(26):                                               # radicelles qui pendent
        t, e = 2 * math.pi * r.random(), L * (0.25 + 0.17 * r.random())
        x, y, k = cx + e * math.cos(t), cy + e * math.sin(t), r.normal() * 0.8
        for s in range(4):
            x1, y1 = x + k * 0.35 + r.normal() * 0.25, y - 0.5 - 0.45 * r.random()
            q = D.seg(x, y, x1, y1) - 0.17
            D.a = P.meler(D.a, (0.36, 0.28, 0.20), D.couv(q) * 0.9)
            tout = np.minimum(tout, q)
            x, y = x1, y1
    D.eclairer(0.62, 0.8)
    D.trou(tout * -1)
    return D.rendu()


def _herbes(h, w, L, H, g):
    """Touffe d'herbes hautes à moitié sèches, vue de face (image découpée)."""
    D = Dessin(h, w, L, H, (0.30, 0.30, 0.14))
    r = np.random.default_rng(g)
    tout = np.full(D.x.shape, 9.0, np.float32)
    for i in range(46):
        x, l, k = L * (0.10 + 0.80 * r.random()), H * (0.40 + 0.58 * r.random() ** 1.3), r.normal() * 2.6
        c = np.asarray(((0.270, 0.340, 0.135), (0.385, 0.410, 0.180), (0.560, 0.500, 0.280), (0.330, 0.375, 0.155))[int(r.integers(4))]) * (0.8 + 0.4 * r.random())
        t = np.clip(D.y / l, 0, 1)
        d = np.maximum(np.abs(D.x - x - k * t ** 2) - 0.34 * (1 - t * 0.75), D.y - l)
        D.a = P.meler(D.a, c, D.couv(d))
        tout = np.minimum(tout, d)
    D.a = D.a * (0.72 + 0.42 * np.clip(D.y / H * 1.6, 0, 1))[..., None]
    D.trou(-tout)
    return D.rendu()


# ==================================================================== images : barque
def _coque_barque(h, w, L, H, g):
    """Bordés d'une barque (u : longueur, avant à gauche ; v : de la quille au plat-bord) : blanc écaillé, liston bleu, fond brun, algues."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.640, 0.630, 0.580), g, 0.25))
    bois = np.asarray(photo("Wood062", h, w, 60, 90, 1200)) * np.asarray((0.62, 0.55, 0.46), np.float32)
    D.a = P.meler(D.a, soleil(h, w, (0.140, 0.275, 0.350), g + 1, 0.4), D.couv(H - 3.0 - D.y))
    D.a = P.meler(D.a, soleil(h, w, (0.300, 0.135, 0.100), g + 2, 0.4), D.couv(D.y - H * 0.40))
    m = P.lisse(0.57, 0.61, P.bruit(h, w, D.k * 5, g + 3, 5, 3.0, 0.7))
    D.a = P.meler(D.a, bois, m)
    D.z -= 0.25 * m
    for i in range(1, 6):
        D.joint(D.y - i * H / 6, 0.24, 0.5)
    for x in np.arange(4, L, 9.5):
        for i in range(6):
            D.rivet(x, (i + 0.25) * H / 6, 0.2)
    D.eclairer(0.55, 0.8)
    D.a = P.meler(D.a, (0.115, 0.165, 0.085), P.lisse(0.50, 0.16, D.y / H + (P.bruit(h, w, D.k * 4, g + 5, 4) - 0.5) * 0.5) * 0.60)
    D.a = P.meler(D.a, (0.62, 0.61, 0.56), D.couv(np.hypot((D.x % 5.3) - 2.6, D.y - H * 0.24 - 0.7 * np.sin(D.x)) - 0.34) * 0.65)
    D.rayer(g, 20, 0.12, 9)
    return D.rendu()


def _dedans_barque(h, w, L, H, g):
    """Dedans de la barque : bordés gris bleu, membrures tous les douze points, traces d'eau."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.350, 0.415, 0.420), g, 0.35))
    m = P.lisse(0.52, 0.57, P.bruit(h, w, D.k * 6, g + 3, 5, 3.0, 0.7))
    D.a = P.meler(D.a, np.asarray(photo("Wood062", h, w, 10, 190, 1200)) * np.asarray((0.66, 0.58, 0.47), np.float32), m)
    for i in range(1, 4):
        D.joint(D.y - i * H / 4, 0.26, 0.5)
    d = np.abs((D.x % 12.0) - 6.0) - 0.95
    D.bosse(d, 1.0, 0.3)
    D.eclairer(0.6, 0.9)
    D.a = P.meler(D.a, np.zeros(3, np.float32), np.clip(1 - np.maximum(np.abs((D.x % 12.0) - 7.3) - 0.5, 0) / 0.9, 0, 1) * (d > 0) * 0.35)
    D.a = P.meler(D.a, (0.13, 0.15, 0.10), P.lisse(0.50, 0.05, D.y / H + (P.bruit(h, w, D.k * 5, g + 5, 4) - 0.5) * 0.5) * 0.7)
    return D.rendu()


def _numero(h, w, L, H, g):
    """Numéro peint à la main sur l'avant de la barque (image découpée)."""
    D = Dessin(h, w, L, H, (0.085, 0.105, 0.125))
    c = P.texte(np.zeros((h, w), np.float32), "48-117", w * 0.5, h * 0.5, h * 0.86)
    return D.a, ((c > 0.5) & (P.bruit(h, w, w / 12, g, 4) < 0.70)).astype(np.float32)


def _trou_coque(h, w, L, H, g):
    """Coque crevée : trou noir, bordés éclatés, membrure qu'on devine (image découpée)."""
    D = Dessin(h, w, L, H, (0.020, 0.018, 0.016))
    t = np.arctan2(D.y - H / 2, D.x - L / 2)
    n = P.bruit(h, w, w / 5, g, 4) - 0.5
    d = np.hypot((D.x - L / 2) / (L * 0.36), (D.y - H / 2) / (H * 0.34)) - 1 + n * 0.8 + 0.12 * np.sin(t * 7)
    D.a = P.meler(D.a, (0.20, 0.16, 0.12), D.couv(np.abs(D.x - L * 0.46) - 0.8) * 0.8)
    b = np.asarray(photo("Wood059", h, w, 5, 60, 500)) * np.asarray((0.74, 0.62, 0.47), np.float32)
    D.a = P.meler(D.a, b, P.lisse(-0.06, 0.02, d))
    D.a = P.meler(D.a, np.zeros(3, np.float32), P.lisse(0.10, 0.0, np.abs(d)) * 0.45)
    D.trou(0.20 - d + 0.10 * np.sin(D.y * 3.1))
    return D.rendu()


# ==================================================================== images : croix
def _croix(h, w, L, H, g):
    """Croix de pharmacie : caisson vert en croix, croix blanche, tubes éteints, un éclat."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.070, 0.300, 0.150), g, 0.3))
    c, b, e = L / 2, L * 0.185, L / 34

    def croix(b, c2):
        return np.minimum(np.maximum(np.abs(D.x - c) - b, np.abs(D.y - c) - c2), np.maximum(np.abs(D.y - c) - b, np.abs(D.x - c) - c2))
    ext, k = croix(b, c - 0.1), croix(b * 0.52, c * 0.78)
    D.bosse(ext + 0.4 * e, 0.35 * e, 0.35 * e)
    D.bosse(k, 0.35 * e, 0.3 * e)
    D.eclairer(0.6, 0.7)
    D.a = P.meler(D.a, soleil(h, w, (0.72, 0.73, 0.69), g + 1, 0.2), D.couv(k))
    for q in (1.0, 2.1):                                              # tubes au néon éteints, qui suivent la croix
        D.a = P.meler(D.a, (0.50, 0.56, 0.51), D.couv(np.abs(k + q * e) - 0.13 * e) * 0.8)
    D.user(g, 0.35, 0.5, 0.0, L / 20)
    x, y = c + b * 0.25, c * 1.52
    t = np.arctan2(D.y - y, D.x - x)
    d = np.hypot(D.x - x, D.y - y) - L * 0.055 * (1 + 0.3 * np.sin(t * 5) + 0.15 * np.sin(t * 8))
    D.a = P.meler(D.a, (0.035, 0.040, 0.038), D.couv(d))
    D.trait(d, 0.28 * e, (0.50, 0.52, 0.50), 0.7)
    D.trou(-ext)
    return D.rendu()


BRAS = panneau("bras_barriere", 72, 3, 3.5, _bras)
DISQUE = panneau("disque_barriere", 8, 8, 5, _disque_stop, troue=True)
COFFRET = panneau("coffret_barriere", 9, 14, 4, _coffret)
CIBLE = panneau("cible", 11, 20, 5, _cible(False), troue=True)
CIBLE_DOS = panneau("cible_dos", 11, 20, 3, _cible(True), troue=True)
SOUCHE = panneau("souche", 45, 42, 3, _souche)
MITRE = panneau("mitre", 20, 11, 3, _mitre)
DALLE = panneau("dessus_souche", 46, 14, 2, _dessus_souche)
ANTENNE = panneau("antenne", 19, 13, 4, _antenne, troue=True)
PLANCHES_TABLE = panneau("planches_table", 44, 18, 3, _planches_table)
ECORCE = panneau("ecorce", 42, 44, 3, _ecorce)
BOUT = panneau("bout_tronc", 12, 12, 4, _bout_tronc)
RACINES = panneau("racines", 32, 32, 3, _racines, troue=True)
HERBES = panneau("herbes", 15, 11, 4, _herbes, troue=True)
COQUE = panneau("coque_barque", 107, 17, 3, _coque_barque)
DEDANS = panneau("dedans_barque", 104, 11, 2.4, _dedans_barque)
NUMERO = panneau("numero_barque", 15, 3.4, 5, _numero, troue=True)
TROU = panneau("trou_coque", 15, 10, 4, _trou_coque, troue=True)
CROIX = panneau("croix", 34, 34, 3, _croix, troue=True)


# ==================================================================== aides
def touffe(m, x, z, l=14, h=10, a=0.0, teinte=None):
    """Touffe d'herbes : deux images croisées, vues des deux côtés."""
    if m.niveau == 2:
        return
    with m.t(x, 0, z, ry=a):
        for q in (0, 90):
            with m.t(ry=q):
                m.q([(-l / 2, -0.1, 0), (l / 2, -0.1, 0), (l / 2, h, 0), (-l / 2, h, 0)], HERBES, teinte, double=True, libre=True)


def oriente(m, q, vers, img, uv, teinte=None, libre=False):
    """Quadrilatère retourné si besoin pour regarder vers « vers »."""
    o = sens(q, vers)
    m.q([q[i] for i in o], img, teinte, uv=[uv[i] for i in o], libre=libre)


# ==================================================================== barrières levantes
FER = (0.30, 0.30, 0.295)


def _pied_barriere(m):
    """Coffret, socle boulonné, moyeu du bras. Le bras tourne devant lui."""
    m.b(1.6, 0, 0.8, 14.4, 0.7, 12.4, GALVA, sauf="b", teinte=(0.72, 0.72, 0.70))
    m.b(3.5, 0.7, 2.2, 12.5, 14.4, 10.6, COFFRET, sauf="bh")
    m.b(3.0, 14.4, 1.7, 13.0, 15.5, 11.1, TOLE, teinte=(0.62, 0.50, 0.17))
    with m.t(8, 11.6, 10.6, rx=90):
        m.cyl(0, 0, 0, 2.0, 3.4, 8, TOLE_USEE, teinte=FER)
    m.solide(3, 0, 1.7, 13, 15.6, 11.1)


def _bras_barriere(m, angle):
    """Bras (vers la droite, depuis le moyeu), contrepoids de l'autre côté, disque rouge au milieu."""
    with m.t(8, 11.6, 0, rz=angle):
        m.b(-4.2, -1.5, 11.9, 67, 1.5, 13.3, BRAS, d=TOLE, g=None, garde=True)
        m.b(-7.4, -2.4, 11.2, -2.9, 2.4, 14.0, TOLE_USEE, teinte=FER)
        c = [(30, -4), (38, -4), (38, 4), (30, 4)]
        m.q([(x, y, 13.42) for x, y in c], DISQUE)
        m.q([(68 - x, y, 11.78) for x, y in c], DISQUE)


@grand("barriere_levante_baissee", 5, 2, 1, son="metal")
def barriere_levante_baissee(m):
    """Barrière levante baissée : coffret jaune, bras rouge et blanc posé sur sa fourche, disque rouge."""
    _pied_barriere(m)
    _bras_barriere(m, -0.8)
    m.b(66.4, 0, 9.6, 72.8, 0.6, 15.6, GALVA, sauf="b", teinte=(0.72, 0.72, 0.70))
    m.b(68.8, 0.6, 11.8, 70.4, 9.2 if not m.niveau else 10.4, 13.4, GALVA, sauf="bh", garde=True)
    for z in (11.1, 13.4):
        m.b(68.8, 7.8, z, 70.4, 12.2, z + 0.7, GALVA)
    m.solide(13, 9.4, 11.6, 75, 13.2, 13.6)
    m.solide(68.4, 0, 11.4, 70.8, 9.4, 13.8)


@grand("barriere_levante_levee", 1, 5, 1, son="metal")
def barriere_levante_levee(m):
    """La même, bras levé."""
    _pied_barriere(m)
    _bras_barriere(m, 86.5)
    m.solide(7.4, 12, 11.6, 12.6, 78.5, 13.6)


# ==================================================================== cible de tir
@meuble("cible_tir", 1, 2, 1, rendu="cutout_mipped", boites=[(1.0, 0, 3.0, 15.0, 3.6, 13.0), (2.6, 3.6, 6.0, 13.4, 30, 8.4)])
def cible_tir(m):
    """Cible de tir : silhouette percée d'impacts, agrafée sur deux piquets calés par des sacs de sable."""
    b, s = (0.86, 0.80, 0.70), (0.485, 0.430, 0.300)
    with m.t(rz=-2.4, rx=-3.0, pivot=(8, 0, 7)):
        for x in (3.2, 11.2):
            m.b(x, 0, 6.2, x + 1.6, 28.6, 7.6, PIN, sauf="b", teinte=b)
        for y in (11.6, 25.4):
            m.b(2.6, y, 5.4, 13.4, y + 1.3, 6.2, PIN, teinte=b)
        m.q([(2.5, 9.4, 7.85), (13.5, 9.4, 7.85), (13.5, 29.6, 7.7), (2.5, 29.6, 7.7)], CIBLE)
        m.q([(13.5, 9.4, 7.7), (2.5, 9.4, 7.7), (2.5, 29.6, 7.62), (13.5, 29.6, 7.62)], CIBLE_DOS)
    for x, z, a, l, k in ((4.4, 11.0, 7, 3.6, 1.0), (11.7, 11.2, -5, 3.5, 0.92), (8.0, 3.3, -4, 5.6, 0.96)):
        with m.t(x, 0, z, ry=a):
            m.coussin(-l, 0, -2.4, l, 3.6 * k, 2.4, TISSU, r=1.3, teinte=tuple(v * k for v in s))


# ==================================================================== souches de cheminée
def _souche_forme(m, x0, x1, z0, z1, mitres, u=1.0):
    """Corps de brique, couronnement évasé, dalle, mitres (x, hauteur). u : part de la largeur de l'image prise par la façade."""
    f = lambda a, b: (SOUCHE.abs(a, 1), SOUCHE.abs(b, 1), SOUCHE.abs(b, 0), SOUCHE.abs(a, 0))
    k = (z1 - z0) / 45.0
    for q, uv in (([(x0, 0, z1), (x1, 0, z1), (x1, 40, z1), (x0, 40, z1)], f(0, u)), ([(x1, 0, z0), (x0, 0, z0), (x0, 40, z0), (x1, 40, z0)], f(1 - u, 1)),
                  ([(x1, 0, z1), (x1, 0, z0), (x1, 40, z0), (x1, 40, z1)], f(0.36, 0.36 + k)), ([(x0, 0, z0), (x0, 0, z1), (x0, 40, z1), (x0, 40, z0)], f(0.09, 0.09 + k))):
        m.q(q, SOUCHE, uv=uv)

    def tour(e, y):
        return [(x0 - e, y, z1 + e), (x1 + e, y, z1 + e), (x1 + e, y, z0 - e), (x0 - e, y, z0 - e)]

    def carre(img, a, b, haut, bas):
        return [img.abs(a, bas), img.abs(b, bas), img.abs(b, haut), img.abs(a, haut)]
    A, B, C, D = tour(0, 40), tour(1.3, 41.6), tour(1.3, 45.4), tour(0.2, 46.8)
    n = 1 if u == 1.0 else 0.32
    for i in range(4):
        j = (i + 1) % 4
        a, b = (0, u) if i % 2 == 0 else (0.36, 0.36 + k)
        m.q([A[i], A[j], B[j], B[i]], SOUCHE, (0.72, 0.72, 0.72), uv=carre(SOUCHE, a, b, 0.10, 0.14), garde=True)
        m.q([B[i], B[j], C[j], C[i]], SOUCHE, uv=carre(SOUCHE, a, b, 0.02, 0.12))
        m.q([C[i], C[j], D[j], D[i]], DALLE, (0.92, 0.92, 0.92), uv=carre(DALLE, 0, n if i % 2 == 0 else 0.3, 0.88, 1), garde=True)    # dalle en pente tout autour
    m.q(D, DALLE, uv=carre(DALLE, 0, n, 0, 1))
    for i, (x, hh) in enumerate(mitres):
        with m.t(x, 46.7, (z0 + z1) / 2, rz=(0.0, -1.5, 2.5)[i % 3], ry=i * 25):
            m.cyl(0, 0, 0, 3.9, hh, 6 if i % 2 else 5, MITRE, r2=2.9, dessus=NOIR)
    m.solide(x0 - 0.6, 0, z0 - 0.6, x1 + 0.6, 46.8, z1 + 0.6)


@grand("cheminee_brique", 3, 4, 1, son="terre")
def cheminee_brique(m):
    """Souche de cheminée en brique : zinc au pied, couronnement, trois mitres de terre cuite noircies."""
    _souche_forme(m, 2.0, 46.0, 2.6, 13.4, ((10.5, 12.6), (24.5, 16.4), (37.5, 11.2)))
    m.solide(6, 46.8, 4, 42, 58, 12)


@grand("cheminee_brique_petite", 1, 4, 1, son="terre")
def cheminee_brique_petite(m):
    """Petite souche : une mitre, et la vieille antenne râteau attachée au flanc."""
    _souche_forme(m, 2.4, 13.6, 2.4, 13.6, ((7.4, 13.0),), 0.25)
    m.tube([(12.0, 30, 15.5), (11.8, 55.0, 15.2), (8.4, 62.4, 9.0)], 0.45, TOLE_USEE, 3, teinte=(0.45, 0.45, 0.45))      # mât plié par le vent
    with m.t(8.0, 62.4, 9.0, ry=12, rz=7, rx=-6):
        m.q([(-7.2, 0, 4.9), (7.2, 0, 4.9), (7.2, 0, -4.9), (-7.2, 0, -4.9)], ANTENNE, double=True, libre=True)
    m.solide(4, 46.8, 4, 11, 59, 12)


# ==================================================================== table de pique-nique
GRIS_BOIS = (0.565, 0.520, 0.430)


def _planche(m, x0, y0, z0, x1, y1, z1, n=5, i=0):
    """Planches posées à plat : la grande image sur le dessus et le dessous (n planches prises à partir de la i-ème)."""
    v0, v1, u1 = i / 5, (i + n) / 5, min(1.0, (x1 - x0) / 44)
    uv = [PLANCHES_TABLE.abs(0, v1), PLANCHES_TABLE.abs(u1, v1), PLANCHES_TABLE.abs(u1, v0), PLANCHES_TABLE.abs(0, v0)]
    m.b(x0, y0, z0, x1, y1, z1, BOIS_PEINT, teinte=GRIS_BOIS, sauf="hb")
    m.q([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], PLANCHES_TABLE, uv=uv)
    m.q([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], PLANCHES_TABLE, (0.62, 0.62, 0.62), uv=uv)


@grand("table_pique_nique", 3, 1, 2)
def table_pique_nique(m):
    """Table de pique-nique en bois grisé et ses deux bancs ; au fond, le banc a cassé. Une boîte de conserve oubliée."""
    _planche(m, 2, 11.0, -5.8, 46, 12.1, 5.8)
    _planche(m, 2, 6.5, 9.2, 46, 7.5, 13.8, 2)
    _planche(m, 2, 6.5, -13.8, 26.5, 7.5, -9.2, 2, 3)
    with m.t(27.0, 7.0, -11.8, rz=-18.5, ry=-7):                         # la moitié cassée pend jusqu'au sol
        _planche(m, 0, -0.5, -2.2, 19.4, 0.5, 2.2, 2, 1)
    for x, c in ((8.4, 1), (38.0, -1)):
        for s in (1, -1):
            with m.t(x, 0, s * 11.6, rx=-s * 36.5):
                m.b(0, 0.4, -1.0, 1.6, 13.4 if not m.niveau else 12.6, 1.0, BOIS_PEINT, sauf="bh", teinte=GRIS_BOIS, garde=True)
        x2 = x + (1.6 if c > 0 else -1.3)
        m.b(x2, 5.1, -13.7, x2 + 1.3, 6.5, 13.7, BOIS_PEINT, teinte=GRIS_BOIS)
        m.tube([(x + 0.8 + c * 1.2, 6.0, 0), (x + 0.8 + c * 8.4, 10.9, 0)], 0.8, BOIS_PEINT, 4, teinte=GRIS_BOIS)
    with m.t(30.5, 13.2, 1.0, rx=90, ry=33):
        m.cyl(0, -1.8, 0, 1.15, 1.8, 7, TOLE_USEE, dessous=NOIR, teinte=(0.62, 0.60, 0.56))
    touffe(m, 9.4, -7.5, 12, 7, 20)
    touffe(m, 40.4, 8.6, 12, 8, -35)
    m.solide(2, 0, -4, 46, 12.1, 4)
    m.solide(2, 9, -5.8, 46, 12.1, 5.8)
    m.solide(2, 0, 9.2, 46, 7.5, 13.8)
    m.solide(2, 0, -13.8, 27, 7.5, -9.2)


# ==================================================================== tronc couché
def _anneau_tronc(x, y, z, r, i, n=8):
    f = lambda j: 1 + 0.085 * math.sin(j * 2.1 + i * 1.7) + 0.05 * math.sin(j * 4.7 + i)
    return [(x, y + r * f(j) * math.sin(2 * math.pi * (j + 0.5) / n), z + r * f(j) * math.cos(2 * math.pi * (j + 0.5) / n)) for j in range(n)]


@grand("tronc_couche", 6, 2, 2)
def tronc_couche(m):
    """Tronc couché moussu, galette de racines arrachée à gauche, bout éclaté, champignons, herbes autour."""
    m.finition = dict(portee=11.0, dur=0.6)
    n = 8
    S = [(9.0, 8.4, 0.0, 8.6), (30, 7.2, 0.9, 7.5), (51, 6.5, 1.3, 6.9), (71, 5.9, 0.4, 6.3), (86.5, 5.6, -1.2, 5.9)]
    V = [0.0, 0.48, 0.96, 0.50, 0.11]                                 # l'image de l'écorce fait l'aller et le retour
    if m.niveau == 2:
        S, V, n = [S[0], S[2], S[4]], [V[0], V[2], V[4]], 6
    A = [_anneau_tronc(*s, i, n) for i, s in enumerate(S)]
    eclat = [0, 2.6, -1.4, 3.4, 0.8, -2.0, 3.0, 1.2]
    A[-1] = [(x + eclat[j % 8], y, z) for j, (x, y, z) in enumerate(A[-1])]
    for i in range(len(S) - 1):
        for j in range(n):
            k = j + 1
            q = [A[i][j], A[i + 1][j], A[i + 1][k % n], A[i][k % n]]
            u0, u1 = (j + 0.5) / n, min(1.0, (k + 0.5) / n)
            c = np.mean(q, 0) - np.array([0, (S[i][1] + S[i + 1][1]) / 2, (S[i][2] + S[i + 1][2]) / 2])
            oriente(m, q, (0, c[1], c[2]), ECORCE, [ECORCE.abs(u0, V[i]), ECORCE.abs(u0, V[i + 1]), ECORCE.abs(u1, V[i + 1]), ECORCE.abs(u1, V[i])])
    x, y, z, r = S[-1]
    for j in range(n):                                                # bout creux : le bois éclate vers le cœur pourri
        a, b, c = A[-1][j], A[-1][(j + 1) % n], (x - 3.0, y, z)
        t = lambda p: BOUT.abs(0.5 + (p[2] - z) / r * 0.48, 0.5 - (p[1] - y) / r * 0.48)
        oriente(m, [a, b, c, c], (1, 0, 0), BOUT, [t(a), t(b), t(c), t(c)])
    for j, l in ((1, 5.5), (4, 4.0), (6, 6.5)) if not m.niveau else ():
        a = np.array(A[-1][j]) * 0.8 + np.array([x, y, z]) * 0.2
        m.tube([a - (3, 0, 0), a + (l * 0.45, 0.4, 0.2), a + (l, 0.9, 0.3)], [1.0, 0.6, 0.05], BOIS_PEINT, 3, teinte=(0.62, 0.50, 0.36))
    # galette de racines : terre épaisse entre deux images découpées, racines qui dépassent
    cy, R = 12.4, 15.9
    uv = [RACINES.abs(0, 0.5 + cy / R / 2), RACINES.abs(1, 0.5 + cy / R / 2), RACINES.abs(1, 0), RACINES.abs(0, 0)]
    for x, f in ((4.6, 1), (10.6, -1)):
        m.q([(x, 0.0, -R * f), (x, 0.0, R * f), (x, cy + R, R * f), (x, cy + R, -R * f)], RACINES, uv=uv)
    with m.t(4.7, cy, 0, rz=-90):
        m.cyl(0, 0, 0, 10.6, 5.8, 9, TERRE, r2=9.2, dessus=False)
    if m.niveau < 2:
        # grosses racines cassées : épaisses, courbées, inégales, au bout franc
        for a, l, tour, d, e in ((34, 1.12, 26, 1.6, 2.3), (84, 0.92, -34, -0.8, 1.6), (128, 1.14, -22, 2.4, 2.5), (337, 0.90, -20, 0.6, 1.9)):
            def p(x, k, w):
                t = math.radians(a + tour * w)
                return (max(0.3, x), max(0.8, min(30.6, cy + math.sin(t) * R * k)), max(-15.2, min(15.2, math.cos(t) * R * k)))
            m.tube([p(6.6, 0.34, 0), p(3.6, 0.62, 0.2), p(3.2 + d, 0.84, 0.6), p(3.8 + d * 1.6, l, 1)], [e, e * 0.88, e * 0.66, e * 0.42], ECORCE, 4, teinte=(1.12, 1.02, 0.92), bouts=True)
    # moignons de branches, une longue branche morte
    for p, r in (([(27, 12, 3.5), (29.5, 17.6, 6.4)], [1.9, 1.5]), ([(46, 11.5, -2.6), (49, 19, -6.0), (55, 25.5, -7.2), (57, 30.5, -10)], [1.7, 1.2, 0.8, 0.2]),
                 ([(63, 6, 6.0), (68, 4.2, 12.0), (78, 1.4, 14.6)], [1.5, 1.0, 0.2]), ([(76, 9.5, -2.8), (78, 14.4, -5.4)], [1.4, 1.1])):
        m.tube(p, r, ECORCE, 4, bouts=True, teinte=(1.0, 0.95, 0.9))
    for x, y, a in ((37.5, 5.4, 8), (40.8, 7.6, -6), (43.6, 5.0, 4)):  # champignons en étagère
        with m.t(x, y, 7.4, rx=10, rz=a):
            m.cyl(0, 0, 0, 2.2, 0.9, 6, PLAST, r2=1.5, dessous=True, teinte=(0.66, 0.47, 0.27))
    touffe(m, 20.5, 9.0, 13, 9, 15)
    touffe(m, 60.0, -7.4, 15, 10, -20)
    touffe(m, 86.0, 8.2, 13, 8, 40)
    m.solide(12, 0, -6.4, 90, 12.6, 7.4)
    m.solide(3.5, 0, -11.5, 12, 24, 11.5)


# ==================================================================== barques
#            distance à l'avant, demi-largeur et hauteur du plat-bord, demi-largeur et hauteur du bouchain, quille
STATIONS = [(1.6, 0.7, 23.0, 0.5, 9.8, 6.0), (9.5, 7.8, 20.6, 3.8, 6.4, 2.4), (24, 14.8, 17.8, 9.4, 4.3, 0.8), (45, 19.2, 15.8, 14.2, 3.5, 0.2),
            (67, 20.2, 15.0, 15.6, 3.3, 0.0), (89, 19.2, 15.0, 14.8, 3.5, 0.3), (109, 15.8, 16.0, 11.8, 4.3, 1.4)]
BLEU, BOIS_RAME = (0.30, 0.47, 0.55), (0.66, 0.55, 0.39)
Z = lambda d: 16.0 - d
FOND = 5.4                                                            # hauteur du plancher de la barque


def _stations(m):
    return STATIONS if not m.niveau else [STATIONS[i] for i in ((0, 2, 4, 6) if m.niveau == 1 else (0, 3, 6))]


def _droite(s, t):
    """Quille, bouchain, plat-bord d'une station, du côté s (barque à l'endroit)."""
    d, B, G, C, H, K = t
    return (24.0, K, Z(d)), (24 + s * C, H, Z(d)), (24 + s * B, G, Z(d))


def _retournee(s, t):
    d, B, G, C, H, K = t
    y = lambda v: 16.1 - 0.84 * v - 0.022 * d
    return (24.0, y(K), Z(d)), (24 + s * C, y(H), Z(d)), (24 + s * B, -0.1, Z(d))


def _bordes(m, S, P3, haut):
    """Coque : de chaque côté, le fond (quille au bouchain) puis le flanc (bouchain au plat-bord). haut : le fond regarde vers le haut (1) ou le bas (-1)."""
    for s in (1, -1):
        for A, B in zip(S, S[1:]):
            a, b = P3(s, A), P3(s, B)
            u0, u1 = (A[0] - 1.6) / 107.4, (B[0] - 1.6) / 107.4
            for i, v0, v1, vers in ((0, 0.0, 0.30, (s * 0.5, haut, 0)), (1, 0.30, 1.0, (s, 0, 0))):
                oriente(m, [a[i], b[i], b[i + 1], a[i + 1]], vers, COQUE, [COQUE.abs(u0, 1 - v0), COQUE.abs(u1, 1 - v0), COQUE.abs(u1, 1 - v1), COQUE.abs(u0, 1 - v1)])


def _numeros(m, P3):
    """Numéro de chaque côté de l'avant, posé sur le flanc entre deux stations (lisible des deux côtés)."""
    if m.niveau:
        return
    for s in (1, -1):
        a, b = P3(s, STATIONS[2]), P3(s, STATIONS[3])
        pt = lambda u, v: (np.array(a[1]) * (1 - u) + np.array(b[1]) * u) * (1 - v) + (np.array(a[2]) * (1 - u) + np.array(b[2]) * u) * v
        e = (0.70, 0.42) if a[2][1] < a[1][1] else (0.42, 0.70)       # bas et haut du numéro, barque retournée ou non
        g, d = (0.16, 0.76) if s > 0 else (0.76, 0.16)                # gauche et droite pour qui regarde ce côté
        q = [pt(g, e[0]), pt(d, e[0]), pt(d, e[1]), pt(g, e[1])]
        n = np.cross(q[2] - q[0], q[3] - q[1])
        m.q([p + n / np.linalg.norm(n) * 0.14 for p in q], NUMERO)


def _tableau(m, S3):
    """Tableau arrière : cinq points, du plat-bord gauche au plat-bord droit en passant par la quille."""
    g2, g1, k, d1, d2 = S3
    h = ((g2[0] + d2[0]) / 2, (g2[1] + d2[1]) / 2, g2[2])
    larg = abs(d2[0] - g2[0])
    for q in ([k, g1, g2, h], [d1, k, h, d2]):                        # la peinture des flancs continue : fond brun, blanc, liston bleu
        oriente(m, q, (0, 0, -1), COQUE, [COQUE.abs(0.56 + 0.30 * (p[0] - g2[0]) / larg, 1 - (0.16 + 0.84 * (p[1] - k[1]) / (h[1] - k[1]))) for p in q])


def _barque(m, penche):
    """La barque à l'endroit, penchée sur le côté : coque, bancs, rame, bouée, cordage, reste d'eau au fond."""
    m.finition = dict(portee=12.0, dur=0.58)
    S = _stations(m)
    larg = lambda t: max(0.05, t[3] + (t[1] - t[3]) * max(0, (FOND - t[4]) / (t[2] - t[4])) - 1.1)          # demi-largeur du plancher
    with m.t(rz=penche, pivot=(24, 0, 0)):
        _bordes(m, S, _droite, -1)
        _numeros(m, _droite)
        for A, B in zip(S, S[1:]):                                    # dedans, plat-bord, plancher
            u0, u1, y = (A[0] - 1.6) / 107.4, (B[0] - 1.6) / 107.4, lambda t: max(FOND, t[4])
            zi = lambda t: Z(max(3.0, min(107.6, t[0])))
            for s in (1, -1):
                i = lambda t: ((24 + s * larg(t), y(t), zi(t)), (24 + s * max(0.05, t[1] - 1.5), t[2] - 0.05, zi(t)), (24 + s * t[1], t[2], Z(t[0])))
                a, b = i(A), i(B)
                oriente(m, [a[0], b[0], b[1], a[1]], (-s, 0.3, 0), DEDANS, [DEDANS.abs(u0, 1), DEDANS.abs(u1, 1), DEDANS.abs(u1, 0), DEDANS.abs(u0, 0)])
                q = [a[1], b[1], b[2], a[2]]
                m.q([q[k] for k in sens(q, (0, 1, 0))], BOIS_PEINT, BLEU)
            m.q([(24 - larg(A), y(A), zi(A)), (24 + larg(A), y(A), zi(A)), (24 + larg(B), y(B), zi(B)), (24 - larg(B), y(B), zi(B))], BOIS_PEINT, (0.33, 0.30, 0.235))
        d, B, G, C, H, K = STATIONS[-1]
        z = Z(d)
        _tableau(m, [(24 - B, G, z), (24 - C, H, z), (24, K, z), (24 + C, H, z), (24 + B, G, z)])
        m.q([(24 - larg(STATIONS[-1]), FOND, z + 1.4), (24 + larg(STATIONS[-1]), FOND, z + 1.4), (24 + B - 1.4, G, z + 1.4), (24 - B + 1.4, G, z + 1.4)], BOIS_PEINT, (0.40, 0.46, 0.46))
        m.q([(24 - B, G + 0.02, z + 1.4), (24 + B, G + 0.02, z + 1.4), (24 + B, G + 0.02, z), (24 - B, G + 0.02, z)], BOIS_PEINT, BLEU)
        for d, dy in ((27, 0.4), (58, 0), (88, 0)) if m.niveau < 2 else ((58, 0),):
            w = float(np.interp(d + 2.4, [t[0] for t in S], [t[1] + (t[3] - t[1]) * 0.42 for t in S])) - (0.6 if not m.niveau else 1.5)      # de loin, la coque a moins de pans
            m.b(24 - w, 10.2 + dy, Z(d + 5.6), 24 + w, 11.4 + dy, Z(d), BOIS_PEINT, teinte=(0.47, 0.42, 0.33))
        m.q([(24 - 13.0, FOND + 0.3, Z(94.5)), (24 + 13.4, FOND + 0.3, Z(94.5)), (24 + 11.4, FOND + 0.3, Z(107)), (24 - 11.0, FOND + 0.3, Z(107))], NOIR, (1.1, 1.35, 1.0))
        with m.t(16.0, 12.3, Z(24), ry=-9.5, rx=1.5):                 # rame posée sur les bancs
            m.tube([(0, 0, 0), (0, 0, -56)], 0.62, BOIS_PEINT, 4, teinte=BOIS_RAME)
            m.b(-2.0, -0.35, -72, 2.0, 0.35, -55, BOIS_PEINT, teinte=BOIS_RAME)
        with m.t(31.4, FOND, Z(76), rz=-14, ry=20):                   # bouée, cordage lové
            m.cyl(0, 0.2, 0, 1.6, 2.2, 7, PLAST, r2=3.2, teinte=(0.62, 0.24, 0.09), dessus=False)
            m.cyl(0, 2.2, 0, 3.2, 5.0, 7, PLAST, r2=2.0, teinte=(0.62, 0.24, 0.09))
        m.cyl(17.0, FOND, Z(43), 4.4, FOND + 1.5, 8, TISSU, r2=3.4, teinte=(0.46, 0.38, 0.25))
        m.cyl(17.4, FOND + 1.5, Z(43.5), 3.3, FOND + 2.7, 8, TISSU, r2=2.2, teinte=(0.50, 0.42, 0.28))
        m.b(23.3, 6.6, Z(2.0), 24.7, 24.0, Z(0.5), BOIS_PEINT, teinte=(0.42, 0.37, 0.29))         # étrave


def _corps_barque(m):
    m.solide(6.5, 0, Z(108), 41.5, FOND, Z(24))
    m.solide(14, 0, Z(24), 34, 8, Z(8))
    for s in (1, -1):
        for d0, d1, x, e, h in ((38, 104, 18.6, 1.6, 15.0), (20, 38, 13.6, 1.9, 17.0), (6, 20, 6.6, 2.4, 19.0)):
            c = 24 + s * x + 1.6
            m.solide(c - e, 5, Z(d1), c + e, h - s * 2.2, Z(d0))
    m.solide(9, 5, Z(109), 41, 15.5, Z(106))
    for d in (27, 58, 88):
        m.solide(11, 9, Z(d + 5.6), 39, 11.4, Z(d))


@grand("barque_peche", 3, 2, 7, centre=(1, 0, 3))
def barque_peche(m):
    """Barque de pêcheur échouée, un peu penchée : trois bancs, une rame, une bouée, un reste d'eau au fond, l'amarre qui traîne."""
    _barque(m, -8.5)
    m.tube([(27.0, 20.2, 14.9), (27.8, 13.0, 15.3), (28.8, 5.0, 15.3), (30.2, 1.0, 14.6), (33.4, 0.4, 12.2), (36.8, 0.4, 8.8), (40.0, 0.4, 8.0), (43.6, 0.4, 10.6)], 0.42, TISSU, 3, teinte=(0.72, 0.62, 0.44))
    _corps_barque(m)


@grand("barque_a_flot", 3, 2, 7, centre=(1, 0, 3), appui="rien")
def barque_a_flot(m):
    """La même sur l'eau : posée dans la case juste au-dessus de la surface, sa coque s'enfonce dans l'eau, l'amarre pend à l'avant."""
    m.descend = 6.0                                                   # quatre points d'eau autour de la coque ; le plancher reste au sec
    _barque(m, 1.6)
    m.tube([(25.0, 21.4, 14.4), (26.0, 14.0, 15.6), (26.6, 5.0, 15.4)], 0.42, TISSU, 3, teinte=(0.72, 0.62, 0.44))
    with m.t(0, -m.descend, 0):
        _corps_barque(m)


@grand("barque_retournee", 3, 1, 7)
def barque_retournee(m):
    """Barque retournée sur le sable, coque crevée, la rame posée contre elle."""
    m.finition = dict(portee=12.0, dur=0.58)
    _bordes(m, _stations(m), _retournee, 1)
    _numeros(m, _retournee)
    g, d = _retournee(-1, STATIONS[-1]), _retournee(1, STATIONS[-1])
    _tableau(m, [g[2], g[1], g[0], d[1], d[2]])
    for A, E in zip(STATIONS[1:], STATIONS[2:]) if not m.niveau else ():             # quille
        p, q = _retournee(1, A)[0], _retournee(1, E)[0]
        c, l = [], np.linalg.norm(np.subtract(p, q))
        for x, y in ((23.2, -0.5), (23.2, 0.9), (24.8, 0.9), (24.8, -0.5)):
            c.append(((x, p[1] + y, p[2]), (x, q[1] + y, q[2])))
        for (a0, a1), (b0, b1), vers in ((c[0], c[1], (-1, 0, 0)), (c[1], c[2], (0, 1, 0)), (c[2], c[3], (1, 0, 0))):
            oriente(m, [a0, a1, b1, b0], vers, BOIS_PEINT, BOIS_PEINT.uv_face([(0, 0, 0), (l, 0, 0), (l, 1.5, 0), (0, 1.5, 0)], 3), (0.43, 0.33, 0.25))
    if m.niveau < 2:                                                  # trou dans les bordés, à droite
        A, E = _retournee(1, STATIONS[3]), _retournee(1, STATIONS[4])
        pt = lambda u, v: (np.array(A[0]) * (1 - v) + np.array(A[1]) * v) * (1 - u) + (np.array(E[0]) * (1 - v) + np.array(E[1]) * v) * u + (0.03, 0.16, 0)
        oriente(m, [pt(0.10, 0.98), pt(0.80, 0.98), pt(0.80, 0.14), pt(0.10, 0.14)], (0.2, 1, 0), TROU, [TROU.abs(0, 1), TROU.abs(1, 1), TROU.abs(1, 0), TROU.abs(0, 0)])
    with m.t(4.4, 0.6, Z(28), ry=-3, rz=6):
        m.tube([(0, 0, 0), (0, 0.2, -50)], 0.62, BOIS_PEINT, 4, teinte=BOIS_RAME)
        m.b(-2.2, -0.3, -66, 2.2, 0.4, -49, BOIS_PEINT, teinte=BOIS_RAME)
    touffe(m, 39.5, Z(18), 13, 8, 25)
    touffe(m, 7.4, Z(104), 13, 9, -10)
    touffe(m, 42.6, Z(84), 9, 7, 70)
    m.solide(5.5, 0, Z(106), 42.5, 11, Z(38))
    m.solide(11, 0, Z(38), 37, 11, Z(20))
    m.solide(17.5, 0, Z(20), 30.5, 8, Z(5))
    m.solide(13, 11, Z(100), 35, 14.4, Z(42))


# ==================================================================== croix de pharmacie
def _caisson_croix(m, x, y, l, z0, z1, dos=True):
    """Croix verte et blanche en caisson ; (x, y) : son centre."""
    c, b = l / 2, l * 0.185
    q = [(x - c, y - c), (x + c, y - c), (x + c, y + c), (x - c, y + c)]
    m.q([(a, e, z1) for a, e in q], CROIX)
    if dos:
        m.q([(2 * x - a, e, z0) for a, e in q], CROIX)
    i = 0.12 * l / 34
    b, c = b - i, c - i
    T = [(b, -c), (b, -b), (c, -b), (c, b), (b, b), (b, c), (-b, c), (-b, b), (-c, b), (-c, -b), (-b, -b), (-b, -c)]
    for k in range(12):
        (xa, ya), (xb, yb) = T[k], T[(k + 1) % 12]
        m.q([(x + xa, y + ya, z1 - 0.02), (x + xa, y + ya, z0 + 0.02), (x + xb, y + yb, z0 + 0.02), (x + xb, y + yb, z1 - 0.02)], TOLE, (0.105, 0.330, 0.180))


@grand("croix_pharmacie_mat", 3, 6, 1, son="metal")
def croix_pharmacie_mat(m):
    """Croix de pharmacie éteinte sur son mât : caisson vert, croix blanche, un éclat dans la glace."""
    g = (0.50, 0.51, 0.50)
    with m.t(rz=1.6, pivot=(24, 0, 8)):
        m.tube([(24, 0, 8), (24, 30, 8), (24, 62.4, 8)] if m.niveau < 2 else [(24, 0, 8), (24, 62.4, 8)], 1.35, TOLE_USEE, 6, teinte=g, garde=True)
        _caisson_croix(m, 24, 78, 34, 5.4, 10.6)
        m.b(21.6, 58.6, 6.2, 26.4, 61.4, 9.8, TOLE_USEE, teinte=g)
        m.tube([(26.4, 60, 8.0), (27.4, 50, 8.6), (25.0, 40, 9.0)], 0.32, NOIR, 3)
        m.b(22.4, 13.0, 9.1, 25.6, 19.0, 10.4, TOLE_USEE, teinte=g)
    m.b(19.4, 0, 3.4, 28.6, 0.9, 12.6, GALVA, sauf="b", teinte=(0.75, 0.75, 0.74))
    for x, z in ((20.6, 4.6), (27.4, 4.6), (20.6, 11.4), (27.4, 11.4)):
        m.b(x - 0.5, 0.9, z - 0.5, x + 0.5, 1.6, z + 0.5, NOIR, sauf="b", teinte=(1.6, 1.6, 1.6))
    m.solide(22.4, 0, 6.4, 25.6, 62, 9.6)
    m.solide(17, 61, 5, 31, 95, 11)
    m.solide(7, 71, 5, 41, 85, 11)


@meuble("croix_pharmacie", 1, 1, 1, rendu="cutout_mipped", appui="mur", son="metal", boites=[(1.2, 1.2, 0, 14.8, 14.8, 3.6)])
def croix_pharmacie(m):
    """La même, petite, vissée au mur."""
    _caisson_croix(m, 8, 8.2, 13.6, 0.5, 3.4, False)
    m.b(6.6, 6.8, 0, 9.4, 9.6, 0.5, TOLE, sauf="fa", teinte=(0.3, 0.3, 0.3))
    m.tube([(8.6, 1.6, 1.4), (9.4, 0.4, 0.8), (12.4, 0.2, 0.4)], 0.22, NOIR, 3)


dehors.ranger()
