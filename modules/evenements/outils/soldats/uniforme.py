"""Uniforme des soldats d'événement (26/12) : kaki uni, cagoule noire, gilet noir, brassard rouge : on ne les confond pas avec un joueur, même de loin.
Mêmes patrons et mêmes règles que les tenues des joueurs (modules/equipement/outils/tenues). Trois allures : soldat (casque), chef (béret), lourd (démineur au minigun)."""
import sys
from pathlib import Path

import numpy as np

for d in (Path(__file__).resolve().parents[i] / "equipement/outils/tenues" for i in range(1, min(4, len(Path(__file__).resolve().parents)))):
    if d.exists():
        sys.path.insert(0, str(d))
import mastodonte as _lourd
from patrons import *
from tissus import *

KAKI = Rampe("#292517", "#3f3924", "#585136", "#726a49", "#8b8260", "#a89f7c", base=3)
NOIR = Rampe("#0b0c0d", "#151618", "#212326", "#303338", "#454950", "#646a72", base=2)
MAILLE = Rampe("#0a0a0b", "#131415", "#1d1f21", "#2c2f32", "#3f4347", base=2)
ROUGE = Rampe("#3d0b0b", "#6a1412", "#98211c", "#bd3a30", "#d9685a", base=2)
BETE = Rampe("#23080a", "#3d0e11", "#5a1619", "#742224", "#94403e", base=2)
BOTTE = Rampe("#0f0d0b", "#1c1814", "#2b2520", "#40382f", "#5b5145", base=2)
TAN = Rampe("#3d3420", "#5e5233", "#80704a", "#a08e63", "#beac82", base=2)
_met = met


def met(t, m, r, i):
    _met(t, m if isinstance(m, np.ndarray) else np.full(t.i.shape, bool(m)), r, i)


UNI = lambda c: Rampe(*[c] * 5, base=2)


def visage(o, i=0):
    """Le regard dans la fente de la cagoule, en pixels francs (deux points de la toile par pixel) : peau en trois aplats, sourcils froncés, yeux nets,
    deux traits de noir sous les yeux. Le style des personnages de Minecraft, jamais une photo."""
    o.pour("face")
    peau, ombre, clair, poil, iris = (("#b88a64", "#97694a", "#cda07a", "#3a2618", "#4a6f86"), ("#8d6343", "#6d4a30", "#a67a55", "#1d1511", "#4d2c16"))[i % 2]

    def f(t):
        c, l = t.u // 2, t.v // 2                                                    # colonne 0 à 31, ligne 0 à 31 (haut de la tête en haut)
        m = np.where(c > 15, 31 - c, c)                                              # les deux moitiés du visage sont pareilles
        def pose(k, h):
            t.im[k, :3] = hexa(h)
        pose(c >= 0, peau)
        pose((l <= 10) | (m <= 3), ombre)                                            # sous le bord du casque, tempes
        pose((l == 13) & (m >= 5) & (m <= 12), ombre)                                # creux de l'œil
        pose((m == 15) & (l >= 12) & (l <= 21), clair)                               # arête du nez
        pose((m == 14) & (l >= 13) & (l <= 21), ombre)
        pose((l == 11) & (m >= 4) & (m <= 10) | (l == 12) & (m >= 8) & (m <= 13), poil)   # sourcils froncés
        pose((l == 14) & (m >= 6) & (m <= 11), "#1c1310")                            # cils
        pose((l >= 15) & (l <= 16) & (m >= 6) & (m <= 11), "#d9d3c4")                # blanc
        pose((l >= 15) & (l <= 16) & (m >= 8) & (m <= 10), iris)
        pose((l >= 15) & (l <= 16) & (m == 9), "#0e0b0a")
        pose((l == 17) & (m >= 7) & (m <= 11), ombre)
        pose((l >= 18) & (l <= 19) & (m >= 5) & (m <= 11), "#26251f")                # noir de camouflage
        t.im[..., 3] = 255
    o.face([(4, 32, -4), (4, 24, -4), (-4, 24, -4), (-4, 32, -4)], f, "head")
    o._note()


