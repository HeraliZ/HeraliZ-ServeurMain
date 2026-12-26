"""Le Ranger (commun) : garde forestier. Grand chapeau à quatre creux, chemise sable à revers, gilet vert sapin à poches, jumelles au cou, foulard ocre."""
import numpy as np

from patrons import *
from tissus import *

SABLE = Rampe("#5b4a30", "#7d6844", "#a08a5e", "#bda677", "#d4c094", "#e8d9b4", base=3)
SAPIN = Rampe("#101c14", "#1c3021", "#2a4530", "#3a5b40", "#527655", "#76976f", base=3)
PANT = Rampe("#1e2016", "#333524", "#494c34", "#5f6345", "#7b7f5b", "#9b9e78", base=3)
OCRE = Rampe("#5e3710", "#8a5519", "#b87724", "#d69a3c", "#ecbf6c", base=2)
FEUTRE = Rampe("#3b2c1b", "#5a452b", "#7b603d", "#987a50", "#b39668", "#cdb48a", base=3)
CUIRM = Rampe("#24140b", "#40250f", "#633c1b", "#87562a", "#aa7540", base=2)
LAITON = Rampe("#5d451a", "#8d6b28", "#c29a3f", "#e6c569", "#f8e6a0", base=2)
NOIR = Rampe("#0f0f10", "#1b1c1e", "#2a2c2f", "#3d4044", "#595d62", base=2)
VERRE = Rampe("#1d3a4c", "#2f6480", "#6fb0c8", "#bfe6ee", base=1)


def chapeau(o):
    o.pour("head")
    px = 1.0 / o.D

    def feutre(t, i=0, k=0):
        fond(t, FEUTRE, grain=0.05)
        if k == 0:
            met(t, (t.y > 30.25) & (t.y < 31.0), CUIRM, 2)                            # ruban de cuir
            met(t, (t.y >= 31.0 - px) & (t.y < 31.0), CUIRM, 4)
            met(t, (t.y >= 31.0) & (t.y < 31.0 + px), FEUTRE, 1)
            if i == 0:                                                               # petit insigne de laiton, sans texte : un sapin
                met(t, (np.abs(t.x) < 0.62) & (np.abs(t.y - 31.15) < 0.80), LAITON, 1)
                met(t, (np.abs(t.x) < 0.50) & (np.abs(t.y - 31.15) < 0.68), LAITON, 3)
                h = 31.70 - t.y
                met(t, (h > 0) & (h < 0.95) & (np.abs(t.x) < np.mod(h, 0.42) * 0.55 + h * 0.22), SAPIN, 1)
        if k in (1, 2) and i % 3 == 0:                                               # les quatre creux du feutre, pincés au milieu de chaque côté
            m = np.minimum(np.abs(t.x), np.abs(t.z))
            t.im[m < 0.75, :3] *= 0.80
            met(t, m < px, FEUTRE, 1)
        elif k in (1, 2):
            t.im[..., :3] *= 1.05
    C = [rond12(4.50, 2.5, 4.28, 30.2), rond12(4.40, 2.0, 4.20, 32.3), rond12(2.55, 0.55, 3.30, 33.75), rond12(0.75, 0.40, 1.55, 34.95)]
    o.tube(C, feutre, "head", haut=lambda t: fond(t, FEUTRE, -1))
    A, B = rond12(4.46, 2.5, 4.26, 30.25), rond12(7.1, 3.9, 5.55, 29.95)
    E = B - (0, 0.28, 0)
    for i in range(12):
        j = (i + 1) % 12

        def bord(t):
            fond(t, FEUTRE, grain=0.05)
            tirets(t, t.v == t.h - 3, FEUTRE, 5)
            met(t, t.v >= t.h - 1, FEUTRE, 4)
            met(t, t.v < 2, FEUTRE, 1)
        facette(o, "head", [A[j], B[j], B[i], A[i]], bord)
        facette(o, "head", [B[j], E[j], E[i], B[i]], lambda t: t.aplat(FEUTRE, i=-1))
        facette(o, "head", [E[j], A[j] - (0, 0.35, 0), A[i] - (0, 0.35, 0), E[i]], lambda t: t.aplat(FEUTRE, i=-2))


