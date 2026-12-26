"""Version lointaine (au-delà de 24 blocs) des tenues d'aujourd'hui, faite toute seule à partir de leurs modèles :
volumes très simples (tranches droites, anneaux pour les têtes) à la vraie taille, image prise sur la pièce de près par lancer de rayons, rangée dans les zones vides de l'image de la tenue.
Tout ce qui existe reste, avec le repère « detail » (jamais de loin) ; les faces neuves portent « loin » (seulement de loin : patch 4).
python3 loin_dix.py <sortie> [tenues] [dossiers de pièces nouvelles, le premier gagne]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import jeu
from loin import normale

EQ = jeu.EQ
DIX = ("citadin", "ranger", "gardien", "cobra", "siberie", "vipere", "belier", "blizzard", "ours", "mastodonte", "meute")
PIECES = ("head", "face", "chest", "vest", "hands", "legs", "knees", "feet")
L0, L1 = np.array([0.2, -1.0, -0.7]), np.array([-0.2, -1.0, 0.7])                 # lumières d'entité, y vers le bas
L0, L1 = L0 / np.linalg.norm(L0), L1 / np.linalg.norm(L1)
DENS = 4.0                                                                      # points par unité : à 24 blocs l'écran en montre 2 ; plus fin, l'image papillote


def lumiere(n):
    """Clarté moyenne d'une face dans le jeu, joueur tourné dans tous les sens."""
    n = np.atleast_2d(n)
    s = 0
    for a in np.arange(0, 2 * np.pi, np.pi / 4):
        c, d = np.cos(a), np.sin(a)
        m = np.stack([c * n[:, 0] + d * n[:, 2], n[:, 1], -d * n[:, 0] + c * n[:, 2]], 1)
        s = s + np.minimum(1, 0.4 + 0.6 * (np.maximum(0, m @ L0) + np.maximum(0, m @ L1)))
    return s / 8


# ------------------------------------------------------------------------------------------------- lecture
def quads(d, part, gros=False):
    """Facettes d'une partie, repère local : [(points, image 0..1)] ; gros : sans les petits détails."""
    tw, th = d["texture_size"]
    out = []
    for c in (d.get("parts") or {}).get(part, []):
        if gros and c.get("detail"):
            continue
        out += [(q, t / (tw, th)) for q, t in jeu._cube(c)]
    for f in (d.get("faces") or {}).get(part, []):
        if f.get("loin") or (gros and f.get("detail")):
            continue
        q, u = np.array(f["v"], float).reshape(4, 3), np.array(f["uv"], float)
        u = u.reshape(4, 2) if len(u) == 8 else np.array([(u[0], u[1]), (u[0] + u[2], u[1]), (u[0] + u[2], u[1] + u[3]), (u[0], u[1] + u[3])])
        out.append((q, u / (tw, th)))
    return out


def triangles(Q):
    T, U = [], []
    for q, u in Q:
        for a, b, c in ((0, 1, 2), (0, 2, 3)):
            if np.linalg.norm(np.cross(q[b] - q[a], q[c] - q[a])) > 1e-6:
                T.append(q[[a, b, c]])
                U.append(u[[a, b, c]])
    return np.array(T).reshape(-1, 3, 3), np.array(U).reshape(-1, 3, 2)


def points(Q, pas=0.22):
    P = []
    for q, _ in Q:
        n = max(2, int(max(np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[3])) / pas) + 1)
        m = max(2, int(max(np.linalg.norm(q[3] - q[0]), np.linalg.norm(q[2] - q[1])) / pas) + 1)
        s, t = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m))
        P.append((q[0] * ((1 - s) * (1 - t))[..., None] + q[1] * (s * (1 - t))[..., None] + q[2] * (s * t)[..., None] + q[3] * ((1 - s) * t)[..., None]).reshape(-1, 3))
    return np.concatenate(P) if P else np.zeros((0, 3))