def casque(o):
    """Casque à housse de toile kaki, élastique noir, lunettes de protection relevées sur le front, protections d'oreilles."""
    o.pour("head")
    px = 1.0 / o.D
    B = rond12(5.12, 2.72, 4.34, 0)
    B[:, 1] = [30.0, 30.0, 29.6, 27.0, 26.2, 26.1, 26.1, 26.1, 26.1, 26.2, 27.0, 29.6]

    def housse(t, mur, k):
        fond(t, KAKI, 0, grain=0.05)
        trame(t, 0.05)
        if k == 0:
            met(t, t.v >= t.h - 3, KAKI, 1)
            met(t, t.v == t.h - 4, KAKI, 5)
            bande(t, 30.35, 31.0, NOIR, 0)
    coque(o, B, [rond12(5.0, 2.66, 4.26, 31.1), rond12(4.78, 2.45, 4.32, 32.3), rond12(3.7, 1.75, 3.12, 33.25), rond12(2.15, 0.95, 1.8, 33.85)], housse, lambda t: (fond(t, KAKI, 1, grain=0.05), trame(t, 0.05)), levre="#14130f")

    def lunettes(t, k):
        t.aplat(NOIR, i=0)
        if k == "devant":
            m = (np.abs(np.abs(t.x) - 1.65) < 1.32) & (np.abs(t.y - 31.2) < 0.62)
            met(t, m, UNI("#4a3a1e"), 2)
            met(t, m & (t.y > 31.2 + 0.62 - 2 * px), UNI("#8b6c33"), 2)
            met(t, m & ((t.u + t.v) % 11 < 2), UNI("#a88a4d"), 2)
            met(t, t.v < 1, NOIR, 4)
        met(t, (k == "haut"), NOIR, 3)
    o.pose((-3.35, 30.35, -5.75), (3.35, 32.0, -4.75), lunettes, "devant droite gauche haut bas", "head")
    a = len(o.f)

    def oreille(t, k):
        t.aplat(NOIR, i=0)
        if k == "droite":
            m = (np.abs(t.z - 0.1) < 0.95) & (np.abs(t.y - 27.5) < 1.15)
            met(t, ~m, NOIR, 1)
            met(t, m & (t.y > 28.65 - px), NOIR, 4)
            met(t, (np.abs(t.z - 0.1) < 0.4) & (np.abs(t.y - 27.5) < 0.5), KAKI, 2)
        met(t, k == "haut", NOIR, 3)
    o.pose((4.3, 26.1, -1.3), (5.35, 28.9, 1.5), oreille, "droite devant arriere haut bas", "head")
    o.double(a)


def beret(o):
    """Béret rouge sombre du chef, rabattu sur l'oreille, insigne d'acier."""
    o.pour("head")
    px = 1.0 / o.D

    def bord(t, i, k):
        t.aplat(NOIR, i=0)
        met(t, t.v < 1, NOIR, 3)
    o.tube([octo(-4.35, 4.35, -4.4, 4.4, 30.05, (1.1,) * 4), octo(-4.40, 4.40, -4.45, 4.45, 30.8, (1.1,) * 4)], bord, "head", bas=uni("#0e0d0c"))

    def feutre(t, i, k):
        fond(t, BETE, 0, grain=0.06)
        met(t, (k == 1) & (t.v < 1), BETE, 4)
        met(t, (k == 0) & (t.v >= t.h - 2), BETE, 0)
        pli(t, BETE, [(2.0, 31.6, 7.0, 31.3, 0.2), (12.0, 31.7, 17.0, 31.4, 0.2), (22.0, 31.5, 27.0, 31.6, 0.2)])
        if i == 0 and k == 0:
            q = np.hypot(t.x + 2.0, t.y - 31.6)
            met(t, q < 0.62, FER, 1)
            met(t, q < 0.45, FER, 3)
    A = np.array(octo(-4.40, 4.40, -4.45, 4.45, 30.8, (1.1,) * 4), float)
    M = np.array(octo(-4.75, 5.9, -4.95, 5.0, 32.3, (1.5,) * 4), float)
    H = np.array(octo(-4.1, 5.2, -4.3, 4.5, 33.2, (1.6,) * 4), float)
    for R, d in ((M, 0.13), (H, 0.15)):                                              # penché vers l'oreille droite
        R[:, 1] -= (R[:, 0] - 0.3) * d
    o.tube([A, M, H], feutre, "head", haut=lambda t: (fond(t, BETE, 1, grain=0.05), met(t, np.hypot(t.x - 0.4, t.z) < 0.35, BETE, 0)))


