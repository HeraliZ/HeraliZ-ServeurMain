"""Nouvelles matières de l'intérieur des voitures (28/12) : elles remplacent celles de modules/monde/outils/train/matieres.py à l'import, sans toucher à
l'atelier tant que rien n'est validé. Même modèle, mêmes faces, même taille d'image.

    poser(1)  train soigné : chêne clair satiné, parois tendues de lin, tasseaux, larges lames de chêne, chemin de laine et sièges bleu nuit, laiton brossé
    poser(2)  train actuel : panneaux blancs grainés, moquette murale côtelée, caoutchouc à pastilles, sol moucheté, tissu à damier, cuir orange, aluminium

Chaque fonction reçoit X comme dans matieres.py. Photos : ambientCG (CC0), dossiers donnés par MATIERES."""
import numpy as np
from PIL import ImageFont
from scipy import ndimage

import atelier
import eclairage  # noqa: F401
import interieur as I
import matieres as M
from matieres import _h, boulons, col, cuire, fbm, bruit, grain, lisse_metal, matiere, melange, moulure, pas, photo, rect, texte, ton

DOUX = lambda u, v, t=0.9, g=0, f=0.10: (1 + (fbm(u, v, t, 900 + g, 3) - 0.5) * f)[..., None]                       # une grande surface n'est jamais tout à fait unie  # noqa: E731
demi = lambda d, r: np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))                                                        # bourrelet rond de demi-largeur r  # noqa: E731


def tissu(nom, u, v, metres, teinte, relief=1.4, tourne=False, fils=1.0, clair=None, net=7):
    """Matière de photo dont les fils ou le grain se voient (deux à quatre points par fil), sans ses taches larges (net) : c'est ce qui fait propre ;
    clair : couleur des fils qui ressortent."""
    c = matiere(nom, u, v, metres, relief, 1.0, tourne); l = c.mean(2); l = l / max(l.mean(), 1e-3); l = l / np.maximum(ndimage.gaussian_filter(l, net, mode='wrap'), 0.2); l = np.clip(1 + (l - 1) * fils, 0.25, 2.2)
    r = np.asarray(teinte) * l[..., None]; return r if clair is None else melange(r, np.asarray(clair) * np.clip(l, 0.8, 1.25)[..., None], 0.75 * pas(1.28, 1.75, l))


def brosse(u, v, teinte, tourne=False, g=0):
    """Métal brossé propre : stries fines dans un sens, reflet large et doux, rayures rares."""
    a = grain('Metal009', u, v, 1.6, 1.5, tourne); f = fbm(u, v, (0.010, 0.5) if tourne else (0.5, 0.010), 930 + g, 2); r = fbm(u, v, (0.5, 0.16) if tourne else (0.16, 0.5), 931 + g, 2)
    return np.asarray(teinte) * (np.clip(a, 0.6, 1.4) * (0.80 + 0.22 * f + 0.22 * r))[..., None]


# ================================================================================================ 1 : train soigné
CHENE, IVOIRE, NUIT, LAITON = col(234, 181, 118), col(255, 247, 228), col(36, 58, 122), col(228, 184, 104)


def chene(u, v, teinte=CHENE, tourne=False, metres=1.0, force=1.35):
    """Chêne clair satiné : veine franche de photo, pores fins, vernis mat. Veine le long de u ; tourne : le long de v."""
    a = grain('Wood095', u, v, metres * 1.4, force, tourne, 0.4); b = grain('Wood058', u, v, metres, 0.9, not tourne); c = grain('Wood050', u, v, metres * 1.6, 0.55, tourne)
    return np.asarray(teinte) * np.clip(a * b * c, 0.45, 1.5)[..., None] * DOUX(u, v, (0.12, 0.7) if tourne else (0.7, 0.12), 1, 0.16)


def tasseaux(x, v, pas_=0.0625, teinte=CHENE):
    """Lattes verticales de chêne, arrondies, séparées par un creux sombre. Rend couleur et hauteur."""
    n = np.floor(x / pas_); q = np.abs((x / pas_) % 1 - 0.5) * pas_; c = chene(x + n * 0.37, v + n * 0.61, teinte, True) * (0.90 + 0.20 * _h(n, n * 0, 31))[..., None]
    f = pas(pas_ * 0.36, pas_ * 0.46, q); return melange(c, col(46, 28, 20), 0.92 * f), 0.016 * demi(q, pas_ * 0.46)


def lin(u, v, g=0):
    return tissu('Fabric036', u, v, 0.80, IVOIRE, 0.8, fils=0.95, net=4) * DOUX(u, v, 0.8, 3 + g, 0.05)


