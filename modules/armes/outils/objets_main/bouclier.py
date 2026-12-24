#!/usr/bin/env python3
"""Bouclier anti-flash : plaque pare-balles noire, vitre blindée, panneau de lampes, inscription blanche ; au dos, poignée, batterie et
sangles. Mêmes os ; la vitre se voit à travers du côté du joueur (une face dessinée d'un seul côté)."""
from atelier import *
from soins_1 import acier, cordura, passepoil, plastique
from soins_3 import reprendre

A_TAC = M.DEPOT / "modules/armes/src/client/resources/assets/heralisz_tactical"


def flash_shield():
    o = Objet("flash_shield", A_TAC / "geo_models/shield/flash_shield_geo.json", D=5.2)
    NO, GR = "#24272c", "#5d646c"
    ZA, ZB = -12.63, -11.41                                                  # devant, derrière
    X0, X1, Y0, Y1 = -18.22, 6.22, -20.09, 5.17                              # corps
    H0, H1, HH = -14.15, 2.15, 20.25                                         # tête
    V = (-11.7, -0.3, 8.03, 14.14)                                           # vitre
    os_ = "group15"

    def blindage(T, usure=True):
        plastique(T, NO, 3, 0.25, 0.06); P = T.P
        T.c *= (0.90 + 0.20 * bruit3(P, (0.10, 0.16, 0.10), 4, 4))[..., None]
        for k in range(5):                                                   # éraflures : longs traits clairs
            a = bruit3(P, (0.9, 0.05 + 0.02 * k, 0.9), 20 + k, 2); T.c = mel(T.c, hexa(GR), 0.35 * lisse(0.80, 0.86, a))
        if usure: T.c = mel(T.c, hexa("#7a6a4c"), 0.25 * lisse(0.55, 0.9, bruit3(P, 0.35, 9, 4)) * lisse(-8, -20, P[..., 1]))      # boue au pied

    def devant(T):
        blindage(T)
        for x in (1.1, T.w - 1.1):
            for y in (2.6, 9.4, 16.2, 23.0): T.vis(x, y, 0.42, "#8d949b")
        T.mettre(T.rect(0.6, 17.4, T.w - 0.6, 22.0, 0.3), "#15171a", 0.55)
        T.texte("POLICE", T.w / 2, 19.7, 2.9, "#eef0f1", etire=0.98, force=0.94)
        T.mettre(T.rect(2.6, 13.6, T.w - 2.6, 13.9), "#0f1113", 0.8, haut=-0.1)
    def dos(T):
        plastique(T, "#33373d", 5, 0.15, 0.06); T.ombre_bord(0.25, 1.0)
        for x in (3.2, 6.9, T.w - 6.9, T.w - 3.2):                          # rails à trous
            T.mettre(T.rect(x - 0.62, 0.4, x + 0.62, T.h_ - 0.6, 0.1), "#6d747b", haut=0.12, rond=0.12)
            for y in np.arange(1.4, T.h_ - 1.0, 1.9): T.mettre(T.disque(x, y, 0.26), "#1a1c1f", haut=-0.1, rond=0.1)
    mb = lambda w, h, s=1: [(2.44, -1), (w - 2.44, -1), (w - 2.44, 0), (w, 2.85), (w + 1, 2.85), (w + 1, h - 2.44), (w, h - 2.44), (w - 2.44, h), (w - 2.44, h + 1), (2.44, h + 1), (2.44, h), (0, h - 2.44), (-1, h - 2.44), (-1, 2.85), (0, 2.85), (2.44, 0)]
    w, h = X1 - X0, Y1 - Y0; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    o.plaque(os_, (cx, cy, ZA), (-1, 0, 0), (0, 1, 0), w, h, devant, masque=mb(w, h), rond=0.0)
    o.plaque(os_, (cx, cy, ZB), (1, 0, 0), (0, 1, 0), w, h, dos, masque=mb(w, h), rond=0.0, D=4.4)
    # tête : quatre panneaux autour de la vitre
    uni = lambda T: blindage(T, False)
    ud = lambda T: plastique(T, "#33373d", 6, 0.15, 0.06)
    c = 3.26
    for a, b, y0, y1, coin in ((H0, V[0], Y1, HH, "g"), (V[1], H1, Y1, HH, "d"), (V[0], V[1], V[3], HH, "h"), (V[0], V[1], Y1, V[2], "b")):
        ww, hh = b - a, y1 - y0
        for z, ex in ((ZA, -1.0), (ZB, 1.0)):
            m_ = None
            if coin in "gd":
                ext = (coin == "g") == (ex > 0)                              # bord extérieur à gauche de l'image ?
                m_ = [(-1, c), (0, c), (ww, c - ww), (ww + 1, c - ww), (ww + 1, hh + 1), (-1, hh + 1)] if ext else [(-1, c - ww), (0, c - ww), (ww, c), (ww + 1, c), (ww + 1, hh + 1), (-1, hh + 1)]
            elif coin == "h":
                k = c - (V[0] - H0); m_ = [(-1, k), (0, k), (k, 0), (k, -1), (ww - k, -1), (ww - k, 0), (ww, k), (ww + 1, k), (ww + 1, hh + 1), (-1, hh + 1)]
            o.plaque(os_, ((a + b) / 2, (y0 + y1) / 2, z), (ex, 0, 0), (0, 1, 0), ww, hh, uni if z == ZA else ud, masque=m_, rond=0.0, D=5.2 if z == ZA else 4.4)
    # jonc de caoutchouc tout autour
    def jonc(T): plastique(T, "#101215", 7, 0.3, 0.05); T.ombre_bord(0.25, 0.12)
    pts = [(X1, Y0 + 2.44), (X1, Y1 - 2.85), (X1 - 2.44, Y1), (H1, Y1), (H1, HH - c), (H1 - c, HH), (H0 + c, HH), (H0, HH - c), (H0, Y1), (X0 + 2.44, Y1), (X0, Y1 - 2.85), (X0, Y0 + 2.44), (X0 + 2.44, Y0), (X1 - 2.44, Y0)]
    e = 0.34
    for i in range(len(pts)):
        a, b = np.array(pts[i], float), np.array(pts[(i + 1) % len(pts)], float); d = b - a; L = np.linalg.norm(d); d /= L; n = np.array([d[1], -d[0]]); m = (a + b) / 2
        ex, ey = np.array([d[0], d[1], 0]), np.array([n[0], n[1], 0]); C = np.array([m[0], m[1], (ZA + ZB) / 2]); t = (ZB - ZA) / 2 + e
        k = dict(cle="jonc", ao=0.3, D=3.0, rond=0.0)
        o.plaque("group17", C + ey * e, np.cross(np.array([0, 0, 1.0]), ey), (0, 0, 1), L + e, 2 * t, jonc, **k)                                   # tranche
        for s in (1, -1): o.plaque("group17", C + np.array([0, 0, s * t]), ex * s, ey, L + e, 2 * e, jonc, **{**k, "cle": "jonc2"})  # deux lèvres
        o.plaque("group17", C - ey * e, np.cross(np.array([0, 0, 1.0]), -ey), (0, 0, 1), L, 2 * t, jonc, **k)
    # cadre de la vitre, vissé, et vitre vue de devant
    def cadre(T): acier(T, "#7f878f", 8, 0.05); T.ombre_bord(0.20, 0.12)
    def cadre_v(T):
        cadre(T); n = max(2, int(T.w / 2.4))
        for i in range(n): T.vis((i + 0.5) * T.w / n, T.h_ / 2, 0.24, "#c3c9cf")
    f = 0.72
    for a, b, y0, y1, hz in ((V[0] - f, V[1] + f, V[3], V[3] + f, 1), (V[0] - f, V[1] + f, V[2] - f, V[2], 1), (V[0] - f, V[0], V[2], V[3], 0), (V[1], V[1] + f, V[2], V[3], 0)):
        p = (cadre_v, {"D": 9, "tour": 0 if hz else 1})
        o.pave("group7", (a, y0, ZA - 0.42), (b, y1, ZA), {"nord": p, "haut": (cadre, {"D": 5}), "bas": (cadre, {"D": 5}), "est": (cadre, {"D": 5}), "ouest": (cadre, {"D": 5})}, rond=0.12)
        o.pave("group2", (a, y0, ZB), (b, y1, ZB + 0.42), {"sud": p, "haut": (cadre, {"D": 5}), "bas": (cadre, {"D": 5}), "est": (cadre, {"D": 5}), "ouest": (cadre, {"D": 5})}, rond=0.12)
    # tranche de la plaque dans l'ouverture (l'épaisseur du blindage)
    tr = lambda T: (plastique(T, "#1a1c20", 9, 0.2), T.ombre_bord(0.2, 0.3))
    o.pave("group2", (V[0], V[3], ZA), (V[1], V[3] + 0.01, ZB), {"bas": (tr, {"D": 4})}); o.pave("group2", (V[0], V[2] - 0.01, ZA), (V[1], V[2], ZB), {"haut": (tr, {"D": 4})})
    o.pave("group2", (V[0] - 0.01, V[2], ZA), (V[0], V[3], ZB), {"est": (tr, {"D": 4})}); o.pave("group2", (V[1], V[2], ZA), (V[1] + 0.01, V[3], ZB), {"ouest": (tr, {"D": 4})})
    def verre(T):
        T.c = mel(hexa("#27333c"), hexa("#5f7a8a"), lisse(T.h_, 0, T.t)); T.b[:] = 0.4
        for x0, l in ((2.6, 0.8), (4.3, 0.25)): T.c = mel(T.c, hexa("#c9dde6"), 0.42 * np.clip(1 - np.abs(T.s - T.t * 0.5 - x0) / l, 0, 1))
        T.ombre_bord(0.35, 0.5)
    o.plaque("group9", ((V[0] + V[1]) / 2, (V[2] + V[3]) / 2, -12.22), (-1, 0, 0), (0, 1, 0), V[1] - V[0], V[3] - V[2], verre, rond=0.0, ao=0.0, D=4.5)

    # panneau de lampes
    def lampes(T):
        plastique(T, "#17191c", 10, 0.3); T.mettre(T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35, 0.25), "#0d0f11", haut=-0.15, rond=0.15)
        n, m = 7, 4
        for i in range(n):
            for j in range(m):
                x, y = 0.95 + (T.w - 1.9) * (i + 0.5) / n, 0.75 + (T.h_ - 1.5) * (j + 0.5) / m
                T.mettre(T.rect(x - 0.72, y - 0.62, x + 0.72, y + 0.62, 0.14), "#3a4046", haut=0.05, rond=0.08)
                T.mettre(T.rect(x - 0.56, y - 0.47, x + 0.56, y + 0.47, 0.10), "#dff3ff", haut=0.03); T.mettre(T.disque(x, y, 0.26), "#ffffff")
                T.g = np.maximum(T.g, 0.6 * T.m(T.rect(x - 0.56, y - 0.47, x + 0.56, y + 0.47, 0.10)))
    bo = lambda T: (plastique(T, "#17191c", 11, 0.3), T.ombre_bord(0.2, 0.2))
    o.pave("group7", (-12.93, -6.24, -14.1), (0.93, 1.91, ZA), {"nord": (lampes, {"D": 7}), "haut": bo, "bas": bo, "est": bo, "ouest": bo}, rond=0.2)
    # derrière : poignée d'origine, boîtier de batterie, pochette, câble
    reprendre(o, "grip", lambda i: ("caout", lambda T: (plastique(T, "#15171a", 12, 0.35), T.cotes("s", 1, 0.10))) if i == 1 else ("met", lambda T: acier(T, "#8b9299", 13, 0.05)), D=6)
    def batterie(T):
        plastique(T, "#e0b41f", 14, 0.25); T.mettre(np.abs(T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.3, 0.2)) - 0.12, "#1a1b1e")
        e_ = [(T.w / 2 + 0.35, 1.0), (T.w / 2 - 0.75, T.h_ / 2 + 0.25), (T.w / 2 - 0.05, T.h_ / 2 + 0.25), (T.w / 2 - 0.35, T.h_ - 1.0), (T.w / 2 + 0.75, T.h_ / 2 - 0.25), (T.w / 2 + 0.05, T.h_ / 2 - 0.25)]
        T.mettre(T.poly(e_), "#1a1b1e")
    bat = lambda T: (plastique(T, "#b98f12", 15, 0.2), T.ombre_bord(0.2, 0.2))
    o.pave("group2", (-1.11, -2.57, ZB), (2.96, 3.14, -9.37), {"sud": (batterie, {"D": 8}), "haut": bat, "bas": bat, "est": bat, "ouest": bat}, rond=0.25)
    def poch(T): cordura(T, "#3f4437", 16, 0.10); passepoil(T, 0.4, "#1b1d1a"); T.sangle(T.w / 2 - 0.7, 0, T.w / 2 + 0.7, T.h_ * 0.62, "#23261f", 0.15); T.boucle(T.w / 2, T.h_ * 0.55, 2.0, 1.7, horiz=False)
    pc = lambda T: (cordura(T, "#3f4437", 17, 0.05), T.ombre_bord(0.2, 0.3))
    o.pave("group2", (-10.08, -13.57, ZB), (-1.92, -5.0, -9.6), {"sud": (poch, {"D": 6}), "haut": pc, "bas": pc, "est": pc, "ouest": pc}, rond=0.3)
    # pied métallique
    pied = lambda T: acier(T, "#8b9299", 18, 0.05)
    o.pave("group8", (-7.63, -20.9, -13.3), (-4.37, -20.0, -10.5), {"tout": (pied, {"D": 4})}, rond=0.2)
    o.vides |= {"group3", "group4", "group5", "group6", "group10", "group11", "group12", "group13", "group14", "group19", "group20", "group21", "group23", "group24", "group"}
    return o, {}
