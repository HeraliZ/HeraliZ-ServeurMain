#!/usr/bin/env python3
"""Images de blocs et d'objets que plus rien ne cite (modèles, états, particules, atlas, .mtl, packs, sources Java et scripts Python du dépôt)."""
import re
from collections import defaultdict
from pathlib import Path

from PIL import Image

R = Path("DEPOT")
N = R / "maquettes/modeles_24dec/assets"
neufs = {p.relative_to(N).as_posix() for p in N.rglob("*") if p.is_file()}
mots = set()
sep = re.compile(r"[^A-Za-z0-9_.\-]+")
java = []
for d in list((R / "modules").glob("*/src/*/resources")):
    for f in d.rglob("*"):
        if f.suffix in (".json", ".mtl", ".mcmeta", ".txt", ".properties", ".toml", ".geo", ".cfg") and "/lang/" not in f.as_posix():
            k = "/".join(f.relative_to(d).parts[1:])
            if k in neufs:
                continue
            mots |= set(sep.split(f.read_text(encoding="utf-8-sig", errors="ignore")))
for k in neufs:
    if k.endswith((".json", ".mtl")):
        mots |= set(sep.split((N / k).read_text(encoding="utf-8")))
for f in (R / "modules").glob("*/src/**/*.java"):
    t = f.read_text(errors="ignore")
    java.append(t)
    mots |= set(sep.split(t))
J = "\n".join(java)
prefixes = set(re.findall(r'"([a-z0-9_/]{4,})"\s*\+', J))                       # noms construits en Java : « prefixe » + ...
par = defaultdict(list)
for d in (R / "modules").glob("*/src/*/resources/assets/*/textures"):
    for s in ("block", "item"):
        for f in (d / s).rglob("*.png"):
            n = f.stem
            if n in mots or f"{d.parent.name}/{f.relative_to(d.parent).as_posix()}" in neufs:
                continue
            if any(n.startswith(p.split("/")[-1]) and len(p.split("/")[-1]) > 3 for p in prefixes):
                continue
            w, h = Image.open(f).size
            par[d.parent.name].append((w * h, f.relative_to(R).as_posix(), w, h))
tot = 0
for ns, l in sorted(par.items(), key=lambda t: -sum(v[0] for v in t[1])):
    s = sum(v[0] for v in l)
    tot += s
    print(f"--- {ns} : {len(l)} images, {s} pixels")
    for a, f, w, h in sorted(l, reverse=True)[:12]:
        print(f"   {w} x {h}  {f}")
print("total", tot, "pixels")
