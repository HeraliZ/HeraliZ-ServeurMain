"""Les six tenues façon DayZ (24/12) : Citadin, Sentinelle, Vipère, Bélier, Ours, Titan. Vêtements et matériel réels, dessins et matières à nous. Aucun texte, aucune lumière."""
import math

import numpy as np

from aides import alea
from base import mat
from tenue import Tenue
from tenues import D_, VISAGE, uni_


def drap(nom, c, **k):
    return lambda A: mat(A, nom, "drap", c, **k)


def peint(nom, c, part=0.12, **k):
    return lambda A: mat(A, nom, "peint_rouille", c, part, **dict(dict(crasse=0.6, taille=1.1, usure=0.55, coulures=0.2), **k))


CREUX = uni_("creux_dz", (0.010, 0.009, 0.008), rug=0.9, crasse=0.0)
METAL = lambda A: mat(A, "metal_dz", "acier", val=0.50, sat=0.3, rouille=0.15, usure=0.9, crasse=0.7)
PEAU = uni_("peau_dz", (0.300, 0.180, 0.110), rug=0.7, crasse=0.5, grain=0.10)
PI2 = 2 * math.pi


# ------------------------------------------------------------------------------------------------- visage
def _face():
    from PIL import Image
    return np.asarray(Image.open(VISAGE.format(0)).convert("RGB").crop((126, 150, 877, 901)).resize((256, 256), Image.LANCZOS)).astype(float)


def regard(x0, x1, y0, y1, fente=None, ombre=(29.6, 27.0), clair=0.72, petit=0.86, large=3.05, paupiere=27.84, cou=None):
    """Yeux de la nouvelle tête, plus petits et dans l'ombre. fente = (bas, haut) : seul ce trait est découvert, le reste garde le tissu cuit ; ombre = (y noir, y clair) sous le casque."""
    def f(w, h, base):
        F = _face()
        yy, xx = np.mgrid[0:h, 0:w]
        x = x1 - (xx + 0.5) / w * (x1 - x0)
        y = y1 - (yy + 0.5) / h * (y1 - y0)
        cx, cy = 1.73, 27.58
        s = np.where(x > 0, 1, -1)
        X, Y = s * (cx + (np.abs(x) - cx) / petit), cy + (y - cy) / petit
        u = np.clip(((4 - X) / 8 * 256).astype(int), 0, 255)
        v = np.clip(((32 - Y) / 8 * 256).astype(int), 0, 255)
        a = F[v, u] * clair
        k = np.clip((ombre[0] - y) / max(0.1, ombre[0] - ombre[1]), 0, 1)
        a = a * (0.28 + 0.72 * k)[..., None]
        if paupiere:                                                          # paupières mi-closes : le haut de l'œil disparaît dans l'ombre
            a = a * np.where(y > paupiere, np.clip(1 - (y - paupiere) / 0.16, 0.42, 1), 1.0)[..., None]
        if cou:
            a = np.where((y < 26.2)[..., None], np.array(cou, float), a)
        if fente:
            b, h_ = fente
            r = 0.42
            qx = np.maximum(np.abs(x) - large + r, 0)
            qy = np.maximum(np.maximum(b + r - y, y - h_ + r), 0)
            d = r - np.sqrt(qx * qx + qy * qy)
            d = np.where((qx == 0) & (qy == 0), np.minimum(np.minimum(y - b, h_ - y), large - np.abs(x)), d)
            a = a * np.clip(0.30 + d / 0.60, 0.30, 1)[..., None]
            a = np.where((d > 0)[..., None], a, base * np.where((d > -0.26) & (d <= 0), 0.58, 1.0)[..., None])
        return np.clip(a, 0, 255).astype(np.uint8)
    return f


def _cote(w, h, angle, cou=None):
    from PIL import Image
    a = np.asarray(Image.open(VISAGE.format(angle)).convert("RGB").crop((126, 150, 877, 901)).resize((w, h), Image.LANCZOS)).astype(float)
    y = 31.6 - (np.mgrid[0:h, 0:w][0] + 0.5) / h * 8
    a = a * (0.30 + 0.55 * np.clip((29.2 - y) / 1.6, 0, 1))[..., None]
    if cou:
        a = np.where((y < 26.2)[..., None], np.array(cou, float), a)
    return np.clip(a, 0, 255).astype(np.uint8)


def tete_nue(t, ombre=(29.6, 26.6), clair=0.80, petit=0.90, paupiere=27.84, cou=None):
    t.anneaux("tete", "tete", [(23.6, -3.98, 3.98, -3.98, 3.98, 0), (31.6, -3.98, 3.98, -3.98, 3.98, 0)], PEAU, bouts="")
    t.images["tete_0_0"] = regard(-4, 4, 23.6, 31.6, None, ombre, clair, petit, paupiere=paupiere, cou=cou)
    t.images["tete_0_2"] = lambda w, h: _cote(w, h, 90, cou)
    t.images["tete_0_6"] = lambda w, h: _cote(w, h, -90, cou)
    if cou:                                                                    # derrière et en bas : ombre du tissu enroulé, jamais un coin de peau
        t.images["tete_0_4"] = lambda w, h: np.zeros((h, w, 3), np.uint8) + np.array(cou, np.uint8)


def cagoule(t, m, fente=(26.85, 28.35), ombre=(29.6, 27.2), force=0.24):
    t.anneaux("cagoule", "tete", [(22.4, -3.6, 3.6, -3.6, 3.8, 1.0), (24.2, -4.35, 4.35, -4.4, 4.35, 0.70), (28.0, -4.4, 4.4, -4.45, 4.4, 0.70), (31.4, -4.35, 4.35, -4.4, 4.35, 0.70)], m, bouts="", biseau=0.45,
              plis=dict(force=force, pas=1.7, etire=2.6, biais=0.2, graine=4, zones=((24.0, 1.6, 0.8),), fond=0.4))
    t.images["cagoule_1_0"] = regard(-3.67, 3.67, 24.2, 28.0, fente, ombre, 0.62, 0.78, 2.85)
    t.images["cagoule_2_0"] = regard(-3.67, 3.67, 28.0, 31.4, fente, ombre, 0.62, 0.78, 2.85)


# ------------------------------------------------------------------------------------------------- casques
def casque_f(yt=33.75, rx=5.25, zf=5.27, zb=5.32, dev=29.05, oreille=26.9, nuque=26.8, visiere=0.70, large=4.0, evase=0.05, a0=46, a1=62):
    """Coque de casque : assez carrée en plan et pleine en haut pour couvrir le cube de la tête (coins à 4, 32, 4), ronde partout ailleurs."""
    def f(t, a):
        ca, sa = math.cos(a), math.sin(a)
        d = abs(math.degrees(math.atan2(sa, ca)))
        k = min(1, max(0, (d - a0) / (a1 - a0)))
        k = k * k * (3 - 2 * k)
        b = dev + (oreille - dev) * k + (nuque - oreille) * max(0, (d - 110) / 70)
        y = b + (yt - b) * math.sin(math.radians(90 * t)) ** 0.92
        ye = 29.3
        r = 1.0 + evase * max(0, ye - y) / 2.4 if y <= ye else (1 - min(1, (y - ye) / (yt - ye)) ** 3.7) ** (1 / 2.35)
        m = (abs(sa) ** large + abs(ca) ** large) ** (-1 / large)
        v = visiere * max(0, 1 - t / 0.16) ** 1.2 * max(0, ca) ** 2.6
        return (sa * m * rx * r, y - 0.10 * v, -ca * m * ((zf if ca > 0 else zb) * r + v))
    return f


