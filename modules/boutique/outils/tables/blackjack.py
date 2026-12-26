"""Atlas de la table de blackjack : feutre vert à filets dorés, 52 cartes nettes, cuir, laiton, acajou, gants blancs.
Zones : les constantes R_* de BlackjackDesign.java."""
import math

import numpy as np

import communs as C
import peinture as P

R_FELT = (0, 0, 1024, 512)
R_CARDS = (0, 512, 832, 384)
R_CARD_BACK = (832, 512, 64, 96)
R_SIGN = (896, 512, 128, 64)
R_CUIR_NOIR = (896, 576, 64, 64)
R_WHITE = (960, 576, 64, 64)
R_EMAIL = (896, 640, 64, 64)
R_DARK = (960, 640, 64, 64)
R_SHOE = (896, 704, 128, 64)
R_BULB = (832, 608, 64, 64)
R_GLOVE = (832, 672, 64, 64)
R_ACIER = (832, 736, 64, 64)
R_CABLE = (832, 800, 64, 64)
R_PANNEAU = (896, 768, 128, 128)
R_WOOD = (0, 896, 256, 128)
R_CUIR = (256, 896, 256, 128)
R_TUBE = (512, 896, 128, 128)
R_LAITON = (640, 896, 128, 128)
R_PLINTHE = (768, 896, 256, 128)

# table (px du modèle) : les mêmes que BlackjackDesign
TCX, BACK, RX, RZ = 8.0, -12.5, 22.0, 26.0
K = 64  # points du canevas par px du modèle


