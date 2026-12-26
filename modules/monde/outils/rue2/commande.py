"""Postes de commande : pupitres, moniteur, console radar, table tactique."""
from outils_rue2 import *

TOL = "#8b907f"
to = avec(tole, TOL, 81, 0.5, sale=0.10)


def bouton(T, x, y, w, h, c, allume=False):
    T.mettre(T.rect(x, y, x + w, y + h, 0.10), "#121314", 1, haut=0.03, rond=0.03); k = hexa(c); T.mettre(T.rect(x + 0.10, y + 0.10, x + w - 0.10, y + h - 0.10, 0.08), k if allume else k * 0.72, 1, haut=0.16, rond=0.12)
    if allume: T.mettre(T.rect(x + 0.25, y + 0.2, x + w - 0.25, y + h * 0.45, 0.05), mel(k, [1, 1, 1], 0.5), 0.8)


def interrupteur(T, x, y, haut=True):
    T.mettre(T.disque(x, y, 0.34), "#a9adac", 1, haut=0.08, rond=0.1); q = -0.75 if haut else 0.75; T.mettre(T.trait(x, y, x, y + q) - 0.14, "#d9dcdb", 1, haut=0.20, rond=0.12); T.mettre(T.disque(x, y + q, 0.20), "#eceeed", 1)


