"""Patrons communs des tenues : torse, manches, gants, pantalon, bottes, calottes. Chaque emplacement a sa profondeur, la même pour toutes les tenues
(manche < protection d'épaule, pantalon < sangle < coque de genou, jambe < botte) : deux pièces de deux tenues peuvent se porter ensemble sans se toucher."""
import numpy as np

from ours import ecart, genouillere, molle  # noqa: F401
from pix import Rampe, alea, hexa  # noqa: F401
from tissus import *  # noqa: F401,F403
from tissus import CREME, FER, bande, cadre, fond, ligne_y, met, octo, pli, tirets, trame

PLIS_TORSE = [(1.0, 13.4, 4.6, 12.7, 0.35), (4.8, 12.5, 8.6, 13.6, 0.35), (1.4, 15.3, 4.2, 14.4, 0.25), (13, 13.3, 17, 12.6, 0.3), (17.4, 14.6, 21.0, 13.8, 0.3), (13.5, 16.8, 16.5, 16.2, 0.2), (1.0, 20.0, 3.0, 21.2, 0.2), (5.6, 21.2, 7.6, 20.0, 0.2)]
PLIS_BRAS = [(4.6, 19.2, 8.6, 18.2, 0.45), (5.4, 17.3, 9.4, 18.0, 0.40), (0.4, 18.8, 3.6, 18.0, 0.35), (0.6, 16.6, 3.4, 17.2, 0.3), (10.2, 18.9, 13.2, 18.1, 0.35), (4.9, 22.2, 8.8, 22.6, 0.4), (1.0, 15.6, 4.0, 15.1, 0.2), (5.6, 15.5, 8.8, 15.0, 0.25)]
PLIS_JAMBE = [(0.2, 9.9, 3.6, 10.7, 0.3), (0.4, 8.9, 3.0, 8.4, 0.3), (0.6, 5.7, 3.8, 5.2, 0.35), (4.6, 5.9, 8.0, 5.3, 0.35), (9.4, 6.4, 12.6, 5.7, 0.35), (9.6, 9.8, 12.8, 10.6, 0.3), (9.8, 8.3, 12.2, 7.7, 0.25)]


def uni(h):
    """Peintre d'un dessous qu'on ne voit presque jamais : une seule couleur."""
    return lambda t, *a: t.im.__setitem__((..., slice(0, 3)), hexa(h))


def torse(o, peintre, dessus, c=0.7):
    o.tube([octo(-4.55, 4.55, -2.62, 2.62, y, (c,) * 4) for y in (10.7, 24.05)], peintre, "body", haut=dessus, bas=uni("#1d1a17"))


def manches(o, peintre, dessus, bas=12.75, ample=0.0):
    """Manche longue, épaule tombante ; bas : hauteur du poignet ; ample : largeur en plus (vestes matelassées)."""
    a, e = len(o.f), ample
    M = [octo(3.92, 8.18, -2.18, 2.18, bas, (0, 0.3, 0.3, 0)), octo(3.86, 8.34 + e, -2.32 - e, 2.32 + e, bas + 0.95, (0, 0.5, 0.5, 0)), octo(3.80, 8.48 + e, -2.44 - e, 2.44 + e, 18.4, (0, 0.65, 0.65, 0)),
         octo(3.85, 8.42 + e, -2.42 - e, 2.42 + e, 22.7, (0, 0.6, 0.6, 0)), octo(3.90, 8.14 + e * 0.7, -2.16 - e * 0.7, 2.16 + e * 0.7, 24.06, (0, 0.25, 0.25, 0)), octo(3.95, 7.10, -1.75, 1.75, 24.62, (0, 0.5, 0.5, 0))]
    o.tube(M, peintre, "right_arm", haut=dessus, bas=uni("#17120e"))
    o.double(a)


