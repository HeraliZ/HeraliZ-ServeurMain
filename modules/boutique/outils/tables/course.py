"""Atlas de la course de chevaux : gazon tondu à bandes, lignes nettes, bandeau de mise, enseigne émaillée, robes et casaques.
Zones : les constantes R_* de RaceDesign.java."""
import math

import numpy as np

import communs as C
import peinture as P

R_TURF = (0, 0, 1024, 448)
R_LEDGE = (0, 448, 1024, 80)
R_SIGN = (0, 528, 512, 64)
R_SCREEN = (512, 528, 256, 128)
R_PANNEAU = (768, 528, 128, 128)
R_HORSE = (896, 528, 128, 128)
R_WOOD = (0, 592, 256, 128)
R_PLINTHE = (256, 592, 256, 64)
R_LAITON = (0, 720, 128, 128)
R_TUBE = (128, 720, 128, 128)
R_WHITE = (256, 656, 128, 128)
R_CHECK = (384, 656, 128, 128)
R_SILK = (640, 656, 64, 64)
R_MANE = (704, 656, 64, 64)
R_BULB = (640, 720, 64, 64)
R_EMAIL = (704, 720, 64, 64)
R_PEAU = (768, 656, 64, 64)
R_DARK = (832, 656, 64, 64)
R_BOTTE = (768, 720, 64, 64)

# repères du modèle (px)
TX0, TX1, Z0, Z1 = -12.8, 28.8, -8.0, 10.0
START, FINISH, LANE, N = -9.5, 26.0, 3.6, 5
LX0, LX1, LZ0, LZ1 = -13.0, 29.0, 11.2, 14.4
COULEURS = [(0.91, 0.196, 0.235), (0.247, 0.549, 0.91), (0.949, 0.698, 0.20), (0.31, 0.765, 0.416), (0.706, 0.357, 0.91)]


def gazon():
    K = 48
    W, H = int((TX1 - TX0) * K), int((Z1 - Z0) * K)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Z = (xx + 0.5) / K + TX0, (yy + 0.5) / K + Z0
    aa = 1.5 / K
    # bandes de tonte alternées, un peu de biais d'un couloir à l'autre
    b = ((X - START) / 5.92) % 1
    m = np.clip((np.abs(b - 0.5) - 0.25) * 60, -1, 1) * 0.5 + 0.5
    base = P.meler(P.plat(H, W, (0.105, 0.335, 0.105)), (0.165, 0.430, 0.140), m)
    brin = 0.6 * P.grain(H, W, 3, 0.9) + 0.4 * P.grain(H, W, 4, 1.8)
    a = base * (1 + 0.085 * brin + 0.16 * (P.bruit(H, W, 200, 5, 3) - 0.5))[..., None]
    # ombre douce de chaque côté des lices
    d = np.abs(((Z - Z0) / LANE + 0.5) % 1 - 0.5) * LANE
    a = a * (1 - 0.34 * np.exp(-(d / 0.34) ** 2))[..., None]
    blanc = np.zeros((H, W), np.float32)
    blanc = np.maximum(blanc, P.trait(X - (START + 1.75), 0.16, aa))
    for k in range(1, 4):
        x = START + 1.75 + (FINISH - START - 1.75) * k / 4
        blanc = np.maximum(blanc, 0.75 * P.trait(X - x, 0.07, aa) * ((Z * 2.2) % 1 < 0.55))
    a = P.meler(a, (0.93, 0.94, 0.90), blanc * 0.92)
    # pastille du couloir : numéro de la couleur du jockey
    for i in range(N):
        cz = -6.2 + i * LANE
        cx = START - 2.3
        r = np.hypot(X - cx, Z - cz)
        a = P.meler(a, np.asarray(COULEURS[i]) * 0.92, P.plein(r - 0.80, aa))
        a = P.meler(a, (0.97, 0.96, 0.92), P.trait(r - 0.80, 0.12, aa))
        t = P.texte(np.zeros((H, W), np.float32), str(i + 1), (cx - TX0) * K, (cz - Z0) * K, 0.86 * K, P.OSWALD)
        a = P.meler(a, (0.99, 0.985, 0.96), t)
    # bordure, plus sombre contre le cadre
    e = np.minimum(np.minimum(X - TX0, TX1 - X), np.minimum(Z - Z0, Z1 - Z))
    a = a * (0.62 + 0.38 * P.lisse(0, 1.1, e))[..., None]
    k = 0.92 + 0.20 * np.exp(-(((X - 8) / 17) ** 2 + ((Z - 0) / 8) ** 2))
    return np.clip(a * k[..., None], 0, 1)


