"""Armures en volumes francs (24/12, 3e direction) : blocs biseautés, arêtes nettes, visages couverts, montée en niveau."""
import sys
import numpy as np
from coupe import *
import matieres as mt
from matieres import M, hx, lisse
import monter as mo
from patrons import torse, manche, pantalon, molle, chargeurs, radio, fil, lacets, communes
from pathlib import Path

RARETE = dict(commun="#9a9a9a", peu_commun="#5cbf4a", rare="#3f8cff", epique="#a64dff", legendaire="#f2b83a", unique="#ff3333")
AV, AR, GA, DR, HT = repere((0, 0, -1)), repere((0, 0, 1)), repere((1, 0, 0)), repere((-1, 0, 0)), repere((0, -1, 0), (0, 0, 1))
def B(c1, c2=None, an=.55, f=1.2, **q):
    """Matière franche : aplat à peine nuancé, arête claire continue, creux sombre."""
    m = M(c1 if callable(c1) else mt.melange(c1, c2 or c1, f), **{**dict(usure=.10, ulum=1.6, seuil=.12, grain=.022, tache=.004, crasse=.55, cc="#08090a", relief=.9, aretes=1.0, brillant=.05, dur=10), **q}); m.an = an; return m
def toile(c1, c2=None, an=.30, pas=.30, e=.035, **q):
    """Toile épaisse (Cordura, coton) : grain fin, trame à peine visible."""
    c0 = c1 if callable(c1) else mt.melange(c1, c2 or c1, 1.2)
    def c(P, N, U): return c0(P, N, U) * (1 + .055 * (np.mod(np.floor(U[:, 0] / .11) + np.floor(U[:, 1] / .11), 2) - .5))[:, None].astype(np.float32)
    return B(c, None, an, **{**dict(grain=.045, ulum=1.45, brillant=0, crasse=.6), **q})
def oc(y, hx_, hz, c, o=0.0, cx=0.0, cz=0.0, hz2=None, dy=None): return rect(y, hx_ + o, hz + o, c + .586 * o, cx, cz, dy, None if hz2 is None else hz2 + o)
def plaque(p, nom, c, R, a, b, e, ch, mat, haut=1.0, bas=1.0, murs="hgbd", mb=None, mm=None, dech=None, piq=None, **k):
    """Plaque biseautée : posée en c, tournée par R (dehors = -z local) ; a, b demi-tailles ; e épaisseur ; ch biseau ; haut, bas : largeur relative."""
    c, R = np.array(c, float), np.array(R); P = lambda q, z: c + R @ np.array((q[0], q[1], -z), float); w = e - (dech if dech is not None else e if e <= .45 else ch)
    A = [(-a * haut, -b), (a * haut, -b), (a * bas, b), (-a * bas, b)]; T = [(x - np.sign(x) * ch, y - np.sign(y) * ch) for x, y in A]; k.setdefault("dev", .7); k.setdefault("prof", .5)
    p.F(f"{nom}_av", [P(q, e) for q in T], mat, lisse="=" + nom, **k)
    for i, n in enumerate("hgbd"):
        j = (i + 1) % 4; p.F(f"{nom}_b{n}", [P(A[i], w), P(A[j], w), P(T[j], e), P(T[i], e)], mb or mat, lisse="=" + nom, **k)
        if n in murs and w > .05: p.F(f"{nom}_m{n}", [P(A[i], 0), P(A[j], 0), P(A[j], w), P(A[i], w)], mm or mat, lisse="=" + nom, **k)
    if piq:
        q = [(x - np.sign(x) * .26, y - np.sign(y) * .26) for x, y in T]
        for i in range(4): p.couture([P(q[i], e), P(q[(i + 1) % 4], e)], .055, None)
    return c, R
def flasque(p, nom, prof, S, mat, **k):
    """Ferme les deux bouts d'un cadre qui fait le tour du visage."""
    for idx, sg in ((2, 1), (7, -1)):
        for i, (a, b) in enumerate(zip(prof, prof[1:])):
            A, C = oc(a[0], *S, a[1])[idx], oc(b[0], *S, b[1])[idx]; D, E = oc(b[0], *S, -.15)[idx], oc(a[0], *S, -.15)[idx]; q = [A, E, D, C] if sg < 0 else [E, A, C, D]
            try: p.F(f"{nom}{sg}_{i}", q, mat, lisse=None, dev=.2, prof=.2, nu=True, dens=.6, **k)
            except SystemExit: pass
def cadre(p, nom, prof, S, mats_, seul=(7, 0, 1), bouts=None, **k):
    """Bandeau à relief autour du visage : profil [(y, avancée)], une matière par étage."""
    for i, (a, b) in enumerate(zip(prof, prof[1:])): v = mats_[i].startswith("verre"); p.fourreau(f"{nom}{i if v else 'x'}", [oc(a[0], *S, a[1]), oc(b[0], *S, b[1])], mats_[i], seul=seul, lisse="=", dev=.5, nu=v, **k)
    if bouts: flasque(p, nom + "_f", prof, S, bouts)
def insigne(b, pos, R):
    b.sur("left_arm", False); c, R = plaque(b, "insigne", pos, R, .95, .95, .20, .09, "patch_b", dev=.4); b.boite(c - R[:, 2] * .20, (.70, .70, .07), .04, "patch", R=R)
    for i in range(4): x, y = [(-1, -1), (1, -1), (1, 1), (-1, 1)][i]; u, v = [(-1, -1), (1, -1), (1, 1), (-1, 1)][(i + 1) % 4]; b.couture([c - R[:, 2] * .2 + R @ np.array((x * .80, y * .80, 0)), c - R[:, 2] * .2 + R @ np.array((u * .80, v * .80, 0))], .05, None)
def vis(p, pts, r=.20, mat="vis", e=.07):
    for c, R in pts: p.cyl(np.array(c) - np.array(R)[:, 2] * e, r, .10, mat, R=np.array(R) @ rot(90), r=.05); p.boite(np.array(c) - np.array(R)[:, 2] * (e + .10), (r * .62, .045, .05), .02, None, R=np.array(R) @ rot(0, 0, 35), op="-")
def sangle(p, a, b, R, l, mat="sangle", e=.09, r=.05):
    a, b = np.array(a, float), np.array(b, float); d = b - a; n = np.linalg.norm(d); d = d / n; z = np.array(R)[:, 2]; x = np.cross(d, z); p.boite((a + b) / 2, (l / 2, n / 2, e), r, mat, R=np.stack([x, d, z], 1))
def tour(p, y, hx_, hz, c, l, mat="sangle", cx=0.0, cz=0.0, e=.10, sauf=(), hz2=None): p.ceinture(oc(y, hx_, hz, c, cx=cx, cz=cz, hz2=hz2), l, e, mat, r=.05, sauf=sauf)
def botte(p, mat, sem, haut, e, bout, cx=-.12, c=.7, cou=9.7, sauf=(), bas=12.35, es=.85, talon=.15, bm=None, part="right_leg", **k):
    """Chaussure montante : tige, cou-de-pied, coque ; semelle épaisse en relief franc."""
    p.sur(part); k.setdefault("lisse", "="); A = [oc(haut, e, e, c, cx=cx)] + ([oc(cou, e, e, c, cx=cx)] if cou > haut + .3 else []) + [rect(10.9, e + .12, bout - .25, c + .15, cx, 0, hz2=e + .12), rect(bas - es, e + .2, bout + .02, c + .2, cx, 0, hz2=e + .22)]; p.fourreau("tige", A, mat, sauf=sauf, **k)
    S = [rect(bas - es, e + .42, bout + .30, c + .15, cx, 0, hz2=e + .42), rect(bas, e + .36, bout + .22, c + .15, cx, 0, hz2=e + .36)]; p.fourreau("semelle", S, sem, haut=True, lisse="=", dev=.4); q = rect(bas, e + .3, bout + .1, 0, cx, 0, hz2=e + .3); p.F("dessous_0", [q[0], q[1], q[2], q[3]], sem, dens=.3, nu=True); return A
