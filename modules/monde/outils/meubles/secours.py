"""Objets « signature » des secours et des commerces : scellés de police, râtelier de pompier, table d'autopsie, brancard renversé, chariot à linge,
comptoir de pharmacie saccagé, coffre-fort de banque ouvert. Les petits objets (boîtes, flacons, compresses...) viennent de militaire.py."""
from militaire import *
from salon import drap

SANG, CREME_ = "#8a2f2a", "#e8e2d2"
ALU = "#b4babd"


def prisme(o, pts, z0, z1, p, D=5, cotes="hbgd", tranche=None):
    """Plaque à quatre coins (haut gauche, haut droit, bas droit, bas gauche), de z0 à z1 : face avant et tranches demandées."""
    A_, B_, C_, D_ = [np.array(q, float) for q in pts]; f = lambda q, z: (q[0], q[1], z); t = tranche or p
    o.plan([f(A_, z1), f(B_, z1), f(C_, z1), f(D_, z1)], p, D=D)
    for k, (a, b) in dict(h=(A_, B_), d=(B_, C_), b=(C_, D_), g=(D_, A_)).items():
        if k in cotes: o.plan([f(a, z0), f(b, z0), f(b, z1), f(a, z1)], t, D=D * 0.7)


def roulette(o, r=1.25, e=0.8, moyeu="#a9afb2"):
    """Petite roue, axe selon x, centre en (0, 0, 0) : deux disques découpés et la bande de roulement entre les deux ; six faces."""
    def disque(T): vide(T); q = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); pose(T, q - r + 0.02, "#1f2124", haut=0.1, rond=0.2); T.mettre(q - r * 0.58, moyeu, 1); T.mettre(q - r * 0.20, "#3a3e41", 1)
    with o.piece("roue%d%d" % (r * 100, e * 100)):
        k = r * 0.72; o.boite((-e / 2, -k, -k), (e / 2, k, k), avec(plastique, "#1f2124", 382, 0.15), "arhb", D=4)
        for s in (-1, 1): x = s * e / 2; o.plan([(x, r, s * r), (x, r, -s * r), (x, -r, -s * r), (x, -r, s * r)], disque, D=6, cle="disque")


# ------------------------------------------------------------------------------------------------ scellés de police
def silhouette(T, u, v, objet):
    """Objet vu dans un sachet, centré en (0, 0) : 0 pistolet, 1 couteau, 2 téléphone, 3 billets."""
    n = "#26292c"
    if objet == 0:
        T.mettre(np.maximum(np.abs(u + 0.10) - 1.50, np.abs(v + 0.45) - 0.31), n, 1, haut=0.08, rond=0.08); T.mettre(np.maximum(np.abs(u - 0.92 - 0.25 * (v - 0.3)) - 0.38, np.abs(v - 0.45) - 0.80), n, 1, haut=0.06, rond=0.08)
        T.mettre(np.abs(np.hypot(u - 0.22, v - 0.12) - 0.32) - 0.08, n, 1); T.mettre(np.maximum(np.abs(u + 0.10) - 1.35, np.abs(v + 0.60) - 0.05), "#5b6064", 0.9)
    elif objet == 1:
        T.mettre(np.maximum(np.maximum(-u - 1.75, u - 0.35), np.abs(v) - 0.27 * np.clip((u + 1.8) / 0.9, 0, 1)), "#939a9f", 1, haut=0.05, rond=0.08); T.mettre(np.maximum(np.abs(u - 1.02) - 0.70, np.abs(v) - 0.27), "#3b2a1d", 1, haut=0.08, rond=0.1)
    elif objet == 2:
        d = np.maximum(np.abs(u) - 1.25, np.abs(v) - 0.70); T.mettre(d, "#1a1c1f", 1, haut=0.06, rond=0.08); T.mettre(d + 0.15, "#40505c", 1)
    else:
        for k in range(3): d = np.maximum(np.abs(u - 0.16 * k + 0.16) - 1.25, np.abs(v + 0.16 * k - 0.16) - 0.56); T.mettre(d - 0.06, "#39422f", 0.7); T.mettre(d, "#9dab86", 1, haut=0.04, rond=0.05)
        T.mettre(np.hypot((u - 0.16) * 0.85, v + 0.16) - 0.30, "#7c8c66", 0.9)


def sachet(T, x, y, a, objet, w=4.6, h=3.6, decoupe=False):
    """Sachet à scellés : plastique clair, bandeau rouge, étiquette, et l'objet dedans."""
    c, s = math.cos(a), math.sin(a); u, v = (T.s - x) * c + (T.t - y) * s, -(T.s - x) * s + (T.t - y) * c; d = np.maximum(np.abs(u) - w / 2, np.abs(v) - h / 2)
    if decoupe: pose(T, d, "#bcc8cc", haut=0.06, rond=0.12)
    else: T.mettre(d - 0.12, "#17191a", 0.45); T.mettre(d, "#bcc8cc", 1, haut=0.08, rond=0.12)
    q = (u * 0.7 + v) / 2.2; T.mettre(np.maximum(d + 0.12, np.abs((q % 1) - 0.5) - 0.10), "#e3ebed", 0.55)
    silhouette(T, u, v + 0.05, objet)
    T.mettre(np.maximum(d, np.abs(v + h / 2 - 0.34) - 0.34), SANG, 1); e = np.maximum(np.abs(u + w * 0.16) - w * 0.28, np.abs(v - h / 2 + 0.52) - 0.34); T.mettre(e, "#efebe0", 1); T.mettre(np.maximum(e + 0.10, np.abs(((v - h / 2) / 0.28) % 1 - 0.5) - 0.18), "#4a4e53", 0.8)


def chevalet(o, n):
    """Repère numéroté jaune de la police scientifique."""
    def f(T): plastique(T, "#c79f2c", 301, 0.2); T.ombre_bord(0.10, 0.2); T.texte(str(n), T.w / 2, T.h_ * 0.55, 1.35, "#17181a")
    with o.piece("chevalet%d" % n):
        for s in (1, -1): o.plan([(-1.05 * s, 2.7, 0), (1.05 * s, 2.7, 0), (1.3 * s, 0, 1.0 * s), (-1.3 * s, 0, 1.0 * s)], f, D=7, double=True, cle=("chv", n))


