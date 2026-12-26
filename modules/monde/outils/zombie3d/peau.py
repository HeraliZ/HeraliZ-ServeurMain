"""Peinture des morts : chaque point de l'image connaît sa place sur le corps (repos). Rend couleur, relief fin (mètres), brillance."""
import numpy as np
from formes import *
from corps import TC, long_bras, V


def C(r, g, b): return np.array([r, g, b], float) / 255


def mel(a, b, k): k = np.asarray(k); return a * (1 - k[..., None]) + b * k[..., None]


def rect2(x, y, cx, cy, dx, dy): a, b = np.abs(x - cx) - dx, np.abs(y - cy) - dy; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0)


def rep(x, pas_): return ((x / pas_) % 1 - 0.5) * pas_                            # distance au motif répété


CHAIR = {'livide': (C(196, 180, 148), C(146, 142, 112), C(118, 96, 108)), 'vert': (C(168, 170, 128), C(112, 124, 86), C(92, 92, 92)), 'gris': (C(186, 178, 164), C(136, 130, 122), C(104, 88, 98)), 'brun': (C(142, 106, 78), C(104, 80, 60), C(74, 56, 56))}
SANG, CROUTE, VIF = C(74, 9, 8), C(40, 14, 10), C(98, 13, 10)


def sang(P, k, g):
    """Couleur du sang : frais et luisant au cœur, brun et mat au bord. k : épaisseur 0..1."""
    z = np.zeros(P.shape); c = mel(z + CROUTE, z + SANG, pas(0.25, 0.8, k)); return mel(c, z + VIF, 0.35 * pas(0.75, 1.0, k) * fbm(P, 0.02, g + 200))


def chair(P, p, froid=0.5):
    """Peau morte : marbrures, veines violettes, taches, pores."""
    a, b, v = CHAIR[p.teint]; g = p.graine; z = np.zeros(P.shape)
    if p.simple:
        c = mel(z + a * 1.06, z + b, 0.85 * pas(0.50, 0.56, fbm(P, 0.070, g + 100, 2) + froid * 0.10)); c = mel(c, z + v, 0.45 * pas(0.60, 0.64, fbm(P, 0.085, g + 101, 2)) * froid); return c, 0 * P[..., 0], 0.10 + 0 * P[..., 0]
    n = fbm(P, 0.045, g + 100, 5); c = mel(z + a, z + b, pas(0.35, 0.68, n + froid * 0.12)); c = mel(c, z + v, 0.55 * pas(0.55, 0.75, fbm(P, 0.070, g + 101, 4)) * froid)
    q = P + 0.010 * np.stack([fbm(P, 0.025, g + 102, 2), fbm(P, 0.025, g + 103, 2), fbm(P, 0.025, g + 104, 2)], -1); ve = pas(0.930, 0.995, crete(q, 0.030, g + 105, 2)) * pas(0.48, 0.70, fbm(P, 0.045, g + 106)); c = mel(c, z + C(84, 74, 100), 0.42 * ve)
    c = mel(c, z + C(120, 84, 60), 0.28 * pas(0.66, 0.76, fbm(P, 0.0075, g + 107, 2)) * pas(0.45, 0.6, fbm(P, 0.05, g + 108))); c = c * (0.90 + 0.20 * fbm(P, 0.0042, g + 109, 2))[..., None]
    h = -0.00016 * pas(0.62, 0.75, bruit(P, 0.0024, g + 110)) - 0.00028 * (crete(P, (0.010, 0.0036, 0.010), g + 111, 2) - 0.5) + 0.0004 * ve; return c, h, 0.16 + 0.12 * fbm(P, 0.02, g + 112)


def plaie(P, d, c, h, b, g, bord=0.006):
    """Chair ouverte : d < 0 dans la plaie ; bord retroussé, fibres, fond noir."""
    z = np.zeros(P.shape); d = d + (fbm(P, 0.008, g, 3) - 0.5) * 0.008; k = pas(bord * 0.3, -bord * 0.2, d); f = crete(P, (0.0035, 0.012, 0.0035), g + 1, 2)
    vi = mel(z + C(136, 26, 22), z + C(196, 92, 70), pas(0.55, 0.85, f)); vi = mel(vi, z + C(34, 6, 6), pas(-bord * 0.6, -bord * 2.2, d)); c = mel(c, z + C(120, 60, 56), 0.75 * pas(bord * 2.6, 0, d)); c = mel(c, vi, k)
    h = h + 0.0011 * np.exp(-((d - bord * 0.15) / (bord * 0.45)) ** 2) - 0.0016 * k + 0.0010 * k * (f - 0.5); return c, h, b * (1 - k) + 0.34 * k


