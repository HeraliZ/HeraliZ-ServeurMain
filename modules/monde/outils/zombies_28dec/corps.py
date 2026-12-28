"""Les pièces d'un zombie démembrable : tête creuse, mâchoire, cage thoracique à jour, bras, mains à doigts séparés, jambes ; chacune avec ses états de blessure.

Orbites, nez et côtes sont de vrais trous dans l'image de la boîte, avec un fond sombre derrière : du relief pour une seule face de plus.
"""
from peinture2 import *

SOL = 24.
LARG = (.375, .5, .375, .375)                                             # index, majeur, annulaire, auriculaire
for c_, s_ in (("D", -1), ("G", 1)):
    for i_, x_ in enumerate((-.99, -.31, .37, 1.0)):
        OS[f"d{i_}{c_}"] = ("rang" + c_, (x_, 1.45, 0))
    OS["rang" + c_] = ("main" + c_, (0, 1.75, 0))
    OS["pouce" + c_] = ("main" + c_, (-s_ * 1.2, .45, -.1))


# ------------------------------------------------------------------------------------------------ tête
def orbites(z, g, trou_g=1., trou_d=1.):
    m = np.zeros_like(z.a)
    for s, k in ((-1, trou_g), (1, trou_d)):
        if not k:
            continue
        x, y = 1.72 * s, 3.95
        p = [(x - s * 1.02, y - .50), (x - s * .55, y - .86), (x + s * .75, y - .74), (x + s * 1.10, y - .25), (x + s * .98, y + .55), (x + s * .35, y + .88), (x - s * .55, y + .66), (x - s * .98, y + .1)]
        m = np.maximum(m, poly(z, p))
    return m > .5


def nez(z):
    a = poly(z, [(-.12, 4.75), (-.62, 5.65), (-.42, 5.95), (-.1, 5.72)])
    b = poly(z, [(.12, 4.75), (.10, 5.72), (.42, 5.95), (.62, 5.65)])
    return np.maximum(np.maximum(a, b), poly(z, [(-.2, 4.7), (.2, 4.7), (.36, 5.25), (-.36, 5.25)])) > .5


def dents2(z, y, haut, g, demi=2.2, tour_=False, manque=(), sens=1, courbe=.0):
    """Rangée de dents en relief : (masque, couleur) ; longues, déchaussées, jaunies, de largeurs inégales."""
    rg, x, k = np.random.default_rng(g), -demi, 0
    m = np.zeros_like(z.a)
    while x < demi - .2:
        l = rg.choice([.375, .5, .5]) if abs(x + .2) > .55 else .5
        h = haut * rg.uniform(.78, 1.08)
        if k not in manque:
            xm = x + l / 2 - .03
            u, v = dx(z, xm) / (l / 2 - .05), (z.y - y - courbe * xm ** 2) * sens / h
            d = (np.abs(u) < 1 - .28 * np.clip(.4 - v, 0, 1)) & (v > 0) & (v < 1 - .10 * np.abs(u) ** 3)
            c = OS_C * rg.uniform(.74, .98) * np.array([1, .97, .86], np.float32)
            z.c = np.where(d[..., None], c * (1.0 - .55 * np.clip(.38 - v, 0, 1) * 1.6 - .22 * (u > .45) - .2 * (v > .86))[..., None], z.c)
            z.pose(d * doux(.3, .05, v), c255(92, 52, 34), .75)
            z.r = np.where(d, .18 - .12 * u ** 2, z.r)
            z.b = np.where(d, .15, z.b)
            m = np.maximum(m, d)
        x += l; k += 1
    return m > .5


def modele_crane(t, k=1.):
    """Volumes d'un visage adulte décharné : arcades, pommettes, tempes et joues creuses (relief et ombres)."""
    z = t.tour
    for s in (-1, 1):
        z.r += k * .34 * ellipse(z, s * 1.7, 2.75, 1.35, .42, s * -.06, .5)             # arcade
        z.r += k * .30 * ellipse(z, s * 2.75, 5.25, .95, .38, s * -.35, .5)              # pommette
        z.fonce(ellipse(z, s * 2.75, 6.75, .75, 1.15, s * .2, .8), 1 - .55 * k)       # joue creuse
        z.fonce(ellipse(z, s * 4.6, 6.4, 1.5, 1.3, 0, 1.), 1 - .42 * k)
        z.fonce(ellipse(z, s * 5.1, 2.9, 1.2, 1.5, 0, 1.2), 1 - .34 * k)              # tempe
        z.fonce(ellipse(z, s * 1.75, 4.1, 1.55, 1.35, 0, .7), 1 - .50 * k)            # cerne
        z.fonce(ellipse(z, s * 1.8, 2.55, 1.2, .22, s * -.06, .3), 1.22)
    z.r += k * .22 * ellipse(z, 0, 4.4, .32, .9, 0, .4)                                  # os du nez
    for y, l in ((1.15, 1.6), (1.65, 1.9), (2.1, 1.3)):                                  # rides du front
        q = np.exp(-((z.y - y - .10 * np.sin(z.x * 2.1 + y * 5)) / .055) ** 2) * (np.abs(z.x) < l)
        z.r -= .09 * k * q; z.fonce(q, .82)
    for s in (-1, 1):
        q = trait(z, s * .8, 5.4, s * 1.95, 7.0, .11, .12); z.r -= .10 * k * q; z.fonce(q, .72)


