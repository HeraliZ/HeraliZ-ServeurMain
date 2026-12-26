"""Articles posés sur les étagères par thème : caisses, bocaux, pneus, linge... Chacun tient dans une boîte de largeur, hauteur et profondeur connues, coin bas
gauche avant en (0, 0, 0), vers le fond ; « faces » : les faces à dessiner (celles que ses voisins cachent sont laissées de côté)."""
from archives import *

ARTICLES = {}                                # nom -> (largeur, hauteur, profondeur, fonction)


def article(nom, w, h, d):
    def deco(fn): ARTICLES[nom] = (w, h, d, fn); return fn
    return deco


def bloc(o, nom, larg, haut, prof, faces, c, D=3.5, **P):
    """Caisse droite : c peint ce qui n'a pas de peintre à lui ; P : peintre (ou (peintre, options)) par face."""
    P.setdefault("r", (P["g"][0] if "g" in P and isinstance(P["g"], tuple) else P.get("g", c), {"D": 2.0}))
    with o.piece(nom): return o.boite((0, 0, -prof), (larg, haut, 0), c, "".join(q for q in faces if q not in P), D=D, **{q: v for q, v in P.items() if q in faces})


def etiquette(T, x0, y0, x1, y1, bande="#8d3430", g=1, fond_="#e2ddcd", lig=True):
    T.mettre(T.rect(x0, y0, x1, y1, 0.04), fond_, 1, haut=0.02, rond=0.03); T.mettre(T.rect(x0, y0, x1, y0 + min(0.5, (y1 - y0) * 0.28)), bande, 0.95)
    if lig: lignes(T, x0 + 0.25, y0 + (y1 - y0) * 0.36, x1 - 0.25, y1 - 0.12, 0.42, "#42474d", 0.85, g, 0.15, 0.0, 9)


def croix_blanche(T, cx, cy, r, fond_, disque=None):
    """Croix de secours : toujours blanche, sur vert ou sur rouge."""
    if disque: T.mettre(T.disque(cx, cy, disque), fond_, 1)
    T.mettre(T.croix(cx, cy, r, r * 0.72), "#f0efe8", 1)


def cannette(T, x0, w, y0, h, corps, bandeau=None, coul="#c9ccce", g=0):
    """Boîte ronde vue de face, peinte avec son arrondi."""
    x = (T.s - x0) / w; d = T.rect(x0 + 0.03, y0 + 0.03, x0 + w - 0.03, y0 + h - 0.03, 0.10); k = T.m(d); q = np.sqrt(np.clip(1 - (2 * x - 1) ** 2, 0, 1)); T.c = mel(T.c, hexa(corps), k)
    if bandeau: T.c = mel(T.c, hexa(bandeau), k * (np.abs(T.t - y0 - h * 0.56) < h * 0.15)); T.c = mel(T.c, hexa("#ded8c6"), 0.9 * k * (np.abs(T.t - y0 - h * 0.30) < h * 0.05) * (np.abs(x - 0.5) < 0.30))
    for y in (y0 + 0.16, y0 + h - 0.16): T.c = mel(T.c, hexa(coul), k * (np.abs(T.t - y) < 0.14))
    T.c = mel(T.c, T.c * (0.42 + 0.66 * q[..., None]) + 0.13 * np.exp(-((x - 0.34) / 0.09) ** 2)[..., None], k)


# ------------------------------------------------------------------------------------------------ militaire
OLIVE, BRUN_C = "#6b7650", "#a88760"


@article("mun", 4.4, 5.2, 7.6)
def mun(o, faces, v=0):
    c = avec(tole, OLIVE, 90, 0.8, "#8c8f86", 0.14)
    def av(T): c(T); rainure(T, T.t - 1.0, 0.12, 0.7); T.mettre(T.rect(T.w / 2 - 0.55, 0.45, T.w / 2 + 0.55, 2.1, 0.08), "#3f4833", 1, haut=0.12, rond=0.1); T.mettre(T.rect(T.w / 2 - 0.35, 1.5, T.w / 2 + 0.35, 1.8), "#8c8f86", 0.8); T.texte(("7,62", "5,56", "12,7")[v % 3], T.w / 2, 3.05, 0.95, "#d0b455"); lignes(T, 0.7, 3.8, T.w - 0.7, 4.8, 0.42, "#d0b455", 0.75, 4 + v, 0.15, 0.0, 9)
    def co(T): c(T); rainure(T, T.t - 1.0, 0.12, 0.7); d = T.rect(0.8, 1.8, T.w - 0.8, T.h_ - 0.6, 0.2); T.h += 0.12 * lisse(0.12, -0.12, d); T.mettre(np.abs(d) - 0.05, "#343b2a", 0.5)
    def de(T): c(T); contour(T, 0.25, 0.10, 0.5); T.mettre(T.rect(T.w / 2 - 0.3, 1.4, T.w / 2 + 0.3, T.h_ - 1.4, 0.12), "#3a422f", 1, haut=0.16, rond=0.12)
    bloc(o, "mun%d" % (v % 3), 4.4, 5.2, 7.6, faces, c, a=(av, {"D": 6}), g=co, d=co, h=(de, {"D": 3}))


@article("grenades", 8.8, 4.4, 7.0)
def grenades(o, faces, v=0):
    b = lambda T: bois(T, "#7d8058", "#585c40", g=91, sens="s", planches=2.2, contraste=0.5, use=0.6)
    def av(T):
        b(T)
        for x in (1.1, T.w - 1.1): T.mettre(T.rect(x - 0.45, 0, x + 0.45, T.h_), "#565a3f", 0.8, haut=0.10, rond=0.08); T.vis(x, 0.6, 0.14); T.vis(x, T.h_ - 0.6, 0.14)
        T.texte("GRENADES", T.w / 2, 1.45, 0.85, "#cfc79f", etire=0.86); T.texte("x 24", T.w / 2, 2.9, 0.75, "#cfc79f"); T.usure("#8c8560", 0.6, 0.2, 5)
    bloc(o, "grenades", 8.8, 4.4, 7.0, faces, b, a=(av, {"D": 6}), h=(b, {"D": 3}))


@article("ration", 6.6, 4.6, 7.0)
def ration(o, faces, v=0):
    c = avec(carton, BRUN_C, 92, 0.12)
    def av(T): c(T); T.mettre(np.abs(T.t - 0.2) - 0.35, "#b79a63", 0.8); T.texte("RATIONS", T.w / 2, 1.75, 0.95, "#2c261b", etire=0.9); T.texte("24 H", T.w / 2, 3.1, 0.85, "#2c261b"); T.mettre(T.rect(0.5, 3.8, 1.5, 4.2), "#2c261b", 0.7); T.ombre_bord(0.15, 0.3)
    def de(T): c(T); T.mettre(np.abs(T.t - T.h_ / 2) - 0.6, "#b79a63", 0.85); T.ombre_bord(0.10, 0.3)
    bloc(o, "ration", 6.6, 4.6, 7.0, faces, c, a=(av, {"D": 6}), h=(de, {"D": 2.5}))


@article("radio", 6.8, 5.0, 5.2)
def radio(o, faces, v=0):
    c = avec(tole, "#5d6650", 93, 0.7, "#83867c", 0.10)
    def av(T):
        c(T); contour(T, 0.2, 0.10, 0.6); T.mettre(T.rect(0.6, 0.6, 3.0, 1.9, 0.08), "#1a2b1d", 1, haut=-0.06, rond=0.05); T.texte("48,30", 1.8, 1.25, 0.62, "#8fd18a"); d = T.rect(0.6, 2.5, 3.0, T.h_ - 0.6, 0.1); T.mettre(d, "#2a2f25", 1); T.mettre(np.maximum(d + 0.12, np.abs((T.t * 2.6) % 1 - 0.5) - 0.24), "#0d0f0c", 1)
        for x, y, r_ in ((4.2, 1.3, 0.55), (5.8, 1.3, 0.55), (4.2, 2.9, 0.42), (5.8, 2.9, 0.42)): T.mettre(T.disque(x, y, r_), "#15171a", 1, haut=0.16, rond=0.2, brillant=0.4); T.mettre(T.trait(x, y, x + r_ * 0.3, y - r_ * 0.8, 0.10), "#d8d5c4", 0.95)
        T.mettre(T.disque(5.0, 4.1, 0.24), "#a5302a", 1, haut=0.05, rond=0.08)
    bloc(o, "radio", 6.8, 5.0, 5.2, faces, c, a=(av, {"D": 7}))


@article("casque", 6.6, 4.4, 7.0)
def casque(o, faces, v=0):
    def p(T): T.fond("#6f7955"); q = bruit3(T.P, 0.55, 94, 3); T.mettre(0.47 - q, "#4d553c", 0.8, doux=1.0); T.mettre(0.40 - bruit3(T.P, 0.7, 97, 2), "#7a7552", 0.7, doux=1.0); T.trame(0.03); T.grain(0.05, 4, 3)
    with o.piece("casque"):
        A_, B_, C_ = ovale(3.3, 4.2, -3.5, 1.5, 1.8, 6), ovale(3.3, 2.9, -3.5, 2.9, 3.2, 6), ovale(3.3, 0.2, -3.4, 3.3, 3.6, 6); o.gaine([A_, B_, C_], p, D=4); o.bouchon(A_[::-1], p, D=4)


@article("jerrican", 5.6, 7.0, 2.7)
def jerrican(o, faces, v=0, coul=OLIVE, nom="", apres=None):
    c = avec(tole, coul, 95, 0.7, "#8c8f86", 0.12, apres=apres); so = "#%02x%02x%02x" % tuple(int(q * 165) for q in hexa(coul))
    def av(T):
        c(T); d = T.rect(0.55, 0.7, T.w - 0.55, T.h_ - 0.55, 0.3); T.h += 0.12 * lisse(0.1, -0.1, d); T.mettre(np.abs(d) - 0.05, so, 0.5)
        for a in ((0.9, 1.1, T.w - 0.9, T.h_ - 0.9), (T.w - 0.9, 1.1, 0.9, T.h_ - 0.9)): T.mettre(T.trait(*a, 0.5), "#%02x%02x%02x" % tuple(int(min(1, q * 1.12) * 255) for q in hexa(coul)), 0.6, haut=0.16, rond=0.2)
        if apres: apres(T)
    with o.piece("jerrican" + nom):
        o.boite((0, 0, -2.7), (5.6, 6.1, 0), c, "".join(q for q in faces if q not in "ar"), D=3.5, a=(av, {"D": 5}), r=(av, {"D": 2})); o.boite((1.0, 6.1, -1.75), (4.6, 6.95, -0.95), lambda T: (c(T), vide_sous(T, 0.35)), "arh", D=4)


@article("treillis", 6.2, 3.8, 6.4)
def treillis(o, faces, v=0): linge_plie(o, faces, 6.2, 3.8, 6.4, ("#727a56", "#5c6446", "#807c58", "#727a56"), "treillis", camo="#454d38")


