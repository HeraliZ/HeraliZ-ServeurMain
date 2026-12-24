"""Campagne et bord de route : vieille caravane où l'on entre, charrette de foin, tracteur rouillé, voile de parachute affaissée. Aucune marque.

« d » est la distance depuis l'avant de l'emprise (z = 16 - d)."""
import math

import numpy as np

from atelier import sens
from dehors import ECORCE, touffe
from dessin import ROUILLE, Dessin, soleil
from planches import BOIS_PEINT, DRAP, GALVA, NOIR, P, PAPIER, PLAST, SKAI, STRATIFIE, TISSU, TOLE, TOLE_USEE, VERRE, Planche, Troue, photo, salir
from vehicules import VOLANT, _flanc, roue

LISTE, GRANDS = [], []
campagne = Planche("campagne", 512, 512)
Z = lambda d: 16.0 - d


def grand(nom, l, h, p, centre=None, objets=None, **k):
    """Grand objet ; objets : ses blocs s'il en faut plusieurs."""
    def d(f):
        GRANDS.append((f, nom, (l, h, p), objets or [("", (0, 0, 0), (l, h, p), centre)], {"rendu": "cutout_mipped", "son": "metal", **k}))
        return f
    return d


def panneau(nom, L, H, dens, f, S=3, troue=False, fit=True):
    g = sum(map(ord, nom)) % 900 + 7
    p = lambda h, w: f(h, w, L, H, g)
    return campagne(nom, int(round(L * dens)), int(round(H * dens)), Troue(lambda h, w: _deux(p(h, w))) if troue else p, dens, fit=fit, S=S)


def _deux(r):
    return r if isinstance(r, tuple) else (r, np.ones(r.shape[:2], np.float32))


def vers(m, q, dehors, img, teinte=None, uv=None, **k):
    """Quadrilatère tourné vers « dehors »."""
    o = sens(q, dehors)
    m.q([q[i] for i in o], img, teinte, uv=None if uv is None else [uv[i] for i in o], **k)


# ==================================================================== images : caravane
CREME = (0.655, 0.635, 0.560)
BRUN = (0.430, 0.215, 0.085)


def _bandes(D, h, w, g):
    """Les deux bandes orange et brune des années soixante-dix."""
    for y, e, c in ((14.4, 1.35, BRUN), (17.0, 0.45, (0.270, 0.170, 0.095)), (12.0, 0.35, (0.560, 0.390, 0.150))):
        D.a = P.meler(D.a, soleil(h, w, c, g + int(y), 0.35), D.couv(np.abs(D.y - y) - e))


def _algues(D, h, w, g, force=0.55):
    """Vert et gris qui coulent du toit et sous les joints."""
    n = P.bruit(h, w, D.k * 2.6, g, 4, 0.30, 5.0)
    D.a = P.meler(D.a, (0.235, 0.255, 0.165), P.lisse(0.48, 0.92, n * 0.8 + 0.35 * D.y / D.H) * force)
    D.a = P.meler(D.a, (0.215, 0.195, 0.150), P.lisse(0.34, 0.0, D.y / D.H + (P.bruit(h, w, D.k * 5, g + 1, 4) - 0.5) * 0.5) * force)


def _flanc_caravane(porte):
    def f(h, w, L, H, g):
        """Flanc de la caravane : u = d - 14 ; v = y - 7. Fenêtres, porte percée, passage de roue."""
        D = Dessin(h, w, L, H, soleil(h, w, CREME, g, 0.3))
        F = ((9, 19, 24, 30.6), (62, 19, 82, 31)) if porte else ((9, 19, 24, 30.6), (34, 23, 48, 32), (62, 19, 82, 31))
        for x in (25.6, 59.6, 87.0):
            D.joint(D.x - x, 0.35, 0.5)
        for x0, y0, x1, y1 in F:
            D.bosse(D.rect(x0 - 1.0, y0 - 1.0, x1 + 1.0, y1 + 1.0, 1.6), 0.5, 0.4)
        p = D.rect(27.0, 0.6, 38.0, 33.0, 0.8)
        if porte:
            D.bosse(p - 0.8, 0.5, 0.35)
        else:
            D.bosse(D.rect(68, 3.0, 78, 9.0, 0.4), -0.4, 0.3)         # trappe
            for i in range(4):
                D.bosse(D.rect(29.0, 4.0 + i * 1.3, 37.0, 4.6 + i * 1.3, 0.2), -0.6, 0.2)
        for x in np.arange(3, L, 7.5):
            D.rivet(x, 0.9, 0.3)
            D.rivet(x, 35.8, 0.3)
        D.eclairer(0.55, 0.8)
        _bandes(D, h, w, g)
        D.user(g, 0.32, 0.6, 0.5, 1.4)
        _algues(D, h, w, g + 9)
        D.a = P.meler(D.a, (0.030, 0.030, 0.032), D.couv(np.hypot(D.x - 50, D.y + 1.0) - 8.6))
        for i, (x0, y0, x1, y1) in enumerate(F):
            d = D.rect(x0, y0, x1, y1, 1.0)
            D.a = P.meler(D.a, (0.10, 0.10, 0.10), D.couv(d - 0.6) * 0.8)
            if (i == 0) if porte else (i != 0):
                _eclats(D, d, (x0 + x1) / 2, (y0 + y1) / 2, g + i)
            else:
                D.verre(d, g + i)
                D.fissures(d, x0 + 6.0, y0 + 7.0, g + 4, 12, 7.0)
        if porte:
            D.trou(p)
        return D.rendu()
    return f


def _eclats(D, d, cx, cy, g):
    """Vitre brisée : des éclats le long du cadre, le reste est percé."""
    r = np.random.default_rng(g)
    a = np.arctan2(D.y - cy, D.x - cx)
    dent = sum(np.abs(((a * f / math.pi + r.random() * 2) % 1) - 0.5) * 2 * c for f, c in ((5, 0.5), (9, 0.32), (17, 0.18)))
    reste = -d - 0.15 - 3.2 * np.clip(dent - 0.30, 0, 1) ** 1.5
    D.verre(d, g + 1)
    D.a = P.meler(D.a, (0.74, 0.80, 0.80), D.couv(np.abs(reste) - 0.12) * D.couv(d) * 0.7)
    D.trou(np.maximum(d, -reste))


def _face_caravane(avant):
    def f(h, w, L, H, g):
        """Avant ou arrière de la caravane : grande vitre, poignées, feux à l'arrière."""
        D = Dessin(h, w, L, H, soleil(h, w, CREME, g, 0.3))
        v = D.rect(4.0, 18.6, L - 4.0, 30.6, 1.8)
        D.bosse(v - 1.0, 0.5, 0.4)
        if avant:
            for x in (5.0, L - 5.0):
                D.bosse(D.rect(x - 1.8, 8.6, x + 1.8, 9.5, 0.3), 0.7, 0.25)
        else:
            D.bosse(D.rect(2.2, 2.2, L - 2.2, 8.4, 0.8), 0.35, 0.4)
        D.eclairer(0.55, 0.8)
        _bandes(D, h, w, g)
        D.user(g, 0.35, 0.7, 0.6, 1.4)
        _algues(D, h, w, g + 5, 0.65)
        D.a = P.meler(D.a, (0.10, 0.10, 0.10), D.couv(v - 0.7) * 0.8)
        D.verre(v, g)
        D.fissures(v, L * (0.32 if avant else 0.70), 25.5, g + 2, 14, 9.0)
        if not avant:
            for x, c in ((5.2, (0.42, 0.055, 0.045)), (8.8, (0.55, 0.27, 0.06)), (L - 5.2, (0.42, 0.055, 0.045)), (L - 8.8, (0.55, 0.27, 0.06))):
                d = D.rect(x - 1.6, 3.4, x + 1.6, 7.2, 0.4)
                if x == L - 8.8:                                      # feu cassé
                    D.a = P.meler(D.a, (0.05, 0.045, 0.04), D.couv(d))
                    continue
                D.a = P.meler(D.a, np.asarray(c, np.float32) * (0.75 + 0.5 * np.abs(np.sin(D.y * 6)))[..., None], D.couv(d))
                D.trait(d, 0.25, (0.12, 0.12, 0.12), 0.7)
            D.peindre(D.rect(L / 2 - 4.2, 3.8, L / 2 + 4.2, 6.6, 0.2), (0.52, 0.51, 0.46))
        return D.rendu()
    return f


def _porte_caravane(h, w, L, H, g):
    """Battant de la porte : cadre, petite vitre ronde aux angles, poignée arrachée."""
    D = Dessin(h, w, L, H, soleil(h, w, CREME, g, 0.3))
    D.bosse(D.rect(0.5, 0.5, L - 0.5, H - 0.5, 0.8), 0.35, 0.35)
    v = D.rect(2.2, 19.4, L - 2.2, 29.4, 1.2)
    D.bosse(v - 0.8, 0.4, 0.3)
    D.eclairer(0.55, 0.8)
    _bandes(D, h, w, g)
    D.user(g, 0.4, 0.6, 0.7)
    D.verre(v, g)
    D.fissures(v, L * 0.6, 24, g + 2, 11, 5.0)
    D.peindre(D.rect(L - 2.6, 15.6, L - 1.2, 18.4, 0.3), (0.09, 0.09, 0.09))
    return D.rendu()


