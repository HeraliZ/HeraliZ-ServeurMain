"""Corps et vêtements de la version 2 : mêmes blocs que le joueur (tête, torse, bras, jambes), légèrement effilés, plis et coutures dessinés, doigts découpés."""
from coiffures2 import *

COUL = dict(noir="#2a2b30", anthracite="#454952", gris="#80858d", clair="#b9bdc4", blanc="#ecebe5", creme="#e3d6b8", marine="#2d3d66", denim="#4a71ab", ciel="#86aed3", olive="#6b7343", foret="#3d6b45",
            kaki="#b7a478", brun="#74502f", bordeaux="#86293a", rouge="#b8372f", orange="#d9762f", moutarde="#d9a534", violet="#66468c", rose="#dc86a4", sarcelle="#2f7f83")
co = lambda c: COUL.get(c, c)


# ------------------------------------------------------------------------------------------------ briques
def pli(pts, w, c, o=.55, lum=True):
    """Un pli net : il part d'une couture, large, et meurt en pointe (courbe à 3 points) ; un creux franc, une pente plus douce dessous, une arête claire dessus."""
    p0, p1, p2 = [np.array(p, float) for p in pts]
    k = np.linspace(0, 1, 9)[:, None]
    q = p0 * (1 - k) ** 2 + 2 * p1 * k * (1 - k) + p2 * k ** 2
    tg = np.gradient(q, axis=0)
    n = np.stack([-tg[:, 1], tg[:, 0]], 1) / np.maximum(np.linalg.norm(tg, axis=1), 1e-6)[:, None]
    if n[4, 1] < 0:
        n = -n
    e = (np.sqrt(np.clip(k + .10, 0, 1)) * (1 - k) ** .85) * w * 1.7

    def forme(a, b):
        A, B = q + n * e * a, (q + n * e * b)[::-1]
        return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in np.vstack([A, B])) + " Z"
    return (P(forme(-.62, 0), cla(c, .30), o * .60) if lum else "") + P(forme(0, 2.5), som(c, .42), o * .34) + P(forme(0, 1.0), som(c, .46), o * 1.05)


def couture(d, c, fil=None, e=.07):
    return L(d, som(c, .42), e * 1.5, .9) + (L(d, fil, e * .9, .95, stroke_dasharray=".22 .20", transform="translate(.0 .16)") if fil else "")


def bouton(x, y, c="#efe9da", r=.20):
    return EL(x, y + .06, r * 1.1, r * 1.1, "#000000", .35) + EL(x, y, r, r, c) + EL(x - .05, y - .06, r * .45, r * .4, "#ffffff", .7)


def matiere(motif, w, h, c, c2, seed=0):
    """Tissu de fond : uni, carreaux, rayures, camouflage, côtes, maille."""
    c, c2 = co(c), co(c2)
    g, u = grad([(0, cla(c, .08)), (.55, c), (1, som(c, .12))])
    o = g + R(0, 0, w, h, u)
    if motif == "carreaux":
        p = 2.05
        for i in range(int(w / p) + 2):
            o += R(i * p, 0, p * .46, h, c2, .62) + R(i * p + p * .70, 0, .10, h, cla(c, .55), .8)
        for j in range(int(h / p) + 2):
            o += R(0, j * p + .3, w, p * .46, c2, .62) + R(0, j * p + .3 + p * .70, w, .10, cla(c, .55), .8)
    elif motif == "rayures":
        for j in range(int(h / 1.5) + 1):
            o += R(0, j * 1.5 + .5, w, .72, c2)
    elif motif == "camo":
        rg = np.random.default_rng(seed + 7)
        for k, q in enumerate((c2, som(c, .5), cla(c, .30))):
            for _ in range(int(w * h / (6.5 + 3 * k))):
                x, y, r = rg.uniform(-1, w + 1), rg.uniform(-1, h + 1), rg.uniform(.55, 1.25) * (1 - .14 * k)
                an = np.linspace(0, 2 * np.pi, 8)[:-1]
                pt = [(x + np.cos(b) * r * rg.uniform(.7, 1.7), y + np.sin(b) * r * rg.uniform(.45, .95)) for b in an]
                mi = [((pt[i][0] + pt[(i + 1) % 7][0]) / 2, (pt[i][1] + pt[(i + 1) % 7][1]) / 2) for i in range(7)]
                d = f"M{mi[-1][0]:.2f},{mi[-1][1]:.2f}" + "".join(f" Q{pt[i][0]:.2f},{pt[i][1]:.2f} {mi[i][0]:.2f},{mi[i][1]:.2f}" for i in range(7)) + "Z"
                o += P(d, q, .95)
    elif motif == "cotes":
        for i in range(int(w / .62) + 1):
            o += R(i * .62, 0, .20, h, som(c, .34), .55) + R(i * .62 + .28, 0, .14, h, cla(c, .25), .45)
    elif motif == "maille":
        for i in range(int(w / 2.6) + 1):                               # torsades
            x = i * 2.6 + 1.0
            o += R(x - .75, 0, .12, h, som(c, .4), .7) + R(x + .75, 0, .12, h, som(c, .4), .7)
            for j in range(int(h / 1.3) + 1):
                y = j * 1.3
                o += P(f"M{x - .5},{y} C{x - .5},{y + .6} {x + .5},{y + .5} {x + .5},{y + 1.2} L{x + .1},{y + 1.3} C{x},{y + .9} {x - .5},{y + .9} {x - .5},{y} Z", som(c, .36), .75) + P(f"M{x + .5},{y} C{x + .5},{y + .5} {x - .3},{y + .6} {x - .5},{y + 1.1} L{x - .2},{y + .75} C{x},{y + .5} {x + .2},{y + .3} {x + .5},{y} Z", cla(c, .30), .55)
    return o


def cotes(x, y, w, h, c):
    return R(x, y, w, h, som(c, .10)) + "".join(R(x + i * .42, y, .17, h, som(c, .42), .75) for i in range(int(w / .42) + 1)) + L(f"M{x},{y} H{x + w}", som(c, .5), .10)