def paroi_1(X):
    """Lin ivoire tendu entre des montants de chêne ; dessous, tasseaux verticaux, main courante, plinthe bleu nuit filetée de laiton."""
    x = (X['P'][..., 0] if X.get('axe', 'x') == 'x' else X['P'][..., 2]) - X.get('cx', 0.0); v = X['P'][..., 1]; c = lin(x, v); h = np.zeros(x.shape) + 0.006
    haut = v > 2.045
    for j in X.get('joints', ()):                                                    # montants de chêne bordés d'un creux et d'un jonc de laiton
        d = np.abs(x - j); k = pas(0.052, 0.048, d) * haut; c = melange(c, chene(x, v, CHENE, True), k); h = h * (1 - k) + k * (0.010 + 0.010 * demi(d, 0.052))
        k = pas(0.0075, 0.0045, np.abs(d - 0.058)) * haut; c = melange(c, brosse(x, v, LAITON, True), k); h = h + 0.004 * k
    for y in (3.88, 3.50):
        k = pas(0.024, 0.021, np.abs(v - y)); c = melange(c, chene(x, v), k); h = h * (1 - k) + k * (0.010 + 0.010 * demi(v - y, 0.024))
    k = pas(3.900, 3.904, v); q = (v - 3.904) / 0.10; c = melange(c, chene(x, v + 3, IVOIRE * 1.02, False, 1.0, 0.7), k); h = h * (1 - k) + k * (0.006 - 0.006 * pas(0.06, 0.02, np.abs(q % 1 - 0.5) * 0.10 * 10 - 0.44))
    t, ht = tasseaux(x, v); b = v < 1.965; c = np.where(b[..., None], t, c); h = np.where(b, ht, h)
    k = pas(0.043, 0.040, np.abs(v - 2.004)); c = melange(c, chene(x, v + 1, CHENE * 1.06), k); h = h * (1 - k) + k * (0.014 + 0.012 * demi(v - 2.004, 0.046))
    p = v < 1.245; c = np.where(p[..., None], tissu('Leather025', x, v, 0.8, NUIT * 0.80, 1.5), c); h = np.where(p, 0.018, h)
    k = pas(0.010, 0.007, np.abs(v - 1.245)); c = melange(c, brosse(x, v, LAITON), k); h = h * (1 - k) + 0.022 * k
    c = cuire(X, c, h, 1.15, 1.1, 0.10); return melange(c, c * np.array([0.80, 0.74, 0.66]), 0.55 * pas(1.20, 1.125, v) * fbm(x, v, (0.20, 0.03), 950))           # seule usure : la semelle des chaussures


def plafond_1(X):
    """Larges planches de chêne lasurées blanc (la veine se lit), joints fins, cintres et couronnes de chêne, jonc de laiton."""
    x, t = X['P'][..., 0] - X.get('cx', 0.0), X['t']; l = 0.21; n = np.floor(t / l); q = np.abs((t / l) % 1 - 0.5) * l
    c = chene(x + n * 0.83, t + n * 0.31, IVOIRE * 1.04, False, 1.2, 0.8); c = melange(c, np.zeros(3) + IVOIRE * 1.04, 0.35) * (0.975 + 0.05 * _h(n, n * 0, 33))[..., None]; f = pas(l / 2 - 0.010, l / 2 - 0.003, q); h = 0.006 - 0.005 * f; c = melange(c, c * np.array([0.72, 0.66, 0.58]), f)
    d = np.abs(np.abs(x) - 1.0); k = pas(0.050, 0.046, d); c = melange(c, chene(x, t, CHENE, True), k); h = h * (1 - k) + k * (0.010 + 0.016 * demi(d, 0.052))
    k = pas(0.007, 0.004, np.abs(d - 0.058)); c = melange(c, brosse(x, t, LAITON, True), k); h += 0.004 * k
    r = np.hypot(x, X['haut'] - t); k = pas(0.036, 0.033, np.abs(r - 0.33)); c = melange(c, chene(x, t), k); h = h * (1 - k) + k * (0.010 + 0.012 * demi(r - 0.33, 0.038))
    k = pas(0.33, 0.325, r) * pas(0.294, 0.290, r); c = melange(c, lin(x, t), k); return cuire(X, c, h, 1.0, 1.0, 0.08)


def lames(x, z, larg=0.207):
    """Larges lames de chêne clair posées dans le sens de la marche, joints fins et décalés (se raccorde tous les quatre blocs). Rend couleur et creux."""
    m = np.floor(z / larg + 0.5); dz = np.abs(z / larg + 0.5 - m - 0.5) * larg; q = (x + 4 * _h(m, m * 0, 43)) % 4.0; long = np.where(m % 2 == 0, 4 / 3, 2.0); n = np.floor(q / long); dx = np.abs(q / long % 1 - 0.5) * long; g = _h(n, m, 41)
    c = chene(q + g * 7, z + g * 3, CHENE * np.array([1.0, 0.99, 0.97]), False, 1.0, 1.5) * (0.86 + 0.24 * g)[..., None]; c = melange(c, c * np.array([1.04, 0.97, 0.90]), _h(n, m, 42) * 0.8)
    j = np.maximum(pas(larg / 2 - 0.0105, larg / 2 - 0.003, dz), pas(long / 2 - 0.0095, long / 2 - 0.003, dx)); return melange(c, c * np.array([0.42, 0.34, 0.28]), 0.85 * j), -0.0015 * j


