"""Cobra (palier 2) : l'éclaireur de la jungle. Rayures de tigre, manches roulées, bob à large bord et feuillage, cartouchière de laiton, machette dans le dos."""
from patrons import *
from monter import Tenue
def feuille(s, v, w, h): x = (s - .5) * 2; return (np.abs(x) < .92 * np.sin(np.pi * np.clip(v * .96 + .03, 0, 1)) ** .75).astype(np.float32)
def frange(s, v, w, h):
    k = np.floor(s * w / 2.2); r = np.abs(np.sin(k * 12.9898) * 43758.5453) % 1; return ((v < .35 + .65 * r)).astype(np.float32)
def faire():
    T = mt.tigre("#8a8f4e", "#5d7436", "#2c2a1c", 3)
    t = Tenue("cobra", (512, 512), communes(
        tigre=M(T, usure=.25, grain=.04, tache=.05), vert=M(mt.melange("#5c6e34", "#748642"), usure=.35, uc="#a5b077", grain=.05), feuille=M(lambda P, N, U: mt.mix(mt.melange("#3f7a28", "#7fae3a", .8)(P, N, U), hx("#c0b24c"), mt.lisse(bruit(P, .7, 2, .5, 0, 9), .15, .5)), usure=0, crasse=.2),
        serpent=M(mt.ecailles(("#7a6a3a", "#c4b06a", "#2f2a18"), .8, .62), hauteur=mt.h_ecailles(.8, .62, .12), usure=.2, brillant=.25), kaki=M(mt.melange("#8a7d4c", "#a4965e"), usure=.4, uc="#cfc290", grain=.05), cuirv=M(mt.melange("#4d4b2c", "#66633b"), usure=.6, uc="#a29a68", brillant=.15),
        filet=M(mt.melange("#b06a2c", "#cf8a42"), hauteur=mt.h_matelas(.8, .8, .16, True), usure=.2), tige=M(mt.melange("#3a322a", "#4d4236"), usure=.55, uc="#8d7a62", brillant=.2, boue=.5), toile=M(mt.melange("#66753a", "#7d8c48"), usure=.3, boue=.45), douille=M(mt.uni("#d19a34"), metal=.35, usure=.3, uc="#f6dd96", brillant=.35, dur=24), cuivre=M(mt.uni("#b9683a"), metal=.35, usure=.3, brillant=.3), lame=M(mt.melange("#7d8387", "#9aa0a3"), metal=.8, usure=.7, uc="#e9edf0", brillant=.4)))
    # ---- bob : bord relevé sur les côtés, ruban en peau de serpent, feuillage à gauche
    p = t.piece("head", cache_cheveux=True).sur("head"); d1 = lambda x, z: -.026 * x * x + .012 * z * z
    p.fourreau("fond", [rect(-10.6, 3.6, 3.7, 1.5), rect(-9.9, 4.55, 4.65, 1.6), rect(-6.2, 4.95, 5.05, 1.6)], "tigre", haut=True, pli=("libre", .10), dev=.5)
    p.fourreau("bord", [rect(-6.6, 4.9, 5.0, 1.5), rond(-5.7, 8.0, 8.3, 8, dy=d1, carre=2.2)], "tigre", pli=("libre", .09), dev=.3); p.ceinture(rect(-6.95, 4.93, 5.03, 1.6), 1.05, .10, "serpent")
    for i, (x, z, a, b, h) in enumerate(((5.0, -2.4, -34, -26, 3.4), (5.2, -.6, -8, -38, 4.2), (5.1, 1.2, 20, -28, 4.4), (4.9, 2.8, 46, -20, 3.4))):
        R = rot(0, 0, 0) @ rot(a, 0, -b); q = np.array([(0, -h, -1.0), (0, -h, 1.0), (0, .4, 1.0), (0, .4, -1.0)]) @ R.T + (x, -6.6, z); p.F(f"feuille{i}", q, "feuille", ajour=feuille, detail=True, base=0, dev=.1, dens=.8)
    # ---- foulard-filet et feuilles autour du cou
    p = t.piece("face").sur("head"); p.fourreau("foulard", [tete(-2.2, 4.5, 4.6, dy=lambda x, z: -.10 * z), rect(.1, 5.1, 5.2, 1.7), rect(1.5, 4.0, 4.1, 1.4)], "filet", pli=("tour", .16), dev=.4)
    p.F("pan", [(-1.6, 1.0, -4.55), (.9, 1.2, -4.6), (.5, 4.3, -4.25), (-2.3, 3.7, -4.2)], "filet", pli=("drape", .14), detail=True); p.boite((-.3, 1.0, -4.55), (.75, .6, .45), .3, "filet")
    # ---- chemise manches roulées
    p = t.piece("chest"); torse(p, "tigre", 12.7, 4.72, 2.98, taille=.05, pli=.15); p.boite((0, 6, -3.02), (.5, 6.6, .1), .08, "tigre")
    for y in (2.6, 5.2, 7.8, 10.4): p.cyl((0, y, -3.14), .2, .1, "corne", R=rot(90))
    for s in (-1, 1):
        p.poche("av", s * 2.75, 3.7, 2.5, 2.7, .14, "tigre", rabat=("tigre", .95), bouton="corne", tourne=s * 6); p.poche("av", s * 2.9, 9.2, 2.6, 2.7, .14, "tigre", rabat=("tigre", .95), bouton="corne")
        p.couture(p.sur_ligne("ar", [(s * 3.0, .4), (s * 2.6, 12)], .02), .07, "#5f5a34", .45)
    p.sur("body"); p.fourreau("col", [rect(-1.0, 3.6, 3.2, 1.2, cz=.35, dy=lambda x, z: -.10 * z), rect(.7, 4.3, 3.05, 1.2, dy=lambda x, z: .5 if z < 0 else 0)], "tigre", sauf=(0,), dev=.3)
    for s in (-1, 1): q = [(s * .5, .4, -3.2), (s * 3.0, -.5, -3.25), (s * 3.5, 1.5, -3.2), (s * 1.6, 2.5, -3.2)]; p.F(f"col{s}", q if s > 0 else [q[1], q[0], q[3], q[2]], "tigre", dev=.2)
    manche(p, "tigre", 3.6, 2.62, 2.66, pli=.18); p.sur("right_arm"); p.fourreau("revers", [rect(2.7, 2.84, 2.84, .75, -1), rect(4.35, 2.78, 2.78, .75, -1)], "vert", bas=None, pli=("tour", .16), dev=.3); p.poche("d", 0, .2, 2.5, 2.6, .14, "tigre", rabat=("tigre", .9), bouton="corne")
    # ---- harnais : cartouchière de laiton en travers, ceinturon, gourde, machette dans le dos
    p = t.piece("vest"); p.sur("body"); ref = rect(5, 4.72, 2.98, .85); Z = -3.42; a, b = np.array((-4.3, -.3, Z)), np.array((4.2, 9.6, Z)); d = norm(b - a); lar = 1.25; x = np.cross(d, (0, 0, -1.0)); L_ = np.linalg.norm(b - a); R = np.stack([-x, d, (0, 0, 1.0)], 1); R = R if np.linalg.det(R) > 0 else np.stack([x, d, (0, 0, 1.0)], 1)
    c = (a + b) / 2; X = R[:, 0]; n = 10
    p.F("bandouliere", [a - X * lar + (0, 0, -.25), a + X * lar + (0, 0, -.25), b + X * lar + (0, 0, -.25), b - X * lar + (0, 0, -.25)], "cuir", dev=.7, base=-.2, prof=.6)
    for s in (-1, 1): q = [a + X * lar * s + (0, 0, -.25), b + X * lar * s + (0, 0, -.25), b + X * lar * s + (0, 0, .5), a + X * lar * s + (0, 0, .5)]; p.F(f"bt{s}", q if s < 0 else [q[1], q[0], q[3], q[2]], "cuir", dev=.5, dens=.6)
    p.boite(c + (0, 0, -.15), (lar, L_ / 2, .16), .08, "cuir", R=R)
    for i in range(n): m = a + d * L_ * (i + .7) / (n + .4) + (0, 0, -.42); p.cyl(m - X * .2, .36, 1.0, "douille", R=R @ rot(0, 0, 90), r=.05); p.cone(m + X * 1.1, .10, .33, .36, .03, "cuivre", R=R @ rot(0, 0, 90)); p.boite(m + (0, 0, -.16), (.2, .42, .27), .12, "cuir", R=R)
    e = p.sur; q = [(-4.3, -.3, 3.3), (4.3, 9.6, 3.3)]; p.F("dos_b", [np.array(q[0]) + (1.4, -.4, 0), np.array(q[0]) + (-.9, .8, 0), np.array(q[1]) + (-1.2, .5, 0), np.array(q[1]) + (.9, -.8, 0)], "cuir", dev=.4, base=-.1)
    p.F("epaule_b", [(-4.8, -.75, 3.2), (-2.5, -.75, 3.2), (-2.5, -.75, -3.4), (-4.8, -.75, -3.4)], "cuir", dev=.3, dens=.7) if False else None
    A = p.fourreau("ceinturon", [rect(9.7, 5.15, 3.62, .9), rect(11.0, 5.15, 3.62, .9)], "kaki", dev=.9); p.boucle((0, 10.35, -3.72), np.eye(3), 1.7, 1.2, "laiton", .12); rivets(p, [(x, 10.35) for x in (-3.6, -2.7, 2.7, 3.6)], .12, "laiton", "av")
    p.sur("body", False); pochette(p, "av", -3.1, 10.8, 2.1, 2.5, 1.1, "vert", "vert", None, bouton="laiton"); pochette(p, "av", 3.1, 10.8, 2.1, 2.5, 1.1, "vert", "vert", None, bouton="laiton")
    c, R2 = p.pose("ar", 2.7, 10.5, .75); c = c + (0, .9, 0); gourde(p, c, R2, "kaki", 2.7, 2.3, 1.3); p.ceinture(np.array([(c + R2 @ np.array(v)) for v in ((-1.2, .2, -.7), (1.2, .2, -.7), (1.2, .2, .7), (-1.2, .2, .7))]), .4, .06, "cuir")
    R3 = rot(0, 180, 0) @ rot(0, 0, 38); c = np.array((.3, 4.4, 3.95)); p.pave("fourreau_m", c, (.85, 4.6, .32), "cuir", r=.16, R=R3, faces="av g d b", bas=.75, detail=False); p.boite(c + R3 @ np.array((0, -4.3, 0)), (.95, .3, .38), .1, "laiton", R=R3); p.boite(c + R3 @ np.array((0, 3.0, -.05)), (.8, .2, .36), .08, "laiton", R=R3); p.couture([c + R3 @ np.array((s, y, -.34)) for s, y in ((-.62, -3.9), (-.5, 4.2))], .0, "#e0bf88", .4)
    p.pave("poignee", c + R3 @ np.array((0, -6.8, 0)), (.46, 2.3, .38), "bois", r=.2, R=R3, faces="av ar g d h", detail=False); [p.cyl(c + R3 @ np.array((0, -7.4 + i * .95, -.34)), .14, .06, "laiton", R=R3 @ rot(90), r=.03) for i in range(3)]
    # ---- mitaines, pantalon, genoux, bottes
    p = t.piece("hands"); gant(p, "vert", 8.0, 10.6, 2.62, dos="cuirv", revers="cuirv")
    p = t.piece("legs"); pantalon(p, "tigre", 9.9, 2.52, 2.72, pli=.2, ceinture="cuir"); p.sur("right_leg"); p.poche("d", -.1, 4.2, 2.7, 3.0, .26, "tigre", rabat=("tigre", 1.0), bouton="corne"); p.couture([(-1.7, 0, -2.6), (-1.9, 10, -2.7)], .06, "#5f5a34", .45); p.sur("body"); p.boucle((0, 11.9, -3.45), np.eye(3), 1.3, 1.0, "laiton", .12)
    p = t.piece("knees"); p.sur("right_leg"); p.fourreau("bande", [rect(4.0, 2.72, 2.75, .6, -.1), rect(7.5, 2.78, 2.8, .6, -.1)], "vert", pli=("tour", .12), dev=.8); c, R = p.pose("av", -.1, 5.7, .1); p.boite(c, (1.75, 1.45, .28), .25, "cuirv", R=R); p.couture([c + R @ np.array(v) for v in ((-1.35, -1.1, -.3), (1.35, -1.1, -.3), (1.35, 1.1, -.3), (-1.35, 1.1, -.3), (-1.35, -1.1, -.3))], 0, "#cbbf86", .42)
    for y in (4.6, 6.9): p.ceinture(rect(y, 2.75, 2.78, .6, -.1), .45, .08, "kaki", sauf=(0,))
    p = t.piece("feet"); chaussure(p, "toile", "gomme", 7.6, 2.8, bout=3.75, ep_sem=.8, cou=10.1); p.sur("right_leg"); p.ell((-.12, 11.5, -2.9), (2.45, 1.0, 1.15), "tige"); p.boite((-.12, 11.2, 2.5), (2.6, 1.0, .5), .2, "tige"); p.ceinture(rect(7.95, 2.8, 2.8, .75, -.12), .6, .1, "tige"); p.boite((-.12, 9.3, -2.82), (.8, 1.9, .12), .1, "tige"); lacets(p, 8.3, 10.8, -2.8, 5, 1.1, "sangle", "laiton")
    return t
