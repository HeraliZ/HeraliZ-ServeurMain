"""Patrons communs : vestes, manches, pantalons, chaussures, gants, coiffes et petits équipements. Chaque tenue les règle à sa façon."""
import numpy as np
from coupe import *
import matieres as mt
from matieres import M, hx

# ---------------------------------------------------------------- vêtements
def torse(p, mat, bas=12.6, hx_=4.75, hz=3.0, c=0.85, taille=0.0, evase=0.0, pli=0.16, etages=2, haut=-0.45, epaule=0.0, **k):
    """Corps de veste : anneaux du cou à l'ourlet. taille : cintrage ; evase : ourlet plus large."""
    p.sur("body"); ys = [haut] + list(np.linspace(haut, bas, etages + 1))[1:]; A = []
    for i, y in enumerate(ys):
        t = i / etages; d = -taille * np.sin(np.pi * min(1, t * 1.15)) + evase * t; e = -epaule if i == 0 else 0
        A.append(rect(y, hx_ + d + e, hz + d * .7 + e * .5, c))
    k.setdefault("pli", ("torse", pli)); p.fourreau("torse", A, mat, **k); p.mesure("body", (-hx_, haut, -hz), (hx_, haut + 11, hz)); return A
def manche(p, mat, bas=9.2, e=2.6, eb=None, c=0.75, pli=0.17, epaule=2.85, sym=True, coude=0.0, part="right_arm", etages=1, uv=None, **k):
    """Manche droite (copiée à gauche) : arrondi d'épaule, corps, poignet. e : demi-largeur en haut, eb : en bas."""
    p.sur(part, sym); s = -1 if part.startswith("right") else 1; eb = e if eb is None else eb; cx = s * 1.0
    A = [rect(-epaule, e - .75, e - .75, c * .8, cx * .85)]; 
    ys = np.linspace(-epaule + .78, bas, etages + 1)
    for i, y in enumerate(ys): t = i / etages; A.append(rect(y, e + (eb - e) * t + coude * np.sin(np.pi * t), e + (eb - e) * t + coude * np.sin(np.pi * t), c, cx))
    k.setdefault("pli", ("manche", pli)); p.fourreau("manche", A, mat, haut=True, **k); h = 7.0
    for pa in ((part, part.replace("right", "left")) if sym else (part,)):
        q = -1 if pa.startswith("right") else 1; p.mesure(pa, (q - e, -epaule + .7, -e), (q + e, -epaule + .7 + h, e))
    return A
def poignet(p, mat, y0, y1, e, c=0.7, part="right_arm", sym=True, **k):
    p.sur(part, sym); cx = -1.0 if part.startswith("right") else 1.0; p.fourreau("poignet", [rect(y0, e, e, c, cx), rect(y1, e - .06, e - .06, c, cx)], mat, bas=k.pop("bas", None), **k)
def pantalon(p, mat, bas=11.3, e=2.5, eb=None, c=0.5, pli=0.2, genou=0.0, etages=1, ceinture="cuir", yc=(10.75, 13.1), hc=(4.87, 3.38), sym=True, part="right_leg", mats=None, **k):
    """Jambe droite (copiée à gauche) et ceinture au corps."""
    p.sur(part, sym); eb = e if eb is None else eb; s = -1 if part.startswith("right") else 1; A = []
    for i, y in enumerate(np.linspace(-.35, bas, etages + 1)):
        t = i / etages; w = e + (eb - e) * t + genou * np.sin(np.pi * t); A.append(rect(y, w, w, c, s * .1))
    k.setdefault("pli", ("jambe", pli)); p.fourreau("jambe", A, mat, mats=mats, **k)
    if ceinture: p.sur("body"); B = [rect(yc[0], hc[0], hc[1], .7), rect(yc[1], hc[0], hc[1], .7)]; p.fourreau("ceinture", B, mat, base=-.0, dev=1.2); A = (A, B)
    return A
