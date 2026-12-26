#!/usr/bin/env python3
"""Matières et grilles d'avant le 23/12 refaites (images seulement, 64 à 128 points par bloc, sans raccord visible) : zelliges, stuc, cèdre, moucharabieh, claustra,
hublot, verrière, barreaux, treillis, câbles, flaque, kilim, panneaux polaires, toiles, filet de camouflage, et les barreaux de fer de Minecraft (paquet heraliz_terrain).

    MATIERES=<dossier des photos CC0> python modules/monde/outils/rue2/matieres_blocs.py [noms]"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from photos import *  # noqa: E402,F401,F403
from photos import _lire, _mip, charger_photo  # noqa: E402

RES = Path(__file__).resolve().parents[2] / "src/client/resources"
DECORS, UTILS, PAQUET = RES / "assets/heraliz_decors/textures/block", RES / "assets/heralisz_utils/textures/block", RES / "resourcepacks/heraliz_terrain/assets/minecraft/textures/block"
IMAGES = {}


def image(nom, D=4, w=16, dossier=DECORS):
    def deco(fn): IMAGES[nom] = (fn, D, w, dossier); return fn
    return deco


# ------------------------------------------------------------------------------------------------ bruits qui se répètent sans raccord
def per(T, g=1, n=4, octaves=3):
    """Bruit doux (0 à 1) périodique sur la case ; n : taches par case."""
    s = 0.0; a, tot = 1.0, 0.0
    for o in range(octaves):
        m = n * 2 ** o; R = np.random.default_rng(g * 101 + o).random((m, m)); x, y = T.s / T.w * m, T.t / T.h_ * m; i, j = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - i, y - j; fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy); i, j = i % m, j % m; k, l = (i + 1) % m, (j + 1) % m
        s = s + a * ((R[j, i] * (1 - fx) + R[j, k] * fx) * (1 - fy) + (R[l, i] * (1 - fx) + R[l, k] * fx) * fy); tot += a; a *= 0.5
    return s / tot


def photo_per(T, nom, taille=24.0, marge=3.0, sens="s", dec=(0.0, 0.0)):
    """Grain d'une photo (clarté, autour de 1) et sa lumière de relief, raccordés sur les quatre bords de la case."""
    u, v = (T.s, T.t) if sens == "s" else (T.t, T.s); pas = charger_photo(nom)[0]["c"].shape[1] / taille / T.sx; m = _mip(nom, max(0, int(np.floor(np.log2(max(pas, 1)) + 0.35)))); L = np.array([-0.45, 0.62, 0.64]); L /= np.linalg.norm(L)
    def lire(du, dv):
        a, b = (u + du) / taille + dec[0], (v + dv) / taille + dec[1]; c = _lire(m["c"], a, b).mean(-1); n = _lire(m["n"], a, b) * 2 - 1; n = n if sens == "s" else np.stack([-n[..., 1], -n[..., 0], n[..., 2]], -1); o = _lire(m["o"], a, b) if "o" in m else 1.0; return np.stack([c, (1 + 0.9 * (n @ L - L[2])) * (1 - 0.45 * (1 - o))], -1)
    a, b = lisse(T.w - marge, T.w, u)[..., None], lisse(T.h_ - marge, T.h_, v)[..., None]; q = (lire(0, 0) * (1 - a) + lire(-T.w, 0) * a) * (1 - b) + (lire(0, -T.h_) * (1 - a) + lire(-T.w, -T.h_) * a) * b; return q[..., 0] / charger_photo(nom)[0]["c"].mean(), q[..., 1]


def grain_per(T, nom, taille=24.0, force=0.6, sens="s", dec=(0.0, 0.0)): c, l = photo_per(T, nom, taille, 3.0, sens, dec); T.c *= (np.clip(c, 0.5, 1.6) ** force * np.clip(l, 0.6, 1.5) ** min(1, force * 1.3))[..., None]


def etoile8(x, y, r):
    """Étoile à huit branches (deux carrés croisés), distance signée."""
    a = np.maximum(np.abs(x), np.abs(y)); b = np.maximum(np.abs(x + y), np.abs(x - y)) / math.sqrt(2); return np.minimum(a, b) - r


def tuile(x, p): return (x / p) % 1 * p - p / 2


