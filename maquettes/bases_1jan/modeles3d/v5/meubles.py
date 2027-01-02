"""Mobilier des bases : peu de pièces, grosses, arrondies d'un biseau. Repère de chaque meuble : dos au mur (z = 0), devant vers z positif, centré en x, posé à y = 0."""
import math

from batir import ACIER, BLANC, BOIS, BOIS_FONCE, MIEL, NOIR
from forme import DECOUPE, LAMPE


def canape(m, L=2.9, t="#3f7ea6", p=1.15):
    a = L / 2
    for x in (-a + .14, a - .14):
        for z in (.14, p - .14):
            m.boite((x - .05, 0, z - .05), (x + .05, .14, z + .05), "bois", BOIS_FONCE, .01, "nseo")
    m.boite((-a + .05, .13, .06), (a - .05, .36, p - .05), "tissu", t, .04, "nseohb")
    m.boite((-a + .05, .13, .04), (a - .05, .98, .34), "tissu", t, .07)
    for s in (-1, 1):
        x0, x1 = sorted((s * a, s * (a - .32)))
        m.boite((x0, .13, .04), (x1, .74, p), "tissu", t, .08)
    n, w = 2 if L > 2.2 else 1, L - .64
    for i in range(n):
        x0, x1 = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n
        m.boite((x0 + .01, .34, .30), (x1 - .01, .58, p + .02), "tissu", t, .07)
        with m.en((0, .56, .34), x=-12):
            m.boite((x0 + .02, 0, .0), (x1 - .02, .56, .24), "tissu", t, .09)


def coussin(m, x, y, z, t, a=0, s=.48):
    with m.en((x, y, z), y=a, x=-22):
        m.boite((-s / 2, 0, -.08), (s / 2, s, .08), "tissu", t, .075)


def table_basse(m, L=1.5, p=.8, t=MIEL):
    a, b = L / 2, p / 2
    m.boite((-a, .38, -b), (a, .48, b), "bois", t, .025)
    m.boite((-a + .08, .13, -b + .08), (a - .08, .18, b - .08), "bois", t, .01)
    for x in (-a + .09, a - .09):
        for z in (-b + .09, b - .09):
            m.boite((x - .05, 0, z - .05), (x + .05, .38, z + .05), "bois", t, .015, "nseo")


def tapis(m, L, p, t, bord=None):
    m.boite((-L / 2, 0, -p / 2), (L / 2, .035, p / 2), "tapis", t, .012, "nseoh")
    if bord:
        for a, b in (((-L / 2 + .18, -p / 2 + .18), (L / 2 - .18, -p / 2 + .26)), ((-L / 2 + .18, p / 2 - .26), (L / 2 - .18, p / 2 - .18)), ((-L / 2 + .18, -p / 2 + .26), (-L / 2 + .26, p / 2 - .26)), ((L / 2 - .26, -p / 2 + .26), (L / 2 - .18, p / 2 - .26))):
            m.nappe((a[0], .037, a[1]), (a[0], .037, b[1]), (b[0], .037, b[1]), (b[0], .037, a[1]), "tapis", t=bord)


def meuble_bas(m, L, n, t, h=.92, p=.66, plan=MIEL, tiroirs=(), vide=(), dessus=True, debord=.04, cotes="eo"):
    """Rangée de meubles bas : n façades moulurées, poignées, socle sombre, plan de bois épais."""
    w = L / n
    m.boite((-L / 2 + .02, 0, 0), (L / 2 - .02, .11, p - .08), "peint", "#4a443e", 0, "s" + cotes)
    m.boite((-L / 2, .11, 0), (L / 2, h - .07, p - .02), "peint", t, 0, "sb" + cotes)
    for i in range(n):
        x0, x1 = -L / 2 + i * w, -L / 2 + (i + 1) * w
        if i in vide:
            continue
        D = [(.12, h - .08)] if i not in tiroirs else [(.12, .36), (.37, .60), (.61, h - .08)]
        for a, b in D:
            m.boite((x0 + .012, a, p - .02), (x1 - .012, b, p + .005), "peint", t, .01, "seohb", sur={"s": ("facade_meuble", t, 1, 1)})
            if i in tiroirs:
                m.boite((x0 + w / 2 - .11, (a + b) / 2 - .015, p + .005), (x0 + w / 2 + .11, (a + b) / 2 + .015, p + .045), "peint", NOIR, .01, "seohb")
            else:
                x = x1 - .10 if i % 2 == 0 else x0 + .10
                m.boite((x - .015, b - .30, p + .005), (x + .015, b - .10, p + .045), "peint", NOIR, .01, "seohb")
    if dessus:
        m.boite((-L / 2 - (debord if "o" in cotes else 0), h - .07, 0), (L / 2 + (debord if "e" in cotes else 0), h, p + .05), "bois", plan, .018, "nsbh" + cotes)


