"""Rue : glissières, borne à incendie, égouts, corbeille, cabine, abribus, parcmètre, jardinière, boîte aux lettres."""
from outils_rue2 import *

alu = avec(acier, "#8f9596", 601, "s", 0.14); alu.__name__ = "alu"
galva = avec(acier, "#8b9092", 602, "t", 0.10); galva.__name__ = "galva"
sombre = avec(tole, "#34393b", 603, 0.6, "#8a8d8a", 0.16); sombre.__name__ = "sombre"

# ------------------------------------------------------------------------------------------------ glissières
W_ = [(11.8, 7.7), (10.9, 8.9), (9.9, 8.9), (8.9, 7.5), (7.9, 8.9), (6.9, 8.9), (6.0, 7.7)]                 # profil (hauteur, avancée) : le rail est au milieu de la case


def lisse_(T, i, j=0, rouille=0.30):
    """Tôle galvanisée du rail : vagues claires et sombres, boulons, rouille aux joints."""
    acier(T, "#959b9c", 611, "s", 0.12); T.c *= [0.98, 1.08, 0.78, 0.94, 1.06, 0.72][i]; q = np.minimum(T.P[..., 0] % 16, 16 - T.P[..., 0] % 16); T.c = mel(T.c, hexa("#7a4f30"), rouille * lisse(0.52, 0.72, bruit3(T.P, 0.6, 612, 3) + 0.18 * lisse(3, 0, q)))
    if i in (2, 3) and j == 0: [T.mettre(T.disque(x, T.h_ if i == 2 else 0, 0.55), "#6c6f6e", 1, haut=0.2, rond=0.3) for x in (3.0, 13.0)]
    T.mettre(q - 0.10, "#33383a", 0.55); poussiere(T, 0.22, 613)


def rail(o, S, cle, rouille=0.30):
    """Rail le long de stations S : (x, montée, avancée, inclinaison)."""
    def pt(s, k): x, dy, dz, a = s; y, z = W_[k]; y, z = y - 8.9, z - 8.2; c, n = math.cos(math.radians(a)), math.sin(math.radians(a)); return (x, 8.9 + dy + y * c - z * n, 8.2 + dz + y * n + z * c)
    for j, (a, b) in enumerate(zip(S[:-1], S[1:])):
        for i in range(6):
            q = [pt(a, i), pt(b, i), pt(b, i + 1), pt(a, i + 1)]; f = lambda T, i=i, j=j: lisse_(T, i, j, rouille)
            if len(S) == 2: o.plan(q, f, (cle, i, j), 3.5, double=True)
            else: o.plan([q[0], q[1], q[2], q[2]], f, (cle, i, j, 0), 3, double=True); o.plan([q[0], q[2], q[3], q[3]], f, (cle, i, j, 1), 3, double=True)


def pieu(o, x, z=5.2, haut=11.0, rz=0, rx=0):
    """Profilé en C planté dans le sol, entretoise vers le rail."""
    with o.place(0, 0, 0, rx=rx, rz=rz, pivot=(x, 0, z)):
        with o.piece("pieu"): o.boite((x - 1.2, 0, z - 0.9), (x + 1.2, haut, z + 0.9), avec(peinture, "#7d8384", 614, 0.7, 0.3), "agdrh", D=3); o.boite((x - 1.5, 7.2, z + 0.9), (x + 1.5, 10.6, z + 2.5), alu, "gdhb", D=3)


@meuble("glissiere", (1, 1, 1), matiere="metal", noms=("Glissière de sécurité", "Guard Rail", "Дорожное ограждение"))
def glissiere(o):
    pieu(o, 8); rail(o, [(0, 0, 0, 0), (16, 0, 0, 0)], "rail"); o.solide((0, 5.6, 6.6, 16, 12.0, 9.4), (6.6, 0, 4.2, 9.4, 11.0, 6.6))


@meuble("glissiere_bout", (1, 1, 1), matiere="metal", noms=("Bout de glissière", "Guard Rail End", "Конец ограждения"))
def glissiere_bout(o):
    """Le rail plonge et s'enterre vers la droite."""
    pieu(o, 3.0, haut=9.6); rail(o, [(0, 0, 0, 0), (5.5, -1.4, 0, 0), (16, -9.6, 0, 12)], "rail", 0.45)
    def terre(T): T.fond("#5c5140"); T.grain(0.16, 1.6, 615, 3); T.h += 0.6 * bruit3(T.P, 0.8, 616, 3)
    o.cylindre((14.2, 0, 8.2), (0, 1, 0), [(1.4, 1.5), (3.6, 0)], 7, terre, D=3, haut=terre); o.solide((0, 0, 4.2, 6, 11.0, 9.4), (6, 0, 6.6, 11, 7.0, 9.6), (11, 0, 6.0, 16, 3.0, 10.4))


@meuble("glissiere_pliee", (1, 1, 1), matiere="metal", noms=("Glissière enfoncée", "Bent Guard Rail", "Смятое ограждение"))
def glissiere_pliee(o):
    """Une voiture est rentrée dedans : pieu couché, rail plié vers l'arrière."""
    pieu(o, 8.4, z=2.6, rx=-32, rz=9); rail(o, [(0, 0, 0, 0), (4.6, -0.8, -2.2, 10), (9.0, -2.6, -5.2, 26), (12.6, -1.0, -2.6, 12), (16, 0, 0, 0)], "rail", 0.55); o.solide((0, 3.4, 1.4, 16, 11.4, 9.0))


