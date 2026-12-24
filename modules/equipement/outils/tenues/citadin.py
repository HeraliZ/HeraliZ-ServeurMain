"""Le Citadin (commun) : ce qu'on porte pour sortir de la ville. Bonnet de laine, foulard marine, doudoune bleue sans manches réparée au ruban adhésif,
blouson brun, jean rapiécé, genouillères de skate, chaussures de chantier fauves."""
import numpy as np
from pix import Rampe, alea, hexa
from tissus import *
from ours import ecart, genouillere

GRIS = Rampe("#1f2124", "#2f3236", "#42464b", "#555a60", "#6c7279", "#878e95", base=3)
MOUT = Rampe("#6b4712", "#99691b", "#c98f2a", "#e3b04a", "#f2cd78", base=2)
MARINE = Rampe("#0d1322", "#161f36", "#212d4c", "#2f3e63", "#43547d", base=2)
BLEU = Rampe("#14233a", "#1f3757", "#2b4d77", "#386395", "#547fb0", "#80a3cb", base=3)
BRUN = Rampe("#2a1b11", "#422b1b", "#5e3f28", "#795436", "#956d49", "#b68d63", base=3)
JEAN = Rampe("#1c2b42", "#2a4062", "#3a5682", "#4c6c9c", "#6786b4", "#8ba5cb", base=3)
FIL = Rampe("#8a5a24", "#b87c35", "#d79d52", base=1)
RUBAN = Rampe("#5e6468", "#868d91", "#abb2b5", "#cdd3d5", base=2)
CARREAU = Rampe("#4f1613", "#7d2621", "#a83a31", "#c65a4c", base=2)
MIEL = Rampe("#48301a", "#6d4c29", "#92693a", "#b18a52", "#ceab72", base=2)
NOIR = Rampe("#0f0f10", "#1b1c1e", "#2a2c2f", "#3d4044", "#595d62", base=2)
LAINE = Rampe("#4b4234", "#6b5f4c", "#8d7f67", "#aa9c82", base=2)


def bonnet(o):
    o.pour("head")
    px = 1.0 / o.D
    r = lambda a, c, y, dz=0.0: octo(-a, a, -a + dz, a + dz, y, (c,) * 4)

    def cotes(t, sombre=0):
        c = np.floor(t.s * t.D + 1e-6).astype(int) % 3
        t.aplat(GRIS, i=-sombre)
        met(t, c == 0, GRIS, 2 - sombre)

    def calotte(t, i, k):
        cotes(t)
        met(t, (t.y > 32.0) & (t.y < 32.75), MOUT, 2)                                # deux rangs moutarde
        met(t, (t.y > 32.0) & (t.y < 32.75) & (np.floor(t.s * t.D + 1e-6).astype(int) % 3 == 0), MOUT, 1)

    def revers(t, i, k):
        cotes(t)
        met(t, t.v < 1, GRIS, 5)
        met(t, t.v >= t.h - 1, GRIS, 0)
        if i == 0:                                                                   # petite étiquette cousue, sans texte
            m = (np.abs(t.x + 1.6) < 0.62) & (np.abs(t.y - 30.6) < 0.40)
            met(t, m, MIEL, 2)
            met(t, m & ((np.abs(t.x + 1.6) > 0.62 - px) | (np.abs(t.y - 30.6) > 0.40 - px)), MIEL, 0)
    o.tube([r(4.40, 0.6, 31.0), r(4.42, 0.7, 32.1, 0.1), r(3.95, 1.2, 33.25, 0.45), r(2.5, 0.9, 34.0, 0.8)], calotte, "head", haut=lambda t: cotes(t), doux=False)
    o.tube([r(4.50, 0.8, 29.75), r(4.74, 0.95, 30.6), r(4.64, 0.9, 31.55)], revers, "head", haut=lambda t: cotes(t, 1))


