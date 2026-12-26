#!/usr/bin/env python3
"""Murs, sols et plafonds d'intérieur, enduits de façade : mêmes dessins et mêmes couleurs que ceux du 24/12, repeints à 96 ou 128 points par bloc avec de vraies matières.
Raccords : les bords sont communs à toutes les variantes d'un bloc ; ce qui les distingue (déchirure, éclat, auréole, fissure) reste au milieu de la case.
Images seulement, plus des variantes tirées au hasard pour les enduits qui n'en avaient qu'une (l'éclat ne se répète plus à chaque bloc).

    MATIERES=<dossier des photos CC0> python modules/monde/outils/rue2/interieurs.py [noms]"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matieres_blocs as M_  # noqa: E402
from matieres_blocs import *  # noqa: E402,F401,F403
from matieres_blocs import cuire, etoile8, grain_per, per, tuile  # noqa: E402
from photos import _lire, _mip, charger_photo  # noqa: E402

DECORS = M_.DECORS; IMAGES = {}                                              # nom -> (peintre(T, variante), points par point de bloc, nombre de variantes, dossier)


def image(nom, D=8, n=3, sous="construction/"):
    def deco(fn): IMAGES[nom] = (fn, D, n, sous); return fn
    return deco


def coeur(T, m=3.0):
    """1 au milieu de la case, 0 au bord : ce qui change d'une variante à l'autre."""
    return lisse(0.6, m, np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)))


def ici(T, x, y, p=16.0): return (T.s - x + p / 2) % p - p / 2, (T.t - y + p / 2) % p - p / 2


def fissure_(T, x, y, a, l, g, force=0.28, ep=0.07):
    """Fissure fine qui serpente, plus claire d'un côté."""
    r = np.random.default_rng(g); d = np.full(T.s.shape, 9.0); n = int(l / 0.35)
    for i in range(n): a = a + r.normal(0, 0.28); u, v = x + math.cos(a) * 0.35, y + math.sin(a) * 0.35; d = np.minimum(d, T.trait(x, y, u, v) + 0.06 * i / n); x, y = u, v
    T.c = mel(T.c, T.c * 0.45, force * 1.4 * lisse(ep + 0.06, ep - 0.04, d)); T.h -= 0.10 * lisse(ep + 0.1, 0, d)


# ------------------------------------------------------------------------------------------------ papiers peints
def papier(T, base, g):
    """Papier légèrement gaufré, un peu jauni ; vergeures fines."""
    T.fond(base); T.c *= (0.955 + 0.09 * per(T, g, 2, 3))[..., None]; T.c = mel(T.c, hexa("#b39a68"), 0.10 * lisse(0.45, 0.8, per(T, g + 1, 3, 3))); u, v = (T.s / 0.25) % 1, (T.t / 0.25) % 1; T.c *= (0.985 + 0.018 * np.sin(u * 2 * math.pi) + 0.012 * np.sin(v * 2 * math.pi))[..., None]; T.c *= (0.98 + 0.04 * per(T, g + 2, 32, 1))[..., None]


# lés décollés : un contour par papier (points de la case), et le lambeau qui pend au bout
LAMBEAUX = {6001: ([(6.9, 3.4), (8.0, 2.8), (9.1, 5.0), (8.7, 7.8), (9.6, 10.6), (8.0, 12.4), (7.0, 9.4), (5.9, 6.2)], [(7.6, 11.4), (9.8, 10.2), (10.6, 12.6), (9.7, 14.4), (8.3, 13.7)]),        # longue bande tirée vers le bas
            6011: ([(3.4, 3.2), (12.6, 2.4), (11.0, 4.6), (9.4, 5.2), (7.9, 8.2), (6.8, 6.4), (5.2, 5.8)], [(6.6, 7.0), (8.6, 7.4), (8.3, 10.2), (7.3, 11.6), (6.4, 9.4)]),                                  # coin levé en large, finit en pointe
            6021: ([(2.2, 9.2), (5.8, 7.6), (9.6, 8.6), (13.4, 7.2), (12.2, 9.8), (8.6, 10.8), (4.6, 11.4)], [(11.2, 9.4), (13.8, 7.8), (14.4, 9.8), (12.4, 11.6)]),                                      # griffure de travers
            6031: ([(9.8, 2.0), (13.2, 3.4), (12.4, 8.0), (13.6, 12.6), (10.6, 13.8), (11.2, 9.6), (10.2, 6.2)], [(10.4, 12.8), (13.4, 12.2), (12.8, 14.7), (10.9, 14.9)])}                              # bord de lé décollé


