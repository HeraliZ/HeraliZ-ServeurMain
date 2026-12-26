"""Meubles des magasins et de l'église (deuxième série). Aucune marque : des emballages de couleur, sans nom."""
import math

import numpy as np

from planches import (CARTON, CHENE, CHROME, DRAP, EMAIL, INOX, NOIR, NOYER, P, PAPIER, PLAST, SKAI, STRATIFIE, TISSU, TOLE, TOLE_USEE, Planche, Troue, neutre,
                      pave, photo, rayures, relief, salir, teinter, xy)

LISTE = []


def meuble(*a, **k):
    def d(f):
        LISTE.append((f, a, k))
        return f
    return d


# ==================================================================== images
COUL = [(0.60, 0.13, 0.10), (0.14, 0.27, 0.48), (0.74, 0.56, 0.16), (0.17, 0.38, 0.21), (0.70, 0.66, 0.56), (0.56, 0.30, 0.12), (0.36, 0.17, 0.32), (0.18, 0.42, 0.46)]


def _rangee(genre, graine):
    """Une rangée de produits vue de face : conserves, paquets ou bouteilles ; quelques trous."""
    def f(h, w):
        u, v = xy(h, w)
        a = P.plat(h, w, (0.050, 0.052, 0.056)) * (0.7 + 0.8 * v)[..., None]
        r = np.random.default_rng(graine)
        x, k = 0.008, w / h
        c = np.array(COUL[int(r.integers(len(COUL)))])
        reste = 0
        while x < 0.965:
            if reste == 0:
                c, reste = np.array(COUL[int(r.integers(len(COUL)))]), int(r.integers(2, 5))
                fz = r.random()
            reste -= 1
            if genre == "conserves":
                l, ht = 0.66 / k, 0.72
            elif genre == "paquets":
                l, ht = (0.50 + 0.20 * fz) / k, 0.80 + 0.14 * fz
            else:
                l, ht = 0.36 / k, 0.90
            l = min(l, 0.995 - x)
            if r.random() < 0.13:
                x += l
                continue
            y0 = 1 - ht
            s = (u - x) / l
            m = (s > 0.03) & (s < 0.97) & (v > y0)
            if genre == "conserves":
                cyl = np.clip(0.42 + 0.80 * np.clip(np.sin(np.pi * np.clip(s, 0, 1)), 0, 1) ** 0.8 + 0.22 * np.exp(-((s - 0.32) / 0.07) ** 2), 0, 1.5)
                b = np.where(((v < y0 + 0.07) | (v > 0.95))[..., None], np.array((0.62, 0.64, 0.65)), c)
                b = np.where(((v > y0 + 0.34) & (v < y0 + 0.60))[..., None], np.array((0.80, 0.77, 0.66)), b)
                b = np.where((np.hypot((s - 0.5) * l * k, v - y0 - 0.47) < 0.10)[..., None], c * 0.8, b)
                b = b * cyl[..., None]
            elif genre == "paquets":
                b = np.ones((h, w, 3)) * c
                b = np.where(((v > y0 + 0.16) & (v < y0 + 0.44))[..., None], np.array((0.82, 0.79, 0.68)), b)
                b = np.where(((np.abs(s - 0.5) < 0.30) & (np.abs(v - y0 - 0.30) < 0.045))[..., None], c * 0.65, b)
                b = np.where((np.hypot((s - 0.5) * l * k, v - y0 - 0.63) < 0.12)[..., None], np.clip(c * 0.5 + 0.35, 0, 1), b)
                b = b * (0.86 + 0.22 * (s < 0.90) - 0.30 * (s > 0.955))[..., None]
            else:
                goulot = (v < y0 + 0.30)
                m = m & (~goulot | (np.abs(s - 0.5) < 0.17 + 0.32 * P.lisse(y0 + 0.20, y0 + 0.31, v)))
                cyl = np.clip(0.40 + 0.75 * np.sin(np.pi * np.clip(s, 0, 1)) + 0.5 * np.exp(-((s - 0.30) / 0.06) ** 2), 0, 1.7)
                b = np.where((v < y0 + 0.07)[..., None], np.array((0.68, 0.66, 0.60)), c * 0.62)
                b = np.where(((v > y0 + 0.44) & (v < y0 + 0.72))[..., None], np.array((0.82, 0.80, 0.72)), b)
                b = np.where(((v > y0 + 0.54) & (v < y0 + 0.60))[..., None], c * 0.8, b)
                b = b * cyl[..., None]
            a[m] = np.clip(b, 0, 1)[m]
            x += l
        return salir(a, graine + 1, 0.12)
    return f


def _reglette(h, w):
    """Nez d'étagère : profil clair, étiquettes de prix (sans chiffres lisibles)."""
    u, v = xy(h, w)
    a = P.plat(h, w, (0.68, 0.69, 0.69)) * (1.12 - 0.35 * v)[..., None]
    r = np.random.default_rng(601)
    for x in (0.06, 0.27, 0.43, 0.68, 0.84):
        c = (0.86, 0.80, 0.42) if r.random() < 0.35 else (0.88, 0.87, 0.82)
        a = pave(a, x, 0.12, 0.115, 0.76, teinte=c, ombre=0.4, e=h * 0.06)
        a = pave(a, x + 0.018, 0.30, 0.06, 0.34, teinte=(0.20, 0.20, 0.22), ombre=0, e=1)
    return salir(a, 602, 0.12)


def _fond_perfore(h, w):
    """Fond d'étagère en tôle perforée. Neutre."""
    u, v = xy(h, w)
    a = P.peinture(h, w, (0.78, 0.78, 0.76), 611, 0.02)
    t = np.maximum(np.abs((u * 14) % 1 - 0.5) / 14 * w, np.abs((v * 14 * h / w) % 1 - 0.5) / 14 * w)
    a = a * (1 - 0.72 * P.plein(t - w / 70, 1.2))[..., None]
    return salir(a, 612, 0.16)


