"""L'Ours (légendaire) : l'assaut lourd des forêts. Blouson de toile brune à col de fourrure, gilet pare-balles olive, couverture roulée dans le dos, cuir fauve."""
import numpy as np
from pix import Rampe, alea, hexa
from tissus import *
import ours_casque

BRUN = Rampe("#291e15", "#3f2f20", "#58432e", "#705539", "#8b6e4b", "#ac8f69", base=3)
OLIVE = Rampe("#1c1e12", "#30321e", "#46492c", "#5d603a", "#7a7c4e", "#9d9d6c", base=3)
SANGLE = Rampe("#12150c", "#1f2417", "#323823", "#474f32", "#616b46", base=2)
FOUR = Rampe("#1a120b", "#2b1f14", "#3f2f20", "#503d2a", "#665036", "#836b4b", base=2)
KAKI = Rampe("#1f1c14", "#322e21", "#474231", "#5d563f", "#787053", "#97906f", base=3)
NOIR = Rampe("#0f0f10", "#1b1c1e", "#2a2c2f", "#3d4044", "#595d62", base=2)
FAUVE = Rampe("#2a170b", "#4a2a13", "#74451f", "#97602f", "#b98148", base=2)
BOTTE = Rampe("#1c120b", "#2f1f13", "#472f1c", "#5f412a", "#80603f", base=2)
LAINE = Rampe("#383027", "#51473a", "#6d6150", "#877a66", "#a39682", base=2)
OCRE = Rampe("#6b4a17", "#8f6722", "#b5842f", "#d1a24b", base=2)
LAINE_V = Rampe("#141a14", "#202a1f", "#2f3d2c", "#40513a", "#566a4c", base=2)


def cagoule(o):
    o.pour("face")
    px = 1.0 / o.D

    def f(t, k):
        t.aplat(LAINE_V)
        met(t, t.u % 3 == 0, LAINE_V, 1)                                             # côtes de la maille
        if k == "devant":
            q = (np.abs(t.x) < 3.4) & (np.abs(t.y - 28.15) < 1.25)
            coin = (np.abs(t.x) - 2.75).clip(0) + (np.abs(t.y - 28.15) - 0.6).clip(0) > 0.75
            g = (np.abs(t.x) < 3.4 + 2 * px) & (np.abs(t.y - 28.15) < 1.25 + 2 * px)
            met(t, g, LAINE_V, 3)
            t.im[q & ~coin] = 0
    o.pose((-4.17, 23.9, -4.17), (4.17, 32.15, 4.17), f, "devant arriere droite gauche haut", "head")


