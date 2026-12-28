"""Varga, Mila et le Guide avec le personnage de la version 2 : mêmes accessoires et mêmes gestes que la première planche, et la scène de dialogue avec sa bulle."""
from corps2 import *

CUIR, LAITON, BORD = "#74492b", "#d8b25c", "#8c2736"


def bloc(os_, x, y, z, w, h, d, c, av=None, dess=None, cot=None, f=TOUT, n=14, piv=(0, 0, 0), r=(0, 0, 0), nom="", ar=None, haut=None):
    """Boîte x, y, z, w, h, d ; av, dess, cot, ar : dessins (repère : la face, en unités) posés sur un fond de matière. haut : resserrement du haut."""
    fd = lambda a, b: matiere(None, a, b, c, c) + L(f"M0,0 H{a} V{b} H0 Z", som(c, .5), .10, .8)
    e = haut or 0
    v = Vol(os_, ((x + e, x + w - e, z + e, z + d - e), y), ((x, x + w, z, z + d), y + h), None, faces=f, piv=piv, r=r, nom=nom)
    A, C, D_ = Region(w, h, n, fd(w, h) + (av or "")), Region(d, h, n, fd(d, h) + (cot or "")), Region(w, d, n, fd(w, d) + (dess or ""))
    B = Region(w, h, n, fd(w, h) + ar) if ar is not None else A
    v.t = {AVANT: (A, 0, 1), ARRIERE: (B, 0, 1), DROITE: (C, 0, 1), GAUCHE: (C, 1, 0), DESSUS: (D_, 0, 1), DESSOUS: (Region(1, 1, 4, R(0, 0, 1, 1, som(c, .5))), 0, 1)}
    return v


def sangle(y0, y1, c=CUIR, w=1.3):
    return R(0, 0, w, y1 - y0, c) + couture(f"M.2,0 V{y1 - y0} M{w - .2},0 V{y1 - y0}", c, cla(c, .45))


