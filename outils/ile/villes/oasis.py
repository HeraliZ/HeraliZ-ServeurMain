"""Petite oasis : le coude de l'oued élargi en mare, palmeraie, bergerie en terre crue, puits, camp de nomades abandonné, camion ensablé, cimetière de véhicules, tombe de pierres."""
import math
import sys
from pathlib import Path

import numpy as np

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE / "batiments"), str(ILE / "villes"), str(ILE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

VOIES = [
    {"classe": "departementale", "points": [[1063, 611.5], [1060.4, 620], [1058.4, 630], [1057.4, 640], [1057.4, 650], [1058.6, 660], [1060.7, 670.1]]},     # la D1 traverse l'oasis sur un pont bas
    {"classe": "piste", "points": [[1020.8, 652], [1031, 654], [1041, 658], [1050, 661.5], [1058.6, 662.5]]},
    {"classe": "sentier", "mat": "sable", "points": [[1033, 654.5], [1037, 647], [1038.5, 638], [1036, 630], [1033, 625]]},
    {"classe": "sentier", "mat": "sable", "points": [[1062.4, 613], [1068, 614.5], [1074, 613], [1079, 611]]},
    {"classe": "sentier", "mat": "sable", "points": [[1060, 666.5], [1067, 667], [1074, 670], [1081, 670], [1087, 666]]},
]
POSES = []
VUES = []


def amenager(T, poses):
    return [], []
