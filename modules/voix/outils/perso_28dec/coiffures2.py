"""Coiffures et barbes de la version 2 : une coque aux pointes découpées, une calotte bombée, et des mèches en volume (petites boîtes effilées, plantées dans la coque).

Tour de tête : abscisse 0 à 4W (droite : 0 = dos ; puis devant, gauche, dos), W = largeur de la coque.
"""
from visage2 import *

W0 = 8.7


def tch(c):
    q = rgb(c)
    if isinstance(q, Sym):                      # dans le jeu : les cinq tons des cheveux sont calculés avec la vraie couleur (voir Couleurs2.java)
        return dict(n=V("ch_n"), o=V("ch_o"), c=V("ch_c"), l=V("ch_l"), ll=V("ch_ll"))
    sombre = q.mean() < 60
    return dict(n=som(c, .50), o=som(c, .27), c=hx(c), l=cla(c, .13 if sombre else .22), ll=cla(c, .26 if sombre else .44))


def meche(x, y0, L_, w, dx, t, rg, creux=.35):
    """Une mèche peinte : large à la racine, pointue au bout, un bord sombre, un reflet."""
    x1, y1 = x + dx, y0 + L_
    b = dx * creux + rg.uniform(-.08, .08)
    m = y0 + L_ * .55
    d = f"M{x - w / 2:.2f},{y0} C{x - w * .62 + b:.2f},{m:.2f} {x1 - w * .30:.2f},{y1 - L_ * .16:.2f} {x1:.2f},{y1:.2f} C{x1 + w * .34:.2f},{y1 - L_ * .20:.2f} {x + w * .62 + b:.2f},{m:.2f} {x + w / 2:.2f},{y0} Z"
    base = [t["c"], t["c"], mel(t["c"], t["l"], .45), mel(t["c"], t["o"], .5)][int(rg.integers(4))]
    g, u = grad([(0, mel(base, t["o"], .75)), (.22, base), (.42, mel(base, t["l"], .7)), (.62, base), (1, mel(base, t["o"], .8))], 0, y0, 0, y1, True)
    ombre = f"M{x + w * .5:.2f},{y0} C{x + w * .62 + b:.2f},{m:.2f} {x1 + w * .34:.2f},{y1 - L_ * .20:.2f} {x1:.2f},{y1:.2f} C{x1 + w * .06:.2f},{y1 - L_ * .24:.2f} {x + w * .30 + b:.2f},{m:.2f} {x + w * .22:.2f},{y0} Z"
    r0, r1 = y0 + L_ * .20, y0 + L_ * .58
    ref = f"M{x - w * .22 + b * .5:.2f},{r0:.2f} C{x - w * .36 + b:.2f},{(r0 + r1) / 2:.2f} {x - w * .30 + b * 1.2:.2f},{r1:.2f} {x - w * .1 + b * 1.4:.2f},{r1 + L_ * .10:.2f} C{x - w * .16 + b:.2f},{r1:.2f} {x - w * .14 + b:.2f},{(r0 + r1) / 2:.2f} {x - w * .22 + b * .5:.2f},{r0:.2f} Z"
    return g + P(d, u) + P(ombre, t["o"], .85) + P(ref, t["ll"], .62) + L(d, t["n"], .05, .75)


def rideau(x0, x1, L_, t, w=1.0, dx=0., seed=1, y0=-.3, pas=.62, tour=None):
    """Rangées de mèches de x0 à x1 ; L_ et dx : nombre ou fonction de x. tour : longueur du tour (les bords se rejoignent)."""
    rg = np.random.default_rng(seed)
    fl = L_ if callable(L_) else (lambda x: L_)
    fd = dx if callable(dx) else (lambda x: dx)
    o = ""
    for couche, (k, dec) in enumerate(((1.0, 0), (.90, .5))):
        xs = np.arange(x0 + w * pas * dec, x1 + .01, w * pas)
        tt = t if couche else {**t, "c": t["o"], "l": t["c"], "ll": t["l"]}
        for x in rg.permutation(xs):
            l = fl(x) * k * rg.uniform(.93, 1.04)
            if l <= .15:
                continue
            m = meche(x, y0, l - y0, w * rg.uniform(1.0, 1.35), fd(x) + rg.uniform(-.12, .12), tt, rg)
            o += m
            if tour:
                for s in (-tour, tour):
                    if -2 < x + s < tour + 2:
                        o += f'<g transform="translate({s} 0)">{m}</g>'
    return o