# ------------------------------------------------------------------------------------------------- rayons
def lancer(O, D, T, U, img, tmax):
    """Pour chaque rayon : couleur RGBA du premier point plein rencontré, normale du triangle, touché ou non. Traverse les pixels vides."""
    N = len(O)
    bt, col, nor, ok = np.full(N, np.inf), np.zeros((N, 4)), np.zeros((N, 3)), np.zeros(N, bool)
    H, W = img.shape[:2]
    lo, hi = np.minimum(O, O + D * tmax).min(0) - 1e-3, np.maximum(O, O + D * tmax).max(0) + 1e-3
    garde = ((T.max(1) >= lo) & (T.min(1) <= hi)).all(1)
    for a, t in zip(T[garde], U[garde]):
        e1, e2 = a[1] - a[0], a[2] - a[0]
        h = np.cross(D, e2)
        det = h @ e1
        if abs(det) < 1e-7:
            continue
        s = O - a[0]
        u = (s @ h) / det
        q = np.cross(s, e1)
        v = (q @ D) / det
        k = (q @ e2) / det
        m = np.nonzero((u >= -1e-5) & (v >= -1e-5) & (u + v <= 1 + 1e-5) & (k >= 0) & (k < tmax) & (k < bt - 1e-6))[0]
        if not len(m):
            continue
        w = t[0] * (1 - u[m] - v[m])[:, None] + t[1] * u[m][:, None] + t[2] * v[m][:, None]
        c = img[np.clip((w[:, 1] * H).astype(int), 0, H - 1), np.clip((w[:, 0] * W).astype(int), 0, W - 1)]
        p = c[:, 3] > 25
        m, c = m[p], c[p]
        n = np.cross(e1, e2)
        n = n / np.linalg.norm(n)
        bt[m], col[m], nor[m], ok[m] = k[m], c, (n if n @ D < 0 else -n), True
    return col, nor, ok


def etendre(rgb, ok, tours):
    """Étend les points peints sur leurs voisins vides, « tours » fois."""
    rgb, ok = rgb.copy(), ok.copy()
    for _ in range(tours):
        if ok.all() or not ok.any():
            break
        som, nb = np.zeros_like(rgb), np.zeros(ok.shape)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            q, v = np.zeros_like(ok), np.zeros_like(rgb)
            ys, yd = slice(max(0, -dy), ok.shape[0] - max(0, dy)), slice(max(0, dy), ok.shape[0] - max(0, -dy))
            xs, xd = slice(max(0, -dx), ok.shape[1] - max(0, dx)), slice(max(0, dx), ok.shape[1] - max(0, -dx))
            q[yd, xd], v[yd, xd] = ok[ys, xs], rgb[ys, xs]
            som += v * q[..., None]
            nb += q
        n = ~ok & (nb > 0)
        rgb[n] = som[n] / nb[n][:, None]
        ok |= n
    return rgb, ok


def peindre(q, n, w, h, T, U, img, plein, dehors=1.7, dedans=2.3, sur=2):
    dehors, dedans = (plein[1], plein[2]) if isinstance(plein, tuple) else (dehors, dedans)
    marge = plein[3] if isinstance(plein, tuple) and len(plein) > 3 else 0.45
    plein = plein[0] if isinstance(plein, tuple) else plein
    W, H = w * sur, h * sur
    x, y = np.meshgrid((np.arange(W) + 0.5) / W, (np.arange(H) + 0.5) / H)
    P = (q[0] * ((1 - x) * (1 - y))[..., None] + q[1] * (x * (1 - y))[..., None] + q[2] * (x * y)[..., None] + q[3] * ((1 - x) * y)[..., None]).reshape(-1, 3)
    c, nn, ok = lancer(P + n * dehors, -n, T, U, img, dehors + dedans)
    k = np.clip(lumiere(nn[ok]) / lumiere(n)[0], 0.72, 1.25) if ok.any() else 1
    c[ok, :3] = np.clip(c[ok, :3] * np.reshape(k, (-1, 1)), 0, 255)
    b = ok.reshape(h, sur, w, sur).astype(float)
    m = b.sum((1, 3))
    rgba = (c.reshape(h, sur, w, sur, 4) * b[..., None]).sum((1, 3)) / np.maximum(m, 1e-6)[..., None]
    ok = m >= sur * sur * 0.5
    if ok.any():
        rgba, ok2 = etendre(rgba, ok, 400 if plein else max(1, round(marge * w / max(0.1, np.linalg.norm(q[1] - q[0])))))
        rgba[~ok2] = 0
        rgb, _ = etendre(rgba[..., :3], ok2, 400)                                   # couleur sous les pixels vides : pas de liseré noir
        rgba[..., :3] = rgb
    return rgba, ok.mean()


