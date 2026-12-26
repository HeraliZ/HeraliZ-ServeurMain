"""Casques remodelés (24/12, 2e direction) : matériel réel, coques rondes à 16 pans, bords ourlés, accessoires à leur place."""
import numpy as np
from coupe import *
import matieres as mt
from matieres import M, hx, lisse
import monter as mo

def point(t, y, a, bf, bb, pw):
    """Point d'un anneau : t en degrés, 0 devant, + vers la gauche du porteur ; superellipse d'exposant pw."""
    r = math.radians(t); s, c = math.sin(r), math.cos(r); b = bf if c > 0 else bb; k = (abs(s / a) ** pw + abs(c / b) ** pw) ** (-1 / pw); return np.array((k * s, y, -k * c))
def interp(tab, t):
    """Valeur le long du tour : tab = [(angle, valeur)] de 0 à 180, symétrique."""
    x = abs(((t + 180) % 360) - 180); A, B = zip(*tab); return float(np.interp(x, A, B))
def lisse_tab(tab, t):
    """Même chose, mais en courbe douce (cosinus entre les points)."""
    x = abs(((t + 180) % 360) - 180)
    for (a, u), (b, v) in zip(tab, tab[1:]):
        if a <= x <= b: k = (1 - math.cos(math.pi * (x - a) / max(b - a, 1e-6))) / 2; return u + (v - u) * k
    return tab[-1][1]
class Coque:
    """Coque de révolution déformée. rangs : [(y ou table du tour, a, bf, bb, exposant)] du sommet vers le bord ; angles : bords des pans."""
    def __init__(s, p, nom, rangs, n=16, angles=None, lisse_=None, sommet=None):
        s.p, s.nom, s.R = p, nom, rangs; s.t = angles or [-180 + i * 360 / n for i in range(n + 1)]; s.lisse = lisse_ or nom; s.sommet = sommet
        s.ferme = angles is None
    def pt(s, j, t, e=0.0):
        y, a, bf, bb, pw = s.R[j]; y = lisse_tab(y, t) if isinstance(y, (list, tuple)) else y; return point(t, y, a + e, bf + e, bb + e, pw)
    def poser(s, mat, rangs=None, pans=None, sauf=None, **k):
        """Facettes ; mat : nom ou fonction (rang, pan, angle du milieu) -> nom ou None."""
        T = s.t; k.setdefault("dev", .9); k.setdefault("prof", .5)
        ref = max(range(len(s.R)), key=lambda j: s.R[j][1]); U = [0.0]
        for a, b in zip(T, T[1:]): U.append(U[-1] + float(np.linalg.norm(s.pt(ref, b) - s.pt(ref, a))))
        for j in range(len(s.R) - 1):
            if rangs is not None and j not in rangs: continue
            for i in range(len(T) - 1):
                m = mat(j, i, (T[i] + T[i + 1]) / 2) if callable(mat) else mat
                if m is None or (pans is not None and i not in pans): continue
                a, b, c, d = s.pt(j, T[i]), s.pt(j, T[i + 1]), s.pt(j + 1, T[i + 1]), s.pt(j + 1, T[i]); v0 = -(a[1] + b[1]) / 2; v1 = -(c[1] + d[1]) / 2
                s.p.F(f"{s.nom}_{j}_{i}", [a, b, c, d], m, uc=[(U[i], a[1]), (U[i + 1], b[1]), (U[i + 1], c[1]), (U[i], d[1])], lisse=s.lisse, **k)
        if s.sommet is not None and s.ferme: s.p.couvercle(s.nom + "_sommet", [s.pt(0, t) for t in T[:-1]], s.sommet, 1, lisse=s.lisse, dev=k["dev"], prof=k["prof"])
    def bord(s, j, larg, mat, e0=0.0, dy=.0, nom=None, pans=None, sens=1, **k):
        """Ourlet : tranche entre le bord extérieur et un bord rentré de larg."""
        T = s.t
        for i in range(len(T) - 1):
            if pans is not None and i not in pans: continue
            a, b = s.pt(j, T[i], e0), s.pt(j, T[i + 1], e0); c, d = s.pt(j, T[i + 1], -larg) + (0, dy, 0), s.pt(j, T[i], -larg) + (0, dy, 0); q = [a, b, c, d] if sens > 0 else [b, a, d, c]
            s.p.F(f"{nom or s.nom + '_ourlet'}_{i}", q, mat, lisse=None, dev=.2, prof=.3, dens=.5, nu=True, **k)
    def jonc(s, j, r, mat, e=0.0, t0=-180, t1=180, pas=9, dy=0.0):
        """Jonc (caoutchouc, passepoil) le long d'un rang."""
        T = np.arange(t0, t1 + .1, pas)
        for a, b in zip(T, T[1:]):
            A, B = s.pt(j, a, e) + (0, dy, 0), s.pt(j, b, e) + (0, dy, 0); d = norm(B - A); x = norm(np.cross(d, (.1, 1.0, .1))); s.p.cyl((A + B) / 2, r, np.linalg.norm(B - A) / 2 + r * .3, mat, R=np.stack([x, d, np.cross(x, d)], 1), r=r * .6)
    def surf(s, t, y, e=0.0):
        """Point et normale de la coque à l'angle t et à la hauteur y."""
        for j in range(len(s.R) - 1):
            a, b = s.pt(j, t), s.pt(j + 1, t)
            if min(a[1], b[1]) - 1e-6 <= y <= max(a[1], b[1]) + 1e-6 and abs(a[1] - b[1]) > 1e-6:
                k = (y - a[1]) / (b[1] - a[1]); q = a + (b - a) * k; u = s.pt(j, t + 2) - s.pt(j, t - 2) + s.pt(j + 1, t + 2) - s.pt(j + 1, t - 2); n = norm(-np.cross(u, b - a)); n = n if n @ (q * (1, 0, 1) + (0, -.01, 0)) > 0 else -n; return q + n * e, n
        raise SystemExit(f"{s.nom} : pas de coque à {t}° {y}")
    def pose(s, t, y, e=0.0, tourne=0.0): q, n = s.surf(t, y, e); return q, repere(n) @ rot(0, 0, tourne)
    def tour(s, y, t0=-180, t1=180, e=0.0):
        """Ligne posée exactement sur les facettes, à hauteur constante."""
        return [s.surf(t, y, e)[0] for t in sorted({t0, t1, *[x for x in s.t if t0 < x < t1]})]
    def ligne(s, pts, e=0.0): return [s.surf(t, y, e)[0] for t, y in pts]

