"""La caravane : 18 sur 6, dedans 5,5 de large, terrasse de bois couverte devant la porte. Face au sud (z = 6)."""
import math

import meubles as M
from batir import BOIS, BOIS_FONCE, MIEL, NOIR, applique, facade, fenetre, porte
from forme import LAMPE

L, W, SOL, MUR, E = 18.0, 6.0, .7, 3.25, .22
COQUE, FILET1, FILET2, CADRE = "#f6f1e2", "#3f7f86", "#e0aa48", "#3f4b50"
CREME, NOYER, TAPIS, RIDEAU = "#f6ead0", "#c08a5c", "#2f5f80", "#d8a23e"
PLAF = 3.55


def arche(z0, z1, y0, y1, r, n=4, bombe=0.0):
    """Du haut du mur sud au haut du mur nord, angles ronds."""
    P = [(z1 - r + r * math.cos(a), y1 - (y1 - y0) + (y1 - y0) * math.sin(a)) for a in (math.pi / 2 * i / n for i in range(n + 1))]
    return P + [((z0 + z1) / 2, y1 + bombe)] * (bombe > 0) + [(z0 + z1 - z, y) for z, y in P[::-1]]


def coque(m):
    f = dict(tex="tole_onde", t=COQUE, e=E, socle=False, sol=SOL, plafond=3.02)
    sud = [(1.3, 1.65, 3.5, 2.78), (6.3, 1.65, 8.3, 2.78), (9.6, SOL + .02, 10.85, 3.02), (12.9, 1.65, 15.7, 2.78)]
    nord = [(2.4, 1.75, 4.4, 2.9), (8.2, 1.75, 10.0, 2.9), (13.8, 1.65, 16.2, 2.78)]
    bout = [(1.7, 1.55, 4.3, 2.78)]
    kw = dict(t=CADRE, l=.11)
    with m.en((0, 0, W)):
        facade(m, L, SOL, MUR, sud, dedans=[(E, L - E, "mur_creme", CREME)], **f)
        fenetre(m, *sud[0], E, rideau=RIDEAU, **kw)
        fenetre(m, *sud[1], E, rideau=RIDEAU, **kw)
        fenetre(m, *sud[3], E, montants=2, rideau=RIDEAU, **kw)
        porte(m, *sud[2], E, "porte_blanche", "#3f7a80", z=-.08, l=.13)
        applique(m, 9.1, 2.45)
        filets(m, ((0, 9.47), (10.98, L)))
    with m.en((L, 0, 0), y=180):
        facade(m, L, SOL, MUR, nord, dedans=[(E, L - E, "lambris_bois", NOYER)], **f)
        for a in nord:
            fenetre(m, *a, E, rideau=RIDEAU if a[0] > 13 else None, **kw)
        filets(m, ((0, L),))
    with m.en((L, 0, W), y=90):
        facade(m, W, SOL, MUR, bout, dedans=[(E, W - E, "lambris_bois", NOYER)], **f)
        fenetre(m, *bout[0], E, rideau=None, **kw)
        filets(m, ((0, W),))
    with m.en((0, 0, 0), y=-90):
        facade(m, W, SOL, MUR, bout, dedans=[(E, W - E, "mur_creme", CREME)], **f)
        fenetre(m, *bout[0], E, montants=1, rideau="#f1e6cf", **kw)
        filets(m, ((0, W),))
    A = arche(0, W, MUR, 3.85, .8, 5, .10)
    m.courbe(A, -.04, L + .04, "peint", "#ece6d6")                        # toit arrondi
    for x, sens in ((0, 1), (L, -1)):
        P = [(x, y, z) for z, y in A]
        m.plaque(P if sens > 0 else P[::-1], "peint", "#ece6d6")
    for x in (-.02, 4.5, 9, 13.5, L + .02):                           # cerclages
        for (z0, y0), (z1, y1) in zip(A[:-1], A[1:]):
            d = .045
            m.nappe((x - d, y1 + .02, z1), (x - d, y0 + .02, z0), (x + d, y0 + .02, z0), (x + d, y1 + .02, z1), "peint", t="#ffffff")
    for z in (0, W):                                                     # gouttière et angles ronds
        m.boite((-.06, MUR - .06, z - (.05 if z == 0 else -.0)), (L + .06, MUR + .03, z + (.05 if z else 0)), "peint", "#ffffff", .018, "hb" + ("s" if z else "n"))
    for x, z, a in ((L, W, 0), (L, 0, 90), (0, 0, 180), (0, W, 270)):
        with m.en((x - math.copysign(.10, x - 1), 0, z - math.copysign(.10, z - 1))):
            m.tour([(.16, SOL - .02), (.16, MUR + .02)], 4, "peint", "#ffffff", arc=(a - 8, a + 98))
    # dessous : longeron, jupe de planches, roues, attelage
    m.boite((-.03, SOL - .16, -.03), (L + .03, SOL + .03, W + .03), "peint", "#8d9296", .02, "nseo")
    for z, k in ((W - .10, "s"), (.10, "n")):
        m.boite((.1, -.05, z - .02), (L - .1, SOL - .16, z + .02), "planches", "#a97a50", 0, k)
    for x, k in ((.12, "o"), (L - .12, "e")):
        m.boite((x - .02, -.05, .1), (x + .02, SOL - .16, W - .1), "planches", "#a97a50", 0, k)
    for xr in (3.1, 4.25):
        with m.en((xr, .42, W + .02), x=90):
            m.tour([(.43, -.10), (.46, -.04), (.46, .10), (.40, .15), (.26, .15)], 16, "peint", "#3a3d40")
            m.tour([(.26, .15), (.24, .10), (.08, .12), (0, .14)], 16, "peint", "#e9e6dc")
    m.boite((2.5, .90, W), (4.85, .98, W + .22), "peint", "#ffffff", .02)
    for z in (1.6, 4.4):
        m.poutre((.1, .45, z), (-1.9, .45, 3), .12, .14, "peint", "#4d545a", .016)
    m.boite((-2.25, .40, 2.88), (-1.85, .58, 3.12), "peint", "#4d545a", .02)
    m.boite((-1.75, -.05, 2.93), (-1.61, .40, 3.07), "peint", "#4d545a")
    for z in (2.55, 3.4):                                                # bouteilles de gaz
        with m.en((-.75, .48, z)):
            m.tour([(.24, 0), (.26, .05), (.26, .62), (.20, .74), (.07, .80), (.07, .90), (0, .91)], 12, "peint", "#5f8fb0" if z < 3 else "#a8433c")
    # toit : panneaux solaires, climatisation, parabole
    for i in range(3):
        with m.en((11.9 + i * 1.72, 4.20, 2.1), x=14):
            m.boite((-.80, -.03, -.95), (.80, .03, .95), "peint", "#dfe2e3", 0, "nseohb", sur={"h": ("solaire", "#ffffff", 1, .5)})
        for s in (-.6, .6):
            m.boite((11.9 + i * 1.72 + s - .03, 3.9, 1.2), (11.9 + i * 1.72 + s + .03, 4.42, 1.27), "peint", "#8b9095")
    m.boite((6.2, 3.93, 2.4), (7.8, 4.42, 3.7), "peint", "#f4f1e8", .07, "nseoh")
    for i in range(6):
        m.boite((6.45 + i * .2, 4.02, 3.70), (6.55 + i * .2, 4.32, 3.712), "peint", "#8b9095", 0, "s")
    with m.en((2.2, 3.9, 2.0)):
        m.tour([(.035, 0), (.035, .75)], 6, "peint", "#8b9095")
        with m.en((0, .80, .05), y=25), m.en((0, 0, 0), x=58):
            m.tour([(0, -.02), (.28, .03), (.48, .14)], 14, "peint", "#f4f1e8")
            m.tour([(.48, .14), (.28, .05), (0, .0)], 14, "peint", "#e5e1d6")
            m.poutre((0, .0, .1), (0, .42, .0), .03, .03, "peint", "#4d545a", haut=(0, 0, 1))


