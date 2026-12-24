#!/usr/bin/env python3
"""Portes simples du bunker (porte de bunker, porte en métal, porte de bureau) : textures à nous, 64 points par bloc.

    python modules/bunker/outils/portes.py

Les textures d'origine de ces trois portes (textures/block/door_bunker_*, metal_door_*, door_office_*, textures/item/...) viennent de
HBM Modernized (GPL-3.0) : elles restent en place, intactes, avec leur licence ; nos modèles pointent simplement sur les nouvelles,
rangées à part dans textures/block/portes/ et textures/item/portes/. Mêmes modèles de porte de Minecraft, aucune face de plus.
Écrit aussi les modèles (models/block/<porte>_*.json, models/item/<porte>.json).
"""
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE / "modules/boutique/outils/caisses"))
from peinture import *                                                   # matières, relief, dessin net

ASSETS = ICI.parent / "src/client/resources/assets/heralisz_bunker"
U = 32                                                                   # points de peinture par unité (la porte fait 16 x 32)
H, L = 32 * U, 16 * U
Y, X = (np.mgrid[0:H, 0:L] + .5) / U


def d_rect(x0, y0, x1, y1, r=0.0):
    """Distance signée à un rectangle aux coins ronds (unités)."""
    qx, qy = np.abs(X - (x0 + x1) / 2) - (x1 - x0) / 2 + r, np.abs(Y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def d_rond(x, y, r):
    return np.hypot(X - x, Y - y) - r


def d_trait(x0, y0, x1, y1, e):
    vx, vy = x1 - x0, y1 - y0
    t = np.clip(((X - x0) * vx + (Y - y0) * vy) / (vx * vx + vy * vy), 0, 1)
    return np.hypot(X - x0 - t * vx, Y - y0 - t * vy) - e / 2


def m_(d, f=.04):
    return np.clip(.5 - d / f, 0, 1)


class Porte:
    """Couleur et relief ; chaque pièce posée a son chanfrein et son ombre."""

    def __init__(self, c, g):
        self.c = np.ones((H, L, 3), np.float32) * c
        self.h = np.zeros((H, L), np.float32)
        self.a = np.ones((H, L), np.float32)                             # percée : on voit à travers, comme avant
        self.g = g

    def piece(self, d, c, haut=1.0, chanfrein=.22, ombre=.5, brille=0.0):
        """Pose une pièce : d = distance signée, haut en unités de relief (négatif = creux)."""
        m = m_(d)
        if haut > 0 and ombre:
            o = np.roll(flou(m, 9), (10, 6), (0, 1)) * (1 - m)
            self.c = self.c * (1 - np.clip(o * 1.25, 0, 1) * ombre)[..., None]
        if haut < 0:
            o = np.clip(1 - np.roll(flou(1 - m, 9), (0, 0), (0, 1)), 0, 1)
            haut_o = np.roll(flou(1 - m, 8), (12, 7), (0, 1)) * m
            self.c = self.c * (1 - np.clip(haut_o * 1.3, 0, 1) * ombre)[..., None]
        self.c = mel(self.c, c if np.ndim(c) == 3 else np.ones_like(self.c) * c, m)
        if haut < 0:
            self.c = self.c * (1 - np.clip(np.roll(flou(1 - m, 8), (12, 7), (0, 1)) * m * 1.3, 0, 1) * ombre)[..., None]
        self.h = self.h + np.clip(-d / chanfrein, 0, 1) * haut * U * .16
        if brille:
            self.c = self.c + (brille * m * np.exp(-((X * .8 + Y - 9) / 1.3) ** 2))[..., None]
        return m

    def vis(self, x, y, r=.34, c=(150, 154, 160)):
        d = d_rond(x, y, r)
        self.piece(d_rond(x, y, r + .12), rvb(30, 32, 34), -.10, .1, .2)
        self.piece(d, rvb(*c), .9, r * .8, .5)
        self.c = self.c * (1 - .65 * m_(np.maximum(np.abs((X - x) * .8 + (Y - y) * .6) - .045, d + .06)))[..., None]

    def use(self, force=.6, rouille=.35, bas=26):
        """Usure franche mais localisée : arêtes au métal nu, un peu de rouille et de crasse au pied."""
        n, f = bruit(H, L, 12, 6, self.g, 5, .55), bruit(H, L, 40, 20, self.g + 1, 3)
        gy, gx = np.gradient(flou(self.h, 1.2))
        ar = doux(.35, 1.1, np.hypot(gx, gy))
        self.c = mel(self.c, rvb(176, 180, 184), np.clip(ar * doux(.52, .66, n) * force, 0, 1))
        self.c = self.c * (1 + (n - .5) * .16 + (f - .5) * .10)[..., None]
        self.c = mel(self.c, rvb(116, 62, 32), doux(bas, 32.5, Y + (n - .5) * 6) * doux(.50, .68, f) * rouille)
        self.c = self.c * (1 - .22 * doux(27, 32, Y))[..., None]

    def fini(self, brille=.10):
        r = relief(self.c, flou(self.h, 1.4), 1.0, brille=brille, dur=18)
        a = np.asarray(Image.fromarray((np.clip(r, 0, 1) * 255 + .5).astype(np.uint8)).resize((64, 128), Image.LANCZOS), np.float32) / 255
        al = np.asarray(Image.fromarray((self.a * 255).astype(np.uint8)).resize((64, 128), Image.BOX), np.float32) / 255
        fl = a + (a - np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((32, 64), Image.BOX).resize((64, 128), Image.BICUBIC), np.float32) / 255) * .30
        fl = np.dstack([np.clip(fl, 0, 1), (al >= .5).astype(np.float32)])
        fl[al < .5] = 0
        return Image.fromarray((fl * 255 + .5).astype(np.uint8), "RGBA")


