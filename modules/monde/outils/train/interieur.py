"""Intérieur des voitures : parois, plafond, plancher, banquettes, tables, filets, lampes, rideaux ; vestibules."""
import numpy as np
from atelier import *
import matieres as M
from caisse import *

SIEGE_Z, TABLE_Z = 1.17, 1.59


def nuances(at):
    n = at.nuance
    n('acajou', M.bois('Wood060', 1.1, M.ACAJOU), 160, 160)
    n('acajou_b', M.bois('Wood060', 1.1, M.ACAJOU), 256, 24, bande='bords')
    n('acajou_f', M.bois('Wood060', 1.1, (0.80, 0.62, 0.52)), 128, 96)
    n('creme_i', M.uni(M.col(226, 212, 180), 0.12), 64, 64)
    n('laiton_p', M.metal(M.col(186, 142, 70), 'Metal009', 0.7, 0.95, 0.35), 64, 64)
    n('laiton_b', M.metal(M.col(190, 146, 72), 'Metal009', 0.7, 0.95, 0.25), 192, 16, bande='bords')
    n('velours', M.velours, 128, 128)
    n('noir_i', M.metal(M.col(48, 45, 43), force=0.6, rouil=0.95), 64, 64)
    n('grille', M.grille, 160, 48)
    n('rideau', M.uni(M.col(196, 158, 96), 0.2, 'Fabric061', 0.35, 0.18), 64, 64)
    n('bordeaux_i', M.uni(M.col(118, 34, 36), 0.2, 'Fabric061', 0.35, 0.18), 64, 64)
    n('email_rouge', M.metal(M.col(168, 26, 24), 'Metal009', 0.4, 0.90, 0.12), 64, 64)


# places des lampes : plafonniers (x), appliques entre les fenêtres (x, côté)
PLAFONNIERS = (-9.2, -6.0, -4.0, -2.0, 0.0, 2.0, 4.0, 6.0, 9.2)
APPLIQUES = [(x, c) for x in (-5, -3, -1, 1, 3, 5) for c in (1, -1)]


def lampes_de(morts=(), appliques_mortes=()):
    L = [(x, 4.55, 0.0, 0.16, 6.0, 1.55, 1.30, 0.92) for x in PLAFONNIERS if x not in morts]
    L += [(x, 3.02, 1.84 * c, 0.06, 2.6, 0.36, 0.25, 0.13) for x, c in APPLIQUES if (x, c) not in appliques_mortes]
    return L


def murs(m, at, x1=VEST, fenetres=FEN, cle='paroi', sombre=()):
    """Parois longues de la salle (les deux côtés partagent l'image), avec cadre de bois autour des fenêtres."""
    H = 4.20 - PLANCHER
    il = at.ilot(VEST + x1, H, M.paroi, 'dedans', cle=cle, dens=64, joints=(-7, -5, -3, -1, 1, 3, 5, 7), panneau=1.0, dec=0.5)
    st = lambda x, y: (x + VEST, 4.20 - y)
    xs = sorted({-VEST, x1, *[f - FD for f in fenetres], *[f + FD for f in fenetres]})
    for c in (1, -1):
        z = VWI * c
        for i in range(len(xs) - 1):
            a, b = xs[i], xs[i + 1]; fen = any(abs((a + b) / 2 - f) < FD for f in fenetres)
            for y, w in ([(PLANCHER, FY0), (FY1, 4.20)] if fen else [(PLANCHER, FY0), (FY0, FY1), (FY1, 4.20)]):
                q = [(a, y), (b, y), (b, w), (a, w)]
                if c > 0: q = q[::-1]
                m.quad([(p[0], p[1], z) for p in q], il=il, st=[st(*p) for p in q])
        for f in fenetres:
            anneau(m, f, (FY0 + FY1) / 2, FD - 0.02, 0.63, z - 0.022 * c, 0.13, 0.075, 'acajou', -c, prof=2.12 * c)
            m.boite(f - 0.78, FY0 - 0.045, min(z - 0.075 * c, z), f + 0.78, FY0 - 0.012, max(z - 0.075 * c, z), 'acajou_b', sans='Z' if c > 0 else 'z')
            m.boite(f - 0.69, 2.955, min(2.075 * c, 2.105 * c), f + 0.69, 2.995, max(2.075 * c, 2.105 * c), 'alu_b', sans='xX' + ('Z' if c > 0 else 'z'))
            for x in (f - 0.35, f + 0.35): m.boite(x - 0.05, 2.90, min(2.05 * c, 2.08 * c), x + 0.05, 2.96, max(2.05 * c, 2.08 * c), 'laiton_p', sans='Z' if c > 0 else 'z')


