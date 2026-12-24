"""Rivières : tracé pris dans l'écoulement, adouci avec des méandres, niveaux d'eau par marches, lit, berges, plaine inondable, lacs."""
import math
import numpy as np
from scipy import ndimage as nd
from collections import defaultdict
f32 = np.float32


def lisse(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def extraire(A, r, mer, h, seuil, pas, sources=()):
    """Liste de rivières [(points (x, z), A, h du fond, (rivière aval, place) ou None)], de la plus grande à la plus petite."""
    n = A.shape[0]
    a = A.ravel(); s = mer.ravel(); hh = h.ravel()
    riv = np.flatnonzero((a > seuil) & ~s)
    dans = np.zeros(a.size, bool); dans[riv] = True
    ajout = []
    for x, z in sources:                                        # ruisseaux voulus : on suit la pente jusqu'à une rivière ou la mer
        k = int((z + 2048) / pas) * n + int((x + 2048) / pas)
        while not dans[k] and not s[k]: dans[k] = True; ajout.append(k); k = int(r[k])
    riv = np.concatenate([riv, np.array(ajout, riv.dtype)]) if ajout else riv
    amont = defaultdict(list)
    for k in riv: amont[int(r[k])].append(int(k))
    pris = {}
    R = []
    bouches = sorted((int(k) for k in riv if s[r[k]]), key=lambda k: -a[k])
    file = [(k, None) for k in bouches]
    while file:
        file.sort(key=lambda q: -a[q[0]])
        k, joint = file.pop(0)
        L = [int(r[k]), k] if joint is None else [joint[2], k]
        i = len(R)
        while True:
            d = amont.get(L[-1], [])
            if not d: break
            d = sorted(d, key=lambda q: -a[q])
            for q in d[1:]: file.append((q, (i, None, L[-1])))
            L.append(d[0])
        for m, q in enumerate(L): pris.setdefault(q, (i, m))
        x = np.array([(q % n + 0.5) * pas - 2048 for q in L]); z = np.array([(q // n + 0.5) * pas - 2048 for q in L])
        R.append(dict(x=x, z=z, A=a[L].astype(float), h=hh[L].astype(float), joint=joint, cases=L))
    for q in R:
        if q["joint"] is not None:
            q["aval"] = pris.get(q["joint"][2])
    return R


def adoucir(R, rng, pas):
    """Tracés resamplés tous les 2 blocs, lissés, avec méandres dans les parties plates. Du bas vers le haut."""
    out = []
    for i, q in enumerate(R):
        x, z = q["x"].copy(), q["z"].copy()
        if q.get("aval") is not None:                        # raccord exact sur la rivière aval déjà adoucie
            j, m = q["aval"]
            t = out[j]
            k = int(np.argmin((t["x"] - x[0]) ** 2 + (t["z"] - z[0]) ** 2)); x[0], z[0] = t["x"][k], t["z"][k]; q["m2"] = (j, k)
        l = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(z)))])
        if l[-1] < 40: out.append(None); continue
        s = np.arange(0, l[-1], 2.0)
        x, z, A, h = (np.interp(s, l, v) for v in (x, z, q["A"], q["h"]))
        w = 1.3 + 0.0062 * np.sqrt(A)
        sg = 9
        def fl(v):
            v2 = nd.gaussian_filter1d(v, sg, mode="nearest"); k = np.minimum(np.arange(len(v)), 14) / 14.0; k2 = np.minimum(np.arange(len(v))[::-1], 8) / 8.0
            return v2 * np.minimum(k, k2) + v * (1 - np.minimum(k, k2))
        x, z = fl(x), fl(z)
        h = np.maximum.accumulate(nd.gaussian_filter1d(h, 5, mode="nearest"))
        pente = np.gradient(nd.gaussian_filter1d(h, 25, mode="nearest"), 2.0)
        # méandres
        tx, tz = np.gradient(x), np.gradient(z); nn = np.maximum(np.hypot(tx, tz), 1e-6); nx, nz = -tz / nn, tx / nn
        onde = 11.0 * np.maximum(w, 3.0) * 2
        ph = np.cumsum(2.0 / onde) * 2 * math.pi + rng.uniform(0, 6.28)
        amp = 2.3 * w * lisse(0.035, 0.008, pente) * (0.55 + 0.75 * nd.gaussian_filter1d(rng.standard_normal(len(x)), 45, mode="nearest") * 9.0)
        bord = np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / 40.0
        amp = np.clip(amp, 0, 3.2 * w) * np.clip(bord, 0, 1)
        x, z = x + nx * amp * np.sin(ph), z + nz * amp * np.sin(ph)
        out.append(dict(x=x, z=z, A=A, h=h, w=w, pente=pente, aval=q.get("m2")))
    return out


def niveaux(R, mini=22):
    """Niveau de l'eau (entier, 0 = mer), par paliers, jamais plus bas que la rivière aval."""
    for q in R:
        if q is None: continue
        base = 0
        if q["aval"] is not None and R[q["aval"][0]] is not None: base = int(R[q["aval"][0]]["n"][min(q["aval"][1], len(R[q["aval"][0]]["n"]) - 1)])
        cible = q["h"] - 1.2
        n = np.zeros(len(q["x"]), int); cur = base; dernier = -999
        # palier plus long pour les grandes rivières
        for i in range(len(n)):
            v = int(math.floor(cible[i]))
            besoin = v - cur
            long = max(8, int((mini + 2.2 * q["w"][i]) / 2 / (1 + 14 * max(0.0, q["pente"][i]))))
            if besoin >= 1 and i - dernier >= long:
                cur += min(besoin, 1 if q["pente"][i] < 0.05 else 1 + int(q["pente"][i] * 26)); dernier = i
            n[i] = cur
        q["n"] = n
    return R
