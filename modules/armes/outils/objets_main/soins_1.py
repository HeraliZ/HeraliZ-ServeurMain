#!/usr/bin/env python3
"""Soins, première partie : trousse CAR, attelle + bandage, bandage, attelle, poche de sang, AI-2. Peints en relief (atelier.py)."""
from atelier import *

A_HEAL = M.DEPOT / "modules/armes/src/client/resources/assets/heralisz_heal"
BASE = A_HEAL                                                                  # le modèle en place donne les os, les pivots et les outils


def base(n):
    return BASE / f"geo_models/consumable/{n}_geo.json"


# ------------------------------------------------------------------------------------------------ matières communes
def cordura(T, coul, graine=3, plis=0.05, tr=0.045):
    T.fond(coul)
    q = bruit3(T.P, (0.55, 0.9, 0.55), graine, 3)
    T.h += plis * q
    T.c *= (0.92 + 0.16 * q)[..., None]
    T.grain(0.05, 9, graine + 1, 2)
    T.trame(tr)


def passepoil(T, larg=0.2, coul="#1c1d20", aretes="hbgd", fil="#5a5c61"):
    """Biais cousu qui borde un panneau."""
    e = np.full(T.s.shape, 9.0)
    if "h" in aretes: e = np.minimum(e, T.t)
    if "b" in aretes: e = np.minimum(e, T.h_ - T.t)
    if "g" in aretes: e = np.minimum(e, T.s)
    if "d" in aretes: e = np.minimum(e, T.w - T.s)
    k = T.m(e - larg)
    T.c = mel(T.c, hexa(coul) * (1 + 0.10 * (bruit3(T.P, 9, 77, 2) - 0.5))[..., None], k)
    T.h += 0.05 * lisse(larg, larg * 0.4, e)
    # piqûre juste à côté du biais
    x0, y0, x1, y1 = (larg + 0.07 if "g" in aretes else 0), (larg + 0.07 if "h" in aretes else 0), T.w - (larg + 0.07 if "d" in aretes else 0), T.h_ - (larg + 0.07 if "b" in aretes else 0)
    if "h" in aretes: T.couture([(x0, y0), (x1, y0)], fil, pas=0.2)
    if "b" in aretes: T.couture([(x0, y1), (x1, y1)], fil, pas=0.2)
    if "g" in aretes: T.couture([(x0, y0), (x0, y1)], fil, pas=0.2)
    if "d" in aretes: T.couture([(x1, y0), (x1, y1)], fil, pas=0.2)


def gaze(T, clair="#f1eee4", creux="#c9c4b4", graine=8, pas=2, axe=None):
    """Bande de gaze : trame ajourée de fils croisés."""
    T.fond(clair)
    x, y = np.floor(T.s * T.D).astype(int), np.floor(T.t * T.D).astype(int)
    k = ((x % (pas + 1) == 0).astype(float) + (y % (pas + 1) == 0)) * 0.5
    T.c = mel(T.c, hexa(creux), 0.30 * k)
    T.c *= (0.95 + 0.10 * bruit3(T.P, (1.0, 1.6, 1.0), graine, 3))[..., None]
    T.grain(0.03, 8, graine + 2, 2)


def spirale(T, r, tours=7, clair="#f3f0e7", sombre="#b9b3a2", coeur=0.16):
    """Tranche d'un rouleau : spires de tissu, petit trou au milieu."""
    cx, cy = T.w / 2, T.h_ / 2
    d = np.hypot(T.s - cx, T.t - cy); a = np.arctan2(T.t - cy, T.s - cx)
    k = (d / r * tours + a / (2 * math.pi)) % 1.0
    T.fond(clair)
    T.c = mel(T.c, hexa(sombre), 0.85 * (1 - lisse(0.10, 0.34, np.abs(k - 0.5) * 2)))
    T.h += 0.05 * np.abs(k - 0.5)
    T.c *= (0.95 + 0.1 * bruit3(T.P, 3.0, 41, 2))[..., None]
    T.mettre(T.disque(cx, cy, r * coeur), "#4c4840", haut=-0.08, rond=0.05)


def croix_med(T, cx, cy, r, ep, coul="#f4f3ee", fil=True):
    d = T.croix(cx, cy, r, ep)
    T.mettre(d, coul, haut=0.03, rond=0.05)
    if fil:
        k = T.m(np.abs(d + 1.6 * T.px) - 0.45 * T.px, 0.3) * (np.floor((T.s + T.t) / 0.14).astype(int) & 1)
        T.c = mel(T.c, hexa(coul) * 0.72, 0.5 * k)


def secours(T, cx, cy, d, coul="#c81f2b", rond=0.16, haut=0.03, filet=None):
    """Signe des premiers secours : croix blanche sur un carré rouge ou vert (jamais de croix rouge sur fond blanc, emblème protégé)."""
    if filet is not None: T.mettre(T.rect(cx - d - filet, cy - d - filet, cx + d + filet, cy + d + filet, d * rond + filet), "#f4f3ee", haut=haut, rond=0.03)
    T.mettre(T.rect(cx - d, cy - d, cx + d, cy + d, d * rond), coul, haut=haut, rond=0.03)
    T.mettre(T.croix(cx, cy, d * 0.68, d * 0.46), "#ffffff", haut=0.015, rond=0.03)


def bois(T, clair="#c99a5e", sombre="#8a5c2e", graine=31, axe="s"):
    """Bois raboté : veines le long de la planche."""
    P = T.P * (np.array([0.22, 2.4, 2.4]) if axe == "s" else np.array([2.4, 0.22, 2.4]))
    q = bruit3(P, 1.0, graine, 4)
    v = np.abs(((q * 7.0) % 1.0) - 0.5) * 2
    T.c = mel(hexa(clair), hexa(sombre), np.clip(0.15 + 0.55 * lisse(0.55, 1.0, v) + 0.35 * (q - 0.5) * 2, 0, 1))
    T.h += -0.012 * lisse(0.6, 1.0, v)
    T.grain(0.05, (2, 14, 14), graine + 3, 2)


