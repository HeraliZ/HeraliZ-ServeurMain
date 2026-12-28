"""Varga, Mila et Le Guide : le personnage du créateur (leur apparence du fichier serveur), deux à cinq accessoires de métier, et cinq poses d'attente.

Les poses n'utilisent que les six articulations du modèle de joueur (tête, corps, deux bras, deux jambes) et le petit basculement du buste.
"""
from donnees import pnj
from perso import *


def plein(w, h, d, c, g=1, grain=.18, relief=0.):
    t = T(w, h, d)
    for z in t.zones:
        n = bruit(z, g, 1.4, 1.2, 2)
        z.c[:] = c
        z.c = z.c * (1 - grain / 2 + grain * n)[..., None]
        z.r += relief * n
    return t


CUIR, LAITON = c255(104, 68, 42), c255(214, 178, 104)


def poche_ceinture(os, x, y, z_, w, h, d, c, g, f=COTES | DESSUS):
    t = plein(w, h, d, c, g)
    z = t.tour
    z.r += rect(z, -50, 0, 50, h * .42, .03) * .10
    ombre(z, rect(z, -50, h * .42, 50, h * .42 + .14), .55)
    z.pose(rect(z, -.17, h * .26, .17, h * .42 + .1), LAITON)
    return bo(os, x, y, z_, w, h, d, t, f, nom="sacoche")


# ------------------------------------------------------------------------------------------------ Varga
def varga():
    B = personnage(pnj("varga"))
    B = [b for b in B if b.nom != "cheveux" or b.b[1] > -8.8]                                # la calotte passe sous le béret
    bord_, vert = c255(112, 30, 38), c255(66, 74, 48)
    t = plein(9.25, 1.25, 9.25, c255(34, 32, 34), 3)
    B.append(bo("head", -4.62, -8.7, -4.62, 9.24, .75, 9.24, t, COTES, nom="béret"))
    t = plein(9.75, 1.75, 9.5, bord_, 4, .25, .1)
    z = t.tour
    pli(z, 3, .9, 4, .1, 0, .12, .4); pli(z, -6, 1.0, 4, -.1, 0, .12, .4)
    i = cuire(t)
    f = i[AVANT]
    px(f, 16, 2, 9, 10, LAITON * .55); px(f, 17, 3, 7, 8, LAITON); px(f, 19, 4, 3, 6, np.clip(LAITON * 1.25, 0, 1)); px(f, 18, 6, 5, 2, LAITON * .6)
    B.append(Boite("head", -4.6, -10.1, -4.7, 9.75, 1.75, 9.5, faces=COTES | DESSUS | DESSOUS, img=i, piv=(0, -9, 0), r=(-.04, 0, .11), nom="béret"))
    # harnais et radio
    t = plein(8.375, 5.5, 4.75, c255(74, 72, 50), 8)
    z = t.tour
    for y in (.5, 1.25, 2.0):
        coutureh(z, y, -40, 40)
    for x in (-2.6, 0, 2.6):
        poche(z, x - 1.1, 2.4, x + 1.1, 5.2, .9, None, LAITON, k=.14)
    B.append(bo("body", -4.2, 4.6, -2.45, 8.4, 5.5, 4.9, t, COTES | DESSUS, nom="gilet"))
    t = plein(1.5, 4.75, 4.75, c255(74, 72, 50), 9)
    for x in (-3.4, 1.9):
        B.append(bo("body", x, -.15, -2.45, 1.5, 4.75, 4.9, t, AVANT | ARRIERE | DESSUS, nom="bretelle"))
    # capote d'officier jetée dans le dos
    t = plein(9.5, 17, .75, vert, 12, .16)
    draper(t, "torse", 13); z = t.tour
    for x in (-2.6, .2, 2.7):
        pli(z, 10.25 + x, 11, 7, 1.52, 0, .3, .55)
    couture(z, 10.25, 0, 17); ourlet(z, 17, 3, .6); ombre(z, doux(14, 17, z.y), .8)
    B.append(bo("body", -4.75, .3, 2.35, 9.5, 17, .75, t, TOUT, piv=(0, 0, 2.3), r=(.09, 0, 0), nom="capote"))
    t = plein(9.75, 1.75, 1.5, c255(58, 48, 40), 14, .5, .4)
    B.append(bo("body", -4.9, -.7, 1.55, 9.8, 1.7, 1.5, t, COTES | DESSUS, nom="col"))
    for s, os in ((-1, "right_arm"), (1, "left_arm")):
        t = plein(3.0, .5, 4.5, bord_, 15)
        t.dessus.pose(rect(t.dessus, -1.1, -1.4, 1.1, -.9), LAITON); t.dessus.pose(rect(t.dessus, -1.1, -2.4, 1.1, -1.9), LAITON); t.dessus.pose(rect(t.dessus, -1.1, -3.4, 1.1, -2.9), LAITON)
        B.append(bo(os, s * 1.0 - 1.5, -2.4, -2.25, 3.0, .5, 4.5, t, COTES | DESSUS, nom="épaulette"))
    return B


