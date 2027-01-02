"""La suite, en maquette blanche : mêmes volumes que les modèles à venir, sans leurs matières. Seulement pour les images : rien ici ne va dans le jeu.

Repère de chaque volume : le sol en y 0, la façade vers le sud (z croissant)."""
import math

import numpy as np

from formes3d import DECOUPE, PLEIN, VERRE, Modele, rot

GRIS = {"g_mur": "#cfc8ba", "g_toit": "#77706a", "g_bois": "#9b8b76", "g_vitre": "#4a5962", "g_beton": "#aeaca6", "g_tole": "#8d9698", "g_sol": "#8f8a80"}


def image(nom):
    """Papier mâché : une teinte, un grain à peine visible, des lignes pour les lattes et les tôles."""
    from toile import Toile
    T = Toile(2, 2, GRIS[nom])
    T.varier(.05, 3, 2)
    if nom == "g_bois":
        for i in range(8):
            T.joint(T.x - i * .25, .014, .5)
    if nom == "g_toit":
        for i in range(8):
            T.joint(T.y - i * .25, .016, .45)
            for j in range(4):
                T.joint(np.where((T.y > i * .25) & (T.y < i * .25 + .25), T.x - j * .5 - .25 * (i % 2), 9), .012, .35)
    if nom == "g_tole":
        T.ombre *= .80 + .20 * np.cos(T.x * 2 * math.pi / .25)
    if nom == "g_mur":
        for i in range(8):
            T.joint(T.y - i * .25, .012, .28)
    if nom == "g_beton":
        T.joint(T.y - 1, .014, .4), T.joint(T.x - .01, .014, .4)
    q = T.cuire()
    q[..., 3] = 1
    return (np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)


TAILLES = {n: (2, 2) for n in GRIS}


def _mur(m, hg, hd, h, tex, trous=()):
    """Mur vertical entre deux points (x, z), vu de dehors de gauche à droite."""
    (x0, z0), (x1, z1) = hg, hd
    l = math.hypot(x1 - x0, z1 - z0)
    m.nappe((x0, h, z0), (x0, 0, z0), (x1, 0, z1), (x1, h, z1), tex, nx=math.ceil(l), ny=math.ceil(h), trous=[(a, h - d, c, h - b) for a, b, c, d in trous])


def bloc(m, x0, z0, x1, z1, h, tex="g_mur", s=(), n=(), e=(), o=()):
    """Corps de logis ; ouvertures par côté : (début, bas, fin, haut, sorte) ; sorte v (vitre) ou p (porte)."""
    for a, b, l in (((x0, z1), (x1, z1), s), ((x1, z0), (x0, z0), n), ((x1, z1), (x1, z0), e), ((x0, z0), (x0, z1), o)):
        _mur(m, a, b, h, tex, [q[:4] for q in l])
        d = np.array([b[0] - a[0], b[1] - a[1]], float)
        d /= np.linalg.norm(d)
        nn = np.array([-d[1], d[0]])                                      # vers dehors
        P = lambda t, yy, k: (a[0] + d[0] * t + nn[0] * k, yy, a[1] + d[1] * t + nn[1] * k)  # noqa: E731
        m.nue = True                                                     # pas d'ombre portée par les cadres : la maquette reste nette
        for t0, y0, t1, y1, sorte in l:
            r = -.18
            m.nappe(P(t0, y1, r), P(t0, y0, r), P(t1, y0, r), P(t1, y1, r), {"v": "g_vitre", "p": "g_bois", "t": "g_tole"}[sorte], lu=2 if sorte == "v" else None)
            for A, B in (((t0, y1), (t0, y0)), ((t1, y0), (t1, y1)), ((t1, y1), (t0, y1)), ((t0, y0), (t1, y0))):
                m.nappe(P(*A, r), P(*A, .04), P(*B, .04), P(*B, r), "g_bois", lv=.2)
            c = .12
            for A, B, C, D in ((t0 - c, t1 + c, y1, y1 + c), (t0 - c, t1 + c, y0 - c, y0), (t0 - c, t0, y0, y1), (t1, t1 + c, y0, y1)):
                m.nappe(P(A, D, .04), P(A, C, .04), P(B, C, .04), P(B, D, .04), "g_beton")
            if sorte == "v":
                k = max(1, round((t1 - t0) / .9))
                for i in range(1, k):
                    t = t0 + (t1 - t0) * i / k
                    m.nappe(P(t - .03, y1, r + .03), P(t - .03, y0, r + .03), P(t + .03, y0, r + .03), P(t + .03, y1, r + .03), "g_beton")
        m.nue = False
    if h < 1:                                                            # soubassement : son dessus se voit
        m.nappe((x0, h, z0), (x0, h, z1), (x1, h, z1), (x1, h, z0), tex, nx=math.ceil(x1 - x0), ny=math.ceil(z1 - z0))