# ------------------------------------------------------------------------------------------------ Varga
def varga():
    p = dict(peau="claire", iris="#5f8fb8", cheveux="#93979c", sourcils="epais", bouche="dur", barbe="pleine", nez="pointu", marques=("cicatrice",), oeil="plisse", c_sourcils="#6d7176",
             haut="camo", c1="olive", c2="#39452f", bas="camo", c3="olive", c3b="#39452f", chauss="rangers", c4="noir")
    t = tch(p["cheveux"])
    V = tete(p, crane(t, p, bas=5.0)) + [coque(t, lambda x: (3.4, .9, 3.4, 4.0)[zone(x)[0]], 4.4, seed=71, w=.85)] + barbe_pleine(t, .75)[:1] + barbe_pleine(t, .75)[1:3]
    # béret penché, bandeau de cuir, insigne
    kb = dict(piv=(0, -8.6, 0), r=(-.04, 0, .10))
    tour = Region(38, 2, 14, matiere(None, 38, 2, BORD, BORD) + pli(((2, 1.7), (6, .8), (11, .6)), .3, BORD) + pli(((22, 1.6), (17, .7), (13, .8)), .25, BORD) + pli(((24, 1.6), (28, .8), (34, 1.0)), .3, BORD))
    ds = Region(10, 10, 12, matiere(None, 10, 10, BORD, BORD) + pli(((1, 8), (4, 6), (8, 7)), .5, BORD) + pli(((9, 2), (6, 3), (3, 2)), .4, BORD) + EL(5, 5, .35, .35, som(BORD, .4)))
    V += [Vol("head", ((-4.55, 4.55, -4.6, 4.55), -9.0), ((-4.5, 4.5, -4.5, 4.5), -8.0), Region(36, 1, 12, R(0, 0, 36, 1, "#26262a") + couture("M0,.25 H36 M0,.8 H36", "#26262a", "#6a6a70")), dims=(9, 9), faces=COTES, nom="béret", **kb),
          Vol("head", ((-4.2, 5.2, -4.6, 4.6), -10.4), ((-4.7, 5.7, -5.0, 4.9), -9.0), tour, dims=(9.5, 9.5), dessus=ds, dessous=Region(1, 1, 4, R(0, 0, 1, 1, som(BORD, .5))), nom="béret", **kb)]
    ins = Region(1.7, 1.7, 40, P("M.1,.1 H1.6 V1.0 C1.6,1.4 1.1,1.6 .85,1.7 C.6,1.6 .1,1.4 .1,1.0 Z", LAITON) + L("M.1,.1 H1.6 V1.0 C1.6,1.4 1.1,1.6 .85,1.7 C.6,1.6 .1,1.4 .1,1.0 Z", som(LAITON, .5), .12)
                 + P("M.85,.32 L.98,.68 L1.36,.70 L1.06,.93 L1.17,1.30 L.85,1.08 L.53,1.30 L.64,.93 L.34,.70 L.72,.68 Z", "#7c1f2c"))
    V.append(Vol("head", ((.6, 2.3, -5.15, -4.9), -10.3), ((.6, 2.3, -5.2, -4.9), -8.6), None, avant=ins, faces=AVANT, nom="insigne", **kb))
    V += torse(p) + bras(p, "d") + bras(p, "g") + jambes(p)
    # gilet à poches, bretelles
    g = "#5a5b38"
    poches = "".join(R(x, 1.0, 2.5, 3.6, cla(g, .08), 1, .15) + L(f"M{x},1.0 V4.6 H{x + 2.5} V1.0", som(g, .5), .12) + R(x - .08, .8, 2.66, 1.2, cla(g, .20), 1, .12) + L(f"M{x - .08},2.0 H{x + 2.58}", som(g, .55), .14) + bouton(x + 1.25, 1.62, LAITON, .22) for x in (.3, 3.05, 5.8))
    V.append(bloc("body", -4.3, 5.0, -3.1, 8.6, 5.0, .9, g, poches + couture("M0,.4 H8.6", g, cla(g, .5)), f=AVANT | DROITE | GAUCHE | DESSUS | DESSOUS, nom="gilet"))
    for x in (-3.4, 2.0):
        V.append(bloc("body", x, -.15, -2.45, 1.4, 5.3, 4.95, g, couture("M.2,0 V5.3 M1.2,0 V5.3", g, cla(g, .5)) + (R(.1, 3.0, 1.2, .9, "#2c2d2a", 1, .1) + R(.35, 3.2, .7, .5, g)), f=AVANT | DESSUS, nom="bretelle"))
    # capote jetée dans le dos, col
    v = "#3f4a30"
    dos = pli(((2.4, .3), (2.0, 8), (2.6, 16)), .5, v, .6) + pli(((5.2, .3), (4.8, 8), (5.0, 16.5)), .45, v, .6) + pli(((7.6, .3), (7.6, 8), (7.0, 16)), .5, v, .6) + couture("M0,16.4 H9.6 M.4,0 V17 M9.2,0 V17", v, cla(v, .45))
    V.append(bloc("body", -4.8, .2, 2.45, 9.6, 17, .7, v, dos, ar=dos, haut=.12, piv=(0, 0, 2.4), r=(.09, 0, 0), nom="capote"))
    V.append(bloc("body", -4.4, -.8, 1.7, 8.8, 1.6, 1.4, "#4b3a2c", couture("M0,1.3 H8.8", "#4b3a2c", "#a08a6c"), f=COTES | DESSUS, nom="col"))
    for s, o in ((-1, "right_arm"), (1, "left_arm")):
        gal = "".join(P(f"M.5,{y} L1.6,{y + .55} L2.7,{y} V{y + .42} L1.6,{y + .97} L.5,{y + .42} Z", LAITON) for y in (.7, 1.7, 2.7))
        V.append(bloc(o, s * 1.0 - 1.6, -2.45, -2.2, 3.2, .45, 4.4, BORD, dess=gal, f=COTES | DESSUS, nom="épaulette"))
    return V


def talkie():
    c = "#34373b"
    face_ = R(.15, .15, 1.0, .75, "#8fd0a4", 1, .08) + "".join(L(f"M.25,{1.3 + i * .28} H1.05", "#141517", .13) for i in range(4)) + EL(.65, .5, .3, .06, "#2f5c42")
    k = dict(piv=(-1, 9.6, -1.2), r=(1.5, 0, 0))
    return [bloc("right_arm", -1.7, 8.0, -2.4, 1.3, 2.7, .95, c, face_, ar=face_, n=26, nom="radio", **k), bloc("right_arm", -1.6, 6.7, -2.2, .3, 1.3, .3, "#1d1f22", f=COTES | DESSUS, nom="antenne", **k)]


