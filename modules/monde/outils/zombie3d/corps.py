"""Le corps : tête, dents, yeux, torse, bras, mains, jambes, pieds, vêtements. Une « personne » règle les proportions et les plaies."""
import numpy as np
from formes import *

# articulations (repos) : le même enchaînement que le personnage de Minecraft (tête, corps, bras, jambes), avec coudes, genoux, mâchoire…
OS = [('hanches', None, (0, 0.94, 0)), ('torse', 'hanches', (0, 1.04, 0)), ('cou', 'torse', (0, 1.475, -0.030)), ('tete', 'cou', (0, 1.590, -0.018)), ('machoire', 'tete', (0, 1.672, 0.000)),
      ('bras_g', 'torse', (0.182, 1.425, -0.010)), ('avantbras_g', 'bras_g', (0.246, 1.150, -0.012)), ('main_g', 'avantbras_g', (0.300, 0.905, 0.004)), ('doigts_g', 'main_g', (0.318, 0.820, 0.008)),
      ('bras_d', 'torse', (-0.182, 1.425, -0.010)), ('avantbras_d', 'bras_d', (-0.246, 1.150, -0.012)), ('main_d', 'avantbras_d', (-0.300, 0.905, 0.004)), ('doigts_d', 'main_d', (-0.318, 0.820, 0.008)),
      ('cuisse_g', 'hanches', (0.092, 0.920, 0)), ('tibia_g', 'cuisse_g', (0.108, 0.500, 0.004)), ('pied_g', 'tibia_g', (0.116, 0.085, -0.012)),
      ('cuisse_d', 'hanches', (-0.092, 0.920, 0)), ('tibia_d', 'cuisse_d', (-0.108, 0.500, 0.004)), ('pied_d', 'tibia_d', (-0.116, 0.085, -0.012))]
NUM = {n: i for i, (n, _, _) in enumerate(OS)}
PIV = np.array([p for _, _, p in OS], float)
TC = V(0, 1.690, 0)                                                              # milieu de la tête


class Personne:
    def __init__(s, **k):
        s.maigre = 1.0; s.nez = True; s.joue = 1; s.graine = 1; s.ventre = 0.0; s.cheveux = None; s.femme = False; s.bouche = 0.0; s.oreille = True; s.crane = False; s.barbe = False; s.simple = False; s.tete_forte = 1.13; s.travers = {}
        s.haut = 'chemise'; s.bas = 'jean'; s.manche = 0.80; s.pieds = 'chaussures'; s.casquette = False
        s.__dict__.update(k)



def visage(P, p, inverse=False):
    """Le crâne propre à chacun : passe d'un point du visage réel au visage type (ou l'inverse). travers : machoire (mètres, de côté), oeil (l'orbite
    gauche plus basse), nez (de côté), penche (toute la face de guingois), large, long, front, menton (largeur du bas du visage)."""
    t = p.travers
    if not t: return P
    def aller(P):
        q = P - TC; x, y, z = q[..., 0].copy(), q[..., 1].copy(), q[..., 2].copy(); av = pas(-0.05, 0.03, z); bas_ = pas(-0.012, -0.095, y); w = pas(-0.130, -0.100, y)          # rien sous le menton : le cou ne bouge pas
        x = x - t.get('machoire', 0) * bas_ * av * w - t.get('nez', 0) * np.exp(-((y + 0.022) / 0.018) ** 2) * pas(0.065, 0.095, z) - t.get('penche', 0) * y * av * w
        y = y + t.get('oeil', 0) * np.exp(-((x - 0.031) / 0.017) ** 2 - ((y - 0.002) / 0.024) ** 2) * pas(0.02, 0.05, z) - t.get('pommette', 0) * np.exp(-((x + 0.046) / 0.020) ** 2 - ((y + 0.014) / 0.022) ** 2) * pas(0.0, 0.04, z)
        x = x / (1 + (t.get('large', 1) - 1) * w + (t.get('menton', 1) - 1) * bas_ * w); hy = np.where(y < 0, t.get('long', 1), t.get('front', 1)); y = y / (1 + (hy - 1) * w); return TC + np.stack([x, y, z], -1)
    if not inverse: return aller(P)
    Q = P.copy()
    for _ in range(12): Q = Q + (P - aller(Q))
    return Q


