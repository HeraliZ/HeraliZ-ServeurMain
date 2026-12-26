"""Avant arrondi commun à la motrice et à la locomotive : surface courbe, pare-brise à deux glaces, phares, tampons, chasse-pierres."""
import numpy as np
from atelier import *
import matieres as M
from caisse import *

ZG0, ZG1, YG0, YG1 = 0.07, 1.72, 2.46, 3.80                                      # glaces du pare-brise


def forme(nez):
    """x de l'avant en (z, y) : bombé en travers, pare-brise incliné."""
    def f(z, y):
        a = min(1.0, abs(z) / 2.15)
        return nez - 0.10 * a ** 2 - 0.46 * a ** 7 - 0.24 * max(0.0, y - YG0) ** 1.05 - 0.05 * max(0.0, 1.05 - y)
    return f


def face(m, at, nez, s=1, cle='face', at_glace=None, interieur=True):
    """L'avant : la livrée est peinte à plat (vue de face) ; s : sens (+1 vers l'avant)."""
    f = forme(nez); il = at.ilot(4.3, 4.3, M.face_avant, cle=cle, dens=104)
    st = lambda z, y: (z * s + 2.15, 5.02 - y)
    zs = [0.0, ZG0, 0.6, 1.2, ZG1, 1.93, 2.06, 2.15]; ys = [Y0, 1.12, 1.93, YG0, YG1]
    zt, yt = [p[0] for p in TOIT][::-1], [p[1] for p in TOIT][::-1]
    haut = lambda z: float(np.interp(abs(z), zt, yt))
    P = lambda z, y: (f(z, y) * s, y, z)
    e = 1e-3
    def nr(z, y):
        d = np.array([1.0, -(f(z, y + e) - f(z, y - e)) / (2 * e), -(f(z + e, y) - f(z - e, y)) / (2 * e)]); d[0] *= s
        return d / np.linalg.norm(d)
    def q(z0, z1, y0a, y0b, y1a, y1b):
        c = [(z0, y0a), (z1, y0b), (z1, y1b), (z0, y1a)]
        if s > 0: c = c[::-1]
        if z1 < z0: c = c[::-1]
        m.quad([P(*a) for a in c], il=il, st=[st(*a) for a in c], lisse=[nr(*a) for a in c], n=nr((z0 + z1) / 2, (y0a + y1a) / 2))
    for c in (1, -1):
        for i in range(len(zs) - 1):
            a, b = zs[i] * c, zs[i + 1] * c
            for j in range(len(ys) - 1):
                if ys[j] == YG0 and ZG0 - 1e-6 < zs[i] and zs[i + 1] < ZG1 + 1e-6: continue
                q(a, b, ys[j], ys[j], ys[j + 1], ys[j + 1])
            ya, yb = min(4.15, haut(a) - 0.03), min(4.15, haut(b) - 0.03)
            q(a, b, YG1, YG1, ya, yb); q(a, b, ya, yb, haut(a), haut(b))
    # cadres de glace : caoutchouc, essuie-glace
    for c in (1, -1):
        def arc(dx, dy, r, k):
            p = []
            for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
                for a in (0, 45, 90):
                    b = np.radians(a0 + a); p.append((((ZG0 + ZG1) / 2 + sx * (dx - r) + r * np.cos(b)) * c, (YG0 + YG1) / 2 + sy * (dy - r) + r * np.sin(b)))
            return p
        dz, dy = (ZG1 - ZG0) / 2, (YG1 - YG0) / 2
        pi, pe = arc(dz - 0.05, dy - 0.05, 0.12, 0), arc(dz + 0.02, dy + 0.02, 0.07, 0)
        for i in range(12):
            j = (i + 1) % 12
            av = lambda p, d: (f(*p) * s + d * s, p[1], p[0])
            k = [av(pi[i], 0.018), av(pe[i], 0.018), av(pe[j], 0.018), av(pi[j], 0.018)]
            m.quad(k if (s > 0) == (c < 0) else k[::-1], sw='caoutchouc')
            k = [av(pi[i], 0.018), av(pi[j], 0.018), av(pi[j], -0.05), av(pi[i], -0.05)]; m.quad(k if (s > 0) == (c < 0) else k[::-1], sw='caoutchouc')
        zb = 0.95 * c
        m.tube([(f(zb, 2.40) * s + 0.02 * s, 2.40, zb), (f(zb, 2.62) * s + 0.045 * s, 2.62, zb - 0.10 * c), (f(zb, 3.25) * s + 0.045 * s, 3.25, zb - 0.38 * c)], 0.008, 'caoutchouc', 4)
        m.tube([(f(zb, 2.75) * s + 0.035 * s, 2.72, zb + 0.02 * c), (f(zb, 3.55) * s + 0.035 * s, 3.56, zb - 0.62 * c)], 0.010, 'caoutchouc', 4)
    return f


