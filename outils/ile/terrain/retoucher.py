"""Retouches du terrain par les autres équipes : couloirs (routes, rails, sentiers) et plateformes (bâtiments, places).

    from retoucher import retoucher
    T = dict(np.load("terrain.npz"))
    retoucher(T, couloirs=[dict(points=[(x, z, y), ...], demi=4.5, talus=2.0, accotement=1.5)], plateformes=[dict(rect=(x0, z0, x1, z1), y=70, talus=2.5)])

Un couloir : ligne brisée, y = dernier bloc PLEIN sous le revêtement (peut être à virgule : 70.5 = demi-bloc de couche) ; demi = demi-largeur plate ;
talus = blocs de long pour un bloc de haut (2 : pente douce, 1 : raide) ; accotement = bande plate en plus ; eau="pont" (par défaut : on ne touche pas au
lit sous l'eau) ou "remblai" (digue). Une plateforme : rect=(x0, z0, x1, z1), poly=[(x, z), ...] ou masque=(tableau bool, x0, z0) ; y ; marge = débord plat.
Les bords se raccordent en talus arrondi ; le relief d'origine reste au-delà. Les matières des talus suivent la pente ; dessus : mat=code pour l'imposer.
T est modifié sur place (h, n, eau, mat, foret) ; renvoie la boîte (x0, z0, x1, z1) touchée."""
import math

import numpy as np
from numba import njit
from PIL import Image, ImageDraw
from scipy import ndimage as nd

import matieres as MA

O = 2048
f32 = np.float32


@njit(cache=True)
def _ligne(P, x0, z0, H, W, portee):
    """Distance à la ligne et hauteur au point le plus proche."""
    d = np.full((H, W), np.float32(1e9)); y = np.zeros((H, W), np.float32)
    for k in range(len(P) - 1):
        xa, za, ya = P[k, 0], P[k, 1], P[k, 2]; xb, zb, yb = P[k + 1, 0], P[k + 1, 1], P[k + 1, 2]
        dx, dz = xb - xa, zb - za; l2 = max(dx * dx + dz * dz, 1e-9)
        i0, i1 = max(0, int(min(za, zb) - portee) - z0), min(H, int(max(za, zb) + portee) + 2 - z0)
        j0, j1 = max(0, int(min(xa, xb) - portee) - x0), min(W, int(max(xa, xb) + portee) + 2 - x0)
        for i in range(i0, i1):
            for j in range(j0, j1):
                px, pz = j + x0 + 0.5, i + z0 + 0.5
                t = ((px - xa) * dx + (pz - za) * dz) / l2
                t = 0.0 if t < 0 else 1.0 if t > 1 else t
                e = math.sqrt((px - xa - t * dx) ** 2 + (pz - za - t * dz) ** 2)
                if e < d[i, j]: d[i, j] = e; y[i, j] = ya + (yb - ya) * t
    return d, y


def surface(T, s): return T["h"][s].astype(f32) + T["n"][s].astype(f32) / 8  # noqa: E704


def _poser(T, s, S, touche, plat, mat, garde_eau=True):
    """Remet une surface à virgule en blocs pleins et couches."""
    h, n, eau, m = T["h"][s], T["n"][s], T["eau"][s], T["mat"][s]
    sous = eau > -90
    if garde_eau: touche = touche & ~sous
    y = np.floor(S + 1e-4); fr = np.floor((S - y) * 8 + 0.5); y = np.where(fr >= 8, y + 1, y); fr = np.where(fr >= 8, 0, fr)
    g = np.hypot(*np.gradient(S))
    raide = (g > 1.0) & ~plat
    y = np.where(raide, np.floor(S + 0.5), y); fr = np.where(raide, 0, fr)
    h[touche] = y[touche].astype(np.int16); n[touche] = fr[touche].astype(np.uint8)
    if not garde_eau: eau[touche & sous] = -99
    sable = np.isin(m, (MA.SABLE, MA.SABLE_TASSE, MA.GRES)); neige = m == MA.NEIGE; mort = m == MA.HERBE_MORTE
    t = touche & ~plat
    m[t & (g > 1.25) & ~neige] = MA.ROCHE; m[t & (g > 0.95) & (g <= 1.25) & ~neige & ~sable & ~mort] = MA.TERRE; m[t & (g > 1.25) & sable] = MA.GRES
    m[t & (g <= 0.95) & np.isin(m, (MA.ROCHE, MA.FALAISE, MA.GRAVIER))] = MA.HERBE_SECHE
    if mat is not None: m[touche & plat] = mat
    T["h"][s], T["n"][s], T["eau"][s], T["mat"][s] = h, n, eau, m
    f = T["foret"][s]; f[touche] = np.where(plat[touche], 0, (f[touche] * 0.35).astype(np.uint8)); T["foret"][s] = f


def _fondre(S, y, d, talus):
    """Talus : déblai et remblai limités à une pente, départ arrondi."""
    k = 1.0 / max(talus, 0.2); r = np.clip(d, 0, None)
    monte = k * np.where(r < 3, r * r / 6.0, r - 1.5)
    return np.clip(S, y - monte, y + monte)


