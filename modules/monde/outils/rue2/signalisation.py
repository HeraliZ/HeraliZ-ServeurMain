"""Signalisation : feu tricolore, panneaux de route et de gare (formes des routes d'Europe, jamais un nom de lieu)."""
from outils_rue2 import *

galva = avec(acier, "#8b9092", 501, "t", 0.12); galva.__name__ = "galva"


def poteau(o, x=8.0, z=6.0, haut=30.6, r=0.6):
    """Tube galvanisé, bouchon, collerette au pied."""
    def g(T): galva(T); T.c = mel(T.c, hexa("#6a4a30"), 0.55 * lisse(3.5, 0.5, T.h_ - T.t + 1.6 * bruit3(T.P, 0.9, 503, 2)))
    tube(o, (x, 0, z), (x, haut, z), r, g, 6, 4, "b", cle=("poteau", haut), avant=(0, 0, -1)); o.cylindre((x, 0, z), (0, 1, 0), [(1.5, 0.35), (1.7, 0)], 6, avec(fonte, "#6b6e6c", 504, 0.4), D=4, haut=avec(fonte, "#6b6e6c", 504, 0.4))


def dos(T):
    """Dos d'un panneau : tôle galvanisée, rails de fixation, étiquette passée."""
    acier(T, "#7f8587", 505, "s", 0.10); T.crasse(0.25, 506, 0.6)
    for y in (0.30, 0.70): T.mettre(np.abs(T.t - T.h_ * y) - 0.55, "#94999a", 1, haut=0.35, rond=0.15); T.mettre(np.abs(np.abs(T.t - T.h_ * y) - 0.55) - 0.07, "#2c2e2f", 0.6)
    T.mettre(T.rect(T.w * 0.62, T.h_ * 0.46, T.w * 0.76, T.h_ * 0.54), "#c9c6b8", 0.7)


def vieilli(T, g=1, rouille=0.35, pale=0.18):
    """Panneau resté des années dehors : film passé, coulures, bord rouillé."""
    T.c = mel(T.c, hexa("#b9b4a6"), pale * bruit3(T.P, 0.35, g, 3)); q = bruit3(P3(T.P[..., 0] * 1.1, T.P[..., 1] * 0.13, g), 1, g + 1, 3); T.c = mel(T.c, hexa("#5b4a38"), 0.35 * lisse(0.60, 0.85, q)); T.c = mel(T.c, hexa("#7a4a28"), rouille * lisse(0.66, 0.80, bruit3(T.P, 0.45, g + 2, 4))); T.b += 0.12


@meuble("panneau_stop", (1, 2, 1), matiere="metal", noms=("Panneau stop", "Stop Sign", "Знак «Стоп»"))
def panneau_stop(o):
    def face(T):
        T.fond("#a5281f"); d = T.poly([(T.w / 2 + 6.9 / math.cos(math.pi / 8) * math.sin(math.pi / 8 + math.pi / 4 * i), T.h_ / 2 - 6.9 / math.cos(math.pi / 8) * math.cos(math.pi / 8 + math.pi / 4 * i)) for i in range(8)])
        T.mettre(-d - 0.75, "#e3ded0", 1); T.mettre(-d - 0.18, "#a5281f", 1); T.texte("STOP", T.w / 2, T.h_ / 2, 3.7, "#ece7da", etire=0.86); vieilli(T, 511, 0.45); impacts(T, 4, 5, 3.2)
    with o.place(rz=2.5, ry=-3, pivot=(8, 0, 6)):
        poteau(o, haut=30.4); R = 6.9 / math.cos(math.pi / 8); o.cylindre((8, 23.4, 6.9), (0, 0, 1), [(R, 0.4), (R, 0)], 8, galva, D=4, avant=(0, -1, 0), haut=face, bas=dos)
    o.solide((7.2, 0, 5.2, 8.8, 30, 6.8), (1.2, 16.6, 6.4, 14.8, 30.2, 7.6))