def boucles(w, h, t, seed=1, r=.62, marge=0.):
    """Cheveux bouclés : anneaux serrés, au contour net ; marge : bord bosselé en haut et en bas."""
    rg = np.random.default_rng(seed)
    o = R(-1, marge, w + 2, h - 2 * marge, t["n"])
    pts = [(x + rg.uniform(-.14, .14) + (j % 2) * r * .6, y + rg.uniform(-.12, .12)) for j, y in enumerate(np.arange(marge * .9, h - marge * .8, r * .95)) for x in np.arange(-r, w + r, r * 1.2)]
    for x, y in pts:
        q = r * rg.uniform(.60, .78)
        a = rg.uniform(0, 360)
        o += f'<g transform="translate({x:.2f} {y:.2f}) rotate({a:.0f})"><circle r="{q:.2f}" fill="{t["o"]}"/><circle r="{q * .78:.2f}" fill="{t["c"]}"/><path d="M{-q * .1:.2f},{q * .1:.2f} A{q * .3:.2f},{q * .3:.2f} 0 1 1 {q * .35:.2f},{-q * .1:.2f}" fill="none" stroke="{t["n"]}" stroke-width="{q * .2:.2f}" stroke-linecap="round"/></g>'
        o += L(f"M{x - q * .5:.2f},{y - q * .25:.2f} A{q * .62:.2f},{q * .62:.2f} 0 0 1 {x + q * .1:.2f},{y - q * .58:.2f}", t["ll"], q * .20, .75)
    return o


def reg_meche(t, larg=1.2, long_=4, seed=3, n=16, pointe=True, tresse=False, locks=False):
    """Image d'une mèche en volume (partagée par toutes les mèches de la coupe)."""
    rg = np.random.default_rng(seed)
    if tresse:
        o = R(0, 0, 1, 1, t["o"])
        nb = max(2, int(round(long_ / larg / .62)))
        for i in range(nb + 1):
            y = (i - .5) / nb
            for s in (0, 1):
                yy = y + s * .5 / nb
                a, b = (0, .60) if s == 0 else (1, .40)
                hh = 1.02 / nb
                d = f"M{a},{yy - hh * .45:.3f} C{(a + b) / 2},{yy - hh * .50:.3f} {b},{yy + hh * .05:.3f} {b},{yy + hh * .45:.3f} C{(a + b) / 2},{yy + hh * .55:.3f} {a},{yy + hh * .45:.3f} {a},{yy + hh * .35:.3f} Z"
                g, u = grad([(0, t["l"]), (.45, t["c"]), (1, t["o"])])
                o += g + P(d, u) + f'<path d="{d}" fill="none" stroke="{t["n"]}" stroke-width=".035"/>'
        return Region(1, 1, n * long_, o)
    if locks:
        o = R(0, 0, 1, 1, t["c"]) + R(.68, 0, .32, 1, t["o"]) + R(.18, 0, .14, 1, t["l"], .8)
        for i in range(int(long_ * 2.2)):
            y = (i + .5) / (long_ * 2.2)
            o += L(f"M0,{y:.3f} C.3,{y + .035:.3f} .7,{y + .035:.3f} 1,{y - .01:.3f}", t["n"], .018, .8)
        r = Region(1, 1, 1, o)
        r.n, r.pw, r.ph = n, int(larg * n), int(long_ * n)
        return r
    g, u = grad([(0, t["o"]), (.25, t["c"]), (.45, t["l"]), (.70, t["c"]), (1, t["o"])])
    o = g + R(0, 0, 1, 1, u) + P("M.74,0 C.80,.4 .74,.8 .70,1 L1,1 L1,0 Z", t["o"], .9) + P("M.20,.14 C.12,.36 .18,.56 .30,.72 C.26,.5 .28,.3 .34,.14 Z", t["ll"], .75)
    o += L("M.50,0 C.42,.35 .50,.7 .52,1", t["n"], .035, .8) + L("M.72,0 C.78,.4 .70,.8 .66,1", t["n"], .035, .8)
    r = Region(1, 1, 1, o)
    r.n, r.pw, r.ph = n, int(larg * n * 1.4), int(long_ * n)
    return r