def acier(T, coul="#aeb4ba", graine=51, force=0.07):
    T.fond(coul)
    T.c *= (1 + force * 2 * (bruit3(T.P, (1.2, 16, 1.2), graine, 2) - 0.5))[..., None]
    T.c *= (1.06 - 0.12 * T.t / T.h_)[..., None]
    T.b[:] = 0.35


def plastique(T, coul, graine=61, brillant=0.25, force=0.03):
    T.fond(coul); T.grain(force, 3.0, graine, 3)
    T.c *= (1.05 - 0.10 * T.t / T.h_)[..., None]
    T.b[:] = brillant


# ------------------------------------------------------------------------------------------------ rouleau tenu dans l'autre main
def rouleau_droit(o, tissu="gaze", bout=True):
    """« bandage » et « bone » : la bande tenue par la main droite pendant l'usage (mêmes places que la trousse CAR)."""
    if tissu == "gaze":
        p = lambda T, i, k: gaze(T, graine=8)
        f = lambda T: spirale(T, 0.62)
        q = lambda T: (gaze(T, graine=12), T.couture([(0, T.h_ - 0.12), (T.w, T.h_ - 0.12)], "#b9b3a2", pas=0.16))
    else:
        def p(T, i, k):
            T.fond("#24262b"); T.cotes("t", 1, 0.10); T.grain(0.05, 7, 12, 2)
            for y in (0.16, T.h_ - 0.16): T.couture([(0, y), (T.w, y)], "#5d6067", pas=0.18)
        f = lambda T: spirale(T, 0.62, 5, "#3a3d43", "#0f1012", 0.2)
        def q(T):
            T.fond("#24262b"); T.cotes("t", 1, 0.10)
            T.boucle(T.w / 2, T.h_ / 2, T.w * 0.96, 1.2, "#0f1013", "#51555c", horiz=False)
    o.tour("bandage", (-0.264, 1.0, -0.053), (0, 1, 0), [(0.62, 2.5), (0.62, 0.0)], 12, p, fin_haut=f, fin_bas=f, avant=(0, 0, 1), D=16)
    if bout:
        o.pave("bone", (0.236, 1.0, 0.36), (0.986, 3.5, 0.42), {"nord": (q, {"cle": "bout" + tissu}), "sud": (q, {"cle": "bout" + tissu})}, D=16, rond=0.0)


# ------------------------------------------------------------------------------------------------ trousse zippée (CAR, attelle + bandage)
def trousse(o, coul, biais, devant_corps, poche=None, dos_=None, reflet=True, lisere="#c9ced3", interieur="#2b2e33", corde="#c3281f"):
    """Pochette en cordura qui s'ouvre en deux (mêmes os que la trousse CAR) : dos, devant, poche, fermeture, tirette, poignée."""
    X, Y, ZD, ZA = 3.5, 4.0, 1.4, 1.1

    def fermeture(T, bord):
        """Moitié de la fermeture le long du bord « bord »."""
        L = 0.17
        e = {"h": T.t, "b": T.h_ - T.t, "g": T.s, "d": T.w - T.s}[bord]
        T.mettre(e - L, "#141518", haut=-0.04, rond=0.05)
        q = T.s if bord in "hb" else T.t
        k = (np.floor(q * T.D).astype(int) + (1 if bord in "hd" else 0)) & 1
        dd = np.where(k[..., None] > 0, hexa("#c9cdd2"), hexa("#5e6269"))
        T.mettre(e - max(1.02 * T.px, 0.05), dd, haut=0.03)

    def bande_reflet(T, y0, y1):
        T.mettre(T.rect(-1, y0, T.w + 1, y1), hexa(lisere) * (0.92 + 0.16 * ((np.floor((T.s + T.t) * T.D / 2).astype(int) & 1)))[..., None], haut=0.02)
        T.couture([(0, y0 + 0.05), (T.w, y0 + 0.05)], "#8b9096", pas=0.2); T.couture([(0, y1 - 0.05), (T.w, y1 - 0.05)], "#8b9096", pas=0.2)

    def cote(bord):
        def p(T):
            cordura(T, coul, 4); passepoil(T, 0.16, biais, "hb")
            if reflet: bande_reflet(T, 0.62, 0.92)
            fermeture(T, bord); T.crasse(0.18, 6, bas=0.9)
        return p

    def dessus(bord):
        def p(T):
            cordura(T, coul, 5); fermeture(T, bord); T.ombre_bord(0.12, 0.2, "gd")
        return p

    def dessous(T):
        cordura(T, mel(hexa(coul), [0.05, 0.05, 0.05], 0.35), 6); passepoil(T, 0.14, biais); T.crasse(0.35, 7)

    def dos(T):
        cordura(T, coul, 7, 0.07); passepoil(T, 0.2, biais)
        if reflet: bande_reflet(T, 0.62, 0.92)
        for x in (1.35, T.w - 1.35):                                   # deux passants de ceinture à bouton-pression
            T.sangle(x - 0.36, 1.05, x + 0.36, 3.5, biais, 0.07)
            T.couture([(x - 0.26, 1.2), (x + 0.26, 1.2), (x + 0.26, 1.5), (x - 0.26, 1.5)], "#6a6d73", ferme=True, pas=0.13)
            T.vis(x, 3.15, 0.15, "#8d9299")
        T.crasse(0.22, 8, bas=0.8)
        if dos_: dos_(T)

    def dedans(T, inverse=False):
        T.fond(interieur); T.grain(0.06, 6, 9, 3); T.trame(0.05); passepoil(T, 0.18, "#111214")
        for y in (1.25, 2.75):
            T.sangle(0.35, y - 0.13, T.w - 0.35, y + 0.13, "#4a4e55", 0.05)
        T.mettre(T.rect(0.7, 0.75, 1.75, 1.85, 0.12), "#c3202a", haut=0.10, rond=0.15); T.mettre(T.croix(1.22, 1.3, 0.30, 0.20), "#ffffff")
        T.mettre(T.rect(2.3, 0.6, 2.62, 1.95, 0.14), "#d8dde1", haut=0.09, rond=0.12); T.mettre(T.rect(2.3, 0.6, 2.62, 0.95, 0.1), "#e2701f")
        T.mettre(T.rect(3.0, 0.7, 4.35, 1.8, 0.05), "#dfe6ea", haut=0.05, rond=0.05)
        for i in range(5):
            for j in range(3): T.mettre(T.disque(3.18 + i * 0.25, 0.94 + j * 0.31, 0.085), "#b8323a", haut=0.03, rond=0.05)
        T.mettre(T.trait(4.9, 0.6, 5.35, 1.9, 0.10), "#c2c8ce"); T.mettre(T.trait(5.35, 0.6, 4.9, 1.9, 0.10), "#c2c8ce")
        for x in (4.86, 5.39): T.mettre(np.abs(T.disque(x, 2.0, 0.17)) - 0.06, "#17181b")
        T.mettre(T.rect(0.6, 2.3, 2.7, 3.45, 0.12), "#e9e5d9", haut=0.12, rond=0.2); T.mettre(T.rect(0.6, 2.75, 2.7, 2.98), "#2f66a8")
        T.mettre(T.rect(3.1, 2.3, 4.2, 3.45, 0.3), "#f0ede4", haut=0.14, rond=0.3); T.mettre(np.abs(T.disque(3.65, 2.87, 0.27)) - 0.03, "#b9b3a2")
        T.mettre(T.rect(4.6, 2.35, 6.2, 3.4, 0.06), "#c8772e", haut=0.05, rond=0.05); T.texte("7,5 cm", 5.4, 2.87, 0.24, "#ffffff")
        for y in (1.25, 2.75):
            T.sangle(0.35, y - 0.07, T.w - 0.35, y + 0.07, "#4a4e55", 0.03)

    r = dict(rond=0.22, relief=1.0)
    o.pave("bag_back", (-X, 0, 0), (X, Y, ZD), {"sud": (dos, {"D": o.D * 0.8}), "est": cote("d"), "ouest": cote("g"), "haut": dessus("b"), "bas": (dessous, {"D": o.D * 0.6}),
                                                "nord": (dedans, {"D": o.D * 0.62, "rond": 0.05, "ao": 0.0})}, **r)
    o.pave("bag_front", (-X, 0, -ZA), (X, Y, 0), {"nord": devant_corps, "est": cote("g"), "ouest": cote("d"), "haut": dessus("h"), "bas": (dessous, {"D": o.D * 0.6}),
                                                  "sud": (dedans, {"D": o.D * 0.62, "rond": 0.05, "ao": 0.0})}, **r)
    if poche: poche(o)
    # poignée en sangle, cousue sur le dos
    def sg(T): T.fond(biais); T.cotes("s", 1, 0.10); T.couture([(0, T.h_ / 2), (T.w, T.h_ / 2)], "#6a6d73", pas=0.2)
    o.pave("bag_back", (-1.5, 4.0, 0.5), (-1.25, 4.34, 1.05), {"est": sg, "ouest": sg, "nord": sg, "sud": sg}, rond=0.03)
    o.pave("bag_back", (1.25, 4.0, 0.5), (1.5, 4.34, 1.05), {"est": sg, "ouest": sg, "nord": sg, "sud": sg}, rond=0.03)
    o.pave("bag_back", (-1.5, 4.34, 0.5), (1.5, 4.47, 1.05), {"haut": sg, "bas": sg, "nord": sg, "sud": sg, "est": sg, "ouest": sg}, rond=0.03)
    # curseur et tirette
    m = lambda T: acier(T, "#b4bac0")
    o.pave("zipper", (2.75, 4.0, -0.19), (3.3, 4.16, 0.19), {"cotes": m, "haut": m}, rond=0.04)
    c = lambda T: (T.fond(corde), T.cotes("s", 1, 0.14))
    n = lambda T: plastique(T, "#17181b")
    o.pave("chain", (3.3, 4.06, -0.07), (3.75, 4.19, 0.07), {"tout": c, "est": None}, rond=0.03)
    o.pave("chain", (3.75, 4.02, -0.13), (4.25, 4.23, 0.13), {"tout": n}, rond=0.05)


