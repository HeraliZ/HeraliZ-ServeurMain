"""Version lointaine d'une pièce (au-delà de 24 blocs) : volume très simple, dont l'image est prise sur la pièce de près par lancer de rayons. Rien à redessiner.
Chaque face lointaine reçoit une petite image dans la partie libre de l'image de la tenue.   python3 loin.py <dossier de la tenue assemblée> <tenue>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from facettes import _ranger
from tenue import boucher


def pres(d, part):
    """Facettes de près d'une partie, repère local du jeu : triangles (n, 3, 3), images (n, 3, 2) 0..1."""
    tw, th = d["texture_size"]
    T, U = [], []
    for f in d["faces"].get(part, []):
        if f.get("loin"):
            continue
        q, u = np.array(f["v"], float).reshape(4, 3), np.array(f["uv"], float)
        u = u.reshape(4, 2) if len(u) == 8 else np.array([(u[0], u[1]), (u[0] + u[2], u[1]), (u[0] + u[2], u[1] + u[3]), (u[0], u[1] + u[3])])
        for a, b, c in ((0, 1, 2), (0, 2, 3)):
            if np.linalg.norm(np.cross(q[b] - q[a], q[c] - q[a])) > 1e-6:
                T.append(q[[a, b, c]])
                U.append(u[[a, b, c]] / (tw, th))
    return np.array(T), np.array(U)


def rayons(O, D, T, tmax):
    """Premier triangle touché par chaque rayon parallèle à D : (indice, u, v), -1 si rien."""
    a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    N = len(O)
    bi, bt, bu, bv = np.full(N, -1), np.full(N, np.inf), np.zeros(N), np.zeros(N)
    for k in range(len(T)):
        h = np.cross(D, e2[k])
        det = h @ e1[k]
        if abs(det) < 1e-9:
            continue
        s = O - a[k]
        u = (s @ h) / det
        q = np.cross(s, e1[k])
        v = (q @ D) / det
        t = (q @ e2[k]) / det
        m = (u >= -1e-5) & (v >= -1e-5) & (u + v <= 1 + 1e-5) & (t >= 0) & (t < tmax) & (t < bt)
        bi[m], bt[m], bu[m], bv[m] = k, t[m], u[m], v[m]
    return bi, bu, bv


def peindre(q, w, h, T, U, img, dehors=2.4, dedans=2.8, sur=2):
    """Image w x h de la face q (haut gauche, haut droite, bas droite, bas gauche) : ce qu'on voit de la pièce de près en la regardant tout droit."""
    n = np.cross(q[1] - q[0], q[3] - q[0]) + np.cross(q[3] - q[2], q[1] - q[2])
    n /= np.linalg.norm(n)
    if n @ (q.mean(0) - T.reshape(-1, 3).mean(0)) < 0:
        n = -n
    W, H = w * sur, h * sur
    x, y = np.meshgrid((np.arange(W) + 0.5) / W, (np.arange(H) + 0.5) / H)
    P = (q[0] * ((1 - x) * (1 - y))[..., None] + q[1] * (x * (1 - y))[..., None] + q[2] * (x * y)[..., None] + q[3] * ((1 - x) * y)[..., None]).reshape(-1, 3)
    bi, bu, bv = rayons(P + n * dehors, -n, T, dehors + dedans)
    ok = bi >= 0
    t = U[np.maximum(bi, 0)]
    uv = t[:, 0] * (1 - bu - bv)[:, None] + t[:, 1] * bu[:, None] + t[:, 2] * bv[:, None]
    a = img[np.clip((uv[:, 1] * img.shape[0]).astype(int), 0, img.shape[0] - 1), np.clip((uv[:, 0] * img.shape[1]).astype(int), 0, img.shape[1] - 1)].astype(float)
    ok &= a[:, 3] > 25
    b = ok.reshape(h, sur, w, sur).astype(float)
    k = b.sum((1, 3))
    rgb = (a[:, :3].reshape(h, sur, w, sur, 3) * b[..., None]).sum((1, 3)) / np.maximum(k, 1e-6)[..., None]
    return rgb, k >= sur * sur * 0.5