def _meuble_cuisine(h, w, L, H, g):
    """Façade de kitchenette : trois portes en faux bois, une de travers, un tiroir vide."""
    b = np.asarray(photo("Wood049", h, w, 60, 20, 900)) * np.asarray((0.95, 0.80, 0.62), np.float32)
    D = Dessin(h, w, L, H, b)
    for i in range(3):
        x0, x1 = i * L / 3 + 0.4, (i + 1) * L / 3 - 0.4
        D.bosse(D.rect(x0, 0.8, x1, H - 3.6 if i != 1 else H - 0.8, 0.2), 0.35, 0.2)
        if i != 1:
            D.bosse(D.rect(x0, H - 3.2, x1, H - 0.6, 0.2), 0.35, 0.2)
    D.eclairer(0.6, 0.8)
    D.a = P.meler(D.a, (0.030, 0.026, 0.022), D.couv(D.rect(L * 2 / 3 + 0.6, H - 3.1, L - 0.6, H - 0.8)))              # tiroir absent
    for x, y in ((L / 3 - 1.6, H - 5.4), (L / 2, H - 2.4), (L * 2 / 3 + 1.8, H - 5.4)):
        D.peindre(D.rect(x - 0.9, y - 0.18, x + 0.9, y + 0.18, 0.1), (0.62, 0.60, 0.54))
    D.rayer(g, 14, 0.10, 4)
    return salir(D.a, g, 0.34, 0.25)


def _evier(h, w, L, H, g):
    """Plan de travail vu de dessus : évier d'inox sale, deux feux à gaz, tache brûlée."""
    D = Dessin(h, w, L, H, P.plat(h, w, (0.58, 0.555, 0.48)) * (0.9 + 0.2 * P.bruit(h, w, w / 3, g, 4))[..., None])
    e = D.rect(1.4, 1.4, L * 0.44, H - 1.6, 1.0)
    D.a = P.meler(D.a, P.brosse(h, w, g, [(0, (0.24, 0.25, 0.26)), (0.5, (0.45, 0.46, 0.46)), (1, (0.72, 0.73, 0.73))], 0.5, 0.06), D.couv(e))
    D.bosse(e + 0.7, -1.2, 0.7)
    q = D.rect(L * 0.52, 1.0, L - 1.0, H - 1.0, 0.6)
    D.a = P.meler(D.a, (0.080, 0.080, 0.085), D.couv(q))
    D.eclairer(0.6, 0.7)
    D.peindre(D.rond(L * 0.24, H * 0.45, 0.8), (0.05, 0.05, 0.05))
    for x in (L * 0.63, L * 0.86):
        r = np.hypot(D.x - x, D.y - H / 2)
        for k in (0.8, 1.7, 2.5):
            D.trait(r - k, 0.42, (0.34, 0.33, 0.31))
        t = np.arctan2(D.y - H / 2, D.x - x)
        D.peindre(np.maximum(np.abs(np.sin(t * 2)) * r - 0.22, r - 3.2), (0.30, 0.29, 0.28))
    D.a = P.meler(D.a, (0.13, 0.10, 0.06), P.lisse(0.58, 0.80, P.bruit(h, w, w / 5, g + 3, 4)) * 0.6)
    return salir(D.a, g + 2, 0.3)


def _mur_caravane(h, w, L, H, g):
    """Cloison vue du dedans (u = d - 16,8 ; v = y - 8) : papier peint à motifs, soubassement de faux bois, cadres des fenêtres, auréoles, un lé décollé."""
    D = Dessin(h, w, L, H, P.plat(h, w, (0.665, 0.600, 0.465)) * (0.90 + 0.2 * P.bruit(h, w, w / 6, g, 4))[..., None])
    x, y = (D.x % 5.2) - 2.6, ((D.y + 2.6 * (np.floor(D.x / 5.2) % 2)) % 5.2) - 2.6
    e = np.hypot(x / 1.15, y / 1.9)                                   # médaillons en quinconce
    D.a = P.meler(D.a, (0.560, 0.365, 0.180), D.couv(np.abs(e - 1) * 1.3 - 0.22) * 0.62)
    D.a = P.meler(D.a, (0.480, 0.255, 0.105), D.couv((e - 0.42) * 1.3) * 0.55)
    D.a = P.meler(D.a, (0.590, 0.500, 0.350), D.couv(np.abs(np.abs(x) - 2.35) - 0.16) * 0.6)
    b = np.asarray(photo("Wood049", h, w, 20, 70, 1300)) * np.asarray((1.10, 0.92, 0.72), np.float32)
    D.a = P.meler(D.a, b, D.couv(D.y - 10.4))
    D.bosse(np.abs(D.y - 10.6) - 0.5, 0.8, 0.3)
    for k in np.arange(9.0, L, 18.0):
        D.joint(np.maximum(np.abs(D.x - k), D.y - 10.2), 0.25, 0.5)
    F = ((6.2, 18.0, 21.2, 29.6), (59.2, 18.0, 79.2, 30.0))
    for x0, y0, x1, y1 in F:
        D.bosse(np.abs(D.rect(x0, y0, x1, y1, 0.8) - 0.8) - 0.7, 0.9, 0.3)
    D.eclairer(0.6, 0.8)
    for x0, y0, x1, y1 in F:
        D.a = P.meler(D.a, (0.62, 0.62, 0.59), D.couv(np.abs(D.rect(x0, y0, x1, y1, 0.8) - 0.8) - 0.75) * 0.85)
    d = np.maximum(np.abs(D.x - 50 - 0.10 * (D.y - 22)) - 2.4, 14.5 - D.y) + (P.bruit(h, w, D.k * 3, g + 7, 4) - 0.5) * 2.4      # lé décollé
    D.a = P.meler(D.a, (0.46, 0.38, 0.27), D.couv(d))
    D.trait(d, 0.35, (0.80, 0.76, 0.64), 0.6)
    n = P.bruit(h, w, D.k * 5, g + 3, 4, 0.5, 2.2)
    D.a = P.meler(D.a, (0.36, 0.28, 0.16), P.lisse(0.55, 0.95, n * 0.7 + 0.42 * D.y / H) * 0.60)                                   # eau venue du toit
    D.a = P.meler(D.a, (0.13, 0.14, 0.10), P.lisse(0.60, 0.80, P.bruit(h, w, D.k * 2.2, g + 4, 5) * 0.75 + 0.30 * np.abs(D.y / H - 0.5) * 2) * 0.55)
    return D.rendu()


def _placard(h, w, L, H, g):
    """Porte de placard en faux bois : cadre, bouton, coins gonflés d'humidité."""
    D = Dessin(h, w, L, H, np.asarray(photo("Wood049", h, w, 90, 10, 560, True)) * np.asarray((1.20, 1.00, 0.78), np.float32))
    D.bosse(np.abs(D.rect(0.9, 0.9, L - 0.9, H - 0.9, 0.2)) - 0.28, -0.5, 0.2)
    D.eclairer(0.6, 0.8)
    D.peindre(D.rond(L - 1.4, H * 0.52, 0.42), (0.70, 0.66, 0.52))
    D.a = P.meler(D.a, (0.22, 0.17, 0.11), P.lisse(0.45, 0.95, P.bruit(h, w, w / 2, g, 4) + 0.4 * (1 - D.y / H)) * 0.5)
    return D.rendu()


def _vitre_jour(h, w, L, H, g):
    """Vitre vue du dedans : le jour à travers la crasse, coulures, mousse dans les coins."""
    D = Dessin(h, w, L, H, P.rampe(np.clip(np.linspace(1, 0, h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32), 0, 1), [(0, (0.50, 0.55, 0.47)), (0.35, (0.62, 0.68, 0.64)), (1, (0.74, 0.82, 0.88))]))
    D.a = P.meler(D.a, (0.38, 0.37, 0.29), P.lisse(0.40, 0.85, P.bruit(h, w, D.k * 3, g, 5)) * 0.65)
    D.a = P.meler(D.a, (0.26, 0.28, 0.18), P.lisse(1.8, 0.0, -D.rect(0, 0, L, H) + (P.bruit(h, w, D.k * 2, g + 1, 4) - 0.5) * 1.8) * 0.75)
    D.a = P.meler(D.a, (0.48, 0.47, 0.38), P.lisse(0.58, 0.90, P.bruit(h, w, D.k * 0.8, g + 2, 3, 0.4, 7.0)) * 0.4)
    D.fissures(D.rect(0, 0, L, H), L * 0.38, H * 0.6, g, 11, 6.0, 0.3)
    return D.rendu()


