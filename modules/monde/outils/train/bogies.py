"""Bogies et essieux (image bogie.png). Essieu : roues de 0,46 de rayon sur les rails (à 1,0 de l'axe), comme avant."""
import numpy as np
from atelier import *
import matieres as M, eclairage as E

R = 0.46


def nuances(at):
    n = at.nuance
    n('fonte', M.metal(M.col(74, 72, 69), 'Metal024', 0.8, 0.74), 128, 128)
    n('fonte_b', M.metal(M.col(82, 79, 75), 'Metal024', 0.8, 0.76), 192, 24, bande='bords')
    n('poli', M.lisse_metal(M.col(206, 204, 198), 0.25), 96, 24, bande='travers')
    n('roue', M.metal(M.col(98, 90, 82), 'Metal024', 0.8, 0.74), 128, 96)
    n('huile', M.metal(M.col(46, 43, 40), 'Metal024', 0.6, 0.9), 96, 96)
    n('jaune', M.metal(M.col(206, 164, 52), 'Metal009', 0.4, 0.70), 48, 48)
    n('ressort', M.ressort, 48, 96)


def essieu(at):
    m = Modele(at, 'essieu'); m.groupe('roues', genre='roue')
    for c in (1, -1):
        o = lambda h: (0, 0, h * c)
        prof = [(0.0, 1.21), (0.095, 1.21), (0.105, 1.10), (0.135, 1.075), (0.36, 1.035), (0.385, 1.075), (R - 0.012, 1.08)]
        m.tour((0, 0, 0), (0, 0, c), prof[1:][::-1], 'roue', 16)
        m.tour((0, 0, 0), (0, 0, c), [(R, 0.955), (R - 0.012, 1.08)], 'poli', 16)
        m.tour((0, 0, 0), (0, 0, c), [(0.485, 0.905), (0.495, 0.935), (R, 0.955)], 'roue', 16)
        k = [(0.485 * np.cos(a), 0.485 * np.sin(a), 0.905 * c) for a in np.arange(16) * np.pi / 8]
        m.disque_pts(k if c < 0 else k[::-1], 'roue')
        k = [(0.095 * np.cos(a), 0.095 * np.sin(a), 1.21 * c) for a in np.arange(8) * np.pi / 4]
        m.disque_pts(k if c > 0 else k[::-1], 'huile')
        for i in range(3):                                                       # trous de la toile : lisent la rotation
            a = i * 2.0944
            k = [(0.245 * np.cos(a) + 0.055 * np.cos(b), 0.245 * np.sin(a) + 0.055 * np.sin(b), 1.0615 * c) for b in np.arange(6) * np.pi / 3]
            m.disque_pts(k if c > 0 else k[::-1], 'huile', ton=(0.55, 0.55, 0.55), ombre=False, lum=(1, 1, 1))
    m.tour((0, 0, 0), (0, 0, 1), [(0.075, -0.905), (0.075, 0.905)], 'huile', 7)
    return m