TS = (0.0, 0.10, 0.36, 0.56, 0.74, 0.90)


def jugulaire(o, A, m, x=4.45, z=-4.62):
    """Deux brins de sangle qui se rejoignent à la boucle, mentonnière."""
    for z0 in (-2.0, 1.6):
        o.tube([(x, 27.3, z0), (x + 0.02, 25.9, z0 * 0.45 - 0.9), (x - 0.02, 24.9, -2.5)], 0.20, m(A), 8)
    o.b((x - 0.25, 24.5, -2.95), (x + 0.16, 25.3, -2.1), CREUX(A), 0.10, 2)
    o.tube([(x - 0.05, 24.8, -2.6), (x - 0.75, 24.2, -4.1), (2.6, 23.85, z), (0, 23.75, z - 0.05), (-2.6, 23.85, z), (-x + 0.75, 24.2, -4.1), (-x + 0.05, 24.8, -2.6)], 0.24, m(A), 8)


def casque_housse(t, m, bandeau, cuir):
    """Casque de fantassin : housse de toile froissée, bandeau élastique, petites fentes, jugulaire, mousses."""
    f = casque_f()
    t.coque("casque", "tete", f, TS, 16, m, plis=dict(force=0.42, pas=1.5, etire=1.7, biais=0.5, graine=6, fond=0.75))
    g = casque_f(rx=4.8, zf=4.85, zb=4.9, visiere=0.35)

    def d(o, A):
        b = bandeau(A)
        P = [f(0.33, PI2 * i / 90) for i in range(90)]
        for dy in (-0.27, 0.0, 0.27):
            o.tube([(x * 1.022, y + dy, z * 1.022) for x, y, z in P], 0.21, b, 8, ferme=True)
        P = [f(0.015, PI2 * i / 120) for i in range(120)]
        o.tube([(x * 1.005, y + 0.10, z * 1.005) for x, y, z in P], 0.17, m(A), 8, ferme=True)       # ourlet de la housse
        P = [g(0.0, PI2 * i / 120) for i in range(120)]
        o.tube([(x, y + 0.05, z) for x, y, z in P], 0.40, CREUX(A), 8, ferme=True)
        r = alea("housse")
        for _ in range(16):
            a, q = r.uniform(0, 6.28), r.uniform(0.25, 0.72)
            x, y, z = f(q, a)
            u = (math.cos(a), 0, math.sin(a))
            o.cyl((x * 1.012 - 0.42 * u[0], y - 0.05, z * 1.012 - 0.42 * u[2]), (x * 1.012 + 0.42 * u[0], y + 0.05, z * 1.012 + 0.42 * u[2]), 0.055, CREUX(A), 6)
        jugulaire(o, A, cuir)
    D_(t, "tete", d)


# ------------------------------------------------------------------------------------------------- vêtements
def manches(t, m, large=0.0, pl=None):
    p = dict(force=0.62, pas=1.9, etire=2.4, biais=0.35, graine=3, zones=((18.4, 2.6, 0.75), (14.8, 1.6, 0.65), (22.8, 1.6, 0.25)), fond=0.35)
    p.update(pl or {})
    e = large
    t.anneaux("manche", "bras", [(13.7, 3.90, 8.10, -2.10, 2.10, 0.8), (15.5, 3.65 - e, 8.40 + e, -2.45 - e, 2.40 + e, 0.9), (18.3, 3.80 - e, 8.25 + e, -2.30 - e, 2.30 + e, 0.9), (21.2, 3.62, 8.50 + e, -2.55 - e, 2.50 + e, 1.0), (24.3, 3.75, 8.10 + e, -2.25 - e, 2.25 + e, 1.0)], m,
              bouts="1", biseau=0.45, plis=p)


def mains(t, m=PEAU, ep=0.0, poignet=None):
    e = ep
    t.anneaux("main", "bras", [(11.7, 4.15 - e, 7.85 + e, -1.85 - e, 1.85 + e, 0.6), (14.1, 4.05 - e, 7.95 + e, -1.95 - e, 1.95 + e, 0.6)], m, bouts="0", biseau=0.25)

    def d(o, A):
        for x in (5.05, 6.0, 6.95):
            o.b((x - 0.06, 11.6, -1.92 - e), (x + 0.06, 12.9, -1.80 - e), CREUX(A), 0.02, 1)
        if poignet:
            o.b((3.95 - e, 13.2, -2.05 - e), (8.05 + e, 13.9, 2.05 + e), poignet(A), 0.12, 2)
    D_(t, "bras", d)


def jambes(t, m, bas=3.2, pl=None, large=0.0):
    p = dict(force=0.62, pas=2.1, etire=2.5, biais=-0.30, graine=8, zones=((6.4, 2.4, 0.70), (3.9, 1.8, 0.85), (11.2, 1.5, 0.35)), fond=0.35)
    p.update(pl or {})
    e = large
    t.anneaux("pantalon", "jambe", [(bas, 0.15, 4.15, -2.25, 2.25, 0.8), (4.8, 0.03, 4.45 + e, -2.55 - e, 2.50 + e, 0.9), (6.6, 0.08, 4.25 + e, -2.38 - e, 2.35 + e, 0.9), (9.3, 0.03, 4.55 + e, -2.58 - e, 2.55 + e, 1.0), (12.1, 0.05, 4.30 + e, -2.40, 2.40, 0.9)], m,
              bouts="", biseau=0.45, plis=p)


def bottes(t, m, semelle, haut=4.0, lacet=None, bout=None):
    t.anneaux("botte", "jambe", [(0.7, 0.0, 4.35, -3.75, 2.60, 1.0), (1.7, 0.02, 4.33, -3.60, 2.58, 1.0), (2.7, 0.10, 4.25, -2.55, 2.45, 0.8), (haut, 0.12, 4.22, -2.35, 2.40, 0.8)], m, bouts="1", biseau=0.35,
              plis=dict(force=0.26, pas=1.0, etire=2.6, biais=0.1, graine=9, zones=((2.6, 1.1, 0.9),), fond=0.25))
    t.anneaux("semelle", "jambe", [(0.0, -0.05, 4.42, -3.92, 2.75, 1.0), (0.95, -0.05, 4.42, -3.92, 2.75, 1.0)], semelle, bouts="", biseau=0.12)

    def d(o, A):
        for k in range(8):
            o.b((-0.12, 0.0, -3.6 + 0.8 * k), (4.5, 0.34, -3.28 + 0.8 * k), CREUX(A), 0.04, 1)
        la = (lacet or CREUX)(A)
        for k in range(int((haut - 1.7) / 0.42)):
            y = 1.85 + 0.42 * k
            z = -3.72 + min(1.15, 1.05 * (y - 1.6)) if y < 2.7 else -2.66 + 0.10 * (y - 2.7)
            s = 1 if k % 2 else -1
            o.tube([(2.2 - 0.85, y - 0.12 * s, z), (2.2, y, z - 0.12), (2.2 + 0.85, y + 0.12 * s, z)], 0.10, la, 6)
        if bout:
            o.b((0.45, 0.8, -3.92), (3.9, 1.65, -2.9), bout(A), 0.45, 5)
    D_(t, "jambe", d)


