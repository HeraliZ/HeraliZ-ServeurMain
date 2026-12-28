"""Visages de la version 2 : dessinés en formes vectorielles, 256 points de large. Repère : 0 à 128 sur la largeur et la hauteur du visage."""
from moteur2 import *

PEAU = {"porcelaine": "#f3d3bf", "claire": "#eabf9f", "doree": "#d9a47c", "ambre": "#b97a50", "brune": "#8a5638", "ebene": "#5f3a28"}


def tons(c):
    """Les tons d'une peau : ombre chaude, creux, lumière, rougeur."""
    q = rgb(c)
    return dict(c=hx(c), o1=hx(q * [.86, .74, .70]), o2=hx(q * [.70, .53, .50]), o3=hx(q * [.45, .28, .28]), l=hx(q + (255 - q) * [.42, .36, .26]), r=hx(q * [1.0, .66, .60]))


def oeil(s, cx, cy, t, iris, chev, a):
    """Un œil : blanc ombré sous la paupière, iris à trois tons, pupille, deux reflets, cils en une forme pleine."""
    f = a.get("femme")
    k = a.get("oeil", 1.0)
    if f:
        forme = "M-13.5,4 C-11,-7.5 3,-13.5 14.5,-4.5 C13,5.5 0,10.5 -13.5,4 Z"
        cils = "M-15,5.5 C-12,-9.5 3,-16 15,-6.8 C18,-6.2 20.5,-8 22,-11 C22.4,-6 19.5,-2 14.6,-2.6 C5,-11.4 -9,-6.5 -13,4.4 Z"
        pli = "M-11,-7 C-5,-16.5 7,-17.5 16.5,-11"
        ri, iy = 9.2, -2.0
    else:
        forme = "M-13,3.2 C-10,-6 3,-10 13.5,-3 C11,4.8 0,8 -13,3.2 Z"
        cils = "M-14.4,4.6 C-11,-8 3,-12.8 15.6,-3.8 C16.2,-2.6 15.4,-1.6 14,-1.8 C4,-8.6 -8,-5 -12.6,3.4 Z"
        pli = "M-11,-6.5 C-4,-13.5 7,-14 15.5,-8"
        ri, iy = 7.9, -1.6
    enc = mel(som(chev, .35), t["o3"], .35) if not f else mel("#1c1416", som(chev, .4), .35)
    i = rgb(iris)
    g1, u1 = grad([(0, "#c9bdb6"), (.38, "#f3ece4"), (1, "#fffaf3")])
    g2, u2 = grad([(0, hx(i * .42)), (.45, hx(i * .86)), (1, hx(i + (255 - i) * .42))])
    x = -1.0
    px = x if s > 0 else -x
    o = f'<g transform="translate({cx} {cy}) scale({k})">'
    o += f'<g transform="scale({s} 1)">' + flou_(EL(-1, -4, 17, 12, t["o1"], .55), 3.2)
    o += L(pli, t["o2"], 1.5, .75) + g1 + g2
    o += coupe(forme, R(-20, -20, 40, 40, u1) + f'<circle cx="{x}" cy="{iy}" r="{ri}" fill="{hx(i * .34)}"/><circle cx="{x}" cy="{iy}" r="{ri - 1.1}" fill="{u2}"/>'
               + flou_(EL(x, iy + ri * .52, ri * .58, ri * .30, hx(i + (255 - i) * .62), .85), .7)
               + f'<circle cx="{x}" cy="{iy}" r="{ri * .44}" fill="#120d10"/>' + EL(-13.4, 3.2, 3, 2.2, "#d98f80", .9) + flou_(P("M-16,-14 L18,-14 L18,-5 C6,-11 -8,-7 -15,3 Z", "#3a2830", .55), 1.3))
    o += L("M-12.4,4.2 C-6,8.4 6,8.6 13,-1" if not f else "M-12.6,4.8 C-6,10.4 7,10.2 14,-2", t["o2"], 1.3, .8)
    o += P(cils, enc) + "</g>"
    o += EL(px - 2.8, iy - 3.0, 2.5, 2.9, "#ffffff") + EL(px + 3.0, iy + 3.0, 1.3, 1.4, "#ffffff", .75) + "</g>"
    return o