def talkie():
    t = plein(1.25, 2.5, 1, c255(46, 48, 50), 20)
    i = cuire(t)
    f = i[ARRIERE]
    for y in (3, 5, 7):
        px(f, 2, y, 6, 1, c255(20, 20, 22))
    for q in (AVANT, ARRIERE):
        px(i[q], 2, 11, 6, 4, c255(126, 196, 150))
    a = plein(.25, 2, .25, c255(30, 30, 32), 21)
    return [Boite("right_arm", -1.6, 9.0, -3.0, 1.25, 2.5, 1, img=i, piv=(-1, 10, -2), r=(1.45, 0, 0), nom="radio"),
            bo("right_arm", -1.55, 7.0, -2.9, .3, 2, .3, a, COTES, piv=(-1, 10, -2), r=(1.45, 0, 0), nom="antenne")]


def carte(os="left_arm", sg=1):
    t = plein(5, .25, 6, c255(214, 198, 152), 22, .12)
    i = cuire(t, pente=0)
    d = i[DESSUS]
    H, W = d.shape[:2]
    px(d, 3, 4, 22, 17, c255(150, 168, 104)); px(d, 9, 14, 23, 20, c255(164, 178, 116)); px(d, 0, 33, W, 9, c255(112, 154, 176))
    for x in range(4, W - 4):
        px(d, x, 22 + int(4 * np.sin(x / 5)), 1, 1, c255(176, 60, 46))
    px(d, 26, 12, 3, 3, c255(190, 40, 34)); px(d, W // 2, 0, 1, H, c255(168, 150, 108)); px(d, 0, H // 2, W, 1, c255(168, 150, 108))
    return [Boite(os, sg * 1.0 - 3.6 * (sg > 0) - 1.4 * (sg < 0), 9.6, -4.6, 5, .15, 6, img=i, piv=(sg * 1.0, 10, -1), r=(1.15, 0, 0), nom="carte")]


VARGA = [("Mains dans le dos", dict(pose={"right_arm": (.50, 0, -.32), "left_arm": (.50, 0, .32), "head": (.02, 0, 0)}), None),
         ("Il surveille le camp", dict(pose={"right_arm": (.50, 0, -.32), "left_arm": (.50, 0, .32), "head": (-.06, -.75, 0)}, buste=(0, -.12, 0)), None),
         ("Il parle à la radio", dict(pose={"right_arm": (-1.62, -.34, 0), "left_arm": (.10, 0, -.06), "head": (.10, .18, .06)}), talkie),
         ("Il étudie la carte", dict(pose={"right_arm": (-1.05, -.42, 0), "left_arm": (-1.0, .30, 0), "head": (.48, .06, 0)}, buste=(.07, 0, 0)), carte),
         ("Il désigne l'objectif", dict(pose={"right_arm": (-1.50, .40, 0), "left_arm": (.45, 0, .30), "head": (0, .55, 0)}, buste=(0, .10, 0)), None)]


# ------------------------------------------------------------------------------------------------ Mila
def mila():
    B = personnage(pnj("mila"))
    # foulard bordeaux
    t = plein(8.5, 1.75, 5, c255(128, 34, 46), 30, .2)
    for i in range(6):
        pli(t.tour, -10 + i * 4.2, .9, 2.4, .25 * (-1) ** i, 0, .22, .28)
    B.append(bo("body", -4.2, -.75, -2.6, 8.4, 1.75, 5.1, t, COTES | DESSUS, nom="foulard"))
    t = plein(2.25, 3.5, .5, c255(128, 34, 46), 31, .2)
    pli(t.tour, 0, 1.5, 3, 1.4, 0, .2, .3); t.tour.a[:] = (t.tour.y < 3.0 + .4 * np.sin(t.tour.x * 6))
    B.append(bo("body", .8, .6, -2.95, 2.1, 3.5, .45, t, AVANT | DROITE | GAUCHE, r=(0, 0, -.14), piv=(1.5, .6, -2.8), nom="foulard"))
    # lunettes de joaillier relevées sur le front
    t = plein(9, .75, 9, CUIR * .8, 32)
    B.append(bo("head", -4.5, -7.35, -4.5, 9, .75, 9, t, COTES, r=(-.05, 0, 0), nom="sangle"))
    t = plein(2, 2, 1, LAITON * .9, 33, .1)
    i = cuire(t)
    f = i[AVANT]
    px(f, 3, 3, 10, 10, c255(40, 60, 66)); px(f, 4, 4, 8, 8, c255(96, 176, 178)); px(f, 5, 5, 3, 3, c255(214, 246, 240)); px(f, 9, 10, 2, 1, c255(160, 220, 214))
    for x in (-2.7, .7):
        B.append(Boite("head", x, -8.0, -5.35, 2, 2, 1, faces=TOUT & ~ARRIERE, img=i, nom="loupe"))
    # bandoulière et sacoche à bijoux
    t = plein(1, 13, 4.75, CUIR, 34)
    coutureh(t.tour, 6, -40, 40)
    B.append(bo("body", -.5, -.6, -2.5, 1, 13.2, 5.0, t, AVANT | ARRIERE, piv=(0, 6, 0), r=(0, 0, .56), nom="bandoulière"))
    B.append(poche_ceinture("body", -5.4, 9.0, -1.9, 1.75, 3.75, 3.75, CUIR, 35))
    B.append(poche_ceinture("body", 1.6, 10.7, -3.0, 2.0, 1.75, .75, CUIR * .85, 36))
    # bagues et bracelets
    t = plein(3.875, .5, 3.875, LAITON, 37, .1)
    B.append(bo("right_arm", -2.95, 7.9, -1.95, 3.9, .5, 3.9, t, TOUT, nom="bracelet"))
    return B


def piece(haut):
    def f():
        t = plein(1.75, 1.75, .25, LAITON * 1.1, 40, .05)
        i = cuire(t)
        for q in (AVANT, ARRIERE):
            px(i[q], 2, 2, 10, 10, LAITON * .74); px(i[q], 3, 3, 8, 8, LAITON); px(i[q], 6, 4, 2, 6, np.clip(LAITON * 1.35, 0, 1))
            for a_, b_ in ((0, 0), (13, 0), (0, 13), (13, 13)):
                i[q][b_, a_, 3] = 0
        return [Boite("body", -6.4 - haut * .75, 3.6 - haut, -10.0, 1.75, 1.75, .25, img=i, piv=(-5.6 - haut * .75, 4.4 - haut, -9.9), r=(.25, .55, .2 + haut * .1), nom="pièce")]
    return f


def bijou():
    t = plein(1.25, 1.25, 1.25, c255(70, 170, 210), 41, .1)
    i = cuire(t)
    for q in i:
        px(i[q], 1, 1, 4, 4, c255(190, 240, 255)); px(i[q], 6, 6, 3, 3, c255(30, 96, 140))
    m = plein(1.75, .5, 1.75, LAITON, 42, .1)
    k = dict(piv=(-1, 9.4, -3), r=(1.42, 0, .1))
    return [Boite("right_arm", -1.8, 8.2, -4.1, 1.6, 1.6, 1.6, img=i, nom="bijou", **k), bo("right_arm", -2.0, 9.6, -4.3, 2.0, .5, 2.0, m, nom="bijou", **k)]


MILA = [("Elle fait sauter une pièce", dict(pose={"right_arm": (-1.02, .06, .05), "left_arm": (.12, 0, -.10), "head": (.22, .42, .04), "left_leg": (-.10, 0, -.04)}, buste=(0, .06, .03)), piece(0)),
        ("… et la suit des yeux", dict(pose={"right_arm": (-1.16, .06, .05), "left_arm": (.12, 0, -.10), "head": (-.28, .50, .04), "left_leg": (-.10, 0, -.04)}, buste=(0, .06, .03)), piece(7.5)),
        ("Elle examine un bijou", dict(pose={"right_arm": (-1.42, -.40, 0), "left_arm": (-.15, .1, .02), "head": (.24, .12, .12)}, buste=(.04, 0, 0)), bijou),
        ("Elle le range", dict(pose={"right_arm": (-.38, .10, .02), "left_arm": (.10, 0, -.06), "head": (.42, .50, 0)}, buste=(.05, .08, 0)), None),
        ("Elle invite à approcher", dict(pose={"right_arm": (.08, 0, .06), "left_arm": (-1.05, -.15, -.06), "head": (-.03, .10, -.09), "right_leg": (-.12, 0, .03)}, buste=(0, .08, -.03)), None)]


# ------------------------------------------------------------------------------------------------ Le Guide
def guide():
    B = personnage(pnj("guide"))
    feutre, toile_ = c255(112, 88, 58), c255(136, 108, 70)
    t = plein(12, .5, 12, feutre, 50, .2)
    z = t.dessus
    ombre(z, rect(z, -5, -11, 5, -1.4, .5), .72); ombre(t.dessous, np.ones_like(t.dessous.a), .62)
    B.append(bo("head", -6, -7.55, -6.2, 12, .5, 12, t, TOUT, r=(.03, 0, .03), piv=(0, -7, 0), nom="chapeau"))
    t = plein(8.75, 2.75, 8.75, feutre, 51, .2)
    z = t.tour
    z.pose(rect(z, -50, 1.8, 50, 2.75), c255(64, 40, 28)); ombre(z, rect(z, -50, 1.68, 50, 1.82), .6)
    z.pose(rect(z, 2.6, 1.0, 3.1, 2.6), c255(206, 196, 170)); z.pose(rect(z, 3.1, .5, 3.5, 2.4), c255(176, 60, 46))
    ombre(t.dessus, rect(t.dessus, -.7, -7.6, .7, -1.2, .4), .68)
    B.append(bo("head", -4.4, -10.2, -4.5, 8.8, 2.75, 8.8, t, COTES | DESSUS, r=(.03, 0, .03), piv=(0, -7, 0), nom="chapeau"))
    t = plein(8.75, 2, 5.25, c255(172, 72, 44), 52, .2)
    for i in range(6):
        pli(t.tour, -10 + i * 4.3, 1, 2.6, .3 * (-1) ** i, 0, .24, .3)
    B.append(bo("body", -4.3, -.7, -2.75, 8.6, 1.9, 5.3, t, COTES | DESSUS, nom="foulard"))
    # sac à dos et couverture roulée
    t = plein(7.5, 9, 3.5, toile_, 53, .2)
    z = t.tour
    draper(t, "torse", 54, .8)
    for x in (-1.9, 1.9):
        m = rect(z, 11 + x - .3, 0, 11 + x + .3, 9); z.pose(m, CUIR); z.r += m * .08; z.pose(rect(z, 11 + x - .35, 3.2, 11 + x + .35, 3.9), LAITON)
    poche(z, 11 - 2.6, 5.0, 11 + 2.6, 8.4, 1.1, None, None, k=.16)
    B.append(bo("body", -3.75, .8, 2.3, 7.5, 9, 3.5, t, TOUT & ~AVANT, nom="sac"))
    t = plein(9.5, 2.5, 2.5, c255(92, 104, 78), 55, .2)
    z = t.tour
    for x in (-2.6, 2.6, 9.4, 14.6):
        z.pose(rect(z, x - .35, 0, x + .35, 2.5), CUIR); t.dessus.pose(rect(t.dessus, x - .35, -9, x + .35, 9), CUIR)
    i = cuire(t)
    for q in (DROITE, GAUCHE):                                                             # bouts roulés en spirale
        for k in range(0, 9, 3):
            px(i[q], 1 + k, 1 + k, 18 - 2 * k, 18 - 2 * k, c255(60, 70, 52)); px(i[q], 2 + k, 2 + k, 16 - 2 * k, 16 - 2 * k, c255(120, 132, 100))
    B.append(Boite("body", -4.75, -1.9, 2.6, 9.5, 2.5, 2.5, faces=TOUT, img=i, nom="couverture"))
    t = plein(1.25, 9.5, 4.75, CUIR, 56)
    for x in (-3.1, 1.85):
        B.append(bo("body", x, .3, -2.55, 1.25, 9.5, 4.9, t, AVANT, nom="bretelle"))
    return B


def baton(rx, rz=0.):
    """Bâton de marche tenu droit, quelle que soit l'inclinaison du bras."""
    def f():
        t = plein(.75, 21, .75, c255(124, 88, 54), 60, .3)
        z = t.tour
        for y in (4, 9.5, 15):
            ombre(z, rect(z, -5, y, 5, y + .25), .6)
        z.pose(rect(z, -5, 5.6, 5, 8), c255(172, 72, 44))
        k = dict(piv=(-1, 9.2, -1.6), r=(-rx, 0, -rz))
        return [bo("right_arm", -1.4, -.8, -2.6, .75, 21, .75, t, nom="bâton", **k)]
    return f


def boussole():
    t = plein(2, .75, 2, LAITON, 61, .1)
    i = cuire(t, pente=0)
    d = i[DESSUS]
    px(d, 2, 2, 12, 12, c255(236, 230, 212)); px(d, 7, 3, 2, 5, c255(196, 44, 36)); px(d, 7, 8, 2, 5, c255(60, 70, 90)); px(d, 3, 7, 1, 2, c255(120, 110, 90)); px(d, 12, 7, 1, 2, c255(120, 110, 90))
    return [Boite("left_arm", -.25, 8.4, -3.5, 2.5, .75, 2.5, img=i, piv=(1, 9.0, -2.4), r=(.75, 0, 0), nom="boussole")]


def les(*f):
    return lambda: sum([g() for g in f], [])


GUIDE = [("Appuyé sur son bâton", dict(pose={"right_arm": (-.62, 0, .10), "left_arm": (.10, 0, -.06), "head": (.03, -.12, .06), "left_leg": (-.14, 0, 0)}, buste=(.05, 0, .04)), baton(-.62, .10)),
         ("Il salue l'arrivant", dict(pose={"right_arm": (-.62, 0, .10), "left_arm": (-.25, 0, -2.45), "head": (-.05, .18, -.06)}), baton(-.62, .10)),
         ("La main balance", dict(pose={"right_arm": (-.62, 0, .10), "left_arm": (-.25, 0, -2.90), "head": (-.05, .10, .08)}, buste=(0, 0, .03)), baton(-.62, .10)),
         ("Il regarde sa boussole", dict(pose={"right_arm": (-.62, 0, .10), "left_arm": (-1.02, .36, 0), "head": (.48, .10, 0)}, buste=(.05, 0, 0)), les(baton(-.62, .10), boussole)),
         ("Il montre le chemin", dict(pose={"right_arm": (-.62, 0, .10), "left_arm": (-1.40, -.45, 0), "head": (-.02, -.40, 0)}, buste=(0, -.08, 0)), baton(-.62, .10))]

PNJ = [("varga", "Commandant Varga", varga, VARGA), ("mila", "Mila", mila, MILA), ("guide", "Le Guide", guide, GUIDE)]