def veste(o):
    o.pour("chest")
    px = 1.0 / o.D
    R = [octo(-4.55, 4.55, -2.62, 2.62, y, (0.7,) * 4) for y in (10.7, 24.05)]

    def torse(t, i, k):
        fond(t, BRUN)
        trame(t)
        pli(t, BRUN, [(1.0, 13.4, 4.6, 12.7, 0.35), (4.8, 12.5, 8.6, 13.6, 0.35), (1.4, 15.3, 4.2, 14.4, 0.25), (13, 13.3, 17, 12.6, 0.3), (17.4, 14.6, 21.0, 13.8, 0.3), (13.5, 16.8, 16.5, 16.2, 0.2), (1.0, 20.0, 3.0, 21.2, 0.2), (5.6, 21.2, 7.6, 20.0, 0.2)])
        if i == 0:
            met(t, (np.abs(t.x + 0.55) < px / 2), BRUN, 1)                            # patte de boutonnage
            tirets(t, (np.abs(t.x + 0.30) < px / 2), BRUN, 4, axe="v")
            for y in (13.2, 15.8, 18.4, 21.0):
                met(t, (np.abs(t.x) < px) & (np.abs(t.y - y) < px), FAUVE, 3)
                met(t, (np.abs(t.x) < px) & (t.y < y - px) & (t.y > y - 2 * px), BRUN, 1)
        bande(t, 10.7, 11.7, BRUN, -1)
        tirets(t, ligne_y(t, 11.85), BRUN, 4)
    o.tube(R, torse, "body", haut=lambda t: fond(t, BRUN), bas=lambda t: t.aplat(BRUN, i=-2))
    # col de fourrure
    C = [octo(-5.1, 5.1, -3.5, 3.8, 22.55, (1.4,) * 4), octo(-6.15, 6.15, -4.45, 4.75, 23.95, (1.8,) * 4), octo(-5.55, 5.55, -4.2, 4.5, 25.2, (1.9,) * 4)]
    o.tube(C, fourrure, "body", haut=lambda t: fourrure(t), doux=True)
    a = len(o.f)
    M = [octo(3.92, 8.18, -2.18, 2.18, 12.75, (0.0, 0.3, 0.3, 0.0)), octo(3.85, 8.36, -2.34, 2.34, 13.7, (0.0, 0.5, 0.5, 0.0)), octo(3.80, 8.48, -2.44, 2.44, 18.4, (0.0, 0.65, 0.65, 0.0)),
         octo(3.85, 8.42, -2.42, 2.42, 22.7, (0.0, 0.6, 0.6, 0.0)), octo(3.90, 8.14, -2.16, 2.16, 24.06, (0.0, 0.25, 0.25, 0.0)), octo(3.95, 7.10, -1.75, 1.75, 24.62, (0.0, 0.5, 0.5, 0.0))]

    def manche(t, i, k):
        fond(t, BRUN)
        trame(t)
        pli(t, BRUN, [(4.6, 19.2, 8.6, 18.2, 0.45), (5.4, 17.3, 9.4, 18.0, 0.40), (0.4, 18.8, 3.6, 18.0, 0.35), (0.6, 16.6, 3.4, 17.2, 0.3), (10.2, 18.9, 13.2, 18.1, 0.35), (4.9, 22.2, 8.8, 22.6, 0.4), (1.0, 15.2, 4.0, 14.7, 0.2), (5.6, 15.0, 8.8, 14.6, 0.25)])
        if k == 0:                                                                   # poignet et sa patte
            t.aplat(BRUN, i=-1)
            met(t, t.v < 1, BRUN, 4)
            met(t, t.v >= t.h - 1, BRUN, 0)
            if i == 2:
                m = (t.z > -1.5) & (t.z < 0.6) & (np.abs(t.y - 13.25) < 0.27)
                met(t, m, BRUN, 3)
                met(t, m & (t.z < -1.5 + 2 * px), FAUVE, 3)
        else:
            tirets(t, ligne_y(t, 13.95), BRUN, 4)
        if i == 2 and k in (2, 3):                                                   # poche d'épaule à rabat
            cadre(t, -1.45, 1.45, 19.2, 21.9, BRUN, 0, "z", BRUN)
            m = (np.abs(t.z) < 1.45) & (t.y > 21.0) & (t.y < 21.9)
            met(t, m, BRUN, 2)
            met(t, m & (t.y < 21.0 + px), BRUN, 1)
            met(t, m & (t.y >= 21.9 - px), BRUN, 4)
            met(t, (np.abs(t.z) < px) & (np.abs(t.y - 21.3) < px), FAUVE, 4)
        if i == 4 and k == 1:                                                        # renfort de coude, cousu
            cadre(t, 4.75, 7.35, 15.4, 18.0, BRUN, -1, "x", BRUN)
    o.tube(M, manche, "right_arm", haut=lambda t: fond(t, BRUN), bas=lambda t: t.aplat(BRUN, i=-3))
    o.double(a)