# ------------------------------------------------------------------------------------------------ hauts
HAUTS = dict(tshirt=dict(m=5.0), debardeur=dict(m=0), pull=dict(m=9.4, motif="maille"), sweat=dict(m=9.4), carreaux=dict(m=7.2, motif="carreaux"), veste=dict(m=9.4), raye=dict(m=9.2, motif="rayures"),
             camo=dict(m=5.0, motif="camo"), polo=dict(m=5.0), henley=dict(m=9.2), chemise=dict(m=9.2), colv=dict(m=5.0), long=dict(m=9.2))
NOMS_HAUTS = dict(tshirt="T-shirt", debardeur="Débardeur", pull="Pull torsadé", sweat="Sweat à capuche", carreaux="Chemise à carreaux", veste="Veste ouverte", raye="Marinière", camo="T-shirt camouflage", polo="Polo", henley="Henley", chemise="Chemise", colv="Col V")
WT, DT = 8.1, 4.4
TT = 2 * (WT + DT)                                  # tour du torse
CX, DX_ = DT + WT / 2, 2 * DT + WT * 1.5            # milieu du devant, milieu du dos


def plis_torse(c, femme):
    x0, x1 = DT, DT + WT
    o = pli(((x0 + .1, 2.2), (x0 + 1.6, 2.9), (x0 + 2.6, 4.2)), .22, c) + pli(((x1 - .1, 2.2), (x1 - 1.6, 2.9), (x1 - 2.6, 4.2)), .22, c)
    o += pli(((x0 + .2, 9.4), (x0 + 2.0, 8.6), (x0 + 3.4, 9.2)), .20, c) + pli(((x1 - .2, 8.8), (x1 - 1.8, 8.2), (x1 - 3.3, 8.7)), .20, c) + pli(((x0, 10.8), (x0 + 1.4, 10.0), (x0 + 2.8, 10.3)), .18, c)
    if femme:
        o += P(f"M{x0 + .7},3.6 C{x0 + 1.0},5.7 {CX - .7},5.8 {CX},4.9 C{CX + .7},5.8 {x1 - 1.0},5.7 {x1 - .7},3.6 C{x1 - 1.2},5.0 {CX + .9},5.1 {CX},4.5 C{CX - .9},5.1 {x0 + 1.2},5.0 {x0 + .7},3.6 Z", som(c, .40), .30)
    else:
        o += P(f"M{x0 + .9},4.2 C{x0 + 1.6},5.0 {CX - .8},5.0 {CX},4.6 C{CX + .8},5.0 {x1 - 1.6},5.0 {x1 - .9},4.2 C{x1 - 1.8},4.7 {CX + .8},4.7 {CX},4.4 C{CX - .8},4.7 {x0 + 1.8},4.7 {x0 + .9},4.2 Z", som(c, .40), .17)
    o += pli(((DX_ - 3.6, 2.4), (DX_ - 1.6, 3.4), (DX_ - .5, 5.6)), .24, c) + pli(((DX_ + 3.6, 2.4), (DX_ + 1.6, 3.4), (DX_ + .5, 5.6)), .24, c) + pli(((DX_ - 4, 8.6), (DX_ - 2.4, 9.6), (DX_ - .3, 9.5)), .22, c) + pli(((DX_ + 4, 9.2), (DX_ + 2.4, 10.0), (DX_ + 1.0, 9.9)), .20, c)
    for x in (0, 2 * 0 + DT + WT):
        o += pli(((x + .5, 1.6), (x + 2.2, 3.0), (x + 2.0, 5.2)), .26, c) + pli(((x + .6, 8.6), (x + 2.2, 8.2), (x + 3.8, 9.2)), .20, c)
        o += R(x, 0, DT, 12, som(c, .4), .22)
    return o


def col_peau(peau, prof, larg, v=False):
    """Encolure : la peau du cou, avec les clavicules et une ombre sous le menton."""
    t = tons(PEAU.get(peau, peau))
    d = f"M{CX - larg},-.1 " + (f"L{CX},{prof} L{CX + larg},-.1 Z" if v else f"C{CX - larg * .9},{prof * 1.15} {CX + larg * .9},{prof * 1.15} {CX + larg},-.1 Z")
    return coupe(d, R(CX - 4, -.2, 8, 6, t["c"]) + R(CX - 4, -.2, 8, .75, t["o1"]) + L(f"M{CX - 1.9},1.35 C{CX - 1.2},1.0 {CX - .6},1.2 {CX - .3},1.6 M{CX + 1.9},1.35 C{CX + 1.2},1.0 {CX + .6},1.2 {CX + .3},1.6", t["o1"], .14)), d