def dechirure(T, var, g):
    """Variante rare : lé arraché, bord effrangé (fibres blanches), colle et plâtre dessous, lambeau qui pend ; une forme par papier."""
    if var == 1: T.c = mel(T.c, hexa("#a58a58"), 0.07 * lisse(0.50, 0.75, per(T, g + 30, 3, 3)) * coeur(T))
    if var != 2: return
    A, B = LAMBEAUX[g]; q, f = per(T, g + 40, 7, 4) - 0.5, per(T, g + 42, 26, 2) - 0.5; d = T.poly(A) + 3.0 * q + 0.55 * f; d = np.where(coeur(T, 1.4) > 0.3, d, 9); c = T.c.copy(); T.fond("#d3c8b0"); grain_per(T, "Concrete044D", 16.0, 0.5); T.c = mel(T.c, hexa("#b39f7a"), 0.45 * lisse(0.45, 0.65, per(T, g + 41, 9, 3))); T.c = mel(T.c, c, 0.55 * lisse(0.62, 0.66, per(T, g + 43, 10, 3)))
    k = lisse(0.05, -0.05, d); T.c *= (1 - 0.18 * lisse(-0.45, 0.0, d))[..., None]; T.c = mel(c, T.c, k); fr = 0.34 + 0.9 * (f + 0.5) * (q + 0.5); T.c = mel(T.c, hexa("#efe8d6"), 0.85 * lisse(fr, fr - 0.10, d) * (1 - k)); e = T.poly(B) + 1.4 * q + 0.35 * f; e2 = np.roll(np.roll(e, int(0.35 * T.sy), 0), int(0.22 * T.sx), 1); T.c *= (1 - 0.30 * lisse(0.35, -0.2, e2) * (e > 0))[..., None]; T.mettre(e, "#e8dfc9", 1, haut=0.05, rond=0.4); T.c *= (1 - 0.10 * T.m(e) * lisse(0.4, 0.9, (T.s * 0.8 + T.t * 0.3) % 1.7))[..., None]


def feuille(T, x, y, a, l, w, c, g=0.7):
    """Feuille : limbe pointu, nervure, une moitié au jour."""
    dx, dy = ici(T, x, y); u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a); t = np.clip(u / l, 0, 1); d = np.where((u > 0) & (u < l), np.abs(v) - w * np.sin(math.pi * t ** 0.8), 9); T.mettre(d, np.array(hexa(c)) if isinstance(c, str) else c, g); k = T.m(d); T.c *= (1 + k * g * np.where(v < 0, 0.10, -0.10))[..., None]; T.mettre(np.where(d < 0, np.abs(v) - 0.05, 9), np.clip(hexa(c) * 1.45, 0, 1), 0.5 * g)


def rose(T, x, y, r, c, coeur_, vert, o=0.0, tige=True):
    """Rose de papier peint : cinq pétales ourlés autour d'un cœur serré, tige, feuilles, bouton ; encre mate."""
    if tige:
        dx, dy = ici(T, x, y); T.mettre(np.where((dy > 0) & (dy < r * 3.1), np.abs(dx - 0.25 * np.sin(dy * 0.9)) - 0.10, 9), vert, 0.85)
        for s, h, l in ((-1, 1.35, 1.5), (1, 1.75, 1.75), (-1, 2.35, 1.15)): feuille(T, x + 0.1 * s, y + r * h, math.pi / 2 - s * 1.95 if s > 0 else math.pi / 2 + 1.95, r * l * 0.72, r * 0.30, vert, 0.8)
    dx, dy = ici(T, x, y); e, a = np.hypot(dx, dy) / r, np.arctan2(dy, dx) + o; c = hexa(c); av = T.c.copy()
    for i, (R, n, ton) in enumerate(((1.0, 5, 0.94), (0.74, 5, 1.05), (0.50, 4, 0.92), (0.30, 3, 1.08))):
        b = a + i * 0.62; p = np.abs(((b / (2 * math.pi) * n) % 1) - 0.5) * 2; bord = R * (1 - 0.13 * p ** 3); d = (e - bord) * r; k = T.m(d)[..., None]; s = np.clip(e / R, 0, 1); T.c = T.c * (1 - k) + (c * ton * (0.72 + 0.38 * s ** 1.5 - 0.16 * p ** 6)[..., None]) * k; T.mettre(np.abs(d + 0.05) - 0.035, np.clip(c * 1.35 + 0.06, 0, 1), 0.55); T.mettre(np.abs(d - 0.02) - 0.03, c * 0.5, 0.55)
    T.mettre((e - 0.11) * r, coeur_, 0.9); m = (e < 1.05)[..., None]; T.c = np.where(m, mel(av, T.c, 0.90), T.c)


@image("papier_peint_fleurs")
def papier_fleurs(T, var):
    papier(T, "#e0d2b3", 6001)
    for x, y, o in ((4, 2.8, 0), (12, 10.8, 0.6)): rose(T, x, y, 1.55, "#b4605a", "#e2c98a", "#7f8f64", o)
    for x, y, o in ((12, 2.6, 0.3), (4, 10.6, 0.9)): rose(T, x, y, 1.05, "#6f86ad", "#e3d5a2", "#8a976f", o)
    for x, y in ((8, 6.7), (0, 6.7), (8, 14.7), (0, 14.7)): dx, dy = ici(T, x, y); T.mettre(np.hypot(dx, dy) - 0.20, "#c79a52", 0.75); [T.mettre(np.hypot(dx - 0.42 * math.cos(a), dy - 0.42 * math.sin(a)) - 0.13, "#9aa57d", 0.7) for a in np.arange(4) * math.pi / 2 + 0.78]
    dechirure(T, var, 6001)


