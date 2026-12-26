"""Contrôle du cargo : faces confondues (deux matières dans le même plan au même endroit : elles scintillent en jeu)."""
import collections
import json
import sys
from pathlib import Path

import numpy as np


def confondues(T, noms, eps=.004):
    P, N, G = T["P"], T["N"][:, 0], T["G"]
    ax = np.abs(N).argmax(1)
    droit = (np.abs(N).max(1) > .999) & (G != 1)
    boites = collections.defaultdict(list)
    lo, hi = P.min(1), P.max(1)
    c = collections.Counter()
    ou = {}
    for i in np.where(droit)[0]:
        a = ax[i]
        boites[(a, N[i, a] > 0, int(round(lo[i, a] / eps)))].append(i)
    for (a, s, k), L in boites.items():
        L = np.array(L + boites.get((a, s, k + 1), []) if len(L) else [])
        if len(L) < 2:
            continue
        u, v = [x for x in range(3) if x != a]
        o = np.argsort(lo[L, u])
        L = L[o]
        for n, i in enumerate(L):
            for j in L[n + 1:]:
                if lo[j, u] > hi[i, u] - .02:
                    break
                e = min(hi[i, u], hi[j, u]) - lo[j, u]
                f = min(hi[i, v], hi[j, v]) - max(lo[i, v], lo[j, v])
                if e > .02 and f > .02 and i != j:
                    # vraie surface commune : milieu du recouvrement dans les deux (faces coupées en biais)
                    m = sorted((noms[T["M"][i]], noms[T["M"][j]]))
                    c[tuple(m)] += e * f
                    ou.setdefault(tuple(m), (P[i].mean(0).round(2).tolist(), "xyz"[a] + ("+" if s else "-")))
    return c, ou


if __name__ == "__main__":
    from forme import Forme
    import plan
    F = Forme(json.loads((Path(sys.argv[1]) / "carreaux.json").read_text(encoding="utf-8")))
    plan.construire(F)
    c, ou = confondues(F.tableaux(), F.noms)
    for k, s in c.most_common(60):
        print("%7.2f blocs²  %s / %s  vers %s %s" % (s, *k, *ou[k]))
    print("faces confondues :", round(sum(c.values()), 2), "blocs carrés")