def sol_1(X):
    """Larges lames de chêne clair ; chemin de laine bleu nuit, dense, à filets ivoire et chevrons ton sur ton."""
    x, z = X['P'][..., 0] - X.get('cx', 0.0), X['P'][..., 2]; c, h = lames(x, z)
    c = melange(c, c * 1.18 + 0.02, 0.5 * np.exp(-((np.abs(z) - 0.86) / 0.16) ** 2) * fbm(x, z, (0.5, 0.15), 134))                              # bois poli par les pas
    if X.get('tapis', True):
        a = np.abs(z); k = pas(0.535, 0.528, a); la = tissu('Carpet012', x, z, 1.0, NUIT * 0.96, 1.3, fils=0.85, net=4)
        q = np.abs(((x + a * 0.8) / 0.25) % 1 - 0.5) * 0.25; la = melange(la, la * np.array([2.3, 2.0, 1.55]) + 0.01, 0.80 * pas(0.030, 0.024, q) * (a < 0.375))              # chevrons ton sur ton
        for y, e in ((0.405, 0.012), (0.475, 0.022)): la = melange(la, tissu('Carpet012', x, z, 1.0, IVOIRE * 0.92, 1.0, fils=0.5, net=4), pas(e + 0.004, e, np.abs(a - y)))
        la = la * np.where(a > 0.516, 0.62, 1.0)[..., None]; us = pas(0.34, 0.0, a) * pas(0.45, 0.80, fbm(x, z, (0.9, 0.22), 132)); la = melange(la, la * 1.22 + 0.012, 0.6 * us)          # poil couché au milieu
        c = melange(c, la, k); h = h * (1 - k) + 0.014 * k + 0.004 * k * (grain('Carpet012', x, z, 1.25, 1.0) - 1); c = c * (1 - 0.35 * pas(0.60, 0.535, a) * (a > 0.535))[..., None]
    return cuire(X, c, h, 1.0, 1.0)


def siege_1(X):
    """Banquette bleu nuit : milieu en gros tissu tissé à fils clairs, joues en sergé, nez d'assise en cuir, appuie-tête de cuir ivoire surpiqué."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; e = np.minimum(s, L - s); tete = X.get('tetiere'); T = X.get('teinte'); nu = NUIT if T is None else col(132, 46, 40)
    c = tissu('Fabric062', s, t, 1.45, nu * 1.05, 1.5, fils=2.6, clair=col(150, 170, 220)); jo = tissu('Fabric022', s, t, 0.95, nu * 0.74, 1.8, fils=1.5); lj = 0.115; k = pas(lj + 0.002, lj - 0.002, e); c = melange(c, jo, k)
    c = c * (1 + (fbm(s, t, (0.10, 0.40), 140) - 0.5) * 0.16)[..., None]
    h = 0.024 * demi(np.clip(np.abs(s - L / 2), 0, 9) - 0, L / 2 - lj + 0.03) * (1 - k) + 0.026 * demi(e - lj / 2, lj / 2 + 0.004) * k
    cuir = lambda te, g: tissu('Leather025', s, t, 0.42, te, 1.6, fils=0.9, net=3) * DOUX(s, t, 0.25, g, 0.05)  # noqa: E731
    couds = []
    if tete:
        a, b = 0.0, 0.375; k = pas(b + 0.002, b - 0.002, t); li = cuir(IVOIRE * np.array([0.98, 0.95, 0.89]), 5); hh = 0.030 * demi(np.abs(t - (a + b) / 2), (b - a) / 2 + 0.02) * demi(np.maximum(np.abs(s - L / 2) - L / 2 + 0.10, 0), 0.108)
        g = np.maximum(texte(X, 'HT', L / 2, -0.205, 0.060, s, -t, 'etroit', 0.16), pas(0.0045, 0.0025, np.abs(np.abs(t - 0.205) - 0.052)) * (np.abs(s - L / 2) < 0.070)); li = melange(li, nu * 0.9, 0.85 * g); c = melange(c, li, k); h = h * (1 - k) + hh * k
        couds += [(np.abs(t - b), 1), (np.where(t < b, np.abs(t - b + 0.030), 9), 2), (np.abs(t - b - (H - b) * 0.5), 1)]
    elif H < 1.1:
        b = H - 0.20; k = pas(b - 0.002, b + 0.002, t); c = melange(c, cuir(nu * 0.62, 6), k); h = h * (1 - k) + 0.022 * demi(t - b - 0.10, 0.12) * k
        couds += [(np.abs(t - b), 1), (np.where(t > b, np.abs(t - b - 0.026), 9), 2), (np.abs(t - b * 0.42), 1)]
    couds.append((np.where(t > (0.375 if tete else -1), np.abs(e - lj), 9), 3))
    for d, sorte in couds:
        if sorte == 1: h -= 0.012 * pas(0.011, 0.0, d); c = c * (1 - 0.35 * pas(0.006, 0.002, d))[..., None]
        if sorte == 2: c = melange(c, LAITON * 0.95, 0.9 * pas(0.0045, 0.002, d) * (np.sin(s * 2 * np.pi / 0.030) > -0.25))                                                 # surpiqûre
        if sorte == 3: k = pas(0.0085, 0.006, d); c = melange(c, IVOIRE * 0.86, k); h = h * (1 - k) + 0.030 * k                                                                  # passepoil
    return cuire(X, c, h, 1.2, 1.1, 0.05)


def rideau_1(X):
    """Rideau de lin épais bleu nuit, galon ivoire, ourlet."""
    s, t, H = X['s'], X['t'], X['haut']; c = tissu('Fabric036', s, t, 0.65, NUIT * 1.12, 1.6, fils=2.4) * DOUX(s, t, (0.05, 0.9), 7, 0.18)
    for y, e in ((H - 0.12, 0.022), (H - 0.170, 0.006)): c = melange(c, tissu('Fabric036', s, t, 0.65, IVOIRE * 0.95, 1.4, fils=2.0), pas(e + 0.003, e, np.abs(t - y)))
    return cuire(X, c * (1 - 0.35 * pas(0.008, 0.002, np.abs(t - H + 0.045)))[..., None], 0.011 * np.sin(s * 100) ** 2, 1.0, 1.0)


def porte_1(X):
    """Porte de chêne : cadre, panneau bas en tasseaux, filet et plaque de pied de laiton brossé."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; e = np.minimum(s, L - s); v = H - t; c = np.where((e < 0.095)[..., None], chene(s, t, CHENE * 0.97, True), chene(s + 3, t, CHENE)); h = np.zeros(s.shape) + 0.010; h -= 0.004 * pas(0.004, 0.0, np.abs(e - 0.095))
    r = rect(s, v, L / 2, 0.52, L / 2 - 0.095, 0.32); ta, ht = tasseaux(s - L / 2, v, 0.0555, CHENE * 0.98); k = pas(0.002, -0.002, r); c = melange(c, ta, k); h = h * (1 - k) + (ht - 0.006) * k
    k = pas(0.0075, 0.005, np.abs(r - 0.004)); c = melange(c, brosse(s, t, LAITON), k); h += 0.006 * k; k = pas(0.150, 0.146, v); c = melange(c, brosse(s, t, LAITON), k); h = h * (1 - k) + 0.014 * k
    q, m = boulons(s, v, np.linspace(0.05, L - 0.05, 4), (0.022, 0.126), 0.0085, 0.003); h += q; c = c * (1 - 0.25 * m)[..., None]; c = cuire(X, c, h, 1.15, 1.0, 0.12)
    return melange(c, c * np.array([0.80, 0.72, 0.64]), 0.45 * np.exp(-(np.minimum(np.abs(s - 0.05), np.abs(s - L + 0.05)) / 0.09) ** 2 - ((v - 1.10) / 0.18) ** 2))


