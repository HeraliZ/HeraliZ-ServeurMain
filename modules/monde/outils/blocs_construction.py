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
        t = doux(.60, .74, b(5, 7, 70 + var)) * milieu()
        c = mel(c, rvb(140, 112, 92) * (.86 + .3 * f)[..., None] * (1 + .12 * np.cos(p - .7))[..., None], t * .55)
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
        seuil = (.83, .80, .765, .70)[var]
        e = doux(seuil, seuil + .035, u) * milieu(4)
        nb = uni(*nu) * (.86 + .5 * (fil - .3))[..., None]
        c = mel(c * (1 - .20 * np.clip(flou(e, 4) * 2, 0, 1) * (1 - e))[..., None], nb, e * .92)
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


def terre_cote(dessus, g):
    """Côté d'un bloc de sol : notre terre, le dessus qui déborde un peu."""
    t = np.asarray(Image.open(PACK / "dirt.png").convert("RGB"), np.float32)[:N, :N] / 255
    e = 3.2 + 3.6 * np.random.default_rng(g).random(N)
    e = (e + np.roll(e, 1) + np.roll(e, -1)) / 3
    y = np.arange(N)[:, None] + .5
    t = t * (1 - .35 * ((y >= e[None]) & (y < e[None] + 1.2)))[..., None]
    return mel(t, dessus, (y < e[None]).astype(float))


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


# ------------------------------------------------------------------------------------------------ liste (même ordre que BlocsConstruction.java)
MURS = {
    # nom : (peinture(variante), poids de chaque variante)
    "enduit_gris": (lambda v: enduit((203, 197, 186), 201, v), (6, 6, 1)),
    "enduit_terre": (lambda v: enduit((166, 148, 128), 221, v), (6, 6, 1)),
    "bardage_blanc": (lambda v: bardage([(204, 200, 190), (198, 194, 184), (208, 205, 196)], (138, 129, 116), 241, v, True), (6, 5, 3, 1)),
    "bardage_gris": (lambda v: bardage([(138, 133, 125), (128, 123, 115), (147, 142, 134), (133, 126, 116)], (112, 104, 94), 261, v, False), (4, 4, 3)),
    "bardage_rouge": (lambda v: bardage([(112, 65, 57), (105, 60, 53), (118, 70, 61)], (112, 96, 82), 281, v, True), (6, 5, 3, 1)),
    "pierre_seche": (pierre_seche, (1, 1, 1, 1)),
    "brique_claire": (brique_claire, (1, 1, 1)),
}
SOLS = {
    # nom : (peinture, poids, image du côté, image du dessous, quatre sens)
    "litiere": (litiere, (1, 1, 1), "terre", "minecraft:block/dirt", True),
    "mousse_sol": (mousse_sol, (1, 1, 1), "terre", "minecraft:block/dirt", True),
    "bitume_fissure": (bitume_fissure, (3, 3, 3, 2), "minecraft:block/black_wool", "minecraft:block/black_wool", True),
    "trottoir_envahi": (trottoir_envahi, (1, 1, 1, 1), "minecraft:block/smooth_stone", "minecraft:block/smooth_stone", False),
}
# outil qui casse vite chaque bloc (étiquettes « mineable » de Minecraft)
OUTILS = {
    "pickaxe": ["tuile_brune", "tuile_grise", "tole_grise", "enduit_gris", "enduit_terre", "pierre_seche", "brique_claire", "bitume_fissure", "trottoir_envahi"],
    "axe": ["bardeau", "bardage_blanc", "bardage_gris", "bardage_rouge"],
    "shovel": ["litiere", "couche_litiere", "mousse_sol", "couche_mousse"],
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
    "litiere": ("Litière de feuilles", "Leaf litter", "Лесная подстилка"),
    "mousse_sol": ("Tapis de mousse", "Moss ground", "Моховой покров"),
    "bitume_fissure": ("Bitume fissuré", "Cracked asphalt", "Потрескавшийся асфальт"),
    "trottoir_envahi": ("Trottoir envahi", "Overgrown pavement", "Заросший тротуар"),
}


# ------------------------------------------------------------------------------------------------ fichiers
T = "heraliz_decors:block/construction/"
M = "models/block/construction/"


def ecrire(rel, o):
    f = A / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def image(nom, a):
    f = A / ("textures/block/construction/%s.png" % nom)
    f.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a, "RGB").save(f, "PNG", optimize=True)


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


def cube(nom, peindre, poids):
    for k, a in palette({nv(nom, v): reduire(peindre(v)) for v in range(len(poids))}).items():
        image(k, a)
        ecrire(M + k + ".json", {"parent": "minecraft:block/cube_all", "textures": {"all": T + k}})
    ecrire("blockstates/%s.json" % nom, {"variants": {"": choix([(T + nv(nom, v), p) for v, p in enumerate(poids)])}})
    ecrire("models/item/%s.json" % nom, {"parent": T + nom})


def sol(nom, peindre, poids, cote, bas, tours):
    im = {}
    for v in range(len(poids)):
        a = peindre(v)
        im[nv(nom, v)] = reduire(a) if a.shape[0] == C else a
    if cote == "terre":
        im[nom + "_cote"] = terre_cote(im[nom], len(nom))
        cote = T + nom + "_cote"
    for k, a in palette(im, 36).items():
        image(k, a)
        if not k.endswith("_cote"):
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


def etiquettes():
    d = Path(__file__).resolve().parents[1] / "src/serveur/resources/data/minecraft/tags/blocks/mineable"
    for outil, l in OUTILS.items():
        f = d / (outil + ".json")
        o = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"replace": False, "values": []}
        v = ["heraliz_decors:" + n + s for n in l for s in (("", "_escalier", "_dalle") if n in TOITS else ("",))]
        o["values"] += [x for x in v if x not in o["values"]]
        f.write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")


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
    textes()
    etiquettes()
    l = list((A / "textures/block/construction").glob("*.png"))
    print("[construction] %d blocs, %d images de %d points, %d octets" % (len(TEXTES) + 2 * len(TOITS), len(l), N, sum(f.stat().st_size for f in l)))


if __name__ == "__main__":
    main()