# ------------------------------------------------------------------------------------------------ zelliges, stuc, cèdre, moucharabieh, claustra
def zellige(coul, second, g):
    """Zellige à étoiles : étoile émaillée au centre, croix d'émail blanc, petits losanges ; chaque pièce a sa nuance, joints fins, éclats aux bords."""
    def f(T):
        T.fond("#b3aa93"); grain_per(T, "Concrete044D", 20.0, 0.5); x, y = tuile(T.s, 8.0), tuile(T.t, 8.0); i, j = np.floor(T.s / 8), np.floor(T.t / 8); X, Y = tuile(T.s + 4, 8.0), tuile(T.t + 4, 8.0); I, J = np.floor(((T.s + 4) % 16) / 8), np.floor(((T.t + 4) % 16) / 8)
        def piece(d, c, i, j, q, bombe=0.16):
            v = (np.sin(i * 12.9 + j * 78.2 + q * 37.7 + g) * 43758.5) % 1; k = T.m(d + 0.10, 0.3); e = hexa(c) * (0.84 + 0.32 * v)[..., None]; e = mel(e, np.clip(e * 1.5 + 0.10, 0, 1), 0.55 * lisse(0.55, 0.85, per(T, g + 5, 6, 3))); T.c = T.c * (1 - k[..., None]) + e * k[..., None]; T.h += bombe * lisse(-0.10, -0.75, d); T.b = np.where(d < -0.1, 0.55, T.b)
        piece(etoile8(x, y, 2.45), coul, i, j, 1); piece(etoile8(X, Y, 1.0), second, I, J, 2)
        # croix blanches entre les étoiles : tout ce qui reste, coupé par les joints
        d = np.maximum(-(etoile8(x, y, 2.45) - 0.22), -(etoile8(X, Y, 1.0) - 0.22)); jo = np.minimum(np.abs(np.abs(x) - np.abs(y)) / math.sqrt(2), 9); d = np.maximum(d, 0.11 - jo * (np.maximum(np.abs(x), np.abs(y)) > 2.45)); piece(d, "#e4dfd0", i + (np.abs(x) > np.abs(y)) * np.sign(x), j + (np.abs(y) >= np.abs(x)) * np.sign(y), 3)
        ec = lisse(0.70, 0.74, per(T, g + 9, 12, 3)) * (np.abs(etoile8(x, y, 2.45)) < 0.6); T.c = mel(T.c, hexa("#a5745a"), 0.8 * ec); T.h -= 0.1 * ec; T.c *= (0.94 + 0.12 * per(T, g + 11, 2, 2))[..., None]
    return f


image("zellige_bleu", 8)(zellige("#1f56a0", "#d39a2a", 5001)); image("zellige_ocre", 8)(zellige("#b9562a", "#24508c", 5011)); image("zellige_vert", 8)(zellige("#1f7a55", "#d39a2a", 5021))


@image("stuc_sculpte", 8)
def stuc_sculpte(T):
    """Plâtre sculpté : entrelacs à deux niveaux autour d'étoiles, fond creusé et plus sombre."""
    T.fond("#efe5cc"); grain_per(T, "Concrete042A", 18.0, 0.30); x, y = tuile(T.s, 8.0), tuile(T.t, 8.0); X, Y = tuile(T.s + 4, 8.0), tuile(T.t + 4, 8.0); fond_ = np.ones(T.s.shape)
    def ruban(d, l, h):
        nonlocal fond_; k = np.abs(d) - l; T.h += h * np.sqrt(np.clip(-k / l, 0, 1)); fond_ = np.minimum(fond_, lisse(-0.05, 0.12, k))
    ruban(etoile8(x, y, 2.9), 0.30, 0.55); ruban(etoile8(X, Y, 1.55), 0.26, 0.45); ruban(np.hypot(x, y) - 1.35, 0.24, 0.45); r, a = np.hypot(x, y), np.arctan2(y, x); ruban(np.where(r < 2.2, (np.abs(((a / math.pi * 4) % 1) - 0.5)) * r * 0.785 - 0.0, 9), 0.16, 0.30); ruban(np.where(np.hypot(X, Y) < 1.0, np.hypot(X, Y) - 0.5, 9), 0.22, 0.4)
    T.h -= 0.22 * fond_; T.c *= (1 - 0.20 * fond_)[..., None]; T.c = mel(T.c, hexa("#c2a672"), 0.35 * fond_ * per(T, 5031, 4, 3)); T.c *= (0.95 + 0.10 * per(T, 5032, 2, 2))[..., None]


