"""Tuiles communes aux tables : rail de cuir capitonné, laiton (tubes et plats), acajou, panneaux moulurés, acier peint, gant blanc."""
import math

import numpy as np

import peinture as P


def cuir_rail(w=256, h=128, base=(0.150, 0.066, 0.040), clair=(0.50, 0.29, 0.20), graine=11, clous=True, S=3):
    """Accoudoir de cuir : u = tour du boudin (0 dessus, 0,25 côté tapis, 0,5 dessous, 0,75 côté joueur), v = un coussin entre deux coutures."""
    H, Wd = h * S, w * S
    a, rel = P.cuir(H, Wd, graine, base, clair, 6.5 * S / 2)
    u = (np.arange(Wd, dtype=np.float32) + 0.5)[None, :] / Wd
    v = (np.arange(H, dtype=np.float32) + 0.5)[:, None] / H
    # coussin bombé : creux aux coutures
    d = np.minimum(v, 1 - v)
    creux = np.exp(-(d / 0.045) ** 2)
    bombe = P.lisse(0.0, 0.30, d)
    lum = 0.50 + 0.62 * bombe
    # reflets doux le long du boudin : un franc sur le dessus côté joueur, un léger côté tapis
    def pic(c, l):
        e = np.minimum(np.abs(u - c), 1 - np.abs(u - c))
        return np.exp(-(e / l) ** 2)
    dessous = 1 - 0.72 * P.lisse(0.16, 0.36, np.minimum(np.abs(u - 0.0), 1 - np.abs(u)))
    a = a * (lum * dessous)[..., None]
    brille = (0.46 * pic(0.915, 0.048) + 0.20 * pic(0.10, 0.045)) * (0.25 + 0.75 * bombe) * (0.72 + 0.28 * rel)
    a = a + brille[..., None] * np.asarray((1.0, 0.86, 0.72), np.float32) * 0.55
    # couture : gorge sombre, deux rangs de points de fil clair
    a = a * (1 - 0.80 * creux)[..., None]
    for e in (0.085,):
        for bord in (0, 1):
            vv = np.abs((v if bord == 0 else 1 - v) - e)
            points = (np.abs((u * 34) % 1 - 0.5) < 0.30) & (vv < 0.013)
            m = P.flouter(points.astype(np.float32), S * 0.35)
            vis = 1 - P.lisse(0.20, 0.30, np.minimum(np.abs(u), 1 - np.abs(u)))
            a = P.meler(a, (0.80, 0.62, 0.40), m * 0.85 * vis)
    if clous:
        # galon et clous de tapissier en laiton, côté joueur
        a = a * (1 - 0.45 * np.exp(-((u - 0.735) / 0.030) ** 2))[..., None]
        n = 6
        px, py = Wd * 6.6 / 256, H / 4.45 * 1.0
        for k in range(n):
            cv = (k + 0.5) / n
            # rayon 0,19 px du modèle dans les deux sens
            du, dv = (u - 0.735) * 6.9 / 0.21, (v - cv) * 4.45 / 0.21
            r = np.hypot(du, dv)
            t = np.clip(0.62 - 0.30 * (dv * 0.75 + (-du) * 0.35) + 0.35 * np.exp(-(((du - 0.25) ** 2 + (dv + 0.32) ** 2) / 0.10)), 0, 1)
            a = a * (1 - 0.45 * np.exp(-np.maximum(r - 1, 0) * 3.2) * (r > 0.95))[..., None]
            a = P.meler(a, P.rampe(np.broadcast_to(t, (H, Wd)), P.LAITON), np.broadcast_to(P.plein(r - 1, 0.18), (H, Wd)))
    return np.clip(a, 0, 1)


def laiton_tube(w=128, h=128, graine=3, couleurs=P.LAITON, S=2, pics=((0.93, 0.055, 0.62), (0.16, 0.10, 0.24), (0.70, 0.05, 0.16)), fond=0.33):
    """Tube de laiton : u = tour du tube (0 dessus), v = longueur ; reflets nets tout le long."""
    H, Wd = h * S, w * S
    t = P.cylindre(Wd, couleurs, pics, fond)[None, :]
    u = (np.arange(Wd, dtype=np.float32) + 0.5)[None, :] / Wd
    t = t - 0.20 * P.lisse(0.28, 0.50, np.minimum(u, 1 - u))
    n = P.bruit(H, Wd, 40 * S, graine, 3, 0.25, 3) - 0.5
    fin = np.random.default_rng(graine).normal(0, 1, (1, Wd)).astype(np.float32)
    return P.rampe(np.clip(t + n * 0.10 + fin * 0.012, 0, 1), couleurs)


