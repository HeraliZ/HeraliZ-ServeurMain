"""Versions lointaines : celle posée dans le dépôt | la retouche, têtes vues d'au-dessus et de face ; et paquets de points changés à la vraie taille (24 blocs)."""
import sys, shutil
sys.argv = ['x']
from flottants import *
R_ = Path('DEPOT/modules/equipement/src/client/resources/assets/heraliz_armory'); N_ = Path('TRAVAIL/armures/retouche/modules/equipement/src/client/resources/assets/heraliz_armory'); T0 = Path("TRAVAIL/armures/sortie5/tmp/lc"); shutil.rmtree(T0, ignore_errors=True); L = []; f = np.array((120, 160, 90))
def loin(F, q, n):
    (q / f"armor/{n}").mkdir(parents=True, exist_ok=True); t = q / f"textures/models/armor/{n}.png"; t.parent.mkdir(parents=True, exist_ok=True); t.write_bytes((F / f"textures/models/armor/{n}.png").read_bytes())
    for p in PC_:
        d = json.loads((F / f"armor/{n}/{p}.json").read_text())
        for cle in ("parts", "slim_parts", "faces"):
            for k, l in (d.get(cle) or {}).items(): d[cle][k] = [{x: y for x, y in c.items() if x not in ("detail", "loin")} for c in l if not c.get("detail")]
        (q / f"armor/{n}/{p}.json").write_text(json.dumps(d))
for n in "citadin ranger gardien cobra siberie vipere belier blizzard ours mastodonte".split():
    loin(R_, T0 / "a", n); loin(N_, T0 / "b", n); voir._ims.clear(); pl = 0; pi = 0
    for la in range(0, 360, 30):
        for ha in (4, 30):
            x, y = rendu(T0 / "a", n, la, ha, W=60, H=120, ss=2), rendu(T0 / "b", n, la, ha, W=60, H=120, ss=2); mx, my = (np.abs(x - f).max(2) > 3), (np.abs(y - f).max(2) > 3); pl += max(0, len(paquets(my)) - len(paquets(mx))); pi = max(pi, (paquets(np.abs(x - y).max(2) > 60) or [0])[0])
    print(f"{n:11s} à la vraie taille : morceaux détachés en plus {pl}, plus gros paquet de points changés {pi}", flush=True)
    L.append(np.hstack([rendu(T0 / v, n, la, ha, W=640, H=1280, ss=1)[0:330, 130:510] for la, ha in ((25, 35),) for v in ("a", "b")]))
Image.fromarray(np.vstack([np.hstack(L[i:i + 3]) if i + 3 <= len(L) else np.hstack(L[i:] + [np.zeros_like(L[0])] * (3 - len(L[i:]))) for i in range(0, len(L), 3)]).astype(np.uint8)).save("../sortie5/loin_compare.png")
