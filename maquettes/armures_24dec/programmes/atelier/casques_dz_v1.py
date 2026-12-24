"""Trois casques de fantassin façon DayZ : housse camouflée, casque d'assaut mat à rails, casque d'acier à visière relevée. Lancer avec le Python de Blender."""
from dz import *
SORTIE = ICI.parent / "sortie5"
ang = lambda n=16: [-180 + i * 360 / n for i in range(n + 1)]
def coque_bas(p, nom, rangs, mat="x", n=16, creux=4.66, **k):
    """Modèle léger : rangs sans le sommet, et le dessous fermé jusqu'à la tête (mousses et doublure photographiées dessus)."""
    C = Coque(p, nom, rangs, n=n, sommet=mat); C.poser(mat, dev=.5, **k); j = len(rangs) - 1
    for i in range(n): a, b = C.pt(j, C.t[i]), C.pt(j, C.t[i + 1]); f = lambda q: np.array((*(q * (1, 0, 1) / np.linalg.norm(q * (1, 0, 1)) * 1.0),)); from casques import point; c, d = point(C.t[i + 1], b[1] - .30, creux, creux, creux, 7.0), point(C.t[i], a[1] - .30, creux, creux, creux, 7.0); p.F(f"{nom}_dessous_{i}", [a, b, c, d], mat, lisse=None, dens=.8)
    return C
def grille_(g, nt, nv, v0=0.0, v1=None): T = np.linspace(-180, 180, nt, endpoint=False); V = np.linspace(v0, len(g.R) - 1 if v1 is None else v1, nv); P = g.points(T, V); return T, V, P, normales_grille(P)
def br(P, f, o=2, r=.55, g=0, gr=0): s = P.shape[:-1]; return bruit(P.reshape(-1, 3), f, o, r, g, gr).reshape(s)
def xyz(*a): return np.stack(np.broadcast_arrays(*a), -1).astype(F)
def doublure(H, g, col, ep=.34, haut=1.7, photo="Fabric066", nt=360):
    """Dessous du bord : tranche arrondie puis intérieur du casque (parallèle à la coque)."""
    T = np.linspace(-180, 180, nt, endpoint=False); n = len(g.R) - 1.0; V = np.linspace(n, n - haut, 14); P = g.points(T, V); N = normales_grille(P); E, M_ = P[0], N[0]; o = norm(E * (1, 0, 1)); L_ = [E + o * a + np.array((0, b, 0)) for a, b in ((.01, -.02), (-.05, .08), (-.16, .12), (-.27, .08))] + [P[i] - N[i] * ep for i in range(1, 14)]
    P = np.stack(L_); w = br(P, 1.1, 2, .5, 0, 9)[..., None]; H.grille(P, np.clip(hx(col) * (1 + .5 * w), 0, 1), .95, photo=photo, pas=12, uv=np.stack(np.meshgrid(np.radians(T) * 5, np.linspace(0, 3, len(L_))), -1), debut=True)
def mousses(H, g, col, angles, l=1.5, h=1.0, e=.30, dehors=-.55):
    """Coussinets de mousse entre la coque et la tête, vus sous le bord."""
    for a in angles:
        q = g.points(np.array([a]), np.array([len(g.R) - 1.0]))[0, 0]; o = norm(q * (1, 0, 1)); R = repere(o); d_ = dehors - .55 * max(0, math.cos(math.radians(a))) ** 2; H.boite(q + o * d_ + np.array((0, -h / 2 + .02, 0)), (l / 2, h / 2, e / 2), col, R=R, biseau=.12, seg=3, rug=.95, photo="Fabric030", trame=.8, pas=6)
def boucle_(H, c, R, l, h, col="#1d1e20", barres=2):
    for s in (-1, 1): H.boite(np.array(c) + np.array(R) @ (s * l / 2, 0, -.06), (.05, h / 2, .06), col, R=R, biseau=.02)
    for i in range(barres + 1): H.boite(np.array(c) + np.array(R) @ (0, -h / 2 + h * i / barres, -.06), (l / 2, .05, .05), col, R=R, biseau=.02)
