"""Atlas de la bataille navale : grille de tir (lettres et chiffres peints), plateau de mer, coques et ponts, acajou, laiton, cuir.
Zones : les constantes R_* de NavalDesign.java."""
import math

import numpy as np

import communs as C
import peinture as P

R_GRID = (0, 0, 512, 512)
R_BOARD = (512, 0, 512, 512)
R_WOOD = (0, 512, 256, 128)
R_PANNEAU = (256, 512, 128, 128)
R_CUIR = (384, 512, 128, 128)
R_LAITON = (512, 512, 128, 128)
R_TUBE = (640, 512, 128, 128)
R_FEUTRE = (768, 512, 128, 128)
R_PLINTHE = (896, 512, 128, 128)
R_COQUE = (0, 640, 128, 128)
R_PONT = (128, 640, 128, 128)
R_PEG_W = (256, 640, 64, 64)
R_PEG_R = (320, 640, 64, 64)
R_LAMP = (384, 640, 64, 64)
R_EMAIL = (448, 640, 64, 64)
R_DARK = (256, 704, 64, 64)
R_CARENE = (320, 704, 64, 64)
R_PARAVENT = (0, 768, 768, 256)
R_BOIS_FIN = (768, 768, 256, 256)

CELL, N, MARGE, BORD = 1.55, 8, 1.2, 0.2


def grille():
    """Grille verticale : marge à gauche et en haut pour les repères, 8 x 8 cases ; vue par le tireur."""
    cote = N * CELL + MARGE + BORD
    K = 1536 / cote
    n = 1536
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    X, Y = (xx + 0.5) / K, (yy + 0.5) / K
    aa = 1.6 / K
    a = P.plat(n, n, (0.050, 0.118, 0.205))
    k = np.exp(-(((X - cote / 2) / (cote * 0.62)) ** 2 + ((Y - cote / 2) / (cote * 0.62)) ** 2))
    a = a * (0.72 + 0.62 * k)[..., None]
    gx, gy = X - MARGE, Y - MARGE
    dans = (gx > -0.02) & (gx < N * CELL + 0.02) & (gy > -0.02) & (gy < N * CELL + 0.02)
    damier = ((np.floor(gx / CELL) + np.floor(gy / CELL)) % 2 == 0) & dans
    a = a * (1 + 0.13 * damier)[..., None]
    fx, fy = np.abs((gx / CELL + 0.5) % 1 - 0.5) * CELL, np.abs((gy / CELL + 0.5) % 1 - 0.5) * CELL
    li = np.maximum(P.trait(fx, 0.045, aa), P.trait(fy, 0.045, aa)) * dans
    a = P.meler(a, (0.45, 0.68, 0.86), li * 0.85)
    d = P.d_rect(X, Y, MARGE + N * CELL / 2, MARGE + N * CELL / 2, N * CELL, N * CELL, 0)
    a = P.meler(a, (0.84, 0.67, 0.34), P.trait(d, 0.10, aa))
    # trous des fiches : cœur sombre, œillet de laiton
    cx, cy = (gx / CELL % 1 - 0.5) * CELL, (gy / CELL % 1 - 0.5) * CELL
    r = np.hypot(cx, cy)
    a = P.meler(a, (0.80, 0.63, 0.31), P.trait(r - 0.215, 0.055, aa) * dans)
    a = P.meler(a, (0.006, 0.012, 0.020), P.plein(r - 0.19, aa) * dans)
    t = np.zeros((n, n), np.float32)
    for i in range(N):
        c = (MARGE + (i + 0.5) * CELL) * K
        t = P.texte(t, chr(65 + i), c, MARGE * 0.50 * K, 0.62 * K, P.OSWALD)
        t = P.texte(t, str(i + 1), MARGE * 0.48 * K, c, 0.62 * K, P.OSWALD)
    a = P.meler(a, (0.95, 0.90, 0.78), t)
    g = P.plat(n, n, (0.045, 0.095, 0.16)) * k[..., None] + P.plat(n, n, (0.40, 0.62, 0.80)) * li[..., None] + P.plat(n, n, (1.0, 0.94, 0.78)) * t[..., None]
    return np.clip(a, 0, 1), np.clip(g, 0, 1)


def mer():
    """Plateau du joueur : mer bleue, houle à peine marquée, quadrillage clair, œillets de laiton."""
    n = 1536
    cote = N * CELL
    K = n / cote
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    X, Y = (xx + 0.5) / K, (yy + 0.5) / K
    aa = 1.6 / K
    v = P.bruit(n, n, 210, 4, 4, 1.8, 0.8)
    h = 0.5 + 0.5 * np.sin((Y * 2.6 + v * 7.0) * 1.7)
    a = P.rampe(np.clip(0.30 + 0.32 * v + 0.16 * h, 0, 1), [(0, (0.020, 0.105, 0.185)), (0.5, (0.040, 0.205, 0.335)), (1, (0.120, 0.400, 0.560))])
    damier = (np.floor(X / CELL) + np.floor(Y / CELL)) % 2 == 0
    a = a * (1 + 0.09 * damier)[..., None]
    fx, fy = np.abs((X / CELL + 0.5) % 1 - 0.5) * CELL, np.abs((Y / CELL + 0.5) % 1 - 0.5) * CELL
    li = np.maximum(P.trait(fx, 0.050, aa), P.trait(fy, 0.050, aa))
    a = P.meler(a, (0.66, 0.86, 0.97), li * 0.72)
    r = np.hypot((X / CELL % 1 - 0.5) * CELL, (Y / CELL % 1 - 0.5) * CELL)
    a = P.meler(a, (0.80, 0.63, 0.31), P.trait(r - 0.215, 0.055, aa))
    a = P.meler(a, (0.006, 0.016, 0.026), P.plein(r - 0.19, aa))
    e = np.minimum(np.minimum(X, cote - X), np.minimum(Y, cote - Y))
    a = a * (0.68 + 0.32 * P.lisse(0, 0.7, e))[..., None]
    return np.clip(a, 0, 1), np.clip(P.plat(n, n, (0.10, 0.16, 0.20)) * li[..., None], 0, 1)