def _vitrine(h, w):
    """Deux portes vitrées d'armoire froide : clayettes vides, une bouteille oubliée, buée sale, reflets."""
    u, v = xy(h, w)
    k = w / h
    a = P.plat(h, w, (0.40, 0.43, 0.43)) * (0.50 + 0.45 * P.lisse(0, 0.12, np.minimum(u, 1 - u)))[..., None] * (1.05 - 0.35 * v)[..., None]
    r = np.random.default_rng(621)
    for i in range(5):
        y = 0.17 + i * 0.185
        a = a * (1 - 0.30 * np.exp(-((v - y - 0.035) / 0.022) ** 2) * (v > y))[..., None]
        m = ((np.abs((u * 46) % 1 - 0.5) < 0.16) & (np.abs(v - y) < 0.011)) | (np.abs(v - y - 0.012) < 0.004)
        a = P.meler(a, (0.72, 0.75, 0.75), m.astype(np.float32) * 0.9)
    def bout(a, x, sol, l, ht, c):
        s = np.clip(0.55 + 0.8 * np.exp(-(((u - x) / l - 0.32) / 0.14) ** 2), 0, 1.4)
        a = P.meler(a, np.clip(np.array(c) * s[..., None], 0, 1), P.plein(P.d_rect(u * k, v, (x + l / 2) * k, sol - ht * 0.36, l * k, ht * 0.72, l * k * 0.25), 0.004))
        return P.meler(a, np.clip(np.array(c) * 0.9 * s[..., None], 0, 1), P.plein(P.d_rect(u * k, v, (x + l / 2) * k, sol - ht * 0.82, l * k * 0.38, ht * 0.34, 0.002), 0.004))
    a = bout(a, 0.17, 0.535, 0.05, 0.125, (0.18, 0.36, 0.24))
    a = bout(a, 0.70, 0.72, 0.05, 0.115, (0.52, 0.30, 0.10))
    a = pave(a, 0.60, 0.855, 0.14, 0.055, teinte=(0.62, 0.56, 0.44), ombre=0.4, e=w * 0.006)
    # buée et poussière, plus marquées en bas et dans les coins
    b = P.lisse(0.40, 0.85, P.bruit(h, w, w / 3, 622, 4) + 0.25 * v) * 0.30
    a = P.meler(a, (0.62, 0.66, 0.65), b)
    z = (u * k + v * 0.75) % 1.1
    a = a + 0.13 * np.exp(-((z - 0.30) / 0.045) ** 2)[..., None] + 0.08 * np.exp(-((z - 0.42) / 0.014) ** 2)[..., None] + 0.11 * np.exp(-((z - 0.90) / 0.055) ** 2)[..., None]
    # cadres noirs des deux portes
    d = np.minimum(np.minimum(np.abs(u - 0.0), np.abs(u - 0.5)), np.abs(1 - u)) * k
    d2 = np.minimum(v, 1 - v)
    cad = P.plein(np.minimum(d - 0.020, d2 - 0.022), 0.004)
    a = P.meler(a, np.array((0.115, 0.120, 0.125)) * (1 + 0.6 * np.exp(-((d - 0.017) / 0.003) ** 2))[..., None], cad)
    return np.clip(a, 0, 1)


def _bandeau_froid(h, w):
    """Bandeau : bleu passé, trois flocons clairs."""
    u, v = xy(h, w)
    k = w / h
    a = P.plat(h, w, (0.13, 0.27, 0.42)) * (1.15 - 0.3 * v)[..., None]
    for cx in (0.38, 0.5, 0.62):
        x, y = (u - cx) * k, v - 0.5
        r, t = np.hypot(x, y), np.arctan2(y, x)
        q = np.abs(((t / (math.pi / 3)) + 0.5) % 1 - 0.5) * (math.pi / 3)
        s, d = r * np.cos(q), r * np.sin(q)
        R = 0.30 if cx == 0.5 else 0.20
        m = P.plein(np.maximum(d - 0.022, s - R), 0.02)
        for b in (0.55, 0.80):
            m = np.maximum(m, P.plein(np.maximum(np.abs((s - R * b) - d * 0.9) - 0.022, d - R * 0.28), 0.02))
        a = P.meler(a, (0.82, 0.88, 0.90), m)
    return salir(relief(a, h * 0.08), 631, 0.16)


def _caisse_haut(h, w):
    """Clavier et petit afficheur de la caisse."""
    a = P.plat(h, w, (0.20, 0.205, 0.215))
    a = pave(a, 0.08, 0.06, 0.84, 0.17, teinte=(0.075, 0.105, 0.085), saillie=False, e=h * 0.02)
    for i in range(6):
        for j in range(5):
            c = (0.62, 0.62, 0.60) if i < 4 else [(0.24, 0.42, 0.28), (0.60, 0.46, 0.16), (0.56, 0.18, 0.14), (0.34, 0.36, 0.40), (0.24, 0.42, 0.28)][j]
            a = pave(a, 0.08 + i * 0.143, 0.29 + j * 0.135, 0.118, 0.105, teinte=c, e=h * 0.016, r=0.01)
    return salir(a, 641, 0.12)


def _scanner(h, w):
    """Vitre du lecteur : croix rouge sombre sous un verre noir, cadre d'inox."""
    u, v = xy(h, w)
    a = P.brosse(h, w, 651, P.ACIER, 0.62, 0.05)
    b = P.plat(h, w, (0.045, 0.020, 0.022))
    m = np.maximum(P.trait((u - 0.5) + (v - 0.5) * 0.8, 0.02, 0.01), P.trait((u - 0.5) - (v - 0.5) * 0.8, 0.02, 0.01))
    b = P.meler(b, (0.42, 0.05, 0.05), m)
    z = u + v * 0.7
    b = b + 0.12 * np.exp(-((z - 0.6) / 0.06) ** 2)[..., None]
    return pave(a, 0.12, 0.14, 0.76, 0.72, b, saillie=False, e=w * 0.02, r=0.02)