def chaussure(p, tige, semelle="gomme", haut=7.6, e=2.72, c=0.75, bout=3.65, pli=0.1, ep_sem=0.75, etages=1, cou=10.0, dessus=11.0, part="right_leg", sym=True, sous=True, bas=12.5, **k):
    """Tige, cou-de-pied, bout. La semelle est dessinée dans la même facette."""
    p.sur(part, sym); s = -1 if part.startswith("right") else 1; A = []
    if haut < cou - .3: A.append(rect(haut, e, e, c, s * .12))
    A += [rect(cou, e, e, c, s * .12), rect(dessus, e + .1, bout - .12, c + .15, s * .12, 0, hz2=e + .12), rect(bas, e + .18, bout, c + .1, s * .12, 0, hz2=e + .28)]
    k.setdefault("pli", ("tour", pli)); p.fourreau("pied", A, tige, **k)
    if sous: a = rect(bas, e + .18, bout, 0, s * .12, 0, hz2=e + .28); p.F("dessous", [a[0], a[1], a[2], a[3]], semelle, dens=.35)
    B = np.array(A[-1], float); q = B.copy(); q[:, 1] = bas - ep_sem / 2; p.ceinture(q, ep_sem, .16, semelle, r=.12); return A
def lacets(p, y0, y1, z, n=4, l=1.3, fil="#d8cbb0", oeil="laiton", cx=-.12, haut=None):
    """Laçage croisé sur le devant de la chaussure."""
    ys = np.linspace(y0, y1, n)
    for i, y in enumerate(ys):
        for s in (-1, 1):
            c, R = p.pose("av", cx + s * l / 2, y, .02); p.cyl(c, .15, .08, oeil, R=R @ rot(90), r=.04)
            if i + 1 < n: a, b = p.pose("av", cx + s * l / 2, y, .08)[0], p.pose("av", cx - s * l / 2, ys[i + 1], .08)[0]; d = b - a; L = np.linalg.norm(d); _, n_ = p.surface("av", cx, (y + ys[i + 1]) / 2); m = norm(n_ - d / L * (n_ @ d) / L); x = np.cross(d / L, m); p.boite((a + b) / 2, (.09, L / 2, .06), .05, fil, R=np.stack([x, d / L, -m], 1) if np.linalg.det(np.stack([x, d / L, -m], 1)) > 0 else np.stack([-x, d / L, -m], 1))
def gant(p, mat, y0=8.35, y1=10.65, e=2.72, c=0.7, dos=None, revers=None, sym=True, part="right_arm", **k):
    p.sur(part, sym); s = -1 if part.startswith("right") else 1; A = [rect(y0, e, e, c, s), rect(y1, e - .1, e - .1, c, s)]; k.setdefault("pli", ("libre", .07)); p.fourreau("gant", A, mat, bas=True, **k)
    y = y1 - .15
    for i in range(3): z = (i - 1) * 1.15; p.couture([(s * (1 + e), y - 1.0, z + .55), (s * (1 + e), y + .2, z + .55)], .10)
    if revers: p.ceinture(rect(y0 + .32, e, e, c, s), .7, .1, revers)
    if dos: p.boite((s * (1 + e), y0 + 1.25, 0), (.16, .5, e - .75), .16, dos)
    return A

# ---------------------------------------------------------------- petits équipements (faces : 5 ou moins)
def pochette(p, cote, u, v, l, h, e, mat, rabat=None, clip=None, tourne=0.0, r=.28, faces="av g d h b", hr=.42, nom=None, detail=True, couvre=.0, bouton=None, **k):
    """Poche en volume sur la surface : corps, rabat, attache."""
    c, R = p.pose(cote, u, v, e / 2 - .05, tourne); n = nom or f"poche{len(p.f)}"; p.pave(n, c, (l / 2, h / 2, e / 2), mat, r=r, R=R, faces=faces, detail=detail, **k)
    if rabat: q = c + R @ np.array((0, -h / 2 + h * hr / 2 - .05, -e / 2 + .02)); p.boite(q, (l / 2 + .03, h * hr / 2, .13), .11, rabat, R=R); p.boite(c + R @ np.array((0, -h / 2 + .02, 0)), (l / 2 + .03, .12, e / 2 + .05), .1, rabat, R=R)
    if clip: q = c + R @ np.array((0, -h / 2 + h * hr - .05, -e / 2 - .06)); p.boucle(q, R, min(1.1, l * .5), .6, clip, .1)
    if bouton: q = c + R @ np.array((0, -h / 2 + h * hr * .72, -e / 2 - .1)); p.cyl(q, .2, .1, bouton, R=R @ rot(90), r=.05)
    return c, R