# ------------------------------------------------------------------------------------------------ borne à incendie, égouts
@meuble("borne_incendie", (1, 1, 1), matiere="metal", noms=("Borne à incendie", "Fire Hydrant", "Пожарный гидрант"))
def borne_incendie(o):
    ro = avec(peinture, "#a02b20", 621, 0.75, 0.22); ch = avec(fonte, "#80837f", 622, 0.30); so = avec(fonte, "#5c5f5d", 623, 0.45)
    def base(T): so(T); [T.vis(T.w / 2 + 3.6 * math.cos(a), T.h_ / 2 + 3.6 * math.sin(a), 0.5, "#8b8a84") for a in np.arange(6) * math.pi / 3]
    def ecrou(T): ch(T)
    with o.place(rz=-3.5, rx=2, pivot=(8, 0, 8)):
        o.cylindre((8, 0, 8), (0, 1, 0), [(4.5, 1.1), (4.5, 0)], 8, so, D=4, haut=base); o.cylindre((8, 1.1, 8), (0, 1, 0), [(2.7, 9.6), (2.7, 0)], 8, ro, D=5, avant=(0, 0, -1))
        def collier(T): ro(T); T.mettre(np.abs(T.t - T.h_ / 2) - 0.12, "#571710", 0.7)
        o.cylindre((8, 5.0, 8), (0, 1, 0), [(3.4, 1.1), (3.4, 0)], 8, collier, D=5, haut=ro, avant=(0, 0, -1))
        o.cylindre((8, 10.7, 8), (0, 1, 0), [(1.0, 3.2), (2.6, 2.3), (3.5, 0.9), (3.5, 0)], 8, ro, D=5, bas=ro, avant=(0, 0, -1)); o.cylindre((8, 13.7, 8), (0, 1, 0), [(0.75, 1.5), (0.75, 0)], 4, ecrou, D=5, haut=ecrou)
        def bouchon(T): ch(T); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, T.w * 0.34)) - 0.10, "#33373a", 0.6); T.mettre(T.rect(T.w / 2 - 0.55, T.h_ / 2 - 0.55, T.w / 2 + 0.55, T.h_ / 2 + 0.55, 0.1), "#a5a69f", 1, haut=0.3, rond=0.2)
        o.cylindre((8, 8.4, 10.4), (0, 0, 1), [(2.2, 2.4), (2.2, 0.8), (1.7, 0)], 8, ch, D=5, haut=bouchon)
        for s in (-1, 1): o.cylindre((8 + 2.4 * s, 8.6, 8), (s, 0, 0), [(1.5, 1.7), (1.3, 0)], 6, ch, D=5, haut=bouchon, cle="lateral")
        def chaine(T): T.fond("#77796f"); T.a[:] = 0; P = [(0.4, 0.4), (0.9, 2.6), (2.3, 3.6), (3.8, 2.4), (4.4, 0.4)]; q = np.min([T.trait(*a, *b) for a, b in zip(P[:-1], P[1:])], 0); T.a = np.where((q < 0.24) & (((T.s + T.t) * 1.4) % 1 < 0.72), 1.0, 0.0)
        ajouree(o.plan([(4.4, 9.2, 10.9), (9.2, 9.2, 11.9), (9.2, 4.9, 11.9), (4.4, 4.9, 10.9)], chaine, D=6, double=True))
    o.solide((3.8, 0, 3.8, 12.2, 1.2, 12.2), (4.2, 1.2, 4.6, 11.8, 14.6, 12.6))


@meuble("plaque_egout", (1, 1, 1), matiere="metal", noms=("Plaque d'égout", "Manhole Cover", "Канализационный люк"), traversable=True)
def plaque_egout(o):
    def f(T):
        fonte(T, "#53575a", 631, 0.45); x, y = T.s - T.w / 2, T.t - T.h_ / 2; d = np.hypot(x, y); R = T.w / 2 - 0.05
        T.mettre(np.where(d < R - 1.5, np.maximum(np.abs((x / 1.15) % 1 - 0.5), np.abs((y / 1.15) % 1 - 0.5)) * 1.15 - 0.36, 9), "#6d7173", 0.9, haut=0.25, rond=0.12); T.mettre(np.abs(d - R + 1.05) - 0.16, "#131415", 0.95, haut=-0.3, rond=0.1); T.mettre(np.abs(d - R + 0.45) - 0.35, "#74787a", 0.8, haut=0.1, rond=0.15)
        for s in (-1, 1): T.mettre(T.rect(T.w / 2 - 0.9, T.h_ / 2 + s * 3.3 - 0.35, T.w / 2 + 0.9, T.h_ / 2 + s * 3.3 + 0.35, 0.3), "#0f1011", 1, haut=-0.4, rond=0.15)
        T.c = mel(T.c, hexa("#4d4636"), 0.55 * lisse(0.45, 0.8, bruit3(T.P, 0.45, 632, 3))); T.a = np.where(d < R, 1.0, 0.0)
    o.plan([(1.6, 0.35, 1.6), (14.4, 0.35, 1.6), (14.4, 0.35, 14.4), (1.6, 0.35, 14.4)], f, D=5); o.solide((1.6, 0, 1.6, 14.4, 0.4, 14.4))


