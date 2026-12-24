"""Replats accueillants (24/12, demande du propriétaire par la coordination) : de vrais endroits où poser une base, là où l'on a le droit de bâtir et où tout penchait un peu partout. Clairières,
replats de colline, prairies, bords de lac : 15 à 25 blocs de large, un quart de bloc d'écart au plus, contour irrégulier, raccord en pente douce ; quelques-uns cachés en pleine forêt.
Places : donnees/replats.json, écrit par « python villes/zy_replats.py placer <plan.npz> <dossier du masque> » ; une place prise depuis par autre chose est sautée.
Passe avant villes/zz_decouvertes.py (ordre des noms) : les petites scènes voient le sol fini."""
import json
import math
import sys
from pathlib import Path

import numpy as np

VOIES, POSES = [], []
O = 2048
PLACES = Path(__file__).resolve().parent.parent / "donnees/replats.json"
MOUSSE = 15                                                         # terrain/matieres.py
PENTE = 0.42                                                        # montée par bloc du raccord, au plus à peu près : on y marche sans sauter


def forme(x, z, r, g, w):
    """Distance signée au contour (négative dedans) sur un carré de demi-côté w : un rond déformé par quatre vagues, jamais deux fois le même."""
    rg = np.random.default_rng([x + 9999, z + 9999, g])
    zz, xx = np.mgrid[-w:w + 1, -w:w + 1].astype(np.float32)
    a, d = np.arctan2(zz, xx), np.hypot(xx, zz)
    al = rg.uniform(0, math.pi)
    k = 1 + sum(rg.uniform(.35, 1) * c * np.cos(n * a + rg.uniform(0, 6.28)) for n, c in ((2, .13), (3, .09), (5, .05), (7, .03)))
    k = k * (1 + .12 * np.cos(2 * (a - al)))                          # un peu plus long que large
    return d - np.maximum(k * r, 9.4)                                 # jamais moins qu'un carré de 13 de côté


def raccord(s, d, y, x, z):
    """Hauteurs neuves : plat dedans (ondulation d'un quart de bloc vers le bord), puis pente douce vers le relief d'avant."""
    w = d.shape[0] // 2
    zz, xx = np.mgrid[z - w:z + w + 1, x - w:x + w + 1].astype(np.float32)
    onde = .125 * (np.sin(xx / 6.1 + z) + np.cos(zz / 7.3 + x)) * np.clip((d + 6) / 6, 0, 1)
    cible = y + onde
    large = np.clip(np.abs(s - y) / PENTE * 1.5, 5, 22)               # d'autant plus long que le terrain est loin
    t = np.clip(d / large, 0, 1)
    t = t * t * (3 - 2 * t)
    return np.where(d <= 0, cible, cible + (s - cible) * t)


