#!/usr/bin/env python3
"""Passerelles de corde et de planches (Passerelle.java, heraliz_decors) : tablier, cordes et poteaux d'amarrage qui se tiennent vraiment.

    python modules/monde/outils/passerelles.py

Avant, une passerelle était faite de dalles et de chaînes : elle ployait par marches d'un demi-bloc, les chaînes se coupaient à chaque marche et ne tenaient à rien.
Ici, tout suit la même courbe, au huitième de bloc près :
- passerelle_tablier : quatre planches par bloc, en pente douce ; traverse : le rondin qui les porte ;
- passerelle_corde (dans la case au-dessus du bord du tablier) : la corde où l'on se tient, un bloc plus haut que les planches, la corde porteuse sous leur bout, et
  avec « montant » la cordelette nouée de l'une à l'autre ;
- passerelle_poteau (aux deux têtes, posé sur le sol) : un poteau planté, les deux cordes nouées autour, et son hauban retenu au sol derrière.

Repère, en points (16 = 1 bloc) : la pièce MONTE vers l'est (x). niveau : hauteur de son départ, en huitièmes de bloc (1 à 8) ; pente : huitièmes gagnés sur ce bloc (0 à 4).
cote : bord droit (sud) ou gauche (nord) quand on regarde vers « facing ». Pose : corde_raide de outils/ile/passerelle.py."""
from pathlib import Path

import numpy as np
from PIL import Image

import blocs_construction as K
from blocs_construction import A, T, ecrire
from pieces_pente import Maillage, etats, modele, objet
from peinture import bruit

EP = 1.7                                                                     # épaisseur des planches
P = "heraliz_decors:block/pente/"


def planche():
    """Image commune, 64 x 64 : en haut les planches (entières, puis cassées), en bas le rondin, le bout des planches et la corde."""
    n, r = 64, np.random.default_rng(2412)
    c, a = np.zeros((n, n, 3), np.float32), np.ones((n, n), np.float32)
    grain = lambda g, fy, fx, h, w: bruit(256, 256, fy, fx, g, 3)[:h, :w]  # noqa: E731
    tons = [(121, 98, 74), (107, 86, 66), (132, 109, 83), (114, 94, 75)]
    for casse in (0, 1):
        x0 = 32 * casse
        for k in range(4):
            u = slice(x0 + 8 * k, x0 + 8 * k + 7)
            g = r.random((32, 7)).astype(np.float32)
            v = np.repeat(r.random((1, 7)), 32, 0) * .6 + .4 * np.repeat(r.random((8, 7)), 4, 0)
            b = np.array(tons[(k + casse) % 4], np.float32) / 255 * (.86 + .26 * v + .08 * (g - .5))[..., None]
            b[:, 0] *= 1.10
            b[:, 6] *= .74
            for y in (3, 28):                                                # deux clous à chaque bout
                b[y, 2] = b[y, 4] = np.array((52, 46, 42)) / 255
            f = int(r.integers(6, 26))
            b[f:f + 5, int(r.integers(1, 6))] *= .62                         # une fente
            c[0:32, u] = b
            c[0:32, x0 + 8 * k + 7] = b[:, 6] * .8
            a[0:32, x0 + 8 * k + 7] = 0
        if casse:                                                            # une planche partie, une autre brisée au milieu
            a[0:32, x0 + 8:x0 + 16] = 0
            for i in range(7):
                l = 13 + int(r.integers(0, 5))
                a[l:l + 9 + int(r.integers(0, 4)), x0 + 16 + i] = 0
    y, x = np.mgrid[0:8, 0:64]                                               # rondin de la traverse et du poteau
    c[32:40] = (np.array((104, 80, 58), np.float32) / 255) * (.80 + .30 * np.sin(np.pi * (y + .5) / 8) + .16 * (r.random((8, 64)) - .5) + .10 * np.sin(x * .4 + y))[..., None]
    y, x = np.mgrid[0:4, 0:64]                                               # bout des planches, vu de côté
    c[40:44] = (np.array((112, 90, 68), np.float32) / 255) * (.92 - .10 * y + .14 * (r.random((4, 64)) - .5))[..., None]
    a[40:44, 7::8] = 0
    y, x = np.mgrid[0:8, 0:64]                                               # chanvre : deux torons en biais
    t = ((x + 2 * (y % 4)) % 8) / 8
    c[48:56] = (np.array((158, 134, 98), np.float32) / 255) * (.62 + .46 * np.sin(np.pi * t) + .08 * (r.random((8, 64)) - .5))[..., None]
    s = c.copy()                                                             # sous les trous : la couleur du bois, pas de liseré noir de loin
    s[a < .5] = np.array((112, 90, 68)) / 255
    im = np.dstack([np.clip(s, 0, 1), a])
    A.joinpath("textures/block/construction/passerelle.png").parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((im * 255 + .5).astype(np.uint8), "RGBA").save(A / "textures/block/construction/passerelle.png", optimize=True)


def uv(x0, y0, x1, y1, m=.08):
    return ((x0 + m) / 64, (y0 + m) / 64, (x1 - m) / 64, (y1 - m) / 64)


BOIS, CORDE = dict(flanc=uv(0, 32, 40, 40), dessus=uv(0, 32, 40, 40)), dict(flanc=uv(0, 48, 32, 52), dessus=uv(0, 52, 32, 56))


