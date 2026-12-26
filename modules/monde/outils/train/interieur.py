"""Intérieur des voitures : parois, plafond, plancher, banquettes, tables, filets, lampes, rideaux ; vestibules."""
import numpy as np
from atelier import *
import matieres as M
from caisse import *
from caisse import _haut

SIEGE_Z, TABLE_Z = 1.17, 1.59


def nuances(at):
    n = at.nuance; D = 128
    n('acajou', M.bois(), 224, 224, D)
    n('acajou_b', M.bois(), 320, 32, D, bande='bords')
    n('cadre_bois', M.cadre_bois, 256, 24, D)
    n('acajou_f', M.bois(sombre=0.55), 128, 96, D)
    n('creme_i', lambda X: M.laque(X['s'], X['t']), 64, 64)
    n('laiton_p', lambda X: M.laiton(X['s'], X['t']), 96, 96, D)
    n('laiton_b', lambda X: M.laiton(X['s'], X['t'], 0.92, 4), 224, 20, D, bande='bords')
    n('velours', M.velours, 144, 144, D)
    n('noir_i', M.metal(M.col(52, 48, 46), force=0.6, rouil=0.95), 64, 64)
    n('grille', M.grille, 192, 64, D)
    n('rideau', M.uni(M.col(222, 170, 88), 0.2, 'Fabric066', 0.35, 0.5), 64, 64)
    n('bordeaux_i', M.uni(M.col(150, 24, 30), 0.25, 'Fabric030', 0.35, 0.8), 64, 64)
    n('email_rouge', M.metal(M.col(186, 22, 20), 'Metal009', 0.4, 0.92, 0.10), 64, 64)


# places des lampes : plafonniers (x), appliques entre les fenêtres (x, côté)
PLAFONNIERS = (-9.2, -6.0, -4.0, -2.0, 0.0, 2.0, 4.0, 6.0, 9.2)
APPLIQUES = [(x, c) for x in (-5, -3, -1, 1, 3, 5) for c in (1, -1)]


def lampes_de(morts=(), appliques_mortes=()):
    L = [(x, 4.55, 0.0, 0.16, 6.0, 1.55, 1.30, 0.92) for x in PLAFONNIERS if x not in morts]
    L += [(x, 3.02, 1.84 * c, 0.06, 2.6, 0.36, 0.25, 0.13) for x, c in APPLIQUES if (x, c) not in appliques_mortes]
    return L


def murs(m, at, x1=VEST - 0.03, fenetres=FEN, cle='paroi', morts=()):
    """Parois longues de la salle, par travées : l'image change selon les appliques allumées de part et d'autre."""
    H = 4.20 - PLANCHER; x0 = -VEST + 0.03
    for c in (1, -1):
        z = VWI * c
        for i, f in enumerate(fenetres):
            al = ''.join('1' if (q, c) in APPLIQUES and (q, c) not in morts else '0' for q in (f - 1, f + 1))
            il = at.ilot(2.0, H, M.paroi, 'dedans', cle='%s_%s' % (cle, al), dens=128, cx=f, joints=(-1.0, 1.0), panneau=1.0, dec=0.5)
            grille_pan(m, il, c, z, f - 1, f + 1, (PLANCHER, 4.20), [(f - FD, f + FD, FY0, FY1)], lambda x, y: (x - f + 1, 4.20 - y), dehors=False)
            il.fini = True
            anneau(m, f, (FY0 + FY1) / 2, FD - 0.02, 0.63, z - 0.022 * c, 0.13, 0.075, 'cadre_bois', -c, prof=2.12 * c)
            m.boite(f - 0.80, FY0 - 0.050, min(z - 0.085 * c, z), f + 0.80, FY0 - 0.010, max(z - 0.085 * c, z), 'acajou_b', sans='Z' if c > 0 else 'z')
            m.boite(f - 0.69, 2.955, min(2.075 * c, 2.105 * c), f + 0.69, 2.995, max(2.075 * c, 2.105 * c), 'alu_b', sans='xX' + ('Z' if c > 0 else 'z'))
            for x in (f - 0.35, f + 0.35): m.boite(x - 0.045, 2.905, min(2.05 * c, 2.08 * c), x + 0.045, 2.955, max(2.05 * c, 2.08 * c), 'laiton_p', sans='Z' if c > 0 else 'z')
        for a, b in ((x0, fenetres[0] - 1), (fenetres[-1] + 1, x1)):              # bouts de la salle
            if b - a < 0.02: continue
            L = b - a; k = 'bout' if L < 0.5 else 'long'; il = at.ilot(max(L, 0.27), H, M.paroi, 'dedans', cle='%s_%s' % (cle, k), dens=112, cx=a, joints=(), panneau=1.0, dec=0.5, salle=False)
            grille_pan(m, il, c, z, a, b, (PLANCHER, 4.20), [], lambda x, y: (x - a, 4.20 - y), dehors=False); il.fini = True


