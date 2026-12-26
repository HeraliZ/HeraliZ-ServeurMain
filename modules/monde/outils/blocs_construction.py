#!/usr/bin/env python3
"""Blocs de construction de la nouvelle île (BlocsConstruction.java, heraliz_decors) : images, modèles, états, objets et textes fr / en / ru.

    python modules/monde/outils/blocs_construction.py [--seul nom...]      (réécrit tout ; à relancer après un changement de la liste)

Images de 32 points comme nos blocs refaits du 23/12 (enduit_ocre...), peintes huit fois plus grand puis réduites. Règles communes :
- tout se raccorde des quatre côtés, aussi d'une variante à l'autre : ce qui touche un bord (tuile à cheval, moellon, tache) est le même dans
  toutes les variantes, seul le milieu change ;
- rien ne saute aux yeux de loin : les grandes nuances sont aplanies, les traces d'usure ne sont que dans des variantes rares ;
- toits : rangs de 8 points (un quart de bloc), ils tombent juste sur les marches et les dalles. Les escaliers ont leurs propres modèles, sans
  ombre par face (« shade » faux) et avec les rangs qui tournent avec la pente : un toit se lit comme une pente, pas comme un escalier. Même
  nombre de faces que l'escalier de Minecraft ; arêtiers et noues dessinés aux angles, rive de bois sur les pignons.
Rien n'est lu ni copié d'une image d'un autre auteur ; graines fixes : relancer redonne les mêmes images.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE / "modules/boutique/outils/caisses"))
from peinture import bruit, doux, flou, mel, relief, rvb   # noqa: E402

A = Path(__file__).resolve().parents[1] / "src/client/resources/assets/heraliz_decors"
PACK = Path(__file__).resolve().parents[1] / "src/client/resources/resourcepacks/heraliz_terrain/assets/minecraft/textures/block"
N, F = 32, 8                                                              # points de l'image, finesse de la peinture
C = N * F
X, Y = np.meshgrid((np.arange(C) + .5) / F, (np.arange(C) + .5) / F)      # position en points de l'image finale


# ------------------------------------------------------------------------------------------------ aides
def b(fy, fx, g, o=4, gain=.5):
    return bruit(C, C, fy, fx, g, o, gain)


def uni(*c):
    return np.ones((C, C, 3), np.float32) * rvb(*c)


def milieu(marge=5.0):
    """1 au milieu du bloc, 0 sur les bords : ce qui change d'une variante à l'autre."""
    d = np.minimum(np.minimum(X, N - X), np.minimum(Y, N - Y))
    return doux(.6, marge, d)


def par_case(tons, idx, r, k):
    return np.stack([rvb(*t) for t in tons])[idx[r, k]]


def tirage(forme, n, g, fixe, var):
    """Numéros au hasard ; ceux des cases « fixe » (à cheval sur un bord) ne dépendent pas de la variante."""
    a, v = np.random.default_rng(g).integers(0, n, forme), np.random.default_rng(g * 31 + 7 * var + 1).integers(0, n, forme)
    return np.where(fixe, a, v)


def rangs(larg, haut=8, decal=.5):
    r = np.floor(Y / haut).astype(int)
    u = X / larg + decal * (r % 2)
    return r, np.floor(u).astype(int) % int(N / larg), Y / haut - r, u - np.floor(u)


def decoupe_rangs(bords, haut=8):
    """Rangs découpés à des largeurs libres : numéro de pièce, distance au bord de pièce (points), rang, hauteur dans le rang."""
    r = np.floor(Y / haut).astype(int)
    k, d = np.zeros((C, C), int), np.zeros((C, C), np.float32)
    for i, l in enumerate(bords):
        m = r == i
        x = X[m]
        l = np.array(l, float)
        q = np.searchsorted(l, x, side="right") - 1                       # -1 : la pièce à cheval sur le bord gauche
        g_, s = np.where(q < 0, l[-1] - N, l[np.maximum(q, 0)]), np.where(q + 1 >= len(l), l[0] + N, l[np.minimum(q + 1, len(l) - 1)])
        k[m], d[m] = q % len(l), np.minimum(x - g_, s - x)
    return r, k, Y / haut - r, d


def reduire(a):
    a = np.clip(a, 0, 1).reshape(N, F, N, F, 3).mean((1, 3))
    v = sum(np.roll(a, s, (0, 1)) for s in ((1, 0), (-1, 0), (0, 1), (0, -1))) / 4
    return a + (a - v) * .22                                              # un peu de nerf après la réduction


def aplanir(a, s=48, k=.7):
    """Enlève les grandes nuances (celles qui font un motif de loin), garde la moyenne et le détail. s : en points de peinture."""
    g = flou(a, s)
    return a - (g - g.mean((0, 1))) * k


def palette(images, n=30):
    """Mêmes tons francs pour toutes les images d'une matière."""
    noms = list(images)
    g = np.concatenate([np.clip(images[k], 0, 1) for k in noms], 1)
    q = Image.fromarray((g * 255 + .5).astype(np.uint8)).quantize(n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    q = np.asarray(q)
    return {k: q[:, i * N:(i + 1) * N] for i, k in enumerate(noms)}


# ------------------------------------------------------------------------------------------------ toits (vus de face : le bas du toit en bas)
def tuile_brune(var):
    r, k, fy, fu = rangs(8)
    fixe = np.zeros((4, 4), bool)
    fixe[1::2, 0] = True
    tons = [(106, 85, 70), (97, 78, 65), (115, 92, 75), (92, 75, 64), (109, 91, 77)]
    c = par_case(tons, tirage((4, 4), 5, 11, fixe, var), r, k)
    cyl = np.sqrt(np.clip(1 - ((fu - .46) * 1.98) ** 2, 0, 1))
    bas = 1.0 - .20 * (1 - cyl)
    m = doux(bas + .03, bas - .03, fy)
    n, f = b(6, 6, 12), b(40, 40, 13, 3)
    c = c * (1 + (n - .5) * .22 + (f - .5) * .20)[..., None]
    c = mel(c, rvb(132, 116, 102), np.clip(cyl - .55, 0, 1) * doux(.45, .75, n) * .60)          # patine claire sur l'arrondi
    H = m * (cyl * 1.7 + fy * 1.2) * F
    c = relief(c, flou(H, 1.6), .85)
    c = c * (1 - .50 * (1 - m) - .34 * doux(.30, .02, fy) * m)[..., None]                       # ombre du rang du dessus
    if var:
        mo = doux(.56, .72, b(5, 5, 40 + var)) * doux(.35, .95, fy) * milieu() * m
        c = mel(c, rvb(92, 92, 56) * (.80 + .5 * f)[..., None], mo * .75)
    return c


def tuile_grise(var):
    r, k, fy, fu = rangs(8)
    fixe = np.zeros((4, 4), bool)
    fixe[1::2, 0] = True
    tons = [(126, 118, 109), (117, 110, 103), (135, 127, 117), (110, 104, 98), (128, 122, 115)]
    c = par_case(tons, tirage((4, 4), 5, 21, fixe, var), r, k)
    n, f = b(8, 8, 22), b(44, 44, 23, 3)
    c = c * (1 + (n - .5) * .16 + (f - .5) * .18)[..., None]
    j = np.minimum(fu, 1 - fu) * 8
    H = (fy * 1.7 + doux(0, .9, j) * .30) * F
    c = relief(c, flou(H, 1.3), .95)
    c = c * (1 - .30 * doux(.55, .15, j) - .50 * doux(.21, .0, fy) + .08 * doux(.72, .92, fy))[..., None]
    if var:
        li = doux(.60, .74, b(7, 7, 60 + var)) * milieu()
        c = mel(c, rvb(146, 142, 112) * (.85 + .35 * f)[..., None], li * .55)
    return c


def bardeau(var):
    bords = [(0, 6, 13, 18, 26), (3, 9, 17, 22, 29), (0, 8, 13, 21, 27), (4, 11, 16, 24, 30)]
    r, k, fy, d = decoupe_rangs(bords)
    fixe = np.zeros((4, 5), bool)
    fixe[1::2, 4] = True
    tons = [(140, 133, 122), (126, 119, 109), (151, 144, 133), (116, 108, 98), (134, 125, 111)]
    c = par_case(tons, tirage((4, 5), 5, 31, fixe, var), r, k)
    fil, n = b(5, 60, 32, 3), b(6, 9, 33)
    c = c * (1 + (fil - .5) * .46 + (n - .5) * .18)[..., None]
    e = 1 - np.random.default_rng(34).uniform(0, .17, (4, 5))[r, k]       # bas des bardeaux pas tout à fait alignés
    m = doux(e + .03, e - .03, fy)
    H = m * (fy * 1.6 + doux(0, .7, d) * .5 + (fil - .5) * .35) * F
    c = relief(c, flou(H, 1.2), .95)
    return c * (1 - .48 * doux(.50, .10, d) * m - .52 * (1 - m) - .34 * doux(.22, .0, fy))[..., None]


def tole_grise(var):
    p = X / 4 * 2 * np.pi
    n, f = b(4, 4, 41), b(40, 6, 42, 3)
    c = uni(156, 160, 162) * (1 + .15 * np.cos(p - .7) + .05 * np.cos(2 * p - 1.2))[..., None] * (1 + (n - .5) * .12 + (f - .5) * .07)[..., None]
    fy = Y / 16 - np.floor(Y / 16)
    c = c * (1 - .42 * doux(.945, .985, fy) - .20 * doux(.07, .0, fy) + .10 * doux(.86, .93, fy) * doux(.985, .94, fy))[..., None]   # recouvrement
    vis, rou = np.zeros((C, C), np.float32), np.zeros((C, C), np.float32)
    rg = np.random.default_rng(43)
    for x0 in range(2, N, 8):
        for y0 in (13.0, 29.0):
            vis = np.maximum(vis, doux(.85, .45, np.hypot(X - x0, Y - y0)))
            l, a = rg.uniform(3, 9), rg.uniform(.25, .8)                                          # coulure sous la vis, passe au bloc du dessous
            rou = np.maximum(rou, a * np.exp(-((X - x0) / .75) ** 2) * doux(l, .3, (Y - y0) % N))
    c = mel(c, rvb(128, 98, 78), rou * (.30 + .40 * n))
    if var:
        t = doux(.60, .74, b(5, 7, 70 + var)) * milieu()                                          # nappes ternies, sans point de rouille qui revient
        c = mel(c, rvb(146, 144, 140) * (.90 + .2 * f)[..., None] * (1 + .12 * np.cos(p - .7))[..., None], t * .30)
    return mel(c, rvb(88, 88, 88), vis * .85)


def chaume(var):
    fil, gros = b(4, 64, 51, 2), b(3, 26, 52, 3)
    e = (b(1, 14, 53, 3) - .5) * 8.0                                      # bord inférieur des bottes, irrégulier
    fy = ((Y + e) / 16) % 1
    tons = [(106, 92, 69), (122, 106, 79), (140, 122, 92), (156, 138, 106)]
    q = np.clip(((fil * .62 + gros * .38) - .22) / .56, 0, .999)
    c = np.stack([rvb(*t) for t in tons])[(q * 4).astype(int)]
    H = (fil * 1.0 + gros * 1.2 + fy * .7) * F * .8
    c = relief(c, flou(H, 1.0), .85)
    c = c * (1 - (.12 + .30 * gros) * doux(.16, .0, fy) - .12 * doux(.6, 0, fy) + .08 * doux(.5, .95, fy))[..., None]
    if var:
        m = doux(.58, .74, b(5, 5, 80 + var)) * milieu()
        c = mel(c, rvb(104, 100, 70) * (.7 + .6 * fil)[..., None], m * .55)
    return c


TOITS = {"tuile_brune": tuile_brune, "tuile_grise": tuile_grise, "bardeau": bardeau, "tole_grise": tole_grise, "chaume": chaume}
#          bois ou métal de la rive (pignon), pièce d'arêtier, creux de la noue
RIVES = {"tuile_brune": ((96, 80, 66), (124, 84, 66), (92, 94, 96)), "tuile_grise": ((98, 92, 84), (128, 121, 112), (92, 94, 96)),
         "bardeau": ((104, 94, 82), (142, 134, 122), (96, 98, 100)), "tole_grise": ((150, 154, 157), (170, 174, 176), (112, 116, 119)),
         "chaume": ((118, 102, 76), (150, 132, 100), (104, 92, 68))}


def rampant(p):
    """La même matière vue du dessus : le bas du toit à gauche (ouest)."""
    return np.rot90(p, -1).copy()


def angle(nom, p, noue):
    """Dessus d'une marche d'angle : deux pentes qui se rencontrent sur la diagonale, avec un arêtier (angle sortant) ou une noue (rentrant)."""
    o, n = rampant(p), np.rot90(p, 2)
    x, y = np.meshgrid(np.arange(N) + .5, np.arange(N) + .5)
    a = np.where(((x > y) if noue else (x < y))[..., None], o, n)
    d, t = (x - y) / 1.414, (x + y) / 1.414
    _, sail, creux = RIVES[nom]
    if noue:
        c = rvb(*creux) * (.72 + .28 * np.clip(np.abs(d) / 2.2, 0, 1))[..., None]
        m = doux(2.7, 2.0, np.abs(d))
    else:
        c = rvb(*sail) * (1.10 - .16 * d)[..., None] * (1 - .34 * doux(1.0, .3, t % 5.66))[..., None]
        m = doux(2.6, 1.9, np.abs(d))
        a = a * (1 - .30 * doux(4.2, 2.4, np.abs(d)))[..., None]
    return mel(a, c, m)


def rive(nom, p):
    """Bout du toit vu du pignon (escalier qui monte vers la droite) : tranche des tuiles le long des marches, planche de rive dessous."""
    x, y = np.meshgrid(np.arange(N) + .5, np.arange(N) + .5)
    d = np.where(x < 16, np.minimum(y - 16, x), np.minimum(y, np.where(y < 16, x - 16, 99)))          # distance au bord de la marche
    bois = np.ones((N, N, 1)) * (rvb(*RIVES[nom][0]) * (.92 + .16 * np.random.default_rng(5).random((N, 1, 1))))
    bois = bois * (1 - .30 * (np.floor(y) % 8 == 7))[..., None]
    if nom == "chaume":
        c = rvb(132, 114, 86) * (.70 + .5 * np.random.default_rng(6).random((N, N)))[..., None]
    else:
        tr = np.where(((x // 4) + (y // 4)) % 2 == 0, 1.0, .88)[..., None]
        c = mel(bois, p.mean((0, 1)) * 1.18 * tr, (d < 3).astype(float))
        c = c * (1 - .42 * ((d >= 3) & (d < 4.2)))[..., None]
    return c * .80


def dessous():
    """Sous-face des toits : voliges sombres (déjà à l'ombre : le modèle n'en ajoute pas)."""
    r = np.floor(Y / 8).astype(int)
    fy, fil, n = Y / 8 - r, b(50, 4, 91, 3), b(5, 5, 92)
    c = uni(84, 68, 54) * (np.array([.94, 1.04, .90, 1.0])[r] * (1 + (fil - .5) * .35 + (n - .5) * .14))[..., None]
    return c * (1 - .55 * doux(.90, .97, fy) - .3 * doux(.10, .02, fy))[..., None]


# ------------------------------------------------------------------------------------------------ murs
def enduit(base, g, var):
    """Enduit taloché : relief doux, aucune tache dans les variantes courantes, une fine fissure dans la rare."""
    def champ(s):
        return b(9, 9, s, 4, .55), b(3, 3, s + 1, 3), b(48, 48, s + 2, 2)
    m = milieu(9)
    l1, l2, l3 = [p * (1 - m) + q * m for p, q in zip(champ(g), champ(g + 10 * var))]
    c = uni(*base) * (1 + (l1 - .5) * .10 + (l2 - .5) * .05 + (l3 - .5) * .05)[..., None]
    H = (l1 * .85 + l3 * .16) * F
    if var == 2:
        rg = np.random.default_rng(g + 5)
        x, y, a = 9.0, 6.0, 1.05
        fis = np.zeros((C, C), np.float32)
        for i in range(60):
            fis = np.maximum(fis, doux(.42, .14, np.hypot(X - x, Y - y)) * min(1, i / 10, (60 - i) / 18))
            a = .75 * (a + rg.normal(0, .30)) + .25
            x, y = x + np.cos(a) * .32, y + np.sin(a) * .32
        H = H - flou(fis, 2) * 7
        c = c * (1 - .26 * fis)[..., None]
        c = c * (1 - .07 * doux(.62, .76, b(4, 4, g + 8)) * milieu(8))[..., None]
    return aplanir(relief(c, flou(H, 1.4), .72), 40, .8)


def bardage(tons, nu, g, var, peint):
    """Clins de bois : quatre lames par bloc, chacune en biais, ombre nette dessous."""
    r = np.floor(Y / 8).astype(int)
    fy = Y / 8 - r
    base = np.random.default_rng(g).integers(0, len(tons), 4)
    c = np.stack([rvb(*t) for t in tons])[base[r]]
    fil, n, f = b(34, 3, g + 1, 4), b(6, 4, g + 2), b(50, 20, g + 3, 2)
    c = c * (1 + (fil - .5) * (.12 if peint else .42) + (n - .5) * .10 + (f - .5) * .07)[..., None]
    rg = np.random.default_rng(g * 13 + var)
    j = np.zeros((C, C), np.float32)
    for i in range(4):                                                    # un bout de lame ici ou là, jamais sur un bord
        if var and rg.random() < .38:
            j = np.maximum(j, doux(.75, .35, np.abs(X - rg.uniform(7, 25))) * (r == i))
    H = (fy * 1.9 + (fil - .5) * (.25 if peint else .6)) * F
    c = relief(c, flou(H, 1.2), .75)
    if peint:                                                             # peinture écaillée : le bois gris apparaît
        u = b(9, 12, g + 4 + 9 * var, 4, .6) + .10 * doux(.55, 1, fy) + .22 * flou(j, 6)
        seuil = (.90, .88, .86, .82)[var]
        e = doux(seuil, seuil + .035, u) * milieu(4)
        nb = uni(*nu) * (.86 + .5 * (fil - .3))[..., None]
        c = mel(c * (1 - .10 * np.clip(flou(e, 4) * 2, 0, 1) * (1 - e))[..., None], nb, e * .55)
    elif var:
        q = doux(.60, .74, b(5, 7, g + 20 + var)) * milieu()
        c = mel(c, uni(*nu) * (.8 + .5 * fil)[..., None], q * .5)
    c = c * (1 - .46 * doux(.13, .0, fy) - .10 * doux(.30, .1, fy) + .07 * doux(.80, .93, fy))[..., None]     # ombre sous la lame du dessus
    return aplanir(c * (1 - .55 * j)[..., None], 60, .5)


def moellons(g, lits, ax, var, tons, joint, creux):
    """Pierres irrégulières en lits : pavage de Voronoï aplati qui se raccorde ; pierres du bord communes à toutes les variantes."""
    rg = np.random.default_rng(g)
    s = []
    for y0, n in lits:
        x0 = rg.uniform(0, N)
        for q in range(n):
            s.append(((x0 + (q + rg.uniform(-.20, .20)) * N / n) % N, y0 + rg.uniform(-.9, .9)))
    w = (b(7, 7, g + 1) - .5) * 2.4
    d = np.zeros((len(s), C, C), np.float32)
    for i, (sx, sy) in enumerate(s):
        dx, dy = (X + w - sx + N / 2) % N - N / 2, (Y + w * .6 - sy + N / 2) % N - N / 2
        d[i] = ((np.abs(dx) * ax) ** 2.6 + np.abs(dy) ** 2.6) ** (1 / 2.6)
    o = np.argsort(d, 0)[:2]
    a, c2 = np.take_along_axis(d, o, 0)
    k, e = o[0], c2 - a
    bord = np.zeros(len(s), bool)
    bord[np.unique(np.concatenate([k[0], k[-1], k[:, 0], k[:, -1]]))] = True
    t = tirage((len(s), 1), len(tons), g + 2, bord[:, None], var)[:, 0]
    c = np.stack([rvb(*q) for q in tons])[t[k]]
    n, f = b(10, 10, g + 4), b(44, 44, g + 5, 3)
    c = c * (1 + (n - .5) * .26 + (f - .5) * .22)[..., None]
    m = doux(.35, 1.05, e)
    H = (doux(0, 3.4, e) * 1.7 + (n - .5) * 1.5 + (f - .5) * .4) * F * m
    c = relief(c, flou(H, 1.6), .66)
    return mel(rvb(*joint) * (.8 + .5 * f)[..., None], c, m) * (1 - creux * doux(1.6, .4, e))[..., None]


def pierre_seche(var):
    lits = [(4, 2), (12, 3), (20, 2), (28, 3)]
    return aplanir(moellons(104, lits, .52, var, [(170, 160, 141), (159, 150, 133), (180, 170, 151), (150, 142, 127), (166, 153, 132)], (104, 96, 82), .10), 60, .6)


def briques(g, var, tons, joint):
    r, k, fy, fu = rangs(8, 4)
    fixe = np.zeros((8, 4), bool)
    fixe[1::2, 0] = True
    c = par_case(tons, tirage((8, 4), len(tons), g, fixe, var), r, k)
    n, f = b(12, 12, g + 1), b(48, 48, g + 2, 3)
    c = c * (1 + (n - .5) * .16 + (f - .5) * .20)[..., None]
    e = np.minimum(np.minimum(fu, 1 - fu) * 8, np.minimum(fy, 1 - fy) * 4) + (n - .5) * .25
    m = doux(.34, .62, e)
    c = relief(c, flou(m * 1.1 * F + (f - .5) * 3, 1.0), .85)
    j = rvb(*joint) * (.88 + .24 * f)[..., None]
    return mel(j * (1 - .14 * doux(.5, .1, fy))[..., None], c, m)


def brique_claire(var):
    return aplanir(briques(121, var, [(197, 170, 149), (188, 160, 140), (207, 182, 160), (178, 151, 132), (199, 176, 158)], (210, 202, 188)), 60, .6)


# ------------------------------------------------------------------------------------------------ sols envahis
def feuille(c, x, y, a, l, ton, ombre=.45):
    """Une petite feuille (losange arrondi, nervure) posée à l'endroit donné ; se raccorde aux bords."""
    dx, dy = (X - x + N / 2) % N - N / 2, (Y - y + N / 2) % N - N / 2
    u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
    q = np.abs(v) - .42 * l * np.clip(1 - (u / l) ** 2, 0, 1)
    m = doux(.16, -.10, q) * (np.abs(u) < l)
    o = np.roll(flou(m, 3), (4, 3), (0, 1))
    c = c * (1 - ombre * np.clip(o * 1.2, 0, 1) * (1 - m))[..., None]
    return mel(c, rvb(*ton) * (1.08 - .20 * (v > 0) - .15 * doux(.18, .06, np.abs(v)))[..., None], m)


def brins(c, g, nb, tons, long):
    """Brins d'herbe ou aiguilles : traits fins au hasard."""
    rg = np.random.default_rng(g)
    for _ in range(nb):
        x, y = rg.uniform(0, N, 2)
        a, l = rg.uniform(0, np.pi), rg.uniform(*long)
        dx, dy = (X - x + N / 2) % N - N / 2, (Y - y + N / 2) % N - N / 2
        u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
        c = mel(c, rvb(*tons[rg.integers(len(tons))]), doux(.42, .18, np.abs(v)) * (np.abs(u) < l / 2) * .85)
    return c


def litiere(var):
    n, f = b(7, 7, 131), b(40, 40, 132, 3)
    c = uni(92, 80, 56) * (.80 + .22 * n + .22 * f)[..., None]
    c = brins(c, 133 + var, 90, [(112, 90, 58), (76, 60, 42), (128, 104, 68)], (3, 7))
    tons = [(118, 95, 65), (104, 84, 59), (134, 111, 77), (90, 72, 50), (113, 101, 68), (119, 92, 63), (100, 96, 61), (143, 123, 88)]
    rg = np.random.default_rng(134 + 10 * var)
    for i in range(64):
        c = feuille(c, *rg.uniform(0, N, 2), rg.uniform(0, 2 * np.pi), rg.uniform(1.9, 3.7), tons[rg.integers(len(tons))])
        if i % 8 == 7:
            c = brins(c, 1000 * var + i, 5, [(96, 104, 54), (112, 116, 64), (84, 92, 48)], (2, 5))
    c = mel(c, rvb(92, 100, 54) * (.7 + .7 * f)[..., None], doux(.50, .66, b(6, 6, 135 + 3 * var)) * .62)
    return aplanir(c, 34, .9)


def mousse_sol(var):
    n, g_, f = b(8, 8, 141 + var, 4, .6), b(17, 17, 151 + var, 3), b(56, 56, 161 + var, 2)
    q = np.clip((n * .45 + g_ * .35 + f * .30 - .30) / .50, 0, .999)
    tons = [(64, 74, 40), (76, 88, 46), (87, 100, 52), (98, 111, 59), (112, 123, 68)]
    c = np.stack([rvb(*t) for t in tons])[(q * 5).astype(int)]
    c = c * (.70 + .34 * doux(.30, .66, n) + .26 * doux(.32, .68, g_))[..., None]                    # coussins clairs, creux sombres
    c = mel(c, rvb(84, 70, 50) * (.8 + .5 * f)[..., None], doux(.40, .30, n) * doux(.55, .40, g_) * .75)        # terre qui affleure
    return aplanir(c, 34, .85)


def flanc(dessus, g):
    """Flanc d'un sol de forêt : le même tapis que le dessus, quelques poches de terre. Se raccorde dans les deux sens, donc s'empile sans
    couture, et garde la couleur moyenne du dessus : sur une pente, aucun carré brun ne ressort."""
    t = np.asarray(Image.open(PACK / "dirt.png").convert("RGB"), np.float32)[:N, :N] / 255
    q = reduire(np.repeat(b(5, 4, g, 3)[..., None], 3, 2))[..., 0]
    k = doux(.60, .68, q)
    t = t * (dessus.mean((0, 1)) / t.mean((0, 1))) * .82
    a = mel(dessus * (1 - .25 * doux(.52, .60, q) * (1 - k))[..., None], t, k)
    return np.clip(a * (dessus.mean((0, 1)) / a.mean((0, 1))), 0, 1)


def fentes(g, nb):
    """Fissures qui naissent et meurent dans le bloc, avec quelques touffes : (creux, herbe) en points de l'image."""
    rg = np.random.default_rng(g)
    q = {"m": np.zeros((C, C), np.float32), "h": np.zeros((C, C), np.float32)}

    def court(x, y, a, n, l):
        touffes = set(rg.integers(4, max(5, n - 4), 2).tolist())
        for i in range(n):
            e = l * min(1, (n - i) / 14, (i + 4) / 10)
            q["m"] = np.maximum(q["m"], doux(e + .28, e - .12, np.hypot(X - x, Y - y)))
            if i in touffes:
                for _ in range(rg.integers(4, 9)):
                    q["h"] = np.maximum(q["h"], doux(.85, .35, np.hypot(X - x - rg.normal(0, 1.3), Y - y - rg.normal(0, 1.3))))
            a += rg.normal(0, .17)
            x, y = x + np.cos(a) * .55, y + np.sin(a) * .55
            if not (1.6 < x < N - 1.6 and 1.6 < y < N - 1.6):
                break
            if rg.random() < .035 and n - i > 14:
                court(x, y, a + rg.choice((-1, 1)) * rg.uniform(.7, 1.3), (n - i) // 2, l * .75)
    for _ in range(nb):
        a = rg.uniform(0, 2 * np.pi)
        court(16 - np.cos(a) * 13 + rg.normal(0, 3), 16 - np.sin(a) * 13 + rg.normal(0, 3), a, 56, .50)
    return [q[k].reshape(N, F, N, F).mean((1, 3)) for k in "mh"]


# graine dont les bords sont garnis d'herbe à moitié : le trottoir ne montre pas une grille verte d'un bloc sur l'autre
BORD_TROTTOIR = min(range(300, 420), key=lambda g: sum(abs((q > .54).mean() - .38) for q in (lambda u: (u[0], u[:, 0]))(bruit(N, N, 5, 5, g, 2))))
HERBES = [(96, 104, 58), (110, 116, 68), (82, 92, 50), (124, 126, 80)]


def bitume_fissure(var):
    c = np.asarray(Image.open(PACK / "black_wool.png").convert("RGB"), np.float32)[:N, :N] / 255
    m, h = fentes(173 + 2 * var, (1, 2, 1, 2)[var])
    rg = np.random.default_rng(175 + var)
    c = c * (1 + .10 * np.roll(m, 1, 0) * (1 - m))[..., None]
    c = mel(c, rvb(50, 48, 44), np.clip(m * 1.1, 0, 1) * .80)
    v = np.stack([rvb(*t) for t in HERBES])[rg.integers(0, 4, (N, N))]
    return mel(c, v, np.clip(h * 1.4, 0, 1) * (rg.random((N, N)) < .78))


def trottoir_envahi(var):
    c = np.asarray(Image.open(PACK / "smooth_stone.png").convert("RGB"), np.float32)[:N, :N] / 255
    rg = np.random.default_rng(181 + var)
    x, y = np.meshgrid(np.arange(N) + .5, np.arange(N) + .5)
    d = np.minimum(np.minimum(np.abs(x - 16), np.minimum(x, N - x)), np.minimum(np.abs(y - 16), np.minimum(y, N - y)))   # distance au joint
    q = (x > 16).astype(int) + 2 * (y > 16).astype(int)
    penche = rg.normal(0, .06, (4, 2))
    c = c * (1 + rg.uniform(-.06, .05, 4)[q] + penche[q, 0] * ((x % 16) / 16 - .5) + penche[q, 1] * ((y % 16) / 16 - .5))[..., None]   # dalles qui ont bougé
    n = rg.random((N, N))
    c = mel(c, rvb(92, 84, 68) * (.85 + .3 * n)[..., None], (d < 1.05) * .75)
    v = np.stack([rvb(*k) for k in HERBES])[rg.integers(0, 4, (N, N))]
    w = doux(1, 6, np.minimum(np.minimum(x, N - x), np.minimum(y, N - y)))                              # touffes par endroits ; les mêmes sur les bords
    u = bruit(N, N, 5, 5, BORD_TROTTOIR, 2) * (1 - w) + bruit(N, N, 6, 6, 190 + 3 * var, 2) * w
    g = d < np.clip((u - .50) * 14, 0, 3.6)
    c = c * (1 - .18 * (np.roll(g, 1, 0) & ~g))[..., None]
    c = mel(c, v, g * (n < .82) * .92)
    if var in (1, 3):                                                                                     # coin cassé
        o = (np.abs(x - 16) + np.abs(y - 16) * (1.2 if var == 1 else .8) < 6.0 + 1.6 * n) & (x > 16 if var == 1 else x < 16) & (y > 16)
        c = mel(mel(c, rvb(106, 96, 76) * (.8 + .4 * n)[..., None], o * .9), v, o * (n < .35))
    return c


# ------------------------------------------------------------------------------------------------ intérieurs
def carreaux(base, joint, g, var, pas=4, relie=.45):
    """Petits carreaux émaillés : joint d'un point, un carreau un peu différent ici ou là ; un carreau fêlé dans la variante rare."""
    n = N // pas
    i, j = np.floor(Y / pas).astype(int), np.floor(X / pas).astype(int)
    fy, fx = Y - i * pas, X - j * pas
    v = np.random.default_rng(g + var).normal(0, 1, (n, n))
    c = uni(*base) * (1 + np.clip(v, -2, 2)[i, j] * .013)[..., None] * (1 + (b(6, 6, g + 3) - .5) * .05)[..., None]
    c = c * (1 + .05 * doux(2.2, 1.0, fy) * (fy > 1) - .05 * doux(pas - 1.2, pas, fy))[..., None]                  # émail : haut clair, bas sombre
    m = np.maximum(doux(1.12, .88, fx), doux(1.12, .88, fy))
    c = mel(c, rvb(*joint), m * relie * 1.6)
    if var == 2:
        rg = np.random.default_rng(g + 9)
        a, o = rg.integers(1, n - 1, 2)
        q = (i == a) & (j == o)
        fis = doux(.35, .10, np.abs((fx - pas / 2 - .5) * .8 + (fy - pas / 2 - .5) * .6))
        c = mel(c, rvb(*joint) * .72, q * (fis * .9))
    return c


def damier(var):
    """Vieux carrelage à cabochons (24/12 : plus de damier noir et blanc, refusé par le propriétaire). L'identifiant du bloc reste « carrelage_damier » (figé)."""
    n, f = b(5, 5, 311), b(30, 30, 312, 3)
    us = b(6, 6, 313 + var) * milieu(6) + b(6, 6, 313) * (1 - milieu(6))
    u, w = np.mod(X, 16), np.mod(Y, 16)                                                              # grands carreaux d'un demi-bloc, coins coupés
    dx, dy = np.minimum(u, 16 - u), np.minimum(w, 16 - w)
    k = (np.floor(np.mod(Y, 32) / 16) * 2 + np.floor(np.mod(X, 32) / 16)).astype(int)
    v = np.random.default_rng(314 + var).normal(0, .022, 4)[k]
    creme = uni(196, 184, 162) * (1 + (n - .5) * .10 + (f - .5) * .07 + v)[..., None]
    creme = mel(creme, rvb(150, 138, 118), doux(.55, .78, us) * .34)                                # passage : terni
    cabochon = uni(112, 92, 78) * (1 + (f - .5) * .16)[..., None]                                    # petit carreau de terre cuite brune, sur la pointe
    d = dx + dy
    c = mel(creme, cabochon, doux(3.9, 3.5, d))
    joint = np.maximum(doux(1.0, .3, np.abs(d - 4.2)), np.where(d > 4.3, doux(.9, .2, np.minimum(dx, dy)), 0))
    return c * (1 - .20 * joint)[..., None]


def linoleum(base, g, var):
    f, q, n = b(60, 60, g + var, 2), b(34, 34, g + 10 + var, 2), b(4, 4, g + 20)
    c = uni(*base) * (1 + (n - .5) * .05)[..., None]
    c = mel(c, rvb(*base) * 1.12, doux(.62, .72, q) * .70)
    c = mel(c, rvb(*base) * .86, doux(.38, .28, q) * .70)
    c = mel(c, rvb(*base) * 1.22, doux(.72, .80, f) * .55)
    if var == 2:                                                                                    # marques de talons
        rg = np.random.default_rng(g + 5)
        for _ in range(4):
            x, y, a, l = rg.uniform(9, 23), rg.uniform(9, 23), rg.uniform(0, np.pi), rg.uniform(2, 5)
            u, v = (X - x) * np.cos(a) + (Y - y) * np.sin(a), -(X - x) * np.sin(a) + (Y - y) * np.cos(a)
            c = c * (1 - .16 * doux(.5, .2, np.abs(v - u * u * .05)) * doux(l, l * .4, np.abs(u)))[..., None]
    return aplanir(c, 40, .8)


def moquette_grise(var):
    i, j = np.floor(Y / 16).astype(int), np.floor(X / 16).astype(int)
    h, v, f = b(64, 8, 341 + var, 2), b(8, 64, 351 + var, 2), b(64, 64, 361 + var, 1)
    s = (i + j) % 2                                                                                  # dalles de moquette posées un sens sur deux
    c = uni(92, 97, 106) * (1 + (np.where(s, h, v) - .5) * .30 + (f - .5) * .22 + np.where(s, .025, -.025))[..., None]
    e = np.minimum(np.minimum(X % 16, 16 - X % 16), np.minimum(Y % 16, 16 - Y % 16))
    return aplanir(c * (1 - .12 * doux(.7, .2, e))[..., None], 90, .4)


def moquette_rouge(var):
    f, n = b(64, 64, 371 + var, 1), b(20, 20, 381 + var, 2)
    u, v = (X + Y) / 16, (X - Y) / 16
    d = np.minimum(np.abs(u - np.round(u)), np.abs(v - np.round(v))) * 11.3                         # distance aux lignes du losange
    c = uni(112, 38, 41)
    c = mel(c, rvb(94, 30, 34), doux(1.7, 1.2, d) * .75)
    c = mel(c, rvb(134, 60, 52), doux(.75, .35, d) * .55)
    k = np.minimum(np.hypot((X + 8) % 16 - 8, Y % 16 - 8), np.hypot(X % 16 - 8, (Y + 8) % 16 - 8))   # petit fleuron au milieu
    c = mel(c, rvb(150, 112, 72), (doux(1.25, .75, k) + doux(.5, .2, np.abs(k - 2.7)) * .5) * .50)
    return c * (1 + (f - .5) * .20 + (n - .5) * .08)[..., None]


def parquet(tons, g, var):
    """Bâtons rompus : lames de 4 x 16 points, alternées à angle droit ; le motif fait juste un bloc."""
    n, w = 4, 4
    cx, cy = np.floor(X / w).astype(int), np.floor(Y / w).astype(int)
    d = (cx - cy) % (2 * n)
    hor = d < n
    e = np.where(hor, d, 2 * n - 1 - d)                                                              # rang de la case dans sa lame
    bx, by = np.where(hor, cx - e, cx) % 8, np.where(hor, cy, cy - e) % 8
    le = np.where(hor, X - np.floor(X / w) * w + e * w, Y - np.floor(Y / w) * w + e * w)             # le long de la lame (0 à 16)
    tr = np.where(hor, Y - cy * w, X - cx * w)                                                       # en travers (0 à 4)
    bord = np.zeros((2, 8, 8), bool)
    for q in (0, C - 1):
        bord[hor[q].astype(int), by[q], bx[q]] = bord[hor[:, q].astype(int), by[:, q], bx[:, q]] = True
    a, v = np.random.default_rng(g).integers(0, len(tons), (2, 8, 8)), np.random.default_rng(g + 1 + var).integers(0, len(tons), (2, 8, 8))
    t = np.where(bord, a, v)[hor.astype(int), by, bx]
    c = np.stack([rvb(*q) for q in tons])[t]
    fh, fv, f = b(48, 5, g + 5, 4), b(5, 48, g + 6, 4), b(50, 50, g + 7, 2)
    c = c * (1 + (np.where(hor, fh, fv) - .5) * .30 + (f - .5) * .08)[..., None]
    j = np.minimum(np.minimum(tr, w - tr), np.minimum(le, 16 - le))
    return aplanir(c * (1 - .42 * doux(.42, .10, j) + .05 * doux(.9, .5, j) * doux(.3, .5, j))[..., None], 50, .5)


def papier(base, g, var):
    """Papier peint un peu jauni ; la variante rare a une déchirure qui laisse voir l'enduit."""
    n, f = b(4, 4, g), b(50, 50, g + 1, 2)
    return uni(*base) * (1 + (n - .5) * .05 + (f - .5) * .05)[..., None]


def dechirure(c, g, var):
    """Petite déchirure, rare et claire : sur une grande pièce, elle ne doit pas faire de tache."""
    if var != 2:
        return c
    n = b(9, 9, g + 40)
    e = np.hypot((X - 12 - g % 7) / 3.0, (Y - 13 - g % 5) / 4.6) + (n - .5) * 1.1
    m, bord = doux(.98, .84, e), doux(1.30, 1.04, e) * doux(.84, 1.0, e)
    c = mel(c, rvb(238, 233, 221), bord * .8)
    return mel(c, rvb(203, 194, 176) * (.92 + .18 * b(20, 20, g + 41))[..., None], m) * (1 - .16 * doux(.98, .86, e) * doux(.70, .86, e))[..., None]


def fleur(c, x, y, r_, petale, coeur, vert, o=0.0):
    """Fleur à cinq pétales ronds, tige courte et deux feuilles."""
    dx, dy = (X - x + N / 2) % N - N / 2, (Y - y + N / 2) % N - N / 2

    def rond(cx, cy, q):
        return doux(.28, -.22, np.hypot(dx - cx, dy - cy) - q)
    tige = doux(.42, .12, np.abs(dx - .10 * (dy - r_) ** 1.0)) * (dy > r_ * .6) * (dy < r_ * 3.0)
    c = mel(c, rvb(*vert), tige * .8)
    for s, h in ((-1, 1.9), (1, 2.4)):
        u, v = (dx * s - .9 * r_ * .7), dy - r_ * h
        c = mel(c, rvb(*vert), doux(.30, -.20, np.hypot(u * .70 + v * .35, v * 1.5 - u * .45) - r_ * .52) * .9)
    for i in range(5):
        a = o + i * 2 * np.pi / 5
        cx, cy = np.sin(a) * r_ * .66, -np.cos(a) * r_ * .66
        c = mel(c, rvb(*petale) * (1.12 - .16 * np.hypot(dx - cx * 1.5, dy - cy * 1.5) / r_)[..., None], rond(cx, cy, r_ * .47))
    return mel(c, rvb(*coeur), rond(0, 0, r_ * .33))


def papier_peint_fleurs(var):
    c = papier((222, 211, 188), 401, var)
    for x, y, o in ((8, 6, 0), (24, 22, .6)):
        c = fleur(c, x, y, 3.0, (176, 122, 114), (216, 194, 142), (142, 150, 120), o)
    for x, y, o in ((24, 5, .3), (8, 21, .9)):
        c = fleur(c, x, y, 2.2, (134, 146, 166), (216, 204, 170), (152, 158, 132), o)
    return dechirure(c, 401, var)


def papier_peint_rayures(var):
    c = papier((204, 205, 198), 421, var)
    p = X % 8
    c = mel(c, rvb(146, 158, 173), doux(.10, -.10, np.abs(p - 2.5) - 1.5) * .90)
    c = mel(c, rvb(112, 124, 142), doux(.10, -.10, np.abs(p - 6.5) - .5) * .55)
    return dechirure(c, 421, var)


def papier_peint_vert(var):
    c = papier((146, 157, 128), 441, var)
    for x0, y0 in ((8, 8), (24, 24), (24, -8), (-8, 24), (40, 8), (8, 40)):                            # palmettes en quinconce
        dx, dy = X - x0, Y - y0
        k = np.zeros((C, C), np.float32)
        for i in range(7):
            a = (i - 3) * .42
            u, v = dx * np.sin(a) - (dy - 4.5) * np.cos(a), dx * np.cos(a) + (dy - 4.5) * np.sin(a)
            k = np.maximum(k, doux(.30, -.15, np.abs(v) - .62 * np.clip(1 - ((u - 5.2) / 3.9) ** 2, 0, 1)) * (np.abs(u - 5.2) < 3.9))
        k = np.maximum(k, doux(.4, -.1, np.hypot(dx, dy - 5.2) - 1.2))
        c = mel(c, rvb(172, 181, 150), k * .85)
    s = np.abs(((X + 16) % 32 - 16) / 16) + np.abs((Y % 32 - 16) / 16)
    return dechirure(mel(c, rvb(128, 140, 112), doux(.055, .020, np.abs(s - 1)) * .55), 441, var)


def papier_peint_enfant(var):
    c = papier((164, 187, 206), 461, var)

    def etoile(c, x, y, r_, ton, o=0.0):
        dx, dy = (X - x + N / 2) % N - N / 2, (Y - y + N / 2) % N - N / 2
        a = (np.arctan2(dx, -dy) + o) % (2 * np.pi / 5)
        a = np.minimum(a, 2 * np.pi / 5 - a) / (np.pi / 5)                                               # 0 : pointe, 1 : creux
        return mel(c, rvb(*ton), doux(.25, -.25, np.hypot(dx, dy) - r_ * (1 - .56 * a)))
    for x, y, r_, ton, o in ((8, 8, 4.2, (232, 222, 178), 0), (24, 24, 4.2, (232, 222, 178), .3), (24, 7, 2.5, (214, 226, 234), .2), (7, 25, 2.5, (214, 226, 234), .5)):
        c = etoile(c, x, y, r_, ton, o)
    for x, y in ((16, 16), (0, 0), (16, 1), (1, 16)):
        c = mel(c, rvb(214, 226, 234), doux(.8, .4, np.hypot((X - x + 16) % N - 16, (Y - y + 16) % N - 16)) * .8)
    return dechirure(c, 461, var)


def lambris_blanc(var):
    """Soubassement d'un bloc de haut : cimaise en haut, lames verticales, plinthe en bas."""
    fil, n = b(4, 40, 481, 3), b(5, 5, 482)
    c = uni(208, 205, 196) * (1 + (fil - .5) * .07 + (n - .5) * .05)[..., None]
    p = X % 8
    c = c * (1 - .26 * doux(.55, .15, np.minimum(p, 8 - p)) + .05 * doux(1.6, .9, p) * (p > .55))[..., None]
    if var:
        u = b(12, 9, 483 + var, 4, .6) + .10 * doux(18, 30, Y)
        e = doux(.80, .86, u) * milieu(4)
        c = mel(c, rvb(176, 168, 152) * (.9 + .3 * fil)[..., None], e * .5)
    cim, pli = doux(3.6, 3.4, Y), doux(25.6, 25.8, Y)
    prof = np.interp(Y, [0, .8, 1.8, 2.8, 3.5, 3.6, 5.2], [1.06, 1.10, 1.0, .96, .80, .72, 1.0])
    prof2 = np.interp(Y, [24.2, 25.6, 26.4, 27.4, 31, 32], [1.0, .82, 1.10, 1.02, .97, .84])
    lisse = uni(214, 211, 202) * (1 + (n - .5) * .04)[..., None]
    return mel(c, lisse, np.maximum(cim, pli)) * (np.where(Y < 12, prof, prof2))[..., None]


def plafond_dalles(var):
    f, q = b(60, 60, 501, 1), b(40, 40, 502 + var, 2)
    c = uni(224, 223, 216) * (1 + (f - .5) * .05)[..., None]
    c = mel(c, rvb(188, 186, 178), doux(.70, .78, q) * .60)                                             # petits trous de la fibre
    x, y = X % 16, Y % 16
    e = np.minimum(np.minimum(x, 16 - x), np.minimum(y, 16 - y))
    if var == 2:                                                                                        # auréole d'humidité dans une dalle
        k = np.hypot(X - 22, (Y - 21) * 1.15) + (b(7, 7, 505) - .5) * 5
        c = mel(c, rvb(178, 156, 118), (doux(6.0, 4.6, k) * .34 + doux(.9, .2, np.abs(k - 5.0)) * .40) * (e > .9))
    c = c * (1 - .16 * doux(2.0, 1.0, e))[..., None]
    return mel(c, rvb(188, 191, 192), doux(.66, .50, e))


def beton_peint(base, g, var):
    """Béton banché peint : la peinture suit les planches du coffrage ; quelques éclats dans les variantes rares."""
    r_ = np.floor(Y / 8).astype(int)
    fy, n, f = Y / 8 - r_, b(5, 5, g), b(40, 40, g + 1, 3)
    c = uni(*base) * (np.array([1.0, .985, 1.012, .99])[r_] * (1 + (n - .5) * .07 + (f - .5) * .05))[..., None]
    c = relief(c, flou((f * .16 + doux(0, .08, np.minimum(fy, 1 - fy)) * .07) * F, 1.2), .7)
    if var:
        u = b(9, 9, g + 5 + var, 4, .6)
        e = doux((0, .74, .67)[var], (1, .775, .705)[var], u) * milieu(4)
        c = mel(c * (1 - .22 * np.clip(flou(e, 4) * 2, 0, 1) * (1 - e))[..., None], rvb(156, 151, 141) * (.8 + .4 * f)[..., None], e * .92)
    return aplanir(c, 60, .6)


def mur_serveurs(var):
    """Paroi technique : tôle grise en lés verticaux, chemin de câbles au milieu (les câbles se suivent d'un bloc à l'autre)."""
    n, f = b(4, 4, 541), b(8, 50, 542, 2)
    c = uni(142, 147, 152) * (1 + (n - .5) * .06 + (f - .5) * .06)[..., None]
    c = c * (1 - .40 * doux(.55, .15, np.minimum(X, N - X)))[..., None]                                  # joint des lés
    if var != 1:                                                                                          # ouïes
        for x0 in (5.0, 27.0):
            for y0 in range(6, 27, 4 if var == 0 else 3):
                c = mel(c, rvb(70, 74, 80), doux(.15, -.15, np.abs(X - x0) - 2.4) * doux(.15, -.15, np.abs(Y - y0) - .55))
                c = c * (1 + .22 * doux(.15, -.15, np.abs(X - x0) - 2.4) * doux(.35, .1, np.abs(Y - y0 - .95)))[..., None]
    fond = doux(.12, -.12, np.abs(X - 16) - 6.4)
    c = mel(c, rvb(58, 61, 67), fond)
    ton = [(44, 46, 52), (62, 86, 122), (44, 46, 52), (88, 92, 98), (134, 74, 58), (44, 46, 52), (74, 98, 84)]
    for i, k in enumerate(ton):                                                                          # sept câbles, ronds
        d = np.abs(X - (10.9 + i * 1.7)) / .85
        c = mel(c, rvb(*k) * (1.24 - .60 * d ** 2)[..., None], doux(1.05, .90, d))
    for x0 in (9.8, 22.2):
        d = np.abs(X - x0) / .75
        c = mel(c, rvb(176, 181, 186) * (1.05 - .25 * d ** 2)[..., None], doux(1.05, .90, d))
    for y0 in (4.0, 20.0):                                                                               # barreaux du chemin
        d = np.abs(Y - y0) / .8
        c = mel(c, rvb(166, 171, 176) * (1.08 - .30 * d ** 2)[..., None], doux(1.05, .9, d) * fond)
        c = c * (1 - .30 * fond * doux(1.2, .1, Y - y0 - .8) * (Y > y0 + .8))[..., None]
    for x0, y0 in ((2, 2), (30, 2), (2, 30), (30, 30)):
        c = mel(c, rvb(98, 102, 108), doux(.8, .4, np.hypot(X - x0, Y - y0)))
    return c


def sol_technique(var):
    f, q, n = b(50, 50, 561, 2), b(30, 30, 562 + var, 2), b(4, 4, 563)
    i, j = np.floor(Y / 16).astype(int), np.floor(X / 16).astype(int)
    x, y = X % 16, Y % 16
    c = uni(166, 169, 170) * (np.array([[1.0, .975], [.985, 1.015]])[i, j] * (1 + (n - .5) * .04 + (f - .5) * .05))[..., None]
    c = mel(c, rvb(142, 145, 147), doux(.66, .74, q) * .5)
    if var == 2:                                                                                          # une dalle ajourée (soufflage)
        t = (i == 0) & (j == 1)
        tr = doux(.20, -.20, np.abs(x % 2 - 1) - .42) * doux(.2, -.2, np.abs((y - 1) % 5 - 2.5) - 1.7) * (np.abs(x - 8) < 6) * (np.abs(y - 8) < 6.4)
        c = mel(c, rvb(52, 55, 60), (tr * t) * .95)
    e = np.minimum(np.minimum(x, 16 - x), np.minimum(y, 16 - y))
    c = c * (1 + .06 * doux(1.5, .8, e))[..., None]
    c = mel(c, rvb(84, 87, 91), doux(.60, .30, e) * .85)
    k = np.hypot(np.minimum(x, 16 - x) - 1.9, np.minimum(y, 16 - y) - 1.9)
    return mel(c, rvb(112, 116, 120), doux(.75, .4, k) * .85)


def panneau_dore(var):
    """Aluminium anodisé jaune sourd, mat : deux panneaux par bloc, joints fins."""
    r_ = np.floor(Y / 16).astype(int)
    fy = Y - r_ * 16
    f, n = b(4, 80, 581, 2), b(3, 3, 582)
    c = uni(176, 150, 88) * (np.where(r_ == 0, 1.0, .975) * (1 + (f - .5) * .07 + (n - .5) * .05) * (1.03 - .05 * fy / 16))[..., None]
    if var:
        c = c * (1 - .035 * doux(.50, .80, b(3, 6, 584 + var)) * milieu())[..., None]
    e = np.minimum(np.minimum(X, N - X), np.minimum(fy, 16 - fy))
    c = c * (1 + .09 * doux(1.6, .8, np.minimum(X, fy)) * (e > .5))[..., None]
    return mel(c, rvb(92, 78, 48), doux(.58, .28, e) * .9)


def tole_pupitre(base, g):
    """Tôle laquée des salles de commande : une plaque par bloc, joint fin, vis aux angles."""
    f, n = b(50, 50, g, 2), b(3, 3, g + 1)
    e = np.minimum(np.minimum(X, N - X), np.minimum(Y, N - Y))
    c = uni(*base) * ((1 + (n - .5) * .05 + (f - .5) * .035) * (1.03 - .05 * Y / N))[..., None]
    c = c * (1 + .08 * doux(1.6, .8, np.minimum(X, Y)) * (e > .5))[..., None]
    c = mel(c, rvb(*base) * .52, doux(.58, .28, e) * .9)
    for x0 in (2.0, 30.0):
        for y0 in (2.0, 30.0):
            c = mel(c, rvb(*base) * .74, doux(.75, .40, np.hypot(X - x0, Y - y0)))
    return c


def panneau_cadrans(var):
    """Tôle gris clair des années 70 : une rangée de cadrans à aiguille, une d'interrupteurs et de voyants éteints, une de petits cadrans."""
    c = tole_pupitre((178, 180, 174), 701)
    rg = np.random.default_rng(705 + var)

    def cadran(c, x, y, q):
        k = np.hypot(X - x, Y - y)
        c = c * (1 - .30 * doux(q + 1.3, q + .3, np.hypot(X - x - .35, Y - y - .5)))[..., None]
        c = mel(c, rvb(64, 66, 68) * (1.25 - .10 * (Y - y + q))[..., None], doux(q + .20, q - .20, k))
        c = mel(c, rvb(232, 226, 204), doux(q - .55, q - .90, k))
        a = np.arctan2(X - x, y - Y)
        grad = doux(.16, .05, np.abs(((a + 2.2) % .55) - .275)) * doux(.35, .15, np.abs(k - q + 1.45)) * (np.abs(a) < 2.0)
        c = mel(c, rvb(84, 82, 78), grad * .75)
        o = rg.uniform(-1.6, 1.6)
        u, v = (X - x) * np.sin(o) - (Y - y) * np.cos(o), (X - x) * np.cos(o) + (Y - y) * np.sin(o)
        c = mel(c, rvb(150, 44, 36), doux(.42, .16, np.abs(v)) * (u > -.6) * (u < q - 1.2))
        return mel(c, rvb(50, 50, 52), doux(.75, .40, k))
    for x in (8.0, 24.0):
        c = cadran(c, x, 8.2, 4.9)
    for i, x in enumerate((4.0, 8.0, 12.0, 20.0, 24.0, 28.0)):
        if (i + var) % 3 == 1:                                                                            # voyant éteint
            ton = [(118, 58, 50), (124, 108, 58), (76, 104, 80)][(i + var) % 3 if i % 2 else (i // 2) % 3]
            k = np.hypot(X - x, Y - 17.6)
            c = mel(c, rvb(70, 72, 74), doux(1.75, 1.45, k))
            c = mel(c, rvb(*ton) * (1.25 - .16 * (Y - 16.4))[..., None], doux(1.25, .95, k))
        else:                                                                                             # interrupteur à levier
            haut = rg.random() < .5
            c = mel(c, rvb(92, 94, 96), doux(.15, -.15, np.abs(X - x) - 1.15) * doux(.15, -.15, np.abs(Y - 17.6) - 1.9))
            c = mel(c, rvb(214, 214, 208), doux(.15, -.15, np.abs(X - x) - .55) * doux(.15, -.15, np.abs(Y - (16.7 if haut else 18.5)) - .95))
    for x in (6.5, 16.0, 25.5):
        c = cadran(c, x, 25.0, 3.3)
    return c


def panneau_synoptique(var):
    """Tôle vert d'eau passé : schéma d'usine en lignes blanches (cuves, vannes, pompes). Les lignes sortent au même endroit de chaque bloc."""
    c = tole_pupitre((132, 160, 150), 721)
    blanc = np.zeros((C, C), np.float32)

    def trait(x0, y0, x1, y1, l=.62):
        nonlocal blanc
        d = np.maximum(np.abs(X - np.clip(X, min(x0, x1), max(x0, x1))), np.abs(Y - np.clip(Y, min(y0, y1), max(y0, y1))))
        blanc = np.maximum(blanc, doux(l + .12, l - .12, d))

    def anneau(d):
        nonlocal blanc
        blanc = np.maximum(blanc, doux(.62, .36, np.abs(d)))
    voyants = []
    trait(0, 10, 32, 10)                                                                                  # conduite principale : traverse tous les blocs
    trait(16, 0, 16, 32)
    if var == 0:                                                                                          # cuve, vanne, retour
        plein = doux(.2, -.2, np.maximum(np.abs(X - 7) - 3.4, np.abs(Y - 21) - 5.0))
        blanc = blanc * (1 - plein)
        anneau(np.maximum(np.abs(X - 7) - 3.4, np.abs(Y - 21) - 5.0))
        trait(4.4, 21.5, 9.6, 21.5)
        trait(7, 10, 7, 15.6)
        trait(10.8, 24, 16, 24)
        for s in (-1, 1):
            blanc = np.maximum(blanc, doux(.25, -.10, np.abs(Y - 10) - 2.4 * np.abs(X - 24) / 2.6) * (np.abs(X - 24) < 2.6))
        voyants = [(24.0, 24.0, (126, 62, 54)), (28.0, 24.0, (82, 118, 86))]
    elif var == 1:                                                                                        # pompe et deux dérivations
        k = np.hypot(X - 24, Y - 22)
        blanc = blanc * (1 - doux(4.2, 3.9, k))
        anneau(k - 3.9)
        trait(24, 10, 24, 18)
        trait(16, 22, 20, 22)
        blanc = np.maximum(blanc, doux(.25, -.10, np.abs(X - 24.4) + .62 * np.abs(Y - 22) - 1.9))
        trait(4, 10, 4, 4)
        trait(4, 4, 11, 4)
        voyants = [(11.4, 4.0, (134, 116, 60)), (6.0, 22.0, (82, 118, 86)), (10.0, 22.0, (126, 62, 54))]
    else:                                                                                                 # échangeur en zigzag
        for i in range(5):
            trait(4, 17 + i * 2.6, 11, 17 + i * 2.6, .5)
        for i in range(4):
            x = 11 if i % 2 == 0 else 4
            trait(x, 17 + i * 2.6, x, 19.6 + i * 2.6, .5)
        trait(4, 10, 4, 17)
        trait(11, 27.4, 16, 27.4)
        plein = doux(.2, -.2, np.maximum(np.abs(X - 24.5) - 4.0, np.abs(Y - 20) - 2.6))
        anneau(np.maximum(np.abs(X - 24.5) - 4.0, np.abs(Y - 20) - 2.6))
        trait(24.5, 10, 24.5, 17)
        voyants = [(22.6, 20.0, (134, 116, 60)), (26.4, 20.0, (82, 118, 86))]
    c = mel(c, rvb(226, 230, 220), blanc * .88)
    for x, y, ton in voyants:
        k = np.hypot(X - x, Y - y)
        c = mel(c, rvb(66, 78, 74), doux(1.55, 1.25, k))
        c = mel(c, rvb(*ton) * (1.25 - .16 * (Y - y + 1.2))[..., None], doux(1.05, .75, k))
    return c


# ------------------------------------------------------------------------------------------------ industrie : treillis et gros tuyaux
def treillis(ton, passe):
    """Croix de Saint-André dans un cadre, goussets aux angles et au centre. RVBA, découpé net."""
    d1, d2 = np.abs(X - Y) / 1.414, np.abs(X + Y - N) / 1.414
    e = np.minimum(np.minimum(X, N - X), np.minimum(Y, N - Y))
    k = np.hypot(X - 16, Y - 16)
    coin = np.minimum(X, N - X) + np.minimum(Y, N - Y)
    f, n = b(40, 40, 601, 3), b(6, 6, 602)
    a = np.zeros((C, C), bool)
    H = np.zeros((C, C), np.float32)
    for q, h in ((d1 < 1.55, 1.0), (d2 < 1.55, 1.4), (coin < 7.5, 1.9), (k < 4.2, 2.1), (e < 3.0, 2.5)):
        a |= q
        H = np.where(q, h, H)
    c = uni(*ton) * (1 + (f - .5) * .12 + (n - .5) * .10)[..., None]
    c = mel(c, rvb(*passe), doux(.58, .74, b(9, 9, 603, 4, .6)) * .7)
    c = relief(c, flou(H * F, 2.0), .9)
    cornier = np.where(e < 3.0, 1 - .22 * doux(.9, 1.5, e) * doux(2.0, 1.6, e), 1.0)                       # cornière : une arête au milieu
    c = c * cornier[..., None]
    for x0, y0 in [(16 + s * 2.2, 16 + u * 2.2) for s in (-1, 1) for u in (-1, 1)] + [(x, y) for x in (4.6, 27.4) for y in (4.6, 27.4)]:
        c = mel(c, rvb(*ton) * 1.30, doux(.75, .35, np.hypot(X - x0, Y - y0)))
    op = a.astype(np.float32).reshape(N, F, N, F).mean((1, 3)) > .5
    rgb = (np.clip(np.where(a[..., None], c, 0), 0, 1).reshape(N, F, N, F, 3).sum((1, 3)) / np.maximum(1, a.reshape(N, F, N, F).sum((1, 3)))[..., None])
    rgb = np.where(op[..., None], rgb, rvb(*ton) * .7)                                                     # couleur du métal sous les trous : pas de liseré noir de loin
    return np.dstack([(np.clip(rgb, 0, 1) * 255 + .5).astype(np.uint8), (op * 255).astype(np.uint8)])


def gros_tuyau(ton, g):
    """Planche d'images du gros tuyau (32 points) : corps 24 x 24 en haut à gauche, bride (28 x 3) en bas."""
    f, n = b(40, 40, g, 3), b(5, 5, g + 1)
    c = uni(*ton) * (1 + (f - .5) * .08 + (n - .5) * .10)[..., None]
    e = np.minimum(np.minimum(X, 24 - X), np.minimum(Y, 24 - Y))
    c = c * np.interp(e, [0, 1.2, 4, 12], [.66, .84, .98, 1.10])[..., None]                               # arêtes arrondies
    c = mel(c, rvb(124, 92, 70) * (.8 + .4 * f)[..., None], doux(.68, .80, b(9, 9, g + 2, 4, .6)) * .55)
    fy = Y - 26
    br = uni(*[v * .92 for v in ton]) * np.interp(fy, [0, .7, 2.3, 3], [1.12, 1.18, .98, .62])[..., None]
    br = mel(br, rvb(74, 76, 80), doux(.75, .40, np.hypot((X - 2) % 6 - 3, fy - 1.5)) * .9)                  # boulons
    return np.where((Y > 25)[..., None], br, np.where(((X < 24) & (Y < 24))[..., None], c, uni(*ton)))


# ------------------------------------------------------------------------------------------------ liste (même ordre que BlocsConstruction.java)
MURS = {
    # nom : (peinture(variante), poids de chaque variante)
    "enduit_gris": (lambda v: enduit((203, 197, 186), 201, v), (12, 12, 1)),
    "enduit_terre": (lambda v: enduit((166, 148, 128), 221, v), (12, 12, 1)),
    "bardage_blanc": (lambda v: bardage([(204, 200, 190), (198, 194, 184), (208, 205, 196)], (138, 129, 116), 241, v, True), (6, 5, 3, 1)),
    "bardage_gris": (lambda v: bardage([(138, 133, 125), (128, 123, 115), (147, 142, 134), (133, 126, 116)], (112, 104, 94), 261, v, False), (4, 4, 3)),
    "bardage_rouge": (lambda v: bardage([(112, 65, 57), (105, 60, 53), (118, 70, 61)], (112, 96, 82), 281, v, True), (6, 5, 3, 1)),
    "pierre_seche": (pierre_seche, (1, 1, 1, 1)),
    "brique_claire": (brique_claire, (1, 1, 1)),
}
INTERIEURS = {
    # nom : (peinture, poids, quatre sens)
    "carrelage_blanc": (lambda v: carreaux((216, 218, 213), (168, 170, 166), 301, v), (6, 5, 1), False),
    "carrelage_damier": (damier, (1, 1, 1), False),
    "carrelage_vert": (lambda v: carreaux((146, 180, 166), (196, 200, 192), 321, v), (6, 5, 1), False),
    "linoleum_gris": (lambda v: linoleum((148, 150, 150), 331, v), (4, 4, 1), True),
    "linoleum_vert": (lambda v: linoleum((112, 134, 112), 336, v), (4, 4, 1), True),
    "moquette_grise": (moquette_grise, (1, 1), False),
    "moquette_rouge": (moquette_rouge, (1, 1), False),
    "parquet_clair": (lambda v: parquet([(182, 148, 106), (172, 138, 97), (192, 159, 117), (178, 142, 98), (187, 155, 114)], 391, v), (1, 1, 1), False),
    "parquet_sombre": (lambda v: parquet([(98, 69, 49), (90, 62, 44), (107, 77, 55), (94, 65, 45), (102, 74, 54)], 396, v), (1, 1, 1), False),
    "papier_peint_fleurs": (papier_peint_fleurs, (20, 20, 1), False),
    "papier_peint_rayures": (papier_peint_rayures, (20, 20, 1), False),
    "papier_peint_vert": (papier_peint_vert, (20, 20, 1), False),
    "papier_peint_enfant": (papier_peint_enfant, (20, 20, 1), False),
    "lambris_blanc": (lambris_blanc, (5, 2, 2), False),
    "plafond_dalles": (plafond_dalles, (6, 6, 1), False),
    "beton_peint_vert": (lambda v: beton_peint((106, 131, 104), 511, v), (6, 3, 1), False),
    "beton_peint_bleu": (lambda v: beton_peint((106, 124, 140), 521, v), (6, 3, 1), False),
    "mur_serveurs": (mur_serveurs, (2, 2, 1), False),
    "sol_technique": (sol_technique, (4, 4, 1), True),
    "panneau_dore": (panneau_dore, (2, 1, 1), False),
    "panneau_cadrans": (panneau_cadrans, (1, 1, 1), False),
    "panneau_synoptique": (panneau_synoptique, (1, 1, 1), False),
}
TREILLIS = {"treillis_acier": ((132, 138, 144), (118, 104, 92)), "treillis_rouge": ((142, 58, 50), (124, 92, 80))}
TUYAUX = {"gros_tuyau_jaune": ((196, 154, 50), 621), "gros_tuyau_gris": ((138, 143, 148), 631)}
SOLS = {
    # nom : (peinture, poids, image du côté, image du dessous, quatre sens)
    "litiere": (litiere, (1, 1, 1), "terre", "minecraft:block/dirt", True),
    "mousse_sol": (mousse_sol, (1, 1, 1), "terre", "minecraft:block/dirt", True),
    "bitume_fissure": (bitume_fissure, (3, 3, 3, 2), "minecraft:block/black_wool", "minecraft:block/black_wool", True),
    "trottoir_envahi": (trottoir_envahi, (1, 1, 1, 1), "minecraft:block/smooth_stone", "minecraft:block/smooth_stone", False),
}
# outil qui casse vite chaque bloc (étiquettes « mineable » de Minecraft)
OUTILS = {
    "pickaxe": ["tuile_brune", "tuile_grise", "tole_grise", "enduit_gris", "enduit_terre", "pierre_seche", "brique_claire", "bitume_fissure", "trottoir_envahi",
                "carrelage_blanc", "carrelage_damier", "carrelage_vert", "papier_peint_fleurs", "papier_peint_rayures", "papier_peint_vert", "papier_peint_enfant",
                "plafond_dalles", "beton_peint_vert", "beton_peint_bleu", "mur_serveurs", "sol_technique", "panneau_dore", "panneau_cadrans", "panneau_synoptique", "treillis_acier", "treillis_rouge",
                "gros_tuyau_jaune", "gros_tuyau_gris"],
    "axe": ["bardeau", "bardage_blanc", "bardage_gris", "bardage_rouge", "parquet_clair", "parquet_sombre", "lambris_blanc", "linoleum_gris", "linoleum_vert"],
    "shovel": ["litiere", "couche_litiere", "mousse_sol", "couche_mousse", "couche_touffe", "neige_escalier", "neige_dalle"],
    "hoe": ["chaume"],
}
TEXTES = {
    "tuile_brune": ("Tuiles brunes", "Brown roof tiles", "Коричневая черепица", "tuiles brunes", "Brown roof tile", "коричневой черепицы"),
    "tuile_grise": ("Tuiles grises", "Grey roof tiles", "Серая черепица", "tuiles grises", "Grey roof tile", "серой черепицы"),
    "bardeau": ("Bardeaux de bois", "Wooden shingles", "Деревянный гонт", "bardeaux de bois", "Wooden shingle", "деревянного гонта"),
    "tole_grise": ("Tôle ondulée galvanisée", "Galvanised corrugated sheet", "Оцинкованный профлист", "tôle ondulée galvanisée", "Galvanised sheet", "оцинкованного профлиста"),
    "chaume": ("Chaume", "Thatch", "Соломенная кровля", "chaume", "Thatch", "соломенной кровли"),
    "enduit_gris": ("Enduit gris", "Grey plaster", "Серая штукатурка"),
    "enduit_terre": ("Enduit taupe", "Taupe plaster", "Серо-коричневая штукатурка"),
    "bardage_blanc": ("Bardage blanc", "White clapboard", "Белая деревянная обшивка"),
    "bardage_gris": ("Bardage gris", "Grey clapboard", "Серая деревянная обшивка"),
    "bardage_rouge": ("Bardage rouge sombre", "Dark red clapboard", "Тёмно-красная деревянная обшивка"),
    "pierre_seche": ("Pierre sèche", "Dry stone", "Сухая каменная кладка"),
    "brique_claire": ("Briques claires", "Pale bricks", "Светлый кирпич"),
    "neige_escalier": ("Escalier de neige", "Snow stairs", "Снежные ступеньки"),
    "neige_dalle": ("Dalle de neige", "Snow slab", "Снежная плита"),
    "litiere": ("Litière de feuilles", "Leaf litter", "Лесная подстилка"),
    "mousse_sol": ("Tapis de mousse", "Moss ground", "Моховой покров"),
    "bitume_fissure": ("Bitume fissuré", "Cracked asphalt", "Потрескавшийся асфальт"),
    "trottoir_envahi": ("Trottoir envahi", "Overgrown pavement", "Заросший тротуар"),
    "carrelage_blanc": ("Carrelage blanc", "White wall tiles", "Белая плитка"),
    "carrelage_damier": ("Carrelage à cabochons", "Cabochon floor tiles", "Плитка с вставками"),
    "carrelage_vert": ("Carrelage vert d'eau", "Pale green tiles", "Бледно-зелёная плитка"),
    "linoleum_gris": ("Linoléum gris", "Grey linoleum", "Серый линолеум"),
    "linoleum_vert": ("Linoléum vert", "Green linoleum", "Зелёный линолеум"),
    "moquette_grise": ("Moquette grise", "Grey carpet floor", "Серое ковровое покрытие"),
    "moquette_rouge": ("Moquette rouge", "Red carpet floor", "Красное ковровое покрытие"),
    "parquet_clair": ("Parquet clair", "Light parquet", "Светлый паркет"),
    "parquet_sombre": ("Parquet sombre", "Dark parquet", "Тёмный паркет"),
    "papier_peint_fleurs": ("Papier peint à fleurs", "Floral wallpaper", "Обои в цветочек"),
    "papier_peint_rayures": ("Papier peint à rayures", "Striped wallpaper", "Обои в полоску"),
    "papier_peint_vert": ("Papier peint vert", "Green wallpaper", "Зелёные обои"),
    "papier_peint_enfant": ("Papier peint étoilé", "Starry wallpaper", "Обои со звёздами"),
    "lambris_blanc": ("Lambris blanc", "White wainscot", "Белая стеновая панель"),
    "plafond_dalles": ("Faux plafond", "Ceiling tiles", "Подвесной потолок"),
    "beton_peint_vert": ("Béton peint vert", "Green painted concrete", "Зелёный крашеный бетон"),
    "beton_peint_bleu": ("Béton peint bleu gris", "Blue-grey painted concrete", "Серо-синий крашеный бетон"),
    "mur_serveurs": ("Paroi technique", "Technical wall", "Техническая стена"),
    "sol_technique": ("Plancher technique", "Raised floor", "Фальшпол"),
    "panneau_dore": ("Panneau doré", "Golden panel", "Золотистая панель"),
    "panneau_cadrans": ("Panneau à cadrans", "Gauge panel", "Панель с приборами"),
    "panneau_synoptique": ("Panneau synoptique", "Process diagram panel", "Мнемосхема"),
    "treillis_acier": ("Treillis d'acier", "Steel truss", "Стальная ферма"),
    "treillis_rouge": ("Treillis rouge", "Red truss", "Красная ферма"),
    "gros_tuyau_jaune": ("Gros tuyau jaune", "Large yellow pipe", "Большая жёлтая труба"),
    "gros_tuyau_gris": ("Gros tuyau gris", "Large grey pipe", "Большая серая труба"),
}


# ------------------------------------------------------------------------------------------------ fichiers
T = "heraliz_decors:block/construction/"
M = "models/block/construction/"


def ecrire(rel, o):
    f = A / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


# images repeintes le 26/12 à 64 à 128 points par bloc par rue2/interieurs.py et rue2/matieres_blocs.py : ce programme n'écrit plus que leurs modèles
FINES = ("papier_peint_", "lambris_blanc", "plafond_dalles", "parquet_", "linoleum_", "moquette_", "carrelage_", "enduit_gris", "enduit_terre", "treillis_")


def image(nom, a):
    if nom.startswith(FINES):
        return
    f = A / ("textures/block/construction/%s.png" % nom)
    f.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a, "RGBA" if a.shape[-1] == 4 else "RGB").save(f, "PNG", optimize=True)


def nv(nom, v):
    return nom if v == 0 else "%s_%d" % (nom, v + 1)


def choix(modeles, **k):
    """Entrée d'un état : un modèle, ou plusieurs tirés au hasard. modeles : [(modèle, poids)]"""
    l = [dict(model=m, **k, **({"weight": p} if len(modeles) > 1 and p != 1 else {})) for m, p in modeles]
    return l if len(l) > 1 else l[0]


def gabarits():
    """Modèles communs des toits : mêmes faces que l'escalier et la dalle de Minecraft, sans ombre par face."""
    def f(t, uv, c=None):
        return dict(uv=uv, texture="#" + t, **({"cullface": c} if c else {}))

    def modele(nom, *elements):
        ecrire(M + "gabarit_toit_%s.json" % nom, {"parent": "minecraft:block/block", "textures": {"particle": "#devant"},
                                                  "elements": [{"from": a, "to": z, "shade": False, "faces": x} for a, z, x in elements]})
    # sol de forêt : cube dont les flancs ont la même clarté que le dessus
    plein = {"up": "top", "down": "bottom", "north": "side", "south": "side", "west": "side", "east": "side"}
    ecrire(M + "gabarit_sol.json", {"parent": "minecraft:block/block", "textures": {"particle": "#top"},
                                    "elements": [{"from": [0, 0, 0], "to": [16, 16, 16], "shade": False, "faces": {c: f(t, [0, 0, 16, 16], c) for c, t in plein.items()}}]})
    # monte vers l'est : marche basse à l'ouest (x 0 à 8), marche haute à l'est
    modele("escalier",
           ([0, 0, 0], [8, 8, 16], {"down": f("dessous", [0, 0, 8, 16], "down"), "up": f("dessus", [0, 0, 8, 16]), "west": f("devant", [0, 8, 16, 16], "west"),
                                    "north": f("cote", [8, 8, 0, 16], "north"), "south": f("cote", [0, 8, 8, 16], "south")}),
           ([8, 0, 0], [16, 16, 16], {"down": f("dessous", [8, 0, 16, 16], "down"), "up": f("dessus", [8, 0, 16, 16], "up"), "west": f("devant", [0, 0, 16, 16]),
                                      "east": f("dessous", [0, 0, 16, 16], "east"), "north": f("cote", [16, 0, 8, 16], "north"), "south": f("cote", [8, 0, 16, 16], "south")}))
    # angle sortant : seul le quart sud-est est haut ; pentes vers l'ouest et vers le nord
    modele("exterieur",
           ([0, 0, 0], [16, 8, 16], {"down": f("dessous", [0, 0, 16, 16], "down"), "up": f("dessus", [0, 0, 16, 16]), "west": f("devant", [0, 8, 16, 16], "west"),
                                     "north": f("devant", [0, 8, 16, 16], "north"), "south": f("cote", [0, 8, 16, 16], "south"), "east": f("cote", [16, 8, 0, 16], "east")}),
           ([8, 8, 8], [16, 16, 16], {"up": f("dessus", [8, 8, 16, 16], "up"), "west": f("devant", [8, 0, 16, 8]), "north": f("devant", [0, 0, 8, 8]),
                                      "south": f("cote", [8, 0, 16, 8], "south"), "east": f("cote", [0, 0, 8, 8], "east")}))
    # angle rentrant : seul le quart nord-ouest est bas
    modele("interieur",
           ([0, 0, 0], [16, 8, 16], {"down": f("dessous", [0, 0, 16, 16], "down"), "up": f("dessus", [0, 0, 16, 16]), "west": f("devant", [0, 8, 16, 16], "west"),
                                     "north": f("devant", [0, 8, 16, 16], "north"), "south": f("dessous", [0, 8, 16, 16], "south"), "east": f("dessous", [0, 8, 16, 16], "east")}),
           ([8, 8, 0], [16, 16, 16], {"up": f("dessus", [8, 0, 16, 16], "up"), "west": f("devant", [0, 0, 16, 8]), "north": f("cote", [16, 0, 8, 8], "north"),
                                      "south": f("dessous", [8, 0, 16, 8], "south"), "east": f("dessous", [0, 0, 16, 8], "east")}),
           ([0, 8, 8], [8, 16, 16], {"up": f("dessus", [0, 8, 8, 16], "up"), "north": f("devant", [8, 0, 16, 8]), "west": f("cote", [8, 0, 16, 8], "west"),
                                     "south": f("dessous", [0, 0, 8, 8], "south")}))
    for n, y in (("dalle", 0), ("dalle_haut", 8)):
        v = [0, 8 - y, 16, 16 - y]
        modele(n, ([0, y, 0], [16, y + 8, 16], {"down": f("dessous", [0, 0, 16, 16], None if y else "down"), "up": f("devant", [0, 0, 16, 16], "up" if y else None),
                                                **{c: f("devant", v, c) for c in ("north", "south", "west", "east")}}))


def toit(nom):
    p = [reduire(TOITS[nom](v)) for v in (0, 1, 2)]
    im = {}
    for v in (0, 1, 2):
        im[nv(nom, v)], im[nv(nom + "_rampant", v)] = p[v], rampant(p[v])
    im[nom + "_arete"], im[nom + "_noue"], im[nom + "_rive"] = angle(nom, p[0], False), angle(nom, p[0], True), rive(nom, p[0])
    for k, a in palette(im, 40).items():
        image(k, a)
    poids, G = (5, 3, 2), T + "gabarit_toit_"

    def tex(v, **k):
        return {"devant": T + nv(nom, v), "cote": T + nom + "_rive", "dessous": T + "toit_dessous", **k}
    for v in (0, 1, 2):
        ecrire(M + nv(nom, v) + ".json", {"parent": "minecraft:block/cube_all", "textures": {"all": T + nv(nom, v)}})
        ecrire(M + nv(nom + "_escalier", v) + ".json", {"parent": G + "escalier", "textures": tex(v, dessus=T + nv(nom + "_rampant", v))})
        for h in ("_dalle", "_dalle_haut"):
            ecrire(M + nv(nom + h, v) + ".json", {"parent": G + h[1:], "textures": {k: t for k, t in tex(v).items() if k != "cote"}})
    ecrire(M + nom + "_escalier_exterieur.json", {"parent": G + "exterieur", "textures": tex(0, dessus=T + nom + "_arete")})
    ecrire(M + nom + "_escalier_interieur.json", {"parent": G + "interieur", "textures": tex(0, dessus=T + nom + "_noue")})
    for s, q in (("", "stairs"), ("_interieur", "inner_stairs"), ("_exterieur", "outer_stairs")):           # à l'envers (corniche) : l'escalier de Minecraft
        ecrire(M + nom + "_escalier_envers" + s + ".json", {"parent": "minecraft:block/" + q, "textures": {k: T + nom for k in ("bottom", "top", "side")}})

    def trois(s):
        return [(T + nv(nom + s, v), poids[v]) for v in (0, 1, 2)]
    ecrire("blockstates/%s.json" % nom, {"variants": {"": choix(trois(""))}})
    ecrire("blockstates/%s_dalle.json" % nom, {"variants": {"type=bottom": choix(trois("_dalle")), "type=top": choix(trois("_dalle_haut")), "type=double": choix(trois(""))}})
    etats = {}
    for face, tour in (("east", 0), ("south", 90), ("west", 180), ("north", 270)):
        for h in ("bottom", "top"):
            for s in ("straight", "inner_left", "inner_right", "outer_left", "outer_right"):
                y = tour + (270 if h == "bottom" and s.endswith("left") else 90 if h == "top" and s.endswith("right") else 0)
                k = {"y": y % 360} if y % 360 else {}
                forme = "_interieur" if s.startswith("inner") else "_exterieur" if s.startswith("outer") else ""
                if h == "top":
                    e = dict(model=T + nom + "_escalier_envers" + forme, x=180, **k, uvlock=True)
                else:
                    e = dict(model=T + nom + "_escalier" + forme, **k) if forme else choix(trois("_escalier"), **k)
                etats["facing=%s,half=%s,shape=%s" % (face, h, s)] = e
    ecrire("blockstates/%s_escalier.json" % nom, {"variants": etats})
    for s in ("", "_escalier", "_dalle"):
        ecrire("models/item/%s%s.json" % (nom, s), {"parent": T + nom + s})


def cube(nom, peindre, poids, tours=False):
    for k, a in palette({nv(nom, v): reduire(peindre(v)) for v in range(len(poids))}, {"papi": 48, "pann": 90}.get(nom[:4], 30)).items():
        image(k, a)
        ecrire(M + k + ".json", {"parent": "minecraft:block/cube_all", "textures": {"all": T + k}})
    l = [dict(model=T + nv(nom, v), **({"y": y} if y else {}), **({"weight": p} if p != 1 else {})) for v, p in enumerate(poids) for y in ((0, 90, 180, 270) if tours else (0,))]
    ecrire("blockstates/%s.json" % nom, {"variants": {"": l}})
    ecrire("models/item/%s.json" % nom, {"parent": T + nom})


def treillis_bloc(nom, ton, passe):
    """Cube découpé, avec la face de derrière dessinée aussi : on voit la charpente au travers d'elle-même."""
    image(nom, treillis(ton, passe))
    faces = {c: dict(uv=[0, 0, 16, 16], texture="#t", cullface=c) for c in ("down", "up", "north", "south", "west", "east")}
    el = [{"from": [0, 0, 0], "to": [16, 16, 16], "faces": faces}]
    for c, vers, a, z in (("north", "south", [0, 0, .02], [16, 16, .02]), ("south", "north", [0, 0, 15.98], [16, 16, 15.98]), ("west", "east", [.02, 0, 0], [.02, 16, 16]),
                          ("east", "west", [15.98, 0, 0], [15.98, 16, 16]), ("down", "up", [0, .02, 0], [16, .02, 16]), ("up", "down", [0, 15.98, 0], [16, 15.98, 16])):
        el.append({"from": a, "to": z, "faces": {vers: dict(uv=[0, 0, 16, 16], texture="#t", cullface=c)}})
    ecrire(M + "gabarit_treillis.json", {"parent": "minecraft:block/block", "render_type": "minecraft:cutout_mipped", "textures": {"particle": "#t"}, "elements": el})
    ecrire(M + nom + ".json", {"parent": T + "gabarit_treillis", "textures": {"t": T + nom}})
    ecrire("blockstates/%s.json" % nom, {"variants": {"": {"model": T + nom}}})
    ecrire("models/item/%s.json" % nom, {"parent": T + nom})


def tuyau_bloc(nom, ton, g):
    """Mêmes états que « conduit » : un corps de 12 et, vers chaque voisin raccordé, un bras avec sa bride de 14."""
    image(nom, palette({"t": reduire(gros_tuyau(ton, g))}, 24)["t"])

    def f(uv, **k):
        return dict(uv=uv, texture="#t", **k)
    long, haut, bout, plat, debout = [5, 0, 7, 12], [0, 5, 12, 7], [0, 0, 12, 12], f([0, 13, 14, 14.5]), f([0, 13, 14, 14.5], rotation=90)
    corps = {c: f(bout) for c in ("north", "south", "west", "east", "up", "down")}
    cote = {"west": f(long), "east": f(long), "up": f(haut), "down": f(haut)}
    bride = {"west": debout, "east": debout, "up": plat, "down": plat}
    tete = {"parent": "minecraft:block/block", "textures": {"particle": "#t"}}
    ecrire(M + "gabarit_tuyau_corps.json", {**tete, "elements": [{"from": [2, 2, 2], "to": [14, 14, 14], "faces": corps}]})
    ecrire(M + "gabarit_tuyau_bras.json", {**tete, "elements": [{"from": [2, 2, 0], "to": [14, 14, 2], "faces": cote}, {"from": [1, 1, 0], "to": [15, 15, 1.5], "faces": {"south": f(bout), **bride}}]})
    ecrire(M + "gabarit_tuyau_objet.json", {**tete, "elements": [
        {"from": [2, 2, 1.5], "to": [14, 14, 14.5], "faces": {c: f(bout) for c in ("west", "east", "up", "down")}},
        {"from": [1, 1, 0], "to": [15, 15, 1.5], "faces": {"north": f(bout), "south": f(bout), **bride}}, {"from": [1, 1, 14.5], "to": [15, 15, 16], "faces": {"north": f(bout), "south": f(bout), **bride}}]})
    for s in ("corps", "bras", "objet"):
        ecrire(M + "%s_%s.json" % (nom, s), {"parent": T + "gabarit_tuyau_" + s, "textures": {"t": T + nom}})
    parts = [{"apply": {"model": T + nom + "_corps"}}]
    for c, k in (("north", {}), ("east", {"y": 90}), ("south", {"y": 180}), ("west", {"y": 270}), ("up", {"x": 270}), ("down", {"x": 90})):
        parts.append({"when": {c: "true"}, "apply": {"model": T + nom + "_bras", **k}})
    ecrire("blockstates/%s.json" % nom, {"multipart": parts})
    ecrire("models/item/%s.json" % nom, {"parent": T + nom + "_objet"})


def neige():
    """Toits enneigés : escalier et dalle ordinaires, image du bloc de neige de Minecraft (aucune image à nous)."""
    n, etats = "minecraft:block/snow", {}
    for s, q in (("", "stairs"), ("_interieur", "inner_stairs"), ("_exterieur", "outer_stairs")):
        ecrire(M + "neige_escalier%s.json" % s, {"parent": "minecraft:block/" + q, "textures": {k: n for k in ("bottom", "top", "side")}})
    for s, q in (("", "slab"), ("_haut", "slab_top")):
        ecrire(M + "neige_dalle%s.json" % s, {"parent": "minecraft:block/" + q, "textures": {k: n for k in ("bottom", "top", "side")}})
    for face, tour in (("east", 0), ("south", 90), ("west", 180), ("north", 270)):
        for h in ("bottom", "top"):
            for s in ("straight", "inner_left", "inner_right", "outer_left", "outer_right"):
                y = (tour + (270 if h == "bottom" and s.endswith("left") else 90 if h == "top" and s.endswith("right") else 0)) % 360
                e = {"model": T + "neige_escalier" + ("_interieur" if s.startswith("inner") else "_exterieur" if s.startswith("outer") else "")}
                e.update({**({"x": 180} if h == "top" else {}), **({"y": y} if y else {}), **({"uvlock": True} if y or h == "top" else {})})
                etats["facing=%s,half=%s,shape=%s" % (face, h, s)] = e
    ecrire("blockstates/neige_escalier.json", {"variants": etats})
    ecrire("blockstates/neige_dalle.json", {"variants": {"type=bottom": {"model": T + "neige_dalle"}, "type=top": {"model": T + "neige_dalle_haut"}, "type=double": {"model": "minecraft:block/snow_block"}}})
    for s in ("escalier", "dalle"):
        ecrire("models/item/neige_%s.json" % s, {"parent": T + "neige_" + s})
    # l'herbe dessous se couvre de neige
    ajouter(Path(__file__).resolve().parents[1] / "src/serveur/resources/data/minecraft/tags/blocks/snow.json", ["heraliz_decors:neige_escalier", "heraliz_decors:neige_dalle"])


def sol(nom, peindre, poids, cote, bas, tours):
    im = {}
    for v in range(len(poids)):
        a = peindre(v)
        im[nv(nom, v)] = reduire(a) if a.shape[0] == C else a
    foret = cote == "terre"
    if foret:                                                              # un bloc sur trois montre un peu de terre sur ses flancs
        im[nom + "_cote"] = flanc(im[nom], len(nom))
    for k, a in palette(im, 36).items():
        image(k, a)
        if not k.endswith("_cote"):
            if foret:                                                      # même clarté sur les flancs que dessus, comme les couches de sol : une pente se lit d'un seul tenant
                ecrire(M + k + ".json", {"parent": T + "gabarit_sol", "textures": {"top": T + k, "side": T + (nom + "_cote" if k == nom else k), "bottom": bas}})
            else:
                ecrire(M + k + ".json", {"parent": "minecraft:block/cube_bottom_top", "textures": {"top": T + k, "side": cote, "bottom": bas}})
    l = [dict(model=T + nv(nom, v), **({"y": y} if y else {}), **({"weight": p} if p != 1 else {})) for v, p in enumerate(poids) for y in ((0, 90, 180, 270) if tours else (0,))]
    ecrire("blockstates/%s.json" % nom, {"variants": {"": l}})
    ecrire("models/item/%s.json" % nom, {"parent": T + nom})


def textes():
    for langue, i in (("fr_fr", 0), ("en_us", 1), ("ru_ru", 2)):
        v = {}
        for n, t in TEXTES.items():
            v["block.heraliz_decors." + n] = t[i]
            if n in TOITS:
                m = t[3 + i]
                v["block.heraliz_decors.%s_escalier" % n] = ("Escalier : " + m, m + " stairs", "Ступеньки из " + m)[i]
                v["block.heraliz_decors.%s_dalle" % n] = ("Dalle : " + m, m + " slab", "Плита из " + m)[i]
        f = A / ("lang/%s.json" % langue)
        s = f.read_bytes().decode("utf-8")
        o = json.loads(s)
        for k, t in v.items():
            if o.get(k, t) != t:
                raise SystemExit("texte changé à la main dans %s : %s ; corriger ici d'abord" % (f.name, k))
        neuf = {k: t for k, t in v.items() if k not in o}
        if neuf:
            fin, nl = s.rstrip(), "\r\n" if "\r\n" in s else "\n"
            f.write_bytes((fin[:-1].rstrip() + "," + nl + ("," + nl).join(' "%s": %s' % (k, json.dumps(t, ensure_ascii=False)) for k, t in neuf.items()) + nl + "}" + s[len(fin):]).encode("utf-8"))


def filons():
    """Filons de la mine (filon_charbon, filon_fer) : la roche du jeu, et dedans des lentilles de minerai couchées, qui s'effacent avant le bord du bloc."""
    pack = A.parents[1] / "resourcepacks/heraliz_terrain/assets/minecraft/textures/block/stone.png"
    roche = np.asarray(Image.open(pack).convert("RGB"), np.float32).repeat(F, 0).repeat(F, 1) / 255
    for nom, fonce, moyen, clair, g in (("filon_charbon", (41, 40, 42), (62, 60, 61), (104, 102, 104), 811), ("filon_fer", (98, 64, 47), (138, 90, 62), (178, 130, 94), 831)):
        im = {}
        for i in range(3):
            pente = (Y + 2.2 * np.sin(2 * np.pi * (X / N + i / 3))) % N                                      # couches un peu ondulées
            yi, xi = np.clip((pente * F).astype(int), 0, C - 1), np.arange(C)[None, :].repeat(C, 0)
            v = (b(7, 2, g + i, 3, .5) * .7 + b(16, 5, g + 5 + i, 3) * .3)[yi, xi]
            f = b(40, 30, g + 9, 2)
            m = doux(.53, .60, v) * milieu(6.5)
            c = mel(uni(*moyen), rvb(*fonce), doux(.56, .68, v)[..., None][..., 0]) * (1 + (f - .5) * .30)[..., None]
            c = mel(c, rvb(*clair), doux(.74, .82, f) * .55)
            c = mel(roche * (1 - .20 * doux(.47, .55, v) * milieu(6.5) * (1 - m))[..., None], c, m * .92)
            im[i] = reduire(relief(c, flou(m * F * .6, 1.2), .5))
        im = palette(im, 40)
        Image.fromarray(im[0], "RGB").save(A / ("textures/block/%s.png" % nom), "PNG", optimize=True)
        for i in (1, 2):
            image("%s_%d" % (nom, i + 1), im[i])
            ecrire("models/block/construction/%s_%d.json" % (nom, i + 1), {"parent": "minecraft:block/cube_all", "textures": {"all": T + "%s_%d" % (nom, i + 1)}})
        m = ["heraliz_decors:block/" + nom] + [T + "%s_%d" % (nom, i) for i in (2, 3)]
        ecrire("blockstates/%s.json" % nom, {"variants": {"": [{"model": q, **({"y": y} if y else {})} for q in m for y in (0, 180)]}})


def ajouter(f, v):
    """Ajoute à la fin d'une étiquette de blocs ceux qui y manquent ; le reste du fichier (à d'autres outils) ne bouge pas."""
    t = f.read_text(encoding="utf-8") if f.exists() else '{\n "replace": false,\n "values": [\n ]\n}\n'
    deja = [x["id"] if isinstance(x, dict) else x for x in json.loads(t)["values"]]
    neuf = [x for x in v if x not in deja]
    if neuf:
        i = t.rindex("]")
        t = t[:i].rstrip() + ("," if deja else "") + "\n" + ",\n".join('  "%s"' % x for x in neuf) + "\n " + t[i:]
        json.loads(t)
        f.write_text(t, encoding="utf-8", newline="\n")


def etiquettes():
    d = Path(__file__).resolve().parents[1] / "src/serveur/resources/data/minecraft/tags/blocks/mineable"
    for outil, l in OUTILS.items():
        f = d / (outil + ".json")
        ajouter(f, ["heraliz_decors:" + n + s for n in l for s in (("", "_escalier", "_dalle") if n in TOITS else ("",))])


def main():
    p = argparse.ArgumentParser(description="Blocs de construction de l'île")
    p.add_argument("--seul", nargs="*", help="ne refait que ces blocs")
    seul = p.parse_args().seul

    def veut(n):
        return not seul or n in seul
    gabarits()
    image("toit_dessous", palette({"d": reduire(dessous())}, 16)["d"])
    for n in filter(veut, TOITS):
        toit(n)
    for n in filter(veut, MURS):
        cube(n, *MURS[n])
    for n in filter(veut, SOLS):
        sol(n, *SOLS[n])
    if veut("neige"):
        neige()
    if veut("filons"):
        filons()
    for n in filter(veut, INTERIEURS):
        cube(n, *INTERIEURS[n])
    for n in filter(veut, TREILLIS):
        treillis_bloc(n, *TREILLIS[n])
    for n in filter(veut, TUYAUX):
        tuyau_bloc(n, *TUYAUX[n])
    textes()
    etiquettes()
    l = list((A / "textures/block/construction").glob("*.png"))
    print("[construction] %d blocs, %d images de %d points, %d octets" % (len(TEXTES) + 2 * len(TOITS), len(l), N, sum(f.stat().st_size for f in l)))


if __name__ == "__main__":
    main()
