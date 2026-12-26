#!/usr/bin/env python3
"""Peint les images écrites par EssaiEffets.java avec le vrai programme du mod (shaders/core/nuee, lancé par gl.py), sur l'herbe, avec l'épave ou
l'hélicoptère en option.

    python effets_apercu.py <sommets> <nuee.png> <dossier de sortie> <caméra x y z> <cible x y z> [--epave geo png tick] [--taille L H] [--foyer x y z force]
"""
import argparse
import struct
from pathlib import Path

import numpy as np
from numba import njit, prange
from PIL import Image

import gl
import rendu


@njit(cache=True)
def rampe(t):
    """Couleur d'une braise : brun rouge, orange, jaune, blanc chaud."""
    t = max(t, 0.0)
    a = min(max((t - 0.10) / 0.45, 0.0), 1.0)
    b = min(max((t - 0.30) / 0.60, 0.0), 1.0)
    c = min(max((t - 0.68) / 0.50, 0.0), 1.0)
    a, b, c = a * a * (3 - 2 * a), b * b * (3 - 2 * b), c * c * (3 - 2 * c)
    return 0.86 * a + 0.36 * b, 0.20 * a + 0.50 * b + 0.30 * c, 0.03 * a + 0.09 * b + 0.60 * c


@njit(cache=True, parallel=True)
def peindre(sp, V, tex, img, zb, sol, foyer, amb):
    H, W = zb.shape
    T = tex.shape[0]
    n = sp.shape[0] // 4
    for y in prange(H):
        for q in range(n):
            k = q * 4
            if sp[k, 2] < 0.05 or sp[k + 1, 2] < 0.05 or sp[k + 2, 2] < 0.05 or sp[k + 3, 2] < 0.05:
                continue
            y0 = min(sp[k, 1], sp[k + 1, 1], sp[k + 2, 1], sp[k + 3, 1])
            y1 = max(sp[k, 1], sp[k + 1, 1], sp[k + 2, 1], sp[k + 3, 1])
            if y + 0.5 < y0 or y + 0.5 > y1:
                continue
            for tr in range(2):
                a, b, c = (k, k + 1, k + 2) if tr == 0 else (k, k + 2, k + 3)
                ax, ay, bx, by, cx, cy = sp[a, 0], sp[a, 1], sp[b, 0], sp[b, 1], sp[c, 0], sp[c, 1]
                aire = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
                if abs(aire) < 1e-6:
                    continue
                x0, x1 = max(0, int(min(ax, bx, cx))), min(W - 1, int(max(ax, bx, cx)) + 1)
                # pente de l'image à l'écran (dérivées, comme dFdx et dFdy)
                ua, ub, uc, va, vb, vc = V[a, 7], V[b, 7], V[c, 7], V[a, 8], V[b, 8], V[c, 8]
                dux = (ua * (by - cy) + ub * (cy - ay) + uc * (ay - by)) / aire * 1.0
                dvx = (va * (by - cy) + vb * (cy - ay) + vc * (ay - by)) / aire
                duy = (ua * (cx - bx) + ub * (ax - cx) + uc * (bx - ax)) / aire
                dvy = (va * (cx - bx) + vb * (ax - cx) + vc * (bx - ax)) / aire
                gx, gy = np.sqrt(dux * dux + dvx * dvx) + 1e-12, np.sqrt(duy * duy + dvy * dvy) + 1e-12
                # soleil dans le repère de l'image (y de l'écran vers le bas)
                su, sv = dux / gx * sol[0] - duy / gy * sol[1], dvx / gx * sol[0] - dvy / gy * sol[1]
                for x in range(x0, x1 + 1):
                    px, py = x + 0.5, y + 0.5
                    w0 = ((bx - px) * (cy - py) - (by - py) * (cx - px)) / aire
                    w1 = ((cx - px) * (ay - py) - (cy - py) * (ax - px)) / aire
                    w2 = 1 - w0 - w1
                    if w0 < 0 or w1 < 0 or w2 < 0:
                        continue
                    z = 1 / (w0 / sp[a, 2] + w1 / sp[b, 2] + w2 / sp[c, 2])
                    if z > zb[y, x]:
                        continue
                    w0, w1, w2 = w0 / sp[a, 2] * z, w1 / sp[b, 2] * z, w2 / sp[c, 2] * z
                    u, v = (w0 * ua + w1 * ub + w2 * uc) * T - 0.5, (w0 * va + w1 * vb + w2 * vc) * T - 0.5
                    i, j = min(max(int(u), 0), T - 2), min(max(int(v), 0), T - 2)
                    fu, fv = u - i, v - j
                    t0 = (tex[j, i, 0] * (1 - fu) + tex[j, i + 1, 0] * fu) * (1 - fv) + (tex[j + 1, i, 0] * (1 - fu) + tex[j + 1, i + 1, 0] * fu) * fv
                    t1 = (tex[j, i, 1] * (1 - fu) + tex[j, i + 1, 1] * fu) * (1 - fv) + (tex[j + 1, i, 1] * (1 - fu) + tex[j + 1, i + 1, 1] * fu) * fv
                    t2 = (tex[j, i, 2] * (1 - fu) + tex[j, i + 1, 2] * fu) * (1 - fv) + (tex[j + 1, i, 2] * (1 - fu) + tex[j + 1, i + 1, 2] * fu) * fv
                    t3 = (tex[j, i, 3] * (1 - fu) + tex[j, i + 1, 3] * fu) * (1 - fv) + (tex[j + 1, i, 3] * (1 - fu) + tex[j + 1, i + 1, 3] * fu) * fv
                    r, g, bl, ch, us, pe = V[a, 3], V[a, 4], V[a, 5], V[a, 9], V[a, 10], V[a, 11]
                    al = V[a, 6] * w0 + V[b, 6] * w1 + V[c, 6] * w2
                    if pe > 0.5:
                        e = t3 * al
                        img[y, x, 0] += r * e
                        img[y, x, 1] += g * e
                        img[y, x, 2] += bl * e
                        continue
                    moy = (t0 + t1 + t2) / 3
                    A = t3 * al
                    if us > 0:                       # s'effiloche : les creux partent d'abord
                        e_ = min(max((t3 * (0.30 + 1.15 * moy) - us) / 0.34 + 0.5 * (1 - us), 0.0), 1.0)
                        A *= e_
                    if A < 0.004:
                        continue
                    if pe < -0.5:
                        l = t0 * (amb * 0.75 + 0.45 * sol[3])
                        cr, cg, cb = r * l, g * l, bl * l
                    else:
                        h_, ga, dr = max(-sv, 0.0), max(-su, 0.0), max(su, 0.0)
                        s = (t0 * h_ + t1 * ga + t2 * dr) + max(sol[2], 0.0) * 0.45 * (t0 + t1 + t2) / 1.5
                        l = amb * (0.30 + 0.48 * t0) + 0.95 * sol[3] * s
                        cr, cg, cb = r * l * 1.0, g * l * 0.99, bl * l * 0.97
                        # lueur du foyer, d'en bas et de côté
                        dx, dy, dz = V[a, 0] * w0 + V[b, 0] * w1 + V[c, 0] * w2 - foyer[0], V[a, 1] * w0 + V[b, 1] * w1 + V[c, 1] * w2 - foyer[1], V[a, 2] * w0 + V[b, 2] * w1 + V[c, 2] * w2 - foyer[2]
                        k_ = foyer[3] / (1 + (dx * dx + dy * dy + dz * dz) / (foyer[4] * foyer[4])) * (1.05 - 0.75 * t0)
                        cl = 0.34 * r + 0.50 * g + 0.16 * bl
                        kc = min(max((cl - 0.12) / 0.22, 0.0), 1.0)
                        kc = kc * kc * (3 - 2 * kc)
                        cr, cg, cb = cr + (r + 0.06 * (1 - cl)) * k_ * (1.75 - 1.13 * kc), cg + (g + 0.05 * (1 - cl)) * k_ * (0.78 - 0.35 * kc), cb + (bl + 0.04 * (1 - cl)) * k_ * (0.24 - 0.02 * kc)
                        if ch > 0.02:
                            te = ch * (0.80 + 0.42 * t3) - moy * (0.38 + 0.85 * (1.2 - min(ch, 1.2)))
                            er, eg, eb = rampe(te)
                            m = 1 - 0.85 * min(er, 1.0)
                            cr, cg, cb = cr * m + er, cg * m + eg, cb * m + eb
                    img[y, x, 0] = img[y, x, 0] * (1 - A) + cr * A
                    img[y, x, 1] = img[y, x, 1] * (1 - A) + cg * A
                    img[y, x, 2] = img[y, x, 2] * (1 - A) + cb * A