@meuble("caisse_scelles_ouverte", (1, 1, 1), matiere="carton", noms=("Caisse de scellés ouverte", "Open Evidence Box", "Открытая коробка с вещдоками"))
def caisse_scelles_ouverte(o):
    C = "#b9b3a2"; W_, H_, P_ = 10.8, 7.2, 8.2
    def ext(T): carton(T, C, 302, 0.10); T.ombre_bord(0.12, 0.4); T.usure("#8f866e", 0.5, 0.22, 303, 1.0)
    def face(T):
        ext(T); T.mettre(T.rect(0.7, 0.8, T.w - 0.7, 2.75), SANG, 1); T.texte("SCELLÉS", T.w / 2, 1.78, 1.15, CREME_); T.mettre(T.rect(0.7, 3.2, T.w * 0.60, T.h_ - 0.7), CREME_, 1, haut=0.02); lignes(T, 1.0, 3.4, T.w * 0.56, T.h_ - 0.9, 0.56, "#44494f", ep=0.17, g=4, vide=0.05)
        for i in range(13): T.mettre(T.rect(T.w * 0.66 + 0.22 * i, 3.5, T.w * 0.66 + 0.22 * i + (0.07, 0.13, 0.10)[i % 3], 5.0), "#25272a", 0.95)
        T.texte("N° 27", T.w * 0.79, 5.85, 0.72, "#33363a")
    def cote(T): ext(T); T.mettre(T.rect(T.w / 2 - 1.3, 1.7, T.w / 2 + 1.3, 2.6, 0.42), "#1b150e", 1, haut=-0.08, rond=0.06); T.mettre(np.abs(T.t - 4.6) - 0.35, SANG, 0.9)
    def inte(T): carton(T, "#8f8672", 304, 0.05); T.c *= (1 - 0.45 * T.t / T.h_)[..., None]
    def cont(T):
        T.fond("#2a2620")
        for k, (x, y, a) in enumerate(((2.3, 5.6, 0.5), (8.4, 2.0, -0.35), (3.0, 2.4, -0.2), (7.6, 5.4, 0.18))): sachet(T, x, y, a, (3, 2, 1, 0)[k])
    x, z = W_ / 2, P_ / 2
    with o.place(6.5, 0, 6.0, ry=9):
        o.boite((-x, 0, -z), (x, H_, z), ext, "agdr", a=(face, {"D": 6}), g=cote, d=cote, r=(ext, {"D": 2}), D=4.4); retourner(o.boite((-x + 0.05, 1.0, -z + 0.05), (x - 0.05, H_, z - 0.05), inte, "agdr", D=2))
        o.plan([(-x, H_ - 1.7, -z), (x, H_ - 1.7, -z), (x, H_ - 1.7, z), (-x, H_ - 1.7, z)], cont, D=6)
        for zz, c, g in ((-2.7, "#b89a63", 0), (-2.1, "#9fae97", 1)):                                    # dossiers debout
            def ch(T, c=c, g=g): papier(T, c, 305 + g, 0.2); T.mettre(T.rect(1.0 + 3.6 * g, 0.15, 4.0 + 3.6 * g, 1.0), "#ece6d6", 0.95); lignes(T, 1.3 + 3.6 * g, 0.25, 3.7 + 3.6 * g, 0.95, 0.4, ep=0.15, g=g)
            o.plan([(-4.4, 8.9 - 0.6 * g, zz - 0.5), (4.2, 8.9 - 0.6 * g, zz - 0.5), (4.2, 5.4, zz), (-4.4, 5.4, zz)], ch, D=5, double=True, cle=("chsc", g))
        def deb(T): vide(T); sachet(T, T.w / 2, T.h_ / 2, 0.0, 1, T.w - 0.1, T.h_ - 0.1, True)
        with o.place(2.4, 7.0, 3.3, rx=28, rz=-12): o.plan([(-2.3, 2.6, 0), (2.3, 2.6, 0), (2.3, -1.0, 0), (-2.3, -1.0, 0)], deb, D=7, double=True)        # sachet qui dépasse
    def couv(T): ext(T); T.mettre(T.rect(T.w * 0.28, T.h_ * 0.30, T.w * 0.72, T.h_ * 0.62), CREME_, 1); lignes(T, T.w * 0.31, T.h_ * 0.34, T.w * 0.69, T.h_ * 0.60, 0.6, "#44494f", ep=0.17, g=8)
    with o.place(13.6, 0, 5.6, ry=-4):                                                                    # couvercle, debout contre la caisse
        with o.place(0, 0, 0, rz=-76, sol=0): o.boite((-4.6, 0, -5.0), (4.6, 1.2, 5.0), ext, "agdr", h=(couv, {"D": 5}), b=(inte, {"D": 2}), D=4)
    def sol_(k, w=4.8, h=3.8):
        def f(T): vide(T); sachet(T, T.w / 2, T.h_ / 2, 0.0, k, w - 0.2, h - 0.2, True)
        o.plan([(-w / 2, 0.10, -h / 2), (w / 2, 0.10, -h / 2), (w / 2, 0.10, h / 2), (-w / 2, 0.10, h / 2)], f, D=7)
    with o.place(4.2, 0, 13.2, ry=16): sol_(0)
    with o.place(10.6, 0.03, 12.9, ry=-24): sol_(2)
    with o.place(7.5, 0, 14.6, ry=8): chevalet(o, 1)
    with o.place(13.7, 0, 13.9, ry=-18): chevalet(o, 2)
    o.solide((1.0, 0, 1.4, 12.0, 7.2, 10.6), (12.2, 0, 1.0, 15.6, 9.0, 10.8))


# ------------------------------------------------------------------------------------------------ râtelier de pompier
RP = "#7a2622"


def casque_feu(o, coul, g=0):
    """Casque de pompier : coque, cimier, plaque de laiton, bord sombre."""
    def m(T): plastique(T, coul, 320 + g, 0.35, 0.5); T.mettre(T.h_ - T.t - 0.32, "#1f2225", 0.95)
    def plaque(T): vide(T); d = T.poly([(0.1, 0.1), (T.w - 0.1, 0.1), (T.w - 0.2, T.h_ * 0.65), (T.w / 2, T.h_ - 0.05), (0.2, T.h_ * 0.65)]); pose(T, d, LAITON, haut=0.08, rond=0.1); T.mettre(T.disque(T.w / 2, T.h_ * 0.42, 0.45), SANG, 1); T.mettre(np.abs(d + 0.12) - 0.04, "#6b5120", 0.8)
    with o.piece("cfeu%d" % g):
        o.cylindre((0, 0, 0), (0, 1, 0), [(1.45, 4.1), (2.85, 2.5), (3.45, 0.2)], 6, m, haut=avec(plastique, coul, 320 + g, 0.35), D=4); o.boite((-0.35, 2.2, -2.6), (0.35, 4.7, 2.5), avec(plastique, coul, 322 + g, 0.3), "agdh", D=3.4, rond=0.2)
        o.plan([(-1.05, 3.6, 2.45), (1.05, 3.6, 2.45), (1.05, 1.3, 3.20), (-1.05, 1.3, 3.20)], plaque, D=8)


def tuyau_roule(o, g=0, r=3.7, e=2.5, raccord=True):
    """Tuyau de toile roulé, debout, axe vers nous, posé en y = 0 ; raccord d'aluminium."""
    c = ("#c4bca6", "#8d3a30")[g]; li = ("#8d3a30", "#d9d2bf")[g]
    def tr(T): tissu(T, c, 330 + g, 0.07, 0.05, 0.1); T.mettre(np.abs(T.t - T.h_ / 2) - 0.17, li, 0.9); T.ombre_bord(0.15, 0.3)
    def face(T):
        T.fond(c); T.grain(0.05, 5, 331); x, y = T.s - T.w / 2, T.t - T.h_ / 2; q = np.hypot(x, y); t = (q / 0.52 + np.arctan2(y, x) / (2 * math.pi)) % 1; T.mettre(np.where(q < r - 0.15, np.abs(t - 0.5) * -0.52 + 0.19, 1), "#4d463a" if g == 0 else "#471713", 0.85, haut=-0.08, rond=0.05); T.mettre(q - 0.72, "#191815", 1, haut=-0.1, rond=0.1)
    with o.piece("tuyau%d" % g):
        o.cylindre((0, r, 0), (0, 0, 1), [(r, e / 2), (r, -e / 2)], 8, tr, haut=face, garder=lambda k: k != 4, D=4.2)
        with o.place(0, r, 0, rz=-52):
            if raccord: o.boite((r - 0.2, -0.9, -0.95), (r + 1.0, 0.9, 0.95), avec(acier, ALU, 332, "s", 0.45), "adh", D=5)


def hache_feu(o):
    """Hache de pompier, plaquée contre z = 0, tête en haut ; origine au bout du manche."""
    ma = avec(bois, "#ab8450", "#855f34", 340, "t", 0, 0.5, 0.4); rg = avec(tole, "#3d4347", 341, 0.8, nu="#a7abad", brille=0.3)
    def fer(T): rg(T); T.mettre(T.s - 1.0 - 0.10 * np.sin(T.t * 3), "#b9bdbf", 1, brillant=0.5); T.mettre(T.s - 0.25, "#d8dbdc", 0.9)
    with o.piece("hachef"):
        def manche(T): ma(T); T.mettre(T.h_ - T.t - 3.4, "#23262a", 0.9)
        o.boite((-0.42, 0, 0.35), (0.42, 13.4, 1.05), manche, "agd", D=4); o.boite((-1.0, 13.2, 0.05), (1.1, 15.8, 1.35), rg, "adhb", D=5)
        prisme(o, [(-4.5, 17.2), (-1.0, 15.6), (-1.0, 13.4), (-4.5, 11.8)], 0.45, 0.95, fer, 6, "hb", rg); prisme(o, [(1.1, 15.2), (3.9, 14.5), (3.9, 14.2), (1.1, 13.7)], 0.5, 0.95, avec(acier, "#a5aaad", 343), 5, "h")


def lance_eau(o):
    """Lance d'incendie posée debout, embout en haut ; 7,6 de haut."""
    with o.piece("lance"):
        o.cylindre((0, 0, 0), (0, 1, 0), [(0.62, 7.6), (0.98, 3.4)], 5, avec(acier, "#b3a268", 347, "t", 0.5), haut=uni("#101112"), D=5); o.cylindre((0, 0, 0), (0, 1, 0), [(1.25, 3.4), (1.25, 0)], 5, avec(plastique, "#25282b", 348, 0.2, 0.4), haut=avec(acier, ALU, 349), D=5)


