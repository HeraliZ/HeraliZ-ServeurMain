"""Aperçu du cargo comme en jeu : mêmes faces, mêmes images, même lumière que le shader (ombre par face des blocs de Minecraft, ciel et lampes par sommet), mer et brume simples.
  from apercu import Scene ; Scene(T, dossier_atlas).photo(oeil, vers, champ=70, taille=(1600, 900), nuit=0, brume=…)"""
import math

import numba as nb
import numpy as np
from PIL import Image

from forme import DECALQUE, LUMIERE, OPAQUE, VERRE


def lumiere(ciel, bloc, jour):
    """Carte de lumière de Minecraft (approchée) : ciel et bloc en 0..1 -> couleur."""
    def c(v):
        return v / (4 - 3 * v)
    s = c(np.clip(ciel, 0, 1))[..., None] * (.05 + .95 * jour) * np.array((.80 + .20 * jour, .86 + .14 * jour, 1.0))
    b = np.clip(c(np.clip(bloc, 0, 1)) * 1.45, 0, 1.2)[..., None]
    b = b * np.concatenate([np.ones_like(b), .55 + .45 * b, .30 + .62 * b * b], -1)
    v = s + b
    v = np.clip(v, 0, 1)
    v = v * .96 + .03
    g = 1 - (1 - v) ** 4                                              # gamma « Clair » à 50 %
    return np.clip(v * .5 + g * .5, 0, 1)


@nb.njit(cache=True, fastmath=True)
def _tracer(X, Y, Zi, UV, L, I, G, tex, off, tw, th, niv, img, prof, melange, brume, coul):
    """Triangles à l'écran : tampon de profondeur, image lue avec ses réductions, brume."""
    H, W = prof.shape
    for t in range(len(X)):
        x0, x1, x2, y0, y1, y2 = X[t, 0], X[t, 1], X[t, 2], Y[t, 0], Y[t, 1], Y[t, 2]
        ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if ar >= -1e-9:                      # dos : rien
            continue
        xa, xb = max(0, int(min(x0, x1, x2))), min(W - 1, int(max(x0, x1, x2)) + 1)
        ya, yb = max(0, int(min(y0, y1, y2))), min(H - 1, int(max(y0, y1, y2)) + 1)
        if xa > xb or ya > yb:
            continue
        im = I[t]
        # réduction de l'image : points de l'image par point de l'écran (moyenne du triangle)
        au = abs((UV[t, 1, 0] - UV[t, 0, 0]) * (UV[t, 2, 1] - UV[t, 0, 1]) - (UV[t, 2, 0] - UV[t, 0, 0]) * (UV[t, 1, 1] - UV[t, 0, 1])) * tw[im, 0] * th[im, 0]
        lod = .5 * math.log2(max(1e-6, au / -ar)) - .3
        k = min(niv - 1, max(0, int(lod + .5)))
        w_, h_, o_ = tw[im, k], th[im, k], off[im, k]
        inv = 1 / ar
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                px, py = x + .5, y + .5
                b1 = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) * inv
                b2 = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) * inv
                b0 = 1 - b1 - b2
                if b0 < 0 or b1 < 0 or b2 < 0:
                    continue
                zi = b0 * Zi[t, 0] + b1 * Zi[t, 1] + b2 * Zi[t, 2]
                if zi <= prof[y, x] * (1 + (0 if G[t] == 0 else -1e-6)):
                    continue
                q0, q1, q2 = b0 * Zi[t, 0] / zi, b1 * Zi[t, 1] / zi, b2 * Zi[t, 2] / zi
                u = (q0 * UV[t, 0, 0] + q1 * UV[t, 1, 0] + q2 * UV[t, 2, 0]) * w_ - .5
                v = (q0 * UV[t, 0, 1] + q1 * UV[t, 1, 1] + q2 * UV[t, 2, 1]) * h_ - .5
                iu, iv = int(math.floor(u)), int(math.floor(v))
                fu, fv = u - iu, v - iv
                r = g = b = a = 0.0
                for dv in range(2):
                    for du in range(2):
                        p = o_ + min(h_ - 1, max(0, iv + dv)) * w_ + min(w_ - 1, max(0, iu + du))
                        f = (fu if du else 1 - fu) * (fv if dv else 1 - fv)
                        r += f * tex[p, 0]
                        g += f * tex[p, 1]
                        b += f * tex[p, 2]
                        a += f * tex[p, 3]
                if not melange:
                    if a < .5:
                        continue
                    a = 1.0
                elif a < .02:
                    continue
                r *= q0 * L[t, 0, 0] + q1 * L[t, 1, 0] + q2 * L[t, 2, 0]
                g *= q0 * L[t, 0, 1] + q1 * L[t, 1, 1] + q2 * L[t, 2, 1]
                b *= q0 * L[t, 0, 2] + q1 * L[t, 1, 2] + q2 * L[t, 2, 2]
                d = 1 / zi
                f = min(1.0, max(0.0, (d - brume[0]) / (brume[1] - brume[0]))) * brume[2]
                r, g, b = r + (coul[0] - r) * f, g + (coul[1] - g) * f, b + (coul[2] - b) * f
                img[y, x, 0] += (r - img[y, x, 0]) * a
                img[y, x, 1] += (g - img[y, x, 1]) * a
                img[y, x, 2] += (b - img[y, x, 2]) * a
                if not melange:
                    prof[y, x] = zi