@image("bois_cedre", 6)
def bois_cedre(T):
    """Plafond de cèdre sculpté : caissons à octogone, filets, rosace au milieu, vrai grain."""
    T.fond("#a5623a"); T.c = mel(T.c, hexa("#7a4226"), 0.6 * per(T, 5041, 3, 3)); grain_per(T, "Wood049", 13.0, 0.9); x, y = tuile(T.s, 8.0), tuile(T.t, 8.0); a = np.maximum(np.abs(x), np.abs(y)); o = np.maximum(a, (np.abs(x) + np.abs(y)) / math.sqrt(2) * 1.0)
    T.mettre(np.abs(a - 3.93) - 0.09, "#2c140a", 0.9, haut=-0.25, rond=0.1); T.h -= 0.30 * lisse(3.05, 2.75, o); T.c *= (1 - 0.18 * lisse(3.05, 2.8, o))[..., None]; T.mettre(np.abs(o - 3.0) - 0.07, "#2c140a", 0.8); T.h += 0.35 * lisse(2.05, 1.6, etoile8(x, y, 0) + 0.0); T.mettre(np.abs(etoile8(x, y, 1.85)) - 0.07, "#2c140a", 0.75); r = np.hypot(x, y); T.mettre(r - 0.55, "#c08a3c", 0.9, haut=0.30, rond=0.35, brillant=0.4); q = np.abs(((np.arctan2(y, x) / math.pi * 4) % 1) - 0.5); T.h -= 0.15 * lisse(0.12, 0.02, q) * (r < 1.8) * (r > 0.6); T.b += 0.10


@image("moucharabieh", 6)
def moucharabieh(T):
    """Bois tourné : fuseaux et boules, vraiment percé."""
    T.fond("#8f5530"); T.c = mel(T.c, hexa("#643519"), 0.6 * per(T, 5051, 4, 3)); grain_per(T, "Wood049", 12.0, 0.7); x, y = tuile(T.s, 4.0), tuile(T.t, 4.0); d = np.minimum(np.minimum(np.abs(x) - 0.42 - 0.16 * np.cos(y * math.pi / 2), np.abs(y) - 0.42 - 0.16 * np.cos(x * math.pi / 2)), np.hypot(x, y) - 1.12); X, Y = tuile(T.s + 2, 4.0), tuile(T.t + 2, 4.0); d = np.minimum(d, np.hypot(X, Y) - 0.0 + 9); T.a = np.where(d < 0, 1.0, 0.0); T.h += 0.6 * np.sqrt(np.clip(-d / 0.8, 0, 1)); T.c *= (0.62 + 0.5 * np.sqrt(np.clip(-d / 0.8, 0, 1)))[..., None]; T.b += 0.12


@image("claustra", 6)
def claustra(T):
    """Claustra de plâtre : étoiles percées dans une dalle, tranches ombrées."""
    T.fond("#d9cfb8"); grain_per(T, "Concrete042A", 18.0, 0.4); x, y = tuile(T.s, 8.0), tuile(T.t, 8.0); d = etoile8(x, y, 1.95); X, Y = tuile(T.s + 4, 8.0), tuile(T.t + 4, 8.0); e = np.hypot(X, Y) - 0.95; k = np.minimum(d, e); T.h -= 0.35 * lisse(0.55, 0.0, k); T.c *= np.where(y + (Y < 0) * 0 < 0, 1 - 0.40 * lisse(0.45, 0.0, k), 1 - 0.10 * lisse(0.4, 0.0, k))[..., None]; T.mettre(np.abs(d - 0.75) - 0.06, "#8f8064", 0.45, haut=-0.1); T.a = np.where(k < 0, 0.0, 1.0); T.c *= (0.95 + 0.10 * per(T, 5061, 2, 2))[..., None]


# ------------------------------------------------------------------------------------------------ hublot, verrière
@image("hublot", 6)
def hublot_(T):
    """Panneau laqué blanc à rivets et hublot de laiton ; la vitre n'a que des reflets (on voit au travers)."""
    T.fond("#d5d4cb"); T.c *= (0.94 + 0.12 * per(T, 5071, 2, 3))[..., None]; grain_per(T, "CorrugatedSteel005", 24.0, 0.4); T.mettre(np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) - 0.10, "#4a4d4c", 0.8, haut=-0.2); [boulon(T, x, y, 0.26, six=False) for x in (1.0, 15.0) for y in (1.0, 5.7, 10.3, 15.0)]; [boulon(T, x, y, 0.26, six=False) for x in (5.7, 10.3) for y in (1.0, 15.0)]
    d = T.disque(8, 8, 5.9); T.c *= (1 - 0.45 * lisse(0.9, 0.0, T.disque(8.3, 8.6, 5.9)))[..., None]; k = T.m(d)[..., None]; c = T.c.copy(); acier(T, "#b58f45", 5072, "s", 0.5); T.c = c * (1 - k) + T.c * k; T.h += 0.5 * np.sqrt(np.clip(1 - ((-d - 0.75) / 0.75) ** 2, 0, 1)) * (d < 0) * (d > -1.5); [boulon(T, 8 + 5.15 * math.cos(a), 8 + 5.15 * math.sin(a), 0.30, "#cbb27a") for a in np.arange(10) * math.pi / 5 + 0.2]
    e = T.disque(8, 8, 4.35); T.mettre(np.abs(e) - 0.16, "#17191a", 1); q = ((T.s - 8) * 0.8 + (T.t - 8)) / 8.7; r = (np.abs(q + 0.18) < 0.10) | (np.abs(q - 0.10) < 0.03) | (e > -0.22); T.a = np.where((e < 0) & ~r, 0.0, 1.0); T.c = np.where(((e < 0) & r)[..., None], hexa("#c5d6d8"), T.c)