def lire(chemin, plaques=None):
    """[(tick, sommets)] ; ``plaques`` : dictionnaire où ranger les fonds pleins des écrans de fumée de chaque tick."""
    b = Path(chemin).read_bytes()
    o, r = 0, []
    while o < len(b):
        t, n = struct.unpack_from(">ii", b, o)
        o += 8
        r.append((t, np.frombuffer(b, ">f4", n * 14, o).reshape(n, 14).astype(np.float64)))
        o += n * 56
        n, = struct.unpack_from(">i", b, o)
        if plaques is not None:
            plaques[t] = np.frombuffer(b, ">f4", n * 14, o + 4).reshape(n, 14).astype(np.float64)
        o += 4 + n * 56
    return r


def sommets(V):
    """Sommets tels que BufferBuilder les écrit dans le jeu (NueeRendu.SORTIE, format NEW_ENTITY)."""
    s = np.zeros(len(V), gl.SOMMET)
    s["p"], s["uv"] = V[:, :3], V[:, 7:9]
    s["c"] = (np.clip(V[:, 3:7], 0, 1) * 255).astype(np.uint8)
    n = np.clip(np.stack([V[:, 9] / 1.27, V[:, 10], V[:, 11]], -1), -1, 1) * 127
    s["n"] = n.astype(np.int8)
    s["uv1"] = (V[:, 12:14] * 32767).astype(np.int16)
    s["uv2"] = [0, 15 << 4]
    return s


