"""Atlas de la roulette : tapis de mise net (cases rouges et noires, filets dorés), numéros du cylindre, bois verni, cuir, laiton.
Zones : les constantes R_* de RouletteDesign.java."""
import math

import numpy as np

import communs as C
import peinture as P

R_LAYOUT = (0, 0, 1024, 512)
R_NUMEROS = (0, 512, 1007, 128)   # 38 cases de 53 x 64 : 0 à 36, puis 00, en deux rangées de 19
R_FEUTRE = (0, 640, 256, 256)
R_PANNEAU = (256, 640, 128, 128)
R_MARQUETERIE = (384, 640, 128, 128)
R_CUIR = (512, 640, 256, 128)
R_TUBE = (768, 640, 128, 128)
R_LAITON = (896, 640, 128, 128)
R_CUVE = (256, 768, 128, 128)
R_PISTE = (384, 768, 128, 128)
R_SIGN = (512, 768, 256, 64)
R_ECRAN = (768, 768, 128, 256)
R_WHITE = (512, 832, 64, 64)
R_DARK = (576, 832, 64, 64)
R_BALL = (640, 832, 64, 64)
R_BULB = (704, 832, 64, 64)
R_WOOD = (0, 896, 256, 128)
R_PLINTHE = (256, 896, 128, 128)
R_EMAIL = (384, 896, 64, 64)
R_ACIER = (448, 896, 64, 64)
R_ZERO, R_ZERO2, R_TRAIT = (512, 896, 64, 64), (576, 896, 64, 64), (512, 960, 128, 16)   # chiffres du tapis, trait
R_VERRE = (640, 896, 64, 64)

ROUGES = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
C_ROUGE, C_NOIR, C_VERT = (0.62, 0.055, 0.060), (0.055, 0.056, 0.064), (0.045, 0.40, 0.19)
ZERO_W, CELL_W, ROW_H = 2.4, 1.6, 3.2
NUM_END = ZERO_W + 12 * CELL_W
LW, LD = 24.7, 21.0