def toit(m, x0, z0, x1, z1, y, mont, axe="x", d=.45, ep=.16, tex="g_toit", mur="g_mur"):
    """Toit à deux pans lisses, débord d ; pignons compris. axe : sens du faîtage."""
    n0 = len(m.f)
    if axe == "z":
        x0, z0, x1, z1, X0, Z0 = 0, 0, z1 - z0, x1 - x0, x0, z0
    zm, dem = (z0 + z1) / 2, (z1 - z0) / 2
    p = mont / dem
    f = y + mont + ep
    yb = y - d * p + ep
    a, b = x0 - d, x1 + d
    n = math.ceil(b - a)
    m.nappe((a, f, zm), (a, yb, z1 + d), (b, yb, z1 + d), (b, f, zm), tex, nx=n, ny=4)
    m.nappe((b, f, zm), (b, yb, z0 - d), (a, yb, z0 - d), (a, f, zm), tex, nx=n, ny=4)
    m.nappe((a, yb - ep, z1 + d), (a, f - ep, zm), (b, f - ep, zm), (b, yb - ep, z1 + d), "g_bois", nx=n, ny=2)
    m.nappe((b, yb - ep, z0 - d), (b, f - ep, zm), (a, f - ep, zm), (a, yb - ep, z0 - d), "g_bois", nx=n, ny=2)
    m.nappe((a, yb, z1 + d), (a, yb - ep, z1 + d), (b, yb - ep, z1 + d), (b, yb, z1 + d), "g_beton", nx=n)
    m.nappe((b, yb, z0 - d), (b, yb - ep, z0 - d), (a, yb - ep, z0 - d), (a, yb, z0 - d), "g_beton", nx=n)
    for x, s in ((a, -1), (b, 1)):
        for zz, s2 in ((z1 + d, 1), (z0 - d, -1)):
            q = ((x, f, zm), (x, f - ep, zm), (x, yb - ep, zz), (x, yb, zz))
            m.nappe(*(q if s * s2 < 0 else q[::-1]), "g_beton", lu=None)
    for x, s in ((x0, -1), (x1, 1)):                                      # pignons
        for zz, s2 in ((z1, 1), (z0, -1)):
            k = math.ceil(mont / 2)
            for i in range(k):                                           # tranches de deux blocs : les lattes gardent leur pas
                ya, yb2 = mont - i * 2, max(0, mont - i * 2 - 2)
                za, zb = zm + (zz - zm) * (1 - ya / mont), zm + (zz - zm) * (1 - yb2 / mont)
                q = [(x, y + ya, zm), (x, y + yb2, zm), (x, y + yb2, zb), (x, y + ya, za)]
                v = (ya - yb2)
                m.face(q if s * s2 < 0 else [q[3], q[2], q[1], q[0]], [(0, 0), (0, v), (1, v), (1, 0)], mur)
    if axe == "z":
        m.bouger(n0, rot("y", -90), (X0 + z1, 0, Z0))


def _porche(m, x0, x1, z0, z1, h, haut=3.0, pas=3.0, marches=None):
    m.boite((x0, 0, z0), (x1, h, z1), "g_bois", "soeh")
    n = round((x1 - x0) / pas)
    for i in range(n + 1):
        x = x0 + .12 + (x1 - x0 - .24) * i / n
        m.boite((x - .1, h, z1 - .28), (x + .1, haut, z1 - .08), "g_bois", "soen")
        if i < n:
            xb = x0 + .12 + (x1 - x0 - .24) * (i + 1) / n
            if marches and x - .2 < sum(marches) / 2 < xb + .2:
                continue
            m.barre((x, h + .95, z1 - .18), (xb, h + .95, z1 - .18), .08, .09, "g_bois", lv=.1)
            m.barre((x, h + .15, z1 - .18), (xb, h + .15, z1 - .18), .06, .06, "g_bois", lv=.1)
            for k in range(1, 8):
                t = x + (xb - x) * k / 8
                m.barre((t, h + .15, z1 - .18), (t, h + .95, z1 - .18), .05, .05, "g_bois", haut=(0, 0, 1), lv=.05)
    m.nappe((x0 - .2, haut + .75, z0), (x0 - .2, haut + .1, z1 + .3), (x1 + .2, haut + .1, z1 + .3), (x1 + .2, haut + .75, z0), "g_toit", nx=6, dos=True)
    m.nappe((x0 - .2, haut + .1, z1 + .3), (x0 - .2, haut - .08, z1 + .3), (x1 + .2, haut - .08, z1 + .3), (x1 + .2, haut + .1, z1 + .3), "g_beton", nx=6, dos=True)
    if marches:
        k = max(2, round(h / .25))
        for i in range(k):
            m.boite((marches[0], 0, z1 + .3 * i), (marches[1], h - h * (i + 1) / (k + 1), z1 + .3 * (i + 1)), "g_bois", "soeh")


