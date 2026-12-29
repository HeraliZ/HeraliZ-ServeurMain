"""Éoliennes : cinq debout (on monte dans le mât jusqu'à la nacelle), une abattue ; poste technique près de l'entrée, chemins d'accès en courbe."""
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "routes"), str(ILE / "terrain")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

VOIES = [{"classe": "chemin", "points": [[731.8, -936.4], [723, -949], [708, -960], [690, -968], [668, -978], [650, -993], [641, -1012], [638, -1030]]},
         {"classe": "chemin", "points": [[708, -960], [726, -970], [744, -981], [759, -991]]},
         {"classe": "chemin", "points": [[668, -978], [650, -972], [634, -962], [621, -957]]},
         {"classe": "sentier", "points": [[690, -968], [698, -988], [701, -1010], [700, -1034]]}]
# mât de chaque éolienne : (x, z, plancher, pale en l'air ou en bas, options)
# (29/12 : le plateau a descendu de quinze blocs, terrain/cotes.py ; après toute retouche du relief : python terrain/cotes.py hauteurs)
MATS = [(636, -1044, 80, 1, {}), (700, -1048, 79, 0, {"guet": 1}), (616, -968, 80, 1, {"casse": 1}), (692, -984, 80, 0, {}), (763, -1003, 79, 1, {})]
POSES = [["eolienne", i, x - 25, z - 10, 0, dict(o, haut=a, y=y, route=1)] for i, (x, z, y, a, o) in enumerate(MATS)] + \
        [["eolienne_couchee", 0, 636, -944, 0, {"route": 1}], ["eolienne_poste", 0, 727, -968, 1, {"route": 1}]]
VUES = [["entree", 736, "+1.7", -930, 150, -8], ["couchee", 668, "+3", -910, 170, 4], ["pied", 692, "+1.7", -962, 180, -42], ["haut", 730, "+42", -930, 130, 14], ["nacelle", 699.2, 121.7, -1052.5, 350, 6], ["poste", 720, "+1.7", -952, 235, -2],
        ["mat_couche_dedans", 649, 81.6, -930.5, 270, 0]]


def amenager(T, poses):
    from _industrie import Dehors
    d = Dehors(T, 77)
    d.fenetre(560, -1100, 820, -890)[...] = d.fenetre(560, -1100, 820, -890)
    # clôture du poste, câbles, camionnette d'entretien, bivouac d'un guetteur au pied de l'éolienne du nord
    d.cloture([(716, -973), (744, -973), (744, -942)], trous=[(730, -973, 3)], casse=.1)
    for x, z, t, f in ((718, -944, "l:vehicules_camionnette_verte", "s"), (712, -970, "touret_cable", "s"), (708, -954, "l:t2_caisse_outils", "s"), (706, -1040, "tente_igloo", "s"), (704, -1036, "l:t4_sac_a_dos", "o"), (710, -1036, "l:t2_materiel_camping", "s"),
                       (629, -1034, "=d:tas_fer[taille=moyen]", "s"), (757, -994, "l:t3_caisse_securite_civile", "e"), (690, -935, "=u:epave_retournee", "s"), (664, -912, "l:t3_sac_carabine", "s"), (610, -958, "l:t2_brouette", "s"), (686, -976, "=d:banc_parc_casse", "s")):
        d.pres(x, z, t, f, 4, pente=1)
    return d.rendre()
