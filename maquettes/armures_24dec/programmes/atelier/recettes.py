"""Détails neufs, aux mêmes endroits que sur les tenues d'aujourd'hui : coutures piquées, fermeture éclair, boutons, lacets, côtes de tricot, semelles."""
import re
import numpy as np
from coupe import *
from matieres import hx, lisse, mix
FERME = dict(citadin="zip", rescape="b5", ranger="b5", woodland="zip", nomade="b2", gardien="b5", cobra="b5", sentinelle="b5", rempart="zipc", vipere="zip", siberie="zip", scorpion="zip", contrat="b2", belier="zip", fennec="zip", blizzard="zip", barricade="zip", beton="zip", meute="zip", corbeau="zip", ours="zip", mastodonte="zip", titan="zip")
SANS_EMPIECEMENT = {"rescape", "contrat"}
def teinte(anc, e, k):
    """Couleur moyenne d'un élément, plus claire ou plus foncée (fil à coudre)."""
    T = [anc.tuile(u) for u in e.uv]; px = anc.pix if isinstance(anc.pix, np.ndarray) else np.concatenate(anc.pix); c = np.mean([px[d:d + w * h, :3].mean(0) for d, w, h in T if w * h > 60] or [px[:, :3].mean(0)], 0); l = float(c @ [.3, .59, .11]); k = k if k else (1.28 if l < .24 else .76); c = np.clip(c * k + (.03 if k > 1 else 0), 0, 1); return "#%02x%02x%02x" % tuple(int(v * 255) for v in c)