def evier(m, h=.92):
    m.boite((-.36, h, .14), (.36, h + .015, .56), "peint", "#e7e9ea", .008, "nseoh")
    m.nappe((-.30, h + .017, .19), (-.30, h + .017, .51), (.30, h + .017, .51), (.30, h + .017, .19), "peint", t="#8f979c")
    with m.en((0, h + .01, .11)):
        m.tour([(.035, 0), (.035, .05), (.018, .06), (.018, .32)], 6, "peint", ACIER)
        for a, b in (((0, .31, 0), (0, .38, .08)), ((0, .38, .07), (0, .38, .18)), ((0, .39, .17), (0, .29, .20))):
            m.poutre(a, b, .034, .034, "peint", ACIER, .008)
        for s in (-.13, .13):
            m.boite((s - .03, .0, -.03), (s + .03, .07, .03), "peint", ACIER, .012)


def meuble_haut(m, L, n, t, y=1.95, h=.95, p=.40):
    w = L / n
    m.boite((-L / 2, y, 0), (L / 2, y + h, p - .02), "peint", t, 0, "seob")
    for i in range(n):
        m.boite((-L / 2 + i * w + .01, y + .01, p - .02), (-L / 2 + (i + 1) * w - .01, y + h - .01, p + .005), "peint", t, .01, "seohb", sur={"s": ("facade_meuble", t, 1, 1)})
        x = -L / 2 + (i + 1) * w - .09 if i % 2 == 0 else -L / 2 + i * w + .09
        m.boite((x - .015, y + .08, p + .005), (x + .015, y + .26, p + .045), "peint", NOIR, .01, "seohb")
    m.boite((-L / 2 - .05, y + h, 0), (L / 2 + .05, y + h + .09, p + .06), "peint", BLANC, .02, "seohb")


def cuisiniere(m, l=.95, h=.92, p=.68):
    m.boite((-l / 2, 0, 0), (l / 2, h, p), "peint", "#dfe2e3", .015, "seoh", sur={"s": ("four", "#ffffff", 1, 1), "h": ("plaques", "#ffffff", 1, 1)})
    m.boite((-l / 2 + .10, .69, p), (l / 2 - .10, .73, p + .06), "peint", ACIER, .012)


def hotte(m, l=1.0, y=2.05, haut=4.0):
    a = l / 2
    m.boite((-a, y, 0), (a, y + .12, .58), "peint", "#e9e7e0", .015, "seohb")
    P = [(-a, 0), (-a, .58), (a, .58), (a, 0)]
    Q = [(-.20, 0), (-.20, .32), (.20, .32), (.20, 0)]
    for i in range(3):
        p0, p1, q0, q1 = P[i], P[i + 1], Q[i], Q[i + 1]
        m.nappe((q0[0], y + .55, q0[1]), (p0[0], y + .12, p0[1]), (p1[0], y + .12, p1[1]), (q1[0], y + .55, q1[1]), "peint", t="#e9e7e0")
    m.boite((-.20, y + .55, 0), (.20, haut, .32), "peint", "#e9e7e0", .012, "seo")


def frigo(m, l=1.0, h=2.05, p=.80, t="#e9efe9"):
    m.boite((-l / 2, .04, 0), (l / 2, h, p), "peint", t, .05, "seohb", sur={"s": ("frigo", t, 1, 2)})
    for a, b in ((1.50, 1.90), (.95, 1.30)):
        m.boite((-l / 2 + .09, a, p), (-l / 2 + .14, b, p + .07), "peint", ACIER, .015)