def torse(p, os_="body"):
    s, c, c2, peau, f = p["haut"], co(p["c1"]), co(p.get("c2", "blanc")), p["peau"], p.get("femme")
    q = HAUTS[s]
    t = tons(PEAU.get(peau, peau))
    V = []
    o = matiere(q.get("motif"), TT, 12, c, c2)
    bas_ = 11.0 if s in ("sweat", "pull", "veste") else 11.55
    if s == "debardeur":
        o = R(0, 0, TT, 12, t["c"]) + R(0, 0, DT, 12, t["o1"], .5) + P(f"M{CX - 2.9},-.1 L{CX - 2.0},-.1 C{CX - 1.8},2.6 {CX + 1.8},2.6 {CX + 2.0},-.1 L{CX + 2.9},-.1 C{CX + 2.9},2.4 {CX + 3.3},3.6 {DT + WT + .2},3.9 L{DT + WT + .2},12 L{DT - .2},12 L{DT - .2},3.9 C{CX - 3.3},3.6 {CX - 2.9},2.4 {CX - 2.9},-.1 Z", c)
        o += R(-.1, 3.9, DT + .2, 9, c) + R(DT + WT, 3.9, DT, 9, c) + P(f"M{DX_ - 2.6},-.1 L{DX_ - 1.7},-.1 C{DX_ - 1.5},1.6 {DX_ + 1.5},1.6 {DX_ + 1.7},-.1 L{DX_ + 2.6},-.1 C{DX_ + 2.4},2.4 {DX_ + 3},3.7 {TT},3.9 L{TT},12 L{2 * DT + WT},12 L{2 * DT + WT},3.9 C{DX_ - 3},3.7 {DX_ - 2.4},2.4 {DX_ - 2.6},-.1 Z", c)
        o += L(f"M{CX - 2.0},-.1 C{CX - 1.8},2.6 {CX + 1.8},2.6 {CX + 2.0},-.1 M{CX - 2.9},-.1 C{CX - 2.9},2.4 {CX - 3.3},3.6 {DT},3.9 M{CX + 2.9},-.1 C{CX + 2.9},2.4 {CX + 3.3},3.6 {DT + WT},3.9 M0,3.9 H{DT} M{DT + WT},3.9 H{2 * DT + WT}", som(c, .28), .13)
        o += coupe(f"M{CX - 1.9},-.1 C{CX - 1.7},2.4 {CX + 1.7},2.4 {CX + 1.9},-.1 Z", R(CX - 3, -.2, 6, .8, t["o1"]) + L(f"M{CX - 1.7},1.35 C{CX - 1.2},1.0 {CX - .6},1.2 {CX - .3},1.6 M{CX + 1.7},1.35 C{CX + 1.2},1.0 {CX + .6},1.2 {CX + .3},1.6", t["o1"], .14))
        o += coupe(f"M0,4.2 H{TT} V12 H0 Z", plis_torse(c, f))
    else:
        o += plis_torse(c, f)
    if s in ("tshirt", "camo", "raye", "pull", "henley", "colv", "long"):
        cp, d = col_peau(peau, 2.3 if s == "colv" else 1.15, 1.8, s == "colv")
        o += L(d, som(c, .16), .75) + L(d, som(c, .45), .09) + cp + L(d, som(c, .45), .08) + R(DX_ - 1.9, 0, 3.8, .40, som(c, .16)) + L(f"M{DX_ - 1.9},.42 H{DX_ + 1.9}", som(c, .45), .08)
        if s == "henley":
            o += R(CX - .5, 1.3, 1.0, 3.0, cla(c, .10)) + L(f"M{CX - .5},1.3 V4.3 H{CX + .5} V1.3", som(c, .42), .08) + bouton(CX, 2.1) + bouton(CX, 2.95) + bouton(CX, 3.8)
    if s in ("sweat", "pull", "veste"):
        o += cotes(0, bas_, TT, 1.05, c)
    else:
        o += couture(f"M0,{bas_ - .15} H{TT}", c, cla(c, .4))
    for x in (0, DT, DT + WT, 2 * DT + WT):                                     # coutures d'épaule et de côté
        if s != "debardeur" and x in (0, DT + WT):
            o += couture(f"M{x + DT / 2},0 V{bas_}", c)
    if s == "sweat":
        cp, d = col_peau(peau, 1.0, 1.5)
        o += cp + P(f"M{CX - 2.4},7.0 L{CX + 2.4},7.0 L{CX + 3.3},9.4 L{CX + 3.3},10.9 L{CX - 3.3},10.9 L{CX - 3.3},9.4 Z", cla(c, .07)) + couture(f"M{CX - 3.3},10.9 L{CX - 3.3},9.4 L{CX - 2.4},7.0 L{CX + 2.4},7.0 L{CX + 3.3},9.4 L{CX + 3.3},10.9", c, cla(c, .45))
        for z in (-1, 1):
            o += P(f"M{CX + z * 2.4},7.05 L{CX + z * 3.25},9.4 L{CX + z * 2.95},9.5 L{CX + z * 2.1},7.05 Z", som(c, .5), .9)
            o += L(f"M{CX + z * .95},1.0 C{CX + z * 1.05},2.4 {CX + z * .85},3.0 {CX + z * .95},4.3", som(c, .5), .32, .7) + L(f"M{CX + z * .9},.9 C{CX + z * 1.0},2.3 {CX + z * .8},2.9 {CX + z * .9},4.2", "#f1ece0", .22) + R(CX + z * .9 - .12, 4.1, .24, .5, "#a9adb5")
    if s in ("carreaux", "chemise", "polo"):
        n = 4.0 if s == "polo" else 12
        cp, d = col_peau(peau, 2.1, 1.35, True)
        ts = R(CX - 2, .9, 4, 2, "#ecebe5") if s == "carreaux" else ""
        o += R(CX - .55, .6, 1.1, n - .6 - (.45 if n == 12 else 0), cla(c, .10), .55) + L(f"M{CX + .55},.6 V{n}", som(c, .5), .09) + L(f"M{CX - .55},.6 V{n}", som(c, .4), .05)
        o += cp + (coupe(d, ts) if ts else "")
        for y in ([2.6, 3.4] if s == "polo" else [2.9, 5.0, 7.1, 9.2]):
            o += bouton(CX, y)
        if s != "polo":
            for z in ((-1, 1) if s == "carreaux" else (1,)):
                x = CX + z * 2.35
                o += P(f"M{x - 1.05},3.7 H{x + 1.05} V6.0 L{x},6.5 L{x - 1.05},6.0 Z", cla(c, .06), .35) + couture(f"M{x - 1.05},3.7 V6.0 L{x},6.5 L{x + 1.05},6.0 V3.7 Z", c) + R(x - 1.12, 3.45, 2.24, .72, som(c, .20), .55) + L(f"M{x - 1.12},4.17 H{x + 1.12}", som(c, .55), .09) + bouton(x, 4.0, r=.14)
    if s == "veste":
        tc = c2
        dedans = R(CX - 2, 0, 4, 11.5, tc) + pli(((CX - .9, 4.0), (CX - .2, 5.4), (CX + .7, 5.9)), .2, tc) + pli(((CX - .8, 8.2), (CX, 8.8), (CX + .9, 8.5)), .2, tc) + P(f"M{CX - 2},0 H{CX - .85} L{CX - .65},11.6 H{CX - 2} Z", som(tc, .4), .55)
        cp, d = col_peau(peau, 1.15, 1.7)
        o += coupe(f"M{CX - 1.35},-.1 L{CX - 1.0},11.6 L{CX + 1.0},11.6 L{CX + 1.35},-.1 Z", dedans + L(d, som(tc, .22), .5) + cp)
        for z in (-1, 1):
            o += L(f"M{CX + z * 1.42},.4 L{CX + z * 1.06},11.6", "#3b3a36", .34) + L(f"M{CX + z * 1.40},.5 L{CX + z * 1.05},11.6", "#d8c48a", .22, 1, stroke_dasharray=".02 .30")
            x = CX + z * 2.75
            o += P(f"M{x - .95},3.5 H{x + .95} V6.0 H{x - .95} Z", cla(c, .06), .5) + couture(f"M{x - .95},3.5 V6.0 H{x + .95} V3.5", c, cla(c, .42)) + P(f"M{x - 1.05},3.2 H{x + 1.05} V4.0 L{x},4.45 L{x - 1.05},4.0 Z", cla(c, .10)) + L(f"M{x - 1.05},4.0 L{x},4.45 L{x + 1.05},4.0", som(c, .5), .10) + bouton(x, 4.0, "#d8c48a", .15)
            o += L(f"M{x - z * .5},7.6 L{x + z * .7},9.6", som(c, .5), .22) + L(f"M{x - z * .5 + .14},7.6 L{x + z * .7 + .14},9.6", cla(c, .35), .07)
        o += couture(f"M{DX_ - 4},2.7 H{DX_ + 4}", c, cla(c, .42))
    if p.get("ceinture", True) and s not in ("sweat", "pull", "veste", "raye", "henley", "tshirt", "camo", "colv", "long") or p.get("ceinture") == "oui":
        cu = "#5b3a24"
        o += R(0, 10.95, TT, 1.05, cu) + R(0, 10.95, TT, .12, cla(cu, .25)) + R(0, 11.86, TT, .14, som(cu, .5)) + R(CX - .8, 10.85, 1.6, 1.25, "#c8a24a", 1, .18) + R(CX - .48, 11.14, .96, .66, cu, 1, .08) + R(CX - .8, 10.85, 1.6, .16, "#f2dc92", 1, .08)
    o += p.get("sur_torse", "")
    dess = Region(WT, DT, 10, R(0, 0, WT, DT, cla(c, .05) if s != "debardeur" else t["c"]) + (matiere(q.get("motif"), WT, DT, c, c2) if q.get("motif") in ("carreaux", "camo", "rayures") else ""))
    r = Region(TT, 12, 22, o)
    if f:                                                                        # taille marquée : deux étages, la même image coupée en deux
        k = 7.2
        r1, r2 = Region(TT, k, 22, o), Region(TT, 12 - k, 22, f'<g transform="translate(0 {-k})">{o}</g>')
        V += [Vol(os_, ((-4.0, 4.0, -2.15, 2.15), 0), ((-3.55, 3.55, -2.0, 1.95), k), r1, dims=(WT, DT), dessus=dess, faces=COTES | DESSUS, nom="torse"),
              Vol(os_, ((-3.55, 3.55, -2.0, 1.95), k), ((-4.0, 4.0, -2.2, 2.2), 12), r2, dims=(WT, DT), dessous=dess, faces=COTES | DESSOUS, nom="torse")]
    else:
        V.append(Vol(os_, ((-4.05, 4.05, -2.2, 2.2), 0), ((-3.95, 3.95, -2.15, 2.15), 12), r, dims=(WT, DT), dessus=dess, dessous=Region(1, 1, 4, R(0, 0, 1, 1, som(c, .5))), nom="torse"))
    # pièces en relief
    if s == "sweat":
        cap = Region(8, 4, 16, matiere(None, 8, 4, c, c2) + pli(((.6, .8), (4, 3.4), (7.4, .8)), .35, c, .6) + pli(((1.8, .6), (4, 2.0), (6.2, .6)), .25, c, .5) + couture("M4,0 V4", c, cla(c, .4)))
        cc = Region(4, 2, 14, matiere(None, 4, 2, c, c2) + L("M0,1.75 H4", som(c, .45), .10) + pli(((.2, .4), (2, 1.2), (3.8, .5)), .2, c))
        V.append(Vol(os_, ((-3.5, 3.5, .8, 4.3), -.9), ((-3.0, 3.0, 1.9, 3.1), 3.2), cap, dims=(8, 0.001), dessus=cap, faces=COTES | DESSUS, nom="capuche"))
        for k in (DROITE, GAUCHE, ARRIERE, AVANT):
            V[-1].t[k] = (cap, 0, 1) if k in (ARRIERE, AVANT) else (cc, 0, 1)
        for z in (-1, 1):
            V.append(Vol(os_, ((*sorted((z * 1.5, z * 3.9)), -2.5, 1.2), -.75), ((*sorted((z * .8, z * 3.6)), -2.55, 1.2), .75), None, avant=cc, dessus=cc, faces=AVANT | DESSUS | DROITE | GAUCHE, nom="col"))
            V[-1].t[DROITE] = V[-1].t[GAUCHE] = (cc, 0, 1)
    if s in ("carreaux", "chemise", "polo", "veste"):
        mt = q.get("motif") if s == "carreaux" else None
        cc = Region(3, 1.6, 18, matiere(mt, 3, 1.6, c, c2) + R(0, 0, 3, 1.6, cla(c, .25), .45) + L("M0,0 V1.6 H3 V0", som(c, .5), .22) + couture("M.18,0 V1.4 H2.8 V0", c, cla(c, .5) if s == "veste" else None))
        g = 1.4 if s != "veste" else 2.0
        for z in (-1, 1):
            x0, x1 = sorted((z * .55 if s != "veste" else z * 1.25, z * 3.4))
            v = Vol(os_, ((x0, x1, -2.45, -2.1), -.35), ((x0, x1, -2.65, -2.2), g - .35), None, avant=cc, dessus=cc, dessous=cc, faces=AVANT | DESSUS | DESSOUS | DROITE | GAUCHE, nom="col")
            k = "g" if z < 0 else "d"
            v.c[f"b{k}g"] = tuple(np.array(v.c[f"b{k}g"]) + (z * .55, -.25, 0))
            v.c[f"b{k}a"] = tuple(np.array(v.c[f"b{k}a"]) + (z * .55, -.25, 0))
            v.t[DROITE] = v.t[GAUCHE] = (cc, 0, 1)
            V.append(v)
    if s == "pull":
        cc = Region(16, 1.3, 14, cotes(0, 0, 16, 1.3, c))
        V.append(Vol(os_, ((-2.5, 2.5, -2.35, 1.9), -.55), ((-2.9, 2.9, -2.5, 2.1), .7), cc, dims=(4, 4), faces=COTES, nom="col"))
    return V


