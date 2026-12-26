"""Peau, plaies, sang, visage et mâchoire des zombies."""
from toile import *

SANG = c255(104, 12, 10)
SANG_SEC = c255(66, 11, 9)
CHAIR = c255(128, 34, 32)
OS = c255(206, 190, 150)


def peau(t, ton, g, marbre=0.5, veines=0.5, violet=c255(98, 70, 96), sombre=0.0):
    """Peau malade : ton de base, marbrures, veines sombres, pores ; tout le tour de la pièce."""
    for z in t.zones:
        n1, n2, n3 = bruit(z, g, .35, .35, 3), bruit(z, g + 1, .9, .9, 3), bruit(z, g + 2, 4, 4, 2)
        z.c[:] = np.asarray(ton) * (1 - sombre)
        z.pose(doux(.50, .80, n1), violet, .42 * marbre)
        z.pose(doux(.55, .85, n2), np.asarray(ton) * np.array([.72, .80, .62], np.float32), .55 * marbre)
        z.fonce(doux(.5, .15, n2), 1.12)
        z.c = z.c * (0.94 + .12 * n3)[..., None]
        v = np.abs(bruit(z, g + 5, .55, .42, 4, .55) - .5)
        v = doux(.020, .004, v) * doux(.42, .62, bruit(z, g + 7, .30, .30, 2))
        z.pose(v, c255(70, 62, 84), .62 * veines)
        z.r += .05 * n1 + .012 * n3


def sang(z, m, frais=.5, k=.92, tissu=False):
    """Pose du sang là où m vaut 1 : sec au cœur, plus rouge au bord, un peu brillant s'il est frais."""
    b = np.clip(m - flou(m, .22, z.boucle) * .75, 0, 1)
    c = SANG_SEC * (1 - frais) + SANG * frais
    if tissu:
        z.teinte(m, c255(150, 60, 55), .55)
    z.pose(m, c, k * (.80 if tissu else 1))
    z.pose(np.clip(b * 1.8, 0, 1) * m, c255(140, 18, 14), .45)
    z.b = np.maximum(z.b, m * .35 * frais)
    z.r += m * .02


def tache(z, x, y, r, g, coulures=0, long=2.0, plat=1.0, gouttes=.5):
    """Forme d'une éclaboussure localisée : tache déchiquetée, quelques gouttes autour, coulures vers le bas."""
    a, b = dx(z, x), (z.y - y) / plat
    d = np.hypot(a, b) / r + (bruit(z, g, .75 / r, .75 / r, 2, .5) - .5) * 1.5 + (bruit(z, g + 1, 2.2 / r, 2.2 / r, 3, .6) - .5) * 1.1
    m = bord((d - 1) * r * .5)
    if gouttes:
        n = bruit(z, g + 3, 2.4, 2.4, 1)
        e = np.hypot(a, b) / r
        m = np.maximum(m, doux(.80, .86, n) * doux(2.1, 1.1, e) * gouttes * 2 > .5)
    rg = np.random.default_rng(g)
    for _ in range(coulures):
        cx, l, w = x + rg.uniform(-.75, .75) * r, rg.uniform(.45, 1.0) * long, rg.uniform(.10, .20)
        m = np.maximum(m, trait(z, cx, y, cx + rg.uniform(-.1, .1), y + r * plat * .5 + l, w * 1.5, e1=w * 1.1))
        m = np.maximum(m, ellipse(z, cx, y + r * plat * .5 + l, w * .85, w * 1.2))
    return np.clip(m, 0, 1).astype(np.float32)


def coulees(z, x0, x1, y0, y1, n, g, ep=(.12, .34)):
    """Filets de sang qui descendent de y0 vers y1, de longueurs et de largeurs différentes."""
    rg = np.random.default_rng(g)
    m = np.zeros_like(z.a)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + rg.uniform(.1, .9)) / n
        l = y0 + (y1 - y0) * rg.uniform(.25, 1.0) ** 1.3
        w = rg.uniform(*ep)
        m = np.maximum(m, trait(z, x, y0, x + rg.uniform(-.10, .10), l, w * 1.25, .03, w))
        m = np.maximum(m, ellipse(z, x, l, w * .62, w * .9))
    return m


