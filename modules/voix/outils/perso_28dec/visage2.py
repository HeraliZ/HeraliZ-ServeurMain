"""Visages de la version 2 : formes vectorielles nettes, en aplats (style de jeu dessiné, pas réaliste). Repère : 0 à 128 sur la largeur et la hauteur du visage.

a = peau, iris, cheveux, femme, oeil (forme), sourcils, nez, bouche, barbe, marques.
"""
from moteur2 import *

PEAU = {"porcelaine": "#f6d6c1", "claire": "#ecc09c", "doree": "#dca878", "ambre": "#bb7d52", "brune": "#8f5b3b", "ebene": "#673f2c"}


def tons(c):
    """Les tons d'une peau : ombre chaude, creux, trait, lumière, rougeur."""
    q = rgb(c)
    return dict(c=hx(c), o1=hx(q * [.87, .75, .71]), o2=hx(q * [.70, .53, .50]), o3=hx(q * [.42, .26, .27]), l=hx(q + (255 - q) * [.36, .30, .24]), r=hx(q * [1.0, .68, .62]))


YEUX = {  # (forme du blanc, trait de la paupière, pli, rayon de l'iris, hauteur de l'iris)
    "homme": ("M-13,3 C-10,-6 2,-10 13.5,-2.6 C10.5,5.4 -1,8 -13,3 Z", "M-14.6,4.4 C-11.4,-8.4 2.4,-13 15.6,-3.4 C15.8,-2 15,-1.2 13.6,-1.6 C3.4,-9 -8.4,-5 -12.6,3.4 Z", "M-11,-7.4 C-4,-14.4 6,-14.6 15,-8.4", 7.7, -1.6),
    "femme": ("M-12.6,4 C-10.4,-7.6 3,-12.6 13.8,-3.6 C11.6,6.6 0,10 -12.6,4 Z", "M-14,5.4 C-11.6,-9.8 3.4,-15.4 14.8,-6 C16.6,-5.6 18,-6.4 19.2,-8.2 C19,-4.6 17,-2 14,-2.2 C5,-10.6 -8.4,-6.6 -12.2,4.4 Z", "M-10,-8.6 C-4,-16.4 7,-17 15.6,-11", 8.2, -1.8),
    "plisse": ("M-13,2.6 C-9,-4.4 3,-7.4 13.4,-2.4 C10,4 -1,5.8 -13,2.6 Z", "M-14.6,3.6 C-11,-7.6 3,-10.8 15.6,-3.4 C15.8,-2 15,-1.2 13.4,-1.6 C3.4,-6.8 -8.4,-3.8 -12.6,2.8 Z", "M-12,-5 C-4,-11.4 6,-11.6 15.6,-6", 7.2, -1.4)}