def glaces(m, at, f, s=1, etats=(1, 0), dens=112):
    for c, e in zip((1, -1), etats):
        il = at.ilot(1.65, 1.34, M.verre, 'sans', cle='pare_brise_%d' % e, graine=1 + e, etat=e, dens=dens, essuie=(0.88, 1.40, 0.24, 1.17))
        for i in range(3):
            a, b = ZG0 + (ZG1 - ZG0) * i / 3, ZG0 + (ZG1 - ZG0) * (i + 1) / 3
            m.quad([(f(z, y) * s - 0.03 * s, y, z * c) for z, y in ((a, YG0), (b, YG0), (b, YG1), (a, YG1))], il=il, st=[(z - ZG0, YG1 - y) for z, y in ((a, YG0), (b, YG0), (b, YG1), (a, YG1))])


def equiper(m, f, nez, s=1, phares='phares_av', feux=True):
    """Phares, tampons, attelage, chasse-pierres, mains courantes, trompes."""
    g = m.g['nom']
    for z in (1.28, -1.28):
        x = f(z, 1.55) * s
        m.tour((x - 0.03 * s, 1.55, z), (s, 0, 0), [(0.205, 0.0), (0.205, 0.075), (0.165, 0.085), (0.150, 0.05)], 'chrome', 14)
        m.tour((f(z, 1.20) * s - 0.03 * s, 1.20, z * 1.18), (s, 0, 0), [(0.095, 0.0), (0.095, 0.055), (0.075, 0.06)], 'noir', 8)
    m.tour((f(0, 4.18) * s - 0.06 * s, 4.18, 0), (s, 0, 0), [(0.21, 0.0), (0.20, 0.12), (0.16, 0.13), (0.145, 0.09)], 'chrome', 14)
    x0 = (nez - 0.52) * s
    m.boite(min(x0, (nez - 0.02) * s), 0.76, -1.85, max(x0, (nez - 0.02) * s), 1.08, 1.85, 'noir')
    for z in (-1.14, 1.14):
        m.tour(((nez - 0.02) * s, 0.98, z), (s, 0, 0), [(0.14, 0), (0.14, 0.05), (0.09, 0.06), (0.09, 0.11), (0.24, 0.115), (0.24, 0.150), (0.0, 0.175)], 'acier', 12)
    m.boite(min((nez - 0.02) * s, (nez + 0.10) * s), 0.90, -0.10, max((nez - 0.02) * s, (nez + 0.10) * s), 1.08, 0.10, 'acier')
    for z in (-0.55, 0.5): m.tube([((nez - 0.02) * s, 0.86, z), ((nez + 0.09) * s, 0.80, z), ((nez + 0.10) * s, 0.56, z * 0.92)], 0.034, 'caoutchouc', 5)
    # chasse-pierres : étrave d'acier
    xs, y0, y1 = nez - 0.10, 0.17, 0.70
    p = [(-1.55, -0.42), (-0.55, -0.02), (0.55, -0.02), (1.55, -0.42)]
    for (za, da), (zb, db) in zip(p[:-1], p[1:]):
        k = [((xs + da) * s, y0, za), ((xs + db) * s, y0, zb), ((xs + db - 0.16) * s, y1, zb), ((xs + da - 0.16) * s, y1, za)]
        k = k[::-1] if s > 0 else k
        m.quad(k, sw='noir', dos=True)
        k = [((xs + da + 0.012) * s, y0 + 0.02, za), ((xs + db + 0.012) * s, y0 + 0.02, zb), ((xs + db + 0.008) * s, y0 + 0.07, zb), ((xs + da + 0.008) * s, y0 + 0.07, za)]
        m.quad(k[::-1] if s > 0 else k, sw='acier')
    for c in (1, -1):                                                            # mains courantes et marchepieds d'angle
        z = 1.86 * c
        m.tube([(f(z, 1.35) * s, 1.35, z), ((f(z, 1.4) + 0.05) * s, 1.40, z), ((f(z, 2.3) + 0.05) * s, 2.30, z), (f(z, 2.35) * s, 2.35, z)], 0.015, 'chrome', 5)
    for z, l in ((-0.34, 0.30), (0.34, 0.24)):                                   # trompes de toit
        x = (nez - 1.35) * s
        m.tour((x, 5.00, z), (s, 0, 0), [(0.03, 0.0), (0.03, l), (0.085, l + 0.10), (0.06, l + 0.09), (0.0, l)], 'chrome', 8)
        m.boite(min(x + 0.1 * s, x + 0.14 * s), 4.90, z - 0.02, max(x + 0.1 * s, x + 0.14 * s), 4.99, z + 0.02, 'noir')
    m.groupe(phares, LUMIERE)
    for z in (1.28, -1.28): m.tour((f(z, 1.55) * s + 0.01 * s, 1.55, z), (s, 0, 0), [(0.155, 0.0), (0.12, 0.028), (0.0, 0.045)], 'phare', 12)
    m.tour((f(0, 4.18) * s + 0.02 * s, 4.18, 0), (s, 0, 0), [(0.15, 0.0), (0.11, 0.025), (0.0, 0.04)], 'phare', 12)
    m.groupe(g)