def treillis(o, manches_noires=False):
    """Veste et manches de toile kaki, poches à rabat ; brassard rouge aux deux bras."""
    o.pour("chest")
    px = 1.0 / o.D

    def corps(t, i, k):
        fond(t, KAKI)
        trame(t, 0.05)
        pli(t, KAKI, PLIS_TORSE)
        if i == 0:
            met(t, np.abs(t.x) < px / 2, KAKI, 1)
            tirets(t, np.abs(t.x - 0.3) < px / 2, KAKI, 4, axe="v")
        bande(t, 10.7, 11.5, KAKI, -1)
    torse(o, corps, lambda t: fond(t, KAKI))
    o.tube([octo(-4.2, 4.2, -2.95, 2.95, 23.2, (1.0,) * 4), octo(-4.05, 4.05, -2.9, 2.9, 24.7, (1.0,) * 4)], lambda t, i, k: (fond(t, KAKI, -1), met(t, t.v < 1, KAKI, 4)), "body", haut=lambda t: fond(t, KAKI, -2))

    def manche(t, i, k):
        fond(t, KAKI)
        trame(t, 0.05)
        pli(t, KAKI, PLIS_BRAS)
        if k == 0:
            t.aplat(KAKI, i=-1)
            met(t, t.v < 1, KAKI, 4)
            met(t, t.v >= t.h - 1, KAKI, 0)
        # brassard à mi-bras : plus haut, il entrait dans le gilet dès que le bras se plie (assis, en joue)
        b = (t.y > 16.7) & (t.y < 18.4)
        met(t, b, ROUGE, 2)
        met(t, b & (t.y > 18.4 - px), ROUGE, 4)
        met(t, b & (t.y < 16.7 + px), ROUGE, 0)
        met(t, (t.y <= 16.7) & (t.y > 16.7 - px), KAKI, 1)
    manches(o, manche, lambda t: fond(t, KAKI))


