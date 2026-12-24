"""Où partent les faces : par pièce, par famille de nom, avec l'épaisseur la plus fine."""
import json, re, collections, sys
from pathlib import Path
L = Path('TRAVAIL/armures/dix/livraison/assets/heraliz_armory'); A = Path('DEPOT/modules/equipement/src/client/resources/assets/heraliz_armory')
for n, p in [x.split("/") for x in sys.argv[1].split(",")]:
    f = L / f"armor/{n}/{p}.json"; f = f if f.exists() else A / f"armor/{n}/{p}.json"; d = json.loads(f.read_text()); S = collections.OrderedDict()
    for part, cs in d.get("parts", {}).items():
        for c in cs: m = re.sub(r"\d+", "", c.get("name", "?")); m = re.sub(r"_(d|g|m|a|b)(?=_|$)", "", m).strip("_"); s = S.setdefault(m, [0, 0, 9, 0]); s[0] += len(c["faces"]); s[1] += 1; s[2] = min(s[2], min(c["size"])); s[3] += len(c["faces"]) if c.get("detail") else 0
    for part, fs in d.get("faces", {}).items():
        for q in fs: m = re.sub(r"\d+", "", q.get("name") or "?"); s = S.setdefault("~" + m, [0, 0, 0, 0]); s[0] += 1; s[1] += 1; s[3] += bool(q.get("detail"))
    print(f"{n}/{p} : {sum(s[0] for s in S.values())} |", ", ".join(f"{m} {s[0]}f/{s[1]} ép{s[2]:.2f}{' det' if s[3] == s[0] else ''}" for m, s in sorted(S.items(), key=lambda x: -x[1][0])))