def jugulaire(p, H, col, A1, A2, J, menton=True, larg=.62, a=4.62, fil="#8a8a78", boucle=True, coupelle=None, zf=-4.72, ym=-.42):
    """Deux brins de chaque côté, réunis sous l'oreille, puis la mentonnière. Modèle léger : un quadrilatère par brin."""
    def brin(nom, pts, nn, l, det=None):
        q = lisser(pts, 60); m = lisser(nn, 60); H.ruban(q, m, l, .10, col, fil=fil); A, B = q[0], q[-1]; d = norm(B - A)
        for k in range(len(pts) - 1): u0, u1 = np.array(pts[k], float), np.array(pts[k + 1], float); dd = norm(u1 - u0); n0, n1 = norm(np.array(nn[k], float)), norm(np.array(nn[k + 1], float)); b0, b1 = norm(np.cross(n0, dd)) * l / 2, norm(np.cross(n1, dd)) * l / 2; e = .07; Q = [u0 - b0 + n0 * e, u0 + b0 + n0 * e, u1 + b1 + n1 * e, u1 - b1 + n1 * e]; no = -np.cross(Q[1] - Q[0], Q[3] - Q[0]); Q = Q if no @ (n0 + n1) > 0 else [Q[1], Q[0], Q[3], Q[2]]; p.F(f"{nom}_{k}", Q, "x", dens=1.15)
    for s in (-1, 1):
        m = lambda q: (q[0] * s, q[1], q[2]); n_ = (s, 0, 0); brin(f"av{s}", [m(A1), m(J)], [n_, n_], larg); brin(f"ar{s}", [m(A2), m(J)], [n_, n_], larg)
        K = (a - .02, J[1] + .55, J[2] - 1.35); L1, L2 = (a - .10, J[1] + .78, -3.55), (3.55, ym, zf + .08); brin(f"me{s}", [m(J), m(K), m(L1)], [n_, n_, (s, 0, -.25)], larg * .95); brin(f"mc{s}", [m(L1), m(L2)], [(s, 0, -.6), (s * .6, 0, -1)], larg * .95)
        if boucle: d = norm(np.array(m(K)) - np.array(m(J))); R = np.stack([np.cross(d, (-s, 0, 0)), d, (-s, 0, 0)], 1); boucle_(H, np.array(m(J)) * .45 + np.array(m(K)) * .55 + np.array((s * .10, 0, 0)), R, larg + .14, .85)
        R = repere(n_); H.boite(np.array(m(J)) + (s * .10, 0, 0), (.42, .36, .05), "#232323" if coupelle else col, R=R, biseau=.04, photo="Fabric061", trame=.6)
    brin("menton", [(3.55, ym, zf + .08), (1.8, ym + .10, zf - .02), (0, ym + .12, zf - .04), (-1.8, ym + .10, zf - .02), (-3.55, ym, zf + .08)], [(.5, 0, -1), (0, 0, -1), (0, 0, -1), (0, 0, -1), (-.5, 0, -1)], larg * 1.0) if menton else None
    if coupelle: H.boite((0, ym + .10, zf - .10), (1.5, .46, .07), coupelle, biseau=.10, seg=3, photo="Fabric030", trame=.6)

# ---------------------------------------------------------------- cagoule et chèche
TA = [-180, -146, -135, -124, -56, -45, -34, 34, 45, 56, 124, 135, 146, 180]
def tete_basse(p, nom, ys, ab, haut_devant=True, pw=7.0, mat="x"):
    """Modèle léger autour de la tête : 13 pans, façade d'une pièce percée par l'image."""
    C = Coque(p, nom, [(y, a, b, b2, pw) for y, (a, b, b2) in zip(ys, ab)], angles=TA); C.ferme = False
    C.poser(lambda j, i, m: None if j == 0 and abs(m) > 122 else mat, dev=.5)
    for f in p.f:
        if f.nom.startswith(nom + "_") and f.nom.endswith("_6"): f.sans = ("trou",)
    return C
def surface_tete(ab, nt, nv, y0, y1, pw=7.0):
    T = np.linspace(-180, 180, nt, endpoint=False); Y = np.linspace(y0, y1, nv); r = np.radians(T)[None]; si, co = np.sin(r), np.cos(r); a = np.array([[np.interp(y, *zip(*[(u, v[k]) for u, v in ab])) for k in range(3)] for y in Y]); b = np.where(co > 0, a[:, 1:2], a[:, 2:3]); k = (np.abs(si / a[:, :1]) ** pw + np.abs(co / b) ** pw) ** (-1 / pw); P = np.stack([k * si, np.broadcast_to(Y[:, None], k.shape), -k * co], -1); return T, Y, P, normales_grille(P)
AB = [(-6.6, (4.40, 4.42, 4.42)), (-4.35, (4.48, 4.50, 4.50)), (-3.0, (4.50, 4.54, 4.52)), (-1.2, (4.50, 4.56, 4.50)), (.45, (4.36, 4.38, 4.38))]
YS = [-6.6, -4.35, -3.0, -1.2, .45]
def cagoule(p, H, col, yeux="fente", ys=(-4.06, -3.20)):
    tete_basse(p, "cag", YS, [dict(AB)[y] for y in YS]); nt, nv = 900, 420; T, Y, P, N = surface_tete(AB, nt, nv, -6.6, .45); x, y, z = P[..., 0], P[..., 1], P[..., 2]; u = np.radians(T)[None] * 4.9; av = z < -3.6; w = br(P, .5, 2, .5, 0, 3)
    d = .012 * np.sin(u * 2 * np.pi / .17) + .05 * br(P, .8, 2, .5, 0, 5); pl = br(xyz(u * .22 + w * .8, y * .95 + w * .6 + .12 * np.abs(x), 0), 1.0, 3, .5, 1, 12) - .55; bas = np.clip((y + 2.4) / 2.0, 0, 1); d = d + pl * (.05 + .17 * bas)
    d = d + av * (.26 * np.exp(-(x / .62) ** 2 - ((y + 2.55) / .60) ** 2) + .10 * np.exp(-(x / 1.3) ** 2 - ((y + 1.25) / .55) ** 2))
    if yeux == "fente": q = np.maximum(np.abs(x) / 3.02, np.abs(y - sum(ys) / 2) / ((ys[1] - ys[0]) / 2)); r = (np.abs(x / 3.02) ** 4 + np.abs((y - sum(ys) / 2) / ((ys[1] - ys[0]) / 2)) ** 4) ** .25; L_ = (r - 1) * .75
    else:
        oe = np.minimum(*[np.hypot((x - s * 1.72) / 1.12, (y + 3.62 + .10 * s * (x - s * 1.72)) / .52) for s in (-1, 1)]); bo = np.hypot(x / 1.05, (y + 1.62) / .40); L_ = np.minimum((oe - 1) * .55, (bo - 1) * .45)
    L_ = np.where(av, L_, 9); d = d + .07 * np.exp(-((L_ - .11) / .10) ** 2); g = ~((L_ < 0) & av)
    c0 = hx(col); lum = 1 + .30 * w + .9 * np.clip(d - .02, -.10, .12) + .10 * br(P, 3, 2, .5, 0, 8); c = c0[None, None] * lum[..., None] + .05 * np.clip(pl, 0, 1)[..., None]; c = c * np.where(L_ < .22, .82, 1)[..., None]
    H.grille(P + N * d[..., None], np.clip(c, 0, 1), .95, np.stack([np.broadcast_to(u, y.shape), y], -1), "Fabric030", 9.0, .9, garder=g, ton=.30)