def _maille(h, w):
    """Panier de chariot : fils soudés, un sur quatre plus gros (troué)."""
    u, v = xy(h, w)
    nx, ny = 14, 9
    fx, fy = np.abs((u * nx) % 1 - 0.5), np.abs((v * ny) % 1 - 0.5)
    vx, hy = fx > 0.40, fy > 0.40
    bord = np.minimum(np.minimum(u, 1 - u) * w / h, np.minimum(v, 1 - v)) < 0.035
    al = (vx | hy | bord).astype(np.float32)
    a = P.plat(h, w, (0.52, 0.535, 0.545)) * np.where(vx, 0.75 + 0.55 * (fx - 0.40) / 0.10, 0.70 + 0.6 * (fy - 0.40) / 0.10)[..., None]
    a = np.where(bord[..., None], np.array((0.66, 0.675, 0.685)), a)
    return np.clip(a, 0, 1), al


def _habit(genre):
    """Vêtement sur cintre, vu de côté du portant (troué, neutre) : veste, chemise ou robe."""
    def f(h, w):
        u, v = xy(h, w)
        x = np.abs(u - 0.5)
        ep = 0.05 + 0.36 * P.lisse(0.02, 0.17, v)                     # épaules tombantes
        if genre == "robe":
            corps = np.where(v < 0.42, 0.26 - 0.05 * P.lisse(0.18, 0.40, v), 0.21 + 0.24 * P.lisse(0.42, 1.0, v))
            fin = 0.985 - 0.02 * np.cos(u * 40)
            manche = np.zeros_like(u, bool)
        else:
            corps = np.full_like(u, 0.29)
            fin = np.full_like(u, 0.72 if genre == "chemise" else 0.80)
            manche = (x < 0.29 + 0.17 * P.lisse(0.10, 0.45, v)) & (x > 0.27 + 0.11 * P.lisse(0.18, 0.50, v)) & (v < (0.62 if genre == "chemise" else 0.76)) & (v > 0.10)
        al = (((x < np.minimum(ep, corps)) & (v < fin)) | (manche & (x < ep + 0.12))) & (v > 0.03)
        al &= ~((np.hypot(x * w / h, v - 0.028) < 0.045))
        plis = 0.09 * np.sin(u * 30 + 2.5 * np.sin(v * 6)) * P.lisse(0.15, 0.5, v)
        a = 0.80 + plis - 0.16 * (np.abs(x - corps) < 0.012) - 0.12 * P.lisse(0.20, 0.45, x)
        if genre != "robe":
            a = a - 0.30 * P.trait(u - 0.5, 0.012, 0.008) * (v > 0.10)
            for i in range(6):
                a = a - 0.42 * P.plein(np.hypot((u - 0.525) * w, (v - 0.18 - i * 0.10) * h) - w * 0.013, 1.2)
            for s in (-1, 1):                                        # col
                a = a - 0.26 * P.trait((u - 0.5) * s - 0.02 - (v - 0.05) * 0.9, 0.014, 0.01) * (v < 0.16) * (v > 0.04)
            if genre == "veste":
                for s in (-1, 1):
                    q = P.d_rect(u, v, 0.5 + s * 0.155, 0.585, 0.17, 0.11, 0.01)
                    a = a - 0.24 * P.trait(q, 0.012, 0.008) - 0.05 * P.plein(q, 0.01)
        else:
            a = a - 0.24 * P.trait(v - 0.40, 0.016, 0.008)
        return np.repeat(np.clip(a, 0, 1)[..., None], 3, 2) * (1 + P.grain(h, w, 661, 0.7)[..., None] * 0.015), al.astype(np.float32)
    return Troue(f)


def _cierge(h, w):
    """Cire (tour complet) : coulures, plus claire en haut."""
    u, v = xy(h, w)
    a = P.rampe(1 - v, [(0, (0.70, 0.62, 0.45)), (1, (0.93, 0.88, 0.73))])
    r = np.random.default_rng(671)
    for _ in range(7):
        x, l, e = r.random(), 0.25 + 0.6 * r.random(), 0.03 + 0.03 * r.random()
        d = np.minimum(np.abs(u - x), 1 - np.abs(u - x))
        m = P.plein(np.maximum(d - e, v - l), 0.03)
        a = a * (1 - 0.18 * np.exp(-((d - e) / 0.02) ** 2) * (v < l))[..., None]
        a = P.meler(a, (0.95, 0.90, 0.77), m * 0.7)
    return np.clip(a * (0.86 + 0.18 * np.cos((u - 0.2) * 2 * math.pi))[..., None], 0, 1)


def _joue_banc(h, w):
    """Joue de banc d'église : panneau mouluré, petite croix incisée."""
    a = teinter(photo("Wood076", h, w, 40, 300, 420, tourne=True), (0.225, 0.135, 0.080))
    u, v = xy(h, w)
    a = pave(a, 0.17, 0.20, 0.66, 0.66, a * 0.92, ombre=0.75, e=w * 0.03, saillie=False)
    a = pave(a, 0.23, 0.25, 0.54, 0.56, a * 1.10, ombre=0.6, e=w * 0.03)
    c = np.maximum(P.plein(np.maximum(np.abs(u - 0.5) - 0.030, np.abs(v - 0.52) - 0.17), 0.01), P.plein(np.maximum(np.abs(u - 0.5) - 0.13, np.abs(v - 0.46) - 0.022), 0.01))
    a = a * (1 - 0.55 * c)[..., None] + 0.10 * np.roll(c, int(h * 0.012), 0)[..., None] * (1 - c)[..., None]
    return salir(np.clip(a, 0, 1), 681, 0.10)


