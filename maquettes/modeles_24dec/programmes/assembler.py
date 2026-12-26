"""Réunit le corps et le casque d'une tenue dans une seule image (un seul dessin par joueur) et réécrit les pièces au format du jeu.
python3 assembler.py <tenue> <sortie> [côté du corps]"""
import json
import sys
from pathlib import Path

from PIL import Image

from fiche_source import CASQUES, NOUV, source


def assembler(tenue, sortie, cote=None):
    sortie = Path(sortie)
    corps = Image.open(NOUV / f"textures/models/armor/{tenue}.png").convert("RGBA")
    kc = 1.0
    if cote and cote != corps.size[0]:
        kc = cote / corps.size[0]
        corps = corps.resize((cote, round(corps.size[1] * kc)), Image.LANCZOS)
    fh, rh = source("nouvelle", tenue, "head")
    dh = json.loads(fh.read_text())
    casque = Image.open(rh / dh["texture"].split(":")[1]).convert("RGBA")
    W, H = corps.size[0] + casque.size[0], max(corps.size[1], casque.size[1])
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im.paste(corps, (0, 0))
    im.paste(casque, (corps.size[0], 0))
    f = sortie / f"textures/models/armor/{tenue}.png"
    f.parent.mkdir(parents=True, exist_ok=True)
    im.save(f, optimize=True)
    n = {}
    for p in ("head", "face", "chest", "vest", "hands", "legs", "knees", "feet"):
        g, _ = source("nouvelle", tenue, p)
        if not g.exists():
            continue
        d = json.loads(g.read_text())
        tete = p in ("head", "face")
        tw, th = d["texture_size"]
        sx, sy = (casque.size[0] / tw, casque.size[1] / th) if tete else (corps.size[0] / tw, corps.size[1] / th)
        dx = corps.size[0] if tete else 0
        for l in d["faces"].values():
            for q in l:
                u = q["uv"]
                if len(u) == 4:
                    x, y, w, h = u
                    u = [x, y, x + w, y, x + w, y + h, x, y + h]
                q["uv"] = [round(v * (sx if i % 2 == 0 else sy) + (dx if i % 2 == 0 else 0), 2) for i, v in enumerate(u)]
        d["texture"], d["texture_size"] = f"heraliz_armory:textures/models/armor/{tenue}.png", [W, H]
        g = sortie / f"armor/{tenue}/{p}.json"
        g.parent.mkdir(parents=True, exist_ok=True)
        g.write_text(json.dumps(d))
        n[p] = sum(len(l) for l in d["faces"].values())
    print(tenue, "image", im.size, W * H, "points,", f.stat().st_size // 1024, "Ko ; faces", sum(n.values()), n)


if __name__ == "__main__":
    assembler(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
