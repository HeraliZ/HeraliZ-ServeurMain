"""Objets du cargo modelés en fin puis cuits (atelier3d.py) : python objets.py <dossier de sortie> objet…  (avec le Python de Blender ; CARGO_MATIERES : dossier des photos)."""
import math
import sys

import numpy as np

from PIL import Image, ImageDraw, ImageFont

from atelier3d import (B, Leger, boite, cuire, cylindre, drap, image_plate, matiere, neuf, plaque, tissu, tore, tuyau, unie, vis)

SORTIE = sys.argv[1] if len(sys.argv) > 1 else "."
_cuire = cuire


def _legers():
    """Les modèles du jeu : volumes simples, façon Minecraft ; tout le détail est dans l'image. nom -> (faces, distance de cuisson)."""
    D = {}

    def m(nom, dens, dist):
        D[nom] = (Leger(dens), dist)
        return D[nom][0]
    L = m("lit", 112, .10)
    for x in (0, 1.93):
        for z in (0, .88):
            L.boite((x, 0, z), (x + .07, 2.05, z + .07), sans="-y")
    for k, y in enumerate((.38, 1.38)):
        L.boite((.05, y - .10, .885), (1.95, y + .222, .93), sans="-y-x+x")
        for x in (.045, 1.925):
            L.boite((x, y - .10, .045), (x + .03, y + .42, .885), sans="-z+z-y")
        L.face([(.07, y + .26, .885), (1.93, y + .26, .885), (1.93, y + .26, .02), (.07, y + .26, .02)])
        if k:
            L.face([(.07, y - .05, .02), (1.93, y - .05, .02), (1.93, y - .05, .885), (.07, y - .05, .885)])
    L.plan("z", .972, 1.59, .08, 1.95, 1.97, 0)
    L = m("chaise", 128, .05).boite((-.22, .43, -.21), (.22, .50, .21))
    n = len(L.L)
    c, s = math.cos(math.radians(8)), math.sin(math.radians(8))
    L.boite((-.20, .62, -.235), (.20, .92, -.185)).tourner(n, [[1, 0, 0], [0, c, s], [0, -s, c]], np.array([0, .77, -.21]))
    for x in (-.19, .19):
        L.plan("x", x, -.27, 0, .23, .64, 0)
    L = m("siege", 128, .06).face([(-.28, .037, .28), (.28, .037, .28), (.28, .037, -.28), (-.28, .037, -.28)], True)
    L.boite((-.045, .03, -.045), (.045, .42, .045), sans="+y-y").boite((-.29, .40, -.30), (.29, .56, .25))
    n = len(L.L)
    c, s = math.cos(math.radians(9)), math.sin(math.radians(9))
    L.boite((-.27, .52, .20), (.27, 1.20, .31), sans="-y").boite((-.20, 1.19, .205), (.20, 1.36, .295), sans="-y").tourner(n, [[1, 0, 0], [0, c, -s], [0, s, c]], np.array([0, .52, .25]))
    for x in (-.33, .33):
        L.boite((x - .045, .70, -.22), (x + .045, .755, .22))
        L.plan("x", x, -.20, .43, .20, .71, 0)
    m("hublot", 150, .12).plan("z", .02, -.43, -.43, .43, .43)
    m("baie", 120, .14).plan("z", .055, 0, 0, 1.55, 1.70)
    L = m("barre", 140, .05).boite((-.15, .0, -.12), (.15, 1.0, .10), sans="+y-y").boite((-.18, 1.0, -.15), (.18, 1.045, .13)).boite((-.20, 0, -.17), (.20, .06, .17), sans="-y")
    L.plan("z", .226, -.46, .36, .46, 1.28).plan("z", .174, -.46, .36, .46, 1.28, -1)
    L = m("transmetteur", 150, .05).boite((-.05, .05, -.05), (.05, .86, .05), sans="+y-y").boite((-.13, 0, -.13), (.13, .05, .13), sans="-y")
    L.tube((-.07, 1.03, 0), (.07, 1.03, 0), .185, 8)
    L.plan("x", .088, -.38, .80, .38, 1.42).plan("x", -.088, -.38, .80, .38, 1.42, -1)
    m("applique", 150, .06).boite((-.10, -.185, -.10), (.10, 0, .10), sans="+y")
    L = m("tuyaux", 110, .05)
    for y0, z0, y1, z1 in ((-.172, .05, -.045, .172), (-.103, .213, -.048, .267), (-.091, .304, -.05, .346)):
        L.boite((0, y0, z0), (2, y1, z1), sans="+y-x+x-z")
    m("gilet", 130, .13).plan("z", .10, -.34, 0, .34, .69)
    m("sac", 110, .09).boite((-.15, 0, -.15), (.16, .60, .15), sans="-y").boite((-.03, .60, -.05), (.14, .80, .10), sans="-y")
    L = m("bottes", 150, .05)
    for x, z in ((-.10, 0), (.10, .06)):
        L.boite((x - .05, .10, z - .05), (x + .05, .335, z + .055), sans="-y").boite((x - .05, 0, z - .055), (x + .05, .10, z + .185), sans="-y")
    m("extincteur", 150, .05).boite((-.068, 0, -.068), (.068, .50, .068), sans="-y").boite((-.03, .50, -.025), (.03, .63, .105), sans="-y")
    L = m("lampe_bureau", 170, .05).boite((-.065, 0, -.065), (.065, .028, .065), sans="-y")
    L.plan("x", 0, -.06, .02, .06, .37, 0)
    L.boite((-.122, .275, -.005), (.122, .355, .145))
    L = m("livres3d", 150, .04).boite((-.275, 0, 0), (.215, .235, .166), sans="-y-z")
    n = len(L.L)
    L.boite((.222, 0, .03), (.375, .043, .245), sans="-y")
    m("tasse", 180, .02).boite((-.034, 0, -.034), (.034, .10, .034), sans="-y")
    m("neon", 130, .05).boite((-.65, -.13, -.14), (.65, 0, .14), sans="+y")
    return D


LEGERS = _legers()


def cuire(L, sortie, nom, dist=.06, **k):
    if nom in LEGERS:
        L, dist = LEGERS[nom]
    _cuire(L, sortie, nom, dist, **k)


# palette du bord : crème chaud, vert canard, acajou, bleu marine ; accent orange (sauvetage), laiton
CREME, CANARD, ACAJOU, MARINE, ORANGE, LAITON = (.90, .86, .73), (.13, .36, .36), (.50, .22, .12), (.12, .20, .36), (.86, .33, .08), (.80, .60, .27)


def acier(nom="acier", c=(.62, .62, .60), rug=.38):
    return matiere(nom, "Metal010", .35, c, grain=.55, rug=rug, metal=1.0, bosse=.12, crasse=.55)


def peinture(nom, c, rug=.42, usure=.95, crasse=.75, blocs=1.4, bruit=.05, photo="PaintedPlaster017", bosse=.10, usure_c=(.50, .47, .43)):
    """Peinture épaisse sur tôle : grain de rouleau, arêtes écaillées, creux sales."""
    return matiere(nom, photo, blocs, c, grain=.30, rug=rug, bosse=bosse, usure=usure, usure_c=usure_c, crasse=crasse, bruit=bruit, bruit_t=.5)


def laiton(nom="laiton", rug=.34):
    return matiere(nom, "Metal007", .5, LAITON, grain=.7, rug=rug, metal=1.0, bosse=.1, crasse=.7, crasse_c=(.06, .035, .012))


def bois(nom="bois", c=None, blocs=1.0, vernis=.45, photo="Wood060", sat=1.35, val=1.0, usure=.55):
    """Bois verni, le fil dans la longueur des pièces."""
    return matiere(nom, photo, blocs, c, sat=sat, val=val, grain=1.0, rug=.36, bosse=.25, usure=usure, usure_c=(.70, .47, .26), usure_metal=0, crasse=.6, bruit=.06, vernis=vernis, fil=True)


# ====================================================================== armoire de cabine (0,5 × 2 × 0,5 ; face vers +z, dos en z = 0, coin en x = 0)
def casier():
    neuf(1)
    p, noir, a = peinture("p", (.16, .33, .40), usure=.42), unie("noir", (.03, .03, .035), .8), acier()
    clair = peinture("plaque", (.82, .76, .60), usure=.4)
    boite((0, .06, 0), (.5, 2.0, .46), p, .008)
    boite((.02, 0, .03), (.48, .07, .42), noir, .004)
    boite((.0, 1.985, -.004), (.5, 2.012, .478), p, .008)
    # porte en creux dans son cadre
    boite((.028, .10, .455), (.472, 1.955, .478), p, .009, 3)
    boite((.075, .52, .474), (.425, 1.42, .487), p, .010, 3)
    for k in range(6):                                                # ouïes emboutie
        for y0 in (1.60, .20):
            y = y0 + k * .042
            boite((.13, y, .470), (.37, y + .020, .4795), noir, .002)
            boite((.125, y + .018, .474), (.375, y + .030, .494), p, .005, rot=("x", 32))
    boite((.10, 1.47, .476), (.30, 1.555, .482), a, .003)              # porte-étiquette
    boite((.112, 1.482, .480), (.288, 1.543, .4835), clair, .002)
    boite((.375, .93, .476), (.425, 1.10, .486), a, .006)
    cylindre((.40, 1.055, .486), (.40, 1.055, .505), .017, a)
    boite((.39, .955, .488), (.412, 1.05, .508), a, .006)
    for y in (.32, 1.00, 1.72):                                       # charnières
        cylindre((.026, y, .474), (.026, y + .10, .474), .010, a, 16)
        boite((.028, y + .008, .4775), (.070, y + .092, .4815), a, .002)
        for q in (.03, .07):
            vis((.056, y + q, .482), (0, 0, 1), .0055, a)
    for x in (.045, .455):
        for y in (.13, 1.93):
            vis((x, y, .479), (0, 0, 1), .007, a)
    autoc = np.ones((60, 90, 3), np.float32) * (.86, .34, .10)          # autocollant arraché
    autoc[12:20, 10:80] = autoc[28:34, 10:60] = (.96, .92, .82)
    boite((.13, 1.18, .4868), (.30, 1.29, .4878), image_plate("auto", autoc), .001, rot=("z", -7))
    L = Leger(144).boite((0, 0, 0), (.5, 2.012, .48), sans="-y-z")
    cuire(L, SORTIE, "casier", .05)