magasin = Planche("magasin", 512, 384)
CONSERVES = magasin("conserves", 104, 32, _rangee("conserves", 701), fit=True, S=4)
PAQUETS = magasin("paquets", 104, 40, _rangee("paquets", 703), fit=True, S=4)
PAQUETS2 = magasin("paquets2", 104, 40, _rangee("paquets", 719), fit=True, S=4)
BOUTEILLES = magasin("bouteilles", 104, 40, _rangee("bouteilles", 707), fit=True, S=4)
REGLETTE = magasin("reglette", 104, 8, _reglette, fit=True, S=4)
PERFORE = magasin("fond_perfore", 88, 88, _fond_perfore, fit=True)
VITRINE = magasin("vitrine", 176, 152, _vitrine, fit=True)
BANDEAU = magasin("bandeau_froid", 176, 20, _bandeau_froid, fit=True, S=4)
CLAVIER = magasin("clavier_caisse", 44, 44, _caisse_haut, fit=True, S=4)
SCANNER = magasin("scanner", 40, 40, _scanner, fit=True, S=4)
MAILLE = magasin("maille", 112, 72, Troue(_maille), fit=True, S=4)
VESTE = magasin("veste", 52, 88, _habit("veste"), fit=True)
CHEMISE = magasin("chemise", 52, 88, _habit("chemise"), fit=True)
ROBE = magasin("robe", 52, 88, _habit("robe"), fit=True)
CIERGE = magasin("cierge", 40, 40, _cierge, fit=True, S=4)
JOUE = magasin("joue_banc", 60, 88, _joue_banc, fit=True)
magasin.ranger()

GRIS_R, LAITON = (0.72, 0.74, 0.74), (0.90, 0.66, 0.34)


# ==================================================================== modèles
def _rayon(m, plein=True, H=30.0):
    """Rayon de grande surface : socle, fond perforé, quatre tablettes. Se met côte à côte."""
    m.b(0, 0, 1.0, 16, 2.6, 13.6, TOLE, sauf="b", teinte=GRIS_R, f=(TOLE, (0.45, 0.47, 0.48)))
    for x in (0.0, 15.4):                                             # montants
        m.b(x, 2.6, 0.6, x + 0.6, H, 2.0, TOLE, sauf="b", teinte=(0.50, 0.52, 0.53))
    for k in range(2):
        y0, y1 = 2.6 + k * (H - 2.6) / 2, 2.6 + (k + 1) * (H - 2.6) / 2
        m.q([(0.6, y0, 1.8), (15.4, y0, 1.8), (15.4, y1, 1.8), (0.6, y1, 1.8)], PERFORE, (0.86, 0.87, 0.86))
    m.q([(15.4, 2.6, 0.9), (0.6, 2.6, 0.9), (0.6, H, 0.9), (15.4, H, 0.9)], TOLE, GRIS_R)


def _tablette(m, y, p=11.0, x0=0.03, x1=15.97):
    m.b(x0, y, 1.8, x1, y + 0.45, 1.8 + p, TOLE, sauf="af", teinte=GRIS_R)
    m.b(x0, y - 0.45, 1.8 + p, x1, y + 0.65, 1.8 + p + 0.35, PLAST, sauf="a", teinte=(0.80, 0.81, 0.80), f=REGLETTE)


def _produits(m, tex, y, h, z0, z1, x0=0.3, x1=15.7, dessus=(0.42, 0.38, 0.32)):
    """Une rangée : l'image des produits devant et sur les deux côtés (vus au bout d'une allée)."""
    m.b(x0, y, z0, x1, y + h, z1, CARTON, sauf="badg", teinte=dessus, f=tex)
    k = (z1 - z0) / (x1 - x0)
    for x, u0, u1, p in ((x0, 0.02, 0.02 + k, (z0, z1)), (x1, 0.98 - k, 0.98, (z1, z0))):
        m.q([(x, y, p[0]), (x, y, p[1]), (x, y + h, p[1]), (x, y + h, p[0])], tex, (0.86, 0.86, 0.86), uv=[tex.abs(u0, 1), tex.abs(u1, 1), tex.abs(u1, 0), tex.abs(u0, 0)])


@meuble("rayon_magasin", 1, 2, 1, son="metal", boites=[(0, 0, 0.6, 16, 30, 13.8)])
def rayon_magasin(m):
    """Rayon garni : conserves, paquets, bouteilles, étiquettes de prix ; quelques trous. Se met côte à côte."""
    _rayon(m)
    _produits(m, BOUTEILLES, 2.6, 5.6, 4.4, 12.6)
    for y, t, h, z in ((10.2, CONSERVES, 4.4, 12.2), (16.4, PAQUETS, 5.4, 11.9), (23.2, PAQUETS2, 5.4, 11.6)):
        _tablette(m, y)
        _produits(m, t, y + 0.45, h, 4.2, z)


@meuble("rayon_magasin_vide", 1, 2, 1, son="metal", boites=[(0, 0, 0.6, 16, 30, 13.8)])
def rayon_magasin_vide(m):
    """Le même, pillé : une tablette de travers, une boîte et un carton oubliés."""
    _rayon(m)
    _tablette(m, 10.2)
    _tablette(m, 23.2)
    with m.t(pivot=(0.6, 16.4, 2), rz=-9, rx=3):
        _tablette(m, 16.4, 10.6, 0.7, 15.2)
    m.cyl(4.2, 10.65, 8.6, 1.35, 13.6, 8, PLAST, teinte=(0.58, 0.15, 0.12), dessus=INOX)
    with m.t(x=11.2, y=3.95, z=9.6, rz=90, ry=30):
        m.cyl(0, -1.6, 0, 1.35, 1.4, 8, PLAST, teinte=(0.22, 0.38, 0.26), dessus=INOX, dessous=True)
    with m.t(pivot=(4, 2.6, 7), ry=17):
        m.b(1.8, 2.6, 4.6, 7.4, 6.0, 9.4, CARTON, sauf="b")
    m.q([(8.6, 23.72, 11.6), (12.2, 23.72, 12.2), (12.8, 23.72, 7.8), (9.2, 23.72, 7.2)], PAPIER)