@image("verriere", 4)
def verriere(T):
    """Verrière : profilés d'acier sombre fins, verre clair, reflet en biais, poussière dans les angles (vraie transparence : matière transparente du jeu)."""
    b = np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)); q = per(T, 5081, 5, 3); T.fond("#a9c0c2"); a = 0.17 + 0.05 * q; t = (T.s * 0.62 + T.t * 0.78) / 16
    for m, l, k in ((0.46, 0.055, 0.34), (0.58, 0.014, 0.26), (0.95, 0.03, 0.18)): r = lisse(l + 0.012, l - 0.012, np.abs(t - m)); T.c = mel(T.c, hexa("#edf5f5"), r); a = np.maximum(a, k * r)
    p = lisse(3.0, 0.4, b) * (0.25 + 0.8 * q); T.c = mel(T.c, hexa("#9a8d70"), np.clip(p * 1.1, 0, 1)); a = np.maximum(a, 0.5 * np.clip(p, 0, 1)); f = b - 0.62; c = T.c.copy(); T.fond("#3d474b"); grain_per(T, "MetalPlates013", 18.0, 0.5); k = T.m(f)[..., None]; T.c = c * (1 - k) + T.c * k; T.mettre(np.abs(f) - 0.09, "#16191a", 0.9); T.h += 0.30 * lisse(0, 0.25, -f); T.a = np.maximum(a, k[..., 0])


# ------------------------------------------------------------------------------------------------ barreaux, treillis, câbles
def barreaux_ronds(T, xs, r, ys, coul, g, rouille_=0.35, plat=0.75):
    """Barreaux ronds debout, plats couchés rivetés ; le vide est vraiment vide."""
    d = np.full(T.s.shape, 9.0); T.fond(coul); grain_per(T, "MetalPlates013", 16.0, 0.7)
    for x in xs: b = np.abs(T.s - x) - r; q = np.clip((T.s - x) / r, -1, 1); T.c *= np.where(b < 0, 0.50 + 0.72 * np.sqrt(np.clip(1 - (q + 0.25) ** 2, 0, 1)), 1.0)[..., None]; d = np.minimum(d, b)
    for y in ys:
        b = np.abs(T.t - y) - plat; k = T.m(b)[..., None]; c = T.c.copy(); T.fond(np.clip(hexa(coul) * 1.12, 0, 1)); grain_per(T, "MetalPlates013", 16.0, 0.7, dec=(0.4, 0.2)); T.c = c * (1 - k) + T.c * k; T.h += 0.22 * lisse(0, 0.2, -b); T.mettre(np.abs(b) - 0.06, "#0f1112", 0.7); [T.mettre(T.disque(x, y, 0.30), "#8f9496", 1, haut=0.25, rond=0.25) for x in xs]; d = np.minimum(d, b); T.c *= np.where((T.t > y + plat) & (T.t < y + plat + 0.6), 0.72, 1.0)[..., None]
    q = per(T, g, 5, 4); k = lisse(0.62, 0.67, q + 0.10 * np.exp(-np.min([np.abs(T.t - y - plat) for y in ys], 0) / 0.5)); T.c = mel(T.c, hexa("#8a4f2c") * (0.7 + 0.6 * per(T, g + 1, 16, 2))[..., None], rouille_ * 2 * k); T.a = np.where(d < 0, 1.0, 0.0); T.b += 0.15


@image("iron_bars", 4, 16, PAQUET)
def iron_bars(T): barreaux_ronds(T, (1.6, 4.8, 8.0, 11.2, 14.4), 0.62, (8.0,), "#5f696f", 5101, 0.12)


@image("barreaux", 4)
def barreaux(T): barreaux_ronds(T, (2.0, 6.0, 10.0, 14.0), 0.80, (8.0,), "#566067", 5111, 0.16)