def foulard(o):
    """Noué au cou, visage libre."""
    o.pour("face")
    px = 1.0 / o.D

    def tissu(t, i=0, k=0):
        fond(t, OCRE, grain=0.05)
        pli(t, OCRE, [(0.6, 24.4, 4.4, 23.7, 0.3), (4.6, 23.6, 8.2, 24.5, 0.3), (9, 24.4, 17, 23.9, 0.4), (17.5, 23.8, 25.5, 24.4, 0.4), (26, 24.2, 34, 23.8, 0.4)])
        met(t, t.y > 24.75 - px, OCRE, 3)
    o.tube([octo(-4.3, 4.3, -4.3, 4.3, 22.95, (1.2,) * 4), octo(-4.62, 4.62, -4.62, 4.62, 23.9, (1.0,) * 4), octo(-4.28, 4.28, -4.28, 4.28, 24.75, (0.6,) * 4)], tissu, "head", haut=lambda t: t.aplat(OCRE, i=-1), doux=True)
    o.pose((-0.75, 22.95, -5.25), (0.75, 24.05, -4.4), lambda t, k: (t.aplat(CUIRM, i=0 if k != "haut" else 1), met(t, (t.v < 1) | (t.v >= t.h - 1), CUIRM, 1)), "devant droite gauche haut bas", "head")

    def pans(t):
        fond(t, OCRE, grain=0.05)
        x, d = np.abs(t.x), 22.95 - t.y
        met(t, x > 0.42 + d * 0.62, OCRE, 1)
        t.im[~((x < 0.55 + d * 0.62) & (x > d * 0.16 - 0.1) & (d < 2.1 - x * 0.35))] = 0
    facette(o, "head", [(1.9, 22.95, -4.85), (1.9, 20.8, -4.95), (-1.9, 20.8, -4.95), (-1.9, 22.95, -4.85)], pans)

    def triangle(t):
        fond(t, OCRE, grain=0.05)
        c = np.abs(t.x) - (t.y - 20.9) * 1.35
        met(t, c > -0.35, OCRE, 0)
        met(t, (c > -0.6) & (c < -0.35), OCRE, 4)
        t.im[c > 0] = 0
    facette(o, "head", [(-4.0, 23.9, 4.66), (-4.0, 20.9, 4.75), (4.0, 20.9, 4.75), (4.0, 23.9, 4.66)], triangle)