def plafond(m, at, xa, xb, cle, morts=()):
    """Plafond par travées centrées sur les plafonniers."""
    p = [np.array([0, y, z]) for z, y in PLAFOND]; L = sum(np.linalg.norm(p[i + 1] - p[i]) for i in range(len(p) - 1))
    bords = [xa, *[x for x in range(-7, 8, 2) if xa + 0.05 < x < xb - 0.05], xb]
    for a, b in zip(bords[:-1], bords[1:]):
        if b - a < 1.9: cx, cc, al = (a + b) / 2, cle + '_bout', 0
        else: cx = round((a + b) / 2); al = 1 if cx in morts else 0; cc = '%s_%s' % (cle, 'mort' if al else 'ab'[(int(cx) // 2) % 2])
        il = at.ilot(max(2.0, b - a) if b - a >= 1.9 else 1.25, L, M.plafond, 'dedans', cle=cc, dens=96, cx=cx, eau=cc.endswith('_b'))
        w = il.larg
        for c in (1, -1):
            t = 0.0
            for (z0, y0), (z1, y1) in zip(PLAFOND[:-1], PLAFOND[1:]):
                d = np.hypot(z1 - z0, y1 - y0); q = [(a, y0, z0 * c), (a, y1, z1 * c), (b, y1, z1 * c), (b, y0, z0 * c)]
                st = [(min(w, max(0, v[0] - cx + w / 2)), t + (d if j in (1, 2) else 0)) for j, v in enumerate(q)]; t += d
                n = [(0, -1, -0.25 * c)] * 4
                m.quad(q if c > 0 else q[::-1], il=il, st=st if c > 0 else st[::-1], lisse=n)
        il.fini = True


def plancher(m, at, xa, xb, cle, tapis=True, dens=112, **par):
    """Plancher et tapis : une image de quatre blocs qui se raccorde ; bouts à part."""
    il = at.ilot(4.0, 2 * VWI, M.sol, 'dedans', cle=cle, dens=dens, tapis=tapis, periode=4.0, cx=-2.0 if xb - xa > 5 else (xa + xb) / 2, **par)
    x = xa; premier = True
    while x < xb - 1e-6:
        k = np.floor((x + 4.0) / 4.0); fin = min(xb, k * 4.0)
        if fin - x < 1e-6: fin = min(xb, x + 4.0)
        o = (k - 1) * 4.0; q = [(x, VWI), (fin, VWI), (fin, -VWI), (x, -VWI)]
        m.quad([(a, PLANCHER, z) for a, z in q], il=il, st=[(a - o, z + VWI) for a, z in q])
        x = fin
    il.fini = True


def cloison(m, at, x, sens, cle, **par):
    """Paroi en travers : les deux moitiés partagent la même image (en miroir)."""
    H = 4.83 - PLANCHER; il = at.ilot(VWI, H, M.paroi, 'dedans', cle=cle, axe='z', cx=0.0, joints=(1.40,), panneau=0.62, dec=0.42, dens=112, salle=False, **par)
    zs = sorted({0.0, BOUT, *[p[0] for p in PLAFOND if p[0] > BOUT]}, key=float)
    for c in (1, -1):
        for a, b in zip(zs[:-1], zs[1:]):
            bas = PASSAGE_H if a < BOUT - 1e-6 else PLANCHER
            q = [(a, bas), (b, bas), (b, _haut(b, PLAFOND)), (a, _haut(a, PLAFOND))]; P = [(x, y, z * c) for z, y in q]
            st = [(z, 4.83 - y) for z, y in q]
            if (c > 0) == (sens > 0): P, st = P[::-1], st[::-1]
            m.quad(P, il=il, st=st)
        il.fini = True
        z = BOUT * c
        m.boite(min(x, x + 0.035 * sens), PLANCHER, min(z, z + 0.075 * c), max(x, x + 0.035 * sens), PASSAGE_H + 0.075, max(z, z + 0.075 * c), 'acajou_b', sans='yx' if sens > 0 else 'yX')
        q = [(x, PLANCHER, z), (x - 0.03 * sens, PLANCHER, z), (x - 0.03 * sens, PASSAGE_H, z), (x, PASSAGE_H, z)]
        m.quad(q if (z > 0) == (sens < 0) else q[::-1], sw='acajou')
    m.boite(min(x, x + 0.035 * sens), PASSAGE_H, -BOUT, max(x, x + 0.035 * sens), PASSAGE_H + 0.075, BOUT, 'acajou_b', sans='zZx' if sens > 0 else 'zZX')
    a, b = sorted((x + 0.045 * sens, x - 0.065 * sens)); m.boite(a, PLANCHER, -BOUT, b, PLANCHER + 0.009, BOUT, 'laiton_b', sans='yzZ')      # seuil de laiton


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
        ia = at.ilot(long, La, M.velours, cle=cle + '_assise', instance=True, dens=128, lustre=((La - 0.30, 0.11), (La - 0.62, 0.17)), **par)
        idd = at.ilot(long, Ld, M.velours, cle=cle + '_dossier', instance=True, dens=128, lustre=((Ld - 0.42, 0.16),), tetiere=(0.015, 0.44), **par)
        for prof, il in ((pr, ia), (ds, idd)):
            pts = [(x + s * a, P + b, z0) for a, b in prof[::-1]]                 # du haut vers le bas : l'image est dans le sens de la pesanteur
            if s > 0: pts = [(a, b, z0 + long) for a, b, _ in pts]                 # de gauche à droite pour qui regarde le siège
            m.profil(pts, (0, 0, -1 if s > 0 else 1), long, il=il, lisse=True)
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
    il = at.ilot(0.30, 1.30, M.rideau, cle=cle, instance=True, dens=112)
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
    H = 4.20 - PLANCHER; a0 = VEST + 0.03
    il = at.ilot(xb - xa, H, M.paroi, 'dedans', cle='paroi_v', cx=a0 * s, joints=(), panneau=1.2, dec=0.6, dens=96, salle=False)
    px = sorted((s * PX0, s * PX1))
    for c in (1, -1):
        z = VWI * c
        grille_pan(m, il, c, z, xa, xb, (PLANCHER, 4.20), [(px[0], px[1], PLANCHER, PORTE_H)], lambda x, y: (abs(x) - a0, 4.20 - y), dehors=False); il.fini = True
        for x in px:
            m.boite(x - (0.05 if x == px[0] else 0), PLANCHER, min(z - 0.02 * c, z), x + (0.05 if x == px[1] else 0), PORTE_H + 0.05, max(z - 0.02 * c, z), 'laiton_b', sans='y' + ('Z' if c > 0 else 'z'))
        m.boite(px[0], PLANCHER, min(1.98 * c, 2.15 * c), px[1], PLANCHER + 0.008, max(1.98 * c, 2.15 * c), 'laiton_p', sans='y')
        xx = px[0] - 0.13 if s > 0 else px[1] + 0.13
        m.tube([(xx, 1.7, 2.07 * c), (xx, 1.73, 2.0 * c), (xx, 2.75, 2.0 * c), (xx, 2.78, 2.07 * c)], 0.016, 'laiton', 5)
    plafond(m, at, xa, xb, 'plafond_v')
    plancher(m, at, xa, xb, 'sol_v', tapis=False, dens=72)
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