@meuble("grille_egout", (1, 1, 1), matiere="metal", noms=("Grille d'égout", "Storm Drain", "Ливневая решётка"), traversable=True)
def grille_egout(o):
    """Avaloir contre le trottoir (derrière) : grille de fonte dans son cadre, feuilles et vase prises dans les barreaux."""
    def f(T):
        fonte(T, "#55595b", 641, 0.55); d = T.rect(0.9, 0.9, T.w - 0.9, T.h_ - 0.9, 0.1); k = (T.s - 0.9) / 1.5; b = (np.abs(k % 1 - 0.5) < 0.27) & (np.abs(T.t - T.h_ / 2) > 0.45) & (d < -0.25); T.c = np.where(b[..., None], hexa("#08090a"), T.c); T.h -= 0.5 * b; T.mettre(np.abs(d) - 0.10, "#17181a", 0.8)
        a = np.random.default_rng(9)
        for i in range(16):
            x, y, t = a.uniform(1, T.w - 1), a.uniform(T.h_ * 0.55, T.h_ - 0.4), a.uniform(0, 3.1); u, w = (T.s - x) * math.cos(t) + (T.t - y) * math.sin(t), -(T.s - x) * math.sin(t) + (T.t - y) * math.cos(t); T.mettre((np.hypot(u / 0.85, w / 0.42) - 1) * 0.4, ("#6d4a26", "#84602f", "#574022")[i % 3], 1, haut=0.15, rond=0.2)
        poussiere(T, 0.35, 642)
    o.boite((1.0, 0, 0.4), (15.0, 0.7, 10.4), avec(fonte, "#55595b", 643, 0.5), "agdrh", h=(f, {"D": 5}), D=3); o.solide((1.0, 0, 0.4, 15.0, 0.7, 10.4))


# ------------------------------------------------------------------------------------------------ corbeille
@meuble("poubelle_ville", (1, 1, 1), matiere="metal", noms=("Corbeille de ville", "Street Litter Bin", "Городская урна"))
def poubelle_ville(o):
    """Corbeille à lames qui déborde : sac noir, détritus, papiers au pied."""
    ve = avec(peinture, "#3c5244", 651, 0.6, 0.25); noir = avec(plastique, "#1a1c1e", 652, 0.35)
    def lames(T): ve(T); k = np.abs(((T.s - T.w / 2) / (T.w / 2)) % 1 - 0.5); T.a = np.where((k < 0.36) | (T.t < 0.9) | (T.t > T.h_ - 0.9) | (np.abs(T.t - T.h_ * 0.55) < 0.5), 1.0, 0.0); T.h += 0.2 * lisse(0.40, 0.25, k)
    def sac(T): T.fond("#25282b"); q = bruit3(P3(T.P[..., 0] * 0.42, T.P[..., 1] * 0.20, T.P[..., 2] * 0.42), 1, 653, 3); T.h += 0.9 * q; T.c *= (0.70 + 0.65 * q)[..., None]; T.c = mel(T.c, hexa("#6d747a"), 0.45 * lisse(0.62, 0.72, q) * lisse(0.84, 0.74, q)); T.b += 0.2
    with o.place(rz=3, rx=-2.5, pivot=(8, 0, 8)):
        o.cylindre((8, 0, 8), (0, 1, 0), [(3.0, 1.4), (3.4, 0)], 8, avec(fonte, "#4a4d4c", 654, 0.4), D=3)
        o.cylindre((8, 1.2, 8), (0, 1, 0), [(5.6, 11.6), (5.0, 0)], 10, lames, D=4.5); o.cylindre((8, 1.3, 8), (0, 1, 0), [(5.1, 11.2), (4.5, 0)], 8, sac, D=2.5, bas=noir)
        def bord(T): sac(T); T.a = np.where(T.t < T.h_ * (0.80 + 0.17 * np.sin(T.s * 0.9 + 0.6)), 1.0, 0.0)
        o.cylindre((8, 10.6, 8), (0, 1, 0), [(5.3, 2.9), (6.1, 2.4), (6.2, 0)], 10, bord, D=4)
        o.cylindre((8, 12.6, 8), (0, 1, 0), [(1.7, 2.9), (4.2, 2.0), (5.4, 0.7)], 8, sac, D=4, haut=sac)
    def gobelet(T): papier(T, "#d4cdb9", 658, 0.3); T.mettre(np.abs(T.t - T.h_ * 0.55) - 0.7, "#8d2f26", 0.9)
    with o.place(9.8, 14.4, 9.6, rz=-58, ry=20): o.cylindre((0, 0, 0), (0, 1, 0), [(0.95, 2.6), (0.65, 0)], 6, gobelet, D=6, haut=avec(papier, "#8f7a5c", 659), bas=gobelet)
    with o.place(5.4, 14.6, 7.6, rz=24, ry=-30, rx=14): o.boite((-1.9, 0, -1.3), (1.9, 0.5, 1.3), lambda T: feuille(T, 0, 6, "#cfc8b2"), "agdrh", D=5)
    boite = avec(carton, "#a4794a", 656)
    def pizza(T): boite(T); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, T.w * 0.36)) - 0.12, "#7c3a26", 0.7); T.mettre(T.disque(T.w * 0.4, T.h_ * 0.6, 0.9), "#5f4527", 0.4)
    with o.place(11.6, 0, 12.6, ry=24, rx=-62): o.boite((-2.6, 0, -0.35), (2.6, 5.2, 0.35), boite, "argdh", a=pizza, D=3.5)
    def canette(T): acier(T, "#a03a2c", 657, "t", 0.4); T.mettre(np.abs(T.t - T.h_ / 2) - 0.4, "#d9d4c4", 0.9); T.mettre(T.t - 0.15, "#b9bcbb", 1); T.mettre(T.h_ - T.t - 0.15, "#b9bcbb", 1)
    with o.place(3.2, 0.6, 13.6, ry=35): o.cylindre((-1.0, 0, 0), (1, 0, 0), [(0.55, 2.0), (0.55, 0)], 6, canette, D=6, haut=alu, bas=alu)
    o.plan([(12.2, 0.12, 2.0), (15.4, 0.12, 3.0), (14.4, 0.12, 6.2), (11.2, 0.12, 5.2)], lambda T: feuille(T, 0, 3), D=4)
    o.solide((2.4, 0, 2.4, 13.6, 13.4, 13.6))


