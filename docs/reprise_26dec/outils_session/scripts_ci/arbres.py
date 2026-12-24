"""ci_arbres.json : /arbres nouveaux et /arbres anciens au même endroit, dans la même partie (nouveaux, anciens, nouveaux, anciens) : le coût exact des
seuls arbres, sans écart de machine ni de lancement."""
import json
from pathlib import Path
D = Path("/home/user/HeraliZ-ServeurMain/outils/capture/scripts")
f = json.loads((D / "ci_fluidite.json").read_text(encoding="utf-8"))
E = [{"attendre": 60}, {"fermer": True}, {"attendre": 20}, {"console": "gamemode spectator @j"}, {"cacher_hud": True}, {"console": "cycle pause"}, {"commande": "arbres"}, {"attendre": 20}]
L = [("dedans", 639.5, 72, 481.5, 140, -14), ("cimes", 560.5, 73, 440.5, 215, -38), ("lisiere", 560.5, 73, 440.5, 200, -4), ("neige", -160.5, 82, -1660.5, 20, 0)]
for n, x, y, z, yaw, pitch in L:
    E += [{"console": "cycle heure 12:00"}, {"console": "weather clear 100000"}, {"console": "execute in minecraft:overworld run tp @j %s %s %s %s %s" % (x, y, z, yaw, pitch)}, {"attendre": 300}, {"regard": [yaw, pitch]}]
    for tour in (1, 2):
        for quoi in ("nouveaux", "anciens"):
            E += [{"commande": "arbres " + quoi}, {"attendre": 260}, {"console": "cycle heure 12:00"}, {"attendre": 40}, {"mesurer": "%s_%s_%d" % (n, quoi, tour), "secondes": 8}]
            if tour == 1: E += [{"capture": "a_%s_%s" % (n, quoi)}]
E += [{"commande": "arbres nouveaux"}, {"attendre": 60}, {"fin": True}]
o = {k: v for k, v in f["options"].items() if k != "avant_apres"}
(D / "ci_arbres.json").write_text(json.dumps({"_lisez_moi": ["/arbres nouveaux et /arbres anciens au même endroit, dans la même partie (deux tours) : coût exact des nouveaux arbres (branches et feuilles), sans écart de machine."],
                                              "depart": f.get("depart", 200), "options": o, "etapes": E}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(E), "étapes")
