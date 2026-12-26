#!/usr/bin/env python3
"""Soins, deuxième partie : ibuprofène, amoxicilline, vaseline, étoile d'or, lait concentré, trousses CMS et Surv12."""
from atelier import *
from soins_1 import base, cordura, passepoil, gaze, spirale, croix_med, acier, plastique, bois, rouleau_droit


# ------------------------------------------------------------------------------------------------ ibuprofène
def ibuprofen():
    """Flacon blanc à bouchon orange, étiquette orange franche."""
    o = Objet("ibuprofen", base("ibuprofen"), D=26, taille=(128, 128))
    C = (0, 0, 0.0336); OR = "#f2661a"; N = 12

    def corps(T, i, k):
        plastique(T, "#f3f2ed", 3, 0.35, 0.015)
        y = T.z                                                            # hauteur réelle
        if i != 1: return
        # étiquette : bandeau orange, texte, comprimé
        R = 0.86
        a = T.ang * R
        T.mettre(np.abs(y - 1.86) - 1.13, "#ffffff")
        T.mettre(np.abs(y - 2.45) - 0.54, OR)
        T.mettre(np.abs(y - 0.93) - 0.14, "#2a2d33")
        for c in (0.0, math.pi):
            x = ((T.ang - c + math.pi) % (2 * math.pi) - math.pi) * R
            texte_autour(T, "IBU", x, 2.99 - y, 0.54, 0.50, "#ffffff")
            texte_autour(T, "400 mg", x, 2.99 - y, 1.55, 0.36, "#2a2d33", etire=0.88)
    # corps, épaule, col
    prof = [(0.46, 3.96), (0.46, 3.70), (0.90, 3.16), (0.90, 0.335)]
    def paint(T, i, k):
        if i == 2:
            corps(T, 1, k)
        else:
            plastique(T, "#f3f2ed", 3, 0.35, 0.015)
            if i == 1: T.mettre(np.abs(T.t - T.h_ * 0.9) - 0.03, "#cfccc2", 0.8)
    o.tour("medic", C, (0, 1, 0), prof, N, paint, fin_bas=lambda T: (plastique(T, "#d9d6cc", 4, 0.1), T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 0.55)) - 0.03, "#b5b1a4")), avant=(0, 0, 1))

    def cap(T, i, k):
        plastique(T, OR, 5, 0.3); q = np.floor(T.s * T.D / 1.5).astype(int) & 1
        if i == 1: T.c *= np.where(q, 1.0, 0.80)[..., None]
    def des(T):
        plastique(T, "#ff7a2e", 6, 0.25); r = T.w / 2
        T.mettre(np.abs(T.disque(r, r, 0.40)) - 0.03, "#c94c08", haut=-0.02)
        for a in (0, math.pi):                                            # flèches « appuyer et tourner »
            x, y = r + 0.22 * math.cos(a), r + 0.22 * math.sin(a)
            T.mettre(T.poly([(x - 0.09, y - 0.07), (x + 0.09, y - 0.07), (x, y + 0.10)]) if a == 0 else T.poly([(x - 0.09, y + 0.07), (x + 0.09, y + 0.07), (x, y - 0.10)]), "#ffffff")
    for os_ in ("cap", "cap2"):
        o.tour(os_, C, (0, 1, 0), [(0.58, 4.53), (0.58, 4.0)], N, lambda T, i, k: cap(T, 1, k), fin_haut=des, fin_bas=(lambda T: plastique(T, "#8f3606", 7, 0.1)) if os_ == "cap2" else None, avant=(0, 0, 1))
    pil = lambda T: (plastique(T, "#fbf6ee", 8, 0.3), T.mettre(np.where(True, T.s - T.w / 2, 0), OR))
    o.pave("pill", (-0.3, 1.78, -0.12), (0.3, 1.98, 0.12), {"tout": (pil, {"cle": "pil"})}, rond=0.08)
    return o, dict(groupes=[("cap2", "pill")])


