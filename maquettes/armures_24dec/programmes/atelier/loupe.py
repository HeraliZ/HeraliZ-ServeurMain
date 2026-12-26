"""Agrandit les endroits à surveiller sur les photos du vrai jeu, à côté des anciennes photos."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
A = Path('TRAVAIL/jeu41/img_tenues'); N = Path(sys.argv[1]); o = sys.argv[2]
Z = [("t0_face.jpg", (1350, 640, 1640, 850)), ("t1_face.jpg", (1350, 640, 1640, 850)), ("t1_dos.jpg", (330, 640, 620, 850)), ("t0_arme.jpg", (330, 500, 620, 710)), ("t0_arme.jpg", (1470, 500, 1760, 710)), ("t1_face.jpg", (320, 350, 610, 560))]
L = []
for f, b in Z:
    for r in (A, N):
        c = Image.open(r / f).convert("RGB").crop(b).resize(((b[2] - b[0]) * 2, (b[3] - b[1]) * 2), 0) if (r / f).exists() else Image.new("RGB", ((b[2] - b[0]) * 2, (b[3] - b[1]) * 2)); ImageDraw.Draw(c).text((8, 6), ("avant " if r == A else "nouveau ") + f, fill=(255, 255, 0)); L.append(c)
w, h = L[0].size; im = Image.new("RGB", (w * 4, h * 3))
for i, c in enumerate(L): im.paste(c, (w * (i % 4), h * (i // 4)))
im.save(o); print(im.size)