@meuble("panneau_virage", (1, 2, 1), matiere="metal", noms=("Panneau virage dangereux", "Dangerous Bend Sign", "Знак «Опасный поворот»"))
def panneau_virage(o):
    S = [(8.0, 30.6), (0.6, 17.8), (15.4, 17.8)]
    def tri(T, m=0.0):
        cx, cy = T.w / 2, T.h_ * 2 / 3; return T.poly([(cx + (x - cx) * (1 - m), cy + (y - cy) * (1 - m)) for x, y in ((T.w / 2, 0.0), (T.w, T.h_), (0.0, T.h_))])
    def face(T):
        T.fond("#a5281f"); T.mettre(tri(T, 0.30), "#e6e1d2", 1); w, h = T.w, T.h_; P = [(w * 0.44, h * 0.92), (w * 0.44, h * 0.72), (w * 0.56, h * 0.60), (w * 0.56, h * 0.50)]
        for a, b in zip(P[:-1], P[1:]): T.mettre(T.trait(*a, *b) - 0.62, "#17181a", 1)
        T.mettre(T.poly([(w * 0.56, h * 0.36), (w * 0.655, h * 0.52), (w * 0.465, h * 0.52)]), "#17181a", 1); vieilli(T, 521, 0.4); impacts(T, 3, 8, 3.8); T.a = np.where(tri(T) < 0, 1.0, 0.0)
    def arriere(T): dos(T); T.a = np.where(tri(T) < 0, 1.0, 0.0)
    with o.place(rz=-3, rx=-3, pivot=(8, 0, 6)):
        poteau(o, haut=28.6); z0, z1 = 6.8, 7.2; o.plan([(0.6, 30.6, z1), (15.4, 30.6, z1), (15.4, 17.8, z1), (0.6, 17.8, z1)], face, D=5); o.plan([(15.4, 30.6, z0), (0.6, 30.6, z0), (0.6, 17.8, z0), (15.4, 17.8, z0)], arriere, D=3)
        for (x0, y0), (x1, y1) in zip(S, S[1:] + S[:1]): o.plan([(x0, y0, z0), (x0, y0, z1), (x1, y1, z1), (x1, y1, z0)], galva, D=2, cle="tranche", double=True)
    o.solide((7.2, 0, 5.2, 8.8, 28, 6.8), (2.0, 17.8, 6.4, 14.0, 24, 7.6), (5.4, 24, 6.4, 10.6, 30, 7.6))


@meuble("panneau_limite", (1, 2, 1), matiere="metal", noms=("Panneau limite de vitesse", "Speed Limit Sign", "Знак ограничения скорости"))
def panneau_limite(o):
    def face(T):
        T.fond("#e6e1d2"); d = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); T.mettre(5.15 - d, "#a5281f", 1); T.texte("50", T.w / 2, T.h_ / 2, 5.0, "#17181a", etire=0.92); vieilli(T, 531, 0.35); bombe(T, [(3.4, 9.8), (7.0, 6.2), (11.6, 8.4)], 0.5, "#26426b", 3); impacts(T, 2, 12, 3.6)
    with o.place(rz=3.5, rx=2, pivot=(8, 0, 6)):
        poteau(o, haut=30.4); R = 6.8; o.cylindre((8, 23.6, 6.9), (0, 0, 1), [(R, 0.4), (R, 0)], 12, galva, D=4.5, avant=(0, -1, 0), haut=face, bas=dos)
    o.solide((7.2, 0, 5.2, 8.8, 30, 6.8), (1.6, 17, 6.4, 14.4, 30.2, 7.6))


