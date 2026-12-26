"""Caisse des voitures : flancs, toit, bouts, portes, dessous. Cotes : celles du jeu (Voyageurs, Blindage) ; ne pas les changer."""
import numpy as np
from atelier import *
import matieres as M

PLANCHER, VL, VW, VWI, VEST = 1.12, 11.1, 2.15, 2.07, 7.3
PX0, PX1, PORTE_H, BOUT, PASSAGE_H = 8.7, 10.5, 3.87, 0.75, 3.72
FEN, FD, FY0, FY1 = (-6, -4, -2, 0, 2, 4, 6), 0.70, 2.07, 3.37
Y0, YG = 0.72, 4.35                                                             # bas de caisse, gouttière
TOIT = [(2.15, 4.35), (2.12, 4.47), (2.0, 4.62), (1.75, 4.755), (1.4, 4.86), (0.95, 4.94), (0.5, 4.985), (0, 5.0)]
PLAFOND = [(2.07, 4.20), (2.02, 4.38), (1.88, 4.50), (1.62, 4.62), (1.29, 4.71), (0.9, 4.77), (0.46, 4.81), (0, 4.83)]


def nuances(at):
    """Petites matières partagées d'une image."""
    n = at.nuance; D = 128
    n('noir', M.metal(M.col(58, 54, 54), rouil=0.74), 160, 160, D)
    n('acier', M.metal(M.col(150, 146, 138), 'Metal024', rouil=0.70), 128, 128, D)
    n('gris', M.metal(M.col(110, 114, 112), 'Metal024', rouil=0.72), 128, 128, D)
    n('strie', M.strie, 192, 96, D)
    n('bordeaux', M.metal(M.BORDEAUX, 'Metal009', 0.4, 0.80, 0.15))
    n('creme', M.metal(M.CREME, 'Metal009', 0.4, 0.82, 0.12))
    n('chrome', M.lisse_metal(M.col(214, 220, 224)), 224, 24, D, bande='travers')
    n('laiton', M.lisse_metal(M.col(228, 166, 66)), 224, 24, D, bande='travers')
    n('alu', M.cadre_alu, 128, 24, D)
    n('alu_b', M.metal(M.col(178, 182, 182), 'Metal009', 0.6, 0.95), 224, 20, D, bande='bords')
    n('noir_b', M.metal(M.col(60, 57, 56), rouil=0.76), 224, 24, D, bande='bords')
    n('caoutchouc', M.uni(M.col(38, 37, 39), 0.25, 'Rubber004', 0.4, 0.8), 64, 64)
    n('blanc', M.uni(M.col(255, 236, 196), 0.03), 16, 16)
    n('rouge_feu', M.uni(M.col(236, 34, 24), 0.05), 16, 16)
    n('opale', M.uni(M.col(255, 238, 204), 0.04), 32, 32)
    n('opale_morte', M.uni(M.col(182, 170, 142), 0.12), 32, 32)


def anneau(m, cx, cy, dx, dy, z, rint, larg, sw, sens=1, prof=None, axe='z', r2=None, **k):
    """Cadre à coins ronds autour d'une ouverture (centre, demi-tailles) : face avant et tranche intérieure jusqu'à prof."""
    def arc(ax, ay, r):
        p = []
        for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for a in (0, 30, 60, 90):
                b = np.radians(a0 + a); p.append((cx + sx * (ax - r) + r * np.cos(b), cy + sy * (ay - r) + r * np.sin(b)))
        return p
    pi, pe = arc(dx, dy, rint), arc(dx + larg, dy + larg, r2 if r2 is not None else rint * 0.6)
    def P(p, zz): return (p[0], p[1], zz) if axe == 'z' else (zz, p[1], p[0])
    n = len(pi)
    direct = (sens > 0) == (axe == 'z')
    for i in range(n):
        j = (i + 1) % n
        q = [P(pi[i], z), P(pe[i], z), P(pe[j], z), P(pi[j], z)]
        uv = [[(i % 4) / 4, 1], [(i % 4) / 4, 0], [(i % 4) / 4 + 0.25, 0], [(i % 4) / 4 + 0.25, 1]]
        m.quad(q if direct else q[::-1], sw=sw, uv=uv if direct else uv[::-1], **k)
        if prof is not None:
            q = [P(pi[i], z), P(pi[j], z), P(pi[j], prof), P(pi[i], prof)]
            m.quad(q if direct else q[::-1], sw=sw, ton=(0.72, 0.72, 0.72), **k)


