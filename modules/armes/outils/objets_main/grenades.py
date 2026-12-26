#!/usr/bin/env python3
"""Grenades : M67, RGN, flash, fumigène, molotov. Mêmes os (« base », « ring »...) : la goupille s'enlève comme avant."""
from atelier import *
from soins_1 import acier, plastique, gaze, cordura
from soins_2 import texte_autour

BASE_G = M.DEPOT / "modules/armes/src/client/resources/assets/heralisz_grenade/geo_models/throwable"


def bg(n):
    return BASE_G / f"{n}_geo.json"


def anneau(o, os_, C, axe, R, ep, N=12, coul="#b9c0c7", D=14):
    """Anneau d'acier : N tronçons à quatre faces, dans N / 4 os tournés."""
    Z = np.asarray(axe, float); Z /= np.linalg.norm(Z); C = np.asarray(C, float)
    A = np.array([0, 1.0, 0]) if abs(Z[1]) < 0.9 else np.array([1.0, 0, 0]); A = A - Z * (A @ Z); A /= np.linalg.norm(A); B = np.cross(Z, A)
    p = lambda T: (acier(T, coul, 91, 0.05), T.ombre_bord(0.15, 0.05, "hb"))
    for k in range(N):
        t = 2 * math.pi * k / N; d = A * math.cos(t) + B * math.sin(t); tg = -A * math.sin(t) + B * math.cos(t)
        if k < N // 4: o.cadre(os_, C, np.stack([tg, d, np.cross(tg, d)], 1))
        c = C + d * R; e = ep / 2
        for n, r in ((d, R + e), (-d, R - e), (Z, R + e), (-Z, R + e)):          # dehors, dedans, deux flancs
            L = 2 * r * math.tan(math.pi / N)
            ex = tg; ey = np.cross(n, ex)
            o.plaque(os_, c + n * e, ex, ey, L, ep, p, D=D, cle="ann" + coul + ("i" if r < R else ""), rond=0.0, ao=0.4, aretes="")