def chargeurs(p, cote, u, v, n, l, h, e, mat, metal, pas=None, **k):
    """Rangée de poches à chargeurs ouvertes : un seul volume, les chargeurs dépassent."""
    pas = pas or l; L_ = pas * n; c, R = p.pose(cote, u, v, e / 2 - .05); p.pave(f"charg{len(p.f)}", c, (L_ / 2, h / 2, e / 2), mat, r=.2, R=R, faces=k.pop("faces", "av g d h b"), prim=False, **k)
    for i in range(n):
        x = (i - (n - 1) / 2) * pas; q = c + R @ np.array((x, h * .10, 0)); p.boite(q, (l / 2 - .06, h * .40, e / 2), .2, mat, R=R); p.boite(c + R @ np.array((x, -h * .22, .03)), (l / 2 - .2, h * .28, e / 2 - .16), .1, metal, R=R)
        p.boite(q + R @ np.array((0, -h * .16, -e / 2)), (.17, h * .24, .07), .05, "sangle", R=R)
    return c, R
def radio(p, c, R, mat="plastique", h=2.6, antenne=5.0, voyant="vert_lum", l=1.15, e=.85):
    c = np.array(c, float); p.pave("radio", c, (l / 2, h / 2, e / 2), mat, r=.14, R=R, faces="av g d h"); p.boite(c + R @ np.array((0, h * .12, -e / 2)), (l * .34, h * .16, .05), .03, "noir", R=R, op="-"); p.boite(c + R @ np.array((0, -h * .26, -e / 2)), (l * .30, h * .1, .05), .03, "ecran", R=R)
    for i in range(3): p.boite(c + R @ np.array((0, h * (.04 + .08 * i), -e / 2 + .02)), (l * .3, .035, .06), .02, mat, R=R)
    if antenne: a = c + R @ np.array((l * .28, -h / 2, 0)); fil(p, "antenne", a, a + R @ np.array((0, -antenne, 0)), .13, mat)
def fil(p, nom, a, b, r, mat, detail=True, n=3, **k):
    """Tige fine (antenne, manche) : trois faces."""
    return p.tube(nom, a, b, r, mat, n=n, detail=detail, arrondi=.04, **k)
def rouleau(p, nom, a, b, r, mat, sangles=(), n=6, bout="fin", sang="cuir", detail=False):
    """Couverture roulée entre deux points, sangles à certaines places (0..1)."""
    a, b = np.array(a, float), np.array(b, float); p.tube(nom, a, b, r, mat, n=n, bouts="ab", detail=detail, arrondi=.35); d = norm(b - a); x = np.cross(d, (0, 0, 1.0)); x = norm(x) if np.linalg.norm(x) > .1 else np.array((1.0, 0, 0)); R = np.stack([x, d, np.cross(x, d)], 1)
    for t in sangles: p.cyl(a + (b - a) * t, r + .09, .3, sang, R=R, r=.08)
    return R
def gourde(p, c, R, mat, h=2.3, l=1.6, e=1.0, bouchon="plastique"):
    p.pave("gourde", c, (l / 2, h / 2, e / 2), mat, r=.45, R=R, faces="av ar g d h"); p.cyl(np.array(c) + R @ np.array((0, -h / 2 - .15, 0)), .3, .28, bouchon, R=R, r=.08)
def couteau(p, c, R, gaine="cuir", manche="bois", h=3.6, l=.85):
    c = np.array(c, float); p.pave("gaine", c, (l / 2, h / 2, .3), gaine, r=.2, R=R, faces="av g d b"); p.pave("manche_couteau", c + R @ np.array((0, -h / 2 - .75, 0)), (l * .33, .8, .24), manche, r=.18, R=R, faces="av g d h"); p.boite(c + R @ np.array((0, -h / 2, 0)), (l * .62, .12, .3), .08, "acier", R=R)