@meuble("rayon_magasin_tombe", 1, 1, 2, son="metal", boites=[(0, 0, -15, 16, 11.5, 4), (0, 0, 4, 16, 2.5, 13)])
def rayon_magasin_tombe(m):
    """Rayon tombé sur le dos : tablettes à la verticale, paquets et boîtes pêle-mêle entre elles, d'autres roulés devant."""
    G2 = (0.62, 0.64, 0.64)
    R, V, B, O = (0.60, 0.16, 0.12), (0.22, 0.40, 0.26), (0.18, 0.31, 0.50), (0.72, 0.52, 0.20)
    with m.t(pivot=(8, 0, 0), ry=2, ech=0.965):
        # fond perforé au sol, montants, socle au fond
        m.b(0.6, 0.2, -12.6, 15.4, 0.8, 11.8, TOLE, sauf="b", teinte=GRIS_R, h=(PERFORE, (0.80, 0.81, 0.80)))
        for x in (0.0, 15.4):
            m.b(x, 0, -12.4, x + 0.6, 1.5, 12.2, TOLE, sauf="ba", teinte=(0.50, 0.52, 0.53))
        m.b(0, 0.4, -15.0, 16, 12.6, -12.4, TOLE, sauf="b", teinte=GRIS_R)
        for z, r in ((-5.6, 0), (3.2, 9)):
            with m.t(pivot=(8, 0.8, z), rx=r):
                m.b(0.1, 0.8, z, 15.9, 11.2, z + 0.45, TOLE, sauf="bh", teinte=G2)
                m.b(0.1, 11.2, z - 0.55, 15.9, 11.6, z + 0.60, PLAST, sauf="b", teinte=(0.80, 0.81, 0.80), h=REGLETTE)
        with m.t(pivot=(8, 1, 9), y=0.05, rx=-3, ry=-7):                              # troisième tablette arrachée, à plat
            m.b(1.2, 0.9, 4.6, 15.2, 1.35, 13.0, TOLE, sauf="b", teinte=G2)
        def paquet(x, y, z, l, h, p, ry, rz, rx, c):
            with m.t(x=x, y=y, z=z, ry=ry, rz=rz, rx=rx):
                m.b(-l / 2, 0, -p / 2, l / 2, h, p / 2, CARTON, sauf="b", teinte=c)
                m.q([(-l / 2, h * 0.42, p / 2 + 0.03), (l / 2, h * 0.42, p / 2 + 0.03), (l / 2, h * 0.74, p / 2 + 0.03), (-l / 2, h * 0.74, p / 2 + 0.03)], PLAST, (0.96, 0.92, 0.78))
        def conserve(x, y, z, ry, rx, c):
            with m.t(x=x, y=y, z=z, ry=ry, rx=rx):
                m.cyl(0, -1.4, 0, 1.2, 1.4, 6, PLAST, teinte=c, dessus=INOX, dessous=INOX)
        paquet(4.4, 0.8, -9.2, 4.4, 9.4, 2.4, 20, 8, 0, O)
        paquet(10.8, 0.8, -9.0, 5.0, 8.2, 2.4, -14, -9, 0, V)
        paquet(4.6, 0.8, -1.4, 4.8, 9.0, 2.2, 14, -7, 0, B)
        paquet(10.8, 0.8, -1.2, 4.6, 7.4, 2.4, -18, 10, 0, R)
        paquet(11.0, 1.4, 9.4, 4.4, 6.0, 2.0, 32, 0, -84, O)
        conserve(4.4, 2.6, 9.4, 70, 90, V)
    conserve(10.6, 1.2, 13.4, 100, 90, R)
    conserve(6.2, 1.2, 14.2, 25, 90, B)


@meuble("caisse_supermarche", 2, 1, 1, son="metal", boites=[(0, 0, 2.4, 32, 12, 14), (22, 12, 3, 29, 16, 8)])
def caisse_supermarche(m):
    """Caisse : tapis noir, lecteur, clavier et écran, terminal de paiement, séparateur."""
    H = 11.4
    m.b(0.8, 0, 3.4, 31.2, 1.2, 12.8, NOIR, sauf="hb")
    m.b(0.2, 1.2, 2.6, 31.8, H - 1.0, 13.8, TOLE, sauf="hb", teinte=(0.74, 0.76, 0.76), f=(STRATIFIE, (0.86, 0.85, 0.80)))
    m.b(0.2, 5.4, 13.8, 31.8, 7.0, 14.15, PLAST, sauf="ab", teinte=(0.17, 0.34, 0.46))              # bande de couleur
    m.b(0.0, H - 1.0, 2.2, 32.0, H, 14.4, INOX, sauf="b", teinte=(0.92, 0.93, 0.93))
    # tapis
    m.b(1.2, H, 3.6, 18.4, H + 0.35, 13.0, NOIR, sauf="b", teinte=(1, 1, 1))
    m.b(1.2, H, 13.1, 18.4, H + 1.0, 13.7, INOX, sauf="b")
    with m.t(pivot=(11, H, 8), ry=8):
        m.b(10.4, H + 0.35, 4.6, 11.3, H + 1.3, 12.0, PLAST, sauf="b", teinte=(0.62, 0.47, 0.16))
    # lecteur
    m.q([(18.9, H + 0.05, 12.4), (22.9, H + 0.05, 12.4), (22.9, H + 0.05, 8.0), (18.9, H + 0.05, 8.0)], SCANNER)
    # caisse : tiroir, clavier incliné, écran sur pied
    m.b(23.2, H, 3.0, 29.8, H + 1.7, 9.4, PLAST, sauf="b", teinte=(0.27, 0.28, 0.30))
    m.q([(23.6, H + 1.75, 9.2), (28.4, H + 1.75, 9.2), (28.4, H + 2.9, 5.2), (23.6, H + 2.9, 5.2)], CLAVIER)
    m.b(23.6, H + 1.7, 4.6, 28.4, H + 2.88, 5.2, PLAST, sauf="bf", teinte=(0.24, 0.25, 0.27))
    m.b(25.7, H + 1.7, 3.6, 26.5, H + 3.0, 4.3, PLAST, sauf="b", teinte=(0.24, 0.25, 0.27))
    with m.t(pivot=(26, H + 4, 4), rx=-10):
        m.b(23.0, H + 2.4, 3.4, 29.2, H + 4.9, 4.1, PLAST, teinte=(0.20, 0.21, 0.23), f=(PLAST, (0.055, 0.065, 0.070)))
    with m.t(pivot=(30.5, H, 11), ry=-14, rx=0):                                       # terminal de paiement
        m.b(29.6, H, 10.2, 31.4, H + 0.9, 13.4, PLAST, sauf="b", teinte=(0.30, 0.31, 0.33), h=CLAVIER)