def veste(t, m, bas=10.7, pl=None, col=True, ep=0.0):
    p = dict(force=0.58, pas=2.3, etire=2.2, biais=0.55, graine=5, zones=((12.6, 2.4, 0.70), (17.4, 2.4, 0.25)), fond=0.40)
    p.update(pl or {})
    e = ep
    t.anneaux("veste", "torse", [(bas, -4.5 - e, 4.5 + e, -2.75 - e, 2.75 + e, 0.9), (13.0, -4.38 - e, 4.38 + e, -2.6 - e, 2.6 + e, 0.9), (18.0, -4.5 - e, 4.5 + e, -2.8 - e, 2.7 + e, 1.0), (22.6, -4.6 - e, 4.6 + e, -2.8 - e, 2.8 + e, 1.1), (24.3, -3.8, 3.8, -2.4, 2.4, 1.0)], m,
              bouts="1", biseau=0.45, plis=p)
    if col:
        t.anneaux("col", "torse", [(23.3, -3.55, 3.55, -3.0, 3.1, 1.0), (25.0, -3.85, 3.85, -3.25, 3.35, 1.1)], m, bouts="1", biseau=0.22, plis=dict(force=0.25, pas=1.2, etire=2.4, biais=0.2, graine=3, fond=0.8))


def poche(t, nom, x, larg, y0, y1, z0, z1, m, sangle=None, bouton=None, cote="2", part="torse", rabat=0.38, plis=0.20):
    """Poche à rabat, ventrue : volume à arêtes rondes, rabat cousu, sangle ou bouton. z0 contre le corps, z1 dehors."""
    s = -1 if z1 < z0 else 1
    a, b = x - larg / 2, x + larg / 2
    t.plaque(nom, part, "z", z0, z1, a, b, y0, y1, 0, 0.42, m, cote=cote, biseau=0.34, plis=dict(force=plis, pas=1.5, etire=1.8, biais=0.4, graine=len(nom) + int(10 * abs(x)), fond=0.9))

    def d(o, A):
        h = (y1 - y0) * rabat
        lo, hi = sorted((z1 - s * 0.55, z1 + s * 0.24))
        o.b((a - 0.04, y1 - h, lo), (b + 0.04, y1 + 0.02, hi), m(A), 0.22, 3)
        o.couture((a + 0.15, y1 - h + 0.2, z1 + s * 0.26), (b - 0.15, y1 - h + 0.2, z1 + s * 0.26), CREUX(A), pas=0.34, r=0.035)
        if sangle:
            lo, hi = sorted((z1, z1 + s * 0.40))
            o.b((x - 0.34, y0 + 0.25, lo), (x + 0.34, y1 - 0.1, hi), sangle(A), 0.08, 2)
            lo, hi = sorted((z1 + s * 0.1, z1 + s * 0.54))
            o.b((x - 0.48, y1 - h - 0.55, lo), (x + 0.48, y1 - h + 0.15, hi), CREUX(A), 0.12, 2)
        if bouton:
            o.cyl((x, y1 - h + 0.34, z1), (x, y1 - h + 0.34, z1 + s * 0.42), 0.27, bouton(A), 16, 0.06)
    D_(t, part, d)


def porte_plaques(t, m, sangle, rangs=5, ep=1.75):
    """Porte-plaques en toile épaisse : sacs avant et arrière aux épaules coupées, rangs de sangles cousues, bretelles rembourrées, ceinture ventrale."""
    z = 2.55 + ep
    for nom, s in (("pp_av", -1), ("pp_ar", 1)):
        t.anneaux(nom, "torse", [(s * 2.3, -4.05, 4.05, 13.0, 22.9, 1.5), (s * (z - 0.55), -4.15, 4.15, 12.9, 22.9, 1.6), (s * z, -3.55, 3.55, 13.5, 22.3, 1.4)], m, axe="z", bouts="1", biseau=0.42,
                  plis=dict(force=0.20, pas=2.2, etire=2.4, biais=0.3, graine=12, fond=0.9))
    t.anneaux("bretelle", "torse", [(21.6, 2.15, 4.15, -z + 0.35, z - 0.35, 0.5), (23.9, 2.10, 4.05, -3.2, 3.2, 0.6), (25.0, 2.25, 3.85, -2.0, 2.0, 0.5)], m, cote="m", bouts="1", biseau=0.32, plis=dict(force=0.18, pas=1.3, etire=2.0, biais=0.1, graine=2, fond=0.9))
    t.anneaux("ventrale", "torse", [(13.4, 3.9, 5.05, -2.75, 2.75, 0.5), (18.4, 3.9, 5.05, -2.75, 2.75, 0.5)], m, cote="m", bouts="1", biseau=0.28, plis=dict(force=0.18, pas=1.6, etire=2.4, biais=0.1, graine=7, fond=0.9))

    def d(o, A):
        sg, f = sangle(A), CREUX(A)
        for s in (-1, 1):
            for k in range(rangs):
                y = 13.9 + 1.28 * k
                a, b = sorted((s * z, s * (z + 0.22)))
                o.b((-3.45, y, a), (3.45, y + 0.72, b), sg, 0.07, 2)
                for i in range(7):
                    x = -3.3 + 1.1 * i
                    a, b = sorted((s * (z + 0.12), s * (z + 0.28)))
                    o.b((x - 0.045, y + 0.05, a), (x + 0.045, y + 0.67, b), f, 0.01, 1)
            a, b = sorted((s * z, s * (z + 0.25)))
            o.b((-1.7, 20.9, a), (1.7, 22.1, b), m(A), 0.14, 3)
        for y in (14.4, 15.9, 17.4):
            o.b((5.0, y - 0.33, -2.6), (5.27, y + 0.33, 2.6), sg, 0.06, 2)
        for zz in (-z + 0.2, z - 0.2):
            o.b((2.5, 21.4, min(zz, zz * 1.08)), (3.8, 22.5, max(zz, zz * 1.08)), sg, 0.10, 2)
    D_(t, "torse", d)
    return z


def genouillere(t, m, sangle, coque=None):
    t.anneaux("genou", "jambe", [(-2.0, 0.35, 4.10, 4.9, 8.3, 1.0), (-3.35, 0.30, 4.15, 4.8, 8.4, 1.1), (-3.85, 0.95, 3.50, 5.4, 7.8, 0.9)], m, axe="z", bouts="1", biseau=0.38, plis=dict(force=0.16, pas=1.4, etire=2.0, biais=0.0, graine=5, fond=0.9))

    def d(o, A):
        for y in (5.5, 7.6):
            o.b((0.0, y - 0.28, -2.75), (4.55, y + 0.28, 2.75), sangle(A), 0.10, 2)
        if coque:
            o.b((1.15, 5.75, -4.18), (3.30, 7.45, -3.7), coque(A), 0.40, 5)
    D_(t, "jambe", d)


def ceinture(t, m, boucle=None, y=10.9, e=0.0):
    t.anneaux("ceinture", "torse", [(y, -4.75 - e, 4.75 + e, -3.05 - e, 3.05 + e, 0.9), (y + 1.35, -4.75 - e, 4.75 + e, -3.05 - e, 3.05 + e, 0.9)], m, bouts="01", biseau=0.18)

    def d(o, A):
        o.b((-0.95, y + 0.1, -3.42 - e), (0.95, y + 1.25, -2.9 - e), (boucle or METAL)(A), 0.20, 3)
    D_(t, "torse", d)