def tete(ton, g, peau_=None, cheveux_=None, coiffe=None, dents_=dict(), globe=0, moitie=False, lueur=(255, 214, 120), extra=None, fissure=True):
    """Tête 7,25 x 8 x 7,5 : crâne dessous, peau tendue dessus. peau_ : masque de la peau restante. moitie : crâne éclaté d'un côté."""
    W, H, D = 7.25, 8, 7.5
    b, p = nu(W, H, D), nu(W, H, D)
    os2(b, g, .75, 0, .25)
    modele_crane(b, .8)
    peau2(p, ton, g + 10)
    modele_crane(p, 1.)
    z = b.tour
    if fissure:
        for (x0, y0, x1, y1) in ((.9, 0, 1.3, .8), (1.3, .8, .95, 1.5), (.95, 1.5, 1.5, 2.3), (1.3, .8, 2.1, 1.2)):
            q = trait(z, x0, y0, x1, y1, .09); z.pose(q, c255(38, 20, 16)); z.r -= .2 * q
    q = trait(p.tour, 7.3, 3.4, 7.2, 5.0, .8, .1), trait(p.tour, -7.3, 3.4, -7.2, 5.0, .8, .1)   # oreilles
    for m in q:
        p.tour.r += .28 * m; p.tour.fonce(np.exp(-((m - .5) / .3) ** 2), .5)
    for s in (-1, 1):
        p.tour.pose(trait(p.tour, s * 7.25, 3.7, s * 7.15, 4.7, .3, .1), c255(48, 26, 26), .85)
    # la peau s'arrête autour de la bouche (lèvres disparues) et là où peau_ le dit
    def reste(zz):
        m = np.ones(zz.a.shape, bool)
        if zz is z:
            m &= ~((((zz.x) / 2.55) ** 2 + ((zz.y - 7.1) / 1.12) ** 2 + 1.0 * frac(zz, g + 3, 1.1, 1.1, 3)) < 1)
        if peau_ is not None:
            m &= np.asarray(peau_(zz)) > .5
        return m
    # muscle au bord des lambeaux : la peau, puis un liseré de chair, puis l'os
    mu = nu(W, H, D); muscle2(mu, g + 20)
    for zz, mm in zip(b.zones, mu.zones):
        r = champ(reste(zz), zz.boucle)
        nn = frac(zz, g + 5, 1.4, 1.4, 3)
        a = doux(-.42, -.16, r + nn * .5)
        zz.c = zz.c * (1 - a[..., None]) + mm.c * a[..., None]
        zz.c *= (1 - .35 * doux(-.9, -.2, r + nn * .5) * (r < 0))[..., None]
    couvrir(b, p, reste, .17, .6)
    if cheveux_:
        cheveux_(b)
    q = (np.abs(z.x) < 2.35) & (z.y > 6.05)                                            # gencive
    z.pose(q * doux(6.0, 6.3, z.y), c255(74, 34, 30), .85)
    dn = dents2(z, 6.3, 1.12, g + 4, courbe=.045, **dents_)
    bouche = poly(z, [(-2.3, 6.75), (-1.2, 6.55), (1.2, 6.55), (2.3, 6.75), (2.45, 8.2), (-2.45, 8.2)]) > .5
    trou_ = (orbites(z, g, globe != -1, globe != 1) | nez(z) | (bouche & ~dn)) & (np.abs(z.x) < 3.4)
    d = champ(trou_, True)
    z.fonce(np.exp(-np.maximum(-d, 0) / .20) * ~trou_ * ~dn, .42)
    if extra:
        extra(b)
    z.a = np.where(trou_, 0, z.a)
    if globe:
        s = globe
        z.pose(ellipse(z, s * 1.72, 3.98, 1.4, 1.15, 0, .5), c255(44, 26, 26), .85)      # œil mort : laiteux, sans pupille, paupière lourde
        o = (ellipse(z, s * 1.72, 4.05, .92, .60, s * .12) > .5) & (z.y > 3.98 + s * .10 * (z.x - s * 1.72) + .06 * frac(z, g + 31, 3, 3, 2))
        z.c = np.where(o[..., None], c255(146, 140, 122) * (1 + .7 * frac(z, g + 30, 1.6, 1.6, 3))[..., None], z.c)
        z.pose(o * ellipse(z, s * 1.60, 4.25, .30, .34, 0, .12), c255(104, 112, 112), .8)
        z.pose(o * doux(4.2, 3.95, z.y), c255(30, 18, 18), .8)
        z.r = np.where(o, .05, z.r)
        q = trait(z, s * .85, 3.95, s * 2.65, 4.12, .30, .15); z.r += .25 * q; z.fonce(q * (z.y < 4.05), 1.35)
    if coiffe:
        coiffe(b)
    b.dessous.c[:] = c255(40, 14, 14)
    B = []
    fo = nu(W - .1, H, .25)                                                              # fond du crâne
    for zz in fo.zones:
        n = frac(zz, g + 40, 1, 1, 4)
        zz.c[:] = c255(20, 9, 9); zz.pose(doux(0, .2, n), c255(52, 24, 20), .6)
        zz.pose((zz.y > 6.6) * doux(1.9, .6, np.abs(zz.x)), c255(66, 26, 26), .7)
    if moitie:
        bris = lambda zz: (np.where(zz is b.dessous, 9, 0) + zz.y * .75 + (-zz.x if zz is not b.tour else np.where(np.abs(zz.x) < 7.4, -zz.x, zz.x + np.sign(-zz.x) * 14.75)) + 3.0 * frac(zz, g + 60, .7, .7, 3, .6)) > 2.55
        for zz in b.zones:
            m = bris(zz); dd = champ(m, zz.boucle)
            zz.c = np.where((dd < .30)[..., None], OS_C * (.75 + frac(zz, 4, 3, 3))[..., None], zz.c)
            zz.pose(doux(.75, .3, dd) * (dd >= .30), c255(60, 14, 14), .9)
            zz.a = zz.a * m
    B.append(Bt("tete", -W / 2, -H, -D / 2, W, H, D, fin(b), nom="tete"))
    if not moitie:
        B.append(Bt("tete", -W / 2 + .05, -H, -D / 2 + .85, W - .1, H, .25, fin(fo), AVANT, nom="fond"))
    else:                                                                                # cervelle et os cassé dans la moitié restante
        cv = nu(W - 1.2, 5.5, D - 1.2)
        for zz in cv.zones:
            n = np.abs(frac(zz, g + 70, .8, .8, 3, .45))
            zz.c[:] = c255(118, 70, 64); zz.pose(doux(.10, .0, n), c255(46, 14, 15), .95); zz.r += np.minimum(n, .12) * 2.2; zz.b[:] = .3
            zz.pose(doux(3.3, 5.5, zz.y), c255(40, 12, 12), .8)
        cv.tour.pose(np.maximum(ellipse(cv.tour, -1.6, 2.2, 1.35, 1.2, 0, .3), ellipse(cv.tour, 0, 3.7, .9, .9, 0, .3)), c255(16, 7, 7))
        cv.tour.r *= 1 - ellipse(cv.tour, -1.6, 2.2, 1.35, 1.2)
        for zz in cv.zones:
            zz.a = zz.a * ((zz.y * .9 - (zz.x if zz is not cv.tour else np.where(np.abs(zz.x) < 6, zz.x, np.sign(zz.x) * 12.3 - zz.x)) + 1.6 * frac(zz, g + 61, .7, .7, 3)) > .9) if zz is cv.tour else zz.a * (-zz.x + 1.6 * frac(zz, g + 61, .7, .7, 3) > .6)
        B.append(Bt("tete", -W / 2 + .6, -6.2, -D / 2 + .7, W - 1.2, 5.5, D - 1.2, fin(cv), COTES | DESSUS, nom="cervelle"))
    l = np.zeros((16, 64, 4), np.float32)
    for s in (-1, 1):
        if globe == s or (moitie and s == 1):
            continue
        x = 32 + int(round(s * 1.72 * 8))
        c = np.array(lueur, np.float32) / 255
        l[7:9, x - 1:x + 1] = (*c, 1)
        for u in range(x - 2, x + 2):
            for v in range(6, 10):
                if l[v, u, 3] == 0:
                    l[v, u] = (*(c * np.array([.42, .30, .22])), 1)
    if l.any():
        B.append(Bt("tete", -4, -5.0, -D / 2 + .62, 8, 2, .01, {AVANT: l}, AVANT, lueur=True, nom="lueur"))
    return B