# ====================================================================== couchettes (2 × 2,05 × 0,95 ; tête en x = 0, dos contre le mur en z = 0, ouvertes vers +z)
def oreiller(x, y, z, l, e, m, tourne=0, h=.13):
    import bpy
    n = 14
    U, V = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing="ij")
    H = h * (np.clip(1 - np.abs(U) ** 3.2, 0, 1) * np.clip(1 - np.abs(V) ** 3.2, 0, 1)) ** .5
    H *= 1 - .22 * np.exp(-((U - .1) ** 2 + (V + .1) ** 2) * 4) + .05 * np.sin(U * 7 + V * 3)
    a = math.radians(tourne)
    X, Z = U * l / 2 * (1 - .06 * V * V), V * e / 2 * (1 - .08 * U * U)
    G = np.stack([x + X * math.cos(a) + Z * math.sin(a), y + H, z - X * math.sin(a) + Z * math.cos(a)], 2)
    drap(G, m, subdiv=1)
    D = G.copy()
    D[..., 1] = y - H * .25
    drap(D, m, subdiv=1)
    return G


def lit(nom="lit", couv=("Fabric022", None, 1.0), couv2=("Fabric026", None, .85), graine=3):
    neuf(graine)
    b, m2, a, la = bois("b", (.58, .27, .13), 1.0), bois("b2", (.50, .22, .11), 1.0), acier(), laiton()
    toile = matiere("toile", "Fabric061", .35, (.72, .66, .52), grain=.8, rug=.9, bosse=.5, crasse=.5, crasse_d=.09)
    blanc = matiere("drap", "Fabric081C", .8, (.80, .77, .68), grain=.8, rug=.92, bosse=.35, crasse=.45, crasse_c=(.16, .12, .08), crasse_d=.10)
    L = Leger(128)
    for x in (0, 1.93):                                                # montants, arrondis en haut
        for z in (0, .88):
            boite((x, 0, z), (x + .07, 2.05, z + .07), b, .014, 3)
            L.boite((x, 0, z), (x + .07, 2.05, z + .07), sans="-y")
    haut = []
    for k, y in enumerate((.38, 1.38)):
        boite((.06, y - .03, .02), (1.94, y, .93), m2, .006)          # fond
        boite((.05, y - .10, .885), (1.95, y + .20, .925), b, .014, 3)    # planche de roulis, avec sa découpe
        boite((.05, y - .10, .015), (1.95, y + .20, .045), b, .010)
        for x in (.045, 1.925):
            boite((x, y - .10, .05), (x + .03, y + .42, .90), m2, .010)
        boite((.05, y + .195, .878), (1.95, y + .222, .932), la, .006)    # baguette de laiton
        for x in (.14, .70, 1.30, 1.86):
            vis((x, y + .05, .926), (0, 0, 1), .009, la)
        L.boite((.05, y - .10, .885), (1.95, y + .222, .93))
        L.boite((.05, y - .10, .0), (1.95, y + .22, .045), sans="-z-y")
        for x in (.045, 1.925):
            L.boite((x, y - .10, .045), (x + .03, y + .42, .885), sans="-z+z")
        mat = boite((.08, y, .05), (1.92, y + .15, .88), toile, .045, 4)
        for q in range(4):
            for w in range(2):
                vis((.30 + q * .46, y + .148, .28 + w * .36), (0, 1, 0), .012, toile)
        haut.append(mat)
        G = oreiller(.33, y + .16, .47, .42, .66, blanc, (-7, 12)[k])
        L.grille(G[np.ix_([13, 11, 8, 5, 2, 0], [0, 3, 7, 10, 13])])
        # drap froissé puis couverture jetée : vraies chutes de tissu
        ph, te, s = (couv, couv2)[k]
        c = matiere("couv%d" % k, ph, .55, te, sat=1.25, val=1.35 * s, grain=1, rug=.95, bosse=.7, crasse=.55, crasse_d=.10, crasse_c=(.02, .02, .025))
        d, D = tissu(.62, .06, 1.93, .90, y + .20, blanc, [mat], 26, .036, 3, graine=graine + k, froisse=.012)
        o, P = tissu(.86 + .1 * k, .02, 1.96, 1.16 if k == 0 else .90, y + .32, c, [mat], 46, .030, 4, monte=.034, graine=graine + 5 + k, froisse=.05)
        L.boite((.08, y, .05), (1.92, y + .15, .88), sans="-y-z-x+x")
        i = np.unique(np.linspace(0, D.shape[0] - 1, 8).round().astype(int))
        j = np.unique(np.linspace(0, D.shape[1] - 1, 6).round().astype(int))
        L.grille(D[np.ix_(i[::-1], j)] + (0, .006, 0))
        i = np.unique(np.linspace(0, P.shape[0] - 1, 13).round().astype(int))
        j = np.unique(np.linspace(0, P.shape[1] - 1, 12).round().astype(int))
        L.grille(P[np.ix_(i[::-1], j)] + (0, .008, 0))
        # liseuse en laiton
        cylindre((.30, y + .74, .0), (.30, y + .74, .03), .038, la)
        tuyau([(.30, y + .74, .03), (.30, y + .76, .10), (.32, y + .72, .15)], .008, la)
        cylindre((.32, y + .74, .15), (.335, y + .665, .185), .022, la, r2=.052, bouts=False)
        L.tube((.32, y + .74, .15), (.335, y + .665, .185), .024, 8, r2=.054, bouts="p")
        L.tube((.30, y + .74, 0), (.30, y + .74, .03), .038, 8, bouts="q")
    for y in np.arange(.55, 1.95, .27):                               # échelle du bout
        cylindre((1.62, y, .955), (1.92, y, .955), .014, la)
        L.tube((1.62, y, .955), (1.92, y, .955), .015, 6)
    for x in (1.62, 1.92):
        cylindre((x, .10, .955), (x, 1.95, .955), .015, la)
        L.tube((x, .10, .955), (x, 1.95, .955), .016, 6)
    cuire(L, SORTIE, nom, .05)


# ====================================================================== bureau (1,1 × 0,78 × 0,58) ; chaise ; lampe
def bureau():
    neuf(4)
    b, f, a, la = bois("b", (.58, .27, .13), 1.0), bois("f", (.63, .31, .15), .9, vernis=.6), acier(), laiton()
    noir = unie("n", (.03, .025, .02), .9)
    boite((0, .74, 0), (1.10, .78, .58), f, .016, 3)
    boite((0, .775, .0), (1.10, .80, .02), b, .006)
    L = Leger(144).boite((0, .74, 0), (1.10, .78, .58), sans="-z")
    for x0, x1 in ((.02, .06), (1.04, 1.08)):
        boite((x0, 0, .02), (x1, .74, .55), b, .010)
    L.boite((.02, 0, .02), (.06, .74, .55), sans="+y-y-z").boite((.58, 0, .02), (1.08, .74, .55), sans="+y-y-z")
    boite((.58, .04, .02), (1.05, .74, .53), noir, 0)
    boite((.58, 0, .02), (.61, .74, .55), b, .008)
    boite((.60, .0, .50), (1.05, .05, .535), b, .006)
    for k in range(3):
        y = .07 + k * .225
        boite((.625, y, .525), (1.03, y + .21, .553), f, .009, 3)
        boite((.655, y + .03, .551), (1.0, y + .18, .556), f, .006)
        tuyau([(.77, y + .11, .555), (.77, y + .10, .58), (.885, y + .10, .58), (.885, y + .11, .555)], .006, la)
        for x in (.77, .885):
            cylindre((x, y + .11, .553), (x, y + .11, .560), .014, la, 16)
        cylindre((.83, y + .165, .554), (.83, y + .165, .560), .010, la, 14)
    cuire(L, SORTIE, "bureau", .045)


def chaise():
    neuf(5)
    cu, a = matiere("cuir", "Leather037", .45, (.55, .15, .08), grain=.7, rug=.40, bosse=.8, crasse=.8, crasse_d=.05, usure=.35, usure_c=(.62, .30, .18), usure_metal=0), acier("a", (.70, .70, .68), .28)
    L = Leger(144)
    s = boite((-.22, .43, -.21), (.22, .50, .21), cu, .032, 4)
    boite((-.21, .425, -.20), (.21, .44, .20), a, .005)
    d = boite((-.20, .62, -.235), (.20, .92, -.185), cu, .024, 4, rot=("x", -8))
    for x in (-.12, 0, .12):                                          # capitons
        for z in (-.09, .09):
            vis((x, .497, z), (0, 1, 0), .011, cu)
    L.boite((-.22, .43, -.21), (.22, .50, .21))
    c, sn = math.cos(math.radians(8)), math.sin(math.radians(8))
    for x in (-.17, .17):
        for z in (-.17, .17):
            t = [(x, .44, z), (x * 1.18, .02, z * 1.22)]
            tuyau(t, .013, a)
            cylindre((x * 1.18, 0, z * 1.22), (x * 1.18, .03, z * 1.22), .018, unie("c%f%f" % (x, z), (.05, .05, .05), .8))
            L.tube(t[1], t[0], .014, 6)
        tuyau([(x, .44, -.19), (x, .62, -.215), (x, .88, -.25)], .013, a)
        L.tube((x, .44, -.19), (x, .66, -.222), .014, 6)
    # dossier incliné : modèle léger tourné de la même façon
    p0 = np.array([0, .77, -.21])
    R = np.array([[1, 0, 0], [0, c, sn], [0, -sn, c]])
    K = Leger().boite((-.20, .62, -.235), (.20, .92, -.185)).L
    for G, l, h in K:
        L.grille((G - p0) @ R.T + p0)
    cuire(L, SORTIE, "chaise", .04)