def sourcil(s, cx, cy, c, a):
    f, st = a.get("femme"), a.get("sourcils", "droit")
    d = {"droit": "M-14,2.6 C-13.6,-1.8 -12,-3.6 -9,-4 C0,-6.2 9,-7 17.5,-2.2 C9,-1.9 1,-.2 -8,3 C-11,4 -13.4,4.2 -14,2.6 Z",
         "fin": "M-13,1.8 C-12.6,-.8 -11,-2.2 -8,-3.2 C1,-7.4 9,-8 17.5,-1.4 C9,-4.4 1,-3.6 -8,.8 C-10.6,2 -12.8,2.8 -13,1.8 Z",
         "epais": "M-15,3.6 C-15,-2.4 -13,-5 -9,-5.6 C0,-8 10,-8.4 18.5,-2.4 C10,-1.4 2,1 -8,4.4 C-11.4,5.6 -14.6,5.8 -15,3.6 Z",
         "arque": "M-13,3.4 C-12.6,.4 -10,-2.6 -6,-5 C2,-9.6 10,-8.6 17.5,-.8 C10,-4.8 3,-4.6 -5,-.2 C-8.6,1.8 -12,4.8 -13,3.4 Z"}[st]
    g, u = grad([(0, mel(c, "#000000", .10)), (1, cla(c, .10))], 0, 0, 1, 0)
    return f'<g transform="translate({cx} {cy}) scale({s} 1)">' + g + P(d, u) + coupe(d, "".join(L(f"M{x},4 l5,-10", som(c, .35), .7, .55) for x in range(-14, 18, 4))) + "</g>"