def boule(p, c, r, mat): p.ell(c, (r, r, r), mat)
def verre(fn):
    def peint(c, q, w, h):
        s, v = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h); co, al = fn(s, v, w, h); return np.asarray(co, np.float32), np.asarray(al, np.float32)
    return peint
def lueur_ambre(s, v, w, h):
    """Fente vitrée épaisse : ambre vif au milieu, plus sombre aux bords, liseré profond."""
    t = np.abs(v - .52) * 2; k = np.exp(-(t / .62) ** 2.4)[..., None]; c = np.array([.42, .13, .01]) * (1 - k) + np.array([1.0, .66, .13]) * k; r = np.exp(-((v - .24) / .09) ** 2)[..., None] * .35; c = c * (1 - r) + np.array([1.0, .93, .72]) * r
    b = np.minimum(1, np.minimum(v * h, (1 - v) * h) / 1.4)[..., None]; return np.clip(c * (.35 + .65 * b), 0, 1), np.ones_like(v)
def lunettes(c0, c1, a=1.0, ref=.55):
    def f(s, v, w, h):
        k = v[..., None]; c = np.array(c0) * (1 - k) + np.array(c1) * k; d = s + v * .55; r = (np.exp(-((d - .42) / .10) ** 4) + .6 * np.exp(-((d - .64) / .04) ** 4))[..., None] * ref * (1 - .6 * k); c = c * (1 - r) + r; return np.clip(c, 0, 1), np.full_like(v, a) + (1 - a) * r[..., 0]
    return verre(f)
def vitrer(p, mat, y0, y1, c0, c1, a=1.0, ref=.6, bandes=((-1.7, .75, 1.0), (.15, .26, .6)), pente=.62):
    """Verre teinté peint d'après la place dans l'espace : le reflet passe d'une facette à l'autre sans cassure."""
    def f(P):
        k = np.clip((P[:, 1] - y0) / (y1 - y0), 0, 1)[:, None]; c = np.array(c0) * (1 - k) + np.array(c1) * k; d = P[:, 0] + np.sign(P[:, 0]) * 0 + (P[:, 1] - (y0 + y1) / 2) * pente; r = np.zeros(len(P))
        for x, l, g in bandes: r = np.maximum(r, g * np.exp(-((d - x) / l) ** 6))
        cote = np.clip((np.abs(P[:, 0]) - 3.4) / 1.8, 0, 1); r = np.maximum(r * (1 - cote), .30 * np.exp(-((np.abs(P[:, 0]) - 4.6) / .28) ** 4))[:, None] * ref * (1 - .45 * k); b = np.minimum(1, np.minimum(P[:, 1] - y0, y1 - P[:, 1]) / .35 + .45)[:, None]; return np.clip((c * (1 - r) + np.array((.90, .95, 1.0)) * r) * np.clip(b, .4, 1), 0, 1), a + (1 - a) * np.clip(r[:, 0] * 1.6, 0, 1)
    def g(fa):
        def peint(c, q, w, h):
            s, v = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h); co, al = f(mo.coins(fa, s.ravel(), v.ravel())[:, :3]); return co.reshape(h, w, 3).astype(np.float32), al.reshape(h, w).astype(np.float32)
        return peint
    for fa in p.f:
        if fa.mat == mat: fa.peint = g(fa)
def ecusson(p, c, R, coul, l=.95):
    """Petit écusson carré de la rareté, cousu à l'épaule gauche."""
    c, R = np.array(c, float), np.array(R); p.boite(c, (l, l, .16), .07, "patch_b", R=R); p.boite(c - R[:, 2] * .06, (l * .74, l * .74, .17), .05, "patch", R=R)
    for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): q = [c - R[:, 2] * .17 + R @ np.array((x * l * .87, y * l * .87, 0)) for x, y in (a, b)]; p.couture(q, .05, "#c9c9c9", pas=.36)