def ruban(os_, pts, tailles, reg, normale=(0, 0, -1), bout=False, dessus=False, dos=True, nom="mèche", etale=False):
    """Mèche en volume qui suit des points ; tailles : (demi-largeur, demi-épaisseur) à chaque point ; normale : le côté qu'on voit."""
    pts = [np.array(p, float) for p in pts]
    n0 = np.array(normale, float)
    sec = []
    for i, p in enumerate(pts):
        dr = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        dr /= np.linalg.norm(dr)
        n = n0 - dr * (n0 @ dr)
        n /= np.linalg.norm(n)
        s = np.cross(dr, n)                                          # vers la gauche de l'image quand on regarde la face
        s /= np.linalg.norm(s)
        w, e = tailles[i]
        sec.append((p + s * w + n * e, p - s * w + n * e, p + s * w - n * e, p - s * w - n * e))
    V, m = [], len(pts) - 1
    for i in range(m):
        a, b = sec[i], sec[i + 1]
        f = AVANT | DROITE | GAUCHE | (ARRIERE if dos else 0) | (DESSUS if dessus and i == 0 else 0) | (DESSOUS if bout and i == m - 1 else 0)
        v = Vol(os_, ((0, 1, 0, 1), 0), ((0, 1, 0, 1), 1), None, faces=f, nom=nom)
        v.c = dict(hdg=a[0], hgg=a[1], hda=a[2], hga=a[3], bdg=b[0], bgg=b[1], bda=b[2], bga=b[3])
        q = reg if m == 1 or etale else [Region(1, 1, 1, f'<g transform="translate(0 {-j}) scale(1 {m})">{reg.svg}</g>') for j in range(m)][i]
        if q is not reg:
            q.n, q.pw, q.ph = reg.n, reg.pw, max(2, reg.ph // m)
        for k in (AVANT, DROITE, GAUCHE, ARRIERE, DESSUS, DESSOUS):
            v.t[k] = (q, 0, 1)
        V.append(v)
    return V


def coque(t, prof, h, W=W0, y0=-8.55, w=1.0, dx=0., seed=1, n=20, faces=COTES, extra="", base=None):
    """Les quatre côtés de la coque, sur h unités de haut."""
    T4 = 4 * W
    svg = (base or "") + rideau(0, T4, prof, t, w, dx, seed, tour=T4) + extra
    e = W / 2
    return Vol("head", ((-e, e, -e, e), y0), ((-e, e, -e, e), y0 + h), Region(T4, h, n, svg), dims=(W, W), faces=faces, nom="coque")


def calotte(t, h=1.3, y=-8.5, bas=W0, haut=(-3.3, 3.3, -3.1, 3.3), dx=0., seed=2, raie=None, n=18, w=1.1, av=None):
    """Le dessus bombé : quatre pentes et un plat. raie : abscisse de la raie (les mèches partent de chaque côté)."""
    e = bas / 2
    T4 = 4 * bas
    pente = R(-1, -1, T4 + 2, 9, t["c"]) + rideau(0, T4, h * 1.9, t, w, dx, seed, y0=-h * .7, tour=T4)
    d = R(0, 0, 8, 8, t["c"])
    if raie is None:
        d += rideau(-1, 9, 5.4, t, 1.15, .6, seed + 1, y0=-1.2) + f'<g transform="translate(8 8) rotate(180)">{rideau(-1, 9, 4.4, t, 1.15, -.5, seed + 2, y0=-1)}</g>'
        d = R(0, 0, 8, 8, t["c"]) + f'<g transform="translate(8 8) rotate(180)">{rideau(-1, 9, 5.6, t, 1.15, .4, seed + 1, y0=-1.2)}</g>' + rideau(-1, 9, 9.6, t, 1.2, .8, seed + 2, y0=1.8).replace("", "")
    else:
        g = f'<g transform="translate({raie} 0) rotate(90) scale(1 -1)">{rideau(-1, 9, 8 - raie + .6, t, 1.15, .9, seed + 1, y0=0)}</g>'
        k = f'<g transform="translate({raie} 0) rotate(90)">{rideau(-1, 9, raie + .6, t, 1.15, .9, seed + 2, y0=0)}</g>'
        d += g + k + L(f"M{raie},-.5 L{raie},7", t["n"], .16)
    return Vol("head", (haut, y - h), ((-e, e, -e, e), y), Region(T4, h, n, pente), dims=(bas, bas), dessus=Region(8, 8, n, d), faces=COTES | DESSUS, nom="calotte")


def crane(t, a, tour=1.0, bas=5.6, devant=1.1, degrade=0., pointes=True):
    """Le cuir chevelu peint sur la tête : rien ne manque sous les pointes ; degrade : fondu vers la nuque (coupes rases)."""
    pe = tons(PEAU.get(a["peau"], a["peau"]))
    c = mel(t["o"], pe["o2"], .25)
    ligne = f"M-1,-1 H8 V3.3 C7.2,3.4 7.0,3.6 6.9,4.4 L5.9,4.4 L5.7,3.0 L3.2,3.0 C3.0,{bas} 2,{bas} -1,{bas} Z M16,-1 H33 V{bas} H24 C22,{bas} 21,{bas} 20.8,3.0 L18.3,3.0 L18.1,4.4 L17.1,4.4 C17,3.6 16.8,3.4 16,3.3 Z"
    if degrade:
        i = uid("m")
        g, u = grad([(0, "#fff", 1), (.30, "#fff", .92), (.62, "#fff", .5), (1, "#fff", 0)], 0, 0, 0, bas, True)
        c2 = mel(t["c"], pe["o2"], .12)
        to = f'{g}<mask id="{i}"><rect x="-1" y="-1" width="34" height="10" fill="{u}"/></mask><g mask="url(#{i})">' + P(ligne, c2) + "</g>"
    else:
        i = uid("m")
        g, u = grad([(0, "#fff", 1), (.74, "#fff", 1), (1, "#fff", 0)], 0, 0, 0, bas, True)
        to = f'{g}<mask id="{i}"><rect x="-1" y="-1" width="34" height="10" fill="{u}"/></mask><g mask="url(#{i})">' + P(ligne, c) + "</g>"
    dv = P(f"M-.2,-.2 H8.2 V{devant + 1.9} L7.55,{devant + 1.7} L7.35,{devant + .1} C6,{devant - .15} 2,{devant - .15} .65,{devant + .1} L.45,{devant + 1.7} L-.2,{devant + 1.9} Z", c if not degrade else mel(t["c"], pe["o2"], .12))
    return dict(tour=to, devant=dv, dessus=R(0, 0, 8, 8, c))


# ------------------------------------------------------------------------------------------------ les coupes
def zone(x, W=W0):
    """(face, position 0..1 sur la face) pour une abscisse du tour."""
    x = x % (4 * W)
    return int(x // W), (x % W) / W


def c_decoiffe(t, a):
    def L_(x):
        f, u = zone(x)
        return (3.6 + (.5 if u > .75 else 0) - 1.1 * (.35 < u < .7), 1.7 + .5 * np.sin(u * 9), 3.6 + (.5 if u < .25 else 0) - 1.1 * (.3 < u < .65), 4.7)[f]
    V = [coque(t, L_, 5.2, dx=lambda x: .45 if zone(x)[0] == 1 else .15, seed=4), calotte(t, 1.35, haut=(-3.5, 3.4, -3.3, 3.2), dx=.4, seed=5)]
    r = reg_meche(t)
    for p in (((-1.2, -9.3, -3.4), (-2.6, -8.3, -5.0), (-3.5, -6.7, -4.75)), ((.4, -9.5, -3.4), (-.6, -8.5, -5.2), (-1.7, -6.3, -4.8)), ((1.9, -9.5, -3.4), (1.5, -8.6, -5.2), (.5, -6.7, -4.85)), ((3.3, -9.3, -3.2), (3.4, -8.4, -4.9), (2.9, -6.5, -4.75))):
        V += ruban("head", p, ((1.0, .35), (.95, .32), (.12, .05)), r, (0, -.5, -1), dos=False)
    for p in (((-1.3, -9.6, -1.4), (-2.3, -11.3, -2.0)), ((1.8, -9.6, -.6), (2.6, -11.2, -1.4)), ((.2, -9.6, 1.4), (.9, -11.2, 1.6))):
        V += ruban("head", p, ((1.0, .55), (.10, .10)), r, (0, -.2, -1))
    return V, crane(t, a, bas=4.9)


def c_degrade(t, a):
    h = Region(33.6, 2.6, 18, boucles(33.6, 2.6, t, 3, .60))
    d = Region(8, 8, 16, boucles(8, 8, t, 4, .60))
    V = [Vol("head", ((-4.0, 4.0, -4.0, 4.0), -10.2), ((-4.2, 4.2, -4.2, 4.2), -7.7), h, dims=(8.4, 8.4), dessus=d, faces=COTES | DESSUS, nom="dessus bouclé"),
         Vol("head", ((-3.2, 3.2, -3.2, 3.2), -10.9), ((-4.0, 4.0, -4.0, 4.0), -10.2), h, dims=(8.4, 8.4), dessus=d, faces=COTES | DESSUS, nom="dessus bouclé")]
    return V, crane(t, a, bas=5.0, devant=.9, degrade=1)


def c_rase(t, a):
    k = crane(t, a, bas=5.8, devant=1.15, degrade=1)
    rg = np.random.default_rng(2)
    k["dessus"] = R(0, 0, 8, 8, mel(t["c"], tons(PEAU.get(a["peau"], a["peau"]))["o2"], .12)) + "".join(L(f"M{x:.2f},{y:.2f} l.05,.22", t["l"], .05, .45) for x, y in rg.uniform(0, 8, (160, 2)))
    return [], k


def c_carre(t, a):
    """Carré avec frange droite."""
    def L_(x):
        f, u = zone(x)
        return (8.1, 2.9 if .12 < u < .88 else 7.6, 8.1, 8.2)[f]
    V = [coque(t, L_, 8.6, seed=8, w=1.25, base=R(0, 0, 34.8, 7.75, t["o"]).replace('/>', '/>') if False else P("M0,0 H8.7 V8 H0 Z M17.4,0 H34.8 V8 H17.4 Z", t["o"])), calotte(t, 1.15, haut=(-3.4, 3.4, -3.4, 3.3), seed=9)]
    r = reg_meche(t, 1.4, 6)
    for s in (-1, 1):
        V += ruban("head", ((s * 3.9, -8.2, -4.0), (s * 4.05, -4.2, -4.25), (s * 3.75, .2, -4.35)), ((.75, .35), (.85, .38), (.45, .2)), r, (s * .15, 0, -1))
    V += ruban("head", ((0, -9.3, -3.4), (0, -8.2, -4.95), (0, -5.75, -4.7)), ((2.6, .3), (2.9, .3), (2.7, .06)), frange(t), (0, -.5, -1), dos=False)
    return V, crane(t, a, bas=7)


def frange(t):
    r = Region(5.6, 4, 18, R(0, 0, 5.6, 2.6, t["o"]) + rideau(.1, 5.5, 3.8, t, .9, 0, 6))
    r.svg = f'<svg x="0" y="0" width="1" height="1" viewBox="0 0 5.6 4" preserveAspectRatio="none">{r.svg}</svg>'
    r.w, r.h = 1, 1
    return r


def tiree(t, a, seed=11, devant=1.0):
    """Cheveux tirés en arrière : les mèches filent vers la nuque."""
    def L_(x):
        f, u = zone(x)
        return (2.4 + 3.2 * (1 - u), devant, 2.4 + 3.2 * u, 5.9)[f]

    def dx(x):
        f, u = zone(x)
        return (-1.9, 0, 1.9, 0)[f]
    return coque(t, L_, 6.2, W=8.5, dx=dx, seed=seed, w=.9), crane(t, a, bas=6.0)


def c_queue(t, a):
    c, k = tiree(t, a)
    V = [c, calotte(t, .95, bas=8.5, haut=(-3.4, 3.4, -3.2, 3.5), seed=12)]
    r, q = reg_meche(t), reg_meche(t, 2, 7, n=14)
    for p in (((.8, -8.95, -2.9), (-1.6, -8.4, -4.85), (-3.7, -6.0, -4.75)), ((1.4, -9.0, -2.9), (.0, -8.45, -4.95), (-2.0, -6.6, -4.8)), ((1.4, -8.95, -2.9), (3.0, -8.3, -4.75), (4.0, -6.3, -4.7))):
        V += ruban("head", p, ((1.15, .35), (1.0, .32), (.12, .05)), r, (0, -.5, -1), dos=False)
    for s in (-1, 1):
        V += ruban("head", ((s * 4.2, -7.0, -3.9), (s * 4.5, -4.6, -4.35), (s * 4.0, -2.0, -4.4)), ((.55, .28), (.5, .28), (.08, .05)), r, (s * .3, 0, -1))
    V += ruban("head", ((0, -7.3, 4.0), (0, -7.3, 5.3)), ((1.15, 1.05), (1.0, .9)), Region(1, 1, 16, R(0, 0, 1, 1, "#2f7f83") + R(0, .1, 1, .2, "#58aaad") + R(0, .7, 1, .2, "#1d5559")), (0, -1, 0), nom="élastique")
    V += ruban("head", ((0, -7.4, 4.9), (0, -6.9, 6.6), (0, -3.4, 7.2), (.2, .8, 6.3)), ((.95, .85), (1.6, 1.15), (1.5, 1.0), (.3, .15)), q, (0, -.9, 1), dessus=True)
    return V, k


def c_tresses(t, a):
    """Raie au milieu, deux tresses sur le devant des épaules."""
    c, k = tiree(t, a, 21, 1.0)
    V = [c, calotte(t, .85, bas=8.5, haut=(-3.4, 3.4, -3.2, 3.4), raie=4, seed=22)]
    r, q = reg_meche(t), reg_meche(t, 1.6, 8, tresse=True, n=16)
    for s in (-1, 1):
        V += ruban("head", ((s * .35, -8.8, -2.9), (s * 1.9, -8.35, -4.75), (s * 4.0, -5.9, -4.6)), ((1.0, .35), (1.15, .32), (.2, .08)), r, (0, -.5, -1), dos=False)
        V += ruban("head", ((s * 4.2, -4.2, 1.0), (s * 4.9, -1.4, -1.4), (s * 3.6, 1.6, -3.4), (s * 3.3, 5.6, -3.5)), ((.75, .65), (.85, .7), (.8, .65), (.5, .4)), q, (s * .5, 0, -1), nom="tresse")
        V += ruban("head", ((s * 3.3, 5.4, -3.5), (s * 3.25, 6.9, -3.5)), ((.45, .4), (.6, .15)), r, (s * .5, 0, -1))
    return V, k


def c_locks(t, a):
    c, k = tiree(t, a, 31, 1.0)
    V = [Vol("head", ((-4.3, 4.3, -4.3, 4.3), -8.6), ((-4.45, 4.45, -4.45, 4.45), -7.0), Region(34.4, 1.6, 18, boucles(34.4, 1.6, t, 3, .5)), dims=(8.6, 8.6), faces=COTES, nom="racines"),
         calotte(t, 1.0, y=-8.6, bas=8.6, raie=4, seed=32)]
    r = reg_meche(t, 1.0, 7, locks=True)
    for s in (-1, 1):
        for x, z_, l, n in ((4.55, -3.4, 6.2, (s, 0, -.6)), (4.65, -1.3, 7.6, (s, 0, 0)), (4.65, .9, 8.0, (s, 0, 0)), (4.55, 3.1, 8.2, (s, 0, .4)), (2.7, 4.6, 8.6, (0, 0, 1)), (.9, 4.7, 8.9, (0, 0, 1))):
            V += ruban("head", ((s * x, -7.9, z_), (s * (x + .15), -7.9 + l, z_ + (.1 if z_ > 0 else -.35))), ((.62, .5), (.42, .34)), r, n, bout=False, nom="lock", dos=False)
        V += ruban("head", ((s * 1.3, -9.0, -3.8), (s * 2.9, -8.2, -5.0), (s * 3.9, -4.2, -4.75)), ((.6, .4), (.55, .4), (.36, .3)), r, (0, -.4, -1), nom="lock", dos=False)
    return V, crane(t, a, bas=6.6)


def c_milong(t, a):
    def L_(x):
        f, u = zone(x)
        return (8.3, 6.4 if u < .10 or u > .90 else 0, 8.3, 8.9)[f]
    V = [coque(t, L_, 9.2, seed=41, w=1.15, dx=.15), calotte(t, 1.15, raie=4.6, seed=42)]
    r = reg_meche(t, 1.4, 6)
    for s, x in ((-1, .4), (1, .9)):
        V += ruban("head", ((x, -9.15, -2.9), (s * 2.0 + .3, -8.55, -4.95), (s * 4.0, -5.4, -4.9), (s * 4.0, -1.6, -4.8)), ((1.0, .35), (1.35, .4), (.9, .4), (.15, .1)), r, (0, -.4, -1))
        V += ruban("head", ((s * 4.3, -6, -3.4), (s * 4.9, -1.8, -3.6), (s * 4.2, 2.0, -3.6)), ((1.0, .5), (1.1, .55), (.2, .15)), r, (s, 0, -.8))
    V += ruban("head", ((0, -5, 4.3), (0, .4, 4.7), (0, 3.0, 4.0)), ((3.9, .5), (3.6, .5), (3.0, .1)), frange(t), (0, 0, 1), dos=False)
    return V, crane(t, a, bas=7)


def c_boucle(t, a):
    """Afro : un volume arrondi en trois étages."""
    h = Region(40, 2.6, 16, boucles(40, 2.6, t, 3, .66))
    d = Region(8, 8, 14, boucles(8, 8, t, 4, .66))
    e = [(-3.4, 3.4, -3.2, 3.6), (-5.1, 5.1, -4.7, 5.4), (-5.5, 5.5, -4.9, 5.8), (-4.7, 4.7, -3.0, 5.0)]
    ys = [-11.6, -9.6, -6.9, -4.2]
    V = []
    for i in range(3):
        v = Vol("head", (e[i], ys[i]), (e[i + 1], ys[i + 1]), h, dims=(10, 10), dessus=d, dessous=d, faces=(COTES | (DESSUS if i == 0 else 0)) & ~(AVANT if i == 2 else 0), nom="afro")
        V.append(v)
    V[1].c.update(bdg=(-5.5, -7.0, -4.9), bgg=(5.5, -7.0, -4.9))
    V.append(Vol("head", ((-5.1, -3.9, -4.6, -2), -7.1), ((-4.6, -4.0, -4.1, -2), -4.4), h, dims=(10, 10), dessous=d, faces=COTES & ~ARRIERE, nom="afro"))
    V.append(Vol("head", ((3.9, 5.1, -4.6, -2), -7.1), ((4.0, 4.6, -4.1, -2), -4.4), h, dims=(10, 10), dessous=d, faces=COTES & ~ARRIERE, nom="afro"))
    return V, crane(t, a, bas=6)


def c_banane(t, a):
    """Côtés courts, dessus relevé vers l'arrière."""
    def L_(x):
        f, u = zone(x)
        return (2.7, .9, 2.7, 3.4)[f]
    V = [coque(t, L_, 3.8, W=8.4, seed=51, w=.8), calotte(t, 1.5, bas=8.4, haut=(-3.5, 3.5, -4.1, 3.1), seed=52)]
    r = reg_meche(t, 1.6, 4)
    for i, x in enumerate((-3.1, -1.6, 0, 1.6, 3.1)):
        V += ruban("head", ((x, -7.6, -4.0), (x * 1.02 + .3, -9.8, -5.1), (x + .9, -11.4 + .12 * abs(i - 1.6), -2.9)), ((.9, .35), (1.05, .5), (.35, .2)), r, (0, -.2, -1))
    return V, crane(t, a, bas=5.4, degrade=1)


def c_chignon(t, a):
    c, k = tiree(t, a, 61, 1.0)
    r = Region(12, 3, 18, "".join(L(f"M{x},-.2 C{x + 1.4},1 {x - 1},2 {x + .8},3.2", c_, .8) for x, c_ in zip(np.arange(-1, 13, .7), [t["o"], t["c"], t["l"], t["c"]] * 6)))
    d = Region(3, 3, 18, R(0, 0, 3, 3, t["o"]) + "".join(f'<circle cx="1.5" cy="1.5" r="{q}" fill="none" stroke="{z_}" stroke-width=".32"/>' for q, z_ in ((1.6, t["c"]), (1.2, t["l"]), (.8, t["c"]), (.35, t["o"]))))
    V = [c, calotte(t, .9, bas=8.5, haut=(-3.4, 3.4, -3.2, 3.4), seed=62)]
    V.append(Vol("head", ((-1.5, 1.5, .6, 3.6), -12.0), ((-2.0, 2.0, .1, 4.1), -10.6), r, dims=(3, 3), dessus=d, faces=COTES | DESSUS, nom="chignon"))
    V.append(Vol("head", ((-2.0, 2.0, .1, 4.1), -10.6), ((-1.3, 1.3, .8, 3.4), -9.2), r, dims=(3, 3), faces=COTES, nom="chignon"))
    m = reg_meche(t)
    V += ruban("head", ((1.2, -8.85, -2.9), (-1.4, -8.4, -4.75), (-3.9, -6.2, -4.7)), ((1.2, .35), (1.1, .32), (.12, .05)), m, (0, -.5, -1), dos=False)
    V += ruban("head", ((1.0, -8.85, -2.9), (2.9, -8.3, -4.75), (4.0, -6.2, -4.7)), ((1.0, .35), (.95, .32), (.12, .05)), m, (0, -.5, -1), dos=False)
    return V, k


COUPES = dict(decoiffe=c_decoiffe, degrade=c_degrade, rase=c_rase, carre=c_carre, queue=c_queue, tresses=c_tresses, locks=c_locks, milong=c_milong, afro=c_boucle, banane=c_banane, chignon=c_chignon)
NOMS = dict(decoiffe="Court décoiffé", degrade="Dégradé", rase="Rasé", carre="Carré à frange", queue="Queue de cheval", tresses="Tresses", locks="Locks", milong="Mi-long", afro="Afro", banane="Banane", chignon="Chignon")


# ------------------------------------------------------------------------------------------------ barbe fournie
def barbe_pleine(t, long_=1.0):
    """Barbe en volume : joues, moustache et menton, la bouche reste visible."""
    W, H = 8.5, 4.6 + long_
    q = lambda x: H - .25 - .5 * abs((x - W / 2) / W) * 2 * long_
    haut = f"M-.2,0 L.6,.2 C.9,1.3 1.6,1.75 2.7,1.55 C3.2,1.2 3.8,1.02 4.25,1.18 C4.7,1.02 5.3,1.2 5.8,1.55 C6.9,1.75 7.6,1.3 7.9,.2 L8.7,0 L8.7,{H} L-.2,{H} Z"
    mousta = "".join(meche(4.25 + s * .15, 1.12, 1.55, .85, s * 1.75, t, np.random.default_rng(3), .5) for s in (1, -1))
    dv = coupe(haut, rideau(-.3, W + .3, q, t, 1.15, lambda x: (W / 2 - x) * .10, 7, y0=.6, pas=.5)) + P("M3.0,2.66 C3.6,2.46 4.9,2.46 5.5,2.66 C5.1,3.08 3.4,3.08 3.0,2.66 Z", "#c98a78") + L("M2.95,2.62 C3.6,2.74 4.9,2.74 5.55,2.62", "#5b2a2a", .13) + mousta
    cot = coupe("M4.5,0 L3.0,0 L2.8,-1 L1.7,-1 C1.6,2 1.8,3.4 2.6,4.6 L4.5,5.6 Z", rideau(1.6, 4.6, lambda x: 4.0 + (x - 1.6) * .3, t, .9, .2, 8, y0=-.4, pas=.5))
    e = W / 2
    v = Vol("head", ((-e, e, -4.42, .1), -3.75), ((-e + .35, e - .35, -4.62, .1), -3.75 + H), None, avant=Region(W, H, 30, dv), faces=AVANT | DROITE | GAUCHE, nom="barbe")
    rc = Region(4.5, H, 18, cot)
    v.t[DROITE], v.t[GAUCHE] = (rc, 0, 1), (rc, 1, 0)
    r = reg_meche(t, 1.4, 3)
    return [v] + ruban("head", ((0, -.7, -4.5), (0, long_ + .9, -4.7)), ((1.7, .45), (.5, .2)), r, (0, 0, -1), dos=False) + sum([ruban("head", ((s * 2.1, -.6, -4.45), (s * 1.6, long_ + .35, -4.6)), ((1.2, .35), (.2, .1)), r, (0, 0, -1), dos=False) for s in (-1, 1)], [])


def tete_complete(a, coupe_="decoiffe"):
    t = tch(a["cheveux"])
    V, k = COUPES[coupe_](t, a) if coupe_ else ([], {})
    if coupe_ in ("carre", "milong", "locks", "afro"):
        a = {**a, "oreilles": False}
    return tete(a, k) + V + (barbe_pleine(t, a.get("long_barbe", 1.0)) if a.get("barbe") == "pleine" else [])