def manches_revers(o, peintre, revers, dessus, bas=13.25):
    """Manche longue à revers retourné au poignet : la chemise du joueur ne se voit jamais dessous."""
    a = len(o.f)
    M = [octo(3.86, 8.32, -2.32, 2.32, bas + 0.6, (0, 0.5, 0.5, 0)), octo(3.80, 8.48, -2.44, 2.44, 18.4, (0, 0.65, 0.65, 0)), octo(3.85, 8.42, -2.42, 2.42, 22.7, (0, 0.6, 0.6, 0)),
         octo(3.90, 8.14, -2.16, 2.16, 24.06, (0, 0.25, 0.25, 0)), octo(3.95, 7.10, -1.75, 1.75, 24.62, (0, 0.5, 0.5, 0))]
    o.tube(M, peintre, "right_arm", haut=dessus)
    o.tube([octo(3.78, 8.52, -2.52, 2.52, bas, (0, 0.5, 0.5, 0)), octo(3.78, 8.50, -2.50, 2.50, bas + 1.05, (0, 0.5, 0.5, 0))], revers, "right_arm", haut=lambda t: revers(t, 0, 0), bas=uni("#2a241c"))
    o.double(a)


def gants(o, r, dos=None, haut=13.6):
    """Gant ajusté : quatre doigts, poing fermé dessous ; dos(t) : ce qui est cousu sur le dos de la main."""
    px, a = 1.0 / o.D, len(o.f)

    def cote(t, i, k):
        t.aplat(r)
        l = {0: t.x - 4.0, 2: t.z + 2.0, 4: t.x - 4.0, 6: t.z + 2.0}.get(i, t.x)
        d = np.mod(l + 1e-6, 1.0)
        met(t, (d < px) & (t.y < 12.8), r, 0)
        met(t, (d >= px) & (d < 2 * px) & (t.y < 12.8), r, r.base + 1)
        met(t, (t.y > 12.8) & (t.y < 12.8 + px), r, r.base - 1)
        if i == 2 and dos:
            dos(t)

    def poing(t):
        t.aplat(r)
        d = np.mod(t.x - 4.0 + 1e-6, 1.0)
        met(t, d < px, r, 0)
        met(t, (d >= px) & (d < 2 * px), r, r.base + 1)
        m = (t.z > 0.5) & (t.z < 1.4) & (t.x < 6.6)
        met(t, m, r, r.base + 1)
        met(t, m & ((t.z > 1.4 - px) | (t.x > 6.6 - px)), r, 0)
    o.tube([octo(3.88, 8.12, -2.12, 2.12, y, (0, 0, 0, 0)) for y in (11.86, haut)], cote, "right_arm", bas=poing)
    o.double(a)


def ceinture(o, r, boucle, passants=None, y1=12.05, extra=None):
    def f(t, i, k):
        t.aplat(r)
        met(t, t.v < 1, r, r.base + 2)
        met(t, t.v >= t.h - 1, r, 0)
        if passants is not None and i in (0, 4):
            met(t, np.abs(np.abs(t.x) - 2.9) < 0.22, passants, 2)
        if i == 0:
            q = np.abs(t.x) < 0.72
            met(t, q, boucle, boucle.base)
            met(t, q & (t.v < 1), boucle, boucle.base + 1)
            met(t, (np.abs(t.x) < 0.42) & (t.v > 0) & (t.v < t.h - 1), r, 0)
        if extra:
            extra(t, i)
    o.tube([octo(-4.68, 4.68, -2.76, 2.76, y, (0.75,) * 4) for y in (10.95, y1)], f, "body", bas=uni("#1d1a17"))


def jambes(o, peintre, gauche=None, bas=4.6):
    """Pantalon droit ; gauche : peintre de la jambe gauche si elle diffère."""
    J = [octo(-0.13, 4.20, -2.24, 2.24, bas, (0, 0.5, 0.5, 0)), octo(-0.13, 4.36, -2.40, 2.40, 7.4, (0, 0.6, 0.6, 0)), octo(-0.13, 4.40, -2.42, 2.42, 12.2, (0, 0.6, 0.6, 0))]
    a = len(o.f)
    o.tube(J, peintre, "right_leg", sans=(5, 7))
    n = len(o.f) - a
    o.double(a)
    if gauche:
        w = type(o)(o.D)
        w.tube(J, gauche, "right_leg", sans=(5, 7))
        for x in range(n):
            o.f[a + n + x][2] = w.f[x][2][:, ::-1].copy()


def poche_jambe(o, peintre, y0=7.6, y1=10.5, ep=0.55):
    a = len(o.f)
    o.pose((4.36, y0, -1.5), (4.36 + ep, y1, 1.5), peintre, "droite devant arriere haut bas", "right_leg")
    o.double(a)