def gilet(o, radio=False):
    """Porte-plaques noir : quatre chargeurs, radio sur l'épaule, petit sac plat dans le dos."""
    o.pour("vest")
    px = 1.0 / o.D

    def toile(t, i, k):
        fond(t, NOIR, 0, grain=0.05)
        trame(t, 0.08)
        if i in (0, 1, 7, 3, 4, 5):
            for y in (18.7, 19.9, 21.1):
                met(t, (t.y >= y) & (t.y < y + 0.62), NOIR, 3)
                met(t, (t.y >= y) & (t.y < y + px), NOIR, 1)
                met(t, (t.y >= y) & (t.y < y + 0.62) & (np.mod(t.x, 1.0) < px), NOIR, 1)
        if i in (2, 6):
            for y in (13.7, 15.5, 17.3):
                bande(t, y, y + 0.95, NOIR, 1, dessous=NOIR)
                met(t, (np.abs(t.z + 0.6) < 0.4) & (np.abs(t.y - y - 0.47) < 0.4), FER, 0)
        met(t, (t.y < 12.3 + 2 * px) | (t.y > 22.2 - 2 * px), NOIR, 1)
    o.tube([octo(-4.98, 4.98, -3.44, 3.44, y, (0.9,) * 4) for y in (12.3, 22.2)], toile, "body", haut=lambda t: t.aplat(NOIR, i=-1), bas=lambda t: t.aplat(NOIR, i=-2))
    for s in (1, -1):
        def bretelle(t, k, s=s):
            t.aplat(NOIR, i=0)
            c = np.abs(t.x - s * 3.0)
            met(t, c > 0.85 - px, NOIR, 1)
            tirets(t, np.abs(c - 0.62) < px / 2, NOIR, 4, axe="v")
            if k == "devant":
                met(t, np.abs(t.y - 22.9) < 0.3, FER, 1)
        o.pose((s * 2.15, 22.2, -3.22), (s * 3.85, 24.45, 3.22), bretelle, "devant arriere haut " + ("droite" if s > 0 else "gauche"))
    for x in (-3.3, -1.1, 1.1, 3.3):                                                  # chargeurs dans leurs poches de toile kaki
        def poche(t, k, x=x):
            fond(t, TAN, -1 if k != "haut" else 0, grain=0.05)
            trame(t, 0.06)
            if k == "devant":
                met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), TAN, 0)
                met(t, t.y > 16.7, NOIR, 2)
                met(t, (t.y > 16.7) & (t.y < 16.7 + px), NOIR, 0)
                met(t, t.v < 1, NOIR, 5)
                met(t, (np.abs(t.x - x) < 0.22) & (t.y > 15.0) & (t.y <= 16.7), NOIR, 3)
            elif k != "haut":
                met(t, t.y > 16.7, NOIR, 1)
            else:
                t.aplat(NOIR, i=1)
        o.pose((x - 0.98, 13.0, -4.6), (x + 0.98, 17.9, -3.42), poche)

    def poste(t, k):                                                                  # radio et son antenne
        t.aplat(NOIR, i=0 if k != "haut" else 2)
        if k == "devant":
            met(t, (t.u < 1) | (t.v < 1), NOIR, 4)
            met(t, (t.y > 20.6) & (t.y < 21.5) & (np.abs(t.x + 3.05) < 0.5), UNI("#56614a"), 2)
            met(t, (t.y < 20.3) & (t.v % 3 == 0) & (np.abs(t.x + 3.05) < 0.55), NOIR, 0)
    o.pose((-3.8, 19.0, -4.35), (-2.3, 22.0, -3.42), poste)
    barre(o, "body", (-3.45, 21.9, -3.9), (-3.65, 25.3, -3.7), 0.3, 0.3, (0, 0, -1), lambda t, f: t.aplat(NOIR, i=1))

    def sac(t, k):
        fond(t, KAKI if not radio else NOIR, -1 if not radio else 0, grain=0.05)
        trame(t, 0.06)
        r = KAKI if not radio else NOIR
        if k == "arriere":
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), r, 1)
            met(t, t.v < 1, r, 5)
            for x in (-1.5, 1.5):
                met(t, np.abs(t.x - x) < 0.24, NOIR, 3)
                met(t, (np.abs(t.x - x) < 0.36) & (np.abs(t.y - 16.4) < 0.36), FER, 1)
            m = (np.abs(t.x) < 2.3) & (np.abs(t.y - 14.6) < 1.1)
            met(t, m & ((np.abs(t.x) > 2.3 - px) | (np.abs(t.y - 14.6) > 1.1 - px)), r, 1)
            if radio:                                                                 # poste de commandement : façade à boutons
                q = (np.abs(t.x) < 2.2) & (np.abs(t.y - 19.6) < 1.1)
                met(t, q, UNI("#3b4036"), 2)
                met(t, q & (np.abs(t.y - 19.9) < 0.45) & (np.abs(t.x + 0.8) < 0.9), UNI("#7d8a5a"), 2)
                for x in (0.7, 1.45):
                    met(t, np.hypot(t.x - x, t.y - 19.6) < 0.3, FER, 2)
    o.pose((-3.0, 12.9, 3.42), (3.0, 21.6, 5.05 if not radio else 5.5), sac, "arriere droite gauche haut bas")
    if radio:
        barre(o, "body", (2.4, 21.6, 4.6), (2.9, 31.5, 5.3), 0.22, 0.22, (0, 0, 1), lambda t, f: t.aplat(NOIR, i=1))
        a = len(o.f)
    else:
        o.tube([octo(-3.15, 3.15, 3.5, 5.3, 21.6, (0.3,) * 4), octo(-3.15, 3.15, 3.5, 5.3, 23.2, (0.5,) * 4)], lambda t, i, k: (fond(t, TAN, -1), trame(t, 0.08), met(t, np.abs(np.abs(t.x) - 1.5) < 0.25, NOIR, 3)), "body", haut=lambda t: fond(t, TAN, 0), bas=lambda t: t.aplat(TAN, i=-2))


