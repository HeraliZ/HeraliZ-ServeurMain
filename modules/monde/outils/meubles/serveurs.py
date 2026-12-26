"""Salle des serveurs : baies allumées, éteintes, ouverte, tombée ; câbles au sol et au plafond."""
from atelier_meubles import *
from matieres import *

NOIR = "#2b2e32"
# de haut en bas : (genre, unités) ; une unité = 1,04 point
MONTAGE = [("brassage", 1), ("reseau", 1), ("reseau", 1), ("vide", 1), ("disques", 2), ("disques", 2), ("lames", 5), ("vide", 1), ("disques", 2), ("disques", 2), ("baie", 4), ("vide", 1), ("onduleur", 4)]
U = 1.04
VERT, BLEU, AMBRE, ROUGE_ = "#5dff7a", "#58b8ff", "#ffb03a", "#ff4b3a"


def lignes_baie():
    y = 0.0
    for i, (g, n) in enumerate(MONTAGE): yield i, g, y, n * U; y += n * U


def materiel(T, sans=(), g0=0):
    """Façades des appareils montés dans la baie (12 de large)."""
    T.fond("#0d0e10"); w = T.w
    for i, g, y, h in lignes_baie():
        d = T.rect(0.10, y + 0.05, w - 0.10, y + h - 0.05, 0.06)
        if i in sans:
            T.mettre(d, "#070809", 1)
            for x in (0.35, w - 0.35):
                for k in range(int(h / 0.52)): T.mettre(T.rect(x - 0.10, y + 0.2 + 0.52 * k, x + 0.10, y + 0.42 + 0.52 * k), "#3b3f44", 0.9)
            continue
        c = {"brassage": "#2b2e33", "reseau": "#30353b", "vide": "#202226", "disques": "#3a3e44", "lames": "#2a2d31", "baie": "#34383d", "onduleur": "#26282c"}[g]
        T.mettre(d, c, 1, haut=0.12, rond=0.08); T.b += 0.12 * T.m(d)
        for x in (0.32, w - 0.32): T.mettre(T.rect(x - 0.20, y + 0.10, x + 0.20, y + h - 0.10, 0.05), "#4a4f55", 0.9, haut=0.05, rond=0.05); T.vis(x, y + h / 2, 0.11)
        if g in ("brassage", "reseau"):
            for k in range(12): x = 1.0 + k * 0.80 + 0.12 * (k // 6); T.mettre(T.rect(x, y + 0.22, x + 0.56, y + h - 0.26, 0.03), "#08090a", 1, haut=-0.05); T.mettre(T.rect(x + 0.12, y + 0.22, x + 0.44, y + 0.34), "#8b8f6a", 0.7)
        elif g == "vide":
            for k in range(3): T.mettre(T.rect(1.2, y + 0.22 + 0.24 * k, w - 1.2, y + 0.32 + 0.24 * k), "#0a0b0c", 0.8)
        elif g == "disques":
            for k in range(8): x = 1.0 + k * 1.22; e = T.rect(x, y + 0.22, x + 1.12, y + h - 0.24, 0.05); T.mettre(e, "#15171a", 1, haut=0.05, rond=0.06); T.mettre(np.maximum(e + 0.12, np.abs((T.t * 3.2) % 1 - 0.5) - 0.22), "#3a3f45", 0.8); T.mettre(T.rect(x + 0.08, y + h - 0.55, x + 1.04, y + h - 0.40), "#6b7279", 0.9)
        elif g == "lames":
            for k in range(8): x = 0.95 + k * 1.27; e = T.rect(x, y + 0.2, x + 1.18, y + h - 0.7, 0.05); T.mettre(e, "#1b1d21", 1, haut=0.10, rond=0.08); T.mettre(np.maximum(e + 0.16, np.maximum(np.abs((T.t * 2.4) % 1 - 0.5) - 0.20, y + 1.4 - T.t)), "#090a0b", 0.95); T.mettre(T.rect(x + 0.2, y + 0.4, x + 0.98, y + 0.62, 0.04), "#b9bec2", 0.8)
            T.mettre(T.rect(1.0, y + h - 0.55, w - 1.0, y + h - 0.25), "#0a0b0c", 0.9)
        elif g == "baie":
            for k in range(3):
                for j in range(4): x, yy = 1.0 + j * 2.45, y + 0.25 + k * 1.22; e = T.rect(x, yy, x + 2.32, yy + 1.08, 0.06); T.mettre(e, "#17191c", 1, haut=0.08, rond=0.08); T.mettre(np.maximum(e + 0.14, np.abs((T.s * 2.6) % 1 - 0.5) - 0.24), "#2d3136", 0.9); T.mettre(T.rect(x + 1.95, yy + 0.2, x + 2.18, yy + 0.88, 0.04), "#7b8289", 0.85)
        else:
            T.mettre(T.rect(w / 2 - 1.7, y + 0.7, w / 2 + 1.7, y + 2.0, 0.08), "#0b1712", 1, haut=-0.06, rond=0.05)
            for k in range(9): T.mettre(T.rect(1.0, y + 2.5 + 0.17 * k, w - 1.0, y + 2.58 + 0.17 * k), "#0a0b0c", 0.8)
    T.grain(0.03, 6, 3, 2)


def voyants(T, sans=(), part=1.0, g0=3):
    """Voyants allumés, le reste transparent (matière lumineuse)."""
    vide(T); r = np.random.default_rng(g0); w = T.w
    def led(x, y, c, l=0.34, h=0.24):
        if r.random() > part: return
        k = T.m(T.rect(x - l / 2, y - h / 2, x + l / 2, y + h / 2), 0.05); T.c = mel(T.c, hexa(c), k); T.a = np.maximum(T.a, k)
    for i, g, y, h in lignes_baie():
        if i in sans: continue
        if g == "reseau":
            for k in range(12): led(1.28 + k * 0.80 + 0.12 * (k // 6), y + h - 0.13, VERT if r.random() < 0.8 else AMBRE, 0.36, 0.20) if r.random() < 0.8 else None
        elif g == "disques":
            for k in range(8): led(1.25 + k * 1.22, y + 0.42, BLEU if r.random() < 0.85 else AMBRE, 0.36, 0.22)
            led(w - 0.72, y + 0.5, VERT, 0.24, 0.24)
        elif g == "lames":
            for k in range(8): led(1.35 + k * 1.27, y + 1.02, VERT, 0.44, 0.22); led(1.75 + k * 1.27, y + 1.02, BLEU, 0.22, 0.22) if r.random() < 0.6 else None
        elif g == "baie":
            for k in range(3):
                for j in range(4): led(1.3 + j * 2.45, y + 0.44 + k * 1.22, VERT if r.random() < 0.9 else ROUGE_, 0.34, 0.24)
        elif g == "onduleur":
            for a, b, l in ((-1.3, 1.0, 0.9), (0.0, 1.0, 1.1), (-0.9, 1.45, 1.6), (0.9, 1.45, 0.5)): led(w / 2 + a, y + b, "#7fe6a0", l, 0.20)
            led(w / 2 + 2.3, y + 1.0, AMBRE, 0.3, 0.3)
    T.g[:] = 1


def noir(T): tole(T, NOIR, 5, 0.45, "#5a5e63", 0.08, 0.14)


def baie(o, sans=(), allume=1.0, fils=True, porte=False, dessous=False, p=13.4):
    """Armoire 19 pouces, 14 x 31 ; avant vers +z, coin bas gauche avant en (0, 0, 0)."""
    def flanc(T):
        noir(T); contour(T, 0.7, 0.10, 0.5)
        for j in range(2):
            y = 5.0 + 15.5 * j
            for k in range(9): T.mettre(T.rect(3.0, y + 0.62 * k, T.w - 3.0, y + 0.30 + 0.62 * k, 0.12), "#08090a", 0.9, haut=-0.05, rond=0.05)
        poussiere(T, 0.10, 7)
    def arriere(T):
        noir(T); d = T.rect(0.9, 1.0, T.w - 0.9, T.h_ - 1.4, 0.2); contour(T, 0.4, 0.12, 0.6); T.mettre(np.maximum(d, np.hypot((T.s * 1.7) % 1 - 0.5, (T.t * 1.7) % 1 - 0.5) - 0.30), "#050606", 0.95); T.mettre(T.rect(T.w - 0.85, T.h_ / 2 - 1.2, T.w - 0.45, T.h_ / 2 + 1.2, 0.1), "#8d9297", 0.95, haut=0.05, rond=0.05)
    def toit(T):
        noir(T); contour(T, 0.6, 0.10, 0.4)
        for x in (T.w * 0.3, T.w * 0.7): T.mettre(T.disque(x, T.h_ * 0.42, 2.1), "#0a0b0c", 1, haut=-0.08, rond=0.1); T.mettre(np.maximum(T.disque(x, T.h_ * 0.42, 2.1), np.abs((np.hypot(T.s - x, T.t - T.h_ * 0.42) * 1.6) % 1 - 0.5) - 0.16), "#53585e", 0.9)
        poussiere(T, 0.16, 8)
    o.boite((0, 0, -p), (14, 31, -0.01), noir, "gdhr" + ("b" if dessous else ""), g=(flanc, {"D": 3.2}), d=(flanc, {"D": 3.2}), h=(toit, {"D": 3.5}), r=(arriere, {"D": 4}), cle="baie", D=3)
    cle = "_".join(map(str, sans)) or "tout"
    o.boite((1, 1.6, -1.0), (13, 1.6 + 27 * U + 0.02, -0.9), None, "a", a=(lambda T: materiel(T, sans), {"D": 6.5, "cle": ("mat", cle), "rond": 0.0, "ao": 0.6}))
    # montants et traverses de l'avant
    for x in (0, 13): o.boite((x, 0, -1), (x + 1, 31, 0), noir, "a" + ("d" if x == 0 else "g"), D=4, cle="mont%d" % (x > 0))
    o.boite((1, 0, -1), (13, 1.6, 0), noir, "ah", D=4, cle="plinthe"); o.boite((1, 1.6 + 27 * U, -1), (13, 31, 0), noir, "ab", D=4, cle="bandeau")
    if allume: o.boite((1, 1.6, -0.9), (13, 1.6 + 27 * U + 0.02, -0.80), None, "", a=(lambda T: voyants(T, sans, allume), {"D": 6.5, "lum": True, "ao": 0.0, "rond": 0.0, "relief": 0.0, "nettete": 0.0, "cle": ("leds", cle, allume)}))
    if fils:
        def nappe(T):
            vide(T); C = ["#2f63b5", "#d0a52a", "#2f63b5", "#8c9095", "#b5302a", "#2f63b5", "#3b8a48"]
            for k in range(9): x = 0.6 + 1.25 * k; b = 3.0 + 0.55 * ((k * 3) % 5); cable(T, [(x, 0.4), (x + 0.1, 1.2), (x + (0.8 if k % 2 else -0.4), b * 0.7), (11.2 if k > 4 else 0.35 + 0.1 * k, b), (11.4 if k > 4 else 0.3 + 0.1 * k, 8.6)], 0.34, C[k % 7])
        o.boite((1.2, 21.0, -0.75), (12.8, 30.0, -0.55), None, "", a=(nappe, {"D": 6, "ao": 0.0, "rond": 0.0, "cle": ("nappe",)}))


@meuble("baie_serveurs", (1, 2, 1), matiere="metal", noms=("Baie de serveurs", "Server Rack", "Серверная стойка"))
def baie_serveurs(o):
    with o.place(1, 0, 14.4): baie(o)
    o.solide((1, 0, 1, 15, 31, 14.4))


def serveur(o, l=11.4, h=2.0, p=10.0, faces="agdhr"):
    """Un serveur sorti de la baie, avant en z = 0."""
    def f(T):
        T.fond("#3a3e44"); T.b += 0.1
        for k in range(8): x = 0.7 + k * 1.25; e = T.rect(x, 0.22, x + 1.12, T.h_ - 0.24, 0.05); T.mettre(e, "#15171a", 1, haut=0.05, rond=0.06); T.mettre(np.maximum(e + 0.12, np.abs((T.t * 3.2) % 1 - 0.5) - 0.22), "#3a3f45", 0.8); T.mettre(T.rect(x + 0.08, T.h_ - 0.55, x + 1.04, T.h_ - 0.40), "#6b7279", 0.9)
    def t(T): acier(T, "#8b9094", 9, "t", 0.2); contour(T, 0.3, 0.08, 0.4); T.mettre(T.rect(0.8, T.h_ * 0.55, T.w * 0.5, T.h_ * 0.8, 0.1), "#c9c5b4", 0.9); lignes(T, 1.0, T.h_ * 0.57, T.w * 0.46, T.h_ * 0.78, 0.4, ep=0.14, g=3)
    with o.piece("serveur%d" % round(p)): o.boite((0, 0, -p), (l, h, 0), avec(acier, "#7d8286", 8, "s", 0.2), faces, a=(f, {"D": 6}), h=(t, {"D": 3.5}), D=3)


@meuble("baie_serveurs_eteinte", (1, 2, 1), matiere="metal", noms=("Baie de serveurs éteinte", "Dead Server Rack", "Обесточенная серверная стойка"))
def baie_serveurs_eteinte(o):
    with o.place(1, 0, 14.0):
        baie(o, (6, 8), 0, False)
        y = 1.6 + 27 * U - sum(n for _, n in MONTAGE[:10]) * U
        with o.place(1.3, y, 2.6, rx=2.5): serveur(o, 11.4, 1.95, 4.0, "agdhb")
        def fils(T):
            vide(T)
            for k, (x, c, l) in enumerate(((1.2, "#2f63b5", 9.5), (2.0, "#d0a52a", 7.0), (6.8, "#1f2226", 11.4), (9.4, "#8c9095", 8.4), (10.2, "#2f63b5", 10.8))): cable(T, [(x, 0.1), (x + 0.6, l * 0.35), (x - 0.3, l * 0.75), (x + 0.5 * (-1) ** k, l)], 0.36, c)
        o.boite((1.2, 13.2, -0.8), (12.8, 25.0, -0.35), None, "", a=(fils, {"D": 5.5, "ao": 0.0, "rond": 0.0}))
    o.solide((1, 0, 0.6, 15, 31, 14.2))


@meuble("baie_serveurs_ouverte", (1, 2, 1), matiere="metal", noms=("Baie de serveurs ouverte", "Open Server Rack", "Открытая серверная стойка"))
def baie_serveurs_ouverte(o):
    with o.place(1, 0, 10.6):
        baie(o, (3, 8), 0.75, True, p=10.4)
        def grille(T):
            noir(T); d = T.rect(0.8, 0.8, T.w - 0.8, T.h_ - 0.8, 0.15); T.mettre(np.maximum(d, np.hypot((T.s * 1.6) % 1 - 0.5, (T.t * 1.6) % 1 - 0.5) - 0.33), "#050606", 0.95); T.mettre(T.rect(T.w - 0.7, T.h_ / 2 - 1.6, T.w - 0.3, T.h_ / 2 + 1.6, 0.1), "#8d9297", 0.95, haut=0.05, rond=0.05)
        for s, x, a in ((1, 0.1, -98), (-1, 13.9, 112)):
            with o.place(x, 0, 0.1, ry=a): o.boite((min(0, s * 6.8), 0.8, -0.2), (max(0, s * 6.8), 30.4, 0.2), noir, "arh" + ("d" if s > 0 else "g"), a=(grille, {"D": 4, "cle": ("vantail", s)}), r=(grille, {"D": 4, "cle": ("vantail", -s)}), D=3, cle="vt%d" % s)
    def sol(T):
        vide(T)
        for k, (c, P) in enumerate((("#1f2226", [(1.5, 0), (2.2, 3.2), (6.0, 4.6), (9.4, 3.0), (12.2, 5.6)]), ("#2f63b5", [(4, 0), (3.2, 2.6), (6.4, 5.6), (11.0, 4.8), (10.2, 2.2), (7.6, 2.8)]), ("#d0a52a", [(9.5, 0), (10.4, 2.6), (7.2, 3.6), (4.6, 2.2), (2.2, 5.4)]))): cable(T, P, 0.40, c)
    o.plan([(1.4, 0.10, 10.7), (14.6, 0.10, 10.7), (14.6, 0.10, 16.9), (1.4, 0.10, 16.9)], sol, D=6, ao=0.0)
    def pend(T):
        vide(T)
        for k, (x, c, l) in enumerate(((3.0, "#1f2226", 12.6), (4.4, "#2f63b5", 12.7), (7.4, "#d0a52a", 12.6), (8.6, "#8c9095", 8.6))): cable(T, [(x, 0.0), (x + 0.9, l * 0.3), (x - 0.5, l * 0.7), (x + 0.4, l)], 0.38, c)
    o.boite((2.2, 0.1, 10.8), (13.8, 12.8, 11.2), None, "", a=(pend, {"D": 5.5, "ao": 0.0, "rond": 0.0}))
    o.solide((1, 0, 0.2, 15, 31, 10.8), (0.4, 0, 10.8, 1.6, 31, 16), (14.4, 0, 10.8, 16, 31, 16))


@meuble("baie_serveurs_tombee", (1, 1, 2), matiere="metal", noms=("Baie de serveurs tombée", "Toppled Server Rack", "Упавшая серверная стойка"))
def baie_serveurs_tombee(o):
    with o.place(0, 0, 0, ry=-3, pivot=(8, 0, 16)):
        with o.place(0, 0, 0, rz=4, pivot=(1, 0, 0)):
            with o.place(1, 0, 31.2, rx=-90, sol=0): baie(o, (4, 9), 0, True, dessous=True, p=11.0)               # sur le dos, le pied vers nous
    with o.place(2.0, 0, 21.0, ry=24, rx=7, rz=-6, sol=11.0): serveur(o)
    def tas(T):
        vide(T)
        for c, P in (("#1f2226", [(0.8, 0.6), (3.0, 2.4), (8.0, 1.2), (12.4, 2.6), (15.0, 1.0)]), ("#2f63b5", [(2.0, 3.4), (6.0, 2.2), (10.0, 3.5), (14.4, 2.4)])): cable(T, P, 0.42, c)
    o.plan([(0.2, 0.08, 28.0), (15.8, 0.08, 28.0), (15.8, 0.08, 32.4), (0.2, 0.08, 32.4)], tas, D=5, ao=0.0)
    o.solide((1, 0, 0.6, 15.2, 11.8, 31), (2, 11.8, 11, 14, 14.6, 22))


@meuble("cables_au_sol", (1, 1, 1), matiere="carton", traversable=True, noms=("Câbles au sol", "Loose Cables", "Кабели на полу"))
def cables_au_sol(o):
    def bas(T):
        vide(T)
        for c, e, P in (("#1b1d20", 0.62, [(0, 5.0), (3.4, 5.6), (6.0, 9.6), (10.8, 10.6), (13.4, 7.0), (10.6, 3.4), (6.6, 4.8), (6.4, 9.0), (10.0, 13.0), (16, 12.4)]), ("#2f63b5", 0.42, [(2.0, 16), (2.8, 12.4), (6.8, 11.2), (9.4, 7.4), (7.6, 3.8), (3.6, 3.6), (2.6, 7.0), (5.6, 9.6)]), ("#7d8186", 0.42, [(16, 3.4), (12.6, 4.4), (11.0, 8.6), (12.8, 12.0), (15.0, 9.8)]), ("#24272b", 0.62, [(8.8, 0), (9.6, 2.8), (13.4, 3.2), (14.2, 6.6)])): cable(T, P, e, c)
    def hautc(T):
        vide(T)
        for c, e, P in (("#d0a52a", 0.42, [(1.2, 1.4), (4.6, 2.4), (8.0, 6.2), (6.4, 10.8), (3.0, 10.2), (2.6, 6.8), (6.0, 5.6), (11.2, 6.6), (14.2, 14.6)]), ("#1b1d20", 0.62, [(12.6, 0.4), (11.6, 3.0), (8.4, 4.2), (5.2, 7.6), (6.6, 12.2), (10.2, 14.0)]), ("#a53029", 0.42, [(4.4, 14.8), (7.0, 13.4), (11.4, 9.4), (15.2, 8.6)])): cable(T, P, e, c)
    o.plan([(0, 0.10, 0), (16, 0.10, 0), (16, 0.10, 16), (0, 0.10, 16)], bas, D=8, ao=0.0); o.plan([(0.3, 0.62, 0.6), (15.6, 0.30, 0.2), (15.8, 0.55, 15.6), (0.2, 0.28, 15.8)], hautc, D=8, ao=0.0)
    def prise(T):
        plastique(T, "#d6d3c8", 3, 0.2)
        for k in range(4): x = 0.9 + 1.25 * k; T.mettre(T.disque(x, T.h_ / 2, 0.48), "#b9b5a8", 1, haut=-0.06, rond=0.1); T.mettre(np.minimum(T.disque(x - 0.18, T.h_ / 2, 0.09), T.disque(x + 0.18, T.h_ / 2, 0.09)), "#121314", 1)
        T.mettre(T.rect(T.w - 0.75, T.h_ / 2 - 0.35, T.w - 0.3, T.h_ / 2 + 0.35, 0.05), "#8e2a22", 1, haut=0.05, rond=0.05)
    with o.place(11.0, 0, 11.6, ry=33): o.boite((-3.0, 0, -0.75), (3.0, 1.0, 0.75), avec(plastique, "#cfcbbf", 3, 0.15), "agdh", h=(prise, {"D": 7}), D=4)
    o.solide((1, 0, 1, 15, 1, 15))


@meuble("chemin_cables", (1, 1, 1), matiere="metal", traversable=True, sol=False, noms=("Chemin de câbles", "Cable Tray", "Кабельный лоток"))
def chemin_cables(o):
    def fil(T, pas=2.0, tr=1.0):
        vide(T); d = np.minimum(np.abs((T.s / pas) % 1 - 0.5) * pas, np.abs((T.t / tr + 0.5) % 1 - 0.5) * tr) - 0.13; k = T.m(d, 0.2); T.c = mel(T.c, hexa("#9ea3a7") * (0.8 + 0.3 * k)[..., None], k); T.a = np.maximum(T.a, k)
    def nappe(T):
        T.fond("#141517"); C = ["#1f2226", "#2f63b5", "#26292d", "#1f2226", "#8a8e92", "#2f63b5", "#1c1e21", "#c79d2b", "#26292d", "#1f2226"]; n = max(1, round(T.h_ / 0.66))
        for i in range(n):
            y = (i + 0.5) * T.h_ / n + 0.10 * np.sin(2 * math.pi * T.s / 16 * (1 + i % 2) + i); d = np.abs(T.t - y) - 0.31; r = np.clip(-d / 0.31, 0, 1); T.c = mel(T.c, np.clip(hexa(C[(i * 7) % 10])[None, None] * (0.6 + 0.65 * np.sqrt(r))[..., None], 0, 1), T.m(d, 0.3))
        T.mettre(np.abs(T.s - 8) - 0.16, "#0c0d0e", 0.7, haut=0.05, rond=0.05)
    f1, f2 = (lambda T: fil(T, 2.0, 1.0)), (lambda T: fil(T, 2.0, 0.95)); g = avec(acier, "#8f9498", 4, "t")
    o.boite((0, 11.0, 4.5), (16, 11.02, 11.5), None, "", b=(f1, {"D": 5, "ao": 0.0, "rond": 0.0, "double": True}))
    for z, q in ((4.5, "r"), (11.5, "a")): o.boite((0, 11.0, z - 0.01), (16, 12.9, z + 0.01), None, "", **{q: (f2, {"D": 5, "ao": 0.0, "rond": 0.0, "double": True, "cle": ("bordc",)})})
    o.boite((0, 11.2, 4.9), (16, 12.4, 11.1), nappe, "ahrb", D=4, a=(nappe, {"cle": ("npc",), "D": 4}), r=(nappe, {"cle": ("npc",), "D": 4}), h=(nappe, {"cle": ("nph",), "D": 4, "rond": 0.0, "ao": 0.5}), b=(nappe, {"cle": ("nph",), "D": 4, "rond": 0.0, "ao": 0.5}))
    for z in (4.1, 11.9): o.boite((7.8, 10.6, z - 0.2), (8.2, 16, z + 0.2), g, "agdr", D=4, cle="tige")
    o.boite((7.6, 10.5, 3.8), (8.4, 10.98, 12.2), g, "gdbar", D=4)
    o.solide((0, 10.5, 4, 16, 13, 12))
