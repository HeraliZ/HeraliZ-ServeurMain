"""Toutes les tenues sous sept angles : de près au-dessus, version lointaine en dessous.   python3 angles_dix.py <dossier> <image> <tenues> [dossiers de pièces nouvelles]"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import compare_dix as C
import jeu

neuf = [Path(sys.argv[1]) / "assets/heraliz_armory", jeu.EQ]
vieux = [Path(p) for p in sys.argv[4:]] + [jeu.EQ]
A = [(a, 0) for a in (0, 60, 120, 180, 240, 300)] + [(-35, 24)]
T = sys.argv[3].split(",")
w, h = 176, 208
o = Image.new("RGB", (len(A) * w, len(T) * 2 * h), (30, 32, 36))
for k, t in enumerate(T):
    for j, (r, loin) in enumerate(((vieux, False), (neuf, True))):
        m, n = C.personnage(t, r, loin)
        for i, (a, ht) in enumerate(A):
            v = C.voir(C.tourner(m, a), 4.0, hauteur=ht, sur=1, fond=C.FOND).resize((w, h), Image.LANCZOS)
            o.paste(v, (i * w, (2 * k + j) * h))
        ImageDraw.Draw(o).text((4, (2 * k + j) * h + 3), f"{t} {'loin' if loin else 'pres'} {n}", fill=(255, 255, 255))
o.save(sys.argv[2])
