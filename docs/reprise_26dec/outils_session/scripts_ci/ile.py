"""ile.py : photos de la nouvelle carte dans le vrai jeu, réparties en plusieurs parties qui tournent en même temps (ci_ile_1.json, ci_ile_2.json…).
Vues : $S/ile/vues_jeu.json et la liste VUES de chaque villes/<lieu>.py : [nom, x, "+hauteur de l'œil au-dessus du sol" ou y de l'œil, z, lacet, tangage] (lacet 0 = sud, 90 = ouest, 180 = nord, 270 = est ; tangage + = vers le bas)."""
import ast, json, sys
from pathlib import Path
S = Path("@ATELIER@"); R = Path("/home/user/HeraliZ-ServeurMain")
import numpy as np
T = np.load(S / "ile/terrain/terrain.npz"); T = {"h": T["h"], "n": T["n"]}      # hauteur approchée ; la vraie est prise dans le jeu (positioned over)
sol = lambda x, z: float(T["h"][int(z) + 2048, int(x) + 2048]) + 1 + float(T["n"][int(z) + 2048, int(x) + 2048]) / 8
G = {"nature": json.loads((S / "ile/vues_jeu.json").read_text())}
for f in sorted((S / "ile/villes").glob("*.py")):
    if f.name.startswith("_"): continue
    try:
        for n in ast.parse(f.read_text(encoding="utf-8")).body:
            if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "VUES" for t in n.targets):
                G[f.stem] = [["%s_%s" % (f.stem, str(v[0])), *v[1:]] for v in ast.literal_eval(n.value)]
    except Exception as e: print("vues illisibles :", f.name, repr(e)[:80])
f = S / "props/garnir/vues_garnies.json"      # pièces garnies, en coordonnées du monde (à recalculer à chaque île : props/garnir/vues_garnies.py)
if f.exists(): G["garnies"] = [["garnies_%s_dedans" % str(v[0]), *v[1:]] for v in json.loads(f.read_text(encoding="utf-8"))]
if len(sys.argv) > 1: G = {k: v for k, v in G.items() if k in sys.argv[1].split(",")}
PRE = sys.argv[2] if len(sys.argv) > 2 else "ci_ile"      # autre nom de série : n'arrête pas la série en cours
V = [v for l in G.values() for v in l]
N = max(1, -(-len(V) // 15))
for f in (R / "outils/capture/scripts").glob(PRE + "_*.json"): f.unlink()
for i in range(N):
    P = V[i * len(V) // N:(i + 1) * len(V) // N]
    E = [{"attendre": 60}, {"fermer": True}, {"attendre": 20}, {"console": "gamemode spectator @j"}, {"cacher_hud": True}, {"console": "cycle pause"}, {"console": "cycle heure 12:00"}, {"console": "weather clear 100000"}]
    for nom, x, h, z, la, ta in P:
        rel = isinstance(h, str)
        y = sol(x, z) + float(h[1:]) - 1.62 if rel else h - 1.62
        E += [{"console": "execute in minecraft:overworld run tp @j %.1f %.2f %.1f %g %g" % (x, y, z, la, ta)}, {"attendre": 150}]
        if rel and not any(m in nom for m in ("dedans", "interieur", "hall", "salle", "cave")):      # hauteur exacte, prise sur la vraie carte (dedans : ce serait le toit)
            E += [{"console": "execute in minecraft:overworld positioned %.1f 0 %.1f positioned over motion_blocking_no_leaves run tp @j ~ ~%.2f ~ %g %g" % (x, z, float(h[1:]) - 1.62, la, ta)}, {"attendre": 20}]
        E += [{"regard": [la, ta]}, {"attendre": 14}, {"capture": nom}]
    E += [{"console": "diag etat"}, {"attendre": 40}, {"fin": True}]
    (R / ("outils/capture/scripts/%s_%d.json" % (PRE, i + 1))).write_text(json.dumps({"_lisez_moi": ["Nouvelle carte (outils/ile, Release « carte-ile ») : une photo par endroit. Écrit par un programme de l'atelier du 24/12."],
        "options": {"vue": 8, "largeur": 1600, "carte": "carte-ile"}, "depart": 120, "etapes": E}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print({k: len(v) for k, v in G.items()}, len(V), "photos en", N, "parties")
