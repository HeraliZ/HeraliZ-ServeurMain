"""Meubles des bureaux et de l'école (deuxième série)."""
import math

import numpy as np

from planches import (CARTON, CHENE, CHROME, DRAP, EMAIL, GALVA, INOX, NOIR, NOYER, P, PAPIER, PIN, PLAST, STRATIFIE, TOLE, TOLE_USEE, Planche, neutre, pave, photo,
                      rayures, relief, salir, teinter, xy)

LISTE = []


def meuble(*a, **k):
    def d(f):
        LISTE.append((f, a, k))
        return f
    return d


def _traits(h, w, lignes, coul, e, graine=0, force=1.0):
    """Calque de traits au feutre : lignes = [[(x, y), ...], ...] en 0..1 ; léger tremblement."""
    from PIL import Image, ImageDraw
    r = np.random.default_rng(graine)
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    for l in lignes:
        p = []
        for (x0, y0), (x1, y1) in zip(l, l[1:]):
            n = max(2, int(math.hypot((x1 - x0) * w, (y1 - y0) * h) / 14))
            p += [((x0 + (x1 - x0) * i / n) * w + r.normal(0, 0.6), (y0 + (y1 - y0) * i / n) * h + r.normal(0, 0.6)) for i in range(n)]
        p.append((l[-1][0] * w, l[-1][1] * h))
        d.line(p, fill=255, width=max(1, int(e * h)), joint="curve")
    return P.flouter(np.asarray(im, np.float32) / 255, 0.6) * force, coul


# ==================================================================== images
def _tableau_blanc(h, w):
    """Tableau blanc : traces mal effacées, plan d'un bâtiment, flèches, bâtons comptés par cinq. Aucun mot."""
    u, v = xy(h, w)
    a = P.plat(h, w, (0.90, 0.905, 0.895)) * (1 + (P.bruit(h, w, w / 3, 301, 3)[..., None] - 0.5) * 0.05)
    fant = P.lisse(0.52, 0.80, P.bruit(h, w, w / 16, 302, 3, 6, 1.2)) * 0.16                       # effacé à la main
    a = P.meler(a, (0.42, 0.48, 0.62), fant * (u > 0.44) * (v < 0.72))
    bleu, noir, rouge, vert = (0.10, 0.18, 0.46), (0.10, 0.10, 0.12), (0.66, 0.10, 0.08), (0.10, 0.38, 0.20)
    r = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    plan = [r(0.06, 0.16, 0.40, 0.84), [(0.06, 0.46), (0.17, 0.46)], [(0.22, 0.46), (0.40, 0.46)], [(0.22, 0.16), (0.22, 0.34)], [(0.30, 0.46), (0.30, 0.66)], [(0.30, 0.76), (0.30, 0.84)]]
    calques = [_traits(h, w, plan, noir, 0.013, 1), _traits(h, w, [[(0.12, 0.92), (0.12, 0.60), (0.20, 0.55), (0.20, 0.28), (0.13, 0.26)], [(0.155, 0.22), (0.12, 0.26), (0.155, 0.31)]], rouge, 0.016, 2),
               _traits(h, w, [[(0.335, 0.22), (0.385, 0.38)], [(0.385, 0.22), (0.335, 0.38)]], rouge, 0.018, 3),
               _traits(h, w, [[(0.47 + 0.20 * math.cos(t) * 0.36, 0.28 + 0.20 * math.sin(t)) for t in np.linspace(0, 6.6, 26)]], bleu, 0.012, 4, 0.9),
               _traits(h, w, [[(0.56, 0.28), (0.66, 0.28)], [(0.635, 0.23), (0.66, 0.28), (0.635, 0.33)], r(0.68, 0.17, 0.80, 0.39), [(0.74, 0.39), (0.74, 0.52)], [(0.72, 0.48), (0.74, 0.53), (0.76, 0.48)]], bleu, 0.012, 5, 0.9)]
    b = []
    for k in range(4):
        x = 0.49 + k * 0.085
        b += [[(x + i * 0.012, 0.64), (x + i * 0.012 + 0.003, 0.80)] for i in range(4)] + ([[(x - 0.010, 0.78), (x + 0.050, 0.66)]] if k < 3 else [])
    calques.append(_traits(h, w, b, vert, 0.013, 6))
    for m, c in calques:
        us = 0.55 + 0.45 * P.lisse(0.30, 0.50, P.bruit(h, w, w / 9, 307, 3))
        a = P.meler(a, c, m * us * 0.92)
    z = (u + v * 0.35) % 1.3
    return np.clip(salir(a, 308, 0.10) + 0.05 * np.exp(-((z - 0.70) / 0.05) ** 2)[..., None], 0, 1)


def _liege(h, w):
    n = P.bruit(h, w, w / 60, 311, 2)
    a = P.rampe(np.clip(0.58 + (n - 0.5) * 0.8 + P.grain(h, w, 312, 1.6) * 0.10, 0, 1), [(0, (0.34, 0.215, 0.120)), (0.5, (0.56, 0.395, 0.240)), (1, (0.74, 0.57, 0.37))])
    r = np.random.default_rng(313)
    u, v = xy(h, w)
    for _ in range(26):                                              # vieux trous de punaises
        a = a * (1 - 0.6 * np.exp(-(((u - r.random()) * w) ** 2 + ((v - r.random()) * h) ** 2) / 5.0))[..., None]
    return salir(a, 314, 0.10)


def _punaise(a, u, v, w, h, x, y, c):
    d = np.hypot((u - x) * w, (v - y) * h) / w
    a = a * (1 - 0.35 * np.exp(-((np.hypot((u - x - 0.03) * w, (v - y - 0.04) * h) / w) / 0.05) ** 2))[..., None]
    t = np.clip(1.15 - ((u - x) * w + (v - y) * h) / w * 9, 0.6, 1.5)
    return P.meler(a, np.clip(np.asarray(c) * t[..., None], 0, 1), P.plein(d - 0.048, 1.5 / w))