def linge_plie(o, faces, w, h, d, C, nom, camo=None, ep=1.0, carreaux=None):
    """Pile de vêtements pliés : tranches arrondies, dessus uni."""
    n = max(1, round(h / ep)); e = h / n
    def tr(T):
        T.fond("#1c1a17")
        for i in range(n):
            y0 = h - (i + 1) * e; r = ((i * 0.618) % 1 - 0.5) * 0.35; dd = T.rect(0.05 + max(0, r), y0 + 0.02, T.w - 0.05 + min(0, r), y0 + e - 0.02, e * 0.38); T.mettre(dd, C[i % len(C)], 1, haut=0.22, rond=e * 0.42); T.mettre(np.maximum(dd + 0.12, np.abs(T.t - y0 - e / 2) - 0.035), "#17150f", 0.55)
        if camo: T.mettre(0.47 - bruit3(T.P, 0.6, 96, 3), camo, 0.7, doux=1.0)
        T.trame(0.03); T.c *= (0.92 + 0.14 * bruit3(T.P, 0.7, 8, 2))[..., None]
    def de(T):
        T.fond(C[(n - 1) % len(C)]); T.h += 0.4 * bruit3(T.P, (0.25, 0.3, 0.5), 9, 3)
        if carreaux: carreaux(T)
        if camo: T.mettre(0.47 - bruit3(T.P, 0.6, 96, 3), camo, 0.7, doux=1.0)
        T.trame(0.03); T.ombre_bord(0.18, 0.4); T.mettre(np.abs(T.s - T.w * 0.5) - 0.05, "#17150f", 0.25)
    bloc(o, nom, w, h, d, faces, tr, a=(tr, {"D": 5}), h=(de, {"D": 3.2}), D=3.5)


def boudin(o, w, r, p, bout, nom, n=6, z=None):
    """Sac cylindrique couché, posé sur un méplat."""
    with o.piece(nom): o.cylindre((0, r * math.cos(math.pi / n), -(z or r)), (-1, 0, 0), [(r, 0), (r, -w)], n, p, haut=bout, bas=bout, D=4, avant=(0, 0, 1), dep=math.pi / n * (0 if n % 4 else 1), plein=False)


@article("sac_marin", 9.0, 4.6, 4.8)
def sac_marin(o, faces, v=0, coul="#737c58", so="#454d38", nom="sac_marin", bande=None):
    def p(T): tissu(T, coul, 98, 0.03, 0.14, 0.2); [T.mettre(np.abs(T.t - x) - 0.32, so, 0.9, haut=0.08, rond=0.1) for x in (T.h_ * 0.26, T.h_ * 0.74)]; T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.7, bande or coul, 0.9)
    def b(T): tissu(T, coul, 99, 0.03, 0.2, 0.1); a = np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); T.h += 0.16 * np.sin(a * 9); T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.45), so, 0.9)
    boudin(o, 9.0, 2.4, p, b, nom)


@article("musette", 4.8, 4.4, 3.4)
def musette(o, faces, v=0):
    c = avec(tissu, "#6b6a49", 100, 0.05, 0.10, 0.3)
    def av(T): c(T); d = T.rect(0.2, 0.0, T.w - 0.2, 2.5, 0.3); T.mettre(d, "#5b5b3d", 1, haut=0.14, rond=0.15); T.couture([(0.4, 2.3), (T.w - 0.4, 2.3)], "#a8a582"); [T.boucle(x, 2.6, 0.75, 0.75) for x in (1.4, T.w - 1.4)]
    bloc(o, "musette", 4.8, 4.4, 3.4, faces, c, a=(av, {"D": 5.5}))


# ------------------------------------------------------------------------------------------------ médicale
BLANC_C = "#d9dad4"


@article("medocs", 9.0, 5.2, 5.4)
def medocs(o, faces, v=0):
    C = ["#2f6f8f", "#3f8a5a", "#c7782c", "#7a4f8a", "#b83f3a", "#2f4f8a", "#4fa0a0"]
    def rang(T, g, haut=False):
        T.fond("#3a3d40"); r = np.random.default_rng(g); y = T.h_
        while y > 0.6:
            h = min(r.uniform(1.15, 1.75), y); x = 0.0
            while x < T.w - 0.5:
                w = min(r.uniform(1.2, 2.6), T.w - x); c = C[int(r.integers(7))]; d = T.rect(x + 0.03, y - h + 0.03, x + w - 0.03, y - 0.02, 0.03); T.mettre(d, BLANC_C, 1, haut=0.08, rond=0.05); T.mettre(np.maximum(d + 0.05, (T.s - x - w * 0.24) if r.random() < 0.5 else (T.t - y + h * 0.66) * -1), c, 0.95)
                if w > 1.5: T.mettre(T.rect(x + w * 0.36, y - h * 0.72, x + w - 0.2, y - h * 0.56), "#3f454b", 0.8); T.mettre(T.rect(x + w * 0.36, y - h * 0.44, x + w - 0.5, y - h * 0.36), "#8a9096", 0.7)
                x += w
            y -= h
    def de(T): rang(T, 8 + v); T.c *= 0.98
    bloc(o, "medocs%d" % (v % 2), 9.0, 5.2, 5.4, faces, None, a=(lambda T: rang(T, 3 + v % 2), {"D": 6.5}), h=(de, {"D": 3.5}), g=(lambda T: rang(T, 14), {"D": 3.5}), d=(lambda T: rang(T, 15), {"D": 3.5}))


def silhouettes(o, nom, w, h, forme, plans=((-0.6, 0), (-2.4, 1)), D=6.5):
    """Objets de verre ou de plastique découpés, sur deux rangs."""
    with o.piece(nom):
        for z, k in plans: o.plan([(0, h, z), (w, h, z), (w, 0, z), (0, 0, z)], (lambda T, k=k: (vide(T), forme(T, k))), D=D, double=True, ao=0.0)


def peindre_corps(T, d, c, cx, w, brille=0.16):
    """Colore une silhouette avec un arrondi vertical."""
    k = T.m(d, 0.2); x = np.clip((T.s - cx) / (w / 2), -1, 1); T.c = mel(T.c, np.clip(hexa(c)[None, None] * (0.50 + 0.58 * np.sqrt(1 - x * x))[..., None] + brille * np.exp(-((x + 0.35) / 0.16) ** 2)[..., None], 0, 1), k); T.a = np.maximum(T.a, k)


@article("flacons", 8.2, 4.4, 4.0)
def flacons(o, faces, v=0):
    def f(T, k):
        for i in range(5):
            cx, h, c = 0.9 + 1.6 * i + 0.25 * k, 3.2 + 0.8 * ((i * 3 + k) % 3) / 2, ("#7a4a22", "#d5d6cf", "#7a4a22", "#3f6f8a", "#7a4a22")[(i + 2 * k) % 5]; b = T.h_; peindre_corps(T, T.rect(cx - 0.62, b - h + 1.0, cx + 0.62, b, 0.18), c, cx, 1.3); peindre_corps(T, T.rect(cx - 0.30, b - h + 0.5, cx + 0.30, b - h + 1.2), c, cx, 0.7); peindre_corps(T, T.rect(cx - 0.42, b - h, cx + 0.42, b - h + 0.62, 0.08), "#e6e6e0", cx, 0.9, 0.05)
            T.mettre(T.rect(cx - 0.60, b - h * 0.52, cx + 0.60, b - 0.45), "#e4e2d8", 0.95); T.mettre(T.rect(cx - 0.60, b - h * 0.52, cx + 0.60, b - h * 0.52 + 0.3), ("#b83f3a", "#2f6f8f", "#3f8a5a")[i % 3], 0.95)
    silhouettes(o, "flacons", 8.2, 4.4, f)


@article("bac", 6.8, 3.8, 7.4)
def bac(o, faces, v=0):
    c = avec(plastique, ("#c9ced0", "#4f7f9a")[v % 2], 101, 0.25)
    def av(T): c(T); T.mettre(T.t - 0.35, "#e8ebec", 0.5, haut=0.08, rond=0.1); etiquette(T, 1.6, 1.1, T.w - 1.6, 2.9, "#2f6f8f", 5 + v)
    def co(T):
        T.fond("#e2e1d9"); r = np.random.default_rng(6 + v)
        for k in range(16): a, cx, cy = r.uniform(-1, 1), r.uniform(0, T.w), r.uniform(0, T.h_); x, y = (T.s - cx) * math.cos(a) + (T.t - cy) * math.sin(a), -(T.s - cx) * math.sin(a) + (T.t - cy) * math.cos(a); d = np.maximum(np.abs(x) - 1.1, np.abs(y) - 0.8); T.c *= (1 - 0.35 * np.exp(-np.maximum(d, 0) / 0.2) * (d > 0))[..., None]; T.mettre(d, ("#e6e6df", "#d3e0e4", "#dfe3dc")[k % 3], 1, haut=0.08, rond=0.08); T.mettre(np.maximum(np.abs(x) - 0.75, np.abs(y) - 0.14), "#4f8aa5", 0.7)
        T.mettre(T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.3) * -1, ("#c9ced0", "#4f7f9a")[v % 2], 1)
    bloc(o, "bac%d" % (v % 2), 6.8, 3.8, 7.4, faces, c, a=(av, {"D": 5.5}), h=(co, {"D": 4}))


@article("compresses", 5.4, 4.2, 6.0)
def compresses(o, faces, v=0):
    def p(T):
        T.fond("#c4c6c1"); n = 6
        for i in range(n): y = i * T.h_ / n; T.mettre(T.rect(0.04, y + 0.03, T.w - 0.04, y + T.h_ / n - 0.03, 0.08), "#dedfd9", 1, haut=0.08, rond=0.1); T.mettre(T.rect(0.5, y + 0.22, 2.1, y + 0.46), "#3f7f9f", 0.85); T.mettre(T.rect(2.5, y + 0.26, T.w - 0.6, y + 0.38), "#7f868b", 0.7)
    def de(T): T.fond("#dedfd9"); contour(T, 0.3, 0.08, 0.25); T.mettre(T.rect(0.8, 0.9, T.w - 0.8, 2.3), "#3f7f9f", 0.9); lignes(T, 0.9, 2.9, T.w - 0.9, T.h_ - 0.9, 0.5, "#7f868b", 0.7, 3)
    bloc(o, "compresses", 5.4, 4.2, 6.0, faces, p, a=(p, {"D": 6}), h=(de, {"D": 3.5}))