def filets(m, morceaux):
    """Deux filets de couleur au bas de la coque."""
    for a, b in morceaux:
        for y0, y1, c in ((.98, 1.20, FILET1), (1.25, 1.33, FILET2)):
            m.nappe((a, y1, .012), (a, y0, .012), (b, y0, .012), (b, y1, .012), "peint", t=c)


def terrasse(m):
    """Plancher de bois sur lisse, poteaux, garde-corps croisés, toit de bardeaux à une pente, marches, fauteuil, guirlande."""
    x0, x1, z0, z1 = 5.7, 12.9, W + .06, W + 3.6
    m.boite((x0, .55, z0), (x1, SOL, z1), "planches", "#d3a473", 0, "h", couche="h")
    m.boite((x0 - .04, .38, z0), (x1 + .04, .56, z1 + .04), "bois", "#a66f41", .02, "seo")
    m.boite((x0 - .06, .55, z0), (x1 + .06, SOL + .012, z1 + .06), "bois", BOIS, .016, "seo")
    for x in (x0 + .1, x1 - .1):
        m.boite((x - .09, -.05, z1 - .16), (x + .09, .40, z1 + .0), "bois", "#8a5c3a", 0, "seo")
    PX = (x0 + .12, 9.1, 11.35, x1 - .12)
    h = 3.15
    for x in PX:
        m.boite((x - .10, SOL, z1 - .22), (x + .10, h, z1 - .02), "bois", MIEL, .022, "nseo")
        for s in (-1, 1):                                                # liens obliques
            if x0 < x + s * .5 < x1:
                m.poutre((x, h - .55, z1 - .12), (x + s * .5, h - .02, z1 - .12), .09, .09, "bois", MIEL, 0, "nseo", haut=(0, 0, 1))
    m.boite((x0 - .15, h, z1 - .24), (x1 + .15, h + .24, z1), "bois", MIEL, .025)
    yb, yh, za, zb = h + .24, 3.95, W - .25, z1 + .45                    # toit à une pente
    k = (yh - yb) / (z1 - .12 - za)
    yd = yh - k * (zb - za)
    m.nappe((x0 - .4, yh + .10, za), (x0 - .4, yd + .10, zb), (x1 + .4, yd + .10, zb), (x1 + .4, yh + .10, za), "bardeaux")
    m.nappe((x0 - .4, yd, zb), (x0 - .4, yh, za), (x1 + .4, yh, za), (x1 + .4, yd, zb), "planches", t="#d8ab7c", tourne=True)
    m.boite((x0 - .45, yd - .09, zb - .02), (x1 + .45, yd + .12, zb + .05), "peint", "#ffffff", .02, "nseohb")
    for x in (x0 - .42, x1 + .42):
        m.poutre((x, yh + .01, za), (x, yd + .01, zb), .07, .24, "peint", "#ffffff", .018)
    n = 7
    for i in range(n):
        x = x0 + .1 + (x1 - x0 - .2) * i / (n - 1)
        m.poutre((x, yh - .07, za + .3), (x, yd - .07, zb - .05), .09, .13, "bois", MIEL, 0, "eob")
    # garde-corps : main courante, lisse, croix
    def travee(p, q):
        d = math.dist(p, q)
        a = math.degrees(math.atan2(-(q[1] - p[1]), q[0] - p[0]))
        with m.en((p[0], SOL, p[1]), y=a):
            m.boite((0, .96, -.07), (d, 1.04, .07), "bois", MIEL, .02)
            m.boite((0, .12, -.04), (d, .20, .04), "bois", MIEL, 0, "nshb")
            k = max(1, round(d / 1.3))
            for i in range(k):
                a0, a1 = d * i / k + .05, d * (i + 1) / k - .05
                m.poutre((a0, .20, .012), (a1, .96, .012), .06, .035, "bois", "#c08a58", 0, "nshb", haut=(0, 0, 1))
                m.poutre((a0, .96, -.012), (a1, .20, -.012), .06, .035, "bois", "#c08a58", 0, "nshb", haut=(0, 0, 1))
                if i:
                    m.boite((d * i / k - .05, 0, -.05), (d * i / k + .05, .96, .05), "bois", MIEL, 0, "nseo")
    zz = z1 - .12
    travee((PX[0], zz), (PX[1], zz)), travee((PX[2], zz), (PX[3], zz))
    travee((PX[0], z0 + .1), (PX[0], zz)), travee((PX[3], z0 + .1), (PX[3], zz))
    for i in range(3):
        y = .70 - .2 * (i + 1)
        m.boite((9.25, y - .07, z1 + .30 * i), (11.25, y, z1 + .30 * i + .36), "planches", "#d3a473", .018, "nseohb")
        for x in (9.3, 11.1):
            m.boite((x, -.05, z1 + .30 * i), (x + .10, y - .07, z1 + .30 * i + .30), "bois", "#a66f41", 0, "seo")
    # guirlande d'ampoules
    P = []
    for a, b in zip(PX[:-1], PX[1:]):
        for i in range(6):
            t = i / 6
            P.append((a + (b - a) * t, h - .06 - 1.0 * t * (1 - t)))
    P.append((PX[-1], h - .06))
    for i, (p, q) in enumerate(zip(P[:-1], P[1:])):
        m.poutre((*p, z1 + .03), (*q, z1 + .03), .018, .018, "peint", NOIR, 0, "sh")
        if i % 2:
            with m.en((p[0], p[1] - .13, z1 + .03)), m.avec(genre=LAMPE):
                m.tour([(0, 0), (.055, .06), (.02, .13)], 5, "peint", "#ffe7b0")
    with m.en((12.0, SOL, W + .25), y=-8):
        M.canape(m, 1.45, "#a8433c", 1.05)
        M.coussin(m, 0, .56, .55, "#f1e6cf")
    with m.en((8.75, SOL, W + .55)):
        for x in (-.2, .2):
            for z in (-.2, .2):
                m.boite((x - .03, 0, z - .03), (x + .03, .5, z + .03), "bois", BOIS, 0, "nseo")
        m.boite((-.28, .5, -.28), (.28, .56, .28), "bois", MIEL, .018)
        with m.en((.05, .56, 0)):
            m.tour([(.05, 0), (.055, .11), (.045, .11), (.04, .03)], 8, "peint", "#4f86a8")
    M.pot(m, 6.1, SOL, W + .5, .28, .55, "#f2efe8")
    M.plante(m, 6.1, SOL + .48, W + .5, .9, "#8fbf6a", 8, 10)
    with m.en((10.22, SOL + .012, W + .62)):
        M.tapis(m, 1.5, .8, "#7d8f6a")


