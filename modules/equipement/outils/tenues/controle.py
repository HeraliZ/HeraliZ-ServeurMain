#!/usr/bin/env python3
"""Contrôle des tenues : surfaces confondues (elles clignotent dans le jeu) et peau du joueur qui perce, tenue par tenue puis pièces mélangées.

    python modules/equipement/outils/tenues/controle.py [--melange] [--racine DOSSIER] [tenue ...]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lire  # noqa: E402

TENUES = ("citadin", "ranger", "gardien", "cobra", "siberie", "vipere", "belier", "blizzard", "ours", "mastodonte")
PIECES = ("head", "face", "chest", "vest", "hands", "legs", "knees", "feet")
ECART, PAS = 0.025, 7                                                            # unités (1/16 de bloc) ; points essayés par côté de facette
CORPS = {"head": ((-4, 24, -4), (4, 32, 4)), "body": ((-4, 12, -2), (4, 24, 2)), "right_arm": ((4, 12, -2), (8, 24, 2)), "left_arm": ((-8, 12, -2), (-4, 24, 2)),
         "right_leg": ((-0.1, 0, -2), (3.9, 12, 2)), "left_leg": ((-3.9, 0, -2), (0.1, 12, 2))}


def lire_tenue(t, racine):
    out = {}
    for p in PIECES:
        P, _ = lire.piece_n(racine / f"armor/{t}/{p}.json", racine)
        for part, l in P.items():
            out.setdefault(part, []).extend((p, i, q) for i, (q, _, _) in enumerate(l))
    return out


def confondues(A, B=None):
    """[(pièce, n°, pièce, n°, aire commune)] ; A, B : [(pièce, n°, points)] d'une même partie du corps."""
    k = (np.arange(PAS) + 0.5) / PAS
    s, t = [v.ravel()[:, None] for v in np.meshgrid(k, k)]
    out = []

    def prep(L):
        R = []
        for p, i, q in L:
            n = np.cross(q[2] - q[0], q[3] - q[1])
            a = np.linalg.norm(n)
            if a < 0.02:
                continue
            n = n / a
            u = q[1] - q[0] if np.linalg.norm(q[1] - q[0]) > 1e-4 else q[2] - q[0]
            u = u / np.linalg.norm(u)
            R.append((p, i, q, n, a / 2, (q[0] * (1 - s) + q[3] * s) * (1 - t) + (q[1] * (1 - s) + q[2] * s) * t, u, np.cross(n, u), q.min(0) - 0.05, q.max(0) + 0.05))
        return R
    X = prep(A)
    Y = X if B is None else prep(B)
    for a, x in enumerate(X):
        for b, y in enumerate(Y):
            if (B is None and b <= a) or (x[8] > y[9]).any() or (y[8] > x[9]).any() or abs(x[3] @ y[3]) < 0.9985:
                continue
            g, h = (x, y) if x[4] <= y[4] else (y, x)                             # la plus petite sur la plus grande
            d = g[5] - h[2].mean(0)
            pres = np.abs(d @ h[3]) < ECART
            P = np.stack([g[5] @ h[6], g[5] @ h[7]], 1)
            V = np.stack([h[2] @ h[6], h[2] @ h[7]], 1)
            c = np.ones(len(P), bool)
            sg = None
            for i in range(4):
                e, f = V[i], V[(i + 1) % 4]
                if np.linalg.norm(f - e) < 1e-6:
                    continue
                w = (f[0] - e[0]) * (P[:, 1] - e[1]) - (f[1] - e[1]) * (P[:, 0] - e[0])
                if sg is None:
                    m = V.mean(0)
                    sg = np.sign((f[0] - e[0]) * (m[1] - e[1]) - (f[1] - e[1]) * (m[0] - e[0]))
                c &= w * sg > 1e-3
            aire = (pres & c).mean() * g[4]
            if aire > 0.06:
                out.append((x[0], x[1], y[0], y[1], round(float(aire), 2)))
    return out


def main():
    a = sys.argv[1:]
    racine = Path(a.pop(a.index("--racine") + 1)) if "--racine" in a else lire.EQ
    melange = "--melange" in a
    T = [x for x in a if not x.startswith("--")] or TENUES
    J, n = {t: lire_tenue(t, racine) for t in T}, 0
    for t in T:
        for part, l in J[t].items():
            for x in confondues(l):
                n += 1
                print(f"[controle] {t} {part} : {x[0]} {x[1]} et {x[2]} {x[3]} confondues ({x[4]})")
    if melange:                                                                  # deux pièces de deux tenues différentes, jamais dans la même case
        M = {}
        for t in T:
            for u in T:
                if t == u:
                    continue
                for part in set(J[t]) & set(J[u]):
                    for x in confondues(J[t][part], J[u][part]):
                        if PIECES.index(x[0]) < PIECES.index(x[2]):
                            M[(t, x[0], u, x[2], part)] = M.get((t, x[0], u, x[2], part), 0) + x[4]
        for (t, p, u, q, part), v in sorted(M.items(), key=lambda k: -k[1]):
            if v > 0.4:
                n += 1
                print(f"[controle] mélange {part} : {p} de {t} et {q} de {u} confondues ({v:.2f})")
    print("[controle]", n, "problème(s)")
    return n > 0


if __name__ == "__main__":
    sys.exit(main())
