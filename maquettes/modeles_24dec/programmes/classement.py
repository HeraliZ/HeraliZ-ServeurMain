#!/usr/bin/env python3
"""Poids sur la carte (nombre posé x faces du modèle), avec mes modèles neufs : ce qui reste à refaire."""
import json
from pathlib import Path

import controle_obj as co

S = Path("TRAVAIL/b14_fps_client/carte")
R = Path("DEPOT")
N = R / "maquettes/modeles_24dec/assets"
blocs = json.loads((S / "blocs.json").read_text())
NS = {}
for d in (R / "modules").glob("*/src/*/resources/assets/*"):
    NS.setdefault(d.name, []).append(d)


def fichier(ns, rel, neuf):
    if neuf and (N / ns / rel).exists():
        return N / ns / rel
    for d in NS.get(ns, []):
        if (d / rel).exists():
            return d / rel
    return None


memo = {}


def faces(m, neuf):
    if (m, neuf) in memo:
        return memo[m, neuf]
    ns, _, p = m.rpartition(":")
    ns = ns or "minecraft"
    f = fichier(ns, f"models/{p}.json", neuf)
    n = None
    if f:
        d = json.loads(f.read_text(encoding="utf-8-sig"))
        if "elements" in d:
            n = sum(len(e["faces"]) for e in d["elements"])
        elif d.get("loader", "").endswith("obj"):
            o = d["model"].split(":")[1]
            g = fichier(ns, o, neuf)
            n = sum(l.startswith("f ") for l in g.read_text().splitlines()) if g else None
        elif "parent" in d:
            n = faces(d["parent"], neuf)
    memo[m, neuf] = n
    return n


def bloc(b, neuf):
    ns, n = b.split(":")
    f = fichier(ns, f"blockstates/{n}.json", neuf)
    if not f:
        return None
    d = json.loads(f.read_text(encoding="utf-8-sig"))
    v = []
    if "variants" in d:
        for k in d["variants"].values():
            k = k if isinstance(k, list) else [k]
            q = [faces(x["model"], neuf) for x in k]
            v += [x for x in q if x is not None]
        return sum(v) / len(v) if v else None
    s = 0
    for p in d.get("multipart", []):
        a = p["apply"]
        a = a if isinstance(a, list) else [a]
        x = faces(a[0]["model"], neuf)
        s += (x or 0) * (0.5 if p.get("when") else 1)
    return s


if __name__ == "__main__":
    import sys
    L, avant, apres = [], 0, 0
    for b, n in blocs.items():
        if b.split(":")[0] not in ("heraliz_decors", "heralisz_utils", "heraliz_extraction", "airstrike", "heralisz_bunker", "heraliz_quetes"):
            continue
        a, c = bloc(b, False), bloc(b, True)
        if a is None:
            continue
        avant += n * a
        apres += n * (c if c is not None else a)
        L.append((n * (c if c is not None else a), n, a, c, b))
    print(f"total décors : {avant:,.0f} -> {apres:,.0f} faces")
    for t, n, a, c, b in sorted(L, reverse=True)[:int(sys.argv[1]) if len(sys.argv) > 1 else 90]:
        print(f"{t:10,.0f}  {n:7d} posés  {a:6.1f} {'-> %.1f' % c if c != a else '':10s} {b}")