def mats(**k):
    peint = lambda c1, c2, **q: M(mt.melange(c1, c2, 1.6), **{**dict(usure=.30, uc=None, ulum=1.5, seuil=.05, grain=.030, tache=.004, crasse=.30, cc="#0d0d0e", brillant=.13, dur=9, relief=.9, aretes=0), **q})
    d = dict(noir_mat=peint("#44474d", "#474a50"), noir_dur=peint("#303338", "#33363b", brillant=.18, dur=16), gomme_n=M(mt.uni("#1c1d1f"), usure=.15, grain=.02, brillant=.10, dur=10), housse_n=M(mt.uni("#3a3c40"), usure=.1, grain=.05, tache=.03, crasse=.35),
             matelas_n=M(mt.uni("#43464b"), usure=.08, grain=.05, tache=.02, crasse=.35), sangle_n=M(mt.uni("#2b2c2e"), usure=.2, grain=.05), vis_=M(mt.uni("#565b61"), usure=.4, uc="#8d949b", brillant=.3, dur=20), plast=peint("#2f3135", "#323438", brillant=.2, dur=18),
             verre=M(mt.uni("#1b2226"), usure=0, crasse=0, relief=0, alpha=.42), verre_clair=M(mt.uni("#20282b"), usure=0, crasse=0, relief=0, alpha=.26))
    d.update(k); return d
def vitre(teinte=(.10, .13, .145), a0=.40, haut=.12, reflet=((-2.4, .85, .30), (-.55, .28, .20)), pente=.55, y0=-5, y1=-1, bord=.35):
    """Verre : teinte légère, un seul reflet doux en biais, bords un peu plus sombres. Renvoie la fonction de peinture d'une facette."""
    def f(P):
        t = np.clip((P[:, 1] - y0) / (y1 - y0), 0, 1); s = P[:, 0] + (P[:, 1] - (y0 + y1) / 2) * pente; r = np.zeros(len(P))
        for c, l, k in reflet: r = np.maximum(r, k * np.exp(-((s - c) / l) ** 4))
        r = r * (1 - .35 * t); c = np.array(teinte)[None] * (1.25 - .35 * t)[:, None]; c = c * (1 - r)[:, None] + np.array([.86, .91, .95])[None] * r[:, None]; b = np.exp(-(t / .10) ** 2) + np.exp(-((1 - t) / .10) ** 2); return c, np.clip(a0 + bord * b * .5 + r * .55 + haut * (1 - t), 0, .92)
    return f
