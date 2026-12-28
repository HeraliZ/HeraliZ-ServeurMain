"""Cinq zombies en blocs plus effrayants : mêmes os, mêmes 4 points par unité que ceux du jeu, le budget de faces repris à la seconde couche."""
from peinture import *

N = 4
NOIR = c255(14, 5, 8)
IVOIRE = c255(222, 206, 160)


def fin(t, force=1.0):
    eclairer(t, force)
    return decoupe(t, N)


def b(os, x, y, z, w, h, d, t, faces=TOUT, **k):
    return Boite(os, x, y, z, w, h, d, faces=faces, img=fin(t) if isinstance(t, Toile) else t, **k)


def chair_t(w, h, d, ton, g, **k):
    t = T(w, h, d)
    peau(t, ton, g, **k)
    return t


def os_t(w, h, d, g=5, sale=.5):
    """Os : ivoire sale, fissures, sang aux deux bouts."""
    t = T(w, h, d)
    for z in t.zones:
        n = bruit(z, g, 1.6, 1.0, 3)
        z.c[:] = IVOIRE
        z.pose(doux(.45, .75, n), c255(150, 122, 82), sale)
        z.pose(np.maximum(doux(.5, 0, z.y), doux(h - .5, h, z.y)), c255(120, 24, 20), .75)
        z.r += n * .06
    return t


def viande(z, m, g):
    """Chair à vif : muscles en fibres, fond noir."""
    n = bruit(z, g, 3.4, .8, 3)
    z.pose(m, CHAIR)
    z.pose(m * doux(.45, .75, n), c255(176, 58, 50), .85)
    z.pose(m * doux(.42, .22, n), c255(58, 8, 12), .85)
    z.r += m * (n - .7) * .25
    z.b = np.maximum(z.b, m * .5)


def bras(ton, g, long=12., l=4):
    t = chair_t(l, long, l, ton, g)
    k = long - 12
    for z in t.zones:
        z.y = z.y - k
    main(t, g + 3, .9)
    for z in t.zones:
        z.y = z.y + k
    return t


def doigts(ton, os, x, y, n=3, long=2.0, cote=1):
    """Griffes en relief : une seule boîte ajourée, trois faces."""
    t = T(3.75, long, 1)
    for z in t.zones:
        z.c[:] = np.asarray(ton) * .72
        i = np.abs((z.x + 8) % 1.0 - .5)
        z.a[:] = (i < .30) * 1.0
        z.pose(doux(long * .35, long, z.y), c255(40, 18, 18), .85)
        z.pose(doux(long * .72, long * .78, z.y), c255(196, 180, 140), .9)
    return b(os, x, y, -2.05, 3.75, long, 1, t, AVANT | ARRIERE | DROITE | GAUCHE)


