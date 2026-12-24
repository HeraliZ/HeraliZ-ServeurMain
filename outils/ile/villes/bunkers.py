"""Souterrains de l'île : Bunker des Bois, Bunker du Pic, Mine de la Combe, abris et égouts : poses, chemins d'accès et points de vue pour le vrai jeu.

Bois et Pic : `quarts=3`, entrée à l'est, où arrivent les chemins C1 et C3 ; hauteurs imposées (le sol de la cour et de l'aire est au niveau du plateau). Le volume apporte
sa colline ou son piton (`v.notes["sol"] = "enterre"`). Au Pic, la baie de l'observatoire regarde au sud, au-dessus de la falaise."""

VOIES = [
    {"classe": "chemin", "points": [[-273.45, 206.55], [-272.0, 199.0], [-270.0, 191.0], [-270.5, 184.0], [-275.5, 179.5]]},
    {"classe": "chemin", "points": [[375.0, -640.0], [371.5, -631.0], [370.0, -622.0], [370.5, -613.5]]},
]

POSES = [
    ["bunker_bois", 0, -427, 130, 3, {"y": 100}],
    ["bunker_pic", 0, 282, -636, 3, {"y": 131}],
]

VUES = [
    ["bois_entree", -274.5, 102.62, 180.5, 90, -2],
    ["bois_ecluse", -310.5, 98.62, 180.5, 90, -2],
    ["bois_hall", -327.6, 98.62, 180.5, 90, 5],
    ["bois_armurerie", -330.8, 98.62, 149.4, 75, 8],
    ["bois_armurerie_allee", -346.4, 98.62, 156.6, 260, 8],
    ["bois_labo", -374.6, 98.62, 179.6, 125, 8],
    ["bois_serveurs", -371.6, 92.62, 154.5, 272, 5],
    ["bois_serveurs_travee", -349.7, 92.62, 148.6, 60, 6],
    ["bois_archives", -340.5, 92.62, 205.5, 90, 4],
    ["bois_archives_domino", -356.6, 92.62, 205.5, 86, 10],
    ["bois_commandement_galerie", -350.4, 92.62, 180.5, 90, 14],
    ["bois_commandement", -353.5, 86.62, 171.5, 40, -2],
    ["bois_bureau", -323.6, 92.62, 189.6, 60, 14],
    ["bois_refectoire", -323.7, 86.62, 211.4, 140, 8],
    ["pic_aire", 381, 133.62, -587.5, 90, -6],
    ["pic_ecluse", 356.5, 133.62, -587.5, 90, -4],
    ["pic_caverne", 335.5, 133.62, -587.5, 90, -6],
    ["pic_passerelle", 333, 141.62, -573, 145, 14],
    ["pic_labo", 316.6, 133.62, -618, 80, 8],
    ["pic_serveurs", 303.5, 133.62, -587.5, 90, 2],
    ["pic_archives", 303, 141.62, -596.5, 95, 5],
    ["pic_specimens", 309.5, 125.62, -573, 230, 6],
    ["pic_salle_blanche", 336.4, 133.62, -627.4, 50, 10],
    ["pic_controle", 331.6, 141.62, -626.4, 30, 6],
    ["pic_observatoire", 321.5, 149.62, -564.5, 5, 4],
    ["pic_falaise", 338, 150, -478, 180, 2],
    ["bois_colline", -250, "+34", 250, 140, 24],
]
