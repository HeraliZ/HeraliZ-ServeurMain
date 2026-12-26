"""Le Cobra (peu commun) : chasseur des marais. Chapeau de brousse à bande en peau de serpent, treillis vert vif rayé de brun, bras enduits de boue, cartouchière et machette."""
import numpy as np

from patrons import *
from tissus import *

VIF = Rampe("#1f2914", "#354421", "#4d622f", "#668040", "#869f59", "#a9bf80", base=3)
RAYE = Rampe("#1d150c", "#302313", "#47341d", base=1)
FONCE = Rampe("#142012", "#1f321a", "#2d4724", base=1)
SANG = Rampe("#2b1c10", "#46301b", "#66482a", "#87633d", "#a98357", base=2)
SERPENT = Rampe("#1b160f", "#5b4b2a", "#a89456", "#dccb8c", "#f1e6b9", base=2)
LAITON = Rampe("#5d451a", "#8d6b28", "#c29a3f", "#e6c569", "#f8e6a0", base=2)
ROUGE = Rampe("#5a1a14", "#8f2c20", "#bb4331", "#d96a50", base=2)
NOIR = Rampe("#0f0f10", "#1b1c1e", "#2a2c2f", "#3d4044", "#595d62", base=2)
FEUILLE = Rampe("#20320f", "#3a571a", "#5b8228", "#86ad3f", "#b4d063", base=2)
BOIS = Rampe("#2d1a0e", "#4d2f19", "#704727", "#96643a", base=2)
BOUE = Rampe("#3b2a19", "#5b4329", "#7d6040", "#9b7b56", "#b8986f", base=2)


def tigre(t, i=0):
    """Rayures de tigre : bandes couchées, brunes et vert sombre, qui s'effilent."""
    fond(t, VIF, i, grain=0.05)
    trame(t, 0.03)
    met(t, bruit3(t.x + 9, t.y + 4, t.z, 8, (2.9, 0.70, 2.9)) > 0.64, FONCE, 1)
    met(t, bruit3(t.x, t.y, t.z, 3, (2.6, 0.62, 2.6)) > 0.62, RAYE, 1)


def chapeau(o):
    o.pour("head")
    px = 1.0 / o.D

    def calotte(t, i=0, k=0):
        tigre(t, 0 if k == 0 else 1)
        if k == 0:                                                                   # la bande en peau de serpent : losanges
            m = (t.y > 30.45) & (t.y < 31.35)
            met(t, m, SERPENT, 2)
            a = np.abs(np.mod(t.s, 1.0) - 0.5) + np.abs(t.y - 30.9) * 1.05
            met(t, m & (a < 0.46), SERPENT, 0)
            met(t, m & (a < 0.24), SERPENT, 3)
            met(t, m & ((t.y > 31.35 - px) | (t.y < 30.45 + px)), SERPENT, 1)
            met(t, (t.y <= 30.45) & (t.y > 30.45 - px), RAYE, 0)
            met(t, t.v < 1, VIF, 5)
    o.tube([octo(-4.50, 4.50, -4.50, 4.50, 30.1, (0.8,) * 4), octo(-4.40, 4.40, -4.40, 4.40, 32.35, (0.75,) * 4), octo(-3.8, 3.8, -3.8, 3.8, 33.15, (1.0,) * 4)], calotte, "head", haut=lambda t: tigre(t, 1))
    A = rond12(4.46, 2.6, 4.22, 30.35)
    B = rond12(6.75, 3.7, 5.35, 29.35)
    B[:, 1] += np.array([0.15, 0.0, -0.25, 0.1, 0.2, -0.3, -0.1, 0.05, -0.2, 0.25, 0.1, -0.15])      # bord mou, un peu gondolé
    E = B - (0, 0.18, 0)
    for i in range(12):
        j = (i + 1) % 12

        def bord(t):
            tigre(t)
            for v in (3, 6, 9):
                met(t, (t.v == t.h - v) & ((t.u + v) % 3 < 2), VIF, 5)
            met(t, t.v >= t.h - 1, VIF, 1)
        facette(o, "head", [A[j], B[j], B[i], A[i]], bord)
        facette(o, "head", [E[j], A[j] - (0, 0.34, 0), A[i] - (0, 0.34, 0), E[i]], lambda t: t.aplat(FONCE, i=0))