def coulure(P, haut, x0, larg, long, g):
    """Coulures de sang vers le bas depuis la hauteur `haut` autour de x0 : épaisseur 0..1."""
    x = P[..., 0] + 0.010 * (bruit(P, (0.05, 0.022, 0.05), g + 7) - 0.5); y = P[..., 1]; X = np.stack([x, x * 0, x * 0], -1); u = bruit(X, 0.0085, g); w = bruit(X, 0.0040, g + 1); l = long * (0.15 + 1.0 * u ** 1.6); f = np.exp(-((x - x0) / larg) ** 2)
    fil = pas(0.50, 0.66, w) * 0.75 + 0.25 * pas(0.62, 0.80, u); k = np.clip((l * f - (haut - y)) / (0.10 * long + 1e-6), 0, 1) * (haut - y > -0.004); return k * pas(0.10, 0.45, f) * fil * (0.55 + 0.6 * fbm(P, 0.008, g + 2, 2))


def trous_crane(p):
    if p.simple: return
    for i in range(3 + p.graine % 2):
        r = np.random.default_rng(p.graine * 31 + i); u, w = r.uniform(-1.4, 1.4), r.uniform(0.3, 1.2)
        yield i, V(np.sin(u) * np.cos(w) * 0.078, 0.034 + np.sin(w) * 0.084, -0.014 + np.cos(u) * np.cos(w) * 0.095), r.uniform(0.008, 0.015)


def crins(P, p):
    """Cheveux ras peints sur le crâne : part 0..1 et mèches ; des plaques arrachées."""
    q = P - TC; g = p.graine; x, y, z = q[..., 0], q[..., 1], q[..., 2]; l = np.where(z > 0, 0.054 + 0.10 * z, 0.050 + 1.0 * z); l = np.maximum(l, -0.060); l = np.where((np.abs(x) > 0.058) & (z > -0.02), np.maximum(l, 0.010 + 0.9 * np.maximum(0, z)), l)
    k = pas(-0.006, 0.008, y - l + 0.022 * (fbm(q, 0.014, g + 118, 3) - 0.5)) * (1 - 0.85 * pas(0.62, 0.70, fbm(q, 0.045, g + 117, 3))); s = np.stack([x, y * 0.5, z], -1); return 0.94 * k, 0.55 * bruit(s, (0.0034, 0.014, 0.0060), g + 116) + 0.45 * bruit(s, (0.0022, 0.010, 0.0040), g + 115)


