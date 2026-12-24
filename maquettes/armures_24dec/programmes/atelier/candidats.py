import sys; sys.argv=['x']
from planche_titan import *
import planche_dz; planche_dz.CLARTE = 1.35
L = {"knees": ("barricade", "contrat", "corbeau", "meute", "nomade", "scorpion", "titan", "siberie"), "hands": ("rescape", "woodland", "nomade", "contrat", "fennec", "sentinelle", "scorpion", "meute"), "vest": ("woodland", "nomade", "sentinelle", "contrat", "fennec", "rempart", "scorpion", "meute"), "face": ("rescape", "woodland", "nomade", "fennec", "scorpion", "contrat", "titan", "meute")}
W, H = 250, 210; im = Image.new("RGB", (W * 8, (H + 22) * 4), (20, 22, 26)); d = ImageDraw.Draw(im)
for j, (p, ns) in enumerate(L.items()):
    for i, n in enumerate(ns):
        try: im.paste(fiche(AVANT, n, (p,), W - 4, H, 28, 8), (i * W, j * (H + 22)))
        except Exception as e: print(n, p, e)
        d.text((i * W + 6, j * (H + 22) + H + 2), f"{n} {p}", font=police(15), fill=(230, 230, 230))
im.save(S5 / "candidats.jpg", quality=88)
