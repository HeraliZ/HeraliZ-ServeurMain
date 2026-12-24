"""Morts et réapparitions en série au même endroit : le morceau de carte se décharge et se recharge pendant qu'il s'écrit."""
import json
from pathlib import Path
E = [{"attendre": 60}, {"fermer": True}, {"attendre": 20}, {"console": "op @j"}, {"commande": "gamemode survival"},
     {"console": "execute in heralisz:spawn run tp @j -60.5 265 3.5"}, {"attendre": 100}]
# un morceau de carte lourd à écrire, comme une base : 120 coffres remplis
for k in range(120):
    x, y, z = -64 + k % 16, 267 + k // 32, 8 + (k // 16) % 2 * 4
    E.append({"console": "execute in heralisz:spawn run setblock %d %d %d minecraft:chest{Items:[%s]}" % (x, y, z, ",".join('{Slot:%db,id:"minecraft:written_book",Count:1b,tag:{title:"a",author:"HzCapture",pages:[\'"%s"\']}}' % (s, "x" * 150) for s in range(27)))})
E += [{"console": "execute in heralisz:spawn run setblock -61 265 6 heralizcasino:pierre_feuille_ciseaux"}, {"attendre": 60}]
for k in range(40):
    E += [{"console": "give @j minecraft:bread 1"}, {"console": "kill @j"}, {"attendre": 34 + 7 * (k % 6)}, {"reapparaitre": True}, {"attendre": 16},
          {"console": "execute in heralisz:spawn run tp @j -60.5 265 3.5"}, {"attendre": 26}, {"fermer": True}]
E += [{"attendre": 200}, {"console": "diag etat"}, {"attendre": 60}, {"capture": "z_fin"}, {"fin": True}]
p = Path("/home/user/HeraliZ-ServeurMain/outils/capture/scripts/ci_morts.json")
p.write_text(json.dumps({"_lisez_moi": ["Quarante morts au même endroit, devant 120 coffres pleins, avec deux à trois secondes sur l'écran de mort (le morceau de carte a le temps de se décharger et d'être redemandé) : cherche « Failed to store chunk » dans le journal du serveur (enregistrement raté d'un morceau de carte). Écrit par un programme de l'atelier du 24/12."],
                         "options": {"largeur": 1280}, "depart": 120, "etapes": E}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print(len(E), "étapes")
