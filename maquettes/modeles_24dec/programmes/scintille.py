"""Écart entre l'image du jeu (sans lissage) et l'image idéale (lissée) de la version de près, à 24 et 40 blocs : plus c'est petit, moins ça papillote."""
import sys
from pathlib import Path

import numpy as np

import compare_dix as C
import jeu
import loin_dix as L

N = Path(sys.argv[1])
T = ("vipere", "siberie", "blizzard")
R = {}
for D in (6.0, 4.0, 3.0, 2.5):
    out = Path(f"TRAVAIL/modeles/tmp/fin{D}")
    for t in T:
        L._tenue(t, out, [N], D)
    R[D] = out / "assets/heraliz_armory"
A = (3, 41, 97, 152, 201, 277)
for b in (24.0, 40.0):
    S = {}
    for t in T:
        ref, _ = C.personnage(t, [N, jeu.EQ], False)
        vus = {"aujourd'hui": C.personnage(t, [N, jeu.EQ], True)[0]}
        vus.update({f"finesse {D}": C.personnage(t, [r, N, jeu.EQ], True)[0] for D, r in R.items()})
        for a in A:
            i = np.asarray(C.voir(C.tourner(ref, a), 1.0, b, sur=6, fond=C.FOND)).astype(float)
            m = np.abs(i - np.array(C.FOND, float)).sum(2) > 12
            for k, v in vus.items():
                j = [np.asarray(C.voir(C.tourner(v, a + e), 1.0, b, sur=1, fond=C.FOND)).astype(float) for e in (0, 0.7)]
                S.setdefault(k, []).append((np.abs(i - j[0]).mean(2)[m].mean(), np.abs(j[1] - j[0]).mean(2)[m].mean()))
    print(f"à {b:.0f} blocs :", " | ".join(f"{k} : écart {np.mean([x[0] for x in v]):.1f}, bougé {np.mean([x[1] for x in v]):.1f}" for k, v in S.items()), flush=True)
for D, r in R.items():
    print("finesse", D, [round((r / f"textures/models/armor/{t}.png").stat().st_size / 1024) for t in T], "Ko")