def verrer(t, f):
    """Peint les facettes de verre d'après leur place dans l'espace."""
    def g(fa):
        def peint(c, q, w, h):
            s, v = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h); P = mo.coins(fa, s.ravel(), v.ravel())[:, :3]; co, al = f(P); return co.reshape(h, w, 3), al.reshape(h, w)
        return peint
    for p in t.pieces.values():
        for fa in p.f:
            if fa.mat.startswith("verre"): fa.peint = g(fa); fa.nu = True

# ------------------------------------------------------------------------------------------------ Titan A : casque d'assaut lourd (type Altyn / Maska)
def titan_a(t):
    p = t.piece("head", cache_cheveux=True).sur("head")
    bas = [(0, -5.75), (40, -5.6), (62, -3.6), (80, -1.35), (110, -.75), (180, -.55)]; mi = [(0, -6.6), (45, -6.5), (80, -5.2), (180, -4.9)]
    C = Coque(p, "coque", [(-10.15, 1.70, 1.75, 1.85, 2.0), (-9.78, 3.30, 3.35, 3.50, 2.2), (-9.10, 4.38, 4.42, 4.60, 2.9), (-8.15, 4.92, 5.0, 5.18, 4.6), (mi, 5.14, 5.2, 5.42, 4.1), (bas, 5.12, 5.2, 5.32, 3.7)], sommet="noir_mat"); C.poser("noir_mat"); C.bord(5, .5, "gomme_n"); C.jonc(5, .17, "gomme_n", dy=-.10)
    # visière pare-balles : une seule plaque bombée, du front au menton, vitre épaisse dans un cadre boulonné
    A = [-72, -58, -45, -30, -15, 0, 15, 30, 45, 58, 72]; hv = [(0, -7.15), (45, -7.0), (72, -6.4)]; bv = [(0, .95), (30, .80), (57, -.15), (72, -1.5)]; ch = [(0, -.55), (40, -.75), (72, -2.4)]
    V = Coque(p, "visiere", [(hv, 5.42, 5.42, 5.4, 3.2), (-5.35, 5.62, 5.80, 5.4, 3.0), (-2.75, 5.62, 5.90, 5.4, 2.9), (ch, 5.52, 5.72, 5.4, 2.8), (bv, 5.10, 5.02, 5.0, 2.7)], angles=A)
    V.poser(lambda j, i, m: "verre" if j == 1 and abs(m) < 45 else "noir_mat"); 
    for j, s in ((0, -1), (4, 1)): V.bord(j, .42, "noir_dur", nom=f"vtr{j}", sens=s)
    for i, a in ((0, -72), (1, 72)):
        for j in range(4): q0, q1 = V.pt(j, a), V.pt(j + 1, a); r0, r1 = V.pt(j, a, -.42), V.pt(j + 1, a, -.42); q = [r0, q0, q1, r1] if a < 0 else [q0, r0, r1, q1]; p.F(f"vfl{i}_{j}", q, "noir_dur", dev=.2, nu=True, dens=.5)
    # cadre de la vitre : épais, arrondi, huit boulons
    for y, sg in ((-5.35, -1), (-2.75, 1)):
        m, c = V.surf(0, y + sg * .02)[0], V.surf(44, y + sg * .02)[0]; dz, x = c[2] - m[2], c[0]; Rb = (x * x + dz * dz) / (2 * dz); an = math.asin(min(1, x / Rb)); p.cintre((0, y + sg * .30, m[2] - .10), (Rb * an + .32, .34, .27), .15, Rb, "noir_dur", k=.10)
    for a in (-44, 44):
        q, n = V.surf(a, -4.05, .10); q0, q1 = V.surf(a, -5.5)[0], V.surf(a, -2.6)[0]; d = norm(q1 - q0); p.boite(q, (.40, 1.72, .27), .14, "noir_dur", k=.10, R=np.stack([np.cross(d, -n), d, -n], 1))
    for a in (-36, -12, 12, 36):
        for y in (-5.68, -2.42): q, R = V.pose(a, y, .36); p.ell(q, (.15, .15, .10), "vis_", R=R)
    # renfort du menton : deux rainures sobres
    for y in (-1.55, -.75): p.couture(V.tour(y, -34, 34), .075, None)
    # charnières latérales
    for s in (-1, 1):
        q, n = C.surf(s * 84, -5.35, .05); R = repere(n); d = np.array((-s, 0, 0.0)); c = q - R[:, 2] * -.0; ax = n; b = q + n * .62; p.tube("charniere", q - n * .15, b, 1.12, "noir_dur", n=8, bouts="b", detail=False, arrondi=.18, dev=.3); X = norm(np.cross(ax, (0, 1.0, 0))); Rr = np.stack([X, ax, np.cross(X, ax)], 1)
        p.cyl(b + n * .02, .56, .10, "plast", R=Rr, r=.06); p.boite(b + n * .08, (.42, .08, .10), .05, "vis_", R=Rr); arm = V.surf(s * 70, -5.0, .16)[0]; m = (b * .55 + arm * .45); d2 = norm(arm - q); nn = norm(n - d2 * (n @ d2)); p.pave("bras", (q + n * .30 + arm) / 2, (.62, np.linalg.norm(arm - q) / 2, .20), "noir_dur", r=.16, R=np.stack([np.cross(d2, -nn), d2, -nn], 1), faces="av d g", detail=False)
    # couture de la coque, petite platine arrière
    q, R = C.pose(180, -2.6, .06); p.boite(q, (1.15, .62, .16), .12, "noir_dur", R=R); p.boite(q + R @ np.array((0, .02, -.14)), (.80, .10, .08), .05, None, R=R, op="-")
    collier(p, "matelas_n", 4.85, 5.15, 5.35, y0=-.75, y1=1.75); return p
