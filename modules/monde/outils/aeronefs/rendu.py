"""Aperçu hors du jeu d'un modèle .geo, avec le même calcul de lumière que le programme de dessin du mod (shaders/core/aeronef) : lumière du
ciel, soleil, reflet selon la brillance (alpha des pièces pleines), vitres. Sans le jeu : pas de carte, décor simple.

    python rendu.py <modele.geo> <texture.png> <sortie.png> [--cam AZIMUT HAUTEUR DISTANCE] [--cible X Y Z] [--focale D] [--taille L H]
        [--lacet D] [--tangage D] [--roulis D] [--flou] [--sol HAUTEUR] [--cache a,b] [--vanille] [--rotor D]
"""
import argparse
import math

import numpy as np
from numba import njit
from PIL import Image

SOLEIL = np.array([0.52, 0.72, 0.46])
SOLEIL /= np.linalg.norm(SOLEIL)
L0 = np.array([0.2, 1.0, -0.7]) / np.linalg.norm([0.2, 1.0, -0.7])
L1 = np.array([-0.2, 1.0, 0.7]) / np.linalg.norm([-0.2, 1.0, 0.7])


def lire(chemin):
    parts, ordre, passes, points, tex, c = {}, [], {}, {}, (64, 64), None
    for l in open(chemin, encoding="utf-8"):
        t = l.split()
        if not t or t[0][0] == "#":
            continue
        if t[0] == "texture":
            tex = (float(t[1]), float(t[2]))
        elif t[0] == "pass":
            passes[t[1]] = t[2]
        elif t[0] == "point":
            points[t[1]] = np.array([float(a) for a in t[2:5]]) / 16
        elif t[0] == "part":
            c = t[1]
            v = [float(a) for a in t[2:8]]
            parts[c] = dict(pos=np.array(v[:3]), rot=v[3:], q=[])
            ordre.append(c)
        elif t[0] == "quad":
            parts[c]["q"].append(np.array([float(a) for a in t[1:33]]).reshape(4, 8))
        elif t[0] == "box":
            v = [float(a) for a in t[1:32]]
            x0, y0, z0, w, h, d, g = v[:7]
            a, b = np.array([x0 - g, y0 - g, z0 - g]), np.array([x0 + w + g, y0 + h + g, z0 + d + g])
            s = lambda i, j, k: [(a, b)[i][0], (a, b)[j][1], (a, b)[k][2]]
            v7, vA, v1, v2, v3, v4, v5, v6 = s(0, 0, 0), s(1, 0, 0), s(1, 1, 0), s(0, 1, 0), s(0, 0, 1), s(1, 0, 1), s(1, 1, 1), s(0, 1, 1)
            F = [[v4, v3, v7, vA], [v1, v2, v6, v5], [v7, v3, v6, v2], [vA, v7, v2, v1], [v4, vA, v1, v5], [v3, v4, v5, v6]]
            N = [[0, -1, 0], [0, 1, 0], [-1, 0, 0], [0, 0, -1], [1, 0, 0], [0, 0, 1]]
            for f in range(6):
                u1, q1, u2, q2 = v[7 + f * 4:11 + f * 4]
                uv = [(u2, q1), (u1, q1), (u1, q2), (u2, q2)]
                parts[c]["q"].append(np.array([[*p, *t_, *N[f]] for p, t_ in zip(F[f], uv)], float))
    return parts, ordre, passes, points, tex


def rot_zyx(rx, ry, rz):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])


