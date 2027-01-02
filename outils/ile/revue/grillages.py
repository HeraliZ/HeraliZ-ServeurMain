"""Contrôle rapide sur le plan (sans fabriquer les régions) : hauteur des grillages à ciel ouvert des lieux à enceinte, mesurée comme le juge (c5_clotures.py) :
du sol voisin le plus haut (sous le sommet) jusqu'au sommet ; `grillage` = 1 bloc, `grillage_haut` = 1,5.

  python revue/grillages.py [lieu ...]      -> par lieu : colonnes, colonnes sous 3 blocs, les pires endroits
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ICI), str(ICI / "villes"), str(ICI / "terrain")]
import assembler as AS  # noqa: E402
import blocs as B  # noqa: E402
import enceinte as ENC  # noqa: E402

LIEUX = ("aerodrome", "silo", "base_sentinelle", "gaz", "radio", "carriere", "ferme_vent", "industrie_lieux", "bunkers", "prison", "arctique", "casse", "barrage", "petits_lieux", "routes_postes")
NOMS = ("heraliz_decors:grillage", "heraliz_decors:grillage_haut")


def mesurer(P, x0, z0, x1, z1):
    """[(x, y bas, z, blocs, hauteur)] des colonnes de grillage à ciel ouvert du rectangle."""
    A, _ = AS.zone(P, x0 - 1, z0 - 1, x1 - x0 + 3, z1 - z0 + 3)
    ENC.rehausser(A)                                                   # le dernier filet de l'écriture des régions (enceinte.rehausser), pour mesurer ce qui est écrit
    n = len(B.NOMS)
    g, tete, dur, frac = np.zeros(n, bool), np.zeros(n, bool), np.zeros(n, bool), np.ones(n)
    for i in np.unique(A):
        i = int(i)
        if i < 2:
            continue
        b, pr = B.decouper(B.NOMS[i])
        g[i], tete[i] = b in NOMS, b == NOMS[1]
        dur[i] = B.DEFS.get(b, {}).get("dur", True) and not b.startswith("heraliz_decors:arbre_") and "leaves" not in b
        if b.startswith("heraliz_decors:couche_") and "niveau" in pr:
            frac[i] = int(pr["niveau"]) / 8
    G = g[A]
    D = dur[A]
    haut = A.shape[0] - 1 - np.argmax(D[::-1], 0)                      # y (indice) du bloc dur le plus haut
    out = []
    for z, x in np.argwhere(G.any(0)):
        if not (1 <= z < A.shape[1] - 1 and 1 <= x < A.shape[2] - 1):
            continue
        ys = np.flatnonzero(G[:, z, x])
        yt = int(ys[-1])
        if haut[z, x] > yt:
            continue
        yb = yt
        while G[yb - 1, z, x]:
            yb -= 1
        vs = []
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            if G[:, z + dz, x + dx].any():
                continue
            h = int(haut[z + dz, x + dx])
            vs.append(h + float(frac[A[h, z + dz, x + dx]]))
        pied = max([v for v in vs if v <= yt] or [float(yb)])
        out.append((x + x0 - 1, yb - 64, z + z0 - 1, yt - yb + 1, yt + 1 + (0.475 if tete[A[yt, z, x]] else 0.0) - pied))
    return out


def main():
    P = AS.charger_plan()
    par = defaultdict(list)
    for p in P["poses"]:
        par[p["ville"]].append(p)
    tot = bas = 0
    for l in sys.argv[1:] or LIEUX:
        if l not in par:
            continue
        cols = []
        if l in ("petits_lieux", "routes_postes", "industrie_lieux", "bunkers"):                    # lieux épars : seulement autour des postes militaires, d'industrie et de bunker
            for p in par[l]:
                if p["genre"] in ("militaire", "industrie", "bunker"):
                    cols += mesurer(P, p["x"] - 8, p["z"] - 8, p["x"] + p["l"] + 8, p["z"] + p["p"] + 8)
            cols = list(set(cols))
        else:
            x0, z0 = min(p["x"] for p in par[l]) - 60, min(p["z"] for p in par[l]) - 60
            x1, z1 = max(p["x"] + p["l"] for p in par[l]) + 60, max(p["z"] + p["p"] for p in par[l]) + 60
            for a in range(x0, x1, 384):
                for b in range(z0, z1, 384):
                    cols += mesurer(P, a, b, min(a + 383, x1), min(b + 383, z1))
        sous = [c for c in cols if c[4] < 2.99]
        tot, bas = tot + len(cols), bas + len(sous)
        print("%-16s %5d colonnes, %4d sous 3 blocs  %s" % (l, len(cols), len(sous), dict(sorted(Counter("%.1f" % (round(c[4] * 2) / 2) for c in cols).items()))), flush=True)
        for c in sous[:6]:
            print("      %d %d %d : %d bloc(s), %.2f" % c)
    print("total : %d colonnes, %d sous 3 blocs" % (tot, bas))


if __name__ == "__main__":
    main()
