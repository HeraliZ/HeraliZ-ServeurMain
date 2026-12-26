"""Moteur de rendu à deux temps pour juger les personnages et les scènes : d'abord ce qui est vu à chaque point (place, normale, matière), puis
la lumière (mêmes formules que le shader « cine » du mod : ambiance, lampes, contre-jour, brillance, brume, courbe de film)."""
import numpy as np
from numba import njit, prange
from PIL import Image


@njit(cache=True, parallel=True, fastmath=True)
def _passe(SX, SY, IW, A, zb, B, ident, k0, cull, AL):
    H, W = zb.shape; nt = len(SX); BH = 16; na = A.shape[2]
    for bande in prange((H + BH - 1) // BH):
        ya, yb = bande * BH, min(H, (bande + 1) * BH)
        for i in range(nt):
            y0, y1, y2 = SY[i, 0], SY[i, 1], SY[i, 2]; lo = max(ya, int(np.ceil(min(y0, y1, y2) - 0.5))); hi = min(yb - 1, int(np.floor(max(y0, y1, y2) - 0.5)))
            if lo > hi: continue
            x0, x1, x2 = SX[i, 0], SX[i, 1], SX[i, 2]; ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if ar == 0 or (cull and ar > 0): continue
            xl = max(0, int(np.ceil(min(x0, x1, x2) - 0.5))); xh = min(W - 1, int(np.floor(max(x0, x1, x2) - 0.5)))
            for y in range(lo, hi + 1):
                for x in range(xl, xh + 1):
                    px, py = x + 0.5, y + 0.5; a = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) / ar; b = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) / ar; g = 1 - a - b
                    if a < 0 or b < 0 or g < 0: continue
                    iw = a * IW[i, 0] + b * IW[i, 1] + g * IW[i, 2]; z = 1 / iw
                    if z >= zb[y, x]: continue
                    pa, pb, pg = a * IW[i, 0] * z, b * IW[i, 1] * z, g * IW[i, 2] * z
                    if AL.shape[0] > 1:                                  # image trouée : le point est-il plein ?
                        u = pa * A[i, 0, 0] + pb * A[i, 1, 0] + pg * A[i, 2, 0]; v = pa * A[i, 0, 1] + pb * A[i, 1, 1] + pg * A[i, 2, 1]
                        if AL[int(np.floor(v * AL.shape[0])) % AL.shape[0], int(np.floor(u * AL.shape[1])) % AL.shape[1]] < 0.5: continue
                    zb[y, x] = z; ident[y, x] = k0
                    for q in range(na): B[y, x, q] = pa * A[i, 0, q] + pb * A[i, 1, q] + pg * A[i, 2, q]


