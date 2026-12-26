#!/usr/bin/env python3
"""Soins, troisième partie : les deux trousses de chirurgie (CMS souple rouge, Surv12 mallette noire). Outils : pavés d'avant, repeints."""
from atelier import *
from soins_1 import base, cordura, passepoil, croix_med, acier, plastique, secours
from soins_2 import texte_autour


def reprendre(o, os_, peintre, garde=None, D=None, **opt):
    """Garde les pavés d'un os (places, angles) et repeint chaque face ; faces de même taille partagées."""
    b = o.m0.os[os_]
    for i, c in enumerate(b.get("cubes") or []):
        if garde and not garde(i): continue
        a, s, d = np.array(c["origin"], float), np.array(c["size"], float), float(c.get("inflate", 0) or 0)
        lo = np.array([-(a[0] + s[0]) - d, a[1] - d, a[2] - d]); hi = np.array([-a[0] + d, a[1] + s[1] + d, a[2] + s[2] + d])
        p = peintre(i) if peintre.__code__.co_argcount == 1 else peintre
        rot = piv = None
        if c.get("rotation"):
            rot = M.rot_bedrock(c["rotation"]); piv = M.vu(c.get("pivot", [0, 0, 0]))
        ent = o.pave(os_, lo, hi, {"tout": (p[1], {"cle": p[0], "ao": 0.35})}, rot=rot, pivot=piv, D=D, **opt)
        for f in ent.values():                                          # petites faces : une image par matière et par taille
            f.cle = (p[0], round(f.w, 1), round(f.h, 1))


def inox(T): acier(T, "#c9d0d6", 81, 0.05); T.b[:] = 0.5; T.ombre_bord(0.18, 0.06)
def noir(T): plastique(T, "#1f2126", 82, 0.35); T.ombre_bord(0.12, 0.06)
def blanc(T): plastique(T, "#eef0ee", 83, 0.3); T.ombre_bord(0.14, 0.08)
def bleu(T): plastique(T, "#2468b4", 84, 0.35); T.ombre_bord(0.14, 0.08)


def outils(o, suf):
    """Grands ciseaux à manche noir, petits ciseaux en inox, agrafeuse blanche et bleue."""
    a, b, c, d, e, f, g, h = suf
    if a: reprendre(o, a, lambda i: ("noir", noir), D=10)
    reprendre(o, b, lambda i: ("inox", inox) if i < 5 else ("noir", noir), D=12, rond=0.03)
    reprendre(o, c, lambda i: ("inox", inox) if i in (3, 4, 5, 6) else ("noir", noir), D=12, rond=0.03)
    if d: reprendre(o, d, lambda i: ("inox", inox), D=10)
    reprendre(o, e, lambda i: ("inox", inox), D=12, rond=0.03)
    reprendre(o, f, lambda i: ("inox", inox), D=12, rond=0.03)
    reprendre(o, g, lambda i: ("bleu", bleu) if i in (0, 1) else ("blanc", blanc), D=12, rond=0.05)
    reprendre(o, h, lambda i: ("blanc", blanc), D=12, rond=0.05)