def cheche(p, H, col, ys=(-4.06, -3.16), raye=None):
    """Chèche enroulé : bandes de tissu qui passent les unes sur les autres, avec leurs plis dans le sens de la bande."""
    AB2 = [(-6.6, (4.45, 4.47, 4.47)), (-4.35, (4.60, 4.64, 4.60)), (-3.0, (4.62, 4.70, 4.62)), (-2.15, (4.86, 5.02, 4.88)), (-1.05, (4.78, 4.90, 4.82)), (-.25, (5.12, 5.28, 5.10)), (.75, (5.00, 5.06, 4.92)), (1.55, (4.35, 3.95, 3.95)), (2.3, (3.9, 3.1, 3.1))]
    tete_basse(p, "chm", [q[0] for q in AB2[:7]], [q[1] for q in AB2[:7]], pw=5.6); p.sur("body"); Coque(p, "chb", [(.70, 5.0, 5.06, 4.92, 5.6), (1.75, 4.25, 3.8, 3.8, 5.6)], angles=TA).poser("x", dev=.5); p.sur("head")
    nt, nv = 960, 560; T, Y, P, N = surface_tete(AB2, nt, nv, -6.6, 2.3, 5.6); x, y, z = P[..., 0], P[..., 1], P[..., 2]; t = np.radians(T)[None]; u = t * 5.0; w = br(P, .40, 2, .5, 0, 31); D = np.full(y.shape, -1.0); C_ = np.zeros(y.shape); S_ = np.zeros(y.shape)
    for i, (c, am, ph, l, h) in enumerate(((-5.35, .30, .4, 1.15, .10), (-2.05, .34, 2.2, .95, .16), (-1.25, .62, -.9, 1.0, .22), (-.30, .55, 1.3, 1.0, .26), (.35, .42, 3.2, .95, .30), (1.15, .3, .2, 1.0, .20))):
        q = (y - c - am * np.sin(t + ph) - .30 * w) / l; b = np.clip(1 - np.abs(q) ** 3, 0, 1) ** .55; r = br(xyz(u * .16 + i * 5 + .3 * w, q * 1.25 + .5 * w + i * 3, 0), 1.0, 2, .5, 1, 40 + i) - .5; r2 = br(xyz(u * .30 + i * 5, q * 3.2 + .5 * w + i * 3, 2), 1.0, 2, .5, 1, 60 + i) - .5; e = h * b + (.24 * r + .06 * r2) * b; e = np.where(np.abs(q) < 1, e, -1); m = e > D; D = np.where(m, e, D); C_ = np.where(m, q * l, C_); S_ = np.where(m, i, S_)
    D = np.where(D < -.5, .02, D); av = z < -3.6; hh = (ys[1] - ys[0]) / 2; r = (np.abs(x / 3.05) ** 4 + np.abs((y - sum(ys) / 2 + .05 * w) / hh) ** 4) ** .25; L_ = np.where(av, (r - 1) * .75, 9); g = ~((L_ < 0) & av); D = D + .05 * np.exp(-((L_ - .10) / .09) ** 2)
    q = np.pad(D, ((3, 3), (0, 0)), mode="edge"); D = sum(q[i:i + nv] for i in range(7)) / 7      # marches adoucies entre deux tours
    fl = np.zeros(D.shape); k = 9; q = np.pad(D, ((k, k), (0, 0)), mode="edge"); fl = np.cumsum(q, 0); fl = np.vstack([(fl[2 * k:] - np.vstack([np.zeros((1, nt)), fl[:-2 * k - 1]])[:len(fl) - 2 * k]) / (2 * k + 1)])[:nv]; cr = np.clip((D - fl) * 2.2, -.35, .25)
    c = hx(col)[None, None] * (1 + .22 * w + cr)[..., None]
    if raye: c = mix(c.reshape(-1, 3), hx(raye), ((np.mod(C_ / .34 + S_ * .37, 1) < .22) * .42).ravel()).reshape(c.shape)
    H.grille(P + N * D[..., None], np.clip(c, 0, 1), .95, np.stack([np.broadcast_to(u, y.shape), C_ * 1.2 + S_ * 3], -1), "Fabric066", 8.0, .9, garder=g, ton=.30)
def ombre_yeux(p, y0=-4.7, y1=-2.6, k=.52):
    """Ombre portée sur les yeux du joueur au fond de la fente (voile sombre, plus fort en haut et sur les côtés)."""
    def peint(c, q, w, h):
        s, v = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, (np.arange(h) + .5) / h); a = k * (1.15 - .55 * v) + .30 * np.abs(s) ** 3; return np.broadcast_to(np.array((.045, .035, .030), F), (h, w, 3)), np.clip(a, 0, .85).astype(F)
    p.F("ombre", [(-3.5, y0, -4.05), (3.5, y0, -4.05), (3.5, y1, -4.05), (-3.5, y1, -4.05)], "ombre", peint=peint, dens=.5)
