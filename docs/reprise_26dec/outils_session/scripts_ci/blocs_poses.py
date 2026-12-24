"""ci_blocs_poses.json : chaque sorte de bloc de nos mods et des meubles posée aujourd'hui dans un monde du serveur, reposée et photographiée (grand tri du 24/12)."""
import json
from pathlib import Path
R = Path("/home/user/HeraliZ-ServeurMain"); D = R / "outils/capture/scripts"
j = json.load(open("@ATELIER@/tri/carte_vivante.json"))
b = sorted({k for m in j.values() for k in m["blocs"] if not k.startswith(("minecraft:", "crac:"))}, key=lambda k: (k.split(":")[0] == "heraliz_loot", k))
t = json.loads((D / "ci_dix_tenues.json").read_text(encoding="utf-8")); debut = []
for e in t["etapes"]:
    if "persos" in e: break
    debut.append(e)
E = [{"fov": 70}]; N, X0, Z0, Y = 20, 3000, 3000, -60
for g in range(0, len(b), N):
    x0 = X0 + (g // N) * 96
    E += [{"console": "execute in minecraft:overworld run tp @j %s %s %s 0 20" % (x0 + 13.5, Y + 4, Z0 - 9)}, {"attendre": 45},
          {"console": "execute in minecraft:overworld run fill %d %d %d %d %d %d minecraft:smooth_stone" % (x0, Y, Z0 + 1, x0 + 27, Y + 1, Z0 + 1)},
          {"console": "execute in minecraft:overworld run fill %d %d %d %d %d %d minecraft:smooth_stone" % (x0, Y, Z0 + 5, x0 + 27, Y + 1, Z0 + 5)}]
    for k, i in enumerate(b[g:g + N]): E += [{"console": "execute in minecraft:overworld run setblock %d %d %d %s" % (x0 + (k % 10) * 3, Y, Z0 + (k // 10) * 6, i)}]
    E += [{"regard": [0, 20]}, {"attendre": 45}, {"capture": "b%02da_%s" % (g // N, b[g].split(":")[0])},
          {"console": "execute in minecraft:overworld run tp @j %s %s %s 180 20" % (x0 + 13.5, Y + 4, Z0 + 15)}, {"regard": [180, 20]}, {"attendre": 30}, {"capture": "b%02db" % (g // N)}]
(D / "ci_blocs_poses.json").write_text(json.dumps({"_lisez_moi": ["Chaque sorte de bloc posée dans un monde du serveur (relevé du 24/12), 20 par image : aucun cube violet et noir attendu."], "ordre": b,
    "depart": t.get("depart", 120), "options": {"monde": "plat", "vue": 4, "largeur": 1600}, "etapes": debut + E + [{"fin": True}]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(b), "sortes,", len(E), "étapes,", (len(b) + N - 1) // N, "images")
