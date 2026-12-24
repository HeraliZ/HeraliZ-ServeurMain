"""Atlas du démineur : caisson laqué vert olive, dalles d'acier émaillé au « ? » net, sable fin, enseigne émaillée, écrans propres.
Zones : les constantes R_* de MinesDesign.java."""
import math

import numpy as np

import communs as C
import peinture as P

R_PANNEAU = (0, 0, 256, 256)
R_PLAQUE = (256, 0, 256, 128)      # plaque « DANGER MINES » du devant
R_WOOD = (256, 128, 256, 128)
R_PLATE = (512, 0, 256, 256)
R_TILE = (768, 0, 256, 256)
R_OPEN = (512, 256, 256, 256)
R_LAITON = (768, 256, 128, 128)
R_SAND = (896, 256, 128, 128)
R_GEM = (768, 384, 128, 128)
R_MINE = (896, 384, 128, 128)
R_TUBE = (0, 256, 128, 128)
R_ACIER = (128, 256, 128, 128)
R_PLINTHE = (256, 256, 256, 128)
R_AMMO_FACE = (0, 384, 256, 128)
R_AMMO = (256, 384, 128, 128)
R_EMAIL = (384, 384, 64, 64)
R_FLAG = (448, 384, 64, 64)
R_CABLE = (384, 448, 64, 64)
R_DARK = (448, 448, 64, 64)
R_SIGN = (0, 512, 512, 256)
R_HAZARD = (512, 512, 256, 128)
R_CASE = (768, 512, 128, 128)
R_SCREEN = (896, 512, 128, 128)
R_LED = (512, 640, 64, 64)
R_BULB = (640, 640, 64, 64)
R_GLASS = (512, 704, 128, 64)


def dalle():
    """Dalle fermée : tôle émaillée olive, bord biseauté, quatre vis de laiton, « ? » ivoire dans un cercle fin."""
    n, S = 256, 3
    N = n * S
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    x, y = (xx + 0.5) / N, (yy + 0.5) / N
    a = P.peinture(N, N, (0.165, 0.235, 0.115), 5, 0.012)
    d = -P.d_rect(x, y, 0.5, 0.5, 1, 1, 0.03)
    a = a * (1.16 - 0.30 * y)[..., None]
    # bord biseauté puis gorge
    haut, bas = np.minimum(y, 1 - y) == y, True
    lum = np.where((y < x) & (y < 1 - x), 1.45, np.where((1 - y < x) & (1 - y < 1 - x), 0.60, np.where(x < 0.5, 1.12, 0.82)))
    k = np.where(d < 0.050, lum, 1.0)
    k = np.where((d >= 0.050) & (d < 0.066), 0.45, k)
    k = np.where((d >= 0.066) & (d < 0.078), 2 - lum, k)
    a = a * P.flouter(k.astype(np.float32), 1.6)[..., None]
    f = P.trait(d - 0.098, 0.007, 1.5 / N)
    a = P.meler(a, (0.80, 0.63, 0.31), f * 0.85)
    # disque légèrement creux et anneau
    r = np.hypot(x - 0.5, y - 0.5)
    a = a * (1 - 0.20 * P.plein(r - 0.300, 0.01) + 0.10 * P.plein(r - 0.300, 0.01) * y)[..., None]
    a = P.meler(a, (0.80, 0.63, 0.31), P.trait(r - 0.302, 0.010, 1.5 / N) * 0.95)
    q = P.texte(np.zeros((N, N), np.float32), "?", N / 2, N * 0.505, N * 0.335, P.OSWALD)
    a = a * (1 - 0.55 * np.roll(np.roll(P.flouter(q, 3), 5, 0), 3, 1))[..., None]
    a = P.meler(a, (0.965, 0.935, 0.84), q)
    for cx in (0.145, 0.855):
        for cy in (0.145, 0.855):
            a = P.vis(a, cx * N, cy * N, 0.036 * N, angle=20 + 50 * (cx > 0.5) + 25 * (cy > 0.5))
    # éclat d'émail en diagonale
    t = (x + y)
    a = a + (0.050 * np.exp(-((t - 0.62) / 0.07) ** 2) * (d > 0.08))[..., None]
    g = P.meler(P.plat(N, N, (0, 0, 0)), (0.62, 0.56, 0.36), q) + (0.18 * P.trait(r - 0.302, 0.012, 2 / N))[..., None] * np.asarray((0.8, 0.63, 0.31), np.float32)
    return np.clip(a, 0, 1), np.clip(g, 0, 1)