def plafond(m, at, xa, xb, cle):
    p = [np.array([0, y, z]) for z, y in PLAFOND]
    L = sum(np.linalg.norm(p[i + 1] - p[i]) for i in range(len(p) - 1))
    il = at.ilot(xb - xa, L, M.plafond, 'dedans', cle=cle, dens=48)
    for c in (1, -1):
        m.profil([(xa, y, z * c) for z, y in PLAFOND], (1, 0, 0), xb - xa, il=il, lisse=True, coupes=3 if xb - xa > 5 else 1, inverse=c < 0)


def plancher(m, at, xa, xb, cle, **par):
    il = at.ilot(xb - xa, 2 * VWI, M.sol, 'dedans', cle=cle, dens=56, tout=True, **par)
    n = 4 if xb - xa > 5 else 1
    for i in range(n):
        a, b = xa + (xb - xa) * i / n, xa + (xb - xa) * (i + 1) / n
        q = [(a, VWI), (b, VWI), (b, -VWI), (a, -VWI)]
        m.quad([(x, PLANCHER, z) for x, z in q], il=il, st=[(x - xa, z + VWI) for x, z in q])


def cloison(m, at, x, sens, cle, **par):
    il = at.ilot(2 * VWI, 4.83 - PLANCHER, M.paroi, 'dedans', cle=cle, axe='z', joints=(-1.4, 1.4), panneau=0.66, dec=par.pop('dec', 0.0), **par)
    paroi_bout(m, il, x, sens, PLAFOND, PLANCHER)
    # chambranle de bois et enseigne
    for z in (BOUT, -BOUT):
        c = 1 if z > 0 else -1
        m.boite(min(x, x + 0.035 * sens), PLANCHER, min(z, z + 0.075 * c), max(x, x + 0.035 * sens), PASSAGE_H + 0.075, max(z, z + 0.075 * c), 'acajou_b', sans='yx' if sens > 0 else 'yX')
        q = [(x, PLANCHER, z), (x - 0.03 * sens, PLANCHER, z), (x - 0.03 * sens, PASSAGE_H, z), (x, PASSAGE_H, z)]
        m.quad(q if (z > 0) == (sens < 0) else q[::-1], sw='acajou')
    m.boite(min(x, x + 0.035 * sens), PASSAGE_H, -BOUT, max(x, x + 0.035 * sens), PASSAGE_H + 0.075, BOUT, 'acajou_b', sans='zZx' if sens > 0 else 'zZX')