def dedans(m):
    """Une longue pièce : cuisine et atelier à l'est, séjour au milieu, coin nuit derrière un rideau à l'ouest."""
    a, b, z0, z1 = E, L - E, E, W - E
    with m.avec(groupe="dedans"):
        m.nappe((a, SOL, z0), (a, SOL, z1), (b, SOL, z1), (b, SOL, z0), "parquet")
        A = arche(z0, z1, 3.02, PLAF, .75, 6)
        m.courbe(A, a, b, "peint", "#fffaf0", -1)
        for x, sens in ((a, -1), (b, 1)):
            P = [(x, y, z) for z, y in A]
            m.plaque(P if sens > 0 else P[::-1], "peint", "#fffaf0")
        for x in (4.9, 8.2, 11.5, 14.8):                                 # arceaux de bois
            for (za, ya), (zb, yb) in zip(A[:-1], A[1:]):
                d = .07
                m.nappe((x - d, ya - .03, za), (x - d, yb - .03, zb), (x + d, yb - .03, zb), (x + d, ya - .03, za), "bois", t=MIEL)
        nuit(m), milieu(m), cuisine(m)


def nuit(m):
    with m.en((1.35, SOL, 3.0), y=90):                                   # lit, tête à l'ouest
        M.lit(m, 2.0, 2.5)
    # rideau de séparation, ouvert au milieu
    x = 4.55
    m.boite((x - .02, 2.92, E), (x + .02, 2.97, W - E), "peint", NOIR)
    for za, zb in ((E + .02, 1.75), (4.15, W - E - .02)):
        n = 13
        P = [(x + (.10 if i % 2 else -.02), za + (zb - za) * i / n) for i in range(n + 1)]
        for i, (p, q) in enumerate(zip(P[:-1], P[1:])):
            m.nappe((p[0], 2.94, p[1]), (p[0], SOL + .03, p[1]), (q[0], SOL + .03, q[1]), (q[0], 2.94, q[1]), "tissu", i * .1, 0, t="#a34a3e", dos=True)


