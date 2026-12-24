#!/usr/bin/env python3
"""Aperçus des tenues, avec la lumière et la peau du jeu : debout sous cinq angles, puis en visant, en courant et tête baissée.

    python modules/equipement/outils/tenues/apercu.py SORTIE.png tenue [tenue ...]"""
import importlib
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lire  # noqa: E402
from icones import pose  # noqa: E402
from mannequin import corps, tete  # noqa: E402
from rendu import image  # noqa: E402

FOND = (143, 164, 190)
VISER = {"head": (-3, -11, 0), "right_arm": (80, 6, 0), "left_arm": (80, -57, 0), "right_leg": (-28, 0, 0), "left_leg": (28, 0, 0)}
COURIR = {"right_arm": (-48, 0, 4), "left_arm": (48, 0, -4), "right_leg": (45, 0, 0), "left_leg": (-45, 0, 0)}
BAISSE = {"head": (25, 0, 0), "right_arm": (10, 0, 8), "left_arm": (-10, 0, -8)}
VUES = [({}, 0), ({}, 35), ({}, 90), ({}, 180), ({}, 215), (VISER, 25), (VISER, 205), (COURIR, 60), (BAISSE, 40)]
PARTIES = ["body"] * 6 + ["right_arm"] * 6 + ["left_arm"] * 6 + ["right_leg"] * 6 + ["left_leg"] * 6


def rang(t, i=0, l=290, h=520):
    o = importlib.import_module(t).tenue(8)
    Q = o.quads()
    n = {}
    for it in o.items:
        n[it] = n.get(it, 0) + 1
    print(f"[apercu] {t} : {len(Q)} faces {n}, image {o.image.shape[1]} x {o.image.shape[0]}", flush=True)
    im, out = Image.fromarray(o.image), Image.new("RGB", (l * len(VUES), h))
    (tq, ti), (cq, ci) = tete(i), corps(i)
    for x, (P, a) in enumerate(VUES):
        C = [([(*pose(q, m, "head", P), u) for q, m, u in tq], ti), ([(*pose(q, m, k, P), u) for (q, m, u), k in zip(cq, PARTIES)], ci), ([(*pose(q, m, k, P), u) for q, m, u, _, k in Q], im)]
        out.paste(image(C, l, h, (0, 17.2, 0), 38, yaw=a, pitch=7, fond=FOND), (l * x, 0))
    return out


if __name__ == "__main__":
    R = [rang(t, k % 2) for k, t in enumerate(sys.argv[2:])]
    o = Image.new("RGB", (R[0].width, sum(r.height for r in R)))
    for k, r in enumerate(R):
        o.paste(r, (0, k * r.height))
    o.save(sys.argv[1])
