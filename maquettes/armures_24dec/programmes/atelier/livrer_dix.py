"""Assets finaux des dix tenues : 11 pièces rangées dans la texture de leur tenue, puis toutes les pièces allégées. Écrit dans armures/dix/final."""
import shutil, sys
from alleger2 import *
import loger
SORT = loger.SORT; FIN = SORT.parents[1] / "final/heraliz_armory"; DIX_ = ("citadin", "ranger", "gardien", "cobra", "siberie", "vipere", "belier", "blizzard", "ours", "mastodonte", "meute", "rescape", "woodland")
NEUF_ = dict(citadin=("vest", "hands", "knees"), ranger=("hands", "knees"), gardien=("face",), siberie=("face",), vipere=("face",), belier=("knees",), blizzard=("knees",), mastodonte=("face",))
R_ = {("siberie", "head"): [(r"ghillie_laniere", -1), (r"harnais", 3), (r"coque_tr_b", 0)], "bandana": [(r"bandana_(pan|ourlet)_tr", 0), (r"bandana_(noeud|bout)", 3)], "cheche": [(r"cheche_.*_trb", 0), (r"cheche_pointe_trh", 0)]}
def main():
    shutil.rmtree(FIN, ignore_errors=True); T = {}
    for n in DIX_:
        im, O, peint, k = loger.occupe(n); O = O | peint; neuves = {}
        for p in NEUF_.get(n, ()): neuves[p] = loger.loger(n, p, im, O, k); assert neuves[p], (n, p, "plus de place")
        if neuves: q = FIN / f"textures/models/armor/{n}.png"; q.parent.mkdir(parents=True, exist_ok=True); im.save(q, optimize=True)
        for p in PC_:
            f = AVANT / f"armor/{n}/{p}.json"; d = neuves.get(p) or (json.loads(f.read_text()) if f.exists() else None)
            if d is None: continue
            t = json.dumps(d); d["_piece"] = p; e = alleger(d, R_.get((n, p)) or (R_["bandana"] if "bandana_pan" in t else R_["cheche"] if "cheche_tour" in t else None)); e.pop("_piece", None); d.pop("_piece", None); a, b = (compter_(d), compter_(d, True)), (compter_(e), compter_(e, True)); T[(n, p)] = (*a, *b, p in neuves)
            if p in neuves or b[0] < a[0]: g = FIN / f"armor/{n}/{p}.json"; g.parent.mkdir(parents=True, exist_ok=True); g.write_text(json.dumps(e, indent=1, ensure_ascii=False), encoding="utf-8")
        s = [x for (m, p), x in T.items() if m == n]; av = [x for x in s if not x[4]]; print(f"{n:11s} aujourd'hui {sum(x[0] for x in av):4d} près {sum(x[1] for x in av):4d} loin | avec les pièces neuves {sum(x[0] for x in s):4d} / {sum(x[1] for x in s):4d} | livré {sum(x[2] for x in s):4d} / {sum(x[3] for x in s):4d}   " + " ".join(f"{p}{'*' if x[4] else ''} {x[0]}>{x[2]}" for (m, p), x in T.items() if m == n), flush=True)
    (FIN.parent / "comptes.json").write_text(json.dumps({f"{a}/{b}": v for (a, b), v in T.items()}))
PC_ = ("head", "face", "chest", "vest", "hands", "legs", "knees", "feet")
if __name__ == "__main__": main()