def ouverte():
    """Dalle retournée : velours noir, anneau vert lumineux."""
    n, S = 256, 3
    N = n * S
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    x, y = (xx + 0.5) / N, (yy + 0.5) / N
    d = -P.d_rect(x, y, 0.5, 0.5, 1, 1, 0.03)
    a = P.plat(N, N, (0.052, 0.060, 0.058)) * (1 + 0.10 * P.grain(N, N, 9, 1.4))[..., None]
    r = np.hypot(x - 0.5, y - 0.5)
    a = a * (1.25 - 0.9 * r)[..., None]
    k = np.where(d < 0.055, np.where((y < x) & (y < 1 - x), 1.35, np.where((1 - y < x) & (1 - y < 1 - x), 0.62, 0.95)), 0)
    bord = P.brosse(N, N, 4, P.LAITON, 0.52, 0.03) * np.maximum(k, 0.01)[..., None]
    a = P.meler(a, bord, P.plein(d - 0.055, 1.5 / N))
    an = P.trait(r - 0.335, 0.030, 1.5 / N)
    a = P.meler(a, (0.24, 0.96, 0.63), an)
    g = P.plat(N, N, (0.16, 0.62, 0.41)) * np.clip(an + 0.35 * np.exp(-((r - 0.335) / 0.03) ** 2), 0, 1)[..., None]
    return np.clip(a, 0, 1), np.clip(g, 0, 1)


def enseigne(w=15.6, h=3.8, K=110):
    """Enseigne émaillée « LE DÉMINEUR » : crème, cadre rouge, triangle de danger."""
    W, H = int(w * K), int(h * K)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = (xx + 0.5) / K, (yy + 0.5) / K
    aa = 1.5 / K
    a = P.plat(H, W, (0.945, 0.915, 0.835)) * (1.03 - 0.10 * Y / h)[..., None]
    d = P.d_rect(X, Y, w / 2, h / 2, w, h, 0.18)
    a = P.meler(a, (0.70, 0.075, 0.065), P.plein(np.abs(d + 0.27) - 0.13, aa))
    a = P.meler(a, (0.70, 0.075, 0.065), P.trait(d + 0.54, 0.05, aa))
    # triangle de danger, coins arrondis
    cx, cy, c = 2.35, 2.02, 1.24
    def tri(k):
        return np.maximum(np.maximum((X - cx) * 0.866 - (Y - cy + c) * 0.5, -(X - cx) * 0.866 - (Y - cy + c) * 0.5) - 0, Y - cy - c * 0.5) + (1 - k) * 0.30 - 0.06
    a = P.meler(a, (0.70, 0.075, 0.065), P.plein(tri(1.0), aa))
    a = P.meler(a, (0.96, 0.75, 0.10), P.plein(tri(0.42), aa))
    n = int(1.02 * K)
    t = C.tete_de_mort(n)
    ox, oy = int(cx * K - n / 2), int((cy - 0.36) * K - n * 0.42)
    z = a[oy:oy + n, ox:ox + n]
    a[oy:oy + n, ox:ox + n] = P.meler(z, (0.06, 0.055, 0.05), t)
    m = P.texte(np.zeros((H, W), np.float32), "LE DÉMINEUR", 9.25 * K, 1.72 * K, 1.32 * K, P.OSWALD, espace=0.12 * K)
    a = P.meler(a, (0.075, 0.070, 0.065), m)
    m = P.texte(np.zeros((H, W), np.float32), "DANGER  -  MINES", 9.25 * K, 2.98 * K, 0.40 * K, P.GRAS, espace=0.14 * K)
    a = P.meler(a, (0.70, 0.075, 0.065), m)
    for x in (0.62, w - 0.62):
        a = P.vis(a, x * K, h / 2 * K, 0.15 * K)
    # brillance de l'émail
    a = a + (0.07 * np.exp(-(((X * 0.32 + Y) - 1.9) / 0.30) ** 2))[..., None]
    return np.clip(a, 0, 1)


def plaque_devant(w=13.0, h=3.25, K=90):
    """Plaque du caisson : pochoir net jaune sur acier noir, cadre de laiton."""
    W, H = int(w * K), int(h * K)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = (xx + 0.5) / K, (yy + 0.5) / K
    aa = 1.5 / K
    a = P.peinture(H, W, (0.070, 0.073, 0.078), 3)
    d = P.d_rect(X, Y, w / 2, h / 2, w, h, 0.1)
    lai = P.brosse(H, W, 6, P.LAITON, 0.60, 0.03)
    a = P.meler(a, lai, P.plein(-d - 0.20, aa))
    a = P.meler(a, (0.03, 0.03, 0.03), P.trait(d + 0.22, 0.04, aa))
    m = P.texte(np.zeros((H, W), np.float32), "DANGER MINES", w / 2 * K, 1.40 * K, 1.22 * K, P.OSWALD, espace=0.10 * K)
    m = np.maximum(m, P.texte(np.zeros((H, W), np.float32), "CASINO DU BUNKER", w / 2 * K, 2.56 * K, 0.36 * K, P.GRAS, espace=0.22 * K))
    a = P.meler(a, (0.94, 0.74, 0.16), m)
    for x in (0.55, w - 0.55):
        a = P.vis(a, x * K, h / 2 * K, 0.14 * K)
    return np.clip(a, 0, 1)