def monter(modele, anim=None, cache=(), echelle=1.0):
    """Quadrilatères dans le repère naturel : (P [n,4,3], UV [n,4,2], N [n,4,3], passe [n])."""
    parts, ordre, passes, points, (W, H) = modele
    anim, mondes, S = anim or {}, {}, []
    F = np.array([-1, -1, 1.0])
    for p in ordre:
        if p.split("/")[0] in cache or p in cache:
            continue
        haut = p.rsplit("/", 1)[0] if "/" in p else None
        Mp, tp = mondes.get(haut, (np.eye(3), np.zeros(3)))
        r = list(parts[p]["rot"])
        for ax, val in anim.get(p, ()):
            r["xyz".index(ax)] += val
        M = Mp @ rot_zyx(*r)
        t = tp + Mp @ parts[p]["pos"] / 16
        mondes[p] = (M, t)
        ps = {"solid": 0, "glass": 1, "emissive": 2}[passes.get(p.split("/")[0], "solid")]
        for q in parts[p]["q"]:
            S.append((((q[:, :3] / 16) @ M.T + t) * F * echelle, q[:, 3:5] / [W, H], (q[:, 5:8] @ M.T) * F, ps))
    return np.array([s[0] for s in S]), np.array([s[1] for s in S]), np.array([s[2] for s in S]), np.array([s[3] for s in S])


