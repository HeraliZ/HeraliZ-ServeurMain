"""ci_combinaisons.json : les cinq combinaisons de près, puis leur version lointaine à l'œil et à la lunette (monde plat).
ci_arbres_neige.json : les blocs de neige accrochés dans les arbres, nouveaux arbres et anciens, au même endroit (carte)."""
import json
from pathlib import Path
D = Path("/home/user/HeraliZ-ServeurMain/outils/capture/scripts")
t = json.loads((D / "ci_dix_tenues.json").read_text(encoding="utf-8"))
P = next(e["persos"] for e in t["etapes"] if "persos" in e and len(e["persos"]) >= 4)[:4]
debut = []
for e in t["etapes"]:
    if "persos" in e: break
    debut.append(e)
E = list(debut)
for c in ("hazmat", "hazmat_renforce", "arctique", "arctique_renforcee", "plongee"):
    k = {"persos": P[:3], "objets": {"chest": "heraliz_armory:%s_suit" % c}, "ecart": 1.35}
    E += [{"fov": 45}, dict(k, distance=5.2, lacet=22), {"attendre": 25}, {"capture": "c_%s_1_face" % c}, dict(k, distance=5.2, lacet=200), {"attendre": 25}, {"capture": "c_%s_2_dos" % c},
          {"fov": 30}, dict(k, distance=22, lacet=22), {"attendre": 25}, {"capture": "c_%s_3_22_blocs" % c}, dict(k, distance=28, lacet=22), {"attendre": 25}, {"capture": "c_%s_4_28_blocs" % c}]
E += [{"fin": True}]
s = dict(t); s["_lisez_moi"] = ["Les cinq combinaisons (hazmat, arctique, plongée) : de face, de dos, puis juste avant et juste après le passage à leur version lointaine (24 blocs)."]; s["etapes"] = E
(D / "ci_combinaisons.json").write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print("combinaisons", len(E), s["options"], debut)

E = [{"attendre": 60}, {"fermer": True}, {"attendre": 20}, {"console": "gamemode spectator @j"}, {"cacher_hud": True}, {"console": "cycle pause"}, {"console": "cycle heure 12:00"}, {"console": "weather clear 100000"}]
L = [("cime_15_blocs", -149.5, 98, -1640.5, 0, -4), ("arbre_entier", -149.5, 92, -1652.5, 0, -8), ("cime_dessus", -140.5, 108, -1636.5, 40, 18),
     ("a_hauteur_de_tete", -282.5, 83, -2049.5, 0, 0), ("a_hauteur_de_tete_2", -274.5, 84, -2040.5, 90, 0), ("foret_de_neige", -160.5, 82, -1660.5, 20, 0)]
for n, x, y, z, yaw, pitch in L:
    E += [{"console": "execute in minecraft:overworld run tp @j %s %s %s %s %s" % (x, y, z, yaw, pitch)}, {"attendre": 220}, {"regard": [yaw, pitch]}]
    for quoi in ("nouveaux", "anciens"):
        E += [{"commande": "arbres " + quoi}, {"attendre": 160}, {"capture": "n_%s_%s" % (n, quoi)}]
E += [{"commande": "arbres nouveaux"}, {"attendre": 40}, {"fin": True}]
(D / "ci_arbres_neige.json").write_text(json.dumps({"_lisez_moi": ["Neige accrochée dans les arbres : à chaque endroit, les nouveaux arbres puis les anciens. Un cube de neige des anciens doit toujours donner des paquets de neige chez les nouveaux, jamais du vide."],
    "depart": 120, "options": {"vue": 8, "largeur": 1920}, "etapes": E}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print("neige", len(E))