# ==================================================================== images : charrette
def _roue_bois(h, w, L, H, g):
    """Roue de charrette : jante de bois cerclée de fer, douze rayons, un cassé, moyeu (image découpée)."""
    b = np.asarray(photo("Wood059", h, w, 10, 10, 700))
    b = (b * 0.45 + b.mean(-1, keepdims=True) * 0.55) * np.asarray((0.80, 0.70, 0.54), np.float32)
    D = Dessin(h, w, L, H, b)
    x, y, R = D.x - L / 2, D.y - H / 2, L / 2 - 0.15
    r, t = np.hypot(x, y), np.arctan2(y, x)
    jante, moyeu = np.abs(r - R + 1.5) - 1.45, r - 2.6
    k = np.floor((t * 12 / 2 / math.pi) % 12)
    rayon = np.maximum(np.abs(np.sin((((t * 12 / 2 / math.pi) % 1) - 0.5) * 2 * math.pi / 12)) * r - 0.62, np.maximum(1.5 - r, r - R + 1.6))
    rayon = np.where((k == 7) & (r > 5.2 + 0.5 * np.sin(x * 9)), 9.0, rayon)
    d = np.minimum(np.minimum(jante, moyeu), rayon)
    for q, z in ((jante, 0.7), (moyeu, 1.0), (rayon, 0.4)):
        D.bosse(q, z, 0.4)
    D.eclairer(0.65, 0.9)
    D.a = P.meler(D.a, np.asarray(photo("Rust009", h, w, 90, 40, 600)) * 0.75, D.couv(np.abs(r - R + 0.35) - 0.40))
    D.a = P.meler(D.a, np.asarray(photo("Rust009", h, w, 9, 140, 600)) * 0.62, D.couv(np.abs(r - 2.2) - 0.35))
    D.peindre(r - 0.8, (0.05, 0.045, 0.04))
    for i in range(6):                                                # joints des morceaux de jante
        D.a = P.meler(D.a, (0.05, 0.04, 0.03), D.couv(np.maximum(np.abs(np.sin(t - i * math.pi / 3 - 0.2)) * r - 0.12, np.maximum(r - R + 0.6, R - 2.9 - r))) * (np.cos(t - i * math.pi / 3 - 0.2) > 0))
    D.trou(-d)
    return D.rendu()


def _foin(h, w, L, H, g):
    """Foin : brins emmêlés, clairs dessus, sombres dans les creux."""
    r = np.random.default_rng(g)
    from PIL import Image, ImageDraw
    a = P.plat(h, w, (0.200, 0.155, 0.080)) * (0.7 + 0.6 * P.bruit(h, w, w / 5, g, 4))[..., None]
    for c in range(5):
        im = Image.new("L", (w, h), 0)
        q = ImageDraw.Draw(im)
        for _ in range(260):
            x, y, t, l = r.random() * w, r.random() * h, r.normal() * 0.8 + (0.4 if c % 2 else -0.5), w * (0.05 + 0.10 * r.random())
            q.line([(x, y), (x + l * math.cos(t) / 2, y + l * math.sin(t) / 2 + 1), (x + l * math.cos(t), y + l * math.sin(t))], fill=int(110 + r.random() * 145), width=max(1, int(w / 190)))
        t = (0.330 + 0.075 * c, 0.262 + 0.066 * c, 0.130 + 0.036 * c)
        a = P.meler(a, t, np.asarray(im, np.float32) / 255 * 0.95)
    return np.clip(a, 0, 1)


def _paille(h, w, L, H, g):
    """Brins de foin qui dépassent et retombent (image découpée)."""
    D = Dessin(h, w, L, H, (0.530, 0.470, 0.290))
    r = np.random.default_rng(g)
    tout = H - 1.6 + 0.8 * np.sin(D.x * 2.1) - D.y
    D.a = D.a * (0.55 + 0.6 * P.bruit(h, w, w / 30, g, 3, 3, 0.4))[..., None]
    for _ in range(60):
        x, l, k = r.random() * L, H * (0.25 + 0.72 * r.random()), r.normal() * 1.8
        t = np.clip((H - D.y) / l, 0, 1)
        q = np.maximum(np.abs(D.x - x - k * t ** 1.5) - 0.20 * (1 - t * 0.5), H - l - D.y)
        D.a = P.meler(D.a, np.asarray((0.570, 0.505, 0.315)) * (0.65 + 0.55 * r.random()), D.couv(q))
        tout = np.minimum(tout, q)
    D.trou(-tout)
    return D.rendu()


# ==================================================================== images : tracteur
ROUGE_T = (0.385, 0.118, 0.072)


def _capot_tracteur(h, w, L, H, g):
    """Côté du capot : peinture rouge partie en grandes plaques de rouille, ouïes, moulure."""
    D = Dessin(h, w, L, H, soleil(h, w, ROUGE_T, g, 0.45))
    for i in range(9):
        D.bosse(D.rect(5.0 + i * 1.7, 2.0, 5.8 + i * 1.7, 6.6, 0.3), -0.6, 0.2)
    D.bosse(np.abs(D.y - H * 0.74) - 0.5, 0.45, 0.25)
    D.joint(D.x - L * 0.72, 0.25, 0.5)
    D.eclairer(0.6, 0.8)
    D.a = P.meler(D.a, (0.50, 0.46, 0.36), D.couv(np.abs(D.y - H * 0.74) - 0.42) * 0.7)
    return D.user(g, 1.0, 0.8, 0.5, 1.3).rendu()


def _calandre_tracteur(h, w, L, H, g):
    """Calandre : barreaux verticaux, cadre, un barreau manquant."""
    D = Dessin(h, w, L, H, soleil(h, w, ROUGE_T, g, 0.45))
    e = D.rect(1.4, 1.2, L - 1.4, H - 2.4, 1.6)
    D.a = P.meler(D.a, (0.030, 0.028, 0.026), D.couv(e))
    b = np.maximum(np.abs((D.x % 1.55) - 0.775) - 0.36, e + 0.1)
    b = np.where(np.abs(D.x - L * 0.64) < 0.8, 9.0, b)
    D.a = P.meler(D.a, (0.36, 0.33, 0.27), D.couv(b))
    D.bosse(b, 0.5, 0.3)
    D.bosse(e, -0.6, 0.4)
    D.eclairer(0.6, 0.8)
    return D.user(g, 0.9, 0.8, 0.4, 1.1).rendu()


def _moteur_tracteur(h, w, L, H, g):
    """Bloc moteur : quatre cylindres, tuyaux, filtre, graisse et poussière."""
    D = Dessin(h, w, L, H, P.plat(h, w, (0.125, 0.115, 0.105)) * (0.7 + 0.6 * P.bruit(h, w, w / 5, g, 4))[..., None])
    for i in range(4):
        D.bosse(D.rect(3.0 + i * 5.4, H * 0.42, 7.4 + i * 5.4, H - 1.2, 0.6), 0.9, 0.5)
        D.bosse(D.rond(5.2 + i * 5.4, H * 0.30, 0.9), 0.7, 0.3)
    D.bosse(D.rect(0.8, H * 0.10, L - 1.0, H * 0.18, 0.3), 0.7, 0.3)
    f = D.rect(L - 6.0, H * 0.30, L - 1.6, H - 1.6, 1.2)
    D.bosse(f, 1.2, 0.8)
    for x0, y0, x1, y1 in ((4, H - 1.4, 22, H - 2.2), (22, H - 2.2, L - 4, H * 0.5), (2, H * 0.36, 20, H * 0.24)):
        q = D.seg(x0, y0, x1, y1) - 0.42
        D.a = P.meler(D.a, (0.26, 0.150, 0.095), D.couv(q))
        D.bosse(q, 0.7, 0.3)
    D.eclairer(0.8, 0.9)
    D.a = P.meler(D.a, np.asarray(ROUILLE, np.float32) * 1.2, P.lisse(0.52, 0.72, P.bruit(h, w, w / 6, g + 3, 5)) * 0.65)
    return salir(D.a, g + 5, 0.35, 0.2, (0.40, 0.34, 0.25))


# ==================================================================== images : parachute
def _toile_para(h, w, L, H, g):
    """Un fuseau de parachute (u : largeur du fuseau, v : du bord au sommet) : toile claire, coutures renforcées, plis, salissures, un accroc."""
    D = Dessin(h, w, L, H, P.plat(h, w, (0.80, 0.79, 0.74)))
    p = P.bruit(h, w, D.k * 5, g, 4, 0.45, 2.4) - 0.5
    D.z += p * 3.2 + (P.bruit(h, w, D.k * 1.8, g + 1, 3, 0.5, 2.0) - 0.5) * 0.9
    for i in range(1, 6):
        D.bosse(np.abs(D.y - i * H / 6) - 0.45, 0.35, 0.25)
    D.bosse(np.minimum(D.x, L - D.x) - 0.9, 0.5, 0.3)
    D.eclairer(0.55, 0.6)
    D.a = P.meler(D.a, (0.42, 0.38, 0.28), P.lisse(0.46, 0.90, P.bruit(h, w, D.k * 9, g + 2, 5)) * 0.55)
    D.a = P.meler(D.a, (0.30, 0.27, 0.19), P.lisse(0.22, 0.0, D.y / H + (P.bruit(h, w, D.k * 5, g + 3, 4) - 0.5) * 0.25) * 0.55)
    return D.rendu()


