"""
Échelle de raid (24/12) : deux montants de bois mal équarris, barreaux ronds noués à la corde, crochets d'acier en haut, sabots ferrés en bas.
Trois parties rangées côte à côte (x -16, 0, 16) comme dans echelle_modele.py ; même encombrement (z 11 à 14, colliers à 10,75), dos à z 14.
"""
import math

from aides import alea, noir
from base import Objet, mat

DX = {"bas": -16.0, "milieu": 0.0, "haut": 16.0}
BARREAUX = (1.5, 5.5, 9.5, 13.5)


def echelle():
    o = Objet("echelle", cote=256)

    def bois(A, k):
        v, te = ((1.30, (1.0, 0.82, 0.55)), (1.75, (1.0, 0.86, 0.60)), (1.10, (1.0, 0.80, 0.54)))[k % 3]
        return mat(A, f"bois{k % 3}", "bois_brut", val=v, sat=1.0, teinte=te, photo="Wood049", echelle=13.0, crasse=0.75, usure=0.8, coulures=0.10)

    def corde(A):
        return mat(A, "corde", "corde", (0.430, 0.320, 0.180), 0.55)

    def fer(A):
        return mat(A, "fer", "acier", val=0.75, sat=0.5, rouille=0.45, usure=1.0, crasse=0.75, grain=0.5)

    for n, dx in DX.items():
        def detail(A, n=n, dx=dx):
            r = alea("echelle", n)
            for s, x0 in enumerate((1.5, 12.5)):                                               # montants : poutres équarries à la hache
                xm = dx + x0 + 1.0
                A.boite((xm - 0.97, -0.3, 11.05), (xm + 0.97, 16.3, 13.97), bois(A, s + (n == "milieu")), 0.26, 4, "y", bosse=[(3.0, 0.16), (0.9, 0.05)])
                for y in BARREAUX:                                                             # ligature : quatre tours autour du montant et du barreau
                    yc = y + 0.75
                    for k in range(3):
                        q = -0.58 + k * 0.58 + r.uniform(-0.05, 0.05)
                        c, d = 1.06, 1.53
                        ym = 12.5
                        pts = []
                        for i in range(24):
                            t = 2 * math.pi * i / 24
                            a_, b_ = math.cos(t), math.sin(t)
                            pts.append((xm + c * math.copysign(abs(a_) ** 0.45, a_), yc + q + 0.10 * a_, ym + d * math.copysign(abs(b_) ** 0.45, b_)))
                        A.tube(pts, 0.30, corde(A), 12, ferme=True)
                    for sx in (1,):                                                          # croisillon devant
                        A.tube([(xm - 0.85 * sx, yc - 0.72, 10.98), (xm, yc, 10.86), (xm + 0.85 * sx, yc + 0.72, 10.98)], 0.26, corde(A), 12)
                for _ in range(2):                                                             # noeuds du bois, clous
                    A.tete((xm + r.uniform(-0.5, 0.5), r.uniform(3.6, 12.6), 11.05), "north", 0.13, fer(A), 0.06)
            for k, y in enumerate(BARREAUX):                                                   # barreaux ronds, polis au milieu
                A.cylindre((dx + 2.6, y + 0.75, 12.5), (dx + 13.4, y + 0.75, 12.5), 0.74, bois(A, 1), 26, 0.05)
            if n == "haut":                                                                    # crochets : fer plat boulonné, replié par-dessus le mur
                for x0 in (1.5, 12.5):
                    xm = dx + x0 + 1.0
                    A.boite((xm - 0.62, 7.6, 10.80), (xm + 0.62, 12.7, 11.02), fer(A), 0.09, 3, "y")
                    for y in (8.2, 12.1):
                        A.tete((xm, y, 10.80), "north", 0.34, fer(A), 0.16, "six")
            if n == "bas":                                                                     # sabots ferrés
                for x0 in (1.5, 12.5):
                    xm = dx + x0 + 1.0
                    A.boite((xm - 1.06, -0.2, 10.92), (xm + 1.06, 1.05, 14.05), fer(A), 0.12, 3, "x")
        o.D(n, detail)
        k = dict(os=n, avec=(n,), devant=0.45)
        for s, x0 in enumerate((1.5, 12.5)):
            o.P(f"montant_{n}{s}", (dx + x0, 0, 11), (dx + x0 + 2, 16, 14), None, "north south east west" + (" up" if n == "haut" else ""), **k)
        for j, y in enumerate(BARREAUX):
            q = dict(k)
            if n != "bas":
                q["pareil"] = f"barreau_bas{(j + (1 if n == 'haut' else 2)) % 4}"
            o.P(f"barreau_{n}{j}", (dx + 3.5, y, 11.75), (dx + 12.5, y + 1.5, 13.25), None, "north south up down", densite={"down": 0.7, "south": 0.7}, **q)
    o.reglage = {"accent": 0.5}
    return o
