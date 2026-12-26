"""Avant / après l'allègement, tenue entière, plusieurs poses : écart à l'écran."""
import sys
from alleger2 import *
from dix import SORT, NEUF
FIN = SORT.parents[1] / "final/heraliz_armory"; neuf = {(n, p) for n, p, *_ in NEUF}; PC_ = ("head", "face", "chest", "vest", "hands", "legs", "knees", "feet"); W = H = 380; pire = []
for n in sys.argv[1].split(","):
    L = []
    for po, la, ha in (("debout", 25, 6), ("debout", 205, 10), ("marche", -40, 6), ("course", 80, 6), ("accroupi", 150, 20), ("tire", 0, 30), ("rampe", 30, -10), ("assis", 220, 35)):
        im = []
        for v in (0, 1):
            sc = Scene(); ps = pose(po); corps(sc, ps, image(ICI / "peau_neuve.png"))
            for p in PIECES:
                if p not in PC_: continue
                f = FIN / f"armor/{n}/{p}.json"
                if v and f.exists():
                    d = json.loads(f.read_text()); i_ = FIN / d["texture"].split(":")[1]; r = FIN
                    if not i_.exists(): i_.parent.mkdir(parents=True, exist_ok=True); r = None
                    if r is None:
                        q = Path("TRAVAIL/armures/sortie5/tmp/ctl"); (q / f"armor/{n}").mkdir(parents=True, exist_ok=True); (q / f"armor/{n}/{p}.json").write_text(f.read_text()); g = q / d["texture"].split(":")[1]; g.parent.mkdir(parents=True, exist_ok=True); g.exists() or g.write_bytes((AVANT / d["texture"].split(":")[1]).read_bytes()); r = q
                    piece(sc, ps, r, n, p)
                else: piece(sc, ps, SORT if (n, p) in neuf else AVANT, n, p)
            im.append(np.asarray(dessiner(sc, W, H, la, ha, 80, fov=30, cible=(0, 16, 0), fond=Image.new("RGB", (W, H), (90, 95, 100)), ss=2)).astype(float))
        e = np.abs(im[0] - im[1]).max(2); L.append((e.mean(), 100 * (e > 40).mean())); pire.append((100 * (e > 40).mean(), n, po, np.hstack(im)))
    print(f"{n:11s} écart moyen {np.mean([x[0] for x in L]):.2f}/255, pire vue {max(x[1] for x in L):.2f} % de points changés", flush=True)
pire.sort(key=lambda x: -x[0]); Image.fromarray(np.vstack([np.hstack([x[3] for x in pire[i:i + 3]]) for i in (0, 3)]).astype(np.uint8)).save(ICI.parent / "sortie5/ctl_dix.png"); print([(round(a, 2), b, c) for a, b, c, _ in pire[:6]])
