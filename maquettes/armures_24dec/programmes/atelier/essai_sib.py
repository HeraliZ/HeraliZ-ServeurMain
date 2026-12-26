import sys; sys.argv = ['x']
from flottants import *
import alleger2 as A2, shutil
L = Path('TRAVAIL/armures/dix/livraison/assets/heraliz_armory'); f = np.array((120, 160, 90)); d0 = json.loads((AVANT / "armor/siberie/head.json").read_text()); d0["_piece"] = "head"
B = dict(base=[(r"ghillie_laniere", -1), (r"ghillie_touffe", 3), (r"harnais", 3), (r"coque_tr_b", 0)], lan3=[(r"ghillie_touffe", 3), (r"harnais", 3), (r"coque_tr_b", 0), (r"ghillie_laniere", 3)], touf5=[(r"ghillie_laniere", -1), (r"harnais", 3), (r"coque_tr_b", 0)], harn6=[(r"ghillie_laniere", -1), (r"ghillie_touffe", 3), (r"coque_tr_b", 0)], tout=[])
F_, t, v = A2.par_membre(d0); FRs = A2.FR.copy()
def pm(d, masque=()): A2.FR = FRs; return F_, t, v
A2.par_membre = pm; voir._ims.clear(); a = prep(AVANT, "siberie"); ref = {(la, ha): len(paquets(np.abs(rendu(a, "siberie", la, ha) - f).max(2) > 3)) for la in range(0, 360, 30) for ha in (4, 25)}; print("origine", compter_(d0), sum(ref.values()))
for nom, R in B.items():
    e = A2.alleger(d0, R); e.pop("_piece", None); q = Path("TRAVAIL/armures/sortie5/tmp/sib") / nom; shutil.rmtree(q, ignore_errors=True); shutil.copytree(prep(L, "siberie"), q); (q / "armor/siberie/head.json").write_text(json.dumps(e)); voir._ims.clear(); s = 0; tl = []
    for (la, ha), k in ref.items(): p = paquets(np.abs(rendu(q, "siberie", la, ha) - f).max(2) > 3); s += max(0, len(p) - k); tl += p[1:]
    print(nom, compter_(e), "morceaux en plus", s, "| tailles des morceaux détachés (points)", sorted(tl, reverse=True)[:12], flush=True)