def amenager(T, poses):
    faits = sautes = 0
    caches = []                                                       # ronds recouverts de forêt sur la carte M, vue du ciel (comme les bunkers)
    if not PLACES.exists():
        return np.zeros((0, 4), np.int64), []
    for x, z, r, y, foret in json.loads(PLACES.read_text(encoding="utf-8")):
        w = r + 24
        c = (slice(z + O - w, z + O + w + 1), slice(x + O - w, x + O + w + 1))
        d = forme(x, z, r, 5, w)
        s = T["h"][c].astype(np.float32) + 1 + T["n"][c].astype(np.float32) / 8
        neuf = raccord(s, d, y, x, z)
        change = np.abs(neuf - s) > .06
        libre = (T["occupe"][c] == 0) & (T["eau"][c] < -90)
        if (change & ~libre).any() or (~libre & (d < 3)).any():
            sautes += 1
            continue
        e = np.round(neuf * 8).astype(np.int32)
        m = change
        T["h"][c][m] = (e // 8 - 1)[m]
        T["n"][c][m] = (e % 8)[m]
        f = T["foret"][c]
        if foret:                                                     # caché : les arbres du bord restent (leurs branches couvrent l'anneau) et le sol est de la mousse sombre, pas une
            f[d < -2.5] = 0                                           # pelouse claire : rien ne doit le trahir sur la carte M, vue du ciel
            T["mat"][c][(d < 1.5) & (T["mat"][c] < 3)] = MOUSSE
            caches.append([x, z, r + 3])
            faits += 1
            continue
        f[d < 1.5] = 0                                                # une clairière : ni tronc ni buisson serré dedans
        lis = (d >= 1.5) & (d < 5)
        f[lis] = (f[lis] * .55).astype(f.dtype)
        faits += 1
    f = Path(__file__).resolve().parent.parent / "sorties"
    f.mkdir(exist_ok=True)
    (f / "caches.json").write_text(json.dumps(caches), encoding="utf-8")
    print("[replats] %d endroits où poser une base, %d places sautées" % (faits, sautes))
    return np.zeros((0, 4), np.int64), []


# ---------------------------------------------------------------------------------------------------------------- places (une fois ; écrit donnees/replats.json)
def placer(plan, inter, combien=150, dire=print):
    """Le plus de replats possible là où il en manque, avec le moins de terre à bouger : terrain permis, libre, sec, loin des routes ; un sur cinq en pleine forêt, à l'abri des regards."""
    from scipy import ndimage as nd
    z = np.load(plan)
    b = np.load(Path(__file__).resolve().parent.parent / "terrain/terrain.npz")
    s = z["h"].astype(np.float32) + 1 + z["n"].astype(np.float32) / 8
    occ, eau, bio, foret = z["occupe"], b["eau"], b["bio"], b["foret"].astype(np.float32)
    sec = eau < -90
    pas = 4
    q = np.s_[pas // 2::pas, pas // 2::pas]
    libre = nd.distance_transform_edt((occ == 0) & sec)[q]
    route = nd.distance_transform_edt(~np.isin(occ, (1, 2, 4)))[q]
    permis = nd.distance_transform_edt(~inter)[q]
    moy = nd.uniform_filter(s, 27)
    ecart = (nd.maximum_filter(s, 27) - nd.minimum_filter(s, 27))[q]
    loin = (nd.maximum_filter(s, 61) - nd.minimum_filter(s, 61))[q]
    ombre = nd.uniform_filter(foret, 61)[q]
    plat = (nd.maximum_filter(s, 13) - nd.minimum_filter(s, 13) <= .5) & nd.binary_erosion(~inter & (occ == 0) & sec, np.ones((13, 13)))
    dplat = nd.distance_transform_edt(~plat)[q]
    m = sec[q] & (libre >= 19) & (route >= 30) & (permis >= 13) & (ecart <= 8.5) & (loin < 22) & ~np.isin(bio[q], (14,)) & (moy[q] > 64)
    zz, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]] * pas + pas // 2
    rg = np.random.default_rng(2412)
    cout = np.clip(1 - ecart / 11, .1, 1) * rg.uniform(.9, 1, m.shape)
    L, d = [], np.minimum(dplat, 400).astype(np.float32)
    # cachés en forêt d'abord, puis partout où il manque un bon endroit
    for but, k in ((max(1, combien // 5), np.where(ombre > np.percentile(ombre[m], 80), 1.0, 0)), (combien, np.ones(m.shape))):
        while len(L) < but:
            v = np.where(m & (d > 45), np.minimum(d, 260) * cout * k, 0)
            i = int(v.argmax())
            if v.flat[i] <= 0:
                break
            a, c = int(zz.flat[i]), int(xx.flat[i])
            u = libre.flat[i]
            r = int(min(12, 10 + rg.integers(0, 4), max(10, (u - 6) / 1.35)))
            f = forme(c - O, a - O, r, 5, r + 24)
            w = r + 24
            if a - w < 0 or c - w < 0 or a + w >= 4096 or c + w >= 4096:
                m.flat[i] = False
                continue
            loc = s[a - w:a + w + 1, c - w:c + w + 1]
            y = float(np.round(np.median(loc[f <= 0])))               # un bloc plein : le plancher d'une base s'y pose net
            neuf = raccord(loc, f, y, c - O, a - O)
            ch = np.abs(neuf - loc) > .06
            lb = (occ[a - w:a + w + 1, c - w:c + w + 1] == 0) & sec[a - w:a + w + 1, c - w:c + w + 1]
            pente = max(np.abs(np.diff(neuf, axis=0)).max(), np.abs(np.diff(neuf, axis=1)).max())
            if (ch & ~lb).any() or pente > max(1.0, np.abs(np.diff(loc, axis=0)).max(), np.abs(np.diff(loc, axis=1)).max()) or np.abs(neuf - loc).max() > 5:
                m.flat[i] = False
                continue
            L.append([c - O, a - O, r, y, int(ombre.flat[i] > 0 and len(L) < combien // 5)])
            d = np.minimum(d, np.hypot(zz - a, xx - c))
    L.sort(key=lambda p: (p[1] // 256, p[0]))
    PLACES.write_text("[\n" + ",\n".join(json.dumps([int(p[0]), int(p[1]), int(p[2]), float(p[3]), int(p[4])]) for p in L) + "\n]\n", encoding="utf-8")
    dire(len(L), "replats")
    return L


if __name__ == "__main__" and sys.argv[1:2] == ["placer"]:
    placer(sys.argv[2], np.load(sys.argv[3])["I"], int(sys.argv[4]) if len(sys.argv) > 4 else 150)