def tige(o, os_, a, b, ep, peintre, cle, D=14):
    """Petite tige carrée d'un point à l'autre."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); x = d / L
    y = np.array([0, 1.0, 0]) if abs(x[1]) < 0.9 else np.array([1.0, 0, 0]); y = y - x * (y @ x); y /= np.linalg.norm(y)
    c = (a + b) / 2; Rm = np.stack([x, y, np.cross(x, y)], 1)
    o.pave(os_, c - np.array([L, ep, ep]) / 2, c + np.array([L, ep, ep]) / 2, {"tout": (peintre, {"cle": cle, "ao": 0.4})}, rot=Rm, pivot=c, D=D, rond=0.0)


def cuillere(o, os_, pts, x0, larg, peintre, ep=0.12, D=None, cle="cui"):
    """Levier (« cuillère ») : tôle pliée qui suit une ligne brisée (y, z) ; chaque pan a dessus, dessous et chants."""
    dess = lambda T: (acier(T, "#4a4e52", 97, 0.05), T.ombre_bord(0.15, 0.1))
    n = len(pts) - 1
    for i in range(n):
        (y0, z0), (y1, z1) = pts[i], pts[i + 1]
        l0 = larg[i] if isinstance(larg, (list, tuple)) else larg
        a, b = np.array([x0, y0, z0]), np.array([x0, y1, z1]); d = b - a; L = np.linalg.norm(d)
        ey = -d / L                                                       # vers le haut du levier
        ex = np.array([-1.0, 0, 0]); nz = np.cross(ex, ey)
        if nz @ np.array([0, 0.4, 1.0]) < 0: ex = -ex; nz = -nz
        c = (a + b) / 2; Rm = np.stack([ex, ey, nz], 1)
        L2 = L + ep * 0.55
        F = {"sud": (lambda T, i=i: peintre(T, i, n), {}), "nord": (dess, {"D": 10}), "est": (dess, {"cle": cle + "c", "D": 14}), "ouest": (dess, {"cle": cle + "c", "D": 14})}
        if i == 0: F["haut"] = (dess, {"D": 14})
        if i == n - 1: F["bas"] = (dess, {"D": 14})
        o.pave(os_, c - np.array([l0, L2, ep]) / 2, c + np.array([l0, L2, ep]) / 2, F, rot=Rm, pivot=c, D=D, rond=0.05)


def peint_olive(T, coul="#56622f", g=3):
    plastique(T, coul, g, 0.22, 0.05); T.c *= (0.95 + 0.10 * bruit3(T.P, 9, g + 2, 2))[..., None]


def m67():
    o = Objet("m67", bg("m67_grenade"), D=17, taille=(128, 128))
    C = (0.03, 1.81, -0.03); OL, JA = "#59662f", "#f0c62c"; r = 1.72; N = 12
    an = [68, 45, 18, -18, -45, -70]
    prof = [(r * math.cos(math.radians(a)) / math.cos(math.pi / N) * 0.99, r * math.sin(math.radians(a))) for a in an]
    prof = [(0.50, prof[0][1])] + prof                                      # petite couronne plate sous l'allumeur

    def corps(T, i, k):
        peint_olive(T, OL)
        y = T.z
        T.mettre(np.abs(y) - 0.035, "#39421c", 0.85, haut=-0.03)            # soudure
        for c in (0.0, math.pi / 2, math.pi, -math.pi / 2):
            x = ((T.ang - c + math.pi) % (2 * math.pi) - math.pi) * r
            if c in (0.0, math.pi): texte_autour(T, "FRAG", x, -y, -0.55, 0.42, JA)
            else: texte_autour(T, "M67", x, -y, -0.55, 0.42, JA)
        T.mettre(np.abs(y + 0.42) - 0.10, JA)
        if i in (0, 5): T.crasse(0.12, 5)
    o.tour("base", C, (0, 1, 0), prof, N, corps, fin_bas=lambda T: (peint_olive(T, "#454f24"), T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 0.3)) - 0.04, "#2d3417")), avant=(0, 0, -1))
    tete(o, "base", (0.0, 0, 0.06), 3.44, 4.02, 0.56, 5.02, (-0.52, 0.66), "#b7bcc1")
    lev = lambda T, i, n: (peint_olive(T, OL, 7), T.mettre(T.rect(T.w / 2 - 0.16, -1, T.w / 2 + 0.16, 99), "#434d23", 0.8, haut=-0.05, rond=0.06), T.usure("#a9aea2", 0.7, 0.07, 8, aretes="gd"))
    cuillere(o, "base", [(5.10, -0.45), (5.16, 0.72), (4.25, 1.52), (2.75, 1.98), (1.10, 1.98), (0.62, 2.22)], 0.0, 0.98, lev)
    anneau(o, "ring", (-0.98, 3.93, 0.93), (-0.966, 0.259, 0), 0.92, 0.14)
    tige(o, "ring", (-0.98, 4.86, 0.93), (0.72, 4.86, 0.93), 0.13, lambda T: acier(T, "#c3c9cf", 92), "tg")
    return o, {}


def tete(o, os_, C, y0, y1, r, y2, zz, coul="#b7bcc1", N=8, g=11):
    """Bouchon allumeur : col vissé et tête moulée."""
    ac = lambda T, i=0, k=0: (acier(T, coul, g, 0.06), T.ombre_bord(0.12, 0.10, "hb"))
    def col(T, i, k): ac(T); T.c *= np.where(np.floor(T.t * T.D / 2).astype(int) & 1, 0.84, 1.0)[..., None]
    o.tour(os_, (C[0], 0, C[2]), (0, 1, 0), [(r, y1), (r, y0)], N, col, avant=(0, 0, 1))
    te = lambda T: (acier(T, coul, g + 1, 0.06), T.ombre_bord(0.18, 0.12))
    def cot(T): te(T); T.vis(T.w * 0.62, T.h_ * 0.34, 0.13, "#8d949b")
    o.pave(os_, (C[0] - 0.42, y1 - 0.02, zz[0]), (C[0] + 0.42, y2, zz[1]), {"nord": te, "sud": te, "est": cot, "ouest": cot, "haut": te, "bas": (te, {"D": 10})}, rond=0.12)


def rgn():
    o = Objet("rgn", bg("rgn_grenade"), D=17, taille=(128, 128))
    C = (0, 0, 0.37); N = 12; VE = "#3f6238"
    prof = [(0.70, 2.98), (1.12, 2.98), (1.56, 2.28), (1.56, 0.98), (1.06, 0.18)]

    def corps(T, i, k):
        peint_olive(T, VE, 13)
        u = (T.ang * 1.55) / 0.40; v = T.z / 0.40                           # quadrillage moulé
        a, b = np.abs(((u + v) % 1) - 0.5), np.abs(((u - v) % 1) - 0.5)
        T.h += 0.05 * np.minimum(lisse(0.0, 0.16, a), lisse(0.0, 0.16, b)); T.c *= (0.78 + 0.22 * np.minimum(lisse(0.0, 0.12, a), lisse(0.0, 0.12, b)))[..., None]
        g = np.abs(T.z - 1.62) - 0.07; T.c = mel(T.c, T.c * 0.45, T.m(g)); T.h -= 0.05 * T.m(g)        # gorge entre les deux moitiés
        if i == 2:
            for c in (math.pi / 2, -math.pi / 2):
                x = ((T.ang - c + math.pi) % (2 * math.pi) - math.pi) * 1.5
                T.mettre(np.maximum(np.abs(x) - 1.02, np.abs(T.z - 1.62) - 0.44), VE, haut=0.05, rond=0.05)      # méplat moulé
                texte_autour(T, "RGN", x, 2.06 - T.z, 0.44, 0.58, "#f4f2e8")
    o.tour("base", C, (0, 1, 0), prof, N, corps, fin_bas=lambda T: peint_olive(T, "#2e4a29", 14), avant=(0, 0, -1))
    # allumeur en aluminium : gros col, tête bombée
    AL = "#c4c8cb"
    def alu(T, i, k):
        acier(T, AL, 15, 0.05)
        if i == 3: T.c *= 1.08
        if i == 6: T.c *= 0.7
        if i == 4: T.c *= np.where(np.floor(T.s * T.D / 1.6).astype(int) & 1, 0.82, 1.0)[..., None]
        if i == 1: T.mettre(np.abs(T.t - T.h_ * 0.55) - 0.09, "#c8202c")
    o.tour("base", C, (0, 1, 0), [(0.55, 5.40), (0.86, 5.12), (0.86, 4.10), (1.02, 4.10), (1.02, 3.44), (0.78, 3.44), (0.78, 2.98)], N, alu, fin_haut=lambda T: (acier(T, AL, 16, 0.05), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.24), "#8d949b", haut=-0.06, rond=0.05)), avant=(0, 0, -1))
    lev = lambda T, i, n: (acier(T, "#9aa1a8", 17, 0.06), T.mettre(T.rect(T.w / 2 - 0.16, -1, T.w / 2 + 0.16, 99), "#767d84", 0.8, haut=-0.05, rond=0.06), T.ombre_bord(0.10, 0.08, "gd"))
    cuillere(o, "base", [(5.52, -0.25), (5.56, 0.95), (4.85, 1.62), (3.05, 2.02), (1.30, 2.16), (0.80, 2.36)], 0.0, 0.92, lev)
    CR = np.array([-0.74, 4.96, 1.14]); RZ = M.rot_xyz([0, 0, 80])           # « bone2 » est déjà tourné : anneau dans son repère
    anneau(o, "bone2", (-2.66, 4.96, 1.70), (0, 1, 0), 1.02, 0.14)
    tige(o, "ring", (-0.95, 4.91, 1.15), (0.62, 4.91, 1.15), 0.13, lambda T: acier(T, "#c3c9cf", 92), "tg")
    return o, {}


def flash_grenade():
    """Grenade aveuglante : tube d'acier percé, deux embouts à six pans, bande bleu clair."""
    o = Objet("flash_grenade", bg("flash_grenade"), D=14.5, taille=(128, 128))
    C = (-0.02, 0, 0.97); N = 12; NO, BL = "#33383e", "#37a7e4"
    prof = [(1.04, 4.02), (1.04, 3.18), (0.88, 3.18), (0.88, -1.18), (1.04, -1.18), (1.04, -2.0)]

    def corps(T, i, k):
        if i == 2:
            acier(T, "#565e66", 23, 0.05); T.b[:] = 0.45; y = T.z
            # trous du tube : deux rangées en haut, deux en bas
            for yy in (2.52, 1.90, 0.10 - 0.02, -0.54):
                for c in np.arange(6) * math.pi / 3 + (math.pi / 6 if yy in (1.90, -0.54) else 0):
                    x = ((T.ang - c + math.pi) % (2 * math.pi) - math.pi) * 0.88
                    d = np.hypot(x, y - yy) - 0.225
                    T.mettre(d - 0.06, "#8d959d", 0.85, haut=-0.02); T.mettre(d, "#121417", haut=-0.10, rond=0.06)
                    T.mettre(np.hypot(x, (y - yy) + 0.07) - 0.10, "#2f353b", 0.8)
            T.mettre(np.abs(y - 0.98) - 0.62, "#e8ecef"); T.mettre(np.abs(y - 0.98) - 0.50, BL)
            T.mettre(np.abs(y - 2.88) - 0.09, BL); T.mettre(np.abs(y + 0.93) - 0.09, BL)
            for c in (math.pi / 2, -math.pi / 2):
                x = ((T.ang - c + math.pi) % (2 * math.pi) - math.pi) * 0.88
                texte_autour(T, "FLASH", x, 1.48 - y, 0.50, 0.50, "#ffffff", etire=0.90)
        else:
            plastique(T, NO, 24, 0.35, 0.05)
            T.c *= (1 + 0.35 * np.exp(-T.t / 0.06))[..., None]
            if i in (0, 4): T.c *= np.where(np.floor(T.s * T.D / 1.5).astype(int) & 1, 0.80, 1.08)[..., None]
    o.tour("group", C, (0, 1, 0), prof, N, corps, fin_haut=lambda T: plastique(T, NO, 25, 0.3), fin_bas=lambda T: (plastique(T, NO, 26, 0.3), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.42), "#1b1e22", haut=-0.08, rond=0.05)), avant=(0, 0, -1))
    tete(o, "group", (-0.02, 0, 0.97), 3.98, 4.42, 0.50, 5.12, (0.42, 1.55), "#b7bcc1")
    lev = lambda T, i, n: (acier(T, "#aab0b6", 27, 0.06), T.mettre(T.rect(T.w / 2 - 0.15, -1, T.w / 2 + 0.15, 99), "#858c93", 0.8, haut=-0.05, rond=0.06), T.ombre_bord(0.10, 0.08, "gd"))
    cuillere(o, "group", [(5.20, 0.25), (5.24, 1.62), (4.35, 2.22), (2.60, 2.38), (0.55, 2.38), (0.15, 2.58)], -0.02, [1.05, 1.05, 1.0, 0.85, 0.75], lev)
    anneau(o, "octagon", (-1.08, 4.06, 0.97), (1, 0, 0), 0.94, 0.13)
    tige(o, "ring", (-0.95, 4.9, 1.0), (0.62, 4.9, 1.0), 0.13, lambda T: acier(T, "#c3c9cf", 92), "tg")
    o.vides |= {"octagon2", "octagon3", "hexadecagon", "octagon4", "octagon5"}
    return o, {}