def foulard(o):
    o.pour("face")
    px = 1.0 / o.D

    def motif(t):
        """Bandana : semis de petites fleurs claires, une ligne sur deux décalée."""
        t.aplat(MARINE)
        u, v = np.floor(t.s * t.D + 1e-6).astype(int), np.floor(t.y * t.D + 1e-6).astype(int)
        l = v // 7
        a, b = (u + 5 * (l % 2)) % 10, v % 7
        met(t, ((np.abs(a - 4) + np.abs(b - 3)) == 1), CREME, 2)
        met(t, (a == 9) & (b == 0), CREME, 0)

    def bande_(t, i, k):
        motif(t)
        pl = [(0.5, 25.0, 8.2, 25.1, 0.5), (1.0, 26.1, 7.7, 26.1, 0.3)] if i == 0 else [(8.4, 25.6, 17, 25.0, 0.3), (8.8, 26.6, 16.5, 26.0, 0.25), (17.4, 25.5, 25.0, 25.5, 0.3), (25.6, 25.0, 33.5, 25.5, 0.3)]
        pli(t, MARINE, pl)
        if k == 1:
            met(t, t.v < 1, MARINE, 4)
        if i in (3, 4, 5) and k == 0:
            pass
    o.tube([octo(-4.44, 4.44, -4.44, 4.55, 23.95, (0.7,) * 4), octo(-4.36, 4.36, -4.42, 4.36, 25.5, (0.5,) * 4), octo(-4.18, 4.18, -4.20, 4.18, 27.0, (0.25,) * 4)], bande_, "head")

    def pointe(t):
        t.s = t.x + 20
        motif(t)
        pli(t, MARINE, [(17.6, 24.0, 22.4, 24.0, 0.8)])
        c = np.abs(t.x) - (t.y - 21.9) * 1.62                                         # triangle
        met(t, (c > -0.30) & (c <= -0.12), CREME, 1)
        t.im[c > 0] = 0
    o.face([(4.1, 24.5, -4.45), (4.1, 21.9, -4.62), (-4.1, 21.9, -4.62), (-4.1, 24.5, -4.45)], pointe, "head")

    def noeud(t, k):
        t.s = t.x + t.y
        t.aplat(MARINE, i=0 if k != "haut" else 1)
        if k == "arriere":
            met(t, (np.abs(t.x) < 0.45) & (t.v % 3 == 1), MARINE, 1)
            met(t, (t.u < 1) | (t.v >= t.h - 1), MARINE, 0)
    o.pose((-0.85, 25.0, 4.3), (0.85, 26.4, 5.05), noeud, "arriere droite gauche haut bas", "head")

    def pan(t):
        t.s = t.x + 20
        motif(t)
        c = np.abs(np.abs(t.x) - 0.75) > 0.65 - (25.1 - t.y) * 0.05
        t.im[c | ((25.1 - t.y) > 1.85 - np.abs(np.abs(t.x) - 0.6) * 0.8)] = 0
    o.face([(-1.5, 25.1, 4.95), (-1.5, 23.1, 5.05), (1.5, 23.1, 5.05), (1.5, 25.1, 4.95)], pan, "head")