# ------------------------------------------------------------------------------------------------- volumes
def anneau(R, bouts="", sans=(), doux=False):
    """[(y, x0, x1, z0, z1, coupe avant, coupe arrière)] de haut en bas -> [(points, normales)]."""
    P = []
    for y, x0, x1, z0, z1, ca, cr in R:
        P.append([np.array(p, float) for p in ((x0 + ca, y, z0), (x1 - ca, y, z0), (x1, y, z0 + ca), (x1, y, z1 - cr), (x1 - cr, y, z1), (x0 + cr, y, z1), (x0, y, z1 - cr), (x0, y, z0 + ca))])
    c = np.mean([p for r in P for p in r], 0)
    F, G = [], {}
    for b, (r, s) in enumerate(zip(P, P[1:])):
        for i in range(8):
            j = (i + 1) % 8
            if i in sans or np.linalg.norm(r[i] - r[j]) + np.linalg.norm(s[i] - s[j]) < 0.05:
                continue
            q = np.array([r[j], r[i], s[i], s[j]])
            n = normale(q)
            n = n if n @ (q.mean(0) - [c[0], q[:, 1].mean(), c[2]]) >= 0 else -n
            F.append([q, n, True])
    for k, r in (("h", P[0]), ("b", P[-1])):
        if k in bouts:
            q = [r[i] for i in range(8) if np.linalg.norm(r[i] - r[i - 1]) > 0.03]
            lo, hi = 0, len(q) - 1
            while hi - lo >= 2:
                F.append([np.array([q[hi], q[lo], q[lo + 1], q[max(hi - 1, lo + 1)]]), np.array([0, -1.0 if k == "h" else 1.0, 0]), False])
                lo, hi = lo + 1, hi - 1
    out = []
    for q, n, cote in F:
        N = np.tile(n, (4, 1))
        if doux:
            for k in range(4):
                s = sum(m for p, m, _ in F if (np.abs(p - q[k]).max(1) < 0.02).any() and m @ n > 0.45)
                N[k] = s / np.linalg.norm(s)
        out.append((q, n, N))
    return out


def tranches(Q, tol=0.45, mini=0.5, haut=True, bas=True, maxi=5):
    """Découpe une pièce en boîtes droites empilées : une nouvelle boîte quand la largeur ou la profondeur change vraiment."""
    P = points(Q)
    y0, y1 = P[:, 1].min(), P[:, 1].max()
    ys = np.linspace(y0, y1, max(2, int(round((y1 - y0) / 0.25)) + 1))
    E = []
    for a, b in zip(ys, ys[1:]):
        p = P[(P[:, 1] >= a - 0.02) & (P[:, 1] <= b + 0.02)]
        E.append([*(np.quantile(p[:, 0], (0.004, 0.996))), *(np.quantile(p[:, 2], (0.004, 0.996)))] if len(p) > 3 else [np.nan] * 4)
    E = np.array(E)
    for k in range(4):                                                              # tranches vides : comme leurs voisines
        v = np.isnan(E[:, k])
        if v.any() and not v.all():
            E[v, k] = np.interp(np.nonzero(v)[0], np.nonzero(~v)[0], E[~v, k])
    B = [[ys[i], ys[i + 1], E[i].copy(), [E[i]]] for i in range(len(E))]
    f = lambda a, b: np.abs(np.median(a[3], 0) - np.median(b[3], 0)).max()
    while len(B) > 1:                                                               # réunit les deux tranches les plus semblables
        d = [f(a, b) * min(1, 0.35 + 0.5 * min(a[1] - a[0], b[1] - b[0])) for a, b in zip(B, B[1:])]
        i = int(np.argmin(d))
        if d[i] > tol and len(B) <= maxi:
            break
        a, b = B[i], B[i + 1]
        l = a[3] + b[3]
        B[i:i + 2] = [[a[0], b[1], np.quantile(np.array(l), 0.5, 0), l]]
    F = []
    M = [np.array([np.quantile(np.array(l)[:, 0], 0.2), np.quantile(np.array(l)[:, 1], 0.8), np.quantile(np.array(l)[:, 2], 0.2), np.quantile(np.array(l)[:, 3], 0.8)]) for *_, l in B]
    for i, (b, m) in enumerate(zip(B, M)):
        aire = lambda v: (v[1] - v[0]) * (v[3] - v[2])
        h = (i == 0 and haut) or (i > 0 and aire(m) > aire(M[i - 1]) + 2.5)
        o = (i == len(B) - 1 and bas) or (i < len(B) - 1 and aire(m) > aire(M[i + 1]) + 2.5)
        F += anneau([(b[0], *m, 0, 0), (b[1], *m, 0, 0)], ("h" if h else "") + ("b" if o else ""))
    return F


