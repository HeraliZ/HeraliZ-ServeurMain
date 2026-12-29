"""Compte de chaque bloc du monde (cache/histo.json : nom avec états -> nombre) et liste par famille."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
import numpy as np
import lecteur as L
M = L.Monde(garde=1)
tot = np.zeros(len(L.NOMS), np.int64)
for rx, rz in L.regions():
    W = M.region(rx, rz)
    tot += np.bincount(W.ravel(), minlength=len(L.NOMS))[:len(L.NOMS)]
json.dump({L.NOMS[i]: int(tot[i]) for i in np.flatnonzero(tot)}, open(L.CACHE / "histo.json", "w"))
b = Counter()
for i in np.flatnonzero(tot):
    b[L.BASE[i]] += int(tot[i])
json.dump(dict(b.most_common()), open(L.CACHE / "histo_base.json", "w"), indent=0)
print(len(b), "blocs différents")