def tabouret(m, t=MIEL, h=.70):
    with m.en((0, h, 0)):
        m.tour([(.17, 0), (.20, .02), (.20, .07), (.18, .09)], 10, "bois", t, (True, True))
    for s in (-1, 1):
        for z in (-1, 1):
            m.poutre((s * .18, 0, z * .18), (s * .10, h, z * .10), .05, .05, "peint", NOIR, 0, "nseo", haut=(0, 0, 1))
    for y in (.24,):
        for a, b in (((-.16, -.16), (.16, -.16)), ((-.16, .16), (.16, .16)), ((-.16, -.16), (-.16, .16)), ((.16, -.16), (.16, .16))):
            m.poutre((a[0], y, a[1]), (b[0], y, b[1]), .03, .03, "peint", NOIR, 0, "nseohb")


def caisse(m, L=1.7, h=.95, p=.95, t=MIEL):
    """Coffre de rangement : planches franches, montants et ferrures, couvercle épais."""
    a = L / 2
    m.boite((-a + .05, .08, .05), (a - .05, h - .18, p - .05), "planches", t, 0, "nseo")
    for s in (-1, 1):
        for z in (0, p - .12):
            x0, x1 = sorted((s * a, s * (a - .14)))
            m.boite((x0, 0, z), (x1, h - .17, z + .12), "bois", "#a66f41", .018)
        x = s * a * .42
        m.boite((x - .06, .08, p - .05), (x + .06, h - .18, p - .015), "peint", NOIR, .01, "seohb")
        m.boite((x - .06, h - .17, p), (x + .06, h + .012, p + .035), "peint", NOIR, .01, "seohb")
        m.boite((x - .06, h, .05), (x + .06, h + .015, p + .035), "peint", NOIR, .006, "nseoh")
        with m.en((s * (a - .04), .48, p / 2)):
            m.boite((-.07, -.05, -.16), (.07, .05, .16), "peint", NOIR, .02)
    m.boite((-a + .14, .02, p - .10), (a - .14, .16, p), "bois", "#a66f41", .015)
    m.boite((-a - .02, h - .17, -.01), (a + .02, h, p + .02), "planches", t, .03)
    m.boite((-.13, h - .32, p - .03), (.13, h - .06, p + .055), "peint", "#d8a53c", .02)
    m.boite((-.03, h - .25, p + .055), (.03, h - .17, p + .062), "peint", NOIR, 0, "s")


def etagere(m, L=1.9, h=2.3, p=.6, n=4):
    """Étagère de stockage : montants noirs, tablettes de bois épaisses, caisses et bidons rangés."""
    a = L / 2
    for x in (-a + .04, a - .04):
        for z in (.05, p - .04):
            m.boite((x - .04, 0, z - .04), (x + .04, h, z + .04), "peint", NOIR, .01, "nseoh")
    Y = [.16 + (h - .34) * i / (n - 1) for i in range(n)]
    for y in Y:
        m.boite((-a + .02, y, .02), (a - .02, y + .07, p - .01), "bois", MIEL, .012)
    m.poutre((-a + .04, .2, .03), (a - .04, h - .2, .03), .04, .02, "peint", NOIR, 0, "ns", haut=(0, 0, 1))
    return [y + .07 for y in Y]


def boite_rangee(m, x, y, l, h, p, t, z=.06, tex="peint", poignee=True):
    m.boite((x - l / 2, y, z), (x + l / 2, y + h - .06, z + p), tex, t, .02, "seoh")
    m.boite((x - l / 2 - .02, y + h - .08, z - .01), (x + l / 2 + .02, y + h, z + p + .02), tex, t, .02)
    if poignee:
        m.boite((x - .09, y + h * .50, z + p), (x + .09, y + h * .50 + .04, z + p + .035), "peint", NOIR, .01, "seohb")


def pot(m, x, y, z, r, h, t):
    with m.en((x, y, z)):
        m.tour([(r * .72, 0), (r, h * .86), (r * 1.10, h), (r * .92, h), (r * .88, h * .9)], 10, "peint", t)
        m.disque(r * .9, h * .9, 10, "terre")


def plante(m, x, y, z, s=1.0, t="#5f9a4c", graine=0, n=9, large=.24):
    """Grandes feuilles arquées, en trois morceaux chacune."""
    import random
    g = random.Random(graine)
    for i in range(n):
        a = 360 * i / n + g.uniform(-14, 14)
        L, ouv = s * g.uniform(.75, 1.05), g.uniform(18, 62)
        with m.en((x, y, z), y=a):
            feuille(m, L, large * s, ouv, 34, t)