def bord(T, o, v):
    """Distance de o au premier triangle dans la direction v (None si rien)."""
    e1, e2, s = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], o - T[:, 0]
    h = np.cross(v, e2)
    det = (h * e1).sum(1)
    b = np.abs(det) > 1e-9
    i = np.where(b, 1 / np.where(b, det, 1), 0)
    u = i * (s * h).sum(1)
    q = np.cross(s, e1)
    w, k = i * (q @ v), i * (q * e2).sum(1)
    m = b & (u >= -1e-5) & (w >= -1e-5) & (u + w <= 1 + 1e-5) & (k > 0)
    return k[m].min() if m.any() else None


def tete(Q, maxi=6, tol=0.16):
    """Casque, chapeau, bonnet : anneaux à huit pans, à la vraie largeur et profondeur à chaque hauteur ; ne découvre jamais le cube de la tête."""
    T = triangles(Q)[0]
    P = T.reshape(-1, 3)
    y0, y1 = P[:, 1].min(), P[:, 1].max()
    ys = np.arange(y0 + 0.03, y1 - 0.02, 0.2)
    R = []
    for y in ys:
        X = [12 - k for z in (-2.6, -1.4, 1.4, 2.6) for s in (-1, 1) if (k := bord(T, np.array([12.0 * s, y, z]), np.array([-s, 0.0, 0]))) is not None and k < 12]
        A = [12 - k for x in (-2.4, -1.2, 1.2, 2.4) if (k := bord(T, np.array([x, y, -12.0]), np.array([0, 0, 1.0]))) is not None and k < 12]
        B = [12 - k for x in (-2.4, -1.2, 1.2, 2.4) if (k := bord(T, np.array([x, y, 12.0]), np.array([0, 0, -1.0]))) is not None and k < 12]
        G = [[12 - k for u in (-1, 1) if (k := bord(T, np.array([8.4853 * u, y, 8.4853 * s]), np.array([-u * 0.70711, 0, -s * 0.70711]))) is not None and k < 12] for s in (-1, 1)]
        med = lambda l: float(np.median(l)) if l else np.nan
        R.append([med(X), med(A), med(B), med(G[0]), med(G[1])])
    R = np.array(R)
    dev, der = ~np.isnan(R[:, 1]), ~np.isnan(R[:, 2])
    for k in range(5):
        v = np.isnan(R[:, k])
        if v.all():
            R[:, k] = 4.2
        elif v.any():
            R[v, k] = np.interp(np.nonzero(v)[0], np.nonzero(~v)[0], R[~v, k])
    # hauteurs utiles : on garde les points où le profil tourne
    g = [0, len(ys) - 1]
    while len(g) < maxi:
        g.sort()
        I = np.array([np.interp(np.arange(len(ys)), g, R[g, k]) for k in range(5)]).T
        e = np.abs(I - R).max(1)
        i = int(np.argmax(e))
        if e[i] < tol:
            break
        g.append(i)
    g.sort()
    A = []
    for i in g:
        y, (x, za, zb, ga, gb) = ys[i], R[i]
        y = y0 if i == 0 else y1 if i == len(ys) - 1 else y
        dans = -8.05 < y < 0.02
        if dans:
            x, za, zb = max(x, 4.1), max(za, 4.1), max(zb, 4.1)
        c = [float(np.clip(x + z - 1.41421 * r, 0, min(x, z) * 0.95)) for z, r in ((za, ga), (zb, gb))]
        if dans:
            c = [min(v, max(0.0, x + z - 8.2)) for v, z in zip(c, (za, zb))]
        A.append((y, -x, x, -za, zb, *[v if v > 0.15 else 0 for v in c]))
    out = []
    for k, (a, b) in enumerate(zip(A, A[1:])):                                       # visage libre : pas de face devant là où la pièce est ouverte
        m = (ys >= a[0] - 0.05) & (ys <= b[0] + 0.05)
        out.append((a, b, dev[m].mean() > 0.35 if m.any() else True, der[m].mean() > 0.35 if m.any() else True))
    F = []
    tous = anneau(A, "h", doux=True)
    n = 0
    for a, b, av, ar in out:
        f = anneau([a, b])
        for q, nn, _ in f:
            g_ = next((t for t in tous if np.abs(t[0] - q).max() < 1e-6), None)
            if (not av and nn[2] < -0.3) or (not ar and nn[2] > 0.3):
                continue
            F.append(g_ if g_ is not None else (q, nn, np.tile(nn, (4, 1))))
    F += [t for t in tous if abs(t[1][1]) > 0.999]
    return F