def trou(m, il, x0, y0, x1, y1, a0, b0, a1, b1, z, st, sens=1, axe='z', **k):
    """Rectangle percé : quatre trapèzes autour de l'ouverture (a0, b0)-(a1, b1)."""
    E, I = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    def P(p): return (p[0], p[1], z) if axe == 'z' else (z, p[1], p[0])
    direct = (sens > 0) == (axe == 'z')
    for i in range(4):
        j = (i + 1) % 4
        c = [E[i], E[j], I[j], I[i]]
        if not direct: c = c[::-1]
        m.quad([P(p) for p in c], il=il, st=[st(*p) for p in c], **k)


def flancs(m, at, x1=VL, avant=None, at_nez=None):
    """Les deux flancs : sept travées (deux images) et les bouts. avant : (portes, baies) du bout avant de la motrice."""
    ys = (Y0, YG); H = YG - Y0
    for c in (1, -1):
        z = VW * c
        for i, f in enumerate(FEN):
            roues = tuple(r - f for r in (-8.0, 8.0) if abs(r - f) < 2.6); cle = 'flanc_%s' % ('r' if roues and f > 0 else 'l' if roues else 'a')
            il = at.ilot(2.0, H, M.flanc_travee, cle=cle, dens=128, cx=f, roues=roues, g=3 + 7 * (i % 2))
            grille_pan(m, il, c, z, f - 1, f + 1, ys, [(f - FD, f + FD, FY0, FY1)], lambda x, y: (x - f + 1, YG - y)); il.fini = True
            baie_dehors(m, f, FD, c)
        for s in (1, -1):
            por, baies, long, cle = [(PX0, PX1)], [], VL - 7, 'flanc_bout'
            if s > 0 and avant: por, baies, long, cle = avant[0], avant[1], 4.2, 'flanc_nez'
            p = por[0]; nez = s > 0 and avant
            if nez: m.groupe('caisse_av', genre='dehors')
            il = (at_nez if nez else at).ilot(long, H, M.flanc_bout, cle=cle, dens=112, porte=(p[0] - 7, p[1] - 7), coutures=(0.0, 1.35, 3.80) if s < 0 or not avant else (0.0, 1.35, 3.30), fen=[(a - d - 7, a + d - 7, FY0, FY1) for a, d in baies])
            tr = [(*q, PLANCHER, PORTE_H) for q in por] + [(a - d, a + d, FY0, FY1) for a, d in baies]; b = x1 if s > 0 else VL
            tr = [(t[0] * s, t[1] * s, t[2], t[3]) if s > 0 else (-t[1], -t[0], t[2], t[3]) for t in tr]
            grille_pan(m, il, c, z, min(7 * s, b * s), max(7 * s, b * s), ys, tr, lambda x, y: (abs(x) - 7, YG - y)); il.fini = True
            for q in por: porte_dehors(m, *sorted((q[0] * s, q[1] * s)), c)
            for a, d in baies: baie_dehors(m, a * s, d, c)
            if nez: m.groupe('caisse')
        m.profil([(-VL, YG - 0.045, 2.15 * c), (-VL, YG - 0.045, 2.20 * c), (-VL, YG + 0.03, 2.205 * c), (-VL, YG + 0.03, 2.14 * c)], (1, 0, 0), x1 + VL, sw='alu_b', coupes=3, inverse=c > 0)
        m.quad([(-VL, Y0, 2.02 * c), (x1, Y0, 2.02 * c), (x1, Y0, VW * c), (-VL, Y0, VW * c)][::c], sw='noir')
        enseigne(m, at, c, [('HERALI TRAIN', 0.0, 1.50, 0.34, 3.2, 0.44)])
        for x, y in ((-7.35, 2.75), (7.35, 2.75)): decal(m, at, 'classe', 0.34, 0.46, x, y, c, [('2', 0.17, 0.23, 0.36, 'etroit', 0)], M.BORDEAUX, False)
        decal(m, at, 'matricule', 0.62, 0.17, -6.0 * c, 1.22, c, [('HT 2047', 0.31, 0.085, 0.105, 'etroit', 0.06)], M.FILET, False)
        decal(m, at, 'places', 0.72, 0.17, 6.0 * c, 1.22, c, [('42 PLACES', 0.36, 0.085, 0.085, 'etroit', 0.06)], M.FILET, False)


