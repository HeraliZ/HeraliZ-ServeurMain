"""Lumière cuite du cargo : chaque sommet reçoit son ombre (creux, dessous), la part de ciel qu'il voit et la lumière des lampes du bord. En jeu : ciel et lampes passent par la carte de
lumière de Minecraft (le jour, la nuit et l'orage suivent), l'ombre reste dans la couleur du sommet."""
import math

import numba as nb
import numpy as np

from forme import DECALQUE, LUMIERE, VERRE, arbre, touche


def directions(n, graine=1):
    """n directions bien réparties sur la demi-sphère (poids cosinus), axe z."""
    k = np.arange(n) + .5
    r, f = np.sqrt(k / n), k * math.pi * (3 - math.sqrt(5)) + graine
    return np.stack([r * np.cos(f), r * np.sin(f), np.sqrt(1 - r * r)], 1).astype(np.float32)


@nb.njit(parallel=True, cache=True, fastmath=True)
def _ombre(P, N, D, E, nlo, nhi, deb, fin, droite, ordre, court, lampes, ciel_max):
    n = len(P)
    pres, ciel, bloc, ton = np.zeros(n, np.float32), np.zeros(n, np.float32), np.zeros(n, np.float32), np.zeros((n, 3), np.float32)
    for i in nb.prange(n):
        nx, ny, nz = N[i]
        # repère local
        if abs(ny) < .9:
            tx, ty, tz = nz, 0.0, -nx
        else:
            tx, ty, tz = 0.0, -nz, ny
        q = 1 / math.sqrt(tx * tx + ty * ty + tz * tz)
        tx, ty, tz = tx * q, ty * q, tz * q
        bx, by, bz = ny * tz - nz * ty, nz * tx - nx * tz, nx * ty - ny * tx
        ox, oy, oz = P[i, 0] + nx * .012, P[i, 1] + ny * .012, P[i, 2] + nz * .012
        a = c = w = 0.0
        t = (i * .618034) % 1.0 * 6.2832
        ct, st = math.cos(t), math.sin(t)
        for k in range(len(D)):
            ux, uy, uz = D[k, 0] * ct - D[k, 1] * st, D[k, 0] * st + D[k, 1] * ct, D[k, 2]
            dx, dy, dz = tx * ux + bx * uy + nx * uz, ty * ux + by * uy + ny * uz, tz * ux + bz * uy + nz * uz
            if not touche(E, nlo, nhi, deb, fin, droite, ordre, ox, oy, oz, dx, dy, dz, court):
                a += 1
                if dy > -.05:
                    if not touche(E, nlo, nhi, deb, fin, droite, ordre, ox, oy, oz, dx, max(dy, .02), dz, ciel_max):
                        c += 1
                else:                       # vers l'eau : le ciel s'y reflète un peu
                    if not touche(E, nlo, nhi, deb, fin, droite, ordre, ox, oy, oz, dx, dy, dz, ciel_max):
                        c += .55
        pres[i], ciel[i] = a / len(D), c / len(D)
        b = r0 = r1 = r2 = 0.0
        for k in range(len(lampes)):
            dx, dy, dz = lampes[k, 0] - ox, lampes[k, 1] - oy, lampes[k, 2] - oz
            d = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-6
            R = lampes[k, 3]
            if d > R * 1.9:
                continue
            cosi = (dx * nx + dy * ny + dz * nz) / d
            f = max(0.0, 1 - d / (R * 1.9))
            f = f ** 1.6 * (.42 + .58 * max(0.0, cosi)) if cosi > -.6 else 0.0
            if f < .01:
                continue
            if touche(E, nlo, nhi, deb, fin, droite, ordre, ox, oy, oz, dx / d, dy / d, dz / d, d - .35):
                f *= .34                   # lumière qui tourne autour des obstacles
            b += f
            r0 += f * lampes[k, 4]
            r1 += f * lampes[k, 5]
            r2 += f * lampes[k, 6]
        bloc[i] = b
        ton[i, 0], ton[i, 1], ton[i, 2] = r0, r1, r2
    return pres, ciel, bloc, ton


def cuire(T, lampes, rayons=48):
    """Ajoute à T : O (ombre des creux 0..1), S (ciel 0..1), L (lampes 0..1), par sommet."""
    P, N, G = T["P"], T["N"], T["G"]
    bouche = (G == 0) & (T["M"] != T["troue"])
    A = arbre(P[bouche])
    # chaque sommet est un peu ramené vers le milieu de sa face : jamais dans la matière d'à côté ; s'il y est encore (coin moulé, bord de pont), plus loin
    c = P.mean(1, keepdims=True)
    d = c - P
    l = np.linalg.norm(d, axis=2, keepdims=True)
    n = len(P)
    lam = np.array(lampes, np.float32)
    coque = np.isin(T["M"], T["coques"])[:, None, None]
    faits = None
    for k in (.10, .30, .60):
        Q = P + d * np.minimum(k * 1.1, k / np.maximum(l, 1e-6)) + N * np.where(coque, .07, 0)
        V, NV = Q.reshape(-1, 3).astype(np.float32), N.reshape(-1, 3).astype(np.float32)
        if faits is None:
            cle = np.round(np.concatenate([V * 50, NV * 8], 1)).astype(np.int32)
            _, i, inv = np.unique(cle, axis=0, return_index=True, return_inverse=True)
            r = _ombre(V[i], NV[i], directions(rayons), *A, 2.2, lam, 90.0)
            faits = [x[inv.ravel()] for x in r]
        else:
            i = np.where(faits[0] < .06)[0]
            r = _ombre(V[i], NV[i], directions(rayons), *A, 2.2, lam, 90.0)
            for x, y in zip(faits, r):
                x[i] = np.maximum(x[i], y)
    T["O"], T["S"], T["L"] = [x.reshape(n, 4) for x in faits[:3]]
    # couleur des lampes (blanche, chaude) : teinte du sommet, d'autant plus que la lampe compte face au ciel
    ton = (faits[3] / np.maximum(faits[2], 1e-4)[:, None]).reshape(n, 4, 3)
    part = np.clip(T["L"] * 2.2, 0, 1) * (1 - np.clip(T["S"] / .35, 0, 1))
    T["K"] = 1 + (ton - 1) * part[..., None]
    dedans = T["Z"] != T["zone_dehors"]                                # sous les ponts, jamais de coin noir : la lumière rebondit
    T["L"][dedans] = .30 + .78 * T["L"][dedans]
    k = G == LUMIERE
    T["L"][k], T["O"][k], T["K"][k] = 2, 1, 1
    for i, v in T["lueurs"]:                                         # fenêtres éclairées de dedans
        T["L"][i] = v
    return T