def globe(im, x, y, t, vers=(0, 0), k=1.0):
    """Globe sans paupière : blanc jauni, ombre en haut, veines, pupille en tête d'épingle."""
    for j in range(t):
        px(im, x, y + j, t, 1, c255(226, 214, 178) * k * (.62 + .42 * min(1, (j + .6) / 2.4)) * (1 - .22 * (j == t - 1)))
    for i, j in ((0, 0), (t - 1, 0), (0, t - 1), (t - 1, t - 1)):
        px(im, x + i, y + j, 1, 1, c255(58, 14, 20))
    for i, j, c in ((0, t // 2, .7), (1, t // 2, .35), (t - 1, t // 2 - 1, .7), (t // 2 - 1, t - 1, .6), (1, t - 2, .3)):
        px(im, x + i, y + j, 1, 1, c255(150, 40, 38), c)
    cx, cy = x + (t - 1) // 2 + vers[0], y + (t - 1) // 2 + vers[1]
    px(im, cx, cy, 2, 2, c255(6, 3, 5))
    px(im, cx, cy, 1, 1, c255(120, 112, 96))


def oeil_nu(face, x, y, t=6, iris=None, vers=(0, 0)):
    """Œil sans paupière dans une orbite noircie."""
    px(face, x - 3, y - 2, t + 6, t + 4, c255(46, 22, 32), .75)
    px(face, x - 2, y - 3, t + 4, t + 6, c255(46, 22, 32), .75)
    px(face, x - 1, y - 1, t + 2, t + 2, c255(34, 9, 15))
    px(face, x, y + t, t, 1, c255(112, 26, 30))
    globe(face, x, y, t, vers)


def orbite(face, x, y, w=9, h=8):
    """Orbite vide : noir franc, bord rongé."""
    px(face, x - 1, y - 1, w + 2, h + 2, c255(64, 34, 44), .8)
    px(face, x, y, w, h, c255(24, 8, 14))
    px(face, x + 1, y + 1, w - 2, h - 2, c255(6, 2, 4))
    for i, j in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        px(face, x + i, y + j, 1, 1, c255(64, 34, 44))


def lueur(x, y, w=.5, h=.5, c=c255(255, 236, 150), z=-4.06):
    """Point de lumière au fond de l'orbite (une face, brille la nuit comme les yeux d'araignée de Minecraft)."""
    im = np.ones((2, 2, 4), np.float32)
    im[..., :3] = c
    im[0, 0, :3] = 1
    return Boite("head", x, y, z, w, h, .02, faces=AVANT, img={AVANT: im}, lueur=True, nom="lueur")


def dents(face, xs, y, h, w=2, c=IVOIRE, g=3, haut=True):
    rg = np.random.default_rng(g)
    for x in xs:
        k = int(h + rg.integers(-1, 2))
        y0 = y if haut else y + h - k
        cc = c * rg.uniform(.86, 1.08)
        px(face, x, y0, w, k, cc)
        px(face, x, y0 if haut else y0 + k - 1, w, 1, c * np.array([.72, .56, .46], np.float32))
        px(face, x + w - 1, y0, 1, k, cc * .78)


def crane(ton, g, violet=c255(98, 70, 96)):
    """Tête : peau tendue, tempes et joues creuses, arcades marquées."""
    t = chair_t(8, 8, 8, ton, g, marbre=.7, veines=.8, violet=violet)
    z = t.tour
    for sg in (-1, 1):
        z.fonce(ellipse(z, sg * 3.0, 6.0, .9, 1.7, 0, .8), .52)
        z.fonce(ellipse(z, sg * 3.9, 2.4, .7, 1.4, 0, .8), .66)
        z.fonce(ellipse(z, sg * 2.0, 5.0, 1.2, .35, sg * -.2, .4), 1.25)
        z.fonce(trait(z, sg * .5, 2.6, sg * 3.2, 2.15, .5, .4), 1.2)
        m = ellipse(z, sg * 8.0, 4.4, .75, 1.1, 0, .06)
        z.pose(m, np.asarray(ton) * np.array([.72, .6, .58], np.float32))
        z.r += m * .2
        z.pose(ellipse(z, sg * 8.0, 4.5, .35, .6, 0, .1), c255(40, 14, 18))
    z.fonce(doux(5.5, 8.2, z.y), .66)
    t.dessous.pose(np.ones_like(t.dessous.a), c255(60, 14, 18))
    t.dessous.pose(ellipse(t.dessous, 0, 10.5, 2.4, 2.2, 0, .3), NOIR)
    return t


def machoire_t(w, h, d, ton, g, sang_k=1.0):
    t = chair_t(w, h, d, ton, g)
    z = t.tour
    z.pose(doux(.75, .55, z.y), c255(120, 30, 34))
    m = tache(z, -.6, h * .6, .9, g + 4, 3, 1.2, .8, .3)
    sang(z, m * sang_k, .7, .9)
    z.fonce(doux(h * .5, h * 1.1, z.y), .62)
    d_ = t.dessus
    d_.c[:] = c255(52, 8, 14)
    d_.pose(ellipse(d_, 0, -d * .45, w * .26, d * .38, 0, .15), c255(158, 58, 62))
    im = fin(t)
    n = int(w * N)
    dents(im[AVANT], range(1, n - 2, 3), 0, 3, 2, haut=False, g=g)
    for f in (DROITE, GAUCHE):
        dents(im[f], range(0, int(d * N) - 1, 3), 0, 2, 2, haut=False, g=g + 1)
    px(im[DESSUS], 0, 0, 1, 99, IVOIRE * .8)
    px(im[DESSUS], n - 1, 0, 1, 99, IVOIRE * .8)
    px(im[DESSUS], 0, int(d * N) - 1, n, 1, IVOIRE * .9)
    return im


# ------------------------------------------------------------------------------------------------ 1. Le Décroché
def decroche():
    """Même habit que le zombie de comparaison (sweat gris, jean, baskets rouges)."""
    g, ton = 4100, c255(158, 160, 128)
    gris, rouge = c255(150, 152, 158), c255(178, 26, 24)
    B = []
    t = crane(ton, g)
    im = fin(t)
    f = im[AVANT]
    for i in range(5):                                                                     # rides du front tirées vers l'œil nu
        px(f, 6 + i, 3 + (i % 2), 9, 1, ton * .62, .5)
    px(f, 2, 8, 13, 13, c255(46, 22, 32), .8); orbite(f, 19, 11, 9, 7)
    px(f, 21, 18, 2, 8, c255(104, 10, 12)); px(f, 25, 18, 1, 5, c255(84, 8, 10))
    px(f, 13, 17, 6, 1, c255(60, 26, 32)); px(f, 14, 14, 4, 6, c255(28, 8, 12)); px(f, 15, 13, 2, 1, c255(28, 8, 12)); px(f, 15, 18, 2, 2, ton * .6)   # nez rongé
    px(f, 4, 21, 24, 11, c255(92, 18, 22)); px(f, 5, 22, 22, 10, NOIR)
    px(f, 2, 20, 28, 1, c255(150, 60, 56)); px(f, 3, 21, 1, 11, c255(130, 30, 30)); px(f, 28, 21, 1, 11, c255(130, 30, 30))
    dents(f, (6, 9, 12, 18, 21, 24), 22, 4, 2, g=8)
    px(f, 15, 23, 1, 2, IVOIRE * .7)
    for q, s in ((DROITE, 1), (GAUCHE, -1)):                                               # commissures déchirées jusqu'à l'oreille
        x = 22 if q == DROITE else 0
        px(im[q], x, 21, 10, 3, c255(120, 26, 28)); px(im[q], x, 22, 10, 10, c255(40, 8, 12))
        for i in range(3):
            px(im[q], x + 1 + 3 * i, 23, 2, 3, IVOIRE * .9)
    B.append(Boite("head", -4, -8, -4, 8, 8, 8, img=im, nom="tête"))
    # l'œil nu, en relief
    o = T(2.25, 2.25, .5)
    for z in o.zones:
        z.c[:] = c255(150, 40, 40)
    io = decoupe(o, N)
    e = io[AVANT]
    px(e, 0, 0, 9, 9, c255(40, 10, 16)); px(e, 1, 8, 7, 1, c255(128, 30, 32)); globe(e, 1, 1, 7, (1, 0), 1.08)
    B.append(Boite("head", -3.0, -5.55, -4.4, 2.25, 2.25, .5, faces=COTES, img=io, nom="œil"))
    # mâchoire démise : pend de travers, tenue par deux lambeaux
    B.append(Boite("head", -2.75, .9, -4.1, 5.5, 2.25, 3.25, img=machoire_t(5.5, 2.25, 3.25, ton, g + 9), piv=(0, 1, -1), r=(.42, .10, .20), nom="mâchoire"))
    for x, k in ((-3.6, 0), (2.7, 1)):
        l = T(.9, 2.5, .75)
        for z in l.zones:
            z.c[:] = ton * .7
            viande(z, np.ones_like(z.a), g + 20 + k)
            z.a[:] = (np.abs(z.x) < .45 - .12 * np.sin(z.y * 2.2)) | (np.abs(z.x) > 1)
        B.append(b("head", x, -.3, -3.6, .9, 2.5, .75, l, AVANT | (GAUCHE if k else DROITE), nom="lambeau"))
    # corps : sweat déchiré, capuche tombée dans le dos
    t = chair_t(8, 12, 4, ton, g + 30)
    viande(t.tour, ellipse(t.tour, 1.6, 7.6, 1.5, 1.9, .2, .1, .3, g), g + 31)
    h = T(8, 12, 4)
    tissu(h, gris, g + 32); plis(h, "torse", g + 33, 1.2)
    z = h.tour
    couture(z, 0, 0, 12, None); poche(z, -2.9, 7.6, 2.9, 10.8, k=.07); ourlet(z, 12, g, .8)
    trou(h, 1.6, 7.6, 1.5, 1.8, g + 34, .2, gris * .8); trou(h, 9.5, 4, 1.4, 1.1, g + 35, .4, gris * .8)
    sang(z, np.maximum(tache(z, -.2, 1.2, 1.9, g + 36, 5, 5.5, 1.0, .5), coulees(z, -2.6, 2.4, 0, 6.5, 8, g + 37)), .6, .95, True)
    sang(z, tache(z, 1.8, 9.6, 1.3, g + 38, 4, 2.2, .8, .5), .5, .9, True)
    crasse(h, 9, 15, g + 39)
    vetir(t, h)
    z = t.tour
    z.fonce(doux(1.6, 0, z.y) * (np.abs(z.x) < 4), .45)
    B.append(b("body", -4, 0, -2, 8, 12, 4, t, TOUT, nom="torse"))
    c = T(7.5, 3.5, 1.75)
    tissu(c, gris * .92, g + 41); plis(c, "torse", g + 42, 1.6)
    c.dessus.c[:] = gris * .32
    crasse(c, 1, 5, g + 43, k=.5)
    B.append(b("body", -3.75, -.6, 1.6, 7.5, 3.5, 1.75, c, TOUT & ~AVANT, r=(-.16, 0, 0), piv=(0, 0, 2), nom="capuche"))
    for os, x, k in (("right_arm", -3, 0), ("left_arm", -1, 1)):
        t = bras(ton, g + 50 + k)
        if k:
            plaie(t.tour, 0, 8, 1.1, 1.3, g + 54, os=True)
            sang(t.tour, coulees(t.tour, -1.5, 1.5, 8.4, 12, 5, g + 55), .6)
        B.append(b(os, x, -2, -2, 4, 12, 4, t, nom="bras"))
        m = T(4.5, 7 - 2.0 * k, 4.5)
        tissu(m, gris, g + 56 + k); plis(m, "manche", g + 57 + k, 1.3)
        bas_dechire(m, 6.6 - 2.2 * k, g + 58 + k, 1.2, .5)
        sang(m.tour, tache(m.tour, 0, 5.5 - 2 * k, 1.2, g + 59 + k, 2, 1, .8), .5, .9, True)
        B.append(b(os, x - .25, -2.25, -2.25, 4.5, 7 - 2.0 * k, 4.5, m, COTES | DESSUS, nom="manche"))
    for os, k in (("right_leg", 0), ("left_leg", 1)):
        t = chair_t(4, 12, 4, ton, g + 60 + k)
        viande(t.tour, ellipse(t.tour, 0, 5.8, 1.2, 1.0, 0, .1, .3, g), g + 61)
        h = T(4, 12, 4)
        jean(h, c255(48, 86, 160), g + 62 + k, -1 if k else 1)
        if not k:
            trou(h, .1, 5.8, 1.4, 1.1, g + 63, 0, c255(170, 184, 206)); sang(h.tour, coulees(h.tour, -1.2, 1.2, 6.8, 11, 4, g + 64), .5, .9, True)
        else:
            trou(h, .4, 3.0, .8, .4, g + 65, .2, c255(170, 184, 206))
        crasse(h, 7, 13, g + 66 + k)
        vetir(t, h)
        B.append(b(os, -2, 0, -2, 4, 12, 4, t, COTES | DESSUS, nom="jambe"))
        s = T(4.25, 1.75, 4.75)
        for z in s.zones:
            z.c[:] = rouge
            z.pose(doux(1.15, 1.2, z.y), c255(206, 198, 180)); z.fonce(np.exp(-((z.y - 1.17) / .08) ** 2), .5)
        crasse(s, .4, 2.4, g + 70 + k, k=.7)
        i = fin(s)
        for y in (1, 3):
            px(i[DESSUS], 5, 11 + y * 2, 7, 1, c255(214, 206, 188))
        B.append(Boite(os, -2.125, 10.3, -2.6, 4.25, 1.75, 4.75, faces=COTES | DESSUS, img=i, nom="chaussure"))
    pose = {"head": (.10, .16, .30), "right_arm": (-1.15, -.18, .12), "left_arm": (-.35, .1, -.16), "right_leg": (-.22, 0, .02), "left_leg": (.25, 0, -.02)}
    return B + [lueur(1.65, -4.7)], dict(pose=pose, buste=(.16, 0, -.05))


# ------------------------------------------------------------------------------------------------ 2. L'Éventré
def eventre():
    """Détenu ouvert en deux : cage thoracique ajourée, plus rien au ventre que la colonne."""
    g, ton = 4300, c255(176, 160, 138)
    org = c255(232, 104, 22)
    B = []
    im = fin(crane(ton, g))
    f = im[AVANT]
    for x in (3, 19):
        orbite(f, x, 10, 10, 8)
    for x in (5, 7, 21, 25):
        px(f, x, 18, 1, 6 + x % 5, c255(110, 12, 14))
    px(f, 14, 15, 4, 6, c255(28, 8, 12)); px(f, 15, 14, 2, 1, c255(28, 8, 12)); px(f, 15, 19, 2, 2, ton * .7)
    px(f, 3, 23, 26, 9, c255(120, 40, 42)); px(f, 4, 24, 24, 8, NOIR)                      # rictus sans lèvres
    dents(f, range(4, 28, 3), 23, 4, 2, g=11)
    for i in range(12):                                                                    # couture sur le crâne
        px(f, 21 + i // 3, i, 1, 1, c255(60, 14, 16)); px(f, 20 + i // 3, i, 3, 1, c255(60, 14, 16), .9 if i % 3 == 0 else 0)
    for q in (DROITE, GAUCHE):
        x = 26 if q == DROITE else 0
        px(im[q], x, 23, 6, 9, c255(70, 14, 18)); dents(im[q], (x, x + 3), 23, 4, 2, g=12)
    B.append(Boite("head", -4, -8, -4, 8, 8, 8, img=im, nom="tête"))
    B.append(Boite("head", -3, -.55, -4.3, 6, 1.9, 3, img=machoire_t(6, 1.9, 3, ton, g + 9), piv=(0, -1, -1.2), r=(.22, 0, -.06), nom="mâchoire"))
    B += [lueur(-2.3, -4.5), lueur(1.8, -4.5)]
    # haut du torse : veste ouverte sur la cage
    t = chair_t(8, 6.5, 4, ton, g + 30)
    z = t.tour
    h = T(8, 6.5, 4)
    tissu(h, org, g + 31); plis(h, "torse", g + 32, 1.3)
    bas_dechire(h, 6.4, g + 33, .8, .6)
    m = lettres(h.tour, "4071", 12, 2.0, 1.75, c255(40, 26, 22))
    h.tour.a *= 1 - poly(h.tour, [(-2.6, 0), (2.4, 0), (3.1, 3), (2.8, 8), (-3.2, 8), (-3.0, 3)])
    vetir(t, h)
    v = poly(z, [(-2.4, .6), (2.2, .6), (2.9, 3), (2.6, 8), (-3.0, 8), (-2.8, 3)], .1)
    viande(z, v, g + 34)
    z.pose(ellipse(z, 0, 4.6, 2.2, 2.9, 0, .5), NOIR, .92)
    z.pose(ellipse(z, .8, 3.9, .95, 1.05, .3, .1), c255(150, 22, 26)); z.b = np.maximum(z.b, ellipse(z, .8, 3.9, .9, 1, .3, .1))   # le cœur
    sang(z, coulees(z, -12, 12, 4.6, 6.6, 12, g + 35), .5)
    t.dessous.c[:] = c255(60, 10, 14)
    t.dessous.pose(ellipse(t.dessous, 0, 9.5, 2.5, 1.2, 0, .3), NOIR)
    B.append(b("body", -4, 0, -2, 8, 6.5, 4, t, nom="torse"))
    c = T(6, 5.75, .75)                                                                    # côtes : une boîte ajourée en avant du trou
    for z in c.zones:
        z.c[:] = IVOIRE
        n = bruit(z, g + 40, 1.5, 1.5, 3)
        z.pose(doux(.5, .8, n), c255(140, 60, 48), .7)
        y = z.y - .10 * np.abs(z.x) ** 1.4
        cote = np.abs((y - .2) / 1.25 % 1 - .4) < .27
        z.a[:] = (cote & ((np.abs(z.x) > .8) | (z.y > 5.0) | (z.y < 9))) | (np.abs(z.x) < .5) & (z.y < 5)
        z.r += .2 * np.cos(((y - .2) / 1.25 % 1 - .4) * 5)
    B.append(b("body", -3, .6, -2.45, 6, 5.75, .75, c, COTES, nom="côtes"))
    B.append(b("body", -.75, 6.2, .1, 1.5, 4.4, 1.5, os_t(1.5, 4.375, 1.5, g), COTES, nom="colonne"))
    i = T(2, 5.5, .75)                                                                         # entrailles qui pendent
    for z in i.zones:
        z.c[:] = c255(150, 52, 56)
        z.a[:] = np.abs(z.x + .35 * np.sin(z.y * 1.5)) < .62 - .03 * z.y
        z.fonce((np.abs(z.y / 1.1 % 1 - .5) < .14) * 1., .45); z.b[:] = .6
        z.r += .2 * np.sin(z.y * 5.7)
    B.append(b("body", .3, 6.3, -1.75, 2, 5.5, .75, i, COTES, nom="entrailles"))
    t = T(7.75, 2.0, 4)
    tissu(t, org, g + 44); plis(t, "torse", g + 45)
    sang(t.tour, coulees(t.tour, -10, 10, 0, 2.6, 16, g + 46), .5, .95, True)
    for z in (t.dessus,):
        viande(z, np.ones_like(z.a), g + 47); z.fonce(ellipse(z, 0, -2, 2, 1, 0, .4), .4)
    ceinture(t.tour, 1.1, 1.8, c255(60, 44, 34), None, passants=False)
    B.append(b("body", -3.875, 10.25, -2, 7.75, 2.0, 4, t, COTES | DESSUS, nom="bassin"))
    for os, x, k in (("right_arm", -3, 0), ("left_arm", -1, 1)):
        t = bras(ton, g + 50 + k)
        h = T(4, 12, 4)
        tissu(h, org, g + 52 + k); plis(h, "manche", g + 53 + k, 1.2); bas_dechire(h, 5.2 + 2.6 * k, g + 54 + k, 1.3, .5)
        vetir(t, h)
        if not k:
            plaie(t.tour, .3, 7.2, 1.2, 1.5, g + 55, os=True); sang(t.tour, coulees(t.tour, -1.6, 1.6, 8, 11.6, 5, g + 56), .6)
        B.append(b(os, x, -2, -2, 4, 12, 4, t, nom="bras"))
        B.append(doigts(ton, os, x + .1, 9.6, long=1.9))
    for os, k in (("right_leg", 0), ("left_leg", 1)):
        t = chair_t(4, 12, 4, ton, g + 60 + k)
        h = T(4, 12, 4)
        tissu(h, org, g + 62 + k); plis(h, "jambe", g + 63 + k, 1.2); couture(h.tour, 4 * (1 - 2 * k), 0, 12, None)
        z = h.tour
        z.pose(rect(z, 3.5 * (1 - 2 * k) - .4, 0, 3.5 * (1 - 2 * k) + .4, 12), c255(236, 226, 204), .8)
        bas_dechire(h, 10.4 - 2.4 * k, g + 64 + k, 1.0, .6); sang(z, coulees(z, -2, 2, 0, 5.5, 6, g + 65 + k), .5, .95, True); crasse(h, 7, 14, g + 66)
        vetir(t, h)
        crasse(t, 10.2, 13, g + 67, k=.9)
        B.append(b(os, -2, 0, -2, 4, 12, 4, t, COTES | DESSUS, nom="jambe"))
    pose = {"head": (-.18, -.12, -.10), "right_arm": (-.95, .0, .30), "left_arm": (-1.45, .1, -.22), "right_leg": (.22, 0, 0), "left_leg": (-.2, 0, 0)}
    return B, dict(pose=pose, buste=(.24, 0, .06))


# ------------------------------------------------------------------------------------------------ 3. Le Nuque-brisée
def nuque():
    """Policier : la tête couchée sur l'épaule, les vertèbres dehors, un bras arraché au coude."""
    g, ton = 4500, c255(150, 156, 142)
    ciel, nuit_ = c255(112, 146, 186), c255(34, 42, 66)
    B = []
    im = fin(crane(ton, g))
    f = im[AVANT]
    for x, v in ((4, (1, 0)), (20, (1, 1))):
        px(f, x - 2, 9, 12, 11, c255(48, 22, 34), .75)
        oeil_nu(f, x, 11, 7, c255(210, 214, 190), v)
    px(f, 13, 18, 6, 4, ton * .7); px(f, 13, 21, 2, 1, NOIR); px(f, 17, 21, 2, 1, NOIR); px(f, 14, 13, 2, 7, ton * 1.12)
    px(f, 9, 24, 14, 6, c255(96, 22, 26)); px(f, 10, 25, 12, 5, NOIR); dents(f, (10, 13, 16, 19), 25, 2, 2, g=4); px(f, 12, 28, 6, 4, c255(168, 62, 70)); px(f, 14, 28, 1, 4, c255(120, 36, 44))
    px(f, 11, 30, 1, 2, c255(120, 16, 18)); px(f, 21, 29, 1, 3, c255(120, 16, 18))
    im[DESSUS][...] = im[DESSUS] * np.array([.62, .6, .6, 1], np.float32)
    for q in (AVANT, DROITE, GAUCHE, ARRIERE):                                             # cheveux ras, plaqués par le sang
        rg = np.random.default_rng(q)
        for x in range(32):
            px(im[q], x, 0, 1, int(3 + rg.integers(0, 3) + (3 if q != AVANT else 0)), c255(38, 32, 34) * rg.uniform(.7, 1.3))
    px(im[DESSUS], 0, 0, 32, 32, c255(34, 28, 30), .8)
    B.append(Boite("head", -4, -8, -4, 8, 8, 8, img=im, nom="tête"))
    B.append(b("body", -1.1, -2.9, -.9, 2.2, 3.2, 2.0, chair_t(2.25, 3.25, 2, ton * .8, g + 8), COTES, piv=(0, 0, 0), r=(0, 0, .5), nom="cou"))
    B.append(b("body", -2.5, -2.4, .3, 1.25, 2.5, 1.25, os_t(1.25, 2.5, 1.25, g), COTES | DESSUS, piv=(-1.8, 0, 1), r=(-.15, 0, -.42), nom="vertèbre"))
    B += [lueur(-2.25, -4.5, .25, .25, c255(236, 240, 220)), lueur(2.0, -4.25, .25, .25, c255(236, 240, 220))]
    cas = T(8.5, 2.25, 8.5)
    for z in cas.zones:
        z.c[:] = nuit_; z.c *= (1 + (bruit(z, g, 3, 3, 2) - .5) * .3)[..., None]
        if z is cas.tour:
            z.pose((z.y > 1.25) * (((z.s * 2 % 2).astype(int) + (z.y * 2 % 2).astype(int)) % 2 == 0) * 1., c255(226, 226, 220)); z.pose((z.y > 1.25) * (((z.s * 2 % 2).astype(int) + (z.y * 2 % 2).astype(int)) % 2 == 1) * 1., c255(26, 28, 36))
            z.a[:] = 1 - ellipse(z, 2.6, .4, 1.6, 2.2, .2, .05, .3, g + 2)
    i = fin(cas)
    B.append(Boite("head", -4.25, -8.6, -4.25, 8.5, 2.25, 8.5, faces=COTES | DESSUS, img=i, piv=(0, -8, 0), r=(0, 0, -.12), nom="casquette"))
    # torse : chemise et gilet
    t = T(8, 12, 4)
    tissu(t, ciel, g + 30); plis(t, "torse", g + 31, 1.2)
    z = t.tour
    couture(z, 0, 0, 12); ceinture(z, 10.7, 11.8, c255(26, 24, 28), c255(170, 166, 150))
    B.append(b("body", -4, 0, -2, 8, 12, 4, t, COTES | DESSUS, nom="torse"))
    v = T(8.5, 8.25, 4.5)
    tissu(v, c255(40, 44, 56), g + 34, fil=(6, 6))
    z = v.tour
    for y in (1.0, 1.9, 6.4, 7.3):
        coutureh(z, y, -40, 40)
    lettres(z, "POLICE", .2, 2.6, 1.25, c255(226, 226, 220)); lettres(z, "POLICE", 13, 2.6, 1.25, c255(226, 226, 220))
    for x in (-2.4, 0, 2.4):
        poche(z, x - 1.05, 5.0, x + 1.05, 7.4, .7)
    sang(z, np.maximum(tache(z, -3.0, .8, 2.4, g + 36, 6, 5, 1.0, .5), coulees(z, -4.5, 0, 0, 7, 7, g + 37)), .6, .95)
    trou(v, 2.6, 4.2, .55, .5, g + 38); trou(v, 1.2, 5.6, .45, .4, g + 39)
    B.append(b("body", -4.25, .4, -2.25, 8.5, 8.25, 4.5, v, COTES, nom="gilet"))
    # bras droit : moignon
    t = chair_t(4, 6.5, 4, ton, g + 50)
    h = T(4, 6.5, 4)
    tissu(h, ciel, g + 51); plis(h, "manche", g + 52); bas_dechire(h, 5.2, g + 53, 1.1, .6)
    poche(h.tour, -4.9, 1.2, -3.1, 3.2, c=c255(196, 160, 60))
    vetir(t, h)
    viande(t.tour, doux(5.2, 5.7, t.tour.y), g + 54); viande(t.dessous, np.ones_like(t.dessous.a), g + 55)
    sang(t.tour, coulees(t.tour, -8, 8, 3.2, 6.6, 14, g + 56), .6)
    B.append(b("right_arm", -3, -2, -2, 4, 6.5, 4, t, nom="moignon"))
    B.append(b("right_arm", -1.8, 4.2, -.7, 1.4, 3.2, 1.4, os_t(1.375, 3.25, 1.375, g + 57), COTES | DESSOUS, r=(0, 0, .08), nom="os"))
    t = bras(ton, g + 60)
    h = T(4, 12, 4)
    tissu(h, ciel, g + 61); plis(h, "manche", g + 62); bas_dechire(h, 5, g + 63, .9, .6)
    vetir(t, h)
    sang(t.tour, tache(t.tour, 0, 11, 1.8, g + 64, 0, 1, 1), .5)
    B.append(b("left_arm", -1, -2, -2, 4, 12, 4, t, nom="bras"))
    B.append(doigts(ton, "left_arm", -.9, 9.6, long=2.2))
    for os, k in (("right_leg", 0), ("left_leg", 1)):
        t = T(4, 12, 4)
        tissu(t, nuit_ * 1.35, g + 70 + k); plis(t, "jambe", g + 71 + k, 1.2)
        sg = 1 - 2 * k
        t.tour.pose(rect(t.tour, 4 * -sg - .3, 0, 4 * -sg + .3, 12), c255(150, 176, 210), .8)
        sang(t.tour, tache(t.tour, 1 - 2 * k, 4, 1.2, g + 72 + k, 3, 2), .5, .9, True); crasse(t, 7, 14, g + 73)
        bottes(t, 8.6, c255(34, 32, 36), c255(16, 15, 18), g + 74 + k, c255(120, 116, 110))
        B.append(b(os, -2, 0, -2, 4, 12, 4, t, COTES | DESSUS, nom="jambe"))
    pose = {"head": (.05, .10, 1.02, -2.4, -.6, -.3), "right_arm": (-.75, 0, .25), "left_arm": (-1.3, .06, -.05), "right_leg": (-.12, 0, 0), "left_leg": (.3, 0, -.06)}
    return B, dict(pose=pose, buste=(.10, .12, .13))


# ------------------------------------------------------------------------------------------------ 4. La Patiente
def patiente():
    """Blouse d'hôpital, cheveux trempés devant le visage, un seul œil visible, des bras trop longs."""
    g, ton = 4700, c255(186, 194, 200)
    jais, blouse = c255(24, 20, 26), c255(196, 212, 206)
    B = []
    im = fin(crane(ton, g, violet=c255(96, 84, 120)))
    f = im[AVANT]
    px(f, 18, 9, 13, 11, c255(56, 40, 60), .8)
    oeil_nu(f, 21, 11, 7, c255(200, 214, 226), (-1, 0))
    px(f, 14, 20, 4, 1, c255(80, 60, 70))
    px(f, 5, 23, 22, 9, c255(60, 26, 40)); px(f, 6, 24, 20, 8, NOIR); dents(f, range(7, 25, 3), 24, 2, 2, g=6, c=c255(206, 200, 176))
    for x in (9, 15, 22):
        px(f, x, 26, 1, 6, c255(24, 20, 30))                                                # filets noirs qui coulent
    px(f, 23, 20, 1, 4, c255(30, 20, 30)); px(f, 26, 20, 1, 7, c255(30, 20, 30))
    B.append(Boite("head", -4, -8, -4, 8, 8, 8, img=im, nom="tête"))
    B.append(Boite("head", -2.6, -.35, -4.2, 5.2, 1.75, 3, img=machoire_t(5.25, 1.75, 3, ton, g + 9, .4), piv=(0, -1, -1.2), r=(.34, 0, .05), nom="mâchoire"))
    c = T(8.75, 14, 8.75)                                                                   # cheveux : une coque découpée en mèches
    for z in c.zones:
        me, fi = bruit(z, g + 1, 1.5, .05, 2, .6), bruit(z, g + 2, 5, .12, 2, .6)
        z.c[:] = jais
        z.c = z.c * (.7 + 1.0 * me * fi * 1.4)[..., None]
        z.pose(doux(.62, .8, fi) * doux(.4, .7, me) * doux(9, 2, z.y), c255(92, 90, 110), .8)
        z.r += .15 * me + .05 * fi
        if z is c.tour:
            x = dx(z, 0)
            bas = np.where(np.abs(x) < 4.4, np.interp(x, [-4.4, -.6, -.3, 1.6, 3.4, 3.6, 4.4], [12.5, 11, 9, 1.4, 1.2, 9, 12.5]), 12.6)
            z.a[:] = z.y < bas + (me - .5) * 4 + (fi - .5) * 2
    B.append(b("head", -4.375, -8.35, -4.375, 8.75, 14, 8.75, c, COTES | DESSUS, nom="cheveux"))
    t = T(8, 12, 4)
    tissu(t, blouse, g + 30); plis(t, "torse", g + 31, 1.4)
    z = t.tour
    for i in range(14):
        for j in range(8):
            z.pose(rect(z, -11.6 + i * 1.75 + (j % 2) * .85, 1 + j * 1.5, -11.35 + i * 1.75 + (j % 2) * .85, 1.25 + j * 1.5), c255(96, 140, 150), .8)
    z.pose(poly(z, [(-1.6, 0), (1.6, 0), (0, 2.2)]), ton * .8)
    sang(z, np.maximum(tache(z, 0, 6.5, 2.4, g + 33, 7, 4.5, 1.0, .5), coulees(z, -3, 3, 1.0, 6, 5, g + 34)), .35, .96, True)
    crasse(t, 8, 15, g + 35)
    B.append(b("body", -4, 0, -2, 8, 12, 4, t, COTES | DESSUS, nom="torse"))
    j = T(8.5, 6.5, 4.75)
    tissu(j, blouse, g + 36); plis(j, "torse", g + 37, 1.4)
    z = j.tour
    for i in range(5):
        pli(z, -8 + i * 4, 3, 3.4, 1.5, 0, .22, .4)
    bas_dechire(j, 5.6, g + 38, 1.6, .55); sang(z, coulees(z, -3.6, 3, 0, 6, 9, g + 39), .35, .96, True); crasse(j, 2, 8, g + 40)
    B.append(b("body", -4.25, 11.2, -2.375, 8.5, 6.5, 4.75, j, COTES, nom="blouse"))
    for os, x, k in (("right_arm", -2.6, 0), ("left_arm", -.9, 1)):
        t = bras(ton, g + 50 + k, long=15, l=3.5)
        h = T(3.5, 15, 3.5)
        tissu(h, blouse, g + 52 + k); plis(h, "manche", g + 53 + k); bas_dechire(h, 4, g + 54 + k, .8, .6)
        vetir(t, h)
        z = t.tour
        for i in range(3):
            m = trait(z, -1.4 + i * .3, 7.0 + i * .9, 1.2 + i * .3, 7.3 + i * .9, .3); z.pose(m, c255(120, 24, 30)); z.r -= m * .1
        B.append(b(os, x, -2, -1.75, 3.5, 15, 3.5, t, nom="bras"))
        B.append(doigts(ton * .9, os, x - .1, 12.4, long=3.0))
    for os, k in (("right_leg", 0), ("left_leg", 1)):
        t = chair_t(3.5, 12, 3.5, ton, g + 60 + k, veines=1.0)
        crasse(t, 8, 14, g + 61, k=.85); sang(t.tour, coulees(t.tour, -2, 2, 4, 10.5, 5, g + 62 + k), .3)
        z = t.tour
        for i in range(4):
            z.fonce(trait(z, -1.5 + i, 11.2, -1.5 + i, 12, .12, .1), .3)
        B.append(b(os, -1.8, 0, -1.8, 3.6, 12, 3.6, t, COTES, nom="jambe"))
    pose = {"head": (.34, -.10, .18), "right_arm": (-.22, 0, .10), "left_arm": (-.75, .10, -.10), "right_leg": (.05, 0, 0), "left_leg": (-.12, 0, 0)}
    return B + [lueur(2.0, -4.6, .5, .5, c255(214, 236, 255))], dict(pose=pose, buste=(.20, -.05, .06))


# ------------------------------------------------------------------------------------------------ 5. Le Demi-crâne
def soldat():
    """Soldat : la moitié du visage jusqu'à l'os, un tibia à nu, le casque fendu."""
    g, ton = 4900, c255(146, 136, 112)
    cam = [c255(92, 98, 58), c255(48, 62, 38), c255(112, 88, 56), c255(28, 28, 24)]
    B = []
    im = fin(crane(ton, g))
    f = im[AVANT]
    os_, om = IVOIRE, IVOIRE * np.array([.62, .5, .44], np.float32)
    rg = np.random.default_rng(3)                                                          # côté droit de l'image : le crâne
    for y in range(32):
        x0 = 15 + int(rg.integers(0, 3)) + (2 if 8 < y < 14 else 0)
        px(f, x0 - 1, y, 1, 1, c255(120, 26, 28)); px(f, x0, y, 32, 1, os_ * (1.02 - .012 * y)); px(f, x0, y, 1, 1, om)
    for x, y, w, h in ((20, 4, 1, 5), (21, 8, 2, 1), (28, 3, 1, 6), (18, 20, 3, 1), (29, 18, 3, 1), (22, 2, 1, 2)):
        px(f, x, y, w, h, om)
    px(f, 18, 20, 12, 2, os_ * 1.12)
    orbite(f, 19, 10, 9, 8)
    px(f, 13, 15, 6, 6, c255(24, 8, 12)); px(f, 13, 14, 3, 1, c255(24, 8, 12)); px(f, 15, 15, 1, 5, om)
    px(f, 3, 10, 11, 9, c255(50, 26, 32), .8); oeil_nu(f, 5, 11, 6, c255(214, 190, 120), (1, 0))
    px(f, 3, 9, 11, 2, ton * .45)
    px(f, 4, 23, 26, 9, c255(80, 18, 20)); px(f, 5, 24, 25, 8, NOIR); dents(f, range(5, 30, 3), 23, 5, 2, g=9); px(f, 15, 22, 17, 1, om)
    q = im[GAUCHE]
    for y in range(6, 32):
        x1 = 15 + int(rg.integers(0, 4)) - (y > 24) * 3
        px(q, 0, y, x1, 1, os_ * (.98 - .012 * y)); px(q, x1, y, 1, 1, c255(120, 26, 28))
    px(q, 3, 18, 10, 2, om); px(q, 0, 23, 9, 9, c255(40, 8, 12)); dents(q, (0, 3, 6), 23, 5, 2, g=10)
    B.append(Boite("head", -4, -8, -4, 8, 8, 8, img=im, nom="tête"))
    B.append(lueur(1.55, -4.55, c=c255(255, 190, 90)))
    m = machoire_t(6, 2, 3, ton, g + 9)
    px(m[AVANT], 13, 3, 12, 9, os_ * .85); px(m[AVANT], 12, 2, 1, 9, c255(120, 26, 28)); px(m[GAUCHE], 0, 2, 12, 9, os_ * .75)
    B.append(Boite("head", -3, -.5, -4.3, 6, 2, 3, img=m, piv=(0, -1, -1.2), r=(.26, 0, .05), nom="mâchoire"))
    c = T(9.25, 4.5, 9.25)
    camouflage(c, [x * .95 for x in cam], g + 20, .5)
    z = c.tour
    z.a[:] = 1 - poly(z, [(.4, 5), (1.2, 2.6), (2.2, 3.0), (2.8, .9), (3.8, 1.9), (4.6, .3), (6.2, 5)])
    coutureh(z, 3.6, -40, 40); z.pose(rect(z, -40, 3.7, 40, 4.2) * z.a, c255(40, 42, 30), .7)
    c.dessus.fonce(trait(c.dessus, 1.5, -1, 4.0, -5.0, .35, .06), .2)
    B.append(b("head", -4.625, -9.7, -4.625, 9.25, 4.5, 9.25, c, COTES | DESSUS, piv=(0, -8, 0), r=(-.05, 0, .06), nom="casque"))
    t = T(8, 12, 4)
    camouflage(t, cam, g + 30); plis(t, "torse", g + 31, 1.2); ceinture(t.tour, 10.8, 11.8, c255(52, 50, 34), None)
    B.append(b("body", -4, 0, -2, 8, 12, 4, t, COTES | DESSUS, nom="torse"))
    v = T(8.5, 7.5, 4.75)
    kaki = c255(108, 104, 70)
    tissu(v, kaki, g + 33, fil=(6, 6))
    z = v.tour
    for y in (.9, 1.7, 2.5):
        coutureh(z, y, -40, 40)
    for x in (-2.6, 0, 2.6):
        poche(z, x - 1.15, 3.6, x + 1.15, 6.9, 1.0, kaki * .92)
    sang(z, np.maximum(tache(z, 2.4, 1.5, 1.9, g + 35, 5, 4, 1.0, .5), coulees(z, .5, 4.4, 0, 6, 6, g + 36)), .55, .95)
    trou(v, -2.2, 2.2, .5, .5, g + 37)
    B.append(b("body", -4.25, .5, -2.375, 8.5, 7.5, 4.75, v, COTES, nom="gilet"))
    for os, x, k in (("right_arm", -3, 0), ("left_arm", -1, 1)):
        t = bras(ton, g + 50 + k)
        h = T(4, 12, 4)
        camouflage(h, cam, g + 52); plis(h, "manche", g + 53 + k, 1.3); bas_dechire(h, 9 - 3.6 * k, g + 54 + k, 1.2, .55)
        vetir(t, h)
        if k:
            z = t.tour
            viande(z, ellipse(z, 0, 8, 1.6, 2.4, 0, .1, .3, g), g + 55); m = rect(z, -.35, 6.2, .35, 9.8, .05, .2); z.pose(m, IVOIRE); z.r += m * .2
        B.append(b(os, x, -2, -2, 4, 12, 4, t, nom="bras"))
    t = T(4, 12, 4)
    camouflage(t, cam, g + 60); plis(t, "jambe", g + 61, 1.2); crasse(t, 7, 14, g + 62); bottes(t, 8.2, c255(52, 42, 34), c255(24, 20, 18), g + 63, c255(140, 128, 100))
    B.append(b("right_leg", -2, 0, -2, 4, 12, 4, t, COTES | DESSUS, nom="jambe"))
    t = chair_t(4, 4.5, 4, ton, g + 64)
    h = T(4, 4.5, 4)
    camouflage(h, cam, g + 60); plis(h, "jambe", g + 65, 1.2); bas_dechire(h, 3.8, g + 66, 1.2, .6); vetir(t, h)
    sang(t.tour, coulees(t.tour, -8, 8, 2, 4.6, 12, g + 67), .5); viande(t.dessous, np.ones_like(t.dessous.a), g + 68)
    B.append(b("left_leg", -2, 0, -2, 4, 4.5, 4, t, nom="cuisse"))
    B.append(b("left_leg", -.7, 4.2, -.4, 1.4, 5.0, 1.4, os_t(1.375, 5, 1.375, g + 69, .3), COTES, nom="tibia"))
    t = T(4, 12, 4)
    for z in t.zones:
        z.c[:] = c255(60, 14, 16)
    bottes(t, 8.2, c255(52, 42, 34), c255(24, 20, 18), g + 70, c255(140, 128, 100)); sang(t.tour, coulees(t.tour, -8, 8, 8, 11, 12, g + 71), .5)
    i = fin(t)
    n = int(9 * N)
    bo = {k: (v[n:] if k in (DROITE, AVANT, GAUCHE, ARRIERE) else v) for k, v in i.items()}
    bo[DESSUS] = bo[DESSUS] * 0 + np.append(c255(70, 14, 16), 1); px(bo[DESSUS], 3, 3, 10, 10, c255(120, 34, 34)); px(bo[DESSUS], 5, 6, 6, 6, IVOIRE)
    B.append(Boite("left_leg", -2, 9, -2, 4, 3, 4, faces=COTES | DESSUS, img=bo, nom="botte"))
    pose = {"head": (.05, .22, -.16), "right_arm": (-1.25, .02, .06), "left_arm": (-.6, .05, -.22), "right_leg": (-.28, 0, 0), "left_leg": (.32, 0, -.05)}
    return B, dict(pose=pose, buste=(.17, -.10, -.07))


TOUS = [("Le Décroché", decroche), ("L'Éventré", eventre), ("La Nuque brisée", nuque), ("La Patiente", patiente), ("Le Demi-crâne", soldat)]