def veste_feu(o):
    """Veste d'intervention pendue : bleu nuit, bandes jaunes et grises ; haut en y = 0."""
    B = "#27313d"
    def bandes(T, L):
        for y in L: T.mettre(np.abs(T.t - y) - 0.62, "#bfa136", 1); T.mettre(np.abs(T.t - y) - 0.27, "#ccd1d1", 1, brillant=0.4)
    def corps(T):
        tissu(T, B, 350, 0.05, 0.16, 0.12); w = T.w; T.mettre(np.abs(T.s - w / 2) - 0.10, "#0f141a", 0.9, haut=-0.06, rond=0.05); T.mettre(T.poly([(w * 0.30, 0), (w * 0.70, 0), (w * 0.5, 2.0)]), "#12171d", 0.95)
        for a in (0.10, 0.60): T.mettre(np.abs(T.rect(w * a, 7.4, w * (a + 0.30), 9.6, 0.1)) - 0.06, "#11161c", 0.8); T.mettre(T.rect(w * a, 7.4, w * (a + 0.30), 8.1, 0.1), "#344150", 0.8, haut=0.06, rond=0.06)
        bandes(T, (5.6, 11.6)); T.mettre(T.rect(w * 0.14, 2.6, w * 0.36, 3.4), "#d8d2bd", 0.9)
    def manche(T): tissu(T, B, 351, 0.05, 0.16, 0.12); bandes(T, (7.4,)); T.mettre(T.h_ - T.t - 0.5, "#15191e", 0.9)
    with o.piece("vestef"):
        o.boite((-3.0, -13.0, -1.1), (3.0, 0, 1.1), corps, "agdhb", D=4, b=(uni("#0e1114"), {"D": 2}))
        for s in (-1, 1):
            with o.place(s * 3.1, -0.5, 0, rz=s * 7): o.boite((-1.0, -10.4, -0.9), (1.0, 0, 0.9), manche, "ab" + ("d" if s > 0 else "g"), D=4, cle="mancf")


@meuble("ratelier_pompier", (2, 2, 1), matiere="metal", noms=("Râtelier de pompier", "Firefighter Gear Rack", "Стеллаж пожарного снаряжения"))
def ratelier_pompier(o):
    m = avec(tole, "#53595d", 311, 0.7, sale=0.12)
    def fond(T):
        T.fond(RP); voile(T, 0.10, 312); T.crasse(0.10, 313); T.mettre(np.abs(T.t % 5.2 - 2.6) * -1 + 2.52, "#3b110e", 0.7, haut=-0.06, rond=0.04); T.usure("#9a918a", 0.5, 0.10, 314, 1.2); T.texte("POMPIERS", 21.6, 2.9, 2.0, CREME_, force=0.92); T.ombre_bord(0.10, 0.6)
        x, a, b = 16.4, 8.0, 20.6                                                                         # outil de forcement accroché : peint, avec son ombre
        for d, c, q in ((0.22, "#1c0806", 0.55), (0.0, "#858c90", 1.0)):
            f = np.minimum(np.minimum(T.rect(x - 0.34 + d, a + d, x + 0.34 + d, b + d), T.rect(x - 2.7 + d, a - 0.2 + d, x + 0.4 + d, a + 0.8 + d, 0.1)), T.poly([(x + d, a + 0.2 + d), (x + 2.5 + d, a + 0.6 + d), (x + d, a + 0.9 + d)]))
            for s in (-1, 1): f = np.minimum(f, T.rect(x + 0.52 * s - 0.24 + d, b - 0.4 + d, x + 0.52 * s + 0.24 + d, b + 1.7 + d))
            T.mettre(f, c, q, haut=0.14 * (d == 0), rond=0.14)
        for y in (11.4, 18.0): T.mettre(T.rect(x - 0.7, y, x + 0.7, y + 0.6, 0.15), "#24272a", 1, haut=0.1, rond=0.1)
    o.boite((1.2, 9.6, 0.4), (30.8, 31.2, 1.0), m, "", a=(fond, {"D": 3.8, "ao": 0.8}), r=(m, {"D": 1.4}), D=3)
    for x in (0.3, 30.8): o.boite((x, 0, 0.4), (x + 0.9, 31.4, 2.0), m, "agdh", D=3, cle="montant")
    def tab(T): m(T); poussiere(T, 0.15, 315); contour(T, 0.3, 0.08, 0.3)
    for y, z in ((1.4, 9.8), (25.4, 7.8)): o.boite((0.1, y - 0.8, 0.9), (31.9, y, z), m, "agd" + ("b" if y > 9 else ""), h=(tab, {"D": 3}), D=3, cle="etag%d" % y)
    with o.place(5.0, 25.4, 4.3, ry=8): casque_feu(o, "#b8bcbe", 0)
    with o.place(12.0, 25.4, 4.2, ry=-10): casque_feu(o, "#a4302a", 1)
    with o.place(5.2, 1.4, 5.4): tuyau_roule(o, 0)
    with o.place(13.2, 1.4, 5.0, ry=4): tuyau_roule(o, 1)
    with o.place(22.8, 1.4, 5.4, ry=18, rx=90, sol=1.4): tuyau_roule(o, 0, raccord=False)
    with o.place(21.2, 3.9, 6.2, ry=62, rx=90, sol=3.95): lance_eau(o)
    for s in (1, -1):                                                                                     # deux haches croisées
        with o.place(8.6 + s * 3.0, 8.6, 1.0 + (0.8 if s < 0 else 0), rz=s * 21): hache_feu(o)
    o.barre((21.8, 24.2, 2.4), (28.6, 24.2, 2.4), 0.35, 0.35, avec(acier, "#8f9599", 316), "ah", D=3)
    with o.place(25.2, 24.1, 2.6, ry=-3): veste_feu(o)
    o.solide((0.3, 0, 0.4, 31.7, 1.6, 9.8), (0.3, 1.6, 0.4, 31.7, 8.8, 8.0), (0.3, 8.8, 0.4, 31.7, 24.6, 3.6), (0.3, 24.6, 0.4, 31.7, 31.4, 8.8))