# ================================================================================================= TITAN (unique) : le colosse
def titan():
    t = mo.Tenue("titan3", (1024, 512), dict(plaque=B("#5b6064", "#606569", .75, ulum=1.55, brillant=.08), plaque2=B("#34373b", "#383b3f", .75, ulum=1.95), noirc=B("#1d1f22", None, .55, ulum=2.3), toile_n=toile("#1f2019", "#23241c", ulum=1.6), sangle=toile("#141517", None, .4, pas=.22, ulum=2.2), poche=toile("#64543a", "#6b5b40", .5), ambre=B("#f0940f", None, .5, ulum=1.25, crasse=.35), vis=B("#8b9197", None, .5, brillant=.25), cordura3=toile("#41422f", "#464733", .6, ulum=1.55), cordura=toile("#383929", "#3d3e2d", .6, ulum=1.6), cordura2=toile("#2b2c21", "#2f3024", .6, ulum=1.75), sangle2=toile("#26282b", None, .5, ulum=2.0), cuir_n=B("#26241f", "#2c2a25", .5, ulum=2.0), gomme=B("#17171a", None, .5, ulum=2.4), verre_l=M(mt.uni("#ff9a1f"), usure=0, crasse=0, relief=0), patch=B(RARETE["unique"], None, .3, crasse=.3), patch_b=B("#121214", None, .2)), contraste=1.25)
    # ---- casque intégral
    p = t.piece("head", cache_cheveux=True).sur("head"); G, N = "plaque", "noirc"; S = (5.15, 5.25, 1.8)
    A = [oc(-10.4, 3.3, 3.45, 1.25), oc(-9.35, 4.85, 4.95, 1.75), oc(-6.5, *S), oc(-2.0, *S), oc(-.3, 4.7, 4.75, 1.6)]
    p.fourreau("coque", A, G, lisse="=", haut=G, sauf={(2, 0), (2, 1), (2, 7), (3, 0), (3, 1), (3, 7)})
    q = [(-6.95, .02), (-6.45, .85), (-5.55, .85), (-5.25, .22), (-3.85, .22), (-3.50, .95), (-2.35, 1.15), (-.55, .75), (.15, -.35)]; m = [N, N, N, "verre_l", N, G, G, N]
    for i, (a, b) in enumerate(zip(q, q[1:])): p.fourreau(f"masque{'v' if i == 3 else 'h' if i < 3 else 'b'}{i if i == 3 else ''}", [oc(a[0], *S, a[1]), oc(b[0], *S, b[1])], m[i], seul=(7, 0, 1), lisse="=", dev=.5, nu=(i == 3))
    for f in p.f:
        if f.mat == "verre_l": f.peint = verre(lueur_ambre); f.lueur = False
    plaque(p, "front", (0, -8.05, -5.02), repere((0, -.10, -1)), 2.55, 1.15, .62, .40, "plaque2", haut=.80)
    for s in (-1, 1):
        R = GA if s > 0 else DR; plaque(p, f"joue{s}", (s * 5.12, -4.25, -.75), R, 2.95, 2.35, 1.05, .50, "plaque2"); c = (s * 6.17, -4.45, -.55); plaque(p, f"ecou{s}", c, R, 1.35, 1.35, .42, .32, N)
        p.boite((s * 6.60, -4.45, -.55), (.16, .16, .62), .06, "ambre"); vis(p, [((s * 6.17, y, z), R) for y in (-6.0, -2.5) for z in (-2.7, 1.2)], .22)
        for j in range(3): c = np.array((s * 2.55, -1.75 + j * .48, -6.62)); p.boite(c, (.62, .12, .35), .06, "noir", op="-")                              # ouïes du menton
    plaque(p, "menton", (0, -1.45, -6.38), repere((0, .12, -1)), 1.25, 1.05, .42, .30, "plaque2"); plaque(p, "nuque", (0, -3.4, 5.22), AR, 3.1, 2.7, .85, .5, "plaque2"); molle(p, "ar", (-4.7, -3.5, -2.3), -2.3, 2.3, "sangle", h=.55)
    # ---- buste : plastron en deux étages, col énorme qui monte au menton
    v = t.piece("vest").sur("body"); T = "cordura"; Z = "x"; v.fourreau("souple", [oc(-.15, 4.7, 3.3, .9), oc(.7, 5.65, 3.85, 1.1), oc(9.8, 5.65, 3.85, 1.1), oc(10.4, 5.1, 3.4, .9)], "toile_n", lisse="=")
    plaque(v, "haut_av", (0, 3.35, -3.8), AV, 5.25, 2.75, 2.35, .85, G, bas=.93); plaque(v, "bas_av", (0, 8.35, -3.8), AV, 4.55, 1.70, 1.30, .50, T, bas=.88, piq=Z)
    plaque(v, "haut_ar", (0, 3.5, 3.8), AR, 5.15, 3.0, 1.70, .70, T, bas=.93, piq=Z); plaque(v, "bas_ar", (0, 8.4, 3.8), AR, 4.4, 1.6, 1.0, .45, "cordura2", bas=.9)
    for s in (-1, 1): plaque(v, f"flanc{s}", (s * 5.6, 6.7, 0), GA if s > 0 else DR, 2.5, 2.9, .75, .40, "cordura2")
    dy = lambda x, z: -1.15 * min(1, max(0, z + 3) / 4); v.fourreau("col", [oc(-2.25, 7.6, 6.95, 2.4, dy=dy), oc(.75, 7.35, 6.55, 2.3), oc(1.9, 5.2, 4.2, 1.4)], "cordura3", lisse="="); v.fourreau("col_l", [oc(.6, 5.5, 4.8, 1.7), oc(-2.45, 6.35, 5.7, 2.0, dy=dy), oc(-2.75, 7.1, 6.45, 2.2, dy=dy), oc(-2.25, 7.6, 6.95, 2.4, dy=dy)], "noirc", lisse="=")
    K = oc(-.7, 7.48, 6.75, 2.35); v.ceinture(K, .62, .10, "sangle", r=.05); v.boucle((0, -.7, -6.85), AV, 1.7, 1.1, "vis", .16); [v.boite((s * 2.2, -.7, -6.9), (.42, .36, .10), .04, "ambre") for s in (-1, 1)]
    for s in (-1, 1):                                              # bretelles épaisses, boucles, tirettes ambre
        plaque(v, f"bret{s}", (s * 3.55, 2.15, -6.12), AV, .78, 1.45, .40, .20, "sangle2"); v.boucle((s * 3.55, 2.75, -6.52), AV, 1.4, .9, "vis", .14); v.boite((s * 3.55, 4.15, -6.2), (.36, .52, .10), .04, "ambre")
        for y in (5.2, 8.2): sangle(v, (s * 6.38, y, -1.8), (s * 6.38, y, 1.8), GA if s > 0 else DR, .62, "sangle"); v.boucle((s * 6.46, y, -.2), GA if s > 0 else DR, 1.0, .85, "noirc", .14)
    v.sur("body"); v.boite((0, 3.55, -6.16), (2.1, 1.05, .12), .06, "cordura2"); v.couture([(-1.85, 2.75, -6.28), (1.85, 2.75, -6.28), (1.85, 4.35, -6.28), (-1.85, 4.35, -6.28), (-1.85, 2.75, -6.28)], .055, None); v.boite((0, 3.55, -6.27), (1.45, .30, .08), .04, "sangle")
    for i in range(3):                                             # chargeurs sur l'étage du bas
        x = (i - 1) * 2.62; plaque(v, f"ch{i}", (x, 8.45, -5.08), AV, 1.14, 1.5, 1.10, .28, "poche"); v.boite((x, 7.6, -6.20), (1.16, .60, .09), .05, "poche"); v.boite((x, 8.2, -6.30), (.32, .52, .08), .03, "sangle")
    molle(v, "ar", (2.4, 3.5, 4.6), -3.5, 3.5, "sangle", h=.58); sangle(v, (-1.6, 1.2, 5.5), (1.6, 1.2, 5.5), AR, .75, "sangle", e=.22)
    for s in (-1, 1): plaque(v, f"par{s}", (s * 2.2, 8.4, 4.75), AR, 1.65, 1.6, 1.35, .35, "poche"); v.boite((s * 2.2, 7.55, 6.15), (1.65, .65, .09), .05, "poche"); v.boite((s * 2.2, 8.3, 6.23), (.36, .44, .08), .03, "sangle")
    # ---- ceinture, pan du bas-ventre
    g = t.piece("legs"); pantalon(g, "toile_n", bas=11.0, e=2.45, c=.5, pli=.12, etages=1, ceinture=None, lisse="="); g.sur("body"); g.fourreau("ceint", [oc(10.0, 5.2, 3.6, 1.0), oc(12.35, 5.25, 3.65, 1.0)], "toile_n", lisse="=")
    tour(g, 11.25, 5.2, 3.6, 1.0, 1.35, "sangle", e=.16); g.boucle((0, 11.25, -3.9), AV, 2.1, 1.5, "vis", .16)
    plaque(g, "pan", (0, 13.8, -3.75), AV, 2.25, 2.2, .80, .38, T, bas=.80, piq=Z); molle(g, "av", (13.1, 14.3), -1.4, 1.4, "sangle", h=.5)
    for s in (-1, 1): plaque(g, f"poc{s}", (s * 5.3, 11.6, .3), GA if s > 0 else DR, 1.6, 1.5, 1.05, .32, "poche"); g.boite((s * 6.4, 10.85, .3), (.09, .58, 1.6), .05, "poche"); g.boite((s * 6.48, 11.55, .3), (.08, .4, .34), .03, "sangle")
    # ---- cuisses, genoux, tibias, bottes larges
    g.sur("right_leg"); D = DR; plaque(g, "cuisse", (-.55, 3.0, -2.42), AV, 2.40, 2.25, 1.25, .50, T, piq=Z); plaque(g, "cuisse_c", (-2.42, 3.1, .1), D, 2.2, 2.4, 1.35, .50, G)
    for y in (2.0, 4.2): sangle(g, (-3.80, y, -1.4), (-3.80, y, 1.6), D, .55, "sangle")
    g.boucle((-3.90, 2.0, .2), D, .95, .8, "noirc", .13); g.boite((-3.92, 4.2, -.75), (.09, .33, .52), .04, "ambre"); molle(g, "av", (2.5, 3.65), -2.2, 1.1, "sangle", h=.5)
    k = t.piece("knees").sur("right_leg"); plaque(k, "genou", (-.55, 6.3, -2.45), AV, 2.48, 1.35, 2.05, .72, G); plaque(k, "genou2", (-.55, 6.25, -4.48), AV, 1.35, .60, .30, .2, "plaque2"); k.fourreau("sgen", [oc(5.5, 2.56, 2.56, 0, cx=-.1), oc(7.1, 2.56, 2.56, 0, cx=-.1)], "sangle", sauf=(0,), lisse="=")
    f = t.piece("feet").sur("right_leg"); plaque(f, "tibia", (-.55, 9.2, -2.5), AV, 2.42, 1.65, 1.55, .55, G); plaque(f, "tibia_c", (-2.6, 9.1, .1), D, 2.25, 1.75, 1.05, .42, T, piq=Z); f.boite((-.55, 9.2, -4.06), (1.25, .62, .12), .08, "plaque2")
    botte(f, "cuir_n", "gomme", 7.9, 2.92, 4.65, cx=-.95, es=1.1, c=.8); tour(f, 10.5, 2.95, 3.1, .8, .6, "sangle", cx=-.95)
    # ---- manches, grosses épaulières carrées, brassards, gants
    b = t.piece("chest"); torse(b, "toile_n", bas=11.8, etages=1, haut=-.3, lisse="="); manche(b, "toile_n", bas=9.3, e=2.45, epaule=2.9, pli=.10, lisse="="); b.sur("right_arm"); q = lambda k: (lambda x, z: k * max(0.0, x + 7.4))
    b.fourreau("ep", [oc(-6.35, 2.25, 2.6, 1.0, cx=-4.25, dy=q(.16)), oc(-5.0, 4.05, 4.1, 1.4, cx=-3.45, dy=q(.20)), oc(-.1, 4.25, 4.3, 1.4, cx=-3.5), oc(.95, 3.5, 3.6, 1.2, cx=-3.1)], T, haut=T, lisse="=")
    plaque(b, "ep_c", (-7.62, -2.45, 0), D, 2.75, 1.75, .65, .38, G); b.boite((-8.28, -1.55, 0), (.09, .16, 2.05), .04, "ambre"); plaque(b, "ep_a", (-3.6, -2.35, -4.18), AV, 1.55, 1.35, .40, .22, "plaque2"); tour(b, 1.75, 2.5, 2.5, .7, .75, "sangle", cx=-1.0, e=.14); b.boucle((-3.62, 1.75, 0), D, 1.1, .95, "noirc", .14)
    m = t.piece("hands").sur("right_arm"); cx = -2.1; m.fourreau("brass", [oc(3.15, 2.75, 2.75, .9, cx=-1.4), oc(3.95, 3.45, 3.45, 1.1, cx=cx), oc(7.95, 3.35, 3.35, 1.1, cx=cx), oc(8.55, 2.75, 2.75, .9, cx=-1.4)], "cordura2", lisse="="); plaque(m, "brass_c", (-5.5, 5.95, 0), D, 2.35, 1.85, .75, .40, G); [tour(m, y, 3.43, 3.43, 1.1, .5, "sangle", cx=cx, sauf=(6,)) for y in (4.75, 7.1)]
    m.fourreau("gant", [oc(8.2, 2.72, 2.72, .8, cx=-1.35), oc(10.75, 2.6, 2.6, .8, cx=-1.35)], "cuir_n", bas=True, lisse="="); plaque(m, "phal", (-4.0, 9.55, 0), D, 1.9, .65, .44, .28, "plaque2"); insigne(b, (3.6, -2.35, -4.58), AV)
    return t