def texte_autour(T, txt, x, y, cy, haut, coul, police=GRAS, etire=1.0, force=1.0):
    """Texte sur une surface tournée : x (arc) centré sur 0, y vers le bas ; dessiné dans une image puis lu point par point."""
    k = 64
    ft = ImageFont.truetype(police, int(round(haut * k / 0.70)))
    bb = ft.getbbox(txt); w, h = bb[2] - bb[0] + 8, bb[3] - bb[1] + 8
    im = Image.new("L", (w, h), 0); ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), txt, font=ft, fill=255)
    A = np.asarray(im, float) / 255
    u = x / etire * k + w / 2; v = (y - cy) * k + h / 2
    ok = (u >= 0) & (u < w - 1) & (v >= 0) & (v < h - 1)
    ui, vi = np.clip(u.astype(int), 0, w - 1), np.clip(v.astype(int), 0, h - 1)
    q = np.where(ok, A[vi, ui], 0) * force
    T.c = mel(T.c, hexa(coul), q)
    return q


# ------------------------------------------------------------------------------------------------ amoxicilline
def gelule(T, cx, cy, L, r, c1, c2, horiz=True):
    d = T.trait(cx - L / 2 + r, cy, cx + L / 2 - r, cy, 2 * r) if horiz else T.trait(cx, cy - L / 2 + r, cx, cy + L / 2 - r, 2 * r)
    T.mettre(d, c1, haut=0.06, rond=r); q = (T.s - cx) if horiz else (T.t - cy)
    T.mettre(np.maximum(d, -q), c2)
    e = (T.t - cy + r * 0.45) if horiz else (T.s - cx + r * 0.45)
    T.mettre(np.maximum(d + r * 0.35, np.abs(e) - r * 0.16), "#ffffff", 0.55)