def bottes(o, semelle, cuir, haut=5.0, bout=-3.25, dessus=None, col=None, tige=0.0):
    """Botte ou chaussure : semelle, empeigne à bout rond, tige (tige : largeur en plus, par-dessus le pantalon) ; col(t, i, k) : bourrelet du haut (laine, fourrure), facultatif."""
    a = len(o.f)
    c = lambda d: (0.0, d, 0.5, 0.0)
    o.tube([octo(-0.165, 4.42, bout - 0.20, 2.62, y, c(0.7)) for y in (-0.02, 0.72)], semelle, "right_leg", bas=lambda t: semelle(t, 9, 0), haut=lambda t: semelle(t, 8, 0), sans=(5, 7))
    B = [octo(-0.19, 4.28, bout, 2.48, 0.72, c(0.7)), octo(-0.19, 4.26, bout + 0.2, 2.46, 1.75, c(0.75)), octo(-0.19, 4.24 + tige * 0.6, -2.46 - tige * 0.6, 2.46 + tige * 0.6, 2.75, c(0.6)), octo(-0.19, 4.26 + tige, -2.46 - tige, 2.46 + tige, haut, c(0.6))]
    o.tube(B, cuir, "right_leg", haut=dessus or uni("#1c1611"), sans=(5, 7))
    if col:
        o.tube([octo(-0.225, 4.42, -2.60, 2.60, haut - 0.25, c(0.6)), octo(-0.225, 4.40, -2.58, 2.58, haut + 0.6, c(0.6))], col, "right_leg", haut=lambda t: col(t, 0, 0), sans=(5, 7))
    o.double(a)