# ------------------------------------------------------------------------------------------------ cabine téléphonique
@meuble("cabine_telephone", (1, 3, 1), matiere="metal", noms=("Cabine téléphonique", "Phone Booth", "Телефонная будка"))
def cabine_telephone(o):
    """Cadre d'aluminium, porte arrachée, vitres étoilées ou brisées, combiné qui pend."""
    ca = avec(tole, "#5d6a70", 661, 0.7, "#a3a7a5", 0.2); no = avec(tole, "#2b2f31", 662, 0.5)
    X0, X1, Z0, Z1, H = 1.0, 15.0, 1.0, 15.0, 41.0
    def socle(T): fonte(T, "#77756e", 663, 0.12)
    o.boite((X0, 0, Z0), (X1, 1.0, Z1), socle, "agdrh", h=(avec(fonte, "#4a4c4b", 664, 0.1), {"D": 2.5}), D=3)
    for x in (X0, X1 - 1.2):
        for z in (Z0, Z1 - 1.2): o.boite((x, 1.0, z), (x + 1.2, H, z + 1.2), ca, "agdr", D=2.5, cle="montant")
    for y in (1.0, 20.2):
        h = 1.2; o.boite((X0 + 0.2, y, Z0 + 1.2), (X0 + 1.0, y + h, Z1 - 1.2), ca, "gdh", D=2.5, cle="travers"); o.boite((X1 - 1.0, y, Z0 + 1.2), (X1 - 0.2, y + h, Z1 - 1.2), ca, "gdh", D=2.5, cle="travers"); o.boite((X0 + 1.2, y, Z0 + 0.2), (X1 - 1.2, y + h, Z0 + 1.0), ca, "arh", D=2.5, cle="traverr")
    def bandeau(T): tole(T, "#2f5570", 665, 0.5, "#a3a7a5", 0.2); T.texte("TÉLÉPHONE", T.w / 2, T.h_ / 2, 1.55, "#e3dfd0", etire=0.92); T.c = mel(T.c, hexa("#6b5a45"), 0.4 * lisse(0.55, 0.85, bruit3(T.P, 0.6, 666, 3)))
    o.boite((X0 - 0.4, H - 3.4, Z0 - 0.4), (X1 + 0.4, H, Z1 + 0.4), bandeau, "agdr", a=(bandeau, {"D": 5, "cle": "bandeau"}), r=(bandeau, {"D": 5, "cle": "bandeau"}), g=(bandeau, {"D": 5, "cle": "bandeau"}), d=(bandeau, {"D": 5, "cle": "bandeau"}), D=3)
    def toit(T): tole(T, "#4e5a5f", 667, 0.4, sale=0.35); poussiere(T, 0.45, 668, "#6f6a52")
    o.coussin((X0 - 0.4, H, Z0 - 0.4), (X1 + 0.4, H + 1.6, Z1 + 0.4), toit, 0.9, "agdr", D=2.5); o.plan([(X0 + 1, H - 3.3, Z1 - 1), (X1 - 1, H - 3.3, Z1 - 1), (X1 - 1, H - 3.3, Z0 + 1), (X0 + 1, H - 3.3, Z0 + 1)], lambda T: (tole(T, "#8f928c", 669, 0.3), T.mettre(T.rect(3, 4.5, T.w - 3, T.h_ - 4.5, 0.3), "#cfcfc2", 0.9)), D=2.5)
    v = lambda e, g: (lambda T: vitre(T, e, g)); y0, y1, y2, y3 = 2.2, 20.2, 21.4, H - 3.4
    for x, (a, b) in ((X0 + 0.6, ((0, 3), (2, 5))), (X1 - 0.6, ((2, 7), (1, 9)))):
        for (ya, yb), (e, g) in (((y0, y1), a), ((y2, y3), b)): ajouree(o.plan([(x, yb, Z0 + 1.2), (x, yb, Z1 - 1.2), (x, ya, Z1 - 1.2), (x, ya, Z0 + 1.2)], v(e, g), D=5, double=True))
    ajouree(o.plan([(X0 + 1.2, y1, Z0 + 0.6), (X1 - 1.2, y1, Z0 + 0.6), (X1 - 1.2, y0, Z0 + 0.6), (X0 + 1.2, y0, Z0 + 0.6)], v(1, 13), D=5, double=True))
    for y in (11.0, 30.0): o.boite((X1 - 1.6, y, Z1 - 0.2), (X1 - 0.4, y + 1.6, Z1 + 0.2), no, "agdhb", D=3, cle="gond")
    # l'appareil sur son panneau, combiné pendu au bout de son fil
    o.boite((3.4, 21.6, 1.7), (12.6, 36.4, 2.3), avec(tole, "#7d8483", 672, 0.4, sale=0.25), "agdhbr", D=3)
    def appareil(T):
        tole(T, "#3b4a58", 673, 0.6, "#9b9f9c", 0.15); T.mettre(T.rect(1.0, 0.8, T.w - 1.0, 2.6, 0.15), "#11160f", 1, haut=-0.2, rond=0.1); T.mettre(T.rect(1.2, 1.0, T.w - 2.2, 1.25), "#3d4a3c", 0.8)
        for i in range(12): x, y = 1.7 + 1.25 * (i % 3), 4.0 + 1.1 * (i // 3); T.mettre(T.rect(x - 0.42, y - 0.36, x + 0.42, y + 0.36, 0.12), "#b3b5ae", 1, haut=0.2, rond=0.15); T.mettre(T.disque(x, y, 0.13), "#2a2c2e", 0.8)
        T.mettre(T.rect(5.6, 3.8, T.w - 0.8, 4.2, 0.1), "#0e0f10", 1, haut=-0.2, rond=0.1); T.mettre(T.rect(5.6, 5.4, T.w - 0.8, 7.6, 0.15), "#0e0f10", 1, haut=-0.3, rond=0.1); T.mettre(T.rect(5.8, 5.6, T.w - 1.0, 6.1), "#7f8480", 0.9)
    o.boite((4.4, 23.0, 2.3), (11.6, 31.8, 4.6), avec(tole, "#3b4a58", 674, 0.6), "agdhb", a=(appareil, {"D": 6}), D=3.5)
    def notice(T): papier(T, "#c9c4ae", 675, 0.4); T.mettre(T.rect(0.4, 0.4, T.w - 0.4, 1.1), "#2f5570", 0.9); lignes(T, 0.5, 1.4, T.w - 0.5, T.h_ - 0.3, 0.5, g=8, ep=0.16)
    o.plan([(5.0, 35.8, 2.35), (11.0, 35.8, 2.35), (11.0, 32.4, 2.35), (5.0, 32.4, 2.35)], notice, D=6)
    o.boite((3.0, 20.4, 1.7), (13.0, 21.4, 5.6), ca, "agdhb", D=3)
    fl = avec(caoutchouc, "#26282a", 676); fil(o, [(4.7, 26.4, 4.0), (3.4, 20.0, 5.4), (4.2, 14.0, 6.4), (5.4, 11.4, 6.6)], 0.22, fl, 3, 4)
    with o.place(5.6, 9.6, 6.6, rz=24, ry=20):
        o.boite((-0.55, -2.3, -0.5), (0.55, 2.3, 0.3), fl, "agdrhb", D=5)
        for y in (-2.0, 2.0): o.boite((-0.75, y - 0.8, 0.3), (0.75, y + 0.8, 1.1), fl, "agdhb", D=5, cle="ecouteur")
    a = np.random.default_rng(677)
    def eclats(T): vitre(T, 2, 21); k = bruit3(T.P, 1.1, 678, 3); T.a = np.where((k > 0.60) & (T.disque(T.w / 2, T.h_ / 2, T.w * 0.48) < 0), 1.0, 0.0)
    ajouree(o.plan([(2.6, 1.12, 5.0), (13.0, 1.12, 5.0), (13.0, 1.12, 14.6), (2.6, 1.12, 14.6)], eclats, D=4))
    o.solide((1, 0, 1, 15, 1, 15), (1, 1, 1, 15, 38, 2.4), (1, 1, 1, 2.2, 38, 15), (13.8, 1, 1, 15, 38, 15), (0.6, 37.6, 0.6, 15.4, 42.6, 15.4), (3.4, 20.4, 2.4, 12.6, 32, 5.4))


# ------------------------------------------------------------------------------------------------ abribus
@meuble("abribus", (3, 3, 1), matiere="metal", noms=("Abribus", "Bus Shelter", "Автобусная остановка"))
def abribus(o):
    """Abri de verre et d'acier : affiche déchirée à gauche, vitre brisée au milieu, banc de lattes, plan de ligne, toit moussu."""
    ca = avec(peinture, "#3d4a4a", 681, 0.5, 0.2); bo = avec(bois, "#8d6a45", "#5f4329", 682, "s", 0, 0.7, 0.7)
    H = 38.4; Z = 1.8
    for x in (1.0, 16.4, 31.4, 46.0): o.boite((x, 0, 1.0), (x + 1.2, H, 2.4), ca, "agdr", D=2.5, cle="montant")
    for x in (1.0, 46.0): o.boite((x, 0, 13.0), (x + 1.2, H, 14.2), ca, "agdr", D=2.5, cle="poteau")
    for x0, x1 in ((2.2, 16.4), (17.6, 31.4), (32.6, 46.0)):
        for y in (3.4, 34.4): o.boite((x0, y, 1.3), (x1, y + 0.9, 2.1), ca, "arhb", D=2.5, cle=("traverse", round(x1 - x0, 1)))
    def pub(T):
        """Affiche passée sous son verre : une montagne, un ciel ; le bas arraché."""
        k = T.t / T.h_; T.c[:] = mel(hexa("#c98f56"), hexa("#7f9cab"), lisse(0.55, 0.0, k)); m = T.h_ * (0.50 + 0.16 * np.abs(np.sin(T.s * 0.42 + 0.8)) - 0.10 * bruit3(P3(T.s * 0.7, 0, 3), 1, 683, 3)); T.c = np.where((T.t > m)[..., None], hexa("#4d5a5c") * (0.8 + 0.4 * bruit3(T.P, 0.8, 684, 3))[..., None], T.c); T.c = np.where((T.t > T.h_ * 0.74)[..., None], hexa("#5b6b3f") * (0.75 + 0.5 * bruit3(T.P, 1.2, 685, 3))[..., None], T.c)
        T.mettre(T.disque(T.w * 0.68, T.h_ * 0.24, 1.5), "#e7cf9a", 0.8); a = np.random.default_rng(4); d = T.h_ * 0.74 + 5.0 * bruit3(P3(T.s * 0.22, 2, 1), 1, 686, 4) + 0.7 * bruit3(P3(T.s * 1.6, 5, 1), 1, 696, 2); z = T.t > d; T.c = np.where(z[..., None], hexa("#cfc8b4") * (0.86 + 0.2 * bruit3(T.P, 0.9, 687, 3))[..., None], T.c); T.mettre(np.abs(T.t - d) - 0.16, "#efe9d9", 0.9); T.c = mel(T.c, hexa("#bdb49c"), 0.28); contour(T, 0.1, 0.5, 0.8); T.b += 0.25
        q = (T.s + T.t * 0.7) / T.w; T.c = mel(T.c, [1, 1, 1], 0.13 * lisse(0.62, 0.66, q % 1.6) * lisse(0.92, 0.88, q % 1.6))
    o.boite((2.2, 4.3, 1.3), (16.4, 34.4, 2.1), ca, "ar", a=(pub, {"D": 3.5}), r=(lambda T: (tole(T, "#5a6363", 688, 0.4), bombe(T, [(2.6, 19), (3.4, 12.6), (6.0, 11.6), (7.2, 14.4), (5.0, 16.2), (9.0, 19.4), (12.2, 11.4), (11.0, 18.6)], 0.75, "#7d2a24", 5)), {"D": 2.5}), D=2.5)
    for x0, x1, e, g in ((17.6, 31.4, 2, 23), (32.6, 46.0, 1, 26)): ajouree(o.plan([(x0, 34.4, Z), (x1, 34.4, Z), (x1, 4.3, Z), (x0, 4.3, Z)], lambda T, e=e, g=g: vitre(T, e, g), D=4, double=True))
    ajouree(o.plan([(1.6, 34.4, 2.4), (1.6, 34.4, 13.0), (1.6, 4.3, 13.0), (1.6, 4.3, 2.4)], lambda T: vitre(T, 0, 29), D=4, double=True)); o.boite((1.2, 3.4, 2.4), (2.0, 4.3, 13.0), ca, "gdh", D=2.5); o.boite((1.2, 34.4, 2.4), (2.0, 35.3, 13.0), ca, "gdb", D=2.5)
    # toit en pente douce, bandeau, gouttière
    def dessus(T): tole(T, "#6b7473", 689, 0.3, sale=0.4); q = bruit3(T.P, 0.22, 690, 4); T.c = mel(T.c, hexa("#5a6338"), 0.85 * lisse(0.52, 0.68, q)); T.h += 0.5 * lisse(0.52, 0.68, q); [T.mettre(np.abs(T.s - x) - 0.14, "#4a5352", 0.7, haut=0.2, rond=0.1) for x in (12, 24, 36)]
    def dessous(T): tole(T, "#8d928d", 691, 0.3, sale=0.3); [T.mettre(np.abs(T.s - x) - 0.10, "#4a4f4f", 0.7) for x in (12, 24, 36)]; T.mettre(T.rect(17, T.h_ / 2 - 0.9, 31, T.h_ / 2 + 0.9, 0.2), "#c7c8bd", 0.9)
    def bandeau(T):
        tole(T, "#2c5570", 692, 0.6, "#a3a7a5", 0.22); x = 4.2; T.mettre(T.rect(x - 1.9, 0.45, x + 1.9, T.h_ - 0.75, 0.35), "#e2decf", 1); T.mettre(T.rect(x - 1.5, 0.75, x + 1.5, 1.45, 0.1), "#2c5570", 1); [T.mettre(T.disque(x + q, T.h_ - 0.75, 0.36), "#e2decf", 1) for q in (-1.1, 1.1)]; nom_efface(T, 8.0, 0.9, 24.0, T.h_ - 0.9, 693, "#e2decf", 0.6); T.texte("4   9   12", 38.0, T.h_ / 2, 1.5, "#e2decf")
    o.plan([(0, H + 2.6, 0), (48, H + 2.6, 0), (48, H + 1.6, 15.6), (0, H + 1.6, 15.6)], dessus, D=2.5); o.plan([(0, H, 15.6), (48, H, 15.6), (48, H, 0), (0, H, 0)], dessous, D=2)
    o.plan([(0, H + 2.4, 15.6), (48, H + 2.4, 15.6), (48, H - 0.9, 15.6), (0, H - 0.9, 15.6)], bandeau, D=4); o.plan([(48, H + 2.6, 0), (0, H + 2.6, 0), (0, H - 0.2, 0), (48, H - 0.2, 0)], ca, D=2)
    for x, f in ((0, 1), (48, 0)): q = [(x, H + 2.6, 0), (x, H + 2.0, 15.6), (x, H - 0.4, 15.6), (x, H - 0.2, 0)]; o.plan(q if f else [q[1], q[0], q[3], q[2]], ca, D=2.5)
    # banc
    for i, z in enumerate((4.0, 6.0, 8.0)): o.boite((19.0, 7.2, z), (44.4, 8.0, z + 1.6), bo, "agdhb", D=2.5, cle="latte")
    for y in (11.4, 13.8): o.boite((19.0, y, 2.6), (44.4, y + 1.6, 3.2), bo, "agdhrb", D=2.5, cle="dossier")
    for x in (21.6, 40.4): o.boite((x, 0, 3.8), (x + 1.2, 7.2, 5.0), ca, "agdr", D=2.5, cle="pied"); o.boite((x, 6.4, 3.8), (x + 1.2, 7.2, 9.4), ca, "agdb", D=2.5, cle="bras")
    # plan de ligne au poteau de droite
    def plan_(T):
        papier(T, "#d5d0bd", 694, 0.35)
        for y, c in ((1.6, "#a5281f"), (3.0, "#2c5570"), (4.4, "#5b7a35")): T.mettre(np.abs(T.t - y - 0.5 * np.sin(T.s)) - 0.16, c, 0.9); [T.mettre(T.disque(x, y + 0.5 * math.sin(x), 0.26), "#1c1d1f", 0.9) for x in (1.0, 2.4, 3.9, 5.2)]
        lignes(T, 0.6, 5.6, T.w - 0.6, T.h_ - 0.6, 0.6, g=12, ep=0.2); contour(T, 0.1, 0.35, 0.8)
    o.boite((36.0, 19.0, 2.1), (42.4, 29.0, 2.8), ca, "agdhbr", a=(plan_, {"D": 5}), D=2.5)
    with o.place(26, 0, 12.0, ry=-28): o.plan([(-3, 0.14, -2), (3, 0.14, -2), (3, 0.14, 2), (-3, 0.14, 2)], lambda T: feuille(T, 3, 5), D=3.5)
    def bouteille(T): plastique(T, "#3f5a3e", 695, 0.5); T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.7, "#cfc7ac", 0.85)
    with o.place(33.0, 0.7, 11.4, ry=40): o.cylindre((-1.8, 0, 0), (1, 0, 0), [(0.28, 3.6), (0.28, 2.8), (0.68, 2.2), (0.68, 0)], 6, bouteille, D=5, haut=alu, bas=bouteille)
    o.solide((1.0, 0, 1.0, 47.2, 36, 2.6), (1.0, 0, 2.4, 2.2, 36, 14.2), (46.0, 0, 13.0, 47.2, 38, 14.2), (0, 37.4, 0, 48, 41, 15.6), (19.0, 0, 2.6, 44.4, 8.0, 9.8))


