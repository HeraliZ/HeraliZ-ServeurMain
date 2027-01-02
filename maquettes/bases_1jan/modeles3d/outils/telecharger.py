"""Photos de matières (ambientCG, licence CC0, 1K en JPG) dont se servent textures3d.py : rangées dans le dossier MATIERES, jamais dans le dépôt."""
import io
import os
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

NOMS = ("CorrugatedSteel005 MetalPlates013 Metal022 Metal032 Rust003 Wood026 Wood049 Wood060 Wood062 WoodFloor051 Planks021 Planks037A Fabric030 Fabric045 Fabric061 Fabric066 "
        "Wood051 Concrete034 Concrete042A Concrete044D Leather026 Plastic010 RoofingTiles013A Ground054").split()


def une(n):
    d = Path(os.environ.get("MATIERES", "matieres")) / n
    if d.is_dir() and any(d.glob("*.jpg")):
        return n, "déjà là"
    r = urllib.request.Request("https://ambientcg.com/get?file=%s_1K-JPG.zip" % n, headers={"User-Agent": "texture-tool/1.0"})
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(r, timeout=120).read()))
    d.mkdir(parents=True, exist_ok=True)
    for f in z.namelist():
        if f.lower().endswith(".jpg") and "/" not in f and "\\" not in f and ".." not in f:
            (d / f).write_bytes(z.read(f))
    return n, "téléchargée"


if __name__ == "__main__":
    with ThreadPoolExecutor(6) as p:
        for r in p.map(une, NOMS):
            print(*r)
