"""Le Bélier (épique) : police d'intervention, premier à entrer. Casque noir à cornes de bélier au pochoir, visière relevée, bande bleue, épaulières, bélier de porte dans le dos."""
import numpy as np

from patrons import *
from tissus import *

NOIR = Rampe("#0c0d0f", "#17181b", "#23252a", "#31343a", "#474b53", "#686e78", base=3)
ARDO = Rampe("#1a1e24", "#2a3038", "#3d454f", "#525c68", "#6d7885", "#929daa", base=3)
BLEU = Rampe("#0f2a5c", "#1a4390", "#2a62c4", "#4d86e0", "#86b0f2", base=2)
BLANC = Rampe("#8d949b", "#b9c0c6", "#dfe4e8", "#f6f8f9", base=2)
MAILLE = Rampe("#0e0f11", "#191a1d", "#26282c", "#383b41", "#50545b", base=2)


def corne(t, a, cx, cy, sens):
    """Corne de bélier au pochoir : large à la base, elle s'enroule en s'amincissant ; des anneaux en travers."""
    x, y = (a - cx) * sens, t.y - cy
    d, n_ = np.full(t.i.shape, 9.0), np.zeros(t.i.shape)
    for n in np.linspace(0, 1, 90):
        an = np.radians(150 - 470 * n)
        r = 1.42 - 1.12 * n
        k = np.hypot(x - r * np.cos(an), y - r * np.sin(an)) - (0.46 - 0.36 * n)
        n_ = np.where(k < d, n, n_)
        d = np.minimum(d, k)
    m = d < 0
    met(t, m, BLANC, 2)
    met(t, m & (np.mod(n_ * 15, 1) < 0.24) & (n_ < 0.80), BLANC, 0)
    met(t, m & ~np.roll(m, -1, 0), BLANC, 1)



