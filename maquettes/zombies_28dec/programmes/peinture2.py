"""Peinture en couches des zombies : os, muscle, peau, tissu. Chaque couche est trouée par un masque ; on voit celle du dessous, avec son ombre.

Reprend les toiles du jeu (modules/monde/outils/zombies) ; peint à 16 points par unité, garde 8 (512 x 512 au plus par zombie).
"""
from moteur2 import *
from scipy.ndimage import distance_transform_edt
from peinture import T, decoupe, px
from toile import E, Toile, c255, doux, bruit, flou, bord, dx, ellipse, trait, rect, poly, eclairer
from etoffe import tissu, plis, pli, couture, coutureh, poche, camouflage, jean, lettres, ceinture, crasse, cheveux, carreaux

N = 8
SANG = c255(74, 13, 12)          # sang : presque brun
SEC = c255(40, 9, 9)
MUSCLE, MUSCLE_F, FIBRE = c255(80, 31, 28), c255(38, 12, 12), c255(116, 64, 54)
TENDON, GRAS = c255(172, 146, 118), c255(168, 138, 84)
OS_, OS_F, OS_C = c255(190, 172, 134), c255(104, 78, 50), c255(218, 204, 168)
NOIR = c255(12, 5, 6)


# ------------------------------------------------------------------------------------------------ outils
def frac(z, g, fs=1., fy=None, o=4, gain=.55):
    """Bruit centré sur 0, assez cassé pour des bords déchirés."""
    return bruit(z, g, fs, fy or fs, o, gain) - .5


def champ(m, boucle=False):
    """Distance au bord d'un masque, en unités : positive dedans, négative dehors."""
    m = np.asarray(m) > .5
    if m.all() or not m.any():
        return np.full(m.shape, 9. if m.all() else -9., np.float32)
    n = 48 if boucle else 0
    p = np.pad(m, ((0, 0), (n, n)), mode="wrap") if n else m
    d = np.where(p, distance_transform_edt(p) - .5, .5 - distance_transform_edt(~p)) / E
    return (d[:, n:-n] if n else d).astype(np.float32)


def u_face(z, t):
    """Place dans la face : -1 à 1 d'un bord à l'autre (pour arrondir les boîtes fines)."""
    if z is not t.tour:
        return np.clip((z.x) / (t.w / 2), -1, 1)
    s, w, d = z.s, t.w, t.d
    b = np.array([0, d, d + w, 2 * d + w, 2 * (d + w)])
    i = np.clip(np.searchsorted(b, s, side="right") - 1, 0, 3)
    return (s - b[i]) / (b[i + 1] - b[i]) * 2 - 1


def arrondi(t, k=.45, bas=0.):
    """Assombrit les bords de chaque face : une boîte fine se lit comme un os ou un doigt rond."""
    z = t.tour
    u = np.abs(u_face(z, t))
    z.c *= (1 - k * u ** 2.4)[..., None]
    z.c *= (1 + .16 * np.clip(1 - np.abs(u - .15) * 2.2, 0, 1))[..., None]
    if bas:
        z.fonce(doux(t.h * .5, t.h, z.y), 1 - bas)


# ------------------------------------------------------------------------------------------------ matières
def peau2(t, ton, g, veines=.7, livide=.6, sec=.5):
    """Peau morte : base, grandes taches livides, jaunes et verdâtres, veines sombres, rides de peau sèche."""
    ton = np.asarray(ton, np.float32)
    for z in t.zones:
        a, b, c, d = frac(z, g, .28, .22, 3), frac(z, g + 1, .75, .6, 4), frac(z, g + 2, 2.2, 1.6, 3), frac(z, g + 3, 6, 6, 2)
        z.c[:] = ton
        z.pose(doux(.02, .22, a), ton * np.array([.70, .60, .74], np.float32), .75 * livide)
        z.pose(doux(.02, .20, -a), ton * np.array([1.08, 1.05, .87], np.float32), .55)
        z.pose(doux(.05, .22, b), ton * np.array([.70, .70, .58], np.float32), .42)
        z.pose(doux(.12, .26, frac(z, g + 11, 1.1, 1.1, 4)), ton * np.array([.62, .44, .40], np.float32), .42)
        z.c *= (1 + .30 * c + .22 * d)[..., None]
        v = np.abs(frac(z, g + 5, .50, .34, 4, .5))
        v = doux(.022, .003, v) * doux(-.04, .10, frac(z, g + 7, .25, .25, 2))
        z.pose(v, c255(52, 40, 58), .62 * veines)
        w = np.abs(frac(z, g + 8, .5, 2.4, 3))                      # rides fines, en travers
        z.r += .10 * b + .035 * c + .02 * d - sec * .05 * doux(.03, 0, w) + .03 * v


