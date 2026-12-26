"""Quelles faces l'allègement enlève, dans les gros morceaux ?"""
from alleger2 import *
import alleger2 as A2, sys
for n, p in [x.split("/") for x in sys.argv[1].split(",")]:
    d = json.loads((AVANT / f"armor/{n}/{p}.json").read_text()); d["_piece"] = p; F_, t, v = par_membre(d); e = alleger(d); a = []
    for j, (g, part, i, nom, q) in enumerate(F_):
        if g != "p": continue
        c = d["parts"][part][i]
        if min(c["size"]) > MINCE_ and 0 < A2.FR[j] < A2.CACHE: a.append(f"{part}:{c.get('name')}.{nom} {A2.FR[j]:.0f}")
    x, y, im = ecart(d, e, n, p); print(f"{n}/{p} {compter_(d)}/{compter_(d, True)} -> {compter_(e)}/{compter_(e, True)}, écart {x:.2f} pire {y:.2f} % ; gros morceaux retirés : {len(a)} {a[:6]}", flush=True)