# ------------------------------------------------------------------------------------------------ banquettes
def banquette(m, at, x, c, gauche=True, droite=True, teinte=None, creve=False):
    """Deux banquettes dos à dos (dossier commun en x) ; c : côté du couloir ; assise à 0,43, dossier jusqu'à 1,30."""
    P = PLANCHER; za, zb = 1.19 * c, 2.055 * c; long = abs(zb - za); z0 = min(za, zb)
    cle = 'velours' if teinte is None else 'velours_' + teinte
    par = {} if teinte is None else dict(teinte=M.col(118, 34, 36))
    for s, oui in ((1, droite), (-1, gauche)):
        if not oui: continue
        # assise : profil déroulé du dessous avant jusqu'au dossier
        pr = [(0.45, 0.24), (0.475, 0.30), (0.475, 0.40), (0.44, 0.455), (0.30, 0.47), (0.10, 0.435)]
        ds = [(0.135, 0.44), (0.165, 0.52), (0.135, 0.80), (0.115, 1.12), (0.095, 1.25), (0.045, 1.305), (0.0, 1.315)]
        La = sum(np.hypot(pr[i + 1][0] - pr[i][0], pr[i + 1][1] - pr[i][1]) for i in range(len(pr) - 1))
        Ld = sum(np.hypot(ds[i + 1][0] - ds[i][0], ds[i + 1][1] - ds[i][1]) for i in range(len(ds) - 1))
        ia = at.ilot(long, La, M.velours, cle=cle + '_assise', instance=True, dens=88, lustre=((0.36, 0.16),), **par)
        idd = at.ilot(long, Ld, M.velours, cle=cle + '_dossier', instance=True, dens=88, lustre=((0.55, 0.18),), tetiere=(Ld - 0.42, Ld - 0.02), **par)
        for prof, il in ((pr, ia), (ds, idd)):
            pts = [(x + s * a, P + b, z0) for a, b in prof]
            m.profil(pts, (0, 0, 1), long, il=il, lisse=True, inverse=s < 0)
        zz = za
        for prof, f in ((pr, (0.10, 0.24)), (ds, (0.0, 0.44))):                   # joue côté couloir
            p = [(x + s * a, P + b, zz) for a, b in [f, *prof]]
            m.disque_pts(p if (s > 0) == (c < 0) else p[::-1], 'velours', ton=(0.92, 0.92, 0.92))
        # socle avec grille de chauffage
        xa, xb = x + s * 0.02, x + s * 0.42
        q = [(xb, P, z0 + long), (xb, P, z0), (xb, P + 0.24, z0), (xb, P + 0.24, z0 + long)]
        m.quad(q if s > 0 else q[::-1], sw='grille', uv=[[0, 1], [1, 1], [1, 0], [0, 0]] if s > 0 else [[0, 0], [1, 0], [1, 1], [0, 1]])
        q = [(xa, P, za + 0.02 * c), (xb, P, za + 0.02 * c), (xb, P + 0.24, za + 0.02 * c), (xa, P + 0.24, za + 0.02 * c)]
        m.quad(q if (s > 0) == (c < 0) else q[::-1], sw='acajou_f')
        # accoudoir de bois côté couloir
        m.boite(min(x + s * 0.13, x + s * 0.44), P + 0.64, min(za, za + 0.05 * c), max(x + s * 0.13, x + s * 0.44), P + 0.675, max(za, za + 0.05 * c), 'acajou_b')
        m.boite(min(x + s * 0.40, x + s * 0.43), P + 0.42, min(za + 0.01 * c, za + 0.04 * c), max(x + s * 0.40, x + s * 0.43), P + 0.64, max(za + 0.01 * c, za + 0.04 * c), 'laiton_b', sans='yY')
    # montant de bois et poignée de laiton en bout de dossier
    zb0 = za - 0.03 * c
    p = [(x - 0.15, P), (x + 0.15, P), (x + 0.15, P + 0.55), (x + 0.11, P + 1.10), (x + 0.07, P + 1.33), (x - 0.07, P + 1.33), (x - 0.11, P + 1.10), (x - 0.15, P + 0.55)]
    f = [(a, b, zb0) for a, b in p]
    m.disque_pts(f if c < 0 else f[::-1], 'acajou')
    for i in (1, 2, 3, 4, 5, 6):
        a, b = p[i], p[i + 1]
        q = [(a[0], a[1], zb0), (a[0], a[1], za + 0.012 * c), (b[0], b[1], za + 0.012 * c), (b[0], b[1], zb0)]
        m.quad(q if c < 0 else q[::-1], sw='acajou_b')
    m.tube([(x - 0.05, P + 1.30, zb0 + 0.02 * c), (x - 0.045, P + 1.40, zb0 + 0.02 * c), (x + 0.045, P + 1.40, zb0 + 0.02 * c), (x + 0.05, P + 1.30, zb0 + 0.02 * c)], 0.013, 'laiton', 5)


def tablette(m, f, c):
    za, zb = TABLE_Z * c, 2.06 * c
    m.boite(f - 0.31, 1.865, min(za, zb), f + 0.31, 1.90, max(za, zb), 'acajou', sans='Z' if c > 0 else 'z')
    m.boite(f - 0.315, 1.862, min(za - 0.008 * c, za), f + 0.315, 1.908, max(za - 0.008 * c, za), 'laiton_b', sans='Z' if c > 0 else 'z')
    m.tube([(f, 1.87, za + 0.12 * c), (f, 1.62, za + 0.30 * c), (f, 1.50, 2.06 * c)], 0.018, 'laiton', 5)
    m.tour((f, 1.93, 1.98 * c), (0, 1, 0), [(0.05, -0.03), (0.045, 0.0), (0.0, 0.0)], 'laiton_p', 6)