def grille_1(X):
    """Bouche de chauffage : lames horizontales de laiton brossé."""
    s, t, H = X['s'], X['t'], X['haut']; e = np.minimum(t, H - t); q = np.abs((t / 0.050) % 1 - 0.5) * 0.050; c = brosse(s, t, LAITON * 0.96); j = pas(0.013, 0.018, q) * (e > 0.045) * (np.abs((s / 0.50) % 1 - 0.5) < 0.46); c = melange(c, col(24, 20, 22), j)
    return cuire(X, c, 0.010 * (1 - j), 1.2, 1.0)


def vantail_1(X):
    """Dedans de la porte d'embarquement : lin ivoire, tasseaux, seuil de laiton brossé."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; v = 3.87 - t; c = lin(s, v, 1); h = np.zeros(s.shape) + 0.006; ta, ht = tasseaux(s, v); k = v < 1.98; c = np.where(k[..., None], ta, c); h = np.where(k, ht, h)
    k = pas(0.038, 0.035, np.abs(v - 2.01)); c = melange(c, chene(s, v), k); h = h * (1 - k) + k * (0.014 + 0.010 * demi(v - 2.01, 0.040)); k = pas(1.262, 1.258, v); c = melange(c, brosse(s, v, LAITON), k); h = h * (1 - k) + 0.016 * k
    b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t)); return melange(cuire(X, c, h, 1.1, 1.0, 0.08), col(30, 29, 30), 1 - pas(0.022, 0.026, b))


# ================================================================================================ 2 : train actuel
BLANC, ENCRE, ORANGE, PETROLE, ALU = col(252, 253, 250), col(56, 63, 77), col(244, 108, 30), col(26, 94, 110), col(206, 212, 217)


def stratifie(u, v, teinte=BLANC, g=0, grains=1.0):
    """Stratifié gaufré : grain serré et régulier, net, sans tache."""
    a, b = u * 112, v * 112; m = _h(np.floor(a), np.floor(b), 60 + g); q = bruit(u, v, 0.022, 61 + g)
    return np.asarray(teinte) * (1 + grains * (0.075 * (m - 0.5) + 0.075 * (q - 0.5)) - 0.05 * grains * (m > 0.95))[..., None] * DOUX(u, v, 1.6, 10 + g, 0.035)


def cotele(u, v, teinte, pas_=0.0625):
    """Moquette murale côtelée : côtes verticales bouclées."""
    q = np.abs((u / pas_) % 1 - 0.5) * pas_; c = tissu('Carpet012', u, v, 0.8, teinte, 1.4, fils=0.8, net=4); return c * (0.70 + 0.46 * demi(q, pas_ * 0.52))[..., None], 0.013 * demi(q, pas_ * 0.50)


def paroi_2(X):
    """Panneaux blancs grainés à angles arrondis, joints creux et profils d'aluminium vissés ; dessous, moquette pétrole côtelée, bande orange, plinthe d'aluminium."""
    x = (X['P'][..., 0] if X.get('axe', 'x') == 'x' else X['P'][..., 2]) - X.get('cx', 0.0); v = X['P'][..., 1]; c = stratifie(x, v); h = np.zeros(x.shape) + 0.010
    for y in (3.47, 3.905):
        d = np.abs(v - y); k = pas(0.011, 0.007, d); c = melange(c, col(60, 64, 70), 0.85 * k); h -= 0.012 * pas(0.018, 0.004, d)
    for j in X.get('joints', ()):
        d = np.abs(x - j); hh = (v > 2.05) & (v < 3.90); k = pas(0.040, 0.037, d) * hh; c = melange(c, brosse(x, v, ALU, True), k); h = h * (1 - k) + k * 0.017; k = pas(0.0060, 0.003, np.abs(d - 0.044)) * hh; c = melange(c, col(52, 56, 62), k); h -= 0.008 * k
        k = pas(0.0060, 0.0035, d) * hh; c = melange(c, ORANGE, k); z = ((v / 0.30) % 1 - 0.5) * 0.30; q = np.hypot(d - 0.0235, z) / 0.0085; k = pas(1.1, 0.8, q) * hh; c = c * (1 - 0.30 * k * pas(0.4, 0.2, np.abs(q)))[..., None]; h += 0.004 * k
    co, hc = cotele(x, v, PETROLE); b = v < 1.965; c = np.where(b[..., None], co, c); h = np.where(b, hc, h)
    k = pas(0.040, 0.037, np.abs(v - 2.004)); c = melange(c, brosse(x, v, ALU), k); h = h * (1 - k) + k * (0.014 + 0.010 * demi(v - 2.004, 0.042)); k = pas(0.0185, 0.0155, np.abs(v - 1.930)); c = melange(c, stratifie(x, v, ORANGE, 2), k); h = h * (1 - k) + 0.015 * k
    p = v < 1.255; c = np.where(p[..., None], brosse(x, v, ALU * 0.92), c); h = np.where(p, 0.018 - 0.010 * pas(1.243, 1.255, v), h); q, m = boulons((x % 0.5), v, (0.25,), (1.19,), 0.012, 0.005); h += q
    return cuire(X, c, h, 1.15, 1.0, 0.10) * (1 - 0.30 * pas(1.19, 1.13, v) * pas(0.45, 0.75, fbm(x, v, (0.10, 0.02), 951)))[..., None]                                                  # traces de semelles sur la plinthe


def plafond_2(X):
    """Panneaux d'aluminium laqué blanc, micro-perforés, joints creux, gorge et cerclage d'aluminium, liseré orange."""
    x, t, H = X['P'][..., 0] - X.get('cx', 0.0), X['t'], X['haut']; c = stratifie(x, t, BLANC * 1.01, 3, 0.6); h = np.zeros(x.shape) + 0.010; d = np.abs(np.abs(x) - 1.0); r = np.hypot(x, H - t); p = 0.0625
    q = np.hypot(((x / p) % 1 - 0.5) * p, ((t / p) % 1 - 0.5) * p); zone = (np.abs(np.abs(x) - 0.5) < 0.36) * (t > 0.31) * (t < H - 0.26) * (r > 0.36); k = pas(0.0195, 0.0125, q) * zone; c = melange(c, col(70, 76, 84), 0.88 * k); h -= 0.006 * k
    for y in (0.24, H - 0.19): k = pas(0.012, 0.007, np.abs(t - y)); c = melange(c, col(64, 68, 74), 0.8 * k * (r > 0.30)); h -= 0.010 * k * (r > 0.30)
    k = pas(0.042, 0.039, d); c = melange(c, brosse(x, t, ALU, True), k); h = h * (1 - k) + 0.018 * k; k = pas(0.006, 0.003, np.abs(d - 0.046)); c = melange(c, col(56, 60, 66), k); k = pas(0.0060, 0.0035, d); c = melange(c, ORANGE, k)
    k = pas(0.030, 0.026, np.abs(r - 0.265)); c = melange(c, brosse(x, t, ALU * 1.05), k); h = h * (1 - k) + k * (0.010 + 0.010 * demi(r - 0.265, 0.032)); return cuire(X, c, h, 1.0, 1.0, 0.08)


def sol_2(X):
    """Allée en caoutchouc à pastilles bordée d'orange ; de chaque côté, revêtement clair moucheté ; caoutchouc poli au milieu du passage."""
    x, z = X['P'][..., 0] - X.get('cx', 0.0), X['P'][..., 2]; a = np.abs(z); c = matiere('Terrazzo013', x, z, 0.80, 0.4); c = melange(c, c.mean(2, keepdims=True), 0.10) * col(246, 243, 234) * DOUX(x, z, 0.8, 12, 0.08); h = np.zeros(x.shape)
    k = pas(0.0055, 0.0025, np.abs((x + 0.5) % 1 - 0.5)); c = c * (1 - 0.45 * k)[..., None]; h -= 0.003 * k                                                                                    # lés soudés tous les blocs
    if X.get('tapis', True) or X['haut'] > 4:
        dans = a < 0.62 if X.get('tapis', True) else a < 9.0; ca = tissu('Rubber002', x, z, 0.75, ENCRE * 1.15, 1.2, fils=0.9); p = 0.10; q = np.hypot(((x / p) % 1 - 0.5) * p, ((z / p) % 1 - 0.5) * p); hp = 0.011 * pas(0.036, 0.026, q)
        ca = ca * (0.80 + 0.42 * pas(0.036, 0.029, q))[..., None]; us = pas(0.40, 0.05, a) * pas(0.35, 0.75, fbm(x, z, (0.9, 0.25), 132)); ca = melange(ca, ca * 1.35 + 0.02, 0.7 * us * pas(0.034, 0.027, q))
        c = np.where(dans[..., None], ca, c); h = np.where(dans, hp, h)
        if X.get('tapis', True): k = pas(0.026, 0.022, np.abs(a - 0.625)); c = melange(c, tissu('Leather025', x, z, 0.5, ORANGE, 2.0) * DOUX(x, z, 0.5, 13, 0.15), k); h = h * (1 - k) + 0.006 * k
    return cuire(X, c, h, 1.1, 1.0, 0.04)