# ------------------------------------------------------------------------------------------------ parcmètre, boîte aux lettres, jardinière
@meuble("parcmetre", (1, 2, 1), matiere="metal", noms=("Parcmètre", "Parking Meter", "Паркомат"))
def parcmetre(o):
    gr = avec(peinture, "#59646a", 701, 0.5, 0.2); fo = avec(fonte, "#5f6361", 702, 0.4)
    with o.place(rz=4, rx=-2, pivot=(8, 0, 8)):
        o.cylindre((8, 0, 8), (0, 1, 0), [(1.4, 1.3), (2.6, 0)], 8, fo, D=4); tube(o, (8, 1.0, 8), (8, 17.4, 8), 0.95, gr, 8, 4)
        def face(T):
            gr(T); T.mettre(T.rect(0.8, 0.7, T.w - 0.8, 4.0, 1.4), "#121416", 1, haut=-0.25, rond=0.15); T.mettre(T.rect(1.1, 1.0, T.w - 1.1, 3.7, 1.2), "#cfcab6", 1); T.mettre(T.poly([(1.6, 3.5), (T.w - 1.4, 1.5), (T.w - 1.2, 3.5)]), "#a5281f", 0.95); [T.mettre(T.trait(1.6 + 0.62 * i, 1.35, 1.6 + 0.62 * i, 1.35 + (0.6 if i % 2 == 0 else 0.35)) - 0.05, "#1c1d1f", 1) for i in range(7)]
            T.mettre(T.rect(T.w / 2 - 0.16, 4.9, T.w / 2 + 0.16, 6.5, 0.1), "#0c0d0e", 1, haut=-0.3, rond=0.1); T.mettre(T.disque(T.w / 2 + 1.6, 5.8, 0.55), "#a5a69f", 1, haut=0.3, rond=0.4); T.mettre(T.rect(0.9, 7.3, T.w - 0.9, 9.3, 0.1), "#c4bfa8", 0.95); lignes(T, 1.1, 7.45, T.w - 1.1, 9.2, 0.42, g=4, ep=0.14)
        with o.place(8, 17.2, 8, ry=-6):
            o.boite((-2.9, 0, -2.0), (2.9, 9.8, 2.0), gr, "agdrb", a=(face, {"D": 6.5}), D=4)
            o.cylindre((0, 9.8, -2.0), (0, 0, 1), [(2.9 / math.cos(math.pi / 8), 4.0), (2.9 / math.cos(math.pi / 8), 0)], 8, gr, D=4, avant=(0, 1, 0), dep=math.pi / 8, garder=lambda i: i in (0, 1, 6, 7), haut=gr, bas=gr); o.boite((-3.3, 4.4, -0.9), (-2.9, 6.2, 0.9), fo, "agdhb", D=4)
    o.solide((5.6, 0, 5.6, 10.4, 1.2, 10.4), (6.9, 1.2, 6.9, 9.1, 17.2, 9.1), (4.8, 17.2, 5.8, 11.2, 29.8, 10.2))