def tete(P, p, creux):
    q = P - TC; S = sym(q); g = p.graine; c, h, b = chair(P, p, 0.45 + 0.4 * pas(0.03, -0.10, q[..., 1])); un = np.zeros(P.shape); x, y, z = q[..., 0], q[..., 1], q[..., 2]; ax = np.abs(x)
    # orbites meurtries, paupières à vif, pommettes et nez rougis
    e = np.hypot((ax - 0.0315) / 1.15, y + 0.001) + 9 * (z <= 0.02); c = mel(c, un + C(96, 52, 66), 0.80 * pas(0.030, 0.013, e) * (0.5 + 0.7 * fbm(P, 0.02, g + 120))); c = mel(c, un + C(52, 22, 28), 0.85 * pas(0.0185, 0.0125, e))
    c = mel(c, un + C(158, 48, 40), 0.75 * pas(0.0032, 0.0008, np.abs(np.hypot((ax - 0.031) / 1.35, (y - 0.0012) * 1.6) - 0.0108)) * (z > 0.05)); c = mel(c, un + C(150, 104, 90), 0.40 * np.exp(-((ax - 0.048) / 0.016) ** 2 - ((y + 0.014) / 0.014) ** 2) * (z > 0))
    c = mel(c, un + C(154, 92, 82), 0.45 * np.exp(-(lg(q - V(0, -0.026, 0.104)) / 0.012) ** 2)); c = mel(c, un + C(140, 100, 88), 0.18 * np.exp(-((ax - 0.080) / 0.008) ** 2) * (np.abs(y) < 0.04))
    so = pas(0.0052, 0.0030, np.abs(y - 0.0225 - 0.05 * (ax - 0.028) + 1.2 * np.maximum(0, ax - 0.040) ** 1.4)) * pas(0.006, 0.010, ax) * pas(0.052, 0.044, ax) * (z > 0.03); poil = pas(0.45, 0.75, bruit(q @ np.array([[1, 0.5, 0], [0, 1, 0], [0, 0, 1.0]]), (0.0011, 0.006, 0.004), g + 121)); c = mel(c, un + p.poil, 0.85 * so * poil)
    if p.barbe:
        ba = pas(-0.030, -0.048, y) * pas(-0.030, 0.010, z) * pas(0.90, 1.15, np.hypot(x / 0.026, (y + 0.058) / 0.011)); f = bruit(q, (0.0024, 0.0065, 0.0024), g + 122); c = mel(c, un + p.poil * 0.75, ba * (0.40 + 0.22 * f) * (0.75 + 0.45 * fbm(P, 0.02, g + 119))); h = h + 0.0004 * ba * f
    if p.cheveux is not None: ch, f = crins(P, p); c = mel(c, un + p.cheveux * (0.30 + 1.05 * f ** 1.4)[..., None], ch); h = h + 0.0014 * ch * f; b = b * (1 - ch) + 0.10 * ch
    # lèvres noircies, intérieur de la bouche
    m = np.hypot(x / 0.0285, (y + 0.0580 + 0.03 * ax) / 0.0145) + 9 * (z < 0.055); fe = crete(q, (0.0022, 0.016, 0.016), g + 113, 2); le = pas(1.16, 0.90, m + 0.16 * (fbm(P, 0.006, g + 114, 3) - 0.5)); c = mel(c, un + C(112, 78, 70), 0.62 * le); c = mel(c, un + C(58, 30, 28), 0.75 * le * pas(0.70, 0.90, fe)); c = mel(c, un + C(150, 124, 100), 0.45 * le * pas(0.50, 0.70, fbm(P, 0.005, g + 127, 2)) * (1 - pas(0.70, 0.90, fe))); h = h - 0.0007 * le * pas(0.60, 0.90, fe); b = b + (0.10 - b) * le      # lèvres sèches, fendues, qui pèlent
   ; de = pas(0.0016, 0.0002, oeuf(q, (0, -0.0580, 0.0600), (0.0265, 0.0150, 0.0300))) * (z < 0.0845); c = mel(c, mel(un + C(92, 20, 20), un + C(22, 5, 6), pas(0.080, 0.050, z)), de); b = b + (0.34 - b) * de
    # sang : menton, tour de bouche, coulures dans le cou
    d = np.hypot((x - 0.006 * (g % 3 - 1)) / 0.040, (y + 0.082) / 0.032) + 4 * np.maximum(0, 0.035 - z) / 0.035; k = np.clip(0.94 - d + (fbm(P, 0.014, g + 124, 5) - 0.5) * 2.2, 0, 1) * p.sang * (0.65 + 0.55 * fbm(P, 0.006, g + 126, 2)); k = np.maximum(k, coulure(P, TC[1] - 0.070, 0.004, 0.034, 0.24, g + 125) * p.sang * (z > -0.01)); k = np.maximum(k, 0.8 * coulure(P, TC[1] - 0.034, 0.0, 0.012, 0.030, g + 130) * (z > 0.06) * p.sang)
    c = mel(c, sang(P, k, g), 0.94 * pas(0.04, 0.46, k)); b = b + (0.34 - b) * pas(0.15, 0.6, k); h = h + 0.0005 * pas(0.05, 0.5, k)
    if p.joue: c, h, b = plaie(P, oeuf(q, (0.0400 * p.joue, -0.0560, 0.0640), (0.0185, 0.0165, 0.0260)) + 0.0010, c, h, b, g + 140, 0.0055)
    if not p.nez: c, h, b = plaie(P, oeuf(S, (0.0050, -0.0215, 0.0900), (0.0115, 0.0170, 0.0220)), c, h, b, g + 143, 0.0045)
    for i, o, r in trous_crane(p):
        c, h, b = plaie(P, boule(q, o, r), c, h, b, g + 150 + 5 * i, 0.005); tr = np.arctan2(x, z + 0.014) * 0.090; k = coulure(np.stack([tr, P[..., 1], z * 0 + 0.3 * i], -1), TC[1] + o[1] - 0.004, float(np.arctan2(o[0], o[2] + 0.014) * 0.090), 0.011, 0.10, g + 160 + i) * (np.abs(np.arctan2(x, z + 0.014) - np.arctan2(o[0], o[2] + 0.014)) < 0.6); c = mel(c, sang(P, k, g), 0.85 * pas(0.06, 0.45, k)); b = np.maximum(b, 0.34 * k)
    return mel(c, un + C(70, 58, 40), 0.45 * pas(0.50, 0.75, fbm(P, 0.06, g + 170)) * pas(-0.05, -0.16, y)), h, b