def tapis():
    K = 80
    W, H = int(LW * K), int(LD * K)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Z = (xx + 0.5) / K, (yy + 0.5) / K
    a = C.feutre(H, W, 51, P.FEUTRE, K / 41.0)
    aa = 1.6 / K
    # motif ton sur ton sous le titre
    pas = 1.5
    u, v = (X - LW / 2) / pas, (Z - 16.9) / (pas * 0.86)
    fu, fv = np.abs((u + v) % 2 - 1), np.abs((u - v) % 2 - 1)
    m = np.maximum(P.trait(fu, 0.035, aa / pas * 1.6), P.trait(fv, 0.035, aa / pas * 1.6)) * (Z > 12.95)
    a = a * (1 - 0.15 * m)[..., None]
    or_ = np.zeros((H, W), np.float32)
    ivoire = np.zeros((H, W), np.float32)
    # cases des numéros
    for n in range(1, 37):
        col, row = (n - 1) // 3, 2 - (n - 1) % 3
        cx, cz = ZERO_W + (col + 0.5) * CELL_W, (row + 0.5) * ROW_H
        d = P.d_rect(X, Z, cx, cz, CELL_W - 0.17, ROW_H - 0.17, 0.16)
        c = np.asarray(C_ROUGE if n in ROUGES else C_NOIR, np.float32)
        bombe = 1.14 - 0.30 * ((Z - cz) / ROW_H + 0.5)
        rgb = c * bombe[..., None]
        a = P.meler(a, rgb, P.plein(d, aa))
        or_ = np.maximum(or_, 0.85 * P.trait(d + 0.135, 0.030, aa))
        ivoire = P.texte(ivoire, str(n), cx * K, cz * K, (1.15 if n < 10 else 0.98) * K, P.OSWALD)
    # case du zéro : fond vert vif (le chiffre est posé par le jeu : 0, ou 0 et 00)
    d = P.d_rect(X, Z, ZERO_W / 2 + 0.05, 1.5 * ROW_H, ZERO_W - 0.27, 3 * ROW_H - 0.17, 0.75)
    a = P.meler(a, np.asarray(C_VERT, np.float32) * (1.12 - 0.26 * Z / 9.6)[..., None], P.plein(d, aa))
    or_ = np.maximum(or_, 0.85 * P.trait(d + 0.135, 0.030, aa))
    # colonnes 2:1 et douzaines
    for r in range(3):
        cx, cz = (NUM_END + LW) / 2 - 0.02, (r + 0.5) * ROW_H
        ivoire = P.texte(ivoire, "2:1", cx * K, cz * K, 1.05 * K, P.OSWALD, espace=0.05 * K)
        or_ = np.maximum(or_, 0.75 * P.trait(P.d_rect(X, Z, cx, cz, LW - NUM_END - 0.42, ROW_H - 0.42, 0.2), 0.035, aa))
    for k, s in enumerate(("1 - 12", "13 - 24", "25 - 36")):
        cx, cz = ZERO_W + (k + 0.5) * 4 * CELL_W, 11.1
        ivoire = P.texte(ivoire, s, cx * K, cz * K, 1.0 * K, P.OSWALD, espace=0.06 * K)
        or_ = np.maximum(or_, 0.75 * P.trait(P.d_rect(X, Z, cx, cz, 4 * CELL_W - 0.42, 3.0 - 0.42, 0.2), 0.035, aa))
    # filets du quadrillage
    def seg(d, dans):
        return P.trait(d, 0.085, aa) * dans
    for r in range(4):
        x0 = ZERO_W if r in (1, 2) else 0.75
        or_ = np.maximum(or_, seg(Z - min(max(r * ROW_H, 0.045), 9.6), (X > x0) & (X < LW)))
    for c in range(13):
        or_ = np.maximum(or_, seg(X - (ZERO_W + c * CELL_W), Z < (12.6 if c % 4 == 0 else 9.6)))
    or_ = np.maximum(or_, seg(X - (LW - 0.045), Z < 9.6))
    or_ = np.maximum(or_, seg(Z - 12.6, (X > ZERO_W - 0.04) & (X < NUM_END + 0.04)))
    d = P.d_rect(X, Z, ZERO_W / 2 + 0.05 + 2, 1.5 * ROW_H, ZERO_W + 4 - 0.1, 3 * ROW_H - 0.05, 0.8)
    or_ = np.maximum(or_, seg(d, X < 1.4))
    # titre et ornements
    cx = LW / 2
    or_ = P.texte(or_, "ROULETTE", cx * K, 16.05 * K, 1.75 * K, P.OSWALD, espace=0.55 * K)
    or_ = np.maximum(or_, 0.92 * P.texte(np.zeros_like(or_), "CASINO DU BUNKER", cx * K, 18.55 * K, 0.60 * K, P.OSWALD, espace=0.30 * K))
    for s in (-1, 1):
        # filet effilé et losanges de chaque côté du titre
        dx = (X - cx) * s
        eff = P.lisse(11.6, 7.2, dx) * (dx > 6.6)
        or_ = np.maximum(or_, np.clip(0.5 + (0.055 * np.where(eff > 0, eff, 0) - np.abs(Z - 16.05)) / aa, 0, 1) * (dx > 6.9) * (dx < 11.6))
        or_ = P.poser_symbole(or_, "carreau", (cx + s * 6.45) * K, 16.05 * K, 0.34 * K)
        for q, nom in ((0, "pique"), (1, "coeur"), (2, "trefle"), (3, "carreau")):
            or_ = np.maximum(or_, 0.8 * P.poser_symbole(np.zeros_like(or_), nom, (cx + s * (7.7 + 1.05 * q)) * K, 18.55 * K, 0.30 * K))
    # bordure de la nappe
    d = -P.d_rect(X, Z, LW / 2, LD / 2, LW, LD, 0.1)
    bas = Z > 13.4
    or_ = np.maximum(or_, P.trait(d - 0.55, 0.10, aa) * bas)
    or_ = np.maximum(or_, P.trait(d - 0.85, 0.040, aa) * bas)
    or_ = np.maximum(or_, P.trait(Z - 13.45, 0.10, aa) * ((X > 0.55) & (X < LW - 0.55)))
    or_ = np.maximum(or_, P.trait(Z - 13.75, 0.040, aa) * ((X > 0.85) & (X < LW - 0.85)))
    # relief : ombre légère des lettres claires, puis encres
    om = np.roll(np.maximum(ivoire, or_ * 0.6), 3, 0)
    a = a * (1 - 0.40 * om)[..., None]
    tein = 0.63 + 0.05 * P.grain(H, W, 61, 1.0) + 0.10 * (P.bruit(H, W, 300, 62, 2) - 0.5)
    a = P.meler(a, P.rampe(np.clip(tein, 0, 1), P.LAITON), np.clip(or_, 0, 1) * 0.95)
    a = P.meler(a, (0.965, 0.945, 0.885), ivoire)
    # lumière douce, plus chaude au milieu ; trame du feutre par-dessus les encres
    k = 0.88 + 0.22 * np.exp(-(((X - 12) / 13) ** 2 + ((Z - 8) / 10) ** 2))
    e = np.minimum(np.minimum(X, LW - X), np.minimum(Z, LD - Z))
    k = 0.86 + (k - 0.86) * P.lisse(0.0, 1.6, e)      # au bord : exactement la teinte du feutre de la table
    fib = 1 + 0.030 * P.grain(H, W, 63, K / 41.0 * 0.6)
    a = a * (k * fib)[..., None]
    return np.clip(a, 0, 1)