def cadre(p, e, d=.17, fil=None, pas=.36, cote=None):
    """Piqûre qui fait le tour de la grande face d'un pavé, à d du bord."""
    c, h, R = e.pave; k = int(np.argmin(h)) if cote is None else cote; u, v = [i for i in range(3) if i != k]
    if h[u] < d * 1.8 or h[v] < d * 1.8: return
    part = np.sign((R @ np.eye(3)[k]) @ (c - centre(e.part))) or 1; E = np.eye(3); o = c + R @ (E[k] * part * (h[k] + .005)); q = [o + R @ (E[u] * s * (h[u] - d) + E[v] * t * (h[v] - d)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; p.couture(q, .035, fil, pas)
def centre(part): return np.array({"head": (0, -4, 0), "body": (0, 6, 0), "right_arm": (-1, 4, 0), "left_arm": (1, 4, 0)}.get(part, (0, 6, 0)), float)
def double(p, a, b, ecart, fil, pas=.34, sillon=.03, n=(0, 0, 1)):
    """Couture rabattue : un sillon et deux rangs de points."""
    a, b = np.array(a, float), np.array(b, float); d = norm(b - a); x = np.cross(d, n); p.couture([a, b], sillon, None)
    for s in (-1, 1): p.couture([a + x * ecart * s, b + x * ecart * s], .001, fil, pas)
def lacer(p, part, e, fil, oeil, y0, y1, l=1.15, n=5, cx=None):
    """Languette, oeillets et lacets croisés sur le devant de la tige."""
    c, h, R = e.pave; z = c[2] - h[2]; x = c[0] - .0 if cx is None else cx; ys = np.linspace(y0, y1, n); p.boite((x, (y0 + y1) / 2, z + .02), (l / 2 - .12, (y1 - y0) / 2 + .30, .07), .06, e.mat2)
    for s in (-1, 1): p.couture([(x + s * (l / 2 + .26), y0 - .3, z - .01), (x + s * (l / 2 + .26), y1 + .3, z - .01)], .03, e.fil, .3)
    for i, y in enumerate(ys):
        for s in (-1, 1):
            p.cyl((x + s * l / 2, y, z - .02), .105, .06, oeil, R=rot(90), r=.03)
            if i + 1 < n: a, b = np.array((x + s * l / 2, y, z - .10 - .03 * (s > 0))), np.array((x - s * l / 2, ys[i + 1], z - .10 - .03 * (s > 0))); d = norm(b - a); r = np.stack([np.cross(d, (0, 0, -1.0)), d, (0, 0, 1.0)], 1); r = r if np.linalg.det(r) > 0 else np.stack([-np.cross(d, (0, 0, -1.0)), d, (0, 0, 1.0)], 1); p.boite((a + b) / 2, (.075, np.linalg.norm(b - a) / 2, .05), .045, fil, R=r)
def appliquer(t, anc, p, nomp, E):
    """E : éléments de la pièce, avec leur matière (e.mat) et leur sorte (e.genre)."""
    par = lambda r: [e for e in E if re.search(r, e.nom)]; s_ = t.nom
    for e in E:
        p.sur(e.part, p.sym_.get(e.part, False)); e.fil = teinte(anc, e, None) if e.genre in ("toile", "cordura", "cuir", "sangle", "matelas", "matelas2") else None
        # poches, rabats, pochettes, plaques de tissu : piqûre tout autour
        if e.pave and e.genre in ("toile", "cordura", "matelas", "matelas2") and not re.search(r"torse|manche|jambe|ceinture|poignet|dessous|capuche|cordon|pan$|^pc_(avant|dos)$|flanc$", e.nom): cadre(p, e, .15 if min(sorted(e.pave[1])[1:]) < .8 else .19, e.fil)
    for e in par(r"^haut_torse$|chest_torse"):
        p.sur("body"); c, h, R = e.pave; a, b = c - h, c + h; f = e.fil; y0, y1 = a[1], b[1]
        for s in (a[0], b[0]): double(p, (s, y0 + .2, 0), (s, y1 - .3, 0), .13, f)
        p.couture([(a[0], y1 - .42, a[2]), (b[0], y1 - .42, a[2])], .001, f, .34); p.couture([(a[0], y1 - .42, b[2]), (b[0], y1 - .42, b[2])], .001, f, .34)
        if s_ not in SANS_EMPIECEMENT:
            double(p, (a[0] + .3, 1.92, a[2]), (b[0] - .3, 1.92, a[2]), .12, f, n=(0, 0, 1)); double(p, (a[0] + .3, 1.66, b[2]), (b[0] - .3, 1.66, b[2]), .12, f)
        g = FERME.get(s_, "")
        if g.startswith("zip"):                                    # fermeture éclair : deux rubans, dents, curseur
            for s in (-1, 1): p.boite((s * .27, (y0 + y1) / 2, a[2] - .02), (.17, (y1 - y0) / 2 - .05, .05), .04, e.mat); p.couture([(s * .42, y0 + .2, a[2] - .02), (s * .42, y1 - .2, a[2] - .02)], .001, f, .32)
            for y in np.arange(y0 + .9, y1 - .1, .22): p.boite((0, y, a[2] - .03), (.085, .055, .04), .03, "dents")
            p.boite((0, y0 + .62, a[2] - .09), (.13, .20, .07), .05, "chrome"); p.boite((0, y0 + 1.05, a[2] - .10), (.08, .28, .04), .035, "chrome")
        elif g.startswith("b"):                                    # patte et boutons
            n = int(g[1:]); long = n > 2; yb = y1 - .1 if long else y0 + 2.7; p.boite((-.02, (y0 + yb) / 2, a[2] - .02), (.42, (yb - y0) / 2, .06), .05, e.mat)
            for s in (-1, 1): p.couture([(-.02 + s * .32, y0 + .15, a[2] - .08), (-.02 + s * .32, yb - .15, a[2] - .08)], .001, f, .30)
            for y in (np.linspace(y0 + 1.6, y1 - 1.7, n) if long else np.linspace(y0 + .9, yb - .6, n)): p.cyl((-.02, y, a[2] - .09), .17, .07, "bouton", R=rot(90), r=.04); [p.cyl((-.02 + dx, y, a[2] - .16), .028, .05, "noir", R=rot(90), op="-") for dx in (-.05, .05)]
    for e in par(r"^haut_manche$|chest_manche$"):
        p.sur("right_arm", p.sym_.get("right_arm", False)); c, h, R = e.pave; a, b = c - h, c + h; f = e.fil
        double(p, (a[0], a[1] + .2, 0), (a[0], b[1] - .1, 0), .13, f); double(p, (c[0], a[1] + .2, a[2]), (c[0], b[1] - .1, a[2]), .10, f); double(p, (c[0], a[1] + .2, b[2]), (c[0], b[1] - .1, b[2]), .10, f)
    for e in par(r"^haut_poignet$"):
        c, h, R = e.pave
        for y in np.arange(-1, 1): pass
    for e in par(r"^haut_rabat"):
        p.sur(e.part, p.sym_.get(e.part, False)); c, h, R = e.pave; p.cyl(c + R @ np.array((0, h[1] * .25, -h[2] - .02)), .15, .07, "chrome", R=R @ rot(90), r=.05)
    for e in par(r"^haut_pan$"):
        p.sur("body"); c, h, R = e.pave; a, b = c - h, c + h
        for z in (a[2], b[2]): p.couture([(a[0], b[1] - .35, z), (b[0], b[1] - .35, z)], .001, e.fil, .34)
        for x in (a[0], b[0]): p.couture([(x, b[1] - .35, a[2]), (x, b[1] - .35, b[2])], .001, e.fil, .34)
        if FERME.get(s_, "").startswith("zip"): p.couture([(0, a[1], a[2]), (0, b[1], a[2])], .05, None); [p.couture([(s * .3, a[1], a[2]), (s * .3, b[1], a[2])], .001, e.fil, .32) for s in (-1, 1)]
    for e in par(r"^pantalon_jambe$|legs_jambe_jambe$"):
        p.sur("right_leg", p.sym_.get("right_leg", False)); c, h, R = e.pave; a, b = c - h, c + h; f = "#e2a040" if s_ == "citadin" else e.fil
        double(p, (a[0], a[1] + .1, 0), (a[0], b[1] - .1, 0), .24 if s_ == "citadin" else .12, f, .30); p.couture([(c[0], a[1] + .1, a[2]), (c[0], b[1] - .1, a[2])], .035, None); p.couture([(c[0], a[1] + .1, b[2]), (c[0], b[1] - .1, b[2])], .035, None)
        q = [(-1.55, .25), (1.35, .25), (1.35, 1.75), (-.10, 2.12), (-1.55, 1.75), (-1.55, .25)] if s_ == "citadin" else [(-1.55, .35), (1.35, .35), (1.35, 1.9), (-1.55, 1.9), (-1.55, .35)]
        p.boite((-.1, 1.05, b[2]), (1.45, .82, .06), .05, e.mat); p.couture([(x, y, b[2] + .06) for x, y in q], .001, f, .28)
        for yy in (b[1] - .55,): [p.couture([(x0, yy, z0), (x1, yy, z1)], .001, f, .32) for x0, z0, x1, z1 in ((a[0], a[2], b[0], a[2]), (a[0], b[2], b[0], b[2]), (a[0], a[2], a[0], b[2]))]
    for e in par(r"^botte_tige$|feet_botte_tige"):
        p.sur("right_leg", p.sym_.get("right_leg", False)); c, h, R = e.pave; a, b = c - h, c + h; e.mat2 = e.mat
        if s_ not in ("blizzard",) and nomp == "feet": lacer(p, "right_leg", e, "lacet", "chrome", a[1] + .38, a[1] + 2.05)
        p.couture([(a[0], a[1] + .32, z) for z in (a[2], b[2])], .001, e.fil, .30); p.couture([(x, a[1] + .32, b[2]) for x in (a[0], b[0])], .001, e.fil, .30); double(p, (a[0], a[1] + .3, .9), (a[0], b[1] - 1.4, .9), .12, e.fil, .30)
    for e in par(r"^botte_semelle$|feet_botte_semelle"):
        p.sur("right_leg", p.sym_.get("right_leg", False)); c, h, R = e.pave; a, b = c - h, c + h; y = c[1] + .12
        for z in np.arange(a[2] + .35, b[2] - .1, .52): p.boite((a[0], b[1] - .22, z), (.14, .26, .13), .05, None, op="-"); p.boite((b[0], b[1] - .22, z), (.14, .26, .13), .05, None, op="-")
        for x in np.arange(a[0] + .4, b[0] - .2, .52): p.boite((x, b[1] - .22, a[2]), (.13, .26, .14), .05, None, op="-"); p.boite((x, b[1] - .22, b[2]), (.13, .26, .14), .05, None, op="-")
        q = rect(a[1] + .30, h[0] + .005, h[2] + .005, 0, c[0], c[2]); p.couture(list(q) + [q[0]], .05, None)
    for e in par(r"^botte_bout$"):
        p.sur("right_leg", p.sym_.get("right_leg", False)); c, h, R = e.pave; a, b = c - h, c + h; double(p, (a[0] + .15, a[1] + .18, a[2]), (b[0] - .15, a[1] + .18, a[2]), .08, e.fil, .26, .03)
    for e in par(r"^pantalon_boucle$|ceinturon_boucle$|_boucle$"):
        if not e.pave: continue
        p.sur(e.part, p.sym_.get(e.part, False)); c, h, R = e.pave; k = 2 if e.part == "body" else int(np.argmin(h)); s = -1 if (c - centre(e.part))[2] < 0 else 1
        if h[0] > .5 and k == 2: p.boite(c + R @ np.array((0, 0, s * h[2])), (h[0] * .62, h[1] * .52, .10), .08, "noir", R=R, op="-"); p.boite(c + R @ np.array((h[0] * .12, 0, s * h[2] * .7)), (h[0] * .60, .07, .06), .05, "chrome", R=R)
    for e in par(r"^(jambiere_plaque|cuissard_ext|cuissard_avant|gantelet_plaque)"):   # plaques rivetées
        p.sur(e.part, p.sym_.get(e.part, False)); c, h, R = e.pave; k = int(np.argmin(h)); u, v = [i for i in range(3) if i != k]; E3 = np.eye(3); s = np.sign((R @ E3[k]) @ (c - centre(e.part))) or 1; o = c + R @ (E3[k] * s * h[k])
        for a in (-1, 1):
            for b in (-1, 1): q = o + R @ (E3[u] * a * (h[u] - .34) + E3[v] * b * (h[v] - .34)); p.ell(q, (.14, .14, .08), "rivet", R=repere(R @ E3[k] * s))
        q = [o + R @ (E3[u] * a * (h[u] - .14) + E3[v] * b * (h[v] - .14)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; p.couture(q, .035, None)
    if nomp == "vest" and any(e.nom == "demineur_plastron" for e in E):   # passepoil des plaques, coutures du tablier
        p.sur("body"); pp = [e for e in E if e.nom == "demineur_plastron"][0]; dd = [e for e in E if e.nom == "demineur_dossiere"][0]; tt = [e for e in E if e.nom == "demineur_tablier"][0]
        def passe(cote, pts, mat, r=.09):
            A = [p.surface(cote, *q)[0] + p.surface(cote, *q)[1] * .02 for q in pts]
            for a, b in zip(A, A[1:]): d = norm(b - a); x = norm(np.cross(d, (.1, .2, 1.0))); p.cyl((a + b) / 2, r, np.linalg.norm(b - a) / 2 + r * .5, mat, R=np.stack([x, d, np.cross(x, d)], 1), r=r * .9)
        G = [(2.75, 1.05), (4.45, 2.0), (5.12, 4.15), (5.12, 7.9), (4.68, 10.4)]; passe("av", [(-x, y) for x, y in G[::-1]] + G, pp.mat); passe("ar", [(-4.62, 10.9), (-4.62, 5.0), (-4.40, 2.05), (-2.8, 1.1), (2.8, 1.1), (4.40, 2.05), (4.62, 5.0), (4.62, 10.9)], dd.mat)
        for y, w in ((12.05, 4.6), (13.35, 4.3), (14.65, 3.95), (15.95, 3.5)):
            a, b = p.surface("av", -w + .1, y)[0], p.surface("av", w - .1, y)[0]; m = p.surface("av", 0, y)[0]; p.couture([a, m, b], .06, None); p.couture([a + (0, .14, 0), m + (0, .14, 0), b + (0, .14, 0)], .001, tt.fil or "#4a4d50", .32)
        passe("av", [(-4.35, 11.6), (-4.1, 13.0), (-3.45, 15.4), (-2.75, 16.95), (2.75, 16.95), (3.45, 15.4), (4.1, 13.0), (4.35, 11.6)], tt.mat)
    for e in par(r"^gant_main$"):
        p.sur("right_arm", p.sym_.get("right_arm", False)); c, h, R = e.pave; a, b = c - h, c + h
        for z in (-1.35, 0, 1.35): p.couture([(a[0], b[1] - 1.25, z), (a[0], b[1] + .1, z)], .09, None); p.couture([(a[0] - .001, b[1] - 1.35, z), (a[0], b[1] - .1, z)], .0, None)
        for z in (a[2], b[2]): p.couture([(c[0], b[1] - 1.3, z), (c[0], b[1], z)], .07, None)
        q = rect(a[1] + .22, h[0], h[2], 0, c[0], c[2]); p.couture(list(q) + [q[0]], .001, e.fil, .30)
    if s_ == "citadin" and nomp == "chest":                       # les deux pièces cousues, au même endroit
        p.sur("body")
        for x0, y0, x1, y1, z in ((-3.62, 7.62, -2.0, 9.2, -3.0), (-2.68, 3.42, -.88, 5.22, 3.0)): p.couture([(x, y, z) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))], .0, "#d9cfae", .34); p.boite(((x0 + x1) / 2, (y0 + y1) / 2, z), ((x1 - x0) / 2 + .1, (y1 - y0) / 2 + .1, .07), .05, [e for e in E if e.nom == "haut_torse"][0].mat)
def matieres_communes(t):
    from matieres import M, uni, melange
    t.matiere("chrome", M(melange("#8d9298", "#b4b9be"), metal=.7, usure=.4, uc="#e6eaee", brillant=.35, dur=26, grain=.02)); t.matiere("rivet", M(uni("#55595e"), usure=.5, uc="#8d9298", brillant=.2)); t.matiere("dents", M(uni("#83878c"), metal=.5, usure=.3, brillant=.3, grain=.02)); t.matiere("bouton", M(uni("#2e2925"), usure=.4, uc="#7a6e60", brillant=.35, dur=20))
    t.matiere("lacet", M(uni({"citadin": "#b39a6e", "rescape": "#b39a6e", "ranger": "#a03a2c", "nomade": "#8d7a58", "rempart": "#8f8064", "scorpion": "#9b8a68", "fennec": "#9b8a68", "cobra": "#4a4a34", "contrat": "#3f4347", "vipere": "#4d3f2e", "beton": "#4c5055"}.get(t.nom, "#33332f")), usure=.2, grain=.06))