def dents(P, p, creux, haut=True):
    q = P - TC; y = (q[..., 1] + (0.049 if haut else 0.069)) * (-1 if haut else 1); un = np.zeros(P.shape); g = p.graine; c = mel(un + C(120, 86, 40), un + C(222, 204, 150), pas(0.000, 0.0075, y)); c = c * (0.80 + 0.35 * fbm(P, 0.005, g + 180, 2))[..., None]
    c = mel(c, un + C(110, 28, 34), pas(0.0008, -0.0016, y + 0.0016 * (bruit(P, 0.004, g + 181) - 0.5))); c = mel(c, un + SANG * 0.9, 0.85 * pas(0.46, 0.62, fbm(P, 0.010, g + 182, 3))); return c, 0 * y, 0.42 + 0 * y


def oeil(P, p, creux, cote):
    o = TC + V(0.0310 * cote, 0.0010, 0.0660); n = (P - o) / 0.0144; g = p.graine; un = np.zeros(P.shape); vise = V(-0.10 * cote, 0.02, 1.0); vise = vise / np.linalg.norm(vise); a = np.degrees(np.arccos(np.clip(n @ vise, -1, 1)))
    c = un + C(172, 152, 112); c = mel(c, un + C(132, 28, 24), 0.80 * pas(0.90, 0.97, crete(P, 0.0050, g + 190, 2)) * pas(24, 60, a)); c = mel(c, un + C(160, 60, 50), 0.6 * pas(52, 78, a)); t = np.arctan2(n[..., 1], n[..., 0]); f = bruit(np.stack([t, a * 0, a * 0], -1), 0.12, g + 191)
    c = mel(c, un + p.iris * (0.75 + 0.55 * f)[..., None], pas(27, 24.5, a)); c = mel(c, un + p.iris * 0.35, 0.8 * pas(3.2, 0.8, np.abs(a - 24.5))); c = mel(c, un + C(12, 10, 10), pas(9.5, 8.0, a)); c = mel(c, un + C(186, 184, 164), 0.85 * p.voile * pas(26, 10, a)); return c * (0.34 + 0.66 * pas(0.75, 0.05, n[..., 1]))[..., None], 0 * a, 0.80 + 0 * a


def cheveux(P, p, creux):
    g = p.graine; q = P - TC; f = bruit(q, (0.0016, 0.030, 0.006), g + 195); un = np.zeros(P.shape); f = 0.5 * f + 0.5 * bruit(q, (0.0009, 0.020, 0.004), g + 198); c = un + p.cheveux * (0.10 + 1.25 * f ** 1.5 + 0.20 * bruit(q, 0.02, g + 196))[..., None]; k = pas(0.60, 0.70, fbm(P, 0.03, g + 197, 4)); return mel(c, un + CROUTE, 0.8 * k), 0.0016 * f, 0.10 + 0.25 * k


