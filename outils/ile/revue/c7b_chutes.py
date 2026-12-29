"""Contrôle 7, complément : blocs qui tombent (gravier, sable) et couches de sol posés sur de l'air, bâtiments compris.
Dans le jeu, un gravier ou un sable sans appui tombe à la première mise à jour d'un bloc voisin (un joueur qui pose ou casse à côté, une porte, de l'eau).
Lit cache/eau_air.npz (écrit par c7_terrain.py) -> sorties/c7_chutes.json

  python3 -I c7b_chutes.py
"""
import json
import os
import sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun as C  # noqa: E402
import lecteur as L  # noqa: E402

TOMBE = ("minecraft:gravel", "minecraft:sand", "minecraft:red_sand")


def main():
    d = np.load(L.CACHE / "eau_air.npz")
    cx, cy, cz = d["cx"], d["cy"], d["cz"]
    Ct = C.Carte(garde=4)
    ordre = np.lexsort((cx, cz >> 9, cx >> 9))
    par = defaultdict(list)                                    # (bloc, lieu, bâtiment) -> cases
    for i in ordre.tolist():
        x, y, z = int(cx[i]), int(cy[i]), int(cz[i])
        b = Ct.M.bloc(x, y, z).split("[")[0]
        p = Ct.pose(x, z, 0, y)
        par[(b, Ct.lieu(x, z), p["nom"] if p else "")].append((x, y, z))
    compte = Counter()
    defauts = []
    for (b, l, bat), cases in sorted(par.items(), key=lambda e: -len(e[1])):
        tombe = b in TOMBE
        compte[("tombe" if tombe else "couche") + "|" + b.split(":")[1]] += len(cases)
        if not tombe and (len(cases) < 6 or not bat):               # les couches hors bâtiment sont déjà dans c7_terrain.py
            continue
        # un constat par amas de cases voisines
        reste = set(cases)
        while reste:
            g = [reste.pop()]
            f = list(g)
            while f:
                x, y, z = f.pop()
                for v in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z), (x, y - 1, z)):
                    if v in reste:
                        reste.discard(v)
                        g.append(v)
                        f.append(v)
            if tombe and len(g) < 2 or not tombe and len(g) < 6:
                continue
            x, y, z = sorted(g)[len(g) // 2]
            vide = 0
            while vide < 40 and Ct.M.bloc(x, y - 1 - vide, z).split("[")[0] in ("minecraft:air", "minecraft:cave_air"):
                vide += 1
            defauts.append(dict(controle=7, type="gravier ou sable posé sur du vide (il tombera)" if tombe else "couche de sol posée sur du vide",
                                gravite=("grave" if len(g) >= 6 else "moyen") if tombe else "leger", lieu=l, x=x, y=y, z=z, batiment=bat,
                                detail="%d case(s) de %s sans rien dessous (%d bloc(s) de vide)" % (len(g), b.split(":")[1], vide), n=len(g)))
    out = dict(compte=dict(compte), par_batiment={"%s|%s|%s" % k: len(v) for k, v in sorted(par.items(), key=lambda e: -len(e[1])) if k[0] in TOMBE}, defauts=defauts)
    json.dump(out, open(C.SORTIE / "c7_chutes.json", "w"), ensure_ascii=False, indent=0)
    print(compte.most_common())
    print(list(out["par_batiment"].items())[:30])
    print(len(defauts), Counter((e["type"], e["gravite"]) for e in defauts))
    for e in sorted(defauts, key=lambda e: -e["n"])[:25]:
        print("  ", e["gravite"], e["lieu"], e["x"], e["y"], e["z"], e["batiment"], e["detail"])


if __name__ == "__main__":
    main()