# ------------------------------------------------------------------------------------------------ bras et mains
def main_(peau, h=3.0, gant=None):
    """La main dépliée (tour 13 x h) : dos, paume, doigts séparés par de vrais vides, ongles. Bras droit : la face droite montre le dos de la main."""
    t = tons(co(gant)) if gant else tons(PEAU.get(peau, peau))
    d, w = 3.3, 3.2
    o = ""
    def face(x, l, bords, longs, ongles):
        s = R(x - .02, -.1, l + .04, h * .42 + .1, t["c"])
        for i in range(len(bords) - 1):
            a, b, lo = x + bords[i], x + bords[i + 1], longs[i]
            m = (a + b) / 2
            r = (b - a) / 2 - .025
            y1 = h * lo
            s += P(f"M{m - r},{h * .36} V{y1 - r} A{r},{r} 0 0 0 {m + r},{y1 - r} V{h * .36} Z", t["c"]) + P(f"M{m + r * .30},{h * .40} V{y1 - r * .4} A{r},{r} 0 0 0 {m + r},{y1 - r} V{h * .40} Z", t["o1"])
            s += L(f"M{m - r * .55},{h * .66} H{m + r * .5}", t["o2"], .055, .7)
            if ongles and not gant:
                s += P(f"M{m - r * .52},{y1 - .46} H{m + r * .42} V{y1 - .22} C{m + r * .3},{y1 - .08} {m - r * .4},{y1 - .08} {m - r * .52},{y1 - .22} Z", t["l"])
            if i:
                s += L(f"M{a},{h * .32} V{h * .60}", t["o3"], .09)
        return s
    q = d / 4
    b4 = [0, q, 2 * q, 3 * q, d]
    o += face(0, d, b4, [.90, .97, 1.0, .95], True)                                     # dos de la main (côté droit : dos -> devant)
    o += L(f"M.45,{h * .24} C.8,{h * .16} 1.0,{h * .16} 1.2,{h * .24} M1.35,{h * .22} C1.6,{h * .14} 1.9,{h * .14} 2.1,{h * .22}", t["o1"], .09)
    o += face(d, w, [0, w * .36, w], [.95, .93], False) + R(d + w * .36, h * .36, w * .64, h * .60, t["o1"], .55)            # tranche : index
    o += face(d + w, d, b4, [.95, 1.0, .97, .90], False) + EL(d + w + 1.6, h * .20, 1.1, .5, t["o1"], .8)                    # paume
    o += face(2 * d + w, w, [0, w * .64, w], [.88, .88], False)
    return Region(2 * (d + w), h, 24, o), t, (w, d)