# ------------------------------------------------------------------------------------------------- grappes de boîtes
def morceaux(d, part):
    """Volumes d'une partie sans les petits détails : [(encombrement (2, 3), volume plein)] ; un cube, ou un groupe de surfaces libres qui se touchent."""
    out = []
    for c in (d.get("parts") or {}).get(part, []):
        if not c.get("detail") and c.get("faces", FACES6):
            q = np.concatenate([p for p, _ in jeu._cube({**c, "faces": FACES6})])
            out.append((np.array([q.min(0), q.max(0)]), float(np.prod(c["size"]))))
    P = [np.array(f["v"], float).reshape(4, 3) for f in (d.get("faces") or {}).get(part, []) if not f.get("loin") and not f.get("detail")]
    par = list(range(len(P)))

    def tete_(i):
        while par[i] != i:
            i = par[i]
        return i
    K = {}
    for i, p in enumerate(P):
        for v in p:
            k = tuple(np.round(v, 2))
            if k in K:
                par[tete_(i)] = tete_(K[k])
            else:
                K[k] = i
    G = {}
    for i in range(len(P)):
        G.setdefault(tete_(i), []).append(P[i])
    for l in G.values():
        q = np.concatenate(l)
        b = np.array([q.min(0), q.max(0)])
        out.append((b, float(np.prod(b[1] - b[0])) * 0.8))
    return out


def reunir(M, nb, seuil=1.2, large=99.0):
    """Réunit les volumes deux par deux, toujours là où on ajoute le moins de vide, jusqu'à nb boîtes."""
    B = [[b.copy(), min(v, float(np.prod(b[1] - b[0])))] for b, v in M if np.prod(np.sort(b[1] - b[0])[1:]) > 0.6]
    vol = lambda b: float(np.prod(b[1] - b[0]))
    while len(B) > 1:
        m = None
        for i in range(len(B)):
            for j in range(i + 1, len(B)):
                u = np.array([np.minimum(B[i][0][0], B[j][0][0]), np.maximum(B[i][0][1], B[j][0][1])])
                x = np.minimum(B[i][0][1], B[j][0][1]) - np.maximum(B[i][0][0], B[j][0][0])      # partie commune : comptée une seule fois
                c = vol(u) - B[i][1] - B[j][1] + (float(np.prod(x)) if (x > 0).all() else 0) + (1e6 if u[1][0] - u[0][0] > large else 0)
                if m is None or c < m[0]:
                    m = (c, i, j, u)
        if m[0] > 1e5:                                                           # plus rien à réunir sans déborder : on garde les plus gros
            B = sorted(B, key=lambda b: -vol(b[0]))[:nb]
            break
        if len(B) <= nb and m[0] > seuil:
            break
        c, i, j, u = m
        B[i] = [u, vol(u) - (c if c < 1e5 else 0)]
        B.pop(j)
    return [b for b, _ in B]


def boites_grappes(d, part, nb, coeur=(), vert="hb", seuil=1.2, mini=1.3, gros=False):
    """Boîtes au plus juste ; une face n'est gardée que si on en voit vraiment un morceau (pas dans le corps du joueur ni dans une autre boîte). vert : dessus (h), dessous (b)."""
    M = morceaux(d, part)
    if gros:                                                                    # feuilles, franges : peintes, pas en volume
        m = max((np.prod(b[1] - b[0]) for b, _ in M), default=0)
        M = [x for x in M if np.prod(x[0][1] - x[0][0]) > 0.3 * m]
    B = reunir(M, nb, seuil)
    F = []
    pleins = B + [np.array(c, float) for c in coeur]
    for i, b in enumerate(B):
        for q, n in six(b):
            if (n[1] < -0.5 and "h" not in vert) or (n[1] > 0.5 and "b" not in vert):
                continue
            s, t = np.meshgrid(np.linspace(0.03, 0.97, 14), np.linspace(0.03, 0.97, 14))
            p = (q[0] * ((1 - s) * (1 - t))[..., None] + q[1] * (s * (1 - t))[..., None] + q[2] * (s * t)[..., None] + q[3] * ((1 - s) * t)[..., None]).reshape(-1, 3) + n * 0.10
            cache = np.zeros(len(p), bool)
            for k, c in enumerate(pleins):
                if k != i:
                    cache |= ((p > c[0] - 0.02) & (p < c[1] + 0.02)).all(1)
            aire = np.linalg.norm(q[1] - q[0]) * np.linalg.norm(q[3] - q[0])
            if (1 - cache.mean()) * aire > min(mini, 0.4 * aire):
                F.append((q, n, np.tile(n, (4, 1))))
    return F


