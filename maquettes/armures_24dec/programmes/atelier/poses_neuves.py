"""Les tenues qui reçoivent une pièce neuve, telles que livrées, dans les poses qui les plient le plus."""
import sys
from alleger2 import *
L = Path('TRAVAIL/armures/dix/livraison/assets/heraliz_armory'); Q = Path("TRAVAIL/armures/sortie5/tmp/pn"); import shutil; shutil.rmtree(Q, ignore_errors=True); R = []
W = H = 400
for n in sys.argv[2].split(","):
    for p in ("head", "face", "chest", "vest", "hands", "legs", "knees", "feet"):
        f = L / f"armor/{n}/{p}.json"; f = f if f.exists() else AVANT / f"armor/{n}/{p}.json"; (Q / f"armor/{n}").mkdir(parents=True, exist_ok=True); (Q / f"armor/{n}/{p}.json").write_text(f.read_text())
    i_ = L / f"textures/models/armor/{n}.png"; i_ = i_ if i_.exists() else AVANT / f"textures/models/armor/{n}.png"; g = Q / f"textures/models/armor/{n}.png"; g.parent.mkdir(parents=True, exist_ok=True); g.write_bytes(i_.read_bytes()); L_ = []
    for po, la, ha in (("debout", 28, 6), ("debout", 205, 12), ("accroupi", 35, 10), ("course", 60, 6), ("rampe", 40, 14), ("tire", -30, 8)):
        sc = Scene(); ps = pose(po); corps(sc, ps, image(ICI / "peau_neuve.png")); [piece(sc, ps, Q, n, p) for p in PIECES if (Q / f"armor/{n}/{p}.json").exists()]; L_.append(np.asarray(dessiner(sc, W, H, la, ha, 80, fov=26, cible=(0, 16, 0), fond=Image.new("RGB", (W, H), (150, 155, 160)), ss=2)))
    R.append(np.hstack(L_))
Image.fromarray(np.vstack(R)).save(sys.argv[1])
