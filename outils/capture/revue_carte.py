"""Revue de toute la carte en photos (29/12, demande du propriétaire : « passer en revue toute la map, prendre des photos et juger visuellement »).

    python outils/capture/revue_carte.py <dossier de la carte fabriquée, avec poses.json>

Écrit dans outils/capture/scripts/ des scripts joués par le workflow « Vrai jeu automatique » :
- ci_revue_ciel_N.json : toute l'île vue de biais, un point tous les PAS blocs partout où il y a de la terre, deux regards opposés par point ;
- ci_revue_bat_N.json  : un bâtiment de chaque modèle (tous les anciens, les fabriqués des villes et des zones, un choix ailleurs) : devant sa porte,
  dedans juste après la porte et, pour les anciens, du fond vers la porte. Vision nocturne allumée pour voir les intérieurs.
Les vues se rangent par nom : ciel_<x>_<z>_<a|b>, bat_<lieu>_<modèle>_<1devant|2dedans|3retour>. À relancer après toute nouvelle fabrication de l'île."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
SCRIPTS = ICI / "scripts"
PAS, PAR_SCRIPT_CIEL, PAR_SCRIPT_BAT = 192, 66, 62
VEC = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
RARES = {"petits_lieux": 30, "zx_bord_route": 24, "mirage": 28, "hameaux": 24, "prison": 14, "camping": 8}      # lieux aux très nombreux petits modèles : un choix
DEBUT = [{"attendre": 60}, {"fermer": True}, {"attendre": 20}, {"console": "gamemode spectator @j"}, {"cacher_hud": True}, {"console": "cycle pause"},
         {"console": "cycle heure 12:00"}, {"console": "weather clear 100000"}]


def lacet(dx, dz):
    return {(0, 1): 0, (-1, 0): 90, (0, -1): 180, (1, 0): 270}[(dx, dz)]


def ecrire(nom, lisez, etapes):
    d = {"_lisez_moi": lisez, "options": {"vue": 8, "largeur": 1600, "carte": "carte-ile"}, "depart": 120, "etapes": etapes}
    (SCRIPTS / nom).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf8")
    return sum("capture" in e for e in etapes)


def ciel():
    T = np.load(ICI.parent / "ile/terrain/terrain.npz"); terre = (T["h"] >= 62) & ~(T["eau"] > -90); pts = []
    for z in range(-2048 + PAS // 2, 2048, PAS):
        for x in range(-2048 + PAS // 2, 2048, PAS):
            if terre[z + 2008:z + 2088, x + 2008:x + 2088].mean() > 0.25: pts.append((x, z))
    n = 0
    for k in range(0, len(pts), PAR_SCRIPT_CIEL):
        e = list(DEBUT)
        for x, z in pts[k:k + PAR_SCRIPT_CIEL]:
            e += [{"console": "execute in minecraft:overworld run tp @j %d.5 150 %d.5 45 30" % (x, z)}, {"attendre": 150}]
            for a, la in (("a", 45), ("b", 225)):
                e += [{"console": "execute in minecraft:overworld positioned %d.5 0 %d.5 positioned over motion_blocking_no_leaves run tp @j ~ ~30 ~ %d 30" % (x, z, la)},
                      {"attendre": 20}, {"regard": [la, 30]}, {"attendre": 14}, {"capture": "ciel_%+05d_%+05d_%s" % (x, z, a)}]
        n += ecrire("ci_revue_ciel_%d.json" % (k // PAR_SCRIPT_CIEL + 1),
                    ["Revue de la carte (29/12) : l'île vue de biais, un point tous les %d blocs, deux regards opposés. Écrit par outils/capture/revue_carte.py." % PAS], e)
    return len(pts), n


def batiments(poses):
    m = collections.OrderedDict()
    for p in sorted(poses, key=lambda p: (p["ville"], p["nom"], p["x"], p["z"])):
        if p["taille"][0] and p["notes"].get("entrees"): m.setdefault(p["nom"], p)
    choix, vu = [], collections.Counter()
    for nom, p in m.items():
        ancien = nom.startswith("ancien")
        if not ancien:
            if p["taille"][0] * p["taille"][2] < 48 or p["taille"][1] < 5: continue
            if p["ville"] in RARES:
                vu[p["ville"]] += 1
                if vu[p["ville"]] > RARES[p["ville"]]: continue
        choix.append((p, ancien))
    n = 0
    for k in range(0, len(choix), PAR_SCRIPT_BAT):
        e = list(DEBUT) + [{"console": "effect give @j minecraft:night_vision infinite 0 true"}]
        for p, ancien in choix[k:k + PAR_SCRIPT_BAT]:
            ent = next((q for q in p["notes"]["entrees"] if q.get("principale")), p["notes"]["entrees"][0])
            ox, oz = VEC[ent["face"]]; x, y, z = (ent["p"][i] + p[c] for i, c in enumerate("xyz")); nom = "bat_%s_%s" % (p["ville"], p["nom"])
            vues = [("1devant", 6, lacet(-ox, -oz), -4, 150), ("2dedans", -1.5, lacet(-ox, -oz), 8, 30)] + ([("3retour", -6, lacet(ox, oz), 5, 30)] if ancien else [])
            for suite, d, la, ta, attente in vues:
                e += [{"console": "execute in minecraft:overworld run tp @j %.1f %.2f %.1f %d %d" % (x + .5 + ox * d, y, z + .5 + oz * d, la, ta)}, {"attendre": attente},
                      {"regard": [la, ta]}, {"attendre": 14}, {"capture": "%s_%s" % (nom, suite)}]
        n += ecrire("ci_revue_bat_%d.json" % (k // PAR_SCRIPT_BAT + 1),
                    ["Revue de la carte (29/12) : un bâtiment de chaque modèle, devant sa porte, dedans, et du fond vers la porte pour les anciens. Vision nocturne.",
                     "Écrit par outils/capture/revue_carte.py sur les poses de la carte fabriquée."], e)
    return len(choix), n


if __name__ == "__main__":
    for f in SCRIPTS.glob("ci_revue_*.json"): f.unlink()
    print("ciel : %d points, %d vues" % ciel())
    print("bâtiments : %d, %d vues" % batiments(json.load(open(Path(sys.argv[1]) / "poses.json", encoding="utf8"))))
    print(sorted(f.name for f in SCRIPTS.glob("ci_revue_*.json")))
