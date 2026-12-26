"""Écriture d'un modèle au format .geo du mod (fr.heraliz.airstrike.client.model.GeoLoader)."""
import numpy as np

from cuire import Atlas


def _rot(r):
    rx, ry, rz = r
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    mx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    my = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    mz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return mz @ my @ mx


F = np.array([-1, -1, 1.0])                          # repère naturel <-> repère des modèles du jeu


def quads(m, loin=False):
    """Par partie : liste de quadrilatères (P naturel 4x3, UV en points 4x2, N 4x3)."""
    d = {nom: [] for nom, _, _ in m.parties}
    for n in m.nappes:
        if loin and not n.loin or n.p.get("porte") and "porte" not in d:
            continue
        for P, N, ij in n.faces(n.tol_loin if loin else n.tol):
            u, v = Atlas.uv(n, ij)
            UV = np.stack([u, v], -1)
            d[n.partie].append((P, UV, N))
            if n.miroir:
                s = [3, 2, 1, 0]
                d[n.partie].append(((P * [-1, 1, 1])[s], UV[s], (N * [-1, 1, 1])[s]))
            if n.double:
                s = [3, 2, 1, 0]
                d[n.partie].append((P[s], UV[s], -N[s]))
                if n.miroir:
                    d[n.partie].append((P * [-1, 1, 1], UV, -N * [-1, 1, 1]))
    return d


def nombre(m, loin=False):
    return {k: len(v) for k, v in quads(m, loin).items()}


def r(v, k=4):
    t = f"{v:.{k}f}".rstrip("0").rstrip(".")
    return "0" if t in ("-0", "") else t


def geo(m, W, H, entete, loin=False, echelle=1.0):
    q = quads(m, loin)
    L = [f"# {x}" for x in entete.split("\n")] + [f"texture {W} {H}"]
    for nom, p in m.passes.items():
        L.append(f"pass {nom} {p}")
    for nom, p in m.points.items():
        L.append(f"point {nom} " + " ".join(r(c * 16 / echelle) for c in p))
    mondes = {}
    for nom, pivot, rot in m.parties:
        haut = nom.rsplit("/", 1)[0] if "/" in nom else None
        Mp, tp = mondes.get(haut, (np.eye(3), np.zeros(3)))
        R = _rot(rot)
        pj = np.asarray(pivot, float) * F * 16 / echelle     # pivot dans le repère du jeu
        loc = Mp.T @ (pj - tp)
        M = Mp @ R
        mondes[nom] = (M, pj)
        L.append(f"part {nom} " + " ".join(r(c) for c in loc) + " " + " ".join(r(c, 5) for c in rot))
        for P, UV, N in q[nom]:
            Pj = (P * F * 16 / echelle - pj) @ M
            Nj = (N * F) @ M
            L.append("quad " + " ".join(" ".join([r(a[0], 3), r(a[1], 3), r(a[2], 3), r(b[0], 2), r(b[1], 2), r(c[0], 3), r(c[1], 3), r(c[2], 3)])
                                        for a, b, c in zip(Pj, UV, Nj)))
    return "\n".join(L) + "\n"