def filet(o):
    """Étoffe sombre sous un filet, montée sur le nez, quelques feuilles prises dedans."""
    o.pour("face")

    def maille(t, i, k):
        fond(t, FONCE, 0, grain=0.06)
        u, v = np.floor(t.s * t.D + 1e-6).astype(int), np.floor(t.y * t.D + 1e-6).astype(int)
        fil = ((u + v) % 6 < 1) | ((u - v) % 6 < 1)
        met(t, fil, VIF, 2)
        met(t, ((u + v) % 6 < 1) & ((u - v) % 6 < 1), VIF, 4)
        met(t, (t.v < 2) if k == 1 else (t.v >= t.h - 1), VIF, 3)
    o.tube([octo(-4.46, 4.46, -4.46, 4.46, 23.6, (0.8,) * 4), octo(-4.34, 4.34, -4.38, 4.34, 25.2, (0.5,) * 4), octo(-4.20, 4.20, -4.22, 4.20, 26.8, (0.25,) * 4)], maille, "head")

    def feuilles(g):
        def f(t):
            t.aplat(FEUILLE)
            plein = np.zeros(t.i.shape, bool)
            for n in range(7):
                cx, cy = (0.08 + 0.14 * n) * t.w, (0.34 + 0.26 * float(alea(n, g, 5))) * t.h
                a = -0.7 + 1.4 * float(alea(n, g, 9))
                x, y = t.u + 0.5 - cx, t.v + 0.5 - cy
                l, e = x * np.sin(a) + y * np.cos(a), x * np.cos(a) - y * np.sin(a)
                m = (np.abs(l) < 8) & (np.abs(e) < 3.0 * np.cos(np.clip(l / 8, -1, 1) * 1.45))
                met(t, m, FEUILLE, 1 + (n + g) % 3)
                met(t, m & (np.abs(e) < 0.5), FEUILLE, 0 if (n + g) % 3 else 3)
                plein |= m
            t.im[~plein] = 0
        return f
    y0, y1, c = 23.9, 25.9, 4.62
    facette(o, "head", [(3.9, y1, -c), (3.9, y0, -c - 0.25), (-3.9, y0, -c - 0.25), (-3.9, y1, -c)], feuilles(1))
    facette(o, "head", [(-3.9, y1, c), (-3.9, y0, c + 0.25), (3.9, y0, c + 0.25), (3.9, y1, c)], feuilles(2))
    deux(o, "head", [(c, y1, 3.9), (c + 0.25, y0, 3.9), (c + 0.25, y0, -3.9), (c, y1, -3.9)], feuilles(3))


def chemise(o):
    o.pour("chest")
    px = 1.0 / o.D

    def corps(t, i, k):
        tigre(t)
        pli(t, VIF, PLIS_TORSE)
        if i == 0:
            met(t, np.abs(t.x + 0.4) < px / 2, FONCE, 0)
            for s in (-1, 1):
                a, b = sorted((s * 1.2, s * 3.8))
                m = (t.x > a) & (t.x < b) & (t.y > 17.4) & (t.y < 20.5)
                met(t, m & ((t.x < a + px) | (t.x > b - px) | (t.y < 17.4 + px) | (np.abs(t.y - 19.6) < px / 2)), FONCE, 0)
                met(t, m & (t.y > 20.5 - px), VIF, 5)
        met(t, t.y < 10.95, FONCE, 0)
    torse(o, corps, lambda t: tigre(t, 1))
    o.tube([octo(-3.7, 3.7, -2.95, 3.0, 23.4, (0.9,) * 4), octo(-3.5, 3.5, -2.8, 2.85, 24.4, (0.9,) * 4)], lambda t, i, k: (tigre(t, 1), met(t, t.v < 1, VIF, 5)), "body")
    a = len(o.f)

    def bras(t, i, k):                                                               # bras enduits de boue séchée, craquelée, rayée au doigt
        fond(t, BOUE, 0, grain=0.05)
        n = bruit3(t.x, t.y, t.z, 31, (0.9, 1.0, 0.9))
        met(t, np.abs(n - 0.5) < 0.018, BOUE, 0)
        met(t, n > 0.70, BOUE, 3)
        met(t, bruit3(t.x, t.y, t.z, 33, (2.6, 0.55, 2.6)) > 0.63, RAYE, 2)
        m = t.y < 15.4                                                               # la bande de toile de la main continue sur le poignet
        met(t, m, SANG, 3)
        met(t, m & (np.mod(t.y + t.s * 0.10, 0.5) < 1.0 / t.D), SANG, 1)
        met(t, (t.y >= 15.4) & (t.y < 15.4 + 1.0 / t.D), BOUE, 0)
    o.tube([octo(3.94, 8.06, -2.06, 2.06, 12.2, (0, 0, 0, 0)), octo(3.90, 8.10, -2.10, 2.10, 16.8, (0, 0, 0, 0)), octo(3.86, 8.18, -2.18, 2.18, 20.6, (0, 0.1, 0.1, 0))], bras, "right_arm", bas=uni("#4a3622"))

    def manche(t, i, k):                                                             # manche coupée au couteau : bord effiloché
        tigre(t)
        pli(t, VIF, [(4.9, 22.2, 8.8, 22.6, 0.4), (10.2, 21.9, 13.2, 21.2, 0.3)])
        if k == 0:
            c = np.floor(t.s * t.D).astype(int)
            t.im[t.y < 19.85 + alea(c, 3, 7) * 0.55] = 0
    o.tube([octo(3.82, 8.48, -2.46, 2.46, 19.8, (0, 0.65, 0.65, 0)), octo(3.85, 8.42, -2.42, 2.42, 22.7, (0, 0.6, 0.6, 0)), octo(3.90, 8.14, -2.16, 2.16, 24.06, (0, 0.25, 0.25, 0)), octo(3.95, 7.10, -1.75, 1.75, 24.62, (0, 0.5, 0.5, 0))], manche, "right_arm", haut=lambda t: tigre(t, 1))
    o.double(a)


