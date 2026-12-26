"""Places déjà prises (routes, rails, bâtiments de toutes les listes de villes/) -> cache/voies.npz, pour que gradins.py n'y mette pas de falaise.  python voies.py ; python voies.py plan : ce que le dernier plan a posé -> cache/occupe_plan.npz (bord.py)"""
import pickle
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent), str(ICI)]


def main():
    import assembler as AS
    import registre as R
    o = np.zeros((4096, 4096), bool)
    for f in ("plan.pkl", "plan_routes.pkl"):
        p = ICI.parent / "cache" / f
        if not p.exists(): continue
        try: d = pickle.load(open(p, "rb")); T = d.get("T", d); q = T["occupe"]; o |= (q > 0) & (q < 8); print(f, int(((q > 0) & (q < 8)).sum()), "cases de voie")
        except Exception as e: print(f, type(e).__name__, e)  # noqa: BLE001,E701
    R.charger(); n = 0
    for nom, _, poses in AS.lire_villes():
        for q in poses:
            b = R.TOUS.get(q[0])
            if b is None: continue
            L, _, D = b["taille"]
            if q[4] % 2: L, D = D, L
            x, z = int(q[2]) + 2048, int(q[3]) + 2048; o[max(0, z - 2):z + D + 2, max(0, x - 2):x + L + 2] = True; n += 1
    print(n, "bâtiments,", int(o.sum()), "cases prises"); np.savez_compressed(ICI / "cache/voies.npz", voies=np.packbits(o))


def lire():
    f = ICI / "cache/voies.npz"
    return np.unpackbits(np.load(f)["voies"]).reshape(4096, 4096) if f.exists() else None


def du_plan():
    """Tout ce que le dernier « assembler.py plan » a posé (voies, boîtes des bâtiments, objets d'aménagement) -> cache/occupe_plan.npz, pour les retouches de bord.py."""
    import assembler as AS
    P = AS.charger_plan(); o = P["T"]["occupe"] > 0
    for p in P["poses"]: o[max(0, p["z"] + 2048):p["z"] + 2048 + p["p"], max(0, p["x"] + 2048):p["x"] + 2048 + p["l"]] = True
    q = np.asarray(P.get("extra", ()), np.int64).reshape(-1, 4); x, z = q[:, 0] + 2048, q[:, 2] + 2048; k = (x >= 0) & (z >= 0) & (x < 4096) & (z < 4096); o[z[k], x[k]] = True
    print(len(P["poses"]), "bâtiments,", int(o.sum()), "cases prises"); np.savez_compressed(ICI / "cache/occupe_plan.npz", pris=np.packbits(o))


if __name__ == "__main__":
    du_plan() if "plan" in sys.argv else main()