# ------------------------------------------------------------------------------------------------ table d'autopsie
@meuble("table_autopsie", (2, 1, 1), matiere="metal", noms=("Table d'autopsie", "Autopsy Table", "Секционный стол"))
def table_autopsie(o):
    ac = avec(acier, "#a3a9ac", 361, "s", 0.45); X0, X1, Z0, Z1, Y, B_ = 0.8, 31.2, 1.4, 14.8, 13.2, 9.4            # bac de 0,8 à B_, plateau ensuite
    def cote(T): ac(T); T.mettre(T.h_ - T.t - 0.25, "#6d7376", 0.6); T.ombre_bord(0.08, 0.3)
    o.boite((X0, Y - 2.4, Z0), (X1, Y, Z1), cote, "agdr", D=3.6); o.boite((X0, 7.4, Z0 + 1.0), (B_, Y - 2.4, Z1 - 1.0), cote, "agdr", b=(ac, {"D": 1.5}), D=3); o.plan([(B_, Y - 2.4, Z1), (X1, Y - 2.4, Z1), (X1, Y - 2.4, Z0), (B_, Y - 2.4, Z0)], ac, D=1.5)
    e = 0.9; h = Y - 0.9
    for a, b, c, d in ((X0, Z0, X1, Z0 + e), (X0, Z1 - e, X1, Z1), (X0, Z0 + e, X0 + e, Z1 - e), (X1 - e, Z0 + e, X1, Z1 - e), (B_ - 0.7, Z0 + e, B_, Z1 - e)): o.plan([(a, Y, b), (c, Y, b), (c, Y, d), (a, Y, d)], ac, D=3)
    def plateau(T):
        ac(T); T.ombre_bord(0.14, 0.6); k = (T.s > 1.4) & (T.s < T.w - 1.2) & (T.t > 1.3) & (T.t < T.h_ - 1.3)
        T.mettre(np.where(k, np.hypot((T.s % 1.5) - 0.75, (T.t % 1.5) - 0.75) - 0.17, 1), "#2c3033", 0.95, haut=-0.05, rond=0.04)
        for y in (0.8, T.h_ - 0.8): T.mettre(np.abs(T.t - y) - 0.12, "#7b8184", 0.7, haut=-0.08, rond=0.06)
        T.c = mel(T.c, hexa("#7a5a45"), 0.42 * lisse(0.56, 0.78, bruit3(P3(T.s * 0.16, T.t * 0.4, 2.0), 1, 14, 3)) * lisse(T.w * 0.75, 0, T.s))
    o.plan([(B_, h, Z0 + e), (X1 - e, h, Z0 + e), (X1 - e, h, Z1 - e), (B_, h, Z1 - e)], plateau, D=4)
    A = lambda x0, x1, z0, z1, y0, y1, p, ks: [o.plan(q, p, D=3) for k, q in dict(r=[(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], a=[(x1, y1, z1), (x0, y1, z1), (x0, y0, z1), (x1, y0, z1)], g=[(x0, y1, z1), (x0, y1, z0), (x0, y0, z0), (x0, y0, z1)], d=[(x1, y1, z0), (x1, y1, z1), (x1, y0, z1), (x1, y0, z0)]).items() if k in ks]
    A(B_, X1 - e, Z0 + e, Z1 - e, h, Y, ac, "arg"[:2] + "d"); A(X0 + e, B_ - 0.7, Z0 + e, Z1 - e, 8.2, Y, lambda T: (ac(T), T.ombre_bord(0.18, 0.8)), "argd")
    def fd(T): ac(T); T.ombre_bord(0.25, 0.8); T.mettre(T.disque(T.w / 2, T.h_ / 2, 1.05), "#7f8588", 1, haut=-0.1, rond=0.1); T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.72), "#141617", 1); T.c = mel(T.c, hexa("#6b4a38"), 0.35 * np.exp(-(np.hypot(T.s - T.w / 2, T.t - T.h_ / 2) / 2.2) ** 2))
    o.plan([(X0 + e, 8.2, Z0 + e), (B_ - 0.7, 8.2, Z0 + e), (B_ - 0.7, 8.2, Z1 - e), (X0 + e, 8.2, Z1 - e)], fd, D=4)
    for x0, x1, y1 in ((3.2, 7.0, 7.4), (23.6, 27.4, Y - 2.4)): o.boite((x0, 0.9, 5.4), (x1, y1, 10.8), cote, "agdr", D=2.6, cle="pied%d" % x0); o.boite((x0 - 0.8, 0, 2.8), (x1 + 0.8, 0.9, 13.4), ac, "agdhr", D=2.6, cle="soclea")
    o.boite((7.0, 3.2, 4.2), (23.6, 3.9, 12.0), ac, "arhb", D=2.4)
    r = avec(acier, "#c3c8ca", 365, "t", 0.6)
    o.boite((4.4, Y, 1.45), (5.8, Y + 0.7, 2.25), r, "agdh", D=5); o.boite((4.8, Y + 0.7, 1.6), (5.4, 19.4, 2.1), r, "agdr", D=4); o.boite((4.8, 19.4, 1.6), (5.4, 20.0, 6.8), r, "agdhb", D=4); o.boite((4.85, 18.4, 6.2), (5.35, 19.4, 6.7), r, "agdb", D=4); o.barre((5.4, Y + 1.8, 1.9), (7.2, Y + 2.5, 1.9), 0.35, 0.3, r, "ahr", D=4)
    def flex(T): vide(T); cable(T, [(0.4, 0.6), (1.2, 3.4), (3.8, 4.6), (5.6, 2.6), (6.6, 0.5)], 0.42, "#8f9699")
    o.plan([(1.6, Y + 0.6, Z1 + 0.06), (8.6, Y + 0.6, Z1 + 0.06), (8.6, Y - 4.8, Z1 + 0.06), (1.6, Y - 4.8, Z1 + 0.06)], flex, D=6, double=True); o.barre((8.0, Y + 0.35, 14.4), (9.8, Y + 0.7, 12.6), 0.7, 0.55, r, "ahrgd", D=5)                    # douchette
    n = avec(plastique, "#24272a", 366, 0.15); o.boite((26.2, h, 6.2), (29.6, h + 1.7, 10.2), n, "agdhr", D=4, rond=0.3)                                         # cale-tête
    def instr(T):
        acier(T, "#b9bec0", 367, "s", 0.4); T.ombre_bord(0.30, 0.5)
        for i, (x, l, c) in enumerate(((1.0, 3.4, 0), (1.9, 3.0, 1), (2.8, 3.6, 2), (3.8, 3.2, 0), (4.8, 3.7, 2), (5.9, 2.8, 1))):
            T.mettre(T.trait(x + 0.05, 0.7, x - 0.05, 0.6 + l) - 0.13, "#3c4245", 0.5); T.mettre(T.trait(x, 0.6, x, 0.6 + l) - 0.10, "#eef1f2", 1, haut=0.08, rond=0.08); T.mettre(T.trait(x, 0.6 + l * 0.6, x, 0.6 + l) - 0.17, ("#e7eaeb", "#2b2f33", "#d5dadc")[c], 1, haut=0.06, rond=0.08)
            if c == 2: [T.mettre(np.abs(T.disque(x + 0.26 * s, 0.55 + l, 0.24)) - 0.07, "#e7eaeb", 1) for s in (-1, 1)]
    with o.place(13.2, h, 5.6, ry=-9): o.boite((-3.5, 0, -2.4), (3.5, 0.7, 2.4), avec(acier, "#adb3b6", 368), "agdr", h=(instr, {"D": 7}), D=4)
    bl = drap("#c6ccc9", 41, 0.5)                                                                          # drap repoussé, qui pend devant
    with o.place(20.6, h, 9.6, ry=5):
        with o.piece("drapa"):
            P_ = [(-4.6, 0.02, -3.4), (4.4, 0.02, -4.2), (5.0, 0.02, 5.1), (-4.2, 0.02, 5.1)]; Q_ = [(-3.2, 1.9, -1.6), (3.4, 1.3, -2.4), (3.9, 1.6, 3.6), (-2.6, 2.2, 3.4)]; o.gaine([[Q_[3], Q_[2], Q_[1], Q_[0]], [P_[3], P_[2], P_[1], P_[0]]], bl, D=3.6); o.bouchon(Q_, bl, D=3.6)
    def pend(T): bl(T); y = T.h_ - 0.8 - 1.0 * bruit3(P3(T.s * 0.35, 0 * T.t, 2.0), 1, 5, 2) * 2; T.a = np.minimum(T.a, T.m(T.t - y)); T.c *= (0.90 + 0.14 * np.sin(T.s * 1.7 + 0.6 * np.sin(T.t * 0.4)))[..., None]
    for q in ([(16.4, Y + 0.95, 13.4), (25.4, Y + 0.95, 13.2), (25.6, Y + 0.10, 15.05), (16.2, Y + 0.10, 15.05)], [(16.2, Y + 0.10, 15.05), (25.6, Y + 0.10, 15.05), (25.0, 5.4, 15.35), (16.8, 5.4, 15.35)]): f = o.plan(q, bl if q[0][1] > Y + 0.5 else pend, D=4, double=True); f.exact = np.array(q, float)
    with o.place(11.0, 3.9, 8.0, ry=14): boite_med(o, 0)
    with o.place(16.6, 3.9, 8.2):
        def seau(T): ac(T); T.mettre(np.abs(T.t - 0.35) - 0.25, "#d0d5d7", 0.8)
        o.cylindre((0, 0, 0), (0, 1, 0), [(2.6, 3.4), (1.9, 0)], 7, seau, haut=lambda T: (ac(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 2.2), "#2b2f31", 1)), D=3.4)
    o.solide((0.8, 7.4, 1.4, 31.2, 13.2, 14.8), (2.4, 0, 2.8, 7.8, 7.4, 13.4), (22.8, 0, 2.8, 28.2, 7.4, 13.4), (7.0, 3.0, 4.2, 23.6, 4.4, 12.0))


# ------------------------------------------------------------------------------------------------ brancard
def tas_drap(o, w=9.0, p=7.0, h=1.9, coul="#c6ccc9", g=0):
    """Drap en tas : bosse irrégulière."""
    t = drap(coul, 41 + g, 0.55); r = np.random.default_rng(70 + g)
    with o.piece("tasd%d" % g):
        q = lambda k, y: [(k * w / 2 * math.sin(a) * r.uniform(0.85, 1.12), y, k * p / 2 * math.cos(a) * r.uniform(0.85, 1.12)) for a in (-math.pi / 2 + 2 * math.pi * (i + 0.5) / 6 for i in range(6))]; B, H_ = q(1.0, 0.02), q(0.52, h); o.gaine([H_, B], t, D=3.6); o.bouchon(H_[::-1], t, D=3.6)