def bras(p, cote):
    s, c, c2, peau, f = p["haut"], co(p["c1"]), co(p.get("c2", "blanc")), p["peau"], p.get("femme")
    q = HAUTS[s]
    os_, sg = ("right_arm", -1) if cote == "d" else ("left_arm", 1)
    xc = -1.0 if cote == "d" else 1.0
    m = q["m"]
    if p.get("manches"):
        m = p["manches"]
    k = .90 if f else 1.0
    t = tons(PEAU.get(peau, peau))
    V = []
    hm, y_main = 3.0, 7.15
    la = lambda y: (2.02 - .035 * (y + 2)) * k                          # demi-largeur de la manche
    lp = lambda y: (1.86 - .026 * (y + 2)) * k                          # demi-largeur de la peau
    bte = lambda h: (xc - h, xc + h, -h, h)
    if m:
        T_ = 16
        o = matiere(q.get("motif"), T_, m, c, c2, 3)
        o += pli(((4.0, 1.0), (2.6, 2.0), (.9, 2.1)), .24, c) + pli(((8.0, .8), (6.6, 2.1), (4.9, 2.6)), .24, c) + pli(((8.1, 1.0), (9.4, 2.2), (11.2, 2.4)), .22, c) + pli(((12.0, 1.0), (13.4, 2.2), (15.2, 2.5)), .22, c)
        if m > 6:
            e = 5.0
            o += pli(((4.1, e - .9), (2.6, e - .2), (.7, e - .6)), .30, c) + pli(((4.1, e + .2), (2.9, e + 1.0), (1.4, e + 1.1)), .26, c)
            o += pli(((4.1, e - .8), (5.8, e - .2), (7.2, e - 1.2)), .30, c) + pli(((4.1, e + .4), (5.6, e + .5), (7.7, e + 1.3)), .24, c) + pli(((15.9, e - .5), (14.4, e + .3), (12.6, e + .1)), .26, c) + pli(((8.2, e - .4), (9.8, e + .4), (11.4, e + .1)), .24, c)
            if m > 8.5:
                o += pli(((.1, m - 1.9), (1.4, m - 1.3), (2.9, m - 1.4)), .22, c) + pli(((8.0, m - 2.2), (6.6, m - 1.5), (5.2, m - 1.5)), .24, c) + pli(((12.1, m - 2.0), (13.6, m - 1.4), (15.0, m - 1.5)), .22, c)
        o += R(8, 0, 4, m, som(c, .4), .16)
        o += couture(f"M0,.35 H{T_}", c)
        if s in ("sweat", "pull", "veste"):
            o += cotes(0, m - .95, T_, 1.0, c)
        elif s != "carreaux":
            o += couture(f"M0,{m - .4} H{T_}", c, cla(c, .4))
        o += p.get("sur_manche", "")
        de = Region(4, 4, 10, matiere(q.get("motif"), 4, 4, c, c2, 5))
        V.append(Vol(os_, (bte(la(-2)), -2), (bte(la(-2 + m)), -2 + m), Region(T_, m, 18, o), dims=(4, 4), dessus=de, dessous=Region(1, 1, 4, R(0, 0, 1, 1, som(c, .55))), nom="manche"))
        if s == "carreaux":                                                 # revers roulé
            rr = Region(16, 1.3, 16, matiere("carreaux", 16, 1.3, som(c, .12), c2, 5) + R(0, 0, 16, .12, cla(c, .4), .7) + R(0, 1.12, 16, .18, som(c, .5), .8))
            h = la(-2 + m) + .16
            V.append(Vol(os_, (bte(h), -3.2 + m), (bte(h), -1.95 + m), rr, dims=(4, 4), dessus=de, dessous=de, nom="revers"))
    y0 = -2 + m - .3 if m else -2
    if y0 < y_main - .4:
        h = y_main - y0
        o = R(0, 0, 16, h, t["c"]) + R(8, 0, 4, h, t["o1"], .6)
        o += P(f"M3.0,0 L4.6,0 C5.2,{h * .4} 4.9,{h * .8} 4.6,{h} L3.4,{h} C3.8,{h * .6} 3.8,{h * .4} 3.0,0 Z", t["o1"], .8) + P(f"M1.0,0 C.7,{h * .3} .9,{h * .6} 1.4,{h * .85} C1.8,{h * .6} 1.8,{h * .3} 1.6,0 Z", t["l"], .6)
        if not m:
            o += P("M0,2.4 C1.4,4.2 3.2,3.8 4.4,2.2 C3.2,4.6 1.2,5.2 0,2.4 Z", t["o1"]) + P(f"M0,5.6 C1.4,6.6 2.8,6.4 4,5.6 C2.8,7.2 1.4,7.2 0,5.6 Z", t["o1"])
        else:
            o += R(0, 0, 16, .55, t["o2"], .55)
        o += p.get("sur_avant_bras", "")
        V.append(Vol(os_, (bte(lp(y0)), y0), (bte(lp(y_main)), y_main), Region(16, h, 16, o), dims=(4, 4), dessus=Region(1, 1, 4, R(0, 0, 1, 1, t["c"])), faces=COTES | (0 if m else DESSUS), nom="bras"))
    r, tm, (w, d) = main_(peau, hm, p.get("gants"))
    e = 1.56 * k
    a, b = (xc - e * .90, xc + e * .90, -e, e), (xc - e * .72 + sg * -.12, xc + e * .72 + sg * -.12, -e * .92 - .1, e * .88 - .1)
    v = Vol(os_, (a, y_main - .1), (b, y_main - .1 + hm), r, dims=(w, d), faces=COTES, nom="main")
    if cote == "g":                                                          # image retournée : le pouce reste devant
        q_ = 2 * (w + d)
        v.t[GAUCHE], v.t[AVANT], v.t[DROITE], v.t[ARRIERE] = (r, d / q_, 0), (r, (d + w) / q_, d / q_), (r, (2 * d + w) / q_, (d + w) / q_), (r, 1, (2 * d + w) / q_)
    V.append(v)
    sous = Region(1, 1, 40, R(0, 0, 1, 1, tm["o3"]) + "".join(R(0, .02 + i * .245, 1, .215, tm["c"], 1, .09) + R(.62, .02 + i * .245, .38, .215, tm["o1"], 1, .09) for i in range(4)))
    yb = y_main - .1 + hm * .89
    V.append(Vol(os_, (bte(1), yb - .05), ((xc - e * .74 + sg * -.1, xc + e * .74 + sg * -.1, -e * .92, e * .86), yb), None, dessous=sous, faces=DESSOUS, nom="paume"))
    po = Region(1, 2.4, 24, R(0, 0, 1, 2.4, tm["c"]) + R(.62, 0, .4, 2.4, tm["o1"]) + ("" if p.get("gants") else P("M.24,1.75 H.70 V2.15 C.6,2.36 .34,2.36 .24,2.15 Z", tm["l"])) + L("M.2,1.1 H.8", tm["o2"], .06, .8))
    V += ruban(os_, ((xc - sg * .75 * k, y_main - .2, -1.34 * k), (xc - sg * .92 * k, y_main + 1.15, -1.56 * k), (xc - sg * .80 * k, y_main + 2.0, -1.56 * k)), ((.44 * k, .40), (.42 * k, .38), (.32 * k, .24)), po, (0, 0, -1), bout=True, dos=False, nom="pouce")
    return V


