"""Le lieu d'un bâtiment posé (dictionnaire du plan) : pour un hameau, son propre nom (les douze sont lus ensemble sous « hameaux »)."""
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for d in (ILE, ILE / "villes"):
    if str(d) not in sys.path:
        sys.path.insert(0, str(d))


def lieu_de(p):
    import plan as PL
    if p.get("ville") != "hameaux":
        return p.get("ville") or "?"
    import hameaux as H0
    return min(H0.IDS, key=lambda i: (PL.ZONE[i]["x"] - p["x"]) ** 2 + (PL.ZONE[i]["z"] - p["z"]) ** 2)