def anneau(R, bouts="", sans=()):
    """Faces d'une pile d'anneaux [(y, x0, x1, z0, z1, coupe avant, coupe arrière)], repère local du jeu (y vers le bas, de haut en bas)."""
    P = []
    for y, x0, x1, z0, z1, ca, cr in R:
        P.append([np.array(p, float) for p in ((x0 + ca, y, z0), (x1 - ca, y, z0), (x1, y, z0 + ca), (x1, y, z1 - cr), (x1 - cr, y, z1), (x0 + cr, y, z1), (x0, y, z1 - cr), (x0, y, z0 + ca))])
    F = []
    for a, b in zip(P, P[1:]):
        for i in range(8):
            j = (i + 1) % 8
            if i in sans or np.linalg.norm(a[i] - a[j]) + np.linalg.norm(b[i] - b[j]) < 0.02:
                continue
            F.append(np.array([a[j], a[i], b[i], b[j]]))
    for c, p in (("h", P[0]), ("b", P[-1])):                                       # h : dessus, b : dessous
        if c in bouts:
            q = [p[i] for i in range(8) if np.linalg.norm(p[i] - p[i - 1]) > 0.02]
            lo, hi = 0, len(q) - 1
            while hi - lo >= 2:
                F.append(np.array([q[hi], q[lo], q[lo + 1], q[max(hi - 1, lo + 1)]]))
                lo, hi = lo + 1, hi - 1
    return F


def quads(d, part, noms):
    l = [np.array(f["v"], float).reshape(4, 3) for f in d["faces"].get(part, []) if not f.get("loin") and (noms is None or f.get("nom") in noms)]
    return np.concatenate(l) if l else np.zeros((0, 3))


def coupe(d, part, noms, y0, y1):
    """Encombrement (x0, x1, z0, z1) des volumes nommés entre deux hauteurs."""
    P = []
    for f in d["faces"].get(part, []):
        if f.get("loin") or (noms is not None and f.get("nom") not in noms):
            continue
        q = np.array(f["v"], float).reshape(4, 3)
        s, t = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 9))
        p = q[0] * ((1 - s) * (1 - t))[..., None] + q[1] * (s * (1 - t))[..., None] + q[2] * (s * t)[..., None] + q[3] * ((1 - s) * t)[..., None]
        P.append(p.reshape(-1, 3))
    P = np.concatenate(P)
    P = P[(P[:, 1] >= y0 - 1e-6) & (P[:, 1] <= y1 + 1e-6)]
    return P[:, 0].min(), P[:, 0].max(), P[:, 2].min(), P[:, 2].max()


def tour_(T, ys, n=8, rmax=9.0, cx=0.0, cz=0.0):
    """Anneaux d'un volume rond : à chaque hauteur, n rayons vers l'axe, on garde le point touché."""
    R = []
    for y in ys:
        r = []
        for k in range(n):
            a = 2 * np.pi * (k + 0.5) / n
            v = np.array([np.sin(a), 0, -np.cos(a)])
            o = np.array([[cx, y, cz]]) + v * rmax
            i, u, w = rayons(o, -v, T, rmax)
            if i[0] >= 0:
                p = T[i[0]][0] * (1 - u[0] - w[0]) + T[i[0]][1] * u[0] + T[i[0]][2] * w[0]
                r.append(np.linalg.norm((p - [cx, y, cz])[[0, 2]]))
            else:
                r.append(np.nan)
        r = np.array(r)
        r = np.where(np.isnan(r), np.nanmedian(r) if np.isfinite(r).any() else 4.0, r)
        r = (r + r[::-1]) / 2                                                   # même forme à gauche et à droite
        R.append([np.array([cx + np.sin(2 * np.pi * (k + 0.5) / n) * r[k], y, cz - np.cos(2 * np.pi * (k + 0.5) / n) * r[k]]) for k in range(n)])
    F = []
    for a, b in zip(R, R[1:]):
        for i in range(n):
            j = (i + 1) % n
            F.append(np.array([a[j], a[i], b[i], b[j]]))
    q = R[0]
    lo, hi = 0, n - 1
    while hi - lo >= 2:
        F.append(np.array([q[hi], q[lo], q[lo + 1], q[max(hi - 1, lo + 1)]]))
        lo, hi = lo + 1, hi - 1
    return F


def touche_(T, o, v, tmax=9.0):
    i, u, w = rayons(np.array([o], float), np.array(v, float), T, tmax)
    if i[0] < 0:
        return None
    return T[i[0]][0] * (1 - u[0] - w[0]) + T[i[0]][1] * u[0] + T[i[0]][2] * w[0]