# ------------------------------------------------------------------------------------------------ jambes et chaussures
HAUT_CH = {"baskets": 10.1, "bottines": 8.2, "rangers": 6.6, "rando": 7.6, "ville": 10.4, "pluie": 5.4, "sandales": 10.7, "pieds": 10.7}
SOUPLES = ("jogging", "survet", "moulant")
BAS = dict(jean="Jean", cargo="Cargo", dechire="Jean déchiré", jogging="Jogging", short="Short", pantalon="Pantalon", camo="Treillis")
CHAUSS = dict(baskets="Baskets", bottines="Bottines", rangers="Rangers")


def jambes(p):
    s, c, peau, f = p["bas"], co(p["c3"]), p["peau"], p.get("femme")
    t = tons(PEAU.get(peau, peau))
    ch, cc = p.get("chauss", "bottines"), co(p.get("c4", "brun"))
    haut_ch = HAUT_CH[ch]
    T_ = 16                                                                  # droite (extérieur) 0-4, devant 4-8, gauche (intérieur) 8-12, dos 12-16
    lg = 6.6 if s == "short" else haut_ch + .25
    fil = "#dba04e" if s in ("jean", "dechire") else cla(c, .38)
    o = "@FOND@"
    if s in ("jean", "dechire"):
        o += flou_(P("M4.7,1.6 C5.2,1.0 6.9,1.0 7.3,1.6 C7.5,4 7.2,6 6.0,6.4 C4.9,6 4.6,4 4.7,1.6 Z M13,2 C13.4,1.2 15,1.2 15.2,2 C15.2,5 14.8,6 14,6 C13.2,6 13,5 13,2 Z", cla(c, .35), .45), .35)
    o += pli(((8.0, .7), (6.8, 1.9), (4.9, 2.2)), .22, c) + pli(((8.0, 1.6), (7.2, 2.6), (6.0, 3.0)), .18, c)
    for y in (5.3, 6.4):
        s_ = 1 if y < 6 else -1
        o += pli(((4.1, y - .5 * s_), (5.2, y + .2), (6.6, y + .1 * s_)), .28, c) + pli(((15.9, y - .2), (14.4, y + .5 * s_), (12.5, y + .4)), .28, c) + pli(((3.9, y - .3 * s_), (2.6, y + .3), (.9, y + .5 * s_)), .24, c) + pli(((8.3, y + .1), (10, y + .6), (11.4, y + .1)), .20, c)
    o += pli(((4.0, lg - 1.7), (5.2, lg - .9), (6.9, lg - .9)), .24, c) + pli(((16, lg - 1.6), (14.6, lg - .8), (12.9, lg - .9)), .24, c) + pli(((4, lg - 1.5), (2.8, lg - .8), (1.0, lg - .9)), .22, c)
    o += R(8, 0, 4, 12, som(c, .4), .24)
    o += couture(f"M2,0 V{lg}", c, fil if s not in SOUPLES else None) + couture(f"M10,0 V{lg}", c)
    if s not in SOUPLES:
        o += L("M4,2.3 C4.8,2.2 5.5,1.6 5.7,0", som(c, .5), .13) + L("M4,2.6 C5.0,2.5 5.8,1.8 6.0,0", fil, .07, 1, stroke_dasharray=".22 .20")
        o += P("M12.8,1.2 H15.2 V3.6 L14,4.2 L12.8,3.6 Z", cla(c, .06), .6) + couture("M12.8,1.2 V3.6 L14,4.2 L15.2,3.6 V1.2 Z", c, fil)
    else:
        o += (R(1.6, 0, .8, 12, "#ecebe5") + R(1.0, 0, .3, 12, "#ecebe5") if s == "survet" else "") + ("" if s == "moulant" else cotes(0, lg - .8, T_, .9, c))
    if s == "dechire":
        for x, y, w, h in ((4.8, 5.0, 2.5, 1.15), (5.2, 2.9, 1.5, .6)):
            o += P(f"M{x},{y + h * .5} C{x + w * .2},{y - h * .1} {x + w * .8},{y} {x + w},{y + h * .4} C{x + w * .8},{y + h * 1.1} {x + w * .2},{y + h} {x},{y + h * .5} Z", t["c"]) + P(f"M{x},{y + h * .5} C{x + w * .2},{y - h * .1} {x + w * .8},{y} {x + w},{y + h * .4} C{x + w * .8},{y + h * .35} {x + w * .2},{y + h * .25} {x},{y + h * .5} Z", t["o2"])
            o += "".join(L(f"M{x + .15 + (w * .1 if i % 2 else 0)},{y + h * (.35 + .22 * i)} H{x + w - .2}", cla(c, .7), .07) for i in range(3))
    if s == "short":
        o += couture(f"M0,{lg - .4} H{T_}", c, fil)
    fd = [o.replace("@FOND@", matiere("camo" if s == "camo" else None, T_, 12, c, p.get("c3b", "foret"), g)) for g in (9, 23)]
    J = []
    for cote, os_, sg in (("d", "right_leg", -1), ("g", "left_leg", 1)):
        k = 1.0
        ha, hb = (1.92, 1.60) if s == "moulant" else (2.02, 1.78) if s not in SOUPLES else (2.02, 1.70)
        hh = lambda y: ha + (hb - ha) * y / 12
        bt = lambda h: (-h + sg * .02, h + sg * .02, -h, h)
        r = Region(T_, lg, 16, fd[0] if cote == "d" or s != "camo" else fd[1])
        v = Vol(os_, (bt(hh(0)), 0), (bt(hh(lg)), lg), r, dims=(4, 4), dessous=Region(1, 1, 4, R(0, 0, 1, 1, som(c, .55))), faces=COTES | (DESSOUS if s == "short" else 0), nom="jambe")
        J.append((cote, v, r))
        if s == "short":
            pk = R(0, 0, 16, 5, t["c"]) + R(8, 0, 4, 5, t["o1"], .6) + R(0, 0, 16, .7, t["o2"], .5) + P("M4.8,.9 C5.4,2 6.6,2 7.2,.9 C6.8,2.6 5.2,2.6 4.8,.9 Z", t["o1"])
            J.append((cote, Vol(os_, (bt(1.62), lg - .3), (bt(1.45), haut_ch + .4), Region(16, haut_ch - lg + .7, 12, pk), dims=(4, 4), faces=COTES, nom="peau"), None))
        if s == "cargo" or s == "camo":
            po = Region(4, 3.4, 16, matiere("camo" if s == "camo" else None, 4, 3.4, cla(c, .05), p.get("c3b", "foret"), 4) + couture("M.2,.2 V3.2 H3.8 V.2", c, fil) + P("M-.1,0 H4.1 V1.05 L2,1.4 L-.1,1.05 Z", cla(c, .12)) + L("M0,1.05 L2,1.4 L4,1.05", som(c, .55), .12) + bouton(2, 1.05, "#d8c48a", .2) + L("M2,1.7 V3.2", som(c, .35), .08))
            x0, x1 = sorted((sg * 1.75, sg * 2.38))
            q = Vol(os_, ((x0, x1, -1.35, 1.35), 3.4), ((x0, x1, -1.4, 1.4), 6.4), None, avant=po, dessus=po, dessous=po, faces=TOUT & ~(GAUCHE if sg < 0 else DROITE), nom="poche")
            q.t[DROITE if sg < 0 else GAUCHE] = (po, 0, 1)
            q.t[ARRIERE] = (po, 0, .16)
            q.t[AVANT] = (po, 0, .16)
            J.append((cote, q, None))
        for q in chaussure(os_, sg, ch, cc, haut_ch):
            J.append((cote, q, None))
    V = []
    for cote, v, r in J:
        if cote == "g" and v.nom in ("jambe", "peau"):                          # la jambe gauche : même image, en miroir
            v.t[GAUCHE], v.t[AVANT], v.t[DROITE], v.t[ARRIERE] = [(q[0], a, b) for q, a, b in ((v.t[GAUCHE], .25, 0), (v.t[AVANT], .5, .25), (v.t[DROITE], .75, .5), (v.t[ARRIERE], 1, .75))]
        V.append(v)
    return V