def pupitre(o, allume):
    """Pupitre de deux cases : caisson, tablette inclinée couverte de commandes, casquette de voyants."""
    def devant(T):
        to(T); contour(T, 0.5, 0.12, 0.3)
        for x0 in (1.6, T.w / 2 + 0.8): d = T.rect(x0, 1.6, x0 + T.w / 2 - 2.4, T.h_ - 1.2, 0.2); rainure(T, d, 0.16); T.h += 0.05 * T.m(d); persiennes(T, x0 + 2.2, T.h_ - 4.6, x0 + T.w / 2 - 4.6, T.h_ - 1.8, 0.7); T.vis(x0 + 0.8, 2.4, 0.22); T.vis(x0 + T.w / 2 - 3.2, 2.4, 0.22)
        T.crasse(0.2, 82, 0.5, 1.0, (0.12, 0.11, 0.09))
    def flanc(T): to(T); contour(T, 0.4, 0.10, 0.2)
    def tablette(T):
        tole(T, "#6f746a", 83, 0.35, sale=0.08); T.ombre_bord(0.15, 0.4); C = ["#b9b4a2", "#b9b4a2", "#c9a02d", "#7d8f9c", "#b9b4a2"]; r = np.random.default_rng(7)
        for x0, x1 in ((0.7, 9.6), (10.4, 19.8), (20.6, T.w - 0.7)): T.mettre(T.rect(x0, 0.6, x1, T.h_ - 0.6, 0.15), "#787d72", 0.9, haut=0.08, rond=0.06)
        for j in range(3):
            for i in range(6): bouton(T, 1.3 + 1.35 * i, 1.2 + 1.45 * j, 1.1, 1.15, C[r.integers(5)], allume and r.random() < 0.35)
        T.mettre(T.rect(1.3, 5.9, 9.0, 7.4, 0.1), "#d8d4c4", 0.95); lignes(T, 1.5, 6.1, 8.8, 7.3, 0.5, g=3, ep=0.16)
        for i in range(4): x = 12.0 + 2.1 * i; cadran(T, x, 2.3, 0.82, (0.3, 0.55, 0.8, 0.45)[i] if allume else 0.0)
        for i in range(7): interrupteur(T, 11.4 + 1.25 * i, 5.4, (i * 3) % 4 > 0)
        for i in range(7): T.mettre(T.rect(11.0 + 1.25 * i, 6.5, 11.9 + 1.25 * i, 6.9), "#dcd8c9", 0.9)
        T.mettre(T.disque(22.8, 3.0, 1.35), "#c9a02d", 1, haut=0.05, rond=0.1); T.mettre(T.disque(22.8, 3.0, 0.95), "#a02a20", 1, haut=0.35, rond=0.5)
        for i in range(3): T.mettre(T.rect(25.6 + 1.6 * i, 1.4, 25.95 + 1.6 * i, 6.8, 0.1), "#0f1011", 1, haut=-0.1, rond=0.05); y = (2.4, 4.6, 3.4)[i]; T.mettre(T.rect(25.25 + 1.6 * i, y, 26.3 + 1.6 * i, y + 0.9, 0.12), "#d3d1c6", 1, haut=0.25, rond=0.15)
        bouton(T, 21.4, 5.6, 1.4, 1.2, "#4f9a55", allume); bouton(T, 23.2, 5.6, 1.4, 1.2, "#b3372c", False); T.usure("#a9a797", 0.5, 0.2, 84, 0.9)
    def casquette(T):
        tole(T, "#50554f", 85, 0.2); T.ombre_bord(0.25, 0.3); C = ("#7be07f", "#7be07f", "#ffc24a", "#7be07f", "#ff6a55")
        for x0 in (1.0, 16.6): T.mettre(T.rect(x0, 0.8, x0 + 13.6, T.h_ - 0.8, 0.15), "#1c1e1f", 1, haut=-0.08, rond=0.06)
        for k in range(20):
            for j in range(2): voyant(T, 1.8 + 1.25 * (k % 10) + 15.6 * (k // 10), 1.6 + 1.5 * j, 0.34, C[(k * 7 + j * 3) % 5], False)
    o.boite((0.4, 0.8, 1.2), (31.6, 8.0, 12.4), to, "agdr", a=(devant, {"D": 3.5}), g=(flanc, {"D": 2.5}), d=(flanc, {"D": 2.5}), D=2); o.boite((1.2, 0, 2.0), (30.8, 0.8, 11.6), avec(tole, "#26282a", 86, 0.2), "agdr", D=2)
    ch = avec(tole, "#6f746a", 83, 0.5); H, Z = 11.4, 7.0                          # haut et fond de la tablette inclinée
    o.plan([(0.2, H, Z), (31.8, H, Z), (31.8, 9.0, 15.0), (0.2, 9.0, 15.0)], tablette, D=5); o.plan([(0.2, 9.0, 15.0), (31.8, 9.0, 15.0), (31.8, 8.0, 15.0), (0.2, 8.0, 15.0)], ch, D=3.5); o.plan([(0.2, 8.0, 15.0), (31.8, 8.0, 15.0), (31.8, 8.0, 1.2), (0.2, 8.0, 1.2)], ch, D=1.5)
    for x, s in ((0.2, 0), (31.8, 1)):
        q = [(x, H, 1.2), (x, H, Z), (x, 9.0, 15.0), (x, 8.0, 15.0)]; q2 = [(x, H, 1.2), (x, 8.0, 15.0), (x, 8.0, 1.2), (x, 8.0, 1.2)]
        for a in (q, q2): o.plan(a if s == 0 else [a[1], a[0], a[3], a[2]], ch, D=2.5)
    o.boite((0.2, 8.0, 1.2), (31.8, 16.0, 6.6), to, "r", D=2)
    o.boite((0.2, H, 1.2), (31.8, 16.0, 6.6), to, "agdh", a=(casquette, {"D": 5}), h=(lambda T: (to(T), poussiere(T, 0.3, 87)), {"D": 2}), D=2)
    o.plan([(0.2, H, 6.6), (31.8, H, 6.6), (31.8, H, Z), (0.2, H, Z)], ch, D=2)
    if allume:                                                                     # quelques voyants vraiment lumineux
        C = {"v": "#8dff93", "o": "#ffc24a", "r": "#ff6a55"}
        for k, j, c in ((0, 0, "v"), (1, 0, "v"), (3, 1, "v"), (6, 0, "o"), (8, 1, "v"), (10, 0, "v"), (12, 1, "r"), (13, 0, "v"), (16, 0, "o"), (19, 1, "v")):
            x, y = 0.2 + 1.8 + 1.25 * (k % 10) + 15.6 * (k // 10), 16.0 - 1.6 - 1.5 * j; o.plan([(x - 0.34, y + 0.34, 6.66), (x + 0.34, y + 0.34, 6.66), (x + 0.34, y - 0.34, 6.66), (x - 0.34, y - 0.34, 6.66)], uni(C[c], 0), lum=True, D=4, cle=("led", c))
    with o.place(26.6, 11.2, 9.2, rx=17):
        with o.piece("cahier"): o.boite((-2.4, 0, -1.7), (2.4, 0.35, 1.7), avec(papier, "#d9d5c8", 5), "agdh", h=(lambda T: feuille(T, 1, 21), {"D": 6}), D=4)
    o.solide((0.4, 0, 1.2, 31.6, 9.0, 14.8), (0.2, 9.0, 1.2, 31.8, 11.2, 8.6), (0.2, 11.2, 1.2, 31.8, 16, 6.6))


@meuble("pupitre_commande", (2, 1, 1), matiere="metal", noms=("Pupitre de commande", "Control Desk", "Пульт управления"), lumiere=5)
def pupitre_commande(o): pupitre(o, True)


@meuble("pupitre_commande_eteint", (2, 1, 1), matiere="metal", noms=("Pupitre de commande éteint", "Dead Control Desk", "Выключенный пульт"))
def pupitre_commande_eteint(o): pupitre(o, False)


@meuble("ecran_controle", (1, 1, 1), matiere="metal", noms=("Moniteur de contrôle", "Control Monitor", "Контрольный монитор"))
def ecran_controle(o):
    co = avec(plastique, "#b4b0a0", 91, 0.15); so = avec(tole, "#55594f", 92, 0.3)
    o.boite((3.4, 0, 4.0), (12.6, 1.0, 12.0), so, "agdh", D=3); o.boite((6.0, 1.0, 6.4), (10.0, 2.2, 10.0), so, "agdr", D=3)
    def face(T):
        co(T); e = T.rect(1.1, 0.9, T.w - 1.1, T.h_ - 2.4, 0.9); T.mettre(e, "#17191a", 1, haut=-0.25, rond=0.2); d = T.rect(1.6, 1.4, T.w - 1.6, T.h_ - 2.9, 0.8); T.mettre(d, "#10211a", 1, haut=0.10, rond=1.4)
        k = T.m(d); q = (T.s * 0.7 + T.t) / T.h_; T.c = mel(T.c, hexa("#9fb8ad"), k * (0.20 * lisse(0.42, 0.47, q) * lisse(0.80, 0.74, q))); T.c = mel(T.c, hexa("#3c5a4c"), 0.35 * k * lisse(1, 0, T.t / T.h_))
        lignes(T, 2.4, 2.4, T.w * 0.55, 5.4, 0.7, "#35604a", 0.55, 6, 0.2)
        for i in range(4): T.mettre(T.disque(T.w - 1.8 - 1.2 * i, T.h_ - 1.2, 0.36), "#2b2d2e", 1, haut=0.15, rond=0.1)
        plaque(T, 1.4, T.h_ - 1.6, 4.2, T.h_ - 0.8, 3, "#8b887c"); T.crasse(0.12, 93)
    def flanc(T): co(T); persiennes(T, 1.2, 1.4, T.w - 1.0, 5.4, 0.7, "#2c2b27")
    with o.place(0, 2.2, 0, rx=-4, pivot=(8, 0, 8)):
        o.boite((1.4, 0, 8.4), (14.6, 11.0, 13.8), co, "agdhr", a=(face, {"D": 6}), D=3)
        o.boite((3.0, 0.6, 2.4), (13.0, 9.4, 8.4), co, "gdhr", g=(flanc, {"D": 3}), d=(flanc, {"D": 3}), D=2.5)
    fil(o, [(8, 4.0, 3.0), (8.6, 1.4, 1.4), (11.0, 0.3, 1.0)], 0.3, avec(caoutchouc), 4, 3)
    o.solide((1.4, 0, 2.4, 14.6, 13.4, 13.8))


@meuble("console_radar", (2, 2, 1), matiere="metal", noms=("Console radar", "Radar Console", "Консоль радара"), lumiere=7)
def console_radar(o):
    V = "#5f685a"; ve = avec(tole, V, 95, 0.5, sale=0.10)
    def flanc(T): ve(T); contour(T, 0.6, 0.12, 0.25); persiennes(T, 2.4, T.h_ * 0.6, T.w - 2.4, T.h_ * 0.6 + 4, 0.8)
    def haut(T):
        ve(T); contour(T, 0.4, 0.10, 0.25); c = (T.w / 2, 7.4)
        T.mettre(T.disque(*c, 6.7), "#1b1d1c", 1, haut=0.25, rond=0.4); T.mettre(T.disque(*c, 5.9), "#0b120e", 1, haut=-0.35, rond=0.3); [T.vis(c[0] + 6.3 * math.cos(a), c[1] + 6.3 * math.sin(a), 0.24) for a in np.arange(8) * math.pi / 4 + 0.39]
        for x0 in (1.4, T.w - 8.0):
            T.mettre(T.rect(x0, 1.2, x0 + 6.6, 13.6, 0.15), "#525b4e", 0.95, haut=0.06, rond=0.06)
            for i in range(3): cadran(T, x0 + 1.4 + 1.9 * i, 2.8, 0.72, (0.4, 0.7, 0.2)[i])
            for i in range(4): interrupteur(T, x0 + 1.1 + 1.45 * i, 5.8, i % 2 == 0)
            for j in range(2):
                for i in range(2): x, y = x0 + 1.9 + 2.8 * i, 8.6 + 2.8 * j; T.mettre(T.disque(x, y, 0.95), "#17191a", 1, haut=0.30, rond=0.25); T.mettre(T.trait(x, y, x + 0.55 * (-1) ** (i + j), y - 0.55) - 0.10, "#d8d9d2", 0.95)
        plaque(T, 1.8, 0.35, 5.2, 0.95, 4, "#b8b7aa")
    def tab(T):
        tole(T, "#565e51", 96, 0.4); T.ombre_bord(0.15, 0.4)
        for j in range(4):
            for i in range(14): T.mettre(T.rect(2.0 + 1.15 * i, 1.0 + 1.1 * j, 3.0 + 1.15 * i, 1.95 + 1.1 * j, 0.1), "#c4c1ae" if (i + j) % 5 else "#8f9a86", 1, haut=0.18, rond=0.15)
        T.mettre(T.disque(23.4, 3.2, 1.7), "#17191a", 1, haut=0.08, rond=0.1); T.mettre(T.disque(23.4, 3.2, 1.25), "#33383a", 1, haut=0.45, rond=1.0); [bouton(T, 26.2 + 1.7 * (i % 2), 1.3 + 1.7 * (i // 2), 1.4, 1.3, ("#c9a02d", "#b9b4a2", "#4f9a55", "#b3372c")[i], i == 2) for i in range(4)]
    def ecran(T):
        """Balayage : cercles, échos, traînée lumineuse."""
        T.fond("#04140b"); x, y = T.s - T.w / 2, T.t - T.h_ / 2; d = np.hypot(x, y); a = np.arctan2(-y, x); R = T.w / 2; q = ((a - 0.95) % (2 * math.pi)) / (2 * math.pi)
        T.c += hexa("#1f7a42") * (0.10 + 0.75 * np.clip(1 - q * 4.5, 0, 1) ** 1.6)[..., None]
        for r in (0.33, 0.66, 0.96): T.mettre(np.abs(d - R * r) - 0.05, "#2f9a58", 0.7)
        T.mettre(np.minimum(np.abs(x), np.abs(y)) - 0.045, "#2f9a58", 0.55); T.mettre(T.trait(T.w / 2, T.h_ / 2, T.w / 2 + R * 0.95 * math.cos(0.95), T.h_ / 2 - R * 0.95 * math.sin(0.95)) - 0.06, "#b6ffc9", 1)
        for r, t, s in ((0.52, 0.55, 0.30), (0.74, 0.30, 0.24), (0.80, 5.6, 0.30), (0.40, 3.9, 0.22), (0.62, 2.6, 0.26)): T.mettre(T.disque(T.w / 2 + R * r * math.cos(t), T.h_ / 2 - R * r * math.sin(t), s), "#c9ffd6", 0.95, doux=1.2)
        T.a = np.where(d > R * 0.985, 0.0, 1.0)
    o.boite((0.6, 11.0, 1.0), (31.4, 13.6, 9.0), ve, "gdr", D=2)
    o.boite((0.6, 0, 1.0), (31.4, 11.0, 11.0), ve, "agdr", g=(flanc, {"D": 2}), d=(flanc, {"D": 2}), a=(lambda T: (ve(T), contour(T, 0.6, 0.12, 0.3), [rainure(T, T.rect(1.4 + 10 * i, 1.4, 10.4 + 10 * i, T.h_ - 1.4, 0.2), 0.14) for i in range(3)]), {"D": 2.5}), D=2)
    o.plan([(0.6, 13.0, 9.0), (31.4, 13.0, 9.0), (31.4, 11.6, 15.6), (0.6, 11.6, 15.6)], tab, D=5); o.plan([(0.6, 11.6, 15.6), (31.4, 11.6, 15.6), (31.4, 10.6, 15.6), (0.6, 10.6, 15.6)], ve, D=3); o.plan([(0.6, 10.6, 15.6), (31.4, 10.6, 15.6), (31.4, 10.6, 11.0), (0.6, 10.6, 11.0)], ve, D=1.5)
    for x, s in ((0.6, 0), (31.4, 1)): q = [(x, 13.0, 9.0), (x, 11.6, 15.6), (x, 10.6, 15.6), (x, 10.6, 9.0)]; o.plan(q if s == 0 else [q[1], q[0], q[3], q[2]], ve, D=2.5)
    with o.place(0, 13.0, 0, rx=-5, pivot=(16, 0, 9.0)):
        o.boite((0.6, 0, 1.0), (31.4, 15.2, 9.0), ve, "agdhr", a=(haut, {"D": 5}), g=(flanc, {"D": 2}), d=(flanc, {"D": 2}), h=(lambda T: (ve(T), poussiere(T, 0.3, 97)), {"D": 2}), D=2)
        o.plan([(16 - 5.9, 13.7, 9.05), (16 + 5.9, 13.7, 9.05), (16 + 5.9, 1.9, 9.05), (16 - 5.9, 1.9, 9.05)], ecran, lum=True, D=6)
    o.boite((0.2, 28.2, 0.2), (31.8, 29.2, 11.4), ve, "agdhbr", D=2)
    o.solide((0.6, 0, 1.0, 31.4, 11.4, 15.4), (0.6, 11.4, 1.0, 31.4, 29.0, 10.0))


@meuble("table_tactique", (2, 1, 1), matiere="bois", noms=("Table tactique", "Tactical Table", "Тактический стол"))
def table_tactique(o):
    bo = avec(bois, "#8a7a52", "#665836", 101, "s", 3.6, 0.45, 0.4); fe = avec(tole, KAKI, 102, 0.6)
    def carte(T):
        """Carte d'état-major : relief, forêts, routes, tracés au crayon gras ; sans aucun nom."""
        T.fond("#ddd6bd"); q = bruit3(P3(T.s * 0.16, T.t * 0.16, 0.7), 1, 103, 3); T.c = mel(T.c, hexa("#a9b98a"), 0.8 * lisse(0.52, 0.56, bruit3(P3(T.s * 0.22, T.t * 0.22, 4.1), 1, 104, 3))); T.c = mel(T.c, hexa("#8fb0bd"), 0.95 * (q < 0.33))
        T.c = mel(T.c, hexa("#a27f55"), 0.55 * (np.abs(((q * 16) % 1) - 0.5) < 0.09) * (q > 0.35))
        for i in range(12): T.mettre(np.abs(T.s - 2.0 * i - 0.8) - 0.025, "#7f8a86", 0.5); T.mettre(np.abs(T.t - 2.0 * i - 0.6) - 0.025, "#7f8a86", 0.5)
        for a, c, e in (((0, 3.2, 6, 5.2), "#a03c2e", 0.12), ((6, 5.2, 13, 4.0), "#a03c2e", 0.12), ((13, 4.0, 22, 8.6), "#a03c2e", 0.12), ((8, 4.8, 9.6, 11), "#c9a65a", 0.09)): T.mettre(T.trait(*a) - e, c, 0.85)
        T.mettre(np.abs(T.disque(15.2, 6.6, 1.5)) - 0.12, "#1f3f86", 0.9); T.mettre(np.abs(T.disque(5.2, 7.6, 1.0)) - 0.12, "#a8231c", 0.9); T.mettre(T.trait(6.4, 7.4, 13.4, 6.8) - 0.12, "#a8231c", 0.9); T.mettre(np.minimum(T.trait(13.4, 6.8, 12.6, 6.2), T.trait(13.4, 6.8, 12.7, 7.5)) - 0.12, "#a8231c", 0.9)
        for x in (T.w / 3, 2 * T.w / 3): T.h -= 0.10 * np.exp(-((T.s - x) / 0.14) ** 2); T.c *= (1 - 0.14 * np.exp(-((T.s - x) / 0.22) ** 2))[..., None]
        T.ombre_bord(0.06, 0.3)
    o.boite((0.6, 11.0, 1.2), (31.4, 12.0, 15.2), bo, "agdhrb", h=(bo, {"D": 3}), b=(bo, {"D": 1}), D=3)
    for x in (2.6, 28.0): o.barre((x + 0.7, 0, 2.6), (x + 0.7, 11.0, 13.6), 1.1, 0.7, fe, "ahrb", haut=(1, 0, 0), D=2.5, cle="pied"); o.barre((x + 0.7, 0, 13.6), (x + 0.7, 11.0, 2.6), 1.1, 0.7, fe, "ahrb", haut=(1, 0, 0), D=2.5, cle="pied")
    o.barre((3.3, 5.5, 8.1), (28.7, 5.5, 8.1), 0.7, 0.7, fe, "ahrb", D=2.5)
    with o.place(11.6, 12.05, 8.4, ry=4): o.plan([(-10.4, 0, -5.8), (10.8, 0, -5.8), (10.8, 0, 5.8), (-10.4, 0, 5.8)], carte, D=5)
    ra = avec(tole, "#4d5340", 105, 0.7)
    def radio(T):
        ra(T); contour(T, 0.3, 0.10, 0.35); cadran(T, 1.7, 1.9, 1.05, 0.5, "#d9cf9a"); [T.mettre(T.disque(4.2 + 1.7 * i, 1.7, 0.62), "#151617", 1, haut=0.35, rond=0.2) for i in range(2)]; persiennes(T, 0.8, 3.6, 4.0, 6.0, 0.55); [interrupteur(T, 4.9 + 1.1 * i, 4.7, i % 2 == 0) for i in range(2)]; T.mettre(T.rect(4.4, 3.0, 6.8, 3.5), "#cfc9b4", 0.9)
    with o.place(26.4, 12, 5.6, ry=-14):
        o.boite((-3.8, 0, -2.4), (3.8, 6.6, 2.4), ra, "agdhr", a=(radio, {"D": 6}), D=3); o.boite((-2.6, 6.6, -0.4), (2.6, 7.3, 0.4), avec(caoutchouc), "agdh", D=3); tube(o, (3.0, 6.6, -1.6), (4.6, 15.6, -2.2), 0.14, avec(tole, "#23251f", 106, 0), 4, 3)
        fil(o, [(-3.6, 1.6, 2.4), (-4.6, 0.4, 4.0), (-2.4, 0.4, 5.6), (-0.6, 0.6, 5.0)], 0.20, avec(caoutchouc), 4, 4); o.boite((-0.8, 0, 4.2), (3.0, 1.1, 5.4), avec(plastique, "#1d1f1e", 107), "agdhr", D=4)
    ju = avec(plastique, "#2c2f2a", 108, 0.12)
    with o.place(4.4, 12.1, 12.0, ry=28):
        for x in (-1.0, 1.0): tube(o, (x, 0.95, -1.9), (x, 0.95, 1.5), 0.62, ju, 6, 5, "a", r1=0.95); o._bout_disque((x, 0.95, 1.52), 0.95)
        o.boite((-0.6, 0.6, -0.9), (0.6, 1.3, 0.6), ju, "ahr", D=4)
    with o.place(19.4, 12.1, 12.6, ry=-35): o.boite((-1.8, 0, -0.14), (1.8, 0.28, 0.14), uni("#a8231c"), "agdh", D=5)
    with o.place(16.6, 12.1, 3.6): o.cylindre((0, 0, 0), (0, 1, 0), [(0.95, 2.0), (0.85, 0)], 8, avec(tole, "#5a614b", 109, 0.8), D=5, haut=lambda T: T.fond("#1c130c")); o.boite((0.8, 0.5, -0.12), (1.5, 1.6, 0.12), avec(tole, "#5a614b", 109, 0.8), "ahr", D=5)
    o.solide((0.6, 10.6, 1.2, 31.4, 12.2, 15.2), (2.6, 0, 1.4, 4.4, 10.6, 14.4), (28.0, 0, 1.4, 29.8, 10.6, 14.4), (22.4, 12.2, 2.6, 30.4, 16, 8.6))


def _bout_disque(self, C, r):
    """Verre de jumelle, face à nous."""
    def v(T): T.fond("#141a22"); T.mettre(T.disque(T.w / 2, T.h_ / 2, r * 0.78), "#2f4a66", 1); T.mettre(T.disque(T.w * 0.38, T.h_ * 0.36, r * 0.26), "#a9c3d6", 0.9)
    self.plan([(C[0] - r * 0.7, C[1] + r * 0.7, C[2]), (C[0] + r * 0.7, C[1] + r * 0.7, C[2]), (C[0] + r * 0.7, C[1] - r * 0.7, C[2]), (C[0] - r * 0.7, C[1] - r * 0.7, C[2])], v, "verre", 7)


Meuble._bout_disque = _bout_disque
