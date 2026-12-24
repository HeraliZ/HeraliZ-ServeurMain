"""Planche de contrôle des combinaisons vues de loin.   python3 planche_combi.py <dossier> <image> [dossiers de près]"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import compare_dix as C
import jeu
from planche_dz import police

C.PIECES = ("suit",)
NOMS = {"hazmat": "Hazmat", "hazmat_renforce": "Hazmat renforcée", "arctique": "Arctique", "arctique_renforcee": "Arctique renforcée", "plongee": "Plongée"}
FOND, CASE, TXT, DOUX, VERT = (30, 32, 36), (42, 44, 49), (238, 238, 236), (165, 168, 174), (134, 200, 120)
neuf, vieux = [Path(sys.argv[1]) / "assets/heraliz_armory", jeu.EQ], [Path(p) for p in sys.argv[3:]] + [jeu.EQ]
w, h, M, G = 214, 312, 30, 16
CW, CH = 2 * w + 6, 36 + h + 8 + 86
W = 2 * M + 3 * CW + 2 * G
im = Image.new("RGB", (W, 108 + 2 * (CH + G) + 10), FOND)
d = ImageDraw.Draw(im)
d.text((M, 20), "Combinaisons vues de loin (au-delà de 24 blocs)", font=police(34, True), fill=TXT)
d.text((M, 66), "Grandes images : lunette x4. Petites : taille réelle sur un écran 1920 x 1080. À gauche aujourd'hui, à droite la version lointaine.", font=police(18, False), fill=DOUX)
tot = [0, 0]
for k, (t, n) in enumerate(NOMS.items()):
    x, y = M + (k % 3) * (CW + G), 108 + (k // 3) * (CH + G)
    d.rounded_rectangle((x - 6, y - 4, x + CW + 6, y + CH), 8, CASE)
    a, na = C.personnage(t, vieux, True)
    b, nb = C.personnage(t, neuf, True)
    tot[0] += na
    tot[1] += nb
    d.text((x + 4, y + 2), n, font=police(23, True), fill=TXT)
    d.text((x + CW - 4, y + 6), f"{na} → {nb} faces", font=police(20, False), fill=VERT, anchor="ra")
    for i, m in enumerate((a, b)):
        v = C.voir(C.tourner(m, -34 if k != 4 else 146), 4.0, sur=1, fond=C.FOND)
        cx, cy = v.size[0] // 2, v.size[1] // 2
        im.paste(v.crop((cx - w // 2, cy - h // 2, cx - w // 2 + w, cy - h // 2 + h)), (x + i * (w + 6), y + 36))
        for j, an in enumerate((-34, 90, 180)):
            im.paste(C.voir(C.tourner(m, an), 1.0, sur=1, fond=C.FOND), (x + i * (w + 6) + j * 72, y + 36 + h + 6))
x, y = M + 2 * (CW + G), 108 + (CH + G)
d.rounded_rectangle((x - 6, y - 4, x + CW + 6, y + CH), 8, CASE)
for i, (l, c, g) in enumerate((("En tout", TXT, True), (f"{tot[0]} → {tot[1]} faces", VERT, True), (f"soit {1 - tot[1] / tot[0]:.0%} de moins", TXT, False), ("", TXT, False), ("Rien ne change de près.", DOUX, False), ("Aucune image agrandie.", DOUX, False), ("Rendu hors du jeu, à la lumière du jeu.", DOUX, False))):
    d.text((x + 12, y + 14 + i * 38), l, font=police(26 if g else 21, g), fill=c)
im.save(sys.argv[2], quality=94)
print(sys.argv[2], im.size, tot)