def filets(m, xa, xb):
    """Porte-bagages : barres de laiton sur consoles."""
    for c in (1, -1):
        for i, (z, y) in enumerate(((1.98, 3.545), (1.88, 3.54), (1.78, 3.54), (1.68, 3.545), (1.58, 3.56))):
            r = 0.016 if i == 4 else 0.010
            m.tube([(xa, y, z * c), ((xa + xb) / 2, y, z * c), (xb, y, z * c)], r, 'laiton', 4)
        m.tube([(xa, 3.63, 1.56 * c), (xb, 3.63, 1.56 * c)], 0.012, 'laiton', 4)
        for x in np.arange(xa + 0.02, xb, 1.99):
            q = [(x, 3.40, 2.07 * c), (x, 3.53, 2.07 * c), (x, 3.535, 1.56 * c), (x, 3.51, 1.56 * c)]
            for e, inv in ((-0.014, False), (0.014, True)):
                p = [(a + e, b, z) for a, b, z in q]; m.quad(p[::-1] if inv == (c > 0) else p, sw='laiton_p')
            m.quad([(x - 0.014, 3.40, 2.07 * c), (x + 0.014, 3.40, 2.07 * c), (x + 0.014, 3.51, 1.56 * c), (x - 0.014, 3.51, 1.56 * c)][::-c], sw='laiton_b')
            m.boite(x - 0.014, 3.53, min(1.545 * c, 1.575 * c), x + 0.014, 3.64, max(1.545 * c, 1.575 * c), 'laiton_b', sans='yY')


def rideaux(m, at, f, c, cotes=(1, -1), larg=0.20, haut=(2.10, 3.40), cle='rideau'):
    il = at.ilot(0.30, 1.30, M.rideau, cle=cle, instance=True, dens=72)
    for s in cotes:
        n = 5; xs = [f + s * (0.80 - larg * i / n) for i in range(n + 1)]; zz = [(2.030 if i % 2 else 1.985) * c for i in range(n + 1)]
        for i in range(n):
            q = [(xs[i], haut[0], zz[i]), (xs[i + 1], haut[0], zz[i + 1]), (xs[i + 1], haut[1], zz[i + 1]), (xs[i], haut[1], zz[i])]
            st = [(i / n * 0.3, 1.3), ((i + 1) / n * 0.3, 1.3), ((i + 1) / n * 0.3, 0), (i / n * 0.3, 0)]
            if (s > 0) == (c < 0): q, st = q[::-1], st[::-1]
            if c > 0 and s < 0 or c < 0 and s < 0: pass
            m.quad(q, il=il, st=st, dos=True)
        m.boite(min(f + s * 0.80, f + s * (0.80 - larg)) - 0.006, 2.53, min(1.975 * c, 2.04 * c), max(f + s * 0.80, f + s * (0.80 - larg)) + 0.006, 2.585, max(1.975 * c, 2.04 * c), 'bordeaux_i', sans='Z' if c > 0 else 'z')
    m.tube([(f - 0.86, 3.43, 2.005 * c), (f + 0.86, 3.43, 2.005 * c)], 0.012, 'laiton', 4)


def lampes(m, morts=(), appliques_mortes=(), plafonniers=PLAFONNIERS, appliques=APPLIQUES):
    dome = [(0.150, 0.0), (0.140, -0.055), (0.100, -0.095), (0.045, -0.115), (0.0, -0.118)]
    for allume in (True, False):
        m.groupe('lampes', LUMIERE) if allume else m.groupe('interieur', INTERIEUR)
        for x in plafonniers:
            if (x in morts) == allume: continue
            m.tour((x, 4.80, 0), (0, 1, 0), dome[::-1], 'opale' if allume else 'opale_morte', 10, ton=None if allume else (0.7, 0.7, 0.7))
        for x, c in appliques:
            if ((x, c) in appliques_mortes) == allume: continue
            m.tour((x, 2.96, 1.955 * c), (0, 1, 0), [(0.030, 0.0), (0.052, 0.05), (0.060, 0.11), (0.050, 0.165), (0.0, 0.17)], 'opale' if allume else 'opale_morte', 7)
    m.groupe('interieur', INTERIEUR)
    for x in plafonniers:
        m.tour((x, 4.80, 0), (0, 1, 0), [(0.150, -0.012), (0.185, -0.018), (0.200, 0.004), (0.205, 0.05)][::1], 'laiton_p', 12)
    for x, c in appliques:
        m.tour((x, 2.90, 1.955 * c), (0, 1, 0), [(0.0, -0.05), (0.022, -0.03), (0.036, 0.05), (0.034, 0.065)], 'laiton_p', 7)
        m.tube([(x, 2.86, 1.955 * c), (x, 2.80, 1.985 * c), (x, 2.84, 2.06 * c)], 0.011, 'laiton', 4)
        m.tour((x, 2.84, 2.07 * c), (0, 0, -c), [(0.055, 0.0), (0.050, 0.016), (0.0, 0.022)], 'laiton_p', 8)