def _feuille_plan(h, w):
    """Plan annoté : pâtés de maisons, rivière, route, trois croix rouges et un chemin."""
    u, v = xy(h, w)
    a = P.plat(h, w, (0.80, 0.79, 0.70))
    riv = np.abs(v - 0.62 - 0.10 * np.sin(u * 5)) - 0.05
    a = P.meler(a, (0.56, 0.66, 0.70), P.plein(riv, 0.01))
    a = P.meler(a, (0.62, 0.68, 0.52), P.lisse(0.52, 0.56, P.bruit(h, w, w / 3, 321, 2)) * (riv > 0.02) * 0.9)
    for d in (np.abs(u - 0.38 - 0.08 * np.sin(v * 4)) - 0.016, np.abs(v - 0.30 - 0.12 * (u - 0.4)) - 0.014):
        a = P.meler(a, (0.93, 0.92, 0.88), P.plein(d, 0.008))
    r = np.random.default_rng(322)
    for _ in range(20):
        a = P.meler(a, (0.45, 0.40, 0.37), P.plein(P.d_rect(u, v, 0.12 + 0.7 * r.random(), 0.10 + 0.38 * r.random(), 0.05, 0.035), 0.006) * 0.9)
    for m, c in (_traits(h, w, [[(0.20 + x, 0.18 + y), (0.27 + x, 0.25 + y)] for x, y in ((0, 0), (0.40, 0.10), (0.26, 0.58))] + [[(0.27 + x, 0.18 + y), (0.20 + x, 0.25 + y)] for x, y in ((0, 0), (0.40, 0.10), (0.26, 0.58))],
                             (0.68, 0.08, 0.06), 0.022, 7), _traits(h, w, [[(0.24, 0.24), (0.36, 0.40), (0.50, 0.76)]], (0.68, 0.08, 0.06), 0.012, 8)):
        a = P.meler(a, c, m * 0.9)
    for p in (0.34, 0.67):                                           # plis
        a = a * (1 - 0.10 * np.exp(-((u - p) / 0.012) ** 2))[..., None]
    return _punaise(a, u, v, w, h, 0.5, 0.055, (0.62, 0.10, 0.08))


def _polaroid(h, w):
    u, v = xy(h, w)
    a = P.plat(h, w, (0.88, 0.87, 0.82))
    ciel = P.rampe(v, [(0, (0.50, 0.58, 0.62)), (0.5, (0.74, 0.72, 0.64)), (0.52, (0.27, 0.28, 0.21)), (1, (0.42, 0.40, 0.29))])
    bat = P.plein(P.d_rect(u, v, 0.62, 0.42, 0.42, 0.30), 0.02)
    b = P.meler(ciel, (0.40, 0.36, 0.32), bat)
    b = P.meler(b, (0.14, 0.15, 0.16), P.plein(np.maximum(np.abs((u * 9) % 1 - 0.5) - 0.22, np.abs((v * 9) % 1 - 0.5) - 0.24), 0.05) * bat)
    a = P.meler(a, b * 0.92 + 0.05, P.plein(P.d_rect(u, v, 0.5, 0.42, 0.82, 0.66), 0.01))
    return _punaise(a, u, v, w, h, 0.5, 0.055, (0.13, 0.30, 0.52))


def _ecran(casse):
    def f(h, w):
        """Grand écran éteint : cadre fin, dalle noire, reflet d'une fenêtre ; fendu : toile d'araignée et bandes mortes."""
        u, v = xy(h, w)
        k = w / h
        a = P.plat(h, w, (0.022, 0.025, 0.030)) + (0.030 * (1 - v))[..., None]
        z = u * k * 0.55 + v
        a = a + np.asarray((0.075, 0.090, 0.105)) * (P.lisse(0.52, 0.56, z) * (1 - P.lisse(0.80, 0.84, z)))[..., None] + np.asarray((0.045, 0.055, 0.065)) * (P.lisse(0.88, 0.90, z) * (1 - P.lisse(0.96, 0.98, z)))[..., None]
        a = a + (P.lisse(0.45, 0.9, P.bruit(h, w, w / 3, 331, 4)) * 0.035)[..., None]                   # poussière
        if casse:
            r = np.random.default_rng(332)
            cx, cy = 0.63, 0.43
            x, y = (u - cx) * k, v - cy
            for x0, l, c in ((0.80, 0.012, (0.30, 0.42, 0.36)), (0.845, 0.006, (0.46, 0.24, 0.42)), (0.24, 0.004, (0.35, 0.38, 0.45))):
                a = P.meler(a, c, (np.abs(u - x0) < l).astype(np.float32) * 0.55)
            from PIL import Image, ImageDraw
            im = Image.new("L", (w, h), 0)
            d = ImageDraw.Draw(im)
            ang = np.sort(r.random(15) * 2 * math.pi)
            pts = []
            for t in ang:
                l, p, tt = 0.0, [(cx * w, cy * h)], t
                while l < 1.6:
                    s = 0.06 + 0.10 * r.random()
                    l += s
                    tt += r.normal(0, 0.10)
                    p.append((p[-1][0] + math.cos(tt) * s * h, p[-1][1] + math.sin(tt) * s * h))
                pts.append(p)
                d.line(p, fill=int(150 + 100 * r.random()), width=max(1, int(h / 170)))
            for q in (1, 2, 4):
                for i in range(len(pts)):
                    if r.random() < 0.72:
                        d.line([pts[i][q], pts[(i + 1) % len(pts)][q]], fill=int(110 + 90 * r.random()), width=max(1, int(h / 230)))
            m = P.flouter(np.asarray(im, np.float32) / 255, 0.6)
            a = P.meler(a, (0.70, 0.76, 0.78), m * 0.85)
            a = a + 0.10 * np.exp(-(np.hypot(x, y) / 0.13) ** 2)[..., None]
            a = P.meler(a, (0.01, 0.01, 0.012), P.plein(np.hypot(x, y) - 0.030 * (1 + 0.5 * np.cos(5 * np.arctan2(y, x))), 0.01))
        d = np.minimum(np.minimum(u, 1 - u) * k, np.minimum(v, 1 - v))
        a = P.meler((0.060, 0.062, 0.066) + (0.05 * P.lisse(0.022, 0.0, d))[..., None], a, P.lisse(0.024, 0.030, d))
        return P.meler(a, (0.20, 0.21, 0.22), P.plein(P.d_rect(u * k, v, k / 2, 0.988, 0.10, 0.008), 0.004))
    return f


def _copieur(h, w):
    """Façade : deux bacs à papier, poignées creuses, repères."""
    a = salir(P.plat(h, w, (0.70, 0.70, 0.68)), 341, 0.10)
    for y, ht in ((0.05, 0.42), (0.52, 0.42)):
        a = pave(a, 0.03, y, 0.94, ht, teinte=(0.76, 0.76, 0.735), ombre=0.7, e=w * 0.012, r=0.006)
        a = pave(a, 0.34, y + ht * 0.14, 0.32, ht * 0.26, teinte=(0.20, 0.20, 0.21), ombre=0.7, e=w * 0.010, r=0.012, saillie=False)
        a = pave(a, 0.84, y + ht * 0.18, 0.09, ht * 0.30, teinte=(0.24, 0.36, 0.50), ombre=0.3, e=w * 0.004)
        a = pave(a, 0.865, y + ht * 0.25, 0.04, ht * 0.16, teinte=(0.86, 0.86, 0.84), ombre=0.0, e=w * 0.003)
    return salir(a, 342, 0.12, 0.10)


