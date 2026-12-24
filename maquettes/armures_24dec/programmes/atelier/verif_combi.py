"""Combinaisons ajoutées par l'autre relecteur : faces de près identiques à celles du dépôt, images jamais retouchées sur du peint."""
import json, sys
sys.argv = ["x", "DEPOT/maquettes/armures_24dec/loin/assets/heraliz_armory"]
from pathlib import Path
import numpy as np
from PIL import Image
F = Path(sys.argv[1]); R = Path('DEPOT/modules/equipement/src/client/resources/assets/heraliz_armory'); src = open('verif_commune.py').read(); i, j = src.index("FAC = "), src.index("sys.path.insert"); exec(src[i:j]); pb = 0
for f in sorted(F.glob('armor/*/suit.json')):
    x, y = json.loads(f.read_text()), json.loads((R / f.relative_to(F)).read_text())
    for c in ('parts', 'slim_parts', 'faces'): 
        if pres(x, c) != pres(y, c) or petit(x, c) != petit(y, c): pb += 1; print('DIFFÉRENT', f.parent.name, c)
    ex = {k for k in set(x) | set(y) if k not in ('parts', 'slim_parts', 'faces') and x.get(k) != y.get(k)}; t = x['texture'].split(':')[1]; a, b = (np.asarray(Image.open(r / t).convert('RGBA')) for r in (R, F)); m = int(((a != b).any(2) & (a[..., 3] > 0)).sum()) if a.shape == b.shape else -1; pb += m != 0
    print(f"{f.parent.name:20s} près {compter(y, False)} -> {compter(x, False)}, loin {compter(y, True)} -> {compter(x, True)}, clés en plus {ex or '-'}, points peints modifiés {m}")
print("PROBLÈMES :", pb)
