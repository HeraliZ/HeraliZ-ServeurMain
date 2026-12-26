"""deux_cartes.py : ci_deux_cartes.json : images par seconde de l'ancienne puis de la nouvelle carte, même machine, mêmes sortes d'endroits.
Chaque endroit : [nom, vue sur l'ancienne carte, vue sur la nouvelle] ; vue = [x, "+hauteur de l'œil" ou y des pieds, z, lacet, tangage]."""
import json
from pathlib import Path
R = Path("/home/user/HeraliZ-ServeurMain")
V = [
    ["foret_dedans", [639.5, 72, 481.5, 140, -14], [-1546.1, "+1.7", 58.7, 45, -6]],
    ["foret_cimes", [560.5, 73, 440.5, 215, -38], [-173.3, "+1.7", 368.9, 284, -38]],
    ["foret_lisiere", [560.5, 73, 440.5, 200, -4], [-1189.7, "+1.7", -424.5, 32, -2]],
    ["pente", [-1699.5, 70, -476.5, -75, 2], [-1230, "+1.7", -60, 70, 0]],
    ["riviere", [-1060.5, 70, 80.5, 40, 4], [-163.6, "+1.7", -60.6, 78, 0]],
    ["neige", [-160.5, 82, -1660.5, 20, 0], [-1008.8, "+1.7", -1352.3, 182, -2]],
    ["grande_ville_1", [-269, 71.7, 1656, 270, 0], [-402, "+1.7", 1548, 180, -2]],
    ["grande_ville_2", [-269, 71.7, 1656, 180, 0], [-392, "+1.7", 1462, 160, -6]],
    ["grande_ville_3", [-269, 71.7, 1656, 90, 0], [-160, "+1.7", 1328, 180, -6]],
    ["petite_ville", [-610, 71.7, 1624, 90, 0], [141, "+1.7", 420, 320, 2]],
    ["belcourt", [-1049.5, 110, -722.5, 230, 0], [-812, "+1.7", -938, 80, 0]],
]


def vue(v, nom, tour):
    x, y, z, la, ta = v
    if isinstance(y, str):
        p = [{"console": "execute in minecraft:overworld run tp @j %.1f 140 %.1f %g %g" % (x, z, la, ta)}, {"attendre": 160},
             {"console": "execute in minecraft:overworld positioned %.1f 0 %.1f positioned over motion_blocking_no_leaves run tp @j ~ ~%.2f ~ %g %g" % (x, z, float(y[1:]) - 1.62, la, ta)}]
    else:
        p = [{"console": "execute in minecraft:overworld run tp @j %.1f %.2f %.1f %g %g" % (x, y, z, la, ta)}, {"attendre": 160}]
    p += [{"attendre": 140}, {"regard": [la, ta]}, {"console": "cycle heure 12:00"}, {"console": "weather clear 100000"}, {"attendre": 60}, {"mesurer": nom + ("" if tour == 1 else "_bis"), "secondes": 8}]
    return p + ([{"capture": nom}] if tour == 1 else [])


def etapes(k):
    e = [{"attendre": 60}, {"fermer": True}, {"attendre": 20}, {"console": "gamemode spectator @j"}, {"cacher_hud": True}, {"console": "cycle pause"},
         {"console": "cycle heure 12:00"}, {"console": "weather clear 100000"}]
    for tour in (1, 2):
        for v in V:
            e += vue(v[k], v[0], tour)
    return e + [{"console": "diag etat"}, {"attendre": 40}, {"fin": True}]


(R / "outils/capture/scripts/ci_deux_cartes.json").write_text(json.dumps({
    "_lisez_moi": ["Images par seconde de l'ancienne carte (Release « carte-loot ») puis de la nouvelle (« carte-ile »), sur la même machine, avec les mêmes",
                   "mods, aux mêmes sortes d'endroits (forêt, rivière, neige, villes), deux passages par endroit. « avant_… » : ancienne carte."],
    "options": {"vue": 8, "largeur": 1600, "carte": "carte-ile", "carte_avant": "carte-loot"}, "depart": 120, "etapes_avant": etapes(1), "etapes": etapes(2)},
    ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(V), "endroits")