class Vue:
    def __init__(s, w, h, oeil, vise, champ=60.0, sur=2, roulis=0.0):
        s.w, s.h, s.sur = w * sur, h * sur, sur; s.oeil = np.asarray(oeil, float); f = np.asarray(vise, float) - s.oeil; f /= np.linalg.norm(f); d = np.cross(f, (0, 1, 0)); d /= np.linalg.norm(d); u = np.cross(d, f)
        if roulis: c, q = np.cos(np.radians(roulis)), np.sin(np.radians(roulis)); d, u = d * c + u * q, u * c - d * q
        s.R = np.stack([d, u, f]); s.foc = s.h / 2 / np.tan(np.radians(champ) / 2); s.z = np.full((s.h, s.w), 1e9); s.B = np.zeros((s.h, s.w, 21), np.float32); s.id = np.full((s.h, s.w), -1); s.mat = []

    def ajouter(s, P, UV, N, C, tex, norm=None, cull=False, Nob=None, genre='objet', eclat=(0, 1, 1, 0)):
        """Triangles P (n, 3, 3) dans le monde ; N : normales (n, 3, 3) ; C : couleur (n, 3, 4) ; eclat : part de la lumière cuite, de l'ambiance, des lampes, lumière propre ; Nob : rotation (n, 3, 3, 3) de chaque sommet, pour l'image de normales."""
        P = np.asarray(P, float).reshape(-1, 3, 3); Q = (P - s.oeil) @ s.R.T; ok = (Q[:, :, 2] > 0.03).all(1); P, Q = P[ok], Q[ok]
        a = np.concatenate([np.asarray(UV, float).reshape(-1, 3, 2)[ok], np.asarray(N, float).reshape(-1, 3, 3)[ok], np.asarray(C, float).reshape(-1, 3, 4)[ok], P, (np.zeros((len(ok), 3, 9)) if Nob is None else np.asarray(Nob, float).reshape(-1, 3, 9))[ok]], 2)
        iw = 1 / Q[:, :, 2]; X, Y = s.w / 2 + Q[:, :, 0] * iw * s.foc, s.h / 2 - Q[:, :, 1] * iw * s.foc
        g = (X.max(1) > 0) & (X.min(1) < s.w) & (Y.max(1) > 0) & (Y.min(1) < s.h)
        k = len(s.mat); s.mat.append((np.asarray(tex.convert('RGBA'), np.float32) / 255, None if norm is None else np.asarray(norm.convert('RGBA'), np.float32) / 255, eclat))
        al = s.mat[-1][0][:, :, 3]; al = al if al.min() < 0.5 else np.ones((1, 1), np.float32)
        _passe(X[g], Y[g], iw[g], a[g].astype(np.float64), s.z, s.B, s.id, k, cull, np.ascontiguousarray(al))

    def matieres(s):
        """Couleur, normale, brillance, place de chaque point vu."""
        col = np.zeros((s.h, s.w, 3), np.float32); nor = s.B[..., 2:5].copy(); br = np.zeros((s.h, s.w), np.float32)
        for k, (t, nm, _) in enumerate(s.mat):
            m = s.id == k
            if not m.any(): continue
            uv = s.B[..., :2]; u, v = uv[m][:, 0], uv[m][:, 1]; h0, w0 = t.shape[:2]; E = np.full(m.shape, 99.0, np.float32)
            for ax in (0, 1):                                                     # points de l'image par point de l'écran (comme les niveaux de la carte graphique)
                q = np.abs(np.diff(uv, axis=ax)); q = np.maximum(q[..., 0] * w0, q[..., 1] * h0); q = np.where(np.diff(m.astype(np.int8), axis=ax) == 0, q, 99); a = np.minimum(np.concatenate([q, q[-1:] if ax == 0 else q[:, -1:]], ax), np.concatenate([q[:1] if ax == 0 else q[:, :1], q], ax)); E = a if ax == 0 else np.where(E > 90, a, np.where(a > 90, E, np.maximum(E, a)))
            niv = np.clip(np.log2(np.maximum(np.where(E > 90, 1, E)[m] / s.sur, 1e-6)), 0, 5)
            def f(T0):
                r = np.zeros((len(u), 4), np.float32); T = T0; l0 = T0.shape[1] / w0; n = np.maximum(0, niv + np.log2(l0)); n0 = np.floor(n).astype(int); fr = (n - n0)[:, None]
                for l in range(7):
                    for d in (0, 1):
                        g = n0 + d == l
                        if g.any():
                            h, w = T.shape[:2]; x, y = u[g] * w - 0.5, v[g] * h - 0.5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - i)[:, None], (y - j)[:, None]; r[g] += ((T[j % h, i % w] * (1 - fx) + T[j % h, (i + 1) % w] * fx) * (1 - fy) + (T[(j + 1) % h, i % w] * (1 - fx) + T[(j + 1) % h, (i + 1) % w] * fx) * fy) * (fr[g] if d else 1 - fr[g])
                    if min(T.shape[:2]) < 4: T = np.concatenate([T, T])[:max(2, T.shape[0])]
                    H2, W2 = T.shape[0] // 2 * 2, T.shape[1] // 2 * 2; T = T[:H2, :W2].reshape(H2 // 2, 2, W2 // 2, 2, 4).mean((1, 3))
                return r
            c = f(t); col[m] = c[:, :3] * s.B[m][:, 5:8]
            if nm is not None:
                q = f(nm); br[m] = q[:, 3]; n = q[:, :3] * 2 - 1; nor[m] = (s.B[m][:, 12:21].reshape(-1, 3, 3) @ n[:, :, None])[:, :, 0]
        nor /= np.linalg.norm(nor, axis=2, keepdims=True) + 1e-9
        return col, nor, br, s.B[..., 9:12]


