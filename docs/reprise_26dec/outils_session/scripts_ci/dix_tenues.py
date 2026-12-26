"""ci_dix_tenues.json : les tenues gardées, complètes, dans le vrai jeu : de près (face, dos), en main une arme, puis de loin (28 blocs) à l'œil et à la lunette."""
import json, sys
from pathlib import Path
D = Path("/home/user/HeraliZ-ServeurMain/outils/capture/scripts"); b = json.loads((D / "ci_persos.json").read_text(encoding="utf-8"))
P = [p for e in b["etapes"] if e.get("persos") for p in e["persos"]]; P = list(dict.fromkeys(P))
T = ["citadin", "ranger", "gardien", "cobra", "siberie", "vipere", "belier", "blizzard", "ours", "mastodonte"]
debut = []
for e in b["etapes"]:
    if "persos" in e: break
    debut.append(e)
# le début de ci_persos : photos du créateur comprises ; on garde seulement la mise en place (commandes, HUD caché, regard)
garde = [e for e in debut if not any(k in e for k in ("capture", "ecran", "bouton", "touche", "attendre_ecran", "widgets", "clic"))]
E = garde + [{"fermer": True}, {"cacher_hud": True}]
def rangee(nom, tenues, **k):
    n = len(tenues); return [dict({"persos": [P[i % len(P)] for i in range(n)], "tenues": tenues, "distance": 5.2, "ecart": 1.35}, **k), {"attendre": 25}, {"capture": nom}]
for g, a in enumerate((T[:4], T[4:8], T[8:10])):
    E += rangee("t%d_face" % g, a, lacet=22) + rangee("t%d_dos" % g, a, lacet=160) + rangee("t%d_arme" % g, a, lacet=-25, objets={"mainhand": 'tacz:modern_kinetic_gun{GunId:"tacz:m4a1",GunFireMode:"AUTO"}'})
E += [{"fov": 70}, {"attendre": 10}]
for g, a in enumerate((T[:5], T[5:10])):
    E += rangee("t%d_loin" % (g + 5), a, lacet=20, distance=28, ecart=1.6)
    E += [{"fov": 30}, {"attendre": 20}, {"capture": "t%d_loin_lunette" % (g + 5)}, {"fov": 70}, {"attendre": 10}]
    E += rangee("t%d_pres_meme_cadre" % (g + 5), a, lacet=20, distance=22, ecart=1.6) + [{"fov": 30}, {"attendre": 20}, {"capture": "t%d_pres_lunette" % (g + 5)}, {"fov": 70}, {"attendre": 10}]
# coût : rien, 24 joueurs en tenue complète à 28 blocs, puis à 20 blocs (deux tours)
def foule(d): return {"persos": [P[i % len(P)] for i in range(24)], "tenues": T, "distance": d, "ecart": 1.0, "lacet": 20}
E += [{"fov": 70}, {"attendre": 20}]
for tour in (1, 2):
    for nom, etape in (("vide", {"persos": []}), ("24_a_28_blocs", foule(28)), ("24_a_20_blocs", foule(20))):
        E += [etape, {"attendre": 40}, {"mesurer": "%s_%d" % (nom, tour), "secondes": 6}]
        if tour == 1 and nom != "vide": E += [{"capture": "t9_" + nom}]
E += [{"persos": []}, {"fin": True}]
o = {k: v for k, v in b.get("options", {}).items()}
(D / "ci_dix_tenues.json").write_text(json.dumps({"_lisez_moi": ["Les tenues gardées, complètes, dans le vrai jeu : de près (face, dos, arme en main), puis de part et d'autre de la limite des 24 blocs, à l'œil et à la lunette."], "depart": b.get("depart", 200), "options": o, "etapes": E}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(garde), "étapes de mise en place :", json.dumps(garde, ensure_ascii=False)[:900]); print(len(E), "étapes ; options", o)