def tete(P, p):
    """Peau de la tête et du cou (sans yeux ni dents)."""
    q = P - TC; S = sym(q); g = p.graine; m = p.maigre
    d = oeuf(q, (0, 0.034, -0.014), (0.0765, 0.084, 0.0945)); d = union(d, oeuf(q, (0, 0.036, 0.026), (0.063, 0.058, 0.060)), 0.02)
    d = union(d, oeuf(q, (0, -0.030, 0.030), (0.054, 0.072, 0.054)), 0.025)
    mach = union(os_(S, (0.058, -0.040, -0.004), (0.050, -0.074, 0.018), 0.0125), os_(S, (0.050, -0.074, 0.018), (0.016, -0.104, 0.064), 0.0125, 0.0115), 0.01); mach = union(mach, oeuf(q, (0, -0.104, 0.066), (0.020, 0.013, 0.014)), 0.014)
    d = union(d, mach, 0.024); d = union(d, oeuf(q, (0, -0.075, 0.045), (0.040, 0.034, 0.036)), 0.02)
    d = union(d, oeuf(S, (0.0455, -0.012, 0.0515), (0.0185, 0.0115, 0.022)), 0.014)                                     # pommettes
    d = ote(d, oeuf(S, (0.058, -0.046, 0.046), (0.0105 + 0.004 * m, 0.023, 0.021)), 0.018)                              # joues creuses
    d = ote(d, oeuf(S, (0.0785, 0.026, 0.036), (0.0085, 0.024, 0.024)), 0.018)                                          # tempes
    d = union(d, os_(S, (0.007, 0.0205, 0.0860), (0.047, 0.0225, 0.0670), 0.0085, 0.0070), 0.012)                       # arcades
    d = ote(d, oeuf(S, (0.0315, 0.0015, 0.0905), (0.0215, 0.0150, 0.0190)), 0.009)                                      # orbites
    d = ote(d, os_(S, (0.020, -0.013, 0.085), (0.043, -0.017, 0.072), 0.0035), 0.010)                                    # cernes
    # paupières : une coque autour de l'œil, fendue
    o = V(0.0310, 0.0010, 0.0660); e = lg(S - o); fente = np.abs((S[..., 1] - 0.0012) - 0.10 * (S[..., 0] - 0.031)) - 0.0056 * np.where(q[..., 0] > 0, p.travers.get('paup_g', 1), p.travers.get('paup_d', 1)) * np.sqrt(np.clip(1 - ((S[..., 0] - 0.031) / 0.0150) ** 2, 0, 1)); pau = np.maximum(e - 0.0160, -np.minimum(e - 0.0145, 1)); pau = np.maximum(pau, -np.maximum(fente, -(S[..., 2] - 0.066)))
    d = union(d, pau, 0.0035)
    # nez
    n = os_(q, (0, 0.014, 0.0800), (0, -0.018, 0.1010), 0.0070, 0.0085); n = union(n, boule(q, (0, -0.0245, 0.1035), 0.0100), 0.008); n = union(n, oeuf(S, (0.0110, -0.0275, 0.0930), (0.0068, 0.0062, 0.0085)), 0.006)
    if p.nez: d = union(d, n, 0.009); d = ote(d, oeuf(S, (0.0052, -0.0345, 0.0985), (0.0034, 0.0045, 0.0060)), 0.002)
    else:                                                                        # rongé : le trou en cœur du crâne, la peau en lambeaux autour
        d = union(d, os_(q, (0, 0.014, 0.0800), (0, 0.000, 0.0900), 0.0070, 0.0065), 0.009); d = ote(d, union(oeuf(S, (0.0060, -0.0250, 0.0880), (0.0055, 0.0120, 0.0200)), boule(q, (0, -0.012, 0.094), 0.0045), 0.004), 0.003)
    # bouche entrouverte : cavité, lèvres rétractées
    d = ote(d, oeuf(q, (0, -0.0580, 0.0600), (0.0265, 0.0150, 0.0300)), 0.002); u = q + np.stack([0 * q[..., 0], 0.03 * np.abs(q[..., 0]), 0 * q[..., 0]], -1); d = ote(d, oeuf(u, (0, -0.0580, 0.0830), (0.0255, 0.0062, 0.0300)), 0.004)
    d = union(d, union(os_(S, (0, -0.0490, 0.0866), (0.0140, -0.0500, 0.0830), 0.0030), os_(S, (0.0140, -0.0500, 0.0830), (0.0265, -0.0585, 0.0712), 0.0029, 0.0022), 0.004) - 0.0016 * (crete(q, (0.0026, 0.020, 0.020), g + 15, 2) - 0.5), 0.005)
    d = union(d, union(os_(S, (0, -0.0676, 0.0852), (0.0135, -0.0668, 0.0816), 0.0034), os_(S, (0.0135, -0.0668, 0.0816), (0.0265, -0.0595, 0.0708), 0.0031, 0.0022), 0.004) - 0.0018 * (crete(q, (0.0028, 0.020, 0.020), g + 16, 2) - 0.5), 0.005)
    if p.joue:                                                                   # joue arrachée jusqu'aux molaires
        b = oeuf(q, (0.0400 * p.joue, -0.0560, 0.0640), (0.0170, 0.0150, 0.0230)); d = ote(d, b + (fbm(q, 0.012, g + 40, 3) - 0.5) * 0.012, 0.0018)
    if p.oreille:
        u = S - V(0.0775, -0.002, -0.010); u = np.stack([u[..., 0] - 0.22 * u[..., 2] * -1, u[..., 1] - 0.25 * u[..., 2], u[..., 2]], -1); e = oeuf(u, (0, 0, 0), (0.0085, 0.0300, 0.0175)); e = ote(e, oeuf(u, (0.0085, 0.004, 0.002), (0.0045, 0.0190, 0.0095)), 0.003); d = union(d, e, 0.005)
    # cou : colonne, tendons, larynx
    c = os_(P, (0, 1.640, -0.028), (0, 1.440, -0.040), 0.0500, 0.0560); c = union(c, os_(sym(P), (0.047, 1.640, -0.030), (0.016, 1.470, 0.016), 0.0095, 0.0085), 0.012); c = union(c, oeuf(P, (0, 1.545, 0.020), (0.012, 0.018, 0.013)), 0.010)
    d = union(d, c, 0.018)
    if p.simple: return d                                                       # version stylisée : volumes francs, sans rides ni plaies
    # rides, plis, chair bosselée
    d = d - 0.0022 * (fbm(q, 0.030, g, 3) - 0.5) - 0.0013 * (crete(q, (0.040, 0.008, 0.040), g + 5) - 0.6) * pas(0.02, 0.06, q[..., 1]) * pas(0.03, 0.07, q[..., 2])
    for i in range(3 + g % 2):                                                   # plaies creusées dans le cuir chevelu et le front
        r = np.random.default_rng(g * 31 + i); a, b = r.uniform(-1.4, 1.4), r.uniform(0.3, 1.2); c = V(np.sin(a) * np.cos(b) * 0.078, 0.034 + np.sin(b) * 0.084, -0.014 + np.cos(a) * np.cos(b) * 0.095); d = ote(d, boule(q, c, r.uniform(0.007, 0.014)) + (fbm(q, 0.010, g + 60 + i, 2) - 0.5) * 0.008, 0.003)
    return d