def casque(T, ys, peau=(-8.05, 0.05), bouts="h", ouvert=True):
    """Casque lointain : à chaque hauteur, la vraie largeur et la vraie profondeur, angles coupés mais jamais au point de découvrir le cube de la tête."""
    R = []
    for y in ys:
        X = [abs(p[0]) for z in (-3.2, -2.2, 3.2) for s in (-1, 1) if (p := touche_(T, (9 * s, y, z), (-s, 0, 0))) is not None]
        A = [-p[2] for x in (-2.0, 0.0, 2.0) if (p := touche_(T, (x, y, -9), (0, 0, 1))) is not None]
        B_ = [p[2] for x in (-2.0, 0.0, 2.0) if (p := touche_(T, (x, y, 9), (0, 0, -1))) is not None]
        dedans = peau[0] < y < peau[1]
        x, za, zb = (max(X) if X else 4.2), (max(A) if A else 4.2), (max(B_) if B_ else 4.2)
        if dedans:
            x, za, zb = max(x, 4.12), max(za, 4.12), max(zb, 4.12)
        c = []
        for s, z in ((-1, za), (1, zb)):
            r = [np.linalg.norm(p[[0, 2]]) for k in (-1, 1) if (p := touche_(T, (7 * k, y, 7 * s), (-k * 0.70711, 0, -s * 0.70711), 10)) is not None]
            v = x + z - 1.41421 * np.mean(r) if r else 1.2
            c.append(float(np.clip(v, 0, min(x, z) * 0.9 if not dedans else max(0, x + z - 8.22))))
        R.append((y, -x, x, -za, zb, c[0] if c[0] > 0.12 else 0, c[1] if c[1] > 0.12 else 0))
    if ouvert:                                                                # la dernière bande laisse le visage libre
        return anneau(R[:-1], bouts) + anneau(R[-2:], "", (0, 1, 7))
    return anneau(R, bouts)


def boites(d, part, noms, etages, bouts="", sans=(), coin=0.0):
    """Boîtes empilées aux hauteurs voulues, à la vraie taille des volumes nommés."""
    P = quads(d, part, noms)
    y0, y1 = P[:, 1].min(), P[:, 1].max()
    ys = [y0] + [e for e in etages if y0 < e < y1] + [y1]
    F = []
    for k, (a, b) in enumerate(zip(ys, ys[1:])):
        x0, x1, z0, z1 = coupe(d, part, noms, a + 0.05 * (b - a), b - 0.05 * (b - a))
        bo = ("h" if k > 0 or "h" in bouts else "") + ("b" if k == len(ys) - 2 and "b" in bouts else "")
        F += anneau([(a, x0, x1, z0, z1, coin, coin), (b, x0, x1, z0, z1, coin, coin)], bo, sans)
    return F


def normale(q):
    n = np.cross(q[1] - q[0], q[3] - q[0]) + np.cross(q[3] - q[2], q[1] - q[2])
    return n / max(np.linalg.norm(n), 1e-9)