def amoxycillin():
    """Boîte de gélules : carton blanc, bandeau vert, gélule bicolore ; plaquettes d'aluminium."""
    o = Objet("amoxycillin", base("amoxycillin"), D=30)
    V, B = "#0f8f5b", "#f7f6f1"
    x0, x1, y0, y1, z0, z1 = -1.16, 1.15, 7.70, 8.47, -2.31, 2.31

    def carton(T, g=3): T.fond(B); T.grain(0.02, 5, g, 2)
    def face(T):
        carton(T)
        T.mettre(T.rect(-1, -1, T.w * 0.36, 9), V)                          # bandeau
        T.mettre(T.rect(T.w * 0.36, -1, T.w * 0.375, 9), "#f2b21c")
        T.texte("AMOX", T.w * 0.685, 0.62, 0.50, V)
        T.texte("500 mg", T.w * 0.685, 1.17, 0.27, "#2a2d33")
        gelule(T, T.w * 0.685, 1.72, 1.35, 0.20, "#c8202c", "#f2b21c")
        T.mettre(T.croix(T.w * 0.18, T.h_ / 2, 0.52, 0.34), "#ffffff")
        T.ombre_bord(0.10, 0.08)
    def dos(T):
        carton(T, 4); T.mettre(T.rect(-1, -1, 9, 0.42), V)
        T.texte("AMOX 500", T.w / 2, 0.21, 0.20, "#ffffff")
        for i, y in enumerate((0.72, 0.92, 1.12, 1.32, 1.52)): T.mettre(T.rect(0.3, y, T.w - (0.3 if i != 4 else 2.2), y + 0.06), "#8d9097", 0.7)
        rng = np.random.default_rng(3); x = 0.4
        while x < 1.7:
            w = rng.choice([1, 2]) * T.px; T.mettre(T.rect(x, 1.72, x + w, 2.14), "#1b1c1f", doux=0.05); x += w + rng.choice([1, 2]) * T.px
        T.ombre_bord(0.10, 0.08)
    def long_(T):
        carton(T, 5); T.mettre(T.rect(-1, -1, T.w * 0.36, 9), V); T.mettre(T.rect(T.w * 0.36, -1, T.w * 0.375, 9), "#f2b21c")
        T.texte("AMOX 500", T.w * 0.69, T.h_ / 2, 0.32, V); T.ombre_bord(0.12, 0.08)
    def long2(T):
        carton(T, 5); T.mettre(T.rect(T.w * 0.64, -1, 99, 9), V); T.mettre(T.rect(T.w * 0.625, -1, T.w * 0.64, 9), "#f2b21c")
        T.texte("AMOX 500", T.w * 0.31, T.h_ / 2, 0.32, V); T.ombre_bord(0.12, 0.08)
    def court(T):
        carton(T, 6); T.mettre(T.rect(-1, -1, 9, 9), V); T.texte("20", T.w / 2 - 0.42, T.h_ / 2, 0.34, "#ffffff"); gelule(T, T.w / 2 + 0.38, T.h_ / 2, 0.62, 0.12, "#c8202c", "#f2b21c"); T.ombre_bord(0.12, 0.08)
    def gris(T): T.fond("#b9b4a6"); T.grain(0.06, 8, 7, 3)                 # intérieur du carton
    ig = (gris, {"D": 8, "ao": 0.0, "cle": "gris"})
    # « box » : cinq panneaux ; l'image du dessus se lit dans la longueur
    o.pave("box", (x0, y1 - 0.02, z0), (x1, y1, z1), {"haut": (face, {"tour": 1}), "bas": ig}, rond=0.03)
    o.pave("box", (x0, y0, z0), (x1, y0 + 0.02, z1), {"bas": (dos, {"tour": 1}), "haut": ig}, rond=0.03)
    o.pave("box", (x0, y0, z0), (x0 + 0.02, y1, z1), {"ouest": long_, "est": ig}, rond=0.03)
    o.pave("box", (x1 - 0.02, y0, z0), (x1, y1, z1), {"est": long2, "ouest": ig}, rond=0.03)
    o.pave("box", (x0, y0, z0), (x1, y1, z0 + 0.03), {"nord": court}, rond=0.03)
    o.pave("lid_part1", (-1.14, 7.72, 2.29), (1.13, 8.45, 2.31), {"sud": court, "nord": ig}, rond=0.03)
    pat = lambda T: (carton(T, 8), T.ombre_bord(0.10, 0.1))
    for os_, a, b in (("lid_sideL", (-1.16, 7.71, 2.31), (-1.14, 8.46, 2.76)), ("lid_sideR", (1.12, 7.71, 2.31), (1.14, 8.46, 2.76))):
        o.pave(os_, a, b, {"est": (pat, {"cle": "pat"}), "ouest": (pat, {"cle": "pat"})}, rond=0.02, D=12)

    # plaquettes : aluminium, dix gélules sous bulle
    def alu(T):
        acier(T, "#c9ced3", 9, 0.05); T.b[:] = 0.5
        for i in range(5): T.mettre(T.rect(0, 0.32 + i * 0.575 + 0.26, 9, 0.32 + i * 0.575 + 0.285), "#9aa1a8", 0.6)
        T.mettre(T.rect(T.w / 2 - 0.012, 0, T.w / 2 + 0.012, 9), "#9aa1a8", 0.6)
        for i in range(5):
            for x in (0.42, T.w - 0.42): gelule(T, x, 0.33 + i * 0.6, 0.58, 0.15, "#c8202c", "#f2b21c")
    def dal(T):
        acier(T, "#d4d8dc", 10, 0.05)
        for i in range(6): T.texte("AMOX 500", T.w / 2, 0.28 + i * 0.52, 0.16, "#5b7fae", force=0.8)
    ch = lambda T: acier(T, "#b9bec4", 11)
    def bulle(T): plastique(T, "#c8202c", 12, 0.5); T.mettre(T.s - T.w / 2, "#f2b21c")
    def bulc(T): plastique(T, "#8f1720", 12, 0.2); 
    for os_, y in (("pills1", 8.13), ("pills2", 7.82), ("pills_hand", 8.13)):
        o.pave(os_, (-0.84, y, -0.93), (0.84, y + 0.09, 2.14), {"haut": (alu, {"cle": "alu", "ao": 0.0, "tour": 0}), "bas": (dal, {"cle": "dal", "ao": 0.0}), "cotes": (ch, {"cle": "ch", "D": 10})}, rond=0.02)
    # les gélules qui s'enlèvent (os à part) : petit relief
    for os_, a in (("pill2", 0.12), ("pill1", -0.71), ("pill7", 0.12), ("pill8", -0.71), ("pill3", 0.12), ("pill4", -0.71)):
        o.pave(os_, (a, 8.22, 1.60), (a + 0.59, 8.33, 1.90), {"haut": (bulle, {"cle": "bul", "ao": 0.0}), "cotes": (bulc, {"cle": "bulc", "ao": 0.0, "D": 14})}, rond=0.08)
    o.vides |= {"group7"}
    return o, dict(groupes=[("pills_hand", "pill3", "pill4"), ("pill7", "pill8")])