def treillis(coul, g):
    """Treillis soudé : cornières, croix de Saint-André, goussets boulonnés (mêmes pleins et mêmes vides qu'avant, contours nets)."""
    def f(T):
        s, t = T.s, T.t; a, b = np.abs(s - t) / 1.414 - 0.78, np.abs(s + t - 16) / 1.414 - 0.78; e = np.minimum(np.minimum(s, 16 - s), np.minimum(t, 16 - t)); co = np.minimum(s, 16 - s) + np.minimum(t, 16 - t); c = np.maximum(np.abs(s - 8) + np.abs(t - 8) - 2.95, np.maximum(np.abs(s - 8), np.abs(t - 8)) - 2.1); T.fond(coul); grain_per(T, "CorrugatedSteel005", 22.0, 0.5); T.c *= (0.90 + 0.18 * per(T, g, 3, 3))[..., None]; d = np.full(s.shape, 9.0)
        for q, h in ((a, 0.0), (b, 0.35), (co - 3.75, 0.55), (c, 0.65), (e - 1.5, 0.80)): k = q < 0; T.c *= np.where(~k & (q < 0.45) & (d < 0), 0.62, 1.0)[..., None]; T.h = np.where(k, h, T.h); T.c *= np.where(k & (q > -0.16), 1.18, 1.0)[..., None]; d = np.minimum(d, q)
        T.mettre(np.where(e < 1.5, np.abs(e - 0.70) - 0.09, 9), "#1a1c1d", 0.55, haut=-0.2); [boulon(T, x, y, 0.27) for x, y in [(8 + p * 1.05, 8 + q * 1.05) for p in (-1, 1) for q in (-1, 1)] + [(x, y) for x in (2.35, 13.65) for y in (2.35, 13.65)]]
        T.c = mel(T.c, hexa("#7d4a30"), 0.30 * lisse(0.5, 0.8, per(T, g + 3, 8, 3)) * lisse(-0.22, -0.02, d)); T.a = np.where(d < 0, 1.0, 0.0); T.c = np.where((d < 0)[..., None], T.c, hexa(coul) * 0.7); T.b += 0.15
    return f


image("construction/treillis_acier", 4)(treillis("#8b969d", 5121)); image("construction/treillis_rouge", 4)(treillis("#863328", 5131))


@image("cables", 4)
def cables(T):
    """Câbles arrachés qui pendent : gaines de couleurs, bouts dénudés."""
    T.fond("#1d1f21"); T.a[:] = 0
    for i, (x, l, a, c, r) in enumerate(((2.2, 12.5, 1.1, "#202326", 0.42), (4.6, 15.2, -1.4, "#7a2a20", 0.30), (6.9, 9.4, 1.0, "#202326", 0.36), (8.4, 15.6, 1.6, "#2b2e31", 0.46), (10.6, 11.6, -1.2, "#a8842a", 0.28), (12.4, 14.4, 1.3, "#202326", 0.40), (14.2, 7.6, -0.8, "#2d4f72", 0.30))):
        c0 = x + a * np.sin(T.t / 16 * math.pi * (1.1 + 0.1 * i)) * (T.t / 16) + 0.25 * np.sin(T.t * 0.9 + i); d = np.maximum(np.abs(T.s - c0) - r, T.t - l); q = np.clip((T.s - c0) / r, -1, 1); k = d < 0; T.c = np.where(k[..., None], hexa(c) * (0.55 + 0.75 * np.sqrt(np.clip(1 - (q + 0.3) ** 2, 0, 1)))[..., None], T.c); T.a = np.where(k, 1.0, T.a)
        for u in (-0.35, 0.0, 0.35): f = T.trait(float(c0[min(T.ny - 1, int(l * T.sy)), 0]) if False else x + a * math.sin(l / 16 * math.pi * (1.1 + 0.1 * i)) * (l / 16) + 0.25 * math.sin(l * 0.9 + i), l - 0.1, x + a * math.sin(l / 16 * math.pi * (1.1 + 0.1 * i)) * (l / 16) + 0.25 * math.sin(l * 0.9 + i) + u, l + 0.9) - 0.12; T.c = np.where((f < 0)[..., None], hexa("#c98a4a"), T.c); T.a = np.where(f < 0, 1.0, T.a)


# ------------------------------------------------------------------------------------------------ flaque, kilim, panneaux, toiles
FLAQUES = ((8.6, 7.4, 0.10, 1.0, 5141), (7.4, 8.8, 0.15, 2.4, 5151), (9.0, 7.0, 0.12, 4.1, 5161))        # rayons (ils débordent sur les voisines : elles se rejoignent), découpe du bord