@njit(cache=True)
def _raster(sp, uv, nm, wp, passe, tex, img, zb, cam, sol, amb, vanille, l0, l1, alpha):
    H, W = zb.shape
    th, tw = tex.shape[0], tex.shape[1]
    for q in range(sp.shape[0]):
        for tr in range(2):
            i0, i1, i2 = (0, 1, 2) if tr == 0 else (0, 2, 3)
            z0, z1, z2 = sp[q, i0, 2], sp[q, i1, 2], sp[q, i2, 2]
            if z0 < 0.05 or z1 < 0.05 or z2 < 0.05:
                continue
            ax, ay, bx, by, cx, cy = sp[q, i0, 0], sp[q, i0, 1], sp[q, i1, 0], sp[q, i1, 1], sp[q, i2, 0], sp[q, i2, 1]
            aire = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
            if aire > -1e-9:
                continue
            x0, x1 = max(0, int(min(ax, bx, cx))), min(W - 1, int(max(ax, bx, cx)) + 1)
            y0, y1 = max(0, int(min(ay, by, cy))), min(H - 1, int(max(ay, by, cy)) + 1)
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    px, py = x + 0.5, y + 0.5
                    w0 = ((bx - px) * (cy - py) - (by - py) * (cx - px)) / aire
                    w1 = ((cx - px) * (ay - py) - (cy - py) * (ax - px)) / aire
                    w2 = 1 - w0 - w1
                    if w0 < -1e-6 or w1 < -1e-6 or w2 < -1e-6:
                        continue
                    iz = w0 / z0 + w1 / z1 + w2 / z2
                    z = 1 / iz
                    if z >= zb[y, x]:
                        continue
                    k0, k1, k2 = w0 / z0 * z, w1 / z1 * z, w2 / z2 * z
                    u = (k0 * uv[q, i0, 0] + k1 * uv[q, i1, 0] + k2 * uv[q, i2, 0]) * tw
                    v = (k0 * uv[q, i0, 1] + k1 * uv[q, i1, 1] + k2 * uv[q, i2, 1]) * th
                    if vanille:
                        i, j = min(max(int(u), 0), tw - 1), min(max(int(v), 0), th - 1)
                        r, g, b, a = tex[j, i, 0], tex[j, i, 1], tex[j, i, 2], tex[j, i, 3]
                    else:
                        u, v = u - 0.5, v - 0.5
                        i, j = int(math.floor(u)), int(math.floor(v))
                        fu, fv = u - i, v - j
                        r = g = b = a = 0.0
                        for dj in range(2):
                            for di in range(2):
                                w = (fu if di else 1 - fu) * (fv if dj else 1 - fv)
                                ii, jj = min(max(i + di, 0), tw - 1), min(max(j + dj, 0), th - 1)
                                r += w * tex[jj, ii, 0]
                                g += w * tex[jj, ii, 1]
                                b += w * tex[jj, ii, 2]
                                a += w * tex[jj, ii, 3]
                    p = passe[q]
                    if p == 2:
                        img[y, x, 0] = min(1.0, img[y, x, 0] + r * a)
                        img[y, x, 1] = min(1.0, img[y, x, 1] + g * a)
                        img[y, x, 2] = min(1.0, img[y, x, 2] + b * a)
                        continue
                    nx = k0 * nm[q, i0, 0] + k1 * nm[q, i1, 0] + k2 * nm[q, i2, 0]
                    ny = k0 * nm[q, i0, 1] + k1 * nm[q, i1, 1] + k2 * nm[q, i2, 1]
                    nz = k0 * nm[q, i0, 2] + k1 * nm[q, i1, 2] + k2 * nm[q, i2, 2]
                    n = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
                    nx, ny, nz = nx / n, ny / n, nz / n
                    if vanille:
                        d = min(1.0, 0.4 + 0.6 * max(0.0, nx * l0[0] + ny * l0[1] + nz * l0[2]) + 0.6 * max(0.0, nx * l1[0] + ny * l1[1] + nz * l1[2]))
                        if a < 0.1 and p == 0:
                            continue
                        r, g, b = r * d, g * d, b * d
                    else:
                        vx = cam[0] - (k0 * wp[q, i0, 0] + k1 * wp[q, i1, 0] + k2 * wp[q, i2, 0])
                        vy = cam[1] - (k0 * wp[q, i0, 1] + k1 * wp[q, i1, 1] + k2 * wp[q, i2, 1])
                        vz = cam[2] - (k0 * wp[q, i0, 2] + k1 * wp[q, i1, 2] + k2 * wp[q, i2, 2])
                        n = math.sqrt(vx * vx + vy * vy + vz * vz)
                        vx, vy, vz = vx / n, vy / n, vz / n
                        d = nx * sol[0] + ny * sol[1] + nz * sol[2]
                        lum = amb * (0.56 + 0.24 * ny) + 0.55 * max(d, 0.0) + 0.06 * max(-d, 0.0)
                        hx, hy, hz = vx + sol[0], vy + sol[1], vz + sol[2]
                        n = math.sqrt(hx * hx + hy * hy + hz * hz) + 1e-9
                        s = max(0.0, (nx * hx + ny * hy + nz * hz) / n)
                        f = 1 - max(0.0, nx * vx + ny * vy + nz * vz)
                        f = f * f * f * f
                        ref = 2 * (nx * vx + ny * vy + nz * vz) * ny - vy
                        cr, cg, cb = (0.62, 0.72, 0.84) if ref > 0 else (0.36, 0.36, 0.32)
                        if p == 0:
                            gl = a
                            sp_ = (s ** (6 + 60 * gl)) * gl * gl * 0.9 * (1 if d > 0 else 0)
                            en = gl * gl * (0.10 + 0.75 * f)
                            r, g, b = r * lum * (1 - en) + cr * en + sp_, g * lum * (1 - en) + cg * en + sp_ * 0.96, b * lum * (1 - en) + cb * en + sp_ * 0.88
                            a = 1.0
                        else:
                            sp_ = (s ** 90.0) * 0.9 * (1 if a > 0.3 else 0)
                            en = min(1.0, 0.18 + 0.7 * f) if a > 0.3 else 0.0
                            r, g, b = r * lum * (1 - en) + cr * en, g * lum * (1 - en) + cg * en, b * lum * (1 - en) + cb * en
                            a = min(1.0, a + f * 0.35 * a + sp_)
                            r, g, b = r + sp_, g + sp_, b + sp_
                    if p == 1:
                        a *= alpha
                        img[y, x, 0] = img[y, x, 0] * (1 - a) + min(r, 1.0) * a
                        img[y, x, 1] = img[y, x, 1] * (1 - a) + min(g, 1.0) * a
                        img[y, x, 2] = img[y, x, 2] * (1 - a) + min(b, 1.0) * a
                    else:
                        img[y, x, 0], img[y, x, 1], img[y, x, 2] = min(r, 1.0), min(g, 1.0), min(b, 1.0)
                        zb[y, x] = z


def camera(az, el, dist, cible):
    a, e = math.radians(az), math.radians(el)
    return np.asarray(cible, float) + dist * np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])


