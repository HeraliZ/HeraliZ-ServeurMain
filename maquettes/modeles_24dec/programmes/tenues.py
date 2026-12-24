"""Les quatre tenues de la planche « la montée en niveau » (24/12) : Citadin, Vipère, Bélier, Titan. Dessins à nous, matériel crédible, aucun texte."""
import math

import numpy as np

from aides import alea, noir
from base import mat
from tenue import Tenue

RARETES = {"citadin": ("Citadin", "Commun", (0x9A, 0x9A, 0x9A)), "vipere": ("Vipère", "Rare", (0x3F, 0x8C, 0xFF)), "belier": ("Bélier", "Épique", (0xA6, 0x4D, 0xFF)), "titan": ("Titan", "Unique", (0xFF, 0x33, 0x33))}


def lin(c):
    return tuple(((v / 255) / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in c)


class Aide:
    """Outils de détail dans une partie : tout est décalé de dx (place de la partie dans la scène de cuisson)."""

    def __init__(self, A, dx):
        self.A, self.dx = A, dx

    def p(self, v):
        return (v[0] + self.dx, v[1], v[2])

    def b(self, a, b, m, bi=0.10, seg=2, fil="x", **k):
        return self.A.boite(self.p(a), self.p(b), m, bi, seg, fil, **k)

    def cyl(self, a, b, r, m, n=20, bi=0.0, **k):
        return self.A.cylindre(self.p(a), self.p(b), r, m, n, bi, **k)

    def tube(self, pts, r, m, n=8, **k):
        return self.A.tube([self.p(v) for v in pts], r, m, n, **k)

    def vis(self, v, face, r, m, h=0.12, forme="rond"):
        return self.A.tete(self.p(v), face, r, m, h, forme)

    def couture(self, a, b, m, pas=0.42, r=0.055):
        """Points de couture de a à b (tirets)."""
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / max(L, 1e-6)
        for i in range(max(1, int(L / pas))):
            s = a + d * (i * pas + 0.08)
            self.cyl(tuple(s), tuple(s + d * pas * 0.60), r, m, 6)

    def tour(self, x0, y0, x1, y1, z, m, **k):
        """Couture tout autour d'un rectangle, face avant ou arrière."""
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            self.couture((*a, z), (*b, z), m, **k)

    def molle(self, x0, x1, ys, z, m, mc, h=0.62, pas=1.15, e=0.13):
        """Sangles MOLLE couchées, cousues tous les pas ; z : plan de la plaque (e vers le dehors, signe compris)."""
        s = -1 if z < 0 else 1
        for y in ys:
            self.b((x0, y, min(z, z + s * e)), (x1, y + h, max(z, z + s * e)), m, 0.05, 2)
            n = max(2, int(round((x1 - x0) / pas)))
            for i in range(n + 1):
                x = x0 + 0.12 + (x1 - x0 - 0.24) * i / n
                self.b((x - 0.05, y + 0.06, min(z + s * e * 0.8, z + s * (e + 0.05))), (x + 0.05, y + h - 0.06, max(z + s * e * 0.8, z + s * (e + 0.05))), mc, 0.02, 1)

    def boucle(self, x, y, z, m, w=0.9, h=0.7):
        """Boucle à clip, à plat contre la face avant (z négatif) ou arrière."""
        s = -1 if z < 0 else 1
        self.b((x - w / 2, y - h / 2, min(z, z + s * 0.26)), (x + w / 2, y + h / 2, max(z, z + s * 0.26)), m, 0.10, 3)
        self.b((x - w * 0.22, y - h * 0.62, min(z + s * 0.12, z + s * 0.34)), (x + w * 0.22, y + h * 0.62, max(z + s * 0.12, z + s * 0.34)), m, 0.07, 2)


def D_(t, partie, f):
    t.D(partie, lambda A, dx: f(Aide(A, dx), A))


# ------------------------------------------------------------------------------------------------- matières des tenues
def tissu(nom, c, usure=0.55, crasse=0.6, pas=0.40):
    return lambda A: mat(A, nom, "toile", c, pas, usure=usure, crasse=crasse, tache=0.18, trame=0.12)


def composite(nom, c, arete, usure=0.9):
    return lambda A: mat(A, nom, "polymere", c, arete, usure=usure, crasse=0.55, rug=0.62, rayures=0.35, poussiere=0.18)


def uni_(nom, c, **k):
    return lambda A: mat(A, nom, "uni", c, k.pop("rug", 0.5), **k)


# ------------------------------------------------------------------------------------------------- images dessinées (verres)
def verre(c0, c1, c2, stries=0.0, reflet=1.0):
    """Verre teinté : dégradé du haut (c0) au bas (c1), bord sombre, deux reflets en biais (c2)."""
    def f(w, h):
        y, x = np.mgrid[0:h, 0:w]
        u, v = (x + 0.5) / w, (y + 0.5) / h
        a = np.array(c0, float)[None, None] * (1 - v[..., None]) + np.array(c1, float)[None, None] * v[..., None]
        d = u * w / h + v
        for centre, larg, force in ((0.62 * w / h, 0.20, 0.75), (0.62 * w / h + 0.42, 0.08, 0.45)):
            m = np.clip(1 - np.abs(d - centre) / larg, 0, 1) ** 0.6 * force * reflet
            a = a * (1 - m[..., None]) + np.array(c2, float) * m[..., None]
        if stries:
            a = a * (1 - stries * ((y % 4) == 3)[..., None])
        b = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
        a = a * np.where(b < 1, 0.45, np.where(b < 2, 0.78, 1.0))[..., None]
        return np.clip(a, 0, 255).astype(np.uint8)
    return f


def lueur(c_coeur, c_bord):
    """Fente de verre blindé éclairée de l'intérieur : cœur vif, bords sombres et épais, un reflet en biais."""
    def f(w, h):
        y, x = np.mgrid[0:h, 0:w]
        v = np.abs((y + 0.5) / h * 2 - 1)
        u = np.abs((x + 0.5) / w * 2 - 1)
        k = np.clip(1 - v ** 2.2, 0, 1) * np.clip(1.10 - u ** 4, 0, 1)
        a = np.array(c_bord, float)[None, None] * (1 - k[..., None]) + np.array(c_coeur, float)[None, None] * k[..., None]
        d = (x + 0.5) / h + (y + 0.5) / h
        for c, l, f_ in ((0.55 * w / h, 0.30, 0.42), (0.55 * w / h + 0.62, 0.12, 0.28)):
            m = np.clip(1 - np.abs(d - c) / l, 0, 1) ** 0.7 * f_
            a = a * (1 - m[..., None]) + np.array((255, 244, 214), float) * m[..., None]
        b = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
        a = a * np.where(b < 1, 0.22, np.where(b < 3, 0.62, 1.0))[..., None]
        return np.clip(a, 0, 255).astype(np.uint8)
    return f


def ecusson(t, couleur, x, y, z=0.0, c=1.05, ep=0.28):
    """Petit carré de rareté à l'épaule gauche : bord sombre, carré de couleur (posé du seul côté gauche)."""
    t.plaque("ecusson", "bras", "x", x, x + ep, z - c, z + c, y - c, y + c, 0, 0.12, uni_("ecu_f", (0.020, 0.020, 0.022)), cote="g", densite=1.6)

    def f(w, h):
        yy, xx = np.mgrid[0:h, 0:w]
        b = np.minimum(np.minimum(xx, w - 1 - xx) / w, np.minimum(yy, h - 1 - yy) / h)
        a = np.zeros((h, w, 3)) + (26, 26, 28)
        a[b > 0.13] = np.array(couleur) * 0.92
        a[(b > 0.13) & (yy < h * 0.32)] = np.clip(np.array(couleur) * 1.12 + 12, 0, 255)
        a[(b > 0.13) & (b < 0.22)] *= 0.72
        return a.astype(np.uint8)
    t.images["ecusson_b1_0"] = f


# =============================================================================================== TITAN
def titan():
    t = Tenue("titan")
    noirT = tissu("noir_t", (0.024, 0.025, 0.029))
    graph = composite("graphite", (0.026, 0.0285, 0.033), (0.250, 0.262, 0.280))
    clair = composite("graphite_c", (0.098, 0.104, 0.113), (0.460, 0.470, 0.485))
    fonce = composite("graphite_f", (0.012, 0.0125, 0.014), (0.140, 0.147, 0.157))
    brun = tissu("brun_t", (0.105, 0.070, 0.036), 0.8)
    ambre = uni_("ambre_t", (0.780, 0.300, 0.012), rug=0.5, crasse=0.35, usure=0.6, usure_c=(0.90, 0.55, 0.18))
    sangle = tissu("sangle_t", (0.016, 0.016, 0.018), 0.7)
    fil = uni_("fil_t", (0.170, 0.175, 0.185), rug=0.8, crasse=0.2)
    acier = lambda A: mat(A, "vis_t", "acier", val=0.62, sat=0.2, rouille=0.0, usure=1.0, crasse=0.6)
    creux = uni_("creux_t", (0.006, 0.006, 0.007), rug=0.9, crasse=0.0)
    # ---------------------------------------------------------------- tête : casque intégral
    T = "tete"
    t.anneaux("coque", T, [(23.9, -5.0, 5.0, -5.3, 5.3, 1.6), (26.2, -5.7, 5.7, -5.9, 5.8, 1.9), (31.7, -5.7, 5.7, -5.8, 5.8, 1.9), (34.4, -4.1, 4.1, -3.8, 4.2, 1.5)], graph, biseau=0.14)
    t.plaque("front", T, "z", -5.0, -7.9, -5.1, 5.1, 29.5, 32.8, 1.0, 0.8, clair, biseau=0.12)
    t.plaque("machoire", T, "z", -4.8, -7.8, -4.2, 4.2, 23.3, 27.2, 1.2, 0.8, graph, biseau=0.12)
    t.bloc("fente", T, (-4.2, 27.1, -6.9), (4.2, 29.6, -5.6), noirT, sans=("b", "0_2", "0_6", "0_4"), densite=1.2)
    t.images["fente_0_0"] = lueur((255, 196, 92), (170, 66, 6))
    t.anneaux("montant", T, [(26.9, 4.1, 5.6, -7.5, -4.6, 0), (29.8, 4.1, 5.6, -7.5, -4.6, 0)], fonce, cote="m", bouts="", sans=("0_4",))
    t.plaque("oreille", T, "x", 5.4, 6.8, -2.8, 3.9, 25.5, 31.4, 0, 0.55, clair, cote="m", biseau=0.12)
    t.plaque("crete", T, "y", 34.1, 35.2, -1.9, 1.9, -3.4, 3.5, 0, 0.40, fonce)
    t.plaque("nuque", T, "z", 5.5, 6.9, -3.5, 3.5, 25.2, 30.8, 0, 0.55, clair)

    def d_tete(o, A):
        n, s = creux(A), acier(A)
        for x in (-2.4, -1.2, 0.0, 1.2, 2.4):                                                     # ouïes de la mâchoire
            o.b((x - 0.26, 24.3, -7.86), (x + 0.26, 26.1, -7.5), n, 0.08, 2)
        o.b((-3.0, 26.45, -7.98), (3.0, 26.75, -7.6), ambre(A), 0.06, 2)
        o.b((-4.0, 30.9, -7.98), (4.0, 31.12, -7.6), n, 0.03, 1)                                   # joint de la plaque frontale
        o.b((-0.9, 31.5, -8.05), (0.9, 32.2, -7.6), fonce(A), 0.12, 2)
        for x in (5.0, 6.72):
            del x
        for z in (-1.7, 2.8):                                                                      # oreille : vis, joint, voyant
            for y in (26.5, 30.4):
                o.vis((6.8, y, z), "east", 0.34, s, 0.16, "six")
        o.b((6.6, 27.7, -1.5), (6.92, 29.2, 2.6), n, 0.08, 2)
        for z in (-0.9, 0.2, 1.3):
            o.b((6.7, 27.85, z), (6.98, 29.05, z + 0.55), graph(A), 0.10, 2)
        for x in (-3.2, 3.2):                                                                      # coque : joints longs
            o.b((x - 0.07, 32.0, -4.6), (x + 0.07, 34.6, 5.0), n, 0.02, 1)
        for x in (-2.4, 2.4):
            for y in (26.4, 29.6):
                o.vis((x, y, 6.9), "south", 0.34, s, 0.16, "six")
        o.b((-1.6, 27.2, 6.7), (1.6, 28.8, 7.05), n, 0.08, 2)
    D_(t, T, d_tete)
    # ---------------------------------------------------------------- torse
    T = "torse"
    t.anneaux("corps", T, [(11.8, -4.2, 4.2, -2.35, 2.35, 0), (24.0, -4.2, 4.2, -2.35, 2.35, 0)], noirT, bouts="")
    t.plaque("col_av", T, "z", -2.2, -6.5, -5.4, 5.4, 21.9, 24.6, 0, 0.75, fonce, biseau=0.12)
    t.anneaux("col_c", T, [(21.9, 4.7, 7.0, -5.2, 5.4, 0), (25.0, 4.7, 7.0, -5.2, 5.4, 0), (25.7, 5.1, 6.5, -4.8, 5.0, 0)], fonce, cote="m", bouts="1", biseau=0.12)
    t.plaque("col_ar", T, "z", 2.4, 6.5, -5.4, 5.4, 21.9, 26.6, 0, 0.75, fonce, biseau=0.12)
    t.plaque("poitrine", T, "z", -2.2, -5.9, -5.3, 5.3, 17.3, 23.2, 1.4, 1.0, graph, biseau=0.13)
    t.plaque("sternum", T, "z", -5.6, -6.6, -2.7, 2.7, 18.3, 21.8, 0, 0.35, clair)
    t.plaque("ventre", T, "z", -2.2, -5.0, -4.7, 4.7, 12.8, 17.1, 0, 0.6, graph)
    for i, x in enumerate((-3.0, 0.0, 3.0)):
        t.plaque(f"poche{i}", T, "z", -4.8, -6.5, x - 1.35, x + 1.35, 13.1, 16.5, 0, 0.35, brun, biseau=0.12)
    t.plaque("dos", T, "z", 2.2, 5.3, -5.1, 5.1, 13.2, 22.8, 1.4, 0.9, graph, biseau=0.13)
    t.plaque("echine", T, "z", 5.1, 6.3, -2.3, 2.3, 14.4, 21.4, 0, 0.4, clair)
    t.plaque("flanc", T, "x", 4.1, 5.5, -2.4, 2.4, 13.3, 19.6, 0, 0.45, fonce, cote="m")
    t.anneaux("ceinture", T, [(11.0, -5.0, 5.0, -3.2, 3.2, 0), (12.8, -5.0, 5.0, -3.2, 3.2, 0)], sangle, bouts="0")
    t.plaque("bas_ventre", T, "z", -2.2, -4.4, -2.8, 2.8, 6.6, 12.2, 1.2, 0.6, graph)

    def d_torse(o, A):
        n, s, am, f, sg = creux(A), acier(A), ambre(A), fil(A), sangle(A)
        o.b((-4.1, 17.9, -6.02), (4.1, 18.05, -5.6), n, 0.02, 1)
        for x in (-3.9, 3.9):                                                                      # attaches des plaques de poitrine
            o.b((x - 0.55, 21.2, -6.3), (x + 0.55, 23.0, -5.5), sg, 0.10, 2)
            o.boucle(x, 21.0, -5.95, fonce(A), 1.3, 0.9)
            o.vis((x, 18.8, -5.9), "north", 0.36, s, 0.16, "six")
        o.b((-1.9, 21.0, -6.72), (1.9, 21.35, -6.4), am, 0.06, 2)                                  # filet ambre du sternum
        for k in range(3):
            o.b((-1.7, 18.9 + 0.62 * k, -6.68), (1.7, 19.2 + 0.62 * k, -6.4), n, 0.05, 2)
        for i, x in enumerate((-3.0, 0.0, 3.0)):                                                   # poches de munitions : rabat, languette ambre
            o.b((x - 1.38, 15.2, -6.72), (x + 1.38, 16.6, -5.4), brun(A), 0.16, 3)
            o.b((x - 0.32, 14.5, -6.86), (x + 0.32, 15.8, -6.5), sg, 0.08, 2)
            o.tour(x - 1.15, 13.4, x + 1.15, 14.9, -6.52, f)
        for x in (-4.4, 4.4):
            o.b((x - 0.22, 12.9, -5.12), (x + 0.22, 17.0, -4.8), sg, 0.05, 2)
        o.b((-1.2, 11.1, -3.62), (1.2, 12.7, -3.1), clair(A), 0.16, 3)                             # boucle de ceinture
        o.b((-0.7, 11.5, -3.72), (0.7, 12.3, -3.5), n, 0.08, 2)
        for x in (-3.7, 3.7):
            o.b((x - 0.6, 11.0, -3.5), (x + 0.6, 12.8, -3.0), noirT(A), 0.12, 2)
        for y in (7.9, 9.3, 10.7):                                                                 # bas-ventre : trois lames souples cousues
            o.b((-2.5, y, -4.55), (2.5, y + 0.16, -4.2), n, 0.03, 1)
            o.couture((-2.3, y - 0.22, -4.42), (2.3, y - 0.22, -4.42), f)
        o.b((-3.6, 21.6, 5.2), (3.6, 21.9, 5.5), n, 0.03, 1)
        for y in (15.4, 17.2, 19.0):                                                               # échine : grille d'aération
            o.b((-1.6, y, 6.1), (1.6, y + 0.75, 6.42), n, 0.06, 2)
        o.b((-1.6, 20.5, 6.1), (1.6, 20.85, 6.45), am, 0.06, 2)
        for x in (-4.0, 4.0):
            for y in (14.6, 21.4):
                o.vis((x, y, 5.3), "south", 0.36, s, 0.16, "six")
        o.molle(-4.2, -2.6, (16.2, 17.6, 19.0), 5.3, sg, f)
        o.molle(2.6, 4.2, (16.2, 17.6, 19.0), 5.3, sg, f)
        for y in (14.6, 16.4, 18.2):                                                               # flanc : trois sangles
            o.b((5.4, y - 0.35, -2.5), (5.66, y + 0.35, 2.5), sg, 0.06, 2)
            o.b((5.55, y - 0.45, -0.5), (5.82, y + 0.45, 0.5), fonce(A), 0.10, 2)
        o.tour(-4.6, 22.3, 4.6, 24.1, -6.5, f, pas=0.5)                                            # col matelassé
        for x in (-2.7, 0.0, 2.7):
            o.b((x - 0.06, 22.2, -6.6), (x + 0.06, 24.2, -6.3), n, 0.02, 1)
            o.b((x - 0.06, 22.4, 6.3), (x + 0.06, 26.2, 6.6), n, 0.02, 1)
        o.tour(-4.6, 22.4, 4.6, 26.0, 6.5, f, pas=0.5)
    D_(t, T, d_torse)
    # ---------------------------------------------------------------- bras
    T = "bras"
    t.anneaux("manche", T, [(13.0, 3.8, 8.3, -2.3, 2.3, 0), (22.5, 3.8, 8.3, -2.3, 2.3, 0)], noirT, bouts="", bosse=[(1.6, 0.16)])
    t.anneaux("epaule", T, [(3.6, -3.9, 3.9, 19.2, 25.3, 1.4), (9.0, -4.1, 4.1, 18.8, 25.5, 1.5), (10.4, -3.0, 3.0, 20.1, 24.3, 1.1)], graph, axe="x", bouts="1", biseau=0.14)
    t.plaque("epaule_h", T, "y", 25.2, 26.6, 4.3, 9.0, -3.1, 3.1, 0, 0.6, clair, biseau=0.12)
    t.anneaux("bande", T, [(16.9, 3.55, 8.65, -2.65, 2.65, 0), (18.3, 3.55, 8.65, -2.65, 2.65, 0)], sangle, bouts="0")
    t.anneaux("avant_bras", T, [(12.6, 3.7, 8.7, -2.9, 2.8, 0.8), (16.6, 3.4, 9.1, -3.3, 3.2, 1.0)], graph, bouts="01", biseau=0.13)
    t.plaque("plaque_ab", T, "x", 8.6, 10.0, -2.3, 2.3, 12.9, 16.5, 0, 0.45, clair)
    t.anneaux("gant", T, [(10.2, 4.0, 8.5, -2.6, 2.4, 0), (12.9, 3.8, 8.7, -2.7, 2.6, 0)], brun, bouts="0")

    def d_bras(o, A):
        n, s, am, f = creux(A), acier(A), ambre(A), fil(A)
        o.b((10.25, 21.0, -2.2), (10.56, 21.5, 2.2), am, 0.08, 2)                                  # trait ambre de l'épaule
        o.b((9.05, 18.9, -3.6), (9.2, 19.05, 3.6), n, 0.02, 1)
        for z in (-3.0, 3.0):
            o.b((4.4, 19.6, z - 0.12 if z < 0 else z), (4.55, 25.0, z + 0.12), n, 0.02, 1)
        o.b((4.0, 21.6, -4.28), (8.8, 21.8, -3.9), n, 0.03, 1)
        o.b((4.0, 21.6, 3.9), (8.8, 21.8, 4.28), n, 0.03, 1)
        for x in (5.1, 8.2):
            for z in (-2.3, 2.3):
                o.vis((x, 26.6, z), "up", 0.32, s, 0.15, "six")
        o.b((5.6, 26.5, -1.4), (7.7, 26.75, 1.4), fonce(A), 0.12, 2)
        for y in (13.7, 15.6):
            o.b((9.85, y - 0.1, -1.7), (10.12, y + 0.1, 1.7), n, 0.03, 1)
            for z in (-1.6, 1.6):
                o.vis((10.0, y - 0.55, z), "east", 0.26, s, 0.12, "six") if y > 15 else None
        o.b((5.5, 17.0, -2.95), (7.0, 18.2, -2.55), fonce(A), 0.14, 2)                             # boucle de la bande
        for x in (4.4, 5.5, 6.6, 7.7):                                                             # phalanges renforcées
            o.b((x - 0.45, 11.0, -2.95), (x + 0.45, 12.3, -2.4), graph(A), 0.18, 3)
    D_(t, T, d_bras)
    ecusson(t, RARETES["titan"][2], 10.35, 22.6)
    # ---------------------------------------------------------------- jambe
    T = "jambe"
    t.anneaux("pantalon", T, [(2.0, 0.05, 4.3, -2.3, 2.3, 0), (12.0, 0.05, 4.4, -2.4, 2.4, 0)], noirT, bouts="", bosse=[(1.6, 0.14)])
    t.anneaux("cuisse", T, [(7.5, 0.02, 4.9, -3.0, 2.8, 0.8), (11.6, 0.02, 5.4, -3.3, 3.0, 1.0)], graph, bouts="01", biseau=0.13)
    t.plaque("cuisse_p", T, "z", -3.0, -4.6, 0.45, 4.7, 7.9, 11.5, 0, 0.5, clair)
    t.plaque("genou", T, "z", -2.1, -5.2, 0.15, 4.9, 4.7, 7.9, 1.1, 0.8, fonce, biseau=0.13)
    t.anneaux("tibia", T, [(2.4, 0.05, 4.7, -3.1, 2.8, 0), (5.0, 0.05, 4.8, -3.1, 2.8, 0)], graph, bouts="1")
    t.plaque("tibia_p", T, "z", -3.0, -4.5, 0.55, 4.3, 2.3, 4.9, 0, 0.4, clair)
    t.anneaux("semelle", T, [(0.0, -0.05, 4.9, -5.2, 3.3, 1.0), (1.0, -0.05, 4.9, -5.2, 3.3, 1.0)], creux, bouts="", biseau=0.08)
    t.anneaux("botte", T, [(0.9, 0.05, 4.8, -5.0, 3.2, 1.0), (1.9, 0.05, 4.8, -4.8, 3.2, 1.0), (2.8, 0.1, 4.7, -3.4, 3.0, 0.8)], noirT, bouts="1", biseau=0.12)

    def d_jambe(o, A):
        n, s, am, f, sg = creux(A), acier(A), ambre(A), fil(A), sangle(A)
        o.b((0.9, 10.55, -4.72), (4.2, 10.85, -4.4), am, 0.06, 2)
        o.b((0.8, 9.1, -4.7), (4.3, 9.25, -4.4), n, 0.03, 1)
        for x in (1.2, 3.95):
            o.vis((x, 8.5, -4.6), "north", 0.28, s, 0.13, "six")
        o.b((1.3, 5.6, -5.4), (3.7, 6.9, -5.0), graph(A), 0.20, 3)                                 # coque du genou
        for y in (5.0, 7.4):
            o.b((0.0, y - 0.25, -2.5), (5.0, y + 0.25, 2.55), sg, 0.06, 2)
        o.b((0.9, 3.55, -4.62), (3.95, 3.7, -4.3), n, 0.03, 1)
        o.b((0.3, 1.0, -5.3), (4.5, 1.9, -3.6), graph(A), 0.24, 3)                                 # bout de botte renforcé
        for k in range(6):
            o.b((-0.1, 0.0, -4.4 + 1.25 * k), (4.95, 0.45, -3.75 + 1.25 * k), n, 0.05, 1)
        o.b((4.85, 8.0, -2.0), (5.5, 11.2, 1.8), noirT(A), 0.2, 3)                                 # poche de cuisse
        o.b((5.3, 9.9, -2.1), (5.62, 11.3, 1.9), noirT(A), 0.12, 2)
        o.b((5.5, 9.5, -0.35), (5.72, 10.6, 0.35), am, 0.07, 2)
    D_(t, T, d_jambe)
    return t


# =============================================================================================== VIPÈRE
def vipere():
    t = Tenue("vipere")
    ca = lambda A: mat(A, "camo_v", "camo", (0.400, 0.290, 0.165), (((0.150, 0.088, 0.044), 0.53), ((0.150, 0.140, 0.064), 0.57), ((0.560, 0.450, 0.290), 0.62)), 2.5)
    kaki = tissu("kaki_v", (0.105, 0.112, 0.052), 0.75)
    kaki2 = tissu("kaki_v2", (0.070, 0.075, 0.036), 0.75)
    coyote = tissu("coyote_v", (0.255, 0.165, 0.082), 0.75)
    cheche = lambda A: mat(A, "cheche_v", "toile", (0.350, 0.270, 0.160), 0.52, usure=0.5, crasse=0.7, tache=0.25, trame=0.22)
    noirP = composite("noir_v", (0.018, 0.018, 0.020), (0.135, 0.138, 0.142))
    sangle = tissu("sangle_v", (0.030, 0.028, 0.021), 0.7)
    fil = uni_("fil_v", (0.300, 0.280, 0.190), rug=0.8, crasse=0.2)
    gantT = tissu("gant_v", (0.052, 0.043, 0.030), 0.8)
    acier = lambda A: mat(A, "vis_v", "acier", val=0.6, sat=0.3, rouille=0.0, usure=1.0, crasse=0.6)
    creux = uni_("creux_v", (0.006, 0.006, 0.006), rug=0.9, crasse=0.0)
    T = "tete"
    t.anneaux("cheche", T, [(22.8, -4.3, 4.3, -4.4, 4.2, 1.3), (25.0, -4.9, 4.9, -5.2, 4.7, 1.5), (27.6, -4.6, 4.6, -4.8, 4.6, 1.2)], cheche, bouts="01", bosse=[(1.7, 0.42), (0.7, 0.10)])
    t.anneaux("casque", T, [(29.3, -5.1, 5.1, -5.2, 5.3, 1.6), (32.0, -5.1, 5.1, -5.1, 5.3, 1.7), (34.1, -3.7, 3.7, -3.5, 3.9, 1.4)], ca, bouts="01", biseau=0.13)
    t.plaque("nuque", T, "z", 3.0, 5.5, -4.4, 4.4, 26.6, 29.4, 0, 0.45, ca)
    t.plaque("masque", T, "z", -4.0, -6.2, -4.7, 4.7, 26.9, 30.2, 0.9, 0.55, noirP, biseau=0.12)
    t.plaque("lentille", T, "z", -5.9, -6.65, -3.9, 3.9, 27.5, 29.6, 0, 0.28, noirP, densite=1.3)
    t.images["lentille_b1_0"] = verre((255, 168, 40), (196, 74, 8), (255, 236, 176))
    t.plaque("rail", T, "x", 5.0, 5.9, -3.2, 3.6, 29.6, 31.3, 0, 0.30, noirP, cote="m")
    t.plaque("coquille", T, "x", 4.5, 6.5, -1.5, 2.1, 25.7, 29.6, 0.8, 0.55, kaki2, cote="m", biseau=0.12)
    t.plaque("platine", T, "z", -4.8, -6.1, -1.25, 1.25, 30.6, 33.0, 0, 0.30, noirP)
    t.plaque("lest", T, "z", 5.1, 6.5, -2.0, 2.0, 29.8, 32.3, 0, 0.35, kaki)

    def d_tete(o, A):
        n, s, sg, f = creux(A), acier(A), sangle(A), fil(A)
        for y0, y1, z in ((26.4, 25.2, -5.0), (25.3, 23.7, -5.2)):                                      # deux gros plis drapés du chèche
            o.tube([(-4.75, y0, -1.5), (-3.6, (y0 + y1) / 2 + 0.2, -4.6), (-0.6, y1, z), (2.4, y1 + 0.25, z + 0.15), (4.0, (y0 + y1) / 2 + 0.5, -4.2), (4.75, y0 + 0.2, -1.5)], 0.46, cheche(A), 12)
        o.b((-5.25, 27.7, -4.6), (5.25, 29.1, 3.6), sg, 0.15, 2)                                       # sangle du masque, autour de la tête
        for x in (-1.7, 1.7):
            o.b((x - 0.8, 33.2, -2.9), (x + 0.8, 33.45, 2.9), kaki2(A), 0.06, 2) if False else None
        o.b((-3.0, 33.95, -2.2), (3.0, 34.2, 2.6), coyote(A), 0.10, 2)                                 # velcro du dessus
        o.couture((-2.8, 34.2, -2.0), (2.8, 34.2, -2.0), f)
        o.couture((-2.8, 34.2, 2.4), (2.8, 34.2, 2.4), f)
        for z in (-2.4, -1.1, 0.2, 1.5, 2.8):                                                          # crans du rail
            o.b((5.82, 29.9, z - 0.18), (6.02, 31.0, z + 0.18), n, 0.03, 1)
        for y in (31.1, 32.5):
            o.vis((-0.75, y, -6.1), "north", 0.24, s, 0.12)
            o.vis((0.75, y, -6.1), "north", 0.24, s, 0.12)
        o.b((-0.45, 31.3, -6.35), (0.45, 32.3, -6.0), n, 0.06, 2)
        o.cyl((6.4, 27.6, 0.3), (6.68, 27.6, 0.3), 1.05, noirP(A), 24, 0.10)
        o.tube([(6.3, 26.6, -1.2), (6.1, 25.6, -3.0), (4.6, 25.0, -5.0), (2.6, 25.1, -5.75)], 0.16, noirP(A), 8)      # micro
        o.b((1.6, 24.75, -6.0), (2.9, 25.45, -5.4), noirP(A), 0.16, 3)
        o.tour(-1.7, 30.1, 1.7, 32.0, 6.5, f)
        for x in (-3.4, 3.4):
            o.b((x - 0.35, 29.0, 5.2), (x + 0.35, 33.0, 5.5), sg, 0.06, 2)
        o.b((-4.3, 27.05, -6.3), (4.3, 27.3, -5.9), n, 0.04, 1)
    D_(t, T, d_tete)
    T = "torse"
    t.anneaux("corps", T, [(11.8, -4.25, 4.25, -2.4, 2.4, 0), (24.1, -4.25, 4.25, -2.4, 2.4, 0)], ca, bouts="1", bosse=[(1.8, 0.14)])
    t.plaque("porte_av", T, "z", -2.2, -3.9, -4.0, 4.0, 13.2, 23.0, 1.1, 0.5, kaki, biseau=0.12)
    t.plaque("porte_ar", T, "z", 2.2, 3.9, -4.0, 4.0, 13.2, 23.0, 1.1, 0.5, kaki, biseau=0.12)
    t.anneaux("bretelle", T, [(22.4, 1.9, 3.7, -3.1, 3.1, 0), (24.7, 1.9, 3.7, -2.9, 2.9, 0)], kaki2, cote="m", bouts="1")
    t.plaque("cote", T, "x", 4.1, 5.0, -2.6, 2.6, 13.6, 18.6, 0, 0.30, kaki2, cote="m")
    for i, x in enumerate((-2.6, 0.0, 2.6)):
        t.plaque(f"chargeur{i}", T, "z", -3.7, -5.6, x - 1.18, x + 1.18, 13.5, 18.0, 0, 0.30, coyote, biseau=0.10)
    t.plaque("admin", T, "z", -3.7, -4.7, -3.3, 1.0, 19.5, 22.2, 0, 0.25, kaki2)
    t.plaque("radio", T, "z", -3.0, -5.2, -4.9, -2.9, 0, 1, 0, 0.1, noirP) if False else None
    t.anneaux("radio", T, [(18.7, 2.5, 4.5, -5.1, -3.4, 0), (22.8, 2.5, 4.5, -5.1, -3.4, 0)], noirP, bouts="1")
    t.anneaux("antenne", T, [(22.8, 3.75, 4.2, -4.6, -4.15, 0), (28.4, 3.8, 4.15, -4.55, -4.2, 0)], noirP, bouts="1")
    t.anneaux("ceinture", T, [(11.0, -4.8, 4.8, -2.9, 2.9, 0), (12.7, -4.8, 4.8, -2.9, 2.9, 0)], sangle, bouts="01")
    t.plaque("trousse", T, "z", 2.7, 4.7, -2.3, 2.3, 10.6, 13.4, 0, 0.35, coyote)

    def d_torse(o, A):
        n, s, sg, f = creux(A), acier(A), sangle(A), fil(A)
        for i, x in enumerate((-2.6, 0.0, 2.6)):                                                       # chargeurs qui dépassent, rabats élastiques
            o.b((x - 0.88, 16.8, -5.3), (x + 0.88, 19.2, -4.0), noirP(A), 0.14, 3)
            o.b((x - 1.22, 15.9, -5.74), (x + 1.22, 16.6, -4.2), sg, 0.10, 2)
            o.b((x - 0.25, 16.3, -5.95), (x + 0.25, 17.7, -5.6), kaki2(A), 0.08, 2)
            o.tour(x - 1.0, 13.8, x + 1.0, 15.6, -5.62, f)
        o.b((-3.1, 21.3, -4.86), (0.8, 21.55, -4.6), n, 0.03, 1)                                        # fermeture de la poche admin
        o.tour(-3.05, 19.8, 0.75, 21.95, -4.72, f)
        o.b((-2.7, 20.1, -4.84), (-0.2, 21.0, -4.6), coyote(A), 0.06, 2)
        o.b((2.75, 21.4, -5.24), (4.25, 22.4, -5.0), uni_("lcd_v", (0.10, 0.20, 0.12), rug=0.3, crasse=0.3)(A), 0.05, 2)      # radio
        for k in range(4):
            o.b((2.8, 19.3 + 0.42 * k, -5.26), (4.2, 19.5 + 0.42 * k, -5.0), n, 0.03, 1)
        o.cyl((3.0, 22.7, -4.3), (3.0, 23.3, -4.3), 0.28, noirP(A), 14, 0.05)
        for x in (-3.2, 3.2):
            o.boucle(x, 23.0, -3.6, noirP(A), 1.1, 0.8)
        o.molle(-3.6, 3.6, (13.9, 15.3, 16.7, 18.1, 19.5), 3.9, sg, f)
        o.b((-1.6, 21.0, 3.8), (1.6, 22.0, 4.12), kaki2(A), 0.10, 2)
        o.b((-0.9, 22.4, 3.3), (0.9, 23.4, 3.9), sg, 0.16, 3)                                           # poignée de traction
        for y in (14.6, 16.2, 17.8):
            o.b((4.9, y - 0.3, -2.7), (5.14, y + 0.3, 2.7), sg, 0.05, 2)
        o.b((-0.9, 11.1, -3.25), (0.9, 12.6, -2.8), noirP(A), 0.14, 3)
        for x in (-3.4, 3.3):
            o.b((x - 0.95, 10.4, -3.9), (x + 0.95, 12.8, -2.8), coyote(A), 0.22, 3)
            o.b((x - 1.0, 11.9, -4.05), (x + 1.0, 12.9, -2.8), coyote(A), 0.14, 2)
        o.tour(-2.0, 10.9, 2.0, 13.0, 4.7, f)
        o.b((-0.6, 11.4, 4.6), (0.6, 12.6, 4.86), uni_("croix_v", (0.36, 0.030, 0.022), crasse=0.4)(A), 0.05, 2)
    D_(t, T, d_torse)
    T = "bras"
    t.anneaux("manche", T, [(13.8, 3.8, 8.3, -2.3, 2.3, 0.6), (24.3, 3.8, 8.3, -2.3, 2.3, 0.6)], ca, bouts="1", bosse=[(1.7, 0.16)])
    t.plaque("poche_b", T, "x", 8.1, 8.9, -1.7, 1.7, 18.8, 22.4, 0, 0.25, ca)
    t.plaque("coude", T, "z", 2.1, 3.1, 4.3, 7.8, 16.4, 19.0, 0, 0.35, noirP)
    t.anneaux("gant", T, [(11.5, 3.9, 8.1, -2.2, 2.1, 0), (14.6, 3.7, 8.4, -2.45, 2.4, 0)], gantT, bouts="01")

    def d_bras(o, A):
        n, f, sg = creux(A), fil(A), sangle(A)
        o.b((3.7, 15.2, -2.45), (8.4, 15.8, 2.45), sg, 0.08, 2)
        o.b((3.6, 14.1, -2.6), (8.5, 14.7, 2.55), sg, 0.10, 2)
        o.b((8.8, 21.4, -1.6), (9.04, 21.7, 1.6), n, 0.03, 1)
        for x in (4.5, 5.55, 6.6, 7.65):
            o.b((x - 0.42, 12.2, -2.6), (x + 0.42, 13.3, -2.0), noirP(A), 0.20, 3)
        o.b((4.8, 16.9, 2.95), (7.3, 18.5, 3.25), noirP(A), 0.2, 3)
        o.couture((8.3, 19.0, -2.1), (8.3, 23.5, -2.1), f)
    D_(t, T, d_bras)
    ecusson(t, RARETES["vipere"][2], 8.75, 20.4)
    T = "jambe"
    t.anneaux("pantalon", T, [(3.6, 0.05, 4.25, -2.3, 2.3, 0.6), (12.1, 0.05, 4.3, -2.35, 2.35, 0.6)], ca, bouts="", bosse=[(1.7, 0.18)])
    t.plaque("genou", T, "z", -2.0, -4.1, 0.25, 4.2, 4.6, 7.9, 0.9, 0.7, noirP, biseau=0.13)
    t.anneaux("sangles_g", T, [(5.5, -0.05, 4.45, -2.5, 2.5, 0), (6.6, -0.05, 4.45, -2.5, 2.5, 0)], sangle, bouts="01")
    t.plaque("holster", T, "x", 4.1, 5.8, -1.7, 1.5, 6.6, 11.2, 0, 0.30, noirP, cote="d")
    t.plaque("poche_c", T, "x", 4.1, 5.5, -1.9, 1.9, 6.6, 11.2, 0, 0.30, ca, cote="g")
    t.plaque("rabat_c", T, "x", 5.2, 5.8, -2.05, 2.05, 9.6, 11.3, 0, 0.15, kaki, cote="g")
    t.anneaux("botte", T, [(0.9, 0.0, 4.4, -3.9, 2.7, 0.8), (1.9, 0.0, 4.4, -3.7, 2.7, 0.8), (2.9, 0.05, 4.35, -2.6, 2.5, 0.6), (4.7, 0.0, 4.4, -2.6, 2.6, 0.6)], coyote, bouts="1", biseau=0.12)
    t.anneaux("semelle", T, [(0.0, -0.05, 4.5, -4.1, 2.8, 0.8), (1.0, -0.05, 4.5, -4.1, 2.8, 0.8)], tissu("semelle_v", (0.060, 0.044, 0.030), 0.5), bouts="", biseau=0.10)

    def d_jambe(o, A):
        n, f, sg = creux(A), fil(A), sangle(A)
        o.b((1.1, 5.3, -4.32), (3.35, 7.2, -3.9), noirP(A), 0.28, 3)
        o.b((1.3, 6.1, -4.45), (3.15, 6.35, -4.2), n, 0.05, 1)
        o.b((-0.05, 8.9, -2.55), (4.5, 9.5, 2.55), sg, 0.06, 2)                                         # sangle de cuisse
        o.b((4.8, 10.3, -1.3), (5.9, 12.0, 0.9), noirP(A), 0.24, 3)                                     # crosse du pistolet
        o.b((5.7, 8.6, -1.75), (5.98, 9.2, 1.55), sg, 0.06, 2)
        for k in range(4):                                                                             # lacets
            o.b((1.1, 2.5 + 0.55 * k, -2.86 - 0.1 * (3 - k)), (3.3, 2.7 + 0.55 * k, -2.4), n, 0.05, 1)
        o.b((0.4, 1.0, -4.05), (4.0, 1.8, -2.9), tissu("semelle_v", (0.060, 0.044, 0.030))(A), 0.22, 3)
        for k in range(5):
            o.b((-0.1, 0.0, -3.5 + 1.25 * k), (4.55, 0.4, -2.9 + 1.25 * k), n, 0.05, 1)
    D_(t, T, d_jambe)
    return t


# =============================================================================================== BÉLIER
def belier():
    t = Tenue("belier")
    bleu = tissu("bleu_b", (0.020, 0.032, 0.070), 0.75)
    nuit = tissu("nuit_b", (0.010, 0.013, 0.022), 0.7)
    graph = composite("graph_b", (0.026, 0.040, 0.078), (0.230, 0.300, 0.430))
    clair = composite("clair_b", (0.092, 0.114, 0.152), (0.420, 0.480, 0.570))
    fonce = composite("fonce_b", (0.013, 0.017, 0.028), (0.140, 0.170, 0.220))
    sangle = tissu("sangle_b", (0.011, 0.012, 0.015), 0.7)
    refl = uni_("reflet_b", (0.520, 0.560, 0.610), rug=0.35, crasse=0.35, usure=0.5, usure_c=(0.8, 0.84, 0.9))
    fil = uni_("fil_b", (0.130, 0.150, 0.190), rug=0.8, crasse=0.2)
    acier = lambda A: mat(A, "vis_b", "acier", val=0.7, sat=0.3, rouille=0.0, usure=1.0, crasse=0.6)
    creux = uni_("creux_b", (0.004, 0.005, 0.007), rug=0.9, crasse=0.0)
    T = "tete"
    t.anneaux("cagoule", T, [(22.8, -4.1, 4.1, -4.0, 4.1, 1.0), (28.6, -4.35, 4.35, -4.35, 4.35, 0.9)], nuit, bouts="0", bosse=[(1.6, 0.16)])
    t.anneaux("casque", T, [(28.3, -5.4, 5.4, -5.3, 5.7, 1.8), (32.0, -5.4, 5.4, -5.2, 5.7, 1.9), (34.4, -3.9, 3.9, -3.5, 4.2, 1.5)], graph, bouts="01", biseau=0.14)
    t.plaque("garde", T, "x", 4.2, 5.9, -2.4, 3.6, 24.4, 28.8, 0.9, 0.5, fonce, cote="m", biseau=0.12)
    t.plaque("nuque", T, "z", 3.6, 5.9, -3.9, 3.9, 24.8, 28.6, 0, 0.5, fonce)
    # visière : un pan de face, deux pans de côté, bandeau épais en haut
    t.anneaux("visiere", T, [(24.0, -5.5, 5.5, -7.0, -2.6, 2.3), (29.6, -5.7, 5.7, -7.3, -2.6, 2.4)], fonce, bouts="0", sans=("0_2", "0_3", "0_4", "0_5", "0_6"), densite=1.2, biseau=0.06)
    V = verre((92, 128, 158), (26, 44, 66), (226, 240, 252))
    t.images["visiere_0_0"] = V
    t.images["visiere_0_1"] = verre((70, 100, 128), (18, 32, 50), (170, 200, 224), reflet=0.6)
    t.images["visiere_0_7"] = verre((104, 142, 172), (30, 50, 74), (236, 246, 255), reflet=0.8)
    t.anneaux("bandeau", T, [(29.2, -6.0, 6.0, -7.7, -2.2, 2.5), (31.1, -6.0, 6.0, -7.5, -2.2, 2.5)], clair, bouts="01", sans=("0_3", "0_4", "0_5"), biseau=0.13)

    def d_tete(o, A):
        n, s, f = creux(A), acier(A), fil(A)
        o.b((-2.2, 29.85, -7.86), (2.2, 30.15, -7.4), n, 0.04, 1)
        for x in (-3.0, 3.0):
            o.vis((x, 30.1, -7.6), "north", 0.30, s, 0.14, "six")
        o.b((-0.35, 31.3, -5.6), (0.35, 34.5, 5.2), fonce(A), 0.10, 2)                                   # arête du casque
        for x in (-2.7, 2.7):
            o.b((x - 0.08, 32.1, -4.4), (x + 0.08, 34.5, 5.0), n, 0.02, 1)
        for y in (25.6, 27.4):
            for z in (-1.3, 2.5):
                o.vis((5.9, y, z), "east", 0.28, s, 0.13, "six")
        o.b((5.75, 26.2, -0.6), (6.05, 26.8, 1.8), n, 0.05, 2)
        for x in (-2.4, 0.0, 2.4):
            o.b((x - 0.7, 25.4, 5.8), (x + 0.7, 27.8, 6.05), n, 0.06, 2)
            o.b((x - 0.5, 25.6, 5.8), (x + 0.5, 27.6, 6.14), fonce(A), 0.14, 2)
        o.b((-1.6, 29.2, 5.6), (1.6, 30.0, 5.9), refl(A), 0.06, 2)
        o.cyl((5.3, 30.0, -4.3), (6.3, 30.0, -4.3), 0.95, graph(A), 24, 0.12)                            # charnières
        o.vis((6.3, 30.0, -4.3), "east", 0.42, s, 0.16, "six")
        o.b((-3.6, 24.15, -4.3), (3.6, 24.6, -3.9), n, 0.04, 1)
    D_(t, T, d_tete)
    T = "torse"
    t.anneaux("corps", T, [(11.8, -4.2, 4.2, -2.35, 2.35, 0), (24.0, -4.2, 4.2, -2.35, 2.35, 0)], bleu, bosse=[(1.8, 0.12)])
    t.anneaux("col", T, [(22.0, -4.8, 4.8, -4.3, 4.4, 1.3), (24.7, -5.0, 5.0, -4.7, 4.7, 1.4)], nuit, bouts="1", biseau=0.13)
    t.plaque("plastron", T, "z", -2.2, -4.7, -4.6, 4.6, 13.2, 22.6, 1.2, 0.7, graph, biseau=0.13)
    t.plaque("pectoral", T, "z", -4.4, -5.6, -3.7, 3.7, 18.3, 21.9, 0, 0.4, clair, biseau=0.12)
    for i, x in enumerate((-2.9, 0.0, 2.9)):
        t.plaque(f"poche{i}", T, "z", -4.4, -5.9, x - 1.3, x + 1.3, 13.6, 17.3, 0, 0.30, bleu, biseau=0.10)
    t.plaque("dos", T, "z", 2.2, 4.8, -4.6, 4.6, 13.2, 22.6, 1.2, 0.7, graph, biseau=0.13)
    t.plaque("bandeau_d", T, "z", 4.6, 5.3, -3.6, 3.6, 18.9, 21.4, 0, 0.25, bleu)
    t.plaque("flanc", T, "x", 4.0, 5.1, -2.5, 2.5, 13.4, 19.2, 0, 0.35, nuit, cote="m")
    t.anneaux("ceinture", T, [(11.0, -4.9, 4.9, -3.0, 3.0, 0), (12.8, -4.9, 4.9, -3.0, 3.0, 0)], sangle, bouts="01")
    t.plaque("tablier", T, "z", -2.3, -4.1, -2.7, 2.7, 6.8, 12.1, 1.3, 0.5, bleu, biseau=0.12)

    def d_torse(o, A):
        n, s, sg, f, rf = creux(A), acier(A), sangle(A), fil(A), refl(A)
        o.b((-3.0, 20.5, -5.76), (3.0, 21.0, -5.4), rf, 0.06, 2)                                         # bande claire du pectoral
        o.b((-3.0, 19.0, -5.72), (3.0, 19.2, -5.4), n, 0.03, 1)
        for x in (-3.9, 3.9):
            o.b((x - 0.5, 20.0, -5.1), (x + 0.5, 23.6, -3.8), sg, 0.10, 2)
            o.boucle(x, 21.6, -5.0, fonce(A), 1.2, 0.9)
        for i, x in enumerate((-2.9, 0.0, 2.9)):
            o.b((x - 1.34, 16.0, -6.1), (x + 1.34, 17.4, -4.9), bleu(A), 0.16, 3)
            o.b((x - 0.35, 15.3, -6.24), (x + 0.35, 16.7, -5.9), sg, 0.08, 2)
            o.tour(x - 1.1, 13.9, x + 1.1, 15.7, -5.92, f)
        o.molle(-4.0, 4.0, (13.8, 15.2, 16.6), 4.8, sg, f)
        o.b((-3.0, 19.7, 5.2), (3.0, 20.6, 5.5), rf, 0.06, 2)
        o.tour(-4.0, 22.3, 4.0, 24.3, -4.72, f, pas=0.5)
        o.b((-1.0, 11.1, -3.4), (1.0, 12.7, -2.9), fonce(A), 0.16, 3)
        for x in (-3.5, 3.5):
            o.b((x - 0.8, 10.6, -3.8), (x + 0.8, 12.7, -2.9), nuit(A), 0.2, 3)
        for y in (8.2, 9.7, 11.0):
            o.couture((-2.2, y, -4.14), (2.2, y, -4.14), f)
        o.tour(-2.2, 7.4, 2.2, 11.6, -4.14, f)
        for y in (14.6, 16.4, 18.2):
            o.b((5.0, y - 0.32, -2.6), (5.26, y + 0.32, 2.6), sg, 0.05, 2)
    D_(t, T, d_torse)
    T = "bras"
    t.anneaux("manche", T, [(13.5, 3.8, 8.3, -2.3, 2.3, 0), (22.5, 3.8, 8.3, -2.3, 2.3, 0)], bleu, bouts="", bosse=[(1.7, 0.18)])
    t.anneaux("epaule", T, [(19.4, 3.5, 9.3, -3.2, 3.2, 1.1), (23.2, 3.4, 9.5, -3.4, 3.4, 1.3), (25.4, 3.6, 7.6, -2.3, 2.3, 0.8)], graph, bouts="1", biseau=0.15)
    t.plaque("coudiere", T, "z", 2.1, 3.4, 4.2, 7.9, 16.6, 19.4, 0, 0.4, fonce)
    t.anneaux("avant_bras", T, [(13.0, 3.6, 8.6, -2.8, 2.7, 0.7), (16.8, 3.4, 8.9, -3.0, 2.9, 0.8)], graph, bouts="01", biseau=0.13)
    t.plaque("plaque_ab", T, "z", -2.8, -3.9, 4.3, 7.9, 13.4, 16.5, 0, 0.35, clair)
    t.anneaux("gant", T, [(10.9, 3.9, 8.3, -2.4, 2.2, 0), (13.2, 3.8, 8.4, -2.5, 2.4, 0)], nuit, bouts="0")

    def d_bras(o, A):
        n, s, sg, f, rf = creux(A), acier(A), sangle(A), fil(A), refl(A)
        for y in (20.7, 22.3):                                                                         # épaulière souple : boudins cousus
            o.b((3.3, y - 0.09, -3.5), (9.6, y + 0.09, 3.5), n, 0.03, 1)
            o.couture((3.8, y + 0.28, -3.42), (9.0, y + 0.28, -3.42), f)
        o.b((4.2, 17.4, -2.5), (7.9, 18.0, 2.5), sg, 0.08, 2)
        o.b((4.9, 14.75, -4.06), (7.3, 15.15, -3.7), rf, 0.05, 2)
        for x in (4.7, 7.5):
            o.vis((x, 16.0, -3.9), "north", 0.24, s, 0.12, "six")
        for y in (13.8, 16.0):
            o.b((3.3, y - 0.22, -2.95), (9.0, y + 0.22, 2.95), sg, 0.05, 2) if False else None
        for x in (4.6, 5.65, 6.7, 7.75):
            o.b((x - 0.44, 11.7, -2.85), (x + 0.44, 12.9, -2.2), graph(A), 0.2, 3)
    D_(t, T, d_bras)
    ecusson(t, RARETES["belier"][2], 9.35, 21.5)
    T = "jambe"
    t.anneaux("pantalon", T, [(2.6, 0.05, 4.3, -2.3, 2.3, 0), (12.0, 0.05, 4.35, -2.4, 2.4, 0)], bleu, bouts="", bosse=[(1.7, 0.18)])
    t.plaque("poche_c", T, "x", 4.1, 5.9, -2.1, 2.1, 7.4, 11.4, 0, 0.4, bleu)
    t.plaque("cuisse", T, "z", -2.2, -3.6, 0.5, 4.2, 8.4, 11.6, 0, 0.4, nuit)
    t.plaque("genou", T, "z", -2.0, -4.9, 0.1, 4.5, 4.4, 8.3, 1.1, 0.9, graph, biseau=0.14)
    t.plaque("genou_c", T, "z", -4.6, -5.6, 1.1, 3.5, 5.4, 7.4, 0, 0.35, clair)
    t.anneaux("sangles_g", T, [(5.3, -0.05, 4.5, -2.5, 2.5, 0), (6.7, -0.05, 4.5, -2.5, 2.5, 0)], sangle, bouts="01")
    t.anneaux("botte", T, [(0.9, 0.0, 4.6, -4.5, 2.9, 0.9), (2.0, 0.0, 4.6, -4.3, 2.9, 0.9), (3.0, 0.05, 4.5, -2.8, 2.7, 0.7), (4.4, 0.0, 4.5, -2.8, 2.7, 0.7)], nuit, bouts="1", biseau=0.13)
    t.anneaux("semelle", T, [(0.0, -0.05, 4.7, -4.7, 3.0, 0.9), (1.0, -0.05, 4.7, -4.7, 3.0, 0.9)], creux, bouts="", biseau=0.10)

    def d_jambe(o, A):
        n, s, sg, f, rf = creux(A), acier(A), sangle(A), fil(A), refl(A)
        o.b((5.75, 10.0, -2.2), (6.1, 11.6, 2.2), bleu(A), 0.14, 2)
        o.b((6.0, 9.4, -0.4), (6.24, 10.7, 0.4), sg, 0.06, 2)
        o.b((-0.05, 9.2, -2.6), (5.95, 9.8, 2.6), sg, 0.06, 2)
        o.b((1.2, 10.3, -3.76), (3.5, 10.7, -3.4), rf, 0.05, 2)
        o.tour(0.9, 8.8, 3.8, 11.2, -3.62, f)
        for x in (0.9, 3.7):
            o.vis((x, 5.3, -4.9), "north", 0.26, s, 0.12, "six")
            o.vis((x, 7.5, -4.9), "north", 0.26, s, 0.12, "six")
        o.b((0.3, 1.0, -4.65), (4.3, 1.9, -3.3), fonce(A), 0.24, 3)
        for k in range(3):
            o.b((1.1, 2.7 + 0.55 * k, -3.05), (3.4, 2.9 + 0.55 * k, -2.6), n, 0.05, 1)
        for k in range(6):
            o.b((-0.1, 0.0, -4.0 + 1.2 * k), (4.75, 0.42, -3.4 + 1.2 * k), n, 0.05, 1)
    D_(t, T, d_jambe)
    return t


# =============================================================================================== CITADIN
VISAGE = "TRAVAIL/modeles/armures/tete_10_{}.png"


def _visage(angle, assombri=True):
    """Nouvelle tête du créateur de personnages (choix 10), prise de face ou de côté, posée telle quelle."""
    from PIL import Image

    def f(w, h):
        im = Image.open(VISAGE.format(angle)).convert("RGB").crop((126, 150, 877, 901)).resize((w, h), Image.LANCZOS)
        a = np.asarray(im).astype(float)
        if assombri:                                                                                   # ombre du bonnet et du foulard
            y = (np.mgrid[0:h, 0:w][0] + 0.5) / h
            a *= (1 - 0.55 * np.clip(1 - np.abs(y - 0.34) / 0.10, 0, 1) - 0.40 * np.clip((y - 0.86) / 0.14, 0, 1))[..., None]
        return np.clip(a, 0, 255).astype(np.uint8)
    return f


def citadin():
    t = Tenue("citadin")
    brun = tissu("brun_c", (0.185, 0.092, 0.040), 0.85, 0.7)
    brun2 = tissu("brun_c2", (0.115, 0.056, 0.026), 0.8, 0.7)
    sweat = tissu("sweat_c", (0.265, 0.280, 0.300), 0.5, 0.6)
    laine = lambda A: mat(A, "bonnet_c", "tricot", (0.470, 0.235, 0.036), 0.66)
    cote = lambda A: mat(A, "cote_c", "tricot", (0.090, 0.045, 0.022), 0.5)
    foul = lambda A: mat(A, "foulard_c", "toile", (0.032, 0.095, 0.260), 0.46, usure=0.6, crasse=0.5, tache=0.15, trame=0.20)
    jn = lambda A: mat(A, "jean_c", "jean", (0.060, 0.100, 0.175))
    jn2 = lambda A: mat(A, "jean_c2", "jean", (0.028, 0.048, 0.090))
    cuir = tissu("cuir_c", (0.215, 0.105, 0.040), 0.8, 0.7, 0.2)
    gomme = tissu("gomme_c", (0.420, 0.340, 0.225), 0.5, 0.8)
    peau = uni_("peau_c", (0.430, 0.255, 0.155), rug=0.7, crasse=0.25, grain=0.10)
    fil = uni_("fil_c", (0.420, 0.300, 0.150), rug=0.8, crasse=0.2)
    laiton = lambda A: mat(A, "laiton_c", "laiton", usure=0.9, crasse=0.6, val=0.9)
    creux = uni_("creux_c", (0.010, 0.008, 0.007), rug=0.9, crasse=0.0)
    T = "tete"
    t.anneaux("tete", T, [(24.0, -4.0, 4.0, -4.0, 4.0, 0), (32.0, -4.0, 4.0, -4.0, 4.0, 0)], peau, bouts="0", densite=1.25)
    t.images["tete_0_0"], t.images["tete_0_2"], t.images["tete_0_6"] = _visage(0), _visage(90), _visage(-90)
    t.anneaux("revers", T, [(28.9, -4.7, 4.7, -4.75, 4.75, 1.1), (29.4, -5.0, 5.0, -5.05, 5.05, 1.2), (31.6, -5.0, 5.0, -5.05, 5.05, 1.2), (32.0, -4.7, 4.7, -4.75, 4.75, 1.1)], laine, bouts="01", bosse=[(2.0, 0.12)])
    t.anneaux("bonnet", T, [(31.8, -4.55, 4.55, -4.6, 4.6, 1.2), (33.6, -4.2, 4.2, -4.2, 4.4, 1.3), (35.0, -2.4, 2.4, -2.2, 2.8, 0.9)], laine, bouts="1", bosse=[(2.2, 0.22)])

    def d_tete(o, A):
        o.b((1.6, 29.9, -5.22), (3.6, 31.1, -4.9), cuir(A), 0.12, 2)                                     # étiquette de cuir cousue, vierge
        o.tour(1.75, 30.05, 3.45, 30.95, -5.24, fil(A), pas=0.34, r=0.045)
    D_(t, T, d_tete)
    T = "torse"
    t.anneaux("sweat", T, [(10.9, -4.2, 4.2, -2.5, 2.5, 0), (24.1, -4.2, 4.2, -2.5, 2.5, 0)], sweat, bouts="01", bosse=[(1.9, 0.14)])
    t.anneaux("blouson_d", T, [(11.9, 1.5, 4.75, -3.15, -1.0, 0), (23.9, 1.5, 4.75, -3.15, -1.0, 0)], brun, cote="m", bouts="01", sans=("0_4",), bosse=[(2.0, 0.14)])
    t.anneaux("blouson_a", T, [(11.9, -4.75, 4.75, -1.1, 3.0, 0), (23.9, -4.75, 4.75, -1.1, 3.0, 0)], brun, bouts="01", sans=("0_0",), bosse=[(2.0, 0.14)])
    t.plaque("poche", T, "z", -3.0, -3.65, 1.9, 4.4, 17.6, 21.0, 0, 0.18, brun2, cote="m")
    t.anneaux("revers_col", T, [(22.3, 1.2, 4.0, -3.7, -2.0, 0), (24.4, 1.9, 4.5, -3.3, -1.2, 0)], brun2, cote="m", bouts="1", biseau=0.12)
    t.anneaux("capuche", T, [(21.6, -4.2, 4.2, 1.6, 4.4, 0.8), (24.2, -4.7, 4.7, 1.2, 5.3, 1.1), (26.0, -4.3, 4.3, 2.4, 5.2, 1.0)], sweat, bouts="01", biseau=0.15, bosse=[(1.8, 0.20)])
    t.anneaux("foulard", T, [(22.4, -3.9, 3.9, -3.9, 3.4, 1.2), (23.8, -4.3, 4.3, -4.3, 3.8, 1.4), (25.2, -4.0, 4.0, -4.1, 3.6, 1.2)], foul, bouts="01", bosse=[(1.4, 0.34), (0.6, 0.08)])
    t.anneaux("pan", T, [(19.9, -0.9, 0.9, -3.6, -2.9, 0), (22.8, -1.7, 1.7, -4.3, -3.0, 0)], foul, bouts="0", bosse=[(1.2, 0.20)])
    t.anneaux("bord", T, [(11.1, -4.85, 4.85, -3.25, 3.1, 0), (12.5, -4.85, 4.85, -3.25, 3.1, 0)], cote, bouts="01", sans=())

    def d_torse(o, A):
        n, f, la = creux(A), fil(A), laiton(A)
        for k in range(34):                                                                             # fermeture à glissière ouverte
            y = 12.6 + 0.30 * k
            o.b((1.42, y, -3.32), (1.66, y + 0.16, -3.0), la, 0.03, 1)
        o.b((1.9, 20.0, -3.84), (4.4, 21.1, -3.4), brun2(A), 0.12, 2)                                    # rabat de la poche
        o.cyl((3.15, 20.35, -3.8), (3.15, 20.35, -3.98), 0.26, la, 18, 0.05)
        o.tour(2.05, 17.8, 4.25, 19.8, -3.68, f, pas=0.36, r=0.05)
        o.b((2.1, 14.2, -3.28), (2.4, 16.9, -3.0), n, 0.05, 2)                                           # poche en biais
        o.couture((1.9, 14.0, -3.22), (1.9, 17.1, -3.22), f)
        o.couture((4.5, 12.8, -3.2), (4.5, 23.4, -3.2), f)
        for x in (-0.75, 0.75):                                                                         # cordons du sweat
            o.tube([(x, 22.4, -2.9), (x * 1.1, 20.0, -2.8), (x * 0.95, 17.6, -2.75)], 0.13, uni_("cordon", (0.62, 0.60, 0.55), rug=0.8, crasse=0.4)(A), 8)
            o.cyl((x * 0.95, 17.6, -2.75), (x * 0.95, 17.0, -2.75), 0.17, la, 10)
        o.b((-1.5, 13.0, -2.8), (1.5, 15.6, -2.4), sweat(A), 0.22, 3)
        o.couture((-4.4, 21.0, 3.02), (4.4, 21.0, 3.02), f)
        o.couture((-4.4, 20.7, 3.02), (4.4, 20.7, 3.02), f)
        for x in (-2.6, 2.6):
            o.couture((x, 12.6, 3.02), (x, 20.6, 3.02), f)
        o.b((-1.45, 11.0, -3.36), (1.45, 12.6, -3.0), sweat(A), 0.10, 2)
        o.tube([(-3.4, 25.7, 4.2), (0, 24.0, 5.5), (3.4, 25.7, 4.2)], 0.24, sweat(A), 10)
    D_(t, T, d_torse)
    T = "bras"
    t.anneaux("manche", T, [(14.6, 3.65, 8.45, -2.45, 2.45, 0.6), (24.2, 3.65, 8.4, -2.45, 2.45, 0.6)], brun, bouts="1", bosse=[(1.8, 0.24)])
    t.anneaux("poignet", T, [(13.7, 3.75, 8.3, -2.35, 2.35, 0), (15.1, 3.6, 8.45, -2.5, 2.5, 0)], cote, bouts="01")
    t.plaque("coude", T, "z", 2.3, 2.75, 4.4, 7.7, 16.8, 20.4, 0, 0.15, brun2)
    t.anneaux("main", T, [(11.9, 4.05, 7.95, -1.95, 1.95, 0), (13.9, 4.05, 7.95, -1.95, 1.95, 0)], peau, bouts="0")

    def d_bras(o, A):
        n, f = creux(A), fil(A)
        o.tour(4.6, 17.0, 7.5, 20.2, 2.78, f, pas=0.36, r=0.05)
        o.couture((3.9, 22.9, -2.5), (8.2, 22.9, -2.5), f)
        o.b((8.42, 20.0, -1.4), (8.62, 22.6, 1.4), brun2(A), 0.08, 2)
        for x in (5.0, 6.0, 7.0):
            o.b((x - 0.05, 11.9, -2.0), (x + 0.05, 12.9, -1.9), n, 0.01, 1)
    D_(t, T, d_bras)
    ecusson(t, RARETES["citadin"][2], 8.45, 21.3)
    T = "jambe"
    t.anneaux("jean", T, [(3.0, 0.05, 4.2, -2.25, 2.25, 0.5), (12.1, 0.05, 4.2, -2.3, 2.3, 0.5)], jn, bouts="", bosse=[(1.8, 0.22)])
    t.anneaux("ourlet", T, [(2.7, -0.1, 4.45, -2.55, 2.5, 0.5), (3.9, -0.1, 4.45, -2.55, 2.5, 0.5)], jn2, bouts="01")
    t.plaque("piece", T, "z", -2.15, -2.75, 0.7, 3.7, 5.2, 8.3, 0, 0.12, brun, cote="d")
    t.anneaux("chaussure", T, [(1.0, 0.0, 4.45, -3.7, 2.7, 0.9), (1.9, 0.0, 4.45, -3.5, 2.7, 0.9), (3.0, 0.1, 4.3, -2.4, 2.5, 0.6)], cuir, bouts="1", biseau=0.13)
    t.anneaux("semelle", T, [(0.0, -0.1, 4.6, -4.0, 2.9, 0.9), (1.1, -0.1, 4.6, -4.0, 2.9, 0.9)], gomme, bouts="", biseau=0.10)

    def d_jambe(o, A):
        n, f = creux(A), fil(A)
        o.tour(0.85, 5.35, 3.55, 8.15, -2.78, f, pas=0.36, r=0.055)
        o.couture((4.22, 4.2, 0.0), (4.22, 11.8, 0.0), f)
        o.couture((4.22, 4.2, 0.3), (4.22, 11.8, 0.3), f)
        o.b((0.4, 1.1, -3.85), (4.05, 1.95, -2.6), brun2(A), 0.24, 3)
        for k in range(3):
            o.b((1.2, 2.0 + 0.36 * k, -3.45 + 0.42 * k), (3.2, 2.2 + 0.36 * k, -3.0 + 0.42 * k), uni_("lacet", (0.55, 0.42, 0.22), rug=0.8)(A), 0.06, 2)
        for k in range(6):
            o.b((-0.15, 0.0, -3.5 + 1.1 * k), (4.65, 0.45, -3.0 + 1.1 * k), brun2(A), 0.05, 1)
    D_(t, T, d_jambe)
    return t


TENUES = {}
COTE = 768                                                               # image de 768 (1024 aujourd'hui)


def faire(nom):
    if nom not in TENUES:
        import tenues_dz
        TENUES[nom] = tenues_dz.DZ[nom]
    t = TENUES[nom]()
    t.cote = COTE
    return t


TENUES.update(titan=titan, vipere=vipere, belier=belier, citadin=citadin)