def grenade(p, c, R, mat="olive", r=.62):
    c = np.array(c, float); p.ell(c, (r, r * 1.15, r), mat); p.pave("grenade", c, (r, r * 1.15, r), mat, prim=False, R=R, faces="av g d h"); p.cyl(c + R @ np.array((0, -r * 1.15, 0)), .22, .3, "acier", R=R); p.boite(c + R @ np.array((.3, -r * .5, -r * .8)), (.12, .7, .06), .04, "acier", R=R)
def lampe(p, a, b, r=.38, mat="plastique", verre="phare", n=6):
    a, b = np.array(a, float), np.array(b, float); p.tube("lampe", a, b, r, mat, n=n, bouts="b"); d = norm(b - a); x = norm(np.cross(d, (0.3, .2, 1.0))); p.cyl(b, r * .8, .06, verre, R=np.stack([x, d, np.cross(x, d)], 1), r=.03)

# ---------------------------------------------------------------- matières d'usage courant
def communes(**k):
    d = dict(
        cuir=M(mt.melange("#6d4528", "#8f6038"), aretes=.6, usure=.6, uc="#b98a58", brillant=.16, dur=14, grain=.035, tache=.08),
        cuir_noir=M(mt.melange("#2b2726", "#3b3533"), aretes=.6, usure=.6, uc="#7a6e64", brillant=.2, dur=16, tache=.06),
        sangle=M(mt.uni("#6f6a4c"), usure=.35, grain=.05), plastique=M(mt.uni("#2c2f33"), usure=.5, uc="#666c72", brillant=.22, dur=22, grain=.015, tache=.03),
        gomme=M(mt.uni("#35322f"), usure=.5, uc="#77706a", grain=.03, boue=.5), acier=M(mt.melange("#8f959b", "#a8adb2"), metal=.85, usure=.5, uc="#e2e6ea", brillant=.4, dur=30, grain=.02),
        laiton=M(mt.melange("#b58a3c", "#cfa453"), metal=.75, usure=.5, uc="#f3dc9a", brillant=.45, dur=26, grain=.02), corne=M(mt.uni("#5a4128"), usure=.4, brillant=.35, dur=20), bois=M(mt.bois("#7d5430", "#a87a48"), usure=.4, brillant=.12),
        ecran=M(mt.uni("#a7c8a0"), usure=0, crasse=.1, lueur=1), vert_lum=M(mt.uni("#6dff7d"), usure=0, crasse=0), phare=M(mt.uni("#fff3c8"), usure=0, crasse=0, brillant=.5), olive=M(mt.melange("#5d6b3a", "#74834a"), usure=.5, uc="#a3ad84", brillant=.12))
    d.update(k); return d

# ---------------------------------------------------------------- gilets et plaques
def gilet(p, mat, y0=.2, y1=10.8, hx_=5.35, hz=3.75, c=1.0, pente=.9, bas=.5, pli=None, etages=1, hzd=None, sauf=(), **k):
    """Gilet fermé : le haut et le bas rejoignent la veste (aucun jour visible)."""
    p.sur("body"); A = [rect(y0, 4.55, 2.95, .8, hz2=2.95), rect(y0 + pente, hx_, hz, c, hz2=hzd or hz)]
    for i in range(1, etages): A.append(rect(y0 + pente + (y1 - bas - y0 - pente) * i / etages, hx_, hz, c, hz2=hzd or hz))
    A += [rect(y1 - bas, hx_, hz, c, hz2=hzd or hz), rect(y1, 4.8, 3.1, .8, hz2=3.1)]; p.fourreau("gilet", A, mat, pli=pli, sauf=sauf, dev=k.pop("dev", 1.9), **k)
    p.mesure("body", (hx_ - .5, 3, -1.5), (hx_, 9, 1.5)).mesure("body", (-hx_, 3, -1.5), (-hx_ + .5, 9, 1.5)).mesure("body", (-2, 3, -hz), (2, 9, -3.1)).mesure("body", (-2, 3, 3.1), (2, 9, hz)); return A