def feuille(m, L, l, ouverture, courbe, t, n=3, tex="agave"):
    """Feuille plantée à l'origine, qui part vers z en s'ouvrant ; pliée en gouttière."""
    p, a = [(0.0, 0.0)], math.radians(ouverture)
    for i in range(n):
        p.append((p[-1][0] + L / n * math.sin(a), p[-1][1] + L / n * math.cos(a)))
        a += math.radians(courbe / n)
    w = [l * .34, l * .5, l * .46, l * .28, 0][:n + 1] if n == 4 else [l * .5 * (1 - (i / n) ** 2) for i in range(n + 1)]
    for i in range(n):
        (z0, y0), (z1, y1) = p[i], p[i + 1]
        for s in (-1, 1):
            e = l * .22
            A, B, C, D = (s * w[i + 1], y1 + e * w[i + 1] / l * 2, z1), (s * w[i], y0 + e * w[i] / l * 2, z0), (0, y0, z0), (0, y1, z1)
            q, u = [A, B, C, D], [(.5 + s * .5, 1 - (i + 1) / n), (.5 + s * .5, 1 - i / n), (.5, 1 - i / n), (.5, 1 - (i + 1) / n)]
            if s > 0:
                q, u = q[::-1], u[::-1]
            m.face(q, u, tex, t)
            m.face(q[::-1], u[::-1], tex, t)


def lampadaire(m, h=1.95, t="#f4e3bd"):
    m.tour([(.20, 0), (.20, .03), (.03, .06)], 10, "peint", NOIR)
    m.tour([(.018, .05), (.018, h - .3)], 6, "peint", NOIR)
    with m.avec(genre=LAMPE):
        m.tour([(.27, h - .42), (.19, h)], 12, "peint", t)
        m.disque(.19, h, 12, "peint", t)
    return (0, h - .2, 0)


def suspension(m, y, bas, t, r=.28):
    """Abat-jour en cloche au bout d'un câble ; y : plafond, bas : bord de l'abat-jour."""
    m.tour([(.08, y - .04), (.08, y)], 8, "peint", NOIR, (True, False))
    m.tour([(.010, bas + .28), (.010, y)], 4, "peint", NOIR)
    m.tour([(r, bas), (r * .92, bas + .10), (r * .45, bas + .24), (.05, bas + .30), (0, bas + .31)], 9, "peint", t)
    m.tour([(0, bas + .27), (.05, bas + .26), (r * .42, bas + .21), (r * .88, bas + .09), (r, bas)][::-1], 9, "peint", BLANC)
    with m.avec(genre=LAMPE), m.en((0, bas + .06, 0)):
        m.tour([(0, -.02), (.07, .02), (.07, .10), (0, .14)], 8, "peint", "#ffe9bd")


def plafonnier(m, y, r=.30):
    m.tour([(r + .03, y - .05), (r + .03, y)], 10, "peint", NOIR, (True, False))
    with m.avec(genre=LAMPE):
        m.tour([(0, y - .16), (r * .6, y - .13), (r, y - .05)], 10, "peint", "#fff0cc")


def tableau_mural(m, x, y, l, h, tex="tableau", cadre=BOIS_FONCE):
    m.boite((x - l / 2, y, 0), (x + l / 2, y + h, .05), "bois", cadre, .015, "seohb")
    m.nappe((x - l / 2 + .07, y + h - .07, .054), (x - l / 2 + .07, y + .07, .054), (x + l / 2 - .07, y + .07, .054), (x + l / 2 - .07, y + h - .07, .054), tex, 0, 0, 1, .75)


def boitier(m, x, y):
    """Coffret des fusibles au mur, sa gaine qui monte."""
    m.boite((x - .32, y, 0), (x + .32, y + .96, .20), "peint", "#c3c9cb", .02, "seohb", sur={"s": ("boitier", "#ffffff", .5, .75)})
    m.boite((x - .04, y + .96, .02), (x + .04, 4.0, .10), "peint", "#c3c9cb", .012, "seo")


def place_vide(m, x0, z0, x1, z1, y=.012):
    """Emplacement libre, tracé au sol."""
    with m.avec(genre=DECOUPE, dens=6):
        m.nappe((x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0), "marque", 0, 0, 1, 1)