def vestibule(m, at, s, cloisons=True):
    """Vestibule d'un bout (s = +1 avant) : parois, plafond, plancher, seuils."""
    xa, xb = sorted((s * (VEST + 0.03), s * (VL - 0.06)))
    H = 4.20 - PLANCHER
    il = at.ilot(xb - xa, H, M.paroi, 'dedans', cle='paroi_v%d' % s, joints=(), panneau=1.2, dec=0.3)
    px = sorted((s * PX0, s * PX1))
    for c in (1, -1):
        z = VWI * c
        for a, b, y, w in ((xa, px[0], PLANCHER, 4.20), (px[1], xb, PLANCHER, 4.20), (px[0], px[1], PORTE_H, 4.20)):
            q = [(a, y), (b, y), (b, w), (a, w)]
            if c > 0: q = q[::-1]
            m.quad([(p[0], p[1], z) for p in q], il=il, st=[(p[0] - xa, 4.20 - p[1]) for p in q])
        for x in px:
            m.boite(x - (0.05 if x == px[0] else 0), PLANCHER, min(z - 0.02 * c, z), x + (0.05 if x == px[1] else 0), PORTE_H + 0.05, max(z - 0.02 * c, z), 'laiton_b', sans='y' + ('Z' if c > 0 else 'z'))
        m.boite(px[0], PLANCHER, min(1.98 * c, 2.15 * c), px[1], PLANCHER + 0.008, max(1.98 * c, 2.15 * c), 'laiton_p', sans='y')
        xx = px[0] - 0.13 if s > 0 else px[1] + 0.13
        m.tube([(xx, 1.7, 2.07 * c), (xx, 1.73, 2.0 * c), (xx, 2.75, 2.0 * c), (xx, 2.78, 2.07 * c)], 0.016, 'laiton', 5)
    plafond(m, at, xa, xb, 'plafond_v')
    plancher(m, at, xa, xb, 'sol_v', tapis=False)
    if not cloisons: return
    cloison(m, at, s * (VL - 0.06), -s, 'cloison_bout')
    cloison(m, at, s * (VEST + 0.03), s, 'cloison_v')


def poele(m, avant=True):
    """Samovar sur son meuble (vestibule avant gauche), poubelle, extincteur : cotes des collisions (voitures.json)."""
    P = PLANCHER
    if avant: _samovar(m, P)
    m.tour((-8.0, P, -1.83), (0, 1, 0), [(0.17, 0), (0.19, 0.52), (0.20, 0.55), (0.17, 0.55), (0.16, 0.30), (0, 0.28)], 'gris', 12)
    m.tour((-7.60, P + 0.10, 1.85), (0, 1, 0), [(0, 0), (0.075, 0.0), (0.078, 0.44), (0.05, 0.50), (0.02, 0.52), (0.02, 0.56), (0, 0.565)], 'email_rouge', 10)
    m.boite(-7.62, P + 0.62, 1.78, -7.58, P + 0.65, 1.90, 'noir_i')
    m.tube([(-7.60, P + 0.62, 1.80), (-7.64, P + 0.50, 1.74), (-7.62, P + 0.30, 1.755)], 0.012, 'noir_i', 4)


def _samovar(m, P):
    m.boite(7.56, P, -2.05, 7.99, P + 0.78, -1.29, 'acajou', sans='yz')
    m.boite(7.55, P + 0.78, -2.06, 8.0, P + 0.82, -1.27, 'laiton_p', sans='yz')
    m.tour((7.78, P + 0.82, -1.66), (0, 1, 0), [(0.13, 0), (0.13, 0.03), (0.07, 0.07), (0.10, 0.12), (0.155, 0.20), (0.165, 0.34), (0.15, 0.42), (0.09, 0.46), (0.10, 0.50), (0.06, 0.54), (0.055, 0.62), (0, 0.64)], 'laiton', 12)
    m.tube([(7.93, P + 0.98, -1.66), (8.0, P + 0.98, -1.66), (8.0, P + 0.93, -1.66)], 0.013, 'laiton', 5)
