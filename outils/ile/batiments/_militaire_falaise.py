"""Côte rocheuse au pied d'un plateau militaire : la paroi droite laissée par l'aplanissement devient une falaise en gradins (corniches, bancs de roche, rochers au ras de l'eau).
    gradins(T, (x0, z0, x1, z1), creux=[(x, demi, fondu)])   change le relief (h, eau, n, mat, bio) ; creux : passage laissé tel quel (une galerie qui débouche)
    surplomb(T, x0, x1, z0, y0, graine) -> points             roche en légère saillie sur la paroi restée droite au-dessus du passage"""
import sys
from pathlib import Path

import numpy as np
import scipy.ndimage as nd

O, MER = 2048, 62


def _matieres():
    d = str(Path(__file__).resolve().parents[1] / "terrain")
    if d not in sys.path:
        sys.path.append(d)
    import matieres
    return matieres


def _bruit(al, forme, pas, pas2=None):
    """Bruit doux de -1 à 1, taches de `pas` blocs (pas2 : autre taille en travers)."""
    p = (pas2 or pas, pas)
    g = al.normal(size=tuple(int(n / q) + 4 for n, q in zip(forme, p)))
    z = nd.zoom(g, p, order=3)[:forme[0], :forme[1]]
    return np.clip(z / 1.1, -1, 1)


def gradins(T, fenetre, creux=(), graine=7, large=14):
    M = _matieres()
    x0, z0, x1, z1 = fenetre
    c = (slice(z0 + O, z1 + O + 1), slice(x0 + O, x1 + O + 1))
    h, al = T["h"][c].astype(int), np.random.default_rng(graine)
    F, N = h.shape, lambda p: _bruit(al, h.shape, p)
    haut = h >= 74
    paroi = haut & (nd.minimum_filter(h, 9) <= MER - 2)              # bord du plateau qui tombe droit dans la mer
    d, (iz, ix) = nd.distance_transform_edt(~haut, return_indices=True)
    pres = nd.distance_transform_edt(~paroi) <= large + 1
    top = h[iz, ix]
    X = np.arange(x0, x1 + 1)[None, :] * np.ones((F[0], 1))
    K = np.ones(F)
    for cx, demi, fondu in creux:
        K *= np.clip((np.abs(X - cx) - demi) / fondu, 0, 1)
    dd = (d + 1.5 * N(13) + 0.7 * N(5)) / np.maximum(K, 1e-3)
    l1, l2, l3 = top - 8 + np.rint(1.6 * N(27)), 71 + np.rint(1.6 * N(31)), 64 + np.rint(1.2 * N(8))
    s1 = 2.3 + 2.6 * N(11)
    s2 = np.maximum(s1, 0) + 2.4 + 1.8 * N(17)
    s3 = np.maximum(s2, 0) + 2.8 + 2.0 * N(11)
    a, b = N(23), N(25)
    l1, l2 = np.where(a > 0.6, l2, l1), np.where((b > 0.6) & (a <= 0.6), l1, l2)      # par endroits deux bancs n'en font qu'un : jamais un escalier régulier
    cible = np.select([dd <= s1, dd <= s2, dd <= s3, dd <= s3 + 2.5, dd <= s3 + 5], [l1, l2, l3, MER - 3, MER - 5], -99).astype(int)
    occ = T["occupe"][c]
    m = ~haut & pres & (cible > h) & (K > 0.02) & np.isin(occ, (0, 3, 8, 9))
    sec, nu = m & (cible >= MER), N(7)
    T["h"][c][m], T["n"][c][m] = cible[m], 0
    T["eau"][c][sec] = -99
    for k in ("foret", "essence"):
        if k in T:
            T[k][c][sec] = 0
    if "bio" in T:
        T["bio"][c][sec] = T["bio"][c][iz, ix][sec]
    banc = np.where(cible >= 76, 0, np.where(cible >= 67, 1, 2))
    mat = np.select([banc == 0, banc == 1], [np.where(nu > 0.35, M.FALAISE, M.CORNICHE_HERBE), np.where(nu > 0.25, M.ROCHE_BRUNE, M.CORNICHE_HERBE_BRUNE)], M.FALAISE)
    T["mat"][c][sec] = mat[sec]
    T["mat"][c][m & ~sec] = M.GALETS
    # rebord du plateau : herbe sur un banc de roche brune, ébréché d'un à trois blocs
    bord = haut & (nd.distance_transform_edt(haut) <= 2.3) & (nd.distance_transform_edt(~paroi) <= 2.3) & np.isin(occ, (0, 3, 8, 9))
    br = bord & (N(6) > 0.25) & (K > 0.02)
    T["h"][c][br] -= np.clip(np.rint(1 + 2 * N(9)), 1, 3).astype(T["h"].dtype)[br]
    T["n"][c][bord] = 0
    T["mat"][c][bord] = M.CORNICHE_HERBE_BRUNE
    T["occupe"][c][sec | bord] = 0                                   # l'herbe peut pousser sur les corniches
    return int(m.sum())


def surplomb(T, x0, x1, z0, y0, graine=11, epais=3):
    """Points [n, 4] : écailles de roche en saillie (1 à `epais` blocs) sur la paroi, de y0 au rebord, entre x0 et x1."""
    import blocs as B
    al, pts = np.random.default_rng(graine), []
    n = _bruit(al, (40, x1 - x0 + 1), 8, 5)
    for x in range(x0, x1 + 1):
        col = T["h"][z0 + O:z0 + O + 40, x + O].astype(int)
        k = np.flatnonzero(col >= 74)
        if not len(k):
            continue
        zf, top = z0 + int(k[0]), int(col[k[0]])
        for y in range(y0, top):
            e = int(np.clip(np.rint(1.1 + 1.6 * n[y - y0, x - x0]), 0, min(epais, 1 + (y - y0) // 2)))
            pts += [(x, y, zf - q, B.ID("andesite" if y > top - 9 else "stone")) for q in range(1, e + 1) if T["h"][zf - q + O, x + O] < y]
    return np.array(pts, np.int64).reshape(-1, 4)