def _panneau_copieur(h, w):
    a = P.plat(h, w, (0.21, 0.215, 0.225))
    a = pave(a, 0.30, 0.16, 0.30, 0.68, teinte=(0.10, 0.155, 0.135), saillie=False, e=h * 0.06)
    a = pave(a, 0.33, 0.28, 0.17, 0.10, teinte=(0.17, 0.25, 0.21), ombre=0, e=1)
    for i in range(4):
        for j in range(3):
            a = pave(a, 0.655 + i * 0.045, 0.18 + j * 0.23, 0.030, 0.15, teinte=(0.62, 0.62, 0.60), e=h * 0.03, r=0.004)
    for x, c in ((0.05, (0.20, 0.42, 0.26)), (0.13, (0.52, 0.16, 0.13)), (0.21, (0.55, 0.55, 0.52))):
        a = pave(a, x, 0.36, 0.05, 0.30, teinte=c, e=h * 0.05, r=0.02)
    return a


def _fontaine(h, w):
    """Façade de fontaine : niche sombre, deux robinets, grille d'égouttage, porte."""
    u, v = xy(h, w)
    a = salir(P.plat(h, w, (0.80, 0.81, 0.80)), 351, 0.12)
    a = pave(a, 0.12, 0.05, 0.76, 0.34, teinte=(0.27, 0.28, 0.295), ombre=0.8, e=w * 0.05, r=0.05, saillie=False)
    for x, c in ((0.28, (0.60, 0.13, 0.11)), (0.56, (0.13, 0.28, 0.52))):
        a = pave(a, x, 0.095, 0.16, 0.050, teinte=c, e=w * 0.025, r=0.02)
        a = pave(a, x + 0.045, 0.145, 0.07, 0.050, teinte=(0.75, 0.76, 0.76), e=w * 0.02)
    a = pave(a, 0.20, 0.335, 0.60, 0.040, teinte=(0.52, 0.53, 0.54), e=w * 0.02)
    a = a * (1 - 0.5 * ((np.abs((u * 18) % 1 - 0.5) < 0.22) & (v > 0.342) & (v < 0.368) & (u > 0.23) & (u < 0.77)))[..., None]
    a = pave(a, 0.09, 0.46, 0.82, 0.48, teinte=(0.83, 0.84, 0.83), ombre=0.6, e=w * 0.022, r=0.02)
    a = pave(a, 0.78, 0.60, 0.05, 0.13, teinte=(0.45, 0.46, 0.47), e=w * 0.02, r=0.01)
    return salir(a, 352, 0.10, 0.22)


def _bonbonne(h, w):
    """Bonbonne : plastique bleuté, cannelures, reste d'eau trouble au fond (en haut de l'image : le fond de la bonbonne)."""
    u, v = xy(h, w)
    a = P.rampe(0.5 + 0.35 * np.cos(u * 2 * math.pi * 3 + 0.6) + 0.10 * (P.bruit(h, w, w / 6, 361, 3) - 0.5), [(0, (0.33, 0.47, 0.56)), (0.6, (0.50, 0.65, 0.72)), (1, (0.80, 0.89, 0.92))])
    eau = P.lisse(0.60, 0.62, v)
    a = P.meler(a, a * np.array((0.66, 0.76, 0.74)), eau)
    a = P.meler(a, (0.78, 0.86, 0.86), np.exp(-((v - 0.61) / 0.010) ** 2) * 0.8)
    for y in (0.20, 0.32, 0.44, 0.76, 0.88):
        a = a * (1 - 0.22 * np.exp(-((v - y) / 0.018) ** 2) + 0.16 * np.exp(-((v - y - 0.035) / 0.016) ** 2))[..., None]
    return np.clip(a, 0, 1)


def _porte_casier(h, w):
    """Porte de casier en tôle : ouïes, plaque du numéro, chants. Neutre : la teinte vient du modèle."""
    a = neutre(photo("Concrete030", h, w, 10, 60, 420), 0.80, 0.35)
    a = pave(a, 0.035, 0.008, 0.93, 0.984, a * 1.02, ombre=0.75, e=w * 0.030)
    for y0 in (0.075, 0.845):
        for i in range(5):
            a = pave(a, 0.24, y0 + i * 0.017, 0.52, 0.0065, teinte=(0.16, 0.165, 0.17), ombre=0.0, e=w * 0.02, saillie=False)
            y = y0 + i * 0.017
            u, v = xy(h, w)
            a = np.clip(a + (0.16 * np.exp(-((v - y - 0.0095) / 0.0022) ** 2) * (np.abs(u - 0.5) < 0.26))[..., None], 0, 1)
    a = pave(a, 0.34, 0.185, 0.32, 0.028, teinte=(0.90, 0.89, 0.84), ombre=0.5, e=w * 0.02)
    a = pave(a, 0.40, 0.192, 0.08, 0.014, teinte=(0.25, 0.25, 0.26), ombre=0, e=1)
    a = pave(a, 0.52, 0.192, 0.08, 0.014, teinte=(0.25, 0.25, 0.26), ombre=0, e=1)
    a = rayures(a, 371, 14, 0.10, 0.5)
    n = P.bruit(h, w, w / 5, 372, 5)
    m = P.lisse(0.800, 0.812, n) * (np.abs(xy(h, w)[1] - 0.5) > 0.12)
    a = P.meler(a, photo("Rust009", h, w, 0, 0, 300) * 0.8, m * 0.9)                                    # quelques éclats
    return salir(a, 373, 0.14, 0.12)


def _dedans_casier(h, w):
    """Fond de casier : tôle sombre, photo et papier collés."""
    a = P.plat(h, w, (0.50, 0.51, 0.51)) * (0.70 + 0.3 * P.bruit(h, w, w / 2, 381, 3))[..., None]
    a = pave(a, 0.16, 0.36, 0.46, 0.10, teinte=(0.74, 0.71, 0.60), ombre=0.4, e=w * 0.02)
    a = pave(a, 0.40, 0.44, 0.40, 0.085, teinte=(0.32, 0.42, 0.44), ombre=0.4, e=w * 0.02)
    a = pave(a, 0.44, 0.452, 0.32, 0.060, teinte=(0.62, 0.50, 0.34), ombre=0.0, e=w * 0.02)
    return salir(a, 382, 0.25, 0.2)


def _dessus_pupitre(h, w):
    """Dessus de table d'élève : hêtre clair verni, griffonnages au stylo, une tache d'encre, chants usés."""
    u, v = xy(h, w)
    k = w / h
    a = teinter(photo("Wood059", h, w, 80, 200, 700), (0.66, 0.525, 0.365))
    l = []
    r = np.random.default_rng(391)
    l.append([(0.12 + 0.05 * math.cos(t) * (1 + t * 0.04), 0.70 + 0.05 * k * math.sin(t) * (1 + t * 0.04)) for t in np.linspace(0, 20, 60)])      # spirale
    l.append([(0.70 + 0.045 * math.sin(t) ** 3, 0.26 - 0.055 * k * (math.cos(t) - 0.38 * math.cos(2 * t) - 0.15 * math.cos(3 * t))) for t in np.linspace(0, 6.3, 30)])      # coeur
    l += [[(0.82, 0.62), (0.90, 0.62)], [(0.82, 0.70), (0.90, 0.70)], [(0.845, 0.55), (0.845, 0.77)], [(0.875, 0.55), (0.875, 0.77)]]             # morpion
    l += [[(0.40 + 0.02 * i, 0.16 + 0.03 * r.random()), (0.41 + 0.02 * i, 0.21 + 0.03 * r.random())] for i in range(9)]
    m, _ = _traits(h, w, l, None, 0.008, 9)
    a = P.meler(a, (0.13, 0.17, 0.34), m * 0.62)
    a = P.meler(a, (0.10, 0.12, 0.22), P.plein(np.hypot((u - 0.30) * k, v - 0.36) - 0.028 * (1 + 0.35 * np.cos(np.arctan2(v - 0.36, u - 0.30) * 5)), 0.01) * 0.75)
    us = P.lisse(0.55, 0.8, P.bruit(h, w, w / 4, 392, 4)) * 0.20
    a = np.clip(a * (1 + us[..., None]), 0, 1)
    return relief(rayures(salir(a, 393, 0.12), 394, 22, 0.08, 0.3), w * 0.018, 0.06, 0.30)