@meuble("boite_lettres_pied", (1, 1, 1), matiere="metal", noms=("Boîte aux lettres sur pied", "Mailbox on a Post", "Почтовый ящик на столбе"))
def boite_lettres_pied(o):
    """Boîte de maison verte sur un poteau de bois : journal oublié, courrier au sol."""
    ve = avec(peinture, "#43574b", 711, 0.65, 0.2); bo = avec(bois, "#85694a", "#59432c", 712, "t", 0, 0.7, 0.7)
    with o.place(rz=-4, pivot=(8, 0, 7)):
        o.boite((7.0, 0, 6.0), (9.0, 9.0, 8.0), bo, "agdr", D=4); o.barre((8.0, 5.4, 7.6), (8.0, 8.8, 11.0), 1.1, 1.1, bo, "ahrb", D=3.5)
        def face(T):
            ve(T); contour(T, 0.35, 0.14, 0.7); T.mettre(T.rect(1.2, 0.95, T.w - 1.2, 1.75, 0.15), "#0f1210", 1, haut=-0.3, rond=0.1); T.mettre(T.rect(1.0, 0.65, T.w - 1.0, 0.98, 0.1), "#5d7265", 1, haut=0.2, rond=0.1); T.mettre(T.rect(T.w / 2 - 1.7, 2.45, T.w / 2 + 1.7, 4.2, 0.1), "#d2ccb6", 1); T.texte("17", T.w / 2, 3.32, 1.15, "#1a1c1e", gras=0.03); T.mettre(T.disque(T.w - 1.3, T.h_ - 1.5, 0.32), "#a39c7a", 1, haut=0.15, rond=0.2)
        o.boite((4.0, 9.0, 3.4), (12.0, 14.6, 11.6), ve, "agdrb", a=(face, {"D": 6}), D=4)
        for s in (-1, 1): o.plan([(8, 16.0, 3.0), (8, 16.0, 12.2), (8 - 4.5 * s, 14.2, 12.2), (8 - 4.5 * s, 14.2, 3.0)] if s > 0 else [(8, 16.0, 12.2), (8, 16.0, 3.0), (12.5, 14.2, 3.0), (12.5, 14.2, 12.2)], ve, D=4, cle="pan", double=True)
        o.plan([(4.0, 14.6, 11.6), (8, 16.0, 11.6), (12.0, 14.6, 11.6), (12.0, 14.6, 11.6)], ve, D=4); o.plan([(12.0, 14.6, 3.4), (8, 16.0, 3.4), (4.0, 14.6, 3.4), (4.0, 14.6, 3.4)], ve, D=4)
        def journal(T): papier(T, "#cbc4ae", 713, 0.4); lignes(T, 0.2, 0.2, T.w - 0.2, T.h_ - 0.1, 0.42, g=5, ep=0.14)
        with o.place(6.0, 13.2, 10.2, rx=-12, ry=8): o.cylindre((0, 0, 0), (0, 0, 1), [(0.75, 4.4), (0.75, 0)], 6, journal, D=5, haut=avec(papier, "#b9b198", 714, 0.4))
    for x, z, a, g in ((11.8, 12.6, 24, 1), (4.2, 13.4, -38, 2)):
        with o.place(x, 0.12 + 0.03 * g, z, ry=a): o.plan([(-1.7, 0, -1.1), (1.7, 0, -1.1), (1.7, 0, 1.1), (-1.7, 0, 1.1)], lambda T, g=g: (papier(T, "#ddd8c8", g, 0.2), T.mettre(T.rect(T.w - 0.9, 0.25, T.w - 0.3, 0.95), "#8d3a2e", 0.9), lignes(T, 0.5, 1.0, 2.2, 1.9, 0.4, g=g, ep=0.14)), D=5)
    o.solide((6.8, 0, 5.8, 9.2, 9.0, 8.2), (3.6, 9.0, 3.2, 12.6, 16.0, 12.2))