@meuble("panneau_direction", (2, 3, 1), matiere="metal", noms=("Panneaux de direction", "Direction Signs", "Дорожные указатели"))
def panneau_direction(o):
    """Deux flèches sur deux mâts : la haute tient, la basse ne tient plus que par un collier."""
    L, H = 29.0, 7.6
    def fleche(sens, km, g, coul="#e2ddcd", trait="#1d1e20"):
        def forme(T, m=0.0): x0, x1, y0, y1 = m, T.w - m * 1.4, m, T.h_ - m; p = T.h_ * 0.52; return T.poly([(x0, y0), (x1 - p, y0), (x1, T.h_ / 2), (x1 - p, y1), (x0, y1)] if sens > 0 else [(x1, y0), (x0 + p, y0), (x0, T.h_ / 2), (x0 + p, y1), (x1, y1)])
        def f(T):
            T.fond(coul); T.mettre(np.abs(forme(T, 0.55)) - 0.17, trait, 1); a = 1.6 if sens > 0 else 5.0; nom_efface(T, a, T.h_ * 0.30, a + 14.4, T.h_ * 0.70, g, trait, 0.62); T.texte(km, a + 18.6, T.h_ * 0.5, T.h_ * 0.38, trait, force=0.9); vieilli(T, g + 3, 0.5); impacts(T, 4, g, 1.5); T.a = np.where(forme(T) < 0, 1.0, 0.0)
        def b(T): dos(T); q = T.s; T.s = T.w - T.s; d = forme(T); T.s = q; T.a = np.where(d < 0, 1.0, 0.0)
        return f, b
    def planche_(x, y, sens, km, g, **k):
        f, b = fleche(sens, km, g, **k); z0, z1 = 7.2, 7.6; o.plan([(x, y + H, z1), (x + L, y + H, z1), (x + L, y, z1), (x, y, z1)], f, D=4); o.plan([(x + L, y + H, z0), (x, y + H, z0), (x, y, z0), (x + L, y, z0)], b, D=2.5); p = H * 0.52; u, v = (x, x + L - p) if sens > 0 else (x + p, x + L)
        o.plan([(u, y + H, z0), (v, y + H, z0), (v, y + H, z1), (u, y + H, z1)], galva, D=2); o.plan([(u, y, z1), (v, y, z1), (v, y, z0), (u, y, z0)], galva, D=2)
    for x in (7.0, 24.0): poteau(o, x, 6.2, 46.0, 0.7)
    planche_(1.4, 37.6, 1, "7", 541)
    with o.place(rz=-9, pivot=(24.0, 30.0, 7.4)): planche_(1.6, 27.4, -1, "12", 547)
    for x, y in ((7.0, 39.4), (7.0, 43.4), (24.0, 39.4), (24.0, 43.4), (24.0, 30.0)): o.boite((x - 1.0, y - 0.35, 5.2), (x + 1.0, y + 0.35, 7.25), galva, "gdhbr", D=3, cle="collier")
    o.solide((6.2, 0, 5.4, 7.8, 46, 7.0), (23.2, 0, 5.4, 24.8, 46, 7.0), (1.4, 37.6, 6.8, 30.4, 45.2, 8.0), (2.0, 25.4, 6.8, 31.0, 37.0, 8.0))


@meuble("panneau_ville", (2, 2, 1), matiere="metal", noms=("Panneau d'entrée de ville", "Town Sign", "Знак начала населённого пункта"))
def panneau_ville(o):
    """Cadre rouge, fond blanc : le nom est mangé, quelqu'un l'a barré à la bombe."""
    def face(T):
        T.fond("#e4dfd0"); d = T.rect(0, 0, T.w, T.h_); T.mettre(-d - 1.05, "#a5281f", 1); nom_efface(T, 4.0, T.h_ * 0.34, T.w - 3.6, T.h_ * 0.66, 551, "#1d1e20", 0.42); vieilli(T, 552, 0.45); bombe(T, [(3.0, 2.4), (T.w - 4.0, T.h_ - 2.2)], 0.85, "#15161a", 4); bombe(T, [(T.w - 3.6, 2.6), (3.8, T.h_ - 2.6)], 0.85, "#15161a", 7); impacts(T, 5, 21, 2.0)
    with o.place(rx=-4, rz=1.2, pivot=(16, 0, 6)):
        for x in (6.0, 26.0): poteau(o, x, 6.0, 29.6, 0.7)
        o.boite((1.4, 16.6, 6.9), (30.6, 29.4, 7.4), galva, "gdhb", a=(face, {"D": 4.5}), r=(dos, {"D": 2.5}), D=2, rond=0.0)
    o.solide((5.2, 0, 5.2, 6.8, 29, 6.8), (25.2, 0, 5.2, 26.8, 29, 6.8), (1.4, 16.6, 5.4, 30.6, 29.4, 7.6))