def oeil(s, cx, cy, t, iris, chev, a):
    """Un œil : blanc à deux tons, iris à trois tons, pupille, deux reflets, paupière en une forme pleine. Les deux yeux regardent droit devant."""
    f, k = a.get("femme"), a.get("taille_oeil", 1.0)
    forme, cils, pli, ri, iy = YEUX[a.get("oeil") or ("femme" if f else "homme")]
    enc = mel(som(chev, .55), "#1b1214", .55)
    i = rgb(iris)
    g2, u2 = grad([(0, hx(i * .50)), (.5, hx(i * .95)), (1, hx(i + (255 - i) * .40))])
    x = -.6
    px = x * s
    o = f'<g transform="translate({cx} {cy}) scale({k})"><g transform="scale({s} 1)">'
    o += P("M-16,3 C-14,-12 4,-19 18,-8 C15,4 4,11 -4,10 C-11,9 -15,7 -16,3 Z", t["o1"], .55)                    # creux de l'œil, en aplat
    o += L(pli, t["o2"], 1.7, .9) + g2
    o += coupe(forme, R(-20, -20, 40, 40, "#fbf5ee") + f'<circle cx="{x}" cy="{iy}" r="{ri}" fill="{hx(i * .30)}"/><circle cx="{x}" cy="{iy}" r="{ri - 1.25}" fill="{u2}"/>'
               + P(f"M{x - ri * .62},{iy + ri * .30} A{ri * .72},{ri * .72} 0 0 0 {x + ri * .62},{iy + ri * .30} A{ri * .9},{ri * .9} 0 0 1 {x - ri * .62},{iy + ri * .30} Z", hx(i + (255 - i) * .60), .9)
               + f'<circle cx="{x}" cy="{iy}" r="{ri * .43}" fill="#120d10"/>' + EL(-12.6, 3, 2.6, 2, t["r"]) + P("M-18,-16 L20,-16 L20,-3 C6,-9.6 -6,-6.4 -15,5 Z" if f else "M-18,-16 L20,-16 L20,-1.4 C6,-7.4 -6,-4 -15,5 Z", "#4a3440", .40))
    o += L("M-9,6.6 C-3,9 6,8 11.5,2.4" if not f else "M-9,7.6 C-3,10.8 6,9.6 12,2.8", t["o2"], 1.3, .8)
    o += P(cils, enc) + "</g>"
    return o + EL(px - 2.6, iy - 2.9, 2.3, 2.6, "#ffffff") + EL(px + 2.8, iy + 2.8, 1.15, 1.2, "#ffffff", .8) + "</g>"


SOURCILS = {"droit": "M-14,2.4 C-13.8,-1.6 -12.4,-3.4 -9,-3.9 C0,-5.4 9,-5.6 17.5,-1.6 C9,-1.2 1,.4 -8,3.2 C-11,4 -13.6,4.4 -14,2.4 Z",
            "fin": "M-13,1.4 C-12.8,-.8 -11,-2 -8,-2.9 C1,-6 9,-6.4 17,-.8 C9,-3.2 1,-2.4 -8,.9 C-10.6,1.8 -12.8,2.6 -13,1.4 Z",
            "epais": "M-15,3.4 C-15.2,-2.4 -13.4,-4.8 -9,-5.4 C0,-7.4 10,-7.4 18.5,-1.6 C10,-.6 2,1.6 -8,4.4 C-11.4,5.4 -14.8,5.6 -15,3.4 Z",
            "arque": "M-13,2.8 C-12.8,.2 -10,-2 -6,-4 C2,-8 10,-7.4 17,-.2 C10,-3.8 3,-3.8 -5,.2 C-8.6,1.8 -12.4,4.2 -13,2.8 Z",
            "fronce": "M-15,5.6 C-15.4,0 -13,-2.4 -9,-3.6 C0,-7.4 10,-8.6 18.5,-4.4 C10,-2.8 2,0 -8,5.4 C-11.4,7 -14.4,8 -15,5.6 Z"}


def sourcil(s, cx, cy, c, a):
    d = SOURCILS[a.get("sourcils", "droit")]
    return f'<g transform="translate({cx} {cy}) scale({s} 1)">' + P(d, c) + coupe(d, P("M-20,1 C-6,2 6,-1 20,-3 L20,8 L-20,8 Z", som(c, .30), .8) + L("M-12,-1.6 C-4,-4 5,-4.6 13,-3.2", cla(c, .22), .8, .7)) + "</g>"