def blouson(o):
    o.pour("chest")
    px = 1.0 / o.D

    def torse(t, i, k):
        fond(t, BRUN)
        pli(t, BRUN, [(1.0, 13.0, 4.6, 12.3, 0.3), (4.8, 12.2, 8.6, 13.0, 0.3), (13, 12.9, 17, 12.3, 0.3), (17.4, 13.2, 21.0, 12.4, 0.3), (1.0, 20.0, 3.0, 21.2, 0.2), (5.6, 21.2, 7.6, 20.0, 0.2)])
        if i == 0:
            met(t, np.abs(t.x) < px, RUBAN, 1)                                        # glissière
            met(t, (np.abs(t.x) < px) & (t.v % 2 == 0), RUBAN, 0)
            met(t, (np.abs(np.abs(t.x) - 0.3) < px / 2), BRUN, 1)
        c = np.floor(t.s * t.D + 1e-6).astype(int) % 3                               # bord côtelé
        m = t.y < 11.75
        met(t, m, BRUN, 2)
        met(t, m & (c == 0), BRUN, 1)
        met(t, ligne_y(t, 11.75), BRUN, 4)
    o.tube([octo(-4.55, 4.55, -2.62, 2.62, y, (0.7,) * 4) for y in (10.7, 24.05)], torse, "body", haut=lambda t: fond(t, BRUN), bas=lambda t: t.aplat(BRUN, i=-2))

    def capuche(t, i, k):                                                             # capuche rabattue dans la nuque
        fond(t, GRIS, 0)
        pli(t, GRIS, [(9, 23.6, 14, 24.2, 0.4), (14.5, 24.2, 20, 23.6, 0.4), (10, 22.6, 19, 22.6, 0.6)])
        if k == 1:
            met(t, t.v < 2, GRIS, 4)
            tirets(t, t.v == 3, GRIS, 1)
        if i == 0:
            for x in (-1.1, 1.1):                                                    # cordons
                met(t, (np.abs(t.x - x) < px), CREME, 2)
    o.tube([octo(-3.9, 3.9, -2.95, 3.5, 22.2, (0.9, 0.9, 1.4, 1.4)), octo(-4.3, 4.3, -3.15, 4.15, 23.6, (0.9, 0.9, 1.5, 1.5)), octo(-4.1, 4.1, -3.05, 3.9, 24.75, (0.9, 0.9, 1.5, 1.5))], capuche, "body", haut=lambda t: fond(t, GRIS, -1), doux=True)
    a = len(o.f)
    M = [octo(3.92, 8.20, -2.20, 2.20, 13.25, (0, 0.3, 0.3, 0)), octo(3.88, 8.24, -2.24, 2.24, 14.1, (0, 0.3, 0.3, 0)), octo(3.82, 8.42, -2.40, 2.40, 14.9, (0, 0.6, 0.6, 0)), octo(3.80, 8.44, -2.42, 2.42, 18.4, (0, 0.6, 0.6, 0)),
         octo(3.85, 8.38, -2.38, 2.38, 22.7, (0, 0.55, 0.55, 0)), octo(3.90, 8.14, -2.16, 2.16, 24.06, (0, 0.25, 0.25, 0)), octo(3.95, 7.10, -1.75, 1.75, 24.60, (0, 0.5, 0.5, 0))]

    def manche(t, i, k):
        fond(t, BRUN)
        if k == 0:                                                                   # poignet côtelé
            c = np.floor(t.s * t.D + 1e-6).astype(int) % 3
            t.aplat(BRUN, i=-1)
            met(t, c == 0, BRUN, 1)
            met(t, t.v >= t.h - 1, BRUN, 0)
            return
        pli(t, BRUN, [(4.6, 19.2, 8.6, 18.2, 0.45), (5.4, 17.3, 9.4, 18.0, 0.40), (0.4, 18.8, 3.6, 18.0, 0.35), (0.6, 16.6, 3.4, 17.2, 0.3), (10.2, 18.9, 13.2, 18.1, 0.35), (4.9, 22.2, 8.8, 22.6, 0.4), (1.0, 16.0, 4.0, 15.6, 0.2), (5.6, 15.9, 8.8, 15.5, 0.25)])
        if k >= 4:
            tirets(t, ligne_y(t, 23.6), BRUN, 4)
        if i == 4 and k == 2:
            cadre(t, 4.85, 7.25, 15.6, 18.0, MIEL, 0, "x", BRUN)                      # coudière de cuir
            tirets(t, ligne_y(t, 17.7) & (np.abs(t.x - 6.05) < 0.95), MIEL, 4)
            tirets(t, ligne_y(t, 15.9) & (np.abs(t.x - 6.05) < 0.95), MIEL, 4)
    o.tube(M, manche, "right_arm", haut=lambda t: fond(t, BRUN), bas=lambda t: t.aplat(BRUN, i=-3))
    o.double(a)