@meuble("panneau_gare", (1, 2, 1), matiere="metal", noms=("Panneau de gare", "Railway Station Sign", "Знак «Вокзал»"))
def panneau_gare(o):
    """Carré bleu, train blanc vu de face."""
    def face(T):
        T.fond("#2b5078"); d = T.rect(0, 0, T.w, T.h_, 1.0); T.mettre(np.abs(d + 0.65) - 0.16, "#e6e3d8", 0.9); c, b = T.w / 2, "#e6e3d8"
        T.mettre(T.rect(c - 2.7, 2.6, c + 2.7, 9.2, 1.3), b, 1); T.mettre(T.rect(c - 1.9, 3.9, c + 1.9, 6.2, 0.4), "#2b5078", 1); T.mettre(T.rect(c - 0.75, 3.05, c + 0.75, 3.45, 0.1), "#2b5078", 1)
        for x in (-1.6, 1.6): T.mettre(T.disque(c + x, 7.7, 0.48), "#2b5078", 1); T.mettre(T.trait(c + x * 0.9, 9.4, c + x * 2.1, 11.9) - 0.26, b, 1)
        for y, l in ((10.0, 1.9), (11.1, 2.6)): T.mettre(T.rect(c - l, y - 0.18, c + l, y + 0.18), b, 1)
        vieilli(T, 561, 0.4, 0.25); impacts(T, 2, 31, 2.4)
    with o.place(rz=-1.5, pivot=(8, 0, 6)):
        poteau(o, haut=30.6); o.boite((1.4, 16.8, 6.9), (14.6, 30.0, 7.4), galva, "gdhb", a=(face, {"D": 5}), r=(dos, {"D": 3}), D=3, rond=0.0)
    o.solide((7.2, 0, 5.2, 8.8, 30, 6.8), (1.4, 16.8, 6.4, 14.6, 30.0, 7.6))