def fabriquer(dossier, tenue, plan, zone, dmax=9.0):
    """plan : {pièce: {partie: [fonction(d) -> faces]}} ; « right_* » donne aussi la gauche en miroir. zone : (x, y, w, h) libre dans l'image."""
    dossier = Path(dossier)
    fi = dossier / f"textures/models/armor/{tenue}.png"
    im = np.asarray(Image.open(fi).convert("RGBA")).copy()
    J, L = {}, []
    for p, parts in plan.items():
        g = dossier / f"armor/{tenue}/{p}.json"
        if not g.exists():
            continue
        d = J[p] = json.loads(g.read_text())
        d["faces"] = {k: [f for f in l if not f.get("loin")] for k, l in d["faces"].items()}
        for part, fs in parts.items():
            miroir = part.endswith("*")
            part = part.rstrip("*")
            T, U = pres(d, part)
            if not len(T):
                continue
            c = T.reshape(-1, 3).mean(0)
            for f in fs:
                F = f(d, part, T)
                if not F:
                    continue
                m = np.mean([q.mean(0) for q in F], 0)
                for q in F:
                    if normale(q) @ (q.mean(0) - m) < 0:
                        q = q[[1, 0, 3, 2]]
                    L.append((p, part, miroir, q, T, U))
    dim = [((np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])) / 2, (np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1])) / 2) for *_, q, T, U in L]
    D = dmax
    while True:
        t = [(max(2, round(w * D)), max(2, round(h * D))) for w, h in dim]
        pl = _ranger(t, zone[2], zone[3], 1)
        if pl is not None:
            break
        D -= 0.25
    n = {}
    for (p, part, miroir, q, T, U), (w, h), (x, y) in zip(L, t, pl):
        rgb, ok = peindre(q, w, h, T, U, im)
        if p == "face" and abs(normale(q)[2]) > 0.9 and q[:, 2].mean() < 0:                            # ouverture des yeux : sombre, jamais bouchée par le tissu
            yy = q[0, 1] + (np.arange(h) + 0.5) / h * (q[3, 1] - q[0, 1])
            xx = q[0, 0] + (np.arange(w) + 0.5) / w * (q[1, 0] - q[0, 0])
            for a_, b_, coul in ((3.05, 0.62, (40, 29, 23)), (2.35, 0.40, (74, 58, 48))):
                m = (np.abs(yy + 3.95) < b_)[:, None] & (np.abs(xx) < a_)[None]
                if coul[0] > 50:
                    m &= (np.abs(np.abs(xx) - 1.75) < 0.6)[None]
                rgb[m], ok[m] = coul, True
        rgb = boucher(rgb, ok, [(0, 0, w, h)])
        x, y = x + zone[0], y + zone[1]
        a = np.clip(rgb, 0, 255).round().astype(np.uint8)
        im[y:y + h, x:x + w, :3], im[y:y + h, x:x + w, 3] = a, 255
        im[y - 1, x:x + w, :3], im[min(y + h, im.shape[0] - 1), x:x + w, :3] = a[0], a[-1]
        im[y:y + h, x - 1, :3] = a[:, 0]
        if x + w < im.shape[1]:
            im[y:y + h, x + w, :3] = a[:, -1]
        im[max(0, y - 1):y + h + 1, max(0, x - 1):x + w + 1, 3] = 255
        uv = [x, y, x + w, y, x + w, y + h, x, y + h]
        J[p]["faces"].setdefault(part, []).append({"v": [round(float(v), 3) for v in q.ravel()], "uv": uv, "n": [round(float(v), 3) for v in np.tile(normale(q), 4)], "loin": True})
        n[p] = n.get(p, 0) + 1
        if miroir:
            g = q[[1, 0, 3, 2]].copy()
            g[:, 0] = -g[:, 0]
            J[p]["faces"].setdefault(part.replace("right", "left"), []).append({"v": [round(float(v), 3) for v in g.ravel()], "uv": [uv[2], uv[3], uv[0], uv[1], uv[6], uv[7], uv[4], uv[5]], "n": [round(float(v), 3) for v in np.tile(normale(g), 4)], "loin": True})
            n[p] += 1
    for p, d in J.items():
        for l in d["faces"].values():
            for f in l:
                if not f.get("loin"):
                    f["detail"] = True
        (dossier / f"armor/{tenue}/{p}.json").write_text(json.dumps(d))
    Image.fromarray(im).save(fi, optimize=True)
    print(tenue, "version lointaine :", sum(n.values()), "faces", n, "densité", D)
    return sum(n.values())


# Plan commun à toutes les tenues : seuls les noms de volumes comptent.
B = lambda noms, etages=(), bouts="", sans=(), coin=0.0: (lambda d, part, T: boites(d, part, noms, etages, bouts, sans, coin) if len(quads(d, part, noms)) else [])
PLAN = {
    "chest": {"body": [B(("veste",))], "right_arm*": [B(("manche",), (4.0,), "h")]},
    "vest": {"body": [B(("pp_av",), (), "hb", (4,)), B(("pp_ar",), (), "hb", (0,)), B(("bretelle",), (), "h"), B(("ventrale",), (), "", (0, 4)), B(("pm0", "pm1", "pm2", "ch0", "ch1", "ch2"), (), "hb", (4,)), B(("dos",), (), "hb", (0,)), B(("flanc",), (), "hb", (2,))]},
    "hands": {"right_arm*": [B(("revers",),), B(("paume", "doigts"), (), "b")]},
    "legs": {"body": [B(("ceinture",))], "right_leg*": [B(("pantalon",))], "right_leg": [B(("etui",), (), "h", (6,))], "left_leg": [B(("cargo",), (), "h", (2,))]},
    "knees": {"right_leg*": [B(("genou",), (), "hb", (4,))]},
    "feet": {"right_leg*": [B(("botte",), (9.3,), "b")]},
    "head": {"head": [lambda d, part, T: casque(T, (-9.75, -8.8, -6.8, -5.1, -3.4))]},
    "face": {"head": [lambda d, part, T: casque(T, (-6.0, -2.6, 1.0), bouts="b", ouvert=False)]},
}

if __name__ == "__main__":
    fabriquer(sys.argv[1], sys.argv[2], PLAN, tuple(int(v) for v in sys.argv[3].split(",")))
