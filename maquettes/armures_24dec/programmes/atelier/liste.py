"""Fichiers de la livraison commune qui diffèrent du dépôt, groupés."""
import sys, collections
from pathlib import Path
F = Path(sys.argv[1]); R = Path('DEPOT/modules/equipement/src/client/resources/assets/heraliz_armory'); C = collections.OrderedDict(); neuf = 0; pareil = 0
for f in sorted(p for p in F.rglob('*') if p.is_file()):
    r = f.relative_to(F); q = R / r
    if q.exists() and q.read_bytes() == f.read_bytes(): pareil += 1; continue
    neuf += not q.exists(); C.setdefault(str(r.parent), []).append(r.name)
for d, l in C.items(): print(f'{d} : {len(l)} ({", ".join(x.rsplit(".", 1)[0] for x in l)})')
print(sum(map(len, C.values())), 'fichiers changés dont', neuf, 'nouveaux ;', pareil, 'déjà identiques')