def carfak():
    o = Objet("carfak", base("carfak"), D=20)
    R, N = "#b9201f", "#1a1b1e"

    def devant(T):
        cordura(T, R, 3, 0.05); passepoil(T, 0.2, N)
        T.mettre(T.rect(-1, 0.62, 9, 0.92), hexa("#d3d7db") * (0.92 + 0.16 * (np.floor((T.s + T.t) * T.D / 2).astype(int) & 1))[..., None], haut=0.02)
        T.couture([(0, 0.67), (T.w, 0.67)], "#8b9096", pas=0.2); T.couture([(0, 0.87), (T.w, 0.87)], "#8b9096", pas=0.2)
        T.ombre_bord(0.10, 0.3)

    def poche(o):
        x0, x1, y0, y1, z0, z1 = -2.95, 2.95, 0.28, 2.85, -1.55, -1.1

        def p(T):
            cordura(T, R, 11, 0.09); passepoil(T, 0.17, N)
            croix_med(T, 1.55, T.h_ / 2, 0.98, 0.70)                       # la croix du côté du haut quand la trousse est en main
            T.texte("FIRST", 4.05, T.h_ / 2 - 0.42, 0.56, "#f4f3ee"); T.texte("AID", 4.05, T.h_ / 2 + 0.44, 0.56, "#f4f3ee")
            T.crasse(0.14, 12, bas=0.9)

        def t(T): cordura(T, R, 12); passepoil(T, 0.12, N, "hb")
        def h(T): cordura(T, N, 13)
        o.pave("bag_front", (x0, y0, z0), (x1, y1, z1), {"nord": p, "est": t, "ouest": t, "haut": h, "bas": t}, rond=0.2, relief=1.0)

    trousse(o, R, N, devant, poche)
    rouleau_droit(o)
    o.vides |= {"medic"}
    return o, dict(groupes=[("bandage", "bone")])