def plaie(z, x, y, rx, ry, g, ang=0.0, os=False):
    """Morsure ou entaille : bord de peau relevé, chair à vif, fond sombre, sang autour."""
    a = ellipse(z, x, y, rx * 1.45, ry * 1.45, ang, .35, .28, g, 1.2)
    z.pose(a, c255(96, 40, 52), .55)
    m = ellipse(z, x, y, rx, ry, ang, .06, .30, g, 1.4)
    z.pose(m, CHAIR)
    n = bruit(z, g + 4, 3.2, 1.6, 3)
    z.pose(m * doux(.45, .75, n), c255(158, 60, 50), .75)
    f = ellipse(z, x, y + ry * .1, rx * .62, ry * .55, ang, .12, .35, g + 1, 1.6)
    z.pose(f, c255(44, 8, 10), .85)
    if os:
        o = ellipse(z, x, y + ry * .05, rx * .42, ry * .24, ang, .05, .25, g + 2, 1.6)
        z.pose(o, OS, .95)
        z.r += o * .10
    z.r += (a - m) * .10 - m * .16
    z.b = np.maximum(z.b, m * .5)
    return m


def main(t, g, sale=.7, ongles=c255(58, 46, 40)):
    """Bas du bras : doigts, phalanges, ongles noirs, crasse et sang séché au bout."""
    z = t.tour
    b = doux(8.9, 11.6, z.y)
    z.pose(b, c255(70, 52, 46), .38 * sale)
    n = bruit(z, g, 1.2, 1.2, 3)
    z.pose(b * doux(.45, .62, n), SANG_SEC, .75 * sale)
    # quatre doigts devant et derrière, séparés par un creux
    for f in range(16):
        x = f + .0 - 2
        m = trait(z, x, 10.35, x, 12.4, .15, .10)
        z.fonce(m, .34)
        z.r -= m * .16
        on = rect(z, x + .28, 11.42, x + .72, 11.86, .06, .12)
        z.pose(on, ongles, .85)
        z.r += on * .05
        ph = trait(z, x + .2, 10.55, x + .8, 10.55, .12, .10)
        z.fonce(ph, .72)
    z.r += doux(10.3, 10.6, z.y) * .05
    d = t.dessous                                                # bout des doigts repliés : ce qu'on voit bras tendus
    p = 12 + 4 - d.y                                             # 0 au dos de la main... 4 devant
    av = d.y - 12                                                # profondeur depuis le devant
    d.fonce(np.ones_like(d.a), .82)
    paume = doux(2.0, 2.4, av)
    d.pose(paume, c255(92, 50, 46), .62)
    for f in range(4):
        x = f - 1.5
        dg = bord(np.maximum(np.abs(d.x - x) - .40, av - 2.15 - .12 * (f in (1, 2))), .10)
        d.fonce(np.clip(flou(dg, .12) * 1.6, 0, 1) * (1 - dg), .38)
        d.r += dg * .16
        on = rect(d, x - .24, 12 + 1.55, x + .24, 12 + 2.12, .05, .14)
        d.pose(on, ongles, .9)
        d.r += on * .04
        d.fonce(rect(d, x - .34, 12 + .98, x + .34, 12 + 1.06, .10), .74)
    n = bruit(d, g + 2, .9, .9, 3)
    sang(d, doux(.56, .66, n) * doux(.4, 1.6, av), .5, .85 * sale)