def bas(o):
    px = 1.0 / o.D
    o.pour("legs")
    ceinture(o, NOIR, FER, passants=KAKI)

    def jambe(t, i, k):
        fond(t, KAKI)
        trame(t, 0.05)
        pli(t, KAKI, PLIS_JAMBE)
        ecart(t, i, KAKI)
    jambes(o, jambe)

    def poche(t, k):
        fond(t, KAKI, 0 if k != "haut" else 1)
        if k == "droite":
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), KAKI, 1)
            met(t, t.y > 9.6, KAKI, 4)
            met(t, (t.y > 9.6) & (t.y < 9.6 + px), KAKI, 1)
    poche_jambe(o, poche)

    def etui(t, k):                                                                   # étui de cuisse, vide
        t.aplat(NOIR, i=0 if k != "haut" else 2)
        if k == "droite":
            met(t, (t.u < 1) | (t.v < 1), NOIR, 4)
            met(t, np.abs(t.y - 8.7) < 0.25, NOIR, 4)
    o.pour("knees")

    def coque_(t, cx, cy):
        t.aplat(NOIR, i=0)
        met(t, t.y > cy + 1.50 - px * 1.5, NOIR, 5)
        met(t, (np.abs(t.x - cx) < 0.95) & (np.mod(t.y - cy + 0.2, 0.7) < px), NOIR, 0)
    genouillere(o, coque_, NOIR, NOIR, FER)
    o.pour("feet")

    def cuir(t, i, k):
        t.aplat(BOTTE, i=0)
        lacets(t, i, k, BOTTE, NOIR, haut=4.0)
        if k == 0:
            met(t, t.v < 1, BOTTE, 4)
        ecart(t, i, BOTTE)
    bottes(o, semelle_std(NOIR), cuir, haut=5.1)


def mains(o):
    o.pour("hands")

    def dos(t):
        m = (t.y > 12.6) & (t.y < 13.5) & (np.abs(t.z) < 1.6)
        met(t, m, NOIR, 3)
        met(t, m & (t.y > 13.5 - 1 / t.D), NOIR, 5)
    gants(o, MAILLE, dos)
    o._note()


def soldat(D=8, regard=0, chef=False):
    o = Tenue(D)
    (beret if chef else casque)(o)
    o._note()
    visage(o, regard)
    cagoule(o, MAILLE)
    treillis(o)
    o._note()
    gilet(o, radio=chef)
    o._note()
    mains(o)
    bas(o)
    o._note()
    return o