def cms():
    """Trousse de chirurgie souple : cordura rouge, biais noir, rabat à deux sangles, écusson blanc CMS."""
    o = Objet("cms", base("cms"), D=16)
    R, N = "#b4191c", "#191a1d"

    def flanc(T): cordura(T, R, 3, 0.07); passepoil(T, 0.26, N); T.crasse(0.16, 4, bas=0.8)
    def dos(T):
        flanc(T)
        for x in (1.7, T.w - 1.7):
            T.sangle(x - 0.42, 0.5, x + 0.42, T.h_ - 0.5, N, 0.08); T.vis(x, T.h_ - 1.0, 0.17, "#8d9299"); T.vis(x, 1.0, 0.17, "#8d9299")
    def bout(T):
        flanc(T); T.sangle(T.w / 2 - 0.32, 0.4, T.w / 2 + 0.32, T.h_ - 0.9, N, 0.08); T.boucle(T.w / 2, T.h_ - 1.35, 0.95, 0.75, "#101113", "#5a5e65", horiz=False)
    def dedans(T): T.fond("#2b2e33"); T.grain(0.06, 6, 5, 3); T.trame(0.05); T.ombre_bord(0.4, 0.8)
    inn = (dedans, {"D": 9, "ao": 0.0})
    # corps : quatre parois et un fond (l'os reste creux : les outils sont dedans)
    o.pave("cms", (0.5, 5.5, -4), (1, 10, 4), {"est": dos, "ouest": inn, "nord": None}, rond=0.2)
    o.pave("cms", (-1, 5.5, -4), (-0.5, 10, 4), {"ouest": (flanc, {"ao": 0.3}), "est": inn}, rond=0.2)
    o.pave("cms", (-1, 5.5, -4), (1, 5.75, 4), {"bas": (flanc, {"D": 10}), "haut": inn}, rond=0.2)
    o.pave("cms", (-1, 5.5, -4), (1, 10, -3.5), {"nord": bout, "sud": inn}, rond=0.2)
    o.pave("cms", (-1, 5.5, 3.5), (1, 10, 4), {"sud": bout, "nord": inn}, rond=0.2)
    def tranche(T): T.fond(N); T.grain(0.05, 6, 6, 2)
    for a, b in (((0.5, 9.99, -4), (1, 10, 4)), ((-1, 9.99, -4), (-0.5, 10, 4)), ((-0.5, 9.99, -4), (0.5, 10, -3.5)), ((-0.5, 9.99, 3.5), (0.5, 10, 4))):
        o.pave("cms", a, b, {"haut": (tranche, {"D": 6, "ao": 0.0})}, rond=0.0)

    # couvercle du dessus et rabat
    def dessus(T): cordura(T, R, 7, 0.06); passepoil(T, 0.24, N, "gd"); T.ombre_bord(0.08, 0.2)
    def bordl(T): cordura(T, N, 8)
    def sous(T): T.fond("#8f1719"); T.grain(0.06, 6, 9, 3); T.trame(0.05); passepoil(T, 0.2, N)
    o.pave("lid", (-1, 10, -4), (1, 10.375, 4), {"haut": dessus, "cotes": (bordl, {"D": 8}), "bas": (sous, {"D": 9, "ao": 0.0})}, rond=0.16)

    def rabat(T):
        cordura(T, R, 10, 0.08); passepoil(T, 0.24, N)
        cx = T.w / 2
        T.mettre(T.rect(cx - 2.15, 0.62, cx + 2.15, 2.52, 0.14), "#f3f1ea", haut=0.05, rond=0.05)
        T.couture([(cx - 2.03, 0.74), (cx + 2.03, 0.74), (cx + 2.03, 2.40), (cx - 2.03, 2.40)], "#a9a596", ferme=True, pas=0.2)
        secours(T, cx - 1.36, 1.57, 0.62, "#c81f2b", haut=0.02)
        T.texte("CMS", cx + 0.55, 1.36, 0.80, "#c81f2b"); T.texte("SURGERY KIT", cx + 0.55, 2.10, 0.25, "#26282c")
        for x in (1.0, T.w - 1.0):
            T.sangle(x - 0.30, 0.05, x + 0.30, T.h_ - 0.35, N, 0.07); T.boucle(x, T.h_ - 0.72, 0.86, 0.66, "#101113", "#5a5e65", horiz=False)
        T.crasse(0.12, 11, bas=0.8)
    def sousr(T):
        sous(T)
        for x in (1.6, 4.0, 6.4): T.mettre(T.rect(x - 0.95, 0.5, x + 0.95, 2.8, 0.1), "#34373d", haut=0.05, rond=0.05); T.sangle(x - 0.95, 0.8, x + 0.95, 1.05, "#4a4e55", 0.03)
    o.pave("lid2", (-1.375, 7, -4), (-1, 10.375, 4), {"ouest": rabat, "est": (sousr, {"D": 10, "ao": 0.0}), "haut": dessus, "bas": (bordl, {"D": 8}), "nord": (bordl, {"D": 8}), "sud": (bordl, {"D": 8})}, rond=0.14)
    outils(o, ("prop_scissors_bandage3", "scissor_bandage_big2", "scissor_bandage_small3", "prop_scissors_damage2", "scissors_damage_big2", "scissors_damage_small2", "stitcher_main2", "stitcher_trigger2"))
    outils(o, ("prop_scissors_bandage2", "scissor_bandage_big3", "scissor_bandage_small2", "prop_scissors_damage", "scissors_damage_big", "scissors_damage_small", "stitcher_main", "stitcher_trigger"))
    dr = tuple(o.m0.descendants("props"))
    return o, dict(groupes=[dr, tuple(o.m0.descendants("props2"))])