def etui(t, m, sangle, arme):
    """Étui de cuisse à droite, crosse du pistolet qui dépasse."""
    t.anneaux("etui", "jambe", [(5.6, 4.25, 5.55, -1.5, 1.1, 0.4), (10.2, 4.25, 5.85, -1.8, 1.4, 0.5)], m, cote="d", bouts="01", biseau=0.28, plis=dict(force=0.14, pas=1.5, etire=2, biais=0.2, graine=3, fond=0.9))

    def d(o, A):
        o.b((4.6, 9.9, -1.3), (5.7, 10.75, 0.9), arme(A), 0.25, 3)
        o.b((5.7, 8.7, -1.85), (6.05, 9.4, 1.45), sangle(A), 0.10, 2)
        o.b((5.75, 6.6, -1.6), (5.98, 7.2, 1.25), sangle(A), 0.08, 2)
    D_(t, "jambe_d", d)
    D_(t, "jambe", lambda o, A: o.b((0.0, 8.8, -2.75), (4.5, 9.4, 2.75), sangle(A), 0.10, 2))


def cargo(t, m, bouton):
    t.anneaux("cargo", "jambe", [(4.25, -1.95, 1.95, 7.0, 10.4, 0.5), (5.15, -1.75, 1.75, 7.2, 10.3, 0.5)], m, axe="x", bouts="1", biseau=0.32, plis=dict(force=0.22, pas=1.5, etire=1.8, biais=0.4, graine=6, fond=0.9))

    def d(o, A):
        o.b((4.7, 9.3, -1.98), (5.42, 10.5, 1.98), m(A), 0.20, 3)
        for z in (-1.1, 1.1):
            o.cyl((5.3, 9.6, z), (5.56, 9.6, z), 0.22, bouton(A), 14, 0.05)
    D_(t, "jambe", d)


# =============================================================================================== CITADIN
def citadin():
    t = Tenue("citadin_dz")
    doud = drap("doudoune", (0.060, 0.080, 0.038), delave=0.45, trame=0.03, brillant=0.18, crasse=0.6)
    jn = drap("jean_dz", (0.060, 0.092, 0.150), boue=(5.5, 1.0), delave=0.95, trame=0.10, crasse=0.6)
    laine = lambda A: mat(A, "laine_dz", "tricot", (0.105, 0.055, 0.044), 0.60)
    gris = lambda A: mat(A, "laine_dz2", "tricot", (0.300, 0.300, 0.255), 0.60)
    cuir = drap("cuir_c", (0.095, 0.052, 0.036), boue=(2.6, -0.5), trame=0.0, delave=0.7, brillant=0.22)
    sem = drap("semelle_c", (0.040, 0.034, 0.028), boue=(2.0, -1.0), trame=0.0)
    foul = drap("foulard_c", (0.130, 0.040, 0.032), delave=0.6, trame=0.16)
    tete_nue(t, (29.4, 28.0), 0.92, 0.92, None)

    def bonnet(k, a):
        ca, sa = math.cos(a), math.sin(a)
        b = 29.0 - 1.1 * max(0, -ca)
        yt = 34.1
        y = b + (yt - b) * math.sin(math.radians(90 * k)) ** 0.9
        r = 1.0 if y < 30.4 else (1 - min(1, (y - 30.4) / (yt - 30.4)) ** 3.0) ** (1 / 2.2)
        m = (abs(sa) ** 3.8 + abs(ca) ** 3.8) ** (-1 / 3.8)
        e = 0.22 if k < 0.30 else 0.0
        return (sa * m * (4.75 * r + e), y, -ca * m * (4.8 * r + e) + 0.25 * k)
    t.coque("bonnet", "tete", bonnet, (0.0, 0.26, 0.42, 0.62, 0.86), 16, laine, plis=dict(force=0.26, pas=1.9, etire=1.6, biais=0.3, graine=2, fond=0.8))

    def d_tete(o, A):
        for q in (0.31, 0.335, 0.36):                                                                 # bande claire tricotée
            P = [bonnet(q, PI2 * i / 90) for i in range(90)]
            o.tube([(x * 1.012, y + 0.02, z * 1.012) for x, y, z in P], 0.21, gris(A), 8, ferme=True)
        P = [bonnet(0.0, PI2 * i / 90) for i in range(90)]
        o.tube([(x, y + 0.15, z) for x, y, z in P], 0.26, laine(A), 8, ferme=True)
    D_(t, "tete", d_tete)
    veste(t, doud, bas=10.9, ep=0.30, pl=dict(force=0.36, matelas=1.62, gonfle=0.46, pas=1.4, etire=1.6, fond=0.8))
    manches(t, doud, large=0.25, pl=dict(force=0.36, matelas=1.62, gonfle=0.42, pas=1.4, etire=1.6, fond=0.7))

    def d_torse(o, A):
        la = METAL(A)
        o.b((-0.20, 11.2, -3.52), (0.20, 24.6, -3.0), CREUX(A), 0.05, 2)
        o.b((-0.09, 11.2, -3.60), (0.09, 24.6, -3.3), la, 0.03, 1)
        o.b((-0.16, 21.6, -3.78), (0.16, 22.8, -3.5), la, 0.06, 2)
        for x in (-2.9, 2.9):
            o.tube([(x - 0.35, 12.6, -3.45), (x + 0.35, 15.0, -3.45)], 0.12, CREUX(A), 6)
        o.b((-4.7, 10.8, -3.15), (4.7, 11.5, 3.15), doud(A), 0.24, 3)
    D_(t, "torse", d_torse)
    t.anneaux("foulard", "torse", [(22.4, -4.3, 4.3, -4.2, 4.0, 1.4), (24.0, -5.1, 5.1, -5.2, 4.8, 1.7), (25.3, -4.75, 4.75, -4.95, 4.6, 1.3)], foul, bouts="01", biseau=0.45, plis=dict(force=0.75, pas=1.0, etire=3.0, biais=0.35, graine=4, fond=0.9))
    mains(t)
    jambes(t, jn)

    def d_jambe(o, A):
        o.couture((4.40, 4.0, 0.0), (4.40, 11.8, 0.0), CREUX(A), pas=0.34, r=0.035)
        o.couture((0.6, 11.0, -2.55), (3.9, 10.2, -2.6), CREUX(A), pas=0.34, r=0.04)
    D_(t, "jambe", d_jambe)
    bottes(t, cuir, sem, haut=3.7, lacet=drap("lacet_c", (0.030, 0.022, 0.018)))
    return t


# =============================================================================================== SENTINELLE
FORET = dict(taches=(((0.070, 0.044, 0.026), 0.535), ((0.150, 0.128, 0.078), 0.600), ((0.015, 0.015, 0.012), 0.590)), taille=2.7)