@image("papier_peint_rayures")
def papier_rayures(T, var):
    papier(T, "#d6d3c6", 6011); p = T.s % 4; T.mettre(np.abs(p - 1.25) - 0.75, "#7f93ad", 0.92); k = T.m(np.abs(p - 1.25) - 0.75); T.c *= (1 + k * 0.045 * np.sin(p * 2 * math.pi / 0.25))[..., None]; [T.mettre(np.abs(p - q) - 0.045, "#c9ad6a", 0.8) for q in (0.38, 2.12)]; T.mettre(np.abs(p - 3.25) - 0.10, "#5e718c", 0.75)
    v = T.t % 4; T.mettre(np.where(np.abs(p - 1.25) < 0.6, np.abs(np.abs(p - 1.25) + np.abs(v - 2) * 0.55 - 0.52) - 0.05, 9), "#a9b9cb", 0.55); T.mettre(np.where(np.abs(p - 1.25) < 0.6, np.abs(p - 1.25) + np.abs(v - 2) * 0.7 - 0.22, 9), "#c3cfdb", 0.55); dechirure(T, var, 6011)


@image("papier_peint_vert")
def papier_vert(T, var):
    papier(T, "#8c9b74", 6021)
    for x0, y0 in ((4, 4), (12, 12)):
        for i in range(9): a = (i - 4) * 0.36; feuille(T, x0, y0 + 2.4, -math.pi / 2 + a, 3.7 - 0.10 * abs(i - 4) ** 1.6, 0.42, "#b4c08f", 0.85)
        dx, dy = ici(T, x0, y0 + 2.5); T.mettre(np.hypot(dx, dy) - 0.50, "#c9b36c", 0.85); T.mettre(np.hypot(dx, dy) - 0.22, "#8c9b74", 0.8); [T.mettre(np.abs(np.hypot(dx - s * 0.95, dy - 0.15) - 0.42) - 0.10, "#b4c08f", 0.85) for s in (-1, 1)]
    s = np.abs(((T.s + 8) % 16 - 8) / 8) + np.abs((T.t % 16 - 8) / 8); d = np.abs(s - 1) * 5.6; T.mettre(np.abs(d - 0.20) - 0.07, "#6d7d57", 0.75); T.mettre(np.where((((T.s + T.t) / 1.0) % 1 < 0.5), d - 0.05, 9), "#c9b36c", 0.7); dechirure(T, var, 6021)


@image("papier_peint_enfant")
def papier_enfant(T, var):
    papier(T, "#8fb2cf", 6031)
    def etoile(x, y, r, c, o=0.0):
        dx, dy = ici(T, x, y); a = (np.arctan2(dx, -dy) + o) % (2 * math.pi / 5); b = np.minimum(a, 2 * math.pi / 5 - a) / (math.pi / 5); e = np.hypot(dx, dy); d = (e - r * (1 - 0.50 * b)) * 0.72; T.mettre(d - 0.12, "#5f86a8", 0.75); T.mettre(d, c, 1); k = T.m(d); T.c *= (1 + k * (0.10 * (np.sin(a / (2 * math.pi / 5) * 2 * math.pi) * 0.5) + 0.06 * (dy < 0)))[..., None]; T.mettre(np.abs(d + 0.22) - 0.04, np.clip(hexa(c) * 1.12, 0, 1), 0.7)
    for x, y, r, c, o in ((4, 4, 2.2, "#efd98a", 0), (12, 12, 2.2, "#efd98a", 0.3), (12, 3.5, 1.3, "#eef3f4", 0.2), (3.5, 12.5, 1.3, "#eef3f4", 0.5)): etoile(x, y, r, c, o)
    for x, y in ((8, 8), (0, 0), (8, 0.4), (0.4, 8)): dx, dy = ici(T, x, y); T.mettre(np.minimum(np.abs(dx) + np.abs(dy) * 4, np.abs(dy) + np.abs(dx) * 4) - 0.55, "#eef3f4", 0.9)
    for x, y in ((8.2, 4.8), (15.4, 11.6), (7.4, 13.0), (1.0, 5.4)): dx, dy = ici(T, x, y); T.mettre(np.hypot(dx, dy) - 0.16, "#d7e4ea", 0.85)
    dechirure(T, var, 6031)


# ------------------------------------------------------------------------------------------------ lambris, plafond
@image("lambris_blanc")
def lambris(T, var):
    T.fond("#d8d4c6"); grain_per(T, "Wood049", 14.0, 0.18, "t"); T.c *= (0.96 + 0.08 * per(T, 6041, 2, 2))[..., None]; p = T.s % 4; e = np.minimum(p, 4 - p); dans = (T.t > 1.85) & (T.t < 12.8); T.h += 0.16 * np.where(dans, lisse(0.05, 0.42, e), 0.35); T.mettre(np.where(dans, e - 0.045, 9), "#857d6b", 0.75, haut=-0.1); T.h += 0.10 * np.where(dans, lisse(0.10, 0.0, np.abs(np.abs(p - 2) - 1.0)), 0)
    prof = np.interp(T.t, [0, 0.35, 0.55, 0.95, 1.15, 1.55, 1.75, 1.95], [0.7, 1.0, 1.0, 0.75, 0.55, 0.55, 0.2, 0.0]); T.h += 0.28 * np.where(T.t < 1.95, prof, 0); T.c *= (1 - 0.20 * lisse(2.9, 1.9, T.t) * (T.t > 1.85))[..., None]; pl = np.interp(T.t, [12.6, 12.8, 13.1, 13.5, 13.8, 15.8, 16], [0, 0.45, 0.65, 0.65, 0.5, 0.5, 0.35]); T.h += 0.35 * np.where(T.t > 12.6, pl, 0); T.mettre(np.abs(T.t - 12.74) - 0.06, "#8d8570", 0.5); T.mettre(np.abs(T.t - 1.88) - 0.05, "#8d8570", 0.5); T.c = mel(T.c, hexa("#8d8066"), 0.35 * lisse(14.6, 16.0, T.t) * (0.4 + per(T, 6042, 6, 3)))
    if var:
        k = lisse(0.03, 0.09, 0.62 * np.exp(-np.minimum(e, np.abs(T.t - 12.8)) / 0.30) * (T.t > 2.2) + 0.55 * per(T, 6043 + var, 8, 4) - (0.72 if var == 1 else 0.66)) * coeur(T, 2.4); c = T.c.copy(); T.fond("#a98a5e"); grain_per(T, "Wood049", 12.0, 0.9, "t"); T.c = mel(c, T.c, k); T.h -= 0.12 * k; T.b *= 1 - k
    T.b += 0.10