def brancard(o):
    """Brancard d'ambulance debout, tête vers -z, centre au sol ; 10 x 12 x 25."""
    al = avec(acier, "#b2b8bb", 381, "s", 0.45); ja = avec(tole, "#cda233", 383, 0.5, nu="#8d9092", brille=0.2); no = avec(plastique, "#23262a", 382, 0.2)
    for x in (-4.6, 4.6): o.barre((x, 9.4, -12.2), (x, 9.4, 12.2), 0.8, 0.8, ja, "ahrb", D=3, cle="long")
    for z in (-12.2, 12.2): o.barre((-4.3, 9.4, z), (4.3, 9.4, z), 0.66, 0.66, no, "ahrb", D=3, cle="trav")
    def dess(T): T.fond("#30363b"); T.grain(0.05, 4, 384); T.mettre(np.abs((T.t / 4.4) % 1 - 0.5) * 4.4 - 0.45, "#8b9195", 0.9, haut=0.1, rond=0.1); T.ombre_bord(0.2, 0.7)
    o.plan([(-4.3, 9.4, 11.9), (4.3, 9.4, 11.9), (4.3, 9.4, -11.9), (-4.3, 9.4, -11.9)], dess, D=2.4)
    for x, s in ((-3.7, 1), (3.7, 1), (-3.0, -1), (3.0, -1)): o.barre((x, 9.2, -9.6 * s), (x, 1.3, 8.6 * s), 0.75, 0.6, al, "ahrb", D=3, cle="jambe")
    for z in (-8.6, 8.6): o.barre((-3.7, 1.3, z), (3.7, 1.3, z), 0.6, 0.6, al, "ahrb", D=3, cle="essieu")
    for x in (-3.9, 3.9):
        for z in (-8.6, 8.6):
            with o.place(x, 1.25, z): roulette(o)
    def mat(T):
        plastique(T, "#2d4860", 385, 0.18); T.c *= (0.94 + 0.10 * bruit3(T.P, 0.4, 386, 3))[..., None]; T.ombre_bord(0.10, 0.3)
        if T.w > 6 and T.h_ > 6:
            for y in ((3.4, 11.6) if T.h_ > 12 else (4.0,)): T.mettre(np.abs(T.t - y) - 0.62, "#17191c", 1, haut=0.10, rond=0.1); T.mettre(T.rect(T.w / 2 - 0.9, y - 0.8, T.w / 2 + 0.9, y + 0.8, 0.15), "#a3a9ac", 1, haut=0.14, rond=0.12); T.mettre(T.rect(T.w / 2 - 0.45, y - 0.4, T.w / 2 + 0.45, y + 0.4), "#8a2f2a", 1)
    o.coussin((-4.1, 9.9, -4.2), (4.1, 11.7, 11.8), mat, 0.5, "agdr", D=3.2)
    with o.place(0, 9.9, -4.2, rx=24): o.coussin((-4.0, 0, -7.9), (4.0, 1.8, 0), mat, 0.5, "agdr", D=3.2); o.boite((-4.0, -0.1, -7.8), (4.0, 0, -0.1), no, "b", D=1.6)


def sac_secours(o):
    """Sac de premiers secours ouvert, vert à croix blanche ; 7,4 x 4 x 4,6."""
    v = "#2f6d4c"
    def toile(T): tissu(T, v, 391, 0.05, 0.10, 0.1); T.mettre(np.abs(T.t - 0.35) - 0.12, "#15181a", 0.8)
    def av(T): toile(T); T.mettre(T.rect(0.8, 1.2, T.w - 0.8, T.h_ - 0.4, 0.3), "#286044", 1, haut=0.12, rond=0.15); T.mettre(T.croix(T.w / 2, T.h_ * 0.58, 1.05, 0.68), "#e9ebe6", 1); T.mettre(np.abs(T.t - 1.45) - 0.09, "#c6cbca", 0.7)
    def cont(T):
        T.fond("#1b2a22"); r = np.random.default_rng(92)
        for k in range(11):
            x, y, a = r.uniform(0.8, T.w - 0.8), r.uniform(0.6, T.h_ - 0.6), r.uniform(-0.6, 0.6); c, s = math.cos(a), math.sin(a); d = np.maximum(np.abs((T.s - x) * c + (T.t - y) * s) - 1.1, np.abs(-(T.s - x) * s + (T.t - y) * c) - 0.7); T.mettre(d - 0.1, "#0f1712", 0.5); T.mettre(d, ["#e6e4dc", "#cfd8dc", "#d8c79a", "#e6e4dc", "#3d6f96"][k % 5], 1, haut=0.1, rond=0.1)
    def rab(T): toile(T); [T.mettre(np.abs(T.t - y) - 0.10, "#17231c", 0.8) for y in (1.4, 2.8)]
    with o.piece("sacsec"):
        o.boite((-3.7, 0, -2.3), (3.7, 4.0, 2.3), toile, "gdr", a=(av, {"D": 6}), D=3.4); o.plan([(-3.6, 3.5, -2.2), (3.6, 3.5, -2.2), (3.6, 3.5, 2.2), (-3.6, 3.5, 2.2)], cont, D=6)
        with o.place(0, 4.0, -2.3, rx=-24): o.plan([(-3.7, 4.2, 0), (3.7, 4.2, 0), (3.7, 0, 0), (-3.7, 0, 0)], rab, D=4, double=True)


@meuble("brancard_renverse", (1, 1, 2), matiere="metal", noms=("Brancard renversé", "Overturned Stretcher", "Опрокинутые носилки"))
def brancard_renverse(o):
    with o.place(0, 0, 0, ry=5, pivot=(8, 0, 15)):
        with o.place(14.2, 0, 13.4, rz=79, sol=0): brancard(o)                                            # sur le flanc, matelas vers la gauche, roues à droite
    with o.place(10.4, 0, 14.6, ry=20): tas_drap(o, 6.4, 8.4, 1.9)
    with o.place(4.8, 0, 28.8, ry=12): sac_secours(o)
    with o.place(12.0, 0, 28.8, ry=-12): compresses(o, 6.6, 4.4, 2)
    with o.place(13.6, 0, 26.2, rx=90, ry=-36, sol=0): flacon(o, 0)
    with o.place(10.6, 0, 30.4, ry=26): boite_med(o, 1)
    o.solide((1.6, 0, 0.8, 13.6, 10.4, 26.0), (1.0, 0, 26.4, 8.6, 4.0, 31.2))


# ------------------------------------------------------------------------------------------------ chariot à linge
@meuble("chariot_linge", (1, 1, 1), matiere="tissu", noms=("Chariot à linge", "Laundry Cart", "Тележка для белья"))
def chariot_linge(o):
    al = avec(acier, "#a7adb0", 401, "s", 0.4)
    def toile(T):
        tissu(T, "#a59d86", 402, 0.06, 0.16, 0.12); T.mettre(np.abs(T.t - 1.1) - 0.55, "#3f5d78", 0.95); T.crasse(0.20, 403, 0.5, 0.9, (0.30, 0.26, 0.20)); T.couture([(0.7, 2.2), (0.7, T.h_ - 0.5), (T.w - 0.7, T.h_ - 0.5), (T.w - 0.7, 2.2)], "#6f6852", pas=0.4)
        T.c *= (0.90 + 0.12 * np.sin(T.s * 0.9 + 0.8 * bruit3(T.P, 0.3, 404, 2) * 6))[..., None]
    def devant(T): toile(T); av = T.c.copy(); T.texte("LINGE", T.w * 0.37, T.h_ * 0.50, 1.5, "#3f5d78"); T.c = mel(T.c, av, 0.45 * lisse(0.5, 0.65, bruit3(T.P, 1.6, 405, 3)))
    k = lambda y, a, b, c, d: [(a, y, c), (a, y, d), (b, y, d), (b, y, c)]                                # contour vu de dehors, de gauche à droite
    H_, B_ = k(12.6, 1.7, 14.3, 2.1, 13.9), k(2.4, 3.0, 13.0, 3.3, 12.7); f = lambda i, j: devant if j == 1 else toile; f.par_face = True
    o.gaine([H_, B_], f, D=4); o.bouchon(B_, avec(tissu, "#8d866f", 406), D=1.6)
    I_ = k(8.6, 2.2, 13.8, 2.6, 13.4); o.gaine([[H_[j] for j in (3, 2, 1, 0)], [I_[j] for j in (3, 2, 1, 0)]], lambda T: (tissu(T, "#8f8872", 407), T.ombre_bord(0.2, 1.0)), D=2.4)
    for a, b in (((1.6, 12.7, 13.9), (14.4, 12.7, 13.9)), ((14.4, 12.7, 2.1), (1.6, 12.7, 2.1)), ((1.7, 12.62, 2.1), (1.7, 12.62, 13.9)), ((14.3, 12.62, 13.9), (14.3, 12.62, 2.1))): o.barre(a, b, 0.7, 0.7, al, "ahr", D=3)
    for x in (2.2, 13.8):
        for z in (2.6, 13.4):
            o.barre((x, 2.0, z), (x + (0.6 if x > 8 else -0.6) * 0.8, 12.4, z + (0.6 if z > 8 else -0.6) * 0.8), 0.55, 0.55, al, "ar" + "h", haut=(1 if x > 8 else -1, 0, 0), D=3, cle="poteau")
            with o.place(x, 1.05, z, ry=(25, -40, 70, 10)[(x > 8) * 2 + (z > 8)]): roulette(o, 1.05, 0.75)
    with o.place(6.4, 9.6, 6.6, ry=12): tas_drap(o, 9.6, 8.6, 4.6, "#c6ccc9", 0)
    with o.place(10.4, 9.2, 9.8, ry=-30): tas_drap(o, 7.2, 7.4, 3.8, "#7f97a6", 1)
    with o.place(5.6, 10.0, 10.0, ry=20): tas_drap(o, 5.6, 5.0, 2.6, "#c4bda8", 2)
    bl = drap("#c6ccc9", 45, 0.5)                                                                          # un drap qui pend devant
    def pend(T): bl(T); y = T.h_ - 0.3 - 2.2 * bruit3(P3(T.s * 0.45, 0 * T.t, 2.0), 1, 7, 2); T.a = np.minimum(T.a, T.m(T.t - y)); T.c *= (0.90 + 0.14 * np.sin(T.s * 2.1))[..., None]
    for q, p in (([(10.0, 13.3, 11.4), (13.6, 13.3, 11.8), (13.6, 13.15, 14.35), (9.8, 13.15, 14.35)], bl), ([(9.8, 13.15, 14.35), (13.6, 13.15, 14.35), (13.3, 6.0, 14.6), (10.2, 6.0, 14.6)], pend)): v = o.plan(q, p, D=4, double=True); v.exact = np.array(q, float)
    o.solide((1.4, 0, 1.8, 14.6, 13.0, 14.2))


