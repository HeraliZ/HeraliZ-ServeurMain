#!/usr/bin/env python3
"""Planche de dessins des skins (textures/decor/dessins.png, lue par camo_gabarit.fsh : lireCase, dessin, encre...) : 1024 x 1024, un script par canal.

    python modules/armes/outils/dessins_skins/planche.py

Rouge metaux.py, vert energies.py, bleu mythiques.py, alpha peintures.py ; chacun trace 16 cases de 256 x 256 (4 x 4, la case 0 en haut à gauche),
par le code seulement : aucune image reprise, même planche à chaque fois. Presque toutes sont des distances au bord du dessin (champ.py :
128 = bord, 255 = 24 texels dedans, 0 = 24 dehors) : nettes à toute distance. Après une retouche : apercu_camos/rendre.py pour voir, puis
icones_camos.py. Besoin : numpy et Pillow."""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent
SORTIE = ICI.parents[1] / "src/client/resources/assets/heralisz_camo/textures/decor/dessins.png"
CANAUX = ("metaux", "energies", "mythiques", "peintures")


def main():
    with tempfile.TemporaryDirectory() as d:
        travaux = [subprocess.Popen([sys.executable, str(ICI / (c + ".py")), str(Path(d) / (c + ".png"))]) for c in CANAUX]
        if any([t.wait() for t in travaux]):
            sys.exit("[planche] un canal ne se fait pas")
        plans = [np.asarray(Image.open(Path(d) / (c + ".png")).convert("L")) for c in CANAUX]
    Image.fromarray(np.stack(plans, 2), "RGBA").save(SORTIE, optimize=True)
    print("[planche] %s : %d Ko" % (SORTIE.name, SORTIE.stat().st_size // 1024))


if __name__ == "__main__":
    main()