@meuble("vitrine_refrigeree", 2, 2, 1, son="metal", boites=[(0.2, 0, 1, 31.8, 31, 13)])
def vitrine_refrigeree(m):
    """Armoire froide à deux portes vitrées, éteinte et presque vide, bandeau à flocons sans marque."""
    B = (0.86, 0.89, 0.90)
    m.b(0.8, 0, 1.6, 31.2, 1.4, 11.8, NOIR, sauf="hb")
    m.b(0.3, 1.4, 1.0, 31.7, 30.6, 12.0, TOLE, sauf="fb", teinte=B)
    m.b(0.3, 1.4, 12.0, 31.7, 3.6, 12.8, TOLE, sauf="a", teinte=(0.56, 0.59, 0.60))
    m.b(0.3, 27.2, 12.0, 31.7, 30.6, 12.9, PLAST, sauf="a", teinte=(0.22, 0.38, 0.54), f=BANDEAU)
    m.q([(0.3, 3.6, 12.2), (31.7, 3.6, 12.2), (31.7, 27.2, 12.2), (0.3, 27.2, 12.2)], VITRINE)
    for x in (0.3, 31.2):
        m.b(x, 3.6, 12.0, x + 0.5, 27.2, 12.8, TOLE, sauf="ahb", teinte=B)
    for x in (14.2, 17.0):
        m.b(x, 11.0, 12.2, x + 0.8, 19.0, 13.3, INOX, sauf="a")


@meuble("chariot_courses", 1, 1, 1, rendu="cutout_mipped", son="metal", boites=[(2, 0, 1.5, 14, 14, 15)])
def chariot_courses(m):
    """Chariot de courses : panier en fil d'acier, poignée de plastique bleu, siège replié, roulettes."""
    # panier : devant plus étroit et plus bas
    A0, A1, B0, B1 = (2.4, 2.6), (13.6, 2.6), (3.6, 14.6), (12.4, 14.6)              # (x, z) derrière gauche, derrière droite, devant gauche, devant droite
    yb0, yb1, yh0, yh1 = 6.4, 6.9, 13.2, 11.6                                          # bas et haut, derrière puis devant
    r = 0.6                                                                            # resserré vers le bas
    p = {"abg": (A0[0] + r, yb0, A0[1] + 0.8), "abd": (A1[0] - r, yb0, A1[1] + 0.8), "ahg": (A0[0], yh0, A0[1]), "ahd": (A1[0], yh0, A1[1]),
         "bbg": (B0[0] + r, yb1, B0[1] - 1.0), "bbd": (B1[0] - r, yb1, B1[1] - 1.0), "bhg": (B0[0], yh1, B0[1]), "bhd": (B1[0], yh1, B1[1])}
    for q in (("abg", "bbg", "bhg", "ahg"), ("bbd", "abd", "ahd", "bhd"), ("bbg", "bbd", "bhd", "bhg"), ("abd", "abg", "ahg", "ahd"), ("bbg", "abg", "abd", "bbd")):
        m.q([p[k] for k in q], MAILLE, double=True, libre=True)
    # rebord, châssis
    up = lambda k: tuple(np.array(p[k]) + (0, 0.05, 0))
    m.tube([up("ahg"), up("bhg"), up("bhd"), up("ahd")], 0.28, CHROME, n=4)
    for x, xb in ((3.2, 3.2), (12.8, 12.8)):
        m.tube([(x, 13.4, 2.4), (x, 2.2, 2.4), (x, 2.0, 13.4)], 0.34, CHROME, n=4)
        for z in (2.6, 13.2):
            m.b(x - 0.32, 0, z - 0.70, x + 0.32, 1.35, z + 0.70, NOIR, sauf="b")
            m.b(x - 0.42, 1.0, z - 0.32, x + 0.42, 2.0, z + 0.32, INOX, sauf="hb")
    m.b(3.5, 1.85, 5.0, 12.5, 2.2, 13.0, INOX, sauf="dg", teinte=(0.72, 0.73, 0.74))
    # poignée
    m.b(1.9, 13.4, 1.5, 14.1, 14.4, 2.5, PLAST, teinte=(0.14, 0.31, 0.50))
    with m.t(pivot=(8, 7, 3.6), rx=-9):
        m.b(4.0, 7.8, 3.4, 12.0, 12.4, 3.75, PLAST, teinte=(0.17, 0.35, 0.54))