def numero(txt, rgb, h=64, w=53, S=8):
    """Case du cylindre : le numéro se lit depuis l'extérieur de la roue (haut de la case = côté du moyeu)."""
    H, W = h * S, w * S
    yy = ((np.arange(H, dtype=np.float32) + 0.5) / H)[:, None]
    a = P.plat(H, W, rgb) * (1.20 - 0.34 * yy)[..., None]
    c = P.texte(np.zeros((H, W), np.float32), txt, W / 2, H * 0.50, H * (0.52 if len(txt) < 2 else 0.47), P.OSWALD, espace=-1.0 * S if len(txt) > 1 else 0)
    a = a * (1 - 0.5 * np.roll(c, S, 0))[..., None]
    return np.clip(P.meler(a, (0.97, 0.95, 0.90), c), 0, 1)


def cone(n=128, S=4):
    """Cône du cylindre : marqueterie en soleil (un huitième de tour, replié en miroir), filets de laiton ; v = 0 en haut."""
    N = n * S
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    u, v = (xx + 0.5) / N, (yy + 0.5) / N
    sombre = P.bois(N, N, 7, P.ACAJOU, "Wood076", 500, vertical=True) * 0.80
    clair = P.bois(N, N, 8, [(0, (0.24, 0.12, 0.05)), (0.45, (0.50, 0.28, 0.12)), (1, (0.80, 0.52, 0.26))], "Wood060", 480, vertical=True)
    # pointe claire : large au milieu, fine au bord
    t = np.clip(v / 0.985, 0, 1) ** 0.88
    larg = 0.54 * np.clip(4 * t * (1 - t), 0, 1) ** 1.35
    d = np.abs(u) - larg
    a = P.meler(sombre, clair, P.plein(d, 2.0 / N))
    f = P.trait(d, 0.030, 2.0 / N) * (larg > 0.02)
    f = np.maximum(f, P.trait(v - 0.90, 0.022, 2.0 / N))
    a = P.meler(a, P.rampe(np.clip(0.66 + 0.2 * np.cos(u * 5), 0, 1), P.LAITON), f)
    k = 0.92 + 0.42 * np.exp(-((u - 0.55) / 0.18) ** 2)
    return np.clip(a * k[..., None], 0, 1)


def cuve(n=128, S=3):
    """Bois verni de la cuvette : v = 0 au bord intérieur, 1 en bas de la pente ; reflets de vernis."""
    a = C.bois_tour(n, n, 9, P.ACAJOU, S, ((0.20, 0.16, 0.42), (0.78, 0.06, 0.22)))
    v = ((np.arange(n * S, dtype=np.float32) + 0.5) / (n * S))[:, None]
    return np.clip(a * (1.12 - 0.35 * v)[..., None], 0, 1)