# ------------------------------------------------------------------------------------------------ vaseline
def vaseline():
    """Pot rond : plastique ivoire, couvercle bleu strié, étiquette bleue."""
    o = Objet("vaseline", base("vaseline"), D=16, taille=(128, 128))
    C = (-2.08, 0, -0.05); N = 16; BL = "#1f58b8"; R = 1.42

    def corps(T, i, k):
        plastique(T, "#efe9da", 3, 0.3, 0.02)
        y = T.z
        T.mettre(np.abs(y - 7.30) - 0.72, "#ffffff"); T.mettre(np.abs(y - 7.30) - 0.64, BL)
        for c in (1.75, 1.75 - math.pi):
            x = ((T.ang - c + math.pi) % (2 * math.pi) - math.pi) * R
            e = np.hypot(x / 1.52, (y - 7.30) / 0.55) - 1
            T.mettre(e * 0.5, "#ffffff"); T.mettre(np.abs(e + 0.12) * 0.5 - 0.025, "#c8202c", 0.9)
            texte_autour(T, "JELLY", x, 7.94 - y, 0.64, 0.54, BL)
        T.ombre_bord(0.10, 0.12, "hb")
    prof = [(R, 8.32), (R, 6.32)]
    def gel(T):                                                            # la gelée, vue quand le couvercle s'ouvre
        r = T.w / 2; plastique(T, "#f0d98a", 4, 0.6, 0.05)
        q = bruit3(T.P, (2.2, 1, 1.1), 5, 3); T.h += 0.20 * q
        a = np.arctan2(T.t - r, T.s - r); d = T.disque(r, r, 0); T.h += 0.05 * np.sin(d * 9 + a)
        T.mettre(-T.disque(r, r, R - 0.20), "#efe9da", haut=0.08, rond=0.1)
    o.tour("vaseline", C, (0, 1, 0), prof, N, corps, fin_haut=(gel, {"ao": 0.0}), fin_bas=lambda T: plastique(T, "#d8d1be", 6, 0.1), avant=(0, 0, 1))

    def couv(T, i, k):
        plastique(T, BL, 7, 0.35, 0.02)
        q = np.floor(T.s * T.D / 2).astype(int) & 1; T.c *= np.where(q | (T.t < 0.14), 1.0, 0.74)[..., None]
        T.c *= (1 + 0.30 * np.exp(-T.t / 0.07))[..., None]
    def des(T):
        r = T.w / 2; plastique(T, "#2a69d2", 8, 0.35, 0.02)
        T.mettre(np.abs(T.disque(r, r, 1.12)) - 0.045, "#143f8c", haut=-0.05)
        g = np.minimum(T.disque(r, r + 0.20, 0.44), T.poly([(r, r - 0.78), (r + 0.40, r + 0.06), (r - 0.40, r + 0.06)]))
        T.mettre(g, "#ffffff", haut=0.05, rond=0.06); T.mettre(T.disque(r - 0.15, r + 0.27, 0.10), "#9cc0f2")
    def dess(T): r = T.w / 2; plastique(T, "#143f8c", 9, 0.1); T.mettre(np.abs(T.disque(r, r, 1.0)) - 0.05, "#0d2c66")
    o.tour("lid", C, (0, 1, 0), [(R + 0.06, 9.32), (R + 0.06, 8.34)], N, couv, fin_haut=des, fin_bas=(dess, {"ao": 0.0}), avant=(0, 0, 1))
    return o, {}


