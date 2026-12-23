#!/usr/bin/env python3
"""
Les objets de base, version « v4 » : pavés du jeu et version détaillée de chacun (voir base.py, atelier3d.py, cuire.py, monter.py).
Os, charnières, angles et encombrement : ceux de coffres_simples.py, tc_modele.py et coeur_simple.py (écrits en Java).
"""
import random

from base import Objet


def mat(A, nom, fab, *a, **k):
    """Une matière par scène, faite à la première demande. fab : nom d'une fonction d'atelier3d."""
    if nom not in A.materiaux:
        import atelier3d
        A.materiaux[nom] = getattr(atelier3d, fab)(nom, *a, **k)
    return A.materiaux[nom]


def autre(ms, der=[None]):
    """Une matière au hasard, différente de la précédente."""
    m = random.choice([x for x in ms if x is not der[0]] or ms)
    der[0] = m
    return m


# =============================================================================================== malle de chantier
VERT = (0.052, 0.122, 0.024)        # vert militaire (valeurs linéaires)
BOIS = (1.0, 0.82, 0.52)            # teinte du bois nu


def malle_chantier():
    """Peu commune : coffre de chantier en planches peintes en vert, cornières, sangles et poignées d'acier, cadenas de laiton."""
    o = Objet("malle_chantier", "peu_commune", "2 de large × 1 de haut", "large", 8)
    P = o.P

    def vert(A):
        return [mat(A, f"vert{k}", "bois_peint", tuple(v * f for v in VERT), ecaille=e, sol=(0.8, 3.6))
                for k, (f, e) in enumerate(((1.0, 0.60), (0.84, 0.75), (1.16, 0.50)))]

    def brut(A):
        return mat(A, "brut", "bois_brut", val=0.54, teinte=BOIS, distance=2.2)

    def fer(A):
        return mat(A, "fer", "acier", val=0.50, rouille=0.55, usure=1.0)

    def clou(A):
        return mat(A, "clou", "acier", val=0.85, rouille=0.1, usure=1.0, crasse=0.5)

    def ame(A, c, retrait=0.3):
        """Fond noir dans l'épaisseur : ce qu'on voit entre deux planches."""
        t = [min(retrait, 0.4 * (q - p)) for p, q in zip(c.a, c.b)]
        A.boite([p + v for p, v in zip(c.a, t)], [q - v for q, v in zip(c.b, t)], mat(A, "noir", "uni", (0.004, 0.003, 0.002), 1.0, crasse=0), 0)

    def patin(A, c):
        A.boite(c.a, c.b, mat(A, "patin", "bois_brut", val=0.40, teinte=BOIS, sol=(0, 1.2)), 0.18, 2, "z")

    def paroi(dehors, fil, graine, n=3, ep=0.55):
        """n planches superposées : peintes dehors (« -z », « +x »...), bois nu dedans."""
        e, s = "xyz".index(dehors[1]), (1 if dehors[0] == "+" else -1)

        def faire(A, c):
            random.seed(graine)
            for i in range(n):
                y0 = c.a[1] + (c.b[1] - c.a[1]) * i / n + (0.055 if i else 0)
                y1 = c.a[1] + (c.b[1] - c.a[1]) * (i + 1) / n - (0.055 if i < n - 1 else 0)
                d = random.uniform(0, 0.10)
                p, q = list(c.a), list(c.b)
                p[1], q[1] = y0, y1
                p[e], q[e] = (c.a[e] + d, c.a[e] + ep) if s < 0 else (c.b[e] - ep, c.b[e] - d)
                A.boite(p, q, autre(vert(A)), 0.20, 3, fil)
                p, q = list(c.a), list(c.b)
                p[1], q[1] = y0, y1
                if s < 0:
                    p[e] = c.a[e] + ep
                else:
                    q[e] = c.b[e] - ep
                A.boite(p, q, brut(A), 0.12, 2, fil)
            ame(A, c, 0.3)
        return faire

    # ------------------------------------------------------------------------------------------- caisse
    for k, x0 in enumerate((2.5, 14.25, 26.0)):
        P(f"patin_{k}", "corps", (x0, 0, 3.0), (x0 + 3.5, 1.0, 14.75), patin)
    P("devant", "corps", (1.25, 1.0, 2.75), (30.75, 9.5, 3.75), paroi("-z", "x", 3), ouvert="south up",
      sans=("cadenas", "anse", "moraillon"))
    P("dos", "corps", (1.25, 1.0, 14.0), (30.75, 9.5, 15.0), paroi("+z", "x", 5), ouvert="north up")
    P("ouest", "corps", (1.25, 1.0, 3.75), (2.25, 9.5, 14.0), paroi("-x", "z", 7), ouvert="east up")
    P("est", "corps", (29.75, 1.0, 3.75), (30.75, 9.5, 14.0), paroi("+x", "z", 9), ouvert="west up")

    def fond(A, c):
        m = mat(A, "brut_fond", "bois_brut", val=0.46, teinte=BOIS, distance=2.6)
        for i in range(4):
            z0, z1 = c.a[2] + 10.25 * i / 4, c.a[2] + 10.25 * (i + 1) / 4
            A.boite((c.a[0] - 0.4, c.a[1], z0 + 0.06), (c.b[0] + 0.4, c.b[1] - random.uniform(0, 0.08), z1 - 0.06), m, 0.14, 2, "x")
        A.boite((c.a[0] - 0.4, c.a[1] - 0.2, c.a[2]), (c.b[0] + 0.4, c.a[1] + 0.05, c.b[2]), m, 0)
    P("fond", "corps", (2.25, 1.0, 3.75), (29.75, 1.75, 14.0), fond, ouvert="up")

    # cornières d'acier aux quatre angles (dedans : le montant de bois qui les porte)
    def angle(c):
        """Angle extérieur d'une pièce de coin : (xe, ze, sens vers le dedans en x et z, face avant, face de côté)."""
        ouest, nord = c.a[0] < 16, c.a[2] < 9
        return (c.a[0] if ouest else c.b[0], c.a[2] if nord else c.b[2], 1 if ouest else -1, 1 if nord else -1,
                "north" if nord else "south", "west" if ouest else "east")

    def dedans(x0, z0):
        return ("east" if x0 < 16 else "west") + " " + ("south" if z0 < 9 else "north")

    def corniere(A, c):
        xe, ze, sx, sz, fa, fc = angle(c)
        y0, y1, L = c.a[1], c.b[1], 2.5
        X = lambda u: xe + sx * u
        Z = lambda u: ze + sz * u
        A.boite((min(X(0), X(L)), y0, min(Z(0), Z(.3))), (max(X(0), X(L)), y1, max(Z(0), Z(.3))), fer(A), 0.12, 2, "y")
        A.boite((min(X(0), X(.3)), y0, min(Z(0), Z(L))), (max(X(0), X(.3)), y1, max(Z(0), Z(L))), fer(A), 0.12, 2, "y")
        for y in (y0 + 1.0, (y0 + y1) / 2, y1 - 1.0):
            A.tete((X(1.4), y, Z(0)), fa, 0.36, clou(A), 0.24)
            A.tete((X(0), y, Z(1.4)), fc, 0.36, clou(A), 0.24)
        A.boite((min(X(1), X(L)), y0, min(Z(1), Z(L))), (max(X(1), X(L)), y1, max(Z(1), Z(L))), brut(A), 0.15, 2, "y")
    for k, (x0, z0) in enumerate(((1.0, 2.5), (28.5, 2.5), (1.0, 12.75), (28.5, 12.75))):
        P(f"corniere_{k}", "corps", (x0, 0.75, z0), (x0 + 2.5, 9.25, z0 + 2.5), corniere, ouvert=dedans(x0, z0) + " up")

    # sangles d'acier rivetées, devant
    def sangle(A, c):
        A.boite(c.a, (c.b[0], c.b[1], c.b[2] + 0.1), fer(A), 0.12, 2, "y")
        for y in (2.4, 5.25, 8.1):
            A.tete(((c.a[0] + c.b[0]) / 2, y, c.a[2]), "north", 0.38, clou(A), 0.24)
    for k, x0 in enumerate((6.5, 23.5)):
        P(f"sangle_{k}", "corps", (x0, 0.75, 2.5), (x0 + 2.0, 9.5, 2.75), sangle)

    # poignées d'acier sur les côtés : platine rivetée, étrier
    def platine(A, c):
        ouest = c.a[0] < 16
        A.boite(c.a, c.b, fer(A), 0.10, 2, "z")
        for z in (c.a[2] + 0.6, c.b[2] - 0.6):
            for y in (c.a[1] + 0.6, c.b[1] - 0.6):
                A.tete((c.a[0] if ouest else c.b[0], y, z), "west" if ouest else "east", 0.30, clou(A), 0.2)

    def etrier(A, c):
        A.boite(c.a, c.b, mat(A, "etrier", "acier", val=0.60, rouille=0.25, usure=1.0), 0.2, 3, "z")
    for cote, x0, x1, xa, xb in (("o", 1.0, 1.25, 0.5, 1.0), ("e", 30.75, 31.0, 31.0, 31.5)):
        P(f"platine_{cote}", "corps", (x0, 5.5, 5.75), (x1, 8.0, 12.0), platine)
        P(f"bras_{cote}0", "corps", (xa, 4.5, 6.5), (xb, 7.0, 7.25), etrier)
        P(f"bras_{cote}1", "corps", (xa, 4.5, 10.5), (xb, 7.0, 11.25), etrier)
        P(f"barre_{cote}", "corps", (xa, 4.5, 7.25), (xb, 5.25, 10.5), etrier)

    # ------------------------------------------------------------------------------------------- couvercle
    o.m.os_mobile("couvercle", (16.0, 9.5, 15.5), "x", [(0, 0), (1, 82)])

    def cadre(fil):
        """Planche du cadre : peinte dehors, bois nu dessous (vu couvercle ouvert)."""
        def faire(A, c):
            A.boite((c.a[0], c.a[1] + 0.04, c.a[2]), c.b, autre(vert(A)), 0.2, 3, fil)
            A.boite((c.a[0] + 0.15, c.a[1], c.a[2] + 0.15), (c.b[0] - 0.15, c.a[1] + 0.3, c.b[2] - 0.15), brut(A), 0.05, 1, fil)
        return faire
    P("c_devant", "couvercle", (0.75, 9.5, 2.25), (31.25, 11.5, 3.25), cadre("x"), ouvert="down south", gain={"down": 1.35})
    P("c_dos", "couvercle", (0.75, 9.5, 14.25), (31.25, 11.5, 15.25), cadre("x"), ouvert="down north", gain={"down": 1.35})
    P("c_ouest", "couvercle", (0.75, 9.5, 3.25), (1.75, 11.5, 14.25), cadre("z"), ouvert="down east", gain={"down": 1.35})
    P("c_est", "couvercle", (30.25, 9.5, 3.25), (31.25, 11.5, 14.25), cadre("z"), ouvert="down west", gain={"down": 1.35})

    def dessus(A, c):
        for i in range(4):
            z0, z1 = c.a[2] + 2.75 * i + 0.055, c.a[2] + 2.75 * (i + 1) - 0.055
            A.boite((c.a[0] - 0.3, c.a[1] + 0.5, z0), (c.b[0] + 0.3, c.b[1] - random.uniform(0, 0.10), z1), autre(vert(A)), 0.2, 3, "x")
            A.boite((c.a[0] - 0.3, c.a[1], z0), (c.b[0] + 0.3, c.a[1] + 0.5, z1), brut(A), 0.14, 2, "x")
        ame(A, c, 0.25)
    P("c_dessus", "couvercle", (1.75, 9.75, 3.25), (30.25, 11.25, 14.25), dessus, ouvert="down", faces="up down", gain={"down": 1.35})

    def traverse(A, c):
        A.boite((c.a[0], c.a[1], c.a[2] - 0.2), (c.b[0], c.b[1] + 0.2, c.b[2] + 0.2), brut(A), 0.14, 2, "z")
        for z in (4.0, 8.75, 13.5):
            for x in (c.a[0] + 0.5, c.b[0] - 0.5):
                A.tete((x, c.a[1], z), "down", 0.22, clou(A), 0.08)

    def coin(A, c):
        xe, ze, sx, sz, fa, fc = angle(c)
        A.boite(c.a, c.b, fer(A), 0.16, 3, "x")
        y = (c.a[1] + c.b[1]) / 2
        A.tete((xe + sx * 1.3, y, ze), fa, 0.36, clou(A), 0.24)
        A.tete((xe, y, ze + sz * 1.3), fc, 0.36, clou(A), 0.24)
        A.tete((xe + sx * 1.3, c.b[1], ze + sz * 1.3), "up", 0.36, clou(A), 0.24)
    for k, (x0, z0) in enumerate(((0.5, 2.0), (29.0, 2.0), (0.5, 13.0), (29.0, 13.0))):
        P(f"c_coin_{k}", "couvercle", (x0, 10.0, z0), (x0 + 2.5, 11.75, z0 + 2.5), coin)

    def sangle_haut(A, c):
        A.boite(c.a, c.b, fer(A), 0.14, 3, "z")
        for z in (3.1, 6.7, 10.8, 14.4):
            A.tete(((c.a[0] + c.b[0]) / 2, c.b[1], z), "up", 0.38, clou(A), 0.24)

    def sangle_front(A, c):
        A.boite((c.a[0], c.a[1], c.a[2]), (c.b[0], c.b[1] + 0.3, c.b[2] + 0.1), fer(A), 0.12, 2, "y")
        A.tete(((c.a[0] + c.b[0]) / 2, 10.5, c.a[2]), "north", 0.38, clou(A), 0.24)
    for k, x0 in enumerate((6.5, 23.5)):
        P(f"c_sangle_{k}", "couvercle", (x0, 11.25, 2.0), (x0 + 2.0, 11.75, 15.5), sangle_haut)
        P(f"c_sangle_front_{k}", "couvercle", (x0, 9.5, 2.0), (x0 + 2.0, 11.25, 2.25), sangle_front)
        P(f"c_traverse_{k}", "couvercle", (x0, 9.5, 3.25), (x0 + 2.0, 9.75, 14.25), traverse, faces="down east west", ouvert="down east west",
          gain={"down": 1.35})

    # moraillon d'acier et cadenas de laiton terni
    def moraillon(A, c):
        m = mat(A, "plaque", "acier", val=0.34, rouille=0.35, usure=0.9)
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite((x0, 9.6, z0), (x1, y1, z1), m, 0.12, 2, "x")
        A.cylindre((x0 + 0.1, 9.45, z0 + 0.12), (x1 - 0.1, 9.45, z0 + 0.12), 0.26, m, 16, 0.05)
        A.boite((x0 + 0.25, y0, z0), (x1 - 0.25, 9.3, z1), m, 0.12, 2, "y")
        for x in (x0 + 0.6, x1 - 0.6):
            A.tete((x, 10.2, z0), "north", 0.30, clou(A), 0.2)
    P("moraillon", "couvercle", (14.5, 7.5, 2.0), (17.5, 10.75, 2.25), moraillon, sans=("anse", "cadenas"), ouvert="south", gain={"south": 1.2})

    def cadenas(A, c):
        m = mat(A, "laiton", "laiton")
        A.boite(c.a, c.b, m, 0.28, 4, "x")
        xm = (c.a[0] + c.b[0]) / 2
        noir = mat(A, "trou", "uni", (0.004, 0.003, 0.002), 0.9, crasse=0)
        A.cylindre((xm, c.a[1] + 1.35, c.a[2] - 0.02), (xm, c.a[1] + 1.35, c.a[2] + 0.1), 0.34, noir, 16)
        A.boite((xm - 0.14, c.a[1] + 0.65, c.a[2] - 0.02), (xm + 0.14, c.a[1] + 1.3, c.a[2] + 0.1), noir, 0)
        for y in (c.a[1] + 0.32, c.b[1] - 0.32):
            A.boite((c.a[0] + 0.02, y - 0.05, c.a[2] - 0.03), (c.b[0] - 0.02, y + 0.05, c.a[2] + 0.1), m, 0.04, 1)
    P("cadenas", "couvercle", (14.5, 4.25, 1.75), (17.5, 7.0, 2.5), cadenas, ouvert="down south", gain={"down": 1.3})

    def anse(A, c):
        m = mat(A, "anse", "acier", val=2.4, rouille=0.0, usure=1.0, usure_c=(0.9, 0.9, 0.88), rug=0.35, metal=0.3, crasse=0.3)
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        z = (z0 + z1) / 2
        r = 0.30
        import math
        R = (x1 - x0) / 2 - r
        xm = (x0 + x1) / 2
        pts = [(x0 + r, y0 - 0.3, z)] + [(xm - R * math.cos(t), y1 - r - R + R * math.sin(t), z) for t in [math.pi * k / 12 for k in range(13)]] \
            + [(x1 - r, y0 - 0.3, z)]
        A.tube(pts, r, m, 12)
    P("anse", "couvercle", (14.75, 7.0, 1.75), (17.25, 9.0, 2.0), anse, ajour=True)

    # charnière du dos, d'un bout à l'autre : ses deux ailes se touchent sur l'axe (aucun jour entre la caisse et le couvercle ouvert)
    def charniere(A, c):
        A.boite(c.a, c.b, fer(A), 0.1, 2, "x")
        haut = c.a[1] > 9
        for k in range(8):
            A.tete((c.a[0] + 1.4 + k * 3.45, c.b[1] - 0.55 if haut else c.a[1] + 0.55, c.b[2]), "south", 0.28, clou(A), 0.18)
    P("charniere", "corps", (3.5, 8.25, 15.0), (28.5, 9.5, 15.5), charniere, ouvert="up")
    P("c_charniere", "couvercle", (3.5, 9.5, 15.25), (28.5, 10.75, 15.5), charniere, ouvert="down")
    o.reglage = {"degrade": (0.90, 1.06)}
    return o