def paravent(w=14.8, h=4.4, K=104):
    """Bas du paravent : panneau d'acajou mouluré, plaque de laiton « BATAILLE NAVALE »."""
    W, H = int(w * K), int(h * K)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = (xx + 0.5) / K, (yy + 0.5) / K
    aa = 1.5 / K
    a = P.bois(H, W, 3, P.ACAJOU, "Wood076", 1000, contraste=1.05) * 1.25
    f = P.bois(H, W, 5, P.ACAJOU, "Wood060", 1000) * 1.45
    d = P.d_rect(X, Y, w / 2, h / 2 + 0.05, w - 1.3, h - 1.2, 0.05)
    a = P.meler(a, f, P.plein(d, aa))
    k = np.ones((H, W), np.float32)
    k = np.where(np.abs(d + 0.06) < 0.09, np.where(Y < h / 2, 0.40, 1.35), k)
    a = a * P.flouter(k, 3)[..., None]
    a = P.meler(a, (0.80, 0.63, 0.31), P.trait(d - 0.10, 0.05, aa) * 0.9)
    # plaque gravée
    q = P.d_rect(X, Y, w / 2, h / 2 + 0.05, 9.4, 1.6, 0.12)
    a = a * (1 - 0.5 * np.exp(-(np.maximum(q, 0) / 0.09) ** 2) * (q > 0))[..., None]
    lai = P.brosse(H, W, 5, P.LAITON, 0.76, 0.030)
    a = P.meler(a, lai, P.plein(q, aa))
    a = P.meler(a, (0.16, 0.085, 0.03), P.trait(q + 0.16, 0.035, aa) * 0.8)
    t = P.texte(np.zeros((H, W), np.float32), "BATAILLE NAVALE", w / 2 * K, (h / 2 + 0.05) * K, 0.66 * K, P.OSWALD, espace=0.10 * K)
    a = np.clip(a + 0.30 * (np.roll(t, 3, 0) * (1 - t))[..., None], 0, 1)
    a = P.meler(a, (0.085, 0.050, 0.028), t)
    for s in (-1, 1):
        a = P.vis(a, (w / 2 + s * 4.35) * K, (h / 2 + 0.05) * K, 0.13 * K)
    return np.clip(a, 0, 1)


def pont(n=128, S=3):
    """Pont de navire : lattes fines gris clair."""
    N2 = n * S
    x = (np.arange(N2, dtype=np.float32) + 0.5) / N2
    j = np.abs((x * 16) % 1 - 0.5) < 0.04
    a = P.peinture(N2, N2, (0.46, 0.44, 0.39), 5, 0.02)
    a[np.broadcast_to((np.abs((x * 16) % 1 - 0.5) > 0.45)[:, None], (N2, N2))] *= 0.62
    return a


def peindre(dossier):
    at = P.Atlas()
    a, g = grille()
    at.poser(R_GRID, a)
    at.lueur(R_GRID, g)
    a, g = mer()
    at.poser(R_BOARD, a)
    at.lueur(R_BOARD, g)
    at.poser(R_WOOD, P.bois(384, 768, 1, P.ACAJOU, "Wood076", 900, contraste=1.1))
    at.poser(R_PANNEAU, C.panneau())
    c, _ = P.cuir(384, 384, 15, (0.150, 0.066, 0.040), (0.46, 0.27, 0.185), 10)
    at.poser(R_CUIR, np.clip(c * 1.25, 0, 1))
    at.poser(R_LAITON, C.laiton_plat())
    at.poser(R_TUBE, C.laiton_tube())
    at.poser(R_FEUTRE, C.feutre(256, 256, 91, (0.030, 0.095, 0.165), 2.0))
    at.poser(R_PLINTHE, P.peinture(256, 256, (0.085, 0.090, 0.095), 17))
    co = P.peinture(384, 384, (0.52, 0.56, 0.60), 6, 0.02)
    at.poser(R_COQUE, co)
    at.poser(R_PONT, pont())
    yy = (np.arange(64, dtype=np.float32) / 64)[:, None, None]
    at.poser(R_PEG_W, np.clip(P.plat(64, 64, (0.96, 0.955, 0.93)) * (1.04 - 0.22 * yy), 0, 1))
    r = np.clip(P.plat(64, 64, (0.86, 0.075, 0.065)) * (1.08 - 0.35 * yy), 0, 1)
    at.poser(R_PEG_R, r)
    at.lueur(R_PEG_R, r * 0.62)
    amp, lueur = P.ampoule(64)
    at.poser(R_LAMP, amp)
    at.lueur(R_LAMP, lueur)
    at.poser(R_EMAIL, C.email())
    at.poser(R_DARK, P.plat(64, 64, (0.035, 0.034, 0.038)))
    at.poser(R_CARENE, P.plat(64, 64, (0.42, 0.075, 0.060)))
    at.poser(R_PARAVENT, paravent())
    at.poser(R_BOIS_FIN, C.raccord(np.clip(P.bois(640, 640, 2, P.ACAJOU, "Wood060", 760) * 1.25, 0, 1), 70))
    at.ecrire(dossier, "bataille_navale")


if __name__ == "__main__":
    import sys
    peindre(sys.argv[1])