# ====================================================================== murs, sol, plafond (carreaux qui se répètent aux joints)
def mur(nom="mur", bas="bois", graine=6):
    """Cloison de cabine, 2 × 3,1 : tôle crème en panneaux d'un mètre vissés, baguette, bas en bois verni, plinthe."""
    neuf(graine)
    p, b, la, noir = peinture("p", CREME, .40, .46, .65, 2.2, .06, bosse=.07, usure_c=(.60, .55, .46)), bois("b", (.56, .26, .13), 1.0), laiton(), unie("n", (.02, .018, .015), .9)
    bas2 = b if bas == "bois" else peinture("p2", CANARD, .42, .8, .7, .8, .05)
    boite((-.2, -.2, -.10), (2.2, 3.3, -.030), noir, 0)
    a = acier()
    for k in range(2):
        x = k * 1.0
        boite((x + .004, 1.02, -.04), (x + .996, 3.3, 0), p, .007, 3)
        boite((x + .06, 1.16, -.01), (x + .94, 2.98, .004), p, .006, 3)
        for y in (1.10, 1.55, 2.05, 2.55, 3.03):
            for q in (.03, .97):
                vis((x + q, y, .0005), (0, 0, 1), .0095, a)
        boite((x + .004, .10, -.04), (x + .996, .985, 0), bas2, .006, 2)
        boite((x + .09, .20, -.012), (x + .91, .90, .006), bas2, .012, 3)
    for x in (-.001, 1.0, 2.0):                                       # couvre-joints
        boite((x - .018, 1.02, -.01), (x + .018, 3.14, .006), p, .004)
    boite((-.2, .975, -.02), (2.2, 1.035, .022), b, .010, 3)
    boite((-.2, 1.030, -.02), (2.2, 1.040, .024), la, .002)
    boite((-.2, -.2, -.03), (2.2, .125, .014), peinture("pl", (.09, .10, .11), .5, .9, .6), .010)
    L = Leger(150).face([(0, 0, 0), (2, 0, 0), (2, 3.1, 0), (0, 3.1, 0)])
    cuire(L, SORTIE, nom, .06)


def sol(nom="sol", c=(.07, .31, .27), graine=7):
    """Linoléum d'un vert profond, lés soudés, ciré au milieu, terni et rayé dans le passage (2 × 2)."""
    neuf(graine)
    m = matiere("lino", "Concrete036", 1.0, c, grain=.40, rug=.40, bosse=.12, crasse=.5, crasse_d=.02, bruit=.14, bruit_t=.8)
    j = unie("j", (.05, .11, .10), .6)
    boite((-.2, -.05, -.2), (2.2, -.004, 2.2), j, 0)
    for k in range(-1, 3):
        boite((-.2, -.03, k * 1.0 + .0025), (2.2, 0, k * 1.0 + .9975), m, .004)
    L = Leger(150).face([(0, 0, 2), (2, 0, 2), (2, 0, 0), (0, 0, 0)])
    cuire(L, SORTIE, nom, .05)


def plafond():
    """Plafond de bord : tôles crème rivetées sur leurs cornières (2 × 2)."""
    neuf(8)
    p = peinture("p", (.88, .82, .68), .5, .5, .8, .9, .05)
    boite((-.2, .03, -.2), (2.2, .08, 2.2), unie("n", (.03, .025, .02), .9), 0)
    for i in range(2):
        for k in range(2):
            boite((i + .006, 0, k + .006), (i + .994, .04, k + .994), p, .008, 3)
    for k in range(3):
        boite((k - .035, -.012, -.2), (k + .035, .02, 2.2), p, .006)
        for z in np.arange(.06, 2, .125):
            for q in (-.02, .02):
                vis((k + q, -.012, z), (0, -1, 0), .0075, p)
    L = Leger(120).face([(0, 0, 0), (2, 0, 0), (2, 0, 2), (0, 0, 2)])
    cuire(L, SORTIE, "plafond", .06)


# ====================================================================== porte de cabine (1,3 × 2,35, face +z)
def porte():
    neuf(9)
    p, a, la, b = peinture("p", CANARD, .36, 1.0, .85, .6), acier(), laiton(), peinture("cadre", (.80, .72, .54), .45, .9, .8)
    boite((.0, 0, -.03), (1.3, 2.35, .0), b, .004)
    boite((.09, .10, -.01), (1.21, 2.26, .035), p, .05, 5)
    boite((.20, .22, .03), (1.10, .98, .041), p, .03, 4)
    boite((.20, 1.10, .03), (1.10, 1.18, .043), p, .02, 3)
    tore((.65, 1.70, .038), (0, 0, 1), .215, .030, la)
    cylindre((.65, 1.70, .034), (.65, 1.70, .040), .205, matiere("v", "Metal010", 1, (.16, .24, .28), grain=.1, rug=.10, metal=0, bosse=0), 48)
    for k in range(10):
        t = k * math.pi / 5 + .2
        vis((.65 + .215 * math.cos(t), 1.70 + .215 * math.sin(t), .066), (0, 0, 1), .013, la)
    for y in (.30, 1.05, 1.98):                                       # verrous à bascule
        boite((.085, y, .02), (.17, y + .05, .062), a, .010, 3)
        cylindre((.10, y + .025, .055), (.10, y + .025, .080), .017, a, 18)
    for y in (.38, 1.92):                                             # gonds
        cylindre((1.215, y - .07, .042), (1.215, y + .07, .042), .020, a, 20)
        boite((1.06, y - .035, .032), (1.21, y + .035, .044), a, .005)
        for x in (1.09, 1.14, 1.18):
            vis((x, y, .045), (0, 0, 1), .009, a)
    boite((.165, 1.225, .034), (.235, 1.42, .046), la, .008)          # poignée
    cylindre((.20, 1.33, .046), (.20, 1.33, .085), .013, la)
    tuyau([(.20, 1.33, .085), (.24, 1.33, .090), (.33, 1.325, .085)], .012, la)
    im = np.ones((70, 220, 3), np.float32) * (.80, .62, .30)
    boite((.52, 1.32, .034), (.78, 1.40, .040), image_plate("pl", im, .3), .003)
    L = Leger(150).face([(0, 0, .03), (1.3, 0, .03), (1.3, 2.35, .03), (0, 2.35, .03)])
    cuire(L, SORTIE, "porte", .08)


# ====================================================================== gilet, sac, bottes, papiers
def gilet():
    """Gilet de sauvetage pendu à sa patère."""
    neuf(10)
    o = matiere("o", "Fabric066", .22, ORANGE, grain=.9, rug=.75, bosse=.5, crasse=.75, crasse_d=.06, bruit=.08, bruit_t=.3)
    s, a = matiere("s", "Fabric066", .1, (.86, .82, .70), grain=.8, rug=.8, bosse=.4, crasse=.5), acier()
    L = Leger(144)
    for x in (-.17, .17):
        G = []
        for i, v in enumerate(np.linspace(0, 1, 9)):
            y = .62 - .60 * v
            G.append([(x + (u - .5) * (.23 + .05 * v) * (1.0 if v > .2 else .82) + (.02 if x > 0 else -.02) * v, y, .035 + .085 * math.sin(math.pi * min(1, max(0, u))) ** .5 * (.85 + .3 * math.sin(v * 9.5)) * (.35 + .65 * math.sin(math.pi * min(.98, max(.04, v))) ** .4)) for u in np.linspace(0, 1, 7)])
        G = np.array(G)
        drap(G, o, subdiv=2)
        L.grille(G[::2, ::2][:, :] if x < 0 else G[::2, ::2])
        for v in (.36, .70):
            boite((x - .14, .62 - .60 * v - .018, .10), (x + .14, .62 - .60 * v + .018, .124), s, .006)
    G = np.array([[(u * .30, .62 + .03 * math.cos(u * 3) - .11 * v, .03 + .05 * v) for u in np.linspace(-1, 1, 9)] for v in (0, .5, 1)])
    drap(G, o, subdiv=2)
    L.grille(G[[0, 2]][:, ::2])
    for y in (.20, .40):
        boite((-.035, y - .02, .10), (.035, y + .02, .135), unie("b%f" % y, (.05, .05, .05), .4), .006)
    cylindre((0, .66, 0), (0, .66, .06), .012, a)
    L.tube((0, .66, 0), (0, .66, .06), .014, 6, bouts="q")
    cuire(L, SORTIE, "gilet", .05)


def hublot():
    """Hublot de laiton terni posé sur la cloison (vu de dedans, +z) ; le trou fait 0,46 de diamètre, le verre est posé par le navire."""
    neuf(11)
    la, p = laiton(rug=.30), peinture("p", CREME, .42, .8, .8)
    tore((0, 0, .02), (0, 0, 1), .262, .040, la, 64, 16)
    # platine carrée soudée à la cloison : elle couvre les bords du trou
    n = 48
    T = [2 * math.pi * k / n for k in range(n + 1)]
    carre = lambda t, r: (r * math.cos(t) / max(abs(math.cos(t)), abs(math.sin(t))), r * math.sin(t) / max(abs(math.cos(t)), abs(math.sin(t))))
    G = np.array([[(*carre(t, .43), -.005) for t in T], [(*carre(t, .43), .014) for t in T], [(*carre(t, .424), .018) for t in T], [(.30 * math.cos(t), .30 * math.sin(t), .018) for t in T]])
    drap(G[::-1], p, subdiv=1)
    for x in (-.385, 0, .385):
        for y in (-.385, 0, .385):
            if x or y:
                cylindre((x, y, .016), (x, y, .028), .016, acier(), 6, biseau=.003)
    cylindre((0, 0, -.12), (0, 0, .03), .236, la, 64, bouts=False)
    for k in range(8):
        t = k * math.pi / 4 + .39
        cylindre((.262 * math.cos(t), .262 * math.sin(t), .045), (.262 * math.cos(t), .262 * math.sin(t), .070), .017, la, 6)
    for t in (.0, 2.1, 4.2):                                          # papillons de serrage, charnière
        x, y = .305 * math.cos(t + .5), .305 * math.sin(t + .5)
        cylindre((x, y, .02), (x, y, .075), .013, la)
        boite((x - .032, y - .009, .07), (x + .032, y + .009, .095), la, .008, rot=("z", math.degrees(t) + 90))
    L = Leger(150)
    n = 18
    A = [2 * math.pi * k / n for k in range(n + 1)]
    c = lambda R, z: [(R * math.cos(t), R * math.sin(t), z) for t in A[::-1]]
    L.grille([c(.305, .016), c(.300, .040), c(.262, .062), c(.225, .035), c(.228, -.13)])
    m = 16
    A2 = [2 * math.pi * k / m for k in range(m + 1)][::-1]
    L.grille([[(*carre(t, .43), .019) for t in A2], [(.296 * math.cos(t), .296 * math.sin(t), .019) for t in A2]])
    L.grille([[(*carre(t, .43), .0) for t in A2], [(*carre(t, .43), .019) for t in A2]])
    cuire(L, SORTIE, "hublot", .05)