def machoire(ton, g, ouvre=.16, tord=0., peau_=.55, dx_=0., dents_=dict(manque=(3,)), os_=False):
    """Mâchoire : dents du bas plantées dans l'os, peau en lambeaux, menton étroit."""
    W, H, D = 5.25, 2.0, 4.5
    b, p = nu(W, H, D), nu(W, H, D)
    os2(b, g, .8, 0, .5)
    if not os_:
        peau2(p, ton, g + 1)
        p.tour.r += .2 * ellipse(p.tour, 0, 1.6, .9, .4, 0, .4)
        couvrir(b, p, lambda z: (z.y + 1.3 * frac(z, g + 2, .8, .8, 3) > .78 + .3 * (np.abs(z.x) < 1.6)) if z is b.tour else np.zeros(z.a.shape, bool) if z is b.dessus else np.ones(z.a.shape, bool), .12)
    z = b.tour
    z.pose((z.y < .78) * .9, c255(66, 28, 26))
    dn = dents2(z, .92, .86, g + 3, 2.1, sens=-1, **dents_)
    z.a = np.where((z.y < .5 - .12 * (np.abs(z.x) > 2.6)) & ~dn, 0, z.a)
    z.a = np.where((np.abs(z.x) > 3.2) & (z.y < .62), 0, z.a)
    sang2(z, coulures(z, -1.8, 1.8, .9, 1.0, 5, g + 5, .13), .8)
    b.dessus.c[:] = c255(30, 9, 10)
    b.dessus.pose(ellipse(b.dessus, 0, -1.6, 1.2, 1.6, 0, .2), c255(96, 44, 44))
    B = [Bt("tete", -W / 2 + dx_, -.62, -3.55, W, H, D, fin(b), TOUT & ~ARRIERE, piv=(dx_, -1.0, -.2), r=(ouvre, 0, tord), nom="machoire")]
    return B