def dents(P, p, haut=True):
    """Arc de dents dans la gencive."""
    q = P - TC; y0 = -0.0490 if haut else -0.0690; s = 1 if haut else -1
    ang = np.arctan2(q[..., 0], (q[..., 2] - 0.048) * 1.0); d = 1.0 * np.ones(len(q)); x = np.abs(q[..., 0]); arc = np.hypot(q[..., 0] / 0.0245, (q[..., 2] - 0.0470) / 0.0330); g = np.maximum(np.abs(arc - 1) * 0.026 - 0.0040, np.abs(q[..., 1] - y0 - 0.004 * s) - 0.0060); g = np.maximum(g, 0.040 - q[..., 2])
    d = union(d, g, 0)
    for i in range(6):
        t = (i + 0.5) * 0.255; r = np.random.default_rng(p.graine * 100 + i + 50 * haut)
        for c in (1, -1):
            if r.random() < 0.13: continue
            o = V(np.sin(t) * 0.0245 * c, y0 - 0.0045 * s, 0.0470 + np.cos(t) * 0.0330); l = (0.0082 if i < 1 else 0.0095 if i == 2 else 0.0074) * r.uniform(0.85, 1.12); w = 0.0036 if i < 3 else 0.0046
            u = q - o; ca, sa = np.cos(t * c + r.normal(0, 0.10)), np.sin(t * c); v = np.stack([u[..., 0] * ca - u[..., 2] * sa, u[..., 1], u[..., 0] * sa + u[..., 2] * ca], -1)
            d = union(d, pave(v, (0, 0, 0), (w, l, 0.0026), 0.0022), 0.0008)
    return d