def _lames(h, w):
    """Façade de comptoir : lames de noyer verticales, joints creux ; se raccorde de bloc en bloc."""
    u, v = xy(h, w)
    n = 8
    b = photo("Wood076", h, w, 300, 120, 900, tourne=True)
    i = np.floor(u * n)
    r = np.random.default_rng(401).random(n)[i.astype(int)]
    a = teinter(b, (0.330, 0.205, 0.125)) * (0.86 + 0.28 * r)[..., None]
    d = np.abs((u * n) % 1 - 0.5)
    a = a * (1 - 0.72 * P.lisse(0.43, 0.49, d))[..., None]
    a = np.clip(a + (0.07 * np.exp(-((((u * n) % 1) - 0.10) / 0.035) ** 2))[..., None], 0, 1)
    return salir(a, 402, 0.10, 0.18)


bureau = Planche("bureau", 512, 320)
BLANC_T = bureau("tableau_blanc", 176, 80, _tableau_blanc, fit=True, S=4)
LIEGE = bureau("liege", 96, 80, _liege, fit=True)
PLAN = bureau("plan", 48, 48, _feuille_plan, fit=True, S=4)
POLA = bureau("polaroid", 28, 32, _polaroid, fit=True, S=4)
ECRAN = bureau("ecran", 144, 80, _ecran(False), fit=True)
ECRAN_C = bureau("ecran_casse", 168, 94, _ecran(True), fit=True, S=4)
COPIEUR = bureau("copieur", 96, 56, _copieur, fit=True)
PANNEAU_COP = bureau("panneau_copieur", 80, 20, _panneau_copieur, fit=True)
FONTAINE = bureau("fontaine", 56, 112, _fontaine, fit=True)
BONBONNE = bureau("bonbonne", 80, 48, _bonbonne, fit=True)
CASIER = bureau("porte_casier", 44, 148, _porte_casier, fit=True, S=4)
CASIER_D = bureau("dedans_casier", 32, 112, _dedans_casier, fit=True)
PUPITRE = bureau("dessus_pupitre", 108, 80, _dessus_pupitre, fit=True, S=4)
LAMES = bureau("lames", 96, 72, _lames, fit=True)
bureau.ranger()

ALU, GRIS_F, GRIS_C = (0.92, 0.92, 0.92), (0.36, 0.37, 0.385), (0.80, 0.80, 0.78)


# ==================================================================== modèles
def _cadre(m, x0, y0, x1, y1, e, z, mat, teinte=None):
    m.b(x0, y0, 0.05, x1, y0 + e, z, mat, sauf="a", teinte=teinte)
    m.b(x0, y1 - e, 0.05, x1, y1, z, mat, sauf="a", teinte=teinte)
    m.b(x0, y0 + e, 0.05, x0 + e, y1 - e, z, mat, sauf="ahb", teinte=teinte)
    m.b(x1 - e, y0 + e, 0.05, x1, y1 - e, z, mat, sauf="ahb", teinte=teinte)


@meuble("tableau_blanc", 2, 1, 1, appui="mur", son="metal", boites=[(1.5, 1.5, 0, 30.5, 15.5, 1.2)], traverse=True)
def tableau_blanc(m):
    """Tableau blanc : traces mal effacées, un plan, des bâtons ; feutres et brosse sur la tablette, une feuille aimantée."""
    x0, x1, y0, y1 = 1.8, 30.2, 2.2, 15.2
    _cadre(m, x0, y0, x1, y1, 0.55, 0.9, INOX, ALU)
    m.q([(x0 + 0.5, y0 + 0.5, 0.55), (x1 - 0.5, y0 + 0.5, 0.55), (x1 - 0.5, y1 - 0.5, 0.55), (x0 + 0.5, y1 - 0.5, 0.55)], BLANC_T)
    m.b(9.5, 1.55, 0.05, 22.5, 1.95, 2.3, INOX, sauf="a", teinte=ALU)
    m.b(9.5, 1.95, 2.0, 22.5, 2.35, 2.3, INOX, sauf="b", teinte=ALU)
    for x, l, c in ((10.6, 2.6, (0.60, 0.12, 0.10)), (14.0, 2.6, (0.13, 0.20, 0.42))):
        m.b(x, 1.95, 1.05, x + l, 2.45, 1.55, PLAST, sauf="b", teinte=(0.9, 0.9, 0.88), d=(PLAST, c))
        m.b(x + l, 1.90, 1.0, x + l + 0.9, 2.5, 1.6, PLAST, sauf="bg", teinte=c)
    m.b(18.6, 1.95, 0.95, 21.2, 2.85, 1.9, PLAST, sauf="b", teinte=(0.24, 0.27, 0.33))
    with m.t(pivot=(27.2, 13.4, 0), rz=-5):
        m.q([(25.4, 9.0, 0.72), (28.9, 9.0, 0.78), (28.9, 13.8, 0.66), (25.4, 13.8, 0.66)], PAPIER)
        m.b(26.8, 13.1, 0.6, 27.5, 13.7, 1.0, PLAST, sauf="a", teinte=(0.62, 0.13, 0.11))


@meuble("tableau_liege", 1, 1, 1, appui="mur", boites=[(1.2, 2.5, 0, 14.8, 14.5, 1)], traverse=True)
def tableau_liege(m):
    """Tableau de liège : carte annotée, photo, notes qui rebiquent."""
    x0, x1, y0, y1 = 1.4, 14.6, 2.6, 14.0
    _cadre(m, x0, y0, x1, y1, 0.75, 0.95, PIN)
    m.q([(x0 + 0.7, y0 + 0.7, 0.45), (x1 - 0.7, y0 + 0.7, 0.45), (x1 - 0.7, y1 - 0.7, 0.45), (x0 + 0.7, y1 - 0.7, 0.45)], LIEGE)
    def note(tex, x, y, l, h, r, t=None, bas=0.35):
        with m.t(pivot=(x + l / 2, y + h, 0), rz=r):
            m.q([(x, y, 0.62 + bas), (x + l, y, 0.62 + bas * 0.5), (x + l, y + h, 0.60), (x, y + h, 0.60)], tex, t, double=False)
    note(PLAN, 2.7, 5.2, 5.6, 6.0, 2.5, bas=0.15)
    note(POLA, 9.4, 8.6, 3.3, 3.9, -6)
    note(PAPIER, 9.0, 4.0, 3.0, 3.8, 4, bas=0.55)
    note(PAPIER, 6.2, 10.4, 2.2, 1.9, -3, (0.96, 0.86, 0.50), 0.35)
    note(PAPIER, 12.0, 3.7, 1.7, 1.7, 9, (0.92, 0.62, 0.55), 0.30)


