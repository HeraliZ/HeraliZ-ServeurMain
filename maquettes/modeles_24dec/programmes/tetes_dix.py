"""Têtes en gros (x10) : de près, version lointaine.   python3 tetes_dix.py <dossier> <image> <tenues> [dossiers]"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import compare_dix as C
import jeu

neuf = [Path(sys.argv[1]) / "assets/heraliz_armory", jeu.EQ]
vieux = [Path(p) for p in sys.argv[4:]] + [jeu.EQ]
T = sys.argv[3].split(",")
o = Image.new("RGB", (4 * 300, len(T) * 250), (30, 32, 36))
for k, t in enumerate(T):
    for j, (r, loin) in enumerate(((vieux, False), (neuf, True))):
        m, n = C.personnage(t, r, loin)
        for i, a in enumerate((0, -50)):
            v = C.voir(C.tourner(m, a), 10.0, sur=1, fond=C.FOND)
            w, h = v.size
            v = v.crop((int(w * 0.28), int(h * 0.05), int(w * 0.72), int(h * 0.36))).resize((300, 250), Image.LANCZOS)
            o.paste(v, ((2 * i + j) * 300, k * 250))
            ImageDraw.Draw(o).text(((2 * i + j) * 300 + 4, k * 250 + 3), f"{t} {'loin' if loin else 'pres'}", fill=(255, 255, 255))
o.save(sys.argv[2])
