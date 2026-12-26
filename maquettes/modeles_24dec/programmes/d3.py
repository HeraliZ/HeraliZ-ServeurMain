"""Vue rapide de modèles actuels de n'importe quel mod : d3.py sortie.png [colonnes] espace:nom[@x,y,z,tour][+espace:nom@...] ..."""
import sys
from voir import *

noms = sys.argv[2:]
col = 4
if noms[0].isdigit():
    col = int(noms.pop(0))
c = []
T = (390, 390)
for g in noms:
    M = Maille()
    for k in g.split("+"):
        n, _, p = k.partition("@")
        x, y, z, r = ([float(v) for v in p.split(",")] + [0, 0, 0, 0])[:4] if p else (0, 0, 0, 0)
        q = Maille()
        ns, nom = n.split(":") if ":" in n else ("heraliz_decors", n)
        q.ajouter(L.modele(f"{ns}:block/{nom}"), None, (-8, 0, -8))
        M.ajouter(q, rot("y", r), (x + 8, y, z + 8))
    a, b = M.boite()
    ce = (a + b) / 2
    d = max((b - a).max(), 8)
    fond = decor(-48, 64, -48, 64, sol="minecraft:block/smooth_stone")
    c.append((f"{g[:34]} {len(M)}", vue([fond, M], (ce[0] - d * 0.95, ce[1] + d * 0.55, ce[2] - d * 1.5), ce, T, 44, 3)))
planche(c, col, T, None, None, texte=14).save(sys.argv[1])