def maison_2():
    """Petite maison de plain-pied : 13 x 9, combles, galerie de bois, cheminée."""
    m = Modele(TAILLES, 9)
    b = .5
    bloc(m, -.15, -.15, 13.15, 9.15, b, "g_beton")
    n0 = len(m.f)
    bloc(m, 0, 0, 13, 9, 3.2, s=((1.4, .9, 3.4, 2.2, "v"), (5.5, 0, 6.6, 2.15, "p"), (9.2, .9, 11.6, 2.2, "v")), n=((2, .9, 4, 2.2, "v"), (8, .9, 10, 2.2, "v")), e=((1.5, .9, 3.2, 2.2, "v"), (5.6, .9, 7.3, 2.2, "v")), o=((3.4, .9, 5.4, 2.2, "v"),))
    toit(m, 0, 0, 13, 9, 3.2, 3.5)
    for x in (0, 13):                                                    # fenêtre de pignon
        s = 1 if x else -1
        q = ((x + .03 * s, 5.2, 5.1), (x + .03 * s, 4.1, 5.1), (x + .03 * s, 4.1, 3.9), (x + .03 * s, 5.2, 3.9))
        m.nappe(*(q if s > 0 else q[::-1]), "g_vitre", lu=2)
    m.boite((2.1, 3.4, 2.2), (3.0, 7.6, 3.1), "g_beton", "nseoh")
    m.boite((2.0, 7.6, 2.1), (3.1, 7.8, 3.2), "g_sol", "nseohb")
    m.bouger(n0, d=(0, b, 0))
    _porche(m, 3.6, 10.0, 9.0, 11.2, b, 3.0, 3.2, (5.4, 6.8))
    return m.f


def maison_3():
    """Grande maison de deux niveaux : corps de 17 x 10, aile en retour, lucarnes, galerie sur toute la façade."""
    m = Modele(TAILLES, 9)
    b = .6
    bloc(m, -.15, -.15, 17.15, 10.15, b, "g_beton"), bloc(m, 10.85, 9, 17.15, 14.15, b, "g_beton")
    n0 = len(m.f)
    v = lambda x, y, l=1.8, h=1.4: (x, y, x + l, y + h, "v")  # noqa: E731
    bloc(m, 0, 0, 17, 10, 6.4, s=(v(1.3, .9, 2.2), (5.0, 0, 6.3, 2.25, "p"), v(7.9, .9, 2.0), v(1.5, 4.1), v(5.0, 4.1, 1.4), v(8.0, 4.1)), n=(v(2, .9), v(7, .9), v(12, .9), v(2, 4.1), v(7, 4.1), v(12, 4.1)),
         e=(v(1, .9), v(5, 4.1), v(1, 4.1)), o=(v(2, .9), v(6, .9), v(2, 4.1), v(6, 4.1)))
    bloc(m, 11, 10, 17, 14, 6.4, s=(v(1.6, .9, 2.8, 1.5), v(1.9, 4.1, 2.2, 1.5)), e=(v(1.1, .9), v(1.1, 4.1)), o=(v(1.1, 4.1, 1.6),))
    toit(m, 0, 0, 17, 10, 6.4, 3.9)
    toit(m, 11, 6.5, 17, 14, 6.4, 2.9, "z")
    for x in (2.2, 6.4):                                                 # lucarnes
        k = len(m.f)
        bloc(m, 0, 0, 1.8, 3.0, 1.5, s=((.3, .35, 1.5, 1.35, "v"),))
        toit(m, 0, 0, 1.8, 3.0, 1.5, .8, "z", .22, .1)
        m.bouger(k, d=(x, 7.3, 5.6))
    m.boite((13.2, 6, 2.0), (14.3, 11.6, 3.1), "g_beton", "nseoh")
    m.boite((13.1, 11.6, 1.9), (14.4, 11.8, 3.2), "g_sol", "nseohb")
    m.bouger(n0, d=(0, b, 0))
    _porche(m, .2, 10.8, 10.0, 12.6, b, 3.15, 2.65, (4.9, 6.5))
    return m.f


