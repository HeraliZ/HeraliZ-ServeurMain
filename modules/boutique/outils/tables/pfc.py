"""Atlas du pierre-feuille-ciseaux : feutre rond à filets dorés, tapis de sol A et B, tableau de verre noir, pierre, feuille, acier.
Zones : les constantes R_* de RpsDesign.java."""
import math

import numpy as np

import communs as C
import peinture as P

R_TOP = (0, 0, 512, 512)
R_MAT_A = (512, 0, 256, 256)
R_MAT_B = (768, 0, 256, 256)
R_BOARD = (512, 256, 512, 256)
R_PAPER = (0, 512, 256, 256)
R_STONE = (256, 512, 256, 256)
R_WOOD = (512, 512, 256, 128)
R_CUIR = (768, 512, 256, 128)
R_LAITON = (512, 640, 128, 128)
R_TUBE = (640, 640, 128, 128)
R_STEEL = (768, 640, 128, 128)
R_HANDLE = (896, 640, 64, 64)
R_DARK = (960, 640, 64, 64)
R_LED = (896, 704, 64, 64)
R_GLASS = (960, 704, 64, 64)
R_FLAME = (0, 768, 128, 128)
R_PLINTHE = (128, 768, 128, 128)

RAYON = 6.7   # rayon du feutre (px du modèle) : le bord de la tuile


def dessus():
    n = 1536
    K = n / (2 * RAYON)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    X, Z = (xx + 0.5) / K - RAYON, (yy + 0.5) / K - RAYON
    aa = 1.6 / K
    r = np.hypot(X, Z)
    a = C.feutre(n, n, 101, P.FEUTRE, 2.6)
    or_ = np.zeros((n, n), np.float32)
    for q, l in ((3.95, 0.045), (4.18, 0.12), (5.52, 0.12), (5.72, 0.045)):
        or_ = np.maximum(or_, P.trait(r - q, l, aa))
    # les trois mots du jeu entre les deux filets, un losange entre chaque
    for k, mot in enumerate(("FEUILLE", "CISEAUX", "PIERRE")):
        or_ = P.texte_arc(or_, mot, n / 2, n / 2, 4.85 * K, 4.85 * K, 90 - 120 * (k - 1), 0.62 * K, P.OSWALD, 0.24 * K)
        t = math.radians(90 - 120 * (k - 1) + 60)
        or_ = P.poser_symbole(or_, "carreau", n / 2 + 4.85 * K * math.cos(t), n / 2 + 4.85 * K * math.sin(t), 0.36 * K, 90 + math.degrees(t))
    # rose des vents discrète au centre : quatre grandes pointes, quatre petites
    for q, lg, lr in ((0, 1.85, 0.30), (45, 1.15, 0.22)):
        c, e = math.cos(math.radians(q)), math.sin(math.radians(q))
        u, v = X * c + Z * e, -X * e + Z * c
        for w1, w2 in ((u, v), (v, u)):
            or_ = np.maximum(or_, 0.45 * P.plein(np.abs(w1) / lg + np.abs(w2) / lr - 1, 0.05))
    or_ = np.maximum(or_, 0.7 * P.trait(r - 2.05, 0.045, aa))
    tein = np.clip(0.62 + 0.05 * P.grain(n, n, 3, 1.0), 0, 1)
    a = P.meler(a, P.rampe(tein, P.LAITON), or_ * 0.94)
    k = 0.80 + 0.42 * np.exp(-(((X - 2.4) / 5.2) ** 2 + ((Z + 1.6) / 5.2) ** 2))
    k = k * (1 - 0.55 * P.lisse(5.3, 6.4, r))
    a = a * k[..., None]
    return np.clip(a, 0, 1)


def tapis(lettre, rgb):
    """Tapis de sol d'un joueur : laine de couleur franche, double filet doré, lettre dorée."""
    n = 768
    K = n / 10
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    X, Y = (xx + 0.5) / K, (yy + 0.5) / K
    aa = 1.6 / K
    a = P.plat(n, n, rgb) * (1 + 0.10 * P.grain(n, n, 5, 1.6) + 0.14 * (P.bruit(n, n, 200, 6, 3) - 0.5))[..., None]
    d = P.d_rect(X, Y, 5, 5, 10, 10, 0.05)
    or_ = np.maximum(P.trait(d + 0.75, 0.24, aa), P.trait(d + 1.18, 0.08, aa))
    q = P.d_rect(X, Y, 5, 5, 10, 10, 0) + 0.32
    or_ = np.maximum(or_, 0.75 * (P.trait(q, 0.16, aa) * (((X + Y) * 1.6) % 1 < 0.5)))
    r = np.hypot(X - 5, Y - 5)
    or_ = np.maximum(or_, P.trait(r - 2.75, 0.13, aa))
    or_ = np.maximum(or_, P.trait(r - 2.42, 0.05, aa))
    or_ = P.texte(or_, lettre, 5 * K, 5 * K, 2.35 * K, P.OSWALD)
    for sx in (-1, 1):
        for sy in (-1, 1):
            or_ = P.poser_symbole(or_, "carreau", (5 + sx * 3.05) * K, (5 + sy * 3.05) * K, 0.30 * K)
    a = P.meler(a, P.rampe(np.clip(0.60 + 0.07 * P.grain(n, n, 8, 1.4), 0, 1), P.LAITON), or_ * 0.92)
    return np.clip(a, 0, 1)