def bras(P, p, creux, cote):
    c, h, b = chair(P, p, 0.75); g = p.graine + (0 if cote > 0 else 40); un = np.zeros(P.shape); t = 0.72 if cote > 0 else 0.86; S = P * V(cote, 1, 1); W = V(0.246, 1.150, -0.012) + V(0.054, -0.245, 0.016) * (t - 0.5) * 2
    if cote > 0 or p.graine % 2: c, h, b = plaie(P, oeuf(S, W + V(0.014, 0, 0.018), (0.016, 0.034, 0.016)), c, h, b, g + 210, 0.006); k = coulure(P, W[1] - 0.02, (W[0] + 0.01) * cote, 0.016, 0.13, g + 214); c = mel(c, sang(P, k, g), 0.9 * pas(0.12, 0.35, k)); b = np.maximum(b, 0.5 * k)
    return mel(c, un + C(70, 56, 42), 0.35 * pas(0.5, 0.75, fbm(P, 0.05, g + 216))), h, b


def main(P, p, creux, cote):
    c, h, b = chair(P, p, 1.0); g = p.graine; un = np.zeros(P.shape); S = P * V(cote, 1, 1) - V(0.300, 0.905, 0.004); y = S[..., 1]; c = mel(c, un + C(104, 74, 78), 0.45 * pas(-0.06, -0.15, y)); c = mel(c, un + C(150, 88, 76), 0.4 * np.exp(-((y + 0.082) / 0.008) ** 2))
    k = np.clip(1.15 * pas(-0.02, -0.13, y) + (fbm(P, 0.020, g + 220 + cote, 4) - 0.62) * 2.2, 0, 1) * p.sang; c = mel(c, sang(P, k, g), 0.92 * pas(0.25, 0.6, k)); b = np.where(k > 0.35, 0.55, b); c = mel(c, un + C(44, 34, 26), 0.75 * pas(-0.118, -0.160, y) * fbm(P, 0.010, g + 222)); return c, h, b


# ------------------------------------------------------------------------------------------------ étoffes
def fane(c):
    """Étoffe portée des semaines dehors : couleur passée, un voile de poussière."""
    g = c.mean(-1, keepdims=True); return (g + (c - g) * 0.72) * 0.86 + C(96, 86, 72) * 0.10


def _salir(P, p, c, h, b, g, bas=False):
    """Sang qui a coulé de la bouche sur la poitrine, éclaboussures, boue."""
    un = np.zeros(P.shape); av = (P[..., 2] > -0.02) * p.sang; k = coulure(P, 1.470, 0.0, 0.075, 0.42, g + 300) * av; k = np.maximum(k, np.clip(1.05 - np.hypot(P[..., 0] / 0.085, (P[..., 1] - 1.40) / 0.11) + (fbm(P, 0.03, g + 301, 4) - 0.5) * 1.6, 0, 1) * av); r = np.random.default_rng(g + 5)
    for i in range(3): o = V(r.uniform(-0.12, 0.12), r.uniform(0.55, 0.85) if bas else r.uniform(1.02, 1.30), r.choice((-0.1, 0.1))); k = np.maximum(k, np.clip(1.0 - lg(P - o) / r.uniform(0.04, 0.10) + (fbm(P, 0.025, g + 302 + i, 4) - 0.5) * 1.5, 0, 1) * p.sang)
    c = mel(c, sang(P, k * 0.75, g) * 0.92, 0.93 * pas(0.10, 0.40, k)); b = np.where(k > 0.3, 0.28, b); n = fbm(P, 0.09, g + 310, 5); return mel(c, un + C(96, 74, 50), 0.70 * pas(0.62, 0.80, n + (0.35 * pas(0.35, 0.08, P[..., 1]) if bas else 0))), h, b


def _dechirure(P, p, d, c, h, b, g):
    """Trou dans l'étoffe : la peau blessée dessous, bord effiloché et sombre."""
    d = d + (fbm(P, (0.006, 0.020, 0.006), g, 3) - 0.5) * 0.020; pc, ph, pb = chair(P, p, 0.7); pc, ph, pb = plaie(P, d + 0.007, pc, ph, pb, g + 3, 0.007); c = mel(c, sang(P, 0.7 + 0 * d, g), 0.75 * pas(0.030, 0.004, d + 0.030 * (fbm(P, 0.018, g + 6, 4) - 0.5))); k = pas(0.0008, -0.0008, d); c = c * (1 - 0.50 * pas(0.006, 0.0, d))[..., None]; return mel(c, pc * (0.45 + 0.55 * pas(0.0, -0.012, d))[..., None], k), h - 0.0035 * k + ph * k, b * (1 - k) + pb * k