def cou(ton, g, nu_=True, long=2.2):
    t = nu(2.75, long, 2.75)
    if nu_:
        muscle2(t, g)
        z = t.tour
        z.pose(np.abs(np.abs(dx(z, 0)) - .7) < .17, TENDON, .7)
    else:
        peau2(t, ton, g)
        for x in (-.8, .8):
            t.tour.r += .2 * trait(t.tour, x, 0, x * .3, long, .3, .3)
    t.tour.fonce(doux(1.2, 0, t.tour.y), .45)
    return [boite("torse", -1.375, -11.6 - long + .8, -1.5, t, COTES, nom="cou")]


# ------------------------------------------------------------------------------------------------ torse
def cotes_t(w, h, d, g, casse=(), sternum=True, ecart=1.2):
    """Grille de côtes : arcs qui descendent vers l'avant, sternum, vides à jour entre elles."""
    t = nu(w, h, d)
    os2(t, g, .65, 0, .3)
    z = t.tour
    x = np.abs(dx(z, 0))
    face = x < w / 2 + .01
    yy = z.y - .5 - np.where(face, .16 * (w / 2 - x), .10 * np.minimum(x - w / 2, d))
    yy = yy + .10 * frac(z, g + 1, .4, .4, 2)
    k = np.floor(yy / ecart)
    v = (yy / ecart - k - .36) / .30
    m = (np.abs(v) < 1) & (k >= 0) & (yy < h - .9)
    for (rang, x0, x1) in casse:
        q = (k == rang) & (dx(z, 0) > x0 + .4 * v * .5) & (dx(z, 0) < x1 + .3 * v)
        m &= ~q
        z.pose((k == rang) * np.maximum(doux(x0 - .35, x0, dx(z, 0)) * (dx(z, 0) < x0 + .2), doux(x1 + .35, x1, dx(z, 0)) * (dx(z, 0) > x1 - .2)), c255(70, 20, 18), .85)
    if h > 5:
        m &= ~((x < .55 + .55 * np.clip(z.y - (h - 2.6), 0, 9)) & (z.y > h - 2.4))
    z.c *= (.62 + .5 * np.sqrt(np.clip(1 - np.clip(np.abs(v + .25), 0, 1) ** 2, 0, 1)))[..., None]
    z.r += .22 * np.sqrt(np.clip(1 - np.clip(np.abs(v), 0, 1) ** 2, 0, 1)) * m
    if sternum:
        st = (x < .52 + .10 * np.sin(z.y * 5.2)) & (z.y > .15) & (z.y < h - 2.2)
        z.c = np.where(st[..., None], OS_ * (1.02 - .25 * (np.abs((z.y / ecart) % 1 - .5) < .09))[..., None] * (1 + .5 * frac(z, g + 7, 1.4, 1.2, 3))[..., None], z.c)
        z.r = np.where(st, .34 - .3 * x ** 2, z.r)
        m |= st
    m |= face & (np.abs(z.y - .32 - .05 * x) < .20)                                    # clavicules
    z.pose(doux(.05, .2, frac(z, g + 9, .9, .9, 4)), SANG, .55)
    z.a = np.where(m, 1, 0)
    return t


def coeur_t(w, h, d, g):
    """Ce qu'on voit derrière les côtes : poumons noircis, humeurs, la colonne au fond."""
    t = nu(w, h, d)
    viscere(t, g)
    for z in t.zones:
        z.c *= .62
    return t