@article("trousse", 8.0, 6.2, 3.2)
def trousse(o, faces, v=0):
    c = avec(plastique, "#23774c", 102, 0.3, 0.3)
    def av(T): c(T); rainure(T, T.t - T.h_ * 0.42, 0.12, 0.6); [T.mettre(T.rect(x - 0.6, T.h_ * 0.42 - 0.5, x + 0.6, T.h_ * 0.42 + 0.6, 0.12), "#d5d7d3", 1, haut=0.12, rond=0.12) for x in (1.6, T.w - 1.6)]; croix_blanche(T, T.w / 2, T.h_ * 0.53, 1.35, "#23774c")
    with o.piece("trousse"): o.boite((0, 0, -3.2), (8.0, 5.4, 0), c, "".join(q for q in faces if q not in "ar"), D=3.5, a=(av, {"D": 6}), r=(av, {"D": 2})); o.boite((2.7, 5.4, -2.0), (5.3, 6.2, -1.2), avec(plastique, "#1d2a24", 103, 0.3), "ahgd", D=4)


@article("gants", 4.6, 4.6, 4.6)
def gants(o, faces, v=0):
    def p(T):
        for i in range(3):
            y = i * T.h_ / 3; T.mettre(T.rect(0, y + 0.02, T.w, y + T.h_ / 3 - 0.02), ("#3d7fae", "#e0e1dc", "#3d7fae")[i], 1, haut=0.06, rond=0.06); T.mettre(T.rect(0, y + T.h_ / 3 - 0.10, T.w, y + T.h_ / 3), "#22303a", 0.7); T.mettre(T.rect(0.5, y + 0.35, T.w * 0.55, y + 0.75), ("#e8eaea", "#3d7fae", "#e8eaea")[i], 0.95); T.mettre(T.disque(T.w - 1.0, y + T.h_ / 6, 0.42), ("#a9cbe0", "#7fb0cf", "#a9cbe0")[i], 0.9)
    def de(T): T.fond("#3d7fae"); T.mettre(T.disque(T.w / 2, T.h_ / 2, 1.3) if T.w < T.h_ else T.disque(T.w / 2, T.h_ / 2, 1.3), "#16222b", 1); T.mettre(T.poly([(T.w * 0.34, T.h_ * 0.55), (T.w * 0.42, T.h_ * 0.30), (T.w * 0.60, T.h_ * 0.34), (T.w * 0.66, T.h_ * 0.58)]), "#a9cbe0", 1, haut=0.2, rond=0.3)
    bloc(o, "gants", 4.6, 4.6, 4.6, faces, p, a=(p, {"D": 6}), h=(de, {"D": 4}))


@article("draps", 6.6, 4.0, 6.6)
def draps(o, faces, v=0): linge_plie(o, faces, 6.6, 4.0, 6.6, ("#d8d9d2", "#8fb0bd", "#d8d9d2", "#cfd2cb"), "draps")


@article("perfusions", 7.0, 4.8, 6.4)
def perfusions(o, faces, v=0):
    c = avec(carton, "#cfcfc7", 104, 0.10)
    def av(T): c(T); T.mettre(T.rect(0, 1.0, T.w, 2.1), "#2f6f8f", 0.95); T.texte("PERFUSION", T.w / 2, 1.55, 0.62, "#eef0ec", etire=0.9); g = np.minimum(T.disque(1.7, 3.5, 0.62), T.poly([(1.7, 2.3), (2.24, 3.25), (1.16, 3.25)])); T.mettre(g, "#2f6f8f", 1); lignes(T, 3.0, 2.7, T.w - 0.6, 4.3, 0.46, "#5b6268", 0.8, 6)
    bloc(o, "perfusions", 7.0, 4.8, 6.4, faces, c, a=(av, {"D": 6}))


# ------------------------------------------------------------------------------------------------ garage, atelier
@article("pneu", 7.0, 7.0, 2.8)
def pneu(o, faces, v=0):
    r = 3.45
    def bande(T): T.fond("#222325"); T.grain(0.08, 4, 5); T.mettre(np.abs((T.t if T.h_ < T.w else T.s) * 1.6 % 1 - 0.5) - 0.12, "#0c0c0d", 0.8, haut=-0.1); T.mettre(np.abs(((T.s if T.h_ < T.w else T.t) + 0.4 * np.abs(T.t - T.h_ / 2)) * 1.1 % 1 - 0.5) - 0.10, "#0c0c0d", 0.7, haut=-0.08)
    def face(T):
        c = T.w / 2; d = np.hypot(T.s - c, T.t - c); T.fond("#26272a"); T.grain(0.05, 4, 6); T.mettre(np.abs(d - 2.75) - 0.06, "#3a3c40", 0.9, haut=0.05, rond=0.05); T.mettre(d - 2.05, "#8d9195", 1, haut=0.10, rond=0.2, brillant=0.4); T.mettre(np.abs(d - 1.95) - 0.10, "#5a5d61", 0.9); a = np.arctan2(T.t - c, T.s - c); T.mettre(np.maximum(d - 1.6, np.cos(a * 5) * -1 + 0.25), "#2a2c2f", 0.95, haut=-0.12, rond=0.12); T.mettre(d - 0.62, "#a2a6a9", 1, haut=0.08, rond=0.1)
        for k in range(5): T.mettre(T.disque(c + 0.95 * math.cos(k * 1.2566), c + 0.95 * math.sin(k * 1.2566), 0.13), "#1b1c1e", 1)
        T.c *= (1 - 0.25 * np.exp(-np.maximum(d - 2.05, 0) / 0.3) * (d > 2.05))[..., None]
    tout = "b" in faces
    with o.piece("pneu%d" % tout): o.cylindre((3.5, r * math.cos(math.pi / 10), -0.1), (0, 0, 1), [(r, 0), (r, -2.6)], 10, bande, haut=face, bas=(lambda T: (face(T), setattr(T, "c", T.c * 0.8))), D=5, plein=False, garder=lambda k: tout or k not in (3, 4, 5, 6, 7))


@article("huile", 7.8, 5.0, 3.4)
def huile(o, faces, v=0):
    def f(T, k):
        for i in range(3):
            c, cx, b = (("#c9a227", "#1f2225", "#b8322b"), ("#2f5a8f", "#c9a227", "#1f2225"))[k][i], 1.35 + 2.55 * i, T.h_; d = T.poly([(cx - 1.1, b), (cx - 1.1, b - 3.3), (cx - 0.7, b - 4.0), (cx + 0.2, b - 4.2), (cx + 1.1, b - 3.6), (cx + 1.1, b)]); peindre_corps(T, d, c, cx, 2.6, 0.10); peindre_corps(T, T.rect(cx - 0.75, b - 4.8, cx - 0.05, b - 4.0, 0.06), "#1b1c1e", cx - 0.4, 0.8, 0.05)
            h = T.rect(cx + 0.25, b - 3.6, cx + 0.85, b - 2.6, 0.2); T.a = np.minimum(T.a, 1 - T.m(h, 0.1)); T.mettre(T.rect(cx - 0.9, b - 2.4, cx + 0.9, b - 0.5, 0.06), "#e2ddcd", 0.95); T.mettre(T.rect(cx - 0.9, b - 2.4, cx + 0.9, b - 1.8), ("#b8322b", "#c9a227", "#1f2225")[(i + k) % 3], 0.95); T.mettre(T.disque(cx, b - 1.15, 0.36), ("#1f2225", "#b8322b", "#2f5a8f")[(i + k) % 3], 0.9)
    silhouettes(o, "huile", 7.8, 5.0, f, D=6)


@article("outils", 8.4, 5.6, 4.4)
def outils(o, faces, v=0):
    C = ("#a83129", "#2f5583")[v % 2]; c = avec(tole, C, 105, 0.8, "#93959a", 0.12, 0.2)
    def av(T): c(T); rainure(T, T.t - 1.5, 0.12, 0.7); rainure(T, T.t - 3.0, 0.10, 0.5); [T.mettre(T.rect(x - 0.45, 1.0, x + 0.45, 2.1, 0.08), "#b9bcbf", 1, haut=0.12, rond=0.1) for x in (2.0, T.w - 2.0)]; T.mettre(T.rect(T.w / 2 - 1.2, 3.35, T.w / 2 + 1.2, 4.05, 0.08), "#d8d5cb", 0.9)
    with o.piece("outils%d" % (v % 2)): o.boite((0, 0, -4.4), (8.4, 4.5, 0), c, "".join(q for q in faces if q not in "ar"), D=3.5, a=(av, {"D": 5}), r=(av, {"D": 2})); o.boite((1.9, 4.5, -2.5), (6.5, 5.6, -1.9), avec(plastique, "#25272a", 3, 0.3, apres=vide_sous), "ar", D=5, h=(avec(plastique, "#25272a", 3, 0.3), {"D": 4}))


def vide_sous(T, e=0.45):
    """Poignée en arceau : le dessous est à jour."""
    if T.w > 2: T.a = np.minimum(T.a, 1 - T.m(T.rect(e, e, T.w - e, T.h_ + 1), 0.1))


@article("bacs", 9.4, 5.4, 5.6)
def bacs(o, faces, v=0):
    C = (("#2f5f9a", "#c9a227", "#b23a30"), ("#5a5f64", "#c9a227", "#5a5f64"))[v % 2]
    def f(T):
        T.fond("#17181a"); w, h = T.w / 3, T.h_ / 2
        for j in range(2):
            for i in range(3):
                x, y = i * w, j * h; c = C[(i + j) % 3]; T.mettre(T.rect(x + 0.1, y + 0.1, x + w - 0.1, y + 1.15), "#0e0f10", 1); r = np.random.default_rng(i + 3 * j)
                for k in range(14): cx, cy, q = x + r.uniform(0.4, w - 0.4), y + r.uniform(0.65, 1.1), r.uniform(0.10, 0.2); T.mettre(T.disque(cx, cy, q), ("#a9adb0", "#b59a55", "#7d8185")[k % 3], 1, haut=0.05, rond=0.08)
                T.mettre(T.poly([(x + 0.08, y + 1.0), (x + w - 0.08, y + 1.0), (x + w - 0.08, y + h - 0.05), (x + 0.08, y + h - 0.05)]), c, 1, haut=0.18, rond=0.12); T.mettre(T.rect(x + 0.8, y + 1.45, x + w - 0.8, y + 2.05, 0.04), "#e4dfcf", 0.95)
    def de(T):
        T.fond("#141516"); r = np.random.default_rng(9); w = T.w / 3
        for i in range(3): T.mettre(T.rect(i * w + 0.05, 0.05, (i + 1) * w - 0.05, T.h_ - 0.05), C[i % 3], 1); T.mettre(T.rect(i * w + 0.35, 0.4, (i + 1) * w - 0.35, T.h_ - 0.35), "#1a1b1d", 1); [T.mettre(T.disque(i * w + r.uniform(0.5, w - 0.5), r.uniform(0.6, T.h_ - 0.6), r.uniform(0.10, 0.22)), ("#a9adb0", "#b59a55", "#7d8185")[k % 3], 1, haut=0.05, rond=0.08) for k in range(34)]
    bloc(o, "bacs%d" % (v % 2), 9.4, 5.4, 5.6, faces, avec(plastique, C[0], 106, 0.25), a=(f, {"D": 6}), h=(de, {"D": 4}))


