"""La motrice de la cinématique : même caisse que les voitures, avant arrondi, salle dévastée, cabine et conducteur."""
import numpy as np
from atelier import *
import matieres as M, caisse as C, eclairage as E, interieur as I, affaires as A, nez as N, voitures as V
from caisse import *

NEZ, XA, CAB = 11.50, 10.40, 8.20
VIVANTES = (-6.0, 0.0, 4.0)                                                      # plafonniers encore allumés
MORTES = tuple(x for x in I.PLAFONNIERS if x not in VIVANTES and x < 7 and x > -7)
VITRES = {(1, 0): 1, (1, 3): 3, (-1, 1): 2, (-1, 4): 1, (-1, 6): 3, (1, 5): 2}


CADRANS = ((-1.33, 0.05, 0.158, 120, 'km/h', 0.62, (0.83, 1.0, M.col(190, 30, 26))), (-0.95, 0.09, 0.111, 10, 'bar', 0.48, (0.0, 0.3, M.col(190, 30, 26))), (-0.68, 0.09, 0.111, 10, 'bar', 0.10, (0.0, 0.3, M.col(190, 30, 26))),
           (-0.41, 0.09, 0.111, 1500, 'A', 0.80, (0.8, 1.0, M.col(220, 120, 30))), (0.30, 0.07, 0.123, 120, '°C', 0.92, (0.8, 1.0, M.col(190, 30, 26))), (0.60, 0.07, 0.123, 2000, 'tr/min', 0.74, None))


def nuances(at):
    V.nuances(at); n = at.nuance; D = 128
    n('phare', M.uni(M.col(255, 246, 222), 0.02), 24, 24)
    n('vert_cab', lambda X: M.email(X['s'], X['t'], M.VERT, 610), 160, 160, D)
    n('vert_cab_b', lambda X: M.email(X['s'], X['t'], M.VERT * 0.9, 611), 224, 24, D, bande='bords')
    n('cab_haut', lambda X: M.laque(X['s'], X['t'], 612), 128, 128, D)
    n('cab_bas', lambda X: M.email(X['s'], X['t'], M.col(112, 40, 30), 613), 128, 128, D)
    n('cadre_vert', M.cadre_alu, 128, 24, D)
    n('cuir', M.cuir, 160, 96, D)
    n('tasse', M.tasse, 64, 32, D)
    n('manette', M.uni(M.col(196, 28, 22), 0.12), 32, 32)
    for k, c in (('v_vert', (70, 235, 110)), ('v_rouge', (255, 58, 40)), ('v_ambre', (255, 176, 40)), ('v_eteint', (92, 40, 32))): n(k, M.uni(M.col(*c), 0.02), 12, 12)