def six(b):
    (x0, y0, z0), (x1, y1, z1) = b
    return [(np.array(q, float), np.array(n, float)) for q, n in (
        ([(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], (0, 0, -1)), ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)), ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0)),
        ([(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], (1, 0, 0)), ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)), ([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], (0, 1, 0)))]


# ------------------------------------------------------------------------------------------------- rangement
class Zones:
    """Places vides d'une image, cherchées par somme cumulée."""

    def __init__(self, occ):
        self.o = occ.copy()

    def placer(self, w, h):
        w, h = w + 2, h + 2
        s = np.zeros((self.o.shape[0] + 1, self.o.shape[1] + 1), np.int32)
        s[1:, 1:] = self.o.astype(np.int32).cumsum(0).cumsum(1)
        a = s[h:, w:] - s[:-h, w:] - s[h:, :-w] + s[:-h, :-w]
        y, x = np.nonzero(a == 0)
        if not len(y):
            return None
        i = np.argmax(y * 4096 - x)                                               # du bas vers le haut
        y, x = y[i], x[i]
        self.o[y:y + h, x:x + w] = True
        return x + 1, y + 1


FACES6 = ("DOWN", "UP", "WEST", "NORTH", "EAST", "SOUTH")


def occupe(D, img):
    """Pixels pris par l'image ou par une face (même vide)."""
    H, W = img.shape[:2]
    occ = img[..., 3] > 0
    for d in D:
        tw, th = d["texture_size"]
        for bloc in ("parts", "slim_parts", "faces"):
            for part in (d.get(bloc) or {}):
                for q, u in (quads({**d, "parts": d.get(bloc), "faces": None}, part) if bloc != "faces" else quads({**d, "parts": None}, part)):
                    a, b = np.floor(u.min(0) * (W, H)).astype(int), np.ceil(u.max(0) * (W, H)).astype(int)
                    occ[max(0, a[1]):b[1], max(0, a[0]):b[0]] = True
    o = occ.copy()
    o[1:] |= occ[:-1]
    o[:-1] |= occ[1:]
    o[:, 1:] |= occ[:, :-1]
    o[:, :-1] |= occ[:, 1:]
    return o


# ------------------------------------------------------------------------------------------------- une tenue
def dehors_de(b, R):
    """Vrai si le volume dépasse nettement des anneaux de la tête."""
    x0, x1 = min(q[:, 0].min() for q in R), max(q[:, 0].max() for q in R)
    (ax, ay, az), (bx, by, bz) = b
    c = [q for q in R if q[:, 1].min() < (ay + by) / 2 < q[:, 1].max()] or R
    lx, z0, z1 = max(np.abs(q[:, 0]).max() for q in c), min(q[:, 2].min() for q in c), max(q[:, 2].max() for q in c)
    return bx - ax < 7.5 and (bx > lx + 0.45 or ax < -lx - 0.45 or az < z0 - 0.55 or bz > z1 + 0.55 or by > max(q[:, 1].max() for q in R) + 0.8)


def faces_boite(b, R):
    """Faces d'un accessoire de tête, sauf celle collée à la coque."""
    c = (b[0] + b[1]) / 2
    k = int(np.argmax(np.abs([c[0] / 5.2, 0, c[2] / 5.6])))
    return [(q, n, np.tile(n, (4, 1))) for q, n in six(b) if n[k] * np.sign(c[k]) > -0.5]


NB_TETE = 3
TETE, TORSE = ((-4.05, -8.05, -4.05), (4.05, 0.02, 4.05)), ((-4.05, -0.05, -2.05), (4.05, 12.05, 2.05))
BRAS = {"right_arm": ((-3.05, -2.05, -2.05), (1.05, 10.05, 2.05)), "left_arm": ((-1.05, -2.05, -2.05), (3.05, 10.05, 2.05))}
JAMBE = ((-2.05, -0.05, -2.05), (2.05, 12.05, 2.05))
# (pièce, partie) -> (nombre de boîtes au plus, dessus/dessous permis, image pleine, distance de lecture dehors, dedans, plus petit morceau visible gardé)
GRAPPES = {("chest", "body"): (3, "", True, 0.6, 2.2, 2.0), ("chest", "arm"): (2, "h", True, 0.6, 2.2, 1.6), ("vest", "body"): (9, "hb", False, 0.6, 2.2, 1.3), ("vest", "arm"): (2, "h", False, 0.6, 2.2, 1.3), ("vest", "leg"): (2, "b", False, 0.6, 2.2, 1.3),
           ("hands", "arm"): (2, "b", True, 0.6, 2.2, 1.6), ("legs", "body"): (2, "", True, 0.6, 2.2, 2.0), ("legs", "leg"): (3, "", True, 0.6, 2.2, 2.0), ("feet", "leg"): (2, "b", True, 0.6, 2.2, 2.0),
           ("face", "head"): (2, "b", False, 1.3, 2.0, 2.0), ("face", "body"): (2, "", False, 1.0, 2.2, 1.3), ("head", "body"): (2, "", False, 1.0, 2.2, 1.3)}
