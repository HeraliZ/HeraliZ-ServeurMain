"""Atlas du guichet de change et du distributeur de capsules (textures/machine/caisse.png, partagé).

Moitié haute : le guichet (CashierDesign.java) ; moitié basse : le distributeur (AtmDesign.java) ; mêmes rectangles que leurs
constantes R_*. Les capsules viennent des icônes des objets (textures/item/jeton_*.png)."""
import math

import numpy as np
from PIL import Image

import communs as C
import peinture as P

# ---- guichet
R_SIGN = (0, 0, 512, 128)
R_PLAQUE = (512, 0, 512, 128)
R_PANNEAU = (0, 128, 128, 128)
R_WOOD = (128, 128, 256, 128)
R_VERTLAQUE = (384, 128, 128, 128)
R_MARBRE = (512, 128, 256, 256)
R_COFFRE = (768, 128, 256, 256)
R_LAITON = (0, 256, 128, 128)
R_TUBE = (128, 256, 128, 128)
R_ACIER = (256, 256, 128, 128)
R_PLINTHE = (384, 256, 128, 128)
R_PLEXI = (0, 384, 256, 128)
R_SLATE = (256, 384, 256, 128)
R_DARK = (512, 384, 64, 64)
R_BULB = (576, 384, 64, 64)
R_EMAIL = (640, 384, 64, 64)
R_WHITE = (704, 384, 64, 64)
# ---- distributeur
A_PAINT = (0, 512, 256, 256)
A_FASCIA = (256, 512, 256, 256)
A_SCREEN = (512, 512, 256, 192)
A_KEYPAD = (768, 512, 128, 128)
A_DARK = (896, 512, 128, 128)
A_IN = (768, 640, 128, 64)
A_OUT = (896, 640, 128, 64)
A_CAP10, A_CAP5, A_CAP1 = (512, 704, 64, 64), (576, 704, 64, 64), (640, 704, 64, 64)
A_CRIMP = (704, 704, 64, 64)
A_SIGN = (0, 768, 512, 128)
A_SIDE = (512, 768, 512, 128)
A_LED = (0, 896, 64, 64)
A_GLASS = (64, 896, 128, 128)

MARINE = (0.050, 0.105, 0.205)


def enseigne_change(w=16.8, h=5.0, K=80):
    """« CHANGE », jetons contre loot : émail vert profond, lettres dorées en relief."""
    W, H = int(w * K), int(h * K)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = (xx + 0.5) / K, (yy + 0.5) / K
    aa = 1.5 / K
    a = P.plat(H, W, (0.035, 0.185, 0.115)) * (1.25 - 0.45 * Y / h)[..., None]
    d = P.d_rect(X, Y, w / 2, h / 2, w, h, 0.2)
    m = P.plein(np.abs(d + 0.20) - 0.13, aa)
    m = np.maximum(m, P.trait(d + 0.50, 0.05, aa))
    m = np.maximum(m, P.texte(np.zeros((H, W), np.float32), "CHANGE", w / 2 * K, 1.98 * K, 1.95 * K, P.OSWALD, espace=0.42 * K))
    t = P.texte(np.zeros((H, W), np.float32), "JETONS", (w / 2 - 2.35) * K, 3.92 * K, 0.62 * K, P.OSWALD, espace=0.16 * K)
    t = np.maximum(t, P.texte(np.zeros((H, W), np.float32), "LOOT", (w / 2 + 2.15) * K, 3.92 * K, 0.62 * K, P.OSWALD, espace=0.16 * K))
    # double flèche entre les deux mots
    dx, dy = X - (w / 2 + 0.12), Y - 3.92
    fl = P.plein(np.maximum(np.abs(dy) - 0.055, np.abs(dx) - 0.42), aa)
    for s in (-1, 1):
        fl = np.maximum(fl, P.plein(np.maximum(np.abs(dy) - (0.68 - dx * s) * 0.62, 0.36 - dx * s), aa))
    m = np.maximum(m, np.maximum(t, fl))
    for s in (-1, 1):
        m = P.poser_symbole(m, "carreau", (w / 2 + s * 6.9) * K, 1.98 * K, 0.36 * K)
        m = np.maximum(m, P.trait(Y - 3.92, 0.05, aa) * (np.abs((X - w / 2) * s - 5.55) < 1.15))
    a = P.relief_or(a, m, 2.2)
    a = a + (0.06 * np.exp(-(((X * 0.16 + Y) - 2.3) / 0.35) ** 2) * (1 - m))[..., None]
    return np.clip(a, 0, 1), m


