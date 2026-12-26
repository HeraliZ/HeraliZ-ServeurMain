import sys
from voir import *
import voir
S4 = ICI.parent / "sortie4"; NEUVE = ICI / "peau_neuve.png"
def perso(nom, pose_="debout", peau=NEUVE):
    sc = Scene(); ps = pose(pose_); corps(sc, ps, image(peau)); n = 0
    for p in PIECES: n += piece(sc, ps, S4, nom, p)
    sc.faces = n; return sc
if __name__ == "__main__":
    n = sys.argv[1]; W, H = 620, 900; f = Image.new("RGB", (W, H), (44, 50, 60)); sc = perso(n); im = Image.new("RGB", (W * 3, H)); ang = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else (30, 80, 210); z = float(sys.argv[3]) if len(sys.argv) > 3 else 0
    for i, a in enumerate(ang[:3]): im.paste(carte(sc, W, H, a, f=f, **(dict(dist=60, fov=22, cible=(0, z, 0)) if z else dict(dist=76, fov=31, cible=(0, 17.0, 0)))), (i * W, 0))
    im.save(S4 / f"v_{n}.png"); print(sc.faces, "faces")