def danger(x0, y0, x1, y1, pas=2.0):
    """Bandes de danger jaune et noir, à 45 degrés."""
    s = m_(np.abs(((X + Y) / pas) % 1 - .5) * pas - pas * .25, .05)
    return mel(np.ones((H, L, 3), np.float32) * rvb(248, 190, 22), rvb(26, 25, 24), s)


def acier(g, c=(120, 125, 132), k=.05):
    f = bruit(H, L, 3, 180, g, 2)
    return np.ones((H, L, 3), np.float32) * rvb(*c) * (1 + (f - .5) * k * 2)[..., None]


def charnieres(p, ys, c=(74, 78, 84)):
    for y in ys:
        p.piece(d_rect(.15, y - 1.3, 1.25, y + 1.3, .3), rvb(*c), 1.0, .35, .5)
        for k in (-.45, .45):
            p.c = p.c * (1 - .55 * m_(np.maximum(np.abs(Y - y - k) - .05, d_rect(.15, y - 1.3, 1.25, y + 1.3, .3))))[..., None]


def porte_bunker():
    """Porte blindée vert armée : volant, traverses boulonnées, bandes de danger, fente de tir vitrée."""
    p = Porte(rvb(62, 66, 72), 3)
    p.piece(d_rect(0, 0, 16, 32), acier(1, (66, 70, 76)), .6, .30, 0)
    vert = rvb(98, 116, 76)
    p.piece(d_rect(1.15, 1.15, 14.85, 30.85, .5), rvb(20, 21, 22), -.6, .2, .5)
    p.piece(d_rect(1.45, 1.45, 14.55, 30.55, .4), vert, 1.1, .42, .3)
    for y in (2.3, 28.0):
        b = d_rect(1.95, y, 14.05, y + 1.7)
        p.c = mel(p.c, danger(0, 0, 16, 32, 1.9), m_(b))
    for y in (5.2, 25.1):                                                # traverses
        p.piece(d_rect(1.45, y, 14.55, y + 1.75, .25), vert * 1.12, 1.2, .34, .55)
        for x in (2.7, 6.2, 9.8, 13.3):
            p.vis(x, y + .88)
    p.piece(d_rect(3.6, 7.25, 12.4, 10.0, .5), acier(2, (104, 109, 116)), .9, .3, .5)                 # fente grillagée, à jour
    fente = d_rect(4.25, 7.75, 11.75, 9.5, .1)
    p.piece(fente, rvb(16, 20, 22), -.8, .12, .6)
    for k in range(1, 6):
        x = 4.25 + k * 1.25
        p.piece(np.maximum(np.abs(X - x) - .14, fente), acier(3, (132, 137, 144)), .6, .12, .3)
    p.a = np.where((fente < -.10) & (np.abs((X - 4.25) % 1.25) > .19) & (np.abs((X - 4.25) % 1.25) < 1.06), 0, p.a)
    p.piece(d_rond(8, 16.4, 5.15), acier(4, (84, 89, 96)), .8, .4, .55)                               # platine du volant
    p.piece(d_rond(8, 16.4, 4.35), rvb(46, 49, 54), -.7, .25, .5)
    for k in range(8):
        a = np.pi / 8 + k * np.pi / 4
        p.vis(8 + 4.74 * np.cos(a), 16.4 + 4.74 * np.sin(a), .22)
    rouge = rvb(196, 38, 30)
    for k in range(3):
        a = np.pi / 2 + k * np.pi / 3
        p.piece(d_trait(8 - 3.1 * np.cos(a), 16.4 - 3.1 * np.sin(a), 8 + 3.1 * np.cos(a), 16.4 + 3.1 * np.sin(a), .62), rouge * .92, 1.0, .26, .5)
    p.piece(np.abs(np.hypot(X - 8, Y - 16.4) - 3.25) - .44, rouge, 1.5, .40, .6)
    p.piece(d_rond(8, 16.4, 1.02), acier(5, (150, 154, 160)), 1.3, .5, .5)
    p.vis(8, 16.4, .36)
    # étoile au pochoir (dessin symétrique : l'autre côté de la porte montre la même image retournée, un mot y serait à l'envers)
    e = Dessin(H, L).etoile(.5, 23.55 / 32, 1.55 / 32).rect(2.9 / 16, 23.25 / 32, 5.6 / 16, 23.75 / 32).rect(10.4 / 16, 23.25 / 32, 13.1 / 16, 23.75 / 32).m()
    p.c = mel(p.c, rvb(238, 236, 222), e * .94)
    for y in (8.7, 21.6):                                                # pênes d'acier côté serrure
        p.piece(d_rect(14.0, y - .55, 15.75, y + .55, .2), acier(6, (156, 160, 166)), 1.2, .3, .5)
    charnieres(p, (6.1, 26.0))
    p.use(.75, .45)
    return p.fini()