def vertebres(long, g, os="torse", x=0, y=-5.2, z=.1):
    """Colonne : vertèbres découpées dans l'image (silhouette crénelée)."""
    t = nu(1.75, long, 1.5)
    os2(t, g, .7, 0, .5)
    q = t.tour
    p = (q.y / 1.05) % 1
    u = np.abs(u_face(q, t))
    larg_ = np.where(np.abs(p - .5) < .30, 1., .60)
    q.a = np.where(u < larg_, 1, 0)
    q.pose((np.abs(p - .5) > .34) * 1., c255(78, 34, 28), .85)
    q.c *= (1.08 - .45 * u ** 2)[..., None]
    q.r += .25 * (np.abs(p - .5) < .30)
    sang2(q, coulures(q, -4, 4, 0, long * .8, 6, g + 1, .15), .7)
    return boite(os, x - .875, y, z, t, COTES, nom="colonne")


# ------------------------------------------------------------------------------------------------ mains
def _doigt(ton, l, h, g, bout=True, os_=False):
    t = nu(l, h, .5)
    if os_:
        os2(t, g, .8, .3, .5)
    else:
        peau2(t, np.asarray(ton) * .88, g, .3, .5)
    z = t.tour
    for zz in t.zones:
        zz.pose(doux(h * .25, h, zz.y), c255(52, 30, 28), .62)
    q = np.exp(-((z.y - .12) / .14) ** 2)
    z.r += .22 * q; z.fonce(np.exp(-((z.y - .34) / .07) ** 2), .55)
    if bout:
        x = dx(z, 0)
        o = (z.y > h - .62) & (np.abs(x) < l / 2)
        z.c = np.where(o[..., None], c255(150, 128, 92) * (1.1 - .55 * doux(h - .5, h, z.y))[..., None], z.c)
        z.fonce(np.exp(-((z.y - h + .64) / .06) ** 2), .4)
        z.a = np.where((np.abs(x) > l / 2 - .13) & (np.abs(x) <= l / 2) & (z.y > h - .25), 0, z.a)
    arrondi(t, .35)
    return t


def main(c, ton, g, doigts=(0, 1, 2, 3), os_=False, sang_=.6, gant=None):
    """Main maigre : paume, premières phalanges (une boîte ajourée), dernières phalanges une par une, pouce."""
    s = -1 if c == "D" else 1
    B = []
    p = nu(2.625, 1.9, 1.125)
    peau2(p, np.asarray(ton) * .95, g, .9)
    z = p.tour
    for x in (-.99, -.31, .37, 1.0):                                                    # tendons
        for cx in (x, 3.75 - x):
            q = trait(z, cx * .6 if cx == x else cx, .1, cx, 1.9, .16, .16); z.r += .16 * q; z.fonce(q, 1.13)
    for zz in p.zones:
        zz.pose(doux(.3, 2.4, zz.y + 1.2 * frac(zz, g + 1, 1, 1, 3)), c255(60, 32, 30), .5)
    if sang_:
        sang2(z, tache2(z, .3, 1.2, .9, g + 2), sang_)
    B.append(boite("main" + c, -1.31, -.1, -.56, p, COTES, nom="paume"))
    r = nu(2.625, 1.6, .5)
    peau2(r, np.asarray(ton) * .92, g + 3, .4)
    z = r.tour
    X = dx(z, 0); av = np.abs(X) <= 1.32
    Xar = np.sign(X) * 3.125 - X                                                       # dos : même découpe, vue de l'autre côté
    XX = np.where(av, X, np.where(np.abs(Xar) <= 1.32, Xar, 9))
    m = np.zeros(z.a.shape, bool)
    for i, x in enumerate((-.99, -.31, .37, 1.0)):
        if i not in doigts:
            continue
        e = np.abs(XX - x) / (LARG[i] / 2)
        q = e < 1
        m |= q
        z.c = np.where(q[..., None], z.c * (1.12 - .5 * e ** 2.2)[..., None], z.c)
    m |= (XX > 8) | (z.y < .12)
    z.fonce(np.exp(-((z.y - .1) / .16) ** 2), 1.2); z.r += .22 * np.exp(-((z.y - .15) / .2) ** 2)
    z.fonce(np.exp(-((z.y - .55) / .07) ** 2), .62)
    z.pose(doux(.2, 2.2, z.y), c255(56, 32, 30), .5)
    z.a = np.where(m, 1, 0)
    B.append(boite("rang" + c, -1.31, -.08, -.25, r, AVANT | ARRIERE, nom="phalanges"))
    for i in doigts:
        t = _doigt(ton, LARG[i], (1.6, 1.85, 1.7, 1.35)[i], g + 10 + i, os_=os_ if isinstance(os_, bool) else i in os_)
        B.append(boite(f"d{i}{c}", -LARG[i] / 2, -.05, -.25, t, AVANT | (DROITE if i < 2 else GAUCHE), nom="doigt", loin=False))
    t = _doigt(ton, .625, 1.9, g + 20)
    B.append(boite("pouce" + c, -.31, 0, -.25, t, AVANT | (GAUCHE if s < 0 else DROITE), nom="pouce", loin=False))
    return B