def feutre():
    W, H = int(44 * K), int(26 * K)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Z = (xx + 0.5) / K - 14.0, (yy + 0.5) / K + BACK
    dx, dz = X - TCX, Z - BACK
    rho = np.sqrt((dx / RX) ** 2 + (dz / RZ) ** 2)
    bord = (1 - rho) * np.hypot(dx, dz) / np.maximum(rho, 1e-3)      # distance au bord arrondi
    bord = np.minimum(bord, 40)
    a = C.feutre(H, W, 21, P.FEUTRE, K / 23.3)
    # motif ton sur ton : semis de losanges et de petites enseignes en quinconce
    motif = np.zeros((H, W), np.float32)
    pas = 2.2
    u, v = (X - TCX) / pas, (Z + 0.2) / (pas * 0.86)
    fu, fv = np.abs((u + v) % 2 - 1), np.abs((u - v) % 2 - 1)
    aa = 2.2 / K / pas
    motif = np.maximum(motif, P.trait(fu, 0.030, aa) * 0.55)
    motif = np.maximum(motif, P.trait(fv, 0.030, aa) * 0.55)
    noms = ("pique", "coeur", "trefle", "carreau")
    # centres des mailles
    n = 0
    for j in range(-9, 14):
        for i in range(-13, 14):
            if (i + j) % 2:
                continue
            cx, cz = TCX + i * pas, -0.2 + j * pas * 0.86
            px, pz = (cx + 14) * K, (cz - BACK) * K
            if -40 < px < W + 40 and -40 < pz < H + 40:
                motif = P.poser_symbole(motif, noms[(i // 2 + j) % 4 if i % 2 == 0 else ((i - 1) // 2 + j) % 4], px, pz, 0.33 * K)
            n += 1
    a = a * (1 - 0.17 * motif * P.lisse(2.1, 2.5, bord))[..., None]
    or_ = np.zeros((H, W), np.float32)
    aa = 1.5 / K
    # bordure : deux filets et une chaîne de losanges
    or_ = np.maximum(or_, P.trait(bord - 0.98, 0.14, aa))
    or_ = np.maximum(or_, P.trait(bord - 1.94, 0.06, aa))
    th = np.linspace(0, math.pi, 4000)
    ex, ez = TCX + (RX - 1.48) * np.cos(th), BACK + (RZ - 1.48) * np.sin(th)
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ex), np.diff(ez)))])
    nb = 34
    for k in range(nb + 1):
        t = float(np.interp(s[-1] * k / nb, s, th))
        cx, cz = TCX + (RX - 1.48) * math.cos(t), BACK + (RZ - 1.48) * math.sin(t)
        ang = math.degrees(math.atan2(RZ * math.cos(t), -RX * math.sin(t)))
        demi = 0.34 if k % 2 == 0 else 0.15
        or_ = P.poser_symbole(or_, "carreau", (cx + 14) * K, (cz - BACK) * K, demi * K, ang + 90)
    # fond droit de la table (côté croupier) : un filet
    or_ = np.maximum(or_, P.trait(Z - (BACK + 0.55), 0.08, aa) * (bord > 1.0))
    # arc double sous les cartes du croupier
    ax, az = 8.0, -19.2
    d = np.hypot((X - ax) / 1.42, Z - az)
    dans = P.lisse(1.94, 2.0, bord) * (Z > -9.4)
    or_ = np.maximum(or_, P.trait(d - 17.0, 0.12, aa) * dans)
    or_ = np.maximum(or_, P.trait(d - 17.36, 0.05, aa) * dans)
    # case du croupier : filet, coins coupés
    r = P.d_rect(X, Z, 9.7, -4.65, 13.2, 3.95, 0.35)
    or_ = np.maximum(or_, P.trait(r, 0.10, aa))
    # case du joueur et petits ornements d'angle
    r = P.d_rect(X, Z, 8.7, 4.42, 7.7, 5.5, 0.55)
    or_ = np.maximum(or_, P.trait(r, 0.13, aa))
    or_ = np.maximum(or_, P.trait(r + 0.32, 0.045, aa))
    # cercle de mise du joueur, pique au milieu
    r = np.hypot(X - 8, Z - 9.4)
    or_ = np.maximum(or_, P.trait(r - 1.98, 0.17, aa))
    or_ = np.maximum(or_, P.trait(r - 1.62, 0.055, aa))
    for k in range(24):
        t = 2 * math.pi * k / 24
        or_ = P.poser_symbole(or_, "carreau", (8 + 1.80 * math.cos(t) + 14) * K, (9.4 + 1.80 * math.sin(t) - BACK) * K, 0.085 * K)
    or_ = np.maximum(or_, 0.75 * P.poser_symbole(np.zeros_like(or_), "pique", 22 * K, (9.4 - BACK) * K, 0.85 * K))
    # places voisines : deux cercles plus discrets de chaque côté
    for deg, nom in ((57, "coeur"), (27, "carreau"), (123, "trefle"), (153, "coeur")):
        t = math.radians(deg)
        cx, cz = TCX + RX * 0.80 * math.cos(t), BACK + RZ * 0.80 * math.sin(t)
        r = np.hypot(X - cx, Z - cz)
        or_ = np.maximum(or_, 0.80 * P.trait(r - 1.62, 0.11, aa))
        or_ = np.maximum(or_, 0.70 * P.trait(r - 1.34, 0.045, aa))
        or_ = np.maximum(or_, 0.42 * P.poser_symbole(np.zeros_like(or_), nom, (cx + 14) * K, (cz - BACK) * K, 0.62 * K))
    # nom du casino, entre le bac à jetons et les cartes du croupier
    or_ = np.maximum(or_, 0.95 * P.texte(np.zeros_like(or_), "CASINO DU BUNKER", 22 * K, (-7.72 - BACK) * K, 0.62 * K, P.OSWALD, espace=0.16 * K))
    # fil d'or : teinte vivante, jamais plate
    tein = 0.62 + 0.10 * (P.bruit(H, W, 240, 33, 2) - 0.5) + 0.05 * P.grain(H, W, 34, 1.0)
    a = P.meler(a, P.rampe(np.clip(tein, 0, 1), P.LAITON), or_ * 0.94)
    # lumière : cône chaud au centre, ombre du bourrelet au bord et du matériel du croupier
    pool = np.exp(-(((X - 6.0) / 19.0) ** 2 + ((Z + 0.5) / 13.5) ** 2))
    lampe = np.exp(-(((X + 5.0) / 7.0) ** 2 + ((Z + 6.0) / 6.0) ** 2))
    k = 0.70 + 0.52 * pool + 0.34 * lampe
    k = k * (1 - 0.62 * (1 - P.lisse(0.2, 2.1, bord)))
    k = k * (1 - 0.42 * np.exp(-((Z - BACK) / 1.6) ** 2))
    a = a * k[..., None]
    a = a * (1 + (0.10 * pool + 0.16 * lampe)[..., None] * np.asarray((1.0, 0.25, -0.35), np.float32))
    return np.clip(a, 0, 1)


ROUGES, NOIRS = (0.72, 0.055, 0.075), (0.070, 0.075, 0.095)