def applique():
    """Lampe de bord : globe grillagé sur son embase de laiton (plafond, tournée vers le bas ; le globe éclaire)."""
    neuf(12)
    la, v = laiton(rug=.3), unie("v", (1.0, .80, .50), .3, lueur=1.0)
    cylindre((0, -.05, 0), (0, 0, 0), .125, la, 40, biseau=.012)
    cylindre((0, -.075, 0), (0, -.045, 0), .095, la, 40, biseau=.008)
    import bpy
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=18, radius=.080, location=B((0, -.105, 0)))
    o = bpy.context.object
    o.scale = (1, 1, 1.05)
    o.data.materials.append(v)
    for k in range(3):
        t = k * math.pi / 3
        P = [(.098 * math.cos(q) * math.cos(t), -.07 - .125 * math.sin(q), .098 * math.cos(q) * math.sin(t)) for q in np.linspace(0, math.pi, 9)]
        tuyau(P, .0055, la)
    tore((0, -.13, 0), (0, 1, 0), .086, .005, la)
    for t in (.5, 2.6, 4.7):
        vis((.108 * math.cos(t), -.05, .108 * math.sin(t)), (0, -1, 0), .009, la)
    L = Leger(170).tube((0, -.07, 0), (0, 0, 0), .122, 12)
    n = 12
    A = [2 * math.pi * k / n for k in range(n + 1)]
    c = lambda R, y: [(R * math.cos(t), y, R * math.sin(t)) for t in A]
    L.grille([c(.122, -.07), c(.092, -.085), c(.094, -.12), c(.066, -.175), c(.002, -.198)])
    cuire(L, SORTIE, "applique", .035, lueur=True)


def tuyaux():
    """Tronçon de tuyauterie de plafond (2 blocs) : un gros tuyau calorifugé, deux tubes peints, colliers."""
    neuf(13)
    iso = matiere("iso", "Fabric081C", .5, (.80, .74, .60), grain=.8, rug=.8, bosse=.8, crasse=.7, crasse_d=.05)
    r1, r2, a = peinture("r1", (.62, .14, .09), .35, .6, .6), peinture("r2", (.12, .33, .42), .35, .6, .6), acier()
    cylindre((-.1, -.11, .11), (2.1, -.11, .11), .070, iso, 28)
    cylindre((-.1, -.075, .24), (2.1, -.075, .24), .030, r1, 24)
    cylindre((-.1, -.070, .325), (2.1, -.070, .325), .022, r2, 24)
    for x in (.18, .68, 1.18, 1.68):
        cylindre((x, -.11, .11), (x + .035, -.11, .11), .076, a, 28)
    for x in (.45, 1.45):
        boite((x, -.012, .02), (x + .05, 0, .37), a, .003)
        for z, y, r in ((.11, -.11, .082), (.24, -.075, .036), (.325, -.07, .028)):
            tore((x + .025, y, z), (1, 0, 0), r, .008, a)
            cylindre((x + .025, y + r, z), (x + .025, 0, z), .008, a, 12)
        vis((x + .025, -.012, .045), (0, -1, 0), .012, a)
    L = Leger(130)
    for y, z, r, n in ((-.11, .11, .074, 10), (-.075, .24, .031, 7), (-.070, .325, .023, 6)):
        L.tube((0, y, z), (2, y, z), r, n)
    for x in (.45, 1.45):
        L.boite((x, -.012, .02), (x + .05, 0, .37), sans="+y")
        for z, y, r in ((.11, -.11, .09), (.24, -.075, .044), (.325, -.07, .036)):
            L.tube((x + .015, y, z), (x + .035, y, z), r, 8, bouts="pq")
            L.boite((x + .017, y + r - .01, z - .008), (x + .033, 0, z + .008), sans="+y-y")
    cuire(L, SORTIE, "tuyaux", .03)


def sac():
    """Sac marin de toile, fermé par un cordage."""
    neuf(14)
    t = matiere("t", "Fabric066", .4, (.36, .42, .24), grain=1, rug=.9, bosse=.7, crasse=.8, crasse_d=.08, bruit=.1, bruit_t=.3)
    c = matiere("c", "Rope001", .25, (.80, .68, .46), grain=1, rug=.9, bosse=.8, crasse=.6)
    r = np.random.default_rng(3)
    n, m = 25, 13
    G = np.zeros((m, n, 3))
    for i in range(m):
        v = i / (m - 1)
        for j in range(n):
            a = 2 * math.pi * j / (n - 1)
            R = .19 * (1 - .72 * max(0, (v - .72) / .28) ** 1.2) * (1 + .07 * math.sin(3 * a + 5 * v) + .05 * math.sin(7 * a - 9 * v) * (v > .3)) * (1.06 - .10 * v)
            G[m - 1 - i, j] = (R * math.cos(a) + .06 * v * v, .78 * v * (1 - .04 * math.sin(2 * a)), -R * math.sin(a) + .03 * v)
    G[:, -1] = G[:, 0]
    drap(G, t, subdiv=2)
    y = G[2].mean(0)
    for q in (0, .018):
        tore((y[0], y[1] + q - .01, y[2]), (0, 1, 0), .100, .011, c)
    tuyau([(y[0] + .1, y[1], y[2]), (y[0] + .17, y[1] - .10, y[2] + .05), (y[0] + .16, y[1] - .26, y[2] + .07)], .010, c)
    L = Leger(120).grille(G[[0, 1, 2, 3, 6, 9, 12]][:, ::2])
    cuire(L, SORTIE, "sac", .05)


def bottes():
    neuf(15)
    c = matiere("c", "Leather033C", .3, (.24, .13, .07), grain=.8, rug=.38, bosse=.5, crasse=.8, crasse_d=.04)
    g = matiere("g", "Plastic012A", .3, (.05, .045, .04), rug=.8, bosse=.5)
    L = Leger(170)
    for k, x in enumerate((-.10, .10)):
        zz = (0, .06)[k]
        n = 17
        G = []
        for i, (y, R, dz, ez) in enumerate(((.34, .060, .0, 1.05), (.30, .062, .0, 1.05), (.20, .060, .0, 1.05), (.12, .058, .015, 1.25), (.075, .055, .05, 1.9), (.03, .056, .065, 2.35), (.018, .058, .065, 2.4))):
            G.append([(x + R * math.cos(2 * math.pi * j / (n - 1)), y + (.012 * math.sin(6.28 * j / (n - 1) + k) if i == 0 else 0), zz + dz - R * ez * math.sin(2 * math.pi * j / (n - 1))) for j in range(n)])
        G = np.array(G)
        drap(G, c, subdiv=2)
        S = np.array([[(p[0] + (p[0] - x) * .10, y, p[2] + (p[2] - zz - .065) * .06) for p in G[-1]] for y in (.022, 0)])
        drap(S, g, subdiv=1)
        for i in range(4):
            tuyau([(x - .03, .13 + i * .045, zz + .066 - .004 * i), (x, .137 + i * .045, zz + .074 - .004 * i), (x + .03, .13 + i * .045, zz + .066 - .004 * i)], .004, unie("l%d%d" % (k, i), (.72, .60, .40), .8))
        L.grille(np.concatenate([G[[0, 2, 3, 4, 5]], S[1:]])[:, ::2])
    cuire(L, SORTIE, "bottes", .03)


# ====================================================================== passerelle : images des cadrans et des écrans
GRAS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def _im(l, h, fond):
    im = Image.new("RGB", (l * 2, h * 2), tuple(int(255 * c) for c in fond))
    return im, ImageDraw.Draw(im)