def visage(a):
    """Le devant de la tête (128 x 128) : un dictionnaire a = peau, iris, cheveux, femme, sourcils, bouche, barbe, marques."""
    t = tons(PEAU.get(a["peau"], a["peau"]))
    f = a.get("femme")
    ch = a["cheveux"]
    ey, ex = (64, 27) if not f else (65, 27)
    o = R(0, 0, 128, 128, t["c"])
    g, u = grad([(0, t["l"], .75), (1, t["l"], 0)], radial=(.5, .5, .5))
    o += g + EL(60, 30, 50, 30, u) + EL(28, 86, 22, 15, u, .75) + EL(98, 86, 20, 14, u, .55) + EL(63, 118, 17, 11, u, .7)
    o += flou_(P("M-6,54 L5,60 C6,86 14,106 34,122 L30,134 L-6,134 Z", t["o1"], .85) + P("M134,50 L122,58 C121,86 113,107 94,122 L98,134 L134,134 Z", t["o1"], 1), 5)
    o += flou_(P("M-6,-6 L134,-6 L134,12 C100,20 30,20 -6,12 Z", t["o1"], .8), 4)              # ombre des cheveux
    o += flou_(EL(24, 88, 13, 7.5, t["r"], .42 if f else .22) + EL(104, 88, 13, 7.5, t["r"], .42 if f else .22), 4)
    # nez : l'ombre qu'il porte, le reste est en volume
    o += flou_(P("M55,86 C60,95 74,95 82,87 L80,79 L54,79 Z", t["o2"], .55), 2.2)
    for s in (-1, 1):
        o += oeil(s, 64 + s * ex, ey, t, a["iris"], ch, a)
        o += sourcil(s, 64 + s * (ex + .5), ey - (21 if not f else 22), som(ch, .12) if rgb(ch).mean() < 170 else som(ch, .30), a)
    # bouche
    y = 104
    lev = a.get("levres") or mel(t["o1"], t["r"], .6)
    if f:
        haut = f"M46,{y} C52,{y - 3.6} 58,{y - 6.4} 61,{y - 5.6} C63,{y - 4.4} 65,{y - 4.4} 67,{y - 5.6} C70,{y - 6.4} 76,{y - 3.6} 82,{y} C74,{y + 1.6} 54,{y + 1.6} 46,{y} Z"
        bas = f"M47,{y + .2} C55,{y + 1.8} 73,{y + 1.8} 81,{y + .2} C76,{y + 9} 52,{y + 9} 47,{y + .2} Z"
        g, u = grad([(0, cla(lev, .16)), (1, som(lev, .10))])
        o += flou_(EL(64, y + 10, 13, 2.6, t["o2"], .5), 1.6) + g + P(haut, som(lev, .20)) + P(bas, u) + EL(60, y + 3.6, 6, 1.5, "#ffffff", .34)
        o += L(f"M45,{y - .4} C54,{y + 1.8} 74,{y + 1.8} 83,{y - .8}", som(lev, .62), 1.7)
    else:
        d = {"sourire": 2.6, "neutre": .6, "dur": -1.6}[a.get("bouche", "neutre")]
        o += flou_(EL(64, y + 9.5, 14, 2.8, t["o2"], .55), 1.8) + P(f"M50,{y} C56,{y - 3.4} 72,{y - 3.4} 78,{y} C70,{y + 1} 58,{y + 1} 50,{y} Z", mel(t["o1"], t["r"], .4), .85)
        o += P(f"M51,{y + .5} C58,{y + 2} 70,{y + 2} 77,{y + .5} C73,{y + 7.4} 55,{y + 7.4} 51,{y + .5} Z", lev, .9) + EL(62, y + 3.6, 6, 1.2, "#ffffff", .20)
        o += L(f"M46,{y - d} C54,{y + 1.6} 74,{y + 1.6} 82,{y - d}", t["o3"], 2.1)
    if a.get("barbe") == "courte":                                                       # barbe de trois jours : une ombre nette et douce, sans grain
        m = "M-4,70 C4,72 8,82 13,88 C24,94 36,90 46,88 C56,85.5 72,85.5 82,88 C92,90 104,94 115,88 C120,82 124,72 132,70 L132,132 L-4,132 Z"
        trou = f"M45,{y - 1} C52,{y - 6} 76,{y - 6} 83,{y - 1} C80,{y + 9} 48,{y + 9} 45,{y - 1} Z"
        i = uid("m")
        o += f'<mask id="{i}">' + flou_(P(m, "#fff"), 2.2) + flou_(P(trou, "#000"), 1.2) + f'</mask><g mask="url(#{i})">' + R(0, 60, 128, 70, mel(som(ch, .1), t["o2"], .35), .55) + "</g>"
    if "taches" in a.get("marques", ()):
        rg = np.random.default_rng(4)
        for _ in range(26):
            s = rg.choice([-1, 1])
            o += EL(64 + s * rg.uniform(10, 46), 80 + rg.normal(0, 5.5), rg.uniform(.9, 1.6), rg.uniform(.8, 1.3), t["o2"], .55)
    if "cicatrice" in a.get("marques", ()):
        o += L("M96,34 L88,54", t["o2"], 3.2, .8) + L("M96.6,34 L88.6,54", t["l"], 1.3) + L("M85,74 L82.5,82", t["o2"], 2.6, .8) + L("M85.6,74 L83.1,82", t["l"], 1.1)
    if "joue" in a.get("marques", ()):
        o += L("M18,78 L33,98", t["o2"], 3.0, .8) + L("M19,78 L34,98", t["l"], 1.2)
    return f'<g transform="scale(.0625)">{o}</g>'