def _toile_dechiree(h, w, L, H, g):
    """Le même fuseau, déchiré de haut en bas (image découpée)."""
    a = _toile_para(h, w, L, H, g)
    D = Dessin(h, w, L, H, a)
    n = P.bruit(h, w, D.k * 4, g + 6, 5) - 0.5
    d = np.minimum(np.abs(D.x - L * (0.52 + 0.10 * np.sin(D.y * 0.13))) - 3.4 * np.clip(np.sin(D.y / H * math.pi * 1.15), 0, 1) + n * 3.0,
                   np.hypot((D.x - L * 0.25) / 4.5, (D.y - H * 0.22) / 6.0) * 4 - 4 + n * 4.5)
    D.a = P.meler(D.a, (0.60, 0.58, 0.50), D.couv(np.abs(d) - 0.5) * 0.7)
    D.trou(d)
    return D.rendu()


FLANC_D = panneau("flanc_caravane_porte", 96, 37.2, 2.5, _flanc_caravane(True), troue=True)
FLANC_G = panneau("flanc_caravane", 96, 37.2, 2.5, _flanc_caravane(False), troue=True)
FLANC_D.ajour = FLANC_G.ajour = True
FACE_AV = panneau("avant_caravane", 35, 37, 2.6, _face_caravane(True))
FACE_AR = panneau("arriere_caravane", 35, 37, 2.6, _face_caravane(False))
PORTE = panneau("porte_caravane", 11, 32.4, 2.8, _porte_caravane)
CUISINE = panneau("cuisine_caravane", 24, 13.5, 4, _meuble_cuisine)
EVIER = panneau("evier_caravane", 24, 10, 4, _evier)
MUR = panneau("mur_caravane", 90.6, 34, 2.3, _mur_caravane)
PLACARD = panneau("placard_caravane", 9, 16, 4, _placard)
JOUR = panneau("vitre_jour", 16, 12, 4, _vitre_jour)
FLANC_ROUE = panneau("roue_caravane", 13.2, 13.2, 4, _flanc((0.560, 0.545, 0.490), 6))
ROUE_BOIS = panneau("roue_bois", 26, 26, 3.6, _roue_bois, troue=True)
FOIN = panneau("foin", 30, 30, 3, _foin, S=2)
PAILLE = panneau("paille", 26, 8, 4, _paille, troue=True)
CAPOT = panneau("capot_tracteur", 34, 10, 4, _capot_tracteur)
CALANDRE = panneau("calandre_tracteur", 14, 17, 4, _calandre_tracteur)
MOTEUR = panneau("moteur_tracteur", 30, 12, 4, _moteur_tracteur)
FLANC_TRACTEUR = panneau("roue_tracteur", 28, 28, 3.2, _flanc((0.560, 0.430, 0.170), 8))
TOILE_PARA = panneau("toile_para", 26, 62, 2.2, _toile_para)
TOILE_DECHIREE = panneau("toile_para_dechiree", 26, 62, 2.2, _toile_dechiree, troue=True)


# ==================================================================== caravane
PROFIL = [(16.0, 7.0), (14.2, 15.0), (15.6, 27.0), (20.5, 37.5), (28.0, 42.8), (60.0, 44.2), (97.0, 42.8), (104.0, 37.5), (108.6, 27.0), (110.0, 15.0), (108.2, 7.0)]
COIN4 = ((0, 1), (1, 1), (1, 0), (0, 0))
FORMICA, PLAFOND = (0.80, 0.68, 0.52), (1.05, 1.02, 0.92)


@grand("caravane_abandonnee", 3, 3, 7, centre=(1, 0, 3))
def caravane_abandonnee(m):
    """Vieille caravane, porte arrachée d'une charnière, un pneu à plat : banquette, kitchenette, penderie, lit défait. On y entre."""
    m.finition = dict(portee=13.0, dur=0.58, souder=True)
    x0, x1 = 2.0, 37.0
    roue(m, 35.8, 5.2, Z(64), 6.6, 3.6, 1, FLANC_ROUE, n=10)
    roue(m, 3.2, 6.5, Z(64), 6.6, 3.6, -1, FLANC_ROUE, n=10)
    with m.t(rz=-1.3, rx=0.5, pivot=(19.5, 7, Z(64))):
        _caisse_caravane(m, x0, x1)
    m.couper(2, *((Z(48), Z(80)) if not m.niveau else (Z(64),)))
    # marchepied tombé, herbes
    with m.t(43.0, 0, Z(47), ry=14):
        m.b(-3.4, 2.6, -4.6, 3.4, 3.6, 4.6, TOLE_USEE, teinte=(0.42, 0.42, 0.41))
        for z in (-4.0, 3.4):
            m.b(-3.0, 0, z, 3.0, 2.6, z + 0.6, TOLE_USEE, sauf="bh", teinte=(0.36, 0.36, 0.35))
    for x, d, a in ((40.5, 71, 10), (8.0, 100, 50), (6.6, 30, -30), (30.0, 105.4, 15), (25.0, 8.2, 40)):
        touffe(m, x, Z(d), 12, 9, a)
    # collisions : plancher, murs, meubles ; la porte et le couloir restent libres
    s = m.solide
    s(x0, 0, Z(109), x1, 8, Z(15))
    s(x0, 8, Z(109), x0 + 1.4, 42, Z(15))
    s(x1 - 1.4, 8, Z(109), x1, 42, Z(53))
    s(x1 - 1.4, 8, Z(40), x1, 42, Z(15))
    s(x1 - 1.4, 40.6, Z(53), x1, 42, Z(40))
    s(x0, 8, Z(17), x1, 38, Z(14.4))
    s(x0, 8, Z(110), x1, 38, Z(107.4))
    s(x0, 42, Z(103), x1, 44.4, Z(21))
    s(3.4, 8, Z(28.5), 35.6, 17, Z(17))
    s(3.4, 8, Z(72), 13, 21.5, Z(48))
    s(26.5, 8, Z(68), 35.6, 42, Z(54.5))
    s(3.4, 8, Z(107.4), 35.6, 17, Z(78))
    s(15.5, 4, Z(15), 23.5, 9, Z(2.5))
    s(37.6, 8, Z(40.4), 47.4, 39, Z(38.8))
    s(39, 0, Z(52), 47, 3.6, Z(42))


def _caisse_caravane(m, x0, x1):
    ax = (2, Z(14), Z(110), 1, 7, 44.2)
    Q = [(PROFIL[i], PROFIL[i + 1], PROFIL[-2 - i], PROFIL[-1 - i]) for i in range(4)] + [(PROFIL[4], PROFIL[5], PROFIL[5], PROFIL[6])]
    if m.niveau == 2:
        Q = [(PROFIL[0], PROFIL[3], PROFIL[7], PROFIL[10]), (PROFIL[3], PROFIL[4], PROFIL[6], PROFIL[7])]
    for x, s, img in ((x1, 1, FLANC_D), (x0, -1, FLANC_G)):
        for a, b, c, d in Q:
            q = [(x, a[1], Z(a[0])), (x, d[1], Z(d[0])), (x, c[1], Z(c[0])), (x, b[1], Z(b[0]))]
            m.pan(q if s > 0 else [q[1], q[0], q[3], q[2]], img, ax)
    if m.niveau:                                                      # de loin, l'intérieur est un fond sombre
        for x, s in ((x1 - 1.2, 1), (x0 + 1.2, -1)):
            q = [(x, 8, Z(18)), (x, 8, Z(107)), (x, 40, Z(105)), (x, 40, Z(20))]
            m.q(q if s > 0 else [q[1], q[0], q[3], q[2]], NOIR, (1.7, 1.5, 1.2))
    toit = (0.50, 0.485, 0.42)
    P2 = PROFIL if m.niveau < 2 else [PROFIL[i] for i in (0, 3, 4, 6, 7, 10)]
    for a, b in zip(P2, P2[1:]):                                      # avant, toit, arrière
        q = [(x0, a[1], Z(a[0])), (x1, a[1], Z(a[0])), (x1, b[1], Z(b[0])), (x0, b[1], Z(b[0]))]
        dehors = (0, b[0] - a[0], b[1] - a[1])
        if max(a[1], b[1]) <= 37.6:
            img, sym = (FACE_AV, 1) if a[0] < 60 else (FACE_AR, -1)
            uv = [img.abs((p[0] - x0) / 35 if sym > 0 else 1 - (p[0] - x0) / 35, 1 - (p[1] - 7) / 37) for p in q]
            vers(m, q, dehors, img, uv=uv)
        else:
            vers(m, q, dehors, TOLE_USEE, toit)
    m.q([(x0, 7, Z(108.2)), (x1, 7, Z(108.2)), (x1, 7, Z(16)), (x0, 7, Z(16))], NOIR, (1.3, 1.3, 1.3))
    ch = (0.30, 0.30, 0.29)
    # timon : deux longerons en pointe, tête d'attelage, roue jockey, bouteille de gaz
    for s in (1, -1):
        m.tube([(19.5 + s * 11, 6.4, Z(18)), (19.5 + s * 0.8, 6.0, Z(5.0))], 0.95, TOLE_USEE, 4, teinte=ch)
    m.b(18.0, 5.0, Z(6.2), 21.0, 7.6, Z(1.6), TOLE_USEE, teinte=(0.36, 0.35, 0.33))
    if not m.niveau:
        m.tube([(23.4, 10.6, Z(6.4)), (23.4, 1.8, Z(6.4))], 0.7, TOLE_USEE, 4, teinte=(0.44, 0.44, 0.42))
        m.b(22.7, 0.9, Z(8.0), 24.1, 3.9, Z(5.0), NOIR, sauf="b", teinte=(1.2, 1.2, 1.2))
        m.b(12.4, 6.2, Z(15.4), 26.6, 7.0, Z(9.0), TOLE_USEE, teinte=ch)
        m.cyl(17.0, 7.0, Z(12.0), 2.9, 14.6, 8, TOLE_USEE, teinte=(0.18, 0.30, 0.40), dessus=False)
        m.cyl(17.0, 14.6, Z(12.0), 2.9, 16.2, 8, TOLE_USEE, r2=1.2, teinte=(0.18, 0.30, 0.40))
    # porte ouverte vers l'avant, une charnière arrachée
    with m.t(37.1, 8.0, Z(41.2), ry=-9):
        with m.t(rz=-1.5):
            q = [(0.2, 0.6, 0.5), (9.9, 0.6, 0.5), (9.9, 32.2, 0.5), (0.2, 32.2, 0.5)]
            m.q(q, PORTE, uv=[PORTE.abs(0, 1), PORTE.abs(1, 1), PORTE.abs(1, 0), PORTE.abs(0, 0)])
            m.q([(x, y, -0.4) for x, y, _ in (q[1], q[0], q[3], q[2])], PORTE, (0.74, 0.66, 0.54), uv=[PORTE.abs(1, 1), PORTE.abs(0, 1), PORTE.abs(0, 0), PORTE.abs(1, 0)])
            if not m.niveau:
                m.b(0.2, 0.6, -0.4, 9.9, 32.2, 0.5, TOLE, sauf="fa", teinte=(0.46, 0.45, 0.41))
    if m.niveau:
        return
    _dedans_caravane(m, x0 + 1.0, x1 - 1.0)