def collier(p, mat, a0, bf, bb, y0=-.7, y1=1.7, n=12, gonfle=.55, e=1.0):
    """Collier matelassé : deux boudins doux autour du cou."""
    ym = (y0 + y1) / 2; h = (y1 - y0) / 2; R = [(y0, a0 - .35, bf - .35, bb - .35, 2.6), (y0 + h * .35, a0 + gonfle * .8, bf + gonfle * .8, bb + gonfle * .8, 2.6), (ym, a0 + gonfle * .55, bf + gonfle * .55, bb + gonfle * .55, 2.6), (ym + h * .55, a0 + gonfle * .9, bf + gonfle * .9, bb + gonfle * .9, 2.6), (y1, a0 - .1, bf - .1, bb - .1, 2.6)]
    K = Coque(p, "collier", R, n=n); K.poser(mat, dev=.4); p.couture(K.tour(ym), .15, None)
    for a in K.t[:-1]: p.couture(K.ligne([(a, y) for y in np.linspace(y0 + .15, y1 - .15, 7)], .0), .07, None)
    return K

# ------------------------------------------------------------------------------------------------ Titan B : casque de déminage moderne
def titan_b(t):
    p = t.piece("head", cache_cheveux=True).sur("head"); T = [-180, -157.5, -135, -112.5, -92, -75, -60, -45, -22.5, 0, 22.5, 45, 60, 75, 92, 112.5, 135, 157.5, 180]
    h1, h2 = [(0, -7.35), (58, -7.15), (92, -6.9), (180, -6.9)], [(0, .55), (58, .35), (92, .15), (180, .15)]; m1, m2 = [(0, -5.0), (180, -4.6)], [(0, -2.3), (180, -2.2)]
    C = Coque(p, "coque", [(-10.45, 1.8, 1.8, 1.95, 2.0), (-10.0, 3.55, 3.55, 3.75, 2.2), (-9.15, 4.88, 4.88, 5.12, 3.4), (h1, 5.40, 5.44, 5.74, 4.2), (m1, 5.55, 5.72, 5.95, 3.0), (m2, 5.52, 5.72, 5.9, 2.9), (h2, 5.30, 5.42, 5.6, 2.8), ([(0, 1.35), (58, 1.2), (180, .95)], 5.05, 5.05, 5.35, 2.7)], angles=T, sommet="noir_mat"); C.ferme = True
    vr = lambda m: abs(m) < 60
    C.poser(lambda j, i, m: None if 3 <= j <= 5 and vr(m) else "noir_mat"); C.bord(7, .45, "gomme_n"); C.jonc(7, .15, "gomme_n", dy=-.08)
    # grande visière bombée, d'un seul tenant, dans un cadre épais
    V = Coque(p, "verre", [([(0, -7.2), (60, -7.0)], 5.36, 5.50, 5.5, 3.0), ([(0, -5.4), (60, -5.2)], 5.62, 6.45, 5.5, 2.55), ([(0, -3.2), (60, -3.1)], 5.70, 6.85, 5.5, 2.45), ([(0, -1.1), (60, -1.2)], 5.60, 6.42, 5.5, 2.45), ([(0, .40), (60, .2)], 5.34, 5.50, 5.5, 2.75)], angles=[-60, -45, -22.5, 0, 22.5, 45, 60]); V.poser("verre_clair", dens=.7)
    F_ = lambda y, e: None; ext = .46; lar = .62
    H, B_ = [(a, C.pt(3, a)) for a in (-60, -45, -22.5, 0, 22.5, 45, 60)], [(a, C.pt(6, a)) for a in (-60, -45, -22.5, 0, 22.5, 45, 60)]
    def cadre(lst, sy):
        n = lambda q: norm(np.array((q[0], 0, q[2] * 1.15))); 
        for (a, u), (b, v) in zip(lst, lst[1:]):
            nu, nv = n(u), n(v); o0, o1 = u + nu * ext + (0, sy * .30, 0), v + nv * ext + (0, sy * .30, 0); i0, i1 = u + nu * ext + (0, -sy * lar, 0), v + nv * ext + (0, -sy * lar, 0); q = [o0, o1, i1, i0] if sy < 0 else [i0, i1, o1, o0]; p.F(f"cadre_{sy}_{a:.0f}", q, "noir_dur", lisse="cadre", dev=.3)
            k = [u + (0, sy * .55, 0), v + (0, sy * .55, 0), o1, o0] if sy < 0 else [o0, o1, v + (0, sy * .55, 0), u + (0, sy * .55, 0)]; p.F(f"cadre_x{sy}_{a:.0f}", k, "noir_dur", lisse="cadre", dev=.2, dens=.6); k = [i0, i1, v + (0, -sy * lar, 0) - nv * .15, u + (0, -sy * lar, 0) - nu * .15] if sy < 0 else [u + (0, -sy * lar, 0) - nu * .15, v + (0, -sy * lar, 0) - nv * .15, i1, i0]; p.F(f"cadre_i{sy}_{a:.0f}", k, "gomme_n", dev=.2, dens=.5, nu=True)
    cadre(H, -1); cadre(B_, 1)
    for s in (-1, 1):
        L_ = [C.pt(j, s * 60) for j in (3, 4, 5, 6)]; n0 = lambda q: norm(np.array((q[0], 0, q[2] * 1.15)))
        for k, (u, v) in enumerate(zip(L_, L_[1:])):
            nu, nv = n0(u), n0(v); tg = lambda n: np.array((-n[2], 0, n[0])) * s; a0, a1 = u + nu * ext + tg(nu) * -.25 * -1, v + nv * ext + tg(nv) * -.25 * -1; b0, b1 = u + nu * ext - tg(nu) * lar, v + nv * ext - tg(nv) * lar
            if k == 0: a0, b0 = a0 + (0, -.29, 0), b0 + (0, -.29, 0)
            if k == 2: a1, b1 = a1 + (0, .30, 0), b1 + (0, .30, 0)
            q = [b0, a0, a1, b1] if s > 0 else [a0, b0, b1, a1]; p.F(f"cadre_c{s}_{k}", q, "noir_dur", lisse="cadre", dev=.3); e0, e1 = u + tg(nu) * .75 - nu * .12 + ((0, -.36, 0) if k == 0 else (0, 0, 0)), v + tg(nv) * .75 - nv * .12 + ((0, .36, 0) if k == 2 else (0, 0, 0)); q = [a0, e0, e1, a1] if s > 0 else [e0, a0, a1, e1]; p.F(f"cadre_e{s}_{k}", q, "noir_dur", lisse="cadre", dev=.2, dens=.6)
            g0, g1 = u - nu * .10 - tg(nu) * .10 + ((0, -.29, 0) if k == 0 else (0, 0, 0)), v - nv * .10 - tg(nv) * .10 + ((0, .29, 0) if k == 2 else (0, 0, 0)); q = [g0, b0, b1, g1] if s > 0 else [b0, g0, g1, b1]; p.F(f"cadre_g{s}_{k}", q, "gomme_n", dev=.2, dens=.5, nu=True)
    # boutons du cadre, ligne de coque, ventilation plate à l'arrière
    for s in (-1, 1):
        for y in (-5.9, -.9): q, R = C.pose(s * 72, y, .03); p.cyl(q, .46, .20, "plast", R=R @ rot(90), r=.10); p.boite(q + R @ np.array((0, 0, -.2)), (.30, .06, .06), .04, "gomme_n", R=R, op="-")
    q, R = C.pose(180, -5.6, .20); p.pave("ventilation", q, (2.1, 1.75, .42), "plast", r=.35, R=R, faces="av g d h b", detail=False, dev=.4); [p.boite(q + R @ np.array((0, -1.05 + i * .42, -.42)), (1.45, .10, .16), .08, None, R=R, op="-") for i in range(6)]
    collier(p, "matelas_n", 5.0, 5.05, 5.35, y0=.75, y1=2.35, gonfle=.42); return p