# ------------------------------------------------------------------------------------------------ visage
def visage(t, ton, g, oeil=("vif", "vif"), iris=c255(196, 190, 150), nez="nez", age=0.0, cernes=1.0, joue=None, sourcils=c255(52, 40, 32),
           bouche_sang=1.0, levres=c255(112, 62, 62), femme=False):
    """Tête complète (couche de base). x : 0 à 8 sur la face avant, vu de face (à gauche de l'image = sa droite)."""
    z = t.tour
    f = z.s - 8
    y = z.y
    ton = np.asarray(ton, np.float32)
    dev = doux(-.4, .5, f) * doux(8.4, 7.5, f)        # face avant
    # crâne : tempes creuses, pommettes, joues creusées, arcade
    for cx, sg in ((2.15, 1), (5.85, -1)):
        orb = ellipse(z, cx - 4, 3.72, 1.62, 1.30, 0, 1.0)
        z.pose(orb, c255(66, 40, 46), .60 * cernes)
        orb = ellipse(z, cx - 4, 3.72, 1.18, .92, 0, .6)
        z.pose(orb, c255(38, 22, 28), .72 * cernes)
        z.r -= orb * .34
        pom = ellipse(z, cx - 4 - sg * .55, 5.02, 1.05, .40, sg * .22, .55)
        z.fonce(pom, 1.20)
        z.r += pom * .16
        creu = ellipse(z, cx - 4 - sg * .72, 6.05, .75, 1.0, sg * .35, .9)
        z.fonce(creu, .58)
        z.r -= creu * .16
        tmp = ellipse(z, cx - 4 - sg * 1.75, 2.7, .55, 1.1, 0, .8)
        z.fonce(tmp, .74)
        arc = trait(z, cx - 4 - sg * 1.25, 2.72, cx - 4 + sg * 1.05, 3.02, .55, .45)
        z.fonce(arc, 1.14)
        z.r += arc * .20
    # rides du front et ride du lion
    for k, yy in enumerate((1.35, 1.95) if not femme else ()):
        m = trait(z, -2.3 + .3 * k, yy, 2.2, yy + .06, .10, .12)
        z.fonce(m, .80 - .25 * age)
        z.r -= m * (.05 + .08 * age)
    for sg in (-1, 1):
        m = trait(z, sg * .32, 2.35, sg * .42, 3.0, .12, .12)
        z.fonce(m, .62)
        m = trait(z, sg * 1.05, 4.75, sg * 1.75, 5.75, .16, .22)          # sillon du nez à la bouche
        z.fonce(m, .66)
    # yeux
    for i, (cx, sg) in enumerate(((-1.85, 1), (1.85, -1))):
        genre = oeil[i]
        if genre == "vide":
            m = ellipse(z, cx, 3.78, .92, .70, 0, .08, .16, g + i, 1.5)
            z.pose(m, c255(22, 6, 8))
            z.pose(ellipse(z, cx, 4.05, .70, .32, 0, .2), c255(96, 16, 16), .8)
            z.pose(tache(z, cx, 4.5, .42, g + 40 + i, 3, 2.1, 1.0, 0) * dev, SANG, .9)
            z.r -= m * .3
            continue
        ex = 1.75 * (1 if cx > 0 else -1)                                                           # calé sur les pixels : regard net
        o = ellipse(z, ex, 3.76, 1.02, .58, sg * .10, .05)
        blanc = {"vif": c255(240, 228, 180), "trouble": c255(226, 228, 220), "sang": c255(236, 184, 150)}[genre]
        z.pose(ellipse(z, ex, 3.80, 1.18, .76, sg * .10, .14), c255(84, 22, 26), .88)                # paupières rouges
        z.pose(o, blanc)
        z.pose(o * ellipse(z, ex - sg * .84, 3.84, .28, .5, 0, .3), c255(186, 74, 62), .55)
        z.pose(o * ellipse(z, ex + sg * .90, 3.84, .24, .5, 0, .3), c255(186, 74, 62), .50)
        z.pose(o * rect(z, ex - .5, 3.24, ex + .5, 4.1, .04, .22), np.asarray(iris) * .55)
        z.pose(o * rect(z, ex - .36, 3.30, ex + .36, 4.0, .08, .22), iris)
        z.pose(o * rect(z, ex - .25, 3.50, ex + .25, 4.0, .02, .10), c255(10, 6, 8))
        z.fonce(o * doux(3.50, 3.24, y), .52)                                                       # ombre de la paupière
        z.pose(o * rect(z, ex - .5, 3.5, ex - .25, 3.75), c255(255, 252, 240), .8)
        pl = trait(z, ex - 1.05, 3.30 + sg * .13, ex + 1.05, 3.30 - sg * .13, .22, .06)
        z.pose(pl, c255(30, 16, 20), .9)
        if sourcils is not None:
            s = trait(z, cx - sg * 1.15, 2.72, cx + sg * .92, 3.10 - .22 * femme, .34 - .12 * femme, .16 - .08 * femme)
            n = bruit(z, g + 90, 5, 3, 2)
            z.pose(s * doux(.28, .5, n), sourcils, .92)
    # nez
    if nez == "nez":
        ar = trait(z, 0, 3.3, 0, 4.75, .62, .45, 1.0)
        z.r += ar * .30
        z.fonce(trait(z, -.14, 3.4, -.16, 4.7, .22, .22), 1.17)
        z.fonce(trait(z, .50, 3.6, .66, 4.85, .28, .26), .66)
        z.fonce(trait(z, -.52, 4.2, -.66, 4.85, .18, .2), .80)
        for sg in (-1, 1):
            z.pose(ellipse(z, sg * .34, 4.97, .24, .15, 0, .08), c255(30, 12, 14), .95)
        z.fonce(trait(z, -.5, 5.14, .5, 5.14, .12, .16), .62)
    else:                                                      # nez rongé
        m = poly(z, [(0, 3.95), (.62, 5.02), (.22, 5.20), (0, 4.98), (-.22, 5.20), (-.62, 5.02)], .10)
        z.pose(ellipse(z, 0, 4.72, .86, .80, 0, .3), c255(112, 34, 34), .8)
        z.pose(m, c255(20, 6, 8))
        z.r -= m * .3
    # bouche arrachée : gencive, dents du haut, gueule noire derrière la mâchoire
    w = 2.55
    n = (bruit(z, g + 60, 1.6, 1.2, 3) - .5) * .5
    a = dx(z, 0)
    haut = 5.42 + .16 * np.abs(a / w) ** 2.4 + n * .7
    gueule = bord(np.maximum(np.abs(a) - w - n * .3, haut - y), .05)
    lev = bord(np.maximum(np.abs(a) - w - .22 - n * .3, haut - .20 - y), .10)
    z.pose(lev, levres, .85)
    z.pose(gueule, c255(118, 32, 36))
    z.pose(gueule * doux(5.95, 6.15, y), c255(20, 6, 8))
    rg = np.random.default_rng(g + 3)
    dents = [(-2.12, .50), (-1.55, .56), (-.93, .60), (-.31, .62), (.31, .62), (.93, .60), (1.55, .56), (2.12, .50)]
    perdue = {rg.integers(0, 8)} if rg.random() < .75 else set()
    for i, (cx, l) in enumerate(dents):
        if i in perdue:
            continue
        y1 = 6.32 + rg.uniform(-.13, .10) + (.16 if i in (2, 5) else 0)
        m = rect(z, cx - l / 2 + .05, 5.60, cx + l / 2 - .05, y1, .05, .13)
        z.pose(m, OS * rg.uniform(.90, 1.10))
        z.pose(m * doux(5.95, 5.62, y), c255(150, 104, 62), .7)
        z.pose(m * doux(6.05, 6.35, y), c255(222, 210, 176), .5)
        z.r += m * .10
    if joue is not None:                                        # joue déchirée : on voit les dents de côté
        sg = joue
        m = ellipse(z, sg * 2.75, 5.75, 1.02, .62, -sg * .25, .06, .22, g + 8, 1.3)
        z.pose(ellipse(z, sg * 2.75, 5.75, 1.40, .95, -sg * .25, .3, .2, g + 8, 1.3), c255(116, 34, 36), .8)
        z.pose(m, c255(46, 8, 12))
        for k in range(3):
            q = rect(z, sg * 2.75 - .78 + k * .52, 5.45, sg * 2.75 - .34 + k * .52, 6.02, .05, .12)
            z.pose(q * m, OS)
        z.r -= m * .22
    if bouche_sang:
        m = np.maximum(tache(z, -1.0, 6.6, 1.25 * bouche_sang, g + 20, 0, 1, .75, .4), tache(z, 1.3, 6.8, 1.35 * bouche_sang, g + 21, 0, 1, .75, .5))
        m = np.maximum(m * doux(5.0, 5.7, y), coulees(z, -2.4, 2.4, 6.0, 8.0, 5, g + 22)) * (1 - gueule)
        sang(z, m, .55, .86)
    # oreilles
    for x0, sg in ((-8.2, 1), (8.2, -1)):
        z.fonce(ellipse(z, x0 + sg * .35, 4.7, .85, 1.05, 0, .4), .62)
        m = ellipse(z, x0, 4.55, .66, .95, sg * .15, .06)
        z.pose(m, ton * np.array([.98, .84, .80], np.float32))
        z.r += m * .20
        i = ellipse(z, x0 + sg * .10, 4.60, .34, .58, sg * .15, .12)
        z.pose(i, ton * np.array([.52, .36, .36], np.float32), .9)
        z.r -= i * .18
    # nuque et dessous : dans l'ombre
    z.fonce(doux(6.6, 8.2, y) * (1 - dev * .8), .62)
    for zz in (t.dessous,):
        zz.pose(np.ones_like(zz.a), c255(52, 22, 24), .85)