@meuble("ecran_mural", 2, 1, 1, appui="mur", son="metal", boites=[(1.5, 0.5, 0, 30.5, 16, 1.8)], traverse=True)
def ecran_mural(m):
    """Grand écran éteint, reflet d'une fenêtre, câble qui descend."""
    m.b(1.9, 0.9, 0.55, 30.1, 15.8, 1.7, PLAST, sauf="a", teinte=(0.10, 0.10, 0.11), f=ECRAN)
    m.b(8, 4, 0.05, 24, 12.5, 0.55, NOIR, sauf="af")
    m.tube([(25.5, 1.4, 0.35), (25.7, 0.0, 0.35)], 0.16, NOIR, n=4)


@meuble("ecran_mural_casse", 2, 1, 1, appui="mur", son="metal", boites=[(1.5, 0.2, 0, 30.5, 16, 2.4)], traverse=True)
def ecran_mural_casse(m):
    """Le même, dalle fendue, une fixation arrachée : il penche."""
    m.b(9, 5, 0.05, 23, 12, 0.5, INOX, sauf="af", teinte=(0.5, 0.5, 0.5))
    with m.t(pivot=(16, 8.3, 1.2), rz=-4.6, rx=3.0):
        m.b(2.4, 1.3, 0.75, 29.6, 15.4, 1.9, PLAST, teinte=(0.10, 0.10, 0.11), f=ECRAN_C, sauf="a")
        m.b(6, 3, 0.45, 26, 13, 0.75, NOIR, sauf="af")
    m.tube([(24.6, 3.4, 0.9), (26.2, 1.0, 0.7), (25.0, 0.1, 1.1)], 0.16, NOIR, n=4)


@meuble("photocopieur", 1, 1, 1, son="plastique", boites=[(0.8, 0, 1.4, 15.2, 13, 14.6), (1, 13, 1.6, 11.5, 15.4, 13)])
def photocopieur(m):
    """Photocopieur : bacs à papier, sortie avec trois feuilles, capot chargeur, pupitre incliné."""
    m.b(1.6, 0, 2.6, 14.4, 0.8, 13.4, NOIR, sauf="hb")
    m.b(1.0, 0.8, 2.0, 15.0, 8.6, 14.0, PLAST, sauf="hb", teinte=GRIS_C, f=COPIEUR)
    # sortie du papier : niche sombre entre les deux corps
    m.b(1.0, 8.6, 2.0, 15.0, 10.4, 5.0, PLAST, sauf="hb", teinte=GRIS_C, f=(NOIR, None))
    m.b(1.0, 8.6, 5.0, 2.2, 10.4, 14.0, PLAST, sauf="hba", teinte=GRIS_C)
    m.q([(2.2, 8.62, 14.0), (15.0, 8.62, 14.0), (15.0, 8.62, 5.0), (2.2, 8.62, 5.0)], PLAST, (0.30, 0.31, 0.32))
    for i, (r, dx) in enumerate(((3, 0), (-4, 0.5), (1, 0.2))):
        with m.t(pivot=(8.4, 9, 10), ry=r, y=i * 0.10):
            m.q([(4.6 + dx, 8.72, 13.9), (12.4 + dx, 8.72, 13.9), (12.4 + dx, 9.0, 5.4), (4.6 + dx, 9.0, 5.4)], PAPIER)
    m.b(0.9, 10.4, 1.8, 15.1, 12.5, 14.2, PLAST, teinte=(0.72, 0.72, 0.70))
    # capot et chargeur
    m.b(1.2, 12.5, 2.0, 11.4, 13.0, 13.4, PLAST, sauf="b", teinte=(0.30, 0.31, 0.33))
    m.b(1.2, 13.0, 2.0, 11.4, 15.2, 6.4, PLAST, sauf="b", teinte=GRIS_C)
    m.q([(1.8, 13.35, 12.6), (10.8, 13.35, 12.6), (10.8, 14.7, 6.4), (1.8, 14.7, 6.4)], PLAST, (0.62, 0.62, 0.60))
    m.b(3.0, 13.0, 6.4, 9.6, 13.3, 12.8, PLAST, sauf="ab", teinte=(0.62, 0.62, 0.60))
    # pupitre
    with m.t(pivot=(9, 12.4, 14.2), rx=28):
        m.b(3.2, 11.7, 14.0, 14.8, 12.5, 16.0, PLAST, teinte=(0.34, 0.35, 0.37), h=PANNEAU_COP, sauf="a")


@meuble("fontaine_eau", 1, 2, 1, son="plastique", boites=[(3.8, 0, 3.2, 12.2, 18, 12.4), (4, 18, 4, 12, 29, 12)])
def fontaine_eau(m):
    """Fontaine à eau : robinets chaud et froid, bonbonne presque vide, gobelet au sol."""
    m.b(4.2, 0, 3.8, 11.8, 0.8, 11.6, NOIR, sauf="hb")
    m.b(3.9, 0.8, 3.4, 12.1, 17.2, 12.0, PLAST, sauf="b", teinte=(0.97, 0.98, 0.97), f=FONTAINE)
    m.b(4.6, 10.6, 12.0, 11.4, 11.1, 13.2, PLAST, sauf="a", teinte=(0.62, 0.63, 0.64))
    for x, c in ((6.0, (0.62, 0.14, 0.12)), (8.7, (0.14, 0.30, 0.54))):
        m.b(x, 14.5, 12.0, x + 1.3, 15.2, 13.1, PLAST, sauf="a", teinte=c)
    c = lambda y, r: [(8 + r * math.cos(2 * math.pi * (i + 0.5) / 10), y, 7.7 - r * math.sin(2 * math.pi * (i + 0.5) / 10)) for i in range(10)]
    m.anneau(c(17.2, 3.4), c(18.0, 2.9), PLAST, teinte=(0.60, 0.62, 0.64))
    m.anneau(c(18.0, 1.7), c(19.6, 3.7), BONBONNE, v0=0.02, v1=0.2)
    m.anneau(c(19.6, 3.75), c(27.4, 3.75), BONBONNE, v0=0.0, v1=1.0)
    m.anneau(c(27.4, 3.75), c(28.2, 3.1), BONBONNE, v0=0.9, v1=1.0)
    m.disque(c(28.2, 3.1), PLAST, teinte=(0.52, 0.68, 0.76))
    m.cyl(12.9, 11.6, 5.6, 0.75, 16.6, 6, PLAST, teinte=(0.86, 0.88, 0.88), dessous=True)       # tube à gobelets
    with m.t(x=13.4, y=0.65, z=12.6, rx=90, rz=35):
        m.cyl(0, -0.9, 0, 0.45, 0.9, 6, PLAST, r2=0.65, dessus=(NOIR), dessous=True, teinte=(0.95, 0.95, 0.93))


