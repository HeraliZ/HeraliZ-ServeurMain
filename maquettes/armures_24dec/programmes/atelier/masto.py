import sys
sys.argv = ['x']
from flottants import *
T0 = Path("TRAVAIL/armures/sortie5/tmp/lc"); n = "mastodonte"; l = []
Pq = Path("TRAVAIL/armures/sortie5/tmp/lv/pres")
for la in range(0, 360, 30):
    for ha in (4, 30):
        voir._ims.clear(); x = rendu(T0 / "a", n, la, ha, W=60, H=120, ss=2); voir._ims.clear(); y = rendu(T0 / "b", n, la, ha, W=60, H=120, ss=2); l.append(((paquets(np.abs(x - y).max(2) > 60) or [0])[0], la, ha))
l.sort(reverse=True); print(l[:8]); R = []
for k, la, ha in l[:4]:
    t = []
    for r in (Pq, T0 / "a", T0 / "b"): voir._ims.clear(); t.append(rendu(r, n, la, ha, W=360, H=720, ss=1))
    R.append(np.hstack(t))
Image.fromarray(np.hstack(R).astype(np.uint8)).save("../sortie5/masto.png")
# quelles pièces lointaines ont changé ?
A = Path('DEPOT/modules/equipement/src/client/resources/assets/heraliz_armory/armor/mastodonte'); B = Path('TRAVAIL/armures/retouche/modules/equipement/src/client/resources/assets/heraliz_armory/armor/mastodonte')
for p in PC_:
    a, b = (json.loads((q / f"{p}.json").read_text()) for q in (A, B)); fa, fb = ([f for v in d.get("faces", {}).values() for f in v if f.get("loin")] for d in (a, b)); g = lambda F: sorted(tuple(f["v"]) for f in F); print(p, len(fa), "->", len(fb), "formes identiques" if g(fa) == g(fb) else "FORMES CHANGÉES")