def porte_metal():
    """Porte de service bleue : deux panneaux emboutis, ouïes, plaque de propreté, poignée, panneau électrique."""
    p = Porte(rvb(50, 54, 62), 13)
    p.piece(d_rect(0, 0, 16, 32), acier(11, (64, 68, 76)), .6, .30, 0)
    bleu = rvb(48, 98, 168)
    p.piece(d_rect(1.05, 1.05, 14.95, 31.3, .3), rvb(18, 19, 22), -.6, .2, .5)
    p.piece(d_rect(1.3, 1.3, 14.7, 31.1, .3), bleu, 1.0, .38, .3)
    for y0, y1 in ((3.0, 13.2), (18.6, 27.0)):
        p.piece(d_rect(2.7, y0, 13.3, y1, .7), bleu * .93, -.9, .45, .35)
        p.piece(d_rect(3.35, y0 + .65, 12.65, y1 - .65, .45), bleu * 1.03, .9, .45, .25)
    for k in range(6):                                                   # ouïes
        y = 19.95 + k * 1.05
        p.piece(d_rect(4.3, y, 11.7, y + .60, .28), rvb(12, 16, 24), -1.0, .18, .7)
        p.piece(d_rect(4.3, y + .34, 11.7, y + .72, .16), bleu * 1.18, 1.0, .20, .4)
    # triangle jaune : danger électrique
    tri = np.maximum(Y - 10.4, np.maximum(-(X - 8) * .866 - (Y - 10.4) * .5 - 2.75, (X - 8) * .866 - (Y - 10.4) * .5 - 2.75))
    p.piece(tri, rvb(22, 21, 20), .5, .12, .45)
    p.c = mel(p.c, rvb(255, 204, 24), m_(tri + .42))
    ecl = Dessin(H, L).poly([(x / 16, y / 32) for x, y in ((8.55, 6.5), (7.1, 8.35), (7.9, 8.35), (7.35, 9.85), (9.05, 7.75), (8.2, 7.75))]).m()
    p.c = mel(p.c, rvb(22, 21, 20), ecl)
    p.piece(d_rect(1.7, 27.9, 14.3, 30.7, .2), acier(14, (168, 172, 178)), .7, .2, .4, .10)
    for x in (2.4, 13.6):
        for y in (28.5, 30.1):
            p.vis(x, y, .22)
    p.piece(d_rect(12.05, 13.9, 14.25, 18.1, .5), acier(15, (150, 154, 160)), .8, .28, .55)            # poignée
    p.piece(d_rond(13.15, 15.15, .62), acier(16, (196, 200, 206)), 1.1, .35, .4)
    p.piece(d_trait(13.15, 15.15, 10.2, 15.15, .72), acier(17, (206, 210, 216)), 1.4, .34, .7)
    p.piece(d_rond(13.15, 17.1, .34), rvb(20, 20, 22), -.6, .14, .4)
    charnieres(p, (5.0, 16.0, 27.0), (150, 154, 162))
    p.use(.55, .40, 28)
    return p.fini()


