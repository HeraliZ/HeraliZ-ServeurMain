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

# points de vue pour les images et l'essai en vrai jeu : nom, x, y des yeux, z, lacet, tangage
VUES = [
    ["plateforme_arrivee", -1872, 70, 397, 160, -10], ["plateforme_ponton", -1890.5, 65.7, 357.5, 205, -28], ["plateforme_pont_principal", -1891, 82.7, 355, 218, -6], ["plateforme_derrick", -1890, 97.7, 340, 228, -14],
    ["plateforme_helisurface", -1899, 106.7, 342, 140, 8], ["plateforme_refectoire", -1899, 82.7, 351, 128, 6], ["plateforme_commande", -1912.5, 97.7, 326.5, 238, 8], ["plateforme_porte_rouge", -1887, 74.7, 344.5, 270, 0],
    ["plateforme_salle_rouge", -1875, 74.7, 349.5, 228, 10], ["labo_ponton", 1809, 66, 1760, 215, 2], ["labo_dehors", 1897, 44, 1780, 138, 12], ["labo_escalier", 1838.6, 49.7, 1723.6, 20, 24], ["labo_dome", 1831, 30.7, 1733, 222, -12],
    ["labo_paillasses", 1827, 30.7, 1706.4, 215, 4], ["labo_bassin", 1860, 33.5, 1714, 320, 18], ["labo_module_noye", 1803.5, 30.7, 1748.5, 20, 16], ["labo_porte_bleue", 1803.5, 30.7, 1705, 180, 0], ["labo_chambre_forte", 1811.5, 30.7, 1700.4, 138, 8],
    ["phare", -1408, "+1.7", 1522, 70, -14], ["cargo", -880, "+1.7", 1640, 70, -8],
]
