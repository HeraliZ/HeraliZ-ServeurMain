"""Bâtiments de l'ancienne carte, repris un par un (28/12, 22 h) : chacun entre dans le registre sous son nom `ancien_<x>_<z>` (le milieu de sa place sur l'ancienne
carte), avec sa vraie emprise, porte d'entrée au sud. Catalogue : anciennes/catalogue.py ; couleurs : anciennes/couleurs.json ; reprise : anciennes/reprise.py.
Sans l'ancienne carte (cache/ancienne/, Release « carte-loot »), rien n'est inscrit : les villes d'aujourd'hui n'en ont pas besoin."""
import os
import sys
from pathlib import Path

import registre as R

_A = Path(__file__).resolve().parent.parent / "anciennes"
if os.environ.get("HZ_ANCIENS", "") != "" and (_A.parent / "cache/ancienne").exists():
    if str(_A) not in sys.path:
        sys.path.insert(0, str(_A))
    import reprise
    reprise.inscrire(R)