def flaque(n, bord=False):
    """Flaque d'effluent, trois formes : jaune-vert sale, nappes plus sombres, quelques bulles. bord : la même, un peu plus grande et brune, posée dessous. Toutes les bordures
    passent sous toutes les nappes : là où les flaques se touchent on n'en voit aucune, il ne reste qu'un seul bord autour de la mare."""
    def f(T):
        rx, ry, bo, ph, g = FLAQUES[n]; e = 1.09 if bord else 1.0; x, y = (T.s - 15) / (rx * e), (T.t - 15) / (ry * e); an = np.arctan2(y, x); r = np.hypot(x, y); q = per(T, g, 5, 3); b = r + bo * np.sin(an * 3 + ph) + 0.08 * np.sin(an * 5 + ph * 2) + 0.05 * np.sin(an * 8 + ph) + 0.30 * (q - 0.5) - 1.18; a = np.random.default_rng(g)
        for _ in range(6): w, d, l = a.uniform(0, 6.28), a.uniform(1.25, 1.42), a.uniform(0.3, 0.8); b = np.minimum(b, (T.disque(15 + rx * d * math.cos(w), 15 + ry * d * math.sin(w), l * (1.35 if bord else 1))) / 6)
        T.a = np.where(b < 0, 1.0, 0.0)
        if bord: T.fond("#3d3a1c"); T.c *= (0.85 + 0.3 * per(T, g + 5, 8, 3))[..., None]; return
        T.fond("#7d8233"); T.c = mel(T.c, hexa("#5d6428"), 0.22 * lisse(0.45, 0.75, per(T, 5170, 4, 3))); T.c = mel(T.c, hexa("#8f7f3a"), 0.18 * lisse(0.5, 0.8, per(T, 5171, 6, 3))); T.b += 0.35
        for _ in range(9): u, v, l = a.uniform(9, 21), a.uniform(10, 20), a.uniform(0.18, 0.45); T.mettre(np.where(b < -0.15, np.abs(T.disque(u, v, l)) - 0.06, 9), "#a9a95c", 0.6)
    return f


for _n in range(3):
    image("flaque_toxique" + ("", "_2", "_3")[_n], 128 / 30, 30)(flaque(_n)); image("flaque_toxique_bord" + ("", "_2", "_3")[_n], 64 / 30, 30)(flaque(_n, True))


def modeles_flaque():
    """Trois formes, quatre sens ; bordures en bas, nappes au-dessus, chacune à sa hauteur (elles se recouvrent sans scintiller). Deux faces, comme avant ; plus de lumière propre."""
    A = DECORS.parents[1]; L = []
    for n in range(3):
        for k in range(4):
            nom = "flaque_toxique" + ("" if n + k == 0 else f"_{n * 4 + k + 1}"); i = n * 4 + (k * 2 + n) % 4; im = "heraliz_decors:block/flaque_toxique"; s = ("", "_2", "_3")[n]; pl = lambda y, t: {"from": [-7, y, -7], "to": [23, y, 23], "shade": False, "faces": {"up": {"texture": t, "uv": [0, 0, 16, 16]}}}
            (A / f"models/block/{nom}.json").write_text(json.dumps({"textures": {"f": im + s, "b": im + "_bord" + s, "particle": im}, "render_type": "minecraft:cutout_mipped", "ambientocclusion": False, "elements": [pl(round(0.08 + 0.03 * i, 2), "#b"), pl(round(0.50 + 0.03 * i, 2), "#f")]}, indent=1) + "\n", encoding="utf-8", newline="\n"); L.append({"model": f"heraliz_decors:block/{nom}", **({"y": 90 * k} if k else {})})
    (A / "blockstates/flaque_toxique.json").write_text(json.dumps({"variants": {"": L}}, indent=1) + "\n", encoding="utf-8", newline="\n")


