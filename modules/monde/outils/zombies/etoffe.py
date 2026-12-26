"""Vêtements des zombies : tissus, plis, coutures, déchirures, chaussures, cheveux, coiffes."""
from chair import *


def tissu(t, c, g, grain=.07, chine=.06, fil=(5, 5)):
    """Couleur, trame et nuances d'un tissu ; relief léger de la trame."""
    for z in t.zones:
        n1, n2, n3 = bruit(z, g, .30, .30, 3), bruit(z, g + 1, fil[0], fil[1], 2), bruit(z, g + 2, 1.2, 1.2, 2)
        z.c[:] = np.asarray(c, np.float32)
        z.c = z.c * (1 + (n1 - .5) * chine * 4 + (n3 - .5) * chine * 1.6 + (n2 - .5) * grain * 2)[..., None]
        z.r += n2 * .018


def pli(z, x0, y0, long, ang, courbe, amp, larg):
    a, b = dx(z, x0), z.y - y0
    ca, sa = np.cos(ang), np.sin(ang)
    u, v = a * ca + b * sa, -a * sa + b * ca
    v = v - courbe * u * u
    z.r += amp * np.exp(-(v / larg) ** 2) * np.clip(1 - (u / long) ** 2, 0, 1)


def plis(t, genre, g, k=1.0):
    """Plis placés là où le vêtement travaille : coude, aisselle, taille, genou, cheville."""
    rg = np.random.default_rng(g)
    z = t.tour
    u = rg.uniform
    if genre == "manche":
        for i in range(7):
            pli(z, u(-8, 8), u(3.8, 7.0), u(1.8, 3.4), u(-.45, .45), u(-.10, .10), .15 * k * u(.6, 1.1), u(.22, .40))
        for i in range(4):
            pli(z, u(-8, 8), u(.4, 2.4), u(1.6, 2.6), u(.5, 1.0) * rg.choice([-1, 1]), 0, .11 * k, u(.24, .40))
        for i in range(4):
            pli(z, u(-8, 8), u(8.6, 10.6), u(1.4, 2.6), u(-.22, .22), u(-.1, .1), .13 * k, u(.18, .30))
    elif genre == "torse":
        for sg in (-1, 1):
            for i in range(3):
                pli(z, sg * u(2.4, 3.8), 1.6 + i * 1.2 + u(-.3, .3), u(1.9, 2.8), sg * -u(.45, .85), sg * .05, .13 * k, u(.24, .40))
                pli(z, 12 + sg * u(2.2, 3.8), 1.6 + i * 1.3 + u(-.3, .3), u(1.9, 3.0), sg * u(.45, .85), 0, .13 * k, u(.24, .40))
        for i in range(6):
            pli(z, u(-12, 12), u(7.6, 10.4), u(1.6, 3.2), u(-.30, .30), u(-.06, .06), .13 * k, u(.22, .40))
    elif genre == "jambe":
        for i in range(6):
            pli(z, u(-8, 8), u(4.4, 7.0), u(1.4, 2.6), u(-.32, .32), u(-.10, .10), .15 * k * u(.6, 1.1), u(.20, .38))
        for i in range(5):
            pli(z, u(-8, 8), u(8.2, 10.8), u(1.6, 3.0), u(-.16, .16), u(-.08, .08), .16 * k, u(.18, .32))
        for sg in (-1, 1):
            pli(z, sg * 1.2, u(.8, 1.4), 1.8, sg * u(.4, .7), 0, .11 * k, .30)


def couture(z, x, y0, y1, c=None, pas=.36):
    """Couture verticale : creux, et fil clair en pointillé si une couleur est donnée."""
    m = trait(z, x, y0, x, y1, .10, .08)
    z.fonce(m, .62)
    z.r -= m * .08
    if c is not None:
        p = trait(z, x + .17, y0, x + .17, y1, .075) * (np.abs((z.y / pas) % 1 - .5) < .30)
        z.pose(p, c, .85)


def coutureh(z, y, x0, x1, c=None, pas=.36, creux=.62):
    m = rect(z, x0, y - .05, x1, y + .05, .06)
    z.fonce(m, creux)
    z.r -= m * .08
    if c is not None:
        p = rect(z, x0, y + .13, x1, y + .205) * (np.abs((z.s / pas) % 1 - .5) < .30)
        z.pose(p, c, .85)


def ourlet(z, y, g, h=.55, c=None):
    """Bas de vêtement : bande cousue."""
    b = doux(y - h - .04, y - h + .04, z.y)
    z.r += b * .05
    m = np.exp(-((z.y - (y - h)) / .06) ** 2)
    z.fonce(m, .60)
    if c is not None:
        p = (np.abs(z.y - (y - h - .14)) < .04) * (np.abs((z.s / .34) % 1 - .5) < .30)
        z.pose(p.astype(np.float32), c, .8)