def carte():
    d = R(0, 0, 6.4, 5, "#e6d6a8") + P("M.3,.4 C1.6,.2 2.8,.6 3.0,1.6 C3.6,2.6 2.4,3.2 1.4,3.0 C.4,2.8 .1,1.4 .3,.4 Z", "#9db36a") + P("M3.4,1.8 C4.6,1.4 6,2 6,3.2 C5.4,4.2 4,4.2 3.4,3.6 Z", "#b2c07c")
    d += L("M0,4.4 C1.4,3.8 2.4,4.6 3.2,3.9 C4.2,3.2 3.0,1.6 4.4,.9 C5,.6 5.8,.8 6.4,.4", "#5d97b8", .32) + L("M.8,2.4 C2,2.0 3,2.8 5.2,2.6", "#b8432f", .13, 1, stroke_dasharray=".3 .22") + L("M5.0,2.3 L5.5,2.8 M5.5,2.3 L5.0,2.8", "#b8232a", .16) + L("M2.13,0 V5 M4.26,0 V5 M0,2.5 H6.4", "#b7a272", .06)
    return [bloc("left_arm", -4.3, 9.7, -4.7, 6.4, .12, 5, "#e6d6a8", dess=d, n=30, piv=(1, 10, -1), r=(1.10, 0, 0), nom="carte")]


# ------------------------------------------------------------------------------------------------ Mila
def c_pixie(t, a):
    """Court sur les côtés, longue mèche balayée."""
    V = [coque(t, lambda x: (3.0, 1.0, 3.6, 4.0)[zone(x)[0]], 4.4, W=8.5, seed=81, w=.85), calotte(t, 1.2, bas=8.5, haut=(-3.3, 3.5, -3.3, 3.2), dx=.8, seed=82)]
    r = reg_meche(t)
    for p in (((-1.8, -9.0, -2.9), (.6, -8.7, -5.0), (3.0, -7.1, -4.85)), ((.4, -9.1, -2.9), (2.8, -8.5, -4.95), (4.6, -5.4, -4.6))):
        V += ruban("head", p, ((1.2, .35), (1.1, .32), (.14, .05)), r, (0, -.5, -1), dos=False)
    V += ruban("head", ((4.2, -8.3, -3.4), (4.75, -5.6, -4.1), (4.4, -2.6, -4.2)), ((.9, .3), (.85, .32), (.1, .05)), r, (.6, 0, -1), dos=False)
    return V, crane(t, a, bas=4.8)