def siege_2(X):
    """Siège anthracite : milieu en tissu épais à damier, joues tissées unies, surpiqûres et passepoil orange, appuie-tête de cuir orange."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; e = np.minimum(s, L - s); tete = X.get('tetiere'); T = X.get('teinte'); vif = ORANGE if T is None else col(34, 128, 146)
    c = tissu('Fabric083', s, t, 0.80, ENCRE * 1.25, 1.6, fils=1.05, clair=col(150, 162, 178)); jo = tissu('Fabric085', s, t, 0.85, ENCRE * 0.78, 1.8, fils=1.3); lj = 0.135; k = pas(lj + 0.002, lj - 0.002, e); c = melange(c, jo, k)
    h = 0.020 * demi(np.abs(s - L / 2), L / 2 - lj + 0.04) * (1 - k) + 0.034 * demi(e - lj / 2, lj / 2 + 0.004) * k; cuir = lambda te, g: tissu('Leather025', s, t, 0.42, te, 1.8, fils=1.0, net=3) * DOUX(s, t, 0.25, g, 0.06)  # noqa: E731
    couds = [(np.where(t > (0.375 if tete else -1), np.abs(e - lj), 9), 3)]
    if tete:
        b = 0.375; k = pas(b + 0.002, b - 0.002, t); hh = 0.036 * demi(np.abs(t - b / 2), b / 2 + 0.02) * demi(np.maximum(np.abs(s - L / 2) - L / 2 + 0.12, 0), 0.128); li = cuir(vif * 0.96, 15); li = melange(li, li * 1.7 + 0.05, 0.75 * texte(X, 'HT', L / 2, -0.21, 0.058, s, -t, 'etroit', 0.16)); c = melange(c, li, k); h = h * (1 - k) + hh * k
        couds += [(np.abs(t - b), 1), (np.where(t < b, np.abs(t - b + 0.030), 9), 4), (np.abs(t - b - 0.30), 1), (np.abs(t - b - 0.58), 1)]
    elif H < 1.1:
        b = H - 0.19; k = pas(b - 0.002, b + 0.002, t); c = melange(c, cuir(ENCRE * 0.72, 16), k); h = h * (1 - k) + 0.024 * demi(t - b - 0.095, 0.115) * k; couds += [(np.abs(t - b), 1), (np.where(t > b, np.abs(t - b - 0.026), 9), 2)]
    for d, sorte in couds:
        if sorte == 1: h -= 0.013 * pas(0.012, 0.0, d); c = c * (1 - 0.40 * pas(0.006, 0.002, d))[..., None]
        if sorte in (2, 4): c = melange(c, vif if sorte == 2 else BLANC * 0.95, 0.9 * pas(0.0045, 0.002, d) * (np.sin(s * 2 * np.pi / 0.030) > -0.25))
        if sorte == 3: k = pas(0.0085, 0.006, d); c = melange(c, vif, k); h = h * (1 - k) + 0.034 * k
    return cuire(X, c, h, 1.2, 1.1, 0.05)


def rideau_2(X):
    """Rideau occultant pétrole en sergé, bande orange, ourlet lesté."""
    s, t, H = X['s'], X['t'], X['haut']; c = tissu('Fabric077', s, t, 0.75, PETROLE * 1.15, 1.6, fils=1.5) * DOUX(s, t, (0.05, 0.9), 17, 0.18); k = pas(0.027, 0.023, np.abs(t - H + 0.13)); c = melange(c, tissu('Fabric077', s, t, 0.75, ORANGE, 1.4), k)
    return cuire(X, c * (1 - 0.35 * pas(0.008, 0.002, np.abs(t - H + 0.045)))[..., None], 0.011 * np.sin(s * 100) ** 2, 1.0, 1.0)


def porte_2(X):
    """Porte coulissante : stratifié pétrole, bande orange à la poignée, cadre et plaque de pied d'aluminium brossé."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; e = np.minimum(s, L - s); v = H - t; c = stratifie(s, v, PETROLE * 1.12, 5); h = np.zeros(s.shape) + 0.010; r = rect(s, v, L / 2, 0.52, L / 2 - 0.10, 0.33, 0.05); d = np.abs(r); h -= 0.010 * pas(0.012, 0.0, d); c = melange(c, stratifie(s, v, BLANC, 6), pas(0.0, -0.004, r)); c = c * (1 - 0.4 * pas(0.007, 0.003, d))[..., None]
    k = pas(0.022, 0.018, np.abs(e - 0.050)) * (v > 0.17); c = melange(c, stratifie(s, v, ORANGE, 7), k); h += 0.003 * k; k = pas(0.018, 0.014, e); c = melange(c, brosse(s, t, ALU, True), k); h = h * (1 - k) + 0.014 * k; k = pas(0.158, 0.154, v); c = melange(c, brosse(s, t, ALU * 0.95), k); h = h * (1 - k) + 0.014 * k
    q, m = boulons(s, v, np.linspace(0.05, L - 0.05, 4), (0.022, 0.134), 0.0085, 0.003); return cuire(X, c, h + q, 1.15, 1.0, 0.12)


