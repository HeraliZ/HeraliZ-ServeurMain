"""Écrit un .geo d'airstrike (GeoLoader) à partir d'un objet à facettes : tout en lignes « quad », repère du fichier = (-x, -y, z)."""
import numpy as np


def texte_geo(ob, uv, cote):
    W, H = cote
    L = ["# Géométrie airstrike : écrite par l'atelier des modèles (24/12), ne pas retoucher à la main", f"texture {W} {H}"]
    L += [f"pass {n} {p}" for n, p in ob.passes.items()]
    pivots = {n: np.array(p, float) for n, p in ob.os_geo}
    par_os = {}
    for f in ob.facettes:
        if not f.cache:
            par_os.setdefault(f.os, []).append(f)
    inconnus = set(par_os) - set(pivots)
    if inconnus:
        raise SystemExit(f"os inconnus {inconnus}")
    n = 0
    g = lambda v: f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) > 5e-4 else "0"
    for nom, piv in pivots.items():
        parent = pivots[nom.rsplit("/", 1)[0]] if "/" in nom else np.zeros(3)
        q = (piv - parent) * (-1, -1, 1)
        L.append(f"part {nom} {g(q[0])} {g(q[1])} {g(q[2])} 0 0 0")
        for f in par_os.get(nom, []):
            t = []
            ns = f.normales if f.normales is not None else [f.n] * 4
            for p, c, nv in zip(f.p, uv[f.nom], ns):
                a = (np.array(p) - piv) * (-1, -1, 1)
                b = np.array(nv, float) * (-1, -1, 1)
                b = b / max(np.linalg.norm(b), 1e-9)
                t += [g(v) for v in a] + [g(v) for v in c] + [g(v) for v in b]
            L.append("quad " + " ".join(t))
            n += 1
    return "\n".join(L) + "\n", n