def _fin(im):
    return np.asarray(im.resize((im.size[0] // 2, im.size[1] // 2), Image.LANCZOS), np.float32) / 255


def cadran(titre, valeur, mini=0, maxi=10, rouge=(8, 10), graine=0, n=160, fond=(.93, .90, .80)):
    im, d = _im(n, n, fond)
    c, R = n, n * .93
    A = lambda v: math.radians(135 + 270 * (v - mini) / (maxi - mini))
    P = lambda a, r: (c + r * math.cos(a), c + r * math.sin(a))
    d.arc((c - R * .93, c - R * .93, c + R * .93, c + R * .93), 135 + 270 * (rouge[0] - mini) / (maxi - mini), 135 + 270 * (rouge[1] - mini) / (maxi - mini), (190, 30, 20), int(n * .06))
    f = ImageFont.truetype(GRAS, int(n * .17))
    for k in range(51):
        v = mini + (maxi - mini) * k / 50
        g = k % 5 == 0
        d.line([P(A(v), R * .92), P(A(v), R * (.76 if g else .84))], (20, 20, 22), int(n * (.022 if g else .011)))
        if k % 10 == 0:
            d.text(P(A(v), R * .60), "%g" % v, (20, 20, 22), f, anchor="mm")
    d.text((c, c + R * .52), titre, (40, 40, 44), ImageFont.truetype(GRAS, int(n * .12)), anchor="mm")
    a = A(valeur)
    d.polygon([P(a, R * .80), P(a + 1.57, n * .035), P(a + 3.14, R * .18), P(a - 1.57, n * .035)], (175, 25, 18))
    d.ellipse((c - n * .07, c - n * .07, c + n * .07, c + n * .07), (25, 25, 28))
    return _fin(im)


def radar(n=300):
    im, d = _im(n, n, (.005, .035, .03))
    r = np.random.default_rng(4)
    c = n
    for k in range(1, 5):
        q = n * .235 * k
        d.ellipse((c - q, c - q, c + q, c + q), outline=(10, 105, 70), width=3)
    for a in range(0, 360, 30):
        t = math.radians(a)
        d.line((c, c, c + n * .95 * math.cos(t), c + n * .95 * math.sin(t)), (6, 60, 44), 2)
    for k in range(46):                                               # traîne du balayage
        t = math.radians(-52 - k * .9)
        d.line((c, c, c + n * .94 * math.cos(t), c + n * .94 * math.sin(t)), (int(10 + 0 * k), int(170 - 3.2 * k), int(110 - 2 * k)), 5)
    t0 = 0
    for k in range(420):                                              # la côte
        t = math.radians(20 + k * .42)
        q = n * (.62 + .10 * math.sin(k * .05) + .05 * math.sin(k * .17 + 1) + r.normal(0, .012))
        for w in range(3):
            q2 = q + r.uniform(0, n * .14)
            x, y = c + q2 * math.cos(t), c + q2 * math.sin(t)
            d.ellipse((x - 4, y - 4, x + 4, y + 4), (70, 235, 140) if w == 0 else (22, 130, 84))
    for x, y in ((.3, -.35), (-.42, -.2), (-.15, .3), (.55, -.62)):
        d.ellipse((c + x * n - 9, c + y * n - 6, c + x * n + 9, c + y * n + 6), (120, 255, 180))
    f = ImageFont.truetype(GRAS, int(n * .075))
    for s, p, a in (("6 NM", (.06, .06), "lm"), ("HDG 184", (1.94, .06), "rm"), ("SPD 07.2", (.06, 1.94), "lm"), ("GAIN 62", (1.94, 1.94), "rm")):
        d.text((p[0] * n, p[1] * n), s, (90, 240, 160), f, anchor=a)
    return _fin(im)


def sondeur(l=300, h=210):
    im, d = _im(l, h, (.05, .025, .0))
    r = np.random.default_rng(9)
    y = h * 1.2
    for x in range(0, 2 * l, 2):
        y += r.normal(0, 3.2) + (h * 1.25 - y) * .02
        d.line((x, y, x, 2 * h), (150, 70, 8), 2)
        d.line((x, y - 5, x, y + 3), (255, 190, 60), 3)
        if r.random() < .10:
            q = r.uniform(h * .3, y - 20)
            d.ellipse((x - 5, q - 3, x + 5, q + 3), (210, 120, 25))
    f = ImageFont.truetype(GRAS, int(h * .16))
    d.text((l * .06, h * .16), "36.4 m", (255, 190, 70), f, anchor="lm")
    d.text((l * 1.94, h * .16), "SONDE", (200, 120, 30), ImageFont.truetype(GRAS, int(h * .11)), anchor="rm")
    return _fin(im)


def texte_ecran(lignes, l=260, h=170, fond=(.0, .03, .06), c=(110, 200, 255)):
    im, d = _im(l, h, fond)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", int(h * 2 / (len(lignes) + 1.6)))
    for k, s in enumerate(lignes):
        d.text((l * .08, h * 2 * (k + .9) / (len(lignes) + .8)), s, c if k else (255, 255, 255), f, anchor="lm")
    return _fin(im)


def etiquette(s, l=120, h=26, fond=(.06, .06, .065), c=(235, 230, 215)):
    im, d = _im(l, h, fond)
    d.text((l, h), s, c, ImageFont.truetype(GRAS, int(h * 1.15)), anchor="mm")
    return _fin(im)


def console(nom="console", sorte=0):
    """Pupitre de passerelle, 2,2 × 0,95, panneau incliné vers le timonier (face vers +z) ; milieu en x = 0, avant du panneau en z = +0,42."""
    neuf(20 + sorte)
    v, noir, b, a, la = peinture("v", (.16, .33, .30), .38, .9, .85, 1.2), matiere("noir", "Plastic012A", .35, (.045, .047, .05), grain=.8, rug=.5, bosse=.5, crasse=.5), bois("b", (.56, .25, .12), .9, .7), acier(), laiton(rug=.28)
    L = Leger(210)
    W, y0, y1, z0, z1 = 1.10, .86, 1.24, -.44, .42                    # panneau : bas (y0, z1), haut (y1, z0)
    boite((-W, .10, -.42), (W, y0 - .02, .36), v, .012, 3)
    boite((-W + .02, 0, -.40), (W - .02, .11, .30), noir, .004)
    for k in range(3):                                                # portes de visite
        x = -W + .05 + k * .7167
        boite((x, .17, .352), (x + .667, .76, .374), v, .012, 3)
        boite((x + .05, .22, .370), (x + .617, .71, .379), v, .010, 3)
        cylindre((x + .60, .47, .372), (x + .60, .47, .392), .017, a, 20)
        boite((x + .585, .462, .388), (x + .615, .478, .398), a, .004)
        for q in range(5):
            boite((x + .18, .27 + q * .03, .377), (x + .48, .282 + q * .03, .3815), noir, .002)
    n = np.array([0, z0 - z1, -(y0 - y1)])
    dv = np.array([0, y1 - y0, z0 - z1])
    lp = np.linalg.norm(dv)
    ev, eu = dv / lp, np.array([1.0, 0, 0])
    en = np.cross(eu, ev)
    O = np.array([0, y0, z1])
    P = lambda x, t, h=0.0: O + eu * x + ev * t + en * h                # x : -1,1..1,1 ; t : 0 (bas)..lp (haut) ; h : relief
    ang = math.degrees(math.atan2(y1 - y0, z1 - z0))

    def bloc(x0, t0, x1, t1, h0, h1, m, bi=.006, seg=2):
        c = P((x0 + x1) / 2, (t0 + t1) / 2, (h0 + h1) / 2)
        l, t, h = abs(x1 - x0) / 2, abs(t1 - t0) / 2, abs(h1 - h0) / 2
        return boite(c - (l, h, t), c + (l, h, t), m, bi, seg, rot=("x", ang))
    bloc(-W, 0, W, lp, -.05, 0, v, .010, 3)
    boite((-W, y0 - .05, z1 - .06), (W, y0 + .012, z1 + .045), b, .024, 4)      # main courante de bois verni
    for x in (-W + .10, 0, W - .10):
        vis((x, y0 + .013, z1), (0, 1, 0), .012, la)
    boite((-W, .84, z0 - .01), (W, y1 + .02, z0 + .03), b, .012, 3)
    boite((-W, .10, z0 - .0), (W, .86, z0 + .04), v, .008)
    for x in (-W + .012, W - .012):                                   # joues
        me = [(x, .84, z1), (x, .84, z0), (x, y1, z0), (x, y0, z1)]
        boite((x - .012, .84, z0), (x + .012, .87, z1), v, .004)
        q = np.array([[(x, y1 + .004, z0), (x, y0 + .004, z1)], [(x, .80, z0), (x, .80, z1)]])
        drap(q if x < 0 else q[:, ::-1], v, epaisseur=.018, subdiv=0)

    def ecran(x, t, l, h, im, c=noir):
        bloc(x - l / 2 - .035, t - h / 2 - .035, x + l / 2 + .035, t + h / 2 + .035, 0, .022, c, .012, 3)
        bloc(x - l / 2 - .006, t - h / 2 - .006, x + l / 2 + .006, t + h / 2 + .006, .010, .0235, unie("bz%f" % x, (.01, .01, .012), .3), .003)
        plaque(P(x, t, .0245), eu, ev, l, h, image_plate("e%f" % x, im, .08, 1.0))
        for i in (-1, 1):
            for j in (-1, 1):
                vis(P(x + i * (l / 2 + .022), t + j * (h / 2 + .022), .022), en, .007, a)

    def jauge(x, t, r, im):
        c = P(x, t)
        cylindre(c, c + en * .020, r + .014, la, 40, biseau=.005)
        cylindre(c + en * .019, c + en * .0205, r, unie("j%f%f" % (x, t), (.02, .02, .02), .5), 40, biseau=0)
        # cadran rond : image sur un carré, coins cachés par la couronne
        import bpy
        o = plaque(P(x, t, .0212), eu, ev, 2 * r, 2 * r, image_plate("c%f%f" % (x, t), im, .25))
        me = o.data
        # disque : on découpe le carré en 24 côtés
        me.clear_geometry()
        k = 28
        V = [B(P(x + r * math.cos(6.2832 * i / k), t + r * math.sin(6.2832 * i / k), .0212)) for i in range(k)]
        me.from_pydata(V, [], [tuple(range(k))])
        uv = me.uv_layers.new(name="u")
        for i, li in enumerate(me.polygons[0].loop_indices):
            uv.data[li].uv = (.5 + .5 * math.cos(6.2832 * i / k), .5 + .5 * math.sin(6.2832 * i / k))
        tore(P(x, t, .021), en, r + .002, .006, la, 40, 8)

    def bouton(x, t, c, allume=True, r=.013):
        q = P(x, t)
        cylindre(q, q + en * .008, r + .006, a, 20, biseau=.002)
        cylindre(q + en * .006, q + en * .020, r, unie("bt%f%f" % (x, t), c, .25, lueur=.8 if allume else 0), 20, biseau=.004)

    def molette(x, t, r=.024):
        q = P(x, t)
        cylindre(q, q + en * .006, r + .010, a, 28, biseau=.002)
        cylindre(q + en * .005, q + en * .030, r, noir, 24, r2=r * .86, biseau=.004)
        bloc(x - .002, t + .004, x + .002, t + r * .8, .029, .0315, unie("mo%f%f" % (x, t), (.95, .93, .85)), 0)

    def nom_(x, t, s, l=.12):
        plaque(P(x, t, .0015), eu, ev, l, l * .20, image_plate("n%f%f" % (x, t), etiquette(s), .5))

    def interrupteur(x, t, haut=True):
        q = P(x, t)
        cylindre(q, q + en * .006, .012, a, 6, biseau=.001)
        cylindre(q + en * .004, q + en * .036 + ev * (.012 if haut else -.012), .0045, a, 12, r2=.007, biseau=.002)

    def manette(x, t, c, pos):
        bloc(x - .035, t - .16, x + .035, t + .16, 0, .012, noir, .008, 3)
        bloc(x - .007, t - .13, x + .007, t + .13, .010, .013, unie("f%f" % x, (.0, .0, .0), .9), .002)
        q = P(x, t + pos)
        e = q + en * .15 + ev * pos * .5
        cylindre(q, e, .009, a, 16)
        import bpy
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=.030, location=B(e))
        bpy.context.object.data.materials.append(unie("m%f" % x, c, .22))
        for f in bpy.context.object.data.polygons:
            f.use_smooth = True
        L.tube(q, e, .012, 6)
        L.boite(e - (.026, .026, .026), e + (.026, .026, .026))
        for k in range(9):
            bloc(x + .020, t - .12 + k * .03 - .001, x + .031, t - .12 + k * .03 + .001, .0115, .0128, unie("g%f%d" % (x, k), (.9, .88, .8)), 0)
    R, V, J, Bl, Bb = (.95, .10, .05), (.15, .85, .25), (1.0, .66, .10), (.92, .92, .86), (.15, .45, .95)
    if sorte == 0:
        ecran(-.70, .50, .46, .46, radar())
        ecran(-.12, .60, .40, .28, sondeur())
        for k, (t, x) in enumerate((("TR/MIN", .30), ("BARRE", .56), ("BAR", .82))):
            jauge(x, .66, .098, cadran(t, (6.3, 4.6, 7.2)[k], 0, 10, (8, 10)))
            nom_(x, .505, ("MACHINE", "GOUVERNAIL", "HUILE")[k], .16)
        for k in range(8):
            bouton(-.33 + k * .062, .34, (R, V, V, J, V, Bl, V, R)[k])
            interrupteur(-.33 + k * .062, .255, k % 3 != 1)
        nom_(-.12, .405, "FEUX DE NAVIGATION", .24)
        for k in range(3):
            molette(-.88 + k * .11, .165)
        nom_(-.77, .10, "RADAR", .12)
        molette(-.55, .165, .034)
        manette(.36, .24, (.75, .06, .04), .07)
        manette(.50, .24, (.75, .06, .04), .03)
        nom_(.43, .055, "MACHINES", .15)
        for k in range(4):
            bouton(.68 + k * .085, .33, (Bb, Bb, V, R)[k], r=.018)
            nom_(.68 + k * .085, .285, ("VHF", "GPS", "POMPE", "ALARME")[k], .072)
        bloc(.64, .08, .98, .22, 0, .020, noir, .010, 3)               # combiné radio
        for k in range(9):
            bloc(.665 + k * .012, .10, .670 + k * .012, .20, .019, .0215, unie("gr%d" % k, (0, 0, 0), .9), 0)
        plaque(P(.86, .175, .0208), eu, ev, .16, .05, image_plate("lcd", texte_ecran(["CH 16"], 160, 50, (.45, .62, .30), (20, 40, 15)), .2, .6))
        for k in range(5):
            bouton(.80 + k * .034, .115, (.75, .75, .72), False, .009)
    else:
        for k in range(4):
            jauge(-.90 + k * .235, .66, .092, cadran(("TEMP", "EAU", "VOLT", "AMP")[k], (4.2, 6.6, 7.0, 3.1)[k], 0, 10, (8.5, 10)))
            jauge(-.90 + k * .235, .42, .092, cadran(("AIR", "GASOIL", "HUILE", "VIDE")[k], (7.8, 3.6, 5.5, 2.2)[k], 0, 10, (0, 2) if k == 1 else (8.5, 10)))
        ecran(.38, .54, .46, .34, texte_ecran(["BELCOURT", "44.02 N 012.6 W", "CAP 184  7.2 N", "CALE 1 VERR.", "CALE 2 OUVERTE"], 300, 220))
        for k in range(3):
            molette(.76 + k * .10, .66)
            bouton(.76 + k * .10, .56, (J, V, R)[k], r=.017)
        for i in range(2):
            for k in range(12):
                (bouton if i else interrupteur)(-.94 + k * .078, .215 - .10 * i, *(((R, V, J, V, V, Bl)[k % 6],) if i else ()))
        nom_(-.50, .275, "TABLEAU DES POMPES", .26)
        manette(.40, .20, (.05, .05, .05), -.05)
        manette(.56, .20, (.05, .05, .05), .06)
        nom_(.48, .015, "PROPULSEUR", .17)
        bloc(.74, .10, 1.00, .42, 0, .006, image_plate("papier", np.asarray(_note()), .8), .001)
        bloc(.80, .40, .94, .44, .004, .020, a, .004)
    # modèle léger : socle, panneau, main courante, dossier
    L = Leger(140)
    L.boite((-W, 0, -.42), (W, y0 - .02, .37), sans="+y-y-z")
    L.face([P(-W, 0, .012), P(W, 0, .012), P(W, lp, .012), P(-W, lp, .012)])
    L.boite((-W, y0 - .05, z1 - .06), (W, y0 + .012, z1 + .045), sans="-z-x+x")
    L.boite((-W, .0, z0 - .01), (W, y1 + .02, z0 + .03), sans="-y+z-x+x")
    for s in (-1, 1):
        x = s * W
        q = [(x, .82, z1), (x, .82, z0), (x, y1, z0), (x, y0, z1)]
        L.face(q if s > 0 else [q[1], q[0], q[3], q[2]])
    cuire(L, SORTIE, nom, .05, lueur=True)


def _note():
    im, d = _im(120, 150, (.90, .87, .76))
    f = ImageFont.truetype(GRAS, 22)
    for k, s in enumerate(("QUART", "00-04  A.", "04-08  M.", "08-12  S.", "Vérifier", "cale avant !")):
        d.text((24, 40 + k * 42), s, (150, 30, 20) if k == 5 else (40, 45, 70), f, anchor="lm")
    return _fin(im)


def console2():
    console("console2", 1)


def siege():
    """Fauteuil du commandant : cuir rouge sombre craquelé, accoudoirs, pied d'acier ; assis face à -z."""
    neuf(31)
    cu, a, n = matiere("cuir", "Leather037", .45, (.52, .12, .07), grain=.7, rug=.36, bosse=.8, crasse=.85, crasse_d=.06, bruit=.09, bruit_t=.25, usure=.35, usure_c=(.62, .30, .18), usure_metal=0), acier("a", (.72, .72, .70), .24), matiere("n", "Plastic012A", .3, (.05, .05, .05), grain=.8, rug=.5, bosse=.5)
    L = Leger(140)
    cylindre((0, 0, 0), (0, .035, 0), .27, a, 48, biseau=.012)
    cylindre((0, .03, 0), (0, .42, 0), .045, a, 32)
    cylindre((0, .06, 0), (0, .22, 0), .062, n, 32)
    L.tube((0, 0, 0), (0, .036, 0), .27, 18, bouts="q").tube((0, .03, 0), (0, .42, 0), .05, 8)
    boite((-.27, .40, -.26), (.27, .44, .26), n, .012)
    boite((-.29, .43, -.30), (.29, .56, .25), cu, .055, 5)
    L.boite((-.29, .40, -.30), (.29, .56, .25))
    for x in (-.14, 0, .14):                                          # coutures de l'assise
        tuyau([(x, .5585, -.27), (x, .561, 0), (x, .5585, .22)], .0045, n)
    K = [((-.27, .52, .20), (.27, 1.20, .31), .055), ((-.20, 1.17, .205), (.20, 1.36, .295), .045)]
    p0 = np.array([0, .52, .25])
    c, s = math.cos(math.radians(9)), math.sin(math.radians(9))
    R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    for p, q, b in K:
        boite(p, q, cu, b, 5, rot=("x", 9), pivot=p0)
        for G, l, h in Leger().boite(p, q).L:
            L.grille((G - p0) @ R.T + p0)
    for x in (-.135, .135):
        T = [np.array((x, y, .197)) for y in (.60, .88, 1.16)]
        tuyau([R @ (t - p0) + p0 for t in T], .0045, n)
    for y in (.74, .98):
        for x in (-.20, -.07, .07, .20):
            vis(R @ (np.array((x, y, .200)) - p0) + p0, R @ np.array((0, 0, -1.0)), .013, cu)
    for x in (-.33, .33):                                             # accoudoirs
        boite((x - .045, .70, -.22), (x + .045, .755, .22), cu, .024, 4)
        tuyau([(x, .70, -.15), (x, .52, -.13), (x * .88, .43, -.10)], .013, a)
        tuyau([(x, .70, .16), (x, .52, .14), (x * .88, .43, .12)], .013, a)
        L.boite((x - .045, .70, -.22), (x + .045, .755, .22))
        L.tube((x * .9, .43, -.10), (x, .70, -.15), .014, 5).tube((x * .9, .43, .12), (x, .70, .16), .014, 5)
    cuire(L, SORTIE, "siege", .045)


def baie():
    """Fenêtre de passerelle, 1,55 × 1,7 (montants compris), vue de dedans (+z) : joint noir, vis, essuie-glace dehors."""
    neuf(32)
    p, n, a = peinture("p", (.84, .78, .62), .4, .9, .85, 1.4), matiere("n", "Plastic012A", .2, (.03, .03, .032), grain=.6, rug=.6, bosse=.4), acier()
    W, H, e, r = 1.55, 1.70, .10, .06
    for q in (((0, 0), (e, H)), ((W - e, 0), (W, H)), ((e, 0), (W - e, e)), ((e, H - e), (W - e, H))):
        boite((*q[0], -.06), (*q[1], .06), p, .012, 3)
    for q in (((e, e), (e + .025, H - e)), ((W - e - .025, e), (W - e, H - e)), ((e + .025, e), (W - e - .025, e + .025)), ((e + .025, H - e - .025), (W - e - .025, H - e))):
        boite((*q[0], -.045), (*q[1], .045), n, .010, 3)
    for x in (.05, W - .05):
        for y in np.arange(.08, H, .19):
            vis((x, y, .061), (0, 0, 1), .010, a)
    for x in np.arange(.24, W - .1, .27):
        for y in (.05, H - .05):
            vis((x, y, .061), (0, 0, 1), .010, a)
    boite((.70, .10, -.075), (.84, .16, -.05), a, .008)
    tuyau([(.77, .13, -.075), (.95, .60, -.075), (1.12, 1.02, -.075)], .007, n)
    boite((1.10, .72, -.075), (1.125, 1.38, -.062), n, .004, rot=("z", 6))
    L = Leger(130)
    for (x0, y0), (x1, y1) in (((0, 0), (e + .025, H)), ((W - e - .025, 0), (W, H)), ((e + .025, 0), (W - e - .025, e + .025)), ((e + .025, H - e - .025), (W - e - .025, H))):
        L.boite((x0, y0, -.06), (x1, y1, .06), sans="")
    L.boite((1.10, .72, -.075), (1.125, 1.38, -.062))
    L.tube((.77, .13, -.072), (1.12, 1.02, -.072), .008, 4)
    cuire(L, SORTIE, "baie", .03)


def lambris():
    """Allège de la passerelle : bois verni en panneaux, plinthe de laiton (2 × 1,05)."""
    neuf(33)
    b, b2, la, n = bois("b", (.56, .25, .12), 1.0, .7), bois("b2", (.64, .31, .15), .8, .8), laiton(), unie("n", (.02, .015, .01), .9)
    boite((-.2, -.2, -.08), (2.2, 1.3, -.03), n, 0)
    boite((-.2, .97, -.04), (2.2, 1.3, .012), b, .012, 3)
    boite((-.2, .955, -.04), (2.2, .972, .016), la, .003)
    boite((-.2, -.2, -.04), (2.2, .12, .010), b, .008)
    boite((-.2, .115, -.04), (2.2, .130, .014), la, .003)
    for k in range(-1, 3):
        boite((k - .045, .12, -.04), (k + .045, .965, .006), b, .008)
        boite((k + .055, .135, -.04), (k + .945, .955, -.008), b, .006)
        boite((k + .10, .185, -.02), (k + .90, .905, .004), b2, .020, 4)
    L = Leger(150).face([(0, 0, 0), (2, 0, 0), (2, 1.05, 0), (0, 1.05, 0)])
    cuire(L, SORTIE, "lambris", .05)


def barre():
    """Barre à roue de bois verni et de laiton sur sa colonne ; le timonier est en +z."""
    neuf(34)
    b, la, v = bois("b", (.55, .25, .11), .8, .8), laiton(rug=.25), peinture("v", (.16, .33, .30), .38, .9, .85, 1.2)
    boite((-.20, 0, -.17), (.20, .06, .17), v, .012, 3)
    boite((-.15, .05, -.12), (.15, 1.02, .10), v, .03, 4)
    boite((-.18, 1.0, -.15), (.18, 1.045, .13), b, .014, 3)
    cylindre((0, 1.045, -.01), (0, 1.075, -.01), .105, la, 40, biseau=.006)
    import bpy
    d = plaque((0, 1.0765, -.01), (1, 0, 0), (0, 0, -1), .18, .18, image_plate("compas", _rose(), .2))
    c = np.array([0, .82, .20])
    cylindre((0, .82, .09), (0, .82, .27), .042, la, 28, biseau=.008)
    tore(c, (0, 0, 1), .30, .024, b, 64, 14)
    tore(c, (0, 0, 1), .30, .008, la, 64, 8)
    L = Leger(150)
    L.boite((-.20, 0, -.17), (.20, .06, .17), sans="-y").boite((-.15, .05, -.12), (.15, 1.0, .10), sans="+y-y").boite((-.18, 1.0, -.15), (.18, 1.045, .13)).tube((0, 1.045, -.01), (0, 1.078, -.01), .11, 10, bouts="q")
    L.tube((0, .82, .09), (0, .82, .27), .045, 8, bouts="q")
    N = 18
    A = [2 * math.pi * k / N for k in range(N + 1)]
    for r0, r1, z0, z1 in ((.328, .328, .176, .224), (.272, .272, .224, .176), (.272, .328, .224, .224), (.328, .272, .176, .176)):
        L.grille([[c + (r1 * math.cos(t), r1 * math.sin(t), z1 - .20) for t in A], [c + (r0 * math.cos(t), r0 * math.sin(t), z0 - .20) for t in A]])
    for k in range(8):
        t = k * math.pi / 4 + .2
        e = np.array([math.cos(t), math.sin(t), 0])
        cylindre(c + e * .03, c + e * .30, .013, b, 16, r2=.017)
        cylindre(c + e * .31, c + e * .43, .013, b, 16, r2=.020, biseau=.006)
        L.tube(c + e * .03, c + e * .28, .016, 5).tube(c + e * .32, c + e * .43, .018, 6, bouts="q")
    cuire(L, SORTIE, "barre", .035)


def _rose(n=200):
    im, d = _im(n, n, (.92, .89, .78))
    f = ImageFont.truetype(GRAS, int(n * .22))
    for k in range(72):
        t = math.radians(k * 5)
        q = .80 if k % 6 else .70
        d.line([(n + n * .92 * math.cos(t), n + n * .92 * math.sin(t)), (n + n * q * math.cos(t), n + n * q * math.sin(t))], (25, 25, 30), 3 if k % 6 else 6)
    for s, a in (("N", -90), ("E", 0), ("S", 90), ("W", 180)):
        t = math.radians(a)
        d.text((n + n * .52 * math.cos(t), n + n * .52 * math.sin(t)), s, (180, 25, 20) if s == "N" else (25, 25, 30), f, anchor="mm")
    d.polygon([(n, n * .30), (n + n * .07, n), (n - n * .07, n)], (180, 25, 20))
    d.polygon([(n, n * 1.70), (n + n * .07, n), (n - n * .07, n)], (40, 50, 80))
    return _fin(im)


def transmetteur():
    """Transmetteur d'ordres aux machines : colonne et cadran de laiton."""
    neuf(35)
    la, b = laiton(rug=.24), bois("b", (.55, .25, .11), .8, .8)
    cylindre((0, 0, 0), (0, .05, 0), .16, la, 48, biseau=.012)
    cylindre((0, .05, 0), (0, .86, 0), .062, la, 40, r2=.050)
    for y in (.10, .45, .82):
        tore((0, y, 0), (0, 1, 0), .062 - .012 * y, .010, la)
    cylindre((-.07, 1.03, 0), (.07, 1.03, 0), .20, la, 56, biseau=.014)
    im, d = _im(260, 260, (.90, .86, .72))
    n = 260
    f = ImageFont.truetype(GRAS, 30)
    for k, s in enumerate(("STOP", "LENTE", "DEMI", "TOUTE", "", "TOUTE", "DEMI", "LENTE")):
        t = math.radians(-90 + k * 45)
        if s:
            d.pieslice((n * .10, n * .10, n * 1.90, n * 1.90), -90 + k * 45 - 21, -90 + k * 45 + 21, (178, 40, 26) if k == 0 else (36, 92, 62) if k < 4 else (44, 70, 110))
            d.text((n + n * .62 * math.cos(t), n + n * .62 * math.sin(t)), s, (245, 240, 220), f, anchor="mm")
    d.ellipse((n * .66, n * .66, n * 1.34, n * 1.34), (225, 214, 178))
    im = _fin(im)
    m = image_plate("cad", im, .2)
    for s in (-1, 1):
        plaque((s * .0715, 1.03, 0), (0, 0, -s), (0, 1, 0), .30, .30, m)
        tore((s * .072, 1.03, 0), (1, 0, 0), .165, .014, la, 56, 10)
        t = .75
        cylindre((s * .085, 1.03, 0), (s * .085, 1.03 + .27 * math.cos(t), s * .27 * math.sin(t)), .012, la, 16)
        cylindre((s * .085, 1.03 + .26 * math.cos(t), s * .26 * math.sin(t)), (s * .085, 1.03 + .36 * math.cos(t), s * .36 * math.sin(t)), .018, b, 20, biseau=.006)
    L = Leger(150).tube((0, 0, 0), (0, .05, 0), .165, 12, bouts="q").tube((0, .05, 0), (0, .86, 0), .066, 8, r2=.056).tube((-.078, 1.03, 0), (.078, 1.03, 0), .20, 16, bouts="pq")
    for s in (-1, 1):
        t = .75
        L.tube((s * .085, 1.03, 0), (s * .085, 1.03 + .36 * math.cos(t), s * .36 * math.sin(t)), .018, 5, bouts="q")
    cuire(L, SORTIE, "transmetteur", .035)


def table_cartes():
    """Meuble à cartes : tiroirs plats de bois verni, plateau, règle, compas (1,7 × 1,05 × 1,2 ; tiroirs vers +z)."""
    neuf(36)
    b, b2, la, n = bois("b", (.55, .25, .11), 1.0, .6), bois("b2", (.63, .31, .15), .8, .8), laiton(rug=.28), unie("n", (.02, .015, .01), .9)
    boite((-.85, 1.0, -.60), (.85, 1.05, .60), b2, .016, 3)
    boite((-.80, .08, -.55), (.80, 1.0, .53), b, .006)
    boite((-.76, 0, -.50), (.76, .09, .48), n, 0)
    for k in range(7):
        y = .115 + k * .124
        boite((-.755, y, .525), (.755, y + .112, .552), b2, .008, 3)
        for x in (-.42, .42):
            boite((x - .075, y + .035, .550), (x + .075, y + .078, .557), la, .004)
            tuyau([(x - .055, y + .055, .556), (x - .05, y + .035, .578), (x + .05, y + .035, .578), (x + .055, y + .055, .556)], .006, la)
        boite((-.05, y + .038, .550), (.05, y + .076, .5555), image_plate("e%d" % k, etiquette(("OUEST", "SUD", "EST", "NORD", "PORTS", "MAREES", "DIVERS")[k], 100, 38, (.86, .82, .70), (40, 40, 60)), .6), .002)
    im, d = _im(560, 380, (.90, .87, .76))
    r = np.random.default_rng(5)
    for k in range(29):
        d.line((k * 40, 0, k * 40, 760), (178, 172, 150), 2)
        if k < 20:
            d.line((0, k * 40, 1120, k * 40), (178, 172, 150), 2)
    A = np.linspace(0, 6.2832, 90)
    R = 210 + 40 * np.sin(A * 3 + 1) + 26 * np.sin(A * 5) + 16 * np.sin(A * 9 + 2) + r.normal(0, 6, 90)
    for q, c in ((74, (190, 214, 214)), (38, (160, 196, 204)), (0, (222, 190, 120))):
        d.polygon([(560 + (R[i] + q) * 1.25 * math.cos(A[i]), 385 + (R[i] + q) * .92 * math.sin(A[i])) for i in range(90)], c, (70, 62, 48) if q == 0 else None)
    for _ in range(90):
        x, y = r.uniform(20, 1100), r.uniform(20, 740)
        d.text((x, y), str(int(r.uniform(8, 60))), (96, 110, 130), ImageFont.truetype(GRAS, 15))
    d.line([(60, 690), (190, 560), (240, 420), (300, 200), (480, 110)], (190, 30, 20), 6)
    for x, y in ((190, 560), (240, 420), (300, 200)):
        d.ellipse((x - 9, y - 9, x + 9, y + 9), outline=(190, 30, 20), width=4)
    d.text((300, 60), "ILE DE BELCOURT", (60, 50, 40), ImageFont.truetype(GRAS, 34))
    plaque((-.08, 1.0525, -.02), (1, 0, 0), (0, 0, -1), 1.32, .90, image_plate("carte", _fin(im), .75))
    boite((.12, 1.053, .16), (.70, 1.061, .205), bois("rg", (.85, .66, .36), .5, .5), .002, rot=("y", 24))
    cylindre((-.44, 1.058, .28), (-.30, 1.066, .12), .005, la)
    cylindre((-.44, 1.058, .28), (-.24, 1.066, .22), .005, la)
    vis((-.44, 1.062, .28), (0, 1, 0), .013, la)
    cylindre((.72, 1.05, -.42), (.72, 1.15, -.42), .042, unie("tasse", (.86, .84, .78), .25), 32, r2=.045)
    cylindre((.72, 1.13, -.42), (.72, 1.151, -.42), .038, unie("cafe", (.09, .045, .02), .15), 32, biseau=0)
    L = Leger(140).boite((-.85, 1.0, -.60), (.85, 1.054, .60)).boite((-.80, 0, -.55), (.80, 1.0, .55), sans="+y-y")
    L.tube((.72, 1.05, -.42), (.72, 1.15, -.42), .046, 9, bouts="q")
    cuire(L, SORTIE, "table_cartes", .035)


def sol_marine():
    sol("sol_marine", (.06, .19, .36), 17)


def extincteur():
    neuf(37)
    r, n, la, a = peinture("r", (.78, .08, .05), .22, .7, .7, .6), matiere("n", "Plastic012A", .2, (.03, .03, .03), grain=.6, rug=.5, bosse=.4), laiton(rug=.28), acier()
    cylindre((0, .02, 0), (0, .47, 0), .085, r, 40, biseau=.02)
    import bpy
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=.085, location=B((0, .46, 0)))
    o = bpy.context.object
    o.scale = (1, 1, .62)
    o.data.materials.append(r)
    for f in o.data.polygons:
        f.use_smooth = True
    cylindre((0, 0, 0), (0, .035, 0), .088, n, 40, biseau=.006)
    cylindre((0, .50, 0), (0, .575, 0), .024, la, 24)
    boite((-.016, .57, -.02), (.016, .59, .10), a, .004)
    boite((-.016, .61, -.02), (.016, .625, .11), a, .004, rot=("x", 10))
    cylindre((-.024, .545, 0), (-.05, .545, 0), .016, la, 20)
    tuyau([(.02, .55, 0), (.09, .56, .02), (.115, .40, .03), (.105, .18, .02), (.10, .10, .02)], .011, n)
    cylindre((.10, .13, .02), (.10, .03, .02), .013, n, 16, r2=.024)
    im, d = _im(150, 200, (.93, .91, .84))
    d.rectangle((0, 0, 300, 70), (200, 30, 20))
    d.text((150, 36), "EXTINCTEUR", (255, 250, 240), ImageFont.truetype(GRAS, 38), anchor="mm")
    for k in range(3):
        d.rectangle((20, 100 + k * 95, 96, 176 + k * 95), (40, 60, 90))
        for q in range(3):
            d.rectangle((112, 108 + k * 95 + q * 24, 270 - q * 30, 118 + k * 95 + q * 24), (90, 92, 98))
    k = 14
    A = np.linspace(-.85, .85, k)
    me = bpy.data.meshes.new("et")
    V = [B((.0865 * math.sin(t), y, .0865 * math.cos(t))) for y in (.15, .38) for t in A]
    me.from_pydata(V, [], [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)])
    uv = me.uv_layers.new(name="u")
    for f in me.polygons:
        for li in f.loop_indices:
            v = me.loops[li].vertex_index
            uv.data[li].uv = ((v % k) / (k - 1), v // k)
    from atelier3d import lier
    lier(me, image_plate("et", _fin(im), .5))
    L = Leger(170).tube((0, 0, 0), (0, .46, 0), .087, 10).tube((0, .46, 0), (0, .53, 0), .083, 10, r2=.028).tube((0, .53, 0), (0, .59, 0), .026, 6, bouts="q")
    L.boite((-.018, .57, -.02), (.018, .64, .11)).tube((.112, .52, .03), (.10, .05, .02), .014, 5, r2=.022)
    cuire(L, SORTIE, "extincteur", .03)


def neon():
    """Réglette étanche à deux tubes sous son verre rayé (1,3 de long, plafond en y = 0, le long de x)."""
    neuf(43)
    p, a, noir = peinture("p", (.62, .66, .64), .45, .9, .9), acier(), unie("n", (.02, .02, .02), .9)
    v = unie("v", (1.0, .93, .74), .3, lueur=1.0)
    boite((-.65, -.055, -.14), (.65, 0, .14), p, .014, 3)
    for z in (-.055, .055):
        cylindre((-.60, -.085, z), (.60, -.085, z), .030, v, 20)
        for s in (-1, 1):
            cylindre((s * .60, -.085, z), (s * .635, -.085, z), .033, a, 20)
            boite((s * .625 - .02, -.10, z - .025), (s * .625 + .02, -.04, z + .025), noir, .003)
    for k in range(5):                                                # grille de fil
        x = -.52 + k * .26
        tuyau([(x, -.02, -.135), (x, -.135, -.09), (x, -.135, .09), (x, -.02, .135)], .0045, a)
    for z in (-.09, 0, .09):
        tuyau([(-.60, -.03, z), (-.60, -.135, z), (.60, -.135, z), (.60, -.03, z)], .0045, a)
    for x in (-.56, .56):
        for z in (-.105, .105):
            vis((x, -.055, z), (0, -1, 0), .010, a)
    L = Leger(150)
    L.boite((-.65, -.055, -.14), (.65, 0, .14), sans="+y")
    for z in (-.055, .055):
        L.tube((-.635, -.085, z), (.635, -.085, z), .032, 6)
    for k in range(3):
        x = -.52 + k * .52
        L.tube((x, -.135, -.09), (x, -.135, .09), .006, 3)
    cuire(L, SORTIE, "neon", .03, lueur=True)


def lampe_bureau():
    """Lampe de bureau de laiton à verre vert, allumée (posée en y = 0)."""
    neuf(40)
    la, v, e = laiton(rug=.24), matiere("vert", "Metal010", .4, (.03, .36, .19), grain=.12, rug=.12, bosse=0), unie("e", (1.0, .80, .48), .4, lueur=1.0)
    cylindre((0, 0, 0), (0, .018, 0), .085, la, 40, biseau=.006)
    cylindre((0, .018, 0), (0, .030, 0), .055, la, 40, r2=.030, biseau=.004)
    tuyau([(0, .02, 0), (0, .16, 0), (0, .30, -.01), (.0, .355, .03), (0, .35, .07)], .0075, la)
    for k, (z0, r0, z1, r1) in enumerate(((-.0, .030, .0, .030),)):
        cylindre((0, .365, .07), (0, .335, .07), .026, la, 28)
    n = 20
    c = lambda R, y: np.array([(R * 1.55 * math.cos(2 * math.pi * k / n), y, .07 + R * math.sin(2 * math.pi * k / n)) for k in range(n + 1)])
    G = np.array([c(.022, .352), c(.048, .345), c(.066, .318), c(.078, .272)])
    drap(G, v, epaisseur=.004, subdiv=2)
    drap(np.array([c(.079, .274), c(.081, .266)]), la, epaisseur=.004, subdiv=1)
    drap(np.array([c(.070, .286), c(.002, .290)]), e, subdiv=1)
    tuyau([(.02, .335, .07), (.02, .22, .07)], .0015, la)
    L = Leger(200).tube((0, 0, 0), (0, .022, 0), .086, 12, bouts="q").tube((0, .02, 0), (0, .30, -.01), .010, 5).tube((0, .30, -.01), (0, .352, .06), .010, 5)
    L.grille(np.array([c(.004, .356), c(.050, .347), c(.069, .320), c(.082, .266)])[:, ::2])
    L.grille(np.array([c(.079, .268), c(.004, .286)])[::-1][:, ::2][:, ::-1])
    cuire(L, SORTIE, "lampe_bureau", .02, lueur=True)


def livres():
    """Une rangée de livres et de classeurs, un couché dessus, une tasse (0,55 de long, dos vers +z)."""
    neuf(41)
    r = np.random.default_rng(6)
    C = [(.46, .10, .08), (.10, .22, .38), (.12, .34, .22), (.78, .66, .42), (.22, .20, .22), (.60, .30, .10), (.16, .30, .42)]
    x, la = -.275, laiton(rug=.35)
    L = Leger(190)
    pg = matiere("pg", "Fabric081C", .3, (.86, .80, .64), grain=.6, rug=.9, bosse=.5, crasse=.4)
    for k in range(9):
        l, h, p = r.uniform(.032, .062), r.uniform(.19, .27), r.uniform(.13, .165)
        c = matiere("l%d" % k, "Leather037", .25, C[int(r.integers(0, 7))], grain=.7, rug=.5, bosse=.5, crasse=.6, usure=.6, usure_c=(.72, .62, .46), usure_metal=0)
        boite((x, 0, .165 - p), (x + l, h, .165), c, .006, 3)
        boite((x + .004, .004, .160 - p), (x + l - .004, h - .003, .160), pg, .001)
        for y in (h * .16, h * .80):
            boite((x + .002, y, .164), (x + l - .002, y + .006, .1668), la, .001)
        if k % 2:
            boite((x + l * .2, h * .42, .164), (x + l * .8, h * .66, .1666), unie("t%d" % k, (.88, .82, .66), .7), .001)
        L.boite((x, 0, .165 - p), (x + l, h, .166), sans="-y")
        x += l + .003
    c = matiere("couche", "Leather037", .25, (.50, .12, .08), grain=.7, rug=.5, bosse=.5, crasse=.6, usure=.6, usure_c=(.72, .62, .46), usure_metal=0)
    boite((x + .015, 0, .03), (x + .17, .042, .245), c, .006, 3, rot=("y", 12))
    L.boite((x + .012, 0, .035), (x + .172, .043, .240), sans="-y")
    cuire(L, SORTIE, "livres3d", .02)


def tasse():
    neuf(42)
    e, k = matiere("e", "Plastic018A", .2, (.86, .82, .72), grain=.3, rug=.16, bosse=.05, crasse=.5, usure=.5, usure_c=(.12, .11, .10), usure_metal=0), unie("k", (.10, .045, .015), .1)
    cylindre((0, 0, 0), (0, .10, 0), .040, e, 36, r2=.043, biseau=.006)
    cylindre((0, .085, 0), (0, .1015, 0), .037, k, 36, biseau=0)
    tore((0, .1, 0), (0, 1, 0), .041, .003, matiere("b", "Metal010", .1, (.10, .22, .42), grain=.1, rug=.2, bosse=0), 40, 8)
    tuyau([(.040, .082, 0), (.068, .080, 0), (.072, .045, 0), (.041, .024, 0)], .0065, e)
    L = Leger(230).tube((0, 0, 0), (0, .10, 0), .042, 10, r2=.044, bouts="q").boite((.040, .02, -.007), (.076, .088, .007))
    cuire(L, SORTIE, "tasse", .02)


if __name__ == "__main__":
    for nom in sys.argv[2:]:
        globals()[nom]()
