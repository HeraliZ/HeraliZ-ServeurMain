"""ci_nulle_part.json : nos blocs posés dans aucun monde (24/12), huit par image, les grands seuls : pour que le propriétaire choisisse sur photo."""
import json
from pathlib import Path
R = Path("/home/user/HeraliZ-ServeurMain"); D = R / "outils/capture/scripts"; S = Path("@ATELIER@")
d = json.load(open(S / "tri/props/nulle_part.json")); GARDES = {"corps", "sable_desert", "sable_desert_ombre", "t7_coffre_armes", "t7_conteneur_heraliz", "t7_mallette", "t7_reliquaire", "ascenseur_machine", "noeud_corde", "pont_corde", "pont_corde_tete"}
b = [k for k in d if not k.startswith(("crac:", "airstrike:")) and k.split(":")[1] not in GARDES]
G = {"moulin_corps_0", "moulin_corps_use_0", "moulin_ailes", "moulin_ailes_usees", "roue_aubes", "eolienne", "eolienne_moderne", "eolienne_moderne_usee", "mat_antenne", "chateau_eau", "chevalet_pompage", "grue_tour", "decanteur", "lumiere_phare", "transition_seal", "sliding_blast_door", "grande_cascade"}
SEUL = {"moulin_corps_1", "moulin_corps_2", "moulin_corps_use_1", "moulin_corps_use_2"}
petits = sorted((k for k in b if k.split(":")[1] not in G | SEUL), key=lambda k: (k.split(":")[0], k)); grands = sorted(k for k in b if k.split(":")[1] in G)
t = json.loads((D / "ci_dix_tenues.json").read_text(encoding="utf-8")); debut = []
for e in t["etapes"]:
    if "persos" in e: break
    debut.append(e)
E = [{"fov": 60}]; Y = -60; X0, Z0 = 5000, 3000; ordre = {}
for g in range(0, len(petits), 8):
    x0 = X0 + g // 8 * 96; n = "p%02d" % (g // 8); ordre[n] = petits[g:g + 8]
    E += [{"console": "execute in minecraft:overworld run tp @j %s %s %s 0 14" % (x0 + 11, Y + 2.2, Z0 - 10)}, {"attendre": 45}, {"console": "execute in minecraft:overworld run fill %d %d %d %d %d %d minecraft:smooth_stone" % (x0 - 1, Y, Z0 + 1, x0 + 22, Y + 1, Z0 + 1)}]
    E += [{"console": "execute in minecraft:overworld run setblock %d %d %d %s" % (x0 + k * 3, Y, Z0, i)} for k, i in enumerate(petits[g:g + 8])] + [{"regard": [0, 14]}, {"attendre": 40}, {"capture": n}]
for k, i in enumerate(grands):
    x0 = X0 + k * 160; z0 = Z0 + 1000; n = "g%02d" % k; ordre[n] = [i]
    E += [{"console": "execute in minecraft:overworld run tp @j %s %s %s 0 -8" % (x0 + 0.5, Y + 1, z0 - 26)}, {"attendre": 60}, {"console": "execute in minecraft:overworld run setblock %d %d %d %s" % (x0, Y + (6 if "ailes" in i else 0), z0, i)}, {"regard": [0, -8]}, {"attendre": 45}, {"capture": n}]
(D / "ci_nulle_part.json").write_text(json.dumps({"_lisez_moi": ["Nos blocs posés dans aucun monde (relevé du 24/12) : pour choisir sur photo lesquels garder."], "ordre": ordre, "depart": t.get("depart", 120),
    "options": {"monde": "plat", "vue": 6, "largeur": 1600}, "etapes": debut + E + [{"fin": True}]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print(len(petits), "petits,", len(grands), "grands,", len(E), "étapes")