def chemise(o):
    o.pour("chest")
    px = 1.0 / o.D

    def corps(t, i, k):
        fond(t, SABLE)
        pli(t, SABLE, PLIS_TORSE)
        if i == 0:
            met(t, np.abs(t.x + 0.45) < px / 2, SABLE, 1)
            for y in np.arange(12.2, 24, 1.9):
                met(t, (np.abs(t.x) < px) & (np.abs(t.y - y) < px), CUIRM, 3)
                met(t, (np.abs(t.x) < px) & (t.y < y - px) & (t.y > y - 2 * px), SABLE, 1)
            for s in (-1, 1):
                m = cadre(t, *sorted((s * 1.3, s * 3.7)), 17.6, 20.6, SABLE, 0, "x", SABLE)
                f = m & (t.y > 19.5)
                met(t, f, SABLE, 2)
                met(t, f & (t.y < 19.5 + px), SABLE, 1)
        if i == 4:
            met(t, ligne_y(t, 21.4), SABLE, 1)
            tirets(t, ligne_y(t, 21.15), SABLE, 5)
        met(t, t.y < 10.95, SABLE, 1)
    torse(o, corps, lambda t: fond(t, SABLE, 1))

    def col(t, i, k):
        fond(t, SABLE, 1)
        met(t, t.v >= t.h - 1, SABLE, 1)
        tirets(t, t.v == t.h - 3, SABLE, 5)
        if i == 0:
            t.im[np.abs(t.x) < (t.y - 22.3) * 0.75] = 0
    o.tube([octo(-4.2, 4.2, -2.95, 3.0, 22.6, (0.8,) * 4), octo(-3.75, 3.75, -2.8, 2.85, 24.35, (0.8,) * 4)], col, "body")

    def manche(t, i, k):
        fond(t, SABLE)
        pli(t, SABLE, PLIS_BRAS)
        if i == 2 and k in (1, 2):                                                        # écusson d'épaule : sapin clair sur fond vert
            met(t, (np.abs(t.z) < 1.0) & (t.y > 20.3) & (t.y < 22.4), LAITON, 1)
            met(t, (np.abs(t.z) < 0.85) & (t.y > 20.45) & (t.y < 22.25), SAPIN, 3)
            h = 22.05 - t.y
            met(t, (h > 0) & (h < 1.25) & (np.abs(t.z) < np.mod(h, 0.45) * 0.6 + h * 0.26), CREME, 2)
            met(t, (np.abs(t.z) < px) & (h >= 1.25) & (h < 1.5), CREME, 1)

    def revers(t, i, k):
        fond(t, SABLE, 1)
        met(t, t.v < 1, SABLE, 5)
        met(t, t.v >= t.h - 1, SABLE, 1)
        met(t, t.v == t.h // 2, SABLE, 2)
    manches_revers(o, manche, revers, lambda t: fond(t, SABLE, 1))


def gilet(o):
    o.pour("vest")
    px = 1.0 / o.D

    def tissu(t, i, k):
        fond(t, SAPIN)
        trame(t)
        ouvert = 0.75 + np.clip(t.y - 19.5, 0, 9) * 0.55
        losange = ((t.u + t.v) % 9 == 0) | ((t.u - t.v) % 9 == 0)
        cuir = (t.y > 20.2) & (np.abs(t.x) > ouvert) if i in (0, 1, 7) else (t.y > 19.6) & (i in (3, 4, 5))      # empiècements de cuir matelassé
        met(t, cuir, CUIRM, 2)
        met(t, cuir & losange, CUIRM, 1)
        met(t, ligne_y(t, 20.2 if i in (0, 1, 7) else 19.6) & (i not in (2, 6)), SAPIN, 0)
        if i == 4:                                                                   # carnier dans le dos
            m = cadre(t, -3.6, 3.6, 13.0, 17.6, SAPIN, 0, "x", SAPIN)
            met(t, m & (t.y > 16.6), SAPIN, 2)
            met(t, m & (t.y > 16.6) & (t.y < 16.6 + px), SAPIN, 0)
            for x in (-2.4, 0, 2.4):
                met(t, (np.abs(t.x - x) < px) & (np.abs(t.y - 16.95) < px), LAITON, 3)
        met(t, t.y < 12.3 + 2 * px, SAPIN, 2)
        tirets(t, ligne_y(t, 12.85), SAPIN, 5)
        if i == 0:                                                                   # ouvert devant : on voit la chemise
            met(t, (np.abs(t.x) > ouvert) & (np.abs(t.x) < ouvert + 2 * px), SAPIN, 4)
            t.im[np.abs(t.x) < ouvert] = 0
    o.tube([octo(-4.92, 4.92, -3.22, 3.22, 12.3, (0.8,) * 4), octo(-4.90, 4.90, -3.20, 3.20, 22.6, (0.8,) * 4), octo(-4.2, 4.2, -2.98, 2.98, 24.15, (0.8,) * 4)], tissu, "body", bas=lambda t: t.aplat(SAPIN, i=-3))
    for s in (1, -1):                                                                # poches à rabat
        for y0, y1, p in ((12.95, 16.0, 0.75), (17.0, 19.0, 0.45)):
            def poche(t, k, s=s, y0=y0, y1=y1):
                fond(t, SAPIN, 0 if k != "haut" else 1)
                if k == "devant":
                    met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), SAPIN, 2)
                    yr = y1 - (y1 - y0) * 0.34
                    met(t, t.y > yr, SAPIN, 2)
                    met(t, t.v < 1, SAPIN, 4)
                    met(t, (t.y > yr) & (t.y < yr + px), SAPIN, 0)
                    met(t, (np.abs(t.x - s * 2.85) < px) & (np.abs(t.y - yr - 0.35) < px), LAITON, 3)
                if k == "bas":
                    t.aplat(SAPIN, i=-2)
            o.pose((s * 1.65, y0, -3.22 - p), (s * 4.05, y1, -3.2), poche)

    def tube_(t, k):                                                                 # jumelles
        t.aplat(NOIR, i=1 if k == "haut" else 0)
        if k == "devant":
            met(t, t.v < 1, NOIR, 4)
            met(t, (t.y > 17.75) & (t.y < 18.0), LAITON, 1)
            met(t, t.u < 1, NOIR, 3)
        if k == "bas":
            t.aplat(NOIR, i=-1)
            c = np.hypot(t.u + 0.5 - t.w / 2, t.v + 0.5 - t.h / 2) / t.D
            met(t, c < 0.46, VERRE, 1)
            met(t, (c < 0.30) & (t.u < t.w / 2), VERRE, 2)
    for s in (1, -1):
        o.pose((s * 0.18, 16.75, -4.45), (s * 1.38, 19.15, -3.35), tube_)
    o.pose((-0.4, 17.4, -4.2), (0.4, 18.5, -3.4), lambda t, k: t.aplat(NOIR, i=1), "devant haut")
    deux(o, "body", [(3.05, 24.1, -3.34), (0.95, 19.0, -3.62), (0.60, 19.0, -3.62), (2.65, 24.1, -3.34)], lambda t: (t.aplat(CUIRM, i=0), met(t, t.u < 1, CUIRM, 3)))