def zero(txt, n=64, S=8):
    """Chiffre ivoire du tapis, transparent autour. Rend la couleur et la transparence."""
    N = n * S
    c = P.texte(np.zeros((N, N), np.float32), txt, N / 2, N / 2, N * 0.50, P.OSWALD, espace=0.02 * N if len(txt) > 1 else 0)
    return P.plat(n, n, (0.965, 0.945, 0.885)), c


def peindre(dossier):
    at = P.Atlas()
    at.poser(R_LAYOUT, tapis())
    for n in range(38):
        txt = "00" if n == 37 else str(n)
        rgb = C_VERT if n in (0, 37) else C_ROUGE if n in ROUGES else C_NOIR
        at.poser((R_NUMEROS[0] + (n % 19) * 53, R_NUMEROS[1] + (n // 19) * 64, 53, 64), numero(txt, rgb))
    f = C.raccord(C.feutre(512, 512, 71, np.asarray(P.FEUTRE) * 0.86, 2.0), 60)
    at.poser(R_FEUTRE, f)
    at.poser(R_PANNEAU, C.panneau())
    at.poser(R_MARQUETERIE, cone())
    at.poser(R_CUIR, C.cuir_rail(clous=True, graine=13))
    at.poser(R_TUBE, C.laiton_tube())
    at.poser(R_LAITON, C.laiton_plat())
    at.poser(R_CUVE, cuve())
    piste = C.bois_tour(128, 128, 12, [(0, (0.03, 0.017, 0.011)), (0.5, (0.10, 0.050, 0.028)), (1, (0.24, 0.13, 0.075))], 3, ((0.2, 0.2, 0.34), (0.8, 0.07, 0.2)))
    at.poser(R_PISTE, piste)
    pl, m = C.plaque("ROULETTE", 144, 64, 6, 0.40)
    at.poser(R_SIGN, pl)
    at.poser(R_ECRAN, C.ecran(128, 256))
    at.poser(R_WHITE, P.plat(64, 64, (1, 1, 1)))
    at.poser(R_DARK, P.plat(64, 64, (0.035, 0.034, 0.038)))
    yy, xx = np.mgrid[0:64, 0:64].astype(np.float32)
    b = P.plat(64, 64, (0.94, 0.925, 0.88)) * (1.05 - 0.30 * yy / 64)[..., None]
    b = b + 0.35 * np.exp(-(((xx - 22) / 7) ** 2 + ((yy - 14) / 6) ** 2))[..., None]
    at.poser(R_BALL, np.clip(b, 0, 1))
    amp, lueur = P.ampoule(64)
    at.poser(R_BULB, amp)
    at.poser(R_WOOD, P.bois(384, 768, 1, P.ACAJOU, "Wood076", 900, contraste=1.1))
    at.poser(R_PLINTHE, P.peinture(256, 256, (0.085, 0.090, 0.095), 17))
    at.poser(R_EMAIL, C.email())
    at.poser(R_ACIER, P.brosse(128, 128, 14, P.ACIER, 0.52, 0.04))
    at.poser(R_ZERO, *zero("0"))
    at.poser(R_ZERO2, *zero("00"))
    at.poser(R_TRAIT, P.plat(16, 128, (0.80, 0.62, 0.30)))
    v = P.plat(64, 64, (0.80, 0.90, 0.95))
    at.poser(R_VERRE, v)
    at.lueur(R_BULB, lueur)
    at.lueur(R_SIGN, P.meler(P.plat(m.shape[0], m.shape[1], (0, 0, 0)), (0.20, 0.13, 0.05), 1 - m) * 0.9)
    at.lueur(R_WHITE, P.plat(64, 64, (1, 1, 1)))
    at.ecrire(dossier, "roulette")


if __name__ == "__main__":
    import sys
    peindre(sys.argv[1])