def laiton_plat(w=128, h=128, graine=4, couleurs=P.LAITON, S=2):
    """Laiton poli, à peine brossé : larges reflets francs en biais (une tuile = 6 px), jamais de veinage qui ferait bois."""
    H, Wd = h * S, w * S
    yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32)
    t = ((xx + 0.5) / Wd + (yy + 0.5) / H * 0.5) % 1
    k = 0.50 + 0.13 * np.cos(2 * math.pi * t)
    for c, l, f in ((0.16, 0.045, 0.34), (0.25, 0.018, 0.14), (0.63, 0.10, 0.12)):
        d = np.minimum(np.abs(t - c), 1 - np.abs(t - c))
        k = k + f * np.exp(-(d / l) ** 2)
    fin = np.random.default_rng(graine).normal(0, 1, (H, 1)).astype(np.float32) * 0.010
    return P.rampe(np.clip(k + fin, 0, 1), couleurs)


def panneau(w=128, h=128, graine=2, couleurs=P.ACAJOU, S=4, filet=True, marge=0.10):
    """Panneau d'ébénisterie vu de face : montants, creux mouluré, plate-bande bombée, filet de laiton (symétrique)."""
    H, Wd = h * S, w * S
    yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32)
    x, y = (xx + 0.5) / Wd, (yy + 0.5) / H
    cadre = P.bois(H, Wd, graine, couleurs, "Wood076", 620, vertical=True)
    fond = P.bois(H, Wd, graine + 1, couleurs, "Wood060", 560, vertical=True) * 1.12
    d = np.minimum(np.minimum(x, 1 - x) * w / h, np.minimum(y, 1 - y))   # distance au bord (hauteur = 1)
    m1, m2, m3 = marge, marge + 0.045, marge + 0.125
    a = np.where((d < m1)[..., None], cadre * 0.92, fond)
    # moulure : ombre en haut du creux, lumière en bas ; plate-bande éclairée d'en haut
    haut = y < np.minimum(np.minimum(x, 1 - x) * w / h, 1 - y)
    bas = (1 - y) < np.minimum(np.minimum(x, 1 - x) * w / h, y)
    zone1 = (d >= m1) & (d < m2)
    zone2 = (d >= m2) & (d < m3)
    k = np.ones((H, Wd), np.float32)
    k = np.where(zone1, np.where(haut, 0.34, np.where(bas, 1.25, 0.62)), k)
    k = np.where(zone2, np.where(haut, 1.45, np.where(bas, 0.58, 0.88)), k)
    k = P.flouter(k, S * 0.55)
    a = a * k[..., None]
    a = a * (1.10 - 0.42 * y)[..., None]
    # reflet de vernis au centre
    a = a + (0.075 * np.exp(-(((x - 0.5) / 0.30) ** 2 + ((y - 0.30) / 0.20) ** 2)) * (d > m3))[..., None] * np.asarray((1, 0.85, 0.65), np.float32)
    if filet:
        f = P.trait(d - m1 * 0.99, 0.013, 1.0 / H)
        t = np.where(haut, 0.95, np.where(bas, 0.50, 0.70))
        a = P.meler(a, P.rampe(t.astype(np.float32), P.LAITON), f)
    # joint entre deux panneaux
    a = a * (1 - 0.55 * np.exp(-(np.minimum(x, 1 - x) / 0.008) ** 2))[..., None]
    return np.clip(a, 0, 1)


def gant(n=64, graine=6, S=6):
    """Coton blanc des gants de croupier : trame très fine, plis à peine marqués."""
    N = n * S
    a = P.plat(N, N, (0.90, 0.895, 0.87))
    pli = P.bruit(N, N, 110, graine, 3, 1.0, 2.2)
    a = a * (0.90 + 0.16 * pli)[..., None]
    a = a * (1 + 0.012 * P.grain(N, N, graine, 1.0))[..., None]
    return np.clip(a, 0, 1)