def mila():
    p = dict(peau="claire", iris="#c8862a", cheveux="#ead9a6", sourcils="arque", femme=True, bouche="sourire", levres="#a83c48", marques=("joue",), c_sourcils="#a08a55",
             haut="veste", c1="#2e2f36", c2=BORD, bas="dechire", c3="#33353d", chauss="bottines", c4="brun")
    t = tch(p["cheveux"])
    M, k = c_pixie(t, p)
    V = tete(p, k) + M + torse(p) + bras(p, "d") + bras(p, "g") + jambes(p)
    V.append(bloc("body", -4.0, -.8, -2.75, 8.0, 1.7, 5.2, BORD, pli(((0, .3), (3, 1.4), (6, .9)), .28, BORD) + pli(((8, .2), (5, 1.2), (2.4, 1.4)), .22, BORD), f=COTES | DESSUS, haut=.5, nom="foulard"))
    V += ruban("body", ((1.4, .2, -2.85), (1.8, 4.3, -2.95)), ((.75, .3), (.95, .15)), Region(2, 4, 16, matiere(None, 2, 4, BORD, BORD) + pli(((.5, 0), (.7, 2), (.4, 4)), .2, BORD) + pli(((1.4, 0), (1.3, 2), (1.6, 4)), .2, BORD)), (0, 0, -1), dos=False, nom="foulard")
    # lunettes de joaillière
    V.append(Vol("head", ((-4.6, 4.6, -4.75, 4.55), -7.6), ((-4.6, 4.6, -4.75, 4.55), -6.9), Region(37, .7, 14, R(0, 0, 37, .7, CUIR) + couture("M0,.12 H37 M0,.58 H37", CUIR, cla(CUIR, .5))), dims=(9.2, 9.3), faces=COTES, nom="sangle"))
    g, u = grad([(0, "#1f5f68"), (.6, "#43a9ad"), (1, "#a6ece4")])
    ver = Region(2.2, 2.2, 34, R(0, 0, 2.2, 2.2, "#9b7730") + EL(1.1, 1.1, 1.08, 1.08, LAITON) + EL(1.1, 1.1, .92, .92, som(LAITON, .55)) + g + f'<circle cx="1.1" cy="1.1" r=".80" fill="{u}"/>' + P("M.55,.95 C.65,.6 .95,.45 1.25,.45 C1.0,.65 .75,.8 .55,.95 Z", "#ffffff", .9) + EL(1.5, 1.5, .14, .10, "#ffffff", .7))
    for x in (-2.75, .55):
        q = bloc("head", x, -8.35, -5.75, 2.2, 2.2, 1.0, LAITON, f=TOUT & ~ARRIERE, nom="loupe")
        q.t[AVANT] = (ver, 0, 1)
        V.append(q)
    # bandoulière, sacoche, bourse, bracelet
    V.append(bloc("body", -.6, -.8, -2.75, 1.2, 13.6, 5.3, CUIR, couture("M.2,0 V13.6 M1.0,0 V13.6", CUIR, cla(CUIR, .5)), f=AVANT | ARRIERE, piv=(0, 6, 0), r=(0, 0, .56), nom="bandoulière"))
    rab = P("M0,0 H3.8 V1.7 L1.9,2.3 L0,1.7 Z", cla(CUIR, .14)) + L("M0,1.7 L1.9,2.3 L3.8,1.7", som(CUIR, .55), .14) + bouton(1.9, 1.95, LAITON, .24)
    V.append(bloc("body", -5.6, 9.2, -1.9, 1.7, 3.8, 3.8, CUIR, R(0, 0, 1.7, 1.7, cla(CUIR, .14)), cot=rab, f=(COTES | DESSUS) & ~GAUCHE, nom="sacoche"))
    V.append(bloc("body", 1.7, 10.4, -3.1, 2.0, 1.9, .9, som(CUIR, .1), P("M0,0 H2 V.8 L1,1.15 L0,.8 Z", cla(CUIR, .12)) + bouton(1, .85, LAITON, .18), f=AVANT | DROITE | DESSUS, nom="bourse"))
    V.append(bloc("right_arm", -2.75, 6.95, -1.75, 3.5, .5, 3.5, LAITON, L("M0,.12 H3.5", "#fff0b8", .10), f=COTES, nom="bracelet"))
    return V


def piece(haut):
    r = Region(2, 2, 40, EL(1, 1, 1, 1, som(LAITON, .35)) + EL(.96, .96, .90, .90, LAITON) + EL(1, 1, .68, .68, som(LAITON, .18)) + L("M.75,.6 V1.4 M1.25,.6 V1.4 M.75,1 H1.25", "#fff2c0", .17) + L("M.3,.7 A.76,.76 0 0 1 .8,.27", "#fff7da", .10))

    def f():
        v = Vol("body", ((-6.6 - haut * .75, -4.7 - haut * .75, -10.0, -9.8), 3.4 - haut), ((-6.6 - haut * .75, -4.7 - haut * .75, -10.0, -9.8), 5.3 - haut), None, avant=r, faces=AVANT, piv=(-5.6 - haut * .75, 4.4 - haut, -9.9), r=(.1, .4, .2 + haut * .1), nom="pièce")
        return [v]
    return f


def bijou():
    g, u = grad([(0, "#d9f7ff"), (.5, "#49b4dc"), (1, "#175a86")])
    gem = g + R(0, 0, 1.8, 1.8, u) + P("M0,0 H1.8 L1.3,.55 H.5 Z", "#eafcff", .85) + P("M.5,.55 H1.3 L.9,1.8 Z", "#7fd4ee", .9) + P("M0,0 L.5,.55 L.9,1.8 L0,1.0 Z", "#2f8db8", .8)
    k = dict(piv=(-1, 9.4, -2), r=(1.42, 0, .1))
    v = bloc("right_arm", -1.9, 7.9, -3.7, 1.8, 1.8, 1.8, "#49b4dc", gem, gem, gem, n=30, haut=.35, nom="bijou", **k)
    return [v, bloc("right_arm", -2.0, 9.6, -3.8, 2.0, .45, 2.0, LAITON, L("M0,.1 H2", "#fff0b8", .1), nom="bijou", **k)]