def milieu(m):
    with m.en((8.0, SOL, 3.0)):
        M.tapis(m, 4.6, 2.9, TAPIS, "#e9dcb4")
    with m.en((7.3, SOL, E + .02)):
        M.canape(m, 2.9, "#5b8a62")
        M.coussin(m, -.85, .58, .62, "#e0ab46", 16)
        M.coussin(m, .9, .58, .62, "#f1e6cf", -14)
    with m.en((7.3, SOL + .035, 2.35)):
        M.table_basse(m, 1.4, .75)
        m.boite((-.35, .48, -.14), (.02, .52, .14), "peint", "#a8433c")
        with m.en((.35, .48, .05)):
            m.tour([(.055, 0), (.06, .12), (.05, .12), (.045, .03)], 8, "peint", "#4f86a8")
    with m.en((10.35, SOL, E + .02)):
        Y = M.etagere(m, 1.7, 2.1)
        for xx, l, k, h, t in ((-.42, .70, 0, .34, "#4f86a8"), (.38, .68, 0, .34, "#d8a23e"), (-.30, .90, 1, .34, "#8aa864"), (.50, .44, 1, .30, "#c0563f"), (.42, .56, 2, .32, "#e9e2d2")):
            M.boite_rangee(m, xx, Y[k], l, h, .44, t)
        m.boite((-.70, Y[2], .12), (.06, Y[2] + .34, .40), "bois", MIEL, 0, "seoh", sur={"s": ("livres", "#ffffff", 1, .375)})
        M.boite_rangee(m, -.1, Y[3], .9, .28, .42, "#4f86a8")
    with m.en((7.35, SOL, W - E - .02), y=180):                          # bureau sous la fenêtre du sud
        M.bureau(m)
    with m.en((12.35, SOL, W - E - .03), y=180):
        M.caisse(m, 1.5)
    with m.en((11.55, 0, W - E), y=180):
        M.boitier(m, 0, 1.85)
    M.place_vide(m, 11.7, 1.9, 13.3, 3.5, SOL + .012)
    for x in (6.4, 11.4, 15.9):
        with m.en((x, 0, 3.0)):
            M.plafonnier(m, PLAF, .30)
    with m.en((8.9, SOL, 5.2)):
        M.pot(m, 0, 0, 0, .26, .5, "#f4f1ea")
        M.plante(m, 0, .44, 0, 1.0, "#8cc06a", 9, 10, .26)