def plaque_guichet(w=15.2, h=3.4, K=90):
    """Plaque de laiton du comptoir : « GUICHET » gravé, filet, vis."""
    a, _ = C.plaque("GUICHET", int(w * 12), int(h * 12), 6, 0.50)
    return a


def marbre(n=256, S=3, graine=5):
    """Marbre vert sombre poli, veines claires fines (tuile répétable)."""
    N = n * S
    b1, b2 = P.bruit(N, N, 260, graine, 5), P.bruit(N, N, 150, graine + 1, 5)
    v1 = np.exp(-(np.abs(b1 - 0.5) / 0.010) ** 1.0)
    v2 = np.exp(-(np.abs(b2 - 0.47) / 0.006) ** 1.0) * 0.6
    fond = P.rampe(P.bruit(N, N, 190, graine + 2, 4), [(0.2, (0.020, 0.070, 0.052)), (0.55, (0.036, 0.125, 0.092)), (0.9, (0.070, 0.190, 0.145))])
    a = P.meler(fond, (0.46, 0.60, 0.52), np.clip(v1 * 0.62 + v2 * 0.6, 0, 0.8))
    return C.raccord(np.clip(a, 0, 1), 90)


def coffre(n=256, S=3):
    """Porte de coffre-fort : acier vert sombre, volant de laiton, cadran, gonds, filets."""
    N = n * S
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    x, y = (xx + 0.5) / N, (yy + 0.5) / N
    aa = 1.6 / N
    a = P.peinture(N, N, (0.060, 0.080, 0.078), 6) * (1.35 - 0.55 * y)[..., None]
    d = P.d_rect(x, y, 0.5, 0.5, 0.84, 0.84, 0.04)
    a = a * (1 - 0.72 * P.trait(d, 0.016, aa))[..., None]
    a = a + (0.10 * P.trait(d + 0.016, 0.007, aa) * (y < 0.5))[..., None]
    lai = P.meler(P.plat(N, N, (0, 0, 0)), (0.80, 0.63, 0.31), P.trait(d + 0.055, 0.007, aa))
    a = P.meler(a, (0.80, 0.63, 0.31), P.trait(d + 0.055, 0.007, aa) * 0.9)
    # volant : anneau et cinq rayons
    cx, cy = 0.50, 0.40
    r, t = np.hypot(x - cx, y - cy), np.arctan2(y - cy, x - cx)
    k = (t + math.pi / 2) / (2 * math.pi / 5)
    ray = np.abs(k - np.round(k)) * (2 * math.pi / 5) * r
    m = P.trait(r - 0.155, 0.034, aa)
    m = np.maximum(m, P.plein(ray - 0.013, aa) * (r < 0.155))
    m = np.maximum(m, P.plein(r - 0.045, aa))
    m = np.maximum(m, P.plein(ray - 0.017, aa) * (r > 0.155) * (r < 0.215))
    a = a * (1 - 0.5 * np.clip(P.flouter(np.roll(m, 9, 0), 7), 0, 1) * (1 - m))[..., None]
    lum = np.clip(0.62 - (y - cy) * 1.1 - (x - cx) * 0.5 + 0.12 * np.cos(t * 2 + 1), 0.15, 1)
    a = P.meler(a, P.rampe(lum, P.LAITON), m)
    # cadran à combinaison
    q = np.hypot(x - 0.5, y - 0.735)
    a = P.meler(a, (0.030, 0.030, 0.034), P.plein(q - 0.085, aa))
    a = P.meler(a, (0.85, 0.70, 0.38), P.trait(q - 0.085, 0.012, aa))
    tt = np.arctan2(y - 0.735, x - 0.5)
    g = np.abs((tt / (2 * math.pi) * 20) % 1 - 0.5) < 0.09
    a = P.meler(a, (0.92, 0.90, 0.82), (g & (q > 0.055) & (q < 0.075)).astype(np.float32))
    a = P.meler(a, (0.80, 0.63, 0.31), P.plein(q - 0.028, aa))
    # gonds
    for gy in (0.24, 0.76):
        dd = P.d_rect(x, y, 0.045, gy, 0.05, 0.14, 0.012)
        a = P.meler(a, P.rampe(np.clip(0.75 - np.abs(x - 0.040) * 12, 0, 1), P.LAITON), P.plein(dd, aa))
    return np.clip(a, 0, 1)


