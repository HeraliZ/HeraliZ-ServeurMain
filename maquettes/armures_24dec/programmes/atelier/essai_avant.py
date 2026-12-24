import sys
from voir import *
noms = sys.argv[1:] or ["citadin", "cobra", "titan"]
W, H = 300, 460; im = Image.new("RGB", (W * 2 * len(noms), H))
for i, n in enumerate(noms):
    sc = tenue(AVANT, n); print(n, sc.faces, tenue(AVANT, n, loin=True).faces)
    for j, a in enumerate((35, 215)): im.paste(carte(sc, W, H, a), ((2 * i + j) * W, 0))
im.save("essai_avant.png")