# ------------------------------------------------------------------------------------------------ étoile d'or
def goldenstar():
    """Baume : petite boîte de fer rouge, étoile dorée en relief."""
    o = Objet("goldenstar", base("goldenstar"), D=24, taille=(128, 128))
    C = (-3, 0, 0); N = 16; RO, OR = "#c9151d", "#f0b62c"

    def tole(T, i, k):
        plastique(T, RO, 3, 0.45, 0.03)
        if True:
            T.mettre(np.abs(T.t - T.h_ * 0.80) - 0.035, OR); T.c *= (1 + 0.35 * np.exp(-T.t / 0.05))[..., None]; T.mettre(np.abs(T.t - T.h_ * 0.16) - 0.02, OR)
            for c in np.arange(N * 2) * math.pi / N:
                x = ((T.ang - c + math.pi) % (2 * math.pi) - math.pi)
                d = np.abs(x) * 0.95 + np.abs(T.t - T.h_ * 0.47) - 0.075; T.mettre(d, OR)
        T.usure("#e9c9a0", 0.6, 0.03, 5, 6)
    def etoile(T):
        r = T.w / 2; plastique(T, RO, 6, 0.5, 0.03)
        T.mettre(np.abs(T.disque(r, r, 0.86)) - 0.05, OR, haut=0.03, rond=0.03)
        d = T.etoile(r, r + 0.03, 0.72, 0.40)
        T.mettre(d, OR, haut=0.07, rond=0.10, brillant=0.6)
        a = np.arctan2(T.s - r, -(T.t - r - 0.03)); f = np.abs(((a / (math.pi / 5)) % 2) - 1); g = (np.floor(a / (math.pi / 5)).astype(int) & 1)
        T.c = np.where((T.m(d) > 0.5)[..., None], T.c * np.where(g[..., None] > 0, 1.10, 0.84), T.c)
        T.usure("#e9c9a0", 0.5, 0.03, 7, 6)
    o.tour("lid2", C, (0, 1, 0), [(1.0, 0.52), (1.0, -0.24)], N, tole, fin_haut=etoile, fin_bas=(lambda T: acier(T, "#d8b25a", 8), {"ao": 0.0}), avant=(0, 0, 1))

    def bas(T, i, k):
        plastique(T, RO, 9, 0.4, 0.03)
        if i < 2: acier(T, "#d8b25a", 10)
        T.usure("#e9c9a0", 0.6, 0.03, 11, 6)
    def baume(T):
        r = T.w / 2; plastique(T, "#f3e3ae", 12, 0.6, 0.04); T.h += 0.10 * bruit3(T.P, (3, 1, 2), 13, 3)
        T.mettre(-T.disque(r, r, 0.80), "#d8b25a", haut=0.05, rond=0.05)
    o.tour("body", C, (0, 1, 0), [(0.92, -0.14), (0.92, -0.25), (1.0, -0.25), (1.0, -0.5)], N, bas, fin_haut=(baume, {"ao": 0.0}), fin_bas=lambda T: acier(T, "#c9a24e", 14), avant=(0, 0, 1))
    o.vides |= {"group1", "group2", "floor", "nib"}
    return o, {}