# ================================================================================================= VIPÈRE (rare) : opérateur moderne
def vipere():
    cam = mt.camo(["#b39a6d", "#8b6b45", "#584530", "#cbb78d"], f=.20, g=4, seuils=(.05, .20, .27), et=(1.0, 1.5, 1.0)); t = mo.Tenue("vipere3", (1024, 512), dict(camo=toile(cam, None, .25, crasse=.5), casque=B("#a68d61", "#ad9468", .75, ulum=1.4), kaki=toile("#686743", "#6e6d48", .6, ulum=1.5), kaki2=toile("#53532f", "#585834", .6, ulum=1.6), brun=toile("#6b4e31", "#715436", .55, ulum=1.5), sangle=toile("#2c2c22", None, .4, ulum=1.9), noirc=B("#212326", None, .6, ulum=2.2), plast=B("#34373a", None, .6, ulum=1.8), vis=B("#73787d", None, .5), cheche=toile(mt.keffieh("#c4ae83", "#6a4c30", .62), None, .15, crasse=.7), gant=B("#4a3826", "#503d2a", .5, ulum=1.7), botte=B("#9c7d51", "#a38458", .6, ulum=1.4), gomme=B("#2e2620", None, .5, ulum=1.9), ambre=B("#e8641b", None, .4, ulum=1.3), lacet=B("#5b4a33", None, .3), verre_o=M(mt.uni("#ff9a1f"), usure=0, crasse=0, relief=0), patch=B(RARETE["rare"], None, .3, crasse=.3), patch_b=B("#1c1d1f", None, .2)), contraste=1.2)
    p = t.piece("head", cache_cheveux=True).sur("head"); H = "casque"; N = "noirc"
    yb = lambda x, z: -6.2 if z < -4.4 else -5.75 if z < 0 else -2.7
    A = [oc(-9.95, 3.2, 3.4, 1.25), oc(-8.95, 4.72, 4.9, 1.65), oc(-6.9, 4.98, 5.15, 1.7), oc(0, 4.98, 5.15, 1.7, dy=yb)]; p.fourreau("coque", A, H, lisse="=", haut=H); p.fourreau("ourlet", [A[-1], oc(.02, 4.98, 5.15, 1.7, -.5, dy=yb)], N, lisse="=", nu=True, dens=.5)
    plaque(p, "platine", (0, -7.75, -5.05), repere((0, -.08, -1)), 1.05, 1.0, .55, .28, N, bas=.8); p.boite((0, -7.7, -5.62), (.42, .5, .16), .05, "noir", op="-")
    for s in (-1, 1):
        R = GA if s > 0 else DR; plaque(p, f"rail{s}", (s * 4.93, -6.65, .35), R, 2.75, .50, .45, .20, N); [p.boite((s * 5.40, -6.65, .35 + z), (.10, .30, .13), .03, None, op="-") for z in (-1.8, -1.1, -.4, .4, 1.1, 1.8)]
        plaque(p, f"ecou{s}", (s * 4.55, -3.55, .15), R, 1.65, 1.85, 1.25, .50, "kaki2"); p.boite((s * 5.82, -3.55, .15), (.10, .95, .78), .06, "plast"); p.boite((s * 5.92, -3.0, .15), (.07, .10, .5), .03, "noir", op="-")
    p.tube("micro", (5.35, -2.35, -1.2), (4.15, -1.75, -5.35), .15, N, n=4, detail=True); p.pave("micro_b", (3.45, -1.62, -5.6), (.80, .34, .30), N, r=.12, faces="av g d h b", detail=True)
    plaque(p, "contrepoids", (0, -6.3, 5.1), AR, 1.7, 1.25, .85, .35, "kaki2", piq="#9a9870"); [p.boite(q, (1.05, .07, 1.35), .04, "kaki2") for q in ((-2.1, -9.62, .2),)] if False else None
    S = (4.72, 4.86, 1.35); q = [(-6.15, .02), (-5.85, .72), (-5.50, .78), (-5.32, .50), (-3.62, .50), (-3.42, .80), (-3.05, .74), (-2.75, .02)]; cadre(p, "lun", q, S, [N, N, N, "verre_o", N, N, N], bouts=N)
    for s in (-1, 1): q = [(s * 4.9, -5.25, -3.65), (s * 4.9, -5.25, .4), (s * 4.9, -4.05, .4), (s * 4.9, -4.05, -3.65)]; p.F(f"elast{s}_0", q if s > 0 else [q[1], q[0], q[3], q[2]], "sangle", dens=.6)
    vitrer(p, "verre_o", -5.32, -3.62, (1.0, .60, .12), (.62, .19, .02), 1.0, .62, bandes=((-1.6, .55, 1.0), (-.35, .17, .6)), pente=.9)
    # chèche sur la bouche et le cou
    c = t.piece("face").sur("head"); c.fourreau("cag", [oc(-6.6, 4.14, 4.14, 0), oc(-3.0, 4.14, 4.14, 0)], "brun", lisse="="); c.fourreau("chm", [oc(-3.35, 4.35, 4.45, .65), oc(-2.75, 4.68, 5.02, 1.35), oc(-1.55, 4.62, 4.95, 1.30), oc(-.95, 4.80, 5.12, 1.45), oc(.25, 4.75, 4.85, 1.4)], "cheche", lisse="=", pli=("tour", .16))
    c.sur("body"); c.fourreau("chc", [oc(-.75, 4.7, 3.9, 1.3), oc(-.1, 5.35, 4.75, 1.6), oc(.85, 5.55, 4.95, 1.7), oc(1.75, 4.9, 3.8, 1.4)], "cheche", lisse="=", pli=("tour", .2)); plaque(c, "pointe", (-.6, 2.7, -3.95), repere((0, -.10, -1)), 1.7, 1.55, .75, .40, "cheche", bas=.35)
    # chemise de combat
    b = t.piece("chest"); torse(b, "camo", bas=12.3, etages=1, haut=-.3, hx_=4.55, hz=2.75, pli=.14, lisse="="); manche(b, "camo", bas=8.7, e=2.44, eb=2.38, c=.6, epaule=2.95, pli=.11, lisse="="); b.sur("right_arm"); plaque(b, "coude", (-3.35, 3.9, .55), DR, 1.35, 1.45, .38, .22, "brun", piq="#a98a60"); plaque(b, "poche_br", (-3.38, -.35, 0), DR, 1.25, 1.35, .42, .20, "camo", piq="#d8c79c"); insigne(b, (3.72, -.35, 0), GA)
    # porte-plaques
    v = t.piece("vest").sur("body"); v.fourreau("sangle_v", [oc(3.6, 4.95, 3.2, .95), oc(4.1, 5.15, 3.4, 1.0), oc(9.0, 5.15, 3.4, 1.0), oc(9.5, 4.9, 3.15, .95)], "kaki2", lisse="="); Z = "#a5a37a"
    plaque(v, "pl_av", (0, 5.05, -3.05), AV, 4.15, 4.35, 1.05, .50, "kaki", haut=.86, piq=Z); plaque(v, "pl_ar", (0, 5.05, 3.05), AR, 4.15, 4.35, 1.05, .50, "kaki", haut=.86, piq=Z)
    for s in (-1, 1): v.pave(f"bret{s}", (s * 3.15, -.12, 0), (.95, .52, 3.45), "kaki", r=.12, faces="av ar g d h", detail=False, dev=.5); v.boucle((s * 3.0, 1.55, -4.0), AV, 1.35, .75, N, .14); [v.boite((s * 5.22, y, 0), (.10, .30, 2.1), .04, "sangle") for y in (4.9, 6.4, 7.9)]
    molle(v, "av", (3.2, 4.2), -3.0, 3.0, "sangle", h=.5); molle(v, "ar", (4.6, 5.6, 6.6, 7.6), -3.1, 3.1, "sangle", h=.5); sangle(v, (-1.3, 1.45, 4.1), (1.3, 1.45, 4.1), AR, .6, "sangle", e=.2); v.boite((0, 2.35, -4.12), (1.9, .5, .10), .05, "kaki2")
    for i in range(3): x = (i - 1) * 2.42; plaque(v, f"mag{i}", (x, 5.35, -4.05), AV, .95, .80, .85, .20, N, murs="hgd"); plaque(v, f"pmag{i}", (x, 7.35, -4.05), AV, 1.14, 1.55, 1.10, .26, "kaki2", piq=Z); v.boite((x, 6.5, -5.2), (.24, .85, .08), .04, "sangle"); v.boite((x, 7.25, -5.28), (.24, .12, .07), .03, "ambre")
    v.pave("radio", (3.55, 3.4, 4.75), (.95, 1.9, .62), "plast", r=.14, R=AR, faces="av g d h b", detail=False); v.tube("antenne", (4.05, 1.6, 4.75), (4.05, -5.6, 4.95), .17, N, n=3, detail=True); v.boite((3.55, 2.75, 5.40), (.6, .35, .06), .03, "noir", op="-"); v.boite((3.55, 4.2, 5.36), (.62, .10, .07), .03, "noir", op="-")
    plaque(v, "sac_dos", (-1.2, 7.4, 4.05), AR, 2.6, 1.75, 1.25, .45, "kaki2", piq=Z); v.boite((-1.2, 6.55, 5.32), (2.0, .10, .08), .03, "noirc")
    # pantalon, ceinture, holster
    g = t.piece("legs"); pantalon(g, "camo", bas=11.2, e=2.36, c=.5, pli=.13, etages=1, ceinture=None, lisse="="); g.sur("body"); g.fourreau("ceint", [oc(10.2, 4.75, 3.05, .9), oc(12.35, 4.8, 3.1, .9)], "camo", lisse="="); tour(g, 11.3, 4.75, 3.05, .9, 1.15, "sangle", e=.16); g.boucle((0, 11.3, -3.3), AV, 1.7, 1.2, "plast", .15)
    for x, w in ((-3.4, 1.0), (3.3, 1.15)): plaque(g, f"pc{x}", (x, 11.4, -3.2), AV, w, 1.05, .85, .26, "kaki2", piq=Z)
    plaque(g, "pcs", (4.95, 11.6, .4), GA, 1.5, 1.35, .95, .30, "kaki2", piq=Z)
    g.sur("right_leg", False); plaque(g, "holster", (-2.42, 3.9, -.2), DR, 1.25, 2.0, .95, .30, N, bas=.8); g.pave("crosse", (-2.98, 1.35, .55), (.95, 1.0, .36), "plast", r=.12, R=DR @ rot(0, 0, -16), faces="av g d h", detail=False); g.fourreau("sgh", [oc(3.2, 2.42, 2.42, .5, cx=-.1), oc(4.0, 2.42, 2.42, .5, cx=-.1)], "sangle", lisse="=", sauf=(6,))
    g.sur("left_leg", False); plaque(g, "pcuisse", (2.42, 3.6, 0), GA, 1.55, 1.75, .85, .28, "camo", piq="#d8c79c"); g.boite((3.25, 2.55, 0), (.10, .55, 1.5), .05, "brun")
    k = t.piece("knees").sur("right_leg"); plaque(k, "genou", (-.1, 5.95, -2.35), AV, 1.75, 1.55, 1.10, .50, N); plaque(k, "genou2", (-.1, 5.75, -3.43), AV, 1.0, .75, .24, .16, "plast"); [k.fourreau(f"sg{i}", [oc(y, 2.45, 2.45, 0, cx=-.1), oc(y + .62, 2.45, 2.45, 0, cx=-.1)], "sangle", sauf=(0,), lisse="=") for i, y in enumerate((4.75, 6.55))]
    f = t.piece("feet"); botte(f, "botte", "gomme", 8.3, 2.42, 3.55, cx=-.1); lacets(f, 8.8, 10.5, 0, n=4, l=1.3, fil="lacet", oeil="noirc", cx=-.1); tour(f, 8.55, 2.42, 2.42, .7, .45, "brun", cx=-.1)
    m = t.piece("hands").sur("right_arm"); m.fourreau("gant", [oc(7.95, 2.52, 2.52, .7, cx=-1.0), oc(8.75, 2.6, 2.6, .7, cx=-1.0), oc(10.6, 2.42, 2.42, .7, cx=-1.0)], "gant", bas=True, lisse="="); plaque(m, "phal", (-3.5, 9.45, 0), DR, 1.65, .5, .35, .2, N); tour(m, 8.4, 2.55, 2.55, .7, .5, "sangle", cx=-1.0)
    return t