def sentinelle():
    t = Tenue("sentinelle_dz")
    bdu = drap("bdu", (0.046, 0.057, 0.027), boue=(5.0, 0.5), delave=0.45, **FORET)
    housse = drap("housse_f", (0.050, 0.060, 0.029), delave=0.5, **dict(FORET, taille=2.0))
    olive = drap("olive_s", (0.066, 0.071, 0.032), delave=0.6)
    sg = drap("sangle_s", (0.098, 0.102, 0.056), delave=0.5, trame=0.2)
    noir = drap("bande_s", (0.022, 0.026, 0.018), trame=0.2)
    foul = drap("foulard_s", (0.044, 0.056, 0.030), delave=0.6, trame=0.18)
    cuir = drap("cuir_s", (0.022, 0.020, 0.019), boue=(2.8, -0.6), trame=0.0, delave=0.6, brillant=0.22)
    tete_nue(t, (29.4, 27.3), 0.62, 0.78, cou=(44, 48, 34))
    t.anneaux("foulard", "tete", [(22.4, -3.9, 3.9, -3.9, 3.9, 1.1), (24.6, -4.5, 4.5, -4.8, 4.45, 1.05), (27.0, -4.4, 4.4, -4.7, 4.4, 0.85)], foul, bouts="1", biseau=0.4, plis=dict(force=0.70, pas=1.3, etire=2.8, biais=0.45, graine=3, fond=0.85))
    casque_housse(t, housse, noir, sg)
    veste(t, bdu)
    manches(t, bdu)
    G = lambda n: dict(force=0.24, pas=2.1, etire=2.0, biais=0.4, graine=n, fond=0.9)
    t.anneaux("gilet_ar", "torse", [(12.2, -4.75, 4.75, -1.6, 3.35, 0.9), (22.6, -4.85, 4.85, -1.6, 3.45, 1.0), (24.2, -3.9, 3.9, -1.2, 2.8, 0.8)], olive, bouts="1", biseau=0.35, plis=G(6), sans=("0_0", "1_0"))
    t.anneaux("gilet_av", "torse", [(12.2, 0.95, 4.80, -3.45, -1.4, 0.4), (22.0, 0.95, 4.85, -3.55, -1.4, 0.5), (24.5, 2.0, 4.0, -3.05, -1.2, 0.4)], olive, cote="m", bouts="1", biseau=0.28, plis=G(9))
    poche(t, "pg0", 2.95, 3.1, 12.4, 16.2, -3.3, -5.25, olive, sg, cote="m")
    poche(t, "pg1", 2.95, 2.7, 17.0, 20.4, -3.3, -4.75, olive, sg, cote="m")
    poche(t, "pd0", 2.4, 3.8, 12.6, 16.8, 3.2, 5.0, olive, sg, cote="m")

    def d_torse(o, A):
        s = sg(A)
        for y in (13.4, 16.6, 20.8):                                                                  # brides de fermeture
            o.b((-1.15, y - 0.32, -3.35), (1.15, y + 0.32, -2.95), s, 0.08, 2)
            o.b((-0.5, y - 0.48, -3.48), (0.5, y + 0.48, -3.0), CREUX(A), 0.12, 2)
        o.b((2.5, 20.8, -3.9), (3.5, 24.3, -3.0), s, 0.12, 2)
        for y in (18.2, 19.8, 21.4):
            o.b((-3.9, y - 0.35, 3.3), (3.9, y + 0.35, 3.72), s, 0.07, 2)
        for y in (13.8, 15.8, 17.8):
            o.b((4.75, y - 0.32, -1.6), (5.05, y + 0.32, 2.6), s, 0.06, 2)
    D_(t, "torse", d_torse)
    ceinture(t, sg)
    mains(t, drap("gant_s", (0.040, 0.038, 0.028), trame=0.05), 0.18, noir)
    jambes(t, bdu)
    cargo(t, bdu, noir)
    bottes(t, cuir, drap("semelle_s", (0.024, 0.022, 0.020), boue=(2.0, -1.0), trame=0.0), haut=4.6)
    return t


# =============================================================================================== VIPÈRE
DESERT = dict(taches=(((0.300, 0.225, 0.145), 0.530), ((0.560, 0.485, 0.370), 0.590), ((0.150, 0.105, 0.066), 0.655)), taille=2.0)


def vipere():
    t = Tenue("vipere_dz")
    des = drap("desert", (0.400, 0.320, 0.215), boue=(5.0, 0.5), delave=0.40, **DESERT)
    housse = drap("housse_d", (0.420, 0.340, 0.235), delave=0.45, **dict(DESERT, taille=1.7))
    sable = drap("sable_v", (0.230, 0.162, 0.090), delave=0.6)
    coy = drap("coyote_v", (0.150, 0.106, 0.058), delave=0.65)
    sg = drap("sangle_v", (0.190, 0.138, 0.080), delave=0.5, trame=0.2)
    bande = drap("bande_v", (0.062, 0.055, 0.042), trame=0.2)
    ch = drap("cheche_v", (0.160, 0.126, 0.098), delave=0.65, trame=0.34, pas=0.55)
    noir = drap("noir_v", (0.028, 0.027, 0.026), delave=0.6, trame=0.05)
    cuir = drap("cuir_v", (0.140, 0.104, 0.068), boue=(2.8, -0.6), trame=0.0, delave=0.6, brillant=0.12)
    tete_nue(t, (29.4, 27.3), 0.62, 0.78, cou=(82, 72, 62))
    t.anneaux("cheche", "tete", [(23.6, -4.1, 4.1, -4.3, 4.2, 1.2), (25.2, -4.7, 4.7, -5.05, 4.6, 1.3), (27.1, -4.45, 4.45, -4.8, 4.5, 0.95)], ch, bouts="1", biseau=0.45, plis=dict(force=0.95, pas=1.25, etire=3.2, biais=0.40, graine=5, fond=0.9))
    t.anneaux("cheche_b", "torse", [(21.2, -3.7, 3.7, -4.7, 3.3, 1.4), (23.0, -4.9, 4.9, -5.2, 4.1, 1.8), (24.7, -4.5, 4.5, -4.6, 3.9, 1.5)], ch, bouts="01", biseau=0.45, plis=dict(force=1.05, pas=1.35, etire=3.2, biais=-0.45, graine=8, fond=0.9))
    casque_housse(t, housse, bande, sg)
    veste(t, des)
    manches(t, des)
    z = porte_plaques(t, sable, sg)
    for i, x in enumerate((-2.55, 0.0, 2.55)):
        poche(t, f"pm{i}", x, 2.35, 13.0, 17.6, -z + 0.25, -z - 1.45, coy, rabat=0.42)

    def d_torse(o, A):
        for x in (-2.55, 0.0, 2.55):
            o.b((x - 0.40, 15.2, -z - 1.95), (x + 0.40, 16.3, -z - 1.3), sg(A), 0.10, 2)
    D_(t, "torse", d_torse)
    ceinture(t, coy)
    mains(t, noir, 0.20, coy)
    jambes(t, des)
    genouillere(t, coy, sg, noir)
    etui(t, sable, sg, noir)
    bottes(t, cuir, drap("semelle_v", (0.050, 0.040, 0.030), boue=(2.0, -1.0), trame=0.0), haut=4.6, lacet=coy)
    return t