@article("batterie", 5.0, 4.6, 4.2)
def batterie(o, faces, v=0):
    c = avec(plastique, "#1d1f22", 107, 0.2, 0.4)
    def av(T): c(T); etiquette(T, 0.5, 1.4, T.w - 0.5, 3.7, "#b8322b", 8, "#d9d6cb", False); T.texte("12 V", T.w / 2, 2.95, 0.95, "#23262a")
    def de(T): c(T); [T.mettre(T.disque(x, T.h_ * 0.35, 0.5), k, 1, haut=0.25, rond=0.2, brillant=0.4) for x, k in ((1.1, "#b03a30"), (T.w - 1.1, "#7d8185"))]; [T.mettre(T.disque(1.2 + 0.9 * i, T.h_ * 0.75, 0.24), "#0c0d0e", 0.9) for i in range(4)]
    bloc(o, "batterie", 5.0, 4.6, 4.2, faces, c, a=(av, {"D": 6}), h=(de, {"D": 4.5}))


@article("jerrican_rouge", 5.6, 7.0, 2.7)
def jerrican_rouge(o, faces, v=0): jerrican(o, faces, v, "#a5322a", "_r")


def rang_pots(o, faces, nom, n, w, h, d, corps, bandeaux, dessus, etages=1, coul="#c3c7c9"):
    """Rangée de boîtes rondes, peintes sur un bloc."""
    def av(T):
        T.fond("#0f0f10")
        for j in range(etages):
            for i in range(n): cannette(T, i * T.w / n, T.w / n, j * T.h_ / etages, T.h_ / etages, corps[(i + j) % len(corps)], bandeaux[(i + 2 * j) % len(bandeaux)], coul)
    def co(T):
        m = max(1, round(T.w / (w / n))); T.fond("#0f0f10")
        for j in range(etages):
            for i in range(m): cannette(T, i * T.w / m, T.w / m, j * T.h_ / etages, T.h_ / etages, corps[(i + j + 1) % len(corps)], bandeaux[(i + j) % len(bandeaux)], coul)
    def de(T):
        T.fond("#6b5538"); T.grain(0.06, 4, 3); m = max(1, round(T.h_ / (w / n))); u, q = T.w / n, T.h_ / m                        # barquette de carton entre les couvercles
        for j in range(m):
            for i in range(n): e = np.hypot((T.s - (i + 0.5) * u) / u, (T.t - (j + 0.5) * q) / q) * u; T.mettre(e - u * 0.47, dessus, 1, haut=0.05, rond=0.08); T.mettre(np.abs(e - u * 0.38) - 0.06, "#6f7376", 0.8, haut=-0.04); T.b += 0.2 * T.m(e - u * 0.47)
    bloc(o, nom, w, h, d, faces, co, a=(av, {"D": 6.5}), h=(de, {"D": 4}), g=(co, {"D": 4}), d=(co, {"D": 4}))


@article("pots", 7.8, 3.4, 5.2)
def pots(o, faces, v=0): rang_pots(o, faces, "pots", 3, 7.8, 3.4, 5.2, ("#a9adb0", "#b4b8ba"), ("#b8322b", "#d9d5c8", "#2f5a8f"), "#b2b6b8")


@article("cable", 6.0, 2.4, 6.0)
def cable_(o, faces, v=0):
    C, nom = (("#c8641f", "cableo"), ("#1f2124", "cablen"), ("#d8d5c8", "corde"))[v % 3]
    def co(T): T.fond("#0d0d0e"); n = 3; [T.mettre(np.abs(T.t - (i + 0.5) * T.h_ / n) - T.h_ / n * 0.47, C, 1, haut=0.2, rond=0.2) for i in range(n)]; T.grain(0.05, 4, 3)
    def de(T): d = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); T.fond("#0d0d0e"); [T.mettre(np.abs(d - 1.50 - 0.62 * i) - 0.29, C, 1, haut=0.2, rond=0.25) for i in range(3)]; T.a = np.minimum(T.a, 1 - T.m(d - 1.15, 0.1)); T.mettre(np.maximum(np.abs(T.s - T.w / 2) - 0.35, 1.2 - d), "#e0ddd0" if v % 3 != 2 else "#b8322b", 0.9)
    with o.piece(nom): o.cylindre((3.0, 0, -3.0), (0, 1, 0), [(2.95, 2.0), (2.95, 0)], 8, co, haut=de, D=4, plein=False)


@article("bobine", 6.0, 6.0, 4.4)
def bobine(o, faces, v=0):
    C = ("#b5622b", "#2b2d30", "#3f6f9a")[v % 3]
    def fl(T): d = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); bois(T, "#a98a5e", "#7a5f3e", g=108, planches=1.6, contraste=0.4, use=0.3); T.mettre(np.abs(d - 2.55) - 0.10, "#5b452b", 0.5); T.mettre(d - 0.75, "#17130d", 1, haut=-0.1, rond=0.1); [T.vis(T.w / 2 + 1.6 * math.cos(a), T.h_ / 2 + 1.6 * math.sin(a), 0.16) for a in (0.4, 2.5, 4.6)]
    def fi(T): T.fond("#141414"); n = 9; [T.mettre(np.abs(T.t - (i + 0.5) * T.h_ / n) - T.h_ / n * 0.46, C, 1, haut=0.14, rond=0.15) for i in range(n)]
    with o.piece("bobine%d%d" % (v % 3, "b" in faces)):
        k = dict(plein=False, garder=lambda q: False); o.cylindre((3.0, 2.95, -0.4), (0, 0, 1), [(2.95, 0.2), (2.95, 0)], 8, fl, haut=fl, bas=fl, D=4, **k); o.cylindre((3.0, 2.95, -4.0), (0, 0, 1), [(2.95, 0.2), (2.95, 0)], 8, fl, haut=fl, bas=fl, D=3, **k)
        o.cylindre((3.0, 2.95, -0.5), (0, 0, 1), [(2.2, 0), (2.2, -3.4)], 8, fi, D=4, garder=lambda q: "b" in faces or q not in (3, 4, 5))


@article("moteur", 8.4, 5.8, 5.4)
def moteur(o, faces, v=0):
    C = "#3f6a5e"
    def ail(T): tole(T, C, 110, 0.5, "#8d9092"); T.mettre(np.abs((T.t * 2.2) % 1 - 0.5) - 0.18, "#1c2f2a", 0.85, haut=-0.12); T.ombre_bord(0.1, 0.4, "gd")
    def bout(T): tole(T, C, 111, 0.4, "#8d9092"); d = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); T.mettre(np.abs(d - 1.8) - 0.08, "#1c2f2a", 0.7); T.mettre(d - 0.85, "#2a2c2e", 1, haut=0.1, rond=0.15); T.mettre(d - 0.45, "#b4b8ba", 1, haut=0.15, rond=0.2)
    with o.piece("moteur"):
        o.cylindre((1.0, 3.0, -2.7), (-1, 0, 0), [(2.55, 0), (2.55, -5.6)], 8, ail, haut=bout, bas=bout, D=4, avant=(0, 0, 1), plein=False); o.boite((6.6, 2.65, -3.05), (8.4, 3.35, -2.35), avec(acier, "#b4b8ba", 4, "t"), "ahr", D=5); o.boite((1.4, 0, -4.8), (6.2, 0.7, -0.6), avec(tole, "#2f4f46", 112, 0.5), "agdh", D=3.5); o.boite((2.6, 5.2, -3.6), (5.0, 5.8, -1.8), avec(tole, "#2a2c2e", 113, 0.3), "agdhr", D=4)


@article("engrenages", 7.4, 5.8, 3.0)
def engrenages(o, faces, v=0):
    def g(T, r, n, c):
        vide(T); x, y = T.s - T.w / 2, T.t - T.h_ / 2; d = np.hypot(x, y); a = np.arctan2(y, x); b = r - 0.36 + 0.34 * np.clip(np.sin(a * n) * 3.0, -1, 1); k = T.m(d - b, 0.15); acier(T, c, 114, "s", 0.4); T.mettre(np.abs(d - r * 0.72) - 0.08, "#3f4245", 0.8, haut=-0.08); [T.mettre(T.disque(T.w / 2 + r * 0.46 * math.cos(q), T.h_ / 2 + r * 0.46 * math.sin(q), r * 0.13), "#141516", 1) for q in np.arange(5) * 1.2566]; T.mettre(d - r * 0.2, "#141516", 1); T.a = k; T.mettre(np.maximum(d - b, b - 0.16 - d), "#4a4d50", 0.8)
    with o.piece("engrenages"):
        for x, z, r, n, a, c in ((2.8, -0.6, 2.75, 11, -14, "#8f9396"), (5.2, -1.9, 2.1, 9, -9, "#a58d58")):
            for q in (0.0, -0.55): 
                with o.place(x, 0, z + q, rx=a): o.plan([(-r, 2 * r, 0), (r, 2 * r, 0), (r, 0, 0), (-r, 0, 0)], (lambda T, r=r, n=n, c=c: g(T, r, n, c)), D=6, double=True, ao=0.0, cle=("eng", n))


@article("perceuse", 7.8, 6.2, 2.8)
def perceuse(o, faces, v=0):
    c = avec(plastique, "#c9a227", 115, 0.25, 0.3)
    def av(T): c(T); rainure(T, T.t - T.h_ * 0.5, 0.12, 0.7); T.mettre(T.rect(0.6, 0.6, T.w - 0.6, T.h_ * 0.5 - 0.5, 0.3), "#1f2124", 1, haut=0.08, rond=0.12); T.mettre(T.rect(0.6, T.h_ * 0.5 + 0.6, T.w - 0.6, T.h_ - 0.5, 0.3), "#b8931f", 1, haut=0.08, rond=0.12); T.texte("18 V", T.w / 2, 1.45, 0.8, "#c9a227"); [T.mettre(T.rect(x - 0.5, T.h_ * 0.5 - 0.4, x + 0.5, T.h_ * 0.5 + 0.5, 0.1), "#1f2124", 1, haut=0.12, rond=0.1) for x in (1.7, T.w - 1.7)]
    with o.piece("perceuse"): o.boite((0, 0, -2.8), (7.8, 5.4, 0), c, "".join(q for q in faces if q not in "ar"), D=3.5, a=(av, {"D": 5.5}), r=(av, {"D": 2})); o.boite((2.6, 5.4, -1.8), (5.2, 6.2, -1.0), lambda T: (plastique(T, "#1f2124", 3, 0.3), vide_sous(T, 0.4)), "ar", D=5, h=(avec(plastique, "#1f2124", 3), {"D": 4}))