@image("plafond_dalles")
def plafond(T, var):
    T.fond("#d9d7cb"); x, y = T.s % 8, T.t % 8; e = np.minimum(np.minimum(x, 8 - x), np.minimum(y, 8 - y)); q = per(T, 6051, 28, 2); f = per(T, 6052, 12, 4); T.c *= (0.95 + 0.10 * per(T, 6053, 4, 3))[..., None]; k = lisse(0.66, 0.74, q) * (e > 0.6); T.c = mel(T.c, hexa("#aba798"), 0.65 * k); T.h -= 0.05 * k; v = lisse(0.030, 0.012, np.abs(f - 0.5)) * lisse(0.45, 0.6, per(T, 6054, 9, 2)) * (e > 0.6); T.c = mel(T.c, hexa("#b3af9f"), 0.6 * v); T.h -= 0.04 * v; T.c *= (1 - 0.22 * lisse(0.9, 0.35, e))[..., None]
    if var == 2: d = np.hypot(T.s - 11.6, (T.t - 12.0) * 1.1) + (per(T, 6055, 5, 3) - 0.5) * 2.6; T.c = mel(T.c, hexa("#a77f45"), (0.40 * lisse(2.8, 1.6, d) + 0.55 * lisse(0.45, 0.05, np.abs(d - 2.6)) + 0.25 * lisse(0.3, 0.05, np.abs(d - 1.7))) * (e > 0.4))
    m = T.m(e - 0.36)[..., None]; c = T.c.copy(); T.fond("#c3c6c6"); T.c *= (0.94 + 0.12 * lisse(0.36, 0.0, e))[..., None]; T.c = c * (1 - m) + T.c * m; T.h += 0.22 * lisse(0.36, 0.28, e); T.mettre(np.abs(e - 0.38) - 0.035, "#96978f", 0.65)


# ------------------------------------------------------------------------------------------------ sols
def lame_photo(T, le, tr, ident, nom, l=9.0):
    """Grain d'une vraie planche lu dans le repère de chaque lame (le long, en travers) : aucun raccord à prévoir."""
    pas = charger_photo(nom)[0]["c"].shape[1] / l / T.sx; m = _mip(nom, max(0, int(np.floor(np.log2(max(pas, 1)) + 0.3)))); a, b = le / l + (ident * 0.377) % 1, tr / l + (ident * 0.619) % 1; c = _lire(m["c"], a, b).mean(-1); return c / charger_photo(nom)[0]["c"].mean()


def parquet(clair, tons, g):
    def f(T, var):
        n, w = 4, 2.0; cx, cy = np.floor(T.s / w).astype(int), np.floor(T.t / w).astype(int); d = (cx - cy) % (2 * n); hor = d < n; e = np.where(hor, d, 2 * n - 1 - d); bx, by = np.where(hor, cx - e, cx) % 8, np.where(hor, cy, cy - e) % 8; le = np.where(hor, T.s - np.floor(T.s / w) * w + e * w, T.t - np.floor(T.t / w) * w + e * w); tr = np.where(hor, T.t - cy * w, T.s - cx * w); bord = np.zeros((2, 8, 8), bool)
        for q in (0, T.nx - 1): bord[hor[q].astype(int), by[q], bx[q]] = bord[hor[:, q].astype(int), by[:, q], bx[:, q]] = True
        i = hor.astype(int) * 64 + by * 8 + bx; R = np.random.default_rng(g); a, v = R.random((2, 8, 8)), np.random.default_rng(g + 1 + var).random((2, 8, 8)); z = np.where(bord, a, v)[hor.astype(int), by, bx]; idn = np.where(bord, 0, var * 131)[hor.astype(int), by, bx] + i
        T.c = mel(hexa(tons[0]), hexa(tons[1]), z); T.c = T.c * np.clip(lame_photo(T, le, tr, idn, "Wood049" if clair else "Wood059", 9.0), 0.5, 1.5)[..., None] ** 0.85; j = np.minimum(np.minimum(tr, w - tr), np.minimum(le, 8 - le)); T.h += 0.08 * lisse(0.02, 0.14, j); T.c = mel(T.c, T.c * 0.45, 0.75 * lisse(0.065, 0.02, j)); T.c = mel(T.c, np.clip(T.c * 1.25, 0, 1), 0.5 * lisse(0.20, 0.10, j) * lisse(0.06, 0.10, j)); T.c *= (0.96 + 0.08 * per(T, g + 9, 2, 2))[..., None]; T.b += 0.18
        if var == 2: fissure_(T, 5.2, 6.4, 0.5, 5.0, g + 3, 0.25, 0.05); fissure_(T, 9.6, 10.4, -0.4, 3.0, g + 4, 0.2, 0.05)
    return f