def harnais(o):
    """Harnais de cuir et de toile, cartouchière en travers, machette dans le dos."""
    o.pour("vest")
    px = 1.0 / o.D

    def sangles(t, i, k):
        t.aplat(SANG)
        x = np.abs(t.x)
        m = (t.y > 12.6) & (t.y < 14.0)                                              # large ceinture ventrale
        met(t, m & (t.y > 14.0 - px), SANG, 4)
        met(t, m & (t.y < 12.6 + px), SANG, 0)
        tirets(t, ligne_y(t, 13.75) | ligne_y(t, 12.9), SANG, 4)
        if i in (0, 4):
            c = 2.75 if i == 0 else np.clip((t.y - 14.0) * 0.30, 0.45, 2.75)          # bretelles : droites devant, en V dans le dos
            b = (np.abs(x - c) < 0.50) & (t.y >= 14.0)
            met(t, b, SANG, 2)
            met(t, b & (np.abs(x - c) > 0.50 - px), SANG, 1)
            met(t, b & (np.abs(t.y - 20.4) < 0.3) & (i == 0), LAITON, 2)
            m = m | b
        t.im[~m] = 0
    o.tube([octo(-4.86, 4.86, -3.12, 3.12, y, (0.8,) * 4) for y in (12.6, 23.9)], sangles, "body")
    for s in (1, -1):
        o.pose((s * 2.25, 23.9, -3.12), (s * 3.25, 24.35, 3.12), lambda t, k: (t.aplat(SANG), met(t, (t.u < 1) | (t.u >= t.w - 1), SANG, 1)), "devant arriere haut " + ("droite" if s > 0 else "gauche"))

        def poche(t, k):
            fond(t, VIF, -1 if k != "haut" else 0)
            if k == "devant":
                met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), FONCE, 0)
                met(t, t.y > 13.9, SANG, 2)
                met(t, (t.y > 13.9) & (t.y < 13.9 + px), SANG, 0)
                met(t, t.v < 1, SANG, 4)
                met(t, (np.abs(np.abs(t.x) - 2.95) < px) & (np.abs(t.y - 14.25) < px), LAITON, 3)
        o.pose((s * 1.75, 12.2, -4.25), (s * 4.15, 14.95, -3.1), poche)

    def cartouches(t, face):                                                         # douilles rouges à culot de laiton
        t.aplat(SANG, i=0 if face == "dessus" else -1)
        if face == "dessus":
            r = t.v % 4
            n = (t.u > 1) & (t.u < t.w - 1) & (r < 3)
            met(t, n, ROUGE, 2)
            met(t, n & (r == 0), ROUGE, 3)
            met(t, n & (r == 2), ROUGE, 1)
            met(t, n & (t.u < 4), LAITON, 2)
            met(t, n & (t.u < 4) & (r == 0), LAITON, 4)
            met(t, (t.u > 1) & (t.u < t.w - 1) & (r == 3), SANG, 0)
    barre(o, "body", (3.6, 14.4, -3.16), (-3.75, 23.7, -3.16), 1.25, 0.42, (0, 0, -1), cartouches, bouts=False)
    barre(o, "body", (3.75, 23.7, 3.16), (-3.6, 14.4, 3.16), 1.0, 0.22, (0, 0, 1), lambda t, f: (t.aplat(SANG), met(t, (t.u < 1) | (t.u >= t.w - 1), SANG, 1), tirets(t, t.u == 2, SANG, 4, axe="v")), bouts=False)

    def machette(t, face):                                                           # fourreau, garde, poignée de bois
        t.aplat(SANG, i=-1 if face != "dessus" else 0)
        h = t.k > 0.74
        met(t, h, BOIS, 2 if face == "dessus" else 1)
        met(t, (t.k > 0.71) & (t.k <= 0.74), LAITON, 3)
        if face == "dessus":
            met(t, ~h & ((t.u < 1) | (t.u >= t.w - 1)), SANG, 0)
            tirets(t, (t.k <= 0.71) & (t.u == 2), SANG, 4, axe="v")
            for c in (0.80, 0.90):
                met(t, (np.abs(t.k - c) < 0.012) & (np.abs(t.u + 0.5 - t.w / 2) < 1.1), LAITON, 3)
            for c in (0.18, 0.5):
                met(t, np.abs(t.k - c) < 0.035, NOIR, 2)
    barre(o, "body", (-2.9, 13.7, 3.42), (3.1, 23.5, 3.42), 1.55, 0.62, (0, 0, 1), machette)