def crasse(t, y0, y1, g, c=c255(66, 52, 38), k=.75):
    """Boue et poussière qui montent du bas, irrégulières."""
    for z in t.zones:
        n = bruit(z, g, .8, .5, 4, .6)
        z.pose(doux(y0, y1, z.y + (n - .5) * 3.2), c, k)


def usure(t, g, x, y, rx, ry, k=.5, c=None):
    """Tissu passé, plus clair, là où il frotte."""
    z = t.tour
    m = ellipse(z, x, y, rx, ry, 0, max(rx, ry) * .9, .25, g, .7) * k
    if c is None:
        z.fonce(m, 1.45)
    else:
        z.pose(m, c)


def bas_dechire(t, y, g, amp=1.2, f=.55):
    """Bord du bas en lambeaux : coupe la toile sous une ligne irrégulière."""
    for z in t.zones:
        n = bruit(z, g, f, .02, 3, .55) + .22 * bruit(z, g + 1, 2.6, .02, 1)
        lim = y + (n - .62) * 2 * amp
        m = bord(z.y - lim)
        fr = doux(.55, .05, lim - z.y) * m
        eff = bruit(z, g + 2, 5.5, .6, 1)
        z.fonce(fr * doux(.4, .7, eff), 1.35)
        z.fonce(np.exp(-((lim - z.y) / .10) ** 2), .62)
        z.a *= m
    return t


def trou(t, x, y, rx, ry, g, ang=0.0, fils=None, dechire=.34, f=1.3):
    """Trou dans le tissu : bords effilochés, fils qui pendent."""
    for z in t.zones:
        m = ellipse(z, x, y, rx, ry, ang, .03, dechire, g, f)
        bd = np.clip(flou(m, .16, z.boucle) * 2.2, 0, 1) * (1 - m)
        n = bruit(z, g + 9, 5, 5, 2)
        if fils is not None:
            z.pose(bd * doux(.35, .6, n), fils, .85)
        else:
            z.fonce(bd, 1.22)
        z.fonce(np.exp(-((m - .5) / .35) ** 2) * (m > .05), .55)
        z.r += bd * .07
        garde = np.zeros_like(m)
        if fils is not None:                                     # fils de trame restés tendus en travers
            rg = np.random.default_rng(g)
            for i in range(int(2 + ry * 3)):
                yy = y + rg.uniform(-.85, .85) * ry
                garde = np.maximum(garde, trait(z, x - rx * 1.2, yy, x + rx * 1.2, yy + rg.uniform(-.12, .12), .085) * m)
            z.pose(garde, np.asarray(fils) * .95)
        z.a *= 1 - np.clip(m - garde, 0, 1)
    return t