def banc(m, L=1.9, t="#4d86a8"):
    a = L / 2
    for s in (-1, 1):
        x = s * (a - .06)
        for z in (.08, .62):
            m.boite((x - .05, 0, z - .05), (x + .05, .62 if z > .3 else .95, z + .05), "bois", BOIS, .014)
        m.boite((x - .06, .60, .05), (x + .06, .67, .70), "bois", BOIS, .018)
    for z in (.10, .30, .50):
        m.boite((-a + .1, .34, z), (a - .1, .39, z + .15), "bois", BOIS, .01)
    for y in (.52, .70, .86):
        m.boite((-a + .1, y, .05), (a - .1, y + .11, .10), "bois", BOIS, .01)
    for s in (-1, 1):
        x0, x1 = sorted((s * .01, s * (a - .12)))
        m.boite((x0, .39, .12), (x1, .53, .68), "tissu", t, .05)
        with m.en((0, .50, .12), x=-8):
            m.boite((x0, 0, 0), (x1, .46, .13), "tissu", t, .05)


def lit(m, l=2.0, L=2.5, t="#3f7ea6"):
    """Grand lit : tête de bois, matelas épais, couette franche, deux oreillers. Tête en z négatif."""
    a = l / 2
    m.boite((-a - .06, 0, -1.10), (a + .06, 1.15, -.98), "bois", BOIS, .03, "nseoh")
    m.boite((-a, .10, -1.0), (a, .34, L - 1.0), "bois", BOIS, .02, "seo")
    m.boite((-a + .03, .32, -.98), (a - .03, .60, L - 1.03), "tissu", "#f4efe3", .06, "seoh")
    m.boite((-a - .02, .36, -.20), (a + .02, .66, L - .98), "tissu", t, .07, "nseoh")
    m.boite((-a - .03, .40, -.28), (a + .03, .68, .02), "tissu", "#f4efe3", .05, "nseoh")
    for s in (-1, 1):
        with m.en((s * a * .5, .60, -.72), x=-14):
            m.boite((-.40, 0, -.22), (.40, .18, .22), "tissu", "#fbf7ec", .08)


def bureau(m, L=1.8, p=.72):
    """Plateau épais, caisson à tiroirs, écran, clavier, lampe, fauteuil."""
    a = L / 2
    m.boite((-a, .74, 0), (a, .82, p), "bois", MIEL, .022)
    m.boite((-a + .06, 0, .05), (-a + .56, .74, p - .06), "peint", "#4f6f78", .02, "seo")
    for i in range(3):
        m.boite((-a + .09, .07 + i * .22, p - .06), (-a + .53, .26 + i * .22, p - .04), "peint", "#5d8089", 0, "seohb")
        m.boite((-a + .22, .17 + i * .22, p - .04), (-a + .40, .19 + i * .22, p - .01), "peint", NOIR, 0, "sehob")
    for z in (.06, p - .12):
        m.boite((a - .14, 0, z), (a - .06, .74, z + .06), "peint", NOIR, 0, "nseo")
    m.boite((-.42, .98, .20), (.42, 1.50, .25), "peint", NOIR, .016)
    with m.avec(genre=LAMPE):
        m.nappe((-.39, 1.47, .253), (-.39, 1.01, .253), (.39, 1.01, .253), (.39, 1.47, .253), "ecran", 0, 0, 1, .625, "#d8d8d8")
    m.boite((-.04, .82, .20), (.04, 1.0, .24), "peint", NOIR)
    m.boite((-.18, .82, .12), (.18, .84, .34), "peint", NOIR)
    m.boite((-.30, .82, .42), (.22, .845, .60), "peint", "#e9e6dc", 0, "nseoh")
    m.boite((.32, .82, .46), (.40, .85, .58), "peint", "#e9e6dc", 0, "nseoh")
    with m.en((0.05, 0, p + .38), y=200):
        m.boite((-.28, .44, -.28), (.28, .54, .28), "tissu", "#a8433c", .04)
        m.boite((-.26, .62, -.32), (.26, 1.12, -.22), "tissu", "#a8433c", .04)
        m.boite((-.03, .46, -.34), (.03, .70, -.30), "peint", NOIR)
        m.tour([(.03, .08), (.03, .44)], 6, "peint", NOIR)
        for i in range(5):
            b = math.radians(72 * i)
            m.poutre((0, .09, 0), (.30 * math.sin(b), .05, .30 * math.cos(b)), .06, .05, "peint", NOIR, 0, "nseoh")
