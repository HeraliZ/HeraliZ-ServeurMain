"""Les dix gares de l'île, posées contre leur quai (positions calculées depuis routes/reseau.json). Chaque ville amène une rue jusqu'à la place devant sa gare."""
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
if str(ICI / "routes") not in sys.path:
    sys.path.insert(0, str(ICI / "routes"))
import cours_gares as CG  # noqa: E402

GARES = json.loads((ICI / "routes/reseau.json").read_text())["gares"]
VOIES = []
POSES = [CG.pose(g) for g in GARES if g["nom"] in CG.CHOIX]