def visage(a):
    """Le devant de la tête (128 x 128)."""
    t = tons(PEAU.get(a["peau"], a["peau"]))
    f, ch = a.get("femme"), a["cheveux"]
    ey, ex = 66, 26.5
    o = R(0, 0, 128, 128, t["c"])
    # grands plans du visage, en aplats au bord à peine fondu : ombre des joues, menton éclairé
    o += flou_(P("M-6,60 L4,64 C7,88 14,108 32,124 L30,134 L-6,134 Z", t["o1"], .75) + P("M134,52 L123,60 C121,88 113,108 96,124 L98,134 L134,134 Z", t["o1"], .95), .9)
    o += flou_(P("M20,80 C28,76 40,80 44,86 C38,96 26,96 20,80 Z", t["l"], .55) + P("M108,80 C100,76 88,80 84,86 C90,96 102,96 108,80 Z", t["l"], .38) + EL(64, 119, 14, 6, t["l"], .5), 1.6)
    o += flou_(EL(24, 91, 11, 5.5, t["r"], .34 if f else .24) + EL(104, 91, 11, 5.5, t["r"], .34 if f else .24), 2.6)
    o += flou_(P("M-6,-6 L134,-6 L134,13 C100,19 30,19 -6,13 Z", t["o1"], .8), .9)                 # ombre portée des cheveux
    # ombres du nez : arête, pointe, narines (le petit volume vient par-dessus)
    o += flou_(P("M75,62 C74,72 76,80 80,86 C76,94 58,95 50,89 L54,84 L72,84 Z", t["o1"], 1), .7)
    cs = a.get("c_sourcils") or (som(ch, .12) if rgb(ch).mean() < 170 else som(ch, .42))
    for s in (-1, 1):
        o += oeil(s, 64 + s * ex, ey, t, a["iris"], ch, a) + sourcil(s, 64 + s * (ex + .5), ey - (20.5 if not f else 21.5), cs, a)
    # bouche
    y = 105
    b = a.get("bouche", "neutre")
    d = {"sourire": 3.0, "neutre": .5, "dur": -1.8}[b]
    lev = a.get("levres") or mel(t["o1"], t["r"], .7)
    w = 17 if f else 18
    x0, x1 = 64 - w, 64 + w
    if f:
        o += P(f"M{x0},{y - d} C54,{y - 3.4} 59,{y - 5.4} 61.4,{y - 4.8} C63,{y - 3.8} 65,{y - 3.8} 66.6,{y - 4.8} C69,{y - 5.4} 74,{y - 3.4} {x1},{y - d} C74,{y + 2} 54,{y + 2} {x0},{y - d} Z", som(lev, .16))
        o += P(f"M{x0 + 2},{y - d + .8} C55,{y + 2} 73,{y + 2} {x1 - 2},{y - d + .8} C76,{y + 8.4} 52,{y + 8.4} {x0 + 2},{y - d + .8} Z", lev) + P(f"M57,{y + 4} C60,{y + 5.6} 65,{y + 5.6} 68,{y + 4} C65,{y + 3.2} 60,{y + 3.2} 57,{y + 4} Z", cla(lev, .5), .85)
    else:
        o += P(f"M{x0 + 3},{y - d + .4} C56,{y - 3} 72,{y - 3} {x1 - 3},{y - d + .4} C74,{y + 2} 54,{y + 2} {x0 + 3},{y - d + .4} Z", mel(t["o1"], lev, .4))
        o += P(f"M{x0 + 5},{y + .6} C57,{y + 2} 71,{y + 2} {x1 - 5},{y + .6} C74,{y + 6.6} 54,{y + 6.6} {x0 + 5},{y + .6} Z", lev, .95)
    o += L(f"M{x0 - .4},{y - d} C54,{y + 1.6 + (1 if b == 'sourire' else 0)} 74,{y + 1.6 + (1 if b == 'sourire' else 0)} {x1 + .4},{y - d}", mel(t["o3"], som(lev, .6), .5), 2.0)
    o += P(f"M54,{y + 10} C60,{y + 12.4} 68,{y + 12.4} 74,{y + 10} C68,{y + 11} 60,{y + 11} 54,{y + 10} Z", t["o2"], .7)
    barbe = a.get("barbe")
    if barbe in ("courte", "bouc", "moustache"):                                                 # barbe rase : un aplat au contour net et dessiné
        m = {"courte": "M-4,66 L5,68 C7,82 10,90 18,95 C28,99 38,97 46,95.5 C52,92 58,91.4 64,93 C70,91.4 76,92 82,95.5 C90,97 100,99 110,95 C118,90 121,82 123,68 L132,66 L132,134 L-4,134 Z",
             "bouc": "M44,97 C52,92 58,91.4 64,93 C70,91.4 76,92 84,97 C88,106 87,118 80,124 L48,124 C41,118 40,106 44,97 Z",
             "moustache": "M42,101 C48,93 58,91 64,93.4 C70,91 80,93 86,101 C80,100.4 72,101 64,100.4 C56,101 48,100.4 42,101 Z"}[barbe]
        trou = f"M{x0 - 1.4},{y - .6} C54,{y - 5} 74,{y - 5} {x1 + 1.4},{y - .6} C78,{y + 8.6} 50,{y + 8.6} {x0 - 1.4},{y - .6} Z"
        i = uid("m")
        cb = mel(som(ch, .06), t["o2"], .42)
        rg = np.random.default_rng(5)
        poils = "".join(L(f"M{x:.1f},{q:.1f} l{(x - 64) * .03:.2f},{3.4:.1f}", som(ch, .30), .75, .45) for x, q in zip(rg.uniform(0, 128, 420), rg.uniform(68, 126, 420)))
        o += f'<mask id="{i}"><path d="{m}" fill="#fff"/>' + ("" if barbe == "moustache" else f'<path d="{trou}" fill="#000"/>' + (P("M58,113 C61,118 67,118 70,113 C67,114.5 61,114.5 58,113 Z", "#000", .8))) + f'</mask><g mask="url(#{i})" opacity=".80">' + R(-4, 60, 136, 74, cb) + poils + "</g>"
    mq = a.get("marques", ())
    if "taches" in mq:
        for x, q, r in ((38, 83, 1.1), (43, 88, .9), (33, 88, 1.2), (28, 84, .9), (24, 89, 1.0), (48, 83, .9), (36, 93, .8), (90, 83, 1.1), (85, 88, .9), (95, 88, 1.2), (100, 84, .9), (104, 89, 1.0), (80, 83, .9), (92, 93, .8)):
            o += EL(x, q, r * 1.15, r, t["o2"], .75)
    if "cicatrice" in mq:
        o += L("M97,34 L87,56", t["o2"], 3.6) + L("M97.4,34.6 L87.6,55.4", t["l"], 1.5) + L("M84,76 L81,86", t["o2"], 3.0) + L("M84.3,76.6 L81.4,85.4", t["l"], 1.2)
    if "joue" in mq:
        o += L("M15,80 L31,99", t["o2"], 3.2) + L("M15.6,80.6 L30.6,98.4", t["l"], 1.3)
    if "grain" in mq:
        o += EL(88, 98, 1.5, 1.5, t["o3"])
    return f'<g transform="scale(.0625)">{o}</g>'