# ------------------------------------------------------------------------------------------------ coque haute « high-cut » : Vipère, Contrat, Scorpion, Fennec
def high_cut(p, housse, bas=None):
    bas = bas or [(0, -5.45), (22, -5.40), (46, -5.05), (66, -5.75), (88, -6.15), (112, -5.65), (138, -3.55), (160, -2.75), (180, -2.65)]; mi = [(0, -6.55), (50, -6.35), (88, -6.9), (120, -6.4), (150, -5.0), (180, -4.7)]
    C = Coque(p, "coque", [(-10.05, 1.65, 1.75, 1.85, 2.0), (-9.68, 3.22, 3.38, 3.52, 2.2), (-9.02, 4.28, 4.42, 4.62, 2.9), (-8.12, 4.80, 4.98, 5.16, 4.7), (mi, 4.98, 5.14, 5.36, 4.1), (bas, 4.97, 5.20, 5.32, 3.7)], sommet=housse); C.poser(housse, dev=1.0); C.bord(5, .42, "gomme_n"); C.jonc(5, .14, "ourlet", dy=-.10); return C
def audio(p, C, coul, micro=True):
    """Casque antibruit : deux coquilles arrondies, bras vers le rail, micro à gauche."""
    for s in (-1, 1):
        c = np.array((s * 5.02, -3.35, .75)); q = lambda y, e, k: np.array([(s * (4.12 + k), c[1] + y, 0)]); R = rot(0, 0, 0)
        A = [np.array([c + (s * dx, dy * hy, dz * hz) for dy, dz in ((-1, -.45), (-1, .45), (-.45, 1), (.45, 1), (1, .45), (1, -.45), (.45, -1), (-.45, -1))]) for dx, hy, hz in ((-.75, 1.72, 1.38), (.28, 1.72, 1.38), (.72, 1.25, .98))]
        for j, (a, b) in enumerate(zip(A, A[1:])):
            for i in range(8): k = (i + 1) % 8; f = [a[i], a[k], b[k], b[i]] if s < 0 else [a[k], a[i], b[i], b[k]]; f = [f[3], f[2], f[1], f[0]] if (-np.cross(f[1] - f[0], f[3] - f[0])) @ (np.mean(f, 0) - c) < 0 else f; p.F(f"audio{s}_{j}_{i}", f, coul, lisse=f"audio{s}", dev=.3, dens=.9 if j else .6)
        e = A[2]
        for i in range(3): f = [e[i], e[i + 1], e[6 - i], e[7 - i]]; f = f if (-np.cross(f[1] - f[0], f[3] - f[0]))[0] * s > 0 else [f[1], f[0], f[3], f[2]]; p.F(f"audiof{s}_{i}", f, coul, dev=.3)
        p.boite(c + (s * .74, .1, 0), (.10, .72, .62), .09, "plast"); p.boite(c + (s * -.42, 0, 0), (.22, 1.78, 1.45), .20, "gomme_n"); b = C.surf(s * 82, -6.35, .22)[0]; p.pave(f"arceau{s}", (b + c + (s * .35, -1.5, 0)) / 2 + (0, .1, 0), (.16, abs(b[1] - c[1] + 1.4) / 2 + .35, .42), "plast", r=.10, faces="av ar g d", detail=True)
    if micro:
        a, b, c = np.array((5.15, -2.4, -.45)), np.array((4.95, -1.35, -3.4)), np.array((2.1, -1.15, -4.95)); p.tube("perche", a, b, .13, "gomme_n", n=4, detail=True); p.tube("perche2", b, c, .13, "gomme_n", n=4, detail=True); d = norm(c - b); p.tube("micro", c - d * .1, c + d * .95, .34, "gomme_n", n=6, bouts="b", detail=True, arrondi=.2)