def carte(rang, enseigne):
    """Une carte : 64 x 96 dessinés huit fois plus grands. Indice en haut à gauche, grande enseigne, symétrique."""
    S = 8
    W, H = 64 * S, 96 * S
    c = ROUGES if enseigne in ("coeur", "carreau") else NOIRS
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y = (xx + 0.5) / S, (yy + 0.5) / S
    d = P.d_rect(x, y, 32, 48, 64, 96, 4.5)
    a = P.plat(H, W, (0.965, 0.955, 0.925)) * (1.02 - 0.05 * y / 96)[..., None]
    encre = np.zeros((H, W), np.float32)
    lab = {1: "A", 11: "V", 12: "D", 13: "R"}.get(rang, str(rang))
    # indice : chiffre et enseigne
    t = 17.5
    if lab == "10":
        m = P.texte(np.zeros((H, W), np.float32), "10", 14.2 * S, 15 * S, t * S, P.OSWALD, espace=-1.0 * S)
    else:
        m = P.texte(np.zeros((H, W), np.float32), lab, 13.0 * S, 15 * S, t * S, P.OSWALD)
    encre = np.maximum(encre, m)
    encre = P.poser_symbole(encre, enseigne, 13.0 * S, 34.5 * S, 7.6 * S)
    if rang <= 10:
        # grande enseigne en bas à droite
        encre = P.poser_symbole(encre, enseigne, 40.5 * S, 63.5 * S, 21.5 * S)
        a = P.meler(a, c, encre)
    else:
        # figure : cartouche à fond quadrillé, couronne et lettre dorées, filet
        r = P.d_rect(x, y, 41, 57, 38, 66, 3)
        fond = np.asarray((0.52, 0.045, 0.07) if c is ROUGES else (0.075, 0.12, 0.27), np.float32)
        q = np.minimum(np.abs(((x + y) / 5.2) % 1 - 0.5), np.abs(((x - y) / 5.2) % 1 - 0.5))
        f = P.plat(H, W, fond) * (0.86 + 0.34 * P.trait(q, 0.10, 0.05))[..., None]
        f = f * (1.18 - 0.42 * (y - 24) / 66)[..., None]
        a = P.meler(a, f, P.plein(r, 1 / S))
        orr = np.zeros((H, W), np.float32)
        orr = np.maximum(orr, P.trait(r + 0.2, 0.9, 1 / S))
        orr = np.maximum(orr, P.trait(r + 2.2, 0.45, 1 / S))
        # couronne : cinq pointes pour le roi, trois arches pour la dame, toque pour le valet
        cx, cy = 41, 41
        u, v = (x - cx) / 11.5, (y - cy) / 8.5
        if rang == 13:
            dents = 1.05 * np.abs(((u * 2 + 2.5) % 1) - 0.5) * 2
            m = (np.abs(u) < 1.0) & (v < 0.92) & (v > -0.85 + 1.15 * dents)
            m = m | (((v > 0.62) & (v < 1.0)) & (np.abs(u) < 1.0))
        elif rang == 12:
            m = (np.abs(u) < 1.0) & (v < 0.92) & (v > -0.15 - 0.75 * np.abs(np.cos(u * 1.5 * math.pi)) * (1 - 0.3 * np.abs(u)))
        else:
            m = (np.abs(u) < 1.0 - 0.18 * (v < 0.25)) & (v < 0.92) & (v > -0.55 + 0.25 * u)
        m = P.flouter(m.astype(np.float32), S * 0.22)
        fente = np.exp(-((v - 0.50) / 0.075) ** 2)
        orr = np.maximum(orr, np.clip(m * 1.6 - 0.3, 0, 1) * (1 - 0.75 * fente))
        if rang != 11:
            for k in range(-2, 3) if rang == 13 else (-1, 0, 1):
                px = cx + (k / 2 if rang == 13 else k * 0.67) * 11.5
                orr = np.maximum(orr, P.plein(np.hypot(x - px, y - (cy - 8.6)) - 1.5, 1 / S))
        orr = np.maximum(orr, P.texte(np.zeros((H, W), np.float32), lab, 41 * S, 66 * S, 24 * S, P.OSWALD))
        t2 = np.clip(0.88 - 0.55 * ((y - 30) / 60), 0.3, 1)
        a = P.meler(a, P.rampe(t2, P.LAITON), orr)
        a = P.meler(a, c, encre)
    # chant de la carte : filet gris très fin, coins ronds
    a = a * (1 - 0.30 * P.lisse(-1.6, 0.0, d))[..., None]
    a = P.meler(a, (0.70, 0.67, 0.60), P.plein(-d, 1 / S))
    return np.clip(a, 0, 1)