def cadre(at, nom, xs, demi):
    """Châssis de bogie : longerons en col de cygne, boîtes d'essieu, ressorts, traverse, sabots, amortisseurs."""
    m = Modele(at, nom); m.groupe('cadre')
    for c in (1, -1):
        z0, z1 = 1.24 * c, 1.36 * c
        pts = [(-demi, 0.60), (-demi, 0.78)]
        for x in xs: pts += [(x - 0.30, 0.84), (x + 0.30, 0.84)]
        bas = []
        for x in xs: bas += [(x - 0.34, 0.60), (x - 0.24, 0.66), (x + 0.24, 0.66), (x + 0.34, 0.60)]
        haut = [(-demi, 0.80), *[(x + d, 0.86) for x in xs for d in (-0.34, 0.34)], (demi, 0.80)]
        bas = [(-demi, 0.66), *bas, (demi, 0.66)]
        hx, hy = [p[0] for p in haut], [p[1] for p in haut]
        # creux du longeron entre deux essieux
        for a, b in zip(bas[:-1], bas[1:]):
            if b[0] - a[0] < 1e-6: continue
            ya, yb = np.interp(a[0], hx, hy), np.interp(b[0], hx, hy)
            q = [(a[0], a[1], z1), (b[0], b[1], z1), (b[0], yb, z1), (a[0], ya, z1)]
            m.quad(q if c > 0 else q[::-1], sw='fonte')
            q = [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], yb, z0), (a[0], ya, z0)]
            m.quad(q if c < 0 else q[::-1], sw='fonte')
            q = [(a[0], ya, z1 + 0.03 * c), (b[0], yb, z1 + 0.03 * c), (b[0], yb, z0 - 0.03 * c), (a[0], ya, z0 - 0.03 * c)]; m.quad(q if c > 0 else q[::-1], sw='fonte_b')
            q = [(a[0], a[1], z0 - 0.03 * c), (b[0], b[1], z0 - 0.03 * c), (b[0], b[1], z1 + 0.03 * c), (a[0], a[1], z1 + 0.03 * c)]; m.quad(q if c > 0 else q[::-1], sw='fonte_b')
        for x in (-demi, demi):
            q = [(x, 0.66, z0), (x, 0.66, z1), (x, 0.80, z1), (x, 0.80, z0)]; m.quad(q if (x < 0) == (c > 0) else q[::-1], sw='fonte')
        for x in xs:                                                             # boîte d'essieu, couvercle boulonné, ressorts
            m.boite(x - 0.13, 0.33, min(z0, z1), x + 0.13, 0.62, max(z0, z1), 'fonte')
            m.tour((x, R, z1), (0, 0, c), [(0.115, 0), (0.110, 0.035), (0.075, 0.05), (0.0, 0.055)], 'fonte', 10)
            for a in range(4): m.boite(x + 0.085 * np.cos(a * 1.571 + 0.785) - 0.012, R + 0.085 * np.sin(a * 1.571 + 0.785) - 0.012, min(z1 + 0.036 * c, z1 + 0.052 * c), x + 0.085 * np.cos(a * 1.571 + 0.785) + 0.012, R + 0.085 * np.sin(a * 1.571 + 0.785) + 0.012, max(z1 + 0.036 * c, z1 + 0.052 * c), 'poli', sans='z' if c > 0 else 'Z')
            m.boite(x - 0.33, 0.34, min(z0 + 0.02 * c, z1 - 0.02 * c), x + 0.33, 0.385, max(z0 + 0.02 * c, z1 - 0.02 * c), 'fonte_b')
            for d in (-0.225, 0.225): m.tour((x + d, 0.385, (z0 + z1) / 2), (0, 1, 0), [(0.062, 0), (0.062, 0.275)], 'ressort', 7, uvr=True)
            for d in (-0.52, 0.52):                                              # sabots et leur bielle
                m.boite(x + d - 0.035, 0.33, min(0.93 * c, 1.07 * c), x + d + 0.035, 0.58, max(0.93 * c, 1.07 * c), 'huile')
                m.boite(x + d - 0.018, 0.55, min(0.98 * c, 1.02 * c), x + d + 0.018, 0.88, max(0.98 * c, 1.02 * c), 'fonte_b', sans='yY')
        for i in range(len(xs) - 1):                                             # suspension centrale : deux gros ressorts, amortisseur
            xm = (xs[i] + xs[i + 1]) / 2; e = 0.19 if len(xs) == 2 else 0.0
            for d in ((-e, e) if e else (0,)): m.tour((xm + d, 0.52, 1.30 * c), (0, 1, 0), [(0.095, 0), (0.095, 0.37)], 'ressort', 9, uvr=True)
            m.boite(xm - 0.36, 0.44, min(1.20 * c, 1.40 * c), xm + 0.36, 0.52, max(1.20 * c, 1.40 * c), 'fonte')
            if e:
                m.tube([(xm - 0.40, 0.46, 1.39 * c), (xm - 0.44, 0.88, 1.39 * c)], 0.026, 'huile', 6); m.tube([(xm - 0.405, 0.50, 1.39 * c), (xm - 0.425, 0.70, 1.39 * c)], 0.036, 'jaune', 6)
    for i in range(len(xs) - 1):
        xm = (xs[i] + xs[i + 1]) / 2
        m.boite(xm - 0.20, 0.50, -1.24, xm + 0.20, 0.74, 1.24, 'fonte', sans='zZ'); m.tour((xm, 0.74, 0), (0, 1, 0), [(0.30, 0), (0.26, 0.10), (0.26, 0.17)], 'huile', 9)
    for x in (-demi + 0.05, demi - 0.05): m.boite(x - 0.05, 0.66, -1.24, x + 0.05, 0.76, 1.24, 'fonte_b', sans='zZ')
    for x in xs: m.tube([(x + 0.56, 0.42, -1.0), (x + 0.56, 0.42, 1.0)], 0.022, 'fonte', 5)
    return m


def construire():
    at = Atelier('bogie', 512, 512, 96); nuances(at)
    ms = {'essieu': essieu(at), 'bogie_voiture': cadre(at, 'bogie_voiture', (-1.25, 1.25), 1.98), 'bogie_loco': cadre(at, 'bogie_loco', (-1.9, 0.0, 1.9), 2.62)}
    for m in ms.values():
        sc = Scene(m.ombres())
        m.ecl.update(dehors=E.dehors(sc, portee=1.2, mini=0.18), roue=E.dehors(sc, portee=0.5, sol=-9, mini=0.35, bas=0.8)); m.ecl_vide.update(m.ecl)
    return at, ms