def doudoune(o):
    o.pour("vest")
    px = 1.0 / o.D
    B = 1.62                                                                         # hauteur d'un boudin
    y0, y1 = 12.35, 22.07

    def matelas(t, i, k):
        a = alea(np.floor(t.s * t.D / 3).astype(int), np.floor(t.y * t.D / 2).astype(int), 7)
        c = np.floor(np.mod(t.y - y0, B) * t.D + 1e-6).astype(int)                    # 0 : couture ; puis de l'ombre à la lumière
        n = int(round(B * t.D))
        t.aplat(BLEU)
        met(t, c == 0, BLEU, 0)
        met(t, (c > 0) & (c <= 3), BLEU, 2)
        met(t, (c >= n - 4) & (c < n - 1), BLEU, 4)
        met(t, (c == n - 5) & (a > 0.55), BLEU, 4)
        met(t, (c == 4) & (a > 0.55), BLEU, 2)
        met(t, (c == 1) & (a > 0.72), BLEU, 0)                                       # fronces de la couture
        met(t, (c == n - 1) & (a > 0.72), BLEU, 1)
        if i == 0:                                                                   # glissière d'acier, ouverte en haut
            m = np.abs(t.x) < 0.38
            met(t, m, BLEU, 1)
            met(t, np.abs(t.x) < px, RUBAN, 2)
            met(t, (np.abs(t.x) < px) & (np.floor(t.y * t.D).astype(int) % 2 == 0), RUBAN, 0)
            for s in (-1, 1):                                                        # poches en biais
                d = (t.y - 14.2) - (s * t.x - 2.0) * -0.9
                m = (np.abs(d) < 0.16) & (s * t.x > 1.7) & (s * t.x < 3.5)
                met(t, m, BLEU, 0)
                met(t, (d >= 0.16) & (d < 0.16 + px) & (s * t.x > 1.7) & (s * t.x < 3.5), BLEU, 5)
            m = cadre(t, 1.65, 3.05, 19.35, 20.75, MARINE, 1, "x", BLEU)              # écusson cousu, sans texte : deux chevrons
            for y in (19.75, 20.15):
                met(t, m & (np.abs((t.y - y) + np.abs(t.x - 2.35) * 0.75 - 0.32) < 0.10) & (np.abs(t.x - 2.35) < 0.48), CREME, 1)
        if i in (0, 7):                                                              # ruban adhésif argenté sur un accroc, à gauche
            d = (t.y - 17.1) - (t.x + 3.0) * 0.28
            m = (np.abs(d) < 0.46) & (t.x < -1.55) & (t.x > -4.45)
            met(t, m, RUBAN, 2)
            met(t, m & (d > 0.46 - px * 1.2), RUBAN, 3)
            met(t, m & (d < -0.46 + px * 1.2), RUBAN, 0)
            met(t, m & (np.floor(t.x * t.D).astype(int) % 7 == 0) & (np.abs(d) < 0.3), RUBAN, 1)
        if i == 4:                                                                   # dos : deux bandes de ruban en croix, un accroc
            for sg in (1, -1):
                d = (t.y - 17.6) - sg * (t.x + 1.5) * 0.9
                l = np.abs(t.x + 1.5) < 1.15
                m = (np.abs(d) < 0.55) & l
                met(t, m, RUBAN, 2)
                met(t, m & (d > 0.55 - px * 1.5), RUBAN, 3)
                met(t, m & (d < -0.55 + px * 1.5), RUBAN, 0)
    A = [octo(-4.92, 4.92, -3.30, 3.30, 12.35, (0.9,) * 4), octo(-5.0, 5.0, -3.44, 3.44, 14.0, (1.0,) * 4), octo(-4.96, 4.96, -3.40, 3.40, 22.07, (1.0,) * 4), octo(-4.15, 4.15, -2.95, 2.95, 23.4, (0.9,) * 4)]
    o.tube(A, matelas, "body", haut=lambda t: t.aplat(BLEU, i=-1), bas=lambda t: t.aplat(BLEU, i=-3))


def mitaines(o):
    o.pour("hands")
    px = 1.0 / o.D
    a = len(o.f)

    def f(t, i, k):
        c = np.floor(t.s * t.D + 1e-6).astype(int) % 4
        t.aplat(LAINE)
        met(t, c == 0, LAINE, 0)
        met(t, c == 2, LAINE, 3)
        met(t, (t.y > 12.75) & (t.y < 13.0), MOUT, 1)
        met(t, t.v >= t.h - 1, LAINE, 0)
    o.tube([octo(3.88, 8.12, -2.12, 2.12, y, (0,) * 4) for y in (12.45, 13.6)], f, "right_arm", sans=(1, 3, 5, 7))
    o.double(a)