def smoke_grenade():
    """Fumigène : boîte de fer verte, large bande blanche SMOKE, bords en acier."""
    o = Objet("smoke_grenade", bg("smoke_grenade"), D=13.5, taille=(128, 128))
    C = (-0.34, 0, 0.24); N = 12; VE = "#5d7038"
    prof = [(1.46, 3.94), (1.46, 3.66), (1.39, 3.66), (1.39, -1.90), (1.46, -1.90), (1.46, -2.19)]

    def corps(T, i, k):
        if i != 2:
            acier(T, "#c2c8cd", 33, 0.05); return
        peint_olive(T, VE, 34); y = T.z
        T.mettre(np.abs(y - 1.20) - 0.92, "#f4f3ee"); T.mettre(np.abs(np.abs(y - 1.20) - 0.92) - 0.05, "#2f3a1c")
        for c in (math.pi / 2, -math.pi / 2):
            x = ((T.ang - c + math.pi) % (2 * math.pi) - math.pi) * 1.4
            texte_autour(T, "SMOKE", x, 2.12 - y, 0.55, 0.62, "#26301a", etire=0.96)
            texte_autour(T, "M18", x, 2.12 - y, 1.36, 0.40, "#c8202c")
            texte_autour(T, "WHITE", x, 2.12 - y, 2.78, 0.46, "#f4f3ee")
        T.crasse(0.12, 35, bas=0.6)
    def haut(T):
        r = T.w / 2; peint_olive(T, "#f4f3ee", 36); T.c *= 0.98
        T.mettre(-T.disque(r, r, 1.22), "#c2c8cd", haut=0.05, rond=0.06)
        for a in np.arange(4) * math.pi / 2 + math.pi / 4: T.mettre(T.disque(r + 0.86 * math.cos(a), r + 0.86 * math.sin(a), 0.15), "#c8202c", haut=-0.05, rond=0.05)
    def bas(T):
        r = T.w / 2; acier(T, "#b3b9be", 37, 0.05); T.mettre(T.disque(r, r, 0.30), "#17191c", haut=-0.08, rond=0.05)
        for q in (0.75, 1.1): T.mettre(np.abs(T.disque(r, r, q)) - 0.04, "#8a9197", 0.8, haut=-0.03)
    o.tour("main", C, (0, 1, 0), prof, N, corps, fin_haut=haut, fin_bas=(bas, {"D": 9}), avant=(0, 0, -1))
    tete(o, "main", C, 3.94, 4.36, 0.50, 5.10, (-0.30, 0.92), "#b7bcc1")
    lev = lambda T, i, n: (peint_olive(T, "#4c5a30", 38), T.mettre(T.rect(T.w / 2 - 0.15, -1, T.w / 2 + 0.15, 99), "#36411f", 0.8, haut=-0.05, rond=0.06), T.usure("#b9beb0", 0.7, 0.07, 39, aretes="gd"))
    cuillere(o, "main", [(5.20, -0.35), (5.24, 1.05), (4.45, 1.72), (3.35, 1.92), (1.05, 1.92), (0.62, 2.14)], C[0], [1.0, 1.0, 0.95, 0.85, 0.75], lev)
    anneau(o, "bone2", (-1.40, 4.31, 0.91), (0, 1, 0), 0.80, 0.12)
    tige(o, "ring", (-1.15, 4.89, 0.91), (0.28, 4.89, 0.91), 0.12, lambda T: acier(T, "#c3c9cf", 92), "tg")
    return o, {}


