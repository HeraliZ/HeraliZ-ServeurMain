import sys
from voir import *
import voir
S5 = ICI.parent / "sortie5"; NEUVE = ICI / "peau_neuve.png"
def buste(nom, peau=NEUVE):
    sc = Scene(); ps = pose("debout"); corps(sc, ps, image(peau)); sc.faces = piece(sc, ps, S5, nom, "head") + piece(sc, ps, S5, nom, "face"); return sc
if __name__ == "__main__":
    n = sys.argv[1]; ang = [float(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "0,90,35,215").split(",")]; W, H = 560, 620; f = Image.new("RGB", (W, H), (58, 62, 68)); im = Image.new("RGB", (W * len(ang), H)); sc = buste(n)
    for i, a in enumerate(ang): im.paste(carte(sc, W, H, a, haut=6, dist=60, fov=17.5, cible=(0, 27.3, 0), f=f, ombre=False), (i * W, 0))
    im.save(S5 / f"v_{n}.png"); print(sc.faces, "faces")