def fourrure(t, *a):
    """Mèches qui tombent : larges de trois points, longues de six ; ombre à la racine, pointe claire."""
    c = np.floor(t.s * t.D / 3).astype(int)
    l = np.floor(t.y * t.D).astype(int) + 3 * (c % 2) + (alea(c, 0, 4) * 2.9).astype(int)
    h = alea(c, l // 6, 11)
    t.aplat(FOUR, i=(h > 0.5).astype(int))
    met(t, l % 6 == 5, FOUR, 1)
    met(t, (l % 6 == 1) & (h > 0.3), FOUR, 4)
    met(t, (l % 6 == 0) & (h > 0.3) & (np.floor(t.s * t.D).astype(int) % 3 == 1), FOUR, 5)
    met(t, (np.floor(t.s * t.D).astype(int) % 3 == 0) & (l % 6 < 3), FOUR, 1)


def gilet(o):
    o.pour("vest")
    px = 1.0 / o.D
    A = [octo(-4.98, 4.98, -3.42, 3.42, y, (0.9,) * 4) for y in (12.3, 22.2)]

    def coque(t, i, k):
        fond(t, OLIVE, grain=0.035)
        trame(t, 0.05)
        if i in (0, 1, 7):                                                           # devant : rangs de sangles sur la poitrine
            for y in (19.0, 20.2):
                molle(t, y, 0.62)
        if i in (2, 6):                                                              # flancs : large sangle élastique et ses attaches
            for y in (14.0, 15.6, 17.2):
                bande(t, y, y + 0.9, SANGLE, 1, dessous=OLIVE)
            m = (np.abs(t.z + 1.0) < 0.5) & (t.y > 13.8) & (t.y < 18.4)
            met(t, m, NOIR, 2)
            met(t, m & (np.abs(t.z + 1.0) < px), NOIR, 1)
        bande(t, 12.3, 12.75, SANGLE, 0)
        bande(t, 21.8, 22.2, SANGLE, 0)
        tirets(t, ligne_y(t, 12.95), OLIVE, 5)
        tirets(t, ligne_y(t, 21.6), OLIVE, 5)
    o.tube(A, coque, "body", haut=lambda t: t.aplat(OLIVE, i=-1), bas=lambda t: t.aplat(OLIVE, i=-3))
    for s in (1, -1):                                                                # bretelles rembourrées
        def bretelle(t, k):
            t.aplat(OLIVE, i=-1)
            c = np.abs(t.x - s * 3.0)
            met(t, c > 0.85 - px, OLIVE, 1)
            tirets(t, (np.abs(c - 0.62) < px / 2), OLIVE, 4, axe="v")
            if k == "devant":
                bande(t, 22.5, 23.0, NOIR, 0)
        o.pose((s * 2.15, 22.2, -3.2), (s * 3.85, 24.42, 3.2), bretelle, "devant arriere haut " + ("droite" if s > 0 else "gauche"))
    # trois porte-chargeurs à rabat de cuir
    for x in (-3.02, 0.0, 3.02):
        def poche(t, k, x=x):
            t.aplat(OLIVE, i=0)
            trame(t, 0.05)
            if k in ("droite", "gauche"):
                met(t, t.y > 16.9, OLIVE, 2)
                met(t, (t.y > 16.9) & (t.y < 16.9 + px), OLIVE, 1)
                return
            if k != "devant":
                t.aplat(OLIVE, i=1 if k == "haut" else -2)
                return
            met(t, (t.u < 1) | (t.v >= t.h - 1), OLIVE, 2)
            met(t, t.u >= t.w - 1, OLIVE, 2)
            tirets(t, t.u == 1, OLIVE, 5, axe="v")
            tirets(t, t.u == t.w - 2, OLIVE, 5, axe="v")
            m = t.y > 16.9                                                           # rabat
            met(t, m, OLIVE, 2)
            met(t, t.v < 1, OLIVE, 4)
            met(t, m & (t.y < 16.9 + px), OLIVE, 0)
            c = (np.abs(t.x - x) < 0.32) & (t.y > 15.7)                              # languette
            met(t, c, FAUVE, 2)
            met(t, c & (t.x > x + 0.32 - px), FAUVE, 3)
            met(t, (np.abs(t.x - x) < 0.32) & (t.y > 15.7) & (t.y < 15.7 + px), FAUVE, 0)
            met(t, (np.abs(t.x - x) < px) & (np.abs(t.y - 16.1) < px), FER, 3)
        o.pose((x - 1.36, 13.1, -4.75), (x + 1.36, 18.3, -3.4), poche)
    # radio à gauche du personnage, trousse de soin à droite
    def radio(t, k):
        t.aplat(NOIR, i=0)
        met(t, t.v < 1, NOIR, 3)
        if k == "devant":
            m = (t.y > 20.7) & (t.y < 21.35) & (np.abs(t.x + 3.3) < 0.42)
            met(t, m, OCRE, 1)
            met(t, (t.y < 20.3) & (t.v % 2 == 0) & (np.abs(t.x + 3.3) < 0.42), NOIR, 0)
        met(t, (t.y > 19.3) & (t.y < 19.75), SANGLE, 3)
    o.pose((-3.95, 18.6, -4.35), (-2.65, 21.7, -3.4), radio)
    o.pose((-3.85, 21.7, -4.15), (-3.55, 25.3, -3.85), lambda t, k: t.aplat(NOIR, i=0 if k != "haut" else 2), "devant arriere droite gauche haut")

    def trousse(t, k):
        t.aplat(FAUVE, i=0)
        met(t, t.v < 1, FAUVE, 4)
        if k == "devant":
            met(t, (t.y < 20.55) & (t.y > 20.55 - px), FAUVE, 0)
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), FAUVE, 1)
            q = (np.abs(t.x - 2.8) < 0.30) & (np.abs(t.y - 20.45) < 0.32)
            met(t, q, FER, 3)
            met(t, (np.abs(t.x - 2.8) < 0.14) & (np.abs(t.y - 20.45) < 0.14), FAUVE, 0)
    o.pose((1.75, 18.75, -4.15), (3.85, 21.4, -3.4), trousse)
    # bavette du bas-ventre
    def bavette(t, k):
        fond(t, OLIVE, -1)
        trame(t, 0.05)
        met(t, (t.u < 2) | (t.u >= t.w - 2) | (t.v >= t.h - 2), SANGLE, 2)
        for y in (11.2, 10.2, 9.2):
            tirets(t, ligne_y(t, y) & (t.u > 2) & (t.u < t.w - 3), OLIVE, 4)
    o.pose((-2.35, 8.7, -3.45), (2.35, 12.5, -2.85), bavette)
    # protections d'épaules : toile matelassée à boudins, bord de cuir, sangle sous le bras
    a = len(o.f)
    E = [octo(3.75, 8.98, -2.92, 2.92, 19.95, (0, 0.8, 0.8, 0)), octo(3.75, 9.22, -3.04, 3.04, 22.4, (0, 0.8, 0.8, 0)), octo(3.75, 8.85, -2.82, 2.82, 24.15, (0, 0.7, 0.7, 0)), octo(3.85, 7.55, -2.1, 2.1, 25.0, (0, 0.6, 0.6, 0))]

    def epaule(t, i, k):
        fond(t, OLIVE)
        trame(t, 0.05)
        for y in (21.35, 22.45, 23.55):
            met(t, ligne_y(t, y), OLIVE, 1)
            met(t, ligne_y(t, y - px), OLIVE, 2)
            met(t, ligne_y(t, y + px), OLIVE, 4)
        m = t.y < 20.45
        met(t, m, FAUVE, 2)
        met(t, m & (t.y > 20.45 - px), FAUVE, 3)
        met(t, m & (t.y < 19.95 + px), FAUVE, 0)
        tirets(t, ligne_y(t, 20.65), OLIVE, 5)
        if k == 2:
            met(t, t.v < 1, OLIVE, 5)
    o.tube(E, epaule, "right_arm", haut=lambda t: fond(t, OLIVE, 0), bas=lambda t: t.aplat(OLIVE, i=-3), sans=(5, 6, 7))
    o.tube([octo(3.78, 8.62, -2.56, 2.56, y, (0, 0.65, 0.65, 0)) for y in (18.35, 18.85)], lambda t, i, k: (t.aplat(SANGLE), met(t, t.v < 1, SANGLE, 3), met(t, (i == 2) & (np.abs(t.z) < 0.4), FER, 1)), "right_arm", sans=(5, 6, 7))
    o.double(a)
    # dos : plaque, écusson de cuir à la patte, couverture roulée tenue par deux sangles
    def plaque(t, k):
        fond(t, OLIVE)
        trame(t, 0.05)
        if k == "arriere":
            for y in (15.9, 16.9):
                molle(t, y, 0.55)
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), OLIVE, 1)
            met(t, t.v < 1, OLIVE, 5)
            e = (np.abs(t.x) < 1.20) & (t.y > 18.35) & (t.y < 20.85)
            met(t, e, FAUVE, 2)
            b = e & ((np.abs(t.x) > 1.20 - px) | (t.y < 18.35 + px) | (t.y > 20.85 - px))
            met(t, b, FAUVE, 1)
            met(t, (np.abs(t.x) < 1.2) & (t.y < 18.35) & (t.y > 18.35 - px), OLIVE, 1)
            D = ours_casque.PATTE
            i_, j_ = np.floor((-t.x) * t.D + 6.5).astype(int), np.floor((19.6 - t.y) * t.D + 6).astype(int)
            ok = (i_ >= 0) & (i_ < 13) & (j_ >= 0) & (j_ < 12)
            m = np.zeros(ok.shape, bool)
            m[ok] = np.array([[c == "#" for c in l] for l in D])[j_[ok], i_[ok]]
            met(t, m, CREME, 2)
    o.pose((-3.55, 15.2, 3.42), (3.55, 21.5, 4.0), plaque, "arriere droite gauche haut bas")
    r, cy, cz = 1.02, 13.75, 4.42
    ang = [22.5 + 45 * i for i in range(8)]
    anneau_x = lambda x: [(x, cy + r * np.sin(np.radians(a)) / np.cos(np.radians(22.5)), cz + r * np.cos(np.radians(a)) / np.cos(np.radians(22.5))) for a in ang]
    G, H = np.array(anneau_x(-3.9)), np.array(anneau_x(3.9))

    def laine(t):
        t.s = t.x * 1.0
        a = alea(np.floor(t.x * t.D / 2).astype(int), t.v // 2 + int(abs(t.q).sum() * 5) % 31, 3)
        t.aplat(LAINE)
        t.im[a > 0.8, :3] *= 1.06
        t.im[a < 0.2, :3] *= 0.94
        for x in (-3.25, 3.25):
            met(t, np.abs(t.x - x) < 0.20, OCRE, 1)
        for x in (-1.9, 1.9):
            met(t, np.abs(t.x - x) < 0.30, FAUVE, 2)
            met(t, np.abs(t.x - x + 0.30) < px / 2, FAUVE, 3)
            met(t, (t.x > x + 0.30) & (t.x < x + 0.30 + px), LAINE, 0)
    for i in range(8):
        j = (i + 1) % 8
        if i in (3,):                                                                # contre le gilet
            continue
        o.face([G[i], G[j], H[j], H[i]], laine, "body")

    def bout(t):
        t.aplat(LAINE)
        d = np.floor(np.hypot(t.y - cy, t.z - cz) * t.D).astype(int)
        met(t, d % 3 == 0, LAINE, 0)
    for E_, s in ((G, -1), (H, 1)):
        for q in ([E_[0], E_[1], E_[2], E_[3]], [E_[3], E_[4], E_[7], E_[0]], [E_[4], E_[5], E_[6], E_[7]]):
            o.face(q if s > 0 else q[::-1], bout, "body")
    o._note()


def ecart(t, i, r):
    """L'écart entre les deux jambes, peint en ombre au bord intérieur, devant et derrière : il s'ouvre vers le bas."""
    if i in (0, 4):
        l = np.clip((9.8 - t.y) * 0.055, 0.0, 0.24)
        m = (t.x < l) & (t.y < 9.8)
        t.im[m, :3] = r(np.zeros(t.i.shape, int))[m] * 0.42
        b = (t.x >= l) & (t.x < l + 1.0 / t.D) & (t.y < 9.8)
        t.im[b, :3] *= 0.72


def genouillere(o, dessin, rebord, sangle, boucle):
    """Coque ronde à huit pans, enfoncée dans la jambe ; deux sangles passent derrière elle et font le tour du genou."""
    a = len(o.f)
    for y0, y1 in ((5.85, 6.35), (7.55, 8.05)):
        def s(t, i, k):
            t.aplat(sangle, i=0)
            met(t, t.v < 1, sangle, 3)
            met(t, t.v >= t.h - 1, sangle, 0)
            if i == 2:
                met(t, np.abs(t.z) < 0.35, boucle, 1)
                met(t, np.abs(t.z) < 0.12, sangle, 0)
        o.tube([octo(-0.13, 4.47, -2.50, 2.50, y, (0, 0.6, 0.6, 0)) for y in (y0, y1)], s, "right_leg", sans=(5, 6, 7))
    cx, cy = 2.22, 6.95

    def rond(rx, ry, z, k, m):
        return [(cx + rx * a, cy + ry * b, z) for a, b in ((k, 1), (1, m), (1, -m), (k, -1), (-k, -1), (-1, -m), (-1, m), (-k, 1))]
    E0, E1 = rond(1.72, 1.92, -2.36, 0.48, 0.58), rond(1.30, 1.50, -2.92, 0.45, 0.62)
    for i in range(8):
        j = (i + 1) % 8
        h = ((E0[i][1] + E0[j][1]) / 2 - cy) / 1.9
        o.face([E0[i], E0[j], E1[j], E1[i]], lambda t, h=h: t.aplat(rebord, i=1 if h > 0.6 else 0 if h > -0.3 else -1), "right_leg")
    for q in ([E1[6], E1[5], E1[2], E1[1]], [E1[7], E1[6], E1[1], E1[0]], [E1[5], E1[4], E1[3], E1[2]]):      # un rectangle au milieu : le dessin y tient tout entier
        o.face([q[3], q[2], q[1], q[0]], lambda t: dessin(t, cx, cy), "right_leg")
    o._note()
    o.double(a)


def molle(t, y, h, pas=1.05):
    """Sangle cousue à plat, points d'arrêt réguliers."""
    px = 1.0 / t.D
    m = (t.y >= y) & (t.y < y + h)
    met(t, m, SANGLE, 3)
    met(t, m & (t.y >= y + h - px), SANGLE, 4)
    met(t, (t.y < y) & (t.y >= y - px), OLIVE, 1)
    met(t, m & (np.mod(t.x + 0.02, pas) < px), SANGLE, 1)


def gants(o):
    o.pour("hands")
    px = 1.0 / o.D
    a = len(o.f)
    M = [octo(3.88, 8.12, -2.12, 2.12, y, (0, 0, 0, 0)) for y in (11.86, 13.6)]

    def gant(t, i, k):
        t.aplat(BOTTE, i=0)
        l = {0: t.x, 2: t.z, 4: t.x, 6: t.z}.get(i, t.x)
        d = np.mod((l - (4.0 if i in (0, 4) else -2.0)) + 1e-6, 1.0)
        met(t, (d < px) & (t.y < 12.8), BOTTE, 0)                                     # doigts
        met(t, (d >= px) & (d < 2 * px) & (t.y < 12.8), BOTTE, 3)
        met(t, (t.y > 12.8) & (t.y < 12.8 + px), BOTTE, 1)
        if i == 2:
            m = (t.y > 12.85) & (t.y < 13.5) & (np.abs(t.z) < 1.6)                     # renfort des phalanges
            met(t, m, NOIR, 2)
            met(t, m & (t.y > 13.5 - px), NOIR, 4)
            met(t, m & (d < px), NOIR, 0)

    def paume(t):
        t.aplat(BOTTE, i=0)                                                          # poing fermé : quatre doigts, pouce rabattu
        d = np.mod(t.x - 4.0 + 1e-6, 1.0)
        met(t, d < px, BOTTE, 0)
        met(t, (d >= px) & (d < 2 * px), BOTTE, 3)
        m = (t.z > 0.5) & (t.z < 1.4) & (t.x < 6.6)
        met(t, m, BOTTE, 3)
        met(t, m & ((t.z > 1.4 - px) | (t.x > 6.6 - px)), BOTTE, 0)
    o.tube(M, gant, "right_arm", bas=paume, sans=(1, 3, 5, 7))
    o.double(a)


def pantalon(o):
    o.pour("legs")
    px = 1.0 / o.D

    def ceinture(t, i, k):
        t.aplat(FAUVE, i=0)
        met(t, t.v < 1, FAUVE, 4)
        met(t, t.v >= t.h - 1, FAUVE, 0)
        if i in (0, 4):
            met(t, np.abs(np.abs(t.x) - 2.9) < 0.22, BRUN, 2)                         # passants
        if i == 0:
            q = np.abs(t.x) < 0.75
            met(t, q, FER, 2)
            met(t, q & (t.v < 1), FER, 4)
            met(t, (np.abs(t.x) < 0.45) & (t.v > 1) & (t.v < t.h - 2), FAUVE, 0)
            met(t, (np.abs(t.x) < px) & (t.v > 1) & (t.v < t.h - 2), FER, 3)
    o.tube([octo(-4.68, 4.68, -2.76, 2.76, y, (0.75,) * 4) for y in (10.95, 12.05)], ceinture, "body", bas=lambda t: t.aplat(KAKI, i=-2))
    a = len(o.f)
    J = [octo(-0.13, 4.18, -2.22, 2.22, 4.6, (0, 0.5, 0.5, 0)), octo(-0.13, 4.36, -2.40, 2.40, 7.4, (0, 0.6, 0.6, 0)), octo(-0.13, 4.40, -2.42, 2.42, 12.2, (0, 0.6, 0.6, 0))]

    def jambe(t, i, k):
        fond(t, KAKI)
        trame(t)
        pli(t, KAKI, [(0.2, 9.9, 3.6, 10.7, 0.3), (0.4, 8.9, 3.0, 8.4, 0.3), (0.6, 5.7, 3.8, 5.2, 0.35), (4.6, 5.9, 8.0, 5.3, 0.35), (9.4, 6.4, 12.6, 5.7, 0.35), (9.6, 9.8, 12.8, 10.6, 0.3), (9.8, 8.3, 12.2, 7.7, 0.25)])
        if i == 0:
            met(t, (np.abs((t.x - 3.6) - (t.y - 10.6) * 0.45) < px / 1.6) & (t.y > 10.6), KAKI, 1)    # poche en biais
        if i == 4:
            cadre(t, 0.9, 3.3, 9.4, 11.4, KAKI, 0, "x", KAKI)
        ecart(t, i, BRUN)
    o.tube(J, jambe, "right_leg", sans=(5, 7))

    def poche(t, k):                                                                 # poche de cuisse
        t.aplat(KAKI, i=0)
        trame(t)
        if k == "droite":
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), KAKI, 1)
            m = t.y > 9.5
            met(t, m, KAKI, 2)
            met(t, m & (t.y < 9.5 + px), KAKI, 1)
            met(t, t.v < 1, KAKI, 4)
            for z in (-0.85, 0.85):
                met(t, (np.abs(t.z - z) < px) & (np.abs(t.y - 9.8) < px), FAUVE, 3)
        if k == "haut":
            t.aplat(KAKI, i=1)
        if k == "bas":
            t.aplat(KAKI, i=-2)
    o.pose((4.36, 7.6, -1.5), (4.95, 10.5, 1.5), poche, "droite devant arriere haut bas", "right_leg")
    o.double(a)