# ---------------------------------------------------------------- 1. casque de fantassin, housse camouflée et bandeau
def fantassin(nom="fantassin", couleurs=("#93734a", "#4b5845", "#2b2823", "#b5a47c"), sang="#77755a", envers="#85856f", foulard="#4a5340", bandeau="#26241f"):
    t = mo.Tenue(nom, (512, 512), dict(x=M(mt.uni("#808080")), ombre=M(mt.uni("#000000"), alpha=.5))); p = t.piece("head", cache_cheveux=True).sur("head"); H = Haut()
    mi = [(0, -6.25), (40, -6.25), (65, -5.7), (85, -5.0), (180, -4.9)]; bas = [(0, -5.42), (38, -5.42), (56, -5.05), (70, -3.95), (84, -2.85), (112, -2.5), (145, -2.85), (180, -3.15)]
    R = [(-10.10, .02, .02, .02, 2.0), (-9.90, 2.1, 2.15, 2.3, 2.1), (-9.42, 3.35, 3.42, 3.60, 2.5), (-8.98, 4.12, 4.20, 4.40, 3.3), (-8.36, 4.60, 4.70, 4.90, 4.7), (-7.1, 4.88, 4.99, 5.22, 4.3), (mi, 5.0, 5.14, 5.36, 4.0), (bas, 5.27, 5.66, 5.48, 3.6)]; g = Galbe(R); coque_bas(p, "coque", R[1:], creux=4.98)
    T, V, P, N = grille_(g, 900, 400); x, y, z = P[..., 0], P[..., 1], P[..., 2]; tr = np.radians(T)[None]; u = tr * 5.1; w = br(P, .42, 2, .5, 0, 7); yb = -7.05 + .18 * np.cos(tr) + .06 * w
    c_ = np.abs(x) < 2.0; th = np.arctan2(z, -(y + 4.2)) * 5.1; U = np.where(c_, x, z + np.sign(x) * 20); W_ = np.where(c_, th, y * 1.05)
    near = np.exp(-np.clip(np.abs(y - yb) - .25, 0, 9) / .60); fr = br(xyz(u * 1.55 + w * 1.4, y * .30, 1), 1.0, 2, .5, 1, 17) - .5; pl = br(xyz(u * .34 + w * 1.3 + .25 * y, y * .85 + w * 1.1, 4), 1.0, 3, .55, 1, 22) - .55; bo = np.clip((V[:, None] - 5.6) / 1.4, 0, 1); fr2 = br(xyz(u * 1.1 + w, y * .25, 9), 1.0, 2, .5, 1, 27) - .5
    d = .12 * near * fr + .19 * pl * (.45 + .7 * bo) + .11 * fr2 * bo ** 2 + .03 * br(P, 1.3, 2, .5, 0, 5); ds = np.abs(np.abs(x) - 2.0) + 9 * (np.abs(N[..., 0]) > .75); d = d + .05 * np.exp(-(ds / .16) ** 2) - .05 * np.exp(-(ds / .035) ** 2) + .02 * np.exp(-(ds / .3) ** 2) * np.sin((th) * 9); ho = len(R) - 1 - V[:, None]; d = d - .045 * np.exp(-((ho - .30) / .035) ** 2) + .03 * (ho < .30)
    col = mt.numerique(list(couleurs), .17, .30, 5, (.03, .17, .24), (1.0, 1.25, 1.0), 3)(P.reshape(-1, 3), None, np.stack([U, W_], -1).reshape(-1, 2).astype(F)).reshape(P.shape)
    for a, yy, ro in ((-27, -8.35, 12), (24, -8.55, -10), (-60, -8.0, 24), (62, -7.85, -18), (-14, -6.25, 9), (36, -6.2, -14), (-78, -5.6, 14), (80, -5.55, -20), (128, -5.6, 10), (-126, -5.4, -14), (165, -8.2, -10), (-160, -8.3, 16), (178, -5.3, 4), (110, -8.1, 18), (-108, -8.2, -12)):
        q = P.reshape(-1, 3)[((T[None] - a) ** 2 + ((y - yy) * 12) ** 2).argmin()]; k = ((T[None] - a) ** 2 + ((y - yy) * 12) ** 2).argmin(); n_ = N.reshape(-1, 3)[k]; Rr = repere(n_) @ rot(0, 0, ro); e = (P - q) @ Rr; l = np.hypot(e[..., 0] / .62, e[..., 1] / .17); l2 = np.hypot(e[..., 0] / .50, e[..., 1] / .055); zz = np.abs(e[..., 2]) < .8; br_ = np.clip((1 - l) * 6, 0, 1) * zz; fe = np.clip((1 - l2) * 5, 0, 1) * zz; d = d + .045 * br_ - .11 * fe; f_ = .82 + .25 * np.sin(e[..., 0] * 70); col = col * (1 - br_[..., None]) + np.clip(hx("#b9ad86")[None, None] * f_[..., None], 0, 1) * br_[..., None]; col = col * (1 - fe[..., None]) + hx("#15130f") * fe[..., None]
    cr = np.clip(d, -.12, .14); co = np.clip(col * (1 + .16 * w + 1.5 * cr)[..., None], 0, 1); co = mix(co.reshape(-1, 3), hx("#b7a98a"), np.clip(.30 * lisse(cr, .03, .13) + .14 * lisse(w, .0, .5), 0, 1).ravel()).reshape(co.shape); co = mix(co.reshape(-1, 3), hx("#3b2f20"), np.clip(.50 * lisse(br(P, .7, 3, .6, 0, 77), .10, .5), 0, 1).ravel()).reshape(co.shape); P1 = P + N * d[..., None]
    H.grille(P1, co, .95, np.stack([U, W_], -1), "Fabric066", 11.0, 1.0, ton=.30)
    # bandeau élastique
    s_ = np.linspace(-1, 1, 25)[:, None]; T2 = np.linspace(-180, 180, 900, endpoint=False); Yb = (-7.05 + .18 * np.cos(np.radians(T2)))[None] + s_ * .30; vb = g.v_de_y(T2, Yb); Pb = g.points(T2, vb); Nb = normales_grille(Pb); wb = br(Pb, 2.2, 3, .6, 0, 51); h = .13 * (1 - np.abs(s_) ** 8 * .9) + .012 * np.sin(s_ * 26) + .03 * br(Pb, .8, 2, .5, 0, 52); cb = np.clip(hx(bandeau)[None, None] * (1 + .5 * wb)[..., None] + (.10 * (np.abs(s_) > .82) * np.clip(wb + .3, 0, 1))[..., None] + .22 * (lisse(wb, .28, .42) * .6)[..., None], 0, 1); H.grille(Pb + Nb * h[..., None], cb, .9, np.stack([np.broadcast_to(np.radians(T2)[None] * 5, Yb.shape), Yb], -1), "Fabric061", 5.0, 1.0)
    doublure(H, g, envers); mousses(H, g, "#6f6a4e", (-28, 28, -92, 92, -150, 150)); cheche(p, H, foulard); ombre_yeux(p); jugulaire(p, H, sang, (4.86, -4.35, -2.35), (4.95, -2.95, 1.75), (5.12, -1.70, -1.45), a=5.05, zf=-5.44, ym=-.45, fil=None)
    cuire(t, H, SORTIE, ech=int(os.environ.get("ECH", "18")), sur=int(os.environ.get("SUR", "2"))); return t