def jean(o):
    o.pour("legs")
    px = 1.0 / o.D

    def ceinture(t, i, k):
        t.aplat(MIEL, i=-1)
        met(t, t.v < 1, MIEL, 3)
        met(t, t.v >= t.h - 1, MIEL, 0)
        if i in (0, 4):
            met(t, np.abs(np.abs(t.x) - 2.9) < 0.22, JEAN, 2)
        if i == 0:
            q = np.abs(t.x) < 0.70
            met(t, q, FER, 3)
            met(t, (np.abs(t.x) < 0.42) & (t.v > 0) & (t.v < t.h - 1), MIEL, 0)
    o.tube([octo(-4.66, 4.66, -2.74, 2.74, y, (0.75,) * 4) for y in (10.95, 11.85)], ceinture, "body", bas=lambda t: t.aplat(JEAN, i=-2))
    J = [octo(-0.13, 4.22, -2.26, 2.26, 4.4, (0, 0.5, 0.5, 0)), octo(-0.13, 4.36, -2.40, 2.40, 7.4, (0, 0.6, 0.6, 0)), octo(-0.13, 4.38, -2.42, 2.42, 12.2, (0, 0.6, 0.6, 0))]

    def jambe(gauche):
        def f(t, i, k):
            fond(t, JEAN, grain=0.05)
            t.im[(np.floor(t.s * t.D).astype(int) + np.floor(t.y * t.D).astype(int)) % 3 == 0, :3] *= 0.955    # sergé
            if i == 0:                                                               # cuisse et genou délavés
                d = np.hypot((t.x - 2.2) / 1.35, (t.y - 9.0) / 2.2)
                met(t, (d < 1) & ((np.floor(t.x * t.D).astype(int) + np.floor(t.y * t.D).astype(int)) % 2 == 0), JEAN, 4)
            pli(t, JEAN, [(0.4, 11.0, 3.4, 11.5, 0.25), (0.5, 5.4, 3.9, 5.0, 0.35), (4.6, 5.6, 8.0, 5.1, 0.35), (9.4, 6.0, 12.6, 5.4, 0.35), (9.8, 8.3, 12.2, 7.7, 0.25)])
            if i == 0:
                tirets(t, (np.abs((t.x - 3.3) - (t.y - 10.4) * 0.55) < px / 1.5) & (t.y > 10.4), FIL, 1, axe="v")
            if i == 2:
                tirets(t, np.abs(t.z) < px / 2, FIL, 1, axe="v")
                met(t, np.abs(t.z - px) < px / 2, JEAN, 1)
            if i == 4:
                cadre(t, 0.9, 3.3, 8.9, 11.2, JEAN, 0, "x", JEAN)
                for y in (11.0,):
                    tirets(t, ligne_y(t, y) & (np.abs(t.x - 2.1) < 1.0), FIL, 1)
                tirets(t, (np.abs(np.abs(t.x - 2.1) - 1.0) < px / 1.8) & (t.y > 9.1) & (t.y < 11.0), FIL, 1, axe="v")
            if gauche and i == 0:                                                    # pièce à carreaux sur la cuisse gauche
                m = (np.abs(t.x - 2.35) < 1.05) & (np.abs(t.y - 9.45) < 0.95)
                u, v = np.floor(t.x * t.D).astype(int), np.floor(t.y * t.D).astype(int)
                met(t, m, CARREAU, 2)
                met(t, m & (u % 5 < 2), CARREAU, 1)
                met(t, m & (v % 5 < 2), CARREAU, 1)
                met(t, m & (u % 5 < 2) & (v % 5 < 2), CARREAU, 0)
                b = (np.abs(t.x - 2.35) < 1.05 + px) & (np.abs(t.y - 9.45) < 0.95 + px) & ~m
                tirets(t, b, CREME, 1, 1, 1, "u")
            ecart(t, i, MARINE)
        return f
    a = len(o.f)
    o.tube(J, jambe(False), "right_leg", sans=(5, 7))
    o.double(a)
    # jambe gauche : la pièce à carreaux n'est que de ce côté
    n = len(o.f)
    b = n - (n - a) // 2
    temp = Tenue(o.D)
    temp.tube(J, jambe(True), "right_leg", sans=(5, 7))
    for x in range(len(temp.f)):
        o.f[b + x][2] = temp.f[x][2][:, ::-1].copy()