HAUT = ((16.8, 27.0), (21.6, 37.0), (28.4, 42.0), (96.6, 42.0), (103.0, 37.0), (107.4, 27.0))                      # plafond et bouts, vus du dedans


def _mur_perce(m, x, s, y0, trous, teinte):
    """Cloison percée de fenêtres et de la porte, vue du dedans (s : côté vers lequel elle regarde) ; le haut suit l'arrondi de la caisse."""
    h = lambda d: float(np.interp(d, [p[0] for p in HAUT], [p[1] for p in HAUT]))
    B = sorted({p[0] for p in HAUT} | {v for t in trous for v in t[:2]})
    for a, b in zip(B, B[1:]):
        t = [t for t in trous if t[0] <= a and b <= t[1]]
        L = [((y0, y0), (h(a), h(b)))] if not t else [((y0, y0), (t[0][2],) * 2), ((t[0][3],) * 2, (h(a), h(b)))]
        for (ya, yb), (Ya, Yb) in L:
            if max(Ya - ya, Yb - yb) > 0.3:
                q = [(x, ya, Z(a)), (x, yb, Z(b)), (x, max(Yb, yb), Z(b)), (x, max(Ya, ya), Z(a))]
                vers(m, q, (s, 0, 0), MUR, teinte, uv=[MUR.abs((16 - p[2] - 16.8) / 90.6, 1 - (p[1] - 8) / 34) for p in q], libre=True)


def _dedans_caravane(m, x0, x1):
    F = 8.0
    fen = [(23, 38, 26, 37.6), (76, 96, 26, 38)]
    t = (1.35, 1.35, 1.35)                                            # il fait clair dedans : les ombres sont adoucies
    _mur_perce(m, x1, -1, F, fen + [(41, 52, F, 40)], t)
    _mur_perce(m, x0, 1, F, fen + [(48, 62, 30, 39)], t)
    # vitres encore en place, vues du dedans : sales, éclairées par le jour
    v = (1.5, 1.5, 1.5)
    vers(m, [(x1 - 0.05, 26, Z(76)), (x1 - 0.05, 26, Z(96)), (x1 - 0.05, 38, Z(96)), (x1 - 0.05, 38, Z(76))], (-1, 0, 0), JOUR, v, uv=[JOUR.abs(a, b) for a, b in COIN4], libre=True)
    vers(m, [(x0 + 0.05, 26, Z(23)), (x0 + 0.05, 26, Z(38)), (x0 + 0.05, 37.6, Z(38)), (x0 + 0.05, 37.6, Z(23))], (1, 0, 0), JOUR, v, uv=[JOUR.abs(a, b) for a, b in COIN4], libre=True)
    # bouts et plafond
    for L, s in ((((17.0, F), (16.8, 27.0), (21.6, 37.0), (28.4, 42.0)), -1), (((107.4, F), (107.4, 27.0), (103.0, 37.0), (96.6, 42.0)), 1)):
        for (da, ya), (db, yb) in zip(L, L[1:]):
            vers(m, [(x0, ya, Z(da)), (x1, ya, Z(da)), (x1, yb, Z(db)), (x0, yb, Z(db))], (0, -0.3, s), STRATIFIE, FORMICA if yb < 40 else PLAFOND, libre=True)
        (da, ya), (db, yb) = L[1:3]                                   # grande vitre du bout, un rien devant la cloison
        e = 0.12 if s < 0 else -0.12
        vers(m, [(x0 + 3, ya + 0.6, Z(da + e)), (x1 - 3, ya + 0.6, Z(da + e)), (x1 - 3, yb - 0.6, Z(db + e)), (x0 + 3, yb - 0.6, Z(db + e))], (0, 0, s), JOUR, v,
             uv=[JOUR.abs(a, b) for a, b in COIN4], libre=True)
    vers(m, [(x0, 42, Z(28.4)), (x1, 42, Z(28.4)), (x1, 42, Z(96.6)), (x0, 42, Z(96.6))], (0, -1, 0), STRATIFIE, PLAFOND, libre=True)
    vers(m, [(x0, F, Z(16.6)), (x1, F, Z(16.6)), (x1, F, Z(107.6)), (x0, F, Z(107.6))], (0, 1, 0), STRATIFIE, (0.60, 0.47, 0.34), libre=True)
    # banquette avant : coffre, assise, dossier déchiré
    o = (0.60, 0.34, 0.15)
    vers(m, [(x0, F, Z(28)), (x1, F, Z(28)), (x1, 14.4, Z(28)), (x0, 14.4, Z(28))], (0, 0, -1), CUISINE, uv=[CUISINE.abs(a, 1 - (1 - b) * 0.70) for a, b in COIN4], libre=True)
    m.coussin(x0 + 0.3, 14.4, Z(28.6), 18.8, 17.4, Z(17.2), TISSU, r=0.9, teinte=o, sauf="bfg")
    with m.t(27.2, 14.4, Z(23.2), ry=9, rz=3):
        m.coussin(-7.8, 0, -5.6, 7.8, 3.0, 5.6, TISSU, r=0.9, teinte=o, sauf="b")
    with m.t(0, 17.4, Z(17.6), rx=-9):
        m.coussin(x0 + 0.6, 0, -2.0, 17.6, 8.6, 0.0, TISSU, r=0.8, teinte=o, sauf="bf")
    # table repliable tombée contre la banquette
    with m.t(24.5, F, Z(40.0), rx=38, ry=-6):
        m.b(-8.4, 0, -0.5, 8.4, 13.6, 0.5, STRATIFIE, teinte=(0.72, 0.68, 0.58))
    # kitchenette à gauche, placard haut dont une porte pend
    m.b(x0, F, Z(72), 13.0, 21.0, Z(48), STRATIFIE, sauf="bghd", teinte=(0.50, 0.40, 0.28))
    vers(m, [(13.0, F, Z(48)), (13.0, F, Z(72)), (13.0, 21.0, Z(72)), (13.0, 21.0, Z(48))], (1, 0, 0), CUISINE, uv=[CUISINE.abs(0, 1), CUISINE.abs(1, 1), CUISINE.abs(1, 0), CUISINE.abs(0, 0)])
    vers(m, [(13.4, 21.4, Z(48)), (13.4, 21.4, Z(72)), (x0, 21.4, Z(72)), (x0, 21.4, Z(48))], (0, 1, 0), EVIER, uv=[EVIER.abs(0, 1), EVIER.abs(1, 1), EVIER.abs(1, 0), EVIER.abs(0, 0)])
    vers(m, [(13.4, 20.8, Z(48)), (13.4, 20.8, Z(72)), (13.4, 21.4, Z(72)), (13.4, 21.4, Z(48))], (1, 0, 0), TOLE, (0.55, 0.54, 0.50))
    m.tube([(5.4, 21.4, Z(53.4)), (5.4, 25.0, Z(53.4)), (8.0, 25.4, Z(53.4))], 0.35, TOLE, 4, teinte=(0.72, 0.73, 0.73))
    m.b(x0, 32.4, Z(75), 10.4, 41.9, Z(63), STRATIFIE, sauf="gh", teinte=(0.68, 0.53, 0.36))
    vers(m, [(10.45, 33.0, Z(63.6)), (10.45, 33.0, Z(68.8)), (10.45, 41.2, Z(68.8)), (10.45, 41.2, Z(63.6))], (1, 0, 0), NOIR, (1.2, 1.1, 1.0))
    with m.t(10.5, 33.0, Z(68.9), ry=62):
        m.q([(0, 0, 0), (5.2, -1.0, 0), (5.2, 7.2, 0), (0, 8.2, 0)], PLACARD, uv=[PLACARD.abs(a, b * 0.6) for a, b in COIN4], double=True, libre=True)
    vers(m, [(10.45, 33.0, Z(69.4)), (10.45, 33.0, Z(74.6)), (10.45, 41.2, Z(74.6)), (10.45, 41.2, Z(69.4))], (1, 0, 0), PLACARD, uv=[PLACARD.abs(a, b * 0.6) for a, b in COIN4], libre=True)
    # penderie à droite de la porte, entrouverte, un vêtement au crochet
    m.b(26.6, F, Z(68), x1, 41.9, Z(54.6), STRATIFIE, sauf="bhdg", teinte=(0.72, 0.56, 0.38))
    vers(m, [(26.6, F, Z(54.6)), (26.6, F, Z(68)), (26.6, 41.9, Z(68)), (26.6, 41.9, Z(54.6))], (-1, 0, 0), NOIR, (1.3, 1.2, 1.1))
    vers(m, [(26.4, F + 0.6, Z(61.6)), (26.4, F + 0.6, Z(68)), (26.4, 41.2, Z(68)), (26.4, 41.2, Z(61.6))], (-1, 0, 0), PLACARD, uv=[PLACARD.abs(a, b) for a, b in COIN4], libre=True)
    with m.t(26.4, F + 0.6, Z(54.8), ry=-128):
        m.q([(0, 0, 0), (6.4, 0, 0), (6.4, 32.6, 0), (0, 32.6, 0)], PLACARD, uv=[PLACARD.abs(1 - a, b) for a, b in COIN4], double=True, libre=True)
    # lit défait au fond
    vers(m, [(x0, F, Z(78)), (x1, F, Z(78)), (x1, 13.6, Z(78)), (x0, 13.6, Z(78))], (0, 0, 1), CUISINE, uv=[CUISINE.abs(a, 1 - (1 - b) * 0.70) for a, b in COIN4], libre=True)
    m.coussin(x0 + 0.2, 13.6, Z(107.2), x1 - 0.2, 17.2, Z(77.6), DRAP, r=1.0, teinte=(0.74, 0.70, 0.60), sauf="bgda")
    with m.t(24.0, 17.2, Z(88), ry=12):
        m.coussin(-10.4, 0, -8.8, 10.0, 1.8, 9.4, TISSU, r=1.6, teinte=(0.225, 0.300, 0.265), sauf="b")
        m.q([(-10.4, -4.8, 10.4), (6.0, -7.4, 10.8), (10.0, 0.4, 9.4), (-10.4, 0.4, 9.4)], TISSU, (0.225, 0.300, 0.265), double=True, libre=True)
    with m.t(12.4, 17.2, Z(102), ry=-10, rx=6):
        m.coussin(-6.0, 0, -3.4, 6.0, 2.8, 3.4, DRAP, r=1.3, teinte=(0.80, 0.77, 0.68), sauf="b")
    # rideaux en loques, papiers et boîte au sol
    r = (0.78, 0.53, 0.24)
    for x, s, a, b, y in ((x1 - 0.5, -1, 32.0, 38.6, 26.0), (x0 + 0.5, 1, 89.4, 96.4, 25.0), (x0 + 0.5, 1, 75.6, 80.0, 29.0), (x0 + 0.5, 1, 33.4, 38.4, 24.6)):
        vers(m, [(x + s * 0.9, y, Z(a)), (x + s * 0.4, y + 1.6, Z(b)), (x, 39.4, Z(b)), (x, 39.4, Z(a))], (s, 0, 0), DRAP, r, libre=True)
        vers(m, [(x + s * 0.88, y, Z(a)), (x + s * 0.38, y + 1.6, Z(b)), (x - s * 0.02, 39.4, Z(b)), (x - s * 0.02, 39.4, Z(a))], (-s, 0, 0), DRAP, (0.55, 0.37, 0.17), libre=True)
    for x, d, a in ((18.4, 50, 25), (21.2, 61, -40), (16.4, 71, 70)):
        with m.t(x, F + 0.15, Z(d), ry=a):
            m.q([(-2.2, 0, 3.0), (2.2, 0, 3.0), (2.2, 0, -3.0), (-2.2, 0, -3.0)], PAPIER, (0.82, 0.78, 0.68), libre=True)