def tete(a, crane=None):
    """Le cube de la tête : visage en 256 points, côtés et dos plus sobres ; nez et oreilles en volume. crane : dessin des cheveux ras (tour, devant, dessus)."""
    c = PEAU.get(a["peau"], a["peau"])
    t = tons(c)
    V = []
    g, u = grad([(0, t["c"]), (.72, t["c"]), (1, t["o1"])])
    crane = crane or {}
    cote = g + R(0, 0, 32, 8, u) + flou_(R(0, 7.3, 32, 1.4, t["o2"], .55), .5) + flou_(EL(6.6, 6.6, 1.6, 1.8, t["o1"], .7) + EL(17.4, 6.6, 1.6, 1.8, t["o1"], .7), .5)
    cote += crane.get("tour", "")
    V.append(Vol("head", ((-4, 4, -4, 4), -8), ((-4, 4, -4, 4), 0), Region(32, 8, 16, cote), dessus=Region(8, 8, 12, R(0, 0, 8, 8, c) + crane.get("dessus", "")),
                 dessous=Region(8, 8, 8, R(0, 0, 8, 8, t["o2"])), avant=Region(8, 8, 32, visage(a) + crane.get("devant", "")), nom="tête"))
    # nez : un petit volume, arête claire, un côté dans l'ombre, narines dessous
    f = a.get("femme")
    lb, h, d = (1.55, 2.0, .62) if f else (1.85, 2.3, .78)
    y0 = -4.55
    g1, u1 = grad([(0, t["c"]), (.5, cla(t["c"], .16)), (.82, t["l"]), (1, mel(t["c"], t["r"], .35))])
    g2, u2 = grad([(0, t["c"], 0), (.35, t["o1"], .5), (1, t["o1"], 1)])
    dev = g1 + R(0, 0, 1, 1, u1) + flou_(EL(.44, .74, .16, .12, "#ffffff", .5), .05)
    cot = lambda k: R(0, 0, 1, 1, t["c"]) + g2 + R(0, 0, 1, 1, u2, k) + P("M.18,.93 C.30,.72 .66,.72 .80,.95 Z", t["o2"], .45 * k)
    sous = R(0, 0, 1, 1, t["o1"]) + EL(.26, .46, .15, .21, t["o3"]) + EL(.74, .46, .15, .21, t["o3"])
    p = Vol("head", ((-.36, .36, -4.10, -3.9), y0), ((-lb / 2 + .28, lb / 2 - .28, -4 - d, -3.9), y0 + h), None, avant=Region(1, 1, 48, dev), dessous=Region(1, 1, 32, sous),
            faces=AVANT | DESSOUS | DROITE | GAUCHE, nom="nez", coins={"hda": (-.12, 0, 0), "hga": (.12, 0, 0), "bda": (-.28, 0, 0), "bga": (.28, 0, 0), "bdg": (0, -.12, 0), "bgg": (0, -.12, 0)})
    p.t[DROITE] = (Region(1, 1, 32, cot(.7)), 1, 0)
    p.t[GAUCHE] = (Region(1, 1, 32, cot(1.1)), 0, 1)
    V.append(p)
    ore = R(0, 0, 1, 1, t["c"]) + P("M0,0 H1 V1 H0 Z", t["r"], .25) + P("M.24,.16 C.60,.06 .84,.20 .78,.44 C.72,.62 .60,.66 .50,.84 C.42,.92 .30,.86 .32,.70 C.30,.50 .20,.34 .24,.16 Z", t["o2"], .85) + L("M.34,.26 C.56,.18 .70,.28 .64,.46", t["o3"], .06, .8)
    bo = Region(1, 1, 12, R(0, 0, 1, 1, t["o1"]))
    ro = Region(1, 1, 28, ore)
    for s in (-1, 1):
        x0, x1 = (-4.42, -3.95) if s < 0 else (3.95, 4.42)
        q = Vol("head", ((x0, x1, -.75, .75), -5.0), ((x0, x1, -.55, .35), -3.0), None, faces=(DROITE if s < 0 else GAUCHE) | AVANT | ARRIERE | DESSUS, nom="oreille", dessus=bo, avant=bo)
        q.t[ARRIERE] = (bo, 0, 1)
        q.t[DROITE if s < 0 else GAUCHE] = (ro, 1, 0) if s < 0 else (ro, 0, 1)
        V.append(q)
    return V


H1 = dict(peau="claire", iris="#4a7fa8", cheveux="#5b3a26", sourcils="epais", bouche="neutre", barbe="courte")
H2 = dict(peau="brune", iris="#6b4020", cheveux="#1f1716", sourcils="epais", bouche="sourire")
F1 = dict(peau="porcelaine", iris="#4f9a6b", cheveux="#b4532a", sourcils="arque", femme=True, levres="#c9605c", marques=("taches",))
F2 = dict(peau="doree", iris="#7a4a22", cheveux="#2a1c1c", sourcils="fin", femme=True, levres="#a8434e")
