"""Copie une tenue assemblée dans maquettes/ au format exact du jeu, sans les repères de travail, et contrôle chaque pièce comme le ferait le jeu.
python3 livrer_tenue.py <tenue> <dossier de maquettes>"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

FINAL = Path("TRAVAIL/modeles/armures/final")
PARTS = {"head", "body", "right_arm", "left_arm", "right_leg", "left_leg"}
VISIBLES = {"head": {"head"}, "chest": {"body", "right_arm", "left_arm"}, "legs": {"body", "right_leg", "left_leg"}, "feet": {"right_leg", "left_leg"}}      # SetArmorLayer.setPartVisibility


def livrer(tenue, dossier):
    d = Path(dossier) / "assets/heraliz_armory"
    img = FINAL / f"textures/models/armor/{tenue}.png"
    (d / "textures/models/armor").mkdir(parents=True, exist_ok=True)
    shutil.copy(img, d / f"textures/models/armor/{tenue}.png")
    W, H = Image.open(img).size
    pb, pres, loin = [], 0, 0
    for f in sorted((FINAL / f"armor/{tenue}").glob("*.json")):
        j = json.loads(f.read_text())
        p = f.stem
        if j["texture_size"] != [W, H]:
            pb.append(f"{p} : taille d'image {j['texture_size']} au lieu de {[W, H]}")
        for part, l in j["faces"].items():
            if part not in PARTS or (p in VISIBLES and part not in VISIBLES[p]):
                pb.append(f"{p} : partie {part} jamais dessinée")
            for q in l:
                q.pop("nom", None)
                v, u = q["v"], q["uv"]
                if len(v) != 12 or len(u) not in (4, 8) or len(q.get("n", [0] * 12)) != 12:
                    pb.append(f"{p} : facette mal formée")
                if len(u) == 8 and (min(u) < -0.01 or max(u[::2]) > W + 0.01 or max(u[1::2]) > H + 0.01):
                    pb.append(f"{p} : image hors du cadre {u}")
                if "n" in q:
                    n = np.linalg.norm(np.array(q["n"]).reshape(4, 3), axis=1)
                    if (abs(n - 1) > 0.02).any():
                        pb.append(f"{p} : normale fausse {n.round(2)}")
                loin += 1 if q.get("loin") else 0
                pres += 0 if q.get("loin") else 1
        if p == "head":
            j["hide_hat"] = True
        j.pop("translucent", None)
        g = d / f"armor/{tenue}/{p}.json"
        g.parent.mkdir(parents=True, exist_ok=True)
        g.write_text(json.dumps(j, separators=(",", ":")))
    print(tenue, "->", d, ":", pres, "faces de près,", loin, "de loin, image", (W, H), "problèmes :", len(pb))
    for x in pb[:12]:
        print("  ", x)


if __name__ == "__main__":
    livrer(sys.argv[1], sys.argv[2])
