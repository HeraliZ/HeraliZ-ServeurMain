"""Ruines du château (-1130, 1230) : le château face à l'arrivée du chemin C12 (ouest), le passage secret qui ressort au pied de l'à-pic (est)."""
ID = "chateau"
NOM = "Ruines du château"
VOIES = [{"classe": "chemin", "points": [[-1141.3, 1200.1], [-1141.0, 1206.0], [-1137.5, 1212.0], [-1131.0, 1215.4], [-1124.5, 1216.0]]}]
# façade locale au sud -> tournée à l'ouest (1 quart) : x du monde = -1054 - z local, z du monde = 1184 + x local ; lacet du monde = lacet local + 90
POSES = [
    ["chateau_ruines", 0, -1124, 1184, 1, {"y": 130}],
    ["chateau_passage", 0, -1053, 1210, 3, {"y": 90}],
    ["chateau_esplanade", 0, -1142, 1198, 1, {"y": 130}],
]


def _l(x, z):
    """Coordonnées du monde d'un point du plan du château."""
    return round(-1054.0 - z + .0, 1), round(1184.0 + x, 1)


def _v(nom, x, y, z, lacet, tangage):
    a, c = _l(x, z)
    return [nom, a, y, c, (lacet + 90) % 360, tangage]


VUES = [
    _v("chateau_arrivee", 36, "+1.7", 88, 176, -8),
]
