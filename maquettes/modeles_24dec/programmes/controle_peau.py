"""Peau visible sous une tenue : on part de la surface du corps du joueur vers le dehors ; si le rayon ne rencontre aucune pièce, la peau se voit.   python3 controle_peau.py <actuelle|nouvelle> [tenue]"""
import sys

import numpy as np

import jeu
from fiche_source import source

CORPS = {"right_arm": ((4, 12, -2), (8, 24, 2)), "left_arm": ((-8, 12, -2), (-4, 24, 2)), "right_leg": ((-0.1, 0, -2), (3.9, 12, 2)), "left_leg": ((-3.9, 0, -2), (0.1, 12, 2)), "body": ((-4, 12, -2), (4, 24, 2))}


def touche(o, d, T):
    """Le rayon o + t d coupe-t-il un triangle, pour t de -0.01 à 6 ?"""
    a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    h = np.cross(d, e2)
    k = (e1 * h).sum(1)
    ok = np.abs(k) > 1e-9
    f = np.where(ok, 1 / np.where(ok, k, 1), 0)
    s = o - a
    u = f * (s * h).sum(1)
    q = np.cross(s, e1)
    v = f * (q @ d)
    t = f * (e2 * q).sum(1)
    return bool((ok & (u > -1e-4) & (v > -1e-4) & (u + v < 1 + 1e-4) & (t > -0.01) & (t < 6)).any())


def controle(version, tenue, pieces=("chest", "vest", "hands", "legs", "knees", "feet")):
    par = {}
    for p in pieces:
        f, r = source(version, tenue, p)
        if f.exists():
            for k, l in jeu.piece(f, r)[0].items():
                for q, _ in l:
                    par.setdefault(k, []).extend([q[[0, 1, 2]], q[[0, 2, 3]]])
    mal = 0
    for k, (a, b) in CORPS.items():
        T = np.array(par.get(k, np.zeros((0, 3, 3))))
        T2 = np.array(par.get("body", [])) if k != "body" else None
        a, b = np.array(a, float), np.array(b, float)
        trous = {}
        for y in np.arange(a[1] + 0.25, b[1] - (0.5 if k == "body" else 0), 0.5):
            for cx, cz, d in ((1, -1, "coin avant dehors"), (1, 1, "coin arrière dehors"), (1, 0, "dehors"), (0, -1, "devant"), (0, 1, "derrière")):
                m = 1 if k.startswith("right") or k == "body" else -1
                x = (b[0] if m > 0 else a[0]) if cx else (a[0] + b[0]) / 2
                o = np.array([x, y, {-1: a[2], 1: b[2], 0: 0}[cz]], float)
                v = np.array([m * cx, 0, cz], float)
                v /= np.linalg.norm(v)
                if not len(T) or not touche(o, v, T):
                    trous.setdefault(d, []).append(round(float(y), 2))
        for d, l in trous.items():
            print(f"  {k} {d} : y {l[0]} à {l[-1]} ({len(l)})")
            mal += len(l)
    print(version, tenue, "points de peau visibles :", mal)


if __name__ == "__main__":
    controle(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "vipere")