# ==================================================================== charrette de foin
BOIS_C = (0.520, 0.430, 0.310)


@grand("charrette_foin", 3, 2, 5, son="bois")
def charrette_foin(m):
    """Charrette de ferme basculée sur ses brancards : deux grandes roues, ridelles, reste de foin, une fourche dessus."""
    m.finition = dict(portee=11.0, dur=0.6)
    R, ay, ad = 12.6, 12.4, 52.0
    for s in (1, -1):                                                 # roues : deux images percées, un bandage de fer
        x = 24 + s * 18.6
        n = (16, 10, 8)[m.niveau]
        c = [(ay + R * math.sin(2 * math.pi * (i + 0.5) / n), Z(ad) + R * math.cos(2 * math.pi * (i + 0.5) / n)) for i in range(n)]
        for xx, v in ((x + 1.0, 1), (x - 1.0, -1)):
            q = [(xx, ay - R, Z(ad) + R), (xx, ay - R, Z(ad) - R), (xx, ay + R, Z(ad) - R), (xx, ay + R, Z(ad) + R)]
            m.q(q if v > 0 else [q[1], q[0], q[3], q[2]], ROUE_BOIS)
        if m.niveau < 2:
            for (ya, za), (yb, zb) in zip(c, c[1:] + c[:1]):
                q = [(x + 1.0, ya, za), (x - 1.0, ya, za), (x - 1.0, yb, zb), (x + 1.0, yb, zb)]
                vers(m, q, (0, ya + yb - 2 * ay, za + zb - 2 * Z(ad)), TOLE_USEE, (0.30, 0.235, 0.195))
        with m.t(x - s * 1.0, ay, Z(ad), rz=-s * 90):
            m.cyl(0, 0, 0, 2.3, 4.0, 7, BOIS_PEINT, r2=1.7, teinte=(0.36, 0.29, 0.21))
    with m.t(0, ay, Z(ad), rx=15.4):                                  # tout le reste penche vers l'avant ; repère : l'essieu
        m.b(8.0, -1.4, -1.4, 40.0, 1.4, 1.4, BOIS_PEINT, sauf="dg", teinte=(0.34, 0.27, 0.20))
        for x in (15.0, 33.0):                                        # longerons qui deviennent brancards
            m.b(x - 1.1, 1.4, -24.0, x + 1.1, 3.8, 24.0, BOIS_PEINT, sauf="f", teinte=BOIS_C)
            k = 1 if x > 24 else -1
            m.tube([(x, 2.6, 23.8), (x + k * 1.0, 2.0, 36.0), (x - k * 0.6, 1.6, 48.6)], [1.15, 1.0, 0.75], BOIS_PEINT, 4, teinte=BOIS_C, bouts=True)
        m.b(11.0, 3.8, -25.0, 37.0, 4.8, 25.0, BOIS_PEINT, teinte=(0.46, 0.38, 0.275))
        for s in (1, -1):                                             # ridelles évasées
            with m.t(24 + s * 12.6, 4.8, 0, rz=-s * 14):
                for z in (-23.0, -7.6, 7.6, 23.0):
                    m.b(-0.8, 0, z - 0.8, 0.8, 9.4, z + 0.8, BOIS_PEINT, sauf="b", teinte=BOIS_C)
                for y in (3.2, 7.4):
                    if s > 0 and y > 5:                               # une lisse cassée pend
                        with m.t(s * 1.62, y + 0.8, -23.6, rx=5.5):
                            m.b(-0.36, -0.8, 0, 0.36, 0.8, 34.0, BOIS_PEINT, teinte=BOIS_C, garde=m.niveau == 1, sauf="" if not m.niveau else "fa")
                        continue
                    m.b(s * 1.25 - 0.4, y, -24.6, s * 1.25 + 0.4, y + 1.7, 24.6, BOIS_PEINT, teinte=BOIS_C, garde=m.niveau == 1, sauf="" if not m.niveau else "fa")
        m.b(11.6, 4.8, 23.6, 36.4, 9.6, 24.8, BOIS_PEINT, teinte=(0.46, 0.38, 0.275))
        _tas_foin(m)
    touffe(m, 12.0, Z(33), 12, 9, 25)
    touffe(m, 39.0, Z(70), 13, 10, -20)
    touffe(m, 24.0, Z(73), 12, 9, 70)
    for x, d, a in ((40.5, 30, 20), (9.0, 73, -30)):                  # foin tombé
        with m.t(x, 0.3, Z(d), ry=a):
            m.q([(-5.0, 0, 4.4), (5.0, 0, 4.4), (5.0, 0, -4.4), (-5.0, 0, -4.4)], PAILLE, uv=[PAILLE.abs(0, 1), PAILLE.abs(0.6, 1), PAILLE.abs(0.6, 0), PAILLE.abs(0, 0)], libre=True)
    for s in (1, -1):
        c = 24 + s * 18.6
        m.solide(c - 1.4, 0, Z(64), c + 1.4, 24.6, Z(40))
    m.solide(11, 7, Z(50), 37, 17.6, Z(28))
    m.solide(11, 12, Z(76), 37, 24.0, Z(50))
    for x in (15.0, 33.0):
        m.solide(x - 1.5, 0, Z(28), x + 1.5, 8, Z(4))