# ------------------------------------------------------------------------------------------------ comptoir de pharmacie
def rayon(T, x0, x1, y1, g, vide_=0.35, haut=(1.1, 2.0)):
    """Rangée de boîtes de médicaments debout sur une tablette (bas en y1), avec des trous."""
    r = np.random.default_rng(g); x = x0
    while x < x1 - 0.7:
        w, h = r.uniform(0.8, 1.7), r.uniform(*haut)
        if r.random() > vide_:
            d = T.rect(x, y1 - h, min(x + w, x1), y1); c = ("#3f7d5c", "#3d6f96", "#c07c34", "#8a2f2a", "#6a5a8a")[int(r.integers(5))]; T.mettre(d - 0.06, "#14181a", 0.5); T.mettre(d, "#e5e3da", 1, haut=0.08, rond=0.08); T.mettre(np.maximum(d, y1 - h * 0.45 - T.t), c, 0.95); T.mettre(np.maximum(d + 0.18, np.abs(T.t - y1 + h * 0.72) - 0.10), "#5b6166", 0.7)
        x += w + 0.10


def caisse_enreg(o):
    """Caisse enregistreuse, tiroir sorti ; 7 x 5,4 x 6, posée."""
    n = avec(plastique, "#2a2e32", 421, 0.2, 0.3)
    def face(T):
        n(T); T.mettre(T.rect(0.6, 0.5, T.w - 0.6, 1.7, 0.1), "#0f1416", 1, haut=-0.05, rond=0.05); T.mettre(T.rect(1.0, 0.8, 3.6, 1.4), "#355045", 0.9)
        for j in range(3):
            for i in range(6): T.mettre(T.rect(0.8 + 0.92 * i, 2.1 + 0.62 * j, 1.55 + 0.92 * i, 2.58 + 0.62 * j, 0.06), ("#c9c5b8", "#c9c5b8", "#8a2f2a", "#3f7d5c")[(i * 5 + j) % 4 if i > 3 else 0], 1, haut=0.08, rond=0.06)
    def monnaie(T):
        T.fond("#1c1f22")
        for i in range(4): T.mettre(T.rect(0.3 + 1.65 * i, 0.3, 1.8 + 1.65 * i, 2.2, 0.1), "#33383c", 1, haut=-0.08, rond=0.08); T.mettre(T.rect(0.45 + 1.65 * i, 0.5, 1.6 + 1.65 * i, 1.6), ("#8fa081", "#1c1f22", "#a59a72", "#1c1f22")[i], 0.9 if i % 2 == 0 else 0)
    with o.piece("caissenr"):
        o.boite((-3.5, 0, -3.0), (3.5, 1.7, 3.0), n, "agdrb", D=3.4); o.boite((-3.1, 0.25, 3.0), (3.1, 1.4, 5.4), n, "agdb", h=(monnaie, {"D": 6}), D=3.4)
        o.plan([(-3.5, 5.4, -1.6), (3.5, 5.4, -1.6), (3.5, 1.7, 2.6), (-3.5, 1.7, 2.6)], face, D=6); o.plan([(3.5, 5.4, -3.0), (-3.5, 5.4, -3.0), (-3.5, 1.7, -3.0), (3.5, 1.7, -3.0)], n, D=2); o.plan([(-3.5, 5.4, -3.0), (3.5, 5.4, -3.0), (3.5, 5.4, -1.6), (-3.5, 5.4, -1.6)], n, D=3)
        for s in (-1, 1): q = [(3.5 * s, 5.4, -1.6), (3.5 * s, 5.4, -3.0), (3.5 * s, 1.7, -3.0), (3.5 * s, 1.7, 2.6)]; o.plan(q if s > 0 else [q[1], q[0], q[3], q[2]], n, D=3)


