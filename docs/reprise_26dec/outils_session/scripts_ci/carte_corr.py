"""Corrections de la carte dans le vrai jeu : photos avant, pose de toutes les corrections, photos après, annulation d'une seule, liste."""
import json, sys
from pathlib import Path
R = Path("/home/user/HeraliZ-ServeurMain"); S = Path("@ATELIER@"); D = R / "serveur/config/heraliz_carte/corrections"
vues = {}
for e in ("carte_nature", "carte_routes"):
    f = S / e / "vues.json"
    if f.exists(): vues.update(json.loads(f.read_text()))
ids = sorted(f.stem for f in D.glob("*.json")); choix = sys.argv[1:] or ids
def vue(i):
    if i in vues: return vues[i]
    c = json.loads((D / (i + ".json")).read_text())["changements"]; xs, ys, zs = zip(*[p[:3] for p in c])
    l = max(max(xs) - min(xs), max(zs) - min(zs)); h = min(34, 9 + l * .28); r = min(60, 8 + l * .45)
    return [(min(xs) + max(xs)) / 2, max(ys) + h, (min(zs) + max(zs)) / 2 - r, 0, 38]
def photo(i, quand):
    x, y, z, lacet, tangage = vue(i)
    return [{"console": "execute in minecraft:overworld run tp @j %.1f %.1f %.1f %g %g" % (x, y, z, lacet, tangage)}, {"attendre": 130}, {"regard": [lacet, tangage]}, {"attendre": 12}, {"capture": "%s_%s" % (i, quand)}]
E = [{"attendre": 60}, {"fermer": True}, {"attendre": 20}, {"console": "gamemode spectator @j"}, {"cacher_hud": True}, {"console": "cycle pause"}, {"console": "cycle heure 12:00"}, {"console": "weather clear 100000"}, {"console": "carte corrections"}]
for i in choix: E += photo(i, "avant")
E += [{"console": "carte corrections poser tout"}, {"attendre": 700}, {"console": "carte corrections"}, {"attendre": 40}]
for i in choix: E += photo(i, "apres")
E += [{"console": "carte corrections annuler " + choix[-1]}, {"attendre": 100}, {"console": "carte corrections"}, {"attendre": 20}] + photo(choix[-1], "annulee")
E += [{"console": "carte corrections poser " + choix[-1]}, {"attendre": 60}, {"console": "diag etat"}, {"attendre": 40}, {"console": "save-all flush"}, {"attendre": 200}, {"fin": True}]
(R / "outils/capture/scripts/ci_carte_corrections.json").write_text(json.dumps({"_lisez_moi": ["Corrections de la carte (serveur/config/heraliz_carte/corrections) : photo de chaque endroit, pose de tout, nouvelle photo, annulation d'une seule. Écrit par un programme de l'atelier du 24/12."],
    "options": {"vue": 8, "largeur": 1600}, "depart": 120, "etapes": E}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(E), "étapes,", len(choix), "corrections,", sum(i in vues for i in choix), "points de vue donnés")