def toiture(m, at, x1=VL, x0=-VL, aerateurs=(-9.6, -6.6, -3.9, -1.3, 1.3, 3.9, 6.6, 9.6)):
    """Toit par travées de 1,85 bloc (trois images), aspirateurs, conduites."""
    p = [np.array([0, y, z]) for z, y in TOIT]; L = sum(np.linalg.norm(p[i + 1] - p[i]) for i in range(len(p) - 1)); pas_t = 1.85
    n = int(np.ceil((x1 - x0) / pas_t - 1e-6))
    for i in range(n):
        a, b = x0 + i * pas_t, min(x0 + (i + 1) * pas_t, x1)
        il = at.ilot(pas_t, L, M.toit, cle='toit_%d' % (i % 3), dens=72, cx=a + pas_t / 2, joints=(-0.925, 0.0))
        for c in (1, -1): m.profil([(a, y, z * c) for z, y in TOIT], (1, 0, 0), b - a, il=il, lisse=True, inverse=c > 0)
        il.fini = True
    for x in aerateurs:
        if x > x1 - 0.6: continue
        pr = [(-0.30, 4.96), (-0.26, 5.12), (-0.12, 5.19), (0.12, 5.19), (0.26, 5.12), (0.30, 4.96)]
        m.profil([(x - 0.32, y, z) for z, y in pr], (1, 0, 0), 0.64, sw='gris', lisse=True)
        for s, xx in ((-1, x - 0.32), (1, x + 0.32)):
            pp = [(xx, y, z) for z, y in pr]; m.disque_pts(pp[::-1] if s < 0 else pp, 'noir')
    for z in (-1.15, 1.15): m.boite(x0 + 0.4, 4.90, z - 0.03, x1 - 0.4, 4.955, z + 0.03, 'gris', sans='yxX')


def _haut(z, prof):
    zs, ys = [p[0] for p in prof][::-1], [p[1] for p in prof][::-1]
    return float(np.interp(abs(z), zs, ys))


def paroi_bout(m, il, x, sens, prof, y0, porte=True, zmax=None, larg=None, **k):
    """Paroi en travers (bout de caisse ou cloison) sous l'arc du profil, passage au milieu."""
    zmax = zmax or prof[0][0]; zs = sorted({0.0, BOUT, *[p[0] for p in prof if p[0] > BOUT]})
    H = max(p[1] for p in prof)
    st = lambda z, y: ((z if sens > 0 else -z) + zmax, H - y)
    for c in (1, -1):
        for i in range(len(zs) - 1):
            a, b = zs[i] * c, zs[i + 1] * c
            bas = PASSAGE_H if porte and zs[i] < BOUT - 1e-6 else y0
            q = [(a, bas), (b, bas), (b, _haut(b, prof)), (a, _haut(a, prof))]
            if (c > 0) == (sens > 0): q = q[::-1]
            m.quad([(x, y, z) for z, y in q], il=il, st=[st(*p) for p in q], **k)


