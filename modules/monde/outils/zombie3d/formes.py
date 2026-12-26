"""Sculpture par distances : chaque partie du corps est une distance signée (négatif dedans), mélangée en douceur, puis mise en
facettes (filet de surface). Mètres, y vers le haut, le personnage regarde vers +z, sa gauche est en +x."""
import numpy as np


def V(*a): return np.array(a, float)


def lg(a): return np.sqrt((a * a).sum(-1))


def boule(P, c, r): return lg(P - V(*c)) - r


def oeuf(P, c, r):
    """Ellipsoïde (distance approchée, bonne près de la surface)."""
    q = P - V(*c); r = V(*r); a, b = lg(q / r), lg(q / (r * r)); return a * (a - 1) / np.maximum(b, 1e-9)


def os_(P, a, b, r0, r1=None):
    """Capsule de a à b, rayon r0 à r1."""
    a, b = V(*a), V(*b); r1 = r0 if r1 is None else r1; d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1)
    return lg(P - a - t[..., None] * d) - (r0 + (r1 - r0) * t)


def pave(P, c, d, r=0.0):
    q = np.abs(P - V(*c)) - V(*d) + r; return lg(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r


def union(a, b, k=0.0):
    if k <= 0: return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def ote(a, b, k=0.0):
    """a moins b."""
    return -union(-a, b, k)


def inter(a, b, k=0.0): return -union(-a, -b, k)


def sym(P):
    Q = P.copy(); Q[..., 0] = np.abs(Q[..., 0]); return Q


def _h(x, y, z, g):
    k = (x.astype(np.int64) * 374761393 + y.astype(np.int64) * 668265263 + z.astype(np.int64) * 2147483647 + g * 1442695041) & 0xFFFFFFFF
    k = ((k ^ (k >> 13)) * 1274126177) & 0xFFFFFFFF; return ((k ^ (k >> 16)) & 0xFFFFFF) / 0xFFFFFF


def bruit(P, taille, g=0):
    """Bruit doux 3D de 0 à 1 ; taille : un nombre ou trois."""
    q = P / np.asarray(taille, float) + 1000.0; i = np.floor(q); f = q - i; f = f * f * (3 - 2 * f); x, y, z = i[..., 0], i[..., 1], i[..., 2]; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2]); r = r + w * _h(x + a, y + b, z + c, g)
    return r


def fbm(P, taille, g=0, n=4):
    s, p, t = 0, 1.0, 0; taille = np.asarray(taille, float)
    for i in range(n): s = s + bruit(P, taille / 2 ** i, g + 19 * i) * p; t += p; p *= 0.5
    return s / t


def crete(P, taille, g=0, n=3):
    """Plis : bruit en crêtes, 1 sur l'arête."""
    s, p, t = 0, 1.0, 0; taille = np.asarray(taille, float)
    for i in range(n): s = s + (1 - np.abs(bruit(P, taille / 2 ** i, g + 23 * i) * 2 - 1)) * p; t += p; p *= 0.5
    return s / t


def pas(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)


def gradient(f, P, e=0.0012):
    g = np.stack([f(P + V(e, 0, 0)) - f(P - V(e, 0, 0)), f(P + V(0, e, 0)) - f(P - V(0, e, 0)), f(P + V(0, 0, e)) - f(P - V(0, 0, e))], -1)
    return g / (np.linalg.norm(g, axis=-1, keepdims=True) + 1e-12)


def facettes(f, lo, hi, pas_):
    """Filet de surface : sommets et quads de l'isosurface f = 0 dans la boîte."""
    lo, hi = V(*lo), V(*hi); n = np.ceil((hi - lo) / pas_).astype(int) + 1
    ax = [lo[i] + np.arange(n[i]) * pas_ for i in range(3)]; G = np.empty(n)
    for i in range(0, n[0], 12):                                                 # par tranches : peu de mémoire
        X = np.stack(np.meshgrid(ax[0][i:i + 12], ax[1], ax[2], indexing='ij'), -1); G[i:i + 12] = f(X.reshape(-1, 3)).reshape(X.shape[:3])
    S = G < 0; c = np.zeros(tuple(n - 1), int)
    for a in (0, 1):
        for b in (0, 1):
            for d in (0, 1): c += S[a:n[0] - 1 + a, b:n[1] - 1 + b, d:n[2] - 1 + d]
    act = (c > 0) & (c < 8); idx = np.full(act.shape, -1); I = np.argwhere(act); idx[act] = np.arange(len(I)); som = np.zeros((len(I), 3)); nb = np.zeros(len(I))
    coins = [(a, b, d) for a in (0, 1) for b in (0, 1) for d in (0, 1)]
    for p in coins:
        for k in range(3):
            if p[k]: continue
            q = list(p); q[k] = 1; ga = G[I[:, 0] + p[0], I[:, 1] + p[1], I[:, 2] + p[2]]; gb = G[I[:, 0] + q[0], I[:, 1] + q[1], I[:, 2] + q[2]]
            m = (ga < 0) != (gb < 0); t = ga[m] / (ga[m] - gb[m]); v = I[m] + V(*p); v[:, k] += t; som[m] += v; nb[m] += 1
    som = lo + som / nb[:, None] * pas_; F = []
    for k in range(3):
        u, w = (k + 1) % 3, (k + 2) % 3; sl = [slice(None)] * 3; sh = [slice(None)] * 3; sl[k] = slice(0, -1); sh[k] = slice(1, None); A, B = S[tuple(sl)], S[tuple(sh)]; E = np.argwhere(A != B)
        E = E[(E[:, u] > 0) & (E[:, w] > 0) & (E[:, u] < n[u] - 1) & (E[:, w] < n[w] - 1)]
        def cell(du, dw): j = E.copy(); j[:, u] -= du; j[:, w] -= dw; return idx[j[:, 0], j[:, 1], j[:, 2]]
        q = np.stack([cell(1, 1), cell(0, 1), cell(0, 0), cell(1, 0)], 1); s = A[tuple(E.T)]; q[~s] = q[~s][:, ::-1]; F.append(q[(q >= 0).all(1)])
    return som, np.concatenate(F)