def griffe(c, plie=.35, ecart=.12, g=0, poignet=.15):
    """Pose de la main : doigts recourbés, chacun un peu différemment."""
    s = -1 if c == "D" else 1
    rg = np.random.default_rng(g + 5)
    P = {"main" + c: (poignet, 0, 0), "rang" + c: (plie * .6, 0, 0), "pouce" + c: (.25, 0, s * .55)}
    for i in range(4):
        P[f"d{i}{c}"] = (plie * rg.uniform(.7, 1.6), 0, (1.5 - i) * ecart * (1) * 1.0)
    return P


# ------------------------------------------------------------------------------------------------ bras et jambes
def membre(w, h, d, ton, g, habit=None, masque=None, plaies=(), salete=None, apres=None, veines=1.):
    """Un segment : peau, plaies ouvertes, puis vêtement troué par-dessus."""
    p = nu(w, h, d); peau2(p, ton, g, veines)
    z = p.tour
    z.r += .10 * np.cos(u_face(z, p) * 1.6)
    if plaies:
        dessous, o = nu(w, h, d), nu(w, h, d)
        muscle2(dessous, g + 1); os2(o, g + 2, .6, 0, .4)
        t = nu(w, h, d)
        tr = lambda q: np.max([dechirure(q, x, y, a, b, g + 7 * i, x, .62, .8) if q.boucle else np.zeros(q.a.shape) for i, (x, y, a, b, *_) in enumerate(plaies)], 0)
        mo = lambda q: np.max([(np.abs(dx(q, x)) < l[0]) & q.boucle if l else np.zeros(q.a.shape) for (x, y, a, b, *l) in plaies], 0)
        plaie2(t, tr, p, dessous, g + 3, o, mo)
        for (x, y, a, b, *_) in plaies:
            sang2(t.tour, coulures(t.tour, x - a * .8, x + a * .8, y + b * .8, 3.2, 4, g + 4, .15), .85)
        p = t
    if habit:
        k = nu(w, h, d); habit(k)
        couvrir(p, k, masque or (lambda q: np.ones(q.a.shape, bool)), .16, .7)
    if salete:
        for q in p.zones:
            q.pose(doux(salete, h + 1.5, q.y + 2.4 * frac(q, g + 9, .8, .5, 4)), c255(54, 42, 32), .7)
    if apres:
        apres(p)
    return p


def bras(c, ton, g, habit=None, long=9., plaie_av=(), plaie_ht=(), os_av=False, salete=None, apres=None, mains=None, fin_=None, lamb=1.2):
    """Bras entier. long : jusqu'où descend la manche (0 à 10,5 depuis l'épaule). os_av : avant-bras décharné. fin_ : 'coude' = arraché au coude."""
    s = -1 if c == "D" else 1
    m1 = (lambda q: bas_lambeaux(q, long, g + 1, lamb, fils=6) if q.boucle else np.ones(q.a.shape, bool)) if long < 5.3 else None
    t = membre(3.5, 5.75, 3.5, ton, g, habit, m1, plaie_ht, apres=apres)
    if fin_ == "coude":
        z = t.tour
        d = 5.0 + 1.2 * frac(z, g + 40, .9, .1, 3) - z.y
        z.pose(doux(1.0, .5, d), c255(60, 20, 18), .95); z.pose(doux(.55, .2, d), c255(36, 10, 11), .9)
        sang2(z, coulures(z, -7, 7, 3.4, 2.2, 14, g + 41, .16) * (d > 0), .8, True)
        z.a = np.where(d > 0, z.a, 0)
    B = [boite("bras" + c, -1.75, -1.2, -1.75, t, COTES | DESSUS, nom="bras")]
    if fin_ == "coude":
        return B + moignon("bras" + c, g, 4.2, 5.6, 1.0, 3.2)
    yy = lambda q: q.y
    if os_av:
        B += os_nus("avbras" + c, g + 20, 5.4, 2.9, deux=True)
    else:
        m2 = (lambda q: bas_lambeaux(q, long - 5.2, g + 1, lamb, fils=6) if q.boucle else np.zeros(q.a.shape, bool)) if long < 10.4 else None
        t = membre(2.875, 5.5, 3., ton, g + 10, habit if long > 5 else None, m2, plaie_av, salete)
        t.dessous.fonce(np.ones(t.dessous.a.shape), .7)
        B.append(boite("avbras" + c, -1.44, -.35, -1.5, t, COTES | DESSOUS, nom="avbras"))
    return B + main(c, ton, g + 30, **(mains or {}))


