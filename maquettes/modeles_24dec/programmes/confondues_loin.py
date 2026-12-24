"""Faces lointaines confondues (même plan, même sens, surfaces qui se recouvrent) : elles clignoteraient.   python3 confondues_loin.py <dossier armor/>"""
import json
import sys
from pathlib import Path

import numpy as np

D = Path(sys.argv[1])
tot = 0
for t in sorted(p for p in D.iterdir() if p.is_dir()):
    par = {}
    for f in sorted(t.glob("*.json")):
        for part, l in (json.loads(f.read_text()).get("faces") or {}).items():
            for q in l:
                if q.get("loin"):
                    v, n = np.array(q["v"]).reshape(4, 3), np.array(q["n"]).reshape(4, 3)[0]
                    k = int(np.argmax(np.abs(n)))
                    e = np.delete(v, k, 1)
                    droit = ((np.abs(e - e.min(0)) < 1e-3) | (np.abs(e - e.max(0)) < 1e-3)).all() and len({tuple(x) for x in np.round(e, 3)}) == 4
                    if abs(n[k]) > 0.999 and np.ptp(v[:, k]) < 0.01 and droit:           # face droite, rectangle
                        o = [i for i in range(3) if i != k]
                        par.setdefault((part, k, n[k] > 0), []).append((v[0, k], v[:, o].min(0), v[:, o].max(0), f.stem))
    mal = []
    for (part, k, s), l in par.items():
        for i in range(len(l)):
            for j in range(i + 1, len(l)):
                a, b = l[i], l[j]
                c = np.minimum(a[2], b[2]) - np.maximum(a[1], b[1])
                if abs(a[0] - b[0]) < 0.03 and (c > 0.05).all() and c[0] * c[1] > 0.25:
                    mal.append((part, a[3], b[3], "xyz"[k], round(float(a[0]), 2), round(float(b[0]), 2), round(float(c[0] * c[1]), 1)))
    tot += len(mal)
    if mal:
        print(t.name, len(mal), mal[:6])
print("faces lointaines confondues :", tot)