def mentonniere(p, mat, C, cx=4.22):
    """Sangle en Y de chaque côté, coque de menton et boucle."""
    for s in (-1, 1):
        J = np.array((s * (cx + .12), -1.25, -1.15)); av = np.array((s * (cx + .30), -5.3, -2.55)); ar = np.array((s * (cx + .28), -4.6, 2.85))
        for n, a, b, l in (("av", av, J, .36), ("ar", ar, J, .36), ("bas", J, np.array((s * 3.35, .22, -3.55)), .40)):
            d = norm(b - a); w = norm(np.cross(d, (s, 0, 0))); q = [a - w * l, a + w * l, b + w * l, b - w * l]; q = q if (-np.cross(q[1] - q[0], q[3] - q[0]))[0] * s > 0 else [q[1], q[0], q[3], q[2]]; p.F(f"sangle_{n}{s}", q, mat, dev=.35, prof=.2)
            n_ = norm(np.cross(q[3] - q[0], q[1] - q[0])); [p.couture([a + w * k * l * .72 + n_ * .0, b + w * k * l * .72 + n_ * .0], .001, "#c9b48a" if mat == "sangle_s" else "#606468", .3) for k in (-1, 1)]
        p.boite(J, (.14, .52, .50), .12, "plast"); 
    p.fourreau("menton", [np.array([(-3.4, -.55, -3.5), (-2.4, -.62, -4.42), (2.4, -.62, -4.42), (3.4, -.55, -3.5)]), np.array([(-3.35, .55, -3.4), (-2.3, .50, -4.28), (2.3, .50, -4.28), (3.35, .55, -3.4)])], mat, sauf=(3,), dev=.4, lisse=True); p.boite((0, -.05, -4.38), (1.55, .52, .16), .14, "gomme_n"); p.boucle((2.55, .0, -4.25), rot(0, -40, 0), .9, .62, "plast", .10)