def grille_2(X):
    """Bouche de chauffage : aluminium à fentes oblongues."""
    s, t, H = X['s'], X['t'], X['haut']; e = np.minimum(t, H - t); c = brosse(s, t, ALU * 0.88); r = np.minimum(rect((s % 0.062), t, 0.031, H * 0.33, 0.014, 0.062, 0.013), rect(((s + 0.031) % 0.062), t, 0.031, H * 0.67, 0.014, 0.062, 0.013)); j = pas(0.002, -0.004, r) * (e > 0.03); return cuire(X, melange(c, col(22, 24, 28), j), 0.008 * (1 - j), 1.2, 1.0)


def vantail_2(X):
    """Dedans de la porte d'embarquement : stratifié blanc, bande orange, bas d'aluminium brossé."""
    s, t, L, H = X['s'], X['t'], X['larg'], X['haut']; v = 3.87 - t; c = stratifie(s, v, BLANC, 8); h = np.zeros(s.shape) + 0.010; k = pas(2.10, 2.096, v); c = melange(c, stratifie(s, v, PETROLE * 1.1, 9), k); k = pas(0.026, 0.022, np.abs(v - 2.12)); c = melange(c, stratifie(s, v, ORANGE, 7), k); h += 0.004 * k
    k = pas(1.402, 1.398, v); c = melange(c, brosse(s, v, ALU * 0.94), k); h = h * (1 - k) + 0.016 * k; b = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t)); return melange(cuire(X, c, h, 1.1, 1.0, 0.08), col(30, 29, 30), 1 - pas(0.022, 0.026, b))


