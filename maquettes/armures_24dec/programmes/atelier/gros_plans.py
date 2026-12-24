"""Gros plans avant / après, sans autre pièce : torses, casques, genoux, gilets."""
import sys
from alleger2 import *
L = Path('TRAVAIL/armures/dix/livraison/assets/heraliz_armory'); R = []
from dix import SORT
for x in sys.argv[2].split(","):
    n, p, la, ha, cy, fov = x.split("/"); la, ha, cy, fov = map(float, (la, ha, cy, fov)); duo = []
    for v in (0, 1):
        f = L / f"armor/{n}/{p}.json"; r = AVANT if not v else L; r = SORT if not v and not (AVANT / f"armor/{n}/{p}.json").exists() else r
        if r == L:
            d = json.loads(f.read_text()); q = Path("TRAVAIL/armures/sortie5/tmp/gp"); (q / f"armor/{n}").mkdir(parents=True, exist_ok=True); (q / f"armor/{n}/{p}.json").write_text(f.read_text()); g = q / d["texture"].split(":")[1]; g.parent.mkdir(parents=True, exist_ok=True); i_ = L / d["texture"].split(":")[1]; g.write_bytes((i_ if i_.exists() else AVANT / d["texture"].split(":")[1]).read_bytes()); r = q
        sc = Scene(); ps = pose("debout"); corps(sc, ps, image(ICI / "peau_neuve.png")); piece(sc, ps, r, n, p); duo.append(np.asarray(dessiner(sc, 470, 470, la, ha, 60, fov=fov, cible=(0, cy, 0), fond=Image.new("RGB", (470, 470), (90, 95, 100)), ss=2)))
    R.append(np.hstack(duo))
k = 3; R += [np.zeros_like(R[0])] * (-len(R) % k); Image.fromarray(np.vstack([np.hstack(R[i:i + k]) for i in range(0, len(R), k)])).save(sys.argv[1])