def vetir(base, haut, garder=False, ombre=.55):
    """Porte un vêtement (toile à trous) sur la peau : ombre portée dans les trous et sous les bords. garder = reste sur la couche du dessus."""
    for b, h in zip(base.zones, haut.zones):
        d = int(.10 * E)
        a = np.roll(h.a, (d, d // 2), (0, 1)) if h.a.shape[0] > 3 * d else h.a
        o = np.clip(flou(np.maximum(a, h.a), .16, h.boucle) * 1.5, 0, 1) * (1 - h.a)
        b.c = b.c * (1 - o * ombre)[..., None]
        if not garder:
            m = h.a[..., None]
            b.c = b.c * (1 - m) + h.c * m
            b.r = b.r * (1 - h.a) + (h.r + .10) * h.a
            b.b = b.b * (1 - h.a) + h.b * h.a
        else:
            b.c = b.c * (1 - .5 * h.a)[..., None]


def bottes(t, y, c, semelle, g, lacets=None, brille=.35, bout=True, revers=None):
    """Chaussure montante de y jusqu'au sol : tige, bout renforcé, laçage, semelle crantée."""
    for z in t.zones:
        n = bruit(z, g, 1.4, 1.4, 3)
        m = bord(y - z.y)
        cc = np.asarray(c, np.float32) * (.86 + .28 * n)[..., None]
        z.c = z.c * (1 - m[..., None]) + cc * m[..., None]
        z.r = z.r * (1 - m) + m * (.10 + .03 * n)
        z.b = np.maximum(z.b * (1 - m), m * brille)
        z.a = np.maximum(z.a, m)
        z.fonce(np.exp(-((z.y - y) / .10) ** 2) * m, .55)
        if bout and z.boucle:
            b = ellipse(z, 0, 11.9, 2.3, 1.35, 0, .05)
            z.r += b * .10
            z.fonce(np.exp(-((b - .5) / .3) ** 2) * (np.abs(b - .5) < .49), .6)
            z.fonce(ellipse(z, -.5, 10.9, .9, .25, 0, .4), 1.35)
        if lacets is not None and z.boucle:
            z.fonce(rect(z, -1.0, y + .25, 1.0, 10.75), .46)
            yy = np.ceil(y * 4 + 2) / 4
            while yy < 10.4:                                                                       # calés sur les pixels : laçage net
                z.pose(rect(z, -.75, yy, .75, yy + .25), lacets, .95)
                for sg in (-1, 1):
                    z.pose(rect(z, sg * 1.125 - .125, yy, sg * 1.125 + .125, yy + .25), c255(176, 164, 140), .85)
                yy += .5
        if revers is not None:
            r = rect(z, -20, y - .05, 20, y + .75, .04)
            z.pose(r, revers)
            z.r += r * .08
        s = bord(11.42 - z.y)
        z.pose(s, semelle)
        z.fonce(np.exp(-((z.y - 11.42) / .07) ** 2), .5)
        z.fonce(s * (np.abs((z.s / .5) % 1 - .5) < .16) * (z.y > 11.7), .55)
        z.r += s * .06
        z.b *= 1 - s
    return t


def cheveux(t, c, g, haut, cote, nuque, front=None, epais=.5, clair=1.5, trous=0.0):
    """Cheveux peints mèche par mèche. haut, cote, nuque : hauteur où ils s'arrêtent (front, tempes, nuque)."""
    c = np.asarray(c, np.float32)
    for z in t.zones:
        if z is t.dessous:
            z.a[:] = 0
            continue
        x = np.abs(dx(z, 0))
        lim = np.where(x < 3.6, haut, np.where(x < 12, cote, nuque)).astype(np.float32)
        lim = np.interp(x.ravel(), [0, 3.0, 4.2, 7.4, 8.6, 11.6, 13.0, 16], [haut, haut + .2, cote - .6, cote - .4, cote, cote + .3, nuque, nuque]).reshape(x.shape)
        me = bruit(z, g, 2.6, .10, 2, .6)
        fi = bruit(z, g + 1, 7.5, .35, 2, .6)
        if z is t.dessus:
            r = np.hypot(z.x, z.y + 3.6)
            an = np.arctan2(z.y + 3.6, z.x)
            me = .5 + .5 * np.sin(an * 11 + bruit(z, g + 3, .5, .5, 2) * 7)
            fi = .5 + .5 * np.sin(an * 43 + bruit(z, g + 4, 1.0, 1.0, 2) * 9)
            m = np.ones_like(z.a)
        else:
            m = bord(z.y - (lim + (me - .5) * 1.7 * epais + (fi - .5) * .5))
        z.c[:] = c
        z.c = z.c * (.58 + .62 * me * .6 + .5 * fi * .62)[..., None]
        z.fonce(doux(.74, .92, fi) * doux(.4, .8, me), clair)
        z.r += .16 * me + .06 * fi
        z.fonce(np.exp(-((z.y - lim) / .25) ** 2), .72)
        if trous:
            n = bruit(z, g + 6, .8, .8, 3)
            m = m * (n > trous)
        z.a = m.astype(np.float32)
    return t


def ceinture(z, y0, y1, c, boucle=c255(190, 160, 90), g=5, passants=True):
    m = rect(z, -50, y0, 50, y1, .04)
    n = bruit(z, g, 2, 2, 2)
    z.c = z.c * (1 - m[..., None]) + np.asarray(c) * (.85 + .3 * n)[..., None] * m[..., None]
    z.r = z.r * (1 - m) + .12 * m
    z.b = np.maximum(z.b, m * .3)
    if boucle is not None:
        b = rect(z, -.75, y0 - .08, .75, y1 + .08, .04, .12)
        i = rect(z, -.46, y0 + .16, .46, y1 - .16, .04)
        z.pose(b, boucle)
        z.pose(i, np.asarray(c) * .7)
        z.pose(trait(z, -.1, (y0 + y1) / 2, .6, (y0 + y1) / 2, .13), boucle)
        z.r += b * .10 - i * .06
        z.b = np.maximum(z.b, b * .9)
    if passants:
        for x in (-2.9, 2.9, 6.1, -6.1, 10, -10):
            p = rect(z, x - .2, y0 - .12, x + .2, y1 + .12, .04)
            z.fonce(p, 1.25)
            z.r += p * .06


def poche(z, x0, y0, x1, y1, rabat=0.0, c=None, bouton=None, k=.09):
    """Poche plaquée, avec rabat éventuel."""
    m = rect(z, x0, y0, x1, y1, .04, .12)
    o = np.clip(flou(m, .14, z.boucle) * 1.8, 0, 1) * (1 - m)
    z.fonce(o, .62)
    z.r += m * k
    if c is not None:
        z.pose(m, c)
    i = rect(z, x0 + .16, y0 + .16, x1 - .16, y1 - .16, .03)
    j = rect(z, x0 + .24, y0 + .24, x1 - .24, y1 - .24, .03)
    z.fonce(np.clip(i - j, 0, 1), .74)
    if rabat:
        r = rect(z, x0 - .06, y0 - .05, x1 + .06, y0 + rabat, .04, .1)
        z.fonce(np.clip(flou(r, .10, z.boucle) * 1.7, 0, 1) * (1 - r), .6)
        z.r += r * k * .9
        z.fonce(r, 1.07)
        if bouton is not None:
            z.pose(ellipse(z, (x0 + x1) / 2, y0 + rabat * .62, .17, .17), bouton)
            z.b = np.maximum(z.b, ellipse(z, (x0 + x1) / 2, y0 + rabat * .62, .17, .17) * .8)


def carreaux(t, a, b, c, p=2.0):
    """Tissu à carreaux de bûcheron : bandes croisées et filet clair."""
    for z in t.zones:
        u, v = np.abs((z.s / p) % 1 - .5) * 2, np.abs(((z.y + .5) / p) % 1 - .5) * 2
        mu, mv = doux(.46, .52, u), doux(.46, .52, v)
        tr = .5 + .5 * np.sign(np.sin((z.s + z.y) * 2 * np.pi / .25))
        col = np.asarray(a) * np.ones(z.s.shape + (1,), np.float32)
        k = (mu + mv) / 2
        z.pose(np.ones_like(z.a), a)
        z.pose(k * (.80 + .20 * tr), b)
        fu, fv = np.exp(-(((z.s / p) % 1 - .25) / .030) ** 2), np.exp(-((((z.y + .5) / p) % 1 - .25) / .030) ** 2)
        z.pose(np.maximum(fu, fv), c, .38)
        n1, n2 = bruit(z, 77, .4, .4, 3), bruit(z, 78, 5, 5, 2)
        z.c = z.c * (1 + (n1 - .5) * .30 + (n2 - .5) * .16)[..., None]
        z.r += n2 * .015


def camouflage(t, cols, g, f=.42):
    """Taches de camouflage à bords nets."""
    for z in t.zones:
        z.c[:] = cols[0]
        for i, c in enumerate(cols[1:]):
            n = bruit(z, g + 11 * i, f, f * .8, 3, .55)
            z.pose(bord((.55 + .015 * i - n) * 2.2, .10), c)
        n1, n2 = bruit(z, g + 50, .4, .4, 3), bruit(z, g + 51, 5, 5, 2)
        z.c = z.c * (1 + (n1 - .5) * .26 + (n2 - .5) * .14)[..., None]
        z.r += n2 * .016


def jean(t, c, g, dehors=1, fil=c255(196, 140, 70), clair=.55):
    """Jean : trame verticale, cuisses et genoux passés, coutures à fil orange, poches."""
    c = np.asarray(c, np.float32)
    tissu(t, c, g, .10, .05, (7, 1.6))
    z = t.tour
    usure(t, g + 3, .1, 4.2, 1.5, 3.4, clair, c * 1.75 + .06)
    usure(t, g + 4, 8, 4.0, 1.5, 3.0, clair * .6, c * 1.6 + .05)
    plis(t, "jambe", g, 1.0)
    couture(z, 4.0 * dehors, 0, 12, fil)
    couture(z, -4.0 * dehors, 0, 12, None)


def lettres(z, mot, x, y, h, c, k=1.0, ombre=True):
    """Mot en capitales (police pixel 3 x 5 élargie), centré en x : écussons « POLICE », numéro de détenu."""
    P = {"P": "111 101 111 100 100", "O": "111 101 101 101 111", "L": "100 100 100 100 111", "I": "111 010 010 010 111", "C": "111 100 100 100 111", "E": "111 100 111 100 111",
         "0": "111 101 101 101 111", "1": "010 110 010 010 111", "2": "111 001 111 100 111", "3": "111 001 011 001 111", "4": "101 101 111 001 001", "7": "111 001 010 010 010", "5": "111 100 111 001 111",
         "8": "111 101 111 101 111", "9": "111 101 111 001 111", "6": "111 100 111 101 111", "-": "000 000 111 000 000"}
    p = h / 5
    l = len(mot) * 4 * p - p
    m = np.zeros_like(z.a)
    for i, ch in enumerate(mot):
        for r, ligne in enumerate(P[ch].split()):
            for q, v in enumerate(ligne):
                if v == "1":
                    x0 = x - l / 2 + (i * 4 + q) * p
                    m = np.maximum(m, rect(z, x0 - .004, y + r * p - .004, x0 + p + .004, y + (r + 1) * p + .004))
    z.pose(m, c, k)
    return m
