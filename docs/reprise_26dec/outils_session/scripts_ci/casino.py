"""Machines du casino dans le vrai jeu : vues de la salle (de face, de trois quarts, de loin), puis en jeu. Arguments : machines."""
import json, sys
from pathlib import Path
R = Path("/home/user/HeraliZ-ServeurMain")
M = sys.argv[1:] or ["blackjack", "roulette"]
W = "execute in heralisz:spawn run "
E = [{"console": c} for c in ("gamerule doMobSpawning false", "gamerule doDaylightCycle false", "gamemode spectator @j", W + "tp @j -61 275 2 0 0")]
E += [{"attendre": 100}, {"console": "gamemode creative @j"}, {"console": W + "fill -72 264 -8 -50 264 14 minecraft:dark_oak_planks"}, {"console": W + "fill -72 265 -8 -50 272 13 minecraft:air"},
      {"console": W + "fill -72 265 14 -50 272 14 minecraft:polished_blackstone_bricks"}, {"console": W + "fill -72 270 -8 -50 270 13 minecraft:light[level=13]"},
      {"console": W + "tp @j -61 265 2 0 0"}, {"attendre": 100}, {"fermer": True}, {"cacher_hud": True}]
for m in M:
    E += [{"cacher_hud": True}, {"console": W + "fill -70 265 4 -52 269 12 minecraft:air"}, {"attendre": 8}, {"console": W + "setblock -61 265 6 heralizcasino:" + m}, {"attendre": 20}]
    for n, (x, z, l, t) in {"face": (-60.5, 1.4, 0, 14), "cote": (-63.9, 2.2, -38, 16), "loin": (-55.4, -3.4, 30, 8)}.items():
        E += [{"console": W + "tp @j %.1f 265 %.1f %d %d" % (x, z, l, t)}, {"attendre": 26}, {"regard": [l, t]}, {"attendre": 8}, {"capture": "%s_1_%s" % (m, n)}]
    E += [{"cacher_hud": False}, {"console": W + "tp @j -60.5 265 2 0 0"}, {"attendre": 20}, {"bloc": [-61, 265, 6]}, {"attendre": 70}, {"capture": m + "_2_jeu"}, {"fermer": True}, {"attendre": 15}]
E += [{"fin": True}]
(R / "outils/capture/scripts/ci_casino.json").write_text(json.dumps({"_lisez_moi": ["Machines du casino : vues de la salle (face, trois quarts, loin), puis écran de jeu ouvert. Écrit par un programme de l'atelier du 24/12."],
    "options": {"banc": True, "largeur": 1920}, "depart": 120, "etapes": E}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print(len(E), M)
