"""Ce que les voyageurs ont laissé : valises, papiers, draps, caisses, planches aux fenêtres. Aucune n'arrête un joueur, sauf les
caisses du fourgon (mêmes places que les collisions de voitures.json)."""
import numpy as np
from atelier import *
import matieres as M
from caisse import *

CUIRS = {'brun': M.col(150, 92, 52), 'vert': M.col(92, 108, 76), 'bordeaux': M.col(140, 48, 44), 'sable': M.col(206, 168, 114), 'noir': M.col(84, 74, 70)}


def pose(m, x, y, z, lacet=0, tangage=0, roulis=0):
    a, b, c = np.radians([-lacet, roulis, tangage])
    Ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    Rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    T = np.eye(4); T[:3, :3] = Ry @ Rx @ Rz; T[:3, 3] = x, y, z; m.pousser(T)


def paves(m, lx, ly, lz, faces, sans='', y0=0.0):
    """Pavé centré en x et z ; faces : dict côté -> îlot (d : dessus, f : devant/derrière, c : bouts)."""
    a, b = lx / 2, lz / 2; y1 = y0 + ly
    def q(P, il):
        st = [[0, il.haut], [il.larg, il.haut], [il.larg, 0], [0, 0]]; m.quad(P, il=il, st=st)
    if 'Z' not in sans: q([(-a, y0, b), (a, y0, b), (a, y1, b), (-a, y1, b)], faces['f'])
    if 'z' not in sans: q([(a, y0, -b), (-a, y0, -b), (-a, y1, -b), (a, y1, -b)], faces['f'])
    if 'X' not in sans: q([(a, y0, b), (a, y0, -b), (a, y1, -b), (a, y1, b)], faces['c'])
    if 'x' not in sans: q([(-a, y0, -b), (-a, y0, b), (-a, y1, b), (-a, y1, -b)], faces['c'])
    if 'Y' not in sans: q([(-a, y1, b), (a, y1, b), (a, y1, -b), (-a, y1, -b)], faces['d'])


def valise(m, at, x, y, z, coul='brun', lacet=0, t=(0.62, 0.20, 0.42), debout=False, poignee=True):
    il = {k: at.ilot(*d, M.valise, cle='valise_%s_%s' % (coul, k), instance=True, dens=72, teinte=CUIRS[coul], tranche=k == 'f')
          for k, d in (('d', (0.62, 0.42)), ('f', (0.62, 0.20)), ('c', (0.42, 0.20)))}
    lx, ly, lz = t
    if debout:
        pose(m, x, y, z, lacet); m.pousser(np.array([[1, 0, 0, 0], [0, 0, -1, lz / 2], [0, 1, 0, -ly / 2], [0, 0, 0, 1.0]]))
    else: pose(m, x, y, z, lacet); m.pousser(np.eye(4))
    paves(m, lx, ly, lz, il, sans='')
    if poignee: m.tube([(-0.07, ly * 0.5, lz / 2), (-0.06, ly * 0.5, lz / 2 + 0.045), (0.06, ly * 0.5, lz / 2 + 0.045), (0.07, ly * 0.5, lz / 2)], 0.011, 'noir_i', 4)
    m.oter(); m.oter()


def valise_ouverte(m, at, x, y, z, coul='sable', lacet=0):
    il = {k: at.ilot(*d, M.valise, cle='valise_%s_%s' % (coul, k), instance=True, dens=72, teinte=CUIRS[coul], tranche=k == 'f')
          for k, d in (('d', (0.62, 0.42)), ('f', (0.62, 0.20)), ('c', (0.42, 0.20)))}
    lin = at.ilot(0.6, 0.4, M.drap, cle='linge', instance=True, dens=72); lin2 = at.ilot(0.6, 0.4, M.drap, cle='linge_b', instance=True, dens=72, teinte=M.col(94, 110, 124))
    pose(m, x, y, z, lacet)
    paves(m, 0.62, 0.11, 0.42, il, sans='Y')
    m.quad([(-0.29, 0.085, 0.19), (0.29, 0.10, 0.19), (0.29, 0.085, -0.19), (-0.29, 0.12, -0.19)], il=lin, st=[(0, .4), (.6, .4), (.6, 0), (0, 0)])
    m.quad([(-0.10, 0.125, 0.16), (0.24, 0.12, 0.20), (0.27, 0.135, -0.06), (-0.06, 0.15, -0.10)], il=lin2, st=[(0, .4), (.6, .4), (.6, 0), (0, 0)])
    m.quad([(-0.31, 0.10, -0.21), (0.31, 0.10, -0.21), (0.31, 0.46, -0.34), (-0.31, 0.46, -0.34)], il=lin, st=[(0, .4), (.6, .4), (.6, 0), (0, 0)])
    m.quad([(0.31, 0.10, -0.225), (-0.31, 0.10, -0.225), (-0.31, 0.46, -0.355), (0.31, 0.46, -0.355)], il=il['d'], st=[(0, .42), (.62, .42), (.62, 0), (0, 0)])
    m.quad([(0.16, 0.10, 0.215), (0.42, 0.012, 0.36), (0.52, 0.012, 0.10), (0.24, 0.115, 0.0)], il=lin2, st=[(0, .4), (.6, .4), (.6, 0), (0, 0)], dos=True)
    m.oter()