REGLES = {                                                                          # (épaisseur de changement tolérée, nombre de boîtes au plus, dessus, dessous, image pleine)
    ("chest", "body"): (0.9, 1, False, False, True), ("chest", "arm"): (0.55, 2, True, False, True), ("vest", "body"): (0.55, 4, True, False, False), ("vest", "arm"): (0.6, 2, True, False, False), ("vest", "leg"): (0.6, 1, False, True, False),
    ("hands", "arm"): (0.5, 2, False, True, True), ("legs", "body"): (0.8, 1, False, False, True), ("legs", "leg"): (0.6, 2, False, False, True), ("knees", "leg"): (0.6, 1, False, False, False), ("feet", "leg"): (0.45, 2, False, True, True),
    ("face", "head"): (0.6, 2, False, True, False), ("face", "body"): (0.6, 1, False, False, False), ("head", "body"): (0.6, 1, False, False, False)}


class Plein(Exception):
    """Plus de place libre dans l'image à cette finesse."""


PLAFOND = 198


def tenue(t, sortie, nouveaux=(), dit=True):
    """Au plus PLAFOND faces : on retire des boîtes au gilet et aux jambes tant qu'il le faut ; la finesse baisse si l'image est pleine."""
    global NB_TETE
    base, nt = dict(GRAPPES), NB_TETE
    try:
        for gilet, jambe, nt_ in ((9, 3, 3), (9, 2, 3), (8, 2, 3), (8, 2, 2), (7, 2, 2), (6, 2, 2), (5, 2, 1), (4, 1, 1)):
            GRAPPES[("vest", "body")] = (gilet, *base[("vest", "body")][1:])
            GRAPPES[("legs", "leg")] = (jambe, *base[("legs", "leg")][1:])
            NB_TETE = nt_
            for dens in (DENS, 3.5, 3.0):
                try:
                    a, b, ligne = _tenue(t, sortie, nouveaux, dens)
                    break
                except Plein:
                    continue
            else:
                raise SystemExit(f"{t} : plus de place dans l'image")
            if sum(b.values()) <= PLAFOND:
                break
        if dit:
            print(ligne, f"| gilet {gilet}", flush=True)
        return a, b
    finally:
        GRAPPES.clear()
        GRAPPES.update(base)
        NB_TETE = nt


