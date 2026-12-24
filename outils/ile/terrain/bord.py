"""Deux finitions du terrain fini, sans toucher au relief des terres (python bord.py : retouche terrain.npz sur place, sans effet la deuxième fois) :
- bord_de_carte : au bord de la carte calculée (x ou z = ±2048), le fond de la mer rejoint y 26, le fond posé partout au-delà, en pente douce (sinon : un mur sous-marin tout droit) ;
- parois : la roche nue seulement sur de vraies parois, hautes de 4 blocs et d'un seul tenant ; un bout de marche isolé redevient de l'herbe, du sable ou de la neige."""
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


def parois(T, mini=24):
    """Codes « bord de falaise » remis à neuf. Renvoie (cases gardées, cases redevenues ordinaires)."""
    h, eau, m, bio = T["h"].astype(np.int32), T["eau"], T["mat"], T["bio"]; ys = np.where(eau > -90, np.maximum(h, eau), h)
    chute = h - nd.minimum_filter(ys, footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])); terre = (eau < -90) & (h >= 62); C = np.ones((3, 3)); del ys
    lab, n = nd.label(terre & (chute >= 4), structure=C); t = np.bincount(lab.ravel()); t[0] = 0; vraie = (t >= mini)[lab]; del lab
    vraie |= terre & (chute >= 3) & nd.binary_dilation(vraie, C, iterations=2)                  # les bouts d'une paroi, où elle n'a plus que trois blocs
    corn = np.isin(m, (MA.CORNICHE_HERBE, MA.CORNICHE_HERBE_BRUNE, MA.CORNICHE_NEIGE, MA.CORNICHE_NEIGE_BRUNE, MA.CORNICHE_SABLE)); faux = corn & ~vraie
    base = np.where(bio == 14, MA.HERBE_MORTE, np.where(bio == 15, MA.HERBE_SECHE, MA.HERBE)).astype(np.uint8)
    base = np.where(np.isin(m, (MA.CORNICHE_NEIGE, MA.CORNICHE_NEIGE_BRUNE)), MA.NEIGE, np.where(m == MA.CORNICHE_SABLE, MA.SABLE, base)); m[faux] = base[faux]
    # la roche posée sur une pente raide, loin de toute vraie paroi : pente ordinaire elle aussi (en haute montagne, la roche reste)
    pres = nd.binary_dilation(vraie, C, iterations=2); seul = terre & ~pres & ((m == MA.GRES) | (np.isin(m, (MA.FALAISE, MA.ROCHE_BRUNE)) & (h < 62 + 78))); sable = np.isin(bio, (8, 9)); neige = np.isin(bio, (10, 11))
    base = np.where(neige, MA.NEIGE, np.where(sable, MA.SABLE, np.where(bio == 14, MA.HERBE_MORTE, np.where(bio == 15, MA.HERBE_SECHE, MA.HERBE)))).astype(np.uint8); m[seul] = base[seul]
    return int((corn & vraie).sum()), int(faux.sum() + seul.sum())


if __name__ == "__main__":
    q = np.load(ICI / "terrain.npz"); T = {k: q[k].copy() for k in q.files}; av = T["h"].copy(); k = bord_de_carte(T); print(k, "colonnes changées ; terres intactes :", bool((T["h"][T["eau"] < -90] == av[T["eau"] < -90]).all()))
    for nom, l in (("nord", T["h"][0]), ("sud", T["h"][-1]), ("ouest", T["h"][:, 0]), ("est", T["h"][:, -1])): print("  bord", nom, "hauteurs", np.unique(l)[:6])
    a, f_ = parois(T); print("bords de paroi gardés :", a, "; morceaux isolés rendus à la pente :", f_)
    if k or f_: np.savez_compressed(ICI / "terrain.npz", **T)