def peinture(P, N, col, ho, g=0, eclat="#24241f", bord=.42, f=1.0):
    """Peinture mate : nuances larges, points usés, écailles au bord ; renvoie couleur, relief, rugosité."""
    w = br(P, .5, 3, .55, 0, 11 + g); w2 = br(P, 2.4, 3, .6, 0, 13 + g); w3 = br(P, 5.5, 3, .62, 0, 17 + g); c = hx(col)[None, None] * (1 + .15 * w + .07 * w2)[..., None]; c = mix(c.reshape(-1, 3), hx("#8b8b78"), np.clip(.22 * lisse(w2 + .5 * w, .22, .6), 0, 1).ravel()).reshape(c.shape); c = mix(c.reshape(-1, 3), hx("#2f2a20"), np.clip(.35 * lisse(w - .3 * w2, .16, .5), 0, 1).ravel()).reshape(c.shape)
    w4 = br(P, .9, 2, .5, 0, 23 + g); m = w3 * .75 + w2 * .40 + .85 * w4 + .92 * np.exp(-(ho / bord) ** 2) * f - .90; ec = lisse(m, 0, .03); m2 = lisse(w3 + .35 * w2 - .52, 0, .02) * .8 * f; e = np.clip(ec + m2, 0, 1); lz = np.clip(lisse(m, -.07, -.01) - ec, 0, 1); c = mix(c.reshape(-1, 3), hx("#7d806c"), (lz * .45).ravel()).reshape(c.shape); c = mix(c.reshape(-1, 3), hx(eclat), e.ravel()).reshape(c.shape); return c, -.022 * e + .010 * br(P, 7, 2, .5, 0, 19), .72 + .10 * w2 - .15 * e