def moignon(os, g, y, bout, l=1.1, larg_=3.0):
    """Bout d'os cassé qui dépasse, dans un bourrelet de chair."""
    o = nu(l, bout - y + 1.6, l)
    os2(o, g + 1, .6, .4, .3)
    z = o.tour
    h = o.h
    d = h - .3 - .7 * np.abs(((dx(z, 0) * .8 + .2) % 1) - .5) * 2 - z.y                 # éclats en pointe
    z.pose(doux(.4, 0, d), c255(70, 22, 20), .7)
    z.pose(doux(1.2, .4, z.y), SANG, .8)
    z.a = np.where(d > 0, 1, 0)
    t = nu(larg_ - .5, .9, larg_ - .5)
    muscle2(t, g + 2)
    t.dessous.fonce(ellipse(t.dessous, 0, t.h + t.d / 2, .9, .9, 0, .5), .4)
    return [boite(os, -l / 2, y - .2, -l / 2, o, COTES, nom="os casse"), boite(os, -(larg_ - .5) / 2, y - .2, -(larg_ - .5) / 2, t, DESSOUS | COTES, nom="chair")]


def os_nus(os, g, h, w, deux=True, casse=None, bas=True):
    """Os à nu : une boîte pour l'os, une gaine de chair déchirée en haut et en bas, à jour au milieu."""
    B = []
    k = nu(w, h, w)
    muscle2(k, g)
    z = k.tour
    lim = 1.15 + 1.6 * frac(z, g + 1, .8, .1, 3) * 1.6
    hb = h - 1.0 + 1.4 * frac(z, g + 2, .8, .1, 3) * 1.6
    m = (z.y < lim) | ((z.y > hb) if bas else False)
    for i, x in enumerate((-w * .9, w * .1, w * 1.3)):                                 # tendons restés tendus
        m |= np.abs(dx(z, x + .15 * np.sin(z.y * 1.3 + i))) < .11
        z.pose((np.abs(dx(z, x + .15 * np.sin(z.y * 1.3 + i))) < .13) * (z.y > lim - .3), TENDON * .42, .9)
    z.pose(doux(.4, .1, lim - z.y) * (z.y < lim), c255(38, 11, 12), .8)
    z.a = np.where(m, 1, 0)
    B.append(Bt(os, -w / 2, -.35, -w / 2, w, h, w, fin(k), COTES, nom="gaine"))
    l = w * .62
    o = nu(l, h, .875)
    os2(o, g + 3, .55, 0, .5)
    z = o.tour
    u = u_face(z, o)
    larges = (z.x > -l / 2) & (z.x < l / 2)
    if deux:                                                                              # radius et cubitus
        v = np.abs(u) * 1.0
        z.a = np.where((v > .20 + .12 * np.cos(z.y * 1.1)) | (z.y < .7) | (z.y > h - .7) | (np.abs(u_face(z, o)) > 2), 1, 0)
        z.c *= (.7 + .45 * np.clip(1 - np.abs(v - .62) * 2.4, 0, 1))[..., None]
    else:
        z.c *= (1.05 - .4 * np.abs(u) ** 2)[..., None]
        bout = np.maximum(doux(1.6, .6, z.y), doux(h - 1.4, h - .6, z.y))
        z.a = np.where(np.abs(u) < .62 + .4 * bout, 1, 0)
    if casse is not None:
        d = casse + .55 * np.sin(z.x * 7) + .3 * np.sin(z.x * 17)
        z.a = np.where(z.y > d, 0, z.a); z.pose(doux(.5, 0, d - z.y), c255(66, 20, 18), .8)
    B.append(boite(os, -l / 2, -.35, -.44, o, COTES, nom="os"))
    return B


def pied(c, img, os_="pied", nom="chaussure"):
    return Bt(os_ + c, -img.w / 2, -.2, -3.15, img.w, img.h, img.d, fin(img), COTES | DESSUS, nom=nom)


def chaussure(c, col, g, semelle=(34, 28, 26), lacets=(150, 138, 112), haut=1.65, sale=.8):
    t = nu(3.5, haut, 5.)
    for z in t.zones:
        n, m = frac(z, g, 1.2, 1.2, 4), frac(z, g + 1, 5, 5, 2)
        z.c[:] = c255(*col); z.c *= (1 + .5 * n + .2 * m)[..., None]
        z.b[:] = .15; z.r += .1 * n
        z.pose((z.y > haut - .5) * (z is not t.dessus), c255(*semelle))
        z.fonce((np.abs(z.y - haut + .5) < .07) * 1. * (z is not t.dessus), .45)
        z.fonce((z.y > haut - .38) * (np.abs((z.s / .5) % 1 - .5) < .14) * (z is not t.dessus), .6)
        z.pose(doux(.1, haut + 1.6, z.y + 1.6 * frac(z, g + 3, .8, .8, 4) + (1.0 if z is t.dessus else 0)), c255(60, 46, 34), sale)
    d = t.dessus                                                                          # y : -5 (talon) à 0 (bout)
    q = trait(d, 0, -4, 0, -1.9, 1.5); d.fonce(q, .55)
    for i in range(4):
        d.pose(rect(d, -.75, -3.75 + i * .5, .75, -3.55 + i * .5), c255(*lacets), .9)
    d.fonce(np.exp(-((d.y + 1.55 + .12 * d.x ** 2) / .07) ** 2), .5)
    return t