def _boule(m, x, y, z, r, k):
    """Feuille chiffonnée : boule à facettes irrégulières, posée (rien dessous)."""
    g = np.random.default_rng(500 + k)
    an = [2 * math.pi * (i + 0.35 * g.random()) / 5 for i in range(5)]
    c = lambda y0, q, d: [(x + r * q * (0.80 + 0.35 * g.random()) * math.cos(t + d), y + r * (y0 + 0.24 * g.random()), z - r * q * (0.80 + 0.35 * g.random()) * math.sin(t + d)) for t in an]
    bas, haut, som = c(-0.90, 0.72, 0.0), c(0.10, 1.0, 0.5), (x + 0.2 * r, y + r * 0.95, z)
    for i in range(5):
        j = (i + 1) % 5
        t = 0.88 + 0.10 * g.random()
        m.q([bas[i], bas[j], haut[j], haut[i]], DRAP, (t, t * 0.985, t * 0.93))
        m.q([haut[i], haut[j], som, som], DRAP, (t, t * 0.985, t * 0.93))


@meuble("poubelle_bureau", 1, 1, 1, son="metal", boites=[(4, 0, 4, 12, 9, 12)])
def poubelle_bureau(m):
    """Corbeille en tôle pleine de papiers chiffonnés, deux à côté."""
    c = lambda y, r: [(8 + r * math.cos(2 * math.pi * (i + 0.5) / 10), y, 7.6 - r * math.sin(2 * math.pi * (i + 0.5) / 10)) for i in range(10)]
    K = (0.33, 0.36, 0.38)
    m.anneau(c(0, 2.9), c(8.4, 3.8), TOLE, teinte=K)
    m.anneau(c(8.0, 3.9), c(8.7, 3.95), TOLE, teinte=(0.42, 0.45, 0.47))
    m.anneau(c(8.7, 3.95), c(8.7, 3.6), TOLE, teinte=(0.42, 0.45, 0.47))
    m.anneau(c(5.4, 3.3), c(8.7, 3.6), TOLE, teinte=(0.24, 0.26, 0.28), dedans=True)
    m.disque(c(6.2, 3.45), PAPIER, teinte=(0.55, 0.54, 0.50))
    for k, (x, y, z, r) in enumerate(((6.6, 7.6, 6.4, 1.9), (9.5, 7.8, 7.4, 2.0), (7.3, 8.0, 9.3, 1.8), (13.2, 0.95, 11.8, 1.6), (2.6, 0.85, 10.2, 1.45))):
        _boule(m, x, y, z, r, k)


@meuble("comptoir_accueil", 1, 1, 1, boites=[(0, 0, 9.5, 16, 15.6, 16), (0, 9.8, 1, 16, 11.2, 9.5)])
def comptoir_accueil(m):
    """Comptoir d'accueil : façade de lames de noyer, tablette claire ; derrière, le plan de travail. Se met côte à côte."""
    T = (0.98, 0.97, 0.93)
    m.q([(0, 0, 13.6), (16, 0, 13.6), (16, 1.6, 13.6), (0, 1.6, 13.6)], NOIR)
    m.q([(0, 1.6, 14.8), (16, 1.6, 14.8), (16, 14.2, 14.8), (0, 14.2, 14.8)], LAMES)
    m.q([(0, 1.6, 13.6), (16, 1.6, 13.6), (16, 1.6, 14.8), (0, 1.6, 14.8)], NOIR)
    m.b(0, 14.2, 9.4, 16, 15.5, 16.0, STRATIFIE, sauf="dg", teinte=T, f=(NOYER, (1.2, 1.2, 1.2)))
    m.q([(16, 11.2, 10.2), (0, 11.2, 10.2), (0, 14.2, 10.2), (16, 14.2, 10.2)], NOYER, (1.1, 1.1, 1.1))
    m.b(0, 10.0, 1.0, 16, 11.2, 10.2, STRATIFIE, sauf="dgf", teinte=(0.86, 0.85, 0.81), a=(NOYER, (1.2, 1.2, 1.2)))
    m.q([(16, 0, 10.2), (0, 0, 10.2), (0, 10.0, 10.2), (16, 10.0, 10.2)], NOYER, (0.75, 0.75, 0.75))
    m.b(0, 4.8, 3.6, 16, 5.4, 10.2, STRATIFIE, sauf="dgf", teinte=(0.70, 0.69, 0.66))
    for x, s in ((0, -1), (16, 1)):                                  # joues
        p = [(x, 0, 10.2), (x, 0, 13.6), (x, 14.2, 13.6), (x, 14.2, 10.2)]
        r = [(x, 1.6, 13.6), (x, 1.6, 14.8), (x, 14.2, 14.8), (x, 14.2, 13.6)]
        t = [(x, 14.2, 9.4), (x, 14.2, 16.0), (x, 15.5, 16.0), (x, 15.5, 9.4)]
        b = [(x, 0, 2.0), (x, 0, 10.2), (x, 11.2, 10.2), (x, 11.2, 2.0)]
        for q in (p, r, t, b):
            m.q(q if s < 0 else [q[1], q[0], q[3], q[2]], NOYER, (1.05, 1.05, 1.05))