@article("barres", 9.6, 2.8, 10.0)
def barres(o, faces, v=0):
    def f(T):
        T.fond("#101112"); n = 7
        for j in range(2):
            for i in range(n):
                cx, cy = (i + 0.5) * T.w / n, (j + 0.5) * T.h_ / 2
                if (i + j) % 3: T.mettre(T.disque(cx, cy, 0.64), "#8d9194", 1, haut=0.05, rond=0.1); T.mettre(T.disque(cx, cy, 0.44), "#1a1b1c", 1, haut=-0.1)
                else: T.mettre(T.rect(cx - 0.6, cy - 0.6, cx + 0.6, cy + 0.6), "#8a4a2c", 1, haut=0.05, rond=0.08); T.mettre(T.rect(cx - 0.4, cy - 0.4, cx + 0.4, cy + 0.4), "#1a1b1c", 1, haut=-0.1)
    def de(T): n = 7; T.fond("#101112"); [T.mettre(np.abs(T.s - (i + 0.5) * T.w / n) - 0.64, "#8d9194" if i % 3 else "#8a4a2c", 1, haut=0.3, rond=0.5) for i in range(n)]; T.grain(0.06, 3, 4)
    bloc(o, "barres", 9.6, 2.8, 10.0, faces, avec(acier, "#8d9194", 116, "s", 0.3), a=(f, {"D": 6}), h=(de, {"D": 3}))


# ------------------------------------------------------------------------------------------------ conserves
@article("conserves_r", 9.0, 5.4, 4.6)
def conserves_r(o, faces, v=0): rang_pots(o, faces, "conserves_r", 4, 9.0, 5.4, 4.6, ("#a8322a", "#a8322a", "#b5402f"), ("#e0c04a", "#e0dccb"), "#b9bcbe", 2)


@article("conserves_v", 9.0, 5.4, 4.6)
def conserves_v(o, faces, v=0): rang_pots(o, faces, "conserves_v", 4, 9.0, 5.4, 4.6, ("#3f6f3f", "#c49a2c", "#345f7f"), ("#e0dccb", "#a8322a"), "#b9bcbe", 2)


@article("boite_seule", 2.2, 2.6, 2.2)
def boite_seule(o, faces, v=0):
    """Une boîte de conserve toute seule (elle a roulé)."""
    C = (("#a8322a", "#e0c04a"), ("#3f6f3f", "#e0dccb"), ("#c49a2c", "#a8322a"))[v % 3]
    def p(T): T.fond(C[0]); T.mettre(np.abs(T.t - T.h_ * 0.56) - 0.4, C[1], 1); T.mettre(np.minimum(T.t, T.h_ - T.t) - 0.2, "#b9bcbe", 1); T.b += 0.25
    def b(T): acier(T, "#b9bcbe", 117, "s", 0.4); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, T.w * 0.38)) - 0.06, "#6f7376", 0.8)
    with o.piece("seule%d" % (v % 3)): o.cylindre((1.1, 0, -1.1), (0, 1, 0), [(1.1, 2.6), (1.1, 0)], 6, p, haut=b, bas=b, D=5, plein=False)


@article("bocaux", 8.6, 5.0, 4.2)
def bocaux(o, faces, v=0):
    def f(T, k):
        for i in range(4):
            c, cx, b = ("#c9822c", "#6f7f36", "#7a2638", "#b8a066", "#b5442c")[(i + 2 * k) % 5], 1.15 + 2.1 * i, T.h_; peindre_corps(T, T.rect(cx - 0.95, b - 4.1, cx + 0.95, b, 0.35), "#b9c3bd", cx, 2.0, 0.25); d = T.rect(cx - 0.82, b - 3.5, cx + 0.82, b - 0.15, 0.3); peindre_corps(T, d, c, cx, 1.8, 0.18); r = np.random.default_rng(i + 7 * k)
            for q in range(9): T.mettre(np.maximum(T.disque(cx + r.uniform(-0.55, 0.55), b - r.uniform(0.4, 3.2), r.uniform(0.18, 0.34)), d), "#%02x%02x%02x" % tuple(int(min(1, x * r.uniform(0.75, 1.3)) * 255) for x in hexa(c)), 0.7)
            peindre_corps(T, T.rect(cx - 0.85, b - 4.9, cx + 0.85, b - 4.05, 0.10), ("#c9ccce", "#b5402f", "#c9ccce", "#c49a2c")[(i + k) % 4], cx, 1.8, 0.2); T.mettre(T.rect(cx - 0.55, b - 2.4, cx + 0.55, b - 1.3, 0.05), "#e6e0cd", 0.95); T.mettre(T.rect(cx - 0.38, b - 2.0, cx + 0.38, b - 1.8), "#5b4a33", 0.8)
    silhouettes(o, "bocaux", 8.6, 5.0, f)


@article("farine", 5.8, 6.2, 4.6)
def farine(o, faces, v=0):
    nom, c = (("FARINE", "#d3c7a8"), ("RIZ", "#c9b186"), ("SUCRE", "#d3c7a8"))[v % 3]; t = avec(tissu, c, 118, 0.03, 0.16, 0.2)
    def av(T): t(T); T.texte(nom, T.w / 2, T.h_ * 0.22, 1.0, "#5a3a24", etire=0.86); T.texte("5 KG", T.w / 2, T.h_ * 0.82, 0.62, "#5a3a24"); T.mettre(np.abs(T.disque(T.w / 2, T.h_ * 0.58, 0.62)) - 0.07, "#8a3a2c", 0.9); T.mettre(T.trait(T.w / 2, T.h_ * 0.58 + 0.45, T.w / 2, T.h_ * 0.58 - 0.45, 0.14), "#8a3a2c", 0.9)
    with o.piece("farine%d" % (v % 3)): o.coussin((0, 0, -4.6), (5.8, 5.4, 0), t, 1.0, "agdr", D=5, a=av, sa=t); o.boite((1.6, 5.3, -2.7), (4.2, 6.0, -1.9), t, "agd", D=4)


@article("pates", 6.8, 5.6, 4.6)
def pates(o, faces, v=0):
    C = ("#2b4a7a", "#c9992c", "#a8322a", "#2b4a7a", "#4f7a4a")
    def f(T):
        w = T.w / 3
        for i in range(3):
            d = T.rect(i * w + 0.03, 0.15 * (i % 2), (i + 1) * w - 0.03, T.h_, 0.04); T.mettre(d, C[i], 1, haut=0.1, rond=0.08); T.mettre(T.rect(i * w + 0.25, 0.55, (i + 1) * w - 0.25, 1.5, 0.05), "#ece7d8", 0.95); T.texte("PÂTES", (i + 0.5) * w, 1.02, 0.42, C[i], etire=0.85); e = T.rect(i * w + 0.35, 2.1, (i + 1) * w - 0.35, 4.6, 0.7); T.mettre(e, "#d9b45f", 1, haut=-0.05); T.mettre(np.maximum(e + 0.08, np.abs((T.s * 2.6 + 0.4 * np.sin(T.t * 1.3 + i)) % 1 - 0.5) - 0.16), "#9a7230", 0.8)
    def de(T): w = T.w / 3; [T.mettre(T.rect(i * w + 0.03, 0.03, (i + 1) * w - 0.03, T.h_ - 0.03), C[i], 1, haut=0.08, rond=0.06) for i in range(3)]
    bloc(o, "pates", 6.8, 5.6, 4.6, faces, avec(plastique, C[0], 119, 0.1), a=(f, {"D": 6}), h=(de, {"D": 3}), d=(avec(plastique, C[2], 120, 0.1), {"D": 3}))


@article("bouteilles", 8.8, 5.8, 6.6)
def bouteilles(o, faces, v=0):
    c = avec(plastique, "#9a3029", 121, 0.25, 0.4)
    def caisse(T):
        vide(T); d = T.rect(0, 2.4, T.w, T.h_, 0.15); k = T.m(d); T.a = np.maximum(T.a, k); T.c = mel(T.c, hexa("#9a3029"), k)
        for i in range(4): T.mettre(T.rect(0.5 + i * T.w / 4, 3.0, (i + 1) * T.w / 4 - 0.5 + 0.0, 3.9, 0.1), "#1a0f0e", 1, haut=-0.1, rond=0.06)
        T.mettre(T.rect(1.4, 4.4, T.w - 1.4, 5.3, 0.06), "#e2ddcd", 0.95); T.mettre(T.rect(1.7, 4.7, T.w - 1.7, 5.0), "#2b4a7a", 0.9); n = max(2, round(T.w / 2.1))
        for i in range(n):
            cx = (i + 0.5) * T.w / n; e = np.minimum(T.rect(cx - 0.34, 0.5, cx + 0.34, 1.8), np.maximum(T.rect(cx - 0.75, 1.5, cx + 0.75, 2.6, 0.3), T.t - 2.4)); q = T.m(e, 0.15); x = np.clip((T.s - cx) / 0.8, -1, 1); T.c = mel(T.c, np.clip(hexa("#4a5b34")[None, None] * (0.55 + 0.6 * np.sqrt(1 - x * x))[..., None], 0, 1), q); T.a = np.maximum(T.a, q); T.mettre(T.rect(cx - 0.36, 0.15, cx + 0.36, 0.65, 0.05), "#c9992c", 1); T.a = np.maximum(T.a, T.m(T.rect(cx - 0.36, 0.15, cx + 0.36, 0.65, 0.05), 0.15))
    with o.piece("bouteilles"):
        o.plan([(0, 5.8, 0), (8.8, 5.8, 0), (8.8, 0, 0), (0, 0, 0)], caisse, D=6); o.plan([(8.8, 5.8, -6.6), (0, 5.8, -6.6), (0, 0, -6.6), (8.8, 0, -6.6)], caisse, D=2.5)
        for x, a in ((0, -1), (8.8, 1)):
            if ("g" if a < 0 else "d") in faces: o.plan([(x, 5.8, -6.6 if a < 0 else 0), (x, 5.8, 0 if a < 0 else -6.6), (x, 0, 0 if a < 0 else -6.6), (x, 0, -6.6 if a < 0 else 0)], caisse, D=4)
        o.plan([(0, 3.0, -6.6), (8.8, 3.0, -6.6), (8.8, 3.0, 0), (0, 3.0, 0)], lambda T: (T.fond("#1c1310"), [T.mettre(T.disque((i + 0.5) * T.w / 4, (j + 0.5) * T.h_ / 3, 0.85), "#4a5b34", 1, haut=0.3, rond=0.5) for i in range(4) for j in range(3)]), D=3)