def papiers(m, at, x, z, n=9, etendue=0.5, y=PLANCHER, graine=0):
    r = np.random.default_rng(graine)
    il = at.ilot(0.21, 0.29, M.papier, cle='papier', instance=True, dens=110)
    for i in range(n):
        a, d = r.uniform(0, 6.28), etendue * np.sqrt(r.random())
        pose(m, x + d * np.cos(a), y + 0.004 + 0.0022 * i, z + d * np.sin(a) * 0.7, r.uniform(0, 360), r.uniform(-1.5, 1.5), r.uniform(-1, 1))
        m.quad([(-.105, 0, .145), (.105, 0, .145), (.105, 0, -.145), (-.105, 0, -.145)], il=il, st=[(0, .29), (.21, .29), (.21, 0), (0, 0)], ombre=False)
        m.oter()


def planches(m, f, c, n=3, graine=0):
    """Fenêtre condamnée de l'intérieur."""
    r = np.random.default_rng(graine + 50)
    for i in range(n):
        y = FY0 + 0.24 + (FY1 - FY0 - 0.42) * i / (n - 1); pose(m, f, y, 2.03 * c, 0, r.uniform(-9, 9))
        m.boite(-0.86, -0.085, -0.016, 0.86, 0.085, 0.016, 'planche'); m.oter()


def couverture(m, at, x, c, s, teinte=None, sang=False, cle='couverture'):
    """Couverture jetée sur une assise (x : dossier, s : côté)."""
    il = at.ilot(0.9, 0.9, M.drap, cle=cle, instance=True, dens=64, **({} if teinte is None else dict(teinte=teinte)), sang=sang)
    P = PLANCHER; pr = [(0.12, 0.70), (0.155, 0.50), (0.22, 0.465), (0.42, 0.49), (0.50, 0.42), (0.505, 0.20)]
    z0, z1 = 1.26, 1.98
    for i in range(len(pr) - 1):
        a, b = pr[i], pr[i + 1]
        for j in range(2):
            za, zb = (z0 + (z1 - z0) * j / 2) * c, (z0 + (z1 - z0) * (j + 1) / 2) * c; k = 0.012 if j else 0
            q = [(x + s * a[0], P + a[1] + 0.012, za), (x + s * b[0], P + b[1] + 0.012 + k, za), (x + s * b[0], P + b[1] + 0.012 - k, zb), (x + s * a[0], P + a[1] + 0.012 + k, zb)]
            t0, t1 = 0.9 * i / 5, 0.9 * (i + 1) / 5
            st = [(0.45 * j, t0), (0.45 * j, t1), (0.45 * j + 0.45, t1), (0.45 * j + 0.45, t0)]
            if (s > 0) == (c > 0): q, st = q[::-1], st[::-1]
            m.quad(q, il=il, st=st, dos=True)


def caisse_b(m, at, x0, z0, x1, z1, y0, y1, mot='FRAGILE', carton=False, joues=True):
    """Caisse ou carton qui remplit la boîte donnée."""
    mat, cle = (M.carton, 'carton_') if carton else (M.caisse_bois, 'caisse_')
    a = at.ilot(1, 1, mat, cle=cle + mot, instance=True, dens=72, mot=mot); b = at.ilot(1, 1, mat, cle=cle + 'nue', instance=True, dens=72, clair=True)
    pose(m, (x0 + x1) / 2, y0, (z0 + z1) / 2)
    paves(m, x1 - x0, y1 - y0, z1 - z0, dict(f=a, c=b, d=b)); m.oter()


def lanterne(m, x, y, z, allumee=True):
    m.groupe('interieur', INTERIEUR)
    m.tour((x, y, z), (0, 1, 0), [(0.0, 0.0), (0.085, 0.0), (0.085, 0.045), (0.05, 0.06)], 'noir_i', 8)
    m.tour((x, y, z), (0, 1, 0), [(0.052, 0.20), (0.06, 0.21), (0.03, 0.255), (0.02, 0.27), (0, 0.27)], 'noir_i', 8)
    for a in range(3):
        q = a * 2.094; m.tube([(x + 0.062 * np.cos(q), y + 0.05, z + 0.062 * np.sin(q)), (x + 0.062 * np.cos(q), y + 0.21, z + 0.062 * np.sin(q))], 0.005, 'noir_i', 3)
    m.groupe('lampes', LUMIERE)
    m.tour((x, y, z), (0, 1, 0), [(0.035, 0.06), (0.05, 0.10), (0.045, 0.16), (0.03, 0.20)], 'flamme', 7)
    m.groupe('interieur', INTERIEUR)
