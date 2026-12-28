"""Observatoire : sur une petite butte (descendu de 70 blocs le 28/12 avec terrain/collines.py, puis de 38 avec terrain/buttes.py : plus de pic), au bout de la route en lacets ; parvis de gravier, belvédère au bord, instruments dehors."""
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "routes"), str(ILE / "terrain")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

VOIES = [{"classe": "place", "mat": "gravier", "y": 94.0, "points": [[-402, -616], [-392, -612], [-388, -600], [-391, -588], [-402, -584], [-403, -600]]},
         {"classe": "sentier", "points": [[-395, -592], [-397, -576], [-406, -564], [-418, -560], [-430, -563]]}]
POSES = [["observatoire", 0, -433, -622, 3, {"route": 1}]]
VUES = [["arrivee", -389, "+1.7", -594, 60, -10], ["coupole", -396, "+4", -628, 40, -8], ["dedans_telescope", -426, 100.6, -609, 270, -14], ["archives", -429, 95.6, -582, 180, 4], ["terrasse", -416.5, 105.6, -591.5, 102, 4], ["belvedere", -418, "+1.7", -561, 0, 12]]


def amenager(T, poses):
    from _industrie import Dehors
    d = Dehors(T, 12)
    d.socles(poses, largeur=2, herbe=0, loin=4, nus=())
    d.cloture([(-440, -566), (-428, -557), (-414, -555), (-402, -559), (-393, -568)], bas="d:garde_corps[north=true]" if False else "d:cloture_bois" if "heraliz_decors:cloture_bois" in __import__("blocs").DEFS else "spruce_fence", haut=None, casse=.12)
    for x, z, t, f in ((-392, -606, "l:vehicules_pick_up", "o"), (-393, -590, "l:t4_caisse_lampes", "s"), (-418, -563, "=d:banc_parc", "s"), (-412, -562, "l:t5_poste_observation", "s"), (-398, -622, "parabole_sol", "n"), (-440, -590, "l:t2_materiel_camping", "o"), (-442, -586, "tente_igloo", "o"),
                       (-444, -594, "l:t4_sac_a_dos", "o"), (-390, -580, "=d:tas_fer[taille=petit]", "s"), (-404, -628, "l:t3_caisse_securite_civile", "n")):
        d.pres(x, z, t, f, 4, pente=1)
    d.lampadaires([(-396, -614), (-390, -600), (-396, -586)], 14, 3.5, 5, .4)
    return d.rendre()