def oeil(P, c): return boule(P, TC + V(0.0310 * c, 0.0010, 0.0660), 0.0144)


def cheveux(P, p):
    """Masse de cheveux ras ou gras, plaquée, trouée par plaques."""
    q = P - TC; g = p.graine; long = 0.075 if p.femme else 0.0; d = oeuf(q, (0, 0.036, -0.016), (0.0800, 0.0880, 0.0985))
    if p.femme: d = union(d, oeuf(q, (0, -0.030, -0.045), (0.078, 0.110, 0.062)), 0.03)                                  # cheveux longs, dans le dos
    d = d + 0.0022 - 0.0075 * (crete(q, (0.008, 0.05, 0.022), g + 3, 3) - 0.35); x, y, z = q[..., 0], q[..., 1], q[..., 2]
    ligne = np.where(z > 0.0, 0.050 + 0.10 * z, 0.050 + 1.00 * z - long)                                                 # naissance des cheveux : haute devant, basse derrière
    ligne = np.maximum(ligne, -0.055 - long * 1.4); d = np.maximum(d, (ligne - y + 0.016 * (fbm(q, (0.014, 0.040, 0.014), g + 8, 2) - 0.5)) * 0.7)
    return d


def _bras(P, c, r0, r1, r2, a=0.0, b=1.0):
    """Bras de l'épaule (0) au coude (0,5) au poignet (1)."""
    S = P * V(c, 1, 1); E, C, W = V(0.182, 1.425, -0.010), V(0.246, 1.150, -0.012), V(0.300, 0.905, 0.004); d = os_(S, E, C, r0, r1)
    if b >= 1.0: return union(d, os_(S, C, W, r1 * 0.98, r2), 0.02)
    f = (b - 0.5) * 2; return union(d, os_(S, C, C + (W - C) * f, r1 * 0.98, r1 * 0.98 + (r2 - r1) * f), 0.02)


def long_bras(P, c):
    """Abscisse le long du bras (0 épaule, 0,5 coude, 1 poignet)."""
    S = P * V(c, 1, 1); E, C, W = V(0.182, 1.425, -0.010), V(0.246, 1.150, -0.012), V(0.300, 0.905, 0.004); a = ((S - E) @ (C - E)) / ((C - E) @ (C - E)); b = ((S - C) @ (W - C)) / ((W - C) @ (W - C)); return np.where(a < 1, a * 0.5, 0.5 + 0.5 * np.maximum(b, 0))


def avant_bras(P, c, p):
    """Peau du bras (visible sous la manche déchirée) : muscles fondus, os du poignet, tendons."""
    S = P * V(c, 1, 1); d = _bras(P, c, 0.036, 0.0300, 0.0205); d = union(d, oeuf(S, (0.262, 1.075, -0.004), (0.030, 0.075, 0.031)), 0.02); d = union(d, oeuf(S, (0.302, 0.915, -0.004), (0.022, 0.018, 0.017)), 0.010)
    for x in (-0.007, 0.004, 0.012): d = union(d, os_(S, (0.283 + x, 1.00, 0.014), (0.302 + x, 0.89, 0.016), 0.0045), 0.006)
    return d - 0.0016 * (fbm(S, 0.030, p.graine + 13, 3) - 0.5)