def genoux(o):
    o.pour("knees")

    def dessin(t, cx, cy):                                                           # coque grise de skate : trois fentes, dessus usé
        px = 1.0 / t.D
        t.aplat(RUBAN, i=-1)
        met(t, (t.y > cy + 1.50 - px * 1.5), RUBAN, 3)
        met(t, (t.y > cy + 0.93) & (t.y <= cy + 1.50 - px * 1.5), RUBAN, 2)
        for x in (-0.5, 0.0, 0.5):
            met(t, (np.abs(t.x - cx - x) < 0.10) & (np.abs(t.y - cy + 0.1) < 0.5), NOIR, 1)
    genouillere(o, dessin, NOIR, NOIR, RUBAN)


def chaussures(o):
    o.pour("feet")
    px = 1.0 / o.D
    a = len(o.f)
    c = lambda d: (0.0, d, 0.5, 0.0)

    def semelle(t, i, k):
        t.aplat(CREME, i=-2)
        met(t, t.v < 1, CREME, 1)
        met(t, (t.v >= t.h - 2), NOIR, 2)
        met(t, (t.v >= t.h - 2) & ((t.u // 2) % 2 == 0), NOIR, 1)
        ecart(t, i, BRUN)
    o.tube([octo(-0.165, 4.40, -3.40, 2.58, y, c(0.7)) for y in (-0.02, 0.75)], semelle, "right_leg", bas=lambda t: t.aplat(NOIR, i=0), haut=lambda t: t.aplat(CREME, i=0), sans=(5, 7))
    B = [octo(-0.19, 4.28, -3.22, 2.46, 0.75, c(0.7)), octo(-0.19, 4.26, -3.02, 2.44, 1.75, c(0.75)), octo(-0.19, 4.22, -2.42, 2.40, 2.7, c(0.6)), octo(-0.19, 4.26, -2.42, 2.42, 4.3, c(0.6))]

    def cuir(t, i, k):
        t.aplat(MIEL)
        n = alea(np.floor(t.s * t.D / 2).astype(int), np.floor(t.y * t.D / 2).astype(int), 17)
        t.im[n > 0.86, :3] *= 1.05
        t.im[n < 0.12, :3] *= 0.95
        if i == 0 and k in (1, 2):
            m = np.abs(t.x - 2.25) < 0.85
            met(t, m, MIEL, 1)
            v = np.floor((t.y - 1.75) * t.D).astype(int) % 4
            met(t, (np.abs(t.x - 2.25) < 0.62) & (v == 1), CARREAU, 2)               # lacets rouges
            met(t, (np.abs(t.x - 2.25) < 0.62) & (v == 0), MIEL, 0)
            met(t, (np.abs(np.abs(t.x - 2.25) - 0.72) < px / 1.9) & (v == 1), FER, 3)
        if k == 0:
            met(t, t.v < 1, MIEL, 1)
            tirets(t, t.v == 1, MIEL, 4)
        if k == 2:                                                                   # col matelassé sombre
            met(t, t.y > 3.75, BRUN, 2)
            met(t, ligne_y(t, 4.25), BRUN, 4)
            met(t, ligne_y(t, 3.72), MIEL, 0)
            if i != 0:
                tirets(t, ligne_y(t, 3.3), MIEL, 4)
        ecart(t, i, BRUN)
    o.tube(B, cuir, "right_leg", haut=lambda t: t.aplat(BRUN, i=-2), sans=(5, 7))
    o.double(a)


def tenue(D=8):
    o = Tenue(D)
    for f in (bonnet, foulard, blouson, doudoune, mitaines, jean, genoux, chaussures):
        f(o)
        o._note()
    return o