image("parquet_clair")(parquet(True, ("#ad7f4c", "#c79a63"), 6061)); image("parquet_sombre")(parquet(False, ("#59371f", "#7a4f30"), 6071))


def lino(coul, veine, g):
    """Linoléum marbré ciré : veines douces, grains de liège, rares marques de talons."""
    def f(T, var):
        T.fond(coul); q, r = per(T, g, 6, 4), per(T, g + 1, 10, 4); T.c = mel(T.c, hexa(veine), 0.28 * lisse(0.10, 0.0, np.abs(q - 0.5)) + 0.22 * lisse(0.50, 0.75, r)); T.c *= (0.94 + 0.12 * per(T, g + 2, 3, 3))[..., None]; s = per(T, g + 3, 40, 1); T.c = mel(T.c, np.clip(hexa(veine) * 1.25, 0, 1), 0.35 * lisse(0.82, 0.9, s)); T.c = mel(T.c, hexa(coul) * 0.6, 0.35 * lisse(0.17, 0.10, s)); T.b += 0.22
        if var == 2: R = np.random.default_rng(g + 5); [T.mettre(np.where(True, np.abs(np.hypot(T.s - x - 3 * math.cos(a), T.t - y - 3 * math.sin(a)) - 3.0) - 0.08 + 9 * (np.hypot(T.s - x, T.t - y) > l), 0), "#2a2a28", 0.45) for x, y, a, l in ((R.uniform(4, 12), R.uniform(4, 12), R.uniform(0, 6.28), R.uniform(0.8, 1.8)) for _ in range(5))]
    return f


image("linoleum_gris", 6)(lino("#8e9290", "#b4b6b0", 6081)); image("linoleum_vert", 6)(lino("#5f7f62", "#8ba888", 6091))


def boucles(T, g, pas=0.25):
    """Velours bouclé : petites touffes en quinconce, chacune sa clarté."""
    j = np.floor(T.t / pas); x, y = (T.s / pas + 0.5 * (j % 2)) % 1 - 0.5, (T.t / pas) % 1 - 0.5; n = int(round(T.w / pas)); i = np.floor(T.s / pas + 0.5 * (j % 2)).astype(int) % n; v = np.random.default_rng(g).random((n, n))[j.astype(int) % n, i]; T.c *= (0.80 + 0.26 * v + 0.16 * (0.30 - np.hypot(x, y)))[..., None]; T.h += 0.10 * (0.5 - np.hypot(x, y))


@image("moquette_rouge", 8, 2)
def moquette_rouge(T, var):
    T.fond("#8a2226"); u, v = (T.s + T.t) / 8, (T.s - T.t) / 8; d = np.minimum(np.abs(u - np.round(u)), np.abs(v - np.round(v))) * 5.65; T.mettre(d - 0.62, "#6b161c", 0.85); T.mettre(np.abs(d - 0.62) - 0.07, "#c08a4a", 0.7); T.mettre(d - 0.14, "#b8553f", 0.8)
    for x, y in ((0, 4), (4, 0)): dx, dy = ici(T, x, y, 8.0); e, a = np.hypot(dx, dy), np.arctan2(dy, dx); T.mettre(e - 1.25 * (0.74 + 0.26 * np.cos(8 * a)), "#c9964f", 0.75); T.mettre(e - 0.72 * (0.8 + 0.2 * np.cos(4 * a)), "#6b161c", 0.9); T.mettre(e - 0.28, "#d9b06a", 0.85); T.mettre(np.abs(e - 1.75) - 0.08, "#b8553f", 0.7)
    boucles(T, 6101 + var); T.c *= (0.94 + 0.12 * per(T, 6103, 3, 3))[..., None]


@image("moquette_grise", 8, 2)
def moquette_grise(T, var):
    i, j = np.floor(T.t / 8).astype(int), np.floor(T.s / 8).astype(int); s = (i + j) % 2; T.fond("#59606d"); T.c *= np.where(s, 1.04, 0.95)[..., None]; k = np.where(s, T.t, T.s); T.c *= (1 + 0.06 * np.sin(k * 2 * math.pi / 0.5))[..., None]; q = np.random.default_rng(6111 + var).random((64, 64))[np.floor(T.t / 0.25).astype(int) % 64, np.floor(T.s / 0.25).astype(int) % 64]; T.c = mel(T.c, hexa("#8d97a6"), 0.45 * (q > 0.90)); T.c = mel(T.c, hexa("#30353f"), 0.5 * (q < 0.10)); boucles(T, 6113 + var); e = np.minimum(np.minimum(T.s % 8, 8 - T.s % 8), np.minimum(T.t % 8, 8 - T.t % 8)); T.c = mel(T.c, hexa("#23272e"), 0.55 * lisse(0.09, 0.02, e))