def bas(o):
    px = 1.0 / o.D
    o.pour("legs")
    ceinture(o, CUIRM, LAITON, PANT)

    def jambe(t, i, k):
        fond(t, PANT)
        trame(t)
        pli(t, PANT, PLIS_JAMBE)
        if i == 0:
            met(t, (np.abs((t.x - 3.6) - (t.y - 10.6) * 0.45) < px / 1.6) & (t.y > 10.6), PANT, 1)
        if i == 4:
            cadre(t, 0.9, 3.3, 9.2, 11.4, PANT, 0, "x", PANT)
        if i == 2:
            met(t, np.abs(t.z) < px / 2, PANT, 1)
            tirets(t, np.abs(t.z - 0.25) < px / 2, PANT, 5, axe="v")
        ecart(t, i, PANT)
    jambes(o, jambe)

    def poche(t, k):
        fond(t, PANT, 0 if k != "haut" else 1)
        if k == "droite":
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), PANT, 1)
            met(t, t.y > 9.5, PANT, 2)
            met(t, (t.y > 9.5) & (t.y < 9.5 + px), PANT, 1)
            met(t, (np.abs(t.z) < px) & (np.abs(t.y - 9.8) < px), LAITON, 3)
    poche_jambe(o, poche, ep=0.35)
    o.pour("knees")

    def cuir(t, cx, cy):
        t.aplat(CUIRM, i=1)
        met(t, t.y > cy + 1.50 - px * 1.5, CUIRM, 4)
        d = np.maximum(np.abs(t.x - cx) / 1.0, np.abs(t.y - cy) / 1.15)
        met(t, (d > 0.80) & (d < 0.80 + px) & ((t.u + t.v) % 3 < 2), CUIRM, 4)
        met(t, np.hypot(t.x - cx - 0.3, t.y - cy + 0.2) < 0.28, CUIRM, 2)
    genouillere(o, cuir, CUIRM, CUIRM, LAITON)
    o.pour("feet")

    def cuirb(t, i, k):
        t.aplat(CUIRM, i=0)
        n = alea(np.floor(t.s * t.D / 2).astype(int), np.floor(t.y * t.D / 2).astype(int), 17)
        t.im[n > 0.86, :3] *= 1.07
        lacets(t, i, k, CUIRM, OCRE)
        if k == 0:
            met(t, t.v < 1, CUIRM, 1)
        if k == 2 and i != 0:
            tirets(t, ligne_y(t, 3.3), CUIRM, 4)
            met(t, ligne_y(t, 4.0), CUIRM, 1)
        ecart(t, i, CUIRM)

    def chaussette(t, i, k):
        t.aplat(CREME, i=-1)
        met(t, np.floor(t.s * t.D + 1e-6).astype(int) % 3 == 0, CREME, 0)
        met(t, (t.y > 4.95) & (t.y < 5.2), SAPIN, 3)
        ecart(t, i, CUIRM)
    bottes(o, semelle_std(NOIR), cuirb, haut=4.6, col=chaussette)


def tenue(D=8):
    o = Tenue(D)
    for f in (chapeau, foulard, chemise, gilet):
        f(o)
        o._note()
    o.pour("hands")
    gants(o, CUIRM, lambda t: tirets(t, ligne_y(t, 13.3), CUIRM, 4))
    o._note()
    bas(o)
    o._note()
    return o