def semelle_std(r, claire=None):
    def f(t, i, k):
        c = claire or r
        t.aplat(r, i=-1 if claire is None else 0)
        met(t, t.v < 1, c, c.base + (0 if claire is None else 1))
        met(t, (t.v >= t.h - 2) & ((t.u // 2) % 2 == 0), r, 0)
        ecart(t, i, r)
    return f


def lacets(t, i, k, r, lacet, x=2.05, haut=9.0):
    """Languette sombre et lacets, un rang tous les quatre points."""
    if i == 0 and k in (1, 2):
        px = 1.0 / t.D
        m = (np.abs(t.x - x) < 0.85) & (t.y < haut)
        met(t, m, r, r.base - 1)
        v = np.floor((t.y - 1.75) * t.D).astype(int) % 4
        met(t, m & (np.abs(t.x - x) < 0.62) & (v == 1), lacet, 1)
        met(t, m & (np.abs(t.x - x) < 0.62) & (v == 0), r, 0)
        met(t, m & (np.abs(np.abs(t.x - x) - 0.72) < px / 1.9) & (v == 1), FER, 3)


def rond12(a, plat, coin, y, dz=0.0, b=None):
    """Anneau à douze points : façades droites de -plat à plat, coins arrondis par (coin, coin) ; b : demi-profondeur si elle diffère."""
    b = a if b is None else b
    P = [(-plat, -b), (plat, -b), (coin, -coin * b / a), (a, -plat), (a, plat), (coin, coin * b / a), (plat, b), (-plat, b), (-coin, coin * b / a), (-a, plat), (-a, -plat), (-coin, -coin * b / a)]
    return np.array([(x, y, z + dz) for x, z in P], float)


def facette(o, partie, q, peintre, n=None):
    """Une facette seule (visière, pan de tissu, sangle), notée pour la pièce en cours."""
    o.face(q, lambda t: (setattr(t, "s", t.x + t.z), peintre(t))[1], partie, n=n)
    o._note()


def deux(o, partie, q, peintre):
    """La facette et sa jumelle de l'autre côté, image retournée."""
    a = len(o.f)
    facette(o, partie, q, peintre)
    p, q, im, v, n = o.f[a]
    o.f.append([p.replace("right", "left"), q[[3, 2, 1, 0]] * (-1, 1, 1), im[:, ::-1].copy(), v, n])
    o._note()


def bruit3(x, y, z, g, taille):
    """Bruit doux dans l'espace, sans couture entre facettes, par paquets de deux points."""
    P = [np.floor(np.asarray(c) * 4) / 4 / s for c, s in zip((x, y, z), taille)]
    b = [np.floor(c).astype(int) for c in P]
    f = [c - np.floor(c) for c in P]
    f = [c * c * (3 - 2 * c) for c in f]
    v = 0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                w = (f[0] if i else 1 - f[0]) * (f[1] if j else 1 - f[1]) * (f[2] if k else 1 - f[2])
                v = v + w * alea(b[0] + i + 57 * (b[2] + k), b[1] + j, g)
    return v


def barre(o, partie, a, b, l, e, n, peintre, bouts=True):
    """Barre droite de a à b (manche, fourreau) : large de l dans le plan, épaisse de e vers n. peintre(t, face) : dessus, cote, bout ; t.k : 0 au début, 1 à la fin."""
    a, b, n = [np.array(v, float) for v in (a, b, n)]
    n = n / np.linalg.norm(n)
    d = (b - a) / np.linalg.norm(b - a)
    w = np.cross(n, d) * l / 2
    n = n * e
    F = {"dessus": [b + w + n, a + w + n, a - w + n, b - w + n], "cote1": [b + w, a + w, a + w + n, b + w + n], "cote2": [b - w + n, a - w + n, a - w, b - w]}
    if bouts:
        F["bout1"] = [a + w + n, a + w, a - w, a - w + n]
        F["bout2"] = [b - w + n, b - w, b + w, b + w + n]
    for nom, q in F.items():
        def f(t, nom=nom):
            t.k = 1 - (t.v + 0.5) / t.h
            peintre(t, nom.rstrip("12"))
        facette(o, partie, q, f)


MURS = ("devant", "av_d1", "av_d2", "droite", "ar_d1", "ar_d2", "arriere", "ar_g1", "ar_g2", "gauche", "av_g1", "av_g2")


def coque(o, bas, anneaux, peintre, dessus, levre=None, monte=(8, 32, 56, 76)):
    """Casque ou capuche à douze pans. bas : anneau du bord, un point plus ou moins haut selon l'endroit ; peintre(t, nom du mur, étage) ; normales douces."""
    def nor(v, up):
        d = np.array([v[0], 0, v[2]], float)
        d = d / max(np.linalg.norm(d), 1e-9) * np.cos(np.radians(up))
        d[1] = np.sin(np.radians(up))
        return d
    R = [np.array(bas, float)] + [np.array(a, float) for a in anneaux]
    M = (0,) + tuple(monte)
    for k in range(len(R) - 1):
        for i in range(12):
            j = (i + 1) % 12
            q = [R[k + 1][j], R[k][j], R[k][i], R[k + 1][i]]
            o.face(q, lambda t, i=i, k=k: (setattr(t, "s", t.x + t.z), peintre(t, MURS[i], k))[1], "head", n=[nor(q[0], M[k + 1]), nor(q[1], M[k]), nor(q[2], M[k]), nor(q[3], M[k + 1])])
    r = R[-1]
    for a, b, c, d in ((0, 1, 2, 11), (11, 2, 3, 10), (10, 3, 4, 9), (9, 4, 5, 8), (8, 5, 6, 7)):
        o.face([r[c], r[b], r[a], r[d]], lambda t: (setattr(t, "s", t.x + t.z), dessus(t))[1], "head", n=[(0, 1, 0)] * 4)
    if levre:
        I = np.array(rond12(4.42, 2.75, 4.12, 0))
        for i in range(12):
            j = (i + 1) % 12
            a, b, c, d = R[0][i], R[0][j], I[j] + (0, R[0][j][1], 0), I[i] + (0, R[0][i][1], 0)
            o.face([b, c, d, a], uni(levre), "head")
    o._note()


def cagoule(o, r):
    """Cagoule de maille : une fente pour les yeux."""
    o.pour("face")
    px = 1.0 / o.D

    def f(t, k):
        t.aplat(r)
        met(t, t.u % 3 == 0, r, 1)
        if k == "devant":
            x, y = np.abs(t.x), np.abs(t.y - 28.15)
            coin = (x - 2.75).clip(0) + (y - 0.6).clip(0) > 0.75
            met(t, (x < 3.4 + 2 * px) & (y < 1.25 + 2 * px), r, 3)
            t.im[(x < 3.4) & (y < 1.25) & ~coin] = 0
    o.pose((-4.17, 23.9, -4.17), (4.17, 32.15, 4.17), f, "devant arriere droite gauche haut", "head")


def epaules(o, peintre, large=8.98, prof=2.92, y0=19.95, y1=25.0, r="#23251a", sangle=None):
    """Protections d'épaules, portées par le gilet ; sangle : peintre de la courroie sous le bras."""
    a = len(o.f)
    E = [octo(3.75, large, -prof, prof, y0, (0, 0.8, 0.8, 0)), octo(3.75, large + 0.24, -prof - 0.12, prof + 0.12, y0 + (y1 - y0) * 0.49, (0, 0.8, 0.8, 0)),
         octo(3.75, large - 0.13, -prof + 0.10, prof - 0.10, y0 + (y1 - y0) * 0.83, (0, 0.7, 0.7, 0)), octo(3.85, large - 1.43, -prof + 0.82, prof - 0.82, y1, (0, 0.6, 0.6, 0))]
    o.tube(E, peintre, "right_arm", haut=lambda t: peintre(t, 8, 3), bas=uni(r), sans=(5, 6, 7))
    if sangle:
        o.tube([octo(3.78, 8.90, -2.86, 2.86, y, (0, 0.65, 0.65, 0)) for y in (18.35, 18.85)], sangle, "right_arm", sans=(5, 6, 7))
    o.double(a)


def pochoir(t, dessin, a, cx, cy, pas, r, i=2, retourne=False):
    """Dessin (lignes de # et de .) posé au pochoir, centré ; a : coordonnée horizontale de la facette."""
    H, W = len(dessin), len(dessin[0])
    u, v = (a - cx) / pas + W / 2, (cy - t.y) / pas + H / 2
    if retourne:
        u = W - u
    u, v = np.floor(u + 1e-6).astype(int), np.floor(v + 1e-6).astype(int)
    ok = (u >= 0) & (u < W) & (v >= 0) & (v < H)
    m = np.zeros(t.i.shape, bool)
    m[ok] = np.array([[c == "#" for c in l] for l in dessin])[v[ok], u[ok]]
    met(t, m, r, i)
    met(t, m & ~np.roll(m, -1, 0), r, i - 1)
    return m


def cylindre(o, partie, a, b, r, peintre, bout, sans=()):
    """Cylindre à huit pans de a à b (axe quelconque dans le plan du dos)."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    e = np.array([0, 0, 1.0])
    w = np.cross(d, e)
    P = [np.cos(np.radians(22.5 + 45 * i)) * e + np.sin(np.radians(22.5 + 45 * i)) * w for i in range(8)]
    A, B = [a + p * r / np.cos(np.radians(22.5)) for p in P], [b + p * r / np.cos(np.radians(22.5)) for p in P]
    for i in range(8):
        if i in sans:
            continue
        j = (i + 1) % 8

        def f(t):
            t.k = 1 - (t.v + 0.5) / t.h
            peintre(t)
        q = [B[i], A[i], A[j], B[j]]
        n = np.cross(q[2] - q[0], q[3] - q[1])
        facette(o, partie, q if n @ (P[i] + P[j]) > 0 else [B[j], A[j], A[i], B[i]], f)
    for E, s in ((A, -d), (B, d)):
        for q in ([E[0], E[1], E[2], E[3]], [E[3], E[4], E[7], E[0]], [E[4], E[5], E[6], E[7]]):
            n = np.cross(q[2] - q[0], q[3] - q[1])
            facette(o, partie, q if n @ s > 0 else q[::-1], bout)


def genou_a(o, z0, z1, y0, y1, x0, x1, peintre, flanc):
    """Plaque bombée à quatre pans devant la jambe."""
    a = len(o.f)
    E0 = [(x1, y1, z0), (x1, y0, z0), (x0, y0, z0), (x0, y1, z0)]
    E1 = [(x1 - 0.4, y1 - 0.4, z1), (x1 - 0.4, y0 + 0.4, z1), (x0 + 0.4, y0 + 0.4, z1), (x0 + 0.4, y1 - 0.4, z1)]
    facette(o, "right_leg", E1, peintre)
    for i in range(4):
        j = (i + 1) % 4
        facette(o, "right_leg", [E0[i], E0[j], E1[j], E1[i]], lambda t, i=i: t.aplat(flanc, i={3: 1, 0: 0, 2: 0, 1: -1}[i]))
    o.double(a)