# ------------------------------------------------------------------------------------------------ Le Guide
def guide():
    p = dict(peau="claire", iris="#6d9cc0", cheveux="#4a2c1d", sourcils="epais", bouche="sourire", barbe="pleine", haut="veste", c1="#65773f", c2="creme", bas="pantalon", c3="kaki", chauss="bottines", c4="brun")
    t = tch(p["cheveux"])
    B = barbe_pleine(t, 1.3)
    V = tete(p, crane(t, p, bas=5.2)) + [coque(t, lambda x: (3.6, 0, 3.6, 4.4)[zone(x)[0]], 4.8, seed=91, w=.85)] + B[:3] + torse(p) + bras(p, "d") + bras(p, "g") + jambes(p)
    fe = "#83633c"
    kb = dict(piv=(0, -7, 0), r=(.03, 0, .03))
    bord_ = Region(12.6, 12.6, 9, matiere(None, 12.6, 12.6, fe, fe) + L("M.35,.35 H12.25 V12.25 H.35 Z", cla(fe, .3), .16) + R(1.9, 1.9, 8.8, 8.8, som(fe, .5), .7, .4))
    V.append(Vol("head", ((-6.3, 6.3, -6.5, 6.1), -7.75), ((-6.3, 6.3, -6.5, 6.1), -7.25), Region(50, .5, 10, R(0, 0, 50, .5, som(fe, .15)) + L("M0,.08 H50", cla(fe, .35), .1)), dims=(12.6, 12.6), dessus=bord_, dessous=Region(1, 1, 8, R(0, 0, 1, 1, som(fe, .45))), nom="chapeau", **kb))
    ca = matiere(None, 36, 3.2, fe, fe) + pli(((8, .4), (13, 1.2), (17, .5)), .3, fe) + pli(((26, .4), (30, 1.2), (35, .6)), .3, fe) + R(0, 2.0, 36, 1.2, "#40281c") + L("M0,2.0 H36", som("#40281c", .5), .1)
    ca += P("M15.6,2.9 C15.2,1.6 15.6,.5 16.4,.1 C16.9,1.0 16.6,2.2 16.1,2.9 Z", "#e9e2cf") + P("M16.3,2.9 C16.2,1.8 16.8,.8 17.5,.5 C17.7,1.4 17.2,2.4 16.8,2.9 Z", "#c4472f") + L("M15.9,2.8 L16.3,.5 M16.6,2.8 L17.3,.9", "#3a2a20", .06)
    V.append(Vol("head", ((-4.0, 4.0, -4.1, 3.9), -10.8), ((-4.7, 4.7, -4.8, 4.6), -7.7), Region(36, 3.2, 14, ca), dims=(9, 9), dessus=Region(8, 8, 12, matiere(None, 8, 8, fe, fe) + EL(4, 4, 1.3, 2.9, som(fe, .4), .7) + EL(4, 4.3, .8, 2.3, som(fe, .5), .6)), faces=COTES | DESSUS, nom="chapeau", **kb))
    ro = "#b65532"
    V.append(bloc("body", -4.2, -.75, -2.95, 8.4, 1.9, 5.5, ro, pli(((0, .3), (3, 1.6), (6.4, 1.0)), .3, ro) + pli(((8.4, .3), (5.6, 1.4), (2.6, 1.6)), .24, ro) + "".join(EL(x, y, .13, .13, "#f3e3c4") for x, y in ((1, 1.3), (2.4, .5), (4.1, .4), (5.8, .6), (7.4, 1.3), (4.6, 1.6))), f=COTES | DESSUS, haut=.4, nom="foulard"))
    # sac à dos, couverture roulée, bretelles
    to = "#94743f"
    sac = pli(((0, 3), (2, 4), (4, 3.6)), .3, to) + pli(((7.5, 2.6), (6, 3.6), (4.4, 3.4)), .3, to) + "".join(R(x, 0, .8, 9, CUIR) + couture(f"M{x + .12},0 V9 M{x + .68},0 V9", CUIR, cla(CUIR, .5)) + R(x - .1, 3.0, 1.0, .9, LAITON, 1, .1) + R(x + .2, 3.25, .4, .4, CUIR) for x in (1.3, 5.4))
    sac += R(1.6, 5.0, 4.3, 3.4, cla(to, .12), 1, .3) + couture("M1.6,5.0 H5.9 V8.4 H1.6 Z", to, cla(to, .55)) + P("M1.5,5 H6.0 V6.1 L3.75,6.7 L1.5,6.1 Z", cla(to, .24)) + bouton(3.75, 6.2, LAITON, .22)
    V.append(bloc("body", -3.75, .9, 2.3, 7.5, 9, 3.5, to, "", ar=sac, f=TOUT & ~AVANT, haut=.0, nom="sac"))
    cv = "#5f7352"
    spi = "".join(f'<circle cx="1.25" cy="1.25" r="{q}" fill="none" stroke="{som(cv, .5)}" stroke-width=".14"/>' for q in (1.1, .78, .46, .16))
    cvv = "".join(R(x, 0, .7, 2.5, CUIR) for x in (1.6, 7.2)) + pli(((0, .8), (4, 1.4), (9, .9)), .2, cv)
    V.append(bloc("body", -4.75, -1.8, 2.7, 9.5, 2.5, 2.5, cv, cvv, dess=cvv, cot=spi, nom="couverture"))
    for x in (-3.4, 2.1):
        V.append(bloc("body", x, .3, -2.62, 1.3, 9.6, .5, CUIR, couture("M.2,0 V9.6 M1.1,0 V9.6", CUIR, cla(CUIR, .5)) + R(.05, 4.2, 1.2, .9, LAITON, 1, .1) + R(.35, 4.45, .6, .4, CUIR), f=AVANT, nom="bretelle"))
    return V


