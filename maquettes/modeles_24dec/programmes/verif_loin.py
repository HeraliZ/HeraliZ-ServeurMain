"""Contrôle de la livraison des versions lointaines : rien de ce qui existe n'a changé de près, aucune image utile écrasée, tout est lisible par le jeu.
python3 verif_loin.py <dossier livré> [dossiers sources, le premier gagne]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import jeu
from loin_dix import FACES6, occupe

VUS = {"head": {"head"}, "chest": {"body", "right_arm", "left_arm"}, "legs": {"body", "right_leg", "left_leg"}, "feet": {"right_leg", "left_leg"}}
D = Path(sys.argv[1]) / "assets/heraliz_armory"
S = [Path(p) for p in sys.argv[2:]] + [jeu.EQ]
src = lambda rel: next(s / rel for s in S if (s / rel).exists())
pb, lignes = [], []
SANS = ("rescape", "woodland")
for t in sorted(p.name for p in (D / "armor").iterdir()):
    av = ap = 0
    J = []
    for f in sorted((D / f"armor/{t}").glob("*.json")):
        n, a = json.loads(f.read_text()), json.loads(src(f"armor/{t}/{f.name}").read_text())
        J.append((a, n))
        for k in set(a) | set(n):
            if k not in ("parts", "slim_parts", "faces", "loin_de") and a.get(k) != n.get(k):
                pb.append(f"{t}/{f.name} : {k} a changé")
        for bloc in ("parts", "slim_parts"):
            for part in set(a.get(bloc) or {}) | set(n.get(bloc) or {}):
                x, y = (a.get(bloc) or {}).get(part, []), (n.get(bloc) or {}).get(part, [])
                if [{k: v for k, v in c.items() if k not in ("detail", "petit")} for c in x] != [{k: v for k, v in c.items() if k not in ("detail", "petit")} for c in y]:
                    pb.append(f"{t}/{f.name} : {bloc}.{part} a changé")
                if t not in SANS and [bool(c.get("detail")) for c in x] != [bool(c.get("petit")) for c in y]:
                    pb.append(f"{t}/{f.name} : {bloc}.{part} : ancien « detail » perdu")
                if t in SANS:
                    continue
                if not all(c.get("detail") for c in y):
                    pb.append(f"{t}/{f.name} : {bloc}.{part} reste dessiné de loin")
                if bloc == "parts":
                    av += sum(len(c.get("faces", FACES6)) for c in x if not c.get("detail"))
        for part in set(a.get("faces") or {}) | set(n.get("faces") or {}):
            x, y = (a.get("faces") or {}).get(part, []), (n.get("faces") or {}).get(part, [])
            pres, loin = [q for q in y if not q.get("loin")], [q for q in y if q.get("loin")]
            if [{k: v for k, v in q.items() if k not in ("detail", "petit")} for q in x] != [{k: v for k, v in q.items() if k not in ("detail", "petit")} for q in pres]:
                pb.append(f"{t}/{f.name} : faces.{part} a changé de près")
            av += sum(1 for q in x if not q.get("detail"))
            ap += len(loin)
            if loin and f.stem in VUS and part not in VUS[f.stem]:
                pb.append(f"{t}/{f.name} : {len(loin)} faces lointaines dans {part}, jamais dessiné")
            for q in loin:
                u, m = np.array(q["uv"]).reshape(4, 2) / n["texture_size"], np.linalg.norm(np.array(q["n"]).reshape(4, 3), axis=1)
                if u.min() < 0 or u.max() > 1 or (abs(m - 1) > 0.02).any() or len(q["v"]) != 12 or q.get("detail"):
                    pb.append(f"{t}/{f.name} : face lointaine fausse")
    ko = [0, 0]
    for tex in {a["texture"] for a, _ in J}:
        r = tex.split(":")[1]
        i0 = np.asarray(Image.open(src(r)).convert("RGBA"))
        i1 = np.asarray(Image.open(D / r).convert("RGBA")) if (D / r).exists() else i0
        ko[0] += src(r).stat().st_size
        if not (D / r).exists():
            i1 = i0
            continue
        ko[1] += (D / r).stat().st_size
        if i0.shape != i1.shape:
            pb.append(f"{t} : taille d'image changée")
            continue
        occ = i0[..., 3] > 0
        H, W = occ.shape
        for a, _ in J:
            if a["texture"] == tex:
                o = occupe([a], np.zeros_like(i0))
                e = o[1:-1, 1:-1] & o[:-2, 1:-1] & o[2:, 1:-1] & o[1:-1, :-2] & o[1:-1, 2:]
                occ[1:-1, 1:-1] |= e
        c = (i0 != i1).any(2) & occ
        if c.any():
            pb.append(f"{t} : {int(c.sum())} pixels déjà utilisés ont changé")
    lignes.append((t, av, ap, i1.shape[1], i1.shape[0], ko[0] // 1024, ko[1] // 1024))
print("tenue        loin avant  loin après   image        Ko avant  Ko après")
for t, a, b, w, h, k0, k1 in lignes:
    print(f"{t:12s} {a:9d} {b:11d}   {w} x {h} {k0:9d} {k1:9d}")
print("total", sum(l[1] for l in lignes), "->", sum(l[2] for l in lignes), f"({1 - sum(l[2] for l in lignes) / sum(l[1] for l in lignes):.0%} de moins) ; problèmes : {len(pb)}")
for p in pb[:20]:
    print("  ", p)