def molle(p, cote, ys, u0, u1, mat, h=.62, ep=.07, pas=1.45, fil="#00000000"):
    """Rangs de sangles cousues."""
    for y in ys:
        a, b = p.surface(cote, u0, y)[0], p.surface(cote, u1, y)[0]; m, n = p.surface(cote, (u0 + u1) / 2, y); d = norm(b - a); R = repere(n); l = np.linalg.norm(b - a); p.boite((a + b) / 2, (l / 2, h / 2, ep), .05, mat, R=R); k = max(1, int(l / pas))
        for i in range(k + 1): q = a + (b - a) * (i / k); p.boite(q - np.array((0, 0, 0)), (.06, h / 2 + .02, ep + .05), .03, "noir", R=R, op="-")
def epauliere(p, mat, y0=-3.7, y1=1.2, e=3.35, ev=.35, c=1.1, haut=1.5, seul=(0, 1, 3, 4, 5, 6, 7), part="right_arm", sym=True, etages=1, dev=.6, dehors=.0, **k):
    """Coque d'épaule qui suit le bras (ouverte côté cou)."""
    p.sur(part, sym); s = -1 if part.startswith("right") else 1; A = [rect(y0, e - haut, e - haut, c * .7, s * (1.0 + dehors * .5)), rect(y0 + haut * .75, e, e, c, s * (1.0 + dehors))]
    for i in range(1, etages + 1): t = i / etages; A.append(rect(y0 + haut * .75 + (y1 - y0 - haut * .75) * t, e + ev * t, e + ev * t, c, s * (1.0 + dehors + ev * t * .4)))
    p.fourreau("epauliere", A, mat, seul=seul, haut=True, dev=dev, **k); return A
def rivets(p, pts, r=.16, mat="acier", cote=None, h=.12):
    for q in pts:
        c, R = p.pose(cote, *q, .02) if cote else (np.array(q[0], float), repere(q[1])); p.ell(c, (r, r, h), mat, R=R)
def genouillere(p, mat, y=5.6, l=3.6, h=3.6, e=.9, r=.6, sangle="sangle", ys=(-1.1, 1.1), ez=2.58, bombe=.5, **k):
    """Coque de genou : façade bombée et sangles derrière la jambe."""
    p.sur("right_leg"); z = -ez; a, b = l / 2, h / 2; cx = -.1; Q = [(-a, -b * .8), (0, -b), (a, -b * .8)]
    P = lambda x, yy, zz: (cx + x, y + yy, zz)
    p.F("genou_h", [P(-a * .7, -b, z - .15), P(a * .7, -b, z - .15), P(a, -b * .1, z - e), P(-a, -b * .1, z - e)], mat, lisse="genou", base=-.2, dev=.5, **k); p.F("genou_b", [P(-a, -b * .1, z - e), P(a, -b * .1, z - e), P(a * .75, b, z - .15), P(-a * .75, b, z - .15)], mat, lisse="genou", base=-.2, dev=.5, **k)
    for s in (-1, 1):
        q = [P(s * a * .7, -b, z - .15), P(s * a, -b * .1, z - e), P(s * a * .75, b, z - .15), P(s * (a + .25), -b * .1, z + .5)]; q = [q[0], q[3], q[2], q[1]] if s > 0 else [q[3], q[0], q[1], q[2]] if False else [q[0], q[1], q[2], q[3]]
        p.F(f"genou_c{s}", q, mat, lisse="genou", base=-.1, dev=.3, **k)
    B = rect(y + ys[0], ez, ez, .5, -.1)
    for yy in ys: p.fourreau(f"sg{yy}", [rect(y + yy - .4, ez + .02, ez + .02, .5, -.1), rect(y + yy + .4, ez + .02, ez + .02, .5, -.1)], sangle, sauf=(0,), detail=True, dev=.3) if False else p.fourreau(f"sg{yy}", [rect(y + yy - .4, ez + .06, ez + .06, 0, -.1), rect(y + yy + .4, ez + .06, ez + .06, 0, -.1)], sangle, sauf=(0,), detail=True, dev=.3, lisse=False)