def carreaux(coul, joint, g):
    """Petits carreaux émaillés, joints ciment, bord arrondi qui accroche la lumière ; un carreau fêlé dans la variante rare."""
    def f(T, var):
        x, y = T.s % 2 - 1, T.t % 2 - 1; i, j = np.floor(T.t / 2).astype(int), np.floor(T.s / 2).astype(int); v = np.random.default_rng(g).random((8, 8)); w = np.random.default_rng(g + 7 + var).random((8, 8)); w[0] = v[0]; w[-1] = v[-1]; w[:, 0] = v[:, 0]; w[:, -1] = v[:, -1]; z = w[i, j]; d = np.maximum(np.maximum(np.abs(x), np.abs(y)) - 0.87, np.abs(x) + np.abs(y) - 1.62); T.fond(joint); T.c *= (0.88 + 0.24 * per(T, g + 1, 24, 2))[..., None]; T.c = mel(T.c, hexa("#6d675a"), 0.35 * lisse(0.5, 0.75, per(T, g + 2, 5, 3))); k = T.m(d)[..., None]; e = hexa(coul) * (0.94 + 0.10 * z)[..., None] * (1.03 - 0.05 * (y + 1) / 2)[..., None]; e = mel(e, np.clip(e * 1.10 + 0.03, 0, 1), 0.7 * lisse(0.62, 0.78, 0.5 + 0.5 * np.sin((x * 0.7 + y + z * 3) * 1.6))); T.c = T.c * (1 - k) + e * k; T.h += 0.05 * lisse(0.0, -0.20, d); T.b = np.where(d < 0, 0.4, T.b)
        if var == 2: q = (i == 3) & (j == 4); s = np.abs(x * 0.8 + y * 0.6 + 0.12 * np.sin(x * 5)) < 0.05; T.c = np.where((q & s & (d < 0))[..., None], hexa("#5a564c"), T.c); o = (i == 5) & (j == 2) & (np.hypot(x - 0.85, y - 0.85) < 0.55); T.c = np.where((o & (d < 0))[..., None], hexa("#a08f76") * (0.8 + 0.4 * per(T, g + 3, 24, 2))[..., None], T.c)
    return f


image("carrelage_blanc")(carreaux("#dcdcd3", "#b4b1a3", 6121)); image("carrelage_vert")(carreaux("#86b09c", "#c3c5b6", 6131))


@image("carrelage_damier")
def cabochons(T, var):
    T.fond("#c4b596"); u, w = T.s % 8, T.t % 8; dx, dy = np.minimum(u, 8 - u), np.minimum(w, 8 - w); k = (np.floor(T.t / 8) * 2 + np.floor(T.s / 8)).astype(int); T.c *= (np.array([0.97, 1.03, 1.02, 0.96])[k])[..., None]; q = per(T, 6141, 5, 4); T.c = mel(T.c, hexa("#9c8a68"), 0.40 * lisse(0.09, 0.0, np.abs(q - 0.5))); T.c = mel(T.c, hexa("#e2d8c0"), 0.35 * lisse(0.55, 0.8, per(T, 6142, 8, 3))); grain_per(T, "Concrete042A", 18.0, 0.35); d = dx + dy; m = T.m(d - 1.9)[..., None]; c = T.c.copy(); T.fond("#7a4a34"); T.c *= (0.85 + 0.30 * per(T, 6143, 12, 3))[..., None]; T.c = c * (1 - m) + T.c * m; j = np.minimum(np.abs(d - 2.0) / 1.414, np.where(d > 2.0, np.minimum(dx, dy), 9)); T.h += 0.07 * lisse(0.05, 0.18, j); T.c = mel(T.c, hexa("#8a7c62"), 0.80 * lisse(0.11, 0.05, j)); T.b += 0.15
    if var: T.c = mel(T.c, hexa("#8d7c5c"), 0.25 * lisse(0.5, 0.75, per(T, 6144 + var, 5, 3)) * coeur(T))
    if var == 2: fissure_(T, 4.6, 5.0, 0.9, 6.0, 6147, 0.5, 0.06)


# ------------------------------------------------------------------------------------------------ enduits et murs peints
def fis_longue(T, g): fissure_(T, 3.2 + g % 5 * 0.5, 3.0, 0.75, 11.0, g + 5, 0.24, 0.05)


def fis_marches(T, g):
    """Suit les joints du mur dessous : une marche, une montée, une marche."""
    x, y = 3.4, 11.6 - g % 4; s = 1 if g % 2 else -1
    for l, a in ((2.6, 0.0), (1.8, -1.45), (3.2, 0.08), (1.6, -1.5), (2.0, 0.0)): a = a if s > 0 else -a; trait_(T, x, y, a, l, g); x += l * math.cos(a); y += l * math.sin(a)


def trait_(T, x, y, a, l, g):
    R = np.random.default_rng(int(g * 31 + x * 17 + y * 7)); d = np.full(T.s.shape, 9.0); n = max(3, int(l / 0.4)); P = [(x + l * math.cos(a) * i / n + (R.normal(0, 0.07) if 0 < i < n else 0), y + l * math.sin(a) * i / n + (R.normal(0, 0.07) if 0 < i < n else 0)) for i in range(n + 1)]
    for (u, v), (w, z) in zip(P[:-1], P[1:]): d = np.minimum(d, T.trait(u, v, w, z))
    T.c = mel(T.c, T.c * 0.45, 0.30 * lisse(0.11, 0.01, d)); T.h -= 0.04 * lisse(0.14, 0, d)


def fis_cheveux(T, g): fissure_(T, 3.0, 5.0 + g % 3, 0.25, 3.4, g + 5, 0.2, 0.04); fissure_(T, 9.0, 9.6 - g % 3, 1.25, 3.8, g + 6, 0.2, 0.04)