def attelle_bandage():
    """Trousse kaki : attelle modelable orange et bleue sanglée devant, bande roulée et croix."""
    o = Objet("attelle_bandage", base("carfak"), D=19)
    K, N = "#66703a", "#1d1e1c"

    def devant(T):
        cordura(T, K, 3, 0.05); passepoil(T, 0.2, N)
        x, y = 1.05, 0.98                                             # écusson
        T.mettre(T.rect(x - 0.64, y - 0.64, x + 0.64, y + 0.64, 0.10), "#c3202a", haut=0.04, rond=0.04)
        T.mettre(T.croix(x, y, 0.44, 0.30), "#ffffff", haut=0.01)
        T.couture([(x - 0.56, y - 0.56), (x + 0.56, y - 0.56), (x + 0.56, y + 0.56), (x - 0.56, y + 0.56)], "#f0b7b7", ferme=True, pas=0.16)
        T.ombre_bord(0.10, 0.3)

    def poche(o):
        # attelle repliée : deux épaisseurs de mousse, orange dehors, bleue dedans
        def orange(T):
            T.fond("#ee6a1a"); T.grain(0.05, 5, 21, 3); T.h += 0.05 * bruit3(T.P, 1.5, 22, 2)
            for x in (0.55, T.w - 0.55): T.mettre(np.abs(T.rect(-0.2, -0.2, x, T.h_ + 0.2)) - 0.02, "#b24a0c", 0.5)
            T.texte("SPLINT 90", T.w / 2, T.h_ / 2, 0.34, "#ffe9d6"); T.crasse(0.10, 23)
        def chant(T):
            T.fond("#ee6a1a"); k = T.t / T.h_
            T.c = np.where((k > 0.5)[..., None], hexa("#2c62ad"), T.c); T.mettre(np.abs(T.t - T.h_ / 2) - 0.025, "#8b9097"); T.grain(0.05, 6, 24, 2)
        def bout(T):
            T.fond("#ee6a1a"); k = T.s / T.w
            T.c = np.where((k > 0.5)[..., None] if T.f.n[0] < 0 else (k < 0.5)[..., None], hexa("#2c62ad"), T.c); T.grain(0.05, 6, 24, 2)
        o.pave("bag_front", (-3.25, 0.3, -1.62), (3.25, 1.75, -1.1), {"nord": orange, "haut": chant, "bas": chant, "est": bout, "ouest": bout}, rond=0.12)
        # deux sangles et leurs boucles
        for x in (-1.95, 1.95):
            def s(T): T.fond(N); T.cotes("s" if T.w > T.h_ else "t", 1, 0.12); T.grain(0.05, 6, 25, 2)
            def d(T):
                s(T); T.boucle(T.w / 2, T.h_ * 0.42, T.w * 0.98, 0.62, "#101113", "#5a5e65", horiz=False)
            o.pave("bag_front", (x - 0.3, 0.2, -1.72), (x + 0.3, 1.85, -1.08), {"nord": d, "haut": s, "bas": s, "est": s, "ouest": s}, rond=0.05)
        # bande roulée, couchée sous le rabat
        o.tour("bag_front", (-0.75, 2.85, -1.42), (-1, 0, 0), [(0.62, 1.75), (0.62, -1.75)], 12, lambda T, i, k: gaze(T, graine=31), fin_haut=lambda T: spirale(T, 0.62), fin_bas=lambda T: spirale(T, 0.62), avant=(0, 0, -1), rond=0.0)
        def e(T): T.fond(N); T.cotes("t", 1, 0.12)
        o.tour("bag_front", (-0.75, 2.85, -1.42), (-1, 0, 0), [(0.66, 0.22), (0.66, -0.22)], 12, lambda T, i, k: e(T), avant=(0, 0, -1), rond=0.0, ouverture=lambda k, i: k in (0, 1, 2, 3, 4, 8, 9, 10, 11))

    trousse(o, K, N, devant, poche, reflet=False, corde="#ee6a1a")
    rouleau_droit(o)
    o.vides |= {"medic"}
    return o, dict(groupes=[("bandage", "bone")])


# ------------------------------------------------------------------------------------------------ bandage, attelle
def bandage():
    o = Objet("bandage", base("carfak"), D=18)
    C, Rr = (0, 1.8, 0), 1.72

    def corps(T, i, k):
        gaze(T, graine=8)
        T.c *= (1 - 0.10 * np.exp(-np.minimum(T.t, T.h_ - T.t) / 0.25))[..., None]
        for y in (0.13, T.h_ - 0.13): T.couture([(0, y), (T.w, y)], "#b5ae9c", pas=0.17)

    o.tour("medic", C, (-1, 0, 0), [(Rr, 3.4), (Rr, -3.4)], 16, corps, fin_haut=lambda T: spirale(T, Rr, 9), fin_bas=lambda T: spirale(T, Rr, 9), avant=(0, 0, -1), dep=0)

    # manchon de papier imprimé, vers le bout que le joueur voit au-dessus de sa barre de vie
    def papier(T, i, k):
        T.fond("#0f8f5b"); T.grain(0.03, 4, 14, 2)
        for y0, y1 in ((0.0, 0.20), (T.h_ - 0.20, T.h_)): T.mettre(T.rect(-1, y0, 9, y1), "#f7f5ef")
        for c in (0.0, math.pi):                                      # deux fois autour du rouleau
            x = ((T.ang - c + math.pi) % (2 * math.pi) - math.pi) * Rr
            d = np.minimum(np.maximum(np.abs(x) - 0.62, np.abs(T.t - T.h_ / 2) - 0.21), np.maximum(np.abs(x) - 0.21, np.abs(T.t - T.h_ / 2) - 0.62))
            T.mettre(d, "#ffffff")
        T.ombre_bord(0.10, 0.08, "hb")
    o.tour("medic", C, (-1, 0, 0), [(Rr + 0.05, -0.35), (Rr + 0.05, -2.45)], 16, papier, avant=(0, 0, -1), dep=0)

    # bout déroulé, avec ses deux agrafes élastiques
    def bout(T):
        gaze(T, graine=9); T.couture([(0, T.h_ - 0.14), (T.w, T.h_ - 0.14)], "#b5ae9c", pas=0.17); T.h += 0.12 * bruit3(T.P, (0.3, 1, 1.1), 10, 2)
        for x in (1.0, T.w - 1.0):
            T.mettre(T.rect(x - 0.55, T.h_ - 0.62, x + 0.55, T.h_ - 0.34, 0.05), "#d9b36a", haut=0.05, rond=0.05)
            for q in (-0.5, 0.5): T.mettre(T.rect(x + q - 0.10, T.h_ - 0.72, x + q + 0.10, T.h_ - 0.24, 0.04), "#c3c9cf", haut=0.06, rond=0.05, brillant=0.6)
    dessous = lambda T: gaze(T, graine=11)
    o.pave("medic", (-3.3, 0.02, 0.4), (3.3, 0.12, 3.3), {"haut": (bout, {"tour": 2}), "bas": (dessous, {"D": 9}), "sud": dessous, "est": dessous, "ouest": dessous}, rond=0.0)
    # la bande posée sur l'avant-bras pendant l'usage : cachée au coeur du rouleau le reste du temps, l'animation la sort et l'allonge
    o.os_neuf("tours", "mag_and_lefthand", (-1.5, 1.8, 0))
    def bande(T):
        gaze(T, graine=15)
        for k in range(7):                                                # tours qui se chevauchent, un peu de biais
            x = (k + 0.5) * T.w / 7 + 0.10 * (T.t / T.h_ - 0.5); T.h += 0.05 * lisse(0.16, 0.0, np.abs(T.s - x)) * (T.s > x); T.mettre(np.abs(T.s - x) - 0.018, "#a59e8b", 0.75)
    o.pave("tours", (-1.5, 0.85, -0.95), (1.5, 2.75, 0.95), {"haut": bande, "bas": bande, "nord": bande, "sud": bande}, rond=0.0, ao=0.0, D=16)
    rouleau_droit(o)
    o.vides |= {"bag_front", "bag_back", "zipper", "chain"}
    return o, dict(groupes=[("bandage", "bone"), ("tours",)])


