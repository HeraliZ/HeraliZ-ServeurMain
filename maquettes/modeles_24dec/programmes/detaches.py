"""Morceaux de silhouette détachés du corps, vue par vue : version de près et version lointaine.   python3 detaches.py <racine heraliz_armory lointaine> <tenues> [racines de près]"""
import sys
from pathlib import Path

import numpy as np

import compare_dix as C
import jeu


def morceaux(m, mini=4):
    """Nombre et taille des taches de silhouette séparées de la plus grande."""
    h, w = m.shape
    e = np.where(m, np.arange(h * w).reshape(h, w), -1)
    while True:                                                                  # chaque tache prend le plus grand numéro de ses voisins
        p = np.pad(e, 1, constant_values=-1)
        n = np.where(m, np.max([p[1:-1, 1:-1], p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:], p[:-2, :-2], p[2:, 2:], p[:-2, 2:], p[2:, :-2]], 0), -1)
        if (n == e).all():
            break
        e = n
    t = sorted(np.unique(e[e >= 0], return_counts=True)[1])[::-1]
    return [int(x) for x in t[1:] if x >= mini]


if __name__ == "__main__":
    neuf, vieux = [Path(sys.argv[1]), jeu.EQ], [Path(p) for p in sys.argv[3:]] + [jeu.EQ]
    C.PIECES = tuple(dict.fromkeys((*C.PIECES, "suit")))
    f = np.array(C.FOND, float)
    for t in sys.argv[2].split(","):
        S = {}
        for k, r, l in (("près", vieux, False), ("loin", neuf, True)):
            m, _ = C.personnage(t, r, l)
            for a in range(0, 360, 20):
                for ht in (0, 10):
                    i = np.asarray(C.voir(C.tourner(m, a), 3.0, hauteur=ht, sur=1, fond=C.FOND)).astype(float)
                    S.setdefault(k, []).append(morceaux(np.abs(i - f).sum(2) > 12))
        n = {k: (sum(len(x) for x in v), max((max(x) for x in v if x), default=0)) for k, v in S.items()}
        print(f"{t:20s} de près : {n['près'][0]} morceaux détachés sur 36 vues (le plus gros {n['près'][1]} points) ; de loin : {n['loin'][0]} (le plus gros {n['loin'][1]})", flush=True)