def casque(o):
    o.pour("head")
    px = 1.0 / o.D
    B = rond12(5.22, 2.75, 4.40, 0)
    B[:, 1] = [29.95, 29.95, 29.5, 26.7, 25.7, 25.5, 25.5, 25.5, 25.5, 25.7, 26.7, 29.5]

    def peinture(t, mur, k):
        fond(t, NOIR, 0, grain=0.04)
        if k == 0:
            met(t, t.v >= t.h - 4, MAILLE, 2)
            met(t, t.v == t.h - 4, NOIR, 5)
            m = (t.y > 30.05) & (t.y < 30.75)                                        # la bande bleue
            met(t, m, BLEU, 2)
            met(t, m & (t.y > 30.75 - px), BLEU, 3)
            met(t, m & (t.y < 30.05 + px), BLEU, 0)
            if mur in ("droite", "gauche"):
                corne(t, t.z, 0.45, 28.0, -1)
            if mur == "arriere":
                bande(t, 26.7, 27.3, ARDO, 0, dessous=NOIR)
                met(t, (np.abs(t.x) < 0.6) & (np.abs(t.y - 27.0) < 0.45), FER, 2)
                met(t, (np.abs(t.x) < 0.3) & (np.abs(t.y - 27.0) < 0.2), NOIR, 0)
    coque(o, B, [rond12(5.06, 2.70, 4.32, 31.0), rond12(4.62, 2.4, 4.24, 32.25), rond12(3.72, 1.75, 3.15, 33.25), rond12(2.15, 0.95, 1.80, 33.95)], peinture, lambda t: fond(t, NOIR, 0, grain=0.04), levre="#0e0f11")
    # visière épaisse, relevée au-dessus du front : trois pans, verre bleuté, cadre noir
    P = lambda x, h, z: (x, 30.75 + h * 0.93, z - h * 0.52)

    def verre(t):
        t.im[..., :3] = hexa("#9cc3dd")
        t.im[..., 3] = 60
        b = (t.v >= t.h - 2)
        t.im[b, :3], t.im[b, 3] = hexa("#2d4a5e"), 150
        r = ((t.u + t.v) % 23 < 3) & ~b
        t.im[r, :3], t.im[r, 3] = hexa("#eef7fc"), 120

    def monture(t):
        t.aplat(NOIR, i=-1)
        met(t, t.v < 1, NOIR, 5)
        met(t, t.v >= t.h - 1, NOIR, 0)
        met(t, (np.abs(np.abs(t.x) - 2.6) < px) & (t.v == t.h // 2), FER, 3)
    for h0, h1, f, v in ((0.0, 0.55, monture, False), (0.55, 2.55, verre, True), (2.55, 3.05, monture, False)):
        o.face([P(3.0, h1, -5.35), P(3.0, h0, -5.35), P(-3.0, h0, -5.35), P(-3.0, h1, -5.35)], lambda t, f=f: (setattr(t, "s", t.x), f(t))[1], "head", verre=v)
        for s in (1, -1):
            q = [P(s * 5.45, h1, -3.1), P(s * 5.45, h0, -3.1), P(s * 3.0, h0, -5.35), P(s * 3.0, h1, -5.35)]
            o.face(q if s > 0 else q[::-1], lambda t, f=f: (setattr(t, "s", t.x), f(t))[1], "head", verre=v)
    o._note()
    a = len(o.f)
    o.pose((5.0, 29.0, -3.5), (5.55, 31.2, -1.6), lambda t, k: (t.aplat(NOIR, i=-1), met(t, t.v < 1, NOIR, 5), met(t, (k == "droite") & (np.hypot(t.z + 2.55, t.y - 30.1) < 0.5), FER, 2), met(t, (k == "droite") & (np.hypot(t.z + 2.55, t.y - 30.1) < 0.2), FER, 0)), "droite devant arriere haut bas", "head")
    o.double(a)


def veste(o):
    o.pour("chest")
    px = 1.0 / o.D

    def corps(t, i, k):
        fond(t, NOIR)
        trame(t, 0.05)
        pli(t, NOIR, PLIS_TORSE)
        met(t, t.y < 10.95, NOIR, 0)
    torse(o, corps, lambda t: fond(t, NOIR))
    o.tube([octo(-4.2, 4.2, -3.0, 3.0, 23.0, (1.0,) * 4), octo(-4.0, 4.0, -2.95, 2.95, 24.6, (1.0,) * 4)], lambda t, i, k: (fond(t, NOIR, 0), met(t, t.v < 1, NOIR, 5)), "body", haut=lambda t: fond(t, NOIR, -1))

    def manche(t, i, k):
        fond(t, NOIR)
        trame(t, 0.05)
        pli(t, NOIR, PLIS_BRAS)
        if k == 0:
            t.aplat(ARDO, i=-1)
            met(t, t.v < 1, ARDO, 4)
            met(t, t.v >= t.h - 1, ARDO, 0)
        if k == 1 and i in (1, 2, 3):                                                # avant-bras renforcé
            m = (t.y > 14.3) & (t.y < 17.2)
            met(t, m, ARDO, 2)
            met(t, m & (np.mod(t.y, 0.75) < px), ARDO, 1)
            met(t, m & (t.y > 17.2 - px), ARDO, 4)
    manches(o, manche, lambda t: fond(t, NOIR))


def gilet(o):
    o.pour("vest")
    px = 1.0 / o.D

    def toile(t, i, k):
        fond(t, ARDO, -1)
        trame(t, 0.06)
        m = (t.y > 20.0) & (t.y < 20.95)
        met(t, m, BLEU, 2)
        met(t, m & (t.y > 20.95 - px), BLEU, 3)
        met(t, m & (t.y < 20.0 + px), BLEU, 0)
        if i in (0, 1, 7, 4):
            for y in (18.6,):
                bande(t, y, y + 0.6, ARDO, 0, dessous=ARDO)
                met(t, (t.y >= y) & (t.y < y + 0.6) & (np.mod(t.x, 1.05) < px), ARDO, 0)
        if i in (2, 6):
            for y in (13.6, 15.4, 17.2):
                bande(t, y, y + 1.0, NOIR, 0, dessous=ARDO)
        met(t, (t.y < 12.2 + 2 * px) | (t.y > 22.3 - 2 * px), NOIR, 1)
    o.tube([octo(-5.05, 5.05, -3.52, 3.52, y, (0.9,) * 4) for y in (12.2, 22.3)], toile, "body", haut=lambda t: t.aplat(ARDO, i=-2), bas=lambda t: t.aplat(ARDO, i=-3))

    def gorge(t, i, k):                                                              # col de protection bas
        fond(t, ARDO, -1)
        met(t, t.v < 1, ARDO, 4)
        met(t, t.v >= t.h - 1, NOIR, 1)
        tirets(t, t.v == 3, ARDO, 5)
    o.tube([octo(-4.6, 4.6, -3.55, 3.6, 22.3, (1.0,) * 4), octo(-5.1, 5.1, -4.05, 4.15, 24.55, (1.3,) * 4)], gorge, "body")
    o.tube([octo(-4.6, 4.6, -3.60, 3.70, 24.55, (1.1,) * 4), octo(-5.1, 5.1, -4.05, 4.15, 24.56, (1.3,) * 4)], lambda t, i, k: t.aplat(ARDO, i=0), "body")
    for x in (-3.02, 0.0, 3.02):
        def poche(t, k, x=x):
            fond(t, NOIR, 0 if k != "haut" else 1)
            if k == "devant":
                met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), NOIR, 1)
                met(t, t.y > 16.3, NOIR, 2)
                met(t, t.v < 1, NOIR, 5)
                met(t, (t.y > 16.3) & (t.y < 16.3 + px), NOIR, 0)
                met(t, (np.abs(t.x - x) < 0.3) & (t.y > 15.3), ARDO, 3)
                met(t, (np.abs(t.x - x) < px) & (np.abs(t.y - 15.65) < px), FER, 3)
        o.pose((x - 1.36, 12.9, -4.85), (x + 1.36, 17.9, -3.5), poche)

    def bavette(t, k):
        fond(t, ARDO, -1)
        trame(t, 0.06)
        met(t, (t.u < 2) | (t.u >= t.w - 2) | (t.v >= t.h - 2), NOIR, 2)
        for y in (11.2, 10.2, 9.2):
            tirets(t, ligne_y(t, y) & (t.u > 2) & (t.u < t.w - 3), ARDO, 4)
    o.pose((-2.45, 8.6, -3.55), (2.45, 12.4, -2.88), bavette)

    def dur(t, i, k):                                                                # épaulières dures, bord caoutchouc, liseré bleu
        fond(t, ARDO, 0, grain=0.03)
        met(t, t.y < 20.55, NOIR, 2)
        met(t, (t.y >= 20.55) & (t.y < 20.55 + 2 * px), BLEU, 2)
        met(t, ligne_y(t, 22.5), ARDO, 1)
        met(t, ligne_y(t, 22.5 + px), ARDO, 5)
        met(t, (k == 2) & (t.v < 1), ARDO, 5)
        met(t, (i in (1, 3)) & (np.abs(t.y - 23.4) < px) & (np.abs(t.u - t.w // 2) < 1), FER, 3)
    epaules(o, dur, large=9.05, prof=2.98, r="#101113", sangle=lambda t, i, k: (t.aplat(NOIR, i=-1), met(t, t.v < 1, NOIR, 4), met(t, (i == 2) & (np.abs(t.z) < 0.4), FER, 1)))

    # le bélier de porte : fût d'acier noir, deux poignées, bague bleue
    def fut(t):
        t.aplat(NOIR, i=0)
        met(t, (t.k > 0.86) | (t.k < 0.10), FER, 1)
        met(t, (t.k > 0.70) & (t.k < 0.77), BLEU, 2)
        met(t, (t.u == 1), NOIR, 5)
    cylindre(o, "body", (0, 12.9, 4.62), (0, 21.6, 4.62), 1.05, fut, lambda t: (t.aplat(FER, i=-1), met(t, np.hypot(t.u + 0.5 - t.w / 2, t.v + 0.5 - t.h / 2) < 2, FER, 0)), sans=(3,))
    for y in (14.9, 18.0):
        o.pose((-0.35, y, 5.6), (0.35, y + 1.3, 6.15), lambda t, k: (t.aplat(MAILLE, i=0), met(t, t.v % 2 == 0, MAILLE, 1)), "arriere droite gauche haut bas")
    for y in (13.7, 20.2):
        o.pose((-1.9, y, 3.5), (1.9, y + 0.6, 3.95), lambda t, k: (t.aplat(ARDO, i=0), met(t, t.v < 1, ARDO, 5)), "arriere haut bas droite gauche")


def bas(o):
    px = 1.0 / o.D
    o.pour("legs")
    ceinture(o, NOIR, FER)

    def jambe(t, i, k):
        fond(t, NOIR)
        trame(t, 0.05)
        pli(t, NOIR, PLIS_JAMBE)
        if i == 0:                                                                   # plastron de cuisse souple
            m = (np.abs(t.x - 2.2) < 1.35) & (t.y > 9.0) & (t.y < 11.6)
            met(t, m, ARDO, 2)
            met(t, m & ((np.abs(t.x - 2.2) > 1.35 - px) | (t.y < 9.0 + px)), ARDO, 1)
            tirets(t, m & (np.abs(t.y - 10.3) < px / 2), ARDO, 5)
        ecart(t, i, NOIR)
    jambes(o, jambe)

    def poche(t, k):
        fond(t, NOIR, 0 if k != "haut" else 1)
        if k == "droite":
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), NOIR, 1)
            met(t, t.y > 9.5, ARDO, 2)
            met(t, (t.y > 9.5) & (t.y < 9.5 + px), NOIR, 0)
    poche_jambe(o, poche)
    o.pour("knees")

    def coque_(t, cx, cy):
        t.aplat(ARDO, i=0)
        met(t, t.y > cy + 1.50 - px * 1.5, ARDO, 5)
        met(t, (np.abs(t.x - cx) < 0.9) & (np.abs(t.y - cy) < 0.22), BLEU, 2)
        met(t, (np.abs(t.x - cx) < 0.9) & (np.abs(t.y - cy + 0.45) < px), ARDO, 1)
    genouillere(o, coque_, ARDO, NOIR, FER)
    o.pour("feet")

    def cuir(t, i, k):
        t.aplat(MAILLE, i=0)
        lacets(t, i, k, MAILLE, ARDO, haut=2.9)
        if k == 0:
            met(t, t.v < 1, MAILLE, 4)
        ecart(t, i, NOIR)
    bottes(o, semelle_std(MAILLE), cuir, haut=5.1)

    def tibia(t):                                                                    # protège-tibia
        t.aplat(ARDO, i=0)
        met(t, t.v < 1, ARDO, 5)
        met(t, (t.v >= t.h - 1) | (t.u < 1) | (t.u >= t.w - 1), ARDO, 1)
        met(t, np.abs(t.u + 0.5 - t.w / 2) < 1, ARDO, 4)
    genou_a(o, -2.42, -2.95, 2.95, 5.15, 0.62, 3.84, tibia, ARDO)


def tenue(D=8):
    o = Tenue(D)
    casque(o)
    cagoule(o, MAILLE)
    for f in (veste, gilet):
        f(o)
        o._note()
    o.pour("hands")

    def dos(t):
        m = (t.y > 12.6) & (t.y < 13.5) & (np.abs(t.z) < 1.6)
        met(t, m, ARDO, 3)
        met(t, m & (t.y > 13.5 - 1 / t.D), ARDO, 5)
        met(t, m & (np.mod(t.z + 2, 1) < 1 / t.D), ARDO, 0)
    gants(o, MAILLE, dos)
    o._note()
    bas(o)
    o._note()
    return o