def eclairer(vue, lampes, ciel=(0.10, 0.12, 0.17), sol=(0.05, 0.045, 0.04), fond=(0.02, 0.025, 0.035), brume=None, contre=None, expo=1.0):
    """lampes : (x, y, z, portée, r, v, b) ; contre : (direction, couleur) du contre-jour ; brume : (densité, couleur, début, brume basse : hauteur, épaisseur, force)."""
    col, N, br, P = vue.matieres(); a = col ** 2.2; vu = vue.id >= 0; V = vue.oeil - P; dist = np.linalg.norm(V, axis=2, keepdims=True) + 1e-6; V = V / dist
    h = N[..., 1:2] * 0.5 + 0.5; L = np.asarray(sol) * (1 - h) + np.asarray(ciel) * h; S = np.zeros_like(a)
    if contre is not None: d = np.asarray(contre[0], float); d = d / np.linalg.norm(d); f = np.clip(1 - np.clip((N * V).sum(2, keepdims=True), 0, 1), 0, 1) ** 2; L = L + np.asarray(contre[1]) * f * np.clip((N * d).sum(2, keepdims=True) + 0.35, 0, 1)
    A0 = L
    for l in lampes:
        d = np.asarray(l[:3]) - P; r2 = (d * d).sum(2, keepdims=True); r = np.sqrt(r2) + 1e-6; d = d / r; c = np.asarray(l[4:7], float); at = np.clip(1 - r2 / l[3] ** 2, 0, 1) ** 2 / ((l[7] if len(l) > 7 else 0.25) + r2); nl = (N * d).sum(2, keepdims=True)
        L = L + c * at * np.clip(nl * 0.80 + 0.20, 0, 1); H = d + V; H = H / (np.linalg.norm(H, axis=2, keepdims=True) + 1e-6); g = br[..., None]; S = S + c * at * np.clip(nl, 0, 1) * g * np.clip((N * H).sum(2, keepdims=True), 0, 1) ** (8 + 90 * g) * (0.4 + 3.0 * g)
    E = np.array([m[2] for m in vue.mat] + [(0, 1, 1, 0)], float)[vue.id]; o = a * (E[..., :1] + E[..., 3:] + A0 * E[..., 1:2] + (L - A0) * E[..., 2:3]) + S; f = np.asarray(fond, float)
    if brume is not None: b = list(brume) + [0, 0, 1, 0][len(brume) - 2:]; k = 1 - np.exp(-np.maximum(0, dist - b[2]) * b[0]); k = 1 - (1 - k) * np.exp(-dist * b[5] * np.exp(-np.maximum(0, P[..., 1:2] - b[3]) / max(0.05, b[4]))); o = o * (1 - k) + np.asarray(brume[1]) * k
    o = np.where(vu[..., None], o, f) * expo; o = (o * (2.51 * o + 0.03)) / (o * (2.43 * o + 0.59) + 0.14); o = np.clip(o, 0, 1) ** (1 / 2.2)
    k = vue.sur; o = o.reshape(vue.h // k, k, vue.w // k, k, 3).mean((1, 3)); return Image.fromarray((o * 255 + 0.5).astype(np.uint8))