def muscle2(t, g, sens="y", ton=1.0):
    """Muscle à nu : faisceaux de fibres, sillons noirs, tendons blanchâtres."""
    for z in t.zones:
        fx, fy = (3.0, .32) if sens == "y" else (.32, 3.0)
        n, m, k = frac(z, g, fx, fy, 3), frac(z, g + 1, fx * .35, fy * .8, 2), frac(z, g + 2, 6, 4, 2)
        z.c[:] = MUSCLE * ton
        z.pose(doux(.02, .20, n), FIBRE * ton, .8)
        z.pose(doux(-.02, -.20, n), MUSCLE_F, .85)
        z.pose(doux(-.05, -.24, m), MUSCLE_F, .7)
        z.pose(doux(.17, .27, m + n * .35), TENDON, .55)
        z.c *= (1 + .35 * k)[..., None]
        z.r += .22 * n + .25 * m
        z.b[:] = .22


def os2(t, g, sale=.6, rond=.5, sang=.5):
    """Os : ivoire sale, stries en long, fissures, sang séché aux bouts et dans les creux."""
    for z in t.zones:
        n, m, k = frac(z, g, 2.6, .35, 3), frac(z, g + 1, .7, .5, 4), frac(z, g + 2, 6, 5, 2)
        z.c[:] = OS_
        z.pose(doux(.0, .2, n), OS_C, .6)
        z.pose(doux(.02, .22, m), OS_F, sale)
        z.c *= (1 + .25 * k)[..., None]
        f = np.abs(frac(z, g + 4, 1.2, .4, 4))
        z.pose(doux(.014, .002, f) * doux(0, .1, frac(z, g + 5, .5, .5, 2)), c255(48, 30, 22), .8)
        b = np.maximum(doux(.9, 0, z.y), doux(t.h - .9, t.h, z.y)) + doux(.04, .2, frac(z, g + 6, 1.1, .8, 4)) * .8
        z.pose(np.clip(b, 0, 1), SANG * .95, sang)
        z.r += .10 * n + .06 * m
    if rond:
        arrondi(t, rond)


def viscere(t, g):
    """Dedans du torse : poumons noircis, membranes, humeurs."""
    for z in t.zones:
        n, m = frac(z, g, .8, .7, 4), frac(z, g + 1, 2.6, 2.2, 3)
        z.c[:] = c255(46, 13, 15)
        z.pose(doux(.0, .2, n), c255(92, 40, 40), .8)
        z.pose(doux(.08, .22, m), c255(120, 66, 58), .45)
        z.pose(doux(0, -.2, n), NOIR, .85)
        z.r += .4 * n + .16 * m
        z.b[:] = .4