def ardoise(w=10.4, h=9.0, K=60):
    """Ardoise des taux : noir mat presque uni, bord creusé (les taux sont écrits par le jeu)."""
    W, H = int(w * K), int(h * K)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = P.d_rect((xx + 0.5) / K, (yy + 0.5) / K, w / 2, h / 2, w, h, 0)
    a = P.plat(H, W, (0.062, 0.078, 0.076)) * (0.88 + 0.26 * P.bruit(H, W, 200, 3, 4, 2.5, 1))[..., None]
    a = P.meler(a, P.bois(H, W, 4, P.ACAJOU, "Wood076", 900), P.plein(-d - 0.45, 1.5 / K))
    a = a * (1 - 0.60 * np.exp(-((d + 0.49) / 0.07) ** 2))[..., None]
    a = P.meler(a, (0.80, 0.63, 0.31), P.trait(d + 0.43, 0.05, 1.5 / K))
    return np.clip(a, 0, 1)


# =================================================================== distributeur
def capsule(valeur, taille):
    im = Image.open(P.ASSETS / ("textures/item/jeton_%d.png" % valeur)).convert("RGBA").resize((taille, taille), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    return a[..., :3], a[..., 3]


def coller(a, valeur, x, y, taille):
    c, m = capsule(valeur, taille)
    a[y:y + taille, x:x + taille] = P.meler(a[y:y + taille, x:x + taille], c, m)


def fleche(X, Y, cx, cy, s, bas, aa):
    """Flèche pleine : vers le bas (dépôt) ou vers le haut (retrait)."""
    k = 1 if bas else -1
    u, v = X - cx, (Y - cy) * k
    tige = np.maximum(np.abs(u) - s * 0.22, np.maximum(-v - s * 0.5, v - 0.05 * s))
    tete = np.maximum(-v, np.abs(u) * 0.74 + (v - s * 0.55) * 0.67)
    return P.plein(np.minimum(tige, tete), aa)


def ecran(w=256, h=192, S=4):
    """Écran : même plan qu'avant (place du solde écrit par le jeu à droite de la capsule), dessin net."""
    W, H = w * S, h * S
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = (xx + 0.5) / S, (yy + 0.5) / S
    aa = 1.5 / S
    k = np.exp(-(((X - w / 2) / (w * 0.62)) ** 2 + ((Y - h * 0.45) / (h * 0.66)) ** 2))
    a = P.plat(H, W, (0.010, 0.045, 0.032)) + k[..., None] * np.asarray((0.010, 0.060, 0.040), np.float32)
    vert, pale, ambre = (0.44, 1.0, 0.62), (0.26, 0.70, 0.42), (1.0, 0.78, 0.36)
    a = P.meler(a, (0.030, 0.155, 0.090), P.plein(P.d_rect(X, Y, w / 2, 24, w - 20, 28, 5), aa))
    a = P.meler(a, vert, P.texte(np.zeros((H, W), np.float32), "CAPSULES", 20 * S, 24 * S, 12.5 * S, P.OSWALD, "lm", 0.9 * S))
    a = P.meler(a, pale, P.texte(np.zeros((H, W), np.float32), "ATM", (w - 48) * S, 24 * S, 12.5 * S, P.OSWALD, "lm", 0.9 * S))
    coller(a, 10, 22 * S, 58 * S, 34 * S)
    a = P.meler(a, (0.06, 0.30, 0.17), P.trait(Y - 106, 1.6, aa) * (np.abs(X - w / 2) < w / 2 - 18))
    for i, (bas, c) in enumerate(((True, vert), (False, ambre))):
        cx = 71 if i == 0 else 185
        d = P.d_rect(X, Y, cx, 143, 104, 54, 9)
        a = P.meler(a, np.asarray(c) * 0.13, P.plein(d, aa))
        a = P.meler(a, c, P.trait(d + 1.5, 2.6, aa))
        a = P.meler(a, c, fleche(X, Y, cx - 24, 143, 31, bas, aa))
        coller(a, 5 if bas else 1, int((cx + 5) * S), 127 * S, 32 * S)
    return np.clip(a, 0, 1)


def clavier(n=128, S=5):
    """Clavier 4 x 4 : touches d'acier clair, colonne de droite rouge, jaune, verte."""
    N = n * S
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    X, Y = (xx + 0.5) / S, (yy + 0.5) / S
    aa = 1.4 / S
    a = P.plat(N, N, (0.040, 0.042, 0.048))
    touches = [["1", "2", "3", "x"], ["4", "5", "6", "<"], ["7", "8", "9", "o"], ["*", "0", "#", " "]]
    enc = np.zeros((N, N), np.float32)
    blanc = np.zeros((N, N), np.float32)
    for j, ligne in enumerate(touches):
        for i, t in enumerate(ligne):
            cx, cy = 16 + 32 * i, 16 + 32 * j
            c = np.asarray({"x": (0.78, 0.13, 0.11), "<": (0.93, 0.70, 0.12), "o": (0.13, 0.60, 0.29)}.get(t, (0.78, 0.79, 0.80)), np.float32)
            d = P.d_rect(X, Y, cx, cy, 27, 27, 4)
            a = P.meler(a, (0.015, 0.015, 0.018), P.plein(P.d_rect(X, Y, cx, cy + 1.6, 28, 28, 4.5), aa * 2))
            a = P.meler(a, c * (1.12 - 0.022 * (Y - cy + 13))[..., None], P.plein(d, aa))
            a = P.meler(a, np.clip(c * 1.35, 0, 1), P.trait(d + 1.3, 1.2, aa) * (Y < cy - 6) * 0.8)
            if t == "x":
                blanc = np.maximum(blanc, np.maximum(P.trait((X - cx) - (Y - cy), 4.4, aa * 1.4), P.trait((X - cx) + (Y - cy), 4.4, aa * 1.4)) * (np.maximum(np.abs(X - cx), np.abs(Y - cy)) < 6.5))
            elif t == "<":
                enc = np.maximum(enc, P.plein(np.maximum(X - cx - 5.5, np.abs(Y - cy) - (X - cx + 7.5) * 0.58), aa))
            elif t == "o":
                blanc = np.maximum(blanc, P.trait(np.hypot(X - cx, Y - cy) - 5.8, 3.2, aa))
            elif t.strip():
                enc = P.texte(enc, t, cx * S, cy * S, 13.0 * S, P.GRAS)
    a = P.meler(a, (0.075, 0.080, 0.090), enc)
    return np.clip(P.meler(a, (0.98, 0.97, 0.95), blanc), 0, 1)


def plaquette(bas, w=128, h=64, S=5):
    """Plaquette de laiton : flèche (dépôt en vert, retrait en ambre) et capsule."""
    W, H = w * S, h * S
    a = P.plat(H, W, (0.060, 0.064, 0.074))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = (xx + 0.5) / S, (yy + 0.5) / S
    d = P.d_rect(X, Y, w / 2, h / 2, w, h, 3)
    a = P.meler(a, C.laiton_plat(w, h, 8, P.LAITON, S), P.plein(-d - 4.5, 1.4 / S))
    a = P.meler(a, (0.02, 0.02, 0.025), P.trait(d + 5.0, 1.2, 1.4 / S))
    c = (0.20, 0.80, 0.40) if bas else (1.0, 0.68, 0.18)
    a = P.meler(a, c, fleche(X, Y, 36, h / 2, 38, bas, 1.4 / S))
    coller(a, 10 if bas else 5, 66 * S, 12 * S, 40 * S)
    return np.clip(a, 0, 1)


def capsule_dessus(valeur, n=64):
    c, m = capsule(valeur, n * 2)
    moy = (c * m[..., None]).sum((0, 1)) / max(1e-6, m.sum())
    return np.clip(c * m[..., None] + moy * 0.8 * (1 - m[..., None]), 0, 1)


def crans(n=64, S=4):
    x = (np.arange(n * S, dtype=np.float32) + 0.5) / (n * S)
    o = 0.72 + 0.28 * np.cos(x * 2 * math.pi * 6)
    return np.clip(P.plat(n * S, n * S, (0.78, 0.77, 0.73)) * o[None, :, None], 0, 1)


def caisson(w=512, h=128, S=3, lueur=False):
    """Caisson lumineux « ATM » : bleu franc, lettres blanches, capsule rouge, cadre clair."""
    W, H = w * S, h * S
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = (xx + 0.5) / S, (yy + 0.5) / S
    aa = 1.5 / S
    k = np.exp(-(((X - w / 2) / (w * 0.55)) ** 2 + ((Y - h / 2) / (h * 0.75)) ** 2))
    a = P.plat(H, W, (0.020, 0.085, 0.30) if lueur else (0.035, 0.16, 0.50)) * (0.62 + 0.55 * k)[..., None]
    d = P.d_rect(X, Y, w / 2, h / 2, w, h, 4)
    a = P.meler(a, (0.45, 0.66, 1.0), P.trait(d + 8, 2.6, aa) * (0.6 if lueur else 1))
    t = P.texte(np.zeros((H, W), np.float32), "ATM", 0.385 * w * S, 0.445 * h * S, 60 * S, P.OSWALD, espace=7 * S)
    if lueur:
        a = a + (0.30 * np.clip(P.flouter(t, 10 * S), 0, 1))[..., None] * np.asarray((0.35, 0.6, 1.0), np.float32)
    a = P.meler(a, (0.985, 0.99, 1.0), t)
    t = P.texte(np.zeros((H, W), np.float32), "CAPSULES", 0.385 * w * S, 0.845 * h * S, 13 * S, P.OSWALD, espace=5 * S)
    a = P.meler(a, (0.72, 0.85, 1.0), t)
    coller(a, 10, int(0.735 * w * S), int((h / 2 - 44) * S), 88 * S)
    return np.clip(a, 0, 1)


def flanc(w=512, h=128, S=3):
    """Flanc : « CAPSULES » doré sur la peinture du caisson, flèche vers le haut."""
    W, H = w * S, h * S
    a = P.plat(H, W, MARINE)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = (xx + 0.5) / S, (yy + 0.5) / S
    m = P.texte(np.zeros((H, W), np.float32), "CAPSULES", 0.43 * w * S, 0.5 * h * S, 50 * S, P.OSWALD, espace=7 * S)
    m = np.maximum(m, fleche(X, Y, 0.88 * w, h / 2, 74, False, 1.5 / S))
    return np.clip(P.meler(a, P.rampe(np.clip(0.80 - 0.32 * Y / h, 0, 1), P.LAITON), m), 0, 1)


def voyant(n=64):
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    r = np.hypot(xx + 0.5 - n / 2, yy + 0.5 - n / 2) / (n / 2)
    return np.clip(P.rampe(np.clip(r, 0, 1), [(0, (0.80, 1.0, 0.86)), (0.35, (0.28, 1.0, 0.48)), (1, (0.05, 0.36, 0.14))]), 0, 1)


def peindre(dossier):
    at = P.Atlas()
    a, m = enseigne_change()
    at.poser(R_SIGN, a)
    at.lueur(R_SIGN, P.meler(P.plat(m.shape[0], m.shape[1], (0.006, 0.030, 0.018)), (0.36, 0.27, 0.12), m))
    at.poser(R_PLAQUE, plaque_guichet())
    at.poser(R_PANNEAU, C.panneau())
    at.poser(R_WOOD, P.bois(384, 768, 1, P.ACAJOU, "Wood076", 900, contraste=1.1))
    at.poser(R_VERTLAQUE, P.peinture(256, 256, (0.040, 0.215, 0.135), 9, 0.01))
    at.poser(R_MARBRE, marbre())
    at.poser(R_COFFRE, coffre())
    at.poser(R_LAITON, C.laiton_plat())
    at.poser(R_TUBE, C.laiton_tube())
    at.poser(R_ACIER, P.brosse(256, 256, 14, P.ACIER, 0.52, 0.03))
    at.poser(R_PLINTHE, P.peinture(256, 256, (0.085, 0.090, 0.095), 17))
    c, al = C.reflet_verre(256, 128, 3, 0.30)
    at.poser(R_PLEXI, c, np.clip(al + 0.035, 0, 1))
    at.poser(R_SLATE, ardoise())
    at.poser(R_DARK, P.plat(64, 64, (0.035, 0.034, 0.038)))
    amp, lueur = P.ampoule(64)
    at.poser(R_BULB, amp)
    at.lueur(R_BULB, lueur)
    at.poser(R_EMAIL, C.email())
    at.poser(R_WHITE, P.plat(64, 64, (1, 1, 1)))
    # ---- distributeur
    at.poser(A_PAINT, P.peinture(512, 512, MARINE, 21, 0.015))
    at.poser(A_FASCIA, P.brosse(512, 512, 23, P.ACIER, 0.70, 0.022))
    e = ecran()
    at.poser(A_SCREEN, e)
    at.lueur(A_SCREEN, e * 0.36)
    k = clavier()
    at.poser(A_KEYPAD, k)
    at.lueur(A_KEYPAD, k * 0.10)
    at.poser(A_DARK, P.plat(128, 128, (0.050, 0.052, 0.058)))
    at.poser(A_IN, plaquette(True))
    at.poser(A_OUT, plaquette(False))
    for r, v in ((A_CAP10, 10), (A_CAP5, 5), (A_CAP1, 1)):
        at.poser(r, capsule_dessus(v))
    at.poser(A_CRIMP, crans())
    at.poser(A_SIGN, caisson())
    at.lueur(A_SIGN, caisson(lueur=True) * 0.50)
    at.poser(A_SIDE, flanc())
    v = voyant()
    at.poser(A_LED, v)
    at.lueur(A_LED, v)
    c, al = C.reflet_verre(128, 128, 3, 0.26)
    at.poser(A_GLASS, c, al)
    at.ecrire(dossier, "caisse")
    # particules du bloc (casse, pas) : la peinture du caisson
    if P.Path(dossier).resolve() == P.MACHINE.resolve():
        P.image(P.reduire(P.peinture(64, 64, MARINE, 21, 0.03), 16, 16)).save(P.ASSETS / "textures/block/atm_particle.png", optimize=True)


if __name__ == "__main__":
    import sys
    peindre(sys.argv[1])