# ================================================================================================ pose
def _cadre(couleur):
    def m(X):
        s, t = X['s'], X['t'] / X['haut']; c = couleur(s, X['t']); c = c * (0.84 + 0.46 * np.exp(-((t - 0.30) / 0.15) ** 2) + 0.20 * np.exp(-((t - 0.66) / 0.10) ** 2) - 0.38 * np.exp(-((t - 0.50) / 0.05) ** 2))[..., None]
        return melange(c * (1 - 0.4 * pas(0.08, 0.0, t))[..., None], col(34, 34, 38), pas(0.86, 0.90, t))
    return m


def plaque(fond, encre, lignes, bord=None, usee=0.3):
    """Plaques émaillées remises à neuf : le texte tient enfin dans la plaque (« SORTIE DE SECOURS » et les autres étaient coupés aux deux bouts)."""
    p = ImageFont.truetype(M.POLICES['etroit'], 256); cap = p.getbbox('H'); cap = cap[3] - cap[1]
    def m(X): return AVANT['plaque'](fond, encre, [(q, x, y, min(h, 0.86 * X['larg'] / X['haut'] / ((p.getlength(q) + 0.06 * 256 * len(q)) / cap))) for q, x, y, h in lignes], bord, 0.0)(X)
    return m


AVANT = {}