@article("sardines", 4.8, 3.0, 4.2)
def sardines(o, faces, v=0):
    def f(T): T.fond("#101011"); n = 4; [(T.mettre(T.rect(0.04, i * T.h_ / n + 0.03, T.w - 0.04, (i + 1) * T.h_ / n - 0.03, 0.12), ("#c49a2c", "#345f7f", "#c49a2c", "#a8322a")[i], 1, haut=0.12, rond=0.12, brillant=0.3), T.mettre(T.rect(T.w * 0.25, i * T.h_ / n + 0.22, T.w * 0.75, (i + 1) * T.h_ / n - 0.22), "#e2ddcd", 0.85)) for i in range(n)]
    def de(T): acier(T, "#b9bcbe", 122, "s", 0.4); T.mettre(np.abs(T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35, 0.5)) - 0.08, "#6f7376", 0.7); T.mettre(T.rect(1.0, 1.0, T.w - 1.0, T.h_ - 1.0, 0.3), "#c49a2c", 1); T.mettre(T.poly([(1.5, T.h_ / 2), (2.4, T.h_ / 2 - 0.5), (3.2, T.h_ / 2), (2.4, T.h_ / 2 + 0.5)]), "#345f7f", 1)
    bloc(o, "sardines", 4.8, 3.0, 4.2, faces, f, a=(f, {"D": 6}), h=(de, {"D": 5}))


# ------------------------------------------------------------------------------------------------ laboratoire
def danger_bio(T, cx, cy, r, coul="#1a1a1a"):
    """Pictogramme du risque biologique, simplifié : trois anneaux ouverts autour d'un centre."""
    d = np.full(T.s.shape, 9.0)
    for k in range(3): a = -math.pi / 2 + k * 2.0944; x, y = cx + r * 0.50 * math.cos(a), cy + r * 0.50 * math.sin(a); e = np.abs(T.disque(x, y, r * 0.44)) - r * 0.10; ouv = np.hypot(T.s - cx - r * 1.05 * math.cos(a), T.t - cy - r * 1.05 * math.sin(a)) - r * 0.26; d = np.minimum(d, np.maximum(e, -ouv))
    d = np.minimum(d, np.abs(T.disque(cx, cy, r * 0.36)) - r * 0.06); d = np.maximum(d, -(T.disque(cx, cy, r * 0.13))); T.mettre(d, coul, 1)


@article("bio", 8.4, 5.6, 7.0)
def bio(o, faces, v=0):
    c = avec(plastique, "#d2d6d6", 123, 0.3, 0.2)
    def av(T): c(T); rainure(T, T.t - 1.35, 0.12, 0.6); T.mettre(T.rect(T.w / 2 - 1.0, 0.85, T.w / 2 + 1.0, 1.95, 0.12), "#8d9599", 1, haut=0.12, rond=0.12); T.mettre(T.poly([(2.35, 2.35), (4.0, 5.05), (0.7, 5.05)]), "#d9822b", 1); danger_bio(T, 2.35, 4.15, 0.78); etiquette(T, 4.6, 2.5, T.w - 0.5, 4.9, "#d9822b", 9)
    def de(T): c(T); contour(T, 0.5, 0.10, 0.35); T.mettre(T.rect(T.w / 2 - 1.8, T.h_ / 2 - 0.4, T.w / 2 + 1.8, T.h_ / 2 + 0.4, 0.3), "#6d757a", 1, haut=0.18, rond=0.2)
    bloc(o, "bio", 8.4, 5.6, 7.0, faces, c, a=(av, {"D": 6}), h=(de, {"D": 3}))


@article("verrerie", 9.2, 5.6, 4.0)
def verrerie(o, faces, v=0):
    L = (("erlen", "#6f9a3a"), ("becher", "#3a7fa0"), ("fiole", "#c9822c"), ("erlen", "#8a3a5a"), ("becher", "#c9c25a"), ("fiole", "#3a7fa0"))
    def f(T, k):
        for i in range(4):
            g, c = L[(i + 3 * k + k) % 6]; cx, b = 1.25 + 2.2 * i, T.h_ - 0.03
            ve = {"erlen": [(cx - 1.05, b), (cx - 0.36, b - 2.9), (cx - 0.36, b - 4.3), (cx + 0.36, b - 4.3), (cx + 0.36, b - 2.9), (cx + 1.05, b)], "becher": [(cx - 0.95, b), (cx - 0.95, b - 3.0), (cx + 0.95, b - 3.0), (cx + 0.95, b)], "fiole": [(cx - 0.9, b - 0.9), (cx - 0.55, b - 1.75), (cx - 0.24, b - 2.2), (cx - 0.24, b - 5.0), (cx + 0.24, b - 5.0), (cx + 0.24, b - 2.2), (cx + 0.55, b - 1.75), (cx + 0.9, b - 0.9), (cx + 0.6, b), (cx - 0.6, b)]}[g]; e = T.poly(ve); niv = b - (1.5, 1.9, 1.7)[i % 3]
            q = T.m(np.abs(e + 0.06) - 0.09, 0.15); liq = T.m(np.maximum(e + 0.05, niv - T.t), 0.15); T.c = mel(T.c, hexa(c), liq); T.a = np.maximum(T.a, liq); T.c = mel(T.c, hexa("#c3d3d6"), q); T.a = np.maximum(T.a, q); T.c = mel(T.c, hexa("#eef4f5"), 0.7 * liq * (np.abs(T.t - niv) < 0.12)); r_ = T.m(np.maximum(e + 0.25, np.abs(T.s - cx + 0.35) - 0.08), 0.15); T.c = mel(T.c, hexa("#eef4f5"), 0.8 * r_); T.a = np.maximum(T.a, r_)
    silhouettes(o, "verrerie", 9.2, 5.6, f, ((-0.8, 0), (-2.8, 1)), 7)


@article("microscope", 5.0, 6.2, 6.0)
def microscope(o, faces, v=0):
    b, n, m = avec(plastique, "#c9ccca", 124, 0.35), avec(plastique, "#26282b", 125, 0.3), avec(acier, "#b4b8ba", 126, "t", 0.5)
    with o.piece("microscope"):
        o.boite((0.7, 0, -5.2), (4.3, 0.8, -0.4), b, "agdh", D=4); o.boite((1.8, 0.8, -5.0), (3.2, 5.0, -3.9), b, "agdhr", D=4); o.boite((1.2, 2.0, -3.9), (3.8, 2.4, -1.0), n, "agdhb", D=4); o.boite((1.9, 4.6, -3.9), (3.1, 5.4, -1.6), b, "agdhb", D=4)
        o.boite((2.1, 2.9, -2.7), (2.9, 4.6, -1.9), m, "agdr", D=5)
        with o.place(2.5, 5.2, -2.6, rx=-32): o.boite((-0.42, 0, -0.42), (0.42, 1.2, 0.42), n, "agdhr", D=5)


@article("appareil", 8.2, 5.4, 6.0)
def appareil(o, faces, v=0):
    c = avec(plastique, "#b9bdb8", 127, 0.25, 0.3)
    def av(T):
        c(T); contour(T, 0.25, 0.10, 0.4); d = T.rect(0.7, 0.7, 4.9, 3.6, 0.1); T.mettre(d, "#0f1d16", 1, haut=-0.08, rond=0.08); k = T.m(d); [T.mettre(np.maximum(d, np.abs(T.s - 0.7 - 0.7 * i) - 0.02), "#214a35", 0.8) for i in range(1, 6)]; [T.mettre(np.maximum(d, np.abs(T.t - 0.7 - 0.72 * i) - 0.02), "#214a35", 0.8) for i in range(1, 4)]; y = 2.15 + 0.9 * np.sin((T.s - 0.7) * 2.2) * np.exp(-((T.s - 2.8) / 1.6) ** 2); T.mettre(np.maximum(d + 0.05, np.abs(T.t - y) - 0.08), "#6fe08d", 1)
        for i in range(2):
            for j in range(3): T.mettre(T.disque(5.8 + 1.3 * i, 1.1 + 1.1 * j, 0.36), "#25282b", 1, haut=0.12, rond=0.15); T.mettre(T.trait(5.8 + 1.3 * i, 1.1 + 1.1 * j, 5.9 + 1.3 * i, 0.82 + 1.1 * j, 0.09), "#e8e8e2", 1)
        for i in range(4): T.mettre(T.disque(1.2 + 1.1 * i, 4.5, 0.26), "#8d9297", 1, haut=0.08, rond=0.08); T.mettre(T.disque(1.2 + 1.1 * i, 4.5, 0.12), "#101112", 1)
        T.mettre(T.rect(5.6, 4.2, 7.4, 4.8, 0.08), "#a5322a", 1, haut=0.05, rond=0.05)
    bloc(o, "appareil", 8.2, 5.4, 6.0, faces, c, a=(av, {"D": 7}))


@article("tubes", 6.4, 3.8, 3.0)
def tubes(o, faces, v=0):
    def f(T):
        vide(T); [peindre_corps(T, T.rect(0.55 + 0.9 * i, 0.4, 1.05 + 0.9 * i, T.h_ - 0.4, 0.2), "#c9d4d6", 0.8 + 0.9 * i, 0.6, 0.2) for i in range(6)]; [peindre_corps(T, T.rect(0.60 + 0.9 * i, 1.7, 1.00 + 0.9 * i, T.h_ - 0.45, 0.2), ("#8a2f2a", "#c9b23a", "#8a2f2a", "#5f8f4a", "#c9b23a", "#8a2f2a")[i], 0.8 + 0.9 * i, 0.6, 0.1) for i in range(6)]; [peindre_corps(T, T.rect(0.50 + 0.9 * i, 0.05, 1.10 + 0.9 * i, 0.55, 0.08), ("#2f5a8f", "#a5322a")[i % 2], 0.8 + 0.9 * i, 0.7, 0.05) for i in range(6)]
        for y in (1.1, T.h_ - 0.6): k = T.m(T.rect(0, y - 0.18, T.w, y + 0.35), 0.1); T.c = mel(T.c, hexa("#d9dbd6"), k); T.a = np.maximum(T.a, k)
    silhouettes(o, "tubes", 6.4, 3.8, lambda T, k: f(T), ((-0.6, 0), (-1.8, 0)), 7)


@article("fut", 5.2, 6.2, 5.2)
def fut(o, faces, v=0):
    c = avec(plastique, "#c9a227", 128, 0.25, 0.3)
    def p(T): c(T); T.mettre(T.t - 1.0, "#1f2124", 1, haut=0.12, rond=0.1); T.mettre(np.abs(T.t - T.h_ + 0.7) - 0.10, "#8a6d17", 0.7)
    def pa(T): p(T); danger_bio(T, T.w / 2, 3.5, 0.95)
    with o.piece("fut"):
        for k in range(8):
            if k in (3, 4, 5): continue
            o.cylindre((2.6, 0, -2.6), (0, 1, 0), [(2.55, 6.0), (2.55, 0)], 8, pa if k == 0 else p, cle=("fut", k == 0), D=6 if k == 0 else 4, garder=lambda q, k=k: q == k)
        o.cylindre((2.6, 0, -2.6), (0, 1, 0), [(2.55, 6.0), (2.55, 0)], 8, p, D=4, haut=avec(plastique, "#25272a", 129, 0.3, apres=lambda T: T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 1.6)) - 0.12, "#101112", 0.9)), garder=lambda q: q in (3, 4, 5), plein=False, bas=avec(plastique, "#b8931f", 129, 0.2) if "b" in faces else None)