def chaussure(os_, sg, ch, c, y0):
    """Tige (4 côtés), bout avancé (4 faces), semelle peinte."""
    lac = {"rangers": "#8b8d90", "rando": "#c4472f", "ville": "#2a2623"}.get(ch, "#e9e3d2")
    H = 12 - y0
    sem = {"baskets": "#dcd8ce", "bottines": "#2f2622", "rangers": "#17181a", "rando": "#3a3026", "ville": "#1d1a18"}[ch]
    hs = {"baskets": .9, "ville": .5}.get(ch, .8)
    o = matiere(None, 16, H, c, c) + R(8, 0, 4, H, som(c, .4), .2)
    if ch in ("baskets", "ville"):
        o += R(0, 0, 16, .4, cla(c, .25)) + L(f"M1.3,.55 L2.0,{H - 1.05} M2.1,.55 L2.8,{H - 1.05} M9.3,.55 L10.0,{H - 1.05} M10.1,.55 L10.8,{H - 1.05}", "#ecebe5", .28) + couture(f"M.4,.2 V{H - .9}", c, cla(c, .5))
    else:
        o += R(0, 0, 16, .5, som(c, .22)) + L("M0,.5 H16", som(c, .55), .10) + couture(f"M1.2,.5 C1.0,1.6 1.6,{H - 1.6} 2.8,{H - .8}", c, cla(c, .5)) + R(12, .5, 4, H, som(c, .2), .4) + couture(f"M12.6,.5 V{H - .8} M15.4,.5 V{H - .8}", c)
        o += pli(((.4, H * .42), (2, H * .52), (3.8, H * .40)), .2, c) + pli(((8.4, H * .42), (10, H * .52), (11.8, H * .40)), .2, c)
    yb = H - 1.7 if ch not in ("baskets", "ville") else H - .6
    o += P(f"M5.1,.1 H6.9 L7.1,{H} H4.9 Z", som(c, .30))                                 # languette et laçage croisé
    n = max(2, int(round((yb - .2) / .72)))
    for i in range(n):
        a, b = .35 + (yb - .2) * i / n, .35 + (yb - .2) * (i + 1) / n
        o += L(f"M5.0,{b + .06:.2f} L7.0,{a + .06:.2f} M5.0,{a + .06:.2f} L7.0,{b + .06:.2f}", som(c, .7), .22) + L(f"M5.0,{b:.2f} L7.0,{a:.2f} M5.0,{a:.2f} L7.0,{b:.2f}", lac, .19)
        o += EL(4.85, a, .13, .13, "#c9b27a") + EL(7.15, a, .13, .13, "#c9b27a")
    o += R(0, H - hs, 16, hs, sem) + R(0, H - hs, 16, .12, cla(sem, .35)) + ("" if ch in ("baskets", "ville") else "".join(R(i * .8, H - .26, .4, .3, "#0c0c0d") for i in range(20)))
    b = 2.06
    V = [Vol(os_, ((-1.96, 1.96, -1.96, 1.96), y0), ((-b, b, -b, b), 12), Region(16, H, 18, o), dims=(4, 4), dessus=Region(1, 1, 4, R(0, 0, 1, 1, som(c, .5))), faces=COTES | DESSUS, nom="chaussure")]
    hb = 1.55 if ch not in ("baskets", "ville") else min(1.35, H)
    d = matiere(None, 4, 2, cla(c, .06), c)
    av = Region(4, hb, 18, d + EL(1.6, .30, 1.0, .10, "#ffffff", .28) + (couture("M0,.12 H4", c)) + R(0, hb - hs + .05, 4, hs, sem) + R(0, hb - hs + .05, 4, .12, cla(sem, .35)))
    dd = Region(4, 1.4, 14, d + (P("M.3,1.4 C.6,.3 3.4,.3 3.7,1.4 Z", "#dcd8ce") if ch == "baskets" else "" if ch == "ville" else L("M.3,1.3 C.8,.4 3.2,.4 3.7,1.3", som(c, .5), .12) + L("M.5,1.3 C1,.6 3,.6 3.5,1.3", cla(c, .5), .06, 1, stroke_dasharray=".2 .2")))
    q = Vol(os_, ((-1.92, 1.92, -2.85, -1.9), 12 - hb), ((-2.0, 2.0, -3.15, -1.9), 12), None, avant=av, dessus=dd, faces=AVANT | DROITE | GAUCHE | DESSUS, nom="bout")
    q.t[DROITE] = q.t[GAUCHE] = (av, .3, .7)
    return V + [q]


