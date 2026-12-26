"""Où sont les plus gros paquets de points changés ? Pièce par pièce, avec un gros plan."""
import sys
from eclats import *
L = Path('TRAVAIL/armures/dix/livraison/assets/heraliz_armory'); R = []
def rendu1(q, n, p, la, ha, W=300, H=600, ss=1):
    sc = Scene(); ps = pose("debout"); corps(sc, ps, image(ICI / "peau_neuve.png")); piece(sc, ps, q, n, p); return np.asarray(dessiner(sc, W, H, la, ha, 60, fov=34, cible=(0, 16.5, 0), fond=Image.new("RGB", (W, H), (120, 160, 90)), ss=ss)).astype(int)
for n in sys.argv[1].split(","):
    voir._ims.clear(); a, b = prep(AVANT, n), prep(L, n); l = []
    for p in PC_:
        if not (a / f"armor/{n}/{p}.json").exists() or (a / f"armor/{n}/{p}.json").read_text() == (b / f"armor/{n}/{p}.json").read_text(): continue
        m = max((amas(np.abs(rendu1(a, n, p, la, ha) - rendu1(b, n, p, la, ha)).max(2) > 45), la, ha) for la in range(0, 360, 30) for ha in (4, 25)); l.append((m, p))
    l.sort(reverse=True); print(n, [(p, m[0], m[1], m[2]) for m, p in l], flush=True)
    for (k, la, ha), p in l[:2]:
        if k < 25: continue
        x, y = rendu1(a, n, p, la, ha, 900, 1800), rendu1(b, n, p, la, ha, 900, 1800); e = np.abs(x - y).max(2) > 45; ys, xs = np.nonzero(e); cy, cx = int(np.median(ys)), int(np.median(xs)); y0, x0 = min(max(0, cy - 150), 1500), min(max(0, cx - 200), 500); R.append(np.hstack([x[y0:y0 + 300, x0:x0 + 400], y[y0:y0 + 300, x0:x0 + 400]]))
while len(R) % 3: R.append(np.zeros_like(R[0]))
Image.fromarray(np.vstack([np.hstack(R[i:i + 3]) for i in range(0, len(R), 3)]).astype(np.uint8)).save("../sortie5/ou.png")