def surv12():
    """Mallette de chirurgie de campagne : polymère noir nervuré, sangles kaki, écusson blanc SURV12, poignée."""
    o = Objet("surv12", base("surv12"), D=12.5, taille=(256, 256))
    NO, KA = "#2b2e33", "#7c7650"

    def coque(T, g=3, rel=True):
        plastique(T, NO, g, 0.22, 0.05); T.c *= (0.94 + 0.12 * bruit3(T.P, 14, g + 2, 2))[..., None]
    def cadre(T, e=0.35):
        T.mettre(np.abs(T.rect(e, e, T.w - e, T.h_ - e, 0.25)) - 0.05, "#15171a", 0.9, haut=-0.05, rond=0.04)
    def sangle_v(T): T.fond(KA); T.cotes("t" if T.h_ > T.w else "s", 1, 0.09); T.grain(0.06, 6, 11, 2); T.ombre_bord(0.18, 0.08, "gd" if T.h_ > T.w else "hb")
    # dos : coque, nervures MOLLE
    def dos(T):
        coque(T, 4); cadre(T)
        for y in (0.75, 2.05, 3.35):
            T.sangle(2.9, y - 0.32, T.w - 2.9, y + 0.32, "#4d5058", 0.07)
            for x in np.arange(3.4, T.w - 2.9, 1.04): T.couture([(x, y - 0.3), (x, y + 0.3)], "#a7abb3", pas=0.18)
        T.usure("#5b6068", 0.5, 0.12, 12)
    def mousse(T):                                                          # fond de la mallette : mousse découpée
        T.fond("#34373d"); T.grain(0.10, 9, 13, 3); T.trame(0.05); T.ombre_bord(0.35, 0.5)
        for (a, b, c, d) in ((0.7, 0.5, 5.4, 1.9), (0.7, 2.3, 5.4, 4.0), (6.4, 0.6, 11.2, 3.9)): T.mettre(T.rect(a, b, c, d, 0.25), "#1c1e22", haut=-0.12, rond=0.12)
    cot = lambda T: (coque(T, 6), T.usure("#5b6068", 0.5, 0.10, 14))
    o.pave("bag_back2", (-6, 0, 0.5), (6, 4.5, 1), {"sud": dos, "nord": (mousse, {"D": 9, "ao": 0.0}), "est": cot, "ouest": cot}, rond=0.14)
    for x in (-4.75, 3.75):
        o.pave("bag_back2", (x, -0.125, 0.5), (x + 1, 4.5, 1.125), {"sud": sangle_v, "est": (sangle_v, {"cle": "se"}), "ouest": (sangle_v, {"cle": "se"})}, rond=0.0)
    # deux bretelles de portage au dos
    for x in (-2.75, 1.75):
        o.pave("bag_back2", (x, 0.25, 1), (x + 1, 4.5, 1.25), {"sud": (lambda T: (T.fond("#1b1d21"), T.cotes("t", 1, 0.10), T.vis(T.w / 2, 0.5, 0.2), T.vis(T.w / 2, T.h_ - 0.5, 0.2)), {"cle": "br"}), "est": (sangle_v, {"cle": "be", "D": 8}), "ouest": (sangle_v, {"cle": "be", "D": 8}), "haut": (sangle_v, {"cle": "bh", "D": 8}), "bas": (sangle_v, {"cle": "bh", "D": 8})}, rond=0.08)

    # dessus et poignée
    def dessus(T): coque(T, 7); cadre(T, 0.22); T.usure("#5b6068", 0.5, 0.12, 15)
    o.pave("bag_top", (-6, 4.5, -0.5), (6, 5, 1), {"haut": dessus, "sud": cot, "nord": (cot, {"D": 7, "ao": 0.0}), "est": cot, "ouest": cot, "bas": (cot, {"D": 6, "ao": 0.0})}, rond=0.14)
    for x in (-4.75, 3.75):
        o.pave("bag_top", (x, 4.5, -0.5), (x + 1, 5.125, 1.125), {"haut": (sangle_v, {"cle": "sh"}), "sud": (sangle_v, {"cle": "ss"}), "est": (sangle_v, {"cle": "sc"}), "ouest": (sangle_v, {"cle": "sc"})}, rond=0.0)
    def poi(T): plastique(T, "#17181b", 16, 0.35); T.ombre_bord(0.15, 0.1)
    def poig(T): poi(T); [T.mettre(T.rect(x, 0.1, x + 0.16, T.h_ - 0.1, 0.05), "#0b0c0d", 0.8, haut=-0.04, rond=0.03) for x in np.arange(0.9, T.w - 0.9, 0.36)]
    for x in (-2, 1.6):
        o.pave("bag_top", (x, 5, -0.4), (x + 0.4, 5.75, 0.4), {"cotes": (poi, {"cle": "pm"})}, rond=0.08)
    o.pave("bag_top", (-2, 5.75, -0.42), (2, 6.1, 0.42), {"haut": poig, "bas": (poi, {"D": 8}), "nord": poig, "sud": poig, "est": (poi, {"cle": "pe"}), "ouest": (poi, {"cle": "pe"})}, rond=0.12)

    # façade qui s'ouvre
    def facade(T):
        coque(T, 8); cadre(T, 0.30)
        T.usure("#5b6068", 0.5, 0.12, 17)
    def interieur(T):
        T.fond("#1f2126"); T.grain(0.08, 8, 18, 3); T.ombre_bord(0.35, 0.4)
        T.mettre(T.rect(3.2, 0.6, 8.8, 3.3, 0.1), "#efece2", haut=0.03, rond=0.04); T.mettre(T.rect(3.2, 0.6, 8.8, 1.15, 0.1), "#c81f2b"); T.texte("SURV12", 6.0, 0.88, 0.30, "#ffffff")
        for i, y in enumerate((1.5, 1.9, 2.3, 2.7)): T.mettre(T.rect(3.6, y, 8.4 - 0.7 * (i % 2), y + 0.10), "#6d6f73", 0.8)
    o.pave("bag_front2", (-6, 1, -1), (6, 5, -0.5), {"nord": facade, "sud": (interieur, {"D": 8, "ao": 0.0}), "est": cot, "ouest": cot, "haut": dessus, "bas": (cot, {"D": 7})}, rond=0.14)
    def ecusson(T):
        T.fond("#f3f1ea"); T.grain(0.03, 6, 19, 2); T.h += 0.02
        T.mettre(np.abs(T.rect(0.09, 0.09, T.w - 0.09, T.h_ - 0.09, 0.08)) - 0.035, "#c81f2b")
        secours(T, 0.92, T.h_ / 2, 0.56, "#c81f2b", haut=0.02)
        T.texte("SURV12", T.w / 2 + 0.72, T.h_ / 2 - 0.16, 0.66, "#1b1d21"); T.texte("FIELD SURGERY", T.w / 2 + 0.72, T.h_ - 0.33, 0.21, "#c81f2b")
    o.pave("bag_front2", (-3, 2.1, -1.08), (3, 3.7, -1), {"nord": (ecusson, {"D": 14})}, rond=0.05)
    for x in (-4.75, 3.75):
        o.pave("bag_front2", (x, 2.5, -1.125), (x + 1, 5.125, -0.5), {"nord": (sangle_v, {"cle": "sf"}), "est": (sangle_v, {"cle": "sfc", "D": 8}), "ouest": (sangle_v, {"cle": "sfc", "D": 8}), "haut": (sangle_v, {"cle": "sfh", "D": 8})}, rond=0.0)
    # boucles
    def bcl(T):
        acier(T, "#a4abb2", 20, 0.06); T.b[:] = 0.6; T.ombre_bord(0.22, 0.10)                        # grenouillère en acier
        T.mettre(T.rect(0.20, 0.20, T.w - 0.20, 0.40, 0.05), "#1a1b1e", haut=-0.06, rond=0.04)
        T.mettre(T.rect(0.24, 0.62, T.w - 0.24, T.h_ - 0.20, 0.10), "#c3c9cf", haut=0.08, rond=0.08, brillant=0.7)
        for x in (0.30, T.w - 0.30): T.vis(x, 0.52, 0.07, "#6d7278")
        T.mettre(T.rect(0.42, T.h_ - 0.52, T.w - 0.42, T.h_ - 0.40, 0.03), "#5e646b", 0.9, haut=-0.04, rond=0.03)
    bn = lambda T: acier(T, "#8b9299", 21, 0.06)
    for os_, x in (("bone4", 3.62), ("bone5", -4.88)):
        o.pave(os_, (x, 0.75, -1.31), (x + 1.26, 2.5, -1), {"nord": (bcl, {"cle": "bcl"}), "sud": (bn, {"cle": "bc3", "D": 7, "ao": 0.0}), "est": (bn, {"cle": "bc1", "D": 8}), "ouest": (bn, {"cle": "bc1", "D": 8}), "haut": (bn, {"cle": "bc2", "D": 8}), "bas": (bn, {"cle": "bc2", "D": 8})}, rond=0.06)
    # bas de la mallette et volet intérieur
    o.pave("bag_down", (-6, 0, 0), (6, 0.5, 0.5), {"bas": (cot, {"D": 7}), "nord": (cot, {"D": 7, "ao": 0.4}), "haut": (cot, {"D": 5, "ao": 0.0}), "est": cot, "ouest": cot}, rond=0.08)
    for x in (-4.75, 3.75):
        o.pave("bag_down", (x, -0.125, 0), (x + 1, 0, 0.5), {"bas": (sangle_v, {"cle": "sd", "D": 8}), "est": (sangle_v, {"cle": "sdc", "D": 6}), "ouest": (sangle_v, {"cle": "sdc", "D": 6})}, rond=0.0)
    def paroi(T): coque(T, 25); T.ombre_bord(0.18, 0.12)                       # bouts du bac : la mallette ne se voit plus à travers
    for a, b in ((-6.0, -5.6), (5.6, 6.0)):
        o.pave("bag_down", (a, 0.5, 0), (b, 4.5, 0.5), {"est": (paroi, {"cle": "paroi", "D": 9, "ao": 0.3}), "ouest": (paroi, {"cle": "paroi", "D": 9, "ao": 0.3}), "nord": (paroi, {"cle": "paroi2", "D": 9, "ao": 0.0})}, rond=0.05)
    def volet(T): coque(T, 22); cadre(T, 0.22); T.usure("#5b6068", 0.5, 0.10, 23)
    def filet(T):
        T.fond("#1f2126"); T.grain(0.08, 8, 24, 3); T.ombre_bord(0.35, 0.4)
        for x0, w, c, t in ((0.8, 2.6, "#efece2", None), (3.8, 1.9, "#c8d9e2", None), (6.2, 2.4, "#efece2", None), (9.1, 2.0, "#d9822b", None)):
            T.mettre(T.rect(x0, 0.8, x0 + w, 3.3, 0.15), c, haut=0.12, rond=0.15); secours(T, x0 + w / 2, 1.75, 0.52, "#c81f2b" if c != "#c8d9e2" else "#0f8f5b", haut=0.02)
        T.sangle(0.3, 2.55, T.w - 0.3, 2.95, "#4a4e55", 0.05)
    o.pave("bag_inside", (-6, 0, -0.5), (6, 4, 0), {"nord": volet, "sud": (filet, {"D": 8, "ao": 0.0}), "est": cot, "ouest": cot, "haut": (cot, {"D": 6}), "bas": (cot, {"D": 6})}, rond=0.12)
    for os_, x in (("bone2", 3.75), ("bone3", -4.75)):
        o.pave(os_, (x, -0.125, -0.625), (x + 1, 1, 0), {"nord": (sangle_v, {"cle": "sb"}), "est": (sangle_v, {"cle": "sbc", "D": 8}), "ouest": (sangle_v, {"cle": "sbc", "D": 8}), "bas": (sangle_v, {"cle": "sbd", "D": 8}), "haut": (sangle_v, {"cle": "sbd", "D": 8})}, rond=0.0)
    outils(o, ("prop_scissors_bandage", "scissor_bandage_big", "scissor_bandage_small", "prop_scissors_damage", "scissors_damage_big", "scissors_damage_small", "stitcher_main", "stitcher_trigger"))
    outils(o, ("prop_scissors_bandage2", "scissor_bandage_big2", "scissor_bandage_small2", "prop_scissors_damage2", "scissors_damage_big2", "scissors_damage_small2", "stitcher_main2", "stitcher_trigger2"))
    return o, dict(groupes=[tuple(o.m0.descendants("props")), tuple(o.m0.descendants("gun_and_righthand"))])
