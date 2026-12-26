"""Version lointaine de la livraison commune : ce que le jeu dessinera au-delà de 24 blocs, à côté de la version de près."""
import sys
from eclats import *
F = Path(sys.argv[1]); R = []; T0 = Path("TRAVAIL/armures/sortie5/tmp/lv"); import shutil; shutil.rmtree(T0, ignore_errors=True)
for n in "citadin ranger gardien cobra siberie vipere belier blizzard ours mastodonte".split():
    for mode in ("pres", "loin"):
        q = T0 / mode; (q / f"armor/{n}").mkdir(parents=True, exist_ok=True); t = q / f"textures/models/armor/{n}.png"; t.parent.mkdir(parents=True, exist_ok=True); i_ = F / f"textures/models/armor/{n}.png"; t.write_bytes((i_ if i_.exists() else AVANT / f"textures/models/armor/{n}.png").read_bytes())
        for p in PC_:
            d = json.loads((F / f"armor/{n}/{p}.json").read_text())
            for cle in ("parts", "slim_parts", "faces"):
                for k, l in (d.get(cle) or {}).items(): d[cle][k] = [{x: y for x, y in c.items() if x not in ("detail", "loin")} for c in l if (not c.get("detail") if mode == "loin" else not c.get("loin"))]
            (q / f"armor/{n}/{p}.json").write_text(json.dumps(d))
    voir._ims.clear(); R.append(np.vstack([np.hstack([rendu(T0 / m, n, la, 6, W=240, H=430, ss=2) for m in ("pres", "loin")]) for la in (28, 205)]))
Image.fromarray(np.vstack([np.hstack(R[:5]), np.hstack(R[5:])]).astype(np.uint8)).save(sys.argv[2])