def attitude(lacet, tangage, roulis, pivot=(0, 1.7, -0.8)):
    ry = lambda d: np.array([[math.cos(d), 0, math.sin(d)], [0, 1, 0], [-math.sin(d), 0, math.cos(d)]])
    rx = lambda d: np.array([[1, 0, 0], [0, math.cos(d), -math.sin(d)], [0, math.sin(d), math.cos(d)]])
    rz = lambda d: np.array([[math.cos(d), -math.sin(d), 0], [math.sin(d), math.cos(d), 0], [0, 0, 1]])
    R = ry(math.radians(-lacet)) @ rx(math.radians(-tangage)) @ rz(math.radians(-roulis))
    p = np.asarray(pivot, float)
    return R, p - R @ p


_HERBE = None


def herbe():
    global _HERBE
    if _HERBE is None:
        g = np.random.default_rng(4)
        t = np.array([0.36, 0.43, 0.22]) * (1 + 0.13 * g.normal(size=(512, 512, 1)))
        t[g.random((512, 512)) < 0.05] = [0.42, 0.36, 0.25]
        _HERBE = np.concatenate([np.clip(t, 0, 1), np.ones((512, 512, 1)) * 0.03], -1)
    return _HERBE


class Scene:
    def __init__(self, L=1600, H=900, sur=2, focale=45, cam=(35, 15, 20), cible=(0, 2, 1), ciel=((0.42, 0.57, 0.77), (0.80, 0.85, 0.88)), amb=1.0, soleil=SOLEIL, position=None):
        self.L, self.H, self.sur = L, H, sur
        self.W2, self.H2 = L * sur, H * sur
        self.cible = np.asarray(cible, float)
        self.cam = np.asarray(position, float) if position is not None else camera(*cam, self.cible)
        self.f = 0.5 * self.H2 / math.tan(math.radians(focale) / 2)
        av = self.cible - self.cam
        self.av = av / np.linalg.norm(av)
        dr = np.cross(self.av, [0, 1, 0])
        self.dr = dr / np.linalg.norm(dr)
        self.ht = np.cross(self.dr, self.av)
        y = (np.arange(self.H2) - self.H2 / 2) / self.f
        dy = self.av[1] - y * self.ht[1]
        t = np.clip(dy * 2.2 + 0.08, 0, 1)[:, None, None]
        self.img = np.broadcast_to(np.array(ciel[1]) * (1 - t) + np.array(ciel[0]) * t, (self.H2, self.W2, 3)).copy()
        self.zb = np.full((self.H2, self.W2), 1e9)
        self.amb, self.soleil = amb, np.asarray(soleil, float)

    def projeter(self, P):
        d = P - self.cam
        z = d @ self.av
        zz = np.where(z < 1e-3, 1e-3, z)
        return np.stack([self.W2 / 2 + self.f * (d @ self.dr) / zz, self.H2 / 2 - self.f * (d @ self.ht) / zz, z], -1)

    def dessiner(self, P, UV, N, passe, tex, R=None, t=None, vanille=False, alpha=1.0):
        if R is not None:
            P, N = P @ R.T + t, N @ R.T
        tex = np.asarray(tex, np.float64)
        if tex.max() > 1.5:
            tex = tex / 255
        for p in (0, 1, 2):
            m = passe == p
            if not m.any():
                continue
            Pm, Um, Nm = P[m], UV[m], N[m]
            if p == 1:
                o = np.argsort(-np.linalg.norm(Pm.mean(1) - self.cam, axis=1))
                Pm, Um, Nm = Pm[o], Um[o], Nm[o]
            _raster(self.projeter(Pm), Um, Nm, Pm, passe[m], tex, self.img, self.zb, self.cam, self.soleil, self.amb, vanille, L0, L1, alpha)

    def sol(self, y=0.0, ombre=None, cote=90, pas=2.0):
        """Herbe à la hauteur y ; ``ombre`` : (P quads) silhouette projetée, floue."""
        k = int(cote / pas)
        i, j = np.meshgrid(np.arange(-k, k) * pas, np.arange(-k, k) * pas, indexing="ij")
        o = np.stack([i.ravel() + self.cible[0], np.full(i.size, y), j.ravel() + self.cible[2]], -1)
        c = np.array([[0, 0, 0], [0, 0, pas], [pas, 0, pas], [pas, 0, 0]])
        P = o[:, None] + c
        UV = np.broadcast_to(np.array([[0, 0], [0, 1], [1, 1], [1, 0]]) * 0.998 + 0.001, (len(P), 4, 2)) * (pas / 8) + ((np.floor(o[:, None, [0, 2]] / pas) % (8 / pas)) * pas / 8)
        N = np.broadcast_to([0, 1.0, 0], P.shape)
        _raster(self.projeter(P), UV.copy(), N.copy(), P, np.zeros(len(P), np.int64), herbe(), self.img, self.zb, self.cam, self.soleil, self.amb, False, L0, L1, 1.0)
        if ombre is not None:
            self.ombre(y, ombre)

    def ombre(self, y, quads, demi=11, res=256, force=0.5, flou=2.5):
        from PIL import ImageDraw, ImageFilter
        c = quads.reshape(-1, 3).mean(0)
        im = Image.new("L", (res, res))
        d = ImageDraw.Draw(im)
        for q in quads:
            d.polygon([((p[0] - c[0]) / demi * res / 2 + res / 2, (p[2] - c[2]) / demi * res / 2 + res / 2) for p in q], fill=255)
        a = np.array(im.filter(ImageFilter.GaussianBlur(flou)), float) / 255 * force
        ys, xs = np.mgrid[0:self.H2, 0:self.W2]
        dirs = self.av + ((xs - self.W2 / 2 + 0.5) / self.f)[..., None] * self.dr - ((ys - self.H2 / 2 + 0.5) / self.f)[..., None] * self.ht
        t = (y - self.cam[1]) / np.where(np.abs(dirs[..., 1]) < 1e-9, -1e-9, dirs[..., 1])
        P = self.cam + dirs * t[..., None]
        u, v = (P[..., 0] - c[0]) / demi * res / 2 + res / 2, (P[..., 2] - c[2]) / demi * res / 2 + res / 2
        ok = (t > 0) & (np.abs(self.zb - t) < 0.05 + t * 0.01) & (u >= 0) & (v >= 0) & (u < res - 1) & (v < res - 1)
        self.img[ok] *= (1 - a[v[ok].astype(int), u[ok].astype(int)])[:, None]

    def image(self):
        im = Image.fromarray((np.clip(self.img, 0, 1) * 255 + 0.5).astype(np.uint8))
        return im.resize((self.L, self.H), Image.LANCZOS) if self.sur > 1 else im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("geo")
    ap.add_argument("png")
    ap.add_argument("sortie")
    ap.add_argument("--cam", type=float, nargs=3, default=[35, 15, 20])
    ap.add_argument("--cible", type=float, nargs=3, default=[0, 2, 1])
    ap.add_argument("--focale", type=float, default=45)
    ap.add_argument("--taille", type=int, nargs=2, default=[1600, 900])
    for a in ("lacet", "tangage", "roulis"):
        ap.add_argument("--" + a, type=float, default=0)
    ap.add_argument("--flou", action="store_true")
    ap.add_argument("--rotor", type=float, default=20)
    ap.add_argument("--sol", type=float)
    ap.add_argument("--cache", default="")
    ap.add_argument("--vanille", action="store_true")
    ap.add_argument("--echelle", type=float, default=1)
    ap.add_argument("--sur", type=int, default=2)
    a = ap.parse_args()
    m = lire(a.geo)
    cache = set(a.cache.split(",")) | ({"rotor/pales", "tail_rotor/pales"} if a.flou else {"rotor_blur", "tail_blur"})
    P, UV, N, ps = monter(m, {"rotor": [("y", math.radians(a.rotor))], "tail_rotor": [("x", math.radians(a.rotor * 3))]}, cache, a.echelle)
    R, t = attitude(a.lacet, a.tangage, a.roulis)
    s = Scene(*a.taille, a.sur, a.focale, a.cam, a.cible)
    if a.sol is not None:
        s.sol(-a.sol, (P @ R.T + t)[ps == 0])
    s.dessiner(P, UV, N, ps, np.array(Image.open(a.png).convert("RGBA")), R, t, a.vanille)
    s.image().save(a.sortie)


if __name__ == "__main__":
    main()