def par_la_carte(s, V, tex, soleil, foyer, brume, plaque=None, demi=False):
    """Le vrai programme du mod (gl.py), sur l'image et la profondeur déjà là."""
    if not hasattr(par_la_carte, "c") or (par_la_carte.c.L, par_la_carte.c.H) != (s.W2, s.H2):
        c = par_la_carte.c = gl.Contexte(s.W2, s.H2)
        c.p = c.programme("nuee")
        c.texture(0, (tex * 255 + 0.5).astype(np.uint8))
        c.texture(1, np.full((16, 16, 4), 255, np.uint8), 0)
    c = par_la_carte.c
    vue = np.eye(4)
    vue[0, :3], vue[1, :3], vue[2, :3] = s.dr, s.ht, -s.av
    pres, loin = 0.05, 384.0
    pr = np.zeros((4, 4))
    pr[0, 0], pr[1, 1], pr[2, 2], pr[2, 3], pr[3, 2] = 2 * s.f / s.W2, 2 * s.f / s.H2, -(loin + pres) / (loin - pres), -2 * loin * pres / (loin - pres), -1
    z = np.clip(s.zb, pres, loin)
    c.fond(s.img, ((loin + pres) / (loin - pres) - 2 * loin * pres / (loin - pres) / z) * 0.5 + 0.5)
    fo = vue[:3, :3] @ foyer[:3]
    for nom, v in (("ModelViewMat", vue.T), ("ProjMat", pr.T), ("Soleil", soleil), ("Foyer", [*fo, foyer[4]]), ("Braise", [foyer[3]]), ("FogStart", [brume[0]]), ("FogEnd", [brume[1]]), ("FogColor", [0.78, 0.85, 0.92, 1])):
        c.uniforme(c.p, nom, v)
    if demi:
        c.demi(sommets(plaque) if plaque is not None and len(plaque) else [], sommets(V))
        return c.lire() / 255.0
    if plaque is not None and len(plaque):
        c.dessiner(sommets(plaque), True)
    c.dessiner(sommets(V))
    return c.lire() / 255.0


def main():
    ap = argparse.ArgumentParser()
    for a in ("sommets", "image", "sortie"):
        ap.add_argument(a)
    ap.add_argument("cam", type=float, nargs=3)
    ap.add_argument("cible", type=float, nargs=3)
    ap.add_argument("--epave", nargs=3)
    ap.add_argument("--helico", nargs=3)
    ap.add_argument("--taille", type=int, nargs=2, default=[960, 540])
    ap.add_argument("--foyer", type=float, nargs=5, default=[0, 1.5, 0, 0, 4])
    ap.add_argument("--focale", type=float, default=60)
    ap.add_argument("--brume", type=float, nargs=2, default=[300, 400])
    ap.add_argument("--calcul", action="store_true", help="l'ancien aperçu, qui refait le calcul au lieu de lancer le vrai programme")
    a = ap.parse_args()
    tex = np.asarray(Image.open(a.image), np.float64) / 255
    Path(a.sortie).mkdir(parents=True, exist_ok=True)
    modeles = {}
    for nom in ("epave", "helico"):
        q = getattr(a, nom)
        if q:
            P, UV, N, ps = rendu.monter(rendu.lire(q[0]), {}, {"rotor_blur", "tail_blur"})
            modeles[nom] = (P, UV, N, ps, np.array(Image.open(q[1]).convert("RGBA")), int(q[2]))
    plaques = {}
    for t, V in lire(a.sommets, plaques):
        s = rendu.Scene(*a.taille, 1, a.focale, position=a.cam, cible=a.cible)
        o = None
        for nom, (P, UV, N, ps, im, quand) in modeles.items():
            if (nom == "epave") == (t >= quand):
                M, tr = np.eye(3), np.zeros(3)
                if nom == "helico":                 # la glissade : nez bas, il finit sa course au point de crash
                    w = min(1, t / 9)
                    f = 2 * w - w * w
                    M, tr = rendu.attitude(0, 16 * (1 - f) + 3 * f, -12 * (1 - f) + 7 * f)
                    tr = tr + [0, 0, 4 * (1 - f)]
                s.sol(0, (P @ M.T + tr)[ps == 0])
                s.dessiner(P, UV, N, ps, im, M, tr)
                o = 1
        if o is None:
            s.sol(0)
        P = V[:, :3] + s.cam
        sp = s.projeter(P)
        sv = np.array([s.soleil @ s.dr, s.soleil @ s.ht, -(s.soleil @ s.av), 1.0])
        f = np.array(a.foyer)
        fo = np.concatenate([f[:3] - s.cam, f[3:]])
        if a.calcul:
            img = s.img.copy()
            peindre(sp, V, tex, img, s.zb, sv, fo, 1.0)
        else:
            img = par_la_carte(s, V, tex, sv, fo, a.brume, plaques[t])
        s.img = np.clip(img, 0, 1)
        s.image().save(Path(a.sortie) / f"t{t:03d}.png")


if __name__ == "__main__":
    main()
