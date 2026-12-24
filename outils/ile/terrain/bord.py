"""Bord de la carte calculée (x ou z = ±2048) : le fond de la mer y rejoint y 26, le fond posé partout au-delà, en pente douce. Sinon : un mur sous-marin tout droit autour de l'île.
    python bord.py : retouche terrain.npz sur place (sans effet la deuxième fois)"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent), str(ICI)]
import matieres as MA  # noqa: E402
import plan as PL  # noqa: E402

FOND, LARGE = 26, 185


def lisse(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)  # noqa: E704


def bord_de_carte(T):
    """Modifie h, mat et bio ; jamais la terre, ni à moins de 30 blocs de la plateforme, du labo ou de l'épave. Renvoie le nombre de colonnes changées."""
    h = T["h"]; N = h.shape[0]; mer = (T["eau"] == PL.MER) & (h < PL.MER); c = np.arange(N); b = np.minimum(c, N - 1 - c); D = np.minimum(b[:, None], b[None, :]).astype(np.float32)
    if (h[0][mer[0]] == FOND).all() and (h[:, 0][mer[:, 0]] == FOND).all(): return 0
    w = lisse(LARGE, 3, D) * lisse(2, 70, nd.distance_transform_edt(mer).astype(np.float32)); x = (c - N // 2).astype(np.float32)
    for q in PL.LIEUX:
        if q["genre"] in ("mer", "plage"): w *= lisse(q["r"] + 30, q["r"] + 95, np.hypot(x[None, :] - q["x"], x[:, None] - q["z"]))
    w = np.where(D < 2, 1.0, w) * mer; n = np.rint(h + (FOND - h) * w).astype(np.int16); k = int((n != h).sum()); h[:] = n
    T["mat"][(w > 0.6) & (n < 50)] = MA.SABLE; T["bio"][(w > 0.5) & (n < 42)] = 1
    return k


if __name__ == "__main__":
    q = np.load(ICI / "terrain.npz"); T = {k: q[k].copy() for k in q.files}; av = T["h"].copy(); k = bord_de_carte(T); print(k, "colonnes changées ; terres intactes :", bool((T["h"][T["eau"] < -90] == av[T["eau"] < -90]).all()))
    for nom, l in (("nord", T["h"][0]), ("sud", T["h"][-1]), ("ouest", T["h"][:, 0]), ("est", T["h"][:, -1])): print("  bord", nom, "hauteurs", np.unique(l)[:6])
    d = np.maximum(np.abs(np.diff(T["h"].astype(int), axis=0)).max(1).max(), 0)
    if k: np.savez_compressed(ICI / "terrain.npz", **T)