def attelle():
    o = Objet("attelle", base("carfak"), D=21, taille=(256, 128))

    def dessus(T): bois(T); T.ombre_bord(0.12, 0.15); T.usure("#e2bd84", 0.5, 0.07, 33)
    def chant(T): bois(T, "#bb8a50", "#7d522a", 34)
    def bout(T):
        T.fond("#a9793f"); q = np.hypot(T.P[..., 1] * 2.2 + 3.0, T.P[..., 2] % 1.8 - 0.6)
        T.c = mel(T.c, hexa("#6f4722"), 0.7 * (0.5 + 0.5 * np.sin(q * 34))); T.grain(0.06, 9, 35, 2)
    def mousse(T):
        T.fond("#2a6abf"); T.grain(0.06, 7, 36, 3); T.h += 0.03 * bruit3(T.P, 4, 37, 3)
        T.couture([(0.12, 0.12), (T.w - 0.12, 0.12), (T.w - 0.12, T.h_ - 0.12), (0.12, T.h_ - 0.12)], "#a9c7ee", ferme=True, pas=0.2)
    def flanc(T): T.fond("#1f549c"); T.grain(0.06, 7, 36, 2)
    for z in (-1.55, 0.3):
        o.pave("medic", (-3.5, 0, z), (3.5, 0.42, z + 1.25), {"haut": dessus, "bas": (dessus, {"cle": "bas"}), "nord": chant, "sud": chant, "est": (bout, {"cle": "bout"}), "ouest": (bout, {"cle": "bout"})}, rond=0.08)
        o.pave("medic", (-3.2, 0.42, z + 0.13), (3.2, 0.68, z + 1.12), {"haut": mousse, "nord": flanc, "sud": flanc, "est": (flanc, {"cle": "f"}), "ouest": (flanc, {"cle": "f"})}, rond=0.12)

    def sg(T):
        lo = T.w > T.h_
        T.fond("#1d1f23"); T.cotes("s" if lo else "t", 1, 0.12); T.grain(0.05, 6, 38, 2)
        if lo:
            for y in (0.12, T.h_ - 0.12): T.couture([(0, y), (T.w, y)], "#6a6d73", pas=0.2)
        else:
            for x in (0.12, T.w - 0.12): T.couture([(x, 0), (x, T.h_)], "#6a6d73", pas=0.2)
    def bcl(T):
        T.fond("#0e0f11"); T.b[:] = 0.4
        T.mettre(T.rect(0.05, 0.05, T.w - 0.05, T.h_ - 0.05, 0.12), "#1c1e22", haut=0.08, rond=0.08, brillant=0.5)
        T.mettre(T.rect(0.18, T.h_ * 0.30, T.w - 0.18, T.h_ * 0.44, 0.03), "#050506", haut=-0.06, rond=0.03)
        T.mettre(T.rect(0.18, T.h_ * 0.56, T.w - 0.18, T.h_ * 0.70, 0.03), "#050506", haut=-0.06, rond=0.03)
        T.mettre(T.rect(0.16, 0.10, T.w - 0.16, 0.20, 0.03), "#565a62", 0.8)
    bc = lambda T: plastique(T, "#15161a", brillant=0.4)
    for x in (-2.0, 1.2):
        o.pave("medic", (x, -0.06, -1.72), (x + 0.8, 0.80, 1.72), {"haut": (sg, {"tour": 0}), "bas": (sg, {"cle": "sgb"}), "nord": sg, "sud": sg, "est": (sg, {"cle": "sgc"}), "ouest": (sg, {"cle": "sgc"})}, rond=0.04)
        o.pave("medic", (x - 0.1, 0.80, 0.35), (x + 0.9, 0.98, 1.35), {"haut": (bcl, {"tour": 0}), "cotes": (bc, {"cle": "bcc"})}, rond=0.04)
    # plus de sangle dans l'autre main : elle flottait au-dessus de l'attelle au sol et dans la main vue par les autres
    o.vides |= {"bag_front", "bag_back", "zipper", "chain", "bandage", "bone"}
    return o, {}