def plaque_bas(p, nom, c, R, pts, e, mat="x", retrait=.12):
    """Modèle léger d'une plaque découpée (nombre pair de points, haut puis tour)."""
    c, R = np.array(c, float), np.array(R); n = len(pts); f = lambda q, z, k=1.0: c + R @ np.array((q[0] * k, q[1] * k, -z)); T_ = [f(q, e, 1 - retrait) for q in pts]; Q = [f(q, 0) for q in pts]
    for i in range(n): j = (i + 1) % n; p.F(f"{nom}_c{i}", [Q[i], Q[j], T_[j], T_[i]], mat, dens=.9)
    for i in range((n - 2) // 2): p.F(f"{nom}_f{i}", [T_[i if i == 0 else n - i], T_[i + 1], T_[i + 2], T_[n - 1 - i]] if i else [T_[0], T_[1], T_[2], T_[n - 1]], mat)
# ---------------------------------------------------------------- 2. casque d'assaut mat à rails
def assaut(nom="assaut", col="#4c5448", cag="#2c2c2e"):
    t = mo.Tenue(nom, (512, 512), dict(x=M(mt.uni("#808080")), ombre=M(mt.uni("#000000"), alpha=.5))); p = t.piece("head", cache_cheveux=True).sur("head"); H = Haut()
    mi = [(0, -6.3), (40, -6.3), (62, -5.9), (85, -5.3), (180, -4.9)]; bas = [(0, -5.52), (40, -5.56), (58, -5.25), (70, -4.45), (84, -3.72), (115, -3.45), (150, -3.2), (180, -3.1)]
    R = [(-10.12, .02, .02, .02, 2.0), (-9.92, 2.1, 2.15, 2.3, 2.1), (-9.42, 3.35, 3.42, 3.60, 2.5), (-8.98, 4.12, 4.20, 4.40, 3.3), (-8.36, 4.59, 4.69, 4.89, 4.7), (-7.1, 4.85, 4.96, 5.18, 4.3), (mi, 4.95, 5.08, 5.30, 4.1), (bas, 5.10, 5.40, 5.42, 3.8)]; g = Galbe(R); coque_bas(p, "coque", R[1:])
    T, V, P, N = grille_(g, 900, 400); ho = (len(R) - 1 - V[:, None]) * 1.0; c, d, r = peinture(P, N, col, ho); d = d + .05 * np.exp(-((ho - .16) / .12) ** 2) + .04 * br(P, .5, 2, .5, 0, 3); H.grille(P + N * d[..., None], np.clip(c, 0, 1), r, np.stack([np.broadcast_to(np.radians(T)[None] * 5, ho.shape if False else (len(V), len(T))), P[..., 1]], -1), "SurfaceImperfections015", 9.0, .35, ton=.16)
    doublure(H, g, "#3c4238", photo="Plastic012A"); mousses(H, g, "#232426", (-28, 28, -92, 92, -150, 150), l=1.8)
    q = g.points(np.array([0.0]), np.array([5.0]))[0, 0]; c0 = np.array((0, -7.72, q[2] - .02)); Rf = repere((0, -.07, -1)); PL = [(-.50, -1.30), (.50, -1.30), (1.52, .40), (1.10, 1.08), (-1.10, 1.08), (-1.52, .40)]; k = "#232427"; H.poly(c0 + (0, 0, .15), Rf, [(-.42, -1.32), (.42, -1.32), (.62, -1.05), (1.0, -.50), (1.50, .28), (1.50, .62), (1.12, 1.08), (.40, 1.10), (-.40, 1.10), (-1.12, 1.08), (-1.50, .62), (-1.50, .28), (-1.0, -.50), (-.62, -1.05)], .42, k, biseau=.07, seg=3, rug=.55)
    H.boite(c0 + Rf @ (0, .12, -.30), (.70, .74, .08), "#2b2c30", R=Rf, biseau=.06, seg=2); H.boite(c0 + Rf @ (0, .18, -.40), (.34, .40, .08), "#191a1c", R=Rf, biseau=.03); H.boite(c0 + Rf @ (0, .02, -.50), (.42, .10, .10), "#4a4d52", R=Rf, biseau=.03, metal=.4, rug=.45); H.boite(c0 + Rf @ (0, .52, -.48), (.20, .16, .12), "#3a3c40", R=Rf, biseau=.04)
    [H.vis(c0 + Rf @ (x, y, -.28), Rf, .19) for x, y in ((0, -1.05), (1.16, .55), (-1.16, .55))]; plaque_bas(p, "socle", c0 + (0, 0, .10), Rf, PL, .42)
    for s in (-1, 1):
        Rr = repere((s, 0, 0)); q = np.array((s * 4.90, -6.15, .15)); sx = -s                   # x local : vers l'arrière si s < 0
        H.poly(q + Rr @ (0, 0, .15), Rr, [(sx * -2.45, -.36), (sx * 2.1, -.36), (sx * 2.45, -.05), (sx * 2.45, .62), (sx * 1.75, .62), (sx * 1.45, .36), (sx * -2.2, .36), (sx * -2.45, .1)], .40, k, biseau=.06, seg=2, rug=.55); H.boite(q + Rr @ (sx * -.35, 0, -.30), (1.75, .15, .09), "#33363a", R=Rr, biseau=.04); [H.boite(q + Rr @ (sx * -.35 + x, 0, -.34), (.07, .24, .10), "#131416", R=Rr, biseau=.01) for x in np.linspace(-1.45, 1.45, 8)]; [H.vis(q + Rr @ (sx * x, y, -.25), Rr, .16) for x, y in ((-2.18, 0), (1.72, -.02), (2.12, .34))]
        p.pave(f"rail{s}", q + Rr @ (0, 0, -.12), (2.45, .38, .27), "x", R=Rr, faces="av g d h b", prim=False, detail=True)
    cagoule(p, H, cag, "fente"); ombre_yeux(p, k=.46); jugulaire(p, H, "#26272a", (4.78, -4.55, -2.15), (4.90, -3.55, 1.75), (4.78, -1.60, -1.35), a=4.68, zf=-4.92, ym=-.42, fil="#5d5f62", coupelle="#1d1e20")
    cuire(t, H, SORTIE, ech=int(os.environ.get("ECH", "18")), sur=int(os.environ.get("SUR", "2"))); return t
# ---------------------------------------------------------------- 3. casque d'acier olive à visière relevée
def acier(nom="acier", col="#5b6439", cag="#4b5036"):
    t = mo.Tenue(nom, (512, 512), dict(x=M(mt.uni("#808080")), ombre=M(mt.uni("#000000"), alpha=.5))); p = t.piece("head", cache_cheveux=True).sur("head"); H = Haut()
    mi = [(0, -6.5), (40, -6.5), (56, -5.6), (70, -4.6), (90, -4.3), (180, -4.2)]; m2 = [(0, -6.15), (40, -6.12), (50, -5.2), (57, -3.8), (68, -2.8), (85, -2.5), (180, -2.4)]; bas = [(0, -5.80), (40, -5.76), (47, -5.0), (56, -2.9), (66, -1.55), (82, -1.15), (180, -1.0)]
    R = [(-10.28, .02, .02, .02, 2.0), (-10.06, 2.2, 2.25, 2.35, 2.1), (-9.54, 3.48, 3.56, 3.70, 2.5), (-9.06, 4.28, 4.36, 4.50, 3.3), (-8.38, 4.76, 4.86, 5.00, 4.5), (-7.1, 5.02, 5.13, 5.28, 4.2), (mi, 5.12, 5.24, 5.38, 4.1), (m2, 5.12, 5.28, 5.36, 4.1), (bas, 5.02, 5.30, 5.22, 4.2)]; g = Galbe(R); A = [-180, -157.5, -135, -112.5, -90, -68, -56, -45, -23, 0, 23, 45, 56, 68, 90, 112.5, 135, 157.5, 180]
    C = Coque(p, "coque", R[1:], angles=A, sommet="x"); C.ferme = True; C.poser("x", dev=.5); j = len(R) - 2
    from casques import point
    for i in range(len(A) - 1): a, b = C.pt(j, A[i]), C.pt(j, A[i + 1]); p.F(f"dessous_{i}", [a, b, point(A[i + 1], b[1] - .12, 4.66, 4.68, 4.66, 7.0), point(A[i], a[1] - .12, 4.66, 4.68, 4.66, 7.0)], "x", dens=.8)
    T, V, P, N = grille_(g, 900, 440); ho = (len(R) - 1 - V[:, None]) * 1.0; c, d, r = peinture(P, N, col, ho * 1.0 + .25, 40, "#5a4030", .5, .9); H.grille(P + N * d[..., None], np.clip(c, 0, 1), r - .08, np.stack([np.broadcast_to(np.radians(T)[None] * 5, (len(V), len(T))), P[..., 1]], -1), "SurfaceImperfections015", 9.0, .3, ton=.15)
    E = g.points(T, np.array([len(R) - 1.0]))[0]; E2 = g.points(T, np.array([len(R) - 1.35]))[0]; dv = norm(E - E2); o = norm(E * (1, 0, 1)); o = norm(o - dv * (o * dv).sum(1, keepdims=True)); fi = np.linspace(0, 2 * np.pi, 21)[:-1]; G = np.stack([E - dv * .06 + (o * np.cos(f) * .21 + dv * np.sin(f) * .24) for f in fi]); wj = br(G, 1.6, 3, .6, 0, 61); cj = np.clip(hx("#2a2a2c")[None, None] * (1 + .5 * wj)[..., None] + .10 * np.clip(br(G, 4, 3, .6, 0, 62) - .15, 0, 1)[..., None], 0, 1); H.l.append(dict(v=np.concatenate([G, G[:1]]).reshape(-1, 3), f=mailles(21, len(T)), c=np.concatenate([cj, cj[:1]]).reshape(-1, 3), rug=np.full(21 * len(T), .62, F), uv=None, photo="Rubber004", pas=4.0, trame=.5, metal=0.0, ton=.2, lisse=True, coupe=0)); k = H.l[-1]; q = k["v"]; f = k["f"]; no = np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 3]] - q[f[:, 0]]); ce = q[f].mean(1) - np.tile(E, (20, 1)); k["f"] = f[:, ::-1] if (no * ce).sum() < 0 else f
    doublure(H, g, "#1f1f20", photo="Fabric030", haut=2.2); mousses(H, g, "#232324", (-30, 30, -100, 100, -150, 150), l=1.9)
    for s in (-1, 1): q = g.points(np.array([s * 59.0]), np.array([len(R) - 1.0]))[0, 0]; o_ = norm(q * (1, 0, 1)); H.boite(q - o_ * .50 + np.array((0, -.75, 0)), (.75, 1.45, .28), "#29292a", R=repere(o_), biseau=.16, seg=3, photo="Rubber004", trame=.6, pas=5)
    H.cylindre((0, -10.20, .1), .40, .12, col, biseau=.05, photo="SurfaceImperfections015"); H.boite((0, -10.36, .2), (.15, .16, .36), col, biseau=.06, seg=2, photo="SurfaceImperfections015"); p.pave("bouton", (0, -10.17, .15), (.34, .20, .42), "x", faces="av ar g d h", prim=False, detail=True)
    for a, yy, r_ in ((100, -5.1, .30), (-100, -5.1, .30), (112, -2.4, .22), (-112, -2.4, .22), (168, -5.6, .24), (-168, -5.6, .24)): Y_ = np.array([[yy]]); v_ = g.v_de_y(np.array([float(a)]), Y_); q = g.points(np.array([float(a)]), v_)[0, 0]; n_ = norm(q * (1, 0, 1)); Rr = repere(n_); H.cylindre(q, r_, .09, col, R=Rr @ rot(90), biseau=.04, photo="SurfaceImperfections015"); H.cylindre(q + n_ * .09, r_ * .55, .05, "#46463c", R=Rr @ rot(90), biseau=.02, metal=.3)
    # visière relevée : plaque d'acier cintrée et sa vitre épaisse
    RV = [(-9.72, 5.02, 5.92, 5.4, 3.3), (-9.36, 5.34, 6.26, 5.4, 3.3), (-7.30, 5.70, 6.12, 5.4, 3.4), (-6.90, 5.50, 5.78, 5.4, 3.5)]; AVs = [-62, -46, -23, 0, 23, 46, 62]; Cv = Coque(p, "vis", RV, angles=AVs); Cv.poser("x", dev=.5); gv = Galbe([(RV[0][0] - .001, *RV[0][1:])] + RV); Tv = np.linspace(-62, 62, 420); Vv = np.linspace(1.0, 4.0, 220); Pv = gv.points(Tv, Vv); Nv = normales_grille(Pv, False); yv = Pv[..., 1]; r = ((np.abs(Tv)[None] / 48) ** 10 + (np.abs(yv + 8.33) / .70) ** 10) ** .1; vi_ = r < 1; hb = np.minimum(np.minimum((Vv[:, None] - 1) * .6, (4 - Vv[:, None]) * .6), (62 - np.abs(Tv)[None]) / 10); cv, dv_, rv = peinture(Pv, Nv, col, np.clip(hb, 0, 9) + .1, 70, "#5a4030", .3, .9); ca_ = np.exp(-((r - 1.10) / .07) ** 2); dv_ = dv_ + .10 * ca_ - .16 * lisse(1 - r, 0, .04) - .06 * (1 - np.clip(hb / .12, 0, 1)) ** 2
    ve = hx("#1c2723")[None, None] * (1.35 - .55 * np.clip((yv + 9.03) / 1.4, 0, 1))[..., None] + .16 * (np.exp(-(((Tv[None] + 12 + (yv + 8.33) * 12) / 8) ** 4)) + .55 * np.exp(-(((Tv[None] - 6 + (yv + 8.33) * 12) / 3) ** 4)))[..., None] * hx("#cfdcd8"); cv = np.where(vi_[..., None], ve, cv); rv = np.where(vi_, .10, rv - .08); ep = .30; H.grille(Pv + Nv * dv_[..., None], np.clip(cv, 0, 1), rv, None, "SurfaceImperfections015", 3.0, .15, tour=False, ton=.12); H.grille((Pv - Nv * ep)[::-1], hx(col) * .8, .7, None, "SurfaceImperfections015", 3.0, .2, tour=False)
    k = H.l[-2]; q = k["v"]; f = k["f"]; no = np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 3]] - q[f[:, 0]]); k["f"] = f[:, ::-1] if (no * (q[f].mean(1) - (0, -8.5, 0))).sum() < 0 else f; k = H.l[-1]; q = k["v"]; f = k["f"]; no = np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 3]] - q[f[:, 0]]); k["f"] = f[:, ::-1] if (no * (q[f].mean(1) - (0, -8.5, 0))).sum() > 0 else f
    for v, n_ in ((1.0, (0, -1.0, 0)), (4.0, (0, 1.0, 0))): m_ = (gv.points(Tv[::6], np.array([v]))[0] + gv.points(Tv[::6], np.array([v]))[0] - normales_grille(gv.points(Tv[::6], np.linspace(1, 4, 40)), False)[0 if v < 2 else -1] * ep * 2) / 2; H.ruban(m_, np.tile(n_, (len(m_), 1)), ep * 1.1, .03, col, "SurfaceImperfections015", trame=.2, clair=.10)
    for i in range(len(AVs) - 1):                                  # tranche du haut et du bas
        for j_, nm, sg in ((0, "vh", 1), (3, "vb", -1)): a, b = Cv.pt(j_, AVs[i]), Cv.pt(j_, AVs[i + 1]); c_, d_ = Cv.pt(j_, AVs[i + 1], -.32), Cv.pt(j_, AVs[i], -.32); p.F(f"{nm}_{i}", [d_, c_, b, a] if sg > 0 else [a, b, c_, d_], "x", dens=.6, detail=True)
    for s in (-1, 1):
        a = gv.points(np.array([s * 60.0]), np.array([2.6]))[0, 0]; b = np.array((s * 5.42, -5.55, -.35)); d_ = norm(a - b); n_ = norm(np.array((s, 0, -.12)) - d_ * (np.array((s, 0, -.12)) @ d_)); Rr = np.stack([np.cross(d_, -n_), d_, -n_], 1); L_ = np.linalg.norm(a - b); H.boite((a + b) / 2, (.42, L_ / 2 + .25, .12), col, R=Rr, biseau=.08, seg=3, photo="SurfaceImperfections015", trame=.3); H.cylindre(b + n_ * .10, .62, .13, col, R=Rr @ rot(90), biseau=.05, photo="SurfaceImperfections015"); H.vis(b + n_ * .24, Rr, .26, "#6d7062"); p.pave(f"bras{s}", (a + b) / 2 + n_ * .02, (.52, L_ / 2 + .45, .20), "x", R=Rr, faces="av g d h b", prim=False)
    cagoule(p, H, cag, "fente"); ombre_yeux(p, k=.46); jugulaire(p, H, "#27282a", (4.80, -2.55, -2.35), (4.86, -1.55, .9), (4.78, -1.10, -1.75), a=4.68, zf=-4.92, ym=-.40, fil="#5d5f62", coupelle="#222224"); Rr = repere((-.9, 0, -.45)); H.boite((-4.62, -.62, -3.72), (.42, .42, .12), "#1c1d1f", R=Rr, biseau=.05); H.boite((-4.72, -.62, -3.78), (.20, .20, .10), "#b3241c", R=Rr, biseau=.03, trame=0)
    cuire(t, H, SORTIE, ech=int(os.environ.get("ECH", "18")), sur=int(os.environ.get("SUR", "2"))); return t
if __name__ == "__main__":
    for n in sys.argv[1:]: globals()[n]()
