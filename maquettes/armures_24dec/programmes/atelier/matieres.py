"""Matières et motifs des tenues : couleur de chaque point d'étoffe d'après sa place (P : 3D, UC : le long du tissu). Couleurs sRGB 0..1."""
import numpy as np
from coupe import bruit
F = np.float32
def hx(c):
    if isinstance(c, str): c = c.lstrip("#"); return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], F)
    return np.array(c, F)
def lisse(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): t = np.asarray(t, F); return a + (b - a) * (t[:, None] if t.ndim == 1 else t)
def plein(n, c): return np.broadcast_to(hx(c), (n, 3)).astype(F).copy()
def uc3(U, g=0.0): return np.column_stack([U[:, 0], U[:, 1], np.full(len(U), g)]).astype(F)
def sat(c, k): l = c @ np.array([.3, .59, .11], F); return np.clip(l[:, None] + (c - l[:, None]) * k, 0, 1)

class M:
    """Matière : couleur(P, N, U) + réglages d'ombre et d'usure."""
    def __init__(s, coul, grain=0.03, tache=0.05, tf=0.35, usure=0.25, uc=None, ulum=1.35, seuil=0.05, crasse=0.35, cc="#2a2119", metal=0.0, brillant=0.0, dur=20, relief=0.7, hauteur=None, creux=1.0, boue=0.0, verre=None, lueur=0.0, alpha=None, aretes=0.0, lignes=.05):
        s.__dict__.update({k: v for k, v in locals().items() if k != "s"})

# ---------------------------------------------------------------- motifs
def uni(c): return lambda P, N, U: plein(len(P), c)
def melange(c1, c2, f=0.5, oct=3, s=(-0.25, 0.25), g=3):
    """Deux tons fondus (délavé, vieilli)."""
    return lambda P, N, U: mix(plein(len(P), c1), hx(c2), lisse(bruit(P, f, oct, .55, 0, g), *s))
def camo(cs, f=0.2, g=1, et=(1.0, 1.7, 1.0), dur=0.02, seuils=(0.08, 0.2, 0.3), oct=2, rug=0.5, tordu=1.2):
    """Taches à bords nets (forêt, désert) : cs[0] fond puis une couche par couleur."""
    def k(P, N, U):
        W = np.column_stack([bruit(P, .25, 2, .5, 0, g + 50 + i) for i in range(3)]) * tordu; Q = P + W; c = plein(len(P), cs[0])
        for i, x in enumerate(cs[1:]):
            b = bruit(Q, tuple(f * e * (1 + .18 * i) for e in et), oct, rug, 0, g + 7 * i); t = seuils[min(i, len(seuils) - 1)]; c = mix(c, hx(x), lisse(b, t - dur, t + dur))
        return c
    return k
def numerique(cs, pas=0.5, f=0.24, g=1, seuils=(0.03, 0.17, 0.3), et=(1, 1.5, 1), oct=3):
    """Camouflage à pixels."""
    def k(P, N, U):
        q = np.column_stack([np.floor(U[:, 0] / pas), np.floor(U[:, 1] / pas), np.zeros(len(U))]).astype(F) * pas; c = plein(len(P), cs[0])
        for i, x in enumerate(cs[1:]):
            b = bruit(q, tuple(f * e * (1 + .15 * i) for e in et), oct, .62, 0, g + 7 * i) + .16 * (bruit(q, 1 / pas, 1, .5, 3, g + i) - .5); c = mix(c, hx(x), (b > seuils[min(i, len(seuils) - 1)]).astype(F))
        return c
    return k
def tigre(fond, bandes, sombre, g=1, f=(0.13, 0.62, 0.13)):
    """Rayures de tigre (jungle)."""
    def k(P, N, U):
        W = np.column_stack([np.zeros(len(P)), bruit(P, .33, 2, .5, 0, g + 9) * 1.7, np.zeros(len(P))]); Q = P + W; c = plein(len(P), fond)
        c = mix(c, hx(bandes), lisse(bruit(Q, f, 2, .5, 0, g + 3), .02, .07)); return mix(c, hx(sombre), lisse(bruit(Q + (3, 1.1, 0), (f[0], f[1] * 1.15, f[2]), 2, .55, 0, g + 5), .14, .18))
    return k
def ecossais(fond, b1, b2, pas=2.6, fin=None):
    """Carreaux de chemise de bûcheron."""
    def k(P, N, U):
        c = plein(len(P), fond)
        for i in (0, 1):
            t = np.mod(U[:, i], pas) / pas; c = c * mix(np.ones((len(P), 1), F), hx(b1)[None] / np.maximum(hx(fond), .05), ((t < .46)).astype(F) * .62)
            if fin: c = mix(c, hx(fin), (np.abs(t - .73) < .035).astype(F) * .75)
            c = mix(c, hx(b2), (np.abs(t - .23) < .05).astype(F) * .55)
        return np.clip(c * (1 + .06 * (np.mod(np.floor(U.sum(1) * 6), 2) - .5))[:, None], 0, 1)
    return k
def denim(c="#3f618f", clair="#8fa9c4", g=2, zones=()):
    """Toile de jean : chiné, délavé aux frottements ; zones : (y0, y1) plus claires."""
    def k(P, N, U):
        b = bruit(P, .45, 3, .55, 0, g); t = lisse(b, -.15, .55) * .5
        for a, z in zones: t = t + .5 * np.exp(-((P[:, 1] - (a + z) / 2) / (z - a)) ** 2 * 2.2) * (P[:, 2] < 0)
        co = mix(plein(len(P), c), hx(clair), np.clip(t, 0, .85)); q = np.mod((U[:, 0] + U[:, 1]) * 5.5, 1); return np.clip(co * (1 + .07 * (q - .5) + .10 * (bruit(uc3(U), (9, 2.2, 1), 1, .5, 0, g + 3)))[:, None], 0, 1)
    return k