# ================================================================================================= BÉLIER (épique) : police d'intervention
def belier():
    Z = "x"; t = mo.Tenue("belier3", (1024, 512), dict(marine=toile("#324360", "#374967", .6, ulum=1.7), marine2=toile("#263652", "#2a3b59", .55, ulum=1.8), graph=B("#4d535c", "#52585f", .75, ulum=1.6), graph2=B("#363b43", "#3a3f47", .75, ulum=1.8), combi=toile("#2b323f", "#303745", .3, ulum=1.6), noirc=B("#1b1e23", None, .6, ulum=2.4), cagoule=toile("#1c1e22", None, .2, ulum=1.8), sangle=toile("#14161a", None, .45, ulum=2.3), clair=B("#9aa7b6", "#a3b0be", .4, ulum=1.25, crasse=.4), plast=B("#2b2f35", None, .6, ulum=1.9), vis=B("#79828c", None, .5, brillant=.2), cuir_n=B("#1f2126", "#23252b", .6, ulum=2.1), gomme=B("#141519", None, .5, ulum=2.5), orange=B("#d9621a", None, .4, ulum=1.3), verre_b=M(mt.uni("#6fa9de"), usure=0, crasse=0, relief=0, alpha=.7), patch=B(RARETE["epique"], None, .3, crasse=.3), patch_b=B("#101114", None, .2)), contraste=1.25)
    p = t.piece("head", cache_cheveux=True).sur("head"); H, N = "graph2", "noirc"
    yb = lambda x, z: -6.1 if z < -4.4 else -5.6 if z < 0 else -1.35
    A = [oc(-10.15, 3.3, 3.5, 1.3), oc(-9.1, 4.9, 5.08, 1.7), oc(-6.8, 5.15, 5.3, 1.75), oc(0, 5.15, 5.3, 1.75, dy=yb)]; p.fourreau("coque", A, H, lisse="=", haut=H); p.fourreau("ourlet", [A[-1], oc(.02, 5.15, 5.3, 1.75, -.55, dy=yb)], N, lisse="=", nu=True, dens=.5)
    S = (5.1, 5.25, 1.7); q = [(-7.75, .02), (-7.45, .80), (-6.55, .95), (-6.35, .70), (-3.7, 1.15), (-1.05, .95), (-.95, 1.12), (-.45, 1.05), (-.35, .30)]; cadre(p, "vis", q, S, [N, "graph", N, "verre_b", "verre_b", N, N, N], bouts=N)
    for s in (-1, 1): q = [(s * 4.05, -6.5, -3.6), (s * 5.3, -6.5, -3.6), (s * 5.3, -.4, -3.6), (s * 4.05, -.4, -3.6)]; p.F(f"joue_int{s}_0", q if s > 0 else [q[1], q[0], q[3], q[2]], N, dens=.4, nu=True)
    vitrer(p, "verre_b", -6.35, -1.05, (.30, .47, .68), (.09, .16, .27), .66, .62)
    for s in (-1, 1):
        R = GA if s > 0 else DR; plaque(p, f"pivot{s}", (s * 5.12, -5.2, -1.65), R, 2.0, 1.75, 1.15, .45, "graph"); plaque(p, f"piv{s}", (s * 6.27, -5.2, -1.65), R, .85, .85, .30, .20, N); p.boite((s * 6.6, -5.2, -1.65), (.10, .10, .62), .04, "vis"); p.boite((s * 5.3, -7.95, .6), (.12, .32, 2.6), .05, N)
    plaque(p, "nuque", (0, -3.6, 5.27), AR, 3.0, 2.1, .60, .35, N); plaque(p, "bande", (0, -7.9, 5.28), AR, 2.6, .55, .14, .06, "clair")
    c = t.piece("face").sur("head"); c.fourreau("cag", [oc(-7.0, 4.16, 4.16, 0), oc(.35, 4.16, 4.16, 0)], "cagoule", lisse="="); plaque(c, "lun", (0, -3.75, -4.16), AV, 3.7, .95, .55, .28, N); c.boite((0, -3.75, -4.72), (3.2, .58, .06), .05, "plast")
    c.fourreau("cou", [oc(-.9, 4.35, 4.0, 1.0), oc(.4, 5.0, 4.2, 1.3), oc(1.4, 4.7, 3.4, 1.2)], "cagoule", lisse="=")
    # combinaison
    b = t.piece("chest"); torse(b, "combi", bas=12.3, etages=1, haut=-.3, hx_=4.6, hz=2.8, pli=.10, lisse="="); manche(b, "combi", bas=8.8, e=2.45, epaule=2.9, pli=.14, lisse="="); b.sur("right_arm")
    b.fourreau("ep", [oc(-3.45, 2.1, 2.1, .8, cx=-1.45), oc(-2.75, 2.85, 2.85, 1.0, cx=-1.45), oc(.35, 2.95, 2.95, 1.0, cx=-1.5), oc(.9, 2.6, 2.6, .85, cx=-1.35)], "marine", haut="marine", lisse="="); plaque(b, "ep_c", (-4.38, -1.2, 0), DR, 1.7, 1.05, .38, .24, "marine2"); [b.couture([(-4.76, -1.95, z), (-4.76, -.45, z)], .06, None) for z in (-.7, .7)]; tour(b, 1.85, 2.5, 2.5, .7, .6, "sangle", cx=-1.0, e=.12); insigne(b, (1.6, -1.15, -2.86), AV)
    # porte-plaques, col bas
    v = t.piece("vest").sur("body"); v.fourreau("souple", [oc(-.05, 4.6, 3.1, .9), oc(.75, 5.2, 3.5, 1.05), oc(9.6, 5.2, 3.5, 1.05), oc(10.2, 4.9, 3.2, .9)], "marine2", lisse="=")
    plaque(v, "pl_av", (0, 4.95, -3.45), AV, 4.5, 4.15, 1.30, .55, "marine", haut=.88, piq=Z); plaque(v, "pl_ar", (0, 4.95, 3.45), AR, 4.5, 4.15, 1.20, .55, "marine", haut=.88, piq=Z)
    C = [(1.6, 4.9, 3.8, 1.3), (.7, 5.9, 5.0, 1.75), (-.55, 6.05, 5.25, 1.8)]; v.fourreau("col", [oc(y, *a) for y, *a in C[::-1]], "marine", lisse="="); v.fourreau("col_l", [oc(.7, 4.9, 4.1, 1.4), oc(-.70, 5.25, 4.45, 1.5), oc(-.55, 6.05, 5.25, 1.8)], "sangle", lisse="=")
    v.boite((0, 2.75, -4.76), (2.9, .62, .12), .05, "clair"); v.boite((0, 3.0, 4.66), (3.3, .85, .12), .05, "clair"); molle(v, "av", (4.25, 5.15), -3.3, 3.3, "sangle", h=.5); molle(v, "ar", (4.9, 5.9, 6.9, 7.9), -3.3, 3.3, "sangle", h=.5); sangle(v, (-1.4, 1.5, 4.7), (1.4, 1.5, 4.7), AR, .65, "sangle", e=.2)
    for i, x in enumerate((-2.55, .05)): plaque(v, f"ch{i}", (x, 7.25, -4.72), AV, 1.2, 1.6, 1.05, .28, "graph2"); v.boite((x, 6.35, -5.80), (1.2, .62, .09), .05, "graph2"); v.boite((x, 6.95, -5.88), (.36, .42, .08), .03, "sangle")
    v.pave("radio", (2.75, 6.7, -5.05), (.78, 1.65, .55), "plast", r=.12, faces="av g d h b", detail=False); v.tube("antenne", (3.25, 5.1, -5.05), (3.25, 1.1, -4.95), .15, N, n=3, detail=True); v.boite((2.75, 6.1, -5.62), (.5, .3, .06), .03, "noir", op="-"); v.boite((2.75, 7.4, -5.60), (.5, .09, .06), .03, "orange")
    for s in (-1, 1):
        R = GA if s > 0 else DR; plaque(v, f"flanc{s}", (s * 5.2, 6.8, 0), R, 2.2, 2.6, .65, .32, "marine"); [sangle(v, (s * 5.88, y, -1.8), (s * 5.88, y, 1.8), R, .5, "sangle") for y in (5.9, 7.7)]; v.boucle((s * 3.1, 1.75, -4.75), AV, 1.3, .7, "plast", .14)
    # pan du bas-ventre, ceinture, cuisses
    g = t.piece("legs"); pantalon(g, "combi", bas=11.2, e=2.42, c=.5, pli=.16, etages=1, ceinture=None, lisse="="); g.sur("body"); g.fourreau("ceint", [oc(10.0, 4.9, 3.3, .95), oc(12.35, 4.95, 3.35, .95)], "combi", lisse="="); tour(g, 11.2, 4.9, 3.3, .95, 1.3, "sangle", e=.16); g.boucle((0, 11.2, -3.6), AV, 1.9, 1.35, "graph", .16)
    plaque(g, "pan", (0, 13.6, -3.2), AV, 2.2, 2.1, .65, .34, "marine", bas=.72, piq=Z)
    for x in (-3.6, 3.6): g.tube(f"gren{x}", (x, 10.6, -3.95), (x, 12.7, -3.95), .52, "graph" if x < 0 else "plast", n=6, bouts="ab", detail=False); g.boite((x, 11.2, -4.45), (.5, .12, .1), .04, "clair" if x < 0 else "orange")
    plaque(g, "poc", (5.05, 11.6, .3), GA, 1.6, 1.4, .95, .30, "marine2"); plaque(g, "poc2", (-5.05, 11.6, .3), DR, 1.6, 1.4, .95, .30, "marine2")
    g.sur("right_leg"); plaque(g, "cuisse", (-2.45, 3.1, 0), DR, 1.75, 2.0, 1.0, .32, "marine", piq=Z); g.boite((-3.48, 1.95, 0), (.09, .62, 1.72), .05, "marine2"); g.boite((-3.56, 2.6, 0), (.08, .4, .36), .03, "sangle"); [tour(g, y, 2.42, 2.42, .5, .6, "sangle", cx=-.1, e=.13) for y in (2.0, 4.1)]
    k = t.piece("knees").sur("right_leg"); plaque(k, "genou", (-.2, 5.75, -2.42), AV, 2.05, 1.45, 1.45, .55, "graph2"); plaque(k, "genou2", (-.2, 5.7, -3.86), AV, 1.2, .72, .30, .20, "graph"); plaque(k, "genou3", (-.2, 8.0, -2.42), AV, 1.75, 1.15, .75, .34, "graph2", bas=.85); [k.fourreau(f"sg{i}", [oc(y, 2.52, 2.52, 0, cx=-.1), oc(y + .62, 2.52, 2.52, 0, cx=-.1)], "sangle", sauf=(0,), lisse="=") for i, y in enumerate((5.0, 7.0))]
    f = t.piece("feet"); botte(f, "cuir_n", "gomme", 8.6, 2.5, 3.8, cx=-.15, es=.95); lacets(f, 9.2, 10.5, 0, n=3, l=1.3, fil="graph2", oeil="vis", cx=-.12); tour(f, 8.9, 2.5, 2.5, .7, .5, "sangle", cx=-.15)
    m = t.piece("hands").sur("right_arm"); m.fourreau("brass", [oc(3.9, 2.52, 2.52, .75, cx=-1.05), oc(4.4, 2.84, 2.84, .85, cx=-1.05), oc(8.0, 2.70, 2.70, .85, cx=-1.05)], "marine2", lisse="="); plaque(m, "brass_c", (-3.85, 5.95, 0), DR, 1.7, 1.5, .55, .30, "graph2"); [tour(m, y, 2.80, 2.80, .85, .42, "sangle", cx=-1.05, sauf=(6,)) for y in (5.0, 6.95)]
    m.fourreau("gant", [oc(7.9, 2.52, 2.52, .7, cx=-1.0), oc(10.6, 2.42, 2.42, .7, cx=-1.0)], "cuir_n", bas=True, lisse="="); plaque(m, "phal", (-3.48, 9.3, 0), DR, 1.65, .55, .38, .22, "graph2")
    return t