# ------------------------------------------------------------------------------------------------ couches
def couvrir(bas, haut, masque, ep=.16, ombre=.75, frange=None):
    """Pose une couche sur une autre là où masque vaut vrai (une fonction de la zone, ou une liste par zone) ; son bord fait de l'ombre."""
    for i, (b, h) in enumerate(zip(bas.zones, haut.zones)):
        m = masque[i] if isinstance(masque, (list, tuple)) else masque(b)
        m = (np.asarray(m) > .5) & (h.a > .5)
        d = champ(m, b.boucle)
        dec = int(.12 * E)
        o = np.roll(d, dec, 0)
        o[:dec] = d[:dec]
        b.c *= (1 - ombre * np.exp(np.minimum(np.maximum(o, d), 0) / .20) * ~m)[..., None]
        if frange is not None:                                       # bord effiloché, plus clair
            h.pose(doux(.17, .0, d) * m * doux(-.15, .1, frac(b, 77 + i, 5, 5, 2)), frange, .8)
        b.c = np.where(m[..., None], h.c, b.c)
        b.r = np.where(m, h.r + ep, b.r)
        b.b = np.where(m, h.b, b.b)
        b.a = np.maximum(b.a, m)
    return bas


def plaie2(t, trou, peau_, dessous, g, os=None, m_os=None, bord_=1.0):
    """Blessure en couches : peau nécrosée puis retroussée au bord, liseré de graisse, muscle, fond noir, os s'il y en a un."""
    for i, (z, p, q) in enumerate(zip(t.zones, peau_.zones, dessous.zones)):
        h = np.asarray(trou(z)) > .5 if callable(trou) else trou[i]
        d = champ(h, z.boucle)
        n = frac(z, g + i, 2.2, 2.2, 3)
        c = p.c.copy()
        nec = np.exp(np.minimum(d, 0) / (.55 * bord_)) * ~h
        c *= 1 - nec[..., None] * np.array([.50, .68, .66], np.float32)
        lev = doux(-.17, -.05, d) * ~h
        c = c * (1 - .6 * lev[..., None]) + (p.c * .4 + c255(150, 96, 78) * .6) * .6 * lev[..., None]
        s = q.c * (.45 + .55 * doux(0, .5, d))[..., None]
        gr = doux(.22, .06, d + n * .12) * h
        s = s * (1 - .75 * gr[..., None]) + (GRAS * (.8 + n)[..., None]) * .75 * gr[..., None]
        r = q.r - .25 + .05 * n
        br = q.b
        if os is not None:
            mo = (np.asarray(m_os(z)) > .5) & h & (d > .15)
            do = champ(mo, z.boucle)
            s = s * (1 - .7 * np.exp(np.minimum(do, 0) / .16) * ~mo)[..., None]
            s = np.where(mo[..., None], os.zones[i].c * (.55 + .45 * doux(0, .28, do))[..., None], s)
            r = np.where(mo, os.zones[i].r - .02 + .15 * doux(0, .4, do), r)
            br = np.where(mo, 0, br)
        z.c = np.where(h[..., None], s, c)
        z.r = np.where(h, r, p.r + .12 * lev)
        z.b = np.where(h, br, p.b)
        z.a = np.maximum(z.a, p.a)
    return t


def sang2(z, m, k=.92, tissu_=False, humide=.25):
    """Sang séché : brun presque noir au milieu, auréole plus sombre au bord, rien de rouge vif."""
    m = np.clip(m, 0, 1)
    d = champ(m > .5, z.boucle)
    e = np.clip(.55 * doux(.05, .7, d) + .7 * np.exp(-((d - .06) / .07) ** 2) + .35 * (m > .5) * (1 + 0 * d), 0, 1)
    c = SANG * (1 - e[..., None]) + SEC * e[..., None]
    a = (m * k)[..., None]
    z.c = z.c * (1 - a) + (z.c * (.26 if tissu_ else .10) + c * (.80 if tissu_ else .92)) * a
    z.b = np.where(m > .5, humide, z.b)


def tache2(z, x, y, r, g, plat=1.):
    a, b = dx(z, x), (z.y - y) / plat
    d = np.hypot(a, b) / r + frac(z, g, .8 / r, .8 / r, 4, .6) * 2.0
    return (d < .85) * 1.