def p_manche(p, x): return p.manche if np.isscalar(p.manche) else np.where(x > 0, p.manche[0], p.manche[1])


def haut(P, p, creux):
    g = p.graine; un = np.zeros(P.shape); x, y, z = P[..., 0], P[..., 1], P[..., 2]; a = np.arctan2(x, z + 0.02); bl = np.abs(x) > 0.165; l = np.maximum(long_bras(P, 1) * (x > 0), long_bras(P, -1) * (x <= 0)); h = 0.0004 * bruit(P, 0.0022, g + 320); b = 0.05 + 0 * x; t = p.tissu; av = z > 0.02; pm = p_manche(p, x)
    if p.haut == 'chemise':                                                        # flanelle à carreaux, boutons
        tb = np.arctan2(z + 0.008, np.abs(x) - np.interp(y, (0.905, 1.150, 1.425), (0.300, 0.246, 0.182))) * 0.050; ma = l > 0.03; vt = y + 0.75 * z * pas(1.36, 1.44, y); q1, q2 = np.abs(rep(np.where(bl & ma, tb, x), 0.062)), np.abs(rep(np.where(bl & ma, l * 0.55 + 0.018, vt), 0.062)); c = un + t; c = mel(c, un + t * 0.28, 0.58 * pas(0.0165, 0.0145, q1)); c = mel(c, un + t * 0.28, 0.58 * pas(0.0165, 0.0145, q2)); c = mel(c, un + p.tissu2, 0.75 * np.maximum(pas(0.031 - 0.0035, 0.031 - 0.0022, q1), pas(0.031 - 0.0035, 0.031 - 0.0022, q2)))
        h = h + 0.0012 * pas(0.019, 0.016, np.abs(x)) * (z > 0); bo = np.hypot(x, rep(y, 0.085)); k = pas(0.0056, 0.0048, bo) * (z > 0) * (y > 1.0) * (y < 1.45); c = mel(c, un + C(226, 216, 190), k); h = h + 0.0015 * k
    elif p.haut == 'sweat':                                                        # molleton, bords côtelés, poche, cordons
        c = un + t * (0.86 + 0.28 * fbm(P, 0.0060, g + 321, 3))[..., None]; co = (y < 1.005) | ((l > pm - 0.09) & bl); c = np.where(co[..., None], c * (0.72 + 0.30 * (np.sin(np.where(bl, np.arctan2(z, np.abs(x) - 0.27) * 24, a * 70)) > 0))[..., None], c); po = rect2(x, y, 0, 1.12, 0.105, 0.075); c = c * (1 - 0.5 * pas(0.0028, 0.0012, np.abs(po)) * av)[..., None]; h = h + 0.0015 * pas(0.001, -0.003, po) * av
        for s in (-0.030, 0.034): k = pas(0.0042, 0.0030, np.abs(x - s - 0.004 * np.sin(y * 40))) * (z > 0.03) * (y > 1.28) * (y < 1.47); c = mel(c, un + C(214, 206, 188), k); h = h + 0.002 * k
    elif p.haut == 'uniforme':                                                     # vareuse de chemin de fer : deux rangs de boutons, poches, galons, barrette
        c = un + t * (0.88 + 0.24 * fbm(P, 0.004, g + 322, 2))[..., None]; c = c * (1 - 0.55 * pas(0.0035, 0.0018, np.abs(x - 0.040)) * (z > 0) * (y < 1.44))[..., None]; h = h + 0.0016 * pas(0.040, 0.036, x) * (z > 0)
        for s in (0.022, -0.046):
            d = np.hypot(x - s, rep(y - 0.02, 0.095)); k = pas(0.0105, 0.0090, d) * av * (y > 1.02) * (y < 1.40); c = mel(c, un + C(222, 170, 68) * (0.55 + 0.65 * pas(0.0110, 0.0, np.hypot(x - s + 0.003, rep(y - 0.024, 0.095))))[..., None], k); b = np.maximum(b, 0.8 * k); h = h + 0.0040 * k * np.sqrt(np.clip(1 - (d / 0.0105) ** 2, 0, 1))
        k = pas(0.009, 0.007, np.abs(l - pm + 0.10)) * bl; c = mel(c, un + C(206, 158, 62), k * 0.9)
        for s in (1, -1): r = rect2(x, y, 0.082 * s, 1.285, 0.042, 0.040); c = c * (1 - 0.5 * pas(0.0026, 0.0010, np.abs(r)) * av)[..., None]; h = h + 0.0014 * pas(0.001, -0.002, r) * av
        k = pas(0.001, 0, rect2(x, y, 0.082, 1.345, 0.030, 0.0085)) * av; c = mel(c, un + C(222, 170, 68), k); b = np.maximum(b, 0.7 * k); ep = (np.abs(x) > 0.105) & (np.abs(x) < 0.215) & (y > 1.40) & (np.abs(z + 0.02) < 0.045); eb = pas(0.004, 0.002, np.abs(np.abs(z + 0.02) - 0.040)) + pas(0.0045, 0.0030, np.abs(np.abs(x) - 0.185)) + pas(0.0045, 0.0030, np.abs(np.abs(x) - 0.165)); c = np.where(ep[..., None], mel(c * 0.55, un + C(186, 142, 62), np.clip(eb, 0, 1)), c)
    elif p.haut == 'veste':                                                        # cuir, fermeture éclair, poches en biais
        c = un + t * (0.80 + 0.40 * fbm(P, 0.012, g + 323, 4))[..., None]; h = h + 0.0008 * fbm(P, 0.006, g + 324, 2); b = 0.34 + 0 * x; k = pas(0.006, 0.004, np.abs(x - 0.012)) * (z > 0); c = mel(c, un + C(176, 172, 164) * (0.5 + 0.7 * (np.sin(y * 900) > 0))[..., None], k); b = np.maximum(b, 0.8 * k)
        for s in (1, -1): k = pas(0.0032, 0.0018, np.abs((x * s - 0.080) * 0.92 + (y - 1.12) * 0.40)) * (np.abs(y - 1.12) < 0.055) * av; c = mel(c, un + C(176, 172, 164), k)
    else:                                                                          # tricot rayé
        c = un + t * (0.76 + 0.40 * (np.abs(np.sin(np.where(bl, z * 420, x * 420))) ** 0.5) + 0.10 * np.sin(np.where(bl, l * 300, y * 900)))[..., None]; k = np.abs(rep(np.where(bl, l * 0.55, y), 0.16)) < 0.020; c = np.where(k[..., None], c / np.maximum(t, 0.05) * p.tissu2, c)
    if not p.simple: c = fane(c)
    c = c * (0.86 + 0.26 * fbm(P, 0.10, g + 330, 4))[..., None]; c = mel(c, c * 1.35 + 0.02, 0.30 * pas(0.55, 0.75, fbm(P, 0.035, g + 331, 4))); c = c * (1 - 0.35 * pas(0.018, 0.0, pm - l) * bl)[..., None]; c, h, b = _salir(P, p, c, h, b, g); r = np.random.default_rng(g + 9)
    for i in range(p.trous): s = r.choice((-1, 1)); o = V(r.uniform(-0.10, 0.10), r.uniform(1.02, 1.34), 0.105) if i % 2 == 0 else V(0.215 * s, r.uniform(1.22, 1.36), 0.03); c, h, b = _dechirure(P, p, oeuf(P, o, (0.020 + 0.012 * r.random(), 0.034 + 0.02 * r.random(), 0.05)), c, h, b, g + 340 + 7 * i)
    return c, h, b