def _st(f): return lambda X: f(X['s'], X['t'])


def nuances_1(n):
    D = 128; n('acajou', _st(lambda s, t: chene(s, t)), 224, 224, D); n('acajou_b', _st(lambda s, t: chene(s, t, CHENE * 1.04)), 320, 32, D, bande='bords'); n('cadre_bois', _cadre(lambda s, t: chene(s, t, CHENE * 1.05)), 256, 24, D)
    n('acajou_f', _st(lambda s, t: chene(s, t, CHENE * 0.62)), 128, 96, D); n('laiton_p', _st(lambda s, t: brosse(s, t, LAITON)), 96, 96, D); n('laiton_b', _st(lambda s, t: brosse(s, t, LAITON * 0.96)), 224, 20, D, bande='bords'); n('laiton', lisse_metal(LAITON * 1.06, 0.34), 224, 24, D, bande='travers')
    n('tablette', _st(lambda s, t: chene(s, t, CHENE * 1.08, False, 0.8)), 96, 72, D); n('creme_i', _st(lin), 64, 64); n('grille', grille_1, 192, 64, D); n('bordeaux_i', _st(lambda s, t: brosse(s, t, LAITON)), 64, 64); n('rideau', _st(lambda s, t: tissu('Fabric036', s, t, 0.65, NUIT * 1.12)), 64, 64); n('opale', M.uni(col(255, 243, 220), 0.04), 32, 32)


def nuances_2(n):
    D = 128; encre = lambda s, t: stratifie(s, t, ENCRE * 1.05, 20)  # noqa: E731
    n('acajou', _st(encre), 224, 224, D); n('acajou_b', _st(lambda s, t: brosse(s, t, ALU)), 320, 32, D, bande='bords'); n('cadre_bois', _cadre(lambda s, t: brosse(s, t, ALU * 1.02)), 256, 24, D); n('acajou_f', _st(lambda s, t: stratifie(s, t, ENCRE * 0.8, 21)), 128, 96, D)
    n('laiton_p', _st(lambda s, t: brosse(s, t, ALU)), 96, 96, D); n('laiton_b', _st(lambda s, t: brosse(s, t, ALU * 0.95)), 224, 20, D, bande='bords'); n('laiton', lisse_metal(ALU * 1.10, 0.30), 224, 24, D, bande='travers')
    n('tablette', _st(lambda s, t: matiere('Terrazzo013', s, t, 0.50, 0.4) * col(250, 248, 242)), 96, 72, D); n('creme_i', _st(stratifie), 64, 64); n('grille', grille_2, 192, 64, D); n('bordeaux_i', _st(lambda s, t: tissu('Fabric077', s, t, 0.75, ORANGE)), 64, 64); n('rideau', _st(lambda s, t: tissu('Fabric077', s, t, 0.75, PETROLE * 1.15)), 64, 64); n('opale', M.uni(col(252, 252, 246), 0.03), 32, 32)


LAMPES = {1: ((1.52, 1.36, 1.10), (0.36, 0.29, 0.19)), 2: ((1.46, 1.44, 1.38), (0.34, 0.32, 0.28))}                    # lumière cuite : chaude mais plus jaune (1), blanche (2)
FINESSE = {'velours': 176, 'rideau': 128}                                                                                # points par bloc avant réglage général (sièges : 128 aujourd'hui)


def poser(v):
    """Branche la version v sur l'atelier déjà chargé."""
    g = globals()
    for nom, f in (('paroi', 'paroi'), ('plafond', 'plafond'), ('sol', 'sol'), ('velours', 'siege'), ('rideau', 'rideau'), ('porte_int', 'porte'), ('grille', 'grille'), ('porte_ext_dedans', 'vantail')): setattr(M, nom, g['%s_%d' % (f, v)])
    AVANT['plaque'] = M.plaque; M.plaque = plaque; av = I.nuances; tab = I.tablette; lam = I.lampes_de; il = atelier.Atelier.ilot

    def nuances(at): av(at); g['nuances_%d' % v](at.nuance)

    def tablette(m, f, c):                                                          # le plateau a sa matière à lui ; mêmes faces
        b = m.boite; m.boite = lambda *a, **k: b(*['tablette' if q == 'acajou' else q for q in a], **k)
        try: tab(m, f, c)
        finally: del m.boite

    def lampes_de(*a, **k): return [(*l[:5], *LAMPES[v][0 if l[1] > 4 else 1]) for l in lam(*a, **k)]

    def ilot(s, larg, haut, mat, genre='dehors', dens=None, cle=None, **k):
        for n, d in FINESSE.items(): dens = d if cle and cle.startswith(n) else dens
        return il(s, larg, haut, mat, genre, dens, cle, **k)
    I.nuances, I.tablette, I.lampes_de, atelier.Atelier.ilot = nuances, tablette, lampes_de, ilot
