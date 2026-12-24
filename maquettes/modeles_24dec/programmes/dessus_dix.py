"""Toutes les tenues vues d'en haut et d'en bas : de près, puis version lointaine (cherche les trous).   python3 dessus_dix.py <dossier> <image> [dossiers]"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import compare_dix as C
import jeu
from loin_dix import DIX

neuf = [Path(sys.argv[1]) / "assets/heraliz_armory", jeu.EQ]
vieux = [Path(p) for p in sys.argv[3:]] + [jeu.EQ]
w, h = 170, 200
V = ((-35, 26), (150, 26), (40, 60), (-35, -22))
o = Image.new("RGB", (len(DIX) * w, 2 * len(V) * h), (30, 32, 36))
for k, t in enumerate(DIX):
    for j, (r, loin) in enumerate(((vieux, False), (neuf, True))):
        m, n = C.personnage(t, r, loin)
        for i, (a, ht) in enumerate(V):
            v = C.voir(C.tourner(m, a), 5.5, hauteur=ht, sur=1, fond=C.FOND)
            cx, cy = v.size[0] // 2, v.size[1] // 2
            o.paste(v.crop((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2)), (k * w, (2 * i + j) * h))
            ImageDraw.Draw(o).text((k * w + 3, (2 * i + j) * h + 2), f"{t} {'loin' if loin else 'pres'}", fill=(255, 255, 255))
o.save(sys.argv[2])
