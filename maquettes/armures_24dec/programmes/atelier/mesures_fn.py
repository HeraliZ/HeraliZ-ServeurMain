"""Mesures lues par le jeu, réutilisables."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from voir import euler
from alleger2 import interieur as interieur_
def mesurer(d, slim):
    out = {}
    noms = set(d.get("parts", {})) | set(d.get("slim_parts", {})) | set(d.get("faces", {}))
    for n in noms:
        cs = d["slim_parts"][n] if slim and n in d.get("slim_parts", {}) else d.get("parts", {}).get(n, []); B, H = [], []
        for c in cs:
            f, s = np.array(c["from"], float), np.array(c["size"], float); P = np.array([f + s * ((k & 1) > 0, (k & 2) > 0, (k & 4) > 0) for k in range(8)])
            if "rotation" in c: o = np.array(c["origin"], float); P = (P - o) @ euler(c["rotation"]).T + o
            B.append(P)
            if "rotation" not in c and "group" not in c and s[1] >= 6: H.append(P)
        for q in d.get("faces", {}).get(n, []): B.append(np.array(q["v"], float).reshape(4, 3))
        g = lambda X: None if not X else np.round(np.r_[np.vstack(X).min(0), np.vstack(X).max(0)], 3)
        out[n] = (g(B), g(H))
    return out