def molotov():
    """Bouteille de bière brune pleine d'essence, chiffon blanc enfoncé dans le goulot ; la tirette d'allumage remplace la goupille."""
    o = Objet("molotov", bg("molotov"), D=10.5, taille=(128, 128))
    C = (0, 0, 0.5); N = 12
    prof = [(0.86, 4.02), (0.86, 3.60), (0.74, 3.60), (0.74, 2.10), (1.38, 1.02), (2.00, 0.05), (2.00, -5.75)]

    def verre(T, i, k):
        y, a = T.z, T.ang
        niv = 0.30 + 0.05 * np.sin(a * 2)                                   # niveau d'essence
        T.c = mel(hexa("#4a2008"), hexa("#a5560f"), lisse(-5.7, 0.2, y))
        T.c = np.where((y > niv)[..., None], hexa("#5c3413") * (0.85 + 0.25 * bruit3(T.P, 1, 42, 2))[..., None], T.c)
        T.mettre(np.abs(y - niv) - 0.07, "#f0a23c", 0.9)
        x0 = ((a + 0.72 + math.pi) % (2 * math.pi) - math.pi)
        T.c = mel(T.c, hexa("#e08a22"), 0.45 * np.exp(-(x0 / 0.55) ** 2) * (y < niv))       # lumière au travers
        for c, l, f in ((-0.75, 0.11, 0.80), (-0.50, 0.035, 0.45), (2.4, 0.08, 0.55)):       # reflets du verre
            x = ((a - c + math.pi) % (2 * math.pi) - math.pi)
            T.c = mel(T.c, hexa("#ffe9c4"), f * np.clip(1 - np.abs(x) / l, 0, 1) ** 0.6 * lisse(-5.3, -4.7, y) * lisse(3.5, 2.8, y))
        T.b[:] = 0.5
        T.c *= (1 - 0.5 * np.exp(-(y + 5.75) / 0.12))[..., None]
        if i in (0, 1): T.c = mel(T.c, hexa("#8a5a2a"), 0.45)
        if i == 5:                                                         # vieille étiquette, flamme peinte
            for c in (math.pi / 2, -math.pi / 2):
                x = ((a - c + math.pi) % (2 * math.pi) - math.pi) * 2.0; v = y + 2.75
                bord = 0.05 * np.sin(x * 9 + 2 * c) + 0.04 * np.sin(v * 11)
                d = np.maximum(np.abs(x) - 1.55, np.abs(v) - 1.50) + bord
                T.mettre(d, "#efe3c4"); m = T.m(d)
                T.c = mel(T.c, T.c * (0.86 + 0.2 * bruit3(T.P, 1.3, 43, 3))[..., None], m)
                T.mettre(np.maximum(d, np.abs(np.abs(v) - 1.26) - 0.07), "#a3231a", 0.9)
                w = v + 0.95; h = 2.05                                      # flamme : goutte qui ondule, coeur jaune
                q = 0.80 * np.sqrt(np.clip(1 - ((w - 0.55) / 0.62) ** 2, 0, 1)) * (w < 0.55) + 0.80 * np.clip(1 - (w - 0.55) / (h - 0.55), 0, 1) ** 0.85 * (w >= 0.55)
                dx = 0.17 * np.sin(w * 2.7) * lisse(0.3, 1.6, w)
                T.mettre(np.maximum(np.abs(x - dx) - q, d), "#d8261c")
                w2 = w - 0.08; q2 = 0.44 * np.sqrt(np.clip(1 - ((w2 - 0.36) / 0.36) ** 2, 0, 1)) * (w2 < 0.36) + 0.44 * np.clip(1 - (w2 - 0.36) / 0.80, 0, 1) * (w2 >= 0.36)
                T.mettre(np.maximum(np.abs(x) - q2, d), "#ffb01f")
    o.tour("octagon", C, (0, 1, 0), prof, N, verre, fin_bas=lambda T: (plastique(T, "#3a1a06", 44, 0.4), T.mettre(T.disque(T.w / 2, T.h_ / 2, 1.1), "#1f0e03", haut=-0.1, rond=0.2)), avant=(0, 0, -1))

    def chiffon(T, haut_brule=False, g=45, bas_effil=False):
        T.fond("#efe8d8"); q = bruit3(T.P, (2.4, 0.5, 2.4), g, 3)
        T.h += 0.26 * q; T.c *= (0.86 + 0.24 * q)[..., None]; T.trame(0.045)
        T.c = mel(T.c, hexa("#c9a765"), 0.45 * lisse(0.45, 0.75, bruit3(T.P, 0.9, g + 1, 2)))        # imbibé d'essence
        if haut_brule:
            b = lisse(0.75, 0.15, T.t + 0.5 * bruit3(T.P, 2.6, g + 2, 3) - 0.10); T.c = mel(T.c, hexa("#2b1b12"), 0.95 * b)
        if bas_effil:                                                     # bord effiloché
            e = T.h_ - T.t - 0.16 * bruit3(T.P, (6, 1, 6), g + 3, 2) * 1.6; T.a = np.where(e > 0, T.a, 0.0)
    # tissu tassé dans le goulot, langue qui dépasse, pans qui retombent sur l'épaule
    o.tour("main", C, (0, 1, 0), [(0.48, 5.48), (0.84, 4.72), (0.66, 3.95)], 6, lambda T, i, k: chiffon(T, i == 0, 45 + k), fin_haut=lambda T: chiffon(T, True, 52), avant=(0, 0, -1), D=12)
    pans = ((205, 1.05, 1.95, 1), (20, 1.00, 1.60, 2), (112, 0.95, 1.30, 3), (292, 0.90, 1.05, 4))       # angle, largeur, longueur du pan qui pend
    for (a, w, h, g) in pans:                                             # chaque pan : un pli par-dessus le bord du goulot, puis le tissu qui tombe
        d = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); ex = np.array([d[2], 0, -d[0]])
        haut_ = np.array(C, float) + d * 0.52 + np.array([0, 4.60, 0]); coude = np.array(C, float) + d * 1.12 + np.array([0, 4.02, 0])
        bas_ = coude + d * 0.16 * h - np.array([0, h, 0])
        for j, (p0, p1) in enumerate(((haut_, coude), (coude, bas_))):
            dn = p1 - p0; L = np.linalg.norm(dn); dn = dn / L; ey = -dn; nz = np.cross(ex, ey); c = (p0 + p1) / 2; Rm = np.stack([ex, ey, nz], 1)
            f = lambda T, g=60 + 5 * g, j=j: chiffon(T, False, g, j == 1)
            F = {"sud": f, "est": (f, {"D": 5}), "ouest": (f, {"D": 5})}
            if j: F["nord"] = (f, {"D": 8})
            o.pave("main", c - np.array([w / 2, L / 2 + (0.03 if j == 0 else 0), 0.05]), c + np.array([w / 2, L / 2 + 0.03, 0.05]), F, rot=Rm, pivot=c, D=12, rond=0.0)
    # ruban adhésif noir autour du goulot : il tient le chiffon et la tirette
    def ruban(T, i, k): plastique(T, "#2a2d32", 60, 0.45, 0.04); T.ombre_bord(0.20, 0.06, "hb"); T.mettre(np.abs(T.t - T.h_ * 0.45) - 0.02, "#50555c", 0.8)
    o.tour("main", C, (0, 1, 0), [(1.16, 3.42), (1.20, 2.86)], N, ruban, avant=(0, 0, -1), D=10)
    # tirette d'allumage : cordelette rouge et anneau
    co = lambda T: (T.fond("#d2281f"), T.cotes("s", 1, 0.12))
    anneau(o, "bone2", (-2.45, 4.96, 1.15), (0, 1, 0), 0.62, 0.13)
    tige(o, "ring", (-0.62, 4.75, 0.95), (0.05, 4.35, 0.85), 0.16, co, "cor")
    tige(o, "bone2", (-1.83, 4.96, 1.15), (-0.70, 4.96, 1.15), 0.14, co, "cor")
    o.vides |= {"octagon2"}
    return o, {}