def faisceaux(m, at, f, s=1, long=30.0):
    """Lumière des phares dans la nuit (additive) : deux plans croisés par phare, dégradé doux."""
    m.groupe('faisceau', FAISCEAU); il = at.ilot(1.0, 0.5, M.faisceau, 'sans', dens=128, cle='faisceau')
    for z in (1.28, -1.28):
        x0, x1 = (f(z, 1.55) + 0.05) * s, (f(z, 1.55) + long) * s
        for (ay, az) in ((1, 0), (0, 1), (0.7, 0.7), (0.7, -0.7)):
            a, b = 0.14, 3.0
            m.quad([(x0, 1.55 - a * ay, z - a * az), (x1, 1.05 - b * ay, z * 1.6 - b * az), (x1, 1.05 + b * ay, z * 1.6 + b * az), (x0, 1.55 + a * ay, z + a * az)], il=il, st=[(0, .5), (1, .5), (1, 0), (0, 0)], n=(0, 1, 0))


def cotes(m, at, f, xa, s=1, cle='flanc_nez', x0=7.0, toit=None):
    """Raccord des flancs et du toit jusqu'à l'avant (depuis x = xa) ; toit : (îlot, x de son bord)."""
    il = at.cles.get(cle); tz, tx = toit or (None, 0)
    for c in (1, -1):
        z = VW * c; ys = [Y0, 1.12, 1.93, YG0, YG1, YG] if il else []
        for y, w in zip(ys[:-1], ys[1:]):
            k = [(xa * s, y), (f(2.15, y) * s, y), (f(2.15, w) * s, w), (xa * s, w)]; q = k if (c > 0) == (s > 0) else k[::-1]
            m.quad([(a, b, z) for a, b in q], il=il, st=[(min(abs(a) - x0, il.larg), YG - b) for a, b in q])
        t = 0.0
        for (z0, y0), (z1, y1) in zip(TOIT[:-1], TOIT[1:]) if tz else ():
            d = np.hypot(z1 - z0, y1 - y0); k = [(xa * s, y0, z0 * c), (f(z0, y0) * s, y0, z0 * c), (f(z1, y1) * s, y1, z1 * c), (xa * s, y1, z1 * c)]
            st = [(min(max(abs(p[0]) - tx, 0), tz.larg), t + (0 if i < 2 else d)) for i, p in enumerate(k)]
            if (c > 0) != (s > 0): k, st = k[::-1], st[::-1]
            m.quad(k, il=tz, st=st); t += d
        if il: m.profil([(xa * s, YG - 0.045, 2.15 * c), (xa * s, YG - 0.045, 2.20 * c), (xa * s, YG + 0.03, 2.205 * c), (xa * s, YG + 0.03, 2.14 * c)], (s, 0, 0), f(2.15, YG) - xa, sw='alu_b', inverse=(c > 0) == (s > 0))
