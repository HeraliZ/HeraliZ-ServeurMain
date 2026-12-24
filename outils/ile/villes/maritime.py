"""Lieux du bord de mer hors des villes : pointe du phare, cargo échoué, plateforme pétrolière, labo sous-marin.

Pointe du phare : plateau à 80 au bord de la falaise ouest ; la route D25 arrive par l'est et finit en chemin, devant le portillon du gardien puis au pied du phare.
Cargo : étrave au nord sur le sable, poupe dans l'eau, brèche côté terre (est)."""

VOIES = [
    {"classe": "chemin", "points": [[-1364, 1524], [-1376, 1527], [-1389, 1525], [-1402, 1526], [-1413, 1521], [-1423, 1516]]},
    {"classe": "sentier", "points": [[-907, 1588], [-902, 1598], [-906, 1610], [-903, 1620], [-911, 1629]]},
]

POSES = [
    ["phare", 0, -1449, 1505, 3],
    ["maison_gardien", 0, -1405, 1494, 0],
    ["cargo_echoue", 0, -940, 1600, 3, {"y": 63}],
    ["plateforme", 0, -1932, 297, 0, {"y": 80}],
    ["labo_sous_marin", 0, 1785, 1676, 0, {"y": 28}],
]