# =============================================================================================== BÉLIER
def belier():
    t = Tenue("belier_dz")
    veste_n = drap("veste_n", (0.023, 0.0235, 0.025), boue=(5.0, 0.0), delave=0.75, boue_c=(0.090, 0.070, 0.048))
    gilet = drap("gilet_n", (0.044, 0.045, 0.047), delave=0.8)
    poc = drap("poche_n", (0.030, 0.0305, 0.032), delave=0.8)
    sg = drap("sangle_n", (0.060, 0.061, 0.063), delave=0.5, trame=0.2)
    cag = drap("cagoule_n", (0.017, 0.017, 0.019), delave=0.9, trame=0.35, pas=0.42)
    coque = peint("casque_n", (0.034, 0.038, 0.036), 0.10, rouille=(0.075, 0.070, 0.060), coeur=(0.100, 0.092, 0.080))
    plast = drap("plast_n", (0.022, 0.022, 0.024), trame=0.0, delave=0.7, brillant=0.25)
    cuir = drap("cuir_n", (0.021, 0.020, 0.019), boue=(2.8, -0.6), trame=0.0, delave=0.6, brillant=0.22)
    verre_f = uni_("verre_n", (0.026, 0.025, 0.022), rug=0.34, crasse=0.6, brillant=0.35)
    cagoule(t, cag)
    f = casque_f(yt=33.7, rx=5.22, zf=5.25, zb=5.3, dev=29.35, oreille=28.0, nuque=27.0, visiere=0.12, a0=58, a1=80)
    t.coque("casque", "tete", f, TS, 16, coque)
    t.anneaux("rail", "tete", [(4.55, -2.9, 2.6, 28.9, 30.5, 0.35), (5.55, -2.7, 2.4, 29.1, 30.4, 0.35)], plast, axe="x", cote="m", bouts="1", biseau=0.12)
    t.anneaux("lunettes", "tete", [(-4.3, -3.6, 3.6, 29.85, 32.2, 0.9), (-5.75, -3.6, 3.6, 30.0, 32.3, 0.9), (-6.25, -3.1, 3.1, 30.3, 32.0, 0.7)], plast, axe="z", bouts="1", biseau=0.2)

    def d_tete(o, A):
        o.b((-2.95, 30.5, -6.36), (2.95, 31.85, -5.9), verre_f(A), 0.30, 4)
        P = [f(0.30, PI2 * i / 90) for i in range(90)]
        for dy in (-0.3, 0.0, 0.3):
            o.tube([(x * 1.02, y + dy, z * 1.02) for x, y, z in P if z > -3.6], 0.20, sg(A), 8)
        P = [f(0.0, PI2 * i / 120) for i in range(120)]
        o.tube([(x, y + 0.08, z) for x, y, z in P], 0.16, plast(A), 8, ferme=True)
        for zz in (-1.8, -0.6, 0.6, 1.8):
            o.b((5.45, 29.3, zz - 0.16), (5.66, 30.2, zz + 0.16), CREUX(A), 0.03, 1)
        jugulaire(o, A, plast)
    D_(t, "tete", d_tete)
    veste(t, veste_n, col=False)
    manches(t, veste_n)
    t.anneaux("cou", "torse", [(22.6, -4.4, 4.4, -3.9, 3.9, 1.4), (24.8, -4.5, 4.5, -4.2, 4.2, 1.5)], gilet, bouts="1", biseau=0.45, plis=dict(force=0.30, pas=1.4, etire=2.6, biais=0.1, graine=4, fond=0.9))
    z = porte_plaques(t, gilet, sg, ep=1.9)
    for i, x in enumerate((-2.6, 0.0, 2.6)):
        poche(t, f"pm{i}", x, 2.4, 13.0, 17.2, -z + 0.25, -z - 1.35, poc, sg)
    poche(t, "radio", -2.6, 2.2, 18.2, 21.6, -z + 0.25, -z - 1.0, poc)
    poche(t, "trousse", 1.7, 3.6, 18.4, 20.9, -z + 0.25, -z - 0.95, poc, bouton=plast)
    poche(t, "sac", 0.0, 5.6, 13.6, 18.4, z - 0.25, z + 1.4, poc, sg)
    ceinture(t, poc, plast)
    mains(t, plast, 0.22, sg)
    jambes(t, veste_n)
    genouillere(t, poc, sg, plast)
    etui(t, poc, sg, plast)
    bottes(t, cuir, drap("semelle_n", (0.022, 0.020, 0.018), boue=(2.0, -1.0), trame=0.0), haut=4.8)

    def d_bras(o, A):
        o.b((4.2, 16.9, 2.2), (7.9, 19.9, 2.95), poc(A), 0.35, 4)                                      # coudière souple
    D_(t, "bras", d_bras)
    return t


# =============================================================================================== OURS
PART = dict(taches=(((0.105, 0.070, 0.038), 0.540), ((0.045, 0.040, 0.034), 0.585), ((0.300, 0.255, 0.180), 0.625)), taille=1.15)
AUTOMNE = dict(taches=(((0.070, 0.090, 0.030), 0.530), ((0.105, 0.060, 0.024), 0.580), ((0.250, 0.200, 0.095), 0.640)), taille=1.9)