@meuble("gaine_tombee", 1, 1, 2, son="metal", boites=[(1.5, 0, -14, 14.5, 9, 14)])
def gaine_tombee(m):
    """Tronçon de gaine d'aération décroché du plafond : brides, un bout écrasé, feuillard qui pend."""
    Z0, Z1, X, Yb, Yh = -13.6, 13.4, 5.2, 0.0, 6.8
    with m.t(pivot=(8, 0, 0), y=0.36, ry=6):
        x0, x1 = 8 - X, 8 + X
        m.b(x0, Yb, Z0, x1, Yh, Z1 - 6, GALVA, sauf="fa")
        # bout de devant : le dessus est enfoncé
        a, b = Z1 - 6, Z1
        m.q([(x0, Yb, a), (x0, Yb, b), (x0 - 0.3, Yh - 1.6, b), (x0, Yh, a)], GALVA)
        m.q([(x1, Yb, b), (x1, Yb, a), (x1, Yh, a), (x1 + 0.4, Yh - 0.4, b)], GALVA)
        m.q([(x0 - 0.3, Yh - 1.6, b), (8.6, Yh - 2.9, b), (8, Yh, a), (x0, Yh, a)], GALVA, (0.90, 0.90, 0.90))
        m.q([(8.6, Yh - 2.9, b), (x1 + 0.4, Yh - 0.4, b), (x1, Yh, a), (8, Yh, a)], GALVA)
        for x, y0, y1, s in ((x0 + 0.05, Yb, Yh - 1.7, 1), (x1 - 0.05, Yb, Yh - 0.5, -1)):          # dedans
            q = [(x, y0, b), (x, y0, a - 3), (x, y1, a - 3), (x, y1, b)]
            m.q(q if s > 0 else [q[1], q[0], q[3], q[2]], GALVA, (0.30, 0.31, 0.32))
        m.q([(x0, Yb + 0.1, b), (x1, Yb + 0.1, b), (x1, Yb + 0.1, a - 3), (x0, Yb + 0.1, a - 3)], GALVA, (0.42, 0.43, 0.44))
        m.q([(x0, Yb, a - 3), (x1, Yb, a - 3), (x1, Yh, a - 3), (x0, Yh, a - 3)], NOIR)
        m.q([(8.6, Yh - 3.0, b), (x0, Yh - 1.7, b), (x0, Yh - 0.1, a), (8, Yh - 0.1, a)], GALVA, (0.26, 0.27, 0.28))
        m.q([(x1, Yh - 0.5, b), (8.6, Yh - 3.0, b), (8, Yh - 0.1, a), (x1, Yh - 0.1, a)], GALVA, (0.26, 0.27, 0.28))
        for z in (Z0, -3.4, 6.0):
            m.b(x0 - 0.55, Yb - 0.35, z, x1 + 0.55, Yh + 0.55, z + 0.9, GALVA, sauf="" if z == Z0 else "", teinte=(0.82, 0.83, 0.84), a=(NOIR if z == Z0 else GALVA, None))
        for x in (x0 + 0.6, x1 - 1.6):                               # feuillards
            m.b(x, Yh, -9.2, x + (1.0 if x < 8 else 0.4), Yh + 0.18, -8.2, INOX, sauf="b", teinte=(0.8, 0.8, 0.8))
        with m.t(pivot=(x1 - 1.1, Yh + 0.1, -8.7), rz=-28):
            m.b(x1 - 1.6, Yh + 0.05, -9.2, x1 + 2.6, Yh + 0.22, -8.2, INOX, teinte=(0.8, 0.8, 0.8), sauf="g")


VERT_E = (0.30, 0.39, 0.35)


@meuble("pupitre_ecole", 1, 1, 1, boites=[(0.6, 9, 2.4, 15.4, 12.2, 13.6), (0.8, 0, 3.4, 2, 9, 12.6), (14, 0, 3.4, 15.2, 9, 12.6)])
def pupitre_ecole(m):
    """Table d'élève : dessus de hêtre gribouillé, casier de tôle dessous, pied en tube vert."""
    m.b(0.7, 11.2, 2.6, 15.3, 12.1, 13.4, PIN, h=PUPITRE, teinte=(1.05, 1.0, 0.92))
    m.b(1.8, 8.8, 3.6, 14.2, 9.2, 12.4, TOLE, sauf="f", teinte=(0.42, 0.44, 0.45))
    m.b(1.8, 9.2, 3.6, 2.2, 11.2, 12.4, TOLE, sauf="hb", teinte=(0.42, 0.44, 0.45))
    m.b(13.8, 9.2, 3.6, 14.2, 11.2, 12.4, TOLE, sauf="hb", teinte=(0.42, 0.44, 0.45))
    m.q([(2.2, 9.2, 3.7), (13.8, 9.2, 3.7), (13.8, 11.2, 3.7), (2.2, 11.2, 3.7)], NOIR)
    m.b(4.0, 9.2, 5.0, 9.6, 10.1, 12.0, PLAST, sauf="ba", teinte=(0.55, 0.21, 0.16), f=PAPIER)           # cahier oublié
    for x in (1.35, 14.65):
        m.tube([(x, 11.2, 4.2), (x, 0.55, 4.2)], 0.42, TOLE, n=4, teinte=VERT_E)
        m.tube([(x, 11.2, 11.8), (x, 0.55, 11.8)], 0.42, TOLE, n=4, teinte=VERT_E)
        m.b(x - 0.42, 0.25, 3.0, x + 0.42, 0.95, 13.0, TOLE, sauf="b", teinte=VERT_E)
        for z in (2.7, 12.7):
            m.b(x - 0.48, 0, z + 0.05, x + 0.48, 0.99, z + 0.5, NOIR, sauf="b")
    m.b(1.6, 3.0, 4.0, 14.4, 3.6, 4.5, TOLE, sauf="dg", teinte=VERT_E)


@meuble("chaise_ecole", 1, 1, 1, boites=[(4, 0, 4, 12, 7.6, 12.4), (4, 7.6, 3.4, 12, 15, 5)])
def chaise_ecole(m):
    """Chaise d'élève : assise et dossier en contreplaqué cintré, tube vert."""
    B = (1.02, 0.96, 0.86)
    # assise : bord avant tombant, creux
    p = [(12.2, 6.7), (11.0, 7.35), (7.4, 7.1), (4.4, 7.5)]
    for (z0, y0), (z1, y1) in zip(p, p[1:]):
        m.q([(4.0, y0, z0), (12.0, y0, z0), (12.0, y1, z1), (4.0, y1, z1)], PIN, B)
        m.q([(12.0, y0 - 0.4, z0), (4.0, y0 - 0.4, z0), (4.0, y1 - 0.4, z1), (12.0, y1 - 0.4, z1)], PIN, (0.6, 0.55, 0.5))
        m.q([(4.0, y1 - 0.4, z1), (4.0, y0 - 0.4, z0), (4.0, y0, z0), (4.0, y1, z1)], PIN, (0.75, 0.68, 0.58))
        m.q([(12.0, y0 - 0.4, z0), (12.0, y1 - 0.4, z1), (12.0, y1, z1), (12.0, y0, z0)], PIN, (0.75, 0.68, 0.58))
    m.q([(4.0, 6.3, 12.2), (12.0, 6.3, 12.2), (12.0, 6.7, 12.2), (4.0, 6.7, 12.2)], PIN, (0.8, 0.72, 0.62))
    # dossier cintré, légèrement incliné
    with m.t(pivot=(8, 10.6, 3.6), rx=-9):
        xs, zs = (3.9, 6.6, 9.4, 12.1), (4.5, 3.75, 3.75, 4.5)
        for i in range(3):
            a, b = (xs[i], zs[i]), (xs[i + 1], zs[i + 1])
            m.q([(a[0], 10.6, a[1]), (b[0], 10.6, b[1]), (b[0], 14.6, b[1]), (a[0], 14.6, a[1])], PIN, B)
            m.q([(b[0], 10.6, b[1] - 0.45), (a[0], 10.6, a[1] - 0.45), (a[0], 14.6, a[1] - 0.45), (b[0], 14.6, b[1] - 0.45)], PIN, (0.85, 0.78, 0.68))
            m.q([(a[0], 14.6, a[1]), (b[0], 14.6, b[1]), (b[0], 14.6, b[1] - 0.45), (a[0], 14.6, a[1] - 0.45)], PIN, (0.9, 0.82, 0.72))
    for x in (4.5, 11.5):
        m.tube([(x, 0.3, 12.0), (x, 6.6, 10.6), (x, 6.7, 4.6)], 0.38, TOLE, n=4, teinte=VERT_E)
        m.tube([(x + 0.03, 0.3, 3.2), (x + 0.03, 7.0, 4.6), (x + 0.03, 14.0, 3.3)], 0.38, TOLE, n=4, teinte=VERT_E)
        for z in (12.05, 3.15):
            m.b(x - 0.42, 0, z - 0.42, x + 0.42, 0.55, z + 0.42, NOIR, sauf="b")
    m.b(4.85, 3.25, 3.62, 11.15, 3.75, 4.02, TOLE, sauf="dg", teinte=VERT_E)