def bouts(m, at, avant=True, arriere=True):
    il = at.ilot(2 * VW, 5.0 - Y0, M.bout, cle='bout')
    for s, oui in ((1, avant), (-1, arriere)):
        if not oui: continue
        x = VL * s
        paroi_bout(m, il, x, s, TOIT, Y0)
        # tranche du passage, traverse de tête, tampons, attelage, conduites
        for z in (BOUT, -BOUT):
            q = [(x, PLANCHER, z), (x - 0.06 * s, PLANCHER, z), (x - 0.06 * s, PASSAGE_H, z), (x, PASSAGE_H, z)]
            m.quad(q if (z > 0) == (s < 0) else q[::-1], sw='noir')
        m.boite(min(x, x + 0.22 * s), 0.78, -1.80, max(x, x + 0.22 * s), 1.17, 1.80, 'noir', sans='x' if s > 0 else 'X')
        for z in (-1.14, 1.14):
            m.tour((x + 0.22 * s, 0.98, z), (s, 0, 0), [(0.13, 0), (0.13, 0.10), (0.085, 0.11), (0.085, 0.19), (0.235, 0.195), (0.235, 0.235), (0.0, 0.265)], 'acier', 10)
        m.boite(min(x + 0.20 * s, x + 0.48 * s), 0.84, -0.09, max(x + 0.20 * s, x + 0.48 * s), 0.97, 0.09, 'noir')
        m.boite(min(x + 0.40 * s, x + 0.52 * s), 0.86, -0.13, max(x + 0.40 * s, x + 0.52 * s), 1.02, 0.13, 'acier')
        for z in (-0.52, 0.46):
            m.tube([(x + 0.2 * s, 0.90, z), (x + 0.34 * s, 0.84, z), (x + 0.38 * s, 0.62, z * 0.9), (x + 0.30 * s, 0.50, z * 0.7)], 0.035, 'caoutchouc', 5)
        # échelle, marchepieds d'attelage, prise
        for z in (1.62, 1.92): m.boite(min(x, x + 0.05 * s), 1.25, z - 0.018, max(x, x + 0.05 * s), 4.05, z + 0.018, 'noir_b', sans='x' if s > 0 else 'X')
        for y in np.arange(1.45, 4.0, 0.34): m.boite(min(x + 0.03 * s, x + 0.055 * s), y, 1.62, max(x + 0.03 * s, x + 0.055 * s), y + 0.028, 1.92, 'noir_b', sans='zZ')
        m.boite(min(x, x + 0.10 * s), 1.42, -1.78, max(x, x + 0.10 * s), 1.70, -1.42, 'gris', sans='x' if s > 0 else 'X')
        for z in (-1.60, 1.35):                                                  # lanternes de queue (boîtiers)
            m.boite(min(x, x + 0.05 * s), 1.86, z - 0.13, max(x, x + 0.05 * s), 2.16, z + 0.13, 'noir', sans='x' if s > 0 else 'X')


def soufflets(m, at):
    """Cadres de caoutchouc autour des passages (le tube entre deux voitures est dessiné par le jeu)."""
    for nom, s in (('soufflet_av', 1), ('soufflet_ar', -1)):
        m.groupe(nom)
        x0, x1 = VL * s, (VL + 0.14) * s
        for a in range(2):
            u, v = x0 + (x1 - x0) * a / 2, x0 + (x1 - x0) * (a + 1) / 2
            for (z0, y0, z1, y1) in ((-1.12, 0.96, -0.80, 4.06), (0.80, 0.96, 1.12, 4.06), (-0.80, 3.76, 0.80, 4.06), (-0.80, 0.96, 0.80, 1.10)):
                e = 0.03 * a
                m.boite(min(u, v), y0 + e, z0 + e, max(u, v), y1 - e, z1 - e, 'caoutchouc', sans='x' if s > 0 else 'X')