def garage():
    """Garage : 7 x 8, toit de tôle à deux pans, grande porte à sections, porte de service."""
    m = Modele(TAILLES, 9)
    bloc(m, -.1, -.1, 7.1, 8.1, .15, "g_beton")
    bloc(m, 0, 0, 7, 8, 3.5, s=((1, .15, 6, 3.05, "t"),), e=((1.2, .15, 2.2, 2.25, "p"), (4.2, 1.3, 6.2, 2.3, "v")), o=((3, 1.3, 5, 2.3, "v"),))
    toit(m, 0, 0, 7, 8, 3.5, 1.9, "z", .35, .12, "g_tole")
    for i in range(1, 5):
        y = .15 + 2.9 * i / 5
        m.nappe((1, y + .03, 7.84), (1, y - .03, 7.84), (6, y - .03, 7.84), (6, y + .03, 7.84), "g_sol")
    m.boite((2.9, 3.15, 8.0), (4.1, 3.3, 8.35), "g_sol", "soehb")
    return m.f


def cloture_bois(l=12):
    """Planches debout sur deux lisses, hauteurs inégales, portillon."""
    m = Modele(TAILLES, 9)
    al = np.random.default_rng(3)
    x = 0
    while x < l - .05:
        w, h = al.uniform(.20, .27), al.uniform(2.85, 3.15)
        d = al.uniform(-.015, .015)
        m.boite((x, 0, d), (x + w, h, d + .05), "g_bois", "nseoh", u=.02)
        x += w + .02
    for y in (.6, 1.6, 2.5):
        m.boite((0, y, -.09), (l, y + .14, -.02), "g_bois", "nhb", lv=None)
    for i in range(4):
        m.boite((i * (l - .2) / 3, 0, -.28), (i * (l - .2) / 3 + .2, 3.05, -.09), "g_bois", "nseoh")
    return m.f


def palissade_tole(l=12):
    """Grandes tôles sur ossature d'acier, renforts en biais, passerelle derrière."""
    m = Modele(TAILLES, 9)
    al = np.random.default_rng(5)
    for i in range(6):
        h, d = 3.9 + al.uniform(-.15, .15), .05 * (i % 2)
        m.boite((i * 2, 0, d), (i * 2 + 2.06, h, d + .05), "g_tole", "nseoh")
    for i in range(5):
        x = i * 3
        m.boite((x - .1, 0, -.3), (x + .1, 4.3, -.05), "g_sol", "nseoh")
        m.barre((x, 2.6, -.2), (x, 0, -1.7), .14, .14, "g_sol", haut=(1, 0, 0), lv=.2)
    for y in (1.0, 2.7):
        m.boite((0, y, -.16), (l, y + .16, -.02), "g_sol", "nhb")
    for i in range(3):
        m.nappe((1.2 + i * 4.2, 2.6, .12), (1.3 + i * 4.2, 1.1, .12), (2.9 + i * 4.2, 1.2, .12), (2.8 + i * 4.2, 2.7, .12), "g_beton")
    return m.f


def mur_beton(l=12):
    """Éléments de béton à pied large, couronnés de barbelé."""
    m = Modele(TAILLES, 9)
    for i in range(4):
        a, b = i * 3 + .03, i * 3 + 2.97
        p = [(-.75, 0), (-.75, .35), (-.22, .75), (-.15, 4.2), (.15, 4.2), (.22, .75), (.75, .35), (.75, 0)]
        for (z0, y0), (z1, y1) in zip(p[:-1], p[1:]):
            if y0 == y1 == 0:
                continue
            m.nappe((b, y1, z1), (b, y0, z0), (a, y0, z0), (a, y1, z1), "g_beton", nx=2)
        for x, s in ((a, -1), (b, 1)):
            for q in (((-.15, 4.2), (-.22, .75), (.22, .75), (.15, 4.2)), ((-.22, .75), (-.75, .35), (.75, .35), (.22, .75)), ((-.75, .35), (-.75, 0), (.75, 0), (.75, .35))):
                c = [(x, y, z) for z, y in q]
                m.nappe(*(c if s < 0 else c[::-1]), "g_beton")
        for x in (a + .3, b - .3):
            m.barre((x, 4.15, 0), (x, 4.75, .35), .05, .05, "g_sol", haut=(1, 0, 0), lv=.1)
    for t in (.25, .6, .95):
        m.barre((0, 4.15 + .6 * t, .35 * t), (l, 4.15 + .6 * t, .35 * t), .025, .025, "g_sol", lv=.05)
    return m.f


TOUT = {"maison_2": maison_2, "maison_3": maison_3, "garage": garage, "cloture_bois": cloture_bois, "palissade_tole": palissade_tole, "mur_beton": mur_beton}