def genoux(o):
    o.pour("knees")

    def dessin(t, cx, cy):
        px = 1.0 / t.D
        t.aplat(NOIR, i=1)
        met(t, (t.y > cy + 1.50 - px * 1.5), NOIR, 4)
        for y in (cy - 0.5, cy, cy + 0.5):
            l = np.abs(t.x - cx) < 0.85
            met(t, ligne_y(t, y) & l, NOIR, 0)
            met(t, ligne_y(t, y - px) & l, NOIR, 4)
    genouillere(o, dessin, NOIR, SANGLE, FER)


def bottes(o):
    o.pour("feet")
    px = 1.0 / o.D
    a = len(o.f)
    c = lambda d: (0.0, d, 0.5, 0.0)

    def semelle(t, i, k):
        t.aplat(NOIR, i=-1)
        met(t, t.v < 1, NOIR, 2)
        met(t, (t.v >= t.h - 2) & ((t.u // 2) % 2 == 0), NOIR, 0)
        ecart(t, i, BRUN)
    o.tube([octo(-0.165, 4.42, -3.45, 2.62, -0.02, c(0.7)), octo(-0.165, 4.42, -3.45, 2.62, 0.72, c(0.7))], semelle, "right_leg", bas=lambda t: t.aplat(NOIR, i=-1), haut=lambda t: t.aplat(NOIR, i=1), sans=(7, 5))
    B = [octo(-0.19, 4.28, -3.25, 2.48, 0.72, c(0.7)), octo(-0.19, 4.26, -3.05, 2.46, 1.75, c(0.75)), octo(-0.19, 4.24, -2.46, 2.46, 2.75, c(0.6)), octo(-0.19, 4.26, -2.46, 2.46, 5.0, c(0.6))]

    def cuir(t, i, k):
        t.aplat(BOTTE, i=0)
        n = alea(np.floor(t.s * t.D / 2).astype(int), np.floor(t.y * t.D / 2).astype(int), 17)
        t.im[n > 0.86, :3] *= 1.06
        if i == 0 and k in (2, 1):                                                   # languette et lacets croisés
            m = (np.abs(t.x - 2.05) < 0.85)
            met(t, m, BOTTE, 1)
            v = np.floor((t.y - 1.75) * t.D).astype(int) % 4
            met(t, (np.abs(t.x - 2.05) < 0.62) & (v == 1), CREME, 1)
            met(t, (np.abs(t.x - 2.05) < 0.62) & (v == 0), BOTTE, 0)
            met(t, (np.abs(np.abs(t.x - 2.05) - 0.72) < px / 1.9) & (v == 1), FER, 3)
        if k == 0:
            met(t, t.v < 1, BOTTE, 1)                                                # bout rapporté
            met(t, (t.y < 0.72 + 2 * px), BOTTE, 1)
        if k == 2:
            tirets(t, ligne_y(t, 2.95) & (np.abs(t.x - 2.05) > 1.1), BOTTE, 4)
        ecart(t, i, BRUN)
    o.tube(B, cuir, "right_leg", sans=(7, 5))
    o.tube([octo(-0.225, 4.42, -2.58, 2.58, 4.75, c(0.6)), octo(-0.225, 4.40, -2.56, 2.56, 5.6, c(0.6))], lambda t, i, k: (fourrure(t), ecart(t, i, BRUN)), "right_leg", haut=lambda t: fourrure(t), sans=(7, 5), doux=True)
    o.double(a)


def casque(o):
    p = ours_casque.casque(o.D)
    o.pour("head")
    o.f += p.f
    o._note()


def tenue(D=8):
    o = Tenue(D)
    for f in (casque, cagoule, veste, gilet, gants, pantalon, genoux, bottes):
        f(o)
        o._note()
    return o