# =============================================================================================== coeur de clan
CYAN = (0.05, 0.62, 0.90)


def coeur_clan():
    """Réacteur de récupération : socle d'acier boulonné, liseré lumineux, quatre griffes autour d'un cristal d'énergie cyan. Fixe."""
    o = Objet("coeur_clan", "legendaire", "1 bloc", "large", 1)
    P = o.P

    def tole(A):
        return mat(A, "tole", "acier", val=0.24, sat=0.3, rouille=0.0, usure=0.9, usure_c=(0.40, 0.41, 0.42), metal=0.3, rug=0.5, grain=0.35, relief=0.2,
                   coulures=0.0, echelle=34.0)

    def fer(A):
        return mat(A, "fer", "acier", val=0.46, sat=0.2, rouille=0.12, usure=1.0, metal=0.4, rug=0.42, grain=0.5, relief=0.3, coulures=0.0, echelle=34.0)

    def griffe_m(A):
        return mat(A, "griffe", "acier", val=0.34, sat=0.2, rouille=0.0, usure=1.0, usure_c=(0.62, 0.63, 0.64), metal=0.45, rug=0.38, grain=0.35, relief=0.2,
                   coulures=0.0, echelle=34.0)

    def boulon(A):
        return mat(A, "boulon", "acier", val=1.35, rouille=0.0, usure=1.0, usure_c=(0.85, 0.85, 0.83), crasse=0.5, metal=0.4, grain=0.3)

    def gomme(A):
        return mat(A, "gomme", "uni", (0.018, 0.018, 0.020), 0.55, usure=0.5, usure_c=(0.09, 0.09, 0.095), crasse=0.5)

    def noir(A):
        return mat(A, "noir", "uni", (0.004, 0.004, 0.005), 1.0, crasse=0)

    # ------------------------------------------------------------------------------------------- socle
    def socle(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite((x0 + 0.3, y0, z0 + 0.3), (x1 - 0.3, y1 - 0.2, z1 - 0.3), noir(A), 0)
        # tôles du pont : quatre plaques et leurs joints en croix
        m = 8.0
        for ax, bx in ((x0, m - 0.06), (m + 0.06, x1)):
            for az, bz in ((z0, m - 0.06), (m + 0.06, z1)):
                A.boite((ax, y1 - 0.5, az), (bx, y1, bz), tole(A), 0.14, 2, "x")
        # flancs : bandeau du bas, panneaux vissés
        for k, (f, fil) in enumerate((("north", "x"), ("south", "x"), ("west", "z"), ("east", "z"))):
            def pose(u0, v0, u1, v1, e0, e1):
                """Pavé sur le flanc f : u le long du flanc, v en hauteur, e en profondeur depuis la face."""
                if f == "north":
                    return (u0, v0, z0 + e0), (u1, v1, z0 + e1)
                if f == "south":
                    return (u0, v0, z1 - e1), (u1, v1, z1 - e0)
                if f == "west":
                    return (x0 + e0, v0, u0), (x0 + e1, v1, u1)
                return (x1 - e1, v0, u0), (x1 - e0, v1, u1)
            A.boite(*pose(x0, 0.0, x1, 0.75, 0.0, 0.8), fer(A), 0.12, 2, fil)
            for u0, u1 in ((x0, 6.0), (6.1, 9.9), (10.0, x1)):
                A.boite(*pose(u0, 0.85, u1, y1 - 0.02, 0.08, 0.8), tole(A), 0.14, 2, fil)
                for u in (u0 + 0.75, u1 - 0.75):
                    p, q = pose(u, 1.95, u, 1.95, 0.08, 0.08)
                    A.tete(p, f, 0.26, boulon(A), 0.16, "six")
            for u in (7.2, 8.0, 8.8):                                  # ouïes du panneau du milieu
                p, q = pose(u - 0.2, 1.2, u + 0.2, 2.6, 0.02, 0.3)
                A.boite(p, q, noir(A), 0)
    P("socle", "corps", (1.25, 0, 1.25), (14.75, 3.0, 14.75), socle)

    def coin(A, c):
        """Bloc d'angle : acier épais, gros boulon à six pans dessus, deux rivets sur les flancs."""
        A.boite(c.a, c.b, fer(A), 0.28, 3, "x")
        cx, cz = (c.a[0] + c.b[0]) / 2, (c.a[2] + c.b[2]) / 2
        A.cylindre((cx, c.b[1] - 0.1, cz), (cx, c.b[1] + 0.10, cz), 0.95, noir(A), 28, 0.0)
        A.tete((cx, c.b[1] + 0.08, cz), "up", 0.70, boulon(A), 0.42, "six")
        for y in (0.9, 2.5):
            A.tete((cx, y, c.a[2] if cz < 8 else c.b[2]), "north" if cz < 8 else "south", 0.28, boulon(A), 0.18)
            A.tete((c.a[0] if cx < 8 else c.b[0], y, cz), "west" if cx < 8 else "east", 0.28, boulon(A), 0.18)
    for k, (x0, z0) in enumerate(((1.0, 1.0), (12.5, 1.0), (1.0, 12.5), (12.5, 12.5))):
        P(f"coin_{k}", "corps", (x0, 0, z0), (x0 + 2.5, 3.5, z0 + 2.5), coin, faces="north south east west up")

    # rebord d'acier et liseré lumineux au creux
    def rebord(fil):
        def faire(A, c):
            A.boite(c.a, c.b, tole(A), 0.12, 2, fil)
        return faire

    def lisere(fil):
        def faire(A, c):
            A.boite(c.a, c.b, mat(A, "lisere", "lumiere", CYAN, 9.0), 0.1, 2, fil)
        return faire
    for nom, a, b, fil in (("n", (3.5, 3.0, 1.25), (12.5, 3.5, 2.0), "x"), ("s", (3.5, 3.0, 14.0), (12.5, 3.5, 14.75), "x"),
                           ("o", (1.25, 3.0, 3.5), (2.0, 3.5, 12.5), "z"), ("e", (14.0, 3.0, 3.5), (14.75, 3.5, 12.5), "z")):
        P(f"rebord_{nom}", "corps", a, b, rebord(fil))
    for nom, a, b, fil in (("n", (3.5, 3.0, 2.0), (12.5, 3.25, 2.75), "x"), ("s", (3.5, 3.0, 13.25), (12.5, 3.25, 14.0), "x"),
                           ("o", (2.0, 3.0, 3.5), (2.75, 3.25, 12.5), "z"), ("e", (13.25, 3.0, 3.5), (14.0, 3.25, 12.5), "z")):
        P(f"lisere_{nom}", "corps", a, b, lisere(fil), lumineux=True)

    # plaque des points (le jeu y écrit) : verre noir dans un cadre d'acier ; place imposée par CoeurClanDonnees.java
    def plaque(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        e = 0.26
        for a, b in (((x0, y0, z0), (x1, y0 + e, z1)), ((x0, y1 - e, z0), (x1, y1, z1)), ((x0, y0 + e, z0), (x0 + e, y1 - e, z1)),
                     ((x1 - e, y0 + e, z0), (x1, y1 - e, z1))):
            A.boite(a, b, fer(A), 0.07, 2, "x")
        A.boite((x0 + 0.1, y0 + 0.1, z0 + 0.1), (x1 - 0.1, y1 - 0.1, z1), mat(A, "verre", "uni", (0.003, 0.009, 0.012), 0.3, crasse=0.4, brillant=0.15), 0)
    P("plaque", "corps", (3.25, 0.25, 0.6), (12.75, 2.75, 1.25), plaque, libre=True, faces="north east west up down")

    # ------------------------------------------------------------------------------------------- berceau du cristal
    def berceau(A, c):
        A.boite(c.a, (c.b[0], c.b[1], c.b[2]), fer(A), 0.35, 3, "x")
        for sx in (-1, 1):
            for sz in (-1, 1):
                A.tete((8 + sx * 2.45, c.b[1], 8 + sz * 2.45), "up", 0.42, boulon(A), 0.28, "six")
        for f, ax, s in (("north", 2, -1), ("south", 2, 1), ("west", 0, -1), ("east", 0, 1)):
            for u in (6.4, 8.0, 9.6):
                p = [u, 3.55, u]
                p[ax] = c.a[ax] if s < 0 else c.b[ax]
                A.tete(p, f, 0.24, boulon(A), 0.15)
    P("berceau", "corps", (5.0, 3.0, 5.0), (11.0, 4.0, 11.0), berceau)

    def anneau(A, c):
        """Lueur au pied du cristal : halo cyan qui s'éteint vers les bords."""
        import atelier3d as at
        g = at.Graphe("halo")
        p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
        dx, dz = g.m2("SUBTRACT", p[0], 8.0), g.m2("SUBTRACT", p[2], 8.0)
        d = g.m2("SQRT", g.plus(g.fois(dx, dx), g.fois(dz, dz)))
        r = g.n.new("ShaderNodeValToRGB")
        for k, (pos, col) in enumerate(((0.0, (0.75, 1.0, 1.0)), (0.55, (0.10, 0.72, 0.95)), (0.78, (0.012, 0.22, 0.32)), (1.0, (0.010, 0.030, 0.040)))):
            q = r.color_ramp.elements[k] if k < 2 else r.color_ramp.elements.new(pos)
            q.position, q.color = pos, (*col, 1)
        g.l.new(g.fois(d, 1 / 3.6), r.inputs[0])
        g.l.new(g("Emission", {0: r.outputs[0], 1: 1.0}), g.n["Material Output"].inputs[0])
        A.boite(c.a, c.b, g.m, 0.1, 2, "x")
    P("anneau", "corps", (5.5, 4.0, 5.5), (10.5, 4.25, 10.5), anneau, lumineux=True)

    # deux câbles par côté, du berceau au rebord, tenus par un collier
    def gaine(A, c):
        ax = 0 if c.b[0] - c.a[0] > c.b[2] - c.a[2] else 2
        tr = 2 - ax
        m = [(p + q) / 2 for p, q in zip(c.a, c.b)]
        for d, coul in ((-0.25, (0.33, 0.030, 0.016)), (0.25, (0.020, 0.020, 0.022))):
            p, q = list(m), list(m)
            p[tr] = q[tr] = m[tr] + d
            p[1] = q[1] = c.b[1] - 0.26
            p[ax], q[ax] = c.a[ax] - 0.2, c.b[ax] + 0.2
            A.cylindre(p, q, 0.25, mat(A, f"cable{d}", "uni", coul, 0.35, crasse=0.7, distance=0.5), 16)
        p, q = list(c.a), list(c.b)
        p[1] = c.b[1] - 0.6
        p[ax], q[ax] = m[ax] - 0.22, m[ax] + 0.22
        A.boite(p, q, fer(A), 0.08, 2, "x")
        A.boite(c.a, [v - 0.35 if k == 1 else v for k, v in enumerate(c.b)], noir(A), 0)
    for nom, a, b in (("n", (7.5, 3.0, 2.75), (8.5, 3.75, 5.0)), ("s", (7.5, 3.0, 11.0), (8.5, 3.75, 13.25)),
                      ("o", (2.75, 3.0, 7.5), (5.0, 3.75, 8.5)), ("e", (11.0, 3.0, 7.5), (13.25, 3.75, 8.5))):
        P(f"gaine_{nom}", "corps", a, b, gaine)

    # ------------------------------------------------------------------------------------------- griffes
    def pied(A, c):
        A.boite(c.a, c.b, griffe_m(A), 0.30, 3, "y")
        cx, cz = (c.a[0] + c.b[0]) / 2, (c.a[2] + c.b[2]) / 2
        A.tete((cx, 4.4, c.a[2] if cz < 8 else c.b[2]), "north" if cz < 8 else "south", 0.40, boulon(A), 0.26, "six")
        A.tete((c.a[0] if cx < 8 else c.b[0], 4.4, cz), "west" if cx < 8 else "east", 0.40, boulon(A), 0.26, "six")

    def phalange(A, c):
        """Une phalange de griffe ; une vis au milieu de ses deux flancs extérieurs."""
        A.boite(c.a, c.b, griffe_m(A), 0.30, 3, "y")
        cx, cz, y = (c.a[0] + c.b[0]) / 2, (c.a[2] + c.b[2]) / 2, c.a[1] + 0.62 * (c.b[1] - c.a[1])
        if c.nom.endswith("bras"):
            A.tete((cx, y, c.a[2] if cz < 8 else c.b[2]), "north" if cz < 8 else "south", 0.28, boulon(A), 0.18)
            A.tete((c.a[0] if cx < 8 else c.b[0], y, cz), "west" if cx < 8 else "east", 0.28, boulon(A), 0.18)
    for k, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        def bl(u0, u1, y0, y1):
            xs = sorted((8 + sx * u0, 8 + sx * u1))
            zs = sorted((8 + sz * u0, 8 + sz * u1))
            return (xs[0], y0, zs[0]), (xs[1], y1, zs[1])
        P(f"griffe_{k}_pied", "corps", *bl(3.0, 5.25, 3.0, 5.0), pied)
        P(f"griffe_{k}_bras", "corps", *bl(3.25, 4.75, 5.0, 8.25), phalange)
        P(f"griffe_{k}_coude", "corps", *bl(2.5, 4.0, 7.75, 9.75), phalange)
        P(f"griffe_{k}_pointe", "corps", *bl(1.75, 3.0, 9.25, 11.0), phalange)

    # ------------------------------------------------------------------------------------------- cristal
    def cristal(ton):
        def faire(A, c):
            import math
            ob = A.boite(c.a, c.b, mat(A, f"cristal{ton}", "cristal", ton=ton), 0.08, 1, "y")
            if c.rot:
                ob.rotation_euler = (0, math.radians(c.rot[1]), 0)
        return faire
    # étages : (demi-largeur, bas, haut, ton) ; un sur deux tourné de 45° : fût à huit facettes, pointe en haut, pied plus étroit
    droits = ((1.5, 4.25, 5.25, 1.15), (2.0, 5.25, 10.75, 1.0), (1.5, 10.75, 11.75, 1.05), (1.0, 11.75, 13.0, 1.12), (0.5, 13.0, 14.0, 1.2))
    tournes = ((1.5, 4.25, 5.0, 1.1), (2.0, 5.0, 10.0, 0.9), (1.5, 10.0, 11.25, 0.95), (1.0, 11.25, 12.5, 1.05))
    for k, (r, y0, y1, ton) in enumerate(droits):
        P(f"cristal_d{k}", "corps", (8 - r, y0, 8 - r), (8 + r, y1, 8 + r), cristal(ton), lumineux=True)
    for k, (r, y0, y1, ton) in enumerate(tournes):
        P(f"cristal_t{k}", "corps", (8 - r, y0, 8 - r), (8 + r, y1, 8 + r), cristal(ton), lumineux=True, rot=(0, 45, 0), pivot=(8, y0, 8),
          faces="north south east west up down" if k == 1 else "north south east west up")
    o.reglage = {"accent": 0.4, "degrade": (0.92, 1.0)}
    return o


# =============================================================================================== casier métallique
BLEU = (0.020, 0.098, 0.340)        # bleu de la rareté Rare, peinture mate


def casier_metallique():
    """Rare : casier de vestiaire en tôle bleue emboutie, ouïes d'aération, porte-étiquette vide, poignée à levier, rouille au pied."""
    o = Objet("casier_metallique", "rare", "1 de large × 2 de haut", "haut", 8)
    P = o.P

    def bleu(A, k=0):
        f, e = ((1.0, 0.45), (0.92, 0.6), (1.08, 0.35))[k]
        return mat(A, f"bleu{k}", "tole_peinte", tuple(v * f for v in BLEU), ecaille=e, rouille=0.30, rouille_bas=(1.3, 6.5), sol=(0.0, 2.5))

    def dedans_m(A):
        return mat(A, "bleu_dedans", "tole_peinte", tuple(v * 0.85 for v in BLEU), ecaille=0.25, rouille=0.25, usure=0.6, bosses=0.12, coulures=0.15,
                   distance=2.4)

    def acier_(A):
        return mat(A, "acier", "acier", val=0.95, sat=0.2, rouille=0.12, usure=1.0, usure_c=(0.75, 0.75, 0.74), metal=0.5, rug=0.36, grain=0.5, relief=0.4)

    def sombre(A):
        return mat(A, "sombre", "acier", val=0.20, sat=0.3, rouille=0.25, usure=0.6, usure_c=(0.25, 0.25, 0.25), grain=0.5, sol=(0, 1.5))

    def noir(A):
        return mat(A, "noir", "uni", (0.003, 0.004, 0.006), 1.0, crasse=0)

    def vis(A):
        return mat(A, "vis", "acier", val=1.1, rouille=0.1, usure=1.0, crasse=0.5, grain=0.4)

    def cadre_embouti(A, f, x0, x1, y0, y1, prof, bord, creux, m, fil="y"):
        """Tôle emboutie sur la face f (à la profondeur prof) : pourtour à fleur, milieu en retrait de « creux »."""
        def pave(u0, u1, v0, v1, e0, e1):
            s = {"north": 1, "west": 1, "south": -1, "east": -1}[f]
            p0, p1 = sorted((prof + s * e0, prof + s * e1))
            return ((u0, v0, p0), (u1, v1, p1)) if f in ("north", "south") else ((p0, v0, u0), (p1, v1, u1))
        A.boite(*pave(x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, creux, 0.42), m, 0.05, 1, fil)
        for u0, u1, v0, v1 in ((x0, x1, y0, y0 + bord), (x0, x1, y1 - bord, y1), (x0, x0 + bord, y0 + bord - 0.3, y1 - bord + 0.3),
                               (x1 - bord, x1, y0 + bord - 0.3, y1 - bord + 0.3)):
            A.boite(*pave(u0, u1, v0, v1, 0.0, 0.4), m, 0.17, 4, fil)

    # ------------------------------------------------------------------------------------------- caisson
    def socle(A, c):
        A.boite(c.a, c.b, sombre(A), 0.15, 2, "x")
    P("socle", "corps", (1.25, 0, 3.25), (14.75, 1.25, 14.75), socle)

    def flanc(A, c):
        ouest = c.a[0] < 8
        m, f = bleu(A, 1 if ouest else 2), "west" if ouest else "east"
        x = c.a[0] if ouest else c.b[0]
        z0, z1, y0, y1 = c.a[2], c.b[2], c.a[1], c.b[1]
        A.boite((c.b[0] - 0.25 if ouest else c.a[0], y0, z0), (c.b[0] if ouest else c.a[0] + 0.25, y1, z1), dedans_m(A), 0.05, 1, "y")
        cadre_embouti(A, f, z0, z1, y0, y1, x, 1.5, 0.26, m)
        # deux nervures dans le creux
        for v in (11.0, 20.5):
            p, q = (x + (0.05 if ouest else -0.35), v, z0 + 2.4), (x + (0.35 if ouest else -0.05), v + 0.8, z1 - 2.4)
            A.boite(p, q, m, 0.17, 4, "z")
        for v in (2.0, 9.5, 16.0, 22.5, y1 - 0.75):
            for u in (z0 + 0.7, z1 - 0.7):
                A.tete((x, v, u), f, 0.24, vis(A), 0.12)
    P("ouest", "corps", (0.75, 1.25, 3.25), (1.5, 30.5, 14.75), flanc, ouvert="east north")
    P("est", "corps", (14.5, 1.25, 3.25), (15.25, 30.5, 14.75), flanc, ouvert="west north")

    def dos(A, c):
        A.boite((c.a[0], c.a[1], c.a[2]), (c.b[0], c.b[1], c.b[2] - 0.35), dedans_m(A), 0.05, 1, "y")
        cadre_embouti(A, "south", c.a[0], c.b[0], c.a[1], c.b[1], c.b[2], 1.5, 0.2, bleu(A))
        for x in (5.0, 11.0):                                                     # patères
            A.boite((x - 0.6, 17.6, c.a[2] - 0.18), (x + 0.6, 19.4, c.a[2] + 0.1), acier_(A), 0.12, 2, "y")
            A.tube([(x, 18.9, c.a[2] - 0.1), (x, 18.2, c.a[2] - 0.5), (x, 18.0, c.a[2] - 0.55)], 0.2, acier_(A))
    P("dos", "corps", (0.75, 1.25, 14.75), (15.25, 30.5, 15.5), dos, ouvert="north")

    def fond(A, c):
        A.boite(c.a, c.b, dedans_m(A), 0.1, 2, "x")
    P("fond", "corps", (1.5, 1.25, 3.25), (14.5, 2.0, 14.75), fond, ouvert="up north")

    def chapeau(A, c):
        A.boite((c.a[0], c.a[1], c.a[2]), c.b, bleu(A), 0.22, 3, "x")
        x0, z0, x1, z1 = c.a[0], c.a[2], c.b[0], c.b[2]
        for a, b in (((x0 + 1.2, z0 + 1.2), (x1 - 1.2, z0 + 1.5)), ((x0 + 1.2, z1 - 1.5), (x1 - 1.2, z1 - 1.2)), ((x0 + 1.2, z0 + 1.2), (x0 + 1.5, z1 - 1.2)),
                     ((x1 - 1.5, z0 + 1.2), (x1 - 1.2, z1 - 1.2))):                      # pli de renfort
            A.boite((a[0], c.b[1] - 0.2, a[1]), (b[0], c.b[1] + 0.10, b[1]), bleu(A), 0.12, 3, "x")
    P("chapeau", "corps", (0.5, 30.5, 2.0), (15.5, 31.5, 15.5), chapeau)

    def etagere(A, c):
        A.boite((c.a[0], c.a[1] + 0.2, c.a[2]), c.b, dedans_m(A), 0.08, 2, "x")
        A.boite((c.a[0], c.a[1], c.a[2]), (c.b[0], c.b[1], c.a[2] + 0.3), dedans_m(A), 0.12, 2, "x")
    P("etagere", "corps", (1.5, 22.0, 4.0), (14.5, 22.75, 14.75), etagere, ouvert="up down north")

    def tringle(A, c):
        y, z = (c.a[1] + c.b[1]) / 2, (c.a[2] + c.b[2]) / 2
        A.cylindre((c.a[0], y, z), (c.b[0], y, z), 0.26, acier_(A), 20)
        A.boite(c.a, (c.b[0], c.b[1], c.b[2]), acier_(A), 0.2, 3, "x")
    P("tringle", "corps", (1.5, 20.0, 9.0), (14.5, 20.5, 9.5), tringle, ouvert="up down north south", faces="up down north south")

    # ------------------------------------------------------------------------------------------- porte
    o.m.os_mobile("porte", (15.5, 16.0, 2.5), "y", [(0, 0), (1, -108)])
    OUIES = [3.75, 5.0, 6.25, 25.25, 26.5, 27.75]

    def porte(A, c):
        x0, x1, y0, y1 = c.a[0], c.b[0], c.a[1], c.b[1]
        cadre_embouti(A, "north", x0, x1, y0, y1, c.a[2], 1.4, 0.26, bleu(A))
        A.boite((x0 + 0.1, y0 + 0.1, c.a[2] + 0.45), (x1 - 0.1, y1 - 0.1, c.b[2] - 0.12), dedans_m(A), 0.05, 1, "y")
        for u0, u1, v0, v1 in ((x0, x1, y0, y0 + 1.0), (x0, x1, y1 - 1.0, y1), (x0, x0 + 1.0, y0 + 0.95, y1 - 0.95), (x1 - 1.0, x1, y0 + 0.95, y1 - 0.95)):  # plis
            A.boite((u0, v0, c.b[2] - 0.3), (u1, v1, c.b[2]), dedans_m(A), 0.12, 2, "y")
        for y in OUIES:
            A.boite((4.4, y - 0.42, c.a[2] + 0.15), (11.6, y + 0.02, c.a[2] + 0.3), noir(A), 0.02, 1, "x")
            A.boite((4.4, y - 0.42, c.b[2] - 0.2), (11.6, y + 0.02, c.b[2] - 0.08), noir(A), 0.02, 1, "x")
    P("porte", "porte", (0.75, 1.5, 2.25), (15.25, 30.25, 3.0), porte, ouvert="south")

    def ouie(A, c):
        """Auvent d'aération embouti : tôle bombée, bord d'attaque clair, fente noire dessous."""
        A.boite((c.a[0], c.a[1], c.a[2]), (c.b[0], c.b[1], c.b[2] + 0.2), bleu(A, 2), 0.24, 4, "x")
    for k, y in enumerate(OUIES):
        P(f"ouie_{k}", "porte", (4.25, y, 2.0), (11.75, y + 0.75, 2.25), ouie)

    def etiquette(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        for a, b in (((x0, y0, z0), (x1, y0 + 0.45, z1)), ((x0, y0 + 0.3, z0), (x0 + 0.45, y1, z1)), ((x1 - 0.45, y0 + 0.3, z0), (x1, y1, z1)),
                     ((x0, y1 - 0.3, z0), (x1, y1, z1))):
            A.boite(a, b, acier_(A), 0.12, 2, "x")
        for x in (x0 + 0.25, x1 - 0.25):
            A.tete((x, (y0 + y1) / 2, z0), "north", 0.18, vis(A), 0.1)
    P("etiquette", "porte", (5.5, 20.0, 2.0), (10.5, 22.25, 2.25), etiquette, ajour=True)

    def platine(A, c):
        A.boite(c.a, c.b, sombre(A), 0.16, 3, "y")
        xm = (c.a[0] + c.b[0]) / 2
        for y in (c.a[1] + 0.55, c.b[1] - 0.55):
            A.tete((xm, y, c.a[2]), "north", 0.28, vis(A), 0.14)
        A.cylindre((xm, c.a[1] + 1.55, c.a[2] - 0.08), (xm, c.a[1] + 1.55, c.a[2] + 0.1), 0.42, acier_(A), 20, 0.04)
        A.boite((xm - 0.09, c.a[1] + 1.3, c.a[2] - 0.12), (xm + 0.09, c.a[1] + 1.8, c.a[2] + 0.05), noir(A), 0)
    P("platine", "porte", (1.75, 12.5, 2.0), (3.75, 19.0, 2.25), platine, sans=("levier",))

    def levier(A, c):
        A.boite(c.a, (c.b[0], c.b[1], c.b[2] + 0.1), mat(A, "chrome", "acier", val=2.0, sat=0.1, rouille=0.0, usure=1.0, usure_c=(0.9, 0.9, 0.9), metal=0.4, rug=0.3, grain=0.3,
                relief=0.2), 0.22, 4, "y")
    P("levier", "porte", (2.25, 15.25, 1.75), (3.25, 18.25, 2.0), levier)

    def gond(A, c):
        x, z = (c.a[0] + c.b[0]) / 2, (c.a[2] + c.b[2]) / 2
        A.cylindre((x, c.a[1], z), (x, c.b[1], z), 0.25, sombre(A), 20, 0.03)
        A.boite(c.a, c.b, sombre(A), 0.2, 4, "y")
        for k in (1, 2):
            y = c.a[1] + (c.b[1] - c.a[1]) * k / 3
            A.boite((c.a[0] - 0.03, y - 0.05, c.a[2] - 0.03), (c.b[0] + 0.03, y + 0.05, c.b[2] + 0.03), noir(A), 0)
    for k, y in enumerate((4.0, 14.75, 25.5)):
        P(f"gond_{k}", "porte", (15.0, y, 2.0), (15.5, y + 2.5, 2.5), gond)
    o.reglage = {"degrade": (0.90, 1.05), "accent": 0.5}
    return o


# =============================================================================================== armoire à outils (TC)
ECRAN = {"x0": 3.6, "x1": 12.4, "y0": 19.6, "y1": 25.8, "z": 3.15}      # tc_modele.ECRAN : le jeu y écrit le texte, ne pas bouger


def image_ecran(sortie):
    """Fond de l'écran de l'armoire : verre sombre, lueur ambre, lignes de balayage, reflet, coin fêlé (le texte est écrit par le jeu)."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    L, H = 880, 620
    yy, xx = np.mgrid[0:H, 0:L]
    u, v = xx / L * 2 - 1, yy / H * 2 - 1
    vign = np.clip(1.12 - 0.62 * (np.abs(u) ** 2.6 + np.abs(v) ** 2.6), 0, 1)
    lueur = 0.55 + 0.45 * np.exp(-(u ** 2 + v ** 2) / 0.7)
    lignes = 0.86 + 0.14 * np.sin(yy / H * 2 * np.pi * 12.5)
    a = (np.array([0.075, 0.060, 0.042]) * (vign * lignes)[..., None] + np.array([0.085, 0.036, 0.004]) * (vign * lignes * np.clip(lueur * 1.7 - 0.7, 0, 1))[..., None])
    reflet = np.clip(1 - np.abs((u * 0.8 + v) + 0.95) / 0.16, 0, 1) * 0.05 + np.clip(1 - np.abs((u * 0.8 + v) + 0.62) / 0.05, 0, 1) * 0.03
    a = a + reflet[..., None] * np.array([1.0, 0.92, 0.8])
    fel = Image.new("L", (L, H), 0)
    d = ImageDraw.Draw(fel)
    o = (850, 40)
    for pts in ([o, (790, 80), (742, 74), (690, 118)], [o, (822, 110), (828, 160), (800, 214)], [o, (762, 34), (700, 22)], [(790, 80), (770, 130), (776, 168)]):
        d.line(pts, fill=255, width=5)
    f = np.asarray(fel.filter(ImageFilter.GaussianBlur(1.5)), float)[..., None] / 255
    a = a * (1 - 0.6 * f) + f * np.array([0.34, 0.27, 0.20])
    Image.fromarray((np.clip(a, 0, 1) ** (1 / 1.0) * 255).astype(np.uint8)).save(sortie)
    return sortie


def claim_block():
    """Armoire à outils (TC) : palette et montants de bois, tôles, écran dans son coffret, bande danger, outils accrochés dans la niche."""
    o = Objet("claim_block", "commune", "1 de large × 2 de haut", "haut", 1)
    P = o.P
    E = ECRAN

    def bois(A, k=0):
        return mat(A, f"bois{k}", "bois_brut", val=(1.25, 1.55, 1.0)[k], sat=0.80, teinte=(0.90, 0.92, 0.66), photo=("Wood060", "Wood062", "Wood060")[k], echelle=20.0,
                   distance=1.5, sol=(0, 4), usure=0.6, coulures=0.35)

    def peint(A):
        return mat(A, "peint", "tole_peinte", (0.060, 0.098, 0.082), ecaille=0.75, rouille=0.55, usure=1.0, bosses=0.2, coulures=0.45)

    def fer(A):
        return mat(A, "fer", "acier", val=0.52, rouille=0.45, usure=1.0, grain=0.7)

    def net(A):
        return mat(A, "net", "acier", val=0.95, sat=0.15, rouille=0.08, usure=1.0, usure_c=(0.8, 0.8, 0.78), metal=0.5, rug=0.34, grain=0.4, relief=0.4)

    def vis(A):
        return mat(A, "vis", "acier", val=1.0, rouille=0.15, usure=1.0, crasse=0.5, grain=0.4)

    def noir(A):
        return mat(A, "noir", "uni", (0.004, 0.004, 0.004), 1.0, crasse=0)

    # ------------------------------------------------------------------------------------------- palette
    def semelle(A, c):
        A.boite(c.a, c.b, bois(A, 2), 0.15, 2, "z")
    for k, x0 in enumerate((0.75, 6.75, 12.75)):
        P(f"semelle_{k}", "corps", (x0, 0, 3.0), (x0 + 2.5, 1.0, 15.5), semelle)

    def plateau(A, c):
        n = 4
        for i in range(n):
            z0, z1 = c.a[2] + 12.75 * i / n, c.a[2] + 12.75 * (i + 1) / n
            A.boite((c.a[0], c.a[1], z0 + (0.08 if i else 0)), (c.b[0], c.b[1] - random.uniform(0, 0.06), z1 - (0.08 if i < n - 1 else 0)), bois(A, i % 2), 0.18, 3, "x")
        A.boite((c.a[0] + 0.3, c.a[1] + 0.2, c.a[2] + 0.3), (c.b[0] - 0.3, c.b[1] - 0.3, c.b[2] - 0.3), noir(A), 0)
        for x in (1.9, 8.0, 14.1):
            A.tete((x, 1.62, c.a[2]), "north", 0.24, vis(A), 0.1)
    P("plateau", "corps", (0.5, 1.0, 2.75), (15.5, 2.25, 15.5), plateau)

    # ------------------------------------------------------------------------------------------- carcasse
    def montant(A, c):
        A.boite(c.a, c.b, bois(A, 1 if c.nom.endswith(("0", "3")) else 0), 0.2, 3, "y")
    for k, (x0, z0) in enumerate(((0.75, 3.25), (13.75, 3.25), (0.75, 14.0), (13.75, 14.0))):
        P(f"montant_{k}", "corps", (x0, 2.25, z0), (x0 + 1.5, 30.0, z0 + 1.5), montant)

    def paroi(A, c):
        import atelier3d as at
        ouest = c.a[0] < 8
        t = mat(A, "ondule" + ("o" if ouest else "e"), "tole_brute", photo="Metal041B" if ouest else "Metal022", val=0.80 if ouest else 0.95, sat=0.75, sol=(2, 7),
                echelle=24.0)
        at.ondulee(A, c.a, c.b, "west" if ouest else "east", t, 1.5, 0.2)
        x = (c.a[0] + c.b[0]) / 2
        A.boite((x - 0.05, c.a[1], c.a[2]), (x + 0.05, c.b[1], c.b[2]), t, 0)
        for y in (3.6, 16.0, 28.6):                                                  # rangs de vis
            for z in (5.7, 8.7, 11.7, 13.2):
                A.tete((c.a[0] + 0.05 if ouest else c.b[0] - 0.05, y, z), "west" if ouest else "east", 0.26, vis(A), 0.16)
        # dedans (vu dans la niche) : tôle plate, sombre
        A.boite((c.b[0] - 0.1, c.a[1], c.a[2]) if ouest else (c.a[0], c.a[1], c.a[2]), (c.b[0], c.b[1], c.b[2]) if ouest else (c.a[0] + 0.1, c.b[1], c.b[2]), fer(A), 0)
    P("paroi_o", "corps", (1.25, 2.25, 4.75), (1.75, 30.0, 14.0), paroi, sans=("hache_manche", "hache_oeil", "hache_fer"))
    P("paroi_e", "corps", (14.25, 2.25, 4.75), (14.75, 30.0, 14.0), paroi)

    def dos(A, c):
        for i in range(4):
            x0, x1 = c.a[0] + 11.5 * i / 4, c.a[0] + 11.5 * (i + 1) / 4
            A.boite((x0 + 0.05, c.a[1], c.a[2]), (x1 - 0.05, c.b[1], c.b[2] - random.uniform(0, 0.08)), bois(A, i % 2), 0.16, 2, "y")
    P("dos", "corps", (2.25, 2.25, 14.75), (13.75, 30.0, 15.25), dos, faces="south up down")

    # ------------------------------------------------------------------------------------------- coffret du haut
    def coffret(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite((x0, y0, z0), (x1, 27.05, z1), peint(A), 0.12, 2, "y")
        A.boite((x0, 27.15, z0 - 0.02), (x1, y1, z1), peint(A), 0.12, 2, "x")
        for y in (27.75, 28.4, 29.05):                                                # aération
            A.boite((4.6, y - 0.13, z0 - 0.04), (11.4, y + 0.13, z0 + 0.3), noir(A), 0.05, 2)
        for x in (x0 + 0.65, x1 - 0.65):
            for y in (28.4, 15.95, 18.2):
                A.tete((x, y, z0), "north", 0.28, vis(A), 0.16)
        # pupitre : embases des trois interrupteurs, collerette du voyant
        for x in (4.25, 6.0, 7.75):
            A.boite((x - 0.62, 15.75, z0 - 0.08), (x + 0.62, 18.0, z0 + 0.2), mat(A, "bakelite", "uni", (0.014, 0.013, 0.012), 0.35, usure=0.8, usure_c=(0.08, 0.075, 0.07),
                    crasse=0.5), 0.1, 3)
            A.cylindre((x, 16.85, z0 - 0.16), (x, 16.85, z0 + 0.1), 0.36, net(A), 18, 0.05)
        A.cylindre((11.25, 17.0, z0 - 0.12), (11.25, 17.0, z0 + 0.1), 1.05, net(A), 26, 0.08)
        A.boite((x0, y0 - 0.02, z0 + 0.2), (x1, y0 + 0.05, z1), fer(A), 0)               # plafond de la niche
    P("coffret", "corps", (2.25, 13.75, 3.5), (13.75, 30.0, 14.75), coffret, faces="north down",
      sans=("levier_0", "levier_1", "levier_2", "voyant", "ecran", "cadre_h", "cadre_b", "cadre_g", "cadre_d"))

    def bande(A, c):
        A.boite(c.a, (c.b[0], c.b[1], c.b[2] + 0.1), mat(A, "danger", "danger"), 0.1, 2, "x")
        for x in (c.a[0] + 0.5, c.b[0] - 0.5):
            A.tete((x, (c.a[1] + c.b[1]) / 2, c.a[2]), "north", 0.28, vis(A), 0.16)
    P("bande", "corps", (2.25, 13.75, 3.25), (13.75, 15.5, 3.5), bande)

    # coffret de l'écran : quatre barres d'acier épaisses, vis aux angles
    def cadre(A, c):
        A.boite(c.a, c.b, fer(A), 0.16, 3, "x" if c.b[0] - c.a[0] > 3 else "y")
        if c.b[0] - c.a[0] > 3:
            for x in (c.a[0] + 0.45, c.b[0] - 0.45):
                A.tete((x, (c.a[1] + c.b[1]) / 2, c.a[2]), "north", 0.26, vis(A), 0.14)
    zc = 2.75
    P("cadre_h", "corps", (2.75, E["y1"], zc), (13.25, 26.65, 3.5), cadre, libre=True)
    P("cadre_b", "corps", (2.75, 18.75, zc), (13.25, E["y0"], 3.5), cadre, libre=True)
    P("cadre_d", "corps", (2.75, E["y0"], zc), (E["x0"], E["y1"], 3.5), cadre, libre=True, faces="north east west")
    P("cadre_g", "corps", (E["x1"], E["y0"], zc), (13.25, E["y1"], 3.5), cadre, libre=True, faces="north east west")

    def ecran(A, c):
        from base import CUIT
        CUIT.mkdir(exist_ok=True)
        m = mat(A, "ecran", "ecran", image_ecran(CUIT / "ecran_tc.png"), E["x0"], E["x1"], E["y0"], E["y1"])
        A.boite(c.a, c.b, m, 0)
    P("ecran", "corps", (E["x0"], E["y0"], E["z"]), (E["x1"], E["y1"], 3.5), ecran, libre=True, faces="north", lumineux=True)

    def levier(A, c):
        A.boite(c.a, c.b, net(A), 0.12, 3, "y")
    for k, (x, haut) in enumerate(((4.25, True), (6.0, True), (7.75, False))):
        y0 = 16.75 if haut else 15.75
        P(f"levier_{k}", "corps", (x - 0.25, y0, 2.75), (x + 0.25, y0 + 1.25, 3.5), levier)

    def voyant(A, c):
        x, y = (c.a[0] + c.b[0]) / 2, (c.a[1] + c.b[1]) / 2
        A.cylindre((x, y, c.a[2]), (x, y, c.b[2]), 0.74, mat(A, "ambre", "ampoule", x, y, 0.75), 24)
    P("voyant", "corps", (10.5, 16.25, 3.0), (12.0, 17.75, 3.25), voyant, lumineux=True, ajour=True)

    # ------------------------------------------------------------------------------------------- niche et outils
    def fond_niche(A, c):
        A.boite(c.a, c.b, mat(A, "perce", "panneau_perce", (0.25, 0.150, 0.075), 1.5, 8.0, 2.25), 0)
    P("niche", "corps", (1.75, 2.25, 8.0), (14.25, 14.0, 8.5), fond_niche, faces="north")

    def marteau_manche(A, c):
        x, z = (c.a[0] + c.b[0]) / 2, (c.a[2] + c.b[2]) / 2
        m = mat(A, "manche", "bois_brut", val=0.80, teinte=(1.0, 0.66, 0.32), photo="Wood049", usure=0.5, distance=1.0, coulures=0)
        A.boite(c.a, c.b, m, 0.28, 4, "y")
        A.boite((c.a[0] - 0.02, c.a[1] + 0.2, c.a[2] - 0.02), (c.b[0] + 0.02, c.a[1] + 2.6, c.b[2] + 0.02), mat(A, "grip", "uni", (0.30, 0.028, 0.016), 0.5, usure=0.4), 0.28, 4, "y")
    P("marteau_manche", "corps", (11.0, 3.25, 6.75), (11.75, 10.5, 7.5), marteau_manche)

    def marteau_tete(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        zm = (z0 + z1) / 2
        A.boite((x0 + 1.1, y0 + 0.1, z0 + 0.1), (x1 - 0.95, y1 - 0.1, z1 - 0.1), net(A), 0.15, 3, "x")
        A.cylindre((x1 - 1.0, (y0 + y1) / 2, zm), (x1, (y0 + y1) / 2, zm), 0.62, net(A), 22, 0.08)
        A.profil([(x0, y0 + 0.05), (x0 + 0.5, y0 + 0.55), (x0 + 1.2, y0 + 0.3), (x0 + 1.2, y1 - 0.15), (x0 + 0.55, y1 - 0.35)], "z", z0 + 0.1, z1 - z0 - 0.2, net(A), biseau=0.06)
    P("marteau_tete", "corps", (9.75, 10.0, 6.5), (13.0, 11.5, 7.75), marteau_tete, ajour=True)

    def cle(A, c):
        """Clé mixte : fourche en haut, oeil en bas."""
        import atelier3d as at
        x, z = (c.a[0] + c.b[0]) / 2, c.a[2]
        y0, y1 = c.a[1], c.b[1]
        R = 0.98
        haut = at.arc(x, y1 - R, R, -60, 58, 12) + [(x + 0.42, y1 - 0.55), (x + 0.36, y1 - 1.2), (x - 0.36, y1 - 1.2), (x - 0.42, y1 - 0.55)] + at.arc(x, y1 - R, R, 122, 240, 12)
        bas = [(x - 0.34, y0 + 1.7)] + at.arc(x, y0 + 0.95, 0.93, 115, 425, 24) + [(x + 0.34, y0 + 1.7)]
        A.profil(haut + bas, "z", z + 0.02, 0.4, net(A), trous=[at.arc(x, y0 + 0.95, 0.50, 0, 330, 11)], biseau=0.07, fil="y")
    P("cle", "corps", (7.25, 3.25, 7.0), (9.25, 11.75, 7.5), cle, ajour=True, faces="north")

    def scie(A, c):
        """Scie égoïne, la lame en bas, la poignée de bois en haut."""
        import atelier3d as at
        x0, x1, y0, y1, z = c.a[0], c.b[0], c.a[1], c.b[1], c.a[2]
        lame = [(x0 + 0.35, y1 - 2.6)]
        n = 15
        for k in range(n):                                                           # dents, côté ouest (à droite pour le joueur)
            y = y1 - 2.6 - (y1 - 2.6 - y0) * k / n
            lame += [(x0 + 0.12, y - 0.12), (x0 + 0.42, y - (y1 - 2.6 - y0) / n + 0.02)]
        lame += [(x0 + 0.5, y0), (x0 + 1.75, y0), (x1 - 0.15, y1 - 2.6)]
        A.profil(lame, "z", z + 0.16, 0.12, net(A), biseau=0.03, fil="y")
        m = mat(A, "manche", "bois_brut", val=0.80, teinte=(1.0, 0.66, 0.32), photo="Wood049", usure=0.5, distance=1.0, coulures=0)
        xm, ym = (x0 + x1) / 2 + 0.05, y1 - 1.55
        A.profil([(x0 + 0.1, ym - 1.15), (x0 + 0.15, ym + 0.9), (x0 + 0.65, ym + 1.5), (x1 - 0.6, ym + 1.52), (x1 - 0.05, ym + 1.0), (x1 - 0.1, ym - 1.2)], "z", z, 0.42, m,
                 trous=[[(xm - 0.62, ym - 0.45), (xm - 0.62, ym + 0.55), (xm - 0.3, ym + 0.85), (xm + 0.35, ym + 0.85), (xm + 0.65, ym + 0.5), (xm + 0.65, ym - 0.45)]], biseau=0.1)
        for dx in (-0.8, 0.8):
            A.tete((xm + dx, ym - 0.85, z), "north", 0.2, vis(A), 0.1)
    P("scie", "corps", (3.25, 3.0, 7.0), (6.25, 12.0, 7.5), scie, ajour=True, faces="north")

    # ------------------------------------------------------------------------------------------- flancs : hache à l'ouest, batterie à l'est
    def hache_manche(A, c):
        m = mat(A, "manche_h", "bois_brut", val=0.70, teinte=(1.0, 0.68, 0.36), photo="Wood049", usure=0.6, distance=1.0, coulures=0.1)
        A.boite(c.a, c.b, m, 0.2, 3, "y")
        A.boite((c.a[0] - 0.02, c.a[1] + 0.15, c.a[2] - 0.02), (c.b[0] + 0.02, c.a[1] + 3.6, c.b[2] + 0.02), mat(A, "grip", "uni", (0.30, 0.028, 0.016), 0.5, usure=0.4), 0.2, 3, "y")
    P("hache_manche", "corps", (0.5, 6.0, 8.75), (1.25, 23.0, 9.75), hache_manche)

    def hache_oeil(A, c):
        A.boite(c.a, c.b, net(A), 0.18, 3, "z")
    P("hache_oeil", "corps", (0.25, 20.5, 8.5), (1.25, 22.75, 10.75), hache_oeil)

    def hache_fer(A, c):
        """Lame de hache, tranchant vers l'avant ; arête peinte en rouge, fil poli."""
        z0, z1, y0, y1, x = c.a[2], c.b[2], c.a[1], c.b[1], c.a[0]
        rouge = mat(A, "rouge", "tole_peinte", (0.36, 0.022, 0.014), ecaille=0.6, rouille=0.2, usure=1.0, bosses=0.0)
        h = y1 - y0
        A.profil([(z1, y0 + 1.15), (z1, y1 - 1.15), (z0 + 2.3, y1 - 0.75), (z0 + 1.25, y1 - 0.2), (z0 + 1.25, y0 + 0.2), (z0 + 2.3, y0 + 0.75)], "x", x + 0.05, 0.4, rouge, biseau=0.06)
        A.profil([(z0 + 1.35, y1 - 0.18), (z0 + 0.45, y1), (z0 + 0.08, y0 + h * 0.74), (z0, y0 + h * 0.5), (z0 + 0.08, y0 + h * 0.26), (z0 + 0.45, y0), (z0 + 1.35, y0 + 0.18)], "x",
                 x + 0.1, 0.3, mat(A, "poli", "acier", val=2.2, sat=0.1, rouille=0.0, usure=1.0, usure_c=(0.9, 0.9, 0.9), metal=0.35, rug=0.3, grain=0.3), biseau=0.08)
    P("hache_fer", "corps", (0.5, 19.25, 4.75), (1.0, 24.0, 8.5), hache_fer, ajour=True, faces="west east")

    def batterie(A, c):
        noire = mat(A, "bac", "uni", (0.017, 0.018, 0.020), 0.45, usure=0.9, usure_c=(0.10, 0.10, 0.10), crasse=0.6, grain=0.2)
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite((x0, y0, z0), (x1 - 0.12, y1 - 1.4, z1), noire, 0.15, 3, "z")
        A.boite((x0, y1 - 1.3, z0 - 0.0), (x1, y1, z1), noire, 0.15, 3, "z")
        A.boite((x0, y0 + 1.1, z0 + 1.0), (x1 - 0.05, y1 - 2.6, z1 - 1.0), mat(A, "etiq", "uni", (0.42, 0.30, 0.035), 0.5, usure=0.5, usure_c=(0.6, 0.55, 0.4), grain=0.25), 0.08, 2)
        for z in (z0 + 1.6, (z0 + z1) / 2, z1 - 1.6):
            A.cylindre((x0 + 0.5, y1 - 0.05, z), (x0 + 0.5, y1 + 0.1, z), 0.3, noire, 14)
    P("batterie", "corps", (14.75, 2.25, 5.5), (15.75, 7.75, 13.25), batterie)

    def borne(rouge):
        def faire(A, c):
            A.boite(c.a, c.b, mat(A, f"borne{rouge}", "uni", (0.45, 0.02, 0.012) if rouge else (0.05, 0.05, 0.055), 0.4, usure=0.5, crasse=0.4), 0.12, 3)
        return faire
    P("borne_r", "corps", (14.75, 7.75, 6.5), (15.5, 8.5, 7.5), borne(True))
    P("borne_n", "corps", (14.75, 7.75, 11.25), (15.5, 8.5, 12.25), borne(False))

    def cable(coul):
        def faire(A, c):
            x, z = (c.a[0] + c.b[0]) / 2, (c.a[2] + c.b[2]) / 2
            A.boite(c.a, c.b, mat(A, f"cable{coul}", "uni", coul, 0.4, crasse=0.5, distance=0.6), 0.2, 4, "y")
        return faire
    P("cable_r", "corps", (14.75, 8.5, 6.75), (15.25, 20.0, 7.25), cable((0.36, 0.022, 0.014)))
    P("cable_n", "corps", (14.75, 8.5, 11.5), (15.25, 20.0, 12.0), cable((0.018, 0.018, 0.020)))

    def boitier(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite((x0, y0, z0), (x1 - 0.2, y1, z1), peint(A), 0.15, 3, "y")
        A.boite((x0, y0 + 0.35, z0 + 0.35), (x1, y1 - 0.35, z1 - 0.35), peint(A), 0.15, 3, "y")
        for y in (y0 + 0.8, y1 - 0.8):
            for z in (z0 + 0.8, z1 - 0.8):
                A.tete((x1, y, z), "east", 0.24, vis(A), 0.12)
        A.boite((x1 - 0.1, y0 + 1.7, z0 + 1.5), (x1 + 0.08, y1 - 1.7, z1 - 1.5), mat(A, "danger", "danger"), 0.06, 2)
    P("boitier", "corps", (14.75, 20.0, 6.0), (15.5, 25.5, 12.75), boitier)

    # ------------------------------------------------------------------------------------------- équerres et toit
    def equerre(A, c):
        A.boite(c.a, c.b, fer(A), 0.1, 2, "y")
        xm = (c.a[0] + c.b[0]) / 2
        for y in (c.a[1] + 0.6, c.b[1] - 0.6):
            A.tete((xm, y, c.a[2]), "north", 0.30, vis(A), 0.18)
    for k, (x0, y0) in enumerate(((0.5, 27.5), (13.5, 27.5), (0.5, 2.25), (13.5, 2.25))):
        P(f"equerre_{k}", "corps", (x0, y0, 3.0), (x0 + 2.0, y0 + 2.5, 3.25), equerre)

    def toit(A, c):
        import atelier3d as at
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        t = mat(A, "toit", "tole_brute", photo="Metal041C", val=0.95, sat=0.9, teinte=(1.0, 0.94, 0.78), echelle=22.0, usure=0.6)
        A.boite((x0, y0, z0), (x1, y1 - 0.42, z1), t, 0.14, 3, "x")
        at.ondulee(A, c.a, c.b, "up", t, 1.6, 0.2, "z")
        A.boite((x0, y1 - 0.5, z0), (x1, y1, z0 + 0.5), t, 0.14, 3, "x")                # bord avant roulé
        A.boite((x0, y1 - 0.5, z1 - 0.5), (x1, y1, z1), t, 0.14, 3, "x")
        for x in (2.2, 8.0, 13.8):
            A.tete((x, (y0 + y1) / 2, z0), "north", 0.28, vis(A), 0.16)
    P("toit", "corps", (0.25, 30.0, 2.75), (15.75, 31.5, 15.75), toit)
    o.reglage = {"degrade": (0.90, 1.04), "accent": 0.5}
    return o


# =============================================================================================== caisse d'armes
VIOLET = (0.24, 0.045, 0.70)


def caisse_armes():
    """Épique : caisse d'armes en polymère noir nervuré, coins renforcés, joint et attaches violets anodisés, mousse découpée dedans."""
    o = Objet("caisse_armes", "epique", "2 de large × 1 de haut", "large", 10)
    P = o.P

    def poly(A, k=0):
        return mat(A, f"poly{k}", "polymere", (0.034, 0.036, 0.042) if k == 0 else (0.022, 0.023, 0.027), usure=(0.7, 0.9)[k])

    def violet(A):
        return mat(A, "violet", "anodise", VIOLET)

    def fer(A):
        return mat(A, "fer", "acier", val=0.75, sat=0.15, rouille=0.0, usure=1.0, usure_c=(0.75, 0.75, 0.76), metal=0.5, rug=0.36, grain=0.4, relief=0.3)

    def vis(A):
        return mat(A, "vis", "acier", val=1.3, sat=0.1, rouille=0.0, usure=1.0, crasse=0.5, grain=0.3)

    def gomme(A):
        return mat(A, "gomme", "polymere", (0.012, 0.012, 0.013), (0.055, 0.055, 0.058), rayures=0.0, poussiere=0.15, rug=0.75)

    def coque(A, c):
        A.boite(c.a, c.b, poly(A), 0.16, 3, "x")

    P("devant", "corps", (1.0, 0.75, 2.5), (31.0, 9.5, 3.5), coque, ouvert="south", sans=("attache_0", "attache_1"))
    P("dos", "corps", (1.0, 0.75, 14.25), (31.0, 9.5, 15.25), coque, ouvert="north")
    P("ouest", "corps", (1.0, 0.75, 3.5), (2.0, 9.5, 14.25), coque, ouvert="east")
    P("est", "corps", (30.0, 0.75, 3.5), (31.0, 9.5, 14.25), coque, ouvert="west")

    # joint d'étanchéité violet, tout autour de l'ouverture
    def joint(fil):
        def faire(A, c):
            A.boite(c.a, c.b, violet(A), 0.14, 3, fil)
        return faire
    P("joint_n", "corps", (0.75, 9.5, 2.25), (31.25, 10.0, 3.5), joint("x"), ouvert="up south", ciel=0.8, sans=("attache_0", "attache_1"))
    P("joint_s", "corps", (0.75, 9.5, 14.25), (31.25, 10.0, 15.5), joint("x"), ouvert="up north", ciel=0.8)
    P("joint_o", "corps", (0.75, 9.5, 3.5), (2.0, 10.0, 14.25), joint("z"), ouvert="up east", ciel=0.8)
    P("joint_e", "corps", (30.0, 9.5, 3.5), (31.25, 10.0, 14.25), joint("z"), ouvert="up west", ciel=0.8)

    # mousse découpée à la forme d'un fusil et de trois chargeurs
    FUSIL = [(4.2, 7.6), (4.2, 10.6), (5.2, 10.8), (7.9, 9.4), (10.2, 9.1), (10.6, 9.3), (9.8, 12.3), (11.4, 12.8), (12.3, 10.0), (14.2, 10.0), (13.8, 13.2),
             (15.8, 13.5), (16.4, 9.9), (17.2, 9.5), (23.0, 9.3), (23.0, 8.6), (25.0, 8.5), (25.0, 8.8), (27.7, 8.8), (27.7, 7.7), (25.0, 7.7), (25.0, 7.95),
             (23.0, 7.9), (23.0, 6.8), (22.2, 6.8), (22.1, 7.3), (17.3, 7.3), (17.1, 6.3), (12.5, 6.3), (12.3, 7.2), (10.2, 7.3), (7.6, 7.6)]

    def mousse(A, c):
        m, f = mat(A, "mousse", "mousse"), mat(A, "mousse_fond", "mousse", (0.020, 0.018, 0.024))
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        def chargeur(x, z):
            return [(x, z), (x + 1.9, z), (x + 1.75, z + 3.1), (x - 0.15, z + 3.1)]
        trous = [FUSIL] + [chargeur(x, 10.4) for x in (18.2, 21.2, 24.2)] + [[(18.4, 4.3), (26.6, 4.3), (26.6, 5.6), (18.4, 5.6)]]
        A.profil([(x0 - 0.2, z0 - 0.2), (x1 + 0.2, z0 - 0.2), (x1 + 0.2, z1 + 0.2), (x0 - 0.2, z1 + 0.2)], "y", y1 - 1.4, 1.4, m, trous=trous, biseau=0.12)
        A.boite((x0, y0, z0), (x1, y1 - 1.35, z1), f, 0)
    P("mousse", "corps", (2.0, 0.75, 3.5), (30.0, 7.0, 14.25), mousse, faces="up down", ouvert="up", gain={"up": 1.25})

    # coins renforcés
    def coin(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        ouest, nord = x0 < 16, z0 < 9
        A.boite(c.a, c.b, poly(A, 1), 0.42, 4, "x")
        xm, ym, zm = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
        fa, ze = ("north", z0) if nord else ("south", z1)
        fc, xe = ("west", x0) if ouest else ("east", x1)
        for p, f in (((xm, ym, ze), fa), ((xe, ym, zm), fc)) + ((((xm, y1, zm), "up"),) if y0 > 5 else ()):
            A.tete(p, f, 0.62, fer(A), 0.14, "plat")
            A.tete(p, f, 0.36, violet(A), 0.30, "six")
    for k, (x0, z0) in enumerate(((0.5, 2.0), (28.0, 2.0), (0.5, 12.0), (28.0, 12.0))):
        P(f"coin_{k}", "corps", (x0, 0, z0), (x0 + 3.5, 4.5, z0 + 3.5), coin)

    # nervures de la face avant
    def nervure(A, c):
        A.boite(c.a, (c.b[0], c.b[1], c.b[2] + 0.1), poly(A), 0.2, 3, "y")
    XN = (4.75, 10.5, 20.5, 26.25)
    for k, x0 in enumerate(XN):
        P(f"nervure_{k}", "corps", (x0, 1.5, 2.25), (x0 + 1.0, 9.0, 2.5), nervure)

    # poignée du devant : deux pattes d'acier, prise en gomme
    def patte(A, c):
        A.boite(c.a, c.b, fer(A), 0.22, 3, "y")
        A.tete(((c.a[0] + c.b[0]) / 2, c.b[1] - 0.6, c.a[2]), "north", 0.30, vis(A), 0.18)
    P("patte_0", "corps", (12.5, 5.0, 1.75), (13.75, 7.75, 2.5), patte)
    P("patte_1", "corps", (18.25, 5.0, 1.75), (19.5, 7.75, 2.5), patte)

    def prise(A, c):
        y, z = (c.a[1] + c.b[1]) / 2, (c.a[2] + c.b[2]) / 2
        A.boite(c.a, c.b, gomme(A), 0.3, 4, "x")
        for k in range(7):
            x = c.a[0] + 0.55 + k * 0.565
            A.boite((x - 0.12, c.a[1] - 0.02, c.a[2] - 0.03), (x + 0.12, c.b[1] + 0.02, c.b[2] + 0.02), poly(A), 0.1, 2)
        del y, z
    P("prise", "corps", (13.75, 5.0, 1.75), (18.25, 6.25, 2.5), prise)

    # poignées de côté : cuvette et barre
    def cuvette(A, c):
        ouest = c.a[0] < 16
        A.boite(c.a, c.b, poly(A, 1), 0.16, 3, "z")
        x = c.a[0] if ouest else c.b[0]
        A.boite((x - 0.02 if ouest else x - 0.12, 3.6, 7.0), (x + 0.12 if ouest else x + 0.02, 6.6, 10.75), mat(A, "noir", "uni", (0.004, 0.004, 0.005), 1.0, crasse=0), 0.1, 2)
    P("cuvette_o", "corps", (0.75, 3.0, 6.25), (1.0, 7.75, 11.5), cuvette)
    P("cuvette_e", "corps", (31.0, 3.0, 6.25), (31.25, 7.75, 11.5), cuvette)

    def barre(A, c):
        A.boite(c.a, c.b, gomme(A), 0.24, 4, "z")
        for z in (c.a[2] + 0.4, c.b[2] - 0.4):
            A.boite((c.a[0] - 0.02, c.a[1] - 0.02, z - 0.35), (c.b[0] + 0.02, c.b[1] + 0.02, z + 0.35), fer(A), 0.2, 3)
    P("barre_o", "corps", (0.5, 5.5, 6.5), (0.75, 6.75, 11.25), barre)
    P("barre_e", "corps", (31.25, 5.5, 6.5), (31.5, 6.75, 11.25), barre)

    def gache(A, c):
        A.boite(c.a, c.b, fer(A), 0.14, 3, "x")
        for x in (c.a[0] + 0.5, c.b[0] - 0.5):
            A.tete((x, c.a[1] + 0.5, c.a[2]), "north", 0.25, vis(A), 0.15)
    for k, x0 in enumerate((6.5, 22.5)):
        P(f"gache_{k}", "corps", (x0, 5.0, 2.25), (x0 + 3.0, 7.5, 2.5), gache, sans=("attache_0", "attache_1"))

    # ------------------------------------------------------------------------------------------- couvercle
    o.m.os_mobile("couvercle", (16.0, 10.0, 15.5), "x", [(0, 0), (0.15, 4), (1, 78)])

    def semelle(A, c):
        """Bord du couvercle ; dessous, la gorge du joint."""
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite((x0, y0 + 0.02, z0), c.b, poly(A), 0.15, 3, "x")
        A.boite((x0 + 0.45, y0 - 0.005, z0 + 0.45), (x1 - 0.45, y0 + 0.2, z1 - 0.45), mat(A, "noir", "uni", (0.004, 0.004, 0.005), 1.0, crasse=0), 0)
        A.boite((x0 + 0.95, y0 - 0.02, z0 + 0.95), (x1 - 0.95, y0 + 0.2, z1 - 0.95), poly(A), 0.05, 1, "x")
    P("c_semelle", "couvercle", (0.75, 10.0, 2.25), (31.25, 10.5, 15.5), semelle, ouvert="down", gain={"down": 1.35})

    def alveoles(A, c):
        """Mousse à alvéoles sous le couvercle."""
        import math
        m = mat(A, "mousse_c", "mousse", (0.062, 0.058, 0.070), distance=0.9)
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite((x0, y0 + 0.45, z0), (x1, y1 + 0.1, z1), m, 0.1, 2, "x")
        nx, nz = int((x1 - x0) * 5), int((z1 - z0) * 5)
        pts, fs = [], []
        for i in range(nx + 1):
            for j in range(nz + 1):
                x, z = x0 + (x1 - x0) * i / nx, z0 + (z1 - z0) * j / nz
                h = math.sin((x - x0) / 1.75 * math.pi) * math.sin((z - z0) / 1.75 * math.pi)
                pts.append((x, y0 + 0.26 - 0.26 * h, z))
                if i and j:
                    a = (i - 1) * (nz + 1) + j - 1
                    fs.append((a, a + 1, a + nz + 2, a + nz + 1))
        A.forme(pts, fs, m, lisse=True)
    P("c_mousse", "couvercle", (3.75, 9.25, 4.25), (28.25, 10.0, 13.0), alveoles, faces="down north south east west", ouvert="down north south east west", gain={"down": 1.45})

    def dessus(A, c):
        A.boite(c.a, c.b, poly(A), 0.2, 3, "x")
    P("c_dessus", "couvercle", (1.0, 10.5, 2.5), (31.0, 12.5, 15.25), dessus, sans=("attache_0", "attache_1"))

    def nervure_haut(A, c):
        A.boite((c.a[0], c.a[1] - 0.1, c.a[2]), c.b, poly(A), 0.24, 3, "x")
    for k, z0 in enumerate((4.75, 8.0, 11.25)):
        P(f"c_nervure_h{k}", "couvercle", (5.0, 12.5, z0), (27.0, 13.0, z0 + 1.5), nervure_haut)
    for k, x0 in enumerate(XN):
        P(f"c_nervure_{k}", "couvercle", (x0, 10.75, 2.25), (x0 + 1.0, 12.25, 2.5), nervure)
    for k, (x0, z0) in enumerate(((0.5, 2.0), (28.0, 2.0), (0.5, 12.0), (28.0, 12.0))):
        P(f"c_coin_{k}", "couvercle", (x0, 10.75, z0), (x0 + 3.5, 13.0, z0 + 3.5), coin)

    # attaches violettes : palette, gorge, axe d'acier
    def attache(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite(c.a, c.b, violet(A), 0.2, 4, "y")
        A.boite((x0 + 0.6, y0 + 0.9, z0 - 0.02), (x1 - 0.6, y1 - 0.9, z0 + 0.2), mat(A, "violet_creux", "anodise", tuple(v * 0.45 for v in VIOLET), usure=0.5), 0.12, 3, "y")
        A.boite((x0 + 0.35, y0 + 0.25, z0 - 0.06), (x1 - 0.35, y0 + 0.6, z0 + 0.1), violet(A), 0.08, 2, "x")
    P("attache_0", "couvercle", (6.75, 6.0, 1.75), (9.25, 10.75, 2.25), attache, ouvert="south", gain={"south": 1.2})
    P("attache_1", "couvercle", (22.75, 6.0, 1.75), (25.25, 10.75, 2.25), attache, ouvert="south", gain={"south": 1.2})

    def axe(A, c):
        A.boite(c.a, c.b, fer(A), 0.2, 3, "x")
        for x in (c.a[0] + 0.5, c.b[0] - 0.5):
            A.tete((x, (c.a[1] + c.b[1]) / 2, c.a[2]), "north", 0.27, violet(A), 0.16)
    P("axe_0", "couvercle", (6.5, 10.75, 1.75), (9.5, 12.0, 2.5), axe)
    P("axe_1", "couvercle", (22.5, 10.75, 1.75), (25.5, 12.0, 2.5), axe)
    o.reglage = {"degrade": (0.90, 1.05), "accent": 0.45, "gamma": 1.0, "clarte": 0.90}
    return o


# =============================================================================================== coffre-fort
def coffre_fort():
    """Légendaire : coffre-fort en acier graphite épais, encadrement riveté de laiton, cadran gradué, volant, gonds massifs."""
    o = Objet("coffre_fort", "legendaire", "1 de large × 2 de haut", "haut", 18)
    P = o.P

    def graphite(A, k=0):
        return mat(A, f"graphite{k}", "tole_peinte", ((0.024, 0.026, 0.032), (0.016, 0.0175, 0.022))[k], ecaille=0.25, rouille=0.0, usure=0.75, metal_c=(0.34, 0.34, 0.35),
                   bosses=0.05, coulures=0.1, rug=0.40, brillant=0.45, sol=(0, 2.5))

    def or_(A):
        return mat(A, "or", "laiton", val=1.15, teinte=(0.98, 0.96, 0.36), usure=0.9, crasse=0.75)

    def acier_(A):
        return mat(A, "acier", "acier", val=1.1, sat=0.12, rouille=0.0, usure=1.0, usure_c=(0.85, 0.85, 0.85), metal=0.5, rug=0.32, grain=0.4, relief=0.3)

    def sombre(A):
        return mat(A, "sombre", "acier", val=0.17, sat=0.2, rouille=0.0, usure=0.9, usure_c=(0.34, 0.35, 0.36), grain=0.3, relief=0.2)

    def rouge(A):
        return mat(A, "velours", "velours")

    def filet(A, f, u0, u1, v0, v1, prof, ep=0.24, haut=0.07):
        """Filet de laiton rectangulaire posé sur la face f (u le long, v en hauteur)."""
        def pave(a0, a1, b0, b1):
            s = {"north": 1, "west": 1, "south": -1, "east": -1}[f]
            p0, p1 = sorted((prof - s * haut, prof + s * 0.1))
            return ((a0, b0, p0), (a1, b1, p1)) if f in ("north", "south") else ((p0, b0, a0), (p1, b1, a1))
        for q in ((u0, u1, v0, v0 + ep), (u0, u1, v1 - ep, v1), (u0, u0 + ep, v0 + ep, v1 - ep), (u1 - ep, u1, v0 + ep, v1 - ep)):
            A.boite(*pave(*q), or_(A), 0.05, 2, "x")

    # ------------------------------------------------------------------------------------------- caisson
    def pied(A, c):
        A.boite(c.a, c.b, sombre(A), 0.2, 3, "x")
    for k, (x0, z0) in enumerate(((1.0, 3.25), (12.5, 3.25), (1.0, 12.5), (12.5, 12.5))):
        P(f"pied_{k}", "corps", (x0, 0, z0), (x0 + 2.5, 1.0, z0 + 2.5), pied)

    def flanc(A, c):
        ouest = c.a[0] < 8
        x, f = (c.a[0], "west") if ouest else (c.b[0], "east")
        A.boite(c.a, c.b, graphite(A, 0), 0.08, 2, "y")
        A.boite((c.b[0] - 0.12, c.a[1], c.a[2]) if ouest else (c.a[0] - 0.01, c.a[1], c.a[2]), (c.b[0] + 0.01, c.b[1], c.b[2]) if ouest else (c.a[0] + 0.12, c.b[1], c.b[2]), rouge(A), 0)
        filet(A, f, c.a[2] + 1.25, c.b[2] - 1.25, c.a[1] + 1.0, c.b[1] - 1.0, x)
    P("ouest", "corps", (0.75, 2.5, 4.0), (2.0, 30.0, 15.25), flanc, ouvert="east", gain={"east": 1.1})
    P("est", "corps", (14.0, 2.5, 4.0), (15.25, 30.0, 15.25), flanc, ouvert="west", gain={"west": 1.1})

    def dalle(A, c):
        haut = c.a[1] > 16
        A.boite(c.a, c.b, graphite(A, 0), 0.18, 3, "x")
        y = c.a[1] if haut else c.b[1]
        A.boite((c.a[0] + 1.25, y - 0.01 if haut else y - 0.12, c.a[2]), (c.b[0] - 1.25, y + 0.12 if haut else y + 0.01, c.b[2] - 1.0), rouge(A), 0)
        if haut:
            for a, b in (((2.0, 5.2), (14.0, 5.44)), ((2.0, 13.8), (14.0, 14.04)), ((2.0, 5.44), (2.24, 13.8)), ((13.76, 5.44), (14.0, 13.8))):
                A.boite((a[0], c.b[1] - 0.1, a[1]), (b[0], c.b[1] + 0.07, b[1]), or_(A), 0.05, 2)
    P("bas", "corps", (0.75, 1.0, 4.0), (15.25, 2.5, 15.25), dalle, ouvert="up")
    P("haut", "corps", (0.75, 30.0, 4.0), (15.25, 31.5, 15.25), dalle, ouvert="down")

    def dos(A, c):
        A.boite((c.a[0], c.a[1], c.a[2] + 0.2), c.b, graphite(A, 0), 0.1, 2, "y")
        A.boite(c.a, (c.b[0], c.b[1], c.a[2] + 0.2), rouge(A), 0)
    P("dos", "corps", (2.0, 2.5, 14.25), (14.0, 30.0, 15.5), dos, ouvert="north", faces="north south east west up down")

    # encadrement épais, rivets de laiton
    def cadre(fil):
        def faire(A, c):
            A.boite(c.a, c.b, graphite(A, 1), 0.28, 4, fil)
            L = c.b[0] - c.a[0] if fil == "x" else c.b[1] - c.a[1]
            n = max(2, round(L / 3.4))
            for k in range(n):
                t = 0.95 + (L - 1.9) * k / (n - 1)
                p = (c.a[0] + t, (c.a[1] + c.b[1]) / 2, c.a[2]) if fil == "x" else ((c.a[0] + c.b[0]) / 2, c.a[1] + t, c.a[2])
                A.tete(p, "north", 0.34, or_(A), 0.22)
        return faire
    P("cadre_h", "corps", (0.5, 29.5, 2.75), (15.5, 31.5, 4.0), cadre("x"), ouvert="down")
    P("cadre_b", "corps", (0.5, 1.0, 2.75), (15.5, 3.0, 4.0), cadre("x"), ouvert="up")
    P("cadre_o", "corps", (0.5, 3.0, 2.75), (2.0, 29.5, 4.0), cadre("y"), ouvert="east")
    P("cadre_e", "corps", (14.0, 3.0, 2.75), (15.5, 29.5, 4.0), cadre("y"), ouvert="west")

    def gond(A, c):
        x, z = (c.a[0] + c.b[0]) / 2, (c.a[2] + c.b[2]) / 2
        A.boite(c.a, c.b, sombre(A), 0.24, 4, "y")
        for y0, y1 in ((c.a[1] - 0.0, c.a[1] + 0.5), (c.b[1] - 0.5, c.b[1]), ((c.a[1] + c.b[1]) / 2 - 0.18, (c.a[1] + c.b[1]) / 2 + 0.18)):
            A.boite((c.a[0] - 0.03, y0, c.a[2] - 0.03), (c.b[0] + 0.03, y1, c.b[2] + 0.03), or_(A), 0.2, 3)
        del x, z
    for k, y0 in enumerate((5.0, 22.5)):
        P(f"gond_{k}", "corps", (15.5, y0, 2.75), (16.0, y0 + 5.0, 4.0), gond)

    def etagere(A, c):
        A.boite((c.a[0], c.a[1], c.a[2] + 0.2), c.b, rouge(A), 0.05, 1, "x")
        A.boite((c.a[0], c.a[1] - 0.02, c.a[2]), (c.b[0], c.b[1] + 0.02, c.a[2] + 0.3), or_(A), 0.1, 3, "x")
    for k, y0 in enumerate((11.5, 20.75)):
        P(f"etagere_{k}", "corps", (2.0, y0, 4.5), (14.0, y0 + 0.75, 14.25), etagere, ouvert="up down north")

    # ------------------------------------------------------------------------------------------- porte blindée
    o.m.os_mobile("porte", (15.5, 16.0, 3.25), "y", [(0, 0), (0.3, 0), (1, -100)])
    o.m.os_mobile("poignee", (8.0, 12.0, 2.25), "z", [(0, 0), (0.3, -90), (1, -90)], parent="porte")

    def porte(A, c):
        """Dalle de la porte ; au dos, le mécanisme : tôle d'acier, crémaillère, trois tringles et leurs guides."""
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite((x0 + 0.22, y0 + 0.22, z0), (x1 - 0.22, y1 - 0.22, z1 - 0.12), graphite(A, 1), 0.22, 4, "y")
        A.boite((x0, y0, z0 + 0.12), (x1, y1, z0 + 0.32), mat(A, "noir", "uni", (0.003, 0.003, 0.004), 1.0, crasse=0), 0)      # jeu sombre autour
        A.boite((x0 + 0.5, y0 + 0.5, z1 - 0.2), (x1 - 0.5, y1 - 0.5, z1), sombre(A), 0.12, 2, "y")
        A.boite((x0 + 1.4, y0 + 1.6, z1 - 0.1), (x1 - 1.4, y1 - 1.6, z1 + 0.12), mat(A, "plaque_dos", "acier", val=0.26, sat=0.15, rouille=0.0, usure=0.9, usure_c=(0.42, 0.42, 0.43), grain=0.5, relief=0.4), 0.12, 2, "y")
        for y in YP:                                                              # tringles vers les pênes
            A.cylindre((x0 + 0.2, y + 0.75, z1 + 0.2), (8.0, y + 0.75, z1 + 0.2), 0.34, acier_(A), 20)
            A.boite((3.4, y + 0.1, z1), (4.6, y + 1.4, z1 + 0.42), sombre(A), 0.12, 2)
            for v in (y + 0.32, y + 1.18):
                A.tete((4.0, v, z1 + 0.42), "south", 0.18, or_(A), 0.1)
        A.boite((7.55, YP[0], z1), (8.45, YP[2] + 1.5, z1 + 0.35), acier_(A), 0.12, 2, "y")
        A.cylindre((8.0, 12.0, z1), (8.0, 12.0, z1 + 0.45), 1.5, or_(A), 32, 0.06)
        A.cylindre((8.0, 12.0, z1), (8.0, 12.0, z1 + 0.52), 0.6, acier_(A), 24, 0.06)
        for x in (x0 + 1.0, x1 - 1.0):
            for y in (y0 + 1.1, y1 - 1.1):
                A.tete((x, y, z1), "south", 0.32, or_(A), 0.2)
    YP = (5.5, 15.25, 25.0)
    P("porte", "porte", (2.0, 3.0, 2.5), (14.0, 29.5, 4.0), porte, ouvert="south west east up down", devant=0.7, ciel=1.0)

    def panneau(A, c):
        """Panneau avant bombé : filet de laiton, bague du cadran, embase du volant, coins de laiton."""
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite(c.a, (c.b[0], c.b[1], c.b[2] + 0.1), graphite(A, 0), 0.24, 4, "y")
        filet(A, "north", x0 + 0.8, x1 - 0.8, y0 + 0.8, y1 - 0.8, z0, 0.26, 0.08)
        for sx, sy in ((x0 + 0.8, y0 + 0.8), (x1 - 0.8, y0 + 0.8), (x0 + 0.8, y1 - 0.8), (x1 - 0.8, y1 - 0.8)):
            dx, dy = (1 if sx < 8 else -1), (1 if sy < 16 else -1)
            A.profil([(sx, sy), (sx + dx * 1.7, sy), (sx, sy + dy * 1.7)][::dx * dy], "z", z0 - 0.08, 0.2, or_(A), biseau=0.03)
        A.cylindre((8.0, 21.25, z0 - 0.1), (8.0, 21.25, z0 + 0.1), 2.75, or_(A), 48, 0.06)
        A.cylindre((8.0, 12.0, z0 - 0.1), (8.0, 12.0, z0 + 0.1), 1.9, sombre(A), 40, 0.08)
    P("panneau", "porte", (3.0, 4.0, 2.25), (13.0, 28.5, 2.5), panneau, sans=("volant", "moyeu", "bouton", "disque"))

    def pene(A, c):
        A.boite(c.a, c.b, acier_(A), 0.2, 3, "x")
    for k, y in enumerate(YP):
        P(f"pene_{k}", "porte", (1.0, y, 3.0), (2.0, y + 1.5, 3.75), pene, ouvert="north south west up down")

    def disque(A, c):
        A.cylindre((8.0, 21.25, c.a[2]), (8.0, 21.25, c.b[2]), 2.25, mat(A, "cadran", "cadran", 8.0, 21.25, 2.25), 48, 0.05)
    P("disque", "porte", (5.75, 19.0, 2.0), (10.25, 23.5, 2.25), disque, faces="north", ajour=True, sans=("bouton",))

    def bouton(A, c):
        A.cylindre((8.0, 21.25, c.a[2] + 0.1), (8.0, 21.25, c.b[2] + 0.1), 1.05, sombre(A), 40, 0.05)
        A.cylindre((8.0, 21.25, c.a[2]), (8.0, 21.25, c.b[2] + 0.1), 0.80, or_(A), 40, 0.22)
    P("bouton", "porte", (6.75, 20.0, 1.75), (9.25, 22.5, 2.0), bouton, faces="north", ajour=True)

    # volant : couronne et quatre branches (tôle ajourée), moyeu
    def volant(A, c):
        import math
        z = (c.a[2] + c.b[2]) / 2
        A.tube([(8 + 3.1 * math.cos(2 * math.pi * k / 48), 12 + 3.1 * math.sin(2 * math.pi * k / 48), z) for k in range(48)], 0.36, or_(A), 14, ferme=True)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            A.cylindre((8 + 0.6 * math.cos(a), 12 + 0.6 * math.sin(a), z), (8 + 3.1 * math.cos(a), 12 + 3.1 * math.sin(a), z), 0.32, or_(A), 14)
    P("volant", "poignee", (4.5, 8.5, 2.0), (11.5, 15.5, 2.25), volant, faces="north south", ajour=True, sans=("moyeu",))

    def moyeu(A, c):
        A.cylindre((8.0, 12.0, c.a[2]), (8.0, 12.0, c.b[2] + 0.1), 0.95, or_(A), 36, 0.14)
        A.tete((8.0, 12.0, c.a[2]), "north", 0.5, sombre(A), 0.2)
    P("moyeu", "poignee", (7.0, 11.0, 1.75), (9.0, 13.0, 2.0), moyeu, faces="north", ajour=True)
    o.reglage = {"degrade": (0.92, 1.05), "accent": 0.45, "gamma": 0.96}
    return o


# =============================================================================================== caisse en métal
def caisse_metal():
    """Commune : caisse à munitions en acier gris, bords roulés, panneaux emboutis, loquet, poignées."""
    o = Objet("caisse_metal", "commune", "1 bloc", "large", 8)
    P = o.P
    GRIS = (0.122, 0.128, 0.133)

    def gris(A, k=0):
        return mat(A, f"gris{k}", "tole_peinte", tuple(v * (1.0, 0.88, 1.12)[k] for v in GRIS), ecaille=(1.0, 1.2, 0.9)[k], rouille=0.5, usure=1.0, rouille_bas=(0.3, 3.2),
                   metal_c=(0.55, 0.55, 0.53), bosses=0.25, sol=(0, 1.5), echelle=24.0, coulures=0.45, rayures=1.0)

    def fer(A):
        return mat(A, "fer", "acier", val=0.40, sat=0.2, rouille=0.35, usure=1.0, grain=0.6)

    def net(A):
        return mat(A, "net", "acier", val=1.0, sat=0.15, rouille=0.1, usure=1.0, usure_c=(0.8, 0.8, 0.78), metal=0.5, rug=0.34, grain=0.4)

    def vis(A):
        return mat(A, "vis", "acier", val=1.0, rouille=0.1, usure=1.0, crasse=0.5, grain=0.4)

    def dedans_m(A):
        return mat(A, "dedans", "tole_peinte", tuple(v * 0.9 for v in GRIS), ecaille=0.7, rouille=0.5, usure=0.8, distance=1.8, echelle=22.0, metal_c=(0.45, 0.45, 0.44))

    def socle(A, c):
        A.boite(c.a, c.b, gris(A, 1), 0.3, 4, "x")
    P("socle", "corps", (0.25, 0, 2.25), (15.75, 0.75, 13.75), socle)

    def paroi(f):
        def faire(A, c):
            (x0, y0, z0), (x1, y1, z1) = c.a, c.b
            m = gris(A, {"north": 0, "south": 0, "west": 2, "east": 1}[f])
            k, s = (2 if f in ("north", "south") else 0), (1 if f in ("north", "west") else -1)
            e = c.a[k] if s > 0 else c.b[k]
            def pave(u0, u1, v0, v1, p0, p1):
                q0, q1 = sorted((e + s * p0, e + s * p1))
                return ((u0, v0, q0), (u1, v1, q1)) if k == 2 else ((q0, v0, u0), (q1, v1, u1))
            u0, u1 = (x0, x1) if k == 2 else (z0, z1)
            ep = c.b[k] - c.a[k]
            A.boite(*pave(u0, u1, y0, y1, 0.22, 0.42), m, 0.05, 1, "y")
            A.boite(*pave(u0, u1, y0, y1, 0.42, ep), dedans_m(A), 0.05, 1, "y")
            for a in ((u0, u1, y0, y0 + 0.9), (u0, u1, y1 - 0.8, y1), (u0, u0 + 1.2, y0 + 0.8, y1 - 0.7), (u1 - 1.2, u1, y0 + 0.8, y1 - 0.7)):     # pourtour embouti
                A.boite(*pave(*a, 0.0, 0.4), m, 0.16, 4, "y")
            if k == 2:
                for u in (4.4, 11.6):                                          # deux nervures verticales
                    A.boite(*pave(u - 0.5, u + 0.5, y0 + 0.8, y1 - 0.7, 0.02, 0.4), m, 0.2, 4, "y")
        return faire
    P("devant", "corps", (0.5, 0.75, 2.5), (15.5, 6.0, 3.25), paroi("north"), ouvert="south up", sans=("levier",))
    P("dos", "corps", (0.5, 0.75, 12.75), (15.5, 6.0, 13.5), paroi("south"), ouvert="north up")
    P("ouest", "corps", (0.5, 0.75, 3.25), (1.25, 6.0, 12.75), paroi("west"), ouvert="east up")
    P("est", "corps", (14.75, 0.75, 3.25), (15.5, 6.0, 12.75), paroi("east"), ouvert="west up")

    def fond(A, c):
        A.boite(c.a, c.b, dedans_m(A), 0, 1, "x")
    P("fond", "corps", (1.25, 0.75, 3.25), (14.75, 1.0, 12.75), fond, faces="up", ouvert="up")

    # poignées de côté
    def bras(A, c):
        A.boite(c.a, c.b, fer(A), 0.16, 3, "z")
    for cote, xa, xb in (("o", 0.0, 0.5), ("e", 15.5, 16.0)):
        P(f"bras_{cote}0", "corps", (xa, 2.25, 5.75), (xb, 4.75, 6.5), bras)
        P(f"bras_{cote}1", "corps", (xa, 2.25, 9.5), (xb, 4.75, 10.25), bras)
        P(f"barre_{cote}", "corps", (xa, 2.25, 6.5), (xb, 3.0, 9.5), bras)

    def gache(A, c):
        A.boite(c.a, c.b, fer(A), 0.12, 3, "x")
        for x in (c.a[0] + 0.45, c.b[0] - 0.45):
            A.tete((x, c.a[1] + 0.45, c.a[2]), "north", 0.24, vis(A), 0.15)
    P("gache", "corps", (6.25, 2.0, 2.25), (9.75, 4.5, 2.5), gache, sans=("levier",))

    def charniere(A, c):
        A.boite(c.a, c.b, fer(A), 0.16, 3, "x")
        for k in range(1, 6):
            x = c.a[0] + (c.b[0] - c.a[0]) * k / 6
            A.boite((x - 0.05, c.a[1] - 0.02, c.a[2]), (x + 0.05, c.b[1] + 0.02, c.b[2] + 0.02), mat(A, "noir", "uni", (0.004, 0.004, 0.004), 1.0, crasse=0), 0)
    P("charniere", "corps", (2.5, 5.0, 13.5), (13.5, 6.0, 14.0), charniere, ouvert="up")

    # ------------------------------------------------------------------------------------------- couvercle
    o.m.os_mobile("couvercle", (8.0, 6.0, 14.0), "x", [(0, 0), (1, 45)])

    def bord(fil):
        """Bord roulé du couvercle."""
        def faire(A, c):
            A.boite(c.a, c.b, gris(A, 2), 0.3, 4, fil)
        return faire
    P("c_bord_n", "couvercle", (0.0, 6.0, 2.0), (16.0, 6.75, 3.0), bord("x"), ouvert="down south", gain={"down": 1.3})
    P("c_bord_s", "couvercle", (0.0, 6.0, 13.0), (16.0, 6.75, 14.0), bord("x"), ouvert="down north", gain={"down": 1.3})
    P("c_bord_o", "couvercle", (0.0, 6.0, 3.0), (1.0, 6.75, 13.0), bord("z"), ouvert="down east", gain={"down": 1.3})
    P("c_bord_e", "couvercle", (15.0, 6.0, 3.0), (16.0, 6.75, 13.0), bord("z"), ouvert="down west", gain={"down": 1.3})

    def dessus(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        m = gris(A, 0)
        A.boite((x0, y0 + 0.2, z0), (x1, y1 - 0.26, z1), m, 0.2, 3, "x")
        A.boite((x0, y0, z0), (x1, y0 + 0.2, z1), dedans_m(A), 0, 1, "x")
        for a, b in (((x0, z0), (x1, z0 + 1.6)), ((x0, z1 - 1.6), (x1, z1)), ((x0, z0 + 1.5), (x0 + 1.6, z1 - 1.5)), ((x1 - 1.6, z0 + 1.5), (x1, z1 - 1.5))):
            A.boite((a[0], y1 - 0.6, a[1]), (b[0], y1, b[1]), m, 0.24, 4, "x")            # pourtour, le milieu est embouti en creux
        for x in (2.9, 13.1):
            A.boite((x - 0.45, y1 - 0.5, z0 + 1.5), (x + 0.45, y1 - 0.04, z1 - 1.5), m, 0.2, 4, "z")
    P("c_dessus", "couvercle", (0.25, 6.75, 2.25), (15.75, 8.25, 13.75), dessus, ouvert="down", gain={"down": 1.35})

    def patte(A, c):
        A.boite(c.a, c.b, fer(A), 0.18, 3, "z")
    P("c_patte_0", "couvercle", (4.0, 8.25, 7.0), (5.0, 9.0, 9.0), patte)
    P("c_patte_1", "couvercle", (11.0, 8.25, 7.0), (12.0, 9.0, 9.0), patte)

    def anse(A, c):
        A.boite(c.a, c.b, net(A), 0.2, 4, "x")
    P("c_anse", "couvercle", (5.0, 8.5, 7.5), (11.0, 9.0, 8.5), anse)

    def levier(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite(c.a, c.b, net(A), 0.12, 3, "y")
        A.boite((x0 + 0.5, y0 + 1.2, z0 - 0.02), (x1 - 0.5, y1 - 0.9, z0 + 0.1), fer(A), 0.08, 2, "y")
        for x in (x0 + 0.4, x1 - 0.4):
            A.tete((x, y1 - 0.45, z0), "north", 0.22, vis(A), 0.12)
    P("levier", "couvercle", (6.75, 3.0, 1.75), (9.25, 7.5, 2.0), levier, ouvert="south", gain={"south": 1.2})
    o.reglage = {"degrade": (0.92, 1.04), "accent": 0.5}
    return o


OBJETS = {"malle_chantier": malle_chantier, "coeur_clan": coeur_clan, "claim_block": claim_block, "casier_metallique": casier_metallique,
          "caisse_armes": caisse_armes, "coffre_fort": coffre_fort, "caisse_metal": caisse_metal}


def faire(nom):
    return OBJETS[nom]()
