"""Bras fins : mêmes pavés et mêmes faces gardées que les bras larges."""
import json
from pathlib import Path
L = Path('TRAVAIL/armures/dix/livraison/assets/heraliz_armory/armor'); n = k = 0
for f in sorted(L.rglob("*.json")):
    d = json.loads(f.read_text())
    for p, cs in d.get("slim_parts", {}).items():
        w = d["parts"].get(p, []); a = [(str(c.get("name")).replace("_slim", ""), sorted(c["faces"])) for c in cs]; b = [(str(c.get("name")).replace("_slim", ""), sorted(c["faces"])) for c in w]; n += 1
        if a != b: k += 1; print(f.parent.name, f.stem, p, "larges", b, "fins", a)
print(n, "bras fins contrôlés,", k, "différents")