BLEU_C = (0.40, 0.53, 0.60)
ZC = 8.4                                                             # devant du caisson


def _caisson(m, ouvert=()):
    """Corps des casiers : flancs, dessus, socle ; rend les bornes des deux portes."""
    F = tuple(c * 0.92 for c in BLEU_C)
    m.b(0.6, 0, 1.2, 15.4, 1.4, 7.9, NOIR, sauf="hb")
    m.b(0.15, 1.4, 0.6, 15.85, 30.6, ZC, TOLE, sauf="fb" if ouvert else "b", teinte=F, f=(NOIR, None))
    return ((0.35, 7.9), (8.1, 15.65))


def _cadenas(m, x, y, z):
    m.b(x - 0.45, y - 0.8, z, x + 0.45, y + 0.1, z + 0.5, INOX, sauf="a", teinte=(0.95, 0.76, 0.40))
    m.b(x - 0.32, y + 0.1, z + 0.08, x + 0.32, y + 0.75, z + 0.32, INOX, sauf="ab")


@meuble("casiers_ecole", 1, 2, 1, son="metal", boites=[(0, 0, 0.6, 16, 30.6, 8.9)])
def casiers_ecole(m):
    """Deux casiers d'élève fermés : ouïes, plaques, cadenas. Se mettent côte à côte."""
    for k, (a, b) in enumerate(_caisson(m)):
        m.b(a, 1.7, ZC, b, 30.3, ZC + 0.5, TOLE, sauf="a", teinte=BLEU_C, f=(CASIER, BLEU_C))
        x = b - 1.1
        m.b(x - 0.35, 14.6, ZC + 0.5, x + 0.35, 16.6, ZC + 1.0, INOX, sauf="a")
        if k == 0:
            _cadenas(m, x, 14.4, ZC + 0.6)


@meuble("casiers_ecole_ouverts", 1, 2, 1, son="metal", boites=[(0, 0, 0.6, 16, 30.6, 8.4), (14.6, 1.6, 8.4, 16, 30.4, 15.8)])
def casiers_ecole_ouverts(m):
    """Casiers forcés : une porte grande ouverte, l'autre entrebâillée et tordue ; livres et veste oubliés."""
    F = tuple(c * 0.92 for c in BLEU_C)
    D = tuple(c * 0.62 for c in BLEU_C)
    portes = _caisson(m, (0, 1))
    zf = ZC
    # bords de devant
    m.q([(0.15, 1.4, zf), (0.75, 1.4, zf), (0.75, 30.6, zf), (0.15, 30.6, zf)], TOLE, F)
    m.q([(7.6, 2.0, zf), (8.4, 2.0, zf), (8.4, 29.9, zf), (7.6, 29.9, zf)], TOLE, F)
    m.q([(15.25, 1.4, zf), (15.85, 1.4, zf), (15.85, 30.6, zf), (15.25, 30.6, zf)], TOLE, F)
    m.q([(0.75, 29.9, zf), (15.25, 29.9, zf), (15.25, 30.6, zf), (0.75, 30.6, zf)], TOLE, F)
    m.q([(0.75, 1.4, zf), (15.25, 1.4, zf), (15.25, 2.0, zf), (0.75, 2.0, zf)], TOLE, F)
    # dedans du casier de droite
    x0, x1, y0, y1, z0 = 8.4, 15.25, 2.0, 29.9, 1.0
    m.q([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], CASIER_D, (0.80, 0.95, 1.0))
    m.q([(x0, y0, zf), (x0, y0, z0), (x0, y1, z0), (x0, y1, zf)], TOLE, D)
    m.q([(x1, y0, z0), (x1, y0, zf), (x1, y1, zf), (x1, y1, z0)], TOLE, D)
    m.q([(x0, y0, zf), (x1, y0, zf), (x1, y0, z0), (x0, y0, z0)], TOLE, D)
    m.b(x0, 24.0, z0, x1, 24.4, zf - 0.3, TOLE, sauf="dga", teinte=F)
    m.b(9.0, 24.4, 1.6, 12.4, 27.6, 7.4, PLAST, sauf="ab", teinte=(0.52, 0.20, 0.15), h=(PAPIER, (0.9, 0.87, 0.78)))        # livres
    m.b(12.5, 24.4, 1.8, 13.9, 27.0, 7.0, PLAST, sauf="ab", teinte=(0.22, 0.34, 0.27), h=(PAPIER, (0.9, 0.87, 0.78)))
    with m.t(x=11.9, y=22.8, z=4.4, rz=3):                                             # veste pendue
        m.b(-1.9, -9.6, -1.6, 1.9, -1.2, 1.5, CARTON, sauf="h", teinte=(0.42, 0.44, 0.40))
        m.q([(-1.9, -1.2, 1.5), (1.9, -1.2, 1.5), (0.6, 0.2, 0.3), (-0.6, 0.2, 0.3)], CARTON, (0.46, 0.48, 0.44))
        m.b(-2.7, -8.0, -1.0, -1.9, -1.6, 1.0, CARTON, sauf="dh", teinte=(0.36, 0.38, 0.34))
    # porte de droite, grande ouverte
    a, b = portes[1]
    with m.t(pivot=(b, 0, zf), x=-0.1, ry=93):
        m.b(a, 1.7, zf, b, 30.3, zf + 0.5, TOLE, teinte=BLEU_C, f=(CASIER, BLEU_C), a=(TOLE, D))
    # porte de gauche, faussée
    a, b = portes[0]
    with m.t(pivot=(a, 1.7, zf), ry=-19, rz=-1.0, z=0.1):
        m.b(a, 1.7, zf, b, 30.0, zf + 0.5, TOLE, teinte=BLEU_C, f=(CASIER, BLEU_C), a=(TOLE, D))
        m.b(b - 1.45, 14.6, zf + 0.5, b - 0.75, 16.6, zf + 1.0, INOX, sauf="a")
    m.q([(0.75, 2.0, zf - 1.5), (7.6, 2.0, zf - 1.5), (7.6, 29.9, zf - 1.5), (0.75, 29.9, zf - 1.5)], NOIR)
