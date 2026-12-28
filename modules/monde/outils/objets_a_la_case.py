#!/usr/bin/env python3
"""Grands décors (moulin, filet, générateur) ramenés à la taille d'une case dans le menu créatif et l'inventaire (28/12) : le moulin recouvrait tout l'onglet
« Décors de la map ». Écrit seulement display.gui de leur modèle d'objet, d'après la taille de leurs éléments ; le bloc posé ne change pas.

    python modules/monde/outils/objets_a_la_case.py"""
import json
import math
from pathlib import Path

A = Path(__file__).resolve().parents[1] / "src/client/resources/assets/heralisz_utils/models"
OBJETS = ["filet_camouflage", "generateur"] + ["moulin_corps%s_%d" % (u, i) for u in ("", "_use") for i in range(3)]
ROT, CASE = (30, 225, 0), 15.0


def elements(d):
    while not d.get("elements"):
        if "model" in d:                                              # maillage : un bloc = 1
            P = [[16 * float(v) for v in l.split()[1:4]] for l in (A.parent / d["model"].split(":")[1]).read_text(encoding="utf-8").splitlines() if l.startswith("v ")]
            return [{"from": [min(q[i] for q in P) for i in range(3)], "to": [max(q[i] for q in P) for i in range(3)]}]
        d = json.loads((A / (d["parent"].split(":")[1] + ".json")).read_text(encoding="utf-8"))
    return d["elements"]


def tourner(v):
    a, b = math.radians(ROT[0]), math.radians(ROT[1])
    x, y, z = v[0] * math.cos(b) + v[2] * math.sin(b), v[1], -v[0] * math.sin(b) + v[2] * math.cos(b)
    return x, y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)


for n in OBJETS:
    f = A / "item" / (n + ".json")
    d = json.loads(f.read_text(encoding="utf-8"))
    coins = [tourner([e[p[i]][i] - 8 for i in range(3)]) for e in elements(d) for p in [[("from", "to")[k >> i & 1] for i in range(3)] for k in range(8)]]
    lo, hi = [min(c[i] for c in coins) for i in range(3)], [max(c[i] for c in coins) for i in range(3)]
    s = round(CASE / max(hi[0] - lo[0], hi[1] - lo[1]), 4)
    d.setdefault("display", {})["gui"] = {"rotation": list(ROT), "translation": [round(-s * (lo[i] + hi[i]) / 2, 2) for i in range(3)], "scale": [s] * 3}
    f.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(n, "echelle", s, d["display"]["gui"]["translation"])