def retoucher(T, couloirs=(), plateformes=(), arrondi=1.2):
    B = [1e9, 1e9, -1e9, -1e9]
    for c in couloirs:
        P = np.array(c["points"], np.float64); demi = c.get("demi", 4.0) + c.get("accotement", 1.0); talus = c.get("talus", 2.0)
        portee = demi + c.get("portee", 46)
        x0, z0 = int(max(-O, P[:, 0].min() - portee - 2)), int(max(-O, P[:, 1].min() - portee - 2)); x1, z1 = int(min(O, P[:, 0].max() + portee + 3)), int(min(O, P[:, 1].max() + portee + 3))
        s = (slice(z0 + O, z1 + O), slice(x0 + O, x1 + O))
        d, y = _ligne(P, x0, z0, z1 - z0, x1 - x0, portee)
        S = surface(T, s); r = d - demi; dans = d < portee
        S2 = np.where(dans, np.where(r <= 0, y, _fondre(S, y, r, talus)), S)
        bord = dans & (r > 0) & (np.abs(S2 - S) > 1e-3)
        S2 = np.where(bord, nd.gaussian_filter(S2, arrondi), S2)
        _poser(T, s, S2, dans & ((r <= 0) | bord), r <= 0, c.get("mat"), c.get("eau", "pont") == "pont")
        B = [min(B[0], x0), min(B[1], z0), max(B[2], x1), max(B[3], z1)]
    for p in plateformes:
        talus, marge, y = p.get("talus", 2.5), p.get("marge", 1.0), float(p["y"]); portee = p.get("portee", 46)
        if "rect" in p: a, b, c, e = p["rect"]; x0, z0, x1, z1 = min(a, c), min(b, e), max(a, c) + 1, max(b, e) + 1
        elif "poly" in p: q = np.array(p["poly"], float); x0, z0, x1, z1 = int(q[:, 0].min()), int(q[:, 1].min()), int(q[:, 0].max()) + 2, int(q[:, 1].max()) + 2
        else: k, x0, z0 = p["masque"]; x1, z1 = x0 + k.shape[1], z0 + k.shape[0]
        X0, Z0, X1, Z1 = int(max(-O, x0 - portee)), int(max(-O, z0 - portee)), int(min(O, x1 + portee)), int(min(O, z1 + portee))
        m = np.zeros((Z1 - Z0, X1 - X0), bool)
        if "rect" in p: m[int(z0) - Z0:int(z1) - Z0, int(x0) - X0:int(x1) - X0] = True
        elif "poly" in p:
            im = Image.new("L", (m.shape[1], m.shape[0])); ImageDraw.Draw(im).polygon([(u - X0, v - Z0) for u, v in p["poly"]], fill=1); m = np.asarray(im).astype(bool)
        else: m[z0 - Z0:z1 - Z0, x0 - X0:x1 - X0] = k
        s = (slice(Z0 + O, Z1 + O), slice(X0 + O, X1 + O))
        r = nd.distance_transform_edt(~m).astype(f32) - marge
        S = surface(T, s); dans = r < portee - marge
        S2 = np.where(r <= 0, y, np.where(dans, _fondre(S, y, r, talus), S))
        bord = dans & (r > 0) & (np.abs(S2 - S) > 1e-3); S2 = np.where(bord, nd.gaussian_filter(S2, arrondi), S2)
        _poser(T, s, S2, (r <= 0) | bord, r <= 0, p.get("mat"), p.get("eau", "remblai") == "pont")
        B = [min(B[0], X0), min(B[1], Z0), max(B[2], X1), max(B[3], Z1)]
    return tuple(int(v) for v in B)


def hauteur(T, x, z):
    """y du dernier bloc plein (à virgule avec la couche) en un point."""
    i, j = int(math.floor(z)) + O, int(math.floor(x)) + O
    return float(T["h"][i, j]) + float(T["n"][i, j]) / 8


def profil(T, points, pas=4.0, pente=0.08, lissage=40.0):
    """Tracé -> points (x, z, y) tous les « pas » blocs : y suit le terrain adouci, jamais plus raide que « pente » ; au-dessus de l'eau : hauteur des rives."""
    P = np.array(points, float); l = np.concatenate([[0], np.cumsum(np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1])))])
    s = np.arange(0, l[-1] + pas, pas); s[-1] = l[-1]; x, z = np.interp(s, l, P[:, 0]), np.interp(s, l, P[:, 1])
    i, j = np.floor(z).astype(int) + O, np.floor(x).astype(int) + O
    y = T["h"][i, j].astype(float) + T["n"][i, j] / 8; e = T["eau"][i, j]
    sec = np.flatnonzero(e <= -90)
    if len(sec) > 1: y = np.where(e > -90, np.maximum(np.interp(s, s[sec], y[sec]), e + 3.0), y)
    y = nd.gaussian_filter1d(y, lissage / pas, mode="nearest")
    for _ in range(3):
        for k in range(1, len(y)): y[k] = min(y[k], y[k - 1] + pente * (s[k] - s[k - 1]))
        for k in range(len(y) - 2, -1, -1): y[k] = min(y[k], y[k + 1] + pente * (s[k + 1] - s[k]))
    return [(float(a), float(b), float(c)) for a, b, c in zip(x, z, y)]