def porte_bureau():
    """Porte de bureau : panneau clair, vitre armée étroite, poignée et plaque en aluminium."""
    p = Porte(rvb(70, 70, 74), 23)
    p.piece(d_rect(0, 0, 16, 32), acier(21, (86, 88, 94)), .6, .30, 0)
    bois = np.asarray(photo("Wood049", H, L, rvb(196, 158, 108), .92, .85, tourne=True), np.float32)
    p.piece(d_rect(1.0, 1.0, 15.0, 31.4, .15), rvb(20, 19, 18), -.6, .2, .5)
    p.piece(d_rect(1.2, 1.2, 14.8, 31.2, .15), bois, .9, .30, .3)
    p.piece(d_rect(9.0, 3.2, 13.2, 14.0, .3), rvb(44, 45, 48), .8, .22, .5)                            # vitre
    v = d_rect(9.55, 3.75, 12.65, 13.45, .15)
    m = p.piece(v, rvb(112, 142, 150), -.6, .12, .5)
    fx, fy = np.abs(((X - 9.55) / 1.034) % 1 - .5) * 1.034, np.abs(((Y - 3.75) / 1.08) % 1 - .5) * 1.08
    fil = np.maximum(np.maximum(m_(.517 - fx - .125), m_(.54 - fy - .125)), 0) * m
    p.c = mel(p.c, rvb(92, 104, 108), fil)
    ref = np.maximum(m_(np.abs(X + Y * .55 - 14.1) - .30), m_(np.abs(X + Y * .55 - 15.4) - .13)) * m
    p.c = mel(p.c, rvb(214, 232, 238), ref)
    p.a = np.where((v < -.12) & (fil < .5) & (ref < .5), 0, p.a)          # vitre armée : on voit à travers entre les fils
    p.piece(d_rect(1.7, 27.2, 14.3, 30.8, .2), acier(24, (178, 182, 188)), .7, .2, .4, .10)
    p.piece(d_rect(12.2, 14.9, 14.1, 18.7, .5), acier(25, (176, 180, 186)), .7, .26, .55)
    p.piece(d_rond(13.15, 16.0, .55), acier(26, (206, 210, 216)), 1.0, .32, .4)
    p.piece(d_trait(13.15, 16.0, 10.5, 16.0, .62), acier(27, (214, 218, 224)), 1.3, .30, .7)
    p.piece(d_rond(13.15, 17.7, .30), rvb(24, 24, 26), -.6, .12, .4)
    p.piece(d_rect(3.0, 5.6, 7.4, 7.6, .2), rvb(236, 236, 230), .5, .14, .4)                           # plaque de porte vide
    for y in (6.25, 6.95):
        p.c = mel(p.c, rvb(90, 92, 96), m_(d_rect(3.5, y - .12, 6.9 if y < 6.5 else 5.6, y + .12)))
    charnieres(p, (5.0, 16.0, 27.0), (168, 172, 178))
    p.use(.30, .22, 29)
    return p.fini()


PORTES = {"door_bunker": ("porte_bunker", porte_bunker), "metal_door": ("porte_metal", porte_metal), "door_office": ("porte_bureau", porte_bureau)}


def icone(im):
    """Icône d'inventaire de 32 x 32 : la porte de face, un liseré sombre."""
    p = im.resize((14, 28), Image.LANCZOS)
    r = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    r.paste(Image.new("RGBA", (16, 30), (22, 23, 26, 255)), (8, 1))
    r.alpha_composite(p, (9, 2))
    return r


def main():
    for bloc, (nom, f) in PORTES.items():
        im = f()
        for d in ("textures/block/portes", "textures/item/portes"):
            (ASSETS / d).mkdir(parents=True, exist_ok=True)
        im.crop((0, 0, 64, 64)).save(ASSETS / f"textures/block/portes/{nom}_haut.png", optimize=True)
        im.crop((0, 64, 64, 128)).save(ASSETS / f"textures/block/portes/{nom}_bas.png", optimize=True)
        icone(im).save(ASSETS / f"textures/item/portes/{nom}.png", optimize=True)
        for m in sorted((ASSETS / "models/block").glob(bloc + "_*.json")) + [ASSETS / f"models/item/{bloc}.json"]:
            t = m.read_text(encoding="utf-8")
            for a, b in ((f"block/{bloc}_bottom", f"block/portes/{nom}_bas"), (f"block/{bloc}_top", f"block/portes/{nom}_haut"), (f"item/{bloc}", f"item/portes/{nom}")):
                t = t.replace(f'"heralisz_bunker:{a}"', f'"heralisz_bunker:{b}"')
            json.loads(t)
            m.write_text(t, encoding="utf-8", newline="")
        print("écrit", nom)


if __name__ == "__main__":
    main()