def munitions(w=5.2, h=2.6, K=90):
    """Face de la caisse de munitions : olive net, marquage jaune."""
    W, H = int(w * K), int(h * K)
    a = P.peinture(H, W, (0.150, 0.200, 0.095), 8)
    a = a * (1.15 - 0.35 * np.linspace(0, 1, H, dtype=np.float32))[:, None, None]
    m = P.texte(np.zeros((H, W), np.float32), "7,62", w / 2 * K, 1.22 * K, 0.92 * K, P.OSWALD, espace=0.08 * K)
    m = np.maximum(m, P.texte(np.zeros((H, W), np.float32), "200 CARTOUCHES", w / 2 * K, 2.08 * K, 0.28 * K, P.GRAS, espace=0.05 * K))
    a = P.meler(a, (0.93, 0.76, 0.26), m)
    return P.biseau(a, 0.10 * K, 0.4, 0.5)


def ecran(n=128, S=3):
    """Écran allumé : vert très sombre, plus clair au centre."""
    N = n * S
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    r = np.hypot((xx + 0.5) / N - 0.5, (yy + 0.5) / N - 0.45)
    k = np.exp(-(r / 0.45) ** 2)
    a = P.plat(N, N, (0.012, 0.050, 0.036)) + k[..., None] * np.asarray((0.010, 0.075, 0.052), np.float32)
    return np.clip(a, 0, 1), np.clip(k[..., None] * np.asarray((0.010, 0.10, 0.070), np.float32), 0, 1)


def emeraude(n=128, S=3):
    """Émeraude : dégradé profond, facettes claires en diagonale."""
    N = n * S
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    x, y = (xx + 0.5) / N, (yy + 0.5) / N
    t = 0.5 + 0.30 * np.sin((x + y) * 9.0) + 0.16 * np.sin((x - y * 0.6) * 17 + 1)
    a = P.rampe(np.clip(t, 0, 1), [(0, (0.010, 0.22, 0.13)), (0.45, (0.03, 0.55, 0.33)), (0.8, (0.25, 0.92, 0.62)), (1, (0.80, 1.0, 0.92))])
    return a, np.clip(a * np.asarray((0.35, 0.55, 0.45), np.float32), 0, 1)


def peindre(dossier):
    at = P.Atlas()
    at.poser(R_PANNEAU, C.panneau(256, 256, 3, C.OLIVE, 2, marge=0.085))
    at.poser(R_PLAQUE, plaque_devant())
    at.poser(R_WOOD, P.bois(384, 768, 1, P.ACAJOU, "Wood076", 900, contraste=1.1))
    at.poser(R_PLATE, C.tole_larmee())
    a, g = dalle()
    at.poser(R_TILE, a)
    at.lueur(R_TILE, g)
    a, g = ouverte()
    at.poser(R_OPEN, a)
    at.lueur(R_OPEN, g)
    at.poser(R_LAITON, C.laiton_plat())
    s = P.plat(256, 256, (0.74, 0.62, 0.42)) * (0.90 + 0.16 * P.bruit(256, 256, 70, 4, 3) + 0.075 * P.grain(256, 256, 5, 0.9))[..., None]
    at.poser(R_SAND, C.raccord(np.clip(s, 0, 1), 40))
    a, g = emeraude()
    at.poser(R_GEM, a)
    at.lueur(R_GEM, g)
    m = P.peinture(256, 256, (0.115, 0.135, 0.085), 12) * 1.0
    at.poser(R_MINE, m)
    at.poser(R_TUBE, C.laiton_tube())
    at.poser(R_ACIER, P.brosse(256, 256, 14, P.ACIER, 0.42, 0.04))
    at.poser(R_PLINTHE, P.peinture(256, 512, (0.085, 0.090, 0.095), 17))
    at.poser(R_AMMO_FACE, munitions())
    at.poser(R_AMMO, P.peinture(256, 256, (0.150, 0.200, 0.095), 8))
    at.poser(R_EMAIL, C.email())
    f = P.plat(128, 128, (0.78, 0.055, 0.050)) * (0.86 + 0.22 * P.bruit(128, 128, 60, 2, 2, 2.5, 1))[..., None]
    at.poser(R_FLAG, np.clip(f, 0, 1))
    at.poser(R_CABLE, P.plat(64, 64, (0.06, 0.058, 0.06)))
    at.poser(R_DARK, P.plat(64, 64, (0.035, 0.034, 0.038)))
    e = enseigne()
    at.poser(R_SIGN, e)
    at.lueur(R_SIGN, e * np.asarray((0.26, 0.21, 0.14), np.float32))
    at.poser(R_HAZARD, C.danger(256, 128, 6, 6))
    at.poser(R_CASE, P.peinture(256, 256, (0.085, 0.088, 0.095), 31, 0.05))
    a, g = ecran()
    at.poser(R_SCREEN, a)
    at.lueur(R_SCREEN, g)
    at.poser(R_LED, P.plat(64, 64, (1, 1, 1)))
    at.lueur(R_LED, P.plat(64, 64, (1, 1, 1)))
    amp, lueur = P.ampoule(64)
    at.poser(R_BULB, amp)
    at.lueur(R_BULB, lueur)
    c, al = C.reflet_verre(128, 64)
    at.poser(R_GLASS, c, al)
    at.ecrire(dossier, "mines")


if __name__ == "__main__":
    import sys
    peindre(sys.argv[1])