@meuble("portant_vetements", 2, 2, 1, rendu="cutout_mipped", son="metal", boites=[(1, 0, 3, 31, 2, 13), (2, 8, 4.5, 30, 28, 11.5)], traverse=False)
def portant_vetements(m):
    """Portant de boutique : barre chromée, vestes, chemises et robe sur cintres, un cintre nu, une chemise au sol."""
    z = 8.0
    for x in (2.0, 30.0):
        m.tube([(x, 1.4, z), (x, 27.6, z)], 0.42, CHROME, n=4)
        m.b(x - 0.5, 0.6, 2.8, x + 0.5, 1.5, 13.2, INOX, sauf="b")
        for zz in (3.4, 12.6):
            m.b(x - 0.4, 0, zz - 0.6, x + 0.4, 0.62, zz + 0.6, NOIR, sauf="hb")
    m.b(2.2, 27.4, z - 0.38, 29.8, 28.1, z + 0.38, CHROME, sauf="dg")
    m.b(2.5, 0.95, z - 0.3, 29.5, 1.42, z + 0.3, INOX, sauf="dg")
    # vêtements : pendus en travers de la barre, un peu tournés ; deux faces et l'épaisseur de la manche
    habits = [(4.4, VESTE, (0.24, 0.27, 0.22), 8, 16.0, 1.0), (7.0, CHEMISE, (0.70, 0.72, 0.74), -6, 15.6, 0.5), (9.4, VESTE, (0.34, 0.21, 0.14), 4, 16.4, 1.1), (12.2, ROBE, (0.56, 0.17, 0.15), -9, 19.5, 0.6),
              (15.4, CHEMISE, (0.24, 0.36, 0.52), 10, 15.6, 0.5), (18.2, VESTE, (0.16, 0.18, 0.23), -4, 16.4, 1.1), (24.6, CHEMISE, (0.64, 0.52, 0.30), 14, 15.6, 0.5)]
    for x, tex, c, r, ht, e in habits:
        with m.t(x=x, y=0, z=z, ry=90 + r):
            l, y1 = 4.9, 26.0
            q = lambda d, s: [(-l * s, y1 - ht, d), (l * s, y1 - ht, d), (l * s, y1, d), (-l * s, y1, d)]
            m.q(q(e / 2, 1), tex, c, libre=True)
            m.q(q(-e / 2, -1), tex, tuple(v * 0.86 for v in c), libre=True)
            for s in (-1, 1):                                        # tranche de l'épaule et de la manche
                if tex is not ROBE:
                    a = [(s * l * 0.86, y1 - ht * 0.60, e / 2 * s), (s * l * 0.86, y1 - ht * 0.60, -e / 2 * s), (s * l * 0.62, y1 - 2.4, -e / 2 * s), (s * l * 0.62, y1 - 2.4, e / 2 * s)]
                    m.q(a, TISSU, tuple(v * 0.9 for v in c), libre=True)
            m.b(-0.1, y1 - 0.6, -0.1, 0.1, 27.5, 0.1, CHROME, sauf="hb")
    with m.t(x=21.6, y=25.6, z=z, ry=78):                                              # cintre nu
        m.tube([(-3.6, -1.6, 0), (0, 0.6, 0), (3.6, -1.6, 0), (-3.6, -1.6, 0)], 0.16, NOYER, n=3, teinte=(1.6, 1.4, 1.2) and (1, 1, 1))
        m.b(-0.1, 0.5, -0.1, 0.1, 1.9, 0.1, CHROME, sauf="hb")
    m.q([(18.6, 0.12, 14.2), (26.0, 0.12, 15.2), (27.0, 0.12, 7.0), (19.4, 0.12, 6.0)], CHEMISE, (0.60, 0.60, 0.58), libre=True)


