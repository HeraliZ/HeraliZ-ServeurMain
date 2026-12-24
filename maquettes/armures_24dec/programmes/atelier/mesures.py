"""Mesures que le jeu lit dans les modèles (ArmorModels.measure, vestInner) : identiques avant et après l'allègement ?"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from voir import euler
from alleger2 import interieur
A = Path('TRAVAIL/armures/avant_repo/modules/equipement/src/client/resources/assets/heraliz_armory'); L = Path('TRAVAIL/armures/dix/livraison/assets/heraliz_armory'); S = Path('TRAVAIL/armures/dix/assets/heraliz_armory')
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
n_ok = 0; pb = []
for f in sorted((L / "armor").rglob("*.json")):
    r = f.relative_to(L); av = A / r if (A / r).exists() else S / r; a, b = json.loads(av.read_text()), json.loads(f.read_text())
    for slim in (False, True):
        x, y = mesurer(a, slim), mesurer(b, slim)
        for p in x:
            for i, nom in enumerate(("boîte", "base")):
                u, v = x[p][i], y.get(p, (None, None))[i]
                if (u is None) != (v is None) or (u is not None and np.abs(u - v).max() > .002): pb.append((str(r), "fin" if slim else "large", p, nom, None if u is None else u.tolist(), None if v is None else v.tolist()))
                else: n_ok += 1
    if f.stem == "vest" and max(abs(p - q) for p, q in zip(interieur(a), interieur(b))) > .002: pb.append((str(r), "intérieur du gilet", interieur(a), interieur(b)))
print("mesures identiques :", n_ok, "| différentes :", len(pb)); [print("  ", *p) for p in pb]