def dos():
    S = 8
    W, H = 64 * S, 96 * S
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y = (xx + 0.5) / S, (yy + 0.5) / S
    d = P.d_rect(x, y, 32, 48, 64, 96, 4.5)
    a = P.plat(H, W, (0.955, 0.945, 0.915))
    r = P.d_rect(x, y, 32, 48, 55, 87, 3)
    f = P.plat(H, W, (0.50, 0.035, 0.055))
    q1, q2 = np.abs(((x + y) / 7.0) % 1 - 0.5), np.abs(((x - y) / 7.0) % 1 - 0.5)
    orr = np.maximum(P.trait(q1, 0.075, 0.03), P.trait(q2, 0.075, 0.03)) * 0.72
    orr = np.maximum(orr, P.plein(np.hypot((q1 - 0.5), (q2 - 0.5)) - 0.15, 0.04) * 0.9)
    med = np.hypot(x - 32, y - 48)
    orr = orr * (med > 15.5)
    orr = np.maximum(orr, P.trait(med - 14.6, 1.3, 1 / S))
    orr = np.maximum(orr, P.trait(med - 12.2, 0.5, 1 / S))
    orr = np.maximum(orr, P.texte(np.zeros((H, W), np.float32), "H", 32 * S, 48 * S, 13 * S, P.OSWALD))
    orr = np.maximum(orr, P.trait(r + 1.7, 0.8, 1 / S))
    orr = orr * P.plein(r, 1 / S)
    a = P.meler(a, f, P.plein(r, 1 / S))
    a = P.meler(a, P.rampe(np.clip(0.86 - 0.4 * y / 96, 0, 1), P.LAITON), orr)
    a = a * (1 - 0.25 * P.lisse(-1.4, 0.0, d))[..., None]
    a = P.meler(a, (0.70, 0.67, 0.60), P.plein(-d, 1 / S))
    return np.clip(a, 0, 1)


def peindre(dossier):
    at = P.Atlas()
    at.poser(R_FELT, feutre())
    for e, nom in enumerate(("pique", "coeur", "carreau", "trefle")):
        for r in range(13):
            at.poser((R_CARDS[0] + r * 64, R_CARDS[1] + e * 96, 64, 96), carte(r + 1, nom))
    at.poser(R_CARD_BACK, dos())
    pl, m = C.plaque("BLACKJACK")
    at.poser(R_SIGN, pl)
    at.poser(R_CUIR_NOIR, P.cuir(256, 256, 41, (0.055, 0.052, 0.055), (0.24, 0.23, 0.24), 13)[0])
    at.poser(R_WHITE, P.plat(64, 64, (0.97, 0.955, 0.92)))
    at.poser(R_EMAIL, C.email())
    at.poser(R_DARK, P.plat(64, 64, (0.035, 0.034, 0.038)))
    at.poser(R_SHOE, C.laque(128, 256))
    amp, lueur = P.ampoule(64)
    at.poser(R_BULB, amp)
    at.poser(R_GLOVE, C.gant())
    at.poser(R_ACIER, P.brosse(128, 128, 14, P.ACIER, 0.52, 0.04))
    at.poser(R_CABLE, P.plat(64, 64, (0.06, 0.058, 0.06)))
    at.poser((832, 864, 64, 32), P.plat(32, 64, (0.05, 0.05, 0.05)))
    at.poser(R_PANNEAU, C.panneau())
    at.poser(R_WOOD, P.bois(384, 768, 1, P.ACAJOU, "Wood076", 900, contraste=1.1))
    at.poser(R_CUIR, C.cuir_rail())
    at.poser(R_TUBE, C.laiton_tube())
    at.poser(R_LAITON, C.laiton_plat())
    at.poser(R_PLINTHE, P.peinture(256, 512, (0.085, 0.090, 0.095), 17))
    # lueurs : l'ampoule, et les lettres de la plaque sous la lampe
    at.lueur(R_BULB, lueur)
    at.lueur(R_SIGN, P.meler(P.plat(m.shape[0], m.shape[1], (0, 0, 0)), (0.20, 0.13, 0.05), 1 - m) * 0.9)
    at.ecrire(dossier, "blackjack")


if __name__ == "__main__":
    import sys
    peindre(sys.argv[1])