def tableau():
    """Tableau des scores : verre noir, filet doré, le milieu à peine marqué."""
    w, h, K = 12.8, 8.0, 100
    W, H = int(w * K), int(h * K)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = (xx + 0.5) / K, (yy + 0.5) / K
    aa = 1.5 / K
    k = np.exp(-(((X - w / 2) / 6.4) ** 2 + ((Y - 3.4) / 4.0) ** 2))
    a = P.plat(H, W, (0.022, 0.024, 0.030)) + k[..., None] * np.asarray((0.034, 0.026, 0.018), np.float32)
    d = P.d_rect(X, Y, w / 2, h / 2, w, h, 0.1)
    a = P.meler(a, (0.80, 0.63, 0.31), P.trait(d + 0.30, 0.05, aa) * 0.85)
    return np.clip(a, 0, 1), np.clip(k[..., None] * np.asarray((0.030, 0.022, 0.012), np.float32), 0, 1)


def feuille():
    """Feuille de papier propre : lignes pâles, marge rouge, plis doux."""
    n = 768
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xx + 0.5) / n, (yy + 0.5) / n
    b = P.bruit(n, n, 260, 12, 4)
    gx, gy = np.gradient(b, axis=1) * n / 60, np.gradient(b, axis=0) * n / 60
    a = P.plat(n, n, (0.955, 0.940, 0.895)) * (1 + np.clip(-gx * 0.05 - gy * 0.07, -0.10, 0.07))[..., None]
    l = np.abs((y * 14 + 0.5) % 1 - 0.5) / 14
    a = P.meler(a, (0.55, 0.67, 0.80), np.clip(1 - np.abs(l) / 0.0022, 0, 1) * (y > 0.10) * 0.75)
    a = P.meler(a, (0.80, 0.32, 0.30), np.clip(1 - np.abs(x - 0.155) / 0.0028, 0, 1) * 0.8)
    e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    return np.clip(a * (0.86 + 0.14 * P.lisse(0, 0.03, e))[..., None], 0, 1)


def pierre():
    n = 512
    g = P.photo("Rock050", n, n, 0, 0, 1024)
    if g is None:
        g = P.bruit(n, n, 60, 4, 5)
    g = (g - g.mean()) / max(1e-6, g.std())
    t = np.clip(0.52 + 0.17 * g, 0, 1)
    return P.rampe(t, [(0, (0.17, 0.165, 0.16)), (0.5, (0.47, 0.46, 0.44)), (1, (0.80, 0.785, 0.75))])


def peindre(dossier):
    at = P.Atlas()
    at.poser(R_TOP, dessus())
    at.poser(R_MAT_A, tapis("A", (0.40, 0.050, 0.060)))
    at.poser(R_MAT_B, tapis("B", (0.050, 0.115, 0.270)))
    a, g = tableau()
    at.poser(R_BOARD, a)
    at.lueur(R_BOARD, g)
    at.poser(R_PAPER, feuille())
    at.poser(R_STONE, pierre())
    at.poser(R_WOOD, P.bois(384, 768, 1, P.ACAJOU, "Wood076", 900, contraste=1.1))
    at.poser(R_CUIR, C.cuir_rail(graine=17))
    at.poser(R_LAITON, C.laiton_plat())
    at.poser(R_TUBE, C.laiton_tube())
    at.poser(R_STEEL, P.brosse(256, 256, 14, P.ACIER, 0.80, 0.03))
    n = 128
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    h = P.plat(n, n, (0.78, 0.060, 0.055)) * (1.10 - 0.30 * yy / n)[..., None]
    at.poser(R_HANDLE, np.clip(h, 0, 1))
    at.poser(R_DARK, P.plat(64, 64, (0.035, 0.034, 0.038)))
    at.poser(R_LED, P.plat(64, 64, (1, 1, 1)))
    at.lueur(R_LED, P.plat(64, 64, (1, 1, 1)))
    at.poser(R_GLASS, P.plat(64, 64, (0.90, 0.95, 1.0)))
    r = np.clip(np.hypot(xx + 0.5 - n / 2, yy + 0.5 - n / 2) / (n / 2), 0, 1)
    f = P.rampe(r, [(0, (1.0, 0.96, 0.72)), (0.45, (1.0, 0.76, 0.30)), (1, (0.98, 0.45, 0.10))])
    at.poser(R_FLAME, f)
    at.lueur(R_FLAME, f * np.asarray((1.0, 0.85, 0.7), np.float32))
    at.poser(R_PLINTHE, P.peinture(256, 256, (0.085, 0.090, 0.095), 17))
    at.ecrire(dossier, "pierre_feuille_ciseaux")


if __name__ == "__main__":
    import sys
    peindre(sys.argv[1])