def email(n=64, rgb=(0.045, 0.235, 0.150), graine=8, S=4, h=None):
    """Tôle émaillée brillante (abat-jour) : u = tour, v = hauteur ; bord blanc en bas."""
    N, H = n * S, (h or n) * S
    v = (np.arange(H, dtype=np.float32) + 0.5)[:, None] / H
    u = (np.arange(N, dtype=np.float32) + 0.5)[None, :] / N
    a = P.plat(H, N, rgb) * (0.85 + 0.25 * v)[..., None]
    r = 0.42 * np.exp(-((u - 0.30) / 0.055) ** 2) + 0.16 * np.exp(-((u - 0.74) / 0.09) ** 2)
    a = a + (r * (0.5 + 0.5 * v))[..., None] * np.asarray((0.9, 1.0, 0.93), np.float32) * 0.55
    return np.clip(a, 0, 1)


def laque(h, w, rgb=(0.045, 0.045, 0.052), graine=9):
    """Laque noire : presque unie, un voile de reflet en diagonale."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = P.plat(h, w, rgb)
    k = np.exp(-(((xx / w + yy / h * 0.6) - 0.55) / 0.12) ** 2) * 0.10 + np.exp(-(((xx / w + yy / h * 0.6) - 0.82) / 0.04) ** 2) * 0.05
    a = a + k[..., None] * np.asarray((0.85, 0.92, 1.0), np.float32)
    return np.clip(a * (1 + 0.012 * P.grain(h, w, graine, 0.8))[..., None], 0, 1)


def feutre(H, Wd, graine=21, couleur=P.FEUTRE, S=2.75):
    """Feutre : fibres très fines, teinte à peine nuancée."""
    f = 0.55 * P.grain(H, Wd, graine, S * 0.45) + 0.45 * P.grain(H, Wd, graine + 1, S * 0.95)
    g = P.bruit(H, Wd, 260 * S / 2.75, graine + 2, 3) - 0.5
    k = 1 + 0.055 * f + 0.10 * g
    return np.clip(P.plat(H, Wd, couleur) * k[..., None], 0, 1)


def raccord(a, m=24):
    """Rend une tuile répétable : les bords se fondent dans l'image décalée d'une demi-tuile."""
    h, w = a.shape[:2]
    for axe, n in ((1, w), (0, h)):
        r = np.roll(a, n // 2, axe)
        x = np.arange(n, dtype=np.float32)
        d = np.minimum(x, n - 1 - x)
        k = P.lisse(0, m, d)
        k = k[None, :, None] if axe == 1 else k[:, None, None]
        a = a * k + r * (1 - k)
    return a


def bois_tour(w=128, h=128, graine=5, couleurs=P.ACAJOU, S=3, reflets=((0.18, 0.10, 0.30), (0.80, 0.05, 0.16))):
    """Bois verni d'une pièce tournée : u = tour (se replie en miroir), v = du bas vers le haut ; reflets de vernis doux."""
    a = P.bois(h * S, w * S, graine, couleurs, "Wood076", 520, contraste=0.9)
    u = (np.arange(w * S, dtype=np.float32) + 0.5)[None, :] / (w * S)
    k = np.zeros((1, w * S), np.float32)
    for c, l, f in reflets:
        k += f * np.exp(-((u - c) / l) ** 2)
    return np.clip(a + k[..., None] * np.asarray((1.0, 0.80, 0.58), np.float32) * 0.42, 0, 1)


def ecran(w, h, S=3, rgb=(0.030, 0.034, 0.040)):
    """Verre noir d'un afficheur : presque noir, un reflet oblique."""
    H, Wd = h * S, w * S
    yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32)
    a = P.plat(H, Wd, rgb)
    t = xx / Wd + yy / H * 0.8
    k = 0.055 * P.lisse(0.30, 0.34, t) * (1 - P.lisse(0.62, 0.66, t)) + 0.03 * P.lisse(0.70, 0.72, t) * (1 - P.lisse(0.78, 0.80, t))
    return np.clip(a + k[..., None] * np.asarray((0.8, 0.9, 1.0), np.float32), 0, 1)


OLIVE = [(0.0, (0.070, 0.098, 0.048)), (0.4, (0.150, 0.208, 0.100)), (0.7, (0.215, 0.290, 0.142)), (1.0, (0.33, 0.42, 0.22))]


def tole_larmee(n=256, S=2, teinte=(0.42, 0.44, 0.46), graine=0):
    """Tôle larmée propre (matière photo CC0 DiamondPlate008C, ambientCG), acier sombre."""
    N = n * S
    g = P.photo("DiamondPlate008C", N, N, 0, 0, 1024)
    if g is None:
        g = P.bruit(N, N, 40, graine)
    g = (g - g.mean()) / max(1e-6, g.std())
    t = np.clip(0.40 + g * 0.17, 0, 1)
    return np.clip(P.rampe(t, [(0, np.asarray(teinte) * 0.22), (0.4, np.asarray(teinte) * 0.62), (0.75, teinte), (1, (0.86, 0.88, 0.90))]), 0, 1)