def bandeau():
    """Bandeau de mise : feutre vert sombre, une case à la couleur de chaque cheval, son numéro, l'emplacement du jeton."""
    K = 60
    W, H = int((LX1 - LX0) * K), int((LZ1 - LZ0) * K)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Z = (xx + 0.5) / K + LX0, (yy + 0.5) / K + LZ0
    aa = 1.5 / K
    a = C.feutre(H, W, 81, np.asarray(P.FEUTRE) * 0.80, 2.4)
    or_ = np.zeros((H, W), np.float32)
    for i in range(N):
        cx, cz = -9 + i * 8.2, 12.8
        c = np.asarray(COULEURS[i], np.float32)
        d = P.d_rect(X, Z, cx, cz, 7.7, 2.62, 0.35)
        a = P.meler(a, c * 0.30 + np.asarray(P.FEUTRE) * 0.35, P.plein(d, aa) * 0.85)
        a = P.meler(a, c * 0.95, P.plein(np.abs(d + 0.12) - 0.12, aa))
        or_ = np.maximum(or_, 0.8 * P.trait(d + 0.38, 0.045, aa))
        # numéro sur fond de couleur
        q = P.d_rect(X, Z, cx - 2.85, cz, 1.75, 2.1, 0.3)
        a = P.meler(a, c * 0.95, P.plein(q, aa))
        t = P.texte(np.zeros((H, W), np.float32), str(i + 1), (cx - 2.85 - LX0) * K, (cz - LZ0) * K, 1.42 * K, P.OSWALD)
        a = a * (1 - 0.35 * np.roll(t, 4, 0))[..., None]
        a = P.meler(a, (0.99, 0.985, 0.955), t)
        r = np.hypot(X - cx, Z - cz)
        or_ = np.maximum(or_, 0.75 * P.trait(r - 0.92, 0.07, aa))
        or_ = np.maximum(or_, 0.45 * P.trait(r - 0.74, 0.035, aa))
        # fer à cheval, à droite de la case
        u, v = (X - (cx + 2.75)) / 0.62, (Z - cz + 0.05) / 0.72
        rr = np.hypot(u, v * 0.92)
        fer = np.clip((0.23 - np.abs(rr - 0.80)) / 0.03 * 0.5 + 0.5, 0, 1) * (~((np.abs(u) < 0.42) & (v > 0.2)))
        or_ = np.maximum(or_, 0.75 * fer)
    a = P.meler(a, P.rampe(np.clip(0.62 + 0.05 * P.grain(H, W, 7, 1.0), 0, 1), P.LAITON), or_)
    return np.clip(a, 0, 1)


def enseigne(w=24.8, h=3.0, K=80):
    """Enseigne : émail vert profond, lettres dorées, filets, fers à cheval."""
    W, H = int(w * K), int(h * K)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = (xx + 0.5) / K, (yy + 0.5) / K
    aa = 1.5 / K
    a = P.plat(H, W, (0.035, 0.185, 0.115)) * (1.22 - 0.42 * Y / h)[..., None]
    d = P.d_rect(X, Y, w / 2, h / 2, w, h, 0.15)
    or_ = P.plein(np.abs(d + 0.16) - 0.11, aa)
    or_ = np.maximum(or_, P.trait(d + 0.42, 0.045, aa))
    or_ = np.maximum(or_, P.texte(np.zeros((H, W), np.float32), "COURSE DE CHEVAUX", w / 2 * K, 1.50 * K, 1.24 * K, P.OSWALD, espace=0.20 * K))
    for s in (-1, 1):
        cx = w / 2 + s * 10.6
        u, v = (X - cx) / 0.72, (Y - 1.46) / 0.84
        rr = np.hypot(u, v * 0.92)
        fer = np.clip((0.22 - np.abs(rr - 0.80)) / 0.03 * 0.5 + 0.5, 0, 1) * (~((np.abs(u) < 0.42) & (v > 0.2)))
        or_ = np.maximum(or_, fer)
        or_ = P.poser_symbole(or_, "carreau", (w / 2 + s * 8.9) * K, 1.5 * K, 0.22 * K)
    a = P.relief_or(a, or_, 2.0)
    a = a + (0.06 * np.exp(-(((X * 0.10 + Y) - 1.6) / 0.22) ** 2) * (1 - or_))[..., None]
    return np.clip(a, 0, 1), or_


