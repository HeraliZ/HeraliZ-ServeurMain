"""Vrais plis de tissu pour les tenues : crêtes douces et creux vifs, dans le sens voulu, plus forts aux coudes, aux genoux et aux bas de manche."""
import numpy as np


def _hash(i, j, k, g):
    n = (i * 374761393 + j * 668265263 + k * 1440662683 + g * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1103515245) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def bruit(p, graine=0):
    """Bruit de valeur lissé, 0..1, p (n, 3)."""
    i = np.floor(p).astype(np.int64)
    f = p - i
    u = f * f * f * (f * (f * 6 - 15) + 10)
    r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (u[:, 0] if a else 1 - u[:, 0]) * (u[:, 1] if b else 1 - u[:, 1]) * (u[:, 2] if c else 1 - u[:, 2])
                r = r + w * _hash(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c, graine)
    return r


def champ(p, pas, etire, biais, graine):
    """Crêtes de plis : pas (distance entre plis, le long de y), etire (longueur des plis en travers), biais (pente des plis)."""
    q = p.copy()
    q = q + 0.9 * np.stack([bruit(p / 3.1 + 7 * k, graine + 11 + k) - 0.5 for k in range(3)], 1) * pas * 0.55
    y = q[:, 1] + biais * (q[:, 0] + 0.6 * q[:, 2])
    s = np.stack([q[:, 0] / (pas * etire), y / pas, q[:, 2] / (pas * etire)], 1)
    a = 1 - np.abs(2 * bruit(s, graine) - 1)
    b = 1 - np.abs(2 * bruit(s * 2.1 + 5.3, graine + 3) - 1)
    return 0.72 * a ** 2.6 + 0.28 * b ** 2.2


def plisser(o, force=0.34, pas=2.0, etire=2.6, biais=0.25, graine=1, zones=(), fond=0.35, niveaux=5, matelas=0.0, gonfle=0.30):
    """Déplace la maille d'un objet Blender le long de ses normales. zones : [(y, demi-hauteur, force en plus)] où le tissu se tasse."""
    import bpy
    if niveaux:
        s = o.modifiers.new("fin", "SUBSURF")
        s.subdivision_type = "SIMPLE"
        s.levels = s.render_levels = niveaux
    bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    n = len(m.vertices)
    v, nn = np.empty(3 * n), np.empty(3 * n)
    m.vertices.foreach_get("co", v)
    m.vertices.foreach_get("normal", nn)
    v, nn = v.reshape(-1, 3), nn.reshape(-1, 3)
    M = np.array(o.matrix_basis)
    w = v @ M[:3, :3].T + M[:3, 3]
    k = np.full(n, fond)
    for y, h, f in zones:
        k = k + f * np.clip(1 - np.abs((w[:, 1] - y) / h), 0, 1) ** 1.3
    d = force * k * (champ(w, pas, etire, biais, graine) - 0.42)
    if matelas:                                                       # bandes cousues et gonflées (doudoune)
        d = d + gonfle * (np.abs(np.sin(np.pi * (w[:, 1] + 0.12 * np.sin(1.3 * w[:, 0])) / matelas)) ** 0.55 - 0.62)
    v = v + nn * d[:, None]
    m.vertices.foreach_set("co", v.ravel())
    for q in m.polygons:
        q.use_smooth = True
    m.update()
    o.modifiers.clear()
    o.data = m
    return o


def _lisser(S, sigma, axe, boucle):
    """Flou gaussien le long d'un axe du tableau de points (boucle : le tour se referme)."""
    if sigma < 0.3:
        return S
    n = int(3 * sigma) + 1
    k = np.exp(-0.5 * (np.arange(-n, n + 1) / sigma) ** 2)
    k /= k.sum()
    out = np.zeros_like(S)
    L = S.shape[axe]
    for d, w in zip(range(-n, n + 1), k):
        i = np.arange(L) + d
        i = i % L if boucle else np.clip(i, 0, L - 1)
        out += w * np.take(S, i, axis=axe)
    return out


def grille(R, arrondi=0.35, pas=0.19):
    """Maille régulière et douce à partir d'anneaux de même nombre de points : arêtes arrondies, bouts fermés. Rend (points, faces)."""
    R = [np.array(r, float) for r in R]
    n = len(R[0])
    lon = np.mean([[np.linalg.norm(r[(i + 1) % n] - r[i]) for i in range(n)] for r in R], 0)
    nb = [max(1, int(np.ceil(v / pas))) for v in lon]
    Q = []
    for r in R:
        q = []
        for i in range(n):
            t = np.arange(nb[i])[:, None] / nb[i]
            q.append(r[i] * (1 - t) + r[(i + 1) % n] * t)
        Q.append(np.concatenate(q))
    N = len(Q[0])
    S = []
    c = Q[0].mean(0)
    S += [c + (Q[0] - c) * s for s in (0.03, 0.25, 0.45, 0.62, 0.76, 0.87, 0.95)]
    for a, b in zip(Q, Q[1:]):
        m = max(1, int(np.ceil(np.linalg.norm(b - a, axis=1).mean() / pas)))
        S += [a * (1 - j / m) + b * j / m for j in range(m)]
    S.append(Q[-1])
    c = Q[-1].mean(0)
    S += [c + (Q[-1] - c) * s for s in (0.95, 0.87, 0.76, 0.62, 0.45, 0.25, 0.03)]
    S = np.array(S)
    s = arrondi / pas * 0.62
    S = _lisser(_lisser(S, s, 1, True), s, 0, False)
    K = len(S)
    F = [(k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i) for k in range(K - 1) for i in range(N)]
    return S.reshape(-1, 3), F