@meuble("mannequin", 1, 2, 1, son="plastique", boites=[(3.5, 0, 4, 12.5, 30.6, 12)])
def mannequin(m):
    """Mannequin de vitrine sans visage, encore habillé d'un manteau camel ; une manche pend, vide."""
    C, M, OM = (0.93, 0.89, 0.82), (0.66, 0.46, 0.255), (0.42, 0.29, 0.165)
    n = 8
    def anneau(y, rx, rz, dx=0.0, dz=0.0):
        return [(8 + dx + rx * math.cos(2 * math.pi * (i + 0.5) / n), y, 7.6 + dz - rz * math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    def membre(pts, k=6, mat=PLAST, c=C, bout=False):
        """Membre : (x, y, z, rayon) de bout en bout."""
        r = [[(x + q * math.cos(2 * math.pi * i / k), y, z - q * math.sin(2 * math.pi * i / k)) for i in range(k)] for x, y, z, q in pts]
        for a, b in zip(r, r[1:]):
            m.anneau(a, b, mat, teinte=c)
        if bout:
            m.disque(r[0], mat, teinte=c, dessous=True)
    m.cyl(8, 0, 7.6, 4.4, 0.55, 8, INOX, r2=4.2)
    # jambes et pieds
    for x, z in ((6.5, 7.9), (9.5, 8.6)):
        m.b(x - 0.75, 0.55, z - 1.0, x + 0.75, 1.5, z + 2.2, PLAST, sauf="b", teinte=C)
        membre([(x, 1.4, z, 0.74), (x + (8 - x) * 0.06, 5.6, z - 0.2, 1.05), (x + (8 - x) * 0.16, 12.2, 7.7, 1.36)], 5)
    # manteau : évasé, col relevé, pan croisé et boutons
    prof = [(10.6, 3.85, 2.75, 0.05), (18.4, 2.80, 2.0, 0.05), (23.2, 3.35, 1.85, 0.05), (24.5, 2.55, 1.45, 0.0), (25.3, 1.35, 1.20, 0.0)]
    r = [anneau(y, a, b, 0, d) for y, a, b, d in prof]
    for a, b in zip(r, r[1:]):
        m.anneau(a, b, TISSU, teinte=M)
    m.disque(anneau(11.0, 3.8, 2.7, 0, 0.05), TISSU, teinte=(0.20, 0.14, 0.08), dessous=True)
    m.anneau(anneau(25.0, 1.55, 1.40, 0, 0.0), anneau(26.5, 1.75, 1.60, 0, -0.1), TISSU, teinte=M)
    m.disque(anneau(26.1, 1.66, 1.50, 0, -0.08), TISSU, teinte=OM)
    m.q([(8.7, 10.7, 10.62), (9.25, 10.7, 10.5), (8.95, 24.2, 9.25), (8.45, 24.2, 9.32)], TISSU, OM)
    for y, z in ((15.0, 10.32), (18.6, 9.98), (21.6, 9.86)):
        m.q([(7.15, y, z), (7.75, y, z), (7.75, y + 0.6, z), (7.15, y + 0.6, z)], NOIR)
    # tête ovale, lisse, et cou
    n = 7
    t = [anneau(26.0, 0.80, 0.86, 0, 0.05), anneau(27.4, 1.25, 1.48, 0, 0.28), anneau(28.9, 1.42, 1.72, 0, 0.12), anneau(30.3, 0.80, 1.05, 0, -0.05)]
    for a, b in zip(t, t[1:]):
        m.anneau(a, b, PLAST, teinte=C)
    m.disque(t[-1], PLAST, teinte=C)
    # bras droit dans sa manche, main ; manche gauche vide
    membre([(12.35, 13.4, 9.25, 0.42), (12.3, 15.6, 8.7, 0.58)], 5, bout=True)
    membre([(12.35, 15.2, 8.8, 0.98), (12.1, 19.4, 7.7, 1.05), (11.2, 23.5, 7.5, 1.12), (10.2, 24.4, 7.5, 0.75)], 5, TISSU, M)
    m.b(3.1, 14.6, 6.9, 4.0, 22.4, 8.4, TISSU, teinte=M)
    m.q([(3.1, 22.4, 8.4), (4.0, 22.4, 8.4), (5.6, 24.3, 8.2), (4.7, 24.3, 8.2)], TISSU, M)
    m.q([(4.0, 22.4, 6.9), (3.1, 22.4, 6.9), (4.7, 24.3, 6.9), (5.6, 24.3, 6.9)], TISSU, M)
    m.q([(3.1, 22.4, 6.9), (3.1, 22.4, 8.4), (4.7, 24.3, 8.2), (4.7, 24.3, 6.9)], TISSU, M)


@meuble("banc_eglise", 2, 1, 1, boites=[(0, 0, 2.6, 32, 7.6, 13), (0, 7.6, 1.6, 32, 15, 4.4)])
def banc_eglise(m):
    """Banc d'église en bois sombre : joues moulurées, dossier incliné, tablette à missels derrière."""
    N = (1.08, 1.04, 1.0)
    # joue : contour (z, y), dos droit ; les faces partagent exactement les mêmes points (aucun jour entre elles)
    prof = [(13.2, 0), (13.2, 7.4), (10.4, 9.0), (5.2, 9.4), (4.4, 15.4), (2.6, 16.0), (1.4, 15.2), (1.4, 0)]
    plats = (((1.4, 0), (13.2, 0), (13.2, 7.4), (1.4, 7.4)), ((1.4, 7.4), (13.2, 7.4), (10.4, 9.0), (5.2, 9.4)), ((1.4, 7.4), (5.2, 9.4), (4.4, 15.4), (1.4, 15.2)), ((1.4, 15.2), (4.4, 15.4), (2.6, 16.0), (2.6, 16.0)))
    for x0, x1 in ((0.0, 1.5), (30.5, 32.0)):
        for x, s in ((x0, -1), (x1, 1)):
            for q in plats:
                p = [(x, y, z) for z, y in q]
                t = JOUE if q[0] == (1.4, 0) else NOYER
                r = p if s < 0 else ([p[1], p[0], p[3], p[2]] if p[2] != p[3] else [p[1], p[0], p[2], p[2]])
                m.q(r, t, None if t is JOUE else N)
        for (z0, y0), (z1, y1) in zip(prof, prof[1:]):
            m.q([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], NOYER, (1.15, 1.10, 1.05))
    m.b(1.5, 6.4, 3.4, 30.5, 7.4, 12.4, NOYER, sauf="dg", teinte=(1.16, 1.10, 1.05))
    m.b(1.5, 2.6, 6.8, 30.5, 6.4, 7.6, NOYER, sauf="dghb", teinte=N)
    with m.t(pivot=(16, 7.4, 3.6), rx=-7):
        m.b(1.5, 7.2, 3.0, 30.5, 15.0, 3.8, NOYER, sauf="dgb", teinte=(1.10, 1.05, 1.0))
        m.b(1.5, 13.6, 3.8, 30.5, 14.6, 4.1, NOYER, sauf="dga", teinte=(1.20, 1.14, 1.08))
    m.b(1.5, 9.4, 1.0, 30.5, 9.8, 2.2, NOYER, sauf="dgf", teinte=N)
    m.b(1.5, 9.8, 0.8, 30.5, 11.2, 1.1, NOYER, sauf="dgb", teinte=N)
    with m.t(pivot=(9, 7.4, 8), ry=14):                                                # missel oublié
        m.b(7.6, 7.4, 6.6, 10.4, 8.2, 10.4, SKAI, sauf="b", teinte=(0.40, 0.11, 0.09))


@meuble("bougeoir", 1, 2, 1, son="metal", boites=[(4.5, 0, 4.5, 11.5, 24, 11.5), (2, 20, 6, 14, 29, 10)])
def bougeoir(m):
    """Porte-cierges d'église en laiton terni : fût à bagues, deux bras, trois gros cierges à moitié fondus, éteints."""
    L, F = LAITON, (0.70, 0.50, 0.26)
    c = lambda x, y, r, n: [(x + r * math.cos(2 * math.pi * (i + 0.5) / n), y, 8 - r * math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    m.anneau(c(8, 0, 3.7, 8), c(8, 0.7, 3.3, 8), CHROME, teinte=F)
    m.anneau(c(8, 0.7, 3.3, 8), c(8, 2.3, 0.9, 8), CHROME, teinte=L)
    for y0, y1 in ((2.3, 9.8), (11.2, 18.0)):
        m.anneau(c(8, y0, 0.55, 6), c(8, y1, 0.55, 6), CHROME, teinte=L)
    for y in (9.8, 18.0):
        m.anneau(c(8, y, 0.55, 6), c(8, y + 0.7, 1.2, 6), CHROME, teinte=L)
        m.anneau(c(8, y + 0.7, 1.2, 6), c(8, y + 1.4, 0.55, 6), CHROME, teinte=L)
    m.anneau(c(8, 19.4, 0.55, 6), c(8, 21.2, 0.5, 6), CHROME, teinte=L)
    for dx, y, ht in ((-4.2, 20.4, 5.0), (0, 21.2, 7.6), (4.2, 20.4, 3.6)):
        x = 8 + dx
        if dx:
            m.tube([(8 + math.copysign(0.5, dx), 17.6, 8), (8 + dx * 0.80, 17.9, 8), (x, y, 8)], 0.32, CHROME, n=4, teinte=L)
        m.anneau(c(x, y, 0.4, 6), c(x, y + 0.7, 1.5, 6), CHROME, teinte=L)               # bobèche
        m.anneau(c(x, y + 0.7, 1.5, 6), c(x, y + 0.9, 0.8, 6), CHROME, teinte=F)
        m.cyl(x, y + 0.8, 8, 0.82, y + 0.8 + ht, 6, CIERGE, r2=0.74, teinte=(1, 1, 1))
        m.b(x - 0.08, y + 0.8 + ht, 7.92, x + 0.08, y + 1.4 + ht, 8.08, NOIR, sauf="bh")