@image("tapis_kilim", 8)
def kilim(T):
    """Kilim : bandes de losanges à degrés, laine teinte à la garance et à l'indigo, trame visible ; les bandes se suivent d'une case à l'autre."""
    q = 0.5; X, Y = np.floor(T.s / q) * q + q / 2, np.floor(T.t / q) * q + q / 2; R_, I_, O_, C_, V_ = "#a02c22", "#1f3d6b", "#cf9330", "#e6dac0", "#3f6446"; c = np.ones(T.c.shape) * hexa(R_)
    def pose(d, col): c[d < 0] = hexa(col)
    l = lambda x, p: np.abs((x / p) % 1 - 0.5) * p
    for y0, y1, f in ((0.0, 1.0, I_), (1.0, 1.5, C_), (7.5, 8.0, C_), (8.0, 9.0, I_), (9.0, 9.5, O_), (15.0, 15.5, O_)): pose(np.maximum(y0 - Y, Y - y1), f)
    e = l(X, 8.0) + np.abs(Y - 4.5) * 1.15; pose(e - 3.4, C_); pose(e - 2.7, I_); pose(e - 1.9, O_); pose(e - 1.1, R_); pose(e - 0.45, C_); e = l(X + 4, 8.0) + np.abs(Y - 4.5) * 1.15; pose(e - 0.95, V_)
    pose(np.maximum(9.5 - Y, Y - 15.0), V_ if False else "#8c2720"); e = l(X, 4.0) + np.abs(Y - 12.25) * 0.95; pose(np.maximum(e - 2.0, 0 * e - 9), O_); pose(e - 1.4, I_); pose(e - 0.8, C_); pose(np.where((Y > 9.5) & (Y < 15), l(X + 2, 4.0) + np.minimum(np.abs(Y - 9.75), np.abs(Y - 14.75)) - 0.8, 9), C_)
    T.c = c * (0.88 + 0.24 * per(T, 5151, 8, 3))[..., None]; k = (T.t / 0.25) % 1; m = ((T.s / 0.5 + np.floor(T.t / 0.25) * 0.5) % 1); T.h += 0.05 * np.sin(k * math.pi) + 0.05 * np.sin(m * math.pi); T.c *= (0.82 + 0.20 * np.sin(k * math.pi) + 0.08 * np.sin(m * math.pi))[..., None]; T.c = mel(T.c, hexa("#7a6a50"), 0.25 * lisse(0.5, 0.8, per(T, 5152, 2, 3)))


def panneau_polaire(coul, g):
    """Panneau isolant laqué : nervures, joint, vis à rondelle, givre fin dans les creux."""
    def f(T):
        T.fond(coul); T.c *= (0.93 + 0.14 * per(T, g, 2, 3))[..., None]; grain_per(T, "CorrugatedSteel005", 26.0, 0.5); x = T.s % 8
        for c in (2.0, 4.0, 6.0): d = np.abs(x - c) - 0.32; T.h += 0.22 * lisse(0.25, -0.15, d)
        j = np.minimum(x, 8 - x); T.mettre(j - 0.13, "#1a1412", 0.75, haut=-0.35, rond=0.15); T.c *= (1 + 0.16 * lisse(0.55, 0.25, np.abs(x - 0.42)))[..., None]
        for u in (1.0, 9.0):
            for y in (2.0, 10.0): T.c *= (1 - 0.35 * lisse(0.6, 0.3, np.hypot(T.s - u - 0.1, T.t - y - 0.18)))[..., None]; T.mettre(T.disque(u, y, 0.36), "#23262a", 1); T.mettre(T.disque(u, y, 0.24), "#b3b8ba", 1, haut=0.15, rond=0.15)
        T.c = mel(T.c, hexa("#e6eef1"), 0.30 * lisse(0.45, 0.10, j) * lisse(0.4, 0.8, per(T, g + 2, 8, 3))); T.b += 0.22
    return f


image("panneau_polaire_rouge", 4)(panneau_polaire("#a9332a", 5161)); image("panneau_polaire_orange", 4)(panneau_polaire("#80492c", 5171))


def toile(bandes, g):
    """Toile tendue : trame, plis doux, couture, bandes teintes un peu passées."""
    def f(T):
        c = np.ones(T.c.shape) * hexa(bandes[0][2])
        for a, b, k in bandes: m = (T.s >= a) & (T.s < b); c[m] = hexa(k)
        T.c = c * (0.90 + 0.18 * per(T, g, 2, 3))[..., None]; q = 0.5 + 0.5 * np.sin(2 * math.pi * T.s / 8 + 0.12 * np.sin(2 * math.pi * T.t / 16)); T.h += 0.14 * q; T.c *= (0.95 + 0.08 * q)[..., None]; u, v = (T.s / 0.25) % 1, (T.t / 0.25) % 1; T.c *= (0.90 + 0.10 * np.sin(u * math.pi) + 0.08 * np.sin(v * math.pi))[..., None]; T.c = mel(T.c, hexa("#8a7a5c"), 0.22 * lisse(0.5, 0.8, per(T, g + 1, 3, 3)))
    return f


C_T = "#e3d9c1"; image("toile_safran", 4)(toile(((0, 16, "#c98f35"),), 5181)); image("toile_rayee_rouge", 4)(toile(((0, 16, C_T), (0.5, 4.0, "#a8372b"), (5.0, 5.6, "#a8372b"), (8.5, 12.0, "#a8372b"), (13.0, 13.6, "#a8372b")), 5191)); image("toile_rayee_bleue", 4)(toile(((0, 16, C_T), (0.5, 4.0, "#2f5583"), (5.0, 5.6, "#2f5583"), (8.5, 12.0, "#2f5583"), (13.0, 13.6, "#2f5583")), 5201))