def ecran(w=256, h=128, S=3):
    """Écran des cotes : vert presque noir, plus clair au centre, lignes de séparation fines."""
    H, Wd = h * S, w * S
    yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32)
    x, y = (xx + 0.5) / Wd, (yy + 0.5) / H
    k = np.exp(-(((x - 0.5) / 0.55) ** 2 + ((y - 0.45) / 0.60) ** 2))
    a = P.plat(H, Wd, (0.012, 0.040, 0.030)) + k[..., None] * np.asarray((0.010, 0.060, 0.042), np.float32)
    # une ligne entre deux chevaux (hauteurs de l'écran : 9,6 px, premier cheval à 8,6)
    for i in range(6):
        yl = (11.4 - (8.6 + 0.75 - 1.5 * i)) / 9.6
        a = a + (0.030 * np.clip(1 - np.abs(y - yl) / 0.004, 0, 1) * (np.abs(x - 0.5) < 0.47))[..., None] * np.asarray((0.8, 1, 0.85), np.float32)
    return np.clip(a, 0, 1), np.clip(k[..., None] * np.asarray((0.010, 0.085, 0.060), np.float32), 0, 1)


def robe(n=128, S=3):
    """Robe du cheval (blanche : le jeu la teinte) : u = tour du corps (0 dessus), lumière sur le dos, ventre plus sombre."""
    N = n * S
    u = (np.arange(N, dtype=np.float32) + 0.5)[None, :] / N
    e = np.minimum(u, 1 - u)
    t = 0.86 - 0.46 * P.lisse(0.18, 0.46, e)
    for c, l, f in ((0.91, 0.05, 0.22), (0.09, 0.05, 0.22)):
        t = t + f * np.exp(-((u - c) / l) ** 2)
    a = P.plat(N, N, (1, 1, 1)) * np.clip(t, 0, 1.1)[..., None]
    poil = P.bruit(N, N, 26, 3, 3, 0.4, 3.0) - 0.5
    return np.clip(a * (1 + 0.10 * poil)[..., None], 0, 1)


def soie(n=64, S=4):
    """Casaque (blanche, teintée par le jeu) : satin, plis légers."""
    N = n * S
    a = P.plat(N, N, (0.94, 0.94, 0.94))
    return np.clip(a * (0.84 + 0.30 * P.bruit(N, N, 90, 8, 2, 0.6, 2.4))[..., None], 0, 1)


def peindre(dossier):
    at = P.Atlas()
    at.poser(R_TURF, gazon())
    at.poser(R_LEDGE, bandeau())
    e, m = enseigne()
    at.poser(R_SIGN, e)
    at.lueur(R_SIGN, P.meler(P.plat(m.shape[0], m.shape[1], (0.004, 0.02, 0.012)), (0.34, 0.25, 0.11), m))
    a, g = ecran()
    at.poser(R_SCREEN, a)
    at.lueur(R_SCREEN, g)
    at.poser(R_PANNEAU, C.panneau())
    at.poser(R_HORSE, robe())
    at.poser(R_WOOD, P.bois(384, 768, 1, P.ACAJOU, "Wood076", 900, contraste=1.1))
    at.poser(R_PLINTHE, P.peinture(192, 768, (0.085, 0.090, 0.095), 17))
    at.poser(R_LAITON, C.laiton_plat())
    at.poser(R_TUBE, C.laiton_tube())
    at.poser(R_WHITE, P.peinture(256, 256, (0.93, 0.925, 0.89), 6, 0.01))
    N = 512
    yy, xx = np.mgrid[0:N, 0:N] * 4 // N
    dam = P.plat(N, N, (0.94, 0.935, 0.90))
    dam[(yy + xx) % 2 == 0] = (0.055, 0.055, 0.062)
    at.poser(R_CHECK, dam)
    at.poser(R_SILK, soie())
    crin = P.plat(256, 256, (0.115, 0.080, 0.058)) * (0.78 + 0.45 * P.bruit(256, 256, 30, 5, 3, 0.3, 4))[..., None]
    at.poser(R_MANE, np.clip(crin, 0, 1))
    amp, lueur = P.ampoule(64)
    at.poser(R_BULB, amp)
    at.lueur(R_BULB, lueur)
    at.poser(R_EMAIL, C.email())
    at.poser(R_PEAU, P.plat(64, 64, (0.80, 0.59, 0.45)))
    at.poser(R_DARK, P.plat(64, 64, (0.035, 0.034, 0.038)))
    at.poser(R_BOTTE, P.plat(64, 64, (0.085, 0.060, 0.050)))
    at.ecrire(dossier, "course")


if __name__ == "__main__":
    import sys
    peindre(sys.argv[1])
