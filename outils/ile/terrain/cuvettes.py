"""Cuvettes comblées (28/12, 16 h) : réparation après terrain/collines.py et terrain/buttes.py.

Près de l'eau, la passe des collines rondes avait creusé un trou à la place de certaines buttes : une fosse de 57 blocs au nord de l'observatoire
(jusqu'à y 10, sous le niveau de la mer), une cuvette de 36 blocs à l'ouest, une presqu'île enfoncée de 16 blocs dans le lac du Pic derrière une digue
de deux blocs, des rivières restées perchées sur une levée au nord du Pic. Aucun de ces trous n'existait dans le terrain d'origine.

    python terrain/coffre.py sortir ; python terrain/cuvettes.py [essai=dossier] ; python terrain/coffre.py ranger

Dans les deux zones touchées (ZONES), toute cuvette fermée de plus de PROFOND blocs est remontée jusqu'au niveau où elle déborderait, puis bombée
légèrement (« des sortes de sphères qui montent un peu ») : on ne fait que monter, l'eau ne bouge pas, ce qui est bâti non plus. Peut être relancé :
il ne reste alors rien à combler. La voie ferrée est recalée comme dans collines.py."""
import heapq
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent), str(ICI)]
import collines as CO  # noqa: E402
import matieres as MA  # noqa: E402

MER, N = 62, 4096
ZONES = ((-640, -840, -200, -430), (90, -780, 520, -350))     # x0, z0, x1, z1 : autour de l'observatoire, autour du Bunker du Pic
PROFOND = 3.0                                                 # une cuvette moins profonde est un creux normal du terrain
BOMBE, PENTE = 3.0, 0.07                                      # le fond comblé remonte de PENTE par bloc en s'éloignant du bord, jamais plus de BOMBE
f32 = np.float32


def inonder(s):
    """Niveau jusqu'où l'eau monterait en chaque point si elle ne pouvait sortir que par le bord de la fenêtre."""
    h, w = s.shape; S = s.tolist(); W = [[0.0] * w for _ in range(h)]; vu = [[False] * w for _ in range(h)]; tas = []
    for z in range(h):
        for x in range(w):
            if z in (0, h - 1) or x in (0, w - 1): W[z][x] = S[z][x]; vu[z][x] = True; tas.append((S[z][x], z, x))
    heapq.heapify(tas)
    while tas:
        v, z, x = heapq.heappop(tas)
        for a, c in ((z + 1, x), (z - 1, x), (z, x + 1), (z, x - 1)):
            if 0 <= a < h and 0 <= c < w and not vu[a][c]:
                vu[a][c] = True; u = S[a][c] if S[a][c] > v else v; W[a][c] = u; heapq.heappush(tas, (u, a, c))
    return np.array(W, f32)


def combler(T):
    h0, n0, e0 = T["h"], T["n"], T["eau"]
    q = np.load(ICI / "collines_tenus.npz"); tenu = np.unpackbits(q["tenu"]).reshape(N, N).astype(bool) | (q["descendu"] != 0)
    yb, nn, m = h0.copy(), n0.copy(), T["mat"].copy(); bilan = []
    for x0, z0, x1, z1 in ZONES:
        s = np.s_[z0 + 2048:z1 + 2048, x0 + 2048:x1 + 2048]
        hf = h0[s].astype(f32) + n0[s].astype(f32) / 8; E = e0[s] > -90; lv = e0[s].astype(f32)
        surf = np.where(E, np.maximum(lv, hf), hf); W = inonder(surf); prof = (W - surf) * ~E
        lab, k = nd.label(prof > 0.3); gros = np.zeros(k + 1, bool)
        if k: gros[1:] = nd.maximum(prof, lab, range(1, k + 1)) >= PROFOND
        fosse = gros[lab] & ~tenu[s] & ~E
        assert not (fosse[0].any() or fosse[-1].any() or fosse[:, 0].any() or fosse[:, -1].any()), "une cuvette touche le bord de la zone : l'agrandir"
        d = nd.distance_transform_edt(fosse).astype(f32)
        grain = np.clip(hf - nd.gaussian_filter(hf, 5), -0.5, 0.5) * 0.5
        S = W + np.minimum(BOMBE, PENTE * d) + np.where(d > 6, grain, 0)
        de, (iz, ix) = nd.distance_transform_edt(~E, return_indices=True); voisine = lv[iz, ix]
        S = np.where((de < 8) & (voisine > W - 0.5), np.maximum(S, voisine + 1 + 0.125 * np.minimum(de, 4)), S)       # jamais au ras d'une eau voisine
        S = np.where(fosse, np.maximum(S, hf), hf)
        y = np.floor(S).astype(np.int16); n = np.floor((S - y) * 8 + 0.5).astype(np.int16); y[n == 8] += 1; n[n == 8] = 0
        yb[s] = np.where(fosse, y, h0[s]); nn[s] = np.where(fosse, n, n0[s]).astype(np.uint8)
        nue = fosse & (S - hf > 1) & np.isin(m[s], (MA.ROCHE, MA.ROCHE_BRUNE, MA.FALAISE, MA.GRAVIER, MA.CORNICHE_HERBE, MA.CORNICHE_HERBE_BRUNE))
        m[s] = np.where(nue, MA.HERBE, m[s])
        bilan.append(dict(zone=(x0, z0, x1, z1), cuvettes=int(gros.sum()), blocs=int(fosse.sum()), monte_max=round(float((S - hf).max()), 1),
                          bati_dans_une_cuvette=int((gros[lab] & tenu[s]).sum())))
    T.update(h=yb, n=nn, mat=m)
    return bilan


if __name__ == "__main__":
    essai = next((Path(a.split("=", 1)[1]) for a in sys.argv if a.startswith("essai=")), None)
    z = np.load(ICI / "terrain.npz"); T = {k: z[k] for k in z.files}; avant = {k: T[k].copy() for k in ("h", "n", "eau")}
    for _ in range(4):                                        # la marge gardée au bord d'une eau peut refermer un petit creux : on repasse
        bilan = combler(T)
        for b in bilan: print(b)
        if not sum(b["blocs"] for b in bilan): break
    for l in CO.controle(T, avant["eau"]) + CO.rail(avant, T, ecrire=not essai): print("  ", l)
    if essai: essai.mkdir(parents=True, exist_ok=True); np.savez_compressed(essai / "terrain.npz", **T)
    else:
        np.savez_compressed(ICI / "terrain.npz", **T)
        from terrain import empreinte
        empreinte(T)