def baton(rx, rz=0.):
    def f():
        c = "#8a5f36"
        s = matiere(None, .8, 21, c, c) + "".join(L(f"M0,{y} C.3,{y + .3} .5,{y - .2} .8,{y + .2}", som(c, .5), .12) for y in (2.2, 4.3, 10.6, 13.7, 17.2)) + R(0, 6, .8, 2.6, "#b65532") + "".join(L(f"M0,{y} L.8,{y + .4}", som("#b65532", .4), .10) for y in (6.4, 7.0, 7.6, 8.1)) + L("M.2,0 V21", cla(c, .35), .10)
        return [bloc("right_arm", -1.4, -.8, -2.7, .8, 21, .8, c, s, cot=s, piv=(-1, 9.2, -1.6), r=(-rx, 0, -rz), nom="bâton")]
    return f


def boussole():
    d = EL(1.3, 1.3, 1.25, 1.25, som(LAITON, .3)) + EL(1.3, 1.3, 1.02, 1.02, "#f7f0dd") + "".join(L(f"M1.3,.38 V.58", "#4a3b28", .09, 1, transform=f"rotate({a} 1.3 1.3)") for a in range(0, 360, 45)) + P("M1.3,.5 L1.52,1.3 H1.08 Z", "#c4302a", 1, transform="rotate(25 1.3 1.3)") + P("M1.3,2.1 L1.52,1.3 H1.08 Z", "#3d5674", 1, transform="rotate(25 1.3 1.3)")
    return [bloc("left_arm", -.3, 8.9, -3.7, 2.6, .6, 2.6, LAITON, dess=d, n=34, piv=(1, 9.0, -2.4), r=(.75, 0, 0), nom="boussole")]


def index(os_):
    """L'index tendu, pour montrer du doigt."""
    t = tons(PEAU["claire"])
    r = Region(1, 2.6, 24, R(0, 0, 1, 2.6, t["c"]) + R(.64, 0, .36, 2.6, t["o1"]) + L("M.15,1.2 H.85 M.15,2.0 H.85", t["o2"], .07) + P("M.25,2.15 H.72 V2.5 H.25 Z", t["l"]))
    x = -1.0 if os_ == "right_arm" else 1.0
    return lambda: ruban(os_, ((x, 9.2, -1.15), (x, 12.0, -1.2)), ((.42, .42), (.33, .33)), r, (0, 0, -1), bout=True, nom="index")


les = lambda *f: (lambda: sum([g() for g in f], []))
bt = baton(-.62, .10)