def gouttes(z, x, y, r, g, n=14):
    rg = np.random.default_rng(g)
    m = np.zeros_like(z.a)
    for _ in range(n):
        a, q = rg.uniform(0, 6.28), r * rg.uniform(.2, 1) ** .6
        m = np.maximum(m, ellipse(z, x + q * np.cos(a), y + q * np.sin(a), *(rg.uniform(.05, .17, 2)), rg.uniform(0, 3)))
    return m


def coulures(z, x0, x1, y0, long, n, g, ep=.16):
    """Coulures : filets qui ondulent, s'amincissent et finissent par une goutte. y0 : nombre ou fonction de x."""
    rg = np.random.default_rng(g)
    m = np.zeros_like(z.a)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + rg.uniform(.05, .95)) / n
        a, l, w = y0(x) if callable(y0) else y0, long * rg.uniform(.15, 1) ** 1.6 + .3, ep * rg.uniform(.5, 1.25)
        t = np.clip((z.y - a) / l, 0, 1)
        e = np.abs(dx(z, x + .13 * np.sin(z.y * rg.uniform(.9, 1.9) + i) + rg.uniform(-.12, .12) * t))
        m = np.maximum(m, (e < w * (1 - .55 * t) + .05 * (t < .12)) & (z.y > a - .25) & (z.y < a + l))
        m = np.maximum(m, ellipse(z, x + .13 * np.sin((a + l) * 1.4 + i), a + l, w * .85, w * 1.25))
    return m


def bas_lambeaux(z, y, g, amp=1.6, f=.6, fils=10, larg=8):
    """Masque d'un vêtement déchiré par le bas : lambeaux inégaux et fils qui pendent."""
    lim = y + 2 * amp * (frac(z, g, f, .02, 3, .5) + .22 * frac(z, g + 1, 2.4, .02, 2)) - .10
    m = z.y < lim
    rg = np.random.default_rng(g)
    for _ in range(fils):
        x = rg.uniform(-larg, larg)
        m = m | ((np.abs(dx(z, x + .12 * np.sin(z.y * 3 + x))) < .055) & (z.y < y + rg.uniform(.2, 1.3) * amp) & (z.y > y - 1.5 * amp))
    return m


def dechirure(z, x, y, rx, ry, g, ang=0., k=.55, f=.9):
    """Trou aux bords irréguliers (accrocs en pointe)."""
    a, b = dx(z, x), z.y - y
    ca, sa = np.cos(ang), np.sin(ang)
    u, v = a * ca + b * sa, -a * sa + b * ca
    return np.sqrt((u / rx) ** 2 + (v / ry) ** 2) + 2 * k * (frac(z, g, f, f, 4, .6)) + .22 * frac(z, g + 1, 3.5, .7, 2) < .95


def etoffe2(t, c, g, genre="torse", k=1.5, sale=.6, grain=.09):
    """Tissu : trame, plis francs, zones passées et crasse."""
    tissu(t, c, g, grain, .09, (6, 6))
    plis(t, genre, g + 1, k)
    for z in t.zones:
        a, b = frac(z, g + 3, .35, .3, 4), frac(z, g + 4, 1.4, 1.1, 4)
        z.pose(doux(.03, .26, a), np.asarray(c) * .42 + c255(40, 30, 22) * .35, .75 * sale)
        z.pose(doux(.06, .22, b), np.asarray(c) * .55 + c255(52, 40, 28) * .3, .55 * sale)
        z.fonce(doux(.05, .25, -a), 1.10)
    return t


def fin(t, force=1.15, dur=True):
    eclairer(t, force)
    for z in t.zones:                                                 # un peu de contraste, jamais de noir bouché
        z.c = np.clip(z.c, 0, 1)
    return decoupe(t, N, dur)


def nu(w, h, d, dy=0., vide=False):
    t = T(w, h, d)
    if dy:
        t.decale(dy)
    if vide:
        t.vide()
    return t


def boite(os, x, y, z, t, faces=TOUT, **k):
    """Boîte à la taille de sa toile."""
    return Bt(os, x, y, z, t.w, t.h, t.d, fin(t), faces, **k)