def bas(P, p, creux):
    g = p.graine; un = np.zeros(P.shape); x, y, z = P[..., 0], P[..., 1], P[..., 2]; h = 0.0004 * bruit(P, 0.0020, g + 350); b = 0.05 + 0 * x; cx = np.interp(y, (0.085, 0.50, 0.90), (0.116, 0.108, 0.092)); a = np.arctan2(np.abs(x) - cx, z)
    if p.bas == 'jean':
        c = un + p.jean * (0.80 + 0.40 * bruit(P, (0.0016, 0.03, 0.0016), g + 351))[..., None]; us = np.exp(-((a) / 0.9) ** 2) * (0.35 + 0.65 * np.exp(-((y - 0.56) / 0.20) ** 2)); c = mel(c, un + C(168, 182, 196), 0.55 * us * (0.5 + 0.6 * fbm(P, 0.03, g + 352)))
        for q in (1.5708, -1.5708):
            w = np.abs((a - q) * 0.06); c = c * (1 - 0.55 * pas(0.0022, 0.0010, w))[..., None]
            if q > 0: c = mel(c, un + C(196, 134, 60), 0.8 * pas(0.0012, 0.0006, np.abs(w - 0.006)) * (np.sin(y * 1400) > -0.2))
        po = np.abs(np.hypot(np.abs(x) - 0.135, y - 1.02) - 0.075); c = mel(c, un + C(196, 134, 60), 0.75 * pas(0.0016, 0.0008, po) * (z > 0.02) * (np.sin(y * 1400) > -0.2)); c = c * (1 - 0.4 * pas(0.003, 0.001, np.abs(po - 0.004)) * (z > 0.02))[..., None]
    else: c = un + p.jean * (0.88 + 0.24 * fbm(P, 0.005, g + 353, 2))[..., None]; k = pas(0.0025, 0.0010, np.abs(np.abs(x) - cx)) * (z > 0) * (y < 0.85); c = c * (1 + 0.25 * k)[..., None]; h = h + 0.0014 * k
    ce = np.abs(y - 1.005) < 0.018; c = np.where(ce[..., None], un + C(58, 40, 28) * (0.8 + 0.4 * bruit(P, 0.006, g + 354))[..., None], c); k = pas(0.001, 0, np.abs(rect2(x, y, 0, 1.005, 0.026, 0.020)) - 0.0040) * (z > 0.03); c = mel(c, un + C(206, 170, 92), k); b = np.maximum(np.where(ce, 0.3, b), 0.8 * k)
    if not p.simple: c = fane(c)
    c = c * (0.84 + 0.30 * fbm(P, 0.10, g + 355, 4))[..., None]; k = pas(0.34, 0.06, y + 0.12 * (fbm(P, 0.05, g + 356, 4) - 0.5)); c = mel(c, un + C(104, 80, 54) * (0.8 + 0.4 * fbm(P, 0.012, g + 357))[..., None], 0.80 * k); c, h, b = _salir(P, p, c, h, b, g + 50, True); q = 1 if g % 2 else -1
    return _dechirure(P, p, oeuf(P, (0.108 * q, 0.505, 0.060), (0.030, 0.026, 0.04)), c, h, b, g + 370)