def _tenue(t, sortie, nouveaux=(), dens=DENS):
    sortie = Path(sortie) / "assets/heraliz_armory"
    dossiers = [Path(n) for n in nouveaux] + [EQ]
    J = {}
    for p in PIECES:
        f = next((d / f"armor/{t}/{p}.json" for d in dossiers if (d / f"armor/{t}/{p}.json").exists()), None)
        if f:
            J[p] = json.loads(f.read_text())
    images = {}
    for p, d in J.items():
        images.setdefault(d["texture"], []).append(p)
    bilan = {}
    for tex, ps in images.items():
        fi = next(d / tex.split(":")[1] for d in dossiers if (d / tex.split(":")[1]).exists())
        img = np.asarray(Image.open(fi).convert("RGBA")).copy()
        H, W = img.shape[:2]
        Z = Zones(occupe([J[p] for p in ps], img))
        L = []
        for p in ps:
            d = J[p]
            for part in ("head", "body", "right_arm", "left_arm", "right_leg", "left_leg"):
                Q = quads(d, part)
                if not Q:
                    continue
                G = quads(d, part, True) or Q
                genre = part.split("_")[-1]
                if p == "head" and part == "head":
                    F = [(*f, (False, 1.3, 1.0, 0.17)) for f in tete(G)]                  # lecture courte : jamais l'intérieur du casque par l'ouverture
                    # écouteurs, rails, poches : ce qui dépasse vraiment de la coque a sa boîte
                    R = [f[0] for f in F if abs(f[1][1]) < 0.999]
                    dd = {"parts": {part: []}, "faces": {part: []}}
                    acc = [m for m in morceaux(d, part) if dehors_de(m[0], R) and m[1] > 0.38 * np.prod(m[0][1] - m[0][0])]
                    for b in reunir(acc, NB_TETE, 0.8, 5.5):
                        F += [(*f, (False, 0.6, 1.6)) for f in faces_boite(b, R)]
                elif (p, genre) in GRAPPES:
                    nb, vert, plein, deh, ded, mini = GRAPPES[(p, genre)]
                    coeur = [TETE, TORSE] if genre in ("body", "head") else [BRAS[part]] if genre == "arm" else [JAMBE]
                    F = [(*f, (plein, deh, ded, 0.12 if p == "face" else 0.25)) for f in boites_grappes(d, part, nb, coeur, vert, mini=mini, gros=p == "face")]
                else:
                    tol, maxi, ha, ba, plein = REGLES.get((p, genre), (0.6, 2, True, True, False))
                    F = []
                    lots = [G]
                    if p == "knees":                                               # coque devant, sangles autour de la jambe
                        av = [x for x in G if x[0][:, 2].max() < -2.35]
                        lots = [av, [x for x in G if x[0][:, 2].max() >= -2.35]] if av else [G]
                    for k, g_ in enumerate(lots):
                        if g_:
                            f = tranches(g_, tol, maxi=maxi, haut=ha or (p == "knees" and k == 0), bas=ba or (p == "knees" and k == 0))
                            F += [(*x, plein) for x in f if not (p == "knees" and k == 0 and len(lots) > 1 and x[1][2] > 0.9)]
                T, U = triangles(Q)
                for q, n, N, plein in F:
                    w, h = max(2, round(max(np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[3])) * dens)), max(2, round(max(np.linalg.norm(q[3] - q[0]), np.linalg.norm(q[2] - q[1])) * dens))
                    a, part_vue = peindre(q, n, w, h, T, U, img, plein)
                    if part_vue < 0.04:                                             # rien à voir de ce côté : pas de face
                        continue
                    L.append((p, part, q, N, a))
        for p, part, q, N, a in sorted(L, key=lambda v: -v[4].shape[0] * 1000 - v[4].shape[1]):
            h, w = a.shape[:2]
            pl = Z.placer(w, h)
            if pl is None:
                raise Plein()
            x, y = pl
            v = np.clip(a, 0, 255).round().astype(np.uint8)
            v[..., 3] = np.where(v[..., 3] > 245, 255, v[..., 3])
            img[y:y + h, x:x + w] = v
            for yy, xx, s in ((y - 1, slice(x, x + w), v[0]), (y + h, slice(x, x + w), v[-1])):
                img[yy, xx] = s
            img[y:y + h, x - 1], img[y:y + h, x + w] = v[:, 0], v[:, -1]
            tw, th = J[p]["texture_size"]
            kx, ky = tw / W, th / H
            uv = [x * kx, y * ky, (x + w) * kx, y * ky, (x + w) * kx, (y + h) * ky, x * kx, (y + h) * ky]
            J[p].setdefault("faces", {}).setdefault(part, []).append({"v": [round(float(z), 3) for z in q.ravel()], "uv": [round(float(z), 4) for z in uv], "n": [round(float(z), 3) for z in N.ravel()], "loin": True})
            bilan[p] = bilan.get(p, 0) + 1
        g = sortie / tex.split(":")[1]
        g.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(img).save(g, optimize=True)
    avant = {}
    for p, d in J.items():
        avant[p] = 0
        for b in ("parts", "slim_parts"):
            for l in (d.get(b) or {}).values():
                for c in l:
                    if b == "parts" and not c.get("detail"):
                        avant[p] += len(c.get("faces", FACES6))
                    c["detail"] = True
        for l in (d.get("faces") or {}).values():
            for f in l:
                if not f.get("loin"):
                    avant[p] += 0 if f.get("detail") else 1
                    f["detail"] = True
        g = sortie / f"armor/{t}/{p}.json"
        g.parent.mkdir(parents=True, exist_ok=True)
        g.write_text(json.dumps(d, indent=1, ensure_ascii=False))
    return avant, bilan, f"{t:11s} de loin : {sum(avant.values()):4d} -> {sum(bilan.values()):4d} | " + " ".join(f"{p} {avant[p]}>{bilan.get(p, 0)}" for p in J) + f" | finesse {dens}"


if __name__ == "__main__":
    for t in (sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] != "tout" else DIX):
        tenue(t, sys.argv[1], sys.argv[3:])