@meuble("comptoir_pharmacie_saccage", (2, 1, 1), matiere="bois", noms=("Comptoir de pharmacie saccagé", "Ransacked Pharmacy Counter", "Разгромленный аптечный прилавок"))
def comptoir_pharmacie_saccage(o):
    BL, VE = "#c9ccc6", "#2f6d4c"; b = lambda T: (tole(T, BL, 411, 0.5, nu="#8d8a80", sale=0.14), T.ombre_bord(0.08, 0.3)); so = avec(tole, "#3a4043", 412, 0.4); Z = 11.4
    def panneau(T):
        b(T); T.mettre(T.h_ - T.t - 1.5, VE, 1); T.mettre(np.abs(T.t - (T.h_ - 1.75)) - 0.10, "#e2e4de", 0.9); T.mettre(T.rect(3.2, 1.6, 9.6, 8.0, 0.4), VE, 1, haut=0.08, rond=0.1); T.mettre(T.croix(6.4, 4.8, 2.45, 1.55), "#e9ebe6", 1)
        d = T.poly([(11.0, 5.9), (11.9, 5.2), (13.0, 5.4), (14.3, 4.9), (14.5, 6.2), (14.1, 7.4), (14.4, 8.5), (13.0, 8.2), (12.2, 8.7), (11.6, 7.6)])                  # panneau enfoncé d'un coup de pied
        T.mettre(d - 0.26, "#a08c68", 0.95); T.mettre(d, "#211d17", 1, haut=-0.2, rond=0.1)
        for a in ((14.3, 4.9, 15.0, 3.2), (12.2, 8.7, 11.5, 9.8), (11.0, 5.9, 10.2, 5.5)): T.mettre(T.trait(*a) - 0.05, "#6f6a5e", 0.9)
    o.boite((0.6, 0.9, 1.4), (16.2, 12.4, Z), b, "g", a=(panneau, {"D": 5}), D=3.2)
    o.boite((1.0, 0, 1.8), (31.0, 0.9, Z - 0.5), so, "agd", D=2)
    def dos(T):                                                                                            # côté vendeur : tablettes ouvertes, à moitié vides
        b(T); T.mettre(T.rect(0.9, 0.8, T.w - 0.9, T.h_ - 0.8), "#4c5456", 1, haut=-0.3, rond=0.2)
        for y in (T.h_ * 0.47, T.h_ - 0.9): rayon(T, 1.2, T.w - 1.2, y, int(y * 10), 0.55, (1.4, 3.0)); T.mettre(np.abs(T.t - y - 0.22) - 0.22, "#a8aca7", 1)
        for x in (T.w * 0.34, T.w * 0.67): T.mettre(np.abs(T.s - x) - 0.25, "#b7bab4", 1, haut=0.1, rond=0.1)
    o.plan([(31.4, 12.4, 1.4), (0.6, 12.4, 1.4), (0.6, 0.9, 1.4), (31.4, 0.9, 1.4)], dos, D=3)
    # vitrine éventrée
    X0, X1 = 16.2, 31.4; o.boite((X0, 0.9, Z - 0.7), (X1, 2.6, Z), b, "ah", D=4); o.boite((X1 - 0.7, 2.6, Z - 0.7), (X1, 12.4, Z), b, "ag", D=4); o.boite((X0, 2.6, Z - 0.7), (X0 + 0.7, 12.4, Z), b, "ad", D=4)
    o.plan([(X1, 12.4, Z), (X1, 12.4, 1.4), (X1, 0.9, 1.4), (X1, 0.9, Z)], b, D=3)
    def fondv(T): T.fond("#8b9290"); T.ombre_bord(0.35, 1.2); T.mettre(np.abs(T.t - T.h_ * 0.52) - 0.20, "#5e6664", 0.9); rayon(T, 0.6, T.w - 0.5, T.h_ * 0.50, 15, 0.45, (1.6, 3.2))
    o.plan([(X0 + 0.7, 12.4, 4.6), (X1 - 0.7, 12.4, 4.6), (X1 - 0.7, 1.9, 4.6), (X0 + 0.7, 1.9, 4.6)], (fondv), D=5, ao=0.6)
    gr = lambda T: (T.fond("#7f8785"), T.ombre_bord(0.3, 1.0))
    o.plan([(X0 + 0.7, 12.4, Z - 0.7), (X0 + 0.7, 12.4, 4.6), (X0 + 0.7, 1.9, 4.6), (X0 + 0.7, 1.9, Z - 0.7)], gr, D=2, ao=0.6); o.plan([(X1 - 0.7, 12.4, 4.6), (X1 - 0.7, 12.4, Z - 0.7), (X1 - 0.7, 1.9, Z - 0.7), (X1 - 0.7, 1.9, 4.6)], gr, D=2, ao=0.6)
    def bas_v(T): gr(T); rayon(T, 0.8, T.w - 0.8, T.h_ - 0.4, 18, 0.3, (1.0, 2.2)); rayon(T, 1.6, T.w - 0.8, T.h_ * 0.55, 21, 0.4, (1.0, 2.2))
    o.plan([(X0 + 0.7, 1.9, 4.6), (X1 - 0.7, 1.9, 4.6), (X1 - 0.7, 1.9, Z - 0.7), (X0 + 0.7, 1.9, Z - 0.7)], bas_v, D=5, ao=0.6)
    def verre_(T):
        vide(T); g = "#b9cdd2"; w, h = T.w, T.h_
        for P_ in (((0, 0), (5.2, 0), (3.4, 1.8), (1.9, 1.5), (1.2, 4.4), (0, 5.6)), ((0, h), (0, h - 3.2), (1.5, h - 1.6), (3.4, h - 2.3), (5.4, h)), ((w, h), (w - 6.2, h), (w - 4.1, h - 1.3), (w - 2.6, h - 1.1), (w - 1.6, h - 4.0), (w, h - 5.4)), ((w, 0), (w, 1.6), (w - 2.2, 0.8), (w - 3.8, 0))):
            d = T.poly(P_); pose(T, d, g); T.mettre(np.abs(d + 0.10) - 0.10, "#e8f1f3", 0.9)
    o.plan([(X0 + 0.7, 12.4, Z - 0.35), (X1 - 0.7, 12.4, Z - 0.35), (X1 - 0.7, 2.6, Z - 0.35), (X0 + 0.7, 2.6, Z - 0.35)], verre_, D=5, double=True)
    # plateau
    def dessus(T):
        stratifie(T, "#a98a62", "#83663f", 413); T.ombre_bord(0.10, 0.4); T.mettre(T.disque(24.0, 7.4, 2.4) + (bruit3(T.P, 0.9, 5, 3) - 0.5) * 3, "#5a452c", 0.35)
        for a in ((6, 9.4, 12, 7.8), (18, 3, 21, 4.4)): T.mettre(T.trait(*a) - 0.05, "#5e4a31", 0.7)
    o.boite((0.2, 12.4, 0.9), (31.8, 13.3, 12.0), avec(stratifie, "#8c6f49", "#6e5434", 414), "agdr", h=(dessus, {"D": 4}), b=(so, {"D": 1.5}), D=4)
    with o.place(7.0, 13.3, 5.4, ry=22): caisse_enreg(o)
    for x, y, z, ry, v in ((14.6, 13.3, 8.6, 34, 0), (17.8, 13.3, 5.2, -14, 1), (21.0, 13.3, 9.6, 62, 2), (3.0, 0, 13.9, 14, 1), (19.0, 0, 14.0, -28, 0), (22.0, 1.9, 7.4, 40, 2)):
        with o.place(x, y, z, ry=ry): boite_med(o, v, "agdh" if y else "agdhr")
    with o.place(26.4, 13.3, 5.6, ry=-16):                                                                # présentoir de carton
        c_ = avec(carton, "#d2d3cc", 415, 0.06)
        def pre(T): c_(T); T.mettre(T.t - 1.5, VE, 1); T.mettre(T.croix(T.w / 2, 0.78, 0.52, 0.34), "#e9ebe6", 1); T.mettre(T.rect(0.3, 1.8, T.w - 0.3, T.h_ - 0.3), "#6d7470", 1, haut=-0.1, rond=0.1); [rayon(T, 0.5, T.w - 0.5, y, int(50 + y * 7), 0.25, (0.9, 1.5)) for y in (T.h_ * 0.62, T.h_ - 0.45)]
        o.boite((-2.7, 0, -1.4), (2.7, 5.6, 1.4), c_, "gdhr", a=(pre, {"D": 6}), D=3.4)
    with o.place(24.6, 0, 14.4, rx=90, ry=40, sol=0): flacon(o, 0)
    with o.place(12.4, 13.3, 3.4): flacon(o, 1)
    with o.place(16.8, 13.35, 10.0, rx=90, ry=-70, sol=13.3): flacon(o, 2)
    with o.place(9.6, 0, 14.0): compresses(o, 8.6, 3.4, 3)
    def eclats(T):
        vide(T); r = np.random.default_rng(17)
        for k in range(16): x, y = r.uniform(0.6, T.w - 0.6), r.uniform(0.4, T.h_ - 0.4); a = r.uniform(0, 6.28); q = [(x + r.uniform(0.3, 0.9) * math.cos(a + i * 2.1), y + r.uniform(0.25, 0.7) * math.sin(a + i * 2.1)) for i in range(3)]; d = T.poly(q); pose(T, d, "#bdd0d5"); T.mettre(np.abs(d + 0.06) - 0.06, "#eef5f6", 0.9)
    o.plan([(20.4, 0.10, 11.6), (31.6, 0.10, 11.6), (31.6, 0.10, 15.8), (20.4, 0.10, 15.8)], eclats, D=6)
    o.solide((0.2, 12.4, 0.9, 31.8, 13.3, 12.0), (0.6, 0, 1.4, 16.4, 12.4, 11.4), (16.4, 0, 1.4, 31.4, 12.4, 11.4))


# ------------------------------------------------------------------------------------------------ coffre-fort
def lingots(o):
    """Trois lingots, un au-dessus de deux."""
    def l(T): acier(T, "#c39a37", 441, "s", 0.55); T.ombre_bord(0.18, 0.25); T.mettre(T.rect(T.w * 0.28, T.h_ * 0.35, T.w * 0.72, T.h_ * 0.65, 0.05), "#8d6b22", 0.55, haut=-0.05, rond=0.05)
    with o.piece("lingots"):
        for x, y, z in ((0, 0, -1.0), (0, 0, 1.0), (0.3, 1.25, 0)): o.boite((x - 1.9, y, z - 0.85), (x + 1.9, y + 1.2, z + 0.85), l, "agdh", D=5, cle="lg", rond=0.2)


def liasses(o, n=2, g=0):
    """Liasses de billets côte à côte."""
    def cote(T):
        T.fond("#a3ad8b"); T.c *= (0.82 + 0.26 * bruit3(P3(T.s * 0.5, T.t * 14, 1), 1, 6, 1))[..., None]
        for i in range(n): T.mettre(np.abs(T.s - T.w * (i + 0.5) / n) - 0.32, "#d9cfa8", 1); T.mettre(np.abs(T.s - T.w * i / n) - 0.07, "#2f3526", 0.9 if i else 0)
    def des(T):
        T.fond("#93a07d")
        for i in range(n): x = T.w * i / n; q = T.w / n; T.mettre(np.abs(T.rect(x + 0.18, 0.16, x + q - 0.18, T.h_ - 0.16)) - 0.05, "#5b6a4a", 0.8); T.mettre(np.hypot((T.s - x - q / 2) * 0.8, T.t - T.h_ / 2) - 0.36, "#6c7b58", 0.9); T.mettre(np.abs(T.s - x - q / 2) - 0.32, "#d9cfa8", 0.95, haut=0.05, rond=0.05); T.mettre(np.abs(T.s - x) - 0.07, "#2f3526", 0.9 if i else 0)
    with o.piece("liasse%d" % n): o.boite((-1.35 * n, 0, -0.65), (1.35 * n, 1.0, 0.65), cote, "agdhr", h=(des, {"D": 7}), D=5)


