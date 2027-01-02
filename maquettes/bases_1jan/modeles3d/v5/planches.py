"""Planches de la version 5 : python planches.py maison|sejour|caravane sortie(.jpg : une planche) [largeur] [rayons] [vues]"""
import sys
import time

import numpy as np
from PIL import Image

import dehors as D
import caravane
import maison
from forme import Modele
from lumiere import Scene
from peindre import toutes

CIEL_L = ((.44, .68, 1.34), (.86, .98, 1.26), (.30, .28, .24))
SOLEIL_L = (4.3, 3.5, 2.35)


NUAGES = [(-38, 7, 20, 15), (-8, 13, 13, 9), (22, 5, 22, 17), (52, 9, 16, 12), (-75, 8, 18, 13), (95, 6, 22, 14), (150, 8, 24, 14), (205, 7, 22, 15)]


def monter(quoi):
    im = toutes()
    D.peaux(im)
    m = Modele({n: v[1] for n, v in im.items()})
    lampes = []
    if quoi == "maison":
        maison.tout(m)
        n = len(m.q)
        lampes = maison.LAMPES
        D.terrain(m)
        D.table_plan(m, 14.9, 22.7, 3)
        D.joueur(m, 12.25, .05, 22.7, 104, 4, (-38, -30), (0, 14))
    else:
        caravane.tout(m)
        n = len(m.q)
        lampes = caravane.LAMPES
        D.terrain_caravane(m)
        D.joueur(m, 9.9, .05, 12.6, 188, 16, (-20, 14), (10, 0))
    return m, im, lampes, n


def rendre(quoi, vues, L=1600, rayons=144, ss=3, gains=(.30, 1.7)):
    t0 = time.time()
    m, im, lampes, n = monter(quoi)
    q = [(*k[:6], k[6] * (gains[1] if k[7] == "dedans" else gains[0]), *k[7:]) for k in m.q]
    s = Scene(q, im)
    print(quoi, "scene:", len(q), "points de lumière:", s.n, round(time.time() - t0, 1), flush=True)
    s.cuire(D.SOLEIL, SOLEIL_L, CIEL_L, lampes, rayons)
    m.q = m.q[:n]
    lum = int((s.S.lw * s.S.lh)[np.unique(s.S.lot[:n][s.visible[:n]])].sum())
    print("faces du bâtiment :", n, "; visibles, images coupées comprises :", m.compte(garde=s.visible), "dont dedans", m.compte("dedans", s.visible), "; lumière :", lum, "points")
    print("cuisson", round(time.time() - t0, 1), flush=True)
    c = D.ciel(NUAGES)
    return [s.image(o, v, L, h, ch, ss, c) for o, v, h, ch in vues]


VUES = {"maison": [((15.2, 2.75, 27.3), (12.55, 3.1, 12), 900, 58), ((30.0, 4.2, 25.5), (15.0, 2.9, 9), 900, 52)],
        "sejour": [((11.7, 2.5, 8.25), (20.2, 1.4, 7.0), 900, 62), ((22.9, 2.6, 4.9), (13.6, 1.35, 9.3), 900, 64)],
        "caravane": [((17.6, 3.3, 16.4), (9.9, 2.15, 5), 900, 52), ((17.0, 2.5, 3.2), (4.5, 1.45, 3.0), 900, 62)]}

if __name__ == "__main__":
    quoi, sortie = sys.argv[1:3]
    L, r = int(sys.argv[3]) if len(sys.argv) > 3 else 1600, int(sys.argv[4]) if len(sys.argv) > 4 else 144
    i = [int(k) for k in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
    V = [(o, v, h * L // 1600, c) for o, v, h, c in VUES[quoi]]
    I = (rendre("maison" if quoi == "sejour" else quoi, [V[j] for j in i] if i else V, L, r, 3 if L > 1000 else 2))
    if sortie.endswith(".jpg"):                                          # une planche : les vues l'une sous l'autre
        P = Image.new("RGB", (L, sum(k.height for k in I) + 12 * (len(I) - 1)), "#f4f1ea")
        y = 0
        for k in I:
            P.paste(k, (0, y))
            y += k.height + 12
        P.save(sortie, quality=91)
    else:
        for k, im in enumerate(I):
            im.save(f"{sortie}_{k}.png")
