"""Port-Margot, le bord de l'eau (l'urbaniste dessine la ville dans villes/port.py).

PLACE PRISE ICI (le reste est à la ville) : x -1505 à -1281, z 400 à 507, puis la rangée des entrepôts jusqu'à z 540 environ entre x -1505 et -1395.
Tout le terre-plein est plat à y 65. Quai ouest (commerce) : x -1489 à -1393, bord à z 461. Darse des pêcheurs : x -1393 à -1362, z 440 à 515 (la cale de l'atelier naval y descend).
Quai est (pêche et passagers) : x -1361 à -1297, bord à z 475. Jetée est vers le nord, feu rouge ; jetée ouest, feu vert. Les rues de la ville arrivent au sud, vers z 505."""

Y = 65
VOIES = []
# points de vue pour les images et l'essai en vrai jeu : nom, x, y des yeux, z, lacet, tangage
VUES = [
    ["depuis_la_mer", -1408, 72, 415, 10, 4], ["quai_ouest", -1398, 67.7, 466, 90, -6], ["remorqueur", -1488, 68.7, 465, 245, 0], ["conteneurs", -1401.5, 67.7, 483.5, 90, -6],
    ["darse", -1359.5, 67.7, 482.5, 70, 0], ["quai_est", -1302, 67.7, 480, 100, 0], ["jetee_feu", -1293, 68.7, 452, 180, -4],
]
POSES = []


def _p(nom, graine, x, z, quarts=0, **o):
    POSES.append([nom, graine, x, z, quarts, {"y": Y, **o}])


# quai ouest et sa cour (grille de 16)
for i in range(6):
    _p("quai_module", i, -1489 + 16 * i, 461, 2, echelle=i % 2 == 0, lampe=i % 2 == 1)
_p("conteneurs_pile", 0, -1489, 475)
_p("conteneurs_pile", 3, -1457, 475)
_p("portique_conteneurs", 0, -1457, 475, 0, chevauche=True)
for i, (x, z) in enumerate(((-1425, 475), (-1409, 475), (-1425, 491), (-1409, 491))):
    _p("terre_plein", (0, 2, 3, 5)[i], x, z)
_p("grue_quai", 0, -1441, 461 - 22, 2, chevauche=True)
# quai est
for i in range(4):
    _p("quai_module", 6 + i, -1361 + 16 * i, 475, 2, echelle=i % 2 == 1, lampe=i % 2 == 0)
    _p("terre_plein", (6, 1, 7, 4)[i], -1361 + 16 * i, 489)
_p("terre_plein", 7, -1297, 475, vide=True)
# jetées : est (parapet à l'est), ouest (parapet à l'ouest), et leurs feux
for i in range(4):
    _p("jetee_module", i, -1297, 459 - 16 * i, 1)
_p("feu_jetee", 0, -1295, 402, 0, couleur="rouge")
for i in range(3):
    _p("jetee_module", 4 + i, -1502, 459 - 16 * i, 3)
_p("terre_plein", 8, -1505, 475, vide=True, sol="eau")
_p("feu_jetee", 1, -1500, 418, 0, couleur="vert")
# darse des pêcheurs, entre les deux quais, jusqu'à la cale de l'atelier naval (posé par la ville en -1392, 516)
_p("darse_pecheurs", 0, -1393, 440, 0)
_p("remise_bateaux", 0, -1413, 493, 3, chevauche=True)                     # sur le quai ouest, sa cale descend dans la darse
# bateaux : posés sur l'eau (62), flanc contre les défenses ; le voilier dans la darse, contre le quai est
for nom, x, z, q in (("remorqueur", -1484, 449, 0), ("chalutier", -1358, 463, 0), ("vedette", -1322, 466, 0), ("voilier", -1373, 484, 1)):
    POSES.append([nom, 0, x, z, q, {"y": 62, "chevauche": True}])
