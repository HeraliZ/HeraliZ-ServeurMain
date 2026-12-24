"""Allers-retours en téléportation : des dizaines de morceaux de carte changés se déchargent, puis sont redemandés pendant qu'ils s'écrivent."""
import json
from pathlib import Path
M = "execute in heralisz:spawn run "
E = [{"attendre": 60}, {"fermer": True}, {"attendre": 20}, {"console": "op @j"}, {"commande": "gamemode survival"}, {"commande": "effect give @s minecraft:resistance infinite 4 true"},
     {"console": M + "tp @j -56.5 265 8.5"}, {"attendre": 120}]
livre = '{Slot:%db,id:"minecraft:written_book",Count:1b,tag:{title:"a",author:"HzCapture",pages:[\'"%s"\']}}'
for cx in range(-2, 3):                      # 25 morceaux de carte autour du point, trois coffres pleins dans chacun
    for cz in range(-2, 3):
        for k in range(3):
            E.append({"console": M + "setblock %d %d %d minecraft:chest{Items:[%s]}" % (-64 + 16 * cx + 4 + 3 * k, 270, 16 * cz + 8, ",".join(livre % (s, "x" * 120) for s in range(27)))})
E.append({"attendre": 60})
for k in range(60):
    b = "minecraft:stone" if k % 2 else "minecraft:dirt"
    E += [{"console": M + "fill -96 268 -32 -17 268 47 " + b}, {"attendre": 6}, {"console": M + "tp @j 1500.5 265 8.5"}, {"attendre": 4 + (k * 5) % 31}, {"console": M + "tp @j -56.5 265 8.5"}, {"attendre": 24}]
E += [{"attendre": 200}, {"console": "diag etat"}, {"attendre": 60}, {"capture": "z_fin"}, {"fin": True}]
p = Path("/home/user/HeraliZ-ServeurMain/outils/capture/scripts/ci_allers_retours.json")
p.write_text(json.dumps({"_lisez_moi": ["Soixante allers-retours en téléportation au-dessus de 25 morceaux de carte lourds qui changent à chaque passage : cherche « Failed to store chunk » dans le journal du serveur et lit le compteur « tronçons relus pendant leur écriture » de /diag etat. Écrit par un programme de l'atelier du 24/12."],
                         "options": {"largeur": 1280}, "depart": 120, "etapes": E}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print(len(E), "étapes")