FISSURES = (fis_longue, fis_marches, fis_cheveux)


def enduit(coul, g, grain=0.45, relief=0.5, taloche=1.0):
    """Enduit taloché : grain de sable, passes de taloche en arcs, teinte qui varie doucement ; fine fissure dans la variante rare."""
    def f(T, var):
        T.fond(coul); T.c *= (0.94 + 0.12 * per(T, g, 2, 3))[..., None]; grain_per(T, "Concrete044D", 20.0, grain); q = per(T, g + 1, 3, 3); T.h += relief * 0.10 * per(T, g + 2, 6, 4); a = np.sin((T.s * 0.6 + T.t * 0.35 + 5.0 * q) * 2 * math.pi / 1.6); T.c *= (1 + 0.030 * taloche * a * per(T, g + 3, 4, 2))[..., None]; T.h += 0.004 * taloche * a
        if var == 1: T.c = mel(T.c, T.c * 0.90, 0.6 * lisse(0.5, 0.75, per(T, g + 8, 4, 3)) * coeur(T))
        if var == 2: FISSURES[g % 3](T, g)
    return f


def use(p, dessous, g, coul_eclat):
    """Le même enduit, tombé par plaques irrégulières : tranche claire, ombre douce sous le bord du haut, support nu. Quatre variantes : deux plaques, une petite, une seulement fissurée."""
    def f(T, var):
        p(T, 0)
        if var == 2: fissure_(T, 4.0, 5.0, 0.7, 8.5, g + 7); fissure_(T, 8.4, 8.8, 1.9, 3.2, g + 8); return
        x, y, a, b = ((7.6, 8.4, 5.2, 3.0), (8.8, 7.0, 3.0, 4.4), None, (6.4, 9.4, 2.6, 1.9))[var]; q = per(T, g + 50 + var, 5, 5) - 0.5; e = np.hypot((T.s - x) / a, (T.t - y) / b) + 2.6 * q + 0.35; e = np.where(coeur(T, 2.0) > 0.5, e, 9); k = lisse(1.0, 0.975, e); c, h = T.c.copy(), T.h.copy(); haut = np.roll(e, int(0.35 * T.sy), 0)
        dessous(T); T.c *= (1 - 0.32 * lisse(0.90, 1.05, haut))[..., None]; T.c = mel(c, T.c, k); T.h = h * (1 - k) + (T.h - 0.12) * k; T.c = mel(T.c, hexa(coul_eclat), 0.7 * lisse(1.06, 1.02, e) * (1 - k))
    return f


def torchis(T): T.fond("#a3845a"); grain_per(T, "Concrete044D", 14.0, 0.8); T.c = mel(T.c, hexa("#bf9f70"), 0.6 * lisse(0.5, 0.75, per(T, 6200, 9, 3))); T.c *= (0.82 + 0.3 * per(T, 6201, 14, 3))[..., None]; T.h += 0.10 * per(T, 6202, 12, 3)


def briques(T):
    """Briques d'un mur dont l'enduit est tombé."""
    j = np.floor(T.t / 1.6); x = (T.s / 4 + 0.5 * (j % 2)) % 1 * 4; y = T.t % 1.6; i = np.floor(T.s / 4 + 0.5 * (j % 2)); z = (np.sin(i * 12.9 + j * 78.2) * 43758.5) % 1; T.c = mel(hexa("#a56a4c"), hexa("#bd8562"), z); grain_per(T, "Concrete044D", 14.0, 0.9); d = np.minimum(np.minimum(x, 4 - x), np.minimum(y, 1.6 - y)); T.c = mel(T.c, hexa("#c2b498"), 0.9 * lisse(0.18, 0.10, d)); T.h += 0.08 * lisse(0.10, 0.28, d); T.c = mel(T.c, hexa("#c2b498"), 0.8 * lisse(0.50, 0.60, per(T, 6205, 6, 3)))


BL, SA, BU, OC = enduit("#e4dfd0", 6151, 0.30, 0.35), enduit("#d3b884", 6161, 0.55, 0.5), enduit("#5580b0", 6171, 0.40, 0.45), enduit("#bd6f45", 6181, 0.45, 0.5)
image("enduit_gris", 6)(enduit("#c4bcac", 6191, 0.55, 0.9)); image("enduit_terre", 6)(enduit("#a08a70", 6195, 0.60, 0.9))
for _n, _p in (("enduit_blanc", BL), ("enduit_sable", SA), ("enduit_bleu", BU), ("enduit_ocre", OC)): image(_n, 6, 3, "")(_p)
image("enduit_blanc_use", 6, 4, "")(use(BL, briques, 6210, "#cdc5b0")); image("enduit_sable_use", 6, 4, "")(use(SA, torchis, 6220, "#e0c998")); image("enduit_bleu_use", 6, 4, "")(use(BU, torchis, 6230, "#7fa3c8")); image("enduit_ocre_use", 6, 4, "")(use(OC, torchis, 6240, "#d79468"))