def machoire(ton, g, ton_barbe=None, sang_k=1.0):
    """Mâchoire du bas (boîte 6 x 2 x 3) : dents irrégulières, gencive, langue, menton."""
    t = Toile(6, 2, 3)
    z = t.tour
    for zz in t.zones:
        n = bruit(zz, g, 1.2, 1.2, 3)
        zz.c[:] = np.asarray(ton, np.float32)
        zz.fonce(n, .84)
        zz.r += n * .04
    y = z.y
    z.pose(doux(.72, .50, y), c255(120, 34, 38))
    rg = np.random.default_rng(g + 11)
    for i in range(24):                                          # dents tout autour, plus grandes devant
        x = -9 + .38 + i * .76
        if abs(((x + 9) % 18) - 9) > 5.7:
            continue
        if rg.random() < .13:
            z.pose(rect(z, x - .3, 0, x + .3, .55, .05), c255(30, 8, 10))
            continue
        h = .62 + rg.uniform(-.10, .12)
        m = rect(z, x - .31, -.2, x + .31, h, .05, .13)
        z.pose(m, OS * rg.uniform(.90, 1.08))
        z.pose(m * doux(.30, .62, y), c255(150, 104, 62), .7)
        z.r += m * .12
        z.fonce(trait(z, x + .38, 0, x + .38, .7, .08, .05), .35)
    z.r += ellipse(z, 0, 1.45, 1.35, .60, 0, .5) * .16           # menton
    z.fonce(ellipse(z, 0, 1.40, .9, .35, 0, .5), 1.14)
    z.fonce(doux(1.35, 2.1, y), .72)
    if ton_barbe is not None:
        n = bruit(z, g + 5, 5.5, 2.2, 3)
        m = doux(.62, .95, y + (n - .5) * .5)
        z.pose(m, np.asarray(ton_barbe) * .8, .95)
        z.fonce(m * doux(.4, .7, n), 1.45)
        z.r += m * n * .22
    if sang_k:
        m = np.maximum(tache(z, -1.2, .8, .55 * sang_k, g + 30, 0, 1, .7, .2), coulees(z, -2.8, 2.9, .45, 1.75 + .35 * sang_k, 7, g + 32, (.14, .42)))
        sang(z, m * doux(.40, .62, y), .7, .9)
    d = t.dessus                                                 # intérieur de la gueule, vu quand elle s'ouvre
    d.pose(np.ones_like(d.a), c255(60, 12, 16))
    d.pose(ellipse(d, 0, -1.35, 1.7, 1.2, 0, .3), c255(134, 48, 52))
    d.fonce(trait(d, 0, -.4, 0, -2.4, .18, .2), .7)
    b = np.maximum(doux(-.52, -.36, d.y), doux(2.42, 2.60, np.abs(d.x)))
    d.pose(b, OS * .92)
    n = np.abs(((d.x if True else d.x) / .76) % 1 - .5)
    d.fonce(b * doux(.40, .48, n), .4)
    t.dessous.pose(np.ones_like(t.dessous.a), np.asarray(ton) * .55)
    return t