# ------------------------------------------------------------------------------------------------ personnage
def personnage2(p):
    """p : visage (peau, iris, cheveux…), coupe, haut, c1, c2, bas, c3, chauss, c4."""
    return tete_complete(p, p.get("coupe")) + torse(p) + bras(p, "d") + bras(p, "g") + jambes(p)


P1 = {**H1, "coupe": "decoiffe", "haut": "carreaux", "c1": "rouge", "c2": "noir", "bas": "jean", "c3": "denim", "chauss": "bottines", "c4": "brun"}
P2 = {**F1, "coupe": "queue", "haut": "veste", "c1": "foret", "c2": "creme", "bas": "dechire", "c3": "marine", "chauss": "rangers", "c4": "noir"}
P3 = {**H2, "coupe": "degrade", "haut": "sweat", "c1": "moutarde", "c2": "blanc", "bas": "cargo", "c3": "olive", "chauss": "baskets", "c4": "marine"}
P4 = {**F2, "coupe": "carre", "haut": "pull", "c1": "bordeaux", "c2": "blanc", "bas": "pantalon", "c3": "kaki", "chauss": "bottines", "c4": "anthracite"}
MARCHE = {"right_arm": (.16, 0, .07), "left_arm": (-.16, 0, -.07), "right_leg": (-.13, 0, .01), "left_leg": (.13, 0, -.01)}