@image("mur_prison", 6, 3, "")
def mur_prison(T, var):
    """Haut des murs de la prison : béton peint crème, coffrage, peinture qui cloque par endroits."""
    T.fond("#bdb69f"); T.c *= (0.94 + 0.12 * per(T, 6241, 2, 3))[..., None]; grain_per(T, "Concrete030", 22.0, 0.55); y = T.t % 8; T.mettre(np.minimum(y, 8 - y) - 0.05, "#a09a85", 0.55, haut=-0.04)
    if var: q = per(T, 6242 + var, 7, 4); k = lisse(0.70, 0.715, q + 0.05 * (var == 2)) * coeur(T); c = T.c.copy(); T.fond("#a19c8e"); grain_per(T, "Concrete044D", 14.0, 0.9); T.c = mel(c, T.c, k); T.h -= 0.05 * k; T.c = mel(T.c, hexa("#ddd6c0"), 0.5 * lisse(0.69, 0.70, q + 0.05 * (var == 2)) * (1 - k) * coeur(T))


@image("mur_prison_bas", 6, 3, "")
def mur_prison_bas(T, var):
    """Bas des murs de la prison : laque verte brillante jusqu'à la ceinture, filet sombre, éraflures à hauteur de main, bas sali."""
    T.fond("#2f5a43"); T.c *= (0.93 + 0.14 * per(T, 6251, 2, 3))[..., None]; grain_per(T, "Concrete030", 22.0, 0.45); T.b += 0.28; T.mettre(np.abs(T.t - 0.55) - 0.55, "#1c2621", 0.95); T.mettre(np.abs(T.t - 1.18) - 0.07, "#b9b08f", 0.7)
    if var: q = per(T, 6252 + var, 8, 4); k = lisse(0.71, 0.725, q + 0.06 * (var == 2)) * coeur(T, 3.4) * (T.t > 1.6); c = T.c.copy(); T.fond("#9c9684"); grain_per(T, "Concrete044D", 14.0, 0.9); T.c = mel(c, T.c, k); T.h -= 0.05 * k; R = np.random.default_rng(6255 + var); [T.mettre(T.trait(x, y, x + l, y + R.uniform(-0.3, 0.3)) - 0.05, "#6f9280", 0.6) for x, y, l in ((R.uniform(3, 9), R.uniform(4, 12), R.uniform(1.2, 3.6)) for _ in range(4))]


# teinte moyenne d'avant : chaque image y est ramenée (la vue de loin et l'ambiance des pièces ne changent pas)
TEINTES = {"lambris_blanc": "#cdcac1", "plafond_dalles": "#d3d2cc", "parquet_clair": "#a98860", "parquet_sombre": "#5f4431", "linoleum_gris": "#959797", "linoleum_vert": "#718771", "moquette_grise": "#5c616a", "carrelage_blanc": "#c9cbc6", "carrelage_damier": "#b4a793", "carrelage_vert": "#a1baae", "enduit_gris": "#cac4b9", "enduit_terre": "#a5937f", "enduit_blanc": "#e8e3d7", "enduit_sable": "#d4ba8e", "enduit_bleu": "#5882b6", "enduit_ocre": "#bf774e", "mur_prison": "#bab4a4", "mur_prison_bas": "#385343", "enduit_blanc_use": "#e8e3d7", "enduit_ocre_use": "#bf754a", "enduit_sable_use": "#d4ba8e", "enduit_bleu_use": "#5882b6"}
POIDS = {"enduit_blanc": (12, 12, 1), "enduit_sable": (12, 12, 1), "enduit_bleu": (12, 12, 1), "enduit_ocre": (12, 12, 1), "enduit_blanc_use": (1, 1, 2, 2), "enduit_sable_use": (1, 1, 2, 2), "enduit_bleu_use": (1, 1, 2, 2), "enduit_ocre_use": (1, 1, 2, 2), "mur_prison": (5, 2, 1), "mur_prison_bas": (5, 2, 1)}


def main():
    A = DECORS.parents[1]; nv = lambda n, v: n if v == 0 else f"{n}_{v + 1}"; tot = 0
    for n, (fn, D, k, sous) in IMAGES.items():
        if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
        for v in range(k):
            a = cuire(lambda T, v=v: fn(T, v), D, 16)[..., :3]; gain = np.ones(3) if v or n not in TEINTES else hexa(TEINTES[n]) * 255 / a.reshape(-1, 3).mean(0); G = gain if v == 0 else G; a = np.clip(a * G + 0.5, 0, 255).astype(np.uint8); Image.fromarray(a, "RGB").save(DECORS / f"{sous}{nv(n, v)}.png", optimize=True); tot += a.shape[0] * a.shape[1] * 4
        if n in POIDS:                                                      # variantes tirées au hasard
            m = json.loads((A / f"models/block/{n}.json").read_text(encoding="utf-8"))
            for v in range(1, k): q = json.loads(json.dumps(m).replace(f'"heraliz_decors:block/{n}"', f'"heraliz_decors:block/{nv(n, v)}"')); (A / f"models/block/{nv(n, v)}.json").write_text(json.dumps(q, indent=1) + "\n", encoding="utf-8", newline="\n")
            (A / f"blockstates/{n}.json").write_text(json.dumps({"variants": {"": [{"model": f"heraliz_decors:block/{nv(n, v)}", **({"weight": w} if w > 1 else {})} for v, w in enumerate(POIDS[n])]}}, indent=1) + "\n", encoding="utf-8", newline="\n")
        print("[intérieurs]", n, 16 * D, "points,", k, "variante(s)")
    print(f"[intérieurs] {tot / 1048576:.1f} Mo dans l'atlas")


if __name__ == "__main__":
    main()