def main(P, c, p):
    """Main crispée : paume, quatre doigts en griffe, pouce ; dos osseux, ongles."""
    S = P * V(c, 1, 1); o = V(0.300, 0.905, 0.004); d = pave(S - o, (0.012, -0.046, 0.004), (0.0135, 0.043, 0.0400), 0.0120); d = union(d, os_(S - o, (0, 0.012, 0), (0.008, -0.030, 0.002), 0.0215, 0.020), 0.014)
    for i, (z, L, dy) in enumerate(((0.0330, 0.074, 0.004), (0.0115, 0.084, 0.0), (-0.0105, 0.078, 0.002), (-0.0310, 0.062, 0.009))):
        a = o + V(0.015, -0.082 + dy, z); q = a; di = V(0.10, -1.0, 0.10 * np.sign(z)); an = 0.18 + 0.07 * i
        for k, (l, r0, r1) in enumerate(((0.46, 0.0092, 0.0080), (0.31, 0.0082, 0.0070), (0.23, 0.0070, 0.0056))):
            t = an + 0.42 * k; v = V(-np.sin(t), -np.cos(t), 0.06 * np.sign(z)); v = v / np.linalg.norm(v); n = q + v * L * l; d = union(d, os_(S, q, n, r0, r1), 0.0035); d = union(d, boule(S, q, r0 * 1.12), 0.004); q = n
        d = union(d, oeuf(S - q - V(0.0040, -0.001, 0), (0, 0, 0), (0.0035, 0.0085, 0.0050)), 0.002)
    a = o + V(0.004, -0.030, 0.038)
    for v, r0, r1 in ((V(-0.012, -0.030, 0.022), 0.0125, 0.0098), (V(-0.016, -0.026, 0.004), 0.0098, 0.0080), (V(-0.010, -0.018, -0.004), 0.0080, 0.0058)): d = union(d, os_(S, a, a + v, r0, r1), 0.006); a = a + v
    for z in (0.030, 0.010, -0.010, -0.029): d = union(d, os_(S - o, (0.022, -0.012, z * 0.5), (0.0245, -0.080, z), 0.0036), 0.006)
    return d - 0.0010 * (fbm(S, 0.012, p.graine + 14, 3) - 0.5)


def plis(P, axe, taille, amp, g):
    """Plis de tissu en travers d'un membre : longs, irréguliers."""
    q = P + 0.05 * np.stack([fbm(P, 0.10, g + 1, 2), fbm(P, 0.10, g + 2, 2), fbm(P, 0.10, g + 3, 2)], -1); return amp * (crete(q, taille, g, 3) - 0.45)


def torse(P, p, large=0.0):
    f = 0.92 if p.femme else 1.0; S = sym(P); d = oeuf(P, (0, 1.290, -0.004), (0.158 * f, 0.200, 0.104)); d = union(d, oeuf(P, (0, 1.075, 0.004), (0.136 * f + 0.03 * p.ventre, 0.170, 0.092 + 0.06 * p.ventre)), 0.05); d = union(d, oeuf(P, (0, 0.945, -0.002), (0.150, 0.105, 0.104)), 0.04)
    d = union(d, os_(S, (0.050, 1.458, -0.022), (0.180, 1.425, -0.012), 0.050, 0.052), 0.045); d = union(d, oeuf(P, (0, 1.440, -0.030), (0.090, 0.050, 0.060)), 0.03)
    if p.femme: d = union(d, oeuf(S, (0.062, 1.295, 0.072), (0.050, 0.052, 0.042)), 0.03)
    return d - large


def jambe(P, c, r0, r1, r2):
    S = P * V(c, 1, 1); return union(os_(S, (0.092, 0.900, -0.002), (0.108, 0.500, 0.006), r0, r1), os_(S, (0.108, 0.500, 0.006), (0.116, 0.085, -0.014), r1 * 0.96, r2), 0.03)


def pantalon(P, p):
    S = sym(P); g = p.graine; d = union(jambe(P, 1, 0.0800, 0.0590, 0.0560), jambe(P, -1, 0.0800, 0.0590, 0.0560), 0.012); d = union(d, oeuf(P, (0, 0.950, -0.004), (0.150 + 0.02 * p.ventre, 0.110, 0.108 + 0.04 * p.ventre)), 0.045); d = union(d, oeuf(S, (0.060, 0.900, -0.062), (0.070, 0.075, 0.055)), 0.03)
    y = P[..., 1]; am = 0.0055 + 0.0060 * np.exp(-((y - 0.50) / 0.09) ** 2) + 0.0110 * np.exp(-((y - 0.16) / 0.10) ** 2) + 0.0055 * np.exp(-((y - 0.88) / 0.08) ** 2)
    d = d - plis(P, 1, (0.16, 0.036, 0.16), am, g + 70); return inter(d, np.maximum(0.070 - y + 0.02 * (fbm(P, 0.03, g + 71, 3) - 0.5), y - 1.035), 0.004)