# ------------------------------------------------------------------------------------------------ poche de sang
def blood_pack():
    """Poche souple : enveloppe transparente soudée, sang rouge franc, étiquette O+, deux tubes."""
    o = Objet("blood_pack", base("blood_pack"), D=20)
    Y0, Y1, Z0, Z1 = 6.5, 11.5, -4.75, 4.75
    PVC, SANG = "#cfe0e6", "#b0101c"

    def sang(T, bord=0.0):
        y, z = T.P[..., 1], T.P[..., 2]
        d = np.minimum(np.minimum(y - 6.85, 11.15 - y) / 1.0, np.minimum(z + 4.1, 4.1 - z) / 1.0)
        T.c = mel(hexa("#7d0810"), hexa("#c4131f"), lisse(0.0, 1.5, d))
        T.c *= (0.94 + 0.12 * bruit3(T.P, (0.5, 0.8, 0.35), 3, 3))[..., None]
        # reflets du plastique : deux traits clairs qui suivent les bords
        r = np.exp(-((y - 10.72 - 0.10 * np.sin(z * 1.3)) / 0.10) ** 2) * lisse(-3.9, -2.4, z) * lisse(3.9, 1.0, z)
        r2 = np.exp(-((z + 3.55 + 0.06 * np.sin(y * 2)) / 0.09) ** 2) * lisse(7.0, 7.8, y) * lisse(11.0, 9.6, y)
        T.c = mel(T.c, hexa("#ffd9d6"), np.clip(0.75 * r + 0.55 * r2, 0, 0.85))
        T.h += 0.06 * bruit3(T.P, (0.4, 0.9, 0.5), 5, 2)

    def enveloppe(T):
        y, z = T.P[..., 1], T.P[..., 2]
        T.fond(PVC); T.grain(0.03, 2, 7, 3)
        e = np.minimum(np.minimum(y - Y0, Y1 - y), np.minimum(z - Z0, Z1 - z))
        T.c *= np.where((np.floor(e * T.D / 1.5).astype(int) & 1) & (e < 0.34), 0.90, 1.0)[..., None]     # soudure striée
        T.c = mel(T.c, hexa("#e88f94"), 0.55 * lisse(0.36, 0.60, e))
        # trou d'accroche
        x, w = (T.s, T.w)
        tr = np.maximum(np.abs(z + 4.38) - 0.11, np.abs(y - 9.0) - 0.75)
        T.a = T.a * (1 - T.m(tr)); T.c = mel(T.c, hexa("#8fa6ae"), 0.7 * T.m(np.abs(tr) - 0.05))
        # coins arrondis
        cy, cz = np.abs(y - 9.0) - (2.5 - 0.7), np.abs(z) - (4.75 - 0.7)
        T.a = T.a * T.m(np.hypot(np.maximum(cy, 0), np.maximum(cz, 0)) - 0.7)

    tr = lambda T: (T.fond("#b9cdd4"), T.grain(0.03, 3, 8, 2))
    o.pave("blood_pack", (-0.10, Y0, Z0), (0.10, Y1, Z1), {"ouest": enveloppe, "est": enveloppe}, rond=0.0)
    # tranches de l'enveloppe (coins coupés)
    o.pave("blood_pack", (-0.10, Y0, -4.05), (0.10, Y1, 4.05), {"haut": tr, "bas": (tr, {"cle": "tb"})}, rond=0.0)
    o.pave("blood_pack", (-0.10, Y0 + 0.7, Z0), (0.10, Y1 - 0.7, Z1), {"nord": (tr, {"cle": "tn"}), "sud": (tr, {"cle": "tn"})}, rond=0.0)

    for cote, s in (("ouest", -1.0), ("est", 1.0)):
        ex = np.array([0, 0, 1.0]) if s < 0 else np.array([0, 0, -1.0])      # droite de l'image vue de face
        haut = np.array([0, 1.0, 0]); n = np.array([s, 0, 0])
        zi, yi, zo, yo = 3.25, 1.55, 4.05, 2.12                              # plat, puis bord de la poche (demi-tailles)
        xp, xb = 0.52, 0.10
        C = np.array([0, 9.0, 0])

        def etiquette(T, s=s):
            sang(T)
            if s > 0:
                for i, q in enumerate((100, 200, 300, 400)):                 # graduations
                    x = 1.2 + i * 1.35
                    T.mettre(T.rect(x, 2.55, x + 0.04, 2.95), "#ffe6e4", 0.9); T.texte(str(q), x + 0.02, 2.33, 0.20, "#ffe6e4")
                T.mettre(T.rect(0.7, 2.93, T.w - 0.7, 2.97), "#ffe6e4", 0.9)
                return
            x0, y0, x1, y1 = 0.55, 0.32, T.w - 0.95, T.h_ - 0.32
            T.mettre(T.rect(x0, y0, x1, y1, 0.12), "#f6f4ee", haut=0.05, rond=0.05)
            k = T.m(T.rect(x0, y0, x1, y1, 0.12))
            T.g = np.maximum(T.g, 0.0)
            T.mettre(np.maximum(T.rect(x0, y0, x1, y1, 0.12), T.t - (y0 + 0.42)), "#c81f2b")
            T.texte("BLOOD", x0 + 0.95, y0 + 0.215, 0.23, "#ffffff"); T.texte("450 ml", x1 - 0.72, y0 + 0.215, 0.20, "#ffffff")
            T.texte("O+", x0 + 1.05, y0 + 1.36, 1.02, "#1b1c1f")
            cx, cy = x0 + 2.55, y0 + 1.42                                    # goutte
            r = 0.42
            g = np.minimum(T.disque(cx, cy + 0.12, r), T.poly([(cx, cy - 0.78), (cx + r * 0.90, cy - 0.04), (cx - r * 0.90, cy - 0.04)]))
            T.mettre(g, "#c81f2b"); T.mettre(T.disque(cx - 0.14, cy + 0.20, 0.10), "#f0a3a3", 0.9)
            rng = np.random.default_rng(4); x = x0 + 3.3
            while x < x1 - 0.18:                                             # code-barres
                w = rng.choice([1, 1, 2]) * T.px
                T.mettre(T.rect(x, y0 + 0.66, x + w, y0 + 1.72), "#1a1b1e", doux=0.05); x += w + rng.choice([1, 1, 2]) * T.px
            T.texte("07 341 26", x0 + 4.05, y0 + 1.96, 0.18, "#1a1b1e")
        o.plaque("blood_pack", C + n * xp, ex, haut, 2 * zi, 2 * yi, etiquette, rond=0.0)
        p = math.hypot(xp - xb, yo - yi)
        for q in (1, -1):                                                    # pans du haut et du bas
            v = haut * (yi - yo) * q + n * (xp - xb)                         # du bord vers le plat
            mil = C + haut * q * (yi + yo) / 2 + n * (xp + xb) / 2
            up = v / np.linalg.norm(v) * (-1 if q > 0 else 1)
            g = 0.6 / o.D
            a, b = zo - zi, 2 * zo
            m_ = [(a - g, -1), (b - a + g, -1), (b - a + g, 0), (b + g, p), (b + g, p + 1), (-g, p + 1), (-g, p), (a - g, 0)] if q < 0 else [(-g, -1), (b + g, -1), (b + g, 0), (b - a + g, p), (b - a + g, p + 1), (a - g, p + 1), (a - g, p), (-g, 0)]
            o.plaque("blood_pack", mil, ex, up, 2 * zo, p, lambda T: sang(T), masque=m_, rond=0.0)
        p2 = math.hypot(xp - xb, zo - zi)
        for q in (1, -1):                                                    # pans des côtés
            mil = C + ex * q * (zi + zo) / 2 + n * (xp + xb) / 2
            v = ex * q * (zo - zi) - n * (xp - xb)                           # du plat vers le bord
            dr = v / np.linalg.norm(v) * q
            g = 0.6 / o.D
            a, b = yo - yi, 2 * yo
            m_ = [(-1, a - g), (0, a - g), (p2, -g), (p2 + 1, -g), (p2 + 1, b + g), (p2, b + g), (0, b - a + g), (-1, b - a + g)] if q > 0 else [(-1, -g), (0, -g), (p2, a - g), (p2 + 1, a - g), (p2 + 1, b - a + g), (p2, b - a + g), (0, b + g), (-1, b + g)]
            o.plaque("blood_pack", mil, dr, haut, p2, 2 * yo, lambda T: sang(T), masque=m_, rond=0.0)

    # deux embouts : un tube plein de sang, un bouchon bleu
    for y, col, bou in ((7.75, "#b0101c", "#e8edf0"), (9.0, "#dfe9ed", "#1f63b5"), (10.25, "#dfe9ed", "#e8edf0")):
        t = lambda T, c=col: (plastique(T, c, 9, 0.4), T.mettre(np.abs(T.t / T.h_ - 0.3) * T.h_ - 0.05, "#ffffff", 0.35))
        b = lambda T, c=bou: (plastique(T, c, 9, 0.3), T.cotes("s", 1, 0.08))
        o.pave("blood_pack", (-0.14, y - 0.18, 4.6), (0.14, y + 0.18, 5.9), {"est": t, "ouest": t, "haut": t, "bas": t}, rond=0.06)
        o.pave("blood_pack", (-0.20, y - 0.25, 5.9), (0.20, y + 0.25, 6.7), {"tout": b}, rond=0.06)
    o.vides |= {"bone"}
    return o, {}