def danger(w, h, ux, uy, S=4, bande=0.75):
    """Bandes de danger nettes ; ux, uy : px du modèle couverts par la tuile (les bandes font 45° sur la machine)."""
    H, Wd = h * S, w * S
    yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32)
    X, Y = (xx + 0.5) / Wd * ux, (yy + 0.5) / H * uy
    k = ((X + Y) / (2 * bande)) % 1
    m = np.clip((np.abs(k - 0.5) - 0.25) * 2 * bande / 0.03 + 0.5, 0, 1)
    a = P.meler(P.plat(H, Wd, (0.055, 0.055, 0.060)), (0.93, 0.70, 0.07), m)
    return np.clip(a * (1.06 - 0.16 * yy / H)[..., None], 0, 1)


def reflet_verre(w, h, S=3, force=0.55):
    """Vitre propre : deux reflets obliques doux. Rend la couleur et la transparence."""
    H, Wd = h * S, w * S
    yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32)
    t = xx / Wd - yy / H * 0.55
    k = force * P.lisse(0.10, 0.16, t) * (1 - P.lisse(0.36, 0.42, t)) + force * 0.55 * P.lisse(0.48, 0.52, t) * (1 - P.lisse(0.57, 0.61, t))
    k = k * (1 - 0.8 * yy / H)
    return P.plat(H, Wd, (0.86, 0.94, 1.0)), np.clip(k, 0, 1)


def tete_de_mort(n):
    """Pictogramme de danger : crâne et os croisés (masque 0..1), dessiné en formes simples."""
    from PIL import Image, ImageDraw
    im = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(im)
    e = n / 100
    for a, b in (((18, 66), (82, 92)), ((82, 66), (18, 92))):
        d.line([a[0] * e, a[1] * e, b[0] * e, b[1] * e], fill=255, width=int(8 * e))
        for q in (a, b):
            for dx, dy in ((-3.5, -3), (3.0, 3.5)):
                d.ellipse([(q[0] + dx - 5.5) * e, (q[1] + dy - 5.5) * e, (q[0] + dx + 5.5) * e, (q[1] + dy + 5.5) * e], fill=255)
    d.ellipse([24 * e, 6 * e, 76 * e, 56 * e], fill=0)
    d.ellipse([26 * e, 8 * e, 74 * e, 54 * e], fill=255)
    d.rounded_rectangle([36 * e, 42 * e, 64 * e, 68 * e], radius=5 * e, fill=255)
    for x in (39, 61):
        d.ellipse([(x - 7.5) * e, 27 * e, (x + 7.5) * e, 43 * e], fill=0)
    d.polygon([(50 * e, 42 * e), (45.5 * e, 51 * e), (54.5 * e, 51 * e)], fill=0)
    for x in (43.5, 50, 56.5):
        d.line([x * e, 58 * e, x * e, 68 * e], fill=0, width=max(1, int(1.8 * e)))
    return np.asarray(im, np.float32) / 255


def plaque(txt, w=128, h=64, S=6, taille=0.46, graine=5):
    """Plaque de laiton brossé, lettres gravées en noir, vis aux coins. Rend la couleur et le masque des lettres."""
    W, H = w * S, h * S
    a = P.brosse(H, W, graine, P.LAITON, 0.60, 0.035)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = P.d_rect(xx, yy, W / 2, H / 2, W - 9 * S, H - 9 * S, 2 * S)
    a = P.meler(a, (0.16, 0.085, 0.03), P.trait(d, 0.9 * S, 1.2) * 0.85)
    m = np.zeros((H, W), np.float32)
    cap = taille * H
    f = P.police(P.OSWALD, 100)
    b = f.getbbox("H")
    larg = f.getlength(txt) * cap / (b[3] - b[1])
    k = min(1, (W * 0.80) / larg)
    m = P.texte(m, txt, W / 2, H / 2, cap * k, P.OSWALD)
    a = np.clip(a + 0.35 * np.roll(m, S // 2, 0)[..., None] * (1 - m)[..., None], 0, 1)
    a = P.meler(a, (0.085, 0.050, 0.028), m)
    for x in (6.2, w - 6.2):
        a = P.vis(a, x * S, H / 2, 2.0 * S, angle=30 if x < 20 else 70)
    a = P.biseau(a, 1.6 * S, 0.5, 0.5)
    return a, m