def ours():
    t = Tenue("ours_dz")
    gorka = drap("gorka", (0.175, 0.140, 0.092), delave=0.6, boue=(5.0, 0.0))
    camo_g = drap("gorka_c", (0.165, 0.132, 0.088), delave=0.4, boue=(5.0, 0.0), **PART)
    gil = drap("gilet_o", (0.128, 0.104, 0.050), delave=0.5, **AUTOMNE)
    sm = drap("smersh", (0.096, 0.090, 0.036), delave=0.65)
    sg = drap("sangle_o", (0.138, 0.128, 0.050), delave=0.5, trame=0.2)
    cag = drap("cagoule_o", (0.056, 0.060, 0.030), delave=0.6, trame=0.06)
    acier = peint("casque_o", (0.064, 0.074, 0.027), 0.10, rouille=(0.120, 0.090, 0.050), coeur=(0.090, 0.080, 0.065))
    caout = drap("caout_o", (0.018, 0.018, 0.017), trame=0.0, delave=0.4, brillant=0.15)
    cuir = drap("cuir_o", (0.078, 0.056, 0.040), boue=(2.8, -0.6), trame=0.0, delave=0.6, brillant=0.18)
    vitre = uni_("vitre_o", (0.040, 0.044, 0.042), rug=0.30, crasse=0.7, brillant=0.4, usure=0.5, usure_c=(0.14, 0.145, 0.14))
    cagoule(t, cag)
    f = casque_f(yt=34.0, rx=5.3, zf=5.27, zb=5.45, dev=29.5, oreille=25.4, nuque=25.6, visiere=0.0, a0=50, a1=60, evase=0.0)
    t.coque("casque", "tete", f, TS, 16, acier)
    t.anneaux("visiere", "tete", [(30.35, -4.75, 4.75, -6.35, -3.2, 2.1), (33.3, -4.55, 4.55, -6.95, -4.2, 2.1), (33.7, -4.2, 4.2, -6.75, -4.5, 1.9)], acier, bouts="01", biseau=0.22)      # visière de protection relevée

    def d_tete(o, A):
        P = [f(0.0, PI2 * i / 160) for i in range(160)]
        o.tube([(x, y + 0.10, z) for x, y, z in P], 0.36, caout(A), 10, ferme=True)                     # joint de caoutchouc noir
        o.b((-2.55, 31.15, -7.02), (2.55, 32.75, -6.2), caout(A), 0.12, 2, tourne=(-0.19, 0, 0))
        o.b((-2.35, 31.35, -7.10), (2.35, 32.55, -6.3), vitre(A), 0.12, 3, tourne=(-0.19, 0, 0))
        o.cyl((4.9, 30.6, -2.6), (5.75, 30.6, -2.6), 0.85, acier(A), 24, 0.12)
        o.vis((5.75, 30.6, -2.6), "east", 0.34, METAL(A), 0.14, "six")
        o.b((-0.45, 33.3, -0.9), (0.45, 34.1, 0.7), acier(A), 0.2, 3)
        jugulaire(o, A, caout)
    D_(t, "tete", d_tete)
    veste(t, gorka, ep=0.10)
    t.anneaux("empiecement", "torse", [(19.6, -4.75, 4.75, -2.98, 2.98, 1.0), (22.7, -4.82, 4.82, -3.02, 3.02, 1.1), (24.4, -3.9, 3.9, -2.5, 2.5, 1.0)], camo_g, bouts="1", biseau=0.35, plis=dict(force=0.40, pas=1.9, etire=2.0, biais=0.5, graine=5, fond=0.8))
    manches(t, gorka, large=0.10)
    t.anneaux("coude", "bras", [(15.6, 3.50, 8.60, -2.68, 2.62, 0.9), (20.4, 3.48, 8.68, -2.72, 2.68, 1.0)], camo_g, bouts="", biseau=0.35, plis=dict(force=0.55, pas=1.7, etire=2.2, biais=0.4, graine=6, fond=0.9))
    t.anneaux("epaule", "bras", [(20.0, 3.35, 9.35, -3.2, 3.2, 1.2), (23.2, 3.25, 9.45, -3.35, 3.35, 1.4), (25.2, 3.6, 7.6, -2.3, 2.3, 1.0)], gil, bouts="1", biseau=0.5, plis=dict(force=0.30, pas=1.7, etire=2.2, biais=0.2, graine=7, fond=0.9))
    z = porte_plaques(t, gil, sg, ep=2.0)
    t.anneaux("bas_ventre", "torse", [(-2.6, -2.6, 2.6, 6.4, 12.2, 1.4), (-4.0, -2.7, 2.7, 6.3, 12.2, 1.5), (-4.4, -2.1, 2.1, 7.0, 11.8, 1.2)], gil, axe="z", bouts="1", biseau=0.4, plis=dict(force=0.26, pas=1.8, etire=2.0, biais=0.2, graine=8, fond=0.9))
    ceinture(t, sm, METAL, y=10.8, e=0.25)
    poche(t, "sm", 3.4, 2.7, 9.0, 12.9, -2.9, -5.0, sm, sg, cote="m")
    poche(t, "sm_d", 2.9, 3.2, 8.8, 12.9, 2.9, 5.2, sm, sg, cote="m")
    for i, x in enumerate((-2.6, 0.0, 2.6)):
        poche(t, f"pm{i}", x, 2.4, 13.6, 17.8, -z + 0.25, -z - 1.35, gil, sg)

    def d_torse(o, A):
        for x in (-3.0, 3.0):                                                                           # bretelles du harnais
            o.b((x - 0.50, 18.2, -z - 0.42), (x + 0.50, 23.4, -z + 0.2), sm(A), 0.14, 2)
            o.b((x - 0.55, 12.5, z - 0.2), (x + 0.55, 23.4, z + 0.42), sm(A), 0.14, 2)
            o.b((x - 0.65, 19.6, -z - 0.55), (x + 0.65, 20.5, -z), METAL(A), 0.12, 2)
        o.b((-3.0, 18.6, z), (3.0, 19.5, z + 0.40), sm(A), 0.12, 2)
    D_(t, "torse", d_torse)
    mains(t, drap("gant_o", (0.060, 0.044, 0.028), trame=0.0, delave=0.6), 0.22, sm)
    jambes(t, gorka, large=0.10)
    t.anneaux("genou_c", "jambe", [(4.4, -0.05, 4.68, -2.80, 2.72, 0.9), (8.6, -0.05, 4.76, -2.86, 2.80, 1.0)], camo_g, bouts="", biseau=0.35, plis=dict(force=0.55, pas=1.7, etire=2.4, biais=-0.3, graine=9, fond=0.9))
    genouillere(t, sm, sg, caout)
    bottes(t, cuir, drap("semelle_o", (0.030, 0.025, 0.020), boue=(2.0, -1.0), trame=0.0), haut=4.8)
    return t


