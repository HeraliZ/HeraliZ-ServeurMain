"""Trous dans l'eau, relus dans les vraies régions : une colonne d'air à ciel ouvert contre un mur d'eau de deux blocs ou plus. Au premier bloc changé, l'eau s'y déverserait (24/12 : 47 sur l'île).

    python controle_eau.py <dossier qui contient region/> [poses.json]

Appelé par jeu.py --apres-regions. Les marches de rivière d'un bloc ne comptent pas ; un endroit contre un bâtiment (cale sèche, barrage…) est dit à part, avec son nom."""
import json
import multiprocessing as mp
import os
import re
import sys
from pathlib import Path

import numpy as np

BAS, HAUT = 16, 143                                                 # eau la plus basse et la plus haute de l'île, avec de la marge
VIDE = ("minecraft:air", "minecraft:cave_air", "minecraft:void_air")
PLEINE = re.compile(r"minecraft:(water|seagrass|tall_seagrass|kelp|kelp_plant|bubble_column)\b|.*waterlogged=true")
_CM = None


def _region(a):
    f, x0, z0 = a
    N = HAUT - BAS + 1
    decor = np.zeros((N, 512, 512), bool)
    eau = np.zeros((N, 512, 512), bool)
    air = np.ones((N, 512, 512), bool)
    for k, data in _CM.chunks_region(f):
        c = _CM.lire_chunk(data)
        i, j = (k % 32) * 16, (k // 32) * 16
        for s in c["sections"]:
            b = s["Y"] * 16 - BAS
            if not 0 <= b < N or not len(s["pal"]):
                continue
            e = np.array([bool(PLEINE.match(n)) for n in s["pal"]])
            v = np.array([n.split("[")[0] in VIDE for n in s["pal"]])
            if v.all():
                continue
            q = _CM.indices(s["data"], len(s["pal"]), 4096, 4).reshape(16, 16, 16) if s["data"] is not None and len(s["pal"]) > 1 else np.zeros((16, 16, 16), int)
            eau[b:b + 16, j:j + 16, i:i + 16] = e[q]
            air[b:b + 16, j:j + 16, i:i + 16] = v[q]
            d = np.array([n.startswith("heraliz_decors:eau_decor") for n in s["pal"]])
            if d.any():
                decor[b:b + 16, j:j + 16, i:i + 16] = d[q]
    # eau de décor (cube d'eau d'un bloc : aquariums) : un côté ou le dessus à l'air libre hors d'un bassin, un joueur à terre s'y noie
    libre = []
    for y, z, x in np.argwhere(decor).tolist():
        if any(0 <= z + a < 512 and 0 <= x + b < 512 and air[y, z + a, x + b] for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))):
            libre.append((x0 + x, z0 + z, y + BAS, 0))
    ciel = np.logical_and.accumulate(air[::-1], 0)[::-1]              # rien au-dessus
    m = np.zeros(eau.shape, bool)
    m[:, 1:] |= eau[:, :-1]
    m[:, :-1] |= eau[:, 1:]
    m[:, :, 1:] |= eau[:, :, :-1]
    m[:, :, :-1] |= eau[:, :, 1:]
    m &= ciel
    h = m.sum(0)
    return libre + [(x0 + int(x), z0 + int(z), int(np.flatnonzero(m[:, z, x]).max()) + BAS, int(h[z, x])) for z, x in np.argwhere(h >= 2)]


def murs_d_eau(cm, monde, poses=(), fils=None):
    global _CM
    _CM = cm
    L = []
    for f in sorted((Path(monde) / "region").glob("r.*.mca")):
        x, z = map(int, f.name.split(".")[1:3])
        if -5 <= x < 5 and -5 <= z < 5:
            L.append((f, x * 512, z * 512))
    with mp.get_context("fork").Pool(fils or min(3, os.cpu_count() or 1)) as p:
        P = [q for l in p.imap_unordered(_region, L) for q in l]
    cubes = sorted(q for q in P if q[3] == 0)
    P = [q for q in P if q[3]]
    # un endroit = des colonnes à moins de 5 blocs
    reste, groupes = {(x, z): (y, h) for x, z, y, h in P}, []
    while reste:
        k = next(iter(reste))
        file, g = [k], [(k, reste.pop(k))]
        while file:
            x, z = file.pop()
            for a in range(-4, 5):
                for b in range(-4, 5):
                    q = reste.pop((x + a, z + b), None)
                    if q:
                        file.append((x + a, z + b))
                        g.append(((x + a, z + b), q))
        groupes.append(g)
    def bati(g):
        xs, zs = [p[0][0] for p in g], [p[0][1] for p in g]
        for p in poses:
            l, _, d = p["taille"][:3]
            if l and p["x"] - 1 <= sum(xs) / len(xs) <= p["x"] + l and p["z"] - 1 <= sum(zs) / len(zs) <= p["z"] + d:
                return p["nom"]
        return ""
    groupes.sort(key=lambda g: (-max(q[1][1] for q in g), -len(g)))
    seuls = [g for g in groupes if not bati(g)]
    r = ["", "Trous dans l'eau (colonne d'air ouverte contre au moins 2 blocs d'eau) : %d en pleine nature, %d dans l'emprise d'un bâtiment" % (len(seuls), len(groupes) - len(seuls))]
    for g in groupes[:40]:
        xs, zs = [p[0][0] for p in g], [p[0][1] for p in g]
        r.append("- x %d à %d, z %d à %d : surface y %d, mur de %d, %d colonnes%s" % (min(xs), max(xs), min(zs), max(zs), max(p[1][0] for p in g), max(p[1][1] for p in g), len(g), " (%s)" % bati(g) if bati(g) else ""))
    r.append("Eau de décor hors d'un bassin fermé (cube d'eau où l'on se noie) : %d%s" % (len(cubes), " : " + ", ".join("%d %d %d" % (x, y, z) for x, z, y, _ in cubes[:20]) if cubes else ""))
    return r


if __name__ == "__main__":
    for d in (Path(__file__).resolve().parents[1], Path(os.environ.get("HERALIZ_DEPOT", "/home/user/HeraliZ-ServeurMain")) / "outils"):
        if (d / "carte_monde.py").exists():
            sys.path.insert(0, str(d))
            break
    import carte_monde
    print("\n".join(murs_d_eau(carte_monde, sys.argv[1], json.load(open(sys.argv[2])) if len(sys.argv) > 2 else ())))