def rayures(cs, pas=1.0, sens=1, dur=0.06, parts=None):
    """Bandes de couleurs le long du tissu."""
    def k(P, N, U):
        t = np.mod(U[:, sens] / pas, 1) * (sum(parts) if parts else len(cs)); c = plein(len(P), cs[0]); a = 0
        for i, x in enumerate(cs):
            z = parts[i] if parts else 1
            if i: c = mix(c, hx(x), ((t >= a) & (t < a + z)).astype(F))
            a += z
        return c
    return k
def pois(fond, c, pas=0.75, r=0.2):
    def k(P, N, U):
        q = np.floor(U[:, 1] / pas); x = np.mod(U[:, 0] / pas + .5 * np.mod(q, 2), 1) - .5; y = np.mod(U[:, 1] / pas, 1) - .5; return mix(plein(len(P), fond), hx(c), 1 - lisse(np.hypot(x, y), r * .8, r * 1.2))
    return k
def keffieh(fond, c, pas=0.55):
    """Chèche à damier de fils croisés."""
    def k(P, N, U):
        x, y = U[:, 0] / pas, U[:, 1] / pas; a = (np.abs(np.mod(x, 1) - .5) < .24) & (np.abs(np.mod(y, 1) - .5) < .24); b = np.mod(np.floor(x) + np.floor(y), 2) == 0
        z = bruit(P, .3, 2, .5, 0, 4) > -.05; co = mix(plein(len(P), fond), hx(c), (a & (b | z)).astype(F) * .85); e = np.mod(U[:, 1], 6.0); return mix(co, hx(c), ((e > .25) & (e < .55)).astype(F) * .7)
    return k
def ecailles(cs, l=0.9, h=0.75, g=1):
    """Plumes ou écailles en rangs décalés : cs = (base, pointe, tranche)."""
    def k(P, N, U):
        r = np.floor(U[:, 1] / h); x = np.mod(U[:, 0] / l + .5 * np.mod(r, 2), 1) - .5; y = np.mod(U[:, 1] / h, 1); d = np.hypot(x * 1.1, np.maximum(0, y - .35) * .9); i = np.floor(U[:, 0] / l + .5 * np.mod(r, 2))
        a = bruit(np.column_stack([i, r, np.zeros(len(P))]).astype(F), 1.0, 1, .5, 3, g); c = mix(plein(len(P), cs[0]), hx(cs[1]), np.clip(y * .8 + (a - .5) * .5, 0, 1)); c = mix(c, hx(cs[2]), lisse(d, .42, .52)); return mix(c, hx(cs[2]), (np.abs(x) < .035).astype(F) * .5)
    return k
def h_ecailles(l=0.9, h=0.75, e=0.16):
    def k(P, U):
        r = np.floor(U[:, 1] / h); x = np.mod(U[:, 0] / l + .5 * np.mod(r, 2), 1) - .5; y = np.mod(U[:, 1] / h, 1); d = np.hypot(x * 1.1, np.maximum(0, y - .35) * .9); return e * y * (1 - lisse(d, .38, .52))
    return k
def h_cotes(pas=0.5, e=0.09, sens=0):
    """Tricot à côtes (bonnet, bords-côtes)."""
    return lambda P, U: e * np.abs(np.sin(U[:, sens] * np.pi / pas))
def h_matelas(pl=2.2, ph=2.2, e=0.22, biais=False):
    """Matelassage : coussins entre les piqûres."""
    def k(P, U):
        u, v = (U[:, 0] + U[:, 1], U[:, 0] - U[:, 1]) if biais else (U[:, 0], U[:, 1]); a = np.abs(np.sin(u * np.pi / pl)) if pl else 1; b = np.abs(np.sin(v * np.pi / ph)) if ph else 1; return e * np.minimum(a, b) ** .5
    return k
def h_poils(e=0.35, fx=2.4, fy=0.55, g=5):
    """Fourrure : mèches couchées vers le bas."""
    def k(P, U):
        w = bruit(uc3(U, 3.0), .5, 2, .5, 0, g + 2) * 1.2; q = uc3(np.column_stack([U[:, 0] + w * .7, U[:, 1]])); return e * (.65 * bruit(q, (fx, fy, 1), 2, .6, 1, g) + .35 * bruit(q + (9, 0, 0), (fx * 2.1, fy * 1.6, 1), 2, .6, 1, g + 1))
    return k
def poils(c1, c2, c3=None, g=5):
    """Couleur de fourrure : fond sombre, pointes claires."""
    H = h_poils(1.0, g=g)
    def k(P, N, U):
        h = H(P, U); c = mix(plein(len(P), c1), hx(c2), lisse(h, .18, .62)); c = mix(c, hx(c3), lisse(h, .62, .9)) if c3 is not None else c; return c * (1 + .16 * bruit(P, .5, 2, .5, 0, g + 8))[:, None]
    return k
def bois(c1, c2, g=1): return lambda P, N, U: mix(plein(len(P), c1), hx(c2), lisse(bruit(P, (3.2, .4, 3.2), 3, .6, 0, g), -.3, .4))
def dore(f, c, fn): return lambda P, N, U: mix(f(P, N, U), hx(c), fn(P, U))