@article("classeurs_lab", 6.4, 5.9, 5.4)
def classeurs_lab(o, faces, v=0): rang_classeurs(o, 5, 3, faces)


@article("boites_lab", 6.6, 4.2, 6.0)
def boites_lab(o, faces, v=0):
    def f(T):
        T.fond("#22292c")
        for i in range(3): y = i * T.h_ / 3; T.mettre(T.rect(0.05, y + 0.42, T.w - 0.05, y + T.h_ / 3 - 0.04, 0.08), "#a9c3cc", 1, haut=0.08, rond=0.08, brillant=0.3); T.mettre(T.rect(0, y + 0.03, T.w, y + 0.46, 0.06), ("#2f6f8f", "#d5d8d6", "#2f6f8f")[i], 1, haut=0.10, rond=0.06); T.mettre(T.rect(2.0, y + 0.62, T.w - 2.0, y + 1.18), "#eceadf", 0.95); T.mettre(T.rect(2.3, y + 0.82, T.w - 2.6, y + 0.94), "#4c5257", 0.8)
    bloc(o, "boites_lab", 6.6, 4.2, 6.0, faces, f, a=(f, {"D": 6}), h=(avec(plastique, "#2f6f8f", 130, 0.3, apres=lambda T: contour(T, 0.5, 0.10, 0.4)), {"D": 3}))


# ------------------------------------------------------------------------------------------------ scellés
def sceau(T, y, h=1.0, texte="SCELLÉ"):
    T.mettre(np.abs(T.t - y) - h / 2, "#b02a22", 1, haut=0.03); T.texte(texte, T.w / 2, y, h * 0.62, "#f0ebe0", etire=0.9) if T.w > 3.5 else None


@article("carton_scelle", 6.4, 5.8, 8.4)
def carton_scelle(o, faces, v=0):
    c = avec(carton, KRAFT, 131, 0.12)
    def av(T): c(T); T.ombre_bord(0.15, 0.35); T.mettre(np.abs(T.t - 1.5) - 0.07, "#3a2a18", 0.6, haut=-0.06, rond=0.04); etiquette(T, 0.8, 3.3, T.w - 0.8, T.h_ - 0.5, "#2f3438", 10 + v); sceau(T, 2.35, 1.0)
    def de(T): c(T); T.mettre(np.abs(T.s - T.w / 2) - 0.5, "#b02a22", 1); T.ombre_bord(0.10, 0.3)
    bloc(o, "carton_scelle", 6.4, 5.8, 8.4, faces, c, a=(av, {"D": 6}), h=(de, {"D": 2.5}))


@article("kraft", 4.6, 6.0, 3.0)
def kraft(o, faces, v=0):
    c = avec(papier, "#a98b60", 132, 0.2, apres=lambda T: setattr(T, "h", T.h + 0.35 * bruit3(T.P, (0.5, 0.35, 0.5), 133, 3)))
    def av(T): c(T); T.mettre(np.abs(T.t - 0.9) - 0.06, "#5d4628", 0.6, haut=-0.06); etiquette(T, 0.6, 3.0, T.w - 0.6, 5.4, "#b02a22", 12 + v); T.mettre(np.abs(T.t - 1.9) - 0.42, "#b02a22", 1); T.texte("SCELLÉ", T.w / 2, 1.9, 0.52, "#f0ebe0")
    with o.piece("kraft"): o.gaine([[(0.35, 6.0, -1.0), (4.25, 6.0, -1.0), (4.25, 6.0, -1.9), (0.35, 6.0, -1.9)], [(0, 4.6, 0), (4.6, 4.6, 0), (4.6, 4.6, -3.0), (0, 4.6, -3.0)], [(0, 0, 0), (4.6, 0, 0), (4.6, 0, -3.0), (0, 0, -3.0)]], c, D=3.5); o.boite((0.05, 0.05, 0), (4.55, 4.6, 0.03), None, "", a=(av, {"D": 6, "rond": 0.0}))


@article("sachets", 9.2, 6.1, 6.2)
def sachets(o, faces, v=0):
    c = avec(plastique, "#5a6167", 134, 0.2)
    def sac(T, k):
        T.fond("#b3bcc0"); T.h += 0.5 * bruit3(T.P, 0.7, 135 + k, 3); T.b += 0.5; T.mettre(T.t - 0.9, "#b02a22", 1); T.texte("SCELLÉ", T.w / 2, 0.46, 0.5, "#f0ebe0"); T.mettre(T.rect(T.w - 2.2, 1.2, T.w - 0.3, 2.5), "#ebe8dd", 1); T.mettre(T.rect(T.w - 2.0, 1.5, T.w - 0.6, 1.65), "#4c5257", 0.8); T.mettre(T.rect(T.w - 2.0, 1.9, T.w - 0.9, 2.05), "#4c5257", 0.8); n = "#1f2124"
        if k == 0: T.mettre(np.minimum(T.rect(0.8, 3.1, 5.2, 4.0, 0.08), np.minimum(T.poly([(1.0, 3.7), (2.3, 3.7), (1.9, 5.6), (0.5, 5.6)]), np.abs(T.disque(2.75, 4.2, 0.45)) - 0.10)), n, 1, haut=0.12, rond=0.12)
        elif k == 1: T.mettre(T.poly([(2.4, 3.9), (6.4, 3.7), (5.6, 4.4), (2.4, 4.5)]), "#a9adb0", 1, haut=0.05, rond=0.1, brillant=0.6); T.mettre(T.rect(0.6, 3.75, 2.5, 4.6, 0.2), n, 1, haut=0.14, rond=0.15); T.mettre(T.disque(4.6, 4.0, 0.3), "#7a1f1a", 0.8)
        else: T.mettre(T.rect(1.6, 2.9, 3.6, 5.9, 0.25), n, 1, haut=0.12, rond=0.12); T.mettre(T.rect(1.8, 3.3, 3.4, 5.4), "#33424c", 1); T.mettre(T.trait(4.6, 3.3, 6.0, 5.4, 0.3), "#a58d58", 1, haut=0.08, rond=0.1)
    with o.piece("sachets"):
        o.boite((0, 0, -6.2), (9.2, 2.6, 0), c, "".join(q for q in faces if q != "h"), D=3.5, r=(c, {"D": 2})); o.plan([(0, 1.7, -6.2), (9.2, 1.7, -6.2), (9.2, 1.7, 0), (0, 1.7, 0)], avec(uni("#24272a")), D=1.5)
        for k, (z, a, dx) in enumerate(((-1.2, -9, 0.9), (-3.0, -13, 1.4), (-4.8, -7, 0.7))):
            with o.place(dx, 0.6, z, rx=a): o.plan([(0, 5.6, 0), (7.0, 5.6, 0), (7.0, 0, 0), (0, 0, 0)], (lambda T, k=k: sac(T, k)), D=6.5 if k == 0 else 4.5, double=True, ao=0.3)


@article("ordi", 7.6, 2.0, 6.0)
def ordi(o, faces, v=0):
    def f(T): T.fond("#aab4b8"); T.b += 0.4; T.mettre(T.rect(0.3, T.h_ * 0.35, T.w - 0.3, T.h_ * 0.85, 0.1), "#26282b", 1, haut=0.08, rond=0.08); T.mettre(T.rect(T.w * 0.35, 0, T.w * 0.65, T.h_), "#b02a22", 1)
    def de(T): T.fond("#aab4b8"); T.h += 0.5 * bruit3(T.P, 0.6, 137, 3); T.b += 0.45; T.mettre(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.3), "#2b2e32", 1, haut=0.12, rond=0.2); T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.5, "#b02a22", 1); T.texte("SCELLÉ", T.w / 2, T.h_ * 0.5, 0.62, "#f0ebe0"); T.mettre(T.rect(0.9, T.h_ - 1.9, 3.4, T.h_ - 0.8), "#ebe8dd", 1)
    bloc(o, "ordi", 7.6, 2.0, 6.0, faces, f, a=(f, {"D": 5}), h=(de, {"D": 5}))


@article("coffret", 6.4, 4.8, 6.0)
def coffret(o, faces, v=0):
    c = avec(tole, "#6d757b", 138, 0.6)
    def av(T): c(T); rainure(T, T.t - 1.3, 0.12, 0.7); T.mettre(T.rect(T.w / 2 - 0.7, 0.9, T.w / 2 + 0.7, 2.6, 0.1), "#b9bcbf", 1, haut=0.12, rond=0.1); T.mettre(T.disque(T.w / 2, 2.0, 0.24), "#17181a", 1); T.mettre(T.poly([(T.w / 2 - 2.6, 3.1), (T.w / 2 - 0.4, 3.1), (T.w / 2 - 0.4, 4.3), (T.w / 2 - 2.6, 4.3)]), "#ebe8dd", 1); T.mettre(T.rect(T.w / 2 - 2.6, 3.1, T.w / 2 - 0.4, 3.45), "#b02a22", 1); T.texte("17", T.w - 1.4, 3.7, 0.85, "#dfe2e0")
    bloc(o, "coffret", 6.4, 4.8, 6.0, faces, c, a=(av, {"D": 6}))


@article("classeurs_n", 9.0, 5.9, 5.4)
def classeurs_n(o, faces, v=0): rang_classeurs(o, 7, 5, faces)


# ------------------------------------------------------------------------------------------------ polaire
def givre(force=1.0):
    """Givre blanc, plus épais en haut et dans les coins."""
    def f(T): e = np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)); q = bruit3(T.P, 0.8, 140, 4); k = lisse(0.50, 0.72, q + 0.35 * np.exp(-T.t / 0.8) + 0.18 * np.exp(-e / 0.5) - 0.12) * force; T.c = mel(T.c, hexa("#e6eef2"), np.clip(k, 0, 0.92)); T.b += 0.15 * k
    return f


@article("caisse_polaire", 9.0, 5.4, 7.2)
def caisse_polaire(o, faces, v=0):
    c = avec(plastique, "#c4561f", 141, 0.25, 0.4)
    def av(T):
        c(T); rainure(T, T.t - 1.7, 0.12, 0.7); [T.mettre(T.rect(x - 0.55, 1.1, x + 0.55, 2.5, 0.1), "#26282b", 1, haut=0.14, rond=0.12) for x in (1.8, T.w - 1.8)]; T.mettre(np.abs(T.t - 3.9) - 0.7, "#e4e6e2", 0.95); cx = T.w / 2
        for a in np.arange(3) * 1.0472: T.mettre(T.trait(cx - 0.55 * math.cos(a), 3.9 - 0.55 * math.sin(a), cx + 0.55 * math.cos(a), 3.9 + 0.55 * math.sin(a), 0.14), "#2f5a8f", 1)
        givre(0.8)(T)
    def de(T): c(T); contour(T, 0.6, 0.10, 0.4); T.mettre(T.rect(T.w / 2 - 1.6, T.h_ / 2 - 0.4, T.w / 2 + 1.6, T.h_ / 2 + 0.4, 0.3), "#26282b", 1, haut=0.15, rond=0.2); givre(1.0)(T)
    bloc(o, "caisse_polaire", 9.0, 5.4, 7.2, faces, avec(plastique, "#c4561f", 141, 0.25, 0.4, apres=givre(0.7)), a=(av, {"D": 5.5}), h=(de, {"D": 3}))