def porte_laterale(m, at, num, at2=None, x0=8.68, x1=10.5, glis=1.84, cle='porte_ext'):
    """Porte louvoyante : même cadre qu'avant (x 8,68 à 10,5, y 1,12 à 3,87, contre le flanc)."""
    c, s = (-1 if num % 2 == 0 else 1), (1 if num < 2 else -1)
    a, b = sorted((x0 * s, x1 * s))
    m.groupe('porte_%d' % num, porte=num, gliss=(-glis * s, 0, 0), at=at2)
    L, H = x1 - x0, PORTE_H - PLANCHER
    il = at.ilot(L, H, M.porte_ext, cle=cle)
    ii = at.ilot(L, H, lambda X: M.melange(M.porte_ext_dedans(X), M.NOIR, 0), 'dedans', cle=cle + '_i')
    fx0, fx1, fy0, fy1 = a + 0.27, b - 0.25 if L > 1 else b - 0.15, 2.42, 3.42
    if L < 1: fx0, fx1 = a + 0.17, b - 0.15
    z, zi = 2.165 * c, 2.09 * c
    st = lambda x, y: ((x - a), PORTE_H - y)
    trou(m, il, a, PLANCHER, b, PORTE_H, fx0, fy0, fx1, fy1, z, st, c)
    m.genre = 'dedans'
    trou(m, ii, a, PLANCHER, b, PORTE_H, fx0, fy0, fx1, fy1, zi, st, -c)
    m.genre = 'dehors'
    for x, sg in ((a, -1), (b, 1)):
        q = [(x, PLANCHER, zi), (x, PLANCHER, z), (x, PORTE_H, z), (x, PORTE_H, zi)]
        m.quad(q if (sg < 0) == (c > 0) else q[::-1], sw='caoutchouc')
    q = [(a, PORTE_H, z), (b, PORTE_H, z), (b, PORTE_H, zi), (a, PORTE_H, zi)]; m.quad(q if c > 0 else q[::-1], sw='noir')
    anneau(m, (fx0 + fx1) / 2, (fy0 + fy1) / 2, (fx1 - fx0) / 2 - 0.02, (fy1 - fy0) / 2 - 0.02, z + 0.012 * c, 0.10, 0.045, 'alu', c, prof=zi)
    xh = b - 0.13 if s < 0 else a + 0.13
    m.tube([(xh, 1.95, z), (xh, 1.97, z + 0.045 * c), (xh, 2.32, z + 0.045 * c), (xh, 2.34, z)], 0.014, 'chrome', 5)
    m.groupe('porte_%d_v' % num, VERRE, num, (-glis * s, 0, 0), at=at2)
    iv = at.ilot(1.4, 1.3, M.verre, 'sans', dens=48, cle='verre_0', graine=0)
    q = [(fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1)]
    m.quad([(x, y, 2.13 * c) for x, y in q], il=iv, st=[(x - fx0, fy1 - y) for x, y in q])


def porte_double(m, at, num, x, at2=None, dedans=False, plein=False, cle='porte_int'):
    """Porte intérieure à deux battants : num (100 bout avant, 101 bout arrière, 104 et 105 cloisons), à x."""
    H = PASSAGE_H - PLANCHER; e = 0.024 if dedans else 0.028
    for bat, (z0, z1, g) in (('', (-0.75, 0.0, -0.79)), ('b', (0.0, 0.75, 0.79))):
        m.groupe('porte_%d%s' % (num, bat), INTERIEUR if dedans else OPAQUE, num, (0, 0, g), genre='dedans', at=at2)
        il = at.ilot(0.75, H, M.porte_int, 'dedans', cle=cle)
        fz0, fz1, fy0, fy1 = z0 + 0.10, z1 - 0.10, (2.57 if plein else 2.07), (3.07 if plein else 3.27)
        for sens in (1, -1):
            xx = x + e * sens
            st = (lambda z, y: (z1 - z, PASSAGE_H - y)) if sens > 0 else (lambda z, y: (z - z0, PASSAGE_H - y))
            trou(m, il, z0, PLANCHER, z1, PASSAGE_H, fz0, fy0, fz1, fy1, xx, st, sens, 'x')
            for (za, ya, zb, yb) in ((fz0, fy0, fz1, fy0), (fz1, fy0, fz1, fy1), (fz1, fy1, fz0, fy1), (fz0, fy1, fz0, fy0)):   # tranche de la vitre
                q = [(xx, ya, za), (xx, yb, zb), (x, yb, zb), (x, ya, za)]
                m.quad(q if sens > 0 else q[::-1], sw='laiton')
            zp = z0 + 0.05 if z0 >= 0 else z1 - 0.05
            m.boite(min(xx, xx + 0.03 * sens), 2.0, zp - 0.012, max(xx, xx + 0.03 * sens), 2.42, zp + 0.012, 'laiton', sans='x' if sens > 0 else 'X')
        z = 0.0
        q = [(x - e, PLANCHER, z), (x + e, PLANCHER, z), (x + e, PASSAGE_H, z), (x - e, PASSAGE_H, z)]
        m.quad(q if z0 >= 0 else q[::-1], sw='caoutchouc')
        m.groupe('porte_%d%s_v' % (num, bat), VERRE, num, (0, 0, g), at=at2)
        iv = at.ilot(1.4, 1.3, M.verre, 'sans', dens=48, cle='verre_0', graine=0)
        q = [(fz0, fy0), (fz1, fy0), (fz1, fy1), (fz0, fy1)]
        m.quad([(x, y, zz) for zz, y in q], il=iv, st=[(a - fz0, fy1 - y) for a, y in q])