def _tas_foin(m):
    """Reste de foin dans la caisse : nappe bosselée, brins qui retombent des bords, une fourche."""
    X, D = [12.0, 18.0, 25.0, 31.5, 36.0], [-23.4, -15.0, -5.0, 6.0, 15.0]
    H = [[5.6, 7.2, 7.8, 6.6, 5.4], [6.8, 11.6, 13.0, 10.4, 6.2], [7.4, 13.4, 14.8, 11.8, 6.6], [6.2, 9.8, 10.6, 8.2, 5.6], [4.9, 5.4, 5.8, 5.2, 4.9]]
    if m.niveau == 2:
        X, D, H = X[::2], D[::2], [r[::2] for r in H[::2]]
    for i in range(len(D) - 1):
        for j in range(len(X) - 1):
            q = [(X[j], H[i + 1][j], D[i + 1]), (X[j + 1], H[i + 1][j + 1], D[i + 1]), (X[j + 1], H[i][j + 1], D[i]), (X[j], H[i][j], D[i])]
            m.q(q, FOIN, uv=[FOIN.abs((x - 12) / 24.2, (24 - z) / 48 % 1.0) for x, _, z in q])
    if m.niveau:
        return
    for s in (1, -1):
        x = 24 + s * 12.4
        m.q([(x + s * 1.9, 2.4, 13.0), (x + s * 1.9, 2.4, -13.0), (x - s * 0.6, 8.6, -13.0), (x - s * 0.6, 8.6, 13.0)], PAILLE, uv=[PAILLE.abs(0, 1), PAILLE.abs(1, 1), PAILLE.abs(1, 0), PAILLE.abs(0, 0)], double=True, libre=True)
    m.q([(35.5, 1.6, -25.6), (12.5, 1.6, -25.6), (12.5, 6.6, -23.2), (35.5, 6.6, -23.2)], PAILLE, uv=[PAILLE.abs(0, 1), PAILLE.abs(1, 1), PAILLE.abs(1, 0), PAILLE.abs(0, 0)], double=True, libre=True)
    m.tube([(20.6, 11.2, 13.4), (28.6, 14.4, -20.4)], 0.55, BOIS_PEINT, 4, teinte=(0.72, 0.58, 0.40), bouts=True)       # fourche posée sur le tas


# ==================================================================== tracteur
FER_T = (0.265, 0.205, 0.165)


@grand("tracteur_rouille", 3, 3, 5)
def tracteur_rouille(m):
    """Vieux tracteur mangé par la rouille : capot, moteur à nu, siège de tôle, pot d'échappement, un pneu avant à plat, herbes dans les roues."""
    m.finition = dict(portee=11.0, dur=0.58)
    ar, av, cx = 58.0, 14.0, 24.0
    for s in (1, -1):
        roue(m, cx + s * 17.2, 13.8 - (0.9 if s < 0 else 0.2), Z(ar), 14.0, 7.4, s, FLANC_TRACTEUR, n=14, face=True)
        roue(m, cx + s * 12.6, 6.6 - (1.6 if s > 0 else 0.2), Z(av), 6.8, 4.0, s, FLANC_TRACTEUR, n=10, braque=-14, face=True)
    r, f = ROUGE_T, FER_T
    t = tuple(v * 1.45 for v in r)
    with m.t(rz=-0.9, pivot=(24, 8, Z(36))):
        m.b(13.6, 5.6, Z(15.4), 34.4, 8.2, Z(12.6), TOLE_USEE, sauf="dg", teinte=f)
        with m.t(34.2, 13.6, Z(ar), rz=90):
            m.cyl(0, 0, 0, 3.3, 20.4, 8, TOLE_USEE, dessus=False, teinte=f)
        m.b(17.6, 9.4, Z(67), 30.4, 20.4, Z(37), TOLE_USEE, teinte=(0.30, 0.215, 0.165))
        # moteur à nu
        for x, s in ((29.4, 1), (18.6, -1)):
            vers(m, [(x, 9.0, Z(10)), (x, 9.0, Z(37)), (x, 21.2, Z(37)), (x, 21.2, Z(10))], (s, 0, 0), MOTEUR, uv=[MOTEUR.abs(a, b) for a, b in ((0, 1), (1, 1), (1, 0), (0, 0))])
        m.b(18.6, 9.0, Z(37), 29.4, 21.2, Z(10), NOIR, sauf="dgfa", teinte=(1.4, 1.2, 1.0))
        # capot arrondi, calandre
        C = [(17.2, 21.0), (17.2, 28.4), (19.8, 31.0), (28.2, 31.0), (30.8, 28.4), (30.8, 21.0)]
        a, b = Z(8.0), Z(42.0)
        ax = (2, a, b, 1, 21.0, 31.0)
        m.pan([(C[5][0], 21.0, a), (C[5][0], 21.0, b), (C[4][0], 28.4, b), (C[4][0], 28.4, a)], CAPOT, ax)
        m.pan([(C[0][0], 21.0, b), (C[0][0], 21.0, a), (C[1][0], 28.4, a), (C[1][0], 28.4, b)], CAPOT, ax)
        for i in (1, 2, 3):
            (xa, ya), (xb, yb) = C[i], C[i + 1]
            m.q([(xa, ya, a), (xb, yb, a), (xb, yb, b), (xa, ya, b)], TOLE_USEE, t)
        for z, s in ((a, 1), (b, -1)):
            if s > 0:
                ax = (0, 17.2, 30.8, 1, 12.0, 31.0)
                q = [(17.2, 12.0, z), (30.8, 12.0, z), (30.8, 28.4, z), (17.2, 28.4, z)]
                m.pan(q, CALANDRE, ax)
                m.pan([(17.2, 28.4, z), (30.8, 28.4, z), (28.2, 31.0, z), (19.8, 31.0, z)], CALANDRE, ax)
            else:
                m.q([(30.8, 20.4, z), (17.2, 20.4, z), (17.2, 28.4, z), (30.8, 28.4, z)], TOLE_USEE, f)
                m.q([(30.8, 28.4, z), (17.2, 28.4, z), (19.8, 31.0, z), (28.2, 31.0, z)], TOLE_USEE, f)
        for x, s in ((17.2, -1), (30.8, 1)):                          # joues sous le capot, à l'avant
            vers(m, [(x, 12.0, a), (x, 12.0, Z(12.6)), (x, 21.0, Z(12.6)), (x, 21.0, a)], (s, 0, 0), TOLE_USEE, t)
        # échappement, filtre à air, phares (un seul reste)
        m.tube([(20.6, 30.4, Z(23)), (20.6, 44.0, Z(23)), (20.6, 46.2, Z(24.6))], 0.95, TOLE_USEE, 6, teinte=(0.24, 0.165, 0.125), bouts=True)
        m.cyl(27.6, 30.6, Z(29), 1.3, 35.0, 6, TOLE_USEE, teinte=f)
        m.cyl(27.6, 35.0, Z(29), 2.1, 36.8, 6, TOLE_USEE, teinte=f, dessous=True)
        with m.t(33.4, 25.0, Z(11.6), rx=90):
            m.cyl(0, -1.6, 0, 1.3, 1.8, 8, TOLE_USEE, r2=2.3, teinte=f, dessus=VERRE)
        m.tube([(30.6, 23.4, Z(12)), (33.4, 23.4, Z(12))], 0.45, TOLE_USEE, 3, teinte=f)
        m.tube([(17.4, 23.4, Z(12)), (14.4, 22.6, Z(12))], 0.45, TOLE_USEE, 3, teinte=f)
        # poste de conduite : plancher, volant, leviers, siège sur son ressort
        m.b(15.4, 14.6, Z(56), 32.6, 15.6, Z(42.4), TOLE_USEE, teinte=f)
        m.tube([(24, 27.0, Z(41.6)), (24, 33.6, Z(48.4))], 0.7, TOLE_USEE, 4, teinte=f)
        with m.t(24, 34.0, Z(48.8), rx=-46):
            m.q([(-4.2, -4.2, 0), (4.2, -4.2, 0), (4.2, 4.2, 0), (-4.2, 4.2, 0)], VOLANT, double=True, libre=True)
        for x, l in ((19.6, 7.0), (28.4, 5.4)):
            m.tube([(x, 20.4, Z(47)), (x + (x - 24) * 0.12, 20.4 + l, Z(49.4))], 0.35, TOLE_USEE, 3, teinte=f)
        m.tube([(24, 20.2, Z(66)), (24, 21.4, Z(56.6)), (24, 25.0, Z(62.0))], 0.75, TOLE_USEE, 4, teinte=f)
        S = [(-5.4, 26.4, 3.6), (0, 25.0, 5.0), (5.4, 26.4, 3.6)]
        for (xa, ya, za), (xb, yb, zb) in zip(S, S[1:]):              # siège en tôle galbée
            m.q([(24 + xa, ya, Z(62) + za), (24 + xb, yb, Z(62) + zb), (24 + xb, yb + 0.4, Z(62) - 4.0), (24 + xa, ya + 0.4, Z(62) - 4.0)], TOLE_USEE, (0.42, 0.33, 0.20), double=True)
            m.q([(24 + xa, ya + 0.4, Z(62) - 4.0), (24 + xb, yb + 0.4, Z(62) - 4.0), (24 + xb * 0.9, 31.0 - abs(xb) * 0.15, Z(62) - 6.2), (24 + xa * 0.9, 31.0 - abs(xa) * 0.15, Z(62) - 6.2)], TOLE_USEE, (0.42, 0.33, 0.20), double=True)
        # garde-boue des grandes roues
        A = [math.radians(v) for v in ((158, 122, 88, 54, 22) if not m.niveau else (150, 88, 26))]
        for s in (1, -1):
            xi, xe = cx + s * 12.0, cx + s * 21.4
            G = [(13.8 + 15.8 * math.sin(v), Z(ar) - 15.8 * math.cos(v)) for v in A]
            for (ya, za), (yb, zb) in zip(G, G[1:]):
                q = [(xi, ya, za), (xe, ya, za), (xe, yb, zb), (xi, yb, zb)]
                vers(m, q, (0, ya + yb - 27.6, za + zb - 2 * Z(ar)), TOLE_USEE, t)
                q = [(x, y - (y - 13.8) * 0.03, z - (z - Z(ar)) * 0.03) for x, y, z in q]
                vers(m, q, (0, 27.6 - ya - yb, 2 * Z(ar) - za - zb), TOLE_USEE, tuple(v * 0.55 for v in t))
                vers(m, [(xi, ya, za), (xi, yb, zb), (xi, 13.8 + (yb - 13.8) * 0.55, Z(ar) + (zb - Z(ar)) * 0.55), (xi, 13.8 + (ya - 13.8) * 0.55, Z(ar) + (za - Z(ar)) * 0.55)], (-s, 0, 0), TOLE_USEE, t)
        # attelage
        m.b(22.8, 7.4, Z(77), 25.2, 8.8, Z(66), TOLE_USEE, teinte=f)
        for s in (1, -1):
            m.tube([(24 + s * 5.4, 11.4, Z(66)), (24 + s * 6.4, 8.0, Z(76.4))], 0.6, TOLE_USEE, 4, teinte=f, bouts=True)
    for x, d, a, h in ((9.5, 42, 10, 12), (38.5, 41, -30, 11), (24.0, 30, 60, 10), (10.0, 72.5, 40, 12), (37.0, 73, 0, 11), (22.0, 9, 20, 9)):
        touffe(m, x, Z(d), 13, h, a)
    for s in (1, -1):
        c = cx + s * 17.2
        m.solide(c - 3.8, 0, Z(71), c + 3.8, 27.5, Z(45))
        c = cx + s * 12.6
        m.solide(c - 2.0, 0, Z(20), c + 2.0, 13, Z(8))
    m.solide(17, 9, Z(42), 31, 31, Z(8))
    m.solide(17, 9, Z(67), 31, 20.4, Z(42))
    m.solide(19, 20, Z(69), 29, 27, Z(58))