@article("sac_orange", 9.0, 4.6, 4.8)
def sac_orange(o, faces, v=0): sac_marin(o, faces, v, "#b84f1f", "#22252a", "sac_orange", "#e0e2de")


@article("sac_marine", 9.0, 4.6, 4.8)
def sac_marine(o, faces, v=0): sac_marin(o, faces, v, "#2b3f5a", "#15181c", "sac_marine", "#c4561f")


@article("bidon_givre", 5.6, 7.0, 2.7)
def bidon_givre(o, faces, v=0): jerrican(o, faces, v, "#4f7186", "_g", givre(1.0))


@article("parkas", 6.6, 4.4, 6.6)
def parkas(o, faces, v=0): linge_plie(o, faces, 6.6, 4.4, 6.6, ("#b84f1f", "#2b3f5a", "#b84f1f"), "parkas", ep=1.45)


@article("raquettes", 6.4, 7.0, 3.0)
def raquettes(o, faces, v=0):
    def f(T):
        vide(T); cx = T.w / 2; w = 1.25 * np.sqrt(np.clip(1 - ((T.t - 2.4) / 2.45) ** 2, 0, 1)) * (T.t < 2.4) + (T.t >= 2.4) * (1.25 - 0.95 * lisse(2.4, 6.9, T.t)); d = np.maximum(np.abs(T.s - cx) - w, np.maximum(0.05 - T.t, T.t - 6.95)); k = T.m(d, 0.15); T.c = mel(T.c, hexa("#c4561f"), k); T.a = np.maximum(T.a, k); i = d + 0.32; tr = np.maximum(i, -(np.minimum(np.abs((T.s + T.t) * 1.35 % 1 - 0.5), np.abs((T.s - T.t) * 1.35 % 1 - 0.5)) - 0.12)); T.a = np.minimum(T.a, 1 - T.m(tr, 0.1)); T.mettre(i, "#2a2c2f", 1); T.mettre(np.maximum(i, np.abs(T.t - 3.1) - 0.45), "#17181a", 1); T.a = np.maximum(T.a, T.m(np.maximum(i, np.abs(T.t - 3.1) - 0.45), 0.1))
    with o.piece("raquettes"):
        for x, z, a, b in ((1.7, -0.5, -7, 3), (4.5, -0.9, -9, -4)):
            with o.place(x, 0, z, rx=a, rz=b): o.plan([(-1.5, 7.0, 0), (1.5, 7.0, 0), (1.5, 0, 0), (-1.5, 0, 0)], f, D=6.5, double=True, ao=0.0, cle=("raq",))


@article("gaz", 7.2, 3.8, 4.8)
def gaz(o, faces, v=0): rang_pots(o, faces, "gaz", 3, 7.2, 3.8, 4.8, ("#2f6f9f", "#2f6f9f", "#2f6f9f"), ("#e4e6e2", "#c4561f", "#e4e6e2"), "#c3c9cc", coul="#d9dee0")


@article("glaciere", 7.2, 5.0, 6.0)
def glaciere(o, faces, v=0):
    def p(T): plastique(T, "#d5dadb", 142, 0.3, 0.2); T.mettre(T.t - 1.5, "#2f5a8f", 1, haut=0.1, rond=0.1); givre(0.5)(T)
    def av(T): p(T); T.mettre(T.rect(T.w / 2 - 0.8, 1.0, T.w / 2 + 0.8, 2.1, 0.12), "#1f2f44", 1, haut=0.12, rond=0.1); etiquette(T, 1.6, 2.8, T.w - 1.6, 4.4, "#2f5a8f", 13)
    bloc(o, "glaciere", 7.2, 5.0, 6.0, faces, p, a=(av, {"D": 5.5}), h=(avec(plastique, "#2f5a8f", 143, 0.3, apres=givre(1.0)), {"D": 3}))


@article("corde", 6.0, 2.4, 6.0)
def corde(o, faces, v=0): cable_(o, faces, 2)


# ------------------------------------------------------------------------------------------------ vêtements
@article("pulls", 6.2, 5.0, 6.6)
def pulls(o, faces, v=0): linge_plie(o, faces, 6.2, 5.0, 6.6, ("#7a3a32", "#8d8570", "#4a5a46", "#3a4a5e", "#a8772f"), "pulls")


@article("jeans", 6.0, 4.2, 6.6)
def jeans(o, faces, v=0): linge_plie(o, faces, 6.0, 4.2, 6.6, ("#3a4f6e", "#2b3a52", "#5a6f8a", "#33455f"), "jeans", ep=1.05)


@article("chemises", 6.2, 4.0, 6.6)
def chemises(o, faces, v=0):
    def car(T): [T.mettre(np.abs((q * 0.9) % 1 - 0.5) - 0.13, c, 0.55) for q, c in ((T.s, "#7a2f2b"), (T.t, "#2b2b2e"))]
    linge_plie(o, faces, 6.2, 4.0, 6.6, ("#c9c3b0", "#6d8794", "#c9c3b0", "#9a4a3c"), "chemises", ep=0.8, carreaux=car)


@article("couvertures", 7.4, 4.8, 7.0)
def couvertures(o, faces, v=0): linge_plie(o, faces, 7.4, 4.8, 7.0, ("#6b5a44", "#8a7f6a", "#7a3a32"), "couvertures", ep=1.6)


@article("boites_ch", 6.2, 6.0, 7.6)
def boites_ch(o, faces, v=0):
    C = ("#a8452c", "#2f3f55", "#8d8570")
    def f(T):
        n = 2
        for i in range(n): y = i * T.h_ / n; h = T.h_ / n; c = C[(i + (T.w > 7)) % 3]; T.mettre(T.rect(0.06, y + 0.8, T.w - 0.06, y + h - 0.02), c, 1, haut=0.06, rond=0.06); T.mettre(T.rect(0, y + 0.03, T.w, y + 0.95), C[(i + 1) % 3], 1, haut=0.14, rond=0.08); T.mettre(T.rect(T.w / 2 - 1.2, y + 1.2, T.w / 2 + 1.2, y + 2.4), "#e4dfcf", 1); T.texte(("42", "39")[i], T.w / 2 + 0.5, y + 1.8, 0.7, "#2b2d30") if T.w < 7 else None; T.mettre(T.rect(T.w / 2 - 1.0, y + 1.5, T.w / 2 - 0.2, y + 1.65), "#4c5257", 0.8)
        T.grain(0.03, 4, 5)
    bloc(o, "boites_ch", 6.2, 6.0, 7.6, faces, f, a=(f, {"D": 5.5}), h=(avec(carton, C[1], 144, 0.1, apres=lambda T: T.ombre_bord(0.1, 0.3)), {"D": 2.5}))


@article("chaussures", 6.0, 3.6, 5.6)
def chaussures(o, faces, v=0):
    C = ("#5b3d28", "#26282c")[v % 2]
    def cu(T): plastique(T, C, 145, 0.2, 0.5); T.mettre(T.h_ - 0.45 - T.t, "#1a1510", 1, haut=0.06, rond=0.05)
    def lac(T): plastique(T, C, 146, 0.2, 0.3); [T.mettre(np.maximum(np.abs(T.t - 0.35 - 0.42 * i) - 0.08, np.abs(T.s - T.w / 2) - 0.42), "#d9d2be", 0.95) for i in range(int(T.h_ / 0.42))]
    with o.piece("chaussure%d" % (v % 2)):
        for x, a in ((1.4, 5), (4.3, -7)):
            with o.place(x, 0, -2.8, ry=a):
                o.boite((-1.0, 0, -0.4), (1.0, 1.5, 2.6), cu, "agd", D=5, h=(lac, {"D": 5}), cle="bas"); o.boite((-1.0, 0, -2.6), (1.0, 3.4, -0.4), cu, "agdr", D=5, h=(avec(uni("#15110d")), {"D": 3}), cle="tige")


@article("panier", 7.4, 5.6, 6.6)
def panier(o, faces, v=0):
    def os(T): T.fond("#8d6a3c"); y = T.t / 0.62; j = np.floor(y); x = T.s / 0.95 + 0.5 * (j % 2); T.c *= (0.72 + 0.42 * np.abs(np.sin(math.pi * x)) * np.sin(math.pi * (y % 1)))[..., None]; T.h += 0.12 * np.abs(np.sin(math.pi * x)); T.mettre(T.t - 0.6, "#6f5230", 1, haut=0.12, rond=0.15); T.grain(0.06, 4, 5)
    def li(T): linge_vrac(T, 147)
    bloc(o, "panier", 7.4, 5.6, 6.6, faces, os, a=(os, {"D": 5}), h=(li, {"D": 4}))


def linge_vrac(T, g=1, C=("#7a3a32", "#d2cdbd", "#3a4f6e", "#a8772f", "#4a5a46", "#8d8570")):
    """Vêtements en vrac, vus de dessus."""
    T.fond("#2b2620"); r = np.random.default_rng(g)
    for k in range(int(T.w * T.h_ / 2.2)):
        a, cx, cy, u, w = r.uniform(0, 3.14), r.uniform(0, T.w), r.uniform(0, T.h_), r.uniform(1.0, 2.0), r.uniform(0.7, 1.3); x, y = (T.s - cx) * math.cos(a) + (T.t - cy) * math.sin(a), -(T.s - cx) * math.sin(a) + (T.t - cy) * math.cos(a); d = np.hypot(np.maximum(np.abs(x) - u + 0.5, 0), np.maximum(np.abs(y + 0.25 * np.sin(x * 2 + k)) - w + 0.5, 0)) - 0.5; T.c *= (1 - 0.4 * np.exp(-np.maximum(d, 0) / 0.25) * (d > 0))[..., None]; T.mettre(d, C[int(r.integers(len(C)))], 1, haut=0.25, rond=0.4)
    T.h += 0.25 * bruit3(T.P, (0.8, 0.8, 0.5), g, 3); T.trame(0.02)


@article("carton_v", 7.0, 5.6, 7.2)
def carton_v(o, faces, v=0):
    c = avec(carton, KRAFT, 148, 0.12, apres=lambda T: T.ombre_bord(0.15, 0.35))
    def av(T): c(T); T.texte("HIVER", T.w / 2, T.h_ * 0.55, 1.0, "#2c261b"); T.mettre(T.rect(T.w / 2 - 0.9, 0.7, T.w / 2 + 0.9, 1.3, 0.3), "#17110a", 1)
    bloc(o, "carton_v", 7.0, 5.6, 7.2, faces, c, a=(av, {"D": 5.5}), h=(lambda T: linge_vrac(T, 149), {"D": 4}))