def dessous(m, at, x1=VL, equipe=True):
    """Châssis : longerons, caissons, réservoirs, conduites, timonerie."""
    il = at.ilot(6.0, 2.0, M.chassis, cle='dessous', dens=32)
    for i in range(4):
        a, b = -VL + i * (VL + x1) / 4, -VL + (i + 1) * (VL + x1) / 4
        for c in (1, -1):
            q = [(a, 0.93, 0), (b, 0.93, 0), (b, 0.93, 2.10 * c), (a, 0.93, 2.10 * c)]
            m.quad(q if c > 0 else q[::-1], il=il, st=[(0, 0), (6, 0), (6, 2), (0, 2)][::c])
    for c in (1, -1):                                                            # longerons en I
        for z0, z1, y0, y1 in ((1.05, 1.12, 0.62, 0.93), (0.98, 1.19, 0.60, 0.635)):
            m.boite(-VL + 0.2, y0, min(z0 * c, z1 * c), x1 - 0.2, y1, max(z0 * c, z1 * c), 'noir_b', sans='xX')
    ib = at.ilot(1.6, 0.46, M.coffre, cle='coffre')
    def coffre(xa, xb, c, z=1.98, y0=0.40, y1=0.86, p=0.75):
        q = [(xa, y0), (xb, y0), (xb, y1), (xa, y1)][::c]
        m.quad([(x, y, z * c) for x, y in q], il=ib, st=[((x - xa) / (xb - xa) * 1.6, (y1 - y) / (y1 - y0) * 0.46) for x, y in q])
        m.boite(xa, y0, min(z * c, (z - p) * c), xb, y1, max(z * c, (z - p) * c), 'noir', sans='Z' if c > 0 else 'z')
    coffre(-4.6, -2.95, 1); coffre(-2.75, -1.1, 1); coffre(1.2, 2.8, -1); coffre(2.95, 4.55, -1); coffre(3.4, 4.9, 1, y0=0.48)
    m.tour((-4.4, 0.60, -1.45), (1, 0, 0), [(0, 0), (0.16, 0.03), (0.23, 0.10), (0.23, 1.75), (0.16, 1.82), (0, 1.85)], 'gris', 10)     # réservoirs d'air
    m.tour((-2.3, 0.60, -1.45), (1, 0, 0), [(0, 0), (0.16, 0.03), (0.23, 0.10), (0.23, 1.45), (0.16, 1.52), (0, 1.55)], 'gris', 10)
    for x in (-4.0, -3.0, -2.0, -1.1): m.boite(x, 0.36, -1.69, x + 0.05, 0.92, -1.21, 'noir_b', sans='Yy')
    m.tour((0.6, 0.66, 1.2), (0, 0, 1), [(0, -0.35), (0.18, -0.33), (0.24, -0.28), (0.24, 0.28), (0.18, 0.33), (0, 0.35)], 'noir', 10)      # dynamo
    m.tour((5.6, 0.62, 0.9), (1, 0, 0), [(0, -0.4), (0.15, -0.38), (0.15, 0.32), (0.06, 0.4), (0.03, 0.9)], 'acier', 8)                    # cylindre de frein
    for z, y, r in ((0.62, 0.74, 0.030), (0.72, 0.80, 0.020), (-0.62, 0.74, 0.030), (-0.52, 0.83, 0.018), (0.0, 0.70, 0.026)):
        m.tube([(-VL + 0.3, y, z), (0, y, z), (x1 - 0.3, y, z)], r, 'noir_b', 4)
    for x in (-5.6, -0.2, 5.2): m.boite(x, 0.70, -2.0, x + 0.10, 0.93, 2.0, 'noir_b', sans='Y')


def feux_arriere(m):
    m.groupe('feux', LUMIERE)
    for z in (-1.60, 1.35):
        m.tour((-VL - 0.05, 2.02, z), (-1, 0, 0), [(0.085, 0), (0.075, 0.03), (0.0, 0.045)], 'rouge_feu', 8)