# ==================================================================== voile de parachute
VOILE = [("_ag", (0, 0, 0), (4, 4, 4), None), ("_ad", (4, 0, 0), (4, 4, 4), None), ("_fg", (0, 0, 4), (4, 4, 4), None), ("_fd", (4, 0, 4), (4, 4, 4), None)]


@grand("voile_parachute", 8, 4, 8, objets=VOILE, son="laine", traverse=True)
def voile_parachute(m):
    """Voile de parachute kaki et claire, retombée au sol : un bord accroché à un arbre mort, plis profonds, fuseau déchiré, suspentes jusqu'au harnais."""
    m.finition = dict(portee=14.0, dur=0.55, regard=30.0)
    n = (18, 18, 9)[m.niveau]
    K = [0.0, 0.24, 0.48, 0.74, 1.0] if not m.niveau else [0.0, 0.48, 0.74, 1.0]
    cx, cz, clair = 63.0, -43.0, (1, 2, 6, 7, 12, 15)                 # fuseaux clairs ; les autres sont kaki
    qx, qy, qz = 47.0, 58.0, -84.0                                    # l'accroc : le bout de l'arbre

    def point(i, k):
        i = i * 18 // n % 18
        a = 2 * math.pi * (i + 0.22 * math.sin(i * 2.7 + 1)) / 18 + 0.05
        R = (50.0 + 6.0 * math.sin(a * 2 + 2.4) + 4.0 * math.sin(a * 5 + 1)) * (0.96 if m.niveau else 1.0)      # de loin, elle doit tenir dans les cases de près
        x, z = cx + math.cos(a) * R * k, cz - math.sin(a) * R * k
        if i == 6 and abs(k - 0.74) < 0.01:                           # ce point-là est accroché
            return qx, qy, qz
        y = 13.0 * (1 - k * k) * (0.80 + 0.35 * math.sin(a * 2 + 4.0)) + 0.5       # la toile garde un peu d'air
        y += (2.6 if i % 2 else -2.0) * math.sin(math.pi * k)         # plis
        b = math.hypot(x - qx, z - qz)
        y += (qy - 1.0) * math.exp(-(b / 17.5) ** 0.92)                # elle monte vers l'arbre en se resserrant
        t = 0.30 * math.exp(-b / 26.0)
        x, z = x + (qx - x) * t, z + (qz - z) * t
        if k == 1.0 and b > 34:
            y = 0.45 + (4.2 if i % 5 == 3 else 0.0)                    # bord posé au sol, retroussé par endroits
        return min(127.4, max(0.6, x)), max(0.45, y), min(15.4, max(-111.4, z))
    for i in range(n):
        for j in range(len(K) - 1):
            a, b, c, d = point(i, K[j + 1]), point((i + 1) % n, K[j + 1]), point((i + 1) % n, K[j]), point(i, K[j])
            g = i * 18 // n
            img = TOILE_DECHIREE if g in (3, 13) and not m.niveau else TOILE_PARA
            t = (0.96, 0.93, 0.83) if g in clair else (0.47, 0.465, 0.315)
            uv = [img.abs(0, K[j + 1]), img.abs(1, K[j + 1]), img.abs(1, K[j]), img.abs(0, K[j])]
            v = np.cross(np.subtract(c, a), np.subtract(d, b))
            v = v if v[1] > 0 else -v
            vers(m, [a, b, c, d], v, img, t, uv=uv)
            if m.niveau < 2:
                vers(m, [a, b, c, d], -v, img, tuple(w * 0.62 for w in t), uv=uv, libre=True)
    # l'arbre mort qui la retient
    e = (0.95, 0.90, 0.84)
    m.tube([(40.2, 0.8, -90.9), (43, 20, -89), (46.0, 42, -85.4), (47.6, 63.2, -83.4)], [4.4, 3.4, 2.2, 0.6], ECORCE, 6, teinte=e)
    m.tube([(43.4, 26, -88.4), (30, 38, -93), (17, 42, -88), (9, 50, -91)], [2.2, 1.7, 1.1, 0.3], ECORCE, 5, teinte=e)
    m.tube([(45.6, 38, -86), (56, 47, -97), (66, 51, -103)], [1.6, 1.0, 0.25], ECORCE, 4, teinte=e)
    m.tube([(42, 13, -89.6), (34, 21, -82), (27, 24, -73)], [1.8, 1.2, 0.3], ECORCE, 4, teinte=e)
    h = (112.0, 3.9, 3.0)                                             # harnais au sol, suspentes détendues
    for i in (0, 1, 2, 14, 15, 16, 17) if not m.niveau else ():
        p = np.asarray(point(i, 1.0))
        q = (p + h) / 2 + (0, 0.6 + (i % 3) * 0.8, 0)
        for u, v in ((p, q), (q, np.asarray(h))):
            k = np.cross(v - u, (0, 1, 0))
            k = k / np.linalg.norm(k) * 0.28
            m.q([u - k, v - k, v + k, u + k], TISSU, (0.62, 0.60, 0.50), double=True, libre=True)
    with m.t(*h, ry=28):
        m.coussin(-5.4, -3.0, -3.8, 5.4, 1.6, 3.8, TISSU, r=1.6, teinte=(0.30, 0.31, 0.20))
        if not m.niveau:
            m.tube([(-4.4, 0.4, 3.9), (-8.0, -1.8, 7.0), (-3.0, -2.5, 9.0)], 0.5, TISSU, 4, teinte=(0.42, 0.41, 0.29))
            m.b(-1.4, 1.4, -4.0, 1.4, 1.9, 4.0, TISSU, sauf="b", teinte=(0.44, 0.43, 0.30))
    if m.niveau:
        m.couper(0, 64.0)                                             # chaque morceau dans son bloc
        m.couper(2, -48.0)
        m.faces = [f for f in m.faces if f.aire() > (50 if (np.abs(f.p[:, 2] + 48) < 0.01).any() else 26)]              # rognures de la coupe, invisibles à cette distance
    m.solide(37, 0, -94, 45.5, 22, -86)
    m.solide(42, 22, -90, 49.5, 60, -81)


campagne.ranger()