def tete(a, crane=None, net=48):
    """Le cube de la tête : visage à net points par unité, côtés et dos plus sobres ; nez et oreilles en volume. crane : dessin des cheveux ras (tour, devant, dessus)."""
    c = PEAU.get(a["peau"], a["peau"])
    t = tons(c)
    V, crane, f = [], crane or {}, a.get("femme")
    cote = R(0, 0, 32, 8, c) + flou_(P("M0,6.7 C3,7.2 6,6.6 8,5.6 L8,8.2 L0,8.2 Z M16,5.6 C18,6.6 21,7.2 24,6.7 L24,8.2 L16,8.2 Z M24,7 L32,7 L32,8.2 L24,8.2 Z", t["o1"], .9), .06)
    if a.get("barbe") == "courte":
        cb = mel(mel(som(a["cheveux"], .06), t["o2"], .42), c, .20)
        cote += P("M8.1,4.1 L7,3.9 L5.6,3.6 L5.2,2.4 L4.4,2.4 C4.4,5 4.8,6.4 6.2,8.2 L8.1,8.2 Z M15.9,4.1 L17,3.9 L18.4,3.6 L18.8,2.4 L19.6,2.4 C19.6,5 19.2,6.4 17.8,8.2 L15.9,8.2 Z", cb)
    cote += crane.get("tour", "")
    V.append(Vol("head", ((-4, 4, -4, 4), -8), ((-4, 4, -4, 4), 0), Region(32, 8, 18, cote), dessus=Region(8, 8, 14, R(0, 0, 8, 8, c) + crane.get("dessus", "")),
                 dessous=Region(1, 1, 8, R(0, 0, 1, 1, t["o2"])), avant=Region(8, 8, net, visage(a) + crane.get("devant", "")), nom="tête"))
    # nez : petit volume qui sort du front en douceur
    larg, sail = {"petit": (1.25, .50), "moyen": (1.5, .62), "large": (1.95, .62), "pointu": (1.4, .80)}[a.get("nez") or ("petit" if f else "moyen")]
    h, y0 = (1.75, -4.25) if f else (2.0, -4.35)
    dev = R(0, 0, 1, 1, t["c"]) + P("M.40,0 L.62,0 L.70,.62 C.70,.80 .34,.80 .34,.62 Z", t["l"], .75) + P("M0,.80 C.2,.98 .8,.98 1,.80 V1 H0 Z", t["o1"], .8) + EL(.46, .72, .10, .07, "#ffffff", .55)
    cot = lambda k: R(0, 0, 1, 1, mel(t["c"], t["o1"], k)) + P("M.20,.96 C.24,.70 .62,.66 .80,1 Z", t["o2"], .75)
    sous = R(0, 0, 1, 1, t["o1"]) + EL(.26, .5, .15, .22, t["o3"]) + EL(.74, .5, .15, .22, t["o3"])
    p = Vol("head", ((-.30, .30, -4.03, -3.9), y0), ((-larg / 2 + .22, larg / 2 - .22, -4 - sail, -3.9), y0 + h), None, avant=Region(1, 1, 48, dev), dessous=Region(1, 1, 24, sous),
            faces=AVANT | DESSOUS | DROITE | GAUCHE, nom="nez", coins={"hda": (-.12, 0, 0), "hga": (.12, 0, 0), "bda": (-.24, .06, 0), "bga": (.24, .06, 0), "bdg": (0, -.10, 0), "bgg": (0, -.10, 0)})
    p.t[DROITE] = (Region(1, 1, 24, cot(.25)), 1, 0)
    p.t[GAUCHE] = (Region(1, 1, 24, cot(.9)), 0, 1)
    V.append(p)
    ore = R(0, 0, 1, 1, t["c"]) + P("M.20,.14 C.60,.02 .88,.20 .82,.46 C.76,.64 .62,.68 .52,.88 C.42,.96 .28,.88 .30,.70 C.28,.50 .16,.34 .20,.14 Z", t["o1"]) + L("M.32,.28 C.56,.18 .72,.30 .64,.48 C.58,.56 .50,.58 .46,.70", t["o3"], .07, .9)
    bo, ro = Region(1, 1, 8, R(0, 0, 1, 1, t["o1"])), Region(1, 1, 28, ore)
    if not a.get("oreilles", True):
        return V
    for s in (-1, 1):
        x0, x1 = (-4.38, -3.95) if s < 0 else (3.95, 4.38)
        q = Vol("head", ((x0, x1, -.75, .75), -5.0), ((x0, x1, -.55, .35), -3.1), None, faces=(DROITE if s < 0 else GAUCHE) | AVANT | ARRIERE, nom="oreille", avant=bo)
        q.t[ARRIERE] = (bo, 0, 1)
        q.t[DROITE if s < 0 else GAUCHE] = (ro, 1, 0) if s < 0 else (ro, 0, 1)
        V.append(q)
    return V


H1 = dict(peau="claire", iris="#4a86b8", cheveux="#6b4226", sourcils="epais", bouche="neutre", barbe="courte")
H2 = dict(peau="ebene", iris="#7a4a26", cheveux="#1f1819", sourcils="epais", bouche="sourire", nez="large", barbe="bouc")
F1 = dict(peau="porcelaine", iris="#4f9a6b", cheveux="#b9542a", sourcils="arque", femme=True, levres="#cb6a62", marques=("taches",), bouche="sourire")
F2 = dict(peau="doree", iris="#7a4a22", cheveux="#2a2026", sourcils="fin", femme=True, levres="#b8565a")