def cuisine(m):
    with m.en((14.95, SOL, E + .01)):                                    # au nord
        M.meuble_bas(m, 2.4, 3, "#a9c4a6", tiroirs=(1,), p=.62, cotes="o")
        with m.en((-.2, 0, 0)):
            M.evier(m)
    with m.en((16.62, SOL, E + .01)):
        M.cuisiniere(m, .92, p=.64)
    with m.en((L - E - .01, SOL, 2.9), y=-90):                           # au bout, sous la fenêtre de l'est
        M.meuble_bas(m, 2.9, 3, "#a9c4a6", p=.62, cotes="")
        with m.en((.5, .92, .3)):
            m.tour([(.10, 0), (.12, .02), (.25, .14), (.23, .14), (.11, .04)], 12, "peint", "#f0ece2")
            m.disque(.2, .09, 8, "peint", "#c9bfae")
            for x, z, c in ((-.08, .02, "#d5503c"), (.07, .07, "#e8b23a"), (.03, -.09, "#7fae4a")):
                with m.en((x, .09, z)):
                    m.tour([(0, 0), (.07, .03), (.08, .08), (.05, .14), (0, .15)], 8, "peint", c)
    with m.en((L - E - .42, SOL, W - E - .01), y=180):
        M.frigo(m, .85, 1.95, .75)
    with m.en((14.3, SOL, 5.28)):                                         # table et tabourets devant la grande fenêtre
        m.boite((-.95, .72, -.42), (.95, .80, .42), "bois", MIEL, .025)
        for x in (-.82, .82):
            for z in (-.31, .31):
                m.boite((x - .045, 0, z - .045), (x + .045, .72, z + .045), "bois", BOIS_FONCE, 0, "nseo")
        for x, z in ((-.45, -.72), (.45, -.72)):
            with m.en((x, 0, z)):
                M.tabouret(m, h=.5)


LAMPES = [(x, 3.05, 3.0, 2.7, 2.4, 1.9, .20, 1) for x in (6.4, 11.4, 15.9)] + [(1.5, 2.6, 3.0, 1.3, 1.1, .8, .2, 1)]


def tout(m):
    coque(m), terrasse(m), dedans(m)