# ================================================================================================= CITADIN (commun) : vêtements civils
def citadin():
    Z = "x"; t = mo.Tenue("citadin3", (1024, 512), dict(bonnet=toile("#a8512c", "#b35932", .3, ulum=1.35, hauteur=mt.h_cotes(.62, .07)), bonnet2=toile("#8f4224", "#994a29", .45, ulum=1.5, hauteur=mt.h_cotes(.62, .16)), blouson=toile("#7a5534", "#835c39", .55, ulum=1.5), blouson2=toile("#6a482b", "#724e30", .5, ulum=1.55), velours=toile("#3f2b1d", "#46301f", .5, ulum=1.7, hauteur=mt.h_cotes(.36, .06)), sweat=toile("#8f9296", "#989b9f", .4, ulum=1.35), jean=toile(mt.denim("#44689b", "#86a5c8", zones=((1.0, 5.0),)), None, .3, ulum=1.35), jean2=toile("#7f9dbf", "#8aa7c7", .4, ulum=1.25), piece=toile("#8a5f3b", "#93673f", .5, ulum=1.4), echarpe=toile("#2d62a3", "#3269ad", .4, ulum=1.45), botte=B("#b27a3a", "#ba8241", .6, ulum=1.4), semelle=B("#2a221c", None, .5, ulum=2.0), clairs=B("#d9cbb0", None, .3, ulum=1.1), laiton=B("#c69a4a", None, .5, brillant=.3), lacet=B("#4a2f1c", None, .3), cordon=B("#e6e3da", None, .2, ulum=1.05), patch=B(RARETE["commun"], None, .3, crasse=.3), patch_b=B("#2a2420", None, .2)), contraste=1.15)
    p = t.piece("head", cache_cheveux=True).sur("head"); p.fourreau("bonnet", [oc(-10.55, 2.1, 2.2, .8), oc(-9.85, 3.75, 3.85, 1.2), oc(-7.3, 4.5, 4.6, .95)], "bonnet", lisse="=", haut="bonnet")
    p.fourreau("revers", [oc(-7.75, 4.45, 4.55, 1.0), oc(-7.45, 4.95, 5.05, 1.25), oc(-5.75, 5.0, 5.1, 1.25), oc(-5.40, 4.45, 4.55, .9)], "bonnet2", lisse="="); plaque(p, "etiq", (1.9, -6.6, -5.08), AV, .75, .45, .12, .05, "piece")
    c = t.piece("face").sur("body"); c.fourreau("ech", [oc(-1.05, 4.5, 4.15, 1.1), oc(-.55, 5.0, 4.75, 1.4), oc(.55, 5.05, 4.8, 1.45), oc(1.25, 4.4, 3.6, 1.2)], "echarpe", lisse="=", pli=("tour", .14)); plaque(c, "noeud", (-1.15, .75, -4.7), AV, 1.05, .85, .65, .32, "echarpe"); plaque(c, "bout1", (-1.55, 3.7, -3.75), repere((0, -.06, -1)), .85, 2.3, .42, .18, "echarpe", haut=.75); plaque(c, "bout2", (-.35, 3.05, -3.85), repere((0, -.06, -1)), .75, 1.7, .34, .16, "echarpe", haut=.75)
    for x, y in ((-1.55, 5.85), (-.35, 4.62)): [c.boite((x + k, y, -4.2), (.07, .3, .12), .03, "noir", op="-") for k in (-.45, 0, .45)]
    b = t.piece("chest"); torse(b, "sweat", bas=12.5, etages=1, haut=-.3, hx_=4.4, hz=2.7, pli=.12, lisse="="); b.sur("body")
    A = [oc(-.35, 4.6, 2.9, .85), oc(.5, 5.0, 3.25, .95), oc(12.0, 5.1, 3.4, .95), oc(12.7, 4.95, 3.25, .9)]; b.fourreau("blouson", A, "blouson", sauf=(0,), lisse="=", pli=("torse", .12)); b.fourreau("ourlet_b", [oc(11.7, 5.1, 3.4, .95, .12), oc(12.95, 5.05, 3.35, .95, .12)], "velours", sauf=(0,), lisse="=")
    for s in (-1, 1):
        plaque(b, f"pan{s}", (s * 3.22, 6.35, -2.75), AV, 1.72, 6.45, .85, .28, "blouson", piq=Z); plaque(b, f"rev{s}", (s * 2.9, 1.9, -3.5), AV @ rot(0, 0, -s * 16), 1.15, 1.75, .38, .18, "velours", bas=.55); plaque(b, f"poche{s}", (s * 3.3, 9.35, -3.58), AV, 1.22, 1.5, .38, .18, "blouson2", piq=Z); b.boite((s * 3.3, 8.2, -4.0), (1.25, .45, .1), .05, "blouson2"); [b.cyl((s * 1.85, y, -3.62), .20, .12, "laiton", R=rot(90), r=.05) for y in (4.6, 6.6, 8.6, 10.6)]; b.cyl((s * 3.3, 8.35, -4.12), .17, .1, "laiton", R=rot(90), r=.05)
    b.tube("cord1", (.95, 1.3, -2.95), (1.0, 5.0, -2.92), .13, "cordon", n=3, detail=True)
    b.fourreau("col", [oc(-.95, 5.35, 4.75, 1.5), oc(.1, 5.35, 4.2, 1.35), oc(1.3, 5.0, 3.4, 1.1)], "velours", sauf=(0,), lisse="="); b.fourreau("col_i", [oc(.6, 4.6, 3.9, 1.2), oc(-1.05, 4.9, 4.35, 1.35), oc(-.95, 5.35, 4.75, 1.5)], "velours", sauf=(0,), lisse="=")
    b.fourreau("capuche", [rect(-1.35, 3.6, 0, .9, 0, 4.9, hz2=1.35), rect(-1.75, 4.35, .55, 1.3, 0, 4.9, hz2=2.1), rect(-.7, 4.75, 1.3, 1.5, 0, 4.75, hz2=2.55), rect(1.3, 4.45, 1.5, 1.4, 0, 4.4, hz2=2.55), rect(2.9, 3.9, 1.3, 1.3, 0, 4.2, hz2=2.1), rect(4.0, 2.8, .9, 1.0, 0, 3.8, hz2=.9)], "sweat", lisse="=", pli=("libre", .05)); b.F("cap_fond", [(-3.6, -1.35, 6.25), (3.6, -1.35, 6.25), (3.6, -1.2, 4.0), (-3.6, -1.2, 4.0)], "noir", nu=True, dens=.3)
    manche(b, "blouson", bas=7.7, e=2.55, eb=2.48, epaule=2.95, pli=.12, lisse="="); b.sur("right_arm"); b.fourreau("poig", [oc(7.35, 2.66, 2.66, .8, cx=-1.0), oc(8.55, 2.52, 2.52, .75, cx=-1.0)], "velours", lisse="=", bas="noir"); plaque(b, "coude", (-3.45, 4.1, .5), DR, 1.35, 1.5, .28, .14, "blouson2", piq=Z); insigne(b, (3.52, -.6, 0), GA)
    g = t.piece("legs"); pantalon(g, "jean", bas=10.6, e=2.36, c=.5, pli=.13, etages=1, ceinture=None, lisse="="); g.sur("right_leg"); g.fourreau("ourl", [oc(8.55, 2.55, 2.55, .6, cx=-.1), oc(9.75, 2.62, 2.62, .6, cx=-.1)], "jean2", lisse="=", haut="jean2", bas="noir"); g.sur("body"); g.fourreau("ceint", [oc(10.2, 4.4, 2.8, .7), oc(12.35, 4.45, 2.85, .7)], "jean", lisse="=")
    g.sur("right_leg", False); plaque(g, "rapiece", (-.1, 5.6, -2.36), AV, 1.45, 1.5, .24, .10, "piece", piq=Z)
    f = t.piece("feet"); botte(f, "botte", "semelle", 9.0, 2.45, 3.9, cx=-.12, es=.95); f.sur("right_leg"); tour(f, 11.42, 2.62, 2.65, .85, .22, "clairs", cx=-.12) if False else None; lacets(f, 9.4, 10.6, 0, n=3, l=1.35, fil="lacet", oeil="laiton", cx=-.12)
    return t
def monter_(t, d=None, ss=3, sortie="sortie4"):
    if d is None: d = 10.0
    while True:
        try: mo.monter(t, Path(__file__).parent.parent / sortie, ss, densite=d); return t
        except SystemExit as e:
            if "trop petite" not in str(e): raise
            d -= .5
if __name__ == "__main__":
    for n in sys.argv[1:]: monter_(globals()[n]())