class Scene:
    def __init__(self, T, atlas):
        self.T = T
        bouts, off, tw, th = [], [], [], []
        o = 0
        for n in ("dehors", "dedans"):
            im = Image.open(atlas / (n + ".png")).convert("RGBA")
            a, b, c = [], [], []
            for k in range(5):
                q = np.asarray(im, np.float32) / 255
                bouts.append(q.reshape(-1, 4))
                a.append(o)
                b.append(im.size[0])
                c.append(im.size[1])
                o += len(bouts[-1])
                im = im.resize((im.size[0] // 2, im.size[1] // 2), Image.BOX)
            off.append(a)
            tw.append(b)
            th.append(c)
        self.tex, self.off, self.tw, self.th = np.concatenate(bouts), np.array(off, np.int64), np.array(tw, np.int64), np.array(th, np.int64)

    def eclairer(self, jour):
        T = self.T
        n = T["N"]
        ombre = np.abs(n[..., 0]) ** 2 * .6 + np.abs(n[..., 2]) ** 2 * .8 + n[..., 1] ** 2 * np.where(n[..., 1] > 0, 1.0, .5)
        creux = .38 + .62 * np.clip(T["O"], 0, 1) ** .9
        s = np.clip(T["S"] / .40, 0, 1) ** .6
        L = lumiere(s, np.clip(T["L"], 0, 1) ** .8 * .97, jour)
        lum = T["G"] == LUMIERE
        ombre[lum] = 1
        creux[lum] = 1
        return (T["C"][:, None] * T["K"] * (ombre * creux)[..., None] * L).astype(np.float32)

    def photo(self, oeil, vers, champ=70, taille=(1600, 900), jour=1.0, brume=(60, 420, .75), ss=2, mer=-.11, zones=None, eau_dedans=True, cap=0.0, ciel=None):
        T = self.T
        W, H = taille[0] * ss, taille[1] * ss
        o = np.array(oeil, np.float64)
        f = np.array(vers, np.float64) - o
        f /= np.linalg.norm(f)
        d = np.cross(f, (0, 1, 0))
        d /= np.linalg.norm(d)
        h = np.cross(d, f)
        k = H / 2 / math.tan(math.radians(champ) / 2)
        haut, bas = (np.array((.36, .55, .80)), np.array((.70, .80, .88))) if ciel is None else ciel
        haut, bas = haut * (.04 + .96 * jour), bas * (.06 + .94 * jour)
        # ciel et mer, point par point
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = f[None, None] + ((xx + .5 - W / 2) / k)[..., None] * d + (-(yy + .5 - H / 2) / k)[..., None] * h
        r /= np.linalg.norm(r, axis=2, keepdims=True)
        img = (bas + (haut - bas) * np.clip(r[..., 1:2] * 1.7, 0, 1) ** .7).astype(np.float32)
        prof = np.zeros((H, W), np.float32)
        cb = bas.astype(np.float32)
        L = self.eclairer(jour)
        sel = np.ones(len(T["P"]), bool) if zones is None else np.isin(T["Z"], zones)
        for passe in ("opaque", "mer", "melange"):
            if passe == "mer":
                if mer is None:
                    continue
                q = (r[..., 1] < -1e-4) if o[1] > mer else np.zeros((H, W), bool)
                t = np.where(q, (mer - o[1]) / np.minimum(r[..., 1], -1e-4), 0)
                devant = q & (t * (r @ f) < 1 / np.maximum(prof, 1e-9))
                X, Z = o[0] + r[..., 0] * t, o[2] + r[..., 2] * t
                if not eau_dedans:
                    import navire as N
                    dedans = np.zeros_like(devant)
                    j = devant & (np.abs(Z) < 8.7) & (np.abs(X) < 48)
                    if j.any():
                        g = np.array([N.demi(x, -.1) for x in np.linspace(-54, 54, 433)])
                        dedans[j] = np.abs(Z[j]) < np.interp(X[j], np.linspace(-54, 54, 433), g)
                    devant &= ~dedans
                on = np.sin(X * .55 + Z * .22) * .4 + np.sin(X * .21 - Z * .63) * .4 + np.sin(X * 1.7 + Z * 1.1) * .2
                on *= np.clip(1 - t / 160, 0, 1)
                fr = .05 + .95 * (1 - np.clip(-r[..., 1], 0, 1)) ** 5
                eau = np.array((.10, .22, .34)) * (.05 + .95 * jour)
                c = eau * (1 + .22 * on)[..., None] * (1 - fr)[..., None] + (bas * .9 + haut * .1) * fr[..., None]
                br = np.clip((t - brume[0]) / (brume[1] - brume[0]), 0, 1)[..., None] * max(brume[2], .97)
                c = c + (bas - c) * br
                a = np.where(prof > 0, np.clip(.55 + .45 * np.minimum(1, (1 / np.maximum(prof, 1e-9) / np.maximum(1e-3, r @ f) - t) / 7), 0, 1), 1.0)[..., None]
                img = np.where(devant[..., None], img * (1 - a) + c * a, img).astype(np.float32)
                prof = np.where(devant, 1 / np.maximum(1e-3, t * (r @ f)), prof).astype(np.float32)
                continue
            m = sel & ((T["G"] == OPAQUE) | (T["G"] == LUMIERE) if passe == "opaque" else (T["G"] == DECALQUE) | (T["G"] == VERRE))
            P, UV, C, I = T["P"][m].astype(np.float64), T["UV"][m], L[m], T["I"][m]
            if passe == "melange":
                e = np.argsort(-np.linalg.norm(P.mean(1) - o, axis=1), kind="stable")
                P, UV, C, I = P[e], UV[e], C[e], I[e]
            Q = P - o
            x, y, z = Q @ d, Q @ h, Q @ f
            A = np.stack([x, y, z, UV[..., 0], UV[..., 1], C[..., 0], C[..., 1], C[..., 2]], -1)
            # triangles, coupés au plan proche
            tri = np.concatenate([A[:, [0, 1, 2]], A[:, [0, 2, 3]]], 1).reshape(-1, 3, 8) if passe == "melange" else np.concatenate([A[:, [0, 1, 2]], A[:, [0, 2, 3]]], 0)
            it = np.repeat(I, 2) if passe == "melange" else np.concatenate([I, I])
            pr = .06
            dv = tri[..., 2] > pr
            ok = dv.all(1)
            coupe = dv.any(1) & ~ok
            R, RI = [tri[ok]], [it[ok]]
            for t, i in zip(tri[coupe], it[coupe]):
                S = []
                for j in range(3):
                    a, b = t[j], t[(j + 1) % 3]
                    if a[2] > pr:
                        S.append(a)
                    if (a[2] > pr) != (b[2] > pr):
                        S.append(a + (b - a) * ((pr - a[2]) / (b[2] - a[2])))
                for j in range(1, len(S) - 1):
                    R.append(np.array([[S[0], S[j], S[j + 1]]]))
                    RI.append(np.array([i]))
            tri, it = np.concatenate(R), np.concatenate(RI)
            if not len(tri):
                continue
            Zi = 1 / tri[..., 2]
            X, Y = W / 2 + tri[..., 0] * k * Zi, H / 2 - tri[..., 1] * k * Zi
            _tracer(X.astype(np.float64), Y.astype(np.float64), Zi.astype(np.float64), tri[..., 3:5].astype(np.float64), tri[..., 5:8].astype(np.float64), it.astype(np.int64),
                    np.full(len(tri), 0 if passe == "opaque" else 1, np.int64), self.tex, self.off, self.tw, self.th, 5, img, prof, passe == "melange", np.array(brume, np.float64), cb)
        im = Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8))
        return im.resize(taille, Image.LANCZOS) if ss > 1 else im