@meuble("jardiniere", (1, 1, 1), matiere="bois", noms=("Jardinière", "Planter", "Цветочная кадка"))
def jardiniere(o):
    """Bac de béton lavé : géraniums redevenus sauvages, moitié secs."""
    def beton(T): T.fond("#8f897b"); T.grain(0.11, 2.2, 721, 2); voile(T, 0.14, 722); T.h += 0.35 * bruit3(T.P, 2.8, 721, 2); T.c = mel(T.c, hexa("#4d5336"), 0.5 * lisse(0.5, 0.85, bruit3(T.P, 0.35, 723, 3) + 0.3 * (T.t / T.h_ - 0.5))); contour(T, 0.8, 0.22, 0.45)
    def bord(T): T.fond("#a09a8b"); T.grain(0.10, 2.4, 724, 2); voile(T, 0.12, 725); T.crasse(0.25, 726)
    o.boite((1.2, 0.8, 1.2), (14.8, 7.4, 14.8), beton, "rgda", a=(beton, {"cle": "flanc"}), r=(beton, {"cle": "flanc"}), g=(beton, {"cle": "flanc"}), d=(beton, {"cle": "flanc"}), D=4)
    [o.boite((0.6, 7.4, z), (15.4, 9.0, z + 1.4), bord, "agdrh", D=3.5, cle="rx", a=(bord, {"cle": "dedans" if z < 8 else "dehors"}), r=(bord, {"cle": "dehors" if z < 8 else "dedans"})) for z in (0.6, 14.0)]; o.boite((0.6, 7.4, 2.0), (2.0, 9.0, 14.0), bord, "gdh", D=3.5, cle="rz"); o.boite((14.0, 7.4, 2.0), (15.4, 9.0, 14.0), bord, "gdh", D=3.5, cle="rz")
    for x in (2.6, 11.4): o.boite((x, 0, 2.4), (x + 2.0, 0.8, 13.6), beton, "agdr", D=2.5, cle="cale")
    def terre(T): T.fond("#43372a"); T.grain(0.22, 1.8, 727, 3); T.h += 0.8 * bruit3(T.P, 0.9, 728, 3)
    o.plan([(2.0, 8.4, 2.0), (14.0, 8.4, 2.0), (14.0, 8.4, 14.0), (2.0, 8.4, 14.0)], terre, D=3)
    F = ("#a5302a", "#b8564a", "#c9786a")
    for i, (a, z, h, s) in enumerate(((0, 0, 7.4, 0.15), (62, 0, 7.0, 0.25), (-58, 0, 7.2, 0.2))):
        with o.place(8, 8.4, 8, ry=a): ajouree(o.plan([(-7.4, h, z), (7.4, h, z), (7.4, 0, z), (-7.4, 0, z)], lambda T, i=i, s=s: feuillage(T, 731 + i, 34, fleurs=F, sec=s), D=5, double=True))
    def retombe(T): t = T.t; feuillage(T, 737, 22, ("#5b6f3a", "#74804a"), None, 0.95, 0.4, 0.26)
    ajouree(o.plan([(14.0, 3.4, 15.7), (2.0, 3.4, 15.7), (2.0, 9.2, 15.5), (14.0, 9.2, 15.5)], retombe, D=5, double=True))
    o.solide((0.6, 0, 0.6, 15.4, 9.0, 15.4))