def vipere(t):
    p = t.piece("head", cache_cheveux=True).sur("head"); C = high_cut(p, "housse")
    # rails latéraux : une barre à rainures, vissée, au ras de la coque
    for s in (-1, 1):
        A = [C.surf(s * a, y, .14)[0] for a, y in ((50, -6.05), (68, -6.55), (88, -6.85), (108, -6.60), (124, -6.05))]
        for k, (a, b) in enumerate(zip(A, A[1:])):
            m = C.surf(s * (59, 78, 98, 116)[k], (-6.3, -6.7, -6.72, -6.3)[k])[1]; d = norm(b - a); m = norm(m - d * (m @ d)); R = np.stack([d, np.cross(-m, d), -m], 1); R = R if np.linalg.det(R) > 0 else np.stack([-d, np.cross(-m, -d), -m], 1); L_ = np.linalg.norm(b - a); o = (a + b) / 2; h = .46
            p.boite(o, (L_ / 2 + .05, h, .20), .10, "plast", R=R); u = R[:, 1] * (1 if R[1, 1] > 0 else -1); q = [a - u * h + m * .20, b - u * h + m * .20, b + u * h + m * .20, a + u * h + m * .20]; q = q if s > 0 else [q[1], q[0], q[3], q[2]]; q = q if (-np.cross(q[1] - q[0], q[3] - q[0])) @ m > 0 else [q[1], q[0], q[3], q[2]]; p.F(f"rail{s}_{k}", q, "plast", dev=.25, base=-.1)
            for g, sg in ((-1, -1), (1, 1)): z = [a + u * h * g - m * .12, b + u * h * g - m * .12, b + u * h * g + m * .20, a + u * h * g + m * .20]; z = z if (-np.cross(z[1] - z[0], z[3] - z[0])) @ (u * g) > 0 else [z[1], z[0], z[3], z[2]]; p.F(f"railb{s}_{k}_{g}", z, "plast", dev=.15, dens=.5, nu=True)
            for f in (-.28, .28) if L_ > 1.3 else (0,): p.boite(o + R[:, 0] * f * L_ + m * .22, (.30, .14, .12), .06, None, R=R, op="-")
        for a, y in ((56, -6.22), (118, -6.22)): q, R = C.pose(s * a, y, .36); p.ell(q, (.13, .13, .07), "vis_", R=R)
    # platine frontale : plaque à trois vis, logement central
    q, R = C.pose(0, -7.05, .12); p.pave("platine", q + R @ np.array((0, 0, -.10)), (1.10, 1.25, .24), "plast", r=.16, R=R, faces="av g d h b", detail=False, haut=.78, dev=.3); p.boite(q + R @ np.array((0, .12, -.36)), (.52, .62, .14), .08, None, R=R, op="-"); p.boite(q + R @ np.array((0, .12, -.22)), (.46, .56, .06), .04, "noir_dur", R=R); [p.ell(q + R @ np.array((x, y, -.35)), (.12, .12, .07), "vis_", R=R) for x, y in ((0, -.98), (-.80, .85), (.80, .85))]
    # velcro carré sur chaque côté et dessus, contrepoids à l'arrière
    for a, y, l, h in ((52, -8.35, 1.25, .85), (-52, -8.35, 1.25, .85), (128, -8.2, 1.35, .9), (-128, -8.2, 1.35, .9)): q, R = C.pose(a, y, .02); p.boite(q, (l, h, .07), .05, "velcro", R=R); p.couture([q + R @ np.array((x * (l - .1), z * (h - .1), -.07)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], .001, "#6b5a3c", .3)
    q, R = C.pose(180, -5.35, .32); p.pave("contrepoids", q, (1.55, 1.25, .48), "velcro", r=.28, R=R, faces="av g d h b", detail=False, dev=.3); p.boite(q + R @ np.array((0, -.55, -.48)), (1.60, .42, .10), .08, "velcro", R=R); p.boucle(q + R @ np.array((0, -.1, -.60)), R, .9, .5, "plast", .08)
    audio(p, C, "audio_s"); mentonniere(p, "sangle_s", C); return p
def faire(nom):
    if nom == "titan_a": t = mo.Tenue("titan_a", (512, 512), mats()); titan_a(t); verrer(t, vitre((.10, .135, .145), .46, .06, y0=-5.35, y1=-2.75, reflet=((-2.3, .9, .34), (-.7, .25, .20)), pente=.9))
    elif nom == "titan_b": t = mo.Tenue("titan_b", (512, 512), mats()); titan_b(t); verrer(t, vitre((.17, .20, .215), .24, .10, y0=-7.2, y1=.4, reflet=((-2.5, 1.2, .50), (-.35, .28, .26)), pente=.55, bord=.18))
    else:
        camo = mt.camo(("#c4ae83", "#a78c5e", "#7b5a3a", "#8b8a62"), .25, 11, (1, 1.5, 1), .025, (.03, .17, .20), 2, .55, 1.5)
        t = mo.Tenue("vipere_casque", (512, 512), mats(housse=M(camo, usure=.10, grain=.035, tache=.02, crasse=.35, cc="#3b2f20", hauteur=lambda P, U: .005 * np.sin(U[:, 0] * 11) * np.sin(U[:, 1] * 11)), ourlet=M(mt.uni("#8b7450"), usure=.1, grain=.03), velcro=M(mt.uni("#a89066"), usure=.08, grain=.07, crasse=.35), audio_s=M(mt.melange("#7d6d4c", "#8a7955"), usure=.3, ulum=1.35, grain=.02, brillant=.12, dur=14), sangle_s=M(mt.uni("#9c8459"), usure=.12, grain=.05))); vipere(t)
    return t
if __name__ == "__main__":
    import sys
    from pathlib import Path
    for n in sys.argv[1:]: t = faire(n); mo.monter(t, Path(__file__).parent.parent / "sortie3", 2)