def cabine(m, at, f):
    P = PLANCHER; m.groupe('interieur', INTERIEUR)
    fi = lambda z, y: f(z, y) - 0.07
    xr = CAB + 0.03
    # parois latérales, avec portes de service et petites glaces
    il = at.ilot(3.3, 4.20 - P, M.paroi_cabine, 'dedans', cle='cabine_cote', dens=104)
    for c in (1, -1):
        z = VWI * c
        def mur(a, b, y, w, tr=False):
            k = [(a, y), (b if not tr else fi(2.07, y), y), (b if not tr else fi(2.07, w), w), (a, w)]
            if c > 0: k = k[::-1]
            m.quad([(p[0], p[1], z) for p in k], il=il, st=[(p[0] - xr, 4.20 - p[1]) for p in k])
        for a, b, tb in ((xr, 8.68, 'plein'), (8.68, 9.45, 'porte'), (9.45, 9.68, 'plein'), (9.68, 10.24, 'glace'), (10.24, 10.40, 'plein')):
            for y, w in {'plein': ((P, FY0), (FY0, FY1), (FY1, 4.20)), 'porte': ((PORTE_H, 4.20),), 'glace': ((P, FY0), (FY1, 4.20))}[tb]: mur(a, b, y, w)
        for y, w in ((P, 2.46), (2.46, 3.80), (3.80, 4.20)): mur(10.40, 0, y, w, True)
        anneau(m, 9.96, (FY0 + FY1) / 2, 0.26, 0.63, z - 0.02 * c, 0.11, 0.05, 'cadre_vert', -c, prof=2.12 * c)
        m.boite(8.66, P, min(z - 0.02 * c, z), 8.68, PORTE_H, max(z - 0.02 * c, z), 'vert_cab_b'); m.boite(9.45, P, min(z - 0.02 * c, z), 9.47, PORTE_H, max(z - 0.02 * c, z), 'vert_cab_b')
    # avant : soubassement, montants, bandeau
    zs = [0.0, N.ZG0, 0.6, 1.2, N.ZG1, 1.93, 2.12]
    for c in (1, -1):
        for a, b in zip(zs[:-1], zs[1:]):
            for y, wa, wb in ((P, 2.46, 2.46), (2.46, 3.80, 3.80), (3.80, C._haut(a, PLAFOND) + 0.02, C._haut(b, PLAFOND) + 0.02)):
                if y == 2.46 and a > N.ZG0 - 1e-6 and b < N.ZG1 + 1e-6: continue
                k = [(fi(a, y), y, a * c), (fi(b, y), y, b * c), (fi(b, wb), wb, b * c), (fi(a, wa), wa, a * c)]
                m.quad(k if c > 0 else k[::-1], sw='cab_bas' if y < 2 else 'cab_haut')
        for a, b in zip(zs[1:4], zs[2:5]):                                      # appuis de glace
            k = [(fi(a, 2.46), 2.46, a * c), (fi(b, 2.46), 2.46, b * c), (f(b, 2.46) - 0.02, 2.46, b * c), (f(a, 2.46) - 0.02, 2.46, a * c)]; m.quad(k if c > 0 else k[::-1], sw='cab_haut')
        k = [(fi(N.ZG0, 2.46), 2.46, N.ZG0 * c), (f(N.ZG0, 2.46), 2.46, N.ZG0 * c), (f(N.ZG0, 3.8), 3.80, N.ZG0 * c), (fi(N.ZG0, 3.8), 3.80, N.ZG0 * c)]; m.quad(k if c < 0 else k[::-1], sw='cab_haut', dos=True)
        for (za, ya, zb, yb) in ((N.ZG1, 2.46, N.ZG1, 3.80), (N.ZG1, 3.80, 0.9, 3.80), (0.9, 3.80, N.ZG0, 3.80)):   # tableau de la glace
            k = [(fi(za, ya), ya, za * c), (f(za, ya) - 0.02, ya, za * c), (f(zb, yb) - 0.02, yb, zb * c), (fi(zb, yb), yb, zb * c)]; m.quad(k, sw='cab_haut', dos=True)
        # pare-soleil
        m.boite(10.98, 3.52, min(0.25 * c, 1.45 * c), 11.00, 3.80, max(0.25 * c, 1.45 * c), 'cuir')
    p = [np.array([0, y, z]) for z, y in PLAFOND]; L = sum(np.linalg.norm(p[i + 1] - p[i]) for i in range(len(p) - 1))
    il = at.ilot(3.2, L, M.paroi_cabine, 'dedans', cle='cabine_plafond', dens=72)
    for c in (1, -1):
        t = 0.0
        for (z0, y0), (z1, y1) in zip(PLAFOND[:-1], PLAFOND[1:]):
            d = np.hypot(z1 - z0, y1 - y0); k = [(xr, y0, z0 * c), (xr, y1, z1 * c), (fi(z1, y1), y1, z1 * c), (fi(z0, y0), y0, z0 * c)]
            stt = [(p[0] - xr, t + (d if i in (1, 2) else 0)) for i, p in enumerate(k)]; t += d
            m.quad(k if c > 0 else k[::-1], il=il, st=stt if c > 0 else stt[::-1])
    il = at.ilot(3.2, 4.14, M.sol_cabine, 'dedans', cle='cabine_sol', dens=80, tout=True)
    k = [(xr, VWI), (11.40, VWI), (11.40, -VWI), (xr, -VWI)]
    m.quad([(x, P, z) for x, z in k], il=il, st=[(x - xr, z + VWI) for x, z in k])
    il = at.ilot(2 * VWI, 4.83 - P, M.paroi_cabine, 'dedans', cle='cabine_fond', axe='z', dens=88)
    paroi_bout(m, il, xr, 1, PLAFOND, P)
    # ---------------------------------------------------------------- pupitre
    ip = at.ilot(3.8, 0.76, M.pupitre, 'dedans', cle='pupitre', dens=176)
    a, b = (10.46, 1.985), (11.10, 2.36)
    m.quad([(a[0], a[1], -1.9), (a[0], a[1], 1.9), (b[0], b[1], 1.9), (b[0], b[1], -1.9)], il=ip, st=[(0, .76), (3.8, .76), (3.8, 0), (0, 0)])
    m.quad([(b[0], b[1], -1.9), (b[0], b[1], 1.9), (11.42, 2.40, 1.75), (11.42, 2.40, -1.75)], sw='vert_cab')
    m.boite(10.42, 1.955, -1.92, 10.47, 1.988, 1.92, 'noir_i', sans='X')
    for z0, z1 in ((-1.92, -1.42), (-0.22, 1.92)):                               # caissons, de part et d'autre des genoux
        m.quad([(10.47, P, z0), (10.47, P, z1), (10.47, 1.95, z1), (10.47, 1.95, z0)], sw='vert_cab')
        z = z1 if z0 < -1 else z0
        k = [(10.47, P, z), (11.2, P, z), (11.2, 1.95, z), (10.47, 1.95, z)]; m.quad(k if z0 < -1 else k[::-1], sw='vert_cab')
        for i in range(int((z1 - z0) / 0.55)):
            m.boite(10.455, P + 0.12, z0 + 0.05 + 0.55 * i, 10.47, 1.86, z0 + 0.52 + 0.55 * i, 'vert_cab_b', sans='X'); m.boite(10.44, 1.52, z0 + 0.44 + 0.55 * i, 10.456, 1.62, z0 + 0.465 + 0.55 * i, 'laiton_b')
    m.quad([(11.2, P, -1.42), (11.2, P, -0.22), (11.2, 1.95, -0.22), (11.2, 1.95, -1.42)], sw='noir_i')
    sl = lambda x: a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
    for z, h, col in ((-1.62, 0.20, 'manette'), (-0.02, 0.17, 'noir_i')):         # manettes de traction et de frein
        m.tour((10.72, sl(10.72), z), (-0.5, 0.86, 0), [(0.085, 0), (0.075, 0.045), (0.03, 0.055), (0, 0.055)], 'laiton_p', 10)
        m.tube([(10.70, sl(10.72) + 0.04, z), (10.60, sl(10.72) + 0.07 + h * 0.4, z + 0.03), (10.50, sl(10.72) + 0.07 + h * 0.55, z + 0.05)], 0.014, 'chrome', 5)
        m.tour((10.50, sl(10.72) + 0.045 + h * 0.55, z + 0.05), (0, 1, 0), [(0.0, 0), (0.028, 0.012), (0.030, 0.045), (0.0, 0.062)], col, 7)
    m.boite(10.98, 2.36, 0.78, 11.26, 2.60, 1.42, 'noir_i'); m.boite(10.965, 2.40, 0.84, 10.98, 2.56, 1.08, 'grille', sans='X'); m.boite(10.965, 2.44, 1.16, 10.98, 2.53, 1.36, 'v_ambre', sans='X', lum=(0.5, 0.45, 0.4))      # radio
    m.boite(10.93, 2.43, 0.62, 11.05, 2.49, 0.70, 'noir_i'); m.tube([(10.99, 2.43, 0.66), (10.9, 2.36, 0.72), (10.95, 2.33, 0.9), (11.0, 2.40, 0.96)], 0.010, 'noir_i', 4)      # combiné
    m.tour((11.05, 2.37, -0.30), (0, 1, 0), [(0.05, 0), (0.05, 0.015), (0.012, 0.02), (0.012, 0.20)], 'laiton_p', 8)                                       # lampe de pupitre
    m.tube([(11.05, 2.56, -0.30), (11.02, 2.66, -0.30), (10.92, 2.68, -0.30)], 0.010, 'laiton', 5)
    m.tour((10.90, 2.70, -0.30), (-0.25, -1, 0), [(0.012, 0), (0.04, 0.02), (0.062, 0.09)], 'laiton_p', 8)
    m.affaires = True
    ic = at.ilot(0.34, 0.24, M.carnet, 'dedans', cle='carnet', dens=208, tout=True); pn = np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0]))      # carnet de bord ouvert, crayon
    A.pose(m, 10.66, sl(10.66) + 0.014, 1.665, 4, pn); m.quad([(-.12, 0, -.17), (-.12, 0, .17), (.12, 0, .17), (.12, 0, -.17)], il=ic, st=[(0, .24), (.34, .24), (.34, 0), (0, 0)]); m.boite(-.123, -0.012, -.173, .123, -0.001, .173, 'cuir', sans='y')
    m.tube([(0.02, 0.012, 0.06), (0.05, 0.012, 0.15)], 0.0045, 'manette', 4); m.oter()
    m.tour((11.02, 2.385, 1.50), (0, 1, 0), [(0.036, 0), (0.040, 0.010), (0.040, 0.095), (0.034, 0.095), (0.032, 0.070), (0, 0.068)], 'tasse', 10, uvr=True); m.tube([(10.99, 2.46, 1.465), (10.97, 2.46, 1.44), (10.975, 2.415, 1.445), (10.995, 2.405, 1.47)], 0.006, 'tasse', 4)
    m.affaires = False
    # fond de cabine : armoire électrique, volant de frein à main, extincteur, porte-manteau
    ia = at.ilot(1.05, 2.45, M.armoire, 'dedans', cle='armoire', dens=128)
    m.quad([(xr + 0.30, P, 2.00), (xr + 0.30, P, 0.95), (xr + 0.30, P + 2.45, 0.95), (xr + 0.30, P + 2.45, 2.00)], il=ia, st=[(0, 2.45), (1.05, 2.45), (1.05, 0), (0, 0)])
    m.quad([(xr + 0.30, P, 0.95), (xr, P, 0.95), (xr, P + 2.45, 0.95), (xr + 0.30, P + 2.45, 0.95)], sw='vert_cab'); m.quad([(xr, P + 2.45, 2.0), (xr + 0.3, P + 2.45, 2.0), (xr + 0.3, P + 2.45, 0.95), (xr, P + 2.45, 0.95)], sw='vert_cab')
    ce = [(xr + 0.16, P + 1.15 + 0.19 * np.sin(q), -1.52 + 0.19 * np.cos(q)) for q in np.arange(13) * np.pi / 6]
    m.tube(ce, 0.016, 'manette', 5)
    for q in (0, 2.09, 4.19): m.tube([(xr + 0.15, P + 1.15, -1.52), ce[int(round(q / (np.pi / 6)))]], 0.010, 'noir_i', 4)
    m.tube([(xr, P + 1.15, -1.52), (xr + 0.17, P + 1.15, -1.52)], 0.03, 'noir_i', 6, bouts=True)
    m.tour((xr + 0.12, P + 0.08, -1.02), (0, 1, 0), [(0, 0), (0.07, 0.0), (0.073, 0.40), (0.045, 0.46), (0.02, 0.50), (0, 0.52)], 'email_rouge', 9)
    for z, y0, y1 in ((1.98, 2.42, 3.96), (1.93, 2.40, 3.96)): m.tube([(11.02, y0, z), (10.97, y0 + 0.5, z + 0.03), (10.80, y1, z + 0.02)], 0.012, 'noir_i', 5)      # câbles de la radio vers la corniche
    # voyants et cadrans éclairés du pupitre
    m.groupe('voyants', LUMIERE)
    d = np.array([b[0] - a[0], b[1] - a[1], 0]); d /= np.linalg.norm(d); nn = np.array([-d[1], d[0], 0])
    coul = ['v_vert', 'v_vert', 'v_rouge', 'v_ambre', 'v_eteint', 'v_rouge', 'v_eteint', 'v_ambre', 'v_vert', 'v_eteint']
    for i in range(10):
        u, v = 0.86 + (i % 5) * 0.095, 0.10 - (i // 5) * 0.11
        o = np.array([a[0], a[1], 0]) + d * (0.371 + v) + nn * 0.012 + np.array([0, 0, u])
        m.disque_pts([o + (d * np.sin(q) + np.array([0, 0, 1.0]) * np.cos(q)) * 0.021 for q in np.arange(6) * np.pi / 3], coul[i])
    for i, (u, v, r, maxi, un, aig, zo) in enumerate(CADRANS):
        il = at.ilot(2 * r, 2 * r, M.cadran_rond, 'sans', cle='cadran_%d' % i, dens=224, maxi=maxi, unite=un, aig=aig, zone=zo)
        o = np.array([a[0], a[1], 0]) + d * (0.371 + v) + nn * 0.006 + np.array([0, 0, u]); q = np.arange(14) * 2 * np.pi / 14
        m.disque_pts([o + (d * np.sin(w) + np.array([0, 0, 1.0]) * np.cos(w)) * r for w in q], None, il=il, st=[(r + r * np.cos(w), r - r * np.sin(w)) for w in q])
    m.groupe('interieur', INTERIEUR)


def fauteuil(m, at):
    """Grand fauteuil pivotant du conducteur (axe x 9,55, z -0,80) : assise à 0,50 du plancher, dossier haut."""
    P = PLANCHER; ax, az = 9.55, -0.80
    m.groupe('fauteuil', INTERIEUR, 200, (ax, P, az))
    m.tour((ax, P, az), (0, 1, 0), [(0.21, 0.0), (0.20, 0.03), (0.065, 0.06), (0.06, 0.34), (0.12, 0.37)], 'noir_i', 12)
    z0 = az - 0.30; l = 0.60
    pr = [(0.31, 0.35), (0.36, 0.38), (0.385, 0.44), (0.36, 0.495), (0.28, 0.515), (0.05, 0.495), (-0.17, 0.51)]
    do = [(-0.17, 0.47), (-0.125, 0.56), (-0.115, 0.74), (-0.145, 0.98), (-0.175, 1.24), (-0.185, 1.42), (-0.165, 1.52), (-0.165, 1.74), (-0.20, 1.85), (-0.255, 1.89), (-0.31, 1.86), (-0.335, 1.76), (-0.33, 1.20), (-0.30, 0.62), (-0.27, 0.40)]
    lg = lambda q: sum(np.hypot(q[i + 1][0] - q[i][0], q[i + 1][1] - q[i][1]) for i in range(len(q) - 1))
    ia = at.ilot(l, lg(pr), M.cuir_cousu, 'objet', cle='fauteuil_assise', instance=True, dens=144, larg_capiton=0.15)
    idd = at.ilot(l, lg(do), M.cuir_cousu, 'objet', cle='fauteuil_dossier', instance=True, dens=144, larg_capiton=0.15, tete=(1.06, 1.42), dos=1.62)
    m.profil([(ax + a, P + b, z0) for a, b in pr], (0, 0, 1), l, il=ia, lisse=True)
    m.profil([(ax + a, P + b, z0) for a, b in do], (0, 0, 1), l, il=idd, lisse=True)
    m.quad([(ax - 0.24, P + 0.35, z0 + l), (ax - 0.24, P + 0.35, z0), (ax + 0.31, P + 0.35, z0), (ax + 0.31, P + 0.35, z0 + l)], sw='noir_i')
    for z, inv in ((z0, False), (z0 + l, True)):                                 # flancs
        k = [(ax + a, P + b, z) for a, b in do]
        for i in range(len(k) // 2):
            q = [k[i], k[i + 1], k[-2 - i], k[-1 - i]]; m.quad(q if not inv else q[::-1], sw='cuir')
        q = [(ax + a, P + b, z) for a, b in pr] + [(ax - 0.24, P + 0.35, z)]; m.disque_pts(q if not inv else q[::-1], 'cuir')
    for z in (z0 - 0.045, z0 + l - 0.005):                                       # accoudoirs rembourrés
        m.tube([(ax - 0.17, P + 0.755, z + 0.025), (ax + 0.10, P + 0.755, z + 0.025), (ax + 0.20, P + 0.735, z + 0.025)], 0.032, 'cuir', 6, bouts=True)
        m.tube([(ax + 0.05, P + 0.73, z + 0.025), (ax + 0.02, P + 0.42, z + 0.025)], 0.014, 'noir_i', 5)


def carnage(m, at):
    """Ce qui s'est passé ici : une traînée jusqu'à la cabine, des mains sur la porte, des valises renversées."""
    P = PLANCHER; m.affaires = True
    def tache(cle, L, H, x, z, lac, y=P + 0.009, **k):
        il = at.ilot(L, H, M.sang, 'dedans', cle=cle, dens=96, **k); A.pose(m, x, y, z, lac)
        m.quad([(-L / 2, 0, H / 2), (L / 2, 0, H / 2), (L / 2, 0, -H / 2), (-L / 2, 0, -H / 2)], il=il, st=[(0, H), (L, H), (L, 0), (0, 0)], ombre=False); m.oter()
    tache('mare_1', 1.5, 1.0, -4.3, 0.05, 10, graine=1); tache('mare_2', 1.2, 0.9, -0.5, -0.2, 80, y=P + 0.010, graine=2); tache('trainee', 3.6, 0.7, 5.0, 0.15, -4, y=P + 0.011, graine=3, forme='trainee')
    tache('mare_3', 1.7, 1.3, 7.1, 1.05, 0, y=P + 0.013, graine=5)
    def mural(cle, L, H, x, y, z, sens, axe, **k):
        il = at.ilot(L, H, k.pop('mat'), 'dedans', cle=cle, dens=128, **k)
        if axe == 'x': q = [(x, y, z + L / 2 * sens), (x, y, z - L / 2 * sens), (x, y + H, z - L / 2 * sens), (x, y + H, z + L / 2 * sens)]
        else: q = [(x - L / 2 * sens, y, z), (x + L / 2 * sens, y, z), (x + L / 2 * sens, y + H, z), (x - L / 2 * sens, y + H, z)]
        m.quad(q, il=il, st=[(0, H), (L, H), (L, 0), (0, 0)], ombre=False)
    mural('eclat_1', 1.0, 0.9, CAB - 0.03 - 0.008, 2.25, 1.35, -1, 'x', mat=M.sang, forme='eclat', graine=4)
    mural('mains_1', 0.55, 0.75, CAB - 0.03 - 0.008, 2.0, -1.12, -1, 'x', mat=M.mains, graine=1)
    mural('mains_2', 0.60, 0.55, 5.0, 2.35, 2.062, -1, 'z', mat=M.mains, graine=2)
    A.valise(m, at, -2.45, P + 0.02, 0.86, 'brun', 60); A.valise_ouverte(m, at, 1.35, P + 0.01, 0.95, 'sable', 30); A.valise(m, at, 3.75, P + 0.02, -0.92, 'vert', 10, debout=True)
    A.papiers(m, at, -5.4, 0.1, 9, 0.7, graine=21); A.papiers(m, at, 1.2, -0.3, 10, 0.7, graine=22); A.papiers(m, at, 4.2, 0.3, 6, 0.5, graine=23)
    for x, c, k, a in ((-5.2, 1, 'noir', 0), (0.6, -1, 'brun', 5), (2.8, 1, 'sable', 0)): A.valise(m, at, x, 3.56, 1.80 * c, k, a + (180 if c > 0 else 0))
    A.planches(m, FEN[2], 1, 3, 4)
    m.affaires = False


def construire(atv):
    """atv : atelier des voitures (la caisse et le vestibule arrière reprennent leur image)."""
    at = Atelier('automotrice', 2048, 1280, 60, finesse=0.89); nuances(at); at.varie = True
    m = Modele(at, 'automotrice'); atv.courant = m
    m.groupe('caisse_av', genre='dehors'); m.groupe('caisse', at=atv); C.bouts(m, atv, avant=False); C.dessous(m, atv, 10.3)
    C.flancs(m, atv, XA, ([(8.7, 9.45)], [(9.96, 0.28)]), at); C.toiture(m, atv, 9.25)
    m.groupe('caisse_av'); f = N.forme(NEZ); lt = sum(np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(TOIT[:-1], TOIT[1:])); tn = at.ilot(1.70, lt, M.toit, cle='toit_nez', dens=72, cx=10.1, joints=(-0.85,))
    N.cotes(m, at, f, 9.25, 1, None, 0, (tn, 9.25)); tn.fini = True; N.cotes(m, at, f, XA, 1, 'flanc_nez', 7.0, None); N.face(m, at, NEZ); N.equiper(m, f, NEZ)
    m.groupe('verre', VERRE)
    for c in (1, -1):
        for i, x in enumerate([*FEN, 9.96]):
            e = VITRES.get((c, i), 0); d = FD if i < 7 else 0.28; g = i % 3 if e == 0 else 3 + e
            iv = at.ilot(1.4, 1.3, M.verre, 'sans', cle='verre_%d' % g, graine=g, etat=e, dens=80)
            q = [(x - d, FY0), (x + d, FY0), (x + d, FY1), (x - d, FY1)]
            m.quad([(a, y, 2.12 * c) for a, y in q], il=iv, st=[(a - x + d, FY1 - y) for a, y in q])
    N.glaces(m, at, f, 1, (0, 1))
    # salle
    m.groupe('interieur', INTERIEUR)
    morts_a = [a for i, a in enumerate(I.APPLIQUES) if i % 3 != 0]
    I.murs(m, at, CAB - 0.03, cle='paroi_m', morts=morts_a); I.plafond(m, at, -7.27, CAB - 0.03, 'plafond_m', MORTES); I.plancher(m, at, -7.27, CAB - 0.03, 'sol_m', dens=104)
    I.cloison(m, at, -7.27, 1, 'cloison_m'); I.cloison(m, at, CAB - 0.03, -1, 'cloison_c')
    il = at.ilot(0.62, 0.20, M.plaque(M.col(232, 226, 206), M.col(150, 26, 26), [('SERVICE', 0.5, 0.5, 0.42)], M.col(150, 26, 26)), 'dedans', cle='service', dens=120)
    m.quad([(CAB - 0.045, 3.90, -0.31), (CAB - 0.045, 3.90, 0.31), (CAB - 0.045, 4.10, 0.31), (CAB - 0.045, 4.10, -0.31)], il=il, st=[(0, .2), (.62, .2), (.62, 0), (0, 0)], ombre=False)
    for c in (1, -1):
        for x in range(-7, 7, 2): I.banquette(m, at, x, c, x > -7, True)
        for i, x in enumerate(FEN[:-1]):
            I.tablette(m, x, c)
            if not (c > 0 and i == 2): I.rideaux(m, at, x, c, [(1, -1), (1,), (1, -1), (-1,)][(i + (c > 0)) % 4])
    I.filets(m, -6.98, 6.98)
    I.lampes(m, MORTES, morts_a, plafonniers=[*VIVANTES, *MORTES])
    m.groupe('interieur', INTERIEUR); carnage(m, at); cabine(m, at, f)
    m.groupe('lampes', LUMIERE); m.tour((10.90, 2.70, -0.30), (-0.25, -1, 0), [(0.056, 0.082), (0.034, 0.108), (0.0, 0.118)], 'opale', 8)
    fauteuil(m, at)
    m.groupe('interieur_v', INTERIEUR, at=atv); I.vestibule(m, atv, -1); I.poele(m, False)
    C.soufflets(m, atv); del m.groupes['soufflet_av']
    for n in (0, 1): C.porte_laterale(m, atv, n, x0=8.68, x1=9.45, glis=0.79, cle='porte_cab')
    for n in (2, 3): C.porte_laterale(m, atv, n)
    for g in m.groupes.values():
        if g['nom'].startswith('porte'): g['at'] = atv
    C.porte_double(m, atv, 101, -11.07); C.porte_double(m, atv, 105, -7.3, dedans=True); C.porte_double(m, atv, 104, CAB, dedans=True, plein=True, cle='porte_cabine')
    for g in m.groupes.values():
        if g['nom'].startswith('porte'): g['at'] = atv
    C.feux_arriere(m); m.groupes['feux']['at'] = at
    N.faisceaux(m, at, f)
    L = [(x, 4.55, 0.0, 0.16, 5.5, 1.30, 0.98, 0.60) for x in VIVANTES] + [(x, 3.02, 1.84 * c, 0.06, 2.6, 0.36, 0.25, 0.13) for x, c in I.APPLIQUES if (x, c) not in morts_a]
    L += [(10.88, 2.62, -0.30, 0.04, 2.6, 0.62, 0.42, 0.20), (9.6, 4.3, 0.3, 0.2, 4.0, 0.30, 0.34, 0.36)]
    V.eclairer(m, L, expo=1.15, amb=0.12, fen=0.45)
    return at, m
