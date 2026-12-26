"""La locomotive diesel (20 blocs, deux cabines) : seule la caisse compte pour les balles (pleine), l'intérieur se devine aux glaces."""
import numpy as np
from atelier import *
import matieres as M, caisse as C, eclairage as E, interieur as I, nez as N, voitures as V, motrice as T
from caisse import *

NEZ, XA, L2 = 9.92, 8.82, 10.1
GRILLES = (-5.4, -3.6, -1.8, 1.8, 3.6, 5.4)


def construire():
    at = Atelier('loco', 1024, 1024, 56, finesse=0.73); T.nuances(at)
    m = Modele(at, 'loco'); m.groupe('caisse'); f = N.forme(NEZ)
    por, gl, ys, H = (7.35, 8.10), (8.42, 0.24), (Y0, YG), YG - Y0; portes = (por, (-por[1], -por[0]))
    for c in (1, -1):
        z = VW * c
        for i, x in enumerate((-5.4, -3.6, -1.8, 0.0, 1.8, 3.6, 5.4)):
            ro = tuple(r - x for r in (-6.4, -4.5, 4.5, 6.4) if abs(r - x) < 2.0); cle = 'flanc_l_%s' % ('0' if x == 0 else ('r' if x > 0 else 'l') if ro else 'a')
            il = at.ilot(1.8, H, M.flanc_loco, cle=cle, dens=112, cx=x, roues=ro, grille=x != 0); C.grille_pan(m, il, c, z, x - 0.9, x + 0.9, ys, [], lambda a, b: (a - x + 0.9, YG - b)); il.fini = True
        for s in (1, -1):
            il = at.ilot(3.4, H, M.flanc_bout, cle='flanc_l_nez', dens=104, x0=6.3, porte=(por[0] - 6.3, por[1] - 6.3), fen=[(gl[0] - gl[1] - 6.3, gl[0] + gl[1] - 6.3, FY0, FY1)], coutures=(0.0, 0.75), roues=(0.1, 2.0))
            tr = [tuple(sorted((por[0] * s, por[1] * s))) + (PLANCHER, PORTE_H), tuple(sorted(((gl[0] - gl[1]) * s, (gl[0] + gl[1]) * s))) + (FY0, FY1)]
            C.grille_pan(m, il, c, z, min(6.3 * s, XA * s), max(6.3 * s, XA * s), ys, tr, lambda a, b: (abs(a) - 6.3, YG - b)); il.fini = True
            C.porte_dehors(m, *sorted((por[0] * s, por[1] * s)), c); C.baie_dehors(m, gl[0] * s, gl[1], c)
        m.profil([(-XA, YG - 0.045, 2.15 * c), (-XA, YG - 0.045, 2.20 * c), (-XA, YG + 0.03, 2.205 * c), (-XA, YG + 0.03, 2.14 * c)], (1, 0, 0), 2 * XA, sw='alu_b', coupes=3, inverse=c > 0)
        m.quad([(-XA, Y0, 2.02 * c), (XA, Y0, 2.02 * c), (XA, Y0, VW * c), (-XA, Y0, VW * c)][::c], sw='noir')
        C.enseigne(m, at, c, [('HERALI TRAIN', 0.0, 1.50, 0.34, 3.2, 0.44)])
        for x in (-5.6, 5.6): C.decal(m, at, 'loco', 0.80, 0.26, x, 1.50, c, [('HT 67', 0.40, 0.13, 0.18, 'etroit', 0.08)], M.FILET, False)
    C.toiture(m, at, XA, -XA, aerateurs=(-6.9, 6.9))
    for s in (1, -1):
        N.cotes(m, at, f, XA, s, 'flanc_l_nez', 6.3, (at.cles['toit_0'], 8.3)); N.face(m, at, NEZ, s, 'face_l'); at.cles['face_l'].fini = True; N.equiper(m, f, NEZ, s, 'lampes')
    ig = at.ilot(1.35, 1.10, M.persienne, cle='persienne', instance=True, dens=112, cadre=M.CREME * 0.9); ip = at.ilot(0.75, PORTE_H - PLANCHER, M.porte_loco, cle='porte_loco', instance=True, dens=104)
    ih = at.ilot(1.35, 0.42, M.persienne, cle='persienne_h', instance=True, dens=104)
    for c in (1, -1):
        for x in GRILLES:
            for (y0, y1, il) in ((2.12, 3.22, ig), (3.56, 3.98, ih)):
                q = [(x - 0.675, y0), (x + 0.675, y0), (x + 0.675, y1), (x - 0.675, y1)]
                q = q if c > 0 else q[::-1]
                m.quad([(a, b, 2.185 * c) for a, b in q], il=il, st=[(a - x + 0.675, y1 - b) for a, b in q])
                m.boite(x - 0.675, y0, min(2.15 * c, 2.185 * c), x + 0.675, y1, max(2.15 * c, 2.185 * c), 'creme' if y0 < 3 else 'bordeaux', sans='zZ')
        for a, b in portes:                                                      # portes de cabine, en retrait, avec leur glace
            q = [(a, PLANCHER), (b, PLANCHER), (b, PORTE_H), (a, PORTE_H)]; q = q if c > 0 else q[::-1]
            m.quad([(x, y, 2.10 * c) for x, y in q], il=ip, st=[(x - a, PORTE_H - y) for x, y in q])
            xh = b - 0.10 if a > 0 else a + 0.10
            m.tube([(xh, 1.9, 2.10 * c), (xh, 1.92, 2.15 * c), (xh, 2.22, 2.15 * c), (xh, 2.24, 2.10 * c)], 0.013, 'chrome', 5)
            for y in (0.36, 0.70): m.boite(a + 0.04, y, min(1.94 * c, 2.24 * c), b - 0.04, y + 0.035, max(1.94 * c, 2.24 * c), 'noir')
            for x in (a + 0.04, b - 0.08): m.boite(x, 0.36, min(1.98 * c, 2.02 * c), x + 0.04, 0.95, max(1.98 * c, 2.02 * c), 'noir_b')
        m.tube([(-6.4, 1.30, 2.15 * c), (-6.4, 1.30, 2.22 * c), (6.4, 1.30, 2.22 * c), (6.4, 1.30, 2.15 * c)], 0.016, 'chrome', 5)
        for x in np.arange(-4.8, 4.9, 1.6): m.boite(x - 0.012, 1.29, min(2.15 * c, 2.22 * c), x + 0.012, 1.31, max(2.15 * c, 2.22 * c), 'noir_b')
        q = [(-0.42, 2.20), (0.42, 2.20), (0.42, 3.20), (-0.42, 3.20)]            # hublot central
        anneau(m, 0, 2.72, 0.36, 0.36, 2.172 * c, 0.355, 0.06, 'alu', c, prof=2.10 * c)
        m.disque_pts([(0.37 * np.cos(a), 2.72 + 0.37 * np.sin(a), 2.153 * c) for a in np.arange(12) * np.pi / 6][::c], 'caoutchouc', ombre=False)
    # dessous : longerons, réservoir de gazole, coffres
    m.quad([(-9.0, 0.93, -2.1), (9.0, 0.93, -2.1), (9.0, 0.93, 2.1), (-9.0, 0.93, 2.1)], sw='noir')
    ic = at.ilot(1.6, 0.46, M.coffre, cle='coffre')
    for c in (1, -1):
        m.boite(-8.9, 0.60, min(1.02 * c, 1.12 * c), 8.9, 0.93, max(1.02 * c, 1.12 * c), 'noir_b', sans='xXY')
        q = [(-3.0, 0.42), (3.0, 0.42), (3.0, 0.92), (-3.0, 0.92)]; q = q if c > 0 else q[::-1]
        for i in range(3):
            a, b = -3.0 + 2 * i, -1.0 + 2 * i; k = [(a, 0.36), (b, 0.36), (b, 0.90), (a, 0.90)]; k = k if c > 0 else k[::-1]
            m.quad([(x, y, 1.98 * c) for x, y in k], il=ic, st=[((x - a) / 2 * 1.6, (0.90 - y) / 0.54 * 0.46) for x, y in k])
        m.tour((-3.3, 0.55, 1.72 * c), (-1, 0, 0), [(0.0, -0.02), (0.17, 0), (0.17, 0.62), (0.0, 0.66)][::-1], 'gris', 9) if False else None
    m.boite(-3.0, 0.36, -1.98, 3.0, 0.92, 1.98, 'noir', sans='zZY')
    # toit : échappements, ventilateurs, coffre de refroidissement, antennes
    for x, z in ((-0.9, 0.42), (0.2, 0.42)):
        m.tour((x, 4.94, z), (0, 1, 0), [(0.17, 0), (0.16, 0.16), (0.12, 0.17), (0.11, 0.02), (0, 0.02)], 'noir', 10)
    for x in (-3.4, 3.4):
        m.tour((x, 4.96, 0), (0, 1, 0), [(0.66, 0), (0.66, 0.10), (0.60, 0.13), (0.58, 0.05)], 'gris', 16)
        iv = at.ilot(1.2, 1.2, M.ventilateur, cle='ventilo', instance=True, dens=72); k = [(x + 0.59 * np.cos(a), 5.02, 0.59 * np.sin(a)) for a in -np.arange(12) * np.pi / 6]
        m.disque_pts(k, None, il=iv, st=[(p[0] - x + 0.6, p[2] + 0.6) for p in k])
    m.boite(-2.2, 4.88, -0.62, -1.5, 5.10, 0.0, 'gris', sans='y'); m.boite(1.3, 4.88, -0.7, 2.3, 5.06, 0.7, 'gris', sans='y')
    for x in (-7.2, 7.2): m.tube([(x, 4.98, 0.55), (x, 5.95, 0.55)], 0.012, 'noir_b', 4)
    # cabines
    m.groupe('verre', VERRE)
    for s in (1, -1):
        N.glaces(m, at, f, s, (0, 0), dens=88)
        for c in (1, -1):
            iv = at.ilot(1.65, 1.34, M.verre, 'sans', cle='pare_brise_0'); q = [(8.42 * s - 0.24, FY0), (8.42 * s + 0.24, FY0), (8.42 * s + 0.24, FY1), (8.42 * s - 0.24, FY1)]
            m.quad([(x, y, 2.12 * c) for x, y in q], il=iv, st=[(x - 8.42 * s + 0.24, FY1 - y) for x, y in q])
    m.groupe('interieur', INTERIEUR)
    for s in (1, -1):
        A = np.diag([s, 1, s, 1.0]); m.pousser(A)                                 # demi-tour pour la cabine arrière
        P = PLANCHER; fi = lambda z, y: f(z, y) - 0.07; xr = 7.30
        m.quad([(xr, P, 2.07), (9.8, P, 2.07), (9.8, P, -2.07), (xr, P, -2.07)], sw='noir_i')
        m.quad([(xr, P, 2.07), (xr, P, -2.07), (xr, 4.45, -2.07), (xr, 4.45, 2.07)], sw='cab_haut')
        m.quad([(9.6, 4.45, 2.0), (xr, 4.45, 2.0), (xr, 4.45, -2.0), (9.6, 4.45, -2.0)][::-1], sw='cab_haut')
        for c in (1, -1):
            for a, b, y, w in ((xr, 8.18, P, 4.45), (8.18, 8.66, P, FY0), (8.18, 8.66, FY1, 4.45), (8.66, 8.95, P, 4.45), (8.95, 9.45, P, 2.46)):
                q = [(a, y), (b, y), (b, w), (a, w)]; q = q[::-1] if c > 0 else q; m.quad([(p[0], p[1], 2.07 * c) for p in q], sw='cab_bas' if y < 2 else 'cab_haut')
            zs = [0.0, N.ZG0, 0.9, N.ZG1, 2.07]
            for a, b in zip(zs[:-1], zs[1:]):
                for y, w in ((P, 2.46), (2.46, 3.80), (3.80, 4.45)):
                    if y == 2.46 and N.ZG0 - 1e-6 < a and b < N.ZG1 + 1e-6: continue
                    k = [(fi(a, y), y, a * c), (fi(b, y), y, b * c), (fi(b, w), w, b * c), (fi(a, w), w, a * c)]; m.quad(k if c > 0 else k[::-1], sw='cab_bas' if y < 2 else 'cab_haut')
        ipu = at.ilot(3.8, 0.76, M.pupitre, 'dedans', cle='pupitre', dens=72)
        m.quad([(8.86, 1.985, -1.9), (8.86, 1.985, 1.9), (9.45, 2.36, 1.8), (9.45, 2.36, -1.8)], il=ipu, st=[(0, .76), (3.8, .76), (3.8, 0), (0, 0)])
        m.quad([(8.86, P, -1.9), (8.86, P, 1.9), (8.86, 1.985, 1.9), (8.86, 1.985, -1.9)], sw='vert_cab')
        for z in (-0.85, 0.85):
            m.boite(8.02, P + 0.45, z - 0.27, 8.50, P + 0.55, z + 0.27, 'cuir'); m.boite(7.94, P + 0.50, z - 0.26, 8.06, P + 1.35, z + 0.26, 'cuir'); m.boite(8.20, P, z - 0.06, 8.32, P + 0.45, z + 0.06, 'noir_i', sans='yY')
        m.oter()
    m.groupe('lampes', LUMIERE)
    for s in (1, -1): m.boite(8.1 * s - 0.25, 4.40, -0.10, 8.1 * s + 0.25, 4.445, 0.10, 'opale')
    N.faisceaux(m, at, f)
    V.eclairer(m, [(8.2 * s, 4.25, 0, 0.15, 5.0, 1.1, 0.95, 0.70) for s in (1, -1)], expo=1.1)
    return at, m