def haut(P, p):
    """Vêtement du haut (corps et manches) : ouvert au col, déchiré au bas des manches."""
    g = p.graine; d = torse(P, p, 0.012); r = {'sweat': 0.010, 'veste': 0.010, 'chemise': 0.004, 'pull': 0.007}.get(p.haut, 0.004)
    for c in (1, -1): d = union(d, _bras(P, c, 0.0500 + r, 0.0420 + r, 0.0350 + r), 0.035)
    y = P[..., 1]; S = sym(P); am = 0.0045 + 0.0060 * np.exp(-((y - 1.02) / 0.07) ** 2) + 0.0050 * np.exp(-(lg(S - V(0.15, 1.33, 0.02)) / 0.07) ** 2) + 0.0060 * np.exp(-(lg(S - V(0.246, 1.150, 0)) / 0.055) ** 2)
    d = d - plis(P, 1, (0.15, 0.040, 0.15), am, g + 80) - r * 0.4
    col = os_(P, (0, 1.62, 0.000), (0, 1.44, -0.010), 0.066 if p.haut != 'sweat' else 0.072); d = ote(d, col, 0.006)
    if p.haut in ('sweat',):                                                       # capuche tombée dans le dos
        k = oeuf(P, (0, 1.470, -0.082), (0.105, 0.060, 0.058)); k = ote(k, oeuf(P, (0, 1.515, -0.060), (0.080, 0.050, 0.050)), 0.010); d = union(d, k - 0.004 * crete(P, 0.05, g + 84), 0.020)
    if p.haut in ('chemise', 'veste', 'uniforme'):                                 # col rabattu
        a = np.arctan2(P[..., 0], P[..., 2] + 0.02); rr = np.hypot(P[..., 0], (P[..., 2] + 0.012)); hy = 1.488 - 0.030 * np.cos(a); k = np.maximum(np.abs(rr - 0.0760) - 0.0060, np.abs(y - hy) - 0.022); k = np.where(np.abs(a) < 0.22, 1.0, k); d = union(d, k, 0.006)
    if p.haut in ('veste', 'uniforme'): k = np.maximum(np.abs(P[..., 0] - 0.012) - 0.010, np.abs(d) - 0.006); d = np.where(P[..., 2] > 0, union(d, np.maximum(k, np.abs(y - 1.20) - 0.21), 0.003), d)
    bas = 0.945 + 0.022 * (fbm(P, 0.035, g + 81, 3) - 0.5) + (0.03 if p.haut == 'sweat' else 0.0); d = inter(d, bas - y, 0.004)
    for c in (1, -1):                                                             # manche arrachée
        l = long_bras(P, c); m = p.manche if np.isscalar(p.manche) else p.manche[0 if c > 0 else 1]; q = (P[..., 0] * c > 0.13) & (y < 1.44); f = (l - m) * 0.30 + 0.030 * (fbm(P, (0.018, 0.05, 0.018), g + 82, 3) - 0.5); d = np.where(q, np.maximum(d, f), d)
    return d


def chaussure(P, c, p):
    S = P * V(c, 1, 1) - V(0.116, 0, 0); q = np.stack([S[..., 0] * 1.0 - 0.10 * (S[..., 2]) * 1.0, S[..., 1], S[..., 2]], -1); h = 0.150 if p.pieds == 'bottes' else 0.095
    d = oeuf(q, (0, 0.040, 0.075), (0.050, 0.042, 0.122)); d = union(d, oeuf(q, (0, 0.045, -0.030), (0.040, 0.048, 0.055)), 0.03); d = union(d, os_(q, (0, 0.060, -0.022), (0, h, -0.020), 0.043, 0.049), 0.03); d = np.maximum(d, 0.020 - q[..., 1])
    d = np.maximum(d, q[..., 1] - h); s = np.maximum(np.maximum(oeuf(q, (0, 0.03, 0.040), (0.055, 0.2, 0.170)), q[..., 1] - 0.026), -q[..., 1]); d = union(d, s, 0.002)
    return d - 0.0025 * (crete(P, (0.06, 0.02, 0.03), p.graine + 90) - 0.5) * pas(0.03, 0.05, q[..., 1])