def tablier(h, p, casse, traverse):
    m, a, b = Maillage(), h, h + 2 * p
    u = uv(32 * casse, 0, 32 * casse + 32, 32, 0)
    m.face([(0, a, 0), (16, b, 0), (16, b, 16), (0, a, 16)], u)
    m.face([(0, a - EP, 16), (16, b - EP, 16), (16, b - EP, 0), (0, a - EP, 0)], (u[0], u[3], u[2], u[1]))
    e = uv(0, 40, 32, 44)
    m.face([(0, a, 16), (16, b, 16), (16, b - EP, 16), (0, a - EP, 16)], e)
    m.face([(16, b, 0), (0, a, 0), (0, a - EP, 0), (16, b - EP, 0)], e)
    if traverse:
        c = (a + b) / 2 - EP - 1.3
        m.barre((6.6, c), (9.4, c), 1.4, 8.9, bouts=(True, True), flanc=uv(0, 32, 6, 38), dessus=uv(0, 32, 6, 40))
    return m


def corde(h, p, z, montant):
    m, a, b = Maillage(), h, h + 2 * p
    m.barre((0, a), (16, b), .85, .85, z, **CORDE)
    s = z + (.9 if z > 8 else -.9)                                           # la porteuse, sous le bout des planches
    m.barre((0, a - 16 - EP - .4), (16, b - 16 - EP - .4), .95, .95, s, **CORDE)
    if montant:
        y = (a + b) / 2
        m.barre((8, y - 16 - EP), (8, y), .55, .55, (z + s) / 2, flanc=uv(0, 48, 32, 50), dessus=uv(0, 52, 32, 54))
        for q, w, k in ((y, z, 1.45), (y - 16 - EP - .4, s, 1.6)):           # les nœuds
            m.barre((7.0, q), (9.0, q), k, k, w, bouts=(True, True), flanc=uv(32, 48, 38, 52), dessus=uv(32, 52, 38, 56))
    return m


def poteau(z):
    m = Maillage()
    s = z + (.9 if z > 8 else -.9)
    m.barre((8, -.5), (8, 21), 2.2, 2.2, z, bouts=(False, True), flanc=uv(0, 32, 44, 40), dessus=uv(0, 32, 44, 40))
    m.barre((8, 16), (16, 16), .85, .85, z, flanc=uv(0, 48, 16, 52), dessus=uv(0, 52, 16, 56))
    m.barre((8, -EP - .4), (16, -EP - .4), .95, .95, s, flanc=uv(0, 48, 16, 52), dessus=uv(0, 52, 16, 56))
    m.barre((8, .8), (12.5, -EP - .4), .95, .95, s, flanc=uv(0, 48, 10, 52), dessus=uv(0, 52, 10, 56))
    for y, e in ((16, 1.7), (.9, 1.0)):                                      # trois tours de corde autour du poteau
        m.barre((8, y - e), (8, y + e), 2.75, 2.75, z, bouts=(True, True), flanc=uv(40, 48, 46, 56), dessus=uv(40, 48, 46, 56))
    m.barre((8, 18.6), (-7, .6), .7, .7, z, flanc=uv(0, 48, 46, 51), dessus=uv(0, 52, 46, 55))
    m.barre((-9.5, .5), (-5.5, .5), .5, 1.9, z, bouts=(True, True), **BOIS)
    return m


def main():
    faces, textes = {}, {}
    planche()
    cles, vus = [], {"tablier": 0, "corde": 0}
    for n in range(1, 9):
        for p in range(5):
            for casse in (0, 1):
                for tr in (0, 1):
                    nom = "passerelle_tablier_%d_%d%s%s" % (n, p, "_casse" if casse else "", "_traverse" if tr else "")
                    vus["tablier"] = max(vus["tablier"], tablier(2 * n, p, casse, tr).ecrire(nom)); modele(nom, nom, "passerelle", True)
                    cles.append(("niveau=%d,pente=%d,traverse=%s,trouee=%s" % (n, p, ("false", "true")[tr], ("false", "true")[casse]), nom))
    etats("passerelle_tablier", cles)
    cles = []
    for n in range(1, 9):
        for p in range(5):
            for c, z in (("droite", 15.0), ("gauche", 1.0)):
                for mt in (0, 1):
                    nom = "passerelle_corde_%d_%d_%s%s" % (n, p, c, "_montant" if mt else "")
                    vus["corde"] = max(vus["corde"], corde(2 * n, p, z, mt).ecrire(nom)); modele(nom, nom, "passerelle")
                    cles.append(("cote=%s,montant=%s,niveau=%d,pente=%d" % (c, ("false", "true")[mt], n, p), nom))
    etats("passerelle_corde", cles)
    for c, z in (("droite", 13.4), ("gauche", 2.6)):
        faces["poteau"] = poteau(z).ecrire("passerelle_poteau_" + c); modele("passerelle_poteau_" + c, "passerelle_poteau_" + c, "passerelle")
    etats("passerelle_poteau", [("cote=" + c, "passerelle_poteau_" + c) for c in ("droite", "gauche")])
    objet("passerelle_tablier", "passerelle_tablier_4_0_traverse", .6)
    objet("passerelle_corde", "passerelle_corde_4_0_droite_montant", .6)
    objet("passerelle_poteau", "passerelle_poteau_droite", .55, -1.5)
    textes["passerelle_tablier"] = ("Planches de passerelle", "Rope bridge planks", "Доски подвесного моста")
    textes["passerelle_corde"] = ("Cordes de passerelle", "Rope bridge ropes", "Канаты подвесного моста")
    textes["passerelle_poteau"] = ("Poteau d'amarrage de passerelle", "Rope bridge anchor post", "Опорный столб подвесного моста")
    K.TEXTES.clear(); K.TEXTES.update(textes)
    K.OUTILS.clear(); K.OUTILS["axe"] = list(textes)
    K.textes(); K.etiquettes()
    print("[passerelle] faces au plus :", {**vus, **faces})


if __name__ == "__main__":
    main()