def bandes(o):
    """Mains bandées de toile, doigts libres."""
    o.pour("hands")
    a = len(o.f)

    def f(t, i, k):
        fond(t, SANG, 1, grain=0.05)
        d = np.mod(t.y + t.s * 0.10, 0.5)
        met(t, d < 1.0 / t.D, SANG, 1)
        met(t, (d >= 1.0 / t.D) & (d < 2.0 / t.D), SANG, 4)
    o.tube([octo(3.88, 8.12, -2.12, 2.12, y, (0,) * 4) for y in (12.45, 13.6)], f, "right_arm")
    o.double(a)


def bas(o):
    px = 1.0 / o.D
    o.pour("legs")
    ceinture(o, SANG, LAITON, FONCE)

    def gourde(t, k):
        fond(t, VIF, -1)
        met(t, t.y > 11.4, NOIR, 2)
        met(t, np.abs(t.y - 10.1) < 0.22, SANG, 2)
        if k == "droite":
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), FONCE, 0)
    o.pose((4.62, 8.6, 0.1), (5.45, 11.75, 2.1), gourde, "droite devant arriere haut bas")

    def jambe(t, i, k):
        tigre(t)
        pli(t, VIF, PLIS_JAMBE)
        if i == 4:
            m = (np.abs(t.x - 2.1) < 1.2) & (t.y > 9.2) & (t.y < 11.4)
            met(t, m & ((np.abs(t.x - 2.1) > 1.2 - px) | (t.y < 9.2 + px)), FONCE, 0)
        ecart(t, i, RAYE)
    jambes(o, jambe)

    def poche(t, k):
        tigre(t, 0 if k != "haut" else 1)
        if k == "droite":
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1) | (np.abs(t.y - 9.5) < px / 2), FONCE, 0)
    poche_jambe(o, poche, ep=0.40)
    o.pour("knees")

    def toile(t, cx, cy):
        t.aplat(FONCE, i=1)
        met(t, t.y > cy + 1.50 - px * 1.5, VIF, 3)
        met(t, ((t.u + t.v) % 6 == 0) | ((t.u - t.v) % 6 == 0), FONCE, 0)
    genouillere(o, toile, FONCE, SANG, LAITON)
    o.pour("feet")

    def botte(t, i, k):                                                              # toile verte, bout de cuir noir, boue séchée
        fond(t, FONCE, 1)
        trame(t, 0.06)
        met(t, (t.y < 1.75) | ((i in (3, 4)) & (t.y < 3.4)), NOIR, 2)
        met(t, ligne_y(t, 1.75), NOIR, 3)
        lacets(t, i, k, NOIR, SERPENT)
        met(t, bruit3(t.x, t.y, t.z, 21, (1.1, 0.8, 1.1)) > 0.50 + (t.y - 0.7) * 0.34, BOUE, 1)
        ecart(t, i, RAYE)

    def lien(t, i, k):                                                               # bas du pantalon serré par une corde
        tigre(t)
        m = (t.y > 4.85) & (t.y < 5.15)
        met(t, m, SERPENT, 2)
        met(t, m & (t.u % 3 == 0), SERPENT, 1)
        ecart(t, i, RAYE)
    bottes(o, semelle_std(NOIR), botte, haut=4.7, col=lien)


def tenue(D=8):
    o = Tenue(D)
    for f in (chapeau, filet, chemise, harnais, bandes, bas):
        f(o)
        o._note()
    return o