# ------------------------------------------------------------------------------------------------ lait concentré
def condensed_milk():
    """Boîte de conserve : fer blanc, étiquette blanche et bleue, couvercle à languette qui s'enroule."""
    o = Objet("condensed_milk", base("condensed_milk"), D=14.5)
    C = (0, 0, 0); N = 16; R = 3.0; BL, CI = "#1a4fae", "#35a2e6"

    def fer(T, i=0, k=0): acier(T, "#c3c9ce", 3, 0.05); T.b[:] = 0.5
    def etiq(T, i, k):
        if i != 2:
            fer(T); 
            return
        T.fond("#fbfaf6"); T.grain(0.015, 3, 4, 2)
        y = T.z; Rr = 2.94
        # vague bleue du bas, liseré clair
        v = 1.70 + 0.34 * np.sin(T.ang * 2 + 0.6) + 0.12 * np.sin(T.ang * 5)
        T.mettre(y - v - 0.24, CI); T.mettre(y - v, BL)
        T.mettre(5.42 - 0.62 - y, BL); T.mettre(np.abs(y - 4.70) - 0.05, CI)
        for c, t1, t2 in ((0.0, "LAIT", "CONDENSÉ SUCRÉ"), (math.pi, "MILK", "SWEET CONDENSED")):
            x = ((T.ang - c + math.pi) % (2 * math.pi) - math.pi) * Rr
            texte_autour(T, t1, x, 6 - y, 2.12, 1.16, BL)
            texte_autour(T, t2, x, 6 - y, 3.10, 0.36, "#c8202c")
            texte_autour(T, "397 g", x, 6 - y, 4.98, 0.46, "#ffffff")
            texte_autour(T, "EXTRA", x, 6 - y, 0.90, 0.34, "#ffffff")
        for c in (math.pi / 2, -math.pi / 2):                             # goutte de lait dans un rond
            x = ((T.ang - c + math.pi) % (2 * math.pi) - math.pi) * Rr; yy = y - 3.35
            T.mettre(np.hypot(x, yy) - 1.02, BL); T.mettre(np.abs(np.hypot(x, yy) - 0.92) - 0.035, "#ffffff")
            T.mettre(np.minimum(np.hypot(x, yy + 0.18) - 0.44, np.maximum(np.abs(x) - 0.44 * np.clip((0.72 - yy) / 0.90, 0, 1), np.maximum(-yy - 0.18, yy - 0.72))), "#ffffff")
        T.ombre_bord(0.10, 0.15, "hb")
    prof = [(R, 6.0), (R, 5.66), (2.93, 5.66), (2.93, 0.34), (R, 0.34), (R, 0.0)]
    def et2(T, i, k):
        etiq(T, 2 if i == 2 else 0, k)
        if i == 2: return
        T.c *= np.where(np.floor(T.t * T.D).astype(int) % 3 == 0, 0.90, 1.0)[..., None]
    o.tour("can", C, (0, 1, 0), prof, N, et2, fin_bas=(lambda T: (fer(T), [T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, q)) - 0.05, "#8f969d", 0.7, haut=-0.03) for q in (2.6, 2.1, 1.0)]), {"D": 7}), avant=(0, 0, 1))

    # rebord et paroi intérieure
    def bordure(T, i, k): fer(T); T.h -= 0.35 * np.abs(T.t - T.h_ * 0.5); T.b[:] = 0.7
    o.tour("can", C, (0, 1, 0), [(2.66, 6.0), (R, 6.0)], N, bordure, avant=(0, 0, 1), relief=1.0, D=12)
    def inter(T): acier(T, "#aab0b6", 5, 0.05); T.c *= (1.0 - 0.62 * lisse(0.0, 2.6, T.t))[..., None]
    for k in range(N):
        th = 2 * math.pi * k / N; ap = 2.70 * math.cos(math.pi / N)
        d = np.array([math.sin(th), 0, math.cos(th)])
        o.plaque("can", d * ap + np.array([0, 3.15, 0]), np.array([-math.cos(th), 0, math.sin(th)]), (0, 1, 0), 2 * 2.72 * math.sin(math.pi / N), 5.70, inter, D=8, cle="int", ao=0.0, rond=0.0)
    def lait(T):
        r = T.w / 2; T.fond("#f6edd2"); T.b[:] = 0.5
        a = np.arctan2(T.t - r, T.s - r); d = T.disque(r, r, 0); q = bruit3(T.P, (0.5, 1, 0.5), 6, 3)
        T.h += 0.085 * np.sin(d * 3.6 - a) * lisse(0.0, 0.5, d) * lisse(2.7, 1.9, d) + 0.12 * q
        T.c *= (0.95 + 0.10 * q)[..., None]; T.c = mel(T.c, hexa("#d9c79a"), 0.6 * lisse(-0.30, 0.0, T.disque(r, r, 2.7)))
    o.disque("milk", (0, 5.28, 0), (0, 1, 0), 2.70, N, lait, avant=(0, 0, 1), ao=0.0)

    # couvercle : trois morceaux qui s'enroulent, une seule image de disque
    P16 = [(2.72 * math.sin(2 * math.pi * (k + 0.5) / N), 2.72 * math.cos(2 * math.pi * (k + 0.5) / N)) for k in range(N)]
    def couvercle(T, dessous=False):
        x, z = T.P[..., 0], T.P[..., 2]; d = np.hypot(x, z)
        fer(T)
        T.h += 0.05 * np.where((d > 1.9) & (d < 2.35), 1, 0) if not dessous else 0
        for q in (2.42, 1.85): T.mettre(np.abs(d - q) - 0.045, "#8f969d", 0.75, haut=-0.04)
        if not dessous:
            T.mettre(np.abs(d - 2.14) - 0.02, "#e6eaed", 0.6)
        else:
            T.c = mel(T.c, hexa("#efe4c4"), 0.55 * lisse(0.45, 0.6, bruit3(T.P, 1.1, 7, 3)))
        # découpe au bord du disque
        th = np.arctan2(x, z); ap = 2.72 * math.cos(math.pi / N); a = (th + math.pi / N) % (2 * math.pi / N) - math.pi / N
        T.a = np.where(d * np.cos(a) <= ap + 0.03, 1.0, 0.0)
    for os_, za, zb in (("cap1", 0.62, 2.70), ("cap2", -0.63, 0.63), ("cap3", -2.70, -0.62)):
        o.pave(os_, (-2.70, 5.69, za), (2.70, 5.75, zb), {"haut": (lambda T: couvercle(T), {"ao": 0.5}), "bas": (lambda T: couvercle(T, True), {"ao": 0.0, "D": 13})}, rond=0.0)
    # languette
    def lang(T):
        acier(T, "#d5dade", 8, 0.04); T.b[:] = 0.6; cx = T.w / 2
        k = np.minimum(T.disque(cx, T.h_ - cx, cx - 0.01), T.rect(0.08, 0.0, T.w - 0.08, T.h_ - cx, 0.05))
        tr = T.disque(cx, T.h_ - cx, cx - 0.30); T.a = np.where((k < 0) & (tr > 0), 1.0, 0.0)
        T.vis(cx, 0.28, 0.16, "#b9bfc5"); T.h += 0.05 * lisse(0, 0.12, -np.maximum(k, -tr))
    o.pave("bone", (-0.62, 5.80, -2.30), (0.62, 5.92, -0.40), {"haut": (lang, {"tour": 2, "D": 20}), "bas": (lang, {"D": 20, "tour": 0})}, rond=0.0)
    return o, {}