def pied(P, p, creux, cote):
    g = p.graine; un = np.zeros(P.shape); S = P * V(cote, 1, 1) - V(0.116, 0, 0); x, y, z = S[..., 0], S[..., 1], S[..., 2]; c = un + p.cuir * (0.70 + 0.60 * fbm(P, 0.020, g + 380, 4))[..., None]; h = 0.0008 * fbm(P, 0.008, g + 381, 2); b = 0.28 + 0 * x
    se = y < 0.026; c = np.where(se[..., None], un + C(48, 42, 38), c); b = np.where(se, 0.05, b); la = (np.abs(x) < 0.020) & (z > -0.01) & (z < 0.085) & (y > 0.05); k = pas(0.0030, 0.0018, np.abs(rep(z, 0.018))); c = np.where(la[..., None], mel(c * 0.55, un + C(196, 184, 160), k), c); h = h + 0.0018 * k * la
    c = c * (1 - 0.5 * pas(0.0020, 0.0008, np.abs(z - 0.115 - 0.4 * np.abs(x))))[..., None]; bo = pas(0.105, 0.030, y + 0.06 * (fbm(P, 0.03, g + 382, 4) - 0.5)); return mel(c, un + C(116, 90, 60) * (0.75 + 0.5 * fbm(P, 0.010, g + 383))[..., None], 0.85 * bo), h, b * (1 - bo)