@meuble("feu_tricolore", (1, 3, 1), matiere="metal", noms=("Feu tricolore", "Traffic Light", "Светофор"))
def feu_tricolore(o):
    """Feu éteint sur son mât : trois optiques à visière, le rouge cassé ; boîtier des piétons sur le côté, bouton d'appel."""
    no = avec(tole, "#26292b", 571, 0.4, "#6b6f70", 0.14); ma = avec(peinture, "#4b5254", 572, 0.45, 0.2); fo = avec(fonte, "#55595a", 573, 0.35)
    o.cylindre((8, 0, 5.5), (0, 1, 0), [(2.0, 3.2), (2.4, 0)], 8, fo, D=4, haut=fo)
    def mat(T): ma(T); T.c = np.where((T.t > T.h_ - 14)[..., None], T.c * 0.82, T.c); [T.mettre(T.rect(0.1, T.h_ - q - 1.4, T.w - 0.1, T.h_ - q), c, 0.7) for q, c in ((15.6, "#b9b49c"), (18.2, "#8a5a4a"))]
    tube(o, (8, 3.0, 5.5), (8, 46.6, 5.5), 1.15, mat, 8, 3.5, "b", avant=(-1, 0, -0.6))
    def fond(T): no(T); d = T.rect(0.15, 0.15, T.w - 0.15, T.h_ - 0.15, 0.6); T.mettre(np.abs(d + 0.28) - 0.13, "#b8b4a8", 0.75)
    def optique(T, k):
        no(T); c = [hexa("#5c1914"), hexa("#6a4a12"), hexa("#1c4a2c")][k]; x, y = T.w / 2, T.h_ / 2; d = np.hypot(T.s - x, T.t - y); T.mettre(d - 2.0, "#0e0f10", 1, haut=-0.2, rond=0.2); T.mettre(d - 1.72, c, 1, haut=0.25, rond=1.5); g = np.abs((T.s * 2.2) % 1 - 0.5) + np.abs((T.t * 2.2) % 1 - 0.5); T.c *= np.where(d < 1.72, 0.82 + 0.30 * g, 1.0)[..., None]; T.mettre(T.disque(x - 0.65, y - 0.7, 0.32), "#c9cfcc", 0.55)
        if k == 0: T.mettre(T.poly([(x - 1.2, y - 0.9), (x + 0.5, y - 1.5), (x + 1.5, y - 0.1), (x + 0.4, y + 0.5), (x + 0.9, y + 1.3), (x - 0.5, y + 1.0), (x - 0.3, y - 0.1)]), "#0b0c0d", 1, haut=-0.3, rond=0.2); T.mettre(T.disque(x + 0.2, y - 0.2, 0.35), "#8d8a80", 0.9)
        poussiere(T, 0.2, 575)
    o.boite((3.6, 27.6, 6.9), (12.4, 46.0, 7.4), no, "gdhb", a=(fond, {"D": 4}), r=(no, {"D": 2}), D=2)
    o.boite((5.0, 28.6, 7.4), (11.0, 45.0, 10.0), no, "gdhb", D=3)
    for k in range(3): y = 42.2 - 5.4 * k; o.plan([(5.0, y + 2.75, 10.0), (11.0, y + 2.75, 10.0), (11.0, y - 2.65, 10.0), (5.0, y - 2.65, 10.0)], lambda T, k=k: optique(T, k), D=5)
    for k in range(3):
        y = 42.2 - 5.4 * k
        with o.place(0, 0, 0, rx=(0 if k else 14), pivot=(8, y + 2.2, 10)): o.cylindre((8, y, 9.9), (0, 0, 1), [(2.3, 2.6), (2.3, 0)], 8, no, D=3.5, avant=(0, 1, 0), garder=lambda i: i in (0, 1, 7), double=True, cle="visiere")
    for y in (30.4, 43.0): o.boite((7.2, y, 5.6), (8.8, y + 1.0, 7.0), fo, "gdhb", D=3, cle="patte")
    def pieton(T):
        no(T)
        for q, c in ((0.27, "#5c1914"), (0.73, "#1c4a2c")): y = T.h_ * q; T.mettre(T.rect(0.5, y - 1.7, T.w - 0.5, y + 1.7, 0.3), "#0e0f10", 1, haut=-0.1, rond=0.1); T.mettre(T.disque(T.w / 2, y - 0.95, 0.36), c, 1); T.mettre(T.trait(T.w / 2, y - 0.4, T.w / 2, y + 0.4) - 0.36, c, 1); [T.mettre(T.trait(T.w / 2, y + 0.3, T.w / 2 + s * 0.45, y + 1.35) - 0.17, c, 1) for s in (-1, 1)]
    with o.place(0, 0, 0, rz=-6, pivot=(9, 22, 5.5)): o.boite((9.4, 17.6, 3.6), (13.2, 25.8, 7.0), no, "gdhbr", a=(pieton, {"D": 5}), D=3); o.boite((8.6, 23.6, 4.8), (9.6, 24.6, 6.0), fo, "ahb", D=3)
    def appel(T): tole(T, "#b08a2c", 577, 0.6); T.mettre(T.disque(T.w / 2, T.h_ * 0.58, 0.62), "#8d9290", 1, haut=0.15, rond=0.3); T.mettre(T.rect(0.4, 0.4, T.w - 0.4, 1.0), "#26282a", 0.7)
    o.boite((6.9, 13.4, 6.3), (9.1, 17.0, 7.7), avec(tole, "#b08a2c", 577, 0.6), "gdhb", a=(appel, {"D": 6}), D=4)
    o.solide((6.4, 0, 3.9, 9.6, 46.6, 7.1), (3.6, 27.6, 6.6, 12.4, 46.0, 10.4), (9.2, 17.2, 3.4, 13.4, 26.0, 7.2))