def pied_nu(ton, g):
    t = nu(3., 1.5, 4.75)
    peau2(t, np.asarray(ton) * .85, g)
    for z in t.zones:
        z.pose(doux(0, 2.2, z.y + 1.4 * frac(z, g + 1, 1, 1, 3)), c255(58, 40, 32), .6)
    f = t.tour
    for x in (-.75, -.25, .3, .85):
        f.pose((np.abs(dx(f, x)) < .05) & (f.y > .3) & (f.y < 1.3), c255(38, 24, 20), .65); t.dessus.pose((np.abs(t.dessus.x - x) < .06) & (t.dessus.y > -.9), c255(38, 24, 20), .7)
    for x in (-1.1, -.5, .02, .55, 1.15):
        f.pose(rect(f, x - .15, .25, x + .15, .6), c255(140, 118, 84), .8)
        t.dessus.r += .15 * trait(t.dessus, x, -.3, x * .6, -3.5, .2, .2)
    return t


def jambe(c, ton, g, habit, long=11., plaie_h=(), plaie_b=(), os_t=False, chauss=None, apres=None, lamb=1.2, etat=None, masque_h=None, dehors=None):
    """etat : None, 'eclatee' (chair partie, os visible), 'cassee' (os brisé, tibia plié), 'perdue' (coupée sous le genou)."""
    d = 1 if c == "G" else -1
    p1 = tuple(plaie_h)
    t = membre(3.875, 6.75, 3.875, ton, g, lambda k: habit(k, d, 0), masque_h, p1, apres=apres)
    if etat == "perdue":
        z = t.tour
        q = 6.1 + 1.4 * frac(z, g + 40, .8, .1, 3) - z.y
        z.pose(doux(1.1, .6, q), c255(60, 20, 18), .95); z.pose(doux(.6, .2, q), c255(36, 10, 11), .9)
        sang2(z, coulures(z, -7, 7, 3.6, 2.2, 14, g + 41, .16) * (q > 0), .8, True)
        z.a = np.where(q > 0, z.a, 0)
    B = [boite("cuisse" + c, -1.94, -.55, -1.94, t, COTES, nom="cuisse")]
    if etat == "perdue":
        return B + moignon("cuisse" + c, g, 5.0, 6.4, 1.25, 3.6)
    if os_t:
        B += os_nus("tibia" + c, g + 20, 5.6, 3.25, deux=False)
    else:
        m2 = (lambda q: bas_lambeaux(q, long - 5.8, g + 1, lamb, fils=6) if q.boucle else np.zeros(q.a.shape, bool)) if long < 11.2 else None
        t = membre(3.5, 5.6, 3.5, ton, g + 10, lambda k: habit(k, d, 5.8), m2, plaie_b, 3.4)
        B.append(boite("tibia" + c, -1.75, -.35, -1.75, t, COTES, nom="tibia"))
    ch = chauss(g + 30) if chauss else pied_nu(ton, g + 30)
    B.append(pied(c, ch))
    return B


def griffures(p, x, y, long, g, ang=.35, n=3, ecart=.62):
    """Coups de griffes : entailles parallèles qui ouvrent le tissu, chair sombre dedans."""
    z = p.tour
    rg = np.random.default_rng(g)
    for i in range(n):
        x0, l = x + (i - (n - 1) / 2) * ecart, long * rg.uniform(.7, 1.1)
        y0 = y + rg.uniform(-.4, .4)
        t = np.clip((z.y - y0) / l, 0, 1)
        e = np.abs(dx(z, x0 + ang * (z.y - y0)) + .05 * np.sin(z.y * 3 + i))
        w = .19 * np.sin(np.pi * np.clip(t, .02, .98)) ** .6
        m = (e < w) & (z.y > y0) & (z.y < y0 + l)
        b = (e < w + .14) & (z.y > y0 - .1) & (z.y < y0 + l + .1) & ~m
        z.pose(b * 1., SEC, .8); z.c = np.where(m[..., None], MUSCLE_F * (.7 + .9 * np.clip(1 - e / .12, 0, 1))[..., None], z.c); z.r = np.where(m, -.2, z.r + .1 * b)
    sang2(z, coulures(z, x - n * ecart / 2 + ang * long, x + n * ecart / 2 + ang * long, y + long * .8, 2.4, n + 1, g + 1, .15), .8, True)
