"""Décors de la carte, suite (24/12) : conteneurs maritimes (six couleurs), pompe à essence, barrage routier, bancs, sièges de gare, lit de camp, table et chaise de métal, comptoir de caisse,
générateur, rayonnage de boutique. Même dessin, mêmes couleurs qu'avant, aucun texte."""
import math

import numpy as np

from aides import alea, noir
from base import Objet, mat
from facettes import ObjetF
from tours import tourne

# =============================================================================================== conteneurs maritimes
C_COUL = {"orange": (0.610, 0.132, 0.005), "rouge": (0.290, 0.017, 0.010), "bleu": (0.011, 0.068, 0.250), "vert": (0.021, 0.132, 0.043), "gris": (0.155, 0.180, 0.202), "blanc": (0.650, 0.630, 0.560)}
C_X = {(k, c): 32.0 * (6 * j + i) for j, k in enumerate(("paroi", "porte", "toit")) for i, c in enumerate(C_COUL)}


def conteneurs():
    """Tôle nervurée peinte, rouillée, images qui se répètent sans couture (période d'un bloc) ; porte à nervures couchées et joints ; barres de fermeture."""
    o = ObjetF("conteneurs", (420, 340), 4.0)

    def nervures(A, x0, m, axe, pas, plat, prof, larg=16.0):
        """Profil trapézoïdal répété ; axe : sens des nervures (« y » debout, « x » couchées)."""
        p, f = [], []
        s = []
        for k in range(-2, int(larg / pas) + 3):
            for d, z in ((0.0, 0.0), (plat, 0.0), (pas / 2, -prof), (pas / 2 + plat, -prof)):
                s.append((k * pas + d - plat / 2, z))
        for u, z in s:
            for v in (-6.0, 22.0):
                p.append((x0 + u, v, z) if axe == "y" else (x0 + v, u, z))
        for i in range(len(s) - 1):
            q = (2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)
            f.append(q if axe == "x" else q[::-1])
        return A.forme(p, f, m, axe, biseau=0.10)

    def tout(A):
        for c, coul in C_COUL.items():
            m = mat(A, f"cont_{c}", "conteneur_peint", coul, {"orange": 0.34, "rouge": 0.30, "bleu": 0.34, "vert": 0.24, "gris": 0.34, "blanc": 0.30}[c], graine=len(c) + ord(c[0]) % 7)
            nervures(A, C_X["paroi", c], m, "y", 4.0, 1.30, 1.30)
            nervures(A, C_X["toit", c], m, "x", 4.0, 1.45, 0.60)
            x = C_X["porte", c]
            nervures(A, x, m, "x", 8.0, 2.6, 0.50)
            for u in (-0.55, 15.45):                                                             # joint de caoutchouc entre les battants, montant plat
                A.boite((x + u, -6, -0.3), (x + u + 1.1, 22, 0.22), m, 0.12, 3, "y")
            A.boite((x - 0.16, -6, 0.1), (x + 0.16, 22, 0.34), mat(A, "joint", "uni", (0.022, 0.022, 0.023), 0.7, crasse=0.3), 0.08, 2)
            A.boite((x + 15.84, -6, 0.1), (x + 16.16, 22, 0.34), mat(A, "joint", "uni", (0.022, 0.022, 0.023), 0.7, crasse=0.3), 0.08, 2)
            A.boite((x + 6.0, 4.5, -0.1), (x + 10.0, 7.0, 0.16), mat(A, "plaque_c", "uni", (0.470, 0.455, 0.400), 0.5, crasse=0.6, usure=0.7, usure_c=(0.25, 0.20, 0.16), grain=0.25), 0.10, 3)          # plaque vierge
            A.boite((x + 6.8, 5.5, 0.12), (x + 9.2, 5.95, 0.2), mat(A, "trait_c", "uni", (0.060, 0.058, 0.055), 0.6, crasse=0.3), 0.04, 2)
            for a in (6.4, 9.6):
                for b in (4.9, 6.6):
                    A.tete((x + a, b, 0.16), "south", 0.16, mat(A, "plaque_c", "uni"), 0.1)
    o.D("tole", tout)

    def ombres(A):
        """Barres de fermeture, qui portent leur ombre sur la porte."""
        g = mat(A, "barre_c", "acier", val=0.52, sat=0.5, rouille=0.35, usure=0.9, crasse=0.6)
        for c in C_COUL:
            x = C_X["porte", c]
            for u in (5.0, 11.0):
                A.cylindre((x + u, -6, 1.0), (x + u, 22, 1.0), 0.40, g, 20)
    o.D("barres", ombres)
    X = 32.0 * 19

    def barre(A):
        g = mat(A, "barre_c", "acier", val=0.52, sat=0.5, rouille=0.35, usure=0.9, crasse=0.6)
        A.boite((X, -6, 0), (X + 1.0, 22, 0.8), g, 0.30, 5, "y")
        for v in (1.0, 15.0):
            A.boite((X - 0.4, v - 0.6, 0.2), (X + 1.4, v + 0.6, 1.0), g, 0.16, 3)
            A.tete((X + 0.5, v, 1.0), "south", 0.2, g, 0.12)
        A.boite((X + 6, 7.0, 0), (X + 8.0, 8.0, 0.8), g, 0.22, 4)
        A.cylindre((X + 7.5, 7.5, 0.8), (X + 7.5, 7.5, 0.95), 0.26, g, 16)
    o.D("barre", barre)
    f = lambda x, w=16.0, y0=0.0, y1=16.0, z=0.0: [(x, y1, z), (x, y0, z), (x + w, y0, z), (x + w, y1, z)]
    for (k, c), x in C_X.items():
        o.F(f"{k}_{c}", f(x), avec=("tole",), devant=0.6, sol=False, densite=1.0 if k == "paroi" else 0.75)
    o.F("barre", f(X, 1.0, z=0.8), avec=("barre",), devant=0.4, sol=False)
    o.F("poignee", f(X + 6, 2.0, 7.0, 8.0, 0.8), avec=("barre",), devant=0.4, sol=False)
    o.reglage = {"accent": 0.35}
    return o