# ------------------------------------------------------------------------------------------------ AI-2
def ai2():
    """Boîtier de plastique orange : couvercle à croix en relief, compartiments garnis, seringues rouges."""
    o = Objet("ai2", base("ai2"), D=33)
    OR, SO = "#f0701a", "#c4530c"
    # tout l'os « medic » est tourné d'un demi-tour dans le modèle : boîte x -1.53..1.47, z -1.66..1.34, y 0..0.5 ; couvercle articulé à z = 1.34
    x0, x1, z0, z1 = -1.53, 1.47, -1.66, 1.34

    def flanc(T):
        plastique(T, OR, 3, 0.25); T.crasse(0.16, 4, bas=1.0)
        for x in np.arange(0.5, T.w - 0.3, 0.32): T.mettre(T.rect(x, T.h_ * 0.42, x + 0.11, T.h_ * 0.86, 0.05), SO, 0.55, haut=-0.03, rond=0.04)
    def avant(T):
        flanc(T)
        T.mettre(T.rect(T.w / 2 - 0.42, 0.0, T.w / 2 + 0.42, 0.26, 0.05), SO, haut=0.05, rond=0.05)
    def fond_(T):
        plastique(T, SO, 5, 0.1); T.mettre(np.abs(T.rect(0.25, 0.25, T.w - 0.25, T.h_ - 0.25, 0.2)) - 0.04, "#9d4007", 0.7, haut=-0.03)
        T.texte("AI-2", T.w / 2, T.h_ / 2, 0.42, "#9d4007"); T.crasse(0.25, 6)
    def bord(T): plastique(T, "#ff8a37", 7, 0.3)
    o.pave("medic", (x0, 0, z0), (x1, 0.46, z1), {"nord": avant, "sud": flanc, "est": flanc, "ouest": flanc, "bas": (fond_, {"D": 18})}, rond=0.07)
    e = 0.13                                                                  # bords du bac
    def dedans(T):
        T.fond("#2a2420"); T.grain(0.06, 6, 8, 3)
        cases = [(0.10, 0.10, 1.30, 0.98), (1.42, 0.10, 2.64, 0.98), (0.10, 1.10, 1.30, 1.66), (1.42, 1.10, 2.64, 1.66), (0.10, 1.78, 2.64, 2.64)]
        for (a, b, c, d) in cases: T.mettre(T.rect(a, b, c, d, 0.06), "#f7efe2", haut=-0.05, rond=0.05)
        # gélules, comprimés, pansements
        for i in range(5):
            y = 0.24 + 0.15 * i; T.mettre(T.trait(0.28, y, 1.12, y, 0.12), "#e9e4d6", haut=0.05, rond=0.05); T.mettre(T.trait(0.72, y, 1.12, y, 0.12), "#1f9a8c", haut=0.02)
        for i in range(4):
            for j in range(3): T.mettre(T.disque(1.62 + i * 0.27, 0.28 + j * 0.26, 0.105), "#ffffff" if (i + j) % 2 else "#e6b8c4", haut=0.05, rond=0.06)
        T.mettre(T.rect(0.20, 1.2, 1.2, 1.56, 0.05), "#0f8f5b", haut=0.05, rond=0.05); T.mettre(T.croix(0.70, 1.38, 0.13, 0.085), "#ffffff")
        T.mettre(T.rect(1.52, 1.2, 2.54, 1.56, 0.12), "#cfe7f2", haut=0.05, rond=0.06); T.mettre(T.rect(1.52, 1.2, 1.80, 1.56, 0.08), "#2468b4")
        for i, c in enumerate(("#c81f2b", "#e9e4d6", "#c81f2b")):
            y = 1.98 + 0.24 * i; T.mettre(T.trait(0.42, y, 2.30, y, 0.16), "#eef1f2", haut=0.07, rond=0.07); T.mettre(T.trait(0.42, y, 0.85, y, 0.17), c, haut=0.02); T.mettre(T.trait(1.9, y, 2.45, y, 0.05), "#aab2b8")
    o.pave("medic", (x0 + e, 0.06, z0 + e), (x1 - e, 0.10, z1 - e), {"haut": (dedans, {"ao": 0.0})}, rond=0.0)
    # parois intérieures et rebord
    par = lambda T: plastique(T, "#d8620f", 9, 0.1)
    for a, b, f in (((x0, 0.1, z0), (x0 + e, 0.46, z1), "est"), ((x1 - e, 0.1, z0), (x1, 0.46, z1), "ouest"), ((x0, 0.1, z0), (x1, 0.46, z0 + e), "sud"), ((x0, 0.1, z1 - e), (x1, 0.46, z1), "nord")):
        o.pave("medic", a, b, {f: (par, {"D": 18, "ao": 0.0}), "haut": (bord, {"ao": 0.0})}, rond=0.03)

    # seringue rangée dans le bac, celle de la main, et le capuchon qui tombe
    def ser(T): plastique(T, "#e9eef0", 10, 0.5); T.mettre(T.rect(T.w * 0.12, 0, T.w * 0.55, 9), "#c81f2b", 0.85)
    blanc = lambda T: plastique(T, "#dfe5e8", 10, 0.4)
    rouge = lambda T: (plastique(T, "#c81f2b", 11, 0.4), T.cotes("s", 1, 0.08))
    aig = lambda T: acier(T, "#cfd5da")
    for os_, dx, dy, dz in (("injector", 0, 0, 0), ("injector2", 1.24, 0, -2.74)):
        q = np.array([dx, dy, dz])
        o.pave(os_, np.array([-1.47, 0.06, 0.84]) + q, np.array([0.03, 0.44, 1.22]) + q, {"nord": ser, "sud": ser, "haut": ser, "bas": ser, "est": blanc, "ouest": blanc}, rond=0.07, cle=None)
        o.pave(os_, np.array([-1.84, 0.12, 0.91]) + q, np.array([-1.47, 0.38, 1.16]) + q, {"cotes": (blanc, {"cle": "col"}), "haut": (blanc, {"cle": "col2"}), "bas": (blanc, {"cle": "col2"})}, rond=0.05, ao=0.0)
        o.pave(os_, np.array([-2.72, 0.23, 1.01]) + q, np.array([-1.84, 0.27, 1.05]) + q, {"nord": (aig, {"cle": "aig"}), "sud": (aig, {"cle": "aig"}), "haut": (aig, {"cle": "aig"}), "bas": (aig, {"cle": "aig"})}, rond=0.0, ao=0.0)
    for os_, dx, dz in (("injector_cap", 0, 0), ("injector_cap3", 1.24, -2.74), ("injector_cap2", 1.24, -2.74)):
        q = np.array([dx, 0, dz])
        o.pave(os_, np.array([-2.84, 0.15, 0.93]) + q, np.array([-1.84, 0.35, 1.13]) + q, {"cotes": (rouge, {"cle": "cap" + "s"}), "haut": (rouge, {"cle": "caps"}), "bas": (rouge, {"cle": "caps"})}, rond=0.04, ao=0.0)

    # couvercle : même os que le couvercle d'avant, tourné d'un demi-tour (repère local : z 1.34 -> 4.34)
    def dessus(T):
        plastique(T, OR, 12, 0.28)
        T.mettre(np.abs(T.rect(0.16, 0.16, T.w - 0.16, T.h_ - 0.16, 0.22)) - 0.035, SO, 0.6, haut=-0.03)
        cx, cy = T.w / 2, 1.18
        T.mettre(T.disque(cx, cy, 0.90), "#fff6ec", haut=0.05, rond=0.07)
        T.mettre(T.disque(cx, cy, 0.79), "#c8161f", haut=-0.01)
        T.mettre(T.croix(cx, cy, 0.56, 0.38), "#ffffff", haut=0.03, rond=0.04)
        T.texte("AI-2", cx, 2.46, 0.46, "#fff3e6", haut_relief=0.02)
        T.crasse(0.12, 13); T.usure("#ffb27a", 0.5, 0.05, 14)
    def notice(T):
        plastique(T, SO, 15, 0.1)
        T.mettre(T.rect(0.25, 0.25, T.w - 0.25, T.h_ - 0.25, 0.08), "#f3eee1", haut=0.02, rond=0.03)
        T.texte("AI-2", 0.85, 0.52, 0.24, "#c4530c"); secours(T, T.w - 0.55, 0.52, 0.19, haut=0.0)
        for i, y in enumerate((0.98, 1.38, 1.78, 2.18, 2.52)):
            T.texte(str(i + 1), 0.45, y, 0.17, "#c4530c"); T.mettre(T.rect(0.66, y - 0.06, T.w - 0.42 - 0.25 * (i % 2), y - 0.01), "#4c4840", 0.8); T.mettre(T.rect(0.66, y + 0.06, T.w - 0.75, y + 0.11), "#4c4840", 0.55)
    fl = lambda T: (plastique(T, OR, 16, 0.25), T.mettre(T.rect(-1, T.h_ - 0.05, 9, T.h_ + 1), SO, 0.8))
    lo, hi = (-1.53, 0.5, 1.34), (1.47, 0.76, 4.34)
    # l'avant du couvercle est à z = 4.34 (repère local), donc « haut » de l'image du côté de la charnière
    o.pave("cap", lo, hi, {"haut": (dessus, {"tour": 2}), "cotes": fl, "bas": (notice, {"D": 24, "tour": 2, "ao": 0.0})}, rond=0.08)
    return o, dict(groupes=[("injector2", "injector_cap3", "injector_cap2")], ouvert="cap")
