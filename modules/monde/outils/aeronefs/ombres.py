#!/usr/bin/env python3
"""Ombres au sol des appareils : silhouette vue de dessus, bords adoucis, 256 points.   python ombres.py [dossier des modèles] [dossier de sortie]

Demi-côté du carré, en blocs : les mêmes valeurs que dans client/render/OmbreAuSol.java.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rendu                                                                     # noqa: E402

ASSETS = Path(__file__).resolve().parents[2] / "src/client/resources/assets/airstrike"
QUOI = {"attack_jet": (10.2, 1.0, 1.0), "cargo_plane": (22.3, 2.0, 1.4), "helicopter": (9.2, 1.0, 1.2)}


def main():
    geo = Path(sys.argv[1]) if len(sys.argv) > 1 else ASSETS / "geo"
    sortie = Path(sys.argv[2]) if len(sys.argv) > 2 else ASSETS / "textures/entity"
    for nom, (demi, ech, flou) in QUOI.items():
        parts, ordre, passes, points, tex = rendu.lire(geo / (nom + ".geo"))
        im = Image.new("L", (1024, 1024), 0)
        for passe, force in (("blur", 74), ("plein", 255)):
            choix = [p for p in ordre if ("blur" in p) == (passe == "blur") and not p.startswith(("emit", "glass")) and "pales" not in p]
            if not choix:
                continue
            P, *_ = rendu.monter((parts, choix, passes, points, tex), echelle=ech)
            d = ImageDraw.Draw(im)
            for q in P[..., [0, 2]]:
                d.polygon([tuple(v) for v in (q / demi * 0.5 + 0.5) * 1024], fill=force)
        a = np.array(im.filter(ImageFilter.GaussianBlur(9 * flou)).resize((256, 256), Image.LANCZOS))
        a[[0, -1]] = 0
        a[:, [0, -1]] = 0
        Image.fromarray(np.dstack([np.zeros_like(a)] * 3 + [a]), "RGBA").save(sortie / f"shadow_{nom}.png", optimize=True)
        print(nom, "ombre", round(float((a > 100).mean()) * 100), "% du carré")


if __name__ == "__main__":
    main()
