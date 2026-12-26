#!/usr/bin/env python3
"""Vieilles images qui ne servent plus une fois les modèles proposés posés (maquettes/modeles_24dec/assets).   python3 orphelines.py [mod ...]
Une image est orpheline si plus aucun modèle, état de bloc, particule, atlas, .mtl ni aucune source Java ou script ne la cite."""
import json
import re
import sys
from pathlib import Path

from PIL import Image

R = Path("DEPOT")
N = R / "maquettes/modeles_24dec/assets"
mods = sys.argv[1:] or [d.name for d in N.iterdir()]
RAC = {}
for d in (R / "modules").glob("*/src/*/resources/assets/*"):
    RAC.setdefault(d.name, []).append(d)
neufs = {p.relative_to(N).as_posix() for p in N.rglob("*") if p.is_file()}
textes = {}                                                      # chemin assets -> texte (les nouveaux remplacent les anciens)
for ns, ds in RAC.items():
    for d in ds:
        for f in d.rglob("*"):
            if f.suffix in (".json", ".mtl", ".mcmeta") and "/lang/" not in f.as_posix():
                textes[f"{ns}/{f.relative_to(d).as_posix()}"] = f.read_text(encoding="utf-8-sig", errors="ignore")
for d in (R / "modules").glob("*/src/*/resources/resourcepacks/*/assets/*"):
    for f in d.rglob("*.json"):
        textes[f"pack/{d.as_posix()}/{f.name}/{f.relative_to(d)}"] = f.read_text(encoding="utf-8-sig", errors="ignore")
vieux = {k: v for k, v in textes.items() if k in neufs}
for k in neufs:
    if k.endswith((".json", ".mtl")):
        textes[k] = (N / k).read_text(encoding="utf-8")
java = "\n".join(f.read_text(errors="ignore") for f in (R / "modules").glob("*/src/**/*.java"))


def images_citees(k, v):
    """Images citées par un modèle, une particule, un atlas ou une matière OBJ (jamais les noms de modèles d'un état de bloc ou d'un parent)."""
    s = set()
    if k.endswith(".mtl"):
        return {m if ":" in m else "minecraft:" + m for m in re.findall(r"map_Kd\s+(\S+)", v)}
    try:
        d = json.loads(v)
    except Exception:
        return {m[0] + ":" + m[1] for m in re.findall(r'"([a-z0-9_.-]+):((?:block|item|particle)/[^"]+)"', v)}
    if "/blockstates/" in k:
        return s

    def voir(x, cle=""):
        if isinstance(x, dict):
            for a_, b_ in x.items():
                voir(b_, a_ if a_ in ("textures", "sources", "resource", "texture") else ("textures" if cle in ("textures", "sources") else ""))
        elif isinstance(x, list):
            for b_ in x:
                voir(b_, cle)
        elif isinstance(x, str) and cle in ("textures", "resource", "texture") and "#" not in x:
            s.add(x if ":" in x else "minecraft:" + x)
    voir(d)
    return s


cites_tous = set()
for k, v in textes.items():
    cites_tous |= images_citees(k, v)
total = 0
for ns in mods:
    cites = set()
    for k, v in vieux.items():
        if k.startswith(ns + "/"):
            cites |= images_citees(k, v)
    l = []
    for c in sorted(cites):
        e, t = c.split(":", 1)
        if not t.startswith(("block/", "item/")):
            continue
        for d in RAC.get(e, []):
            f = d / f"textures/{t}.png"
            if not f.exists() or f"{e}/textures/{t}.png" in neufs or c in cites_tous:
                continue
            if re.search(r'["/]' + re.escape(t.split("/")[-1]) + r'(\.png)?"', java) and re.search(r"textures/" + re.escape(t), java):
                continue
            w, h = Image.open(f).size
            total += w * h
            l.append(f"{f.relative_to(R)} ({w} x {h})")
    if l:
        print(f"--- {ns} : {len(l)} image(s) à retirer")
        print("\n".join("  " + v for v in l))
neuves = sum(Image.open(N / k).size[0] * Image.open(N / k).size[1] for k in neufs if k.endswith(".png") and "/textures/block/" in k or k.endswith(".png") and "/textures/item/" in k)
rempl = sum(Image.open(d / k.split("/", 1)[1]).size[0] * Image.open(d / k.split("/", 1)[1]).size[1] for k in neufs if k.endswith(".png") and ("/textures/block/" in k or "/textures/item/" in k) for d in RAC.get(k.split("/")[0], []) if (d / k.split("/", 1)[1]).exists())
print(f"grande texture : + {neuves} pixels (nouvelles), - {rempl} (mêmes noms remplacés), - {total} (à retirer) = {neuves - rempl - total:+d}")