def lourd(D=8):
    """Le tireur au minigun : la carrure du démineur, en kaki et noir, écran fumé, caisse de munitions dans le dos."""
    k = _lourd
    garde = {n: getattr(k, n) for n in ("VERT", "VERT2", "IVOIRE", "NOIR", "CUIR", "OCRE", "MAILLE")}
    k.VERT, k.VERT2, k.IVOIRE, k.NOIR, k.CUIR, k.OCRE, k.MAILLE = KAKI, NOIR, Rampe("#585136", "#726a49", "#726a49", "#8b8260", base=2), NOIR, NOIR, ROUGE, MAILLE
    k.boudins.__defaults__ = (KAKI, 0)
    try:
        o = Tenue(D)
        k.casque(o)
        for f in o.f:                                                                # écran fumé, opaque
            if f[3]:
                h, w = f[2].shape[:2]
                u, v = np.meshgrid(np.arange(w), np.arange(h))
                f[2][..., :3] = hexa("#17191b") * (1.25 - 0.5 * v[..., None] / h)
                f[2][((u + v) % 37 < 4), :3] = hexa("#3b4145")
                f[2][..., 3], f[3] = 255, False
        o._note()
        o.pour("head")
        k.combinaison(o)
        o._note()
        k.plastron(o)
        o._note()
        for f in o.f:                                                                # plaque de poitrine unie, sans le dessin du Mastodonte
            if f[0] == "body" and np.allclose(f[1][:, 2], -4.75):
                h, w = f[2].shape[:2]
                u, v = np.meshgrid(np.arange(w), np.arange(h))
                m = (u > 3) & (u < w - 4) & (v > 3) & (v < h - 4)
                a = alea(u // 2, v // 2, 5)[m][:, None]
                f[2][m, :3] = KAKI(3) * np.where(a > 0.82, 1.045, np.where(a < 0.18, 0.955, 1))
                f[2][(np.abs(v - h * 0.36) < 1) & (u > 3) & (u < w - 4), :3] = KAKI(1)
                f[2][(np.abs(v - h * 0.36 - 1) < 1) & (u > 3) & (u < w - 4), :3] = KAKI(4)
        px = 1.0 / o.D
        o.pour("vest")

        def brassard(t, i, n):
            met_ = (t.y > -99)
            t.aplat(ROUGE, i=0)
            met(t, t.v < 1, ROUGE, 4)
            met(t, t.v >= t.h - 1, ROUGE, 0)
        a = len(o.f)
        o.tube([octo(3.72, 9.92, -3.55, 3.55, y, (0, 0.85, 0.85, 0)) for y in (16.9, 18.4)], brassard, "right_arm", haut=lambda t: t.aplat(ROUGE, i=-1), bas=lambda t: t.aplat(ROUGE, i=-2), sans=(5, 6, 7))
        o.double(a)

        def caisse(t, c):                                                             # réserve de cartouches
            t.aplat(KAKI, i=-1 if c != "haut" else 0)
            if c == "arriere":
                met(t, (t.u < 2) | (t.u >= t.w - 2) | (t.v < 2) | (t.v >= t.h - 2), KAKI, 1)
                met(t, (t.u == 2) | (t.v == 2), KAKI, 5)
                for y in (14.4, 17.4):
                    met(t, np.abs(t.y - y) < 0.35, NOIR, 3)
                    met(t, (np.abs(t.y - y) < 0.5) & (np.abs(np.abs(t.x) - 2.2) < 0.4), FER, 2)
                m = (np.abs(t.x) < 1.7) & (np.abs(t.y - 15.9) < 0.75)
                met(t, m, TAN, 1)
                met(t, m & (t.v % 3 == 0) & (np.abs(t.x) < 1.4), NOIR, 2)
        o.pose((-4.3, 11.8, 5.0), (4.3, 19.4, 8.0), caisse, "arriere droite gauche haut bas")
        B = [(4.3, 13.0, 6.5), (6.6, 12.0, 4.6), (7.4, 11.4, 1.6), (7.0, 11.2, -1.6)]   # bande de cartouches vers l'arme
        for a_, b_ in zip(B, B[1:]):
            barre(o, "body", a_, b_, 1.15, 0.35, (0.4, 1, 0.2), lambda t, f: (t.aplat(FER, i=-1), met(t, t.v % 3 == 0, UNI("#a07a35"), 2), met(t, t.v % 3 == 1, UNI("#7c5c26"), 2)), bouts=False)
        o._note()
        o.pour("hands")
        gants(o, NOIR, None)
        o._note()
        k.bas(o)
        o._note()
    finally:
        for n, v in garde.items():
            setattr(k, n, v)
        k.boudins.__defaults__ = (garde["VERT"], 0)
    return o


# ---------------------------------------------------------------------------------- matière : camouflage, tissage, maille, terre
def _champ(P, taille, g):
    """Bruit doux dans l'espace (continu d'une face à l'autre) : 0 à 1."""
    q = P / taille
    b = np.floor(q)
    f = q - b
    f = f * f * (3 - 2 * f)
    b = b.astype(int)
    s = 0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                a = alea(b[..., 0] + i + 57 * (b[..., 2] + k), b[..., 1] + j, g)
                s = s + a * np.where(i, f[..., 0], 1 - f[..., 0]) * np.where(j, f[..., 1], 1 - f[..., 1]) * np.where(k, f[..., 2], 1 - f[..., 2])
    return s


def matieres(o, cagoule=True):
    """Dernière couche, posée d'après la place de chaque point dans l'espace : trois teintes de camouflage dans les kakis (l'allure reste kaki de loin),
    toile tissée, cagoule tricotée, nylon des sangles, terre séchée sur les bottes et les genoux, poussière sur ce qui regarde le ciel."""
    for f in o.f:
        if f[3]:
            continue
        q, im = f[1], f[2]
        h, w = im.shape[:2]
        u, v = np.meshgrid(np.arange(w), np.arange(h))
        a, b = ((u + 0.5) / w)[..., None], ((v + 0.5) / h)[..., None]
        P = (q[0] * (1 - a) + q[3] * a) * (1 - b) + (q[1] * (1 - a) + q[2] * a) * b
        n = np.cross(q[1] - q[0], q[3] - q[0]) + np.cross(q[3] - q[2], q[1] - q[2])
        n = -n / max(np.linalg.norm(n), 1e-9)
        c = im[..., :3]
        r, g, bl = c[..., 0], c[..., 1], c[..., 2]
        mx, mn = c.max(-1), c.min(-1)
        peau = f[0] == "head" and abs(q[:, 2] + 4).max() < 1e-6
        if peau:
            continue
        kaki = (r > g) & (g > bl) & (mx - mn > 0.22 * mx) & (r - g < 0.16 * mx) & (mx > 34)
        noir = (mx - mn <= 0.24 * mx) & (mx < 112)
        cuir = ~kaki & ~noir & (mx < 100) & (r < 1.6 * bl + 6)
        # camouflage : blocs de 2 points, trois teintes tirées du même champ
        B = np.floor(P * 4) / 4
        B[..., 0] = np.abs(B[..., 0])
        m1 = 0.62 * _champ(B, 2.9, 71) + 0.38 * _champ(B, 1.15, 72)
        m2 = 0.62 * _champ(B + 31, 2.5, 73) + 0.38 * _champ(B, 0.9, 74)
        m3 = 0.6 * _champ(B + 77, 2.2, 75) + 0.4 * _champ(B, 0.8, 76)
        k = np.ones(c.shape)
        k[m1 > 0.60] = (0.70, 0.79, 0.66)                                            # vert olive
        k[m2 > 0.625] = (0.66, 0.57, 0.47)                                           # brun terre
        k[m3 > 0.70] = (1.20, 1.17, 1.13)                                            # sable
        c[kaki] = (c * k)[kaki]
        # toile : fils croisés ; nylon : côtes en biais ; maille de la cagoule : chevrons
        fil = np.where((u + v) % 2 == 0, 0.955, 1.03) * (1 + 0.05 * (alea(u, v, 91) - 0.5) * 2)
        c[kaki] *= fil[kaki][:, None]
        nylon = np.where((u + 2 * v) % 4 == 0, 0.90, 1.02) * (1 + 0.07 * (alea(u, v, 92) - 0.5) * 2)
        tete = f[0] == "head"
        dure = (P[..., 1] > 30) & (P[..., 2] < -4.7) | (np.abs(P[..., 0]) > 4.29)       # lunettes, protections d'oreilles
        if tete and not cagoule:
            nylon = np.ones((h, w))
        elif tete:
            nylon = np.where(dure, 1.0,  np.where((v + np.where(u % 4 < 2, u % 2, 1 - u % 2)) % 3 == 0, 0.74, 1.10) * np.where(u % 4 == 3, 0.80, 1.0))
        c[noir] *= nylon[noir][:, None]
        if cuir.any():
            c[cuir] *= (1 + 0.16 * (_champ(P, 0.7, 93) - 0.5) * 2)[cuir][:, None]
        # usé : le haut des pièces dures et des sangles accroche la lumière, par endroits
        bord = (v == 0) & (_champ(P, 1.3, 94) > 0.52)
        c[noir & bord & (not tete)] = c[noir & bord & (not tete)] * 1.22 + 7
        # lumière du ciel, terre
        y = P[..., 1]
        l = 1.0 + 0.055 * (y - 14) / 14 + (0.07 if n[1] > 0.6 else -0.10 if n[1] < -0.6 else 0)
        c *= l[..., None]
        T = 0.55 * _champ(P, 1.7, 95) + 0.45 * _champ(P, 0.55, 96)
        boue = np.clip((3.4 - y) / 3.4, 0, 1) * 0.86 + np.where((np.abs(y - 7.0) < 1.7) & (n[2] < -0.5), 0.36, 0) + 0.18 * np.clip((9 - y) / 9, 0, 1)
        m = np.clip((boue - T * 0.95) * 5, 0, 1) * (0.55 + 0.35 * alea(u, v, 97))
        terre = np.array([112.0, 84.0, 52.0]) * (0.75 + 0.45 * alea(u // 2, v // 2, 98))[..., None]
        m = np.where(y < 12.5, m, 0)[..., None]
        c[:] = c * (1 - m) + terre * m
        p = 0.20 * np.clip((_champ(P, 1.4, 99) - 0.35) * 2, 0, 1) if n[1] > 0.6 else 0.05 * np.clip((_champ(P, 1.1, 99) - 0.45) * 3, 0, 1)
        p = np.where(peau, 0, p)[..., None] if np.ndim(p) else np.zeros((h, w, 1))
        c[:] = c * (1 - p) + np.array([158.0, 136.0, 96.0]) * p
    return o


TENUES = {n: (lambda f=f, n=n: matieres(f(), n != "lourd")) for n, f in {"soldat": lambda: soldat(regard=0), "soldat2": lambda: soldat(regard=1), "chef": lambda: soldat(regard=1, chef=True),
                                                     "lourd": lourd}.items()}