@image("filet_camo", 16, 16, UTILS)
def filet_camo(T):
    """Filet de camouflage : mailles de corde et lanières de tissu découpées, trois verts et un brun (l'image couvre neuf cases)."""
    T.fond("#4b4a32"); T.a[:] = 0; k = 48 / 16; s, t = T.s * k, T.t * k; u, v = ((s + t) / 2.4) % 1 - 0.5, ((s - t) / 2.4) % 1 - 0.5; m = np.minimum(np.abs(u), np.abs(v)) < 0.055; T.a = np.where(m, 1.0, T.a); a = np.random.default_rng(521); tons = [hexa(c) for c in ("#5d7034", "#46592c", "#77804a", "#6b5a38", "#3c4c2a")]; z = per(T, 5211, 3, 3)
    for i in range(1050):
        x, y = a.uniform(0, 48, 2); q = z[int(y / 48 * T.ny) % T.ny, int(x / 48 * T.nx) % T.nx]
        if q < 0.45 and a.random() < 0.93: continue
        w, l, an = a.uniform(0.35, 0.75), a.uniform(1.0, 2.4), a.uniform(0, math.pi); c, d = math.cos(an), math.sin(an)
        for ox in (-48, 0, 48):
            for oy in (-48, 0, 48):
                if not (-3 < x + ox < 51 and -3 < y + oy < 51): continue
                i0, i1, j0, j1 = [int(np.clip(b, 0, T.nx)) for b in ((x + ox - 2.6) / 48 * T.nx, (x + ox + 2.6) / 48 * T.nx, (y + oy - 2.6) / 48 * T.ny, (y + oy + 2.6) / 48 * T.ny)]; g = (slice(j0, j1), slice(i0, i1)); p, r = (s[g] - x - ox) * c + (t[g] - y - oy) * d, -(s[g] - x - ox) * d + (t[g] - y - oy) * c; e = (np.abs(p) < l) & (np.abs(r - 0.25 * np.sin(p * 2.2)) < w * (1 - 0.35 * np.abs(np.sin(p * 3.1)))); T.c[g] = np.where(e[..., None], tons[int(a.integers(5)) if a.random() < 0.35 else int(q * 9) % 5] * (0.70 + 0.45 * (r / w * 0.5 + 0.5))[..., None], T.c[g]); T.a[g] = np.where(e, 1.0, T.a[g])


def cuire(fn, D, w):
    f = Face((0, w, 0), (1, 0, 0), (0, -1, 0), w, w, fn, rond=0.0, D=D); f.pw = f.ph = int(round(w * D)); T = Toile(f, float(D)); fn(T); r = T.finir(); a = np.clip(r * 255 + 0.5, 0, 255).astype(np.uint8); return a


PARTIELLES = ("verriere",)                                                      # vraie transparence ; les autres : chaque point plein ou vide


def main():
    for n, (fn, D, w, dos) in IMAGES.items():
        if len(sys.argv) > 1 and n.split("/")[-1] not in sys.argv[1:]: continue
        a = cuire(fn, D, w)
        if n not in PARTIELLES:
            a[..., 3] = np.where(a[..., 3] > 114, 255, 0); v = a[..., 3] == 0
            if v.any() and not v.all(): a[v, :3] = a[~v][:, :3].mean(0).astype(np.uint8)                 # couleur du plein dans le vide : pas de liseré de loin
        if n.startswith("flaque_toxique") and "bord" not in n:                 # nappe : rien ne doit marquer le contour, les morceaux se fondent
            m = a[..., 3] > 0; e = m.copy()
            for _ in range(5): e = e & np.roll(e, 1, 0) & np.roll(e, -1, 0) & np.roll(e, 1, 1) & np.roll(e, -1, 1)
            a[m & ~e, :3] = np.median(a[e][:, :3], 0).astype(np.uint8)
        dos.mkdir(parents=True, exist_ok=True); Image.fromarray(a, "RGBA").save(dos / f"{n}.png", optimize=True); print("[matières]", n, a.shape[1], "points", "percée à %.0f %%" % (100 * (a[..., 3] < 128).mean()) if (a[..., 3] < 250).any() else "")
    modeles_flaque(); f = RES / "assets/heraliz_decors/models/block/hublot.json"; d = json.loads(f.read_text(encoding="utf-8")); d["render_type"] = "minecraft:cutout_mipped"; f.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