@meuble("coffre_fort_ouvert", (2, 2, 1), matiere="metal", noms=("Coffre-fort ouvert", "Open Bank Safe", "Открытый банковский сейф"))
def coffre_fort_ouvert(o):
    V_ = "#33423b"; m = lambda T: (tole(T, V_, 431, 0.6, nu="#a3a79f", sale=0.10, brille=0.15)); st = avec(acier, "#9aa1a4", 432, "t", 0.5); or_ = "#a98b43"
    X0, X1, Y0, Y1, Z0, Z1 = 0.4, 16.0, 0.8, 30.2, 0.4, 11.6; ep = 1.7
    def flanc(T): m(T); d = T.rect(0.9, 0.9, T.w - 0.9, T.h_ - 0.9, 0.5); T.mettre(np.abs(d) - 0.10, or_, 0.9); T.mettre(np.abs(d + 0.45) - 0.04, or_, 0.6)
    o.boite((X0, Y0, Z0), (X1, Y1, Z1), flanc, "gdh", r=(m, {"D": 1.6}), D=3); o.boite((X0 + 0.7, 0, Z0 + 0.6), (X1 - 0.7, Y0, Z1 - 0.6), avec(tole, "#1c2220", 433, 0.2), "agd", D=2)
    def cadre(T): st(T); T.ombre_bord(0.10, 0.25)
    for a, b, c, d in ((X0, Y0, X1, Y0 + ep), (X0, Y1 - ep, X1, Y1), (X0, Y0 + ep, X0 + ep, Y1 - ep), (X1 - ep, Y0 + ep, X1, Y1 - ep)): o.boite((a, b, Z1 - 0.1), (c, d, Z1), cadre, "a", D=4)
    def dedans(T): tole(T, "#7f8a85", 434, 0.1, sale=0.05); T.ombre_bord(0.25, 1.4)
    retourner(o.boite((X0 + ep, Y0 + ep, Z0 + 1.0), (X1 - ep, Y1 - ep, Z1 - 0.1), (dedans, {"ao": 0.55}), "gdrhb", D=2.4))
    def tir(T):
        dedans(T); w, h = T.w / 3, T.h_ / 2
        for i in range(3):
            for j in range(2):
                d = T.rect(i * w + 0.18, j * h + 0.18, (i + 1) * w - 0.18, (j + 1) * h - 0.18, 0.08); ouv = (i, j) == (1, 0); T.mettre(d, "#171b1a" if ouv else "#9aa39f", 1, haut=-0.2 if ouv else 0.10, rond=0.1); T.mettre(np.abs(d) - 0.05, "#3a4340", 0.8)
                if not ouv: T.mettre(T.disque((i + 0.75) * w, (j + 0.5) * h, 0.26), "#3a4340", 1); T.mettre(T.rect(i * w + 0.6, (j + 0.32) * h, i * w + 1.8, (j + 0.62) * h), "#d8cfae", 0.9)
    o.boite((X0 + ep, Y0 + ep, Z0 + 1.0), (X1 - ep, 9.4, Z1 - 1.4), dedans, "", a=(tir, {"D": 5}), h=(dedans, {"D": 3, "ao": 0.6}), D=3)                                                    # coffrets individuels, un forcé
    for y in (16.0, 22.4): o.boite((X0 + ep, y - 0.55, Z0 + 1.0), (X1 - ep, y, Z1 - 1.6), cadre, "a", h=(dedans, {"D": 3, "ao": 0.6}), b=(dedans, {"D": 1.6, "ao": 0.6}), D=4, cle="tabc")
    with o.place(5.6, 9.4, 6.0, ry=10): lingots(o)
    with o.place(11.0, 16.0, 6.4, ry=-12): liasses(o)
    with o.place(4.6, 16.0, 6.4, ry=18, rx=0): pile_dossiers(o, 1.8, 3, 3.6, "agdh")
    with o.place(6.6, 22.4, 6.6, ry=6): liasses(o)
    # porte, ouverte à plat vers la droite : on voit le mécanisme
    W_, H_ = 13.6, 27.4
    def meca(T):
        st(T); T.ombre_bord(0.12, 0.4); w, h = T.w, T.h_; T.mettre(T.rect(1.3, 1.6, w - 1.3, h - 1.6, 0.4), "#3b4442", 1, haut=-0.2, rond=0.15); T.ombre_bord(0.0)
        for y in (3.6, 9.4, h - 9.4, h - 3.6): T.mettre(T.rect(3.2, y - 0.55, w - 0.2, y + 0.55, 0.15), "#b9bfc1", 1, haut=0.2, rond=0.25, brillant=0.6); T.mettre(T.rect(w - 2.6, y - 0.95, w - 1.6, y + 0.95, 0.15), "#8a6f32", 1, haut=0.22, rond=0.2)
        for x in (3.8, w * 0.5): T.mettre(T.rect(x - 0.45, 2.6, x + 0.45, h - 2.6, 0.2), "#a4abad", 1, haut=0.25, rond=0.25, brillant=0.5)
        q = np.hypot(T.s - w * 0.5, T.t - h / 2); an = np.arctan2(T.t - h / 2, T.s - w * 0.5); T.mettre(q - 2.9 - 0.22 * np.sign(np.sin(an * 14)), "#14181a", 0.5); T.mettre(q - 2.7 - 0.22 * np.sign(np.sin(an * 14)), "#a98b43", 1, haut=0.3, rond=0.3, brillant=0.5); T.mettre(q - 1.7, "#7c6428", 1); T.mettre(q - 0.9, "#c6cbcd", 1, haut=0.2, rond=0.3, brillant=0.6)
        for i in range(5): a = 2 * math.pi * i / 5 + 0.3; T.mettre(T.disque(w * 0.5 + 2.05 * math.cos(a), h / 2 + 2.05 * math.sin(a), 0.26), "#5f4c1d", 1)
        for x in (0.65, w - 0.65):
            for y in (0.8, h / 2, h - 0.8): T.vis(x, y, 0.24, "#c9cdcf")
    def dehors(T):
        flanc(T); q = np.hypot(T.s - T.w * 0.42, T.t - T.h_ * 0.5); T.mettre(np.abs(q - 1.9) - 0.30, "#c3c8ca", 1, haut=0.3, rond=0.2, brillant=0.6); [T.mettre(T.trait(T.w * 0.42, T.h_ * 0.5, T.w * 0.42 + 3.1 * math.cos(a), T.h_ * 0.5 + 3.1 * math.sin(a)) - 0.24, "#c3c8ca", 1, haut=0.2, rond=0.2) for a in (0.4 + 1.257 * i for i in range(5))]; T.mettre(q - 0.7, or_, 1, haut=0.2, rond=0.2); T.mettre(T.disque(T.w * 0.42, T.h_ * 0.30, 1.0), "#1a1d1c", 1, haut=0.2, rond=0.2)
    with o.place(16.6, 1.4, 11.8, ry=-6):
        o.boite((0.6, 0, -1.5), (0.6 + W_, H_, 0.4), cadre, "gdhb", a=(cadre, {"D": 3}), r=(dehors, {"D": 3}), D=3); o.boite((1.4, 0.8, 0.4), (W_ - 0.2, H_ - 0.8, 1.4), cadre, "gdhb", a=(meca, {"D": 5}), D=4)
        for y in (3.6, 9.4, H_ - 9.4, H_ - 3.6): o.boite((W_ + 0.6, y - 0.6, -0.9), (W_ + 1.7, y + 0.6, 0.2), avec(acier, "#c9ced0", 435, "s", 0.6), "adhb", D=5, cle="pene")
    for y in (4.6, 22.8): o.cylindre((16.5, y, 11.9), (0, 1, 0), [(0.95, 3.4), (0.95, 0)], 6, st, haut=st, D=4, garder=lambda k: k not in (3,), cle="gond")
    def billets(T):
        vide(T); r = np.random.default_rng(23)
        for k in range(9):
            x, y, a = r.uniform(1.3, T.w - 1.3), r.uniform(0.9, T.h_ - 0.9), r.uniform(-1.2, 1.2); c, s = math.cos(a), math.sin(a); u, v = (T.s - x) * c + (T.t - y) * s, -(T.s - x) * s + (T.t - y) * c; d = np.maximum(np.abs(u) - 1.15, np.abs(v) - 0.52); pose(T, d, ("#a3ad8b", "#b5a981", "#98a7a0")[k % 3], haut=0.04, rond=0.05); T.mettre(np.abs(d + 0.13) - 0.04, "#5b6a4a", 0.8); T.mettre(np.hypot(u * 0.8, v) - 0.28, "#6c7b58", 0.9)
    o.plan([(4.4, 0.10, 11.8), (17.4, 0.10, 11.8), (17.4, 0.10, 15.9), (4.4, 0.10, 15.9)], billets, D=6)
    with o.place(3.0, 0, 13.8, ry=24): liasses(o)
    with o.place(20.6, 0, 5.6, ry=-16):                                                                   # cassette vidée derrière la porte
        def cas(T): tole(T, "#4a555c", 436, 0.8, sale=0.14); contour(T, 0.25, 0.10, 0.4)
        o.boite((-3.2, 0, -2.2), (3.2, 2.6, 2.2), cas, "agdr", h=(lambda T: (T.fond("#1d2225"), T.ombre_bord(0.3, 0.6)), {"D": 3}), D=3.6)
    o.solide((0.4, 0, 0.4, 16.0, 30.2, 11.6), (16.6, 1.4, 10.2, 31.8, 28.8, 13.6))