# =============================================================================================== TITAN
def titan():
    t = Tenue("titan_dz")
    noir = drap("noir_t", (0.021, 0.021, 0.022), boue=(5.0, 0.0), delave=0.75, boue_c=(0.090, 0.070, 0.048))
    anth = drap("anthracite", (0.049, 0.048, 0.046), delave=0.8)
    anth2 = drap("anthracite2", (0.030, 0.0295, 0.029), delave=0.8)
    sg = drap("sangle_t", (0.072, 0.070, 0.066), delave=0.5, trame=0.2)
    poc = drap("poche_t", (0.088, 0.073, 0.048), delave=0.7)
    cag = drap("cagoule_t", (0.016, 0.016, 0.017), delave=0.8, trame=0.2)
    acier = peint("casque_t", (0.022, 0.0225, 0.0225), 0.24, rouille=(0.085, 0.078, 0.068), coeur=(0.130, 0.085, 0.050), usure=0.9)
    caout = drap("caout_t", (0.014, 0.014, 0.014), trame=0.0, delave=0.4, brillant=0.15)
    cuir = drap("cuir_t", (0.022, 0.020, 0.018), boue=(3.0, -0.6), trame=0.0, delave=0.6, brillant=0.2)
    vitre = uni_("vitre_t", (0.018, 0.021, 0.021), rug=0.30, crasse=0.5, brillant=0.4)
    f = casque_f(yt=34.2, rx=5.45, zf=5.35, zb=5.75, dev=29.6, oreille=24.9, nuque=24.9, visiere=0.0, a0=60, a1=75, evase=0.0)
    t.anneaux("cou_c", "tete", [(22.2, -3.9, 3.9, -3.9, 3.9, 1.1), (25.6, -4.3, 4.3, -4.3, 4.3, 1.2)], cag, bouts="", biseau=0.4, plis=dict(force=0.4, pas=1.3, etire=2.8, biais=0.2, graine=3, fond=0.9))
    t.coque("casque", "tete", f, TS, 16, acier)
    # visière d'acier baissée : lame bombée, petite fente vitrée sombre
    t.anneaux("visiere", "tete", [(23.9, -5.0, 5.0, -6.6, -0.4, 2.1), (26.6, -5.62, 5.62, -7.2, 0.0, 2.3), (30.4, -5.62, 5.62, -7.0, 0.0, 2.3), (31.3, -5.1, 5.1, -6.4, -0.6, 2.1)], acier, bouts="01", biseau=0.25)

    def d_tete(o, A):
        o.b((-3.35, 27.0, -7.42), (3.35, 28.75, -6.9), acier(A), 0.22, 3)
        o.b((-2.95, 27.35, -7.55), (2.95, 28.40, -7.1), caout(A), 0.12, 2)
        o.b((-2.7, 27.55, -7.60), (2.7, 28.20, -7.2), vitre(A), 0.05, 2)
        for x in (-2.2, 2.2):
            for y in (24.9, 30.0):
                o.vis((x, y, -6.85 if y < 26 else -7.05), "north", 0.26, METAL(A), 0.14, "six")
        o.b((-2.0, 25.2, -7.1), (2.0, 25.45, -6.6), CREUX(A), 0.05, 1)
        o.cyl((5.4, 29.4, -1.6), (6.15, 29.4, -1.6), 1.05, acier(A), 26, 0.14)
        o.vis((6.12, 29.4, -1.6), "east", 0.42, METAL(A), 0.10, "six")
        P = [f(0.0, PI2 * i / 160) for i in range(160)]
        o.tube([(x, y + 0.10, z) for x, y, z in P], 0.34, caout(A), 10, ferme=True)
    D_(t, "tete", d_tete)
    veste(t, noir, ep=0.15, col=False)
    manches(t, noir, large=0.20)
    G = lambda n, f_=0.30: dict(force=f_, pas=2.0, etire=2.2, biais=0.25, graine=n, fond=0.9)
    t.anneaux("col_g", "torse", [(21.8, -5.4, 5.4, -5.0, 5.0, 1.8), (24.4, -6.0, 6.0, -5.5, 5.6, 2.0), (26.2, -5.7, 5.7, -4.9, 5.5, 1.9)], anth, bouts="1", biseau=0.65, plis=G(3, 0.38))                # grand col rembourré
    for nom, s in (("corps_av", -1), ("corps_ar", 1)):
        t.anneaux(nom, "torse", [(s * 2.4, -4.9, 4.9, 12.2, 22.9, 1.5), (s * 4.9, -5.1, 5.1, 12.0, 23.0, 1.7), (s * 5.7, -4.3, 4.3, 12.8, 22.2, 1.5)], anth, axe="z", bouts="1", biseau=0.65, plis=G(6 + s))
    t.anneaux("flanc", "torse", [(12.6, 4.3, 5.75, -3.2, 3.2, 0.7), (20.4, 4.3, 5.75, -3.2, 3.2, 0.7)], anth2, cote="m", bouts="1", biseau=0.45, plis=G(8))
    t.anneaux("bas_ventre", "torse", [(-2.7, -2.8, 2.8, 6.3, 12.0, 1.6), (-4.7, -2.9, 2.9, 6.2, 12.0, 1.7), (-5.3, -2.2, 2.2, 7.0, 11.6, 1.4)], anth, axe="z", bouts="1", biseau=0.5, plis=G(9))
    ceinture(t, anth2, METAL, y=11.0, e=0.55)
    for i, x in enumerate((-3.3, 0.0, 3.3)):
        poche(t, f"pm{i}", x, 2.9, 12.6, 17.2, -5.4, -7.3, poc, sg)
    poche(t, "ph", 2.35, 3.3, 18.2, 21.6, -5.4, -6.7, anth2, sg, cote="m")
    poche(t, "pd", 2.5, 4.4, 12.8, 18.0, 5.4, 7.6, anth2, sg, cote="m")

    def d_torse(o, A):
        s, c = sg(A), CREUX(A)
        for y in (19.4, 20.9):
            o.b((-4.2, y - 0.35, 5.7), (4.2, y + 0.35, 6.0), s, 0.07, 2)
        for x in (-4.2, 4.2):
            o.b((x - 0.6, 21.8, -6.0), (x + 0.6, 24.0, -5.0), s, 0.14, 2)
            o.b((x - 0.75, 22.0, -6.25), (x + 0.75, 22.9, -5.6), c, 0.14, 2)
        for y in (14.0, 16.0, 18.0):
            o.b((5.7, y - 0.36, -3.1), (6.05, y + 0.36, 3.1), s, 0.07, 2)
        for y in (7.9, 9.3, 10.7):
            o.couture((-2.3, y, -5.46), (2.3, y, -5.46), c, pas=0.36, r=0.045)
        o.couture((-4.0, 23.2, -5.42), (4.0, 23.2, -5.42), c, pas=0.36, r=0.05)
        o.couture((-4.0, 23.2, 5.45), (4.0, 23.2, 5.45), c, pas=0.36, r=0.05)
    D_(t, "torse", d_torse)
    t.anneaux("epaule", "bras", [(18.6, 3.3, 9.9, -3.7, 3.7, 1.4), (22.6, 3.1, 10.2, -4.0, 4.0, 1.7), (25.6, 3.6, 7.9, -2.7, 2.7, 1.2)], anth, bouts="1", biseau=0.7, plis=G(11, 0.38))
    t.anneaux("avant_bras", "bras", [(13.2, 3.45, 8.75, -2.85, 2.80, 0.9), (17.4, 3.25, 9.05, -3.1, 3.0, 1.0)], anth2, bouts="01", biseau=0.45, plis=G(12))

    def d_bras(o, A):
        s, c = sg(A), CREUX(A)
        o.b((3.0, 19.3, -3.98), (10.25, 19.9, 3.98), s, 0.12, 2)
        for y in (20.9, 22.5):
            o.couture((3.8, y, -4.05), (9.6, y, -4.05), c, pas=0.36, r=0.05)
            o.couture((3.8, y, 4.05), (9.6, y, 4.05), c, pas=0.36, r=0.05)
        for y in (14.1, 16.5):
            o.b((3.2, y - 0.30, -3.2), (9.1, y + 0.30, 3.15), s, 0.10, 2)
            o.b((5.6, y - 0.42, -3.4), (6.8, y + 0.42, -2.9), c, 0.12, 2)
    D_(t, "bras", d_bras)
    mains(t, drap("gant_t", (0.024, 0.023, 0.022), trame=0.0, delave=0.7), 0.35, anth2)
    jambes(t, noir, large=0.20)
    t.anneaux("cuisse", "jambe", [(7.9, 0.0, 5.05, -3.2, 2.95, 1.0), (11.8, 0.0, 5.35, -3.45, 3.15, 1.1)], anth, bouts="01", biseau=0.55, plis=G(13, 0.34))
    genouillere(t, anth2, sg, caout)

    def d_jambe(o, A):
        s, c = sg(A), CREUX(A)
        for y in (8.7, 11.0):
            o.b((-0.05, y - 0.32, -3.58), (5.4, y + 0.32, 3.3), s, 0.10, 2)
            o.b((1.9, y - 0.44, -3.78), (3.1, y + 0.44, -3.2), c, 0.12, 2)
    D_(t, "jambe", d_jambe)
    bottes(t, cuir, drap("semelle_t", (0.022, 0.020, 0.018), boue=(2.0, -1.0), trame=0.0), haut=5.0)
    return t


DZ = {"citadin_dz": citadin, "sentinelle_dz": sentinelle, "vipere_dz": vipere, "belier_dz": belier, "ours_dz": ours, "titan_dz": titan}
NOMS = {"citadin_dz": ("Citadin", "Commun", (0x9A, 0x9A, 0x9A)), "sentinelle_dz": ("Sentinelle", "Peu commun", (0x5C, 0xBF, 0x4A)), "vipere_dz": ("Vipère", "Rare", (0x3F, 0x8C, 0xFF)), "belier_dz": ("Bélier", "Épique", (0xA6, 0x4D, 0xFF)),
        "ours_dz": ("Ours", "Légendaire", (0xF2, 0xB8, 0x3A)), "titan_dz": ("Titan", "Unique", (0xFF, 0x33, 0x33))}