def grille_pan(m, il, c, z, xa, xb, ys, trous, st, dehors=True, **k):
    """Panneau vertical (plan z) percé de rectangles : trous = [(x0, x1, y0, y1)] ; st(x, y) : place dans l'îlot."""
    xs = sorted({xa, xb, *[q for t in trous for q in t[:2] if xa < q < xb]})
    for a, b in zip(xs[:-1], xs[1:]):
        mi = (a + b) / 2; t = [q for q in trous if q[0] < mi < q[1]]
        yy = sorted({ys[0], ys[-1], *[q for r in t for q in r[2:]]})
        for y, w in zip(yy[:-1], yy[1:]):
            if any(r[2] < (y + w) / 2 < r[3] for r in t): continue
            q = [(a, y), (b, y), (b, w), (a, w)]
            if (c > 0) != dehors: q = q[::-1]
            m.quad([(p[0], p[1], z) for p in q], il=il, st=[st(*p) for p in q], **k)


def baie_dehors(m, f, d, c, z=VW):
    """Cadre d'aluminium à coins ronds, joint, barre du vasistas."""
    anneau(m, f, (FY0 + FY1) / 2, d - 0.02, 0.63, (z + 0.022) * c, 0.13, 0.05, 'alu', c, prof=2.10 * c)
    if d == FD: m.boite(f - 0.69, 2.955, min(2.13 * c, 2.165 * c), f + 0.69, 2.995, max(2.13 * c, 2.165 * c), 'alu_b', sans='xX' + ('z' if c > 0 else 'Z'))


def porte_dehors(m, p, q, c):
    """Tranche, larmier, marchepied et main courante d'une porte latérale de p à q."""
    for a, s in ((p, 1), (q, -1)):
        m.quad([(a, PLANCHER, 2.15 * c), (a, PLANCHER, 2.07 * c), (a, PORTE_H, 2.07 * c), (a, PORTE_H, 2.15 * c)][::s * c], sw='gris')
    m.quad([(p, PORTE_H, 2.07 * c), (q, PORTE_H, 2.07 * c), (q, PORTE_H, 2.15 * c), (p, PORTE_H, 2.15 * c)][::c], sw='gris')
    m.boite(p - 0.03, PORTE_H + 0.03, min(2.15 * c, 2.20 * c), q + 0.03, PORTE_H + 0.075, max(2.15 * c, 2.20 * c), 'alu_b', sans='z' if c > 0 else 'Z')
    if q - p > 1:
        m.boite(p - 0.02, 0.60, min(1.98 * c, 2.30 * c), q + 0.02, 0.635, max(1.98 * c, 2.30 * c), 'strie')
        m.boite(p + 0.05, 0.86, min(2.05 * c, 2.24 * c), q - 0.05, 0.89, max(2.05 * c, 2.24 * c), 'strie')
        for x in (p + 0.05, q - 0.10): m.boite(x, 0.63, min(2.02 * c, 2.08 * c), x + 0.05, 0.90, max(2.02 * c, 2.08 * c), 'noir')
    x = q + 0.11 if p > 0 else p - 0.11
    m.tube([(x, 1.42, 2.15 * c), (x, 1.46, 2.225 * c), (x, 3.28, 2.225 * c), (x, 3.32, 2.15 * c)], 0.017, 'chrome', 6)


def decal(m, at, cle, L, H, x, y, c, mots, coul, ombre, dens=176, z=VW + 0.0115):
    il = at.ilot(L, H, M.lettrage(mots, coul, ombre), cle='lettres_' + cle, dens=dens)
    q = [(x - L / 2 * c, y - H / 2), (x + L / 2 * c, y - H / 2), (x + L / 2 * c, y + H / 2), (x - L / 2 * c, y + H / 2)]
    m.quad([(a, b, z * c) for a, b in q], il=il, st=[(0, H), (L, H), (L, 0), (0, 0)], ombre=False); il.fini = True


def enseigne(m, at, c, noms, z=VW + 0.0115):
    for mot, x, y, h, L, H in noms: decal(m, at, mot, L, H, x, y, c, [(mot, L / 2, H / 2, h, 'etroit', 0.10)], M.FILET, True, 144, z)
